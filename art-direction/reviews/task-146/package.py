"""Archive the isolated TASK-145-05 build and verify its exact bytes."""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import sys

site, output = map(Path, sys.argv[1:])
files = sorted(p for p in (site/'trial-137').rglob('*') if p.is_file())
assert files
archive = output/'astral-code-0.1.145-test.zip'
rows = {}
with ZipFile(archive, 'x') as z:
    for file in files:
        name = file.relative_to(site).as_posix()
        contents = file.read_bytes()
        rows[name] = sha256(contents).hexdigest()
        info = ZipInfo(name, (2026, 12, 3, 0, 0, 0))
        info.compress_type = ZIP_DEFLATED
        info.external_attr = 0o100644 << 16
        z.writestr(info, contents)
with ZipFile(archive) as z:
    assert z.namelist() == list(rows)
    for name,digest in rows.items():
        assert sha256(z.read(name)).hexdigest() == digest
(output/'SHA256SUMS.txt').write_text(''.join(f'{digest}  {name}\n' for name,digest in rows.items()))
(output/'ZIP_SHA256.txt').write_text(f'{sha256(archive.read_bytes()).hexdigest()}  {archive.name}\n')
print(len(rows),archive.stat().st_size)
