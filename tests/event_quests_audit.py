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

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for width,height in [(320,568),(390,844)]:
        context = browser.new_context(viewport={'width':width,'height':height},has_touch=True,is_mobile=True,reduced_motion='reduce')
        page = context.new_page()
        page.on('dialog',lambda dialog: dialog.accept())
        errors = []
        page.on('pageerror',lambda error: errors.append(str(error)))
        page.add_init_script("""if (!localStorage.astralSave) localStorage.astralSave=JSON.stringify({
          gem:3000,gold:1500,owned:{0:1,4:1,8:1,12:1},party:[0,4,8,12],levels:{0:7},pity:86,
          stage:150,eventCleared:6});""")
        page.goto(url)
        page.evaluate('saveReady')
        page.evaluate("go('stage');selectQuestMode('event')")
        assert page.get_by_label('イベントのテーマ').locator('option').count() == 10
        assert '初回 星石150' in page.locator('.quest').first.inner_text()
        assert page.locator('.quest:enabled').count() == 1
        assert page.evaluate("""async()=>{
          for(let i=0;i<2;i++){start(6,'event');await finish(true,{});}
          return S.gem===3300 && S.gold===2100 && S.levels[0]===7 && S.pity===86;
        }""")
        assert page.evaluate("""async()=>{
          for(let n=7;n<=60;n++){
            start(n,'event');
            if(B.n!==n||B.mode!=='event')return false;
            const before=S.gem;
            while(B.wave+1<B.waves.length){
              await finish(true,{});
              if(S.gem!==before||!B.intermission)return false;
              nextRaidWave();
            }
            await Promise.all([finish(true,{}),finish(true,{})]);
            if(S.gem!==before+150||S.eventCleared!==n||!S.eventFirstClears[n])return false;
          }
          return S.gem===11400&&S.gold===23160&&S.eventPoints===108&&
            Object.keys(S.eventFirstClears).length===54&&!questFor(61,'event');
        }""")
        page.reload()
        page.evaluate('saveReady')
        assert page.evaluate("""async()=>{
          start(7,'event');await finish(false,{});
          start(7,'event');go('stage');
          if(S.eventPoints!==108)return false;
          start(7,'event');await finish(true,{});
          return S.gem===11400&&S.eventPoints===109&&S.gold===23500;
        }""")
        page.evaluate("async()=>{S.eventPoints=6;await save();go('stage');selectQuestMode('event')}")
        page.get_by_label('進化属性印').select_option(index=2)
        before = page.evaluate('materialCount(2)')
        other = context.new_page()
        other.on('dialog',lambda dialog: dialog.accept())
        other.goto(url)
        other.evaluate('saveReady')
        other.evaluate("go('stage');selectQuestMode('event');evolutionTarget.element=2")
        page.evaluate("""async()=>{
          const set=IDBObjectStore.prototype.put;
          IDBObjectStore.prototype.put=function(){this.transaction.abort();};
          try{await exchangeEventOre();}finally{IDBObjectStore.prototype.put=set;}
        }""")
        assert page.evaluate("S.eventPoints===6")
        page.evaluate("()=>{window.pending=Promise.all([exchangeEventOre(),exchangeEventOre()])}")
        other.evaluate('exchangeEventOre()')
        page.evaluate('window.pending')
        page.reload()
        page.evaluate('saveReady')
        assert page.evaluate("before=>S.eventPoints===0&&materialCount(2)===before+3&&S.stage===150",before)
        assert not errors,errors
        print(width,'PASS themes, legacy repeat, all 54 first clears, reward lock, restart and exchange',flush=True)
        context.close()
