"""Audit the shipped summon UI and save flow with locally served Chromium.

Run: python tests/summon_audit.py  (requires Playwright and Chromium).
"""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright


class QuietServer(SimpleHTTPRequestHandler):
    def log_message(self, *_args):
        pass


def audit():
    root = Path(__file__).resolve().parents[1]
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietServer, directory=root))
    Thread(target=server.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as playwright:
            chromium = Path("/usr/bin/chromium")
            options = {"executable_path": str(chromium)} if chromium.exists() else {}
            browser = playwright.chromium.launch(**options)
            for width, height in ((320, 568), (390, 844)):
                page = browser.new_page(viewport={"width": width, "height": height}, has_touch=True, is_mobile=True)
                page.goto(f"http://127.0.0.1:{server.server_port}")
                page.evaluate('saveReady')
                # TASK-049 locks the probability table. Changes require explicit AG approval.
                assert page.evaluate("summonRates.map(({rank,rate})=>[rank,rate])") == [
                    [6, .1], [5, 12], [4, 35], [3, 52.9],
                ]
                assert page.evaluate(
                    "[0,.000999,.001,.120999,.121,.470999,.471,.999999].map(drawRank)"
                ) == [6, 6, 5, 5, 4, 4, 3, 3]
                assert page.evaluate("""() => {
                  const results = [6,5,4,3].map(rank => [rank,0]);
                  const counts = new Map(results);
                  for (let step=0; step<1000; step++) {
                    const rank=drawRank((step+.5)/1000);
                    counts.set(rank,counts.get(rank)+1);
                  }
                  return [...counts.values()];
                }""") == [1, 120, 350, 529]
                expected_pool_size = page.evaluate("""() => {
                  const materials = new Set([36,38,45,48,58]);
                  for (const [rank,size] of [[3,12],[4,15],[5,14],[6,14]]) {
                    const actual = summonPools.get(rank).map(unit=>unit.id);
                    const expected = units.filter(unit=>unit.r===rank && !materials.has(unit.id)).map(unit=>unit.id);
                    if (actual.length!==size || JSON.stringify(actual)!==JSON.stringify(expected)) return 0;
                  }
                  return units.filter(unit=>!materials.has(unit.id)).length;
                }""")
                assert expected_pool_size == 55
                page.evaluate("go('gacha')")
                for label in ("★6 0.1%", "★5 12%", "★4 35%", "★3 52.9%", "天井まで 100 回"):
                    assert label in page.locator("main").inner_text()
                page.get_by_role("button", name="排出一覧").tap()
                headings = page.locator(".summon-pool h3").all_inner_texts()
                assert [" ".join(label.split()) for label in headings] == [
                    "★6 0.1%", "★5 12%", "★4 35%", "★3 52.9%",
                ]
                assert page.locator(".summon-pool button").count() == expected_pool_size
                result = page.evaluate("""async () => {
                  const runs=[];
                  for (const [pity,roll,count] of [[98,.999,1],[99,.999,1],[35,0,1],[98,.999,10]]) {
                    go('gacha');
                    S.pity=pity; S.gem=3000;
                    Math.random=()=>roll;
                    await pull(count);
                    runs.push([S.gem,S.pity,S.summon.map(row=>units[row.id].r)]);
                    await openAllSummons(); await finishSummon();
                  }
                  return runs;
                }""")
                assert result == [
                    [2900, 99, [3]], [2900, 0, [6]], [2900, 0, [6]],
                    [2000, 8, [3, 6, 3, 3, 3, 3, 3, 3, 3, 3]],
                ]
                assert page.evaluate("[fresh().gem,normalRewards.gem,eventRewards.gem,legacyNormalLimit,eventQuests.length]") == [
                    3000, 100, 150, 45, 6,
                ]
                assert page.evaluate("""() => {
                  const save = localStorage.getItem(activeSaveKey());
                  return !JSON.parse(save).summon && JSON.parse(save).pity===8;
                }""")
                page.reload()
                page.evaluate('saveReady')
                assert page.evaluate("""() => {
                  const before = S.gem;
                  return before===2000 && S.pity===8 && !S.summon;
                }""")
                print(f"{width}px PASS: rank boundaries, visible rates, inventory, currency, pity and saved batch")
                page.close()
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    audit()
