// The same native links work under a GitHub project prefix or on localhost.
export function header(section) {
  const home=section==='home', map=section==='simcity', affinity=section==='affinity';
  const prefix=home?'./':'../';
  const roster=affinity?'':prefix+'affinity/';
  const tool=affinity?`<span id="storage">자동 저장</span><button id="helpBtn" type="button">편성 기준</button><button id="backupBtn" type="button" aria-haspopup="dialog">백업</button><button id="reset" type="button">새 명부</button>`:
    map?'<button id="guide" type="button">사용 안내</button>':'<span>삼국지14 CE</span>';
  return `<a class="suite-skip" href="#content">본문으로 건너뛰기</a>
<header id="top" class="suite-bar" data-section="${section}"><div class="suite-inner">
  <a class="suite-brand" href="${prefix}" aria-label="San14Tool 홈"${home?' aria-current="page"':''}><img src="${prefix}crest.svg" width="30" height="34" alt="">San14Tool</a>
  <nav class="suite-nav" aria-label="도구 선택">
    <a id="planLink" href="${roster}#planner"${affinity?' aria-current="page"':''}>편성실</a>
    <a id="dexLink" href="${roster}#dex">장수 정보</a>
    <a id="mapLink" href="${map?'./':prefix+'simcity/'}"${map?' aria-current="page"':''}>건설 지도</a>
  </nav>
  <div class="suite-tools">${tool}</div>
</div></header>`;
}
