"""What moves in a town, on one sheet for all maps: overworld/life.png, and life.json {kind: {at, size, frames, ms, foot}}. Smoke, the mill's wheel, a fountain,
washing on the line, bunting, flags, sparks; doves, ducks, cats, hens, chicks, sheep; the little signs over people's heads. Also what a town stands about with
(signs, benches, a notice board), as pictures for the plans. All in whole, hard pixels."""
import functools
import json
import math

import numpy as np
from PIL import Image

from maps.kit import makers, out, ramped, rgb, trim, vendor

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


def wheel(n=6):
    """The mill's wheel, seen from its side: eight spokes, sixteen paddles, wet below."""
    got = []
    for f in range(n):
        p, cx, cy = Pad(74, 76), 36.5, 36.5
        turn = f / n * math.tau / 16
        for i in range(16):
            a = turn + i * math.tau / 16
            x, y = math.cos(a), math.sin(a)
            p.line(cx + x * 27, cy + y * 27, cx + x * 35, cy + y * 35, WOOD[0], 4)
            p.line(cx + x * 27, cy + y * 27, cx + x * 34, cy + y * 34, WOOD[4] if y < -0.3 else WOOD[3] if y < 0.5 else WOOD[2], 2)
        for y in range(76):
            for x in range(74):
                d = math.hypot(x - cx, y - cy)
                if 24.5 <= d <= 31.5:
                    p.dot(x, y, WOOD[0] if d < 25.5 or d > 30.5 else WOOD[4] if d > 29 and y < cy - 8 else WOOD[3] if y < cy + 10 else WOOD[2])
        for i in range(8):
            a = turn + i * math.tau / 8
            x, y = math.cos(a), math.sin(a)
            p.line(cx + x * 5, cy + y * 5, cx + x * 25, cy + y * 25, WOOD[0], 4)
            p.line(cx + x * 5, cy + y * 5, cx + x * 25, cy + y * 25, WOOD[3] if y < 0.3 else WOOD[2], 2)
        p.disc(cx, cy, 6, 6, WOOD[0])
        p.disc(cx, cy, 4.6, 4.6, '#6f87a8')
        p.disc(cx - 1, cy - 1, 2, 2, '#b9cbe0')
        for i in range(34):                                                      # the water that it stands in and throws up
            q = (i * 0.618 + f / n) % 1
            p.dot(8 + (i * 37) % 58, 70 - math.sin(q * math.pi) * (4 + i % 7), ['#e6f8fc', '#8cc8ea', '#58a4d6'][i % 3])
        for x in range(4, 70):
            y = 70 + (1 if math.sin(x * 0.5 + f * math.tau / n) > 0 else 0)
            for k in range(y, 76):
                p.dot(x, k, '#e6f8fc' if k == y else '#58a4d6' if k < y + 3 else '#3f8ac8')
        got.append(p.im)
    return got


STONE = ['#1e2132', '#4d607e', '#7d95b2', '#a9bed4', '#d2dfec']


def fountain(n=8):
    got = []
    for f in range(n):
        p = Pad(78, 66)
        p.disc(38.5, 48, 38, 17, STONE[0])
        p.disc(38.5, 49, 37, 15.5, STONE[1])
        p.disc(38.5, 45, 37, 15.5, STONE[2])
        p.disc(38.5, 44, 36, 14.6, STONE[3])
        p.disc(38.5, 45, 32, 12, STONE[0])
        p.disc(38.5, 45.5, 31, 11.2, '#3f8ac8')
        p.disc(38.5, 47, 24, 7.5, '#58a4d6')
        for k in range(2):                                                       # rings that run out
            r = 8 + ((f / n + k / 2) % 1) * 22
            for i in range(80):
                a = i / 80 * math.tau
                if (i + k * 3) % 5:
                    p.dot(38.5 + math.cos(a) * r, 46 + math.sin(a) * r * 0.36, '#8cc8ea')
        for x in range(32, 46):                                                  # the pillar and its bowl
            c = STONE[0] if x in (32, 45) else STONE[4] if x < 35 else STONE[3] if x < 39 else STONE[2] if x < 42 else STONE[1]
            for y in range(26, 47):
                p.dot(x, y, c)
        p.disc(38.5, 24, 16, 6, STONE[0])
        p.disc(38.5, 23, 15, 5, STONE[3])
        p.disc(38.5, 22.6, 12.5, 3.4, '#8cc8ea')
        for i in range(9):                                                       # what leaps up and falls: eight streams, each a row of drops
            a = i / 8 * math.tau
            for k in range(7):
                t = ((f / n) + k) / 7
                if i == 8:
                    p.dot(38 + (k % 2), 22 - 14 * math.sin(t * math.pi), '#ffffff' if k % 2 else '#e6f8fc')
                    continue
                r, h = 6 + t * 20, 10 * math.sin(min(1, t * 1.4) * math.pi) if t < 0.72 else 0
                y = 21 + t * t * 26 - h + math.sin(a) * r * 0.36
                p.dot(38.5 + math.cos(a) * r, y, '#ffffff' if (k + i) % 3 == 0 else '#d6eef8')
                p.dot(38.5 + math.cos(a) * r, y + 1, '#a8d8f0')
        got.append(p.im)
    return got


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


CASTS = {'fountain': 'round', 'washing': 'flat', 'washing-2': 'flat', 'bunting': 'flat'}


@functools.lru_cache(None)
def still(kind):
    """One drawing of it, its foot, and what body it has: for its shadow."""
    im = {'fountain': fountain, 'washing': washing, 'washing-2': lambda n: washing(n, 1), 'bunting': bunting}[kind](1)[0]
    if kind == 'fountain':                                                       # (its water throws none)
        a = np.array(im)
        a[:17] = 0
        im = Image.fromarray(a, 'RGBA').copy()
    return im, (im.width // 2, im.getbbox()[3]), CASTS[kind]


def build():
    """The sheet."""
    from maps import campkit
    kinds = {'smoke': (smoke(), 110), 'wheel': (wheel(), 90), 'fountain': (fountain(), 100), 'washing': (washing(), 120), 'washing-2': (washing(seed=1), 120), 'bunting': (bunting(), 130), 'flag': (flags(), 120), 'sparks': (sparks(), 90),
             'dove': ([grid(g, DOVE) for g in DOVES[:3]], 220), 'dove-fly': ([grid(g, DOVE) for g in DOVES[3:]], 80), 'duck': ([grid(g, DUCK) for g in DUCKS], 480),
             'butterfly-blue': ([grid(g, {'r': '#9cc4ff', 'k': '#2b2230'}) for g in FLY], 110), 'butterfly-gold': ([grid(g, {'r': '#ffd268', 'k': '#2b2230'}) for g in FLY], 110),
             **{k: ([grid(CAT[i], {'o': '#33222e', 'e': '#7ac06a', 'p': '#e08a8a', **c}) for i in (0, 0, 0, 1, 0, 1, 2, 2)], 340) for k, c in CATS.items()},
             **{k: (v, 110 if k.endswith('walk') else 190) for k, v in beasts().items()}, **{k: (v, 1000) for k, v in bubbles().items()},
             **{k: (f(), ms) for k, (f, ms) in campkit.SHEETS.items()}}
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
    sheet = Image.new('RGBA', (wide, y + row))
    for k, q in at.items():
        for i, f in enumerate(kinds[k][0]):
            sheet.paste(f, (q['at'][0] + i * q['size'][0], q['at'][1]))
    sheet.save(out('sprites', 'overworld', 'life.png'), optimize=True)
    with open(out('sprites', 'overworld', 'life.json'), 'w') as f:
        json.dump(at, f, separators=(',', ':'))
    print(f'  life: {len(at)} kinds on {sheet.size}')


# ---- what stands about in a town

ICON = {
    'bread': ['..yyyyy..', '.ykyykyy.', 'yyyyyyyyy', 'yyyyyyyyy', '.ddddddd.'], 'mug': ['.wwwww...', '.yyyyykk.', '.yyyyy.k.', '.yyyyykk.', '.ddddd...'],
    'anvil': ['ggggggggg', '.ggggggg.', '...ggg...', '..ggggg..', '.ggggggg.'], 'flower': ['...r.r...', '..rryrr..', '...rrr...', '....l....', '..lllll..'],
    'book': ['.bbb.bbb.', '.www.www.', '.www.www.', '.www.www.', '.bbbbbbb.'], 'needle': ['.......w.', 'rrrr..w..', 'rrrr.w...', 'rrrrw....', 'rrrw.....'],
    'letter': ['wwwwwwwww', 'wkwwwwwkw', 'wwkwwwkww', 'wwwkrkwww', 'wwwwwwwww'], 'paw': ['.k.k.k...', '.k.k.k...', '..kkk....', '.kkkkk...', '..k.k....'],
}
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


def bench():
    p = Pad(34, 17)
    p.box(0, 0, 34, 6, LINE)
    p.box(1, 1, 33, 3, WOOD[4])
    p.box(1, 3, 33, 5, WOOD[2])
    p.box(0, 8, 34, 14, LINE)
    p.box(1, 9, 33, 11, WOOD[4])
    p.box(1, 11, 33, 13, WOOD[3])
    for x in (3, 28):
        p.box(x, 5, x + 3, 9, LINE)
        p.box(x, 13, x + 3, 17, LINE)
    return p.im


def table():
    p = Pad(40, 28)
    p.disc(19.5, 11, 19, 10.5, LINE)
    p.disc(19.5, 11, 18, 9.5, WOOD[2])
    p.disc(19.5, 9.5, 18, 8.5, WOOD[4])
    p.disc(19.5, 10, 15, 6.5, WOOD[3])
    p.box(17, 20, 23, 28, LINE)
    p.box(18, 20, 21, 27, WOOD[2])
    for x, y in ((11, 5), (25, 8)):
        p.im.alpha_composite(grid(['.www..', 'oyyyo.', 'oyyyoo', 'oyyyo.', '.ooo..'], {'w': '#fff6e4', 'y': '#e8b04b', 'o': LINE}), (x, y))
    p.im.alpha_composite(grid(['.yyyy.', 'yydydy', 'dddddd'], INK), (16, 12))
    return p.im


def board():
    """The notice board on the square."""
    p = Pad(46, 40)
    for x in (4, 39):
        p.box(x - 1, 6, x + 4, 40, LINE)
        p.box(x, 7, x + 3, 39, WOOD[3])
    p.box(0, 0, 46, 5, LINE)
    p.box(1, 1, 45, 4, '#a8383c')
    p.box(1, 1, 45, 2, '#e88a6a')
    p.box(1, 6, 45, 28, LINE)
    p.box(2, 7, 44, 27, WOOD[2])
    for x, y, w, h, c in ((5, 9, 10, 12, '#fff6e4'), (17, 10, 12, 8, '#f0dcae'), (31, 9, 9, 13, '#fff6e4'), (18, 20, 9, 6, '#dcecf6')):
        p.box(x, y, x + w, y + h, c)
        for k in range(y + 3, y + h - 1, 2):
            p.box(x + 2, k, x + w - 2, k + 1, '#a08a90')
        p.dot(x + w // 2, y + 1, '#d0524a')
    return p.im


def hive():
    p = Pad(20, 24)
    p.box(1, 18, 19, 24, LINE)
    p.box(2, 19, 18, 21, WOOD[3])
    for y in range(1, 19):
        half = 8.5 * math.sqrt(max(0, 1 - ((19 - y) / 19) ** 2)) + 0.5
        for x in range(int(10 - half), int(10 + half)):
            edge = x in (int(10 - half), int(10 + half) - 1) or y == 1
            p.dot(x, y, LINE if edge else '#b8842e' if y % 4 == 0 else '#f0d27a' if x < 9 else '#dcae4c')
    p.box(8, 13, 12, 17, LINE)
    return p.im


def flowerbox(seed=0):
    cols = [('#d0524a', '#ffb0a0'), ('#f2c84e', '#fff0b0'), ('#e09ac0', '#ffe0ee')][seed % 3]
    p = Pad(26, 14)
    p.box(0, 7, 26, 14, LINE)
    p.box(1, 8, 25, 10, WOOD[4])
    p.box(1, 10, 25, 13, WOOD[2])
    for i in range(24):
        p.dot(1 + i, 6 - (i * 7 % 3), '#4c7a3a')
        p.dot(1 + i, 6, '#74985a')
    for i in range(7):
        x, y = 2 + i * 3 + i % 2, 3 + (i * 5) % 3
        p.box(x, y - 1, x + 2, y + 1, cols[0])
        p.dot(x, y - 1, cols[1])
    return p.im


HAY = ['#7a4e24', '#a8742c', '#c99538', '#e0b44e', '#f0cf6c', '#fae59a']


def hay(seed=0, wide=36):
    """A bale of straw: its top in the light, strands along it, two cords that cut into it, and loose ends."""
    r = np.random.default_rng(900 + seed)
    p, high, top = Pad(wide + 8, 30), 25, 8
    cords = (4 + round(wide * 0.26) + seed % 2, 4 + round(wide * 0.70) - seed % 3 // 2)
    for y in range(high):
        x, end = 0, 0
        while x < wide:                                                              # each row is laid in strands
            tone, end = int(r.choice([-1, 0, 0, 0, 1])), x + int(r.integers(3, 10))
            while x < min(end, wide):
                u, v = x + 4, y + 2
                dent = any(abs(u - c) <= 1 for c in cords)
                edge = min(x, wide - 1 - x)
                x += 1
                if edge == 0 and (y < 2 or y > high - 2) or edge == 1 and y == 0 or dent and y == 0:
                    continue
                if y < top:
                    k = 4 + (tone > 0 or y == 1) - (tone < 0)
                else:
                    k = 3 + (tone if tone < 0 or y < top + 9 else 0) - (y > top + 10) - (y == high - 1) + (y == top) * 2
                k -= (x > wide - 3) + (u - 1 in cords)
                p.dot(u, v, HAY[max(0, min(5, k))])
        for c in cords:
            if y:
                p.dot(c, y + 2, '#8c4a30' if y >= top else '#b06a40')
    for k in range(5):                                                               # what has come loose
        u, v = int(r.integers(5, wide)), int(r.choice([2, high + 1]))
        p.line(u, v, u + int(r.choice([-3, 3])), v + (-1 if v == 2 else 1), HAY[3 if k % 2 else 4])
    a = np.pad(np.array(p.im), ((1, 1), (1, 1), (0, 0)))
    s = a[..., 3] > 0
    near = np.roll(s, 1, 0) | np.roll(s, -1, 0) | np.roll(s, 1, 1) | np.roll(s, -1, 1)
    a[near & ~s] = (*rgb('#43281f'), 255)
    return trim(Image.fromarray(a, 'RGBA').copy())


makers(globals())
