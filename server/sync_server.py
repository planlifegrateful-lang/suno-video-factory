#!/usr/bin/env python3
"""Plan Life Grateful publish-sync server.

Local read-only status API for jobs across CapCut / YouTube / TikTok.
Does not post. It reports what is connected and what each job still needs.

  python3 server/sync_server.py
  curl http://127.0.0.1:8787/health

For browser access from a separate local frontend, set ALLOWED_ORIGINS to a
comma-separated list of exact origins (including ports). The server binds to
loopback by default; set HOST explicitly only when remote access is intentional.
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
JOBS = ROOT / "jobs"
HOST = os.environ.get("HOST", "127.0.0.1")
PORT = int(os.environ.get("PORT", "8787"))
ALLOWED_ORIGINS = {
    origin.strip()
    for origin in os.environ.get("ALLOWED_ORIGINS", "").split(",")
    if origin.strip()
}

CHANNELS = {
    "youtube": {
        "name": "historical label: Charles",
        "buffer_id": None,
        "connected": None,
        "studio": "https://studio.youtube.com",
        "blocker": "Current Buffer connection and channel ID have not been verified",
    },
    "tiktok": {
        "name": "historical label: hustleguru46",
        "buffer_id": None,
        "connected": None,
        "studio": "https://www.tiktok.com/studio",
        "blocker": "Current Buffer connection and channel ID have not been verified",
    },
    "youtube_music": {
        "name": "distributor",
        "connected": None,
        "blocker": "Official catalog requires DistroKid/TuneCore packet, not an upload",
    },
}


def rights_review_complete(manifest: dict) -> bool:
    """Return true only when every required asset-rights field is explicitly cleared."""
    rights = manifest.get("rights")
    if isinstance(rights, dict):
        required = ("audio", "visuals", "voice")
        return all(
            isinstance(rights.get(key), str)
            and rights[key].strip().lower() in {"owned", "licensed", "original", "public_domain", "public domain", "verified"}
            for key in required
        )
    legacy = str(manifest.get("rights_status", "")).strip().lower()
    return legacy in {"verified", "cleared", "approved"}


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat()


def rights_review_complete(manifest: dict) -> bool:
    """Require explicit clearance for audio, visuals and voice before sync readiness."""
    rights = manifest.get("rights")
    if isinstance(rights, dict):
        accepted = {"verified", "cleared", "licensed", "owned", "original", "public_domain"}
        return all(str(rights.get(key) or "").strip().lower() in accepted
                   for key in ("audio", "visuals", "voice"))
    status = str(manifest.get("rights_status") or "").strip().lower()
    return status in {"verified", "cleared", "approved"}


def load_jobs() -> list[dict]:
    items = []
    if not JOBS.exists():
        return items
    for folder in sorted(JOBS.iterdir()):
        if not folder.is_dir():
            continue
        manifest_path = folder / "manifest.json"
        manifest = {}
        if manifest_path.exists():
            try:
                manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                manifest = {"status": "invalid_manifest"}
        surfaces = {
            "youtube": (folder / "youtube.md").exists(),
            "tiktok": (folder / "tiktok.md").exists(),
            "brief": (folder / "brief.md").exists(),
        }
        ready = all(
            [
                surfaces["youtube"],
                surfaces["tiktok"],
                manifest.get("status") == "approved",
                rights_review_complete(manifest),
                CHANNELS["youtube"]["connected"] is True,
                CHANNELS["tiktok"]["connected"] is True,
            ]
        )
        items.append(
            {
                "job_id": folder.name,
                "status": manifest.get("status", "unknown"),
                "platforms": manifest.get("platforms", []),
                "rights": manifest.get("rights", {}),
                "surfaces": surfaces,
                "sync_ready": ready,
                "blockers": blockers_for(manifest, surfaces),
            }
        )
    return items


def blockers_for(manifest: dict, surfaces: dict) -> list[str]:
    out = []
    if manifest.get("status") != "approved":
        out.append("job not approved")
    if not rights_review_complete(manifest):
        out.append("audio, visuals and voice rights/provenance are not explicitly cleared")
    if not surfaces.get("youtube"):
        out.append("missing youtube.md")
    if not surfaces.get("tiktok"):
        out.append("missing tiktok.md")
    for platform in ("youtube", "tiktok"):
        if CHANNELS[platform]["connected"] is not True:
            out.append(f"{platform} Buffer connection is unverified")
    return out


def job_by_id(job_id: str) -> dict | None:
    if not job_id or job_id in {".", ".."} or "/" in job_id or "\\" in job_id:
        return None
    for job in load_jobs():
        if job["job_id"] == job_id:
            return job
    return None


class Handler(BaseHTTPRequestHandler):
    server_version = "plg-sync/1.1"

    def log_message(self, fmt: str, *args) -> None:
        print(f"[{utcnow()}] {self.address_string()} {fmt % args}")

    def _cors(self) -> None:
        origin = self.headers.get("Origin")
        if origin and origin in ALLOWED_ORIGINS:
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Vary", "Origin")

    def _send(self, code: int, payload: dict) -> None:
        body = json.dumps(payload, indent=2).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self._cors()
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self) -> None:
        origin = self.headers.get("Origin")
        self.send_response(204)
        if origin and origin in ALLOWED_ORIGINS:
            self._cors()
            self.send_header("Access-Control-Allow-Methods", "GET,POST,OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type")
            self.send_header("Access-Control-Max-Age", "600")
        self.end_headers()

    def do_GET(self) -> None:
        path = urlparse(self.path).path.rstrip("/") or "/"
        if path == "/health":
            return self._send(200, {"ok": True, "service": "plg-publish-sync", "time": utcnow()})
        if path == "/channels":
            return self._send(200, {"channels": CHANNELS, "time": utcnow()})
        if path == "/jobs":
            jobs = load_jobs()
            return self._send(200, {"count": len(jobs), "jobs": jobs, "time": utcnow()})
        if path.startswith("/jobs/"):
            job = job_by_id(path.split("/", 2)[-1])
            if not job:
                return self._send(404, {"error": "job not found"})
            return self._send(200, job)
        if path == "/sync":
            jobs = load_jobs()
            return self._send(
                200,
                {
                    "youtube_connected": CHANNELS["youtube"]["connected"] is True,
                    "tiktok_connected": CHANNELS["tiktok"]["connected"] is True,
                    "jobs_total": len(jobs),
                    "jobs_sync_ready": sum(1 for j in jobs if j["sync_ready"]),
                    "jobs": jobs,
                    "next_human_action": (
                        "Verify current Buffer YouTube and TikTok connections and channel IDs"
                        if not all(CHANNELS[p]["connected"] is True for p in ("youtube", "tiktok"))
                        else "Approve a job and provide a public MP4 URL"
                    ),
                    "time": utcnow(),
                },
            )
        return self._send(
            200,
            {
                "service": "plg-publish-sync",
                "routes": ["/health", "/channels", "/jobs", "/jobs/{id}", "/sync", "POST /webhooks/buffer"],
            },
        )

    def do_POST(self) -> None:
        path = urlparse(self.path).path.rstrip("/") or "/"
        length = int(self.headers.get("Content-Length", "0") or 0)
        if length > 1_000_000:
            return self._send(413, {"error": "request body too large"})
        raw = self.rfile.read(length) if length else b"{}"
        try:
            data = json.loads(raw or b"{}")
        except (json.JSONDecodeError, UnicodeDecodeError):
            return self._send(400, {"error": "invalid json"})
        if path == "/webhooks/buffer":
            if not isinstance(data, dict):
                return self._send(400, {"error": "expected a JSON object"})
            return self._send(
                200,
                {"accepted": True, "note": "logged only — posting stays in Buffer after human approval", "payload_keys": list(data)},
            )
        if path.startswith("/jobs/") and path.endswith("/status"):
            return self._send(400, {"error": "status writes live in git jobs/*/manifest.json — not here"})
        return self._send(404, {"error": "unknown route"})


def main() -> None:
    httpd = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"plg-publish-sync on http://{HOST}:{PORT}")
    print("GET /sync")
    httpd.serve_forever()


if __name__ == "__main__":
    main()
