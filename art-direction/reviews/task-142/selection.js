const elementEmblems = ['fire','water','wind','light','dark','neutral'];
function choiceButton(key, label, current, disabled = false) {
  return `<button class="choice-trigger" type="button" onclick="openChoice('${key}')" ${disabled?'disabled':''}>${label} · ${current}</button>`;
}
let missionOre = 0;
let exchangeChoice = null;
function openChoice(key) {
  const filters = unitFilters[screen];
  const elements = E.slice(0,6).map((label,i)=>[i,label,elementEmblems[i]]);
  const t = trialNow();
  const choices = {
    owned:()=>['所持',[['all','すべて'],['owned','所持'],['unowned','未所持']],filters.owned,value=>updateTileFilter('owned',value)],
    element:()=>['属性',[['all','すべて'],...elements],filters.element,value=>updateTileFilter('element',String(value))],
    species:()=>['種族',[['all','すべて'],...Array.from(new Set(units.map(speciesLabel)),name=>[name,name])],filters.species??'all',value=>updateTileFilter('species',value)],
    evolutionElement:()=>['進化属性印',elements,evolutionTarget.element,value=>{evolutionTarget.element=value; refreshQuestFilters()}],
    evolutionSpecies:()=>['進化種族印',evolutionSpecies.map((label,i)=>[i,label]),evolutionTarget.species,value=>{evolutionTarget.species=value; refreshQuestFilters()}],
    support:()=>['支援対象',units.filter(u=>S.owned[u.id]&&(S.levels[u.id]??1)<50).map(u=>[u.id,u.n]),t.target,trialSelect],
    ore:()=>['達成・日次の属性',elements,missionOre,value=>{missionOre=value;trialRenderMissions()}],
    exchange:()=>['交換するユニット',[...summonExchangeIds].map(summonExchangeTarget).filter(Boolean).map(u=>[u.id,u.n]),exchangeChoice,value=>{exchangeChoice=value;renderShop()}],
  };
  const [title,options,current,apply] = choices[key]();
  const dialog = $('choice-dialog');
  $('choice-title').textContent = title;
  const list = $('choice-list');
  list.replaceChildren();
  for (const [value,label,icon] of options) {
    const button=document.createElement('button');
    button.type='button';
    if (icon) button.innerHTML=navEmblem(icon);
    button.append(label);
    button.setAttribute('aria-pressed',String(value)===String(current));
    button.onclick=()=>{dialog.close();apply(value)};
    list.append(button);
  }
  if (!options.length) list.textContent='選択できる項目はありません。';
  dialog.showModal();
}
function updateTileFilter(key,value) {
  unitFilters[screen][key]=value;
  unitScroll=0;
  renderUnitList();
  main.querySelector('.scrolling').scrollTop=0;
  main.querySelector(`[onclick="openChoice('${key}')"]`)?.focus();
}
const questMenuScroll = new Map();
let questLayer = 'categories';
function questScrollKey() {
  if (questLayer==='categories') return questLayer;
  if (questLayer==='groups') return questLayer+':'+questMode;
  const group={normal:selectedNormalChapter,raid:selectedRaidBoss,event:selectedEventGroup,gather:gatherElement}[questMode];
  return `detail:${questMode}:${group}`;
}
function rememberQuestScroll() {
  if (screen!=='stage') return;
  const list=main.querySelector('.quest-list');
  if (list) questMenuScroll.set(questScrollKey(),list.scrollTop);
}
function restoreQuestScroll() {
  const list=main.querySelector('.quest-list');
  const value=questMenuScroll.get(questScrollKey());
  if (list && value!==undefined) list.scrollTop=value;
}
function refreshQuestFilters() {
  rememberQuestScroll();
  renderQuests();
  main.querySelector('.evolution-stock')?.setAttribute('open','');
}
function questMenu(layer, mode=questMode, index=null) {
  rememberQuestScroll();
  if (mode!==questMode) gameAudio.effect('switch');
  questMode=mode;
  questLayer=layer;
  if (index!==null) {
    if (mode==='normal') selectedNormalChapter=index;
    if (mode==='raid') selectedRaidBoss=index;
    if (mode==='event') selectedEventGroup=index;
  }
  renderQuests();
}
function questMenuContent() {
  if (questLayer==='categories') return `<h2>クエスト</h2><div class="quest-list scrolling choice-list">
    ${[['normal','ストーリー'],['raid','降臨'],['event','イベント'],['gather','素材採取']].map(([mode,label])=>
      `<button type="button" onclick="questMenu('${mode==='gather'?'detail':'groups'}','${mode}')">${navEmblem('stage')} ${label}
        ${mode==='raid'||mode==='event' ? '<small>通常 STAGE 5で解放</small>':''}</button>`).join('')}</div>`;
  const groups = questMode==='normal' ? normalChapters : questMode==='raid' ? [raidQuests[0],...trialRaidBosses] : eventGroups;
  const title = {normal:'章を選択',raid:'降臨ボスを選択',event:'イベントを選択'}[questMode];
  return `<h2>${title}</h2><button onclick="questMenu('categories')">カテゴリへ戻る</button>
    ${questMode==='event'?'<button onclick="questMenu(\'detail\',\'gather\')">素材採取へ</button>':''}
    <div class="quest-list scrolling choice-list">${groups.map(({title,end},i)=>{
      const first=(groups[i-1]?.end??0)+1;
      const unlocked=canStart(questMode==='raid'?i*raidQuests.length+1:first,questMode);
      const selected={normal:selectedNormalChapter,raid:selectedRaidBoss,event:selectedEventGroup}[questMode]===i;
      return `<button aria-pressed="${selected}" onclick="questMenu('detail',questMode,${i})"><b>${title}</b>
        <small>${end?`${first}–${end} · `:''}${unlocked?'解放済み':'未解放'}</small></button>`;
    }).join('')}</div>`;
}
