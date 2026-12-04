"""Observe genuine Playwright click failures without changing the test outcome."""
import argparse
import json
import os
from pathlib import Path
import time

from playwright.sync_api import Locator, TimeoutError, sync_playwright
import original_flows

SAMPLE = """async el=>{
  const describe=e=>e && [e.tagName,e.id,e.className];
  const sample=()=>{
    const r=el.getBoundingClientRect(), s=getComputedStyle(el);
    return {box:[r.x,r.y,r.width,r.height],scroll:[scrollX,scrollY], viewport:[innerWidth,innerHeight],
      hit:describe(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)),
      ancestors:[el,...(function*(e){while(e.parentElement){e=e.parentElement;yield e;}})(el)]
        .map(e=>[describe(e),getComputedStyle(e).transform,getComputedStyle(e).transitionDuration]),
      visibility:s.visibility,display:s.display,pointerEvents:s.pointerEvents,
      animations:document.getAnimations().map(a=>[a.playState,describe(a.effect?.target)])};
  };
  let frames=0, wallSamples=[sample()];
  const start=Date.now();
  const tick=()=>{frames++;if(Date.now()-start<750)requestAnimationFrame(tick);};
  requestAnimationFrame(tick);
  for(let i=0;i<8;i++){await new Promise(r=>setTimeout(r,100));wallSamples.push(sample());}
  return {frames,wallSamples,documentVisibility:document.visibilityState,fonts:document.fonts.status,
      active:describe(document.activeElement),html:el.outerHTML};
}"""

def main():
    p=argparse.ArgumentParser()
    p.add_argument('site',type=Path)
    p.add_argument('out',type=Path)
    p.add_argument('--reduced-motion',action='store_true')
    p.add_argument('--headed',action='store_true')
    args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    real_click=Locator.click
    with sync_playwright() as pw:
        browser=pw.webkit.launch(executable_path=os.getenv('ASTRAL_WEBKIT_EXECUTABLE'),headless=not args.headed)
        print('engine',browser.version,flush=True)
        if args.reduced_motion:
            real_context=browser.new_context
            def new_context(**kw):
                return real_context(**{**kw,'reduced_motion':'reduce'})
            browser.new_context=new_context
        for width in (390,320,768):
            count=0
            def click(locator,*a,**kw):
                nonlocal count
                count+=1
                print(width,count,str(locator),flush=True)
                started=time.monotonic()
                try:
                    return real_click(locator,*a,**kw)
                except TimeoutError as exc:
                    print(width,'TIMEOUT',time.monotonic()-started,str(exc),flush=True)
                    try:
                        data=locator.evaluate(SAMPLE,timeout=3000)
                        (args.out/f'{width}-geometry.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
                        locator.page.screenshot(path=args.out/f'{width}-timeout.jpg',timeout=5000,quality=83)
                    except Exception as diagnostic:
                        print('diagnostic error',diagnostic,flush=True)
                    raise
            Locator.click=click
            previous=set(browser.contexts)
            try:
                original_flows.run(browser,args.site,width,None)
            except Exception as exc:
                print(width,'FAIL',repr(exc),flush=True)
            finally:
                Locator.click=real_click
                for context in set(browser.contexts)-previous:
                    context.close()
        browser.close()

if __name__=='__main__':
    main()
