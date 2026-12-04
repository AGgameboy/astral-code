"""Run the mission prototype on a fresh loopback origin and disposable saves."""
import argparse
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
}));
window.fixedWall=Number(sessionStorage.getItem('test-clock') ?? 1893456000000);
window.fixedElapsed=1000;
Date.now=()=>window.fixedWall;
Object.defineProperty(performance,'now',{value:()=>window.fixedElapsed, configurable:true});
"""
A = 1893456000000
DAY = 86400000
GRACE = DAY // 2


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def set_time(page, milliseconds):
    page.evaluate("""now=>{
      window.fixedElapsed+=now-window.fixedWall;
      window.fixedWall=now;
      sessionStorage.setItem('test-clock',now);
    }""", milliseconds)


def open_page(context, url, now):
    page = context.new_page()
    page.set_default_timeout(12000)
    page.on('dialog', lambda dialog: dialog.dismiss())
    page.goto(url)
    if now is not None:
        set_time(page, now)
        page.reload()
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


def run(browser, url, width, out):
    with browser.new_context(viewport={'width':width,'height':844}, reduced_motion='reduce', timezone_id='Asia/Tokyo') as context:
        context.add_init_script(BOOT)
        page = open_page(context, url, A-1)
        assert page.evaluate("""()=>{
          return limitedMission.campaigns.every(campaign=>{
            const {start,end}=campaign;
            return [start-1,start,start+1,end-1,end,end+1].map(time=>
              limitedCampaign(time)===campaign).join()==='false,true,true,true,false,false' &&
              limitedClaimDeadline(campaign)===end+12*3600000;
          });
        }""")
        assert page.evaluate("""async()=>S.parties.length===5 && S.selectedParty===0 &&
          S.trial137===undefined && (await saveStore.read(activeSaveKey()))===null""")
        assert page.evaluate("""async()=>{await withSaveLock(()=>commitSave(
          {...S,trial137:trialNew()}));return S.trial137!==undefined;}""")
        page.evaluate("""async()=>{const old={...S.trial137};delete old.limitedMissions;
          await withSaveLock(()=>commitSave({...S,trial137:old}));}""")
        page.reload()
        assert page.evaluate("async()=>await saveReady && S.trial137.limitedMissions===undefined")
        page.get_by_role('button',name='クエスト',exact=True).click()
        page.locator('.choice-list button').filter(has_text='イベント').click()
        notice = page.locator('[data-limited-event]')
        assert '開催予定' in notice.inner_text() and 'UTC+09:00' in notice.inner_text(), notice.inner_text()
        page.locator('.choice-list button').nth(1).click()
        assert page.locator('.quest[onclick*="start(7,"]').is_enabled()
        page.get_by_role('button',name='期間限定ミッション',exact=True).click()
        assert page.locator('#limited-mission h3').is_visible()
        if out:
            page.screenshot(path=out/'01-upcoming.jpg',quality=86,animations='disabled')
        win_stage(page, finish_at=A)
        assert page.evaluate("S.gem===3360 && S.eventFirstClears[7] && !Object.keys(S.trial137.limitedMissions).length")
        win_stage(page, 6)
        assert page.evaluate("!Object.keys(S.trial137.limitedMissions).length")
        before_target = page.evaluate("S.gem")
        win_stage(page)
        assert page.evaluate("S.eventFirstClears[7] && S.trial137.limitedMissions['prototype-a:event-7-win']==='earned'")
        assert page.evaluate("S.gem") == before_target
        missions(page)
        scope = page.locator('[data-campaign="prototype-a"]')
        assert '開催中' in scope.inner_text()
        set_time(page, A+DAY-1)
        page.evaluate("window.dispatchEvent(new Event('focus'))")
        assert '開催中' in scope.inner_text()
        set_time(page, A+DAY)
        page.evaluate("window.dispatchEvent(new Event('focus'))")
        assert '開催終了' in scope.inner_text()
        set_time(page, A+DAY+1)
        page.evaluate("window.dispatchEvent(new Event('focus'))")
        assert '受領期限' in scope.inner_text()
        claim = page.get_by_role('button',name='期間課題の星石を受領')
        assert claim.is_visible()
        assert claim.evaluate("el=>el.offsetHeight>=44 && el.offsetWidth>=44")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        if out:
            claim.scroll_into_view_if_needed()
            page.screenshot(path=out/'02-grace.jpg',quality=86,animations='disabled')

        loser = open_page(context,url,A+DAY+1)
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
        set_time(page, A+2*DAY)
        missions(page)
        assert page.get_by_text('復刻開催中',exact=True).is_visible()
        win_stage(page, finish_at=A+3*DAY)
        assert page.evaluate("!S.trial137.limitedMissions['prototype-b:event-7-win'] && S.gem") == before_target+17

    with browser.new_context(viewport={'width':width,'height':844}, reduced_motion='reduce', timezone_id='Asia/Tokyo') as context:
        context.add_init_script(BOOT.replace('eventCleared:6','eventCleared:7,eventFirstClears:{7:true}'))
        page = open_page(context, url, A)
        win_stage(page)
        missions(page)
        page.evaluate("()=>claimLimitedMission('prototype-a')")
        set_time(page, A+2*DAY)
        win_stage(page)
        missions(page)
        before = snapshot(page)
        page.evaluate("()=>claimLimitedMission('prototype-a')")
        assert snapshot(page)==before
        page.get_by_role('button',name='期間課題の星石を受領').click()
        page.wait_for_function("!saveBusy && S.gem===3244")
        assert page.evaluate("""Object.values(S.trial137.limitedMissions).join()==='claimed,claimed' &&
          S.eventFirstClears[7] && S.selectedParty===0 && S.parties.length===5""")
        if out:
            badge=page.locator('[data-campaign="prototype-b"]').get_by_text('期間課題は受領済みです。')
            badge.scroll_into_view_if_needed()
            page.screenshot(path=out/'04-rerun-claimed.jpg',quality=86,animations='disabled')
    with browser.new_context(viewport={'width':width,'height':844}, reduced_motion='reduce', timezone_id='America/New_York') as context:
        context.add_init_script(BOOT)
        page = open_page(context, url, A)
        win_stage(page)
        missions(page)
        assert '2030/01/01 19:00（UTC-05:00）' in page.locator('[data-campaign="prototype-a"]').inner_text()
        assert page.evaluate("localCampaignTime(Date.UTC(2030,6,1)).includes('UTC-04:00')")
        assert page.evaluate("""()=>{
          const format=Intl.DateTimeFormat;
          Intl.DateTimeFormat=()=>{throw new Error('Unavailable')};
          try {return localCampaignTime(Date.UTC(2030,0,2)).endsWith(' UTC');}
          finally {Intl.DateTimeFormat=format;}
        }""")
        claim=page.get_by_role('button',name='期間課題の星石を受領')
        expiry=A+DAY+GRACE
        set_time(page, expiry-1)
        page.evaluate("refreshLimitedMission()")
        assert claim.is_visible()
        before=snapshot(page)
        page.evaluate("""expiry=>{
          const button=document.querySelector('[data-campaign="prototype-a"] button');
          fixedElapsed+=expiry-fixedWall;
          fixedWall=expiry;
          button.click();
        }""", expiry)
        page.get_by_text('受領期限切れ',exact=True).wait_for()
        assert snapshot(page)==before
        set_time(page, expiry+1)
        page.evaluate("()=>claimLimitedMission('prototype-a')")
        assert snapshot(page)==before and not claim.count()
        if out:
            page.get_by_text('受領期限切れ',exact=True).scroll_into_view_if_needed()
            page.screenshot(path=out/'03-expired.jpg',quality=86,animations='disabled')

    for clock_change in ('fixedWall+=60000','fixedWall-=60000','fixedWall=NaN'):
        with browser.new_context(viewport={'width':width,'height':844}, reduced_motion='reduce') as context:
            context.add_init_script(BOOT)
            page = open_page(context, url, A)
            missions(page)
            page.evaluate(clock_change)
            page.evaluate("window.dispatchEvent(new Event('focus'))")
            assert page.get_by_text('時刻を確認できないため、期間課題を保留しています。').is_visible()
            win_stage(page)
            assert page.evaluate("S.eventFirstClears[7] && S.gem===3360 && !Object.keys(S.trial137.limitedMissions).length")
    print(browser.browser_type.name, width, 'entry and focus, UTC/DST and offset, start/end/deadline, rollback/forward/unknown clock, legacy save, atomic abort, duplicate/cross-tab, reload, rerun and first reward PASS')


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
        for width in (390,320,768):
            run(browser,f'http://127.0.0.1:{server.server_port}/trial-137/',width,args.out if width==390 else None)
        browser.close()


if __name__=='__main__':
    main()
