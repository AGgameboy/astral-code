from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
for version in (39,47,52,59,65,70,74,78):
    root=Path(f'inputs/art-direction/reviews/task-150-{version}')
    archive=root/f'astral-code-task-150-{version}-trial.zip'
    digest=sha256(archive.read_bytes()).hexdigest()
    assert digest==(root/'ZIP_SHA256.txt').read_text().split()[0],version
    manifest=dict(line.split('  ')[::-1] for line in (root/'SHA256SUMS.txt').read_text().splitlines())
    with ZipFile(archive) as bundle:
        assert len(bundle.namelist())==len(manifest)==296
        assert {name:sha256(bundle.read(name)).hexdigest() for name in bundle.namelist()}==manifest
    print(version,digest,296)
