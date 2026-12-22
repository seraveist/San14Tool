// A saved draft can be reopened after navigation. Warn if this tab is its only copy.
document.addEventListener('click',e=>{
  const link=e.target.closest('a[href]');
  if(!link||e.defaultPrevented||link.target==='_blank'||e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return;
  const url=new URL(link.href);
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
// Restoring a previous page from browser history must not revive an older map.
window.addEventListener('pageshow',event=>{
  if(!event.persisted)return;
  if(document.getElementById('storageWarning')?.hidden===false||document.getElementById('storage')?.textContent==='탭에서만 저장')return;
  location.reload();
});
