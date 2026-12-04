"""Check the former text contract against the current campaign state contract."""
import argparse
from functools import partial
from http.server import ThreadingHTTPServer
import os
from pathlib import Path
from threading import Thread

from playwright.sync_api import expect, sync_playwright
from check_schedule import A, BOOT, DAY, GRACE, Quiet, missions, open_page, snapshot, win_stage

LEGACY = '期間限定ミッション（試作）は開催期間外です。'


def run(browser, url, width, out):
    with browser.new_context(viewport={'width':width,'height':844}, timezone_id='Asia/Tokyo',
                             reduced_motion='reduce') as context:
        context.add_init_script(BOOT)
        page = open_page(context, url, A-1)
        missions(page)
        assert not page.get_by_text(LEGACY, exact=True).count()
        before = page.locator('[data-campaign="prototype-a"]')
        expect(before.locator('h4')).to_have_text('開催予定')
        expect(before).to_contain_text('UTC+09:00')
        assert not before.get_by_role('button').count()
        if out and width == 390:
            page.screenshot(path=out / 'before-start.jpg', quality=83, animations='disabled')

    cases = (
        ('prototype-a', A, '開催中', False),
        ('prototype-a', A+DAY+GRACE-1, '開催終了', True),
        ('prototype-a', A+DAY+GRACE, '開催終了', False),
        ('prototype-b', A+2*DAY, '復刻開催中', False),
        ('prototype-b', A+3*DAY+GRACE, '開催終了', False),
    )
    for campaign, now, label, has_grace_claim in cases:
        with browser.new_context(viewport={'width':width,'height':844}, timezone_id='Asia/Tokyo') as context:
            context.add_init_script(BOOT)
            page = open_page(context, url, now)
            ended = label == '開催終了'
            if ended:
                page.evaluate("""async id=>{
                  const trial=trialNew();
                  trial.limitedMissions={[id+':event-7-win']:'earned'};
                  if(!await commitSave({...S,trial137:trial})) throw Error('fixture');
                }""", campaign)
            missions(page)
            scope = page.locator(f'[data-campaign="{campaign}"]')
            expect(scope.locator('h4')).to_have_text(label)
            claim = scope.get_by_role('button', name='期間課題の星石を受領')
            if has_grace_claim:
                expect(claim).to_be_visible()
                expect(scope).to_contain_text('受領期限')
            elif ended:
                expect(scope.get_by_text('受領期限切れ',exact=True)).to_be_visible()
                assert not claim.count()
                before = snapshot(page)
                page.evaluate('(id)=>claimLimitedMission(id)', campaign)
                assert snapshot(page) == before
            else:
                expect(scope.get_by_text('対象イベントに勝利してください。',exact=True)).to_be_visible()
                assert not claim.count()
                win_stage(page)
                assert page.evaluate("""id=>S.eventFirstClears[7] &&
                   S.trial137.limitedMissions[id+':event-7-win']==='earned'""", campaign)
    print(browser.browser_type.name, browser.version, width,
          'legacy phrase absent; upcoming, active, grace -1 ms, exact expiry, rerun, no expired write PASS', flush=True)


def main():
    p=argparse.ArgumentParser()
    p.add_argument('site',type=Path)
    p.add_argument('--webkit',action='store_true')
    p.add_argument('--out',type=Path)
    a=p.parse_args()
    if a.out:
        a.out.mkdir(parents=True,exist_ok=True)
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=a.site)) as server, sync_playwright() as pw:
        Thread(target=server.serve_forever,daemon=True).start()
        browser=pw.webkit.launch(executable_path=os.getenv('ASTRAL_WEBKIT_EXECUTABLE')) if a.webkit else pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
        url=f'http://127.0.0.1:{server.server_port}/trial-137/'
        for width in (390,320,768):
            run(browser,url,width,a.out)
        browser.close()

if __name__=='__main__':
    main()
