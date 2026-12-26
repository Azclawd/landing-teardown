/* The inside of the piano: one key, three strings, and a lever on the string that has slipped. */
(() => {
  const $ = s => document.querySelector(s), hero = $('#hero'), inside = $('#inside'), live = $('#live');
  const calm = matchMedia('(prefers-reduced-motion: reduce)');
  const WHITE = [0, 2, 3, 5, 7, 8, 10], BLACK = [1, 0, 1, 1, 0, 1, 1];     // from A upwards: A B C D E F G
  const TILT = .62, TRUE_AT = 21, clamp = (v, a, b) => Math.max(a, Math.min(b, v)), RED = '#5a1a1a';
  let W, H, D, xa, ww, U, G = {}, cents = -24, ring = null, struck = -1e9, delta = 0, omega = 0, last = 0, raf = 0, tuned = false, touched = false, held = false, bloom = -1e9, others = [], settle = 0, sounded = false;

  /* ---------- the keyboard, shared by the hero and the footer ---------- */
  function buildKeys(el, xa, ww, width, own) {
    el.textContent = '';
    const from = -Math.ceil(xa / ww) - 1, to = Math.ceil((width - xa) / ww) + 1, frag = document.createDocumentFragment(), blacks = [];
    for (let k = from; k <= to; k++) {
      const o = Math.floor(k / 7), i = k - o * 7, semi = o * 12 + WHITE[i], x = xa + (k - .5) * ww;
      const isA = k === 0, w = document.createElement(isA ? 'button' : 'div');
      w.className = 'wk' + (isA ? ' a' : ''); w.style.cssText = `left:${x}px;width:${ww}px`; w.dataset.semi = semi;
      if (isA) { w.type = 'button'; w.id = own + 'a'; w.setAttribute('aria-label', 'Play the A'); w.innerHTML = '<span aria-hidden="true">A</span>'; } else w.setAttribute('aria-hidden', 'true');
      frag.append(w);
      if (BLACK[i]) { const b = document.createElement('div'); b.className = 'bk'; b.dataset.semi = semi + 1; b.setAttribute('aria-hidden', 'true'); b.style.cssText = `left:${x + ww * .69}px;width:${ww * .58}px`; blacks.push(b); }
    }
    frag.append(...blacks); el.append(frag);
  }
  function press(el, on) { el.classList.toggle('down', on); }
  function keysOn(el) {
    let down = null;
    const hit = e => { const t = document.elementFromPoint(e.clientX, e.clientY); return t?.closest?.('.wk,.bk'); };
    const play = k => { down && press(down, false); down = k; if (!k) return; press(k, true); const s = +k.dataset.semi; s === 0 ? strikeA() : strikeOther(s); };
    el.addEventListener('pointerdown', e => { if (e.button) return; play(hit(e)); });
    el.addEventListener('pointermove', e => { if (down && e.pointerType === 'mouse' && e.buttons) { const k = hit(e); if (k && k !== down && el.contains(k)) play(k); } });
    for (const n of ['pointerup', 'pointercancel']) addEventListener(n, () => { down && press(down, false); down = null; });
    el.addEventListener('click', e => { if (e.detail === 0 && e.target.closest('.a')) { const k = e.target.closest('.a'); press(k, true); setTimeout(() => press(k, false), 160); strikeA(); } });
  }

  /* ---------- the still picture ---------- */
  const noise = (() => { const c = document.createElement('canvas'); c.width = c.height = 160; const x = c.getContext('2d'), d = x.createImageData(160, 160); for (let i = 0; i < d.data.length; i += 4) { const v = Math.random() * 255; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255; } x.putImageData(d, 0, 0); return c; })();
  const grain = (x, a, r) => { x.save(); x.globalAlpha = a; x.globalCompositeOperation = 'overlay'; x.fillStyle = x.createPattern(noise, 'repeat'); x.fillRect(...r); x.restore(); };
  const lin = (x, a, b, stops) => { const g = x.createLinearGradient(...a, ...b); stops.forEach(([o, c]) => g.addColorStop(o, c)); return g; };
  const lit = x => Math.exp(-(((x - xa) / G.reach) ** 2));                    // how much lamp reaches this string

  function pin(x, px, py, r) {
    x.fillStyle = 'rgba(40,14,4,.45)'; x.beginPath(); x.ellipse(px + r * .7, py + r * .8, r * 1.5, r * 1.25, .6, 0, 7); x.fill();
    x.fillStyle = '#6b4a1a'; x.beginPath(); x.arc(px, py, r * 1.32, 0, 7); x.fill();
    for (let i = 0; i < 3; i++) { x.strokeStyle = ['#5d5652', '#a59d95', '#efe8dc'][i]; x.lineWidth = r * .2; x.beginPath(); x.arc(px - r * .05 * i, py - r * .06 * i, r * (1.12 - i * .13), 2.3, 6.1); x.stroke(); }
    const g = x.createRadialGradient(px - r * .35, py - r * .4, 0, px, py, r); g.addColorStop(0, '#e8e3dd'); g.addColorStop(.35, '#77716e'); g.addColorStop(1, '#1d1817');
    x.fillStyle = g; x.beginPath(); x.arc(px, py, r * .8, 0, 7); x.fill();
    x.fillStyle = '#231c1b'; x.save(); x.translate(px, py); x.rotate(.5); x.fillRect(-r * .3, -r * .3, r * .6, r * .6); x.restore();
  }

  function paint() {
    const x = inside.getContext('2d'); x.setTransform(D, 0, 0, D, 0, 0); x.clearRect(0, 0, W, H);
    // the red board under the strings, lamp-lit around the A
    x.fillStyle = lin(x, [0, 0], [0, G.felt], [[0, '#431212'], [.55, RED], [1, '#4b1414']]); x.fillRect(0, 0, W, G.felt);
    let g = x.createRadialGradient(xa, G.felt * .62, 0, xa, G.felt * .62, Math.max(W * .42, 360)); g.addColorStop(0, 'rgba(206,92,52,.55)'); g.addColorStop(.45, 'rgba(150,50,34,.3)'); g.addColorStop(1, 'rgba(90,26,26,0)');
    x.fillStyle = g; x.fillRect(0, 0, W, G.felt);
    x.save(); x.globalAlpha = .1; x.scale(1, 14); x.globalCompositeOperation = 'overlay'; x.fillStyle = x.createPattern(noise, 'repeat'); x.fillRect(0, 0, W, G.felt / 14); x.restore();   // grain running with the strings
    // hammers, waiting underneath
    for (let n = G.n0; n <= G.n1; n++) if (n) hammer(x, n, 0);
    // strings
    for (let n = G.n0; n <= G.n1; n++) for (let j = -1; j <= 1; j++) {
      const sx = G.sx(n, j), l = lit(sx);
      if (n || j < 1) { x.strokeStyle = `rgba(20,2,2,${.12 + .4 * l})`; x.lineWidth = G.sw + 1; x.beginPath(); x.moveTo(sx + 5, 0); x.lineTo(sx + 5, G.felt); x.stroke(); }
      if (n) { x.strokeStyle = lin(x, [0, 0], [0, G.felt], [[0, `rgba(240,214,178,${G.top * l})`], [G.fade, `rgba(240,214,178,${.1 + .5 * l})`], [1, `rgba(255,240,214,${.22 + .7 * l})`]]); x.lineWidth = G.sw; x.beginPath(); x.moveTo(sx, 0); x.lineTo(sx, G.felt); x.stroke(); }
    }
    // iron plate, painted gold
    x.fillStyle = 'rgba(15,2,2,.55)'; x.fillRect(0, G.felt - 7, W, 9);
    x.fillStyle = lin(x, [0, G.plate], [0, G.fall], [[0, '#d8b45e'], [.5, '#bf963f'], [1, '#8a6423']]); x.fillRect(0, G.plate, W, G.fall - G.plate);
    g = x.createRadialGradient(xa, G.plate, 0, xa, G.plate, Math.max(W * .36, 300)); g.addColorStop(0, 'rgba(255,240,186,.7)'); g.addColorStop(1, 'rgba(255,230,160,0)'); x.fillStyle = g; x.fillRect(0, G.plate, W, G.fall - G.plate);
    x.fillStyle = lin(x, [0, 0], [W, 0], [[0, 'rgba(60,20,8,.62)'], [clamp((xa - W * .32) / W, .02, .9), 'rgba(60,20,8,.18)'], [xa / W, 'rgba(60,20,8,0)'], [1, 'rgba(60,20,8,.3)']]); x.fillRect(0, G.plate, W, G.fall - G.plate);
    grain(x, .34, [0, G.plate, W, G.fall - G.plate]);
    x.fillStyle = 'rgba(255,246,208,.75)'; x.fillRect(0, G.plate, W, 1.5); x.fillStyle = 'rgba(70,40,8,.5)'; x.fillRect(0, G.fall - 4, W, 4);
    // red felt
    x.fillStyle = lin(x, [0, G.felt], [0, G.plate], [[0, '#7c1219'], [.3, '#b5232c'], [1, '#8b161d']]); x.fillRect(0, G.felt, W, G.plate - G.felt); grain(x, .55, [0, G.felt, W, G.plate - G.felt]);
    x.fillStyle = lin(x, [0, 0], [W, 0], [[0, 'rgba(30,4,4,.6)'], [xa / W, 'rgba(30,4,4,0)'], [1, 'rgba(30,4,4,.4)']]); x.fillRect(0, G.felt, W, G.plate - G.felt);
    // strings over the felt to their pins
    for (let n = G.n0; n <= G.n1; n++) for (let j = -1; j <= 1; j++) {
      const sx = G.sx(n, j), [px, py] = G.pin(n, j), l = lit(sx), r = G.r;
      x.strokeStyle = 'rgba(40,10,2,.4)'; x.lineWidth = G.sw + .6; x.beginPath(); x.moveTo(sx + 4, G.felt); x.lineTo(sx + 4, G.plate); x.lineTo(px - r + 4, py + 4); x.stroke();
      x.strokeStyle = `rgba(255,246,228,${.5 + .5 * l})`; x.lineWidth = G.sw; x.beginPath(); x.moveTo(sx, G.felt); x.lineTo(sx, G.plate); x.lineTo(px - r, py); x.stroke();
    }
    for (let n = G.n0; n <= G.n1; n++) for (let j = -1; j <= 1; j++) pin(x, ...G.pin(n, j), G.r);
    // under the words, on small screens, let the strings go quiet
    if (!G.small) { x.fillStyle = lin(x, [0, 0], [0, 100], [[0, 'rgba(60,17,17,.92)'], [.55, 'rgba(64,18,18,.8)'], [1, 'rgba(67,18,18,0)']]); x.fillRect(0, 0, W, 100); }
    if (G.small) { x.fillStyle = lin(x, [0, 0], [0, G.quiet], [[0, 'rgba(74,20,20,.94)'], [.78, 'rgba(82,23,23,.86)'], [1, 'rgba(90,26,26,0)']]); x.fillRect(0, 0, W, G.quiet); }
  }
  function hammer(x, n, up) {
    const hx = G.sx(n, 0), l = lit(hx), w = U * .7, h = G.ham, y = G.felt - h * 1.55, s = 1 + up * .1;
    x.save(); x.translate(hx, y + h / 2); x.scale(s, s); x.globalAlpha = G.small ? .1 + .9 * l : clamp(l * 1.25 - .06, 0, 1);
    x.fillStyle = 'rgba(16,2,2,.5)'; x.beginPath(); x.roundRect(-w / 2 + 6 + up * 5, -h / 2 + 7 + up * 6, w, h, w * .3); x.fill();
    x.fillStyle = '#7a4a26'; x.beginPath(); x.roundRect(-w * .16, -h * .5, w * .32, h * 1.25, 3); x.fill();
    x.fillStyle = lin(x, [-w / 2, 0], [w / 2, 0], [[0, '#b99f86'], [.35, up ? '#fffaf0' : '#efe0ca'], [1, '#9a7f68']]); x.beginPath(); x.roundRect(-w / 2, -h / 2, w, h, w * .3); x.fill();
    x.fillStyle = '#a8202a'; x.beginPath(); x.roundRect(-w * .5, h * .22, w, h * .12, 2); x.fill();
    x.restore();
  }

  /* ---------- what moves ---------- */
  const env = now => Math.exp(-(now - struck) / 1500), beatsAt = c => Tone.A4 * (Tone.ratio(c) - 1);
  function line(x, sx, amp, bow, col, w) {
    x.strokeStyle = col; x.lineWidth = w; x.beginPath();
    for (let y = -20; y <= G.felt; y += 8) { const u = (G.felt - y) / G.len; x.lineTo(sx + amp * Math.sin(u * Math.PI * 1.5) + bow * Math.sin(u * Math.PI * .75), y); }
    x.lineTo(sx, G.felt); x.stroke();
  }
  function draw(now) {
    const x = live.getContext('2d'); x.setTransform(D, 0, 0, D, 0, 0); x.clearRect(0, 0, W, G.fall);
    const e = calm.matches ? 0 : env(now), b = Math.abs(beatsAt(cents)), same = Math.cos(delta), on = e > .015;
    // the light swells and fades with the sound; gentler when it is quick
    const pulse = on ? e * (.55 + .45 * same * clamp(3 / Math.max(b, 3), .15, 1)) : 0;
    if (pulse > .01) { const g = x.createRadialGradient(xa, G.felt * .66, 0, xa, G.felt * .66, G.glow); g.addColorStop(0, `rgba(255,190,96,${.34 * pulse})`); g.addColorStop(1, 'rgba(255,170,80,0)'); x.fillStyle = g; x.fillRect(xa - G.glow, 0, G.glow * 2, G.felt); }
    hammer(x, 0, calm.matches ? 0 : clamp(1 - (now - struck) / 220, 0, 1));
    const amp = G.amp * e;
    for (const j of [-1, 0]) string(x, G.sx(0, j), amp * Math.cos(omega), 0, '#fff3dc', on, e);
    const k = clamp(Math.abs(cents) / 30, 0, 1), col = tuned || k < .05 ? '#fff3dc' : `rgb(255,${Math.round(214 - 92 * k)},${Math.round(150 - 92 * k)})`;
    string(x, G.sx(0, 1), amp * Math.cos(omega + delta), clamp(-cents, -20, 60) * G.slack, col, on, e);
    // every other string answers once the note is true
    const since = now - bloom;
    if (since < 2600 && !calm.matches) for (let n = G.n0; n <= G.n1; n++) { const t = since - Math.abs(n) * 55; if (t > 0) glowNote(x, n, Math.exp(-t / 520) * Math.min(1, t / 60)); }
    others = others.filter(o => now - o.t < 2200);
    if (!calm.matches) for (const o of others) { const v = Math.exp(-(now - o.t) / 620); hammer(x, o.n, clamp(1 - (now - o.t) / 220, 0, 1)); glowNote(x, o.n, v, now); }
    // let the strings go quiet where words sit on them
    x.save(); x.globalCompositeOperation = 'destination-out'; const qh = G.small ? G.quiet : 100; x.fillStyle = lin(x, [0, 0], [0, qh], G.small ? [[0, 'rgba(0,0,0,.93)'], [.8, 'rgba(0,0,0,.86)'], [1, 'rgba(0,0,0,0)']] : [[0, 'rgba(0,0,0,.9)'], [.55, 'rgba(0,0,0,.8)'], [1, 'rgba(0,0,0,0)']]); x.fillRect(0, 0, W, qh); x.restore();
    // the headline is out by as much as the string is
    const rest = clamp(cents * -.3, -7, 17) * G.type, shake = on ? 1 + .55 * e * same * clamp(4 / Math.max(b, 4), .3, 1) : 1;
    hero.style.setProperty('--gx', (rest * shake).toFixed(2) + 'px'); 
  }
  function string(x, sx, amp, bow, col, on, e) {
    line(x, sx + 6, amp, bow, 'rgba(18,2,2,.42)', G.sw + 1.4);
    if (on) { x.globalAlpha = .16 * e; line(x, sx, amp * .7, bow, col, G.sw * 5); x.globalAlpha = 1; }
    line(x, sx, amp, bow, col, G.sw + .9);
  }
  function glowNote(x, n, v, now) {
    if (v < .02) return;
    for (let j = -1; j <= 1; j++) { const sx = G.sx(n, j), a = now ? G.amp * .35 * v * Math.cos((now - struck) * .012 + n) : 0; x.globalAlpha = v * (.35 + .65 * lit(sx)); line(x, sx, a, 0, '#ffd789', G.sw + 1.2); x.globalAlpha = v * .2; line(x, sx, a, 0, '#ffb84d', G.sw * 5); }
    x.globalAlpha = 1;
  }
  function tick(now) {
    const dt = Math.min(.05, (now - last) / 1000); last = now;
    delta += 2 * Math.PI * beatsAt(cents) * dt; omega += 2 * Math.PI * 1.3 * dt;
    draw(now);
    raf = (env(now) > .015 || held || others.length || now - bloom < 2600) && !document.hidden ? requestAnimationFrame(tick) : 0;
    if (!raf) { struck = -1e9; draw(now); }
  }
  const wake = () => { if (!raf) { last = performance.now(); raf = requestAnimationFrame(tick); } };

  /* ---------- playing it ---------- */
  function strikeA(silent) {
    const now = performance.now(); struck = now; delta = 0; omega = 0; wake();
    if (silent) return;
    ring?.stop(); ring = Tone.strike(0, { loose: cents }); if (ring) sounded = true;
  }
  function strikeOther(semi, gain = .8, delay = 0) { Tone.strike(semi * 100, { gain, delay }); others.push({ n: semi, t: performance.now() + delay * 1000 }); wake(); }
  const vocal = b => b < 9.95 ? b.toFixed(1) : Math.round(b);
  function words() {
    const c = cents;
    if (tuned) return 'There. It was the piano. That’s one key; we’ll do the other 87 in about 90 minutes.';
    if (!touched) return 'One string in this A has slipped. Press the A, then turn the lever until the wobble stops.';
    if (c <= -50) return 'More than a quarter tone flat. A piano this low needs a pitch raise before it can be tuned.';
    if (c < -30) return 'Wrong way: that’s looser, so it’s further out. Turn it back to the right.';
    if (c < -12) return 'Hear the wobble? That’s one string arguing with its neighbours. Keep going.';
    if (c < -4) return 'Slower now. That’s the right direction.';
    if (c < -1) return 'Nearly. Wait for the last slow wave to go.';
    if (c <= 1) return 'Hold it there.';
    return 'Too far, it’s sharp now. Ease it back to the left.';
  }
  function show() {
    const b = Math.abs(beatsAt(cents)), s = words(), r = $('#cents'), a = Math.round(Math.abs(cents));
    if ($('#say').textContent !== s) $('#say').textContent = s;
    $('#beat').textContent = tuned ? '0' : vocal(b);
    r.value = Math.round(cents); r.setAttribute('aria-valuetext', tuned ? 'In tune, no wobble' : `${a} cents ${cents < 0 ? 'flat' : 'sharp'}, ${vocal(b)} wobbles a second`);
    $('#lever').style.transform = `rotate(${TRUE_AT + cents * TILT}deg)`;
    $('#again').hidden = !tuned; $('#loose').hidden = $('#tight').hidden = tuned;
    hero.classList.toggle('tuned', tuned);
    dispatchEvent(new CustomEvent('hero-tuned', { detail: { cents, tuned, touched } }));
    if (!raf) draw(performance.now());
  }
  function set(c) {
    const was = cents; cents = clamp(c, -60, 20); if (!touched) { touched = true; hero.classList.add('touched'); }
    if (tuned && Math.abs(cents) > 1) tuned = false;
    ring?.bend(cents);
    const now = performance.now();
    if (Math.abs(cents - was) > .02 && now - struck > 1300) strikeA(!sounded);   // a tuner keeps playing the note while turning
    clearTimeout(settle); if (Math.abs(cents) <= 1.3) settle = setTimeout(done, held ? 650 : 350);
    show();
  }
  function done() {
    if (tuned) return;
    cents = 0; tuned = true; ring?.bend(0); show();
    bloom = performance.now(); struck = bloom; delta = 0; omega = 0; wake();
    if (sounded) { ring?.stop(); ring = null; [[-12, 0, .5], [-5, .09, .4], [0, .18, .75], [4, .27, .35], [7, .36, .3]].forEach(([s, d, g]) => Tone.strike(s * 100, { gain: g, delay: d })); }
  }

  const lever = $('#lever'), grab = lever.querySelector('.grab'); let off = 0;
  const angle = e => { const b = hero.getBoundingClientRect(), [px, py] = G.pin(0, 1); return Math.atan2(e.clientX - b.left - px, -(e.clientY - b.top - py)) * 180 / Math.PI; };
  grab.addEventListener('pointerdown', e => { if (e.button) return; e.preventDefault(); grab.setPointerCapture(e.pointerId); held = true; off = angle(e) - cents * TILT; hero.classList.add('holding'); strikeA(!sounded); });
  grab.addEventListener('pointermove', e => { if (held) set((angle(e) - off) / TILT); });
  for (const n of ['pointerup', 'pointercancel']) grab.addEventListener(n, () => { held = false; hero.classList.remove('holding'); if (Math.abs(cents) <= 1.3 && !tuned) { clearTimeout(settle); done(); } });
  $('#cents').addEventListener('input', e => set(+e.target.value));
  $('#cents').addEventListener('focus', () => lever.classList.toggle('focus', $('#cents').matches(':focus-visible')));
  $('#cents').addEventListener('blur', () => lever.classList.remove('focus'));
  $('#loose').onclick = () => set(Math.round(cents) - 2); $('#tight').onclick = () => set(Math.round(cents) + 2);
  $('#again').onclick = () => { tuned = false; cents = -(14 + Math.round(Math.random() * 28)); set(cents); strikeA(!sounded); $('#keysa')?.focus({ preventScroll: true }); };
  $('#mute').onclick = e => { Tone.muted = !Tone.muted; if (Tone.muted) ring?.stop(); e.currentTarget.setAttribute('aria-pressed', Tone.muted); hero.classList.toggle('muted', Tone.muted); };
  hero.addEventListener('pointerdown', () => hero.classList.add('met'), { once: true });

  /* ---------- layout ---------- */
  function lay() {
    const b = hero.getBoundingClientRect(); W = b.width; H = b.height; D = Math.min(2, devicePixelRatio || 1);
    const small = W < 900, keysEl = $('#keys'), kh = keysEl.offsetHeight, fall = $('.fall').offsetHeight;
    ww = W / Math.max(7, Math.round(W / (small ? 74 : 104))); U = ww * 7 / 12; xa = Math.round(W * (W < 600 ? .57 : small ? .7 : .715));
    G = { small, fall: H - kh - fall, n0: -Math.ceil(xa / U) - 1, n1: Math.ceil((W - xa) / U) + 1, reach: small ? W * .5 : W * .27, fade: small ? .6 : .35, top: small ? .3 : .75, type: small ? .55 : 1, amp: small ? 11 : 20, slack: small ? .1 : .16, sw: small ? 1.1 : 1.5, r: Math.max(4, U * .125), ham: small ? 40 : 58, glow: small ? 190 : 340 };
    const ph = small ? 92 : 138, fh = small ? 15 : 24, gap = Math.min(9, U * .17);
    G.plate = G.fall - ph; G.felt = G.plate - fh; G.len = G.felt + 60;
    G.sx = (n, j) => xa + n * U + j * gap;
    G.pin = (n, j) => [xa + n * U + j * U * .27 + G.r, G.plate + ph * (.24 + (1 - j) * .26)];
    const [px, py] = G.pin(0, 1), words = $('.acts').getBoundingClientRect().bottom - b.top, L = clamp(small ? py - words + 58 : py - 170, 150, 372);
    G.quiet = words + 26;
    for (const c of [inside, live]) { c.width = W * D; c.height = H * D; }
    lever.style.cssText += `;left:${px}px;top:${py}px;--L:${L / 330}`;
    const a = (TRUE_AT - 24 * TILT) * Math.PI / 180; $('#nudge').classList.toggle('left', px + 128 > W); $('#nudge').style.cssText = `left:${px + Math.sin(a) * L * .84}px;top:${py - Math.cos(a) * L * .84}px`;
    hero.style.setProperty('--room', (xa - (small ? 0 : 90)) + 'px');
    buildKeys(keysEl, xa, ww, W, 'keys');
    const f = $('#keys2'), fw = f.clientWidth; buildKeys(f, Math.round(fw * .5), ww, fw, 'foot');
    paint(); show(); hero.classList.add('set');
  }
  keysOn($('#keys')); keysOn($('#keys2'));
  let lw = 0, lh = 0; const again = () => { const b = hero.getBoundingClientRect(); if (Math.abs(b.width - lw) > 1 || Math.abs(b.height - lh) > 1) { lw = b.width; lh = b.height; lay(); } };
  again(); new ResizeObserver(again).observe(hero); document.fonts?.ready.then(lay);
  document.addEventListener('visibilitychange', () => { if (document.hidden) ring?.stop(); });
  calm.addEventListener?.('change', lay);
  // One silent pluck on arrival, so the wobble is seen before a word is read. It dies away by itself.
  if (!calm.matches) setTimeout(() => { if (!touched && scrollY < 100) strikeA(true); }, 700);
  window.Piano = { set, strikeA, get state() { return { cents, tuned, touched, delta }; } };
})();
