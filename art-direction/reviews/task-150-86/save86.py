"""Synthetic boundary checks. The paired combat runner is separate."""
import argparse
import csv
from functools import partial
from http.server import ThreadingHTTPServer
import os
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright
from runner81 import Quiet, SYNTHETIC

START = """async({n,mode})=>{
  go('stage'); questMode=mode;
  await trialStart(n,mode);
  if (B?.n!==n || B.mode!==mode) throw Error('Start failed');
}"""
STATE = """async()=>({
  record:await saveStore.read(activeSaveKey()),
  mirror:localStorage.getItem(activeSaveKey()),
  state:JSON.stringify(S)
})"""
RESET = """async()=>{
  go('stage');
  if(!await commitSave({...fresh(),stage:45,trialRaidProgress:{1:5,2:5},raidCleared:5,
      owned:{...fresh().owned,15:1},party:[0,4,8,12,15],parties:[[0,4,8,12,15],...Array.from({length:4},emptyParty)],selectedParty:0,
      evolutionForms:{15:1},levels:{0:50,4:50,8:50,12:50,15:50},trial137:trialNew()}))
    throw Error('Reset failed');
}"""
SET_EXPECTED = """(rows)=>{
  for (const row of rows) {
    const [id,form,level,hp,atk]=row;
    S.owned[id]=1;
    S.levels[id]=level;
    if(form!=='standard') {
      S.evolutionForms??={};
      S.evolutionForms[id]=form==='base'?0:1;
    }
    if(unitHealth(units[id])!==hp || power(units[id])!==atk) throw Error('Stats: '+row);
  }
}"""
FINAL = """()=>{
  B.wave=B.waves.length-1;loadWave();
  B.consumedTurns=29;B.barrierAt=0;
}"""


def result(page):
    page.wait_for_function("screen==='result' && !saveBusy")
    return page.locator('#result-title').inner_text()


def start(page,n=12,mode='raid'):
    page.evaluate(START,dict(n=n,mode=mode))


def verify_stats(browser,url,rows):
    for variant in ('control','hp'):
        with browser.new_context() as ctx:
            ctx.add_init_script(SYNTHETIC)
            page=ctx.new_page()
            page.goto(url+'?growthTrial='+variant)
            assert page.evaluate('async()=>await saveReady')
            prefix='recommended' if variant=='hp' else 'current'
            page.evaluate(SET_EXPECTED,[[int(r['id']),r['form'],int(r['level']),int(r[prefix+'_hp']),int(r[prefix+'_attack'])] for r in rows])
            assert page.evaluate("""()=>{
              delete S.evolutionForms[15];
              S.levels[15]=70;
              return !isBaseForm(units[15]) && levelCap(units[15])===70;
            }""")



def verify_percent_effects(browser,url):
    with browser.new_context() as ctx:
        ctx.add_init_script(SYNTHETIC)
        page=ctx.new_page()
        orba_url=url+'?growthTrial=both&raidTrial=redesign&noviceTrial=six&raid85=orba-250-175-150&raid81Audit=1'
        zephyra_url=url+('?growthTrial=both&raidTrial=redesign&noviceTrial=six&raid70=zephyra-120-1-100'
                        '&raid74=zephyra-fire&raid78=zephyra-power&raid85=zephyra-160-125-100&raid81Audit=1')
        page.goto(orba_url)
        assert page.evaluate('async()=>await saveReady')
        page.evaluate(RESET)
        start(page)
        page.evaluate("""async()=>{
          const heal=skillKinds.heal;
          B.hp=B.max-1;
          const effect={};
          heal.apply(units[4],effect);
          if(effect.heal!==1 || B.hp!==B.max) throw Error('Healing cap');
          B.hp-=400;
          heal.apply(units[4],effect);
          if(effect.heal!==350) throw Error('Fixed healing value');
          const drain={};
          skillKinds.siphon.apply(units[16],drain);
          if(drain.damage!==power(units[16])*2.5 || drain.drainRate!==.25) throw Error('Drain');
          S.party=[33,null,null,null,null]; B.ward=1; B.enemyTurns=1;
          B.quest={...B.quest,hit:100,burst:0};
          B.hp=Math.floor(B.max*.35)+1;
          const above=B.hp;
          await resolve();
          if(above-B.hp!==100) throw Error('Guard above threshold');
          B.enemyTurns=1; B.hp=Math.floor(B.max*.35);
          const at=B.hp;
          await resolve();
          if(at-B.hp!==75) throw Error('Guard at threshold');
        }""")
    print(browser.browser_type.name,'expanded HP healing cap, fixed heal, drain and 35% mitigation PASS',flush=True)


def check(browser,url,width,out):
    with browser.new_context(viewport={'width':width,'height':844},reduced_motion='reduce') as ctx:
        ctx.add_init_script(SYNTHETIC)
        page=ctx.new_page()
        page.on('dialog',lambda dialog:dialog.dismiss())
        orba_url=url+'?growthTrial=both&raidTrial=redesign&noviceTrial=six&raid85=orba-250-175-150&raid81Audit=1'
        zephyra_url=url+('?growthTrial=both&raidTrial=redesign&noviceTrial=six&raid70=zephyra-120-1-100'
                        '&raid74=zephyra-fire&raid78=zephyra-power&raid85=zephyra-160-125-100&raid81Audit=1')
        page.goto(orba_url)
        assert page.evaluate('async()=>await saveReady')
        page.evaluate(RESET)
        page.evaluate("questMode='raid';start(12,'raid')")
        assert page.get_by_text('試作ルール',exact=False).is_visible()
        start(page)
        assert page.evaluate('B.waves.at(-1).hit===3465')
        assert page.locator('[data-trial-turn-budget]').inner_text()=='終焉まで 残り 30 ターン'
        for before,label in [(19,'残り10ターン'),(24,'残り5ターン'),(28,'次が最終ターン')]:
            page.evaluate("""async before=>{
              B.consumedTurns=before; B.enemyTurns=999;
              await resolve();
              renderBattle();
            }""",before)
            assert page.locator('#trial-turn-notice').text_content()==label
        if out:
            page.screenshot(path=out/'01-final-turn.jpg',quality=86,animations='disabled')
        before=page.evaluate("({gem:S.gem,gold:S.gold,ore:S.materials,progress:S.trialRaidProgress,first:S.trialRaidFirstClears})")
        page.evaluate("""async()=>{
          B.guard=1; B.enemyTurns=999; B.hp=B.max;
          await Promise.all([resolve(),resolve()]);
        }""")
        assert result(page)=='敗北'
        assert page.get_by_text('終焉攻撃',exact=False).is_visible()
        assert page.evaluate("({gem:S.gem,gold:S.gold,ore:S.materials,progress:S.trialRaidProgress,first:S.trialRaidFirstClears})")==before
        assert page.evaluate("S.trial137.pending===null")
        if out:
            page.screenshot(path=out/'02-expired.jpg',quality=86,animations='disabled')

        page.evaluate(RESET)
        start(page)
        page.evaluate("""async()=>{
          B.turn=3; B.consumedTurns=27; B.enemy=1; B.barrierAt=0;
          active(0);
          if (B?.intermission) nextRaidWave();
        }""")
        assert page.evaluate('B.wave===1 && B.consumedTurns===28 && B.turn===3')
        page.evaluate("""async()=>{
          B.consumedTurns=29; B.enemy=1; B.barrierAt=0; B.poison=2; B.poisonDamage=10;
          await resolve();
        }""")
        assert result(page)=='敗北' and page.get_by_text('終焉攻撃',exact=False).is_visible()

        for attack in ('skill','ordinary','poison'):
            page.evaluate(RESET)
            start(page)
            page.evaluate(FINAL)
            page.evaluate("""async attack=>{
              B.enemy=1; B.turn=3;
              if (attack==='skill') {active(0);active(0);return;}
              if (attack==='ordinary') B.slots[0]=[0,0];
              if (attack==='poison') {B.poison=2;B.poisonDamage=10;}
              await Promise.all([resolve(),resolve()]);
            }""",attack)
            assert result(page)=='勝利' and page.evaluate("S.gem===3150 && S.gold===2280 && S.trialRaidFirstClears[12]")
            assert not page.get_by_text('終焉攻撃',exact=False).count()
        page.reload()
        assert page.evaluate("async()=>await saveReady && S.gem===3150 && S.trialRaidFirstClears[12]")

        page.evaluate(RESET)
        start(page)
        page.evaluate(FINAL)
        pending=page.evaluate(STATE)
        page.evaluate("""()=>{
          const put=IDBObjectStore.prototype.put;
          IDBObjectStore.prototype.put=function(...args){
            const request=put.apply(this,args);
            request.addEventListener('success',()=>this.transaction.abort(),{once:true});
            return request;
          };
          window.restorePut=()=>{IDBObjectStore.prototype.put=put;};
        }""")
        page.evaluate("()=>resolve()")
        assert result(page)=='敗北'
        page.evaluate("restorePut()")
        assert page.evaluate(STATE)==pending
        page.reload()
        assert page.evaluate("async()=>await saveReady && S.gem===3000 && !!S.trial137.pending")
        page.evaluate("async()=>{go('stage');await trialStart(12,'raid');}")
        assert page.evaluate('B===null && !!S.trial137.pending')

        page.goto(zephyra_url)
        assert page.evaluate('async()=>await saveReady')
        page.evaluate(RESET)
        start(page,18)
        assert page.evaluate('B.waves.at(-1).hit===2218')
        page.evaluate(FINAL)
        rival=ctx.new_page()
        rival.goto(zephyra_url)
        assert rival.evaluate("async()=>await saveReady && await commitSave({...S,gold:S.gold+1})")
        rival_record=rival.evaluate(STATE)['record']
        page.evaluate("()=>resolve()")
        assert result(page)=='敗北'
        assert page.evaluate(STATE)['record']==rival_record

        page.reload()
        assert page.evaluate('async()=>await saveReady')
        page.evaluate(RESET)
        for n,mode in [(6,'raid'),(9,'raid'),(1,'normal'),(3,'gather')]:
            start(page,n,mode)
            assert page.evaluate('!B.turnLimited')
            assert not page.locator('[data-trial-turn-budget]').count()
            page.evaluate(RESET)
        assert page.evaluate("""()=>{
          const max=partyMaxHp(S.party), king=units[15];
          return max===S.party.reduce((sum,id)=>sum+unitHealth(units[id]),0) &&
            levelCap(king)===70 && upgradeCost(50,20).gold===8000;
        }""")
    print(browser.browser_type.name,width,'warnings, terminal precedence (skill/ordinary/poison), wave, replay, conflict, aborted save, exclusions PASS',flush=True)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('site',type=Path)
    parser.add_argument('units',type=Path)
    parser.add_argument('--webkit',action='store_true')
    parser.add_argument('--out',type=Path)
    args=parser.parse_args()
    if args.out:
        args.out.mkdir(parents=True,exist_ok=True)
    with args.units.open(encoding='utf-8-sig',newline='') as f:
        rows=list(csv.DictReader(f))
    handler=partial(Quiet,directory=str(args.site.resolve()))
    with ThreadingHTTPServer(('127.0.0.1',0),handler) as server,sync_playwright() as p:
        Thread(target=server.serve_forever,daemon=True).start()
        browser=(p.webkit.launch(executable_path=os.getenv('ASTRAL_WEBKIT_EXECUTABLE')) if args.webkit else
                 p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']))
        url=f'http://127.0.0.1:{server.server_port}/trial-137/'
        verify_stats(browser,url,rows)
        print(browser.browser_type.name,'60 units / 210 form-level rows, legacy ownership and existing attack PASS',flush=True)
        verify_percent_effects(browser,url)
        for width in (390,320,768):
            check(browser,url,width,args.out if width==390 else None)
        browser.close()


if __name__=='__main__':
    main()
