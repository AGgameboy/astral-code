from pathlib import Path
from functools import partial
from threading import Thread
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from PIL import Image, ImageDraw
from sys import argv
from io import BytesIO
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
SPEC = Path(argv[1]).resolve()

class Quiet(SimpleHTTPRequestHandler):
 def copyfile(self, source, output):
  try:
   super().copyfile(source,output)
  except (BrokenPipeError,ConnectionResetError):
   pass
 def log_message(self,*args): pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=ROOT))
Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}/'
out=ROOT/'art-direction/reviews/task-084'
out.mkdir(parents=True,exist_ok=True)

with sync_playwright() as p:
 for engine in ('chromium','webkit'):
  browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']) if engine=='chromium' else p.webkit.launch()
  if engine=='chromium':
   spec=browser.new_page(viewport={'width':340,'height':240})
   for name in ('hold-v2','attack-layout-v2','special'):
    svg=(SPEC/f'{name}.svg').read_text()
    spec.set_content('<style>body{margin:0}svg{display:block;width:340px}</style>'+svg)
    spec.locator('svg').screenshot(path=str(SPEC/f'{name}.png'))
   spec.close()
  for width,height in (((320,568),(390,844),(768,1024)) if engine=='chromium' else ((390,844),)):
   page=browser.new_page(viewport={'width':width,'height':height},is_mobile=True,has_touch=True)
   page.goto(url)
   page.evaluate("""async()=>{await saveReady;start(1,'normal');B.hand=[0,0,0,0,0];renderBattle();
    window.sendTile=(type,index)=>{
      const card=document.querySelector(`[data-hand="${index}"]`);
      const r=card.getBoundingClientRect();
      card.dispatchEvent(new PointerEvent(type,{bubbles:true,cancelable:true,button:0,pointerId:10,
        isPrimary:true,pointerType:'touch',clientX:r.x+r.width/2,clientY:r.y+r.height/2}));
    };
   }""")
   page.locator('[data-hand="0"] img').evaluate('i=>i.decode()')
   normal=page.locator('.battle-board').screenshot()
   for n in range(1,6):
    page.evaluate("(n)=>{sendTile('pointerdown',0);if(n>1)sendTile('pointermove',n-1)}",n)
    result=page.evaluate("""()=>{const nodes=[...document.querySelectorAll('.panel-drag img')];
     const source=document.querySelector('[data-hand="0"]').getBoundingClientRect();
     return [drag.indices.length,nodes.length,
      [...document.querySelectorAll('[data-hand] img')].filter(i=>getComputedStyle(i).visibility==='hidden').length,
      nodes.every(i=>Math.abs(i.getBoundingClientRect().width-source.width)<.1&&Math.abs(i.getBoundingClientRect().height-source.height)<.1),
      nodes.every(i=>i.getBoundingClientRect().left>=-.1&&i.getBoundingClientRect().right<=innerWidth+.1), B.hand.join()];}""")
    assert result==[n,n,n,True,True,'0,0,0,0,0'], result
    if n > 1:
     assert page.evaluate("""() => {
      const nodes=[...document.querySelectorAll('.panel-drag img')];
      const first=nodes[0].getBoundingClientRect();
      return nodes.slice(1).every((node,i)=>{
       const r=node.getBoundingClientRect(), distance=5*(i+1);
       return Math.abs(Math.abs(r.x-first.x)-distance)<.1&&Math.abs(Math.abs(r.y-first.y)-distance)<.1;
      });
     }""")
     for x,y in ((1,1),(width-1,height-1)):
      assert page.evaluate("""([x,y])=>{
       document.dispatchEvent(new PointerEvent('pointermove',{pointerId:10,clientX:x,clientY:y}));
       return [...document.querySelectorAll('.panel-drag img')].every(node=>{
        const r=node.getBoundingClientRect();
        return r.left>=-.1&&r.top>=-.1&&r.right<=innerWidth+.1&&r.bottom<=innerHeight+.1;
       });
      }""",[x,y])

    page.evaluate("sendTile('pointercancel',0)")
    assert page.locator('.panel-drag').count()==0
   page.evaluate("B.hand=[4,6,6,1,4];renderBattle();sendTile('pointerdown',1);sendTile('pointermove',2)")
   page.evaluate("""()=>{const r=document.querySelector('[data-slot="2"]').getBoundingClientRect();
    document.dispatchEvent(new PointerEvent('pointermove',{pointerId:10,clientX:r.x+r.width/2,clientY:r.bottom-10}));
   }""")
   held=page.locator('.battle-board').screenshot()
   assert page.evaluate("""()=>{
    const target=document.querySelector('[data-slot="2"]');
    const r=target.getBoundingClientRect();
    const dispatch=type=>document.dispatchEvent(new PointerEvent(type,{pointerId:10,
      clientX:r.x+r.width/2,clientY:r.y+r.height/2}));
    dispatch('pointermove');
    if (!target.classList.contains('slot-drop-target')) return false;
    dispatch('pointerup');
    return !drag&&B.slots[2].join()==='6,6'&&B.slots.filter(a=>a.length).length===1;
   }""")
   page.evaluate("go('stage');start(1,'normal')")
   page.evaluate("""()=>{
    S.party=[...units.filter(u=>u.e===1).slice(0,3),...units.filter(u=>u.e===2).slice(0,2)].map(u=>u.id);
    B.slots[0]=[1,1,1];B.slots[1]=[2,2,2,2];B.slots[2]=[6,6];
    B.hp=1;B.enemy=10000;B.emax=10000;B.enemyTurns=99;renderBattle();
   }""")
   assert page.locator('[data-kind="通常攻撃"]').first.inner_text()=='◆'
   assert page.locator('[data-kind="強攻撃"]').first.inner_text()=='◆◆'
   assert page.locator('[data-kind="回復"]').first.inner_text()=='♥'
   geometry=page.evaluate("""()=>{
    const before=B.slots[0];const party=S.party;
    S.party=units.filter(u=>u.e===1).slice(0,5).map(u=>u.id);
    B.slots[0]=[1,1,6,6];renderBattle();
    const rect=(n)=>n.getBoundingClientRect();
    const layer=document.querySelector('.forecast-layer'), visual=rect(document.querySelector('.arena-visual'));
    const hp=rect(document.querySelector('.arena-enemy'));
    const cols=[...layer.children], slots=[...document.querySelectorAll('[data-slot]')];
    const hands=[...document.querySelectorAll('[data-hand]')], center=r=>r.left+r.width/2;
    const bars=[...cols[0].children].map(rect);
    const col=rect(cols[0]);
    const ratios=bars.map(b=>b.width/(col.width-4));
    const aligned=cols.every((c,i)=>Math.abs(center(rect(c))-center(rect(slots[i])))<.25&&
     Math.abs(center(rect(c))-center(rect(hands[i])))<.25);
    const square=[...slots,...hands].every(n=>Math.abs(rect(n).width-rect(n).height)<.25);
    const fit=bars.every((b,i)=>b.top>=visual.top&&b.bottom<=hp.top&&b.left>=col.left&&b.right<=col.right&&
     (i===0||bars[i-1].bottom<=b.top));
    B.slots[0]=before;S.party=party;renderBattle();
    return [bars.length,aligned,square,fit,Math.min(...ratios),col.width-4,bars[0].width,visual.height];
   }""")
   assert geometry[:5]==[6,True,True,True,1], geometry
   print(engine,width,'6 bars',geometry,flush=True)
   shot=page.screenshot(animations='disabled')
   preview=shot
   assert page.evaluate("""()=>{
    const expected=[...document.querySelectorAll('.forecast-marker')].filter(n=>n.dataset.element!=='6')
      .map(n=>[+n.dataset.element,n.dataset.kind==='強攻撃'].join());
    const old=battleEffects.play;
    let actual;
    battleEffects.play=(main,effect)=>{actual=effect.attacks?.map(a=>[a.element,a.strong].join());};
    const count=document.querySelectorAll('[data-kind="回復"]').length;
    const previous=B.hp;
    resolve();battleEffects.play=old;
    return actual?.join('|')===expected.join('|')&&count===1&&B.hp>previous;
   }""")
   if engine=='chromium':
    comparison=Image.new('RGB',(width+350,2100),'#131320')
    draw=ImageDraw.Draw(comparison)
    y=0
    for label,screen,specname in [('Normal',normal,None),('Two held',held,'hold-v2'),('Forecast',preview,'attack-layout-v2')]:
     frame=Image.open(BytesIO(screen)).convert('RGB')
     draw.text((5,y+5),label,fill='white')
     comparison.paste(frame,(5,y+23))
     spec_height=0
     if specname:
      spec=Image.open(SPEC/f'{specname}.png').convert('RGB')
      comparison.paste(spec,(width+7,y+23));spec_height=spec.height
     y+=max(frame.height,spec_height)+27
    comparison.crop((0,0,width+350,y)).save(out/f'comparison-{width}.jpg',quality=87,optimize=True)
   print('PASS',engine,width,'1–5 full-size stack, edges, no duplicates, lock, actual attack types and recovery',flush=True)
   page.close()
  browser.close()
server.shutdown()
