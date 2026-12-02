"""Exercise real Chromium save and reward paths in a fresh, local-only context."""
import json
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


def main():
    with ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=ROOT)) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        try:
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
                page = browser.new_page(viewport={"width": 390, "height": 844}, service_workers="block")
                page.on("dialog", lambda dialog: dialog.dismiss())
                page.goto(f"http://127.0.0.1:{server.server_port}/")
                result = page.evaluate("""async () => {
                  if (!await saveReady) throw new Error('Storage unavailable');
                  const read = async () => { const r = await saveStore.read(activeSaveKey()); return {revision:r.revision,...JSON.parse(r.payload)}; };
                  const before = {gem:S.gem,gold:S.gold,stage:S.stage};
                  start(1,'normal');
                  B.hp=B.max-400;
                  B.enemy=B.emax=10000;
                  B.enemyTurns=3;
                  B.slots[0]=[6,6];
                  renderBattle();
                  const recovery={markers:document.querySelectorAll('[data-kind="回復"]').length,hpBefore:B.hp};
                  resolve();
                  recovery.hpAfter=B.hp;
                  start(1,'normal');
                  await Promise.all([finish(true,{}),finish(true,{})]);
                  const first = await read();
                  const invalid = [];
                  for (const [label,fn] of [
                      ['missing party',()=>normalizeSave({})],
                      ['negative recipe stock',()=>{const old=S.evolutionStock;try{S.evolutionStock={p36:-1};evolutionRecipe(units[3]);}finally{S.evolutionStock=old;}}],
                      ['short legacy party',()=>normalizeSave({party:[0]}).party],
                  ]) {
                    try { invalid.push({label,value:fn()??null}); }
                    catch (error) { invalid.push({label,error:error.name}); }
                  }
                  const growth = {'1→50':upgradeCost(1,49),'50→70':upgradeCost(50,20)};
                  const expandedStage=legacyNormalLimit+1, addedEvent=eventQuests.length+1;
                  const rewardSamples={
                    normal:{first:expandedNormalReward(expandedStage,0,{}),repeat:expandedNormalReward(expandedStage,0,{normalFirstClears:{[expandedStage]:true}})},
                    event:{first:expandedEventReward(addedEvent,1,{}),repeat:expandedEventReward(addedEvent,1,{eventFirstClears:{[addedEvent]:true}})},
                    gather:gatherTiers.map(({label,unlock,ore,dust,gold})=>({label,unlock,ore,dust,gold}))
                  };
                  const sorted=sortUnits([...units],'rank');
                  return {before,first:{revision:first.revision,gem:first.gem,gold:first.gold,stage:first.stage},
                    recovery,invalid,growth,rewardSamples,sortCheck:sorted.every((u,i)=>!i||sorted[i-1].r>=u.r),
                    repeatProjection:[30,90].map(days=>({days,assumedStage1Wins:days,gem:days*normalRewards.gem,
                      gold:days*normalRewards.gold,summonsFromEarnedGem:Math.floor(days*normalRewards.gem/100)}))};
                }""")
                assert result["first"] == {"revision": 1, "gem": 3100, "gold": 1650, "stage": 2}, result
                page.reload()
                persisted = page.evaluate("""async()=>{if(!await saveReady) throw new Error('reload');return {gem:S.gem,gold:S.gold,stage:S.stage};}""")
                assert persisted == {"gem": 3100, "gold": 1650, "stage": 2}
                second = page.evaluate("""async()=>{
                  start(1,'normal'); await finish(true,{});
                  const record=await saveStore.read(activeSaveKey());
                  const {gem,gold,stage}=JSON.parse(record.payload);
                  return {revision:record.revision,gem,gold,stage};
                }""")
                assert second == {"revision": 2, "gem": 3200, "gold": 1800, "stage": 2}
                assert result["sortCheck"]
                assert result["recovery"]["markers"] == 1
                assert result["recovery"]["hpAfter"] - result["recovery"]["hpBefore"] == 275
                pity = page.evaluate("""async()=>{
                  go('gacha');
                  S.pity=99;
                  const initialGem=S.gem;
                  Math.random=()=>.999;
                  await pull(1);
                  const record=await saveStore.read(activeSaveKey());
                  const saved=JSON.parse(record.payload);
                  return {rank:units[saved.summon[0].id].r,cost:initialGem-saved.gem,pity:saved.pity,revision:record.revision};
                }""")
                assert pity == {"rank": 6, "cost": 100, "pity": 0, "revision": 3}, pity
                result["pityAt100"] = pity
                result.update(reloaded=persisted, separateStage1Replay=second)
                (HERE / "browser-results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
                browser.close()
        finally:
            server.shutdown()


if __name__ == "__main__":
    main()
