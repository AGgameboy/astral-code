"""Short Chromium touch and UI regression for TASK-072."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
from pathlib import Path
from threading import Thread

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / 'art-direction/reviews/task-072'


class Handler(SimpleHTTPRequestHandler):
    def copyfile(self, source, outputfile):
        try:
            super().copyfile(source, outputfile)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def log_message(self, *args):
        pass


server = ThreadingHTTPServer(('127.0.0.1', 0), partial(Handler, directory=ROOT))
Thread(target=server.serve_forever, daemon=True).start()
url = f'http://127.0.0.1:{server.server_port}/'


def center(page, selector):
    box = page.locator(selector).bounding_box()
    return {'x': box['x'] + box['width'] / 2, 'y': box['y'] + box['height'] / 2}


def touch(cdp, operation, point=None):
    cdp.send('Input.dispatchTouchEvent',
             {'type': operation, 'touchPoints': [point] if point else []})


with sync_playwright() as p:
    browser = p.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
    for width, height in ((320, 568), (390, 844), (768, 1024)):
        ctx = browser.new_context(viewport={'width':width,'height':height}, has_touch=True, is_mobile=True)
        page = ctx.new_page()
        cdp = ctx.new_cdp_session(page)
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.goto(url)
        page.evaluate('saveReady')
        assert page.evaluate("VERSION === '0.1.72-test'")
        page.evaluate("go('stage');start(1,'normal');B.hand=[0,1,2,3,4];renderBattle()")
        board = page.locator('.battle-board')
        source = page.locator('[data-hand="0"]')
        source.locator('img').evaluate('image=>image.decode()')
        box = source.bounding_box()
        point = {'x':box['x']+box['width']*.3,'y':box['y']+box['height']*.35}
        states = [board.screenshot()]
        touch(cdp,'touchStart',point)
        overlay = page.locator('.panel-drag')
        overlay.wait_for()
        held = overlay.bounding_box()
        assert all(abs(box[key]-held[key]) < 0.8 for key in box), (box,held)
        assert source.locator('img').evaluate("i=>getComputedStyle(i).visibility==='hidden'")
        assert overlay.evaluate("""n=>{
          const c=getComputedStyle(n), i=getComputedStyle(n.firstElementChild);
          return c.outlineStyle==='none'&&c.borderTopWidth==='0px'&&c.boxShadow==='none'&&i.objectFit==='contain';
        }""")
        assert board.locator('.panel small,.dot small,.log').count()==0
        states.append(board.screenshot())
        target = center(page,'[data-slot="1"]')
        touch(cdp,'touchMove',target)
        page.wait_for_function("x=>Math.abs(document.querySelector('.panel-drag').getBoundingClientRect().left-x)<1.5",
                               arg=target['x']-box['width']*.3,timeout=2500)
        states.append(board.screenshot())
        touch(cdp,'touchEnd')
        page.wait_for_function('B.slots[1].join()==="0"')
        assert overlay.count()==0
        placed_box = page.locator('[data-slot="1"] [data-placed]').bounding_box()
        assert abs(placed_box['width']-placed_box['height'])<1
        states.append(board.screenshot(animations='disabled'))
        frames = [Image.open(BytesIO(data)).convert('RGB') for data in states]
        grid = Image.new('RGB',(frames[0].width*2,frames[0].height*2),'#10101e')
        for index,frame in enumerate(frames):
            grid.paste(frame,(index%2 * frames[0].width,index//2 * frames[0].height))
        grid.save(REPORT/f'panel-states-{width}.jpg',quality=88,optimize=True)
        print(f"GEOMETRY {width} normal {box['width']:.2f}×{box['height']:.2f} held {held['width']:.2f}×{held['height']:.2f} placed {placed_box['width']:.2f}×{placed_box['height']:.2f}",flush=True)

        page.evaluate("go('stage');start(1,'normal');B.slots[0]=[0,1,2,3,0];B.hand=[0,1,2,3,4];renderBattle()")
        field = '[data-slot="0"]'
        forecast = page.locator('.field-forecast').first.inner_html()
        boxes = [center(page,f'{field} [data-placed="{i}"]') for i in range(5)]
        assert max(x['y'] for x in boxes)-min(x['y'] for x in boxes) < 1
        touch(cdp,'touchStart',boxes[0])
        touch(cdp,'touchMove',boxes[1])
        page.wait_for_function("JSON.stringify(B.slots[0])==='[1,0,2,3,0]'.replaceAll(' ','')",timeout=2500)
        touch(cdp,'touchMove',boxes[3])
        page.wait_for_function("JSON.stringify(B.slots[0])==='[1,2,3,0,0]'.replaceAll(' ','')",timeout=2500)
        touch(cdp,'touchMove',boxes[0])
        page.wait_for_function("JSON.stringify(B.slots[0])==='[0,1,2,3,0]'.replaceAll(' ','')",timeout=2500)
        touch(cdp,'touchMove',boxes[2])
        touch(cdp,'touchEnd')
        page.wait_for_function("JSON.stringify(B.slots[0])==='[1,2,0,3,0]'.replaceAll(' ','')",timeout=2500)
        assert page.locator('.field-forecast').first.inner_html() == forecast
        touch(cdp,'touchStart',boxes[2])
        touch(cdp,'touchMove',boxes[0])
        touch(cdp,'touchCancel')
        page.wait_for_function("JSON.stringify(B.slots[0])==='[1,2,0,3,0]'.replaceAll(' ','')",timeout=2500)
        touch(cdp,'touchStart',boxes[2])
        touch(cdp,'touchMove',boxes[0])
        page.evaluate('B.end=performance.now()-1')
        touch(cdp,'touchEnd')
        page.wait_for_function("JSON.stringify(B.slots[0])==='[1,2,0,3,0]'.replaceAll(' ','')",timeout=2500)
        page.evaluate('B.end=0')
        hand = [center(page,f'[data-hand="{i}"]') for i in range(5)]
        touch(cdp,'touchStart',hand[0])
        touch(cdp,'touchMove',hand[3])
        page.wait_for_function("JSON.stringify(B.hand)==='[1,2,3,0,4]'.replaceAll(' ','')",timeout=2500)
        touch(cdp,'touchEnd')
        page.wait_for_function("JSON.stringify(B.hand)==='[1,2,3,0,4]'.replaceAll(' ','')",timeout=2500)
        touch(cdp,'touchStart',hand[3])
        touch(cdp,'touchMove',hand[0])
        touch(cdp,'touchCancel')
        page.wait_for_function("JSON.stringify(B.hand)==='[1,2,3,0,4]'.replaceAll(' ','')",timeout=2500)
        touch(cdp,'touchStart',hand[0])
        touch(cdp,'touchMove',center(page,'[data-slot="1"]'))
        touch(cdp,'touchEnd')
        assert page.evaluate('B.slots[1].join() === "1" && B.end-performance.now()>4600')
        battle = page.screenshot(animations='disabled')
        page.wait_for_function('B.turn===2 && B.end===0',timeout=6500)
        page.evaluate("go('stage');start(1,'normal');B.hand=[0,0,2,3,4];renderBattle()")
        hand = [center(page,f'[data-hand="{i}"]') for i in range(5)]
        touch(cdp,'touchStart',hand[0])
        touch(cdp,'touchMove',hand[1])
        page.wait_for_function('drag.indices.length===2',timeout=2500)
        touch(cdp,'touchMove',hand[4])
        page.wait_for_function('drag.index===4',timeout=2500)
        assert page.evaluate('B.hand.join() === "0,0,2,3,4"')
        touch(cdp,'touchMove',hand[0])
        page.wait_for_function('drag.index===0',timeout=2500)
        assert page.evaluate('drag.chaining && B.hand.join() === "0,0,2,3,4"')
        touch(cdp,'touchMove',center(page,'[data-slot="0"]'))
        touch(cdp,'touchEnd')
        assert page.evaluate('B.slots[0].join()==="0,0"')

        page.evaluate("go('home')")
        assert page.locator('.home-position i').count()==4
        assert page.evaluate("document.querySelector('.home-portrait-controls b').textContent===units[S.party[0]].n")
        page.locator('#home-portrait-next').click()
        page.wait_for_function("document.querySelector('.home-portrait-controls b').textContent===units[S.party[1]].n",timeout=2500)
        home = page.screenshot(animations='disabled')
        page.evaluate("go('party');selectPartySlot(0)")
        page.get_by_label('編成の順序').select_option('rank')
        ranks=page.locator('.character-list .unit').evaluate_all(
            'nodes=>nodes.map(n=>units[+n.dataset.unitInfo].r)')
        assert ranks == sorted(ranks,reverse=True)
        page.evaluate('equip(S.party[1])')
        page.evaluate("go('home')")
        assert page.evaluate("document.querySelector('.home-portrait-controls b').textContent===units[S.party[0]].n")
        page.evaluate("go('growth')")
        sort = page.locator('[data-unit-filter="sort"]')
        sort.select_option('name')
        assert page.evaluate("document.querySelector('[data-unit-filter=sort]').value==='name'")
        card = page.locator('.character-list .unit').first
        assert card.locator('img.portrait').evaluate('i=>i.offsetWidth===i.offsetHeight')
        touch(cdp,'touchStart',center(page,'.character-list .unit:first-child'))
        page.locator('#unit-info').wait_for(state='visible')
        touch(cdp,'touchEnd')
        page.locator('#unit-info button').tap()
        page.evaluate("go('units')")
        page.locator('.character-list .unit').first.tap()
        assert page.locator('.character-list').count()==0

        page.evaluate("go('gacha'); pull(1)")
        page.locator('.summon-seal').tap()
        page.locator('.summon-opened').wait_for()
        assert not page.locator('#unit-info').is_visible()
        assert bool(page.locator('.summon-new').count()) == page.evaluate('S.summon[0].first')
        page.locator('.summon-opened').tap()
        page.locator('#unit-info').wait_for(state='visible')
        page.locator('#unit-info button').tap()
        page.reload()
        page.evaluate("async()=>{await saveReady;go('summon-result')}")
        page.locator('.summon-opened').wait_for()
        gem=page.evaluate('S.gem')
        page.evaluate('Promise.all([pull(1,true),pull(1,true)])')
        page.locator('.summon-seal').wait_for()
        assert page.evaluate('S.gem')==gem-100
        page.locator('.summon-seal').tap()
        page.get_by_role('button',name='確認完了',exact=True).tap()
        page.wait_for_function("screen==='gacha'&&!S.summon")
        assert not errors, errors
        images = [Image.open(BytesIO(image)).convert('RGB') for image in (battle,home)]
        combined = Image.new('RGB',(width*2,height))
        for index,image in enumerate(images):
            combined.paste(image,(index*width,0))
        combined.save(REPORT/f'candidate-{width}.jpg',quality=85,optimize=True)
        print(f'PASS {width}: touch pass-through/reverse/cancel/expiry, placement, home, sort, info, summon and reload',flush=True)
        ctx.close()
    browser.close()
server.shutdown()
