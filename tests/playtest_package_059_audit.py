"""Exercise the prepared package beside both existing releases on loopback."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
import json
from pathlib import Path
import sys
from threading import Thread
from urllib.parse import urlsplit

from PIL import Image, ImageOps
from playwright.sync_api import sync_playwright

site, report = map(Path,sys.argv[1:3])
engine = sys.argv[3] if len(sys.argv)>3 else 'chromium'
version = sys.argv[4] if len(sys.argv)>4 else '058'
release = f'0.1.{int(version)}-test'
preview_path = f'/astral-code/playtest-{version}/'
blocked = set()

class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        path=urlsplit(self.path).path
        if path in blocked:
            self.send_error(503)
            return
        self.path=self.path.removeprefix('/astral-code')
        super().do_GET()

    def log_message(self,*args):
        pass

class Server(ThreadingHTTPServer):
    request_queue_size=128

server=Server(('127.0.0.1',0),partial(Handler,directory=site))
Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}/astral-code/'
old_url=base+'playtest-057s/'
new_url=base+f'playtest-{version}/'
results=[]

def ready(page,suffix):
    page.wait_for_function("(suffix)=>navigator.serviceWorker.controller?.scriptURL.endsWith(suffix)",arg=suffix,timeout=60000)

with sync_playwright() as p:
    browser=(p.webkit.launch() if engine=='webkit' else
             p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']))
    for width,height in ((320,568),(390,844),(768,1024)):
        context=browser.new_context(viewport={'width':width,'height':height},has_touch=True,is_mobile=True)
        root,old,new,rival=[context.new_page() for _ in range(4)]
        for page in (old,new,rival):
            page.on('dialog',lambda dialog:dialog.accept())
        root.goto(base)
        ready(root,'0.1.20')
        root.evaluate("""async()=>{
          S.gem=6123;save();
          await (await caches.open('astral-v0120')).put('/prod-marker',new Response('prod'));
          const db=await new Promise(ok=>{
            const r=indexedDB.open('astral-saves',1);
            r.onupgradeneeded=()=>r.result.createObjectStore('slots');r.onsuccess=()=>ok(r.result);
          });
          await new Promise(ok=>{
            const tx=db.transaction('slots','readwrite');
            tx.objectStore('slots').put({revision:19,payload:'prod'},'astralSave');tx.oncomplete=ok;
          });
          db.close();
        }""")
        production=root.evaluate("localStorage.getItem('astralSave')")
        old.goto(old_url)
        ready(old,'0.1.57-test')
        assert old.evaluate("""async()=>{await saveReady;
          const saved=await commitSave({...S,gem:4857,pity:26,stage:46,party:[0,4,8,12,20],
            owned:{...S.owned,20:1},summon:[{id:4,first:true,opened:false}]});
          await (await caches.open('astral-preview057s-v0157-test')).put('/old-marker',new Response('old'));
          return saved;
        }""")
        assert old.evaluate("saveStore.write('astral057sSave.player2',0,JSON.stringify({...fresh(),gem:9654})).then(Boolean)")
        second=old.evaluate("saveStore.read('astral057sSave.player2')")
        original=old.evaluate('saveStore.read(activeSaveKey())')
        mirror=old.evaluate("localStorage.getItem('astral057sSave')")
        sibling = None
        if version == '060':
            sibling = context.new_page()
            sibling.goto(base+'playtest-058/')
            ready(sibling,'0.1.58-test')
            assert sibling.evaluate("async()=>{await saveReady;return commitSave({...S,gem:3578})}")
            sibling_save = sibling.evaluate('saveStore.read(activeSaveKey())')
        for page in (new,rival):
            page.goto(new_url)
            ready(page,release)
            assert page.evaluate("async()=>{await saveReady;return S.gem===3000&&!S.summon}")
            assert page.evaluate("navigator.serviceWorker.ready.then(r=>r.scope)")==new_url
            page.locator('.home-settings').click()
            page.locator('#preview-import button').wait_for()
        for page in (new,rival):
            page.evaluate("()=>{window.copy=import057sSave()}")
        for page in (new,rival):
            page.evaluate('window.copy')
        new.reload()
        assert new.evaluate("""async()=>{await saveReady;return S.gem===4857&&S.pity===26&&S.stage===46&&
          S.party.length===5&&S.summon[0].first&&!S.summon[0].opened}""")
        assert new.evaluate("saveStore.read(activeSaveKey()).then(r=>r.revision)")==1
        assert new.evaluate("commitSave({...S,gem:4675})")
        new.locator('.home-settings').click()
        new.locator('#preview-import button').click()
        new.get_by_text('この試遊セーブ枠には既にデータがあります。').wait_for()
        assert new.evaluate('S.gem===4675')
        new.locator('#close-settings').click()
        new.locator('.player-picker').select_option('1')
        assert new.evaluate("async()=>{await saveReady;return player===1&&S.gem===3000}")
        new.locator('.home-settings').click()
        new.locator('#preview-import button').click()
        new.get_by_text('旧試遊セーブをこの試遊版にコピーしました。').wait_for()
        assert new.evaluate('player===1&&S.gem===9654')
        new.locator('#close-settings').click()
        new.locator('.player-picker').select_option('0')
        assert new.evaluate("async()=>{await saveReady;return player===0&&S.gem===4675}")

        blocked.add(preview_path+'raid-assets.js')
        with new.expect_console_message(predicate=lambda message:'Service worker registration failed' in message.text,timeout=60000):
            new.goto(new_url+'?raidDelivery=lazy')
        ready(new,release)
        assert new.evaluate("async()=>{await saveReady;return S.gem===4675}")
        blocked.clear()
        new.reload()
        ready(new,'raidDelivery=lazy')
        blocked.add(preview_path)
        new.reload()
        assert new.evaluate("async()=>{await saveReady;return S.gem===4675}")
        blocked.clear()
        new.goto(new_url+'?raidDelivery=eager')
        ready(new,release)
        if engine=='chromium':
            context.set_offline(True)
            new.reload()
            assert new.evaluate("async()=>{await saveReady;return S.gem===4675}")
            context.set_offline(False)

        old.reload()
        old.evaluate('saveReady')
        assert old.evaluate('saveStore.read(activeSaveKey())')==original
        assert old.evaluate("saveStore.read('astral057sSave.player2')")==second
        assert old.evaluate("localStorage.getItem('astral057sSave')")==mirror
        root.reload()
        assert root.evaluate("S.gem===6123&&VERSION==='0.1.20'")
        assert root.evaluate("localStorage.getItem('astralSave')")==production
        assert root.evaluate("""async()=>{
          const db=await new Promise(ok=>{const r=indexedDB.open('astral-saves');r.onsuccess=()=>ok(r.result)});
          const row=await new Promise(ok=>{
            const r=db.transaction('slots').objectStore('slots').get('astralSave');r.onsuccess=()=>ok(r.result);
          });
          db.close();
          return row.payload==='prod'&&
            (await (await caches.open('astral-v0120')).match('/prod-marker')).ok&&
            (await (await caches.open('astral-preview057s-v0157-test')).match('/old-marker')).ok;
        }""")
        if sibling:
            sibling.reload()
            sibling.evaluate('saveReady')
            assert sibling.evaluate('saveStore.read(activeSaveKey())') == sibling_save
            assert sibling.evaluate("caches.has('astral-preview058-v0158-test')")
        if engine=='chromium':
            captures=[]
            for page in (old,new):
                page.evaluate("start(1,'normal');B.slots[0]=[0,1,0,2];B.hand=[0,1,2,3,4];renderBattle()")
                image=Image.open(BytesIO(page.screenshot(animations='disabled'))).convert('RGB')
                captures.append(ImageOps.contain(image,(384,960)))
            frame=Image.new('RGB',(sum(i.width for i in captures),max(i.height for i in captures)),'#15131f')
            frame.paste(captures[0],(0,0))
            frame.paste(captures[1],(captures[0].width,0))
            frame.save(report/f'compare-{width}.jpg',quality=82,optimize=True)
        results.append({'width':width,'height':height,'atomicCopyRevision':1,'bothPlayerSlots':True,'noOverwrite':True,
                        'workerInterruptedAndRecovered':True,'serverFailureFallback':True,
                        'browserOfflineReload':engine=='chromium','oldSavesAndCachesIntact':True,'preserved058Sibling':bool(sibling)})
        context.close()
        print('PASS',engine,width,'copy, concurrent import, worker interruption, offline fallback and rollback',flush=True)
    browser.close()
(report/f'package-{engine}.json').write_text(json.dumps(results,indent=2)+'\n')
