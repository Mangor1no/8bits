"""What moves in a town, on one sheet for all maps: overworld/life.png, and life.json {kind: {at, size, frames, ms, foot}}. Smoke, the mill's wheel, a fountain,
washing on the line, bunting, flags, sparks; doves, ducks, cats, hens, chicks, sheep; the little signs over people's heads. Also what a town stands about with
(signs, benches, a notice board), as pictures for the plans. All in whole, hard pixels."""
import functools
import json
import math

import numpy as np
from PIL import Image

from maps.kit import makers, out, ramped, rgb, vendor
from maps.slant import SLANT

LINE = '#33222e'


def grid(rows, cols):
    im = Image.new('RGBA', (max(len(r) for r in rows), len(rows)))
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c in cols:
                im.putpixel((x, y), (*rgb(cols[c]), 255))
    return im


class Pad:
    def __init__(self, w, h):
        self.im = Image.new('RGBA', (w, h))
        self.w, self.h = w, h

    def dot(self, x, y, c):
        x, y = math.floor(x + 0.5), math.floor(y + 0.5)
        if 0 <= x < self.w and 0 <= y < self.h:
            self.im.putpixel((x, y), (*rgb(c), 255))

    def line(self, x0, y0, x1, y1, c, wide=1):
        n = int(max(abs(x1 - x0), abs(y1 - y0), 1))
        for i in range(n + 1):
            x, y = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n
            for k in range(wide):
                self.dot(x + (k if abs(y1 - y0) >= abs(x1 - x0) else 0), y + (0 if abs(y1 - y0) >= abs(x1 - x0) else k), c)

    def box(self, x0, y0, x1, y1, c):
        self.im.paste((*rgb(c), 255), (x0, y0, x1, y1))

    def disc(self, cx, cy, rx, ry, c, keep=lambda x, y: True):
        for y in range(int(cy - ry), int(cy + ry) + 2):
            for x in range(int(cx - rx), int(cx + rx) + 2):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1 and keep(x, y):
                    self.dot(x, y, c)


def smoke(n=16):
    """Out of a chimney: five puffs that rise, grow, lean with the wind and come apart. Cream and lilac, for it is warm in there."""
    got = []
    for f in range(n):
        p = Pad(30, 58)
        for i in reversed(range(5)):
            a = ((f / n + i) / 5) % 1
            x, y, r = 8 + 13 * a ** 1.4 + math.sin(a * 7 + i) * 1.4, 54 - 47 * a, 1.8 + 4.2 * a ** 0.8
            hole = (lambda x, y: True) if a < 0.62 else (lambda x, y: (x + y) % 2 == 0) if a < 0.82 else (lambda x, y: x % 2 == 0 and y % 2 == 0)
            p.disc(x, y, r, r * 0.9, '#cdbdd6', hole)
            p.disc(x - 0.6, y - 0.8, r * 0.78, r * 0.68, '#ebdfe6', hole)
            p.disc(x - 1.2, y - 1.4, r * 0.46, r * 0.40, '#fffaee', hole)
        got.append(p.im)
    return got


WOOD = ['#3c2430', '#6a4028', '#94602f', '#bc843e', '#dfae5c']


WHEEL, WHEEL_OFF = 26, 30                                                        # px: so high over the water lies the axle of the mill's wheel, and so far before the mill's wall it stands


def wheel(n=12):
    """The mill's wheel. It hangs before the mill's low wing in a bay of the river (Land.bay) and faces us; the water under it runs out to the right, so it turns against the clock. One sees it at a slant
    (slant.py): two rings, the far one a little higher, and between them the boards, which are broad enough to catch the water. What is under water is not seen. It has sixteen boards, but eight spokes: the last
    drawing has to lead on to the first for the spokes, too, or they jump back to and fro ("the wheel is not circle around")."""
    got, deep, w = [], 6, 84
    cx, cy = 41.5, 42.5                                                         # the middle of the near ring
    wall = cy - WHEEL_OFF                                                       # there the axle goes into the mill
    water = int(cy + WHEEL)
    for f in range(n):
        p, t = Pad(w, water + 13), f / n
        turn = -t * math.tau / 8
        ring = [turn + i * math.tau / 16 for i in range(16)]

        def rim(cy, tones):
            for y in range(w):
                for x in range(w):
                    d = math.hypot(x - cx, y - cy)
                    if 24.5 <= d <= 31.5 and y <= water:
                        p.dot(x, y, tones[0] if d < 25.5 or d > 30.5 else tones[3] if d > 29 and y < cy - 8 else tones[2] if y < cy + 10 else tones[1])

        def stick(x0, y0, x1, y1, c, wide):
            for i in range(41):
                x, y = x0 + (x1 - x0) * i / 40, y0 + (y1 - y0) * i / 40
                for k in range(wide):
                    u, v = (x + k, y) if abs(y1 - y0) >= abs(x1 - x0) else (x, y + k)
                    if v <= water:
                        p.dot(u, v, c)

        def spokes(cy, tones):
            for a in ring[::2]:
                x, y = math.cos(a), math.sin(a)
                stick(cx + x * 5, cy + y * 5, cx + x * 25, cy + y * 25, tones[0], 4)
                stick(cx + x * 5, cy + y * 5, cx + x * 25, cy + y * 25, tones[2] if y < 0.3 else tones[1], 2)
        p.box(int(cx) - 7, int(wall) - 7, int(cx) + 9, int(wall) + 7, WOOD[0])     # its bearing in the wall, and the axle that comes out of it
        p.box(int(cx) - 6, int(wall) - 6, int(cx) + 8, int(wall) + 6, '#545a7c')
        p.box(int(cx) - 6, int(wall) - 6, int(cx) + 8, int(wall) - 5, '#98a4bc')
        p.box(int(cx) - 4, int(wall) - 3, int(cx) + 6, int(cy), WOOD[0])
        p.box(int(cx) - 3, int(wall) - 2, int(cx) + 5, int(cy), '#454b6c')         # (of iron: a brown one is a spoke that stands still)
        p.box(int(cx) - 2, int(wall) - 2, int(cx) + 1, int(cy), '#7480a4')
        rim(cy - deep, [WOOD[0], '#4e3026', '#5c3a28', '#7a4e2c'])
        spokes(cy - deep, [WOOD[0], '#4e3026', '#5c3a28', '#5c3a28'])
        for a in sorted(ring, key=lambda a: math.sin(a)):                         # the boards, the upper ones first: each from the near ring to the far one
            x, y = math.cos(a), math.sin(a)
            for k, (r0, r1) in enumerate(((25, 36), (26, 35))):
                for d in range(deep + 2 - 2 * k):
                    q = deep - d + 1 - k
                    stick(cx + x * r0, cy + y * r0 - q, cx + x * r1, cy + y * r1 - q, WOOD[0] if not k else WOOD[4] if y < 0.2 else WOOD[3], 3 - k)
            stick(cx + x * 26, cy + y * 26, cx + x * 35, cy + y * 35, WOOD[0], 4)
            stick(cx + x * 26, cy + y * 26, cx + x * 34, cy + y * 34, WOOD[3] if y < 0.5 else WOOD[2], 2)
        rim(cy, [WOOD[0], *WOOD[2:]])
        spokes(cy, [WOOD[0], *WOOD[2:]])
        p.disc(cx, cy, 6, 6, WOOD[0])
        p.disc(cx, cy, 4.6, 4.6, '#6f87a8')
        p.disc(cx - 1, cy - 1, 2, 2, '#b9cbe0')
        for a in ring:                                                            # what comes up out of it drips
            x, y = math.cos(a), math.sin(a)
            if x > 0.2 and y > -0.3:
                for j in range(3):
                    p.dot(cx + x * 33 + j, min(water, cy + y * 33 + 2 + j * 2), ['#e6f8fc', '#8cc8ea', '#8cc8ea'][j])
        for i in range(14):
            q = (i * 0.618 + 2 * t) % 1
            p.dot(cx + 12 + (i * 7) % 25, water - math.sin(q * math.pi) * (5 + i % 9), ['#e6f8fc', '#8cc8ea', '#58a4d6'][i % 3])
        for x in range(w):                                                        # where it dips in the water boils up: a hump of white, thin at its ends
            d = (x - cx - 3) / 31
            if abs(d) < 1:
                y = water - 1 + round(1.3 * math.sin(x * 0.8 - 2 * t * math.tau))
                high = round((4.6 if d > 0 else 3.4) * (1 - d * d) + 0.9 * math.sin(x * 1.5 - 2 * t * math.tau))
                for j in range(-1, high):
                    p.dot(x, y + j, '#ffffff' if j < high - 2 else '#cdeaf4')
        for i in range(14):                                                       # and runs off to the right in streaks that spread and fade
            q = (i * 0.382 + 2 * t) % 1
            x, y = cx - 10 + q * 46 + i % 3 * 3, water + 3 + ((i * 5) % 9) * (0.4 + q * 0.6)
            for j in range(round(6 - q * 4)):
                p.dot(x + j, y, '#ffffff' if q < 0.35 else '#cdeaf4' if q < 0.7 else '#86bdc0')
        got.append(p.im)
    return got


def sails(n=8):
    """A windmill's sails: four, of canvas on a lattice, and they turn against the clock. A quarter of a turn, and they look as they did."""
    got, c, far = [], 60, 57
    Y, X = np.mgrid[0:c * 2, 0:c * 2] + 0.5 - c
    col = lambda h: np.array(rgb(h))
    for f in range(n):
        a = np.zeros((c * 2, c * 2, 4), np.uint8)
        whole = np.zeros((c * 2, c * 2), bool)
        for i in range(4):
            t = -f / n * math.tau / 4 + i * math.tau / 4 + 0.35
            u, v = X * math.cos(t) + Y * math.sin(t), -X * math.sin(t) + Y * math.cos(t)
            arm, cloth = (abs(v) < 1.7) & (u > 0) & (u < far), (v > -0.5) & (v < 14.5) & (u > 17) & (u < far - 1)
            a[cloth] = (*col('#f4ead2'), 255)
            a[cloth & (v > 10)] = (*col('#e2d0b4'), 255)
            a[cloth & ((np.floor(u - 17) % 9 < 1.3) | (v > 13.2) | (abs(v - 7) < 0.8) | (u > far - 2.4) | (u < 18.4))] = (*col('#b07c48'), 255)
            a[arm] = (*col(WOOD[1]), 255)
            a[arm & (v < -0.3)] = (*col(WOOD[2]), 255)
            whole |= arm | cloth
        hub = np.hypot(X, Y)
        a[hub < 6.2] = (*col(WOOD[1]), 255)
        a[hub < 5] = (*col('#6f87a8'), 255)
        a[np.hypot(X + 1, Y + 1.2) < 2.4] = (*col('#b9cbe0'), 255)
        whole |= hub < 6.2
        near = whole.copy()
        for s, ax in ((1, 0), (-1, 0), (1, 1), (-1, 1)):
            near |= np.roll(whole, s, ax)
        a[near & ~whole] = (*col(LINE), 255)
        got.append(Image.fromarray(a, 'RGBA'))
    return got


STONE = ['#1e2132', '#4d607e', '#7d95b2', '#a9bed4', '#d2dfec']


def washing(n=8, seed=0):
    """On a line between two posts: sheets, a shirt, somebody's red stockings. Each column of the cloth goes its own way in the wind."""
    got = []
    cloth = [(12, 17, '#f4eee2', '#cfc6dc'), (33, 13, '#6c8cc0', '#46609a'), (50, 18, '#f0d27a', '#c89a48'), (72, 11, '#c84a52', '#8c2c40')]
    if seed:
        cloth = [(11, 11, '#74985a', '#4a6e42'), (26, 19, '#f4eee2', '#cfc6dc'), (49, 12, '#e09ab0', '#b0607e'), (65, 18, '#dcecf6', '#9cbade')]
    for f in range(n):
        p = Pad(92, 42)
        for x in (2, 88):
            p.box(x - 1, 2, x + 3, 42, LINE)
            p.box(x, 3, x + 2, 41, WOOD[3])
            p.box(x, 3, x + 1, 41, WOOD[4])
        sag = lambda x: 6 + 4 * (1 - ((x - 45) / 43) ** 2)
        for x in range(4, 88):
            p.dot(x, sag(x), '#e8dcc0')
        for i, (x0, w, c, d) in enumerate(cloth):
            high = (20, 16, 21, 15)[i]
            for k in range(w):
                x, a = x0 + k, f / n * math.tau
                lift = math.sin(a - k * 0.5 - i * 1.7)
                foot = high + round(lift * 1.3)
                for y in range(foot + 1):
                    u = y / high
                    sway = round(math.sin(a - i * 1.7 - 0.6) * 2 * u * u)
                    fold = math.sin(k * 0.9 - a + u * 2) > 0.35
                    p.dot(x + sway, sag(x) + 1 + y, LINE if y == foot or k in (0, w - 1) else d if fold else c)
        got.append(p.im)
    return got


def bunting(n=6, wide=142, high=62):
    """A string of flags between two poles that stand on the ground."""
    got = []
    cols = [('#d0524a', '#8c2c40'), ('#f2c84e', '#c08a34'), ('#5f86c8', '#3e5890'), ('#7aae4a', '#4c7a3a'), ('#f0ece2', '#c0b8d0')]
    for f in range(n):
        p = Pad(wide, high)
        for x in (3, wide - 6):
            p.box(x - 1, 3, x + 4, high, LINE)
            for y in range(4, high - 1):                                         # striped like a sugar stick
                p.box(x, y, x + 3, y + 1, '#d0524a' if (y // 5) % 2 else '#f6ecd8')
                p.dot(x + 2, y, '#8c2c40' if (y // 5) % 2 else '#cdbdc4')
            p.box(x - 1, 0, x + 4, 4, LINE)
            p.box(x, 0, x + 3, 3, '#f2c84e')
            p.dot(x, 0, '#fff2b0')
            p.box(x - 2, high - 3, x + 5, high, LINE)
        a, b = 6, wide - 7
        sag = lambda x: 6 + 11 * (1 - (2 * (x - a) / (b - a) - 1) ** 2)
        for x in range(a, b + 1):
            p.dot(x, sag(x), '#5a4048')
        for i, x0 in enumerate(range(a + 4, b - 9, 12)):
            c, d = cols[i % 5]
            lean = round(math.sin(f / n * math.tau - i * 0.8))
            for y in range(9):
                half = (9 - y) / 2
                for x in range(9):
                    if abs(x - 4) <= half:
                        edge = abs(x - 4) > half - 1 or y == 8
                        p.dot(x0 + x + lean * y / 8, sag(x0 + 4) + 1 + y, LINE if edge and y else d if x > 4 else c)
        got.append(p.im)
    return got


def sparks(n=10):
    """Over an anvil."""
    got = []
    for f in range(n):
        p = Pad(34, 30)
        for i in range(12):
            t = f / 6 - (i % 3) * 0.06
            if not 0 <= t < 1:
                continue
            a = -math.pi * (0.12 + 0.76 * ((i * 0.618) % 1))
            v = 13 + i % 4 * 4
            p.dot(17 + math.cos(a) * v * t, 26 + math.sin(a) * v * t * 1.5 + 22 * t * t, ['#fff6cf', '#ffd268', '#ff9a3c', '#e05a2c'][min(3, int(t * 4))])
        if f < 2:
            p.disc(17, 26, 4 - f, 3 - f, '#fff6cf')
        got.append(p.im)
    return got


def pinwheel(ramp=('#96203a', '#cc3a4a', '#ec6e66'), other=('#c4ac94', '#f8ecd2', '#fffaee'), n=8):
    """A toy: four folded sails of two colours, turning in the wind."""
    got = []
    for f in range(n):
        p = Pad(17, 17)
        for y in range(17):
            for x in range(17):
                u, v = x - 8, y - 8
                r, a = math.hypot(u, v), (math.atan2(v, u) - math.pi * f / n) % math.tau
                i, q = int(a / (math.pi / 2)) % 4, (a / (math.pi / 2)) % 1
                if r < 7.6 * (1 - 0.62 * q) and r > 0.8:
                    c = ramp if i % 2 else other
                    p.dot(x, y, c[2 if q < 0.22 else 1 if q < 0.62 else 0])
        a = np.array(p.im)
        on = a[..., 3] > 0
        near = np.zeros_like(on)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            near |= np.roll(on, (dy, dx), (0, 1))
        a[near & ~on] = (*rgb(LINE), 255)
        p.im = Image.fromarray(a, 'RGBA').copy()
        p.box(7, 7, 10, 10, LINE)
        p.box(7, 7, 9, 9, '#f0c452')
        got.append(p.im)
    return got


def glint(n=18):
    """Light that catches a cut stone now and then: a star of four rays, for a moment."""
    got = []
    for f in range(n):
        p = Pad(13, 13)
        r = (1, 3, 5, 6, 4, 2)[f] if f < 6 else 0
        for i in range(-r, r + 1):
            c = '#ffffff' if abs(i) < r * 0.6 else '#c4f6ff'
            p.dot(6 + i, 6, c)
            p.dot(6, 6 + i, c)
        if r > 3:
            for dy, dx in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                p.dot(6 + dx, 6 + dy, '#e4fbff')
        got.append(p.im)
    return got


DOVE = {'o': '#4a4460', 'w': '#f4f2fa', 'g': '#c4c2dc', 'd': '#8e8cb4', 'b': '#e8a04a', 'e': '#2b2230'}
DOVES = [
    ['............', '.......ooo..', '......owwwo.', '......owewbb', '..oo.ogwwo..', '.oddogwwwo..', 'odddggwwwo..', '.oddgggwo...', '..oooooo....', '....b.b.....'],
    ['............', '............', '............', '..oo.ooo....', '.oddogwwoo..', 'odddggwwwwo.', '.oddgggwwewo', '..ooooooowwb', '....b.b..obb', '............'],
    ['............', '............', '............', '..oo.ooo....', '.oddogwwo...', 'odddggwwwo..', '.oddgggwwwo.', '..oooooowewo', '....b.b.owwb', '.........oob'],
    ['.oo.........', 'oggoo.......', 'oddggo.ooo..', '.oddggowwwo.', '..odggwwewbb', '.oogwwwwwo..', 'odwwwwwoo...', '.ooooooo....', '............', '............'],
    ['............', '............', '.......ooo..', '...oooowwwo.', '.ooggggwewbb', 'odwwwggwwo..', '.oowwdgoo...', '...oddo.....', '...oddo.....', '....oo......'],
]
DUCK = {'o': '#33222e', 'g': '#3f8a5a', 'l': '#78c07a', 'w': '#f0ece2', 'b': '#a4764a', 'd': '#6e4a34', 'y': '#f0b03c', 'e': '#1c1620', 'f': '#e6f8fc', 'c': '#d8b484'}
DUCKS = [
    ['.........ooo..', '........oglgo.', '........oggeyy', '.o......owwoy.', 'odoooooobbo...', 'odbbccbbbbbo..', '.odbbbcbbbbo..', '..oddddddoo...', 'ff.ffffff.fff.'],
    ['..............', '.........ooo..', '........oglgo.', '.o......oggeyy', 'odoooooowwoy..', 'odbbccbbbbbo..', '.odbbbcbbbbo..', '.fodddddddoff.', '..ffff.ffff...'],
]
CAT = [
    ['..o...o.....', '.obo.obo....', '.obbbbbo....', '.oebbbeo....', '.obbpbbo..oo', '..owwwo..obo', '.obbbbbo.obo', '.obwwbbboobo', '.obwwbdbbbo.', '.obwobddbo..', '.owwoowwoo..'],
    ['..o...o.....', '.obo.obo....', '.obbbbbo....', '.oebbbeo....', '.obbpbbo....', '..owwwo..oo.', '.obbbbbo.obo', '.obwwbbboobo', '.obwwbdbbbbo', '.obwobddboo.', '.owwoowwo...'],
    ['..o...o.....', '.obo.obo....', '.obbbbbo....', '.oddbddo....', '.obbpbbo....', '..owwwo.....', '.obbbbbo....', '.obwwbbbo...', '.obwwbdbboo.', '.obwobddbbbo', '.owwoowwoooo'],
]
CATS = {'cat-red': {'b': '#d88a4a', 'd': '#a85a30', 'w': '#f8ecd8'}, 'cat-dark': {'b': '#5c5470', 'd': '#3a3450', 'w': '#f0ece8'}, 'cat-white': {'b': '#f2eee8', 'd': '#c8bccc', 'w': '#ffffff'}}
FLY = [['r.r', 'rkr', 'r.r'], ['.r.', '.k.', '.r.']]
SAYS = {
    'note': ['.......', '...kkk.', '...k.k.', '...k.k.', '.kkk.k.', '.kkkkk.', '...kkk.'], 'heart': ['.......', '.rr.rr.', 'rrrrrrr', 'rrrrrrr', '.rrrrr.', '..rrr..', '...r...'],
    'dots': ['.......', '.......', '.......', 'k..k..k', 'k..k..k', '.......', '.......'], 'laugh': ['.......', 'kk...kk', '.......', 'kkkkkkk', 'krrrrrk', '.krrrk.', '..kkk..'],
    'zzz': ['.......', 'kkkk...', '..k....', '.k..kkk', 'kkkk.k.', '....kkk', '.......'],
    'bread': ['.......', '..yyy..', '.ykyky.', 'yyyyyyy', 'yyyyyyy', '.ddddd.', '.......'], 'sun': ['...y...', '.y.y.y.', '..yyy..', 'yyyyyyy', '..yyy..', '.y.y.y.', '...y...'],
}


def bubbles():
    """What a person has in mind, over his head: a small paper bubble. (kinds: says-note, says-heart ...)"""
    got = {}
    for n, g in SAYS.items():
        p = Pad(15, 16)
        p.box(1, 0, 14, 13, LINE)
        p.box(0, 1, 15, 12, LINE)
        p.box(1, 1, 14, 12, '#fff8e8')
        p.box(1, 11, 14, 12, '#dccbd0')
        for x, y, c in ((5, 12, '#fff8e8'), (6, 12, '#fff8e8'), (4, 12, LINE), (7, 12, LINE), (5, 13, '#fff8e8'), (4, 13, LINE), (6, 13, LINE), (5, 14, LINE)):
            p.dot(x, y, c)
        p.im.alpha_composite(grid(g, {'k': '#4a3040', 'r': '#d8485a', 'y': '#e8a43a', 'd': '#9a6030'}), (4, 2))
        got['says-' + n] = [p.im]
    return got


def beasts():
    """Out of the farm pack: each a row of steps and a row of standing, facing right (the left is its mirror)."""
    got = {}
    chick, sheep = (vendor('farm-animals', 'PNG', 'Without_shadow', n + '_animation_without_shadow.png') for n in ('Chick', 'Sheep'))
    row = lambda im, y, s, n: [im.crop((i * s, y * s, i * s + s, y * s + s)) for i in range(n)]
    for k, im, s in (('chick', chick, 16), ('sheep', sheep, 32)):
        got[k + '-walk'], got[k] = row(im, 3, s, 6), row(im, 7, s, 4)
    react = json.load(open(out('sprites', 'overworld', 'react.json')))['rooster']
    bird = Image.open(out('sprites', 'overworld', 'rooster.png')).convert('RGBA')
    n, r = bird.width // 32, react['dirs'].index('right')
    hen = ramped(bird, ['#7a4a34', '#b07a50', '#d8ac7c', '#f0d8b0', '#fff4e0'], lambda h, s, l: (s < 0.35) | (h > 20) & (h < 200))
    for k, im in (('rooster', bird), ('hen', hen)):
        got[k], got[k + '-walk'] = (row(im, react[a] + r, 32, n) for a in ('idle', 'walk'))
        a = np.array(got[k + '-walk'][0]).astype(int)                             # (its comb is over its beak: with the rows named the wrong way round they all walked backward)
        red = (a[..., 3] > 0) & (a[..., 0] > 170) & (a[..., 1] < 80)
        assert np.nonzero(red)[1].mean() > np.nonzero(a[..., 3])[1].mean() + 2, f'the {k} looks to the left'
    return {k: [f for f in v if f.getbbox()] for k, v in got.items()}


def flags():
    im = vendor('guild-hall', 'PNG', 'Flags_animation.png')
    cells = [im.crop((0, y * 48, 48, y * 48 + 48)) for y in range(im.height // 48)]
    x0, y0, x1, y1 = [f([c.getbbox()[i] for c in cells]) for i, f in enumerate((min, min, max, max))]
    got = []
    for c in cells:                                                              # on a rod with two hooks that go into the wall
        c = c.crop((x0, y0, x1, y1))
        p = Pad(c.width + 8, c.height + 6)
        for x in (3, c.width + 3):
            p.box(x, 0, x + 2, 4, LINE)
        p.box(0, 2, c.width + 8, 6, LINE)
        p.box(1, 3, c.width + 7, 4, WOOD[4])
        p.box(1, 4, c.width + 7, 5, WOOD[2])
        p.im.alpha_composite(c, (4, 6))
        got.append(p.im)
    return got


CASTS = {'fountain': 'round', 'fountain-shell': 'round', 'washing': 'flat', 'washing-2': 'flat', 'bunting': 'flat', 'banner-night': 'flat', 'banner-paw': 'flat'}


@functools.lru_cache(None)
def still(kind):
    """One drawing of it, its foot, and what body it has: for its shadow."""
    from maps import campkit, goods, mosskit, seagoods
    im = {'fountain': goods.fountain, 'washing': washing, 'washing-2': lambda n: washing(n, 1), 'bunting': bunting, 'banner-night': campkit.banner, 'banner-paw': mosskit.banner, 'fountain-shell': lambda n: [seagoods.shell_fountain()]}[kind](1)[0]
    if kind == 'fountain':                                                       # (its water throws none)
        a = np.array(im)
        a[:20] = 0
        im = Image.fromarray(a, 'RGBA').copy()
    return im, (im.width // 2, im.getbbox()[3]), CASTS[kind]


def build():
    """The sheet."""
    from maps import campkit, goods, mosskit, seagoods, shore
    kinds = {'smoke': (smoke(), 110), 'wheel': (wheel(), 90), 'sails': (sails(), 110), 'fountain': (goods.fountain(), 100), 'washing': (washing(), 120), 'washing-2': (washing(seed=1), 120), 'bunting': (bunting(), 130), 'pinwheel': (pinwheel(), 70), 'glint': (glint(), 90), 'flag': (flags(), 120), 'sparks': (sparks(), 90),
             'dove': ([grid(g, DOVE) for g in DOVES[:3]], 220), 'dove-fly': ([grid(g, DOVE) for g in DOVES[3:]], 80), 'duck': ([grid(g, DUCK) for g in DUCKS], 480),
             'butterfly-blue': ([grid(g, {'r': '#9cc4ff', 'k': '#2b2230'}) for g in FLY], 110), 'butterfly-gold': ([grid(g, {'r': '#ffd268', 'k': '#2b2230'}) for g in FLY], 110),
             **{k: ([grid(CAT[i], {'o': '#33222e', 'e': '#7ac06a', 'p': '#e08a8a', **c}) for i in (0, 0, 0, 1, 0, 1, 2, 2)], 340) for k, c in CATS.items()},
             **{k: (v, 110 if k.endswith('walk') else 190) for k, v in beasts().items()}, **{k: (v, 1000) for k, v in bubbles().items()},
             **{k: (f(), ms) for k, (f, ms) in {**campkit.SHEETS, **mosskit.SHEETS, **seagoods.SHEETS, **shore.SHEETS, 'gloomfire': (goods.fire, 90), 'campfire': (lambda: goods.fire(8, True), 90)}.items()}}
    from maps.kit import slim
    for k in kinds:                                                              # (what hangs between poles, and every pole, stops nobody: kit.slim)
        if k.startswith(('washing', 'bunting', 'pinwheel', 'kite', 'flag', 'banner')):
            kinds[k] = [slim(f) for f in kinds[k][0]], kinds[k][1]
        elif k in ('fountain', 'fountain-shell', 'wheel', 'sails', 'jibs'):                                # (and round what does stop one a dark line of its own colour, no black one)
            kinds[k] = [slim(f, True) for f in kinds[k][0]], kinds[k][1]
    wide, x, y, row, at = 1024, 0, 0, 0, {}
    for k in sorted(kinds, key=lambda k: -kinds[k][0][0].height):
        fr, ms = kinds[k]
        w, h = fr[0].size
        per = min(len(fr), wide // w)                                            # a kind that is longer than the sheet is wide goes on below
        if x + per * w > wide:
            x, y, row = 0, y + row + 1, 0
        at[k] = {'at': [x, y], 'size': [w, h], 'frames': len(fr), 'ms': ms, 'foot': [w // 2, max(f.getbbox()[3] for f in fr if f.getbbox())]}
        assert per == len(fr), k
        x += per * w + 1
        row = max(row, h)
    at['smoke']['foot'] = [8, 56]
    at['sails']['foot'] = [60, 60]                                                # (its hub)
    at['jibs']['foot'] = [52, 52]
    at['wade']['foot'] = [15, 7]
    at['wheel']['foot'] = [42, 42 + WHEEL - WHEEL_OFF]                            # (the foot of the wall that it hangs at)
    sheet = Image.new('RGBA', (wide, y + row))
    for k, q in at.items():
        for i, f in enumerate(kinds[k][0]):
            sheet.paste(f, (q['at'][0] + i * q['size'][0], q['at'][1]))
    sheet.save(out('sprites', 'overworld', 'life.png'), optimize=True)
    with open(out('sprites', 'overworld', 'life.json'), 'w') as f:
        json.dump(at, f, separators=(',', ':'))
    print(f'  life: {len(at)} kinds on {sheet.size}')


# ---- what stands about in a town

ICON = {'mug': ['.wwwww...', '.yyyyykk.', '.yyyyy.k.', '.yyyyykk.', '.ddddd...'],
        'book': ['.bbb.bbb.', '.www.www.', '.www.www.', '.www.www.', '.bbbbbbb.'],
        'letter': ['wwwwwwwww', 'wkwwwwwkw', 'wwkwwwkww', 'wwwkrkwww', 'wwwwwwwww']}
INK = {'y': '#e8b04b', 'd': '#9a6030', 'k': '#4a3040', 'w': '#fff6e4', 'g': '#4d607e', 'r': '#d0524a', 'l': '#4c7a3a', 'b': '#46609a'}


def sign(icon):
    p = Pad(19, 22)
    p.box(0, 0, 19, 3, LINE)
    p.box(0, 1, 18, 2, WOOD[3])
    p.box(4, 3, 5, 6, LINE)
    p.box(14, 3, 15, 6, LINE)
    p.box(1, 6, 18, 19, LINE)
    p.box(2, 7, 17, 18, '#f0dcae')
    p.box(2, 16, 17, 18, '#cfa870')
    p.im.alpha_composite(grid(ICON[icon], INK), (5, 9))
    return p.im


HAY = ['#7a4e24', '#a8742c', '#c99538', '#e0b44e', '#f0cf6c', '#fae59a']


makers(globals())
