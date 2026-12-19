# StarCof OpenVideoMaker

[English](README.md) | [简体中文](README_CN.md) | [繁體中文](README_TW.md) | [日本語](README_JP.md) | [한국어](README_KO.md) | Español | [Français](README_FR.md) | [Русский](README_RU.md) | [Português](README_PT.md) | [Deutsch](README_DE.md)

**Un pipeline de producción de vídeo impulsado por agentes de IA y agnóstico al tema: convierte cualquier tema o guion en un vídeo de ~60 segundos con voz clonada, motion graphics en Remotion, subtítulos, BGM mezclada y un paquete de entrega editable.**

StarCof OpenVideoMaker es un SOP general para agentes de programación (OpenCode, Claude Code, Codex, etc.). El agente controla el orquestador determinista `sop.py`: guion → voz clonada (VoiceStudio / OmniVoice) → subtítulos faster-whisper → controles humanos D1/D2/D3 → motion graphics en Remotion → mezcla de BGM con ffmpeg → paquete editable.

Funciona para **cualquier contenido**: divulgación, presentaciones de producto, análisis de noticias, tutoriales, narraciones... Incluye un **preset opcional de reseña de modelos** que obtiene datos reales de free-model-radar y se detiene si el modelo no existe en lugar de inventar cifras.

**Nunca publica automáticamente.**

---

## Destacados

- **Cualquier tema, un solo SOP** — `sop.py init "<tema>"` crea una ejecución para cualquier contenido; escribes el guion y sigues los mismos controles y render.
- **Preset opcional de reseña de modelos** — `intel → new → benchmark → brief` añade datos reales de [free-model-radar](https://fm.ggball.top); si falta el modelo, se detiene sin inventar números.
- **Clonación de voz, no voces predefinidas** — usa [VoiceStudio / OmniVoice](https://github.com/debpalash/VoiceStudio) en local con el audio de referencia del usuario; se niega a ejecutar sin él.
- **Resultado editable** — proyecto Remotion, `subtitles.srt`, `voiceover.wav`, `timeline.otio` y `final_montage.mp4` con BGM mezclada.
- **Tres controles humanos forzados en código** — selección de material D1, aprobación del primer plano D2 y aprobación de BGM D3.
- **Configuración interactiva** — `sop.py setup` pregunta cada ruta; si falta algo, muestra la URL de descarga.
- **Amigable con agentes** — salida CLI ≤24 líneas, logs en archivos y guía de disciplina de tokens.
- **Documentación multilingüe** — README en 10 idiomas y guías detalladas en chino e inglés.

---

## Flujo de trabajo

```
# Genérico (cualquier tema)
sop.py setup → doctor → sop.py init "<tema>" → guion → voice (clonación + subtítulos)
→ control D1 material → aprobación D2 primer plano → render completo → aprobación D3 BGM
→ montage (mezcla sidechain + OTIO) → deliver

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
| Node.js 20+ / npm | Renderizado Remotion | https://nodejs.org/ |
| VoiceStudio (OmniVoice Studio) | TTS con clonación local en `127.0.0.1:3900` | https://github.com/debpalash/VoiceStudio |
| video-talkcraft | Skill de diseño de movimiento (opcional, recomendado) | https://github.com/Vincentwei1021/video-talkcraft |
| video-shotcraft | 124 tarjetas de plano + demos (opcional) | https://github.com/Vincentwei1021/video-shotcraft |

**Hardware**: GPU con 8GB+ de VRAM (12GB+ recomendado); 16GB+ de RAM; 30GB+ de disco libre (60GB+ recomendado).

**Recursos**: audio de referencia limpio de 10–30s, no acelerado y autorizado; BGM con derechos de uso.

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

# 6. Escribe state/runs/<run>/script.txt y luego:
python sop.py voice <run>
python sop.py lensflow <run>
#    ... vista previa y aprobación D2 → render completo → D3 BGM → sop.py montage <run> → sop.py deliver <run>
```

`sop.py setup` pregunta por:

1. **Python** (el intérprete con `faster-whisper`)
2. Ejecutable **ffmpeg**
3. **Audio de referencia** (10–30s de voz limpia)
4. Directorio del skill **video-talkcraft** (opcional)

Ejemplo no interactivo:

```powershell
python sop.py setup --python <PYTHON_EXE> --ffmpeg <FFMPEG_EXE> --ref <REF_AUDIO> `
  --talkcraft-skill <TALK_CRAFT_DIR>
```

La configuración se guarda en `config.json` (**ignorado por git**). No subas rutas personales, audio de referencia ni BGM a Git.

---

## Comandos

| Comando | Función |
|---|---|
| `sop.py setup` | Configuración interactiva de rutas con enlaces de descarga |
| `sop.py doctor` | Comprueba Python, ffmpeg, faster-whisper, Node.js, VoiceStudio, audio de referencia, TTS y skill |
| `sop.py init "<tema>"` | Crea un run genérico para cualquier contenido (sin benchmark) |
| `sop.py intel` / `new` / `benchmark` / `brief` | Preset de reseña de modelos: candidatos, run, datos reales, resumen |
| `sop.py voice <run>` | TTS con clonación + subtítulos faster-whisper |
| `sop.py lensflow <run>` | Candidatos D1 (se omite sin biblioteca de material) |
| `sop.py approve <run> d1\|d2\|d3` | Registra aprobación humana (D2 requiere `--preview`) |
| `sop.py bgm <run> <ruta>` | Importa la BGM confirmada por el usuario |
| `sop.py done <run> d2 --file <mp4>` | Registra el vídeo completo renderizado |
| `sop.py montage <run>` | Mezcla sidechain de BGM con ffmpeg + `timeline.otio` |
| `sop.py deliver <run>` | Empaqueta `delivery/<run>/` con manifest |
| `sop.py status [run]` | Muestra controles, artefactos y siguiente paso |

---

## Controles humanos (forzados en código)

| Control | Regla |
|---|---|
| **D1** Material | El usuario elige si hay candidatos; se permite omitir sin biblioteca |
| **D2** Primer plano | Requiere un archivo de vista previa aprobado antes de renderizar todo |
| **D3** BGM | Requiere `bgm.mp3` confirmado por el usuario antes de mezclar |

---

## Paquete de entrega

`delivery/<run>/`: `final_montage.mp4` (con BGM), `talkcraft_output.mp4` (sin BGM), `timeline.otio`, `talkcraft/` (proyecto Remotion sin `node_modules`), `voiceover.wav`, `subtitles.srt`, `script.txt`, `trigger.json`, `first_shot.json`, `selected_shots.json`, `bgm.mp3`, `manifest.json`; el preset de reseña de modelos añade `benchmark.json` + `evidence/`.

---

## Documentación

- [Agent Guide (English)](docs/AGENT_GUIDE.en.md)
- [Guía del agente (简体中文)](docs/AGENT_GUIDE.zh-CN.md)
- [Entrada del skill de agente](skills/openvideomaker/SKILL.md)
- [Investigación de tecnología de vídeo](docs/video-tech-research.md)

---

## Licencias

- Este repositorio usa la [Licencia MIT](LICENSE).
- Remotion tiene su propia licencia: gratis para individuos y organizaciones con ≤3 empleados; organizaciones mayores necesitan Remotion Company License.
- VoiceStudio es AGPL-3.0; video-shotcraft es Apache-2.0; GSAP es gratis para uso comercial pero no es OSI. Verifica cada dependencia y recurso antes de un uso comercial.
- Clona solo voces propias o autorizadas. Verifica licencias de BGM, fuentes, imágenes y LUT.

---

## Contribuir

Issues y Pull Requests son bienvenidos. No incluyas rutas personales, claves API, audio de referencia ni medios privados en los commits.
