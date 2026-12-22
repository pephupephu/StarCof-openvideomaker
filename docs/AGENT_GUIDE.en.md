# StarCof OpenVideoMaker · Agent Guide (English)

Version: v2.5 (2026-12-22)
Audience: any coding agent that can read/write files and run commands (OpenCode, Claude Code, Codex, etc.).
Goal: turn **any topic** (explainers, product intros, news breakdowns, tutorials, model reviews, ...) into an editable ~60s cloned-voice video package — reproducible, no auto-publishing.

> `<REPO>` = repository root. Runtime state and artifacts live in `<REPO>/state/`; delivery packages go to `<REPO>/delivery/`.

---

## 0. Pipeline at a glance

**Generic (any topic)**
```
sop.py setup (choose paths) → doctor → sop.py init "<topic>"
→ (1) think deeply + write script → user approves script (S1)
→ (2) gather assets (screenshots / yt-dlp / user uploads) → sop.py assets → user approves assets (A1)
→ (3) design + cloned voice & subtitles → D1 footage gate → D2 first-shot approval → render full video
→ D3 BGM approval → montage (mix + OTIO) → deliver
```

**Model-review preset (optional, real benchmark data)**
```
intel → user picks a model → new → benchmark (real data) → brief → script + S1 → assets + A1 → same as above
```

---

## 1. Repository layout

| Path | Purpose |
|---|---|
| `sop.py` | Orchestrator: setup / doctor / init / intel / new / radar / benchmark / brief / assets / fetch / voice / lensflow / approve / bgm / done / montage / deliver / status |
| `subtitle.py` | faster-whisper SRT generator (called by `sop.py voice`) |
| `selftest.py` | Offline self-test (S1/A1/D1/D2/D3 gates, approval records, packaging, OTIO builder) |
| `tools/tts_voicestudio.py` | Local VoiceStudio REST voice-cloning adapter |
| `tools/audio_rework.py` | Voiceover post-processing: compress long pauses + speed up + loudness normalize, and remap `timing.json` / `cues.json` / `*.srt` (stdlib + ffmpeg) |
| `config.example.json` | Config template (`sop.py setup` writes `config.json`) |
| `config.json` | Machine-local config (**gitignored, never commit**) |
| `state/runs/<run>/` | Per-run script, assets, voiceover, subtitles, render project, evidence, logs |
| `state/runs/<run>/assets/` | Assets: `inbox/` (user uploads), `screenshots/`, `downloads/` (yt-dlp), `sources.json` (source/license/scene) |
| `delivery/<run>/` | Final delivery package |
| `skills/openvideomaker/SKILL.md` | Compact agent entry point |
| `docs/AGENT_GUIDE.zh-CN.md` | Detailed guide (Chinese) |
| `docs/AGENT_GUIDE.en.md` | This guide |
| `docs/video-tech-research.md` | Survey of open-source Remotion/video repos |
| `docs/visual-recipes.md` | 14 visual inspiration cards from viral code animations (borrow techniques, not prompts) |
| `docs/remotion-patterns.md` | Paste-ready Remotion component patterns: faint animated backdrop, ambient layer, top chapter rail, persistent presenter PIP |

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
| yt-dlp (optional) | Download video/audio assets into `assets/downloads/` | https://github.com/yt-dlp/yt-dlp |
| Node.js 20+ / npm | Remotion project dependencies | https://nodejs.org/ |
| VoiceStudio (OmniVoice Studio) | Local cloned TTS at `http://127.0.0.1:3900` | https://github.com/debpalash/VoiceStudio |
| video-talkcraft | Motion-design skill for the agent (optional, strongly recommended) | https://github.com/Vincentwei1021/video-talkcraft |
| video-shotcraft | 124 shot cards + demo source (optional) | https://github.com/Vincentwei1021/video-shotcraft |
| AI-Montage-Agent | Trailer highlight cutting only (optional, **not for full video**) | https://github.com/zhangzhanglaila/AI-Montage-Agent |

> `sop.py setup` asks for each path. If a path does not exist it says so and prints the download link. Agents can also pass paths directly (see 3.2).

### 2.3 Network & data sources

- HuggingFace access (model / whisper weights); a proxy may be needed in some regions
- VoiceStudio listens on `127.0.0.1:3900` by default; if it needs a proxy, set `HTTP_PROXY`/`HTTPS_PROXY` for the VoiceStudio process and `NO_PROXY=127.0.0.1,localhost,::1`
- yt-dlp also respects `HTTP_PROXY`/`HTTPS_PROXY`
- Model-review preset additionally uses: AIHOT intel API `https://aihot.news/api/v1/items` and free-model-radar `https://fm.ggball.top/api/results` + `/api/trends` (no key)

### 2.4 Assets & licensing

- **Reference audio**: 10–30s, clean, un-sped-up single speaker (required for voice cloning); only use your own or authorized voice
- **BGM**: your own track or a royalty-free library (Pixabay / Kenney); verify commercial terms
- **Visual assets**: web screenshots, public video clips (yt-dlp), user-uploaded images/videos/audio; **record source URL and license**; only use assets you may quote or are authorized to use
- **Optional assets**: character images, presenter PIP video, screenshots, SFX; code-only motion graphics also work
- **Fonts**: commercially licensed CJK/Latin fonts
- **Open-source licenses**: Remotion (free for individuals / orgs ≤3 employees, larger orgs need a Company License), GSAP (free for commercial use but not OSI), video-shotcraft (Apache-2.0), etc. See section 15

### 2.5 Human decisions (the agent must not replace these)

- Topic: what the video is about (or which model in the review preset)
- **S1 script**: the full script must be approved by the user before voice synthesis
- **A1 assets**: the asset manifest must be approved by the user before design/rendering; the user may add uploads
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
4. **yt-dlp executable** (optional) → missing: https://github.com/yt-dlp/yt-dlp
5. **video-talkcraft skill directory** (optional) → missing: https://github.com/Vincentwei1021/video-talkcraft

If a path is missing, the wizard prints the download link and lets you re-enter or confirm anyway.

Non-interactive:

```powershell
python sop.py setup --python <PYTHON_EXE> --ffmpeg <FFMPEG_EXE> --ref <REF_AUDIO> `
  --yt-dlp <YTDLP_EXE> --talkcraft-skill <TALK_CRAFT_DIR>
```

This writes `config.json` (`python`, `ffmpeg`, `yt_dlp`, `voice_ref_wav`, `tts_cmd`, `talkcraft_skill`, ...). **Never commit `config.json`.**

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

Everything should be OK. Key checks: `python`, `ffmpeg`, `faster-whisper`, `yt-dlp` (optional), `Node.js`, `VoiceStudio backend`, `voice_ref_wav`, `tts_cmd`, `video-talkcraft` (optional), `footage_root` (INFO: D1 auto-skips if unset).

---

## 4. Generic topics (any content)

```powershell
python sop.py init "<topic or title>" --slug <short-slug> [--source <reference-url>]
```

Creates a run (`trigger.json` + `state.json`, `kind=generic`, gates `s1/a1/d1/d2/d3` all pending). **No benchmark required.**

Examples:

```powershell
python sop.py init "Why the sky is blue" --slug sky-blue
python sop.py init "Product unboxing intro" --slug product-intro
```

Then follow: script → S1 → assets/A1 → voice → D1 → D2 → full video → D3 → montage → deliver.

---

## 5. Model-review preset (optional)

Use only when reviewing an AI model. Data source: free-model-radar (no key).

```powershell
python sop.py intel
```

Prints ≤10 candidates (AIHOT news + new HuggingFace models). Show them to the user as-is and let them choose.

```powershell
python sop.py new <index>
python sop.py benchmark <run>
# if the name does not match:
python sop.py radar <keyword>
python sop.py benchmark <run> --match <substring>
python sop.py brief <run>
```

- If nothing matches, stop with an error. **Never invent numbers.**
- `benchmark.json` stores raw evidence under `evidence/`
- `brief` prints a compact ≤8-line summary for script writing

**Rule**: do not expand summaries; do not pick a topic for the user. After `benchmark`, the run still goes through S1 script approval and A1 asset approval.

---

## 6. Script (think first, then sound human)

### 6.1 Think before writing

1. **What does the user actually want**: who watches, what one sentence should they remember, what feeling (curiosity, surprise, humor, resonance)?
2. **Structure**: a 3-second hook → 3–5 sections with ups and downs → one repeatable conclusion.
3. **How visuals will support it**: which lines need a chart/card/animation and which need external assets — plan this while writing so asset gathering has a brief.

You may write `state/runs/<run>/outline.md` (title, audience, key message, sections, planned visuals/assets) before `script.txt`.

### 6.2 How to avoid "machine reading"

- **Write for the mouth, not a paper**: short sentences, spoken transitions, easy to read aloud; read it back and fix anything awkward.
- **Hook in the first 3 seconds**: a concrete scene, a counter-intuitive question, or a number — not "Hello everyone, today let's talk about...".
- **Specific beats vague**: avoid buzzwords ("empower", "leverage", "deeply integrate", "in summary"); use concrete people, events, dates, numbers, comparisons.
- **Rhythm**: follow a long sentence with a short one; a new point or turn every 10–15 seconds; use "but here's the thing", "so what happened", "in other words".
- **Readable numbers**: write numbers the way a person says them; avoid details you cannot verify.
- **End with a hook**: an opinion, a question, or a look ahead — not "that's all, thanks for watching".
- Default 40–80s of Chinese (about 180–320 characters); adjust length/language to the user's request.
- **Model-review preset**: use only real data from `brief` (success rate, sample count, ttft, tok/s, latency, update time); never invent features or rankings.
- **Generic topics**: do not invent facts/data; cite sources.

### 6.3 S1 script approval (enforced in code)

1. Paste the complete script to the user (not a summary) and ask them to confirm content and wording.
2. After explicit approval:
   ```powershell
   python sop.py approve <run> s1 --note "user approved script"
   ```
3. This writes `script_review.json` (with the script SHA-256). **If `script.txt` is edited after approval**, `sop.py voice` fails with `SCRIPT_CHANGED`; ask the user again and re-run `approve s1`.

---

## 7. Asset gathering & A1 approval (enforced in code)

Only start gathering assets after the script is approved, so you download what the script actually needs.

### 7.1 Three sources

| Source | Where | How |
|---|---|---|
| Web screenshots / diagrams | `state/runs/<run>/assets/screenshots/` | Agent uses browser/screenshot tools or code; use semantic filenames (e.g. `2023-chatgpt-launch.png`) |
| Online video/audio (yt-dlp) | `state/runs/<run>/assets/downloads/` | `python sop.py fetch <run> <url> [--audio-only] [--max-height 1080] [--name <template>]`; or run `yt-dlp` manually |
| User-uploaded images/videos/audio | `state/runs/<run>/assets/inbox/` | Tell the user to drop files into this folder (or send paths and the agent copies them) |

### 7.2 Record sources and scene mapping

Register in `state/runs/<run>/assets/sources.json` (keys are paths relative to the run dir or filenames):

```json
{
  "assets/inbox/avatar-loop.mp4": {"source": "user-provided", "license": "owner-authorized", "scene": "bottom-right PIP presenter loop"},
  "assets/screenshots/2023-chatgpt.png": {"source": "OpenAI website screenshot", "url": "https://openai.com/...", "license": "quotation/commentary", "scene": "opening"}
}
```

### 7.3 Build the manifest and get user approval

```powershell
python sop.py assets <run>
```

Scans images/videos/audio under `assets/`, writes `assets.json` (path, kind, bytes, duration, source) and prints ≤12 lines. Show the list (which assets, which scene) to the user for confirmation; the user may add or replace assets.

After the user confirms:

```powershell
python sop.py approve <run> a1 --note "user approved assets"
```

- Writes `asset_review.json` (with the `assets.json` SHA-256)
- If assets change and `sop.py assets` is rerun, A1 resets to `pending` and must be re-approved
- Code-only motion graphics with no external assets: still run `sop.py assets <run>` (empty manifest) and confirm `approve a1 --note "code-only motion graphics, no external assets"`

**Licensing red line**: only use authorized, quotable, or user-provided assets; record sources in `sources.json`; never cut copyright-unknown videos/music into the final video.

---

## 8. Cloned voice + subtitles

```powershell
python sop.py voice <run>
```

Steps:

1. Verifies S1 is approved and `script.txt` has not changed
2. `tools/tts_voicestudio.py` creates/reuses a clone profile from the reference audio and calls `/v1/audio/speech` to produce `voiceover.wav`
3. `subtitle.py` runs faster-whisper to produce `subtitles.srt`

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

### Voiceover post-processing: trim pauses + speed up + normalize loudness (no re-TTS)

If the user says the pacing is slow, pauses are too long, or the voice is too quiet after D2 approval, post-process the existing wav and remap the timeline instead of regenerating TTS:

```powershell
# dry-run first to see how many seconds would be cut
python tools/audio_rework.py --wav state/runs/<run>/voiceover.wav --src state/runs/<run>/talkcraft/remotion/src --dry-run
# apply (--out may equal --wav; originals are backed up as .bak)
python tools/audio_rework.py --wav state/runs/<run>/voiceover.wav --src state/runs/<run>/talkcraft/remotion/src --out state/runs/<run>/voiceover.wav
```

- Defaults: silence threshold `-38 dBFS`, only silences `≥0.40s`, keep `0.45s` for normal pauses / `0.60s` at paragraph boundaries, `atempo=1.10`, `loudnorm=I=-15:TP=-1.5:LRA=11` (override with `--speed/--pause/--para-pause/--silence-db/--min-silence/--lufs`)
- Time map `newT = warp(t) / speed`: rewrites `timing.json` (`totalSec/paragraphs/cues/chars/asrSegments`), `cues.json`, `src/*.srt`; `--selftest` runs a pure-logic check
- **Not automatic**: hard-coded scene anchors. Sync `SHOTS`, `Root.tsx` duration and `at(...)` literals with the new `timing.json`, run `npx tsc --noEmit`, then re-render
- Loudness check (`voiceover.wav` should be about mean −16 dB / max −1.5 dB):
  ```powershell
  ffmpeg -hide_banner -i state/runs/<run>/voiceover.wav -af volumedetect -f null -
  ```

### Subtitle correction

faster-whisper misrecognizes model names, acronyms, and proper nouns. Correct the text against `script.txt` while keeping the SRT timings; split long cues proportionally. Aim for 1–2 lines per cue, ≤18 CJK characters per line.

---

## 9. D1 footage gate

```powershell
python sop.py lensflow <run>
```

- No footage library (`footage_root` unset): auto-skips and writes `selected_shots.json`
- With a footage library: configure `footage_root`, `lensflow_cmd` (placeholders `{root}` `{script}` `{workdir}` `{out}`), etc. Show candidates to the user, then:
  ```powershell
  python sop.py approve <run> d1 --select 1,2
  ```

---

## 10. D2 first shot → full video

### 10.1 Build the first-shot preview

Hand off to a render subagent; read both skills:

- `video-talkcraft` `SKILL.md` (path shown by `sop.py doctor`)
- `video-shotcraft` `SKILL.md` (https://github.com/Vincentwei1021/video-shotcraft , 124 shot cards + demos)

Project lives in `state/runs/<run>/talkcraft/remotion/`; inputs: `voiceover.wav`, `script.txt`, corrected `subtitles.srt`, approved assets in `assets/`.

First-shot suggestions:

- `spotlight-hero-card` / `product-card-progressive-assemble` for the topic card (title, key points, diagram)
- `outline-word-fill` / SVG code illustration for technical explanation
- `circle-match-iris` / light-leak transitions
- Deep indigo background + teal/violet/magenta/champagne-gold/coral washes, near-white text, bloom lift (adapt palette to the topic)
- User-provided images/illustrations via an `AnimeCutIn`-style component: rounded glass card + Ken Burns + per-act tint, avoid subtitles, 3–5s each
- **Picture-in-picture (PIP) presenter**: when the user provides a looping character video, use `@remotion/media` `<Video src={staticFile(...)} loop muted>` (Remotion's built-in `OffthreadVideo` has no `loop` prop and will not loop) at the bottom-right, circular/rounded mask + conic gradient ring + thin stroke, ~300–360px wide at 1080p, clear of subtitles and key data; add a persistent nameplate (live dot + name + 4 animated audio bars) so it feels like a presenter talking. Full component in `docs/remotion-patterns.md` §4
- **Faint animated backdrop / ambient layer / chapter rail** (richer visuals without fighting text; validated on a 252s video):
  - Faint backdrop: downscale illustrations/photos to 960px JPG in `public/painter/`, rotate per shot + slow pan/push-in + 1.8s crossfade, `BASE_OP≈0.46`, `screen` blend + center/bottom scrim
  - Ambient layer: rotating conic beams + 30 deterministic drifting bokeh + one shooting star every 8.5s
  - Top chapter rail: 5px gradient progress + shot ticks + glowing playhead, mounted after `<Transitions />`
  - Code and image-prep command: `docs/remotion-patterns.md` §1–3
- **Inspiration cards**: when a scene or effect stalls, check `docs/visual-recipes.md` (14 curated picks from awesome-opus5-5-videos) — borrow the formal concept, visual rules and rhythm constraints, then rewrite them as Remotion shots; do not copy single-file HTML or prompts directly; watch originals via the linked posts

Output `talkcraft/first_shot_preview.mp4`, 1920×1080@30, H.264+AAC.

### 10.2 User approval (mandatory)

After the user explicitly approves:

```powershell
python sop.py approve <run> d2 --preview <absolute preview path> --note "user approved"
```

### 10.3 Render the full video

Complete the remaining scenes (data visualization, conclusion, transitions, image cut-ins, PIP), then:

```powershell
python sop.py done <run> d2 --file <talkcraft_output.mp4>
```

Produces `state/runs/<run>/talkcraft_output.mp4`, matching the voiceover length, no BGM.

---

## 11. D3 BGM → mix → deliver

### 11.1 Import BGM and approve

```powershell
python sop.py bgm <run> <bgm-path>
# after user approval:
python sop.py approve <run> d3 --note "user-selected BGM"
```

### 11.2 Mix + OTIO

```powershell
python sop.py montage <run>
```

`sop.py montage` mixes BGM into the full video with ffmpeg (sidechain compression: BGM ducks under voice, fade-in at start / fade-out at end, limiter against clipping), runs two-pass `loudnorm` to master the mix at **-14 LUFS** (`I=-14:TP=-1.5:LRA=11`, `linear=true` from the first-pass measurement, then `aresample=48000`; falls back to single-pass if measurement fails), and writes `timeline.otio` (video track + BGM track). Equivalent mix filter graph:

```text
[0:a]asplit=2[v][sc];
[1:a]volume=1.4,afade=t=in:st=0:d=1.5,afade=t=out:st=<duration-1.8>:d=1.8[bg];
[bg][sc]sidechaincompress=threshold=0.22:ratio=3.5:attack=15:release=350[duck];
[v][duck]amix=inputs=2:duration=first:dropout_transition=0:normalize=0,alimiter=limit=0.92:level=false[a]
```

- BGM level uses `volume=1.4` (optionally pre-attenuate the BGM file with `volume=0.72` before `sop.py bgm`; aim for BGM about 6 dB below the voice); `sidechaincompress=threshold=0.22:ratio=3.5` gives gentle ducking (the old `0.06/8` was too aggressive and buried the BGM)
- If the BGM is shorter than the video, `sop.py montage` now loops it (`-stream_loop -1`) to fill the full length (it never truncates the voice); for a seamless seam, pre-extend it with ffmpeg `acrossfade=d=4` to ≥ video length before `sop.py bgm`
- Synced script text: `python tools/timed_script.py <run-dir>` writes `台词同步文本.txt` (paragraph timeline + per-cue subtitle timecodes)
- Always verify with `volumedetect`: clear voice, audible BGM, `max_volume` ≤ −1 dB (no clipping); optionally check for black frames with `blackdetect`
  ```powershell
  ffmpeg -hide_banner -i state/runs/<run>/final_montage.mp4 -af volumedetect -f null -
  ```

Outputs `final_montage.mp4` and `timeline.otio`.

> Note: `AI-Montage-Agent` is a **trailer highlight** tool; on a 60s video it only produces a 2–3s highlight and is not suitable for full-length mixing. `sop.py montage` now mixes directly with ffmpeg and no longer depends on it.

### 11.3 Deliver

```powershell
python sop.py deliver <run>
```

Creates `delivery/<run>/` with `final_montage.mp4`, `talkcraft_output.mp4`, `timeline.otio`, voiceover, subtitles, script, trigger, first_shot, `assets.json`, `script_review.json`, `asset_review.json`, `assets/`, and `manifest.json` (plus `benchmark.json` + `evidence/` for model-review runs).

`deliver` excludes `node_modules`/`.git`/`.venv`/`out`/`dist`/`logs`; if the package is still huge, check for other build artifacts.

**Never call any publish/submit API.**

---

## 12. Gates and hard rules

| Gate | Rule |
|---|---|
| **S1 script** | `script.txt` must be approved by the user; `approve s1 --note` records approval + SHA-256; editing the script makes `voice` fail with `SCRIPT_CHANGED` until re-approved |
| **A1 assets** | Run `sop.py assets` and get user approval (`approve a1 --note`); changing assets resets A1 to pending; code-only videos still confirm an empty manifest |
| D1 footage | User must pick when candidates exist; auto-skip is allowed with no footage library |
| D2 first shot | Requires a user-approved preview file; also requires S1/A1 approved and script/assets unchanged |
| D3 BGM | Requires a user-confirmed `bgm.mp3`; otherwise `approve d3` refuses |
| Benchmark (model-review preset) | Only real free-model-radar data; stop if missing; never fabricate |
| Voice | Must clone from the user's reference audio; default voices are forbidden |
| Asset licensing | Only authorized/quotable/user-provided assets; record sources in `assets/sources.json` |
| Publishing | Never call any publish/submit API |
| Delivery | `deliver` errors out unless all gates passed |

---

## 13. Token discipline

1. Redirect long command output to logs: `command *> .logs\xxx.log`; only read the last 10 lines or the first `ERR` line.
2. Never `read` generated `.mp4/.png`; use `ffprobe` for duration/resolution and `Get-Item` for size.
3. Offload rendering, batch generation, and full re-renders to a render subagent; take ≤3 lines back.
4. Never dump JSON/candidate lists in full; `sop.py` already caps output at ≤24 lines.
5. Run one render/generation step at a time.

---

## 14. Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `ERR VS_OFFLINE` | VoiceStudio backend not running | Start VoiceStudio; check `http://127.0.0.1:3900/health` |
| `503 ... did not finish loading` | Model still downloading/loading | Wait and retry; check backend logs |
| `clone_ref_too_long` | Reference audio >20s | Adapter trims to 9s; trim manually if it persists |
| `REF_TOO_SHORT` | Reference audio <1KB | Use a 10–30s clean voice clip |
| Wrong TTS pacing | Reference audio sped up/slowed | Fix with `atempo` on the reference, not `speed` |
| Pacing slow / pauses too long / voice quiet | Needs post-processing + timeline remap | `tools/audio_rework.py --wav ... --src talkcraft/remotion/src [--dry-run]`, then sync scene anchors |
| Subtitles/scenes misaligned after voice rework | `timing.json` changed but anchors/`SHOTS`/`Root.tsx` not updated | Update `at(...)` literals and durations from the new `timing.json` → `npx tsc --noEmit` → re-render |
| PIP video does not loop / stuck on one frame | Used `OffthreadVideo` (no `loop` prop) | Use `@remotion/media` `<Video loop muted>` |
| Voice in final video ~3 dB lower than `voiceover.wav` | Remotion output encoding/channel difference (measured source −15.9 dB → −18.9 dB in video, no clipping) | Expected; verify with `volumedetect`, do not re-render for it |
| BGM barely audible / voice ducked | Sidechain too aggressive or BGM too quiet | Ensure `sop.py montage` uses `volume=1.4` + `threshold=0.22:ratio=3.5` + `alimiter=limit=0.92:level=false`; keep BGM source ~6 dB under the voice |
| Wrong English/model names in subtitles | whisper errors | Correct text against `script.txt`, keep timings |
| `NO_SCRIPT` | `script.txt` not written yet | Write the full script first |
| `GATE_LOCKED` | S1/A1/D1/D2/D3 not approved | Follow `sop.py status <run>` next steps |
| `NEED_CONFIRMATION` | `approve s1/a1` without `--note` | Add `--note "user approved ..."` |
| `SCRIPT_CHANGED` | Script edited after S1 approval | Re-confirm with user → `sop.py approve <run> s1 --note "..."` |
| `NEED_ASSETS` | Asset manifest not built | Run `sop.py assets <run>` |
| `ASSETS_CHANGED` | Assets changed after A1 approval | Re-run `sop.py assets <run>` → user confirms → `approve a1` |
| `YTDLP_MISSING` | yt-dlp not installed | Install https://github.com/yt-dlp/yt-dlp then `sop.py setup` |
| `YTDLP_FAILED` | Download failed (network/URL/licensing) | Check `runs/<run>/logs/ytdlp.log`; change source or ask user to upload |
| `BENCHMARK_NOT_FOUND` | Model not in radar (model-review preset) | `radar <keyword>`, retry `--match`; stop if still missing |
| `FFMPEG_MISSING` | ffmpeg not configured | Run `sop.py setup` and choose ffmpeg |
| `SETUP_PATH` | Path passed to setup does not exist | Rerun `sop.py setup` with valid paths |
| Delivery package too large | node_modules included | `deliver` excludes it; check for new artifact dirs |
| Garbled CJK paths in config | config.json written as GBK | Rewrite `config.json` as UTF-8 |

---

## 15. Open-source repos & licenses

| Repo | Purpose | License |
|---|---|---|
| `Vincentwei1021/video-shotcraft` | 124 shot cards + demos | Apache-2.0 |
| `Vincentwei1021/video-talkcraft` | Talking-head video skill | See repo LICENSE |
| `yihui-dev/awesome-opus5-5-videos` | 703 code-animation prompts (visual inspiration cards, see docs/visual-recipes.md) | MIT (the list; prompts/videos belong to their creators) |
| `doorlessai/explainer-video` | High-retention explainer skill (3s hook / progressive build / type budget / readcheck / -14 LUFS master; methods only, see docs/director-playbook.md) | MIT |
| `debpalash/VoiceStudio` | Local cloned TTS | AGPL-3.0 |
| `Remocn/remocn` | 935 Remotion components/transitions | MIT |
| `@remotion/effects` + `@remotion/luts` | LUT/color/light leaks | Remotion License (needs ≥4.0.526) |
| GSAP SplitText | Per-character titles/captions | GSAP Standard License (free commercial, non-OSI) |
| anime.js / Motion | MIT alternatives to GSAP | MIT |
| Kenney / Pixabay | Royalty-free SFX/BGM | CC0 / Pixabay License |
| `yt-dlp/yt-dlp` | Download online video/audio assets | Unlicense |
| `zhangzhanglaila/AI-Montage-Agent` | Trailer highlight cutting (optional) | See repo LICENSE |

Commercial notes: Remotion itself uses the Remotion License (orgs with >3 employees need a Company License); Freesound API is free for non-commercial use only; check LUT/font/asset licenses individually.

---

## 16. Copy-paste starter prompt for any agent

```text
You are working in the StarCof-openvideomaker repository, running the StarCof OpenVideoMaker pipeline (v2.3) for any topic.
Read docs/AGENT_GUIDE.en.md first and follow its workflow and gates strictly.

Hard rules:
- Use only sop.py for operations; redirect long command output to logs and read only the last 10 lines or the first ERR line.
- If not configured yet, run sop.py setup so the user can choose paths; when a dependency is missing, print the hint and download URL.
- For a generic topic use sop.py init "<topic>"; only for AI model reviews use the intel/benchmark preset, and benchmark only with real free-model-radar data (stop if missing, never fabricate).
- Think deeply about what the user wants, then write a natural spoken script (not machine-read prose); show the full script to the user, then sop.py approve <run> s1 --note "user approved script".
- Only after script approval gather assets: screenshots / yt-dlp (sop.py fetch) / ask the user to upload to assets/inbox/; run sop.py assets <run> and get user approval → sop.py approve <run> a1 --note "user approved assets".
- D1/D2/D3 require user confirmation and must not be skipped; never call publish/submit APIs.
- Voice must be cloned from config.json's voice_ref_wav; default voices are forbidden.
- Offload rendering/full re-renders to a render subagent and take ≤3 lines back.

Task for this run: <fill in: topic/content / continue a run / voice only / deliver only ...>
```

---

## 17. Pre-delivery checklist

- [ ] `trigger.json` has topic/model source, creation time, URL (if any)
- [ ] Model-review preset: `benchmark.json` has real data + evidence, no fabrication
- [ ] `script.txt` is natural spoken language, matches facts / benchmark numbers, approved by user (`script_review.json`)
- [ ] `assets/` has source records (`sources.json`), manifest approved by user (`asset_review.json`)
- [ ] `voiceover.wav` uses the user's reference audio, length as requested (default 40–80s), `volumedetect` about mean −16 dB / max ≤ −1.5 dB
- [ ] If the voiceover timeline was reworked: `timing.json` / `cues.json` / `*.srt` and scene anchors, `SHOTS`, `Root.tsx` are in sync
- [ ] `subtitles.srt` text corrected, timings aligned
- [ ] D1 approved or legitimately skipped
- [ ] D2 first shot has a user approval record (`first_shot.json`)
- [ ] `talkcraft_output.mp4` matches voiceover length, no placeholder shots
- [ ] D3 BGM approved (`bgm.mp3`)
- [ ] `final_montage.mp4` has BGM, clear voice, no clipping (`volumedetect` max ≤ −1 dB), no black frames
- [ ] `timeline.otio` opens with correct tracks
- [ ] `delivery/<run>/` complete and reasonably sized
- [ ] No publish/submit API was called
