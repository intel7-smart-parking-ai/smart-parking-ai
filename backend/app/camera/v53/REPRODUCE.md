# V53 복원 및 팀 포트폴리오 보관

기준 소스: `e26eb8e2a75fc1cdfd03818b5ff80c156ada20ea` (main, 2026-11-12).
복원 준비일: 2026-12-03. 코드는 Git, 실행 자료는 같은 저장소의 GitHub Release에 보관한다.

## 처음 실행하는 팀원

1. 저장소를 내려받고 이 폴더(`backend/app/camera/v53`)로 이동한다.
2. Python 3.13 가상환경을 만들고 `requirements-v53.txt`를 설치한다.
   검증 당시 정확한 버전은 `requirements-repro-win-py313.lock`에 있다.
3. 아래 명령으로 [V53 실행 자료 Release](https://github.com/intel7-smart-parking-ai/smart-parking-ai/releases/tag/v53-runtime-20261203)를
   내려받아 검사하고 복원한다. 별도 로그인이나 팀 드라이브 접근은 필요하지 않다.
   압축 다운로드 약 127.35MB, 전체 자료 압축 해제 약 138.03MB다.

```powershell
python restore_assets.py --download
python restore_assets.py --download --apply
python -m pytest test_restore_assets.py web_live/tests -q
.\run_windows.bat --start-camera
```

기본 명령은 검증만 한다. `--apply`가 있어야 파일을 쓴다. 기존 파일이나
`assets.local.json`이 다르면 중단한다. 삭제하거나 강제로 덮어쓰지 않는다.
현재 `assets.example.json`은 유지하며, 추가 예시는 `assets.restore.example.json`이다.
복원 위치는 기존 ignore 규칙이 적용되는 `models/`, `runtime/`, `ocr_models/`다.
인터넷 없는 PC에서는 Release의 `PARKON-V53-runtime-assets.zip`을 미리 받아
`python restore_assets.py C:\team-assets\PARKON-V53-runtime-assets.zip --apply`로 실행한다.
원본 `camera_v53_assets_20261110.zip`도 같은 방식으로 사용할 수 있다.

핵심 자료 19개에는 XML/BIN 6개, 라이선스 3개, ROI, 도면 기준 사진 2개,
A/B 도면 2개, 번호·빈칸·LED NPZ 5개가 포함된다. 기준 사진은 도면 정합에 필요하다.
백업의 `combo.py`, `pyproject.toml`, 원시 사진, 인쇄번호 표본 사진은 현재 웹 실행 코드에서
필수로 참조하지 않으므로 배포 자료에서 제외했다. 원본 백업에는 보존되어 있다.

## 환경별 설정

- `--calibration`: 기존 촬영 위치·조명과 일치하는 경우에만 보정 파일 5개도 복원한다.
  새 환경에서는 기본값으로 복원하고 화면에서 도면 위치와 빈칸 기준을 다시 검토한다.
- `--ocr --ocr-python C:\path\to\ocr-env\Scripts\python.exe`: 별도 환경에
  `requirements-ocr.txt`를 설치한 경우 선택 OCR 파일 2개도 복원한다.
  OCR 엔진 실행과 실제 인식 정확도는 이번 검증 범위에 포함되지 않는다.
- 옵션 변경 시 기존 `assets.local.json`은 자동 교체하지 않는다. 새 폴더에 복원하거나
  해당 설정을 수동으로 병합한다.
- `mock_fire_cars`는 현장 LED 차량 명단에 맞게 설정한다. 임의로 차량 번호를 지정하지 않았다.
- 수신 서버 연동은 `README.md`와 `DEMO_OPERATIONS.md`를 따른다.
  토큰은 사용자가 새로 발급하고 로컬 환경변수로 설정한다. 운영 DB를 복사하지 않는다.

## Git 보관과 공개 범위

일반 Git에는 소스·복원 스크립트·해시 명세·설정 예시·검증 기록을 보관한다.
2026-12-03 사용자가 팀원의 장기 재현·취업 포트폴리오 활용을 위해 실행 자료도
업로드하도록 요청하여 모델·도면·기준 사진·선택 OCR·보정 파일을 공개 Release로 제공한다.
이 자료는 누구나 내려받을 수 있다. 다운로드 URL, 압축 파일 크기와 SHA256은
`RESTORE_MANIFEST.json`에 고정되어 있고, 복원 전에 파일별 해시도 검사한다.
현재 `.gitignore`를 유지하고 `git add -f`로 실행 자료를 추가하지 않는다.

모델과 함께 있던 Apache 2.0 라이선스 3개를 그대로 보존한다. 이것만으로 팀 도면,
학습 데이터, 모든 모델 가중치의 공개 허락이 확인되는 것은 아니다. OCR 가중치의
출처·배포 조건 증빙은 원본 백업에 없었다. 사용자 업로드 요청이 제3자의 권리 허락을
대신하지는 않는다. 기존 라이선스를 보존하며 새 라이선스를 임의로 부여하지 않는다.

## 취업 포트폴리오에 활용하기

각 팀원은 자신의 담당 기능, 직접 작성한 코드/PR, 해결한 문제, 검증 근거를 기록한다.
다른 팀원의 작업을 개인 작업으로 표시하지 않고 공동 프로젝트임을 명시한다.
포트폴리오에는 공개 저장소와 Release 링크, 실행 화면, 시스템 구성, 본인 기여를 사용한다.
개인 키·계정 정보·실제 운영 DB·수집 기록은 보관하거나 공유하지 않는다.

권장 기록 항목: 프로젝트 기간 / 팀 구성 / 본인 역할 / 관련 PR·커밋 /
문제와 해결 과정 / 측정 조건·결과 / 재현 방법 / 알려진 한계.
채용 담당자에게 실행 자료를 전달할 경우 팀에서 허용한 자료와 범위인지 확인한다.

## 검증 범위

Windows / Python 3.13.17에서 기존 카메라 시험 296개와 78개 하위 시험이 통과했다.
실제 모델 3종, 번호/LED 자료, 도면 로딩과 기준 사진의 12칸/16칸 정합을 확인했다.
실물 카메라, 현장 LED, 서버 송신, 요금, 전체 Compose 통합, OCR 엔진은 별도 확인이 필요하다.
이전 검증 기록 `VALIDATION.json`은 현장 당시 기록이며 이번 시험 결과로 덮어쓰지 않았다.
