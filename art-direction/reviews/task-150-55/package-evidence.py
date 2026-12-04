"""Make independently verifiable, bounded-size capture archives."""
import argparse
import gzip
from hashlib import sha256
from pathlib import Path
import shutil
from zipfile import ZipFile, ZIP_STORED


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('runs',type=Path)
    parser.add_argument('out',type=Path)
    a=parser.parse_args()
    raw=a.out/'raw'
    captures=a.out/'captures'
    raw.mkdir(parents=True,exist_ok=True)
    captures.mkdir(parents=True,exist_ok=True)
    checks=[]
    for run in sorted(a.runs.iterdir()):
        if not run.is_dir():
            continue
        records=run/'cases.jsonl'
        if not records.is_file():
            continue
        with records.open('rb') as stream,gzip.open(raw/f'{run.name}.jsonl.gz','wb') as target:
            shutil.copyfileobj(stream,target)
        archive=captures/f'{run.name}.zip'
        photos=sorted(run.glob('*.jpg'))
        assert photos,run.name
        with ZipFile(archive,'w',ZIP_STORED) as z:
            for filename in photos:
                z.write(filename,filename.name)
        with ZipFile(archive) as z:
            assert z.testzip() is None
            assert len(z.infolist())==len(photos)
            for file in photos:
                assert z.read(file.name)==file.read_bytes()
        checks.append((sha256(archive.read_bytes()).hexdigest(),archive.name))
        print(run.name,len(photos),'captures verified')
    assert len(checks)==12
    (captures/'SHA256SUMS.txt').write_text(''.join(f'{digest}  {name}\n' for digest,name in checks))


if __name__=='__main__':
    main()
