# StarCof OpenVideoMaker

<p align="center">
  <img src="assets/logo.jpg" alt="StarCof OpenVideoMaker" width="200" />
</p>

[English](README.md) | [简体中文](README_CN.md) | [繁體中文](README_TW.md) | [日本語](README_JP.md) | [한국어](README_KO.md) | Español | [Français](README_FR.md) | [Русский](README_RU.md) | [Português](README_PT.md) | [Deutsch](README_DE.md)

**Un pipeline de producción de vídeo impulsado por agentes de IA y agnóstico al tema: convierte cualquier tema o guion en un vídeo de ~60 segundos con voz clonada, motion graphics en Remotion, subtítulos, BGM mezclada y un paquete de entrega editable — con controles humanos antes del guion, los recursos y la generación.**

StarCof OpenVideoMaker es un SOP general para agentes de programación (OpenCode, Claude Code, Codex, etc.). El agente controla el orquestador determinista `sop.py`: pensamiento profundo sobre el tema → guion → **aprobación S1 del guion** → recopilación de recursos (capturas / yt-dlp / subidas del usuario) → **aprobación A1 de recursos** → voz clonada (VoiceStudio / OmniVoice) → subtítulos faster-whisper → controles humanos D1/D2/D3 → motion graphics en Remotion → mezcla de BGM con ffmpeg → paquete editable.

Funciona para **cualquier contenido**: divulgación, presentaciones de producto, análisis de noticias, tutoriales, narraciones... Incluye un **preset opcional de reseña de modelos** que obtiene datos reales de free-model-radar y se detiene si el modelo no existe en lugar de inventar cifras.

**Nunca publica automáticamente.**

---

## Destacados

- **Cualquier tema, un solo SOP** — `sop.py init "<tema>"` crea una ejecución para cualquier contenido; escribes el guion y sigues los mismos controles y render.
- **Pensar → aprobar guion → aprobar recursos → diseñar → generar** — S1 (guion) y A1 (recursos) se fuerzan en código: no hay síntesis de voz hasta que el usuario aprueba el guion, ni diseño/render hasta que aprueba el manifiesto de recursos.
- **Flujo de recursos integrado** — capturas web, descargas con `sop.py fetch` (yt-dlp) o subidas del usuario en `assets/inbox/`; `sop.py assets` construye un manifiesto con fuentes y mapeo de escenas.
- **Preset opcional de reseña de modelos** — `intel → new → benchmark → brief` añade datos reales de [free-model-radar](https://fm.ggball.top); si falta el modelo, se detiene sin inventar números.
- **Clonación de voz, no voces predefinidas** — usa [VoiceStudio / OmniVoice](https://github.com/debpalash/VoiceStudio) en local con el audio de referencia del usuario; se niega a ejecutar sin él.
- **Resultado editable** — proyecto Remotion, `subtitles.srt`, `voiceover.wav`, `timeline.otio` y `final_montage.mp4` con BGM mezclada.
- **Cinco controles humanos forzados en código** — S1 guion, A1 recursos, D1 material, D2 primer plano y D3 BGM.
- **Configuración interactiva** — `sop.py setup` pregunta cada ruta; si falta algo, muestra la URL de descarga.
- **Amigable con agentes** — salida CLI ≤24 líneas, logs en archivos y guía de disciplina de tokens.
- **Documentación multilingüe** — README en 10 idiomas y guías detalladas en chino e inglés.

---

## Flujo de trabajo

```
# Genérico (cualquier tema)
sop.py setup → doctor → sop.py init "<tema>"
→ pensar a fondo + escribir guion → el usuario aprueba el guion (S1)
→ recopilar recursos (capturas / yt-dlp / subidas del usuario) → sop.py assets → el usuario aprueba los recursos (A1)
→ diseñar + voz (clonación y subtítulos) → control D1 material → aprobación D2 primer plano → render completo
→ aprobación D3 BGM → montage (mezcla sidechain + OTIO) → deliver

# Preset opcional de reseña de modelos
intel → el usuario elige modelo → new → benchmark (datos reales) → brief → igual que arriba
```

---

## Requisitos

| Software | Uso | Descarga |
|---|---|---|
| Windows 10/11 + PowerShell | Los scripts actuales son para Windows | — |
| Python 3.12 | Ejecutar `sop.py` y el adaptador TTS | https://www.python.org/downloads/ |
| Python 3.10+ + faster-whisper | Subtítulos | `python -m pip install faster-whisper` |
| ffmpeg / ffprobe | Duración, mezcla, fotogramas | https://ffmpeg.org/download.html |
| yt-dlp (opcional) | Descargar recursos de vídeo/audio | https://github.com/yt-dlp/yt-dlp |
| Node.js 20+ / npm | Renderizado Remotion | https://nodejs.org/ |
| VoiceStudio (OmniVoice Studio) | TTS con clonación local en `127.0.0.1:3900` | https://github.com/debpalash/VoiceStudio |
| video-talkcraft | Skill de diseño de movimiento (opcional, recomendado) | https://github.com/Vincentwei1021/video-talkcraft |
| video-shotcraft | 124 tarjetas de plano + demos (opcional) | https://github.com/Vincentwei1021/video-shotcraft |

**Hardware**: GPU con 8GB+ de VRAM (12GB+ recomendado); 16GB+ de RAM; 30GB+ de disco libre (60GB+ recomendado).

**Recursos**: audio de referencia limpio de 10–30s, no acelerado y autorizado; BGM con derechos de uso; imágenes/vídeos/audios que quieras incluir (opcional).

---

## Inicio rápido

```powershell
# 1. Clonar
git clone https://github.com/pephupephu/StarCof-openvideomaker.git
cd StarCof-openvideomaker

# 2. Configurar (interactivo; si falta una ruta muestra el enlace de descarga)
python sop.py setup

# 3. Instalar la dependencia de subtítulos con el Python elegido
<python> -m pip install -r requirements.txt

# 4. Iniciar VoiceStudio y verificar
python sop.py doctor

# 5. Crear un run (cualquier tema)
python sop.py init "Tu tema o título" --slug my-topic
#    o usar el preset de reseña de modelos:
#    python sop.py intel → python sop.py new <índice> → python sop.py benchmark <run> → python sop.py brief <run>

# 6. Escribe state/runs/<run>/script.txt, muéstralo al usuario y luego:
python sop.py approve <run> s1 --note "el usuario aprobó el guion"

# 7. Recopila recursos (capturas / sop.py fetch <run> <url> / subidas a assets/inbox/) y luego:
python sop.py assets <run>
python sop.py approve <run> a1 --note "el usuario aprobó los recursos"

# 8. Voz + subtítulos, luego controles D1/D2/D3:
python sop.py voice <run>
python sop.py lensflow <run>
#    ... vista previa y aprobación D2 del primer plano → render completo → D3 BGM → sop.py montage <run> → sop.py deliver <run>
```

`sop.py setup` pregunta por:

1. **Python** (el intérprete con `faster-whisper`)
2. Ejecutable **ffmpeg**
3. **Audio de referencia** (10–30s de voz limpia)
4. Ejecutable **yt-dlp** (opcional, para descargar recursos)
5. Directorio del skill **video-talkcraft** (opcional)

Ejemplo no interactivo:

```powershell
python sop.py setup --python <PYTHON_EXE> --ffmpeg <FFMPEG_EXE> --ref <REF_AUDIO> `
  --yt-dlp <YTDLP_EXE> --talkcraft-skill <TALK_CRAFT_DIR>
```

La configuración se guarda en `config.json` (**ignorado por git**). No subas rutas personales, audio de referencia ni BGM a Git.

---

## Comandos

| Comando | Función |
|---|---|
| `sop.py setup` | Configuración interactiva de rutas con enlaces de descarga |
| `sop.py doctor` | Comprueba Python, ffmpeg, faster-whisper, yt-dlp, Node.js, VoiceStudio, audio de referencia, TTS y skill |
| `sop.py init "<tema>"` | Crea un run genérico para cualquier contenido (sin benchmark) |
| `sop.py intel` / `new` / `benchmark` / `brief` | Preset de reseña de modelos: candidatos, run, datos reales, resumen |
| `sop.py assets <run>` | Escanea `assets/` y escribe el manifiesto `assets.json` |
| `sop.py fetch <run> <url>` | Descarga vídeo/audio con yt-dlp en `assets/downloads/` |
| `sop.py voice <run>` | TTS con clonación + subtítulos faster-whisper (requiere S1) |
| `sop.py lensflow <run>` | Candidatos D1 (se omite sin biblioteca de material) |
| `sop.py approve <run> s1\|a1\|d1\|d2\|d3` | Registra aprobación humana (S1/A1 requieren `--note`; D2 requiere `--preview`) |
| `sop.py bgm <run> <ruta>` | Importa la BGM confirmada por el usuario |
| `sop.py done <run> d2 --file <mp4>` | Registra el vídeo completo renderizado |
| `sop.py montage <run>` | Mezcla sidechain de BGM con ffmpeg + `timeline.otio` |
| `sop.py deliver <run>` | Empaqueta `delivery/<run>/` con manifest |
| `sop.py status [run]` | Muestra controles, artefactos y siguiente paso |

---

## Cinco controles humanos (forzados en código)

| Control | Regla |
|---|---|
| **S1** Guion | `script.txt` debe ser aprobado por el usuario (`--note`); editar el guion después hace que `voice` falle hasta re-aprobarlo |
| **A1** Recursos | El manifiesto de `sop.py assets` debe ser aprobado por el usuario (`--note`); cambiar recursos devuelve A1 a pendiente; los vídeos solo de código confirman un manifiesto vacío |
| **D1** Material | El usuario elige si hay candidatos; se permite omitir sin biblioteca |
| **D2** Primer plano | Requiere un archivo de vista previa aprobado antes de renderizar todo |
| **D3** BGM | Requiere `bgm.mp3` confirmado por el usuario antes de mezclar |

---

## Paquete de entrega

`delivery/<run>/` contiene:

- `final_montage.mp4` — vídeo completo con BGM mezclada y atenuada bajo la voz
- `talkcraft_output.mp4` — vídeo completo sin BGM
- `timeline.otio` — línea de tiempo editable (pistas de vídeo y audio)
- `talkcraft/` — proyecto Remotion (sin `node_modules`)
- `voiceover.wav`, `subtitles.srt`, `script.txt`
- `assets.json`, `script_review.json`, `asset_review.json`, `assets/` (con `sources.json`)
- `trigger.json`, `first_shot.json`, `selected_shots.json`, `bgm.mp3`
- `benchmark.json` + `evidence/` (solo preset de reseña de modelos)
- `manifest.json` — lista de archivos y tamaños

---

## Documentación

- [Agent Guide (English)](docs/AGENT_GUIDE.en.md)
- [Guía del agente (简体中文)](docs/AGENT_GUIDE.zh-CN.md)
- [Entrada del skill de agente](skills/openvideomaker/SKILL.md)
- [Investigación de tecnología de vídeo](docs/video-tech-research.md)
- [Tarjetas de inspiración visual](docs/visual-recipes.md) — 14 ideas de motion graphics de awesome-opus5-5-videos (tomar técnicas, no prompts)
- [Patrones de componentes Remotion](docs/remotion-patterns.md) — fondo animado tenue, capa ambiental, barra de capítulos y PIP de presentador listos para pegar
- Herramienta de posprocesado de voz — `tools/audio_rework.py`: recorta pausas largas, acelera, normaliza volumen y reasigna la línea de tiempo

---

## Licencias

- Este repositorio usa la [Licencia MIT](LICENSE).
- Remotion tiene su propia licencia: gratis para individuos y organizaciones con ≤3 empleados; organizaciones mayores necesitan Remotion Company License.
- VoiceStudio es AGPL-3.0; video-shotcraft es Apache-2.0; GSAP es gratis para uso comercial pero no es OSI. Verifica cada dependencia y recurso antes de un uso comercial.
- Clona solo voces propias o autorizadas. Verifica licencias de BGM, fuentes, imágenes y LUT.

---

## Contribuir

Issues y Pull Requests son bienvenidos. No incluyas rutas personales, claves API, audio de referencia ni medios privados en los commits.
