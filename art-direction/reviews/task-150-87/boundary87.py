"""Check minimal activation, rounding, defense and terminal precedence."""
from functools import partial
from http.server import ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright
from explore85 import SYNTHETIC, Quiet, STAGE, url, values
from old_raid_checks import ROUTE
from limited87 import FIRST

CHECK="""async({expected,terminal,burst})=>{
  const assert=(ok,label)=>{if(!ok) throw Error(label);};
  assert(B.wave===4 && [B.quest.hit,B.quest.burst,B.quest.hp].every((v,i)=>v===expected[i]),'stat scope/rounding');
  const random=Math.random;
  const render=renderBattle;
  let result;
  renderBattle=(effect)=>{if(effect) result=effect;};
  Math.random=()=>.99;
  try{
    B.turn=5;B.hp=1000;B.max=3510;B.enemyTurns=1;
    B.guard=.7;B.weaken=.3;
    if(burst){B.awakened=true;B.raidAttacks=0;}
    const safe=B.slots.findIndex((_,i)=>i!==sealedField());
    B.slots[safe]=[6,6];
    if(terminal){
      B.consumedTurns=29;B.enemy=1;B.poison=1;B.poisonDamage=5;
      await resolve();
      assert(B.consumedTurns===30 && !B.turnExpired && B.enemy<=0,'last turn defeat order');
    } else {
      await resolve();
      assert(result.raid81Hit.raw===expected[burst?1:0] && result.raid81Hit.guard===.7 && result.raid81Hit.weaken===.3,'guard and weakening');
      assert(result.raid81Heal.capacity>=result.heal && result.heal>0 && result.raid81Hit.hp===1000+result.heal &&
             result.raid81Hit.applied<=expected[burst?1:0]*.3*.7 && B.hp>0,'effective hit and capped recovery');
    }
  }finally{Math.random=random;renderBattle=render;}
}"""

with ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(Path('site').resolve()))) as server, sync_playwright() as pw:
    Thread(target=server.serve_forever,daemon=True).start()
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'])
    for boss in STAGE:
        page=browser.new_page()
        page.add_init_script(SYNTHETIC)
        for terminal,burst in [(False,False),(True,False)]+([(False,True)] if boss=="orba" else []):
            rates=FIRST[boss]
            page.goto(url(f'http://127.0.0.1:{server.server_port}',boss,rates))
            assert page.evaluate('async()=>await saveReady')
            page.evaluate(ROUTE,STAGE[boss])
            with Path('logs/boundary-attempts.log').open('a') as f:
                f.write(f'{boss} {rates} {terminal} {burst}\n')
            page.evaluate(CHECK,dict(expected=values(boss,rates),terminal=terminal,burst=burst))
            print(boss,rates,terminal,'PASS',flush=True)
        page.close()
    browser.close()
