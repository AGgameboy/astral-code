"""Check approved art, placement, and home routes with disposable storage."""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright

ASSETS={0:'roy',2:'gald',24:'raaka',36:'trig',4:'noah',8:'finn',14:'luna',3:'ignis-existing'}
VIEWPORTS=((320,568),(390,844),(768,1024))


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args):
        pass


def capture(page,path):
    page.evaluate('async()=>{await document.fonts.ready;await Promise.all([...document.images].filter(i=>i.getClientRects().length).map(i=>i.decode()))}')
    page.screenshot(path=path,quality=88,animations='disabled')


def run(browser,url,w,h,out):
    ctx=browser.new_context(viewport={'width':w,'height':h},device_scale_factor=1,is_mobile=True,has_touch=True)
    page=ctx.new_page()
    page.goto(url)
    assert page.evaluate("async()=>await saveReady && VERSION==='0.1.144-test'")
    portrait=page.locator('.home-character')
    button=lambda label:page.get_by_role('button',name=label,exact=True)
    page.wait_for_function("document.querySelector('.placed-home-character').style.getPropertyValue('--portrait-w')")
    assert 'roy-revised' in portrait.get_attribute('src')
    assert page.evaluate("""async()=>{
      const app=document.querySelector('#app'), im=new Image();
      im.src='task144-background.png'; await im.decode();
      return getComputedStyle(app).backgroundImage.includes('task144-background.png') &&
        Array.from(document.querySelectorAll('.home-menu use')).every(e=>e.getBBox().width>0);
    }""")
    if out and w==390:
        capture(page,out/'roy-default.jpg')
    for ids in ([0,2,24,36,4],[8,14,3]):
        assert page.evaluate("""async ids=>commitSave({...S,party:Array.from({length:5},(_,i)=>ids[i]??null),
            owned:{...S.owned,...Object.fromEntries(ids.map(id=>[id,1]))}})""",ids)
        page.reload()
        assert page.evaluate('async()=>await saveReady')
        for id in ids:
            if id != 3:
                page.wait_for_function("document.querySelector('.placed-home-character')?.style.getPropertyValue('--portrait-w')")
                rect=page.evaluate("""()=>{
                  const image=document.querySelector('.home-character');
                  const b=image.getBoundingClientRect(),s=image.parentElement.getBoundingClientRect();
                  return [b.left-s.left,s.right-b.right,b.top-s.top,s.bottom-b.bottom,
                    Number(image.dataset.approvedWidth),Math.abs(b.width/b.height-image.naturalWidth/image.naturalHeight)];
                }""")
                assert min(rect[:4])>=-1 and rect[4]==w and rect[5]<.002,(id,w,rect)
            else:
                assert portrait.get_attribute('src')=='art/featured/ignis.webp'
            assert page.evaluate('document.documentElement.scrollWidth===innerWidth')
            for height in page.locator('.home-arrow, .home-actions button, .home-menu button, .home-settings').evaluate_all('es=>es.map(e=>e.offsetHeight)'):
                assert height>=44
            if out and w==390:
                capture(page,out/f'{ASSETS[id]}.jpg')
            button('次の編成キャラ').click()
        button('前の編成キャラ').click()
        assert portrait.is_visible()
    button('設定').click()
    page.locator('#profile-name-input').fill('星界調査隊')
    button('名前を保存').click()
    page.locator('#close-settings').click()
    assert page.locator('#home-player-name').inner_text()=='星界調査隊'
    for label,screen in [('クエスト','stage'),('ミッション 初回支援','trial-missions'),('編成','party'),
                         ('強化','growth'),('召喚','gacha'),('図鑑','units'),('ショップ','shop')]:
        button(label).click()
        assert page.evaluate('expected=>screen===expected',screen)
        if screen=='party':
            page.locator('.formation-slot button').nth(1).click()
            button('左へ').click()
            page.wait_for_function('S.party[0]===14')
        button('ホーム').click()
        if screen=='party':
            assert 'luna-q92' in portrait.get_attribute('src')
    ctx.close()
    print(browser.browser_type.name,w,h,'PASS',flush=True)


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
        for w,h in VIEWPORTS:
            run(browser,f'http://127.0.0.1:{server.server_port}/trial-137/',w,h,args.out)
        browser.close()


if __name__=='__main__':
    main()
