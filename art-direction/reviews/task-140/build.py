"""Apply the approved UI to a verified TASK-138 ZIP on localhost."""
import argparse
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
BASELINE_SHA = '1565cfc0fadce2cfa07c4509e209fbd3d82ece02e77a837c0558d02f04f49a55'


def replace(source, before, after):
    if source.count(before) != 1:
        raise ValueError(f'Expected one match for {before[:100]}')
    return source.replace(before, after, 1)


def build(archive, output):
    if sha256(archive.read_bytes()).hexdigest() != BASELINE_SHA:
        raise ValueError('TASK-138 archive hash mismatch')
    output.mkdir(exist_ok=False, parents=True)
    with ZipFile(archive) as zipfile:
        zipfile.extractall(output)
    target = output / 'trial-137'
    index = target / 'index.html'
    source = index.read_text()
    source = replace(source, '</head>', '<style>' + (HERE/'approved-ui.css').read_text() + '</style></head>')
    source = replace(source, '    <b class="brand">ASTRAL <span>CODE</span></b>\n', '')
    source = replace(source, "$('head').textContent = 'ASTRAL CODE';", "$('head').textContent = '';")
    source = replace(source, '<section class="home-scene" aria-labelledby="home-title">\n    <div class="home-title">\n      <h1 id="home-title">ASTRAL CODE</h1>\n      <span>Ver.${VERSION}</span>\n    </div>', '<section class="home-scene" aria-label="ホーム">')
    source = replace(source, '    <div class="wallet">${testBadge}${wallet}</div>', '''    <div class="home-metrics">
      <div><strong>RANK ${t.rank}</strong>
        <label>EXP ${t.rank === 50 ? 'MAX' : t.xp + ' / ' + nextXp}
          <progress value="${t.rank === 50 ? nextXp : t.xp}" max="${nextXp}"></progress>
        </label></div>
      <div><div class="home-assets">${testBadge}${wallet}</div>
        <label>スタミナ ${t.energy} / ${capacity}<progress value="${t.energy}" max="${capacity}"></progress></label>
      </div>
    </div>''')
    source = replace(source, "  if (screen === 'home') {\n    $('head')", "  if (screen === 'home') {\n    const t = trialNow(), nextXp = 100 + 20 * (t.rank - 1), capacity = trialCapacity(t.rank);\n    $('head')")
    source = replace(source, "${trialSummary()}<button", """<button onclick="go('trial-missions')">ミッション・初回支援</button><button""")
    source = replace(source, 'function unitCard(unit, action) {\n', '''function tileContents(unit) {
  return `${art(unit)}<span class="tile-stats">★${unit.r}${S.owned[unit.id] ? ' · Lv' + (S.levels[unit.id] || 1) : ' · 未所持'}</span>`;
}
function unitCard(unit, action) {
  if (action === 'equip' || action === 'detail') {
    const hold = action === 'equip' || screen === 'growth';
    return `<button class="unit unit-tile rarity-card rarity-${unit.r}" ${hold ? `data-unit-info="${unit.id}"` : ''}
      aria-label="${unit.n} ${E[unit.e]}属性 ★${unit.r} ${S.owned[unit.id] ? 'Lv' + (S.levels[unit.id] || 1) : '未所持'}"
      style="--tile-edge:${C[unit.e]}" onclick="${action}(${unit.id})">${tileContents(unit)}</button>`;
  }
''')
    start = source.index('    return `<button class="rarity-card', source.index('function renderParty()'))
    end = source.index("  }).join('')}</div>", start)
    source = source[:start] + '''    return `<div class="formation-slot"><button class="unit-tile rarity-card ${unit ? `rarity-${unit.r}` : ''}"
      ${unit ? `data-unit-info="${unit.id}" style="--tile-edge:${C[unit.e]}"` : ''}
      aria-label="${label} ${unit?.n ?? '空き'}" aria-pressed="${partySlot === index}" onclick="selectPartySlot(${index})">
      ${unit ? tileContents(unit) : '<span>＋</span>'}</button><small>${label}</small></div>`;
''' + source[end:]
    start = source.index('    <p class="small">長押しでスキル')
    end = source.index('function selectPartySlot', start)
    source = source[:start] + '''    ${partySlot === null ? '' : `<div class="line party-actions"><b>${partyLabels[partySlot]}</b>
      ${[-1,1].filter(step => canMovePartySlot(partySlot,step)).map(step =>
        `<button onclick="movePartySlot(${step})">${step < 0 ? '左へ' : '右へ'}</button>`).join('')}
      ${partySlot > 0 && S.party[partySlot] != null ? '<button onclick="unequip()">外す</button>' : ''}</div>`}
    <div class="unit-filters"><b>ユニット一覧</b>
      <label>順序 <select aria-label="編成の順序" onchange="setPartySort(this.value)">${sortChoices(partySort)}</select></label></div>
    <p id="party-notice" role="status" hidden></p>
    <div class="cards scrolling character-list">${partyCandidates()}</div>`;
}
function canMovePartySlot(slot, step) {
  const other = slot + step;
  return (step === -1 || step === 1) && other >= 0 && other < partyLabels.length &&
    S.party[slot] != null && (slot !== 0 || S.party[other] != null);
}
function movePartySlot(step) {
  const slot = partySlot;
  if (slot === null) return;
  return withSaveLock(async () => {
    if (slot !== partySlot || !canMovePartySlot(slot,step)) return;
    const party = [...S.party], other = slot + step;
    [party[slot],party[other]] = [party[other],party[slot]];
    if (!await commitSave({...S,party})) return;
    partySlot = other;
    renderParty();
  },'編成');
}
''' + source[end:]
    source = replace(source, '  if (slot === null || !S.owned[id]) return;', '''  if (!S.owned[id] || S.party.includes(id)) return;
  if (slot === null) {
    const notice = $('party-notice');
    notice.hidden = false;
    notice.textContent = '先に編成枠を選択してください。';
    return;
  }''')
    source = replace(source, '    if (slot !== partySlot) return;\n    const party = [...S.party], previous = party.indexOf(id);\n    if (previous === 0 && party[slot] == null) return;\n    if (previous >= 0) party[previous] = party[slot];', '    if (slot !== partySlot || S.party.includes(id)) return;\n    const party = [...S.party];')
    source = replace(source, "level:'レベル',name:'名前'", "level:'レベル',name:'名前',element:'属性',species:'種族'")
    source = replace(source, "    name:(a,b)=>a.n.localeCompare(b.n,'ja'),", """    name:(a,b)=>a.n.localeCompare(b.n,'ja'),
    element:(a,b)=>a.e-b.e,
    species:(a,b)=>speciesLabel(a).localeCompare(speciesLabel(b),'ja'),""")
    source = replace(source, "(unit.id !== S.party[0] || S.party[partySlot] != null)),partySort)", "!S.party.includes(unit.id)),partySort)")
    source = replace(source, ".map(unit => unitCard(unit,'equip')).join('');", ".map(unit => unitCard(unit,'equip')).join('') || '<p>未編成の所持ユニットはいません。</p>';")
    source = replace(source, "${elementIcon(gatherElement)}<span><b>", "<span><b>")
    source = replace(source, "${enemyAffinityLabel(q.element)}", "${enemyAffinityLabel(q.element,false)}")
    source = replace(source, "function enemyAffinityLabel(element) {", "function enemyAffinityLabel(element, icon = true) {")
    source = replace(source, '${elementIcon(element)}<span>敵', "${icon ? elementIcon(element) : ''}<span>敵")
    source = replace(source, ' · 無料</small>', ' · 消費 ${trialPrice.gather}</small>')
    source = replace(source, 'function raidImageTag(quest, src) {', 'function raidImageTag(quest, src, icon = true) {')
    source = replace(source, 'class="raid-art-fallback">${elementIcon(quest.element)}', """class="raid-art-fallback">${icon ? elementIcon(quest.element) : ''}""")
    source = replace(source, 'return raidImageTag(quest,src);', 'return raidImageTag(quest,src,screen !== \'stage\');')
    source = replace(source, 'class="raid-placeholder">${elementIcon(quest.element)}', """class="raid-placeholder">${screen !== 'stage' ? elementIcon(quest.element) : ''}""")
    source = replace(source, '<section class="result-card ${win', '<section class="result-card final-result ${win')
    source = replace(source, '    ${win && battle.gather ? (battle.gatherRewardSaved', '    <div class="result-reward-area" tabindex="0" aria-label="戦闘結果と報酬">\n    ${win && battle.gather ? (battle.gatherRewardSaved')
    source = replace(source, "'<p>編成を見直して、もう一度挑戦できます。</p>'", "'<p>獲得報酬なし</p><p>編成を見直して、もう一度挑戦できます。</p>'")
    prefix, source = source.split("function renderBattleResult(", 1)
    source = replace(source, "  </section>\n  <div class=\"detail-actions result-actions\">", "    </div>\n  </section>\n  <div class=\"detail-actions result-actions final-actions\">")
    index.write_text(prefix + "function renderBattleResult(" + source)
    worker = target / 'sw.js'
    worker.write_text(replace(worker.read_text(), 'astral-137-v0138-test', 'astral-137-v0138-task140-local'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('archive', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    build(args.archive, args.output)
