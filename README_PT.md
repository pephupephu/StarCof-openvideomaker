# StarCof OpenVideoMaker

[English](README.md) | [简体中文](README_CN.md) | [繁體中文](README_TW.md) | [日本語](README_JP.md) | [한국어](README_KO.md) | [Español](README_ES.md) | [Français](README_FR.md) | [Русский](README_RU.md) | Português | [Deutsch](README_DE.md)

**Um pipeline movido por agente de IA que transforma um modelo recém-lançado em um vídeo de análise de ~60 segundos, com voz clonada e dados reais de benchmark — projeto Remotion editável e pacote de entrega completo.**

StarCof OpenVideoMaker é feito para o fluxo «Model Review Fast-Response SOP v2.1». Um agente de programação (OpenCode, Claude Code, Codex, etc.) controla o orquestrador determinístico `sop.py` para coletar informações, buscar benchmarks reais, escrever o roteiro, clonar a voz do usuário, gerar legendas, produzir cenas de motion graphics com Remotion, mixar a BGM e empacotar um projeto de vídeo editável.

**Nunca publica automaticamente e nunca inventa números de benchmark.**

---

## Destaques

- **Somente dados reais** — as métricas vêm do [free-model-radar](https://fm.ggball.top) (`/api/results`, `/api/trends`); se o modelo não existir, o fluxo para em vez de inventar números.
- **Clonagem de voz, não vozes prontas** — usa [VoiceStudio / OmniVoice](https://github.com/debpalash/VoiceStudio) localmente com o áudio de referência do usuário; recusa executar sem ele.
- **Resultado editável** — projeto Remotion, `subtitles.srt`, `voiceover.wav`, `timeline.otio` e `final_montage.mp4` com BGM mixada.
- **Três portões humanos** — seleção de mídia D1, aprovação do primeiro plano D2 e aprovação da BGM D3 são validados em código.
- **Configuração interativa** — `sop.py setup` pergunta cada caminho local; se faltar algo, mostra a URL de download.
- **Amigável para agentes** — saída CLI ≤24 linhas, logs em arquivo e guia de disciplina de tokens.
- **Documentação multilíngue** — README em 10 idiomas e guias detalhados em chinês e inglês.

---

## Fluxo

```
sop.py setup → doctor → intel → usuário escolhe o modelo → benchmark → brief
→ roteiro → voice (clonagem + legendas) → portão D1 mídia
→ prévia D2 primeiro plano → render do vídeo completo → aprovação D3 BGM
→ montage (mixagem sidechain + OTIO) → deliver entrega
```

---

## Requisitos

| Software | Uso | Download |
|---|---|---|
| Windows 10/11 + PowerShell | Os scripts atuais visam Windows | — |
| Python 3.12 | Executar `sop.py` e o adaptador TTS | https://www.python.org/downloads/ |
| Python 3.10+ + faster-whisper | Legendas | `python -m pip install faster-whisper` |
| ffmpeg / ffprobe | Duração, mixagem, quadros | https://ffmpeg.org/download.html |
| Node.js 20+ / npm | Renderização Remotion | https://nodejs.org/ |
| VoiceStudio (OmniVoice Studio) | TTS com clonagem local em `127.0.0.1:3900` | https://github.com/debpalash/VoiceStudio |
| video-talkcraft | Skill de motion design (opcional, recomendado) | https://github.com/Vincentwei1021/video-talkcraft |
| video-shotcraft | 124 cartões de plano + demos (opcional) | https://github.com/Vincentwei1021/video-shotcraft |

**Hardware**: GPU com 8GB+ de VRAM (12GB+ recomendado) para OmniVoice; 16GB+ de RAM; 30GB+ de disco livre (60GB+ recomendado).

**Recursos**: áudio de referência limpo de 10–30s, não acelerado e autorizado; BGM com direitos de uso.

---

## Início rápido

```powershell
# 1. Clonar
git clone https://github.com/pephupephu/StarCof-openvideomaker.git
cd StarCof-openvideomaker

# 2. Configurar (interativo; caminho ausente mostra o link de download)
python sop.py setup

# 3. Instalar a dependência de legendas com o Python escolhido
<python> -m pip install -r requirements.txt

# 4. Iniciar o VoiceStudio e verificar
python sop.py doctor
```

`sop.py setup` pergunta:

1. **Python** (o interpretador com `faster-whisper`)
2. Executável **ffmpeg**
3. **Áudio de referência** (10–30s de voz limpa)
4. Diretório do skill **video-talkcraft** (opcional)

Exemplo não interativo:

```powershell
python sop.py setup --python <PYTHON_EXE> --ffmpeg <FFMPEG_EXE> --ref <REF_AUDIO> `
  --talkcraft-skill <TALK_CRAFT_DIR>
```

A configuração vai para `config.json` (**ignorado pelo git**). Não envie caminhos pessoais, áudio de referência ou BGM ao Git.

---

## Comandos

| Comando | Função |
|---|---|
| `sop.py setup` | Configuração interativa de caminhos com links de download |
| `sop.py doctor` | Verifica Python, ffmpeg, faster-whisper, Node.js, VoiceStudio, áudio de referência, TTS e skill |
| `sop.py intel` | Lista ≤10 candidatos (AIHOT + HuggingFace) |
| `sop.py new <índice>` | Cria um run a partir de um candidato |
| `sop.py radar [palavra]` | Pesquisa no catálogo free-model-radar |
| `sop.py benchmark <run>` | Busca dados reais e evidências brutas |
| `sop.py brief <run>` | Resumo compacto para escrever o roteiro |
| `sop.py voice <run>` | TTS clonado + legendas faster-whisper |
| `sop.py lensflow <run>` | Candidatos D1 (pula automaticamente sem biblioteca de mídia) |
| `sop.py approve <run> d1\|d2\|d3` | Registra aprovação humana (D2 exige `--preview`) |
| `sop.py bgm <run> <caminho>` | Importa a BGM confirmada pelo usuário |
| `sop.py done <run> d2 --file <mp4>` | Registra o vídeo completo renderizado |
| `sop.py montage <run>` | Mixagem sidechain de BGM via ffmpeg + `timeline.otio` |
| `sop.py deliver <run>` | Empacota `delivery/<run>/` com manifest |
| `sop.py status [run]` | Mostra portões, artefatos e próximo passo |

---

## Portões humanos (forçados em código)

| Portão | Regra |
|---|---|
| **D1** Mídia | O usuário escolhe se houver candidatos; pulo automático sem biblioteca |
| **D2** Primeiro plano | Exige arquivo de prévia aprovado pelo usuário antes de renderizar tudo |
| **D3** BGM | Exige `bgm.mp3` confirmado pelo usuário antes da mixagem |

---

## Pacote de entrega

`delivery/<run>/` contém:

- `final_montage.mp4` — vídeo completo com BGM mixada e abaixada sob a voz
- `talkcraft_output.mp4` — vídeo completo sem BGM
- `timeline.otio` — linha do tempo editável (faixas de vídeo e áudio)
- `talkcraft/` — projeto-fonte Remotion (sem `node_modules`)
- `voiceover.wav`, `subtitles.srt`, `script.txt`
- `benchmark.json` + `evidence/`, `trigger.json`, `first_shot.json`, `selected_shots.json`, `bgm.mp3`
- `manifest.json` — lista de arquivos e tamanhos

---

## Documentação

- [Agent Guide (English)](docs/AGENT_GUIDE.en.md) — fluxo completo, configuração, armadilhas de TTS, portões e solução de problemas
- [Guia do agente (简体中文)](docs/AGENT_GUIDE.zh-CN.md) — guia detalhado em chinês
- [Entrada do skill de agente](skills/model-review-agent/SKILL.md)
- [Pesquisa de tecnologia de vídeo](docs/video-tech-research.md) — repositórios open source de Remotion/vídeo e licenças

---

## Licenças

- Este repositório usa a [Licença MIT](LICENSE).
- O Remotion tem licença própria: grátis para indivíduos e organizações com ≤3 funcionários; organizações maiores precisam da Remotion Company License.
- VoiceStudio é AGPL-3.0; video-shotcraft é Apache-2.0; GSAP é grátis para uso comercial mas não é OSI. Verifique cada dependência e recurso antes do uso comercial.
- Clone apenas vozes próprias ou autorizadas. Verifique licenças de BGM, fontes, imagens e LUT.

---

## Contribuir

Issues e Pull Requests são bem-vindos. Não inclua caminhos pessoais, chaves de API, áudio de referência ou mídia privada nos commits.
