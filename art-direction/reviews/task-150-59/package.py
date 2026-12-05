"""Package the verified local trial and produce an applyable patch."""
from difflib import unified_diff
from hashlib import sha256
from pathlib import Path
import sys
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

FIXED_SHA = '24bfec35f6943ffd822e22234730ff1617706cb6ccc5aca929abfba6cdcced73'
CHANGED = {'trial-137/index.html', 'trial-137/sw.js'}


def digest(data):
    return sha256(data).hexdigest()


def main(fixed, fixed_manifest, site, out):
    assert digest(fixed.read_bytes()) == FIXED_SHA
    expected = dict(line.split('  ', 1)[::-1] for line in fixed_manifest.read_text().splitlines())
    with ZipFile(fixed) as archive:
        assert len(archive.namelist()) == len(expected) == 296
        original = {name: archive.read(name) for name in expected}
    assert {name: digest(data) for name, data in original.items()} == expected
    compiled = {path.relative_to(site).as_posix(): path.read_bytes()
                for path in sorted(site.rglob('*')) if path.is_file()}
    assert set(original) == set(compiled)
    assert {name for name in compiled if original[name] != compiled[name]} == CHANGED
    out.mkdir(parents=True, exist_ok=True)
    target = out / 'astral-code-task-150-59-trial.zip'
    with ZipFile(target, 'w') as archive:
        for name, data in compiled.items():
            entry = ZipInfo(name, (2026, 12, 4, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, data, ZIP_DEFLATED, compresslevel=9)
    with ZipFile(target) as archive:
        assert len(archive.namelist()) == 296 and archive.testzip() is None
        assert {name: archive.read(name) for name in archive.namelist()} == compiled
    (out / 'ZIP_SHA256.txt').write_text(f'{digest(target.read_bytes())}  {target.name}\n')
    (out / 'SHA256SUMS.txt').write_text(''.join(f'{digest(data)}  {name}\n'
                                               for name, data in sorted(compiled.items())))
    (out / 'trial.patch').write_text(''.join(line for name in sorted(CHANGED) for line in unified_diff(
        original[name].decode().splitlines(keepends=True), compiled[name].decode().splitlines(keepends=True),
        'a/' + name, 'b/' + name)), encoding='utf-8')
    assert digest(fixed.read_bytes()) == FIXED_SHA
    print(f'Fixed ZIP {FIXED_SHA}; fixed and trial 296 files each; 294 unchanged.')


if __name__ == '__main__':
    main(*(Path(arg) for arg in sys.argv[1:]))
