from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from pathlib import Path
from playwright.sync_api import sync_playwright

class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

server = ThreadingHTTPServer(('127.0.0.1', 0), partial(Handler, directory=str(Path(__file__).resolve().parents[1])))
Thread(target=server.serve_forever, daemon=True).start()
url = f'http://127.0.0.1:{server.server_port}'
with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
    for width in (320, 390):
        context = browser.new_context(viewport={'width':width,'height':844}, has_touch=True, is_mobile=True, reduced_motion='reduce')
        page = context.new_page()
        page.on('dialog', lambda dialog: dialog.accept())
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.add_init_script("""if (!localStorage.astralSave) localStorage.astralSave=JSON.stringify({
          stage:45,raidCleared:6,eventCleared:6,gem:3000,gold:20000,owned:{0:1,3:2,7:1,36:1},
          party:[3,36,0,null,null],levels:{3:50,36:23},pity:99,summon:[{id:7,first:true,opened:false}]
        })""")
        page.goto(url)
        page.evaluate('saveReady')
        assert page.evaluate("""() => !isBaseForm(units[3]) && !isBaseForm(units[7]) &&
          S.party.join()==='3,36,0,,' && S.levels[36]===23 && S.summon[0].id===7 && S.pity===99 &&
          power(units[3])===799 && unitHealth(units[3])===550 && levelCap(units[3])===70""")
        page.evaluate("go('summon-result');openAllSummons()")
        page.evaluate("finishSummon()")
        assert page.evaluate("""async () => {
          const pick = summonPools.get(6).findIndex(u=>u.id===11), count=summonPools.get(6).length;
          Math.random=()=> (pick+.5)/count;
          go('gacha'); await pull(1);
          return S.summon[0].id===11 && S.pity===0 && S.evolutionForms[11]===0;
        }""")
        page.reload()
        page.evaluate('saveReady')
        assert page.evaluate("S.summon[0].id===11 && isBaseForm(units[11])")
        page.evaluate("go('summon-result');openAllSummons()")
        page.evaluate("finishSummon()")
        assert page.evaluate("""async () => {
          const pool=summonPools.get(6);
          Math.random=()=> (pool.findIndex(unit=>unit.id===11)+.5)/pool.length;
          S.pity=99; go('gacha'); await pull(1);
          return S.owned[11]===2 && isBaseForm(units[11]);
        }""")
        page.evaluate("openAllSummons()")
        page.evaluate("finishSummon()")
        assert page.evaluate("""async () => {
          const pool=summonPools.get(4);summonPools.set(4,[]);
          const gem=S.gem, pity=S.pity;go('gacha');await pull(1);summonPools.set(4,pool);
          return S.gem===gem && S.pity===pity && !S.summon;
        }""")
        page.evaluate("go('stage')")
        page.get_by_label('進化属性印').select_option(index=2)
        page.get_by_label('進化種族印').select_option(index=1)
        assert page.evaluate("""async () => {
          Math.random=()=>.999;
          const before=S.gem;
          for(let i=0;i<5;i++){
            start(1,'normal');await Promise.all([finish(true,{}),finish(true,{})]);
            if ((S.evolutionStock.p36 ?? 0)!==Number(i>=4)) return false;
          }
          return S.gem===before+500 && S.evolutionStock.p36===1 && S.evolutionStock.e2===1 &&
            S.evolutionStock.s1===1 && S.owned[36]===1;
        }""")
        assert page.evaluate("""async () => {
          const gold=S.gold, gems=S.gem;
          for(let i=0;i<4;i++){start(1,'event');await finish(true,{});}
          for(let i=0;i<3;i++){
            start(1,'raid');
            while(B.wave+1<B.waves.length){await finish(true,{});nextRaidWave();}
            await finish(true,{});
          }
          return S.evolutionStock.p38===1 && S.evolutionStock.p58===1 && !S.owned[38] &&
            !S.owned[58] && S.gold===gold+1200 && S.gem===gems+600;
        }""")
        assert page.evaluate("""async () => {
          const gems=S.gem, stock=JSON.stringify(S.evolutionStock);
          start(2,'normal');await finish(false,{});
          start(2,'normal');go('stage');
          start(2,'normal');
          const set=IDBObjectStore.prototype.put;
          IDBObjectStore.prototype.put=function(){this.transaction.abort();};
          try{await finish(true,{})}finally{IDBObjectStore.prototype.put=set}
          return gems===S.gem && stock===JSON.stringify(S.evolutionStock);
        }""")
        other_battle = context.new_page()
        other_battle.on('dialog', lambda dialog: dialog.accept())
        other_battle.goto(url)
        other_battle.evaluate('saveReady')
        before = page.evaluate("S.gem")
        for tab in (page, other_battle):
            tab.evaluate("Math.random=()=>0;start(2,'normal')")
        page.evaluate("()=>{window.progress=finish(true,{})}")
        other_battle.evaluate("finish(true,{})")
        page.evaluate("window.progress")
        page.reload()
        page.evaluate('saveReady')
        assert page.evaluate("before=>S.gem===before+100 && S.evolutionStock.p45===1", before)
        other_battle.close()
        page.evaluate("go('growth');detail(11)")
        assert page.locator('#evolve-confirm').is_disabled()
        page.evaluate("async()=>{S.levels[11]=50;await save();detail(11)}")
        assert page.locator('#evolve-confirm').is_enabled()
        page.evaluate("""async () => {
          const set=IDBObjectStore.prototype.put;
          IDBObjectStore.prototype.put=function(){this.transaction.abort();};
          try{await evolve(11)}finally{IDBObjectStore.prototype.put=set}
        }""")
        assert page.evaluate('isBaseForm(units[11]) && S.evolutionStock.p36===1')
        another = context.new_page()
        another.on('dialog', lambda dialog: dialog.accept())
        another.goto(url)
        another.evaluate('saveReady')
        another.evaluate("go('growth');detail(11)")
        # Both tabs start from the same save. A queued stale tab cannot spend a second time.
        page.evaluate("()=>{window.progress=Promise.all([evolve(11),evolve(11)])}")
        another.evaluate('evolve(11)')
        page.evaluate('window.progress')
        page.reload()
        page.evaluate('saveReady')
        assert page.evaluate("""() => !isBaseForm(units[11]) && S.levels[11]===50 && S.owned[11]===2 &&
          S.evolutionStock.p36===0 && S.evolutionStock.p38===0 && S.evolutionStock.p58===1 &&
          power(units[11])===799 && unitHealth(units[11])===550 && levelCap(units[11])===70""")
        assert page.evaluate("""async () => {
          const u=units[11];S.materials={2:80,dust:60};await save();go('growth');detail(11);
          const cost=upgradeCost(50,20);
          if (cost.gold!==8000||cost.ore!==80||cost.dust!==60||upgradeStatus(u,21)) return false;
          await upgrade(11,20);
          return S.levels[11]===70 && unitHealth(u)===590 && power(u)===1039 &&
            partyMaxHp([11])===590 && !upgradeStatus(u,1);
        }""")
        page.evaluate("go('units')")
        assert page.locator('.character-list button').count()==60
        page.evaluate("go('party')")
        assert '灰路犬トリグ' in page.locator('.formation').inner_text()
        page.evaluate("S.party=[11,36,0,null,null];start(1,'normal')")
        assert page.evaluate("B.max===partyMaxHp([11,36,0])")
        touch = context.new_cdp_session(page)
        for selector, label in (('[data-unit-info="11"]', 'HP 590'), ('[data-enemy-info]', '敵HP')):
            target = page.locator(selector)
            target.scroll_into_view_if_needed()
            box = target.bounding_box()
            touch.send('Input.dispatchTouchEvent', {'type':'touchStart','touchPoints':[
                {'x':box['x']+box['width']/2,'y':box['y']+box['height']/2}]})
            page.locator('#unit-info[open]').wait_for()
            touch.send('Input.dispatchTouchEvent', {'type':'touchEnd','touchPoints':[]})
            assert label in page.locator('#unit-info-content').inner_text()
            page.locator('#unit-info button').tap()
            page.wait_for_function('!B.paused')
        page.wait_for_function("navigator.serviceWorker.controller?.scriptURL.endsWith('sw.js?v='+VERSION)")
        page.wait_for_function(r"""caches.open('astral-v'+VERSION.replace(/^0\.|\./g,'').padStart(4,'0')).then(async cache =>
          (await cache.keys()).filter(request=>request.url.includes('/art/evolution/')).length===12)""")
        context.set_offline(True)
        page.reload()
        page.evaluate('saveReady')
        page.evaluate("go('units')")
        page.wait_for_function("""[...document.querySelectorAll('.character-list img')].every(image =>
          image.complete && image.naturalWidth > 0)""")
        assert not errors,errors
        print(width, 'PASS legacy, pending, empty pool, first and duplicate, guarantees 5/4/3, rewards, quota, evolution, stale tab, max, codex and battle',flush=True)
        context.close()
