"""Verify raid rewards using the normal IndexedDB path and disposable saves."""
import argparse
from functools import partial
from http.server import ThreadingHTTPServer
import os
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright
from check_schedule import BOOT, Quiet, open_page, snapshot, set_time, A

ROUTE = """async n=>{
  questMode='raid';
  screen='stage';
  await trialStart(n,'raid');
  if (B?.n!==n || B.mode!=='raid') throw new Error('Raid entry failed: '+n);
}"""
WIN = """async()=>{
  B.wave=B.waves.length-1;
  B.quest=B.waves[B.wave];
  await Promise.all([finish(true),finish(true)]);
}"""
RESULT = "screen==='result' && !saveBusy"


def collect(page):
    return page.evaluate("""()=>({
      gem:S.gem,gold:S.gold,ore:S.materials,drops:S.evolutionStock,
      misses:S.evolutionMisses,progress:S.trialRaidProgress,legacy:S.raidCleared,
      first:S.trialRaidFirstClears,ledger:S.trial137.limitedMissions,
      party:S.parties,pt:S.selectedParty,points:S.summonPoints,
      stamina:S.trial137.energy,pending:S.trial137.pending
    })""")


def begin(page, stage, minute=0):
    if minute:
        set_time(page, A+minute*60000)
    page.evaluate(ROUTE, stage)


def win(page):
    page.evaluate(WIN)
    page.wait_for_function(RESULT)


def tests(browser, url, width, out):
    boot=BOOT.replace('eventCleared:6','eventCleared:6,raidCleared:1,trialRaidProgress:{1:1},summonPoints:10')
    with browser.new_context(viewport={'width':width,'height':844},reduced_motion='reduce') as context:
        context.add_init_script(boot)
        page=open_page(context,url,A)
        assert page.evaluate("""()=>{
          const rows=Array.from({length:72},(_,i)=>[i+1,questFor(i+1,'raid')]);
          return raidLimit===72 && !questFor(73,'raid') &&
            rows.every(([n,q])=>(q.id||0)===Math.floor((n-1)/6) &&
              q.rank===raidQuests[(n-1)%6].rank &&
              (canStart(n,'raid')===(n%6===1 || n===2 || n===8)));
        }""")
        page.evaluate("""async()=>{
          const t=trialNew();
          t.limitedMissions={'prototype-a:event-7-win':'claimed'};
          await commitSave({...S,trial137:t,evolutionStock:{},evolutionMisses:{p58:2,e0:3,s0:2}});
          Math.random=()=>.99;
        }""")
        begin(page,7)
        started=collect(page)
        assert started['stamina']==17
        page.evaluate("""async()=>{
          await finish(true,{attacks:[]});
          if (B?.intermission) nextRaidWave();
        }""")
        assert collect(page)==started  # No progress, reward, or guarantee on an intermediate wave.
        win(page)
        held=collect(page)
        assert held['gem']==3210 and held['gold']==1780 and held['ore']=={'1':2,'dust':1}
        assert held['drops']=={'p58':1,'e0':1,'s0':1} and not any(held['misses'].values())
        assert held['first'] is None and held['progress']=={'1':1}
        assert page.get_by_text('保留（旧記録）',exact=True).is_visible()
        if out:
            page.screenshot(path=out/'01-legacy-held.jpg',quality=86,animations='disabled')
        begin(page,8)
        start=snapshot(page)
        page.evaluate("""()=>{
          const put=IDBObjectStore.prototype.put;
          window.rewardAborted=false;
          IDBObjectStore.prototype.put=function(...args) {
            const request=put.apply(this,args);
            request.addEventListener('success',()=>{
              this.transaction.abort();
              window.rewardAborted=true;
            },{once:true});
            return request;
          };
          window.restoreRewardPut=()=>{IDBObjectStore.prototype.put=put;};
        }""")
        win(page)
        assert page.evaluate("restoreRewardPut(); rewardAborted") and snapshot(page)==start
        assert page.get_by_text('報酬を保存できませんでした。',exact=False).is_visible()
        page.reload()
        assert page.evaluate("async()=>await saveReady && !!S.trial137.pending")
        page.evaluate("""async()=>{
          go('trial-missions');
          const previous=window.confirm;
          try {window.confirm=()=>true; await trialAbandon();}
          finally {window.confirm=previous;}
        }""")
        begin(page,8,80)
        rival=open_page(context,url, None)
        rival.evaluate("""async()=>{
          screen='stage';
          await withSaveLock(()=>commitSave({...S,gold:S.gold+1}));
        }""")
        other=snapshot(rival)
        win(page)
        assert page.evaluate("async()=>await saveStore.read(activeSaveKey())")==other['record']
        assert page.get_by_text('報酬を保存できませんでした。',exact=False).is_visible()
        rival.close()
        page.reload()
        page.evaluate("""async()=>{
          await saveReady;
          go('trial-missions');
          const previous=window.confirm;
          try {window.confirm=()=>true; await trialAbandon();}
          finally {window.confirm=previous;}
        }""")
        begin(page,8,160)
        win(page)
        first=collect(page)
        assert first['gem']==3360 and first['gold']==2161 and first['ore']=={'1':5,'dust':2}
        assert first['first']=={'8':True} and first['progress']=={'1':2}
        assert first['ledger']=={'prototype-a:event-7-win':'claimed'} and first['points']==10
        if out:
            page.screenshot(path=out/'02-first-win.jpg',quality=86,animations='disabled')
        begin(page,8,240)
        win(page)
        repeat=collect(page)
        assert repeat['gem']==first['gem'] and repeat['gold']==first['gold']+380 and repeat['first']==first['first']
        page.reload()
        assert page.evaluate("async()=>await saveReady") and collect(page)==repeat
        begin(page,8,320)
        before_loss=collect(page)
        page.evaluate("()=>finish(false)")
        page.wait_for_function(RESULT)
        assert collect(page)=={**before_loss,'pending':None}
        begin(page,8,400)
        before_leave=collect(page)
        page.evaluate("""()=>{
          B.paused=true;
          const previous=window.confirm;
          try {window.confirm=()=>true; leaveRaid();}
          finally {window.confirm=previous;}
        }""")
        assert collect(page)==before_leave and page.evaluate("B===null && screen==='stage'")
        page.evaluate("""async()=>{
          go('trial-missions');
          const previous=window.confirm;
          try {window.confirm=()=>true; await trialAbandon();}
          finally {window.confirm=previous;}
        }""")
        begin(page,2,480)
        before_legacy=collect(page)
        win(page)
        legacy=collect(page)
        for key in ['gem','gold','ore','first','ledger','party','pt','points']:
            assert legacy[key]==before_legacy[key]
        assert legacy['legacy']==2
        page.evaluate("async()=>{go('growth'); await upgrade(4);}")
        assert page.evaluate("S.levels[4]===2")
        grown=collect(page)
        assert grown['gold']==legacy['gold']-200 and grown['ore']['1']==legacy['ore']['1']-1
        assert grown['first']==legacy['first'] and grown['ledger']==legacy['ledger']
    print(browser.browser_type.name,width,'72 IDs, intermediate/loss/withdrawal, legacy hold, first/repeat, pity boundary, transaction abort, stale-tab CAS and reload PASS',flush=True)


def all_wins(browser,url):
    with browser.new_context(reduced_motion='reduce') as context:
        context.add_init_script(BOOT)
        page=open_page(context,url,A)
        totals=page.evaluate("""async()=>{
          let checked=0;
          for (let n=1;n<=72;n++) {
            const previous=globalThis.fixedWall;
            globalThis.fixedWall+=80*60000;
            globalThis.fixedElapsed+=globalThis.fixedWall-previous;
            questMode='raid';
            screen='stage';
            if (!canStart(n,'raid')) throw new Error('Unlock missing for '+n);
            const gem=S.gem,gold=S.gold,dust=materialCount('dust');
            const q=questFor(n,'raid'),ore=materialCount(q.element);
            const t=trialNow().energy;
            await trialStart(n,'raid');
            if (S.trial137.energy!==t-8 || B?.n!==n) throw new Error('Entry or cost '+n);
            B.wave=B.waves.length-1;
            B.quest=B.waves[B.wave];
            await finish(true,{attacks:[]});
            const added=n>6,d=(n-1)%6;
            if (S.gem-gem!==(added?150:0) || S.gold-gold!==(added?280+100*d:0) ||
                materialCount('dust')-dust!==(added?1+Math.floor(d/2):0) ||
                materialCount(q.element)-ore!==(added?2+d:0) || S.trial137.pending ||
                (added && !S.trialRaidFirstClears[n])) throw new Error('Reward '+n);
            checked++;
            go('stage');
          }
          return [checked,S.gem-3210,S.gold-1500,Object.keys(S.trialRaidFirstClears).length];
        }""")
        assert totals==[72,9900,34980,66],totals
    print(browser.browser_type.name,'72/72 first winning settlements, totals 9900 gems, 34980 G, 66 receipts PASS',flush=True)


def main():
    cli=argparse.ArgumentParser()
    cli.add_argument('site',type=Path)
    cli.add_argument('--webkit',action='store_true')
    cli.add_argument('--out',type=Path)
    args=cli.parse_args()
    if args.out:
        args.out.mkdir(parents=True,exist_ok=True)
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(args.site.resolve()))) as server,sync_playwright() as p:
        Thread(target=server.serve_forever,daemon=True).start()
        browser=(p.webkit.launch(executable_path=os.getenv('ASTRAL_WEBKIT_EXECUTABLE')) if args.webkit
                 else p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']))
        url=f'http://127.0.0.1:{server.server_port}/trial-137/'
        for width in (390,320,768):
            tests(browser,url,width,args.out if width==390 else None)
        all_wins(browser,url)
        browser.close()


if __name__=='__main__':
    main()
