# RenderLokal

[Bahasa Indonesia](README.md) · [English](README.en.md) · [简体中文](README.zh-CN.md)

**直接在 Android 手机上渲染视频，无需服务器。**

RenderLokal 是一款 Android 应用，可将 ZIP 文件形式的视频包渲染成 MP4，
全程在用户手机上完成。应用使用手机的硬件编码器（MediaCodec AVC +
MediaMuxer），因此无需上传包、没有服务器排队、也没有渲染费用。

非常适合 AI 工作流：AI 创作故事并将其打包为一个 ZIP 文件，用户下载该
ZIP，然后由 RenderLokal 在手机上渲染视频。

- 版本：**1.0** · 包名 `com.minz.render` · Android 6.0+
- 许可证：[MIT](LICENSE)

## 截图

| 渲染进行中 | 渲染成功 |
|---|---|
| ![渲染进行中](docs/screenshots/render-berjalan.png) | ![渲染成功](docs/screenshots/render-berhasil.png) |

上例：一个 97.8 秒的故事视频，1080×1920，24 fps，共 2,347 帧，在手机上
用 4 分 59 秒渲染完成。渲染期间，应用会显示预览、已用时间、预计剩余时间
（ETA）、每秒帧数速度，以及可滚动查看的过程日志。

## 功能

- **导入 ZIP 包** — 一个 ZIP = 一个视频。
- **三种渲染模式**：
  - **3D Three.js** — 自包含的 `engine.html` 在手机 GPU WebView 中运行，
    按时间确定性地逐帧捕获。
  - **glTF/GLB Blender** — 从 Blender 导出的模型和动画由离线打包的
    Three.js + GLTFLoader 播放器播放。
  - **2D** — 用 Canvas 绘制 `manifest.json` 中的场景。
  - 也接受包含顺序图片的 `frames/` 文件夹。
- **只有两个选项**：分辨率（720×1280 / 1080×1920 竖屏，
  1280×720 / 1920×1080 横屏）和帧率（24/30/60 fps）。
  默认值遵循包的 manifest。
- **后台渲染** — 前台服务、带 ETA 和取消按钮的进度通知，以及唤醒锁。
  渲染期间应用可以最小化。
- **应用内过程日志** — 导入、验证、编码器、帧进度和失败原因都清晰
  显示。日志也会保存在 MP4 旁边。
- **结果明确** — RENDER BERHASIL / GAGAL / DIBATALKAN（成功 / 失败 /
  已取消）横幅，MP4 保存到 `Movies/RenderLokal` 并出现在相册中。
- **语言和主题跟随设备**（印尼语/英语，浅色/深色）。
- **检查更新** — 应用打开时自动检查，也可通过 **CEK UPDATE** 按钮手动
  检查，依据本仓库中的 `version.json`。

## 使用方法

1. 下载渲染包 ZIP 文件。
2. 打开 RenderLokal，点击 **IMPOR PAKET ZIP**，选择 ZIP。
3. 选择分辨率和帧率。
4. 点击 **RENDER**，查看进度和日志。
5. 完成 — 直接在应用中打开或分享视频。

## 安装

从 [Releases](https://github.com/minz666/RenderLokal/releases) 页面下载
`RenderLokal.apk`，然后打开该文件。由于 APK 是在 Play 商店之外直接
分发的，Android 会要求为打开 APK 的应用授予*安装未知应用*权限 —
允许它，安装，完成。之后可以再关闭该权限。

在 Android 13+ 上，应用会请求通知权限以显示后台渲染进度。没有该权限
渲染仍可进行，只是不会显示通知。

## 包格式

```
paket-render.zip
├── manifest.json   标题、模式、时长、默认分辨率/fps、音频
├── audio.m4a       最终音频（AAC）
└── engine.html     3D 模式 — 或 glTF 模式的 model.glb
```

完整规范，包括 3D 模式的 JavaScript 契约
（`window.RenderLokal3D.init/renderFrame`）、2D 场景结构和 Blender
导出指南，见 [FORMAT-PAKET.md](FORMAT-PAKET.zh-CN.md)。

## 给其他 AI / Muse 的指令

将此块复制给创作故事的 AI，这样它发送的包就能直接符合 RenderLokal
格式：

```text
从现在起，每次你完成故事/动画创作后，不要渲染视频。给我发送一个符合
我的 RenderLokal 应用格式的渲染包 ZIP 文件，结构必须完全如下：

paket-render.zip
├── manifest.json
├── engine.html
└── audio.m4a

manifest.json 内容：
{
  "title": "故事标题",
  "mode": "3d",
  "entry": "engine.html",
  "width": 1080,
  "height": 1920,
  "fps": 24,
  "bitrate": 16000000,
  "duration": 40.0,
  "audio": "audio.m4a"
}

engine.html 要求：
1. 一个自包含的 HTML 文件。所有 JavaScript、Three.js、字体、故事
   JSON 和资源都必须内嵌在该文件中。禁止从互联网/CDN 加载任何内容 —
   应用会拦截所有网络请求。
2. 必须提供完全如下的契约：
   window.RenderLokal3D = {
     init: function(width, height, fps) { ... },
     renderFrame: function(t) { ... }
   }
3. init(width, height, fps) 准备一个尺寸恰好为应用给定的 width x
   height 的 canvas。
4. renderFrame(t) 确定性地绘制 t 秒时刻的帧（相同的 t 得到相同的帧，
   不依赖系统时钟/requestAnimationFrame），然后返回 canvas 的 JPEG
   data URL，例如：
   return canvas.toDataURL('image/jpeg', 0.92);
5. 字幕、说话者姓名徽章和标题卡绘制在 canvas 内部，而不是 canvas
   之外的 HTML 元素。
6. manifest 中的 duration 必须等于音频时长和最后一个场景的结束时间。
7. audio.m4a 包含最终混音的角色声音 + BGM + SFX（SFX 远低于人声），
   AAC 格式。
8. 角色姓名和服装必须是全新身份，不能是任何套件/频道中角色的原名/
   原服装。
9. 不要包含装有数千张图片的 frames/ 文件夹。只需 engine.html +
   manifest.json + audio.m4a。
10. ZIP 准备好后，说明标题、时长、fps、分辨率和 ZIP 大小。我会在
    手机上自己渲染。
11. engine.html 引用的每个文件（模型、纹理、字体）必须内嵌在
    engine.html 中，或以完全相同的引用路径包含在 ZIP 的 assets/
    文件夹中。引用了缺失文件的包会在渲染前被应用拒绝。
12. 不要发送 Blender 工程（.blend、场景 Python 脚本）— 手机没有
    Blender。先将 Blender 动画导出为 GLB，再以 gltf 模式打包，或
    重建为 engine.html。
13. 音频可以是任何格式（WAV/MP3/M4A/OGG/FLAC），但 AAC 的
    audio.m4a 仍然最安全。
```

如果 AI 无法使用 3D 模式，替代方案是 2D 场景模式：manifest 不带
`mode`/`entry`，但必须有 `scenes`，包含场景列表
`{start, end, bg, sign, speaker, subtitle, characters, props}` — 重要
的是 `scenes` 不能为空。详情见 [FORMAT-PAKET.md](FORMAT-PAKET.zh-CN.md)。

## 隐私

- 无账号、无广告。
- ZIP 包和生成的 MP4 **从不上传** — 渲染完全在本地进行，包内的 3D
  引擎网络被拦截。
- 检查更新只从本仓库获取 `version.json`。
- 匿名用户统计：应用每天最多一次向所有者的服务器发送本地生成的随机
  UUID、应用版本和单词 `"android"`，用于统计用户总数。没有姓名、
  邮箱、位置或包内容；服务器不存储 IP 地址。

## 从源码构建

无需 Gradle，也无需 Google Android SDK，只需 Ubuntu 开源软件包：

```bash
sudo apt install default-jdk-headless aapt apksigner zipalign \
  dalvik-exchange libandroid-23-java
./build.sh
```

结果是在项目根目录生成 `RenderLokal.apk`。

## 说明

渲染速度取决于手机的 GPU 和硬件编码器。长时间渲染可能因发热而变慢，
具有激进省电策略的手机可能需要为 RenderLokal 设置电池例外。从最近
任务中划掉应用将停止正在进行的渲染。

版本历史：[CHANGELOG.md](CHANGELOG.md)
