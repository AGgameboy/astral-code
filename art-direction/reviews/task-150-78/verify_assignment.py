"""Audit every raw encounter's seed and arm against the two registrations."""
import csv
import gzip
from collections import Counter,defaultdict
import json
from pathlib import Path
import sys

data,registration,selection=map(Path,sys.argv[1:])
lock=json.loads(selection.read_text())
groups={}
for file in registration.glob('*.csv'):
    if file.name=='historical.csv':
        continue
    with file.open(newline='') as f:
        groups[file.stem]=[r['seed'] for r in csv.DictReader(f)]
counts=Counter()
for path in sorted(data.glob('*.csv.gz')):
    with gzip.open(path,'rt',newline='') as f:
        records=list(csv.DictReader(f))
    first=records[0]
    phase,boss,policy=map(first.get,('phase','scenario','policy'))
    key={'tune':'tune','evaluate':f'{boss[:-1]}-{policy}','replay':f'old-{boss[:-1]}-{policy}',
         'replace':'replace','control':'control','regress':'control'}[phase]
    expected=groups[key][:12] if path.name.startswith('regress-') else groups[key]
    by_arm=defaultdict(list)
    for r in records:
        assert (r['phase'],r['scenario'],r['policy'])==(phase,boss,policy),path
        if phase in ('evaluate','replace','regress'):
            assert (r['arm74'],r['arm78'],r['variant'],r['experiment'])==(
                lock['arm74'][boss],lock['arm78'][boss],lock['raid_trial'][boss],lock['experiment'][boss]),path
        by_arm[r['arm']].append(r['seed'])
    assert all(seeds==expected for seeds in by_arm.values()),path
    if phase=='replace':
        assert set(by_arm)==set(lock['replacement_arms'][boss][policy]),path
    counts[phase]+=len(records)
assert counts==dict(tune=5200,replay=1600,evaluate=2400,replace=3200,control=96,regress=96),counts
for phase,n in sorted(counts.items()):
    print(phase,n)
