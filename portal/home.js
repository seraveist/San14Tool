const $=id=>document.getElementById(id);
const perPage=7;
let all=[],matches=[],page=0;
const sorted=new Map();
const sortName=new Intl.Collator('ko',{numeric:true});
const officer=id=>'affinity/#dex?id='+id;
function paint(){
  const q=$('query').value.trim().replace(/^#/,'');
  const key=Number($('sort').value);
  if(all.length&&!sorted.has(key))sorted.set(key,all.slice().sort((a,b)=>
    (key===1?0:b[key]-a[key])||sortName.compare(a[1],b[1])));
  const rows=sorted.get(key)||all;
  const id=/^\d+$/.test(q)?Number(q):null;
  matches=q?rows.filter(r=>id!==null?r[0]===id:r[1].includes(q)):rows;
  page=Math.min(page,Math.max(0,Math.ceil(matches.length/perPage)-1));
  $('matches').textContent=matches.length?'장수 '+matches.length.toLocaleString('ko')+'명':'해당 장수가 없습니다. 이름이나 번호를 확인하세요.';
  const frag=document.createDocumentFragment();
  for(const r of matches.slice(page*perPage,(page+1)*perPage)){
    const tr=document.createElement('tr');
    const a=document.createElement('a'),stamp=document.createElement('b');
    stamp.textContent=r[2];stamp.setAttribute('aria-hidden','true');a.href=officer(r[0]);
    a.append(stamp,r[1]);tr.insertCell().append(a);
    for(let i=3;i<=7;i++){
      const td=tr.insertCell();td.textContent=r[i];if(key===i)td.className='sorted';
    }
    frag.append(tr);
  }
  $('rows').replaceChildren(frag);
  const pages=Math.ceil(matches.length/perPage);
  $('page').textContent=(page+1)+' / '+pages;
  $('prev').disabled=page===0;
  $('next').disabled=page+1>=pages;
  document.querySelector('.pager').hidden=pages<=1;
}
$('prev').onclick=()=>{page--;paint()};
$('next').onclick=()=>{page++;paint()};
$('sort').onchange=$('query').oninput=()=>{page=0;paint()};
$('lookupForm').onsubmit=e=>{
  e.preventDefault();
  const exact=matches.find(r=>r[1]===$('query').value.trim());
  const ambiguous=exact&&matches.some(r=>r[1].startsWith(exact[1]+'('));
  if(matches.length===1||(exact&&!ambiguous)) location.href=officer((exact||matches[0])[0]);
  else if(matches.length) $('rows').querySelector('a').focus();
  else $('query').focus();
};
fetch('directory.json').then(r=>r.json()).then(rows=>{all=rows;paint()}).catch(()=>{
  $('matches').textContent='명단을 열지 못했습니다. 도감 전체 보기에서 다시 검색하세요.';
});
try{
  const prefix='san14:dispatch:v21.1:';
  const scene=localStorage.getItem(prefix+'scene')==='06'?'06':'01';
  const draft=JSON.parse(localStorage.getItem(prefix+scene)||'null');
  if(scene==='06')$('sceneName').textContent='한중쟁탈전';
  if(draft?.text?.trim())$('rosterHint').textContent='저장한 명단 이어서 편성';
}catch{}
try{
  const map=JSON.parse(localStorage.getItem('san14-simcity:public-world:v2')||'null');
  if(map?.routes?.length||map?.plan?.length)$('mapHint').textContent='저장한 배치 · 경로 '+map.routes.length+'개';
}catch{}
