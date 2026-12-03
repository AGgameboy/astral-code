// Applies a non-persistent comparison overlay to the currently rendered screen.
(mode) => {
  const app = document.querySelector('#app');
  app.dataset.typeStudy = mode;
  if (!app.querySelector(':scope > #head.review-header')) return;
  const main = document.querySelector('#main');
  if (main.classList.contains('party-screen')) main.querySelector('h2').textContent = '編成';

  for (const card of main.querySelectorAll('.character-list button.unit-tile')) {
    const match = /^(?:detail|equip)\((\d+)\)$/.exec(card.getAttribute('onclick') || '');
    if (!match) continue;
    const unit = units[Number(match[1])];
    const owned = Boolean(S.owned[unit.id]);
    const level = owned ? `Lv ${S.levels[unit.id] || 1}` : '未所持';
    const stats = card.querySelector('.tile-stats');
    const span = (className, text) => {
      const item = document.createElement('span');
      item.className = className;
      item.textContent = text;
      return item;
    };
    const row = span('study-data', '');
    row.append(span('study-attribute', `${E[unit.e]} · ★${unit.r}`), span('study-level', level));
    stats.replaceChildren(span('study-name', unit.n), row, span('study-data study-hp', `HP ${unitHealth(unit)}`));
    card.classList.add('study-unit');
    card.setAttribute('aria-label', `${unit.n} ${E[unit.e]}属性 ★${unit.r} ${level} HP ${unitHealth(unit)}`);
  }
}
