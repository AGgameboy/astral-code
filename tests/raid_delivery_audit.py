"""TASK-056I isolated service-worker delivery benchmark. Never served by the game."""
from collections import Counter
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import re
from time import perf_counter
from threading import Thread
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright


root = Path(__file__).resolve().parents[1]
game = (root/'index.html').read_text()
worker = (root/'sw.js').read_text()
slugs = re.search(r"\['orba','zephyra'.*?'kaguro'\]", worker)[0].strip('[]').replace("'", '').split(',')
bosses = dict(zip(slugs, [[f'trial-{slug}'+(f'-{i}' if i>1 else '')+'.webp'
                           for i in range(1,8)] for slug in slugs], strict=True))
bosses['orba'] += sorted(p.name for p in (root/'art/raids').glob('field-orba-*.webp'))
bosses['valgas'] = ['valgas.webp','valgas-phase-2.webp','valgas-phase-3.webp',
                     'hatchling.webp','armoured-beast.webp','gate-guardian.webp']
definition = game.split('const trialRaidBosses = [',1)[1].split('];',1)[0]
assert len(bosses)==1+len(re.findall(r'\bid:\d+',definition))==12
deferred = {f'/art/raids/{name}' for names in bosses.values() for name in names}

lazy = worker.replace(
    'const assetUrls = new Set(assets);',
    'const deferred = new Set('+json.dumps(sorted(deferred))+');\n'
    'const assetUrls = new Set(assets.filter(url => !deferred.has(new URL(url).pathname)));'
).replace('[shell, ...assets]', '[shell, ...assetUrls]').replace(
    re.search(r"'astral-v\d+-test'",worker)[0], "'astral-v9991-test'"
)
lazy += """
let quotaFailure = false;
const inflight = new Map();
async function fetchAsset(path) {
  const url = new URL(path, self.registration.scope).href;
  const cache = await caches.open(cacheName);
  const cached = await cache.match(url);
  if (cached) return cached;
  if (!inflight.has(url)) {
    const request = (async () => {
      const response = await fetch(url, {cache:'no-store'});
      if (response.ok) {
        try {
          if (quotaFailure) throw new DOMException('injected write failure','QuotaExceededError');
          await cache.put(url,response.clone());
        } catch (error) {
          if (error.name !== 'QuotaExceededError') throw error;
        }
      }
      return response;
    })().finally(() => inflight.delete(url));
    inflight.set(url, request);
  }
  return (await inflight.get(url)).clone();
}
self.addEventListener('fetch', event => {
  const {request} = event;
  const url = new URL(request.url);
  if (request.method==='GET' && url.origin===location.origin && deferred.has(url.pathname)) {
    event.respondWith(fetchAsset(url.pathname).catch(() => Response.error()));
  }
});
self.addEventListener('message', event => {
  if (event.data.type==='audit-quota') quotaFailure = event.data.fail;
  event.ports[0].postMessage(true);
});
"""


class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        path = urlsplit(self.path).path
        if path in deferred:
            requests[path] += 1
        if path == rejected:
            self.send_error(404)
        elif use_lazy and path == '/sw.js':
            self.send_response(200)
            self.send_header('Content-Type','application/javascript')
            self.end_headers()
            self.wfile.write(lazy.encode())
        else:
            try:
                super().do_GET()
            except (BrokenPipeError,ConnectionResetError):
                pass

    def log_message(self,*args):
        pass


use_lazy = False
rejected = None
requests = Counter()
server = ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=root))
Thread(target=server.serve_forever,daemon=True).start()
url = f'http://127.0.0.1:{server.server_port}'
snapshot = """async expected => {
  const name = expected || (await caches.keys()).find(n=>/^astral-v/.test(n));
  const cache = await caches.open(name);
  const keys = await cache.keys();
  const sizes = await Promise.all(keys.map(async key=>[
    new URL(key.url).pathname, (await (await cache.match(key)).arrayBuffer()).byteLength
  ]));
  return Object.fromEntries(sizes);
}"""
load = """async names => {
  const start = performance.now();
  const results = await Promise.all(names.map(async name => {
    try {
      const response = await fetch('/art/raids/'+name,{cache:'no-store'});
      return response.ok ? (await response.arrayBuffer()).byteLength : 0;
    } catch {return 0;}
  }));
  return {ms:Math.round(performance.now()-start), count:results.filter(Boolean).length};
}"""
quota = """fail => new Promise(resolve => {
  const channel = new MessageChannel();
  channel.port1.onmessage = resolve;
  navigator.serviceWorker.controller.postMessage({type:'audit-quota',fail},[channel.port2]);
})"""


def state(page, name=None):
    files = page.evaluate(snapshot,name)
    return {'bytes':sum(files.values()),'assets':len(files),
            'raid_bytes':sum(files.get(p,0) for p in deferred)}


def measure(page,names,expected):
    previous = requests.copy()
    result = page.evaluate(load,names)
    assert result['count']==expected, result
    result['raid_requests'] = sum((requests-previous).values())
    result['raid_response_bytes'] = sum(
        count*(root/path.lstrip('/')).stat().st_size
        for path,count in (requests-previous).items() if path!=rejected
    )
    return result


metrics = {}
with sync_playwright() as runner:
    browser = runner.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for use_lazy in (False,True):
        context = browser.new_context()
        page = context.new_page()
        started = perf_counter()
        page.goto(url)
        page.wait_for_function('navigator.serviceWorker.controller')
        ready_ms = round((perf_counter()-started)*1000)
        result = {'install':state(page), 'controller_ready_ms':ready_ms}
        metrics['lazy' if use_lazy else 'eager'] = result
        assert bool(result['install']['raid_bytes']) != use_lazy
        orba = bosses['orba']
        first_wave = ['field-orba-bg-base.webp','field-orba-bg-depth-1.webp',
                      'field-orba-front-4.webp','trial-orba-4.webp']
        result['first_wave'] = measure(page,first_wave,len(first_wave))
        result['first_boss_bundle'] = measure(page,orba,len(orba))
        result['revisit'] = measure(page,orba,len(orba))
        assert result['revisit']['raid_requests']==0
        context.set_offline(True)
        measure(page,orba,len(orba))
        measure(page,bosses['zephyra'],0 if use_lazy else len(bosses['zephyra']))
        context.set_offline(False)
        if use_lazy:
            rejected = '/art/raids/'+bosses['zephyra'][0]
            measure(page,bosses['zephyra'],6)
            rejected = None
            assert measure(page,bosses['zephyra'],7)['raid_requests']==1
            page.evaluate(quota,True)
            name = bosses['kaguro'][0]
            measure(page,[name],1)
            context.set_offline(True)
            measure(page,[name],0)
            measure(page,orba,len(orba))
            context.set_offline(False)
            page.evaluate(quota,False)
            tab = context.new_page()
            tab.goto(url)
            tab.wait_for_function('navigator.serviceWorker.controller')
            # Initiate the same first request in both controlled tabs without waiting for either download.
            name = bosses['neva'][0]
            previous = requests['/art/raids/'+name]
            for client in (page,tab):
                client.evaluate("(name)=>{window.first = fetch('/art/raids/'+name,{cache:'no-store'}).then(r=>r.ok)}",name)
            assert all(client.evaluate('window.first') for client in (page,tab))
            assert requests['/art/raids/'+name]-previous==1
            for names in bosses.values():
                measure(page,names,len(names))
            result['optional_all'] = state(page)
            context.set_offline(True)
            for names in bosses.values():
                measure(page,names,len(names))
        context.close()
        # Measure the visible first layered wave in a fresh installation as well as raw payload timing.
        context = browser.new_context(viewport={'width':390,'height':844},is_mobile=True)
        page = context.new_page()
        page.goto(url+'/?orbaField=1')
        page.wait_for_function('navigator.serviceWorker.controller')
        page.evaluate("async()=>{await saveReady;S.stage=45}")
        previous_requests = requests.copy()
        started = perf_counter()
        page.evaluate("()=>start(7,'raid')")
        page.locator('.orba-field-ready[data-front="4"]').wait_for(state='visible')
        result['first_wave_visible'] = {
            'ms':round((perf_counter()-started)*1000),
            'raid_requests':sum((requests-previous_requests).values()),
        }
        assert page.locator('#clock').inner_text()=='5.00'
        context.close()

    use_lazy = False
    context = browser.new_context()
    page = context.new_page()
    page.goto(url)
    page.wait_for_function("navigator.serviceWorker.controller")
    previous = page.evaluate('navigator.serviceWorker.controller.scriptURL')
    old_cache = page.evaluate('caches.keys()')[0]
    use_lazy = True
    rejected = '/manifest.json'
    page.evaluate("""async () => {
      const registration = await navigator.serviceWorker.ready;
      const failed = new Promise(resolve => registration.addEventListener('updatefound', () => {
        const installing = registration.installing;
        installing.addEventListener('statechange', () => {if(installing.state==='redundant')resolve()});
      },{once:true}));
      await registration.update();
      await failed;
    }""")
    assert page.evaluate('navigator.serviceWorker.controller.scriptURL')==previous
    assert old_cache in page.evaluate('caches.keys()')
    measure(page,bosses['orba'],len(bosses['orba']))
    rejected = None
    page.evaluate('async()=> (await navigator.serviceWorker.ready).update().then(()=>true)')
    page.wait_for_function("(old)=>caches.keys().then(names=>names.length===1&&!names.includes(old))",arg=old_cache)
    installed = state(page,'astral-v9991-test')
    assert installed['raid_bytes']==0, {
        'state':installed, 'names':page.evaluate('caches.keys()'),
        'raid_files':[name for name in page.evaluate(snapshot,'astral-v9991-test') if name in deferred],
    }
    metrics['update'] = {'failed_install_old_cache_usable':True,'successful_install_old_cache_removed':True,
                         'old_downloaded_raid_assets_reused':False}
    context.close()
    browser.close()

metrics['inventory'] = {slug:{'files':len(names),'bytes':sum((root/'art/raids'/name).stat().st_size for name in names)}
                        for slug,names in bosses.items()}
metrics['lazy_checks'] = {'cold_offline':True,'404_retry':True,'injected_quota':True,'two_tabs_one_request':True,
                          'optional_all_offline':True}
out = root/'art-direction/reviews/task-056i/delivery-measurements.json'
out.write_text(json.dumps(metrics,indent=2)+'\n')
print(json.dumps(metrics,indent=2))
