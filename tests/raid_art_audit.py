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
                        if output and tier==6:
                            folder = Path(output)/slug
                            folder.mkdir(parents=True, exist_ok=True)
                            page.screenshot(path=str(folder/f'{form}-{width}.jpg'),quality=85)
                    if wave+1 < wave_count:
                        page.evaluate("async()=>{await finish(true,{});nextRaidWave()}")
        for tier in range(1,7):
            page.evaluate("(tier)=>start(tier,'raid')",tier)
            while page.evaluate("B.wave+1<B.waves.length"):
                image = page.locator('.raid-vanguard img')
                image.wait_for()
                image.evaluate("i=>i.decode()")
                page.evaluate("async()=>{await finish(true,{});nextRaidWave()}")
            for phase in range(1,4 if tier>=5 else 3):
                if phase > 1:
                    page.evaluate("(phase)=>{B.enemy=Math.floor(B.emax*(phase===2?.35:.1));awakenRaid();renderBattle()}",phase)
                suffix = '' if phase==1 else f'-phase-{phase}'
                legacy = page.locator(f'.enemy img[src$="valgas{suffix}.webp"]')
                legacy.wait_for()
                legacy.evaluate("i=>i.decode()")
            panel = page.locator('.hand').bounding_box()
            assert (panel['width'],panel['height']) == panel_layout
        page.wait_for_function("navigator.serviceWorker.controller?.scriptURL.endsWith(VERSION)")
        count, size = page.evaluate("""async()=>{
          const cacheName='astral-v'+VERSION.split('-',1)[0].split('.').join('')+'-test';
          const c=await caches.open(cacheName);
          const keys=(await c.keys()).filter(k=>k.url.includes('/art/raids/trial-'));
          const bytes=await Promise.all(keys.map(async k=>(await (await c.match(k)).arrayBuffer()).byteLength));
          return [keys.length,bytes.reduce((a,b)=>a+b,0)];
        }""")
        assert count == len(bosses)*7
        print(width, 'raid art cache', count, 'assets', size, 'bytes', flush=True)
        print(width,'PASS dedicated tiers, all vanguard and phase assets, panel dimensions and cache',flush=True)
        page.close()
