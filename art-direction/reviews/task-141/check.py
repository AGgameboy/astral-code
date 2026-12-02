"""Mobile-width comparison and regression checks using synthetic browser storage."""
import argparse
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('task140_check', HERE.parent/'task-140'/'check.py')
baseline = importlib.util.module_from_spec(spec)
spec.loader.exec_module(baseline)
Image = baseline.Image

SCREENS = [*baseline.SCREENS, ('10-shop','ショップ','shop')]


def check_home(page):
    assert page.locator('.home-menu button').all_inner_texts() == ['ホーム','強化','召喚','図鑑','ショップ']
    assert page.locator('.home-actions button').count() == 3
    assert page.locator('#head select, .home-name').count() == 0
    position=page.locator('.home-position')
    previous=position.get_attribute('aria-label')
    page.locator('#home-portrait-next').click()
    assert position.get_attribute('aria-label') != previous
    page.get_by_role('button',name='ミッション 初回支援').click()
    page.get_by_role('heading',name='ミッション・初回支援').wait_for()
    page.get_by_role('button',name='ホーム',exact=True).click()
    page.get_by_role('button',name='設定').click()
    name='境界確認用の長い名前<星の観測記録> 星辰連邦第十七観測隊'
    page.locator('#profile-name-input').fill(name)
    page.get_by_role('button',name='名前を保存').click()
    page.locator('#close-settings').click()
    page.reload()
    assert page.evaluate('async()=>await saveReady')
    assert page.locator('#home-player-name').inner_text()==name
    page.evaluate("async()=>{await commitSave({...S,gem:1234567890,gold:9876543210});renderHeader()}")
    assert page.locator('.home-metrics').evaluate('e=>e.scrollWidth<=e.clientWidth+1')
    assert page.locator('.home-player-name').evaluate('e=>e.scrollWidth<=e.clientWidth+1')
    page.get_by_role('button',name='設定').click()
    page.locator('#developer-settings summary').click()
    assert not page.locator('#test-player-picker').is_visible()
    page.locator('#developer-pin').fill(page.evaluate('DEVELOPER_PIN'))
    page.get_by_role('button',name='解除').click()
    page.locator('#test-player-picker').select_option('1')
    page.wait_for_function("async()=>await saveReady && player===1 && testMode && activeSaveKey().endsWith('.test')")
    page.get_by_role('button',name='通常セーブに戻る').click()
    page.wait_for_function('async()=>await saveReady && player===0 && !testMode && S.gem===1234567890')
    assert page.locator('#profile-name-input').input_value()==name


def run(browser, folder, output, width, changed, shots):
    from functools import partial
    from http.server import ThreadingHTTPServer
    from threading import Thread
    with ThreadingHTTPServer(('127.0.0.1',0),partial(baseline.Quiet,directory=folder)) as server:
        Thread(target=server.serve_forever,daemon=True).start()
        url=f'http://127.0.0.1:{server.server_port}/trial-137/'
        def session():
            context=browser.new_context(viewport={'width':width,'height':844},device_scale_factor=1,is_mobile=True,has_touch=True)
            context.add_init_script("""let seed=140;
                Math.random=()=>((seed=(Math.imul(1664525,seed)+1013904223)>>>0)/4294967296);""")
            page=context.new_page()
            page.goto(url)
            expected='0.1.141-test' if changed else '0.1.138-test'
            assert page.evaluate('async expected=>await saveReady && VERSION===expected',expected)
            return context,page
        ctx,page=session()
        for filename,label,state in SCREENS if changed else baseline.SCREENS:
            if label:
                page.get_by_role('button',name='ホーム',exact=True).click()
                page.get_by_role('button',name=label,exact=True).click()
            assert page.evaluate('expected=>screen===expected',state)
            assert page.evaluate('document.documentElement.scrollWidth===innerWidth')
            if shots:
                baseline.capture(page,output/f'{filename}.jpg')
            if changed and state=='home':
                for box in page.locator('.home-actions button, .home-menu button, .home-arrow').evaluate_all('es=>es.map(e=>e.offsetHeight)'):
                    assert box>=44, box
            if changed and state=='gacha':
                assert page.locator('.summon-progress progress').get_attribute('max')=='100'
                assert page.get_by_text('召喚Pt交換',exact=True).count()==0
                page.get_by_role('button',name='排出一覧').click()
                page.get_by_role('heading',name='召喚の排出一覧').wait_for()
            if changed and state=='shop':
                assert '所持 0 Pt ／ 交換 150 Pt' in page.locator('.shop-altar').inner_text()
                assert page.locator('.shop-altar form').count()==0
                assert page.evaluate('summonExchangeIds.size===0 && summonDuplicatePoints===10')
            if changed and state in ('growth','units','party'):
                assert page.locator('.unit-tile').evaluate_all('es=>es.every(e=>Math.abs(e.offsetWidth-e.offsetHeight)<=1)')
        ctx.close()
        if changed:
            ctx,page=session()
            check_home(page)
            ctx.close()
        positions=[]
        for win in (True,False):
            ctx,page=session()
            page.get_by_role('button',name='クエスト',exact=True).click()
            page.locator('.quest').first.click()
            page.locator('.battle-arena').wait_for()
            if shots and win:
                baseline.capture(page,output/'07-battle.jpg')
            page.evaluate('win=>finish(win,{})',win)
            page.get_by_role('heading',name='勝利' if win else '敗北').wait_for()
            if shots:
                baseline.capture(page,output/('08-victory.jpg' if win else '09-defeat.jpg'))
            if changed:
                positions.append(page.locator('.result-stage,#result-title,.result-roster,.result-reward-area,.final-actions button')
                                 .evaluate_all('es=>es.map(e=>Math.round(e.getBoundingClientRect().y))'))
            ctx.close()
        if changed:
            assert positions[0]==positions[1],positions
        print(browser.browser_type.name,width,'PASS',flush=True)


def main():
    parser=argparse.ArgumentParser()
    for name in ('before','after','output'):
        parser.add_argument(name,type=Path)
    parser.add_argument('--webkit',action='store_true')
    args=parser.parse_args()
    out=args.output
    for side in ('before','after'):
        (out/side).mkdir(parents=True,exist_ok=True)
    with baseline.sync_playwright() as p:
        browser=p.webkit.launch() if args.webkit else p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
        if not args.webkit:
            run(browser,args.before,out/'before',390,False,True)
        for width in (390,320,768):
            run(browser,args.after,out/'after',width,True,not args.webkit and width==390)
        browser.close()
    if args.webkit:
        return
    sheet=Image.new('RGB',(1180,1720),'#192a42')
    for i,name in enumerate(sorted((out/'after').glob('*.jpg'))):
        for j,side in enumerate(('before','after')):
            path=out/side/name.name
            if path.exists():
                with Image.open(path) as im:
                    assert im.size==(390,844)
                    sheet.paste(im.resize((190,411),Image.Resampling.LANCZOS),(4+(i%3*2+j)*196,9+(i//3)*430))
    sheet.save(out/'comparison.jpg',quality=90)


if __name__=='__main__':
    main()
