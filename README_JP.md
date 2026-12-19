# StarCof OpenVideoMaker

[English](README.md) | [简体中文](README_CN.md) | [繁體中文](README_TW.md) | 日本語 | [한국어](README_KO.md) | [Español](README_ES.md) | [Français](README_FR.md) | [Русский](README_RU.md) | [Português](README_PT.md) | [Deutsch](README_DE.md)

**AI Agent 駆動・テーマ自由の動画制作パイプライン。任意のテーマや台本を、約 60 秒の声クローン・Remotion モーショングラフィックス・字幕付き動画にし、BGM をミックスして編集可能なパッケージとして納品します。**

StarCof OpenVideoMaker は、コーディング Agent（OpenCode / Claude Code / Codex など）向けの汎用動画 SOP です。Agent が決定論的なオーケストレーター `sop.py` を操作し、台本 → 声クローン（VoiceStudio / OmniVoice）→ faster-whisper 字幕 → D1/D2/D3 の人間ゲート → Remotion レンダリング → ffmpeg で BGM ミックス → 編集可能な納品パッケージ、まで実行します。

**あらゆるテーマに対応**：解説、製品紹介、ニュース解説、チュートリアル、ストーリー朗読など。**モデルレビューのプリセット**も同梱し、free-model-radar から実測データを取得します（該当なしなら停止し、数字を捏造しません）。

**自動投稿は一切行いません。**

---

## ハイライト

- **任意のテーマを 1 つの SOP で** — `sop.py init "<テーマ>"` でタスクを作成し、台本を書けば同じゲートとレンダリング工程に乗ります。
- **任意のモデルレビュー preset** — `intel → new → benchmark → brief` で [free-model-radar](https://fm.ggball.top) の実データを取得。見つからなければ停止し、捏造しません。
- **プリセット音声ではなく声クローン** — ローカルの [VoiceStudio / OmniVoice](https://github.com/debpalash/VoiceStudio) とユーザー自身の参照音声を使用。参照音声がなければ実行を拒否します。
- **編集可能な納品物** — Remotion ソースプロジェクト、`subtitles.srt`、`voiceover.wav`、`timeline.otio`、BGM ミックス済みの `final_montage.mp4`。
- **3 つの人間ゲートをコードで強制** — D1 素材、D2 最初のショット、D3 BGM。
- **対話式セットアップ** — `sop.py setup` がパスを質問し、存在しない場合はダウンロード URL を表示。
- **Agent フレンドリー** — CLI 出力 ≤24 行、ログはファイルへ、トークン節約ガイド付き。
- **多言語ドキュメント** — 10 言語の README と中英語の詳細 Agent ガイド。

---

## パイプライン

```
# 汎用（任意のテーマ）
sop.py setup → doctor → sop.py init "<テーマ>" → 台本 → voice（クローン音声+字幕）
→ D1 素材ゲート → D2 最初のショット確認 → 本編レンダリング → D3 BGM 確認
→ montage（サイドチェーンミックス + OTIO）→ deliver 納品

# 任意のモデルレビュー preset
intel → ユーザーがモデル選択 → new → benchmark（実データ）→ brief → 上記と同じ
```

---

## 必要なもの

| ソフトウェア | 用途 | ダウンロード |
|---|---|---|
| Windows 10/11 + PowerShell | 現在のスクリプトは Windows 向け | — |
| Python 3.12 | `sop.py` と TTS アダプター | https://www.python.org/downloads/ |
| Python 3.10+ + faster-whisper | 字幕 | `python -m pip install faster-whisper` |
| ffmpeg / ffprobe | 長さ取得、ミックス、フレーム抽出 | https://ffmpeg.org/download.html |
| Node.js 20+ / npm | Remotion レンダリング | https://nodejs.org/ |
| VoiceStudio（OmniVoice Studio） | ローカル声クローン TTS（`127.0.0.1:3900`） | https://github.com/debpalash/VoiceStudio |
| video-talkcraft | モーション設計 skill（任意・推奨） | https://github.com/Vincentwei1021/video-talkcraft |
| video-shotcraft | 124 枚のショットカード + demo（任意） | https://github.com/Vincentwei1021/video-shotcraft |

**ハードウェア**：VRAM 8GB 以上（12GB 以上推奨）、RAM 16GB 以上、空き容量 30GB 以上（60GB 以上推奨）。

**素材**：10〜30 秒のクリーンで速度加工されていない、本人または許諾済みの参照音声。商用利用可能な BGM。

---

## クイックスタート

```powershell
# 1. クローン
git clone https://github.com/pephupephu/StarCof-openvideomaker.git
cd StarCof-openvideomaker

# 2. 設定（対話式。存在しないパスにはダウンロード URL を表示）
python sop.py setup

# 3. 選んだ Python で字幕依存をインストール
<python> -m pip install -r requirements.txt

# 4. VoiceStudio を起動してヘルスチェック
python sop.py doctor

# 5. タスク作成（任意のテーマ）
python sop.py init "テーマまたはタイトル" --slug my-topic
#    またはモデルレビュー preset：
#    python sop.py intel → python sop.py new <番号> → python sop.py benchmark <run> → python sop.py brief <run>

# 6. state/runs/<run>/script.txt を書いてから：
python sop.py voice <run>
python sop.py lensflow <run>
#    ... D2 最初のショット確認 → 本編レンダリング → D3 BGM → sop.py montage <run> → sop.py deliver <run>
```

`sop.py setup` が確認する項目：

1. **Python**（`faster-whisper` を入れるインタープリター）
2. **ffmpeg** 実行ファイル
3. **参照音声**（10〜30 秒のクリーンな声）
4. **video-talkcraft** skill ディレクトリ（任意）

非対話の例：

```powershell
python sop.py setup --python <PYTHON_EXE> --ffmpeg <FFMPEG_EXE> --ref <REF_AUDIO> `
  --talkcraft-skill <TALK_CRAFT_DIR>
```

設定は `config.json` に保存されます（**gitignore 済み**）。個人パス・参照音声・BGM は Git にコミットしないでください。

---

## コマンド一覧

| コマンド | 内容 |
|---|---|
| `sop.py setup` | パスを対話設定。不足時はダウンロード URL を表示 |
| `sop.py doctor` | Python、ffmpeg、faster-whisper、Node.js、VoiceStudio、参照音声、TTS、skill を確認 |
| `sop.py init "<テーマ>"` | 任意テーマのタスクを作成（benchmark 不要） |
| `sop.py intel` / `new` / `benchmark` / `brief` | モデルレビュー preset：候補、run 作成、実データ、要約 |
| `sop.py voice <run>` | 声クローン TTS + faster-whisper 字幕 |
| `sop.py lensflow <run>` | D1 素材候補（素材ライブラリ未設定なら自動スキップ） |
| `sop.py approve <run> d1\|d2\|d3` | 人間の承認を記録（D2 は `--preview` 必須） |
| `sop.py bgm <run> <パス>` | ユーザー確認済み BGM をインポート |
| `sop.py done <run> d2 --file <mp4>` | レンダリング済み本編を登録 |
| `sop.py montage <run>` | ffmpeg サイドチェーン BGM ミックス + `timeline.otio` |
| `sop.py deliver <run>` | `delivery/<run>/` を manifest 付きで梱包 |
| `sop.py status [run]` | ゲート、成果物、次の手順を表示 |

---

## 3 つの人間ゲート（コードで強制）

| ゲート | ルール |
|---|---|
| **D1** 素材 | 候補があればユーザーが選択。素材ライブラリなしなら自動スキップ可 |
| **D2** 最初のショット | ユーザー承認済みプレビューファイルがないと本編レンダリング不可 |
| **D3** BGM | ユーザー確認済み `bgm.mp3` がないとミックス不可 |

---

## 納品パッケージ

`delivery/<run>/`：`final_montage.mp4`（BGM ミックス済み）、`talkcraft_output.mp4`（BGM なし）、`timeline.otio`、`talkcraft/`（Remotion ソース、`node_modules` なし）、`voiceover.wav`、`subtitles.srt`、`script.txt`、`trigger.json`、`first_shot.json`、`selected_shots.json`、`bgm.mp3`、`manifest.json`。モデルレビュー preset では `benchmark.json` + `evidence/` も含みます。

---

## ドキュメント

- [Agent Guide (English)](docs/AGENT_GUIDE.en.md)
- [Agent 使用指南（简体中文）](docs/AGENT_GUIDE.zh-CN.md)
- [Agent skill 入口](skills/openvideomaker/SKILL.md)
- [動画技術調査](docs/video-tech-research.md)

---

## ライセンス

- 本リポジトリは [MIT License](LICENSE)。
- Remotion は独自ライセンス：個人および従業員 3 名以下の組織は無料、それ以上は Remotion Company License が必要。
- VoiceStudio は AGPL-3.0、video-shotcraft は Apache-2.0、GSAP は商用無料だが OSI 非準拠。商用前に各依存・素材のライセンスを確認してください。
- 声のクローンは本人または許諾済みの音声のみ。BGM・フォント・画像・LUT の権利も確認してください。

---

## コントリビュート

Issue と Pull Request を歓迎します。個人パス、API キー、参照音声、非公開素材はコミットしないでください。
