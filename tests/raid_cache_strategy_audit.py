"""Compare the installed cache with a test-only boss-bundle strategy."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import re
from threading import Thread
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright


root = Path(__file__).resolve().parents[1]
expected = len(list((root/'art/raids').glob('trial-*.webp')))
worker = (root/'sw.js').read_text()
lazy_worker = re.sub(r"^  .*trial-.*\n", '', worker, flags=re.M) + """
self.addEventListener('message', event => {
  if (event.data?.type !== 'audit-bundle') return;
  const urls = Array.from({length: 7}, (_, index) => new URL(
    'art/raids/trial-'+event.data.slug+(index ? '-'+(index+1) : '')+'.webp', self.registration.scope));
  event.waitUntil((async () => {
    const cache = await caches.open(cacheName);
    const results = await Promise.allSettled(urls.map(async url => {
      if (await cache.match(url.href)) return;
      const response = await fetch(url);
      if (!response.ok) throw Error('bundle image unavailable');
      await cache.put(url.href,response);
    }));
    event.ports[0].postMessage(results.filter(r=>r.status==='fulfilled').length);
  })());
});
self.addEventListener('fetch', event => {
  if (event.request.method !== 'GET' || !new URL(event.request.url).pathname.includes('/art/raids/trial-')) return;
  event.respondWith((async()=> (await (await caches.open(cacheName)).match(event.request)) || fetch(event.request))());
});
"""
lazy = False
reject_path = None


class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        path = urlsplit(self.path).path
        if path == reject_path:
            self.send_error(404)
        elif lazy and path == '/sw.js':
            self.send_response(200)
            self.send_header('Content-Type','application/javascript')
            self.end_headers()
            self.wfile.write(lazy_worker.encode())
        else:
            super().do_GET()

    def log_message(self, *args):
        pass


snapshot = """async()=>{
 const name=(await caches.keys()).find(name=>name.startsWith('astral-v'));
 const cache=await caches.open(name);
 const keys=(await cache.keys()).filter(k=>k.url.includes('/art/raids/trial-'));
 const lengths=await Promise.all(keys.map(async key=>(await (await cache.match(key)).arrayBuffer()).byteLength));
 return {assets:keys.length,bytes:lengths.reduce((a,b)=>a+b,0)};
}"""
bundle = """slug=>new Promise(resolve=>{
 const port=new MessageChannel();
 port.port1.onmessage=event=>resolve(event.data);
 navigator.serviceWorker.controller.postMessage({type:'audit-bundle',slug},[port.port2]);
})"""
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=root))
Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}'
metrics={}
with sync_playwright() as runner:
    browser=runner.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for lazy in (False,True):
        context=browser.new_context()
        page=context.new_page()
        page.goto(url)
        page.wait_for_function("navigator.serviceWorker.controller")
        initial=page.evaluate(snapshot)
        assert initial['assets']==(0 if lazy else expected)
        key='lazy' if lazy else 'eager'
        metrics[key]={'install':initial}
        if lazy:
            reject_path='/art/raids/trial-orba-2.webp'
            assert page.evaluate(bundle,'orba')==6
            page.evaluate("async()=>{await saveReady;S.stage=5;start(7,'raid');await finish(true,{});nextRaidWave();B.enemy=1;awakenRaid();renderBattle()}")
            page.locator('.raid-art-fallback').wait_for(state='visible')
            assert '画像を読み込めません' in page.locator('.raid-art-fallback').inner_text()
            reject_path=None
            assert page.evaluate(bundle,'orba')==7
            metrics[key]['after_orba']=page.evaluate(snapshot)
            assert metrics[key]['after_orba']['assets']==7
        context.set_offline(True)
        assert page.evaluate("""async()=>{
          const okay=async path=>{try{return (await fetch(path,{cache:'no-store'})).ok}catch{return false}};
          return [await okay('/art/raids/trial-orba.webp'),await okay('/art/raids/trial-zephyra.webp')];
        }""") == [True,not lazy]
        context.close()
print(json.dumps(metrics,indent=2))
(root/'art-direction/reviews/task-056e/cache-measurements.json').write_text(json.dumps(metrics,indent=2)+'\n')
