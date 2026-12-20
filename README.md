# نزّل فيديو — Video Downloader
موقع لتنزيل فيديوهات من يوتيوب وفيسبوك وتيك توك وإنستجرام وX وغيرها (عن طريق yt-dlp).

## التشغيل
1. `pip install -r requirements.txt`
2. `python server.py`  (السيرفر على http://localhost:5000)
3. افتح `index.html`، وفي الكونسول اكتب: `localStorage.setItem('api','http://localhost:5000')`

ملحوظة: GitHub Pages بيستضيف الصفحة بس، والتنزيل نفسه محتاج السيرفر شغال (على جهازك أو استضافة زي Render/Railway).
استخدمه بس للفيديوهات اللي ليك حق تنزيلها.
