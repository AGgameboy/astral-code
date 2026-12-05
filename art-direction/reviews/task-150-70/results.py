"""Reduce registered sharded CSVs, select from tuning only, check independent bands."""
import argparse
import csv
import gzip
import hashlib
import json
from collections import Counter
from pathlib import Path
from math import sqrt
from statistics import median

from analyze import PARTIES

FIRST = {
    'orba6': [f'orba-{hit}-0-100' for hit in (100,115,125)],
    'zephyra6': [f'zephyra-{hit}-{shorten}-100' for shorten in (0,1) for hit in (100,110,120)],
}
REGRESSION = ('normal1','normal30','medium','gather2','gather3','outside','orbaLower','zephyraLower')


def read(path,n):
    with gzip.open(path,'rt',newline='') as src:
        rows = list(csv.DictReader(src))
    sets = {}
    for row in rows:
        seeds=sets.setdefault(row['arm'],set())
        assert row['seed'] not in seeds
        seeds.add(row['seed'])
        assert int(row['consumed_turns'])<=30 or row['scenario'] not in FIRST
    assert sets and all(len(s)==n for s in sets.values()),path
    return rows


def interval(w,n):
    p=w/n
    z=1.95996398454
    d=1+z*z/n
    center=(p+z*z/(2*n))/d
    radius=z*sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return 100*(center-radius),100*(center+radius)


def metrics(rows):
    w=sum(r['outcome']=='win' for r in rows)
    n=len(rows)
    lo,hi=interval(w,n)
    reasons=Counter(r['loss_reason'] for r in rows if r['outcome']!='win')
    return dict(n=n,wins=w,win_pct=round(100*w/n,2),wilson_low=round(lo,2),wilson_high=round(hi,2),
                band=25<=100*w/n<=35 and lo>=20 and hi<=40,
                turn_med=median(int(r['consumed_turns']) for r in rows),
                win_turn_med=median(int(r['consumed_turns']) for r in rows if r['outcome']=='win') if w else '',
                loss_turn_med=median(int(r['consumed_turns']) for r in rows if r['outcome']=='loss') if w<n else '',
                max_turns=max(int(r['consumed_turns']) for r in rows),
                expired=reasons['deadline'],burst_hp=reasons['burst_hp'],ordinary_hp=reasons['ordinary_hp'],
                won_wind=sum(int(r['orba_wind'])>0 and r['outcome']=='win' for r in rows),
                won_sequence=sum(int(r['orba_sequence'])>0 and r['outcome']=='win' for r in rows),
                won_avoid=sum(int(r['zephyra_avoids'])>0 and r['outcome']=='win' for r in rows),
                won_seal=sum(int(r['zephyra_seals'])>0 and r['outcome']=='win' for r in rows))


def table(path,rows):
    with path.open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def tuning(data,out,stage):
    chosen={}
    values=[]
    need_hp=[]
    for boss,mechanics in FIRST.items():
        scores={}
        for arm in mechanics:
            scores[arm]=[metrics(read(data/f'tune-{arm}-{t}.csv.gz',200)) for t in ('a','b')]
        if not any(all(x['band'] for x in group) for group in scores.values()):
            need_hp.append(boss)
            if stage=='select':
                for hp in (110,120):
                    arm=f'{boss[:-1]}-100-0-{hp}'
                    scores[arm]=[metrics(read(data/f'tune-{arm}-{t}.csv.gz',200)) for t in ('a','b')]
        for arm, pair in scores.items():
            values.extend(dict(boss=boss,experiment=arm,party=t,**m) for t,m in zip(('a','b'),pair))
        def rank(item):
            arm, reports=item
            distances=[abs(m['win_pct']-30) for m in reports]
            return (not all(m['band'] for m in reports),max(distances),sum(distances),arm not in mechanics,arm)
        chosen[boss]=min(scores.items(),key=rank)[0]
    table(out/'calibration.csv',values)
    print('HP exploration:',*need_hp)
    if stage=='select':
        return chosen


def select(data,out,site):
    chosen=tuning(data,out,'select')
    stages={boss:boss[:-1]+'-next' for boss in chosen}
    replace={}
    for boss, sides in PARTIES.items():
        shared=set(sides['a']) & set(sides['b'])
        replace[boss]={}
        for side,party in sides.items():
            base=f'{boss}-{side}'
            replace[boss][side]=[base,*[f'{base}-drop{i}' for i in party if i in shared]]
            replace[boss]['blind-'+side]=[base]
    regression={stage:['initial'] if stage=='normal1' else ['guard'] for stage in REGRESSION}
    regression_experiment={key:chosen['zephyra6' if key=='zephyraLower' else 'orba6'] for key in REGRESSION}
    regression_mode={key:stages['zephyra6' if key=='zephyraLower' else 'orba6'] for key in REGRESSION}
    plan=dict(experiment={**chosen,**regression_experiment},
              raid_trial={**stages,**regression_mode},
              parties=PARTIES, policies={'orba6-a':'wind + secondary','orba6-b':'non-wind sequence with conditional convert',
                'zephyra6-a':'safe slot reserve of smallest effective cost','zephyra6-b':'receive with announced barrier/weakening'},
              replacement_arms=replace,regression_arms=regression,novice='six for boundary and regression, off for main evaluation',
              index_sha256=hashlib.sha256((site/'trial-137/index.html').read_bytes()).hexdigest(),
              runner_sha256=hashlib.sha256(Path('analyze.py').read_bytes()).hexdigest(),
              rule='all parties: 25-35% and full 95% Wilson interval within 20-40%; 30 turns maximum')
    (out/'selection.json').write_text(json.dumps(plan,indent=2,ensure_ascii=False)+'\n')
    print('Locked candidates:',chosen)


def final(data,out,selection,old):
    plan=json.loads(selection.read_text())
    candidates=[]
    replacements=[]
    paired=[]
    for boss in FIRST:
        for t in ('a','b'):
            candidates.append(dict(boss=boss,party=t,experiment=plan['experiment'][boss],
                **metrics(read(data/f'eval-{boss}-{t}.csv.gz',400))))
            rr=read(data/f'replace-{boss}-{t}.csv.gz',100)
            blind=read(data/f'replace-{boss}-blind-{t}.csv.gz',100)
            baseline={r['seed']:r['outcome'] for r in rr if r['arm']==f'{boss}-{t}'}
            for tag, records in [('role',rr),('ignore',blind)]:
                for arm in sorted({r['arm'] for r in records}):
                    subset=[r for r in records if r['arm']==arm]
                    assert {r['seed'] for r in subset}==set(baseline)
                    replacements.append(dict(boss=boss,policy=t,tag=tag,arm=arm,
                        gains=sum(r['outcome']=='win' and baseline[r['seed']]=='loss' for r in subset),
                        losses=sum(r['outcome']=='loss' and baseline[r['seed']]=='win' for r in subset),**metrics(subset)))
        for policy in ('counter','alternate'):
            fresh=read(data/f'control-{boss[:-1]}-{policy}.csv.gz',330)
            previous=[r for r in read(old/f'{boss}-{boss[:-1]}-next-{policy}-absent.csv.gz',330)
                      if r['arm']=='evolved70']
            reference={r['seed']:r for r in previous}
            for r in fresh:
                o=reference[r['seed']]
                keys=('outcome','consumed_turns','expired','start_hp','end_hp','gem','gold','ore','dust','random_draws','events')
                assert all(r[k]==o[k] for k in keys),(boss,policy,r['seed'])
                trace=json.loads(r['trace'])
                for turn in trace:
                    for effect in turn['effects']:
                        assert effect.pop() is False
                assert trace==json.loads(o['trace']),(boss,policy,r['seed'])
            paired.append(dict(stage=boss,policy=policy,matched=len(fresh)))
    for stage in REGRESSION:
        left=read(data/f'regress-{stage}-control.csv.gz',12)
        right=read(data/f'regress-{stage}-candidate.csv.gz',12)
        assert len(left)==len(right)==12
        for a,b in zip(left,right):
            assert all(a[k]==b[k] for k in a if k not in {'runner_ms','experiment','phase'}),(stage,a['seed'])
        paired.append(dict(stage=stage,policy='counter',matched=12))
    table(out/'evaluation.csv',candidates)
    table(out/'replacement.csv',replacements)
    table(out/'parity.csv',paired)
    print('Evaluation 1600, paired control replay 1320, unaffected pairs 96.')
    for row in candidates:
        print(row['boss'],row['party'],row['wins'],row['n'],row['win_pct'],row['wilson_low'],row['wilson_high'],row['band'])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('stage',choices=('check','select','final'))
    p.add_argument('data',type=Path)
    p.add_argument('out',type=Path)
    p.add_argument('--site',type=Path)
    p.add_argument('--selection',type=Path)
    p.add_argument('--old',type=Path)
    a=p.parse_args()
    if a.stage=='final':
        final(a.data,a.out,a.selection,a.old)
    elif a.stage=='select':
        select(a.data,a.out,a.site)
    else:
        tuning(a.data,a.out,'check')
