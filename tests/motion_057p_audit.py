"""Chromium smoke and frame interval sample for the isolated 2.5D demo."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[1]
REVIEW = ROOT / 'art-direction/reviews/task-057p'


class Handler(SimpleHTTPRequestHandler):
    def log_message(self,*args):
        pass


server = ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=ROOT))
Thread(target=server.serve_forever,daemon=True).start()
url = f'http://127.0.0.1:{server.server_port}/art-direction/reviews/task-057p/motion.html'
results = []
with sync_playwright() as driver:
    browser = driver.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for width,height in ((320,568),(390,844),(768,1024)):
        page = browser.new_page(viewport={'width':width,'height':height},has_touch=True,is_mobile=True)
        errors = []
        page.on('pageerror',lambda error: errors.append(str(error)))
        page.goto(url)
        page.locator('#stage.active').wait_for()
        assert page.locator('.eye').evaluate("node=>getComputedStyle(node).animationName")=='blink'
        assert page.locator('.ring').evaluate("node=>getComputedStyle(node).animationName")=='orbit'
        page.locator('#summon').tap()
        assert page.locator('#status').inner_text()=='演出完了'
        page.locator('#input').evaluate("button=>button.style.cssText='position:fixed;top:240px;left:40vw;z-index:5'")
        page.locator('#input').tap()
        assert page.locator('#count').inner_text()=='1'
        assert page.locator('#flash').evaluate("node=>getComputedStyle(node).pointerEvents")=='none'
        data = page.evaluate("""async()=>{
          const result=[];
          let last=await new Promise(requestAnimationFrame);
          for(let i=0;i<180;i++){
            const now=await new Promise(requestAnimationFrame);
            result.push(now-last);last=now;
          }
          const ordered=[...result].sort((a,b)=>a-b);
          const urls=performance.getEntriesByType('resource').filter(entry=>entry.name.endsWith('/3-full.webp'));
          return {meanMs:result.reduce((a,b)=>a+b)/result.length,p95Ms:ordered[170],over32:result.filter(x=>x>32).length,
                  transferredSourceBytes:urls.reduce((a,b)=>a+b.transferSize,0)};
        }""")
        page.locator('#static').check()
        assert not page.locator('#stage.active').count()
        assert page.locator('#base').is_visible()
        page.locator('#static').uncheck()
        page.locator('#stage.active').wait_for()
        page.emulate_media(reduced_motion='reduce')
        page.locator('#stage.active').wait_for(state='detached')
        page.locator('#summon').tap()
        assert not page.locator('#flash.play').count()
        assert page.locator('#base').is_visible()
        page.emulate_media(reduced_motion='no-preference')
        page.locator('#stage.active').wait_for()
        page.evaluate("""()=>{
          const spacer=document.createElement('div');
          spacer.id='test-spacer';spacer.style.height='200vh';document.body.append(spacer);
          scrollTo(0,document.body.scrollHeight);
        }""")
        page.locator('#stage.active').wait_for(state='detached')
        page.evaluate("()=>{document.querySelector('#test-spacer').remove();scrollTo(0,0)}")
        page.locator('#stage.active').wait_for()
        page.evaluate("""()=>{
          Object.defineProperty(document,'hidden',{configurable:true,get:()=>true});
          document.dispatchEvent(new Event('visibilitychange'));
        }""")
        assert not page.locator('#stage.active').count()
        assert not errors, errors
        results.append({'width':width,'height':height,**data})
        page.close()
    failed=browser.new_page()
    failed.route('**/3-full.webp',lambda route: route.abort())
    failed.goto(url)
    assert not failed.locator('#stage.active').count()
    failed.locator('#input').click()
    assert failed.locator('#count').inner_text()=='1'
    browser.close()
(REVIEW/'motion-measurements.json').write_text(json.dumps(results,indent=2)+'\n')
print('PASS motion, regular and reduced summon, static/hidden fallback and touch at', [r['width'] for r in results])
