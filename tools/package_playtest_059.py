"""Package the TASK-059 candidate without changing the shared game source."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import subprocess
import tarfile

ROOT = Path(__file__).resolve().parents[1]
BASE = 'f0e9cf2b7d0a8308572b7e3a846c5b5459f17178'
RUNTIME = ['index.html','ui.css','sw.js','audio.js','battle-effects.js','portrait-motion.js',
           'roster-expansion.js','save-store.js','raid-assets.js','manifest.json',
           'icon-192.png','icon-512.png']
COPY_SCRIPT = """
async function import057sSave() {
  if (screen !== 'home' || testMode) return;
  const status = $('preview-import-status');
  const legacyKey = player ? 'astral057sSave.player2' : 'astral057sSave';
  const key = activeSaveKey();
  const epoch = loadEpoch;
  status.textContent = '旧試遊セーブを確認しています…';
  await withSaveLock(async () => {
    if (epoch !== loadEpoch || await saveStore.read(key) || localStorage.getItem(key) !== null) {
      status.textContent = 'この試遊セーブ枠には既にデータがあります。';
      return;
    }
    const payload = await new Promise((resolve,reject) => {
      const opening = indexedDB.open('astral-preview057s-saves');
      opening.onupgradeneeded = () => opening.transaction.abort();
      opening.onblocked = () => reject(Error('旧データベースを読み込めません'));
      opening.onerror = () => {
        if (opening.error?.name === 'AbortError') resolve(null);
        else reject(opening.error);
      };
      opening.onsuccess = () => {
        const db = opening.result;
        if (!db.objectStoreNames.contains('slots')) {
          db.close();
          return resolve(null);
        }
        const request = db.transaction('slots','readonly').objectStore('slots').get(legacyKey);
        request.onsuccess = () => { db.close(); resolve(request.result?.payload ?? null); };
        request.onerror = () => { db.close(); reject(request.error); };
      };
    }) ?? localStorage.getItem(legacyKey);
    if (!payload) {
      status.textContent = '選択中のプレイヤーに旧試遊セーブがありません。';
      return;
    }
    const parsed = JSON.parse(payload);
    if (!parsed || !Number.isFinite(parsed.gem) || !Array.isArray(parsed.party) ||
        !parsed.owned || typeof parsed.owned !== 'object') {
      status.textContent = '旧試遊セーブを確認できませんでした。';
      return;
    }
    if (epoch !== loadEpoch || screen !== 'home' || testMode || activeSaveKey() !== key) return;
    if (!await commitSave(normalizeSave(parsed))) return;
    render();
    status.textContent = '旧試遊セーブをこの試遊版にコピーしました。';
  },'旧試遊セーブの引継ぎ');
  if (status.textContent === '旧試遊セーブを確認しています…') {
    status.textContent = '引継ぎを完了できませんでした。';
  }
}
"""


def source_files():
    tracked = subprocess.check_output(['git','ls-tree','-r','--name-only',BASE,'art'],cwd=ROOT,text=True).splitlines()
    selected = RUNTIME+[name for name in tracked if Path(name).suffix in ('.webp','.png','.jpg','.jpeg','.svg')]
    assert len(selected)==284
    return selected


def package(directory):
    selected=source_files()
    archive=subprocess.check_output(['git','archive',BASE,*selected],cwd=ROOT)
    directory.mkdir(parents=True,exist_ok=False)
    with tarfile.open(fileobj=BytesIO(archive)) as contents:
        assert {entry.name for entry in contents if entry.isfile()}==set(selected)
        contents.extractall(directory,filter='data')
    substitutions={
        'index.html': {name:'astral058'+name[len('astral'):] for name in
                       ('astralSave','astralPlayer','astralRaidDelivery','astralReduceEffects','astral-summon')},
        'audio.js':{"key: 'astral-code'":"key: 'astral-code-preview058'"},
        'save-store.js':{'astral-saves':'astral-preview058-saves'},
        'sw.js':{'astral-v':'astral-preview058-v'},
    }
    for name, changes in substitutions.items():
        path=directory/name
        data=path.read_text()
        for old,new in changes.items():
            assert old in data
            data=data.replace(old,new)
        if name=='index.html':
            data=data.replace('  <button id="close-settings"', '''  <fieldset id="preview-import" hidden>
    <legend>試遊セーブの引継ぎ</legend>
    <button type="button" onclick="import057sSave()">057Sからコピー</button>
    <output id="preview-import-status" role="status"></output>
  </fieldset>
  <button id="close-settings"''')
            data=data.replace("  $('developer-settings').hidden = inBattle;",
                              "  $('preview-import').hidden = inBattle || testMode;\n  $('developer-settings').hidden = inBattle;")
            assert 'preview-import' in data and "hidden = inBattle || testMode" in data
            data=data.replace('</script></body></html>',COPY_SCRIPT+'</script></body></html>')
        path.write_text(data)
    return {name:sha256((directory/name).read_bytes()).hexdigest() for name in selected}


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('directory',type=Path)
    parser.add_argument('--manifest',type=Path)
    args=parser.parse_args()
    hashes=package(args.directory)
    if args.manifest:
        args.manifest.write_text(json.dumps({'source':BASE,'files':hashes},indent=2)+'\n')
    print('Prepared',len(hashes),'runtime files')
