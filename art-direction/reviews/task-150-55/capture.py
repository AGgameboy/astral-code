"""Require decoded and painted battle assets before accepting a capture."""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
import json
import os
from pathlib import Path
from threading import Thread
import traceback
import time
from urllib.parse import urlparse

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright, TimeoutError

INIT="""localStorage.setItem('astral137-astralSave', JSON.stringify({
  gem:3210,gold:1500,owned:{0:1,4:1,8:1,12:1},party:[0,4,8,12],
  levels:{},stage:45,pity:0,raidCleared:5,trialRaidProgress:{1:5,2:5}
}));"""
GROUPS={'enemy':'.enemy-art img','hand':'.hand img','ally':'.battle-team img'}
INSPECT="""groups=>{
  const rect=e=>{const r=e.getBoundingClientRect(); return [r.x,r.y,r.width,r.height];};
  const css=e=>{const s=getComputedStyle(e);return [s.display,s.visibility,s.opacity,s.backgroundImage,s.maskImage,s.transform];};
  const images=Object.fromEntries(Object.entries(groups).map(([group,selector])=>[group,
    [...document.querySelectorAll(selector)].map(e=>({url:e.currentSrc||e.src,complete:e.complete,
      width:e.naturalWidth,height:e.naturalHeight,rect:rect(e),css:css(e)}))]));
  const extra=[...document.querySelectorAll('.battle-arena *, .battle-board *, .battle-team *')].flatMap(e=>{
    const style=css(e); return style.slice(3,5).some(v=>v && v!=='none')
      ? [{tag:e.tagName,cls:String(e.className),style,rect:rect(e)}]:[];
  });
  return {images,extra,canvas:[...document.querySelectorAll('canvas')].map(e=>({class:e.className,
      size:[e.width,e.height],rect:rect(e),css:css(e)})),
    visibility:document.visibilityState,fonts:document.fonts.status,
    sw:navigator.serviceWorker?.controller?.scriptURL??null,frame:window.probeFrames??0,
    viewport:[innerWidth,innerHeight,devicePixelRatio], animations:document.getAnimations().length};
}"""
PREPARE="""async ({groups,milliseconds})=>{
  let timer;
  const read=img=>({src:img.currentSrc,width:img.naturalWidth,connected:img.isConnected});
  const nodes=Object.fromEntries(Object.entries(groups).map(([key,selector])=>[key,
    [...document.querySelectorAll(selector)]]));
  const result=Object.fromEntries(Object.entries(nodes).map(([key,images])=>[key,
    images.map(img=>({...read(img),status:'pending'}))]));
  try {
    const work=Object.entries(nodes).flatMap(([key,images])=>images.map(async(img,i)=>{
      const before=img.getAttribute('src');
      try {
        await img.decode();
        const observed=read(img);
        const unchanged=before===img.getAttribute('src');
        result[key][i]={...observed,status:observed.src&&observed.width&&observed.connected&&unchanged
          ?'ready':'invalid'};
      } catch(error) {
        result[key][i]={...read(img),status:'decode-error',detail:String(error)};
      }
    }));
    return await Promise.race([
      Promise.all(work).then(()=>({timeout:false,images:result})),
      new Promise(resolve=>{timer=setTimeout(()=>resolve({timeout:true,images:result}),milliseconds);})
    ]);
  } finally {clearTimeout(timer);}
}"""

MASK='.enemy-art img,.hand img,.battle-team img{visibility:hidden!important}'
MIN_VISIBLE_FRACTION=.05

class Quiet(SimpleHTTPRequestHandler):
    def __init__(self,*args,condition,**kwargs):
        self.condition=condition
        super().__init__(*args,**kwargs)

    def do_GET(self):
        target=urlparse(self.path).path
        if self.condition=='delayed' and '/art/' in target and target.endswith('.webp'):
            time.sleep(.3)
        if self.condition=='broken' and target.endswith('/art/enemies/0.webp'):
            self.send_error(404)
            return
        if self.condition=='deadline' and target.endswith('/art/enemies/0.webp'):
            time.sleep(12)
        super().do_GET()

    def log_message(self,*_):
        pass
    def copyfile(self,source,output):
        try:
            super().copyfile(source,output)
        except (BrokenPipeError,ConnectionResetError):
            pass

def shot(page,path):
    im=Image.open(BytesIO(page.screenshot(timeout=7000))).convert('RGB')
    if path:
        im.save(path,quality=74,optimize=True)
    return im

def compare(before,after,images):
    out={}
    for group,entries in images.items():
        changed=0
        total=0
        for entry in entries:
            x,y,w,h=entry['rect']
            box=(max(0,round(x+w*.2)),max(0,round(y+h*.2)),
                 min(after.width,round(x+w*.8)),min(after.height,round(y+h*.8)))
            if box[0]>=box[2] or box[1]>=box[3]:
                continue
            difference=ImageChops.difference(before.crop(box),after.crop(box))
            r,g,b=difference.split()
            histogram=ImageChops.lighter(ImageChops.lighter(r,g),b).histogram()
            changed+=sum(histogram[25:])
            total+=sum(histogram)
        out[group]={'different':changed,'pixels':total,'fraction':round(changed/total,4) if total else None}
    return out

def navigate(page,url):
    page.goto(url,wait_until='domcontentloaded',timeout=15000)
    assert page.evaluate('async()=>await saveReady')


def warm_context(context,url):
    page=context.new_page()
    try:
        navigate(page,url)
        active=page.evaluate("""async()=>await Promise.race([
          navigator.serviceWorker.ready.then(r=>r.active?.scriptURL||null),
          new Promise(resolve=>setTimeout(()=>resolve(null),10000))
        ])""")
        assert active,'Service Worker never activated'
        page.reload(wait_until='domcontentloaded')
        page.wait_for_function('Boolean(navigator.serviceWorker.controller)',timeout=8000)
        return active
    finally:
        page.close()


def verify_sources(case):
    snapshot=case['ready_state']['images']
    for group,images in case['decode']['images'].items():
        if not images:
            return 'missing-group'
        if any(i['status']!='ready' for i in images):
            return 'decode-error'
        if [i['src'] for i in images]!=[i['url'] for i in snapshot[group]]:
            return 'source-changed'
        if any(not image['width'] for image in snapshot[group]):
            return 'invalid-source'


def accepted_pixels(metrics):
    return all(group['fraction'] is not None and group['fraction']>=MIN_VISIBLE_FRACTION
               for group in metrics.values())


def run(context,label,version,scene,width,condition,repeat,url,out,budget):
    page=context.new_page()
    key=f'{version}-{label}-{width}-{scene}-{condition}-{repeat}'
    case=dict(engine=label,version=version,width=width,scene=scene,condition=condition,repeat=repeat,
              operation='not-run',asset_status='not-run',status='error',network=[],errors=[])
    page.on('response',lambda r:case['network'].append(
        [r.url,r.status,r.headers.get('content-type'),r.from_service_worker])
        if r.request.resource_type=='image' else None)
    page.on('requestfailed',lambda r:case['errors'].append([r.url,r.failure]))
    page.on('dialog',lambda d:d.dismiss())
    try:
        navigate(page,url)
        case['controller_at_start']=page.evaluate('navigator.serviceWorker?.controller?.scriptURL??null')
        if condition=='controlled' and not case['controller_at_start']:
            raise RuntimeError('No controller in controlled case')
        mode,n=('normal',1) if scene=='normal' else ('raid',12 if scene=='orba' else 18)
        page.evaluate("""async({n,mode})=>{
          go('stage');questMode=mode;
          // Reset only this test context before reusing a controlled cache.
          if(!await commitSave({...S,trial137:trialNew()})) throw Error('Fixture not saved');
          await trialStart(n,mode);
          if(B?.n!==n) throw Error('Sortie failed');
          if(mode==='raid'){B.wave=B.waves.length-1;loadWave();renderBattle();}
        }""",dict(n=n,mode=mode))
        case['initial']=page.evaluate(INSPECT,GROUPS)
        a=shot(page,out/f'{key}-initial.jpg')
        blank=None
        if condition=='blank':
            blank=page.add_style_tag(content='.enemy-art img{opacity:0!important}')
        started=time.monotonic()
        case['decode']=page.evaluate(PREPARE,dict(groups=GROUPS,milliseconds=budget))
        case['decode_ms']=round((time.monotonic()-started)*1000,1)
        case['ready_state']=page.evaluate(INSPECT,GROUPS)
        reason='decode-timeout' if case['decode']['timeout'] else verify_sources(case)
        if reason:
            case['asset_status']=reason
            case['status']=reason
            shot(page,out/f'{key}-failed.jpg')
            return case
        candidate=shot(page,None)
        # Visible-pixel check against an art-hidden reference. No layout changed.
        hidden=page.add_style_tag(content=MASK)
        try:
            reference=shot(page,None)
        finally:
            hidden.evaluate('el=>el.remove()')
        case['initial_pixels']=compare(a,reference,case['initial']['images'])
        metrics=compare(candidate,reference,case['ready_state']['images'])
        if not accepted_pixels(metrics):
            # Event-loop polling, without depending on rAF. Preserve the first
            # inadequate snapshot even if a later frame satisfies the check.
            candidate.save(out/f'{key}-first-pixel-failure.jpg',quality=74,optimize=True)
            retry_until=time.monotonic()+.8
            while not accepted_pixels(metrics) and time.monotonic()<retry_until:
                page.evaluate("()=>new Promise(resolve=>setTimeout(resolve,60))")
                candidate=shot(page,None)
                metrics=compare(candidate,reference,case['ready_state']['images'])
        case['accept_ms']=round((time.monotonic()-started)*1000,1)
        case['pixels']=metrics
        case['asset_status']='ready' if accepted_pixels(metrics) else 'pixel-failure'
        if blank:
            blank.evaluate('el=>el.remove()')
        if case['asset_status']!='ready':
            case['status']=case['asset_status']
            candidate.save(out/f'{key}-failed.jpg',quality=74,optimize=True)
            return case
        candidate.save(out/f'{key}-ready.jpg',quality=74,optimize=True)
        prior=page.evaluate('B.turn')
        try:
            page.get_by_role('button',name='パス',exact=True).click(timeout=6500)
            current=page.evaluate('B?.turn')
            case['operation']='advanced' if current==prior+1 else 'no-advance'
        except TimeoutError as error:
            case['operation']='click-timeout'
            case['click_error']=str(error)
        case['status']='pass' if case['operation']=='advanced' else case['operation']
        if case['status']!='pass':
            shot(page,out/f'{key}-operation-failed.jpg')
    except Exception as error:
        case['error']=repr(error)
        case['traceback']=traceback.format_exc()
        try:
            shot(page,out/f'{key}-exception.jpg')
        except Exception as capture_error:
            case['capture_error']=repr(capture_error)
    finally:
        page.close()
    return case


def main():
    p=argparse.ArgumentParser()
    p.add_argument('engine',choices=('chromium','wpe','gtk'))
    p.add_argument('out',type=Path)
    p.add_argument('roots',nargs='+')
    p.add_argument('--conditions',nargs='+',default=['cold','controlled','delayed'])
    p.add_argument('--widths',type=int,nargs='+',default=[320,390,768])
    p.add_argument('--scenes',nargs='+',default=['normal','orba','zephyra'])
    p.add_argument('--repeats',type=int,default=3)
    a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw,(a.out/'cases.jsonl').open('w',encoding='utf-8') as file:
        b=(pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
           if a.engine=='chromium' else pw.webkit.launch(
               executable_path=os.environ['ASTRAL_WEBKIT_EXECUTABLE'],headless=a.engine!='gtk'))
        print(a.engine,b.version,flush=True)
        for root in a.roots:
            version,directory=root.split('=',1)
            for condition in a.conditions:
                with ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=directory,
                                                               condition=condition)) as server:
                    Thread(target=server.serve_forever,daemon=True).start()
                    url=f'http://127.0.0.1:{server.server_port}/trial-137/?growthTrial=both&raidTrial=both'
                    for width in a.widths:
                        options=dict(viewport={'width':width,'height':844},device_scale_factor=1,
                                     reduced_motion='reduce',
                                     service_workers='allow' if condition=='controlled' else 'block')
                        cache=b.new_context(**options) if condition=='controlled' else None
                        if cache:
                            cache.add_init_script(INIT)
                            warm_context(cache,url)
                        try:
                            for scene in a.scenes:
                                for repeat in range(1,a.repeats+1):
                                    context=cache or b.new_context(**options)
                                    if not cache:
                                        context.add_init_script(INIT)
                                    try:
                                        result=run(context,a.engine,version,scene,width,condition,repeat,url,
                                                   a.out,125 if condition=='deadline' else 2200)
                                    finally:
                                        if not cache:
                                            context.close()
                                    print(json.dumps(result,ensure_ascii=False),file=file,flush=True)
                                    print(version,condition,width,scene,repeat,result['status'],flush=True)
                        finally:
                            if cache:
                                cache.close()
        b.close()


if __name__=='__main__':
    main()
