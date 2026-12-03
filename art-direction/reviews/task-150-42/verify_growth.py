"""Confirm the stock growth/evolution path on a throwaway localhost profile."""
import argparse
import json
from functools import partial
from http.server import ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright

from analyze import Quiet, SYNTHETIC

CHECK = """async()=>{
  if (!await saveReady) throw Error('Save unavailable');
  const raw=()=>({gold:S.gold,materials:S.materials,stock:S.evolutionStock});
  const starters=[0,4,8,12];
  const read=ids=>ids.map(id=>({id,name:units[id].n,element:units[id].e,species:speciesByUnit.get(id),
    ability:units[id].a,skill:units[id].skill,skillKind:units[id].kind??unitSkillKinds[id],leader:units[id].leader??leaderSkills[id],
    level:S.levels[id],cap:levelCap(units[id]),hp:unitHealth(units[id]),attack:power(units[id])}));
  const growth=[];
  const seed=S;
  for (const level of [1,25,50]) {
    await commitSave({...seed,levels:Object.fromEntries(starters.map(id=>[id,level]))});
    growth.push({level,party_hp:partyMaxHp(starters),units:read(starters)});
  }
  const ids=[15,3,7,11,19];
  const owned=Object.fromEntries(ids.map(id=>[id,1]));
  const levels=Object.fromEntries(ids.map(id=>[id,50]));
  const evolutionForms=Object.fromEntries(ids.map(id=>[id,0]));
  const materials={dust:300};
  const evolutionStock={p58:10};
  for (const id of ids) {
    materials[units[id].e]=(materials[units[id].e]??0)+80;
    const e='e'+units[id].e,sp='s'+evolutionSpeciesIndex(units[id]);
    evolutionStock[e]=(evolutionStock[e]??0)+1;
    evolutionStock[sp]=(evolutionStock[sp]??0)+1;
  }
  if (!await commitSave({...seed,owned,levels,evolutionForms,materials,evolutionStock,gold:40000,
    party:ids,parties:[ids,...Array.from({length:4},()=>Array(5).fill(null))],selectedParty:0})) throw Error('fixture');
  const before=read(ids), balances_before=raw();
  if (!ids.every(id=>!upgradeStatus(units[id],1) && evolutionRecipe(units[id]).ready)) throw Error('Pre-evolution gates');
  for (const id of ids) {go('growth');await evolve(id);}
  const evolved50=read(ids), hp50=partyMaxHp(ids), balances50=raw();
  if (!evolved50.every(r=>r.cap===70 && r.hp===550 && r.attack===799)) throw Error('Unexpected evolved Lv50');
  for (const id of ids) {
    go('growth');await upgrade(id,1);
    if (unitHealth(units[id])!==552) throw Error('Lv51');
    await upgrade(id,19);
  }
  const evolved70=read(ids), hp70=partyMaxHp(ids), balances70=raw();
  if (!evolved70.every(r=>r.level===70 && r.hp===590 && r.attack===1039 && !upgradeStatus(units[r.id],1))) throw Error('Unexpected Lv70');
  if (balances70.gold!==0 || Object.values(balances70.materials).some(Boolean) ||
      Object.values(balances50.stock).some(Boolean)) throw Error('Resource delta mismatch');
  return {growth,before,evolved50,evolved70,hp50,hp70,balances_before,balances50,balances70};
}"""


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('site',type=Path)
    args=parser.parse_args()
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(args.site.resolve()))) as server,sync_playwright() as p:
        Thread(target=server.serve_forever,daemon=True).start()
        browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
        with browser.new_context() as context:
            context.add_init_script(SYNTHETIC)
            page=context.new_page()
            page.goto(f'http://127.0.0.1:{server.server_port}/trial-137/')
            result=page.evaluate(CHECK)
            assert [r['party_hp'] for r in result['growth']]==[1000,1000,1000]
            assert [r['units'][0]['attack'] for r in result['growth']]==[85,373,673]
            print(json.dumps(result,ensure_ascii=False,indent=2))
        browser.close()


if __name__=='__main__':
    main()
