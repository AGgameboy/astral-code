// Test-only. Context belongs to the current enemy DOM, so leaving a screen
// removes the layers and terminates the CSS animation without a timer/listener.
function reviewField({biome,mode,stage,wave,hasForeground = true}) {
  const region = document.querySelector('.enemy-art');
  if (!region) return;
  region.querySelectorAll('[data-field-layer]').forEach(layer => layer.remove());
  const art = region.querySelector('.dedicated-raid-art');
  art?.classList.remove('field-ready');
  const canLayer = art && hasForeground && CSS.supports('clip-path','ellipse(46% 45%)');
  const layered = mode === 'layers' && canLayer;
  region.classList.add('field-review');
  Object.assign(region.dataset,{biome,mode:layered ? 'layers' : 'composite',boss:String(wave===4)});
  region.style.setProperty('--recession', (17+wave*5)+'%');
  function addLayer(name) {
    const layer = document.createElement('span');
    layer.dataset.fieldLayer = name;
    region.append(layer);
    return layer;
  }
  if (layered) {
    for (const name of ['space','shadow','mist']) addLayer(name).setAttribute('aria-hidden','true');
    if (wave) art.classList.add('field-ready');
  }
  addLayer('tag').textContent = `${stage} · ${layered ? '仮マスク' : '既存表示'}`;
}
