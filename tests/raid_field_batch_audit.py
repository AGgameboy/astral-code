"""Test TASK-056K using actual game entry points at both supported mobile widths."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
import json
from pathlib import Path
import sys
from threading import Thread

from PIL import Image, ImageDraw, ImageOps
from playwright.sync_api import sync_playwright


root = Path(__file__).resolve().parents[1]
out = root/'art-direction/reviews/task-056k'
cases = {'valgas':0,'kaguro':18,'neva':24}
if len(sys.argv)>1:
    cases = {boss:cases[boss] for boss in sys.argv[1:]}
valgas_order = ((4,),(5,4),(4,5),(5,4,6),(4,5,6,6),(5,4,6,6))
initialize = """async()=>{
  await saveReady; S.stage=45; S.raidCleared=6; S.trialRaidProgress={3:6,4:6};
  Math.random=()=>.2;
}"""
advance = "async()=>{await finish(true,{});nextRaidWave()}"


class Handler(SimpleHTTPRequestHandler):
    def log_message(self,*args):
        pass


server = ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=root))
Thread(target=server.serve_forever,daemon=True).start()
url = f'http://127.0.0.1:{server.server_port}'


def capture(page):
    box = page.locator('.enemy-art').bounding_box()
    x,y,w,h = (round(box[key]) for key in ('x','y','width','height'))
    return Image.open(BytesIO(page.screenshot())).convert('RGB').crop((x,y,x+w,y+h))


def previous_image(page,boss,front):
    if boss!='valgas':
        return page.locator('.dedicated-raid-art > img')
    if front>=4:
        return page.locator('.raid-vanguard > img')
    if front>=2:
        return page.locator('.valgas-variant')
    return page.locator('.enemy-art > img')


def ready(page,boss,front=None):
    selector=f'.orba-field-ready[data-field="{boss}"]'
    if front is not None:
        selector+=f'[data-front="{front}"]'
    scene=page.locator(selector)
    scene.wait_for(state='visible')
    return scene


def compare(boss,width,frames):
    labels=('Approach 1','Approach 2','Approach 3','Approach 4','Base','Awakened','Final')
    tiles=[[ImageOps.contain(frame,(width,120)) for frame in images] for images in frames]
    column=max(tile.width for images in tiles for tile in images)+10
    row=141
    sheet=Image.new('RGB',(column*2,row*len(labels)+30),'#171522')
    title=ImageDraw.Draw(sheet)
    title.text((8,7),f'{boss}  {width}px',fill='white')
    title.text((8,18),'Composite',fill='white')
    title.text((column+8,18),'Field layers',fill='white')
    pairs=[]
    for index,(old,new) in enumerate(zip(*tiles,strict=True)):
        pair=Image.new('RGB',(column*2,row),'#171522')
        ImageDraw.Draw(pair).text((8,3),labels[index],fill='white')
        for side,tile in enumerate((old,new)):
            pair.paste(tile,(side*column+(column-tile.width)//2,16))
        pairs.append(pair)
        sheet.paste(pair,(0,30+index*row))
    folder=out/boss
    sheet.save(folder/f'comparison-{width}.jpg',quality=86,optimize=True)
    pairs[0].save(folder/f'comparison-{width}.gif',save_all=True,append_images=pairs[1:],duration=780,loop=0)


results={}
with sync_playwright() as runner:
    browser=runner.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for boss,offset in cases.items():
        results[boss]={}
        for width,height in ((320,568),(390,844)):
            context=browser.new_context(viewport={'width':width,'height':height},has_touch=True,is_mobile=True,
                                        service_workers='block')
            page=context.new_page()
            frames=[]
            panel_size=None
            for enabled in (False,True):
                page.goto(url+('/?raidFieldBatch=1' if enabled else '/'))
                page.evaluate(initialize)
                collected=[]
                for tier in range(1 if enabled else 6,7):
                    page.evaluate("(id)=>{start(id,'raid');B.hp=999;B.skillUsedAt[0]=1}",offset+tier)
                    count=(2,3,3,4,5,5)[tier-1]
                    assert page.evaluate('B.waves.length')==count
                    order=valgas_order[tier-1] if boss=='valgas' else range(4,count+3)
                    order=[*order,1]
                    for wave,front in enumerate(order):
                        approach=wave+1 if wave<count-1 else 0
                        if enabled:
                            scene=ready(page,boss,front)
                            assert int(scene.get_attribute('data-approach'))==approach
                            if wave:
                                assert scene.evaluate('node=>getComputedStyle(node).animationDuration')=='0.23s'
                                scene.evaluate('node=>node.getAnimations().forEach(animation=>animation.finish())')
                            if approach:
                                assert scene.locator(f'.orba-field-depth[src$="depth-{approach}.webp"]').count()==1
                        else:
                            previous_image(page,boss,front).evaluate('image=>image.decode()')
                            assert page.locator('.orba-field-layers').count()==0
                        panel=page.locator('.hand').bounding_box()
                        panel_size=panel_size or (panel['width'],panel['height'])
                        assert (panel['width'],panel['height'])==panel_size
                        assert page.evaluate('B.hp===999&&B.skillUsedAt[0]===1')
                        assert page.locator('#clock').inner_text()=='5.00'
                        if tier==6:
                            collected.append(capture(page))
                        if approach:
                            page.evaluate(advance)
                    for phase,fraction in ((2,.30),(3,.10)):
                        page.evaluate('(hp)=>{B.enemy=Math.floor(B.emax*hp);awakenRaid();renderBattle()}',fraction)
                        if phase==3 and tier<5:
                            assert not page.evaluate('B.thirdPhase')
                            if enabled:
                                ready(page,boss,2)
                            continue
                        if enabled:
                            scene=ready(page,boss,phase)
                            assert not scene.evaluate("node=>node.classList.contains('orba-field-enter')")
                        else:
                            previous_image(page,boss,phase).evaluate('image=>image.decode()')
                        if tier==6:
                            collected.append(capture(page))
                frames.append(collected)

            for asset in ('bg-base','bg-depth-1','front-4'):
                pattern=f'**/field-{boss}-{asset}.webp'
                page.route(pattern,lambda route: route.abort())
                page.reload()
                page.evaluate(initialize)
                page.evaluate("(id)=>start(id,'raid')",offset+1)
                fallback=previous_image(page,boss,4)
                fallback.evaluate('image=>image.decode()')
                fallback.wait_for(state='visible')
                assert not page.locator('.orba-field-ready').count()
                page.unroute(pattern)
            page.emulate_media(reduced_motion='reduce')
            page.reload()
            page.evaluate(initialize)
            page.evaluate("(id)=>start(id,'raid')",offset+1)
            ready(page,boss,4)
            page.evaluate(advance)
            scene=ready(page,boss,1)
            assert scene.evaluate("node=>getComputedStyle(node).animationName")=='none'
            assert scene.locator('.orba-field-foreground').evaluate("node=>getComputedStyle(node).animationName")=='none'
            page.evaluate("B.hand=[1,2,3,4,5];renderBattle()")
            page.locator('[data-hand="0"]').tap()
            page.locator('[data-slot="0"]').tap()
            assert page.evaluate('B.slots[0].includes(1)&&B.end>performance.now()')
            page.evaluate("go('home')")
            assert not page.locator('.orba-field-layers').count()
            context.close()
            compare(boss,width,frames)
            results[boss][width]={'waves':[2,3,3,4,5,5],'panelWidth':panel_size[0],'panelHeight':panel_size[1]}
            print(boss,width,'PASS all six tiers, forms, transition, layout, reduced motion and fallback',flush=True)
    browser.close()
for boss, report in results.items():
    (out/boss/'field-results.json').write_text(json.dumps(report,indent=2)+'\n')
