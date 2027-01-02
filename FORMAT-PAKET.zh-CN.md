# RenderLokal 渲染包格式 — 生产标准

[Bahasa Indonesia](FORMAT-PAKET.md) · [English](FORMAT-PAKET.en.md) · [简体中文](FORMAT-PAKET.zh-CN.md)

**固定工作流（Abe 的决定，2026 年 12 月 31 日）：** 每完成一个故事，
Muse 发送一个 **渲染包 ZIP 文件**；Abe 下载该 ZIP，并在他的 Android 手机上
用 **RenderLokal** 应用自行渲染。除非 Abe 另有要求，Muse 不在服务器/虚拟机上
渲染最终 MP4。渲染过程日志会显示在应用中（日志面板 + 复制/分享日志按钮）。

## ZIP 内容

```
paket-<judul>.zip
├── manifest.json      （必填，位于 ZIP 根目录或其内一层文件夹）
├── audio.m4a          （可选但推荐；接受所有音频格式 —
│                       任意位深 WAV/MP3/M4A/OGG/FLAC — audio.m4a AAC 最安全）
├── README.txt         （可选：给 Abe 的说明）
└── assets/*.png|jpg   （可选：每个场景的背景图片）
```

ZIP 文件名：`render-<judul-slug>.zip`，例如 `contoh-render-tujuh-sendok.zip`。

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

### manifest 字段

| 字段 | 必填 | 说明 |
|---|---|---|
| `title` | 是 | 标题；成为输出文件名（slug）+ 标题卡 |
| `subtitle` | 否 | 标题卡副标题 |
| `titleCard` | 否 | `true` = 前 1.8 秒显示标题卡（默认 true） |
| `width`/`height` | 否 | 应用分辨率选项的初始默认值（720×1280 / 1080×1920）；Abe 的选择会覆盖它 |
| `fps` | 否 | 应用帧率选项的初始默认值（24/30/60）；Abe 的选择会覆盖它 |
| `bitrate` | 否 | 默认 16 Mbps（1080）/ 8 Mbps |
| `duration` | 是 | 秒，>0 且 ≤600；与音频时长一致 |
| `audio` | 否 | ZIP 中的音频文件名；没有它视频将无声 |
| `scenes` | 是 | 场景列表，按时间顺序，不重叠 |

### 场景字段

| 字段 | 说明 |
|---|---|
| `start`/`end` | 秒；`end > start`。时间空缺使用最后一个场景 |
| `bg`/`bg2` | 天空渐变颜色（hex） |
| `ground`/`house` | 地面 / 背景房屋墙壁颜色 |
| `sign` | 顶部的场景内招牌文字（例如 "TERAS PAGI"） |
| `image` | 来自 ZIP 的背景图片（覆盖程序生成的背景） |
| `speaker` | 字幕上方的说话者徽章名称 |
| `subtitle` | 本场景的字幕文本（每个场景一行对话） |
| `characters[]` | `name, x, y, scale, pose, shirt, pants, skin, hair, head` |
| `props[]` | `type, x, y, scale, label` |

坐标 `x`/`y` 是 0–1 的屏幕比例（`y` = 角色/道具脚下的地面线，
0.90 较常见）。`scale` 1.0 = 角色约占屏幕宽度的 34%。

- `pose`：`bob`（待机）、`wave`、`cheer`、`sit`
- `head`：`cap`、`hijab`、`ponytail`，或留空（默认头发）
- `props.type`：`pot`（带勺子标签的辣椒盆）、`spoon`、`chili`、`table`、
  `tree`、`lantern`、`sign`（+`label`）、`box`（+`label`）

### 音频

- **`.m4a` AAC** — 推荐：直接透传无需重新编码，文件小。
  从最终混音生成：`ffmpeg -i mix.wav -c:a aac -b:a 128k audio.m4a`
- **接受所有音频格式**：任意位深 WAV（8/16/24/32 + float）、
  MP3、M4A/AAC、OGG Vorbis/Opus、FLAC，以及手机支持其编解码器的其他格式
  —— 在手机上解码后编码为 AAC。`audio.m4a` AAC 仍然最安全。
- 音频必须是最终混音（人声 + 闪避的 BGM + 远低于人声的音效），
  时长与 `duration` 相同。

## Abe 如何渲染

1. 下载渲染包 ZIP + `RenderLokal.apk`（只需安装一次）。
2. 打开 RenderLokal → **IMPOR PAKET ZIP**（导入 ZIP 包）→ 选择该 ZIP。
3. 唯一可选项是 **分辨率**（720×1280 / 1080×1920）和 **帧率**
   （24/30/60 fps）；manifest 的值是初始默认值，Abe 的选择会覆盖它们
   并记录在日志中。检查包信息 → **RENDER PAKET ZIP**。
4. 查看 **⏱ 渲染时间**（已用时间、预计剩余/ETA、帧/秒速度）
   和底部面板的 **过程日志**（导入、解压、验证、
   编码器、帧/ETA、封装器、输出路径、如有错误）。日志可以复制/
   分享，并保存为 MP4 旁边的 `<hasil>-log.txt`。
   渲染在 **后台** 运行（前台服务 + 带百分比/ETA 的进度通知
   + 取消按钮 + 唤醒锁）：应用可以最小化，
   屏幕可以熄灭。Android 13+ 会请求通知权限。
5. MP4 输出位于 **Movies/RenderLokal**，会出现在相册中。

## 发送前验证（Muse 必做）

```bash
python3 tools/check_package.py render-<judul>.zip
```

检查器与应用的解析器保持一致：manifest 存在且有效、尺寸/fps/
时长合理、场景顺序正确、音频/素材确实存在于 ZIP 中。
不要发送未通过检查器的 ZIP。

## 诚实的局限

- 应用的渲染器绘制 2D Canvas 场景（块状角色、程序生成的布景、
  道具、字幕）然后硬件编码 — **不是** 像 kacaurus-final 套件那样
  精确的 Three.js 渲染。它的外观是对渲染包的诠释，
  不是相同的帧。
- 尚未在真机上测试；如出错，应用内日志是发回给 Muse
  修复的第一份证据。
- 一个包 = 一个视频；3 部分格式 = 三个独立的 ZIP。

## Three.js 3D 模式（v3.0）

3D 包：manifest `"mode": "3d"`、`"entry": "engine.html"`，没有 `scenes`。
ZIP 包含自包含的 `engine.html`（Three.js + 字体以 data URL 内嵌，
故事已嵌入 — 应用会阻止所有网络）+ 常规音频。
`engine.html` 引用的每个文件（模型、纹理、字体）都必须内嵌，
或按其引用路径原样包含在 ZIP 的 `assets/` 文件夹中 —
引用缺失文件的包会在渲染前被应用拒绝
（导入时的包检查会指出缺失的文件）。
应用在 WebView（手机 GPU）中加载入口，然后通过 JS 桥按时间请求
确定性的帧；帧位图进入同一个硬件编码器，
日志/ETA/后台行为相同。用户可选项仍然只有分辨率 +
帧率；所选分辨率决定引擎画布大小。

入口契约：

```js
window.RenderLokal3D = {
  async init(width, height, fps) { /* 构建场景；返回信息 */ },
  async renderFrame(t) { /* 返回 t 秒时刻帧的 jpeg/png dataURL */ }
};
```

从 kacaurus-final 项目构建渲染包：

```bash
python3 tools/buat_paket_3d.py <folder-proyek> <audio.m4a> render-<judul>-3d.zip
python3 tools/check_package.py render-<judul>-3d.zip
```

示例：`contoh-render-3d-tujuh-sendok.zip`（kacaurus-final 引擎 +
Tujuh Sendok 故事 + 混音音频）。引擎署名/水印不作更改。

3D 模式局限：尚未在真机上测试；速度取决于手机 WebView GPU +
每帧 JPEG/base64 抓帧开销；通过前台服务的后台渲染会继续运行，
但有些手机在应用最小化/熄屏时会暂停 WebView — 如果帧停止，
日志会显示帧超时，需要在应用位于前台时重新渲染。

## 导入器接受的包变体（v3.2）

导入器不再拘泥于一种 manifest 形式。接受的形式：

- `manifest.json` 位于 ZIP 根目录 **或嵌套文件夹中**（一层包装文件夹）。
- 替代 manifest `render.json` / `render-manifest.json` / `config.json` /
  `project.json`，前提是其内容确实是渲染 manifest。
- **没有 `scenes`** 的 3D 模式；没有 `mode` 字段的
  `engine.html` / `index.html` / `player.html` 会被推测为 3D 模式
  （`window.RenderLokal3D` 契约仍然必填）。
- 场景来自键 `scenes`、`shots`、`timeline`、`segments` 或 `clips`；
  对话来自 `lines` / `dialogue`。场景时间接受
  `start/end`、`t/dur`、`startMs/endMs`，或顺序排列。
- 只有 `story.json`（kacaurus 格式：`shots` + `lines`）而没有 manifest —
  会合成 manifest，并从 shots/lines 构建 2D 场景。
- 没有 manifest 但有 `engine.html` + `story.json` — 会合成 manifest，
  3D 模式。
- 包含顺序图片的 `frames/` 文件夹（`frame_0001.png` 等）— 帧序列
  模式，时长 = 帧数 / fps（默认 24 fps）。
- 字段别名：`frameRate`/`frame_rate`、`resolution: "1080x1920"` 或
  `size: [1080,1920]`、`durationSec`/`durationMs`、`audioFile`/`voice`、
  `judul`，以及嵌套在 `project`/`video`/`render`/`output` 下的字段。
- 缺失的时长取自最后一个场景、帧数或音频。
- 路径错误的音频/入口会按文件名在整个 ZIP 中查找；
  真正缺失的音频只是警告（无声渲染），
  不是导入失败。
- 如果 ZIP 确实不受支持，印尼语错误消息会
  指出发现的文件内容以及可以渲染的格式。
- 导入日志显示检测到的文件、检测到的模式、入口/音频/场景。

应用内 3D 预览使用完整的 9:16 宽高比（宽度跟随屏幕，
高度 = 宽度×16/9，上限为屏幕高度的 72%，居中），因此
在任何屏幕尺寸下都不会被裁剪。

## Blender glTF/GLB 模式（v3.6）

来自 Blender 的 3D 动画包：manifest `"mode": "gltf"`、`"model": "model.glb"`，
没有 `scenes`/`engine.html`。应用在 APK 内捆绑了离线 Three.js + GLTFLoader 播放器；
ZIP 只需包含模型 + manifest + 音频：

```
render-<judul>-gltf.zip
├── manifest.json
├── model.glb        （或 .gltf + .bin + 纹理）
└── audio.m4a        （可选）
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

特殊字段：`model`（此模式必填）、`animation`（Blender 片段名称；
没有它则播放所有片段；若 `duration` 更长动画会循环，
`loop:false` 则停在最后一帧）、`camera`（留空 = Blender 场景相机
如有，否则自动适配；`"autofit"` 强制自动适配；`"scene"`
强制 Blender 相机；或对象 `{position:[x,y,z], target:[x,y,z], fov}`）、
`background`（hex 或 `{top,bottom}` 渐变）、`lines`（可选字幕）、
`timeOffset`、`exposure`。ZIP 中的 `.glb`/`.gltf` 模型 **即使没有 manifest
也会被自动检测**（时长则取自音频或默认 10 秒）。

不要把原始 Blender 项目（`.blend`、场景 Python 脚本）作为包发送 —
手机上没有 Blender，这样的 ZIP 会被应用拒绝，并附上
GLB 导出说明。Blender 动画始终先导出为 GLB。

### 从 Blender 导出

1. File → Export → **glTF 2.0 (.glb/.gltf)**，格式 **glTF Binary (.glb)**
   （单个文件，纹理一并打包）。
2. 勾选 **Apply Modifiers**；包含 **Animations**（要播放的动作；
   给它们起清晰的名称，在 `animation` 字段中引用）。
3. 材质：简单的 Principled BSDF + 图片纹理。复杂的着色器节点、
   体积效果和物理 **不会带入** glTF — 如有需要请烘焙。
4. Blender 相机 + 灯光会一并带入；没有灯光时，应用会添加默认
   灯光。缩放/位置自由 — 自动适配会完整框住模型。
5. 将 `model.glb` + `manifest.json` + `audio.m4a` 打包为 ZIP，验证：
   `python3 tools/check_package.py render-<judul>-gltf.zip`

示例：`contoh-render-gltf-bianglala.zip`（摩天轮 + 挥手角色，
"Putar" 动画 6 秒）。局限：速度取决于手机 WebView GPU；
播放器尚不支持压缩的 Draco/KTX2（导出时不要用 Draco 压缩）。

### 竖屏与横屏方向（v3.6）

所有模式（2d/3d/gltf/frames）都接受竖屏和横屏 manifest。
应用中的分辨率选项：720×1280 / 1080×1920（竖屏）和
1280×720 / 1920×1080（横屏）— 仍然只有分辨率 + 帧率选项。
预览跟随包/选项的方向（完整的 9:16 或 16:9，不裁剪），
日志会记录方向。可以使用 `"orientation": "landscape"` 字段；
如果 manifest 分辨率仍是竖屏，应用会将其交换。
