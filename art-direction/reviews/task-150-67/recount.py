"""Read TASK-150-65 CSVs without executing game code."""
import argparse
import csv
import gzip
import json
from pathlib import Path
from collections import Counter
from math import sqrt
from statistics import median

PAIRS = dict(maruka=60, ireta=61, seryuna=62, emida=63, nuera=64, kadomu=65)
BOSSES = {'orba6': ('control','orba','orba-next'), 'zephyra6': ('control','zephyra','zephyra-next')}


def rows(path):
    with gzip.open(path,'rt',newline='') as f:
        yield from csv.DictReader(f)


def write(path, records):
    with path.open('w',newline='',encoding='utf-8') as f:
        out=csv.DictWriter(f,fieldnames=list(records[0]),lineterminator='\n')
        out.writeheader()
        out.writerows(records)


def unit_metrics(matches, candidate):
    count=Counter()
    for row in matches:
        for turn in json.loads(row['trace']):
            if not turn['skills'] or turn['skills'][0]!=candidate:
                continue
            count['attempts']+=1
            if candidate in (61,64):
                element={61:1,64:4}[candidate]
                hand=turn['hand']
                count['has_target']+=any(e not in (6,element) for e in hand)
                count['one_short_of_pair']+=hand.count(element)==1 and any(e not in (6,element) for e in hand)
            elif candidate in (62,63):
                assert turn['effects'], turn
                amt=turn['effects'][0][3 if candidate==62 else 0]
                count['nonzero']+=amt>0
                count['points']+=amt
    return {key:count[key] if key in (
        {'attempts','has_target','one_short_of_pair'} if candidate in (61,64)
        else {'attempts','nonzero','points'} if candidate in (62,63) else {'attempts'}) else ''
        for key in ('attempts','has_target','one_short_of_pair','nonzero','points')}


def wilson(w,n):
    p=w/n
    z=1.95996398454
    center=(p+z*z/(2*n))/(1+z*z/n)
    d=z*sqrt(p*(1-p)/n+z*z/(4*n*n))/(1+z*z/n)
    return round(100*(center-d),2),round(100*(center+d),2)


def main(args):
    with (args.source/'prereg/seeds.csv').open(newline='') as f:
        cohorts={r['seed']:r['cohort'] for r in csv.DictReader(f)}
    roles=[]
    baseline=[]
    for boss, variants in BOSSES.items():
        r=list(rows(args.source/'data'/f'{boss}-one-slot.csv.gz'))
        assert len(r)==360
        for label,candidate in PAIRS.items():
            for variant in ('existing','candidate'):
                a=[x for x in r if x['arm']==f'{label}-{variant}']
                assert len(a)==len({row['seed'] for row in a})==30
                roles.append(dict(boss=boss,unit=label,arm=variant,n=len(a),
                    wins=sum(x['outcome']=='win' for x in a),expired=sum(x['expired']=='True' for x in a),
                    party_heal_median=median(int(x['heal']) for x in a),
                    party_mitigation_median=median(int(x['partial_hit_mitigation']) for x in a),
                    party_damage_median=median(int(x['damage']) for x in a),
                    **(unit_metrics(a,candidate) if variant=='candidate' else
                       dict.fromkeys(('attempts','has_target','one_short_of_pair','nonzero','points'),''))
                ))
        for variant in variants:
            for policy in ('counter','alternate'):
                a=[r for r in rows(args.source/'data'/f'{boss}-{variant}-{policy}-absent.csv.gz')
                   if r['arm']=='evolved70']
                assert len(a)==len({row['seed'] for row in a})==330
                assert max(int(row['consumed_turns']) for row in a)<=30
                assert len({r['party_effective'] for r in a})==1
                for c in ('old30','task52-100','task59-100','new100','all'):
                    sample=[x for x in a if c=='all' or cohorts[x['seed']]==c]
                    w=sum(x['outcome']=='win' for x in sample)
                    lo,hi=wilson(w,len(sample))
                    final=[json.loads(x['wave_observations'])[-1] for x in sample if int(x['wave_reached'])==5]
                    boss_stats=json.loads(sample[0]['enemy_waves'])[-1]
                    baseline.append(dict(boss=boss,arm=variant,policy=policy,cohort=c,n=len(sample),wins=w,
                       expired=sum(x['expired']=='True' for x in sample),wilson_lower_pct=lo,wilson_upper_pct=hi,
                       median_turns=median(int(x['consumed_turns']) for x in sample),
                       final_wave_cases=len(final),median_final_burst_hits=median(x['burst_hits'] for x in final),
                       final_hp=boss_stats['hp'],normal_hit=boss_stats['hit'],burst=boss_stats['burst']))
    write(args.roles,roles)
    write(args.baseline,baseline)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('roles',type=Path)
    parser.add_argument('baseline',type=Path)
    main(parser.parse_args())
