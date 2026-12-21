from http.server import BaseHTTPRequestHandler
import json, os, glob, tempfile, urllib.request, urllib.parse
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
            url = data.get("url", ""); fmt = data.get("format", "video"); quality = str(data.get("quality", "720"))
            if not url.startswith("http"): raise ValueError("bad url")
            if "/share/" in url or "vt.tiktok.com" in url or "vm.tiktok.com" in url:
                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, timeout=20) as resp: url = resp.geturl()

            if "tiktok.com" in url:
                try:
                    api = "https://www.tikwm.com/api/?url=" + urllib.parse.quote(url, safe="")
                    req = urllib.request.Request(api, headers={"User-Agent": "Mozilla/5.0"})
                    with urllib.request.urlopen(req, timeout=30) as resp:
                        d = json.loads(resp.read()).get("data") or {}
                    link = d.get("music") if fmt == "audio" else (d.get("hdplay") or d.get("play"))
                    if link:
                        if link.startswith("/"): link = "https://www.tikwm.com" + link
                        req = urllib.request.Request(link, headers={"User-Agent": "Mozilla/5.0"})
                        with urllib.request.urlopen(req, timeout=50) as resp: body = resp.read()
                        ext = ".mp3" if fmt == "audio" else ".mp4"
                        self.send_response(200); self._cors()
                        self.send_header("Content-Type", "application/octet-stream")
                        self.send_header("Content-Disposition", f'attachment; filename="media{ext}"')
                        self.send_header("Content-Length", str(len(body))); self.end_headers()
                        self.wfile.write(body); return
                except Exception:
                    pass
            tmp = tempfile.mkdtemp(dir="/tmp")
            opts = {"outtmpl": os.path.join(tmp, "media.%(ext)s"), "noplaylist": True, "quiet": True,
                    "extractor_args": {"youtube": {"player_client": ["android_vr", "tv", "ios", "mweb", "web"]}},
                    "http_headers": {"User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15"},
                    "format": "bestaudio[ext=m4a]/bestaudio/best" if fmt == "audio" else f"best[height<={quality}][ext=mp4]/best[height<={quality}]/best"}
            with yt_dlp.YoutubeDL(opts) as ydl: ydl.download([url])
            files = glob.glob(tmp + "/*")
            if not files: raise ValueError("no file")
            path = files[0]; ext = os.path.splitext(path)[1] or ".mp4"
            body = open(path, "rb").read()
            self.send_response(200); self._cors()
            self.send_header("Content-Type", "application/octet-stream")
            self.send_header("Content-Disposition", f'attachment; filename="media{ext}"')
            self.send_header("Content-Length", str(len(body))); self.end_headers()
            self.wfile.write(body)
        except Exception as e:
            body = json.dumps({"error": str(e)[:300]}).encode()
            self.send_response(400); self._cors()
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body))); self.end_headers()
            self.wfile.write(body)
