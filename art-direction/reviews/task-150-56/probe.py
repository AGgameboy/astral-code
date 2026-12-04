"""Serial reproduction. All clicks use unmodified Playwright actionability."""
import argparse
from functools import partial
from http.server import ThreadingHTTPServer
import json
import os
from pathlib import Path
from threading import Thread
import time
from playwright.sync_api import sync_playwright, TimeoutError
from capture import INIT, Quiet, MASK, navigate, shot

OBSERVE="""()=>{
  const started=performance.now(), frames=[], events=[];
  const frame=now=>{frames.push(now-started);requestAnimationFrame(frame);};
  requestAnimationFrame(frame);
  for(const type of ['pointerdown','pointerup','mousedown','mouseup','click','touchstart','touchend']){
    document.addEventListener(type,e=>events.push({type,ms:performance.now()-started,
      trusted:e.isTrusted,target:e.target.closest('button')?.textContent.trim()??null}),{capture:true,passive:true});
  }
  window.observe=()=>({at:performance.now()-started,frames:[...frames],events:[...events]});
}"""
DOM="""()=>{
  const el=document.querySelector('.battle-confirm');
  const r=el?.getBoundingClientRect(), css=el&&getComputedStyle(el);
  const target=r&&document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);
  return {screen,turn:B?.turn,button:el?{text:el.textContent,rect:[r.x,r.y,r.width,r.height],
    disabled:el.disabled,visible:css.visibility,display:css.display,pointerEvents:css.pointerEvents,
    centerHits:target===el||el.contains(target)}:null, visibility:document.visibilityState,
    animationCount:document.getAnimations().length,...window.observe()};
}"""

def load_sample():
    result={}
    for path in ('/proc/loadavg','/sys/fs/cgroup/cpu.stat','/sys/fs/cgroup/cpu.max'):
        try:
            result[path]=Path(path).read_text().strip()
        except OSError:
            result[path]=None
    return result

def run(browser, engine, condition, action, repeat, root, out, plan):
    key=f'{engine}-{condition}-{action}-{repeat}'
    result=dict(engine=engine,condition=condition,action=action,repeat=repeat,browser=browser.version)
    result['load_before']=load_sample()
    handler=partial(Quiet,directory=root,condition=condition)
    with ThreadingHTTPServer(('127.0.0.1',0),handler) as server, browser.new_context(
          viewport={'width':plan['viewport'][0],'height':plan['viewport'][1]},
          reduced_motion='reduce',device_scale_factor=1,service_workers='block') as context:
        Thread(target=server.serve_forever,daemon=True).start()
        context.add_init_script(INIT)
        page=context.new_page()
        navigate(page,f'http://127.0.0.1:{server.server_port}/trial-137/?growthTrial=both&raidTrial=both')
        page.evaluate("""async()=>{go('stage');questMode='normal';
          if(!await commitSave({...S,trial137:trialNew()}))throw Error('fixture save');
          await trialStart(1,'normal');if(B?.n!==1)throw Error('sortie');}""")
        page.evaluate(OBSERVE)
        result['at_start']=page.evaluate(DOM)
        start=time.monotonic()
        if action!='none':
            shot(page,out/f'{key}-initial.jpg')
            if action=='reference':
                hidden=page.add_style_tag(content=MASK)
                try:
                    shot(page,out/f'{key}-reference.jpg')
                finally:
                    hidden.evaluate('e=>e.remove()')
            else:
                shot(page,out/f'{key}-second.jpg')
        remaining=plan['warmup_ms']/1000-(time.monotonic()-start)
        if remaining>0:
            time.sleep(remaining)
        result['before']=page.evaluate(DOM)
        begin=time.monotonic()
        try:
            page.get_by_role('button',name='パス',exact=True).click(timeout=plan['click_timeout_ms'])
            result['outcome']='returned'
        except TimeoutError as error:
            result['outcome']='timeout'
            result['error']=str(error)
        result['click_ms']=round((time.monotonic()-begin)*1000,1)
        result['after']=page.evaluate(DOM)
        result['load_after']=load_sample()
        if result['outcome']=='returned':
            result['outcome']='pass' if result['after']['turn']==result['before']['turn']+1 else 'no-advance'
        shot(page,out/f'{key}-after.jpg')
    return result

def main():
    p=argparse.ArgumentParser()
    p.add_argument('engine',choices=('wpe','gtk','chromium'))
    p.add_argument('root',type=Path)
    p.add_argument('out',type=Path)
    args=p.parse_args()
    plan=json.loads(Path(__file__).with_name('plan.json').read_text())
    args.out.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw,(args.out/'results.jsonl').open('w') as f:
        b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']) if args.engine=='chromium' else pw.webkit.launch(
            executable_path=os.environ['ASTRAL_WEBKIT_EXECUTABLE'],headless=args.engine!='gtk')
        actions=plan['before_click']
        for condition in plan['conditions']:
            for i in range(plan['repeats']):
                for action in actions[i:]+actions[:i]:
                    r=run(b,args.engine,condition,action,i+1,args.root,args.out,plan)
                    print(json.dumps(r,ensure_ascii=False),file=f,flush=True)
                    print(args.engine,condition,action,i+1,r['outcome'],flush=True)
        b.close()

if __name__=='__main__':
    main()
