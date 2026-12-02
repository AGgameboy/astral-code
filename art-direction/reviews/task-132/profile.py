"""Compare battle lifecycle cleanup in disposable Chromium contexts."""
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


def main():
    with ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=ROOT)) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
            context = browser.new_context(viewport={"width":390,"height":844}, service_workers="block")
            page = context.new_page()
            page.goto(f"http://127.0.0.1:{server.server_port}/")
            assert page.evaluate("async()=>await saveReady")
            page.evaluate("""()=>{
              const pending=new Set(), schedule=window.setTimeout, cancel=window.clearTimeout;
              window.setTimeout=(fn,delay,...args)=>{
                if(delay!==620)return schedule(fn,delay,...args);
                const token=schedule((...values)=>{pending.delete(token);fn(...values)},delay,...args);
                pending.add(token);return token;
              };
              window.clearTimeout=token=>{pending.delete(token);return cancel(token)};
              window.pendingResultCount=()=>pending.size;
              effectControl.checked=false;
              go('stage');
            }""")
            cdp = context.new_cdp_session(page)
            cdp.send("Performance.enable")

            def sample():
                cdp.send("HeapProfiler.collectGarbage")
                metrics = cdp.send("Performance.getMetrics")["metrics"]
                return {"dom":cdp.send("Memory.getDOMCounters"),
                        "pendingResult":page.evaluate("pendingResultCount()"),
                        "metrics":{m["name"]:m["value"] for m in metrics
                                   if m["name"] in ("JSHeapUsedSize","LayoutCount","LayoutDuration")}}

            results = []
            for size in (30, 100):
                before = sample()
                active = page.evaluate("""async count=>{
                  let active=0;
                  for(let i=0;i<count;i++){
                    start(1,'normal');B.enemy=B.emax=10000;B.slots[0]=[0,0,6,6];
                    resolve();
                    active+=Number(Boolean(document.querySelector('.battle-effects')));
                    await finish(false,{damage:100,hit:80});
                    go('stage');
                  }
                  return {visualEffects:active,pendingResults:pendingResultCount(),
                          remainingCanvas:document.querySelectorAll('.battle-effects,.ghost-returning').length};
                }""", size)
                immediate = sample()
                page.wait_for_timeout(750)
                settled = sample()
                assert active["visualEffects"] == size and not active["remainingCanvas"]
                results.append({"size":size,"before":before,"immediate":immediate,"settled":settled,"active":active})
            if sys.argv[1] == "after":
                assert all(batch["active"]["pendingResults"] == 0 for batch in results)
                regression = page.evaluate("""async()=>{
                  start(1,'normal');B.hand=[0,0,2,3,4];B.hp=B.max-300;B.enemyTurns=2;renderBattle();
                  const send=(type,selector)=>{
                    const tile=document.querySelector(selector),r=tile.getBoundingClientRect();
                    tile.dispatchEvent(new PointerEvent(type,{bubbles:true,cancelable:true,button:0,
                      pointerId:5,isPrimary:true,pointerType:'touch',clientX:r.x+r.width/2,clientY:r.y+r.height/2}));
                  };
                  send('pointerdown','[data-hand="0"]');send('pointermove','[data-hand="1"]');
                  const held=drag.indices.length;
                  send('pointerup','[data-slot="0"]');
                  const remaining=B.end-performance.now();
                  const markers=document.querySelectorAll('[data-kind="通常攻撃"]').length;
                  const before=S.gem;
                  await Promise.all([finish(true,{}),finish(true,{})]);
                  const gain=S.gem-before;
                  return {held,remaining,markers,gain,pending:pendingResultCount()};
                }""")
                assert regression["held"] == 2 and 4800 <= regression["remaining"] <= 5000, regression
                assert regression["markers"] == 1 and regression["gain"] == 100 and regression["pending"] == 1
                page.locator('.result-screen').wait_for()
                page.locator('button', has_text='次のステージへ').click()
                assert page.evaluate("screen==='battle' && B.n===2 && pendingResultCount()===0")
                (HERE / "battle-regression.json").write_text(json.dumps(regression,indent=2)+"\n")
            browser.close()
        server.shutdown()
    (HERE / (sys.argv[1] + ".json")).write_text(json.dumps(results,indent=2)+"\n")


if __name__ == "__main__":
    main()
