"""End-to-end test of the actual Pages artifact in a disposable Chromium profile."""
import argparse
import base64
import functools
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import subprocess
import tempfile
import threading
import time
from urllib.request import urlopen

from websockets.sync.client import connect


import sys
from urllib.parse import urlsplit

ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'apps/simcity/tests'))
from browser import check
from ux_checks import verify_map, verify_backups, measure, verify_zoom, verify_offline

def coexist(chrome, url, image=None, local=True):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
        proc=subprocess.Popen([str(chrome),'--headless=new','--disable-gpu','--disable-extensions',
            '--disable-background-networking','--no-first-run','--no-default-browser-check','--remote-debugging-port=0',
            '--user-data-dir='+profile,'about:blank'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        try:
            marker=Path(profile)/'DevToolsActivePort'
            deadline=time.monotonic()+25
            while time.monotonic()<deadline:
                try:
                    port=int(marker.read_text().splitlines()[0])
                    break
                except (OSError,ValueError,IndexError):
                    time.sleep(.1)
            else:
                raise TimeoutError('Chromium debugging port was not ready')
            endpoint=f'http://127.0.0.1:{port}'
            page=next(t for t in json.load(urlopen(endpoint+'/json/list')) if t['type']=='page')
            with connect(page['webSocketDebuggerUrl'],max_size=8_000_000) as ws:
                counter=0
                def call(method,**params):
                    nonlocal counter
                    counter+=1;ws.send(json.dumps(dict(id=counter,method=method,params=params)))
                    while True:
                        msg=json.loads(ws.recv(timeout=20))
                        if msg.get('id')!=counter:continue
                        if 'error' in msg:raise RuntimeError(msg['error'])
                        return msg['result']
                def js(code):
                    r=call('Runtime.evaluate',expression=code,returnByValue=True,awaitPromise=True)
                    if 'exceptionDetails' in r:raise RuntimeError(r['exceptionDetails'])
                    return r['result'].get('value')
                def wait(code):
                    end=time.monotonic()+30
                    while time.monotonic()<end:
                        try:
                            if js(code):return
                        except RuntimeError as exc:
                            # A legacy redirect can replace the document during this read.
                            # Retry only the readiness probe, never clicks or save operations.
                            problem=exc.args[0]
                            if not isinstance(problem,dict) or problem.get('code')!=-32000 or problem.get('message') not in (
                                'Inspected target navigated or closed','Execution context was destroyed.',
                                'Cannot find context with specified id'):
                                raise
                        time.sleep(.12)
                    raise AssertionError((code,js('document.body.innerText.slice(-1500)')))

                def size(w):
                    call('Emulation.setDeviceMetricsOverride',width=w,height=900 if w>680 else 844,deviceScaleFactor=1,mobile=w<=680)
                def go(path,ready):
                    call('Page.navigate',url=url+path)
                    wait("location.pathname==="+json.dumps(urlsplit(url+path).path)+" && document.readyState==='complete' && ("+ready+")")
                def shot(name):
                    js('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true))))')
                    width=js("innerWidth")
                    if image:
                        image.mkdir(exist_ok=True,parents=True)
                        (image/f'{name}-{width}.png').write_bytes(base64.b64decode(call('Page.captureScreenshot',format='png')['data']))
                    assert js('document.documentElement.scrollWidth<=innerWidth'),(name,width,js('document.documentElement.scrollWidth'))
                def restore():
                    wait("!document.getElementById('results').hidden && document.getElementById('progress').hidden && document.getElementById('work').innerText.includes('관우') && document.getElementById('scene').value==='01'")
                def route():
                    wait("document.querySelector('#routes small')?.textContent==='38칸'")
                size(1366)
                go('/San14Tool/',"document.querySelectorAll('#rows tr').length===7")
                shot('home')
                for w in (390,320):
                    size(w);shot('home')
                size(1366)
                js("document.getElementById('query').value='관우';document.getElementById('query').dispatchEvent(new Event('input'))")
                assert js("document.querySelector('#rows a')?.href.endsWith('#dex?id=147')")
                js("document.querySelector('#rows a').click()")
                wait("location.hash.includes('id=147') && document.getElementById('dxDetail')?.innerText.includes('관우')")
                shot('officer')
                for w in (390,320):
                    size(w);shot('officer')
                size(1366)
                if local: Handler.legacy=True
                go('/SAN14-Affinity/' if local else '/San14Tool/affinity/',"!!document.getElementById('roster')")
                shot('start')
                js("""(()=>{const box=document.getElementById('roster');box.value='관우 유비 장비';box.dispatchEvent(new Event('input',{bubbles:true}));document.getElementById('run').click()})()""")
                restore()
                shot('roster')
                go('/SAN14-Simcity/' if local else '/San14Tool/simcity/',"document.getElementById('originCity')?.options.length===51")
                js("document.getElementById('originCity').value=23037;document.getElementById('targetCity').value=22195;document.getElementById('addRoute').click()")
                route()
                if local: Handler.legacy=False
                initial=js("localStorage.getItem('san14-simcity:public-world:v2')")
                assert json.loads(initial)['version']==6
                go('/San14Tool/affinity/',"!!document.getElementById('roster')")
                restore()
                go('/San14Tool/simcity/',"document.getElementById('originCity')?.options.length===51")
                route()
                assert js("localStorage.getItem('san14-simcity:public-world:v2')")==initial
                shot('map')
                for w in (390,320):
                    size(w);shot('map')
                size(1366)
                print("Restored both apps on the new paths",flush=True)
                if local or args.redirects:
                    call('Page.navigate',url=url+'/SAN14-Affinity/?from=bookmark#dex?id=147')
                    wait("location.pathname==='/San14Tool/affinity/' && location.search==='?from=bookmark' && location.hash.includes('id=147') && document.getElementById('dxDetail')?.innerText.includes('관우')")
                    call('Page.navigate',url=url+'/SAN14-Simcity/')
                    wait("location.pathname==='/San14Tool/simcity/' && document.getElementById('originCity')?.options.length===51")
                    route()
                    print("Old bookmarks retained their destination, query and fragment",flush=True)
                # Only the active application may update its own saves.
                go('/San14Tool/affinity/',"!!document.getElementById('roster')")
                restore()
                js("document.getElementById('scene').value='06';document.getElementById('scene').dispatchEvent(new Event('change'))")
                wait("document.getElementById('progress').hidden && localStorage.getItem('san14:dispatch:v21.1:scene')==='06'")
                js("document.getElementById('scene').value='01';document.getElementById('scene').dispatchEvent(new Event('change'))")
                restore()
                assert js("localStorage.getItem('san14-simcity:public-world:v2')")==initial
                assert js("document.getElementById('mapLink').getAttribute('href')==='../simcity/'")
                before=js("localStorage.getItem('san14:dispatch:v21.1:01')")
                js("document.getElementById('mapLink').click()")
                wait("location.pathname==='/San14Tool/simcity/' && document.querySelector('#routes small')?.textContent==='38칸'")
                assert js("!location.search && !location.hash && localStorage.getItem('san14:dispatch:v21.1:01')") ==before
                size(390)
                go('/San14Tool/affinity/#dex?id=147',"document.querySelector('#dxDetail')?.innerText.includes('관우')")
                shot('detail')
                for w in (390,320,768):
                    size(w)
                    go('/San14Tool/affinity/',"!!document.getElementById('roster')")
                    restore()
                    shot('formation')
                print("Independent map, rosters, scenarios, mobile views OK",flush=True)
                verify_map(call,js,wait,go,shot)
                verify_backups(call,js,wait,go,shot,size,Path(profile)/'backups')
                if args.perf:measure(call,js,go,size)
                verify_zoom(call,js,wait,go,shot)
                if local:
                    offline=Path(profile)/'offline.html'
                    subprocess.run(['node','apps/affinity/scripts/standalone.cjs',str(offline)],cwd=ROOT,check=True)
                    verify_offline(call,js,wait,offline)
        finally:
            proc.terminate()
            proc.wait(timeout=10)

class Handler(SimpleHTTPRequestHandler):
    legacy=False
    failures=[]
    def end_headers(self):
        self.send_header('Cache-Control','no-store')
        super().end_headers()
    def translate_path(self,path):
        key,_,rest=urlsplit(path).path.lstrip('/').partition('/')
        if self.legacy:
            # The previous roots have one less path segment than the new URLs.
            if key in ('suite.css','suite.js','crest.svg'):
                return str(ROOT/'_site'/key)
            key={'SAN14-Affinity':'San14Tool/affinity','SAN14-Simcity':'San14Tool/simcity'}.get(key,key)
        if key in ('SAN14-Affinity','SAN14-Simcity'):
            return str(ROOT/'redirects'/key/'index.html')
        return super().translate_path('/'+key.removeprefix('San14Tool')+'/'+rest)
    def log_message(self,*_): pass
    def log_request(self,code="-",size="-"):
        if int(code)>=400 and self.path!='/favicon.ico': Handler.failures.append([self.path,code])
    def handle(self):
        try: super().handle()
        except ConnectionResetError: pass

def run(base):
    coexist(args.chrome,base,args.shots,not args.live)
    if not args.quick:check(args.chrome,base+'/San14Tool/simcity/')
    assert not Handler.failures,Handler.failures

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--chrome',type=Path,required=True)
    parser.add_argument('--live',action='store_true')
    parser.add_argument('--redirects',action='store_true')
    parser.add_argument('--quick',action='store_true')
    parser.add_argument('--perf',action='store_true')
    parser.add_argument('--shots',type=Path)
    args=parser.parse_args()
    if args.live:run('https://seraveist.github.io')
    else:
        with ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(ROOT/'_site'))) as server:
            threading.Thread(target=server.serve_forever,daemon=True).start()
            try:run(f'http://127.0.0.1:{server.server_port}')
            finally:server.shutdown()
