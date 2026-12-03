"""Verify the isolated shared party feature with disposable local saves."""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def open_page(context, url):
    page=context.new_page()
    page.set_default_timeout(10000)
    page.goto(url)
    assert page.evaluate('async()=>await saveReady')
    return page


def capture(page, out, name):
    if not out:
        return
    page.evaluate("""async()=>{await document.fonts.ready;
      await Promise.all([...document.images].map(i=>i.decode().catch(()=>{})));}""")
    page.screenshot(path=out/f'{name}.jpg',animations='disabled',quality=88)


def run(browser,url,width,out):
    context=browser.new_context(viewport={'width':width,'height':620 if width==320 else 844},is_mobile=True,has_touch=True,device_scale_factor=1)
    with context:
        context.add_init_script("""const k='astral137-astralSave';
          if (!localStorage.getItem(k)) localStorage.setItem(k,JSON.stringify(
            {gem:3210,gold:1500,owned:{0:1,4:1,8:1,12:1},party:[0,4,8,12],levels:{},stage:5,pity:0}));""")
        page=open_page(context,url)
        button=lambda name:page.get_by_role('button',name=name,exact=True)
        choose=lambda index:page.locator('.party-presets button').nth(index).click()
        assert page.evaluate("""async()=>{const raw=localStorage.getItem(activeSaveKey());
          return S.gem===3210 && S.party.join()==='0,4,8,12,' &&
          S.parties.length===5 && S.parties.slice(1).every(p=>p.length===5&&p.every(id=>id===null)) &&
          !JSON.parse(raw).parties && (await saveStore.read(activeSaveKey()))===null;}""")
        button('編成').click()
        assert page.get_by_role('heading', name='編成',exact=True).is_visible()
        assert page.locator('.party-presets button').evaluate_all('es=>es.length===5 && es.every(e=>e.offsetWidth>=44 && e.offsetHeight>=44)')
        choose(1)
        page.wait_for_function('!saveBusy && S.selectedParty===1')
        assert page.evaluate("async()=>JSON.parse((await saveStore.read(activeSaveKey())).payload).parties[0].join()==='0,4,8,12,'")
        capture(page,out,'01-empty-pt2')
        button('ホーム').click()
        button('クエスト').click()
        button('ストーリー').click()
        page.locator('.choice-list button').first.click()
        page.locator('.quest:not(:disabled)').nth(1).click()
        assert button('出撃').is_disabled()
        assert page.locator('.quest-confirmation').inner_text().find('PT2')>=0
        assert page.evaluate('pendingQuest.n===2 && pendingQuest.mode==="normal"')
        capture(page,out,'02-empty-party-quest')
        page.once('dialog',lambda dialog:dialog.dismiss())
        page.evaluate('()=>trialStart(2,"normal")')
        assert page.evaluate('trialNow().energy===25 && trialNow().pending===null && B===null')
        button('編成').click()
        slot=lambda index:page.locator('.formation-slot button').nth(index)
        tile=lambda unit:page.locator(f'.character-list button[onclick="equip({unit})"]')
        slot(0).click()
        tile(4).click()
        page.wait_for_function('!saveBusy && S.party[0]===4')
        slot(1).click()
        assert tile(4).count()==0
        invalid=page.evaluate("""async()=>{const revision=saveRevision;await equip(4);return revision===saveRevision && S.party[1]===null;}""")
        assert invalid
        tile(0).click()
        page.wait_for_function('!saveBusy && S.party[1]===0')
        slot(1).click()
        button('左へ').click()
        page.wait_for_function('!saveBusy && S.party[0]===0 && S.party[1]===4')
        page.get_by_role('combobox',name='編成の順序').select_option('rank')
        assert page.locator('.character-list .unit-tile').evaluate_all('es=>es.every(e=>Math.abs(e.offsetWidth-e.offsetHeight)<=1)')
        assert page.locator('.character-list').evaluate("e=>getComputedStyle(e).gridTemplateColumns.split(' ').length===5")
        assert page.evaluate('document.documentElement.scrollWidth===innerWidth')
        capture(page,out,'03-edited-pt2')
        button('クエスト確認へ戻る').click()
        assert page.evaluate('pendingQuest.n===2 && S.selectedParty===1 && trialNow().energy===25')
        assert button('出撃').is_enabled()
        capture(page,out,'04-quest-ready-pt2')
        button('出撃').click()
        page.locator('.battle-arena').wait_for()
        assert page.evaluate('B.n===2 && B.leader===leaderFor(S.parties[1]) && B.max===partyMaxHp(S.parties[1]) && activeParty().join()==="0,4" && trialNow().energy===21')
        capture(page,out,'05-battle-pt2')
        page.evaluate('finish(false,{})')
        page.get_by_role('heading',name='敗北',exact=True).wait_for()
        button('クエスト一覧へ').click()
        button('ホーム').click()
        button('編成').click()
        assert page.evaluate('S.selectedParty===1 && S.parties[0].join()==="0,4,8,12,"')
        choose(4)
        page.wait_for_function('!saveBusy && S.selectedParty===4')
        page.reload()
        assert page.evaluate('async()=>await saveReady && S.selectedParty===4 && S.party.every(id=>id===null)')
        button('編成').click()
        choose(1)
        page.wait_for_function('!saveBusy && S.selectedParty===1 && S.party.join()==="0,4,,,"')
        slot(1).click()
        button('外す').click()
        page.wait_for_function('!saveBusy && S.party[1]===null && S.parties[0][1]===4')
        other=open_page(context,url)
        other.get_by_role('button',name='編成',exact=True).click()
        choose(2)
        page.wait_for_function('!saveBusy && S.selectedParty===2')
        other.once('dialog',lambda dialog:dialog.dismiss())
        other.locator('.party-presets button').nth(3).click()
        other.wait_for_function('!saveBusy')
        assert other.evaluate('S.selectedParty===1')
        other.reload()
        assert other.evaluate('async()=>await saveReady && S.selectedParty===2')
        if width==390:
            page.reload()
            assert page.evaluate('async()=>await saveReady && S.selectedParty===2')
            button('クエスト').click()
            for mode,label in (('raid','降臨'),('event','イベント'),('gather','素材採取')):
                page.get_by_role('button',name=label,exact=False).first.click()
                if mode!='gather':
                    page.locator('.choice-list button').first.click()
                page.locator('.quest:not(:disabled)').first.click()
                chosen=page.evaluate('pendingQuest')
                assert chosen['mode']==mode
                button('編成').click()
                button('クエスト確認へ戻る').click()
                assert page.evaluate('pendingQuest')==chosen
                assert button('出撃').is_disabled()
                button('クエスト一覧へ戻る').click()
                button('カテゴリへ戻る').click()
    print(browser.browser_type.name,width,'migration, five saved parties, route, battle roster and concurrent conflict PASS',flush=True)


def legacy_indexeddb(browser,url):
    ctx=browser.new_context()
    with ctx:
        page=open_page(ctx,url)
        payload=page.evaluate("""async()=>{const {parties,selectedParty,...old}=S;
          old.party=[4,0];const raw=JSON.stringify(old);
          if (!await saveStore.write(activeSaveKey(),0,raw)) throw Error('legacy fixture');
          return raw;}""")
        page.reload()
        assert page.evaluate("""async raw=>await saveReady && S.selectedParty===0 &&
          S.party.join()==='4,0,,,' && (await saveStore.read(activeSaveKey())).payload===raw""",payload)
        page.get_by_role('button',name='編成',exact=True).click()
        page.locator('.party-presets button').nth(2).click()
        page.wait_for_function('!saveBusy && S.selectedParty===2 && saveRevision===2')
        assert page.evaluate("""async()=>{const record=await saveStore.read(activeSaveKey());
          const state=JSON.parse(record.payload);
          return record.revision===2 && state.parties[0].join()==='4,0,,,' && state.selectedParty===2;}""")
    print(browser.browser_type.name,'legacy IndexedDB migrated through the normal next save PASS',flush=True)


def corrupted(browser,url):
    for kind in ('legacy','structured'):
        ctx=browser.new_context()
        with ctx:
            page=open_page(ctx,url)
            payload=page.evaluate("""kind=>{
              const state={...S};
              if(kind==='legacy') {delete state.parties;delete state.selectedParty;state.party=[0,0];}
              else {state.parties=[...S.parties];state.parties[1]=[0,0,null,null,null];}
              return JSON.stringify(state);
            }""",kind)
            if kind=='legacy':
                page.evaluate('(p)=>localStorage.setItem(activeSaveKey(),p)',payload)
            else:
                assert page.evaluate('(p)=>saveStore.write(activeSaveKey(),0,p)',payload)
            page.reload()
            page.get_by_role('heading',name='セーブを読み込めません').wait_for()
            assert page.evaluate('async()=>!(await saveReady) && saveBlocked && !(await commitSave(S))')
            assert page.evaluate("""async({payload,kind})=>kind==='legacy'
              ? localStorage.getItem(activeSaveKey())===payload && (await saveStore.read(activeSaveKey()))===null
              : (await saveStore.read(activeSaveKey())).payload===payload;""",{'payload':payload,'kind':kind})
    print(browser.browser_type.name,'malformed legacy and structured saves preserved byte-for-byte PASS',flush=True)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('site',type=Path)
    parser.add_argument('--out',type=Path)
    parser.add_argument('--webkit',action='store_true')
    args=parser.parse_args()
    if args.out:
        args.out.mkdir(parents=True,exist_ok=True)
    with ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=args.site)) as server,sync_playwright() as p:
        Thread(target=server.serve_forever,daemon=True).start()
        browser=p.webkit.launch(executable_path=os.getenv('ASTRAL_WEBKIT_EXECUTABLE')) if args.webkit else p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
        url=f'http://127.0.0.1:{server.server_port}/trial-137/'
        for width in (390,320,768):
            run(browser,url,width,args.out if width==390 else None)
        legacy_indexeddb(browser,url)
        corrupted(browser,url)
        browser.close()


if __name__=='__main__':
    main()
