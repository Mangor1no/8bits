"""What the Hollow Keeper's fight is played with, for the game (game/scripts/actors/hollow_keeper.gd, burden.gd) and the preview page (page/js/combat-gate.js). From art/src:

    python3 -m handdrawn.hollowkeeper.things [sheet ...]      writes art/sprites/enemies/keeper-21-<sheet>.png

    ground    the dead field, 800 x 400, one below the other (field.py): the Hollow Gate at its far edge, full of the Night; and at the end, with nothing in it
    stars     the Night itself, 256 x 256, and it goes on over every edge: 2 it twinkles; then the stars go out (3), and at last there are none
    shard     what breaks off it: 8 it turns as it falls, one kind a row (3); and two that are only splinters
    smash     8 it comes down, and nobody has caught it; and a splinter, a row below
    pool      what is left of it on the ground, one kind a row (2): 4 it runs out, 4 it lies, 4 it dries up; and then only their insides, a row each: where several lie in a line those go over all rims, and it is one crack
    blade     his sword, as it comes up out of the Night: sixteen ways, from the right clockwise; rows: its point, all of it, a little further, it stands, it goes back
    sweep     what his cut leaves in the air, eight ways, one below the other: 5 as he cuts, 5 as he cuts back
    quake     the field, where all that he carries comes down on one foot of his; 8 drawings; rows: 44 px, 92 px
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
from . import field
from .palette import DARK, PAL
from .skeleton import clamp, heading, near
from .views import VIEWS

TAU = math.tau
RIM = 14                                            # px of canvas round a cell, so that the pen has room at its edges
NIGHT = PAL['n']


def mess(*n):
    k = 7
    for q in n:
        k = (k * 1103515245 + int(q) * 12345 + 1013) & 0x7fffffff
    return (k >> 8) % 10007 / 10007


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
PIECES = [(k, .92) for k in (0, 4, 1)] + [(4, .5), (0, .4)]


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


def smash(small, i):
    """The ground rings, its splinters fly, and the Night that was in it leaps up and falls back."""
    cv = room(112, 72, 56, 46)
    parts, K = [], .5 if small else 1
    r = (12, 24, 34, 42, 48, 0, 0, 0)[i] * K
    if r:
        p = Part(cv, 'ring', edge=None, crease=False)
        for m in range(400):
            a = TAU * m / 400
            if i < 3 or int(m / 400 * (12 if small else 22)) % (2 if i == 3 else 3) == 0:
                x, z = r * math.cos(a), .5 * r * math.sin(a)
                p.stamp(['WmmlQ'[i] * (2 if i < 2 and not small else 1)], near(x), near(z))
        parts.append(p)
    p = Part(cv, 'leaps', edge='l')
    if i < 5:                                           # a crown of it
        high, wide = (9, 19, 22, 14, 5)[i] * (.62 if small else 1), (10, 14, 18, 21, 22)[i] * (.52 if small else 1)
        tips, n = [], 5 if small else 9
        for m in range(n):
            a = math.pi * (1 - m / (n - 1))
            k = high * (1 if m % 2 else .5) * (.55 + .45 * math.sin(a)) * (1 + .16 * math.sin(m * 5 + i))
            tips += [(wide * math.cos(a) * (1 + .16 * (m % 2)), k + 2.4 * math.sin(a), True)]
        p.fill(curve([*tips, (wide * .9, -4 * K), (0, -.42 * wide), (-wide * .9, -4 * K)], n=3), 'n')
    parts.append(p)
    rnd = random.Random(6)
    for n in range(7 if small else 13):
        a, v, up, big = TAU * (n + rnd.random() * .7) / (7 if small else 13), rnd.uniform(4.4, 8.2) * (.6 if small else 1), rnd.uniform(5.5, 10) * (.7 if small else 1), rnd.choice((2, 3, 3, 4)) * (.8 if small else 1)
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


POOL = 26.0, 13.0


def pool(kind, i, inside=False):
    cv = room(72, 44, 36, 22)
    k = (.42, .84, 1.1, 1.04, 1, 1, 1, 1, .86, .62, .36, .16)[i]
    seed = 1.2 + 2.6 * kind
    pts = shore(*POOL, seed, k, n=44)
    rim, p = Part(cv, 'rim', edge='m' if i < 4 else 'l', crease=False), Part(cv, 'pool', edge=None, crease=False)
    rim.fill(curve([(x * 1.0, y) for x, y in pts], n=2), 'P')
    p.fill(curve([(x * .955, y * .94 - (1.6 if k > .5 else .6)) for x, y in pts], n=2), 'n')                                                # (one sees how thick the ground is, at its far edge)
    if 4 <= i < 8:                                      # its light goes round
        a = TAU * (i - 4) / 4 + kind
        for m in range(12):
            b = a + m * .07
            q = pts[int(b / TAU * len(pts)) % len(pts)]
            rim.dot(q[0] * .985, q[1] * .985, 'm')
    return cell(cv, [p] if inside else [rim, p], least=((3, 'n'),))


# ---- his sword, where it comes out of them
REACH, BROAD = 47.0, 3.3                            # px: as long and as broad as the one in his hand


def blade(i, k):
    """Its middle is where it comes up; what one sees of it lies over the ground, that way, and its point is up."""
    cv = room(132, 104, 66, 66)
    a = TAU * k / 16
    out_ = (.4, 1.04, 1.1, 1, .5)[i] * REACH
    steep = math.radians(40 + 28 * max(0, math.sin(a)))     # (one that points at us would be a stump: it stands up)
    x1, z1 = math.cos(a) * math.cos(steep) * out_, (-.5 * math.sin(a) * math.cos(steep) + .87 * math.sin(steep)) * out_
    long = math.hypot(x1, z1) or 1
    x, z = x1 / long, z1 / long
    left = (-z, x) if -z * -.56 + x * .62 > 0 else (z, -x)

    def b(t, side):
        return x * long * t + left[0] * side, z * long * t + left[1] * side
    parts = []
    if i in (1, 2):                                     # black fire goes up with it
        s = Part(cv, 'smear', edge='W')
        wide = (9.5, 7)[i - 1]
        s.fill(curve([b(-.02, 6), b(.3, wide), (*b(.74, wide * 1.12), True), b(.7, wide * .4), (*b(1.12, 1.4), True), b(.8, -wide * .5), (*b(.9, -wide * 1.05), True), b(.34, -wide), b(-.02, -6)], n=4), 'V')
        s.tone(curve([b(0, 4), b(.3, wide * .6), b(.62, wide * .5), b(.9, 0), b(.62, -wide * .6), b(.3, -wide * .6), b(0, -4)], n=4), 'B')
        parts.append(s)
    p = Part(cv, 'sword')
    w = BROAD + .5
    tip = 1 - 8 / max(16, long)
    p.fill([b(-.04, w), b(tip, w * .84), b(1, 0), b(tip, -w * .84), b(-.04, -w)], 'v')
    p.tone([b(-.04, w * 1.3), b(tip, w * 1.1), b(1.01, .4), b(1.01, 0), b(tip, w * .5), b(-.04, w * .56)], 'x')
    p.tone([b(-.04, w * .56), b(tip, w * .5), b(1, .1), b(tip, w * .2), b(-.04, w * .2)], 'w')
    p.tone([b(-.04, -w * .34), b(tip, -w * .34), b(1, -.1), b(tip, -w * 1.3), b(-.04, -w * 1.3)], 'u')
    if i in (1, 2, 3):
        p.tone([b(0, .6), b(tip * .9, .5), b(tip * .94, 0), b(tip * .9, -.5), b(0, -.6)], 's' if i == 1 else 'q')
    parts.append(p)
    q = Part(cv, 'mouth', edge='l', crease=False)       # where it comes from the ground has broken, and it is dark in there
    q.fill([(9.4 * c * math.cos(TAU * m / 11), 4.7 * c * math.sin(TAU * m / 11) - 1) for m, c in enumerate((1.1, .74, 1, .8, 1.16, .78, 1.05, .72, 1.12, .84, .96))], 'n')
    for xx in range(cv.w):                              # (its root is under the ground)
        for yy in range(cv.h):
            X, Z = xx + .5 - cv.cx, cv.gy - .5 - yy
            for m in parts:
                if m.mask.getpixel((xx, yy)) and Z < -1.6 * math.sqrt(max(0, 1 - (X / 9) ** 2)) - (0 if abs(X) < 9 else -3):
                    m.mask.putpixel((xx, yy), 0)
    return cell(cv, [q, *parts], least=())


# ---- what his cut leaves in the air
SWEEP, ROUND, LIES = 100, 75, .62                   # px over the ground; degrees to each side; so flat lies the ground there
FRONTS = (-.12, .5), (-.06, .9), (.08, 1.03), (.2, 1.04), (.34, 1.04)                      # where on its way it begins, and how far it has come
DEEP = 78, 80, 66, 48, 30


def splits(x, y, w, h, seed):
    """Which piece of it that place is on, and how far from where that ends."""
    gx, gy, best = int(x // w), int(y // h), []
    for a in range(-2, 3):
        for b in range(-2, 3):
            sx, sy = (gx + a + mess(gx + a, gy + b, seed)) * w, (gy + b + mess(gx + a, gy + b, seed + 1)) * h
            best.append((math.hypot(x - sx, (y - sy) * w / h), gx + a, gy + b))
    best.sort()
    return (best[0][1], best[0][2]), best[1][0] - best[0][0]


def sweep(k, back, i):
    """It tears the air open, from his right to his left (and back again): black fire along its edge, and behind that one looks into the Night. Then it breaks, as all of it does."""
    w, h, cx, cy = 232, 152, 116, 80
    im = Image.new('RGBA', (w, h))
    way, half, (t0, t1), deep = TAU * k / 8, math.radians(ROUND), FRONTS[i], DEEP[i]
    rnd = random.Random(k * 5 + back)
    licks, at = [], .02
    while at < 1:                                       # tongues that stand off its edge, and lean back
        licks.append((at, rnd.choice((5, 7, 10, 11.5)), rnd.uniform(.022, .034)))
        at += rnd.uniform(.05, .11)
    there = {}
    for y in range(h):
        for x in range(w):
            gx, gy = x + .5 - cx, (y + .5 - cy) / LIES
            r = math.hypot(gx, gy)
            if r > SWEEP + 11 or r < 12:
                continue
            a = (math.atan2(gy, gx) - way + math.pi) % TAU - math.pi
            u = (1 + (a if back else -a) / half) / 2
            v = (u - t0) / (t1 - t0)
            if not 0 <= u <= 1 or not 0 <= v <= 1:
                continue
            body = deep * v ** .75 * (min(1, (1 - v) / .05 + .9) if i < 2 else min(1, (1 - v) / .3 + .25))
            d = SWEEP - 8 - r
            if d < 0:                                   # its edge burns
                for p, long, wide in licks if i < 4 else ():
                    q = -d / (long * min(1, v * 2.4 + .1))
                    if q < 1 and abs(u - p + q * q * .075) < wide * (1 - q) ** .7:
                        there[x, y] = 'V' if q > .25 else 'B'
                        break
                continue
            if d > body:
                continue
            if i >= 2:
                piece, gap = splits(gx + 400, gy + 400, 19 + 2 * i, 19 + 2 * i, 3 + k)
                if gap < (0, 0, 1.4, 4.6, 8)[i] or i > 2 and mess(*piece, 9) < (.18, .5)[i - 3]:
                    continue
            there[x, y] = 'X' if d < 1.6 and v > .25 and i < 3 else 'W' if d < 3.4 and i < 4 else 'V' if d < 6.6 * (.4 + .6 * v) and i < 3 else 'W' if body - d < 1.8 and i < 3 else 'n'
    px = im.load()
    for (x, y), ch in there.items():
        if ch in 'nV' and any((x + p, y + q) not in there for p, q in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            ch = 'W' if i < 3 else 'l' if i == 3 else 'R'
        px[x, y] = (*PAL[ch], 255)
    return window(im)


# ---- his foot, with all that weighs on him
BREAKS = 44, 92                                     # px over the ground


def quake(k, i):
    """The field breaks up along lines that were in it: slab by slab it leaps, those further out later, and between them one sees into the Night. They fall back into their places; the cracks stay."""
    w, h, cx, cy, far, size = 232, 152, 116, 98, BREAKS[k], (17, 25)[k]
    im = Image.new('RGBA', (w, h))
    px, cells = im.load(), {}
    for y in range(cy - far // 2 - 14, cy + far // 2 + 15):
        for x in range(cx - far - 14, cx + far + 14):
            piece, gap = splits(x + .5 - cx + 400, (y + .5 - cy) * 2 + 400, size, size, 5 + k)
            cells.setdefault(piece, []).append((x, y, gap))

    def put(x, y, ch):
        if 0 <= x < w and 0 <= y < h:
            px[x, y] = (*PAL[ch], 255)
    slabs, open_ = [], set()
    for piece, all_ in cells.items():
        mx, my = sum(q[0] for q in all_) / len(all_) - cx, (sum(q[1] for q in all_) / len(all_) - cy) * 2
        r = math.hypot(mx, my) / far
        if r > .93:
            continue
        t = i + .6 - 2.3 * r                            # (its own time)
        up = (13, 23)[k] * (.7 + .7 * mess(*piece, 31)) * math.sin(math.pi * clamp(t / 4.8, 0, 1)) * (.3 + .8 * math.sin(math.pi * .85 * r))                  # (round him, and not so much where he stands)
        if t > 0:
            slabs.append((my, mx, all_, up, t))
        if up > 1:
            open_ |= {(x, y) for x, y, _ in all_}
    for x, y in open_:                                  # what is under it
        put(x, y, 'n')
    for x, y in open_:
        if any((x + a, y + b) not in open_ for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            put(x, y, 'X' if i < 1 else 'W' if i < 3 else 'l')
    for my, mx, all_, up, t in sorted(slabs, key=lambda q: q[0]):
        if up <= 1:                                     # it lies there again, a little askew
            for x, y, gap in all_:
                if gap < (1.5 if i < 7 else .9):
                    put(x, y, 'n' if i < 7 else 'P')
                elif gap < 2.6 and mess(x // 5, y // 3, 2) < .6:
                    put(x, y, '&' if (x - cx - mx) + (y - cy - my / 2) < 0 else '#')
            continue
        d = math.hypot(mx, my) or 1
        lean = up * .9 / size * (1 if t < 3 else .5)
        own, top = {(x, y) for x, y, gap in all_ if gap > 1.4}, set()

        def lifted(x, y):                               # (its inner edge goes up first)
            return y - near(up - lean * ((x - cx - mx) * mx + ((y - cy) * 2 - my) * my) / d)
        for x, y in own:
            to = lifted(x, y)
            top |= {(x, q) for q in range(to, max(to + 1, lifted(x, y + 1) if (x, y + 1) in own else 0))}
        rows = {}
        for x, y in top:
            rows.setdefault(x, []).append(y)
        for x, ys in rows.items():                      # how thick it is
            for q in range(1, 6):
                put(x, max(ys) + q, 'o' if q == 5 else ('W' if i < 3 else 'Q') if q == 4 and up > 5 and i < 5 else '@')
        flat_ = '$' if mx * .6 + my * .8 > 0 else '#'   # (tipped towards the light, or away from it)
        edge_on = sum(max(ys) - min(ys) + 1 for ys in rows.values()) < 3.4 * len(rows)
        for x, ys in rows.items():
            for y in range(min(ys), max(ys) + 1):
                put(x, y, '&' if y == min(ys) or (x - 1) not in rows and not edge_on else '@' if edge_on or y == max(ys) or (x + 1) not in rows else flat_)
    rnd = random.Random(9 + k)
    for n in range((12, 30)[k]):                        # crumbs of it, and splinters of the Night
        a, v, high = TAU * (n + rnd.random() * .7) / (12, 30)[k], rnd.uniform(.08, .2) * far, rnd.uniform(6, 11) * (.8 + .25 * k)
        t, b = i + .5, rnd.choice((1, 2, 2, 3))
        x, y, z = v * t * math.cos(a), v * t * math.sin(a), high * t - 1.5 * t * t
        if z < 0 or math.hypot(x, y) > far * 1.1:
            continue
        for q in range(b):
            for p in range(b):
                put(near(cx + x) + p, near(cy + .5 * y - z) + q, ('m' if p + q == 0 else 'R' if p + q < b else 'Q') if n % 2 else ('&' if q == 0 else '#'))
    return window(im)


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
    'ground': [[(field.ground, k)] for k in range(2)],
    'stars': [[(stars, i) for i in range(6)]],
    'shard': [[(shard, r, i) for i in range(8)] for r in range(5)],
    'smash': [[(smash, r, i) for i in range(8)] for r in range(2)],
    'pool': [[(pool, r % 2, i, r > 1) for i in range(12)] for r in range(4)],
    'blade': [[(blade, i, k) for k in range(16)] for i in range(5)],
    'sweep': [[(sweep, k, b, i) for b in range(2) for i in range(5)] for k in range(8)],
    'quake': [[(quake, k, i) for i in range(8)] for k in range(2)],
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
