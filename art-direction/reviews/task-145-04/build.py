"""Build the approved summon UI in the isolated TASK-144 package."""
import argparse
import hashlib
import importlib.util
from pathlib import Path
import shutil
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ASSETS = 'art-direction/reviews/task-145/'
spec = importlib.util.spec_from_file_location('task144', HERE.parent/'task-144-07'/'build.py')
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)


def verified(commit, folder, count):
    prefix = ASSETS + folder + '/'
    def read(name):
        return subprocess.check_output(['git','show',commit+':'+prefix+name],cwd=ROOT)
    rows=read('SHA256SUMS.txt').decode().splitlines()
    if len(rows)!=count:
        raise ValueError(f'Unexpected manifest length: {folder}')
    files={}
    for line in rows:
        digest,name=line.split(maxsplit=1)
        data=read(name)
        if hashlib.sha256(data).hexdigest()!=digest or (ROOT/prefix/name).read_bytes()!=data:
            raise ValueError(f'Digest mismatch: {folder}/{name}')
        files[name]=data
    return files


def build(archive, output):
    approved=verified('604edb3a5e97c038d756d2d5a4fe367f89f4fd85','approved',3)
    ref=verified('1be97149cac563f6cf14173b82b49bcfe39bdb03','reference',19)
    name='summon-background-original.png'
    digest='f2a0895f5a46e3a8a2db8c9ecc415cf85e420401383fa6e46a37d6eafb0bcbea'
    if hashlib.sha256(approved[name]).hexdigest()!=digest or digest.encode() not in approved['APPROVAL.md']:
        raise ValueError('Background approval digest mismatch')
    base.build(archive,output)
    trial=output/'trial-137'
    noctis='art/featured/noctis.webp'
    if (trial/noctis).read_bytes()!=ref[noctis]:
        raise ValueError('Noctis digest mismatch')
    shutil.copyfile(ROOT/ASSETS/'approved'/name,trial/name)
    index=trial/'index.html'
    src=index.read_text().replace('0.1.144-test','0.1.145-test')
    replace=base.base.prior.replace
    src=replace(src,'</head>','<style>'+(HERE/'summon.css').read_text()+'</style></head>')
    src=replace(src,'<h2>星界召喚</h2><div class="summon-banner">','<section class="summon-altar"><h2>星界召喚</h2><div class="summon-banner">')
    src=replace(src,'${unitTraits(units[19])}</div></div><div class="line">','${unitTraits(units[19])}</div></div></section><div class="line summon-rates">')
    index.write_text(src)
    worker=trial/'sw.js'
    ws=worker.read_text().replace('0.1.144-test','0.1.145-test').replace('v0144-task144','v0145-task145')
    worker.write_text(replace(ws,'const assets = [','const assets = [\n  '+repr(name)+','))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ('archive','output'):
        p.add_argument(name,type=Path)
    args=p.parse_args()
    build(args.archive,args.output)
