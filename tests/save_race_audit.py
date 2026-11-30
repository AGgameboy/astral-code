"""Exercise actual save transactions with competing tabs and log state transitions."""
import asyncio
import json
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.async_api import async_playwright


class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


server = ThreadingHTTPServer(('127.0.0.1', 0), partial(Handler, directory=Path(__file__).resolve().parents[1]))
Thread(target=server.serve_forever, daemon=True).start()
url = f'http://127.0.0.1:{server.server_port}'
operations = [
    ("go('gacha')", "pull(1)"),
    ("start(1,'gather')", "finish(true,{})"),
    ("go('growth');detail(0)", "upgrade(0)"),
    ("go('growth');detail(11)", "evolve(11)"),
    ("start(1,'normal')", "finish(true,{})"),
    ("start(7,'event')", "finish(true,{})"),
    ("start(7,'raid');await finish(true,{});nextRaidWave()", "finish(true,{})"),
    ("go('stage');selectQuestMode('event')", "exchangeEventOre()"),
]
trace = """() => {
 const events=window.trace=[];
 const summarize=state=>[state.gold,state.gem,state.materials?.[0],state.materials?.dust,
   state.lastGatherReceipt,state.lastEvolutionReceipt,state.eventPoints];
 function record(type,values) { events.push([performance.timeOrigin+performance.now(),type,...values]); }
 const request=navigator.locks.request.bind(navigator.locks);
 navigator.locks.request=(name,options,action)=>request(name,options,async lock=>{
   record('lock',[!!lock,saveRevision]);
   try{return await action(lock)}finally{record('unlock',[saveRevision]);}
 });
 const original=saveStore.write;
 saveStore.write=async(key,revision,payload)=>{
   record('attempt',[revision,...summarize(JSON.parse(payload))]);
   const result=await original(key,revision,payload);
   record('persisted',[result?.revision??null]);
   return result;
 };
 addEventListener('storage',e=>{if(e.key==='astralSave'&&e.newValue)
   record('storage',summarize(JSON.parse(e.newValue)));});
}"""


async def audit():
    async with async_playwright() as runner:
        browser = await runner.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
        for width,height in [(320,568),(390,844)]:
            context = await browser.new_context(viewport={'width':width,'height':height},
                                                is_mobile=True,has_touch=True,reduced_motion='reduce')
            a,b = await asyncio.gather(context.new_page(),context.new_page())
            async def dismiss(dialog):
                await dialog.accept()
            for tab in (a,b):
                tab.on('dialog',dismiss)
                await tab.goto(url)
                assert await tab.evaluate('saveReady')
            for run in range(32):
                await a.evaluate("""async()=>{
                  Object.assign(S,{stage:45,eventCleared:6,gem:3000,gold:3000,pity:0,summon:null,
                    levels:{11:50},materials:{0:9,dust:9},owned:{0:1,4:1,8:1,12:1,11:1},
                    evolutionForms:{11:0},evolutionStock:{p36:2,e2:1,s1:1},eventPoints:6,
                    eventFirstClears:{},trialRaidFirstClears:{},trialRaidProgress:{},evolutionMisses:{}});
                  await save();
                }""")
                await asyncio.gather(a.reload(),b.reload())
                for tab in (a,b):
                    assert await tab.evaluate('saveReady')
                    await tab.evaluate(trace)
                before = await a.evaluate('saveRevision')
                op_a = operations[run%8]
                op_b = operations[run%8 if run<16 else (run+1)%8]
                await asyncio.gather(a.evaluate(f'async()=>{{{op_a[0]}}}'),b.evaluate(f'async()=>{{{op_b[0]}}}'))
                if 8 <= run < 16:
                    # The first tab has released its lock. The second still has the old revision.
                    await a.evaluate(op_a[1])
                    await b.evaluate(op_b[1])
                else:
                    await asyncio.gather(a.evaluate(op_a[1]),b.evaluate(op_b[1]))
                traces = await asyncio.gather(a.evaluate('window.trace'),b.evaluate('window.trace'))
                records = await asyncio.gather(a.evaluate("saveStore.read('astralSave')"),b.evaluate("saveStore.read('astralSave')"))
                states = await asyncio.gather(a.evaluate('[saveRevision,S.gold,S.gem,S.lastGatherReceipt,S.lastEvolutionReceipt]'),
                                              b.evaluate('[saveRevision,S.gold,S.gem,S.lastGatherReceipt,S.lastEvolutionReceipt]'))
                print(json.dumps({'width':width,'run':run,'before':before,'traces':traces,
                                  'memory':states,'durableRevision':records[0]['revision']},ensure_ascii=False),flush=True)
                assert records[0] == records[1] and records[0]['revision'] == before+1
                assert sum(event[1]=='persisted' and event[2]==before+1 for events in traces for event in events)==1
                await a.reload()
                assert await a.evaluate('saveReady')
                assert await a.evaluate('saveRevision') == before+1
            print(width,'PASS 32 races including 8 forced stale writes and 16 mixed operations',flush=True)
            await context.close()


if __name__ == '__main__':
    asyncio.run(audit())
