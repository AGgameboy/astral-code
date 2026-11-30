"""Short, user-gesture audio and page-visibility checks for TASK-059."""
from functools import partial
from http.server import ThreadingHTTPServer
import json
from pathlib import Path
import sys
from threading import Thread

from playwright.sync_api import sync_playwright

from long_run_059_audit import INIT, Quiet

site,out=map(Path,sys.argv[1:3])
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=site))
Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}'
results=[]
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for version in ('057s','058'):
        for reduced in (False,True):
            ctx=browser.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,
                                    reduced_motion='reduce' if reduced else 'no-preference')
            ctx.add_init_script(INIT)
            page=ctx.new_page()
            page.goto(url+f'/playtest-{version}/')
            page.evaluate("""async()=>{
              await saveReady;
              return commitSave({...S,owned:{...S.owned,3:1},evolutionForms:{3:1}});
            }""")
            page.locator('.home-settings').tap()
            page.locator('#close-settings').tap()
            page.wait_for_timeout(750)
            page.evaluate("go('units');detail(3)")
            page.locator('.unit-detail-profile img.portrait').evaluate('image=>image.decode()')
            page.wait_for_timeout(750)
            before=page.evaluate('task059()')
            cover=ctx.new_page()
            cover.bring_to_front()
            page.wait_for_timeout(850)
            real=page.evaluate('document.hidden')
            if not real:
                page.evaluate("""()=>{
                  Object.defineProperty(document,'hidden',{configurable:true,get:()=>true});
                  document.dispatchEvent(new Event('visibilitychange'));
                }""")
                page.wait_for_timeout(750)
            hidden=page.evaluate('task059()')
            cover.close()
            page.bring_to_front()
            if not real:
                page.evaluate("""()=>{
                  delete document.hidden;
                  document.dispatchEvent(new Event('visibilitychange'));
                }""")
            page.wait_for_timeout(750)
            resumed=page.evaluate('task059()')
            page.evaluate("go('home')")
            page.wait_for_timeout(750)
            after=page.evaluate('task059()')
            results.append({'version':version,'reduced':reduced,'realBackgroundVisibility':real,
                            'before':before,'hidden':hidden,'resumed':resumed,'after':after})
            ctx.close()
    browser.close()
out.write_text(json.dumps(results,indent=2)+'\n')
print('Captured audio activation, visibility transitions and screen exit for four conditions')
