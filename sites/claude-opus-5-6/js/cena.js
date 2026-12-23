/* Cenário em WebGL2, sem bibliotecas. A cena foi renderizada no Blender em camadas lineares
   (noite, cada grupo de lamparinas, aurora) mais normal, albedo e profundidade. O shader soma as
   camadas, acende a lanterna do cursor com luz e sombra reais e abre a manhã a partir do sol. */
(function () {
  'use strict';

  const VERT = `#version 300 es
  void main(){ vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2); gl_Position = vec4(p * 2. - 1., 0, 1); }`;

  const COMUM = `#version 300 es
  precision highp float;
  uniform vec2 uRes, uA, uSh; uniform vec4 uJan; uniform float uK, uTempo, uForca, uAurora; uniform vec3 uLuz;
  vec2 proj(vec3 p){ return (p.xy / p.z / uK - uSh) / uA + .5; }
  vec3 raio(vec2 uv){ return vec3(((uv - .5) * uA + uSh) * uK, 1.); }
  float acaso(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }`;

  const FRAG = COMUM + `
  uniform sampler2D tNoite, tAurora, tIlca, tPostes, tCandeal, tCeu, tNormal, tProf, tAlbedo;
  uniform float uIlca, uPostes, uCandeal, uOnda, uVeu; uniform int uPassos;
  out vec4 cor;
  const vec3 CHAMA = vec3(1., .56, .20);
  const float TAU = 6.2831853;

  float fundo(vec2 uv){ float e = textureLod(tProf, uv, 0.).r; return e > .994 ? 5e3 : 3. - 28. * log(1. - e); }
  vec3 dec(sampler2D t, vec2 uv, float s){ return pow(texture(t, uv).rgb, vec3(2.2)) * s; }
  float ruido(vec2 p){ vec2 i = floor(p), f = fract(p); f *= f * (3. - 2. * f);
    return mix(mix(acaso(i), acaso(i + vec2(1, 0)), f.x), mix(acaso(i + vec2(0, 1)), acaso(i + 1.), f.x), f.y); }

  // rastros de estrelas: sete anos de noite girando em torno do sino
  vec3 rastros(vec2 d, float px){
    vec2 q = d - vec2(0., .321); float r = length(q), a = atan(q.y, q.x) / TAU + .5;
    float n = r * 118., id = floor(n), f = abs(fract(n) - .5), s = 0.;
    for (int k = 0; k < 2; k++) {
      float h = acaso(vec2(id, 7. + float(k) * 31.)), l = .05 + .22 * acaso(vec2(id, 3. + float(k)));
      float u = fract(a + h * 9. + uTempo * .0011);
      s += step(u, l) * smoothstep(0., .25, u / l) * smoothstep(1., .6, u / l) * pow(acaso(vec2(id, 19. + float(k))), 3.) * step(.35, h);
    }
    float linha = smoothstep(px * 118. * 1.1, 0., f - .02);
    float frente = r - uOnda * .30, onda = exp(-pow(frente * 13., 2.)) * exp(-uOnda * .75) * step(0., uOnda);
    vec3 c = mix(vec3(.55, .85, .88), vec3(1., .80, .58), step(.8, acaso(vec2(id, 77.))));
    return c * linha * s * (.55 + 14. * onda) * smoothstep(.03, .2, r) + vec3(.14, .34, .34) * onda * .8;
  }

  vec3 filme(vec3 x){ return pow(clamp(x * (2.51 * x + .03) / (x * (2.43 * x + .59) + .14), 0., 1.), vec3(1. / 2.2)); }

  void main(){
    vec2 tela = gl_FragCoord.xy / uRes, uv0 = tela * uJan.zw + uJan.xy;
    float fora = smoothstep(0., -.10, uv0.y);
    vec2 uv = clamp(uv0, vec2(.0008), vec2(.9992)); float z = fundo(uv);
    bool ceu = z > 4e3;
    vec3 dir = raio(uv), P = dir * z;
    float chao = ceu ? 0. : smoothstep(.35, .1, P.y + 1.25);
    float reflete = texture(tCeu, uv).r;

    vec3 noite = dec(tNoite, uv, 1.2) * .80;
    float tremor = .90 + .10 * ruido(vec2(uTempo * 7., 1.)) + .05 * sin(uTempo * 23.);
    float luzes = 1. - smoothstep(.25, .8, uAurora);
    noite += dec(tIlca, uv, 2.5) * .85 * uIlca * tremor * luzes;
    noite += dec(tPostes, uv, 2.5) * 1.1 * uPostes * (.93 + .07 * ruido(vec2(uTempo * 4., uv.x * 40.))) * luzes;
    noite += dec(tCandeal, uv, 2.5) * 1.1 * uCandeal * (.85 + .3 * ruido(vec2(uTempo * 1.5, floor(uv.x * 420.)))) * luzes;

    vec3 rip = vec3(0);
    if (chao > 0.) {
      vec2 g = P.xz * vec2(1.4, .55);
      rip = vec3(ruido(g + uTempo * .35) - .5, 0., ruido(g * 1.7 - uTempo * .3 + 9.) - .5);
      float dc = length(P.xz - vec2(0., 36.)) - uOnda * 13.;
      rip.xz += step(0., uOnda) * exp(-uOnda * .8) * exp(-dc * dc * .12) * sin(dc * 3.) * 1.2;
    }
    float px = uK * uJan.z * uA.x / uRes.x;
    vec2 dCeu = chao > 0. ? vec2(dir.x, -dir.y) + rip.xz * vec2(.010, .035) : dir.xy;
    if (reflete > .02) noite += rastros(dCeu, px * (1. + chao * 2.)) * reflete * (ceu ? 1. : .8) * .24;

    // a lanterna de quem visita
    if (uForca > .001 && uAurora < .98) {
      float f = uForca * (1. - uAurora) * tremor;
      if (!ceu) {
        vec3 N = normalize(texture(tNormal, uv).rgb * 2. - 1.), alb = pow(texture(tAlbedo, uv).rgb, vec3(2.2));
        vec3 L = uLuz - P; float d2 = dot(L, L), d = sqrt(d2); L /= d;
        vec3 V = -normalize(P), H = normalize(L + V);
        float dif = max(dot(N, L), 0.), esp = pow(max(dot(N, H), 0.), 26.) * (1. - chao);
        float som = 1., j = acaso(gl_FragCoord.xy + fract(uTempo) * 61.);
        for (int i = 0; i < uPassos; i++) {
          float t = (float(i) + .35 + j * .8) / float(uPassos) * min(d, 14.) * .92;
          vec3 q = P + N * .12 + L * t; float zs = fundo(proj(q));
          if (zs < q.z - .45 && zs > q.z - 5.) som -= 1.6 / float(uPassos);
        }
        som = clamp(som, .06, 1.);
        noite += CHAMA * f * som * (alb * dif * 15. + (alb * 2.4 + .02) * esp * 4.) / (d2 + 1.2);
        if (chao > 0.) { // risco de luz na água
          vec3 R = reflect(normalize(P), normalize(vec3(rip.x * .05, 1., rip.z * .16)));
          vec3 pl = uLuz - P; float s = max(dot(pl, R), 0.), e = length(pl - R * s);
          noite += CHAMA * f * reflete * chao * exp(-e * e * 9.) * 3.2;
        }
      }
      vec3 v = normalize(dir); float s = dot(uLuz, v), e = length(uLuz - v * s);
      float vis = smoothstep(-.6, .5, z - uLuz.z);
      noite += CHAMA * f * (.018 / (e * e + .03) + .10 * exp(-e * .75)) * mix(.25, 1., vis);
    }

    vec3 c = noite * uVeu;
    if (uAurora > .001) {
      vec2 sol = vec2(0., .052); float rs = length((dir.xy - sol) * vec2(.85, 1.));
      vec3 dia = dec(tAurora, uv, 3.);
      vec2 usol = proj(vec3(sol, 1.)), passo = (usol - uv) / 14.; vec2 q = uv + passo * acaso(gl_FragCoord.xy); float raios = 0.;
      for (int i = 0; i < 14; i++) { raios += smoothstep(.99, 1., texture(tCeu, clamp(q, 0., 1.)).r); q += passo; }
      dia += vec3(1., .60, .30) * raios / 14. * exp(-rs * 3.2) * .30;
      float m = smoothstep(0., 1., uAurora * 3.1 - rs * 1.75);
      float clarao = sin(clamp(uAurora, 0., 1.) * 3.14159) * exp(-rs * 5.);
      c = mix(c, pow(dia * .60, vec3(1.12)), m) + vec3(1.2, .56, .22) * clarao * .38;
    }
    c = filme(c);
    vec3 margem = mix(vec3(.028, .070, .074), vec3(.78, .60, .47), smoothstep(.3, 1., uAurora));
    c = mix(c, margem, fora);
    c += (acaso(gl_FragCoord.xy + fract(uTempo * 1.7) * 91.) - .5) * .022;
    cor = vec4(c, 1.);
  }`;

  const VP = COMUM + `
  out float vLuz;
  void main(){
    float i = float(gl_VertexID); vec3 h = vec3(acaso(vec2(i, 1.3)), acaso(vec2(i, 7.7)), acaso(vec2(i, 13.1)));
    float t = uTempo * (.02 + .03 * h.x);
    vec3 p = vec3((fract(h.x + t * .5 + .02 * sin(uTempo * .3 + i)) - .5) * 34., fract(h.y + t * .35) * 13. - 1.2, 7. + h.z * 30.);
    p.x += sin(uTempo * .4 + i * 1.7) * .5;
    vec3 L = uLuz - p; vLuz = (uForca * 5. / (dot(L, L) + 1.) + .10) * (1. - uAurora) * smoothstep(0., .1, h.y) ;
    vec2 uv = proj(p);
    vec2 tela = (uv - uJan.xy) / uJan.zw;
    gl_Position = vec4(tela * 2. - 1., 0., 1.); gl_PointSize = clamp(uRes.y * .045 / p.z, 1.5, 7.);
  }`;
  const FP = `#version 300 es
  precision mediump float; in float vLuz; out vec4 cor;
  void main(){ float d = length(gl_PointCoord - .5) * 2.; cor = vec4(vec3(1., .72, .42) * vLuz * smoothstep(1., .1, d), 1.); }`;

  const FORMATOS = {
    largo: { K: 36 / 30, A: [1, .5625], sh: [-.18, .152], razao: 16 / 9 },
    alto: { K: 36 / 34, A: [.5625, 1], sh: [0, -.04], razao: .5625 }
  };
  const CAMADAS = ['noite', 'aurora', 'ilca', 'postes', 'candeal', 'ceu', 'normal', 'prof', 'albedo'];
  const calmo = matchMedia('(prefers-reduced-motion: reduce)');

  const canvas = document.getElementById('cena');
  const palco = canvas.parentElement;
  // alvo = valores desejados; e = valores suavizados quadro a quadro
  const alvo = { zoom: 1, aurora: 0, ilca: 1, postes: 1, candeal: 1, veu: 1, forca: 1 };
  const e = { zoom: 1, aurora: 0, ilca: 0, postes: 0, candeal: 0, veu: 1, forca: 0 };
  const ritmo = { zoom: 5, aurora: 0, ilca: 2.2, postes: 1.1, candeal: .8, veu: 3, forca: 3 };
  const luz = [-5, 4, 20];
  let gl, prog, prat, un, unp, texturas = {}, fmt, prontas = false, visivel = true, rodando = false;
  let escala = 1, t0 = 0, antes = 0, onda = -1, ponteiro = null, prof = null, base = [0, 0, 1, 1], jan = base, lentos = 0, geracao = 0;

  function compila(tipo, fonte) {
    const s = gl.createShader(tipo);
    gl.shaderSource(s, fonte); gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s) || 'shader');
    return s;
  }
  function programa(v, f) {
    const p = gl.createProgram();
    gl.attachShader(p, compila(gl.VERTEX_SHADER, v)); gl.attachShader(p, compila(gl.FRAGMENT_SHADER, f)); gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p) || 'programa');
    const u = {};
    for (let i = 0, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i < n; i++) {
      const a = gl.getActiveUniform(p, i); u[a.name] = gl.getUniformLocation(p, a.name);
    }
    return [p, u];
  }
  const carrega = (src, resta = 2) => new Promise((ok, erro) => {
    const im = new Image();
    im.onload = () => ok(im);
    im.onerror = () => resta ? setTimeout(() => carrega(src, resta - 1).then(ok, erro), 500) : erro(new Error(src));
    im.src = src;
  });

  function escolhe() { return innerWidth / innerHeight < .95 ? 'alto' : 'largo'; }

  async function texturiza(nome) {
    const g = ++geracao;
    const ims = await Promise.all(CAMADAS.map(c => carrega(`assets/cena/${nome}-${c}.${c === 'prof' ? 'png' : 'webp'}`)));
    if (g !== geracao || !gl || gl.isContextLost()) return;
    gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true);
    gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
    CAMADAS.forEach((c, i) => {
      if (texturas[c]) gl.deleteTexture(texturas[c]);
      const t = texturas[c] = gl.createTexture();
      gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, t);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, ims[i]);
      for (const [k, v] of [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
    });
    // cópia pequena da profundidade para a CPU saber onde a lanterna encosta
    const c = document.createElement('canvas'); c.width = 128; c.height = 128;
    const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(ims[7], 0, 0, 128, 128);
    prof = x.getImageData(0, 0, 128, 128).data;
    fmt = FORMATOS[nome]; fmt.nome = nome;
    prontas = true; mede(); palco.classList.add('viva'); liga();
  }

  function mede() {
    if (!fmt) return;
    const w = canvas.clientWidth, h = canvas.clientHeight, dpr = Math.min(devicePixelRatio || 1, 1.5) * escala;
    canvas.width = Math.max(2, Math.round(w * dpr)); canvas.height = Math.max(2, Math.round(h * dpr));
    const a = w / h;
    let sx = 1, sy = 1, x = 0, y = 0;
    if (a > fmt.razao) { sy = fmt.razao / a; y = (1 - sy) * .62; } else { sx = a / fmt.razao; x = (1 - sx) * (fmt.nome === 'alto' ? .47 : Math.min(.72, Math.max(.40, .40 + (sx - .75) * 2.1))); }
    if (fmt.nome === 'alto') y -= .03; // sobe a cena e deixa a água escura para o texto
    base = [x, y, sx, sy]; enquadra();
  }
  // aproxima a imagem do ponto de fuga, que fica no horizonte bem abaixo do sino
  function enquadra() {
    const c = [.5 - fmt.sh[0] / fmt.A[0], .5 - fmt.sh[1] / fmt.A[1]], z = e.zoom;
    jan = [c[0] + (base[0] - c[0]) / z, c[1] + (base[1] - c[1]) / z, base[2] / z, base[3] / z];
  }

  // ponto da cena (x, y, z em metros, a partir da câmera) para pixels da página
  function naTela(p) {
    if (!fmt) return null;
    const u = (p[0] / p[2] / fmt.K - fmt.sh[0]) / fmt.A[0] + .5, v = (p[1] / p[2] / fmt.K - fmt.sh[1]) / fmt.A[1] + .5;
    return [(u - jan[0]) / jan[2] * canvas.clientWidth, (1 - (v - jan[1]) / jan[3]) * canvas.clientHeight];
  }

  function moveLuz(dt, t) {
    let tx, ty;
    if (ponteiro) { tx = ponteiro[0] / canvas.clientWidth; ty = 1 - ponteiro[1] / canvas.clientHeight; }
    else { tx = (fmt.nome === 'alto' ? .5 : .60) + .30 * Math.sin(t * .23); ty = .56 + .17 * Math.sin(t * .37 + 1); }
    const u = tx * jan[2] + jan[0], v = ty * jan[3] + jan[1];
    const dx = ((u - .5) * fmt.A[0] + fmt.sh[0]) * fmt.K, dy = ((v - .5) * fmt.A[1] + fmt.sh[1]) * fmt.K;
    const i = (Math.min(127, Math.max(0, Math.round((1 - v) * 127))) * 128 + Math.min(127, Math.max(0, Math.round(u * 127)))) * 4;
    const p = prof[i] / 255; let z = p > .99 ? 26 : 3 - 28 * Math.log(1 - p) - 1.7;
    z = Math.min(30, Math.max(4.5, z));
    const k = 1 - Math.exp(-dt * 7);
    luz[2] += (z - luz[2]) * k * .6;
    luz[0] += (dx * luz[2] - luz[0]) * k;
    luz[1] += (Math.max(-.75, dy * luz[2]) - luz[1]) * k;
  }

  function comuns(u, t) {
    gl.uniform2f(u.uRes, canvas.width, canvas.height); gl.uniform2f(u.uA, ...fmt.A); gl.uniform2f(u.uSh, ...fmt.sh);
    gl.uniform4f(u.uJan, ...jan); gl.uniform1f(u.uK, fmt.K); gl.uniform1f(u.uTempo, t % 3600);
    gl.uniform1f(u.uForca, e.forca); gl.uniform1f(u.uAurora, e.aurora);
    gl.uniform3f(u.uLuz, ...luz);
  }

  function quadro(ms) {
    if (!rodando) return;
    const t = (ms - t0) / 1000, dt = Math.min(.05, (ms - antes) / 1000) || .016;
    if (ms - antes > 26 && ms - antes < 200) lentos++; else lentos = Math.max(0, lentos - .5);
    if (lentos > 45 && escala > .5) { escala *= .8; lentos = 0; mede(); } // aparelho lento: menos pixels
    antes = ms;
    for (const k in e) e[k] += (alvo[k] - e[k]) * (calmo.matches ? 1 : 1 - Math.exp(-dt * ritmo[k]));
    if (e.aurora !== alvo.aurora) { // a manhã tem duração própria: 5,5 s para nascer, 2 s para apagar
      const d = calmo.matches ? 1 : dt / (alvo.aurora > e.aurora ? 5.5 : 2);
      e.aurora = alvo.aurora > e.aurora ? Math.min(alvo.aurora, e.aurora + d) : Math.max(alvo.aurora, e.aurora - d);
    }
    if (onda >= 0) { onda += dt; if (onda > 7) onda = -1; }
    enquadra(); moveLuz(dt, t);

    gl.viewport(0, 0, canvas.width, canvas.height);
    gl.disable(gl.BLEND); gl.useProgram(prog); comuns(un, calmo.matches ? 4 : t);
    gl.uniform1f(un.uIlca, e.ilca); gl.uniform1f(un.uPostes, e.postes); gl.uniform1f(un.uCandeal, e.candeal);
    gl.uniform1f(un.uOnda, onda < 0 ? -9 : onda); gl.uniform1f(un.uVeu, e.veu);
    gl.uniform1i(un.uPassos, fmt.nome === 'alto' ? 8 : 14);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    if (!calmo.matches && e.aurora < .97) {
      gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); gl.useProgram(prat); comuns(unp, t);
      gl.drawArrays(gl.POINTS, 0, 130);
    }
    api.aoQuadro && api.aoQuadro(e, dt);
    requestAnimationFrame(quadro);
  }
  function liga() {
    const deve = prontas && visivel && !document.hidden && gl && !gl.isContextLost();
    if (deve && !rodando) { rodando = true; antes = performance.now(); t0 = t0 || antes; requestAnimationFrame(quadro); }
    if (!deve) rodando = false;
  }

  function inicia() {
    gl = canvas.getContext('webgl2', { antialias: false, alpha: false, powerPreference: 'high-performance' });
    if (!gl) return;
    [prog, un] = programa(VERT, FRAG); [prat, unp] = programa(VP, FP);
    gl.useProgram(prog);
    CAMADAS.forEach((c, i) => gl.uniform1i(un['t' + c[0].toUpperCase() + c.slice(1)], i));
    texturas = {};
    texturiza(escolhe()).catch(() => { gl = null; }); // fica a imagem estática
  }

  const api = window.Cena = {
    alvo, naTela, aoQuadro: null,
    aponta(x, y) { ponteiro = x == null ? null : [x, y]; },
    toca() { onda = 0; },
    mostra(v) { visivel = v; liga(); },
    amanhece(sim) { alvo.aurora = sim ? 1 : 0; palco.classList.toggle('dia', sim); }
  };

  canvas.addEventListener('webglcontextlost', ev => { ev.preventDefault(); prontas = false; rodando = false; palco.classList.remove('viva'); });
  canvas.addEventListener('webglcontextrestored', () => { try { inicia(); } catch (_) { gl = null; } });
  document.addEventListener('visibilitychange', liga);
  let espera;
  addEventListener('resize', () => {
    clearTimeout(espera);
    espera = setTimeout(() => {
      if (!gl) return;
      if (fmt && escolhe() !== fmt.nome) texturiza(escolhe()).catch(() => {}); else mede();
    }, 120);
  });
  try { inicia(); } catch (erro) { console.warn('Cenário 3D indisponível, usando imagem.', erro.message); gl = null; }
})();
