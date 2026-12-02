const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const assert = require('node:assert/strict');
const root = path.resolve(__dirname, '../../..');
const n = Number(process.argv[2] ?? 1667);
assert(Number.isSafeInteger(n) && n > 0);
const noop = () => {};
const node = { addEventListener: noop, classList: { toggle: noop }, querySelector: () => null };
const clock = { now: 1000 };
const panelPolicies = process.argv.includes('--panel-policies');
const box = vm.createContext({
  clock, panelPolicies,
  document: { getElementById: () => node, addEventListener: noop },
  window: { addEventListener: noop }, location: { search: '' }, URLSearchParams,
  localStorage: { getItem: () => null }, performance: { now: () => clock.now },
  gameAudio: { setTrack: noop, effect: noop }, battleEffects: { stop: noop },
  clearInterval: noop, clearTimeout: noop, crypto: { randomUUID: () => 'isolated-audit', getRandomValues: a => a },
  trials: n, valgasBreakdown: panelPolicies || process.argv.includes('--valgas-breakdown'), valgasFollowup: panelPolicies || process.argv.includes('--valgas-followup') || process.argv.includes('--valgas-breakdown'), valgasTuning: panelPolicies || process.argv.includes('--valgas-tuning') || process.argv.includes('--valgas-followup') || process.argv.includes('--valgas-breakdown'), raidFactors: process.argv.includes('--raid-factors'), raidSweep: process.argv.includes('--raid-sweep') || process.argv.includes('--raid-focus'),
  raidFocus: process.argv.includes('--raid-focus'), assert, console,
});
const html = fs.readFileSync(path.join(root, 'index.html'), 'utf8');
const script = html.split('<script>').at(-1).split('</script>')[0].split("gameAudio.bind($('music-volume')")[0];
const roster = fs.readFileSync(path.join(root, 'roster-expansion.js'), 'utf8');
vm.runInContext(roster + '\n' + script, box, { filename: 'game-scripts.js' });
const data = vm.runInContext(`
(() => {
  let state=0x130a4201;
  Math.random=()=> {
    state=(Math.imul(1664525,state)+1013904223)>>>0;
    return state/4294967296;
  };
  let effect, result, pendingWave;
  renderBattle=(fx)=>{effect=fx};
  warmNextRaidArt=()=>{};
  begin=()=>{if(!B.end) B.end=performance.now()+turnSeconds()*1000;};
  updateBattlePlacement=()=>{};
  finish=(win,fx,resolved=false)=>{
    effect=fx;
    if(win && B.wave+1<B.waves.length){
      if(resolved) B.turn++;
      pendingWave=true;
    } else {B.finished=true;result=win?'win':'defeat';}
  };
  const init=(party,level=1,forms={})=>{
    S={...fresh(),stage:normalLimit,eventCleared:eventLimit,raidCleared:raidQuests.length,
      party,owned:Object.fromEntries(units.map(u=>[u.id,1])),
      levels:Object.fromEntries(party.map(id=>[id,level])),evolutionForms:forms};
    S.trialRaidProgress=Object.fromEntries(trialRaidBosses.map((_,i)=>[i+1,raidQuests.length]));
  };
  const profiles=[];
  for(const u of units) for(const form of evolutionIds.has(u.id)?[0,1]:[null]){
    init([u.id],1,form===null?{}:{[u.id]:form});
    start(1,'normal');
    assert.equal(B.max,partyMaxHp([u.id]));
    const initial=firstSkillTurn(u), recast=skillFor(u).recast;
    B.enemy=B.emax=1e8;
    B.turn=initial-1;active(u.id);assert.equal(B.skillUsedAt[u.id],undefined);
    B.turn=initial;active(u.id);assert.equal(B.skillUsedAt[u.id],initial);
    B.turn=initial+recast;active(u.id);assert.equal(B.skillUsedAt[u.id],initial);
    B.turn++;active(u.id);assert.equal(B.skillUsedAt[u.id],initial+recast+1);
    S.levels[u.id]=levelCap(u);
    profiles.push({id:u.id,name:u.n,form,element:u.e,species:speciesByUnit.get(u.id)??null,
      levelCap:levelCap(u),attackAtCap:power(u),healthAtCap:unitHealth(u),initial,recast,
      leader:u.leader??leaderSkills[u.id]});
  }
  assert.equal(profiles.length,66);
  init([0,4,8,12,11]);
  assert.equal(speciesBonus(speciesCounts(S.party).get('人間')),20);
  assert.deepEqual([0,1,2,3,4,5].map(n=>speciesBonus(n)),[0,0,5,10,15,20]);
  assert.equal(turnSeconds(),6);
  init([0,4,8,12]);start(1,'normal');
  assert.equal(turnSeconds(),5);
  B.slots[0]=[0,0,0,0,0];assert.equal(canPlace(0,1),false);
  B.end=1000;assert.equal(canPlace(1,1),false);
  const affinityMatrix=units.slice(0,6).map((_,a)=>units.slice(0,6).map((_,e)=>affinity(a,e)));
  const teams=raidFactors||valgasTuning ? [['mixed',[15,7,29,11,28],30],['water',[7,25,6,5,31],50],
    ['dark',[19,28,18,17,34],50]] : raidSweep ? [['mixed',[15,7,29,11,28],30]] : [
    ['starter',[0,4,8,12,null],1],['mixed',[15,7,29,11,28],30],
    ['water',[7,25,6,5,31],50],['dark',[19,28,18,17,34],50],
  ];
  if(valgasFollowup) teams.push(['mixed',[15,7,29,11,28],50],
    ['water',[7,25,6,5,31],30],['dark',[19,28,18,17,34],30]);
  if(valgasBreakdown) {
    const matched=teams.filter(([team,,level])=>level===50 && (panelPolicies||team==='mixed'||team==='water'));
    teams.splice(0,teams.length,...matched);
  }
  const variations=['baseline','final-element','final-hp','final-hit-burst','final-tempo-phase',
    'vanguard','no-seal-veil','three-moves','healing-priority'];
  const raidDefinitions=raidFactors ? [raidQuests.length,raidLimit].map(n=>raidWaves(n)) : undefined;
  const tuning=['baseline','hp-85','hp-70','tempo','hp-85-tempo','hp-70-tempo'];
  const scenarios=valgasFollowup ? ['baseline','hp-70-tempo'].map(v=>['raid',raidQuests.length,v]) : valgasTuning ? [[ 'raid',raidQuests.length-1,'baseline'],
    ...tuning.map(v=>['raid',raidQuests.length,v])] : raidFactors ? [raidQuests.length,raidLimit].flatMap(n=>variations.map(v=>['raid',n,v])) : raidFocus ? [['raid',raidQuests.length],['raid',raidLimit]] : raidSweep ? Array.from({length:raidLimit},(_,i)=>['raid',i+1]) : [['normal',1],['normal',20],['normal',normalLimit],
    ['event',1],['event',eventLimit],['gather',1],['gather',3],
    ...Array.from({length:raidQuests.length},(_,i)=>['raid',i+1]),
    ['raid',raidQuests.length+1],['raid',raidLimit]];
  const cases=panelPolicies ? scenarios.flatMap(([mode,stage,v])=>
    ['legal-old','legal-redraw'].map(policy=>[mode,stage,v,policy])) : scenarios;
  const rows=[], followup=[];
  const waveRows=[];
  for(const [team,party,level] of teams) for(const [mode,stage,variation,policy] of cases){
    if(raidSweep) state=0x130a4201;
    const row={team,party,level,mode,stage,trials,wins:0,defeats:0,turnCaps:0,
      turns:0,damageTaken:0,healing:0,attackMarkers:0,healMarkers:0,skills:0};
    if(raidFactors||valgasTuning) row.variation=variation;
    if(panelPolicies) Object.assign(row,{policy,redraws:0,placements:0});
    if(valgasTuning) Object.assign(row,{winTurns:0,defeatTurns:0});
    if(raidSweep||raidFactors||valgasTuning) Object.assign(row,{finalHp:0,enemyHits:0,enemyBursts:0});
    const byWave=[];
    for(let j=0;j<trials;j++){
      if(raidSweep||raidFactors||valgasTuning) state=(0x130a4201+Math.imul(j+(raidFocus?100:0),0x9e3779b1))>>>0;
      clock.now=1000;
      init(party,level);start(stage,mode);
      assert(B && B.mode===mode && B.n===stage);
      if(raidFactors && variation!=='baseline'){
        const donor=raidDefinitions[stage===raidLimit?0:1], final={...B.waves.at(-1)};
        const source=donor.at(-1);
        const keys={
          'final-element':['element'],'final-hp':['hp'],'final-hit-burst':['hit','burst'],
          'final-tempo-phase':['interval','cycle','phase'],
        }[variation] ?? [];
        for(const key of keys) final[key]=source[key];
        B.waves=[...(variation==='vanguard'?donor:B.waves).slice(0,-1),final];
        // Keep initial hand identical to baseline, except where the first wave mechanics legitimately differ.
        state=(0x130a4201+Math.imul(j,0x9e3779b1))>>>0;
        loadWave();
      }
      if(valgasTuning && variation!=='baseline'){
        const final={...B.waves.at(-1)};
        if(variation.startsWith('hp-')) final.hp=Math.round(final.hp*(variation.startsWith('hp-85')?.85:.70));
        if(variation.endsWith('tempo')) Object.assign(final,{interval:3,cycle:3});
        B.waves=[...B.waves.slice(0,-1),final];
      }
      let turns=0, iterations=0;
      const snapshots=[];
      const before={damage:row.damageTaken,healing:row.healing,skills:row.skills};
      const cap=valgasFollowup?120:30;
      result=null;pendingWave=false;
      let lastWave=-1;
      while(!result && turns<cap){
        let metrics;
        if(valgasBreakdown){
          metrics=byWave[B.wave]??={reached:0,entryHp:0,turns:0,normal:0,strong:0,attackTurns:0,
            panelDamage:0,skillDamage:0,skills:0,damage:0,healing:0};
          if(lastWave!==B.wave){metrics.reached++;metrics.entryHp+=B.hp;lastWave=B.wave;}
        }
        assert(++iterations<=cap+B.waves.length,'Unexpected wave loop');
        if(variation==='no-seal-veil'){B.sealAt=0;B.barrierAt=0;}
        if(B.turn>=3){
          for(const id of activeParty()){
            if(!skillRemaining(units[id])){
              effect=null;active(id);row.skills++;
              if(metrics){metrics.skills++;metrics.skillDamage+=effect?.damage??0;metrics.healing+=effect?.heal??0;}
              row.healing+=effect?.heal??0;
              if(result||pendingWave)break;
            }
          }
        }
        if(pendingWave){pendingWave=false;B.wave++;loadWave();continue;}
        if(result)break;
        // Greedy placements: protect low HP, then match attack panels; rerolls are real.
        for(let move=0;move<(variation==='three-moves'?3:5);move++){
          let best;
          if(panelPolicies && move>0)clock.now+=900;
          for(let e=0;e<7;e++){
            const indexes=B.hand.flatMap((v,i)=>v===e?[i]:[]);
            const contiguous=[];
            for(const index of indexes){
              if(!contiguous.length || contiguous.at(-1).at(-1)+1!==index)contiguous.push([]);
              contiguous.at(-1).push(index);
            }
            for(const indices of panelPolicies ? contiguous : [indexes]) {
            const allies=activeParty().filter(id=>units[id].e===e).length;
            if(!indices.length || (!allies && e!==6))continue;
            for(let slot=0;slot<5;slot++){
              if(!canPlace(slot,indices.length)||B.slots[slot].some(v=>v!==e))continue;
              const count=B.slots[slot].length+indices.length;
              const score=(count>=2?3:0)+(count>=4?3:0)+indices.length+allies+
                (e===6?(B.hp<(variation==='healing-priority'?.9:.65)*B.max?5:-3):affinity(e,B.quest.element));
              if(!best||score>best.score) best={slot,indices,score};
            }
          }
          }
          if((!best||best.score<2) && policy==='legal-redraw'){
            const index=B.hand.findIndex(e=>e!==6 && !activeParty().some(id=>units[id].e===e));
            if(index>=0){
              // Reserve one field for off-color panels, away from normal scoring fields.
              const slot=B.slots.findLastIndex((cells,s)=>canPlace(s,1) &&
                cells.every(e=>e!==6 && !activeParty().some(id=>units[id].e===e)));
              if(slot>=0){best={slot,indices:[index],score:2};row.redraws++;}
            }
          }
          if(!best||best.score<2)break;
          if(panelPolicies){
            assert(best.indices.every((i,k)=>k===0||i===best.indices[k-1]+1));
            row.placements++;
          }
          assert(place(best.indices,best.slot));
        }
        const expected=[];
        for(let f=0;f<5;f++){
          if(f===sealedField())continue;
          for(const id of activeParty()){
            const el=units[id].e;
            const count=B.slots[f].filter(x=>x===el).length;
            if(count>=2)expected.push(el+':'+(count>=4)+':'+f);
          }
          row.healMarkers+=Math.floor(B.slots[f].filter(x=>x===6).length/2);
        }
        effect=null;resolve();turns++;
        assert(effect && Number.isFinite(B.hp) && Number.isFinite(B.enemy));
        assert.equal(effect.attacks.map(a=>a.element+':'+a.strong+':'+a.field).join('|'),expected.join('|'));
        if(metrics){
          metrics.turns++;
          metrics.attackTurns+=Number(expected.length>0);
          const strong=effect.attacks.filter(a=>a.strong).length;
          metrics.strong+=strong;metrics.normal+=expected.length-strong;
          metrics.panelDamage+=effect.damage??0;metrics.damage+=effect.hit??0;metrics.healing+=effect.heal??0;
        }
        row.attackMarkers+=expected.length;
        row.damageTaken+=effect.hit??0;
        if(raidSweep||raidFactors||valgasTuning){row.enemyHits+=Number(effect.hit>0);row.enemyBursts+=Number(Boolean(effect.burst));}
        row.healing+=effect.heal??0;
        if(pendingWave){pendingWave=false;B.wave++;loadWave();}
        if(valgasFollowup && (turns===30||turns===60||turns===120)){
          snapshots.push({turns,outcome:result??'cutoff',wave:B.wave+1,enemyHp:Math.max(0,B.enemy)});
        }
      }
      if(valgasFollowup) followup.push({team,level,variation,...(policy?{policy}:{}),trial:j,
        seed:(0x130a4201+Math.imul(j,0x9e3779b1))>>>0, outcome:result??'cutoff',turns,
        wave:B.wave+1,enemyHp:Math.max(0,B.enemy),damage:row.damageTaken-before.damage,
        healing:row.healing-before.healing,skills:row.skills-before.skills,snapshots});
      row.turns+=turns;
      if(raidSweep||raidFactors||valgasTuning)row.finalHp+=Math.max(0,B.hp);
      if(result==='win'){row.wins++;if(valgasTuning)row.winTurns+=turns;}
      else if(result==='defeat'){row.defeats++;if(valgasTuning)row.defeatTurns+=turns;}
      else row.turnCaps++;
    }
    if(valgasBreakdown) byWave.forEach((metrics,i)=>waveRows.push({team,level,variation,...(policy?{policy}:{}),wave:i+1,...metrics}));
    rows.push(row);
  }
  const pulls={3:0,4:0,5:0,6:0},base={3:0,4:0,5:0,6:0};
  let pity=0, guarantee=0;
  for(let i=0;i<100000;i++){
    const chance=Math.random(), ordinary=drawRank(chance);
    base[ordinary]++;
    const rank=++pity>=100?6:ordinary;
    if(pity===100&&ordinary!==6)guarantee++;
    if(rank===6)pity=0;
    pulls[rank]++;
  }
  return {seed:'0x130a4201',raidDefinitions,waveRows:valgasBreakdown?waveRows:undefined,followup:valgasFollowup?followup:undefined,profiles,affinityMatrix,rows,base,pulls,guarantee,
    limits:{normal:normalLimit,event:eventLimit,raid:raidLimit,gather:gatherTiers.length},
    summonPoolSizes:Object.fromEntries([...summonPools].map(([rank,pool])=>[rank,pool.length]))};
})()
`, box, {filename:'audit-model.js'});
const out = process.argv[3] ?? __dirname;
fs.mkdirSync(out,{recursive:true});
fs.writeFileSync(path.join(out,'results.json'),JSON.stringify(data,null,2)+'\n');
const columns=Object.keys(data.rows[0]).filter(key=>key!=='party');
fs.writeFileSync(path.join(out,'battles.csv'),[
  [...columns,'win_rate','mean_turns','mean_damage_taken','mean_healing'].join(','),
  ...data.rows.map(row=>[...columns.map(c=>row[c]),row.wins/row.trials,row.turns/row.trials,
    row.damageTaken/row.trials,row.healing/row.trials].join(',')),
].join('\n')+'\n');
console.log(data.rows.length, 'scenarios,', data.rows.length*n, 'battles');
