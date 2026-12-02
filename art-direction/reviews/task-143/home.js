let homePortraitObserver;
function placedHomeArt(unit) {
  const portrait = homeArtCandidates[unit.id];
  if (!portrait) return art(unit,true,'home-character');
  return `<img class="home-character placed-home-character" src="${portrait.src}" alt="" draggable="false">`;
}
function observeHomePortrait(scene, unit) {
  homePortraitObserver?.disconnect();
  const img = scene.querySelector('.placed-home-character');
  if (!img) return;
  const cfg = homeArtCandidates[unit.id];
  const dais = scene.querySelector('.home-dais');
  function place() {
    if (!img.naturalWidth || !img.isConnected) return;
    const frame = scene.getBoundingClientRect();
    const platform = dais.getBoundingClientRect();
    const w = img.naturalWidth, h = img.naturalHeight;
    const x = frame.width/2 + cfg.offsetX;
    const y = platform.top-frame.top+platform.height*.68+cfg.offsetY;
    const fit = Math.min(Math.min(frame.width*.62,360)/w,(frame.height*.95-8)/h);
    const scale = Math.min(fit*cfg.scale,(x-44)/(w*cfg.centerX),(frame.width-x-44)/(w*(1-cfg.centerX)),
      (y-8)/(h*cfg.groundY),(frame.height-y-8)/(h*(1-cfg.groundY)));
    if (scale <= 0) return;
    img.style.setProperty('--portrait-x', x-w*cfg.centerX*scale+'px');
    img.style.setProperty('--portrait-y', y-h*cfg.groundY*scale+'px');
    img.style.setProperty('--portrait-w',w*scale+'px');
    img.style.setProperty('--portrait-h',h*scale+'px');
  }
  img.addEventListener('load',place,{once:true});
  homePortraitObserver = new ResizeObserver(place);
  homePortraitObserver.observe(scene);
  place();
}
