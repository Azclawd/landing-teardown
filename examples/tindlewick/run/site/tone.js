/* The sound of one piano string, made from scratch. Nothing plays until the visitor presses a key. */
window.Tone = (() => {
  let ctx, bus, buf, muted = false;
  const A4 = 440, ratio = cents => 2 ** (cents / 1200);

  // Partials of a struck string: slightly stretched, quieter where the hammer lands, each dying at its own speed.
  function render(rate) {
    const len = Math.floor(rate * 5.5), b = new Float32Array(len), B = 0.0005;
    for (let n = 1; n <= 14; n++) {
      const f = n * A4 * Math.sqrt(1 + B * n * n), w = 2 * Math.PI * f / rate;
      if (f > rate / 2.2) break;
      const amp = Math.abs(Math.sin(n * Math.PI * .121)) / n ** 1.25, tau = 1.9 / (1 + .32 * (n - 1));
      for (let i = 0; i < len; i++) {
        const t = i / rate;
        b[i] += amp * (.62 * Math.exp(-t / (tau * .45)) + .38 * Math.exp(-t / (tau * 1.7))) * Math.sin(w * i);
      }
    }
    let lp = 0;                                   // the felt landing
    for (let i = 0; i < rate * .06; i++) { const t = i / rate; lp += .12 * ((Math.random() * 2 - 1) - lp); b[i] += .5 * lp * Math.exp(-t / .012) + .09 * Math.sin(2 * Math.PI * 130 * t) * Math.exp(-t / .02); }
    let peak = 0;
    for (let i = 0; i < len; i++) { b[i] *= Math.min(1, i / (rate * .0025)) * Math.min(1, (len - i) / (rate * .4)); peak = Math.max(peak, Math.abs(b[i])); }
    for (let i = 0; i < len; i++) b[i] /= peak;
    return b;
  }
  function room(c) {
    const n = Math.floor(c.sampleRate * 1.3), ir = c.createBuffer(2, n, c.sampleRate);
    for (let ch = 0; ch < 2; ch++) { const d = ir.getChannelData(ch); let lp = 0; for (let i = 0; i < n; i++) { lp += .35 * ((Math.random() * 2 - 1) - lp); d[i] = lp * Math.exp(-i / (c.sampleRate * .28)); } }
    return ir;
  }
  function wire(c) {
    const out = c.createGain(), dry = c.createGain(), wet = c.createGain(), v = c.createConvolver(), comp = c.createDynamicsCompressor();
    comp.threshold.value = -9; comp.ratio.value = 4; comp.attack.value = .004;
    out.gain.value = .85; dry.gain.value = .9; wet.gain.value = .3; v.buffer = room(c);
    out.connect(dry).connect(comp); out.connect(v).connect(wet).connect(comp); comp.connect(c.destination);
    const data = render(c.sampleRate), b = c.createBuffer(1, data.length, c.sampleRate); b.copyToChannel(data, 0);
    return { out, b };
  }
  function wake() {                              // only ever called from a press
    const C = window.AudioContext || window.webkitAudioContext;
    if (!C) return false;
    if (!ctx) { ctx = new C(); ({ out: bus, b: buf } = wire(ctx)); }
    if (ctx.state === 'suspended') ctx.resume();
    return true;
  }
  function string(c, b, to, cents, gain, at) {
    const s = c.createBufferSource(), g = c.createGain();
    s.buffer = b; s.playbackRate.value = ratio(cents); g.gain.value = gain; s.connect(g).connect(to); s.start(at);
    return { s, g };
  }
  // One key is three strings: two that agree, and one that may not.
  function strike(cents = 0, { loose = null, gain = 1, delay = 0 } = {}) {
    if (muted || !wake()) return null;
    const t = ctx.currentTime + delay, a = string(ctx, buf, bus, cents, (loose === null ? .85 : .45) * gain, t);
    const l = loose === null ? null : string(ctx, buf, bus, cents + loose, .45 * gain, t);
    return {
      bend(c) { if (l) l.s.playbackRate.setTargetAtTime(ratio(cents + c), ctx.currentTime, .012); },
      stop() { for (const x of [a, l]) if (x) { x.g.gain.setTargetAtTime(0, ctx.currentTime, .06); x.s.stop(ctx.currentTime + .5); } }
    };
  }
  return { strike, wake, ratio, A4, wire, get ctx() { return ctx; }, get muted() { return muted; }, set muted(v) { muted = v; } };
})();
