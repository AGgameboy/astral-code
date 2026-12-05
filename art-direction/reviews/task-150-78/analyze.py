"""Run paired, seeded trials against the four TASK-150-47 comparison modes."""
import argparse
import csv
import json
import hashlib
import gzip
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright

BASE = dict(level=50, party=[0, 4, 8, 12, 16], tactic=True, skills=True, evolved=False)
ARMS = {
    'initial': {'party':[0,4,8,12], 'level':1},
    'starter': {},
    'guard': {'party':[13,4,8,12,0]},
    'replacement': {'party':[13,4,8,12,63]},
    'mixed-wind': {'party':[8,60,62,4,63]},
    'mixed-ground': {'party':[61,64,65,12,34]},
    'evolved50': {'party':[15,3,7,11,19], 'evolved':True},
    'evolved70': {'party':[15,3,7,11,19], 'evolved':True, 'level':70},
}
RAID_ARMS = tuple(a for a in ARMS if a != 'initial')
STAGES = {
    'orba6': ('raid',12,RAID_ARMS), 'zephyra6': ('raid',18,RAID_ARMS),
    'outside': ('raid',9,('starter','replacement')),
    'gather2': ('gather',2,('starter','replacement')),
    'gather3': ('gather',3,('guard','replacement')),
    'normal1': ('normal',1,('initial',)), 'normal30': ('normal',30,('guard','replacement')),
    'medium': ('raid',8,('guard','replacement')),
    'orbaLower': ('raid',11,('guard',)), 'zephyraLower': ('raid',17,('guard',)),
    **{f'novice{n}':('novice',n,('initial',)) for n in range(1,7)},
}
MODES = ('control','orba','zephyra','orba-next','zephyra-next','redesign')
SYNTHETIC = """localStorage.setItem('astral137-astralSave',JSON.stringify({
  gem:3210,gold:1500,owned:{0:1,4:1,8:1,12:1},party:[0,4,8,12],
  levels:{},stage:40,pity:0,trialRaidProgress:{1:6}
}));"""
PLAY = """async({seed,mode,stage,level,party,tactic,skills,evolved,policy,legacy})=>{
  go('stage');
  const owned=Object.fromEntries(party.map(id=>[id,1]));
  const levels=Object.fromEntries(party.map(id=>[id,level]));
  const evolutionForms=evolved?Object.fromEntries(party.map(id=>[id,1])):{};
  if (evolved && !party.every(id=>evolutionIds.has(id))) throw Error('Invalid evolved unit');
  const selected=[...party,...Array(5-party.length).fill(null)];
  const parties=[selected,...Array.from({length:4},()=>Array(5).fill(null))];
  if (!await commitSave({gem:3210,gold:1500,owned,levels,evolutionForms,party:selected,parties,selectedParty:0,
    stage:mode==='novice'?1:40,pity:0,trialRaidProgress:{1:6,2:6},trial137:trialNew()})) throw Error('Synthetic setup failed');
  if (!party.every(id=>level<=levelCap(units[id]) && (!evolved || !isBaseForm(units[id])))) throw Error('Invalid level cap');
  let rng=seed;
  let randomDraws=0;
  const random=Math.random;
  const trace=[];
  const placementPaint=updateBattlePlacement;
  const audio=gameAudio.effect;
  const playEffect=battleEffects.play;
  battleEffects.play=()=>{};
  updateBattlePlacement=()=>{};
  gameAudio.effect=()=>{};
  const render=renderBattle, settle=finish, defend=againstBarrier;
  Math.random=()=>{randomDraws++;rng=(Math.imul(1664525,rng)+1013904223)>>>0;return rng/2**32;};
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
  renderBattle=(effect)=>{note(effect);};
  finish=(win,effect,resolved)=>{note(effect);return settle(win,effect,resolved);};
  againstBarrier=(damage,elements,ordinary)=>{
    recordWave();
    const hadBarrier=barrierActive();
    const applied=defend(damage,elements,ordinary);
    waveLog[B.wave].barrier_prevented+=damage-applied;
    if (hadBarrier && B.barrierBroken) waveLog[B.wave].barrier_breaks++;
    report.barrier_damage_prevented+=damage-applied;
    return applied;
  };
  try {
    questMode=mode;
    gatherElement=1;
    const wall=performance.now();
    if (mode==='novice') await beginNovice(stage); else await trialStart(stage,mode);
    if (!B || B.n!==stage) throw Error('Entry failed');
    const cost=mode==='novice'?0:25-S.trial137.energy;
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
    let turnTrace;
    const noAs=policy.startsWith('no-as-'), color=policy.startsWith('color-');
    const policyVariant=noAs||color;
    if (policyVariant) policy=policy.at(-1);
    const fixedPolicy=/^(a|b|c|d|(?:avoid|receive|stance|blind)-[ab])$/.test(policy);
    const team=policy.at(-1);
    const ignore=policy.startsWith('blind');
    const reservePolicy=!ignore && ['a','c','stance-a','stance-b'].includes(policy);
    const receivePolicy=['b','d','receive-a','receive-b','stance-b'].includes(policy);
    const events=[];
    const raid74Events=[];
    const raid78Events=[];
    const originalNote=note;
    const logEffect=(effect)=>{
      if (!effect || seen.has(effect)) return;
      if (turnTrace) turnTrace.effects.push([effect.damage??0,effect.bonus??0,effect.hit??0,effect.heal??0,
          effect.burst??false,effect.zephyra??null,effect.reserve??null,effect.raid70Empowered??false]);
      if (effect.raid78Booking || effect.raid78Choice) raid78Events.push([B.turn,effect.raid78Booking??null,effect.raid78Choice??null]);
      if (effect.orba74 || effect.zephyra74Hit)
        raid74Events.push([B.turn,effect.orba74??null,effect.zephyra74Hit??null]);
      if (effect.reserve) events.push([B.consumedTurns,'reserve',effect.reserve]);
      if (effect.zephyra) events.push([B.consumedTurns,'zephyra',effect.zephyra]);
      originalNote(effect);
    };
    renderBattle=logEffect;
    finish=(win,effect,resolved)=>{ logEffect(effect); return settle(win,effect,resolved); };
    const auditedDefend=againstBarrier;
    againstBarrier=(...args)=>{
      const prior=barrierActive();
      const result=auditedDefend(...args);
      if (prior && B.orbaBreak) events.push([B.consumedTurns,'orba',B.orbaBreak]);
      return result;
    };
    const waveStats=JSON.stringify(B.waves.map(q=>({element:q.element,hp:q.hp,hit:q.hit,interval:q.interval,
      burst:q.burst??null,veil:Boolean(q.veil),seal:Boolean(q.seal),rush:Boolean(q.rush),tactic:q.tactic??null})));
    let turns=0, seconds=0;
    while (B && turns<60) {
      if (B.intermission) {nextRaidWave();recordWave();continue;}
      if (B.finished) break;
      turnTrace={wave:B.wave,turn:B.turn,hand:[...B.hand],timer:B.enemyTurns,enemy:B.enemy,
        hp:B.hp,randomDraws,barrierAt:B.barrierAt,barrierBroken:Boolean(B.barrierBroken),thirdPhase:B.thirdPhase,
        gap:B.orbaGapAt??null,shownWarning:B.zephyraWarning?.slot??null,slots:[],skills:[],effects:[],
        barrier:Boolean(barrierActive()),seal:sealedField()};
      trace.push(turnTrace);
      if (skills) {
        for (const id of party) {
          if (B.finished || B.intermission) break;
          if (policy==='alternate' && stage===12 && mode==='raid' && B.wave===B.waves.length-1 &&
              barrierActive() && !['heal','barrier','sanctuary','tide','noviceGuard','noviceHeal','noviceBarrier'].includes(units[id].kind ?? unitSkillKinds[id])) continue;
          if (policy==='alternate' && stage===18 && mode==='raid' && B.wave===B.waves.length-1 &&
              ['barrier','sanctuary','curse','noviceGuard','noviceBarrier'].includes(units[id].kind ?? unitSkillKinds[id]) &&
              !(raidBurstReady() && B.enemyTurns<=1)) continue;
          if (fixedPolicy) {
            const unit=units[id];
            const kind=unit.kind ?? unitSkillKinds[id];
            const zephyraFinal=mode==='raid' && stage===18 && B.wave===B.waves.length-1;
            const pending=zephyraFinal && (receivePolicy || team==='b' && ignore)
              ? ignore || Boolean(B.zephyraWarning && B.enemyTurns<=1)
              : B.enemyTurns<=1;
            if (['barrier','curse','sanctuary'].includes(kind) && !pending) continue;
            if (['heal','tide'].includes(kind) && B.max-B.hp<180) continue;
            if (kind==='convert') {
              if (!legacy && zephyraFinal && team==='d') {
                const hasPair=B.hand.some(e=>(e===6 || party.some(i=>units[i].e===e)) &&
                  B.hand.filter(x=>x===e).length>=2);
                if (hasPair || B.hand.length<2 || B.zephyraWarning && pending) continue;
              } else {
              const previous=B.orbaPrevious?.elements ?? [];
              const ownsPair=B.hand.some(e=>e!==6 && e!==unit.e && B.hand.filter(x=>x===e).length>=2);
              if (ignore || stage!==12 || team!=='b' || !barrierActive() ||
                  !previous.length || previous.includes(unit.e) || ownsPair || B.hand.filter(x=>x===6).length>=2) continue;
              }
            }
          }
          if (noAs && id===3) continue;
          if (!skillRemaining(units[id])) {
            turnTrace.skills.push(id);
            active(id);
            report.skills_used++;
          }
        }
        if (B.finished || B.intermission) continue;
      }
      const finalWave=B.wave===B.waves.length-1;
      // Apply the same decision rule to each arm. Derive preview conditions for the old boss.
      const danger=(policy==='counter' || fixedPolicy && !ignore && (!legacy || team==='a')) && stage===18 && mode==='raid' && finalWave && raidBurstReady() && B.enemyTurns<=1
        ? (B.zephyraWarning?.slot ?? (Math.floor(B.raidAttacks/B.quest.cycle)+2)%B.slots.length) : -1;
      const slot=B.slots.findIndex((_,i)=>i!==danger && canPlace(i,5));
      const alternate=B.slots.findIndex((_,i)=>i!==slot && i!==danger && canPlace(i,1));
      const usePair=(policy==='counter' || fixedPolicy && !ignore) && stage===12 && mode==='raid' && finalWave && barrierActive();
      const prePlacement=B.hand.slice();
      const currentChain=trace.at(-2);
      const preferred=new Set();
      if (usePair) {
        const previous=(currentChain?.wave===B.wave && currentChain?.barrier)
          ? currentChain.attacked : [];
        const viable=[...new Set(party.map(id=>units[id].e))].filter(e=>prePlacement.filter(x=>x===e).length>=2);
        if ((!fixedPolicy || team==='a') && viable.includes(2) && viable.some(e=>e!==2)) {
          preferred.add(2);
          preferred.add(viable.find(e=>e!==2));
        } else {
          const next=viable.find(e=>e!==2 && previous?.some(old=>old!==e)) ?? viable.find(e=>e!==2);
          if (next!==undefined) preferred.add(next);
        }
      }
      if (slot<0) throw Error('No legal slot');
      const wait=policy==='alternate' && stage===12 && mode==='raid' && finalWave && barrierActive();
      if (wait) {
        const recovery=B.hand.flatMap((element,index)=>element===6?[index]:[]).slice(0,2);
        if (recovery.length===2 && B.hp<B.max && place(recovery,slot)) {
          turnTrace.slots.push([slot,recovery,[6,6]]);
        }
      } else if (tactic) {
        for (let remaining=5; remaining>0;) {
          const choices=B.hand.map((element,index)=>{
            const count=B.slots[slot].filter(e=>e===element).length;
            const indices=B.hand.flatMap((e,i)=>e===element?[i]:[]);
            const needed=count%2===0?2:1;
            const usable=party.filter(id=>units[id].e===element);
            const priority=preferred.has(element)&&count<2?100000:0;
            const value=element===6?(B.hp<B.max*.70?260:10):
              usable.reduce((sum,id)=>sum+power(units[id])*affinity(element,B.quest.element),0);
            return {index, indices:indices.slice(0,needed), score:needed<=remaining&&indices.length>=needed?value*(color && element===0?.75:1)+priority:0};
          }).sort((a,b)=>b.score-a.score||a.index-b.index);
          const best=choices[0];
          const chosen=best.score>0?best.indices:[0];
          const field=danger>=0 && remaining===1 && alternate>=0 ? alternate : slot;
          if (danger>=0 && remaining===2 && chosen.length===2 && alternate>=0) {
            turnTrace.slots.push([slot,[chosen[0]],[B.hand[chosen[0]]]]);
            if (!place([chosen[0]],slot)) throw Error('First split failed');
            turnTrace.slots.push([alternate,[chosen[1]],[B.hand[chosen[1]]]]);
            if (!place([chosen[1]],alternate)) throw Error('Second split failed');
          } else {
            turnTrace.slots.push([field,chosen,chosen.map(i=>B.hand[i])]);
            if (!place(chosen,field)) throw Error('Adaptive placement failed');
          }
          remaining-=chosen.length;
        }
      } else if (!place([0,1,2,3,4],slot)) throw Error('Fixed placement failed');
      seconds+=turnSeconds();
      turns++;
      waveLog[B.wave].player_turns++;
      if (danger>=0 && B.zephyraWarning && (legacy || policy==='counter' || reservePolicy)) {
        const choices=B.slots.flatMap((cards,index)=>{
          const actions=fieldActions(cards,party);
          return index!==danger && index!==sealedField() && (actions.attacks.length||actions.heals)
             ? [{index,cost:fixedPolicy ? actions.attacks.reduce((total,a)=>total+power(a.unit)*(a.strong?2:1),0)+Math.min(B.max-B.hp,180*actions.heals) : actions.attacks.length+(B.hp<B.max?actions.heals:0)}]:[];
        }).sort((a,b)=>a.cost-b.cost||a.index-b.index);
        if (zephyra78Cost()) {
          const options=zephyra78Options(B.zephyraWarning,B.slots.map(cards=>fieldActions(cards,party)))
            .filter(o=>o.attack || B.hp<B.max)
            .sort((a,b)=>(a.attack?power(a.attack.unit)*(a.attack.strong?3:1):180)-
                         (b.attack?power(b.attack.unit)*(b.attack.strong?3:1):180) || a.slot-b.slot);
          if(options.length) setZephyra78Choice(options[0].key);
        } else if (choices.length) setZephyraStance(String(choices[0].index));
      }
      turnTrace.stance=B.zephyraStance??null;
      turnTrace.attacked=[...new Set(B.slots.flatMap((cards,index)=>index===sealedField()?[]:
        fieldActions(cards,party).attacks.map(a=>a.unit.e)))];
      turnTrace.dispersed=Boolean(danger>=0 && B.slots.filter(x=>x.length).length>=2);
      await resolve();
      turnTrace.after={randomDraws,barrierAt:battle.barrierAt,expiry:battle.orbaExpiryAt??null,
        thirdPhase:battle.thirdPhase,gap:battle.orbaGapAt??null,consumed:battle.consumedTurns};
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
      orba_wind:events.filter(e=>e[2]==='wind').length,
      orba_sequence:events.filter(e=>e[2]==='sequence').length,
      zephyra_avoids:events.filter(e=>e[2]?.dispersed).length,
      zephyra_seals:events.filter(e=>e[2]?.seal).length,
      loss_reason:outcome==='win'?'':battle.turnExpired?'deadline':report.last_hit_kind==='burst'?'burst_hp':'ordinary_hp',received:mode==='novice'?(S.owned[59+stage]||0):null,random_draws:randomDraws,trace:JSON.stringify(trace),events:JSON.stringify(events), raid74_events:JSON.stringify(raid74Events),raid78_events:JSON.stringify(raid78Events), ...report,party_effective:stats,enemy_waves:waveStats,wave_observations:JSON.stringify(waveLog),
      final_wave_start_hp:waveLog[battle.waves.length-1]?.start_hp??null};
  } finally {
    Math.random=random;
    updateBattlePlacement=placementPaint;
    gameAudio.effect=audio;
    battleEffects.play=playEffect;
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


PARTIES = {
    'orba6': {'a':[15,3,7,11,19], 'b':[23,3,15,7,19]},
    'zephyra6': {'a':[15,3,7,11,19], 'b':[19,15,3,11,23], 'c':[15,7,11,19,23], 'd':[15,7,11,19,23]},
}
for boss, configurations in PARTIES.items():
    for label, party in configurations.items():
        ARMS[f'{boss}-{label}'] = {'party':party, 'evolved':True, 'level':70}
        spare=next(unit for unit in (3,7,11,15,19,23) if unit not in party)
        for i, unit in enumerate(party):
            ARMS[f'{boss}-{label}-drop{unit}'] = {
                'party':[*party[:i],spare,*party[i+1:]], 'evolved':True, 'level':70,
            }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('site', type=Path)
    parser.add_argument('scenario', choices=STAGES)
    parser.add_argument('output', type=Path)
    parser.add_argument('--variant', choices=MODES, required=True)
    parser.add_argument('--policy', choices=('old','counter','alternate','a','b','c','d','blind-a','blind-b','avoid-a','avoid-b','receive-a','receive-b','stance-a','stance-b','no-as-a','no-as-b','color-a','color-b'), required=True)
    parser.add_argument('--seed-table', type=Path, required=True)
    parser.add_argument('--experiment', default='')
    parser.add_argument('--arm74', default='')
    parser.add_argument('--arm78', default='')
    parser.add_argument('--phase', choices=('control','replay','tune','evaluate','replace','regress'), required=True)
    parser.add_argument('--lock', type=Path)
    parser.add_argument('--novice', action='store_true')
    parser.add_argument('--arms', nargs='+', choices=ARMS)
    parser.add_argument('--seeds', type=int, default=330)
    parser.add_argument('--offset', type=int, default=0)
    args = parser.parse_args()
    with args.seed_table.open(newline='') as source:
        registration = list(csv.DictReader(source))
    seeds = [int(row['seed']) for row in registration]
    phases = {'control':(330,{'control.csv'}), 'tune':(200,{'tune.csv'}),
              'evaluate':(400,{f'{b}-{a}.csv' for b in ('orba','zephyra') for a in ('abcd' if b=='zephyra' else 'ab')}),
              'replay':(400,{f'old-{b}-{a}.csv' for b in ('orba','zephyra') for a in 'ab'}),
              'replace':(100,{'replace.csv'}), 'regress':(330,{'control.csv'})}
    expected, allowed = phases[args.phase]
    assert args.seed_table.name in allowed and len(set(seeds))==len(seeds)==expected
    seed_dir=args.seed_table.parent
    expected_seed=seed_dir/'SHA256SUMS'
    registered=dict(line.split()[::-1] for line in expected_seed.read_text().splitlines())
    assert registered[args.seed_table.name]==hashlib.sha256(args.seed_table.read_bytes()).hexdigest()
    if args.phase in ('evaluate','replace','regress'):
        assert args.lock is not None
        lock=json.loads(args.lock.read_text())
        assert args.variant==lock['raid_trial'][args.scenario]
        assert args.experiment==lock['experiment'][args.scenario]
        assert args.arm74==lock['arm74'][args.scenario]
        assert args.arm78==lock['arm78'][args.scenario]
        assert hashlib.sha256((args.site/'trial-137/index.html').read_bytes()).hexdigest()==lock['index_sha256']
        assert hashlib.sha256(Path(__file__).read_bytes()).hexdigest()==lock['runner_sha256']
        if args.phase=='evaluate':
            assert args.seed_table.name==f"{args.scenario[:-1]}-{args.policy}.csv"
            assert args.arms==[f'{args.scenario}-{args.policy}'] and args.seeds==400 and args.offset==0
        if args.phase=='replace':
            assert args.arms==lock['replacement_arms'][args.scenario][args.policy] and args.seeds==100
        if args.phase=='regress':
            assert args.arms==lock['regression_arms'][args.scenario] and args.seeds==12 and args.policy=='counter'
    mode, stage, arms = STAGES[args.scenario]
    if args.arms:
        arms = args.arms
    elif not args.novice:
        arms = tuple(a for a in arms if not any(id>=60 for id in ARMS[a].get('party',[])))

    handler = partial(Quiet,directory=str(args.site.resolve()))
    with ThreadingHTTPServer(('127.0.0.1',0),handler) as server, sync_playwright() as pw:
        Thread(target=server.serve_forever,daemon=True).start()
        browser = pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
        context = browser.new_context(viewport={'width':390,'height':844}, reduced_motion='reduce')
        context.add_init_script(SYNTHETIC)
        page = context.new_page()
        url = f'http://127.0.0.1:{server.server_port}/trial-137/?growthTrial=both&raidTrial={args.variant}'
        page.goto(url + ('&noviceTrial=six' if args.novice else '') + f'&raid70={args.experiment}&raid74={args.arm74}&raid78={args.arm78}')
        assert page.evaluate('async()=>await saveReady')
        with gzip.open(args.output,'wt',newline='',compresslevel=3) as file:
            writer = None
            for arm in arms:
                changes = dict(ARMS[arm])
                if args.scenario in ('normal1','normal30'):
                    changes['level'] = 1 if args.scenario=='normal1' else 25
                for seed in seeds[args.offset:args.offset+args.seeds]:
                    data = page.evaluate(PLAY,dict(BASE,**changes,seed=seed,mode=mode,stage=stage,policy=args.policy,legacy=False))
                    assert data['cost'] == {'raid':8,'gather':5,'normal':4,'novice':0}[mode]
                    assert data['outcome'] in ('win','loss')
                    assert mode == 'novice' or data['consumed_turns'] >= data['turns']
                    if args.scenario in ('orba6','zephyra6'):
                        assert data['consumed_turns'] <= 30
                    if data['outcome']=='loss':
                        assert all(data[key]==0 for key in ('gold','ore','dust','gem'))
                    record = dict(scenario=args.scenario,arm=arm,variant=args.variant,policy=args.policy,novice=args.novice,experiment=args.experiment,arm74=args.arm74,arm78=args.arm78,phase=args.phase,seed=seed,**data)
                    if writer is None:
                        writer = csv.DictWriter(file,fieldnames=list(record),lineterminator='\n')
                        writer.writeheader()
                    writer.writerow(record)
                file.flush()
                print(args.scenario,arm,args.variant,args.policy,'completed',args.seeds,flush=True)
        browser.close()

if __name__=='__main__':
    main()
