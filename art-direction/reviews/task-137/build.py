"""Build and optionally serve an unpacked local-only TASK-137 trial."""
from argparse import ArgumentParser
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
SCOPE='trial-137'


def replace(source, before, after, expected=1):
    if source.count(before)!=expected:
        raise ValueError(f'Base source changed at {before!r}')
    return source.replace(before,after)


def build(output):
    target=output/SCOPE
    target.mkdir(parents=True,exist_ok=False)
    for name in ('art','roster-expansion.js','raid-assets.js','portrait-motion.js','battle-effects.js',
                 'ui.css','icon-192.png','icon-512.png','manifest.json'):
        (target/name).symlink_to(ROOT/name)
    (target/'trial.js').write_bytes((HERE/'trial.js').read_bytes())
    (target/'save-store.js').write_text((ROOT/'save-store.js').read_text().replace("'astral-saves'","'astral-137-saves'"))
    (target/'audio.js').write_text((ROOT/'audio.js').read_text().replace("CONFIG.key + '.audio'", "'astral137.audio'"))
    sw=(ROOT/'sw.js').read_text().replace('astral-v','astral-137-v')
    sw=replace(sw,"  'ui.css?v=", "  'trial.js',\n  'ui.css?v=")
    (target/'sw.js').write_text(sw)

    html=(ROOT/'index.html').read_text()
    for key in ('astralSave','astralPlayer','astralRaidDelivery','astralReduceEffects','astral-summon:'):
        html=html.replace(key,'astral137-'+key)
    patches=[
        ('function normalizeSave(state) {','function normalizeSave(state) {\n  if (state?.trial137 !== undefined) trialValid(state.trial137);'),
        ("if (screen === 'home') renderHome();","if (screen === 'home') renderHome();\n  if (screen === 'trial-missions') trialRenderMissions();"),
        ('<button class="home-catalog"','${trialSummary()}<button class="home-catalog"'.replace('\\','')),
        ('function upgradeCost(start, steps) {','function upgradeCost(start, steps, supported = false) {'),
        ('  return {gold, ore, dust};','''  if (supported) {
    const eligible=Array.from({length:steps},(_,i)=>start+i+1).filter(l=>l<=50);
    gold-=60*eligible.length;
    ore-=eligible.filter(l=>l>20).length;
    dust-=eligible.filter(l=>l>20).length;
  }
  return {gold, ore, dust};'''),
        ('  const cost = upgradeCost(level, steps);','''  const t=trialNow();
  const supported=unit.id===t.target && level<50;
  const cost = upgradeCost(level, steps, supported);'''),
        ('  return {cost,missing,level};','  return {cost,missing,level,supported};'),
        ('    const {cost,level} = status, element = units[id].e;','    const {cost,level,supported} = status, element = units[id].e;'),
        ("    if (!await commitSave(next)) return;\n    renderHeader();\n    detail(id);",
         "    if (supported) next.trial137={...trialNow(),fixed:true};\n    if (!await commitSave(next)) return;\n    renderHeader();\n    detail(id);"),
        ('function start(n, mode = questMode) {','function start(n, mode = questMode) {return trialStart(n,mode);}\nfunction trialEnterBattle(n, mode) {'),
        ('  B = {n, mode, waves, wave:0',
         '''  if (mode==='raid' && n===6 && trialSettings.get('valgas')==='candidate') {
    waves[waves.length-1]={...waves.at(-1),hp:49910,interval:3,cycle:3};
  }
  B = {n, mode, waves, wave:0'''),
        ('      battle.gatherRewardSaved = await commitSave(next);','      battle.gatherRewardSaved = await commitSave(trialSettle(next,battle,true));'),
        ('      if (await commitSave(next)) battle.savedDrops = drops;','      if (await commitSave(trialSettle(next,battle,true))) battle.savedDrops = drops;'),
        ('  renderBattle(effect);\n  const reduced = effectControl.checked || window.matchMedia',
         '''  if (!win) await withSaveLock(async()=>{
    if (B===battle) await commitSave(trialSettle(S,battle,false));
  },'挑戦終了');
  if (B!==battle) return;
  renderBattle(effect);
  const reduced = effectControl.checked || window.matchMedia'''),
        ("<script>\nconst E=", '<script src="trial.js"></script><script>\nconst E='),
    ]
    for before,after in patches:
        html=replace(html,before,after)
    (target/'index.html').write_text(html)
    return target


if __name__=='__main__':
    parser=ArgumentParser()
    parser.add_argument('output',type=Path)
    parser.add_argument('--port',type=int)
    args=parser.parse_args()
    print(build(args.output))
    if args.port:
        with ThreadingHTTPServer(('127.0.0.1',args.port),partial(
                SimpleHTTPRequestHandler,directory=args.output)) as server:
            server.serve_forever()
