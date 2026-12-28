# 全流程技术栈与开源工具清单（Agent 可检索）

> 这份文档把 StarCof OpenVideoMaker 以及《AI 发展史》系列口播片用到的**全部开源工具、下载地址、检测方式、自动/手动安装命令**集中在一处。
> 把仓库交给任意编码 Agent（OpenCode / Claude Code / Codex / Cursor 等），让它先读 `README_CN.md` → `skills/openvideomaker/SKILL.md` → 本文档，就能自己体检、补依赖、按 SOP 产出成片。
> 全程本地、免费、可编辑；**不自动发布**。

---

## 1. 技术栈总览（按生产阶段）

| 阶段 | 开源工具 | 作用 | 下载 / 仓库 | 必需 |
|---|---|---|---|---|
| 编排 | **StarCof OpenVideoMaker**（本仓库） | `sop.py` 门禁式流水线：剧本 → 配音 → 字幕 → 分镜 → 渲染 → 混音 → 交付 | https://github.com/pephupephu/StarCof-openvideomaker | ✅ |
| 运行时 | **Python 3.12** | 运行 `sop.py`、TTS 适配器、对齐/时间轴脚本 | https://www.python.org/downloads/ | ✅ |
| 配音 (TTS) | **VoiceStudio / OmniVoice Studio** | 本地声音克隆 + 语音合成，后端 `http://127.0.0.1:3900` | https://github.com/debpalash/VoiceStudio | ✅ |
| 字幕 / 对齐 | **faster-whisper**（CTranslate2 版 Whisper） | 词级时间戳（`small` 模型，CUDA float16 / CPU 均可） | https://github.com/SYSTRAN/faster-whisper<br>模型：https://huggingface.co/Systran/faster-whisper-small | ✅ |
| 动效 / 渲染 | **Node.js 20+ + Remotion** | 用 React/TSX 代码画全部画面、字幕、转场、相机运动并渲成 MP4 | https://nodejs.org/<br>https://github.com/remotion-dev/remotion<br>文档：https://www.remotion.dev/docs/ | ✅ |
| 音视频处理 | **FFmpeg / ffprobe** | 探测时长、侧链压 BGM、两遍 loudnorm -14 LUFS、首尾拼接 | https://ffmpeg.org/download.html<br>Windows 构建：https://www.gyan.dev/ffmpeg/builds/ | ✅ |
| 素材下载（可选） | **yt-dlp** | 下载视频 / 音频素材到 `assets/downloads/` | https://github.com/yt-dlp/yt-dlp | ⬜ 可选 |
| 动效规范 skill（可选，强建议） | **video-talkcraft** | 口播视频镜头设计、动效配方、Remotion 规范 | https://github.com/Vincentwei1021/video-talkcraft | ⬜ 可选 |
| 镜头卡（可选） | **video-shotcraft** | 124 张镜头卡 + demo | https://github.com/Vincentwei1021/video-shotcraft | ⬜ 可选 |
| AI 生图 / 生视频（可选） | **ComfyUI** | 本地节点式扩散模型工作流（生图、生视频、角色/首帧） | https://github.com/comfyanonymous/ComfyUI | ⬜ 可选 |
| 时间线格式 | **OpenTimelineIO (.otio)** | `sop.py montage` 生成可导入剪辑软件的时间线 | https://github.com/AcademySoftwareFoundation/OpenTimelineIO | 由脚本生成 |

### 硬件建议
- GPU 8GB+ 显存（12GB+ 更佳）跑 OmniVoice / Whisper CUDA；CPU 也可跑但慢。
- 内存 16GB+；空闲磁盘 30GB+（ComfyUI 模型另算，建议 60GB+）。
- 参考音频：10–30 秒干净、未加速的本人授权人声（`sop.py setup` 必填）。

---

## 2. 缺工具怎么办（Agent 行为规范）

1. **先体检**：`python sop.py doctor`（输出 `OK` / `MISS` 与下载地址，≤24 行）。
2. **缺项必须告诉用户**：用 ≤5 行列出缺什么 + 下载地址；**不要静默跳过**。
   - 参考音频 / VoiceStudio / TTS 缺失：**停止**，禁止使用默认音色。
   - 可选工具（yt-dlp、talkcraft、shotcraft、ComfyUI）缺失：说明影响，询问是否安装。
3. **自动下载（用户同意后）**：优先用下表命令；需要管理员权限、重启终端或大文件下载时改为提示用户手动安装。
4. **装完复检**：重新运行 `python sop.py doctor`，确认后再继续 SOP。
5. **不要自动安装系统级驱动 / CUDA**，提示用户按显卡官网安装。

### 自动安装命令（Windows PowerShell）

```powershell
# 基础运行环境（winget 随 Windows 10/11 应用安装程序提供）
winget install -e --id Python.Python.3.12
winget install -e --id Gyan.FFmpeg
winget install -e --id OpenJS.NodeJS.LTS
winget install -e --id yt-dlp.yt-dlp

# Python 依赖（用 sop.py setup 选定的 Python 解释器）
<python> -m pip install -r requirements.txt
# 或只装字幕依赖
<python> -m pip install faster-whisper

# 可选 skill
git clone https://github.com/Vincentwei1021/video-talkcraft
git clone https://github.com/Vincentwei1021/video-shotcraft

# 克隆音色（需按 VoiceStudio README 建 venv 并启动后端 127.0.0.1:3900）
git clone https://github.com/debpalash/VoiceStudio

# 可选：本地生图 / 生视频
git clone https://github.com/comfyanonymous/ComfyUI
```

### 手动下载地址速查
- Python：https://www.python.org/downloads/
- FFmpeg：https://ffmpeg.org/download.html （Windows 推荐 https://www.gyan.dev/ffmpeg/builds/ ）
- Node.js：https://nodejs.org/
- yt-dlp：https://github.com/yt-dlp/yt-dlp
- VoiceStudio：https://github.com/debpalash/VoiceStudio
- faster-whisper：https://github.com/SYSTRAN/faster-whisper
- Video Talkcraft：https://github.com/Vincentwei1021/video-talkcraft
- Video Shotcraft：https://github.com/Vincentwei1021/video-shotcraft
- ComfyUI：https://github.com/comfyanonymous/ComfyUI
- Remotion：`npm install`（每个 Remotion 工程内安装）；文档 https://www.remotion.dev/docs/
- 本仓库：https://github.com/pephupephu/StarCof-openvideomaker

安装完成后配置路径：`python sop.py setup`（交互式；路径不存在会提示下载地址），配置写入 `config.json`（已 gitignore）。

---

## 3. 本片（AI 发展史 · 2027 跨年）实际走通的完整流程

1. **写稿与切分**：`script.txt` 按语义分 11 段（P0–P10），每段再切成短 unit（逗号/句号切点，强制指定停顿），保证 TTS 自然且 ASR 好对齐。
2. **克隆配音**：本地 VoiceStudio（OmniVoice，`http://127.0.0.1:3900`）逐 unit 合成 wav → 按 `lead 0.45s / tail 1.40s` 与指定停顿拼接成 `voiceover.wav`（24kHz、16-bit、单声道）。
3. **词级对齐**：faster-whisper `small` + CUDA float16 对**每个 unit 切片**识别词级时间戳 → `difflib` 对回原稿 → 生成 `timing.json`（逐字起止 + 段落区间）、`cues.json`（字幕句）、`subtitles.srt`；场景里的每个文字/动效锚点都从 `timing.json` 取，不手敲秒数。
4. **画面渲染**：Remotion（React + TypeScript）10 个镜头场景：照片墙开场 → 四年前主线 → 2023/2024/2025/2026 → 世界模型 → 物理 AI / 具身智能 → 新结尾 → 过渡 + 片尾短片（`<OffthreadVideo>` + 原声）。全片 1920×1080 @ 30fps，相机曲线、转场、章节进度条、字幕、主播 PIP 全部代码化。
5. **BGM 混音**：`sop.py montage` 用 FFmpeg 侧链压缩（人声出现时自动压低 BGM）+ 限幅 + 两遍 loudnorm 到 -14 LUFS；BGM 比成片短会自动循环铺满；生成 `timeline.otio`。
6. **交付**：`sop.py deliver` 打包可编辑工程（Remotion 源码、SRT、WAV、OTIO、BGM、manifest）；`tools/timed_script.py` 生成段落 + 逐句时间码的《台词同步文本.txt》。

> 本片素材（16 张开场照片、片尾短片、BGM）由用户提供；开源技术覆盖脚本流水线、配音、ASR、动效渲染、混音与交付全链路。

---

## 4. 授权提醒
- 本仓库：MIT。
- Remotion：个人及 ≤3 员工组织免费；更大组织需 Remotion Company License。
- VoiceStudio：AGPL-3.0；video-shotcraft：Apache-2.0。
- 仅克隆本人或已获授权的声音；BGM、字体、图片、视频素材需确认授权。商用前逐项核对。
