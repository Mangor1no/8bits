"""What there is besides the Sentinel in its fight. From art/src:

    python3 -m handdrawn.thornwall.things [sheet ...]      writes art/sprites/enemies/thornwall-<sheet>.png

    ground    the old road to Sylvanreach, 240 x 304, twice, one below the other: overgrown, with the rot creeping out from under the wall; and when that has burned away. Behind it, where the wall stands,
              lies the silver forest: one sees it through the gap, and all of it when the wall walks
    wall      the wall, 240 x 92, one below the other: whole; every section of it rotten; after one blow; after two; open; the gap it tore itself out of (all of them have that); in flower;
              4 it falls to pieces
    cane      what it throws and pulls at, link by link, twelve ways each (15 degrees), 15 x 15: three rows of its line (thick, middle, thin), three rows of the cane itself, three when it is pulled tight
              (red), and two rows of thorns, twenty-four ways
    foot      where a cane has come down and taken root, rotten: 2 it comes down, 2 it holds, 2 it is pulled at, 3 it is cut
    hook      the hooked end of a cane, sixteen ways: 1
    knot      of the net: 2 it holds, 2 it is pulled at, 3 it is cut
    hole      where a cane goes into the ground and comes out again: 2
    bit       splinters and earth: 3 rows of 4
    dust      earth thrown up: 5
    guard     the elf on the wall: 2 he stands there, 2 he holds on, 2 he draws his bow, 1 he has let go, 2 he lowers it and bows his head, 1 he leaps
    arrow     silver: 1 it flies, 3 it sticks there and glints
    petal     white: 4
    bird      the nightingale, two rows (to the right, to the left): 4 it flies, 4 it sings
    word      the letters of what is said, two rows: its own, embers with a dark line round them; and the forest's, silver
"""
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor

from PIL import Image

from builders.common import out
from handdrawn.blackknight.things import LETTERS
from lib.pen import Canvas, Part, compose, curve, flat, ribbon
from lib.plate import Frame, unit

from .drawing import LEAST, TAU, Eye, ball, cord, hose, loft, rod, rotten, thorn, tone
from .palette import DARK, PAL
from .skeleton import clamp, near
from .views import VIEWS

RIM = 14                                            # px of canvas round a cell, so that the pen has room at its edges
WIDE, HIGH = 240, 304                               # the arena
FOOT = 88                                           # the row where the wall stands
FRONT = VIEWS['down']
GAP = 84, 156                                       # from here to there it tore itself out of the wall,
SECTIONS = (0, 42), (42, 84), (156, 198), (198, 240)  # and what is left of it
TALL = 92, 84                                       # a picture of the wall: how high it is, and the row its foot is on
MORE = {'0': (16, 22, 42), '7': (27, 39, 66), '8': (42, 62, 95), '9': (64, 95, 127), '!': (98, 137, 163), '@': (148, 186, 202), '$': (208, 234, 238),                                   # the silver forest
        'L': (20, 38, 42), 'M': (28, 52, 52), 'N': (38, 68, 61), 'O': (50, 87, 71), 'P': (70, 110, 84), 'Q': (104, 143, 101),                                                               # grass, at night
        'R': (40, 33, 47), 'S': (56, 47, 61), 'T': (74, 63, 75), 'U': (96, 84, 93), 'V': (124, 112, 117), 'W': (154, 144, 143),                                                             # the old road
        'X': (72, 18, 30), 'Y': (142, 34, 38), 'Z': (214, 62, 48), '%': (255, 132, 84)}                                                                                                      # pulled tight
INK = {**PAL, **MORE}
DIM = {**DARK, '$': '@', '@': '!', '!': '9', '9': '8', '8': '7', '7': '0', '0': 'o', 'Q': 'O', 'P': 'N', 'O': 'M', 'N': 'L', 'M': 'o', 'L': 'o', 'W': 'U', 'V': 'T', 'U': 'S', 'T': 'R', 'S': 'o', 'R': 'o',
       '%': 'Y', 'Z': 'X', 'Y': 'o', 'X': 'o'}
RED = dict(zip('abcdef', 'XXYZ%%'))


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


# ---- the old road
def middle(y):
    return 120 + 8 * math.sin((y - FOOT) / 52) * clamp((y - FOOT) / 60, 0, 1)


def side(x, y):
    """How far beyond the edge of the road that is; less than 0 on it."""
    return abs(x + .5 - middle(y)) - 33 - 3.4 * math.sin(y / 19 + (1 if x > 120 else 3)) - 5 * (cloud(x, y, 9, 3) - .5)


def slabs():
    """Its flagstones: the middle of each, row by row, no two alike. Some have sunk, some are gone."""
    res = []
    for j in range(-1, 24):
        y = FOOT + 5 + j * 11
        n = 6
        for i in range(-1, n + 1):
            x = middle(y) + (i - (n - 1) / 2) * 13.4 + (6.4 if j % 2 else 0) + 5 * (mess(i + 9, j + 9, 1) - .5)
            res.append((x, y + 5 * (mess(i + 9, j + 9, 2) - .5), mess(i + 9, j + 9, 4)))
    return res


SLABS = slabs()


def paved(x, y):
    """The tone of the road there."""
    d = sorted((math.hypot(x + .5 - a, (y + .5 - b) * 1.18), k, a, b, q) for k, (a, b, q) in enumerate(SLABS) if abs(a - x) < 22 and abs(b - y) < 20)
    if len(d) < 2:
        return 'S'
    (r, k, a, b, q), r2 = d[0], d[1][0]
    edge = r2 - r
    if q > .84 or edge < 1.9 + 1.1 * cloud(x, y, 5, 8):                                     # one of them is gone, or it is a joint
        return 'NMSSR'[int(5 * cloud(x, y, 6, 12) * .999)] if q > .84 else ('M' if cloud(x, y, 8, 2) > .56 else 'R')
    base = 1 + (q > .3) + (q > .62)
    up = (x + .5 - a) * .5 + (y + .5 - b) * .86     # its upper left edge catches the light
    if edge < 3.6:
        base += 1 if up < -1 else -1 if up > 1 else 0
    if q < .2 and abs(math.sin(x * .4 + 1.4 * math.sin(y * .5) + q * 40)) < .12:            # cracked
        base = 0
    if mess(x // 2, y, 6) > .972:
        base -= 1
    return 'STUVW'[clamp(base, 0, 4)]


TUFTS = [['..P..', 'P.PQ.', 'NPNPN'], ['.P...', '.QP.P', 'NPNPN'], ['...Q.', '.P.P.', 'PNPPN'], ['.Q.', 'PNP', 'NPN'], ['P..P', 'NQPN', 'MNNM']]
FLOWERS = [['.y.', 'yzy', '.y.'], ['.x.', 'xzx', '.w.'], ['y.', '.w']]
LEAVES = [['.k', 'kl'], ['l.', 'lk'], ['klm']]


def meadow(x, y):
    """The tone of the grass there."""
    k = .7 * cloud(x, y, 31, 5) + .3 * cloud(x, y, 7, 6) + (.035 if (x + y) % 2 else -.035)                                                                      # (one tone goes over into the next in a chequer)
    return 'M' if k < .29 else 'O' if k > .66 else 'N'


def silver(x, y):
    """The silver forest behind the wall: pale trunks in a mist, and a path."""
    mist = clamp((y - 8) / (FOOT - 8), 0, 1)
    ramp = '0789!@$'
    t = 1 + 1.6 * mist
    for far, (every, wide, seed) in enumerate(((13, 3.0, 1), (21, 5.0, 2), (37, 8.0, 3))):                                                                      # the far ones, the near ones
        i = math.floor(x / every)
        for k in (i - 1, i, i + 1):
            c = (k + .5) * every + every * .5 * (mess(k + 20, seed, 7) - .5) + 1.8 * math.sin(y / 19 + k)
            w = wide * (.8 + .4 * mess(k + 20, seed, 9)) / 2 * (1 + .5 * clamp((y - FOOT + 18) / 18, 0, 1) ** 2)
            u = (x + .5 - c) / w
            if abs(u) < 1 and abs(c - 121) > 17 - far * 4:
                t = 2 + far * .8 + 1.0 * mist + (1.1 if u < -.3 else -.9 if u > .5 else 0) - (.8 if mess(k, y // 3, x // 2) > .86 else 0)
    p = abs(x + .5 - 121 - 6 * math.sin((FOOT - y) / 21)) - (5 + 17 * mist ** 2)            # the path
    if y > 30 and p < 0:
        t = max(t, 2.7 + 2.0 * mist + (.8 if p < -3 else 0) + (.7 if p < -8 else 0) + .8 * (cloud(x, y, 6, 14) - .5))
    crown = y - 10 - 13 * cloud(x, 3, 13, 4)        # their leaves
    if crown < 0:
        t = 1.2 + 2.2 * cloud(x, y, 5, 11) + (1 if crown > -2.4 and cloud(x, y, 4, 13) > .5 else 0)
    if mess(x, y, 31) > .9955:                      # and lights between them
        t = 6
    f = t - math.floor(t)                           # (in between two tones it goes over in a chequer)
    return ramp[clamp(math.floor(t) + (f > .62 or f > .38 and (x + y) % 2), 0, 6)]


def ground(k):
    im = Image.new('RGBA', (WIDE, HIGH))
    clean = k == 1
    for y in range(HIGH):
        for x in range(WIDE):
            if y < FOOT:
                ch = silver(x, y)
                if y > FOOT - 4 - 5 * cloud(x, 5, 6, 26) and not GAP[0] + 6 < x < GAP[1] - 6:          # undergrowth
                    ch = 'L' if cloud(x, y, 3, 27) > .6 else '0'
            else:
                d = side(x, y)
                ch = paved(x, y) if d < 0 else meadow(x, y)
                if 0 <= d < 2.4:
                    ch = 'L' if d < 1.2 else 'M'
                near_ = y - FOOT - 3 - 5 * cloud(x, 1, 10, 21)                                    # under the wall it is darker
                if near_ < 0 and not GAP[0] + 4 < x < GAP[1] - 4:
                    ch = DIM.get(ch, 'o')
                torn = math.hypot((x + .5 - 120) / 37, (y + .5 - FOOT) / (7 + 4 * cloud(x, 2, 7, 22)))                 # where its roots were
                if torn < 1:
                    ch = 'R' if torn < .72 or cloud(x, y, 4, 3) > .5 else 'S'
                if not clean:                       # the rot creeps out from under the wall
                    reach = 7 + 17 * cloud(x, 4, 12, 23) ** 2 + 7 * max(0, math.sin(x / 7.3 + 2 * math.sin(x / 19))) - 8 * (abs(x - 120) < 40)
                    if y - FOOT < reach:
                        ch = 'pqr'[clamp(int(3 * cloud(x, y, 4, 24) + (y - FOOT > reach - 1.6) * 1.2 - .5), 0, 2)]
            put(im, x, y, ch)
    for n in range(210):                            # along its edges the grass hangs over the stones
        y = FOOT + 6 + (n // 2) * 2.3
        s = 1 if n % 2 else -1
        x = next((x for x in range(int(middle(y)) + s * 20, int(middle(y)) + s * 56, s) if y < HIGH - 1 and side(x, y) >= 0), None)
        if x is None or mess(n, 5) > .82:
            continue
        x -= s * (1 + int(2.4 * mess(n, 7)))
        stamp(im, [['P', 'N'], ['QP', '.N'], ['P.', 'PN']][n * 7 % 3], x, y)
    for n in range(330):
        x, y = 4 + 232 * mess(n, 1, 40), FOOT + 12 + 222 * mess(n, 2, 40)
        if side(x, y) > 5 and side(x + 5, y) > 5:
            lines = TUFTS[n % len(TUFTS)]
            if n % 23 == 0 or clean and n % 4 == 0:
                lines = FLOWERS[n % len(FLOWERS)]
            stamp(im, lines, x, y)
        elif side(x, y) < -4 and (n % 9 == 0 or clean and n % 4 == 0):
            stamp(im, LEAVES[n % 3] if not clean or n % 9 == 0 else FLOWERS[2], x, y, None if n % 18 else {'k': 'S', 'l': 'T', 'm': 'U'})
    return im


# ---- the wall
def at(x, z, f=0.0):
    """A place of the wall, as one looks at it: x to the right, z up, f to us."""
    return f, -(x - 120), z


def trunks(fall=0.0, seed=0):
    """[(which row of them, the places it goes through, how thick, which cane it is)], from the far ones to the near ones. fall: 0 to 1, it comes down."""
    res = []

    def bent(pts, n):
        if not fall:
            return pts
        side_ = 1 if mess(n, 71) > .5 else -1
        out_ = []
        for x, z, f in pts:
            k = clamp(fall * (1.25 + .5 * mess(n, 72)) - .2 * (z < 12), 0, 1) ** 1.6
            lie = z * (.35 + .5 * mess(n, 73)) * side_
            heap = 2.5 + 11 * mess(n, 74) * math.sin(math.pi * (z / 80 * .8 + .1 + .1 * mess(n, 79)))
            out_.append((x + lie * k, z * (1 - k) + heap * k, f + 7 * (mess(n, 75) - .5) * k))
        return out_
    for i in range(-1, 20):                         # behind
        x = 5 + 13 * i
        res.append(('far', bent([(x + 3 * math.sin(z / 21 + i * 1.9), z, -9) for z in range(-3, 74 + int(8 * mess(i, 61)), 8)], i + 3), 4.4, i))
    for i in range(-1, 12):                         # two and two of them, one round the other
        x = 10 + 21.4 * i
        for s in (0, 1):
            pts = []
            tall = 72 + 11 * mess(i + 4, s, 62)
            for k in range(13):
                z = -3 + (tall + 3) * k / 12
                a = z / 13.5 + i * 1.7 + math.pi * s
                pts.append((x + 4.8 * math.cos(a) + 5 * math.sin(z / 27 + i * 2.3), z, 4.8 * math.sin(a)))
            res.append(('trunk', bent(pts, i * 2 + s + 40), [5.6 - 2.6 * (k / 12) ** 2 for k in range(13)], i * 2 + s))
    for i in range(14):                             # and thin ones, thrown across
        x, s = 236 * mess(i, 63), 1 if i % 2 else -1
        long, z0, z1 = 44 + 30 * mess(i, 64), 6 + 26 * mess(i, 65), 40 + 32 * mess(i, 66)
        res.append(('cane', bent([(x + s * long * (k / 8 - .5), z0 + (z1 - z0) * k / 8 + 5 * math.sin(math.pi * k / 8), 8.4 + 2.4 * math.sin(k * 1.7 + i)) for k in range(9)], i + 80), 2.5, i))
    return res


def wall_parts(cv, fall=0.0, bloom=0.0):
    e = Eye(cv, FRONT)
    snap = (0, 0)
    leaves, buds = [], []
    for n, (row, pts, thick, i) in enumerate(trunks(fall)):
        places = [at(x, max(1.4, z), f) for x, z, f in pts]
        thick = thick if isinstance(thick, list) else [thick * (1 - .5 * (k / (len(pts) - 1)) ** 3) for k in range(len(pts))]
        long = sum(math.dist(a, b) for a, b in zip(places, places[1:]))
        dim = {'far': 2, 'trunk': 0, 'cane': 0}[row]
        low = 5 + 8 * mess(i, 67)

        def bark(s, places=places, long=long, dim=dim, low=low, row=row, thick=thick, m=len(places) - 1):
            k = min(m - 1, int(s.t * m))
            z = places[k][2] + (places[k + 1][2] - places[k][2]) * (s.t * m - k)
            if not bloom and row != 'cane' and fall < .3 and z < low + 3 * math.sin(math.radians(s.a) * 2 + low):
                return rotten(s, s.a / 9, z, dim // 2)
            p = s.a / 360 * (4 if row == 'trunk' else 3) + s.t * long / (10 if row == 'trunk' else 7)
            y = p - math.floor(p)
            if y < .17:
                return 'aab'[2 if s.light > .55 and dim < 2 else 0]
            return tone(s.light - .5 * (2 * y - 1.1) * (1 if s.light > .2 else .6), dim=dim)
        e.lay(row, hose(e, places, thick, (1, 0, 0), snap, n=14), bark)
        if row != 'far' and fall < .9:
            for k in range(1, len(places) - 1, 2 if row == 'cane' else 3):
                if mess(n, k, 68) < .3:
                    continue
                s = 1 if (k // 2 + n) % 2 else -1
                thorn(e, row, Frame(places[k]), (0, s * thick[k] * .5, 0), (.45, s, .35), 6.4 if row == 'trunk' else 5, 1.5 if row == 'trunk' else 1.2, snap)
        for k in range(1, len(places)):
            if mess(n, k, 69) > .74 and row != 'far':
                leaves.append((places[k][1], places[k][2], n + k))
            for q in range(3):
                if row != 'far' and mess(n, k, q, 70) < .5 * bloom:
                    a, b, u = places[k - 1], places[k], mess(n, k, q, 76)
                    buds.append((a[1] + (b[1] - a[1]) * u + 5 * (mess(n, k, q, 77) - .5), a[2] + (b[2] - a[2]) * u, n + k + q))
    parts = list(e.parts(['far', 'trunk', 'cane']).values())
    top = Part(cv, 'leaves', edge='o', crease=False)
    if fall < .5:
        for x, z, n in leaves:
            top.stamp([['.lm.', 'klml', '.kk.'], ['.ll', 'klm', 'kk.'], ['ml.', 'llk', '.k.']][n % 3], near(-x) - 1, near(z) + 1)
        for x, z, n in buds:
            top.stamp([['.x.', 'xzx', '.x.'], ['.yy.', 'yxzy', 'yzxy', '.yy.'], ['x'], ['xyx', 'yzy', 'xyx']][n % 4], near(-x) - 1, near(z) + 1)
    return [*parts, top]


def whole_wall(fall=0.0, bloom=0.0):
    cv = room(WIDE, TALL[0], 120, TALL[1])
    return cell(cv, wall_parts(cv, fall, bloom), cut=True)


def rim(im, inside, ch='o', only=None):
    """A line round what has been cut out of it."""
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            if px[x, y][3] and any(0 <= x + i < im.width and 0 <= y + j < im.height and inside(x + i, y + j) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))) and (only is None or only(x, y)):
                px[x, y] = (*INK[ch], 255)


def torn(x, y):
    """Whether that is in the gap: as broad as it is, and its edges are ragged."""
    z = TALL[1] - y
    s = 1 if x + .5 > 120 else -1
    return abs(x + .5 - 120) < 36 - 5 * (cloud(z, s + 3, 5, 31) - .3) - 2.4 * math.sin(z / 3.1 + s) - (4 if z < 7 else 0)


def gap(im):
    """What it tore itself out of. Torn ends stand out into it from both sides."""
    whole, im = im, im.copy()
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            if torn(x, y):
                px[x, y] = (0, 0, 0, 0)
    rim(im, torn)
    cv = room(WIDE, TALL[0], 120, TALL[1])
    e = Eye(cv, FRONT)
    for n, (s, z, long, up) in enumerate(((-1, 62, 13, .5), (-1, 47, 9, -.3), (-1, 31, 12, -.6), (-1, 16, 8, .1), (1, 66, 9, .3), (1, 53, 13, -.4), (1, 38, 8, .4), (1, 22, 12, -.5), (1, 9, 7, .2))):
        x = 120 + s * 35
        pts = [at(x + s * 12, z - 3 * up, 2), at(x, z, 2.6), at(x - s * long * .55, z + long * up * .5, 3.4), at(x - s * long, z + long * up * 1.3 - 2, 3.4)]
        e.lay('cane', hose(e, pts, [2.8, 2.6, 1.8, .4], (1, 0, 0), (0, 0), n=10), lambda t: 'f' if t.t > .86 else tone(t.light - .3 * (math.sin(t.t * 22 + t.a / 40) > .7)))
    ends = cell(cv, list(e.parts(['cane']).values()), cut=True)
    ends.alpha_composite(im)                        # (they come out from behind its edge)
    return ends if whole.size == ends.size else im


def arch(x, y, c, big):
    """Less than 1 inside an opening of that size in the section with its middle at c."""
    z = TALL[1] - y
    u = (x + .5 - c) / (15.6 * big)
    n = 1 + .13 * math.sin(z / 2.7 + c) + .1 * math.sin(z / 1.4 + x / 3)
    return math.hypot(u, max(0, z - 22 * big) / (23 * big)) / n


def rot_wall(im, blows):
    """In the middle of every section: rotten, after so many blows; after three one can get through."""
    im = im.copy()
    px = im.load()
    for a, b in SECTIONS:
        c = (a + b) / 2
        for y in range(im.height):
            for x in range(a, b):
                if not px[x, y][3]:
                    continue
                k = arch(x, y, c, 1.16)
                if k < 1:
                    v = sum(px[x, y][:3]) / 3       # the weave is still there, but it is black, and there is mould on it
                    m = math.sin(x * .9 + 1.7 * math.sin(y * .5)) + math.sin(y * .8 - x * .35)
                    px[x, y] = (*INK['o' if v < 22 else 'p' if v < 62 else 'q' if v < 104 else 'r' if v < 150 or m < .6 else 's'], 255)
                    if .84 < k and (x + y) % 2:
                        px[x, y] = (*INK['q'], 255)
        if not blows:
            continue
        size = {1: .42, 2: .74, 3: 1.0}[blows]
        up = {1: 17, 2: 9, 3: 0}[blows]             # where the middle of the hole is

        def hole(x, y, c=c):
            t = math.atan2(y - TALL[1] + 18, x - c)
            return a <= x < b and (arch(x, y + up, c, size) < 1 - .2 * (math.sin(t * 5 + c) + .7 * math.sin(t * 9)) and y + up <= TALL[1] if blows < 3 else arch(x, y, c, size) < 1)
        inside = {(x, y) for y in range(im.height) for x in range(a, b) if hole(x, y)}
        for x, y in inside:                         # one sees through it, and light comes in at its edges
            edge = blows < 3 and any((x + i, y + j) not in inside for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            px[x, y] = (*INK['E' if y > TALL[1] - 20 else 'D'], 255) if edge else (0, 0, 0, 0)
        rim(im, lambda x, y: (x, y) in inside, 'o', lambda x, y: (x, y) not in inside)
        for n in range(6):                          # splinters stand round it
            t = math.pi * (n + .5) / 6
            x, y = c + 16 * size * math.cos(t), TALL[1] - up - 22 * size - 23 * size * math.sin(t)
            for k in range(3 + n % 3):
                put(im, x - k * .7 * math.cos(t) + (n % 2) * .3 * k, y + k * .9, 'u' if k < 1 else 's' if k < 3 else 'r')
    return im


def wall(n):
    if n < 6:
        base = whole_wall()
        if n == 0:
            return base
        if 1 <= n <= 4:
            return gap(rot_wall(base, n - 1))
        return gap(base)
    if n == 6:
        return gap(whole_wall(0, 1))
    k = n - 7
    im = whole_wall((.24, .5, .8, .8)[k])
    if not k:
        return gap(im)
    px = im.load()                                  # (in the middle lies nothing: that is where it was itself)
    for y in range(im.height):
        for x in range(im.width):
            if abs(x + .5 - 120) < 30 + 5 * cloud(1, y, 4, 33) or k == 3 and cloud(x, y, 6, 78) < .52:
                px[x, y] = (0, 0, 0, 0)
    if k == 3:
        rim(im, lambda x, y: not px[x, y][3])
    return im


# ---- its canes, link by link
LINK = 5.0                                          # so long is a link, over which its strands come round to where they were
THICK = (3.1, 2.5, 1.8)                             # how thick a cane is in its hand, on its way, and at its end


def link(row, i):
    """A bit of cane that lies 15 x i degrees from the right (the way the clock goes). Rows 0-2: its line, 3-5: itself, 6-8: pulled tight."""
    im = Image.new('RGBA', (15, 15))
    kind, r = row // 3, THICK[row % 3]
    a = math.radians(15 * i)
    u, v = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
    for y in range(15):
        for x in range(15):
            p, q = x - 7, y - 7
            along, across = p * u[0] + q * u[1], p * v[0] + q * v[1]
            if kind == 0:
                if abs(across) <= r + 1.05 and abs(along) <= LINK / 2 + 1.2:
                    put(im, x, y, 'o')
                continue
            if abs(across) > r or abs(along) > LINK / 2 + .75:
                continue
            s = clamp(across / r, -1, 1)
            n = v[0] * s, v[1] * s, math.sqrt(1 - s * s)
            f = (math.asin(s) / math.pi * 1.1 + along / LINK) % 1                                  # which strand it is
            shine = -.5 * n[0] - .62 * n[1] + .6 * n[2] - .34 * (2 * f - 1.1)
            ch = 'b' if f < .2 and r > 2 else 'abcdef'[clamp(int((shine + .5) * 4.1), 1, 5)]
            put(im, x, y, RED[ch] if kind == 2 else ch)
    return im


def spike(row, i):
    """A thorn on it, that points 15 x (12 x row + i) degrees from the right."""
    cv = room(15, 15, 7, 7)
    a = math.radians(180 * row + 15 * i)
    u, v = (math.cos(a), -math.sin(a)), (math.sin(a), math.cos(a))
    s = 1 if v[1] < 0 else -1                       # its hook hangs down

    def q(along, across):
        return along * u[0] + across * v[0] + .5, along * u[1] + across * v[1] - .5
    p = Part(cv, 'thorn')
    p.fill([q(0, -1.5), q(0, 1.5), q(3.4, .7 + .3 * s), q(6.6, 1.6 * s), q(3.2, -.7 + .3 * s)], 'u')
    p.tone([q(0, 1.5 if v[1] > 0 else -1.5), q(0, .1), q(3.2, .2 * s), q(6.0, 1.4 * s), q(3.2, .7 if v[1] > 0 else -.7)], 'v')
    return cell(cv, [p], least=())


# ---- where it has taken root
def oval(rx, ry, x, z, n=14):
    return [(x + rx * math.cos(TAU * k / n), z + ry * math.sin(TAU * k / n)) for k in range(n)]


def earth(cv, big, n, seed, up=0.0):
    """The ground it has broken: a dark place, clods round it."""
    p = Part(cv, 'earth', edge=None, crease=False)
    p.fill(oval(big, big * .46, 0, -.5), 'R')
    p.tone(oval(big * .7, big * .3, 0, -.8), 'o')
    for k in range(n):
        a = TAU * (k + .4 * mess(k, seed, 1)) / n
        x, z = (big + 1.4 * mess(k, seed, 2)) * math.cos(a), (big + 1.4) * .46 * math.sin(a)
        p.stamp([['TU', 'ST'], ['UT', 'SS'], ['T', 'S']][(k + seed) % 3], near(x - 1), near(z + 1 + up * mess(k, seed, 3)))
    return p


def foot(i):
    """It comes down (2), holds (2), is pulled at (2), is cut (3)."""
    cv = room(44, 40, 22, 30)
    e = Eye(cv, FRONT)
    snap = (0, 0)
    part = 'foot'
    grown = (0, .55, 1, 1, 1, 1, 1, .9, .6)[i]
    lift = (0, 0, 0, .4, 1.4, 2.2, 0, -1, -2)[i]
    if i < 7:
        top = (16, 13, 12, 12.4, 14, 14.6, 8)[i]
        way = (0, 0, 0, 0, 1.2, -1.2, 0)[i]
        e.lay(part, hose(e, [(0, 0, 1 + lift), (0, way * .4, top * .5), (0, way, top)], [4.2, 3.6, 3.0] if i else [3.4, 3.0, 2.8], (0, 1, 0), snap, n=12),
              lambda s: rotten(s, s.a / 9, s.t * 14) if s.t < .5 else ('f' if i == 6 and s.t > .8 else cord(e, s, (0, 1, 0), 3.4, 3, 7.0)))
    if i and i < 8:
        e.lay(part, ball(e, (0, 0, 2.6 + lift), 5.0 * (.6 + .4 * grown), snap, 14), lambda s: rotten(s, s.a / 9, s.p[2]))
        for k, (a, long) in enumerate(((12, 11), (62, 8.4), (118, 9.4), (168, 11.4), (214, 9), (270, 8), (322, 9.6))):
            a = math.radians(a)
            r = long * grown
            f, x = math.sin(a), math.cos(a)
            pts = [(2 * f, 2 * x, 3.4 + lift), (.55 * r * f, .55 * r * x, 3.6 + lift * 1.6), (r * f, r * x, .6)]
            e.lay(part, hose(e, pts, [2.2, 1.7, .5], (0, 0, 1), snap, n=8), lambda s: rotten(s, s.a / 9 + k, s.t * 9))
    parts = [earth(cv, (5, 9, 10, 10, 11.4, 12, 11, 11, 10)[i], (6, 9, 10, 10, 11, 12, 11, 10, 9)[i], i // 2, 3 if i < 2 else 0)]
    parts += list(e.parts([part]).values())
    if 1 < i < 6:                                   # its mould shimmers
        m = Part(cv, 'mould', edge=None)
        for k, (x, z) in enumerate(((-3, 4), (2, 6), (4, 2), (-1, 1))):
            if (k + i) % 2:
                m.stamp(['s'], x, z + near(lift))
        parts.append(m)
    if i in (0, 1, 6, 7, 8):                        # what flies up
        m = Part(cv, 'bits', edge='o', crease=False)
        far, high = {0: (8, 6), 1: (14, 11), 6: (8, 12), 7: (14, 15), 8: (17, 9)}[i]
        for k in range(7):
            a = math.pi * (k + .5) / 7
            m.stamp([['TU', 'ST'], ['de', 'cd'], ['r']][k % 3 if i > 5 else 0], near(far * math.cos(a)) - 1, near(3 + high * math.sin(a) * (.7 + .5 * mess(k, i, 9))))
        parts.append(m)
    return cell(cv, parts, cut=True)


def hook(i):
    """The end of a cane that wants to hold on: two great thorns bent back, one ahead: as broad as its way is. 22.5 x i degrees from the right (the way the clock goes)."""
    cv = room(45, 45, 22, 22)
    k_ = 1.62
    a = math.radians(22.5 * i)
    u, v = (math.cos(a), -math.sin(a)), (math.sin(a), math.cos(a))

    def q(along, across):
        along, across = along * k_, across * k_
        return along * u[0] + across * v[0] + .5, along * u[1] + across * v[1] - .5
    p = Part(cv, 'stem')
    p.fill(ribbon([q(-8, 0), q(-2, 0), q(4, 0)], [3.0, 3.8, 3.2]), 'c')
    p.tone(ribbon([q(-8, .8 if v[1] > 0 else -.8), q(4, .8 if v[1] > 0 else -.8)], [1.0, .8]), 'e')
    parts = [p]
    for s in (1, -1):
        h = Part(cv, f'hook {s}')
        lit_ = v[1] * s > 0
        line = curve([(*q(1, 1.2 * s), False), (*q(5.4, 4.2 * s), False), (*q(3.4, 8.6 * s), False), (*q(-3.0, 10.4 * s), False)], False, 6)
        h.fill(ribbon(line, [3.0 * (1 - k / (len(line) - 1)) ** .7 + .3 for k in range(len(line))]), 'u')
        h.tone(ribbon([(x - .5, z + .7) for x, z in line[:-3]], [1.5 * (1 - k / len(line)) + .1 for k in range(len(line) - 3)]), 'v' if lit_ else 'u')
        parts.append(h)
    t = Part(cv, 'tip')
    t.fill([q(2, -2.1), q(2, 2.1), q(11.4, 0)], 'u')
    t.tone([q(2, 2.1 if v[1] > 0 else -2.1), q(2, 0), q(10.6, 0)], 'v')
    parts.append(t)
    return cell(cv, parts, least=())


def knot(i):
    """Two canes of the net, one round the other: 2 it holds, 2 it is pulled at, 3 it is cut."""
    cv = room(32, 26, 16, 16)
    e = Eye(cv, FRONT)
    snap, part = (0, 0), 'knot'
    lift = (0, .5, 2.2, 3.2, 1, 0, 0)[i]
    big = (1, 1, 1, 1, .9, .6, 0)[i]
    if big:
        for n, (a, k) in enumerate(((35, 1), (145, 1), (90, .8))):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            pts = [(-7 * s * big, -7 * c * big, 1.2), (-3 * s, -3 * c, 4 * big + lift + n), (3 * s, 3 * c, 4 * big + lift + n), (7 * s * big, 7 * c * big, 1.2)]
            e.lay(part, hose(e, pts, [1.7, 2.7 * k, 2.7 * k, 1.7], (0, 0, 1), snap, n=10), lambda t, n=n: rotten(t, t.a / 9 + n * 3, t.t * 14))
    parts = list(e.parts([part]).values())
    if i < 4:
        m = Part(cv, 'mould', edge=None)
        for k, (x, z) in enumerate(((-3, 6), (2, 4), (4, 7))):
            if (k + i) % 2:
                m.stamp(['s'], x, z + near(lift))
        parts.append(m)
    else:
        m = Part(cv, 'bits', edge='o', crease=False)
        far, high = ((6, 8), (10, 11), (13, 6))[i - 4]
        for k in range(8 - (i - 4)):
            a = math.pi * (k + .5) / (8 - (i - 4))
            m.stamp([['de', 'cd'], ['qr', 'pq'], ['v']][k % 3], near(far * math.cos(a)) - 1, near(3 + high * math.sin(a) * (.7 + .4 * mess(k, i, 9))))
        parts.append(m)
    return cell(cv, parts, cut=True)


def hole(i):
    cv = room(20, 12, 10, 6)
    return cell(cv, [earth(cv, (5.4, 4)[i], (8, 6)[i], 4 + i)], cut=True)


BITS = [[['v...', '.ed.', '..dc', '...b'], ['.v..', '.ed.', '.dc.', '..b.'], ['...v', '.ed.', 'bdc.', '....'], ['....', 'vedc', '.bcb', '....']],
        [['.rs.', 'pqrs', '.pq.', '....'], ['.sr.', 'rqqp', '.pq.', '....'], ['.rr.', 'sqp.', '.qp.', '....'], ['....', '.sr.', '.qp.', '....']],
        [['.UV.', 'STUT', '.ST.', '....'], ['..U.', '.STU', '.TS.', '....'], ['.VU.', 'TUS.', '.S..', '....'], ['....', '.UT.', '.SS.', '....']]]


def framed(im):
    """With a line round it."""
    px, dots = im.load(), []
    for y in range(im.height):
        for x in range(im.width):
            if not px[x, y][3] and any(0 <= x + a < im.width and 0 <= y + b < im.height and px[x + a, y + b][3] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                dots.append((x, y))
    for x, y in dots:
        put(im, x, y, 'o')
    return im


def bit(row, i):
    im = Image.new('RGBA', (8, 8))
    stamp(im, BITS[row][i], 2, 2)
    return framed(im)


def dust(i):
    """Earth thrown up: it opens, drifts and thins."""
    cv = room(44, 30, 22, 22)
    k = i / 4
    p = Part(cv, 'dust', edge='o' if i < 3 else None, crease=False)
    for n in range(8):
        a = math.pi * (n + .5) / 8
        far = (6 + 12 * k ** .6) * (.8 + .4 * mess(n, 11))
        r = (4.6 + 1.6 * mess(n, 12)) * (1 - .72 * k ** 1.5)
        x, z = far * math.cos(a), 1 + (3 + 9 * k ** .7) * math.sin(a) * (.8 + .5 * mess(n, 13))
        p.fill(oval(r, r * .82, x, z), 'S' if i < 4 else 'T')
        if r > 1.6:
            p.tone(oval(r * .7, r * .56, x - r * .2, z + r * .22), 'U' if i < 2 else 'T')
        if r > 3:
            p.tone(oval(r * .36, r * .28, x - r * .32, z + r * .4), 'V')
    if i < 2:
        p.fill(oval(9 - 4 * i, 4.4 - 2 * i, 0, 2), 'T')
    return cell(cv, [p], cut=True)


# ---- the elf on the wall
ELF = {'&': (246, 226, 208), '+': (212, 172, 156), '*': (38, 62, 52), '=': (62, 98, 66), '^': (106, 146, 84), ';': (66, 50, 46), '-': (112, 86, 62), '/': (182, 152, 106)}
INK.update(ELF)
DIM.update({'&': '+', '+': ';', '*': 'o', '=': '*', '^': '=', ';': 'o', '-': ';', '/': '-'})
HOW = [dict(), dict(up=.6), dict(down=6, wide=1, arms='holds', blow=1), dict(down=7, wide=1, arms='holds', blow=-1), dict(arms='draws', pull=.4, turn=24), dict(arms='draws', pull=1, turn=24), dict(arms='loosed', turn=24, blow=.6),
       dict(arms='bows', nod=8), dict(arms='bows', nod=20, down=.6), dict(arms='leaps', down=-2, blow=-1.6, legs=1)]


def guard(i):
    """Green cloak, silver hair, a bow as tall as he is. He has stood there for seventy years, and he looks no older than sixteen."""
    how = dict(dict(up=0, down=0, wide=0, arms='stands', pull=0, turn=0, blow=0, nod=2, legs=0), **HOW[i])
    cv = room(36, 44, 18, 38)
    e = Eye(cv, FRONT)
    snap = (0, 0)
    g = Frame((0, 0, -how['down'])).turned(yaw=how['turn'])
    top, up = 19.0, how['up']
    for s in (1, -1):
        k = how['legs']
        a, b = g(0, s * 1.8, 8), g(-3 * k * s, s * (2.0 + 2 * k), 1 + how['down'] * (not k) + 3 * k * (s > 0))
        e.lay('legs', rod(e, a, b, ((0, 1.7), (1, 1.5)), snap, n=8), lambda t: ';')
    b = how['blow']
    cloak = [[(r * f * math.cos(TAU * j / 18) - lag * b * .3, r * math.sin(TAU * j / 18) + lag * b, t + up) for j in range(18)] for t, r, f, lag in ((3.4, 5.6, .8, 2.4), (6, 5.0, .8, 1.6), (11, 4.2, .8, .6), (15.5, 4.3, .78, 0), (18.4, 3.0, .8, 0), (19.6, 1.6, .9, 0))]
    e.lay('cloak', loft(e, g, cloak, snap), lambda t: '*' if t.cap or t.t < 4.6 and t.light < .3 else 'w' if abs(t.a) < 9 and 6 < t.t < 15 else '*=^'[clamp(int((t.light + .16 * math.sin(math.radians(t.a) * 6) + .2) * 2.5), 0, 2)])
    hold = {'stands': ((3.4, 5.2, 11.6), (3.4, -4.4, 9)), 'holds': ((4, 7.6, 11), (4, -7.6, 11)), 'draws': ((7.4, 4.6, 16.4), (5.4 - 3.4 * how['pull'], -1.6 - 4.4 * how['pull'], 16.6)), 'loosed': ((7.6, 4.6, 16.4), (.6, -7.8, 17)),
            'bows': ((3.4, 5.4, 9.6), (4.6, -.6, 14.4)), 'leaps': ((1, 8, 21), (0, -8, 17))}[how['arms']]
    grip = None
    for s, h in zip((1, -1), hold):
        a, w = g(0, s * 3.4, 16.6 + up), g(*h[:2], h[2] + up)
        m = tuple((p + q) / 2 + d for p, q, d in zip(a, w, (-.6, s * 1.2, -1.4)))
        e.lay('right arm' if s > 0 else 'left arm', hose(e, [a, m, w], [1.7, 1.6, 1.4], (0, 0, 1), snap, n=8), lambda t: '=' if t.light > .35 else '*')
        e.lay('right arm' if s > 0 else 'left arm', ball(e, w, 1.4, snap, 8), lambda t: '&' if t.light > .3 else '+')
        grip = grip or w
    f = g.turned((.5, 0, 24.0 + up), 0, how['nod'])
    e.lay('head', ball(e, f(0, 0, 0), 4.6, snap, 14, f), lambda t: '&' if t.light > .22 else '+')
    for s in (1, -1):                               # his ears
        e.lay('head', hose(e, [f(-.4, s * 3.8, -.4), f(-1, s * 6, 1), f(-1.6, s * 8.2, 2.8)], [1.3, 1.0, .3], (1, 0, 0), snap, n=6), lambda t: '&' if t.light > .4 else '+')

    def hair(t):
        a = abs(t.a)
        if a < 58 and t.t < 2.0 or a < 24 and t.t < 3.2 - a * .04:
            return None
        return 'w' if t.light < .3 or math.sin(t.a * .24 + t.t * .3) > .82 else 'x' if t.light < .74 else 'y'
    locks = [[(r * math.cos(TAU * j / 20) - .5 - lag * .4 * b, r * math.sin(TAU * j / 20) + lag * b, z) for j in range(20)] for z, r, lag in ((-9, 2.6, 2.4), (-6, 4.4, 1.6), (-2, 5.0, .6), (1.4, 5.2, 0), (3.8, 4.2, 0), (5.2, 1, 0))]
    e.lay('head', loft(e, f, locks, snap), hair)
    for s in (1, -1):                               # and his eyes, by the pixel
        x, z = FRONT.at(*f(4.4, s * 1.9, -.6))
        for dz, ch in (((1, 'D'), (0, 'B')) if how['wide'] else ((0, 'B'),) if how['nod'] < 6 else ((0, '+'),)):
            e.at[(near(x - .5), near(z) + dz)] = (99, ch, 'head', True)
    parts = list(e.parts(['legs', 'left arm', 'cloak', 'right arm', 'head']).values())
    bow = Part(cv, 'bow', edge='o', crease=False)
    if how['arms'] in ('stands', 'bows', 'holds', 'leaps'):
        x, z = FRONT.at(*grip)
        lean = {'stands': 1.5, 'bows': -3, 'holds': 9, 'leaps': -9}[how['arms']]
        pts = [(x - 1.6 + lean, z - 12), (x - .4 + lean * .5, z - 7), (x, z), (x - .4 - lean * .5, z + 7), (x - 1.6 - lean, z + 12)]
        bow.fill(ribbon(curve([(*q, False) for q in pts], False, 5), [.75] * 21), '/')
        for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
            bow.line([(x0 - .6, z0), (x1 - .6, z1)], '-')
    else:                                           # he aims down along the wall
        x, z = FRONT.at(*grip)
        drawn = FRONT.at(*g(*hold[1]))
        u = unit((x - drawn[0], z - drawn[1] - 5, 0))
        n = -u[1], u[0]
        c = x + u[0], z + u[1]
        pts = [(c[0] + n[0] * a - u[0] * b_, c[1] + n[1] * a - u[1] * b_) for a, b_ in ((-10, 4.4), (-6, 1.3), (0, 0), (6, 1.3), (10, 4.4))]
        bow.fill(ribbon(curve([(*q, False) for q in pts], False, 5), [.75] * 21), '/')
        s = Part(cv, 'string', edge=None)
        if how['arms'] == 'draws':
            hand_ = drawn[0], drawn[1]
            s.line([pts[0], hand_, pts[-1]], 'x')
            s.line([hand_, (c[0] + 4 * u[0], c[1] + 4 * u[1])], 'F')
            s.dot(c[0] + 4 * u[0], c[1] + 4 * u[1], 'F')
        else:
            s.line([pts[0], pts[-1]], 'x')
        parts.append(s)
    parts.append(bow)
    return cell(cv, parts, cut=True)


def arrow(i):
    """A silver arrow, stuck fast; the light runs along it."""
    im = Image.new('RGBA', (18, 18))
    for k in range(10):
        put(im, 4 + k, 13 - k, 'F' if k in (3 * i, 3 * i + 1) else 'E' if k % 3 else 'D')
    for k, (x, y) in enumerate(((12, 3), (13, 3), (14, 2), (14, 4), (15, 3), (13, 5), (14, 5))):
        put(im, x, y, 'C' if k % 2 else 'E')
    return framed(im)


PETALS = [['xy.', '.yx'], ['.y.', 'yx.', '...'], ['.x', 'y.'], ['yy', '.x']]


def petal(i):
    im = Image.new('RGBA', (5, 5))
    stamp(im, PETALS[i], 1, 1)
    return im


# ---- the nightingale: brown, plain, and nobody sings as it does. (In there it shone, because it was the only one.)
FLIES = [['..ih.......', '..hih......', '...hih..hh.', 'ghhhhiihihv', '..gghhii...', '.....vi....'], ['...........', '..ghh...hh.', 'ghhhhiihihv', '.ighhhii...', '..iivi.....', '...i.......'],
         ['...........', '........hh.', 'ghhhhiihihv', '..ghhhii...', '..ihvi.....', '..ii.......', '...i.......'], ['...........', '...hh...hh.', 'ghhihiihihv', '..gghhii...', '.....vi....']]
SINGS = [['......hh..', '.....hihv.', '....hhii..', '..ghhiiv..', 'gghghhi...', '.g..gvi...', '....t.t...'], ['......hh.v', '.....hihv.', '....hhii.v', '..ghhiiv..', 'gghghhi...', '.g..gvi...', '....t.t...'],
         ['.....hhh.v', '.....hihv.', '....hhiivv', '..ghiiiv..', 'gghghhi...', '.g..gvi...', '....t.t...'], ['......hh..', '.....hihv.', '....hhii.v', '..ghhiiv..', 'g.hghhi...', '.gg.gvi...', '....t.t...']]


def birdie(row, i):
    im = Image.new('RGBA', (18, 14))
    lines = (FLIES + SINGS)[i]
    stamp(im, lines, 3, 4 if i < 4 else 5)
    if row:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    return framed(im)


# ---- what is said
ABC = {**LETTERS, 'M': ['#...#', '##.##', '#.#.#', '#.#.#', '#...#', '#...#', '#...#'], 'V': ['#...#', '#...#', '#...#', '.#.#.', '.#.#.', '..#..', '..#..']}
SAID = 'ABCDEGHILMNORSTUVWY.,'
TONES = [((255, 190, 110), (236, 104, 52), (28, 10, 26)), ((250, 255, 255), (150, 206, 232), (14, 20, 44))]                                                    # above, below, round it


def word(row, i):
    im = Image.new('RGBA', (12, 14))
    px, (high, low, edge) = im.load(), TONES[row]
    got = {(2 + x, 3 + y) for y, line in enumerate(ABC[SAID[i]]) for x, c in enumerate(line) if c == '#'}
    for x, y in got:
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                if (x + a, y + b) not in got:
                    px[x + a, y + b] = (*edge, 255)
    for x, y in got:
        px[x, y] = (*(high if y < 6 else low), 255)
    return im


ROWS = {'ground': [[(ground, k)] for k in range(2)],
        'wall': [[(wall, k)] for k in range(11)],
        'cane': [[(link, r, i) for i in range(12)] for r in range(9)] + [[(spike, r, i) for i in range(12)] for r in range(2)],
        'foot': [[(foot, i) for i in range(9)]],
        'hook': [[(hook, i) for i in range(16)]],
        'knot': [[(knot, i) for i in range(7)]],
        'hole': [[(hole, i) for i in range(2)]],
        'bit': [[(bit, r, i) for i in range(4)] for r in range(3)],
        'dust': [[(dust, i) for i in range(5)]],
        'guard': [[(guard, i) for i in range(10)]],
        'arrow': [[(arrow, i) for i in range(3)]],
        'petal': [[(petal, i) for i in range(4)]],
        'bird': [[(birdie, r, i) for i in range(8)] for r in range(2)],
        'word': [[(word, r, i) for i in range(len(SAID))] for r in range(2)]}


def _one(job):
    try:
        return job[0](*job[1:])
    except SystemExit as e:
        return f'{job[0].__name__}{job[1:]}: {e}'


def build(names=None):
    jobs = [(name, j, i, job) for name in names or ROWS for j, row in enumerate(ROWS[name]) for i, job in enumerate(row)]
    with ProcessPoolExecutor(8) as ex:
        done = list(ex.map(_one, [q[3] for q in jobs], chunksize=1))
    if any(isinstance(q, str) for q in done):
        raise SystemExit('\n'.join(q for q in done if isinstance(q, str)))
    sheets = {}
    for (name, j, i, _), im in zip(jobs, done):
        if name not in sheets:
            sheets[name] = Image.new('RGBA', (im.width * len(ROWS[name][0]), im.height * len(ROWS[name])))
        sheets[name].paste(im, (i * im.width, j * im.height))
    for name, im in sheets.items():
        where = out('sprites', 'enemies', f'thornwall-{name}.png')
        im.save(where, optimize=True)
        print('wrote', where, im.size, os.path.getsize(where) // 1024, 'KB')


if __name__ == '__main__':
    build(sys.argv[1:])
