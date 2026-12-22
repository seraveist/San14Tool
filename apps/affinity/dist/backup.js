// File backups contain planner drafts only. Never enumerate other origin storage.
(()=>{
  "use strict";
  const scenes=Array.from(scene.options,o=>o.value);
  const title=s=>Array.from(scene.options).find(o=>o.value===s).text;
  const dialog=$("backup"),file=$("backupFile"),form=$("restoreForm"),rows=$("backupRows");
  const format="san14-dispatch",limit=2*1024*1024;
  let incoming,revision=0;
  const entry=s=>s===activeScene?currentDraft():read(s);
  const drafts=()=>Object.fromEntries(scenes.map(s=>[s,entry(s)]).filter(([,v])=>v));
  const element=(tag,text)=>{const n=document.createElement(tag);n.textContent=text;return n;};
  const message=(text,error=false)=>{
    $("backupMessage").classList.toggle("error",error);
    $("backupMessage").textContent=text;
  };
  const describe=d=>{
    if(!d)return "저장 기록 없음";
    const q=readRoster(d.text);
    return q.ids.length+"명 · 고정 "+d.pins.length+"명 · 완료 "+d.done.length+"건"+
      (q.issues.length?" · 이름 확인 "+q.issues.length+"건":"")+
      (d.resume?.executing?" · 진행 "+d.resume.progress+"/"+d.resume.issued.length:"");
  };
  function summary(){
    $("backupSummary").replaceChildren(...Object.entries(drafts()).map(([s,d])=>
      element("p",title(s)+"　"+describe(d))));
  }
  function clear(){
    revision++;
    incoming=null;
    form.hidden=true;
    rows.replaceChildren();
    $("restoreBackup").disabled=true;
    message("");
  }
  $("backupBtn").onclick=()=>{
    clear();file.value="";summary();dialog.showModal();dialog.scrollTop=0;
  };
  dialog.addEventListener("close",clear);
  $("backupSave").onclick=()=>{
    const created=new Date().toISOString();
    const scenarios=drafts();
    const blob=new Blob([JSON.stringify({format,version:1,created,scenarios})],{type:"application/json"});
    if(blob.size>limit||Object.values(scenarios).some(d=>tokens(d.text).length>10000))
      return message("명단이 너무 깁니다. 중복 이름을 정리한 뒤 다시 시도하세요.",true);
    const a=document.createElement("a");
    a.href=URL.createObjectURL(blob);
    a.download="삼국지14-편성실-"+created.slice(0,10)+".json";
    a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000);
  };
  function check(ok){
    if(!ok)throw Error("편성실 백업 형식이나 기록을 확인하세요. 현재 기록은 그대로입니다.");
  }
  const object=v=>v&&typeof v==="object"&&!Array.isArray(v);
  const index=v=>Number.isInteger(v)&&v>=0&&v<=1000;
  function bonds(list){
    check(Array.isArray(list)&&list.length<=1000&&list.every(goodBond));
    return list.map(({kind,ids})=>({kind,ids}));
  }
  function validate(s,d){
    check(object(d)&&typeof d.text==="string"&&typeof d.count==="string"&&/^(10|\d)$/.test(d.count));
    check(["total","oath","marriage"].includes(d.mode)&&typeof d.cap==="string"&&/^(auto|\d{1,3})$/.test(d.cap));
    const q=readRoster(d.text),owned=new Set(q.ids);
    check(q.list.length<=10000&&Array.isArray(d.pins)&&d.pins.length<=100);
    const pinned=new Map(),sizes=new Map();
    for(const pair of d.pins){
      check(Array.isArray(pair)&&pair.length===2);
      const [id,k]=pair;
      check(owned.has(id)&&!pinned.has(id)&&Number.isInteger(k)&&k>=1&&k<=10);
      pinned.set(id,k);sizes.set(k,(sizes.get(k)||0)+1);
      check(sizes.get(k)<=10);
    }
    const done=bonds(d.done),r=d.resume;
    let resume=null;
    if(r!=null){
      check(object(r)&&index(r.index)&&index(r.progress)&&typeof r.executing==="boolean"&&
        ["now","final","first","zero"].includes(r.view)&&object(r.choices));
      const issued=bonds(r.issued);
      check(r.progress<=issued.length&&r.progress<=done.length&&(r.executing||!r.progress));
      check(JSON.stringify(done.slice(done.length-r.progress))===JSON.stringify(issued.slice(0,r.progress)));
      for(const [k,id] of Object.entries(r.choices))check(/^(0|[1-9]\d*)$/.test(k)&&+k<issued.length&&owned.has(id));
      resume={index:r.index,progress:r.progress,executing:r.executing,view:r.view,choices:r.choices,issued};
    }
    // Replay actual game constraints using the existing model, before offering any writes.
    const all=done.concat(resume?resume.issued.slice(resume.progress):[]);
    if(all.length)SAN14.createFieldModel(db,SAN14.createModel(db),s,all);
    return {text:d.text,count:d.count,mode:d.mode,cap:d.cap,pins:d.pins,done,resume};
  }
  file.onchange=async()=>{
    clear();
    const f=file.files[0],token=revision;
    if(!f)return;
    try{
      if(f.size>limit)throw Error("2MB 이하의 편성실 백업 파일을 선택하세요.");
      const text=await f.text();
      if(token!==revision)return;
      const pack=JSON.parse(text);
      check(pack?.format===format&&pack.version===1&&object(pack.scenarios)&&typeof pack.created==="string"&&Number.isFinite(Date.parse(pack.created)));
      const keys=Object.keys(pack.scenarios);
      check(keys.length&&keys.every(s=>scenes.includes(s)));
      const records=keys.map(s=>[s,validate(s,pack.scenarios[s])]);
      for(const [s,d] of records){
        const row=element("div",""),label=element("label",""),box=document.createElement("input"),body=element("span","");
        box.type="checkbox";box.value=s;
        const before=entry(s),details=element("details","");
        body.append(element("b",title(s)),element("span","현재　"+describe(before)),element("span","파일　"+describe(d)));
        details.append(element("summary","명단 비교"),element("p","현재　"+(before?.text?.trim()||"빈 명단")),
          element("p","파일　"+(d.text.trim()||"빈 명단")));
        label.append(box,body);row.append(label,details);rows.append(row);
      }
      incoming=new Map(records);
      form.hidden=false;
      message("백업 일시　"+new Date(pack.created).toLocaleString("ko-KR"));
      file.scrollIntoView({block:"nearest"});
    }catch(e){
      message(e instanceof SyntaxError?"읽을 수 없는 파일입니다. 편성실에서 내려받은 JSON 파일을 선택하세요.":e.message,true);
    }
  };
  const selected=()=>Array.from(rows.querySelectorAll("input:checked"),n=>n.value);
  rows.onchange=()=>{$("restoreBackup").disabled=!selected().length;};
  form.onsubmit=e=>{
    e.preventDefault();
    const keys=selected();
    if(!incoming||!keys.length||pending)return;
    const written=[];
    try{
      for(const s of keys){
        const key=storageName(s),previous=localStorage.getItem(key);
        localStorage.setItem(key,JSON.stringify(incoming.get(s)));
        written.push([key,previous]);
      }
    }catch{
      try{
        for(const [key,previous] of written.reverse()){
          if(previous===null)localStorage.removeItem(key);else localStorage.setItem(key,previous);
        }
      }catch{return message("일부 기록을 되돌리지 못했습니다. 저장 공간을 확보하고 같은 파일로 다시 복원하세요.",true);}
      return message("복원하지 못했습니다. 브라우저 저장 공간과 저장 권한을 확인하세요.",true);
    }
    for(const s of keys)memory.set(s,incoming.get(s));
    if(keys.includes(activeScene))loadScene(activeScene);
    clear();file.value="";summary();
    message(keys.map(title).join(" · ")+" 복원 완료");
    dialog.scrollTop=0;
    dialog.querySelector("button").focus();
  };
})();
