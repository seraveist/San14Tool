# SAN14-Simcity 로컬 작업 인수인계

> 통합 전 단독 저장소의 재현 기록이다. 먼저 [통합본의 경로와 명령](../../../planning/handoff.md)을 확인한다.

**2026-12-22 · Windows · CE 한국어판 1.0.2 · 공개판 `ff4b7a4`**

먼저 [새 채팅 인수인계](handoff.md)에서 기획 의도·현재 동작·다음 검증 순서를 읽는다. 이 문서는 재현에 필요한 파일, 명령과 기술적 주의점을 다룬다. **Windows 자료 복구, 원본 비용 추적, 정책·개성 이식, Pages 배포까지 완료했다.** 옛 문서의 25/28, 고정 계수 7, 기본 토성 5개와 저장 v5는 당시 상태다.

## 1. 작업 폴더 확인

이 PC에서는 `삼국지14` 작업 폴더 안의 **`SAN14-Simcity`**가 Git 저장소다. 아래 경로와 PowerShell 명령은 모두 저장소 루트 기준이다. 상위 폴더의 `analysis`와 `outputs`는 로컬 자료다.

```powershell
git status --short --branch
git branch --verbose --verbose
git log -5 --oneline --decorate
git diff --stat
git diff --cached --stat
git diff --stat ff4b7a4 -- docs tests
```

직전 공개 시점에 `research/wuyi-route-conditions`와 `main`은 동일했다. 이후 동기화가 필요하면 `git fetch origin` 후 현재 브랜치에서 `git log --left-right --oneline HEAD...origin/research/wuyi-route-conditions`로 확인한다. 로컬 변경과 앞선 커밋을 보존한다. 같은 작업 브랜치에서 원격만 앞서고 작업 트리가 깨끗할 때 `git merge --ff-only origin/research/wuyi-route-conditions`로 갱신할 수 있다.

## 2. 재현 명령

단독 지도는 Node.js 22 이상에서 실행한다. [통합 저장소 자동 검사](../../../.github/workflows/pages.yml)는 Node 24와 Python 3.12, websockets 15.0.1, Chrome 조합이다. 일반 웹 실행과 공개 검사는 게임을 켤 필요가 없다.

```powershell
node --test tests/*.test.mjs
python -m http.server 8000 --bind 127.0.0.1 --directory docs
```

두 번째 명령은 [로컬 지도](http://127.0.0.1:8000/)를 수동으로 볼 때 사용한다. 종료는 Ctrl+C다. 자동 화면 검사는 별도의 임시 프로필과 서버를 사용한다.

```powershell
python tests/browser.py --chrome 'C:/Program Files/Google/Chrome/Application/chrome.exe'
python tests/browser.py --chrome 'C:/Program Files/Google/Chrome/Application/chrome.exe' --url 'https://seraveist.github.io/SAN14-Simcity/'
```

아래 두 자료가 있으면 같은 PowerShell 세션에서 지정해 원본 건설 판정과 출진 경로·일수 검사를 추가한다. 기존 사용자 파일은 읽기만 한다.

```powershell
$env:SAN14_BOARD = (Resolve-Path -LiteralPath '../analysis/map_feasibility/planner_data/board.json.gz').Path
$env:SAN14_PREVIEW = (Resolve-Path -LiteralPath '../analysis/map_feasibility/planner_data/preview.bin.gz').Path
node --test tests/*.test.mjs
```

[검증 기준](verification.md)의 집계와 비교한다. Node가 마지막에 미확정 두 건의 차이를 길게 출력할 수 있다. 종료 코드, `fail`, `skipped`, `todo`와 테스트 이름을 함께 확인한다. 두 관측을 건너뛰거나 기대값을 바꿔 통과 처리하지 않는다.

## 3. 파일별 역할

| 작업 | 진입점 |
| --- | --- |
| 배포 화면·입력 | [index.html](../docs/index.html), [style.css](../docs/style.css), [planner.mjs](../docs/js/planner.mjs), [actions.mjs](../docs/js/actions.mjs). **경로 복구**는 삭제 직전 입력을 현재 지도에서 다시 계산한다. |
| 지도·시설 | [world.json](../docs/data/world.json), [world.mjs](../docs/js/world.mjs), [board.mjs](../docs/js/board.mjs), [data.mjs](../docs/js/data.mjs), [map.mjs](../docs/js/map.mjs). 수량·간격·설치 가능 사유는 Board에서 계산한다. 초기화는 `resetPlacements()`로 한 번에 되돌릴 수 있다. |
| 부대·경로 | [mobility.mjs](../docs/js/mobility.mjs), [search.mjs](../docs/js/search.mjs), [world-worker.mjs](../docs/js/world-worker.mjs). 설정별 기동 계산, 역방향 탐색, 현재·비교 경로 재계산을 담당한다. |
| 비교·저장 | [compare.mjs](../docs/js/compare.mjs), [comparison-view.mjs](../docs/js/comparison-view.mjs), [plans.mjs](../docs/js/plans.mjs). 거리 증감과 경로 변경을 구분하고 현재·고정 배치를 따로 보관한다. [v6 필드 정의](layout-comparison.md) 참조. |
| 자동 검사 | [원본 비용](../tests/native-costs.test.mjs), [기동](../tests/unit-mobility.test.mjs), [전국 경로·배치](../tests/plans.test.mjs), [현장 관측](../tests/field-layouts.mjs), [화면](../tests/browser.py). |

### 수정 시 놓치기 쉬운 조건

- 타일 ID는 `y * 220 + x`다. 경로는 출발과 목표를 모두 포함한다. 이동 칸 수는 `tiles.length - 1`이다. 새로 지나는 타일은 현재 경로에만 포함된 타일로 센다.
- [부대 입력표](../tests/support/native-units.json)의 진형·선박·최종 정책 레벨과 개성을 사용한다. 미리보기에 반영되는 개성은 질풍·탈주·확삭·숙장·경망이다. 확삭·숙장의 나이 보정은 중복하지 않고 총 보정 상한은 +50%다. 질주·수전 등은 이 미리보기 계산에서 제외된다.
- 목표에서 출발지로 역탐색한다. 정방향 이동에서 떠나는 칸의 지형 원시 소비량을 실효 기동으로 나누고 float32 처리 후 버린다. 거리 계수는 임시 가도 타일의 기동을 쓴다. 육각 이웃 순서, 동점의 선입 순서, 같은 비용일 때 기존 경로 유지가 통과 타일을 바꿀 수 있다. [원본 확인 근거](ce-native-route-review.md) · [공개 엔진 적용](ce-mobility-integration.md)
- 출발·목표 외 도시 성곽과 차단 시설은 우회한다. 설치 가능한 모든 시설이 통행을 막는다고 가정하지 않는다. 기준 경로 재사용에는 차단 타일 집합, 출발·목표, 부대 조건이 모두 같아야 한다.
- `openWorld()`는 과거 검증용 토성을 포함한 데이터를 읽는다. **새 계획의 빈 배치**는 `plan=[]`, `removedWalls=[...data.referenceWalls]`다. `finder.route(from, to, [], [], unit)`는 토성 5개가 남은 과거 조건이다. 새 배치는 `finder.route(from, to, [], data.referenceWalls, unit)`로 계산한다.
- v6의 `baseline`은 고정하지 않으면 `null`이다. 고정 시 시설과 제거한 토성만 복사한다. 편집 이력은 저장하지 않는다. 작업한 구버전 파일은 보존하며 손대지 않은 v5 자동 저장 초기값만 새 기본 상태로 옮긴다. 브라우저 저장 키의 `v2`와 파일 형식 `version: 6`은 별개다.

## 4. 하비 출발 검증을 이어갈 때

하비 (185,82)에서 출발한다. [과거 사진 판독값](../tests/support/wuyi-game-observations.json)의 `before`는 우이 시설 8개가 없는 상태다. `after`와 `riverTargets`는 [우이 8개](field-layouts/wuyi-only.json)를 사용한다. [해서항 비교 파일](field-layouts/wuyi-haixi-checks.json)은 수역 2곳과 당읍을 포함한다. 이 v4 파일들은 `removedWalls=[]`이므로 새 계획과 비교할 때 당읍·강도 토성 5개의 유무를 함께 기록한다. 부대 조건은 별도로 맞춘다.

1. [검증 기준](verification.md)에 기록한 첫 분기 타일과 [부대 입력표](../tests/support/native-units.json)의 `wuyi` 조건을 대조한다. 만총은 `842-4`, 장합은 `618-7`이다. [추가 원본 재생](../tests/support/ce-layout-checks.json)의 `reference`와 `wuyi`는 우이 시설 유무를 뜻하고, `-cleared`는 검증용 토성 5개까지 제거한 상태다.
2. 장합의 우이 건설 후 [18칸 활성 미리보기](../tests/support/ce-live-zhanghe-preview.json)는 (191,87) 다음에 (191,88)을 지난다. [과거 19칸 관측](../tests/support/wuyi-trait-free-comparison.json)은 (192,87)을 지난다. 현재 입력 기준 비용은 각각 139와 140이다. 옛 장합 기록과 건설 전 12칸을 분리한다.
3. 실제 게임에서 새 관측이 필요하면 출진을 확정하지 않고 같은 화면의 선택 부대와 전체 출진선을 함께 확인한다. 후보 명단만으로 장수를 판정하지 않는다. 원본 자료가 없으면 아래 서식에서 모르는 항목은 미확정으로 둔다.

<details>
<summary>게임 없이 두 사진의 첫 분기점 재계산하기</summary>

아래 명령은 저장소의 공개 자료만 읽는다. 출력은 목표 좌표, 제거한 검증용 토성 수, 부대 조건, 이동 칸 수 순이다. 마지막 값이 `match`면 전체 타일이 같다. 좌표 세 개가 나오면 차례로 분기 직전, 사진의 다음 칸, 계산의 다음 칸이다.

```powershell
@'
import {readFileSync} from 'node:fs'
import {openWorld} from './docs/js/world.mjs'
import {Pathfinder} from './docs/js/search.mjs'
const read = path => JSON.parse(readFileSync(path, 'utf8'))
const world = read('docs/data/world.json')
const finder = new Pathfinder(openWorld(world))
const photos = read('tests/support/wuyi-game-observations.json')
const units = read('tests/support/native-units.json').wuyi
const plan = read('planning/field-layouts/wuyi-only.json').plan
const river = photos.riverTargets.find(r => r.goal[0] === 192 && r.goal[1] === 94)
const xy = t => t == null ? null : [t % 220, Math.floor(t / 220)]
for (const [photo,layout] of [[photos.before,[]],[river,plan]]) {
  const ref = photo.tiles.map(([x,y]) => y * 220 + x)
  for (const removed of [[],world.referenceWalls]) {
    for (const [name,unit] of [['default',{}],['842-4',units['842-4']],['618-7',units['618-7']]]) {
      const actual = finder.route(ref[0],ref.at(-1),layout,removed,unit)?.tiles ?? []
      let i = 0
      while (i < ref.length && ref[i] === actual[i]) i++
      const same = i === ref.length && i === actual.length
      console.log(xy(ref.at(-1)),removed.length,name,actual.length ? actual.length - 1 : 'blocked',
        same ? 'match' : [xy(ref[i-1]),xy(ref[i]),xy(actual[i])])
    }
  }
}
'@ | node --input-type=module
```

</details>

### 새 관측 기록 서식

```text
관측 ID / 날짜 / 출처(실제 화면, 오프라인 재생, 웹 계산)
CE 언어·빌드 / 앱 커밋 / 시나리오와 관측 시점
출발 → 목표 좌표와 타일 ID / 정방향·역방향 구분
장수·ID / 병력 / 진형·선박 / 최종 육상·수군 정책 / 개성·나이·상태
배치 전후 plan과 removedWalls / 고정 비교 여부 / 시설 좌표와 종류
게임과 웹의 도달 여부 / 전체 타일 순서 / 칸 수 / 확인 가능한 비용과 표시 일수
처음 갈라지는 공통 타일 → 게임의 다음 칸 / 웹의 다음 칸
확인한 사실 / 미확정 조건 / 다음에 한 가지만 바꿔 볼 조건
```

확정한 입력과 원본 결과를 별도 표본으로 추가한 뒤 공통 계산을 대조한다. 예전 관측과 일치하는 설정을 발견해도 당시 장수 귀속은 독립적인 증거로 확인한다.

## 5. 로컬 분석 자료와 배포 경계

| 상대 경로 | 용도 |
| --- | --- |
| `../analysis/map_feasibility/planner_data/` | `board.json.gz`는 지도, `preview.bin.gz`는 원본 재생 자료다. [원본 재생 검사](../tests/support/route.mjs)는 옛 부대 입력이 고정된 검산용이다. |
| `../analysis/map_feasibility/` | `wuyi_costs_full.bin.gz`와 `mobility_317.bin.gz`는 각각 경로와 기동의 오프라인 검증 자료다. [자료 식별값](field-layouts/ce-local-evidence.json)과 대조한다. |
| `../outputs/simcity-comparison-final/` | 배포 당시 화면과 `pages.txt`, `before.json`, `baseline.mjs`가 있다. 저장소 루트에서 `node ../outputs/simcity-comparison-final/baseline.mjs`로 당시 9개 파일과 경로 70조건을 비교한다. 이 검사는 파일 해시도 비교하므로 차이가 나면 코드와 계산 결과를 나눠 살핀다. |
| `../outputs/simcity-v7/SAN14-Simcity-v7.html` | 당시 독립 실행본이다. 파일명의 v7은 저장 형식과 무관하다. |
| `../outputs/simcity-compact-review/SAN14-compact-preview.html` | 별도 미리보기다. 저장 키는 `san14-compact-review:public-world:v2`, 제품은 `san14-simcity:public-world:v2`다. 배포 원본은 항상 [docs](../docs/)다. |

원본 재생 절차는 [경로 분석](ce-native-route-review.md)과 [기동 분석](ce-mobility-integration.md)에 있다. [활성 화면 읽기](../tools/read_ce_preview.py), [경로 재생](../tools/trace_ce_routes.py), [기동 재생](../tools/trace_ce_mobility.py)은 연구용이다. 기존 오프라인 사본을 우선 사용한다. CE 빌드가 달라지면 기존 주소와 자료가 유효한지 다시 확인한다. 게임 파일·실제 메모리·세이브를 수정하지 않는다. 원본 실행 파일, 메모리 덤프, 세이브, 개인 지도, 계정 정보는 저장소에 넣지 않는다.

다음 배포 시에는 [검증 기준](verification.md)에 따라 로컬과 게시 주소를 각각 검사하고 배포된 커밋을 기록한다. [Windows 복구 이전의 조사 기록과 파일 구조](https://github.com/seraveist/SAN14-Simcity/blob/ff4b7a455fd34522a6986decbdf440a9b7763a43/planning/local-codex-handoff.md)는 당시 조사 이력으로 보존한다.
