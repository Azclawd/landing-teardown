/* Check your own piano, the visit, the booking, the goodbye. */
(() => {
  const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)], clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  // Put the address that receives bookings here (Formspree, Netlify, your own script). Empty means nothing is sent.
  const BOOKING_ENDPOINT = '';
  const TUNING = 75, RAISE = 45;

  /* ---------- check yours ---------- */
  const mine = $('#mine'), hint = $('#hint'); let reading = null, note = null, lastPlay = 0, byEar = false;
  const how = c => { const a = Math.abs(c); return a < 4 ? 'spot on' : a < 13 ? 'a whisker' : a < 21 ? 'about a sixth of the way' : a < 29 ? 'about a quarter of the way' : a < 42 ? 'about a third of the way' : a <= 50 ? 'nearly halfway' : a < 60 ? 'just over halfway' : a < 72 ? 'about two thirds of the way' : a < 88 ? 'most of the way' : 'all the way'; };
  function tell(c, src) {
    const raise = c < -50, lead = src === 'mic' ? 'Yours is' : src ? 'So it’s' : 'Suppose it’s';
    $('#mark').style.left = 12.9 + (c + 100) / 130 * 67.1 + '%';
    $('#bigkeys').classList.toggle('low', raise);
    $('#v-say').textContent = Math.abs(c) < 4 ? `${lead} in tune, or as near as makes no odds.` : c > 0 ? `${lead} a little sharp, which is above the true note.` : Math.abs(c) < 13 ? `${lead} a whisker flat.` : `${lead} ${how(c)} down to the next key.`;
    $('#v-cost').innerHTML = `£${TUNING}${raise ? `<small> + £${RAISE}</small>` : ''}`; $('#v-visits').textContent = raise ? 'two visits' : 'one visit';
    $('#v-note').textContent = raise ? 'More than a quarter tone flat, so it needs a pitch raise first, and that adds a visit.' : !src ? 'Slide the string to try another. Past the edge of the black key it’s more than a quarter tone flat, and that needs a pitch raise.' : Math.abs(c) < 4 ? 'If this key is true and it still sounds odd, try a few others. If they all pass, it may be you after all.' : 'One key is a clue, not a verdict. The rest may have moved more, or less.';
    mine.setAttribute('aria-valuetext', `${$('#v-say').textContent} £75${raise ? ' plus £45' : ''}, ${raise ? 'two visits' : 'one visit'}`);
    if (src) { reading = c; $('#carry').hidden = false; $('#carry').textContent = Math.abs(c) < 4 ? 'We’ll note that your A sounded true.' : `We’ll note that your A was ${Math.round(Math.abs(c))} cents ${c < 0 ? 'flat' : 'sharp'}. That suggests ${raise ? 'two visits, £75 plus £45' : 'one visit, £75'}.`; }
  }
  const playMine = () => { const n = performance.now(); if (n - lastPlay < 240) { note?.bend?.(0); return; } note?.stop(); note = Tone.strike(+mine.value); lastPlay = n; };
  mine.addEventListener('input', () => { tell(+mine.value, 'hand'); if (byEar) playMine(); });
  mine.addEventListener('pointerup', () => { if (byEar) { lastPlay = 0; playMine(); } });
  tell(+mine.value);
  const hear = $('#hear'), listen = $('#listen'), lab = listen.querySelector('span');
  hear.hidden = false; listen.hidden = !(navigator.mediaDevices?.getUserMedia);
  hear.onclick = () => { stopMic(); byEar = true; if (reading === null) { mine.value = 0; tell(0); } lastPlay = 0; playMine(); hear.textContent = 'Play ours again'; hint.textContent = 'Slide the string and we’ll play it. Stop when ours matches yours.'; };

  // Two steps: autocorrelation finds roughly which note it is, then the drift in the fundamental's phase gives cents.
  // Any A will do; other octaves are folded onto the A above middle C.
  function pitch(d, rate) {
    const lo = Math.floor(rate / 950), hi = Math.ceil(rate / 190), n = Math.min(4096, d.length - hi - 1), r = []; let e = 0, best = 0;
    for (let i = 0; i < n; i += 2) e += d[i] * d[i];
    if (Math.sqrt(e / (n / 2)) < .004) return null;
    for (let k = lo; k <= hi; k++) { let s = 0, m = 0; for (let i = 0; i < n; i += 2) { s += d[i] * d[i + k]; m += d[i + k] * d[i + k]; } r[k] = s / Math.sqrt(e * m || 1); }
    for (let k = lo + 1; k < hi; k++) if (r[k] > r[k - 1] && r[k] >= r[k + 1] && r[k] > best) best = r[k];
    if (best < .88) return null;
    let at = lo + 1; while (at < hi && !(r[at] > r[at - 1] && r[at] >= r[at + 1] && r[at] > best * .95)) at++;
    const f = rate / at, len = d.length >> 1, phase = from => { let re = 0, im = 0; for (let i = 0; i < len; i++) { const w = .5 - .5 * Math.cos(2 * Math.PI * i / len), a = 2 * Math.PI * f * (from + i) / rate; re += w * d[from + i] * Math.cos(a); im -= w * d[from + i] * Math.sin(a); } return Math.atan2(im, re); };
    const hop = len >> 1; let turn = phase(len) - phase(hop); turn -= 2 * Math.PI * Math.round(turn / (2 * Math.PI));
    const c = 1200 * Math.log2((f + turn * rate / (2 * Math.PI * (len - hop))) / 440);
    return c - 1200 * Math.round(c / 1200);
  }
  let mic = null;
  function stopMic() { if (!mic) return; cancelAnimationFrame(mic.raf); clearTimeout(mic.t); mic.stream.getTracks().forEach(t => t.stop()); mic.ctx.close(); mic = null; lab.textContent = 'Listen to my piano'; $('#bigkeys').classList.remove('hearing'); }
  listen.onclick = async () => {
    if (mic) { stopMic(); hint.textContent = 'Stopped.'; return; }
    byEar = false; note?.stop(); hint.textContent = 'Your browser will ask to use the microphone.';
    let stream; try { stream = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: false, noiseSuppression: false, autoGainControl: false } }); }
    catch { hint.textContent = 'No microphone, so match it by ear instead: press the other button and slide until ours sounds like yours.'; return; }
    const ctx = new (window.AudioContext || window.webkitAudioContext)(), an = ctx.createAnalyser(); an.fftSize = 8192; ctx.createMediaStreamSource(stream).connect(an);
    const buf = new Float32Array(an.fftSize), got = []; let miss = 0;
    mic = { stream, ctx }; lab.textContent = 'Stop listening'; hint.textContent = 'Listening. Play the A and let it ring.'; $('#bigkeys').classList.add('hearing');
    mic.t = setTimeout(() => { stopMic(); hint.textContent = 'Didn’t catch it. Move closer and try again, or match it by ear.'; }, 25000);
    const look = () => {
      an.getFloatTimeDomainData(buf); const c = pitch(buf, ctx.sampleRate);
      if (c === null) { got.length = 0; } else {
        got.push(c); if (got.length > 14) got.shift();
        const s = [...got].sort((a, b) => a - b), mid = s[s.length >> 1];
        if (Math.abs(mid) <= 130) { mine.value = clamp(Math.round(mid), -100, 30); tell(+mine.value, 'mic'); }
        else if (++miss > 25) { hint.textContent = 'That sounds like a different key. Try the A marked here.'; miss = 0; }
        if (got.length === 14 && s[11] - s[2] < 5 && Math.abs(mid) <= 130) { const v = clamp(Math.round(mid), -100, 30); stopMic(); tell(v, 'mic'); hint.textContent = `Got it: ${Math.abs(v) < 4 ? 'true' : Math.abs(v) + ' cents ' + (v < 0 ? 'flat' : 'sharp')}. The microphone is off again.`; return; }
      }
      mic.raf = requestAnimationFrame(look);
    };
    look();
  };

  /* ---------- the visit: 88 keys, settled by scrolling ---------- */
  const row = $('#row'), BL = new Set([1, 4, 6, 9, 11]), keys = []; let seed = 7, wn = 0; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647;
  for (let k = 0; k < 88; k++) { const black = BL.has(k % 12); keys.push({ black, u: black ? wn : wn + .5, dev: 26 + 17 * Math.sin(k * .21 + 1) + (rnd() - .5) * 52, at: Math.abs(k - 48) / 48, hand: 0 }); if (!black) wn++; }   // dev is in cents flat
  const STUCK = 63, tune = [48, 51, 55, 60, 55, 51, 48, 43, 46, 51, 55, 58, 55, 51, 46, 43], says = ['Sunk, and unevenly', 'Coming up to pitch', 'One key still sticks', 'Ready to play'];
  const ease = t => t * t * (3 - 2 * t); let was = -1, V = null, now = 0;
  function sizeRow() {
    const W = row.clientWidth, H = row.clientHeight, D = Math.min(2, devicePixelRatio || 1); row.width = W * D; row.height = H * D;
    const x = row.getContext('2d'), w = Math.max(W / 52, 15), kh = Math.min(H * .34, w * 5.4), top = H - kh - 6;      // small screens show the middle of the keyboard
    const g = (a, b, st) => { const q = x.createLinearGradient(0, a, 0, b); st.forEach(([o, c]) => q.addColorStop(o, c)); return q; };
    V = { W, H, D, x, w, kh, top, left: W / 2 - w * (W / 52 < 15 ? 29 : 26), line: 34, per: Math.min(2, (top - 80) / 75), iv: g(top, top + kh, [[0, '#cbb893'], [.16, '#f3e8d2'], [.88, '#fffaf0'], [.92, '#dccaa6'], [1, '#a88f64']]), hot: g(top, top + kh, [[0, '#a88032'], [.88, '#f0d488'], [1, '#a88032']]), eb: g(top, top + kh * .6, [[0, '#0b0404'], [.86, '#33211f'], [.9, '#5c4744'], [.93, '#120808'], [1, '#050202']]), felt: g(top - 13, top, [[0, '#6d1018'], [.4, '#b5232c'], [1, '#7c1219']]) }; was = -1;
  }
  function stage(p) {               // p runs 0 to 4, one per step
    if (!V || (Math.abs(p - was) < .002 && !keys.some(k => k.hand))) return; was = now = p;
    const { x, W, H, D, w, kh, top, left, line, per } = V, wave = clamp((p - .95) / .6, 0, 1) * 1.35, free = ease(clamp((p - 2.12) / .3, 0, 1)), playing = clamp((p - 3.08) / .85, 0, 1), pos = playing * (tune.length + 1);
    x.setTransform(D, 0, 0, D, 0, 0); x.clearRect(0, 0, W, H);
    x.fillStyle = 'rgba(201,162,74,.75)'; x.fillRect(0, line - .75, W, 1.5);
    keys.forEach((k, i) => {
      k.t = ease(clamp((wave - k.at) / .3, 0, 1)); k.px = left + k.u * w;
      const n = playing > 0 && playing < 1 ? tune.findIndex((v, q) => v === i && pos > q && pos < q + 1.6) : -1;
      k.down = Math.max(k.hand, n >= 0 ? Math.sin(clamp((pos - n) / 1.6, 0, 1) * Math.PI) : 0); k.sunk = i === STUCK ? 1 - free : 0;
      const y = line + k.dev * (1 - k.t) * per, ok = k.t > .97, hot = k.down > .12; k.y = y;
      if (k.px < -20 || k.px > W + 20) return;
      x.strokeStyle = 'rgba(0,0,0,.6)'; x.lineWidth = 2; x.beginPath(); x.moveTo(k.px + 3, y + 4); x.lineTo(k.px + 3, top); x.stroke();
      if (hot) { x.strokeStyle = `rgba(255,190,90,${.3 * k.down})`; x.lineWidth = 9; x.beginPath(); x.moveTo(k.px, y); x.lineTo(k.px, top); x.stroke(); }
      x.strokeStyle = hot ? '#fff6e0' : ok ? '#d9b65f' : `rgb(${224 - 8 * k.t},${84 + 90 * k.t},${70 + 26 * k.t})`; x.lineWidth = hot ? 2.4 : 1.5; x.beginPath(); x.moveTo(k.px, y); x.lineTo(k.px, top); x.stroke();
    });
    for (const k of keys) {              // the tuning pins ride on top
      if (k.px < -20 || k.px > W + 20) continue; const r = clamp(w * .2, 3, 5.4);
      x.fillStyle = 'rgba(0,0,0,.6)'; x.beginPath(); x.arc(k.px + 2.5, k.y + 3, r, 0, 7); x.fill();
      x.fillStyle = k.down > .12 ? '#fff6e0' : k.t > .97 ? '#e6c878' : '#e2574a'; x.beginPath(); x.arc(k.px, k.y, r, 0, 7); x.fill();
      x.fillStyle = 'rgba(43,13,13,.75)'; x.fillRect(k.px - r * .32, k.y - r * .32, r * .64, r * .64);
    }
    x.fillStyle = V.felt; x.fillRect(0, top - 13, W, 13);
    for (const k of keys) if (!k.black) { const dy = Math.max(k.down * 5, k.sunk * 9); x.save(); x.translate(k.px, dy); x.fillStyle = k.down > .12 ? V.hot : V.iv; x.beginPath(); x.roundRect(-w / 2 + .8, top, w - 1.6, kh - 6, [0, 0, 4, 4]); x.fill(); if (k.sunk > .02) { x.fillStyle = `rgba(148,25,42,${.42 * k.sunk})`; x.fill(); } x.restore(); }
    for (const k of keys) if (k.black) { const dy = k.down * 4, bw = w * .6; x.fillStyle = 'rgba(30,8,2,.45)'; x.beginPath(); x.roundRect(k.px - bw / 2 + 3, top, bw, kh * .6 + 4, [0, 0, 3, 3]); x.fill(); x.fillStyle = k.down > .12 ? V.hot : V.eb; x.beginPath(); x.roundRect(k.px - bw / 2, top + dy, bw, kh * .6, [0, 0, 3, 3]); x.fill(); }
    x.fillStyle = 'rgba(0,0,0,.5)'; x.fillRect(0, top, W, 3);
    const i = clamp(Math.floor(p), 0, 3), el = $('#stagesay'); if (el.textContent !== says[i]) el.textContent = says[i];
  }
  row.addEventListener('pointerdown', e => {
    const b = row.getBoundingClientRect(), mx = e.clientX - b.left, my = e.clientY - b.top; let best = null;
    for (const k of keys) { if (k.black && my > V.top + V.kh * .6) continue; const d = Math.abs(k.px - mx) - (k.black && my > V.top ? V.w * .3 : 0); if (!best || d < best.d) best = { k, d }; }
    const k = best.k, i = keys.indexOf(k); if (k.sunk > .5) { $('#stagesay').textContent = 'That’s the one that sticks'; return; }
    Tone.strike((i - 48) * 100 - k.dev * (1 - k.t), { gain: .9 }); k.hand = 1; stage(now); setTimeout(() => { k.hand = 0; was = -1; stage(now); }, 260);
  });
  sizeRow(); addEventListener('resize', () => { sizeRow(); follow(); });
  const lis = $$('.steps li');
  function follow() {
    const line = innerHeight * .86, tops = lis.map(l => l.getBoundingClientRect()); let p = 0;
    tops.forEach((r, i) => { if (line > r.top) p = i + clamp((line - r.top) / r.height, 0, .999); });
    stage(calm ? [0, 2, 2.9, 3.99][Math.floor(p)] : p);
  }
  let q = 0; addEventListener('scroll', () => { if (!q) q = requestAnimationFrame(() => { q = 0; follow(); $('.top').classList.toggle('stuck', scrollY > 40); }); }, { passive: true }); follow();

  /* ---------- the string under Ruth's words: brush it ---------- */
  { const wire = $('#wire'), path = wire.querySelector('path'); let a = 0, at = 600, raf = 0, px = null, t0 = 0;
    const move = t => { const e = a * Math.exp(-(t - t0) / 700), y = 40 + e * Math.cos((t - t0) * .045); path.setAttribute('d', `M0 40Q${at} ${40 + (y - 40) * 2} 1200 40`); raf = Math.abs(e) > .3 ? requestAnimationFrame(move) : 0; if (!raf) path.setAttribute('d', 'M0 40H1200'); };
    const pluck = e => { const b = wire.getBoundingClientRect(), y = e.clientY - b.top - b.height / 2; if (px !== null && Math.sign(px) !== Math.sign(y) && !calm) { a = 17 * Math.sign(y || 1); at = clamp((e.clientX - b.left) / b.width * 1200, 150, 1050); t0 = performance.now(); raf || (raf = requestAnimationFrame(move)); } px = y; };
    wire.addEventListener('pointermove', pluck); wire.addEventListener('pointerleave', () => px = null); wire.addEventListener('pointerdown', e => { px = -1; pluck({ clientX: e.clientX, clientY: 1e4 }); }); }

  /* ---------- booking ---------- */
  $('#offline').hidden = !!BOOKING_ENDPOINT;
  const form = $('#form'), panes = $$('.pane'), prog = $$('.prog li'); let step = 0;
  const NEAR = /\b(ludlow|church stretton|craven arms|clun|bishop'?s castle|cleobury( mortimer)?)\b/i, NEARPC = /^(sy8|sy6)\b/i, FAR = /\b(shrewsbury|telford|bridgnorth|much wenlock|oswestry|whitchurch|market drayton|newport|ellesmere|wem)\b/i;
  const place = v => { v = v.trim().replace(/[’`]/g, "'"); return NEAR.test(v) || NEARPC.test(v) ? 'in' : FAR.test(v) ? 'out' : ''; };
  $('#pc').addEventListener('input', e => { const w = place(e.target.value); $('#n-pc').textContent = w === 'in' ? 'Within 20 miles of Ludlow, so there’s no travel charge.' : w === 'out' ? 'That’s near or past the 20 mile line, so ask about travel when we ring.' : ''; });
  const box = $('#days'); box.textContent = ''; { const d = new Date(); let n = 0; while (n < 10) { d.setDate(d.getDate() + 1); if (d.getDay() % 6 === 0) continue; const f = o => d.toLocaleDateString('en-GB', o), l = document.createElement('label'); l.innerHTML = `<input type="radio" name="day" value="${f({ weekday: 'long', day: 'numeric', month: 'long' })}"><span><small>${f({ weekday: 'short' })}</small><b>${d.getDate()}</b><small>${f({ month: 'short' })}</small></span>`; box.append(l); n++; } }
  const val = n => form.elements[n]?.value?.trim() || '';
  const fail = (id, field, msg) => { $(id).textContent = msg; if (field) { field.setAttribute?.('aria-invalid', !!msg); if (msg) field.focus(); } return !msg; };
  const ok = [
    () => fail('#e-pc', $('#pc'), val('place') ? '' : 'Tell us the village or postcode so we know where to come.'),
    () => fail('#e-since', panes[1].querySelector('input'), val('since') ? '' : 'Pick the nearest. A guess is fine.'),
    () => fail('#e-day', box.querySelector('input'), val('day') ? '' : 'Pick a day. We’ll agree the time by phone.'),
    () => { const p = fail('#e-ph', $('#ph'), val('phone').replace(/\D/g, '').length >= 10 ? '' : 'Enter a phone number with the area code, so we can ring you.'); const n = fail('#e-nm', $('#nm'), val('name') ? '' : 'Tell us who to ask for.'); return p && n; }];
  function go(k, focus) { step = k; panes.forEach((e, i) => e.classList.toggle('on', i === k)); prog.forEach((e, i) => { e.classList.toggle('did', i < k); e.classList.toggle('now', i === k); }); if (focus) { (panes[k].querySelector('input:checked') || panes[k].querySelector('input')).focus({ preventScroll: true }); inView(); } }
  form.addEventListener('input', e => { const p = e.target.closest('.pane'); if (p) { e.target.removeAttribute('aria-invalid'); const m = e.target.type === 'radio' ? p.querySelector('.err') : $('#e-' + e.target.id); if (m) m.textContent = ''; } });
  const inView = () => { const t = form.getBoundingClientRect().top; if (t < 70 || t > innerHeight * .6) scrollTo({ top: t + scrollY - 90, behavior: calm ? 'auto' : 'smooth' }); };
  $$('.next').forEach(b => b.onclick = () => ok[step]() && go(step + 1, 1)); $$('.back').forEach(b => b.onclick = () => go(step - 1, 1));
  form.addEventListener('submit', async e => {
    e.preventDefault(); if (step < 3) return ok[step]() && go(step + 1, 1); if (!ok[3]()) return;
    const data = { place: val('place'), 'last tuned': val('since'), day: val('day'), name: val('name'), phone: val('phone') }; if (reading !== null) data['my A'] = Math.abs(reading) < 4 ? 'sounded true' : `${Math.abs(reading)} cents ${reading < 0 ? 'flat' : 'sharp'}`;
    let sent = false; if (BOOKING_ENDPOINT) { try { sent = (await fetch(BOOKING_ENDPOINT, { method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' }, body: JSON.stringify(data) })).ok; } catch { } }
    panes.forEach(p => p.classList.remove('on')); prog.forEach(p => p.classList.add('did')); prog.forEach(p => p.classList.remove('now'));
    if (!$('#doneh')) $('#done').insertAdjacentHTML('afterbegin', '<h3 id="doneh"></h3>');
    $('#doneh').textContent = sent ? 'Thank you. It’s with us.' : 'One last thing: ring us'; $('#donep').textContent = sent ? `We’ll ring ${data.phone} to agree a time on ${data.day}.` : 'This form can’t send bookings yet, so nothing has gone to us. Here’s what to tell us:';
    $('#donel').replaceChildren(...Object.entries(data).filter(([k]) => k !== 'phone' && k !== 'name').map(([k, v]) => { const l = document.createElement('li'); l.innerHTML = '<span></span><b></b>'; l.firstChild.textContent = k[0].toUpperCase() + k.slice(1); l.lastChild.textContent = v; return l; }));
    $('#donecall').hidden = sent; $('#done').hidden = false; $('#done').focus({ preventScroll: true }); inView();
  });
  go(0);

  /* ---------- the goodbye remembers what you did at the top ---------- */
  addEventListener('hero-tuned', e => {
    const { cents, tuned, touched } = e.detail, a = Math.round(Math.abs(cents));
    $('#parting').textContent = tuned ? 'You left the A in tune. Thank you.' : touched ? `You’ve left the A ${a} cents ${cents < 0 ? 'flat' : 'sharp'}. It’ll bother us.` : 'That A at the top is still out, by the way.'; $('#putright').hidden = tuned;
  });
  { const { cents, tuned, touched } = Piano.state; dispatchEvent(new CustomEvent('hero-tuned', { detail: { cents, tuned, touched } })); }
})();
