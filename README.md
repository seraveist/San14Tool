# San14Tool

[삼국지14 CE 도구함 열기](https://seraveist.github.io/San14Tool/) · [편성실](https://seraveist.github.io/San14Tool/affinity/) · [장수 정보](https://seraveist.github.io/San14Tool/affinity/#dex) · [건설 지도](https://seraveist.github.io/San14Tool/simcity/)

삼국지14 CE의 편성실과 건설 지도를 한곳에 모았다. 게임 연결 없이 브라우저에서 사용할 수 있다.

- **장수 찾기**에서 장수 1,000명을 이름이나 번호로 찾고 통솔·무력·지력·정치·매력으로 정렬한다. 이름을 누르면 해당 장수의 상세 정보가 열린다.
- **편성실**에 보유 명단을 넣고 집단 구성과 중개 효과를 비교한다. 황건의 난과 한중쟁탈전의 작업 기록을 따로 보존한다. 도감에서는 장수·개성·진형과 관계를 탐색한다.
- **건설 지도**는 독립된 심시티 시뮬레이터다. 출발과 목표를 선택하고 같은 지도에 시설을 배치해 최대 5개 출진 경로의 우회와 차단을 비교한다. 부대 조건은 지도 안에서 직접 설정한다. 편성실의 명단이나 장수 정보가 지도로 전달되지 않는다.

저장 데이터는 같은 브라우저의 같은 프로필에 남는다. 기기나 브라우저를 바꿀 때 지도는 **저장**으로 JSON을 내보내고 편성실의 명단은 **복사**로 보관한다. 명단 복사에는 소속 고정과 완료 기록이 포함되지 않는다.

## 작업 안내

- [새 채팅 인수인계](planning/handoff.md) · [화면 점검과 개선 우선순위](planning/ui-ux-review.md) · [공통 디자인](DESIGN.md)
- [편성실 동작](apps/affinity/UX-CONTRACT.md) · [건설 지도 사용법](apps/simcity/README.md) · [출진 경로 검증 범위](apps/simcity/planning/verification.md)
- [자동 배포 설정](.github/workflows/pages.yml) · [저장 경로와 이전 방법](planning/operations.md)

## 로컬 실행

저장소 루트에서 Node.js 24와 Python 3.12 이상을 사용한다. 빌드에는 별도 패키지가 필요 없다.

```sh
node scripts/verify-engines.mjs
node scripts/build.mjs
python -m http.server 8000 --bind 127.0.0.1 --directory _site
```

[로컬 도구함](http://127.0.0.1:8000/)에서 확인한다. 전체 검사는 [운영 문서](planning/operations.md)의 명령을 따른다.

## 출처

- [SAN14-Affinity 21판](https://github.com/seraveist/SAN14-Affinity/tree/353a45c562695371bbd08cf2785940f86d94bc3f/v21) · [원본 MIT 고지](apps/affinity/LICENSE)
- [SAN14-Simcity](https://github.com/seraveist/SAN14-Simcity/tree/ff4b7a455fd34522a6986decbdf440a9b7763a43) · [지도 자료와 계산 조건](apps/simcity/planning/data.md)
