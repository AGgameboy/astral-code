"""Read-only browser audit of live combat formulas under seeded synthetic inputs."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright
import json
from pathlib import Path
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*args): pass
s=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=Path(__file__).resolve().parents[1]))
Thread(target=s.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{s.server_port}'
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 p=b.new_page(service_workers='block')
 p.goto(url)
 result=p.evaluate("""async()=>{
   await saveReady;
   renderBattle=renderRaidIntermission=renderBattleResult=()=>{}; gameAudio.setTrack=gameAudio.effect=()=>{}; save=()=>{};
   const realFinish=finish; withSaveLock=()=>{};
   finish=(win,effect,turnResolved)=>{
     if(B.finished) return;
     const final=!win||B.wave+1===B.waves.length;
     realFinish(win,effect,turnResolved);
     if(final) B.result=win;
     else nextRaidWave();
   };
   const realLeader=leaderFor; const realSpecies=speciesBonus;
   battleEffects.play=()=>{};
   const groups=[
     ['初期',[0,4,8,12],1,7,0], ['中間',[30,31,32,33,35],25,7,0], ['低レアLv50',[0,4,8,12,20],50,7,0], ['高レアLv50',[43,6,7,25,41],50,7,0], ['進化Lv70',[7,3,11,15,19],70,7,1]
   ];
   const out=[];
   const modes={normal:150,event:60,raid:72,gather:18};
   const cases=Object.entries(modes).flatMap(([mode,count])=>Array.from({length:count},(_,i)=>[mode,i+1]));
   const seedSets={fixed:[0,7,19,37,61],extra:[73,127,257,997,2027]};
   const rewards={};
   for (const [mode,count] of Object.entries(modes)) {
     if(mode==='gather') continue;
     rewards[mode]=Array.from({length:count},(_,i)=>{
       const n=i+1,q=questFor(n,mode);
       if(mode==='raid') return n<=6?0:trialRaidReward(n,q,{}).gem;
       if(mode==='event') return n<=eventQuests.length?eventRewards.gem:expandedEventReward(n,q.element,{}).gem;
       return n<=legacyNormalLimit?normalRewards.gem:expandedNormalReward(n,q.element,{}).gem;
     });
   }
   const economy={initial:fresh().gem,legacyNormalLimit,legacyEvent:eventQuests.length,
      rewards, gatherTiers, costs:[upgradeCost(1,49),upgradeCost(50,20)]};
   const originalRandom=Math.random;
   for(const repeat of [0,1,2,3]) for(const [name,party,lv,moves,form] of groups)
     for(const [mode,stage] of cases){
     const trials=[];
     for(const seed of [...seedSets.fixed,...seedSets.extra]){
       let state=seed;
       Math.random=()=>{state=(Math.imul(state,1664525)+1013904223)>>>0;return state/4294967296;};
       leaderFor=repeat===3?()=>null:realLeader; speciesBonus=repeat===1?()=>0:realSpecies;
       const roster=[...party];

       S={...fresh(),stage:150,eventCleared:60,raidCleared:6,trialRaidProgress:Object.fromEntries(trialRaidBosses.map(b=>[b.id,6])),party:roster,owned:Object.fromEntries(party.map(id=>[id,1])),evolutionForms:Object.fromEntries(party.map(id=>[id,form])),levels:Object.fromEntries(party.map(id=>[id,lv]))};
       gatherElement=Math.floor((stage-1)/3);const id=mode==='gather'?(stage-1)%3+1:stage;start(id,mode);
       if (B?.mode!==mode || B.n!==id || B.finished) throw Error("invalid scenario");
       for(let t=0;t<60&&!B.finished;t++){
         for(const id of party){
           const kind=units[id].kind ?? unitSkillKinds[id], incoming=raidBurstReady()&&B.enemyTurns===1;
           if (((kind==='convert'||kind==='barrier'||kind==='amplify')&&(kind!=='barrier'||incoming))||(['heal','tide','sanctuary'].includes(kind)&&B.hp<=B.max-220&&(kind!=='sanctuary'||incoming))||
               (['strike','frost','barrage','siphon','curse','blaze'].includes(kind))){
             active(id);
           }
           if(B.finished) break;
         }
         if(B.finished) break;
         const eSet=[...new Set(party.map(id=>units[id].e))];
         const activeElements=[...eSet,6];
         for(let move=0;move<(repeat===2?4:moves);move++){
           const options=B.hand.flatMap((e,i)=>{
             if(!activeElements.includes(e))return [];
             const slot=B.slots.findIndex((s,i)=>s.length<4&&s[0]===e && i!==sealedField());
             const target=slot>=0 ? slot : B.slots.findIndex((s,i)=>s.length===0 && i!==sealedField());
             if(target<0)return [];
             const size=B.slots[target].length;
             const healNeed=B.hp<B.max-140 || (B.enemyTurns===1&&raidBurstReady());
             const score=e===6?(healNeed?4:0.1):(affinity(e,B.quest.element)*party.filter(id=>units[id].e===e).length);
             return [{e,i,target,priority:score+(size===1||size===3?2:0)}];
           }).sort((a,b)=>b.priority-a.priority);
           if(!options.length)break;
           const {i,e,target}=options[0];
           B.slots[target].push(e);
           B.hand[i]=rand();
         }
         resolve();
       }
       trials.push([B.result===true?1:0,B.turn,Math.max(0,B.hp),B.wave+1]);
     }
     out.push({name,stage,mode,repeat,trials});
   }
   Math.random=originalRandom;
   return {seedSets,groups,economy,rows:out};
 }""")
 b.close()
 out=Path(__file__).resolve().parents[1]/'art-direction/reviews/task-057p/balance-results.json'
 out.write_text(json.dumps(result,ensure_ascii=False,separators=(',',':'))+'\n')
 print(len(result['rows']), 'groups ×', len(result['rows'][0]['trials']), 'seeds')
