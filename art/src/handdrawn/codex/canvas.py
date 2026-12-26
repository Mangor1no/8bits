"""What the pictures of the Guardian's fight are painted with (things.py, vault.py): their colours, a canvas for each, and numbers that look like chance."""
import math

from PIL import Image

from lib.pen import Canvas, compose, flat

from .drawing import LEAST
from .palette import DARK, PAL
from .skeleton import near

RIM = 14                                            # px of canvas round a cell, so that the pen has room at its edges
MORE = {'0': (22, 18, 34), '5': (36, 30, 54), '6': (52, 45, 74), '7': (72, 64, 98), '8': (94, 85, 122), '9': (118, 109, 148), '@': (146, 137, 174), '$': (178, 170, 202),                # stone, and the pages underfoot
        'h': (30, 21, 30), 'i': (50, 35, 44), 'j': (74, 53, 60), 'k': (102, 76, 78), 'l': (134, 106, 100),                                                                                 # roots and boards
        'G': (56, 72, 46), 'H': (120, 150, 74), 'I': (196, 222, 118), 'J': (246, 255, 206),                                                                                                 # what glows
        'K': (52, 32, 50), 'L': (88, 46, 62), 'M': (122, 66, 72), 'N': (36, 46, 74), 'O': (56, 74, 104), 'P': (40, 58, 58), 'Q': (62, 88, 78), 'V': (96, 78, 52), 'W': (134, 112, 72),        # the backs of the books
        'X': (112, 44, 38), 'Y': (176, 76, 54), 'Z': (222, 132, 84)}                                                                                                                       # red chalk: the snail's shell
INK = {**PAL, **MORE}
DIM = {**DARK, '$': '9', '@': '8', '9': '7', '8': '6', '7': '5', '6': '0', '5': '0', '0': 'o', 'l': 'j', 'k': 'i', 'j': 'h', 'i': 'h', 'h': 'o', 'J': 'I', 'I': 'H', 'H': 'G', 'G': 'o', 'M': 'K', 'L': 'K', 'K': 'o',
       'O': 'N', 'N': 'o', 'Q': 'P', 'P': 'o', 'W': 'V', 'V': 'i', 'Z': 'Y', 'Y': 'X', 'X': 'o'}


# ---- canvases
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
