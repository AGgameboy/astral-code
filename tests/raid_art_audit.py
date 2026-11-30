"""Verify dedicated raid artwork through all assigned waves and boss forms."""
import os
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright


root = Path(__file__).resolve().parents[1]


class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


server = ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=root))
Thread(target=server.serve_forever,daemon=True).start()
url = f'http://127.0.0.1:{server.server_port}'
output = os.environ.get('ASTRAL_RAID_SCREENSHOTS')
only = os.environ.get('ASTRAL_RAID_ONLY')
with sync_playwright() as runner:
    browser = runner.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for width,height in ((320,568),(390,844)):
        page = browser.new_page(viewport={'width':width,'height':height},has_touch=True,is_mobile=True,
                                reduced_motion='reduce')
        page.goto(url)
        assert page.evaluate('saveReady')
        page.evaluate("""()=>{S.stage=45;S.raidCleared=6;S.trialRaidProgress=Object.fromEntries(Object.keys(dedicatedRaidArt).map(id=>[id,6]))}""")
        panel_layout = None
        bosses = page.evaluate('Object.entries(dedicatedRaidArt).map(([id,art])=>[Number(id),art.slug])')
        for boss,slug in bosses:
            if only and slug != only:
                continue
            for tier in range(1,7):
                page.evaluate("(id)=>start(id,'raid')",boss*6+tier)
                wave_count = page.evaluate('B.waves.length')
                for wave in range(wave_count):
                    phase = wave+4 if wave+1 < wave_count else 1
                    states = [phase] if phase != 1 else ([1,2,3] if tier>=5 else [1,2])
                    for form in states:
                        if form in (2,3):
                            page.evaluate("""(form)=>{
                              B.enemy=Math.max(1,Math.floor(B.emax*(form===2?.35:.10)));
                              awakenRaid();renderBattle();
                            }""",form)
                        suffix = '' if form == 1 else f'-{form}'
                        src = f'art/raids/trial-{slug}{suffix}.webp'
                        image = page.locator(f'.dedicated-raid-art > img[src="{src}"]')
                        image.wait_for()
                        page.wait_for_function("(src)=>[...document.images].some(i=>i.getAttribute('src')===src&&i.naturalWidth>0)",arg=src)
                        panel = page.locator('.hand').bounding_box()
                        # Boss and phase art stay inside the reserved enemy area.
                        if panel_layout is None:
                            panel_layout = (panel['width'],panel['height'])
                        assert (panel['width'],panel['height']) == panel_layout
                        if phase == 1 and slug=='orba' and form==1:
                            assert image.evaluate("(i)=>getComputedStyle(i).objectFit")=='cover'
                        assert page.locator('.dedicated-raid-art').inner_text().strip()==''
                        if output and tier==6 and boss>=3:
                            page.screenshot(path=str(Path(output)/slug/f'{form}-{width}.jpg'),quality=85)
                    if wave+1 < wave_count:
                        page.evaluate("async()=>{await finish(true,{});nextRaidWave()}")
        page.evaluate("start(6,'raid')")
        page.evaluate("""async()=>{
          while(B.wave+1<B.waves.length){await finish(true,{});nextRaidWave()}
        }""")
        assert page.locator('.enemy img[src$="valgas.webp"]').count()==1
        panel=page.locator('.hand').bounding_box()
        assert (panel['width'],panel['height']) == panel_layout
        page.wait_for_function("navigator.serviceWorker.controller?.scriptURL.endsWith(VERSION)")
        assert page.evaluate(r"""async()=>{
          const c=await caches.open('astral-v0150-test');
          return (await c.keys()).filter(k=>/\/trial-(orba|zephyra|kaguro|neva|eldia|morva).*\.webp$/.test(k.url)).length===Object.keys(dedicatedRaidArt).length*7;
        }""")
        print(width,'PASS dedicated tiers, all vanguard and phase assets, panel dimensions and cache',flush=True)
        page.close()
