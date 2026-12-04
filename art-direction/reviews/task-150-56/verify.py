from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import sys
import stat

SHA={
    '39':'778e9b2c21cb1218e65406df2c51ea3996eec02cddd0c1cae0f0e666ec5ecf21',
    '47':'34095ce11e4b86cdd8d260be698db061f311d42997835502131a64504fed263c',
    '52':'24bfec35f6943ffd822e22234730ff1617706cb6ccc5aca929abfba6cdcced73',
}
def digest(x):
    return sha256(x).hexdigest()
def main():
    maps={}
    for n,root,site in zip(SHA,sys.argv[1::2],sys.argv[2::2],strict=True):
        root,site=Path(root),Path(site)
        archive=root/f'astral-code-task-150-{n}-trial.zip'
        assert digest(archive.read_bytes())==SHA[n]
        manifest=dict(line.split('  ',1)[::-1] for line in (root/'SHA256SUMS.txt').read_text().splitlines())
        with ZipFile(archive) as z:
            assert len(z.infolist())==len(manifest)==296
            assert len(set(z.namelist()))==296
            for f in z.infolist():
                p=Path(f.filename)
                assert not p.is_absolute() and '..' not in p.parts and '\\' not in f.filename
                assert not f.flag_bits&1 and stat.S_IFMT(f.external_attr>>16) in (0,stat.S_IFREG)
            observed={name:digest(z.read(name)) for name in z.namelist()}
        assert observed==manifest=={p.relative_to(site).as_posix():digest(p.read_bytes())
                                    for p in site.rglob('*') if p.is_file()}
        maps[n]=observed
        print(n,SHA[n],len(manifest),'ZIP + manifest + served bytes match')
    assert {p for p,h in maps['47'].items() if maps['52'][p]!=h}=={'trial-137/sw.js','trial-137/index.html'}
    print('47 vs 52 exactly 2 changed files, 294 match')
if __name__=='__main__':
    main()
