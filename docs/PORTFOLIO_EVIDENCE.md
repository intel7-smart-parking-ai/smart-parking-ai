# 포트폴리오 README 작성 근거

정리일: 2026-12-03. 사용자 확인으로 프로젝트는 종료되었으며, 미구현·미검증 항목은 후속 개선으로 분리한다. 이 문서는 새로운 성능 시험 보고서가 아니라 README의 주장과 근거를 연결하는 안내다.

## 확인한 자료

- 현재 Git main: `ed090fa7dbfdd24ca846b5ed4646cab40a35838b` (V53 복원 PR #155 포함)
- Jira KAN 프로젝트: 154개 티켓의 상태·설명·담당 범위를 확인. 담당자 표시는 실제 기여 전체의 정량 평가가 아니다.
- [11/12 일일 보고](DAILY_2026-11-12.md), [역할](ROLES.md), [시연 규칙](DEMO_RULES.md)
- [통합 서버](../backend/app/runtime.py), [도면 정의](../backend/app/simulation/mock_data.py), [Compose](../compose.yaml)
- [챗봇 현재 README](../backend/app/chatbot/parking-chatbot/README.md), [LLM 실행 절차](../backend/app/chatbot/parking-chatbot/docs/agent_runbook.md)
- [V53 복원 안내](../backend/app/camera/v53/REPRODUCE.md)와 공개 Release

Jira의 내부 주소·계정 정보·비공개 운영값은 옮기지 않았다. 아래 티켓 번호는 팀 내부 추적용이며, 공개 독자는 GitHub 문서와 PR로 내용을 확인할 수 있다.

## 핵심 주장과 근거

| README 내용 | 확인 근거 | 해석 범위 |
| --- | --- | --- |
| 4개 주차장·156면 | `simulation/mock_data.py` LAYOUT, KAN-158 | 실물 A 12/B 16, 가상 C 64/D 64. 156면 전체가 카메라 실측은 아님 |
| 번호 미인식 중 확정 번호 유지 | KAN-113·124, [PR #139](https://github.com/intel7-smart-parking-ai/smart-parking-ai/pull/139), 일일 보고 | A/B 실물 관측. 가림 중 번호를 새로 인식했다는 뜻이 아님 |
| 무료 회차 0원 결제 방지 | KAN-114·132, [PR #151](https://github.com/intel7-smart-parking-ai/smart-parking-ai/pull/151) | 서버 견적·모의 결제, 실결제/PG 아님 |
| 정규식 지연 수정 | KAN-151, [PR #153](https://github.com/intel7-smart-parking-ai/smart-parking-ai/pull/153) | 특정 반복 입력 경로. 서비스 전체 SLA로 일반화하지 않음 |
| 모바일·음성 UI | KAN-116~118·128~131·150, [PR #152](https://github.com/intel7-smart-parking-ai/smart-parking-ai/pull/152) | 브라우저·기기별 지원 차이. 모든 언어·기기 시험 완료로 표현하지 않음 |
| 팀별 담당 | ROLES.md, KAN-56·57·58 및 기능별 티켓 | 원래 공동 모델 담당과 후속 개인 구현을 구분 |
| 모델·도면 복원 | [PR #155](https://github.com/intel7-smart-parking-ai/smart-parking-ai/pull/155) | 26개 자료의 공개 다운로드·해시·복원 및 기준 사진 정합 |

## 수치의 기준

README의 백엔드 671 / 프런트 90 / 챗봇 992 passed·114 skipped는 2026-11-12 팀 통합 기록이다. 이번 README 편집에서 해당 묶음을 새로 실행한 수치가 아니다.

PR #153 본문에는 작성자의 다른 시험 환경에서 1106개 통과 및 3개 건너뜀 기록도 있다. 실행 명령·환경이 다르므로 기존 통합 기록을 대체하거나 합산하지 않았다. 최신 카메라 재현 시험 296개와 복원 시험 6개는 2026-12-03 별도 수행 결과이며, 현장 당시 카메라 294개 기록과 구분했다.

정답 대비 차량/번호/LED 인식 정확도, 일반 도로 영상 성능, 상용 서비스 처리량은 이번에 재검증하지 않았다. Jira 결과보고서 항목에 있는 가상 주차장 조회 지연·누적 이벤트·예측 오차도 원 측정 조건을 재구성하지 못해 README 대표 성과로 사용하지 않았다.

## 종료와 후속 과제

Jira의 `완료` 상태만으로 구현·기기 검증·현장 성공을 모두 단정하지 않는다. 오래된 설명의 미확인 항목은 공개 README에 완료 성과로 쓰지 않았다.

- 조명·그림자·스티커 방향·붉은 전선 오경보의 강건성 개선
- 일부 자연어·외국어 질의 및 긴 TTS 답변 처리
- 소리·알림 배지 등 실제 기기 검증과 최종 산출물 증빙
- 부하 도구 정리, 미사용 코드, 관리자 추가 기능
- 실제 인증서 재발급 등 증빙이 없는 보안 작업의 후속 확인

인증정보나 내부 운영 주소는 공개 자료로 옮기지 않는다. Jira 이슈는 원래 설명·담당·이력을 보존하면서 종료 분류와 근거를 덧붙인다. 후속 과제를 완료/취소로 바꾸지 않는다.

## 변경 정책

README와 이 근거 문서만 수정하며 실행 코드는 변경하지 않는다. 작업 브랜치에서 PR로 제출하고 main 직접 병합은 하지 않는다. 과거 계획·결정·일일 보고는 당시 기록으로 남겨 현재 README와 구분한다.
