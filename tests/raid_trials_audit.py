from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright


class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


server = ThreadingHTTPServer(('127.0.0.1', 0), partial(Handler, directory=Path(__file__).resolve().parents[1]))
Thread(target=server.serve_forever, daemon=True).start()
url = f'http://127.0.0.1:{server.server_port}'
with sync_playwright() as runner:
    browser = runner.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
    for width,height in [(320,568),(390,844)]:
        context = browser.new_context(viewport={'width':width,'height':height}, has_touch=True, is_mobile=True, reduced_motion='reduce')
        page = context.new_page()
        page.on('dialog', lambda dialog: dialog.accept())
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.add_init_script("""if (!localStorage.astralSave) localStorage.astralSave=JSON.stringify({
          gem:3000,gold:1500,owned:{0:1,4:1,8:1,12:1},party:[0,4,8,12],levels:{0:7},pity:86,
          stage:45,raidCleared:6});""")
        page.goto(url)
        page.evaluate('saveReady')
        page.evaluate("go('stage');selectQuestMode('raid')")
        assert page.get_by_label('降臨ボス').locator('option').count() == 12
        assert page.locator('.quest:enabled').count() == 6
        page.get_by_label('降臨ボス').select_option(index=1)
        assert page.locator('.quest:enabled').count() == 1
        assert page.locator('.quest').first.locator('img[src$="trial-orba.webp"]').count() == 1
        page.locator('.quest').first.tap()
        assert page.evaluate("""async()=>{
          B.hp=321;B.skillUsedAt[0]=1;await finish(true,{});
          if(S.gem!==3000||!B.intermission)return false;
          nextRaidWave();
          if(B.hp!==321||B.skillUsedAt[0]!==1)return false;
          B.enemy=Math.floor(B.emax*.4);awakenRaid();
          B.turn++;
          return B.awakened&&barrierActive()&&againstBarrier(100,[2])===100&&B.barrierBroken;
        }""")
        page.evaluate("finish(false,{})")
        assert page.evaluate("S.gem===3000&&!S.trialRaidProgress")
        assert page.evaluate("""async()=>{
          const counts=[2,3,3,4,5,5];
          for(let n=1;n<=72;n++){
            start(n,'raid');
            if(B.n!==n||B.waves.length!==counts[(n-1)%6])return false;
            const gems=S.gem,gold=S.gold;
            while(B.wave+1<B.waves.length){
              await finish(true,{});
              if(S.gem!==gems||S.gold!==gold||!B.intermission)return false;
              nextRaidWave();
            }
            await Promise.all([finish(true,{}),finish(true,{})]);
            if(S.gem!==gems+(n>6?150:0)||n>6&&!S.trialRaidFirstClears[n])return false;
          }
          return S.gem===12900&&S.gold===36480&&Object.keys(S.trialRaidFirstClears).length===66&&
            Object.values(S.trialRaidProgress).every(n=>n===6)&&S.raidCleared===6&&S.pity===86;
        }""")
        page.reload()
        page.evaluate('saveReady')
        assert page.evaluate("""async()=>{
          const before=S.gold, gems=S.gem;
          start(7,'raid');await finish(true,{});go('stage');
          start(7,'raid');await finish(true,{});nextRaidWave();
          const write=IDBObjectStore.prototype.put;IDBObjectStore.prototype.put=function(){this.transaction.abort();};
          try{await finish(true,{})}finally{IDBObjectStore.prototype.put=write}
          return S.gold===before&&S.gem===gems;
        }""")
        other = context.new_page()
        other.on('dialog', lambda dialog: dialog.accept())
        other.goto(url)
        other.evaluate('saveReady')
        for tab in (page,other):
            tab.evaluate("async()=>{start(7,'raid');await finish(true,{});nextRaidWave()}")
        page.evaluate("()=>{window.pending=finish(true,{})}")
        other.evaluate("finish(true,{})")
        page.evaluate('window.pending')
        page.reload()
        page.evaluate('saveReady')
        assert page.evaluate("S.gold===36760 && S.gem===12900 && S.levels[0]===7")
        assert not errors,errors
        print(width,'PASS all 72 definitions and clears, placeholder, phase and carryover, first/repeat, quota and stale tab',flush=True)
        context.close()
