"""Compare the two Pages candidates at real elapsed time on loopback Chromium."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
from threading import Thread
from time import monotonic, sleep

from playwright.sync_api import sync_playwright


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args):
        pass


INIT = """
(() => {
  const active = {timeout:new Set(),interval:new Set(),raf:new Set()};
  const nativeTimeout = window.setTimeout.bind(window);
  const nativeInterval = window.setInterval.bind(window);
  const nativeRaf = window.requestAnimationFrame.bind(window);
  window.setTimeout = (fn,ms,...args) => {
    const id=nativeTimeout((...values)=>{active.timeout.delete(id);fn(...values)},ms,...args);
    active.timeout.add(id);return id;
  };
  window.setInterval = (fn,ms,...args) => {
    const id=nativeInterval(fn,ms,...args);active.interval.add(id);return id;
  };
  window.requestAnimationFrame = fn => {
    const id=nativeRaf(now=>{active.raf.delete(id);fn(now)});
    active.raf.add(id);return id;
  };
  for (const [kind,method] of [['timeout','clearTimeout'],['interval','clearInterval'],['raf','cancelAnimationFrame']]) {
    const native=window[method].bind(window);
    window[method]=id=>{active[kind].delete(id);native(id)};
  }
  window.task059 = () => ({
    timers:Object.fromEntries(Object.entries(active).map(([key,value])=>[key,value.size])),
    visible:document.visibilityState,
    activeAnimations:document.getAnimations().filter(animation=>animation.playState==='running').length,
    images:[...document.images].filter(i=>i.complete&&i.naturalWidth>0).length,
    visibleImagePixelProxy:[...document.images].filter(i=>i.complete&&i.naturalWidth>0)
      .reduce((n,i)=>n+i.naturalWidth*i.naturalHeight,0),
    workers:navigator.serviceWorker.controller?.scriptURL??null
  });
})();
"""

FRAMES = """async () => {
  const frames=[];
  let last=await new Promise(requestAnimationFrame);
  for(let i=0;i<30;i++){
    const now=await new Promise(requestAnimationFrame); frames.push(now-last);last=now;
  }
  frames.sort((a,b)=>a-b);
  return {p50:frames[15],p95:frames[28],over32:frames.filter(x=>x>32).length};
}"""


def run(origin,version,reduced,duration,output, *, audio=False, trial=False, repeat=1):
    label=f'{version}-'+('low' if reduced else 'normal')
    if trial:
        label += f'-audio{int(audio)}-r{repeat}'
    filename=output/(label+'.jsonl')
    network=Counter()
    phases=Counter()
    with sync_playwright() as p, filename.open('w',buffering=1) as report:
        browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
        context=browser.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,
                                     reduced_motion='reduce' if reduced else 'no-preference')
        context.add_init_script(INIT)
        page=context.new_page()
        cdp=context.new_cdp_session(page)
        cdp.send('Performance.enable')
        cdp.send('Network.enable')
        cdp.on('Network.loadingFinished', lambda event: network.update(
            {'completed':1,'encodedBytes':round(event['encodedDataLength'])}))
        page.goto(origin+f'/playtest-{version}/')
        page.wait_for_function("navigator.serviceWorker.controller?.scriptURL.endsWith(VERSION)",timeout=90000)
        assert page.evaluate("""async()=>{
          await saveReady;
          return commitSave({...S,stage:45,pity:99,gem:50000,party:[3,7,11,15,19],
            owned:{3:1,7:1,11:1,15:1,19:1},levels:{3:30,7:30,11:30,15:30,19:30}});
        }""")
        def sample(tag,frames=False):
            values={x['name']:x['value'] for x in cdp.send('Performance.getMetrics')['metrics']}
            selected={key:values.get(key) for key in ('TaskDuration','ScriptDuration','JSHeapUsedSize','JSHeapTotalSize',
                                                      'Nodes','JSEventListeners','LayoutCount','RecalcStyleCount')}
            row={'seconds':round(monotonic()-started,2),'tag':tag,'metrics':selected,'network':dict(network),
                 'phases':dict(phases),'app':page.evaluate('task059()')}
            if frames:
                row['frames']=page.evaluate(FRAMES)
            report.write(json.dumps(row)+'\n')
        if trial:
            # Activate through an actual input gesture in both audio conditions.
            if not audio:
                page.evaluate("()=>{ for (const id of ['music-volume','effects-volume']) { "
                              "const input = document.getElementById(id); input.value=0; "
                              "input.dispatchEvent(new Event('input')); } }")
            page.locator('.home-settings').tap()
            page.locator('#close-settings').tap()
            page.evaluate("Math.random=(()=>{let seed=841;return()=>"
                          "((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296)})()")
        started=monotonic()
        sample('start',True)
        milestones=iter([m for m in (300,600,1200,1800) if m<duration]+[duration])
        deadline=next(milestones,None)
        turn=0
        while monotonic()-started<duration:
            phase=turn%4
            if phase in (0,1):
                mode='normal' if phase==0 else 'raid'
                page.evaluate("""mode=>{
                  go('stage');start(1,mode);
                  if(B && !B.finished) place([0],0);
                }""",mode)
                phases[mode]+=1
                sleep(6)
                page.evaluate("()=>{if(B && !B.finished && !B.end) place([1],1)}")
                sleep(4)
            elif phase==2:
                page.evaluate("go('home')")
                phases['home']+=1
                sleep(3)
                page.evaluate("go('gacha')")
                awaitable = """async()=>{
                  if (!S.summon) await pull(1);
                  else go('summon-result');
                  if (!S.summon) return;
                  await showSummonSeal(0);
                  if (!S.summon[0].opened) await showSummonIdentity(0);
                }"""
                page.evaluate(awaitable)
                phases['summon']+=1
                sleep(3)
                page.evaluate("""async()=>{
                  const dialog=$('unit-info');
                  if(dialog.open) dialog.close();
                  if(S.summon?.every(item=>item.opened)) await finishSummon();
                }""")
            else:
                page.evaluate("go('home')")
                sleep(2)
                sample('after-exit',True)
            turn+=1
            while deadline is not None and monotonic()-started>=deadline:
                sample(f'{deadline}s',True)
                if trial:
                    print(label, f'{deadline}s', flush=True)
                deadline=next(milestones,None)
        page.evaluate("go('home')")
        cover=context.new_page()
        cover.bring_to_front()
        sleep(3)
        sample('background')
        cover.close()
        page.bring_to_front()
        sleep(2)
        sample('resumed',True)
        browser.close()
    return label


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('directory',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--seconds',type=int,default=1800)
    parser.add_argument('--trial-060',action='store_true')
    parser.add_argument('--audio',type=int,choices=(0,1),default=0)
    parser.add_argument('--repeat',type=int,default=1)
    parser.add_argument('--versions',nargs='+',default=['058','060'])
    parser.add_argument('--modes',nargs='+',choices=('normal','low'),default=['normal','low'])
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=args.directory))
    Thread(target=server.serve_forever,daemon=True).start()
    origin=f'http://127.0.0.1:{server.server_port}'
    if args.trial_060:
        for repetition in range(1,args.repeat+1):
            versions = args.versions if repetition % 2 else args.versions[::-1]
            for mode in args.modes:
                for version in versions:
                    print('START',version,mode,'audio',args.audio,'run',repetition,flush=True)
                    print('PASS',run(origin,version,mode=='low',args.seconds,args.output,
                                     audio=bool(args.audio),trial=True,repeat=repetition),flush=True)
        server.shutdown()
        raise SystemExit
    with ThreadPoolExecutor(max_workers=4) as pool:
        futures=[pool.submit(run,origin,v,low,args.seconds,args.output)
                 for v in ('057s','058') for low in (False,True)]
        for future in futures:
            print('PASS',future.result(),flush=True)
