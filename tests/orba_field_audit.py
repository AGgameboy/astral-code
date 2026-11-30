"""Compare the opt-in Orba scene in the game, including cold-image fallback."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
import json
from pathlib import Path
from threading import Thread

from PIL import Image, ImageDraw, ImageOps
from playwright.sync_api import sync_playwright


root = Path(__file__).resolve().parents[1]
out = root/'art-direction/reviews/task-056f'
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
                x,y,w,h=sample['arena']
                assert bounds['x']>=x and bounds['y']>=y
                assert bounds['x']+bounds['width']<=x+w and bounds['y']+bounds['height']<=y+h
                metrics.append({'viewport':width,**sample,'foreground':bounds})
            before=sample
            image=Image.open(BytesIO(page.screenshot())).convert('RGB')
            image.save(out/f'{mode}-{width}.jpg',quality=88,optimize=True)
            frames.append(image)
        frames[0].save(out/f'comparison-{width}.gif',save_all=True,append_images=frames[1:],
                       duration=[950,1050],loop=0,optimize=True)
        page.locator('[data-hand="0"]').tap()
        page.locator('[data-slot="0"]').tap()
        assert page.evaluate("B.slots[0].includes(1)&&B.end>performance.now()")
        page.evaluate("B.enemy=1;awakenRaid();renderBattle()")
        assert page.locator('.orba-field-layers').count()==0
        assert page.locator('.enemy img[src$="trial-orba-2.webp"]').count()==1
        for path in ('front-1','bg-base'):
            page.route(f'**/field-orba-{path}.webp',lambda request: request.abort())
            page.reload()
            page.evaluate(setup)
            page.locator('.raid-orba-base > img').evaluate('image=>image.decode()')
            assert page.locator('.raid-orba-base').is_visible()
            assert not page.locator('.orba-field-layers').is_visible()
            page.unroute(f'**/field-orba-{path}.webp')
        context.close()
        # Exercise the real worker and both added files under offline battle conditions.
        context=browser.new_context(viewport={'width':width,'height':height},has_touch=True,is_mobile=True)
        page=context.new_page()
        page.goto(url+'/?orbaField=1')
        page.wait_for_function("navigator.serviceWorker.controller?.scriptURL.endsWith(VERSION)")
        assert page.evaluate("""async()=>{
          const c=await caches.open('astral-v0152-test');
          return !!await c.match('art/raids/field-orba-front-1.webp')&&!!await c.match('art/raids/field-orba-bg-base.webp');
        }""")
        context.set_offline(True)
        page.reload()
        page.evaluate(setup)
        page.locator('.orba-field-layers').wait_for(state='visible')
        context.close()
        print(width,'PASS same battle, HP, recast, timing, touch, individual failure, awakening and offline',flush=True)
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
