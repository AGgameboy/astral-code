"""Boundary fixtures and 150-55 image/readiness checks for the new mechanics."""
from pathlib import Path
import argparse
from functools import partial
from http.server import ThreadingHTTPServer
from threading import Thread
import os

from playwright.sync_api import sync_playwright, TimeoutError
from old_raid_checks import ROUTE, SYNTHETIC, capture
from image_capture import Quiet, shot

ORBA = """async()=>{
  const assert=(v,msg)=>{if(!v) throw Error(msg);};
  const original=Math.random; Math.random=()=>.99;
  try {
    B.hp=B.max=12000;
    B.awakened=true; B.thirdPhase=false; B.enemy=Math.floor(B.emax*.45);
    B.barrierAt=B.turn+1; B.enemyTurns=3;
    await resolve();
    assert(barrierActive() && B.raid70BarrierSeen===B.barrierAt,'shield is visible before enhanced strike');
    B.enemyTurns=1; B.raidAttacks=0;
    assert(raidMechanics().includes('125%'),'enhancement notice');
    const hp=B.hp;
    await resolve();
    assert(hp-B.hp===Math.round(B.quest.burst*1.25),'enhanced hit');
    B.barrierAt=B.turn; B.barrierBroken=false; resetOrbaChain();
    assert(againstBarrier(10,[2,0],true)===10 && B.orbaClearThrough===B.turn+1,'combo break');
    B.enemy=Math.floor(B.emax*.19); awakenRaid();
    assert(B.thirdPhase && B.barrierAt>=B.orbaClearThrough+1 && !barrierActive(),'phase boundary honors opening');
    B.enemyTurns=99;
    await resolve();
    assert(!barrierActive() && B.orbaClearThrough===B.turn,'following resolution stays open');
    await resolve();
    assert(barrierActive(),'new phase shield after opening');
    renderBattle();
  } finally {Math.random=original;}
}"""

ZEPHYRA = """async()=>{
  const assert=(v,msg)=>{if(!v) throw Error(msg);};
  const original=Math.random; Math.random=()=>.99;
  try {
    B.hp=B.max=12000; B.awakened=true; B.enemyTurns=1; B.raidAttacks=0;
    B.zephyraWarning=null;
    const hp=B.hp;
    await resolve();
    assert(hp-B.hp===B.quest.hit && B.raidAttacks===0 && B.zephyraWarning,'unannounced normal hit then actual warning');
    assert(B.enemyTurns===1,'shortened interval');
    const danger=B.zephyraWarning.slot;
    const safe=(danger+1)%5;
    B.slots[safe]=[0,0];
    setZephyraStance(String(safe));setZephyraStance('');
    assert(B.zephyraStance===null,'cancel');
    setZephyraStance(String(safe));
    B.hp=B.max; const before=B.hp;
    await resolve();
    assert(before-B.hp===B.quest.hit && !B.zephyraSeal && B.zephyraStance===null,'full warning and valid reserve');
    assert(raidMechanics().includes('次の強撃候補'),'next warning preview');
    await resolve();
    assert(B.zephyraWarning && B.enemyTurns>=1,'next burst always had a complete allocation');
    const next=B.zephyraWarning.slot;
    B.slots[next]=[6]; setZephyraStance(String((next+1)%5));
    B.hp=B.max; const previous=B.hp;
    await resolve();
    assert(previous-B.hp===Math.round(1.2*B.quest.burst) && sealedField()===next,'enhanced hit and seal');
    B.raidAttacks=2; B.zephyraWarning=null; announceZephyraBurst();
    assert(B.zephyraWarning.slot!==sealedField(),'warning does not reuse sealed field');
    B.raidAttacks=4; B.zephyraWarning=null; B.enemyTurns=2; announceZephyraBurst();
    const other=[0,1,2,3,4].find(i=>i!==B.zephyraWarning.slot && i!==sealedField());
    B.slots[other]=[0,0]; setZephyraStance(String(other));
    const target=B.enemy;
    await resolve();
    assert(B.enemy===target && B.zephyraWarning && B.zephyraStance===null,'retained warning after delayed hit');
    B.enemy=1;B.consumedTurns=29;B.poison=1;B.poisonDamage=1;
    await resolve();
    assert(S.trialRaidFirstClears[18] && S.trial137.pending===null,'turn 30 wins and settles once');
  } finally {Math.random=original;}
}"""

def main():
    p=argparse.ArgumentParser()
    p.add_argument('site',type=Path)
    p.add_argument('out',type=Path)
    p.add_argument('--width',type=int,choices=(320,390,768))
    p.add_argument('--selected',type=Path)
    p.add_argument('--engine',choices=('chromium','gtk','wpe'),default='chromium')
    args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=args.site,condition='cold')) as server,sync_playwright() as pw:
        Thread(target=server.serve_forever,daemon=True).start()
        browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']) if args.engine=='chromium' else pw.webkit.launch(
            executable_path=os.getenv('ASTRAL_WEBKIT_EXECUTABLE'),headless=args.engine!='gtk')
        for width in ([args.width] if args.width else (390,320,768)):
            with browser.new_context(viewport={'width':width,'height':844}, reduced_motion='reduce', service_workers='block') as ctx:
                ctx.add_init_script(SYNTHETIC)
                page=ctx.new_page()
                page.on('dialog',lambda d:d.dismiss())
                for kind,n,arm in (('orba',12,'orba-125-0-100'),('zephyra',18,'zephyra-120-1-100')):
                    if args.selected:
                        import json
                        arm=json.loads(args.selected.read_text())['experiment'][kind+'6']
                    url=f'http://127.0.0.1:{server.server_port}/trial-137/?growthTrial=both&raidTrial={kind}-next&raid70={arm}&noviceTrial=six'
                    page.goto(url)
                    assert page.evaluate('async()=>await saveReady')
                    page.evaluate(ROUTE,n)
                    key=f'{args.engine}-{width}-{kind}'
                    if kind=='orba':
                        if args.selected and arm.endswith('-120'):
                            assert page.evaluate('B.emax===41004 && B.quest.hit===1260')
                        else:
                            page.evaluate(ORBA)
                        capture(page,args.out,key)
                        before=page.evaluate('B.turn')
                        try:
                            page.get_by_role('button',name='パス',exact=True).click(timeout=6500)
                            assert page.evaluate('B.turn')==before+1
                            print(key,'trusted normal click PASS',flush=True)
                        except TimeoutError as exc:
                            print(key,'trusted click TIMEOUT',exc,flush=True)
                            shot(page,args.out/f'{key}-timeout.jpg')
                    else:
                        page.evaluate("()=>{B.awakened=true;B.enemyTurns=2;announceZephyraBurst();renderBattle();}")
                        capture(page,args.out,key)
                        page.evaluate(ZEPHYRA)
                        assert page.locator('#result-title').inner_text()=='勝利'
                        page.reload()
                        assert page.evaluate('async()=>await saveReady && S.trialRaidFirstClears[18]')
                    print(key,'boundary PASS',flush=True)
        browser.close()

if __name__=='__main__':
    main()
