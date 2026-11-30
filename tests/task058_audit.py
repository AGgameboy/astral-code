"""TASK-058 UI and state checks on an isolated local origin."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import sys

from playwright.sync_api import sync_playwright


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_args):
        pass


root = Path(__file__).resolve().parents[1]
server = ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=root))
Thread(target=server.serve_forever, daemon=True).start()
url = f'http://127.0.0.1:{server.server_port}/'
engine = sys.argv[1] if len(sys.argv)>1 else 'chromium'
with sync_playwright() as p:
    browser = (p.webkit.launch() if engine=='webkit'
               else p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']))
    for width,height in [(320,568),(390,844),(768,1024)]:
        context = browser.new_context(viewport={'width':width,'height':height},has_touch=True,is_mobile=True)
        page = context.new_page()
        errors=[]
        page.on('pageerror',lambda error:errors.append(str(error)))
        page.goto(url)
        page.wait_for_function("navigator.serviceWorker.controller?.scriptURL.endsWith(VERSION)",timeout=60000)
        page.evaluate("""async()=>{await saveReady;
            const party=[0,4,8,12,20];
            await commitSave({...S,stage:45,party,pity:99,owned:{...S.owned,20:1,3:1},
              evolutionForms:{3:0},levels:{3:50},evolutionStock:{p36:2,e0:1,['s'+evolutionSpeciesIndex(units[3])]:1}});
            go('home');
        }""")
        assert page.locator('.home-character').evaluate('image=>image.decode().then(()=>image.naturalWidth>0)')
        name=page.locator('.home-portrait-controls b').inner_text()
        scene=page.locator('.home-scene')
        scene.dispatch_event('pointerdown',{'pointerId':11,'isPrimary':True,'button':0,'clientX':210,'clientY':170})
        scene.dispatch_event('pointerup',{'pointerId':11,'isPrimary':True,'button':0,'clientX':110,'clientY':172})
        assert page.locator('.home-portrait-controls b').inner_text()!=name
        page.locator('#home-portrait-prev').click()
        assert page.locator('.home-portrait-controls b').inner_text()==name
        page.evaluate("go('party')")
        assert page.locator('.formation > button').count()==5
        page.evaluate("go('stage')")
        assert page.locator('.quest > span').evaluate_all('items=>items.every(i=>i.scrollWidth<=i.clientWidth+1)')
        page.evaluate("start(1,'normal')")
        page.evaluate("B.slots[0]=[0,1,0,2];renderBattle()")

        def center(selector):
            box=page.locator(selector).bounding_box()
            return box['x']+box['width']/2, box['y']+box['height']/2

        dots='[data-slot="0"] [data-placed="{}"]'
        hand=center(dots.format(0))
        target=center(dots.format(3))
        forecast=page.locator('.field-forecast').first.inner_text()
        page.mouse.move(*hand)
        page.mouse.down()
        page.mouse.move(*center(dots.format(1)))
        page.mouse.move(*target)
        assert page.locator(dots.format(0)+' img').get_attribute('alt')=='風'
        assert page.evaluate('B.slots[0]')==[0,1,0,2]
        page.mouse.up()
        assert page.evaluate('B.slots[0]')==[2,1,0,0]
        assert page.locator('[data-slot="0"] [data-placed]').count()==4
        page.mouse.move(*hand)
        page.mouse.down()
        page.mouse.move(*target)
        page.mouse.move(*center('[data-slot="1"]'))
        page.mouse.up()
        assert page.evaluate('B.slots[0]')==[2,1,0,0]

        assert page.locator('.field-forecast').first.inner_text()==forecast
        if engine=='chromium':
            touch=context.new_cdp_session(page)
            for kind,point in (('touchStart',hand),('touchMove',target),('touchCancel',None)):
                touch.send('Input.dispatchTouchEvent',{'type':kind,'touchPoints':[
                    {'x':point[0],'y':point[1]}] if point else []})
            assert page.evaluate('B.slots[0]')==[2,1,0,0]
            for kind,point in (('touchStart',hand),('touchMove',target),('touchEnd',None)):
                touch.send('Input.dispatchTouchEvent',{'type':kind,'touchPoints':[
                    {'x':point[0],'y':point[1]}] if point else []})
            assert page.evaluate('B.slots[0]')==[0,1,0,2]
        page.evaluate("B.slots=[[],[],[],[],[]];B.enemyTurns=2;B.hand=[0,1,2,3,4];renderBattle()")
        page.locator('.battle-confirm').click()
        assert page.evaluate('B.hand')==[0,1,2,3,4]
        page.evaluate("B.enemyTurns=1;B.quest.hit=1;B.guard=1;Math.random=()=>.99;resolve()")
        assert page.evaluate('B.hand')==[0,1,2,3,4]
        page.evaluate("B.enemyTurns=1;resolve()")
        assert page.evaluate('B.hand')==[6]*5
        page.evaluate("start(1,'normal')")
        page.locator('[data-hand="0"]').tap()
        page.locator('[data-slot="0"]').tap()
        assert page.evaluate("B.end>performance.now()&&B.slots[0].length===1")
        assert page.locator('.battle-confirm').count()==0
        page.evaluate("B.end=performance.now()+100")
        page.wait_for_function('B.turn===2')

        page.evaluate("start(1,'raid');B.hp-=3;B.skillUsedAt[0]=B.turn")
        before=page.evaluate('[B.hp,B.skillUsedAt[0],S.gem]')
        page.evaluate("finish(true,{})")
        page.wait_for_function('B.wave===1&&!B.intermission')
        assert page.evaluate('[B.hp,B.skillUsedAt[0],S.gem]')==before
        page.evaluate("start(1,'raid');finish(true,{});go('home')")
        page.wait_for_timeout(720)
        assert page.locator('.home-scene').is_visible()

        page.evaluate("go('gacha')")
        assert page.evaluate("summonRates.map(x=>[x.rank,x.rate])")==[[6,.1],[5,12],[4,35],[3,52.9]]
        assert page.evaluate("[...summonPools.values()].flat().length")==55
        page.evaluate('pull(10)')
        assert page.evaluate("units[S.summon[0].id].r===6&&S.gem===2000")
        page.locator('.summon-seal').first.click()
        page.locator('#unit-info[open] .summon-identity').wait_for()
        assert page.evaluate('S.summon[0].opened')
        assert page.get_by_text('ユニットを表示',exact=True).count()==0
        assert page.locator('.summon-result-actions').get_by_text('召喚へ戻る',exact=True).count()==0
        owned=page.evaluate('S.owned')
        page.reload()
        page.evaluate("async()=>{await saveReady;go('summon-result')}")
        assert page.evaluate('S.summon[0].opened')
        assert page.locator('[data-summon-index="0"]').count()==1
        page.get_by_text('一括開封・演出スキップ').click()
        page.get_by_text('確認を完了',exact=True).click()
        page.wait_for_function('!S.summon&&S.gem===2000')
        assert page.evaluate('S.owned')==owned

        page.evaluate("go('units')")
        page.locator('[data-unit-filter="owned"]').select_option('unowned')
        assert page.locator('.character-list .unit').count()>0
        assert all('未所持' in name for name in page.locator('.character-list .unit').all_inner_texts())
        page.locator('[data-unit-filter="sort"]').select_option('rank')
        page.evaluate('detail(3)')
        assert not page.locator('.upgrade-box').count()
        page.evaluate("go('growth');detail(3)")
        page.locator('#evolve-confirm').click()
        page.wait_for_function('S.evolutionForms[3]===1')
        assert not errors,errors
        context.close()
        print('PASS',engine,width,'P0 exchange/layout, P1 turn/wave/summon, P2 home/collection/growth',flush=True)
    browser.close()
