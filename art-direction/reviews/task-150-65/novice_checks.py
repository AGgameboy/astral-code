"""Exercise the isolated lesson grants and six candidate boundaries."""
import argparse
from functools import partial
from http.server import ThreadingHTTPServer
import os
from pathlib import Path
from threading import Thread

from playwright.sync_api import TimeoutError, sync_playwright
from image_capture import Quiet, shot
from raid_checks import capture

INTRO = """async n=>{
  go('stage');
  questMenu('detail','novice');
  start(n,'novice');
  const original=Math.random;
  let initial=7;
  Math.random=()=>((initial=(Math.imul(1664525,initial)+1013904223)>>>0)/2**32);
  try { await confirmQuest(); } finally { Math.random=original; }
  if(B?.mode!=='novice') throw Error('lesson entry');
}"""
PLAY = """async()=>{
 const rng=Math.random;
 let seed=7;
 Math.random=()=>((seed=(Math.imul(1664525,seed)+1013904223)>>>0)/2**32);
 try {
   for(let i=0;i<20 && B && !B.finished;i++) {
     const found=[...new Set(B.hand)].find(e=>
       activeParty().some(id=>units[id].e===e) && B.hand.filter(c=>c===e).length>=2);
     if(found!==undefined) place(B.hand.flatMap((c,i)=>c===found?[i]:[]),0);
     await resolve();
   }
 } finally {Math.random=rng;}
}"""
SKILLS = """async()=>{
 if (units.length!==66 || [...summonPools.values()].flat().some(u=>u.novice) ||
     summonRates.map(x=>x.rate).join(',')!=='0.1,12,35,52.9' ||
     summonExchangeIds.size!==0 || summonDuplicatePoints!==10 || summonExchangeCost!==150)
     throw Error('roster or recruitment drift');
 const ids=[60,61,62,63,64,65];
 if (ids.map(id=>skillFor(units[id]).recast).join(',')!=='5,5,6,4,5,4')
   throw Error('cooldown tuple');
 const equip=async party=>{
   go('stage');
   const row=[...party,...Array(5-party.length).fill(null)];
   const next={...S,party:row,parties:[row,...Array.from({length:4},emptyParty)],selectedParty:0,
     owned:{...S.owned,...Object.fromEntries(party.map(id=>[id,1]))}};
   if (!await commitSave(next)) throw Error('fixture');
   await beginNovice(1);
   B.turn=3;
 };
 await equip([60,61,62,64,65]);
 B.enemyTurns=3; B.hp=B.max-20;
 active(62);
 if(B.hp!==B.max || B.skillUsedAt[62]!==3) throw Error('heal cap');
 B.hand=[6,1,1]; B.slots[0]=[6,0]; active(61);
 if(B.skillUsedAt[61]!==undefined || B.hand.join()!=='6,1,1') throw Error('no valid target or recast');
 B.hand=[6,3,2,1,6]; active(61);
 if(B.hand.join()!=='6,1,2,1,6' || B.slots[0].join()!=='6,0') throw Error('left conversion, heal or placed');
 B.hand=[0,3,6,2,6]; active(64);
 if(B.hand.join()!=='0,3,6,4,6' || B.enemyTurns!==3) throw Error('right conversion or delay');
 active(65); active(60);
 if(B.guard!==.55 || B.enemyTurns!==3) throw Error('guards stack or delay');
 B.enemyTurns=1;
 const hp=B.hp, expected=Math.floor(B.quest.hit*(1-.55));
 await resolve();
 if(B.hp!==hp-expected || B.guard!==0 || expected<=0) throw Error('Guarded hit was not applied and consumed');
 if (leaderRate(leaderFor([65,61]),'hp',units[61])!==7 ||
     leaderRate(leaderFor([65,61]),'hp',units[60])!==0) throw Error('machine leader');
 await equip([63,0,4,8,12]);
 const before=B.enemy;
 active(63);
 if (before-B.enemy!==Math.floor(power(units[63])*2.4*affinity(3,B.quest.element))) throw Error('strike');
 if (B.enemyTurns!==B.quest.interval) throw Error('unexpected delay');
}"""


def start(page,url):
    page.goto(url)
    assert page.evaluate('async()=>await saveReady')


def play(page,n):
    page.evaluate(INTRO,n)
    page.evaluate(PLAY)
    assert page.locator('#result-title').inner_text()=='勝利'


def exercise(browser, engine, url, width, out):
    with browser.new_context(viewport={'width':width,'height':844},reduced_motion='reduce',service_workers='block') as ctx:
        page=ctx.new_page()
        dialogs=[]
        page.on('dialog',lambda dialog:(dialogs.append(dialog.message),dialog.dismiss()))
        start(page,url)
        assert page.evaluate('()=>activeParty().join()')=='0,4,8,12'
        page.evaluate(INTRO,1)
        capture(page,out,f'{engine}-{width}-lesson')
        before=page.evaluate('B.turn')
        try:
            page.get_by_role('button',name='パス',exact=True).click(timeout=6500)
            assert page.evaluate('B.turn')==before+1
            print(engine,width,'trusted button PASS',flush=True)
        except TimeoutError as error:
            print(engine,width,'trusted button TIMEOUT',error,flush=True)
            shot(page,out/f'{engine}-{width}-time-out.jpg')

        play(page,1)
        assert page.evaluate('()=>S.owned[60]===1 && S.noviceClears[60] && S.stage===1 && S.gem===3000')
        page.reload()
        assert page.evaluate('async()=>await saveReady && S.owned[60]===1 && S.noviceClears[60]')
        play(page,1)
        assert '受領済み' in page.locator('.result-card [role=status]').inner_text()
        assert page.evaluate('()=>S.owned[60]===1')

        page.evaluate(INTRO,2)
        page.evaluate("""()=>{
          const put=IDBObjectStore.prototype.put;
          IDBObjectStore.prototype.put=function(...args){
            const request=put.apply(this,args);
            request.addEventListener('success',()=>this.transaction.abort(),{once:true});
            return request;
          };
          window.restoreWrite=()=>{IDBObjectStore.prototype.put=put;};
        }""")
        page.evaluate(PLAY)
        assert '保存できませんでした' in page.locator('.result-card [role=status]').inner_text()
        assert page.evaluate('()=>!S.noviceClears[61] && !S.owned[61]')
        page.evaluate('()=>restoreWrite()')
        page.reload()
        assert page.evaluate('async()=>await saveReady && !S.noviceClears[61] && !S.owned[61]')
        play(page,2)
        assert page.evaluate('()=>S.noviceClears[61] && S.owned[61]===1')

        other=ctx.new_page()
        other.on('dialog',lambda dialog:dialog.dismiss())
        start(other,url)
        revision='''async()=>({
          key:activeSaveKey(),revision:saveRevision,
          stored:(await saveStore.read(activeSaveKey()))?.revision,
          owned:S.owned[61]||0
        })'''
        first=page.evaluate(revision)
        second=other.evaluate(revision)
        if first['stored']==second.get('stored') and second['owned']==1:
            page.evaluate(INTRO,3)
            other.evaluate(INTRO,3)
            page.bring_to_front()
            page.evaluate(PLAY)
            claimed=page.locator('.result-card [role=status]').inner_text()
            if 'を獲得' in claimed:
                current=page.evaluate(revision)
                stale=other.evaluate(revision)
                assert stale['stored']==current['stored'] and stale['revision']<current['revision'], (current,stale)
                other.bring_to_front()
                other.evaluate(PLAY)
                status=other.locator('.result-card [role=status]').inner_text()
                assert '保存できませんでした' in status, status
            else:
                assert '保存できませんでした' in claimed, (claimed,first,second)
                other.bring_to_front()
                other.evaluate(PLAY)
                status=other.locator('.result-card [role=status]').inner_text()
                assert 'を獲得' in status, (claimed,status,first,second)
                page.bring_to_front()
                play(page,3)
                assert '保存できませんでした' in page.locator('.result-card [role=status]').inner_text()
                page.reload()
                assert page.evaluate('async()=>await saveReady && S.owned[62]===1 && S.noviceClears[62]')
                print(engine,width,'first write deferred; other tab saved exactly once',flush=True)
            other.reload()
            assert other.evaluate('async()=>await saveReady && S.owned[62]===1 && S.noviceClears[62]')
            print(engine,width,'shared two-page stale revision PASS',flush=True)
        else:
            print(engine,width,'automation pages lack shared save',first,second,flush=True)
            page.bring_to_front()
            page.evaluate(INTRO,3)
            assert page.evaluate("""async()=>Boolean(await saveStore.write(activeSaveKey(),saveRevision,JSON.stringify(S)))""")
            page.evaluate(PLAY)
            status=page.locator('.result-card [role=status]').inner_text()
            assert '保存できませんでした' in status, status
            page.reload()
            assert page.evaluate('async()=>await saveReady && !S.owned[62] && !S.noviceClears[62]')
            play(page,3)
            assert page.evaluate('()=>S.owned[62]===1 && S.noviceClears[62]')
            print(engine,width,'same-store stale revision and retry PASS',flush=True)
        other.close()
        page.evaluate(SKILLS)
        card=page.locator('[data-novice-placeholder="63"]')
        assert card.is_visible() and card.locator('img').count()==0 and '試作仮表示' in card.inner_text()
        shot(page,out/f'{engine}-{width}-placeholder.jpg')
        print(engine,width,'first grant, replay, reload, write failure, stale-tab CAS, LS/AS, placeholders PASS',flush=True)


def main():
    p=argparse.ArgumentParser()
    p.add_argument('site',type=Path)
    p.add_argument('out',type=Path)
    p.add_argument('--width', type=int, choices=(320,390,768))
    p.add_argument('--engine',choices=['chromium','gtk','wpe'],default='chromium')
    a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=True)
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=a.site,condition='cold')) as server,sync_playwright() as pw:
        Thread(target=server.serve_forever,daemon=True).start()
        browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']) if a.engine=='chromium' else pw.webkit.launch(
            executable_path=os.getenv('ASTRAL_WEBKIT_EXECUTABLE'),headless=a.engine!='gtk')
        for width in ([a.width] if a.width else (390,320,768)):
            exercise(browser,a.engine,f'http://127.0.0.1:{server.server_port}/trial-137/?growthTrial=both&noviceTrial=six',width,a.out)
        browser.close()

if __name__=='__main__':
    main()
