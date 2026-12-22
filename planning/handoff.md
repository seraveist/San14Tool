# San14Tool 새 채팅 인수인계

2026-12-22 · [서비스](https://seraveist.github.io/San14Tool/) · [저장소](https://github.com/seraveist/San14Tool) · [첫 통합 배포 검사](https://github.com/seraveist/San14Tool/actions/runs/51057576260)

## 이어받을 위치

작업 폴더에서 **San14Tool**을 열고 `main` 상태와 미커밋 변경을 확인한다. 기존 SAN14-Simcity의 연구 브랜치와 SAN14-Affinity 구판 폴더는 이전 작업을 보존한 자료다. 두 저장소의 기존 명령으로 통합본을 덮어쓰지 않는다.

> San14Tool 작업을 이어가자. 로컬 변경을 보존하고 README.md, planning/handoff.md, planning/ui-ux-review.md, planning/operations.md를 읽어줘. UI는 Affinity 21판 기준으로 맞추고 편성실과 심시티 지도는 독립 기능으로 유지해줘. 두 계산 로직은 그대로 두고 요청한 부분만 수정한 뒤 실제 게시 경로에서 저장 복원과 모바일 동작을 재검수해줘.

## 확정 사항

- 기존 계산의 기준점은 Affinity `353a45c`, Simcity `ff4b7a4`다. 통합 저장소 최초 소스 반영은 `931949f`다. 지도 문서의 과거 해시·브랜치와 개별 게시 경로는 당시 기록이다.
- 사용자 결정으로 **장수·진형·개성을 지도로 전송하지 않는다.** 초기 통합 검토의 5단계 중 UI 통일만 적용했다. 편성실과 지도는 각각 기존 저장 키를 유지하고 데이터와 계산이 분리돼 있다.
- 편성실의 [화면 원칙](../apps/affinity/DESIGN.md)과 통합 [디자인 기준](../DESIGN.md)을 따른다. 수정한 통합 결과는 저장소 루트에서 빌드한다. 원본 도구 폴더를 바로 열면 공통 메뉴가 없는 독립판이 열린다.
- 원격의 Affinity 21판을 바탕으로 했으며 구판의 미커밋 수정과 동료 찾기 시안은 별도 로컬 백업에 남겼다. Simcity의 직전 인수인계 문서 5개는 이 저장소에 포함했다. 이 PC에서 두 작업본의 백업은 상위 작업 폴더의 `outputs/San14Tool-review-20261222/`에 있다.

## UI 후속 작업

[화면 점검표](ui-ux-review.md)의 여섯 과제를 순서대로 반영했다. 모바일 타일 편집, 좌표와 키보드 탐색, 시나리오별 백업, 확대와 긴 이름, 검색과 복원 성능, 공통 스타일을 다뤘다. 변경 후 `scripts/verify-engines.mjs`와 양쪽 테스트, 빌드, `scripts/test-site.py`를 실행한다. 성능은 `--perf`로 따로 측정한다.

## 남은 확인

iOS Safari와 Android Chrome 실기기의 주소 표시줄·키보드·회전, VoiceOver와 TalkBack의 실제 발화는 아직 확인해야 한다. [UI·UX 검수 결과](ui-ux-review.md)에 재현 순서를 적었다. 관측 연구는 [지도 검증 문서](../apps/simcity/planning/verification.md)에서 이어간다. 하비 → 우이 시설 건설 전과 하비 → 해서항 대하 (192,94)는 옛 사진의 부대 조건을 모르는 두 TODO다. 도시별 보정을 넣지 않는다. 건설 지도에서는 이동 칸 수와 통과 타일을 우선한다.

[운영 문서](operations.md)의 경로를 기준으로 검사한다. 로컬 원본 자료가 있으면 지도 120개 중 118개 통과, 실패 0개, 기존 미확정 2개다. 공개 환경에서는 이 중 개인 자료 검사 2개가 추가로 생략된다. 편성실은 24개 모두 통과해야 한다.
