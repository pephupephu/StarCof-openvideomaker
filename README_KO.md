# StarCof OpenVideoMaker

<p align="center">
  <img src="assets/logo.jpg" alt="StarCof OpenVideoMaker" width="200" />
</p>

[English](README.md) | [简体中文](README_CN.md) | [繁體中文](README_TW.md) | [日本語](README_JP.md) | 한국어 | [Español](README_ES.md) | [Français](README_FR.md) | [Русский](README_RU.md) | [Português](README_PT.md) | [Deutsch](README_DE.md)

**주제 제한 없는 AI 에이전트 기반 영상 제작 파이프라인: 어떤 주제나 대본이든 약 60초 분량의 음성 복제·Remotion 모션 그래픽·자막 영상으로 만들고, BGM을 믹스해 편집 가능한 패키지로 납품합니다 — 대본, 소재, 생성 전에 사람 승인 게이트가 있습니다.**

StarCof OpenVideoMaker는 코딩 에이전트(OpenCode / Claude Code / Codex 등)를 위한 범용 영상 SOP입니다. 에이전트가 결정론적 오케스트레이터 `sop.py`를 통해 깊은 주제 사고 → 대본 → **S1 대본 승인** → 소재 수집(스크린샷 / yt-dlp / 사용자 업로드) → **A1 소재 승인** → 음성 복제(VoiceStudio / OmniVoice) → faster-whisper 자막 → D1/D2/D3 사람 승인 게이트 → Remotion 모션 그래픽 → ffmpeg BGM 믹스 → 편집 가능한 납품 패키지까지 실행합니다.

**어떤 콘텐츠든 가능** — 지식 해설, 제품 소개, 뉴스 해설, 튜토리얼, 스토리 낭독 등. **선택형 모델 리뷰 프리셋**도 포함되어 free-model-radar에서 실제 벤치마크 데이터를 가져오며, 없으면 숫자를 지어내지 않고 중단합니다.

**자동 게시는 절대 하지 않습니다.**

---

## 주요 특징

- **어떤 주제든 하나의 SOP로** — `sop.py init "<주제>"`로 작업을 만들고 대본을 쓰면 동일한 게이트와 렌더링 과정을 따릅니다.
- **사고 → 대본 승인 → 소재 승인 → 설계 → 생성** — S1(대본)과 A1(소재)이 코드로 강제됩니다: 사용자가 대본을 승인하기 전에는 음성 합성 불가, 소재 매니페스트를 승인하기 전에는 설계·렌더링 불가.
- **소재 워크플로 내장** — 웹 스크린샷, `sop.py fetch`(yt-dlp) 다운로드, 또는 `assets/inbox/`에 사용자 업로드; `sop.py assets`가 출처와 씬 매핑이 담긴 매니페스트를 생성합니다.
- **선택형 모델 리뷰 프리셋** — `intel → new → benchmark → brief`로 [free-model-radar](https://fm.ggball.top) 실측 데이터를 가져오며, 없으면 중단하고 절대 조작하지 않습니다.
- **프리셋 음색이 아닌 음성 복제** — 로컬 [VoiceStudio / OmniVoice](https://github.com/debpalash/VoiceStudio)와 사용자 본인의 참조 음성을 사용하며, 없으면 실행을 거부합니다.
- **편집 가능한 결과물** — Remotion 소스 프로젝트, `subtitles.srt`, `voiceover.wav`, `timeline.otio`, BGM이 믹스된 `final_montage.mp4`.
- **5단계 사람 승인 게이트를 코드로 강제** — S1 대본, A1 소재, D1 소재, D2 첫 숏, D3 BGM.
- **대화형 설정** — `sop.py setup`이 경로를 묻고, 없으면 다운로드 URL을 표시.
- **에이전트 친화적** — CLI 출력 ≤24줄, 긴 출력은 로그로, 토큰 절약 가이드 포함.
- **다국어 문서** — 10개 언어 README와 중/영문 상세 에이전트 가이드.

---

## 파이프라인

```
# 범용 (어떤 주제든)
sop.py setup → doctor → sop.py init "<주제>"
→ 깊이 생각 + 대본 작성 → 사용자가 대본 승인(S1)
→ 소재 수집(스크린샷 / yt-dlp / 사용자 업로드) → sop.py assets → 사용자가 소재 승인(A1)
→ 설계 + 음성 복제와 자막 → D1 소재 게이트 → D2 첫 숏 확인 → 전체 영상 렌더링
→ D3 BGM 확인 → montage(사이드체인 믹스 + OTIO) → deliver 납품

# 선택형 모델 리뷰 프리셋
intel → 사용자가 모델 선택 → new → benchmark(실측 데이터) → brief → 위와 동일
```

---

## 요구 사항

| 소프트웨어 | 용도 | 다운로드 |
|---|---|---|
| Windows 10/11 + PowerShell | 현재 스크립트는 Windows 기준 | — |
| Python 3.12 | `sop.py` 및 TTS 어댑터 실행 | https://www.python.org/downloads/ |
| Python 3.10+ + faster-whisper | 자막 | `python -m pip install faster-whisper` |
| ffmpeg / ffprobe | 길이 확인, 믹스, 프레임 추출 | https://ffmpeg.org/download.html |
| yt-dlp(선택) | 영상/음성 소재 다운로드 | https://github.com/yt-dlp/yt-dlp |
| Node.js 20+ / npm | Remotion 렌더링 | https://nodejs.org/ |
| VoiceStudio(OmniVoice Studio) | 로컬 음성 복제 TTS (`127.0.0.1:3900`) | https://github.com/debpalash/VoiceStudio |
| video-talkcraft | 모션 디자인 skill(선택, 권장) | https://github.com/Vincentwei1021/video-talkcraft |
| video-shotcraft | 숏 카드 124장 + demo(선택) | https://github.com/Vincentwei1021/video-shotcraft |

**하드웨어**: VRAM 8GB 이상(12GB 이상 권장), RAM 16GB 이상, 여유 디스크 30GB 이상(60GB 이상 권장).

**소재**: 10~30초의 깨끗하고 속도가 가공되지 않은, 본인 또는 허가받은 참조 음성. 상업적 이용 권리가 있는 BGM. 영상에 넣을 이미지/영상/음성(선택).

---

## 빠른 시작

```powershell
# 1. 클론
git clone https://github.com/pephupephu/StarCof-openvideomaker.git
cd StarCof-openvideomaker

# 2. 설정(대화형; 경로가 없으면 다운로드 URL 표시)
python sop.py setup

# 3. 선택한 Python으로 자막 의존성 설치
<python> -m pip install -r requirements.txt

# 4. VoiceStudio 실행 후 상태 점검
python sop.py doctor

# 5. 작업 생성(어떤 주제든)
python sop.py init "주제 또는 제목" --slug my-topic
#    또는 모델 리뷰 프리셋:
#    python sop.py intel → python sop.py new <번호> → python sop.py benchmark <run> → python sop.py brief <run>

# 6. state/runs/<run>/script.txt 작성 후 전체를 사용자에게 확인받고:
python sop.py approve <run> s1 --note "사용자가 대본 승인"

# 7. 소재 수집(스크린샷 / sop.py fetch <run> <url> / assets/inbox/에 업로드) 후:
python sop.py assets <run>
python sop.py approve <run> a1 --note "사용자가 소재 승인"

# 8. 음성 + 자막, 이어서 D1/D2/D3 게이트:
python sop.py voice <run>
python sop.py lensflow <run>
#    ... D2 첫 숏 미리보기와 확인 → 전체 영상 렌더링 → D3 BGM → sop.py montage <run> → sop.py deliver <run>
```

`sop.py setup` 질문 항목:

1. **Python** (`faster-whisper`를 설치할 인터프리터)
2. **ffmpeg** 실행 파일
3. **참조 음성**(10~30초 깨끗한 음성)
4. **yt-dlp** 실행 파일(선택, 소재 다운로드용)
5. **video-talkcraft** skill 디렉터리(선택)

비대화형 예시:

```powershell
python sop.py setup --python <PYTHON_EXE> --ffmpeg <FFMPEG_EXE> --ref <REF_AUDIO> `
  --yt-dlp <YTDLP_EXE> --talkcraft-skill <TALK_CRAFT_DIR>
```

설정은 `config.json`에 저장되며 **gitignore** 처리됩니다. 개인 경로, 참조 음성, BGM을 Git에 커밋하지 마세요.

---

## 명령어

| 명령 | 설명 |
|---|---|
| `sop.py setup` | 대화형 경로 설정, 누락 시 다운로드 URL 안내 |
| `sop.py doctor` | Python, ffmpeg, faster-whisper, yt-dlp, Node.js, VoiceStudio, 참조 음성, TTS, skill 확인 |
| `sop.py init "<주제>"` | 어떤 주제든 작업 생성(benchmark 불필요) |
| `sop.py intel` / `new` / `benchmark` / `brief` | 모델 리뷰 프리셋: 후보, run 생성, 실측 데이터, 요약 |
| `sop.py assets <run>` | `assets/`를 스캔해 `assets.json` 매니페스트 작성 |
| `sop.py fetch <run> <url>` | yt-dlp로 영상/음성을 `assets/downloads/`에 다운로드 |
| `sop.py voice <run>` | 음성 복제 TTS + faster-whisper 자막 (S1 승인 필요) |
| `sop.py lensflow <run>` | D1 소재 후보(소재 라이브러리 없으면 자동 스킵) |
| `sop.py approve <run> s1\|a1\|d1\|d2\|d3` | 사람 승인 기록(S1/A1은 `--note` 필수, D2는 `--preview` 필수) |
| `sop.py bgm <run> <경로>` | 사용자 확인 BGM 가져오기 |
| `sop.py done <run> d2 --file <mp4>` | 렌더링된 전체 영상 등록 |
| `sop.py montage <run>` | ffmpeg 사이드체인 BGM 믹스 + `timeline.otio` |
| `sop.py deliver <run>` | manifest 포함 `delivery/<run>/` 패키징 |
| `sop.py status [run]` | 게이트, 산출물, 다음 단계 확인 |

---

## 5단계 사람 승인 게이트(코드 강제)

| 게이트 | 규칙 |
|---|---|
| **S1** 대본 | `script.txt`는 사용자 승인(`--note`)이 필요하며, 승인 후 대본을 수정하면 재승인 전까지 `voice`가 실패합니다 |
| **A1** 소재 | `sop.py assets` 매니페스트는 사용자 승인(`--note`)이 필요하며, 소재가 바뀌면 A1이 pending으로 돌아갑니다. 코드만 쓰는 영상은 빈 매니페스트를 확인합니다 |
| **D1** 소재 | 후보가 있으면 사용자가 선택; 소재 라이브러리 없으면 자동 스킵 가능 |
| **D2** 첫 숏 | 사용자가 승인한 미리보기 파일이 없으면 전체 영상 렌더링 불가 |
| **D3** BGM | 사용자가 확인한 `bgm.mp3`가 없으면 믹스 불가 |

---

## 납품 패키지

`delivery/<run>/` 구성:

- `final_montage.mp4` — BGM 믹스(음성 아래에서 자동 덕킹)
- `talkcraft_output.mp4` — BGM 없는 전체 영상
- `timeline.otio` — 편집 가능한 타임라인(영상 + 오디오 트랙)
- `talkcraft/` — Remotion 소스 프로젝트(`node_modules` 제외)
- `voiceover.wav`, `subtitles.srt`, `script.txt`
- `assets.json`, `script_review.json`, `asset_review.json`, `assets/`(`sources.json` 포함)
- `trigger.json`, `first_shot.json`, `selected_shots.json`, `bgm.mp3`
- `benchmark.json` + `evidence/` (모델 리뷰 프리셋 한정)
- `manifest.json` — 파일 목록과 크기

---

## 문서

- [Agent Guide (English)](docs/AGENT_GUIDE.en.md)
- [Agent 使用指南(简体中文)](docs/AGENT_GUIDE.zh-CN.md)
- [Agent skill 진입점](skills/openvideomaker/SKILL.md)
- [영상 기술 조사](docs/video-tech-research.md)
- [비주얼 인스피레이션 카드](docs/visual-recipes.md) — awesome-opus5-5-videos에서 고른 모션 그래픽 아이디어 14선 (기법만 참고, 프롬프트는 복사하지 않음)
- [Remotion 컴포넌트 패턴](docs/remotion-patterns.md) — 바로 붙여 넣는 은은한 움직이는 배경판, 앰비언트 효과, 챕터 진행 막대, 상주 프레젠터 PIP
- 보이스오버 후처리 도구 — `tools/audio_rework.py`: 긴 무음 압축 + 속도 향상 + 라우드니스 정규화 + 타임라인 재매핑

---

## 라이선스 안내

- 이 저장소는 [MIT License](LICENSE)를 따릅니다.
- Remotion은 별도 라이선스: 개인 및 직원 3명 이하 조직은 무료, 그 이상은 Remotion Company License 필요.
- VoiceStudio는 AGPL-3.0, video-shotcraft는 Apache-2.0, GSAP는 상업적 무료이나 OSI 오픈소스는 아님. 상업적 사용 전 각 의존성과 소재 라이선스를 확인하세요.
- 음성 복제는 본인 또는 허가받은 음성만 사용하세요. BGM, 폰트, 이미지, LUT 권리도 확인하세요.

---

## 기여

Issue와 Pull Request를 환영합니다. 개인 경로, API 키, 참조 음성, 비공개 미디어를 커밋하지 마세요.
