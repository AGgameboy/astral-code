"""Check the actual raw CSV seed assignments against the two frozen registrations."""
import argparse
from collections import defaultdict
import csv
import gzip
import json
from pathlib import Path


def main(data, prereg, lock):
    plan=json.loads(lock.read_text())
    groups={}
    for path in prereg.glob('*.csv'):
        if path.name=='historical.csv':
            continue
        with path.open(newline='') as f:
            groups[path.stem]=[r['seed'] for r in csv.DictReader(f)]
    files=defaultdict(int)
    battles=defaultdict(int)
    for path in sorted(data.glob('*.csv.gz')):
        with gzip.open(path,'rt',newline='') as f:
            records=list(csv.DictReader(f))
        first=records[0]
        scenario=first['scenario']
        phase=first['phase']
        policy=first['policy']
        expected=groups[{'tune':'tune','replace':'replace','control':'control','regress':'control',
                         'evaluate':f'{scenario[:-1]}-{policy}'}[phase]]
        if path.name.startswith('regress-'):
            expected=expected[:12]
        arms=defaultdict(list)
        for row in records:
            arms[row['arm']].append(row['seed'])
            assert row['phase']==phase and row['policy']==policy and row['scenario']==scenario
            if phase in ('evaluate','replace','regress'):
                assert row['variant']==plan['raid_trial'][scenario] and row['experiment']==plan['experiment'][scenario]
        assert all(seed==expected for seed in arms.values()),path
        if phase=='replace':
            assert set(arms)==set(plan['replacement_arms'][scenario][policy])
        if phase=='regress':
            assert set(arms)==set(plan['regression_arms'][scenario])
        files[phase]+=1
        battles[phase]+=len(records)
    assert battles==dict(control=1416, regress=96, tune=5200, evaluate=1600, replace=2400),battles
    for phase in sorted(battles):
        print(phase,files[phase],battles[phase])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data',type=Path)
    parser.add_argument('prereg',type=Path)
    parser.add_argument('lock',type=Path)
    a=parser.parse_args()
    main(a.data,a.prereg,a.lock)
