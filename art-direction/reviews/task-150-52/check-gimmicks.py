"""Deterministic UI and mechanic checks; excluded from combat statistics."""
import argparse
from functools import partial
from http.server import ThreadingHTTPServer
import os
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright
from analyze import Quiet, SYNTHETIC

ROUTE = """async n=>{
  go('stage');questMode='raid';
  const save={...S,stage:45,raidCleared:5,trialRaidProgress:{1:5,2:5},trial137:trialNew()};
  if(!await commitSave(save)) throw Error('fixture save');
  await trialStart(n,'raid');
  if(B.n!==n) throw Error('sortie');
}"""

def run(browser,url,width,screens):
    with browser.new_context(viewport={'width':width,'height':844},reduced_motion='reduce') as context:
        context.add_init_script(SYNTHETIC)
        page=context.new_page()
        page.on('dialog',lambda dialog:dialog.dismiss())
        page.goto(url+'?growthTrial=both&raidTrial=both')
        assert page.evaluate('async()=>await saveReady')
        page.evaluate(ROUTE,12)
        assert page.evaluate("!finalRaidTrial('orba')")
        page.evaluate("""()=>{
          B.wave=B.waves.length-1;loadWave(); B.turn=4; B.barrierAt=4;
          const hit=(elements,ordinary=true)=>againstBarrier(100,elements,ordinary);
          if(hit([2],false)!==75 || B.barrierBroken || hit([2,2])!==75 || hit([0])!==100 ||
             B.orbaBreak!=='wind') throw Error('wind skill + ordinary');
          resetOrbaChain(); B.barrierBroken=false;
          if(hit([2,0])!==100) throw Error('same resolve');
          resetOrbaChain(); B.barrierBroken=false;
          if(hit([0,0])!==75) throw Error('first non-wind');
          B.turn++; if(hit([1])!==100 || B.orbaBreak!=='sequence') throw Error('distinct non-wind');
          resetOrbaChain(); B.barrierBroken=false; B.barrierAt=B.turn;
          if(hit([0])!==75 || againstBarrier(0,[],true)!==0) throw Error('zero damage');
          B.turn++; if(hit([1])!==75) throw Error('chain after missed attack');
          B.turn++; if(hit([1])!==100 || barrierActive()) throw Error('natural expiry');
          B.barrierAt=B.turn; hit([0]); B.enemy=Math.floor(B.emax*.19);
          awakenRaid(); if(B.barrierAt!==B.turn+2 || B.orbaPrevious!==null) throw Error('phase replacement');
          renderBattle();
        }""")
        assert page.get_by_text('属性障壁（開始まで2）',exact=False).is_visible()
        if screens and width==390:
            page.screenshot(path=screens/f'{browser.browser_type.name}-orba.jpg',quality=84)
        page.evaluate(ROUTE,18)
        assert page.evaluate("!finalRaidTrial('zephyra')")
        page.evaluate("""()=>{
          B.wave=B.waves.length-1;loadWave();B.awakened=true;B.enemyTurns=1;
          const unannounced={};
          if(zephyraBurstDamage(unannounced,null)!==1950 || unannounced.zephyra) throw Error('unannounced');
          announceZephyraBurst();renderBattle();
        }""")
        assert page.locator('[data-raid-danger]').count()==1
        if screens and width==390:
            page.screenshot(path=screens/f'{browser.browser_type.name}-zephyra.jpg',quality=84)
        page.evaluate("""async()=>{
          const danger=B.zephyraWarning.slot; const random=Math.random; Math.random=()=>.99;
          B.slots[(danger+1)%5]=[5]; B.slots[(danger+2)%5]=[5];
          let before=B.hp=B.max=10000;
          await resolve();
          if(before-B.hp!==1260 || B.zephyraSeal || B.zephyraWarning) throw Error('disperse');
          B.enemyTurns=1; B.raidAttacks=2; announceZephyraBurst();
          const marked=B.zephyraWarning.slot;
          B.slots[marked]=[5];before=B.hp=B.max;
          await resolve();
          if(before-B.hp!==1950 || sealedField()!==marked || canPlace(marked,1)) throw Error('seal '+JSON.stringify([before-B.hp,sealedField(),marked,B.zephyraSeal,B.turn]));
          await resolve(); if(B.zephyraSeal) throw Error('seal expired');
          B.sealAt=B.turn+1;B.raidAttacks=4;announceZephyraBurst();
          const effect={}; zephyraBurstDamage(effect,B.zephyraWarning);
          if(effect.zephyra.seal || B.zephyraSeal) throw Error('existing seal');
          Math.random=random;
        }""")
        await_result=page.evaluate("""async()=>{
          B.enemy=1; B.poison=1; B.poisonDamage=1; B.consumedTurns=29;
          await resolve(); return {gem:S.gem,first:S.trialRaidFirstClears[18],pending:S.trial137.pending};
        }""")
        assert page.locator('#result-title').inner_text()=='勝利'
        assert await_result['first'] and await_result['pending'] is None
        page.reload()
        assert page.evaluate("async()=>await saveReady && S.trialRaidFirstClears[18]")
        page.evaluate(ROUTE,12)
        page.evaluate("""async()=>{ B.consumedTurns=29; B.enemy=1; B.poison=1; B.poisonDamage=1; await resolve(); }""")
        assert page.locator('#result-title').inner_text()=='敗北'
        assert page.evaluate("!S.trialRaidFirstClears[12] && S.trial137.pending===null")
    print(browser.browser_type.name,browser.version,width,'wind/sequence/expiry/phases, warning/dispersal/seal/overlap, terminal precedence and reload PASS',flush=True)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('site',type=Path)
    parser.add_argument('--webkit',action='store_true')
    parser.add_argument('--screens',type=Path)
    a=parser.parse_args()
    if a.screens:
        a.screens.mkdir(parents=True,exist_ok=True)
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=a.site)) as server,sync_playwright() as pw:
        Thread(target=server.serve_forever,daemon=True).start()
        b=pw.webkit.launch(executable_path=os.getenv('ASTRAL_WEBKIT_EXECUTABLE')) if a.webkit else pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
        url=f'http://127.0.0.1:{server.server_port}/trial-137/'
        for width in (390,320,768):
            run(b,url,width,a.screens)
        b.close()

if __name__=='__main__':
    main()
