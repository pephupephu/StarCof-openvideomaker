# StarCof OpenVideoMaker

[English](README.md) | [简体中文](README_CN.md) | [繁體中文](README_TW.md) | [日本語](README_JP.md) | 한국어 | [Español](README_ES.md) | [Français](README_FR.md) | [Русский](README_RU.md) | [Português](README_PT.md) | [Deutsch](README_DE.md)

**새로 공개된 AI 모델을 약 60초 분량의 음성 복제·실측 데이터 기반 리뷰 영상으로 만들어 주는 AI 에이전트 파이프라인.**

StarCof OpenVideoMaker는 "모델 리뷰 즉응 SOP v2.1"을 위한 도구입니다. 파일을 읽고 쓰며 명령을 실행할 수 있는 코딩 에이전트(OpenCode / Claude Code / Codex 등)가 결정론적 오케스트레이터 `sop.py`를 통해 정보 수집 → 실측 데이터 조회 → 대본 작성 → 음성 복제 TTS → 자막 생성 → Remotion 모션 그래픽 → BGM 믹스 → 편집 가능한 영상 패키지 납품까지 수행합니다.

**자동 게시는 절대 하지 않으며, 실측 수치를 조작하지 않습니다.**

---

## 주요 특징

- **실제 데이터만 사용** — 벤치마크는 [free-model-radar](https://fm.ggball.top)(`/api/results`, `/api/trends`)에서 가져오며, 모델이 없으면 숫자를 지어내지 않고 중단합니다.
- **프리셋 음색이 아닌 음성 복제** — 로컬 [VoiceStudio / OmniVoice](https://github.com/debpalash/VoiceStudio)와 사용자 본인의 참조 음성을 사용하며, 참조 음성이 없으면 실행을 거부합니다.
- **편집 가능한 결과물** — Remotion 소스 프로젝트, `subtitles.srt`, `voiceover.wav`, `timeline.otio`, BGM이 믹스된 `final_montage.mp4`.
- **3단계 사람 승인 게이트** — D1 소재, D2 첫 숏, D3 BGM을 코드에서 강제 확인합니다.
- **대화형 설정** — `sop.py setup`이 로컬 경로를 하나씩 묻고, 경로가 없으면 다운로드 URL을 안내합니다.
- **에이전트 친화적** — CLI 출력 ≤24줄, 긴 출력은 로그로 저장, 토큰 절약 가이드 포함.
- **다국어 문서** — 10개 언어 README와 중/영문 상세 에이전트 가이드.

---

## 파이프라인

```
sop.py setup → doctor → intel → 사용자 모델 선택 → benchmark → brief
→ 대본 작성 → voice(음성 복제+자막) → D1 소재 게이트
→ D2 첫 숏 확인 → 전체 영상 렌더링 → D3 BGM 확인
→ montage(사이드체인 믹스 + OTIO) → deliver 납품
```

---

## 요구 사항

| 소프트웨어 | 용도 | 다운로드 |
|---|---|---|
| Windows 10/11 + PowerShell | 현재 스크립트는 Windows 기준 | — |
| Python 3.12 | `sop.py` 및 TTS 어댑터 실행 | https://www.python.org/downloads/ |
| Python 3.10+ + faster-whisper | 자막 | `python -m pip install faster-whisper` |
| ffmpeg / ffprobe | 길이 확인, 믹스, 프레임 추출 | https://ffmpeg.org/download.html |
| Node.js 20+ / npm | Remotion 렌더링 | https://nodejs.org/ |
| VoiceStudio(OmniVoice Studio) | 로컬 음성 복제 TTS (`127.0.0.1:3900`) | https://github.com/debpalash/VoiceStudio |
| video-talkcraft | 모션 디자인 skill(선택, 권장) | https://github.com/Vincentwei1021/video-talkcraft |
| video-shotcraft | 숏 카드 124장 + demo(선택) | https://github.com/Vincentwei1021/video-shotcraft |

**하드웨어**: OmniVoice용 VRAM 8GB 이상(12GB 이상 권장), RAM 16GB 이상, 여유 디스크 30GB 이상(60GB 이상 권장).

**소재**: 10~30초의 깨끗하고 속도가 가공되지 않은, 본인 또는 허가받은 참조 음성. 상업적 이용 권리가 있는 BGM.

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
```

`sop.py setup` 질문 항목:

1. **Python** (`faster-whisper`를 설치할 인터프리터)
2. **ffmpeg** 실행 파일
3. **참조 음성**(10~30초 깨끗한 음성)
4. **video-talkcraft** skill 디렉터리(선택)

비대화형 예시:

```powershell
python sop.py setup --python <PYTHON_EXE> --ffmpeg <FFMPEG_EXE> --ref <REF_AUDIO> `
  --talkcraft-skill <TALK_CRAFT_DIR>
```

설정은 `config.json`에 저장되며 **gitignore** 처리됩니다. 개인 경로, 참조 음성, BGM을 Git에 커밋하지 마세요.

---

## 명령어

| 명령 | 설명 |
|---|---|
| `sop.py setup` | 대화형 경로 설정, 누락 시 다운로드 URL 안내 |
| `sop.py doctor` | Python, ffmpeg, faster-whisper, Node.js, VoiceStudio, 참조 음성, TTS, skill 확인 |
| `sop.py intel` | 신모델 후보 최대 10개 표시(AIHOT + HuggingFace) |
| `sop.py new <번호>` | 후보로 run 생성 |
| `sop.py radar [키워드]` | free-model-radar 모델 검색 |
| `sop.py benchmark <run>` | 실측 데이터 + 원본 증거 수집 |
| `sop.py brief <run>` | 대본 작성용 요약 데이터 출력 |
| `sop.py voice <run>` | 음성 복제 TTS + faster-whisper 자막 |
| `sop.py lensflow <run>` | D1 소재 후보(소재 라이브러리 없으면 자동 스킵) |
| `sop.py approve <run> d1\|d2\|d3` | 사람 승인 기록(D2는 `--preview` 필수) |
| `sop.py bgm <run> <경로>` | 사용자 확인 BGM 가져오기 |
| `sop.py done <run> d2 --file <mp4>` | 렌더링된 전체 영상 등록 |
| `sop.py montage <run>` | ffmpeg 사이드체인 BGM 믹스 + `timeline.otio` |
| `sop.py deliver <run>` | manifest 포함 `delivery/<run>/` 패키징 |
| `sop.py status [run]` | 게이트, 산출물, 다음 단계 확인 |

---

## 3단계 사람 승인 게이트(코드 강제)

| 게이트 | 규칙 |
|---|---|
| **D1** 소재 | 후보가 있으면 사용자가 선택; 소재 라이브러리 없으면 자동 스킵 가능 |
| **D2** 첫 숏 | 사용자가 승인한 미리보기 파일이 없으면 전체 영상 렌더링 불가 |
| **D3** BGM | 사용자가 확인한 `bgm.mp3`가 없으면 믹스 불가 |

---

## 납품 패키지

`delivery/<run>/` 구성:

- `final_montage.mp4` — BGM 믹스 완료(음성 구간에서 자동 더킹)
- `talkcraft_output.mp4` — BGM 없는 전체 영상
- `timeline.otio` — 편집 가능한 타임라인(비디오 + 오디오 트랙)
- `talkcraft/` — Remotion 소스 프로젝트(`node_modules` 제외)
- `voiceover.wav`, `subtitles.srt`, `script.txt`
- `benchmark.json` + `evidence/`, `trigger.json`, `first_shot.json`, `selected_shots.json`, `bgm.mp3`
- `manifest.json` — 파일 목록과 크기

---

## 문서

- [Agent Guide (English)](docs/AGENT_GUIDE.en.md) — 전체 워크플로, 설정, TTS 주의점, 게이트, 문제 해결
- [Agent 使用指南(简体中文)](docs/AGENT_GUIDE.zh-CN.md) — 중국어 상세 가이드
- [Agent skill 진입점](skills/model-review-agent/SKILL.md)
- [영상 기술 조사](docs/video-tech-research.md) — Remotion / 영상 오픈소스 조사

---

## 라이선스 안내

- 이 저장소는 [MIT License](LICENSE)를 따릅니다.
- Remotion은 별도 라이선스: 개인 및 직원 3명 이하 조직은 무료, 그 이상은 Remotion Company License 필요.
- VoiceStudio는 AGPL-3.0, video-shotcraft는 Apache-2.0, GSAP는 상업적 무료이나 OSI 오픈소스는 아님. 상업적 사용 전 각 의존성과 소재 라이선스를 확인하세요.
- 음성 복제는 본인 또는 허가받은 음성만 사용하세요. BGM, 폰트, 이미지, LUT 권리도 확인하세요.

---

## 기여

Issue와 Pull Request를 환영합니다. 개인 경로, API 키, 참조 음성, 비공개 미디어를 커밋하지 마세요.
