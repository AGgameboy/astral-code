"""Build the local TASK-141 candidate using the verified TASK-138 archive."""
import argparse
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('task140', HERE.parent / 'task-140' / 'build.py')
task140 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(task140)
replace = task140.replace


def build(archive, output):
    task140.build(archive, output)
    target = output / 'trial-137'
    index = target / 'index.html'
    src = index.read_text()
    src = replace(src, '</head>', '<style>' + (HERE/'ui.css').read_text() + '</style></head>')
    src = replace(src, "const VERSION = '0.1.138-test';", "const VERSION = '0.1.141-test';")
    src = replace(src, 'const homeDestinations = [', (HERE/'ui.js').read_text()+'\nconst homeDestinations = [')
    start = src.index('const homeDestinations = [')
    end = src.index('];',start)+2
    src = src[:start] + """const homeDestinations = [
  { key:'home', label:'ホーム' }, { key:'growth', label:'強化' },
  { key:'gacha', label:'召喚' }, { key:'units', label:'図鑑' }, { key:'shop', label:'ショップ' },
];""" + src[end:]
    start = src.index('<div class="home-progress">')
    end = src.index('<div class="home-metrics">',start)
    src = src[:start] + '<strong id="home-player-name" class="home-player-name"></strong>\n    ' + src[end:]
    src = replace(src, "showGameSettings(false)\">⚙</button>`;\n    return;",
                  "showGameSettings(false)\">⚙</button>`;\n    $('home-player-name').textContent = profileName();\n    return;")
    start = src.index('      ${unit ? `<div class="home-name"')
    end = src.index('    <nav class="home-menu"',start)
    src = src[:start] + '''      ${unit ? `<div class="home-position" aria-label="${unit.n}・${party.length}人中${homePortraitIndex+1}人目">${party.map((_,index) =>
        `<i class="${index === homePortraitIndex ? 'current' : ''}" aria-hidden="true"></i>`).join('')}</div>` : ''}
    </div>
    <div class="home-actions">
      <button class="temple-button" onclick="go('stage')">${navEmblem('stage')}<strong>クエスト</strong></button>
      <button class="temple-button" onclick="go('trial-missions')">${navEmblem('missions')}<strong>ミッション</strong><small>初回支援</small></button>
      <button class="temple-button" onclick="go('party')">${navEmblem('party')}<strong>編成</strong></button>
    </div>
''' + src[end:]
    src = replace(src, '({key,label,symbol})', '({key,label})')
    src = replace(src, '<span aria-hidden="true">${symbol}</span>', '${navEmblem(key)}')
    src = replace(src, '<div id="developer-tools" hidden>', '''<div id="developer-tools" hidden>
      <label>テスト用プレイヤー<select id="test-player-picker" onchange="selectPlayer(this.value)">
        <option value="0">プレイヤー1</option><option value="1">プレイヤー2</option>
      </select></label>''')
    src = replace(src, '  updateDeveloperSettings();\n  dialog.showModal();',
                  """  $('profile-editor').hidden = inBattle;
  updateDeveloperSettings();
  dialog.showModal();""")
    src = replace(src, "  $('developer-status').textContent = '';",
                  """  $('developer-status').textContent = '';
  $('test-player-picker').value = String(player);
  $('profile-name-input').value = profileName();
  $('profile-name-status').textContent = '';""")
    src = replace(src, '  syncSave();\n}\nfunction refillTestFunds', '  syncSave();\n  updateDeveloperSettings();\n}\nfunction refillTestFunds')
    src = replace(src, '  <button id="close-settings"', '''  <form id="profile-editor" onsubmit="event.preventDefault(); saveProfileName()">
    <label>プレイヤー名 <input id="profile-name-input" maxlength="32" autocomplete="off"></label>
    <button type="submit">名前を保存</button><p id="profile-name-status" role="status"></p>
  </form>
  <button id="close-settings"''')
    src = replace(src, "screen !== 'gacha' || S.summon", "screen !== 'shop' || S.summon")
    src = replace(src, '</div>${summonExchangePanel()}`;', '</div>`;\n  if (screen === \'shop\') renderShop();')
    src = replace(src, '<p>天井まで ${100-S.pity} 回</p>', '''<label class="summon-progress">天井まで ${100-S.pity} 回
    <progress value="${S.pity}" max="100"></progress></label>''')
    src = replace(src, '<div class="line">${S.summon ?', '<div class="line summon-actions">${S.summon ?')
    src = replace(src, '種族シナジー（試験） ${groups.join(\' / \') || \'対象なし\'}<br>同種族2体 +5%・3体 +10%・4体 +15%・5体 +20%（通常攻撃のみ）</p>',
                  """種族シナジー（試験） ${groups.join(' / ') || '対象なし'}</p>
    <details class="party-synergy-details"><summary>種族シナジーの詳細</summary>
      <p>同種族2体 +5%・3体 +10%・4体 +15%・5体 +20%（通常攻撃のみ）</p></details>""")
    index.write_text(src.replace('0.1.138-test', '0.1.141-test'))
    worker = target / 'sw.js'
    worker.write_text(worker.read_text().replace('0.1.138-test','0.1.141-test')
                      .replace('astral-137-v0138-task140-local','astral-137-v0141-task141-local'))


if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('archive',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    build(args.archive,args.output)
