"""Run paired, seeded trials against the four TASK-150-47 comparison modes."""
import argparse
import csv
import json
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright

BASE = dict(level=50, party=[0, 4, 8, 12, 16], tactic=True, skills=True, evolved=False)
ARMS = {
    'starter': {},
    'guard': {'party':[13,4,8,12,0]},
    'evolved50': {'party':[15,3,7,11,19], 'evolved':True},
    'evolved70': {'party':[15,3,7,11,19], 'evolved':True, 'level':70},
}
SEEDS = [7, 19, 37] + [1009 + 131 * i for i in range(27)]
STAGES = {
    'orba6': ('raid',12,tuple(ARMS)), 'zephyra6': ('raid',18,tuple(ARMS)),
    'outside': ('raid',9,('starter',)), 'gather2': ('gather',2,('starter',)),
    'gather3': ('gather',3,('starter','guard')),
    'normal1': ('normal',1,('starter',)), 'normal30': ('normal',30,('guard',)),
}
MODES = ('control','hp','limit','both')
SYNTHETIC = """localStorage.setItem('astral137-astralSave',JSON.stringify({
  gem:3210,gold:1500,owned:{0:1,4:1,8:1,12:1},party:[0,4,8,12],
  levels:{},stage:40,pity:0,trialRaidProgress:{1:6}
}));"""
PLAY = """async({seed,mode,stage,level,party,tactic,skills,evolved})=>{
  go('stage');
  const owned=Object.fromEntries(party.map(id=>[id,1]));
  const levels=Object.fromEntries(party.map(id=>[id,level]));
  const evolutionForms=evolved?Object.fromEntries(party.map(id=>[id,1])):{};
  if (evolved && !party.every(id=>evolutionIds.has(id))) throw Error('Invalid evolved unit');
  const selected=[...party,...Array(5-party.length).fill(null)];
  const parties=[selected,...Array.from({length:4},()=>Array(5).fill(null))];
  if (!await commitSave({gem:3210,gold:1500,owned,levels,evolutionForms,party:selected,parties,selectedParty:0,
    stage:40,pity:0,trialRaidProgress:{1:6,2:6},trial137:trialNew()})) throw Error('Synthetic setup failed');
  if (!party.every(id=>level<=levelCap(units[id]) && (!evolved || !isBaseForm(units[id])))) throw Error('Invalid level cap');
  let rng=seed;
  const random=Math.random;
  const render=renderBattle, settle=finish, defend=againstBarrier;
  Math.random=()=>{rng=(Math.imul(1664525,rng)+1013904223)>>>0;return rng/2**32;};
  const report={damage:0,heal:0,damage_taken:0,barrier_damage_prevented:0,partial_hit_mitigation:0,
    no_attack_turns:0,skills_used:0,enemy_hits:0,burst_hits:0,last_hit:0,last_hit_kind:''};
  const seen=new WeakSet();
  const waveLog=[];
  const recordWave=()=>{
    if (!B) return;
    waveLog[B.wave] ??= {start_hp:B.hp, enemy_turns_to_first_action:B.enemyTurns,
      normal_hits:0,burst_hits:0,normal_damage:0,burst_damage:0,healing:0,
      barrier_prevented:0,barrier_breaks:0,player_turns_before_hit:null,player_turns:0};
  };
  const note=effect=>{
    if (!effect || seen.has(effect)) return;
    seen.add(effect);
    recordWave();
    const wave=waveLog[B.wave];
    wave.healing+=effect.heal??0;
    if (effect.hit>0) {
      if (wave.player_turns_before_hit===null) wave.player_turns_before_hit=wave.player_turns;
      if (effect.burst) {wave.burst_hits++;wave.burst_damage+=effect.hit;}
      else {wave.normal_hits++;wave.normal_damage+=effect.hit;}
    }
    report.damage+=effect.damage??0;
    if (effect.hit>0) report.partial_hit_mitigation+=Math.max(0,
      (effect.burst?B.quest.burst:B.quest.hit)-effect.hit);
    report.heal+=effect.heal??0;
    report.damage_taken+=effect.hit??0;
    if (effect.hit>0) {
      report.enemy_hits++;
      report.burst_hits+=Number(Boolean(effect.burst));
      report.last_hit=effect.hit;
      report.last_hit_kind=effect.burst?'burst':'normal';
    }
    if (effect.attacks && effect.attacks.length===0 && !effect.damage) report.no_attack_turns++;
  };
  renderBattle=(effect)=>{note(effect);return render(effect);};
  finish=(win,effect,resolved)=>{note(effect);return settle(win,effect,resolved);};
  againstBarrier=(damage,elements)=>{
    recordWave();
    const hadBarrier=barrierActive();
    const applied=defend(damage,elements);
    waveLog[B.wave].barrier_prevented+=damage-applied;
    if (hadBarrier && B.barrierBroken) waveLog[B.wave].barrier_breaks++;
    report.barrier_damage_prevented+=damage-applied;
    return applied;
  };
  try {
    questMode=mode;
    gatherElement=1;
    const wall=performance.now();
    await trialStart(stage,mode);
    if (!B || B.n!==stage) throw Error('Entry failed');
    const cost=25-S.trial137.energy;
    const battle=B;
    recordWave();
    const stats=JSON.stringify(party.map(id=>{
      const unit=units[id];
      const species=speciesByUnit.get(id);
      return {id,element:unit.e,power:power(unit),
        hp:Math.floor(unitHealth(unit)*(100+leaderRate(B.leader,'hp',unit))/100),
        leader_attack:leaderRate(B.leader,'attack',unit),
        synergy:speciesBonus(speciesCounts(party).get(species)),
        affinity:B.waves.map(q=>affinity(unit.e,q.element))};
    }));
    const waveStats=JSON.stringify(B.waves.map(q=>({element:q.element,hp:q.hp,hit:q.hit,interval:q.interval,
      burst:q.burst??null,veil:Boolean(q.veil),seal:Boolean(q.seal),rush:Boolean(q.rush),tactic:q.tactic??null})));
    let turns=0, seconds=0;
    while (B && turns<60) {
      if (B.intermission) {nextRaidWave();recordWave();continue;}
      if (B.finished) break;
      if (skills) {
        for (const id of party) {
          if (B.finished || B.intermission) break;
          if (!skillRemaining(units[id])) {
            active(id);
            report.skills_used++;
          }
        }
        if (B.finished || B.intermission) continue;
      }
      const slot=B.slots.findIndex((_,i)=>canPlace(i,5));
      if (slot<0) throw Error('No legal slot');
      if (tactic) {
        for (let remaining=5; remaining>0;) {
          const choices=B.hand.map((element,index)=>{
            const count=B.slots[slot].filter(e=>e===element).length;
            const indices=B.hand.flatMap((e,i)=>e===element?[i]:[]);
            const needed=count%2===0?2:1;
            const usable=party.filter(id=>units[id].e===element);
            const value=element===6?(B.hp<B.max*.70?260:10):
              usable.reduce((sum,id)=>sum+power(units[id])*affinity(element,B.quest.element),0);
            return {index, indices:indices.slice(0,needed), score:needed<=remaining&&indices.length>=needed?value:0};
          }).sort((a,b)=>b.score-a.score||a.index-b.index);
          const best=choices[0];
          const chosen=best.score>0?best.indices:[0];
          if (!place(chosen,slot)) throw Error('Adaptive placement failed');
          remaining-=chosen.length;
        }
      } else if (!place([0,1,2,3,4],slot)) throw Error('Fixed placement failed');
      seconds+=turnSeconds();
      turns++;
      waveLog[B.wave].player_turns++;
      await resolve();
    }
    const until=performance.now()+2000;
    while (B?.finished && !B.intermission && performance.now()<until) {
      await new Promise(done=>setTimeout(done,4));
    }
    if (B?.finished && !B.intermission) throw Error('Result did not settle');
    const label=document.getElementById('result-title')?.textContent;
    const outcome=label==='勝利'?'win':label==='敗北'?'loss':'cap';
    return {outcome,turns,nominal_seconds:seconds,runner_ms:Math.round(performance.now()-wall),
      consumed_turns:battle.consumedTurns,expired:Boolean(battle.turnExpired),cost, gold:S.gold-1500,ore:materialCount(1),dust:materialCount('dust'),gem:S.gem-3210,
      start_hp:battle.max,end_hp:battle.hp,wave_reached:battle.wave+1,enemy_hp_remaining:Math.max(0,battle.enemy),
      ...report,party_effective:stats,enemy_waves:waveStats,wave_observations:JSON.stringify(waveLog),
      final_wave_start_hp:waveLog[battle.waves.length-1]?.start_hp??null};
  } finally {
    Math.random=random;
    renderBattle=render;
    finish=settle;
    againstBarrier=defend;
  }
}"""


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def copyfile(self, source, outputfile):
        try:
            super().copyfile(source, outputfile)
        except (BrokenPipeError, ConnectionResetError):
            pass


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('site',type=Path)
    parser.add_argument('scenario',choices=STAGES)
    parser.add_argument('output',type=Path)
    parser.add_argument('--seeds',type=int,default=30,choices=range(1,31))
    args=parser.parse_args()
    mode,stage,arms=STAGES[args.scenario]
    handler=partial(Quiet,directory=str(args.site.resolve()))
    with ThreadingHTTPServer(('127.0.0.1',0),handler) as server,sync_playwright() as p:
        Thread(target=server.serve_forever,daemon=True).start()
        browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
        with browser.new_context(viewport={'width':390,'height':844},reduced_motion='reduce') as context:
            context.add_init_script(SYNTHETIC)
            with args.output.open('w',newline='') as file:
                writer=None
                for variant in MODES:
                    page=context.new_page()
                    page.goto(f'http://127.0.0.1:{server.server_port}/trial-137/?growthTrial={variant}')
                    assert page.evaluate('async()=>await saveReady')
                    for arm in arms:
                        changes=dict(ARMS[arm])
                        if args.scenario in ('normal1','normal30'):
                            changes['level']=1 if args.scenario=='normal1' else 25
                        outcomes=[]
                        for seed in SEEDS[:args.seeds]:
                            data=page.evaluate(PLAY,dict(BASE,**changes,seed=seed,mode=mode,stage=stage))
                            assert data['cost']=={'raid':8,'gather':5,'normal':4}[mode]
                            assert data['consumed_turns']>=data['turns']
                            if variant in ('limit','both') and args.scenario in ('orba6','zephyra6'):
                                assert data['consumed_turns']<=30
                            if data['outcome']!='win':
                                assert all(data[k]==0 for k in ('gold','ore','dust','gem'))
                            if data['expired']:
                                assert data['outcome']=='loss' and data['consumed_turns']==30
                            record=dict(scenario=args.scenario,variant=variant,mode=mode,stage=stage,arm=arm,seed=seed,**data)
                            if writer is None:
                                writer=csv.DictWriter(file,fieldnames=list(record),lineterminator='\n')
                                writer.writeheader()
                            writer.writerow(record)
                            file.flush()
                            outcomes.append(data['outcome'])
                        print(args.scenario,variant,arm,'wins',outcomes.count('win'),'losses',outcomes.count('loss'),
                              'caps',outcomes.count('cap'),'trials',len(outcomes),flush=True)
                    page.close()
        browser.close()


if __name__=='__main__':
    main()
