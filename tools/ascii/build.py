"""Builds the profile README (ES/CA/EN) and its ASCII plates.

    python tools/ascii/build.py --portfolio ../../Portfolio

Reads the portfolio's photo pipeline (scripts/gen_portrait.py), its figures
(src/lib/ascii/forms.js, via export_figures.mjs) and its JetBrains Mono, and
writes assets/ascii/*.svg plus README.md, README.ca.md and README.en.md.
"""
from __future__ import annotations

import argparse
import colorsys
import importlib.util
import json
import math
import os
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

import asciikit as ak
from svg import Plate, grid, THEMES
from content import LANGS, readme

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
ASSETS = REPO / 'assets' / 'ascii'
PORTRAIT_CHARS = " .,:;'^-_~=+*|/\\()<>#%@"


# ---------------------------------------------------------------- portrait
def load_portrait(portfolio: Path):
    spec = importlib.util.spec_from_file_location('gen_portrait', portfolio / 'scripts/gen_portrait.py')
    gp = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gp)
    x, y, side = gp.CROP
    rgb = np.asarray(Image.open(gp.SOURCE).convert('RGB').crop((x, y, x + side, y + side)), dtype=float) / 255
    mask, person = gp.subject_mask(rgb)
    lum = rgb @ np.array([0.299, 0.587, 0.114])
    # Local contrast tuned for ~80 columns: brows, eyes, nostrils and lips.
    detail = lum + 1.1 * (lum - ndimage.gaussian_filter(lum, 5))
    lo, hi = np.percentile(detail[mask > 0.5], [1.5, 99.4])
    tone = np.clip((detail - lo) / (hi - lo), 0, 1)
    edge = gp.edges(tone, mask, person)
    return rgb, mask, tone, edge


def portrait_rows(portrait, glyphs, cols, rows, theme):
    rgb, mask, tone, edge = portrait
    # Light paper inks the shadows; dark paper inks the light, with a steeper
    # curve (as the site's shader) so the lit face keeps its features.
    if theme == 'light':
        ink = np.clip((1 - tone) + 0.3 * edge, 0, 1) * mask
    else:
        ink = np.clip(tone ** 1.8 + 0.18 * edge, 0, 1) * mask
    out = ak.match_shapes(ink, glyphs.subset(PORTRAIT_CHARS), cols, rows, blur=0.9, tone_weight=12)
    # Per-cell ink and photo colour, for the lens.
    small = lambda a: np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).resize((cols, rows), Image.BOX), dtype=float) / 255
    cell_ink = small(ink)
    colour = np.asarray(Image.fromarray((rgb * 255).astype(np.uint8)).resize((cols, rows), Image.BOX), dtype=float) / 255
    return out, cell_ink, colour


def lens_layer(plate, rows, cell_ink, colour, digits, x0, y0, size, line, theme):
    """The portfolio's lens: under it the portrait reads as digits in the
    photo's own colour."""
    adv = size * 0.6
    order = digits
    for r, row in enumerate(rows):
        runs, current, text = [], None, ''
        start = None
        for c, ch in enumerate(row):
            if ch == ' ':
                if text:
                    runs.append((start, current, text)); text, current = '', None
                continue
            h, s, v = colorsys.rgb_to_hsv(*colour[r, c])
            s = min(1, s * 1.35)
            # Keep the photo's hue but hold the digits readable on the paper.
            v = min(0.62, v * 0.78) if theme == 'light' else max(0.62, min(1, v * 1.15 + 0.08))
            rr, gg, bb = colorsys.hsv_to_rgb(h, s, v)
            q = lambda u: int(round(u * 15)) * 17
            hexc = f'#{q(rr):02x}{q(gg):02x}{q(bb):02x}'
            d = order[min(len(order) - 1, int(cell_ink[r, c] * len(order)))]
            if hexc != current and text:
                runs.append((start, current, text)); text = ''
            if not text:
                start = c
            current = hexc
            text += d
        if text:
            runs.append((start, current, text))
        y = y0 + (r + 0.8) * line
        for c, hexc, t in runs:
            plate.text(x0 + c * adv, y, t, size, fill=hexc)


def catmull(points):
    """A closed Catmull-Rom loop through `points`, as an SVG path."""
    n = len(points)
    d = f'M{points[0][0]:.1f},{points[0][1]:.1f}'
    for i in range(n):
        p0, p1, p2, p3 = points[i - 1], points[i], points[(i + 1) % n], points[(i + 2) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f' C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}'
    return d + 'Z'


def hero(lang, theme, portrait, glyphs, digits, fonts):
    t = LANGS[lang]['hero']
    W, H = 1000, 500
    p = Plate(W, H, theme, t['alt'])
    c = p.c
    p.frame()
    cols, rows = 92, 44
    size = 7.6
    line = size * ak.LINE
    adv = size * ak.ADVANCE
    x0, y0 = 44, 34
    out, cell_ink, colour = portrait_rows(portrait, glyphs, cols, rows, theme)

    # Lens path: a slow loop over the eyes, nose and mouth.
    fx = lambda u: x0 + u * cols * adv
    fy = lambda v: y0 + v * rows * line
    # A slow orbit round the head that leaves the eyes clear most of the time.
    loop = [(0.30, 0.34), (0.50, 0.17), (0.70, 0.34), (0.68, 0.60), (0.50, 0.80), (0.32, 0.60)]
    path = catmull([(fx(u), fy(v)) for u, v in loop])
    R = 40
    motion = f'<animateMotion path="{path}" dur="16s" begin="2.6s" repeatCount="indefinite" rotate="0"/>'
    grow = '<set attributeName="r" to="{r}" begin="2.6s"/>'
    p.defs.append(f'<clipPath id="lc"><circle r="0">{grow.format(r=R)}{motion}</circle></clipPath>')
    p.defs.append(f'<mask id="lm"><rect width="{W}" height="{H}" fill="#fff"/>'
                  f'<circle class="lens" r="0" fill="#000">{grow.format(r=R)}{motion}</circle></mask>')

    p.parts.append('<g mask="url(#lm)">')
    grid(p, out, x0, y0, size, line, start=0.15, step=0.03)
    p.parts.append('</g><g class="lens" clip-path="url(#lc)">')
    lens_layer(p, out, cell_ink, colour, digits, x0, y0, size, line, theme)
    p.parts.append('</g>')
    p.parts.append(f'<circle class="lens" r="0" fill="none" stroke="{c["signal"]}" stroke-width="1.2">'
                   f'{grow.format(r=R)}{motion}</circle>')

    # Caption, in the portfolio's figure style.
    p.text(x0, H - 24, 'fig. 0', 11.5, fill=c['signal_text'])
    n = sum(1 for row in out for ch in row if ch != ' ')
    p.text(x0 + 7 * 11.5 * 0.6, H - 24, t['caption'].format(n=f'{n:,}'.replace(',', t['thousands'])), 11.5, fill=c['muted'])

    # Copy column.
    X = 500
    p.parts.append(f'<rect x="{X}" y="62" width="8" height="8" fill="{c["signal"]}"/>')
    p.text(X + 16, 70, t['kicker'], 12.5, fill=c['soft'])
    import random
    rnd = random.Random(3)
    for k, name in enumerate(t['name']):
        y = 136 + k * 58
        for f in range(3):
            noise = ''.join(ch if ch == ' ' else rnd.choice('#%@*+=-:01') for ch in name)
            a, b = 0.1 + f * 0.11, 0.21 + f * 0.11
            p.text(X - 3, y, noise, 52, 'n', bold=True, fill=c['muted'],
                   extra=f' letter-spacing="-2" style="animation-delay:{a + k * 0.12:.2f}s,{b + k * 0.12:.2f}s"')
        p.text(X - 3, y, name, 52, 'f', bold=True, extra=f' letter-spacing="-2" style="animation-delay:{0.43 + k * 0.12:.2f}s"')
    p.text(X, 236, t['role'], 15, fill=c['signal_text'])
    for k, l in enumerate(t['thesis']):
        p.text(X, 276 + k * 21, l, 14, fill=c['ink'])
    y = 276 + len(t['thesis']) * 21 + 26
    p.parts.append(f'<line x1="{X}" x2="{W - 40}" y1="{y - 17}" y2="{y - 17}" stroke="{c["rule"]}"/>')
    for k, (label, value) in enumerate(t['info']):
        yy = y + k * 23
        p.text(X, yy, label, 12.5, fill=c['muted'])
        p.text(X + 92, yy, value, 12.5, fill=c['ink'])
    last = t['info'][-1][1]
    p.text(X + 92 + len(last) * 12.5 * 0.6 + 3, y + (len(t['info']) - 1) * 23, '_', 12.5, 'caret', fill=c['signal'])
    return p.render(fonts)


def figure(key, theme, figs, glyphs, fonts, cols, rows, size, alt, fill=0.9, gain=1.0, pad=(2, 1)):
    f = figs[key]
    out, accent = ak.raster_figure(f['points'], cols, rows, f['extent'], f['gain'] * gain, glyphs, fill=fill)
    out, accent = ak.trim(*ak.despeckle(out, accent), pad=pad)
    rows, cols = len(out), len(out[0])
    line = size * ak.LINE
    W = cols * size * ak.ADVANCE + 64
    H = rows * line + 52
    p = Plate(W, H, theme, alt)
    p.frame()
    grid(p, out, 32, 26, size, line, accent=accent, start=0.1, step=0.03, seed=len(key))
    return p.render(fonts)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--portfolio', default=str(REPO.parent.parent.parent / 'Portfolio'))
    args = ap.parse_args()
    portfolio = Path(args.portfolio).resolve()

    source = ak.find_font(portfolio)
    regular, bold = ak.instance(source, 400), ak.instance(source, 700)
    fonts = (lambda s: ak.subset_woff2(regular, s), lambda s: ak.subset_woff2(bold, s))
    glyphs = ak.GlyphSet(regular, 9, round(9 * ak.LINE / ak.ADVANCE))
    dg = glyphs.subset(ak.DIGITS)
    digits = ''.join(np.array(list(dg.chars))[np.argsort(dg.cover)])

    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / 'figures.json'
        # Rutia is drawn from above: the site's tilt reads as depth in motion,
        # but a still image needs the peninsula's own outline.
        env = {**os.environ, 'FIGURES': 'rutia,cpd,klime,signature', 'POSE': 'rutia=0:0'}
        subprocess.run(['node', str(HERE / 'export_figures.mjs'), str(portfolio), str(out), '16000'],
                       check=True, capture_output=True, env=env)
        figs = json.loads(out.read_text())

    ASSETS.mkdir(parents=True, exist_ok=True)
    portrait = load_portrait(portfolio)
    written = []
    for theme in THEMES:
        for lang in LANGS:
            (ASSETS / f'hero-{lang}-{theme}.svg').write_text(hero(lang, theme, portrait, glyphs, digits, fonts), encoding='utf8')
            written.append(f'hero-{lang}-{theme}.svg')
        specs = {
            'rutia': dict(cols=104, rows=46, size=8, fill=0.97, gain=1.25),
            'cpd': dict(cols=84, rows=36, size=9.6, fill=0.92, pad=(2, 3)),
            'klime': dict(cols=72, rows=34, size=10, fill=0.9),
            'signature': dict(cols=84, rows=26, size=9.6, fill=0.86),
        }
        for key, s in specs.items():
            alt = LANGS['en']['alts'][key]
            (ASSETS / f'{key}-{theme}.svg').write_text(figure(key, theme, figs, glyphs, fonts, **s, alt=alt), encoding='utf8')
            written.append(f'{key}-{theme}.svg')
    for lang, data in LANGS.items():
        (REPO / data['file']).write_text(readme(lang), encoding='utf8', newline='\n')
        written.append(data['file'])
    for name in written:
        path = ASSETS / name if name.endswith('.svg') else REPO / name
        print(f'{path.stat().st_size / 1024:7.1f} KB  {name}')


if __name__ == '__main__':
    main()
