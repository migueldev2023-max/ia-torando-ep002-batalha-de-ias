/* Navegação e as interações das seções. Som e cenário são opcionais: sem eles, tudo continua utilizável. */
(function () {
  'use strict';
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const raiz = document.documentElement, nada = () => {};
  // se um dos scripts não carregar, o resto da página segue funcionando
  const Cena = window.Cena || { alvo: {}, naTela: nada, aponta: nada, toca: nada, mostra: nada, amanhece: v => $('.palco').classList.toggle('dia', v) };
  const Som = window.Som || { sino: nada, baque: nada, camada: nada, aurora: nada, mudo: nada, pausa: nada, batida: () => performance.now() / 900 };
  const calmo = matchMedia('(prefers-reduced-motion: reduce)'), fino = matchMedia('(hover: hover) and (pointer: fine)');
  const secoes = $$('main > section'), [abertura, universo, lista] = secoes;
  const palco = $('.palco'), topo = $('.topo'), form = $('#inscricao');
  const limita = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  let amanheceu = false;

  /* ---------- rolagem: navegação ativa e câmera ---------- */
  const elos = $$('nav a'), viva = $('.legenda-viva');
  if (!calmo.matches) viva.innerHTML = viva.textContent.split(' ').map(p => `<span>${p}</span>`).join(' ');
  const palavras = $$('span', viva);

  function aoRolar() {
    const vh = innerHeight, r = secoes.map(s => s.getBoundingClientRect());
    const i = r[2].top < vh * .5 ? 2 : r[1].top < vh * .5 ? 1 : 0;
    elos.forEach((a, k) => k === i ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current'));
    topo.dataset.sobre = r[1].top < 40 && r[1].bottom > 40 ? 'universo' : r[2].top < -60 ? 'ficha' : 'cena';
    raiz.dataset.secao = i;

    const cenario = r[1].top > 0 || r[1].bottom < vh;
    palco.classList.toggle('fora', !cenario);
    Cena.mostra(cenario);
    if (!cenario) { naCena = false; lampiao.classList.remove('acesa'); }
    if (r[1].top > 0) { // a câmera avança para baixo do sino enquanto a sinopse entra
      const p = limita(scrollY / Math.max(1, r[0].height - vh));
      Cena.alvo.zoom = 1 + .34 * p * p * (3 - 2 * p);
      Cena.alvo.veu = 1 - .38 * p;
    } else if (r[1].bottom < vh) {
      Cena.alvo.zoom = amanheceu ? 1 : 1.16;
      Cena.alvo.veu = amanheceu ? 1 : .9;
    }
    abertura.style.setProperty('--p', limita(scrollY / (vh * .55)).toFixed(3));

    if (palavras.length) {
      const b = viva.getBoundingClientRect(), k = limita((vh * .86 - b.top) / (b.height + vh * .34));
      palavras.forEach((s, n) => s.classList.toggle('acesa', n / palavras.length < k));
    }
  }
  let pedido = false;
  const rolagem = () => { if (!pedido) { pedido = true; requestAnimationFrame(() => { pedido = false; aoRolar(); }); } };
  addEventListener('scroll', rolagem, { passive: true });
  addEventListener('resize', rolagem);

  /* ---------- lanterna do cursor ---------- */
  const lampiao = $('.lanterna'), gradiente = $('#luz'), letreiro = $('#titulo svg');
  let mx = innerWidth * .4, my = innerHeight * .4, px = mx, ang = 0, vel = 0, naCena = false, soltar;
  addEventListener('pointermove', ev => {
    if (ev.pointerType === 'touch') return;
    mx = ev.clientX; my = ev.clientY;
    const controle = ev.target.closest && ev.target.closest('input, select, label, .ficha');
    naCena = !palco.classList.contains('fora') && !controle && !amanheceu;
    Cena.aponta(mx, my + 46); // a chama fica pendurada abaixo da mão
  }, { passive: true });
  document.addEventListener('pointerleave', () => { naCena = false; Cena.aponta(null); });
  const toque = ev => {
    const t = ev.touches[0];
    Cena.aponta(t.clientX, t.clientY - 40);
    clearTimeout(soltar); soltar = setTimeout(() => Cena.aponta(null), 2600);
  };
  for (const n of ['touchstart', 'touchmove']) addEventListener(n, toque, { passive: true });

  Cena.aoQuadro = (e, dt) => {
    if (fino.matches) { // pêndulo: a lanterna balança com a aceleração da mão
      const ax = limita((mx - px) / Math.max(dt, .008), -2600, 2600);
      px += (mx - px) * Math.min(1, dt * 14);
      vel += (-ang * 70 - vel * 4.2 - ax * .010) * dt;
      ang = calmo.matches ? 0 : limita(ang + vel * dt * 6, -.9, .9);
      lampiao.style.transform = `translate(${mx}px, ${my}px) rotate(${ang}rad)`;
      lampiao.classList.toggle('acesa', naCena && e.aurora < .3);
    }
    if (scrollY < innerHeight) { // o letreiro recebe a mesma luz da cena
      const b = letreiro.getBoundingClientRect(), k = 2936 / b.width;
      const lx = fino.matches ? mx : innerWidth * (.5 + .4 * Math.sin(performance.now() / 4300));
      gradiente.setAttribute('cx', (lx - b.left) * k - 44);
      gradiente.setAttribute('cy', ((fino.matches ? my + 40 : b.top) - b.top) * k - 700);
      situaSino();
    }
  };

  /* ---------- tocar o grande sino ---------- */
  const tocar = $('.tocar');
  function situaSino() {
    const a = Cena.naTela([-6.2, 15.4, 36]), b = Cena.naTela([6.2, 3.1, 36]);
    if (!a) return;
    const y = Math.max(60, a[1]);
    tocar.hidden = false;
    tocar.style.cssText = `left:${a[0]}px;top:${y}px;width:${b[0] - a[0]}px;height:${b[1] - y}px`;
  }
  tocar.addEventListener('click', () => { Cena.toca(); Som.sino(98, .8, 0, 11); tocar.classList.add('tocado'); });

  /* ---------- som ---------- */
  const botaoSom = $('.som');
  botaoSom.hidden = false;
  botaoSom.addEventListener('click', () => {
    const ligado = botaoSom.getAttribute('aria-pressed') !== 'true';
    botaoSom.setAttribute('aria-pressed', ligado);
    Som.mudo(!ligado);
  });
  document.addEventListener('visibilitychange', () => Som.pausa(document.hidden));

  /* ---------- mundo: reacender os faróis ---------- */
  const regioes = $$('.regiao'), farois = $('#farois');
  const FALAS = [
    'Os faróis estão apagados. Há gente parada no escuro.',
    'Um farol aceso. Quem estava parado ali já não está.',
    'Dois faróis acesos. As rotas entre eles voltaram a existir.',
    'Três faróis acesos. Quem lucra com a escuridão também viu a luz.'
  ];
  const segueCursor = (el, ev) => {
    const r = el.getBoundingClientRect();
    el.style.setProperty('--x', ev.clientX - r.left + 'px');
    el.style.setProperty('--y', ev.clientY - r.top + 'px');
  };
  regioes.forEach((b, i) => {
    b.addEventListener('pointermove', ev => segueCursor(b, ev));
    b.addEventListener('click', () => {
      const on = b.getAttribute('aria-pressed') !== 'true';
      b.setAttribute('aria-pressed', on);
      $('.estado', b).textContent = on ? 'Apagar o farol' : 'Reacender o farol';
      farois.textContent = FALAS[regioes.filter(x => x.getAttribute('aria-pressed') === 'true').length];
      if (on) Som.sino([220, 261.63, 329.63][i], .3, 0, 5); else Som.baque(.25);
    });
  });

  /* ---------- combate: aparar no tempo do anel ---------- */
  const arena = $('.arena'), golpe = $('.golpe'), aparar = $('#aparar'), avisoDuelo = $('#duelo-aviso');
  const RITMO = [1.25, 1.25, .85, 1.25, .7], JANELA = .15; // segundos até o golpe; tolerância para os dois lados
  let duelo = null;
  function barras() {
    $$('.postura i').forEach((b, i) => b.classList.toggle('vazia', i >= duelo.postura));
    $$('.oleo i').forEach((b, i) => b.classList.toggle('vazia', i >= duelo.oleo));
    $('.postura').setAttribute('aria-label', `Postura do Oco: ${duelo.postura} de 3`);
    $('.oleo').setAttribute('aria-label', `Óleo da lanterna: ${duelo.oleo} de 5`);
    arena.style.setProperty('--oleo', duelo.oleo / 5);
  }
  function novoGolpe() {
    duelo.inicio = performance.now() / 1000 + .35;
    duelo.dura = RITMO[duelo.n++ % RITMO.length];
    duelo.julgado = false;
  }
  function pulsa(classe) { arena.classList.remove('aparado', 'ferido'); void arena.offsetWidth; arena.classList.add(classe); }
  function fim(venceu) {
    duelo.vivo = false;
    arena.classList.remove('luta'); arena.classList.toggle('vencido', venceu);
    avisoDuelo.textContent = venceu ? 'Postura quebrada. O Oco foi ouvido e pode descansar.' : 'O óleo acabou. No escuro, é ele quem escuta você.';
    aparar.textContent = 'Enfrentar de novo';
  }
  function erra(texto) {
    duelo.julgado = true; duelo.oleo--;
    Som.baque(.5); pulsa('ferido'); avisoDuelo.textContent = texto; barras();
    if (!duelo.oleo) fim(false);
  }
  function laco() {
    if (!duelo.vivo) return;
    const t = performance.now() / 1000 - duelo.inicio, k = t / duelo.dura;
    golpe.style.transform = `scale(${Math.max(.4, 2.6 - 1.6 * Math.max(0, k))})`;
    golpe.style.opacity = t < 0 ? 0 : k > 1 ? Math.max(0, 1 - (k - 1) * 5) : .25 + .75 * k;
    if (!duelo.julgado && t > duelo.dura + JANELA) erra('Tarde demais. O golpe entrou e levou um pouco da luz.');
    if (duelo.vivo && duelo.julgado && t > duelo.dura + .35) novoGolpe();
    requestAnimationFrame(laco);
  }
  function age() {
    if (!duelo || !duelo.vivo) {
      duelo = { vivo: true, postura: 3, oleo: 5, n: 0 };
      arena.classList.remove('vencido'); arena.classList.add('luta');
      aparar.textContent = 'Aparar'; avisoDuelo.textContent = 'Apare quando os dois anéis se encontrarem.';
      barras(); novoGolpe(); laco();
      return;
    }
    if (duelo.julgado) return;
    if (Math.abs(performance.now() / 1000 - duelo.inicio - duelo.dura) > JANELA) { erra('Cedo demais. Escute o ritmo antes de erguer a lanterna.'); return; }
    duelo.julgado = true; duelo.postura--;
    pulsa('aparado'); barras();
    Som.sino([523.25, 440, 293.66][2 - duelo.postura], .5, 0, 5);
    if (duelo.postura) avisoDuelo.textContent = 'O sino ressoou. A postura dele cede.';
    else { fim(true); Som.sino(146.83, .6, 0, 9); }
  }
  // pointerdown responde no instante do toque; clique com detail 0 é teclado ou leitor de tela
  aparar.addEventListener('pointerdown', ev => { if (!ev.button) age(); });
  aparar.addEventListener('click', ev => { if (!ev.detail) age(); });

  /* ---------- escolhas ---------- */
  const DESTINOS = {
    cumprir: ['Você entrega a confissão aos Barqueiros. As janelas se acendem, há lanternas nas proas e um lugar guardado para você na travessia.',
      { guarda: [.6, 'respeita você'], barqueiros: [1, 'devem um favor'], corte: [.2, 'perdeu uma peça'] }, 293.66],
    guardar: ['Você se cala. A vila dorme com poucas luzes acesas, e só o morto sabe o que você sabe.',
      { guarda: [.3, 'desconfia'], barqueiros: [.4, 'ainda esperam'], corte: [.6, 'escuta mais perto'] }, 196],
    usar: ['Você vende a culpa dele à corte sem rosto. As casas ardem por trás, as janelas morrem e a água se enche de Ocos.',
      { guarda: [.1, 'apagou seu nome'], barqueiros: [.05, 'cortaram a corda'], corte: [1, 'chama você pelo nome'] }, 110]
  };
  $$('input[name=escolha]').forEach(r => r.addEventListener('change', () => {
    const [texto, aliancas, nota] = DESTINOS[r.value];
    $('.vila').dataset.escolha = r.value;
    $('#consequencia').textContent = texto;
    for (const k in aliancas) {
      const li = $(`[data-alianca=${k}]`);
      $('i', li).style.setProperty('--v', aliancas[k][0]);
      $('em', li).textContent = aliancas[k][1];
    }
    Som.sino(nota, .4, 0, 7);
  }));

  /* ---------- sinos da trilha ---------- */
  const sinos = $$('.sino'), vozes = $('#vozes'), amp = sinos.map(() => 0);
  const COROS = [
    'Toque um sino para ouvir a voz dele. Os três juntos formam o tema.',
    'Uma voz. O tema ainda está incompleto.',
    'Duas vozes. A região começa a se lembrar da música.',
    'Três vozes. É assim que Orvalma soava antes da noite.'
  ];
  let balanco = 0;
  function balanca() { // balanço preso à batida da música; o badalo chega atrasado
    const t = Som.batida();
    let vivo = false;
    sinos.forEach((s, i) => {
      const on = s.getAttribute('aria-pressed') === 'true';
      amp[i] += ((on ? 1 : 0) - amp[i]) * (on ? .05 : .02);
      if (on || amp[i] > .004) vivo = true; else amp[i] = 0;
      const f = t / 4 * Math.PI * 2 + i * Math.PI / 2, a = amp[i] * [11, 9, 13][i];
      s.style.setProperty('--a', (Math.sin(f) * a).toFixed(2) + 'deg');
      s.style.setProperty('--b', (Math.sin(f - .75) * a * .55).toFixed(2) + 'deg');
    });
    balanco = vivo ? requestAnimationFrame(balanca) : 0;
  }
  sinos.forEach(s => s.addEventListener('click', () => {
    const on = s.getAttribute('aria-pressed') !== 'true';
    s.setAttribute('aria-pressed', on);
    Som.camada(s.dataset.camada, on);
    const n = sinos.filter(x => x.getAttribute('aria-pressed') === 'true').length;
    vozes.textContent = COROS[n];
    $('.sinos').style.setProperty('--vozes', n);
    if (!balanco && !calmo.matches) balanca();
  }));

  /* ---------- inscrição: enviar traz a manhã ---------- */
  // Botão só habilita com JS, para os dados nunca saírem da página.
  $('button[type=submit]', form).disabled = false;
  const confirma = $('#confirmacao'), anoitecer = $('#anoitecer');
  function hora(dia) {
    amanheceu = dia;
    raiz.dataset.hora = dia ? 'aurora' : 'noite';
    $('meta[name=theme-color]').content = dia ? '#ecd3b9' : '#071213';
    form.classList.toggle('feito', dia);
    anoitecer.hidden = !dia;
    naCena = naCena && !dia;
    Cena.amanhece(dia);
    aoRolar();
  }
  form.addEventListener('submit', ev => {
    ev.preventDefault();
    const { nome, plataforma } = form.elements;
    const titulo = document.createElement('strong'), texto = document.createElement('span');
    titulo.textContent = 'Amanheceu.';
    texto.textContent = 'Inscrição fictícia confirmada, ' + nome.value.trim() + ' (' + plataforma.value + '). Nada foi enviado.';
    confirma.replaceChildren(titulo, ' ', texto);
    form.reset();
    sinos.forEach(s => { if (s.getAttribute('aria-pressed') === 'true') s.click(); });
    hora(true);
    Cena.toca(); Som.aurora();
    confirma.focus({ preventScroll: true });
    lista.scrollIntoView();
  });
  anoitecer.addEventListener('click', () => {
    hora(false);
    confirma.textContent = '';
    Som.sino(98, .5, 0, 8);
    $('#nome').focus({ preventScroll: true });
  });

  // luz sob o cursor nos botões
  addEventListener('pointermove', ev => {
    const b = ev.target.closest && ev.target.closest('.botao');
    if (b) segueCursor(b, ev);
  }, { passive: true });

  aoRolar();
})();
