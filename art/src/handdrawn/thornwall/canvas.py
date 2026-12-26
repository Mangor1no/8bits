"""What the pictures of the Sentinel's fight are painted with (things.py, road.py): their colours, a canvas for each, and numbers that look like chance."""
import math

from PIL import Image

from lib.pen import Canvas, compose, flat

from .drawing import LEAST
from .palette import DARK, PAL
from .skeleton import near

RIM = 14                                            # px of canvas round a cell, so that the pen has room at its edges
MORE = {'0': (16, 22, 42), '7': (27, 39, 66), '8': (42, 62, 95), '9': (64, 95, 127), '!': (98, 137, 163), '@': (148, 186, 202), '$': (208, 234, 238),                                   # the silver forest
        'L': (20, 38, 42), 'M': (28, 52, 52), 'N': (38, 68, 61), 'O': (50, 87, 71), 'P': (70, 110, 84), 'Q': (104, 143, 101),                                                               # grass, at night
        'R': (40, 33, 47), 'S': (56, 47, 61), 'T': (74, 63, 75), 'U': (96, 84, 93), 'V': (124, 112, 117), 'W': (154, 144, 143),                                                             # the old road
        'X': (72, 18, 30), 'Y': (142, 34, 38), 'Z': (214, 62, 48), '%': (255, 132, 84)}                                                                                                      # pulled tight
INK = {**PAL, **MORE}
DIM = {**DARK, '$': '@', '@': '!', '!': '9', '9': '8', '8': '7', '7': '0', '0': 'o', 'Q': 'O', 'P': 'N', 'O': 'M', 'N': 'L', 'M': 'o', 'L': 'o', 'W': 'U', 'V': 'T', 'U': 'S', 'T': 'R', 'S': 'o', 'R': 'o',
       '%': 'Y', 'Z': 'X', 'Y': 'o', 'X': 'o'}


def room(w, h, x, y):
    return Canvas(w + 2 * RIM, h + 2 * RIM, x + RIM, y + RIM)


def cell(cv, parts, least=LEAST, cut=False, shade=DIM):
    parts = [p for p in parts if p.mask.getbbox()]
    im = flat(compose(parts, shade, least=least), INK) if parts else Image.new('RGBA', (cv.w, cv.h))
    x0, y0, x1, y1 = im.getbbox() or (RIM, RIM, RIM, RIM)
    if not cut and (min(x0, y0) < RIM or x1 > cv.w - RIM or y1 > cv.h - RIM):
        raise SystemExit(f'it is cut off: {x0 - RIM, y0 - RIM, x1 - RIM, y1 - RIM} in {cv.w - 2 * RIM, cv.h - 2 * RIM}')
    return im.crop((RIM, RIM, cv.w - RIM, cv.h - RIM))


def put(im, x, y, ch):
    x, y = near(x), near(y)
    if 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((x, y), (*INK[ch], 255))


def stamp(im, lines, x, y, turn=None):
    for j, row in enumerate(lines):
        for i, ch in enumerate(row):
            if ch not in '. ':
                put(im, x + i, y + j, (turn or {}).get(ch, ch))


def mess(*n):
    """A number from 0 to 1 that belongs to these."""
    q = 0
    for v in n:
        q = (q * 73 + int(v) * 179 + 41) % 10007
    return (q * q % 9973) / 9973


def cloud(x, y, big, seed=0):
    """A soft, uneven number from 0 to 1 over the ground."""
    u, v = x / big, y / big
    i, j = math.floor(u), math.floor(v)
    a, b = u - i, v - j
    a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
    top, low = (mess(i + 50, k + 50, seed) * (1 - a) + mess(i + 51, k + 50, seed) * a for k in (j, j + 1))
    return top * (1 - b) + low * b
