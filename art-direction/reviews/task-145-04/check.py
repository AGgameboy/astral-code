"""Check summon UI and existing operations on disposable browser storage."""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args):
        pass


def run(browser,url,w,h,out):
    context=browser.new_context(viewport={'width':w,'height':h},device_scale_factor=1,is_mobile=True,has_touch=True)
    page=context.new_page()
    page.set_default_timeout(9000)
    page.goto(url)
    assert page.evaluate("async()=>await saveReady && VERSION==='0.1.145-test'")
    button=lambda name:page.get_by_role('button',name=name,exact=True)
    assert page.locator('.home-menu button').count()==5
    assert page.locator('.placed-home-character').get_attribute('src').endswith('roy-revised-q92.webp')
    button('召喚').click()
    page.evaluate("""async()=>{const image=new Image(); image.src='summon-background-original.png';await image.decode();
        await document.fonts.ready;await Promise.all([...document.images].map(i=>i.decode()));}""")
    assert page.locator('.summon-altar').evaluate("e=>getComputedStyle(e).backgroundImage.includes('summon-background-original.png')")
    assert page.evaluate('document.documentElement.scrollWidth===innerWidth')
    assert page.locator('.summon-art').evaluate("""e=>{
        const r=e.getBoundingClientRect(), a=e.closest('.summon-altar').getBoundingClientRect();
        const label=e.nextElementSibling.getBoundingClientRect();
        return r.left>=a.left && r.right<=a.right && r.top>=a.top && label.bottom<=a.bottom;
    }""")
    assert page.locator('header button, main button').evaluate_all('es=>es.every(e=>e.offsetHeight>=44)')
    if out and w==390:
        page.screenshot(path=out/'summon-390x844.png',animations='disabled')
    button('排出一覧').click()
    page.get_by_role('heading',name='召喚の排出一覧').wait_for()
    button('召喚へ戻る').click()
    assert page.evaluate("summonRates.map(r=>r.rate).join(',')==='0.1,12,35,52.9' && summonDuplicatePoints===10 && summonExchangeCost===150 && summonExchangeIds.size===0")
    initial=page.evaluate('S.gem')
    button('1回 ◆100').click()
    page.get_by_role('heading',name='召喚結果').wait_for()
    assert page.evaluate('n=>S.gem===n-100 && S.summon.length===1',initial)
    button('未開封 1').click()
    page.wait_for_function('S.summon[0].opened')
    page.locator('[data-summon-index="0"]').click()
    page.locator('#unit-info[open]').wait_for()
    page.locator('#unit-info button[autofocus]').click()
    button('続けて10連 ◆1000').click()
    page.wait_for_function('S.summon?.length===10')
    assert page.evaluate('n=>S.gem===n-1100',initial)
    page.reload()
    assert page.evaluate('async()=>await saveReady && S.summon.length===10')
    button('召喚').click()
    button('召喚結果を再開').click()
    button('一括開封・演出スキップ').click()
    button('確認完了').click()
    page.wait_for_function('screen==="gacha" && !S.summon')
    assert page.evaluate("activeSaveKey().startsWith('astral137-') && !localStorage.getItem('astralSave')")
    button('ホーム').click()
    button('クエスト').click()
    button('ストーリー').click()
    page.locator('.choice-list button').first.click()
    page.locator('.quest').first.click()
    page.locator('.battle-arena').wait_for()
    assert page.locator('.summon-altar').count()==0
    context.close()
    print(browser.browser_type.name,w,'PASS',flush=True)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('site',type=Path)
    parser.add_argument('--out',type=Path)
    parser.add_argument('--webkit',action='store_true')
    args=parser.parse_args()
    if args.out:
        args.out.mkdir(parents=True,exist_ok=True)
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=args.site)) as server,sync_playwright() as p:
        Thread(target=server.serve_forever,daemon=True).start()
        browser=p.webkit.launch() if args.webkit else p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
        for w,h in ((390,844),(320,568),(768,1024)):
            run(browser,f'http://127.0.0.1:{server.server_port}/trial-137/',w,h,args.out)
        browser.close()


if __name__=='__main__':
    main()
