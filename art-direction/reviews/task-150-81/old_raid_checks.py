"""New mechanic boundaries, capture readiness, and unforced browser input."""
import argparse
from functools import partial
from http.server import ThreadingHTTPServer
import os
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright, TimeoutError
from image_capture import (Quiet,GROUPS,INSPECT,MASK,PREPARE,accepted_pixels,compare,shot)
from runner81 import SYNTHETIC

ROUTE="""async n=>{
  go('stage');questMode='raid';
  if(!await commitSave({...S,stage:45,raidCleared:5,trialRaidProgress:{1:5,2:5},trial137:trialNew()})) throw Error('fixture');
  await trialStart(n,'raid');
  if(B.n!==n) throw Error('sortie');
  B.wave=B.waves.length-1;loadWave();
}"""

ORBA="""async()=>{
  B.enemy=Math.floor(B.emax*.5); B.enemyTurns=99; awakenRaid(); B.enemyTurns=99;
  await resolve(); // First activation.
  if(!barrierActive()) throw Error('First barrier missing');
  await resolve();
  await resolve(); // Two shielded resolves completed.
  if(barrierActive() || B.orbaGapAt!==B.turn) throw Error('Gap absent');
  await resolve();
  if(!barrierActive()) throw Error('Barrier did not reopen after gap');
  await resolve();await resolve();await resolve();
  if(barrierActive()||B.orbaGapAt!==null) throw Error('Reopened more than once');
  B.turn=10;B.barrierAt=10;B.orbaFirstAt=10;B.orbaFirstDecided=false;
  B.barrierBroken=false;resetOrbaChain();
  if(againstBarrier(100,[2,0],true)!==100||!B.orbaFirstDecided) throw Error('Break not recorded');
  await resolve();await resolve();
  if(B.orbaGapAt!==null) throw Error('Opened shield scheduled an extra');
  B.awakened=true;B.thirdPhase=false;B.orbaGapAt=B.turn;B.enemy=Math.floor(B.emax*.19);
  awakenRaid();
  if(!B.thirdPhase||B.orbaGapAt!==null||B.barrierAt!==B.turn+2) throw Error('Phase did not replace gap');
  renderBattle();
}"""

ZEPHYRA="""async()=>{
  B.awakened=true;B.enemyTurns=1;B.raidAttacks=0; B.hp=B.max=10000;announceZephyraBurst();
  const random=Math.random;Math.random=()=>.99;
  try {
    let danger=B.zephyraWarning.slot;
    const safe=(danger+1)%5;
    B.slots[safe]=[0,0];setZephyraStance(String(safe));setZephyraStance('');
    if(B.zephyraStance!==null) throw Error('Cancel');
    setZephyraStance(String(safe));
    const hp=B.hp,enemy=B.enemy;
    await resolve();
    if(hp-B.hp!==1260 || B.enemy!==enemy||B.zephyraStance!==null||B.zephyraSeal) throw Error('Valid reserve');
    B.enemyTurns=1;B.raidAttacks=2;announceZephyraBurst();danger=B.zephyraWarning.slot;
    const invalid=(danger+1)%5;
    B.slots[invalid]=[0,0];B.slots[danger]=[6];setZephyraStance(String(invalid));
    B.hp=B.max;
    const before=B.enemy;
    await resolve();
    if(B.max-B.hp!==1950 || B.enemy>=before || sealedField()!==danger) throw Error('Invalid still attacks and seals');
    await resolve();
    if(B.zephyraSeal!==null) throw Error('Seal duration');
    B.raidAttacks=4; B.enemyTurns=2; announceZephyraBurst();
    const next=(B.zephyraWarning.slot+1)%5;
    B.slots[next]=[0,0];setZephyraStance(String(next));
    const prior=B.enemy;
    await resolve();
    if(B.enemy!==prior||!B.zephyraWarning || B.zephyraStance!==null) throw Error('Cost must apply without hit');
    B.enemy=1;B.consumedTurns=29;B.poison=1;B.poisonDamage=1;
    await resolve();
    if(!S.trialRaidFirstClears[18] || S.trial137.pending!==null) throw Error('Turn 30 or reward');
  } finally {Math.random=random;}
}"""


def capture(page,out,key):
    ready=page.evaluate(PREPARE,dict(groups=GROUPS,milliseconds=3000))
    assert not ready['timeout'] and all(g and all(i['status']=='ready' for i in g) for g in ready['images'].values()),ready
    state=page.evaluate(INSPECT,GROUPS)
    assert all([i['src'] for i in ready['images'][k]]==[i['url'] for i in state['images'][k]] for k in GROUPS)
    first=shot(page,out/f'{key}.jpg')
    hidden=page.add_style_tag(content=MASK)
    try:
        baseline=shot(page,None)
    finally:
        hidden.evaluate('node=>node.remove()')
    metrics=compare(first,baseline,state['images'])
    if not accepted_pixels(metrics):
        page.evaluate("()=>new Promise(r=>setTimeout(r,160))")
        candidate=shot(page,out/f'{key}-second.jpg')
        metrics=compare(candidate,baseline,state['images'])
    assert accepted_pixels(metrics),metrics
    print(key,'images PASS',metrics,flush=True)


def run(browser,engine,url,width,out):
    with browser.new_context(viewport={'width':width,'height':844},reduced_motion='reduce',service_workers='block') as ctx:
        ctx.add_init_script(SYNTHETIC)
        page=ctx.new_page()
        page.on('dialog',lambda dialog:dialog.dismiss())
        page.goto(url)
        assert page.evaluate('async()=>await saveReady')
        page.evaluate(ROUTE,12)
        page.evaluate(ORBA)
        capture(page,out,f'{engine}-{width}-orba')
        before=page.evaluate('B.turn')
        try:
            page.get_by_role('button',name='パス',exact=True).click(timeout=6500)
            assert page.evaluate('B.turn')==before+1
            print(engine,width,'trusted normal click passed',flush=True)
        except TimeoutError as error:
            print(engine,width,'normal click TIMEOUT',error,flush=True)
            shot(page,out/f'{engine}-{width}-input-timeout.jpg')
        page.evaluate(ROUTE,18)
        page.evaluate('()=>{B.awakened=true;B.enemyTurns=2;announceZephyraBurst();renderBattle();}')
        assert page.locator('#zephyra-stance').count()==1
        capture(page,out,f'{engine}-{width}-zephyra')
        page.evaluate(ZEPHYRA)
        assert page.locator('#result-title').inner_text()=='勝利'
        page.reload()
        assert page.evaluate('async()=>await saveReady && S.trialRaidFirstClears[18]')
        print(engine,width,'mechanics and persisted first reward PASS',flush=True)


def main():
    p=argparse.ArgumentParser()
    p.add_argument('site',type=Path)
    p.add_argument('out',type=Path)
    p.add_argument('--engine',choices=['chromium','gtk','wpe'],default='chromium')
    a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=True)
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=a.site,condition='cold')) as server,sync_playwright() as pw:
        Thread(target=server.serve_forever,daemon=True).start()
        b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']) if a.engine=='chromium' else pw.webkit.launch(
            executable_path=os.getenv('ASTRAL_WEBKIT_EXECUTABLE'),headless=a.engine!='gtk')
        url=f'http://127.0.0.1:{server.server_port}/trial-137/?growthTrial=both&raidTrial=redesign&noviceTrial=six'
        for width in (390,320,768):
            run(b,a.engine,url,width,a.out)
        b.close()


if __name__=='__main__':
    main()
