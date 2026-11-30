"""Verify the existing preview switches on an isolated loopback origin."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import sys
from threading import Thread

from playwright.sync_api import Error, sync_playwright


ROOT=Path(__file__).resolve().parents[1]
engine=sys.argv[1] if len(sys.argv)>1 else 'chromium'
widths=((390,844),(768,1024))
bosses={1:'valgas',7:'orba',13:'zephyra',19:'kaguro',25:'neva'}


class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if 'previewOffline=1' in self.path:
            self.close_connection=True
            return
        super().do_GET()

    def log_message(self,*args):
        pass


server=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=ROOT))
Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}/'
active='orbaField=1&zephyraField=1&raidFieldBatch=1'
with sync_playwright() as p:
    browser=(p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
             if engine=='chromium' else p.webkit.launch())
    results=[]
    for width,height in widths:
        page=browser.new_page(viewport={'width':width,'height':height},has_touch=True,is_mobile=True)
        page.goto(url+'?'+active+'&raidDelivery=eager')
        page.wait_for_function("navigator.serviceWorker.controller?.scriptURL.endsWith(VERSION)",timeout=60000)
        assert page.evaluate("navigator.serviceWorker.ready.then(reg=>reg.scope)")==url
        for stage,boss in bosses.items():
            page.evaluate("async stage=>{await saveReady;S.stage=45;start(stage,'raid')}",stage)
            page.locator(f'.orba-field-ready[data-field="{boss}"]').wait_for()
            assert page.locator('#clock').inner_text()=='5.00'
        page.locator('[data-hand="0"]').tap()
        page.locator('[data-slot="0"]').tap()
        assert page.evaluate('B.slots[0].length===1&&B.end>performance.now()')
        for selector in ('[data-enemy-info]','[data-unit-info]'):
            card=page.locator(selector).first
            card.dispatch_event('pointerdown',{'isPrimary':True,'button':0,'pointerId':73,'pointerType':'touch'})
            page.locator('#unit-info[open]').wait_for()
            page.locator('#unit-info').evaluate('dialog=>dialog.close()')
            page.wait_for_function('!B.paused')
        assert page.evaluate("async()=>commitSave({...S,gem:3333})")
        page.context.set_offline(True)
        offline_error=None
        try:
            page.reload()
            assert page.evaluate("async()=>{await saveReady;return S.gem}")==3333
        except Error as error:
            if engine!='webkit':
                raise
            offline_error=str(error).splitlines()[0]
        finally:
            page.context.set_offline(False)
        page.goto(url+'?previewOffline=1')
        assert page.evaluate("async()=>{await saveReady;return S.gem}")==3333
        page.goto(url+'?raidDelivery=eager')
        page.evaluate("async()=>{await saveReady;S.stage=45;start(1,'raid')}")
        page.locator('.raid-vanguard > img').wait_for()
        assert page.locator('.orba-field-layers').count()==0
        assert page.evaluate("localStorage.getItem('astralRaidDelivery')")=='eager'
        results.append({'viewport':[width,height],'fiveBosses':list(bosses.values()),
                        'timerStarted':True,'scopeIsolated':True,'eagerRecovery':True,
                        'enemyAndAllyLongPress':True,'offlineSaveReload':offline_error is None,
                        'browserOfflineError':offline_error,'workerFallbackOnConnectionDrop':True})
        page.close()
    browser.close()
out=ROOT/'art-direction/reviews/task-057q'/f'preview-{engine}.json'
out.write_text(json.dumps(results,indent=2)+'\n')
print('PASS',engine,'five boss switches, touch, worker scope, return to original')
