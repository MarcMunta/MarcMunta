"""Fonts and glyph matching for the README posters.

The rules are the portfolio engine's (src/lib/ascii/engine.js): a cell is
compared with the paper it is printed on, what is darker goes in the dark ink
and what is lighter in the light one, and the character whose own ink falls
closest to the cell's six regions wins.
"""
from __future__ import annotations

import base64
import glob
import gzip
import io
import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from fontTools import subset as ft_subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

ADVANCE = 0.6                # JetBrains Mono advance, in em
LINE = ADVANCE * 16 / 9      # a cell is 9 wide and 16 high, as on the site
BASELINE = 0.923             # from the top of the cell, in em
PRINTABLE = ''.join(chr(code) for code in range(32, 127))


# ---------------------------------------------------------------- fonts
def find_font(portfolio: Path, family: str) -> Path:
    """The latin file Next.js downloaded for the portfolio."""
    best, size = None, 0
    for pattern in ('out/_next/static/media/*.woff2', '.next/static/media/*.woff2'):
        for name in sorted(glob.glob(str(portfolio / pattern))):
            font = TTFont(name)
            glyphs = len(font.getBestCmap())
            if family in (font['name'].getDebugName(1) or '') and glyphs > size:
                best, size = Path(name), glyphs
    if not best:
        raise SystemExit(f'{family} not found: build the portfolio first (npm run build).')
    return best


def font_bytes(font: TTFont, flavor: str | None = None) -> bytes:
    # head.modified stays as shipped, so the same input gives the same bytes
    # and a rebuild does not churn every SVG.
    buffer = io.BytesIO()
    font.flavor = flavor
    font.recalcTimestamp = False
    font.save(buffer)
    return buffer.getvalue()


class Face:
    """One weight of a family: measures text and embeds only what it uses."""

    def __init__(self, source: Path, name: str, weight: int | None = None, kern: bool = True):
        font = TTFont(str(source))
        if 'fvar' in font and weight:
            font = instancer.instantiateVariableFont(font, {'wght': weight})
        self.name, self.kern = name, kern
        self.data = font_bytes(font)
        self.cmap, self.metrics = font.getBestCmap(), font['hmtx'].metrics
        self.upm = font['head'].unitsPerEm
        self.subsets = {}

    def width(self, text: str, size: float, tracking: float = 0) -> float:
        missing = [ch for ch in text if ord(ch) not in self.cmap]
        if missing:
            raise SystemExit(f'{self.name} has no glyph for {missing}')
        return sum(self.metrics[self.cmap[ord(ch)]][0] for ch in text) * size / self.upm + tracking * size * len(text)

    def css(self, text: str) -> str:
        """@font-face with a subset; the name table (and with it the font's
        copyright and OFL notice) is kept."""
        key = ''.join(sorted(set(text) | {' '}))
        if key in self.subsets:
            return self.subsets[key]
        clone = TTFont(io.BytesIO(self.data), recalcTimestamp=False)
        options = ft_subset.Options()
        options.name_IDs = ['*']
        options.name_languages = ['*']
        options.layout_features = ['kern'] if self.kern else []
        subsetter = ft_subset.Subsetter(options)
        subsetter.populate(text=key)
        subsetter.subset(clone)
        data = base64.b64encode(font_bytes(clone, 'woff2')).decode()
        self.subsets[key] = f"@font-face{{font-family:'{self.name}';src:url(data:font/woff2;base64,{data}) format('woff2')}}"
        return self.subsets[key]


def shape_table(face: Face, width: int = 36) -> np.ndarray:
    """How much ink every printable character lays in each of the six regions
    of its cell, scaled by the fullest character there."""
    height, size = width * 16 // 9, width / ADVANCE
    pil = ImageFont.truetype(io.BytesIO(face.data), size=round(size))
    rows, cols = np.minimum(np.arange(height) * 3 // height, 2), np.minimum(np.arange(width) * 2 // width, 1)
    table = []
    for ch in PRINTABLE:
        image = Image.new('L', (width, height), 0)
        ImageDraw.Draw(image).text((0, BASELINE * size), ch, fill=255, font=pil, anchor='ls')
        ink = np.asarray(image, dtype=float) / 255
        table.append([ink[np.ix_(rows == r, cols == c)].mean() for r in range(3) for c in range(2)])
    table = np.array(table)
    return table / np.maximum(table.max(axis=0), 0.01)


# ---------------------------------------------------------------- prints
@dataclass
class Print:
    """A figure as characters: `glyph` (rows, cols), the `mean` ink of each
    cell, whether it is the `light` ink, and how much accent it carries."""
    glyph: np.ndarray
    mean: np.ndarray
    light: np.ndarray
    signal: np.ndarray

    @property
    def shape(self):
        return self.glyph.shape


def load(path: Path) -> dict:
    with gzip.open(path, 'rt', encoding='utf-8') as handle:
        return json.load(handle)


def photo(entry: dict) -> Image.Image:
    pixels = np.frombuffer(base64.b64decode(entry['pixels']), dtype=np.uint8)
    return Image.fromarray(pixels.reshape(entry['h'], entry['w'], 4)[::-1].copy(), 'RGBA')


def develop(entry: dict, shapes: np.ndarray, turn: int | None = None) -> Print:
    data = entry['cells'] if turn is None else entry['turns'][turn]
    rows, cols, ground = entry['rows'], entry['cols'], entry['tone']
    cells = np.frombuffer(base64.b64decode(data), dtype=np.uint8).reshape(rows * cols, 8) / 255
    region, signal, cover = cells[:, :6], cells[:, 6], cells[:, 7]
    up = np.maximum(region - ground, 0) / max(1 - ground, 0.02)
    down = np.maximum(ground - region, 0) / max(ground, 0.02)
    light = up.sum(1) >= down.sum(1)
    ink = np.clip(np.where(light[:, None], up, down), 0, 1)
    peak, mean = ink.max(1), ink.mean(1)
    # Differences inside a cell are exaggerated, so an edge picks a character
    # that leans on one side.
    sharp = (ink / np.maximum(peak, 1e-6)[:, None]) ** 1.45 * peak[:, None]
    best = ((sharp[:, None, :] - shapes[None]) ** 2).sum(2).argmin(1)
    glyph = np.array(list(PRINTABLE))[best]
    glyph[(peak < 0.045) | (cover < 0.01)] = ' '
    grid = lambda values: values.reshape(rows, cols)
    # Specks of a few characters read as dirt at this size.
    parts, count = ndimage.label(grid(glyph) != ' ', structure=np.ones((3, 3)))
    small = np.flatnonzero(np.bincount(parts.ravel(), minlength=count + 1) < 4)
    glyph[np.isin(parts.ravel(), small)] = ' '
    return Print(grid(glyph), grid(np.where(peak < 0.045, 0, mean)), grid(light), grid(signal))
