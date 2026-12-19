# StarCof OpenVideoMaker

[English](README.md) | [简体中文](README_CN.md) | [繁體中文](README_TW.md) | [日本語](README_JP.md) | [한국어](README_KO.md) | [Español](README_ES.md) | [Français](README_FR.md) | Русский | [Português](README_PT.md) | [Deutsch](README_DE.md)

**Управляемый ИИ-агентом конвейер производства видео без привязки к теме: превращает любую тему или сценарий в ~60-секундное видео с клонированным голосом, моушн-графикой Remotion, субтитрами, сведённой BGM и редактируемым пакетом поставки.**

StarCof OpenVideoMaker — универсальный SOP для кодинг-агентов (OpenCode, Claude Code, Codex и др.). Агент управляет детерминированным оркестратором `sop.py`: сценарий → клонирование голоса (VoiceStudio / OmniVoice) → субтитры faster-whisper → человеческие гейты D1/D2/D3 → моушн-графика на Remotion → сведение BGM через ffmpeg → редактируемый пакет.

Подходит для **любого контента**: научпоп, презентации продуктов, разбор новостей, туториалы, повествования... Включён **опциональный пресет обзора моделей**: он берёт реальные данные бенчмарка из free-model-radar и останавливается, если модели нет, вместо того чтобы выдумывать цифры.

**Никакой автопубликации.**

---

## Возможности

- **Любая тема, один SOP** — `sop.py init "<тема>"` создаёт run для любого контента; вы пишете сценарий и проходите те же гейты и рендер.
- **Опциональный пресет обзора моделей** — `intel → new → benchmark → brief` добавляет реальные данные из [free-model-radar](https://fm.ggball.top); если модели нет, конвейер останавливается, а не придумывает цифры.
- **Клонирование голоса, а не пресеты** — локальный [VoiceStudio / OmniVoice](https://github.com/debpalash/VoiceStudio) и собственный референсный аудиофайл пользователя; без него запуск отклоняется.
- **Редактируемый результат** — исходный проект Remotion, `subtitles.srt`, `voiceover.wav`, `timeline.otio` и `final_montage.mp4` с микшированной BGM.
- **Три человеческих гейта в коде** — выбор материалов D1, утверждение первого кадра D2 и утверждение BGM D3 проверяются в коде.
- **Интерактивная настройка** — `sop.py setup` спрашивает каждый локальный путь; при отсутствии выводит ссылку на скачивание.
- **Удобство для агентов** — вывод CLI ≤24 строк, логи в файлы, рекомендации по экономии токенов.
- **Многоязычная документация** — README на 10 языках и подробные руководства на китайском и английском.

---

## Пайплайн

```
# Универсальный (любая тема)
sop.py setup → doctor → sop.py init "<тема>" → сценарий → voice (клонирование + субтитры)
→ гейт D1 материалы → превью D2 первого кадра → рендер полного видео → утверждение D3 BGM
→ montage (sidechain-микс + OTIO) → deliver поставка

# Опциональный пресет обзора моделей
intel → пользователь выбирает модель → new → benchmark (реальные данные) → brief → далее как выше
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

# 5. Создать run (любая тема)
python sop.py init "Ваша тема или заголовок" --slug my-topic
#    или пресет обзора моделей:
#    python sop.py intel → python sop.py new <номер> → python sop.py benchmark <run> → python sop.py brief <run>

# 6. Написать state/runs/<run>/script.txt, затем:
python sop.py voice <run>
python sop.py lensflow <run>
#    ... превью и утверждение D2 → рендер полного видео → D3 BGM → sop.py montage <run> → sop.py deliver <run>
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
| `sop.py init "<тема>"` | Создать универсальный run для любого контента (без benchmark) |
| `sop.py intel` / `new` / `benchmark` / `brief` | Пресет обзора моделей: кандидаты, run, реальные данные, сводка |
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
- `trigger.json`, `first_shot.json`, `selected_shots.json`, `bgm.mp3`
- `benchmark.json` + `evidence/` (только в пресете обзора моделей)
- `manifest.json` — список файлов и размеры

---

## Документация

- [Agent Guide (English)](docs/AGENT_GUIDE.en.md) — полный процесс, настройка, нюансы TTS, гейты, решение проблем
- [Руководство агента (简体中文)](docs/AGENT_GUIDE.zh-CN.md) — подробное руководство на китайском
- [Точка входа skill](skills/openvideomaker/SKILL.md)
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
