"""Verify the opt-in Zephyra battle field at both mobile sizes."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
from pathlib import Path
from threading import Thread

from PIL import Image, ImageDraw, ImageOps
from playwright.sync_api import sync_playwright


root = Path(__file__).resolve().parents[1]
out = root/'art-direction/reviews/task-056j'


class Handler(SimpleHTTPRequestHandler):
    def log_message(self,*args):
        pass


server = ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=root))
Thread(target=server.serve_forever,daemon=True).start()
url = f'http://127.0.0.1:{server.server_port}'
advance = "async()=>{await finish(true,{});nextRaidWave()}"
initialize = """async()=>{
  await saveReady; S.stage=45; S.trialRaidProgress={1:6,2:6};
  Math.random=()=>.2;
}"""


def capture(page):
    box = page.locator('.enemy-art').bounding_box()
    x,y,w,h = (round(box[key]) for key in ('x','y','width','height'))
    return Image.open(BytesIO(page.screenshot())).convert('RGB').crop((x,y,x+w,y+h))


with sync_playwright() as runner:
    browser = runner.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for width,height in ((320,568),(390,844)):
        context = browser.new_context(viewport={'width':width,'height':height},has_touch=True,is_mobile=True,
                                      service_workers='block')
        page = context.new_page()
        frames = []
        for enabled in (False,True):
            page.goto(url+('/?zephyraField=1' if enabled else '/'))
            page.evaluate(initialize)
            tiers = range(1,7) if enabled else [6]
            collected = []
            for tier in tiers:
                page.evaluate("(tier)=>{start(12+tier,'raid');B.hp=999;B.skillUsedAt[0]=1}",tier)
                count = (2,3,3,4,5,5)[tier-1]
                assert page.evaluate('B.waves.length')==count
                for wave in range(count):
                    stage = page.locator('.enemy-art')
                    if enabled:
                        front = wave+4 if wave<count-1 else 1
                        scene = stage.locator(f'.orba-field-ready[data-field="zephyra"][data-front="{front}"]')
                        scene.wait_for(state='visible')
                        if wave > 0:
                            assert scene.evaluate('node=>getComputedStyle(node).animationDuration')=='0.23s'
                            scene.evaluate('node=>node.getAnimations().forEach(anim=>anim.finish())')
                    else:
                        stage.locator('.dedicated-raid-art > img').evaluate('node=>node.decode()')
                    assert page.evaluate('B.hp===999&&B.skillUsedAt[0]===1')
                    assert page.locator('#clock').inner_text()=='5.00'
                    if tier==6:
                        collected.append(capture(page))
                    if wave<count-1:
                        page.evaluate(advance)
                for phase,hp in ((2,.30),(3,.10)):
                    if phase==3 and tier<5:
                        continue
                    page.evaluate('(hp)=>{B.enemy=Math.floor(B.emax*hp);awakenRaid();renderBattle()}',hp)
                    if enabled:
                        page.locator(f'.orba-field-ready[data-front="{phase}"]').wait_for(state='visible')
                    else:
                        page.locator('.dedicated-raid-art > img').evaluate('node=>node.decode()')
                    if tier==6:
                        collected.append(capture(page))
            frames.append(collected)
        pairs=[]
        panel = page.locator('.hand').bounding_box()
        for name in ('bg-base','bg-depth-1','front-4'):
            pattern=f'**/field-zephyra-{name}.webp'
            page.route(pattern,lambda route: route.abort())
            page.reload()
            page.evaluate(initialize)
            page.evaluate("start(13,'raid')")
            page.locator('.dedicated-raid-art > img').evaluate('img=>img.decode()')
            assert page.locator('.dedicated-raid-art').is_visible()
            assert not page.locator('.orba-field-ready').count()
            assert all(page.locator('.hand').bounding_box()[key]==panel[key] for key in ('width','height'))
            page.unroute(pattern)
        page.emulate_media(reduced_motion='reduce')
        page.reload()
        page.evaluate(initialize)
        page.evaluate("start(13,'raid')")
        page.locator('.orba-field-ready').wait_for(state='visible')
        page.evaluate(advance)
        ready = page.locator('.orba-field-ready')
        ready.wait_for(state='visible')
        assert ready.evaluate('node=>getComputedStyle(node).animationName')=='none'
        assert ready.locator('.orba-field-foreground').evaluate('node=>getComputedStyle(node).animationName')=='none'
        page.evaluate("go('home')")
        assert not page.locator('.orba-field-layers').count()
        context.close()

        column, row = width-12, 125
        sheet=Image.new('RGB',(2*column,27+7*(row+4)),'#171522')
        ImageDraw.Draw(sheet).text((8,6),f'{width}px  composite / Zephyra layers',fill='white')
        for index,(old,new) in enumerate(zip(*frames,strict=True)):
            pair=Image.new('RGB',(2*column,row),'#171522')
            for side,img in enumerate((old,new)):
                tile=ImageOps.contain(img,(column,row))
                pair.paste(tile,(side*column+(column-tile.width)//2,(row-tile.height)//2))
            pairs.append(pair)
            sheet.paste(pair,(0,27+index*(row+4)))
        sheet.save(out/f'five-waves-{width}.jpg',quality=88,optimize=True)
        pairs[0].save(out/f'five-waves-{width}.gif',save_all=True,append_images=pairs[1:],duration=750,loop=0)
        print(width,'PASS six tiers, all forms, 5 seconds, HP/recast, layout, fallback, motion and cleanup',flush=True)
    browser.close()
