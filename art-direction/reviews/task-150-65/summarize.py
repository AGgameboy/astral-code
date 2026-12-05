"""Check the registered case matrix and summarize the matched controls and swaps."""
import argparse
from collections import defaultdict
import csv
import gzip
import json
from math import ceil
from pathlib import Path
from statistics import median

from replacement import PAIRINGS

BASELINE = ('starter','guard','evolved50','evolved70')
NEW_PARTIES = ('replacement','mixed-wind','mixed-ground')
BOSSES = {'orba6':('control','orba','orba-next'), 'zephyra6':('control','zephyra','zephyra-next')}
POLICIES = ('counter','alternate')


def read(path, seeds):
    groups = defaultdict(dict)
    with gzip.open(path,'rt',newline='') as stream:
        for row in csv.DictReader(stream):
            seed = int(row['seed'])
            group = groups[row['arm']]
            assert seed not in group, (path,seed)
            assert row['outcome'] in ('win','loss') and int(row['consumed_turns'])<=30, row
            group[seed] = row
    assert all(set(rows)==set(seeds) for rows in groups.values()),path
    return groups


def wins(rows):
    return {seed for seed,row in rows.items() if row['outcome']=='win'}


def distribution(rows, outcome):
    turns=sorted(int(r['consumed_turns']) for r in rows.values() if r['outcome']==outcome)
    return (median(turns),turns[ceil(.9*len(turns))-1]) if turns else ('','')


def metrics(rows):
    won = wins(rows)
    events = [event for row in rows.values() for event in json.loads(row['events'])]
    guarded = [event[2] for event in events if event[1]=='reserve']
    costs = sum(bool(event['attacks'] and event['enemyHpAfter']>0) or event['lostHeal']>0 for event in guarded)
    reopens = sum(1 for row in rows.values() for turn in json.loads(row['trace'])
                  if turn.get('after') and turn['wave']==4 and turn['gap']==turn['turn']
                  and turn['after']['barrierAt']==turn['turn']+1
                  and turn['after']['thirdPhase']==turn['thirdPhase'])
    return (len(rows),len(won),len(rows)-len(won),sum(row['expired']=='True' for row in rows.values()),
        *distribution(rows,'win'),*distribution(rows,'loss'),
        median(float(rows[s]['end_hp'])/int(rows[s]['start_hp']) for s in won) if won else '',
        median(int(row['heal']) for row in rows.values()),median(int(row['partial_hit_mitigation']) for row in rows.values()),
        round(len(won)/sum(int(row['cost']) for row in rows.values()),6),
        sum(int(rows[s]['orba_wind'])>0 for s in won),sum(int(rows[s]['orba_sequence'])>0 for s in won),
        sum(int(rows[s]['zephyra_avoids'])>0 for s in won),sum(int(rows[s]['zephyra_seals'])>0 for s in won),
        len(guarded),costs,sum(event['lostHeal'] for event in guarded),reopens)


def save(path, fields, rows):
    with path.open('w',newline='',encoding='utf-8') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(fields)
        out.writerows(rows)


def main(args):
    cohorts=defaultdict(list)
    with args.seeds.open(newline='') as file:
        for row in csv.DictReader(file):
            cohorts[row['cohort']].append(int(row['seed']))
    all_seeds=sum(cohorts.values(),[])
    assert len(set(all_seeds))==330
    cols = ('n','wins','losses','expired','win_median','win_p90','loss_median','loss_p90',
            'win_hp_ratio_median','healing_median','mitigation_median','wins_per_stamina',
            'wins_with_wind','wins_with_sequence','wins_with_avoid','wins_with_seal',
            'reserves','reserves_with_effect_proxy','effective_hp_healing_lost','orba_reopens')
    main_rows=[]
    swap_rows=[]
    parity_count=0
    for boss,variants in BOSSES.items():
        for variant in variants:
            for policy in POLICIES:
                arms={}
                for mode, expected in (('absent',BASELINE),('enabled',NEW_PARTIES)):
                    data=read(args.data/f'{boss}-{variant}-{policy}-{mode}.csv.gz',all_seeds)
                    assert set(data)==set(expected)
                    arms.update(data)
                    for arm, rows in data.items():
                        for cohort,seeds in cohorts.items():
                            selected={s:rows[s] for s in seeds}
                            guard={s:arms['guard'][s] for s in seeds}
                            main_rows.append((boss,variant,policy,mode,arm,cohort,*metrics(selected),
                                              len(wins(selected)-wins(guard)),len(wins(guard)-wins(selected))))
                if args.historical:
                    p=args.historical/f'{boss}-{variant}-{policy}.csv.gz'
                    if p.exists():
                        previous=read(p,all_seeds[:230])
                        keys=('outcome','consumed_turns','expired','start_hp','end_hp','enemy_hp_remaining','gem','gold','ore','dust','trace','events')
                        for arm in BASELINE:
                            for s in all_seeds[:230]:
                                assert all(previous[arm][s][k]==arms[arm][s][k] for k in keys),(boss,variant,policy,arm,s)
                                parity_count+=1
                for cohort,seeds in cohorts.items():
                    existing={s:arms['guard'][s] for s in seeds}
                    candidate={s:arms['replacement'][s] for s in seeds}
                    swap_rows.append((boss,variant,policy,cohort,'Roy/Emida as follower',
                                      *metrics(existing)[:4],*metrics(candidate)[:4],
                                      len(wins(candidate)-wins(existing)),len(wins(existing)-wins(candidate))))
        data=read(args.data/f'{boss}-one-slot.csv.gz',cohorts['old30'])
        assert set(data)=={f'{a}-{mode}' for a,*_ in PAIRINGS for mode in ('existing','candidate')}
        for pair,*_ in PAIRINGS:
            existing=data[pair+'-existing']
            candidate=data[pair+'-candidate']
            swap_rows.append((boss,variants[-1],'counter','old30',pair+' as leader',
                              *metrics(existing)[:4],*metrics(candidate)[:4],
                              len(wins(candidate)-wins(existing)),len(wins(existing)-wins(candidate))))
        same_role=read(args.data/f'{boss}-conversion-same-role.csv.gz',cohorts['old30'])
        assert set(same_role)=={'finn','ireta','nuera'}
        for label in ('ireta','nuera'):
            existing=same_role['finn']
            candidate=same_role[label]
            swap_rows.append((boss,variants[-1],'counter','old30',f'{label} vs Finn as leader',
                              *metrics(existing)[:4],*metrics(candidate)[:4],
                              len(wins(candidate)-wins(existing)),len(wins(existing)-wins(candidate))))
    save(args.out/'raid-summary.csv',('boss','variant','policy','availability','party','cohort',*cols,
         'loss_to_win_vs_guard','win_to_loss_vs_guard'),main_rows)
    save(args.out/'one-slot-summary.csv',('boss','variant','policy','cohort','pair','n_existing','wins_existing',
         'losses_existing','expired_existing','n_candidate','wins_candidate','losses_candidate','expired_candidate',
         'loss_to_win','win_to_loss'),swap_rows)
    assert len(main_rows)==336 and sum(r[6] for r in main_rows)==27720
    print('Registered raid cases',sum(r[6] for r in main_rows))
    print('Additional matched one-slot battles',2*15*30)
    print('Overlapping 150-59 baseline cases with identical stored outcome, loot and turn trace',parity_count)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data',type=Path)
    parser.add_argument('seeds',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--historical',type=Path)
    main(parser.parse_args())
