# pip install flask yt-dlp   ثم: python server.py
from flask import Flask, request, send_file, jsonify
from flask_cors import CORS
import yt_dlp, tempfile, os, glob
app = Flask(__name__); CORS(app)
@app.post("/download")
def download():
    data = request.get_json(force=True); url = data.get("url",""); fmt = data.get("format","video")
    if not url.startswith("http"): return jsonify(error="bad url"), 400
    tmp = tempfile.mkdtemp()
    opts = {"outtmpl": os.path.join(tmp, "%(title).80s.%(ext)s"), "noplaylist": True,
            "format": "bestaudio/best" if fmt=="audio" else "best[ext=mp4]/best"}
    if fmt=="audio": opts["postprocessors"]=[{"key":"FFmpegExtractAudio","preferredcodec":"mp3"}]
    try:
        with yt_dlp.YoutubeDL(opts) as ydl: ydl.download([url])
    except Exception as e: return jsonify(error=str(e)[:300]), 400
    files = glob.glob(tmp+"/*")
    if not files: return jsonify(error="no file"), 400
    return send_file(files[0], as_attachment=True)
if __name__ == "__main__": app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 7860)))
