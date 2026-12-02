"""Build the local TASK-142 candidate, with no edits to the published game."""
import argparse
import importlib.util
import re
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
REF = HERE.parent.parent / 'ui' / 'task-142'
spec = importlib.util.spec_from_file_location('task141', HERE.parent/'task-141'/'build.py')
task141 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(task141)
replace = task141.replace


def section(src, start, end, new):
    i = src.index(start)
    j = src.index(end,i)
    return src[:i] + new + src[j:]


def build(archive, output):
    task141.build(archive,output)
    target=output/'trial-137'
    for file in ('frame.svg','icons.svg'):
        shutil.copyfile(REF/file,target/file)
    index=target/'index.html'
    src=index.read_text()
    src=replace(src,'</head>','<style>'+(HERE/'ui.css').read_text()+'</style></head>')
    src=section(src,'const navEmblems =','const profileNameKey',"""function navEmblem(key) {
  const id = {units:'catalog',gacha:'summon',stage:'quest',missions:'mission'}[key] ?? key;
  return `<svg viewBox="0 0 64 64" aria-hidden="true"><use href="icons.svg#${id}"/></svg>`;
}
"""+(HERE/'selection.js').read_text()+'\n')
    src=replace(src,'<dialog id="battle-menu"', '''<dialog id="choice-dialog" aria-labelledby="choice-title">
  <h2 id="choice-title"></h2><div id="choice-list" class="choice-list"></div>
  <button onclick="$('choice-dialog').close()">戻る</button>
</dialog><dialog id="battle-menu"''')
    src=replace(src,'showGameSettings(false)">⚙',"""showGameSettings(false)">${navEmblem('settings')}""")
    src=section(src,'      <label>テスト用プレイヤー<select','      <p class="small">補充', '''      <div class="choice-list developer-players" aria-label="テスト用プレイヤー">
        <button type="button" data-test-player="0" onclick="selectPlayer('0')">プレイヤー1</button>
        <button type="button" data-test-player="1" onclick="selectPlayer('1')">プレイヤー2</button>
      </div>
''')
    src=replace(src,"  $('test-player-picker').value = String(player);",'''  for (const button of document.querySelectorAll('[data-test-player]')) {
    button.setAttribute('aria-pressed',Number(button.dataset.testPlayer)===player);
  }''')
    # Preserve stage-list context across real battle results and other navigation.
    src=replace(src,'function go(target) {','function go(target) {\n  rememberQuestScroll();')
    src=replace(src,'function openGather(element) {','function openGather(element) {\n  questLayer = \'detail\';')
    src=replace(src,"function selectGatherElement(element) {","function selectGatherElement(element) {\n  rememberQuestScroll();")
    src=replace(src,'function renderQuests() {','''function renderQuests() {
  if (questLayer !== 'detail') {
    main.innerHTML = questMenuContent();
    restoreQuestScroll();
    return;
  }''')
    src=section(src,'<div class="quest-tabs">','    ${evolutionTargets()}', '''<div class="quest-tabs">
    <button onclick="questMenu('categories')">カテゴリへ戻る</button>
    ${mode === 'gather' ? '' : `<button onclick="questMenu('groups')">${{normal:'章',raid:'降臨ボス',event:'イベント'}[mode]}へ戻る</button>`}
    </div>${mode === 'gather' ? `<div class="quest-section"><b>素材採取</b></div>${renderGatherQuests()}` : `
''')
    src=section(src,"    ${mode === 'raid' ? `<label class=", '      <details class="evolution-stock">', '''    <h3>${mode==='normal' ? normalChapters[chapter].title : mode==='raid'
      ? [raidQuests[0],...trialRaidBosses][selectedRaidBoss].title : eventGroups[eventGroup].title}</h3>
    ${mode === 'event' ? `
''')
    src=replace(src,"  const list = main.querySelector('.quest-list');\n  if (groups)", """  const list = main.querySelector('.quest-list');
  if (questMenuScroll.has(questScrollKey())) restoreQuestScroll();
  else if (groups)""")
    src=replace(src,"  questMode = mode;\n  selectedEventGroup = null;\n  selectedNormalChapter = null;",
                """  questMode = mode;
  questLayer = 'detail';
  if (mode==='normal') selectedNormalChapter=normalChapterIndex(n);
  if (mode==='event') selectedEventGroup=eventGroupIndex(n);""")
    src=section(src,'function selectRaidBoss(index)', 'function start(n, mode','')
    src=replace(src,'function start(n, mode = questMode) {return trialStart(n,mode);}',
                'function start(n, mode = questMode) {rememberQuestScroll();return trialStart(n,mode);}')
    src=section(src,'    <label>進化属性印 <select','    <details class="evolution-stock">', '''    ${choiceButton('evolutionElement','進化属性印',E[evolutionTarget.element])}
    ${choiceButton('evolutionSpecies','進化種族印',evolutionSpecies[evolutionTarget.species])}
''')
    src=section(src,"      ${growing ? '' : `<label>所持","      <label>順序 <select data-unit-filter",'''      ${growing?'':choiceButton('owned','所持',({all:'すべて',owned:'所持',unowned:'未所持'})[filters.owned])}
      ${choiceButton('element','属性',E[filters.element]??'すべて')}
      ${choiceButton('species','種族',filters.species==='all'||!filters.species?'すべて':filters.species)}
''')
    src=replace(src,"    (filters.element === 'all' || unit.e === Number(filters.element)));",
                """    (filters.element === 'all' || unit.e === Number(filters.element)) &&
    (!filters.species || filters.species === 'all' || speciesLabel(unit)===filters.species));""")
    src=section(src,'      <label>交換するユニット <select','    </form>', '''      ${choiceButton('exchange','交換するユニット',units[exchangeChoice]?.n??'選択してください')}
      <button type="submit" ${exchangeChoice===null || points < summonExchangeCost || S.summon ? 'disabled' : ''}>交換内容を確認</button>
''')
    src=replace(src,'exchangeSummonUnit(Number(this.elements.target.value))','exchangeSummonUnit(exchangeChoice)')
    src=replace(src,"${summonExchangePanel()}</section>","""<button onclick="go('exchange')">召喚Pt交換</button></section>""")
    src=replace(src,"  if (screen === 'shop') renderShop();", """  if (screen === 'shop') renderShop();
  if (screen === 'exchange') main.innerHTML = `<h2>召喚Pt交換</h2>${summonExchangePanel()}
    <button onclick="go('shop')">ショップへ戻る</button>`;""")
    src=replace(src,"screen !== 'shop' || S.summon","screen !== 'exchange' || S.summon")
    src=replace(src,'value=>{exchangeChoice=value;renderShop()}','value=>{exchangeChoice=value;render()}')
    index.write_text(src.replace('0.1.141-test','0.1.142-test'))
    trial=target/'trial.js'
    js=trial.read_text()
    js=section(js,'    <label>支援対象 <select','    ${options.map', '''    ${choiceButton('support','支援対象',units[t.target]?.n??'選択してください',t.fixed)}
    <p>${t.fixed?'支援対象は固定済み':'初回受領または割引利用で1体に固定'}</p>
    ${choiceButton('ore','達成・日次の属性',E[missionOre])}
''')
    trial.write_text(replace(js,"Number($('trial-ore').value)",'missionOre'))
    worker=target/'sw.js'
    ws=worker.read_text().replace('0.1.141-test','0.1.142-test').replace('v0141-task141','v0142-task142')
    worker.write_text(replace(ws,'const assets = [',"const assets = [\n  'frame.svg', 'icons.svg',"))
    assert len(re.findall(r'<select\b',index.read_text()+trial.read_text()))==2


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('archive',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    build(args.archive,args.output)
