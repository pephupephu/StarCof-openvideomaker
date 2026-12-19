# StarCof OpenVideoMaker · Agent Guide (English)

Version: v1.0 (2026-12-19)
Audience: any coding agent that can read/write files and run commands (OpenCode, Claude Code, Codex, etc.).
Goal: go from "a new model was released" to "an editable ~60s cloned-voice review video package" with reproducible steps, real benchmark data, and **no auto-publishing**.

> `<REPO>` = repository root. Runtime state and artifacts live in `<REPO>/state/`; delivery packages go to `<REPO>/delivery/`.

---

## 0. Pipeline at a glance

```
sop.py setup (choose paths) → doctor → intel → user picks a topic → benchmark (real data)
→ brief → write script → voice (cloned TTS + subtitles) → D1 footage gate
→ D2 first-shot approval → render full video → D3 BGM approval → montage (mix + OTIO) → deliver
```

---

## 1. Repository layout

| Path | Purpose |
|---|---|
| `sop.py` | Orchestrator: setup / doctor / intel / new / radar / benchmark / brief / voice / lensflow / approve / bgm / done / montage / deliver / status |
| `subtitle.py` | faster-whisper SRT generator (called by `sop.py voice`) |
| `selftest.py` | Offline self-test (gates, approval records, packaging, OTIO builder) |
| `tools/tts_voicestudio.py` | Local VoiceStudio REST voice-cloning adapter |
| `config.example.json` | Config template (`sop.py setup` writes `config.json`) |
| `config.json` | Machine-local config (**gitignored, never commit**) |
| `state/runs/<run>/` | Per-run script, voiceover, subtitles, render project, evidence, logs |
| `delivery/<run>/` | Final delivery package |
| `skills/model-review-agent/SKILL.md` | Compact agent entry point |
| `docs/AGENT_GUIDE.zh-CN.md` | Detailed guide (Chinese) |
| `docs/AGENT_GUIDE.en.md` | This guide |
| `docs/video-tech-research.md` | Survey of open-source Remotion/video repos |

---

## 2. What users need besides an agent

### 2.1 Hardware

| Item | Minimum | Recommended |
|---|---|---|
| GPU | 8GB VRAM (OmniVoice inference) | 12GB+ (e.g. RTX 3060 12G) |
| RAM | 16GB | 32GB |
| Disk | 30GB free | 60GB+ (models + node_modules + render cache) |
| CPU | 4 cores | 8+ cores (Remotion rendering is CPU-heavy) |

CPU-only works but TTS and rendering will be much slower.

### 2.2 Software and download links

| Software | Purpose | Download / install |
|---|---|---|
| Windows 10/11 + PowerShell | Current commands target Windows | — |
| Python 3.12 | Run `sop.py`, TTS adapter (stdlib only) | https://www.python.org/downloads/ |
| Python 3.10+ env + faster-whisper | Subtitles | `python -m pip install faster-whisper` (see `requirements.txt`) |
| ffmpeg / ffprobe | Duration probing, audio mixing, frame extraction | https://ffmpeg.org/download.html |
| Node.js 20+ / npm | Remotion project dependencies | https://nodejs.org/ |
| VoiceStudio (OmniVoice Studio) | Local cloned TTS at `http://127.0.0.1:3900` | https://github.com/debpalash/VoiceStudio |
| video-talkcraft | Motion-design skill for the agent (optional, strongly recommended) | https://github.com/Vincentwei1021/video-talkcraft |
| video-shotcraft | 124 shot cards + demo source (optional) | https://github.com/Vincentwei1021/video-shotcraft |
| AI-Montage-Agent | Trailer highlight cutting only (optional, **not for full video**) | https://github.com/zhangzhanglaila/AI-Montage-Agent |

> `sop.py setup` asks for each path. If a path does not exist it says so and prints the download link. Agents can also pass paths directly (see 3.2).

### 2.3 Network & data sources

- HuggingFace access (model / whisper weights); a proxy may be needed in some regions
- AIHOT intel API: `https://aihot.news/api/v1/items` (the script sets a UA)
- free-model-radar benchmark API: `https://fm.ggball.top/api/results` and `/api/trends` (no key)
- VoiceStudio listens on `127.0.0.1:3900` by default; if it needs a proxy, set `HTTP_PROXY`/`HTTPS_PROXY` for the VoiceStudio process and `NO_PROXY=127.0.0.1,localhost,::1`

### 2.4 Assets & licensing

- **Reference audio**: 10–30s, clean, un-sped-up single speaker (required for voice cloning); only use your own or authorized voice
- **BGM**: your own track or a royalty-free library (Pixabay / Kenney); verify commercial terms
- **Optional assets**: anime/character images, screenshots, SFX; code-only motion graphics also work
- **Fonts**: commercially licensed CJK/Latin fonts
- **Open-source licenses**: Remotion (free for individuals / orgs ≤3 employees, larger orgs need a Company License), GSAP (free for commercial use but not OSI), video-shotcraft (Apache-2.0), etc. See section 13

### 2.5 Human decisions (the agent must not replace these)

- Topic: pick a model from the candidate list
- D1 footage: select shots (when a footage library exists)
- D2 first shot: review preview and say "approved / change X"
- D3 BGM: provide a track or confirm no BGM
- Final review: whether the video is deliverable

---

## 3. Install & configure

### 3.1 Clone

```powershell
git clone https://github.com/pephupephu/StarCof-openvideomaker.git
cd StarCof-openvideomaker
```

### 3.2 Setup wizard (recommended)

```powershell
python sop.py setup
```

It asks for (press Enter to accept defaults):

1. **Python** (the interpreter with faster-whisper) → missing: https://www.python.org/downloads/
2. **ffmpeg executable** → missing: https://ffmpeg.org/download.html
3. **Reference audio** (10–30s clean voice) → missing: record or prepare a wav/mp3
4. **video-talkcraft skill directory** (optional) → missing: https://github.com/Vincentwei1021/video-talkcraft

If a path is missing, the wizard prints the download link and lets you re-enter or confirm anyway.

Non-interactive:

```powershell
python sop.py setup --python <PYTHON_EXE> --ffmpeg <FFMPEG_EXE> --ref <REF_AUDIO> `
  --talkcraft-skill <TALK_CRAFT_DIR>
```

This writes `config.json` (`python`, `ffmpeg`, `voice_ref_wav`, `tts_cmd`, `talkcraft_skill`, ...). **Never commit `config.json`.**

### 3.3 Subtitle dependency

```powershell
<python> -m pip install -r requirements.txt
```

### 3.4 Start VoiceStudio

Install and start the local backend following https://github.com/debpalash/VoiceStudio, then verify:

```powershell
Invoke-WebRequest http://127.0.0.1:3900/health
```

- First use downloads ~3.1GB OmniVoice weights; synthesis returns 503 until loading finishes
- The model unloads when idle and reloads on the next synthesis (about 1 minute)
- If a proxy is required, set `HTTP_PROXY` / `HTTPS_PROXY` for the VoiceStudio process plus `NO_PROXY=127.0.0.1,localhost,::1`; use your own proxy address

### 3.5 Health check

```powershell
python sop.py doctor
```

Everything should be OK. Key checks: `python`, `ffmpeg`, `faster-whisper`, `Node.js`, `VoiceStudio backend`, `voice_ref_wav`, `tts_cmd`, `video-talkcraft` (optional), `footage_root` (INFO: D1 auto-skips if unset).

---

## 4. Intel & topic selection

```powershell
python sop.py intel
```

Prints ≤10 candidates (AIHOT news + new HuggingFace models). Show them to the user as-is and let them choose.

```powershell
python sop.py new <index>
```

Creates `state/runs/<run>/trigger.json` (model name, source, publish time, source URL, likes/downloads).

**Rule**: do not expand summaries; do not pick a topic for the user.

---

## 5. Real benchmark (no fabrication)

```powershell
python sop.py benchmark <run>
# if the name does not match:
python sop.py radar <keyword>
python sop.py benchmark <run> --match <substring>
python sop.py brief <run>
```

- Source: `https://fm.ggball.top/api/results` and `/api/trends` (no key)
- If nothing matches, stop with an error. **Never invent numbers.**
- `benchmark.json` stores raw evidence under `evidence/`
- `brief` prints a compact ≤8-line summary for script writing

---

## 6. Script

The agent writes `state/runs/<run>/script.txt`:

- 40–80s of Chinese (about 180–320 characters); write numbers as Chinese words
- Use only real data from `brief`: success rate, sample count, ttft, tok/s, latency, update time
- State clearly: which model, where it came from, how it performed, conclusion
- Do not invent features, parameters, or rankings

---

## 7. Cloned voice + subtitles

```powershell
python sop.py voice <run>
```

Steps:

1. `tools/tts_voicestudio.py` creates/reuses a clone profile from the reference audio and calls `/v1/audio/speech` to produce `voiceover.wav`
2. `subtitle.py` runs faster-whisper to produce `subtitles.srt`

### Reference audio & pacing (pitfalls)

- VoiceStudio rejects reference audio >20s with `clone_ref_too_long`; the adapter automatically trims the first 9s
- If the reference audio was sped up, the clone will sound too fast. **Slow down the reference audio** instead of passing a TTS `speed` flag:
  ```powershell
  ffmpeg -y -i ref.mp3 -filter:a "atempo=0.68" -ac 1 -ar 24000 ref-slow.wav
  ```
  Typical values: 0.62–0.70. Point `voice_ref_wav` in `config.json` to the result (or rerun `sop.py setup`)
- If the voice is too dark, brighten it without changing duration:
  ```powershell
  ffmpeg -y -i voiceover.wav -filter:a "asetrate=24000*1.06,aresample=24000,atempo=1/1.06,equalizer=f=180:t=q:w=0.8:g=-1.5,treble=g=2.5:f=3000" -ac 1 -ar 24000 out.wav
  ```
- The adapter's `--speed` flag (0.25–4.0, >1 faster) is only a fallback when the reference audio cannot be replaced

### Subtitle correction

faster-whisper misrecognizes model names and acronyms. Correct the text against `script.txt` while keeping the SRT timings; split long cues proportionally. Aim for 1–2 lines per cue, ≤18 CJK characters per line.

---

## 8. D1 footage gate

```powershell
python sop.py lensflow <run>
```

- No footage library (`footage_root` unset): auto-skips and writes `selected_shots.json`
- With a footage library: configure `footage_root`, `lensflow_cmd` (placeholders `{root}` `{script}` `{workdir}` `{out}`), etc. Show candidates to the user, then:
  ```powershell
  python sop.py approve <run> d1 --select 1,2
  ```

---

## 9. D2 first shot → full video

### 9.1 Build the first-shot preview

Hand off to a render subagent; read both skills:

- `video-talkcraft` `SKILL.md` (path shown by `sop.py doctor`)
- `video-shotcraft` `SKILL.md` (https://github.com/Vincentwei1021/video-shotcraft , 124 shot cards + demos)

Project lives in `state/runs/<run>/talkcraft/remotion/`; inputs: `voiceover.wav`, `script.txt`, corrected `subtitles.srt`.

First-shot suggestions:

- `spotlight-hero-card` / `product-card-progressive-assemble` for the model repo card (model name, ♥0, ⬇0, file list)
- `outline-word-fill` / SVG code illustration for technical explanation
- `circle-match-iris` / light-leak transitions
- Deep indigo background + teal/violet/magenta/champagne-gold/coral washes, near-white text, bloom lift
- Optional character images via an `AnimeCutIn` component: rounded glass card + Ken Burns + per-act tint, avoid subtitles, 3–5s each

Output `talkcraft/first_shot_preview.mp4`, 1920×1080@30, H.264+AAC.

### 9.2 User approval (mandatory)

After the user explicitly approves:

```powershell
python sop.py approve <run> d2 --preview <absolute preview path> --note "user approved"
```

### 9.3 Render the full video

Complete the remaining scenes (data visualization, conclusion, transitions, character cut-ins), then:

```powershell
python sop.py done <run> d2 --file <talkcraft_output.mp4>
```

Produces `state/runs/<run>/talkcraft_output.mp4`, matching the voiceover length (~60s), no BGM.

---

## 10. D3 BGM → mix → deliver

### 10.1 Import BGM and approve

```powershell
python sop.py bgm <run> <bgm-path>
# after user approval:
python sop.py approve <run> d3 --note "user-selected BGM"
```

### 10.2 Mix + OTIO

```powershell
python sop.py montage <run>
```

`sop.py montage` mixes BGM into the full video with ffmpeg (sidechain compression: BGM ducks under voice, fade-in at start / fade-out at end) and writes `timeline.otio` (video track + BGM track). Equivalent filter graph:

```text
[0:a]asplit=2[v][sc];
[1:a]volume=0.18,afade=t=in:st=0:d=1.5,afade=t=out:st=<duration-1.8>:d=1.8[bg];
[bg][sc]sidechaincompress=threshold=0.06:ratio=8:attack=15:release=350[duck];
[v][duck]amix=inputs=2:duration=first:dropout_transition=0:normalize=0[a]
```

Outputs `final_montage.mp4` and `timeline.otio`.

> Note: `AI-Montage-Agent` is a **trailer highlight** tool; on a 60s video it only produces a 2–3s highlight and is not suitable for full-length mixing. `sop.py montage` now mixes directly with ffmpeg and no longer depends on it.

### 10.3 Deliver

```powershell
python sop.py deliver <run>
```

Creates `delivery/<run>/` with `final_montage.mp4`, `talkcraft_output.mp4`, `timeline.otio`, voiceover, subtitles, script, benchmark, trigger, first_shot, and `manifest.json`.

`deliver` excludes `node_modules`/`.git`/`.venv`/`out`/`dist`/`logs`; if the package is still huge, check for other build artifacts.

**Never call any publish/submit API.**

---

## 11. Gates and hard rules

| Gate | Rule |
|---|---|
| D1 footage | User must pick when candidates exist; auto-skip is allowed with no footage library |
| D2 first shot | Requires a user-approved preview file; otherwise `approve d2` refuses |
| D3 BGM | Requires a user-confirmed `bgm.mp3`; otherwise `approve d3` refuses |
| Benchmark | Only real free-model-radar data; stop if missing; never fabricate |
| Voice | Must clone from the user's reference audio; default voices are forbidden |
| Publishing | Never call any publish/submit API |
| Delivery | `deliver` errors out unless all three gates passed |

---

## 12. Token discipline

1. Redirect long command output to logs: `command *> .logs\xxx.log`; only read the last 10 lines or the first `ERR` line.
2. Never `read` generated `.mp4/.png`; use `ffprobe` for duration/resolution and `Get-Item` for size.
3. Offload rendering, batch generation, and full re-renders to a render subagent; take ≤3 lines back.
4. Never dump JSON/candidate lists in full; `sop.py` already caps output at ≤24 lines.
5. Run one render/generation step at a time.

---

## 13. Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `ERR VS_OFFLINE` | VoiceStudio backend not running | Start VoiceStudio; check `http://127.0.0.1:3900/health` |
| `503 ... did not finish loading` | Model still downloading/loading | Wait and retry; check backend logs |
| `clone_ref_too_long` | Reference audio >20s | Adapter trims to 9s; trim manually if it persists |
| `REF_TOO_SHORT` | Reference audio <1KB | Use a 10–30s clean voice clip |
| Wrong TTS pacing | Reference audio sped up/slowed | Fix with `atempo` on the reference, not `speed` |
| Wrong English/model names in subtitles | whisper errors | Correct text against `script.txt`, keep timings |
| `BENCHMARK_NOT_FOUND` | Model not in radar | `radar <keyword>`, retry `--match`; stop if still missing |
| `GATE_LOCKED` | Gate not approved | Complete D1/D2/D3 approval flow |
| `FFMPEG_MISSING` | ffmpeg not configured | Run `sop.py setup` and choose ffmpeg |
| `SETUP_PATH` | Path passed to setup does not exist | Rerun `sop.py setup` with valid paths |
| Delivery package too large | node_modules included | `deliver` excludes it; check for new artifact dirs |
| Garbled CJK paths in config | config.json written as GBK | Rewrite `config.json` as UTF-8 |

---

## 14. Open-source repos & licenses

| Repo | Purpose | License |
|---|---|---|
| `Vincentwei1021/video-shotcraft` | 124 shot cards + demos | Apache-2.0 |
| `Vincentwei1021/video-talkcraft` | Talking-head video skill | See repo LICENSE |
| `debpalash/VoiceStudio` | Local cloned TTS | AGPL-3.0 |
| `Remocn/remocn` | 935 Remotion components/transitions | MIT |
| `@remotion/effects` + `@remotion/luts` | LUT/color/light leaks | Remotion License (needs ≥4.0.526) |
| GSAP SplitText | Per-character titles/captions | GSAP Standard License (free commercial, non-OSI) |
| anime.js / Motion | MIT alternatives to GSAP | MIT |
| Kenney / Pixabay | Royalty-free SFX/BGM | CC0 / Pixabay License |
| `zhangzhanglaila/AI-Montage-Agent` | Trailer highlight cutting (optional) | See repo LICENSE |

Commercial notes: Remotion itself uses the Remotion License (orgs with >3 employees need a Company License); Freesound API is free for non-commercial use only; check LUT/font/asset licenses individually.

---

## 15. Copy-paste starter prompt for any agent

```text
You are working in the StarCof-openvideomaker repository, running "Model Review Fast-Response v2.1".
Read docs/AGENT_GUIDE.en.md first and follow its workflow and gates strictly.

Hard rules:
- Use only sop.py for operations; redirect long command output to logs and read only the last 10 lines or the first ERR line.
- If not configured yet, run sop.py setup so the user can choose paths; when a dependency is missing, print the hint and download URL.
- Benchmark only with real free-model-radar data; stop if missing; never fabricate.
- D1/D2/D3 require user confirmation and must not be skipped; never call publish/submit APIs.
- Voice must be cloned from config.json's voice_ref_wav; default voices are forbidden.
- Offload rendering/full re-renders to a render subagent and take ≤3 lines back.

Task for this run: <fill in: intel & topic / continue a run / voice only / deliver only ...>
```

---

## 16. Pre-delivery checklist

- [ ] `trigger.json` has model source, publish time, URL
- [ ] `benchmark.json` has real data + evidence, no fabrication
- [ ] `script.txt` numbers match benchmark
- [ ] `voiceover.wav` uses the user's reference audio, 40–80s
- [ ] `subtitles.srt` text corrected, timings aligned
- [ ] D1 approved or legitimately skipped
- [ ] D2 first shot has a user approval record (`first_shot.json`)
- [ ] `talkcraft_output.mp4` matches voiceover length, no placeholder shots
- [ ] D3 BGM approved (`bgm.mp3`)
- [ ] `final_montage.mp4` has BGM, clear voice, no clipping
- [ ] `timeline.otio` opens with correct tracks
- [ ] `delivery/<run>/` complete and reasonably sized
- [ ] No publish/submit API was called
