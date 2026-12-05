"""Reuse the checked 150-86 history and audit only added or changed inputs."""
import csv
import gzip
import hashlib
import io
import json
from pathlib import Path

from explore85 import CELLS, values
from runner81 import PARTIES

inputs=Path('inputs/art-direction/reviews')
old=inputs/'task-150-86'
recent=inputs/'task-150-87'
tracked={line.split('\t',1)[1]:line.split('\t',1)[0].split()[-1] for line in Path('tree').read_text().splitlines()}
seeds=set()
with (old/'prereg/history.csv').open() as f:
    prior=list(csv.DictReader(f))
    for row in prior:
        seeds.update(map(int,row['seed_values'].split()))
assert len(prior)==796 and len(seeds)==11922
old_registered=set().union(*(set(group) for group in json.loads((old/'prereg/plan.json').read_text())['seeds'].values()))
seeds.update(old_registered)
exploration=json.loads((recent/'seeds.json').read_text())
old_exploration=set().union(*(set(group) for group in exploration.values()))
assert old_exploration<=seeds

added=[]
total=0
rates={'orba':(245,175,150),'zephyra':(175,125,100)}
expected={'orba':(3396,3413,51255),'zephyra':(2426,2438,30820)}
for path in Path('delta-paths').read_text().splitlines():
    raw=(Path('inputs')/path).read_bytes()
    blob=hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()
    assert blob==tracked[path],path
    plain=gzip.decompress(raw) if path.endswith('.gz') else raw
    reader=csv.DictReader(io.StringIO(plain.decode('utf-8-sig'),newline=''))
    rows=list(reader)
    eligible='seed' in (reader.fieldnames or []) and not path.endswith('/historical-inputs.csv')
    found={int(row['seed']) for row in rows} if eligible else set()
    seeds.update(found)
    added.append((path,blob,hashlib.sha256(raw).hexdigest(),len(rows),'direct seed' if eligible else 'no direct seed',' '.join(map(str,sorted(found)))))

    if '/task-150-87/data/' in path and path.endswith('.csv.gz'):
        assert len(rows)==20
        a=rows[0]
        boss,side=a['boss'],a['side']
        assert [int(row['seed']) for row in rows]==exploration[f'{boss}-{side}']
        assert all(tuple(int(row[k]) for k in ('hit','burst','enemy_hp'))==expected[boss] for row in rows)
        peers=[]
        for row in rows:
            assert [row[k] for k in ('boss','side','policy')]==[boss,side,a['policy']]
            peers.append(int(row['seed']))
        assert len(set(peers))==20
        total+=len(rows)
assert total==280
assert len((recent/'logs/boundary-attempts.log').read_text().splitlines())==5
with (recent/'cells.csv').open() as f:
    rows=list(csv.DictReader(f))
assert len(rows)==14
assert all(row['reference_to_win']==row['reference_to_loss']=='0' for row in rows)
assert {boss:values(boss,rate) for boss,rate in rates.items()}==expected
with Path('history-delta.csv').open('w',newline='') as f:
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow(['path','blob','sha256','rows','status','seed_values'])
    writer.writerows(added)

groups={}
jobs={}
def allocate(group,n):
    start=480000019+4000000*len(groups)
    groups[group]=[start+7933*i for i in range(n)]


for boss,cells in CELLS.items():
    for side in 'ab':
        group=f'{boss}-{side}'
        allocate(group,400)
        for s,policy in cells:
            if s==side:
                jobs[f'eval-{boss}-{side}-{policy}']=[boss,side,f'stat-{policy}-{side}',rates[boss],group,f'{boss}6-{side}',f'{boss}6','site']
regression={'normal1':'initial','normal30':'guard','medium':'guard','gather2':'guard','gather3':'guard',
            'outside':'guard','orbaLower':'guard','zephyraLower':'guard'}
for route,arm in regression.items():
    boss='zephyra' if route=='zephyraLower' else 'orba'
    group=f'regression-{route}'
    allocate(group,12)
    for source in ('site','fixed'):
        jobs[f'{group}-{source}']=[boss,'','counter',rates[boss],group,arm,route,source]
new=[seed for group in groups.values() for seed in group]
assert len(new)==len(set(new)) and not seeds.intersection(new)
sha_paths=('site/trial-137/index.html','site/trial-137/sw.js','fixed/trial-137/index.html','fixed/trial-137/sw.js',
           'runner86.py','runner81.py','explore85.py','build85.py','run88.py','register88.py')
plan=dict(candidates=rates,values=expected,parties=PARTIES,policies=CELLS,jobs=jobs,seeds=groups,
          orders={'zephyra':['a-blind','a-avoid','a-stance','a-receive','b-blind','b-avoid','b-stance','b-receive'],
                  'orba':['a-nonwind','a-blind','a-wind','b-wind','b-nonwind','b-blind']},
          first_zephyra_pair=['eval-zephyra-a-blind','eval-zephyra-a-avoid'],
          diagnostics={'new_battles':0,'reuse':'150-86 matched controls, AS/slot replacement and flame-free evidence'},
          sha256={file:hashlib.sha256(Path(file).read_bytes()).hexdigest() for file in sha_paths})
Path('plan.json').write_text(json.dumps(plan,indent=2)+'\n')
print(f'Reused 796 history CSV / 11922 prior seeds, audited {len(added)} changed or added CSV, union {len(seeds)} seeds.')
print(f'150-87 confirmed 280 battles plus 5 boundary starts, zero outcome flips; {len(new)} newly registered seeds, overlap zero.')
