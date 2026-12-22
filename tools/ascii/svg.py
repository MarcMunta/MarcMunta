"""SVG posters in the portfolio's design, "Dos tintas": coloured paper, solid
slab titles and figures printed as text in a dark ink and a light one.

The figures are real characters in embedded font subsets, so they stay sharp at
any width. Motion is CSS and SMIL only (GitHub shows SVG through <img>, without
scripts): a figure prints row by row out of noise, and `prefers-reduced-motion`
shows it finished. A viewer that ignores the animation also shows it finished.
"""
from __future__ import annotations

import random
from xml.sax.saxutils import escape

import numpy as np

import asciikit as ak

# The papers and inks of the portfolio (src/app/globals.css). `mid` is the light
# ink where it is thin.
PAPERS = {
    'signal': dict(paper='#f04a1d', ink='#0e0a08', soft='#1f0d06', title='#fff6ea', rule='#0e0a08',
                   dark='#120a07', light='#fff6ea', mid='#ffe6d2', signal='#fff6ea'),
    'paper': dict(paper='#eeeeec', ink='#0e0e0d', soft='#2a2a28', title='#0e0e0d', rule='#0e0e0d',
                  dark='#0e0e0d', light='#ffffff', mid='#ffffff', signal='#e23c0d'),
    'paper-dark': dict(paper='#141413', ink='#f0eee8', soft='#cfcdc6', title='#f0eee8', rule='#f0eee8',
                       dark='#0e0e0d', light='#f7f4ec', mid='#a9a69c', signal='#ff5a2c'),
    'night': dict(paper='#0e0e0d', ink='#f0eee8', soft='#cfcdc6', title='#f0eee8', rule='#f0eee8',
                  dark='#0e0e0d', light='#f7f4ec', mid='#a9a69c', signal='#ff5a2c'),
    'stone': dict(paper='#b3b4b0', ink='#0e0e0d', soft='#20201e', title='#0e0e0d', rule='#0e0e0d',
                  dark='#0e0e0d', light='#ffffff', mid='#ffffff', signal='#d2380a'),
    'stone-dark': dict(paper='#2a2b29', ink='#f0eee8', soft='#d6d4cd', title='#f0eee8', rule='#f0eee8',
                       dark='#060606', light='#f7f4ec', mid='#c4c1b7', signal='#ff5a2c'),
}


def esc(text: str) -> str:
    return escape(text, {'"': '&quot;'})


def blend(a: str, b: str, t: float) -> str:
    pair = zip(*(tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) for h in (a, b)))
    return '#' + ''.join(f'{round(x + (y - x) * t):02x}' for x, y in pair)


STYLE = (
    'text{white-space:pre;text-rendering:geometricPrecision}'
    ".g{font-family:'JBM',ui-monospace,Menlo,Consolas,monospace;font-kerning:none;font-variant-ligatures:none}"
    ".s{font-family:'SGE','Arial Black',sans-serif}"
    ".t{font-family:'SCH',system-ui,sans-serif}.b{font-family:'SCB',system-ui,sans-serif}"
    '.r{animation:on .01s linear backwards}.n{opacity:0;animation:pass .24s linear}'
    '.w{animation:on .9s ease-out .3s backwards}'
    '@keyframes on{from{opacity:0}}@keyframes pass{from,to{opacity:.7}}'
)
STILL = '@media (prefers-reduced-motion:reduce){*{animation:none!important}.n,.lens{display:none}}'
RINGS = 16


class Plate:
    def __init__(self, width: float, height: float, paper: str, title: str, faces: dict):
        self.width, self.height, self.title, self.faces = width, height, title, faces
        self.c = PAPERS[paper]
        self.parts, self.defs, self.css = [], [], []
        self.used = {key: set() for key in faces}

    # ------------------------------------------------------------ type
    def text(self, x, y, value, size, face='t', fill=None, tracking=0.0, anchor='start'):
        """`face`: s slab, t text, b bold text."""
        self.used[face].update(value)
        if anchor == 'end':
            x -= self.faces[face].width(value, size, tracking)
        space = f' letter-spacing="{tracking * size:.2f}"' if tracking else ''
        self.parts.append(f'<text class="{face}" x="{x:.1f}" y="{y:.1f}" font-size="{size:g}"{space} '
                          f'fill="{fill or self.c["ink"]}">{esc(value)}</text>')

    def lines(self, x, y, values, size, leading, **options):
        for n, value in enumerate(values):
            self.text(x, y + n * size * leading, value, size, **options)

    # ------------------------------------------------------------ figures
    def figure(self, art: ak.Print, x, y, advance, turns=(), seed=1, lens=None):
        """Prints `art` with its top-left cell at (x, y). `turns` are
        prints of the same figure whose accent is shown one after another;
        `lens` is a photograph and the path of the lens that shows it."""
        c, size, line = self.c, advance / ak.ADVANCE, advance * 16 / 9
        rows, cols = art.shape
        rnd = random.Random(seed)
        full = art.glyph != ' '
        hot = full & (art.signal > 0.47)
        # The light ink goes from its thin colour to its full one with density.
        t = np.clip((art.mean - 0.16) / 0.34, 0, 1)
        step = np.where(t < 0.25, 0, np.where(t < 0.75, 1, 2))
        inks = [(c['dark'], full & ~hot & ~art.light)]
        shades = [c['mid'], blend(c['mid'], c['light'], 0.5), c['light']]
        inks += [(shade, full & ~hot & art.light & (step == n)) for n, shade in enumerate(shades)]
        if shades[0] == shades[2]:
            inks[1:] = [(c['light'], full & ~hot & art.light)]
        inks.append((c['signal'], hot))

        out = []
        # A thin wash of each ink under its characters gives masses weight.
        wash = 0.34 * art.mean ** 1.25
        level = np.where(full, np.clip(np.ceil(wash / 0.068 - 0.35), hot * 2, 5), 0).astype(int)
        for ink, where in inks:
            for n in range(1, 6):
                path = self._runs(where & (level == n))
                if path:
                    out.append(f'<path fill="{ink}" fill-opacity="{n * 0.068:.3f}" d="{path}"/>')
        ground = (f'<g class="w" transform="translate({x:.2f} {y:.2f}) scale({advance:.4f} {line:.4f})" '
                  f'shape-rendering="crispEdges">{"".join(out)}</g>')

        body = []
        styles = {ink: f'i{n}' for n, (ink, _) in enumerate(inks)}
        self.css += [f'.{name}{{fill:{ink}}}' for ink, name in styles.items()]
        for r in range(rows):
            if not full[r].any():
                continue
            base, start = (r + ak.BASELINE / ak.LINE) * line, 0.3 + r * 0.02
            layers = []
            for ink, where in inks:
                value = ''.join(art.glyph[r, k] if where[r, k] else ' ' for k in range(cols)).rstrip()
                if value:
                    layers.append(self._row(value, base, advance, styles[ink]))
            noise = ''.join(rnd.choice(ak.PRINTABLE[1:]) if full[r, k] else ' ' for k in range(cols)).rstrip()
            self.used['g'].update(ak.PRINTABLE)
            body.append(self._row(noise, base, advance, f'n i{len(inks) - 2}', f'animation-delay:{start - 0.24:.2f}s'))
            if layers:
                body.append(f'<g class="r" style="animation-delay:{start:.2f}s">{"".join(layers)}</g>')
        glyphs = (f'<g class="g" transform="translate({x:.2f} {y:.2f})" font-size="{size:.3f}" '
                  f'xml:space="preserve">{"".join(body)}</g>')
        if not lens:
            self.parts.append(ground + glyphs)
            if turns:
                self._turns(turns, x, y, advance)
            return
        self.parts.append(f'<g id="art">{ground}{glyphs}</g>')
        self._lens(x, y, cols * advance, rows * line, **lens)

    @staticmethod
    def _runs(mask) -> str:
        path = []
        for r, row in enumerate(mask):
            edges = np.flatnonzero(np.diff(np.concatenate(([0], row.astype(int), [0]))))
            path += [f'M{a} {r}h{b - a}v1h-{b - a}z' for a, b in zip(edges[::2], edges[1::2])]
        return ''.join(path)

    @staticmethod
    def _row(value, y, advance, cls, style=''):
        lead = len(value) - len(value.lstrip())
        at = f' x="{lead * advance:.2f}"' if lead else ''
        extra = f' style="{style}"' if style else ''
        return f'<text class="{cls}"{at} y="{y:.2f}"{extra}>{esc(value.lstrip())}</text>'

    def _turns(self, turns, x, y, advance, hold=3.6):
        """The accent of each print in turn, growing in rings out of the point
        they all share. The first one is what a still viewer sees."""
        c, line, size = self.c, advance * 16 / 9, advance / ak.ADVANCE
        masks = [(art.glyph != ' ') & (art.signal > 0.3) for art in turns]
        r, k = np.indices(masks[0].shape)
        # Every route touches the depot: the cell most prints have in common,
        # furthest up the beacon that marks it.
        shared = np.argwhere(np.sum(masks, axis=0) == len(masks))
        origin = shared[shared[:, 0].argmax()]
        distance = np.hypot((k - origin[1]) * 9, (r - origin[0]) * 16)
        reach = max(distance[mask].max() for mask in masks)
        ring = np.minimum((distance / reach * RINGS).astype(int), RINGS - 1)
        cycle, share = hold * len(turns), 100 / len(turns)
        self.css.append(f'.v{{opacity:0;animation:turn {cycle:g}s linear infinite backwards}}.v0{{opacity:1}}'
                        f'@keyframes turn{{0%{{opacity:0}}.4%,{share - 3:.1f}%{{opacity:1}}{share:.1f}%,100%{{opacity:0}}}}')
        out = []
        for n, (art, mask) in enumerate(zip(turns, masks)):
            for step in range(RINGS):
                where = mask & (ring == step)
                if not where.any():
                    continue
                runs = self._runs(where)
                plate = (f'<g transform="scale({advance:.4f} {line:.4f})" shape-rendering="crispEdges">'
                         f'<path fill="{c["paper"]}" d="{runs}"/><path fill="{c["signal"]}" fill-opacity=".22" d="{runs}"/></g>')
                rows = []
                for row in np.flatnonzero(where.any(1)):
                    value = ''.join(art.glyph[row, i] if where[row, i] else ' ' for i in range(where.shape[1])).rstrip()
                    rows.append(self._row(value, (row + ak.BASELINE / ak.LINE) * line, advance, 'a'))
                out.append(f'<g class="v v{n}" style="animation-delay:{1.7 + n * hold + step * 0.07:.2f}s">{plate}{"".join(rows)}</g>')
        self.css.append(f'.a{{fill:{c["signal"]}}}')
        self.parts.append(f'<g class="g" transform="translate({x:.2f} {y:.2f})" font-size="{size:.3f}" '
                          f'xml:space="preserve">{"".join(out)}</g>')

    def _lens(self, x, y, w, h, data, path, radius):
        """A lens that wanders over the portrait and shows the photograph it is
        printed from, still through the grain of its characters."""
        motion = (f'<set attributeName="r" to="{radius}" begin="2.4s"/>'
                  f'<animateMotion path="{path}" dur="17s" begin="2.4s" repeatCount="indefinite"/>')
        self.defs.append(f'<clipPath id="lens"><circle r="0">{motion}</circle></clipPath>')
        self.parts.append(f'<g class="lens" clip-path="url(#lens)"><image x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" '
                          f'height="{h:.1f}" preserveAspectRatio="none" href="{data}"/><use href="#art" opacity=".16"/></g>')

    # ------------------------------------------------------------ output
    def render(self) -> str:
        faces = ''.join(face.css(''.join(self.used[key])) for key, face in self.faces.items() if self.used[key])
        css = faces + STYLE + ''.join(self.css) + STILL
        defs = f'<defs>{"".join(self.defs)}</defs>' if self.defs else ''
        w, h = f'{self.width:g}', f'{self.height:g}'
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
                f'aria-label="{esc(self.title)}"><title>{esc(self.title)}</title><style>{css}</style>{defs}'
                f'<rect width="{w}" height="{h}" fill="{self.c["paper"]}"/>{"".join(self.parts)}</svg>\n')
