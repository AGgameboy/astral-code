"""Candidate economy, stamina and summon sensitivity. No game writes."""
import csv
import json
import math
import random
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
REVIEW = HERE.parent
QUESTS = {(q['mode'], q['stage']): q for q in json.loads(
    (REVIEW/'task-131/quest-rewards.json').read_text())}
GATHER = json.loads((REVIEW/'task-130/browser-results.json').read_text())['rewardSamples']['gather']
BASE = json.loads((REVIEW/'task-134/economy.json').read_text())
ACTIVITY = {'low': (2, 60, 1), 'standard': (5, 75, 1), 'high': (10, 90, 2)}
DAYS = (1,7,30,90)
PLANS = {'baseline':(False,False,False), 'first_ore':(True,False,False),
         'cost':(False,True,False), 'gather':(False,False,True),
         'combined':(True,True,True)}
STAMINA = {
    'full': (25,10,5,'full',True),
    'plus': (25,10,5,'plus',True),
    'none': (25,10,5,'none',True),
    'small_slow': (20,15,5,'none',True),
    'free_gather': (25,10,0,'none',True),
    'larger': (30,10,5,'none',True),
    'one_session': (25,10,5,'none',True),
    'one_session_full': (25,10,5,'full',True),
    'one_session_plus': (25,10,5,'plus',True),
    'no_claims': (25,10,5,'none',False),
}


def cost(level, discount):
    ore,dust = (1,0) if level<=20 else (2,1) if level<=35 else (3,2)
    return 140 if discount else 200, (ore+1)//2 if discount else ore, dust//2 if discount else dust


def route(activity, plan, stamina_label=None):
    desired,win_rate,sessions=ACTIVITY[activity]
    first_ore,discount,gather_boost=PLANS[plan]
    spec=STAMINA.get(stamina_label)
    if stamina_label and stamina_label.startswith('one_session'):
        sessions=1
    cap,minutes,gather_cost,rank_mode,claims=spec or (0,1,0,'none',False)
    energy,last_time=cap,0
    rank,xp,normal,event,level,carry=1,0,1,1,1,0
    reached=None
    totals=Counter()
    claims_daily=claims_total=claims_progress=0
    unlocked_claims=set()
    ore=[0]*6
    wallet=Counter(gem=3000,gold=1500)
    for day in range(1,91):
        wins_today=0
        for session in range(sessions):
            now=(day-1)*1440+session*720
            if spec:
                energy=min(cap,energy+(now-last_time)//minutes)
                last_time=now
            for step in range(desired*(session+1)//sessions-desired*session//sessions):
                planned=('normal','normal','normal','gather','event')[(totals['attempts'])%5]
                mode=planned if normal>=5 else 'normal'
                price=4 if mode=='normal' else gather_cost if mode=='gather' else 5
                if spec and energy<price:
                    break
                if spec:
                    energy-=price
                totals['attempts']+=1
                carry+=win_rate
                if carry<100:
                    continue
                carry-=100
                totals['wins']+=1
                wins_today+=1
                if spec:
                    xp+=25 if mode=='event' else 20
                    while rank<50 and xp>=100+20*(rank-1):
                        xp-=100+20*(rank-1)
                        rank+=1
                        new_cap=spec[0]+(rank-1)//4
                        if rank_mode=='full':
                            energy=new_cap
                        elif rank_mode=='plus':
                            energy+=new_cap-cap
                        cap=new_cap
                if mode=='gather':
                    g=[t for t in GATHER if normal>=t['unlock']][-1]
                    reward={'gold':g['gold'],'dust':g['dust']+int(gather_boost)}
                    ore[0]+=g['ore']+(2 if gather_boost else 0)
                    totals['gather_wins']+=1
                else:
                    frontier,limit=(normal,150) if mode=='normal' else (event,60)
                    quest=QUESTS[mode,min(frontier,limit)]
                    reward=quest['first' if frontier<=limit else 'repeat']
                    ore[quest['element']]+=reward.get('ore',0)
                    if mode=='normal':
                        if first_ore and frontier<=18:
                            ore[0]+=5
                        normal=min(151,normal+1)
                    else:
                        event=min(61,event+1)
                wallet.update({k:reward.get(k,0) for k in ('gem','gold','dust')})
                totals['earned_gem']+=reward.get('gem',0)
                totals['event_pt']+=reward.get('points',0)
        if claims:
            if normal>=5 and wins_today>=2 and day%5!=0:
                ore[0]+=1
                wallet['dust']+=1
                claims_daily+=1
            for target in (10,30,75):
                key=('wins',target)
                if totals['wins']>=target and key not in unlocked_claims:
                    unlocked_claims.add(key)
                    wallet['gold']+=500
                    claims_total+=1
            for target in (20,40):
                key=('stage',target)
                if normal>target and key not in unlocked_claims:
                    unlocked_claims.add(key)
                    ore[0]+=2
                    wallet['dust']+=1
                    claims_progress+=1
        while level<50:
            gold,stone,dust=cost(level+1,discount)
            if wallet['gold']<gold or ore[0]<stone or wallet['dust']<dust:
                break
            level+=1
            wallet['gold']-=gold
            ore[0]-=stone
            wallet['dust']-=dust
            if level==50:
                reached=day
        if day in DAYS:
            yield dict(activity=activity,plan=plan,stamina=stamina_label,day=day,sessions=sessions,
                       rank=rank,attempts=totals['attempts'],wins=totals['wins'],stage=min(normal,150),
                       level=level,level50_day=reached,gold=wallet['gold'],dust=wallet['dust'],
                       fire=ore[0],ore_by_element=':'.join(map(str,ore)),event_pt=totals['event_pt'],
                       earned_gem=totals['earned_gem'],gather_wins=totals['gather_wins'],
                       daily_claims=claims_daily,cumulative_claims=claims_total,progress_claims=claims_progress)


def roster_costs(economy):
    result=[]
    for activity in ACTIVITY:
        for plan in PLANS:
            row=next(r for r in economy if (r['activity'],r['plan'],r['day'])==(activity,plan,90))
            single=tuple(sum(cost(level,PLANS[plan][1])[i] for level in range(2,51)) for i in range(3))
            assert row['level']==50, (activity,plan)
            per_element=list(map(int,row['ore_by_element'].split(':')))
            per_element[0]+=single[1]
            ore_supply=sum(per_element)
            gross=(row['gold']+single[0]-1500,ore_supply,row['dust']+single[2])
            for size in (1,5,30,60):
                needed=tuple(v*size for v in single)
                lower=math.ceil(max(90*max(0,x-start)/y for x,start,y in zip(needed,(1500,0,0),gross)))
                counts=[size//6 + (i<size%6) for i in range(6)]
                times=[90*count*single[1]/supply if supply else (math.inf if count else 0)
                       for count,supply in zip(counts,per_element)]
                balanced=max(lower,*times)
                result.append(dict(activity=activity,plan=plan,units=size,gold=needed[0],ore=needed[1],dust=needed[2],
                                   minimum_days_at_pooled_90_day_rate=lower,
                                   days_at_fixed_element_supply=math.ceil(balanced) if math.isfinite(balanced) else None))
    return result


def summoning():
    rng=random.Random(135)
    events={scenario:[] for scenario in ('unowned','half_owned','all_owned')}
    for _ in range(5000):
        sequence=[]
        pity=0
        for pull in range(1,2401):
            rare=rng.random()<.001 or pity==99
            pity=0 if rare else pity+1
            if rare:
                sequence.append((pull,rng.randrange(14)))
        for name,start_count in (('unowned',0),('half_owned',7),('all_owned',14)):
            owned=set(range(start_count))
            duplicates=0
            exchange=None
            for pull,id_ in sequence:
                if id_ in owned:
                    duplicates+=1
                    if duplicates==15:
                        exchange=pull
                        break
                owned.add(id_)
            events[name].append((sequence[0][0],next((p for p,i in sequence if i==13),None),exchange))
    horizons=[(r['scenario'],r['day'],r['pulls']) for r in BASE]
    horizons += [('legacy_1_win_day_all_gems',d,30+d) for d in DAYS]
    rows=[]
    for name,records in events.items():
        for i,event in enumerate(('first_six','target_six','points_150')):
            values=sorted((r[i] or 2401) for r in records)
            def percentile(q):
                value=values[math.ceil(q*len(values))-1]
                return value if value<=2400 else None
            for activity,day,budget in horizons:
                rows.append(dict(ownership=name,event=event,activity=activity,day=day,budget=budget,
                                 p10=percentile(.1),median=percentile(.5),p90=percentile(.9),
                                 not_reached=round(sum(x>budget for x in values)/len(values),4),
                                 censored_at_2400=sum(x>2400 for x in values)))
    return rows


def export(name,rows):
    with (HERE/f'{name}.csv').open('w',newline='') as dest:
        writer=csv.DictWriter(dest,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    return rows


def main():
    economy=export('growth',[r for a in ACTIVITY for p in PLANS for r in route(a,p)])
    stamina=export('stamina',[r for a in ACTIVITY for s in STAMINA for r in route(a,'combined',s)])
    roster=export('roster',roster_costs(economy))
    summons=export('summoning',summoning())
    (HERE/'models.json').write_text(json.dumps(dict(economy=economy,stamina=stamina,roster=roster,summons=summons),indent=2)+'\n')


if __name__=='__main__':
    main()
