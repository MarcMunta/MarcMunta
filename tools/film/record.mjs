// Shoots the README films with the portfolio's engine.
//
//   node record.mjs --portfolio ../../../../../Portfolio --out <folder> [--only hero-dark-wide,...] [--fps 12]
//
// Needs the portfolio built (`npm run build` leaves its fonts and stylesheet in
// `out/`) and Playwright's Chromium. Every film becomes a folder of PNG frames;
// encode.py turns them into the animated WebP files of the README.
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const options = Object.fromEntries(process.argv.slice(2).join(' ').split('--').filter(Boolean).map((pair) => pair.trim().split(/\s+/)));
const portfolio = path.resolve(options.portfolio);
const out = path.resolve(options.out);
const fps = Number(options.fps || 12);
const only = options.only?.split(',');
const playwright = process.env.PLAYWRIGHT || 'playwright';
const { chromium } = await import(playwright.includes('/') ? pathToFileURL(playwright).href : playwright);

// GitHub shows a profile README about 846 px wide on a computer and between
// 300 and 360 px on a phone.
const SHAPES = {
  wide: { width: 846, height: 400, scale: 1.5 },
  tall: { width: 360, height: 400, scale: 1.75 },
};
const COVER = { wide: 500, tall: 480 };

const css = fs.readdirSync(path.join(portfolio, 'out/_next/static/css')).filter((file) => file.endsWith('.css'));
const fontClass = fs.readFileSync(path.join(portfolio, 'out/index.html'), 'utf8').match(/<html[^>]*class="([^"]*)"/)[1];
const page = `<!DOCTYPE html><html lang="es" data-theme="dark" class="${fontClass}"><meta charset="utf-8">
${css.map((file) => `<link rel="stylesheet" href="/out/_next/static/css/${file}">`).join('')}
<style>body{overflow:hidden}canvas{position:fixed;inset:0;width:100vw;height:100vh}
h1{position:fixed;left:4.4vw;bottom:4.6vh;margin:0;font-size:13.05vw;font-weight:850;font-stretch:112%;line-height:.8;letter-spacing:-.045em;white-space:nowrap;margin-left:-.05em}
ul{position:fixed;left:4.6vw;bottom:34vh;margin:0;padding:0;list-style:none;font-size:2.6vw;font-weight:700;line-height:1.24;letter-spacing:-.02em}
@media (max-aspect-ratio:1){ul{display:none}h1{left:5.6vw;bottom:4.4vh;font-size:20.3vw;line-height:.84}h1 span{display:block}}</style>
<script type="importmap">{"imports":{"three":"/node_modules/three/build/three.module.js"}}</script>
<canvas></canvas><header hidden><ul><li>React</li><li>TypeScript</li><li>Python</li><li>SQL</li></ul><h1><span>Marc</span> <span>Muntané</span></h1></header><script type="module" src="/stage.js"></script></html>`;

const TYPES = { '.js': 'text/javascript', '.css': 'text/css', '.webp': 'image/webp', '.woff2': 'font/woff2', '.json': 'application/json' };
const server = http.createServer((request, response) => {
  let { pathname } = new URL(request.url, 'http://stage');
  if (pathname === '/favicon.ico') return response.writeHead(204).end();
  if (pathname === '/') return response.writeHead(200, { 'content-type': 'text/html' }).end(page);
  pathname = pathname.replace(/^\/Portfolio\//, '/out/');
  let file = pathname === '/stage.js' ? path.join(HERE, 'stage.js') : path.join(portfolio, pathname);
  if (!path.extname(file)) file += '.js';
  if (!file.startsWith(portfolio) && !file.startsWith(HERE)) return response.writeHead(403).end();
  if (!fs.existsSync(file)) return response.writeHead(404).end();
  return response.writeHead(200, { 'content-type': TYPES[path.extname(file)] || 'application/octet-stream' }).end(fs.readFileSync(file));
});
await new Promise((done) => server.listen(0, '127.0.0.1', done));

const browser = await chromium.launch({ executablePath: process.env.CHROMIUM || undefined, args: ['--enable-gpu', '--ignore-gpu-blocklist', '--use-angle=d3d11'] });
const shoot = async (film, theme, shape) => {
  const { width, scale } = SHAPES[shape];
  const height = film === 'hero' ? COVER[shape] : SHAPES[shape].height;
  const tab = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: scale });
  tab.on('pageerror', (error) => console.log(film, 'ERROR', error.message));
  tab.on('console', (message) => message.type() === 'error' && console.log(film, message.text()));
  await tab.goto(`http://127.0.0.1:${server.address().port}/`);
  await tab.waitForFunction(() => window.ready);
  const { length, still } = await tab.evaluate(([name, look]) => window.shoot(name, look), [film, theme]);
  const folder = path.join(out, `${film}-${theme}-${shape}`);
  fs.rmSync(folder, { recursive: true, force: true });
  fs.mkdirSync(folder, { recursive: true });
  const count = Math.round(length * fps);
  const stills = options.stills ? options.stills.split(',').map(Number) : null;
  for (const index of stills ? stills.map((t) => Math.round(t * fps)) : Array.from({ length: count }, (_, k) => k)) {
    await tab.evaluate(([t, delta]) => window.frameAt(t, delta), [index / fps, 1 / fps]);
    await tab.screenshot({ path: path.join(folder, `${String(index).padStart(4, '0')}.png`) });
  }
  fs.writeFileSync(path.join(folder, 'film.json'), JSON.stringify({ fps, still: Math.round(still * fps) }));
  await tab.close();
  console.log(film, theme, shape, count, 'frames');
};
const jobs = ['hero', 'rutia', 'cpd', 'klime', 'arch']
  .flatMap((film) => ['dark', 'light'].flatMap((theme) => ['wide', 'tall'].map((shape) => [film, theme, shape])))
  .filter((job) => !only || only.some((name) => job.join('-').startsWith(name)));
const lanes = Array.from({ length: Number(options.lanes || 3) }, async () => {
  while (jobs.length) await shoot(...jobs.shift());
});
await Promise.all(lanes);
await browser.close();
server.close();
