#!/usr/bin/env python3
"""Pixel-art intake check (skill: pixel-perfect).

usage: python3 pixel_audit.py FILE_OR_DIR [...] [--cell WxH]

For each PNG: pixel_size (gcd of equal-colour runs; 1 = native), opaque colour count,
soft-alpha pixel count (0 < a < 255), and whether each frame's 1 px border is clear.
--cell 64x56 checks the border of every cell of a sheet instead of the whole image.
"""
import math
import sys
from pathlib import Path

from PIL import Image


def pixel_size(im):
    px = im.load()
    w, h = im.size
    g = 0
    for y in range(h):
        run = 1
        for x in range(1, w + 1):
            if x < w and px[x, y] == px[x - 1, y]:
                run += 1
                continue
            g = math.gcd(g, run)
            if g == 1:
                return 1
            run = 1
    for x in range(w):
        run = 1
        for y in range(1, h + 1):
            if y < h and px[x, y] == px[x, y - 1]:
                run += 1
                continue
            g = math.gcd(g, run)
            if g == 1:
                return 1
            run = 1
    return g or 1


def border_clear(im, cell):
    a = im.getchannel('A').load()
    w, h = im.size
    cw, ch = cell or (w, h)
    bad = 0
    for oy in range(0, h - ch + 1, ch):
        for ox in range(0, w - cw + 1, cw):
            ring = [(ox + x, oy) for x in range(cw)] + [(ox + x, oy + ch - 1) for x in range(cw)]
            ring += [(ox, oy + y) for y in range(ch)] + [(ox + cw - 1, oy + y) for y in range(ch)]
            if any(a[p] for p in ring):
                bad += 1
    return bad


def audit(path, cell):
    if not Path(path).is_file():
        print(f'{path}: not found')
        return False
    im = Image.open(path).convert('RGBA')
    data = list(im.getdata())
    colours = {p[:3] for p in data if p[3] == 255}
    soft_px = [p for p in data if 0 < p[3] < 255]
    soft = len(soft_px)
    soft_kinds = len(set(soft_px))
    ps = pixel_size(im)
    bad = border_clear(im, cell)
    flags = []
    if ps > 1:
        flags.append(f'upscaled x{ps}: downscale by sampling block centres')
    if soft and soft_kinds <= 2:
        flags.append(f'{soft} px of {soft_kinds} translucent colour(s): a baked shadow/glow? '
                     'shadows should be multiply at draw time (skill: sprite-shadows)')
    elif soft:
        flags.append(f'soft alpha ({soft_kinds} kinds): antialiased edges, harden them')
    if bad:
        flags.append(f'{bad} frame(s) touch their border')
    if ps == 1 and soft_kinds > 8:
        flags.append('looks off-grid (AI/resampled?): inspect before use')
    print(f'{path}: {im.width}x{im.height} pixel_size={ps} colours={len(colours)} soft_alpha={soft}'
          + (f'  !! {"; ".join(flags)}' if flags else '  ok'))
    return not flags


def main(argv):
    cell = None
    if '--cell' in argv:
        i = argv.index('--cell')
        cell = tuple(int(v) for v in argv[i + 1].lower().split('x'))
        del argv[i:i + 2]
    paths = []
    for a in argv:
        p = Path(a)
        paths += sorted(p.rglob('*.png')) if p.is_dir() else [p]
    if not paths:
        print(__doc__)
        return 2
    ok = all([audit(p, cell) for p in paths])
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
