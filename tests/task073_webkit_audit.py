"""Short TASK-073 touch-equivalent regression on Linux WebKit."""
from pathlib import Path
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from playwright.sync_api import sync_playwright

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass

server = ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=Path(__file__).resolve().parents[1]))
Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as p:
 browser=p.webkit.launch()
 page=browser.new_page(viewport={'width':390,'height':844},has_touch=True,is_mobile=True)
 page.goto(f'http://127.0.0.1:{server.server_port}/')
 print(page.evaluate("""async () => {
  await saveReady;
  start(1,'normal'); B.hand=[0,1,2,3,4]; B.slots[0]=[0,1,0,2,3]; renderBattle();
  const forecast = document.querySelector('.field-forecast').innerHTML;
  function track(selector, onMove) {
   const nodes=[...document.querySelectorAll(selector)];
   const rects=nodes.map(node=>node.getBoundingClientRect());
   const send=(type,i)=>{
    const r=rects[i];
    nodes[i].dispatchEvent(new PointerEvent(type,{bubbles:true,cancelable:true,button:0,isPrimary:true,
     pointerType:'touch',pointerId:1,clientX:r.x+r.width/2,clientY:r.y+r.height/2}));
   };
   return onMove(send);
  }
  const assert=(condition,label)=>{if(!condition) throw Error(label)};
  track('[data-slot="0"] [data-placed]',send=>{
   send('pointerdown',0);send('pointermove',1);
   assert(B.slots[0].join()==='1,0,0,2,3','adjacent');
   send('pointermove',4);
   assert(B.slots[0].join()==='1,0,2,3,0','skip');
   send('pointermove',0);
   assert(B.slots[0].join()==='0,1,0,2,3','reverse');
   send('pointercancel',0);
   assert(document.querySelector('.field-forecast').innerHTML===forecast,'forecast');
  });
  B.hand=[0,0,2,3,4];renderBattle();
  track('[data-hand]',send=>{
   send('pointerdown',0);send('pointermove',1);send('pointermove',4);
   assert(drag.chaining && drag.indices.length===2 && B.hand.join()==='0,0,2,3,4','chain and hand');
   assert(document.querySelectorAll('.panel-drag').length===1,'one moving image');
   send('pointercancel',4);
   assert(!drag&&!document.querySelector('.panel-drag'),'cleanup');
  });
  assert(place([0,1],1)&&B.slots[1].join()==='0,0'&&B.hand.length===5,'placement count');
  assert(B.end-performance.now()>4700,'five seconds');
  return 'PASS Linux WebKit 390: touch-equivalent skip, reverse, forecast, chain lock, one overlay, placement and clock';
 }"""),flush=True)
 page.wait_for_function("(B?.turn===2 && B.end===0) || screen==='result'",timeout=7500)
 print('PASS actual five-second auto-resolution',flush=True)
 browser.close()
server.shutdown()
