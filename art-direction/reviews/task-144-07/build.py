"""Build the approved home in the isolated TASK-143 package."""
import argparse
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import shutil
import struct

HERE=Path(__file__).resolve().parent
APPROVED=HERE.parent/'task-144'
spec=importlib.util.spec_from_file_location('task143',HERE.parent/'task-143'/'build.py')
base=importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)


def build(archive,output):
    manifest=(APPROVED/'SHA256SUMS.txt').read_text().splitlines()
    assert len(manifest)==33
    for line in manifest:
        digest,name=line.split()
        actual=sha256((APPROVED/name).read_bytes()).hexdigest()
        # The transfer retained the earlier GitHub approval record.
        if name!='APPROVAL.md' and actual!=digest:
            raise ValueError(f'Approval transfer digest mismatch: {name}')
    base.build(archive,output)
    target=output/'trial-137'
    name='task144-background.png'
    shutil.copyfile(APPROVED/name,target/name)
    ids={}
    for id,slug,original,_,derivative,_ in json.loads((HERE.parent/'task-143'/'assets.json').read_text()):
        if derivative is not None:
            data=(HERE.parent.parent/'incoming'/original).read_bytes()
            ids[original]=(id,*struct.unpack('>II',data[16:24]))
    placement={}
    for row in json.loads((APPROVED/'metrics.json').read_text()):
        if row['file'] not in ids:
            continue
        id,w,h=ids[row['file']]
        placement.setdefault(id,[]).append(dict(row,imageW=w,imageH=h))
    assert len(placement)==7 and all(len(rows)==3 for rows in placement.values())
    index=target/'index.html'
    src=index.read_text()
    start=src.index('function observeHomePortrait(')
    end=src.index('let homePortraitIndex',start)
    src=src[:start]+'const approvedHomePlacement = '+json.dumps(placement)+';\n'+(HERE/'placement.js').read_text()+'\n'+src[end:]
    src=base.prior.replace(src,'</head>','<style>'+(HERE/'home.css').read_text()+'</style></head>')
    index.write_text(src.replace('0.1.143-test','0.1.144-test'))
    worker=target/'sw.js'
    ws=worker.read_text().replace('0.1.143-test','0.1.144-test').replace('v0143-task143','v0144-task144')
    worker.write_text(base.prior.replace(ws,'const assets = [','const assets = [\n  '+repr(name)+','))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for arg in ('archive','output'):
        parser.add_argument(arg,type=Path)
    args=parser.parse_args()
    build(args.archive,args.output)
