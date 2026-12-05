"""Build the authorized single-arm TASK-150-74 experiments from TASK-150-70."""
from pathlib import Path
import sys

root=Path(sys.argv[1])/'trial-137'
page=root/'index.html'
html=page.read_text()

def edit(old,new):
    global html
    assert html.count(old)==1,old
    html=html.replace(old,new)

edit("function raid70(kind) {", """const raid74Arm=growthTrialMode==='both' && trialSettings.get('raid74');
function raid74(arm) {
  if (raid74Arm!==arm || !B || B.mode!=='raid' || B.wave!==B.waves.length-1) return false;
  return arm.startsWith('orba-') ? B.n===12 && nextRaidDesign('orba')
    : B.n===18 && nextRaidDesign('zephyra');
}
function orba74Active() {
  return raid74('orba-timing') || raid74('orba-pressure');
}
// Schedule on the third ordinary resolution after the threshold is available
// at the start of a resolve. Follow-up has four intervening resolutions.
function orba74Count() {
  if (!orba74Active() || !B.awakened || B.enemy*5>B.emax*3) return;
  B.orba74Count++;
}
function orba74Due() {
  return orba74Active() && B.orba74Notice===B.turn &&
    (B.orba74Count===3 || B.orba74Count===8);
}
function raid74Burst(base, rate) {
  return Math.max(base,Math.min(B.max-1,Math.round(base*rate)));
}
function raid74Affinity(element, enemy) {
  const normal=affinity(element,enemy);
  return raid74('zephyra-fire') && element===0 && normal===1.5 ? 1.25 : normal;
}
function raid70(kind) {""")
edit("    forecastCueCount:0,\n    orbaWindTurn", """    forecastCueCount:0,
    orba74Count:0, orba74Notice:null,
    orbaWindTurn""")
edit("  B.thirdPhase = true;", """  B.thirdPhase = true;
  if (orba74Active() && B.orba74Notice===B.turn) B.orba74Notice=null;""")
edit("  return dispersed ? B.quest.hit : raid70('zephyra')",
     """  if (raid74('zephyra-danger')) {
    const danger=B.slots[slot].length>0;
    effect.zephyra74Hit=dispersed ? 'stance' : danger ? 'occupied' : 'receive';
    return dispersed ? B.quest.hit : raid74Burst(B.quest.burst,danger?1.25:1.20);
  }
  return dispersed ? B.quest.hit : raid70('zephyra')""")
edit("  const cues = [];\n  if (raid70('orba'))", """  const cues = [];
  if (orba74Active() && B.orba74Notice===B.turn)
    cues.push(`共鳴強撃 ${raid74('orba-pressure')?'130':'100'}% · 今回、予定強撃が成立する場合のみ`);
  if (raid74('zephyra-danger') && B.zephyraWarning)
    cues.push('危険枠に配置すると125%・空けて受けると120%・構え成功で通常打撃');
  if (raid74('zephyra-safe') && B.zephyraWarning)
    cues.push('安全枠の等倍・非炎の通常攻撃1件を115%');
  if (raid74('zephyra-fire')) cues.push('最終波の炎相性125%');
  if (raid70('orba'))""")
edit("effect.damage * affinity(u.e, B.quest.element)","effect.damage * raid74Affinity(u.e, B.quest.element)")
edit("  const burstWarning = B.zephyraWarning;",
     "  const burstWarning = B.zephyraWarning;\n  orba74Count();")
edit("  for (const {unit,strong} of attacks) {\n    const ability",
     """  let safeBonus=false;
  for (const {unit,strong,field} of attacks) {
    const ability""")
edit("    amount *= affinity(unit.e, B.quest.element);", """    const matchup=raid74Affinity(unit.e,B.quest.element);
    const getsSafeBonus=raid74('zephyra-safe') && !safeBonus && burstWarning &&
      field!==burstWarning.slot && unit.e!==0 && matchup===1;
    if (getsSafeBonus) safeBonus=true;
    amount *= getsSafeBonus ? 1.15 : matchup;""")
edit("  if (delay) B.enemyTurns++;\n  let hit = 0;",
     "  if (delay) B.enemyTurns++;\n  if (orba74Due()) effect.orba74='unrealized';\n  let hit = 0;")
edit("      if (B.awakened && (!raid70('zephyra') || !prepared || burst)) B.raidAttacks++;",
     """      if (burst && orba74Due()) {
        hit=raid74Burst(hit,raid74('orba-pressure')?1.30:1);
        effect.orba74='executed';
      }
      if (B.awakened && (!raid70('zephyra') || !prepared || burst)) B.raidAttacks++;""")
edit("  if (raid70('orba') && barrierActive()) B.raid70BarrierSeen=B.barrierAt;",
     """  if (orba74Active()) B.orba74Notice=[2,7].includes(B.orba74Count) ? B.turn : null;
  if (raid70('orba') && barrierActive()) B.raid70BarrierSeen=B.barrierAt;""")
page.write_text(html.replace('trial.js?v=task-150-70','trial.js?v=task-150-74'))
sw=root/'sw.js'
sw.write_text(sw.read_text().replace('task-150-70','task-150-74'))
