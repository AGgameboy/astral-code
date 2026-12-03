"""Capture additional actual states and two separate design mockups on loopback."""
import argparse
from functools import partial
from http.server import ThreadingHTTPServer
from pathlib import Path
import shutil
from threading import Thread

from check import Quiet, capture
from playwright.sync_api import sync_playwright


def run(page, url, out):
    page.goto(url + '/trial-137/')
    assert page.evaluate("async()=>await saveReady && VERSION==='0.1.145-test'")
    button = lambda name: page.get_by_role('button', name=name, exact=True)
    page.evaluate("async()=>{if (!await commitSave({...S,stage:5,gold:0,levels:{...S.levels,0:21}})) throw Error('fixture');render();}")
    button('強化').click()
    page.locator('button[onclick="detail(0)"]').click()
    page.locator('#upgrade-confirm').scroll_into_view_if_needed()
    assert page.locator('#upgrade-confirm').is_disabled()
    assert '不足' in page.locator('#upgrade-cost').inner_text()
    capture(page, out/'35-material-shortfall.jpg')

    button('ホーム').click()
    button('クエスト').click()
    page.get_by_role('button', name='降臨', exact=False).first.click()
    page.locator('.choice-list button').first.click()
    page.locator('.quest:not(:disabled)').first.click()
    page.locator('.battle-arena').wait_for()
    assert page.evaluate("B.mode==='raid' && B.waves.length>1")
    button('メニュー').click()
    capture(page, out/'36-battle-settings.jpg')
    button('戦闘を再開').click()

    # Freeze only the existing timed wave transition for the screenshot.
    page.evaluate('async()=>{await finish(true,{});clearTimeout(B.waveTimer);}')
    page.locator('#wave-title').wait_for()
    capture(page, out/'37-raid-intermission.jpg')

    confirmations = []
    def confirm(dialog):
        confirmations.append((dialog.type, dialog.message))
        if len(confirmations) == 1:
            dialog.dismiss()
        else:
            dialog.accept()
    page.on('dialog', confirm)
    button('挑戦を中断').click()
    assert page.locator('#wave-title').is_visible()
    capture(page, out/'38-retreat-cancelled.jpg')
    button('挑戦を中断').click()
    assert page.locator('.stage-screen').is_visible()
    capture(page, out/'39-retreat-confirmed.jpg')
    assert confirmations == [('confirm','この挑戦の進行を破棄してクエスト一覧へ戻りますか？')]*2
    print('PASS: shortage, battle menu, raid intermission, native confirmation cancel and accept')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('site', type=Path)
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    for suffix in ('html','css'):
        name = f'party-mockup.{suffix}'
        shutil.copyfile(Path(__file__).with_name(name), args.site/name)
    args.out.mkdir(parents=True, exist_ok=True)
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=args.site)) as server, sync_playwright() as playwright:
        Thread(target=server.serve_forever,daemon=True).start()
        browser=playwright.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
        page=browser.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,device_scale_factor=1)
        url=f'http://127.0.0.1:{server.server_port}'
        run(page,url,args.out)
        for view,name in (('party','party-presets.jpg'),('quest','quest-preparation.jpg')):
            page.goto(url + f'/party-mockup.html?view={view}')
            assert page.locator(f'#{view}').is_visible()
            assert page.evaluate("async()=>{await Promise.all([...document.images].map(img=>img.decode()));return document.documentElement.scrollWidth===innerWidth}")
            capture(page,args.out.parent/name)
        browser.close()


if __name__=='__main__':
    main()
