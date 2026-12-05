"""Build isolated final-wave search from the frozen TASK-150-81 copy."""
from pathlib import Path
import sys

root=Path(sys.argv[1])/'trial-137'
p=root/'index.html'
data=p.read_bytes()
newline=b'\r\n' if b'\r\n' in data else b'\n'
marker="  $('trial-turn-notice').textContent='';\n  B = {n, mode, waves"
insert="""  if (growthTrialMode === 'both' && mode === 'raid' && !raid81Trial) {
    const match=/^(orba|zephyra)-(\\d+)-(\\d+)-(\\d+)$/.exec(trialSettings.get('raid85') ?? '');
    if (match) {
      const [,kind,...ratios]=match;
      const rates=ratios.map(Number);
      const baseline = kind === 'orba'
        ? n===12 && !raid70Settings && !raid74Arm && !raid78Arm
        : n===18 && raid70Settings?.kind==='zephyra' && raid70Settings.hit===120 &&
          raid70Settings.shorten && raid70Settings.hp===100 &&
          raid74Arm==='zephyra-fire' && raid78Arm==='zephyra-power';
      if (baseline && nextRaidRule(kind) && rates.every((rate,i)=>rate>=100 && rate<=(i===2?200:300) && rate%5===0)) {
        const final=waves.at(-1);
        const [hit,burst,hp]=rates;
        waves[waves.length-1]={...final,hit:Math.round(1386*hit/100),
          burst:Math.round(final.burst*burst/100),hp:Math.round(final.hp*hp/100)};
      }
    }
  }
"""
old=marker.replace('\n',newline.decode()).encode()
assert data.count(old)==1
p.write_bytes(data.replace(old,insert.replace('\n',newline.decode()).encode()+old))
sw=root/'sw.js'
s=sw.read_bytes()
assert s.count(b'astral-137-task-150-81-local')==1
sw.write_bytes(s.replace(b'astral-137-task-150-81-local',b'astral-137-task-150-85-local'))
