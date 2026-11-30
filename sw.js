importScripts('roster-expansion.js?v=0.1.55-test');
const cacheName = 'astral-v0155-test';
const shell = new URL('index.html', self.registration.scope).href;
const assets = [
  'ui.css?v=0.1.55-test',
  'save-store.js?v=0.1.55-test',
  'audio.js?v=0.1.13',
  'battle-effects.js?v=0.1.55-test',
  'portrait-motion.js?v=0.1.55-test',
  'manifest.json',
  'roster-expansion.js?v=0.1.55-test',
  ...rosterExpansion.flatMap(({id}) => [`art/units/${id}.webp`, `art/featured/unit-${id}.webp`]),
  ...[3,7,11,15,19,23].flatMap(id => [`art/evolution/${id}-card.webp`, `art/evolution/${id}-full.webp`]),
  'icon-192.png',
  'icon-512.png',
  'art/raids/valgas.webp',
  'art/raids/trial-orba.webp',
  'art/raids/field-orba-bg-base.webp',
  'art/raids/field-orba-front-1.webp',
  ...Array.from({length:6},(_,i)=>`art/raids/field-orba-front-${i+2}.webp`),
  ...Array.from({length:4},(_,i)=>`art/raids/field-orba-bg-depth-${i+1}.webp`),
  'art/raids/trial-zephyra.webp',
  'art/raids/trial-nebula.webp',
  'art/raids/trial-lucion.webp',
  'art/raids/trial-luna.webp',
  'art/raids/trial-arcus.webp',
  'art/raids/trial-soma.webp',
  'art/raids/trial-eldia.webp',
  'art/raids/trial-neva.webp',
  'art/raids/trial-morva.webp',
  'art/raids/trial-kaguro.webp',
  ...['orba','zephyra','nebula','lucion','luna','arcus','soma','eldia','neva','morva','kaguro'].flatMap(name => Array.from({length:6},(_,i) => `art/raids/trial-${name}-${i+2}.webp`)),
  'art/raids/valgas-phase-2.webp',
  'art/raids/valgas-phase-3.webp',
  'art/raids/hatchling.webp',
  'art/raids/armoured-beast.webp',
  'art/raids/gate-guardian.webp',
  ...Array.from({ length: 7 }, (_, i) => `art/panels/${i}.webp`),
  ...['ignis', 'ceres', 'sylphy', 'aster', 'noctis', 'zero', 'vera', 'rex', 'agna', 'milea', 'valan', 'lumina', 'neve', 'orbis', 'guardian'].map(name => `art/featured/${name}.webp`),
  ...Array.from({ length: 36 }, (_, i) => `art/units/${i}.webp`),
  ...Array.from({ length: 6 }, (_, i) => `art/enemies/${i}.webp`),
].map(path => new URL(path, self.registration.scope).href);
const assetUrls = new Set(assets);

self.addEventListener('install', event => {
  event.waitUntil((async () => {
    const cache = await caches.open(cacheName);
    await cache.addAll([shell, ...assets].map(url => new Request(url, { cache: 'reload' })));
    await self.skipWaiting();
  })());
});

self.addEventListener('activate', event => {
  event.waitUntil((async () => {
    const names = await caches.keys();
    await Promise.all(names.filter(name => /^astral-v\d+(?:-test)?$/.test(name) && name !== cacheName)
      .map(name => caches.delete(name)));
    await self.clients.claim();
  })());
});

self.addEventListener('fetch', event => {
  const { request } = event;
  if (request.method !== 'GET' || !request.url.startsWith(self.registration.scope)) return;

  if (request.mode === 'navigate') {
    event.respondWith((async () => {
      try {
        const response = await fetch(request, { cache: 'no-cache' });
        if (response.status < 500) return response;
      } catch {
        // Serve the installed version when the network is unavailable.
      }
      return (await caches.open(cacheName)).match(shell)
        .then(response => response || Response.error());
    })());
  } else if (assetUrls.has(request.url)) {
    event.respondWith((async () => {
      const cache = await caches.open(cacheName);
      return (await cache.match(request)) || fetch(request);
    })());
  }
});
