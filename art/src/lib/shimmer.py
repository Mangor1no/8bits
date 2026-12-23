"""How much of an animal is drawn anew from one drawing to the next, where it should only have moved. In a good animation by hand
a patch of the coat goes where the body goes; inked again in every drawing, its light and its fur swim, though each still is fine.

Each 8 x 8 patch that lies within the animal is looked up in the next drawing, wherever it may have gone to (6 px each way); what
counts is the share of its pixels that differ even at the best place. Measured so, professional wolves and foxes have 3 to 7 % as
they stand, 5 to 16 % as they walk, 13 to 30 % at a run.

    docker run --rm -v "$PWD":/work --entrypoint python3 kotl-art:1 -m lib.shimmer ../sprites/enemies/<sheet>.png <cell> [row ...]
"""
import sys

import numpy as np
from PIL import Image

PATCH, STEP, REACH, FULL = 8, 4, 6, .95              # px; how much of a patch must be animal


def redrawn(a, b):
    """The share of each patch of the drawing a that is new in b."""
    h, w = a.shape
    near = np.lib.stride_tricks.sliding_window_view(np.pad(b, REACH), (PATCH, PATCH))
    for y in range(0, h - PATCH + 1, STEP):
        for x in range(0, w - PATCH + 1, STEP):
            patch = a[y:y + PATCH, x:x + PATCH]
            if (patch > 0).mean() >= FULL:
                yield (near[y:y + 2 * REACH + 1, x:x + 2 * REACH + 1] != patch).mean(axis=(2, 3)).min()


def row(sheet, cell, r):
    """The drawings in a row of a sheet, as one number a pixel, 0 where it is see-through."""
    px = np.asarray(sheet).astype(np.int64)[r * cell:(r + 1) * cell]
    px = np.where(px[..., 3] < 128, 0, (px[..., 0] << 16 | px[..., 1] << 8 | px[..., 2]) + 1)
    cells = [px[:, i:i + cell] for i in range(0, px.shape[1] - cell + 1, cell)]
    return [c for c in cells if c.any()]


if __name__ == '__main__':
    img, size = Image.open(sys.argv[1]).convert('RGBA'), int(sys.argv[2])
    for r in map(int, sys.argv[3:] or range(img.height // size)):
        loop = row(img, size, r)
        shares = [s for i, a in enumerate(loop) for s in redrawn(a, loop[(i + 1) % len(loop)])]
        if shares:
            print(f'row {r}: {len(loop)} drawings, {100 * np.mean(shares):.0f} % drawn anew')
