/* Loaded only in the generated local TASK-137 trial. */
const trialSettings = new URLSearchParams(location.search);
const trialPrice = {normal:4,gather:5,event:5,raid:8};
const trialXp = {normal:20,gather:20,event:25,raid:40};
const trialMilestones = [10,30,75];
const trialAchievements = [20,40];
const trialSupportStages = Array.from({length:18}, (_, index)=>index+1);
const tenMinutes = 600000;
const trialCapacity = rank=>25+Math.floor((rank-1)/4);
const trialPeriod = time=>Math.floor((time+5*3600000)/86400000); // JST 04:00
function trialNew(now = Date.now()) {
  return {rank:1,xp:0,energy:25,refill:now,clock:now,period:trialPeriod(now),
    dailyWins:0,wins:0,received:{},target:null,fixed:false,pending:null};
}
function trialValid(t) {
  if (!isSaveObject(t) ||
      !['rank','xp','energy','refill','clock','period','dailyWins','wins'].every(k=>isSaveCount(t[k])) ||
      t.rank<1 || t.rank>50 || t.energy>trialCapacity(t.rank) ||
      t.xp >= 100+20*(t.rank-1) || t.rank===50&&t.xp!==0 ||
      t.refill>t.clock || t.period!==trialPeriod(t.clock) || !isSaveObject(t.received) ||
      !Object.values(t.received).every(v=>v===true) || typeof t.fixed!=='boolean' ||
      (t.target!==null && !isSaveUnit(t.target)) || t.fixed&&t.target===null ||
      (t.pending!==null && (!isSaveObject(t.pending) || typeof t.pending.id!=='string' ||
        !Object.hasOwn(trialPrice,t.pending.mode) || !isSaveCount(t.pending.stage) ||
        t.pending.stage<1))) throw new TypeError('Invalid TASK-137 trial save');
}
function trialNow(now = Date.now()) {
  const old=S.trial137 ?? trialNew(now);
  const clock=Math.max(old.clock,now);
  const period=trialPeriod(clock);
  const increments=Math.floor((clock-old.refill)/tenMinutes);
  const energy=Math.min(trialCapacity(old.rank),old.energy+increments);
  return {...old,clock,period,energy,
    refill:energy===trialCapacity(old.rank)?clock:old.refill+increments*tenMinutes,
    dailyWins:period===old.period?old.dailyWins:0};
}
function trialStart(n, mode = questMode) {
  if (!Object.hasOwn(trialPrice,mode) || !questFor(n,mode) || !canStart(n,mode) ||
      !['stage','result'].includes(screen)) return;
  return withSaveLock(async()=>{
    const t=trialNow();
    if (t.pending) return alert('未決着の出撃があります。ミッション画面で終了を確認してください。');
    if (t.energy<trialPrice[mode]) return alert('スタミナが不足しています。');
    const pending={id:crypto.randomUUID(),mode,stage:n};
    const expected=screen;
    if (await commitSave({...S,trial137:{...t,energy:t.energy-trialPrice[mode],pending}}) &&
        screen===expected) {
      trialEnterBattle(n,mode);
      B.trialId=pending.id;
    }
  },'出撃');
}
function trialSettle(next,battle,win) {
  const t=trialNow();
  if (!t.pending || t.pending.id!==battle.trialId) throw new Error('Invalid attempt receipt');
  t.pending=null;
  if (win) {
    const oldRank=t.rank;
    t.wins++;
    t.dailyWins++;
    if (t.rank<50) t.xp+=trialXp[battle.mode];
    while(t.rank<50 && t.xp>=100+20*(t.rank-1)){
      t.xp-=100+20*(t.rank-1);
      t.rank++;
    }
    if (t.rank===50) t.xp=0;
    if (t.rank!==oldRank && trialSettings.get('rankRefill')==='full') {
      t.energy=trialCapacity(t.rank);
      t.refill=t.clock;
    }
  }
  return {...next,trial137:t};
}
function trialAbandon() {
  if (screen!=='trial-missions' || !trialNow().pending ||
      !confirm('未決着の出撃を終了しますか？ スタミナは返還されません。')) return;
  return withSaveLock(async()=>{
    const t=trialNow();
    if (t.pending && await commitSave({...S,trial137:{...t,pending:null}})) render();
  },'出撃終了');
}
function trialSummary() {
  const t=trialNow();
  return `<p>試験版 · ランク ${t.rank} · XP ${t.xp} · スタミナ ${t.energy}/${trialCapacity(t.rank)}</p>
    <button onclick="go('trial-missions')">ミッション・初回支援</button>`;
}
function trialSelect(id) {
  if (screen!=='trial-missions') return;
  return withSaveLock(async()=>{
    const t=trialNow();
    if (t.fixed || !isSaveUnit(id) || !S.owned[id] || (S.levels[id]??1)>=50) return;
    if (await commitSave({...S,trial137:{...t,target:id}})) render();
  },'支援対象選択');
}
function trialOptionsForClaim(t) {
  const supportLevel=t.target===null?0:S.levels[t.target]??1;
  return [
    ...trialSupportStages.filter(n=>n<S.stage && t.target!==null && supportLevel<50)
      .map(n=>({id:'support:'+n,label:'初回支援 通常'+n,ore:5,dust:[5,10,15].includes(n)?3:0,support:true})),
    ...trialMilestones.filter(n=>t.wins>=n)
      .map(n=>({id:'wins:'+n,label:'累積 '+n+'勝',gold:500})),
    ...trialAchievements.filter(n=>S.stage>n)
      .map(n=>({id:'stage:'+n,label:'通常 '+n+'達成',ore:2,dust:1})),
    ...(S.stage>=5 && t.dailyWins>=2 && t.fixed && supportLevel>=50 ?
      [{id:'daily:'+t.period,label:'日次 2勝',ore:1,dust:1}] : []),
  ].filter(item=>!t.received[item.id]);
}
function trialClaim(id, element) {
  if (screen!=='trial-missions' || !Number.isInteger(element) || element<0 || element>5) return;
  return withSaveLock(async()=>{
    const t=trialNow();
    const item=trialOptionsForClaim(t).find(entry=>entry.id===id);
    if (!item) return;
    const key=item.support?units[t.target].e:element;
    const materials={...S.materials};
    if (item.ore) materials[key]=materialCount(key)+item.ore;
    if (item.dust) materials.dust=materialCount('dust')+item.dust;
    const trial137={...t,fixed:t.fixed||Boolean(item.support),received:{...t.received,[id]:true}};
    if (await commitSave({...S,materials,trial137,gold:S.gold+(item.gold??0)})) render();
  },'ミッション受領');
}
function trialRenderMissions() {
  const t=trialNow();
  const targets=units.filter(u=>S.owned[u.id] && (S.levels[u.id]??1)<50);
  const options=trialOptionsForClaim(t);
  main.innerHTML=`<h2>ミッション・初回支援</h2><div class="scrolling">
    <p>日次 ${t.dailyWins}/2勝 · 累積 ${t.wins}勝</p>
    ${t.target!==null && (S.levels[t.target]??1)>=50?'<p>初回支援 Lv50到達</p>':''}
    ${Object.keys(t.received).length?'<p>受領済み '+Object.keys(t.received).length+'件</p>':''}
    ${t.pending?'<p role="alert">未決着の出撃は再開できません。自動で追加消費はしません。</p><button onclick="trialAbandon()">未決着の出撃を終了</button>':''}
    ${choiceButton('support','支援対象',units[t.target]?.n??'選択してください',t.fixed)}
    <p>${t.fixed?'支援対象は固定済み':'初回受領または割引利用で1体に固定'}</p>
    ${choiceButton('ore','達成・日次の属性',E[missionOre])}
    ${options.map(item=>`<p><button onclick="trialClaim('${item.id}',missionOre)">${item.label}を受領</button></p>`).join('')||'<p>受領できる報酬はありません</p>'}
    </div>`;
}

function trialQuestStatus() {
  const t=trialNow(), cost=trialPrice[questMode];
  return `<p class="trial-quest-status">スタミナ ${t.energy}/${trialCapacity(t.rank)} · 消費 ${cost}
    ${t.pending?' · 未決着の出撃あり':t.energy<cost?' · 残量不足':''}</p>`;
}
