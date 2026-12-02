const navEmblems = {
  home:'M2 10 12 3l10 7M5 9v12h14V9M10 21v-6h4v6',
  growth:'M3 20h18M6 16h12l-2-5H8zM12 2v6M9 5h6',
  gacha:'M12 2l3 7 7 3-7 3-3 7-3-7-7-3 7-3zM12 8v8M8 12h8',
  units:'M12 6C8 3 4 4 2 5v14c4-1 7-1 10 2 3-3 6-3 10-2V5c-2-1-6-2-10 1v15',
  shop:'M3 8h18l-2-5H5zM5 9v12h14V9M9 21v-7h6v7',
  stage:'M12 2l9 5v10l-9 5-9-5V7zM8 16l3-7 5-1-3 7z',
  missions:'M5 3h14v18H5zM8 9l2 2 5-5M8 15h8M8 18h6',
  party:'M12 3l4 4-4 4-4-4zM6 12l4 4-4 4-4-4zM18 12l4 4-4 4-4-4z',
};
function navEmblem(key) {
  return `<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor"
    stroke-width="1.45" stroke-linejoin="round" stroke-linecap="round"><path d="${navEmblems[key]}"/></svg>`;
}
const profileNameKey = () => `astral137-player-name-${player}${testMode ? '.test' : ''}`;
function profileName() {
  try {
    return localStorage.getItem(profileNameKey()) || 'プレイヤー' + (player+1);
  } catch { return 'プレイヤー' + (player+1); }
}
function saveProfileName() {
  const input = $('profile-name-input');
  const value = input.value.trim();
  try {
    if (value) localStorage.setItem(profileNameKey(),value);
    else localStorage.removeItem(profileNameKey());
    $('profile-name-status').textContent = '名前を保存しました。';
    input.value = profileName();
    renderHeader();
  } catch { $('profile-name-status').textContent = '名前を保存できませんでした。'; }
}
function renderShop() {
  main.innerHTML = `<h2>ショップ</h2>
    <section class="shop-altar"><span class="shop-emblem">${navEmblem('shop')}</span>
      <h3>星辰交易所</h3>${summonExchangePanel()}</section>
    <section class="shop-future"><h3>ゴールド素材購入</h3><p>未開設</p></section>`;
}
