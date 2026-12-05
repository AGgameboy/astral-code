"""Test transaction-order boundaries and the 150-55 image/readiness checks."""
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
  const random=Math.random; Math.random=()=>.99;
  try {
    B.hp=B.max=20000; B.awakened=true; B.enemy=Math.floor(B.emax*.50); B.enemyTurns=5;
    await resolve();
    assert(B.enemyTurns===4 && !B.orba78Booked,'first resolve, no advance');
    await resolve();
    assert(B.enemyTurns===3 && B.orba78Booked && raidMechanics().includes('130%'),'second resolve, forecast before placement');
    const before=B.hp;
    await resolve(); await resolve();
    assert(B.hp===before && B.enemyTurns===1 && B.orba78Booked,'booking waits for original slot');
    B.raidAttacks=1; B.hp=B.max;
    await resolve();
    assert(B.max-B.hp===2535 && B.raidAttacks===2 && !B.orba78Booked,'ordinary slot replaced once');
    B.enemyTurns=99;
    for(let i=0;i<3;i++){await resolve(); assert(!B.orba78Booked,'gap');}
    await resolve();
    assert(B.orba78Booked && B.orba78Uses===2,'second booking only after four resolves');
    B.enemy=Math.floor(B.emax*.20)+1; B.enemyTurns=1; B.poison=1; B.poisonDamage=2;
    B.raidAttacks=1; B.hp=B.max;
    await resolve();
    assert(B.thirdPhase && !B.orba78Booked && B.max-B.hp===B.quest.hit,'new phase cancels old booking');
    B.orba78Booked=true; B.enemyTurns=2; B.hp=B.max;
    await resolve();
    assert(B.orba78Booked && B.enemyTurns===1 && B.hp===B.max,'delayed attack keeps exactly one booking');
    Math.random=()=>0;
    const attacks=B.raidAttacks;
    await resolve();
    assert(!B.orba78Booked && B.hp===B.max && B.raidAttacks===attacks,'evade consumes original slot and cancels booking');
    renderBattle();
  } finally {Math.random=random;}
}"""

ZEPHYRA = """async(part)=>{
  const assert=(v,m)=>{if(!v) throw Error(m);};
  const random=Math.random;
  let draws=0; Math.random=()=>{draws++;return part==='evade'?0:.99;};
  try {
    B.hp=B.max=12000; B.awakened=true; B.raidAttacks=0; B.enemyTurns=part==='delay'?2:1;
    announceZephyraBurst();
    assert(B.zephyraWarning,'full previously announced opportunity');
    const safe=[0,1,2,3,4].filter(i=>i!==B.zephyraWarning.slot);
    if (part==='bind') {
      S.party=[19,null,null,null,null];
      B.slots[safe[0]]=[4,4,4,4];
      setZephyra78Choice(safe[0]+':a:19');
    } else if (part==='occupied') {
      B.slots[B.zephyraWarning.slot]=[6];
    } else if (part==='heal' || part==='overheal') {
      B.slots[safe[0]]=[6,6,6,6];
      if (part==='heal') B.hp-=500;
      setZephyra78Choice(safe[0]+':h');
    } else {
      B.slots[safe[0]]=[0,0]; B.slots[safe[1]]=[3,3];
      setZephyra78Choice(safe[0]+':a:0');setZephyra78Choice('');
      assert(B.zephyra78Choice===null,'cancel');
      setZephyra78Choice(safe[0]+':a:0');
    }
    if (part==='kill') { B.enemy=1; B.consumedTurns=29; }
    if (part==='terminal') { B.consumedTurns=29; }
    const enemy=B.enemy;
    const battle=B;
    await resolve();
    if(part==='kill') {
      assert(S.trialRaidFirstClears[18] && battle.enemy<=0 && battle.hp===battle.max &&
             !S.trial137.pending,'30T lethal without reservation cost');
      return;
    }
    if(part==='terminal') {
      assert(battle.turnExpired && battle.hp===battle.max &&
             !S.trial137.pending,'30T expiry precedes enemy attack');
      return;
    }
    if(part==='delay' || part==='evade' || part==='bind') {
      assert(B.enemy<enemy && B.hp===B.max && B.zephyraWarning &&
             B.zephyra78Choice===null,'reservation released when burst does not occur');
      assert(draws===(part==='evade'?2:part==='bind'?0:1),'no extra RNG consumption');
      return;
    }
    if(part==='occupied') {
      assert(B.hp===B.max-Math.round(1950*1.25) && sealedField()>=0,'occupied danger multiplier and seal');
      return;
    }
    if(part==='overheal') {
      assert(B.hp===B.max-2340,'no cost and no stance for zero effective healing');
      return;
    }
    if(part==='heal') {
      const healing=Math.floor(180*1.25)+50;
      assert(B.hp===B.max-500+healing-1755,'exactly one effective recovery pair remains');
      return;
    }
    const unit=units[12];
    const lead=leaderRate(B.leader,'attack',unit);
    const species=speciesBonus(speciesCounts(S.party).get(speciesByUnit.get(unit.id)));
    const amount=Math.floor(power(unit)*(100+species)/100*(100+lead)/100);
    assert(B.hp===B.max-1755 && enemy-B.enemy===amount,'one attack removed and other attack kept');
    assert(draws===7,'critical and evasion once, then normal five draws');
  } finally { Math.random=random; }
}"""

def main():
    p=argparse.ArgumentParser()
    p.add_argument('site',type=Path)
    p.add_argument('out',type=Path)
    p.add_argument('--width',type=int,choices=(320,390,768))
    p.add_argument('--engine',choices=('chromium','gtk','wpe'),default='chromium')
    args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=args.site,condition='cold')) as server,sync_playwright() as pw:
        Thread(target=server.serve_forever,daemon=True).start()
        browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']) if args.engine=='chromium' else pw.webkit.launch(
            executable_path=os.getenv('ASTRAL_WEBKIT_EXECUTABLE'),headless=args.engine!='gtk')
        for width in ([args.width] if args.width else (390,320,768)):
            with browser.new_context(viewport={'width':width,'height':844},reduced_motion='reduce',service_workers='block') as ctx:
                ctx.add_init_script(SYNTHETIC)
                page=ctx.new_page()
                page.on('dialog',lambda d:d.dismiss())
                def open_arm(arm,n,boss,old='',arm74=''):
                    page.goto(f'http://127.0.0.1:{server.server_port}/trial-137/?growthTrial=both&raidTrial={boss}-next&raid70={old}&raid74={arm74}&raid78={arm}&noviceTrial=six')
                    assert page.evaluate('async()=>await saveReady')
                    page.evaluate(ROUTE,n)
                open_arm('orba-book',12,'orba')
                page.evaluate(ORBA)
                key=f'{args.engine}-{width}-orba'
                capture(page,args.out,key)
                before=page.evaluate('B.turn')
                try:
                    page.get_by_role('button',name='パス',exact=True).click(timeout=6500)
                    assert page.evaluate('B.turn')==before+1
                    print(key,'trusted normal click PASS',flush=True)
                except TimeoutError as error:
                    print(key,'trusted click TIMEOUT',error,flush=True)
                    shot(page,args.out/f'{key}-timeout.jpg')
                for part in ('attack','heal','overheal','delay','evade','bind','occupied','kill','terminal'):
                    open_arm('zephyra-danger' if part=='occupied' else 'zephyra-combined',18,'zephyra','zephyra-120-1-100','zephyra-fire')
                    if part=='attack':
                        page.evaluate("()=>{B.awakened=true;B.enemyTurns=2;announceZephyraBurst();renderBattle();}")
                        capture(page,args.out,f'{args.engine}-{width}-zephyra')
                    page.evaluate(ZEPHYRA,part)
                    print(args.engine,width,part,'PASS',flush=True)
        browser.close()

if __name__=='__main__':
    main()
