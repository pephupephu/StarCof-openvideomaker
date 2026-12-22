# StarCof OpenVideoMaker

<p align="center">
  <img src="assets/logo.jpg" alt="StarCof OpenVideoMaker" width="200" />
</p>

[English](README.md) | [简体中文](README_CN.md) | [繁體中文](README_TW.md) | [日本語](README_JP.md) | [한국어](README_KO.md) | [Español](README_ES.md) | [Français](README_FR.md) | [Русский](README_RU.md) | Português | [Deutsch](README_DE.md)

**Um pipeline de produção de vídeo movido por agente de IA e agnóstico ao tema: transforme qualquer tema ou roteiro em um vídeo de ~60 segundos com voz clonada, motion graphics em Remotion, legendas, BGM mixada e um pacote de entrega editável — com portões humanos antes do roteiro, dos recursos e da geração.**

StarCof OpenVideoMaker é um SOP geral para agentes de programação (OpenCode, Claude Code, Codex, etc.). O agente controla o orquestrador determinístico `sop.py`: pensamento profundo sobre o tema → roteiro → **aprovação S1 do roteiro** → coleta de recursos (capturas / yt-dlp / uploads do usuário) → **aprovação A1 dos recursos** → voz clonada (VoiceStudio / OmniVoice) → legendas faster-whisper → portões humanos D1/D2/D3 → motion graphics em Remotion → mixagem de BGM com ffmpeg → pacote editável.

Funciona para **qualquer conteúdo**: divulgação, apresentações de produto, análise de notícias, tutoriais, narrativas... Inclui um **preset opcional de análise de modelos** que busca dados reais do free-model-radar e para se o modelo não existir, em vez de inventar números.

**Nunca publica automaticamente.**

---

## Destaques

- **Qualquer tema, um só SOP** — `sop.py init "<tema>"` cria um run para qualquer conteúdo; você escreve o roteiro e segue os mesmos portões e render.
- **Pensar → aprovar roteiro → aprovar recursos → projetar → gerar** — S1 (roteiro) e A1 (recursos) são forçados em código: sem síntese de voz antes de o usuário aprovar o roteiro, e sem design/render antes de aprovar o manifesto de recursos.
- **Fluxo de recursos integrado** — capturas web, downloads via `sop.py fetch` (yt-dlp) ou uploads do usuário em `assets/inbox/`; `sop.py assets` cria um manifesto com fontes e mapeamento de cenas.
- **Preset opcional de análise de modelos** — `intel → new → benchmark → brief` adiciona dados reais do [free-model-radar](https://fm.ggball.top); se o modelo faltar, o fluxo para sem inventar números.
- **Clonagem de voz, não vozes prontas** — usa [VoiceStudio / OmniVoice](https://github.com/debpalash/VoiceStudio) localmente com o áudio de referência do usuário; recusa executar sem ele.
- **Resultado editável** — projeto Remotion, `subtitles.srt`, `voiceover.wav`, `timeline.otio` e `final_montage.mp4` com BGM mixada.
- **Cinco portões humanos forçados em código** — S1 roteiro, A1 recursos, D1 mídia, D2 primeiro plano e D3 BGM.
- **Configuração interativa** — `sop.py setup` pergunta cada caminho local; se faltar algo, mostra a URL de download.
- **Amigável para agentes** — saída CLI ≤24 linhas, logs em arquivo e guia de disciplina de tokens.
- **Documentação multilíngue** — README em 10 idiomas e guias detalhados em chinês e inglês.

---

## Fluxo

```
# Genérico (qualquer tema)
sop.py setup → doctor → sop.py init "<tema>"
→ pensar a fundo + escrever roteiro → usuário aprova o roteiro (S1)
→ coletar recursos (capturas / yt-dlp / uploads do usuário) → sop.py assets → usuário aprova os recursos (A1)
→ projetar + voz (clonagem e legendas) → portão D1 mídia → aprovação D2 primeiro plano → render do vídeo completo
→ aprovação D3 BGM → montage (mixagem sidechain + OTIO) → deliver entrega

# Preset opcional de análise de modelos
intel → usuário escolhe o modelo → new → benchmark (dados reais) → brief → depois como acima
```

---

## Requisitos

| Software | Uso | Download |
|---|---|---|
| Windows 10/11 + PowerShell | Os scripts atuais visam Windows | — |
| Python 3.12 | Executar `sop.py` e o adaptador TTS | https://www.python.org/downloads/ |
| Python 3.10+ + faster-whisper | Legendas | `python -m pip install faster-whisper` |
| ffmpeg / ffprobe | Duração, mixagem, quadros | https://ffmpeg.org/download.html |
| yt-dlp (opcional) | Baixar recursos de vídeo/áudio | https://github.com/yt-dlp/yt-dlp |
| Node.js 20+ / npm | Renderização Remotion | https://nodejs.org/ |
| VoiceStudio (OmniVoice Studio) | TTS com clonagem local em `127.0.0.1:3900` | https://github.com/debpalash/VoiceStudio |
| video-talkcraft | Skill de motion design (opcional, recomendado) | https://github.com/Vincentwei1021/video-talkcraft |
| video-shotcraft | 124 cartões de plano + demos (opcional) | https://github.com/Vincentwei1021/video-shotcraft |

**Hardware**: GPU com 8GB+ de VRAM (12GB+ recomendado) para o OmniVoice; 16GB+ de RAM; 30GB+ de disco livre (60GB+ recomendado).

**Recursos**: áudio de referência limpo de 10–30s, não acelerado e autorizado; BGM com direitos de uso; imagens/vídeos/áudios que deseja incluir (opcional).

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

# 5. Criar um run (qualquer tema)
python sop.py init "Seu tema ou título" --slug my-topic
#    ou o preset de análise de modelos:
#    python sop.py intel → python sop.py new <índice> → python sop.py benchmark <run> → python sop.py brief <run>

# 6. Escreva state/runs/<run>/script.txt, mostre ao usuário e depois:
python sop.py approve <run> s1 --note "o usuário aprovou o roteiro"

# 7. Colete recursos (capturas / sop.py fetch <run> <url> / uploads em assets/inbox/) e depois:
python sop.py assets <run>
python sop.py approve <run> a1 --note "o usuário aprovou os recursos"

# 8. Voz + legendas, depois portões D1/D2/D3:
python sop.py voice <run>
python sop.py lensflow <run>
#    ... prévia e aprovação D2 → render completo → D3 BGM → sop.py montage <run> → sop.py deliver <run>
```

`sop.py setup` pergunta:

1. **Python** (o interpretador com `faster-whisper`)
2. Executável **ffmpeg**
3. **Áudio de referência** (10–30s de voz limpa)
4. Executável **yt-dlp** (opcional, para baixar recursos)
5. Diretório do skill **video-talkcraft** (opcional)

Exemplo não interativo:

```powershell
python sop.py setup --python <PYTHON_EXE> --ffmpeg <FFMPEG_EXE> --ref <REF_AUDIO> `
  --yt-dlp <YTDLP_EXE> --talkcraft-skill <TALK_CRAFT_DIR>
```

A configuração vai para `config.json` (**ignorado pelo git**). Não envie caminhos pessoais, áudio de referência ou BGM ao Git.

---

## Comandos

| Comando | Função |
|---|---|
| `sop.py setup` | Configuração interativa de caminhos com links de download |
| `sop.py doctor` | Verifica Python, ffmpeg, faster-whisper, yt-dlp, Node.js, VoiceStudio, áudio de referência, TTS e skill |
| `sop.py init "<tema>"` | Cria um run genérico para qualquer conteúdo (sem benchmark) |
| `sop.py intel` / `new` / `benchmark` / `brief` | Preset de análise de modelos: candidatos, run, dados reais, resumo |
| `sop.py assets <run>` | Escaneia `assets/` e grava o manifesto `assets.json` |
| `sop.py fetch <run> <url>` | Baixa vídeo/áudio com yt-dlp em `assets/downloads/` |
| `sop.py voice <run>` | TTS clonado + legendas faster-whisper (exige S1) |
| `sop.py lensflow <run>` | Candidatos D1 (pula automaticamente sem biblioteca de mídia) |
| `sop.py approve <run> s1\|a1\|d1\|d2\|d3` | Registra aprovação humana (S1/A1 exigem `--note`; D2 exige `--preview`) |
| `sop.py bgm <run> <caminho>` | Importa a BGM confirmada pelo usuário |
| `sop.py done <run> d2 --file <mp4>` | Registra o vídeo completo renderizado |
| `sop.py montage <run>` | Mixagem sidechain de BGM via ffmpeg + `timeline.otio` |
| `sop.py deliver <run>` | Empacota `delivery/<run>/` com manifest |
| `sop.py status [run]` | Mostra portões, artefatos e próximo passo |

---

## Cinco portões humanos (forçados em código)

| Portão | Regra |
|---|---|
| **S1** Roteiro | `script.txt` precisa ser aprovado pelo usuário (`--note`); editar o roteiro depois faz `voice` falhar até nova aprovação |
| **A1** Recursos | O manifesto de `sop.py assets` precisa ser aprovado pelo usuário (`--note`); mudar recursos volta A1 para pendente; vídeos só de código confirmam manifesto vazio |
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
- `assets.json`, `script_review.json`, `asset_review.json`, `assets/` (com `sources.json`)
- `trigger.json`, `first_shot.json`, `selected_shots.json`, `bgm.mp3`
- `benchmark.json` + `evidence/` (apenas no preset de análise de modelos)
- `manifest.json` — lista de arquivos e tamanhos

---

## Documentação

- [Agent Guide (English)](docs/AGENT_GUIDE.en.md) — fluxo completo, configuração, armadilhas de TTS, portões e solução de problemas
- [Guia do agente (简体中文)](docs/AGENT_GUIDE.zh-CN.md) — guia detalhado em chinês
- [Entrada do skill de agente](skills/openvideomaker/SKILL.md)
- [Pesquisa de tecnologia de vídeo](docs/video-tech-research.md) — repositórios open source de Remotion/vídeo e licenças
- [Cartões de inspiração visual](docs/visual-recipes.md) — 14 ideias de motion graphics do awesome-opus5-5-videos (usar técnicas, não prompts)
- [Padrões de componentes Remotion](docs/remotion-patterns.md) — fundo animado suave, camada ambiente, barra de capítulos e PIP de apresentador prontos para colar
- Ferramenta de pós-processamento de narração — `tools/audio_rework.py`: corta pausas longas, acelera, normaliza o volume e remapeia a linha do tempo

---

## Licenças

- Este repositório usa a [Licença MIT](LICENSE).
- O Remotion tem licença própria: grátis para indivíduos e organizações com ≤3 funcionários; organizações maiores precisam da Remotion Company License.
- VoiceStudio é AGPL-3.0; video-shotcraft é Apache-2.0; GSAP é grátis para uso comercial mas não é OSI. Verifique cada dependência e recurso antes do uso comercial.
- Clone apenas vozes próprias ou autorizadas. Verifique licenças de BGM, fontes, imagens e LUT.

---

## Contribuir

Issues e Pull Requests são bem-vindos. Não inclua caminhos pessoais, chaves de API, áudio de referência ou mídia privada nos commits.
