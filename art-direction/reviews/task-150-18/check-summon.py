"""Check summon UI and existing operations on disposable browser storage."""
import argparse
import os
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
    def capture(name):
        if out and w == 390:
            page.screenshot(path=out/f'{name}.jpg', animations='disabled', quality=88)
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
        capture('26-summon-entrance')
    for action in page.locator('.summon-actions button').all():
        action.scroll_into_view_if_needed()
        assert action.evaluate('''e=>{const r=e.getBoundingClientRect();
          return r.height >= 44 && r.top >= document.querySelector('main').getBoundingClientRect().top
            && r.bottom <= document.querySelector('#review-navigation').getBoundingClientRect().top;}''')
    button('排出一覧').click()
    page.get_by_role('heading',name='召喚の排出一覧').wait_for()
    capture('27-summon-pool')
    button('召喚へ戻る').click()
    assert page.evaluate("summonRates.map(r=>r.rate).join(',')==='0.1,12,35,52.9' && summonDuplicatePoints===10 && summonExchangeCost===150 && summonExchangeIds.size===0")
    initial=page.evaluate('S.gem')
    button('1回 ◆100').click()
    page.get_by_role('heading',name='召喚結果').wait_for()
    assert page.evaluate('n=>S.gem===n-100 && S.summon.length===1',initial)
    capture('28-summon-sealed')
    button('未開封 1').click()
    page.wait_for_function('S.summon[0].opened')
    capture('29-summon-opened')
    page.locator('[data-summon-index="0"]').click()
    page.locator('#unit-info[open]').wait_for()
    capture('30-summon-detail')
    page.locator('#unit-info button[autofocus]').click()
    button('続けて10連 ◆1000').click()
    page.wait_for_function('S.summon?.length===10')
    assert page.evaluate('n=>S.gem===n-1100',initial)
    page.reload()
    assert page.evaluate('async()=>await saveReady && S.summon.length===10')
    button('召喚').click()
    button('召喚結果を再開').click()
    capture('31-summon-ten-sealed')
    button('一括開封・演出スキップ').click()
    page.wait_for_function('S.summon.every(item=>item.opened)')
    capture('32-summon-ten-opened')
    button('確認完了').click()
    page.wait_for_function('screen==="gacha" && !S.summon')
    prior_points=page.evaluate('S.summonPoints ?? 0')
    page.evaluate("""async()=>{const owned={...S.owned};
      for (const {id} of summonPools.get(6)) owned[id]=Math.max(1,owned[id]||0);
      if (!await commitSave({...S,pity:99,owned})) throw new Error('pity fixture failed');
      render();
    }""")
    button('1回 ◆100').click()
    page.wait_for_function('S.summon?.length===1')
    assert page.evaluate('points=>S.pity===0 && units[S.summon[0].id].r===6 && !S.summon[0].first && S.summonPoints===points+10',prior_points)
    assert page.evaluate("activeSaveKey().startsWith('astral137-') && !localStorage.getItem('astralSave')")
    button('ホーム').click()
    button('クエスト').click()
    button('ストーリー').click()
    page.locator('.choice-list button').first.click()
    page.locator('.quest').first.click()
    button('出撃').click()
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
        browser=p.webkit.launch(executable_path=os.getenv("ASTRAL_WEBKIT_EXECUTABLE")) if args.webkit else p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
        for w,h in ((390,844),(320,568),(768,1024)):
            run(browser,f'http://127.0.0.1:{server.server_port}/trial-137/',w,h,args.out)
        browser.close()


if __name__=='__main__':
    main()
