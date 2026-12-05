"""Apply the TASK-150-70 experiment switches to the isolated TASK-150-65 copy."""
from pathlib import Path
import sys

root=Path(sys.argv[1])/'trial-137'
page=root/'index.html'
html=page.read_text()

def edit(old,new):
    global html
    assert html.count(old)==1,old
    html=html.replace(old,new)

edit("function finalRaidTrial(kind) {", """// Unset or invalid experiment settings preserve TASK-150-65.
const raid70Settings = (() => {
  if (growthTrialMode !== 'both') return null;
  const arm=trialSettings.get('raid70');
  const match=/^(orba|zephyra)-(100|110|115|120|125)-(0|1)-(100|110|120)$/.exec(arm ?? '');
  if (!match) return null;
  const [,kind,hit,shorten,hp]=match;
  if (kind==='orba' && (!['100','115','125'].includes(hit) || shorten!=='0') ||
      kind==='zephyra' && !['100','110','120'].includes(hit) ||
      hp!=='100' && (hit!=='100' || shorten!=='0')) return null;
  return {kind,hit:Number(hit),shorten:shorten==='1',hp:Number(hp)};
})();
function raid70(kind) {
  return raid70Settings?.kind===kind && raid70Settings.hp===100 && B?.mode==='raid' &&
    B.n===(kind==='orba'?12:18) && B.wave===B.waves.length-1 && nextRaidDesign(kind);
}
function finalRaidTrial(kind) {""")
edit("  $('trial-turn-notice').textContent='';\n  B = {n, mode,", """  if (mode==='raid' && n===(raid70Settings?.kind==='orba'?12:18) &&
      raid70Settings && nextRaidRule(raid70Settings.kind)) {
    waves[waves.length-1]={...waves.at(-1),hp:Math.round(waves.at(-1).hp*raid70Settings.hp/100)};
  }
  $('trial-turn-notice').textContent='';
  B = {n, mode,""")
edit("function schedulePhaseBarrier(turn) {", """function schedulePhaseBarrier(turn) {
  if (raid70('orba') && B.orbaClearThrough >= B.turn) {
    turn=Math.max(turn,B.orbaClearThrough+1);
    B.orbaPhaseWait=turn;
  }""")
edit("if (B.orbaBreak) {\n    B.barrierBroken = true;", """if (B.orbaBreak) {
    B.barrierBroken = true;
    if (raid70('orba')) B.orbaClearThrough=B.turn+1;""")
edit("  B.zephyraWarning = {slot:(Math.floor(B.raidAttacks/B.quest.cycle)+2)%B.slots.length};",
     """  const preferred=(Math.floor(B.raidAttacks/B.quest.cycle)+2)%B.slots.length;
  const slot=raid70('zephyra') && preferred===sealedField() ? (preferred+1)%B.slots.length : preferred;
  B.zephyraWarning = {slot};""")
edit("  return dispersed ? B.quest.hit : B.quest.burst;", """  return dispersed ? B.quest.hit : raid70('zephyra')
    ? Math.round(B.quest.burst*raid70Settings.hit/100) : B.quest.burst;""")
edit("  const cues = [];\n  if (B.zephyraWarning)", """  const cues = [];
  if (raid70('orba')) {
    if (B.orbaPhaseWait===B.turn+1) cues.push('形態移行 · 次ターンに新障壁');
    if (B.orbaClearThrough===B.turn) cues.push('連携解除 · 今回は障壁なし');
    if (barrierActive() && raidBurstReady() && B.enemyTurns<=2)
      cues.push(`障壁が残ると強撃 ${raid70Settings.hit}% · 攻撃まで ${B.enemyTurns}`);
  }
  if (raid70('zephyra') && B.awakened && !B.zephyraWarning) {
    const next=(Math.floor((B.raidAttacks+B.quest.cycle-B.raidAttacks%B.quest.cycle)/B.quest.cycle)+2)%B.slots.length;
    cues.push(`次の強撃候補 枠${next+1}（封印中は次の枠）`);
  }
  if (B.zephyraWarning)""")
edit("      burst = raidBurstReady();\n      hit = burst ? zephyraBurstDamage(effect,burstWarning) : B.quest.hit;\n      if (B.awakened) B.raidAttacks++;",
     """      const prepared=raidBurstReady();
      // A newly awakened, unannounced Zephyra resolves a normal hit and keeps
      // the pending burst for a later, fully announced placement.
      burst = prepared && (!raid70('zephyra') || Boolean(burstWarning));
      hit = burst ? zephyraBurstDamage(effect,burstWarning) : B.quest.hit;
      if (burst && raid70('orba') && barrierActive() && barrierWasActive &&
          B.raid70BarrierSeen===B.barrierAt) {
        hit=Math.round(hit*raid70Settings.hit/100);
        effect.raid70Empowered=true;
      }
      if (B.awakened && (!raid70('zephyra') || !prepared || burst)) B.raidAttacks++;
      if (raid70('zephyra') && B.awakened && raid70Settings.shorten) {
        B.enemyTurns=Math.max(1,B.quest.interval-1);
      }""")
edit("  B.turn++;\n  announceZephyraBurst();",
     """  B.turn++;
  if (raid70('orba') && barrierActive()) B.raid70BarrierSeen=B.barrierAt;
  announceZephyraBurst();""")
page.write_text(html.replace('trial.js?v=task-150-65','trial.js?v=task-150-70'))
sw=root/'sw.js'
sw.write_text(sw.read_text().replace('task-150-65','task-150-70'))
