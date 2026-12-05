"""Exercise the existing phase ratios with the highest approved HP arm."""
from functools import partial
from http.server import ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright
from old_raid_checks import ROUTE, SYNTHETIC
from runner81 import Quiet

CHECK="""()=>{
  const assert=(condition,label)=>{if(!condition) throw Error(label);};
  const first=Math.floor(B.emax*(B.quest.phase??50)/100);
  const last=Math.floor(B.emax/5);
  B.enemy=first+1;awakenRaid();
  assert(!B.awakened,'above first phase');
  B.enemy=first;awakenRaid();
  assert(B.awakened && !B.thirdPhase,'at first phase');
  B.enemy=last+1;awakenRaid();
  assert(!B.thirdPhase,'above last phase');
  B.enemy=last;awakenRaid();
  assert(B.thirdPhase,'at last phase');
  return {max:B.emax,first,last,interval:B.quest.interval};
}"""

with ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(Path('site').resolve()))) as server, sync_playwright() as pw:
    Thread(target=server.serve_forever,daemon=True).start()
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=browser.new_page()
    page.add_init_script(SYNTHETIC)
    for boss,stage,hp in [('orba',12,39296),('zephyra',18,33902)]:
        url=f'http://127.0.0.1:{server.server_port}/trial-137/?growthTrial=both&raidTrial={boss}-next&raid81={boss}-hp-{hp}'
        if boss=='zephyra':
            url+='&raid70=zephyra-120-1-100&raid74=zephyra-fire&raid78=zephyra-power'
        page.goto(url)
        assert page.evaluate('async()=>await saveReady')
        page.evaluate(ROUTE,stage)
        observed=page.evaluate(CHECK)
        assert observed['max']==hp
        print(boss,observed,'phase ratios PASS',flush=True)
    browser.close()
