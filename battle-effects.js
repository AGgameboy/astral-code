const battleEffects = (() => {
  const limit = 96;
  const duration = 560;
  let canvas, ctx, frame, started, previous;
  let shots = [], particles = [], rings = [];
  const reduced = () => document.getElementById('reduce-effects').checked ||
    matchMedia('(prefers-reduced-motion: reduce)').matches;
  function point(node) {
    const rect = node?.getBoundingClientRect();
    return rect && {x:rect.left + rect.width / 2, y:rect.top + rect.height / 2};
  }
  function stop(clearGhosts = true) {
    cancelAnimationFrame(frame);
    frame = null;
    canvas?.remove();
    if (clearGhosts) document.querySelectorAll('.ghost-returning').forEach(node => node.remove());
    canvas = null;
    ctx = null;
    shots = [];
    particles = [];
    rings = [];
  }
  function impact(shot, elapsed) {
    const {to, color, count} = shot;
    rings.push({...to,color,born:elapsed,size:shot.width});
    for (let i = 0; i < count && particles.length < limit; i++) {
      const angle = i * 2.39996 + shot.delay * .023;
      const speed = 36 + (i % 5) * 24;
      particles.push({...to,color,born:elapsed,vx:Math.cos(angle)*speed,vy:Math.sin(angle)*speed-32});
    }
  }
  function draw(now) {
    if (!canvas) return;
    if (reduced() || now - started >= duration) return stop();
    const elapsed = now - started;
    const step = Math.min(.032, (now - previous) / 1000);
    previous = now;
    ctx.clearRect(0, 0, innerWidth, innerHeight);
    for (const shot of shots) {
      if (elapsed < shot.delay || shot.hit) continue;
      const t = Math.min(1, (elapsed - shot.delay) / shot.travel);
      if (t === 1) {
        shot.hit = true;
        impact(shot, elapsed);
        continue;
      }
      const path = u => ({
        x:shot.from.x + (shot.to.x - shot.from.x) * u,
        y:shot.from.y + (shot.to.y - shot.from.y) * u - Math.sin(Math.PI*u)*shot.arc,
      });
      const head = path(t), tail = path(Math.max(0, t - .26));
      ctx.beginPath();
      ctx.moveTo(tail.x, tail.y);
      ctx.lineTo(head.x, head.y);
      ctx.strokeStyle = shot.color;
      ctx.lineWidth = shot.width;
      ctx.lineCap = 'round';
      ctx.stroke();
    }
    for (const ring of rings) {
      const age = (elapsed - ring.born) / 185;
      if (age >= 1) continue;
      ctx.globalAlpha = (1-age)*.75;
      ctx.beginPath();
      ctx.arc(ring.x,ring.y,4+age*(20+ring.size*2),0,Math.PI*2);
      ctx.lineWidth = Math.max(1,ring.size*(1-age));
      ctx.strokeStyle = ring.color;
      ctx.stroke();
    }
    particles = particles.filter(particle => elapsed - particle.born < 210);
    for (const particle of particles) {
      const damping = Math.exp(-3.5 * step);
      particle.vx *= damping;
      particle.vy = particle.vy * damping + 170 * step;
      particle.x += particle.vx * step;
      particle.y += particle.vy * step;
      ctx.globalAlpha = 1 - (elapsed-particle.born)/210;
      ctx.fillStyle = particle.color;
      ctx.fillRect(particle.x,particle.y,2,2);
    }
    ctx.globalAlpha = 1;
    if (particles.length === 0 && rings.every(ring => elapsed - ring.born >= 185) &&
        shots.every(shot => shot.hit)) return stop(false);
    frame = requestAnimationFrame(draw);
  }
  function play(main, effect) {
    const {attacks = [], damage, heal, hit, bonus, skill, burst} = effect;
    if (!damage && !heal && !hit && !skill) return;
    stop();
    if (reduced() || document.hidden) return;
    const enemy = point(main.querySelector('.enemy-art'));
    const hp = point(main.querySelector('.battle-hp'));
    if (!enemy || !hp) return;
    const enqueue = (from, to, color, delay, travel, width, count, arc = 0) => {
      if (from) shots.push({from,to,color,delay,travel,width,count,arc});
    };
    attacks.forEach(({field, element, strong}, i) => {
      const from = point(main.querySelector(`[data-slot="${field}"]`));
      const to = {x:enemy.x + (i % 5 - 2) * 9, y:enemy.y + (i % 3 - 1) * 6};
      enqueue(from,to,C[element],Math.min(i*9,125),145,strong ? 6 : 3,strong ? 7 : 4,(i%5 - 2)*9);
    });
    if (bonus) enqueue(enemy,enemy,'#f4d390',285,1,2,4);
    if (skill) {
      const from = point(main.querySelector(`.battle-team [data-unit-info="${effect.actors[0]}"]`));
      enqueue(from,damage ? enemy : hp,C[effect.element],0,180,8,14,28);
    }
    if (heal) enqueue(hp,hp,'#8ff7c5',165,1,5,14);
    if (hit) enqueue(enemy,hp,burst ? '#ff9250' : '#e086a4',175,145,burst ? 14 : 5,burst ? 24 : 7,burst ? 28 : 0);

    if (shots.length === 0) return;
    canvas = document.createElement('canvas');
    canvas.className = 'battle-effects';
    canvas.setAttribute('aria-hidden','true');
    const scale = Math.min(devicePixelRatio || 1, 1.5);
    canvas.width = Math.round(innerWidth * scale);
    canvas.height = Math.round(innerHeight * scale);
    ctx = canvas.getContext('2d');
    if (!ctx) return stop();
    ctx.scale(scale,scale);
    document.body.append(canvas);
    started = previous = performance.now();
    frame = requestAnimationFrame(draw);
  }
  function spring(node, dx, dy, finish) {
    if (!node || reduced()) {
      finish?.();
      return;
    }
    const keyframes = Array.from({length:16}, (_, i) => {
      const t = i * .018;
      const displacement = i === 15 ? 0 : Math.exp(-18*t) * Math.cos(23*t);
      return {translate:`${dx * displacement}px ${dy * displacement}px`};
    });
    const motion = node.animate(keyframes, {duration:270});
    if (finish) motion.onfinish = motion.oncancel = finish;
  }
  function bars(main, effect, battle) {
    if (reduced()) return;
    const animate = (selector, before, after, max) => {
      if (before === undefined || before === after) return;
      main.querySelector(selector)?.animate(
        [{width:`${100 * Math.max(0,before)/max}%`},{width:`${100 * Math.max(0,after)/max}%`}],
        {duration:310,easing:'ease-out'});
    };
    animate('.enemy-hp-bar i',effect.enemyBefore,battle.enemy,battle.emax);
    animate('.battle-hp .bar i',effect.hpBefore,battle.hp,battle.max);
  }
  document.addEventListener('visibilitychange', () => { if (document.hidden) stop(); });
  window.addEventListener('resize', stop);
  return {play,stop,spring,bars,point};
})();
