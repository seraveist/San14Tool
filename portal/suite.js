// Surface the failed-save state even when the compact header omits its status.
const statusTag=document.getElementById('storage');
if(statusTag){
  const warning=document.createElement('div');
  warning.className='suite-warning';
  warning.setAttribute('role','alert');
  warning.textContent='작업을 이 탭에서만 보관 중입니다. 이동하기 전에 편성실의 백업에서 파일을 내려받으세요.';
  document.querySelector('.suite-bar').after(warning);
  const update=()=>warning.hidden=statusTag.textContent!=='탭에서만 저장';
  new MutationObserver(update).observe(statusTag,{childList:true});
  update();
}
// A saved draft can be reopened after navigation. Warn if this tab is its only copy.
document.addEventListener('click',e=>{
  const link=e.target.closest('a[href]');
  if(!link||e.defaultPrevented||link.target==='_blank'||e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return;
  const url=new URL(link.href);
  if(link.classList.contains('suite-skip')){
    e.preventDefault();
    document.getElementById('content').focus();
    return;
  }
  if(url.pathname===location.pathname&&url.search===location.search){
    if(link.id==='mapLink'){e.preventDefault();document.getElementById('map')?.focus();}
    return;
  }
  const visible=id=>document.getElementById(id)?.hidden===false;
  const message=visible('storageWarning') || document.getElementById('storage')?.textContent==='탭에서만 저장'
    ? '자동 저장이 중지된 상태입니다. 이동하면 저장하지 못한 변경을 잃을 수 있습니다. 계속할까요?'
    : visible('progress')?'편성 계산을 중단하고 이동할까요?':'';
  if(message&&!confirm(message))e.preventDefault();
},true);
// Keep unsaved UI state (undo, selection and scroll position) when data did not change.
function snapshot(){
  const page=document.querySelector('.suite-bar').dataset.section;
  const keys=page==='simcity'?['san14-simcity:public-world:v2']:
    page==='affinity'?['san14:dispatch:v21.1:01','san14:dispatch:v21.1:06','san14:dispatch:v21.1:scene']:[];
  try{return JSON.stringify(keys.map(key=>localStorage.getItem(key)))}catch{return null}
}
let previous;
window.addEventListener('pagehide',()=>{previous=snapshot()});
window.addEventListener('pageshow',event=>{
  if(!event.persisted)return;
  if(document.getElementById('storageWarning')?.hidden===false||document.getElementById('storage')?.textContent==='탭에서만 저장')return;
  if(previous!==snapshot()||document.querySelector('.suite-bar').dataset.section==='home')location.reload();
});
