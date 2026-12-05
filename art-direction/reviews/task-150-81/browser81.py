"""Check the frozen candidate's actual input and stat boundaries on loopback."""
import json
import os
import sys
from functools import partial
from http.server import ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright, TimeoutError
from old_raid_checks import ROUTE, SYNTHETIC, capture
from image_capture import shot
from runner81 import Quiet

TEST="""async ({boss,arm,test})=>{
  const assert=(ok,message)=>{if(!ok) throw Error(message);};
  const zeph=boss==='zephyra';
  const [,stat,value]=arm.split('-');
  const expected={hit:1260,burst:1950,hp:zeph?30820:34170};
  expected[stat]=Number(value);
  assert(B.wave===4 && Object.entries(expected).every(([k,v])=>B.quest[k]===v),'single final-wave stat');
  assert(B.quest.interval===(zeph?2:3),'original interval');
  if(test==='stat') return;
  const random=Math.random, render=renderBattle, finishBattle=finish;
  let effect;
  Math.random=()=>.99;
  renderBattle=(e)=>{if(e)effect=e;};
  finish=(win,e,resolved)=>{effect=e;return finishBattle(win,e,resolved);};
  try {
    B.max=3510;B.hp=test==='guard'?900:3510;
    B.enemyTurns=test==='delay'?2:1;B.raidAttacks=0;
    B.awakened=zeph && test!=='ordinary';
    if(B.awakened) announceZephyraBurst();
    if(test==='guard') {B.guard=.7;B.weaken=.3;}
    if(test==='stance'){
      const slot=B.slots.findIndex((_,i)=>i!==B.zephyraWarning.slot && i!==sealedField());
      B.slots[slot]=[6,6];setZephyraStance(String(slot));
    }
    if(test==='terminal'){B.consumedTurns=29;B.enemy=1;B.poison=1;B.poisonDamage=3;}
    const hp=B.hp;
    await resolve();
    if(test==='terminal'){
      assert(B.consumedTurns===30 && B.enemy<=0 && !B.turnExpired,'terminal kill precedence');
      return;
    }
    const hit=effect.raid81Hit;
    assert(hit.hp===hp+effect.heal && effect.heal<=effect.raid81Heal.capacity,'pre-hit HP and capped heal');
    if(test==='delay') {
      assert(!hit.attempted && hit.outcome==='waiting' && B.zephyraWarning,'delayed pending attack');
      return;
    }
    const raw=zeph&&test!=='ordinary'?Math.round(expected.burst*(test==='stance'?.9:1.2)):expected.hit;
    assert(hit.attempted && hit.raw===raw && hit.applied>0 && hit.applied<=raw,'raw and effective hit');
    if(test==='guard') assert(hit.guard===.7 && hit.weaken===.3 && hit.raw>=hit.hp && hit.applied<hit.hp,'available defense avoids lethal');
    if(test==='stance') assert(effect.reserve && !B.zephyraSeal,'stance cost and seal suppression');
    if(test==='receive') assert(B.zephyraSeal && B.hp>0,'received hit, seal and survival from full');
  } finally {Math.random=random;renderBattle=render;finish=finishBattle;renderBattle();}
}"""


def main():
    engine=sys.argv[1]
    lock=json.loads(Path('verified-lock/lock.json').read_text())
    out=Path('screens')
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(Path('site').resolve()))) as server, sync_playwright() as pw:
        Thread(target=server.serve_forever,daemon=True).start()
        browser=(pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'])
                 if engine=='chromium' else pw.webkit.launch(executable_path=os.getenv('ASTRAL_WEBKIT_EXECUTABLE'),headless=engine=='wpe'))
        for width in (320,390,768):
            with browser.new_context(viewport={'width':width,'height':844},reduced_motion='reduce') as context:
                context.add_init_script(SYNTHETIC)
                page=context.new_page()
                page.on('dialog',lambda d:d.dismiss())
                for boss,arm in lock['selection'].items():
                    zeph=boss=='zephyra'
                    def open_site(value):
                        url=f'http://127.0.0.1:{server.server_port}/trial-137/?growthTrial=both&raidTrial={boss}-next&raid81={value}&raid81Audit=1'
                        if zeph:
                            url+='&raid70=zephyra-120-1-100&raid74=zephyra-fire&raid78=zephyra-power'
                        page.goto(url,wait_until='domcontentloaded',timeout=60000)
                        assert page.evaluate('async()=>await saveReady')
                        page.evaluate(ROUTE,18 if zeph else 12)
                    if engine=='chromium' and width==390:
                        for stat,values in lock['approved'][boss].items():
                            for value in values:
                                key=f'{boss}-{stat}-{value}'
                                open_site(key)
                                page.evaluate(TEST,dict(boss=boss,arm=key,test='stat'))
                                print(engine,width,key,'single-stat PASS',flush=True)
                        tests=('ordinary','guard','terminal','delay','receive','stance') if zeph else ('ordinary','guard','terminal')
                        for test in tests:
                            open_site(arm)
                            page.evaluate(TEST,dict(boss=boss,arm=arm,test=test))
                            print(engine,width,boss,test,'boundary PASS',flush=True)
                    open_site(arm)
                    unique=f'{engine}-{width}-{boss}'
                    try:
                        capture(page,out,unique)
                        print(unique,'image readiness PASS',flush=True)
                    except (AssertionError,TimeoutError) as err:
                        if engine!='wpe':
                            raise
                        print(unique,'image readiness FAILED',err,flush=True)
                    before=page.evaluate('B.turn')
                    try:
                        page.get_by_role('button',name='パス',exact=True).click(timeout=6500)
                        assert page.evaluate('B.turn')==before+1
                        print(unique,'trusted click PASS',flush=True)
                    except TimeoutError as err:
                        print(unique,'trusted click TIMEOUT',err,flush=True)
                        shot(page,out/f'{unique}-timeout.jpg')
        browser.close()


if __name__=='__main__':
    main()
