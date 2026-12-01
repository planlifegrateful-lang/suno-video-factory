# Publish-sync server

Keeps job packets and publishing readiness in one local status plane.
It does **not** upload videos or publish posts.

```bash
python3 server/sync_server.py
curl http://127.0.0.1:8787/sync
```

The server binds to `127.0.0.1` by default. If a separate local frontend needs browser access, set `ALLOWED_ORIGINS` to a comma-separated list of exact origins, including ports. Do not bind to a public interface unless remote access is intentionally secured.

| Route | Meaning |
|---|---|
| GET /health | liveness |
| GET /channels | stored channel labels and verification state |
| GET /jobs | every folder under jobs/ |
| GET /jobs/{id} | one job + blockers |
| GET /sync | readiness count + next human action |
| POST /webhooks/buffer | accept Buffer callbacks (acknowledgement only; does not publish) |

A job is `sync_ready` only when:
- `manifest.status` is exactly `approved`;
- audio, visuals and voice rights/provenance are explicitly cleared;
- YouTube and TikTok post surfaces exist;
- both current Buffer channel connections are verified true.

**External channel status is currently UNVERIFIED.** Older repository records named YouTube "Charles" and TikTok "hustleguru46", but those names and IDs are historical and are not asserted to be connected. Recheck Buffer and supply current IDs before enabling distribution.
