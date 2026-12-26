/* The living house. One function draws it, one function lights it. No libraries. */
(function () {
  const P = (x, y) => `${x.toFixed(1)} ${y.toFixed(1)}`;
  // Roof corners: ridge left, ridge right, eave right, eave left.
  const R = [[936, 352], [1364, 352], [1412, 506], [888, 506]];
  const on = (u, v) => { // point on the roof plane, 0..1 across and down
    const a = [R[0][0] + (R[1][0] - R[0][0]) * u, R[0][1]], b = [R[3][0] + (R[2][0] - R[3][0]) * u, R[3][1]];
    return [a[0] + (b[0] - a[0]) * v, a[1] + (b[1] - a[1]) * v];
  };
  const quad = (u0, v0, u1, v1) => `M${P(...on(u0, v0))}L${P(...on(u1, v0))}L${P(...on(u1, v1))}L${P(...on(u0, v1))}Z`;

  function panel(id, i) {
    const col = i % 5, row = i < 5 ? 0 : 1, w = .152, g = .012, u = .1 + col * (w + g), v = .1 + row * .42;
    let cells = '';
    for (let k = 1; k < 4; k++) cells += `M${P(...on(u + w * k / 4, v))}L${P(...on(u + w * k / 4, v + .39))}`;
    for (let k = 1; k < 5; k++) cells += `M${P(...on(u, v + .39 * k / 5))}L${P(...on(u + w, v + .39 * k / 5))}`;
    const q = quad(u, v, u + w, v + .39);
    return `<g class="pan" data-i="${i}"><path d="${q}" fill="#12305f" stroke="#c9d8e8" stroke-width="2"/><path d="${cells}" stroke="#2c5590" stroke-width="1" fill="none"/><path d="${q}" fill="url(#${id}-glint)"/></g>`;
  }
  const win = (x, y, w, h) => `<rect x="${x - 6}" y="${y - 6}" width="${w + 12}" height="${h + 12}" rx="2" fill="#fbfaf5"/><rect x="${x}" y="${y}" width="${w}" height="${h}" fill="#6f93ad"/><path d="M${x} ${y + h}L${x + w * .55} ${y}H${x + w * .8}L${x + w * .25} ${y + h}Z" fill="#fff" opacity=".22"/><path d="M${x + w / 2} ${y}V${y + h}M${x} ${y + h / 2}H${x + w}" stroke="#fbfaf5" stroke-width="5"/><rect x="${x - 10}" y="${y + h + 5}" width="${w + 20}" height="8" fill="#e8e4d8"/>`;
  const lit = (x, y, w, h, c) => `<g class="lit ${c}"><rect x="${x}" y="${y}" width="${w}" height="${h}" fill="#ffcf6b"/><rect x="${x}" y="${y}" width="${w}" height="${h}" fill="#ff9d2e" opacity=".22"/><path d="M${x} ${y}h${w * .2}q-3 ${h / 2} -${w * .1} ${h}h-${w * .1}zM${x + w} ${y}h-${w * .2}q3 ${h / 2} ${w * .1} ${h}h${w * .1}z" fill="#c25a2a" opacity=".55"/><path d="M${x + w / 2} ${y}V${y + h}M${x} ${y + h / 2}H${x + w}" stroke="#fff3d6" stroke-width="5"/></g>`;
  const tree = (x, y, s, a, b) => `<g transform="translate(${x} ${y}) scale(${s})"><path d="M-5 0C-3-30-4-50-2-80H5C4-50 5-30 9 0Z" fill="#5d4330"/><path d="M0-190C46-192 70-160 62-126C92-112 82-60 40-58C20-44-24-44-42-60C-84-62-88-112-60-126C-68-160-44-192 0-190Z" fill="${a}"/><path d="M0-190C46-192 70-160 62-126C92-112 82-60 40-58C30-52 16-48 2-48C40-70 44-130 0-190Z" fill="${b}"/></g>`;
  const oast = (x, y, s) => `<g transform="translate(${x} ${y}) scale(${s})"><path d="M-26 0V-40H26V0Z" fill="#a9604a"/><path d="M-30-40L-5-98H5L30-40Z" fill="#7a4535"/><path d="M-6-98L-3-120L12-112L6-98Z" fill="#fff"/><path d="M26 0V-30L58-52L90-30V0Z" fill="#9a5542"/></g>`;

  const LX = 1338, LY = 612; // battery
  const paths = {
    pv: `M1300 506V560H1360V${LY}`, house: `M${LX} 672H1290V690H1196`, grid: `M1384 640H1418V560L1530 474`
  };

  window.drawScene = function (svg, id, o) {
    o = o || {};
    let pans = ''; for (let i = 0; i < 10; i++) pans += panel(id, i);
    let boards = ''; for (let y = 520; y < 606; y += 12) boards += `M910 ${y}H1390`;
    let bricks = ''; for (let y = 618, k = 0; y < 730; y += 12, k++) { bricks += `M910 ${y}H1390`; for (let x = 920 + (k % 2) * 16; x < 1390; x += 32) bricks += `M${x} ${y}v12`; }
    let tiles = ''; for (let k = 1; k < 10; k++) tiles += `M${P(...on(0, k / 10))}L${P(...on(1, k / 10))}`;
    svg.innerHTML = `<defs>
<radialGradient id="${id}-glow"><stop offset="0" stop-color="#fff3c4" stop-opacity=".95"/><stop offset=".25" stop-color="#ffd166" stop-opacity=".5"/><stop offset="1" stop-color="#ffb21a" stop-opacity="0"/></radialGradient>
<radialGradient id="${id}-haze"><stop class="hz" offset="0"/><stop class="hz" offset="1" stop-opacity="0"/></radialGradient><radialGradient id="${id}-lamp"><stop offset="0" stop-color="#ffc65c" stop-opacity=".6"/><stop offset="1" stop-color="#ffb21a" stop-opacity="0"/></radialGradient>
<linearGradient id="${id}-glint" gradientUnits="userSpaceOnUse" x1="800" y1="340" x2="1000" y2="520"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".5"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<linearGradient id="${id}-lawn" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7fb04d"/><stop offset="1" stop-color="#4b7f33"/></linearGradient>
<filter id="${id}-tint" color-interpolation-filters="sRGB" x="0" y="0" width="100%" height="100%"><feColorMatrix type="matrix" values="1 0 0 0 0 0 1 0 0 0 0 0 1 0 0 0 0 0 1 0"/></filter>
<filter id="${id}-soft"><feGaussianBlur stdDeviation="9"/></filter></defs>
<ellipse class="haze" rx="900" ry="300" cy="640" fill="url(#${id}-haze)"/><g class="sunmoon"><g class="sun"><circle r="230" fill="url(#${id}-glow)"/><circle r="42" fill="#ffe08a"/><circle r="36" fill="#fff4cf"/></g><g class="moon"><circle r="26" fill="#eef4ff"/><circle cx="-8" cy="-6" r="5" fill="#cfdcf2"/><circle cx="7" cy="7" r="7" fill="#d6e2f5"/></g></g>
<g filter="url(#${id}-tint)"><g class="land">
<path d="M-400 712C-100 690 160 700 380 676S720 566 960 562S1300 530 1500 560S1860 590 2000 560V1300H-400Z" fill="#8fb7a0"/>
${oast(640, 622, .62)}
<path d="M-400 728C-100 700 200 706 420 694S820 630 1060 650S1600 620 2000 660V1300H-400Z" fill="#74a55f"/>
${tree(700, 716, .62, '#4f8f4a', '#3b7440')}${tree(790, 726, .82, '#5b9b4b', '#437e41')}${tree(1500, 734, .95, '#5b9b4b', '#3f7a40')}${tree(1590, 744, 1.15, '#4f8f4a', '#376d3b')}
<path d="M-400 726C0 706 500 712 860 722S1600 716 2000 724V1300H-400Z" fill="url(#${id}-lawn)"/>
<path class="shadow" d="" fill="#173a1f" opacity=".3" filter="url(#${id}-soft)"/>
<path d="M960 1200L1108 730H1172L1400 1200Z" fill="#d8cdb4"/><path d="M960 1200L1108 730H1117L990 1200ZM1400 1200L1172 730H1163L1368 1200Z" fill="#c2b595"/>
<path d="M1512 470V742" stroke="#6d5a48" stroke-width="9"/><path d="M1488 486H1552" stroke="#6d5a48" stroke-width="7"/><path d="M1530 474C1650 520 1800 520 2000 470" stroke="#3b4a5c" stroke-width="2" fill="none"/>
<g class="house"><path d="M1216 300h44v80h-44z" fill="#a4553c"/><path d="M1210 292h56v14h-56z" fill="#c7785b"/><path d="M1224 276h10v16h-10zM1242 276h10v16h-10z" fill="#c98a63"/>
<rect x="910" y="500" width="480" height="232" fill="#fbf7ec"/><path d="${boards}" stroke="#ded7c4" stroke-width="2"/><rect x="910" y="606" width="480" height="126" fill="#b9694d"/><path d="${bricks}" stroke="#a2583f" stroke-width="1.4"/>
<path d="M910 506H1390V524H910Z" fill="#0b1f3a" opacity=".16"/>
${win(950, 536, 72, 52)}${win(1064, 536, 72, 52)}${win(1178, 536, 72, 52)}${win(944, 630, 92, 66)}${win(1206, 630, 78, 66)}
<path d="M1094 622H1186V640H1094Z" fill="#fbfaf5"/><path d="M1108 640H1172V732H1108Z" fill="#0b4f97"/><path d="M1118 650H1162V680H1118Z" fill="#8fb4cf"/><circle cx="1163" cy="694" r="3.6" fill="#ffb21a"/><path d="M1096 728H1184V738H1096Z" fill="#d9d2c2"/>
<path d="M${R.map(p => P(...p)).join('L')}Z" fill="#a4553c"/><path d="${tiles}" stroke="#8b4531" stroke-width="2.4"/><path d="M930 346H1370V358H930Z" fill="#c7785b"/><path d="M884 504H1416V514H884Z" fill="#e9e3d2"/>
<g class="rails" stroke="#dfe6ee" stroke-width="5"><path d="M${P(...on(.08, .2))}L${P(...on(.94, .2))}M${P(...on(.08, .4))}L${P(...on(.94, .4))}M${P(...on(.08, .62))}L${P(...on(.94, .62))}M${P(...on(.08, .82))}L${P(...on(.94, .82))}"/></g>
<g class="pans">${pans}</g>
<g class="batt"><rect x="${LX - 2}" y="${LY - 2}" width="50" height="88" rx="7" fill="#dde5ec"/><rect x="${LX}" y="${LY}" width="46" height="84" rx="6" fill="#f8fbfd"/><rect x="${LX + 9}" y="${LY + 14}" width="28" height="56" rx="3" fill="#16294a"/></g></g>
<path d="M880 736q14-34 34-8q12-28 32 0q18-20 26 8zM1300 738q14-34 34-8q12-28 32 0q18-20 26 8z" fill="#3f7a40"/>
<g class="scaf" stroke-linecap="square"><path d="M868 330V742M1010 330V742M1150 330V742M1290 330V742M1432 330V742" stroke="#93a1ae" stroke-width="8"/><path d="M856 520H1444M856 640H1444M856 420H900M1400 420H1444" stroke="#aab6c1" stroke-width="7"/><path d="M856 528H1444" stroke="#c99a54" stroke-width="11"/><path d="M868 640L1010 528M1290 528L1432 640" stroke="#93a1ae" stroke-width="5"/></g>
</g></g>
<g class="emit"><ellipse class="spill" cx="1130" cy="744" rx="330" ry="74" fill="url(#${id}-lamp)"/>
${lit(950, 536, 72, 52, 'a')}${lit(1064, 536, 72, 52, 'b')}${lit(1178, 536, 72, 52, 'c')}${lit(944, 630, 92, 66, 'd')}${lit(1206, 630, 78, 66, 'd')}
<path class="cat d lit" d="M1232 696v-17l4-9 6 5h6l6-5 4 9q9 8 6 17z" fill="#3a2418"/>
<g class="battfill"><rect class="lvl" x="${LX + 11}" y="${LY + 16}" width="24" height="52" rx="2" fill="#ffb21a"/></g>
<g class="wires" fill="none" stroke-linecap="round"><path class="w pv" d="${paths.pv}" stroke="#ffd45c"/><path class="w house" d="${paths.house}" stroke="#ffd45c"/><path class="w grid" d="${paths.grid}" stroke="#9fd0ff"/></g></g>`;
    const q = s => svg.querySelector(s), S = {
      sun: q('.sun'), haze: q('.haze'), hz: [...svg.querySelectorAll('.hz')], moon: q('.moon'), tint: q(`#${id}-tint feColorMatrix`), glint: q(`#${id}-glint`), shadow: q('.shadow'), lvl: q('.lvl'), spill: q('.spill'),
      lit: [...svg.querySelectorAll('.lit')], pv: q('.w.pv'), house: q('.w.house'), grid: q('.w.grid'), emit: q('.emit'), pans: [...svg.querySelectorAll('.pan')],
      scaf: q('.scaf'), rails: q('.rails'), batt: q('.batt'), battfill: q('.battfill')
    };
    S.scaf.style.display = o.build ? '' : 'none';
    return S;
  };

  // ---- light -------------------------------------------------------------
  const KEYS = [ // hour as a share of daylight: sky top, middle, horizon, land tint
    [-.30, [6, 13, 32], [14, 30, 64], [30, 54, 96], [.20, .27, .50]],
    [-.10, [14, 28, 70], [58, 46, 110], [176, 98, 112], [.36, .38, .62]],
    [.02, [24, 58, 122], [106, 78, 142], [255, 158, 94], [.86, .66, .62]],
    [.16, [12, 80, 154], [38, 112, 186], [186, 220, 240], [1, .95, .86]],
    [.50, [10, 76, 150], [34, 110, 188], [150, 208, 244], [1.03, 1.02, 1]],
    [.84, [12, 74, 146], [44, 102, 176], [255, 212, 150], [1.04, .92, .78]],
    [.98, [22, 42, 100], [122, 62, 124], [255, 126, 62], [.88, .60, .54]],
    [1.10, [12, 24, 62], [52, 42, 104], [150, 80, 110], [.36, .37, .60]],
    [1.30, [6, 13, 32], [14, 30, 64], [30, 54, 96], [.20, .27, .50]]];
  const mix = (a, b, p) => a.map((x, i) => x + (b[i] - x) * p);
  window.skyAt = function (k) { // k = share of daylight passed; below 0 and above 1 is night
    k = Math.max(-.3, Math.min(1.3, k)); let i = 0; while (i < KEYS.length - 2 && k > KEYS[i + 1][0]) i++;
    const a = KEYS[i], b = KEYS[i + 1], p = Math.max(0, Math.min(1, (k - a[0]) / (b[0] - a[0])));
    return { top: mix(a[1], b[1], p), mid: mix(a[2], b[2], p), low: mix(a[3], b[3], p), tint: mix(a[4], b[4], p) };
  };
  window.lightScene = function (S, k, night, low) { // low = how low the sun rides, 0 in June, 1 in December
    const c = skyAt(k), [r, g, b] = c.tint, a = Math.PI * k;
    const sx = 1125 - Math.cos(a) * 335, sy = 640 - Math.sin(a) * ((S.arc || 405) - low * (S.arc ? 60 : 105));
    S.sun.setAttribute('transform', `translate(${sx.toFixed(1)} ${sy.toFixed(1)})`); const lowc = `rgb(${c.low.map(Math.round).join(',')})`; S.hz.forEach(e => e.setAttribute('stop-color', lowc)); S.haze.setAttribute('cx', sx.toFixed(0)); S.sun.style.opacity = k > -.06 && k < 1.06 ? 1 : 0;
    const m = (k > 1 ? k - 1 : k + 1) ; S.moon.setAttribute('transform', `translate(${(822 + (k > .5 ? k - 1 : k + .6) * 110).toFixed(1)} ${(255 - low * 10).toFixed(1)})`); S.moon.style.opacity = night;
    S.tint.setAttribute('values', `${r.toFixed(3)} 0 0 0 0 0 ${g.toFixed(3)} 0 0 0 0 0 ${b.toFixed(3)} 0 0 0 0 0 1 0`);
    const gx = 700 + k * 760; S.glint.setAttribute('x1', gx - 90); S.glint.setAttribute('x2', gx + 110);
    const up = Math.max(0, Math.sin(a)), lean = Math.max(-560, Math.min(560, (1150 - sx) * .42 / Math.max(.32, up)));
    S.shadow.setAttribute('d', `M905 734H1395L${1375 + lean} ${734 + 34 + 22 * up}H${925 + lean}Z`); S.shadow.style.opacity = k > 0 && k < 1 ? .34 * Math.min(1, up * 3) : 0;
    S.lit.forEach(e => { const n = e.classList.contains('a') ? .72 : e.classList.contains('c') ? .5 : .3; e.style.opacity = Math.max(0, Math.min(1, (night - n) * 5)); });
    S.spill.style.opacity = Math.max(0, night - .3) * 1.3;
    return c;
  };
})();
