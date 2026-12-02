"""Regression for TASK-131. The browser storage is disposable and local."""
import json
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def check(browser, url):
    context = browser.new_context(service_workers="block")
    a = context.new_page()
    a.on("dialog", lambda dialog: dialog.dismiss())
    a.goto(url)
    assert a.evaluate("async()=>await saveReady")
    invalid = a.evaluate("""()=>{
      const cases = {
        missing:{}, badParty:{...fresh(),party:'none'},
        badId:{...fresh(),party:[999]}, negative:{...fresh(),evolutionStock:{p36:-1}},
        fractional:{...fresh(),evolutionStock:{p36:1.5}},
        infinity:{...fresh(),gold:Infinity}, huge:{...fresh(),gold:Number.MAX_SAFE_INTEGER+1}
      };
      return Object.fromEntries(Object.entries(cases).map(([key,value])=>{
        try{normalizeSave(value);return [key,false];}catch{return [key,true];}
      }));
    }""")
    assert all(invalid.values()), invalid
    a.evaluate("""()=>{
      localStorage.setItem('astralSave','{broken');
      localStorage.setItem('astralSave.player2',JSON.stringify({...fresh(),party:[0],gold:4321}));
    }""")
    a.reload()
    assert a.evaluate("async()=>!(await saveReady)&&saveBlocked")
    assert a.locator('.save-recovery [role="alert"]').is_visible()
    assert a.evaluate("""async()=>!(await commitSave(fresh())) &&
      localStorage.getItem('astralSave')==='{broken' && (await saveStore.read('astralSave'))===null""")
    a.get_by_role("button", name="別のプレイヤー枠へ").click()
    assert a.evaluate("async()=>await saveReady && S.gold===4321 && S.party.join()==='0,,,,'")
    assert a.evaluate("""async()=>{
      await save();
      const bad='{"party":[]}';
      const original=await saveStore.write('astralSave',0,bad);
      return original.payload===bad;
    }""")
    a.evaluate("selectPlayer('0')")
    assert a.evaluate("""async()=>!(await saveReady) && !(await commitSave(fresh())) &&
      (await saveStore.read('astralSave')).payload==='{"party":[]}'""")
    a.get_by_role("button", name="別のプレイヤー枠へ").click()
    assert a.evaluate("async()=>await saveReady")
    b = context.new_page()
    b.on("dialog", lambda dialog: dialog.dismiss())
    b.goto(url)
    assert b.evaluate("async()=>await saveReady && saveRevision===1")
    assert a.evaluate("""async()=>{
      const next={...S,owned:{...S.owned,3:1},levels:{...S.levels,3:50},
        evolutionForms:{3:0},evolutionStock:{p36:2,e0:1,s1:1}};
      return await commitSave(next);
    }""")
    assert b.evaluate("""async()=>!(await commitSave({...S,gold:9})) &&
      (await saveStore.read(activeSaveKey())).revision===2""")
    assert a.evaluate("""async()=>{
      go('growth'); detail(3);
      const stocked=S.evolutionStock;
      S.evolutionStock={...stocked,p36:-1};
      const notice=evolutionPanel(units[3]).includes('在庫を確認できない');
      await evolve(3);
      const rejected=!evolutionRecipe(units[3]) && S.evolutionStock.p36===-1 &&
        (await saveStore.read(activeSaveKey())).revision===2;
      S.evolutionStock=stocked;
      await Promise.all([evolve(3),evolve(3)]);
      return rejected && notice && saveRevision===3 && S.evolutionForms[3]===1 &&
        ['p36','e0','s1'].every(k=>S.evolutionStock[k]===0);
    }""")
    a.reload()
    assert a.evaluate("""async()=>await saveReady && S.evolutionForms[3]===1 &&
      S.evolutionStock.p36===0 && S.gold===4321 && saveRevision===3""")
    panels = a.evaluate("""()=>{
      const send=(type,selector,pointerId)=>{
        const node=document.querySelector(selector), r=node.getBoundingClientRect();
        node.dispatchEvent(new PointerEvent(type,{bubbles:true,cancelable:true,button:0,
          pointerId,isPrimary:true,pointerType:'touch',clientX:r.x+r.width/2,clientY:r.y+r.height/2}));
      };
      start(1,'normal');
      B.hand=[0,1,2,3,4];renderBattle();
      const h=i=>'[data-hand="'+i+'"]';
      const placed=i=>'[data-slot="0"] [data-placed="'+i+'"]';
      send('pointerdown',h(0),1);send('pointermove',h(1),1);send('pointerup',h(1),1);
      const handSwap=B.hand.join()==='1,0,2,3,4';
      B.hand=[0,0,1,3,4];renderBattle();
      send('pointerdown',h(0),2);send('pointermove',h(1),2);send('pointermove',h(2),2);
      const held=drag.indices.length===2 && B.hand.join()==='0,0,1,3,4';
      send('pointercancel',h(2),2);
      const cancelled=!drag && B.hand.join()==='0,0,1,3,4';
      B.slots[0]=[0,1];renderBattle();
      send('pointerdown',placed(0),3);send('pointermove',placed(1),3);send('pointerup',placed(1),3);
      const placedSwap=B.slots[0].join()==='1,0';
      send('pointerdown',h(0),4);
      B.end=performance.now()-1;
      send('pointerup','[data-slot="1"]',4);
      const expired=!drag && B.slots[1].length===0;
      go('stage');
      return {handSwap,held,cancelled,placedSwap,expired};
    }""")
    assert all(panels.values()), panels
    recovery = a.evaluate("""()=>{
      const party=S.party;
      const results=[];
      try{
        for(const [name,ids,missing,seal,wantMarkers,wantHp] of [
          ['base',[0],500,false,1,180],
          ['cap',[0],20,false,1,20],
          ['auto',[0,12],500,false,1,230],
          ['all multipliers',[4,12],500,false,1,297],
          ['sealed plus auto',[0,12],500,true,0,50],
        ]){
          S.party=ids;start(1,'normal');
          B.max=1000;B.hp=B.max-missing;B.enemyTurns=3;
          B.slots[0]=[6,6];
          if(seal)B.sealAt=B.turn;
          renderBattle();
          const markers=document.querySelectorAll('[data-kind="回復"]').length;
          const hp=B.hp;resolve();
          const gain=B.hp-hp;
          if(markers!==wantMarkers||gain!==wantHp)throw Error(name+': '+markers+'/'+gain);
          results.push({name,markers,gain});
        }
      }finally {S.party=party;go('stage');}
      return results;
    }""")
    rewards = a.evaluate("""()=>['normal','event'].flatMap(mode=>{
      const limit=mode==='normal'?normalLimit:eventLimit;
      const legacy=mode==='normal'?legacyNormalLimit:eventQuests.length;
      const period=mode==='normal'?normalRewards:eventRewards;
      const expanded=mode==='normal'?expandedNormalReward:expandedEventReward;
      const key=mode==='normal'?'normalFirstClears':'eventFirstClears';
      return Array.from({length:limit},(_,i)=>{
        const stage=i+1, element=questFor(stage,mode).element;
        return {mode,stage,element,first:stage<=legacy?period:expanded(stage,element,{}),
          repeat:stage<=legacy?period:expanded(stage,element,{[key]:{[stage]:true}})};
      });
    })""")
    short_profile = None
    if browser.browser_type.name == "chromium":
        cdp = context.new_cdp_session(a)
        cdp.send("Performance.enable")
        def snapshot():
            cdp.send("HeapProfiler.collectGarbage")
            return {
                "dom": cdp.send("Memory.getDOMCounters"),
                "performance": {x["name"]: x["value"] for x in cdp.send("Performance.getMetrics")["metrics"]
                                if x["name"] in ("JSHeapUsedSize", "LayoutCount", "LayoutDuration")},
            }
        before = snapshot()
        a.evaluate("""()=>{
          for(let i=0;i<30;i++){
            start(1,'normal');
            B.enemy=B.emax=10000;
            B.slots[0]=[0,0,6,6];
            resolve();
            go('stage');
          }
        }""")
        after = snapshot()
        a.evaluate("async()=>{await new Promise(resolve=>setTimeout(resolve,750))}")
        settled = snapshot()
        short_profile = {"iterations": 30, "before": before, "after": after, "settled": settled}
    context.close()
    (HERE / "quest-rewards.json").write_text(json.dumps(rewards, ensure_ascii=False, indent=2)+"\n")
    return {"invalidRejected": invalid, "legacyPreserved": True, "indexedDBPreserved": True,
            "otherSlotRecovered": True, "shortLegacyPartyMigrated": True,
            "staleRevisionRejected": True, "invalidEvolutionRefused": True,
            "evolutionCostsConsumedOnceAndReloaded": True,
            "panels": panels, "recovery": recovery,
            "shortProfile": short_profile}


def main():
    with ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=ROOT)) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        try:
            with sync_playwright() as p:
                webkit = "--webkit" in sys.argv
                browser = p.webkit.launch() if webkit else p.chromium.launch(
                    executable_path="/usr/bin/chromium", args=["--no-sandbox"])
                result = check(browser, f"http://127.0.0.1:{server.server_port}/")
                browser.close()
        finally:
            server.shutdown()
    (HERE / ("save-webkit.json" if webkit else "save-results.json")).write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
