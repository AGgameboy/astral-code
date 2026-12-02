"""Assemble a local, deterministic distribution ZIP and inventory."""
import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'task-137'))
from build import build, ROOT, SCOPE

ENTRY=('index.html','trial.js','sw.js','ui.css','audio.js','save-store.js','roster-expansion.js',
       'raid-assets.js','portrait-motion.js','battle-effects.js','manifest.json','icon-192.png','icon-512.png')
ART=re.compile(r'art/(?:(enemies|evolution|featured|panels|raids|units)/[a-z0-9-]+|[0-5])\.webp')


def versioned(target, revision):
    token=f'0.1.{revision}-test'
    for name in ('index.html','sw.js'):
        path=target/name
        src=path.read_text().replace('0.1.132-test',token).replace('astral-137-v0132-test',f'astral-137-v0{revision}-test')
        src=src.replace('trial.js',f'trial.js?v={token}')
        if name=='sw.js':
            # An older controller must not reopen a deleted cache while an update takes control.
            src=src.replace('(await caches.open(cacheName)).match(shell)','caches.match(shell,{cacheName})')
            src=src.replace('const cache = await caches.open(cacheName);\n      return (await cache.match(request))',
                            'return (await caches.match(request,{cacheName}))')
        if name=='index.html':
            src=src.replace('sw.js?v=${VERSION}${workerQuery}',
                            "sw.js${workerQuery ? '?'+workerQuery.slice(1) : ''}")
            styles=(HERE/'trial-ui.css').read_text()
            src=src.replace('</head>',f'<style>{styles}</style></head>')
            src=src.replace('<h2>クエスト</h2><div class="quest-tabs">',
                '<h2>クエスト</h2>${trialQuestStatus()}<div class="quest-tabs">')
        path.write_text(src)
    script=target/'trial.js'
    src=script.read_text()
    src=src.replace('<p>初回受領または割引利用で1体に固定</p>',
                    "<p>${t.fixed?'支援対象は固定済み':'初回受領または割引利用で1体に固定'}</p>")
    src=src.replace("<p>日次 ${t.dailyWins}/2勝 · 累積 ${t.wins}勝</p>", """<p>日次 ${t.dailyWins}/2勝 · 累積 ${t.wins}勝</p>
    ${t.target!==null && (S.levels[t.target]??1)>=50?'<p>初回支援 Lv50到達</p>':''}
    ${Object.keys(t.received).length?'<p>受領済み '+Object.keys(t.received).length+'件</p>':''}""")
    src += """
function trialQuestStatus() {
  const t=trialNow(), cost=trialPrice[questMode];
  return `<p class="trial-quest-status">スタミナ ${t.energy}/${trialCapacity(t.rank)} · 消費 ${cost}
    ${t.pending?' · 未決着の出撃あり':t.energy<cost?' · 残量不足':''}</p>`;
}
"""
    script.write_text(src)


def candidates(output, archive, revision=138):
    with TemporaryDirectory() as temp:
        target=build(Path(temp))
        versioned(target,revision)
        art=subprocess.check_output(['git','ls-files','art'],cwd=ROOT,text=True).splitlines()
        art=[name for name in art if name!='art/.gitkeep']
        if not art or not all(ART.fullmatch(f) for f in art):
            raise ValueError('Unexpected path in tracked game art')
        files=[]
        with ZipFile(archive,'x') as zipfile:
            for name in sorted([*ENTRY,*art]):
                raw=(target/name).read_bytes()
                info=ZipInfo(f'{SCOPE}/{name}',(2026,12,2,0,0,0))
                info.compress_type=ZIP_DEFLATED
                info.external_attr=0o100644<<16
                zipfile.writestr(info,raw)
                files.append(dict(path=info.filename,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
        with ZipFile(archive) as zipfile:
            assert zipfile.namelist()==[row['path'] for row in files]
            for row in files:
                data=zipfile.read(row['path'])
                assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    meta=dict(revision=revision,files=len(files),bytes=sum(row['bytes'] for row in files),
              archiveBytes=archive.stat().st_size,content=files)
    digest=hashlib.sha256()
    with archive.open('rb') as file:
        for block in iter(lambda:file.read(1024*1024),b''):
            digest.update(block)
    meta['archiveSha256']=digest.hexdigest()
    output.write_text(json.dumps(meta,indent=2)+'\n')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('archive',type=Path)
    p.add_argument('--inventory',type=Path,default=HERE/'package.json')
    args=p.parse_args()
    candidates(args.inventory,args.archive)
