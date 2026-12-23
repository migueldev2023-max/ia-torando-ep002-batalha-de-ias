// Verificação do site num Chrome sem janela. Uso, na raiz do projeto: node fonte/verifica.mjs
// Sobe um servidor local, confere texto, seções, interações, inscrição, erros e requisições externas.
import { spawn } from 'node:child_process';
import { createServer } from 'node:http';
import { readFile, mkdtemp, rm } from 'node:fs/promises';
import { join, extname, dirname } from 'node:path';
import { tmpdir } from 'node:os';
import { fileURLToPath } from 'node:url';
import assert from 'node:assert/strict';

const raiz = dirname(dirname(fileURLToPath(import.meta.url)));
const chrome = process.env.CHROME || 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const TIPOS = { '.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript', '.webp': 'image/webp', '.png': 'image/png', '.svg': 'image/svg+xml', '.woff2': 'font/woff2' };
const faltou = [];
const srv = createServer(async (q, r) => {
  const p = new URL(q.url, 'http://x').pathname;
  try { const b = await readFile(join(raiz, p === '/' ? 'index.html' : p)); r.writeHead(200, { 'content-type': TIPOS[extname(p || '.html')] || 'text/html' }); r.end(b); }
  catch { if (p !== '/favicon.ico') faltou.push(p); r.writeHead(404); r.end(); }
}).listen(0, '127.0.0.1');
await new Promise(r => srv.once('listening', r));
const url = `http://127.0.0.1:${srv.address().port}/`;

const perfil = await mkdtemp(join(tmpdir(), 'vespera-')), porta = 9222 + Math.floor(Math.random() * 700);
const proc = spawn(chrome, ['--headless=new', `--remote-debugging-port=${porta}`, `--user-data-dir=${perfil}`, '--mute-audio', '--no-first-run', '--window-size=1440,900', 'about:blank'], { stdio: 'ignore' });
const dorme = ms => new Promise(r => setTimeout(r, ms));
let alvo;
for (let i = 0; i < 80 && !alvo; i++) { await dorme(150); alvo = await fetch(`http://127.0.0.1:${porta}/json`).then(r => r.json()).then(l => l.find(x => x.type === 'page')).catch(() => null); }
const ws = new WebSocket(alvo.webSocketDebuggerUrl);
await new Promise(r => { ws.onopen = r; });
const erros = [], externas = [], espera = new Map();
let n = 0;
ws.onmessage = ({ data }) => {
  const m = JSON.parse(data);
  if (m.id) { espera.get(m.id)(m.result); espera.delete(m.id); }
  if (m.method === 'Runtime.exceptionThrown') erros.push(m.params.exceptionDetails.exception?.description);
  if (m.method === 'Runtime.consoleAPICalled' && m.params.type !== 'log') erros.push(m.params.args.map(a => a.value).join(' '));
  if (m.method === 'Network.requestWillBeSent' && !/^(http:\/\/127\.0\.0\.1|data:|blob:)/.test(m.params.request.url)) externas.push(m.params.request.url);
};
const cmd = (method, params = {}) => new Promise(r => { espera.set(++n, r); ws.send(JSON.stringify({ id: n, method, params })); });
const js = async e => { const r = await cmd('Runtime.evaluate', { expression: e, awaitPromise: true, returnByValue: true }); if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception.description); return r.result.value; };

try {
  for (const d of ['Runtime', 'Network', 'Page']) await cmd(d + '.enable');
  await cmd('Page.navigate', { url }); await dorme(4500);
  assert.deepEqual(await js(`[...document.querySelectorAll('main section')].map(s => s.id)`), ['apresentacao', 'universo', 'lista-de-desejos']);
  const texto = await js(`document.body.textContent.replace(/\\s+/g, ' ')`);
  for (const t of ['O sol parou de nascer. Alguém precisa lembrar por quê.', 'Um RPG de ação e aventura em fantasia sombria. No reino de Orvalma, a noite dura há sete anos. Você é Ilca, sineira de uma vila esquecida, que desperta sem sombra e descobre que consegue ouvir as últimas palavras dos mortos. Para trazer a manhã de volta, ela precisa encontrar os três sinos que selaram o céu e decidir o que merece ser lembrado.', 'Lançamento previsto para o 3º trimestre de 2028.', 'Há sete anos, o rei Aldemar trocou o amanhecer pela vida da filha. Três sinos selaram o acordo. Desde então, Orvalma vive à luz de lamparinas, e quem morre no escuro não descansa: vira um Oco, um corpo que repete o último gesto até que alguém o ouça.', 'Mundo: um reino preso na mesma noite', 'Explore regiões interligadas, como os Alagados de Sal, a cidade vertical de Candeal e o Bosque dos Enforcados de Vidro. A luz é território: vilas com lamparinas acesas oferecem abrigo e comércio, enquanto as áreas apagadas mudam de caminhos e de habitantes. Reacender um farol abre rotas, mas também atrai quem lucra com a escuridão.', 'Combate: aço, chama e escuta', 'Lute com o malho de sineira, lâminas curtas e uma lanterna que serve de escudo e de arma. Cada inimigo tem um ritmo: aparar no tempo certo faz o sino de Ilca ressoar e quebra a postura do adversário. O óleo da lanterna é limitado, então gastar luz para ferir significa enxergar menos.', 'Escolhas e narrativa: o que você decide lembrar', 'Ao ouvir um morto, você pode cumprir o último pedido, guardar o segredo ou usá-lo contra os vivos. As decisões alteram alianças entre a Guarda do Pavio, os Barqueiros e a corte sem rosto, mudam o destino de vilas inteiras e levam a finais diferentes, incluindo um em que a noite continua.', 'Trilha e progressão: os badalos', 'Fragmentos de sino, chamados badalos, liberam habilidades em três caminhos: Vigília (defesa e suporte), Brasa (dano e fogo) e Murmúrio (furtividade e contato com os Ocos). A trilha musical reage à progressão: cada sino recuperado acrescenta vozes e instrumentos aos temas das regiões.', 'Faça seu pré-registro para acompanhar o lançamento de Véspera Oca.', 'Estúdio Lanterna Torta (fictício)', '3º trimestre de 2028 (previsão fictícia)', 'PC, PlayStation 5, Xbox Series X|S', 'Não recomendado para menores de 16 anos (fictícia)', 'Jogo base, livro de arte, mapa de Orvalma, trilha sonora e réplica do sino de Ilca', 'Quero receber novidades (opção fictícia)', 'Demonstração: nenhum dado é enviado ou armazenado.', 'Véspera Oca é um jogo fictício. Estúdio Lanterna Torta, produção demonstrativa.']) assert.ok(texto.includes(t), 'texto original ausente: ' + t.slice(0, 60));
  assert.equal(await js(`document.querySelector('.palco').classList.contains('viva')`), true, 'WebGL não iniciou');
  await js(`document.querySelectorAll('.regiao').forEach(b => b.click())`);
  assert.match(await js(`document.getElementById('farois').textContent`), /^Três faróis/);
  await js(`document.querySelector('[value=usar]').click()`);
  assert.equal(await js(`document.querySelector('.vila').dataset.escolha`), 'usar');
  // duelo: aparar sempre fora do tempo gasta os cinco óleos
  await js(`(async () => { aparar.click(); for (let i = 0; i < 90 && !/óleo acabou/.test(document.getElementById('duelo-aviso').textContent); i++) { aparar.click(); await new Promise(r => setTimeout(r, 100)); } })()`);
  assert.match(await js(`document.getElementById('duelo-aviso').textContent`), /óleo acabou/);
  // formulário: vazio e só com espaços não passam; válido confirma e amanhece
  assert.equal(await js(`inscricao.checkValidity()`), false);
  await js(`nome.value = '   '; email.value = 'a@b.co'; plataforma.value = 'PC'`);
  assert.equal(await js(`inscricao.checkValidity()`), false);
  await js(`nome.value = ' <b>Ana</b> '; inscricao.requestSubmit()`);
  assert.equal(await js(`document.querySelector('#confirmacao span').textContent`), 'Inscrição fictícia confirmada, <b>Ana</b> (PC). Nada foi enviado.');
  assert.equal(await js(`document.documentElement.dataset.hora`), 'aurora');
  await js(`anoitecer.click()`);
  assert.equal(await js(`document.documentElement.dataset.hora + nome.value`), 'noite');
  for (const w of [320, 390, 820, 1024, 1920]) {
    await cmd('Emulation.setDeviceMetricsOverride', { width: w, height: 800, deviceScaleFactor: 1, mobile: w < 900 }); await dorme(400);
    assert.ok(await js(`document.documentElement.scrollWidth <= innerWidth`), 'rolagem lateral em ' + w);
  }
  assert.deepEqual([erros, externas, faltou], [[], [], []]);
  console.log('Tudo certo: textos, seções, interações, inscrição, sem erros, sem requisições externas.');
} finally {
  ws.close(); proc.kill(); srv.close(); await dorme(600);
  await rm(perfil, { recursive: true, force: true, maxRetries: 5, retryDelay: 300 }).catch(() => {});
}
