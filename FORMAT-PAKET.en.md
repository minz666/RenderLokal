# RenderLokal Render Package Format — Production Standard

[Bahasa Indonesia](FORMAT-PAKET.md) · [English](FORMAT-PAKET.en.md) · [简体中文](FORMAT-PAKET.zh-CN.md)

**Fixed workflow (Abe's decision, 31 Dec 2026):** every time a story is finished,
Muse sends a **render package ZIP file**; Abe downloads the ZIP and
renders it himself in the **RenderLokal** app on his Android phone. Muse does not
render the final MP4 on a server/VM unless Abe asks otherwise. The render process log
is shown in the app (log panel + Copy/Share log buttons).

## ZIP contents

```
paket-<title>.zip
├── manifest.json      (required, at the ZIP root or one folder inside it)
├── audio.m4a          (optional but recommended; all audio formats accepted —
│                       WAV any bit depth/MP3/M4A/OGG/FLAC — audio.m4a AAC is safest)
├── README.txt         (optional: notes for Abe)
└── assets/*.png|jpg   (optional: background image per scene)
```

ZIP file name: `render-<title-slug>.zip`, e.g. `contoh-render-tujuh-sendok.zip`.

## manifest.json

```json
{
  "format": "renderlokal-paket/1",
  "title": "Tujuh Sendok Hilang",
  "subtitle": "Tujuh hari, tujuh sendok",
  "titleCard": true,
  "width": 1080, "height": 1920, "fps": 24,
  "bitrate": 16000000,
  "duration": 40.0,
  "audio": "audio.m4a",
  "scenes": [
    {
      "start": 0.0, "end": 3.05,
      "bg": "#7cc3ee", "bg2": "#ffe3b0", "ground": "#e8cf9f", "house": "#f1e4c3",
      "sign": "TERAS PAGI",
      "image": "assets/latar.png",
      "speaker": "Bagas",
      "subtitle": "Sendok di rumah gue berkurang satu tiap pagi.",
      "characters": [
        {"name": "Bagas", "x": 0.32, "y": 0.90, "scale": 1.0, "pose": "wave",
         "shirt": "#14b8a6", "pants": "#c2a878", "skin": "#ffd6b2",
         "hair": "#f97316", "head": "cap"}
      ],
      "props": [
        {"type": "table", "x": 0.5, "y": 0.90, "scale": 1.5},
        {"type": "pot", "x": 0.2, "y": 0.90, "scale": 0.62}
      ]
    }
  ]
}
```

### Manifest fields

| Field | Required | Description |
|---|---|---|
| `title` | yes | Title; becomes the output file name (slug) + title card |
| `subtitle` | no | Title card subtitle |
| `titleCard` | no | `true` = title card for the first 1.8 s (default true) |
| `width`/`height` | no | Initial default for the app's resolution choice (720×1280 / 1080×1920); Abe's choice overrides it |
| `fps` | no | Initial default for the app's frame rate choice (24/30/60); Abe's choice overrides it |
| `bitrate` | no | Default 16 Mbps (1080) / 8 Mbps |
| `duration` | yes | Seconds, >0 and ≤600; match the audio duration |
| `audio` | no | Audio file name in the ZIP; without it the video is silent |
| `scenes` | yes | List of scenes, in time order, non-overlapping |

### Scene fields

| Field | Description |
|---|---|
| `start`/`end` | Seconds; `end > start`. Time gaps use the last scene |
| `bg`/`bg2` | Sky gradient colors (hex) |
| `ground`/`house` | Ground / background house wall colors |
| `sign` | Diegetic sign text at the top (e.g. "TERAS PAGI") |
| `image` | Background image from the ZIP (overrides the procedural background) |
| `speaker` | Speaker badge name above the subtitle |
| `subtitle` | This scene's subtitle text (one dialogue line per scene) |
| `characters[]` | `name, x, y, scale, pose, shirt, pants, skin, hair, head` |
| `props[]` | `type, x, y, scale, label` |

Coordinates `x`/`y` are screen fractions 0–1 (`y` = the ground line under the
character/prop's feet, 0.90 is typical). `scale` 1.0 = character ≈34% of screen width.

- `pose`: `bob` (idle), `wave`, `cheer`, `sit`
- `head`: `cap`, `hijab`, `ponytail`, or empty (default hair)
- `props.type`: `pot` (chili pot with spoon label), `spoon`, `chili`, `table`,
  `tree`, `lantern`, `sign` (+`label`), `box` (+`label`)

### Audio

- **`.m4a` AAC** — recommended: passthrough without re-encoding, small file.
  Make it from the final mix: `ffmpeg -i mix.wav -c:a aac -b:a 128k audio.m4a`
- **All audio formats accepted**: WAV any bit depth (8/16/24/32 + float),
  MP3, M4A/AAC, OGG Vorbis/Opus, FLAC, and other formats whose codec
  the phone supports — decoded then encoded to AAC on the phone. `audio.m4a` AAC
  remains the safest.
- Audio must already be the final mix (voice + ducked BGM + SFX far below the voice),
  with duration equal to `duration`.

## How Abe renders

1. Download the package ZIP + `RenderLokal.apk` (install once).
2. Open RenderLokal → **IMPOR PAKET ZIP** (Import ZIP Package) → pick the ZIP.
3. The only choices are **resolution** (720×1280 / 1080×1920) and **frame rate**
   (24/30/60 fps); manifest values are the initial defaults, Abe's choices override them
   and are recorded in the log. Check the package info → **RENDER PAKET ZIP**.
4. Watch the **⏱ render time** (elapsed, estimated remaining/ETA, speed in
   frames/sec) and the **process log** in the bottom panel (import, unzip, validation,
   encoder, frames/ETA, muxer, output path, errors if any). The log can be copied/
   shared, and is saved as `<output>-log.txt` beside the MP4.
   Rendering runs in the **background** (foreground service + progress notification
   with percent/ETA + Cancel button + wake lock): the app may be minimized,
   the screen may turn off. Android 13+ will ask for notification permission.
5. The MP4 output is in **Movies/RenderLokal**, appearing in the gallery.

## Validation before sending (required for Muse)

```bash
python3 tools/check_package.py render-<title>.zip
```

The checker mirrors the app's parser: manifest present & valid, dimensions/fps/
duration sane, scenes in order, audio/assets actually present in the ZIP.
Never send a ZIP that has not passed the checker.

## Honest limitations

- The app's renderer draws 2D Canvas scenes (blocky characters, procedural sets,
  props, subtitles) then hardware-encodes — **not** an exact Three.js render
  like the kacaurus-final kit. Its look is an interpretation of the package,
  not the same frames.
- Not yet tested on a physical phone; if it errors, the in-app log is the first
  evidence sent back to Muse to fix.
- One package = one video; a 3-part format = three separate ZIPs.

## Three.js 3D mode (v3.0)

3D package: manifest `"mode": "3d"`, `"entry": "engine.html"`, no `scenes`.
The ZIP contains a self-contained `engine.html` (Three.js + font inlined as data URLs,
story embedded — the app blocks all networking) + audio as usual.
Every file referenced by `engine.html` (models, textures, fonts) must be inlined
or included in the ZIP in the `assets/` folder at exactly the referenced path —
a package referencing a missing file is rejected by the app before rendering
(the import package check names the missing file).
The app loads the entry in a WebView (phone GPU), then requests deterministic
frames by time through a JS bridge; frame bitmaps go into the same hardware encoder,
with the same log/ETA/background behavior. User choices remain only resolution +
frame rate; the chosen resolution determines the engine canvas size.

Entry contract:

```js
window.RenderLokal3D = {
  async init(width, height, fps) { /* build the scene; return info */ },
  async renderFrame(t) { /* return a jpeg/png dataURL of the frame at time t seconds */ }
};
```

Build a package from a kacaurus-final project:

```bash
python3 tools/buat_paket_3d.py <project-folder> <audio.m4a> render-<title>-3d.zip
python3 tools/check_package.py render-<title>-3d.zip
```

Example: `contoh-render-3d-tujuh-sendok.zip` (kacaurus-final engine +
Tujuh Sendok story + mix audio). Engine credit/watermark unchanged.

3D mode limitations: not yet tested on a physical phone; speed depends on the phone's
WebView GPU + JPEG/base64 frame capture overhead per frame; background rendering
via foreground service keeps running, but some phones may pause the WebView when
the app is minimized/screen off — if frames stop, the log shows a frame
timeout and rendering needs to be repeated with the app in front.

## Package variants accepted by the importer (v3.2)

The importer is no longer rigid about one manifest shape. Accepted:

- `manifest.json` at the ZIP root **or in a nested folder** (one wrapper folder).
- Alternative manifests `render.json` / `render-manifest.json` / `config.json` /
  `project.json` if their contents really are a render manifest.
- 3D mode **without `scenes`**; `engine.html` / `index.html` / `player.html`
  without a `mode` field is guessed as 3D mode (the `window.RenderLokal3D` contract is still required).
- Scenes from the keys `scenes`, `shots`, `timeline`, `segments`, or `clips`;
  dialogue from `lines` / `dialogue`. Scene times accept
  `start/end`, `t/dur`, `startMs/endMs`, or sequential order.
- `story.json` alone (kacaurus format: `shots` + `lines`) without a manifest —
  a manifest is synthesized, 2D scenes built from shots/lines.
- No manifest but `engine.html` + `story.json` present — a manifest is synthesized,
  3D mode.
- A `frames/` folder of sequential images (`frame_0001.png` etc.) — frame
  sequence mode, duration = frame count / fps (default 24 fps).
- Field aliases: `frameRate`/`frame_rate`, `resolution: "1080x1920"` or
  `size: [1080,1920]`, `durationSec`/`durationMs`, `audioFile`/`voice`,
  `judul`, fields nested under `project`/`video`/`render`/`output`.
- Missing duration is taken from the last scene, frame count, or audio.
- Audio/entry with a wrong path is searched by file name across the whole ZIP;
  truly missing audio is only a warning (silent render),
  not an import failure.
- If a ZIP is truly unsupported, an Indonesian error message
  names the file contents found and the formats that can be rendered.
- The import log shows detected files, detected mode, entry/audio/scenes.

The in-app 3D preview uses a full 9:16 aspect ratio (width follows the
screen, height = width×16/9 capped at 72% of screen height, centered) so it is
not cropped on any screen size.

## Blender glTF/GLB mode (v3.6)

3D animation package from Blender: manifest `"mode": "gltf"`, `"model": "model.glb"`,
no `scenes`/`engine.html`. The app bundles an offline Three.js + GLTFLoader player
inside the APK; the ZIP only needs the model + manifest + audio:

```
render-<title>-gltf.zip
├── manifest.json
├── model.glb        (or .gltf + .bin + textures)
└── audio.m4a        (optional)
```

```json
{
  "title": "Bianglala GLB",
  "mode": "gltf",
  "model": "model.glb",
  "width": 1080, "height": 1920, "fps": 24,
  "duration": 6.0,
  "audio": "audio.m4a",
  "animation": "Putar",
  "background": {"top": "#2b2a5e", "bottom": "#7a4a7e"},
  "lines": [{"start": 0.4, "end": 2.8, "speaker": "Bagas", "text": "Halo!"}]
}
```

Special fields: `model` (required in this mode), `animation` (Blender clip name;
without it all clips play; the animation loops if `duration` is longer,
`loop:false` to stop at the last frame), `camera` (empty = the Blender scene camera
if present, otherwise auto-fit; `"autofit"` forces auto-fit; `"scene"`
forces the Blender camera; or an object `{position:[x,y,z], target:[x,y,z], fov}`),
`background` (hex or `{top,bottom}` gradient), `lines` (optional subtitles),
`timeOffset`, `exposure`. A `.glb`/`.gltf` model in the ZIP is **detected automatically
even without a manifest** (duration then comes from the audio or defaults to 10 seconds).

Never send a raw Blender project (`.blend`, scene Python script) as a
package — the phone has no Blender, and such a ZIP is rejected by the app with
a GLB export explanation. Blender animations are always exported to GLB first.

### Exporting from Blender

1. File → Export → **glTF 2.0 (.glb/.gltf)**, format **glTF Binary (.glb)**
   (one file, textures packed in).
2. Check **Apply Modifiers**; include **Animations** (the actions to
   play; give them clear names, reference them in the `animation` field).
3. Materials: simple Principled BSDF + image textures. Complex shader nodes,
   volumetrics, and physics **do not carry over** to glTF — bake if needed.
4. The Blender camera + lights carry over; without lights, the app adds default
   lights. Scale/position are free — auto-fit frames the whole model.
5. ZIP `model.glb` + `manifest.json` + `audio.m4a`, validate:
   `python3 tools/check_package.py render-<title>-gltf.zip`

Example: `contoh-render-gltf-bianglala.zip` (Ferris wheel + waving character,
"Putar" animation, 6 seconds). Limitations: speed depends on the phone's WebView GPU;
compressed Draco/KTX2 is not yet supported by the player (export without Draco compression).

### Portrait & landscape orientation (v3.6)

All modes (2d/3d/gltf/frames) accept portrait and landscape manifests.
Resolution choices in the app: 720×1280 / 1080×1920 (portrait) and
1280×720 / 1920×1080 (landscape) — still only resolution + frame rate choices.
The preview follows the package/choice orientation (full 9:16 or 16:9, not
cropped) and the log records the orientation. The field `"orientation": "landscape"`
may be used; if the manifest resolution is still portrait, the app swaps it.
