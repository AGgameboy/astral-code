"""Capture a test-only field comparison against the actual battle renderer."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright


root = Path(__file__).resolve().parents[1]
output = root / 'art-direction/reviews/task-056d/field'
routes = {
    'orba': ['海底遺跡入口','水没回廊','深海神殿','最深部の門','深鐘の聖域'],
    'zephyra': ['峡谷入口','岩裾の路','風見橋','峡谷の稜線','裂帆の巣'],
}


class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


server = ThreadingHTTPServer(('127.0.0.1', 0), partial(Handler, directory=root))
Thread(target=server.serve_forever, daemon=True).start()
url = f'http://127.0.0.1:{server.server_port}'
apply_field = """({biome,mode,stage})=>{
  const region=document.querySelector('.enemy-art');
  region.classList.add('field-demo');
  if(B.wave)region.classList.add('field-arrival');
  Object.assign(region.dataset,{biome,mode,boss:String(B.wave===4),location:stage});
  region.style.setProperty('--side', (18+B.wave*4)+'%');
  for(const layer of ['space','shadow','mist']){
    const node=document.createElement('span');
    node.className='field-'+layer;
    node.setAttribute('aria-hidden','true');
    region.append(node);
  }
}"""
metrics = []
with sync_playwright() as runner:
    browser = runner.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for width,height in ((320,568),(390,844)):
        for boss,biome in ((1,'orba'),(2,'zephyra')):
            page = browser.new_page(viewport={'width':width,'height':height}, has_touch=True, is_mobile=True)
            page.goto(url)
            assert page.evaluate('saveReady')
            page.add_style_tag(path=str(output/'prototype.css'))
            page.evaluate("()=>{S.stage=45;S.trialRaidProgress={1:6,2:6}}")
            for mode in ('composite','separate'):
                page.evaluate("(id)=>start(id,'raid')",6*boss+6)
                for wave,stage in enumerate(routes[biome]):
                    page.evaluate("B.hand=[1,2,3,4,5];renderBattle()")
                    panel = page.locator('.hand').bounding_box()
                    hp = page.locator('.arena-enemy').inner_text()
                    assert page.locator('#clock').inner_text() == '5.00'
                    page.evaluate(apply_field,{'biome':biome,'mode':mode,'stage':stage})
                    page.locator('.dedicated-raid-art > img').evaluate("image=>image.decode()")
                    assert page.locator('.hand').bounding_box() == panel
                    assert page.locator('.arena-enemy').inner_text() == hp
                    assert page.locator('#clock').inner_text() == '5.00'
                    if wave == 4:
                        span = page.evaluate("""async()=>{
                          const timestamps=[];
                          while(timestamps.length<16)timestamps.push(await new Promise(requestAnimationFrame));
                          return (timestamps.at(-1)-timestamps[0])/15;
                        }""")
                        metrics.append({'width':width,'boss':biome,'mode':mode,'meanFrameMs':span})
                        page.screenshot(path=str(output/f'{biome}-{mode}-{width}.jpg'),quality=86)
                    elif mode=='separate' and width==320:
                        page.screenshot(path=str(output/f'{biome}-approach-{wave+1}.jpg'),quality=86)
                    if wave < 4:
                        page.evaluate("async()=>{await finish(true,{});nextRaidWave()}")
                if mode == 'separate':
                    page.emulate_media(reduced_motion='reduce')
                    assert page.locator('.dedicated-raid-art').evaluate("i=>getComputedStyle(i).animationName") == 'none'
                    page.locator('[data-hand="0"]').tap()
                    page.locator('[data-slot="0"]').tap()
                    assert page.evaluate("B.slots[0].includes(1)")
            page.close()
        print(width,'PASS two biomes, five waves, both modes, input, HP, timer and reduced motion',flush=True)
    browser.close()
(output/'measurements.json').write_text(json.dumps(metrics,indent=2)+'\n')
