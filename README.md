# Scout — Hacksgiving personal agent

Scout is a personal agent for finding giveaways, bug bounties, and hackathons,
built for **Fly.io Hacksgiving 2026**.

- Runs on a **Sprite** (persistent, hardware-isolated Linux computer)
- Uses at least one **Sprites connector**: **Tavily** for live web search,
  extract, and research (attached in the Sprites dashboard; keys stay on the
  gateway, never on the Sprite)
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

- [ ] Fly.io account created and email confirmed
- [ ] Sprite created
- [ ] Tavily connector attached in Sprites dashboard and rescanned
- [ ] `/api/scout` returns live connector results on the Sprite (not demo fallback)
- [ ] Code pushed to a public repo (code link for submission)
- [ ] Demo recorded and posted on X / Bluesky / LinkedIn / Reddit tagging @flydotio
- [ ] Submission form sent with code link + demo + short description
      before **2026-11-29 23:59 PST (2026-11-30 14:59 WIB)**

## Honesty note

Until the Tavily connector is attached and verified live on the Sprite, the
API reports `demo_fallback` mode with clearly labelled sample results. It does
not pretend sample data is a live search.
