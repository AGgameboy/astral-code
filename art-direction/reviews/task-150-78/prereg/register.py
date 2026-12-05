"""Build/replay a historical seed audit from pinned Git bytes, no battle execution."""
import csv
import gzip
import hashlib
import io
import subprocess
import sys
from pathlib import Path
from urllib.request import urlopen

HEAD = 'badb32f00f7d066181e52d130d98073c3dad9807'
root, out = map(Path, sys.argv[1:3])
caches = [Path(p) for p in sys.argv[3:] if p != "--verify"]
verify = '--verify' in sys.argv
historical = set()
old330 = []
old_eval = {}
inventory = []
for line in root.read_text().splitlines():
    metadata, path = line.split('\t', 1)
    if not path.endswith(('.csv','.csv.gz')):
        continue
    expected = metadata.split()[-1]
    candidates = (cache / path for cache in caches)
    cached = next((p for p in candidates if p.is_file()), None)
    if cached:
        raw = cached.read_bytes()
    else:
        raw = urlopen(f'https://raw.githubusercontent.com/AGgameboy/astral-code/{HEAD}/{path}',timeout=30).read()
    blob = hashlib.sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest()
    assert blob == expected, path
    plain = gzip.decompress(raw) if path.endswith('.gz') else raw
    reader = csv.DictReader(io.StringIO(plain.decode('utf-8-sig'), newline=''))
    rows = list(reader)
    direct = 'seed' in (reader.fieldnames or []) and not path.endswith('/historical-inputs.csv')
    seeds = [int(r['seed']) for r in rows] if direct else []
    historical.update(seeds)
    if path.endswith('task-150-65/prereg/seeds.csv'):
        old330 = seeds
    if '/task-150-74/prereg/' in path and Path(path).stem in {'orba-a','orba-b','zephyra-a','zephyra-b'}:
        old_eval['old-'+Path(path).stem]=seeds
    inventory.append((path,HEAD,blob,hashlib.sha256(raw).hexdigest(),len(rows),
        'seed column' if direct else 'no raw seed column',len(set(seeds)),
        ' '.join(map(str, sorted(set(seeds))))))
assert len(set(old330))==330 and set(old330) <= historical
assert len(historical)==4930 and len(old_eval)==4 and all(len(set(g))==400 for g in old_eval.values())
new = {'tune': [61000017+7919*i for i in range(200)],
       **{name:[start+7919*i for i in range(400)] for name,start in
          zip(('orba-a','orba-b','zephyra-a','zephyra-b','zephyra-c','zephyra-d'),
              (65000019,69000023,73000027,77000031,81000037,85000041))},
       'replace':[89000047+7919*i for i in range(100)]}
assert len(set(sum(new.values(),[]))) == sum(map(len,new.values()))
assert not historical.intersection(sum(new.values(),[]))
groups={'control':old330, **old_eval, **new}
for name, table in {'historical.csv':[('path','commit','blob','sha256','rows','status','distinct_seeds','seeds'),*inventory],
                    **{f'{k}.csv':[('seed',),*((s,) for s in v)] for k,v in groups.items()}}.items():
    buffer = io.StringIO(newline='')
    csv.writer(buffer,lineterminator='\n').writerows(table)
    data = buffer.getvalue().encode()
    if verify:
        assert (out/name).read_bytes()==data
    else:
        (out/name).write_bytes(data)
print(f'Pinned {len(inventory)} CSV paths, {sum(x[5]=="seed column" for x in inventory)} direct seed columns, '
      f'{len(historical)} historical seeds. 150-74 replay four ×400, regression stock 330; tune 200; '
      'independent four ×400 plus two flame-free ×400; replacement/response 100. New overlap 0.')
