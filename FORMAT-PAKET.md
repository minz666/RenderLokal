# Format Paket Render RenderLokal — Standar Produksi

[Bahasa Indonesia](FORMAT-PAKET.md) · [English](FORMAT-PAKET.en.md) · [简体中文](FORMAT-PAKET.zh-CN.md)

**Workflow tetap (keputusan Abe, 31 Des 2026):** setiap selesai membuat cerita,
Muse mengirim **file ZIP paket render**; Abe men-download ZIP itu dan
me-render sendiri di aplikasi **RenderLokal** di HP Android-nya. Muse tidak
me-render MP4 final di server/VM kecuali Abe minta lain. Log proses render
tampil di aplikasi (panel log + tombol Salin/Bagikan log).

## Isi ZIP

```
paket-<judul>.zip
├── manifest.json      (wajib, di root ZIP atau satu folder di dalamnya)
├── audio.m4a          (opsional tapi dianjurkan; semua format audio diterima —
│                       WAV semua bit/MP3/M4A/OGG/FLAC — audio.m4a AAC paling aman)
├── README.txt         (opsional: catatan untuk Abe)
└── assets/*.png|jpg   (opsional: gambar latar per adegan)
```

Nama file ZIP: `render-<slug-judul>.zip`, contoh `contoh-render-tujuh-sendok.zip`.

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

### Field manifest

| Field | Wajib | Keterangan |
|---|---|---|
| `title` | ya | Judul; jadi nama file hasil (slug) + kartu judul |
| `subtitle` | tidak | Subjudul kartu judul |
| `titleCard` | tidak | `true` = kartu judul 1,8 dtk pertama (default true) |
| `width`/`height` | tidak | Default awal pilihan resolusi aplikasi (720×1280 / 1080×1920); pilihan Abe menimpanya |
| `fps` | tidak | Default awal pilihan frame rate aplikasi (24/30/60); pilihan Abe menimpanya |
| `bitrate` | tidak | Default 16 Mbps (1080) / 8 Mbps |
| `duration` | ya | Detik, >0 dan ≤600; samakan dengan durasi audio |
| `audio` | tidak | Nama file audio di ZIP; tanpa ini video bisu |
| `scenes` | ya | Daftar adegan, urut waktu, tidak tumpang tindih |

### Field adegan

| Field | Keterangan |
|---|---|
| `start`/`end` | Detik; `end > start`. Celah waktu memakai adegan terakhir |
| `bg`/`bg2` | Warna gradasi langit (hex) |
| `ground`/`house` | Warna tanah / dinding rumah latar |
| `sign` | Teks papan diegetik di atas (mis. "TERAS PAGI") |
| `image` | Gambar latar dari ZIP (menimpa latar gambar prosedural) |
| `speaker` | Nama badge pembicara di atas subtitle |
| `subtitle` | Teks subtitle adegan ini (satu baris dialog per adegan) |
| `characters[]` | `name, x, y, scale, pose, shirt, pants, skin, hair, head` |
| `props[]` | `type, x, y, scale, label` |

Koordinat `x`/`y` adalah fraksi layar 0–1 (`y` = garis tanah kaki karakter/prop,
0,90 lazim). `scale` 1,0 = karakter ±34% lebar layar.

- `pose`: `bob` (idle), `wave`, `cheer`, `sit`
- `head`: `cap`, `hijab`, `ponytail`, atau kosong (rambut bawaan)
- `props.type`: `pot` (pot cabai berlabel sendok), `spoon`, `chili`, `table`,
  `tree`, `lantern`, `sign` (+`label`), `box` (+`label`)

### Audio

- **`.m4a` AAC** — dianjurkan: passthrough tanpa encode ulang, file kecil.
  Buat dari mix final: `ffmpeg -i mix.wav -c:a aac -b:a 128k audio.m4a`
- **Semua format audio diterima**: WAV semua bit (8/16/24/32 + float),
  MP3, M4A/AAC, OGG Vorbis/Opus, FLAC, dan format lain yang codec-nya
  didukung HP — di-decode lalu encode AAC di HP. `audio.m4a` AAC tetap
  paling aman.
- Audio harus sudah mix final (voice + BGM ducking + SFX jauh di bawah suara),
  durasi sama dengan `duration`.

## Cara Abe render

1. Download ZIP paket + `RenderLokal.apk` (sekali install saja).
2. Buka RenderLokal → **IMPOR PAKET ZIP** → pilih ZIP-nya.
3. Pilihan hanya **resolusi** (720×1280 / 1080×1920) dan **frame rate**
   (24/30/60 fps); nilai manifest jadi default awal, pilihan Abe menimpanya
   dan dicatat di log. Cek info paket → **RENDER PAKET ZIP**.
4. Pantau **⏱ waktu render** (berjalan/elapsed, estimasi sisa/ETA, kecepatan
   frame/dtk) dan **log proses** di panel bawah (impor, unzip, validasi,
   encoder, frame/ETA, muxer, path hasil, error bila ada). Log bisa disalin/
   dibagikan, dan tersimpan sebagai `<hasil>-log.txt` di samping MP4.
   Render jalan di **background** (foreground service + notifikasi progres
   persen/ETA + tombol Batalkan + wake lock): aplikasi boleh diminimalkan,
   layar boleh mati. Android 13+ akan meminta izin notifikasi.
5. Hasil MP4 di **Movies/RenderLokal**, muncul di galeri.

## Validasi sebelum kirim (wajib untuk Muse)

```bash
python3 tools/check_package.py render-<judul>.zip
```

Checker mencerminkan parser aplikasi: manifest ada & valid, dimensi/fps/
durasi masuk akal, adegan urut, audio/aset benar-benar ada di ZIP.
Jangan kirim ZIP yang belum lolos checker.

## Batasan jujur

- Renderer aplikasi menggambar adegan 2D Canvas (karakter blocky, set
  prosedural, prop, subtitle) lalu encode hardware — **bukan** render
  Three.js persis seperti kit kacaurus-final. Look-nya interpretasi paket,
  bukan frame yang sama.
- Belum teruji di HP fisik; bila error, log di aplikasi adalah bukti pertama
  yang dikirim balik ke Muse untuk diperbaiki.
- Satu paket = satu video; format 3 bagian = tiga ZIP terpisah.

## Mode 3D Three.js (v3.0)

Paket 3D: manifest `"mode": "3d"`, `"entry": "engine.html"`, tanpa `scenes`.
ZIP berisi `engine.html` self-contained (Three.js + font ter-inline data URL,
story ter-embed — aplikasi memblokir semua jaringan) + audio seperti biasa.
Semua file yang dirujuk `engine.html` (model, tekstur, font) wajib ter-inline
atau ikut di ZIP di folder `assets/` dengan path persis seperti rujukannya —
paket yang merujuk file yang tidak ikut ditolak aplikasi sebelum render
(cek paket saat impor menyebut file yang hilang).
Aplikasi memuat entry di WebView (GPU HP), lalu meminta frame deterministik
per waktu lewat JS bridge; bitmap frame masuk encoder hardware yang sama,
dengan log/ETA/background yang sama. Pilihan pengguna tetap hanya resolusi +
frame rate; resolusi pilihan menentukan ukuran canvas engine.

Kontrak entry:

```js
window.RenderLokal3D = {
  async init(width, height, fps) { /* bangun scene; return info */ },
  async renderFrame(t) { /* return dataURL jpeg/png frame di waktu t detik */ }
};
```

Buat paket dari proyek kacaurus-final:

```bash
python3 tools/buat_paket_3d.py <folder-proyek> <audio.m4a> render-<judul>-3d.zip
python3 tools/check_package.py render-<judul>-3d.zip
```

Contoh: `contoh-render-3d-tujuh-sendok.zip` (engine kacaurus-final +
story Tujuh Sendok + audio mix). Kredit/watermark engine tidak diubah.

Batasan mode 3D: belum teruji di HP fisik; kecepatan tergantung GPU WebView
HP + overhead tangkap frame JPEG/base64 per frame; render background
foreground service tetap jalan, tapi sebagian HP bisa menjeda WebView saat
aplikasi diminimalkan/layar mati — bila frame berhenti, log menunjukkan
timeout frame dan render perlu diulang dengan aplikasi di depan.

## Varian paket yang diterima importer (v3.2)

Importer tidak lagi kaku pada satu bentuk manifest. Yang diterima:

- `manifest.json` di root ZIP **atau di folder bersarang** (satu folder pembungkus).
- Manifest alternatif `render.json` / `render-manifest.json` / `config.json` /
  `project.json` bila isinya memang manifest render.
- Mode 3D **tanpa `scenes`**; `engine.html` / `index.html` / `player.html`
  tanpa field `mode` ditebak mode 3D (kontrak `window.RenderLokal3D` tetap wajib).
- Adegan dari kunci `scenes`, `shots`, `timeline`, `segments`, atau `clips`;
  dialog dari `lines` / `dialogue`. Waktu adegan menerima
  `start/end`, `t/dur`, `startMs/endMs`, atau urutan sekuensial.
- `story.json` saja (format kacaurus: `shots` + `lines`) tanpa manifest —
  manifest disintesis, adegan 2D dibangun dari shots/lines.
- Tanpa manifest tetapi ada `engine.html` + `story.json` — manifest disintesis,
  mode 3D.
- Folder `frames/` berisi gambar berurutan (`frame_0001.png` dst) — mode
  urutan frame, durasi = jumlah frame / fps (default 24 fps).
- Alias field: `frameRate`/`frame_rate`, `resolution: "1080x1920"` atau
  `size: [1080,1920]`, `durationSec`/`durationMs`, `audioFile`/`voice`,
  `judul`, field bersarang di `project`/`video`/`render`/`output`.
- Durasi yang hilang diambil dari adegan terakhir, jumlah frame, atau audio.
- Audio/entry yang path-nya salah dicari berdasarkan nama file di seluruh ZIP;
  audio yang benar-benar tidak ada hanya jadi peringatan (render bisu),
  bukan gagal impor.
- Bila ZIP benar-benar tidak didukung, pesan error Bahasa Indonesia
  menyebutkan isi file yang ditemukan dan format yang bisa dirender.
- Log impor menampilkan file terdeteksi, mode terdeteksi, entry/audio/adegan.

Pratinjau 3D di aplikasi memakai aspect ratio 9:16 utuh (lebar mengikuti
layar, tinggi = lebar×16/9 dibatasi 72% tinggi layar, dipusatkan) agar
tidak terpotong di semua ukuran layar.

## Mode glTF/GLB Blender (v3.6)

Paket animasi 3D dari Blender: manifest `"mode": "gltf"`, `"model": "model.glb"`,
tanpa `scenes`/`engine.html`. Aplikasi membundel player Three.js + GLTFLoader
offline di dalam APK; ZIP cukup berisi model + manifest + audio:

```
render-<judul>-gltf.zip
├── manifest.json
├── model.glb        (atau .gltf + .bin + tekstur)
└── audio.m4a        (opsional)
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

Field khusus: `model` (wajib di mode ini), `animation` (nama klip Blender;
tanpa ini semua klip dimainkan; animasi di-loop bila `duration` lebih panjang,
`loop:false` untuk berhenti di frame terakhir), `camera` (kosong = kamera scene
Blender bila ada, selain itu auto-fit; `"autofit"` memaksa auto-fit; `"scene"`
memaksa kamera Blender; atau objek `{position:[x,y,z], target:[x,y,z], fov}`),
`background` (hex atau `{top,bottom}` gradasi), `lines` (subtitle opsional),
`timeOffset`, `exposure`. Model `.glb`/`.gltf` di ZIP **terdeteksi otomatis
walau tanpa manifest** (durasi lalu dari audio atau default 10 detik).

Jangan kirim proyek Blender mentah (`.blend`, script Python scene) sebagai
paket — HP tidak punya Blender, dan zip seperti itu ditolak aplikasi dengan
penjelasan ekspor GLB. Animasi Blender selalu diekspor dulu ke GLB.

### Export dari Blender

1. File → Export → **glTF 2.0 (.glb/.gltf)**, format **glTF Binary (.glb)**
   (satu file, tekstur ikut terkemas).
2. Centang **Apply Modifiers**; sertakan **Animations** (action yang mau
   dimainkan; beri nama jelas, sebut di field `animation`).
3. Material: Principled BSDF sederhana + tekstur gambar. Shader node kompleks,
   volumetrics, dan physics **tidak ikut** ke glTF — bake bila perlu.
4. Kamera + lampu Blender ikut terbawa; tanpa lampu, aplikasi menambah lampu
   bawaan. Skala/posisi bebas — auto-fit membingkai model utuh.
5. ZIP-kan `model.glb` + `manifest.json` + `audio.m4a`, validasi:
   `python3 tools/check_package.py render-<judul>-gltf.zip`

Contoh: `contoh-render-gltf-bianglala.zip` (bianglala + karakter melambai,
animasi "Putar" 6 detik). Batasan: kecepatan tergantung GPU WebView HP;
Draco/KTX2 terkompresi belum didukung player (export tanpa kompresi Draco).

### Orientasi portrait & landscape (v3.6)

Semua mode (2d/3d/gltf/frames) menerima manifest portrait maupun landscape.
Pilihan resolusi di aplikasi: 720×1280 / 1080×1920 (portrait) dan
1280×720 / 1920×1080 (landscape) — tetap hanya pilihan resolusi + frame rate.
Pratinjau mengikuti orientasi paket/pilihan (9:16 atau 16:9 utuh, tidak
terpotong) dan log mencatat orientasi. Field `"orientation": "landscape"`
boleh dipakai; bila resolusi manifest masih portrait, aplikasi menukarnya.
