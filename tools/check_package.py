#!/usr/bin/env python3
"""Validasi paket render ZIP RenderLokal — cermin normalisasi importer aplikasi v3.2.
Menerima varian paket dari Muse/AI lain:
- manifest.json di root atau folder bersarang; render/config/project.json alternatif
- mode 3d tanpa scenes; engine.html/index.html tanpa mode -> ditebak 3d
- story.json (shots/lines) tanpa manifest; scenes/shots/timeline/segments/clips
- alias fps/resolusi/durasi; durasi dari adegan/frame/audio (audio tidak di-probe di sini)
- tanpa manifest tetapi ada engine+story, atau folder frames/ gambar berurutan
- mode gltf: model.glb/model.gltf ekspor Blender (terdeteksi walau tanpa manifest)
Pakai: python3 tools/check_package.py paket.zip
"""
import json, re, sys, zipfile

AUDIO_EXT = (".m4a", ".wav", ".mp3", ".aac")
IMG_EXT = (".png", ".jpg", ".jpeg", ".webp")

def depth(name): return name.count("/")
def basename(name): return name.rsplit("/", 1)[-1]
def parent(name): return name.rsplit("/", 1)[0] if "/" in name else ""

def find_by_name(names, wanted):
    best, score = None, 10**9
    for n in names:
        for i, w in enumerate(wanted):
            if basename(n).lower() == w:
                s = i * 100 + depth(n)
                if s < score: best, score = n, s
    return best

def find_html(names):
    f = find_by_name(names, ["engine.html", "index.html", "player.html", "render.html", "main.html", "scene.html"])
    if f: return f
    htmls = [n for n in names if n.lower().endswith((".html", ".htm"))]
    return min(htmls, key=depth) if htmls else None

def find_audio(names):
    f = find_by_name(names, ["audio.m4a", "audio.wav", "audio.mp3", "mix.m4a", "mix.wav",
                             "voice.m4a", "voice.wav", "voiceover.m4a", "narration.m4a", "sound.m4a"])
    if f: return f
    cands = [n for n in names if n.lower().endswith(AUDIO_EXT)]
    if not cands: return None
    def score(n):
        b = basename(n).lower(); s = depth(n) * 10
        if "audio" in b or "mix" in b: s -= 5
        elif "voice" in b or "narra" in b: s -= 4
        elif "bgm" in b or "music" in b or "sfx" in b: s += 20
        return s
    return min(cands, key=score)

def trailing_num(name):
    m = re.search(r"(\d+)\.[^.]+$", name)
    return int(m.group(1)) if m else 10**18

def find_frames(names):
    groups = {}
    for n in names:
        if n.lower().endswith(IMG_EXT):
            groups.setdefault(parent(n), []).append(n)
    best, best_score = None, -1
    for par, g in groups.items():
        if len(g) < 2: continue
        numeric = sum(1 for n in g if re.search(r"\d+\.(png|jpe?g|webp)$", n.lower()))
        frame_named = sum(1 for n in g if "frame" in basename(n).lower())
        score = len(g)
        if "frame" in par.lower(): score += 1000
        if frame_named >= max(2, len(g) // 2): score += 500
        if numeric >= max(2, len(g) // 2): score += 250
        if score > best_score: best, best_score = g, score
    if not best: return None
    par = parent(best[0]).lower()
    numeric = sum(1 for n in best if re.search(r"\d+\.(png|jpe?g|webp)$", n.lower()))
    frame_named = sum(1 for n in best if "frame" in basename(n).lower())
    if "frame" not in par and frame_named < 2 and numeric < max(2, len(best) * 3 // 4):
        return None
    return sorted(best, key=lambda n: (trailing_num(n), n.lower()))

def sources(mf):
    out = [mf]
    for k in ("project", "meta", "metadata", "video", "render", "output", "config", "settings", "story"):
        if isinstance(mf.get(k), dict): out.append(mf[k])
    return out

def alias(mf, keys):
    for src in sources(mf):
        for k in keys:
            if k in src and src[k] is not None:
                return src[k]
    return None

def alias_str(mf, keys):
    v = alias(mf, keys)
    if v is None: return ""
    if isinstance(v, dict):
        for k in ("file", "path", "src", "name", "title", "value"):
            if v.get(k): return str(v[k]).strip()
        return ""
    return str(v).strip()

def alias_num(mf, keys, default=0):
    v = alias(mf, keys)
    if v is None: return default
    if isinstance(v, (int, float)): return float(v)
    m = re.search(r"-?\d+(?:\.\d+)?", str(v))
    return float(m.group(0)) if m else default

def scene_time(s, keys):
    for k in keys:
        if k in s and s[k] is not None:
            try: v = float(s[k])
            except Exception: continue
            return v / 1000.0 if k.lower().endswith("ms") else v
    return None

def normalize_scenes(raw):
    items = []
    for item in raw or []:
        if isinstance(item, dict):
            start = scene_time(item, ["start", "startTime", "from", "begin", "t0", "time", "at", "t", "startMs", "start_ms"])
            end = scene_time(item, ["end", "endTime", "to", "until", "t1", "endMs", "end_ms"])
            dur = scene_time(item, ["duration", "dur", "length", "durationMs", "durMs"])
            if start is None: start = items[-1]["end"] if items else 0
            if end is None or end <= start: end = start + (dur if dur and dur > 0 else 2.5)
            items.append({"start": start, "end": end})
        else:
            start = items[-1]["end"] if items else 0
            items.append({"start": start, "end": start + 2.5})
    items.sort(key=lambda s: s["start"])
    for i in range(len(items) - 1):
        if items[i]["end"] > items[i + 1]["start"] + 0.001 and items[i + 1]["start"] > items[i]["start"]:
            items[i]["end"] = items[i + 1]["start"]
    return items

def main(path):
    errors, warnings, notes = [], [], []
    try:
        z = zipfile.ZipFile(path)
    except Exception as e:
        print("ERROR: bukan ZIP valid:", e); return 1
    names = [n for n in z.namelist()
             if not n.startswith("__MACOSX/") and not n.endswith("/") and not n.endswith("/.DS_Store")]
    print("Isi ZIP:")
    for n in names:
        print(" ", n, z.getinfo(n).file_size, "byte")

    manifest_name = find_by_name(names, ["manifest.json"])
    if not manifest_name:
        for alt in ("render.json", "render-manifest.json", "config.json", "project.json", "package.json"):
            cand = find_by_name(names, [alt])
            if not cand: continue
            try:
                test = json.loads(z.read(cand).decode("utf-8"))
            except Exception:
                continue
            if any(k in test for k in ("scenes", "shots", "timeline", "segments", "clips", "lines", "mode", "entry", "model", "gltf", "duration", "durationMs", "fps", "frameRate", "resolution", "title", "project", "video")):
                manifest_name = cand
                notes.append(f"manifest alternatif dipakai: {cand}")
                break
    story_name = find_by_name(names, ["story.json", "storyboard.json", "script.json", "episode.json"])
    html_name = find_html(names)
    frame_seq = find_frames(names)
    audio_found = find_audio(names)
    model_found = find_by_name(names, ["model.glb", "scene.glb", "model.gltf", "scene.gltf", "animasi.glb", "animation.glb"])
    if not model_found:
        cands = [n for n in names if n.lower().endswith((".glb", ".gltf"))]
        if cands:
            model_found = min(cands, key=lambda n: (depth(n), 0 if n.lower().endswith(".glb") else 1))
    if model_found: notes.append(f"model glTF terdeteksi: {model_found}")

    mf, synthesized = {}, False
    if manifest_name:
        prefix = parent(manifest_name) + "/" if parent(manifest_name) else ""
        if prefix: notes.append(f"paket di folder bersarang: {prefix}")
        try:
            mf = json.loads(z.read(manifest_name).decode("utf-8"))
        except Exception as e:
            warnings.append(f"manifest tidak valid ({e}) — disintesis dari file lain")
            mf, synthesized = {}, True
    else:
        synthesized = True
        tops = {n.split("/")[0] for n in names if "/" in n}
        prefix = (next(iter(tops)) + "/") if len(tops) == 1 and all("/" in n for n in names) else ""
        notes.append("manifest.json tidak ada — disintesis dari file yang ditemukan"
                     + (f", root ditebak {prefix or './'}" if True else ""))
    story = None
    if story_name:
        try:
            story = json.loads(z.read(story_name).decode("utf-8"))
            notes.append(f"story ditemukan: {story_name}")
            for k in ("title", "subtitle", "fps", "duration", "size", "width", "height"):
                mf.setdefault(k, story.get(k)) if k in story else None
        except Exception as e:
            warnings.append(f"story tidak valid JSON: {e}")

    title = alias_str(mf, ["title", "name", "judul", "projectTitle", "episodeTitle"]) \
        or (story or {}).get("title", "") or "Paket Render"
    w = int(round(alias_num(mf, ["width", "w"])))
    h = int(round(alias_num(mf, ["height", "h"])))
    res = alias(mf, ["resolution", "size", "dimensions", "canvasSize", "outputSize"])
    if (w <= 0 or h <= 0) and isinstance(res, list) and len(res) >= 2:
        w, h = int(res[0]), int(res[1])
    elif (w <= 0 or h <= 0) and isinstance(res, dict):
        w, h = int(res.get("width", res.get("w", 0))), int(res.get("height", res.get("h", 0)))
    elif (w <= 0 or h <= 0) and res is not None:
        m = re.search(r"(\d+)\s*[x×]\s*(\d+)", str(res))
        if m: w, h = int(m.group(1)), int(m.group(2))
    if w <= 0 or h <= 0:
        w, h = 1080, 1920; notes.append("resolusi tidak ada — default 1080x1920")
    if w % 2: w += 1
    if h % 2: h += 1
    orient = alias_str(mf, ["orientation", "orientasi"]).lower()
    if ("landscape" in orient or "horizontal" in orient) and w < h:
        w, h = h, w; notes.append(f"orientasi landscape — resolusi ditukar jadi {w}x{h}")
    elif ("portrait" in orient or "vertical" in orient) and w > h:
        w, h = h, w; notes.append(f"orientasi portrait — resolusi ditukar jadi {w}x{h}")
    orientation = "landscape" if w > h else ("portrait" if w < h else "persegi")
    fps = int(round(alias_num(mf, ["fps", "frameRate", "framerate", "frame_rate", "framesPerSecond"]))) or (24 if frame_seq else 30)
    if fps > 60:
        warnings.append(f"fps {fps} dibatasi ke 60"); fps = 60

    raw_scenes = alias(mf, ["scenes", "shots", "timeline", "segments", "clips"])
    scenes_key = "scenes" if isinstance(mf.get("scenes"), list) else ("shots/timeline/segments/clips" if raw_scenes else "")
    if not isinstance(raw_scenes, list) and story:
        raw_scenes = story.get("scenes") or story.get("shots")
        if raw_scenes: scenes_key = "story.shots/scenes"
    scenes = normalize_scenes(raw_scenes) if isinstance(raw_scenes, list) else []
    lines = alias(mf, ["lines", "dialogue", "dialogues", "subtitles"])
    if not isinstance(lines, list) and story:
        lines = story.get("lines")
    if not scenes and isinstance(lines, list) and lines:
        scenes = normalize_scenes(lines); scenes_key = "lines/dialogue"
    if scenes and scenes_key != "scenes":
        notes.append(f"adegan dari kunci alternatif: {scenes_key} ({len(scenes)} adegan)")

    audio_rel = alias_str(mf, ["audio", "audioFile", "sound", "voice", "voiceover", "narration", "music"])
    audio_name = None
    if audio_rel:
        if prefix + audio_rel in names: audio_name = prefix + audio_rel
        else:
            audio_name = find_by_name(names, [basename(audio_rel).lower()])
            if audio_name: notes.append(f"audio '{audio_rel}' ditemukan di {audio_name}")
            else: warnings.append(f"audio '{audio_rel}' tidak ada — dicari file audio lain")
    if not audio_name: audio_name = audio_found
    if audio_name: notes.append(f"audio terdeteksi: {audio_name}")
    else: warnings.append("tanpa audio — video akan bisu")

    entry_rel = alias_str(mf, ["entry", "html", "entryHtml", "main", "index", "engine", "entryFile"])
    entry_name = None
    if entry_rel and entry_rel.lower().endswith((".html", ".htm")):
        if prefix + entry_rel in names: entry_name = prefix + entry_rel
        else: entry_name = find_by_name(names, [basename(entry_rel).lower()])
    if not entry_name: entry_name = html_name
    html_looks_3d = False
    if entry_name:
        notes.append(f"entry HTML terdeteksi: {entry_name}")
        html = z.read(entry_name).decode("utf-8", "replace")
        low = html.lower()
        html_looks_3d = "RenderLokal3D" in html or "three" in low or "webgl" in low or "<canvas" in low
        if "RenderLokal3D" not in html:
            warnings.append("entry HTML tidak punya window.RenderLokal3D — render 3D mungkin gagal di init")
        if "cdn.jsdelivr" in html or "https://cdn" in html:
            warnings.append("entry 3d masih merujuk CDN — aplikasi memblokir jaringan, inline-kan")

    model_rel = alias_str(mf, ["model", "modelFile", "gltf", "glb", "file3d", "modelPath", "mesh"])
    model_name = None
    if model_rel and model_rel.lower().endswith((".glb", ".gltf")):
        if prefix + model_rel in names: model_name = prefix + model_rel
        else:
            model_name = find_by_name(names, [basename(model_rel).lower()])
            if model_name: notes.append(f"model '{model_rel}' ditemukan di {model_name}")
            else: warnings.append(f"model '{model_rel}' tidak ada — dicari file .glb/.gltf lain")
    if not model_name: model_name = model_found
    if model_name:
        data = z.read(model_name)
        if model_name.lower().endswith(".glb"):
            if data[:4] != b"glTF": errors.append(f"{model_name} bukan GLB valid (magic glTF tidak ada)")
            elif len(data) >= 20:
                import struct
                clen, ctype = struct.unpack_from("<I4s", data, 12)
                if ctype == b"JSON":
                    try:
                        g = json.loads(data[20:20+clen].decode("utf-8"))
                        anims = [a.get("name", "?") for a in g.get("animations", [])]
                        notes.append(f"GLB valid: generator={g.get('asset',{}).get('generator','?')} "
                                     f"animasi={anims or 'tidak ada'} node={len(g.get('nodes',[]))} mesh={len(g.get('meshes',[]))}")
                    except Exception as e: warnings.append(f"chunk JSON GLB tidak terbaca: {e}")
        else:
            try:
                g = json.loads(data.decode("utf-8"))
                anims = [a.get("name", "?") for a in g.get("animations", [])]
                notes.append(f"glTF valid: asset {g.get('asset',{}).get('version','?')} animasi={anims or 'tidak ada'}")
                for buf in g.get("buffers", []):
                    uri = buf.get("uri", "")
                    if uri and not uri.startswith("data:"):
                        cand = (parent(model_name) + "/" + uri).lstrip("/")
                        if cand not in names and not find_by_name(names, [basename(uri).lower()]):
                            errors.append(f"buffer eksternal glTF tidak ada di ZIP: {uri}")
            except Exception as e: errors.append(f"{model_name} bukan JSON glTF valid: {e}")

    mode_raw = alias_str(mf, ["mode", "type", "renderMode", "engineType", "kind"]).lower()
    mode = ""
    if any(k in mode_raw for k in ("gltf", "glb", "blender")): mode = "gltf"
    elif any(k in mode_raw for k in ("3d", "three", "webgl", "html", "webview")): mode = "3d"
    elif any(k in mode_raw for k in ("frame", "image", "sequence")): mode = "frames"
    elif any(k in mode_raw for k in ("2d", "canvas", "scene")): mode = "2d"
    elif mode_raw: warnings.append(f"mode '{mode_raw}' tidak dikenal — ditebak dari isi ZIP")
    if not mode:
        if model_name: mode = "gltf"
        elif entry_name and (html_looks_3d or not scenes): mode = "3d"
        elif scenes: mode = "2d"
        elif frame_seq: mode = "frames"
        elif entry_name: mode = "3d"
        if mode: notes.append(f"mode ditebak dari isi ZIP: {mode}")
    if mode == "gltf" and not model_name:
        mode = "3d" if entry_name else ("2d" if scenes else ("frames" if frame_seq else mode))
        notes.append(f"mode gltf tanpa model — beralih ke {mode}")
    if mode == "3d" and not entry_name:
        mode = "2d" if scenes else ("frames" if frame_seq else mode)
        notes.append(f"mode 3d tanpa entry — beralih ke {mode}")
    if mode == "2d" and not scenes:
        mode = "3d" if entry_name else ("frames" if frame_seq else mode)
        notes.append(f"mode 2d tanpa adegan — beralih ke {mode}")
    if mode == "frames" and not frame_seq:
        mode = "2d" if scenes else ("3d" if entry_name else mode)

    dur = alias_num(mf, ["duration", "durationSec", "durationSeconds", "length", "totalDuration", "runtime"])
    if dur <= 0:
        dur_ms = alias_num(mf, ["durationMs", "duration_ms", "lengthMs"])
        if dur_ms > 0: dur = dur_ms / 1000.0
    if dur <= 0 and scenes:
        dur = max(s["end"] for s in scenes); notes.append(f"durasi dari adegan terakhir: {dur}s")
    if dur <= 0 and mode == "frames" and frame_seq:
        dur = len(frame_seq) / fps; notes.append(f"durasi dari jumlah frame/{fps}fps: {dur}s")
    if dur <= 0 and audio_name:
        warnings.append("durasi tidak ada — aplikasi mengambil dari audio saat impor")
        dur = 10
    if dur <= 0:
        dur = 10; warnings.append("durasi tidak diketahui — aplikasi memakai 10 detik")
    if dur > 600:
        warnings.append(f"durasi {dur}s dibatasi ke 600s"); dur = 600

    if not (144 <= w <= 2160 and 144 <= h <= 3840):
        errors.append(f"width/height tidak valid: {w}x{h}")
    if mode == "2d" and not scenes:
        errors.append("tidak ada adegan yang bisa dirender")
    if mode == "3d" and not entry_name:
        errors.append("mode 3d tanpa entry HTML")
    if mode == "gltf" and not model_name:
        errors.append("mode gltf tanpa model .glb/.gltf")
    if mode == "frames" and not frame_seq:
        errors.append("mode urutan frame tanpa gambar berurutan")
    if not mode:
        errors.append("paket tidak didukung. Yang bisa: manifest+scenes/shots, engine.html/index.html "
                      "mode 3D, model.glb/.gltf Blender, story.json, atau folder frames/. "
                      "Isi ditemukan: " + ", ".join(names[:30]))

    print(f"\nTerdeteksi: {title} | mode={mode or '?'} | {w}x{h} @{fps}fps {dur}s | "
          f"{len(scenes)} adegan | entry={entry_name or '-'} | model={model_name or '-'} | "
          f"frame={len(frame_seq) if frame_seq else 0} | audio={audio_name or '-'}"
          + (" | manifest sintesis" if synthesized else ""))
    for n in notes: print("NOTE :", n)
    for wmsg in warnings: print("WARN :", wmsg)
    for emsg in errors: print("ERROR:", emsg)
    print("HASIL:", "GAGAL" if errors else "OK — siap dirender di RenderLokal")
    return 1 if errors else 0

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__); sys.exit(2)
    sys.exit(main(sys.argv[1]))
