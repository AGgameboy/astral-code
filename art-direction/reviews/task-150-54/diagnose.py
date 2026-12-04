"""Capture assets, network, and visible-pixel evidence without editing the game."""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
import json
import os
from pathlib import Path
from threading import Thread
import traceback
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
WAIT="""async groups=>{
  const images=Object.values(groups).flatMap(selector=>[...document.querySelectorAll(selector)]);
  return await Promise.all(images.map(async img=>{
    const result=await Promise.race([img.decode().then(()=>'ok',e=>String(e)),
      new Promise(resolve=>setTimeout(()=>resolve('decode timeout'),1500))]);
    return {url:img.currentSrc||img.src,result,width:img.naturalWidth};
  }));
}"""
CODEC="""async ()=>{
  const files=['art/panels/0.webp','art/units/0.webp','icon-192.png'];
  return await Promise.all(files.map(async file=>{
    const img=new Image();img.src=file;
    const result=await Promise.race([img.decode().then(()=>'ok',e=>String(e)),
      new Promise(resolve=>setTimeout(()=>resolve('timeout'),1500))]);
    let pixel=null;
    if(img.naturalWidth){
      const canvas=document.createElement('canvas');canvas.width=canvas.height=1;
      const ctx=canvas.getContext('2d');ctx.drawImage(img,0,0,1,1);
      pixel=[...ctx.getImageData(0,0,1,1).data];
    }
    return {file,result,width:img.naturalWidth,pixel};
  }));
}"""

class Quiet(SimpleHTTPRequestHandler):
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
        im.save(path,quality=83,optimize=True)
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

def boot(page,url,engine,cache):
    page.goto(url,wait_until='domcontentloaded',timeout=12000)
    assert page.evaluate('async()=>await saveReady')
    if cache=='controlled':
        ready=page.evaluate("""async()=>await Promise.race([
          navigator.serviceWorker.ready.then(x=>x.active?.scriptURL||null),
          new Promise(r=>setTimeout(()=>r(null),4000))])""")
        page.reload(wait_until='domcontentloaded')
        assert page.evaluate('async()=>await saveReady')
        return ready

def run(browser, label, site, url, width, scene, cache, out):
    case={'engine':label,'browser':browser.version,'site':site,'width':width,'scene':scene,'cache_mode':cache,
          'network':[],'errors':[],'js_errors':[]}
    query='?growthTrial=both&raidTrial=both'
    with browser.new_context(viewport={'width':width,'height':844},device_scale_factor=1,
                             reduced_motion='reduce') as context:
        context.add_init_script(INIT)
        page=context.new_page()
        page.on('response',lambda r: case['network'].append(
            [urlparse(r.url).path,r.status,r.headers.get('content-type'),r.from_service_worker])
            if r.request.resource_type=='image' else None)
        page.on('requestfailed',lambda request: case['errors'].append([request.url,request.failure]))
        page.on('pageerror',lambda error:case['js_errors'].append(str(error)))
        page.on('dialog',lambda dialog:dialog.dismiss())
        prefix=f'{site}-{label}-{width}-{scene}-{cache}'
        case['sw_ready']=boot(page,url+query,label,cache)
        page.evaluate("""()=>{window.probeFrames=0; const f=()=>{window.probeFrames++;requestAnimationFrame(f);};
          requestAnimationFrame(f);}""")
        mode,stage=('normal',1) if scene=='normal' else ('raid',12 if scene=='orba' else 18)
        # Use the regular sortie transaction for every scene. Absolutes deliberately
        # jump to final wave after sortie as a synthetic screenshot fixture.
        page.evaluate("""async({mode,stage})=>{
          go('stage');questMode=mode;
          await trialStart(stage,mode);
          if(B?.n!==stage)throw Error('sortie failed');
          if(mode==='raid'){B.wave=B.waves.length-1;loadWave();renderBattle();}
        }""",dict(mode=mode,stage=stage))
        case['initial']=page.evaluate(INSPECT,GROUPS)
        first=shot(page,out/f'{prefix}-initial.jpg')
        case['first_frame']=page.evaluate(INSPECT,GROUPS)
        case['decode']=page.evaluate(WAIT,GROUPS)
        page.evaluate("()=>new Promise(r=>setTimeout(r,650))")
        delayed=shot(page,out/f'{prefix}-decoded.jpg')
        case['decoded_frame']=page.evaluate(INSPECT,GROUPS)
        # Only a reference capture uses injected CSS. Removing it restores the
        # original page; ordinary screenshots and interaction are untouched.
        hidden=page.add_style_tag(content='.enemy-art img,.hand img,.battle-team img{visibility:hidden!important}')
        negative=shot(page,None)
        hidden.evaluate('node=>node.remove()')
        case['visible_initial']=compare(first,negative,case['initial']['images'])
        case['visible_delayed']=compare(delayed,negative,case['decoded_frame']['images'])
        if width==390:
            negative.save(out/f'{prefix}-hidden-reference.jpg',quality=83,optimize=True)
            case['codec']=page.evaluate(CODEC)
        case['sw_state']=page.evaluate("""async()=>({
          active:(await navigator.serviceWorker?.getRegistration())?.active?.scriptURL??null,
          control:navigator.serviceWorker?.controller?.scriptURL??null,
          cacheNames:await caches.keys(),
          cachedPanel:!!(await caches.match('art/panels/0.webp'))
        })""")
        before=page.evaluate('({turn:B.turn,hp:B.hp,screen})')
        case['before_operation']=before
        try:
            page.get_by_role('button',name='パス',exact=True).click(timeout=6500)
            case['after_operation']=page.evaluate('({turn:B?.turn,hp:B?.hp,screen})')
            case['click']='advanced' if case['after_operation']['turn']>before['turn'] else 'no advance'
            if case['after_operation']['screen']=='battle':
                page.evaluate(WAIT,GROUPS)
                shot(page,out/f'{prefix}-after-pass.jpg' if width==390 else None)
        except TimeoutError as error:
            case['click']='timeout'
            case['click_error']=str(error)
            case['after_operation']=page.evaluate('({turn:B?.turn,hp:B?.hp,screen})')
    return case

def main():
    p=argparse.ArgumentParser()
    p.add_argument('engine',choices=('chromium','wpe','gtk'))
    p.add_argument('out',type=Path)
    p.add_argument('roots',nargs='*',help='label=/path to site root')
    p.add_argument('--widths',type=int,nargs='+',default=[320,390,768])
    p.add_argument('--scenes',nargs='+',default=['normal','orba','zephyra'])
    p.add_argument('--cold-only',action='store_true')
    a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw,(a.out/'cases.jsonl').open('w',encoding='utf-8') as file:
        if a.engine=='chromium':
            browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
        else:
            browser=pw.webkit.launch(executable_path=os.environ['ASTRAL_WEBKIT_EXECUTABLE'],headless=a.engine!='gtk')
        print(a.engine,browser.version,flush=True)
        for item in a.roots:
            label,root=item.split('=',1)
            with ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=root)) as server:
                Thread(target=server.serve_forever,daemon=True).start()
                url=f'http://127.0.0.1:{server.server_port}/trial-137/'
                for width in a.widths:
                    for scene in a.scenes:
                        for cache in (('cold','controlled') if width==390 and not a.cold_only else ('cold',)):
                            try:
                                case=run(browser,a.engine,label,url,width,scene,cache,a.out)
                            except Exception as error:
                                case=dict(engine=a.engine,site=label,width=width,scene=scene,cache_mode=cache,
                                          failure=repr(error),traceback=traceback.format_exc())
                            print(label,width,scene,cache,case.get('failure',case.get('click')),flush=True)
                            print(json.dumps(case,ensure_ascii=False),file=file,flush=True)
        browser.close()

if __name__=='__main__':
    main()
