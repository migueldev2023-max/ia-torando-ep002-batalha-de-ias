/* ==========================================================================
   VÉSPERA OCA · Motor Interativo, Acústica de Sinos (Web Audio) e Atmosfera
   100% local, sem dependências externas, sem envio de dados.
   ========================================================================== */

(function () {
  'use strict';

  var prefersReducedMotion =
    window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var hasFinePointer =
    window.matchMedia && window.matchMedia('(hover: hover) and (pointer: fine)').matches;

  /* ========================================================================
     1. SINTETIZADOR ACÚSTICO DE BRONZE & TRILHA ADAPTATIVA (Web Audio API)
     ======================================================================== */
  var OrvalmaAudio = (function () {
    var ctx = null;
    var masterGain = null;
    var enabled = false;
    var ostLevel = 1;
    var droneNodes = null;
    var loopTimer = null;
    var stepIndex = 0;

    function ensureContext() {
      if (!ctx) {
        var AudioCtx = window.AudioContext || window.webkitAudioContext;
        if (!AudioCtx) return null;
        ctx = new AudioCtx();
        masterGain = ctx.createGain();
        masterGain.gain.setValueAtTime(0.0001, ctx.currentTime);
        masterGain.connect(ctx.destination);
      }
      if (ctx.state === 'suspended') {
        ctx.resume();
      }
      return ctx;
    }

    function playBell(baseFreq, intensity, durationScale) {
      if (!enabled) return;
      var audio = ensureContext();
      if (!audio) return;

      var now = audio.currentTime;
      var dur = durationScale || 1.0;
      var bellBus = audio.createGain();
      bellBus.gain.setValueAtTime((intensity || 0.45) * 0.32, now);
      bellBus.connect(masterGain);

      // Parciais inarmônicos reais de sino de bronze fundido
      var partials = [
        { ratio: 0.50, gain: 0.38, decay: 4.4 },
        { ratio: 1.00, gain: 0.95, decay: 4.8 },
        { ratio: 1.19, gain: 0.30, decay: 3.4 },
        { ratio: 1.51, gain: 0.42, decay: 2.9 },
        { ratio: 2.01, gain: 0.52, decay: 2.3 },
        { ratio: 2.52, gain: 0.18, decay: 1.7 },
        { ratio: 3.03, gain: 0.12, decay: 1.1 },
        { ratio: 4.12, gain: 0.06, decay: 0.55 }
      ];

      partials.forEach(function (p) {
        var osc = audio.createOscillator();
        var g = audio.createGain();
        osc.type = 'sine';
        var jitter = (Math.random() - 0.5) * 1.4;
        osc.frequency.setValueAtTime(baseFreq * p.ratio + jitter, now);

        var decay = p.decay * dur;
        g.gain.setValueAtTime(0.0001, now);
        g.gain.exponentialRampToValueAtTime(Math.max(0.0002, p.gain), now + 0.008);
        g.gain.exponentialRampToValueAtTime(0.0001, now + 0.008 + decay);

        osc.connect(g);
        g.connect(bellBus);
        osc.start(now);
        osc.stop(now + decay + 0.15);
      });
    }

    function playSoftTone(freq, duration, gainVal, type) {
      if (!enabled) return;
      var audio = ensureContext();
      if (!audio) return;

      var now = audio.currentTime;
      var osc = audio.createOscillator();
      var filter = audio.createBiquadFilter();
      var g = audio.createGain();

      osc.type = type || 'triangle';
      osc.frequency.setValueAtTime(freq, now);

      filter.type = 'lowpass';
      filter.frequency.setValueAtTime(freq * 2.4, now);

      g.gain.setValueAtTime(0.0001, now);
      g.gain.exponentialRampToValueAtTime(gainVal, now + Math.min(0.45, duration * 0.35));
      g.gain.exponentialRampToValueAtTime(0.0001, now + duration);

      osc.connect(filter);
      filter.connect(g);
      g.connect(masterGain);

      osc.start(now);
      osc.stop(now + duration + 0.12);
    }

    function startDrone() {
      var audio = ensureContext();
      if (!audio || droneNodes) return;

      var now = audio.currentTime;
      var droneBus = audio.createGain();
      droneBus.gain.setValueAtTime(0.0001, now);
      droneBus.gain.exponentialRampToValueAtTime(0.11, now + 1.8);

      var lp = audio.createBiquadFilter();
      lp.type = 'lowpass';
      lp.frequency.setValueAtTime(220, now);

      var oscA = audio.createOscillator();
      var oscB = audio.createOscillator();
      oscA.type = 'sawtooth';
      oscB.type = 'triangle';
      oscA.frequency.setValueAtTime(73.42, now); // D2
      oscB.frequency.setValueAtTime(110.0, now); // A2

      oscA.connect(lp);
      oscB.connect(lp);
      lp.connect(droneBus);
      droneBus.connect(masterGain);

      oscA.start(now);
      oscB.start(now);

      droneNodes = { oscA: oscA, oscB: oscB, bus: droneBus };

      // Camada adaptativa periódica reagindo ao número de sinos recuperados (0..3)
      var stringNotes = [146.83, 174.61, 220.0, 233.08, 220.0, 164.81]; // Ré menor sombrio
      var choirNotes = [440.0, 523.25, 587.33]; // Harmônicos etéreos do alvor

      loopTimer = window.setInterval(function () {
        if (!enabled || document.hidden) return;
        stepIndex += 1;

        if (ostLevel >= 1 && stepIndex % 4 === 1) {
          playBell(146.83, 0.24, 0.9);
        }
        if (ostLevel >= 2) {
          var note = stringNotes[stepIndex % stringNotes.length];
          playSoftTone(note, 2.2, 0.055, 'triangle');
        }
        if (ostLevel >= 3 && stepIndex % 2 === 0) {
          var ch = choirNotes[(stepIndex / 2) % choirNotes.length];
          playSoftTone(ch, 3.2, 0.032, 'sine');
          playSoftTone(ch * 1.5, 3.0, 0.018, 'sine');
        }
      }, 1500);
    }

    function stopDrone() {
      if (loopTimer) {
        window.clearInterval(loopTimer);
        loopTimer = null;
      }
      if (droneNodes && ctx) {
        var now = ctx.currentTime;
        try {
          droneNodes.bus.gain.cancelScheduledValues(now);
          droneNodes.bus.gain.setTargetAtTime(0.0001, now, 0.25);
          var nodesToStop = droneNodes;
          window.setTimeout(function () {
            try {
              nodesToStop.oscA.stop();
              nodesToStop.oscB.stop();
            } catch (_) {}
          }, 550);
        } catch (_) {}
        droneNodes = null;
      }
    }

    function setEnabled(nextState) {
      enabled = Boolean(nextState);
      var toggle = document.getElementById('audio-toggle');
      if (toggle) {
        toggle.setAttribute('aria-pressed', enabled ? 'true' : 'false');
        var label = toggle.querySelector('.audio-label');
        if (label) {
          label.textContent = enabled ? 'Som: ativo' : 'Som: desligado';
        }
        toggle.setAttribute(
          'aria-label',
          enabled ? 'Silenciar trilha ambiente e sinos' : 'Ativar trilha ambiente e ressonância dos sinos'
        );
      }

      if (enabled) {
        var audio = ensureContext();
        if (audio) {
          masterGain.gain.cancelScheduledValues(audio.currentTime);
          masterGain.gain.setTargetAtTime(0.85, audio.currentTime, 0.18);
          startDrone();
        }
      } else {
        if (ctx && masterGain) {
          masterGain.gain.cancelScheduledValues(ctx.currentTime);
          masterGain.gain.setTargetAtTime(0.0001, ctx.currentTime, 0.18);
        }
        stopDrone();
      }
    }

    function setOstLevel(lvl) {
      ostLevel = Math.max(0, Math.min(3, lvl));
    }

    function isEnabled() {
      return enabled;
    }

    return {
      setEnabled: setEnabled,
      isEnabled: isEnabled,
      setOstLevel: setOstLevel,
      playBell: playBell,
      playSoftTone: playSoftTone
    };
  })();

  /* ========================================================================
     2. CABEÇALHO, BARRA DE PROGRESSO, SCROLL-SPY & MENU MOBILE
     ======================================================================== */
  var header = document.querySelector('.site-header');
  var scrollBar = document.getElementById('scroll-progress');
  var menuToggle = document.getElementById('menu-toggle');
  var siteNav = document.getElementById('site-nav');
  var navLinks = Array.prototype.slice.call(document.querySelectorAll('.nav-link'));
  var audioToggle = document.getElementById('audio-toggle');

  if (audioToggle) {
    audioToggle.addEventListener('click', function () {
      var next = !OrvalmaAudio.isEnabled();
      OrvalmaAudio.setEnabled(next);
      if (next) {
        OrvalmaAudio.playBell(146.83, 0.42, 0.9);
      }
    });
  }

  if (menuToggle && siteNav) {
    menuToggle.addEventListener('click', function () {
      var open = menuToggle.getAttribute('aria-expanded') === 'true';
      menuToggle.setAttribute('aria-expanded', open ? 'false' : 'true');
      siteNav.classList.toggle('is-open', !open);
    });

    navLinks.forEach(function (link) {
      link.addEventListener('click', function () {
        menuToggle.setAttribute('aria-expanded', 'false');
        siteNav.classList.remove('is-open');
      });
    });
  }

  function updateScrollChrome() {
    var scrollY = window.scrollY || window.pageYOffset || 0;
    if (header) {
      header.classList.toggle('is-scrolled', scrollY > 36);
    }
    if (scrollBar) {
      var maxScroll = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
      var pct = Math.min(100, Math.max(0, (scrollY / maxScroll) * 100));
      scrollBar.style.width = pct.toFixed(2) + '%';
    }
  }

  window.addEventListener('scroll', updateScrollChrome, { passive: true });
  updateScrollChrome();

  // Scroll-spy exato entre as 3 seções existentes
  var sections = ['apresentacao', 'universo', 'lista-de-desejos']
    .map(function (id) { return document.getElementById(id); })
    .filter(Boolean);

  if ('IntersectionObserver' in window && sections.length) {
    var spyObserver = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            var activeId = entry.target.id;
            navLinks.forEach(function (link) {
              link.classList.toggle('is-active', link.getAttribute('data-section-link') === activeId);
            });
          }
        });
      },
      { rootMargin: '-32% 0px -48% 0px', threshold: 0.01 }
    );
    sections.forEach(function (sec) { spyObserver.observe(sec); });
  }

  // Revelação progressiva suave no scroll
  var revealEls = Array.prototype.slice.call(document.querySelectorAll('.reveal'));
  if ('IntersectionObserver' in window && !prefersReducedMotion) {
    var revealObs = new IntersectionObserver(
      function (entries, obs) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            entry.target.classList.add('is-visible');
            obs.unobserve(entry.target);
          }
        });
      },
      { rootMargin: '0px 0px -8% 0px', threshold: 0.08 }
    );
    revealEls.forEach(function (el) { revealObs.observe(el); });
  } else {
    revealEls.forEach(function (el) { el.classList.add('is-visible'); });
  }

  // Luz de lanterna sutil seguindo o ponteiro em desktop
  if (hasFinePointer && !prefersReducedMotion) {
    var pointerActivated = false;
    window.addEventListener(
      'pointermove',
      function (ev) {
        if (!pointerActivated) {
          document.body.classList.add('has-pointer');
          pointerActivated = true;
        }
        document.documentElement.style.setProperty('--cursor-x', ev.clientX + 'px');
        document.documentElement.style.setProperty('--cursor-y', ev.clientY + 'px');
      },
      { passive: true }
    );
  }

  /* ========================================================================
     3. SEÇÃO 1 · CANVAS ATMOSFÉRICO DA HERO + OS TRÊS SINOS DO CÉU
     ======================================================================== */
  var heroCanvas = document.getElementById('hero-canvas');
  var heroSection = document.getElementById('apresentacao');
  var heroKeyart = document.querySelector('.hero-keyart');
  var shockwaves = [];

  function spawnHeroWave(normX, normY, color) {
    shockwaves.push({
      nx: normX,
      ny: normY,
      radius: 14,
      maxRadius: 460,
      alpha: 0.85,
      color: color || '255, 202, 114'
    });
  }

  if (heroCanvas && heroSection) {
    var hCtx = heroCanvas.getContext('2d');
    var particles = [];
    var heroVisible = true;
    var cw = 0;
    var ch = 0;

    function resizeHeroCanvas() {
      var dpr = Math.min(window.devicePixelRatio || 1, 2);
      cw = heroSection.clientWidth;
      ch = heroSection.clientHeight;
      heroCanvas.width = Math.max(1, Math.floor(cw * dpr));
      heroCanvas.height = Math.max(1, Math.floor(ch * dpr));
      hCtx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }

    function initParticles() {
      particles = [];
      var count = cw < 640 ? 28 : 58;
      for (var i = 0; i < count; i++) {
        var isSpectral = i % 5 === 0;
        particles.push({
          x: Math.random() * cw,
          y: Math.random() * ch,
          r: isSpectral ? 1.0 + Math.random() * 1.4 : 0.9 + Math.random() * 2.1,
          vx: (Math.random() - 0.35) * 0.28,
          vy: -(0.18 + Math.random() * 0.45),
          phase: Math.random() * Math.PI * 2,
          alpha: 0.25 + Math.random() * 0.65,
          spectral: isSpectral
        });
      }
    }

    resizeHeroCanvas();
    initParticles();
    window.addEventListener('resize', function () {
      resizeHeroCanvas();
      initParticles();
    });

    if ('IntersectionObserver' in window) {
      var heroObs = new IntersectionObserver(function (entries) {
        heroVisible = entries[0].isIntersecting;
      }, { threshold: 0.02 });
      heroObs.observe(heroSection);
    }

    if (hasFinePointer && !prefersReducedMotion && heroKeyart) {
      heroSection.addEventListener('pointermove', function (ev) {
        var rx = (ev.clientX / Math.max(1, cw) - 0.5) * -14;
        var ry = (ev.clientY / Math.max(1, ch) - 0.5) * -10;
        heroKeyart.style.transform = 'scale(1.045) translate3d(' + rx.toFixed(1) + 'px, ' + ry.toFixed(1) + 'px, 0)';
      }, { passive: true });
    }

    function drawHeroFrame(t) {
      if (heroVisible && !document.hidden) {
        hCtx.clearRect(0, 0, cw, ch);

        if (!prefersReducedMotion) {
          for (var i = 0; i < particles.length; i++) {
            var p = particles[i];
            p.x += p.vx + Math.sin(t * 0.0008 + p.phase) * 0.24;
            p.y += p.vy;

            if (p.y < -12) {
              p.y = ch + 10;
              p.x = cw * (0.28 + Math.random() * 0.72);
            }
            if (p.x > cw + 12) p.x = -10;
            if (p.x < -12) p.x = cw + 10;

            var flicker = 0.65 + 0.35 * Math.sin(t * 0.003 + p.phase);
            var a = p.alpha * flicker;
            var rgb = p.spectral ? '168, 216, 230' : '255, 190, 96';

            hCtx.beginPath();
            hCtx.arc(p.x, p.y, p.r * 2.5, 0, Math.PI * 2);
            hCtx.fillStyle = 'rgba(' + rgb + ', ' + (a * 0.22).toFixed(3) + ')';
            hCtx.fill();

            hCtx.beginPath();
            hCtx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
            hCtx.fillStyle = 'rgba(' + rgb + ', ' + a.toFixed(3) + ')';
            hCtx.fill();
          }
        }

        // Ondas acústicas dos Três Sinos do Céu
        for (var j = shockwaves.length - 1; j >= 0; j--) {
          var sw = shockwaves[j];
          sw.radius += 5.4;
          sw.alpha *= 0.968;
          if (sw.alpha < 0.015 || sw.radius > sw.maxRadius) {
            shockwaves.splice(j, 1);
            continue;
          }
          hCtx.beginPath();
          hCtx.arc(sw.nx * cw, sw.ny * ch, sw.radius, 0, Math.PI * 2);
          hCtx.strokeStyle = 'rgba(' + sw.color + ', ' + sw.alpha.toFixed(3) + ')';
          hCtx.lineWidth = 2.2;
          hCtx.stroke();

          hCtx.beginPath();
          hCtx.arc(sw.nx * cw, sw.ny * ch, sw.radius * 0.76, 0, Math.PI * 2);
          hCtx.strokeStyle = 'rgba(' + sw.color + ', ' + (sw.alpha * 0.45).toFixed(3) + ')';
          hCtx.lineWidth = 1;
          hCtx.stroke();
        }
      }
      window.requestAnimationFrame(drawHeroFrame);
    }

    window.requestAnimationFrame(drawHeroFrame);
  }

  // Interação dos Três Sinos do Céu na Hero
  var bellButtons = Array.prototype.slice.call(document.querySelectorAll('.sky-bell-btn'));
  var heroWhisper = document.getElementById('hero-whisper');
  var heroBellsCount = document.getElementById('hero-bells-count');
  var rungSet = {};
  var bellLore = [
    {
      nx: 0.58,
      ny: 0.24,
      text: 'Sino I · Alvor — “Quando o bronze calou o sol, cada janela acesa virou fronteira em Orvalma.”'
    },
    {
      nx: 0.69,
      ny: 0.30,
      text: 'Sino II · Pacto — “O rei Aldemar pagou com o amanhecer para que a filha voltasse a respirar.”'
    },
    {
      nx: 0.80,
      ny: 0.25,
      text: 'Sino III · Sombra — “Ilca acordou sem sombra no chão, mas com o peso de todas as últimas palavras.”'
    }
  ];

  bellButtons.forEach(function (btn) {
    btn.addEventListener('click', function () {
      var idx = parseInt(btn.getAttribute('data-bell-index'), 10);
      var freq = parseFloat(btn.getAttribute('data-bell-freq')) || 174.61;
      var info = bellLore[idx] || bellLore[1];

      // Ativa áudio suavemente se usuário interagiu diretamente com um sino
      if (!OrvalmaAudio.isEnabled()) {
        OrvalmaAudio.setEnabled(true);
      }
      OrvalmaAudio.playBell(freq, 0.58, 1.05);

      rungSet[idx] = true;
      btn.classList.add('is-rung');
      btn.setAttribute('aria-pressed', 'true');
      btn.classList.remove('is-ringing');
      void btn.offsetWidth;
      btn.classList.add('is-ringing');

      spawnHeroWave(info.nx, info.ny, '255, 202, 114');

      var totalRung = Object.keys(rungSet).length;
      if (heroBellsCount) {
        heroBellsCount.textContent = totalRung + ' / 3 ressoados';
      }
      if (heroWhisper) {
        if (totalRung === 3) {
          heroWhisper.textContent =
            'Os três selos ecoaram sobre Orvalma — um primeiro lampejo corta o céu, mas cabe a Ilca decidir o que merece ser lembrado.';
          spawnHeroWave(0.69, 0.30, '255, 224, 156');
          window.setTimeout(function () {
            OrvalmaAudio.playBell(261.63, 0.45, 1.25);
          }, 260);
        } else {
          heroWhisper.textContent = info.text;
        }
      }
    });
  });

  /* ========================================================================
     4. SEÇÃO 2 · PILAR I: ATLAS DE ORVALMA + "REACENDER O FAROL"
     ======================================================================== */
  var REGIONS = {
    alagados: {
      tag: 'Região I · Costa Submersa',
      title: 'Alagados de Sal',
      img: 'assets/img/regiao-alagados.webp',
      alt: 'Ilustração sombria dos Alagados de Sal com farol distante refletido em águas salgadas sob névoa',
      desc: 'Planícies salinas espelhadas onde sinos afundados marcam o caminho dos Barqueiros. Sem chama, a maré de neblina esconde cais inteiros e desperta Ocos presos ao remo.',
      tacticalOff: 'Estado da área apagada: Caminhos alterados pela bruma · Encontro frequente com Ocos errantes · Rotas secretas acessíveis por escuta.',
      tacticalOn: 'Farol reacendido: Travessias seguras e comércio dos Barqueiros liberados — mas patrulhas que lucram com a escuridão passam a vigiar a margem.'
    },
    candeal: {
      tag: 'Região II · Metrópole Suspensa',
      title: 'Cidade Vertical de Candeal',
      img: 'assets/img/regiao-candeal.webp',
      alt: 'Cidade vertical de Candeal erguida entre penhascos sombrios ligados por pontes suspensas iluminadas por lamparinas',
      desc: 'Torres góticas empilhadas sobre um abismo, costuradas por pontes de ferro e lamparinas suspensas. Nos andares acesos há abrigo; nos níveis apagados, a cidade muda de dono.',
      tacticalOff: 'Estado da área apagada: Pontes recolhidas e atalhos verticais cobertos por névoa · Becos tomados por Ocos sentinelas.',
      tacticalOn: 'Farol reacendido: Elevadores de corrente e oficinas de óleo reabertos — mas coletores da Corte sem Rosto rastreiam a nova chama.'
    },
    bosque: {
      tag: 'Região III · Mata Cristalina',
      title: 'Bosque dos Enforcados de Vidro',
      img: 'assets/img/regiao-bosque.webp',
      alt: 'Floresta retorcida em névoa azulada com relicários translúcidos de vidro suspensos nos galhos e uma lanterna distante',
      desc: 'Troncos petrificados onde relicários de vidro soprado guardam ecos congelados de antigos viajantes. Cada passo faz o vidro tilintar no silêncio.',
      tacticalOff: 'Estado da área apagada: Trilhas mudam entre as árvores · Sussurros mais nítidos revelam memórias ocultas de Ocos.',
      tacticalOn: 'Farol reacendido: Claras do bosque estabilizadas e passagem para o campanário aberta — mas caçadores de vidro convergem para a luz.'
    }
  };

  var activeRegion = 'alagados';
  var beaconLit = false;

  var atlasStage = document.getElementById('atlas-stage');
  var atlasImg = document.getElementById('atlas-image');
  var atlasTag = document.getElementById('atlas-region-tag');
  var atlasPill = document.getElementById('atlas-beacon-pill');
  var atlasTitle = document.getElementById('atlas-title');
  var atlasDesc = document.getElementById('atlas-desc');
  var atlasTactical = document.getElementById('atlas-tactical');
  var beaconToggle = document.getElementById('beacon-toggle');
  var beaconBtnLabel = document.getElementById('beacon-btn-label');
  var beaconHint = document.getElementById('beacon-hint');
  var regionTabs = Array.prototype.slice.call(document.querySelectorAll('.region-tab'));

  function renderAtlas() {
    var data = REGIONS[activeRegion];
    if (!data || !atlasStage) return;

    atlasStage.setAttribute('data-beacon', beaconLit ? 'on' : 'off');
    if (atlasImg && atlasImg.getAttribute('src') !== data.img) {
      atlasImg.style.opacity = '0.35';
      window.setTimeout(function () {
        atlasImg.src = data.img;
        atlasImg.alt = data.alt;
        atlasImg.style.opacity = '1';
      }, 140);
    }
    if (atlasTag) atlasTag.textContent = data.tag;
    if (atlasTitle) atlasTitle.textContent = data.title;
    if (atlasDesc) atlasDesc.textContent = data.desc;
    if (atlasPill) atlasPill.textContent = beaconLit ? 'Farol aceso · Território iluminado' : 'Farol apagado';
    if (atlasTactical) {
      atlasTactical.innerHTML = beaconLit
        ? '<strong>' + data.tacticalOn.split(':')[0] + ':</strong>' + data.tacticalOn.slice(data.tacticalOn.indexOf(':') + 1)
        : '<strong>' + data.tacticalOff.split(':')[0] + ':</strong>' + data.tacticalOff.slice(data.tacticalOff.indexOf(':') + 1);
    }
    if (beaconToggle) beaconToggle.setAttribute('aria-pressed', beaconLit ? 'true' : 'false');
    if (beaconBtnLabel) beaconBtnLabel.textContent = beaconLit ? 'Apagar o farol' : 'Reacender o farol';
    if (beaconHint) {
      beaconHint.textContent = beaconLit
        ? 'A chama protege a vila e estabiliza rotas, mas chama atenção de quem lucra com a noite.'
        : 'Acenda o farol desta região para ver como a chama transforma o território.';
    }
  }

  regionTabs.forEach(function (tab) {
    tab.addEventListener('click', function () {
      activeRegion = tab.getAttribute('data-region') || 'alagados';
      regionTabs.forEach(function (t) {
        var match = t === tab;
        t.classList.toggle('is-active', match);
        t.setAttribute('aria-selected', match ? 'true' : 'false');
      });
      renderAtlas();
      OrvalmaAudio.playBell(activeRegion === 'alagados' ? 164.81 : activeRegion === 'candeal' ? 196.0 : 220.0, 0.25, 0.7);
    });
  });

  if (beaconToggle) {
    beaconToggle.addEventListener('click', function () {
      beaconLit = !beaconLit;
      renderAtlas();
      OrvalmaAudio.playBell(beaconLit ? 293.66 : 130.81, 0.36, 0.85);
    });
  }

  /* ========================================================================
     5. SEÇÃO 2 · PILAR II: PROVA DE CADÊNCIA (APARAR & ÓLEO DA LANTERNA)
     ======================================================================== */
  var rhythmCursor = document.getElementById('rhythm-cursor');
  var parryBtn = document.getElementById('parry-btn');
  var burnOilBtn = document.getElementById('burn-oil-btn');
  var resetCombatBtn = document.getElementById('reset-combat-btn');
  var postureFill = document.getElementById('posture-fill');
  var postureVal = document.getElementById('posture-value');
  var postureWrap = document.getElementById('posture-bar-wrap');
  var oilFill = document.getElementById('oil-fill');
  var oilVal = document.getElementById('oil-value');
  var oilWrap = document.getElementById('oil-bar-wrap');
  var combatFeedback = document.getElementById('combat-feedback');
  var combatBadge = document.getElementById('combat-status-badge');
  var parryFlash = document.getElementById('parry-flash-ring');
  var combatSection = document.getElementById('pilar-combate');

  var enemyPosture = 100;
  var lanternOil = 100;
  var cursorPos = 50;
  var combatVisible = false;

  function syncCombatMeters() {
    if (postureFill) postureFill.style.width = enemyPosture + '%';
    if (postureVal) postureVal.textContent = enemyPosture + '%';
    if (postureWrap) postureWrap.setAttribute('aria-valuenow', String(enemyPosture));

    if (oilFill) oilFill.style.width = lanternOil + '%';
    if (oilVal) oilVal.textContent = lanternOil + '%';
    if (oilWrap) oilWrap.setAttribute('aria-valuenow', String(lanternOil));

    // Gastar óleo literalmente fecha a escuridão sobre a cena de combate!
    var darkness = ((100 - lanternOil) / 100) * 0.92;
    document.documentElement.style.setProperty('--oil-opacity', darkness.toFixed(3));
  }

  if (combatSection && 'IntersectionObserver' in window) {
    var cObs = new IntersectionObserver(function (entries) {
      combatVisible = entries[0].isIntersecting;
    }, { threshold: 0.05 });
    cObs.observe(combatSection);
  } else {
    combatVisible = true;
  }

  if (rhythmCursor) {
    if (!prefersReducedMotion) {
      function tickRhythm(t) {
        if (combatVisible && !document.hidden) {
          cursorPos = 50 + Math.sin(t * 0.0028) * 44;
          rhythmCursor.style.left = cursorPos.toFixed(2) + '%';
        }
        window.requestAnimationFrame(tickRhythm);
      }
      window.requestAnimationFrame(tickRhythm);
    } else {
      // Em movimento reduzido, mantém o pulso centralizado para permitir o teste sem animação contínua
      cursorPos = 50;
      rhythmCursor.style.left = '50%';
    }
  }

  function triggerParryFlash() {
    if (!parryFlash) return;
    parryFlash.classList.remove('is-bursting');
    void parryFlash.offsetWidth;
    parryFlash.classList.add('is-bursting');
  }

  if (parryBtn) {
    parryBtn.addEventListener('click', function () {
      var inSweetSpot = cursorPos >= 38 && cursorPos <= 62;
      if (inSweetSpot) {
        enemyPosture = Math.max(0, enemyPosture - 35);
        triggerParryFlash();
        OrvalmaAudio.playBell(261.63, 0.62, 0.95);
        if (combatBadge) {
          combatBadge.className = 'lab-badge is-perfect';
          combatBadge.textContent = enemyPosture === 0 ? 'Postura quebrada!' : 'Sino ressoou!';
        }
        if (combatFeedback) {
          combatFeedback.innerHTML =
            enemyPosture === 0
              ? '<strong>Postura quebrada!</strong> O sino de Ilca silenciou o Oco — abertura livre para o golpe final de lâmina curta sem gastar óleo.'
              : '<strong>Aparar perfeito!</strong> O bronze ressoou na cadência exata e reduziu a postura do adversário para <strong>' + enemyPosture + '%</strong>.';
        }
      } else {
        OrvalmaAudio.playSoftTone(92.5, 0.35, 0.14, 'sawtooth');
        if (combatBadge) {
          combatBadge.className = 'lab-badge is-miss';
          combatBadge.textContent = 'Fora do tempo';
        }
        if (combatFeedback) {
          combatFeedback.innerHTML =
            '<strong>Ritmo perdido.</strong> Aguarde o marcador atravessar a <em>Janela do Sino</em> ao centro para fazer o bronze ressoar.';
        }
      }
      syncCombatMeters();
    });
  }

  if (burnOilBtn) {
    burnOilBtn.addEventListener('click', function () {
      if (lanternOil <= 0) {
        if (combatBadge) {
          combatBadge.className = 'lab-badge is-miss';
          combatBadge.textContent = 'Sem óleo';
        }
        if (combatFeedback) {
          combatFeedback.innerHTML =
            '<strong>Lanterna apagada!</strong> Você gastou toda a luz disponível — clique em <strong>Reacender</strong> para recarregar o óleo.';
        }
        return;
      }

      lanternOil = Math.max(0, lanternOil - 25);
      enemyPosture = Math.max(0, enemyPosture - 20);
      OrvalmaAudio.playSoftTone(196.0, 0.45, 0.12, 'sawtooth');
      if (combatBadge) {
        combatBadge.className = 'lab-badge is-perfect';
        combatBadge.textContent = 'Chama lançada';
      }
      if (combatFeedback) {
        combatFeedback.innerHTML =
          '<strong>Chama da lanterna disparada!</strong> Dano imediato aplicado (postura em <strong>' +
          enemyPosture +
          '%</strong>), mas a escuridão fechou ao redor — óleo restante: <strong>' +
          lanternOil +
          '%</strong>.';
      }
      syncCombatMeters();
    });
  }

  if (resetCombatBtn) {
    resetCombatBtn.addEventListener('click', function () {
      enemyPosture = 100;
      lanternOil = 100;
      if (combatBadge) {
        combatBadge.className = 'lab-badge';
        combatBadge.textContent = 'Lanterna recarregada';
      }
      if (combatFeedback) {
        combatFeedback.innerHTML =
          'Óleo restaurado e postura do Oco reiniciada. Teste novamente a janela do sino ou o custo da chama.';
      }
      syncCombatMeters();
    });
  }

  syncCombatMeters();

  /* ========================================================================
     6. SEÇÃO 2 · PILAR III: DILEMA DO OCO & ALIANÇAS DAS 3 FACÇÕES
     ======================================================================== */
  var CHOICES = {
    cumprir: {
      pavio: { pct: 84, label: 'Aliada' },
      barqueiros: { pct: 56, label: 'Neutra' },
      corte: { pct: 22, label: 'Hostil' },
      outcome:
        '<strong>Desfecho na vila:</strong> As lamparinas da vila baixa voltam a queimar e a Guarda do Pavio abre o arsenal para Ilca — mas a Corte fecha seus portões de mármore. <em>Rumo: Alvorada Frágil.</em>'
    },
    guardar: {
      pavio: { pct: 42, label: 'Desconfiada' },
      barqueiros: { pct: 86, label: 'Aliada' },
      corte: { pct: 50, label: 'Neutra' },
      outcome:
        '<strong>Desfecho na vila:</strong> O segredo morre com o Oco; os Barqueiros honram o silêncio e liberam rotas ocultas nos Alagados, embora metade de Candeal permaneça no breu. <em>Rumo: Vigília Silenciosa.</em>'
    },
    usar: {
      pavio: { pct: 18, label: 'Hostil' },
      barqueiros: { pct: 34, label: 'Desconfiada' },
      corte: { pct: 90, label: 'Aliada' },
      outcome:
        '<strong>Desfecho na vila:</strong> A Corte sem Rosto absorve a ponte norte e recompensa Ilca com badalos proibidos — mas os faróis da vila se apagam de vez. <em>Rumo: A Noite Continua.</em>'
    }
  };

  var choiceBtns = Array.prototype.slice.call(document.querySelectorAll('.choice-btn'));
  var fPavio = document.getElementById('faction-pavio');
  var fPavioVal = document.getElementById('faction-pavio-val');
  var fBarq = document.getElementById('faction-barqueiros');
  var fBarqVal = document.getElementById('faction-barqueiros-val');
  var fCorte = document.getElementById('faction-corte');
  var fCorteVal = document.getElementById('faction-corte-val');
  var choiceOutcome = document.getElementById('choice-outcome');

  choiceBtns.forEach(function (btn) {
    btn.addEventListener('click', function () {
      var key = btn.getAttribute('data-choice');
      var cfg = CHOICES[key];
      if (!cfg) return;

      choiceBtns.forEach(function (b) {
        var sel = b === btn;
        b.classList.toggle('is-selected', sel);
        b.setAttribute('aria-pressed', sel ? 'true' : 'false');
      });

      if (fPavio) fPavio.style.width = cfg.pavio.pct + '%';
      if (fPavioVal) fPavioVal.textContent = cfg.pavio.label;
      if (fBarq) fBarq.style.width = cfg.barqueiros.pct + '%';
      if (fBarqVal) fBarqVal.textContent = cfg.barqueiros.label;
      if (fCorte) fCorte.style.width = cfg.corte.pct + '%';
      if (fCorteVal) fCorteVal.textContent = cfg.corte.label;
      if (choiceOutcome) choiceOutcome.innerHTML = cfg.outcome;

      OrvalmaAudio.playBell(key === 'cumprir' ? 220.0 : key === 'guardar' ? 174.61 : 138.59, 0.32, 0.85);
    });
  });

  /* ========================================================================
     7. SEÇÃO 2 · PILAR IV: BADALOS & TRILHA ADAPTATIVA (0..3 SINOS)
     ======================================================================== */
  var BADALOS = {
    vigilia: {
      kicker: 'Caminho da Vigília · Badalo de Bronze',
      title: 'Eco das Sentinelas',
      desc: 'Um aparar perfeito libera uma onda sonora que repele múltiplos Ocos e restaura parte do óleo da lanterna sem quebrar sua guarda.',
      traits: ['Postura +35%', 'Consumo de óleo −20%', 'Ressonância em área'],
      freq: 220.0
    },
    brasa: {
      kicker: 'Caminho da Brasa · Badalo Incandescente',
      title: 'Batida de Cinza Viva',
      desc: 'Inflama o malho de sineira com óleo da lanterna: cada impacto deixa um rastro de brasas que estilhaça defesas pesadas no escuro.',
      traits: ['Dano de fogo +45%', 'Quebra de armadura', 'Alto custo de luz'],
      freq: 293.66
    },
    murmurio: {
      kicker: 'Caminho do Murmúrio · Badalo de Vidro',
      title: 'Escuta Sem Passos',
      desc: 'Reduz o brilho da lanterna ao mínimo para atravessar áreas apagadas sem ser notada e ouvir as últimas palavras dos Ocos antes do combate.',
      traits: ['Passos silenciosos', 'Escuta à distância', 'Contato pacífico'],
      freq: 174.61
    }
  };

  var badaloCards = Array.prototype.slice.call(document.querySelectorAll('.badalo-card'));
  var badaloStage = document.getElementById('badalo-stage');
  var badaloKicker = document.getElementById('badalo-kicker');
  var badaloTitle = document.getElementById('badalo-skill-title');
  var badaloDesc = document.getElementById('badalo-skill-desc');
  var badaloTraits = document.getElementById('badalo-traits');

  badaloCards.forEach(function (card) {
    card.addEventListener('click', function () {
      var key = card.getAttribute('data-path');
      var data = BADALOS[key];
      if (!data) return;

      badaloCards.forEach(function (c) {
        var active = c === card;
        c.classList.toggle('is-active', active);
        c.setAttribute('aria-selected', active ? 'true' : 'false');
      });

      if (badaloStage) badaloStage.setAttribute('data-active-path', key);
      if (badaloKicker) badaloKicker.textContent = data.kicker;
      if (badaloTitle) badaloTitle.textContent = data.title;
      if (badaloDesc) badaloDesc.textContent = data.desc;
      if (badaloTraits) {
        badaloTraits.innerHTML = data.traits
          .map(function (t) { return '<span>' + t + '</span>'; })
          .join('');
      }
      OrvalmaAudio.playBell(data.freq, 0.34, 0.85);
    });
  });

  // Console de Trilha Adaptativa por Sinos Recuperados
  var ostSteps = Array.prototype.slice.call(document.querySelectorAll('.ost-step'));
  var ostLayers = Array.prototype.slice.call(document.querySelectorAll('#ost-layers li'));
  var ostStatus = document.getElementById('ost-bell-status');
  var ostNote = document.getElementById('ost-note');

  ostSteps.forEach(function (stepBtn) {
    stepBtn.addEventListener('click', function () {
      var level = parseInt(stepBtn.getAttribute('data-ost-level'), 10);
      if (isNaN(level)) level = 0;

      ostSteps.forEach(function (b) {
        var active = b === stepBtn;
        b.classList.toggle('is-active', active);
        b.setAttribute('aria-pressed', active ? 'true' : 'false');
      });

      ostLayers.forEach(function (li) {
        var req = parseInt(li.getAttribute('data-layer'), 10);
        li.classList.toggle('is-lit', req <= level);
      });

      if (ostStatus) {
        ostStatus.textContent = level + ' / 3 ' + (level === 1 ? 'sino ativo' : 'sinos ativos');
      }

      // Interação direta na trilha ativa o sintetizador para demonstração imediata
      OrvalmaAudio.setOstLevel(level);
      if (!OrvalmaAudio.isEnabled()) {
        OrvalmaAudio.setEnabled(true);
      }

      if (level === 0) {
        OrvalmaAudio.playSoftTone(73.42, 1.8, 0.08, 'triangle');
      } else if (level === 1) {
        OrvalmaAudio.playBell(146.83, 0.48, 1.0);
      } else if (level === 2) {
        OrvalmaAudio.playBell(174.61, 0.46, 1.0);
        OrvalmaAudio.playSoftTone(220.0, 2.0, 0.07, 'triangle');
      } else {
        OrvalmaAudio.playBell(220.0, 0.50, 1.15);
        window.setTimeout(function () {
          OrvalmaAudio.playBell(293.66, 0.42, 1.15);
        }, 210);
        OrvalmaAudio.playSoftTone(587.33, 2.8, 0.045, 'sine');
      }

      if (ostNote) {
        var labels = [
          'Nenhum sino recuperado: apenas o bordão grave e o vento frio de Orvalma.',
          '1 sino recuperado: badaladas graves em bronze acompanham a exploração.',
          '2 sinos recuperados: cordas friccionadas aprofundam o tema das regiões.',
          '3 sinos recuperados: coro espectral e harmônicos anunciam o retorno da manhã.'
        ];
        ostNote.textContent = labels[level];
      }
    });
  });

  /* ========================================================================
     8. SEÇÃO 3 · COMPARADOR DE EDIÇÕES + FORMULÁRIO DE LISTA DE DESEJOS
     ======================================================================== */
  var EDITIONS = {
    padrao: {
      title: 'Edição Padrão',
      badge: 'Edição essencial · Digital e física (fictícia)',
      items: ['Jogo base completo de Véspera Oca']
    },
    colecionador: {
      title: 'Edição Colecionador',
      badge: 'Destaque: Réplica do sino de Ilca + 4 itens físicos',
      items: [
        'Jogo base completo',
        'Livro de arte em capa dura',
        'Mapa ilustrado de Orvalma',
        'Trilha sonora oficial',
        'Réplica em bronze do sino de Ilca'
      ]
    }
  };

  var editionTabs = Array.prototype.slice.call(document.querySelectorAll('.edition-tab'));
  var editionSubtitle = document.getElementById('edition-subtitle');
  var editionBadge = document.getElementById('edition-art-badge');
  var editionList = document.getElementById('edition-list');
  var editionImg = document.querySelector('.edition-art-frame img');

  editionTabs.forEach(function (tab) {
    tab.addEventListener('click', function () {
      var key = tab.getAttribute('data-edition');
      var ed = EDITIONS[key];
      if (!ed) return;

      editionTabs.forEach(function (t) {
        var active = t === tab;
        t.classList.toggle('is-active', active);
        t.setAttribute('aria-selected', active ? 'true' : 'false');
      });

      if (editionSubtitle) editionSubtitle.textContent = ed.title;
      if (editionBadge) editionBadge.textContent = ed.badge;
      if (editionList) {
        editionList.innerHTML = ed.items
          .map(function (item) { return '<li>' + item + '</li>'; })
          .join('');
      }
      if (editionImg) {
        editionImg.style.filter = key === 'padrao' ? 'brightness(0.84) saturate(0.86)' : 'brightness(1) saturate(1.04)';
      }
    });
  });

  // Formulário de pré-registro: mantém estritamente o comportamento seguro local original
  var form = document.getElementById('inscricao');
  var platSelect = document.getElementById('plataforma');
  var platPicks = Array.prototype.slice.call(document.querySelectorAll('.plat-pick'));
  var confirmacao = document.getElementById('confirmacao');

  function syncPlatformPicks(value) {
    platPicks.forEach(function (btn) {
      btn.classList.toggle('is-picked', btn.getAttribute('data-plat') === value);
    });
  }

  platPicks.forEach(function (btn) {
    btn.addEventListener('click', function () {
      var val = btn.getAttribute('data-plat') || '';
      if (platSelect) {
        platSelect.value = val;
      }
      syncPlatformPicks(val);
    });
  });

  if (platSelect) {
    platSelect.addEventListener('change', function () {
      syncPlatformPicks(platSelect.value);
    });
  }

  if (form) {
    // Botão só habilita com JS, para os dados nunca saírem da página.
    var submitBtn = form.querySelector('button[type="submit"]');
    if (submitBtn) {
      submitBtn.disabled = false;
    }

    form.addEventListener('submit', function (evento) {
      evento.preventDefault();
      var nome = form.elements.nome ? form.elements.nome.value.trim() : '';
      var plataforma = form.elements.plataforma ? form.elements.plataforma.value : '';

      if (confirmacao) {
        confirmacao.textContent =
          'Inscrição fictícia confirmada, ' + nome + ' (' + plataforma + '). Nada foi enviado.';
        confirmacao.classList.remove('is-visible');
        void confirmacao.offsetWidth;
        confirmacao.classList.add('is-visible');
      }

      OrvalmaAudio.playBell(261.63, 0.45, 1.05);
      form.reset();
      syncPlatformPicks('');
    });
  }
})();
