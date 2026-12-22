"""Builds the profile README (ES/CA/EN) and its ASCII posters.

    python tools/ascii/build.py --portfolio ../../Portfolio

Prints the figures stored in figures.json.gz (see export_figures.mjs) with the
portfolio's fonts, and writes assets/ascii/*.svg plus README.md, README.ca.md
and README.en.md. Every poster has a wide and a tall version, and the ones on a
light paper have a dark one too.
"""
from __future__ import annotations

import argparse
import base64
import io
from pathlib import Path

import numpy as np

import asciikit as ak
from content import LANGS, alt, readme
from svg import Plate

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
ASSETS = REPO / 'assets' / 'ascii'

# The paper of each poster by theme, and the lightness its figure was rendered
# for. Vermilion and black work on both of GitHub's themes.
PAPER = {
    'hero': {'light': ('signal', 'signal')},
    'rutia': {'light': ('night', 'night')},
    'cpd': {'light': ('paper', 'paper'), 'dark': ('paper-dark', 'night')},
    'klime': {'light': ('stone', 'stone'), 'dark': ('stone-dark', 'stone-dark')},
    'contact': {'light': ('signal', 'signal')},
}


class Studio:
    def __init__(self, portfolio: Path):
        mono = ak.find_font(portfolio, 'JetBrains Mono')
        text = ak.find_font(portfolio, 'Schibsted Grotesk')
        slab = ak.find_font(portfolio, 'Special Gothic Expanded One')
        self.faces = {'g': ak.Face(mono, 'JBM', 600, kern=False), 's': ak.Face(slab, 'SGE'),
                      't': ak.Face(text, 'SCH', 400), 'b': ak.Face(text, 'SCB', 600)}
        self.shapes = ak.shape_table(self.faces['g'])
        self.figures = ak.load(HERE / 'figures.json.gz')
        self.prints = {}

    def art(self, name: str, turn: int | None = None) -> ak.Print:
        if (name, turn) not in self.prints:
            self.prints[name, turn] = ak.develop(self.figures[name], self.shapes, turn)
        return self.prints[name, turn]

    def turns(self, name: str) -> list:
        return [self.art(name, n) for n in range(len(self.figures[name].get('turns', [])))]

    def photo(self, name: str) -> str:
        buffer = io.BytesIO()
        ak.photo(self.figures[name]).save(buffer, 'WEBP', quality=72, method=6)
        return 'data:image/webp;base64,' + base64.b64encode(buffer.getvalue()).decode()

    def plate(self, width, height, key, lang, theme) -> Plate:
        return Plate(width, height, PAPER[key][theme][0], alt(lang, key), self.faces)


def button(p: Plate, x, y, label, size=19):
    """The site's solid button; the whole poster is the link."""
    h, pad, arrow = size * 2.45, size * 1.05, size * 0.62
    w = p.faces['b'].width(label, size) + pad * 2 + arrow + size * 0.6
    c = p.c
    p.parts.append(f'<rect x="{x}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{c["ink"]}"/>')
    p.text(x + pad, y + h / 2 + size * 0.35, label, size, 'b', fill=c['paper'])
    ax, ay = x + w - pad - arrow, y + h / 2 + arrow / 2
    p.parts.append(f'<path d="M{ax:.1f} {ay:.1f}l{arrow:.1f} {-arrow:.1f}m{-arrow * 0.8:.1f} 0h{arrow * 0.8:.1f}v{arrow * 0.8:.1f}" '
                   f'fill="none" stroke="{c["paper"]}" stroke-width="{size * 0.11:.1f}"/>')
    return w


def loop(points) -> str:
    """A closed Catmull-Rom curve through `points`, as an SVG path."""
    n = len(points)
    d = f'M{points[0][0]:.0f},{points[0][1]:.0f}'
    for i in range(n):
        a, b, c, e = points[i - 1], points[i], points[(i + 1) % n], points[(i + 2) % n]
        one = (b[0] + (c[0] - a[0]) / 6, b[1] + (c[1] - a[1]) / 6)
        two = (c[0] - (e[0] - b[0]) / 6, c[1] - (e[1] - b[1]) / 6)
        d += f'C{one[0]:.0f},{one[1]:.0f} {two[0]:.0f},{two[1]:.0f} {c[0]:.0f},{c[1]:.0f}'
    return d + 'Z'


def lens(art: ak.Print, x, y, advance, data, radius):
    """The lens circles the middle of the face, over eyes, nose and mouth."""
    rows, cols = np.nonzero(art.glyph[: int(art.shape[0] * 0.72)] != ' ')
    left, right = np.percentile(cols, [6, 94])
    top, bottom = rows.min(), art.shape[0] * 0.72
    at = lambda u, v: (x + (left + (right - left) * u) * advance, y + (top + (bottom - top) * v) * advance * 16 / 9)
    path = loop([at(0.33, 0.64), at(0.5, 0.61), at(0.68, 0.64), at(0.62, 0.82), at(0.5, 0.95), at(0.38, 0.82)])
    return dict(data=data, path=path, radius=radius)


def hero(s: Studio, lang, theme, tall):
    t, tone = LANGS[lang]['hero'], PAPER['hero'][theme][1]
    if tall:
        p = s.plate(600, 878, 'hero', lang, theme)
        art, advance = s.art(f'portrait-narrow/{tone}'), 600 / 88
        x, y, radius = 0, 8, 62
        photo = s.photo('portrait-narrow/photo')
    else:
        p = s.plate(1000, 500, 'hero', lang, theme)
        art, advance = s.art(f'portrait/{tone}'), 560 / 118
        x, y, radius = 440, -5, 50
        photo = s.photo('portrait/photo')
    p.figure(art, x, y, advance, seed=3, lens=lens(art, x, y, advance, photo, radius))
    c = p.c
    if tall:
        p.parts.append(f'<rect x="28" y="29" width="9" height="18" fill="{c["light"]}"/>')
        p.text(49, 46, t['status'], 23, 'b')
        p.lines(28, 672, t['name'], 57, 0.98, face='s', fill=c['title'], tracking=-0.022)
        p.lines(28, 780, t['narrow'], 27, 1.3, fill=c['ink'])
        return p
    p.parts.append(f'<rect x="36" y="37" width="7" height="14" fill="{c["light"]}"/>')
    p.text(53, 50, t['status'], 17, 'b')
    p.lines(34, 246, t['name'], 63, 0.97, face='s', fill=c['title'], tracking=-0.022)
    p.text(36, 348, t['role'], 19, 'b')
    p.lines(36, 378, t['thesis'], 20.5, 1.3)
    return p


def project(s: Studio, key, lang, theme, tall):
    name = f'{key}/{PAPER[key][theme][1]}'
    facts, art, turns = LANGS[lang]['data'][key], s.art(name), s.turns(name)
    rows, cols = art.shape
    if tall:
        p = s.plate(600, 640, key, lang, theme)
        height = 486
        advance = min(600 / 124, height / rows * 9 / 16)
        p.figure(art, (600 - cols * advance) / 2, 14, advance, turns=turns, seed=len(key))
        c = p.c
        p.parts.append(f'<rect x="28" y="520" width="544" height="3" fill="{c["rule"]}"/>')
        widths = [max(p.faces['s'].width(v, 44, -0.03), p.faces['t'].width(l, 24)) for v, l in facts]
        gap = (544 - sum(widths)) / 2
        x = 28
        for (value, label), width in zip(facts, widths):
            p.text(x, 575, value, 44, 's', fill=c['title'], tracking=-0.03)
            p.text(x, 609, label, 24, fill=c['soft'])
            x += width + gap
        return p
    p = s.plate(1000, 470, key, lang, theme)
    advance = 470 / rows * 9 / 16
    x = 1000 - cols * advance - (4 if key != 'klime' else 70)
    p.figure(art, x, 0, advance, turns=turns, seed=len(key))
    for n, (value, label) in enumerate(facts):
        y = 104 + n * 142
        p.text(34, y, value, 66, 's', fill=p.c['title'], tracking=-0.03)
        p.text(37, y + 34, label, 22, fill=p.c['soft'])
    return p


def contact(s: Studio, lang, theme, tall):
    t, art = LANGS[lang], s.art(f'signature/{PAPER["contact"][theme][1]}')
    rows, cols = art.shape
    ask = t['ask']
    if tall:
        p = s.plate(600, 430 + len(ask) * 57 + 122, 'contact', lang, theme)
        advance = 540 / cols
        p.figure(art, 30, -18, advance, seed=5)
        p.lines(28, 484, ask, 58, 0.98, face='s', fill=p.c['title'], tracking=-0.024)
        button(p, 28, 484 + (len(ask) - 1) * 57 + 32, t['go'], 25)
        return p
    p = s.plate(1000, 400, 'contact', lang, theme)
    advance = 470 / cols
    p.figure(art, 515, (400 - rows * advance * 16 / 9) / 2, advance, seed=5)
    p.lines(34, 104, ask, 58, 0.98, face='s', fill=p.c['title'], tracking=-0.024)
    button(p, 36, 318, t['go'])
    return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--portfolio', default=str(REPO.parent.parent.parent / 'Portfolio'))
    s = Studio(Path(ap.parse_args().portfolio).resolve())
    ASSETS.mkdir(parents=True, exist_ok=True)
    written = {}
    for lang, data in LANGS.items():
        for key in PAPER:
            for theme in PAPER[key]:
                for tall in (False, True):
                    make = {'hero': hero, 'contact': contact}.get(key)
                    plate = make(s, lang, theme, tall) if make else project(s, key, lang, theme, tall)
                    name = f'{key}-{lang}{"-tall" * tall}{"-dark" * (theme == "dark")}.svg'
                    (ASSETS / name).write_text(plate.render(), encoding='utf8', newline='\n')
                    written[name] = (ASSETS / name).stat().st_size
        (REPO / data['file']).write_text(readme(lang), encoding='utf8', newline='\n')
    # Everything in this folder is generated: what this run did not write is old.
    for path in ASSETS.glob('*.svg'):
        if path.name not in written:
            path.unlink()
    for name, size in written.items():
        if '-es' in name:
            print(f'{size / 1024:7.1f} KB  {name}')
    print(f'{len(written)} posters, {sum(written.values()) / 1024 / 1024:.2f} MB')


if __name__ == '__main__':
    main()
