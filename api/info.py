from http.server import BaseHTTPRequestHandler
import json, urllib.request
import yt_dlp

class handler(BaseHTTPRequestHandler):
    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
    def do_OPTIONS(self):
        self.send_response(204); self._cors(); self.end_headers()
    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(length) or b"{}")
            url = data.get("url", "")
            if not url.startswith("http"): raise ValueError("bad url")
            if "/share/" in url or "vt.tiktok.com" in url or "vm.tiktok.com" in url:
                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, timeout=20) as resp: url = resp.geturl()
            opts = {"quiet": True, "noplaylist": True, "skip_download": True,
                    "extractor_args": {"youtube": {"player_client": ["android_vr", "tv", "web"]}}}
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(url, download=False)
            sizes = {}
            for f in info.get("formats") or []:
                h, sz = f.get("height"), f.get("filesize") or f.get("filesize_approx")
                if h and sz: sizes[h] = max(sizes.get(h, 0), sz)
            out = {"title": info.get("title"), "thumbnail": info.get("thumbnail"),
                   "duration": info.get("duration"), "uploader": info.get("uploader"),
                   "platform": info.get("extractor_key"), "sizes": sizes}
            body = json.dumps(out).encode()
            self.send_response(200); self._cors()
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body))); self.end_headers()
            self.wfile.write(body)
        except Exception as e:
            body = json.dumps({"error": str(e)[:300]}).encode()
            self.send_response(400); self._cors()
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body))); self.end_headers()
            self.wfile.write(body)
