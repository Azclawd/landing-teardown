(function () {
  const $ = id => document.getElementById(id), root = document.documentElement; root.classList.add('js');
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches, clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const num = n => Math.round(n).toLocaleString('en-GB');

  /* ---- one day, simulated in five-minute steps -------------------------- */
  const KWP = 4.3, CAP = 8, SUN = { jun: [4.75, 21.25, .82, 0], dec: [8, 15.9, .30, 1] }; // sunrise, sunset, peak share, low sun
  const bump = (h, c, w, a) => a * Math.exp(-((h - c) ** 2) / (2 * w * w));
  const load = h => .28 + bump(h, 7.4, .7, 1.5) + bump(h, 12.6, .7, .55) + bump(h, 18.6, 1.2, 2) + bump(h, 21.2, 1, .7);
  function day(season, battery) {
    const [a, b, peak] = SUN[season], out = []; let soc = battery ? CAP * .3 : 0, bought = 0;
    for (let loop = 0; loop < 3; loop++) { bought = 0; for (let i = 0; i < 288; i++) {
      const h = i / 12, d = clamp((h - a) / (b - a)), pv = d > 0 && d < 1 ? KWP * peak * Math.sin(Math.PI * d) ** 1.35 : 0, l = load(h);
      let net = pv - l, flow = 0;
      if (battery) { flow = net > 0 ? Math.min(net, 3.6, (CAP - soc) * 12) : -Math.min(-net, 3.6, soc * 12); soc += flow / 12; }
      const grid = net - flow; if (grid < 0) bought -= grid / 12;
      if (loop === 2) out.push({ h, pv, load: l, soc: battery ? soc / CAP : 0, flow, grid });
    } }
    out.bought = bought; return out;
  }
  const memo = {}, get = (s, b) => memo[s + b] || (memo[s + b] = day(s, b));

  /* ---- hero -------------------------------------------------------------- */
  const hero = document.querySelector('.hero'), svg = $('scene'), S = drawScene(svg, 'h'), T = $('time');
  const frame = () => { const w = svg.clientWidth, h = svg.clientHeight, small = innerWidth <= 760; S.arc = small ? 332 : 0;
    if (small) { svg.setAttribute('viewBox', '866 268 580 500'); svg.setAttribute('preserveAspectRatio', 'xMidYMax slice'); }
    else { const r = w / h, vh = 900, vw = vh * r; svg.setAttribute('viewBox', `${(1500 - vw + 40).toFixed(0)} 138 ${vw.toFixed(0)} ${vh}`); svg.setAttribute('preserveAspectRatio', 'xMidYMid slice'); } };
  frame(); addEventListener('resize', () => { frame(); show(at); });
  const css = c => `rgb(${c.map(Math.round).join(',')})`, hhmm = m => `${String(Math.floor(m / 60) % 24).padStart(2, '0')}:${String(Math.floor(m % 60)).padStart(2, '0')}`;
  const state = { season: 'jun', bat: true };
  function sentence(d, m) {
    const t = `At ${hhmm(m)} `, sunUp = d.pv > .12, bat = state.bat;
    if (sunUp && d.pv >= d.load) return t + (bat && d.flow > .05 ? 'the roof runs the house and fills the battery.' : bat && d.soc > .97 ? 'the battery is full, so the spare power goes to the grid.' : 'the roof runs the house and sends the rest to the grid.');
    if (d.grid > -.04) return t + (sunUp ? 'the battery tops up what the roof can’t cover.' : 'the house is running on stored sunshine.');
    if (sunUp) return t + 'the roof helps, but the grid does most of the work.';
    return t + (bat ? 'the battery is empty, so the house buys from the grid.' : 'it’s dark, so everything comes from the grid.');
  }
  function show(m) {
    const D = get(state.season, state.bat), i = Math.floor(m / 5) % 288, d = D[i], [a, b, , low] = SUN[state.season], k = (m / 60 - a) / (b - a), kk = k < -.3 ? -.3 : k > 1.3 ? 1.3 : k;
    const night = clamp(k < .5 ? (.05 - k) / .12 : (k - .95) / .12), c = lightScene(S, kk, night, low);
    hero.style.setProperty('--top', css(c.top)); hero.style.setProperty('--mid', css(c.mid)); hero.style.setProperty('--low', css(c.low)); hero.style.setProperty('--night', night);
    S.lvl.style.transform = `scaleY(${Math.max(.03, d.soc)})`; S.battfill.style.opacity = S.batt.style.opacity = state.bat ? 1 : 0;
    S.pv.style.opacity = d.pv > .05 ? 1 : 0; S.house.style.opacity = d.load > .05 ? 1 : 0; S.grid.style.opacity = Math.abs(d.grid) > .05 ? 1 : 0;
    S.dir = d.grid > 0 ? -1 : 1;
    $('clock').textContent = hhmm(m); $('say').textContent = sentence(d, m);
    $('n-pv').textContent = d.pv.toFixed(1); $('n-load').textContent = d.load.toFixed(1); $('n-bat').textContent = state.bat ? Math.round(d.soc * 100) + '%' : 'none'; $('n-grid').textContent = D.bought.toFixed(1);
    T.setAttribute('aria-valuetext', sentence(d, m));
  }
  let at = +T.value, fresh = true, playing = false, last = 0, off = 0, seen = true;
  const icon = () => { $('playicon').setAttribute('d', playing ? 'M7 5h4v14H7zM14 5h4v14h-4z' : 'M8 5l11 7-11 7z'); $('play').setAttribute('aria-label', playing ? 'Pause the day' : 'Play the day'); };
  function step(dt) { // dt in seconds
    if (playing) { at += dt * 118; if (at >= 1435) { at = 1435; playing = false; icon(); } T.value = at; show(at); }
    off -= dt * 34; S.pv.style.strokeDashoffset = S.house.style.strokeDashoffset = off; S.grid.style.strokeDashoffset = off * (S.dir === 1 ? -1 : 1);
  }
  function loop(now) { const dt = Math.min(.05, (now - last) / 1000 || 0); last = now; if (seen && !document.hidden) step(dt); requestAnimationFrame(loop); }
  T.addEventListener('input', () => { playing = fresh = false; icon(); at = +T.value; show(at); });
  // The sun itself can be dragged, not only the slider.
  const sunEl = S.sun; let held = false;
  sunEl.addEventListener('pointerdown', e => { held = true; playing = fresh = false; icon(); svg.setPointerCapture(e.pointerId); e.preventDefault(); });
  svg.addEventListener('pointermove', e => { if (!held) return; const p = new DOMPoint(e.clientX, e.clientY).matrixTransform(svg.getScreenCTM().inverse()), [a, b] = SUN[state.season], k = Math.acos(clamp((1125 - p.x) / 335, -1, 1)) / Math.PI; at = clamp((a + k * (b - a)) * 60, 0, 1439); T.value = at; show(at); });
  ['pointerup', 'pointercancel'].forEach(n => svg.addEventListener(n, () => { held = false; }));
  $('play').addEventListener('click', () => { if (!playing && (fresh || at > 1400)) at = 240; fresh = false; playing = !playing; icon(); });
  document.querySelectorAll('[name=season]').forEach(r => r.addEventListener('change', () => { state.season = r.value; show(at); }));
  $('hasbat').addEventListener('change', e => { state.bat = e.target.checked; show(at); });
  new IntersectionObserver(e => { seen = e[0].isIntersecting; }).observe(hero);
  show(at); if (!calm) requestAnimationFrame(loop);

  /* ---- roof calculator ---------------------------------------------------- */
  const YIELD = [560, 640, 790, 910, 960, 910, 790, 640, 560], NAMES = ['north', 'north-east', 'east', 'south-east', 'south', 'south-west', 'west', 'north-west'];
  const face = $('face'), panels = $('panels'), use = $('use'); let shown = { made: 0, cost: 0 }, raf = 0, plan = '', touched = false;
  const fill = e => e.style.setProperty('--f', (e.value - e.min) / (e.max - e.min) * 100 + '%');
  function roll(to) { cancelAnimationFrame(raf); const from = { ...shown }, t0 = performance.now(), run = now => { const p = calm ? 1 : clamp((now - t0) / 420), q = 1 - (1 - p) ** 3; shown = { made: from.made + (to.made - from.made) * q, cost: from.cost + (to.cost - from.cost) * q }; $('r-made').textContent = num(shown.made); $('r-cost').textContent = '£' + num(Math.round(shown.cost / 10) * 10); if (p < 1) raf = requestAnimationFrame(run); }; run(t0); }
  function calc() {
    const f = +face.value, n = +panels.value, u = +use.value, bat = $('wantbat').checked, i = Math.floor(f / 45), p = f / 45 - i, made = n * .43 * (YIELD[i] + (YIELD[i + 1] - YIELD[i]) * p), cost = 3200 + n * 290 + (bat ? 3400 : 0), share = made / u;
    [face, panels, use].forEach(fill);
    $('plan').setAttribute('transform', `rotate(${f - 180})`); $('o-face').textContent = NAMES[Math.round(f / 45) % 8]; $('o-panels').textContent = n; $('o-use').textContent = num(u) + ' kWh';
    face.setAttribute('aria-valuetext', NAMES[Math.round(f / 45) % 8]);
    const cols = Math.ceil(n / 2), w = 116 / 9; plan = ''; for (let k = 0; k < n; k++) plan += `<rect x="${(-(cols * w) / 2 + (k % cols) * w + 1).toFixed(1)}" y="${k < cols ? 7 : 28}" width="${(w - 2).toFixed(1)}" height="18" rx="1.5" fill="#12305f" stroke="#c9d8e8"/>`; $('planpanels').innerHTML = plan;
    const top = Math.max(made, u) * 1.12; $('r-bar').style.width = made / top * 100 + '%'; $('r-use').style.left = u / top * 100 + '%'; $('r-use').classList.toggle('flip', u / top > .55);
    const each = made / n / .43, less = Math.round((1 - each / 960) * 100); $('r-split').textContent = bat ? `guide price, fitted. £${num(cost - 3400)} without the battery` : 'guide price, fitted';
    $('r-say').textContent = each < 700 ? `Facing ${NAMES[Math.round(f / 45) % 8]}, each panel makes about ${less}% less than one facing south. We’d probably advise against it.` : share > 1.6 ? 'Far more than you use. Fewer panels would do.' : share >= 1 ? 'More than you use in a year.' : `About ${Math.round(share * 100)}% of what you use in a year.`;
    if (touched) $('carry').textContent = `We’ll bring your numbers: ${n} panels facing ${NAMES[Math.round(f / 45) % 8]}, ${bat ? 'with' : 'without'} a battery.`;
    roll({ made, cost });
  }
  [face, panels, use, $('wantbat')].forEach(e => e.addEventListener('input', () => { touched = true; calc(); })); calc();
  const dial = $('dial'); let grab = null;
  const ang = e => { const r = dial.getBoundingClientRect(); return Math.atan2(e.clientY - r.top - r.height / 2, e.clientX - r.left - r.width / 2) * 180 / Math.PI; };
  dial.addEventListener('pointerdown', e => { grab = ang(e) - +face.value; dial.setPointerCapture(e.pointerId); });
  dial.addEventListener('pointermove', e => { if (grab === null) return; face.value = (Math.round((ang(e) - grab) / 5) * 5 % 360 + 360) % 360; touched = true; calc(); });
  ['pointerup', 'pointercancel'].forEach(n => dial.addEventListener(n, () => { grab = null; }));

  /* ---- install, told by scrolling ----------------------------------------- */
  const B = drawScene($('build'), 'b', { build: true }); $('build').setAttribute('viewBox', '800 230 700 590'); $('build').setAttribute('preserveAspectRatio', 'xMidYMid slice');
  lightScene(B, .36, 0, 0); B.sun.style.opacity = 0; [B.pv, B.house].forEach(e => e.classList.add('flow'));
  const steps = [...document.querySelectorAll('.step')];
  function stage(n) { steps.forEach((s, i) => s.classList.toggle('on', i === n - 1));
    B.scaf.style.opacity = n === 2 || n === 3 ? 1 : 0; B.scaf.style.transform = n === 1 ? 'translateY(60px)' : 'none'; B.rails.style.opacity = n >= 2 ? 1 : 0;
    B.pans.forEach((p, i) => { p.style.transitionDelay = calm ? '0s' : (n >= 3 ? i * .07 : (9 - i) * .03) + 's'; p.style.opacity = n >= 3 ? 1 : 0; p.style.transform = n >= 3 ? 'none' : 'translate(0,-90px)'; });
    B.batt.style.opacity = B.battfill.style.opacity = n >= 4 ? 1 : 0; B.batt.style.transform = n >= 4 ? 'none' : 'translateY(16px)'; B.lvl.style.transform = 'scaleY(.62)'; B.pv.style.opacity = B.house.style.opacity = n >= 4 ? 1 : 0; B.grid.style.opacity = 0; }
  stage(1);
  const mark = () => { const y = innerHeight * (innerWidth <= 760 ? .72 : .5); let n = 1; steps.forEach((s, i) => { if (s.getBoundingClientRect().top < y) n = i + 1; }); if (mark.n !== n) { mark.n = n; stage(n); } $('top').classList.toggle('solid', scrollY > hero.offsetHeight - 90 || (innerWidth <= 760 && scrollY > 30)); };
  addEventListener('scroll', mark, { passive: true }); addEventListener('resize', mark); mark();

  /* ---- real homes --------------------------------------------------------- */
  const M = 'JFMAMJJASOND', JOBS = [
    { v: [102, 171, 318, 452, 548, 561, 556, 487, 365, 241, 126, 83], t: 'Ten panels facing south, on a 1930s semi.', n: 'December made 83 kWh. June made 561.' },
    { v: [88, 158, 330, 508, 640, 668, 655, 552, 396, 238, 108, 66], t: 'Fourteen panels, split between east and west.', n: 'Less at midday, more at breakfast and teatime.' },
    { v: [24, 45, 95, 148, 190, 201, 196, 160, 109, 62, 28, 17], t: 'Six panels facing north-east, with a tall oak behind.', n: 'We advised against this one. The owner wanted it anyway.' }];
  const chart = $('chart'); chart.innerHTML = [...M].map(m => `<div><em></em><i style="height:0"></i><span>${m}</span></div>`).join('');
  const tabs = [0, 1, 2].map(i => $('t' + i));
  function job(i) { tabs.forEach((t, k) => { t.setAttribute('aria-selected', k === i); t.tabIndex = k === i ? 0 : -1; }); $('job').setAttribute('aria-labelledby', 't' + i);
    const J = JOBS[i], sum = J.v.reduce((a, b) => a + b); [...chart.children].forEach((c, k) => { c.children[0].textContent = J.v[k]; c.children[1].style.height = J.v[k] / 680 * 82 + '%'; });
    chart.setAttribute('aria-label', `Electricity made each month in kWh, January to December: ${J.v.join(', ')}`); $('j-made').textContent = num(sum); $('j-text').textContent = J.t; $('j-note').textContent = J.n; }
  tabs.forEach((t, i) => { t.addEventListener('click', () => job(i)); t.addEventListener('keydown', e => { const d = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (d) { const n = (i + d + 3) % 3; job(n); tabs[n].focus(); } }); }); job(0);

  /* ---- survey form -------------------------------------------------------- */
  const form = $('form'), panes = [...form.querySelectorAll('.pane')], bars = [...form.querySelectorAll('.prog li')]; let pane = 0;
  const go = (n, focus) => { pane = n; panes.forEach((p, i) => p.classList.toggle('on', i === n)); bars.forEach((b, i) => b.classList.toggle('on', i <= n)); if (focus) panes[n].querySelector('input').focus({ preventScroll: true }); }; go(0);
  const d0 = new Date(); let html = '', c = 0; for (let k = 3; c < 6; k++) { const d = new Date(d0.getTime() + k * 864e5); const mmdd = (d.getMonth() + 1) * 100 + d.getDate(); if (d.getDay() % 6 === 0 || mmdd > 1223 || mmdd < 104) continue; const day = d.toLocaleDateString('en-GB', { weekday: 'long' }), dt = d.toLocaleDateString('en-GB', { day: 'numeric', month: 'short' }); html += `<label><input type="radio" name="day" value="${day} ${dt}"><span>${day}<b>${dt}</b></span></label>`; c++; } $('days').innerHTML = html;
  const bad = (id, msg) => { $('e-' + id).textContent = msg; const el = $(id); if (el) { el.setAttribute('aria-invalid', !!msg); el.setAttribute('aria-describedby', 'e-' + id); if (msg) el.focus(); } return !msg; };
  const AREA = /^(CT|ME|TN|DA|BN|RH|PO)\d/i, pcErr = v => !/^[A-Z]{1,2}\d[A-Z\d]?\s*\d[A-Z]{2}$/i.test(v) ? 'Enter a full postcode, like CT5 1AB.' : AREA.test(v) ? '' : 'Sorry, we only work in Kent and Sussex.';
  const ok = [() => bad('pc', pcErr($('pc').value.trim())), () => bad('day', form.day.value ? '' : 'Pick a day.'), () => { const p = bad('ph', $('ph').value.replace(/\D/g, '').length >= 10 ? '' : 'Enter a phone number with the area code.'); return bad('nm', $('nm').value.trim().length > 1 ? '' : 'Enter your name.') && p; }];
  form.querySelectorAll('.next').forEach(b => b.addEventListener('click', () => { if (ok[pane]()) go(pane + 1, true); }));
  form.querySelectorAll('.back').forEach(b => b.addEventListener('click', () => go(pane - 1, true)));
  form.addEventListener('submit', e => { e.preventDefault(); if (pane < 2) { if (ok[pane]()) go(pane + 1, true); return; } if (!ok[2]()) return; panes.forEach(p => p.classList.remove('on')); $('donep').textContent = `A real site would now book ${form.day.value}, ${form.part.value}, for ${$('pc').value.toUpperCase()}. Sunnock Solar is fictional, so nothing was sent or saved.`; $('done').hidden = false; $('done').focus(); });

  /* ---- entrances and nav state -------------------------------------------- */
  const rise = document.querySelectorAll('.head,.calc,.job,blockquote,.faq .grid>*,.survey .grid>*'); rise.forEach(e => { if (e.getBoundingClientRect().top > innerHeight) e.classList.add('rise'); });
  const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('seen'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -8% 0px' }); rise.forEach(e => io.observe(e));
  const nav = [...document.querySelectorAll('.top nav a')], io2 = new IntersectionObserver(es => es.forEach(e => { const a = nav.find(n => n.hash === '#' + e.target.id); if (a) e.isIntersecting ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current'); }), { rootMargin: '-45% 0px -50% 0px' }); document.querySelectorAll('main section[id]').forEach(s => io2.observe(s));
  window.sunnock = { show: m => { playing = false; at = m; T.value = m; show(m); }, step, state };
})();
