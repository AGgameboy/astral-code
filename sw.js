importScripts('roster-expansion.js?v=0.1.56-test');
const lazyRaids = new URL(self.location.href).searchParams.get('raidDelivery') === 'lazy';
const eagerCache = 'astral-v0156-test';
const cacheName = lazyRaids ? eagerCache+'-lazy' : eagerCache;
if (lazyRaids) importScripts('raid-assets.js?v=0.1.56-test');
const shell = new URL('index.html', self.registration.scope).href;
const assets = [
  'ui.css?v=0.1.56-test',
  'save-store.js?v=0.1.56-test',
  'audio.js?v=0.1.13',
  'battle-effects.js?v=0.1.56-test',
  'portrait-motion.js?v=0.1.56-test',
  'manifest.json',
  'roster-expansion.js?v=0.1.56-test',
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
  'art/raids/field-zephyra-bg-base.webp',
  ...Array.from({length:7},(_,i)=>`art/raids/field-zephyra-front-${i+1}.webp`),
  ...Array.from({length:4},(_,i)=>`art/raids/field-zephyra-bg-depth-${i+1}.webp`),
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
const raidAssets = new Map(Object.entries(self.astralRaidAssets ?? {}).map(([path,digest]) =>
  [new URL(path,self.registration.scope).href,digest]));
const assetUrls = new Set(assets.filter(url=>!raidAssets.has(url)));
const activeRaidRequests = new Map();

async function matchesRaidDigest(response,digest) {
  const bytes = await response.clone().arrayBuffer();
  const hash = await crypto.subtle.digest('SHA-256',bytes);
  return Array.from(new Uint8Array(hash),byte=>byte.toString(16).padStart(2,'0')).join('') === digest;
}

async function acquireRaidImage(url) {
  const cache = await caches.open(cacheName);
  const existing = await cache.match(url);
  if (existing) return existing;
  const digest = raidAssets.get(url);
  const oldCaches = (await caches.keys()).filter(name=>name!==cacheName && /^astral-v\d+-test(?:-lazy)?$/.test(name));
  let response;
  for (const name of oldCaches.reverse()) {
    const old = await (await caches.open(name)).match(url);
    if (old && await matchesRaidDigest(old,digest)) {
      response = old;
      break;
    }
  }
  if (!response) {
    response = await fetch(url,{cache:'no-store'});
    if (!response.ok) return response;
    if (!await matchesRaidDigest(response,digest)) return Response.error();
  }
  try {
    await cache.put(url,response.clone());
  } catch (error) {
    if (error.name !== 'QuotaExceededError') throw error;
    // A verified image may still display this battle when offline storage is full.
  }
  return response;
}

async function raidImageResponse(url) {
  if (!activeRaidRequests.has(url)) {
    const request = acquireRaidImage(url).finally(()=>activeRaidRequests.delete(url));
    activeRaidRequests.set(url,request);
  }
  return (await activeRaidRequests.get(url)).clone();
}

self.addEventListener('install', event => {
  event.waitUntil((async () => {
    const cache = await caches.open(cacheName);
    await cache.addAll([shell, ...assetUrls].map(url => new Request(url, { cache: 'reload' })));
    await self.skipWaiting();
  })());
});

self.addEventListener('activate', event => {
  event.waitUntil((async () => {
    const names = await caches.keys();
    if (!lazyRaids) await Promise.all(names.filter(name => /^astral-v\d+(?:-test)?$/.test(name) && name !== cacheName && name !== 'astral-v0155-test')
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
  } else if (raidAssets.has(request.url)) {
    event.respondWith(raidImageResponse(request.url).catch(()=>Response.error()));
  } else if (assetUrls.has(request.url)) {
    event.respondWith((async () => {
      const cache = await caches.open(cacheName);
      return (await cache.match(request)) || fetch(request);
    })());
  }
});

self.addEventListener('message', event => {
  if (!lazyRaids) return;
  const {type,urls} = event.data ?? {};
  if (type === 'raid-prefetch' && Array.isArray(urls)) {
    event.waitUntil(Promise.allSettled(urls.map(path=>new URL(path,self.registration.scope).href)
      .filter(url=>raidAssets.has(url)).map(raidImageResponse)));
  } else if (type === 'raid-download-all' && event.ports[0]) {
    event.waitUntil(downloadRaidAssets(event.ports[0]));
  }
});

let activeDownload;
async function downloadRaidAssets(port) {
  // Optional downloads use bounded concurrency; in-flight requests are shared with battle loads.
  const total = raidAssets.size;
  if (!activeDownload) {
    const urls = [...raidAssets.keys()];
    let index = 0;
    activeDownload = Promise.all(Array.from({length:3},async()=>{
      while (index < urls.length) {
        const url = urls[index++];
        try { await raidImageResponse(url); } catch { /* Retry on the next user request. */ }
      }
    })).finally(()=>{ activeDownload = undefined; });
  }
  await activeDownload;
  const cached = new Set((await (await caches.open(cacheName)).keys()).map(request=>request.url));
  const saved = [...raidAssets.keys()].filter(url=>cached.has(url)).length;
  port.postMessage({saved,total,done:true});
}
