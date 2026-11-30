"""End-to-end checks for the opt-in raid delivery worker on an isolated HTTP origin."""
from collections import Counter
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import os
import re
from pathlib import Path
import subprocess
from threading import Thread
from time import perf_counter, sleep
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright


root = Path(__file__).resolve().parents[1]
version = re.search(r"const VERSION = '([^']+)'", (root/'index.html').read_text())[1]
eager_cache = 'astral-v'+version.replace('.','')
legacy = {filename:subprocess.check_output(['git','show','02004ee:'+filename],cwd=root)
          for filename in ('index.html','sw.js')}
manifest = json.loads((root/'raid-assets.js').read_text().split(' = ',1)[1].rstrip().rstrip(';'))
assert len(manifest)==142
requests = Counter()
failure = None
use_legacy = False
shaped = False


class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        path = urlsplit(self.path).path
        if path.startswith('/art/raids/'):
            requests[path] += 1
        if path == failure:
            self.send_error(404)
            return
        key = 'index.html' if path in ('/','/index.html') else path.lstrip('/')
        if use_legacy and key in legacy:
            body = legacy[key]
            self.send_response(200)
            self.send_header('Content-Type','text/html' if key=='index.html' else 'application/javascript')
            self.send_header('Content-Length',str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        try:
            super().do_GET()
        except (BrokenPipeError,ConnectionResetError):
            pass

    def copyfile(self,source,outputfile):
        if not shaped or not urlsplit(self.path).path.startswith('/art/raids/'):
            return super().copyfile(source,outputfile)
        sleep(.045)
        while chunk := source.read(32768):
            outputfile.write(chunk)
            sleep(.018)

    def log_message(self,*args):
        pass


class AuditServer(ThreadingHTTPServer):
    request_queue_size = 128


server = AuditServer(('127.0.0.1',0),partial(Handler,directory=root))
Thread(target=server.serve_forever,daemon=True).start()
url = f'http://127.0.0.1:{server.server_port}'
lazy_path = '/?raidDelivery=lazy&raidFieldBatch=1'
sample = 'art/raids/trial-zephyra-4.webp'
cold = 'art/raids/field-valgas-front-6.webp'
other = 'art/raids/field-neva-front-6.webp'
old_damage = 'art/raids/trial-kaguro-6.webp'
next_front = '/art/raids/field-kaguro-front-5.webp'
fetch = "async path=>{try{return (await fetch(path,{cache:'no-store'})).ok}catch{return false}}"
initialize = "async()=>{await saveReady;S.stage=45;S.trialRaidProgress={3:6};start(24,'raid')}"
cached = """async ([cache,path]) => {
  const storage=await caches.open(cache);
  return !!(await storage.match(path));
}"""
manifest_size = {('/'+path):(root/path).stat().st_size for path in manifest}


def payload(previous):
    requested = requests-previous
    return sum(count*manifest_size.get(path,0) for path,count in requested.items())


def worker(page,lazy):
    page.wait_for_function(
        "([lazy,version])=>{const url=navigator.serviceWorker.controller?.scriptURL;return url?.includes(version) && url.includes('raidDelivery=lazy')===lazy}",
        arg=[lazy,version],timeout=90000)


def sample_start(browser,lazy):
    context=browser.new_context(viewport={'width':390,'height':844},is_mobile=True)
    page=context.new_page()
    initial=requests.copy()
    start=perf_counter()
    page.goto(url+(lazy_path if lazy else '/?raidFieldBatch=1'))
    worker(page,lazy)
    ready=round((perf_counter()-start)*1000)
    initial_bytes=payload(initial)
    before=requests.copy()
    start=perf_counter()
    page.evaluate(initialize)
    page.locator('.orba-field-ready[data-front="4"]').wait_for(state='visible')
    visible=round((perf_counter()-start)*1000)
    assert page.locator('#clock').inner_text()=='5.00'
    first_bytes=payload(before)
    if lazy:
        for _ in range(100):
            if page.evaluate(cached,[eager_cache+'-lazy',next_front]):
                break
            sleep(.1)
        else:
            raise AssertionError('next wave was not cached')
        assert requests[next_front]-before[next_front]==1, dict(requests-before)
    before=requests.copy()
    page.evaluate(initialize)
    page.locator('.orba-field-ready[data-front="4"]').wait_for(state='visible')
    assert payload(before)==0
    context.close()
    return {'controlMs':ready,'firstWaveMs':visible,'initialRaidBytes':initial_bytes,
            'firstWaveAndStartedPrefetchBytes':first_bytes,'revisitRaidBytes':0}


result = {}
with sync_playwright() as runner:
    browser = runner.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    shaped = True
    result['shaping'] = {'initialDelayMsPerRaidResponse':45,'chunkBytes':32768,'pauseMsPerChunk':18,
                         'notes':'Parallel requests each receive the same shaping; not a total link limit.'}
    result['samples'] = {mode:[sample_start(browser,mode=='lazy') for _ in range(3)] for mode in ('eager','lazy')}
    print('PASS shaped startup and next-wave prefetch, six runs',flush=True)
    shaped = False

    context=browser.new_context()
    page=context.new_page()
    page.goto(url+lazy_path)
    worker(page,True)
    cache=eager_cache+'-lazy'
    failure='/'+cold
    assert not page.evaluate(fetch,cold)
    assert not page.evaluate(cached,[cache,cold])
    failure=None
    assert page.evaluate(fetch,cold)
    context.set_offline(True)
    assert page.evaluate(fetch,cold) and not page.evaluate(fetch,other)
    context.set_offline(False)

    print('PASS 404 retry and partial offline',flush=True)
    client=context.new_cdp_session(page)
    usage=page.evaluate('navigator.storage.estimate().then(result=>result.usage)')
    assert usage>0
    client.send('Storage.overrideQuotaForOrigin',{'origin':url,'quotaSize':int(usage)})
    assert page.evaluate(fetch,other)
    assert not page.evaluate(cached,[cache,other])
    client.send('Storage.overrideQuotaForOrigin',{'origin':url})

    print('PASS quota preserves the online image',flush=True)
    tab=context.new_page()
    tab.goto(url)
    worker(tab,True)
    shaped=True
    previous=requests['/'+other]
    for item in (page,tab):
        item.evaluate("(name)=>{window.loaded=fetch(name,{cache:'no-store'}).then(response=>response.ok)}",other)
    assert all(item.evaluate('window.loaded') for item in (page,tab))
    assert requests['/'+other]-previous==1
    shaped=False

    page.evaluate("showGameSettings(false)")
    page.locator('#raid-download-all').click()
    page.wait_for_function("document.querySelector('#raid-download-status').textContent.includes('142 / 142')",timeout=45000)
    context.set_offline(True)
    page.reload()
    worker(page,True)
    page.evaluate(initialize)
    page.locator('.orba-field-ready[data-front="4"]').wait_for(state='visible')
    assert page.evaluate(fetch,other)
    context.set_offline(False)
    page.evaluate("go('home');showGameSettings(false)")
    page.locator('#raid-use-eager').click()
    worker(page,False)
    assert page.evaluate(cached,[eager_cache,other])
    context.close()

    print('PASS concurrent request, all download, offline battle and rollback',flush=True)
    use_legacy=True
    context=browser.new_context()
    page=context.new_page()
    page.add_init_script("""if (!localStorage.astralSave) localStorage.astralSave=JSON.stringify({
      stage:45,gem:2345,gold:5432,owned:{0:2,4:1},party:[0,4],levels:{0:12},pity:53
    });""")
    page.goto(url)
    page.wait_for_function("navigator.serviceWorker.controller?.scriptURL.includes('0.1.56-test')")
    projection="async()=>{await saveReady;return [S.stage,S.gem,S.gold,S.owned,S.party,S.levels,S.pity]}"
    previous_save=page.evaluate(projection)
    assert previous_save[:3]==[45,2345,5432]
    use_legacy=False
    failure='/raid-assets.js'
    with page.expect_console_message(predicate=lambda message:'Service worker registration failed' in message.text):
        page.goto(url+lazy_path)
    assert '0.1.56-test' in page.evaluate('navigator.serviceWorker.controller.scriptURL')
    assert page.evaluate(cached,['astral-v0156-test',sample])
    context.set_offline(True)
    page.reload()
    assert page.evaluate(projection)==previous_save
    context.set_offline(False)

    failure=None
    page.goto(url+lazy_path)
    worker(page,True)
    assert page.evaluate(projection)==previous_save
    before=requests.copy()
    assert page.evaluate(fetch,sample)
    assert payload(before)==0
    assert page.evaluate(cached,[cache,sample])
    # Corrupt a different entry in the inactive old cache; the manifest must force a network repair.
    page.evaluate("""async path=>(await caches.open('astral-v0156-test')).put(path,new Response('damaged'))""",old_damage)
    before=requests.copy()
    assert page.evaluate(fetch,old_damage)
    assert requests['/'+old_damage]-before['/'+old_damage]==1
    assert page.evaluate(cached,[cache,old_damage])
    assert 'astral-v0156-test' in page.evaluate('caches.keys()')
    context.close()
    browser.close()

result['checks']=['404 retry','partial offline','actual Chromium quota override','two-tab single request',
                 'download all and offline battle','return to eager','failed update retains old offline shell',
                 'legacy save projection unchanged','verified old image reused','damaged old image refetched']
out=Path(os.environ.get('ASTRAL_DELIVERY_REPORT',root/'art-direction/reviews/task-056k/delivery-measurements.json'))
out.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
