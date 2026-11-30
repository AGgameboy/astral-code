"""Validate a legacy save through the old cached shell and IndexedDB migration."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import subprocess
import tempfile
from threading import Thread

from playwright.sync_api import sync_playwright


root = Path(__file__).resolve().parents[1]
fixture = {
    'gem': 2300, 'gold': 6200, 'pity': 73, 'stage': 52, 'raidCleared': 3, 'eventCleared': 9,
    'owned': {'0': 2, '7': 1, '12': 1, '36': 1}, 'levels': {'0': 13, '7': 61, '36': 22},
    'party': [0, 7, 36, 12, None], 'summon': [{'id': 7, 'first': True, 'opened': False}],
    'materials': {'0': 21, 'dust': 8}, 'evolutionStock': {'e0': 3, 'p58': 1},
    'evolutionForms': {'7': 1}, 'lastGatherReceipt': 'legacy-gather', 'lastEvolutionReceipt': 'legacy-win',
    'normalFirstClears': {'46': True}, 'eventFirstClears': {'7': True}, 'trialRaidFirstClears': {'7': True},
    'trialRaidProgress': {'1': 1}, 'eventPoints': 6,
}
current = False


class Handler(SimpleHTTPRequestHandler):
    def translate_path(self, path):
        relative = Path(super().translate_path(path)).relative_to(root)
        return str((root if current else legacy) / relative)

    def send_head(self):
        if "If-Modified-Since" in self.headers:
            del self.headers["If-Modified-Since"]
        return super().send_head()

    def log_message(self, *args):
        pass


with tempfile.TemporaryDirectory() as folder:
    legacy = Path(folder)
    # Only the old executable shell differs. Immutable, unchanged artwork is shared.
    for name in ('art', 'icon-192.png', 'icon-512.png', 'manifest.json', 'audio.js', 'battle-effects.js',
                 'portrait-motion.js', 'roster-expansion.js'):
        (legacy / name).symlink_to(root / name)
    for name in ('index.html', 'sw.js', 'ui.css'):
        (legacy / name).write_bytes(subprocess.check_output(['git','show',f'6f3ce2a:{name}'], cwd=root))
    server = ThreadingHTTPServer(('127.0.0.1',0), partial(Handler, directory=root))
    Thread(target=server.serve_forever,daemon=True).start()
    url = f'http://127.0.0.1:{server.server_port}'
    with sync_playwright() as runner:
        for width,height in ((320,568),(390,844)):
            current = False
            with tempfile.TemporaryDirectory() as profile:
                options = {'executable_path':'/usr/bin/chromium','args':['--no-sandbox'],
                           'viewport':{'width':width,'height':height},'has_touch':True,'is_mobile':True}
                context = runner.chromium.launch_persistent_context(profile,**options)
                old = context.pages[0]
                old.goto(url)
                old.evaluate('(value)=>localStorage.setItem("astralSave",JSON.stringify(value))',fixture)
                old.reload()
                old.wait_for_function("navigator.serviceWorker.controller?.scriptURL.endsWith('0.1.47-test')")
                assert old.evaluate('S') == fixture
                context.set_offline(True)
                old.reload()
                assert old.evaluate('VERSION') == '0.1.47-test'
                assert old.evaluate('S') == fixture
                context.set_offline(False)
                current = True
                a,b = context.new_page(),context.new_page()
                for page in (a,b):
                    page.on('dialog',lambda d:d.accept())
                    page.goto(url)
                    assert page.evaluate('saveReady')
                    assert page.evaluate('S') == fixture
                # Start both operations without waiting for either page's result.
                a.evaluate('()=>{window.pending=save()}')
                b.evaluate('save()')
                a.evaluate('window.pending')
                record = a.evaluate("saveStore.read('astralSave')")
                assert record['revision'] == 1 and json.loads(record['payload']) == fixture
                a.reload()
                assert a.evaluate('saveReady')
                a.evaluate("""async()=>{
                  const put=IDBObjectStore.prototype.put;
                  IDBObjectStore.prototype.put=function(){this.transaction.abort()};
                  try{await withSaveLock(()=>commitSave({...S,gold:S.gold+50}))}
                  finally{IDBObjectStore.prototype.put=put}
                }""")
                assert a.evaluate('S') == fixture
                assert a.evaluate("saveStore.read('astralSave').then(record=>record.revision)") == 1
                a.evaluate("""async()=>{
                  const set=Storage.prototype.setItem;
                  Storage.prototype.setItem=()=>{throw new DOMException('test','QuotaExceededError')};
                  try{await withSaveLock(()=>commitSave({...S,gold:S.gold+1}))}
                  finally{Storage.prototype.setItem=set}
                }""")
                old.evaluate("S.gold=1;save()")
                a.wait_for_function("navigator.serviceWorker.controller?.scriptURL.endsWith(VERSION)")
                a.wait_for_function("caches.keys().then(keys=>!keys.includes('astral-v0147-test'))")
                a.reload()
                assert a.evaluate('saveReady')
                assert a.evaluate('S') == (fixture | {'gold':6201})
                # A DB read failure must block writes even with a valid mirror.
                b.add_init_script("""IDBObjectStore.prototype.get=function(){throw Error('read failed')};""")
                b.reload()
                assert b.evaluate('saveReady') is False
                b.evaluate('save()')
                assert a.evaluate("saveStore.read('astralSave').then(record=>record.revision)") == 2
                context.close()
                context = runner.chromium.launch_persistent_context(profile,**options)
                reopened = context.pages[0]
                reopened.goto(url)
                assert reopened.evaluate('saveReady')
                assert reopened.evaluate('S') == (fixture | {'gold':6201})
                context.close()
            print(width,'PASS all legacy fields, migration race, aborted write, read error, old mirror, cache and restart',flush=True)
