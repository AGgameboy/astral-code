"""Check each original ZIP, its manifest and the served copy byte for byte."""
import argparse
from hashlib import sha256
from pathlib import Path, PurePosixPath
import stat
from zipfile import ZipFile

AUTHORITY = (
    '778e9b2c21cb1218e65406df2c51ea3996eec02cddd0c1cae0f0e666ec5ecf21',
    '34095ce11e4b86cdd8d260be698db061f311d42997835502131a64504fed263c',
)


def digest(data):
    return sha256(data).hexdigest()


def verify(archive_path, manifest_path, site, authority):
    assert digest(archive_path.read_bytes()) == authority
    expected = dict(line.split('  ', 1)[::-1] for line in manifest_path.read_text().splitlines())
    with ZipFile(archive_path) as archive:
        entries = archive.infolist()
        assert len(entries) == len(expected) == 296
        for entry in entries:
            name = PurePosixPath(entry.filename)
            assert not name.is_absolute() and '..' not in name.parts and '\\' not in entry.filename
            assert not entry.flag_bits & 1 and stat.S_IFMT(entry.external_attr >> 16) in (0, stat.S_IFREG)
        assert len({entry.filename for entry in entries}) == 296
        observed = {entry.filename:digest(archive.read(entry)) for entry in entries}
    observed_site = {path.relative_to(site).as_posix(): digest(path.read_bytes())
                     for path in site.rglob('*') if path.is_file()}
    assert observed == expected == observed_site
    print(authority, archive_path.name, '296 verified (ZIP, manifest and served files)')
    return observed


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('inputs', type=Path, nargs=6, metavar='PATH')
    args = parser.parse_args().inputs
    fixed = verify(*args[:3], AUTHORITY[0])
    trial = verify(*args[3:], AUTHORITY[1])
    assert fixed.keys() == trial.keys()
    changed = {path for path in fixed if fixed[path] != trial[path]}
    assert changed == {'trial-137/index.html', 'trial-137/sw.js'}
    print('Changed', ', '.join(sorted(changed)), 'and 294 identical')


if __name__ == '__main__':
    main()
