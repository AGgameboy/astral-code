"""Serve the real archive bytes and test an independent cache update on loopback."""
import json
import sys
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import urlsplit
from zipfile import ZipFile
from mimetypes import guess_type

from playwright.sync_api import sync_playwright

HERE=Path(__file__).resolve().parent


def run(archive):
    with ZipFile(archive) as packed:
        entries=set(packed.namelist())
        state={'revision':138,'requests':[]}

        class Serve(BaseHTTPRequestHandler):
            def log_message(self,*_): pass

            def do_GET(self):
                name=urlsplit(self.path).path.lstrip('/')
                if name.endswith('/'):
                    name+='index.html'
                if name not in entries:
                    self.send_error(404)
                    return
                data=packed.read(name)
                if name.endswith(('sw.js','index.html')):state['requests'].append((self.path,state['revision']))
                if state['revision']==139 and name.rsplit('/',1)[-1] in ('index.html','sw.js'):
                    data=data.replace(b'0.1.138-test',b'0.1.139-test').replace(b'v0138-test',b'v0139-test')
                self.send_response(200)
                self.send_header('Content-Type',guess_type(name)[0] or 'application/octet-stream')
                self.send_header('Content-Length',str(len(data)))
                self.send_header('Cache-Control','no-store')
                self.end_headers()
                try:
                    self.wfile.write(data)
                except (BrokenPipeError,ConnectionResetError):
                    pass

        with ThreadingHTTPServer(('127.0.0.1',0),Serve) as server:
            Thread(target=server.serve_forever,daemon=True).start()
            url=f'http://127.0.0.1:{server.server_port}/trial-137/'
            with sync_playwright() as p:
                browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
                context=browser.new_context()
                page=context.new_page()
                failures=[]
                page.on('response',lambda r:failures.append(r.url) if r.status>=400 and '/trial-137/' in r.url else None)
                page.goto(url)
                assert page.evaluate("async()=>await saveReady")
                page.wait_for_function("!!navigator.serviceWorker.controller",timeout=45000)
                assert page.evaluate("""async()=>{
                  await caches.open('astral-v0132-test');
                  await caches.open('unrelated-fixture');
                  localStorage.setItem('astralSave','untouched');
                  return await commitSave({...S,gold:1888});
                }""")
                context.set_offline(True)
                page.reload(wait_until='domcontentloaded')
                assert page.evaluate("async()=>await saveReady && VERSION==='0.1.138-test' && S.gold===1888")
                context.set_offline(False)
                state['revision']=139
                page.reload(wait_until='domcontentloaded')
                assert page.evaluate("async()=>await saveReady && VERSION==='0.1.139-test'")
                page.evaluate("async()=>{await (await navigator.serviceWorker.ready).update()}")
                snapshot=page.evaluate("""async()=>{
                  for(let i=0;i<300;i++){
                    const keys=await caches.keys();
                    if(keys.includes('astral-137-v0139-test') && !keys.includes('astral-137-v0138-test')){
                      const shell=await caches.match(new URL('index.html',location.href),{cacheName:'astral-137-v0139-test'});
                      if(shell && (await shell.text()).includes('0.1.139-test'))return keys;
                    }
                    await new Promise(resolve=>setTimeout(resolve,100));
                  }
                  return null;
                }""")
                assert snapshot,(snapshot,state['requests'])
                context.set_offline(True)
                page=context.new_page()
                page.goto(url,wait_until='domcontentloaded')
                actual=page.evaluate("""async()=>{
                  const keys=await caches.keys(), registration=await navigator.serviceWorker.ready;
                  await saveReady;
                  return {version:VERSION,gold:S.gold,keys,scope:registration.scope,
                    controller:navigator.serviceWorker.controller?.scriptURL,
                    neighbor:localStorage.getItem('astralSave')};
                }""")
                assert actual['version']=='0.1.139-test' and actual['gold']==1888 and actual['neighbor']=='untouched' and (
                    actual['scope'].endswith('/trial-137/') and 'astral-v0132-test' in actual['keys'] and
                    'unrelated-fixture' in actual['keys']),(actual,snapshot,state['requests'])
                assert not failures, failures
                browser.close()
            server.shutdown()
    (HERE/'update.json').write_text(json.dumps(dict(archiveOfflineBoot=True,syntheticUpdateOfflineBoot=True,
        versionAfter='0.1.139-test fixture',oldTrialCacheRemoved=True,neighborCachesPreserved=True,
        saveAndNeighborKeyPreserved=True,missingRelativeRequests=failures),indent=2)+'\n')


if __name__=='__main__':run(Path(sys.argv[1]))
