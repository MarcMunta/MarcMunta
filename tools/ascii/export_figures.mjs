// Renders the portfolio's own 3D figures (src/lib/ascii/figures) and stores
// what the site's engine reads from them, cell by cell, so the README prints
// the same scenes. Only needed when a figure changes on the site:
//
//   node tools/ascii/export_figures.mjs <portfolio-dir>
//
// Needs Playwright (`npm i -g playwright`, or PLAYWRIGHT=<path to its
// index.mjs>) and a Chromium with WebGL 2 (CHROMIUM=<path>, optional).
// Writes tools/ascii/figures.json.gz, which build.py prints from.
import { createServer } from 'node:http';
import { readFile, writeFile } from 'node:fs/promises';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { gzipSync } from 'node:zlib';
import path from 'node:path';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(process.argv[2] || path.join(here, '../../../../../Portfolio'));

// Characters across and down each print, one entry per plate shape.
const CELL = { w: 9, h: 16 };
const PRINTS = {
  portrait: { figure: 'portrait', cols: 118, rows: 60, time: 2.2 },
  'portrait-narrow': { figure: 'portrait', cols: 88, rows: 50, time: 2.2 },
  rutia: { figure: 'rutia', cols: 124, rows: 53, time: 0 },
  cpd: { figure: 'cpd', cols: 124, rows: 53, time: 0 },
  klime: { figure: 'klime', cols: 104, rows: 53, time: 1.2 },
  signature: { figure: 'signature', cols: 96, rows: 46, time: 0 },
};
// The lightness of the papers they are printed on (--field-tone in globals.css).
const TONES = { signal: 0.46, night: 0.03, paper: 0.95, stone: 0.48, 'stone-dark': 0.12 };
const ON = {
  portrait: ['signal'],
  'portrait-narrow': ['signal'],
  rutia: ['night'],
  cpd: ['paper', 'night'],
  klime: ['stone', 'stone-dark'],
  signature: ['signal'],
};

const PAGE = `<!doctype html><script type="importmap">{"imports":{"three":"/node_modules/three/build/three.module.js"}}</script>
<script type="module">
import { NearestFilter, RGBAFormat, UnsignedByteType, WebGLRenderer, WebGLRenderTarget } from 'three';
import { createFigures } from '/src/lib/ascii/figures/index.js';
const load = async (src) => { const image = new Image(); image.src = src; await image.decode(); return image; };
const renderer = new WebGLRenderer({ antialias: false, alpha: true });
renderer.setClearColor(0x000000, 0);
const figures = createFigures({ sheets: { marc: await load('/public/images/ascii/marc.webp'), hoodie: await load('/public/images/ascii/hoodie.webp') } });
const target = (w, h) => new WebGLRenderTarget(w, h, { minFilter: NearestFilter, magFilter: NearestFilter, format: RGBAFormat, type: UnsignedByteType, depthBuffer: true });
const read = (figure, buffer, w, h) => {
  renderer.setRenderTarget(buffer);
  renderer.clear();
  renderer.render(figure.scene, figure.camera);
  const pixels = new Uint8Array(w * h * 4);
  renderer.readRenderTargetPixels(buffer, 0, 0, w, h, pixels);
  return pixels;
};

// The site sends Rutia's routes out in turns. A print does the same: the map
// without routes, and the routes dealt into \`turns\` sets, each drawn whole.
const TURNS = 4;
const routesOf = (figure) => {
  let mesh = null;
  figure.scene.traverse((object) => { if (object.geometry?.attributes?.aRoute) mesh = object; });
  return mesh;
};
const deal = (mesh) => {
  const { aRoute } = mesh.geometry.attributes;
  const index = Array.from(mesh.geometry.index.array);
  const phases = [];
  for (let i = 0; i < aRoute.count; i += 1) phases.push(aRoute.getY(i));
  const order = [...new Set(phases)];
  for (let i = 0; i < aRoute.count; i += 1) aRoute.setY(i, 0);
  aRoute.needsUpdate = true;
  mesh.material.uniforms.uTime.value = 4.9;
  return Array.from({ length: TURNS }, (_, turn) => {
    const kept = [];
    for (let i = 0; i < index.length; i += 3) if (order.indexOf(phases[index[i]]) % TURNS === turn) kept.push(index[i], index[i + 1], index[i + 2]);
    return kept;
  });
};
const text = (bytes) => { let out = ''; for (let i = 0; i < bytes.length; i += 32768) out += String.fromCharCode(...bytes.subarray(i, i + 32768)); return btoa(out); };

// Six regions of light, accent and coverage for every cell, top row first.
window.print = ({ figure: name, cols, rows, time, cellW, cellH, tone }) => {
  const figure = figures.get(name);
  const w = cols * 4;
  const h = rows * 6;
  const buffer = target(w, h);
  figure.update({ time, width: cols * cellW, height: rows * cellH, ground: tone, pointerX: 0, pointerY: 0, presence: 1 });
  const routes = routesOf(figure);
  const frames = [];
  if (routes) {
    const turns = deal(routes);
    routes.visible = false;
    frames.push(read(figure, buffer, w, h));
    routes.visible = true;
    turns.forEach((turn) => {
      routes.geometry.setIndex(turn);
      frames.push(read(figure, buffer, w, h));
    });
  } else frames.push(read(figure, buffer, w, h));
  buffer.dispose();
  const [cells, ...turns] = frames.map((frame) => text(measure(frame, cols, rows, tone)));
  return { cols, rows, tone, cells, ...(turns.length ? { turns } : {}) };
};

function measure(frame, cols, rows, tone) {
  const w = cols * 4;
  const h = rows * 6;
  const cells = new Uint8Array(cols * rows * 8);
  for (let row = 0; row < rows; row += 1) for (let col = 0; col < cols; col += 1) {
    const region = [0, 0, 0, 0, 0, 0];
    let signal = 0;
    let cover = 0;
    for (let y = 0; y < 6; y += 1) for (let x = 0; x < 4; x += 1) {
      const at = ((h - 1 - (row * 6 + y)) * w + col * 4 + x) * 4;
      const alpha = frame[at + 3] / 255;
      region[(y >> 1) * 2 + (x >> 1)] += (tone + (frame[at] / 255 - tone) * alpha) * 0.25;
      signal += (frame[at + 1] / 255) * alpha;
      cover += alpha;
    }
    const cell = (row * cols + col) * 8;
    region.forEach((value, index) => { cells[cell + index] = Math.round(value * 255); });
    cells[cell + 6] = cover ? Math.round((signal / cover) * 255) : 0;
    cells[cell + 7] = Math.round((cover / 24) * 255);
  }
  return cells;
}

// The photograph the lens shows, in the same pose as the print.
window.photo = ({ figure: name, cols, rows, time, cellW, cellH, scale }) => {
  const figure = figures.get(name);
  const w = Math.round(cols * cellW * scale);
  const h = Math.round(rows * cellH * scale);
  figure.update({ time, width: cols * cellW, height: rows * cellH, ground: 0.5, pointerX: 0, pointerY: 0, presence: 1 });
  figure.photo(true);
  const buffer = target(w, h);
  const pixels = read(figure, buffer, w, h);
  figure.photo(false);
  buffer.dispose();
  return { w, h, pixels: text(pixels) };
};
window.ready = true;
</script>`;

const TYPES = { '.js': 'text/javascript', '.webp': 'image/webp', '.html': 'text/html' };
const server = createServer(async (request, response) => {
  const name = decodeURIComponent(new URL(request.url, 'http://localhost').pathname);
  if (name === '/') return response.setHeader('content-type', 'text/html').end(PAGE);
  const file = path.join(root, name);
  // The portfolio imports its modules without an extension, as Next.js allows.
  for (const candidate of path.extname(file) ? [file] : [`${file}.js`, path.join(file, 'index.js')]) {
    try {
      const body = await readFile(candidate);
      return response.setHeader('content-type', TYPES[path.extname(candidate)] || 'application/octet-stream').end(body);
    } catch {
      // Try the next candidate.
    }
  }
  return response.writeHead(404).end();
});
await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve));

const { chromium } = await import(process.env.PLAYWRIGHT ? pathToFileURL(process.env.PLAYWRIGHT).href : 'playwright');
const browser = await chromium.launch({
  executablePath: process.env.CHROMIUM || undefined,
  args: ['--enable-gpu', '--ignore-gpu-blocklist'],
});
try {
  const page = await browser.newPage();
  page.on('pageerror', (error) => console.error(String(error)));
  await page.goto(`http://127.0.0.1:${server.address().port}/`);
  await page.waitForFunction('window.ready', null, { timeout: 30000 });
  const out = {};
  for (const [name, print] of Object.entries(PRINTS)) {
    for (const ground of ON[name]) {
      out[`${name}/${ground}`] = await page.evaluate((options) => window.print(options), {
        ...print,
        cellW: CELL.w,
        cellH: CELL.h,
        tone: TONES[ground],
      });
    }
  }
  for (const name of ['portrait', 'portrait-narrow']) {
    out[`${name}/photo`] = await page.evaluate((options) => window.photo(options), {
      ...PRINTS[name],
      cellW: CELL.w,
      cellH: CELL.h,
      scale: 0.5,
    });
  }
  const file = path.join(here, 'figures.json.gz');
  await writeFile(file, gzipSync(JSON.stringify(out), { level: 9 }));
  console.log(`wrote ${path.relative(process.cwd(), file)}: ${Object.keys(out).join(', ')}`);
} finally {
  await browser.close();
  server.close();
}
