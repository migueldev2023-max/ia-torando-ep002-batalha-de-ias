import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.dirname(fileURLToPath(import.meta.url));

const SITES = [
  { name: 'Base (Vespera Oca HTML cru)', port: 4100, dir: path.join(ROOT, 'projeto-base') },
  { name: 'Gemini Neon (Extra)', port: 4101, dir: path.join(ROOT, 'sites', 'gemini-neon') },
  { name: 'Claude Opus 5.6 (Extra)', port: 4102, dir: path.join(ROOT, 'sites', 'claude-opus-5-6') },
  { name: 'GPT-6.3 Astra (Extra)', port: 4103, dir: path.join(ROOT, 'sites', 'gpt-6-3-astra') },
];

const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.mjs': 'application/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.webp': 'image/webp',
  '.woff2': 'font/woff2',
  '.woff': 'font/woff',
  '.ttf': 'font/ttf',
  '.otf': 'font/otf',
  '.txt': 'text/plain; charset=utf-8',
};

for (const site of SITES) {
  const server = http.createServer((req, res) => {
    const urlPath = decodeURIComponent((req.url || '/').split('?')[0]);
    const relPath = urlPath === '/' ? 'index.html' : urlPath.replace(/^\/+/, '');
    let filePath = path.resolve(site.dir, relPath);
    if (!filePath.startsWith(path.resolve(site.dir))) {
      res.writeHead(403);
      res.end('Forbidden');
      return;
    }
    if (fs.existsSync(filePath) && fs.statSync(filePath).isDirectory()) {
      filePath = path.join(filePath, 'index.html');
    }
    if (!fs.existsSync(filePath)) {
      res.writeHead(404);
      res.end('Not Found');
      return;
    }
    const ext = path.extname(filePath).toLowerCase();
    res.writeHead(200, { 'Content-Type': MIME[ext] || 'application/octet-stream', 'Cache-Control': 'no-store' });
    fs.createReadStream(filePath).pipe(res);
  });
  server.listen(site.port, '127.0.0.1', () => {
    console.log(`[OK] ${site.name} -> http://127.0.0.1:${site.port}`);
  });
}
