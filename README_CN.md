# StarCof OpenVideoMaker

<p align="center">
  <img src="assets/logo.jpg" alt="StarCof OpenVideoMaker" width="200" />
</p>

[English](README.md) | 简体中文 | [繁體中文](README_TW.md) | [日本語](README_JP.md) | [한국어](README_KO.md) | [Español](README_ES.md) | [Français](README_FR.md) | [Русский](README_RU.md) | [Português](README_PT.md) | [Deutsch](README_DE.md)

**一条由 AI Agent 驱动、不限定主题的视频流水线：把任意主题做成约 60 秒、克隆人声、带 Remotion 动效与字幕的视频，自动混入 BGM，并交付可编辑的完整视频包——在台词、素材、生成前都有人工确认门禁。**

StarCof OpenVideoMaker 是面向任意编码 Agent（OpenCode / Claude Code / Codex 等）的通用视频 SOP。Agent 通过确定性编排器 `sop.py` 完成：深度思考主题 → 写口播稿 → **S1 台词确认** → 搜集素材（截图 / yt-dlp / 用户上传）→ **A1 素材确认** → 克隆配音（VoiceStudio / OmniVoice）→ faster-whisper 字幕 → D1/D2/D3 人工门禁 → Remotion 动效渲染 → ffmpeg 混 BGM → 可编辑交付包。

**任何内容都能做**——知识科普、产品介绍、资讯解读、教程、故事旁白……同时内置**可选的模型测评预设**：从 free-model-radar 抓真实实测数据，找不到就停，绝不编造数字。

全程**不自动发布**。

---

## 亮点

- **任意主题，同一套 SOP** — `sop.py init "<主题>"` 创建任务，写稿后走同样的门禁与渲染流程。
- **先思考 → 确认台词 → 确认素材 → 共同设计 → 生成** — S1（台词）与 A1（素材）由代码强制：用户没确认台词不配音，用户没确认素材清单不进入设计与渲染。
- **内置素材流程** — 网页截图、`sop.py fetch`（yt-dlp）下载、或用户上传到 `assets/inbox/`；`sop.py assets` 生成带来源与对应场景的清单。
- **可选的模型测评预设** — `intel → new → benchmark → brief` 接入 [free-model-radar](https://fm.ggball.top) 真实数据；找不到匹配就停止，绝不编造。
- **克隆人声，不用预设音色** — 本地 [VoiceStudio / OmniVoice](https://github.com/debpalash/VoiceStudio) + 用户自己的参考音频；没有参考音频直接拒绝执行。
- **可编辑交付** — Remotion 源码工程、`subtitles.srt`、`voiceover.wav`、`timeline.otio`，以及混好 BGM 的 `final_montage.mp4`。
- **五道人工门禁（代码强制）** — S1 台词、A1 素材、D1 素材候选、D2 首镜、D3 BGM。
- **交互式配置** — `sop.py setup` 逐项询问本地路径；路径缺失会提示并给出下载地址。
- **对 Agent 友好** — CLI 输出 ≤24 行、长输出落日志、附 token 纪律指南。
- **全流程开源工具清单** — [TOOLCHAIN.zh-CN.md](docs/TOOLCHAIN.zh-CN.md) 列出配音、字幕、渲染、混音、素材下载、可选生图/生视频全部工具与下载地址；缺工具时 Agent 按规范提示手动下载或自动安装。
- **多语言文档** — 10 种语言 README + 中英文详细 Agent 指南。

---

## 流程

```
# 通用（任意主题）
sop.py setup → doctor → sop.py init "<主题>"
→ 深度思考 + 写口播稿 → 用户确认台词（S1）
→ 搜集素材（截图 / yt-dlp / 用户上传）→ sop.py assets → 用户确认素材（A1）
→ 设计分镜 + 克隆配音与字幕 → D1 素材门禁 → D2 首镜确认 → 渲染全片
→ D3 BGM 确认 → montage（侧链混音 + OTIO）→ deliver 交付

# 可选的模型测评预设
intel → 用户选题 → new → benchmark（真实数据）→ brief → 之后同上
```

---

## 环境依赖

| 软件 | 用途 | 下载 / 安装 |
|---|---|---|
| Windows 10/11 + PowerShell | 当前脚本按 Windows 写 | — |
| Python 3.12 | 跑 `sop.py` 和 TTS 适配器 | https://www.python.org/downloads/ |
| Python 3.10+ + faster-whisper | 字幕 | `python -m pip install faster-whisper` |
| ffmpeg / ffprobe | 探测、混音、抽帧 | https://ffmpeg.org/download.html |
| yt-dlp（可选） | 下载视频/音频素材 | https://github.com/yt-dlp/yt-dlp |
| Node.js 20+ / npm | Remotion 渲染 | https://nodejs.org/ |
| VoiceStudio（OmniVoice Studio） | 本地克隆 TTS，`127.0.0.1:3900` | https://github.com/debpalash/VoiceStudio |
| video-talkcraft | 动效规范 skill（可选，建议） | https://github.com/Vincentwei1021/video-talkcraft |
| video-shotcraft | 124 张镜头卡 + demo（可选） | https://github.com/Vincentwei1021/video-shotcraft |
| ComfyUI（可选） | 本地 AI 生图 / 生视频工作流 | https://github.com/comfyanonymous/ComfyUI |
| Remotion（工程内 npm 安装） | 代码化动效渲染 | https://github.com/remotion-dev/remotion |

完整清单（含检测方式、自动/手动安装命令、Agent 缺工具处理规范）见 [docs/TOOLCHAIN.zh-CN.md](docs/TOOLCHAIN.zh-CN.md)。

**硬件**：建议 GPU 8GB+ 显存（12GB+ 更佳）跑 OmniVoice；内存 16GB+；空闲磁盘 30GB+（建议 60GB+）。

**素材**：10–30 秒干净、未被加速的本人授权参考音频；有商用授权的 BGM；需要放进视频的图片/视频/音频（可选）。

---

## 快速开始

```powershell
# 1. 克隆
git clone https://github.com/pephupephu/StarCof-openvideomaker.git
cd StarCof-openvideomaker

# 2. 配置（交互式；路径不存在会给出下载地址）
python sop.py setup

# 3. 用你选的 Python 安装字幕依赖
<python> -m pip install -r requirements.txt

# 4. 启动 VoiceStudio，然后体检
python sop.py doctor

# 5. 创建任务（任意主题）
python sop.py init "你的主题或标题" --slug my-topic
#    或使用模型测评预设：
#    python sop.py intel → python sop.py new <编号> → python sop.py benchmark <run> → python sop.py brief <run>

# 6. 写 state/runs/<run>/script.txt，把全文给用户确认，然后：
python sop.py approve <run> s1 --note "用户确认台词"

# 7. 搜集素材（截图 / sop.py fetch <run> <url> / 用户上传到 assets/inbox/），然后：
python sop.py assets <run>
python sop.py approve <run> a1 --note "用户确认素材"

# 8. 配音 + 字幕，然后 D1/D2/D3 门禁：
python sop.py voice <run>
python sop.py lensflow <run>
#    ... D2 首镜预览与确认 → 渲全片 → D3 BGM → sop.py montage <run> → sop.py deliver <run>
```

`sop.py setup` 会依次询问：

1. **Python**（装 `faster-whisper` 的解释器）
2. **ffmpeg** 可执行文件
3. **参考音频**（10–30 秒干净人声）
4. **yt-dlp** 可执行文件（可选，下载素材用）
5. **video-talkcraft** skill 目录（可选）

非交互示例：

```powershell
python sop.py setup --python <PYTHON_EXE> --ffmpeg <FFMPEG_EXE> --ref <REF_AUDIO> `
  --yt-dlp <YTDLP_EXE> --talkcraft-skill <TALK_CRAFT_DIR>
```

配置写入 `config.json`（**已 gitignore**）。个人路径、参考音频、BGM 不要提交进 Git。

---

## 命令一览

| 命令 | 作用 |
|---|---|
| `sop.py setup` | 交互式路径配置，缺依赖给下载地址 |
| `sop.py doctor` | 检查 Python、ffmpeg、faster-whisper、yt-dlp、Node.js、VoiceStudio、参考音频、TTS、skill |
| `sop.py init "<主题>"` | 创建任意主题任务（不需要 benchmark） |
| `sop.py intel` | 模型测评预设：列出 ≤10 条新模型候选（AIHOT + HuggingFace） |
| `sop.py new <编号>` | 模型测评预设：用候选创建 run |
| `sop.py radar [关键词]` | 搜索 free-model-radar 模型目录 |
| `sop.py benchmark <run>` | 模型测评预设：抓真实实测数据 + 原始证据 |
| `sop.py brief <run>` | 模型测评预设：输出写稿用的紧凑数据摘要 |
| `sop.py assets <run>` | 扫描 `assets/` 生成 `assets.json` 素材清单 |
| `sop.py fetch <run> <url>` | 用 yt-dlp 下载视频/音频到 `assets/downloads/` |
| `sop.py voice <run>` | 克隆配音 + faster-whisper 字幕（要求 S1 已确认） |
| `sop.py lensflow <run>` | D1 素材候选（无素材库自动跳过） |
| `sop.py approve <run> s1\|a1\|d1\|d2\|d3` | 写入人工确认（S1/A1 必须带 `--note`；D2 必须带 `--preview`） |
| `sop.py bgm <run> <路径>` | 导入用户确认的 BGM |
| `sop.py done <run> d2 --file <mp4>` | 登记渲染好的全片 |
| `sop.py montage <run>` | ffmpeg 侧链混 BGM + 生成 `timeline.otio` |
| `sop.py deliver <run>` | 打包 `delivery/<run>/` 并生成 manifest |
| `sop.py status [run]` | 查看门禁、产物、下一步 |

---

## 五道人工门禁（代码强制）

| 门禁 | 规则 |
|---|---|
| **S1** 台词 | `script.txt` 必须由用户确认（`--note`）；确认后改动台词，`voice` 会拒绝执行直到重新确认 |
| **A1** 素材 | `sop.py assets` 生成的清单必须由用户确认（`--note`）；素材变动后 A1 自动回到 pending；纯代码动效也要确认空清单 |
| **D1** 素材候选 | 有候选必须用户选；无素材库可自动跳过 |
| **D2** 首镜 | 必须有用户确认过的首镜预览文件，才能继续渲全片 |
| **D3** BGM | 必须有用户确认的 `bgm.mp3`，才能混音 |

---

## 交付内容

`delivery/<run>/` 包含：

- `final_montage.mp4` — 混入 BGM（人声出现时自动压低）的成片
- `talkcraft_output.mp4` — 无 BGM 全片
- `timeline.otio` — 可编辑时间线（视频轨 + 音频轨）
- `talkcraft/` — Remotion 源码工程（不含 `node_modules`）
- `voiceover.wav`、`subtitles.srt`、`script.txt`
- `assets.json`、`script_review.json`、`asset_review.json`、`assets/`（含 `sources.json`）
- `trigger.json`、`first_shot.json`、`selected_shots.json`、`bgm.mp3`
- `benchmark.json` + `evidence/`（仅模型测评预设）
- `manifest.json` — 文件清单与大小

---

## 文档

- [全流程技术栈与开源工具清单](docs/TOOLCHAIN.zh-CN.md) — 每个工具的作用、下载地址、`doctor` 检测、自动/手动安装命令与 Agent 缺工具规范
- [Agent 使用指南（简体中文）](docs/AGENT_GUIDE.zh-CN.md) — 完整流程、环境、TTS 踩坑、门禁、排错、验收清单
- [Agent Guide (English)](docs/AGENT_GUIDE.en.md) — full workflow, setup, TTS pitfalls, gates, troubleshooting
- [Agent skill 入口](skills/openvideomaker/SKILL.md)
- [视频技术调研](docs/video-tech-research.md) — Remotion / 视频开源仓库与授权调研
- [视觉灵感卡](docs/visual-recipes.md) — 从 awesome-opus5-5-videos 精选的 14 条动效灵感（借手法，不搬 prompt）
- [Remotion 组件模式](docs/remotion-patterns.md) — 可直接粘贴的淡动态背景板、环境动效、章节进度条、常驻主播 PIP
- [导演手册](docs/director-playbook.md) — 高留存解释视频：3 秒钩子、3.5–5 秒换焦、每拍字数预算、-14 LUFS 母带与质检（借鉴 doorlessai/explainer-video）
- 配音后处理工具 — `tools/audio_rework.py`：压长停顿 + 提速 + 响度归一 + 时间轴重排

---

## 授权说明

- 本仓库采用 [MIT License](LICENSE)。
- Remotion 有独立授权：个人及 ≤3 员工组织免费，更大组织需 Remotion Company License。
- VoiceStudio 为 AGPL-3.0；video-shotcraft 为 Apache-2.0；GSAP 商用免费但非 OSI 开源。商用前请逐项核对依赖与素材授权。
- 只克隆本人或已获授权的声音；BGM、字体、图片、LUT 需确认授权。

---

## 参与贡献

欢迎提 Issue 和 Pull Request。请勿提交个人路径、密钥、参考音频或私有素材。
