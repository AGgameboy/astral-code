"""Sequential loopback profile of DOM, image, Canvas and music in 058 and 060."""
import argparse
from functools import partial
from http.server import ThreadingHTTPServer
import json
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright

from long_run_059_audit import INIT, Quiet

PROFILE = """
(() => {
  const tally = {};
  const capture = (name,fn) => {
    const before = performance.now();
    const result = fn();
    const bucket = tally[name] ??= {count:0, jsMs:0};
    bucket.count++;
    bucket.jsMs += performance.now() - before;
    return result;
  };
  for (const name of ['setTimeout','setInterval']) {
    const native = window[name];
    window[name] = (fn, delay, ...args) => fn.name === 'schedule'
      ? native((...values) => capture('musicWake',() => fn(...values)),delay,...args)
      : native(fn,delay,...args);
  }
  const proto = CanvasRenderingContext2D.prototype;
  for (const name of ['clearRect','drawImage']) {
    const native = proto[name];
    proto[name] = function(...args) {
      return capture((this.canvas.matches('.portrait-motion-layer') ? 'portrait' : 'battle') + name,
                     () => native.apply(this,args));
    };
  }
  window.installProfile = () => {
    for (const name of ['renderBattle','updateBattlePlacement','updateBattleSelection']) {
      if (typeof window[name] !== 'function') continue;
      const native = window[name];
      window[name] = (...args) => capture(name,() => native(...args));
    }
    const enemyAndAlly = '.enemy-art img,.battle-team .ally-face img';
    const observer = new MutationObserver(records => {
      const images = tally.battleImageInsertions ??= {count:0};
      for (const record of records) for (const node of record.addedNodes) {
        if (node.nodeType !== 1) continue;
        images.count += Number(node.matches(enemyAndAlly)) + node.querySelectorAll(enemyAndAlly).length;
      }
    });
    observer.observe(document.getElementById('main'),{subtree:true,childList:true});
    window.profile = () => ({...task059(),tally:JSON.parse(JSON.stringify(tally))});
  };
})();
"""


def profile(browser, origin, version, low, repetition):
    context = browser.new_context(viewport={'width':390,'height':844}, has_touch=True, is_mobile=True,
                                  reduced_motion='reduce' if low else 'no-preference')
    try:
        context.add_init_script(INIT + PROFILE)
        page = context.new_page()
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.goto(f'{origin}/playtest-{version}/')
        page.wait_for_function("navigator.serviceWorker.controller?.scriptURL.endsWith(VERSION)", timeout=60000)
        page.evaluate("""async () => {
          await saveReady;
          await commitSave({...S,owned:{...S.owned,3:1},evolutionForms:{3:1}});
          installProfile();
        }""")
        page.locator('.home-settings').tap()
        page.locator('#close-settings').tap()
        page.evaluate("start(1,'normal');B.hand.fill(units[S.party[0]].e);renderBattle()")
        assert page.locator('.enemy-art img').count() and page.locator('.ally-face img').count()
        page.evaluate("""() => {
          window.enemyBeforeInput = document.querySelector('.enemy-art img');
          window.allyBeforeInput = document.querySelector('.ally-face img');
        }""")
        before = page.evaluate('profile()')
        assert page.evaluate("""() => {
          for(let i=0;i<5;i++) if(!place([i],0)) return false;
          return (!document.querySelector('.battle-confirm') && B.end>performance.now()
            && document.querySelectorAll('[data-slot="0"] .dot').length===5
            && document.querySelector('[data-slot="0"]').classList.contains('attack-ready'));
        }""")
        after = page.evaluate('profile()')
        unchanged = page.evaluate("""() =>
          enemyBeforeInput===document.querySelector('.enemy-art img')
          && allyBeforeInput===document.querySelector('.ally-face img')""")
        assert unchanged == (version == '060')
        page.evaluate("resolve()")
        page.wait_for_timeout(1000)
        effects = page.evaluate('profile()')
        page.evaluate("go('units');detail(3)")
        page.locator('.unit-detail-profile img.portrait').evaluate('image=>image.decode()')
        page.wait_for_timeout(1300)
        portrait = page.evaluate('profile()')
        page.evaluate("go('home')")
        page.wait_for_timeout(400)
        music_start = page.evaluate('profile()')
        page.wait_for_timeout(5000)
        music_end = page.evaluate('profile()')
        covered = context.new_page()
        covered.bring_to_front()
        actual_hidden = page.evaluate('document.hidden')
        if not actual_hidden:
            page.evaluate("""() => {
                Object.defineProperty(document,'hidden',{configurable:true,get:()=>true});
                document.dispatchEvent(new Event('visibilitychange'));
            }""")
        page.wait_for_timeout(450)
        hidden = page.evaluate('profile()')
        assert hidden['timers'] == {'timeout':0,'interval':0,'raf':0}
        assert music_end['tally']['musicWake']['count'] > music_start['tally']['musicWake']['count']
        assert not errors, errors
        return dict(version=version, low=low, repetition=repetition, retained_images=unchanged,
                    actual_hidden=actual_hidden, before=before, after=after, effects=effects,
                    portrait=portrait, music_start=music_start, music_end=music_end, hidden=hidden)
    finally:
        context.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('site',type=Path)
    parser.add_argument('report',type=Path)
    args = parser.parse_args()
    server = ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=args.site))
    Thread(target=server.serve_forever,daemon=True).start()
    origin = f'http://127.0.0.1:{server.server_port}'
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
        for repetition in (1,2):
            versions = ['058','060'] if repetition == 1 else ['060','058']
            for low in (False,True):
                for version in versions:
                    result = profile(browser,origin,version,low,repetition)
                    with args.report.open('a') as report:
                        report.write(json.dumps(result)+'\n')
                    print('PASS',version,low,repetition,flush=True)
        browser.close()
    server.shutdown()
