# StarCof OpenVideoMaker

[English](README.md) | [简体中文](README_CN.md) | 繁體中文 | [日本語](README_JP.md) | [한국어](README_KO.md) | [Español](README_ES.md) | [Français](README_FR.md) | [Русский](README_RU.md) | [Português](README_PT.md) | [Deutsch](README_DE.md)

**一條由 AI Agent 驅動的影片流水線：把一個剛發布的新模型，變成約 60 秒、克隆人聲、數據真實的評測影片——產出可編輯 Remotion 工程與完整交付包。**

StarCof OpenVideoMaker 面向「模型評測快反 SOP v2.1」。任何能讀寫檔案、執行命令的編碼 Agent（OpenCode / Claude Code / Codex 等）透過確定性編排器 `sop.py`，完成情報收集、真實實測數據抓取、口播稿撰寫、克隆配音、字幕生成、Remotion 動效渲染、BGM 混音與交付打包。

全程**不自動發布**，**絕不偽造實測數據**。

---

## 亮點

- **只用真實數據** — 實測指標來自 [free-model-radar](https://fm.ggball.top)（`/api/results`、`/api/trends`）；找不到匹配就停止，絕不編造數字。
- **克隆人聲，不用預設音色** — 本地 [VoiceStudio / OmniVoice](https://github.com/debpalash/VoiceStudio) + 使用者自己的參考音訊；沒有參考音訊直接拒絕執行。
- **可編輯交付** — Remotion 原始碼工程、`subtitles.srt`、`voiceover.wav`、`timeline.otio`，以及混好 BGM 的 `final_montage.mp4`。
- **三道人工門禁** — D1 素材、D2 首鏡、D3 BGM 都寫在程式碼裡強制校驗，不只是提示詞。
- **互動式設定** — `sop.py setup` 逐項詢問本地路徑；路徑缺失會提示並給出下載網址。
- **對 Agent 友好** — CLI 輸出 ≤24 行、長輸出寫入日誌、附 token 紀律指南。
- **多語言文件** — 10 種語言 README + 中英文詳細 Agent 指南。

---

## 流程

```
sop.py setup → doctor → intel → 使用者選題 → benchmark → brief
→ 寫口播稿 → voice（克隆配音+字幕）→ D1 素材門禁
→ D2 首鏡預覽 → 渲染全片 → D3 BGM 確認
→ montage（側鏈混音 + OTIO）→ deliver 交付
```

---

## 環境依賴

| 軟體 | 用途 | 下載 / 安裝 |
|---|---|---|
| Windows 10/11 + PowerShell | 目前腳本按 Windows 撰寫 | — |
| Python 3.12 | 執行 `sop.py` 和 TTS 適配器 | https://www.python.org/downloads/ |
| Python 3.10+ + faster-whisper | 字幕 | `python -m pip install faster-whisper` |
| ffmpeg / ffprobe | 探測、混音、抽幀 | https://ffmpeg.org/download.html |
| Node.js 20+ / npm | Remotion 渲染 | https://nodejs.org/ |
| VoiceStudio（OmniVoice Studio） | 本地克隆 TTS，`127.0.0.1:3900` | https://github.com/debpalash/VoiceStudio |
| video-talkcraft | 動效規範 skill（可選，建議） | https://github.com/Vincentwei1021/video-talkcraft |
| video-shotcraft | 124 張鏡頭卡 + demo（可選） | https://github.com/Vincentwei1021/video-shotcraft |

**硬體**：建議 GPU 8GB+ 顯存（12GB+ 更佳）跑 OmniVoice；記憶體 16GB+；可用磁碟 30GB+（建議 60GB+）。

**素材**：10–30 秒乾淨、未被加速的本人授權參考音訊；有商用授權的 BGM。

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
```

`sop.py setup` 會依序詢問：

1. **Python**（裝 `faster-whisper` 的解釋器）
2. **ffmpeg** 可執行檔
3. **參考音訊**（10–30 秒乾淨人聲）
4. **video-talkcraft** skill 目錄（可選）

非互動範例：

```powershell
python sop.py setup --python <PYTHON_EXE> --ffmpeg <FFMPEG_EXE> --ref <REF_AUDIO> `
  --talkcraft-skill <TALK_CRAFT_DIR>
```

設定寫入 `config.json`（**已 gitignore**）。個人路徑、參考音訊、BGM 不要提交進 Git。

---

## 命令一覽

| 命令 | 作用 |
|---|---|
| `sop.py setup` | 互動式路徑設定，缺依賴給下載網址 |
| `sop.py doctor` | 檢查 Python、ffmpeg、faster-whisper、Node.js、VoiceStudio、參考音訊、TTS、skill |
| `sop.py intel` | 列出 ≤10 條新模型候選（AIHOT + HuggingFace） |
| `sop.py new <編號>` | 用候選建立 run |
| `sop.py radar [關鍵詞]` | 搜尋 free-model-radar 模型目錄 |
| `sop.py benchmark <run>` | 抓真實實測數據 + 原始證據 |
| `sop.py brief <run>` | 輸出寫稿用的精簡數據摘要 |
| `sop.py voice <run>` | 克隆配音 + faster-whisper 字幕 |
| `sop.py lensflow <run>` | D1 素材候選（無素材庫自動跳過） |
| `sop.py approve <run> d1\|d2\|d3` | 寫入人工確認（D2 必須帶 `--preview`） |
| `sop.py bgm <run> <路徑>` | 匯入使用者確認的 BGM |
| `sop.py done <run> d2 --file <mp4>` | 登記渲染好的全片 |
| `sop.py montage <run>` | ffmpeg 側鏈混 BGM + 生成 `timeline.otio` |
| `sop.py deliver <run>` | 打包 `delivery/<run>/` 並生成 manifest |
| `sop.py status [run]` | 查看門禁、產物、下一步 |

---

## 三道人工門禁（程式碼強制）

| 門禁 | 規則 |
|---|---|
| **D1** 素材 | 有候選必須使用者選；無素材庫可自動跳過 |
| **D2** 首鏡 | 必須有使用者確認過的首鏡預覽檔案，才能繼續渲全片 |
| **D3** BGM | 必須有使用者確認的 `bgm.mp3`，才能混音 |

---

## 交付內容

`delivery/<run>/` 包含：

- `final_montage.mp4` — 混入 BGM（人聲出現時自動壓低）的成片
- `talkcraft_output.mp4` — 無 BGM 全片
- `timeline.otio` — 可編輯時間線（視訊軌 + 音訊軌）
- `talkcraft/` — Remotion 原始碼工程（不含 `node_modules`）
- `voiceover.wav`、`subtitles.srt`、`script.txt`
- `benchmark.json` + `evidence/`、`trigger.json`、`first_shot.json`、`selected_shots.json`、`bgm.mp3`
- `manifest.json` — 檔案清單與大小

---

## 文件

- [Agent 使用指南（简体中文）](docs/AGENT_GUIDE.zh-CN.md) — 完整流程、環境、TTS 踩坑、門禁、排錯、驗收清單
- [Agent Guide (English)](docs/AGENT_GUIDE.en.md) — full workflow, setup, TTS pitfalls, gates, troubleshooting
- [Agent skill 入口](skills/model-review-agent/SKILL.md)
- [影片技術調研](docs/video-tech-research.md) — Remotion / 影片開源倉庫與授權調研

---

## 授權說明

- 本倉庫採用 [MIT License](LICENSE)。
- Remotion 有獨立授權：個人及 ≤3 員工組織免費，更大組織需 Remotion Company License。
- VoiceStudio 為 AGPL-3.0；video-shotcraft 為 Apache-2.0；GSAP 商用免費但非 OSI 開源。商用前請逐項核對依賴與素材授權。
- 只克隆本人或已獲授權的聲音；BGM、字體、圖片、LUT 需確認授權。

---

## 參與貢獻

歡迎提 Issue 和 Pull Request。請勿提交個人路徑、密鑰、參考音訊或私有素材。
