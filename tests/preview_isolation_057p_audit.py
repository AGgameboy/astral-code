"""Dry-run the deploy allowlist and prove local origin separation in Chromium."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
import json
from pathlib import Path
import subprocess
import tarfile
from tempfile import TemporaryDirectory
from threading import Thread

from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[1]
BASE = 'c9c3f5fcc583c41c66f85812aebdfc931ecea80c'
RUNTIME = ['index.html','ui.css','sw.js','audio.js','battle-effects.js','portrait-motion.js',
           'roster-expansion.js','save-store.js','raid-assets.js','manifest.json',
           'icon-192.png','icon-512.png']
paths = subprocess.check_output(['git','ls-tree','-r','--name-only',BASE,'art'],cwd=ROOT,text=True).splitlines()
selected = RUNTIME+[name for name in paths if Path(name).suffix in ('.webp','.png','.jpg','.jpeg','.svg')]
archive = subprocess.check_output(['git','archive',BASE,*selected],cwd=ROOT)


class Handler(SimpleHTTPRequestHandler):
    def log_message(self,*args):
        pass


def serve(directory):
    server = ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=directory))
    Thread(target=server.serve_forever,daemon=True).start()
    return server,f'http://127.0.0.1:{server.server_port}/'


with TemporaryDirectory() as directory:
    with tarfile.open(fileobj=BytesIO(archive)) as bundle:
        assert {entry.name for entry in bundle if entry.isfile()}==set(selected)
        bundle.extractall(directory,filter='data')
    baseline_server,baseline=serve(directory)
    preview_server,preview=serve(directory)
    with sync_playwright() as driver:
        browser=driver.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
        context=browser.new_context()
        a,b=context.new_page(),context.new_page()
        for page,host in ((a,baseline),(b,preview)):
            page.goto(host)
            page.wait_for_function("navigator.serviceWorker.controller?.scriptURL.endsWith(VERSION)",timeout=60000)
            assert page.evaluate("navigator.serviceWorker.ready.then(reg=>reg.scope)")==host
        assert a.evaluate("async()=>{await saveReady;return commitSave({...S,gem:4141})}")
        a.evaluate("""async()=>{
          localStorage.setItem('test-origin-marker','baseline');
          await (await caches.open('audit-marker')).put('/marker',new Response('baseline'));
        }""")
        inspect="""async()=>{
          await saveReady;
          return [S.gem,JSON.parse((await saveStore.read(activeSaveKey()))?.payload ?? "null")?.gem ?? null,
            localStorage.getItem('test-origin-marker'),(await caches.keys()).includes('audit-marker')];
        }"""
        assert b.evaluate(inspect)==[3000,None,None,False]
        assert b.evaluate("async()=>commitSave({...S,gem:2727})")
        a.reload()
        b.reload()
        assert a.evaluate(inspect)==[4141,4141,'baseline',True]
        assert b.evaluate(inspect)==[2727,2727,None,False]
        context.set_offline(True)
        b.reload()
        assert b.evaluate(inspect)==[2727,2727,None,False]
        browser.close()
    baseline_server.shutdown()
    preview_server.shutdown()

output = ROOT/'art-direction/reviews/task-057p/isolation-results.json'
output.write_text(json.dumps({'baseCommit':BASE,'runtimeFiles':len(selected),'archiveBytes':len(archive),
    'previewCreated':False,'localChecks':['worker scopes','localStorage','IndexedDB','Cache Storage','offline reload']},
    indent=2)+'\n')
print('PASS deploy allowlist, origin-local save and cache isolation, offline preview reload')
