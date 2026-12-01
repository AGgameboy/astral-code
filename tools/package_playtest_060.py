"""Build the isolated TASK-060 candidate from the TASK-059 dependency allowlist."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess

from package_playtest_059 import BASE, ROOT, package

RUNTIME_UPDATES = ('index.html', 'audio.js', 'battle-effects.js', 'sw.js')


def build(directory, revision, version="060"):
    assert version in ("060", "064", "068", "076", "079", "084")
    hashes = package(directory)
    candidate = {}
    for name in RUNTIME_UPDATES + (('ui.css',) if version != '060' else ()):
        text = subprocess.check_output(['git', 'show', f'{revision}:{name}'], cwd=ROOT, text=True)
        candidate[name] = text
    # Carry forward the reviewed save-copy UI and handler from the 058 package.
    index = (directory / 'index.html').read_text()
    fieldset = index[index.index('  <fieldset id="preview-import"'):index.index('  <button id="close-settings"')]
    handler = index[index.index('async function import057sSave()'):index.index('</script></body></html>')]
    candidate['index.html'] = candidate['index.html'].replace(
        '  <button id="close-settings"', fieldset + '  <button id="close-settings"').replace(
        "  $('developer-settings').hidden = inBattle;",
        "  $('preview-import').hidden = inBattle || testMode;\n  $('developer-settings').hidden = inBattle;").replace(
        '</script></body></html>', handler + '</script></body></html>')
    for name in ('index.html', 'audio.js', 'save-store.js', 'sw.js'):
        text = candidate.get(name, (directory / name).read_text())
        if name == 'index.html':
            for key in ('astralSave', 'astralPlayer', 'astralRaidDelivery', 'astralReduceEffects', 'astral-summon'):
                text = text.replace(key, 'astral'+version+key[len('astral'):])
        elif name == 'audio.js':
            text = text.replace("key: 'astral-code'", f"key: 'astral-code-preview{version}'")
        elif name == 'save-store.js':
            text = text.replace('astral-preview058-saves', f'astral-preview{version}-saves')
        else:
            text = text.replace('astral-v', f'astral-preview{version}-v')
        candidate[name] = text
    if version != '060':
        previous = {'064':'060', '068':'064', '076':'068', '079':'076', '084':'079'}[version]
        candidate['index.html'] = (candidate['index.html'].replace('import057sSave',f'import{previous}Save')
                                  .replace('057Sからコピー',f'{previous}からコピー')
                                  .replace('astral057sSave',f'astral{previous}Save')
                                  .replace('astral-preview057s-saves',f'astral-preview{previous}-saves'))
    if version == '084':
        candidate['index.html'] = candidate['index.html'].replace('079からコピー', '081からコピー')
    for name, text in candidate.items():
        path = directory / name
        path.write_text(text)
        hashes[name] = sha256(path.read_bytes()).hexdigest()
    if version in ('076', '079', '084'):
        for index in range(7):
            name = f'art/panels/{index}.webp'
            data = subprocess.check_output(['git', 'show', f'{revision}:{name}'], cwd=ROOT)
            (directory / name).write_bytes(data)
            hashes[name] = sha256(data).hexdigest()
    return {'asset_source': BASE, 'runtime_source': revision, 'files': hashes}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('directory', type=Path)
    parser.add_argument('revision')
    parser.add_argument('--version', choices=('060', '064', '068', '076', '079', '084'), default='060')
    parser.add_argument('--manifest', type=Path, required=True)
    args = parser.parse_args()
    revision = subprocess.check_output(
        ['git', 'rev-parse', '--verify', args.revision + '^{commit}'], cwd=ROOT, text=True).strip()
    args.manifest.write_text(json.dumps(build(args.directory, revision, args.version), indent=2) + '\n')
