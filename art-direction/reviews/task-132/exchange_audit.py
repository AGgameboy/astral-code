"""Check summons and an explicitly test-only exchange target in isolated storage."""
import json
from functools import partial
from http.server import ThreadingHTTPServer
from threading import Thread

from playwright.sync_api import sync_playwright

from profile import HERE, ROOT, Quiet


def main():
    with ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=ROOT)) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        url = f"http://127.0.0.1:{server.server_port}/"
        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
            context = browser.new_context(service_workers="block")
            a = context.new_page()
            a.goto(url)
            a.on("dialog", lambda d: d.accept())
            initial = a.evaluate("""async()=>{
              if (!await saveReady) throw Error('storage');
              go('gacha');
              if (summonExchangeIds.size || !main.textContent.includes('所持 0 Pt')) throw Error('default');
              Math.random=()=>0;
              await pull(10);
              const id=summonPools.get(6)[0].id;
              const result={id,points:S.summonPoints,owned:S.owned[id],gem:S.gem,first:S.summon.filter(x=>x.first).length};
              await openAllSummons();await finishSummon();
              Math.random=()=>.99;
              await pull(1);
              result.afterLowerRank=S.summonPoints;
              await openAllSummons();await finishSummon();
              return result;
            }""")
            assert initial == {"id":3,"points":90,"owned":10,"gem":2000,"first":1,"afterLowerRank":90}, initial

            assert a.evaluate("""async()=>{
              await commitSave({...S,summonPoints:300});
              await exchangeSummonUnit(3);
              return S.summonPoints===300 && S.owned[3]===10;
            }""")
            b = context.new_page()
            b.on("dialog", lambda d: d.accept())
            b.goto(url)
            for page in (a,b):
                assert page.evaluate("""async()=>{
                  if (!await saveReady) return false;
                  summonExchangeIds.add(7);summonExchangeIds.add(0);
                  go('gacha');
                  return !summonExchangeTarget(0) && main.querySelector('select[name=target]').value==='7';
                }""")
            a.get_by_role("button", name="交換内容を確認").click()
            a.wait_for_function("S.summonPoints===150 && S.owned[7]===1 && S.evolutionForms[7]===0")
            assert b.evaluate("""async()=>{
              await exchangeSummonUnit(7);
              const saved=JSON.parse((await saveStore.read(activeSaveKey())).payload);
              return saved.summonPoints===150 && saved.owned[7]===1;
            }""")
            final = a.evaluate("""async()=>{
              await Promise.all([exchangeSummonUnit(7),exchangeSummonUnit(7)]);
              await exchangeSummonUnit(7);
              return {points:S.summonPoints,units:S.owned[7],revision:saveRevision};
            }""")
            assert final["points"] == 0 and final["units"] == 2
            a.reload()
            assert a.evaluate("async()=>await saveReady && S.summonPoints===0 && S.owned[7]===2")
            assert a.evaluate("async()=>await commitSave({...S,summonPoints:150})")
            b.reload()
            for page in (a,b):
                assert page.evaluate("""async()=>{
                  if (!await saveReady || S.summonPoints!==150) return false;
                  summonExchangeIds.add(7);go('gacha');return true;
                }""")
            when = a.evaluate("Date.now()+800")
            for page in (a,b):
                page.evaluate("""when=>{window.exchangeDone=false;setTimeout(async()=>{
                  await exchangeSummonUnit(7);window.exchangeDone=true;
                },Math.max(0,when-Date.now()));}""",when)
            for page in (a,b):
                page.wait_for_function("exchangeDone")
            a.reload()
            assert a.evaluate("async()=>await saveReady && S.summonPoints===0 && S.owned[7]===3")
            assert a.evaluate("""async()=>{
              go('gacha'); summonExchangeIds.add(7);
              await commitSave({...S,summonPoints:150});
              const original=saveStore.write;
              saveStore.write=async()=>null;
              const revision=saveRevision;
              try{await exchangeSummonUnit(7);}finally{saveStore.write=original;}
              return S.summonPoints===150 && S.owned[7]===3 && saveRevision===revision;
            }""")
            assert a.evaluate("""async()=>{
              testMode=true;screen='home';syncSave();
              if(!await saveReady)return false;
              go('gacha');Math.random=()=>0;await pull(1);
              const main=JSON.parse((await saveStore.read('astralSave')).payload);
              const test=JSON.parse((await saveStore.read('astralSave.test')).payload);
              return main.summonPoints===150 && test.summonPoints===150 &&
                main.owned[3]+1===test.owned[3] && !main.summon;
            }""")
            invalid = browser.new_page(service_workers="block")
            invalid.goto(url)
            raw = invalid.evaluate("""async()=>{
              if(!await saveReady)throw Error('storage');
              const payload=JSON.stringify({...fresh(),summonPoints:-1});
              localStorage.setItem('astralSave',payload);return payload;
            }""")
            invalid.reload()
            assert invalid.evaluate("""async raw=>!(await saveReady) && !(await commitSave(fresh())) &&
              localStorage.getItem('astralSave')===raw && (await saveStore.read('astralSave'))===null""",raw)
            browser.close()
        server.shutdown()
    (HERE / "exchange-results.json").write_text(json.dumps({
        "initial":initial,"unapprovedTargetRefused":True,"testOnlyTarget":7,
        "staleTabRejected":True,"parallelExchangeCommittedOnce":True,"doubleClickAndInsufficientRejected":True,"final":final,
        "reloadPreserved":True,"corruptPointsPreserved":True,"failedWriteUnchanged":True,"developerIsolatedAndNoPointsAwarded":True,
    }, indent=2)+"\n")


if __name__ == "__main__":
    main()
