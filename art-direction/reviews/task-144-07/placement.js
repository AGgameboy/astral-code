function observeHomePortrait(scene, unit) {
  homePortraitObserver?.disconnect();
  const img = scene.querySelector('.placed-home-character');
  if (!img) return;
  function place() {
    if (!img.naturalWidth || !img.isConnected) return;
    const {width,height}=scene.getBoundingClientRect();
    const row=approvedHomePlacement[unit.id].reduce((best,current)=>
      Math.abs(current.width-innerWidth)<Math.abs(best.width-innerWidth)?current:best);
    const fit=Math.min(width/row.W,height/row.H);
    const approvedWidth=row.imageW*row.k;
    const approvedHeight=row.imageH*row.k;
    const scale=Math.min(approvedWidth*fit/img.naturalWidth,approvedHeight*fit/img.naturalHeight);
    const imageWidth=img.naturalWidth*scale, imageHeight=img.naturalHeight*scale;
    const left=(width-row.W*fit)/2+row.left*fit;
    const bottomGap=(row.H-row.top-approvedHeight)*fit;
    img.style.setProperty('--portrait-x',left+'px');
    img.style.setProperty('--portrait-y',height-bottomGap-imageHeight+'px');
    img.style.setProperty('--portrait-w',imageWidth+'px');
    img.style.setProperty('--portrait-h',imageHeight+'px');
    img.dataset.approvedWidth=row.width;
  }
  img.addEventListener('load',place,{once:true});
  homePortraitObserver=new ResizeObserver(place);
  homePortraitObserver.observe(scene);
  place();
}
