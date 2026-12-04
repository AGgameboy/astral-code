"""Verify isolated UI navigation and capture real 390px screens."""
import argparse
import os
from pathlib import Path
from functools import partial
from threading import Thread
from http.server import ThreadingHTTPServer

from http.server import SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

def capture(page, path):
    page.evaluate("""async()=>{await document.fonts.ready;
      await Promise.all([...document.images].filter(i=>i.loading!=='lazy').map(i=>i.decode().catch(()=>{})));}""")
    page.screenshot(path=path, animations='disabled', quality=88)

def run(browser, root, width, out):
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=root)) as server:
        Thread(target=server.serve_forever,daemon=True).start()
        context=browser.new_context(viewport={'width':width,'height':844},is_mobile=True,has_touch=True,device_scale_factor=1)
        context.add_init_script("""let seed=140;Math.random=()=>((seed=(Math.imul(1664525,seed)+1013904223)>>>0)/4294967296);""")
        page=context.new_page()
        page.set_default_timeout(6500)
        page.goto(f'http://127.0.0.1:{server.server_port}/trial-137/?growthTrial=both&raidTrial=both')
        assert page.evaluate("async()=>await saveReady && VERSION==='0.1.145-test'")
        button=lambda name:page.get_by_role('button',name=name,exact=True)
        home=lambda:button('ホーム').click()

        shell_geometry = None

        def check(name, save_image=True):
            nonlocal shell_geometry
            if name in ('07-battle','08-victory','09-defeat'):
                assert page.locator('#review-navigation').is_hidden(),name
                assert page.locator('#head.review-header').count()==0,name
            else:
                header,nav=page.locator('#head.review-header,#review-navigation').evaluate_all(
                    'es=>es.map(e=>[e.offsetLeft,e.offsetTop,e.offsetWidth,e.offsetHeight])')
                geometry=(header,nav)
                if shell_geometry is None:
                    shell_geometry=geometry
                # Approved font metrics can round shell height/vertical offsets by one pixel.
                for expected,actual in zip(shell_geometry,geometry):
                    assert expected[::2]==actual[::2],(name,shell_geometry,geometry)
                    assert all(abs(x-y)<=1 for x,y in zip(expected[1::2],actual[1::2])),(name,shell_geometry,geometry)
                assert page.locator('#review-navigation button,#head button').evaluate_all(
                    'es=>es.length===6 && es.every(e=>e.offsetWidth>=44 && e.offsetHeight>=44)'),name
                assert page.locator('#head .back-home').count()==0,name
            assert page.evaluate('document.documentElement.scrollWidth===innerWidth'),name
            assert page.locator('select:not([data-unit-filter=sort]):not([aria-label="編成の順序"])').count()==0,name
            assert page.locator('.unit-tile').evaluate_all('es=>es.every(e=>Math.abs(e.offsetWidth-e.offsetHeight)<=1)'),name
            if out and save_image:
                capture(page,out/f'{name}.jpg')

        check('01-home')
        assert page.locator('.home-menu use').count()==5
        button('設定').click()
        check('19-settings')
        name='境界確認の長い名前 星辰連邦第十七観測隊記録室'
        page.locator('#profile-name-input').fill(name)
        button('名前を保存').click()
        page.locator('#developer-settings summary').click()
        assert not page.locator('[data-test-player="1"]').is_visible()
        page.locator('#developer-pin').fill(page.evaluate('DEVELOPER_PIN'))
        button('解除').click()
        page.locator('[data-test-player="1"]').click()
        page.wait_for_function("async()=>await saveReady && player===1 && activeSaveKey().endsWith('.test')")
        button('通常セーブに戻る').click()
        page.wait_for_function("async()=>await saveReady && !testMode && player===0")
        page.locator('#close-settings').click()
        assert page.locator('#home-player-name').get_attribute('title')==name
        page.evaluate("async()=>{await commitSave({...S,stage:5,gem:1234567890,gold:9876543210});renderHeader()}")
        assert page.locator('.home-metrics').evaluate('e=>e.scrollWidth<=e.clientWidth+1')
        assert page.locator('.home-player-name').get_attribute('title')==name
        assert page.locator('.review-header-top').evaluate('e=>e.scrollWidth<=e.clientWidth+1')
        check('22-long-name-large-balances')
        page.reload()
        assert page.evaluate('async()=>await saveReady && S.gem===1234567890 && S.gold===9876543210')
        page.evaluate("async()=>{await commitSave({...S,gem:3000,gold:1500});renderHeader()}")

        button('クエスト').click()
        check('02-quest')
        button('設定').click()
        assert page.locator('#profile-editor').is_visible()
        assert page.locator('#developer-settings').is_hidden()
        page.locator('#close-settings').click()
        button('ストーリー').click()
        check('11-chapters')
        page.locator('.choice-list button').first.click()
        check('12-stages')
        page.locator('.quest-list').evaluate('e=>e.scrollTop=370')
        scroll=page.locator('.quest-list').evaluate('e=>e.scrollTop')
        button('章へ戻る').click()
        page.locator('.choice-list button').first.click()
        assert page.locator('.quest-list').evaluate('e=>e.scrollTop')==scroll
        page.get_by_role('button',name='進化種族印',exact=False).click()
        check('20-species-choice')
        page.locator('#choice-list button').last.click()
        button('カテゴリへ戻る').click()
        page.get_by_role('button',name='降臨',exact=False).first.click()
        check('13-raid')
        page.locator('.choice-list button').first.click()
        check('14-difficulty')
        button('カテゴリへ戻る').click()
        page.get_by_role('button',name='イベント',exact=False).first.click()
        check('15-event')
        page.locator('.choice-list button').first.click()
        check('21-event-stages')
        button('カテゴリへ戻る').click()
        button('素材採取').click()
        check('16-gather')
        page.locator('.gather-elements button').nth(1).click()
        assert page.locator('.gather-elements button').nth(1).get_attribute('aria-pressed')=='true'
        button('カテゴリへ戻る').click()
        home()

        button('編成').click()
        check('03-party')
        home()
        button('強化').click()
        check('04-growth')
        page.locator('.unit-tile').first.click()
        check('24-upgrade-detail')
        assert page.locator('.upgrade-box').is_visible()
        page.evaluate('''async()=>{
          const id=3, unit=units[id], piece=[...evolutionMaterials][0];
          const ok=await commitSave({...S,owned:{...S.owned,[id]:1},levels:{...S.levels,[id]:50},
            evolutionForms:{...S.evolutionForms,[id]:0},
            evolutionStock:{['p'+piece]:2,['e'+unit.e]:1,['s'+evolutionSpeciesIndex(unit)]:1}});
          if (!ok) throw new Error('could not store disposable evolution fixture');
        }''')
        button('強化一覧へ戻る').click()
        page.locator('button[onclick="detail(3)"]').click()
        page.locator('#evolve-confirm').scroll_into_view_if_needed()
        check('33-evolution-ready')
        page.locator('#evolve-confirm').click()
        page.wait_for_function('S.evolutionForms[3]===1')
        check('34-evolution-completed')
        home()
        button('図鑑').click()
        check('05-catalog')
        page.get_by_role('button',name='属性 · すべて').click()
        check('25-choice-dialog')
        page.locator('#choice-list button').nth(2).click()
        assert page.locator('.unit-tile').count()>0
        page.locator('.unit-tile').first.click()
        check('23-catalog-detail')
        home()
        button('召喚').click()
        check('06-summon')
        home()
        button('ショップ').click()
        check('10-shop')
        button('召喚Pt交換').click()
        check('17-exchange')
        assert page.evaluate('summonExchangeIds.size===0 && summonExchangeCost===150')
        button('ショップへ戻る').click()
        home()
        page.get_by_role('button',name='ミッション 初回支援').click()
        check('18-mission')
        page.get_by_role('button',name='支援対象',exact=False).click()
        page.locator('#choice-list button').first.click()
        page.wait_for_function('trialNow().target!==null')
        page.get_by_role('button',name='達成・日次の属性',exact=False).click()
        page.locator('#choice-list button').nth(1).click()
        assert page.evaluate('missionOre===1')
        home()

        button('クエスト').click()
        button('ストーリー').click()
        page.locator('.choice-list button').first.click()
        positions=[]
        for win in (True,False):
            page.locator('.quest').first.click()
            button('出撃').click()
            page.locator('.battle-arena').wait_for()
            if win:
                check('07-battle')
            prior=page.evaluate('()=>({stock:JSON.stringify(S.evolutionStock), receipt:S.lastEvolutionReceipt})')
            receipt=page.evaluate('B.evolutionDrop.key')
            page.evaluate('win=>Promise.all([finish(win,{}),finish(win,{})])',win)
            page.get_by_role('heading',name='勝利' if win else '敗北',exact=True).wait_for()
            check('08-victory' if win else '09-defeat')
            if win:
                assert page.evaluate('key=>S.lastEvolutionReceipt===key',receipt)
            else:
                assert page.evaluate('p=>S.lastEvolutionReceipt===p.receipt && JSON.stringify(S.evolutionStock)===p.stock',prior)

            positions.append(page.locator('.result-stage,#result-title,.result-roster,.result-reward-area,.final-actions button')
                             .evaluate_all('es=>es.map(e=>Math.round(e.getBoundingClientRect().y))'))
            button('クエスト一覧へ').click()
        assert positions[0]==positions[1],positions
        context.close()
    print(browser.browser_type.name,width,'PASS',shell_geometry,flush=True)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('root',type=Path)
    parser.add_argument('--out',type=Path)
    parser.add_argument('--webkit',action='store_true')
    args=parser.parse_args()
    if args.out:
        args.out.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as p:
        browser=p.webkit.launch(executable_path=os.getenv("ASTRAL_WEBKIT_EXECUTABLE")) if args.webkit else p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
        for width in (390,320,768):
            run(browser,args.root,width,args.out if width==390 else None)
        browser.close()


if __name__=='__main__':
    main()
