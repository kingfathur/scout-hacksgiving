# Scout — Hacksgiving personal agent

Scout is a personal agent for finding giveaways, bug bounties, and hackathons,
built for **Fly.io Hacksgiving 2026**.

- Runs on a **Sprite** (persistent, hardware-isolated Linux computer)
- Uses at least one **Sprites connector**: the managed **OpenRouter**
  connector via the Sprites gateway (no raw API keys ever touch the Sprite),
  combined with live Hacker News data. The code also supports the Tavily
  connector through the same gateway when one is attached.
- Also deployable as a first Fly app on Machines for a quick public demo

## Run locally

```bash
python3 app.py
# open http://localhost:8080
# health: http://localhost:8080/health
# API:    http://localhost:8080/api/scout?q=hackathon
```

No third-party dependencies (Python stdlib only).

## Deploy as a Fly app (first app)

```bash
fly launch   # from this directory; generates fly.toml if needed
fly status
fly apps open
```

## Hacksgiving checklist

- [x] Fly.io account created and email confirmed
- [x] Sprite created (`scout`)
- [x] OpenRouter managed connector attached via the Sprites gateway and
      granted access to the Sprite
- [x] `/api/scout` returns live connector results on the Sprite
      (`live_openrouter_via_sprites_gateway`, verified 2026-11-28)
- [x] Public demo URL on the Sprite
- [x] Code pushed to a public repo: https://github.com/kingfathur/scout-hacksgiving
- [ ] Demo posted on X / Bluesky / LinkedIn / Reddit tagging @flydotio
- [ ] Submission form sent with code link + demo + short description
      before **2026-11-29 23:59 PST (2026-11-30 14:59 WIB)**

## Honesty note

On the Sprite, Scout runs in `live_openrouter_via_sprites_gateway` mode
(verified live on 2026-11-28). Anywhere the gateway is unreachable (e.g. the
Fly Machines demo), the API reports `demo_fallback` with clearly labelled
sample results instead of pretending sample data is a live search.
