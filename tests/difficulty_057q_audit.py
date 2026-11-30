"""Compare candidate tuning in an isolated browser using the actual combat engine."""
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
   renderBattle=renderRaidIntermission=renderBattleResult=()=>{};
   gameAudio.setTrack=gameAudio.effect=()=>{};
   battleEffects.play=()=>{};
   withSaveLock=()=>{};
   const realFinish=finish;
   finish=(win,effect,turnResolved)=>{
     if(B.finished) return;
     const final=!win||B.wave+1===B.waves.length;
     realFinish(win,effect,turnResolved);
     if(final) {
       B.result=win;
       B.cause=win?'clear':effect.burst?'burst':'normal';
     } else nextRaidWave();
   };
   const originalRandom=Math.random;
   const originalRaid=raidWaves, originalEvent=expandedEventWaves;
   const profiles={
     evolved:[7,3,11,15,19],
     water:[7,6,25,3,15],
     waterWind:[7,6,25,11,15],
     fire:[3,7,11,15,23],
     mixed:[7,11,15,19,23],
     mid:[30,31,32,33,35],
   };
   const highest=Array.from({length:12},(_,i)=>(i+1)*6);
   const tuning=Array.from({length:36},(_,i)=>3001+31*i);
   const fixed=Array.from({length:100},(_,i)=>41017+29*i);
   const extra=Array.from({length:100},(_,i)=>96013+41*i);
   const unlock={stage:150,eventCleared:60,raidCleared:6,
     trialRaidProgress:Object.fromEntries(trialRaidBosses.map(b=>[b.id,6]))};
   const raidOptions=[
     {hit:1,burst:1,tempo:0}, {hit:1.12,burst:1.15,tempo:0}, {hit:1.25,burst:1.30,tempo:0},
     {hit:1.45,burst:1.50,tempo:0}, {hit:1.65,burst:1.85,tempo:0},
     {hit:1.25,burst:1.30,tempo:1}, {hit:1.45,burst:1.55,tempo:1},
     {hit:1.60,burst:1.80,tempo:1}, {hit:1.75,burst:2.00,tempo:1},
     {hit:1.25,burst:1.10,tempo:1,cycle:2}, {hit:1.45,burst:1.35,tempo:1,cycle:2},
     {hit:1.45,burst:1.15,tempo:1,cycle:1}, {hit:1.45,burst:1.35,tempo:1,cycle:1},
     {hit:1.65,burst:1.50,tempo:1,cycle:1}, {hit:1.75,burst:1.70,tempo:1,cycle:1},
     ...[1.8,2.5,3.3].map(threat=>({hit:1.1,burst:1.2,tempo:1,cycle:1,threat}))
   ];
   function battle(mode,id,party,lv,form,moves,seed,options={},state=null) {
     let random=seed;
     Math.random=()=>{random=(Math.imul(random,1664525)+1013904223)>>>0;return random/4294967296;};
     raidWaves=n=>originalRaid(n).map((wave,index,waves)=>index===waves.length-1 ? {
       ...wave, hit:Math.round(wave.hit*(options.hit??1)),burst:Math.round(wave.burst*(options.burst??1)),
       cycle:options.cycle??wave.cycle,
       interval:Math.max(2,wave.interval-(options.tempo??0))
     }:wave);
     expandedEventWaves=n=>originalEvent(n).map(wave=>n>15 ? {
       ...wave,hit:Math.round(wave.hit*(options.event??(options.ramp
         ? n>=51 ? 1.85 : n>=36 ? 1.60 : 1.20 : 1))),
       veil:wave.veil||Boolean(options.ramp&&n>=36&&wave.boss&&wave.element!==5),
       interval:options.speed && n>=36 && wave.interval>2?wave.interval-1:wave.interval,
     }:wave);
     const defensive=options.defensive!==false;
     S=state??{...fresh(),...unlock,party,owned:Object.fromEntries(party.map(i=>[i,1])),
       evolutionForms:Object.fromEntries(party.map(i=>[i,form])),
       levels:Object.fromEntries(party.map(i=>[i,Math.min(lv,form&&evolutionIds.has(i)?70:50)]))};
     B=null;
     if(mode==='gather') gatherElement=options.element??0;
     start(id,mode);
     if(B?.mode!==mode || B.n!==id) throw Error('scenario locked '+mode+id);
       for(let t=0;t<60&&!B.finished;t++){
         for(const id of party){
           const kind=units[id].kind ?? unitSkillKinds[id], incoming=raidBurstReady()&&B.enemyTurns===1;
           const guardNow=defensive ? incoming || (B.enemyTurns===1 && B.hp < B.max*.55) : B.enemyTurns===1;
           const guard=['barrier','sanctuary'].includes(kind)&&guardNow;
           const heal=['heal','tide'].includes(kind)&&B.hp<=B.max-220;
           const attack=['strike','frost','barrage','siphon','curse','blaze'].includes(kind);
           if(guard||heal||attack||['convert','amplify'].includes(kind)) active(id);
           if(B.finished) break;
         }
         if(B.finished) break;
         const eSet=[...new Set(party.map(id=>units[id].e))];
         const activeElements=[...eSet,6];
         for(let move=0;move<moves;move++){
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
         const quest=B.quest;
         const guarded=B.guard>0||B.weaken>0||B.slots.some((slot,index)=>
           index!==sealedField() && slot.length>=4 && affinity(slot[0],quest.element)>1 &&
           party.some(id=>units[id].e===slot[0]));
         const burst=quest.burst;
         if(options.threat && quest.rank && B.enemyTurns===1 && raidBurstReady() && !guarded) {
           quest.burst=Math.round(burst*options.threat);
         }
         resolve();
         quest.burst=burst;
       }

     return [Number(B.result===true),B.turn,Math.max(0,B.hp),B.wave+1,B.cause??'turnLimit'];
   }
   function run(seeds,mode,id,profile,lv,form,moves,options) {
     return seeds.map(seed=>battle(mode,id,profiles[profile],lv,form,moves,seed,options));
   }
   const count=trials=>trials.reduce((sum,r)=>sum+r[0],0);
   const raid=[];
   for(const id of highest){
     const lineup=id===6?['water','waterWind']:(originalRaid(id).at(-1).element===2?['fire','evolved']:['mixed','evolved']);
     const options=id===6?[{burst:1},{burst:.90},{burst:.85},
       {hit:1.12,burst:1,cycle:1},{hit:1.25,burst:1.15,cycle:1},
       {hit:1.35,burst:1.3,cycle:1},{hit:1.5,burst:1.5,cycle:1},
       ...[1.8,2.5,3.3].map(threat=>({hit:1.1,burst:1.2,cycle:1,threat}))]:raidOptions;
     const tune=options.map(option=>lineup.map(profile=>run(tuning,'raid',id,profile,70,1,7,option)));
     const ranked=tune.map((group,i)=>({i,error:group.reduce((sum,t)=>sum+Math.abs(count(t)/tuning.length-.175),0)}))
       .sort((a,b)=>a.error-b.error||a.i-b.i);
     const best=ranked[0].i;
     const tactical=ranked.find(row=>options[row.i].threat).i;
     const compare=[...new Set([0,...(id===6?[1,2]:[]),best,tactical])];
     const evaluations=compare.map(i=>({
       index:i, option:options[i], runs:lineup.map(profile=>({
         profile, fixed:run(fixed,'raid',id,profile,70,1,7,options[i]),
         extra:run(extra,'raid',id,profile,70,1,7,options[i]),
         limited:run(fixed,'raid',id,profile,70,1,4,options[i]),
       }))
     }));
     const valgasControls=id===6?lineup.map(profile=>({profile,
       fixed:run(fixed,'raid',id,profile,70,1,7,{defensive:false}),
       extra:run(extra,'raid',id,profile,70,1,7,{defensive:false}),
       fixedLimited:run(fixed,'raid',id,profile,70,1,4,{defensive:false}),
     })):null;
     raid.push({id,lineup,options,tuningCounts:tune.map(group=>group.map(count)),best,tactical,evaluations,valgasControls});
   }
   const events=[];
   for(let id=1;id<=60;id++){
     for(const profile of ['mid','mixed']){
       const lv=profile==='mid'?25:50;
       events.push({id,profile,variants:[{}, {event:1.25}, {event:1.45,speed:true}, {event:1.65,speed:true}, {ramp:true,speed:true}].map(option=>({
         option,fixed:run(fixed,'event',id,profile,lv,0,7,option),
         extra:run(extra,'event',id,profile,lv,0,7,option),
         limited:run(fixed,'event',id,profile,lv,0,4,option),
       }))});
     }
   }
   const progression=[];
   for(const seed of [fixed[0],extra[0]]) for(const ore of [3,4]) {
     const state=fresh();
     const party=state.party.filter(id=>id!=null);
     state.party=party;
     state.materials={dust:0};
     const trial=[];
     function play(mode,id,element) {
       return battle(mode,id,party,1,0,7,seed+trial.length,{element},state)[0];
     }
     function upgradeParty() {
       for(const id of party){
         const key=units[id].e;
         for(let level=state.levels[id]??1;level<35;level++){
           const cost=upgradeCost(level,1);
           if(state.gold<cost.gold || (state.materials[key]??0)<cost.ore ||
              state.materials.dust<cost.dust) break;
           state.gold-=cost.gold;
           state.materials[key]-=cost.ore;
           state.materials.dust-=cost.dust;
           state.levels[id]=level+1;
         }
       }
     }
     for(let i=0;i<180&&state.stage<=40;i++){
       const id=state.stage;
       const win=play('normal',id);
       trial.push(['normal',id,win]);
       if(win){
         state.stage++;
         state.gold+=normalRewards.gold;
         state.gem+=normalRewards.gem;
       } else {
         if(state.stage<5) continue;
         const tier=state.stage>=20?2:1;
         const element=units[party[i%party.length]].e;
         const cleared=play('gather',tier,element);
         trial.push(['gather',tier,cleared,element]);
         if(cleared){
           const row=gatherTiers[tier-1];
           state.gold+=row.gold;
           state.materials[element]=(state.materials[element]??0)+(tier===2?ore:row.ore);
           state.materials.dust+=row.dust;
         }
       }
       upgradeParty();
     }
     progression.push({seed,ore,stage:state.stage,levels:state.levels,gold:state.gold,gem:state.gem,trial});
   }
   expandedEventWaves=originalEvent;
   raidWaves=originalRaid;
   Math.random=originalRandom;
   const landscape={};
   for(const mode of ['normal','event']){
     const normal=mode==='normal', limit=normal?normalLimit:eventLimit;
     landscape[mode]=Array.from({length:limit},(_,i)=>{
       const id=i+1;
       const expanded=normal?id>legacyNormalLimit:id>eventQuests.length;
       const waves=expanded?(normal?expandedNormalWaves(id):originalEvent(id)):[questFor(id,mode)];
       return {group:(normal?normalChapterIndex(id):eventGroupIndex(id))+1,
          elements:waves.map(wave=>wave.element),waves:waves.length};
     });
   }
   return {profiles,seeds:{tuning,fixed,extra},raid,events,progression,landscape};
 }""")
 b.close()
 out=Path(__file__).resolve().parents[1]/'art-direction/reviews/task-057q/comparison-results.json'
 out.write_text(json.dumps(result,ensure_ascii=False,separators=(',',':'))+'\n')
 print('PASS raid, event and progression comparisons')
