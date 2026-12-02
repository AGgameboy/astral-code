"""Render reference mockups and inspect all external SVG symbols."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import argparse
import xml.etree.ElementTree as ET

from playwright.sync_api import sync_playwright

parser=argparse.ArgumentParser()
parser.add_argument('reference',type=Path)
parser.add_argument('output',type=Path)
args=parser.parse_args()
ids=[item.attrib['id'] for item in ET.parse(args.reference/'icons.svg').iter('{http://www.w3.org/2000/svg}symbol')]
assert len(ids)==16
with ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=args.reference)) as server,sync_playwright() as p:
    Thread(target=server.serve_forever,daemon=True).start()
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':390,'height':844})
    page.goto(f'http://127.0.0.1:{server.server_port}/preview.html#home')
    page.evaluate('document.fonts.ready')
    assert page.evaluate('Object.keys(pages).length')==19
    page.screenshot(path=args.output/'reference-home.jpg',quality=88)
    page.evaluate("""ids=>{
      document.querySelector('main').innerHTML='<h1>星辰文明アイコン</h1><div class="icon-check"></div>';
      const grid=document.querySelector('.icon-check');
      grid.style.cssText='display:grid;grid-template-columns:repeat(4,1fr);gap:5px';
      grid.innerHTML=ids.map(id=>`<div class="plate" style="text-align:center;padding:5px"><svg viewBox="0 0 64 64" class="icon"><use href="icons.svg#${id}"/></svg><br><small>${id}</small></div>`).join('');
    }""",ids)
    page.wait_for_function("""Array.from(document.querySelectorAll('.icon-check use')).every(e=>e.getBBox().width>0)""")
    page.locator('.icon-check').screenshot(path=args.output/'icon-reference.jpg',quality=90)
    client=page.context.new_cdp_session(page)
    client.send('DOM.enable')
    client.send('CSS.enable')
    node=client.send('DOM.querySelector',{'nodeId':client.send('DOM.getDocument')['root']['nodeId'],'selector':'h1'})
    print(client.send('CSS.getPlatformFontsForNode',node))
