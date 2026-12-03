"""Check quest-card states, then export and measure separate design-only screens."""
import argparse
from functools import partial
from http.server import ThreadingHTTPServer
from pathlib import Path
import re
import shutil
from tempfile import TemporaryDirectory
from threading import Thread

from check import Quiet, capture
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
OLD = 'astral-code-task-150-06-review.zip'


def visit_quests(page, root, capture_dir, after):
    page.goto(root + '/trial-137/')
    assert page.evaluate('async()=>await saveReady')
    page.evaluate("async()=>{if (!await commitSave({...S,stage:5})) throw Error('fixture');render();}")
    button = lambda name: page.get_by_role('button', name=name, exact=True)
    button('クエスト').click()
    button('ストーリー').click()
    page.locator('.choice-list button').first.click()

    colors = {}
    def check(key):
        pairs = [page.locator('.quest:not(:disabled)').first, page.locator('.quest:disabled').first]
        for selector in pairs:
            selector.wait_for(state='visible')
        palette = [part.evaluate("""e=>{const s=getComputedStyle(e);
          const chip=e.querySelector('.enemy-affinity');
          return {background:s.backgroundImage,border:s.borderTopColor,opacity:s.opacity,
                  attribute:chip&&[chip.textContent,getComputedStyle(chip).color],disabled:e.disabled,height:e.offsetHeight};}""") for part in pairs]
        assert [entry['disabled'] for entry in palette] == [False, True]
        assert float(palette[0]['opacity']) == 1 and float(palette[1]['opacity']) < 1
        assert all(entry['height'] >= 44 for entry in palette)
        if after:
            assert all('rgb(33, 54, 80)' in part['background'] and part['border']=='rgb(185, 155, 98)' for part in palette)
        else:
            assert all('rgb(56, 44, 71)' in part['background'] for part in palette), palette
        colors[key] = palette
        if capture_dir:
            capture(page, capture_dir/f'{key}.jpg')

    check('12-story')
    button('カテゴリへ戻る').click()
    page.get_by_role('button', name='降臨', exact=False).first.click()
    page.locator('.choice-list button').first.click()
    check('14-raid')
    page.locator('.quest:not(:disabled)').first.click()
    page.locator('.battle-arena').wait_for()
    button('メニュー').click()
    page.once('dialog',lambda dialog:dialog.accept())
    button('降臨を中断').click()
    check('39-retreat-return')
    button('カテゴリへ戻る').click()
    button('素材採取').click()
    check('16-gather')
    return colors


def export_mockups(page, site, output):
    page.evaluate("""()=>{S={...S,owned:{...S.owned,5:1,6:1,9:1,13:1,17:1,21:1}};go('party');}""")
    parts = page.evaluate("""()=>{
      const safe=node=>{
        const clone=node.cloneNode(true);
        for(const el of [clone,...clone.querySelectorAll('*')]) {
          for (const name of el.getAttributeNames()) if (name.startsWith('on')) el.removeAttribute(name);
        }
        return clone.outerHTML;
      };
      return {head:safe(document.querySelector('#head')), nav:safe(document.querySelector('#review-navigation')),
              party:[...document.querySelector('#main').children].map(safe)};
    }""")
    source=(site/'trial-137/index.html').read_text()
    shared_css='\n'.join(re.findall(r'<style(?:\s[^>]*)?>.*?</style>|<link rel="stylesheet"[^>]*>',source.split('</head>')[0], re.S))
    presets='<div class="design-presets" aria-label="PT選択の配置">' + ''.join(
        f'<span{" aria-current=true" if i==1 else ""}>PT{i}</span>' for i in range(1,6)) + '</div>'
    note='<p class="design-label">設計見本 · 操作・保存なし</p>'
    for name in ('party','quest'):
        other='quest' if name=='party' else 'party'
        link=f'<a href="design-{other}.html">' + ('出撃前編成へ戻る' if name=='party' else 'PT選択・編集へ') + '</a>'
        action='<div class="design-actions">' + link + ('<span>出撃する</span>' if name=='quest' else '') + '</div>'
        title=parts['party'][0] if name=='party' else '<h2>出撃前編成</h2>'
        stage='' if name=='party' else '<section class="design-quest"><b>ストーリー · STAGE 1</b><p>出撃する編成を確認</p></section>'
        body=title+note+stage+presets+''.join(parts['party'][1:])+action
        (output/f'design-{name}.html').write_text(f'''<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>出撃編成の設計見本</title>
{shared_css}
<link rel="stylesheet" href="party-preview.css">
</head><body><div id="app">{parts['head']}<main id="main" class="party-screen">{body}</main>{parts['nav']}</div></body></html>
''')
    if output.resolve() != HERE:
        shutil.copyfile(HERE/'party-preview.css',output/'party-preview.css')


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('before',type=Path)
    parser.add_argument('after',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    import json
    args.output.mkdir(parents=True,exist_ok=True)
    for name in ('before','after'):
        (args.output/name).mkdir(exist_ok=True)
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=args.before)) as old, \
         ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=args.after)) as new, sync_playwright() as p:
        for server in (old,new):
            Thread(target=server.serve_forever,daemon=True).start()
        browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
        context=browser.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,device_scale_factor=1)
        page=context.new_page()
        data={name:visit_quests(page,f'http://127.0.0.1:{server.server_port}',args.output/name,name=='after')
              for name,server in (('before',old),('after',new))}
        for name in data['before']:
            for a,b in zip(data['before'][name],data['after'][name]):
                assert a['attribute']==b['attribute'] and a['opacity']==b['opacity'],name
        (args.output/'quest-colors.json').write_text(json.dumps(data,indent=2)+'\n')
        export_mockups(page,args.after,args.output)
        context.close()
        with TemporaryDirectory() as temp:
            root=Path(temp)
            site=root/'trial-137'
            site.mkdir()
            for name in ('art','ui.css','frame.svg','icons.svg'):
                (site/name).symlink_to((args.after/'trial-137'/name).resolve())
            for name in ('party-preview.css','design-party.html','design-quest.html'):
                shutil.copyfile(args.output/name,site/name)
            with ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=root)) as server:
                Thread(target=server.serve_forever,daemon=True).start()
                for width,height in ((320,568),(390,844),(768,1024)):
                    page=browser.new_page(viewport={'width':width,'height':height},is_mobile=True,has_touch=True,device_scale_factor=1)
                    page.goto(f'http://127.0.0.1:{server.server_port}/trial-137/design-quest.html')
                    for view,label in (('quest','PT選択・編集へ'),('party','出撃前編成へ戻る')):
                        assert page.locator('#head.review-header button, #review-navigation button, .design-actions a').evaluate_all(
                            'es=>es.length===7 && es.every(e=>e.offsetWidth>=44 && e.offsetHeight>=44)')
                        page.locator('.character-list .unit-tile').first.wait_for(state='attached', timeout=4000)
                        assert page.locator('main').evaluate('e=>e.scrollWidth<=e.clientWidth+1')
                        assert page.evaluate('document.documentElement.scrollWidth===innerWidth')
                        target='party' if view=='quest' else 'quest'
                        link=page.get_by_role('link',name=label)
                        link.scroll_into_view_if_needed()
                        assert link.evaluate("e=>e.getBoundingClientRect().bottom <= document.querySelector('#review-navigation').getBoundingClientRect().top+1")
                        if width==390:
                            capture(page,args.output/f'design-{view}.jpg')
                        with page.expect_navigation(wait_until='load'):
                            link.click()
                        assert page.url.endswith(f'/design-{target}.html')
                    page.close()
                    print(f'Design {width}×{height}: PASS')
        browser.close()
    print('Quest states: supported and locked colors verified; retreat return verified')


if __name__=='__main__':
    main()
