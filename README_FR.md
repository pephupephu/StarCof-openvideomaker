# StarCof OpenVideoMaker

[English](README.md) | [简体中文](README_CN.md) | [繁體中文](README_TW.md) | [日本語](README_JP.md) | [한국어](README_KO.md) | [Español](README_ES.md) | Français | [Русский](README_RU.md) | [Português](README_PT.md) | [Deutsch](README_DE.md)

**Un pipeline de production vidéo piloté par agent IA et agnostique au sujet : transformez n'importe quel sujet ou script en une vidéo d'environ 60 secondes avec voix clonée, motion graphics Remotion, sous-titres, BGM mixée et un pack de livraison éditable.**

StarCof OpenVideoMaker est un SOP général destiné aux agents de codage (OpenCode, Claude Code, Codex, etc.). L'agent pilote l'orchestrateur déterministe `sop.py` : script → voix clonée (VoiceStudio / OmniVoice) → sous-titres faster-whisper → validations humaines D1/D2/D3 → motion graphics Remotion → mixage BGM avec ffmpeg → pack éditable.

Il fonctionne pour **tout contenu** : vulgarisation, présentations produit, décryptage d'actualité, tutoriels, récits... Un **préréglage optionnel de revue de modèles** est inclus : il récupère de vraies données de benchmark sur free-model-radar et s'arrête au lieu d'inventer des chiffres.

**Aucune publication automatique.**

---

## Points forts

- **N'importe quel sujet, un seul SOP** — `sop.py init "<sujet>"` crée un run pour tout contenu ; vous écrivez le script puis suivez les mêmes validations et le même rendu.
- **Préréglage optionnel de revue de modèles** — `intel → new → benchmark → brief` ajoute de vraies données de [free-model-radar](https://fm.ggball.top) ; si le modèle est absent, le pipeline s'arrête sans inventer de chiffres.
- **Clonage vocal, pas de voix prédéfinie** — utilise [VoiceStudio / OmniVoice](https://github.com/debpalash/VoiceStudio) en local avec l'audio de référence de l'utilisateur ; refuse de s'exécuter sans lui.
- **Résultat éditable** — projet source Remotion, `subtitles.srt`, `voiceover.wav`, `timeline.otio` et `final_montage.mp4` avec BGM mixée.
- **Trois validations humaines imposées dans le code** — sélection des médias D1, validation du premier plan D2 et validation de la BGM D3.
- **Configuration interactive** — `sop.py setup` demande chaque chemin local ; s'il manque quelque chose, il affiche l'URL de téléchargement.
- **Pensé pour les agents** — sortie CLI ≤24 lignes, journaux dans des fichiers, guide de discipline des tokens.
- **Documentation multilingue** — README en 10 langues et guides détaillés en chinois et en anglais.

---

## Flux de travail

```
# Générique (tout sujet)
sop.py setup → doctor → sop.py init "<sujet>" → script → voice (clonage + sous-titres)
→ validation D1 médias → aperçu D2 premier plan → rendu complet → validation D3 BGM
→ montage (mixage sidechain + OTIO) → deliver livraison

# Préréglage optionnel de revue de modèles
intel → l'utilisateur choisit un modèle → new → benchmark (données réelles) → brief → puis comme ci-dessus
```

---

## Prérequis

| Logiciel | Utilisation | Téléchargement |
|---|---|---|
| Windows 10/11 + PowerShell | Les scripts actuels ciblent Windows | — |
| Python 3.12 | Exécuter `sop.py` et l'adaptateur TTS | https://www.python.org/downloads/ |
| Python 3.10+ + faster-whisper | Sous-titres | `python -m pip install faster-whisper` |
| ffmpeg / ffprobe | Durée, mixage, extraction d'images | https://ffmpeg.org/download.html |
| Node.js 20+ / npm | Rendu Remotion | https://nodejs.org/ |
| VoiceStudio (OmniVoice Studio) | TTS avec clonage local sur `127.0.0.1:3900` | https://github.com/debpalash/VoiceStudio |
| video-talkcraft | Skill de motion design (optionnel, recommandé) | https://github.com/Vincentwei1021/video-talkcraft |
| video-shotcraft | 124 fiches de plan + démos (optionnel) | https://github.com/Vincentwei1021/video-shotcraft |

**Matériel** : GPU avec 8 Go+ de VRAM (12 Go+ conseillé) pour OmniVoice ; 16 Go+ de RAM ; 30 Go+ d'espace libre (60 Go+ conseillé).

**Ressources** : un audio de référence propre de 10 à 30 s, non accéléré et autorisé ; une BGM dont vous détenez les droits.

---

## Démarrage rapide

```powershell
# 1. Cloner
git clone https://github.com/pephupephu/StarCof-openvideomaker.git
cd StarCof-openvideomaker

# 2. Configurer (interactif ; un chemin absent affiche le lien de téléchargement)
python sop.py setup

# 3. Installer la dépendance de sous-titres avec le Python choisi
<python> -m pip install -r requirements.txt

# 4. Démarrer VoiceStudio, puis vérifier
python sop.py doctor

# 5. Créer un run (tout sujet)
python sop.py init "Votre sujet ou titre" --slug my-topic
#    ou le préréglage de revue de modèles :
#    python sop.py intel → python sop.py new <index> → python sop.py benchmark <run> → python sop.py brief <run>

# 6. Écrire state/runs/<run>/script.txt puis :
python sop.py voice <run>
python sop.py lensflow <run>
#    ... aperçu D2 et validation → rendu complet → D3 BGM → sop.py montage <run> → sop.py deliver <run>
```

`sop.py setup` demande :

1. **Python** (l'interpréteur avec `faster-whisper`)
2. L'exécutable **ffmpeg**
3. L'**audio de référence** (10–30 s de voix propre)
4. Le dossier du skill **video-talkcraft** (optionnel)

Exemple non interactif :

```powershell
python sop.py setup --python <PYTHON_EXE> --ffmpeg <FFMPEG_EXE> --ref <REF_AUDIO> `
  --talkcraft-skill <TALK_CRAFT_DIR>
```

La configuration est écrite dans `config.json` (**ignoré par git**). Ne commitez pas vos chemins personnels, audio de référence ni BGM.

---

## Commandes

| Commande | Rôle |
|---|---|
| `sop.py setup` | Configuration interactive des chemins avec liens de téléchargement |
| `sop.py doctor` | Vérifie Python, ffmpeg, faster-whisper, Node.js, VoiceStudio, audio de référence, TTS, skill |
| `sop.py init "<sujet>"` | Crée un run générique pour tout contenu (sans benchmark) |
| `sop.py intel` / `new` / `benchmark` / `brief` | Préréglage revue de modèles : candidats, run, données réelles, résumé |
| `sop.py voice <run>` | TTS cloné + sous-titres faster-whisper |
| `sop.py lensflow <run>` | Candidats D1 (ignoré automatiquement sans bibliothèque) |
| `sop.py approve <run> d1\|d2\|d3` | Enregistre une validation humaine (D2 exige `--preview`) |
| `sop.py bgm <run> <chemin>` | Importe la BGM confirmée par l'utilisateur |
| `sop.py done <run> d2 --file <mp4>` | Enregistre la vidéo complète rendue |
| `sop.py montage <run>` | Mixage BGM sidechain ffmpeg + `timeline.otio` |
| `sop.py deliver <run>` | Empaquette `delivery/<run>/` avec manifest |
| `sop.py status [run]` | Affiche validations, artefacts et étape suivante |

---

## Validations humaines (imposées par le code)

| Validation | Règle |
|---|---|
| **D1** Médias | L'utilisateur choisit si des candidats existent ; saut autorisé sans bibliothèque |
| **D2** Premier plan | Exige un fichier d'aperçu approuvé par l'utilisateur avant le rendu complet |
| **D3** BGM | Exige un `bgm.mp3` confirmé par l'utilisateur avant le mixage |

---

## Pack de livraison

`delivery/<run>/` contient :

- `final_montage.mp4` — vidéo complète avec BGM mixée et atténuée sous la voix
- `talkcraft_output.mp4` — vidéo complète sans BGM
- `timeline.otio` — timeline éditable (pistes vidéo et audio)
- `talkcraft/` — projet source Remotion (sans `node_modules`)
- `voiceover.wav`, `subtitles.srt`, `script.txt`
- `trigger.json`, `first_shot.json`, `selected_shots.json`, `bgm.mp3`
- `benchmark.json` + `evidence/` (préréglage revue de modèles uniquement)
- `manifest.json` — liste des fichiers et tailles

---

## Documentation

- [Agent Guide (English)](docs/AGENT_GUIDE.en.md) — flux complet, configuration, pièges TTS, validations, dépannage
- [Guide de l'agent (简体中文)](docs/AGENT_GUIDE.zh-CN.md) — guide détaillé en chinois
- [Entrée du skill agent](skills/openvideomaker/SKILL.md)
- [Recherche technologique vidéo](docs/video-tech-research.md) — dépôts open source Remotion/vidéo et licences

---

## Licences

- Ce dépôt est publié sous [Licence MIT](LICENSE).
- Remotion a sa propre licence : gratuit pour les particuliers et les organisations de ≤3 employés ; au-delà, une Remotion Company License est requise.
- VoiceStudio est AGPL-3.0 ; video-shotcraft est Apache-2.0 ; GSAP est gratuit pour un usage commercial mais n'est pas OSI. Vérifiez chaque dépendance et ressource avant usage commercial.
- Ne clonez que des voix dont vous êtes propriétaire ou autorisé. Vérifiez les licences des BGM, polices, images et LUT.

---

## Contribuer

Les Issues et Pull Requests sont bienvenues. Ne commitez pas de chemins personnels, clés API, audio de référence ni médias privés.
