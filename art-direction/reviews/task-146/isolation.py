from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright
from tempfile import TemporaryDirectory

import sys
site=Path(sys.argv[1]).resolve()
with TemporaryDirectory() as temp:
    root=Path(temp)
    (root/'trial-137').symlink_to(site/'trial-137',target_is_directory=True)
    (root/'index.html').write_text('<title>Existing site fixture</title>')
    (root/'sw.js').write_text("""
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
self.addEventListener('fetch',e=>{
  if(e.request.mode==='navigate' && new URL(e.request.url).pathname.startsWith('/trial-137/'))
    e.respondWith(new Response('<title>Captured by existing worker</title>',{headers:{'Content-Type':'text/html'}}));
});""")
    with ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=root)) as existing, ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=site)) as trial, sync_playwright() as p:
        for server in (existing,trial):
            Thread(target=server.serve_forever,daemon=True).start()
        old=f'http://127.0.0.1:{existing.server_port}'
        new=f'http://127.0.0.1:{trial.server_port}/trial-137/'
        browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
        context=browser.new_context()
        a=context.new_page()
        a.goto(old)
        a.evaluate("""async()=>{await navigator.serviceWorker.register('/sw.js'); await navigator.serviceWorker.ready;
            localStorage.setItem('release-fixture','old');
            await (await caches.open('release-fixture')).put('/index.html',new Response('old'));}""")
        a.wait_for_function('navigator.serviceWorker.controller')
        a.goto(old+'/trial-137/')
        assert a.title()=='Captured by existing worker'
        a.goto(old)
        b=context.new_page()
        b.goto(new)
        assert b.evaluate("""async()=>{let reg=await navigator.serviceWorker.ready; await saveReady;
            return VERSION==='0.1.145-test' && reg.scope===location.href && localStorage.getItem('release-fixture')===null &&
            (await caches.keys()).every(k=>k.startsWith('astral-137-v')) &&
            (await indexedDB.databases()).some(db=>db.name==='astral-137-saves');}""")
        assert a.evaluate("""async()=>localStorage.getItem('release-fixture')==='old' &&
           (await caches.keys()).join()==='release-fixture' &&
           await (await caches.match('/index.html')).text()==='old' &&
           navigator.serviceWorker.controller?.scriptURL===location.origin+'/sw.js'""")
        b.wait_for_function('navigator.serviceWorker.controller')
        context.set_offline(True)
        b.reload()
        assert b.evaluate("async()=>await saveReady && VERSION==='0.1.145-test'")
        print('PASS: same-origin fixture captures navigation; separate origin has its own worker/storage and offline reload; existing fixture unchanged')
        browser.close()
