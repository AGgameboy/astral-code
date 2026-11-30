"""Compare the opt-in Orba scene in the game, including focal crops, motion and cold-image fallback."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
import json
import os
import subprocess
from pathlib import Path
from threading import Thread

from PIL import Image, ImageDraw, ImageOps
from playwright.sync_api import sync_playwright


root = Path(__file__).resolve().parents[1]
baseline_ref = os.environ.get('ORBA_COMPARISON_REF')
baseline_css = subprocess.check_output(['git','show',f'{baseline_ref}:ui.css'],cwd=root) if baseline_ref else None
out = root/'art-direction/reviews'/('task-056i' if baseline_css else 'task-056h')
out.mkdir(parents=True,exist_ok=True)
metrics = []


class Handler(SimpleHTTPRequestHandler):
    def log_message(self,*args):
        pass


server = ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=root))
Thread(target=server.serve_forever,daemon=True).start()
url = f'http://127.0.0.1:{server.server_port}'
setup = """async()=>{
 await saveReady;S.stage=45;start(7,'raid');B.hp-=1;B.skillUsedAt[0]=1;
 await finish(true,{});nextRaidWave();B.hand=[1,2,3,4,5];renderBattle();
}"""
with sync_playwright() as runner:
    browser=runner.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for width,height in ((320,568),(390,844)):
        context=browser.new_context(viewport={'width':width,'height':height},has_touch=True,is_mobile=True,
                                    reduced_motion='reduce',service_workers='block')
        page=context.new_page()
        before={}
        frames=[]
        for mode in ('existing','trial'):
            page.goto(url+('/?orbaField=1' if mode=='trial' else '/'))
            page.evaluate(setup)
            page.locator('.raid-orba-base > img').evaluate('image=>image.decode()')
            if mode=='trial':
                page.locator('.orba-field-layers').wait_for(state='visible')
                assert not page.locator('.raid-orba-base').is_visible()
            else:
                assert page.locator('.orba-field-layers').count()==0
            sample=page.evaluate("""() => {
                const box=selector=>{const {x,y,width,height}=document.querySelector(selector).getBoundingClientRect();
                  return [x,y,width,height]};
                return {panels:box('.hand'),arena:box('.enemy-art'),clock:document.querySelector('#clock').textContent,
                  hp:B.hp,recast:skillRemaining(units[0]),wave:B.wave};
            }""")
            assert sample['clock']=='5.00' and sample['wave']==1
            if before:
                assert sample==before
                front=page.locator('.orba-field-foreground')
                bounds=front.bounding_box()
                metrics.append({'viewport':width,**sample,'foreground':bounds})
                for label,css in (
                    ('full','inset:48% auto auto 50%;width:min(94%, 142cqh);transform:translate(-50%,-50%)'),
                    *((str(r),f'inset:0 auto auto 50%;width:{r}%;transform:translateX(-50%)') for r in (70,80,90)),
                ):
                    front.evaluate('(image,css)=>image.style.cssText=css',css)
                    box=front.bounding_box()
                    arena=sample['arena']
                    crop=[max(0,arena[1]-box['y']),max(0,box['y']+box['height']-arena[1]-arena[3])]
                    metrics.append({'viewport':width,'candidate':label,'foreground':box,'cropTopBottom':crop})
                    page.screenshot(path=str(out/f'{label}-{width}.jpg'),quality=87)
                front.evaluate("image=>image.removeAttribute('style')")
            before=sample
            image=Image.open(BytesIO(page.screenshot())).convert('RGB')
            image.save(out/f'{mode}-{width}.jpg',quality=88,optimize=True)
            frames.append(image)
        frames[0].save(out/f'comparison-{width}.gif',save_all=True,append_images=frames[1:],
                       duration=[950,1050],loop=0,optimize=True)
        page.evaluate("renderBattle({damage:10})")
        front=page.locator('.orba-field-foreground')
        front.wait_for()
        assert front.evaluate("i=>getComputedStyle(i).animationName")=='none'
        page.emulate_media(reduced_motion='no-preference')
        moving=[]
        for effect,name in (({},'orba-hover'),({'hit':10},'orba-advance'),({'damage':10},'orba-recoil')):
            page.evaluate('renderBattle',effect)
            page.locator('.orba-field-layers').wait_for(state='visible')
            assert page.locator('.enemy-art').evaluate("i=>getComputedStyle(i).animationName")=='none'
            assert front.evaluate("i=>getComputedStyle(i).animationName").split(',')[0]==name
            assert page.locator('.orba-field-background').evaluate("i=>getComputedStyle(i).animationName")=='none'
            interval=page.evaluate("""async()=>{
              const times=[];while(times.length<16)times.push(await new Promise(requestAnimationFrame));
              return (times.at(-1)-times[0])/15;
            }""")
            metrics.append({'viewport':width,'animation':name,'meanFrameMs':interval})
            for position in ((0,2000,4000) if name=='orba-hover' else (0,80,165)):
                front.evaluate("(i,t)=>{for(const a of i.getAnimations()){a.pause();a.currentTime=t}}",position)
                moving.append(Image.open(BytesIO(page.screenshot())).convert('RGB'))
        moving[0].save(out/f'motion-{width}.gif',save_all=True,append_images=moving[1:],duration=150,loop=0,optimize=True)
        page.locator('[data-hand="0"]').tap()
        page.locator('[data-slot="0"]').tap()
        assert page.evaluate("B.slots[0].includes(1)&&B.end>performance.now()")
        page.evaluate("go('stage')")
        assert page.locator('.orba-field-layers').count()==0
        assert page.evaluate("!document.getAnimations().some(a=>a.animationName?.startsWith('orba-'))")
        page.evaluate(setup)
        page.evaluate("B.enemy=1;awakenRaid();renderBattle()")
        page.locator('.orba-field-layers[data-front="2"]').wait_for(state='visible')
        assert page.locator('.orba-field-foreground[src$="front-2.webp"]').count()==1
        for path in ('front-1','bg-base'):
            page.route(f'**/field-orba-{path}.webp',lambda request: request.abort())
            page.reload()
            page.evaluate(setup)
            page.locator('.raid-orba-base > img').evaluate('image=>image.decode()')
            assert page.locator('.raid-orba-base').is_visible()
            assert not page.locator('.orba-field-layers').is_visible()
            page.unroute(f'**/field-orba-{path}.webp')
        for tier, count in enumerate((2,3,3,4,5,5),1):
            page.evaluate("(tier)=>{S.trialRaidProgress={1:6};start(6+tier,'raid');B.hp=999;B.skillUsedAt[0]=1}",tier)
            assert page.evaluate('B.waves.length')==count
            for wave in range(count):
                front_id=wave+4 if wave<count-1 else 1
                page.locator(f'.orba-field-ready[data-front="{front_id}"]').wait_for(state='visible')
                assert page.evaluate("B.hp===999&&B.skillUsedAt[0]===1")
                assert page.locator('#clock').inner_text()=='5.00'
                if wave<count-1:
                    assert page.locator(f'.orba-field-depth[src$="bg-depth-{wave+1}.webp"]').count()==1
                    if wave==0:
                        assert page.locator('.orba-field-enter').count()==0
                    else:
                        assert page.locator('.orba-field-enter').evaluate('node=>getComputedStyle(node).animationDuration') == '0.23s'
                    page.evaluate("async()=>{await finish(true,{});nextRaidWave()}")
            page.evaluate("B.enemy=Math.floor(B.emax*.3);awakenRaid();renderBattle()")
            page.locator('.orba-field-ready[data-front="2"]').wait_for(state='visible')
            if tier==6:
                page.screenshot(path=str(out/f'awakened-{width}.jpg'),quality=86)
            if tier>=5:
                page.evaluate("B.enemy=Math.floor(B.emax*.1);awakenRaid();renderBattle()")
                page.locator('.orba-field-ready[data-front="3"]').wait_for(state='visible')
                if tier==6:
                    page.screenshot(path=str(out/f'final-{width}.jpg'),quality=86)
        pattern='**/field-orba-bg-depth-1.webp'
        page.route(pattern,lambda route: route.abort())
        page.reload()
        page.evaluate("async()=>{await saveReady;S.stage=45;start(7,'raid')}")
        page.locator('.orba-field-foreground').evaluate('image=>image.decode()')
        assert not page.locator('.orba-field-layers').is_visible()
        assert page.locator('.dedicated-raid-art').is_visible()
        page.unroute(pattern)
        sequences=[]
        bounds=[]
        arrivals=[]
        for mode in ('existing','trial'):
            if baseline_css:
                if mode=='existing':
                    page.route('**/ui.css*',lambda route: route.fulfill(body=baseline_css,content_type='text/css'))
                else:
                    page.unroute('**/ui.css*')
            page.goto(url+('/?orbaField=1' if mode=='trial' or baseline_css else '/'))
            page.evaluate("async()=>{await saveReady;S.stage=45;S.trialRaidProgress={1:6};Math.random=()=>.2;start(12,'raid')}")
            frames=[]
            frame_bounds=[]
            for wave in range(5):
                if mode=='trial' or baseline_css:
                    scene=page.locator('.orba-field-ready')
                    scene.wait_for(state='visible')
                    if wave and mode=='trial':
                        # Capture the real animation started by nextRaidWave before a steady-state screenshot.
                        scene.evaluate("node=>{for(const anim of node.getAnimations()){anim.pause();anim.currentTime=70}}")
                        arrivals.append(Image.open(BytesIO(page.screenshot())).convert('RGB'))
                    scene.evaluate("node=>{for(const anim of node.getAnimations())anim.finish()}")
                else:
                    page.locator('.dedicated-raid-art > img').evaluate('image=>image.decode()')
                frame_bounds.append(page.locator('.enemy-art').bounding_box())
                frames.append(Image.open(BytesIO(page.screenshot())).convert('RGB'))
                if wave<4:
                    page.evaluate("async()=>{await finish(true,{});nextRaidWave()}")
            if baseline_css:
                for threshold,front_id in ((.30,2),(.10,3)):
                    page.evaluate("(threshold)=>{B.enemy=Math.floor(B.emax*threshold);awakenRaid();renderBattle()}",threshold)
                    page.locator(f'.orba-field-ready[data-front="{front_id}"]').wait_for(state='visible')
                    frame_bounds.append(page.locator('.enemy-art').bounding_box())
                    frames.append(Image.open(BytesIO(page.screenshot())).convert('RGB'))
            bounds.append(frame_bounds)
            sequences.append(frames)
        pairs=[]
        for existing,trial in zip(*sequences):
            pair=Image.new('RGB',(width*2,height))
            pair.paste(existing,(0,0))
            pair.paste(trial,(width,0))
            pairs.append(pair)
        sequence=[pairs[0]]
        durations=[800]
        for wave,arrival in enumerate(arrivals,1):
            pair=Image.new('RGB',(width*2,height))
            pair.paste(sequences[0][wave],(0,0))
            pair.paste(arrival,(width,0))
            sequence.extend((pair,pairs[wave]))
            durations.extend((130,800))
        if baseline_css:
            sequence.extend(pairs[5:])
            durations.extend((800,800))
        sequence[0].save(out/f'five-waves-{width}.gif',save_all=True,append_images=sequence[1:],duration=durations,loop=0,optimize=True)
        stage_height=min(160,round(bounds[0][0]['height']))
        column_width=round(bounds[0][0]['width'])+8
        comparison=Image.new('RGB',(2*column_width,24+len(pairs)*(stage_height+5)),'#181724')
        title=ImageDraw.Draw(comparison)
        title.text((10,6),f'{width}px '+('056H / 056I (waves 1–5, awakened, final)' if baseline_css else 'existing / separate layers'),fill='white')
        for wave,(existing,trial) in enumerate(zip(*sequences)):
            for col,frame in enumerate((existing,trial)):
                box=bounds[col][wave]
                x,y,w,h=(round(box[key]) for key in ('x','y','width','height'))
                crop=frame.crop((x,y,x+w,y+h))
                crop.thumbnail((column_width,stage_height))
                comparison.paste(crop,(col*column_width+(column_width-crop.width)//2,24+wave*(stage_height+5)))
        comparison.thumbnail((1024,1024))
        comparison.save(out/f'five-waves-{width}.jpg',quality=88,optimize=True)
        context.close()
        # Exercise the real worker and both added files under offline battle conditions.
        context=browser.new_context(viewport={'width':width,'height':height},has_touch=True,is_mobile=True)
        page=context.new_page()
        page.goto(url+'/?orbaField=1')
        page.wait_for_function("navigator.serviceWorker.controller?.scriptURL.endsWith(VERSION)")
        assert page.evaluate("""async()=>{
          const c=await caches.open('astral-v'+VERSION.split('-')[0].replaceAll('.','')+'-test');
          return (await c.keys()).filter(k=>k.url.includes('/art/raids/field-orba-')).length===12;
        }""")
        context.set_offline(True)
        page.reload()
        page.evaluate(setup)
        page.locator('.orba-field-layers').wait_for(state='visible')
        context.close()
        print(width,'PASS six tiers, five-wave comparison, phases, HP/recast, arrival, controls, fallback and offline',flush=True)
    browser.close()
sheet=Image.new('RGB',(1024,640),'#181724')
labels=ImageDraw.Draw(sheet)
for i,(width,mode) in enumerate(((320,'existing'),(320,'trial'),(390,'existing'),(390,'trial'))):
    with Image.open(out/f'{mode}-{width}.jpg') as source:
        photo=ImageOps.contain(source,(250,603))
    sheet.paste(photo,(i*256+(256-photo.width)//2,24))
    labels.text((i*256+7,5),f'{width}px {mode}',fill='white')
sheet.save(out/'comparison.jpg',quality=89,optimize=True)
(out/'measurements.json').write_text(json.dumps(metrics,indent=2)+'\n')
