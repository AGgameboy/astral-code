"""Run the mission prototype on a fresh loopback origin and disposable saves."""
import argparse
from datetime import datetime, timezone
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright

BOOT = """const key='astral137-astralSave';
if (!localStorage.getItem(key)) localStorage.setItem(key,JSON.stringify({
  gem:3210,gold:1500,owned:{0:1,4:1,8:1,12:1},party:[0,4,8,12],
  levels:{},stage:5,pity:0,eventCleared:6
}));"""
A = 1893456000000
DAY = 86400000


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def set_time(page, milliseconds):
    page.clock.set_fixed_time(datetime.fromtimestamp(milliseconds/1000, timezone.utc))


def open_page(context, url, now):
    page = context.new_page()
    page.set_default_timeout(12000)
    if now is not None:
        set_time(page, now)
    page.on('dialog', lambda dialog: dialog.dismiss())
    page.goto(url)
    assert page.evaluate('async()=>await saveReady')
    return page


def snapshot(page):
    return page.evaluate("""async()=>({
      record:await saveStore.read(activeSaveKey()),
      mirror:localStorage.getItem(activeSaveKey()),
      state:JSON.stringify(S)
    })""")


def missions(page):
    page.evaluate("go('trial-missions')")


def win_stage(page, stage=7, finish_at=None):
    page.evaluate("""async n=>{
      questMode='event';
      screen='stage';
      await trialStart(n,'event');
      if (!B || B.n!==n || B.mode!=='event' ||
          S.party.join()!=='0,4,8,12,') throw new Error('Unexpected battle entry');
    }""", stage)
    if finish_at is not None:
        set_time(page, finish_at)
    page.evaluate("""async()=>{
      B.wave=B.waves.length-1;
      await finish(true);
    }""")
    page.wait_for_function("screen==='result' && !saveBusy")


def run(browser, url, out):
    with browser.new_context(viewport={'width':390,'height':844}, reduced_motion='reduce') as context:
        context.add_init_script(BOOT)
        page = open_page(context, url, A-1)
        assert page.evaluate("""async()=>S.parties.length===5 && S.selectedParty===0 &&
          S.trial137===undefined && (await saveStore.read(activeSaveKey()))===null""")
        assert page.evaluate("""async()=>{await withSaveLock(()=>commitSave(
          {...S,trial137:trialNew()}));return S.trial137!==undefined;}""")
        page.evaluate("""async()=>{const old={...S.trial137};delete old.limitedMissions;
          await withSaveLock(()=>commitSave({...S,trial137:old}));}""")
        page.reload()
        assert page.evaluate("async()=>await saveReady && S.trial137.limitedMissions===undefined")
        missions(page)
        assert page.get_by_text('期間限定ミッション（試作）は開催期間外です。').is_visible()
        win_stage(page, finish_at=A)
        assert page.evaluate("S.gem===3360 && S.eventFirstClears[7] && !Object.keys(S.trial137.limitedMissions).length")
        win_stage(page, 6)
        assert page.evaluate("!Object.keys(S.trial137.limitedMissions).length")
        before_target = page.evaluate("S.gem")
        win_stage(page)
        assert page.evaluate("S.eventFirstClears[7] && S.trial137.limitedMissions['prototype-a:event-7-win']==='earned'")
        assert page.evaluate("S.gem") == before_target
        missions(page)
        claim = page.get_by_role('button',name='期間課題の星石を受領')
        assert claim.is_visible()
        if out:
            claim.scroll_into_view_if_needed()
            page.screenshot(path=out/'01-eligible.jpg',quality=86,animations='disabled')

        loser = open_page(context,url,None)
        missions(loser)
        before = snapshot(page)
        assert page.evaluate("""async()=>{
          const put=IDBObjectStore.prototype.put;
          let aborted=false;
          IDBObjectStore.prototype.put=function(...args) {
            const request=put.apply(this,args);
            request.addEventListener('success',()=>{
              this.transaction.abort();
              aborted=true;
            });
            return request;
          };
          try {await claimLimitedMission('prototype-a');}
          finally {IDBObjectStore.prototype.put=put;}
          return aborted;
        }""")
        assert snapshot(page)==before
        page.evaluate("""async()=>await Promise.all([
          claimLimitedMission('prototype-a'),claimLimitedMission('prototype-a')
        ])""")
        assert page.evaluate("S.gem") == before_target+17
        after = snapshot(page)
        assert after['record']['revision']==before['record']['revision']+1
        assert after['record']['payload']==after['mirror']==after['state']
        loser.evaluate("()=>claimLimitedMission('prototype-a')")
        assert snapshot(page)==after
        page.reload()
        assert page.evaluate("async()=>await saveReady && S.gem") == before_target+17
        missions(page)
        assert page.get_by_text('期間課題は受領済みです。').is_visible()
        assert not claim.count()
        set_time(page, A+DAY)
        missions(page)
        assert page.get_by_text('期間限定ミッション（試作）は開催期間外です。').is_visible()
        page.evaluate("()=>claimLimitedMission('prototype-a')")
        assert snapshot(page)==after
        set_time(page, A+2*DAY)
        missions(page)
        assert page.get_by_text('対象イベントに勝利してください。').is_visible()
        win_stage(page, finish_at=A+3*DAY)
        assert page.evaluate("!S.trial137.limitedMissions['prototype-b:event-7-win'] && S.gem") == before_target+17

    with browser.new_context(viewport={'width':390,'height':844}, reduced_motion='reduce') as context:
        context.add_init_script(BOOT.replace('eventCleared:6','eventCleared:7,eventFirstClears:{7:true}'))
        page = open_page(context, url, A)
        win_stage(page)
        missions(page)
        page.evaluate("()=>claimLimitedMission('prototype-a')")
        set_time(page, A+2*DAY)
        win_stage(page)
        missions(page)
        page.get_by_role('button',name='期間課題の星石を受領').click()
        page.wait_for_function("!saveBusy && S.gem===3244")
        assert page.evaluate("""Object.values(S.trial137.limitedMissions).join()==='claimed,claimed' &&
          S.eventFirstClears[7] && S.selectedParty===0 && S.parties.length===5""")
        if out:
            badge=page.get_by_text('期間課題は受領済みです。')
            badge.scroll_into_view_if_needed()
            page.screenshot(path=out/'02-return-claimed.jpg',quality=86,animations='disabled')
    print(browser.browser_type.name, 'legacy migration; UTC boundaries; target filtering; first reward; transaction abort; duplicate and cross-tab CAS; reload; second campaign PASS')


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('site',type=Path)
    parser.add_argument('--webkit',action='store_true')
    parser.add_argument('--out',type=Path)
    args=parser.parse_args()
    if args.out:
        args.out.mkdir(parents=True,exist_ok=True)
    handler=partial(Quiet,directory=str(args.site.resolve()))
    with ThreadingHTTPServer(('127.0.0.1',0),handler) as server,sync_playwright() as p:
        Thread(target=server.serve_forever,daemon=True).start()
        browser=(p.webkit.launch(executable_path=os.getenv('ASTRAL_WEBKIT_EXECUTABLE')) if args.webkit
                 else p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']))
        run(browser,f'http://127.0.0.1:{server.server_port}/trial-137/',args.out)
        browser.close()


if __name__=='__main__':
    main()
