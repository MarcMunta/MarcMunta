"""Turns the frames shot by record.mjs into the films of the README.

    python encode.py --frames <folder> [--quality 34]

Every film gives two files: the animated loop and, for whoever asks for less
motion, a still of its best moment.
"""
from __future__ import annotations

import argparse
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image

FILMS = Path(__file__).resolve().parent.parent.parent / 'assets' / 'film'


def encode(folder: Path, quality: int) -> tuple[str, int, int]:
    film = json.loads((folder / 'film.json').read_text())
    frames = [Image.open(path).convert('RGB') for path in sorted(folder.glob('*.png'))]
    loop, still = FILMS / f'{folder.name}.webp', FILMS / f'{folder.name}-still.webp'
    # Whole milliseconds that add up to the real length of the loop.
    ticks = [round(index * 1000 / film['fps']) for index in range(len(frames) + 1)]
    frames[0].save(loop, save_all=True, append_images=frames[1:], loop=0, quality=quality, method=4,
                   duration=[b - a for a, b in zip(ticks, ticks[1:])])
    frames[film['still']].save(still, quality=72, method=6)
    return folder.name, loop.stat().st_size, still.stat().st_size


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--frames', type=Path, required=True)
    parser.add_argument('--quality', type=int, default=34)
    options = parser.parse_args()
    FILMS.mkdir(parents=True, exist_ok=True)
    folders = sorted(path.parent for path in options.frames.glob('*/film.json'))
    with ProcessPoolExecutor(6) as pool:
        for name, loop, still in pool.map(encode, folders, [options.quality] * len(folders)):
            print(f'{name:<18} {loop / 1e6:5.2f} MB   still {still / 1e3:4.0f} KB')


if __name__ == '__main__':
    main()
