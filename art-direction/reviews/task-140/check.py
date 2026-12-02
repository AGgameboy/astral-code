"""Capture the isolated before/after views and verify changed UI paths."""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from PIL import Image
from playwright.sync_api import sync_playwright

SCREENS = [
    ('01-home', None, 'home'), ('02-quest', 'クエスト', 'stage'),
    ('03-party', '編成', 'party'), ('04-growth', '強化', 'growth'),
    ('05-catalog', '図鑑', 'units'), ('06-summon', '召喚', 'gacha'),
]


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def capture(page, path):
    page.evaluate("""async()=>{await document.fonts.ready; await Promise.all([...document.images]
      .filter(i=>{const r=i.getBoundingClientRect(); return r.bottom>0 && r.top<innerHeight && r.width>0})
      .map(i=>i.decode()));}""")
    page.screenshot(path=path, quality=86, animations='disabled')


def ui_check(page, state):
    assert page.evaluate('document.documentElement.scrollWidth === innerWidth')
    assert page.locator('#head .brand, .home-title').count() == 0
    if state == 'home':
        assert page.locator('.home-metrics').inner_text().count('スタミナ') == 1
        assert page.locator('.home-metrics progress').count() == 2
        label = page.locator('.home-name b')
        first = label.inner_text()
        page.locator('#home-portrait-next').click()
        assert label.inner_text() != first
        page.locator('#home-portrait-prev').click()
        assert label.inner_text() == first
        page.get_by_role('button',name='ミッション・初回支援').click()
        page.get_by_role('heading',name='ミッション・初回支援').wait_for()
        page.get_by_role('button',name='ホーム',exact=True).click()
    if state == 'stage':
        assert page.locator('main img[src^="art/panels/"]:visible').count() == 0
        assert page.locator('.quest').first.bounding_box()['height'] >= 44
        assert page.locator('.quest').first.evaluate('e=>e.scrollHeight<=e.clientHeight+1')
        assert page.locator('.quest').first.locator('b').evaluate("e=>getComputedStyle(e).fontSize") == '17px'
        page.get_by_role('button',name='イベント',exact=True).click()
        page.get_by_role('button',name='素材採取へ').click()
        assert '消費 5' in page.locator('.gather-quest').first.inner_text()
        assert page.locator('main img[src^="art/panels/"]:visible').count() == 0
        page.get_by_role('button',name='ストーリー').click()
    if state in ('party','growth','units'):
        assert page.locator('.character-list').evaluate("e=>getComputedStyle(e).gridTemplateColumns.split(' ').length") == 5
        for box in page.locator('.unit-tile').evaluate_all('es=>es.map(e=>[e.offsetWidth,e.offsetHeight])'):
            assert abs(box[0]-box[1]) <= 1 and box[1] >= 44, (state,box)
        if state == 'units':
            page.locator('[data-unit-filter=owned]').select_option('unowned')
            assert '未所持' in page.locator('.unit-tile').first.get_attribute('aria-label')
            page.locator('.unit-tile').first.click()
            page.get_by_role('button',name='図鑑へ戻る').wait_for()
        if state in ('party','growth'):
            tile=page.locator('.unit-tile[data-unit-info]').first
            tile.scroll_into_view_if_needed()
            box=tile.bounding_box()
            page.mouse.move(box['x']+box['width']/2,box['y']+box['height']/2)
            page.mouse.down()
            page.locator('#unit-info[open]').wait_for()
            page.mouse.up()
            page.evaluate("document.querySelector('#unit-info').close()")
        if state == 'party':
            original = page.evaluate('({party:S.party,owned:S.owned})')
            page.evaluate("async()=>{if(!await commitSave({...S,owned:{...S.owned,2:1}})) throw Error('fixture')}")
            page.locator('.formation-slot button').nth(1).click()
            assert page.evaluate("S.party.filter(id=>id!=null).every(id=>!document.querySelector('.character-list [data-unit-info=\"'+id+'\"]'))")
            page.get_by_label('編成の順序').select_option('species')
            page.get_by_label('編成の順序').select_option('element')
            old=page.evaluate('S.party.slice()')
            page.get_by_role('button',name='左へ').click()
            page.wait_for_function('(id)=>S.party[0]===id',arg=old[1])
            page.locator('.formation-slot button').last.click()
            page.locator('.character-list [data-unit-info="2"]').click()
            page.wait_for_function('S.party[4]===2')
            assert page.evaluate('state=>commitSave({...S,...state})',original)


def run(browser, folder, output, width, changed):
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=folder)) as server:
        Thread(target=server.serve_forever,daemon=True).start()
        url=f'http://127.0.0.1:{server.server_port}/trial-137/'

        def session():
            context=browser.new_context(viewport={'width':width,'height':844},device_scale_factor=1,is_mobile=True,has_touch=True)
            context.add_init_script("""let seed=140;
                Math.random=()=>((seed=(Math.imul(1664525,seed)+1013904223)>>>0)/4294967296);""")
            page=context.new_page()
            page.goto(url)
            assert page.evaluate("async()=>await saveReady && VERSION==='0.1.138-test'") and page.evaluate('innerWidth')==width
            return context,page

        ctx,page=session()
        for name,label,state in SCREENS:
            if label:
                page.get_by_role('button',name='ホーム',exact=True).click()
                page.get_by_role('button',name=label,exact=True).click()
            assert page.evaluate('expected=>screen===expected',state)
            if width==390:
                capture(page,output/f'{name}.jpg')
            if changed:
                ui_check(page,state)
        ctx.close()
        coordinates=[]
        for win in (True,False):
            ctx,page=session()
            page.get_by_role('button',name='クエスト',exact=True).click()
            page.locator('.quest').first.click()
            page.locator('.battle-arena').wait_for()
            assert page.evaluate('S.trial137.energy===21')
            if width==390 and win:
                capture(page,output/'07-battle.jpg')
            page.evaluate('win=>Promise.all([finish(win,{}),finish(win,{})])',win)
            page.get_by_role('heading',name='勝利' if win else '敗北',exact=True).wait_for()
            assert page.evaluate('win=>S.gem===(win?3100:3000) && !S.trial137.pending',win)
            if width==390:
                capture(page,output/('08-victory.jpg' if win else '09-defeat.jpg'))
            if changed:
                coords=[page.locator(selector).bounding_box() for selector in (
                    '.result-stage','#result-title','.result-roster','.result-reward-area',
                    '.final-actions .primary-action','.final-actions button:last-child')]
                coordinates.append([round(box['y'],1) for box in coords])
                assert page.evaluate('document.documentElement.scrollWidth===innerWidth')
                area=page.locator('.result-reward-area')
                area.evaluate("""e=>{for(let i=0;i<80;i++){const p=document.createElement('p');p.textContent='報酬領域確認 '+i;e.append(p)}}""")
                area.evaluate('e=>{e.scrollTop=e.scrollHeight}')
                assert area.evaluate('e=>e.scrollTop>0')
                assert [round(page.locator(s).bounding_box()['y'],1) for s in ('.final-actions .primary-action','.final-actions button:last-child')]==coordinates[-1][-2:]
            ctx.close()
        if changed:
            assert coordinates[0]==coordinates[1], coordinates
            print(width, 'PASS', coordinates[0], flush=True)


def main():
    parser=argparse.ArgumentParser()
    for key in ('before','after','output'):
        parser.add_argument(key,type=Path)
    args=parser.parse_args()
    for mode in ('before','after'):
        (args.output/mode).mkdir(parents=True,exist_ok=True)
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
        run(browser,args.before,args.output/'before',390,False)
        for width in (390,320,768):
            run(browser,args.after,args.output/'after',width,True)
        browser.close()
    sheet=Image.new('RGB',(6*196,3*430),'#192a42')
    for index, before in enumerate(sorted((args.output/'before').glob('*.jpg'))):
        for side, path in enumerate((before,args.output/'after'/before.name)):
            with Image.open(path) as image:
                assert image.size==(390,844)
                sheet.paste(image.resize((190,411),Image.Resampling.LANCZOS),
                            ((index%3*2+side)*196+3,(index//3)*430+9))
    sheet.save(args.output/'comparison.jpg',quality=91)


if __name__=='__main__':
    main()
