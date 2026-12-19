# StarCof OpenVideoMaker

[English](README.md) | [简体中文](README_CN.md) | [繁體中文](README_TW.md) | [日本語](README_JP.md) | [한국어](README_KO.md) | [Español](README_ES.md) | [Français](README_FR.md) | Русский | [Português](README_PT.md) | [Deutsch](README_DE.md)

**Управляемый ИИ-агентом конвейер, превращающий недавно выпущенную модель в ~60-секундное обзорное видео с клонированным голосом и реальными данными бенчмарка — с редактируемым проектом Remotion и полным пакетом поставки.**

StarCof OpenVideoMaker создан для сценария «Model Review Fast-Response SOP v2.1». Кодинг-агент (OpenCode, Claude Code, Codex и др.) управляет детерминированным оркестратором `sop.py`: сбор информации → получение реальных данных → написание сценария → клонирование голоса → субтитры → моушн-графика на Remotion → микширование BGM → упаковка редактируемого видео-пакета.

**Автопубликация запрещена, выдумывание данных бенчмарка запрещено.**

---

## Возможности

- **Только реальные данные** — метрики берутся из [free-model-radar](https://fm.ggball.top) (`/api/results`, `/api/trends`); если модели нет, конвейер останавливается, а не придумывает цифры.
- **Клонирование голоса, а не пресеты** — локальный [VoiceStudio / OmniVoice](https://github.com/debpalash/VoiceStudio) и собственный референсный аудиофайл пользователя; без него запуск отклоняется.
- **Редактируемый результат** — исходный проект Remotion, `subtitles.srt`, `voiceover.wav`, `timeline.otio` и `final_montage.mp4` с микшированной BGM.
- **Три человеческих гейта** — выбор материалов D1, утверждение первого кадра D2 и утверждение BGM D3 проверяются в коде.
- **Интерактивная настройка** — `sop.py setup` спрашивает каждый локальный путь; при отсутствии выводит ссылку на скачивание.
- **Удобство для агентов** — вывод CLI ≤24 строк, логи в файлы, рекомендации по экономии токенов.
- **Многоязычная документация** — README на 10 языках и подробные руководства на китайском и английском.

---

## Пайплайн

```
sop.py setup → doctor → intel → пользователь выбирает модель → benchmark → brief
→ сценарий → voice (клонирование + субтитры) → гейт D1 материалы
→ превью D2 первого кадра → рендер полного видео → утверждение D3 BGM
→ montage (sidechain-микс + OTIO) → deliver поставка
```

---

## Требования

| ПО | Назначение | Скачать |
|---|---|---|
| Windows 10/11 + PowerShell | Текущие скрипты рассчитаны на Windows | — |
| Python 3.12 | Запуск `sop.py` и TTS-адаптера | https://www.python.org/downloads/ |
| Python 3.10+ + faster-whisper | Субтитры | `python -m pip install faster-whisper` |
| ffmpeg / ffprobe | Длительность, микширование, кадры | https://ffmpeg.org/download.html |
| Node.js 20+ / npm | Рендер Remotion | https://nodejs.org/ |
| VoiceStudio (OmniVoice Studio) | Локальный TTS-клон на `127.0.0.1:3900` | https://github.com/debpalash/VoiceStudio |
| video-talkcraft | Skill по моушн-дизайну (опционально, рекомендуется) | https://github.com/Vincentwei1021/video-talkcraft |
| video-shotcraft | 124 карточки кадров + демо (опционально) | https://github.com/Vincentwei1021/video-shotcraft |

**Железо**: GPU с 8 ГБ+ VRAM (рекомендуется 12 ГБ+) для OmniVoice; ОЗУ 16 ГБ+; 30 ГБ+ свободного места (рекомендуется 60 ГБ+).

**Материалы**: чистый референсный голос 10–30 с без ускорения, на который у вас есть права; BGM с правами на использование.

---

## Быстрый старт

```powershell
# 1. Клонировать
git clone https://github.com/pephupephu/StarCof-openvideomaker.git
cd StarCof-openvideomaker

# 2. Настроить (интерактивно; для отсутствующих путей выводится ссылка)
python sop.py setup

# 3. Установить зависимость для субтитров выбранным Python
<python> -m pip install -r requirements.txt

# 4. Запустить VoiceStudio и проверить
python sop.py doctor
```

`sop.py setup` спрашивает:

1. **Python** (интерпретатор с `faster-whisper`)
2. Исполняемый файл **ffmpeg**
3. **Референсное аудио** (10–30 с чистого голоса)
4. Каталог skill **video-talkcraft** (опционально)

Неинтерактивный пример:

```powershell
python sop.py setup --python <PYTHON_EXE> --ffmpeg <FFMPEG_EXE> --ref <REF_AUDIO> `
  --talkcraft-skill <TALK_CRAFT_DIR>
```

Настройки сохраняются в `config.json` (**в gitignore**). Не коммитьте личные пути, референсное аудио и BGM.

---

## Команды

| Команда | Назначение |
|---|---|
| `sop.py setup` | Интерактивная настройка путей со ссылками на скачивание |
| `sop.py doctor` | Проверка Python, ffmpeg, faster-whisper, Node.js, VoiceStudio, аудио, TTS, skill |
| `sop.py intel` | Список ≤10 кандидатов (AIHOT + HuggingFace) |
| `sop.py new <номер>` | Создать run из кандидата |
| `sop.py radar [слово]` | Поиск по каталогу free-model-radar |
| `sop.py benchmark <run>` | Получить реальные данные и исходные доказательства |
| `sop.py brief <run>` | Компактная сводка для сценария |
| `sop.py voice <run>` | Клонированный TTS + субтитры faster-whisper |
| `sop.py lensflow <run>` | Кандидаты D1 (автопропуск без библиотеки материалов) |
| `sop.py approve <run> d1\|d2\|d3` | Зафиксировать подтверждение человека (D2 требует `--preview`) |
| `sop.py bgm <run> <путь>` | Импорт подтверждённой BGM |
| `sop.py done <run> d2 --file <mp4>` | Зарегистрировать готовое видео |
| `sop.py montage <run>` | Sidechain-микс BGM через ffmpeg + `timeline.otio` |
| `sop.py deliver <run>` | Упаковка `delivery/<run>/` с manifest |
| `sop.py status [run]` | Гейты, артефакты, следующий шаг |

---

## Человеческие гейты (в коде)

| Гейт | Правило |
|---|---|
| **D1** Материалы | При наличии кандидатов выбирает пользователь; без библиотеки — автопропуск |
| **D2** Первый кадр | Нужен утверждённый пользователем файл превью до рендера всего видео |
| **D3** BGM | Нужен подтверждённый `bgm.mp3` до микширования |

---

## Пакет поставки

`delivery/<run>/` содержит:

- `final_montage.mp4` — полное видео с BGM (автоматическое приглушение под голосом)
- `talkcraft_output.mp4` — полное видео без BGM
- `timeline.otio` — редактируемая таймлиния (видео + аудио дорожки)
- `talkcraft/` — исходный проект Remotion (без `node_modules`)
- `voiceover.wav`, `subtitles.srt`, `script.txt`
- `benchmark.json` + `evidence/`, `trigger.json`, `first_shot.json`, `selected_shots.json`, `bgm.mp3`
- `manifest.json` — список файлов и размеры

---

## Документация

- [Agent Guide (English)](docs/AGENT_GUIDE.en.md) — полный процесс, настройка, нюансы TTS, гейты, решение проблем
- [Руководство агента (简体中文)](docs/AGENT_GUIDE.zh-CN.md) — подробное руководство на китайском
- [Точка входа skill](skills/model-review-agent/SKILL.md)
- [Исследование видео-технологий](docs/video-tech-research.md) — обзор open-source репозиториев Remotion/видео и лицензий

---

## Лицензии

- Репозиторий распространяется по [MIT License](LICENSE).
- У Remotion своя лицензия: бесплатно для частных лиц и организаций ≤3 сотрудников; крупным организациям нужна Remotion Company License.
- VoiceStudio — AGPL-3.0; video-shotcraft — Apache-2.0; GSAP бесплатен для коммерческого использования, но не OSI. Проверяйте лицензии каждой зависимости и материала перед коммерческим использованием.
- Клонируйте только свой голос или голос с разрешения владельца. Проверяйте права на BGM, шрифты, изображения и LUT.

---

## Участие

Issues и Pull Requests приветствуются. Не коммитьте личные пути, API-ключи, референсное аудио и приватные материалы.
