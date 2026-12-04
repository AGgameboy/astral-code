"""Control: same click and frame checks with a static button and zero application code."""
import os
import argparse
from playwright.sync_api import TimeoutError, sync_playwright
from probe import SAMPLE


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--iterations', type=int, default=6)
    a=p.parse_args()
    with sync_playwright() as pw:
        for engine in ('webkit', 'chromium'):
            browser = (pw.webkit.launch(executable_path=os.getenv('ASTRAL_WEBKIT_EXECUTABLE'))
                       if engine == 'webkit' else pw.chromium.launch(executable_path='/usr/bin/chromium',
                                                                    args=['--no-sandbox']))
            for width in (390,320,768):
                for attempt in range(a.iterations):
                    with browser.new_context(viewport={'width':width,'height':844},is_mobile=True,has_touch=True) as ctx:
                        page=ctx.new_page()
                        page.set_content('<meta name="viewport" content="width=device-width,initial-scale=1"><button>Static</button>')
                        page.locator('button').evaluate("el=>el.addEventListener('click',()=>el.dataset.clicked='yes')")
                        button=page.get_by_role('button',name='Static')
                        result='click PASS'
                        try:
                            button.click(timeout=6500)
                            assert button.get_attribute('data-clicked')=='yes'
                        except TimeoutError as exc:
                            result='click TIMEOUT '+str(exc).splitlines()[-1].strip()
                        status=button.evaluate(SAMPLE)
                        boxes={tuple(s['box']) for s in status['wallSamples']}
                        print(engine,browser.version,width,attempt+1,result,'frames',status['frames'],
                              'distinct boxes',len(boxes),flush=True)
            browser.close()

if __name__=='__main__':
    main()
