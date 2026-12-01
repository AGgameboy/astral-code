from pathlib import Path
from sys import argv
from functools import partial
from threading import Thread
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass

server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=Path(argv[1])))
Thread(target=server.serve_forever,daemon=True).start()
root=f'http://127.0.0.1:{server.server_port}/'
previous, target = argv[2:] or ['060','064']
def runtime_version(path):
    return '0.1.81-test' if path == '079' else f'0.1.{int(path)}-test'

with sync_playwright() as p:
 for name in ('chromium','webkit'):
  browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']) if name=='chromium' else p.webkit.launch()
  ctx=browser.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True)
  old,new=ctx.new_page(),ctx.new_page()
  for page,version in ((old,previous),(new,target)):
   url=root+f'playtest-{version}/'
   page.goto(url)
   page.wait_for_function("url=>navigator.serviceWorker.controller?.scriptURL.startsWith(url+'sw.js?')",arg=url,timeout=45000)
   assert page.evaluate("navigator.serviceWorker.ready.then(r=>r.scope)")==url
   assert page.evaluate('VERSION')==runtime_version(version)
  assert old.evaluate("async()=>{await saveReady;return commitSave({...S,gem:4173,pity:19,stage:46})}")
  old_save=old.evaluate('saveStore.read(activeSaveKey())')
  new.locator('.home-settings').click()
  new.locator('#preview-import button').click()
  new.get_by_text('旧試遊セーブをこの試遊版にコピーしました。').wait_for()
  new.reload()
  assert new.evaluate("async()=>{await saveReady;return S.gem===4173&&S.pity===19&&S.stage===46}")
  new.locator('.home-settings').click()
  new.locator('#preview-import button').click()
  new.get_by_text('この試遊セーブ枠には既にデータがあります。').wait_for()
  new.locator('#close-settings').click()
  new.evaluate("start(1,'normal');B.slots[0]=[0,1,2,3,0];B.hand=[0,1,2,3,4];renderBattle()")
  assert new.evaluate("""()=>{
   const track = (selector, state, initial, next, reverse) => {
    const nodes=[...document.querySelectorAll(selector)];
    const bounds=nodes.map(node=>node.getBoundingClientRect());
    const forecast=document.querySelector('.field-forecast').innerHTML;
    const send=(type,index)=> {
     const rect=bounds[index];
     nodes[index].dispatchEvent(new PointerEvent(type,{bubbles:true,cancelable:true,pointerType:'touch',pointerId:9,isPrimary:true,button:0,clientX:rect.x+rect.width/2,clientY:rect.y+rect.height/2}));
    };
    send('pointerdown',0);send('pointermove',1);
    if(state().join()!==next) return false;
    send('pointermove',3);
    if(state().join()!==reverse) return false;
    send('pointermove',0);
    if(state().join()!==initial) return false;
    send('pointermove',3);send('pointercancel',3);
    if(state().join()!==initial) return false;
    if(document.querySelector('.field-forecast').innerHTML!==forecast) return false;
    send('pointerdown',0);send('pointermove',3);
    B.end=performance.now()-1;
    send('pointerup',3);B.end=0;
    return state().join()===initial;
   };
   return track('[data-slot="0"] [data-placed]',()=>B.slots[0],'0,1,2,3,0','1,0,2,3,0','1,2,3,0,0') &&
    track('[data-hand]',()=>B.hand,'0,1,2,3,4','1,0,2,3,4','1,2,3,0,4');
  }""")
  if target == '068':
   assert new.evaluate("""() => {
    B.hand=[0,0,2,3,4];renderBattle();
    const cards=[...document.querySelectorAll('[data-hand]')];
    const send=(type,i)=>{
     const r=cards[i].getBoundingClientRect();
     cards[i].dispatchEvent(new PointerEvent(type,{bubbles:true,cancelable:true,button:0,isPrimary:true,
      pointerId:11,pointerType:'touch',clientX:r.x+r.width/2,clientY:r.y+r.height/2}));
    };
    const integrated=getComputedStyle(cards[0].querySelector('img')).position==='absolute' &&
     getComputedStyle(cards[0]).borderTopWidth==='0px';
    send('pointerdown',0);send('pointermove',1);send('pointermove',4);send('pointermove',0);
    const locked=drag.chaining && drag.indices.length===2 && B.hand.join()==='0,0,2,3,4';
    send('pointercancel',0);
    B.hand=[0,1,2,3,4];renderBattle();
    cards.splice(0,5,...document.querySelectorAll('[data-hand]'));
    send('pointerdown',0);send('pointermove',1);
    const moved=B.hand.join()==='1,0,2,3,4' && cards[1].classList.contains('panel-held') &&
     cards[1].getAnimations().some(a=>a.effect.target===cards[1] && a.effect.getTiming().duration===95);
    send('pointercancel',1);
    return integrated && locked && moved;
   }""")
  new.goto(root+f'playtest-{previous}/')
  assert new.evaluate("async version=>{await saveReady;return VERSION===version&&S.gem===4173}",runtime_version(previous))
  assert old.evaluate('saveStore.read(activeSaveKey())')==old_save
  assert old.evaluate("async versions=>{const keys=await caches.keys();return versions.every(v=>keys.some(k=>k.startsWith('astral-preview'+v+'-v')))}",[previous,target])
  print('PASS',name,'version, scope, copy, no overwrite, old save/cache, restore, touch-pointer ordering',flush=True)
  browser.close()
server.shutdown()
