"""Audit the trial matrix, pair the original seeds, and publish compact statistics."""
import argparse
import csv
import json
from collections import Counter
from pathlib import Path
from statistics import median

from analyze import ARMS, SEEDS, STAGES


def read(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


def med(values):
    return median(values) if values else None


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('runs',type=Path)
    parser.add_argument('previous',type=Path)
    args=parser.parse_args()
    out=[]
    for scenario,(mode,stage) in STAGES.items():
        trials=read(args.runs/f'{scenario}.csv')
        assert len(trials)==len(ARMS)*len(SEEDS)
        old=read(args.previous/f'{mode}.csv')
        for arm in ARMS:
            rows=[r for r in trials if r['arm']==arm]
            assert [int(r['seed']) for r in rows]==SEEDS
            assert all(r['mode']==mode and int(r['stage'])==stage for r in rows)
            counts=Counter(r['outcome'] for r in rows)
            stamina=sum(int(r['cost']) for r in rows)
            finished=[json.loads(r['wave_observations']) for r in rows]
            last=[entry[-1] for r,entry in zip(rows,finished) if r['final_wave_start_hp']]
            stats=dict(scenario=scenario,arm=arm,trials=len(rows),wins=counts['win'],losses=counts['loss'],caps=counts['cap'],
                       final_reached=len(last),
                       final_start_hp_median=med([w['start_hp'] for w in last]),
                       final_first_action_initial_median=med([w['enemy_turns_to_first_action'] for w in last]),
                       final_first_hit_turn_median=med([w['player_turns_before_hit'] for w in last if w['player_turns_before_hit'] is not None]),
                       normal_hits=sum(w['normal_hits'] for run in finished for w in run),
                       burst_hits=sum(w['burst_hits'] for run in finished for w in run),
                       final_normal_hits=sum(w['normal_hits'] for w in last),final_burst_hits=sum(w['burst_hits'] for w in last),
                       final_barrier_damage_prevented=sum(w['barrier_prevented'] for w in last),
                       final_barrier_breaks=sum(w['barrier_breaks'] for w in last),
                       final_healing_median=med([w['healing'] for w in last]))
            for key in ('turns','nominal_seconds','runner_ms','start_hp','heal','damage_taken'):
                stats[key+'_median']=med([int(r[key]) for r in rows])
            for key in ('gold','ore','dust'):
                stats[key+'_per_stamina']=round(sum(int(r[key]) for r in rows)/stamina,4)
            for prior in ('fifth_member','adaptive_placement','ready_skills'):
                paired={r['seed']:r['outcome'] for r in old if r['arm']==prior and int(r['stage'])==stage}
                if paired:
                    assert set(paired)==set(r['seed'] for r in rows)
                stats[f'wins_gained_vs_{prior}']=sum(paired[r['seed']]!='win' and r['outcome']=='win' for r in rows) if paired else None
                stats[f'wins_lost_vs_{prior}']=sum(paired[r['seed']]=='win' and r['outcome']!='win' for r in rows) if paired else None
            out.append(stats)
    with (args.runs/'summary.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,out[0],lineterminator='\n')
        w.writeheader()
        w.writerows(out)
    print('Validated 5 scenarios, 3 arms, 30 distinct paired starts per arm, 450 total.')
    print('Paired same-stage TASK-150-41 single-factor comparisons by identical start seed.')


if __name__=='__main__':
    main()
