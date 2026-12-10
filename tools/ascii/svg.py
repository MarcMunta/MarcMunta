"""SVG plates in the portfolio's style: paper, a hairline frame, `+` corner
marks, one vermilion accent. Text is real glyphs in an embedded JetBrains
Mono subset, so the drawing is ASCII and stays sharp at any width.

Motion is CSS and SMIL only (GitHub shows SVG through <img>, no scripts):
every figure resolves from noise row by row, as the portfolio's field does,
and `prefers-reduced-motion` shows the finished drawing at once.
"""
from __future__ import annotations

import base64
import random
from dataclasses import dataclass, field
from xml.sax.saxutils import escape

THEMES = {
    'light': dict(paper='#eeece5', ink='#131312', soft='#2c2b28', muted='#5f5c55',
                  rule='rgba(19,19,18,0.18)', mark='rgba(19,19,18,0.45)', signal='#d9431a', signal_text='#b23510'),
    'dark': dict(paper='#0c0c0b', ink='#eae8df', soft='#cfccc2', muted='#9b988e',
                 rule='rgba(234,232,223,0.16)', mark='rgba(234,232,223,0.42)', signal='#ff6a3d', signal_text='#ff7a50'),
}
SCRAMBLE = '.:-=+*#%@01'


def esc(text: str) -> str:
    return escape(text, {'"': '&quot;'})


@dataclass
class Plate:
    width: float
    height: float
    theme: str
    title: str
    parts: list = field(default_factory=list)
    defs: list = field(default_factory=list)
    used: set = field(default_factory=set)
    used_bold: set = field(default_factory=set)

    @property
    def c(self):
        return THEMES[self.theme]

    def text(self, x, y, s, size, cls='', fill=None, bold=False, extra=''):
        (self.used_bold if bold else self.used).update(s)
        weight = ' font-weight="700"' if bold else ''
        f = f' fill="{fill}"' if fill else ''
        k = f' class="{cls}"' if cls else ''
        self.parts.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}"{weight}{f}{k}{extra}>{esc(s)}</text>')

    def frame(self, inset=10):
        c = self.c
        w, h = self.width, self.height
        self.parts.append(f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" fill="{c["paper"]}" stroke="{c["rule"]}"/>')
        for x, y in ((inset, inset), (w - inset, inset), (inset, h - inset), (w - inset, h - inset)):
            self.used.add('+')
            self.parts.append(f'<text x="{x}" y="{y + 4.5}" font-size="13" text-anchor="middle" fill="{c["mark"]}">+</text>')

    def render(self, fonts) -> str:
        regular, bold = fonts
        faces = [f"@font-face{{font-family:'JBM';font-weight:400;src:url(data:font/woff2;base64,"
                 f"{base64.b64encode(regular(''.join(self.used))).decode()}) format('woff2')}}"]
        if self.used_bold:
            faces.append(f"@font-face{{font-family:'JBM';font-weight:700;src:url(data:font/woff2;base64,"
                         f"{base64.b64encode(bold(''.join(self.used_bold))).decode()}) format('woff2')}}")
        css = ''.join(faces) + STYLE
        body = ''.join(self.parts)
        defs = f'<defs>{"".join(self.defs)}</defs>' if self.defs else ''
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.width:.0f} {self.height:.0f}" '
                f'width="{self.width:.0f}" height="{self.height:.0f}" role="img" aria-label="{esc(self.title)}">'
                f'<title>{esc(self.title)}</title><style>{css}</style>{defs}'
                f'<g font-family="JBM, ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" '
                f'xml:space="preserve" fill="{self.c["ink"]}">{body}</g></svg>')


STYLE = (
    'text{white-space:pre;font-kerning:none;font-variant-ligatures:none}'
    '.f{opacity:0;animation:on .01s linear forwards}'
    '.n{opacity:0;animation:on .01s linear forwards,off .01s linear forwards}'
    '.pulse{animation:on .01s linear forwards,pulse 2.6s ease-in-out infinite}'
    '.caret{animation:blink 1.1s steps(1) infinite}'
    '@keyframes on{to{opacity:1}}@keyframes off{to{opacity:0}}'
    '@keyframes pulse{0%,100%{opacity:1}50%{opacity:.45}}'
    '@keyframes blink{0%{opacity:1}50%{opacity:0}}'
    '@media (prefers-reduced-motion:reduce){'
    '.f,.pulse{animation:none!important;opacity:1}.n,.lens{display:none}.caret{animation:none}}'
)


def grid(plate: Plate, rows, x0, y0, size, line, accent=None, start=0.25, step=0.03, seed=7):
    """Rows of glyphs that resolve from noise, top to bottom. `accent` is a
    boolean grid: those cells are drawn in the signal colour."""
    rnd = random.Random(seed)
    adv = size * 0.6
    c = plate.c
    for r, row in enumerate(rows):
        if not row.strip():
            continue
        y = y0 + (r + 0.8) * line
        t = start + r * step
        noise = ''.join(ch if ch == ' ' else rnd.choice(SCRAMBLE) for ch in row)
        plate.text(x0, y, noise, size, 'n', fill=c['muted'],
                   extra=f' style="animation-delay:{t - 0.2:.2f}s,{t:.2f}s"')
        if accent is None or not accent[r].any():
            plate.text(x0, y, row, size, 'f', extra=f' style="animation-delay:{t:.2f}s"')
            continue
        # Split the row into ink and accent runs, each placed by its column.
        plain = ''.join(' ' if accent[r][i] else ch for i, ch in enumerate(row))
        hot = ''.join(ch if i < len(accent[r]) and accent[r][i] else ' ' for i, ch in enumerate(row))
        plate.text(x0, y, plain.rstrip(), size, 'f', extra=f' style="animation-delay:{t:.2f}s"')
        if hot.strip():
            lead = len(hot) - len(hot.lstrip())
            plate.text(x0 + lead * adv, y, hot.strip(' ').rstrip(), size, 'pulse', fill=c['signal'],
                       extra=f' style="animation-delay:{t:.2f}s,{t:.2f}s"')
    return start + len(rows) * step
