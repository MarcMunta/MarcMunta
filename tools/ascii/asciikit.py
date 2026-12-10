"""Glyph-level ASCII rendering shared by the README figures.

Every glyph is rasterised from the same JetBrains Mono the portfolio ships,
so a cell is matched by its *shape*, not only its tone: an eyebrow becomes a
run of `-~_`, a jaw line `/` or `)`, the hair `#%@`. The figures exported from
the portfolio are rasterised into cells with the site's own rules.
"""
from __future__ import annotations

import io
import glob
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools import subset as ft_subset

ADVANCE = 0.6          # JetBrains Mono advance, in em
LINE = 1.25            # line height, in em
CHARSET = ''.join(chr(c) for c in range(32, 127))
TONES = ' .:-=+*#%@'
LINES = '-/|\\'
DIGITS = '0123456789'


# ---------------------------------------------------------------- fonts
def find_font(portfolio: Path) -> Path:
    """The latin JetBrains Mono file Next.js downloaded for the portfolio."""
    best, size = None, 0
    for pattern in ('out/_next/static/media/*.woff2', '.next/static/media/*.woff2'):
        for name in glob.glob(str(portfolio / pattern)):
            font = TTFont(name)
            if 'JetBrains' not in (font['name'].getDebugName(1) or ''):
                continue
            glyphs = len(font.getBestCmap())
            if glyphs > size:
                best, size = Path(name), glyphs
    if not best:
        raise SystemExit('JetBrains Mono not found: build the portfolio first (npm run build).')
    return best


def instance(source: Path, weight: int) -> TTFont:
    font = TTFont(str(source))
    if 'fvar' in font:
        font = instancer.instantiateVariableFont(font, {'wght': weight})
    return font


def font_bytes(font: TTFont, flavor: str | None = None) -> bytes:
    # Keep head.modified as shipped, so the same input gives the same bytes
    # and a rebuild does not churn every SVG.
    buffer = io.BytesIO()
    font.flavor = flavor
    font.recalcTimestamp = False
    font.save(buffer)
    return buffer.getvalue()


def subset_woff2(font: TTFont, text: str) -> bytes:
    """A woff2 holding only the characters a figure uses; the name table (and
    with it the font's copyright and OFL notice) is kept."""
    clone = TTFont(io.BytesIO(font_bytes(font)), recalcTimestamp=False)
    options = ft_subset.Options()
    options.name_IDs = ['*']
    options.name_languages = ['*']
    options.notdef_outline = True
    options.layout_features = []
    subsetter = ft_subset.Subsetter(options)
    subsetter.populate(text=''.join(sorted(set(text) | {' '})))
    subsetter.subset(clone)
    return font_bytes(clone, 'woff2')


# ---------------------------------------------------------------- glyphs
class GlyphSet:
    """Coverage bitmaps of every glyph at one cell size (pw x ph pixels)."""

    def __init__(self, font: TTFont, pw: int, ph: int, chars: str = CHARSET, oversample: int = 4):
        self.pw, self.ph, self.chars = pw, ph, chars
        em = pw / ADVANCE
        size = em * oversample
        pil = ImageFont.truetype(io.BytesIO(font_bytes(font)), size=round(size))
        upm = font['head'].unitsPerEm
        hhea = font['hhea']
        ascent, descent = hhea.ascent / upm, -hhea.descent / upm
        # Same vertical placement the SVG uses: the glyph box centred in the line.
        self.baseline = (LINE - (ascent + descent)) / 2 + ascent   # in em, from the cell top
        W, H = pw * oversample, ph * oversample
        maps = []
        for ch in chars:
            img = Image.new('L', (W, H), 0)
            ImageDraw.Draw(img).text((0, self.baseline * size), ch, fill=255, font=pil, anchor='ls')
            small = img.resize((pw, ph), Image.BOX)
            maps.append(np.asarray(small, dtype=np.float32) / 255)
        self.maps = np.stack(maps)                       # (n, ph, pw)
        self.cover = self.maps.mean(axis=(1, 2))         # mean ink per glyph

    def subset(self, chars: str) -> 'GlyphSet':
        keep = [self.chars.index(c) for c in chars]
        other = object.__new__(GlyphSet)
        other.__dict__.update(self.__dict__)
        other.chars = chars
        other.maps = self.maps[keep]
        other.cover = self.cover[keep]
        return other


def match_shapes(ink: np.ndarray, glyphs: GlyphSet, cols: int, rows: int,
                 blur: float = 0.9, tone_weight: float = 6.0, space_below: float = 0.03) -> list[str]:
    """Pick, per cell, the glyph whose blurred bitmap is closest to the blurred
    ink patch (structure), with a pull towards the same mean ink (tone)."""
    pw, ph = glyphs.pw, glyphs.ph
    img = Image.fromarray(np.clip(ink * 255, 0, 255).astype(np.uint8))
    big = np.asarray(img.resize((cols * pw, rows * ph), Image.BICUBIC), dtype=np.float32) / 255
    # Full ink maps to the densest glyph's coverage.
    scale = glyphs.cover.max()
    big = ndimage.gaussian_filter(big * scale, blur)
    patches = big.reshape(rows, ph, cols, pw).transpose(0, 2, 1, 3).reshape(rows * cols, ph * pw)
    gmaps = np.stack([ndimage.gaussian_filter(m, blur) for m in glyphs.maps]).reshape(len(glyphs.chars), -1)
    # ||p - g||^2 = p.p - 2 p.g + g.g, for every pair at once.
    err = (patches ** 2).sum(1)[:, None] - 2 * patches @ gmaps.T + (gmaps ** 2).sum(1)[None, :]
    mean_p = patches.mean(1)[:, None]
    err += tone_weight * (ph * pw) * (mean_p - glyphs.cover[None, :]) ** 2
    best = err.argmin(1)
    out = np.array(list(glyphs.chars))[best].reshape(rows, cols)
    out[(mean_p[:, 0] < space_below * scale).reshape(rows, cols)] = ' '
    return [''.join(r).rstrip() for r in out]


# ---------------------------------------------------------------- figures
def raster_figure(points: list, cols: int, rows: int, extent, gain: float, glyphs: GlyphSet,
                  fill: float = 0.94, point_alpha: float = 0.15):
    """The site's cell rules: density -> measured tone ramp, coherent direction
    -> a line glyph, signal -> accent. Returns (rows of text, accent mask)."""
    pts = np.asarray(points, dtype=np.float32)
    x, y, dx, dy, w, sig = pts.T
    cell_w, cell_h = ADVANCE, LINE                       # in em, ratio matters only
    # Fit the figure's extent into the grid, keeping the cell aspect.
    span_x, span_y = 2 * extent[0], 2 * extent[1]
    unit = min(cols * cell_w / span_x, rows * cell_h / span_y) * fill
    cx = x * unit / cell_w + cols / 2
    cy = y * unit / cell_h + rows / 2
    i, j = np.floor(cx).astype(int), np.floor(cy).astype(int)
    ok = (i >= 0) & (i < cols) & (j >= 0) & (j < rows)
    i, j, w, sig, dx, dy = i[ok], j[ok], w[ok], sig[ok], dx[ok], dy[ok]
    dens = np.zeros((rows, cols)); signal = np.zeros((rows, cols))
    c2 = np.zeros((rows, cols)); s2 = np.zeros((rows, cols)); tw = np.zeros((rows, cols))
    np.add.at(dens, (j, i), w * point_alpha)
    np.add.at(signal, (j, i), w * sig)
    has = (dx != 0) | (dy != 0)
    ang = np.arctan2(-dy, dx)                            # y up
    np.add.at(c2, (j[has], i[has]), w[has] * np.cos(2 * ang[has]))
    np.add.at(s2, (j[has], i[has]), w[has] * np.sin(2 * ang[has]))
    np.add.at(tw, (j[has], i[has]), w[has])
    level = 1 - np.exp(-dens * gain)
    coherence = np.where(tw > 0, np.hypot(c2, s2) / np.maximum(tw, 1e-6), 0)
    angle = (np.arctan2(s2, c2) / 2) % math.pi
    accent = (signal / np.maximum(dens / point_alpha, 1e-6)) > 0.5
    tones = glyphs.subset(TONES[1:])
    order = np.argsort(tones.cover)
    ramp = ''.join(np.array(list(tones.chars))[order])
    lo, hi = tones.cover[order][0], tones.cover[order][-1]
    out = []
    for r in range(rows):
        row = []
        for c in range(cols):
            v = level[r, c]
            if v < 0.05:
                row.append(' ')
            elif coherence[r, c] > 0.55 and v > 0.13:
                a = angle[r, c]
                if a < 0.36 or a > 2.78:
                    row.append('-')
                elif abs(a - math.pi / 2) < 0.46:
                    row.append('|')
                else:
                    row.append('/' if a < math.pi / 2 else '\\')
            else:
                k = min(len(ramp) - 1, int(v * len(ramp)))
                row.append(ramp[k])
        out.append(''.join(row))
    return out, accent & (level >= 0.05)


def despeckle(rows: list[str], accent, reach=(2, 1)):
    """Blanks glyphs with no other glyph within `reach` (cols, rows): stray
    dust points that read as dirt once the figure is small."""
    grid = np.array([list(r) for r in rows])
    ink = grid != ' '
    rx, ry = reach
    pad = np.pad(ink, ((ry, ry), (rx, rx)))
    near = sum(pad[ry + dy:ry + dy + ink.shape[0], rx + dx:rx + dx + ink.shape[1]]
               for dy in range(-ry, ry + 1) for dx in range(-rx, rx + 1)) - ink
    lone = ink & (near == 0)
    grid[lone] = ' '
    return [''.join(r) for r in grid], accent & ~lone


def trim(rows: list[str], accent, pad=(2, 1)):
    """Crops the grid to its ink, keeping `pad` (cols, rows) around it."""
    grid = np.array([list(r) for r in rows])
    ys, xs = np.nonzero(grid != ' ')
    if not len(xs):
        return rows, accent
    x0, x1 = max(0, xs.min() - pad[0]), min(grid.shape[1], xs.max() + 1 + pad[0])
    y0, y1 = max(0, ys.min() - pad[1]), min(grid.shape[0], ys.max() + 1 + pad[1])
    return [''.join(r) for r in grid[y0:y1, x0:x1]], accent[y0:y1, x0:x1]


# ---------------------------------------------------------------- preview
def preview(rows: list[str], font: TTFont, path: Path, fg=(19, 19, 18), bg=(238, 236, 229), px: int = 14):
    pil = ImageFont.truetype(io.BytesIO(font_bytes(font)), size=px)
    cw, lh = px * ADVANCE, px * LINE
    width = int(max((len(r) for r in rows), default=1) * cw + 24)
    img = Image.new('RGB', (width, int(len(rows) * lh + 24)), bg)
    draw = ImageDraw.Draw(img)
    for n, row in enumerate(rows):
        draw.text((12, 12 + n * lh), row, fill=fg, font=pil)
    img.save(path)
