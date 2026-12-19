# StarCof OpenVideoMaker · 任意 Agent 使用指南（简体中文）

版本：v2.1（2026-12-19）
适用对象：任何能读写文件、执行命令的编码 Agent（OpenCode / Claude Code / Codex 等）。
目标：**任意主题**（知识科普、产品介绍、资讯解读、教程、模型测评……）都能做成一条 60 秒左右的克隆口播视频包，全程可复现、可编辑、不自动发布。

> 仓库根目录下文记为 `<REPO>`。所有状态、日志、产物在 `<REPO>\state\`；交付在 `<REPO>\delivery\`。

---

## 0. 一句话流程

**通用（任意主题）**
```
sop.py setup（选路径）→ doctor 体检 → sop.py init "<主题>" → 写口播稿
→ voice 克隆配音+字幕 → D1 素材门禁 → D2 首镜确认 → 渲全片
→ D3 BGM 确认 → montage 混音+OTIO → deliver 交付
```

**模型测评预设（可选，需要真实 benchmark 数据）**
```
intel 情报 → 用户选题 → new → benchmark 真实实测 → brief 摘要 → 之后同上
```

---

## 1. 目录结构

| 路径 | 用途 |
|---|---|
| `sop.py` | 主编排器：setup / doctor / init / intel / new / radar / benchmark / brief / voice / lensflow / approve / bgm / done / montage / deliver / status |
| `subtitle.py` | faster-whisper 字幕生成（由 `sop.py voice` 调用） |
| `selftest.py` | 离线自检（通用 run、门禁顺序、确认留痕、交付打包、OTIO 生成） |
| `tools/tts_voicestudio.py` | VoiceStudio 本地 REST 克隆 TTS 适配器 |
| `config.example.json` | 配置模板（`sop.py setup` 生成 `config.json`） |
| `config.json` | 本机配置（**已 gitignore，不要提交**） |
| `state/runs/<run>/` | 单次运行的脚本、配音、字幕、渲染工程、证据、日志 |
| `delivery/<run>/` | 交付包 |
| `skills/openvideomaker/SKILL.md` | 给 OpenCode 等 Agent 的精简流程入口 |
| `docs/AGENT_GUIDE.zh-CN.md` | 本指南 |
| `docs/AGENT_GUIDE.en.md` | 英文指南 |
| `docs/video-tech-research.md` | Remotion 商业视频开源仓库调研 |

---

## 2. 其他用户需要准备什么

### 2.1 硬件

| 项目 | 最低 | 建议 |
|---|---|---|
| GPU | 8GB 显存（OmniVoice 推理） | 12GB+（如 RTX 3060 12G） |
| 内存 | 16GB | 32GB |
| 磁盘 | 30GB 空闲 | 60GB+（模型 + node_modules + 渲染缓存） |
| CPU | 4 核 | 8 核+（Remotion 渲染吃 CPU） |

纯 CPU 也能跑通流程，但 TTS 和渲染会慢很多。

### 2.2 软件与下载地址

| 软件 | 用途 | 下载 / 安装 |
|---|---|---|
| Windows 10/11 + PowerShell | 当前命令按 Windows 写 | — |
| Python 3.12 | 跑 `sop.py`、TTS 适配器（标准库） | https://www.python.org/downloads/ |
| Python 3.10+ 环境 + faster-whisper | 出字幕 | `python -m pip install faster-whisper`（见 `requirements.txt`） |
| ffmpeg / ffprobe | 时长探测、混音、抽帧 | https://ffmpeg.org/download.html |
| Node.js 20+ / npm | Remotion 工程依赖 | https://nodejs.org/ |
| VoiceStudio（OmniVoice Studio） | 本地克隆 TTS，默认 `http://127.0.0.1:3900` | https://github.com/debpalash/VoiceStudio |
| video-talkcraft | Agent 动效规范（可选但强烈建议） | https://github.com/Vincentwei1021/video-talkcraft |
| video-shotcraft | 124 张镜头卡 + demo 源码（可选） | https://github.com/Vincentwei1021/video-shotcraft |
| AI-Montage-Agent | 仅预告片高光剪辑（可选，**不用于整片**） | https://github.com/zhangzhanglaila/AI-Montage-Agent |

> `sop.py setup` 会逐项询问路径；如果路径不存在，会提示并给出对应下载地址。Agent 也可以直接把用户给的路径作为参数传入（见 3.2）。

### 2.3 网络与数据源

- HuggingFace 访问：下载模型 / whisper 权重；国内网络可能需要代理
- VoiceStudio 本地端口默认 `127.0.0.1:3900`；如走代理，给 VoiceStudio 进程设置 `HTTP_PROXY` / `HTTPS_PROXY`，并设置 `NO_PROXY=127.0.0.1,localhost,::1`；代理地址用你自己的
- 模型测评预设额外使用：AIHOT 情报接口 `https://aihot.news/api/v1/items`、free-model-radar `https://fm.ggball.top/api/results` 与 `/api/trends`（免 key）

### 2.4 素材与授权

- **参考音频**：10–30 秒、干净、未加速的同一人声（克隆音色的前提）；本人授权，不得冒用他人音色
- **BGM**：用户自备或免版权库（Pixabay / Kenney），逐项确认商用授权
- **可选素材**：动漫人物图、产品截图、SFX；没有也能做纯代码动效版
- **字体**：商用可用的中英文字体
- **开源组件授权**：Remotion（个人/≤3 员工营利组织免费，更大组织需 Company License）、GSAP（商用免费但非开源）、video-shotcraft（Apache-2.0）等，详见第 14 节

### 2.5 必须由人做的决策

- 主题/选题：用户决定做什么内容（模型测评预设下从候选里挑模型）
- D1 素材：选哪些镜头（有素材库时）
- D2 首镜：看预览并明确「通过 / 改哪里」
- D3 BGM：给 BGM 或确认不用
- 终审：成片是否可交付

---

## 3. 安装与配置

### 3.1 克隆仓库

```powershell
git clone https://github.com/pephupephu/StarCof-openvideomaker.git
cd StarCof-openvideomaker
```

### 3.2 配置向导（推荐）

```powershell
python sop.py setup
```

逐项询问（直接回车用默认值）：

1. **Python**（装 faster-whisper 的解释器）→ 缺：https://www.python.org/downloads/
2. **ffmpeg 可执行文件** → 缺：https://ffmpeg.org/download.html
3. **参考音频**（10–30 秒干净人声）→ 缺：自行录制或准备已有 wav/mp3
4. **video-talkcraft skill 目录**（可选）→ 缺：https://github.com/Vincentwei1021/video-talkcraft

输入不存在的路径时，向导会提示「未找到」并给出下载地址，让你重新输入或确认仍使用。

也可以非交互传入：

```powershell
python sop.py setup --python <PYTHON_EXE> --ffmpeg <FFMPEG_EXE> --ref <REF_AUDIO> `
  --talkcraft-skill <TALK_CRAFT_DIR>
```

生成 `config.json`（含 `python`、`ffmpeg`、`voice_ref_wav`、`tts_cmd`、`talkcraft_skill` 等）。**不要提交 `config.json`**。

### 3.3 安装字幕依赖

```powershell
<python> -m pip install -r requirements.txt
```

### 3.4 启动 VoiceStudio

按 https://github.com/debpalash/VoiceStudio 的说明安装并启动本地后端，确认：

```powershell
Invoke-WebRequest http://127.0.0.1:3900/health
```

- 首次使用 OmniVoice 需下载约 3.1GB 权重；加载完成前合成会返回 503
- 模型空闲会自动卸载，下次合成会重新加载（首次约 1 分钟）
- 需要代理时，在启动 VoiceStudio 的进程里设置 `HTTP_PROXY` / `HTTPS_PROXY`，并设置 `NO_PROXY=127.0.0.1,localhost,::1`

### 3.5 体检

```powershell
python sop.py doctor
```

必须全部 OK，重点看：

- `python` / `ffmpeg` 路径存在
- `faster-whisper 字幕` 已安装
- `Node.js` 可用
- `VoiceStudio 后端` 可访问
- `参考音频 voice_ref_wav` 存在
- `克隆 TTS tts_cmd` 已配置
- `video-talkcraft` 目录存在（可选）
- `footage_root` 未配置时 D1 自动跳过（INFO）

---

## 4. 通用主题（任意内容）

```powershell
python sop.py init "<主题或标题>" --slug <英文短名> [--source <参考链接>]
```

创建 run（`trigger.json` + `state.json`，`kind=generic`），**不需要 benchmark**。之后直接跳到第 6 节写 `state/runs/<run>/script.txt`。

示例：

```powershell
python sop.py init "为什么天空是蓝色的" --slug sky-blue
python sop.py init "某产品开箱介绍" --slug product-intro
```

口播稿、配音、动效、门禁、混音、交付流程对所有主题完全一致。

---

## 5. 模型测评预设（可选）

仅当用户要做 AI 模型测评时使用。数据源：free-model-radar（免 key）。

```powershell
python sop.py intel
```

输出 ≤10 条候选（AIHOT 资讯 + HuggingFace 新模型），原样给用户选编号。

```powershell
python sop.py new <编号>
python sop.py benchmark <run>
# 名称匹配不到时：
python sop.py radar <关键词>
python sop.py benchmark <run> --match <子串>
python sop.py brief <run>
```

- 找不到匹配就报错停止，**绝不编造数字**
- `benchmark.json` 会保存原始证据到 `evidence/`
- `brief` 输出 ≤8 行紧凑摘要，给写稿用

**纪律**：候选清单不要展开 summary，不要替用户选题。

---

## 6. 口播稿

Agent 写 `state/runs/<run>/script.txt`：

- 默认 40–80 秒中文（约 180–320 字）；按用户要求的时长/语言调整
- 数字可写汉字；结构清晰（主题、要点、结论）
- 模型测评预设下只用 `brief` 里的真实数据：成功率、样本数、ttft、tok/s、延迟、更新时间；不编造功能、参数、排名
- 通用主题不要编造事实/数据，引用来源

---

## 7. 克隆配音 + 字幕

```powershell
python sop.py voice <run>
```

内部步骤：

1. `tools/tts_voicestudio.py` 用参考音频创建/复用 clone profile，调 `/v1/audio/speech` 出 `voiceover.wav`
2. `subtitle.py` 用 faster-whisper 出 `subtitles.srt`

### 参考音频与语速（踩过的坑）

- VoiceStudio 对 >20 秒参考音频报 `clone_ref_too_long`；适配器会自动裁前 9 秒
- 参考音频若被加速过，克隆出来也会偏快。正确做法是**把参考音频降速还原**，而不是给 TTS 加 `speed` 参数：
  ```powershell
  ffmpeg -y -i ref.mp3 -filter:a "atempo=0.68" -ac 1 -ar 24000 ref-slow.wav
  ```
  常见取值 0.62–0.70；把结果填进 `config.json` 的 `voice_ref_wav`（或重新运行 `sop.py setup`）
- 音色偏低沉时可做后处理提亮（保持时长不变）：
  ```powershell
  ffmpeg -y -i voiceover.wav -filter:a "asetrate=24000*1.06,aresample=24000,atempo=1/1.06,equalizer=f=180:t=q:w=0.8:g=-1.5,treble=g=2.5:f=3000" -ac 1 -ar 24000 out.wav
  ```
- 适配器 `--speed` 参数（0.25–4.0，>1 更快）只在参考音频无法更换时用

### 字幕校正

faster-whisper 对模型名、英文缩写、专有名词识别差。以 `script.txt` 为准逐条校正文字，保留 SRT 时间轴；过长 cue 按时间比例拆分。字幕以 1–2 行、每行 ≤18 个汉字为宜。

---

## 8. D1 素材门禁

```powershell
python sop.py lensflow <run>
```

- 无本地素材库（未配置 `footage_root`）：自动跳过并写 `selected_shots.json`（合规）
- 有素材库：在 `config.json` 配置 `footage_root`、`lensflow_cmd`（占位符 `{root}` `{script}` `{workdir}` `{out}`）等；候选清单交用户确认后：
  ```powershell
  python sop.py approve <run> d1 --select 1,2
  ```

---

## 9. D2 首镜 → 全片

### 9.1 制作首镜预览

交给渲染子代理，读两个 skill：

- `video-talkcraft` 的 `SKILL.md`（`sop.py doctor` 显示的目录）
- `video-shotcraft` 的 `SKILL.md`（https://github.com/Vincentwei1021/video-shotcraft ，124 张镜头卡 + demo 源码）

工程放在 `state/runs/<run>/talkcraft/remotion/`，输入：`voiceover.wav`、`script.txt`、校正后的 `subtitles.srt`。

首镜建议：

- 用 `spotlight-hero-card` / `product-card-progressive-assemble` 做主题卡（标题、要点、图示）
- 用 `outline-word-fill` / SVG 代码插画做技术解释
- 用 `circle-match-iris` / light-leak 做转场
- 深靛蓝底 + 青绿/紫罗兰/品红/香槟金/珊瑚多彩 washes，文字近白，bloom 提亮（配色可按主题调整）
- 动漫人物图/配图（可选）用 `AnimeCutIn` 组件：圆角玻璃卡 + Ken Burns + 按幕调色，避开字幕，单次 3–5 秒

输出 `talkcraft/first_shot_preview.mp4`，1920×1080@30，H.264+AAC。

### 9.2 用户确认（不可跳过）

用户明确说「通过」后：

```powershell
python sop.py approve <run> d2 --preview <首镜预览绝对路径> --note "用户确认"
```

### 9.3 渲全片

补全剩余镜头（数据可视化、结论、转场、配图 cut-in），渲染：

```powershell
python sop.py done <run> d2 --file <talkcraft_output.mp4>
```

输出 `state/runs/<run>/talkcraft_output.mp4`，时长应与配音一致，无 BGM。

---

## 10. D3 BGM → 混音 → 交付

### 10.1 导入 BGM 并确认

```powershell
python sop.py bgm <run> <bgm路径>
# 用户确认后：
python sop.py approve <run> d3 --note "用户指定 BGM"
```

### 10.2 混音 + OTIO

```powershell
python sop.py montage <run>
```

`sop.py montage` 用 ffmpeg 直接把 BGM 混入整片（侧链压缩：人声出现时 BGM 让位，开头淡入 / 结尾淡出），并生成 `timeline.otio`（视频轨 + BGM 轨）。等价滤镜：

```text
[0:a]asplit=2[v][sc];
[1:a]volume=0.18,afade=t=in:st=0:d=1.5,afade=t=out:st=<时长-1.8>:d=1.8[bg];
[bg][sc]sidechaincompress=threshold=0.06:ratio=8:attack=15:release=350[duck];
[v][duck]amix=inputs=2:duration=first:dropout_transition=0:normalize=0[a]
```

输出 `final_montage.mp4` 和 `timeline.otio`。

> 注意：`AI-Montage-Agent` 是**预告片高光剪辑**工具，对 60 秒整片只会输出 2–3 秒高光，不能用于整片混音；本仓库的 `sop.py montage` 已改为直接 ffmpeg 混音，不再依赖它。

### 10.3 交付

```powershell
python sop.py deliver <run>
```

输出 `delivery/<run>/`，含 `final_montage.mp4`、`talkcraft_output.mp4`、`timeline.otio`、配音、字幕、稿子、trigger、first_shot 等，以及 `manifest.json`（模型测评预设还会包含 `benchmark.json` + `evidence/`）。

`deliver` 已排除 `node_modules`/`.git`/`.venv`/`out`/`dist`/`logs`；若仍过大，检查是否有新增构建产物。

**禁止调用任何发布/投稿接口。**

---

## 11. 门禁与红线（硬性）

| 门禁 | 规则 |
|---|---|
| D1 素材 | 有候选必须用户选；无素材库可自动跳过 |
| D2 首镜 | 必须有用户确认过的首镜预览文件，否则 `approve d2` 拒绝 |
| D3 BGM | 必须有用户确认的 `bgm.mp3`，否则 `approve d3` 拒绝 |
| 实测数据（模型测评预设） | 只用 free-model-radar 真实数据，找不到就停，绝不伪造 |
| 声音 | 必须用用户提供的参考音频克隆，禁止默认音色 |
| 发布 | 全程不调用发布/投稿 API |
| 交付 | 未过三门禁 `deliver` 直接报错 |

---

## 12. Token 纪律（给 Agent 的硬要求）

1. 所有长命令输出重定向到日志：`command *> .logs\xxx.log`，只回读最后 10 行或 `ERR` 首行。
2. 不 `read` 生成的 `.mp4/.png`；用 `ffprobe` 看时长/分辨率，用 `Get-Item` 看大小。
3. 渲染、批量生图、整片重跑交给渲染子代理，只收 ≤3 行结论。
4. 任何 JSON/候选/清单不整份朗读；`sop.py` 输出已压到 ≤24 行。
5. 一次只跑一个渲染/生成步骤，拿到结果再走下一步。

---

## 13. 常见错误速查

| 现象 | 原因 | 处理 |
|---|---|---|
| `ERR VS_OFFLINE` | VoiceStudio 后端没启动 | 启动 VoiceStudio，检查 `http://127.0.0.1:3900/health` |
| `503 ... did not finish loading` | 模型首次下载/加载未完成 | 等模型加载完，重试；检查后端日志 |
| `clone_ref_too_long` | 参考音频 >20 秒 | 适配器会自动裁 9 秒；仍报错就手动裁 |
| `REF_TOO_SHORT` | 参考音频太短（<1KB） | 换 10–30 秒干净人声 |
| 配音语速不对 | 参考音频被加速/降速 | 用 `atempo` 调整参考音频，不用 `speed` 参数 |
| 字幕英文/模型名错 | whisper 识别差 | 以 `script.txt` 校正文字，保留时间轴 |
| `BENCHMARK_NOT_FOUND` | 雷达无该模型（模型测评预设） | `radar <关键词>` 找 modelId，`--match` 重试；找不到就停 |
| `GATE_LOCKED` | 门禁未确认 | 先走 D1/D2/D3 确认流程 |
| `FFMPEG_MISSING` | 未配置 ffmpeg | 运行 `sop.py setup` 选择 ffmpeg |
| `SETUP_PATH` | setup 传入路径不存在 | 重新运行 `sop.py setup` 并给出有效路径 |
| 交付包过大 | 带进 node_modules | `deliver` 已排除；确认没有新产物目录 |
| 配置里中文路径乱码 | 用 GBK 写过 config.json | 用 UTF-8 重写 `config.json` |

---

## 14. 可参考的开源仓库与授权

| 仓库 | 用途 | 授权 |
|---|---|---|
| `Vincentwei1021/video-shotcraft` | 124 张镜头卡 + demo | Apache-2.0 |
| `Vincentwei1021/video-talkcraft` | 口播视频 skill | 见仓库 LICENSE |
| `debpalash/VoiceStudio` | 本地克隆 TTS | AGPL-3.0 |
| `Remocn/remocn` | 935 个 Remotion 组件/转场 | MIT |
| `@remotion/effects` + `@remotion/luts` | LUT/调色/漏光 | Remotion License（需 ≥4.0.526） |
| GSAP SplitText | 逐字标题/字幕动效 | GSAP Standard License（商用免费，非 OSI） |
| anime.js / Motion | GSAP 的 MIT 替代 | MIT |
| Kenney / Pixabay | 免版权 SFX/BGM | CC0 / Pixabay License |
| `zhangzhanglaila/AI-Montage-Agent` | 预告片高光剪辑（可选） | 见仓库 LICENSE |

商用注意：Remotion 本身是 Remotion License（>3 员工营利组织需 Company License）；Freesound API 仅非商业免费；LUT/字体/素材单独核对授权。

---

## 15. 交给任意 Agent 的启动提示词（可直接复制）

```text
你在 StarCof-openvideomaker 仓库工作，执行任意主题的克隆口播视频流水线（v2.1）。
先读 docs/AGENT_GUIDE.zh-CN.md，严格按里面的流程和门禁执行。

硬性规则：
- 只用 sop.py 操作；长命令输出重定向日志，只读最后 10 行或 ERR 首行。
- 如果还没配置，运行 sop.py setup 让用户选择路径；缺依赖时给出提示和下载地址。
- 通用主题用 sop.py init "<主题>"；只有做模型测评时才走 intel/benchmark 预设，且只用 free-model-radar 真实数据，找不到就停，绝不伪造。
- D1/D2/D3 必须用户确认，不得跳过；不得调用发布/投稿 API。
- 配音必须用 config.json 的 voice_ref_wav 克隆，禁止默认音色。
- 渲染/整片重跑交给 renderer 子代理，只收 ≤3 行结论。

本轮任务：<填写：主题/内容 / 某 run 继续 / 只做配音 / 只做交付 ...>
```

---

## 16. 验收清单（交付前逐项打勾）

- [ ] `trigger.json` 有主题/模型来源、创建时间、URL（如有）
- [ ] 模型测评预设：`benchmark.json` 有真实数据与 evidence，无编造
- [ ] `script.txt` 与事实/benchmark 数字一致
- [ ] `voiceover.wav` 用的是用户参考音频，时长符合要求（默认 40–80 秒）
- [ ] `subtitles.srt` 文字已校正、时间轴对齐
- [ ] D1 已确认或合规跳过
- [ ] D2 首镜有用户确认记录（`first_shot.json`）
- [ ] `talkcraft_output.mp4` 时长与配音一致、无占位镜头
- [ ] D3 BGM 有用户确认（`bgm.mp3`）
- [ ] `final_montage.mp4` 有 BGM、人声清晰、无爆音
- [ ] `timeline.otio` 可打开、轨道正确
- [ ] `delivery/<run>/` 完整且体积合理
- [ ] 未调用任何发布/投稿接口
