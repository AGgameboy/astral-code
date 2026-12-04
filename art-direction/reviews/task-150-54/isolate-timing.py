"""Cold WPE control with SW blocked and a bounded test-server image delay."""
import argparse
from functools import partial
from http.server import ThreadingHTTPServer
import json
import os
from pathlib import Path
from threading import Thread
import time

from playwright.sync_api import sync_playwright
from diagnose import GROUPS, INIT, INSPECT, WAIT, Quiet, compare, shot


class DelayedImages(Quiet):
    def do_GET(self):
        if '/art/' in self.path and self.path.endswith('.webp'):
            time.sleep(0.3)
        super().do_GET()


def sample(browser, url, n, attempt, out):
    prefix=f'{n}-{attempt}'
    with browser.new_context(viewport={'width':390,'height':844},device_scale_factor=1,
                             service_workers='block',reduced_motion='reduce') as context:
        context.add_init_script(INIT)
        page=context.new_page()
        page.goto(url+'?growthTrial=both&raidTrial=both',wait_until='domcontentloaded')
        assert page.evaluate('async()=>await saveReady')
        page.evaluate("""async n=>{
          go('stage');questMode='raid';await trialStart(n,'raid');
          B.wave=B.waves.length-1;loadWave();renderBattle();
        }""",n)
        initial=page.evaluate(INSPECT,GROUPS)
        a=shot(page,out/f'{prefix}-initial.jpg')
        decoded=page.evaluate(WAIT,GROUPS)
        after=page.evaluate(INSPECT,GROUPS)
        b=shot(page,out/f'{prefix}-decode-only.jpg')
        page.evaluate("()=>new Promise(r=>setTimeout(r,650))")
        c=shot(page,out/f'{prefix}-settled.jpg')
        settled=page.evaluate(INSPECT,GROUPS)
        hidden=page.add_style_tag(content='.enemy-art img,.hand img,.battle-team img {visibility:hidden!important}')
        negative=shot(page,None)
        hidden.evaluate('el=>el.remove()')
        return dict(boss=n,attempt=attempt,initial=initial,decode=decoded,after=after,settled=settled,
                    pixels=[compare(x,negative,i['images']) for x,i in ((a,initial),(b,after),(c,settled))])


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('root',type=Path)
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    with ThreadingHTTPServer(('127.0.0.1',0),partial(DelayedImages,directory=args.root)) as server,sync_playwright() as pw:
        Thread(target=server.serve_forever,daemon=True).start()
        browser=pw.webkit.launch(executable_path=os.environ['ASTRAL_WEBKIT_EXECUTABLE'])
        url=f'http://127.0.0.1:{server.server_port}/trial-137/'
        with (args.out/'cases.jsonl').open('w') as file:
            for n in (12,18):
                for attempt in (1,2,3):
                    print(json.dumps(sample(browser,url,n,attempt,args.out),ensure_ascii=False),file=file,flush=True)
        browser.close()


if __name__=='__main__':
    main()
