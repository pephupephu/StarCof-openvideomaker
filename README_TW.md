# StarCof OpenVideoMaker

<p align="center">
  <img src="assets/logo.jpg" alt="StarCof OpenVideoMaker" width="200" />
</p>

[English](README.md) | [简体中文](README_CN.md) | 繁體中文 | [日本語](README_JP.md) | [한국어](README_KO.md) | [Español](README_ES.md) | [Français](README_FR.md) | [Русский](README_RU.md) | [Português](README_PT.md) | [Deutsch](README_DE.md)

**一條由 AI Agent 驅動、不限定主題的影片流水線：把任意主題或文案，做成約 60 秒、克隆人聲、帶 Remotion 動效與字幕的影片，自動混入 BGM，並交付可編輯的完整影片包——在台詞、素材、生成前都有人工確認門禁。**

StarCof OpenVideoMaker 是面向任意編碼 Agent（OpenCode / Claude Code / Codex 等）的通用影片 SOP。Agent 透過確定性編排器 `sop.py` 完成：深度思考主題 → 寫口播稿 → **S1 台詞確認** → 搜集素材（截圖 / yt-dlp / 使用者上傳）→ **A1 素材確認** → 克隆配音（VoiceStudio / OmniVoice）→ faster-whisper 字幕 → D1/D2/D3 人工門禁 → Remotion 動效渲染 → ffmpeg 混 BGM → 可編輯交付包。

**任何內容都能做**——知識科普、產品介紹、資訊解讀、教學、故事旁白……同時內建**可選的模型評測預設**：從 free-model-radar 抓真實實測數據，找不到就停，絕不編造數字。

全程**不自動發布**。

---

## 亮點

- **任意主題，同一套 SOP** — `sop.py init "<主題>"` 建立任務，寫稿後走同樣的門禁與渲染流程。
- **先思考 → 確認台詞 → 確認素材 → 共同設計 → 生成** — S1（台詞）與 A1（素材）由程式碼強制：使用者沒確認台詞不配音，使用者沒確認素材清單不進入設計與渲染。
- **內建素材流程** — 網頁截圖、`sop.py fetch`（yt-dlp）下載、或使用者上傳到 `assets/inbox/`；`sop.py assets` 產生帶來源與對應場景的清單。
- **可選的模型評測預設** — `intel → new → benchmark → brief` 接入 [free-model-radar](https://fm.ggball.top) 真實數據；找不到匹配就停止，絕不編造。
- **克隆人聲，不用預設音色** — 本地 [VoiceStudio / OmniVoice](https://github.com/debpalash/VoiceStudio) + 使用者自己的參考音訊；沒有參考音訊直接拒絕執行。
- **可編輯交付** — Remotion 原始碼工程、`subtitles.srt`、`voiceover.wav`、`timeline.otio`，以及混好 BGM 的 `final_montage.mp4`。
- **五道人工門禁（程式碼強制）** — S1 台詞、A1 素材、D1 素材候選、D2 首鏡、D3 BGM。
- **互動式設定** — `sop.py setup` 逐項詢問本地路徑；路徑缺失會提示並給出下載網址。
- **對 Agent 友好** — CLI 輸出 ≤24 行、長輸出寫入日誌、附 token 紀律指南。
- **多語言文件** — 10 種語言 README + 中英文詳細 Agent 指南。

---

## 流程

```
# 通用（任意主題）
sop.py setup → doctor → sop.py init "<主題>"
→ 深度思考 + 寫口播稿 → 使用者確認台詞（S1）
→ 搜集素材（截圖 / yt-dlp / 使用者上傳）→ sop.py assets → 使用者確認素材（A1）
→ 設計分鏡 + 克隆配音與字幕 → D1 素材門禁 → D2 首鏡確認 → 渲染全片
→ D3 BGM 確認 → montage（側鏈混音 + OTIO）→ deliver 交付

# 可選的模型評測預設
intel → 使用者選題 → new → benchmark（真實數據）→ brief → 之後同上
```

---

## 環境依賴

| 軟體 | 用途 | 下載 / 安裝 |
|---|---|---|
| Windows 10/11 + PowerShell | 目前腳本按 Windows 撰寫 | — |
| Python 3.12 | 執行 `sop.py` 和 TTS 適配器 | https://www.python.org/downloads/ |
| Python 3.10+ + faster-whisper | 字幕 | `python -m pip install faster-whisper` |
| ffmpeg / ffprobe | 探測、混音、抽幀 | https://ffmpeg.org/download.html |
| yt-dlp（可選） | 下載影片/音訊素材 | https://github.com/yt-dlp/yt-dlp |
| Node.js 20+ / npm | Remotion 渲染 | https://nodejs.org/ |
| VoiceStudio（OmniVoice Studio） | 本地克隆 TTS，`127.0.0.1:3900` | https://github.com/debpalash/VoiceStudio |
| video-talkcraft | 動效規範 skill（可選，建議） | https://github.com/Vincentwei1021/video-talkcraft |
| video-shotcraft | 124 張鏡頭卡 + demo（可選） | https://github.com/Vincentwei1021/video-shotcraft |

**硬體**：建議 GPU 8GB+ 顯存（12GB+ 更佳）跑 OmniVoice；記憶體 16GB+；可用磁碟 30GB+（建議 60GB+）。

**素材**：10–30 秒乾淨、未被加速的本人授權參考音訊；有商用授權的 BGM；需要放進影片的圖片/影片/音訊（可選）。

---

## 快速開始

```powershell
# 1. 克隆
git clone https://github.com/pephupephu/StarCof-openvideomaker.git
cd StarCof-openvideomaker

# 2. 設定（互動式；路徑不存在會給出下載網址）
python sop.py setup

# 3. 用你選的 Python 安裝字幕依賴
<python> -m pip install -r requirements.txt

# 4. 啟動 VoiceStudio，然後體檢
python sop.py doctor

# 5. 建立任務（任意主題）
python sop.py init "你的主題或標題" --slug my-topic
#    或使用模型評測預設：
#    python sop.py intel → python sop.py new <編號> → python sop.py benchmark <run> → python sop.py brief <run>

# 6. 寫 state/runs/<run>/script.txt，把全文給使用者確認，然後：
python sop.py approve <run> s1 --note "使用者確認台詞"

# 7. 搜集素材（截圖 / sop.py fetch <run> <url> / 使用者上傳到 assets/inbox/），然後：
python sop.py assets <run>
python sop.py approve <run> a1 --note "使用者確認素材"

# 8. 配音 + 字幕，然後 D1/D2/D3 門禁：
python sop.py voice <run>
python sop.py lensflow <run>
#    ... D2 首鏡預覽與確認 → 渲染全片 → D3 BGM → sop.py montage <run> → sop.py deliver <run>
```

`sop.py setup` 會依序詢問：

1. **Python**（裝 `faster-whisper` 的解釋器）
2. **ffmpeg** 可執行檔
3. **參考音訊**（10–30 秒乾淨人聲）
4. **yt-dlp** 可執行檔（可選，下載素材用）
5. **video-talkcraft** skill 目錄（可選）

非互動範例：

```powershell
python sop.py setup --python <PYTHON_EXE> --ffmpeg <FFMPEG_EXE> --ref <REF_AUDIO> `
  --yt-dlp <YTDLP_EXE> --talkcraft-skill <TALK_CRAFT_DIR>
```

設定寫入 `config.json`（**已 gitignore**）。個人路徑、參考音訊、BGM 不要提交進 Git。

---

## 命令一覽

| 命令 | 作用 |
|---|---|
| `sop.py setup` | 互動式路徑設定，缺依賴給下載網址 |
| `sop.py doctor` | 檢查 Python、ffmpeg、faster-whisper、yt-dlp、Node.js、VoiceStudio、參考音訊、TTS、skill |
| `sop.py init "<主題>"` | 建立任意主題任務（不需要 benchmark） |
| `sop.py intel` / `new` / `benchmark` / `brief` | 模型評測預設：候選、建 run、真實數據、摘要 |
| `sop.py assets <run>` | 掃描 `assets/` 並產生 `assets.json` 素材清單 |
| `sop.py fetch <run> <url>` | 用 yt-dlp 下載影片/音訊到 `assets/downloads/` |
| `sop.py voice <run>` | 克隆配音 + faster-whisper 字幕（要求 S1 已確認） |
| `sop.py lensflow <run>` | D1 素材候選（無素材庫自動跳過） |
| `sop.py approve <run> s1\|a1\|d1\|d2\|d3` | 寫入人工確認（S1/A1 必須帶 `--note`；D2 必須帶 `--preview`） |
| `sop.py bgm <run> <路徑>` | 匯入使用者確認的 BGM |
| `sop.py done <run> d2 --file <mp4>` | 登記渲染好的全片 |
| `sop.py montage <run>` | ffmpeg 側鏈混 BGM + 生成 `timeline.otio` |
| `sop.py deliver <run>` | 打包 `delivery/<run>/` 並生成 manifest |
| `sop.py status [run]` | 查看門禁、產物、下一步 |

---

## 五道人工門禁（程式碼強制）

| 門禁 | 規則 |
|---|---|
| **S1** 台詞 | `script.txt` 必須由使用者確認（`--note`）；確認後改動台詞，`voice` 會拒絕執行直到重新確認 |
| **A1** 素材 | `sop.py assets` 產生的清單必須由使用者確認（`--note`）；素材變動後 A1 自動回到 pending；純代碼動效也要確認空清單 |
| **D1** 素材候選 | 有候選必須使用者選；無素材庫可自動跳過 |
| **D2** 首鏡 | 必須有使用者確認過的首鏡預覽檔案，才能繼續渲染全片 |
| **D3** BGM | 必須有使用者確認的 `bgm.mp3`，才能混音 |

---

## 交付內容

`delivery/<run>/` 包含：

- `final_montage.mp4` — 混入 BGM（人聲出現時自動壓低）的成片
- `talkcraft_output.mp4` — 無 BGM 全片
- `timeline.otio` — 可編輯時間線（影片軌 + 音訊軌）
- `talkcraft/` — Remotion 原始碼工程（不含 `node_modules`）
- `voiceover.wav`、`subtitles.srt`、`script.txt`
- `assets.json`、`script_review.json`、`asset_review.json`、`assets/`（含 `sources.json`）
- `trigger.json`、`first_shot.json`、`selected_shots.json`、`bgm.mp3`
- `benchmark.json` + `evidence/`（僅模型評測預設）
- `manifest.json` — 檔案清單與大小

---

## 文件

- [Agent 使用指南（简体中文）](docs/AGENT_GUIDE.zh-CN.md)
- [Agent Guide (English)](docs/AGENT_GUIDE.en.md)
- [Agent skill 入口](skills/openvideomaker/SKILL.md)
- [影片技術調研](docs/video-tech-research.md)
- [視覺靈感卡](docs/visual-recipes.md) — 從 awesome-opus5-5-videos 精選的 14 條動效靈感（借手法，不搬 prompt）
- [Remotion 元件模式](docs/remotion-patterns.md) — 可直接貼上的淡動態背景板、環境動效、章節進度條、常駐主播 PIP
- 配音後處理工具 — `tools/audio_rework.py`：壓長停頓 + 提速 + 響度歸一 + 時間軸重排

---

## 授權說明

- 本倉庫採用 [MIT License](LICENSE)。
- Remotion 有獨立授權：個人及 ≤3 員工組織免費，更大組織需 Remotion Company License。
- VoiceStudio 為 AGPL-3.0；video-shotcraft 為 Apache-2.0；GSAP 商用免費但非 OSI 開源。商用前請逐項核對授權。
- 只克隆本人或已獲授權的聲音；BGM、字體、圖片、LUT 需確認授權。

---

## 參與貢獻

歡迎提 Issue 和 Pull Request。請勿提交個人路徑、密鑰、參考音訊或私有素材。
