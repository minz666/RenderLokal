# RenderLokal

[Bahasa Indonesia](README.md) · [English](README.en.md) · [简体中文](README.zh-CN.md)

**Render videos directly on your Android phone, no server needed.**

RenderLokal is an Android app that renders a video package in the form of
a ZIP file into an MP4, entirely on the user's phone. The app uses the
phone's hardware encoder (MediaCodec AVC + MediaMuxer), so there is no
package upload, no server queue, and no rendering cost.

Perfect for an AI workflow: the AI creates the story and packages it as a
single ZIP file, the user downloads that ZIP, and RenderLokal renders the
video on the phone.

- Version: **1.0** · package `com.minz.render` · Android 6.0+
- License: [MIT](LICENSE)

## Screenshots

| Rendering in progress | Render successful |
|---|---|
| ![Rendering in progress](docs/screenshots/render-berjalan.png) | ![Render successful](docs/screenshots/render-berhasil.png) |

The example above: a 97.8-second story video, 1080×1920, 24 fps, 2,347
frames, rendered on the phone in 4 minutes 59 seconds. While rendering,
the app shows a preview, elapsed time, estimated remaining time (ETA),
frames-per-second speed, and a process log you can scroll through to
inspect.

## Features

- **Import a ZIP package** — one ZIP = one video.
- **Three render modes**:
  - **3D Three.js** — a self-contained `engine.html` runs in the phone's
    GPU WebView, frames are captured per timestamp deterministically.
  - **glTF/GLB Blender** — models and animations exported from Blender
    are played by a Three.js + GLTFLoader player bundled offline.
  - **2D** — scenes from `manifest.json` drawn with Canvas.
  - A `frames/` folder of sequential images is also accepted.
- **Only two options**: resolution (720×1280 / 1080×1920 portrait,
  1280×720 / 1920×1080 landscape) and frame rate (24/30/60 fps).
  Defaults follow the package manifest.
- **Background rendering** — foreground service, progress notification
  with ETA and a cancel button, plus a wake lock. The app can be
  minimized while rendering.
- **In-app process log** — import, validation, encoder, frame progress,
  and failure causes are shown clearly. The log is also saved next to the MP4.
- **Clear result** — RENDER BERHASIL / GAGAL / DIBATALKAN (succeeded /
  failed / cancelled) banner, MP4 saved to `Movies/RenderLokal` and
  visible in the gallery.
- **Language and theme follow the device** (Indonesian/English, light/dark).
- **Update check** — automatically when the app opens and manually via
  the **CEK UPDATE** button, based on `version.json` in this repo.

## How to use

1. Download the render package ZIP file.
2. Open RenderLokal, tap **IMPOR PAKET ZIP**, pick the ZIP.
3. Choose the resolution and frame rate.
4. Tap **RENDER**, watch the progress and its log.
5. Done — open or share the video directly from the app.

## Install

Download `RenderLokal.apk` from the
[Releases](https://github.com/minz666/RenderLokal/releases) page, then open
the file. Because the APK is distributed directly outside the Play Store,
Android will ask for *install unknown apps* permission for the app that
opens the APK — allow it, install, done. That permission can be turned
off again afterwards.

On Android 13+, the app asks for notification permission for background
render progress. Without that permission rendering still works, only the
notification won't appear.

## Package format

```
paket-render.zip
├── manifest.json   title, mode, duration, default resolution/fps, audio
├── audio.m4a       final audio (AAC)
└── engine.html     3D mode — or model.glb for glTF mode
```

The full specification, including the 3D mode JavaScript contract
(`window.RenderLokal3D.init/renderFrame`), the 2D scene shape, and the
Blender export guide, is in [FORMAT-PAKET.md](FORMAT-PAKET.en.md).

## Prompt for other AI / Muse

Copy this block to the AI that creates the story, so the package it sends
matches the RenderLokal format right away:

```text
From now on, every time you finish creating a story/animation, don't
render the video. Send me one render package ZIP file that matches my
RenderLokal app format, with exactly this structure:

paket-render.zip
├── manifest.json
├── engine.html
└── audio.m4a

manifest.json contents:
{
  "title": "Story Title",
  "mode": "3d",
  "entry": "engine.html",
  "width": 1080,
  "height": 1920,
  "fps": 24,
  "bitrate": 16000000,
  "duration": 40.0,
  "audio": "audio.m4a"
}

engine.html requirements:
1. One self-contained HTML file. All JavaScript, Three.js, fonts, story
   JSON, and assets must be inlined into that file. Loading anything
   from the internet/CDN is FORBIDDEN — the app blocks all network
   requests.
2. It must provide exactly this contract:
   window.RenderLokal3D = {
     init: function(width, height, fps) { ... },
     renderFrame: function(t) { ... }
   }
3. init(width, height, fps) prepares a canvas of exactly the width x
   height given by the app.
4. renderFrame(t) draws the frame at time t seconds deterministically
   (same frame for the same t, not dependent on wall clock /
   requestAnimationFrame), then returns a JPEG data URL from the
   canvas, e.g.:
   return canvas.toDataURL('image/jpeg', 0.92);
5. Subtitles, speaker name badges, and the title card are drawn inside
   the canvas, not as HTML elements outside the canvas.
6. duration in the manifest must equal the audio duration and the end
   of the last scene.
7. audio.m4a contains the final mixed character voices + BGM + SFX
   (SFX far below the voices), AAC format.
8. Character names and outfits must be a new identity, not the original
   names/outfits of characters from any kit/channel.
9. Don't include a frames/ folder with thousands of images. Just
   engine.html + manifest.json + audio.m4a.
10. Once the ZIP is ready, state the title, duration, fps, resolution,
    and ZIP size. I will render it myself on my phone.
11. Every file referenced by engine.html (models, textures, fonts) MUST
    be inlined into engine.html, or included inside the ZIP in the
    assets/ folder with exactly the referenced path. A package that
    references a missing file will be rejected by the app before
    rendering.
12. DON'T send a Blender project (.blend, scene Python script) — the
    phone doesn't have Blender. Export Blender animations to GLB first,
    then package them in gltf mode, or rebuild them as engine.html.
13. Audio can be any format (WAV/MP3/M4A/OGG/FLAC), but AAC audio.m4a
    remains the safest.
```

If the AI can't do 3D mode, the alternative is 2D scene mode: a manifest
without `mode`/`entry`, but it must have `scenes` containing a list of
scenes `{start, end, bg, sign, speaker, subtitle, characters, props}` —
the important thing is `scenes` must not be empty. Details are in
[FORMAT-PAKET.md](FORMAT-PAKET.en.md).

## Privacy

- No account and no ads.
- The ZIP package and resulting MP4 are **never uploaded** — rendering is
  fully local, and the 3D engine inside the package has its network blocked.
- The update check only fetches `version.json` from this repo.
- Anonymous user statistics: at most once a day the app sends a locally
  generated random UUID, the app version, and the word `"android"` to the
  owner's server to count total users. No name, email, location, or
  package contents; the server does not store IP addresses.

## Building from source

No Gradle and no Google Android SDK, just open-source Ubuntu packages:

```bash
sudo apt install default-jdk-headless aapt apksigner zipalign \
  dalvik-exchange libandroid-23-java
./build.sh
```

The result is `RenderLokal.apk` in the project root.

## Notes

Render speed depends on the phone's GPU and hardware encoder. Long
renders can slow down due to heat, and phones with aggressive battery
savers may need to give RenderLokal a battery exception. Swiping the app
from recents will stop a running render.

Version history: [CHANGELOG.md](CHANGELOG.md)
