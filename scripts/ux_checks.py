"""User journeys exercised through the same disposable browser as test-site.py."""
def verify_map(call, js, wait, go, shot):
    def key(name, code, shift=False):
        for phase in ('keyDown','keyUp'):
            call('Input.dispatchKeyEvent',type=phase,key=name,code=name,windowsVirtualKeyCode=code,
                 modifiers=8 if shift else 0, text='\r' if name=='Enter' and phase=='keyDown' else '')
    def enter():
        key('Enter',13)
    def locate(value):
        for _ in range(14):
            if js("document.activeElement.id==='region'"): break
            key('Tab',9,js("document.activeElement.id==='map'||document.activeElement.id==='jump'"))
        assert js("document.activeElement.id==='region'"),js("document.activeElement.outerHTML.slice(0,120)")
        js("document.activeElement.select()")
        call("Input.insertText",text=value)
        enter()
        wait("document.activeElement.id==='map'")
    def viewport(w,h):
        call('Emulation.setDeviceMetricsOverride',width=w,height=h,deviceScaleFactor=1,mobile=True)
        js("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true)))))")
    def tap(selector):
        x,y=js("(()=>{const b=document.querySelector('"+selector+"').getBoundingClientRect();return [b.x+b.width/2,b.y+b.height/2]})()")
        call('Input.dispatchTouchEvent',type='touchStart',touchPoints=[dict(x=x,y=y)])
        call('Input.dispatchTouchEvent',type='touchEnd',touchPoints=[])
    js("localStorage.removeItem('san14-simcity:public-world:v2')")
    viewport(390,844)
    go('/San14Tool/simcity/',"document.getElementById('originCity')?.options.length===51")
    js("""window.E=id=>document.getElementById(id); window.updates=[];
        for(const id of ['selectionStatus','resultStatus'])new MutationObserver(()=>updates.push(E(id).textContent)).observe(E(id),{childList:true});""")
    locate('수춘')
    enter()
    wait("document.activeElement.id==='startRoute'")
    enter()
    locate('광릉')
    enter()
    wait("E('resultStatus').textContent.includes('38칸')")
    locate('189,102')
    key('ArrowRight',39)
    wait("E('selectionStatus').innerText.includes('190,102')")
    enter()
    assert js("updates.filter(x=>x.includes('190,102')).length===1")
    key('Tab',9)
    assert js("document.activeElement.id==='quickBuild'")
    enter()
    wait("E('resultStatus').textContent.includes('토성 설치') && E('resultStatus').textContent.includes('39칸')")
    assert js("updates.filter(x=>x.includes('39칸')).length===1")
    shot('route-delta')
    js("document.documentElement.style.fontSize='200%'")
    js("E('mobileRoute').scrollIntoView({block:'center'})")
    shot('route-large')
    assert js("E('mobileRoute').innerText.includes('+1칸') && E('mobileRoute').scrollWidth<=E('mobileRoute').clientWidth+1")
    js("document.documentElement.style.fontSize='';window.scrollTo(0,0)")
    enter()
    wait("!E('tilePopup').hidden")
    ax=call('Accessibility.getFullAXTree')['nodes']
    dialog=next(n for n in ax if n['role']['value']=='dialog')
    assert '190,102' in dialog['name']['value'] and '시설' in dialog['description']['value'],dialog
    assert any(n['role']['value']=='status' and not n['ignored'] for n in ax)
    key('Escape',27)
    assert js("document.activeElement.id==='map' && E('tilePopup').hidden")
    locate('205,142')
    enter()
    ax=call('Accessibility.getFullAXTree')['nodes']
    dialog=next(n for n in ax if n['role']['value']=='dialog')
    assert dialog['description']['value'].count('지형상 건설 불가')==1
    assert js("updates.filter(x=>x.includes('지형상 건설 불가')).length===1")
    key('Escape',27)
    js("E('undo').click()")
    wait("E('resultStatus').textContent.includes('38칸')")
    locate('190,102')
    call('Emulation.setTouchEmulationEnabled',enabled=True)
    tap('#map')
    wait("!E('tilePopup').hidden")
    tap('#openBuild')
    wait("!E('buildMenu').hidden")
    for w,h in [(390,730),(390,322),(844,390),(390,844)]:
        viewport(w,h)
        assert js("""(()=>{const box=E('closeTile').getBoundingClientRect();
            const map=E('map').getBoundingClientRect();
            return map.y+map.height/2>=20 && box.top>=-1 && box.bottom<=visualViewport.height+1 && box.left>=0 &&
                box.right<=innerWidth+1 && !E('buildMenu').hidden && E('popupTile').innerText.includes('190,102')})()"""),(w,h)
        shot('tile-'+str(h))
    tap('#closeTile')
    wait("E('tilePopup').hidden")
    call('Emulation.setTouchEmulationEnabled',enabled=False)
    print("City keyboard journey, one tile and route announcement, accessibility tree, touch rotation OK",flush=True)

def verify_backups(call,js,wait,go,shot,size,directory):
    import json
    import time
    directory.mkdir()
    call("Browser.setDownloadBehavior",behavior="allow",downloadPath=str(directory))
    size(1366)
    go('/San14Tool/affinity/',"typeof pending!=='undefined' && !pending && !!report")
    js("""roster.value=db.presets.find(x=>x.key==='liu').text;
        roster.dispatchEvent(new Event('input',{bubbles:true}));
        count.value='4';count.dispatchEvent(new Event('change'));updatePin(147,3);$('run').click()""")
    wait("!pending && !!report && !document.getElementById('backupBtn').disabled")
    assert js("!!document.querySelector('[data-act=select]')"),js("document.getElementById('work').innerText.slice(-340)")
    js("document.querySelector('[data-act=select]').click();document.querySelector('[data-act=complete]').click()")
    original=js("currentDraft()")
    assert original['pins']==[[147,3]] and len(original['done'])==1 and original['resume']['progress']==1
    js("$('backupBtn').click();$('backupSave').click()")
    for _ in range(80):
        files=list(directory.glob('*.json'))
        if files:break
        time.sleep(.1)
    assert files
    path=files[0]
    pack=json.loads(path.read_text(encoding='utf-8'))
    assert pack['scenarios']['01']==original and set(pack['scenarios'])=={'01','06'}
    other=js("localStorage.getItem(storageName('06'))")
    def upload(target):
        doc=call("DOM.getDocument")['root']['nodeId']
        node=call("DOM.querySelector",nodeId=doc,selector="#backupFile")['nodeId']
        call("DOM.setFileInputFiles",nodeId=node,files=[str(target)])
        wait("!$('restoreForm').hidden||$('backupMessage').classList.contains('error')")
    js("$('backup').close();loadScene('01',true)")
    size(320)
    js("$('backupBtn').click()")
    bad=directory/'invalid.json'
    pack['scenarios']['01']['pins']=[[147,11]]
    bad.write_text(json.dumps(pack),encoding='utf-8')
    upload(bad)
    assert js("$('restoreForm').hidden && $('restoreBackup').disabled && !roster.value")
    upload(path)
    assert js("!$('restoreForm').hidden && $('restoreBackup').disabled && !roster.value && $('backupRows').children.length===2"),js("$('backupMessage').innerText")
    assert js("$('backupRows').querySelector('details').textContent.includes('장포(2)')")
    js("$('backupRows').querySelector('[value=\"01\"]').click()")
    shot('backup')
    js("$('backup').close()")
    wait("!$('backupRows').children.length")
    assert js("!roster.value")
    js("$('backupBtn').click()")
    upload(path)
    # A quota failure on the second scenario must not change the first scene.
    js("""window.before=localStorage.getItem(storageName('01'));window.write=Storage.prototype.setItem;
       Storage.prototype.setItem=function(k,v){if(k===storageName('06'))throw Error('quota');return write.call(this,k,v)};
       for(const box of $('backupRows').querySelectorAll('input'))box.click();$('restoreBackup').click();
       Storage.prototype.setItem=write""")
    assert js("localStorage.getItem(storageName('01'))===before && $('backupMessage').classList.contains('error')")
    js("$('backupRows').querySelector('[value=\"06\"]').click();$('restoreBackup').click()")
    wait("!pending && executing && progress===1 && $('backupMessage').innerText.includes('복원 완료')")
    assert js("currentDraft()")==original
    assert js("localStorage.getItem(storageName('06'))")==other
    js("$('backup').close()")
    shot('restored')
    js("$('backupBtn').click()")
    upload(path)
    js("for(const box of $('backupRows').querySelectorAll('input'))box.click();$('restoreBackup').click()")
    wait("!pending && executing && progress===1 && $('backupMessage').innerText.includes('복원 완료')")
    assert js("JSON.parse(localStorage.getItem(storageName('06')))")==pack['scenarios']['06']
    js("$('backup').close()")
    print('File export, invalid input, preview, cancel, quota rollback, selective and full restore OK',flush=True)

def measure(call,js,go,size):
    import statistics
    size(390)
    call('Emulation.setCPUThrottlingRate',rate=4)
    try:
        times=[]
        for _ in range(3):
            go('/San14Tool/affinity/?perf='+str(_),f"location.search==='?perf={_}' && typeof pending!=='undefined' && !pending && executing && progress===1")
            times.append(js("""[performance.getEntriesByType('navigation')[0].domContentLoadedEventEnd,
                performance.now(),readRoster().ids.length]"""))
        js("$('edit').click()")
        searches=js("""(()=>{const ms=[];
            for(const q of ['장','장포','유','유비','보좌','안행','관우','공','조','여','강','강유']){
                const t=performance.now();lookup.value=q;lookup.dispatchEvent(new Event('input',{bubbles:true}));
                $('matches').getBoundingClientRect();ms.push(performance.now()-t);
            }return ms})()""")
        print('CPU x4, roster',times[-1][-1],'DCL/restore ms',times,'search median',round(statistics.median(searches),1),'max',round(max(searches),1),flush=True)
        js("roster.value=Object.keys(officers).join(' ');roster.dispatchEvent(new Event('input',{bubbles:true}))")
        assert js("readRoster().ids.length===1000")
        ms=js("""(()=>{const t=performance.now();
            for(const q of ['장','장포','유','유비','보좌','안행','관우','공','조','여','강','강유']){
                lookup.value=q;lookup.dispatchEvent(new Event('input',{bubbles:true}));
                $('matches').getBoundingClientRect();
            }return (performance.now()-t)/12})()""")
        print('CPU x4, 1000 owned search mean',round(ms,1),'ms',flush=True)
    finally:
        call('Emulation.setCPUThrottlingRate',rate=1)

def verify_zoom(call,js,wait,go,shot):
    # 640 physical pixels / 2 = 320 CSS px. Also exercise independent 200% text sizing.
    call('Emulation.setDeviceMetricsOverride',width=320,height=520,deviceScaleFactor=2,mobile=False)
    js("""loadScene('01',true);roster.value='노숙(1) 노숙(2) 금환삼결 대래동주 관우';
       roster.dispatchEvent(new Event('input',{bubbles:true}));count.value='1';
       for(const i of readRoster().ids)updatePin(i,1);$('run').click()""")
    wait("!pending && !!report && !!document.querySelector('.seat')")
    for scale in (100,200):
        js(f"document.documentElement.style.fontSize='{scale}%';document.querySelector('.lineup').scrollIntoView({{block:'center'}})")
        shot('long-names-'+str(scale))
        assert js("""['노숙(1)','노숙(2)','금환삼결','대래동주'].every(n=>document.querySelector('#work').textContent.includes(n)) &&
            [...document.querySelectorAll('.seat strong,.seat .holdmark')].every(e=>e.scrollWidth<=e.clientWidth+1)""")
    js("$('edit').click();lookup.value='노숙';lookup.dispatchEvent(new Event('input'));$('matches').scrollIntoView({block:'center'})")
    shot('name-search')
    assert js("document.getElementById('matches').textContent.includes('노숙(2)')")
    js("$('dexLink').click()")
    wait("!$('dex').hidden && !!document.querySelector('.dxwho')")
    js("$('dxQ').value='노숙';$('dxQ').dispatchEvent(new Event('input',{bubbles:true}))")
    wait("document.querySelector('.dxwho')?.textContent.includes('노숙')")
    assert js("""[...document.querySelectorAll('.dxwho')].every(n=>n.textContent.includes('1집단')) &&
        document.querySelectorAll('.dxwho').length===2""")
    assert js("""(()=>{const c=document.createElement('span');$('dex').append(c);
        c.className='t-gold';const gold=getComputedStyle(c).color;c.className='t-red';
        const red=getComputedStyle(c).color;c.remove();
        return gold==='rgb(133, 83, 9)' && red==='rgb(172, 67, 37)'})()""")
    js("document.querySelector('.dxwho').scrollIntoView({block:'center'})")
    shot('catalog-large')
    go('/San14Tool/',"document.querySelectorAll('#rows tr').length===7")
    js("document.documentElement.style.fontSize='200%';document.getElementById('query').value='노숙';document.getElementById('query').dispatchEvent(new Event('input'))")
    shot('home-large')
    assert js("""['노숙(1)','노숙(2)'].every(n=>document.querySelector('#rows').textContent.includes(n))""")
    print('200% scale, larger text, disambiguated officer names, teams and route changes OK',flush=True)

def verify_offline(call,js,wait,path):
    call('Emulation.setDeviceMetricsOverride',width=390,height=844,deviceScaleFactor=1,mobile=True)
    call('Page.navigate',url=path.as_uri())
    wait("location.protocol==='file:' && document.readyState==='complete' && typeof searchOfficers==='function'")
    assert js("!document.querySelector('script[src],link[rel=stylesheet]') && !!$('backupBtn')")
    assert js("""(()=>{
      for(const s of ['01','06']){
        scene.value=s;
        for(const q of ['','#147','장포(2)','노숙','관우','劉','보좌','어린','장 안행','신장','강장','여','여포 방원']){
          const actual=searchOfficers(q);
          const words=q.split(' ').filter(Boolean);
          const expected=rosterOrder.filter(i=>words.every(term=>/^#?[0-9]+$/.test(term)?
              Number(term.replace('#',''))===i:who(i).includes(term)||officers[i].jpName?.includes(term)||
              scenarioTraits(i).some(t=>t.name.includes(term))||officers[i].formations.some(f=>f.ko?.includes(term))));
          const rank=i=>who(i)===words[0]?0:who(i).startsWith(words[0])?1:2;
          if(words.length)expected.sort((a,b)=>rank(a)-rank(b));
          if(JSON.stringify(expected)!==JSON.stringify(actual))return false;
        }
      }
      scene.value='01';return true;
    })()""")
    js("""roster.value='관우 유비 장비';roster.dispatchEvent(new Event('input',{bubbles:true}));
          $('run').click()""")
    wait("!pending && !!report && $('work').innerText.includes('관우')")
    js("$('backupBtn').click()")
    assert js("$('backup').open && $('backupSummary').innerText.includes('3명')")
    print('Single offline file, solver, backup controls and search equivalence across scenarios OK',flush=True)
