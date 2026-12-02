// Source-space masks stay inside visible material. Their boundaries and all face pixels are fixed.
const portraitMotion = (() => {
  const patches = {
    3: [
      {box:[.68,.171,.82,.218], motion:[1.6,.5], phase:.3}, // hair
      {box:[.27,.424,.339,.484], motion:[1.1,1.1], phase:1.4}, // cape
      {box:[.04,.06,.25,.165], motion:[1.2,.65], phase:2.2}, // nebula
    ],
    15: [
      {box:[.68,.135,.81,.189], motion:[1.4,.55], phase:.3}, // hair
      {box:[.058,.551,.164,.623], motion:[1.05,1.1], phase:1.4}, // cape
      {box:[.035,.07,.25,.168], motion:[1.15,.65], phase:2.2}, // stars
    ],
  };
  const preference = matchMedia('(prefers-reduced-motion: reduce)');
  let view;
  function halt(session) {
    cancelAnimationFrame(session.frame);
    session.frame = 0;
    if (session.canvas) {
      session.canvas.remove();
      session.canvas.width = session.canvas.height = 0;
    }
    session.canvas = session.context = null;
  }
  function stop(container) {
    if (!view || (container && !container.contains(view.host))) return;
    halt(view);
    view.observer.disconnect();
    view.resize.disconnect();
    view.image.removeEventListener('load',view.update);
    view = null;
  }
  function warp(ctx, image, width, height, mask, time) {
    const [l,t,r,b] = mask.box;
    const left = l*width, top = t*height, right = r*width, bottom = b*height;
    const cx = (left+right)/2, cy = (top+bottom)/2;
    const dx = Math.sin(time*1.7+mask.phase) * mask.motion[0] * width/150;
    const dy = Math.sin(time*1.35+mask.phase) * mask.motion[1] * width/150;
    const vertices = [[left,top],[right,top],[right,bottom],[left,bottom]];
    ctx.save();
    ctx.beginPath();
    ctx.rect(left,top,right-left,bottom-top);
    ctx.clip();
    for (let i=0;i<4;i++) {
      const a=vertices[i], b=vertices[(i+1)%4], c=[cx+dx,cy+dy];
      const mx=(a[0]+b[0]+c[0])/3, my=(a[1]+b[1]+c[1])/3;
      const horizontal = i%2===0;
      const edge = a[horizontal?1:0];
      const distance = (horizontal?cy:cx)-edge;
      const fx=dx/distance, fy=dy/distance;
      ctx.save();
      ctx.beginPath();
      [a,b,c].forEach(([x,y],index) => {
        // Slight overlap at triangle joins prevents antialias seams on the opaque texture.
        const px=x+(mx===x?0:Math.sign(x-mx)*.35), py=y+(my===y?0:Math.sign(y-my)*.35);
        if (index===0) ctx.moveTo(px,py);
        else ctx.lineTo(px,py);
      });
      ctx.closePath();
      ctx.clip();
      if (horizontal) ctx.transform(1,0,fx,1+fy,-edge*fx,-edge*fy);
      else ctx.transform(1+fx,fy,0,1,-edge*fx,-edge*fy);
      ctx.drawImage(image,0,0,width,height);
      ctx.restore();
    }
    ctx.restore();
  }
  function draw(session, now) {
    if (session !== view || !session.canvas) return;
    const gap = now-session.last;
    session.slow = gap > 65 ? session.slow + 1 : Math.max(0,session.slow-1);
    session.last = now;
    if (session.slow >= 8) {
      session.lowPower = true;
      halt(session);
      return;
    }
    if (now-session.painted >= 30) {
      session.painted = now;
      const {context:ctx,image,width,height,ratio,fit,offsetX,offsetY} = session;
      const time=(now-session.started)/1000;
      const w=image.naturalWidth*fit,h=image.naturalHeight*fit;
      const breath=(1-Math.cos(time*1.45))/2;
      ctx.setTransform(ratio,0,0,ratio,0,0);
      ctx.clearRect(0,0,width,height);
      ctx.save();
      ctx.translate(offsetX,offsetY);
      ctx.beginPath();
      ctx.rect(0,0,w,h);
      ctx.clip();
      ctx.translate(w/2,h/2);
      ctx.scale(1+breath*.006,1+breath*.006);
      ctx.translate(-w/2,-h/2);
      ctx.drawImage(image,0,0,w,h);
      for (const mask of patches[session.id]) warp(ctx,image,w,h,mask,time);
      ctx.fillStyle=session.id===3?'#ffca95':'#d7c5ff';
      for (let i=0;i<5;i++) {
        const x=w*(i%2===0?.08+i*.019:.82+i*.018);
        const y=h*(.17+i*.146)-Math.sin(time*.75+i)*2;
        ctx.globalAlpha=.16+.17*(1+Math.sin(time*1.3+i))/2;
        ctx.beginPath();
        ctx.arc(x,y,.55+i%3*.26,0,2*Math.PI);
        ctx.fill();
      }
      ctx.restore();
    }
    session.frame=requestAnimationFrame(next=>draw(session,next));
  }
  function sync() {
    const session=view;
    if (!session) return;
    const {host,image}=session;
    const dialog=host.closest('dialog');
    if (session.lowPower || document.hidden || preference.matches ||
      document.getElementById('reduce-effects').checked || !session.visible ||
      !host.isConnected || (dialog && !dialog.open) || !image.naturalWidth) return halt(session);
    const width=image.clientWidth,height=image.clientHeight;
    if (!width || !height) return halt(session);
    if (session.canvas && width===session.width && height===session.height) return;
    halt(session);
    const canvas=document.createElement('canvas');
    const context=canvas.getContext('2d',{alpha:true});
    if (!context) return;
    canvas.className='portrait-motion-layer';
    canvas.setAttribute('aria-hidden','true');
    const ratio=Math.min(devicePixelRatio||1,1.5);
    canvas.width=Math.round(width*ratio);
    canvas.height=Math.round(height*ratio);
    const fit=Math.min(width/image.naturalWidth,height/image.naturalHeight);
    const now=performance.now();
    Object.assign(session,{canvas,context,width,height,ratio,fit,
      offsetX:(width-image.naturalWidth*fit)/2,offsetY:(height-image.naturalHeight*fit)/2,
      started:now,last:now,painted:now-33,slow:0});
    host.append(canvas);
    draw(session,now);
  }
  function mount(container) {
    stop();
    const host=container.querySelector('[data-portrait-motion]');
    if (!host || !window.IntersectionObserver || !window.ResizeObserver) return;
    const id=Number(host.dataset.portraitMotion),image=host.querySelector('img');
    const session={host,image,id,update:sync};
    session.observer=new IntersectionObserver(([entry])=>{
      if (session!==view) return;
      session.visible=entry.isIntersecting;
      sync();
    });
    session.resize=new ResizeObserver(sync);
    view=session;
    session.observer.observe(host);
    session.resize.observe(image);
    image.addEventListener('load',sync);
  }
  document.addEventListener('visibilitychange',sync);
  preference.addEventListener?.('change',sync);
  return {mount,stop,sync};
})();
