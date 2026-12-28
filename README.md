# StarCof OpenVideoMaker

<p align="center">
  <img src="assets/logo.jpg" alt="StarCof OpenVideoMaker" width="200" />
</p>

English | [简体中文](README_CN.md) | [繁體中文](README_TW.md) | [日本語](README_JP.md) | [한국어](README_KO.md) | [Español](README_ES.md) | [Français](README_FR.md) | [Русский](README_RU.md) | [Português](README_PT.md) | [Deutsch](README_DE.md)

**An agent-driven, topic-agnostic video production pipeline: turn any topic into an editable ~60-second cloned-voice video with Remotion motion graphics, subtitles, BGM mixing, and a complete delivery package — with human approval gates before script, assets, and generation.**

StarCof OpenVideoMaker is a general-purpose SOP for AI coding agents (OpenCode, Claude Code, Codex, ...). The agent drives a deterministic orchestrator `sop.py` through: deep topic thinking → script → **S1 script approval** → asset gathering (screenshots / yt-dlp / user uploads) → **A1 asset approval** → cloned voice (VoiceStudio / OmniVoice) → faster-whisper subtitles → D1/D2/D3 human gates → Remotion motion graphics → ffmpeg BGM mix → editable delivery package.

It works for **any content** — explainers, product intros, news breakdowns, tutorials, story narrations, and more. A **model-review preset** is included: it pulls real benchmark data from free-model-radar and refuses to fabricate numbers.

It **never publishes automatically**.

---

## Highlights

- **Any topic, one SOP** — `sop.py init "<topic>"` starts a run for any content; write the script and follow the same gates and render pipeline.
- **Think → approve script → approve assets → design → generate** — S1 (script) and A1 (assets) are enforced in code: no voice synthesis before the user confirms the script, no design/render before the user confirms the asset manifest.
- **Asset workflow built in** — web screenshots, `sop.py fetch` (yt-dlp) downloads, or user uploads in `assets/inbox/`; `sop.py assets` builds a manifest with sources and scene mapping.
- **Optional model-review preset** — `intel → new → benchmark → brief` adds real benchmark data from [free-model-radar](https://fm.ggball.top); if a model is missing, the pipeline stops instead of inventing numbers.
- **Voice cloning, not TTS presets** — uses [VoiceStudio / OmniVoice](https://github.com/debpalash/VoiceStudio) locally with the user's own reference audio; refuses to run without it.
- **Editable output** — Remotion source project, `subtitles.srt`, `voiceover.wav`, `timeline.otio`, plus a mixed `final_montage.mp4`.
- **Five human gates enforced in code** — S1 script, A1 assets, D1 footage selection, D2 first-shot approval, D3 BGM approval.
- **Interactive setup** — `sop.py setup` asks for every local path; if something is missing it prints the download URL instead of failing silently.
- **Agent-friendly** — compact CLI output (≤24 lines), logs to files, and a token-discipline guide for subagents.
- **Full open-source toolchain** — [TOOLCHAIN.en.md](docs/TOOLCHAIN.en.md) lists every tool (TTS, ASR, rendering, mixing, asset download, optional image/video generation) with download URLs and agent rules for missing tools (prompt manual download or auto-install).
- **Multi-language docs** — READMEs in 10 languages plus detailed Chinese/English agent guides.

---

## Pipeline

```
# Generic (any topic)
sop.py setup → doctor → sop.py init "<topic>"
→ think deeply + write script → user approves script (S1)
→ gather assets (screenshots / yt-dlp / user uploads) → sop.py assets → user approves assets (A1)
→ design + voice (clone + subtitles) → D1 footage gate → D2 first-shot approval → render full video
→ D3 BGM approval → montage (sidechain mix + OTIO) → deliver

# Optional model-review preset
intel → user picks a model → new → benchmark (real data) → brief → then same as above
```

---

## Requirements

| Software | Purpose | Download |
|---|---|---|
| Windows 10/11 + PowerShell | Current scripts target Windows | — |
| Python 3.12 | Run `sop.py` and the TTS adapter | https://www.python.org/downloads/ |
| Python 3.10+ + faster-whisper | Subtitles | `python -m pip install faster-whisper` |
| ffmpeg / ffprobe | Probing, audio mix, frames | https://ffmpeg.org/download.html |
| yt-dlp (optional) | Download video/audio assets | https://github.com/yt-dlp/yt-dlp |
| Node.js 20+ / npm | Remotion rendering | https://nodejs.org/ |
| VoiceStudio (OmniVoice Studio) | Local cloned TTS on `127.0.0.1:3900` | https://github.com/debpalash/VoiceStudio |
| video-talkcraft | Motion-design skill (optional, recommended) | https://github.com/Vincentwei1021/video-talkcraft |
| video-shotcraft | 124 shot cards + demos (optional) | https://github.com/Vincentwei1021/video-shotcraft |
| ComfyUI (optional) | Local AI image / video generation workflows | https://github.com/comfyanonymous/ComfyUI |
| Remotion (npm per project) | Code-driven motion graphics rendering | https://github.com/remotion-dev/remotion |

Full list with detection, auto/manual install commands and agent rules: [docs/TOOLCHAIN.en.md](docs/TOOLCHAIN.en.md).

**Hardware**: GPU with 8GB+ VRAM recommended (12GB+ ideal) for OmniVoice; 16GB+ RAM; 30GB+ free disk (60GB+ recommended).

**Assets**: a 10–30s clean, un-sped-up reference voice clip you are authorized to clone; a BGM track you have rights to use; any images/videos/audio you want to include (optional).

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

# 5. Start a run (any topic)
python sop.py init "Your topic or title" --slug my-topic
#    or use the model-review preset:
#    python sop.py intel → python sop.py new <index> → python sop.py benchmark <run> → python sop.py brief <run>

# 6. Write state/runs/<run>/script.txt, show it to the user, then:
python sop.py approve <run> s1 --note "user approved script"

# 7. Gather assets (screenshots / sop.py fetch <run> <url> / uploads to assets/inbox/), then:
python sop.py assets <run>
python sop.py approve <run> a1 --note "user approved assets"

# 8. Voice + subtitles, then D1/D2/D3 gates:
python sop.py voice <run>
python sop.py lensflow <run>
#    ... D2 first-shot preview & approval → render → D3 BGM → sop.py montage <run> → sop.py deliver <run>
```

`sop.py setup` asks for:

1. **Python** (the interpreter with `faster-whisper`)
2. **ffmpeg** executable
3. **Reference audio** (10–30s clean voice)
4. **yt-dlp** executable (optional, for downloading assets)
5. **video-talkcraft** skill directory (optional)

Non-interactive example:

```powershell
python sop.py setup --python <PYTHON_EXE> --ffmpeg <FFMPEG_EXE> --ref <REF_AUDIO> `
  --yt-dlp <YTDLP_EXE> --talkcraft-skill <TALK_CRAFT_DIR>
```

Configuration is saved to `config.json`, which is **gitignored**. Keep your personal paths, reference audio and BGM out of Git.

---

## Commands

| Command | What it does |
|---|---|
| `sop.py setup` | Interactive path configuration with download hints |
| `sop.py doctor` | Checks Python, ffmpeg, faster-whisper, yt-dlp, Node.js, VoiceStudio, reference audio, TTS, skill |
| `sop.py init "<topic>"` | Creates a generic run for any content (no benchmark needed) |
| `sop.py intel` | Model-review preset: lists ≤10 new-model candidates (AIHOT + HuggingFace) |
| `sop.py new <index>` | Model-review preset: creates a run from a candidate |
| `sop.py radar [keyword]` | Searches the free-model-radar catalog |
| `sop.py benchmark <run>` | Model-review preset: fetches real benchmark data + raw evidence |
| `sop.py brief <run>` | Model-review preset: compact data summary for script writing |
| `sop.py assets <run>` | Scans `assets/` and writes `assets.json` manifest |
| `sop.py fetch <run> <url>` | Downloads video/audio with yt-dlp into `assets/downloads/` |
| `sop.py voice <run>` | Cloned TTS + faster-whisper subtitles (requires S1) |
| `sop.py lensflow <run>` | D1 footage candidates (auto-skips without a footage library) |
| `sop.py approve <run> s1\|a1\|d1\|d2\|d3` | Records human approval (S1/A1 need `--note`; D2 needs `--preview`) |
| `sop.py bgm <run> <path>` | Imports the user-confirmed BGM |
| `sop.py done <run> d2 --file <mp4>` | Registers the rendered full video |
| `sop.py montage <run>` | ffmpeg sidechain BGM mix + `timeline.otio` |
| `sop.py deliver <run>` | Packages `delivery/<run>/` with manifest |
| `sop.py status [run]` | Shows gates, artifacts, next step |

---

## Human gates (enforced in code)

| Gate | Rule |
|---|---|
| **S1** Script | `script.txt` must be approved by the user (`--note`); editing the script afterwards makes `voice` fail until re-approved |
| **A1** Assets | `sop.py assets` manifest must be approved by the user (`--note`); changing assets resets A1 to pending; code-only videos confirm an empty manifest |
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
- `assets.json`, `script_review.json`, `asset_review.json`, `assets/` (with `sources.json`)
- `trigger.json`, `first_shot.json`, `selected_shots.json`, `bgm.mp3`
- `benchmark.json` + `evidence/` (model-review preset only)
- `manifest.json` — file list with sizes

---

## Documentation

- [Full toolchain & open-source stack](docs/TOOLCHAIN.en.md) — every tool, download URL, `doctor` detection, auto/manual install commands, agent rules for missing tools
- [Agent Guide (English)](docs/AGENT_GUIDE.en.md) — complete workflow, setup, TTS pitfalls, gates, troubleshooting, checklist
- [Agent Guide (简体中文)](docs/AGENT_GUIDE.zh-CN.md) — 完整流程、环境、踩坑、门禁、排错
- [Agent skill entry](skills/openvideomaker/SKILL.md)
- [Video tech research](docs/video-tech-research.md) — survey of Remotion/video open-source repos and licenses
- [Visual inspiration cards](docs/visual-recipes.md) — 14 curated motion-graphics ideas from awesome-opus5-5-videos (borrow techniques, not prompts)
- [Remotion component patterns](docs/remotion-patterns.md) — paste-ready faint animated backdrop, ambient layer, chapter rail and presenter PIP
- [Director playbook](docs/director-playbook.md) — retention-first hooks, 3.5–5s beat pacing, type budget, -14 LUFS mastering and QA gate (borrowed from doorlessai/explainer-video, MIT)
- Voiceover post-processing tool — `tools/audio_rework.py`: trim long pauses, speed up, normalize loudness and remap the timeline

---

## Licensing notes

- This repository is released under the [MIT License](LICENSE).
- Remotion has its own license: free for individuals and organizations with ≤3 employees; larger organizations need a Remotion Company License.
- VoiceStudio is AGPL-3.0; video-shotcraft is Apache-2.0; GSAP is free for commercial use but not OSI-licensed. Check each dependency and asset license before commercial use.
- Only clone voices you own or are authorized to use. Verify BGM, fonts, images, and LUT licenses.

---

## Contributing

Issues and pull requests are welcome. Please keep personal paths, API keys, reference audio, and private media out of commits.
