"""20-minute wall-clock lifecycle profile, in a disposable Chromium context."""
import json
import sys
import time
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from playwright.sync_api import sync_playwright

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'task-137'))
from build import build


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*_): pass


def run():
    output=HERE/'profile.json'
    with TemporaryDirectory() as temp:
        root=Path(temp)
        build(root)
        with ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=root)) as server:
            Thread(target=server.serve_forever,daemon=True).start()
            with sync_playwright() as p:
                browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
                context=browser.new_context(viewport={'width':390,'height':844},service_workers='block')
                page=context.new_page()
                page.goto(f'http://127.0.0.1:{server.server_port}/trial-137/')
                assert page.evaluate("async()=>await saveReady")
                page.evaluate("""()=>{
                  const pending=new Set(), later=window.setTimeout, cancel=window.clearTimeout;
                  window.setTimeout=(fn,delay,...args)=>{
                    if(delay!==620&&delay!==680)return later(fn,delay,...args);
                    const id=later((...values)=>{pending.delete(id);fn(...values)},delay,...args);
                    pending.add(id);return id;
                  };
                  window.clearTimeout=id=>{pending.delete(id);cancel(id)};
                  window.pendingTransitions=()=>pending.size;
                }""")
                cdp=context.new_cdp_session(page)
                cdp.send('Performance.enable')
                t=time.monotonic()
                samples=[]
                operations=0

                def take(label):
                    cdp.send('HeapProfiler.collectGarbage')
                    raw={m['name']:m['value'] for m in cdp.send('Performance.getMetrics')['metrics']}
                    samples.append(dict(label=label,elapsed=round(time.monotonic()-t,3),cycles=operations,
                        dom=cdp.send('Memory.getDOMCounters'),
                        metrics={k:raw[k] for k in ('JSHeapUsedSize','LayoutCount','LayoutDuration',
                                 'RecalcStyleDuration','TaskDuration') if k in raw},
                        residue=page.evaluate("""()=>({transitionTimers:pendingTransitions(),
                          clock:Boolean(B?.end && timer),canvas:document.querySelectorAll('.battle-effects').length,
                          ghosts:document.querySelectorAll('.ghost-returning,.panel-drag').length})""")))
                    output.write_text(json.dumps({'targetSeconds':1200,'operations':operations,
                        'samples':samples,'fps':None},indent=2)+'\n')
                    print(samples[-1],flush=True)

                take('start')
                middle=False
                while time.monotonic()-t<1200:
                    assert page.evaluate("""async()=>{
                      // Lab-only starter energy refill. Each actual start still writes its cost/ID.
                      go('stage');
                      if(!await commitSave({...S,trial137:{...trialNow(),energy:25}}))return false;
                      await start(1,'normal');
                      if(screen!=='battle'||!B.trialId)return false;
                      B.enemy=B.emax=10000; B.slots[0]=[0,0,6,6];resolve();
                      await new Promise(r=>setTimeout(r,180));
                      await finish(false,{damage:100,hit:80});
                      go('stage');
                      return !S.trial137.pending && !pendingTransitions();
                    }""")
                    operations+=1
                    if not middle and time.monotonic()-t>=600:
                        take('middle')
                        middle=True
                    page.wait_for_timeout(3800)
                take('end')
                page.wait_for_timeout(1500)
                take('settled')
                assert samples[-2]['elapsed']>=1200
                browser.close()
            server.shutdown()


if __name__=='__main__': run()
