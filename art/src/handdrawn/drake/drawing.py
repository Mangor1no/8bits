"""How the Magma Drake is drawn. All of it is solids laid out once (lib/plate.py) and seen from all eight sides (scorpion/drawing.Eye). What isn't its own is basalt: six-sided
columns, dull and plum, and a crust in big plates; between them the lava shows. What is its own is hide, wine-dark, with a paler belly in bands, two rows of glowing spots along
its back, and the wings. Its eyes, its teeth and its claws are placed by the pixel."""
import math

from handdrawn.scorpion import drawing as glass
from handdrawn.sentinel.drawing import spot
from lib.pen import AROUND, Canvas, Part, compose, curve, flat, patches, ribbon
from lib.plate import Frame, along, cross, dot, look, ring, step, unit

from .palette import DARK, PAL
from .skeleton import DEPTH, clamp, mix, near

W, H, CX, GY = 224, 200, 112, 140                   # the cell, its middle and the ground row under it
TAU = math.tau
SIDE = {1: 'right', -1: 'left'}
PAIR = {1: 'fore', -1: 'hind'}
HOT = 'BCDEFGHI'


def canvas():
    return Canvas(W, H, CX, GY)


class Eye(glass.Eye):
    dark = DARK
    deep = dict(zip('gfedcbutsrqji54321zyxw', 'edcbbatsrqpih43211yxwv'))
    k = 1.0                                         # px for a unit,
    head = 1.0                                      # and for one of its head
    view = None

    def depth(self, q):
        return -self.v.s * q[0] + self.v.c * q[1] + DEPTH * q[2]


def big(e, q):
    return tuple(v * e.k for v in q)


def loft(e, f, rings, snap=None, caps=True, hard=True, placed=None, inside=False):
    world = placed or [[f(*p) for p in r] for r in rings]
    return look(e.v, f, rings, DEPTH, spot(e.v, big(e, f.o)) if snap is None else snap, hard=hard, caps=caps, inside=inside, placed=[[big(e, q) for q in r] for r in world])


def lathe(rows, n=12):
    """Rings along an axis: rows of (t, radius) or (t, front, back, side)."""
    return [ring(r[0], *(r[1:] if len(r) > 2 else (r[1],) * 3), n=n) for r in rows]


def rod(e, a, b, rows, snap, front=(0, 0, 1), n=10, hard=False):
    d = math.dist(a, b)
    return loft(e, along(a, b, front), lathe([(r[0] * d, *r[1:]) for r in rows], n), snap, hard=hard)


def ball(e, q, r, snap):
    return loft(e, Frame(q), lathe([(r * math.sin(math.radians(a)), max(.3, r * math.cos(math.radians(a)))) for a in (-80, -52, -24, 0, 24, 52, 80)]), snap, hard=False)


def lying(f):
    """The same frame, its rings along the way it points: their 0 degrees is up, their 90 its left."""
    return Frame(f.o, f.u, tuple(-q for q in f.r), f.f)


def tube(e, stations, snap, n=18):
    """A body along a line: stations of (where its middle is, which way is up there, which way is right, how far up, down and to each side). What a painter gets: a: 0 its top, 90 its
    left; t: how far along it that is."""
    rings, placed, t = [], [], 0.0
    wheel = [(math.cos(TAU * i / n), math.sin(TAU * i / n)) for i in range(n)]
    for i, (o, u, r, up, down, wide) in enumerate(stations):
        if i:
            t += math.dist(o, stations[i - 1][0])
        rings.append([(c, s, t) for c, s in wheel])
        placed.append([tuple(o[k] + (up if c >= 0 else down) * c * u[k] - wide * s * r[k] for k in range(3)) for c, s in wheel])
    return loft(e, Frame(stations[0][0]), rings, snap, hard=False, placed=placed)


# ---- what it is made of
def cell(u, w, size, seed=0):
    """Which plate of its crust lies there (u, w: along it and round it), and how far that is from the crack at its edge."""
    i, j = math.floor(u / size), math.floor(w / size)
    best = []
    for a in (i - 1, i, i + 1):
        for b in (j - 1, j, j + 1):
            h = (a * 374761393 + b * 668265263 + seed * 69069) & 0xffffffff
            h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff
            x, y = (a + .5 + ((h >> 4 & 255) / 255 - .5) * .7) * size, (b + .5 + ((h >> 12 & 255) / 255 - .5) * .7) * size
            best.append((math.hypot(u - x, w - y), h >> 20 & 255))
    best.sort()
    return best[0][1], best[1][0] - best[0][0]


def lava(k):
    """How bright: 0 cold, 7 white."""
    return HOT[clamp(int(k), 0, 7)]


BASALT = -.2, .26, .62, .9


def rock(s, dim=0, at=BASALT):
    return 'abcde'[clamp(step(s.light, *at) - dim, 0, 4)]


def crust(pose, s, u, w, seed=0, size=11.0, dim=0):
    """Its coat where it lies close: cooled lava in big plates, and in the cracks between them it is still hot."""
    who, edge = cell(u, w, size, seed)
    wide = .95 + 1.3 * pose.crack
    if edge < wide:
        k = 3.1 * pose.heat + 2.6 * pose.crack + (edge < .5) * (.9 if pose.heat > .3 else 0) - (s.light < -.3)
        return lava(k) if k >= 1 else 'o'
    if edge < wide + 1 and pose.heat > .2 and s.light < .5:
        return 'C'                                  # (they glow on its edges)
    return rock(s, dim + (who % 5 == 0 and s.light < .8))


HIDE = -.34, .1, .52, .84


def skin(pose, s, a, u, seed=0, belly=118, bands=4.6, dim=0, back=0):
    """Its own hide. a: how far round it, 0 its back; u: how far along it."""
    if belly and abs(a) > belly + 5 * math.sin(u * .5):
        k = step(s.light, -.5, -.12, .3, .7)
        return '12345'[clamp(k + (pose.fire > .5) - (u % bands < 1.1), 0, 4)]
    if back and abs(a) < back + 7 * math.sin(u * .42):
        return 'hhij'[clamp(step(s.light, .1, .5, .86) - dim, 0, 3)]
    return 'pqrst'[clamp(step(s.light, *HIDE) - dim, 0, 4)]


def coat(pose, s, u, w, seed=0, dim=0, size=11.0, a=None, belly=0):
    """Whichever of the two it wears there."""
    if pose.coat:
        return crust(pose, s, u, w, seed, size, dim)
    return skin(pose, s, s.a if a is None else a, u, seed, belly, dim=dim)


def edged(px, seen, on='bcd', to='cde', least=5):
    """Where a flat side begins that looks to the light it has a lighter edge."""
    edge = {q for q, s in seen.items() if s.light > .2 and any(o and dot(o.n, s.n) < .93 for o in (seen.get((q[0], q[1] + 1)), seen.get((q[0] - 1, q[1]))))}
    for line in patches(edge, AROUND):
        if len(line) >= least:
            for q in line:
                if px[q] in on:
                    px[q] = to[on.index(px[q])]
    return px


def column(e, pose, name, f, r, foot, top, seed=0, hot=0.0, dim=0, snap=None):
    """One basalt column along f's up: six sides, a bevelled head, a joint or two across it, and at its foot it is still hot."""
    turn = math.radians(12 + 23 * seed)
    ring_ = [(math.cos(turn + TAU * i / 6), math.sin(turn + TAU * i / 6)) for i in range(6)]
    rings = [[(r * k * c, r * k * s, t) for c, s in ring_] for t, k in ((foot, 1), (top - 1.2, 1), (top, .86))]
    seen = loft(e, f, rings, snap)
    px = {}
    joints = [foot + (top - foot) * q for q in ((.46, .8) if seed % 2 else (.62,))]
    for q, s in seen.items():
        lit = step(s.light, -.2, .22, .58)
        if s.cap == 1:
            ch = 'def'[step(s.light, .5, .78)]
        elif s.t < hot and pose.heat > .1:
            ch = lava(pose.heat * (3.6 - 2.6 * max(0, s.t - foot) / max(.1, hot - foot)) + .6)
        else:
            ch = 'abcd'[clamp(lit - dim, 0, 3)]
            if top - foot > 15 and any(j < s.t < j + 1 for j in joints) and pose.crack < .1:
                ch = {'d': 'b', 'c': 'a', 'b': 'a'}.get(ch, ch)
        if pose.crack > .1 and not s.cap and cell(s.t + 7 * seed, s.a / 9, 9, seed)[1] < 1.6 * pose.crack:
            ch = lava(3 + 4 * pose.crack)
        px[q] = ch
    e.lay(name, seen, px)
    return seen


# ---- its body
def between(a, b, k):
    """A frame part of the way from one to the other."""
    f = unit(mix(a.f, b.f, k))
    u = mix(a.u, b.u, k)
    d = dot(u, f)
    u = unit(tuple(p - d * q for p, q in zip(u, f)))
    return Frame(mix(a.o, b.o, k), f, cross(u, f), u)


GIRTH = {1: ((-13, 3, 3.4, 4), (-10.4, 7.6, 7, 9), (-3, 11, 10, 13.6), None, (1, 12.4, 11.6, 15.4), (8, 11, 10.4, 13), (13.6, 8, 8, 9)),
         0: ((-12, 2.6, 3, 3.6), (-9.6, 6.4, 6, 7.4), (-3, 9, 8.4, 10.8), None, (1, 9.8, 9.8, 12), (8, 9, 9, 10.4), (13.6, 7, 7, 7.6))}          # along its hips, then its chest: (how far on, up, down, to each side)
BARREL = {1: (13, 13, 16.6), 0: (9.6, 10.4, 11.6)}  # and in the middle


def body(e, pose):
    h, c, b = pose.hips(), pose.chest(), pose.back()
    snap = spot(e.v, big(e, pose.body().o))
    e.snap = snap
    k = 1 + (.06 if pose.coat else .09) * pose.swell
    stations = []
    for i, row in enumerate(GIRTH[pose.coat]):
        if row is None:
            up, down, wide = BARREL[pose.coat]
            s = pose.swell if pose.coat else pose.swell * 1.7                                   # (out of its coat it fills up like a balloon)
            stations.append((b.o, b.u, b.r, up * (1 + .05 * s), down * (1 + .13 * s), wide * (1 + .1 * s)))
            continue
        t, up, down, wide = row
        g = h if i < 3 else c
        stations.append((g(t, 0, 0), g.u, g.r, up * k, down * k, wide * k))
    seen = tube(e, stations, snap)

    def paint(s):
        a = s.a                                     # (its left is the plus side)
        if pose.coat:
            if abs(a) > 126:
                return lava(1.3 + 1.6 * pose.heat + step(s.light, -.2)) if s.t % 5 > 1 else 'B' if pose.heat > .1 else 'o'
            if abs(a) < 52 and 6 < s.t < 46:        # under the mountain it is still molten
                return lava(4.4 * pose.heat + 2 * pose.crack - abs(a) / 40) if pose.heat > .05 else 'o'
            return crust(pose, s, s.t, a / 57.3 * 14, 3)
        return skin(pose, s, a, s.t, back=54)
    e.lay('body', seen, paint)
    if pose.coat and 'mountain' not in pose.gone:
        mountain(e, pose, b)
    if not pose.coat:
        spots(e, pose, stations)
        ridge(e, pose, b)


# the mountain on its back: (f, r) where a column stands, how high it goes, how thick it is, how far it leans on and to its right
MOUNTAIN = [(6.4, 1.2, 28, 5.4, 6, 2), (-2.6, -1.2, 42, 6.4, 2, -2), (-12, 1.4, 47, 6.4, -5, 2), (-21, -1, 32, 5.6, -14, 0),
            (1.6, 10, 26, 5.4, 2, 17), (-7.6, 10.6, 35, 5.8, -4, 14), (-17, 10, 26, 5.2, -11, 16),
            (1.4, -10.4, 30, 5.4, 2, -16), (-8, -10.8, 31, 5.8, -4, -15), (-17, -9.6, 23, 5, -11, -16)]


def mountain(e, pose, b):
    for i, (f, r, top, thick, on, out) in enumerate(MOUNTAIN):
        g = b.turned((f, r, 3), pitch=on, roll=out)
        column(e, pose, 'mountain', g, thick, 0, top - 3 + (pose.swell * 1.2 if i % 2 else 0), i, hot=10.5)


def spots(e, pose, stations):
    """Two rows of them along its back: its own fire, seen through its hide."""
    n = len(stations) - 1
    for side in (1, -1):
        for j in range(5):
            u = .9 + j * (n - 1.6) / 4.4
            i = clamp(int(u), 0, n - 1)
            (o0, u0, r0, a0, _, w0), (o1, u1, r1, a1, _, w1) = stations[i], stations[i + 1]
            w = u - i
            o, up, r, a, wide = mix(o0, o1, w), mix(u0, u1, w), mix(r0, r1, w), a0 + (a1 - a0) * w, w0 + (w1 - w0) * w
            t = math.radians(47)
            q = tuple(o[k] + a * math.cos(t) * up[k] + side * wide * math.sin(t) * r[k] for k in range(3))
            glowing(e, 'body', big(e, q), pose.heat, 2 if j in (1, 2, 3) else 1)


def glowing(e, part, q, heat, wide):
    x, z = e.v.at(*q)
    x, z = math.floor(x + e.snap[0]), math.floor(z + e.snap[1])
    for i, j in ((0, 0), (1, 0), (0, 1), (1, 1))[:4 if wide > 1 else 2]:
        it = e.at.get((x + i, z + j))
        if it and it[2] == part and it[0] <= e.depth(q) + 3.4:
            e.at[x + i, z + j] = it[0], lava(2.2 + 2.8 * heat + (j and not i)), part, True


def ridge(e, pose, b):
    """What is left of the mountain: a row of small fins down its back."""
    h, c = pose.hips(), pose.chest()
    for g, f, up, high in ((c, 10, 7.8, 5), (c, 4, 9.6, 6.6), (b, 0, 9.2, 7.4), (h, 0, 8.6, 6.4), (h, -6, 7.4, 5)):
        fin = Frame(g(f, 0, up - 1.6), g.f, g.r, g.u)
        seen = loft(e, fin, [[(x, y, t) for x, y in ((a, w), (a, -w), (b_, -w), (b_, w))] for t, a, b_, w in ((0, 3.4, -3, 1.2), (high * .6, .8, -3.2, .9), (high + 1.6, -3, -4, .4))], e.snap)
        e.lay('body', seen, lambda s, high=high: lava(2.4 + 2.6 * pose.heat * s.t / high) if s.t > high * .45 else rock(s))


# ---- its neck and its head
SKULL = [(-7, 3, 3, 4), (-5, 6.6, 4.8, 8), (0, 9, 5.6, 10.6), (5, 9.4, 5, 11), (8.6, 8, 4.2, 10.2), (12.6, 5, 3.6, 8), (17, 4.2, 3, 7), (21.6, 4.8, 2.8, 7.4), (24.8, 3.6, 2.4, 6), (26.4, 1.2, 1.4, 3)]
CHIN = [(-3, .4, 3, 7.4), (2, .6, 4.6, 9.4), (8, .6, 4.8, 9), (14, .6, 4, 7.2), (20, .6, 3.8, 6.8), (23.4, .4, 2, 4.4)]
HINGE = (-1, 0, -3.6)
HEAD = {1: 1.14, 0: 1.0}                            # px for a unit of its head


def mine(e, f):
    """That frame, with the units of what never changes its size."""
    k = e.head / e.k
    return Frame(f.o, tuple(v * k for v in f.f), tuple(v * k for v in f.r), tuple(v * k for v in f.u))


def head(e, pose):
    c, f = pose.chest(), pose.head()
    g = mine(e, f)
    snap = spot(e.v, big(e, f.o))
    e.head_snap, e.head_frame = snap, g
    # its neck
    root, end = c(9 - min(5, 1.6 * pose.swell * (not pose.coat)), 0, 3), f(-3, 0, 0)
    mid = tuple(p + q for p, q in zip(mix(root, end, .55), c.way(1.4, 0, -1.2)))
    line = [(q[0], q[1], q[2]) for q in (root, mix(root, mid, .6), mid, mix(mid, end, .55), end)]
    fat = (10, 9.6, 9, 8.4, 7.8) if pose.coat else (7.8, 7.2, 6.8, 6.8, 7)
    stations = []
    for i, q in enumerate(line):
        w = unit(tuple(y - x for x, y in zip(line[max(0, i - 1)], line[min(4, i + 1)])))
        u = c.u if abs(dot(c.u, w)) < .95 else c.f
        d = dot(u, w)
        u = unit(tuple(p - d * v for p, v in zip(u, w)))
        stations.append((q, u, cross(u, w), fat[i] * (1 + .12 * pose.swell), fat[i] * (1 + .2 * pose.fire), fat[i] * (1 + .1 * pose.swell)))
    seen = tube(e, stations, e.snap, 14)

    def throat(s):
        a = abs(s.a)
        if a > 112:
            k = step(s.light, -.4, 0, .4) + (s.t % 4.4 > 1.1)
            return lava(1.6 + 2.5 * pose.fire + k * .6) if pose.fire > .15 else '1234'[clamp(k, 0, 3)]
        return coat(pose, s, s.t + 30, a / 57.3 * 9, 5)
    e.lay('neck', seen, throat)
    # its skull: its own, under a helm of crust
    k = lying(g)
    seen = loft(e, k, lathe(SKULL, 20), snap, hard=False)

    def face(s):
        a, t = abs(s.a), s.t
        if a > 112 and t < 25.4 and pose.jaw > 4 and s.n[1] < .1:                              # the roof of its mouth
            return lava(2.2 + 3.4 * pose.fire - (t - 12) / 9)
        if 96 < a < 112 and t > 1:
            return 'p'                              # the line of its mouth
        if (t - 23.2) ** 2 / 1.6 + (a - 38) ** 2 / 90 < 1:
            return 'o'                              # its nostrils
        if pose.coat and t < 6.5 - a / 30:
            return crust(pose, s, t + 11, s.a / 57.3 * 10, 8, 9)
        if a < 30 - 1.7 * t:                        # what is charred runs out on its brow
            return 'hhij'[clamp(step(s.light, .1, .5, .86), 0, 3)]
        k = step(s.light, *HIDE)
        if a > 82 and t > 1:
            return 'rstu'[clamp(k - 1, 0, 3)]       # its lip, paler
        return 'pqrst'[k]
    e.lay('head', seen, face)
    j = g.turned(HINGE, pitch=pose.jaw)
    j = Frame(j.o, *(tuple(v * e.head / e.k for v in unit(w)) for w in (j.f, j.r, j.u)))
    if pose.jaw > 4:                                # the skin at the corners of its mouth, and its throat between them
        wide = clamp(pose.jaw / 34, .3, 1)
        seen = loft(e, lying(g), [ring(t, 3, 4.6 + 6 * wide * q, w, n=16) for t, w, q in ((-4, 5, .4), (0, 8.4, .8), (4.4, 9, 1), (8, 7.6, .9))], snap, hard=False)
        e.lay('head', seen, lambda s: lava(3 + 3.6 * pose.fire - abs(s.p[1]) / 9) if s.cap == 1 else 'pqr'[step(s.light, -.1, .4)])
    seen = loft(e, lying(j), lathe(CHIN, 20), snap, hard=False)

    def chin(s):
        a = abs(s.a)
        if a < 88 and s.n[1] > -.2 and pose.jaw > 4:                                            # the floor of its mouth, with its tongue on it
            if abs(s.p[1]) > 6.2 - .1 * s.t:
                return 'r'
            if pose.fire > .5:
                return lava(1.6 + 5.4 * pose.fire * (1 - s.t / 25) - abs(s.p[1]) / 7)
            half = 3.7 * math.sqrt(max(0, 1 - ((s.t - 9) / 11.4) ** 2))
            return 'v' if abs(s.p[1]) > half else 'w' if abs(s.p[1]) < .5 and s.t < 15 else 'x'
        if a > 128:
            return '1234'[clamp(step(s.light, -.6, -.2, .3) - (s.t % 5 < 1), 0, 3)]
        return 'pqrst'[step(s.light, *HIDE)]
    e.lay('jaw', seen, chin)
    if pose.swell > 1.5 and not pose.coat and pose.jaw < 20:                                   # its cheeks, full
        for side in (1, -1):
            seen = ball(e, g(6, side * 7.4, -2.6), (3.4 + .6 * pose.swell) / e.k, snap)
            e.lay('head', seen, lambda s: 'qrstu'[step(s.light, *HIDE)])
    horns(e, pose, g, snap)
    teeth(e, pose, g, j, snap)


def horns(e, pose, g, snap):
    for side in (1, -1):
        b = g.turned((6.4, side * 6.6, 6.4 if pose.coat else 5.8), yaw=side * -20, pitch=22, roll=side * 22)          # its brow, over its eye: of basalt, or its own
        w, h = (1.0, 2.5) if pose.coat else (.8, 1.5)
        seen = loft(e, b, [[(x * q * w, y * q * w, t) for x, y in ((6.8, -1.6), (6.2, 1.6), (2.6, 3.2), (-4.6, 3.2), (-6.4, 1), (-5.6, -2.8))] for t, q in ((-1.6, 1), (h - 1, 1), (h, .76))], snap)
        e.lay('head', seen, edged({q: rock(s) for q, s in seen.items()}, seen) if pose.coat else lambda s: 'qrst'[step(s.light, -.1, .3, .72)])
        tips(e, 'head', [g(f, side * r, z) for f, r, z in ((-1, 6.4, 7), (-5.6, 9.2, 10.6), (-10.6, 11, 12.8), (-15.4, 11, 17))], (3.1, 2.7, 1.8, .6), snap, lambda s: '12345'[clamp(1 + step(s.light, 0, .5) + int(s.t / 6), 0, 4)])
        tips(e, 'head', [g(f, side * r, z) for f, r, z in ((-.6, 9.4, -.6), (-4.6, 12.2, -.4), (-8.6, 13.4, 1.4))], (2.2, 1.7, .5), snap, lambda s: '2345'[clamp(step(s.light, 0, .5) + int(s.t / 5), 0, 3)])
    if pose.coat:
        n = g.turned((20.6, 0, 4), pitch=14)
        seen = loft(e, n, [[(2.7 * q * math.cos(TAU * i / 6), 2.7 * q * math.sin(TAU * i / 6), t) for i in range(6)] for t, q in ((-1, 1), (3.2, .9), (4.2, .6))], snap)
        e.lay('head', seen, edged({q: rock(s) for q, s in seen.items()}, seen))


def tips(e, name, pts, thick, snap, paint, n=9):
    line = curve([(q[0], q[1], False) for q in pts], closed=False, n=3)
    up = curve([(i * 4.0, q[2], False) for i, q in enumerate(pts)], closed=False, n=3)
    line = [(a[0], a[1], b[1]) for a, b in zip(line, up)]
    stations, m = [], len(line) - 1
    for i, q in enumerate(line):
        w = unit(tuple(y - x for x, y in zip(line[max(0, i - 1)], line[min(m, i + 1)])))
        u = (0, 0, 1) if abs(w[2]) < .9 else (1, 0, 0)
        d = dot(u, w)
        u = unit(tuple(p - d * v for p, v in zip(u, w)))
        j = i / m * (len(thick) - 1)
        r = (thick[int(j)] + (thick[min(len(thick) - 1, int(j) + 1)] - thick[int(j)]) * (j - int(j))) * min(1.0, e.head) / e.k
        stations.append((q, u, cross(u, w), r, r, r))
    e.lay(name, tube(e, stations, snap, n), paint)


def teeth(e, pose, g, j, snap):
    for side in (1, -1) if e.head > .6 else ():
        for f, (t, r, z, long) in ((g, (22.4, 5.2, -2.2, 3)), (g, (16.4, 6.6, -2.6, 2)), (g, (11.4, 8, -3, 2)), (j, (19, 5.8, .8, 3)), (j, (13.4, 6.6, .8, 2)), (j, (8.4, 8, .8, 1))):
            down = -1 if f is g else 1
            if f is j and pose.jaw < 4:
                long = 2 if t > 15 else 0           # (one stands out of its lower lip)
            for k in range(long):
                e.mark('head' if f is g else 'jaw', big(e, f(t, side * r, z + down * k)), '8' if k < long - 1 or long < 2 else '7', snap, 3)


LOOKS = {                                           # an eye with its nose to the right: near us, half turned away, at the edge. '.' leaves the hide
    'lit': (['.oooo.', 'oGHoGo', 'oFHoFo', '.oEFo.'], ['.ooo.', 'oHoGo', 'oHoFo', '.oEo.'], ['.oo', 'oHo', 'oFo', '.oo']),
    'mad': (['ooo...', 'oGooo.', 'oFHooo', '.oEFo.'], ['oo...', 'oHoo.', 'oHoFo', '.oEo.'], ['oo.', 'oHo', 'oFo', '.oo']),
    'wide': (['.oooo.', 'ooIIoo', 'oIIoIo', 'oIIoIo', 'ooHHoo', '.oooo.'], ['.ooo.', 'ooIoo', 'oIIoo', 'oIIoo', 'ooHoo', '.ooo.'], ['.oo', 'oIo', 'oIo', 'oHo', '.oo']),
    'shut': (['......', '......', 'oooooo', '......'], ['.....', '.....', 'ooooo', '.....'], ['...', '...', 'ooo', '...']),
    'dizzy': (['.oooo.', 'oHooHo', 'ooHHoo', 'ooHHoo', 'oHooHo', '.oooo.'], ['.ooo.', 'oHoHo', 'ooHoo', 'oHoHo', '.ooo.'], ['.o.', 'oHo', 'ooH', 'oHo', '.o.']),
    'glad': (['......', '.oooo.', 'oo..oo', '......'], ['.....', '.ooo.', 'oo.oo', '.....'], ['...', '.o.', 'o.o', '...']),
    'out': (['.oooo.', 'oBBBBo', 'oBBBBo', '.oooo.'], ['.ooo.', 'oBBBo', 'oBBBo', '.ooo.'], ['.o.', 'oBo', 'oBo', '.o.']),
}


SMALL = {                                           # and of one no longer than a cat
    'lit': (['oI', 'oo', 'oo'], ['oI', 'oo', 'oo'], ['o', 'o', 'o']), 'mad': (['oo', 'oI'], ['oo', 'oI'], ['o', 'o']), 'wide': (['oIo', 'ooo', 'ooo'], ['oI', 'oo', 'oo'], ['o', 'o', 'o']),
    'shut': (['...', 'ooo'], ['..', 'oo'], ['.', 'o']), 'dizzy': (['oo', 'oo'], ['oo', 'oo'], ['o', 'o']), 'glad': (['.o.', 'o.o'], ['.o', 'o.'], ['o']), 'out': (['oo', 'oo'], ['oo', 'oo'], ['o', 'o'])}


def eyes(e, pose):
    f, v = pose.head(), e.v
    g, snap = e.head_frame, e.head_snap
    middle = v.at(*big(e, g(9.8, 0, 4)))[0] + snap[0]
    for side in (1, -1):
        way = f.way(.5, side * .84, .1)
        to = -v.s * way[0] + v.c * way[1]
        if to < -.2:                                # that side of its face is turned away
            continue
        q = big(e, g(9.8, side * 9.2, 4.0))
        x, z = v.at(*q)
        x, z = near(x + snap[0]), near(z + snap[1])
        rows = (SMALL if e.head < .6 else LOOKS)[pose.eye][0 if to > .7 else 1 if to > .24 else 2]
        if f.u[2] < -.2:                            # (it hangs upside down)
            rows = rows[::-1]
        nose = f.way(1, 0, 0)
        to_right = nose[0] * v.c + nose[1] * v.s    # which way its nose is in the picture
        right = to_right > 0 if abs(to_right) > .3 else x < middle
        for j, row in enumerate(rows):
            for i, ch in enumerate(row if right else row[::-1]):
                k = x - len(row) // 2 + i, z + len(rows) // 2 - 1 - j
                it = e.at.get(k)
                if ch != '.' and it and it[2] == 'head' and it[0] <= e.depth(q) + 6:
                    e.at[k] = it[0], ch, 'head', True


# ---- its legs
def leg(e, pose, pair, side):
    a, knee, ankle, foot = pose.leg(pair, side)
    name = f'{SIDE[side]} {PAIR[pair]}'
    snap = spot(e.v, big(e, ankle))
    t = 1 if pose.coat else .74
    seen = rod(e, a, knee, ((-.1, 6.6 * t), (.4, 7.6 * t), (.95, 6 * t)), snap)
    e.lay(name, seen, lambda s: coat(pose, s, s.t + 40 * pair, s.a / 57.3 * 7, 11 + pair + side, 0, 9.0))
    e.lay(name, ball(e, knee, 5.8 * t, snap), lambda s: crust(pose, s, s.p[0] + 50, s.p[1] + 9 * pair, 4 + side, 5.6) if pose.coat else 'pqrs'[clamp(step(s.light, *HIDE), 0, 3)])
    seen = rod(e, knee, ankle, ((.08, 5.6 * t), (.5, 5.8 * t), (1, 5 * t)), snap)
    e.lay(name, seen, lambda s: coat(pose, s, s.t + 70 * pair, s.a / 57.3 * 6, 17 + pair + side, 0, 9.0))
    if pose.coat:                                   # a cuff of basalt round it
        f = along(knee, ankle, (1, 0, 0))
        d = math.dist(knee, ankle)
        seen = loft(e, f, [[(r * math.cos(TAU * i / 6), r * math.sin(TAU * i / 6), u * d) for i in range(6)] for u, r in ((.18, 7.4), (.62, 8), (.7, 7))], snap)
        e.lay(name, seen, edged({q: rock(s) for q, s in seen.items()}, seen))
    g = pose.body() if pose.fly else pose.ground()
    p = Frame(ankle, g.f, g.r, g.u).turned(yaw=side * (16 if pair > 0 else 26), pitch=-foot[3])
    w = 1 if pose.coat else .84
    seen = loft(e, p, [ring(z, a_ * w, b_ * w, c_ * w, n=14) for z, a_, b_, c_ in ((-4, 8.8, 5, 7), (-2.6, 9.6, 5.8, 7.8), (0, 7.4, 5.4, 6.4), (2.4, 4.4, 4, 4.6))], snap, hard=False)
    e.lay(name, seen, lambda s: rock(s, -1) if pose.coat else 'qrst'[step(s.light, -.1, .3, .7)])
    for r in (-4.6, 0, 4.6) if e.k > .4 else ():    # three claws
        for k in range(3):
            e.mark(name, big(e, p((8.2 + k * 1.1 - abs(r) * .3) * w, r * w, -2.6 - .5 * k)), '877'[k], snap, 3)


# ---- its tail
def tail(e, pose):
    line = pose.bits()
    m = len(line) - 1
    snap = spot(e.v, big(e, line[m // 2]))
    stations = []
    for i, q in enumerate(line):
        w = unit(tuple(y - x for x, y in zip(line[max(0, i - 1)], line[min(m, i + 1)])))
        u = (0, 0, 1) if abs(w[2]) < .9 else pose.hips().f
        d = dot(u, w)
        u = unit(tuple(p - d * v for p, v in zip(u, w)))
        k = i / m
        r = 9.6 - 5.0 * k if pose.coat else (7.4 * (1 - k) ** .8 + .7)
        stations.append((q, u, cross(u, w), r, r, r))
    seen = tube(e, stations, snap, 12)

    def paint(s):
        if pose.coat:
            return crust(pose, s, s.t, s.a / 57.3 * 6.4, 21, 10.0)
        k = s.t / (9.0 * (len(pose.tail) + 1))
        if k > .8:
            return lava(2.4 + 3.4 * pose.heat * (k - .7) / .3 + (s.light > .3))
        return skin(pose, s, s.a, s.t, back=54)
    e.lay('tail', seen, paint)
    if pose.coat and 'club' not in pose.gone:       # a fist of columns at its end
        c = pose.club()
        for i, (yaw, pitch, thick, long) in enumerate(((0, 4, 7.0, 16), (58, 2, 6.0, 13), (-58, 2, 6.0, 13), (24, -50, 6.0, 14), (-40, -42, 5.4, 11.4), (0, 58, 5.4, 9.6))):
            g = c.turned((-2, 0, 1.6), yaw=yaw, pitch=pitch)
            column(e, pose, 'club', Frame(g.o, tuple(-q for q in g.u), g.r, g.f), thick, 0, long, i + 1, hot=4.4, snap=snap)


# ---- its wings: far too small for it
WINGS = 1.0                                         # px for a unit of its wings, always
SAIL = [(0, 0), (6, 5.4), (19.4, 5), (14.2, -.9), (16.8, -8.6), (10, -6.8), (8.8, -14.4), (4, -7.8), (0, -6.4)]            # from its root: out along it, on
RIBS = [(2, 1.0), (4, .8), (6, .8)]
STAGE = {'up': {1: (0, .2), -1: (0, .2)}, 'up-side': {1: (-12, 1)}, 'up-side-left': {-1: (-12, 1)}}                                  # from behind they stand out to its sides: how far back they go there at most, how much of their height is left


def wing(e, pose, side):
    if f'{SIDE[side]} wing' in pose.gone:
        return
    root = pose.wing(side)
    snap = spot(e.v, big(e, root.o))
    ways = [(pose.flap, 0)] if not pose.whirr else [(-26, 2), (pose.flap * .5 + 12, 1), (68, 0)] if pose.whirr == 1 else [(66, 2), (24, 1), (-24, 0)]
    for flap, dim in ways:
        back, low = STAGE.get(e.view, {}).get(side, (99, 1)) if pose.sweep < 45 else (99, 1)
        a, w, h = math.radians(flap * (low if pose.coat else 1)), math.radians(min(pose.sweep, back)), math.radians(pose.tilt)
        out = unit(root.way(-math.cos(a) * math.sin(w), side * math.cos(a) * math.cos(w), math.sin(a)))
        us = unit((-e.v.s, e.v.c, DEPTH))
        best = None
        for more in range(-70, 71, 10):             # (edge-on it would be a line: then its sail turns to us, as little as will do)
            on = root.way(math.cos(h + math.radians(more)), 0, math.sin(h + math.radians(more)))
            d = dot(on, out)
            on = unit(tuple(p - d * q for p, q in zip(on, out)))
            n = cross(out, on)
            good = min(.55, abs(dot(n, us))) - abs(more) / 900
            if best is None or good > best[0]:
                best = good, on, n
        _, on, n = best
        k = WINGS / e.k                             # (they never change their size)
        f = Frame(root.o, tuple(v * k for v in out), tuple(v * k for v in on), tuple(v * k for v in n))
        pts = [(x * (1 - .22 * pose.fold), y * (1 - .58 * pose.fold)) for x, y in SAIL]           # (folded, its fingers lie together)
        seen = loft(e, f, [[(x, y, t) for x, y in pts] for t in (-.5, .5)], snap)

        def sail(s, dim=dim, pts=pts):
            x, y = s.p[0], s.p[1]
            best = min(apart((x, y), pts[1], pts[i]) for i, _ in RIBS)
            ch = 'wxy'[clamp(step(s.light, -.1, .62) - dim, 0, 2)]
            if apart((x, y), (0, 0), pts[1]) < 1.1 or apart((x, y), pts[1], pts[2]) < .9:
                return 'xyz'[clamp(2 - dim, 0, 2)]  # its arm, and its first finger
            return {'w': 'v', 'x': 'w', 'y': 'w'}[ch] if best < .62 else ch
        e.lay(f'{SIDE[side]} wing', seen, sail)


def apart(q, a, b):
    """How far a place is from a line between two."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = clamp(((q[0] - a[0]) * dx + (q[1] - a[1]) * dy) / (dx * dx + dy * dy), 0, 1)
    return math.hypot(q[0] - a[0] - t * dx, q[1] - a[1] - t * dy)


# ---- what is in the air
PUFFS = (['.nmm.', 'mmnnm', 'lmmm.', '.ll..'],
         ['...mnn..', '.mmnnnm.', 'mnnnmnmm', 'mmnnmmnm', 'llmmmmm.', '..llll..'],
         ['....mnnm...', '..mmnnnnm..', '.mnnnnnnnm.', 'mmnnnnnmnnm', 'lmnnmmmnnmm', 'llmmmmmmmml', '.lllmmllll.', '...llll....'])
CRUMBS = ['F'], ['H'], ['.G', 'HF'], ['.H.', 'HIG', '.F.'], ['.GH.', 'GIIH', 'FHIG', '.EF.']


def air(cv, v, pose, e):
    out = Part(cv, 'far air', edge=None), Part(cv, 'air', edge=None)
    for bits, table in ((pose.smoke, PUFFS), (pose.sparks, CRUMBS)):
        for f, r, z, size in bits:
            q = big(e, (f, r, z))
            p = out[0 if table is PUFFS else e.sees(q, 3)]                               # (on its brow a puff of smoke was a grey stone: it rises behind the head)
            x, y = v.at(*q)
            rows = table[clamp(size, 0, len(table) - 1)]
            p.stamp(rows, near(x) - len(rows[0]) // 2, near(y) + len(rows) // 2)
    return out


def smear(cv, v, pose, e):
    """The way of its club since the drawing before: streaks that end together and begin where they like."""
    p = Part(cv, 'smear', edge=None)
    if 'tail' not in pose.swept or not pose.before:
        return p
    a, b = pose.before[0].bits()[-1], pose.bits()[-1]
    root = pose.hips()(-12, 0, 0)
    for off, much, thick, ch in ((-7, .74, 2.4, 'c'), (-2, .96, 4.4, 'd'), (4, .84, 3, 'e'), (0, .6, 1.6, 'F')):
        pts = []
        for i in range(7):
            u = i / 6
            q = mix(a, b, u)
            d = [q[k] - root[k] for k in range(3)]
            n = math.sqrt(sum(x * x for x in d))
            far = math.dist(a, root) * (1 - u) + math.dist(b, root) * u + off
            pts.append((*v.at(*big(e, tuple(root[k] + d[k] / n * far for k in range(3)))), False))
        line = curve(pts, closed=False)
        line = line[int((1 - much) * (len(line) - 1)):]
        p.fill(ribbon(line, [max(.5, thick * ((i + 1) / len(line)) ** .7) for i in range(len(line))]), ch)
    return p


def layers(draw, pose):
    return compose([p for p in draw(pose) if p], DARK, least=((4, 'edcba'), (3, 'tsrqp')))


def ink(draw, pose, table=None):
    res = layers(draw, pose)
    if table:
        lut = [ord(table.get(chr(k), chr(k))) if k else 0 for k in range(256)]
        res = [(n, i.point(lut), m) for n, i, m in res]
    return flat(res, PAL)
