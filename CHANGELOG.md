# Changelog RenderLokal

Semua perubahan penting aplikasi dicatat di sini, versi terbaru di atas.
Format mengikuti semangat [Keep a Changelog](https://keepachangelog.com/id/1.1.0/).

## [1.0.2] — versionCode 3

- Audio semua format: WAV PCM 8/16/24/32-bit + float, MP3, M4A/AAC,
  OGG Vorbis/Opus, FLAC dan format lain yang codec-nya didukung HP,
  didecode ke PCM lalu AAC. Audio multi-channel di-downmix ke stereo.
- Cek paket sebelum render: file yang dirujuk engine.html tapi tidak
  ikut di ZIP disebut di log saat impor; zip proyek Blender
  (.py/.blend tanpa manifest/engine/GLB) ditolak dengan penjelasan
  ekspor GLB, tidak lagi ditebak.
- `foregroundServiceType="mediaPlayback"` terdeklarasi (perbaikan
  Issue #1 yang benar), render background terlindungi foreground
  service.

## [1.0.1] — versionCode 2

- Perbaikan force close saat pencet Render di sebagian HP (laporan
  Issue #1, Infinix Note 30): penolakan foreground service oleh OS
  kini ditangkap, render tetap jalan tanpa notifikasi progres,
  aplikasi tidak crash lagi. Berlaku mode 2D maupun 3D.

## [1.0] — versionCode 1 (rilis publik pertama)

- Package diganti jadi `com.minz.render`, versi direset ke 1.0 untuk
  rilis GitHub. Pengguna versi pengembangan `id.abe.renderlokal`
  (v1.0–v4.0 di bawah, riwayat pengembangan) perlu uninstall versi lama
  dulu karena Android menganggapnya aplikasi berbeda.
- Semua fitur pengembangan terakhir ikut: mode 2D/3D/glTF-Blender/frame,
  portrait+landscape, hanya pilihan resolusi+fps, log scroll, banner
  hasil, ETA, background render, cek update GitHub, tema/bahasa device,
  ping statistik anonim.

## [4.0] — versionCode 14 (pengembangan)

- `STATS_URL` diisi Worker pemilik
  `https://renderlokal-stats.minz-airdrop.workers.dev/ping`: ping statistik
  anonim (UUID acak + versi, maks 1x/hari) kini aktif untuk hitung total
  pengguna via Telegram.

## [3.9] — versionCode 13

- Hitung pengguna via server pemilik:
  Worker `POST /ping` dedupe UUID acak di KV, notif pengguna baru ke bot
  Telegram (di-throttle maks 1x/jam), rekap harian 08:00 WIB, `GET /stats`
  terproteksi token. Panduan dashboard langkah demi langkah di
  token bot hanya secret server.
- Aplikasi: ping anonim maks 1x/hari saat dibuka (UUID acak lokal + versi
  saja, tanpa data pribadi/IP di server), diam bila offline. Selama
  `STATS_URL` masih placeholder `ABE_SUBDOMAIN`, tidak ada yang dikirim.
- README: pengungkapan privasi ping statistik (Indonesia + Inggris).

## [3.8] — versionCode 12

- Tampilan mengikuti device: tema terang/gelap sistem (palet values +
  values-night) untuk seluruh UI, banner, log, pratinjau, dan dropdown.
- Bahasa mengikuti device: Indonesia (default) / Inggris (values-en)
  untuk UI, banner, dialog, notifikasi, dan log utama.
- Perbaikan teks dropdown resolusi/frame rate yang tidak terlihat
  (kontras teks + latar popup di kedua tema).
- Cek update resmi: version.json dari
  https://raw.githubusercontent.com/minz666/RenderLokal/main/version.json,
  unduhan dari rilis terbaru github.com/minz666/RenderLokal.

## [3.7] — versionCode 11

- Perbaikan mode glTF di HP: file paket (engine, model `.glb`, buffer dan
  tekstur eksternal `.gltf`) kini dilayani ke WebView lewat origin virtual
  lokal `https://renderlokal.local/` (`shouldInterceptRequest`), karena
  `fetch()` ke `file://` diblokir Android WebView ("Failed to fetch").
  Jaringan luar tetap diblokir.
- Banner hasil tidak lagi diulang tiga kali: satu banner tegas, status
  berisi detail, baris waktu hanya total waktu render.

## [3.6] — versionCode 10

- Mode glTF/GLB Blender: paket `"mode": "gltf"` + `model.glb`; player
  Three.js + GLTFLoader offline dibundel di APK, animasi deterministik
  (AnimationMixer per waktu), kamera scene/auto-fit, subtitle dari `lines`.
  File `.glb`/`.gltf` terdeteksi importer walau tanpa manifest.
- Contoh paket `contoh-render-gltf-bianglala.zip`; checker memvalidasi
  header GLB + daftar animasi.
- Tombol **Cek update** manual dengan hasil jelas (ada update + Download /
  sudah terbaru / gagal cek).
- Dukungan landscape semua mode: pilihan resolusi 1280×720 / 1920×1080,
  pratinjau 16:9 utuh mengikuti orientasi, log mencatat orientasi.

## [3.5] — versionCode 9

- Cek pembaruan: aplikasi memeriksa `version.json` dan memberi tahu bila
  ada versi baru (satu-satunya akses jaringan aplikasi; tanpa tracking/
  analytics).
- Ikon aplikasi baru.

## [3.4] — versionCode 8

- Perbaikan scroll panel log: log mengikuti baris terbaru saat render
  berjalan dan tetap bisa digeser manual untuk membaca riwayatnya.

## [3.3] — versionCode 7

- Perapihan UI (antislop): tampilan dibersihkan dari elemen generik,
  hierarki dan jarak antar kontrol dibuat konsisten dan terbaca.

## [3.2] — versionCode 6

- Importer toleran: menerima varian paket dari pembuat lain — manifest di
  folder bersarang, nama manifest alternatif
  (`render.json`/`render-manifest.json`/`config.json`/`project.json`),
  adegan dari `scenes`/`shots`/`timeline`/`segments`/`clips`, dialog dari
  `lines`/`dialogue`, `story.json` saja, `engine.html` tanpa manifest,
  folder `frames/` berisi gambar berurutan, dan alias field umum
  (`frameRate`, `resolution: "1080x1920"`, `durationMs`, `judul`, dll).
- Audio/entry yang path-nya salah dicari berdasarkan nama file di seluruh
  ZIP; audio yang benar-benar tidak ada hanya jadi peringatan (render
  bisu), bukan gagal impor.
- Pesan error Bahasa Indonesia yang menyebutkan isi ZIP yang ditemukan
  bila paket benar-benar tidak didukung; log impor menampilkan file, mode,
  entry/audio/adegan yang terdeteksi.
- Pratinjau 3D 9:16 utuh (lebar mengikuti layar, tinggi dibatasi 72%
  tinggi layar, dipusatkan) agar tidak terpotong.

## [3.1] — versionCode 5

- Perbaikan inisialisasi mode 3D (`RenderLokal3D.init`) agar engine paket
  siap sebelum frame pertama diminta.
- Banner hasil akhir yang tegas: BERHASIL / GAGAL / DIBATALKAN, sejalan
  dengan baris kesimpulan terakhir di log.

## [3.0] — versionCode 4

- Mode 3D Three.js: paket `"mode": "3d"` dengan `engine.html`
  self-contained dijalankan di WebView GPU HP; frame diminta deterministik
  per waktu lewat kontrak `window.RenderLokal3D`
  (`init(width, height, fps)` + `renderFrame(t)`), lalu masuk hardware
  encoder yang sama. Jaringan engine diblokir aplikasi.
- Pilihan pengguna tetap hanya resolusi + frame rate; resolusi pilihan
  menentukan ukuran canvas engine.

## [2.1] — versionCode 3

- Pilihan disederhanakan jadi hanya **resolusi** (720×1280 / 1080×1920)
  dan **frame rate** (24/30/60 fps). Nilai manifest jadi default awal;
  pilihan pengguna menimpanya dan dicatat di log. Pilihan
  template/judul/durasi/bitrate dihapus.

## [2.0] — versionCode 2

- Impor paket ZIP render (`manifest.json` + `audio.m4a` + aset): unzip,
  validasi manifest, info paket tampil sebelum render.
- Panel log proses di aplikasi (impor, unzip, validasi, encoder,
  frame/ETA, muxer, path hasil, error) + waktu render/ETA/kecepatan.
- Render di background: foreground service, notifikasi progres
  persen/ETA + tombol Batalkan, wake lock; hasil ke Movies/RenderLokal.

## [1.0] — versionCode 1

- Rilis pertama: render video vertikal dari template bawaan aplikasi
  memakai hardware encoder HP (MediaCodec AVC + MediaMuxer).
