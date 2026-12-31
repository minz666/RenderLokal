#!/usr/bin/env python3
"""Buat contoh paket render ZIP 'Tujuh Sendok Hilang' dari story.json kacaurus-final.
Cast memakai nama/baju baru (Bagas/Dodi/Citra/Kak Maya); audio mix lama
(masih menyebut nama lama di suara) dikonversi ke AAC m4a.
Output: contoh-render-tujuh-sendok.zip di folder aplikasi.
"""
import json, os, subprocess, zipfile

APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STORY = os.path.expanduser("~/workspace/kacaurus-test/cerita-baru-final/story.json")
MIX = os.path.expanduser("~/workspace/kacaurus-test/cerita-baru-final/mix-final.wav")
WORK = os.path.join(APP, "contoh-paket")
os.makedirs(WORK, exist_ok=True)

CAST = {
    "char-01": {"name": "Bagas", "shirt": "#14b8a6", "pants": "#c2a878", "skin": "#ffd6b2",
                "hair": "#f97316", "head": "cap"},
    "char-02": {"name": "Dodi", "shirt": "#7f1d2d", "pants": "#3b5bdb", "skin": "#f0be96",
                "hair": "#facc15", "head": "cap"},
    "char-03": {"name": "Citra", "shirt": "#6ee7b7", "pants": "#fb7185", "skin": "#ffd6b2",
                "hair": "#3b2a20", "head": "ponytail"},
    "char-04": {"name": "Kak Maya", "shirt": "#fef3c7", "pants": "#d6c7a8", "skin": "#ffd6b2",
                "hair": "#7aa2c9", "head": "hijab"},
}
# posisi x per karakter bila tampil bersama
POS = {"char-01": 0.30, "char-02": 0.68, "char-03": 0.50, "char-04": 0.14}

def present(t):
    ids = ["char-01", "char-02"]
    if t >= 12: ids.append("char-03")
    if t >= 24: ids.append("char-04")
    return ids

def chars(t, speaker):
    ids = present(t)
    xs = {1: [0.5], 2: [0.32, 0.68], 3: [0.22, 0.50, 0.78], 4: [0.16, 0.39, 0.62, 0.85]}[len(ids)]
    out = []
    for cid, x in zip(ids, xs):
        c = dict(CAST[cid])
        c.update({"x": x, "y": 0.90, "scale": 0.92 if len(ids) > 2 else 1.0,
                  "pose": "wave" if cid == speaker else "bob"})
        out.append(c)
    return out

def props(t):
    if t < 16:
        return [{"type": "table", "x": 0.5, "y": 0.90, "scale": 1.5},
                {"type": "spoon", "x": 0.5, "y": 0.78, "scale": 0.8}]
    pots = [{"type": "pot", "x": 0.10 + i * 0.135, "y": 0.90, "scale": 0.62} for i in range(7)]
    if t >= 32:
        pots.append({"type": "chili", "x": 0.5, "y": 0.80, "scale": 0.9})
    return pots

def main():
    story = json.load(open(STORY))
    lines = story["lines"]
    scenes = []
    for i, ln in enumerate(lines):
        start = 0.0 if i == 0 else max(scenes[-1]["end"], round(ln["t"] - 0.15, 2))
        end = round(lines[i + 1]["t"] - 0.15, 2) if i + 1 < len(lines) else 40.0
        scenes.append({
            "start": start, "end": end,
            "bg": "#7cc3ee", "bg2": "#ffe3b0", "ground": "#e8cf9f", "house": "#f1e4c3",
            "sign": "TERAS PAGI",
            "speaker": CAST[ln["who"]]["name"],
            "subtitle": ln["text"],
            "characters": chars(ln["t"], ln["who"]),
            "props": props(ln["t"]),
        })
    manifest = {
        "format": "renderlokal-paket/1",
        "title": "Tujuh Sendok Hilang",
        "subtitle": "Tujuh hari, tujuh sendok",
        "titleCard": True,
        "width": 1080, "height": 1920, "fps": 24, "bitrate": 16000000,
        "duration": 40.0,
        "audio": "audio.m4a",
        "scenes": scenes,
    }
    with open(os.path.join(WORK, "manifest.json"), "w") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", MIX,
                    "-c:a", "aac", "-b:a", "128k", os.path.join(WORK, "audio.m4a")], check=True)
    readme = ("Paket render RenderLokal: Tujuh Sendok Hilang\n"
              "1. Install RenderLokal.apk di HP.\n"
              "2. Buka aplikasi -> IMPOR PAKET ZIP -> pilih file zip ini.\n"
              "3. Ketuk RENDER PAKET ZIP, pantau log prosesnya di aplikasi.\n"
              "Hasil MP4 masuk Movies/RenderLokal.\n"
              "Catatan: audio contoh ini mix lama (suara masih menyebut nama lama);\n"
              "karakter/subtitle badge sudah nama baru Bagas/Dodi/Citra/Kak Maya.\n")
    out = os.path.join(APP, "contoh-render-tujuh-sendok.zip")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(os.path.join(WORK, "manifest.json"), "manifest.json")
        z.write(os.path.join(WORK, "audio.m4a"), "audio.m4a")
        z.writestr("README.txt", readme)
    print("OK", out, os.path.getsize(out), "byte,", len(scenes), "adegan")

if __name__ == "__main__":
    main()
