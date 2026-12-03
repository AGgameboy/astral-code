"""Check all paired trials and summarize results per stamina, including losses."""
import argparse
import csv
from collections import Counter
from itertools import groupby
from pathlib import Path
from statistics import median

from analyze import ARMS, SEEDS, STAGES


def load(path):
    with path.open(newline='') as file:
        return list(csv.DictReader(file))


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('raid',type=Path)
    parser.add_argument('gather',type=Path)
    parser.add_argument('previous',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    previous={(r['mode'],int(r['seed'])):r for r in load(args.previous) if r['team']=='trained'}
    summary=[]
    for mode,path in [('raid',args.raid),('gather',args.gather)]:
        rows=load(path)
        assert len(rows)==30*len(ARMS)
        baseline={int(r['seed']):r for r in rows if r['arm']=='baseline'}
        assert set(baseline)==set(SEEDS)
        for seed in (7,19,37):
            original=previous[mode,seed]
            assert all(baseline[seed][key]==original[key] for key in
                       ('stage','outcome','turns','nominal_seconds','cost','gold','ore','dust'))
        for arm,group in groupby(rows,key=lambda r:r['arm']):
            trials=list(group)
            assert [int(r['seed']) for r in trials]==SEEDS
            stage=STAGES[mode][int(arm=='lower_difficulty')]
            assert all(r['mode']==mode and int(r['stage'])==stage for r in trials)
            counts=Counter(r['outcome'] for r in trials)
            cost=sum(int(r['cost']) for r in trials)
            pair_better=sum(r['outcome']=='win' and baseline[int(r['seed'])]['outcome']!='win' for r in trials)
            pair_worse=sum(r['outcome']!='win' and baseline[int(r['seed'])]['outcome']=='win' for r in trials)
            row=dict(mode=mode,arm=arm,stage=stage,trials=len(trials),wins=counts['win'],
                     losses=counts['loss'],caps=counts['cap'],paired_win_gain=pair_better,paired_win_loss=pair_worse,
                     stamina=cost)
            for field in ('turns','wave_reached','nominal_seconds','runner_ms','start_hp','damage','heal','damage_taken',
                          'last_hit','no_attack_turns','skills_used','barrier_damage_prevented'):
                row['median_'+field]=median(int(r[field]) for r in trials)
            for field in ('gold','ore','dust','gem'):
                row[field+'_per_stamina']=round(sum(int(r[field]) for r in trials)/cost,4)
            summary.append(row)
        assert [r['arm'] for r in summary if r['mode']==mode]==list(ARMS)
    with args.output.open('w',newline='') as file:
        writer=csv.DictWriter(file,fieldnames=list(summary[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(summary)
    print('Matched original baseline outcomes, turns, nominal time, stamina and rewards in all 6 trial rows.')
    print('Validated 14 conditions, 30 paired seeds each, 420 total trials.')


if __name__=='__main__':
    main()
