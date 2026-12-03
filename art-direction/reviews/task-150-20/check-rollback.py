"""Use fixed trial files and disposable browser contexts to characterize rollback."""
import argparse
from hashlib import sha256
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright


class SwitchingSite(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=args[2].root, **kwargs)

    def end_headers(self):
        self.send_header('Cache-Control','no-store')
        super().end_headers()

    def log_message(self,*args):
        pass


def loaded(page,url):
    page.goto(url)
    assert page.evaluate('async()=>await saveReady')


def snapshot(page):
    return page.evaluate("""async()=>({record:await saveStore.read(activeSaveKey()),
                                       mirror:localStorage.getItem(activeSaveKey())})""")


def seed_newer(page):
    assert page.evaluate("""async()=>{
      const parties=[[0,4,8,12,null],[4,0,null,null,null],...[0,1,2].map(()=>Array(5).fill(null))];
      return await commitSave({...S,parties,selectedParty:1,party:parties[1]});
    }""")


def restore_context(page,saved):
    # A fixture-only reconstruction in a fresh browser context, never an in-place overwrite.
    assert page.evaluate("""async raw=>{const key=activeSaveKey();
      const r=await saveStore.write(key,0,raw);
      return r!==null&&r.payload===raw;}""",saved['record']['payload'])
    page.reload()
    assert page.evaluate("async()=>await saveReady && S.selectedParty===1 && S.parties[0][0]===0 && S.party[0]===4 && S.party[1]===0")
    assert snapshot(page)['record']['payload']==saved['record']['payload']


def schema(browser,server,url,older,newer):
    def page_for(root,context):
        server.root=root
        page=context.new_page()
        loaded(page,url)
        return page

    with browser.new_context(service_workers='block') as context:
        page=page_for(newer,context)
        seed_newer(page)
        original=snapshot(page)
        print('Backup payload SHA-256',sha256(original['record']['payload'].encode()).hexdigest(),flush=True)
        server.root=older
        page.reload()
        assert page.evaluate('async()=>await saveReady && typeof canDeployParty==="undefined" && S.party[0]===4 && S.party[1]===0')
        assert snapshot(page)==original
        server.root=newer
        page.reload()
        assert page.evaluate('async()=>await saveReady && S.selectedParty===1 && S.parties.length===5')
        assert snapshot(page)==original
        print('PASS old read-only visit and return preserve the entire save',flush=True)

        server.root=older
        page.reload()
        assert page.evaluate('async()=>await saveReady')
        button=lambda name:page.get_by_role('button',name=name,exact=True)
        button('召喚').click()
        button('1回 ◆100').click()
        page.wait_for_function('!saveBusy && Array.isArray(S.summon)')
        saved_summon=snapshot(page)
        server.root=newer
        page.reload()
        assert page.evaluate('async()=>await saveReady && S.selectedParty===1 && S.party[1]===0 && S.summon.length===1 && S.gem===2900')
        assert snapshot(page)==saved_summon
        print('PASS old summon write preserves PT data (this operation only)',flush=True)

        server.root=older
        page.reload()
        assert page.evaluate('async()=>await saveReady && typeof canDeployParty==="undefined"')
        button('編成').click()
        page.locator('.formation-slot button').nth(1).click()
        button('外す').click()
        page.wait_for_function('!saveBusy && S.party[1]===null')
        divergent=snapshot(page)
        assert page.evaluate('S.parties[S.selectedParty][1]===0')
        server.root=newer
        page.reload()
        page.get_by_role('heading',name='セーブを読み込めません').wait_for()
        assert page.evaluate('async()=>!(await saveReady) && saveBlocked && !(await commitSave(S))')
        assert snapshot(page)==divergent
        print('PASS old party edit creates divergence; newer blocks and preserves both stores',flush=True)

    with browser.new_context(service_workers='block') as restored:
        page=page_for(newer,restored)
        assert snapshot(page)['record'] is None
        restore_context(page,original)
        print('PASS intact pre-rollback snapshot restores all parties in a fresh context',flush=True)


def worker(browser,server,url,older,newer):
    with browser.new_context() as context:
        server.root=newer
        page=context.new_page()
        loaded(page,url)
        seed_newer(page)
        before=snapshot(page)
        page.wait_for_function('navigator.serviceWorker.controller !== null')
        assert page.evaluate("trialStart.toString().includes('canDeployParty')")
        server.root=older
        page.reload()
        assert page.evaluate('async()=>await saveReady')
        assert page.evaluate("""()=>typeof canDeployParty==='undefined' &&
                                    trialStart.toString().includes('canDeployParty')""")
        assert snapshot(page)==before
        print('PASS reproduced mixed old HTML and cached new trial.js on the same origin',flush=True)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('older',type=Path)
    parser.add_argument('newer',type=Path)
    parser.add_argument('--webkit',action='store_true')
    args=parser.parse_args()
    with ThreadingHTTPServer(('127.0.0.1',0),SwitchingSite) as server,sync_playwright() as p:
        Thread(target=server.serve_forever,daemon=True).start()
        browser=p.webkit.launch(executable_path=os.getenv('ASTRAL_WEBKIT_EXECUTABLE')) if args.webkit else p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
        url=f'http://127.0.0.1:{server.server_port}/trial-137/'
        print(browser.browser_type.name,browser.version,flush=True)
        schema(browser,server,url,args.older,args.newer)
        worker(browser,server,url,args.older,args.newer)
        browser.close()

if __name__=='__main__':
    main()
