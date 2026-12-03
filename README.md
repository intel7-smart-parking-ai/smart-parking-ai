# PARK:ON

### 카메라 관측에서 주차 안내·모의 결제까지 연결하는 AI 주차장 통합관제

PARK:ON은 **실물 모형 주차장 2곳과 가상 주차장 2곳, 총 156면**을 하나의 서버와 사용자·관리자 화면으로 연결한 6인 팀 프로젝트입니다. 카메라의 차량·번호 스티커·LED 관측을 주차 세션으로 관리하고, 같은 데이터를 웹 화면과 자연어 챗봇에 제공합니다.

**개발 기간** 2026.11.02–11.13 · **팀** 6명 · **형태** 교육·시연용 프로토타입

**보관·재현 정리** 2026.12.03 · **상태** 프로젝트 종료, 잔여 개선사항은 후속 과제로 관리

[실행하기](#빠른-실행) · [시스템 구성](#시스템-구성) · [문제 해결](#주요-문제와-해결) · [팀 기여](#팀과-기여) · [모델·실행 자료](https://github.com/intel7-smart-parking-ai/smart-parking-ai/releases/tag/v53-runtime-20261203)

> 실제 상용 주차장에 연결된 서비스가 아닙니다. 화재는 **빨간 LED 기반 모의 상황**, 결제는 **실제 금전 거래가 없는 모의 결제**입니다. 주차장 이름·시설·정책은 프로젝트 시나리오이며 실제 시설의 운영 정보를 보증하지 않습니다.

## 프로젝트가 해결한 문제

단순히 차량을 탐지하는 데서 끝나지 않고, 영상의 불확실한 관측을 사용자에게 일관된 주차 정보로 전달하는 데 집중했습니다.

- **카메라가 번호를 잠깐 놓쳐도** 입차 시각·요금·차량 세션이 불필요하게 초기화되지 않도록 처리합니다.
- **웹·관리자·챗봇이 같은 API를 조회**하여 빈자리·차량 위치·요금을 각자 추측하지 않도록 합니다.
- **실물과 가상 주차장이 같은 이벤트 규격**을 사용해, 하드웨어 없이도 서버와 화면의 흐름을 재현할 수 있습니다.

## 주요 기능

| 영역 | 구현 내용 |
| --- | --- |
| 카메라 V53 | Intel RealSense D435 2대, 주차칸 ROI 정합, 점유·스티커 색/번호 관측, LED 모의 경보, 재연결·도면 승인 관리 |
| 주차 상태·서버 | 관측 안정화, 입출차 세션, 같은 주차장 내 칸 이동 시 세션 유지, 이벤트 중복 방지·복구 |
| 사용자 웹 | 주차장·빈자리 조회, 내 차 찾기, 주차 지도, 요금 견적·모의 결제, 반응형 화면·PWA |
| 관리자 관제 | 점유·세션·입출차 이력, 경보 확인·해제, 결제·취소·매출 집계, 고객 문의 표시 |
| 챗봇 | 팀 API 기반 위치·요금·빈자리 답변, 비교·추천, 견적 확인 후 모의 결제, 다국어·음성 UI 연동 |
| 가상 주차장 | C/D 입출차 시뮬레이션, 충전·혼잡도 등 시연 데이터와 화면 |
| 재현 패키지 | 모델·도면·기준 사진·선택 OCR 다운로드, SHA-256 확인, 기존 파일을 보호하는 복원 스크립트 |

### 실물과 시뮬레이션 범위

| 주차장 | 유형 | 주차면 | 입력 |
| --- | --- | ---: | --- |
| A · 개발원 | 실물 모형 | 12 | 카메라 관측 |
| B · 부산역 | 실물 모형 | 16 | 카메라 관측 |
| C · 김해공항 | 가상 | 64 | 시뮬레이터 |
| D · 신세계백화점 | 가상 | 64 | 시뮬레이터 |
| **합계** | **실물 28 + 가상 128** | **156** | 공통 API |

면수 기준은 [현재 도면 정의](backend/app/simulation/mock_data.py)입니다. 실물 차량은 미니카의 두 자리 번호 스티커로 식별하며, 일반 도로 차량의 번호판 인식 성능을 의미하지 않습니다.

## 시스템 구성

```mermaid
flowchart LR
    CAM["D435 카메라 2대"] --> V53["V53 · OpenVINO / OpenCV"]
    V53 --> OBS["점유 · 번호 · LED 관측"]
    SIM["C/D 가상 주차장"] --> EVENTS["인증된 공통 이벤트 API"]
    OBS --> EVENTS
    EVENTS --> STATE["FastAPI · 관측 안정화 / 세션"]
    STATE --> DB[("SQLite · 이벤트 / 세션 / 결제")]
    STATE --> BILL["요금 / 모의 결제 / 경보"]
    STATE --> API["조회 API"]
    BILL --> API
    API --> WEB["React · 사용자 / 관리자"]
    API --> BOT["챗봇 · 읽기 도구 / 근거 검증"]
    LLM["OpenRouter · 선택 LLM"] <--> BOT
    BOT --> WEB
```

**AI는 관측을 보내고 서버가 상태를 확정합니다.** 번호가 불확실한 관측과 빈칸 확인을 구분하며, 확인되지 않은 칸을 확정 빈자리로 안내하지 않습니다. 챗봇도 주차요금을 임의 계산하지 않고 서버의 견적을 사용합니다.

| 계층 | 주요 기술 |
| --- | --- |
| 영상·추론 | Python 3.13, OpenVINO, OpenVINO Model API, OpenCV, NumPy, RealSense |
| 학습 모델·보조 자료 | YOLOX-S 스티커 탐지, MobileNetV3 점유/번호·색 분류, 번호·빈칸·LED NPZ, 선택 EasyOCR |
| API·상태 | Python 3.11, FastAPI, Pydantic, SQLite |
| 웹 | React 19, Vite 7, PWA, MapLibre GL |
| 챗봇 | LangChain, OpenRouter, 규칙·도구 기반 처리, 선택 Langfuse 모니터링 |
| 배포·협업 | Docker Compose, Nginx, GitHub PR, Jira, pytest, Node.js 테스트 |

세부 구현은 [통합 서버](backend/app/runtime.py), [카메라](backend/app/camera/v53/README.md), [챗봇](backend/app/chatbot/parking-chatbot/README.md)에서 확인할 수 있습니다.

## 주요 문제와 해결

| 문제 | 접근·결과 | 근거 |
| --- | --- | --- |
| 번호가 가려진 프레임에서 차량 상태가 흔들림 | A/B 실물 관측에서 이미 확정된 번호를 보존하고, 빈칸 확정·다른 번호의 안정 관측으로 상태 변경. 번호 가림→복원→출차를 현장 점검 | [PR #139](https://github.com/intel7-smart-parking-ai/smart-parking-ai/pull/139) |
| 무료 회차 중 0원 결제로 세션 요금이 고정됨 | 0원 견적의 결제를 `409 NO_PAYMENT_REQUIRED`로 거절해 미결제 상태를 유지 | [PR #151](https://github.com/intel7-smart-parking-ai/smart-parking-ai/pull/151) |
| 반복 문자열이 챗봇 정규식을 오래 점유함 | 중복 매칭 경로를 줄이고 판정 동등성·시간 제한 회귀 시험 추가. 같은 프로세스의 카메라 수신·조회가 함께 지연되는 원인을 다룸 | [PR #153](https://github.com/intel7-smart-parking-ai/smart-parking-ai/pull/153) |
| 새 PC에서 모델·도면 누락으로 실행 불가 | 실행 자료 26개를 Release로 분리하고, 압축·개별 파일 해시 확인 후 복원. 인증정보·DB·수집 기록은 제외 | [PR #155](https://github.com/intel7-smart-parking-ai/smart-parking-ai/pull/155) |

## 검증 결과와 범위

아래는 서로 다른 실행 환경과 시점의 결과입니다. **테스트 수는 인식 정확도가 아니며**, 과거 기록과 이번 재실행 결과를 구분했습니다.

| 검증 | 결과 | 기준 |
| --- | --- | --- |
| 백엔드 | 671 passed | 2026-11-12 팀 최종 점검 기록 |
| 프런트엔드 | 90 passed, 빌드 확인 | 2026-11-12 팀 최종 점검 기록 |
| 챗봇 | 992 passed / 114 skipped | 2026-11-12 팀 통합 기록. PR 작성자의 별도 환경 수치와 합산하지 않음 |
| 실물 연동 | 번호 가림·복원·출차, 칸 이동 시 세션 유지, LED 점등·소등 점검 | 2026-11-12 현장 기록 |
| 카메라 V53 | 296 passed + 하위 시험 78개 | 2026-12-03 Windows / Python 3.13.17 재실행 |
| 복원 기능 | 6 passed | 다운로드 크기·해시, 경로 이탈, 기존 파일 보호 등 |
| 실행 자료 | 모델 해시 6/6, 원본 백업 72/72 일치 | 공개 Release 다운로드·26개 자료 복원 확인 |

검증 기록: [11/12 최종 점검](docs/DAILY_2026-11-12.md) · [재현 패키지](backend/app/camera/v53/REPRODUCE.md) · [자료 명세](backend/app/camera/v53/RESTORE_MANIFEST.json).

### 알려진 한계와 후속 개선

- 조명·그림자·스티커 방향·카메라 위치에 영향을 받습니다. 새 환경에서는 도면과 빈칸 기준을 다시 검토해야 합니다.
- LED 모의 경보는 빨간 전선 등과 혼동할 수 있어 현장 배치 규칙과 추가 오탐 개선이 필요합니다.
- 새로운 환경의 실물 카메라·서버 전체 연동과 선택 OCR 엔진은 복원 시험만으로 검증되지 않습니다.
- 일부 자연어 표현과 모바일 음성·경보음의 기기별 확인, 장시간 연속 운영·확장성은 후속 범위입니다.
- 통합 상태 엔진은 단일 프로세스 운용을 전제로 합니다. 다중 워커·상용 서비스 운영을 검증한 프로젝트가 아닙니다.

## 팀과 기여

Jira 업무 기록과 [역할 문서](docs/ROLES.md)를 대조한 담당 영역입니다. 공동 학습·통합 작업을 특정 개인의 단독 성과로 표시하지 않습니다.

| 팀원 | 주요 담당 | 공동 작업 |
| --- | --- | --- |
| 김한별 · PM | 요구사항·API 계약, 일정·통합 조율, 모형 제작·발표·검증 관리 | 박해준과 점유 분류 데이터·모델 작업 |
| 박해준 | FastAPI·SQLite, 이벤트·입출차 세션, 번호 유지·칸 이동 | 김한별과 점유 분류, 카메라·화면 통합 검증 |
| 우지원 | 카메라 V53, 다중 카메라·ROI, 인식·송신·현장 점검 | 김채린과 번호·색 스티커 데이터·모델 작업 |
| 김채린 | 사용자 웹/PWA, 관리자 관제, 음성 UI, Docker 통합·배포 | 우지원과 스티커 모델, 서버·챗봇 화면 연결 |
| 윤명수 | 요금·견적·모의 결제·매출, 경보 API, 결과보고서 | 서정범과 LED 모의 상황 데이터·인식 작업 |
| 서정범 | 챗봇 v3.3, LLM·조회 도구·답변 검증, 다국어 대화 | 윤명수와 LED 모의 상황, 프런트 음성·카드 연동 |

작업은 Jira로 추적하고 기능 브랜치→PR→리뷰→병합으로 통합했습니다. AI 개발 도구를 활용했으며, 생성된 코드도 실행·테스트·리뷰 대상으로 관리했습니다. 개인 포트폴리오에는 담당 영역과 함께 본인이 기여한 PR·검증 기록을 연결하는 것을 권장합니다.

## 빠른 실행

### 1. 웹·서버·가상 주차장

Git, Python 3.11, Docker Compose가 필요합니다. 저장소 루트에서 실행합니다.

```powershell
git clone https://github.com/intel7-smart-parking-ai/smart-parking-ai.git
cd smart-parking-ai
python deployment/setup_local.py
docker compose up --build -d
```

설정 도구가 관리자 계정을 입력받고 로컬 인증 파일과 `.env`를 생성합니다. 기존 파일은 덮어쓰지 않습니다.

- 사용자 화면: <http://127.0.0.1/>
- 관리자 화면: <http://127.0.0.1/admin/>
- API 상태: <http://127.0.0.1/api/v1/health>

기본 설정은 `PARKING_MODE=demo`입니다. C/D 시뮬레이션과 기본 기능을 확인할 수 있고, 실물 A/B 관측에는 카메라 PC가 필요합니다. **기본 Compose 실행만으로 외부 LLM이 켜지지는 않습니다.**

### 2. 카메라·모델 복원

카메라 PC는 Python 3.13 환경을 별도로 사용합니다.

```powershell
cd backend/app/camera/v53
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-repro-win-py313.lock
.\.venv\Scripts\python.exe restore_assets.py --download --apply
.\run_windows.bat --start-camera
```

실행 자료는 [Release](https://github.com/intel7-smart-parking-ai/smart-parking-ai/releases/tag/v53-runtime-20261203)에서 내려받습니다. 서버 연결, 도면 승인, 선택 OCR·보정 자료는 [복원 안내](backend/app/camera/v53/REPRODUCE.md)와 [카메라 운영 안내](backend/app/camera/v53/README.md)를 따릅니다.

### 3. 외부 LLM 연결·개발 실행

외부 LLM을 사용하려면 본인의 OpenRouter 키와 별도 챗봇 이미지가 필요합니다. [챗봇 실행 안내](backend/app/chatbot/parking-chatbot/docs/agent_runbook.md)를 따르세요. 키 없이도 기본 규칙·API 경로를 확인할 수 있습니다.

Docker 없이 개발하려면 [개발환경 설정](docs/SETUP.md)과 [통합 실행 조건](docs/CHAERIN_IMPLEMENTATION_AUDIT.md#실행)을 함께 확인하세요. 토큰 없는 기본 `mock` 실행은 전체 통합 데모와 다릅니다.

## 저장소 안내

```text
backend/app/
├── runtime.py          # 공통 이벤트·상태·서비스 연결
├── camera/v53/         # 현재 카메라 실행·복원
├── database/           # 공용 세션·DB
├── billing/            # 요금·모의 결제·매출
├── alerts/             # 모의 경보
├── chatbot/            # 챗봇·팀 API 연결
└── simulation/         # 가상 주차장
frontend/               # 사용자·관리자 React 앱
deployment/             # 로컬 인증·배포 설정
tests/                  # 서버 회귀 시험
docs/                   # 결정·검증·운영 기록
compose.yaml            # api / web / admin-auth
```

**문서 읽는 순서:** 이 README → [재현 안내](backend/app/camera/v53/REPRODUCE.md) → [검증·작성 근거](docs/PORTFOLIO_EVIDENCE.md) → 담당 모듈 문서. 초기 아키텍처·일정 문서는 과거 계획이므로 현재 구현 상태와 구분하세요.

## 자료와 보안

소스는 Git으로, 모델·도면·기준 사진·선택 OCR은 Release로 제공합니다. `.env`, API 키·토큰·관리자 인증 파일, 실제 DB와 수집 기록은 공유하지 않습니다. 동봉 모델 라이선스는 유지하며, 공개 다운로드 가능 여부와 제3자 자료의 재사용 권리는 별개입니다. 자세한 출처·확인 범위는 [재현 안내](backend/app/camera/v53/REPRODUCE.md#git-보관과-공개-범위)를 확인하세요.
