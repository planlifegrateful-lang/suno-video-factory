from http.server import BaseHTTPRequestHandler
import json
from datetime import datetime, timezone

# Historical channel labels retained for reference only. Verify live in Buffer
# before using channel IDs or claiming a connection is active.
CHANNELS = {
    "youtube": {
        "name": "historical label: Charles",
        "connected": None,
        "buffer_id": None,
        "blocker": "Current Buffer connection and channel ID have not been verified",
    },
    "tiktok": {
        "name": "historical label: hustleguru46",
        "connected": None,
        "buffer_id": None,
        "blocker": "Current Buffer connection and channel ID have not been verified",
    },
}


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = json.dumps(
            {
                "service": "plg-publish-sync",
                "time": datetime.now(timezone.utc).isoformat(),
                "channels": CHANNELS,
                "next_human_action": "Verify current Buffer YouTube and TikTok connections and channel IDs",
                "jobs_note": "Full job scan runs on python3 server/sync_server.py locally",
                "routes_local": ["/health", "/channels", "/jobs", "/sync"],
            }
        ).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)
