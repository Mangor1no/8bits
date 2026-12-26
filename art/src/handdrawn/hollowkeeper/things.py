"""What the Hollow Keeper's fight is played with, for the game (game/scripts/actors/hollow_keeper.gd, burden.gd) and the preview page (page/js/combat-gate.js). From art/src:

    python3 -m handdrawn.hollowkeeper.things [sheet ...]      writes art/sprites/enemies/keeper-21-<sheet>.png

    ground    the dead field, 240 x 304, one below the other: the Hollow Gate at its far edge, full of the Night; and at the end, with nothing in it. One man's footprints lead there, and none back
    stars     the Night itself, 256 x 256, and it goes on over every edge: 2 it twinkles; then the stars go out (3), and at last there are none
    shard     what breaks off it: 8 it turns as it falls, one kind a row (3)
    smash     8 it comes down, and nobody has caught it
    pool      what is left of it on the ground, one kind a row (2): 4 it runs out, 4 it lies, 4 it dries up
    blade     his sword, as it comes out of every pool there is: sixteen ways, from the right clockwise; rows: its point, all of it, a little further, it stands, it goes back
    load      on Lio's back: eight views, from the right clockwise; rows: one, two
    helm      his helm in two: 4 it turns over, 2 it comes to rest; rows: its right half, its left one
    page      what Aldric wrote on it: 2 it opens, 3 the pen draws, 1 it is all there: six pairs of footprints, round one light
    word      what is said, letter by letter: his; and what is answered

`n` in him and in all of this is a window. In the sheets it has an alpha of 128, and nothing else has: whoever shows them puts the Night there (window.gdshader; kgShow on the page). It stands still,
whatever moves in front of it.
"""
import math
import os
import random
import sys
from concurrent.futures import ProcessPoolExecutor

from PIL import Image

from builders.common import out
from builders.windows import KEY
from handdrawn.blackknight import things as lesson
from handdrawn.sentinel.drawing import spot
from handdrawn.warden.drawing import loft
from lib.pen import Canvas, Part, compose, curve, flat, ribbon
from lib.plate import Frame, unit

from . import drawing as D
from .palette import DARK, PAL
from .skeleton import clamp, heading, near
from .views import VIEWS

TAU = math.tau
RIM = 14                                            # px of canvas round a cell, so that the pen has room at its edges
W, H = 240, 304                                     # the arena
FAR, GATE = 44, 88                                  # the rows where the field begins, and where the gate stands on it
NIGHT = PAL['n']


def window(im):
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            if px[x, y][:3] == NIGHT and px[x, y][3]:
                px[x, y] = (*NIGHT, KEY)
    return im


def room(w, h, x, y):
    return Canvas(w + 2 * RIM, h + 2 * RIM, x + RIM, y + RIM)


def cell(cv, parts, least=((3, 'n'), (3, 'PQR')), ink=PAL):
    parts = [p for p in parts if p.mask.getbbox()]
    im = flat(compose(parts, DARK, least=least), ink) if parts else Image.new('RGBA', (cv.w, cv.h))
    x0, y0, x1, y1 = im.getbbox() or (RIM, RIM, RIM, RIM)
    if min(x0, y0) < RIM or x1 > cv.w - RIM or y1 > cv.h - RIM:
        raise SystemExit(f'it is cut off: {x0 - RIM, y0 - RIM, x1 - RIM, y1 - RIM} in {cv.w - 2 * RIM, cv.h - 2 * RIM}')
    return window(im.crop((RIM, RIM, cv.w - RIM, cv.h - RIM)))


# ---- the Night
def sky():
    """[(x, y, how bright, how big, whether it is warm)] of 256 x 256; the band is where they lie closest."""
    rnd, got = random.Random(21), []
    while len(got) < 760:
        x, y = rnd.randrange(256), rnd.randrange(256)
        if rnd.random() < .38 + .62 * (band(x, y) > 0):
            got.append((x, y, rnd.choice((0, 0, 0, 1, 1, 2)), 0, False))
    for k in range(66):
        got.append((rnd.randrange(256), rnd.randrange(256), 3, 1 if k < 46 else 2, k % 9 == 0))
    return got


def band(x, y):
    """Above 0 it is in the long pale cloud that goes over the sky: 1, and in its heart 2. It meets itself over every edge."""
    a = TAU * x / 256
    d = (y - 128 - 40 * math.sin(a) - 13 * math.sin(2 * a + 1.4) + 128) % 256 - 128
    wide = 25 + 7 * math.sin(3 * a + .6) + 4 * math.sin(7 * a)
    return 0 if abs(d) > wide else 2 if abs(d + 3 * math.sin(5 * a)) < wide * .42 else 1


DUSK = NIGHT, (19, 14, 42), (29, 21, 58)
SHINE = (72, 58, 124), (118, 102, 178), (182, 168, 224), (248, 244, 255)
WARM = (255, 214, 140), (196, 132, 84)


def stars(i):
    im = Image.new('RGBA', (256, 256))
    px = im.load()
    for y in range(256):
        for x in range(256):
            px[x, y] = (*DUSK[0 if i == 5 else band(x, y) if i < 3 else min(1, band(x, y))], 255)
    keep = (1, 1, .62, .3, .1, 0)[i]
    for n, (x, y, k, big, warm) in enumerate(sky()):
        if (n * 37 % 101) / 101 >= keep:
            continue
        beat = i == 1 and n % 5 == 0
        c = WARM[0] if warm else SHINE[max(0, k - beat)]
        dim = WARM[1] if warm else SHINE[1]
        px[x, y] = (*c, 255)
        if big and not beat:
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                px[(x + a) % 256, (y + b) % 256] = (*dim, 255)
        if big > 1:
            for a, b in ((2, 0), (-2, 0), (0, 2), (0, -2)):
                px[(x + a) % 256, (y + b) % 256] = (*SHINE[0 if beat else 1], 255)
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                px[(x + a) % 256, (y + b) % 256] = (*(SHINE[1] if beat else c if warm else SHINE[2]), 255)
    return im


# ---- the pieces of it: what breaks off is a piece of what lies on him
PIECES = [(k, .92) for k in (0, 4, 1)]


def piece(e, kind, at, yaw=0.0, pitch=0.0, roll=0.0, part='slab'):
    poly, thick = D.SHARDS[PIECES[kind][0]]
    k = PIECES[kind][1]
    x0, y0 = D.middle(poly)
    D.shard(e, Frame(at).turned(yaw=yaw, pitch=pitch, roll=roll), [((x - x0) * k, (y - y0) * k) for x, y in poly], thick * .8, spot(e.v, at), part)


def seen(cv, e, parts=('slab',)):
    on = e.parts([p for p in parts])
    for p in on.values():
        p.edge = 'l'
    return cell(cv, list(on.values()))


def shard(kind, i):
    cv = room(52, 48, 26, 26)
    e = D.Eye(cv, VIEWS['down'])
    a = TAU * i / 8
    piece(e, kind, (0, 0, 2), yaw=45 * i + 20 * kind, pitch=26 * math.sin(a + kind), roll=24 * math.cos(a))
    return seen(cv, e)


def load(row, k):
    """It lies on his shoulders; the way he faces: k eighths from the right, clockwise."""
    cv = room(56, 44, 28, 30)
    e = D.Eye(cv, VIEWS[('side', 'down-side', 'down', 'down-side-left', 'side-left', 'up-side-left', 'up', 'up-side')[k]])
    if row:                                             # two of them side by side, and his head between them: it has to be seen that it is he
        piece(e, 0, (-7, -5.6, 2), yaw=78, pitch=3, roll=-15)
        piece(e, 1, (-6, 5.6, 3), yaw=100, pitch=-4, roll=15)
    else:
        piece(e, 0, (-6, 0, 2), yaw=90, pitch=3, roll=-5)
    return seen(cv, e)


def smash(i):
    """The ground rings, its splinters fly, and the Night that was in it leaps up and falls back."""
    cv = room(112, 72, 56, 46)
    parts = []
    r = (12, 24, 34, 42, 48, 0, 0, 0)[i]
    if r:
        p = Part(cv, 'ring', edge=None, crease=False)
        for m in range(400):
            a = TAU * m / 400
            if i < 3 or int(m / 400 * 22) % (2 if i == 3 else 3) == 0:
                x, z = r * math.cos(a), .5 * r * math.sin(a)
                p.stamp(['WmmlQ'[i] * (2 if i < 2 else 1)], near(x), near(z))
        parts.append(p)
    p = Part(cv, 'leaps', edge='l')
    if i < 5:                                           # a crown of it
        high, wide = (9, 19, 22, 14, 5)[i], (10, 14, 18, 21, 22)[i]
        tips = []
        for m in range(9):
            a = math.pi * (1 - m / 8)
            k = high * (1 if m % 2 else .5) * (.55 + .45 * math.sin(a)) * (1 + .16 * math.sin(m * 5 + i))
            tips += [(wide * math.cos(a) * (1 + .16 * (m % 2)), k + 2.4 * math.sin(a), True)]
        p.fill(curve([*tips, (wide * .9, -4), (0, -.42 * wide), (-wide * .9, -4)], n=3), 'n')
    parts.append(p)
    rnd = random.Random(6)
    for n in range(13):
        a, v, up, big = TAU * (n + rnd.random() * .7) / 13, rnd.uniform(4.4, 8.2), rnd.uniform(5.5, 10), rnd.choice((2, 3, 3, 4))
        t = i + .7
        x, y, z = v * t * math.cos(a), v * t * math.sin(a), up * t - 1.45 * t * t
        if z < 0:
            if i > 6 or n % 3 == 0 and i > 5:
                continue
            z = 0
        x, y = clamp(x, -50, 50), clamp(y, -46, 40)
        p = Part(cv, 'splinters', edge='l' if n % 3 else 'Q', crease=False)
        t = n * 1.3 + i * .8
        q = [(x + big * math.cos(t + b) * c, .5 * y + z + big * .8 * math.sin(t + b) * c) for b, c in ((0, 1.1), (2, .8), (4.1, 1))]
        p.fill(q, 'n' if n % 2 else 'R' if n % 4 else 'Q')
        parts.append(p)
    return cell(cv, parts, least=())


# ---- and what is left of it: a hole in the ground, with the sky in it
def shore(rx, ry, seed, k=1.0, n=34):
    return [(rx * k * math.cos(TAU * m / n) * (1 + .09 * math.sin(3 * TAU * m / n + seed) + .05 * math.sin(7 * TAU * m / n + 2 * seed)),
             ry * k * math.sin(TAU * m / n) * (1 + .09 * math.sin(3 * TAU * m / n + seed) + .05 * math.sin(7 * TAU * m / n + 2 * seed))) for m in range(n)]


POOL = 18.0, 9.0


def pool(kind, i):
    cv = room(52, 32, 26, 16)
    k = (.42, .84, 1.12, 1.04, 1, 1, 1, 1, .86, .62, .36, .16)[i]
    seed = 1.2 + 2.6 * kind
    pts = shore(*POOL, seed, k)
    rim, p = Part(cv, 'rim', edge='m' if i < 4 else 'l', crease=False), Part(cv, 'pool', edge=None, crease=False)
    rim.fill(curve([(x * 1.0, y) for x, y in pts], n=2), 'P')
    p.fill(curve([(x * .95, y * .94 - (1.5 if k > .5 else .6)) for x, y in pts], n=2), 'n')                                                 # (one sees how thick the ground is, at its far edge)
    if 4 <= i < 8:                                      # its light goes round
        a = TAU * (i - 4) / 4 + kind
        for m in range(9):
            b = a + m * .09
            q = pts[int(b / TAU * len(pts)) % len(pts)]
            rim.dot(q[0] * .985, q[1] * .985, 'm')
    return cell(cv, [rim, p], least=((3, 'n'),))


# ---- his sword, where it comes out of them
REACH = 84.0


def blade(i, k):
    """Its middle is the pool; what one sees of it lies over the ground, and its point is up."""
    cv = room(216, 140, 108, 74)
    a = TAU * k / 16
    ux, uz = math.cos(a), -.5 * math.sin(a)
    out_ = (.36, 1, 1.05, .98, .5)[i] * REACH
    rise = 11 * out_ / REACH
    x1, z1 = ux * out_, uz * out_ + rise + 2
    long = math.hypot(x1, z1) or 1
    x, z = x1 / long, z1 / long
    left = (-z, x) if -z * -.56 + x * .62 > 0 else (z, -x)
    shown = clamp(long / (REACH * .98), .3, 1)
    broad = math.hypot(math.sin(a), .5 * math.cos(a))       # it lies as flat as the ground does: up or down the picture one sees all its breadth

    def b(t, side):
        return x * long * t + left[0] * side, z * long * t + left[1] * side
    parts = []
    if i in (1, 2):                                     # black fire goes ahead of it, and stays behind where it has been
        s = Part(cv, 'smear', edge='W')
        wide = (max(13, 19.5 * broad), max(9, 14 * broad))[i - 1]
        s.fill(curve([b(.08, 2), b(.4, wide * .72), b(.78, wide), (*b(1.02, wide * .52), True), b(.93, 0), (*b(1.02, -wide * .52), True), b(.78, -wide), b(.4, -wide * .72), b(.08, -2)], n=5), 'V')
        s.tone(curve([b(.1, 1), b(.4, wide * .5), b(.8, wide * .66), b(.9, 0), b(.8, -wide * .66), b(.4, -wide * .5), b(.1, -1)], n=5), 'B')
        parts.append(s)
    p = Part(cv, 'sword')
    w = max(6.6, 10.4 * broad)
    tip = 1 - .2 / shown
    p.fill([b(0, w * .92), b(tip, w * .84), b(1, 0), b(tip, -w * .84), b(0, -w * .92)], 'v')
    p.tone([b(0, w * 1.2), b(tip, w), b(1.01, .4), b(1.01, 0), b(tip, w * .5), b(0, w * .56)], 'x')
    p.tone([b(0, w * .56), b(tip, w * .5), b(1, .1), b(tip, w * .2), b(0, w * .22)], 'w')
    p.tone([b(0, -w * .3), b(tip, -w * .3), b(1, -.1), b(tip, -w * 1.2), b(0, -w * 1.2)], 'u')
    p.tone([b(0, w * .2), b(tip * .94, w * .15), b(tip * .97, 0), b(tip * .94, -w * .15), b(0, -w * .2)], 'q' if i != 1 else 's')
    parts.append(p)
    q = Part(cv, 'mouth', edge=None, crease=False)      # where it comes from it is dark
    q.fill(curve([(11 * math.cos(TAU * m / 12), 5.6 * math.sin(TAU * m / 12) - 1) for m in range(12)], n=2), 'n')
    ox = [(xx, yy) for xx in range(cv.w) for yy in range(cv.h) if parts[-1].mask.getpixel((xx, yy)) and (xx + .5 - cv.cx) * x + (cv.gy - .5 - yy) * z < 3]
    for xy in ox:                                       # (its root is under the ground)
        parts[-1].mask.putpixel(xy, 0)
    return cell(cv, [q, *parts], least=())


# ---- the helm in two
SHELL = [(0, 11), (3.2, 10.6), (6.2, 8), (8, 3.4), (8.4, -1.6), (7.6, -6.6), (5.6, -10), (0, -11)]                  # one half from the front: across from where it has split, and up


def helm(row, i):
    """In the air it turns over, and one sees once into it; then the one lies with its face up, and the other like a bowl."""
    cv = room(44, 40, 22, 26)
    side, lies = (1, -1)[row], i >= 4
    turn, high = ((35, 9), (112, 8), (196, 8), (286, 7), (76, 1.6), (90, 0))[i] if row == 0 else ((-28, 9), (-104, 8), (-184, 8), (-262, 7), (-104, 2.2), (-92, .6))[i]
    inside = i == 2 or lies and row
    a = math.radians(turn)

    def z(pts):
        return [(u * side * math.cos(a) - v * math.sin(a), u * side * math.sin(a) + v * math.cos(a) + high) for u, v in pts]
    p = Part(cv, 'helm', edge='o')
    p.fill(curve(z(SHELL), n=2), 'c')
    bright = -math.sin(a) * side * .62 - math.cos(a) * .56 * side                                                  # so much light falls on its side
    if not inside:
        p.tone(z([(0, 12), (5, 11), (8, 5), (5, 3.4), (0, 3.4)]), 'e' if bright > -.2 else 'd')
        p.tone(z([(0, 12), (2.4, 11.6), (3.4, 6), (1.6, 3.4), (0, 3.4)]), 'f')
        p.tone(z([(5.6, 9), (9.6, 6), (9.6, -8), (6, -12), (6.6, -4)]), 'd' if bright < 0 else 'b')
        p.tone(z([(2.6, -2), (6, -1.6), (5.4, -9), (2.6, -9.6)]), 'd')
        p.tone(z([(.6, 2.6), (7.2, 3.2), (7.2, .4), (2, -.6), (2, -9.6), (-.4, -10), (-.4, 2.6)]), 'o')            # the slot for his eyes, and half of the one that he breathes through
    else:                                               # it is hollow
        p.tone(z([(-1, 9.4), (2.6, 9), (5.6, 6), (6.6, 1), (6.4, -4), (5, -8.6), (-1, -9.6)]), 'a')
        p.tone(z([(5.4, 8), (6.6, 3), (6.8, -2), (6, -7), (4.6, -8.6), (5.6, -2), (5, 4)]), 'b')
        p.tone(z([(1.6, 2.4), (6.4, 2.8), (6.4, 1), (1.6, .6)]), 'o')
    if lies and row:                                    # and it lies on its round side, with its mouth to us
        p = Part(cv, 'helm', edge='o')
        p.fill(curve([(-11, 5.4), (-9, 1.6), (-4, -1), (4, -1), (9, 1.6), (11, 5.4), (4, 8.4), (-4, 8.4)], n=3), 'd')
        p.tone([(-12, 5), (-9, 0), (-3, -2), (-3, 3), (-8, 5)], 'e')
        p.tone([(3, -2), (12, 1), (12, 6), (6, 3)], 'b')
        p.fill(curve([(-9.6, 5.8), (-4, 7.8), (4, 7.8), (9.6, 5.8), (4, 3.6), (-4, 3.6)], n=3), 'a')
        p.line([(-10, 5.4), (-4, 3), (4, 3), (10, 5.4)], 'm')
        p.dot(-7, 4, '3')
    else:
        rim = z([(0, 10.6), (.4, 6), (0, 3.4)]) + z([(0, 3.4)])
        p.line(rim, '3' if i < 3 else 'm')
        p.line(z([(0, -9.6), (.2, -10.6)]), 'm')
    return cell(cv, [p], least=())


# ---- the field
EARTH = {'0': (52, 46, 66), '1': (68, 61, 82), '2': (82, 75, 95), '3': (94, 86, 106), '4': (111, 102, 121), '5': (134, 124, 140), '6': (158, 148, 158)}
STONE = {'0': (14, 11, 23), '1': (25, 20, 38), '2': (39, 33, 56), '3': (58, 50, 80), '4': (86, 76, 112), '5': (124, 112, 154)}
AIR = [(34, 30, 46), (43, 38, 56), (54, 48, 68), (66, 59, 80), (79, 71, 91)]


def mess(*n):
    k = 7
    for q in n:
        k = (k * 1103515245 + int(q) * 12345 + 1013) & 0x7fffffff
    return (k >> 8) % 10007 / 10007


def swell(x, y):
    return math.sin(x * .031 + y * .022 + 1) + .8 * math.sin(x * .017 - y * .051 + 2.2) + .5 * math.sin(x * .061 + y * .083)


def split(x, y):
    """How near that place is to where the ground has cracked: 0 on the line."""
    gx, gy, best = x // 34, y // 17, []
    for a in range(-2, 3):
        for b in range(-2, 3):
            sx, sy = (gx + a + .5 * ((gy + b) % 2) + .9 * mess(gx + a, gy + b, 1)) * 34, (gy + b + .95 * mess(gx + a, gy + b, 2)) * 17
            best.append(math.hypot(x - sx, (y - sy) * 2))
    best.sort()
    return best[1] - best[0]


TREES = [(18, 1.0, 1), (43, .7, 2), (196, .8, 3), (222, 1.15, 4), (61, .5, 5), (180, .46, 6)]


def tree(px, x, big, seed):
    """Far away, and bare."""
    rnd = random.Random(seed)

    def grow(x, y, a, long, thick):
        for m in range(int(long)):
            X, Y = near(x + m * math.cos(a)), near(y - m * math.sin(a))
            for t in range(thick):
                if 0 <= X + t < W and 0 <= Y < H:
                    px[X + t, Y] = (*(36, 31, 48), 255)
        if long > 3:
            for s in (-1, 1):
                grow(x + long * math.cos(a), y - long * math.sin(a), a + s * rnd.uniform(.3, .8), long * rnd.uniform(.55, .75), 1)
    grow(x, FAR + 1, math.pi / 2 + rnd.uniform(-.12, .12), 9 * big, 2 if big > .8 else 1)


BOOT = ['.111.', '11111', '11111', '11111', '.1111', '..44.', '.111.', '.111.', '..44.']
OLD = [(120 + 9 * math.sin(m * .42) * min(1, m / 5), 98 + m * 12.4, m % 2) for m in range(17)]                                                     # his steps, on his way there: the left, the right


def ground(k):
    im = Image.new('RGBA', (W, H))
    px = im.load()
    for y in range(H):
        for x in range(W):
            lip = FAR + near(1.2 * math.sin(x * .06 + 1) + .7 * math.sin(x * .17))
            if y < lip:
                hill = FAR - 9 - 4 * math.sin(x * .024 + .6) - 2 * math.sin(x * .071)
                if y >= hill:
                    c = (47, 42, 60) if y > hill + 1 else (60, 53, 74)
                else:
                    j = y / 34 * 4.6 + .7 * math.sin(x * .021 + y * .06) + .3 * math.sin(x * .05 + 2)
                    c = AIR[clamp(int(j), 0, 4)]
                px[x, y] = (*c, 255)
                continue
            s = swell(x, y)
            ch = '3' if s > .75 else '2' if s > -1.05 else '1'
            if y < lip + 2:
                ch = '4' if y == lip else '3'
            if math.sin(x * .043 + 2) + math.sin(y * .067 + x * .02) + .4 * s > -.1:                                                               # it has dried up, and cracked
                d = split(x, y)
                if d < 1.5:
                    ch = '0' if d < .7 and s < .2 else '1'
                elif split(x, y - 1) < 1.5 and y > lip + 3:
                    ch = {'1': '2', '2': '3', '3': '4'}[ch]
            px[x, y] = (*EARTH[ch], 255)
    for x, big, seed in TREES:
        tree(px, x, big, seed)
    for x, y, left in OLD:                              # one man went there
        for b, line in enumerate(BOOT):
            for a, ch in enumerate(line[::-1] if left else line):
                q = near(x + (-7 if left else 3)) + a, near(y) + b
                if ch in EARTH and q[1] < H:
                    px[q] = (*EARTH[ch], 255)
    rnd = random.Random(8)
    for n in range(64):                                 # what is left of the grass
        x, y = rnd.randrange(6, W - 6), rnd.randrange(FAR + 8, H - 2)
        if abs(x - 120) < 62 and y < GATE + 8 or any(abs(x - a) < 11 and abs(y - b) < 8 for a, b, _ in OLD):
            continue
        for m in range(rnd.choice((2, 3, 4, 5))):
            lean, high = rnd.uniform(-.7, .7), rnd.randrange(3, 7)
            for h in range(high):
                q = near(x + m * 1.6 - 3 + lean * h * h / high), y - h
                if 0 <= q[0] < W and q[1] > 0:
                    px[q] = (*EARTH['6' if h > high - 2 else '5' if h else '1'], 255)
    for n in range(26):                                 # and stones
        x, y, r = rnd.randrange(4, W - 6), rnd.randrange(FAR + 14, H - 4), rnd.choice((1.6, 2.2, 3))
        if abs(x - 120) < 56 and y < GATE + 6 or any(abs(x - a) < 11 and abs(y - b) < 8 for a, b, _ in OLD):
            continue
        for a in range(-4, 5):
            for b in range(-3, 4):
                if math.hypot(a / 1.4, b) < r and 0 <= x + a < W and 0 <= y + b < H:
                    px[x + a, y + b] = (*EARTH['5' if a + b < -r * .7 else '4' if a + b < r * .4 else '1'], 255)
    if k == 0:                                          # what light there is comes out of the gate
        for y in range(GATE - 3, GATE + 40):
            for x in range(50, 190):
                d = math.hypot((x - 120) / (24 + (y - GATE) * .8), (y - GATE) / 36) + .07 * math.sin(x * .19 + y * .1) + .05 * math.sin(x * .43 - y * .3)
                if d < 1:
                    r, g, b, _ = px[x, y]
                    much = 1 if d < .45 else .62 if d < .74 else .3
                    px[x, y] = (near(r * (1 - .1 * much)), near(g * (1 - .13 * much)), min(255, near(b * (1 + .17 * much))), 255)
    gate(im, k)
    return im


def gate(im, k):
    """Black stone, older than the field: two that stand, one that lies on them. It has a sun on it, and that has gone down."""
    cv = Canvas(W, H + 40, 0, H)
    ink = {**{a: STONE[b] for a, b in zip('abcdef', '012345')}, 'n': NIGHT, 'l': PAL['l'], 'm': PAL['m'], 'o': (9, 7, 16), 'P': PAL['P'], 'Q': PAL['Q']}

    def z(pts):
        return [(x, H - y) for x, y in pts]
    parts = []
    if k == 0:
        p = Part(cv, 'mouth', edge='l', crease=False)
        p.fill(z([(94, 90), (92, 60), (95, 34), (97, 18), (143, 18), (146, 36), (148, 62), (146, 90)]), 'n')
        parts.append(p)
        p = Part(cv, 'spill', edge='l', crease=False)
        p.fill(curve(z([(90, 88), (102, 84), (138, 84), (151, 88), (146, 93), (132, 95), (124, 98), (112, 95), (98, 94)]), n=4), 'n')
        parts.append(p)

    def stone(name, whole, lights):
        p = Part(cv, name, edge='o')
        p.fill(z(whole), 'c')
        for ch, pts in lights:
            p.tone(z(pts), ch)
        parts.append(p)
        return p
    left = stone('left', [(69, 92), (72, 64), (70, 40), (76, 14), (95, 13), (98, 38), (95, 62), (98, 92)],
                 [('d', [(66, 94), (70, 62), (67, 40), (74, 10), (84, 10), (80, 40), (83, 62), (79, 94)]), ('e', [(66, 60), (69, 40), (73, 10), (77, 10), (73, 40), (75, 58), (70, 64)]), ('b', [(92, 10), (89, 40), (92, 64), (90, 94), (101, 94), (101, 10)]),
                  ('b', [(79, 94), (83, 80), (91, 76), (91, 94)])])
    right = stone('right', [(143, 92), (146, 62), (142, 38), (145, 13), (164, 14), (170, 42), (167, 66), (172, 92)],
                  [('d', [(140, 94), (143, 62), (139, 38), (142, 10), (150, 10), (148, 38), (152, 64), (149, 94)]), ('e', [(140, 38), (143, 12), (146, 12), (144, 38), (147, 62), (143, 62)]), ('b', [(160, 10), (161, 42), (158, 66), (162, 94), (176, 94), (176, 10)]),
                   ('a', [(166, 40), (163, 66), (168, 94), (176, 94), (176, 40)])])
    for p, lines in ((left, [[(80, 30), (86, 36), (83, 46), (90, 52)], [(74, 70), (81, 74), (80, 84)]]), (right, [[(156, 24), (152, 34), (158, 42)], [(150, 70), (157, 72), (161, 80), (156, 88)]])):
        for ln in lines:
            p.line(z(ln), 'a')
    top = stone('lintel', [(60, 20), (57, 9), (64, 2), (92, 3), (112, -1), (150, 1), (176, 4), (184, 11), (180, 21), (150, 19), (122, 22), (90, 19)],
                [('d', [(54, 12), (56, -4), (190, -4), (188, 8), (150, 7), (112, 6), (90, 10), (66, 9)]), ('e', [(54, 6), (56, -6), (170, -6), (168, 3), (112, 2), (92, 6), (66, 5)]), ('b', [(56, 22), (90, 15), (122, 18), (150, 15), (184, 16), (184, 26), (56, 26)])])
    for ln in ([(134, 0), (131, 7), (136, 12), (132, 21)], [(76, 3), (79, 10), (75, 19)]):
        top.line(z(ln), 'a')
    for m in range(26):                                 # the sun on it is carved, and it hangs down
        a = math.pi * m / 25
        top.dot(108 + 7 * math.cos(a), H - (8 + 5 * math.sin(a)), 'b')
        top.dot(108 + 7 * math.cos(a), H - (9 + 5 * math.sin(a)), 'e')
    for a in (0, .52, 1.05, 1.57, 2.09, 2.62, 3.14):
        for r in (9, 10):
            top.dot(108 + r * math.cos(a), H - (8 + .72 * r * math.sin(a)), 'b')
    for x, y, r in ((64, 92, 5), (76, 95, 3.4), (175, 93, 4.6), (166, 96, 3), (182, 95, 2.6), (99, 94, 2.6)):                                            # what has come off it
        p = Part(cv, 'rubble', edge='o')
        p.fill(z([(x - r * 1.2, y + r * .5), (x - r * .9, y - r * .6), (x + r * .1, y - r), (x + r * 1.1, y - r * .2), (x + r, y + r * .6)]), 'c')
        p.tone(z([(x - r * 1.4, y - r * .1), (x - r * .9, y - r), (x + r * .2, y - r * 1.4), (x + r * .3, y - r * .4), (x - r * .3, y)]), 'e')
        parts.append(p)
    got = flat(compose(parts, {**{a: b for a, b in zip('bcdef', 'aabcd')}, 'a': 'o', 'n': 'n', 'l': 'l'}, least=()), ink).crop((0, 0, W, H))
    im.alpha_composite(got)
    window(im)


# ---- his page, and his words
def six():
    """What he found out too late: six pairs of footprints, round one light."""
    lines = [lesson.arc(13, 13, 2.6, 0, 360, n=10)]
    for m in range(6):
        a = TAU * m / 6                                      # (as they lie on the field: none of them behind him)
        x, y = 13 + 10.4 * math.cos(a), 13 + 10.4 * math.sin(a)
        for s in (-1, 1):
            u = x - s * 1.7 * math.sin(a), y + s * 1.7 * math.cos(a)
            lines.append([(u[0] + 1.3 * math.cos(a), u[1] + 1.3 * math.sin(a)), (u[0] - 1.6 * math.cos(a), u[1] - 1.6 * math.sin(a))])
    return lines


def page(i):
    lesson.LESSONS.append(six())
    try:
        return lesson.page(len(lesson.LESSONS) - 1, i)
    finally:
        lesson.LESSONS.pop()


MORE = {'M': ['#...#', '##.##', '#.#.#', '#.#.#', '#...#', '#...#', '#...#'], 'V': ['#...#', '#...#', '#...#', '.#.#.', '.#.#.', '..#..', '..#..'], '-': ['..', '..', '..', '##', '..', '..', '..'], "'": ['#', '#', '.', '.', '.', '.', '.'],
        '!': ['#', '#', '#', '#', '#', '.', '#']}
SPOKEN = "ACDEFGHIKLMNOPRSTUVWY.,?'-!"


def word(row, i):
    lesson.LETTERS.update(MORE)
    return lesson.word(SPOKEN[i], bool(row))


ROWS = {
    'ground': [[(ground, k)] for k in range(2)],
    'stars': [[(stars, i) for i in range(6)]],
    'shard': [[(shard, r, i) for i in range(8)] for r in range(3)],
    'smash': [[(smash, i) for i in range(8)]],
    'pool': [[(pool, r, i) for i in range(12)] for r in range(2)],
    'blade': [[(blade, i, k) for k in range(16)] for i in range(5)],
    'load': [[(load, r, k) for k in range(8)] for r in range(2)],
    'helm': [[(helm, r, i) for i in range(6)] for r in range(2)],
    'page': [[(page, i) for i in range(6)]],
    'word': [[(word, r, i) for i in range(len(SPOKEN))] for r in range(2)],
}


def drawn(job):
    fn, *args = job
    return fn(*args)


def build(names):
    with ProcessPoolExecutor() as ex:
        done = {n: [ex.submit(drawn, job) for row in ROWS[n] for job in row] for n in names}
        for n in names:
            ims = iter([f.result() for f in done[n]])
            rows = [[next(ims) for _ in row] for row in ROWS[n]]
            w, h = max(im.width for row in rows for im in row), max(im.height for row in rows for im in row)
            sheet = Image.new('RGBA', (w * max(map(len, rows)), h * len(rows)))
            for j, row in enumerate(rows):
                for i, im in enumerate(row):
                    sheet.paste(im, (i * w, j * h))
            path = out('sprites', 'enemies', f'keeper-21-{n}.png')
            sheet.save(path)
            print('wrote', os.path.relpath(path), sheet.size, 'cells', (w, h))


if __name__ == '__main__':
    build([a for a in sys.argv[1:] if a in ROWS] or list(ROWS))
