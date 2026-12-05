"""Analyze published battles only. No game or browser execution."""
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median
import argparse
import csv
import gzip
import json


def read(p):
    with gzip.open(p, 'rt', newline='') as f:
        return list(csv.DictReader(f))


def write(p, rows):
    with p.open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def describe(boss, phase, group, rows):
    end = defaultdict(list)
    result = Counter()
    deadline_hp = []
    for row in rows:
        won = row['outcome'] == 'win'
        if won:
            result['wins'] += 1
        else:
            result[row['loss_reason']] += 1
            if row['loss_reason']=='deadline':
                deadline_hp.append(int(row['enemy_hp_remaining']))
        trace = json.loads(row['trace'])
        final = [t for t in trace if t['wave'] == 4]
        if final:
            result['final_entries'] += 1
            end['entry_hp'].append(final[0]['hp'])
            end['final_resolves'].append(sum('after' in t for t in final))
            end['remaining_enemy_hp'].append(int(row['enemy_hp_remaining']))
        result['warned_resolutions'] += sum(t['shownWarning'] is not None and 'after' in t for t in final)
        result['stance_resolutions'] += sum(t.get('stance') is not None and 'after' in t for t in final)
        for t in final:
            for fx in t['effects']:
                if fx[4]:
                    result['burst_hits'] += 1
                if fx[5] and fx[5]['dispersed']:
                    result['dispersed'] += 1
                if fx[5] and fx[5]['seal']:
                    result['seals'] += 1
                if fx[6]:
                    result['reservations'] += 1
                    result['forgone_attacks'] += len(fx[6]['attacks'])
                    result['forgone_healing'] += int(fx[6]['lostHeal'])
    return dict(boss=boss,phase=phase,group=group,n=len(rows),
                **{key:result[key] for key in ('wins','deadline','ordinary_hp','burst_hp','final_entries',
                    'warned_resolutions','stance_resolutions','burst_hits','dispersed','seals','reservations',
                    'forgone_attacks','forgone_healing')},
                deadline_hp_min=min(deadline_hp) if deadline_hp else '',
                deadline_hp_median=median(deadline_hp) if deadline_hp else '',
                deadline_hp_max=max(deadline_hp) if deadline_hp else '',
                deadline_within_10_pct=sum(h<=4100 for h in deadline_hp) if boss=='orba6' else '',
                **{f'{key}_median': median(values) if values else '' for key,values in
                   ((k,end[k]) for k in ('entry_hp','final_resolves','remaining_enemy_hp'))})


def compare(boss, side, label, ref, pair):
    a={r['seed']:r for r in ref}
    b={r['seed']:r for r in pair}
    assert a.keys()==b.keys() and len(a)==100
    wins=lambda dataset: {s for s,r in dataset.items() if r['outcome']=='win'}
    changes=Counter()
    for seed in a:
        rt=json.loads(a[seed]['trace'])
        pt=json.loads(b[seed]['trace'])
        assert rt[0]['hand']==pt[0]['hand']
        if a[seed]['trace']!=b[seed]['trace']:
            changes['trace']+=1
        if a[seed]['random_draws']!=b[seed]['random_draws']:
            changes['rng']+=1
    return dict(boss=boss,party=side,change=label,n=len(a),base_wins=len(wins(a)),changed_wins=len(wins(b)),
                win_to_loss=len(wins(a)-wins(b)),loss_to_win=len(wins(b)-wins(a)),
                changed_trace=changes['trace'],changed_rng_total=changes['rng'])


def run(root,out):
    allstats=[]
    pairs=[]
    for boss in ('orba6','zephyra6'):
        for side in ('a','b'):
            group=f'{boss}-{side}'
            evaluation=read(root/f'eval-{group}.csv.gz')
            assert len(evaluation)==400
            allstats.append(describe(boss,'evaluation',side,evaluation))
            role=read(root/f'replace-{group}.csv.gz')
            base=[r for r in role if r['arm']==group]
            blind=read(root/f'replace-{boss}-blind-{side}.csv.gz')
            allstats.append(describe(boss,'paired',f'{side}:base',base))
            allstats.append(describe(boss,'paired',f'{side}:ignore',blind))
            pairs.append(compare(boss,side,'ignore',base,blind))
            for arm in sorted({r['arm'] for r in role}-{group}):
                swapped=[r for r in role if r['arm']==arm]
                change=arm.split('-')[-1]
                allstats.append(describe(boss,'paired',f'{side}:{change}',swapped))
                pairs.append(compare(boss,side,change,base,swapped))
    write(out/'trace-metrics.csv',allstats)
    write(out/'matched-outcomes.csv',pairs)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('data',type=Path)
    p.add_argument('output',type=Path)
    args=p.parse_args()
    run(args.data,args.output)
