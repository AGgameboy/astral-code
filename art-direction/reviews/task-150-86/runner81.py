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
    const raid81Events=[];
    const explicit=policy.startsWith('stat-');
    const policyParts=policy.split('-');
    const route81=explicit?policyParts[1]:null;
    if (explicit) {
      const side=policyParts[2];
      policy = ({wind:'a',nonwind:'b',blind:'blind-'+side,avoid:'avoid-'+side,
        stance:'stance-'+side,receive:'receive-'+side,asoff:side,color:side})[route81];
    }
    const noAs=policy.startsWith('no-as-')||route81==='asoff', color=policy.startsWith('color-')||route81==='color';
    const policyVariant=noAs||color;
    if (policyVariant && !explicit) policy=policy.at(-1);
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
      if (effect.raid81Hit || effect.raid81Heal)
        raid81Events.push({wave:B.wave,turn:B.turn,hit:effect.raid81Hit??null,
          heal:effect.raid81Heal?{...effect.raid81Heal,applied:effect.heal}:null});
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
      const ordinaryDanger=(policy==='counter' || fixedPolicy && !ignore && (!legacy || team==='a')) &&
        raidBurstReady() && B.enemyTurns<=1
        ? (B.zephyraWarning?.slot ?? (Math.floor(B.raidAttacks/B.quest.cycle)+2)%B.slots.length) : -1;
      const danger=stage===18 && mode==='raid' && finalWave
        ? (explicit ? (!ignore && B.enemyTurns<=1 ? B.zephyraWarning?.slot ?? -1 : -1) : ordinaryDanger)
        : -1;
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
      loss_reason:outcome==='win'?'':battle.turnExpired?'deadline':report.last_hit_kind==='burst'?'burst_hp':'ordinary_hp',received:mode==='novice'?(S.owned[59+stage]||0):null,random_draws:randomDraws,trace:JSON.stringify(trace),events:JSON.stringify(events), raid74_events:JSON.stringify(raid74Events),raid78_events:JSON.stringify(raid78Events), raid81_events:JSON.stringify(raid81Events), ...report,party_effective:stats,enemy_waves:waveStats,wave_observations:JSON.stringify(waveLog),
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


def run_job(root, phase, name, job, registration, browser, origin, fixed_origin):
    scenario, arm, policy, variant, experiment, effect74, effect78, stat = job
    side = arm.split('-')[1] if scenario in PARTIES else ''
    boss = scenario[:-1]
    group = f'{phase}-{boss}-{side}' if phase in ('tune','evaluate','replace') else (
        f'old-{boss}-{side}' if phase == 'replay' else 'regression')
    seed_file = registration / f'{group}.csv'
    expected = dict(line.split()[::-1] for line in (registration/'SHA256SUMS').read_text().splitlines())
    assert hashlib.sha256(seed_file.read_bytes()).hexdigest() == expected[seed_file.name]
    with seed_file.open(newline='') as stream:
        seeds = [int(row['seed']) for row in csv.DictReader(stream)]
    assert len(set(seeds)) == len(seeds) == {'tune':200,'evaluate':400,'replace':100,'regress':12,'replay':400}[phase]
    mode, stage, _ = STAGES[scenario]
    changes = dict(ARMS[arm])
    if scenario in ('normal1','normal30'):
        changes['level'] = 1 if scenario=='normal1' else 25
    context = browser.new_context(viewport={'width':390,'height':844}, reduced_motion='reduce')
    context.add_init_script(SYNTHETIC)
    page = context.new_page()
    is_fixed = phase == 'regress' and name.endswith('-fixed')
    audit = phase not in ('replay','regress')
    source = fixed_origin if is_fixed else origin
    url = (f'{source}/trial-137/?growthTrial=both&raidTrial={variant}&raid70={experiment}'
           f'&raid74={effect74}&raid78={effect78}&raid81={stat}&raid81Audit={int(audit)}')
    if phase=='replace' and name.endswith('-affinity'):
        url+='&raid81Affinity=control'
    destination = root/'data'/f'{phase}-{name}.csv.gz'
    temporary = destination.with_suffix('.partial')
    try:
        page.goto(url)
        assert page.evaluate('async()=>await saveReady')
        with gzip.open(temporary,'wt',newline='',compresslevel=2) as stream:
            writer = None
            for seed in seeds:
                data = page.evaluate(PLAY,dict(BASE,**changes,seed=seed,mode=mode,stage=stage,policy=policy,legacy=False))
                assert data['cost'] == {'raid':8,'gather':5,'normal':4}[mode]
                assert data['outcome'] in ('win','loss') and data['consumed_turns']>=data['turns']
                if scenario in PARTIES:
                    assert data['consumed_turns']<=30
                    if audit:
                        waves=json.loads(data['enemy_waves'])
                        if stat:
                            key, val=stat.split('-')[-2:]
                            assert waves[-1][key]==int(val),(stat,waves[-1])
                        assert data['wave_reached']<5 or data['raid81_events']!='[]', (scenario, stat)
                if data['outcome']=='loss':
                    assert all(data[key]==0 for key in ('gold','ore','dust','gem'))
                row=dict(scenario=scenario,arm=arm,variant=variant,policy=policy,novice=False,
                         experiment=experiment,arm74=effect74,arm78=effect78,raid81=stat,phase=phase,seed=seed,**data)
                if writer is None:
                    writer=csv.DictWriter(stream,fieldnames=list(row))
                    writer.writeheader()
                writer.writerow(row)
        temporary.replace(destination)
        print(phase,name,len(seeds),'completed',flush=True)
    finally:
        context.close()


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('phase',choices=('tune','replay','evaluate','replace','regress'))
    parser.add_argument('shard',type=int)
    parser.add_argument('count',type=int)
    parser.add_argument('--root',type=Path,default=Path.cwd())
    args=parser.parse_args()
    root=args.root.resolve()
    frozen=args.phase in ('evaluate','replace','regress')
    registration=root/('verified-registration' if frozen else 'tuning-registration')
    manifest=root/('verified-lock/lock.json' if frozen else 'verified-plan/plan.json')
    plan=json.loads(manifest.read_text())
    for name, digest in plan['sha256'].items():
        assert hashlib.sha256((root/name).read_bytes()).hexdigest()==digest,name
    def server(path):
        return ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(path)))
    with server(root/'site') as trial, server(root/'fixed78') as fixed, sync_playwright() as pw:
        for httpd in [trial,fixed]:
            Thread(target=httpd.serve_forever,daemon=True).start()
        browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'])
        origin,fixed_origin=[f'http://127.0.0.1:{httpd.server_port}' for httpd in [trial,fixed]]
        for name,job in list(plan[args.phase].items())[args.shard::args.count]:
            if not (root/'data'/f'{args.phase}-{name}.csv.gz').exists():
                run_job(root,args.phase,name,job,registration,browser,origin,fixed_origin)
        browser.close()


if __name__=='__main__':
    main()
