from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
from functools import partial
from pathlib import Path
from playwright.sync_api import sync_playwright

class Handler(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(Path(__file__).resolve().parents[1])))
Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}'
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for width,height in [(320,568),(390,844)]:
        ctx=browser.new_context(viewport={'width':width,'height':height},is_mobile=True,has_touch=True,reduced_motion='reduce')
        page=ctx.new_page()
        page.on('dialog',lambda d:d.accept())
        errors=[]
        page.on('pageerror', lambda e:errors.append(str(e)))
        page.add_init_script("""if(!localStorage.astralSave)localStorage.astralSave=JSON.stringify({...{gem:3000,gold:1500,owned:{0:1,4:1,8:1,12:1},party:[0,4,8,12],levels:{0:7},pity:86,stage:45}})""")
        page.goto(url)
        page.evaluate('saveReady')
        page.evaluate("go('stage')")
        chapter=page.get_by_label('ノーマルの章')
        assert chapter.locator('option').count()==7
        chapter.select_option(index=1)
        assert page.locator('.quest').first.is_disabled()
        assert '初回 星石100' in page.locator('.quest').first.inner_text()
        chapter.select_option(index=0)
        page.locator('.quest').last.tap()
        page.evaluate("finish(true,{})")
        page.get_by_role('button',name='次のステージへ').tap()
        assert page.evaluate("B.n===46&&S.stage===46&&S.gem===3100&&S.gold===1650&&S.levels[0]===7&&S.pity===86")
        page.evaluate("Promise.all([finish(true,{}),finish(true,{})])")
        page.wait_for_selector('.result-victory')
        assert '初回星石' in page.locator('.result-rewards').inner_text()
        page.reload()
        page.evaluate('saveReady')
        assert page.evaluate("S.normalFirstClears[46]&&S.stage===47&&S.gem===3200&&S.gold===1870&&materialCount('dust')===1")
        other=ctx.new_page()
        other.on('dialog',lambda d:d.accept())
        other.goto(url)
        other.evaluate('saveReady')
        for p in (page,other):
            p.evaluate("start(47,'normal')")
            assert p.evaluate("B.waves.length===2")
            p.evaluate("finish(true,{})")
            p.wait_for_function("B.wave===1&&!B.intermission")
            assert p.evaluate("S.gem===3200")
        page.evaluate("()=>{window.pending=finish(true,{})}")
        other.evaluate("finish(true,{})")
        page.evaluate('window.pending')
        page.reload()
        page.evaluate('saveReady')
        assert page.evaluate("S.normalFirstClears[47]&&S.gem===3300&&S.gold===2090")
        assert page.evaluate("""async()=>{
            start(46,'normal');await finish(true,{});
            if(S.gem!==3300||S.gold!==2310)return false;
            start(48,'normal');await finish(false,{});
            start(48,'normal');go('stage');
            const set=IDBObjectStore.prototype.put;IDBObjectStore.prototype.put=function(){this.transaction.abort();};
            try{start(48,'normal');await finish(true,{})}finally{IDBObjectStore.prototype.put=set}
            return S.gem===3300&&S.stage===48&&!S.normalFirstClears[48];
        }""")
        assert page.evaluate("""async()=>{
            for(let n=48;n<=150;n++){
                start(n,'normal');
                if(B.n!==n)return false;
                while(B.wave+1<B.waves.length){await finish(true,{});nextRaidWave();}
                await finish(true,{});
                if(!S.normalFirstClears[n]||S.stage!==Math.min(150,n+1))return false;
            }
            return S.gem===13600&&Object.keys(S.normalFirstClears).length===105&&!canStart(151,'normal');
        }""")
        page.wait_for_selector('.result-victory')
        assert 'ノーマル最終面クリア' in page.locator('.result-card').inner_text()
        page.evaluate("go('stage')")
        assert page.locator('.quest').count()==20
        assert not errors,errors
        print(width,'PASS chapter selector, old save, 105 first wins, rewards, duplicate, failed save, repeat, and all 150 stages reachable')
