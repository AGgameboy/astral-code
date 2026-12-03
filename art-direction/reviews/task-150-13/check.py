"""Render TASK-150-13 comparisons without changing the game files or real saves."""
import argparse
from functools import partial
from hashlib import sha256
from io import BytesIO
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
from threading import Thread

from playwright.sync_api import sync_playwright
from PIL import Image, ImageChops

HERE = Path(__file__).resolve().parent


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def save_image(page, path):
    page.evaluate("""async()=>{await document.fonts.ready;
      await Promise.all([...document.images].filter(img=>img.loading!=='lazy').map(img=>img.decode().catch(()=>{})));}""")
    page.screenshot(path=path, animations='disabled', quality=87)


def run(browser, url, width, output):
    contexts = [browser.new_context(viewport={'width':width,'height':844},is_mobile=True,has_touch=True,device_scale_factor=1)
                for _ in range(3)]
    pages = [context.new_page() for context in contexts]
    modes = ('before','preferred','fallback')
    cdp = contexts[1].new_cdp_session(pages[1]) if browser.browser_type.name=='chromium' else None
    measured=[]
    list_screens=('02-party','03-growth','04-catalog')
    for mode,page in zip(modes,pages):
        page.goto(url + '/trial-137/')
        assert page.evaluate('async()=>await saveReady')
        page.evaluate("""async()=>{const owned={...S.owned,5:1,6:1,9:1,13:1,17:1,21:1,23:1};
          if(!await commitSave({...S,owned,levels:{...S.levels,5:25,6:50},stage:5,gem:1234567890,gold:9876543210}))
          throw Error('fixture');localStorage.setItem(profileNameKey(),'星界神殿の長いプレイヤー名を確認');render();}""")
        if mode!='before':
            page.add_style_tag(path=HERE/'type-study.css')
            page.evaluate('(mode)=>document.querySelector("#app").dataset.typeStudy=mode',mode)

    css=Path(HERE/'type-study.js').read_text()
    def snapshot(name):
        for mode,page in zip(modes,pages):
            if mode!='before':
                page.evaluate(css,mode)
                assert page.evaluate("document.documentElement.scrollWidth===innerWidth")
                assert page.locator('#head button,#review-navigation button').evaluate_all(
                    'es=>es.length===6 && es.every(e=>e.offsetWidth>=44 && e.offsetHeight>=44)')
                assert page.locator('.review-header-top').evaluate_all(
                    'es=>es.every(e=>e.scrollWidth<=e.clientWidth+1)'),(name,mode,'header')
                if name=='02-party':
                    assert page.locator('main h2').inner_text()=='編成'
                if name=='05-summon':
                    for action in page.locator('.summon-actions button').all():
                        action.scroll_into_view_if_needed()
                        assert action.evaluate("""e=>{const r=e.getBoundingClientRect();
                          return r.height>=44 && r.bottom<=document.querySelector('#review-navigation').getBoundingClientRect().top+1;}""")
            if output and (mode!='fallback' or name in ('02-party','04-catalog')):
                save_image(page,output/f'{name}-{mode}.jpg')
        if name in list_screens:
            lists=[]
            for page,mode in zip(pages,modes):
                grid=page.locator('main .character-list')
                state=grid.evaluate("""async grid=>{
                  await document.fonts.ready;
                  await Promise.all([...grid.querySelectorAll('img')].map(x=>x.decode().catch(()=>{})));
                  const css=['fontFamily','fontSize','fontStyle','fontWeight','lineHeight','letterSpacing','textAlign',
                    'color','backgroundColor','borderColor','display','gridTemplateColumns','aspectRatio','position',
                    'padding','gap','whiteSpace'];
                  const props=e=>Object.fromEntries(css.map(k=>[k,getComputedStyle(e)[k]]));
                  const rect=e=>Object.values(e.getBoundingClientRect().toJSON()).slice(0,4);
                  const cards=[...grid.querySelectorAll('.unit-tile')];
                  return {markup:grid.outerHTML, columns:getComputedStyle(grid).gridTemplateColumns.split(' ').length,
                    square:cards.every(e=>Math.abs(e.offsetWidth-e.offsetHeight)<=1 && e.offsetHeight>=44),
                    count:cards.length, nodes:[grid,...grid.querySelectorAll('*')].map(e=>[rect(e),props(e)])};
                }""")
                assert state['columns']==5 and state['count'] and state['square'],(name,mode)
                assert grid.locator('.study-name,.study-hp').count()==0
                # Ignore the transient opacity of Chromium's overlay scrollbar.
                png=grid.screenshot(animations='disabled',
                    style='main .character-list { scrollbar-width: none !important; }')
                with Image.open(BytesIO(png)) as img:
                    pixels=img.convert('RGB')
                lists.append((state,pixels))
                if output and mode in ('before','preferred'):
                    (output/f'{name}-list-{mode}.png').write_bytes(png)
            baseline=lists[0][1]
            for mode,(state,pixels) in zip(modes[1:],lists[1:]):
                assert state==lists[0][0],(name,mode,'list markup/computed styles/geometry')
                delta=ImageChops.difference(baseline,pixels)
                maximum=max(high for _,high in delta.getextrema())
                changed=sum(1 for value in delta.get_flattened_data() if any(value))
                assert maximum<=2 and changed<=baseline.width*baseline.height*0.005,(name,mode,maximum,changed)
                measured.append({'screen':name,'width':width,'mode':mode,'columns':5,
                                 'cards':state['count'],'maxPixelChannelDelta':maximum,'changedPixels':changed,
                                 'baselinePixelsSHA256':sha256(baseline.tobytes()).hexdigest()})
            print(browser.browser_type.name,width,name,'baseline DOM, style, geometry and raster check PASS',flush=True)
        if cdp and name in ('02-party','04-catalog'):
            for page,mode in zip(pages[1:],modes[1:]):
                with_font=page.context.new_cdp_session(page)
                try:
                    with_font.send('DOM.enable')
                    with_font.send('CSS.enable')
                    root=with_font.send('DOM.getDocument')['root']['nodeId']
                    for selector in ('main h2',):
                        node=with_font.send('DOM.querySelector',{'nodeId':root,'selector':selector})['nodeId']
                        fonts=with_font.send('CSS.getPlatformFontsForNode',{'nodeId':node})['fonts']
                        family='Noto Serif CJK JP' if selector=='main h2' and mode=='preferred' else 'Noto Sans CJK JP'
                        assert any(item['familyName']==family and item['glyphCount']>0 for item in fonts),(mode,selector,fonts)
                        measured.append({'mode':mode,'screen':name,'selector':selector,'font':family})
                finally:
                    with_font.detach()

    def visit(label):
        for page in pages:
            page.get_by_role('button',name=label,exact=True).click()

    def check_details(kind):
        titles=[]
        for page in pages:
            card=page.locator('.character-list .unit-tile').first
            if kind=='catalog':
                card.tap()
                page.locator('.unit-detail').wait_for()
                titles.append(page.locator('main h2').inner_text())
                page.get_by_role('button',name='図鑑へ戻る',exact=True).click()
            else:
                card.scroll_into_view_if_needed()
                rect=card.bounding_box()
                page.mouse.move(rect['x']+rect['width']/2,rect['y']+rect['height']/2)
                page.mouse.down()
                dialog=page.locator('#unit-info')
                dialog.wait_for(state='visible')
                page.mouse.up()
                titles.append(dialog.locator('h2').inner_text())
                dialog.get_by_role('button',name='閉じる').click()
        assert titles[0] and len(set(titles))==1,(kind,titles)
        print(browser.browser_type.name,width,kind,'existing detail gesture PASS',flush=True)

    snapshot('01-home')
    visit('編成')
    snapshot('02-party')
    check_details('party')
    visit('強化')
    snapshot('03-growth')
    check_details('growth')
    visit('図鑑')
    snapshot('04-catalog')
    check_details('catalog')
    visit('召喚')
    snapshot('05-summon')
    visit('ホーム')
    visit('クエスト')
    visit('ストーリー')
    for page in pages:
        page.locator('.choice-list button').first.click()
    snapshot('06-quest')
    visit('ショップ')
    snapshot('07-shop')
    visit('設定')
    snapshot('08-settings')
    if cdp:
        cdp.detach()
    for context in contexts:
        context.close()
    print(browser.browser_type.name,width,'normal screens, forced font fallback and controls PASS',flush=True)
    return measured


def designs(browser, root, output):
    with TemporaryDirectory() as temp:
        path=Path(temp)/'trial-137'
        path.mkdir()
        for name in ('art','ui.css','icons.svg','frame.svg'):
            (path/name).symlink_to((root/'trial-137'/name).resolve())
        for name in ('design-party.html','design-quest.html','type-study.css','party-preview.css'):
            shutil.copyfile(HERE/name,path/name)
        with ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=temp)) as server:
            Thread(target=server.serve_forever,daemon=True).start()
            for width in (320,390,768):
                page=browser.new_page(viewport={'width':width,'height':844},is_mobile=True,has_touch=True,device_scale_factor=1)
                page.goto(f'http://127.0.0.1:{server.server_port}/trial-137/design-quest.html')
                for name,label in (('quest','PT選択・編集へ'),('party','クエスト確認へ戻る')):
                    assert page.locator('main h2').inner_text()=='編成'
                    link=page.get_by_role('link',name=label)
                    link.scroll_into_view_if_needed()
                    assert link.evaluate('e=>e.offsetHeight>=44 && document.documentElement.scrollWidth===innerWidth')
                    if output and width==390:
                        save_image(page,output/f'design-{name}.jpg')
                    with page.expect_navigation(wait_until='load'):
                        link.click()
                page.context.close()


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
        browser=p.webkit.launch(executable_path=os.getenv('ASTRAL_WEBKIT_EXECUTABLE')) if args.webkit else p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
        metrics=[]
        for width in (390,320,768):
            metrics.extend(run(browser,f'http://127.0.0.1:{server.server_port}',width,args.out if width==390 else None))
        designs(browser,args.site,args.out)
        print(browser.browser_type.name,'design names and return links PASS',flush=True)
        if args.out:
            (args.out/'measurements.json').write_text(json.dumps(metrics,ensure_ascii=False,indent=2)+'\n')
        browser.close()


if __name__=='__main__':
    main()
