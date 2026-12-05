"""Build the authorized TASK-150-78 switches on the isolated TASK-150-74 site."""
from pathlib import Path
import sys

root=Path(sys.argv[1])/'trial-137'
page=root/'index.html'
html=page.read_text()

def edit(old,new):
    global html
    assert html.count(old)==1,old
    html=html.replace(old,new)

edit("function orba74Active() {", """const raid78Arm=growthTrialMode==='both' && trialSettings.get('raid78');
function raid78(kind,arms) {
  return arms.includes(raid78Arm) && finalRaidTrial(kind) && nextRaidDesign(kind);
}
function orba78Active() {
  return raid78('orba',['orba-book','orba-book-control']);
}
function zephyra78Cost() {
  return raid78('zephyra',['zephyra-cost','zephyra-combined']);
}
function orba78EndResolve() {
  if (!orba78Active() || !B.orba78Eligible || B.orba78Booked || B.orba78Uses>=2) return;
  B.orba78Count++;
  if (B.orba78Count < (B.orba78Uses===0?2:4)) return;
  B.orba78Booked=true;
  B.orba78Uses++;
  B.orba78Count=0;
}
function orba78EndBooking() {
  B.orba78Booked=false;
  B.orba78Count=0;
  B.orba78Eligible=false;
}
function orba74Active() {""")
edit("    orba74Count:0, orba74Notice:null,","    orba74Count:0, orba74Notice:null,\n    orba78Count:0, orba78Uses:0, orba78Booked:false, orba78Eligible:false, zephyra78Choice:null,")
edit("  if (orba74Active() && B.orba74Notice===B.turn) B.orba74Notice=null;",
     """  if (orba74Active() && B.orba74Notice===B.turn) B.orba74Notice=null;
  if (orba78Active()) orba78EndBooking();""")
edit("  if (raid74('zephyra-danger')) {", """  if (raid78('zephyra',['zephyra-danger'])) {
    return dispersed ? B.quest.hit : raid74Burst(B.quest.burst,B.slots[slot].length?1.25:1.20);
  }
  if (dispersed && raid78('zephyra',['zephyra-power','zephyra-combined'])) return Math.round(B.quest.burst*.90);
  if (raid74('zephyra-danger')) {""")
edit("  const cues = [];\n  if (orba74Active()", """  const cues = [];
  if (orba78Active() && B.orba78Booked) cues.push(`予告：次の敵攻撃枠が強撃 ${raid78Arm==='orba-book'?'130':'100'}% · 攻撃まで ${B.enemyTurns}`);
  if (orba74Active()""")
edit("function zephyraStanceHint() {", """function zephyra78Options(warning,forecasts) {
  if (!warning || B.slots[warning.slot].length) return [];
  return forecasts.flatMap(({attacks,heals},slot)=>{
    if (slot===warning.slot || slot===sealedField()) return [];
    return [...attacks.map(a=>({key:`${slot}:a:${a.unit.id}`,slot,attack:a,label:`枠${slot+1} · ${a.unit.n}の攻撃`})),
      ...(heals?[{key:`${slot}:h`,slot,attack:null,label:`枠${slot+1} · 癒1組`}]:[])];
  });
}
function setZephyra78Choice(value) {
  if (!zephyra78Cost() || !B.zephyraWarning || B.paused || B.finished ||
      (B.end && performance.now()>=B.end)) return;
  const options=zephyra78Options(B.zephyraWarning,B.slots.map(cards=>fieldActions(cards,activeParty())));
  B.zephyra78Choice=options.some(x=>x.key===value) ? value : null;
}
function zephyraStanceHint() {""")
edit("  const hint=$('zephyra-stance-hint');", """  if (zephyra78Cost()) {
    const select=$('zephyra78-choice');
    if (!select) return;
    const options=zephyra78Options(B.zephyraWarning,B.slots.map(cards=>fieldActions(cards,activeParty())));
    select.replaceChildren(new Option('構えなし',''),...options.map(x=>new Option(x.label,x.key)));
    select.value=options.some(x=>x.key===B.zephyra78Choice) ? B.zephyra78Choice : '';
    B.zephyra78Choice=select.value || null;
    return;
  }
  const hint=$('zephyra-stance-hint');""")
edit("  if (!nextRaidDesign('zephyra') || !B.zephyraWarning) return '';",
     """  if (!nextRaidDesign('zephyra') || !B.zephyraWarning) return '';
  if (zephyra78Cost()) {
    const options=zephyra78Options(B.zephyraWarning,B.slots.map(cards=>fieldActions(cards,activeParty())));
    return `<div class="line"><label for="zephyra78-choice">防風構え · 成立行動1件</label>
      <select id="zephyra78-choice" onchange="setZephyra78Choice(this.value)">
      <option value="">構えなし</option>${options.map(x=>`<option value="${x.key}" ${x.key===B.zephyra78Choice?'selected':''}>${x.label}</option>`).join('')}</select>
      <small>強撃が成立した場合だけ放棄。空回復は無効。</small></div>`;
  }""")

# Extract the existing action calculations unchanged except for an injected
# roll function. Trial planning mutates only a disposable battle state.
start=html.index('  const attacks = forecasts.flatMap')
end=html.index('\n  if (B.enemy <= 0) { playBattleSounds(effect);',start)
action=html[start:end]
action=action.replace("ability === '会心' && Math.random() < .25","ability === '会心' && criticalRoll(field,unit.id) < .25")
helper="""function resolvePlacedActions(forecasts,burstWarning,enemyBefore,reserveSlot,reserved,criticalRoll=Math.random) {
  const reserveHeal=reserved?.heals ?? 0;
"""+action+"""
  return {effect, attacks, actors, delay, bind, erosion};
}
function resolveZephyra78(forecasts,warning,enemyBefore) {
  const initial=B;
  const choice=zephyra78Options(warning,forecasts).find(x=>x.key===B.zephyra78Choice);
  if (!choice) return resolvePlacedActions(forecasts,warning,enemyBefore,null,null);
  const rolls=new Map();
  function criticalRoll(field,id) {
    const key=field+':'+id;
    if (!rolls.has(key)) rolls.set(key,Math.random());
    return rolls.get(key);
  }
  function plan(fields,reserved) {
    B={...initial};
    try {
      const result=resolvePlacedActions(fields,warning,enemyBefore,choice.slot,reserved,criticalRoll);
      return {result,state:B};
    } finally { B=initial; }
  }
  function wouldStrike({result,state}) {
    return state.enemy>0 && !(state.turnLimited && state.consumedTurns>=trialTurnBudget) &&
      state.enemyTurns+Number(result.delay)<=1 && !result.bind;
  }
  function isBurst({state}) {
    return state.awakened && state.raidAttacks%state.quest.cycle===0 && Boolean(warning);
  }
  const full=plan(forecasts,null);
  let evade;
  if (wouldStrike(full) && partyHas('回避')) evade=Math.random()<.15;
  let selected=full;
  if (wouldStrike(full) && isBurst(full) && !evade) {
    const fields=forecasts.map((f,i)=>i===choice.slot
      ? {attacks:choice.attack?f.attacks.filter(a=>a!==choice.attack):f.attacks,heals:f.heals-Number(!choice.attack)}
      : f);
    const removed={attacks:choice.attack?[choice.attack]:[],heals:Number(!choice.attack)};
    const reduced=plan(fields,removed);
    const actualCost=choice.attack || full.state.hp>reduced.state.hp;
    if (actualCost) {
      if (!wouldStrike(reduced) || !isBurst(reduced))
        throw Error('TASK-150-78: circular strong-attack reservation');
      if (!choice.attack) reduced.result.effect.reserve.lostHeal=full.state.hp-reduced.state.hp;
      selected=reduced;
    }
  }
  Object.assign(initial,selected.state);
  selected.result.evade=evade;
  selected.result.effect.raid78Choice=selected.result.effect.reserve ? 'committed' : 'released';
  return selected.result;
}
"""
html=html[:start]+"""  const resolveSingle=zephyra78Cost();
  const reserved=resolveSingle?null:zephyraReserve(burstWarning,forecasts);
  const reserveSlot=B.zephyraStance;
  if (reserved) forecasts[reserveSlot]={attacks:[],heals:0};
  B.zephyraStance=null;
  const {effect,attacks,actors,delay,bind,erosion,evade}=resolveSingle
    ? resolveZephyra78(forecasts,burstWarning,enemyBefore)
    : resolvePlacedActions(forecasts,burstWarning,enemyBefore,reserveSlot,reserved);
  B.zephyra78Choice=null;"""+html[end:]
edit("  const reserved=zephyraReserve(burstWarning,forecasts);\n  const reserveSlot=B.zephyraStance;\n  const reserveHeal=reserved?.heals ?? 0;\n  if (reserved) forecasts[reserveSlot]={attacks:[],heals:0};\n  B.zephyraStance=null;\n", "")
edit("function resolve() {",helper+"function resolve() {")
edit("  orba74Count();\n  const barrierWasActive", """  orba74Count();
  B.orba78Eligible=orba78Active() && B.awakened && B.enemy*5<=B.emax*3;
  const barrierWasActive""")
edit("    if (!bind && !(partyHas('回避') && Math.random() < .15)) {",
     """    const booked=orba78Active() && B.orba78Booked;
    if (booked) orba78EndBooking();
    if (!bind && !(evade ?? (partyHas('回避') && Math.random() < .15))) {""")
edit("      burst = prepared && (!raid70('zephyra') || Boolean(burstWarning));",
     "      burst = booked || prepared && (!raid70('zephyra') || Boolean(burstWarning));")
edit("      hit = burst ? zephyraBurstDamage(effect,burstWarning) : B.quest.hit;",
     """      hit = burst ? zephyraBurstDamage(effect,burstWarning) : B.quest.hit;
      if (booked) {
        hit=raid74Burst(B.quest.burst,raid78Arm==='orba-book'?1.30:1);
        effect.raid78Booking='executed';
      }""")
edit("    }\n  }\n  B.hp -= hit;", """    } else if (booked) {
      effect.raid78Booking='cancelled';
    }
  }
  B.hp -= hit;""")
edit("  reopenOrbaBarrier();\n  advanceOrbaBarrier();","  reopenOrbaBarrier();\n  advanceOrbaBarrier();\n  orba78EndResolve();")
edit("${damage} DMG / 回復 ${effect.heal}","${effect.damage} DMG / 回復 ${effect.heal}")
page.write_text(html.replace('trial.js?v=task-150-74','trial.js?v=task-150-78'))
sw=root/'sw.js'
sw.write_text(sw.read_text().replace('task-150-74','task-150-78'))
