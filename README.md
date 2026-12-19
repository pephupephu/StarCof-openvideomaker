# StarCof OpenVideoMaker

English | [简体中文](README_CN.md) | [繁體中文](README_TW.md) | [日本語](README_JP.md) | [한국어](README_KO.md) | [Español](README_ES.md) | [Français](README_FR.md) | [Русский](README_RU.md) | [Português](README_PT.md) | [Deutsch](README_DE.md)

**An agent-driven pipeline that turns a newly released AI model into a ~60-second, cloned-voice review video — with real benchmark data, editable Remotion project, and a complete delivery package.**

StarCof OpenVideoMaker is built for the "Model Review Fast-Response" workflow (SOP v2.1). A coding agent (OpenCode, Claude Code, Codex, ...) drives a deterministic orchestrator `sop.py` to collect intel, fetch real benchmark data, write a script, clone the user's voice, generate subtitles, build motion-graphics scenes with Remotion, mix BGM, and package an editable video project.

It **never publishes automatically** and **never fabricates benchmark numbers**.

---

## Highlights

- **Real data only** — benchmark metrics come from [free-model-radar](https://fm.ggball.top) (`/api/results`, `/api/trends`); if a model is missing, the pipeline stops instead of inventing numbers.
- **Voice cloning, not TTS presets** — uses [VoiceStudio / OmniVoice](https://github.com/debpalash/VoiceStudio) locally with the user's own reference audio; refuses to run without it.
- **Editable output** — Remotion source project, `subtitles.srt`, `voiceover.wav`, `timeline.otio`, plus a mixed `final_montage.mp4`.
- **Three human gates** — D1 footage selection, D2 first-shot approval, D3 BGM approval are enforced in code, not just in prompts.
- **Interactive setup** — `sop.py setup` asks for every local path; if something is missing it prints the download URL instead of failing silently.
- **Agent-friendly** — compact CLI output (≤24 lines), logs to files, and a token-discipline guide for subagents.
- **Multi-language docs** — READMEs in 10 languages plus detailed Chinese/English agent guides.

---

## Pipeline

```
sop.py setup → doctor → intel → user picks a model → benchmark → brief
→ script → voice (clone + subtitles) → D1 footage gate
→ D2 first-shot preview → render full video → D3 BGM approval
→ montage (sidechain mix + OTIO) → deliver
```

---

## Requirements

| Software | Purpose | Download |
|---|---|---|
| Windows 10/11 + PowerShell | Current scripts target Windows | — |
| Python 3.12 | Run `sop.py` and the TTS adapter | https://www.python.org/downloads/ |
| Python 3.10+ + faster-whisper | Subtitles | `python -m pip install faster-whisper` |
| ffmpeg / ffprobe | Probing, audio mix, frames | https://ffmpeg.org/download.html |
| Node.js 20+ / npm | Remotion rendering | https://nodejs.org/ |
| VoiceStudio (OmniVoice Studio) | Local cloned TTS on `127.0.0.1:3900` | https://github.com/debpalash/VoiceStudio |
| video-talkcraft | Motion-design skill (optional, recommended) | https://github.com/Vincentwei1021/video-talkcraft |
| video-shotcraft | 124 shot cards + demos (optional) | https://github.com/Vincentwei1021/video-shotcraft |

**Hardware**: GPU with 8GB+ VRAM recommended (12GB+ ideal) for OmniVoice; 16GB+ RAM; 30GB+ free disk (60GB+ recommended).

**Assets**: a 10–30s clean, un-sped-up reference voice clip you are authorized to clone; a BGM track you have rights to use.

---

## Quick start

```powershell
# 1. Clone
git clone https://github.com/pephupephu/StarCof-openvideomaker.git
cd StarCof-openvideomaker

# 2. Configure (interactive; missing paths print download links)
python sop.py setup

# 3. Install subtitle dependency with the Python you selected
<python> -m pip install -r requirements.txt

# 4. Start VoiceStudio, then verify everything
python sop.py doctor
```

`sop.py setup` asks for:

1. **Python** (the interpreter with `faster-whisper`)
2. **ffmpeg** executable
3. **Reference audio** (10–30s clean voice)
4. **video-talkcraft** skill directory (optional)

Non-interactive example:

```powershell
python sop.py setup --python <PYTHON_EXE> --ffmpeg <FFMPEG_EXE> --ref <REF_AUDIO> `
  --talkcraft-skill <TALK_CRAFT_DIR>
```

Configuration is saved to `config.json`, which is **gitignored**. Keep your personal paths, reference audio and BGM out of Git.

---

## Commands

| Command | What it does |
|---|---|
| `sop.py setup` | Interactive path configuration with download hints |
| `sop.py doctor` | Checks Python, ffmpeg, faster-whisper, Node.js, VoiceStudio, reference audio, TTS, skill |
| `sop.py intel` | Lists ≤10 new-model candidates (AIHOT + HuggingFace) |
| `sop.py new <index>` | Creates a run from a candidate |
| `sop.py radar [keyword]` | Searches the free-model-radar catalog |
| `sop.py benchmark <run>` | Fetches real benchmark data + raw evidence |
| `sop.py brief <run>` | Prints a compact data summary for script writing |
| `sop.py voice <run>` | Cloned TTS + faster-whisper subtitles |
| `sop.py lensflow <run>` | D1 footage candidates (auto-skips without a footage library) |
| `sop.py approve <run> d1\|d2\|d3` | Records human approval (D2 needs `--preview`) |
| `sop.py bgm <run> <path>` | Imports the user-confirmed BGM |
| `sop.py done <run> d2 --file <mp4>` | Registers the rendered full video |
| `sop.py montage <run>` | ffmpeg sidechain BGM mix + `timeline.otio` |
| `sop.py deliver <run>` | Packages `delivery/<run>/` with manifest |
| `sop.py status [run]` | Shows gates, artifacts, next step |

---

## Human gates (enforced in code)

| Gate | Rule |
|---|---|
| **D1** Footage | User selects candidates when a library exists; auto-skip allowed with no library |
| **D2** First shot | Requires a user-approved preview file before rendering the full video |
| **D3** BGM | Requires a user-confirmed `bgm.mp3` before mixing |

---

## Output package

`delivery/<run>/` contains:

- `final_montage.mp4` — full video with BGM mixed and ducked under voice
- `talkcraft_output.mp4` — full video without BGM
- `timeline.otio` — editable timeline (video + audio tracks)
- `talkcraft/` — Remotion source project (no `node_modules`)
- `voiceover.wav`, `subtitles.srt`, `script.txt`
- `benchmark.json` + `evidence/`, `trigger.json`, `first_shot.json`, `selected_shots.json`, `bgm.mp3`
- `manifest.json` — file list with sizes

---

## Documentation

- [Agent Guide (English)](docs/AGENT_GUIDE.en.md) — complete workflow, setup, TTS pitfalls, gates, troubleshooting, checklist
- [Agent Guide (简体中文)](docs/AGENT_GUIDE.zh-CN.md) — 完整流程、环境、踩坑、门禁、排错
- [Agent skill entry](skills/model-review-agent/SKILL.md)
- [Video tech research](docs/video-tech-research.md) — survey of Remotion/video open-source repos and licenses

---

## Licensing notes

- This repository is released under the [MIT License](LICENSE).
- Remotion has its own license: free for individuals and organizations with ≤3 employees; larger organizations need a Remotion Company License.
- VoiceStudio is AGPL-3.0; video-shotcraft is Apache-2.0; GSAP is free for commercial use but not OSI-licensed. Check each dependency and asset license before commercial use.
- Only clone voices you own or are authorized to use. Verify BGM, fonts, images, and LUT licenses.

---

## Contributing

Issues and pull requests are welcome. Please keep personal paths, API keys, reference audio, and private media out of commits.
