"""Recompute the seeded comparison and enforce isolation in paired traces."""
from collections import defaultdict
import csv
import gzip
import math
from pathlib import Path
from statistics import median
import sys

OLD_SEEDS = [7, 19, 37] + [1009 + 131 * i for i in range(27)]
NEW_SEEDS = [91009 + 7919 * i for i in range(100)]


def distribution(turns):
    if not turns:
        return ('','','','')
    turns=sorted(turns)
    return (median(turns), turns[math.ceil(.9*len(turns))-1],
            sum(t>20 for t in turns), sum(t>30 for t in turns))


def main(directory, output):
    groups=defaultdict(dict)
    for path in sorted((directory/'data').glob('*.csv.gz')):
        if path.name.startswith('smoke-'):
            continue
        with gzip.open(path,'rt',newline='') as handle:
            for row in csv.DictReader(handle):
                key=tuple(row[field] for field in ('scenario','arm','variant','policy'))
                seed=int(row['seed'])
                assert seed not in groups[key]
                groups[key][seed]=row

    checks=0
    for (scenario,arm,variant,policy), rows in sorted(groups.items()):
        if variant!='both':
            continue
        single={'orba6':'orba','zephyra6':'zephyra'}.get(scenario,'control')
        reference=groups[scenario,arm,single,policy]
        for seed,row in rows.items():
            control=reference[seed]
            assert all(row[key]==control[key] for key in row if key not in ('variant','runner_ms')), (
                scenario,arm,seed,[key for key in row if row[key]!=control[key]])
            checks+=1
    assert checks==330,checks
    print('Identical paired input/action/state/reward traces (leakage and excluded cases):',checks)

    fields=('scenario','arm','variant','policy','cohort','n','wins','losses','expired','loss_to_win','win_to_loss',
            'win_median','win_p90','win_over20','win_over30','loss_median','loss_p90','loss_over20','loss_over30',
            'win_final_hp_median_pct','healing_median','partial_hit_mitigation_median','damage_taken_median',
            'win_per_stamina','orba_wind','orba_sequence','zephyra_avoids','zephyra_seals')
    with (output/'summary.csv').open('w',newline='') as handle:
        out=csv.writer(handle,lineterminator='\n')
        out.writerow(fields)
        for (scenario,arm,variant,policy), rows in sorted(groups.items()):
            if scenario not in ('orba6','zephyra6') or variant=='both':
                continue
            assert set(rows)==set(OLD_SEEDS+NEW_SEEDS)
            baseline=groups[scenario,arm,'control',policy]
            for cohort,seeds in (('old30',OLD_SEEDS),('registered100',NEW_SEEDS)):
                actual=[rows[seed] for seed in seeds]
                winners=[r for r in actual if r['outcome']=='win']
                losers=[r for r in actual if r['outcome']=='loss']
                assert len(winners)+len(losers)==len(seeds)
                changed=[(baseline[seed]['outcome'],rows[seed]['outcome']) for seed in seeds]
                def col(key):
                    return median(int(row[key]) for row in actual)
                out.writerow((scenario,arm,variant,policy,cohort,len(actual),len(winners),len(losers),
                              sum(r['expired']=='True' for r in losers),changed.count(('loss','win')),
                              changed.count(('win','loss')),
                              *distribution([int(r['consumed_turns']) for r in winners]),
                              *distribution([int(r['consumed_turns']) for r in losers]),
                              round(median(100*int(r['end_hp'])/int(r['start_hp']) for r in winners),2)
                              if winners else '',col('heal'),col('partial_hit_mitigation'),col('damage_taken'),
                              round(len(winners)/sum(int(r['cost']) for r in actual),6),
                              *(sum(int(r[k]) for r in actual) for k in fields[-4:])))

if __name__=='__main__':
    main(Path(sys.argv[1]), Path(sys.argv[2]))
