"""Build/replay a historical seed audit from pinned Git bytes, no battle execution."""
import csv
import gzip
import hashlib
import io
import subprocess
import sys
from pathlib import Path
from urllib.request import urlopen

HEAD = 'e440854f0356cd96c2bd53f7eb7e3b135d8bbd02'
root, old, new, out = map(Path, sys.argv[1:5])
verify = '--verify' in sys.argv
historical = set()
old330 = []
inventory = []
for line in root.read_text().splitlines():
    metadata, path = line.split('\t', 1)
    if not path.endswith(('.csv','.csv.gz')):
        continue
    expected = metadata.split()[-1]
    candidates = (new / path, old / path)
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
    inventory.append((path,HEAD,blob,hashlib.sha256(raw).hexdigest(),len(rows),
        'seed column' if direct else 'no raw seed column',len(set(seeds)),
        ' '.join(map(str, sorted(set(seeds))))))
assert len(set(old330))==330 and set(old330) <= historical
groups = {'control': old330, 'tune': [8100017+7919*i for i in range(200)],
          'orba-a': [10100019+7919*i for i in range(400)],
          'orba-b': [14100023+7919*i for i in range(400)],
          'zephyra-a': [18100031+7919*i for i in range(400)],
          'zephyra-b': [22100033+7919*i for i in range(400)],
          'replace': [26100037+7919*i for i in range(100)]}
assert len(set(sum(groups.values(),[]))) == sum(map(len,groups.values()))
assert not historical.intersection(sum((v for k,v in groups.items() if k!='control'), []))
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
      f'{len(historical)} historical seeds. Control 330; tuning 200; four independent arms ×400; replacement 100. New overlap 0.')
