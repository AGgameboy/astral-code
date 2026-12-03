"""Verify the fixed package and build a deterministic review ZIP in a new directory."""
import argparse
from hashlib import sha256
from pathlib import Path, PurePosixPath
import stat
import subprocess
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ORIGINAL_SHA256 = 'eabacb9853ec1dfc48f2ebd8481f6507fb0a6fb26f40931a27888c61b3d12e5a'
CHANGED = {'trial-137/index.html', 'trial-137/trial.js', 'trial-137/ui.css'}
HERE = Path(__file__).resolve().parent


def build(original, manifest, output):
    expected = {name: digest for digest, name in
                (line.split(maxsplit=1) for line in manifest.read_text().splitlines())}
    assert sha256(original.read_bytes()).hexdigest() == ORIGINAL_SHA256, 'Unexpected original ZIP'
    with ZipFile(original) as archive:
        entries = archive.infolist()
        assert len(entries) == len(expected) == 296
        assert {entry.filename for entry in entries} == expected.keys()
        for entry in entries:
            name = entry.filename
            path = PurePosixPath(name)
            assert path.parts[0] == 'trial-137' and '..' not in path.parts and '\\' not in name, name
            assert not entry.is_dir() and not stat.S_ISLNK(entry.external_attr >> 16), name
            assert sha256(archive.read(entry)).hexdigest() == expected[name], name
        output.mkdir()
        site = output / 'site'
        archive.extractall(site)

    patch = HERE / 'trial.patch'
    subprocess.run(['git', 'apply', '--check', str(patch)], cwd=site, check=True)
    subprocess.run(['git', 'apply', str(patch)], cwd=site, check=True)
    package = output / 'astral-code-task-150-18-trial.zip'
    actual = {}
    with ZipFile(package, 'w') as archive:
        for name in sorted(expected):
            data = (site / name).read_bytes()
            actual[name] = sha256(data).hexdigest()
            info = ZipInfo(name)
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data, compress_type=ZIP_DEFLATED, compresslevel=6)
    assert {name for name in actual if actual[name] != expected[name]} == CHANGED
    (output / 'SHA256SUMS.txt').write_text(''.join(f'{digest}  {name}\n' for name, digest in actual.items()))
    (output / 'ZIP_SHA256.txt').write_text(f'{sha256(package.read_bytes()).hexdigest()}  {package.name}\n')
    print(f'{len(actual)} assets verified, {len(CHANGED)} review files changed')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('original', type=Path)
    parser.add_argument('manifest', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    build(args.original.resolve(), args.manifest.resolve(), args.output.resolve())
