"""Capture a test-only field comparison against the actual battle renderer."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from io import BytesIO
from PIL import Image
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright


root = Path(__file__).resolve().parents[1]
output = root / 'art-direction/reviews/task-056e'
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
def capture(page):
    return Image.open(BytesIO(page.screenshot())).convert('RGB')


metrics = []
with sync_playwright() as runner:
    browser = runner.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for width,height in ((320,568),(390,844)):
        for boss,biome in ((1,'orba'),(2,'zephyra')):
            page = browser.new_page(viewport={'width':width,'height':height}, has_touch=True, is_mobile=True)
            page.goto(url)
            assert page.evaluate('saveReady')
            page.add_style_tag(path=str(output/'field.css'))
            page.add_script_tag(path=str(output/'field.js'))
            page.evaluate("()=>{S.stage=45;S.trialRaidProgress={1:6,2:6}}")
            for mode in ('composite','layers'):
                page.evaluate("(id)=>start(id,'raid')",6*boss+6)
                frames = []
                durations = []
                page.evaluate('B.hp-=1;B.skillUsedAt[0]=1')
                for wave,stage in enumerate(routes[biome]):
                    page.evaluate("B.hand=[1,2,3,4,5];renderBattle()")
                    panel = page.locator('.hand').bounding_box()
                    hp = page.locator('.arena-enemy').inner_text()
                    assert page.locator('#clock').inner_text() == '5.00'
                    page.evaluate('reviewField',{'biome':biome,'mode':mode,'stage':stage,'wave':wave})
                    page.locator('.dedicated-raid-art > img').evaluate("image=>image.decode()")
                    assert page.locator('.hand').bounding_box() == panel
                    assert page.locator('.arena-enemy').inner_text() == hp
                    assert page.locator('#clock').inner_text() == '5.00'
                    assert page.evaluate("B.hp===B.max-1 && B.skillUsedAt[0]===1")
                    if mode=='layers':
                        animation = page.locator('.dedicated-raid-art')
                        for position in ((0,115,230) if wave else (230,)):
                            animation.evaluate(" (i,t)=>{for(const a of i.getAnimations()){a.pause();a.currentTime=t}}",position)
                            frames.append(capture(page))
                            durations.append(115 if position < 230 else 550)
                    if wave == 4:
                        span = page.evaluate("""async()=>{
                          const timestamps=[];
                          while(timestamps.length<16)timestamps.push(await new Promise(requestAnimationFrame));
                          return (timestamps.at(-1)-timestamps[0])/15;
                        }""")
                        metrics.append({'width':width,'boss':biome,'mode':mode,'meanFrameMs':span})
                        page.screenshot(path=str(output/f'{biome}-{mode}-{width}.jpg'),quality=86)
                    if wave < 4:
                        page.evaluate("async()=>{await finish(true,{});nextRaidWave()}")
                if mode == 'layers':
                    durations[-1] = 900
                    frames[0].save(output/f'{biome}-route-{width}.gif',save_all=True,
                                   append_images=frames[1:],duration=durations,loop=0,optimize=True)
                    page.emulate_media(reduced_motion='reduce')
                    assert page.locator('.dedicated-raid-art').evaluate("i=>getComputedStyle(i).animationName") == 'none'
                    page.evaluate('reviewField',{'biome':biome,'mode':mode,'stage':stage,'wave':4,'hasForeground':False})
                    assert page.locator('.field-review').get_attribute('data-mode') == 'composite'
                    assert page.locator('.field-review [data-field-layer="space"]').count() == 0
                    assert page.locator('.field-review .dedicated-raid-art > img').evaluate('image=>image.naturalWidth') > 0
                    page.emulate_media(reduced_motion='no-preference')
                    page.evaluate('reviewField',{'biome':biome,'mode':mode,'stage':stage,'wave':4})
                    page.locator('[data-hand="0"]').tap()
                    page.locator('[data-slot="0"]').tap()
                    assert page.evaluate("B.slots[0].includes(1) && B.end>=performance.now()")
                    page.evaluate("go('stage')")
                    assert page.locator('.field-review').count() == 0
                    assert page.evaluate("!document.getAnimations().some(a=>a.animationName==='field-depth')")
            page.close()
        print(width,'PASS five waves, HP/recast, clock, input, fallback, reduced motion and cleanup',flush=True)
    browser.close()
(output/'measurements.json').write_text(json.dumps(metrics,indent=2)+'\n')
