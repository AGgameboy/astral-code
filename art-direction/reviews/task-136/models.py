"""Independent F2P summon-rate and starter-support scenarios."""
import csv
import json
import math
import random
from collections import Counter
from pathlib import Path

HERE=Path(__file__).resolve().parent
REVIEW=HERE.parent
quests={(q['mode'],q['stage']):q for q in json.loads((REVIEW/'task-131/quest-rewards.json').read_text())}
tiers=json.loads((REVIEW/'task-130/browser-results.json').read_text())['rewardSamples']['gather']
budgets=json.loads((REVIEW/'task-134/economy.json').read_text())
activities={'low':(2,60),'standard':(5,75),'high':(10,90)}
checkpoints=(1,7,30,90)
CAP=2400
SAMPLES=5000


def save(name, rows):
    with (HERE/f'{name}.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    (HERE/f'{name}.json').write_text(json.dumps(rows,indent=2)+'\n')


def simulate_summons():
    horizons=[(r['scenario'],r['day'],r['pulls']) for r in budgets]
    horizons += [('legacy_all_gems',day,30+day) for day in checkpoints]
    output=[]
    for rate in (.001,.01,.03,.05):
        # Common raw rarity and unit variates per pull across rates.
        rng=random.Random(136)
        records={owned:[[],[],[]] for owned in (0,7,14)}
        for _ in range(SAMPLES):
            pity=0
            first=target=None
            points={}
            stock={n:set(range(n)) for n in records}
            duplicate=Counter()
            for pull in range(1,CAP+1):
                rarity, unit_roll=rng.random(),rng.random()
                if rarity>=rate and pity<99:
                    pity+=1
                    continue
                pity=0
                if first is None:
                    first=pull
                unit=int(unit_roll*14)
                if unit==13 and target is None:
                    target=pull
                for owned, ids in stock.items():
                    if unit in ids:
                        duplicate[owned]+=1
                        if duplicate[owned]==15:
                            points[owned]=pull
                    ids.add(unit)
            for owned, series in records.items():
                for values, value in zip(series,(first,target,points.get(owned))):
                    values.append(value or CAP+1)
        for owned, series in records.items():
            for name, values in zip(('first_six','specific_six','points_150'), series):
                values.sort()
                def quantile(p):
                    x=values[math.ceil(p*SAMPLES)-1]
                    return x if x<=CAP else None
                for activity,day,count in horizons:
                    output.append(dict(rate=rate,owned=owned,event=name,activity=activity,day=day,pulls=count,
                                       p10=quantile(.1),median=quantile(.5),p90=quantile(.9),
                                       not_reached=sum(x>count for x in values)/SAMPLES,
                                       censored=sum(x>CAP for x in values)))
    save('summons',output)


def upgrade(level, supported):
    ore,dust=(1,0) if level<=20 else (2,1) if level<=35 else (3,2)
    return (140,(ore+1)//2,dust//2) if supported else (200,ore,dust)


def simulate_growth():
    output=[]
    # Party of 5 owned and ready to train from day one, one unit each of elements 0–4.
    for label,(attempts,winrate) in activities.items():
        for policy in ('baseline','starter_only','all_permanent'):
            levels=[1]*5
            ore=[0]*6
            gems,gold,dust=3000,1500,0
            paid_gold=paid_ore=paid_dust=0
            stage=event=1
            wins=carry=0
            first_day=full_day=None
            for day in range(1,181):
                for run in range(attempts):
                    mode=('normal','normal','normal','gather','event')[((day-1)*attempts+run)%5]
                    if stage<5:
                        mode='normal'
                    carry+=winrate
                    if carry<100:
                        continue
                    carry-=100
                    wins+=1
                    # Collect for the first unfinished unit; once complete, rotate all elements.
                    focus=next((i for i,lvl in enumerate(levels) if lvl<50), wins%6)
                    if mode=='gather':
                        tier=[t for t in tiers if stage>=t['unlock']][-1]
                        ore[focus]+=tier['ore']+(2 if policy=='all_permanent' else 0)
                        gold+=tier['gold']
                        dust+=tier['dust']+int(policy=='all_permanent')
                    else:
                        limit,frontier=(150,stage) if mode=='normal' else (60,event)
                        quest=quests[mode,min(frontier,limit)]
                        reward=quest['first' if frontier<=limit else 'repeat']
                        ore[quest['element']]+=reward.get('ore',0)
                        gold+=reward['gold']
                        dust+=reward.get('dust',0)
                        gems+=reward['gem']
                        if mode=='normal':
                            if policy in ('starter_only','all_permanent') and frontier<=18:
                                ore[0]+=5
                            if policy=='starter_only' and frontier in (5,10,15):
                                dust+=3
                            stage=min(151,stage+1)
                        else:
                            event=min(61,event+1)
                for i in range(5):
                    while levels[i]<50:
                        cost_g,cost_o,cost_d=upgrade(levels[i]+1,policy=='all_permanent' or
                                                    (policy=='starter_only' and i==0))
                        if gold<cost_g or ore[i]<cost_o or dust<cost_d:
                            break
                        gold-=cost_g
                        ore[i]-=cost_o
                        dust-=cost_d
                        paid_gold+=cost_g
                        paid_ore+=cost_o
                        paid_dust+=cost_d
                        levels[i]+=1
                    if levels[i]<50:
                        break
                if first_day is None and levels[0]==50:
                    first_day=day
                if full_day is None and levels[-1]==50:
                    full_day=day
                if day in (*checkpoints,180):
                    output.append(dict(activity=label,policy=policy,day=day,wins=wins,
                                       levels=':'.join(map(str,levels)),first_day=first_day,full_day=full_day,
                                       gold=gold,ore=':'.join(map(str,ore)),dust=dust,gems=gems,
                                       paid_gold=paid_gold,paid_ore=paid_ore,paid_dust=paid_dust))
    save('growth',output)


if __name__=='__main__':
    simulate_growth()
    simulate_summons()
