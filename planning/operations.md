# San14Tool 운영과 복구

## 배포 구조

[공개 사이트](https://seraveist.github.io/San14Tool/)는 `seraveist/San14Tool`의 `main`에서 [GitHub Actions](../.github/workflows/pages.yml)로 배포한다. 각 앱의 개발 원본과 설명서를 보존하고 `_site/`의 공개 파일만 게시한다.

| 경로 | 역할 |
| --- | --- |
| `portal/` | 홈, 공통 스타일, 도구 전환과 저장 실패 안내 |
| `scripts/header.mjs` | 세 메뉴의 공통 탐색과 도구별 보조 버튼 |
| `apps/affinity/` | 원래 21판의 소스·데이터·회귀 검사·HTML 생성 도구 |
| `apps/simcity/` | 기존 지도의 docs, tests, planning, tools를 같은 상대 위치에 보관 |
| `scripts/build.mjs` | 첫 화면 색인과 지도 예시를 생성하고 두 배포 페이지에 탐색 메뉴 적용 |
| `scripts/engines.json` | 원본과 바이트 단위로 대조한 파일 27개의 SHA-256 |
| `redirects/` | 기존 저장소의 별도 게시 브랜치에 쓰는 연결 페이지 원본 |

홈 검색은 편성실의 장수명·번호·기본 능력치 색인을 사용한다. 지도 예시 그림은 빌드 때 독립된 경로 계산을 한 번 실행해 만든다. 편성실과 지도 사이에서 장수나 부대 입력을 주고받지 않는다. 공개 페이지에서만 공통 메뉴를 삽입하므로 편성실의 단일 HTML 생성 도구도 계속 사용할 수 있다.

## 검사

Node.js 24, Python 3.12 이상, Chrome을 사용한다. [사이트 검사](../scripts/test-site.py)는 실제 사용자 프로필에 접근하지 않고 빈 임시 프로필을 만든다. Windows PowerShell에서는 저장소 루트에서 아래 순서로 실행한다.

```powershell
python -m pip install websockets==15.0.1
node scripts/verify-engines.mjs
Push-Location apps/affinity
node --test --test-concurrency=3 test/*.cjs
Pop-Location
Push-Location apps/simcity
node --test tests/*.test.mjs
Pop-Location
node scripts/build.mjs
python scripts/test-site.py --chrome 'C:/Program Files/Google/Chrome/Application/chrome.exe'
```

[화면 검사](../scripts/ux_checks.py)는 실제 키 입력과 터치, Chrome 접근성 정보, 200% 확대, 파일 내려받기와 복원 실패를 확인한다. 로컬에서는 한 파일짜리 오프라인 편성실도 생성해 계산과 검색을 점검한다. 성능은 `--perf`를 붙이면 폭 390px, CPU 4배 감속 조건에서 별도로 출력한다. 테스트 명단과 파일은 임시 프로필 안에만 남는다.

로컬에서만 원본 대조를 추가하는 경우 지도 검사 전에 별도 PowerShell 세션에서 아래 경로를 지정한다. 이 명령의 시작 위치는 **San14Tool 루트**다. 개인 자료는 저장소에 넣지 않는다.

```powershell
$env:SAN14_BOARD = (Resolve-Path -LiteralPath '../analysis/map_feasibility/planner_data/board.json.gz').Path
$env:SAN14_PREVIEW = (Resolve-Path -LiteralPath '../analysis/map_feasibility/planner_data/preview.bin.gz').Path
Push-Location apps/simcity
node --test tests/*.test.mjs
Pop-Location
```

배포 후에는 다음 명령으로 실제 주소를 확인한다. `--redirects`는 이전 주소가 전환된 뒤에만 사용한다. `--shots`는 검사 이미지를 저장하며, `--quick`은 긴 지도 편집 검사를 생략한다.

```powershell
python scripts/test-site.py --chrome 'C:/Program Files/Google/Chrome/Application/chrome.exe' --live --redirects --shots test-results
```

## 기존 주소와 저장 데이터

- 편성실 백업은 `san14-dispatch` 버전 1이다. `scenarios` 안에 작업한 01·06 초안만 넣고, 선택한 시나리오 키만 복원한다. 2MiB와 시나리오당 입력 10,000개를 상한으로 둔다. 명단에 확인할 이름이 있으면 복원 후 편집 화면에서 해결한다. 기존 브라우저 자동 저장과 지도 파일 버전은 그대로다.

- [이전 편성실](https://seraveist.github.io/SAN14-Affinity/)은 [편성실](https://seraveist.github.io/San14Tool/affinity/)로 보낸다. `#dex?id=147` 같은 주소 조각과 검색 문자열을 보존한다.
- [이전 건설 지도](https://seraveist.github.io/SAN14-Simcity/)는 [독립 지도](https://seraveist.github.io/San14Tool/simcity/)로 보낸다. 기존 첫 페이지와 `index.html` 링크에 대응한다.
- 각 원본 저장소의 `main`은 그대로 두며, Pages에 한해서 `san14tool-redirect` 브랜치의 `/`를 게시한다. 이 브랜치는 진입 HTML과 `.nojekyll`만 가진다. 과거 자료는 각 원본 저장소의 `main`에서 확인한다.
- 동일한 `https://seraveist.github.io`와 같은 브라우저 프로필에서 편성실은 `san14:dispatch:v21.1:01`, `san14:dispatch:v21.1:06`, `san14:dispatch:v21.1:scene`을 사용한다. 지도는 기존 `san14-simcity:public-world:v2` 키와 v6 파일 형식을 사용한다. 이전 v1~5 파일도 읽는다. 다른 기기, 새 프로필이나 직접 내려받은 HTML에는 저장값이 자동 복사되지 않는다.

## 문제가 생긴 경우

1. 새 배포가 검사 단계에서 실패하면 실패 원인을 확인하고 직전 성공한 게시물을 유지한다. 계산 모듈의 해시를 갱신해 검사를 우회하지 않는다.
2. 실제 서비스 장애라면 마지막 정상 커밋 내용을 새 커밋으로 복구하고 검사를 다시 실행한다. 사용자 저장소를 초기화하지 않는다.
3. 오래된 링크만 문제가 있다면 해당 원본 저장소의 Pages 소스를 이전의 `main /docs`로 복원할 수 있다. 저장소 삭제·개명이나 강제 푸시는 필요 없다.
