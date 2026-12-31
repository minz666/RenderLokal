#!/usr/bin/env python3
"""Buat paket render 3D RenderLokal dari proyek kacaurus-final.

Pakai:
  python3 tools/buat_paket_3d.py <folder-proyek> <audio.m4a> <keluar.zip>

Folder proyek harus berisi player.html, story.json, dan
node_modules/three + node_modules/@fontsource/baloo-2 (untuk inline offline).
Hasil ZIP: manifest.json (mode 3d) + engine.html (self-contained, Three.js
dan font ter-inline sebagai data URL, story ter-embed, adapter
window.RenderLokal3D) + audio. Kredit/watermark engine tidak diubah.
"""
import base64, json, pathlib, re, sys, zipfile

ADAPTER = """
<script>
window.__STORY_JSON__ = %s;
function __hb(s){try{if(window.AndroidBridge&&AndroidBridge.onHeartbeat)AndroidBridge.onHeartbeat(s);}catch(e){} console.log('[RenderLokal3D] '+s);}
window.addEventListener('error',function(ev){__hb('JS error: '+(ev.message||ev.type));});
__hb('adapter terpasang, menunggu modul engine');
window.RenderLokal3D = {
  async init(w, h, fps) {
    __hb('init dipanggil '+w+'x'+h+' @'+fps);
    for (let i=0;i<100 && !window.KACAURUS;i++) await new Promise(r=>setTimeout(r,200));
    if (!window.KACAURUS) throw new Error('modul engine (Three.js importmap) tidak termuat 20 dtk');
    __hb('modul Three.js termuat, memuat story');
    const S = JSON.parse(window.__STORY_JSON__);
    const scale = w / (S.size ? S.size[0] : 1080);
    const r = await window.KACAURUS.load(S, scale);
    if (r.errors && r.errors.length) throw new Error(r.errors.join('; '));
    __hb('story termuat, menyiapkan canvas');
    const secs = document.querySelectorAll('main>section');
    if (secs[0]) secs[0].style.display = 'none';
    const cv = document.querySelector('#view');
    cv.style.width = '100%%'; cv.style.height = 'auto';
    document.body.style.background = '#000';
    __hb('canvas siap '+cv.width+'x'+cv.height);
    return {width: cv.width, height: cv.height, duration: S.duration};
  },
  async renderFrame(t) { return window.KACAURUS.jpg(t, 0.92); }
};
__hb('kontrak RenderLokal3D siap');
</script>
"""

def main(proj, audio, out):
    proj = pathlib.Path(proj)
    html = (proj / "player.html").read_text()
    story = (proj / "story.json").read_text()
    S = json.loads(story)
    three = (proj / "node_modules/three/build/three.module.min.js").read_bytes()
    font = (proj / "node_modules/@fontsource/baloo-2/files/baloo-2-latin-800-normal.woff2").read_bytes()
    importmap = {"imports": {
        "three": "data:text/javascript;base64," + base64.b64encode(three).decode(),
        # exportVideo bawaan tidak dipakai mode ini; stub agar import tidak gagal
        "mp4-muxer": "data:text/javascript;base64," + base64.b64encode(
            b"export class Muxer{};export class ArrayBufferTarget{}").decode(),
    }}
    html, n = re.subn(r'<script type="importmap">.*?</script>',
                      '<script type="importmap">' + json.dumps(importmap) + '</script>',
                      html, flags=re.S)
    assert n == 1, "importmap tidak ditemukan"
    html = html.replace(
        "https://cdn.jsdelivr.net/npm/@fontsource/baloo-2@5.3.1/files/baloo-2-latin-800-normal.woff2",
        "data:font/woff2;base64," + base64.b64encode(font).decode())
    assert "cdn.jsdelivr" not in html, "masih ada CDN"
    idx = html.rfind("</body>")  # HANYA </body> terakhir: string "</body>" muncul ribuan kali di kode engine,
    # replace-all menyisipkan adapter ribuan kali dan halaman tidak pernah selesai dimuat (timeout di HP)
    assert idx > 0
    html = html[:idx] + (ADAPTER % json.dumps(story)) + html[idx:]
    manifest = {
        "format": "renderlokal-paket/1",
        "mode": "3d",
        "entry": "engine.html",
        "title": S.get("title", "Tanpa judul"),
        "width": (S.get("size") or [1080, 1920])[0],
        "height": (S.get("size") or [1080, 1920])[1],
        "fps": S.get("fps", 24),
        "bitrate": 16000000,
        "duration": S["duration"],
        "audio": pathlib.Path(audio).name if audio else None,
    }
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("manifest.json", json.dumps(manifest, indent=1, ensure_ascii=False))
        z.writestr("engine.html", html)
        if audio:
            z.write(audio, pathlib.Path(audio).name)
        z.writestr("README.txt",
                   "Paket render 3D RenderLokal: impor ZIP ini di aplikasi, "
                   "pilih resolusi + frame rate, lalu RENDER. Engine Three.js "
                   "jalan offline di WebView HP.\n")
    print("OK", out, manifest["title"], manifest["duration"], "s")

if __name__ == "__main__":
    if len(sys.argv) != 4:
        print(__doc__); sys.exit(2)
    main(sys.argv[1], sys.argv[2], sys.argv[3])
