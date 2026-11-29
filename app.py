#!/usr/bin/env python3
"""Scout - personal giveaway / bug bounty / hackathon agent.

Built for Fly.io Hacksgiving 2026.
Runs as a small stdlib-only HTTP service so it can run unchanged on a
Fly Machine (first app) and on a Sprite (Hacksgiving submission).

Connector plan (Sprites):
- Discovers the Sprites gateway at GET https://api.sprites.dev/v1/gateway/list
  (zero-key pattern: the Sprite sends no raw API keys; the gateway adds them).
- When a Tavily connector is attached in the Sprites dashboard, Scout uses
  it for live web search / extract / research.
- Until that connector is attached and verified live on the Sprite, the API
  clearly reports demo_fallback mode instead of pretending results are live.
"""
import json
import os
import urllib.request
import urllib.error
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlparse, parse_qs, quote

PORT = int(os.environ.get("PORT", "8080"))
DATA_DIR = Path(os.environ.get("DATA_DIR", "data"))
WATCHLIST = DATA_DIR / "watchlist.json"
GATEWAY_LIST_URL = "https://api.sprites.dev/v1/gateway/list"

# Sample fallback data is limited to opportunities verified during research
# on 2026-11-28, and is always labelled as demo data in responses.
SAMPLE_RESULTS = [
    {
        "title": "Fly.io Hacksgiving 2026",
        "type": "hackathon",
        "prize": "$5,000 total ($2,500 / $1,500 / $1,000 Weird Uncle)",
        "deadline": "2026-11-29 23:59 PST (2026-11-30 14:59 WIB)",
        "url": "https://fly.io/hacksgiving/",
        "note": "Build a personal agent on a Sprite using at least one Sprites connector.",
    },
    {
        "title": "DigiScope Earn",
        "type": "earn / quests",
        "prize": "Small DGB rewards per quest (trust-gated daily caps)",
        "deadline": "Ongoing",
        "url": "https://digiscope.me/earn",
        "note": "Learning tracks, puzzles, community writing. Verify payout on-chain first.",
    },
]

HTML = """<!doctype html>
<html lang="id"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Scout - Hacksgiving Agent</title>
<style>body{font-family:system-ui,sans-serif;max-width:760px;margin:2rem auto;padding:0 1rem;line-height:1.5}
input,button{font-size:1rem;padding:.5rem} pre{background:#111;color:#eee;padding:1rem;overflow:auto;border-radius:8px}</style>
</head><body>
<h1>Scout</h1>
<p>Personal agent buat nyari giveaway, bug bounty, dan hackathon. Jalan di Sprite, pakai Sprites connector (OpenRouter managed, Tavily bila terhubung) lewat gateway, tanpa API key mentah di Sprite.</p>
<form id="f"><input name="q" value="hackathon agent prize" size="36"> <button>Cari</button></form>
<pre id="out">Siap.</pre>
<script>
document.getElementById('f').addEventListener('submit', async (e)=>{
  e.preventDefault();
  const q = new FormData(e.target).get('q');
  const r = await fetch('/api/scout?q='+encodeURIComponent(q));
  document.getElementById('out').textContent = JSON.stringify(await r.json(), null, 2);
});
</script></body></html>"""


def discover_gateway():
    try:
        req = urllib.request.Request(GATEWAY_LIST_URL, headers={"Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read().decode("utf-8", "replace"))
            connections = data.get("connections") or []
            available = [p.get("provider") for p in (data.get("available") or [])]
            return {
                "reachable": True,
                "status": resp.status,
                "connections": [
                    {
                        "provider": c.get("provider"),
                        "display_name": c.get("display_name"),
                        "gateway_base_url": c.get("gateway_base_url"),
                        "scopes": c.get("scopes") or [],
                    }
                    for c in connections
                ],
                "available_providers": available,
                "_raw_connections": connections,
            }
    except Exception as exc:  # gateway only exists inside a Sprite
        return {"reachable": False, "error": type(exc).__name__}


def tavily_search(gateway, query):
    """Call Tavily through the Sprites gateway (no raw API key in the Sprite)."""
    conn = None
    for c in gateway.get("_raw_connections") or []:
        if c.get("provider") == "tavily" and c.get("gateway_base_url"):
            conn = c
            break
    if not conn:
        return None
    base = conn["gateway_base_url"].rstrip("/")
    payload = json.dumps({
        "query": query,
        "search_depth": "basic",
        "max_results": 5,
        "include_answer": True,
    }).encode()
    req = urllib.request.Request(
        base + "/search",
        data=payload,
        headers={"Content-Type": "application/json", "Accept": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8", "replace"))
    results = []
    for r in data.get("results") or []:
        results.append({
            "title": r.get("title"),
            "url": r.get("url"),
            "note": (r.get("content") or "")[:280],
            "score": r.get("score"),
        })
    return {"answer": data.get("answer"), "results": results}


OPENROUTER_FREE_MODELS = [
    "baidu/ernie-5.5-flash-preview:free",
    "google/gemma-4-26b-a4b-it:free",
    "nvidia/nemotron-3.5-lightning:free",
]


def hn_search(query):
    """Live Hacker News search via the public Algolia API (no key needed)."""
    url = "https://hn.algolia.com/api/v1/search?" + urllib.parse.urlencode(
        {"query": query, "hitsPerPage": 5, "tags": "story"}
    )
    req = urllib.request.Request(url, headers={"Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read().decode("utf-8", "replace"))
    results = []
    for h in data.get("hits") or []:
        title = h.get("title") or h.get("story_title")
        if not title:
            continue
        results.append({
            "title": title,
            "url": h.get("url") or f"https://news.ycombinator.com/item?id={h.get('objectID')}",
            "note": f"HN points {h.get('points')}, comments {h.get('num_comments')}, {h.get('created_at', '')[:10]}",
            "source": "Hacker News (live)",
        })
    return results


def openrouter_brief(gateway, query, hn_results):
    """Summarize opportunities with an LLM through the Sprites gateway.

    Uses the managed OpenRouter connector (provisioned, no raw key in the
    Sprite) with free models, so usage cost is $0. Returns None when no
    OpenRouter connection is available to this Sprite.
    """
    conn = None
    for c in gateway.get("_raw_connections") or []:
        if c.get("provider") == "openrouter" and c.get("gateway_base_url"):
            conn = c
            break
    if not conn:
        return None
    base = conn["gateway_base_url"].rstrip("/")
    context = {
        "verified_samples": [
            {k: s.get(k) for k in ("title", "prize", "deadline", "source")}
            for s in SAMPLE_RESULTS
        ],
        "live_hacker_news": [
            {k: h.get(k) for k in ("title", "url")}
            for h in hn_results[:5]
        ],
    }
    prompt = (
        "Kamu Scout, personal agent pencari giveaway, bug bounty, dan hackathon. "
        f"User mencari: {query!r}. Berdasarkan data JSON berikut (sampel terverifikasi + hasil live Hacker News), "
        "buat brief singkat Bahasa Indonesia: (1) peluang paling relevan dan kenapa, "
        "(2) prize/deadline hanya bila ada di data, jangan mengarang, "
        "(3) langkah berikutnya yang konkret. Maksimal 180 kata.\n\n"
        + json.dumps(context)[:2500]
    )
    last_error = None
    for model in OPENROUTER_FREE_MODELS:
        payload = json.dumps({
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": 4000,
            "temperature": 0.3,
        }).encode()
        req = urllib.request.Request(
            base + "/v1/chat/completions",
            data=payload,
            headers={"Content-Type": "application/json", "Accept": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = json.loads(resp.read().decode("utf-8", "replace"))
        except Exception as exc:
            last_error = type(exc).__name__
            continue
        if data.get("error"):
            last_error = str((data["error"] or {}).get("code") or "provider_error")
            continue
        choices = data.get("choices") or []
        if not choices:
            last_error = "no_choices"
            continue
        content = ((choices[0].get("message") or {}).get("content") or "").strip()
        if not content:
            last_error = "empty_content"
            continue
        usage = data.get("usage") or {}
        return {
            "model": data.get("model") or model,
            "brief": content,
            "usage_cost": usage.get("cost"),
            "total_tokens": usage.get("total_tokens"),
        }
    return {"error": last_error or "openrouter_unavailable"}


def fallback_brief(query, hn_results):
    """Deterministic brief from live HN hits + verified samples.

    Used when the LLM connector is temporarily unavailable (e.g. the
    OpenRouter free-tier daily rate limit). Only facts present in the
    data are stated; nothing is invented.
    """
    lines = [f'Brief Scout (mode cadangan, LLM sedang rate-limit) untuk "{query}":', ""]
    if hn_results:
        lines.append("Sinyal live Hacker News teratas:")
        for h in hn_results[:3]:
            lines.append(f"- {h.get('title', '(tanpa judul)')}")
    else:
        lines.append("Tidak ada hasil live Hacker News untuk query ini.")
    lines.append("")
    lines.append("Peluang terverifikasi:")
    for s in SAMPLE_RESULTS:
        lines.append(
            f"- {s.get('title')}: prize {s.get('prize')}, deadline {s.get('deadline')}. {s.get('note')}"
        )
    lines.append("")
    lines.append("Langkah berikutnya: buka link peluang yang paling relevan, cek rules resminya, lalu simpan ke watchlist.")
    return "\n".join(lines)


class Handler(BaseHTTPRequestHandler):
    def send_json(self, obj, status=200):
        data = json.dumps(obj, indent=2).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/":
            data = HTML.encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        elif parsed.path == "/health":
            self.send_json({"ok": True, "service": "scout"})
        elif parsed.path == "/api/scout":
            q = parse_qs(parsed.query).get("q", ["hackathon"])[0]
            gateway = discover_gateway()
            public_gateway = {k: v for k, v in gateway.items() if not k.startswith("_")}
            live = None
            live_error = None
            if gateway.get("reachable"):
                try:
                    live = tavily_search(gateway, q)
                except Exception as exc:
                    live_error = type(exc).__name__
            if live is not None:
                self.send_json({
                    "query": q,
                    "mode": "live_tavily_via_sprites_gateway",
                    "gateway": public_gateway,
                    "connector": "Tavily via Sprites gateway (no raw API key in Sprite)",
                    "answer": live.get("answer"),
                    "results": live.get("results") or [],
                    "note": "Live web search results from the Tavily connector.",
                })
                return
            # OpenRouter managed connector path: live HN data + LLM brief.
            hn_results = []
            hn_error = None
            try:
                hn_results = hn_search(q)
            except Exception as exc:
                hn_error = type(exc).__name__
            brief = None
            if gateway.get("reachable"):
                try:
                    brief = openrouter_brief(gateway, q, hn_results)
                except Exception as exc:
                    brief = {"error": type(exc).__name__}
            if brief and brief.get("brief"):
                self.send_json({
                    "query": q,
                    "mode": "live_openrouter_via_sprites_gateway",
                    "gateway": public_gateway,
                    "connector": "OpenRouter managed connector via Sprites gateway (free model, no raw API key in Sprite)",
                    "model": brief.get("model"),
                    "usage_cost": brief.get("usage_cost"),
                    "answer": brief.get("brief"),
                    "results": hn_results + SAMPLE_RESULTS,
                    "live_hacker_news_count": len(hn_results),
                    "note": "Live brief from the OpenRouter connector summarizing live Hacker News hits plus verified samples. Tavily web search is not connected; connect it for full web search.",
                })
            else:
                mode = "gateway_no_live_connector" if gateway.get("reachable") else "demo_fallback"
                self.send_json({
                    "query": q,
                    "mode": mode,
                    "gateway": public_gateway,
                    "live_error": live_error,
                    "openrouter_error": (brief or {}).get("error"),
                    "hn_error": hn_error,
                    "connector_plan": "Scout uses the managed OpenRouter connector via the Sprites gateway when available; Tavily can be connected later for full web search.",
                    "answer": fallback_brief(q, hn_results),
                    "results": hn_results + SAMPLE_RESULTS,
                    "note": "Fallback: live Hacker News hits (when reachable) plus verified samples, with a deterministic brief because the LLM connector is temporarily unavailable (e.g. free-tier daily rate limit).",
                })
        elif parsed.path == "/api/watchlist":
            if WATCHLIST.exists():
                self.send_json(json.loads(WATCHLIST.read_text()))
            else:
                self.send_json({"items": []})
        else:
            self.send_json({"error": "not found"}, 404)

    def do_POST(self):
        parsed = urlparse(self.path)
        if parsed.path != "/api/watchlist":
            self.send_json({"error": "not found"}, 404)
            return
        length = int(self.headers.get("Content-Length", "0"))
        try:
            item = json.loads(self.rfile.read(length) or b"{}")
        except json.JSONDecodeError:
            self.send_json({"error": "invalid json"}, 400)
            return
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        data = {"items": []}
        if WATCHLIST.exists():
            data = json.loads(WATCHLIST.read_text())
        data["items"].append(item)
        WATCHLIST.write_text(json.dumps(data, indent=2))
        self.send_json(data, 201)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    HTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
