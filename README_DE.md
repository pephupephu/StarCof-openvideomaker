# StarCof OpenVideoMaker

<p align="center">
  <img src="assets/logo.jpg" alt="StarCof OpenVideoMaker" width="200" />
</p>

[English](README.md) | [简体中文](README_CN.md) | [繁體中文](README_TW.md) | [日本語](README_JP.md) | [한국어](README_KO.md) | [Español](README_ES.md) | [Français](README_FR.md) | [Русский](README_RU.md) | [Português](README_PT.md) | Deutsch

**Eine agentengesteuerte, themenunabhängige Videoproduktions-Pipeline: verwandelt jedes Thema oder Skript in ein rund 60-sekündiges Video mit geklonter Stimme, Remotion-Motion-Graphics, Untertiteln, gemischter BGM und einem editierbaren Lieferpaket — mit menschlichen Freigabe-Gates vor Skript, Material und Generierung.**

StarCof OpenVideoMaker ist ein allgemeiner SOP für Coding-Agents (OpenCode, Claude Code, Codex usw.). Der Agent steuert den deterministischen Orchestrator `sop.py`: tiefes Nachdenken über das Thema → Skript → **S1-Skriptfreigabe** → Materialsammlung (Screenshots / yt-dlp / Nutzer-Uploads) → **A1-Materialfreigabe** → Stimmklon (VoiceStudio / OmniVoice) → faster-whisper-Untertitel → menschliche Gates D1/D2/D3 → Remotion-Motion-Graphics → BGM-Mix mit ffmpeg → editierbares Paket.

Funktioniert für **jeden Inhalt**: Erklärvideos, Produktvorstellungen, Nachrichtenanalysen, Tutorials, Erzählungen ... Ein **optionales Modell-Review-Preset** ist enthalten: es holt echte Benchmark-Daten von free-model-radar und bricht ab, statt Zahlen zu erfinden.

**Kein automatisches Veröffentlichen.**

---

## Highlights

- **Jedes Thema, ein SOP** — `sop.py init "<Thema>"` startet einen Run für jeden Inhalt; Skript schreiben und denselben Gates und Render-Weg folgen.
- **Denken → Skript freigeben → Material freigeben → gestalten → generieren** — S1 (Skript) und A1 (Material) sind im Code erzwungen: keine Sprachsynthese, bevor der Nutzer das Skript freigibt, und kein Design/Render, bevor er das Material-Manifest freigibt.
- **Eingebauter Material-Workflow** — Web-Screenshots, Downloads per `sop.py fetch` (yt-dlp) oder Nutzer-Uploads in `assets/inbox/`; `sop.py assets` erstellt ein Manifest mit Quellen und Szenenzuordnung.
- **Optionales Modell-Review-Preset** — `intel → new → benchmark → brief` ergänzt echte Daten von [free-model-radar](https://fm.ggball.top); fehlt ein Modell, bricht die Pipeline ab, statt Zahlen zu erfinden.
- **Stimmklon statt Presets** — nutzt [VoiceStudio / OmniVoice](https://github.com/debpalash/VoiceStudio) lokal mit der Referenzaudio-Datei des Nutzers; ohne sie wird der Lauf verweigert.
- **Editierbares Ergebnis** — Remotion-Quellprojekt, `subtitles.srt`, `voiceover.wav`, `timeline.otio` und `final_montage.mp4` mit gemischter BGM.
- **Fünf menschliche Gates im Code erzwungen** — S1 Skript, A1 Material, D1 Material, D2 erster Shot und D3 BGM.
- **Interaktive Einrichtung** — `sop.py setup` fragt jeden lokalen Pfad ab; fehlt etwas, wird die Download-URL angezeigt.
- **Agent-freundlich** — CLI-Ausgabe ≤24 Zeilen, Logs in Dateien, Token-Spar-Leitfaden.
- **Mehrsprachige Dokumentation** — READMEs in 10 Sprachen sowie ausführliche Agent-Guides auf Chinesisch und Englisch.

---

## Pipeline

```
# Generisch (jedes Thema)
sop.py setup → doctor → sop.py init "<Thema>"
→ tief nachdenken + Skript schreiben → Nutzer gibt Skript frei (S1)
→ Material sammeln (Screenshots / yt-dlp / Nutzer-Uploads) → sop.py assets → Nutzer gibt Material frei (A1)
→ Design + Stimme (Klon und Untertitel) → D1 Material-Gate → D2 Freigabe erster Shot → vollständiges Video rendern
→ D3 BGM-Freigabe → montage (Sidechain-Mix + OTIO) → deliver Lieferung

# Optionales Modell-Review-Preset
intel → Nutzer wählt Modell → new → benchmark (echte Daten) → brief → danach wie oben
```

---

## Voraussetzungen

| Software | Zweck | Download |
|---|---|---|
| Windows 10/11 + PowerShell | Aktuelle Skripte zielen auf Windows | — |
| Python 3.12 | `sop.py` und TTS-Adapter ausführen | https://www.python.org/downloads/ |
| Python 3.10+ + faster-whisper | Untertitel | `python -m pip install faster-whisper` |
| ffmpeg / ffprobe | Dauer, Mischen, Frames | https://ffmpeg.org/download.html |
| yt-dlp (optional) | Video-/Audio-Material herunterladen | https://github.com/yt-dlp/yt-dlp |
| Node.js 20+ / npm | Remotion-Rendering | https://nodejs.org/ |
| VoiceStudio (OmniVoice Studio) | Lokales Stimmklon-TTS auf `127.0.0.1:3900` | https://github.com/debpalash/VoiceStudio |
| video-talkcraft | Motion-Design-Skill (optional, empfohlen) | https://github.com/Vincentwei1021/video-talkcraft |
| video-shotcraft | 124 Shot-Karten + Demos (optional) | https://github.com/Vincentwei1021/video-shotcraft |

**Hardware**: GPU mit 8 GB+ VRAM (12 GB+ empfohlen) für OmniVoice; 16 GB+ RAM; 30 GB+ freier Speicher (60 GB+ empfohlen).

**Material**: sauberes, nicht beschleunigtes Referenzaudio von 10–30 s, das du klonen darfst; BGM mit Nutzungsrechten; Bilder/Videos/Audios, die ins Video sollen (optional).

---

## Schnellstart

```powershell
# 1. Klonen
git clone https://github.com/pephupephu/StarCof-openvideomaker.git
cd StarCof-openvideomaker

# 2. Konfigurieren (interaktiv; fehlende Pfade zeigen Download-Links)
python sop.py setup

# 3. Untertitel-Abhängigkeit mit dem gewählten Python installieren
<python> -m pip install -r requirements.txt

# 4. VoiceStudio starten und prüfen
python sop.py doctor

# 5. Run starten (jedes Thema)
python sop.py init "Dein Thema oder Titel" --slug my-topic
#    oder das Modell-Review-Preset:
#    python sop.py intel → python sop.py new <Nummer> → python sop.py benchmark <run> → python sop.py brief <run>

# 6. state/runs/<run>/script.txt schreiben, dem Nutzer zeigen, dann:
python sop.py approve <run> s1 --note "Nutzer hat das Skript freigegeben"

# 7. Material sammeln (Screenshots / sop.py fetch <run> <url> / Uploads in assets/inbox/), dann:
python sop.py assets <run>
python sop.py approve <run> a1 --note "Nutzer hat das Material freigegeben"

# 8. Stimme + Untertitel, dann D1/D2/D3-Gates:
python sop.py voice <run>
python sop.py lensflow <run>
#    ... D2 Vorschau & Freigabe → vollständiges Video rendern → D3 BGM → sop.py montage <run> → sop.py deliver <run>
```

`sop.py setup` fragt ab:

1. **Python** (der Interpreter mit `faster-whisper`)
2. **ffmpeg**-Executable
3. **Referenzaudio** (10–30 s saubere Stimme)
4. **yt-dlp**-Executable (optional, zum Herunterladen von Material)
5. **video-talkcraft**-Skill-Verzeichnis (optional)

Nicht-interaktives Beispiel:

```powershell
python sop.py setup --python <PYTHON_EXE> --ffmpeg <FFMPEG_EXE> --ref <REF_AUDIO> `
  --yt-dlp <YTDLP_EXE> --talkcraft-skill <TALK_CRAFT_DIR>
```

Die Konfiguration wird in `config.json` gespeichert (**in .gitignore**). Persönliche Pfade, Referenzaudio und BGM nicht in Git committen.

---

## Befehle

| Befehl | Funktion |
|---|---|
| `sop.py setup` | Interaktive Pfadkonfiguration mit Download-Hinweisen |
| `sop.py doctor` | Prüft Python, ffmpeg, faster-whisper, yt-dlp, Node.js, VoiceStudio, Referenzaudio, TTS, Skill |
| `sop.py init "<Thema>"` | Erstellt einen generischen Run für jeden Inhalt (ohne Benchmark) |
| `sop.py intel` / `new` / `benchmark` / `brief` | Modell-Review-Preset: Kandidaten, Run, echte Daten, Zusammenfassung |
| `sop.py assets <run>` | Scannt `assets/` und schreibt das Manifest `assets.json` |
| `sop.py fetch <run> <url>` | Lädt Video/Audio mit yt-dlp nach `assets/downloads/` |
| `sop.py voice <run>` | Geklontes TTS + faster-whisper-Untertitel (erfordert S1) |
| `sop.py lensflow <run>` | D1-Materialkandidaten (Auto-Skip ohne Materialbibliothek) |
| `sop.py approve <run> s1\|a1\|d1\|d2\|d3` | Menschliche Freigabe speichern (S1/A1 brauchen `--note`; D2 braucht `--preview`) |
| `sop.py bgm <run> <Pfad>` | Vom Nutzer bestätigte BGM importieren |
| `sop.py done <run> d2 --file <mp4>` | Gerendertes Gesamtvideo registrieren |
| `sop.py montage <run>` | ffmpeg-Sidechain-BGM-Mix + `timeline.otio` |
| `sop.py deliver <run>` | Packt `delivery/<run>/` mit Manifest |
| `sop.py status [run]` | Gates, Artefakte, nächster Schritt |

---

## Fünf menschliche Gates (im Code erzwungen)

| Gate | Regel |
|---|---|
| **S1** Skript | `script.txt` muss vom Nutzer freigegeben sein (`--note`); eine spätere Skriptänderung lässt `voice` bis zur erneuten Freigabe fehlschlagen |
| **A1** Material | Das Manifest von `sop.py assets` muss vom Nutzer freigegeben sein (`--note`); Änderungen am Material setzen A1 auf pending zurück; reine Code-Videos bestätigen ein leeres Manifest |
| **D1** Material | Nutzer wählt bei Kandidaten; Auto-Skip ohne Bibliothek erlaubt |
| **D2** Erster Shot | Braucht eine vom Nutzer freigegebene Vorschau-Datei vor dem Vollrender |
| **D3** BGM | Braucht eine bestätigte `bgm.mp3` vor dem Mischen |

---

## Lieferpaket

`delivery/<run>/` enthält:

- `final_montage.mp4` — Gesamtvideo mit gemischter BGM (automatisch unter der Stimme abgesenkt)
- `talkcraft_output.mp4` — Gesamtvideo ohne BGM
- `timeline.otio` — editierbare Timeline (Video- + Audiospur)
- `talkcraft/` — Remotion-Quellprojekt (ohne `node_modules`)
- `voiceover.wav`, `subtitles.srt`, `script.txt`
- `assets.json`, `script_review.json`, `asset_review.json`, `assets/` (mit `sources.json`)
- `trigger.json`, `first_shot.json`, `selected_shots.json`, `bgm.mp3`
- `benchmark.json` + `evidence/` (nur beim Modell-Review-Preset)
- `manifest.json` — Dateiliste mit Größen

---

## Dokumentation

- [Agent Guide (English)](docs/AGENT_GUIDE.en.md) — kompletter Workflow, Setup, TTS-Stolperfallen, Gates, Fehlerbehebung
- [Agent-Anleitung (简体中文)](docs/AGENT_GUIDE.zh-CN.md) — ausführlicher chinesischer Guide
- [Agent-Skill-Einstieg](skills/openvideomaker/SKILL.md)
- [Video-Technik-Recherche](docs/video-tech-research.md) — Open-Source-Repos zu Remotion/Video und Lizenzen
- [Visuelle Inspirationskarten](docs/visual-recipes.md) — 14 kuratierte Motion-Graphics-Ideen aus awesome-opus5-5-videos (Techniken übernehmen, keine Prompts)
- [Remotion-Komponentenmuster](docs/remotion-patterns.md) — direkt einfügbare dezente Hintergrundtafel, Umgebungs-Effekte, Kapitel-Fortschrittsleiste und Moderator-PIP
- Voiceover-Nachbearbeitungstool — `tools/audio_rework.py`: lange Pausen kürzen, beschleunigen, Lautheit normalisieren, Zeitachse neu abbilden

---

## Lizenzen

- Dieses Repository steht unter der [MIT-Lizenz](LICENSE).
- Remotion hat eine eigene Lizenz: kostenlos für Einzelpersonen und Organisationen mit ≤3 Mitarbeitern; größere Organisationen brauchen eine Remotion Company License.
- VoiceStudio ist AGPL-3.0; video-shotcraft ist Apache-2.0; GSAP ist kommerziell kostenlos, aber nicht OSI. Prüfe jede Abhängigkeit und jedes Material vor kommerzieller Nutzung.
- Klone nur eigene oder autorisierte Stimmen. Prüfe Rechte an BGM, Schriften, Bildern und LUTs.

---

## Mitwirken

Issues und Pull Requests sind willkommen. Keine persönlichen Pfade, API-Schlüssel, Referenzaudios oder privaten Medien committen.
