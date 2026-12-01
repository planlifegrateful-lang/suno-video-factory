# Suno Video Factory v1.0.0

**Turn a Suno track into a reviewable, ready-to-post vertical video package.**  
Built for **Plan Life Grateful**.

[![CI](https://github.com/planlifegrateful-lang/suno-video-factory/actions/workflows/ci.yml/badge.svg)](https://github.com/planlifegrateful-lang/suno-video-factory/actions)
[![Version](https://img.shields.io/badge/version-1.0.0-blue)](CHANGELOG.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## START HERE

### → [capcut/EASY-MODE.md](capcut/EASY-MODE.md)

7-minute manual workflow. Then open **[LAUNCH.md](LAUNCH.md)**.

## Quick Links

| What you need | File |
|---|---|
| Make a Reel | [EASY-MODE.md](capcut/EASY-MODE.md) |
| Copy-paste text | [QUICK-TEXT.md](capcut/QUICK-TEXT.md) |
| Launch checklist | [LAUNCH.md](LAUNCH.md) |
| Operator runbook | [OPERATOR.md](OPERATOR.md) |
| Full production contract | [PRODUCTION_SYSTEM.md](PRODUCTION_SYSTEM.md) |
| Publish-sync server | [server/README.md](server/README.md) |
| 14-day posting plan | [content-calendar/14-day-plan.md](content-calendar/14-day-plan.md) |
| UGC scripts | [ugc-scripts/hook-scripts.md](ugc-scripts/hook-scripts.md) |
| Job template | [templates/job-manifest.json](templates/job-manifest.json) |

## How This Works

1. Open EASY-MODE.
2. Duplicate the CapCut master template.
3. Add Suno audio and licensed/owned background visuals.
4. Add readable captions.
5. Export and review the final video.
6. Publish only after the job's rights, disclosures and final export are approved.

## Publish-sync server

```bash
python3 server/sync_server.py
curl http://127.0.0.1:8787/sync
```

The server is local-only by default and does not publish. It reports job blockers. Buffer connections and channel IDs are currently unverified; old channel labels in the repository are historical notes, not live connection evidence.

## Environment

Copy `.env.example` to `.env`. The current stdlib status server uses `HOST` (default `127.0.0.1`), `PORT`, and optional exact `ALLOWED_ORIGINS` for a local frontend. Do not expose it publicly without adding authentication and network controls.

## Known limitations

- CapCut editing remains manual; no headless CapCut API is assumed.
- Server never posts; Buffer + human approval perform distribution.
- Rights/provenance and channel connection must be verified by the operator.
- Suno downloads and platform account connections are outside this repository.

**Suno:** [suno.com/@planlifegrateful](https://suno.com/@planlifegrateful)  
**Repository:** [planlifegrateful-lang/suno-video-factory](https://github.com/planlifegrateful-lang/suno-video-factory)

MIT License — see LICENSE.
