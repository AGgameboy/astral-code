"""Audit the pinned input Git blobs and inventory historical seed columns once."""
import csv
import gzip
import hashlib
import io
import json
from pathlib import Path
from zipfile import ZipFile

root=Path('inputs')
tracked={line.split('\t',1)[1]:line.split('\t',1)[0].split()[-1]
         for line in Path('tree86').read_text().splitlines()}
csv_paths=[]
with Path('input-hashes.csv').open('w',newline='') as out:
    writer=csv.writer(out,lineterminator='\n')
    writer.writerow(['path','git_blob','sha256'])
    for path in Path('input-paths').read_text().splitlines():
        data=(root/path).read_bytes()
        blob=hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()
        assert blob==tracked[path],path
        writer.writerow([path,blob,hashlib.sha256(data).hexdigest()])
        if path.endswith(('.csv','.csv.gz')):
            csv_paths.append(path)

seeds=set()
direct=0
with Path('history.csv').open('w',newline='') as out:
    writer=csv.writer(out,lineterminator='\n')
    writer.writerow(['path','git_blob','rows','status','seed_values'])
    for path in csv_paths:
        raw=(root/path).read_bytes()
        if path.endswith('.gz'):
            raw=gzip.decompress(raw)
        reader=csv.DictReader(io.StringIO(raw.decode('utf-8-sig'),newline=''))
        rows=list(reader)
        eligible='seed' in (reader.fieldnames or []) and not path.endswith('/historical-inputs.csv')
        values={int(row['seed']) for row in rows} if eligible else set()
        direct+=eligible
        seeds.update(values)
        writer.writerow([path,tracked[path],len(rows),'seed column' if eligible else 'no direct raw seed column',
                         ' '.join(map(str,sorted(values)))])

p=root/'art-direction/reviews/task-150-85'
q=root/'art-direction/reviews/task-150-81'
with ZipFile(next(q.glob('*trial.zip'))) as archive:
    manifest=dict(line.split('  ',1)[::-1] for line in (q/'SHA256SUMS.txt').read_text().splitlines())
    assert len(manifest)==len(archive.namelist())==296
    assert {name:hashlib.sha256(archive.read(name)).hexdigest() for name in archive.namelist()}==manifest
    archive.extractall('fixed')
assert hashlib.sha256(next(q.glob('*trial.zip')).read_bytes()).hexdigest()==(q/'ZIP_SHA256.txt').read_text().split()[0]
declared=json.loads((p/'seeds.json').read_text())
assert set().union(*(set(group) for group in declared.values()))<=seeds
total=0
for case in sorted((p/'data').glob('*.csv.gz')):
    with gzip.open(case,'rt',newline='') as stream:
        rows=list(csv.DictReader(stream))
    first=rows[0]
    expected=declared[f"{first['boss']}-{first['side']}"]
    assert [int(row['seed']) for row in rows]==expected,case
    attempts=case.with_name(case.name.removesuffix('.csv.gz')+'.attempts')
    assert list(map(int,attempts.read_text().splitlines()))==expected,case
    assert len(rows)==20
    total+=len(rows)
assert total==3960 and len((p/'logs/boundary-attempts.log').read_text().splitlines())==4
for boss,expected in [('orba',[3465,3413,51255]),('zephyra',[2218,2438,30820])]:
    decision=json.loads((p/f'data/{boss}-decision.json').read_text())
    item=decision['candidate']
    assert item['values']==expected
    rates='-'.join(map(str,item['rates']))
    for cell in item['cells']:
        path=p/f"data/{boss}-{rates}-{cell['side']}-{cell['policy']}.csv.gz"
        with gzip.open(path,'rt',newline='') as stream:
            rows=list(csv.DictReader(stream))
        assert sum(row['outcome']=='win' for row in rows)==cell['wins']
        assert all([int(row[k]) for k in ('hit','burst','enemy_hp')]==expected for row in rows)
Path('historical-seeds.json').write_text(json.dumps(sorted(seeds))+'\n')
print(f'{len(csv_paths)} historical CSV, {direct} direct seed columns, {len(seeds)} distinct seeds')
print('150-85 exploration: 3960 raw rows and four boundary starts; frozen candidate counts match.')
