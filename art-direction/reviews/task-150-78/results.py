"""Summarize calibration separately from frozen evaluation and verify matched cases."""
import argparse
from collections import Counter
import csv
import gzip
import hashlib
import json
from math import sqrt
from pathlib import Path
from statistics import median

from analyze import PARTIES

ARMS = {'orba6':('base','hp74','coincidence','orba-book-control','orba-book'),
        'zephyra6':('base','affinity','zephyra-danger','zephyra-cost','zephyra-power','zephyra-combined')}
CANDIDATES={'orba6':{'orba-book-control','orba-book'},
            'zephyra6':{'zephyra-danger','zephyra-cost','zephyra-power','zephyra-combined'}}
REGRESSION=('normal1','normal30','medium','gather2','gather3','outside','orbaLower','zephyraLower')


def read(path, n):
    with gzip.open(path,'rt',newline='') as f:
        rows=list(csv.DictReader(f))
    counts=Counter(r['arm'] for r in rows)
    assert counts and set(counts.values())=={n},path
    assert len({(r['arm'],r['seed']) for r in rows})==len(rows),path
    assert all(r['outcome'] in ('win','loss') for r in rows)
    if rows[0]['scenario'] in ARMS:
        assert max(int(r['consumed_turns']) for r in rows)<=30,path
    return rows


def write(path, rows):
    with path.open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def metrics(rows):
    wins=[r for r in rows if r['outcome']=='win']
    losses=[r for r in rows if r['outcome']=='loss']
    n=len(rows)
    p=len(wins)/n
    z=1.95996398454
    d=1+z*z/n
    mid=(p+z*z/(2*n))/d
    radius=z*sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    lo,hi=mid-radius,mid+radius
    reasons=Counter(r['loss_reason'] for r in losses)
    events=Counter(e[1] or e[2] for r in rows for e in json.loads(r['raid78_events']))
    reserve_events=[e[2] for r in rows for e in json.loads(r['events']) if e[1]=='reserve']
    return dict(n=n,wins=len(wins),win_pct=round(100*p,2),wilson_low=round(100*lo,2),wilson_high=round(100*hi,2),
                ceiling=10*len(wins)<=3*n,
                win_turn_med=median(int(r['consumed_turns']) for r in wins) if wins else '',
                loss_turn_med=median(int(r['consumed_turns']) for r in losses) if losses else '',
                max_turns=max(int(r['consumed_turns']) for r in rows),deadline=reasons['deadline'],
                ordinary_hp=reasons['ordinary_hp'],burst_hp=reasons['burst_hp'],
                booked_executed=events['executed'],booked_cancelled=events['cancelled'],
                committed_cost=events['committed'],released_cost=events['released'],
                reservations=len(reserve_events),
                forgone_attacks=sum(len(e['attacks']) for e in reserve_events),
                forgone_heal=sum(e['lostHeal'] for e in reserve_events))


def select(data,out,site):
    calibration=[]
    chosen={}
    for boss,arms in ARMS.items():
        scores={}
        for arm in arms:
            stats={}
            sides=PARTIES[boss] if arm in ('base','zephyra-combined') else 'ab'
            for side in sides:
                cases=read(data/f'tune-{boss[:-1]}-{arm}-{side}.csv.gz',200)
                stats[side]=metrics(cases)
                calibration.append(dict(boss=boss,arm=arm,side=side,**stats[side]))
            if arm in CANDIDATES[boss]:
                a,b=(stats[k] for k in 'ab')
                excess=[max(0,m['win_pct']-30) for m in (a,b)]
                operation_marks=sum(m['booked_executed']+m['committed_cost'] for m in (a,b))
                scores[arm]=(max(excess)>0,max(excess),sum(excess),-operation_marks if not any(excess) else 0,arm)
        chosen[boss]=min(scores,key=scores.get)
    write(out/'calibration.csv',calibration)
    regress={route:('zephyra6' if route=='zephyraLower' else 'orba6') for route in REGRESSION}
    role={}
    for boss,sides in PARTIES.items():
        shared=set(sides['a']) & set(sides['b'])
        role[boss]={}
        for side in 'ab':
            base=f'{boss}-{side}'
            role[boss][side]=[base,*[f'{base}-drop{i}' for i in sides[side] if i in shared]]
            role[boss]['blind-'+side]=[base]
            if boss=='zephyra6':
                role[boss]['avoid-'+side]=[base]
        if boss=='zephyra6':
            role[boss]['receive-a']=['zephyra6-a']
            role[boss]['stance-b']=['zephyra6-b']
            for side in 'ab':
                for policy in ('no-as','color'):
                    role[boss][f'{policy}-{side}']=[f'zephyra6-{side}']
    config={**{b:b for b in ARMS},**regress}
    plan=dict(parties=PARTIES,raid_trial={k:v[:-1]+'-next' for k,v in config.items()},
              arm78={k:chosen[v] for k,v in config.items()},
              arm74={k:'zephyra-fire' if v=='zephyra6' else '' for k,v in config.items()},
              experiment={k:'zephyra-120-1-100' if v=='zephyra6' else '' for k,v in config.items()},
              policies={'a':'Orba wind / Zephyra reserve','b':'Orba non-wind / Zephyra receive',
                        'c':'flame-free, natural hand and reserve','d':'flame-free, visible unpaired hand preparation and receive',
                        'avoid':'protect field, no reserve','blind':'ignore warning'},
              replacement_arms=role,regression_arms={k:['initial' if k=='normal1' else 'guard'] for k in REGRESSION},
              index_sha256=hashlib.sha256((site/'trial-137/index.html').read_bytes()).hexdigest(),
              runner_sha256=hashlib.sha256(Path('analyze.py').read_bytes()).hexdigest())
    (out/'selection.json').write_text(json.dumps(plan,indent=2)+'\n')
    print(chosen)


def final(data,out,source,registration,selection):
    lock=json.loads(selection.read_text())
    evaluation=[]
    pairs=[]
    parity=[]
    for boss in ARMS:
        for side in PARTIES[boss]:
            sample=read(data/f'eval-{boss}-{side}.csv.gz',400)
            with (registration/f'{boss[:-1]}-{side}.csv').open() as f:
                assert [r['seed'] for r in sample]==[r['seed'] for r in csv.DictReader(f)]
            assert all(r['arm78']==lock['arm78'][boss] for r in sample)
            evaluation.append(dict(boss=boss,side=side,arm=lock['arm74'][boss],**metrics(sample)))
        for side in 'ab':
            replay=read(data/f'replay-{boss[:-1]}-{side}.csv.gz',400)
            old=read(source/f'eval-{boss}-{side}.csv.gz',400)
            ignore={'runner_ms','phase','arm78','raid78_events'}
            assert all(a[k]==b[k] for a,b in zip(replay,old) for k in b if k not in ignore),(boss,side)
            parity.append(dict(case=f'{boss}-{side}',matches=400))
        reference={}
        for policy in 'ab':
            label=f'{boss}-{policy}'
            rows=read(data/f'replace-{boss}-{policy}.csv.gz',100)
            reference[policy]={r['seed']:r['outcome'] for r in rows if r['arm']==label}
        for policy,lineups in lock['replacement_arms'][boss].items():
            rows=read(data/f'replace-{boss}-{policy}.csv.gz',100)
            assert set(lineups)=={r['arm'] for r in rows}
            for lineup in lineups:
                a=[r for r in rows if r['arm']==lineup]
                ref=reference[policy[-1]]
                assert set(ref)=={r['seed'] for r in a}
                pairs.append(dict(boss=boss,policy=policy,lineup=lineup,
                    gains=sum(r['outcome']=='win' and ref[r['seed']]=='loss' for r in a),
                    losses=sum(r['outcome']=='loss' and ref[r['seed']]=='win' for r in a),**metrics(a)))
    for route in REGRESSION:
        a=read(data/f'regress-{route}-control.csv.gz',12)
        b=read(data/f'regress-{route}-candidate.csv.gz',12)
        excluded={'runner_ms','phase','arm78'}
        assert all(x[k]==y[k] for x,y in zip(a,b) for k in x if k not in excluded),route
        parity.append(dict(case=route,matches=12))
    write(out/'evaluation.csv',evaluation)
    write(out/'paired.csv',pairs)
    write(out/'parity.csv',parity)
    print('2400 independent (1600 A/B, 800 flame-free); 1600 historical replay; 96 excluded pairs.')
    for row in evaluation:
        print(row['boss'],row['side'],row['wins'],row['win_pct'],row['wilson_low'],row['wilson_high'],row['ceiling'])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('stage',choices=('select','final'))
    p.add_argument('data',type=Path)
    p.add_argument('out',type=Path)
    p.add_argument('--site',type=Path)
    p.add_argument('--source',type=Path)
    p.add_argument('--registration',type=Path)
    p.add_argument('--selection',type=Path)
    a=p.parse_args()
    if a.stage=='select':
        select(a.data,a.out,a.site)
    else:
        final(a.data,a.out,a.source,a.registration,a.selection)
