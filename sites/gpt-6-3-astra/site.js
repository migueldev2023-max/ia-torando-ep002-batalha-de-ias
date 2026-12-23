'use strict';

const find = selector => document.querySelector(selector);

const form = find('#inscricao');
const success = find('.success');
const message = find('#confirmacao');
form.addEventListener('submit', event => {
  event.preventDefault();
  const name = form.elements.nome.value.trim();
  const platform = form.elements.plataforma.value;
  if (!name || !platform || !form.reportValidity()) return;
  form.reset();
  form.hidden = true;
  success.hidden = false;
  message.textContent = name + ', sua inscrição fictícia para ' + platform + ' está confirmada.';
  success.querySelector('h3').focus();
});
form.querySelector('button').disabled = false;
find('#again').addEventListener('click', () => {
  success.hidden = true;
  message.textContent = '';
  form.hidden = false;
  form.elements.nome.focus();
});

const header = find('.masthead');
const toggle = find('#toggle');
const links = [...document.querySelectorAll('#menu a')];
const sections = links.map(link => find(link.hash));
function setMenu(open) {
  header.classList.toggle('expanded', open);
  toggle.setAttribute('aria-expanded', String(open));
}
toggle.hidden = false;
toggle.addEventListener('click', event => {
  const open = !header.classList.contains('expanded');
  setMenu(open);
  if (open && event.detail === 0) links[0].focus();
});
document.addEventListener('click', event => {
  if (!header.contains(event.target) || event.target.closest('a')) setMenu(false);
});
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && header.classList.contains('expanded')) {
    setMenu(false);
    toggle.focus();
  }
});
header.addEventListener('focusout', event => {
  if (event.relatedTarget && !header.contains(event.relatedTarget)) setMenu(false);
});
function updateNavigation() {
  header.classList.toggle('solid', window.scrollY > 30);
  let active = 0;
  sections.forEach((section, index) => {
    if (section.getBoundingClientRect().top <= window.innerHeight * .36) active = index;
  });
  if (Math.ceil(window.scrollY + window.innerHeight) >= document.documentElement.scrollHeight) {
    active = sections.length - 1;
  }
  links.forEach((link, index) => {
    if (index === active) link.setAttribute('aria-current', 'location');
    else link.removeAttribute('aria-current');
  });
}
window.addEventListener('scroll', updateNavigation, {passive:true});
window.addEventListener('resize', () => {
  if (!toggle.offsetWidth) setMenu(false);
  updateNavigation();
});
window.addEventListener('pageshow', updateNavigation);
updateNavigation();

const gallery = find('.gallery');
const scenes = [...document.querySelectorAll('.view')];
const locations = ['Candeal sob a lua', 'Bosque dos Enforcados de Vidro', 'O eclipse de Orvalma'];
let current = 0;
function changeScene(step) {
  scenes[current].classList.remove('current');
  current = (current + step + scenes.length) % scenes.length;
  scenes[current].classList.add('current');
  find('.count span').textContent = String(current + 1).padStart(2, '0');
  find('.count i').style.setProperty('--progress', current * 100 + '%');
  gallery.querySelector('.count').title = locations[current];
  find('#landscape').textContent = locations[current] + ', paisagem ' + (current + 1) + ' de ' + scenes.length;
}
find('.next').addEventListener('click', () => changeScene(1));
find('.previous').addEventListener('click', () => changeScene(-1));
gallery.addEventListener('keydown', event => {
  if (event.key === 'ArrowLeft') changeScene(-1);
  if (event.key === 'ArrowRight') changeScene(1);
});
gallery.querySelector('.count').title = locations[current];
gallery.hidden = false;
let start;
const hero = find('#apresentacao');
hero.addEventListener('touchstart', event => {
  start = event.touches.length === 1 ? event.touches[0] : null;
}, {passive:true});
hero.addEventListener('touchend', event => {
  if (!start) return;
  const end = event.changedTouches[0];
  const dx = end.clientX - start.clientX;
  if (Math.abs(dx) > 55 && Math.abs(dx) > 1.8 * Math.abs(end.clientY - start.clientY)) {
    changeScene(dx < 0 ? 1 : -1);
  }
  start = null;
}, {passive:true});

const motes = find('.motes');
if ('IntersectionObserver' in window) {
  const observer = new IntersectionObserver(([entry]) => {
    hero.classList.toggle('paused', !entry.isIntersecting);
  });
  observer.observe(hero);
}
for (let i = 0; i < 41; i++) {
  const spark = document.createElement('i');
  spark.style.left = (Math.random() * 100) + '%';
  spark.style.bottom = (Math.random() * 36) + '%';
  spark.style.animationDuration = (7 + Math.random() * 13) + 's';
  spark.style.animationDelay = (-Math.random() * 18) + 's';
  motes.append(spark);
}

// Síntese local. O contexto só é criado após um gesto explícito.
const AudioEngine = window.AudioContext || window.webkitAudioContext;
const audioButton = find('#som');
const bellButton = find('#tocar');
let context, ambience, interval, melodyIndex = 0, bellIndex = 0;
async function prepareSound() {
  context ??= new AudioEngine();
  if (context.state === 'suspended') await context.resume();
}
function tone(bus, frequency, amplitude, delay, attack, length) {
  const wave = context.createOscillator();
  const envelope = context.createGain();
  const at = context.currentTime + delay;
  wave.frequency.value = frequency;
  envelope.gain.setValueAtTime(0, at);
  envelope.gain.linearRampToValueAtTime(amplitude, at + attack);
  envelope.gain.exponentialRampToValueAtTime(.00001, at + length);
  wave.connect(envelope).connect(bus);
  wave.start(at);
  wave.stop(at + length + .1);
}
function bell(bus, root, volume) {
  // Parciais inarmônicos para o ataque metálico e o decaimento do bronze.
  const partials = [[.5,.42,7],[1,1,9],[1.2,.4,5.8],[1.51,.29,4.2],[2.03,.22,3.5],[2.71,.14,1.7],[3.06,.1,1.4],[4.18,.08,1]];
  for (const [ratio, gain, length] of partials) {
    tone(bus, root * ratio, gain * volume, 0, .012, length);
    tone(bus, root * ratio + 1.15, gain * volume * .33, .19, .09, length);
  }
}
function phrase() {
  const chord = [73.42, 87.31, 65.41, 55][melodyIndex % 4];
  [1,1.005,1.5,2,3].forEach((ratio, i) => tone(ambience, chord * ratio, .043 / (1 + i * .25), i * .14, 2.8, 17));
  bell(ambience, [293.66,440,392,329.63,349.23,261.63][melodyIndex % 6], .028);
  melodyIndex++;
}
function stopAmbience() {
  clearInterval(interval);
  if (!ambience) return;
  const old = ambience;
  ambience = null;
  old.gain.setTargetAtTime(0, context.currentTime, .085);
  setTimeout(() => old.disconnect(), 700);
  audioButton.setAttribute('aria-pressed','false');
  find('.sound-label').textContent = 'Ativar som';
  audioButton.title = 'Ativar som ambiente';
}
if (AudioEngine) {
  audioButton.hidden = false;
  find('.chime').hidden = false;
  audioButton.addEventListener('click', async () => {
    if (ambience) return stopAmbience();
    await prepareSound();
    if (ambience) return;
    ambience = context.createGain();
    ambience.connect(context.destination);
    phrase();
    interval = setInterval(phrase, 6200);
    audioButton.setAttribute('aria-pressed','true');
    find('.sound-label').textContent = 'Desativar som';
    audioButton.title = 'Desativar som ambiente';
  });
  bellButton.addEventListener('click', async () => {
    if (bellButton.hasAttribute('aria-disabled')) return;
    await prepareSound();
    bellButton.setAttribute('aria-disabled', 'true');
    bell(context.destination, [196,233.08,293.66][bellIndex], .115);
    const voice = ['Vigília', 'Brasa', 'Murmúrio'][bellIndex];
    const artwork = find('.bell-art');
    artwork.dataset.voice = voice;
    find('#note').textContent = voice + ' ressoa em Orvalma.';
    bellButton.querySelector('span').textContent = voice;
    bellIndex = (bellIndex + 1) % 3;
    bellButton.classList.add('ring');
    setTimeout(() => {
      bellButton.classList.remove('ring');
      delete artwork.dataset.voice;
      bellButton.removeAttribute('aria-disabled');
      bellButton.querySelector('span').textContent = 'Tocar o sino';
    }, 1450);
  });
  document.addEventListener('visibilitychange', () => {
    if (!context) return;
    if (document.hidden) {
      clearInterval(interval);
      context.suspend();
    } else {
      context.resume();
      if (ambience) interval = setInterval(phrase, 6200);
    }
  });
  window.addEventListener('pagehide', stopAmbience);
}
