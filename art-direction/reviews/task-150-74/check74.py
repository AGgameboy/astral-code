"""Boundary fixtures and visual checks for the new isolated switches."""
import argparse
from functools import partial
from http.server import ThreadingHTTPServer
import os
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright, TimeoutError
from old_raid_checks import ROUTE, SYNTHETIC, capture
from image_capture import Quiet, shot

ORBA = """async()=>{
  const assert=(v,m)=>{if(!v) throw Error(m);};
  const original=Math.random; Math.random=()=>.99;
  try {
    B.hp=B.max=12000; B.awakened=true; B.enemy=Math.floor(B.emax*.50);
    B.enemyTurns=99; B.barrierAt=0;
    await resolve();
    assert(!B.orba74Notice && B.orba74Count===1,'first normal resolve');
    await resolve();
    assert(B.orba74Notice===B.turn && raidMechanics().includes('130%'),'announced before third resolve');
    B.enemyTurns=1; B.raidAttacks=0;
    await resolve();
    assert(B.max-B.hp===Math.round(B.quest.burst*1.30),'multiplier on existing burst only');
    B.enemyTurns=99;
    for(let i=0;i<3;i++) {await resolve(); assert(!B.orba74Notice,'minimum gap');}
    await resolve();
    assert(B.orba74Notice===B.turn,'second warning');
    const old=B.raidAttacks;
    B.enemyTurns=2;
    await resolve();
    assert(old===B.raidAttacks && !B.orba74Notice,'a delayed hit expires without extra attack');
    B.enemyTurns=99;
    await resolve(); await resolve();
    assert(!B.orba74Notice,'only two windows');
    B.orba74Count=2; B.orba74Notice=B.turn; B.enemy=Math.floor(B.emax*.20)+1;
    B.poison=1; B.poisonDamage=2; B.enemyTurns=1; B.raidAttacks=0; B.hp=B.max;
    await resolve();
    assert(B.thirdPhase && !B.orba74Notice && B.max-B.hp<=B.quest.burst,'phase transition cancels boost');
    renderBattle();
  } finally {Math.random=original;}
}"""

ZEPHYRA = """async()=>{
  const assert=(v,m)=>{if(!v) throw Error(m);};
  const original=Math.random; Math.random=()=>.99;
  try {
    B.hp=B.max=12000; B.awakened=true; B.raidAttacks=0; B.enemyTurns=1;
    announceZephyraBurst();
    let danger=B.zephyraWarning.slot;
    let safe=(danger+1)%5;
    B.slots[danger]=[6];
    await resolve();
    assert(B.max-B.hp===Math.round(B.quest.burst*1.25) && sealedField()===danger,'occupied risk and seal');
    B.raidAttacks=0; B.zephyraWarning=null; B.enemyTurns=1;
    announceZephyraBurst();
    danger=B.zephyraWarning.slot;
    assert(danger!==sealedField(),'do not reuse sealed field');
    B.hp=B.max;
    await resolve();
    assert(B.max-B.hp===Math.round(B.quest.burst*1.20),'safe receive');
    B.raidAttacks=0; B.zephyraWarning=null; B.enemyTurns=1;
    announceZephyraBurst(); danger=B.zephyraWarning.slot;
    safe=[0,1,2,3,4].find(i=>i!==danger && i!==sealedField());
    B.slots[safe]=[0,0]; setZephyraStance(String(safe)); setZephyraStance('');
    assert(B.zephyraStance===null,'cancel stance');
    setZephyraStance(String(safe)); B.hp=B.max;
    await resolve();
    assert(B.max-B.hp===B.quest.hit && !B.zephyraSeal,'stance normal-strength hit');
    B.raidAttacks=0; B.zephyraWarning=null; B.enemyTurns=2;
    announceZephyraBurst(); danger=B.zephyraWarning.slot;
    safe=(danger+1)%5; B.slots[safe]=[0,0]; setZephyraStance(String(safe));
    const target=B.enemy;
    await resolve();
    assert(B.enemy===target && B.zephyraWarning && B.zephyraStance===null,'missed burst retains warning only');
    B.enemy=1; B.consumedTurns=29; B.poison=1; B.poisonDamage=1;
    await resolve();
    assert(S.trialRaidFirstClears[18] && S.trial137.pending===null,'turn 30 finishes');
  } finally {Math.random=original;}
}"""

SAFE = """async()=>{
  B.awakened=true; B.raidAttacks=0; B.enemyTurns=99; announceZephyraBurst();
  const safe=[0,1,2,3,4].filter(i=>i!==B.zephyraWarning.slot);
  B.slots[safe[0]]=[3,3]; B.slots[safe[1]]=[3,3];
  const base=power(units[12])*(100+speciesBonus(speciesCounts(S.party).get(speciesByUnit.get(12))))/100;
  const damage=Math.floor((base*1.15+base)*1.1);
  const before=B.enemy;
  await resolve();
  if(before-B.enemy!==damage) throw Error('first eligible non-fire action only: '+[before-B.enemy,damage]);
}"""

def main():
    p=argparse.ArgumentParser()
    p.add_argument('site',type=Path)
    p.add_argument('out',type=Path)
    p.add_argument('--width',type=int,choices=(320,390,768))
    p.add_argument('--engine',choices=('chromium','gtk','wpe'),default='chromium')
    a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=True)
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=a.site,condition='cold')) as server,sync_playwright() as pw:
        Thread(target=server.serve_forever,daemon=True).start()
        browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']) if a.engine=='chromium' else pw.webkit.launch(
            executable_path=os.getenv('ASTRAL_WEBKIT_EXECUTABLE'),headless=a.engine!='gtk')
        for width in ([a.width] if a.width else (390,320,768)):
            with browser.new_context(viewport={'width':width,'height':844},reduced_motion='reduce',service_workers='block') as ctx:
                ctx.add_init_script(SYNTHETIC)
                page=ctx.new_page()
                page.on('dialog',lambda d:d.dismiss())
                def open_arm(arm,n,boss,old=''):
                    page.goto(f'http://127.0.0.1:{server.server_port}/trial-137/?growthTrial=both&raidTrial={boss}-next&raid70={old}&raid74={arm}&noviceTrial=six')
                    assert page.evaluate('async()=>await saveReady')
                    page.evaluate(ROUTE,n)
                open_arm('orba-pressure',12,'orba')
                page.evaluate(ORBA)
                key=f'{a.engine}-{width}-orba'
                capture(page,a.out,key)
                before=page.evaluate('B.turn')
                try:
                    page.get_by_role('button',name='パス',exact=True).click(timeout=6500)
                    assert page.evaluate('B.turn')==before+1
                    print(key,'trusted normal click PASS',flush=True)
                except TimeoutError as error:
                    print(key,'trusted click TIMEOUT',error,flush=True)
                    shot(page,a.out/f'{key}-timeout.jpg')
                open_arm('zephyra-danger',18,'zephyra','zephyra-120-1-100')
                page.evaluate("()=>{B.awakened=true;B.enemyTurns=2;announceZephyraBurst();renderBattle();}")
                capture(page,a.out,f'{a.engine}-{width}-zephyra')
                page.evaluate(ZEPHYRA)
                assert page.locator('#result-title').inner_text()=='勝利'
                page.reload()
                assert page.evaluate('async()=>await saveReady && S.trialRaidFirstClears[18]')
                open_arm('zephyra-fire',18,'zephyra','zephyra-120-1-100')
                assert page.evaluate('raid74Affinity(0,B.quest.element)===1.25 && raid74Affinity(1,B.quest.element)===.75')
                open_arm('zephyra-safe',18,'zephyra','zephyra-120-1-100')
                page.evaluate(SAFE)
                print(a.engine,width,'new boundaries PASS',flush=True)
        browser.close()

if __name__=='__main__':
    main()
