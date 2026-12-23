/* Som sintetizado na hora, sem arquivos: sinos por síntese aditiva (parciais de sino de igreja)
   e um tema em três camadas. Nada toca antes de uma ação da pessoa. */
(function () {
  'use strict';
  // razões sobre o prime: hum, prime, tierce, quint, nominal e superiores [razão, ganho, duração relativa]
  const PARCIAIS = [[.5, .55, 1], [1, .5, .72], [1.19, .42, .55], [1.5, .18, .38], [2, .5, .34], [2.52, .16, .22], [2.67, .13, .2], [3.01, .16, .16], [4.17, .1, .11], [5.43, .06, .07]];
  const TEMPO = 60 / 66; // segundos por batida
  const hz = n => 440 * Math.pow(2, (n - 69) / 12);
  const ACORDES = [[38, 45, 53, 57, 62], [34, 41, 50, 58, 62], [31, 43, 50, 58, 62], [33, 45, 52, 61, 64]]; // ré menor, si bemol, sol menor, lá
  let ctx, mestre, rev, mudo = false, relogio, passo = 0, proximo = 0, inicio = 0;
  const camadas = {};

  function abre() {
    if (!ctx) {
      const AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return false;
      ctx = new AC();
      mestre = ctx.createGain(); mestre.gain.value = mudo ? 0 : .8;
      const lim = ctx.createDynamicsCompressor(); lim.threshold.value = -14; lim.ratio.value = 8;
      mestre.connect(lim).connect(ctx.destination);
      // reverberação de nave: ruído com decaimento
      const n = ctx.sampleRate * 4.5, ir = ctx.createBuffer(2, n, ctx.sampleRate);
      for (let c = 0; c < 2; c++) { const d = ir.getChannelData(c); let y = 0; for (let i = 0; i < n; i++) { y += ((Math.random() * 2 - 1) - y) * (.75 - .6 * i / n); d[i] = y * Math.pow(1 - i / n, 2.6); } }
      rev = ctx.createConvolver(); rev.buffer = ir;
      const gr = ctx.createGain(); gr.gain.value = .5; rev.connect(gr).connect(mestre);
    }
    if (ctx.state === 'suspended') ctx.resume();
    return true;
  }
  function saida(no, seco = 1, molhado = .6, destino) {
    const a = ctx.createGain(), b = ctx.createGain(); a.gain.value = seco; b.gain.value = molhado;
    no.connect(a).connect(destino || mestre); no.connect(b);
    if (destino) b.connect(destino.eco); else b.connect(rev);
  }
  function env(g, t, pico, ataque, dur) {
    g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(pico, t + ataque); g.gain.exponentialRampToValueAtTime(.0001, t + ataque + dur);
  }
  let ruidoBuf;
  function ruido(t, dur) {
    if (!ruidoBuf) { ruidoBuf = ctx.createBuffer(1, ctx.sampleRate * 2, ctx.sampleRate); const d = ruidoBuf.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; }
    const s = ctx.createBufferSource(); s.buffer = ruidoBuf; s.loop = true; s.start(t, Math.random()); s.stop(t + dur); return s;
  }

  function sino(f, forca = .4, t, dur = 7, destino) {
    if (!abre()) return;
    t = t || ctx.currentTime;
    const soma = ctx.createGain(); soma.gain.value = forca * .32;
    for (const [r, g, d] of PARCIAIS) for (const desv of [-.0011, .0013]) { // pares desafinados: o batimento do bronze
      const o = ctx.createOscillator(), v = ctx.createGain();
      o.frequency.value = f * r * (1 + desv); env(v, t, g * .5, .003, Math.max(.15, dur * d));
      o.connect(v).connect(soma); o.start(t); o.stop(t + dur * d + .3);
    }
    const n = ruido(t, .06), b = ctx.createBiquadFilter(), v = ctx.createGain();
    b.type = 'bandpass'; b.frequency.value = f * 7; b.Q.value = 1.2; env(v, t, .5, .001, .045);
    n.connect(b).connect(v).connect(soma);
    saida(soma, 1, .55, destino);
  }
  function baque(forca = .5, t, destino) {
    if (!abre()) return;
    t = t || ctx.currentTime;
    const o = ctx.createOscillator(), v = ctx.createGain(), s = ctx.createGain();
    o.frequency.setValueAtTime(105, t); o.frequency.exponentialRampToValueAtTime(38, t + .22); env(v, t, forca, .004, .55);
    o.connect(v).connect(s); o.start(t); o.stop(t + .7);
    const n = ruido(t, .2), b = ctx.createBiquadFilter(), g = ctx.createGain();
    b.type = 'lowpass'; b.frequency.value = 900; env(g, t, forca * .35, .002, .12); n.connect(b).connect(g).connect(s);
    saida(s, .9, .35, destino);
  }
  function coro(notas, t, dur, forca, destino) { // vozes: serra filtrada nos formantes de "a"
    for (const n of notas) {
      const g = ctx.createGain(); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(forca, t + dur * .35); g.gain.setValueAtTime(forca, t + dur * .7); g.gain.linearRampToValueAtTime(0, t + dur * 1.12);
      const soma = ctx.createGain(); soma.gain.value = .5;
      for (const [q, a] of [[620, 1], [1080, .55], [2500, .16]]) { const b = ctx.createBiquadFilter(); b.type = 'bandpass'; b.frequency.value = q; b.Q.value = 5; const x = ctx.createGain(); x.gain.value = a; soma.connect(b).connect(x).connect(g); }
      for (const d of [-7, 0, 6]) {
        const o = ctx.createOscillator(), l = ctx.createOscillator(), lg = ctx.createGain();
        o.type = 'sawtooth'; o.frequency.value = hz(n); o.detune.value = d; l.frequency.value = 4.6 + d * .05; lg.gain.value = 6; l.connect(lg).connect(o.detune);
        o.connect(soma); for (const x of [o, l]) { x.start(t); x.stop(t + dur * 1.15); }
      }
      saida(g, .55, .8, destino);
    }
  }

  const TOCA = {
    vigilia(p, t, ac, d) {
      if (p % 8 === 0) { coro([ac[0] + 12, ac[2], ac[3]], t, TEMPO * 4, .30, d); sino(hz(ac[0] + 12), .34, t, 7, d); }
      if (p % 8 === 4) sino(hz(ac[1] + 12), .16, t, 5, d);
    },
    brasa(p, t, ac, d) {
      const v = [.75, 0, .22, .3, .6, 0, .34, .2][p % 8];
      if (v) baque(v * .8, t, d);
      if (p % 8 === 0) { // bordão grave
        const o = ctx.createOscillator(), f = ctx.createBiquadFilter(), g = ctx.createGain();
        o.type = 'sawtooth'; o.frequency.value = hz(ac[0]); f.type = 'lowpass'; f.frequency.setValueAtTime(90, t); f.frequency.linearRampToValueAtTime(420, t + TEMPO * 2); f.frequency.linearRampToValueAtTime(90, t + TEMPO * 4);
        g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(.20, t + .3); g.gain.linearRampToValueAtTime(0, t + TEMPO * 4.1);
        o.connect(f).connect(g); o.start(t); o.stop(t + TEMPO * 4.2); saida(g, .8, .2, d);
      }
      for (let i = 0; i < 2; i++) if (Math.random() < .5) { // estalos de brasa
        const q = t + Math.random() * TEMPO * .5, n = ruido(q, .03), b = ctx.createBiquadFilter(), g = ctx.createGain();
        b.type = 'highpass'; b.frequency.value = 2500; env(g, q, .10 * Math.random(), .001, .02); n.connect(b).connect(g); saida(g, 1, .2, d);
      }
    },
    murmurio(p, t, ac, d) {
      if (p % 2 === 0 || Math.random() < .35) sino(hz(ac[1 + Math.floor(Math.random() * 4)] + 24), .085, t + Math.random() * .03, 3.2, d);
      if (p % 8 === 2) { // sussurro
        const n = ruido(t, TEMPO * 3), b = ctx.createBiquadFilter(), g = ctx.createGain();
        b.type = 'bandpass'; b.Q.value = 4; b.frequency.setValueAtTime(900, t);
        for (let i = 1; i < 9; i++) b.frequency.linearRampToValueAtTime(800 + Math.random() * 2200, t + i * TEMPO * .33);
        g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(.055, t + TEMPO); g.gain.linearRampToValueAtTime(0, t + TEMPO * 2.9);
        n.connect(b).connect(g); saida(g, .5, .9, d);
      }
    }
  };
  function agenda() {
    while (proximo < ctx.currentTime + .35) {
      const ac = ACORDES[Math.floor(passo / 8) % 4];
      for (const k in camadas) if (camadas[k].ligada) TOCA[k](passo, proximo, ac, camadas[k].barra);
      proximo += TEMPO / 2; passo++;
    }
  }

  window.Som = {
    TEMPO, sino, baque,
    /* liga ou desliga uma camada do tema; devolve quantas ficaram ligadas */
    camada(nome, liga) {
      if (!abre()) return 0;
      let c = camadas[nome];
      if (!c) {
        c = camadas[nome] = { barra: ctx.createGain() };
        c.barra.gain.value = 0; c.barra.eco = ctx.createGain(); c.barra.eco.gain.value = 0;
        c.barra.connect(mestre); c.barra.eco.connect(rev);
      }
      c.ligada = liga;
      for (const g of [c.barra, c.barra.eco]) g.gain.setTargetAtTime(liga ? 1 : 0, ctx.currentTime, liga ? .15 : .5);
      const n = Object.values(camadas).filter(x => x.ligada).length;
      if (n && !relogio) { passo = 0; inicio = proximo = ctx.currentTime + .08; relogio = setInterval(agenda, 90); agenda(); }
      if (!n && relogio) { clearInterval(relogio); relogio = null; }
      return n;
    },
    batida() { return ctx && relogio ? (ctx.currentTime - inicio) / TEMPO : performance.now() / 1000 / TEMPO; },
    aurora() { // os três sinos e o coro em ré maior
      if (!abre()) return;
      const t = ctx.currentTime + .05;
      [[146.83, 0], [185, 1.3], [220, 2.6], [293.66, 3.9]].forEach(([f, d], i) => sino(f, .55 - i * .06, t + d, 9));
      coro([50, 57, 62, 66], t + 1.2, 7, .30);
      coro([62, 69, 74], t + 3.4, 6, .16);
    },
    mudo(v) { mudo = v; if (ctx) mestre.gain.setTargetAtTime(v ? 0 : .8, ctx.currentTime, .08); },
    pausa(v) { if (ctx) v ? ctx.suspend() : ctx.resume(); }
  };
})();
