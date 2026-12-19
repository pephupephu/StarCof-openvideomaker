# StarCof OpenVideoMaker

[English](README.md) | [简体中文](README_CN.md) | [繁體中文](README_TW.md) | [日本語](README_JP.md) | [한국어](README_KO.md) | Español | [Français](README_FR.md) | [Русский](README_RU.md) | [Português](README_PT.md) | [Deutsch](README_DE.md)

**Un pipeline impulsado por agentes de IA que convierte un modelo recién publicado en un vídeo de reseña de ~60 segundos, con voz clonada y datos reales de benchmark, proyecto Remotion editable y paquete de entrega completo.**

StarCof OpenVideoMaker está diseñado para el flujo «Model Review Fast-Response SOP v2.1». Un agente de programación (OpenCode, Claude Code, Codex, etc.) controla el orquestador determinista `sop.py` para recopilar información, obtener benchmarks reales, redactar el guion, clonar la voz del usuario, generar subtítulos, renderizar escenas de motion graphics con Remotion, mezclar la música de fondo y empaquetar el proyecto editable.

**Nunca publica automáticamente y nunca inventa cifras de benchmark.**

---

## Destacados

- **Solo datos reales** — las métricas provienen de [free-model-radar](https://fm.ggball.top) (`/api/results`, `/api/trends`); si el modelo no existe, el flujo se detiene en lugar de inventar números.
- **Clonación de voz, no voces predefinidas** — usa [VoiceStudio / OmniVoice](https://github.com/debpalash/VoiceStudio) en local con el audio de referencia del usuario; se niega a ejecutar sin él.
- **Resultado editable** — proyecto Remotion, `subtitles.srt`, `voiceover.wav`, `timeline.otio` y `final_montage.mp4` con BGM mezclada.
- **Tres controles humanos** — selección de material D1, aprobación del primer plano D2 y aprobación de BGM D3 se validan en código.
- **Configuración interactiva** — `sop.py setup` pregunta cada ruta local; si falta algo, muestra la URL de descarga.
- **Amigable con agentes** — salida CLI ≤24 líneas, registros en archivos y guía de disciplina de tokens.
- **Documentación multilingüe** — README en 10 idiomas y guías detalladas en chino e inglés.

---

## Flujo de trabajo

```
sop.py setup → doctor → intel → el usuario elige modelo → benchmark → brief
→ guion → voice (clonación + subtítulos) → control D1 material
→ vista previa D2 primer plano → render completo → aprobación D3 BGM
→ montage (mezcla sidechain + OTIO) → deliver entrega
```

---

## Requisitos

| Software | Uso | Descarga |
|---|---|---|
| Windows 10/11 + PowerShell | Los scripts actuales son para Windows | — |
| Python 3.12 | Ejecutar `sop.py` y el adaptador TTS | https://www.python.org/downloads/ |
| Python 3.10+ + faster-whisper | Subtítulos | `python -m pip install faster-whisper` |
| ffmpeg / ffprobe | Duración, mezcla, extracción de fotogramas | https://ffmpeg.org/download.html |
| Node.js 20+ / npm | Renderizado Remotion | https://nodejs.org/ |
| VoiceStudio (OmniVoice Studio) | TTS con clonación local en `127.0.0.1:3900` | https://github.com/debpalash/VoiceStudio |
| video-talkcraft | Skill de diseño de movimiento (opcional, recomendado) | https://github.com/Vincentwei1021/video-talkcraft |
| video-shotcraft | 124 tarjetas de plano + demos (opcional) | https://github.com/Vincentwei1021/video-shotcraft |

**Hardware**: GPU con 8GB+ de VRAM (12GB+ recomendado) para OmniVoice; 16GB+ de RAM; 30GB+ de disco libre (60GB+ recomendado).

**Recursos**: un audio de referencia limpio de 10–30s, no acelerado y autorizado; una pista de BGM con derechos de uso.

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
| `sop.py intel` | Lista ≤10 modelos candidatos (AIHOT + HuggingFace) |
| `sop.py new <índice>` | Crea un run a partir de un candidato |
| `sop.py radar [palabra]` | Busca en el catálogo de free-model-radar |
| `sop.py benchmark <run>` | Obtiene datos reales y evidencia original |
| `sop.py brief <run>` | Resumen compacto para redactar el guion |
| `sop.py voice <run>` | TTS con clonación + subtítulos faster-whisper |
| `sop.py lensflow <run>` | Candidatos D1 (se omite sin biblioteca de material) |
| `sop.py approve <run> d1\|d2\|d3` | Registra aprobación humana (D2 requiere `--preview`) |
| `sop.py bgm <run> <ruta>` | Importa la BGM confirmada por el usuario |
| `sop.py done <run> d2 --file <mp4>` | Registra el vídeo completo renderizado |
| `sop.py montage <run>` | Mezcla BGM con sidechain en ffmpeg + `timeline.otio` |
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

`delivery/<run>/` contiene:

- `final_montage.mp4` — vídeo completo con BGM mezclada y atenuada bajo la voz
- `talkcraft_output.mp4` — vídeo completo sin BGM
- `timeline.otio` — línea de tiempo editable (pistas de vídeo y audio)
- `talkcraft/` — proyecto fuente Remotion (sin `node_modules`)
- `voiceover.wav`, `subtitles.srt`, `script.txt`
- `benchmark.json` + `evidence/`, `trigger.json`, `first_shot.json`, `selected_shots.json`, `bgm.mp3`
- `manifest.json` — lista de archivos y tamaños

---

## Documentación

- [Agent Guide (English)](docs/AGENT_GUIDE.en.md) — flujo completo, configuración, problemas de TTS, controles y solución de errores
- [Guía del agente (简体中文)](docs/AGENT_GUIDE.zh-CN.md) — guía detallada en chino
- [Entrada del skill de agente](skills/model-review-agent/SKILL.md)
- [Investigación de tecnología de vídeo](docs/video-tech-research.md) — repositorios open source de Remotion/vídeo y licencias

---

## Licencias

- Este repositorio usa la [Licencia MIT](LICENSE).
- Remotion tiene su propia licencia: gratis para individuos y organizaciones con ≤3 empleados; organizaciones mayores necesitan Remotion Company License.
- VoiceStudio es AGPL-3.0; video-shotcraft es Apache-2.0; GSAP es gratis para uso comercial pero no es OSI. Verifica cada dependencia y recurso antes de un uso comercial.
- Clona solo voces propias o autorizadas. Verifica licencias de BGM, fuentes, imágenes y LUT.

---

## Contribuir

Issues y Pull Requests son bienvenidos. No incluyas rutas personales, claves API, audio de referencia ni medios privados en los commits.
