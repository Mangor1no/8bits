"""The shops of Mossback camp ("Some of the houses are specified for selling stuff to the player (clothes/potions/weaponry/etc) so their looks need to be different comparing to normal houses"): each is a house of the
beastkin with something on its roof, as big as a man, that says what there is to buy: a pot of honey, a toadstool, a ball of wool with two needles, three carved masks."""
import functools
import math

import numpy as np
from PIL import Image

from maps import mosskit as K
from maps.kit import named
from maps.slant import IRON, WOOD, Pad, hash_

CLAY = ['#5a3428', '#8a5638', '#b47a4c', '#d49c68', '#ecc08c']
CAP = ['#6a1c26', '#a8302e', '#d8503a', '#f0785a', '#f8a888']
STEM = ['#8a7a6a', '#c8b8a0', '#e8dcc4', '#fbf4e4']
WOOL = ['#7a3018', '#b4501e', '#e07a30', '#f0a058', '#f8cc98']
HERB = ['#2c4a30', '#4c7440', '#78a04c', '#a8c868']


def pot():
    """A pot as big as a bear, honey up to its brim and over it."""
    p = Pad(50, 52)
    p.round(25, 14, 17, 24, lambda t, u: CLAY[max(0, min(4, (3 if u < -0.4 else 2 if u < 0.35 else 1) - (t > 0.9) + (0.16 < t < 0.24) - (0.24 < t < 0.3)))], 13)
    p.seal()
    b = Pad(50, 52)
    b.round(25, 12, 19, 4, lambda t, u: CLAY[3 if u < -0.3 else 2 if u < 0.5 else 1])
    b.lid(25, 12, 19, CLAY[4])
    b.lid(25, 12.4, 16, CLAY[0])
    b.lid(25, 13, 15.4, K.HONEY[2])
    b.lid(21, 12, 9, K.HONEY[3])
    b.lid(18, 11.4, 4, K.HONEY[5])
    for x, n, w in ((10, 15, 3), (16, 9, 3), (29, 18, 4), (38, 11, 3)):                     # it runs down its side
        b.box(x, 18, x + w, 18 + n, K.HONEY[3])
        b.box(x, 18, x + 1, 18 + n, K.HONEY[4])
        b.box(x + w - 1, 18, x + w, 18 + n, K.HONEY[2])
        b.disc(x + w / 2 - 0.5, 18 + n, w / 2 + 0.6, 2, K.HONEY[3])
    p.over(b.seal().im, 0, 0, 3)
    d = Pad(50, 52)                                                                        # the dipper
    d.line(30, 12, 42, 0, WOOD[3], 2)
    d.line(30, 12, 42, 0, WOOD[5], 1)
    p.over(d.seal().im, 0, 0, 0)
    return p.im


def toadstool():
    p = Pad(64, 50)
    p.round(32, 26, 8, 20, lambda t, u: STEM[3 if u < -0.3 else 2 if u < 0.4 else 1], 10)
    p.seal()
    c = Pad(64, 50)
    for y in range(4, 32):
        for x in range(2, 62):
            u, v = (x - 31.5) / 29, (y - 26) / 21
            if v < 0 and u * u + v * v < 1 or v >= 0 and u * u + (v * 21 / 6) ** 2 < 1:
                l = -0.75 * u - 0.9 * v
                c.dot(x, y, CAP[max(0, min(4, int(2.1 + l * 2.2 - (v > 0.06))))])
    for x, y, r in ((16, 17, 4.2), (31, 10, 4.8), (47, 18, 4.0), (26, 23, 3.0), (40, 27, 2.6), (9, 26, 2.4), (54, 27, 2.2)):
        c.disc(x, y, r, r * 0.72, STEM[1])
        c.disc(x - 0.4, y - 0.5, r - 0.9, r * 0.72 - 0.7, STEM[3])
    p.over(c.seal().im, 0, 0, 4)
    return p.im


def wool():
    """A ball of wool, two needles through it, its end hanging down."""
    p = Pad(60, 50)
    for s in (-1, 1):
        p.line(30 - s * 24, 4, 30 + s * 20, 40, IRON[2], 3)
        p.line(30 - s * 24, 4, 30 + s * 20, 40, IRON[5], 1)
        p.disc(30 - s * 25, 4, 3, 3, WOOD[4])
    p.seal()
    b = Pad(60, 50)
    for y in range(6, 46):
        for x in range(10, 50):
            u, v = (x - 29.5) / 18, (y - 25.5) / 18
            d = u * u + v * v
            if d < 1:
                turn = math.sin(((u * 0.9 + v * 0.5) if u < v else (v * 1.1 - u * 0.4)) * 17)
                b.dot(x, y, WOOL[max(0, min(4, int(2.3 - 1.1 * u - 1.2 * v + 0.7 * turn - 0.9 * (d > 0.8))))])
    p.over(b.seal().im, 0, 0, 1)
    return p.im


def masks():
    """Wolf, fox and bear, looking down on whoever comes in; two spears behind them."""
    p = Pad(92, 64)
    for s in (-1, 1):
        x0, y0, x1, y1 = 46 - s * 38, 60, 46 + s * 32, 14
        p.line(x0, y0, x1, y1, WOOD[3], 3)
        p.line(x0, y0, x1, y1, WOOD[5], 1)
        dx, dy = s * 0.84, -0.55                                                            # the blade, a leaf of iron, goes on where the shaft ends
        for i in range(16):
            half = 4.2 * math.sin(min(1, (i + 2) / 7) * math.pi / 2) if i < 6 else 4.2 * (1 - (i - 6) / 10)
            for k in range(-5, 6):
                if abs(k) <= half:
                    p.dot(x1 + dx * i - dy * k, y1 + dy * i + dx * k, IRON[5 if k * s < 0 else 3])
    p.seal()
    for x, y, kind in ((20, 32, 'wolf'), (72, 32, 'bear'), (46, 22, 'fox')):
        q = K.Pad(92, 64)
        K._face(q, x, y, kind)
        m = Pad(92, 64)
        m.im = q.im.copy()
        p.over(m.seal().im, 0, 0, 2)
    return p.im


EMBLEM = {'honey': pot, 'healer': toadstool, 'felt': wool, 'carver': masks}


@functools.lru_cache(None)
def shop(kind):
    """[as K.hill_house gives it]"""
    h = {'honey': lambda: K.hill_house(51, 186, 98, 132, 'ochre', 1, (-45, 45), None, flowers=4), 'healer': lambda: K.hill_house(52, 178, 96, 126, 'sage', 2, (-43, 43), None, flowers=5),
         'felt': lambda: K.yurt(7, 150, 50, 44, band=1, leaf=3), 'carver': lambda: K.hill_house(53, 190, 100, 138, 'planks', 0, (-47, 47), None, flowers=3)}[kind]()
    im, e = h['im'], EMBLEM[kind]()
    box = e.getbbox()
    e = e.crop(box)
    sunk = {'honey': 26, 'healer': 20, 'felt': 14, 'carver': 46}[kind]
    up = max(0, e.height - sunk)
    a = Image.new('RGBA', (im.width, im.height + up))
    a.alpha_composite(im.convert('RGBA'), (0, up))
    a.alpha_composite(e, (int(im.width / 2 + h['doors'][0] - e.width / 2), 0))
    roofs = getattr(im, 'roofs', None)
    a = named('house', a)
    if roofs is not None:
        m = np.pad(roofs, ((up, 0), (0, 0)))
        m &= ~(np.pad(np.array(e)[..., 3] > 0, ((0, a.height - e.height), (int(im.width / 2 + h['doors'][0] - e.width / 2), im.width - e.width - int(im.width / 2 + h['doors'][0] - e.width / 2))))[:a.height, :a.width])
        a.roofs = m
    return {**h, 'im': a}
