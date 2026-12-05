"""Build the isolated TASK-150-81 trial from the exact TASK-150-78 HTML."""
from pathlib import Path
import sys

site = Path(sys.argv[1]) / 'trial-137'
index = site / 'index.html'
s = index.read_bytes().decode()
newline = '\r\n' if '\r\n' in s else '\n'
s = s.replace('\r\n', '\n')


def replace(old, new):
    global s
    assert s.count(old) == 1, old
    s = s.replace(old, new)


replace("const raid78Arm=", """const raid81Trial = (() => {
  if (growthTrialMode !== 'both') return null;
  const candidates = {
    orba: {hit:[1386,1512,1638],burst:[2145,2340,2535],hp:[35879,37587,39296]},
    zephyra: {hit:[1323,1386],burst:[2048,2145],hp:[32361,33902]}
  };
  const match = /^(orba|zephyra)-(hit|burst|hp)-(\\d+)$/.exec(trialSettings.get('raid81') ?? '');
  if (!match) return null;
  const [,kind,stat,amount] = match;
  if (!candidates[kind][stat].includes(Number(amount))) return null;
  return {kind,stat,amount:Number(amount)};
})();
const raid81Audit = growthTrialMode === 'both' && trialSettings.get('raid81Audit') === '1';
function raid81Observing() {
  return raid81Audit && (finalRaidTrial('orba') || finalRaidTrial('zephyra'));
}
const raid78Arm=""")
replace("  $('trial-turn-notice').textContent='';\n  B = {n, mode, waves", """  if (raid81Trial && mode === 'raid') {
    // All five-wave trials share lower encounters. Only the absolute final-wave stat is replaced.
    const {kind,stat,amount} = raid81Trial;
    const approvedBaseline = kind === 'orba'
      ? !raid78Arm && !raid74Arm && !raid70Settings
      : raid78Arm === 'zephyra-power' && (raid74Arm === 'zephyra-fire' ||
        (!raid74Arm && trialSettings.get('raid81Affinity') === 'control')) &&
        raid70Settings?.kind === 'zephyra' && raid70Settings.hp === 100 &&
        raid70Settings.hit === 120 && raid70Settings.shorten === true;
    if (approvedBaseline && n === (kind === 'orba' ? 12 : 18) && nextRaidRule(kind)) {
      waves[waves.length-1] = {...waves.at(-1),[stat]:amount};
    }
  }
  $('trial-turn-notice').textContent='';
  B = {n, mode, waves""")
replace("  effect.heal = Math.min(amount, B.max - B.hp);", """  if (raid81Observing()) effect.raid81Heal = {requested:amount,capacity:B.max-B.hp};
  effect.heal = Math.min(amount, B.max - B.hp);""")
replace("  B.hp = Math.min(B.max, B.hp + heal + (partyHas('自動回復') ? 50 : 0));",
"""  const requestedHeal = heal + (partyHas('自動回復') ? 50 : 0);
  B.hp = Math.min(B.max, B.hp + requestedHeal);""")
replace("  return {effect, attacks, actors, delay, bind, erosion};", """  if (raid81Observing()) effect.raid81Heal = {requested:requestedHeal,capacity:B.max-hpBeforeHeal};
  return {effect, attacks, actors, delay, bind, erosion};""")
replace("  let hit = 0;\n  let burst = false;", """  let hit = 0;
  let burst = false;
  const hitAudit = raid81Observing() ? {
    turn:B.turn, hp:B.hp, enemyHp:B.enemy, maxHp:B.max, warning:burstWarning?.slot ?? null,
    timer:B.enemyTurns, attempted:false, outcome:'waiting'
  } : null;
  if (hitAudit) effect.raid81Hit = hitAudit;""")
replace("    if (!bind && !(evade ?? (partyHas('回避') && Math.random() < .15))) {\n      const prepared",
"""    if (hitAudit) hitAudit.attempted = true;
    const dodged = !bind && (evade ?? (partyHas('回避') && Math.random() < .15));
    if (!bind && !dodged) {
      const prepared""")
replace("      if (B.guard) { hit *= 1-B.guard;", """      if (hitAudit) Object.assign(hitAudit, {
        outcome:'hit', burst, raw:hit, guard:B.guard, weaken:B.weaken, erosion:Boolean(erosion),
        ward:!B.ward && partyHas('障壁'), protection:partyHas('守護') && B.hp <= B.max*.35
      });
      if (B.guard) { hit *= 1-B.guard;""")
replace("    } else if (booked) {\n      effect.raid78Booking='cancelled';\n    }\n  }\n  B.hp -= hit;",
"""    } else {
      if (hitAudit) hitAudit.outcome = bind ? 'bound' : 'evaded';
      if (booked) effect.raid78Booking='cancelled';
    }
  }
  if (hitAudit) hitAudit.applied = hit;
  B.hp -= hit;""")
index.write_bytes(s.replace('\n', newline).encode())
sw = site / 'sw.js'
source = sw.read_bytes()
assert source.count(b'astral-137-task-150-78-local') == 1
sw.write_bytes(source.replace(b'astral-137-task-150-78-local',b'astral-137-task-150-81-local'))
