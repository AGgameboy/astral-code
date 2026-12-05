from pathlib import Path
import csv
import gzip

def read(path):
    with gzip.open(path,'rt',newline='') as f:
        return {(row['arm'],row['seed']):row for row in csv.DictReader(f)}

for stage in ('normal1','normal30','medium','gather2','gather3','outside'):
    absent = read(Path(f'data/{stage}-control-counter-absent.csv.gz'))
    enabled = read(Path(f'data/{stage}-control-counter-enabled.csv.gz'))
    assert len(absent) == 8
    for key, row in absent.items():
        assert all(row[k]==enabled[key][k] for k in row if k not in {'novice','runner_ms'}), (stage,key)
    print(stage,len(absent),'paired cases identical; replacement cases',len(enabled)-len(absent))
for n in range(1,7):
    results=read(Path(f'data/novice{n}-control-counter-intro.csv.gz'))
    assert len(results)==12 and all(row['outcome']=='win' and row['received']=='1' and row['cost']=='0'
        and all(row[k]=='0' for k in ('gold','gem','ore','dust')) for row in results.values())
    print('intro',n,'12/12 level 1 original starter wins with exclusive first reward')
