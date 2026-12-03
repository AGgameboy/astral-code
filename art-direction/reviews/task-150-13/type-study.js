// Applies the comparison to an already-rendered screen, without persistence.
(mode) => {
  const app = document.querySelector('#app');
  const main = document.querySelector('#main');
  const list = main.matches('.party-screen,.growth-screen,.units-screen') &&
    Boolean(main.querySelector('.character-list'));
  main.classList.toggle('list-baseline', list);
  app.dataset.typeStudy = mode;
  if (main.classList.contains('party-screen')) main.querySelector('h2').textContent = '編成';
}
