// Exports the portfolio's figures (src/lib/ascii/forms.js) as projected 2D
// points, posed the way the site's engine draws them at rest, so the README
// draws the same shapes. Usage:
//   node tools/ascii/export_figures.mjs <portfolio-dir> <out.json> [count]
import { register } from 'node:module';
import { writeFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
import path from 'node:path';

register(new URL('./resolve-js.mjs', import.meta.url));

const [portfolio, out, countArg] = process.argv.slice(2);
const count = Number(countArg || 14000);
const forms = (
  await import(pathToFileURL(path.join(portfolio, 'src/lib/ascii/forms.js')).href)
).buildForms(count);

const rotX = (a) => [1, 0, 0, 0, Math.cos(a), -Math.sin(a), 0, Math.sin(a), Math.cos(a)];
const rotY = (a) => [Math.cos(a), 0, Math.sin(a), 0, 1, 0, -Math.sin(a), 0, Math.cos(a)];
const mul = (a, b) =>
  Array.from({ length: 9 }, (_, i) => {
    const r = Math.floor(i / 3);
    const c = i % 3;
    return a[r * 3] * b[c] + a[r * 3 + 1] * b[3 + c] + a[r * 3 + 2] * b[6 + c];
  });
const apply = (m, x, y, z) => [
  m[0] * x + m[1] * y + m[2] * z,
  m[3] * x + m[4] * y + m[5] * z,
  m[6] * x + m[7] * y + m[8] * z,
];

const wanted = (process.env.FIGURES || 'rutia,cpd,klime,signature,trajectory,data').split(',');
// POSE="rutia=0:0" replaces a figure's resting tilt (x) and turn (y), in radians.
const poses = Object.fromEntries(
  (process.env.POSE || '').split(';').filter(Boolean).map((entry) => {
    const [key, value] = entry.split('=');
    const [x, y] = value.split(':').map(Number);
    return [key, { x, y }];
  }),
);
const result = {};
for (const form of forms.filter((f) => wanted.includes(f.key))) {
  const rotation = { ...(form.rotation || {}), ...(poses[form.key] || {}) };
  // At rest: the static tilt and turn, no swing or spin.
  const m = mul(rotX(rotation.x || 0), rotY(rotation.y || 0));
  const perspective = form.perspective ?? 0.35;
  const n = form.position.length / 3;
  const pts = [];
  for (let i = 0; i < n; i += 1) {
    const [x, y, z] = apply(m, form.position[i * 3], form.position[i * 3 + 1], form.position[i * 3 + 2]);
    const k = 1 / Math.max(0.4, 1 - z * perspective);
    let dx = 0;
    let dy = 0;
    const t = form.tangent;
    if (t && (t[i * 3] || t[i * 3 + 1] || t[i * 3 + 2])) {
      const [tx, ty] = apply(m, t[i * 3], t[i * 3 + 1], t[i * 3 + 2]);
      const len = Math.hypot(tx, ty);
      if (len > 1e-4) [dx, dy] = [tx / len, -ty / len];
    }
    pts.push([
      +(x * k).toFixed(4),
      +(-y * k).toFixed(4),
      +dx.toFixed(3),
      +dy.toFixed(3),
      +form.weight[i].toFixed(3),
      +form.signal[i].toFixed(3),
    ]);
  }
  result[form.key] = { extent: form.extent, gain: form.gain ?? 1.25, points: pts };
}
writeFileSync(out, JSON.stringify(result));
console.log('exported', Object.keys(result).join(', '));
