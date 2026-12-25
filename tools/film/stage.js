// The set where the README films are shot. It runs the portfolio's own engine
// and scenes, in the portfolio's own colours, on a clock this file controls,
// so every frame comes out the same each time it is recorded.
import { Color, Vector3 } from 'three';

import { createFilm } from '/src/lib/film/engine.js';
import { SCENES } from '/src/lib/film/scenes/index.js';

const TONES = ['ground', 'low', 'mid', 'high', 'accent'];
const WIPE = 0.95;

const clamp = (value, low = 0, high = 1) => Math.min(high, Math.max(low, value));
const ease = (value) => value * value * (3 - 2 * value);
const between = (from, to, value) => clamp((value - from) / (to - from));

// Each film: how long its loop is, which scene is on at every moment and how
// far it has got. A wave of type carries one shot into the next, and the last
// one into the first, so the loop has no seam.
const mix = (a, b, t) => a + (b - a) * t;
const FILMS = {
  hero: {
    length: 8,
    still: 0,
    name: true,
    // A face needs finer type than the rest to be somebody.
    cell: 3.6,
    shots: [
      { scene: 'face', from: -1.6, to: 4.2, at: (t) => ({ p: ease(between(1.9, 4.5, t)) * 0.93, enter: 1 }) },
      { scene: 'net', from: 4.2, to: 6.6, at: (t) => ({ p: between(3.5, 8.4, t) * 0.62, enter: between(3.3, 4.9, t) }) },
    ],
  },
  rutia: {
    length: 6.4,
    still: 5.2,
    shots: [
      {
        scene: 'rutia',
        from: 0,
        to: 5.5,
        at: (t) => ({ p: ease(between(-0.8, 4.4, t)) * 0.66 + 0.08 * between(3.6, 7, t), enter: 1 }),
        frame: (t, tall) => {
          const wide = ease(between(1.2, 3.8, t));
          return tall ? [mix(0, 0.02, wide), mix(0.12, 0.02, wide), mix(0.9, 0.8, wide)] : [mix(0.1, 0.05, wide), mix(0.02, 0, wide), mix(1, 1.42, wide)];
        },
      },
    ],
  },
  cpd: {
    length: 5.8,
    still: 3.4,
    shots: [
      {
        scene: 'cpd',
        from: 0,
        to: 4.9,
        at: (t) => ({ p: ease(between(-0.5, 5.8, t)), enter: 1 }),
        frame: (t, tall) => (tall ? [0.03, -0.08, mix(0.74, 0.86, ease(between(2.6, 6.4, t)))] : [0.02, -0.16, mix(1.24, 1.66, ease(between(2.4, 6.4, t)))]),
      },
    ],
  },
  klime: {
    length: 5.4,
    still: 2.4,
    shots: [
      {
        scene: 'klime',
        from: 0,
        to: 4.5,
        at: (t) => ({ p: ease(between(-0.9, 5.0, t)), enter: 1 }),
        frame: (t, tall) => (tall ? [0, 0, 1.06] : [0, 0, 1.12]),
      },
    ],
  },
  arch: {
    length: 5.8,
    still: 4.6,
    shots: [
      {
        scene: 'arch',
        from: 0,
        to: 4.9,
        at: (t) => ({ p: between(-0.3, 4.4, t), enter: 1 }),
        frame: (t, tall) => (tall ? [0, -0.02, 0.94] : [0, -0.05, 0.97]),
      },
    ],
  },
};

const parseHex = (value) => [1, 3, 5].map((offset) => Number.parseInt(value.trim().slice(offset, offset + 2), 16) / 255);

function paint(scene) {
  const element = document.createElement('div');
  element.dataset.scene = scene === 'farewell' ? 'face' : scene;
  document.body.append(element);
  const styles = getComputedStyle(element);
  const look = { ink: styles.getPropertyValue('--ink').trim() };
  TONES.forEach((tone) => {
    look[`${tone}Rgb`] = new Vector3(...parseHex(styles.getPropertyValue(`--${tone}`)));
  });
  look.ground = new Color(look.groundRgb.x, look.groundRgb.y, look.groundRgb.z);
  look.print = look.groundRgb.x * 0.3 + look.groundRgb.y * 0.59 + look.groundRgb.z * 0.11 > 0.5;
  element.remove();
  return look;
}

async function sheet(src) {
  const image = new Image();
  image.src = src;
  await image.decode();
  return image;
}

window.shoot = async (name, theme) => {
  document.documentElement.dataset.theme = theme;
  const film = FILMS[name];
  const styles = getComputedStyle(document.documentElement);
  const mono = styles.getPropertyValue('--font-mono').trim();
  const display = styles.getPropertyValue('--font-display').trim();
  await Promise.all([document.fonts.load(`700 20px ${mono}`), document.fonts.load(`850 80px ${display}`)]);
  const [marc, hoodie, spain, shop] = await Promise.all(
    ['film/marc.webp', 'film/hoodie.webp', 'film/spain.webp', 'projects/klime-cover.webp'].map((file) => sheet(`/public/images/${file}`))
  );
  const canvas = document.querySelector('canvas');
  const title = document.querySelector('header');
  title.hidden = !film.name;
  const engine = createFilm({ canvas, fontFamily: mono, photo: marc, cell: film.cell });
  const kit = { sheets: { marc, hoodie, spain, shop }, displayFont: display };
  const { width, height } = engine.layout;
  const tall = width < 500;

  // Two takes of every shot: the one on screen and the one that comes back in.
  const takes = [...film.shots, { ...film.shots[0], from: film.shots[0].from + film.length, to: Infinity, back: film.length }].map((shot) => ({
    ...shot,
    look: paint(shot.scene),
    set: SCENES[shot.scene](kit),
  }));

  const pose = (take, t, delta) => {
    const local = t - (take.back || 0);
    const { p, enter } = take.at(local);
    take.set.update({
      p, enter, look: take.look, time: local + 20, delta, width, height, px: 0, py: 0,
      still: false, intro: 1, frame: take.frame?.(local, tall), room: tall ? 0.78 : 0.5, floor: tall ? 1.05 : 1, gone: tall ? clamp(p * 6) : 0, pulse: 0, year: 2026,
    });
    if (take.frame && take.scene !== 'arch') take.set.camera.frame(width / height, ...take.frame(local, tall));
    // The films are a third of the size of the page: the roads need more body.
    take.set.scene.traverse(({ material }) => {
      if (material?.uniforms?.uWide) material.uniforms.uWide.value *= 1.7;
    });
    const { look } = take;
    // At this size the characters are large for what they draw, so the ground
    // shows between them. More wash behind each one keeps the figures solid.
    look.wash = Math.min(0.8, take.set.wash * (look.print ? 0.8 : 1) * (tall ? 2.3 : 1.8));
    look.glow = look.print ? 0 : take.set.glow;
    look.shimmer = 0;
    look.coarse = take.set.coarse();
    return { scene: take.set, look };
  };

  window.frameAt = async (t, delta) => {
    const going = takes.findLast((take) => take.from <= t) || takes[0];
    const next = takes[takes.indexOf(going) + 1];
    const wiping = next && t > next.from - WIPE;
    const shots = [pose(going, t, delta)];
    let edge = 0;
    if (wiping) {
      shots.push(pose(next, t, delta));
      const reach = height * 0.34;
      edge = height + reach - ease(between(next.from - WIPE, next.from, t)) * (height + reach * 2);
    }
    // The list leaves before the face reaches it.
    title.querySelector('ul').style.opacity = 1 - clamp(between(1.9, 2.5, t) - between(4.0, 4.4, t));
    title.style.color = (wiping && edge < height * 0.8 ? next : going).look.ink;
    engine.render({ shots, edge, time: t, swell: wiping ? 3.6 : 0, quiets: [], lens: null });
    await new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(done)));
  };
  return { length: film.length, still: film.still };
};
window.ready = true;
