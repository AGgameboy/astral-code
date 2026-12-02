"""Task-137 local browser checks using synthetic saves on disposable storage."""
import json
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread

from playwright.sync_api import sync_playwright
from package import HERE, build, versioned


class Quiet(SimpleHTTPRequestHandler):
    fail_requests=False

    def do_GET(self):
        if self.fail_requests:
            self.send_error(503,'synthetic network failure')
            return
        super().do_GET()

    def log_message(self, *args):
        pass


def ready(page):
    assert page.evaluate("async()=>await saveReady")


def main():
    with TemporaryDirectory() as temp:
        root=Path(temp)
        versioned(build(root),138)
        with ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=root)) as server:
            Thread(target=server.serve_forever,daemon=True).start()
            url=f'http://127.0.0.1:{server.server_port}/trial-137/'
            with sync_playwright() as p:
                browser=p.webkit.launch()
                result={}
                for width,height in ((320,568),(390,844),(768,1024)):
                    ctx=browser.new_context(viewport={'width':width,'height':height},is_mobile=True,has_touch=True)
                    page=ctx.new_page()
                    page.on('dialog',lambda dialog:dialog.accept())
                    page.goto(url)
                    ready(page)
                    page.get_by_text('ランク 1 · XP 0 · スタミナ 25/25').wait_for()
                    assert page.locator('.home-menu').is_visible()
                    assert page.evaluate("document.documentElement.scrollWidth===innerWidth")
                    page.screenshot(path=HERE/f'home-{width}.jpg',type='jpeg',quality=85)
                    button=page.get_by_role('button',name='ミッション・初回支援')
                    assert button.bounding_box()['height']>=44
                    button.tap()
                    page.get_by_role('heading',name='ミッション・初回支援').wait_for()
                    page.screenshot(path=HERE/f'missions-{width}.jpg',type='jpeg',quality=85)
                    page.get_by_role('button',name='ホーム',exact=True).click()
                    page.get_by_role('button',name='強化',exact=True).click()
                    assert page.evaluate("screen==='growth'")
                    page.get_by_role('button',name='ホーム',exact=True).click()
                    page.get_by_role('button',name='クエスト',exact=True).click()
                    page.locator('.quest').first.click()
                    page.locator('.battle-arena').wait_for()
                    assert page.evaluate("S.trial137.energy===21 && B.trialId===S.trial137.pending.id")
                    result[str(width)]='home, missions, growth, quest, battle'
                    if width==390:
                        page.evaluate("Promise.all([finish(true,{}),finish(true,{})])")
                        page.locator('.result-screen').wait_for()
                        assert page.evaluate("S.gem===3100 && S.trial137.xp===20 && !S.trial137.pending && saveRevision===2")
                        page.evaluate("go('trial-missions')")
                        page.get_by_text('支援対象',exact=False).locator('select').select_option('0')
                        page.wait_for_function("S.trial137.target===0")
                        page.get_by_role('button',name='初回支援 通常1を受領').click()
                        page.wait_for_function("S.trial137.fixed && S.materials[0]===5")
                        assert page.evaluate("""async()=>{let rev=saveRevision;await trialSelect(4);await trialClaim('support:1',0);
                            return S.trial137.target===0 && saveRevision===rev && S.materials[0]===5;}""")
                        page.evaluate("go('growth');detail(0)")
                        assert page.evaluate("upgradeStatus(units[0],1).cost.gold===140")
                        page.get_by_role('button',name='強化する').click()
                        page.wait_for_function("S.levels[0]>=2")
                        page.reload()
                        ready(page)
                        assert page.evaluate("S.trial137.fixed && S.trial137.xp===20 && S.levels[0]>=2")
                        page.evaluate("go('stage');start(1,'normal')")
                        page.locator('.battle-arena').wait_for()
                        page.reload()
                        ready(page)
                        assert page.evaluate("S.trial137.pending && S.trial137.energy===17")
                        page.evaluate("go('stage');start(1,'normal')")
                        page.evaluate("async()=>{while(saveBusy)await new Promise(r=>setTimeout(r,10))}")
                        assert page.evaluate("S.trial137.energy===17 && screen==='stage'")
                        page.evaluate("go('trial-missions')")
                        page.get_by_role('button',name='未決着の出撃を終了').click()
                        page.wait_for_function("!S.trial137.pending")
                        assert page.evaluate("S.trial137.energy===17")
                        page.evaluate("""async()=>{
                          await navigator.serviceWorker.ready;
                          localStorage.setItem('astralSave','untouched');
                        }""")
                        assert page.evaluate("""async()=>{
                          const w=await navigator.serviceWorker.ready;
                          const dbs=await indexedDB.databases();
                          const cached=await caches.keys();
                          return w.scope.endsWith('/trial-137/') && dbs.some(d=>d.name==='astral-137-saves') &&
                            !dbs.some(d=>d.name==='astral-saves') && cached.every(k=>k.startsWith('astral-137-v')) &&
                            localStorage.getItem('astralSave')==='untouched';
                        }""")
                        page.evaluate("""async()=>{
                          go('trial-missions');
                          const t=trialNow();
                          await commitSave({...S,stage:41,levels:{...S.levels,0:50},
                            trial137:{...t,wins:75,dailyWins:2}});
                        }""")
                        other=ctx.new_page()
                        other.on('dialog',lambda dialog:dialog.accept())
                        other.goto(url)
                        ready(other)
                        other.evaluate("go('trial-missions')")
                        for tab in (page,other):
                            tab.evaluate("""()=>{window.claimDone=false;setTimeout(async()=>{
                              await Promise.all([trialClaim('wins:75',0),trialClaim('wins:75',0)]);
                              window.claimDone=true;
                            },700)}""")
                        for tab in (page,other):
                            tab.wait_for_function("claimDone")
                        page.reload()
                        ready(page)
                        assert page.evaluate("""()=>S.trial137.received['wins:75'] && S.gold===2010""")
                        assert page.evaluate("""async()=>{
                          go('trial-missions');
                          const daily='daily:'+trialNow().period, prev=materialCount(1);
                          const saved=saveStore.write; saveStore.write=async()=>null;
                          try{await trialClaim(daily,1)}finally{saveStore.write=saved}
                          if(S.trial137.received[daily] || materialCount(1)!==prev)return false;
                          await trialClaim(daily,1);await trialClaim(daily,1);
                          await trialClaim('stage:40',1);
                          return S.trial137.received[daily] && S.trial137.received['stage:40'] &&
                            materialCount(1)===prev+3 && materialCount('dust')===2;
                        }""")
                        assert page.evaluate("""async()=>{
                          const key=activeSaveKey();
                          const old=(await saveStore.read(key)).payload;
                          testMode=true; screen='home';syncSave();await saveReady;
                          const k=activeSaveKey();
                          if(k===key || !await commitSave({...S,gold:S.gold+100}))return false;
                          return (await saveStore.read(key)).payload===old &&
                            JSON.parse((await saveStore.read(k)).payload).gold===S.gold;
                        }""")
                        result['duplicate_claims_and_failed_write']=True
                        result['developer_slot_isolated']=True
                        result['isolation']=True
                        await_before=page.evaluate("async()=>await navigator.serviceWorker.ready && !!navigator.serviceWorker.controller")
                        if not await_before:
                            page.wait_for_function("!!navigator.serviceWorker.controller")
                        Quiet.fail_requests=True
                        try:
                            page.reload(wait_until='domcontentloaded')
                            ready(page)
                            assert page.evaluate("S.trial137.received['wins:75']===true")
                            assert page.get_by_role('button',name='ミッション・初回支援').is_visible()
                        finally:
                            Quiet.fail_requests=False
                        result['cache_fallback_after_503']=True
                    assert page.evaluate("""async()=>{
                      go('home');
                      const now=Date.now();
                      const t=trialNew(now);
                      return await commitSave({...S,stage:41,levels:{...S.levels,0:50},trial137:{...t,
                        energy:1,target:0,fixed:true,wins:75,dailyWins:2,received:{'support:1':true}}});
                    }""")
                    page.evaluate("go('stage')")
                    assert page.get_by_text('残量不足',exact=False).is_visible()
                    page.screenshot(path=HERE/f'low-energy-{width}.jpg',type='jpeg',quality=85)
                    assert page.evaluate("""async()=>{
                      const t=trialNow();
                      return await commitSave({...S,trial137:{...t,pending:{id:'synthetic',mode:'normal',stage:1}}});
                    }""")
                    page.evaluate("go('trial-missions')")
                    for label in ('受領済み 1件','支援対象は固定済み','初回支援 Lv50到達'):
                        assert page.get_by_text(label,exact=True).is_visible()
                    assert page.get_by_role('alert').is_visible()
                    assert page.evaluate("""()=>[...document.querySelectorAll('.trial-missions-screen button,.trial-missions-screen select')]
                      .every(x=>x.getBoundingClientRect().height>=44 && x.getBoundingClientRect().right<=innerWidth)""")
                    page.screenshot(path=HERE/f'missions-{width}.jpg',type='jpeg',quality=85)
                    ctx.close()
                for suffix, refill, candidate in (('',False,False),('?rankRefill=full&valgas=candidate',True,True)):
                    ctx=browser.new_context(service_workers='block')
                    a=ctx.new_page()
                    a.on('dialog',lambda dialog:dialog.accept())
                    a.goto(url+suffix)
                    ready(a)
                    # Only the synthetic, already namespaced legacy copy is migrated.
                    a.evaluate("""()=>localStorage.setItem(activeSaveKey(),JSON.stringify({...fresh(),stage:41,
                      raidCleared:5,gold:7654,party:[0]}))""")
                    a.reload()
                    ready(a)
                    assert a.evaluate("S.gold===7654 && S.party.length===5 && S.trial137===undefined")
                    assert a.evaluate("""async()=>{
                      const now=Date.UTC(2026,11,2,18,59); Date.now=()=>now;
                      const t=trialNew(now);
                      await commitSave({...S,trial137:{...t,rank:4,xp:140,energy:12}});
                      go('stage');await start(1,'normal');await finish(true,{});
                      return S.trial137.rank===5 && S.trial137.xp===0 && S.gold===7804;
                    }""")
                    assert a.evaluate("S.trial137.energy") == (26 if refill else 8)
                    assert a.evaluate("""()=>{
                      const old=S.trial137.clock,p=trialNow(old-3600000),next=trialNow(old+600000);
                      return p.clock===old && p.period===S.trial137.period && next.period===p.period+1 &&
                        next.dailyWins===0 && trialNow(old+1e8).energy===26;
                    }""")
                    assert a.evaluate("""()=>{
                      const odds=summonRates.map(x=>x.rate).join();
                      return odds==='0.1,12,35,52.9' && drawRank(.0009)===6 && drawRank(.001)===5 &&
                        summonPools.get(6).length===14 && !summonPools.has(7) && summonExchangeIds.size===0;
                    }""")
                    a.evaluate("go('gacha')")
                    assert '★6 0.1%' in a.locator('#main').inner_text()
                    assert a.evaluate("""async()=>{
                      S.pity=99;Math.random=()=>.5;await pull(1);
                      const rank=units[S.summon[0].id].r;
                      return rank===6 && S.pity===0;
                    }""")
                    a.evaluate("go('stage')")
                    a.evaluate("start(6,'raid')")
                    a.locator('.battle-arena').wait_for()
                    v=a.evaluate("(({hp,interval,cycle})=>[hp,interval,cycle])(B.waves.at(-1))")
                    assert v==([49910,3,3] if candidate else [71300,2,2])
                    result['candidate' if candidate else 'default']={'refill_energy':26 if refill else 8,'boss':v}
                    ctx.close()
                bad=browser.new_page(service_workers='block')
                bad.goto(url)
                ready(bad)
                bad.evaluate("localStorage.setItem(activeSaveKey(),'{invalid')")
                bad.reload()
                assert bad.evaluate("""async()=>!(await saveReady) && localStorage.getItem(activeSaveKey())==='{invalid' &&
                  (await saveStore.read(activeSaveKey()))===null""")
                bad.get_by_role('heading',name='セーブを読み込めません').wait_for()
                result['malformed_fixture_preserved']=True
                browser.close()
            server.shutdown()
    (HERE/'webkit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')


if __name__=='__main__':
    main()
