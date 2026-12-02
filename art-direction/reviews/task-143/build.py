"""Build TASK-143 from TASK-142 with existing, hash-verified art only."""
import argparse
import hashlib
import importlib.util
import json
import shutil
from pathlib import Path

HERE=Path(__file__).resolve().parent
ART=HERE.parent.parent
spec=importlib.util.spec_from_file_location('task142',HERE.parent/'task-142'/'build.py')
prior=importlib.util.module_from_spec(spec)
spec.loader.exec_module(prior)


def build(archive, output):
    rows=json.loads((HERE/'assets.json').read_text())
    materials={}
    for id,slug,original,expected,derivative,placement in rows:
        source=ART/'incoming'/original
        if hashlib.sha256(source.read_bytes()).hexdigest()!=expected:
            raise ValueError(f'Original SHA-256 mismatch: {original}')
        if derivative is None:
            continue
        webp=HERE.parent/f'task-{derivative}'/f'{slug}-q92.webp'
        cfg=json.loads((HERE.parent/f'task-{placement}'/'placement.json').read_text())[slug]
        materials[id]=(webp,dict(cfg,src=f'home-143/{webp.name}'))
    prior.build(archive,output)
    target=output/'trial-137'
    index=target/'index.html'
    (target/'home-143').mkdir()
    for webp,_ in materials.values():
        shutil.copyfile(webp,target/'home-143'/webp.name)
    src=index.read_text().replace('0.1.142-test','0.1.143-test')
    style="""<style>
.placed-home-character {
  inset: var(--portrait-y,8px) auto auto var(--portrait-x,19%);
  margin: 0;
  width: var(--portrait-w,62%);
  height: var(--portrait-h,90%);
  object-position: center bottom;
}
.home-stage:has(.placed-home-character) .home-dais { bottom: 14px; }
</style>"""
    src=prior.replace(src,'</head>',style+'</head>')
    src=prior.replace(src,'let homePortraitIndex = 0;',
        'const homeArtCandidates = '+json.dumps({id:cfg for id,(_,cfg) in materials.items()})+
        ';\n'+(HERE/'home.js').read_text()+'\nlet homePortraitIndex = 0;')
    src=prior.replace(src,"${unit ? art(unit,true,'home-character') : ''}","${unit ? placedHomeArt(unit) : ''}")
    src=prior.replace(src,"  const scene = main.querySelector('.home-stage');",
                      "  const scene = main.querySelector('.home-stage');\n  observeHomePortrait(scene,unit);")
    src=prior.replace(src,'function go(target) {','function go(target) {\n  homePortraitObserver?.disconnect();')
    index.write_text(src)
    worker=target/'sw.js'
    ws=worker.read_text().replace('0.1.142-test','0.1.143-test').replace('v0142-task142','v0143-task143')
    names=[cfg['src'] for _,cfg in materials.values()]
    worker.write_text(prior.replace(ws,'const assets = [','const assets = [\n  '+', '.join(map(repr,names))+','))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for arg in ('archive','output'):
        parser.add_argument(arg,type=Path)
    args=parser.parse_args()
    build(args.archive,args.output)
