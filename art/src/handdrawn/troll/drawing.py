"""How the Avalanche Troll is drawn. His bulk, his limbs, his head and his nightcap are solids laid out once (lib/plate.py) and seen from all eight sides: what is
nearest at a place is what one sees there, so nothing has to be told which part lies before which. His pelt hangs in rows of locks, the snow lies on it down to a snow
line, as on a mountain. His eyes are placed pixel by pixel; tusks, ears and what flies about are the pen's."""
import math

from handdrawn.sentinel.drawing import spot
from lib.pen import AROUND, Canvas, Part, compose, curve, flat, patches, ribbon
from lib.plate import Frame, along, cross, dot, look, step, turned, unit

from .palette import DARK, PAL
from .skeleton import BIG, DEPTH, clamp, mix, near

W, H, CX, GY = 168, 152, 84, 112                    # the cell, his middle and the ground row under him
TAU = math.tau
SIDE = {1: 'right', -1: 'left'}


def canvas():
    return Canvas(W, H, CX, GY)


# ---- his pelt: rows of locks, each hanging over the next one down, and lying still on him however he moves
ROW, HANG = 8.2, 6.4                                # px from one row to the next, and how far its tips hang over


def _lock(k, row, n):
    """Which lock of that row is there, and how far from its left side to its right, 0 to 1. No two are as wide as each other."""
    x = k + .5 * (row % 2) + .17 * math.sin(2.1 * row)
    x += .2 * math.sin(math.tau * 3 * k / n + 1.9 * row) + .13 * math.sin(math.tau * 7 * k / n + 2.3 * row)
    j = math.floor(x)
    return j % n, x - j


def _tip(k, row, n):
    """How far that row hangs down there, 0 to 1: a point below the middle of each lock. k: which lock, counted round him; n: how many there are."""
    j, w = _lock(k, row, n)
    m = .5 + .16 * math.sin(3.1 * j + row)          # (they lean this way and that)
    return (1 - (abs(w - m) / (m if w < m else 1 - m)) ** 1.25) * (.62 + .38 * math.sin(5.3 * j + 2.7 * row))


def shag(light, u, k, n, tones='12345', row_=ROW, hang=HANG):
    """The tone of his pelt. u: how far up it is, in px; k: which lock, counted round, of n."""
    row = math.floor(u / row_)
    edge = (row + 1) * row_ - hang * _tip(k, row + 1, n)
    if u > edge:                                    # a tip of the row above
        under, since = 9, u - edge
    else:
        under, since = edge - u, u - row * row_ + hang * _tip(k, row, n)
    tone = step(light + .3 * (_tip(k, row, n) - .45) * (1 if light < .7 else .5), -.24, .14, .52, .86)          # (lock by lock: along a limb the light would end in a ruler's line)
    if under < 1.8:
        tone -= 1                                   # in its shade
    elif since < 1.8 and light > .05 and (_lock(k, row, n)[0] * 5 + row * 3) % 7 < 3:
        tone += 1                                   # here and there a tip catches the light
    return tones[clamp(tone, 0, len(tones) - 1)]


def snow(light, u, x, tones='abcde'):
    """Snow: broad and smooth, with a few soft hollows."""
    return tones[step(light + .07 * math.sin(u * .5 + 1.7 * math.sin(x * .3)), -.3, .1, .54, .93)]


def snowline(a):
    """How far up his spine the snow begins, a degrees round him from his front: low on his back, high on his chest, with tongues that run down."""
    x = math.radians(a)
    return 25 + 13 * math.cos(x) + 2.8 * math.sin(5 * x + .7) + 1.9 * math.sin(9 * x + 2.1) + 1.2 * math.sin(14 * x + .4)


def skin(s, dim=0):
    return 'pqrst'[clamp(step(s.light, -.3, .1, .5, .86) - dim, 0, 4)]


# ---- laying solids: one eye for all of them
JUMP = 3.0                                          # px of depth between two bits of one part next to each other: a line runs there
FAR = {'5': '4', '4': '3', '3': '2', '2': '1', 'e': 'd', 'd': 'c', 'c': 'b', 'b': 'a', 't': 's', 's': 'r', 'r': 'q'}                     # an arm or a leg on his far side


class Eye:
    """What one sees of him: at each place the nearest bit of all his solids."""

    def __init__(self, cv, v):
        self.cv, self.v, self.at = cv, v, {}

    def lay(self, part, seen, paint):
        for q, s in seen.items():
            if q in self.at and self.at[q][0] >= s.near:
                continue
            ch = paint(s)
            if ch:
                self.at[q] = s.near, ch, part

    def depth(self, q):
        return -self.v.s * q[0] + self.v.c * q[1] + DEPTH * q[2]

    def sees(self, q, slack=2.0, snap=(0, 0)):
        """Whether that place on him is before all else there."""
        x, z = self.v.at(*q)
        it = self.at.get((math.floor(x + snap[0]), math.floor(z + snap[1])))
        return it is None or it[0] <= self.depth(q) + slack

    def parts(self, names, far=()):
        out = {}
        for n in names:
            out[n] = Part(self.cv, n)
        cv, at = self.cv, self.at
        deep = {(x, y) for (x, y), (d, ch, n) in at.items() if any(o and o[2] == n and o[0] - d > (7 if n[-3:] in ('arm', 'leg') else 6 if ch in 'abcde' else JUMP) for o in (at.get((x + 1, y)), at.get((x - 1, y)), at.get((x, y + 1)), at.get((x, y - 1))))}
        while deep:                                 # a crease is a line: a few dark pixels alone are dirt
            todo = [deep.pop()]
            line = set(todo)
            while todo:
                x, y = todo.pop()
                for q in ((x + i, y + j) for i in (-1, 0, 1) for j in (-1, 0, 1)):
                    if q in deep:
                        deep.remove(q)
                        line.add(q)
                        todo.append(q)
            if len(line) > 6:
                for q in line:
                    d, ch, n = at[q]
                    at[q] = d, DARK.get(DARK.get(ch, ch), ch), n
        for (x, y), (d, ch, n) in at.items():
            X, Y = cv.cx + x, cv.gy - 1 - y
            if not (0 <= X < cv.w and 0 <= Y < cv.h):
                continue
            if n in far:
                ch = FAR.get(ch, ch)
            out[n].ink.putpixel((X, Y), ord(ch))
            out[n].mask.putpixel((X, Y), 255)
        return out


def ball(v, f, at, size, snap, n=18, m=9):
    """An egg: its middle in the frame f, half as long, wide and high as size says."""
    rings = []
    for j in range(m + 1):
        w = math.pi * (j / m - .5)
        c, z = max(.004, math.cos(w)), math.sin(w)
        rings.append([(at[0] + size[0] * c * math.cos(TAU * i / n), at[1] + size[1] * c * math.sin(TAU * i / n), at[2] + size[2] * z) for i in range(n)])
    return look(v, f, rings, DEPTH, snap, caps=False)


def tube(v, a, b, rows, snap, front=(1, 0, 0), n=18):
    """A limb from a to b: rows of (how far along, 0 to 1, how thick)."""
    d = math.dist(a, b)
    return look(v, along(a, b, front), turned(*((t * d, r) for t, r in rows), n=n), DEPTH, snap)


# ---- his bulk, and the snow on it
LOCKS = 24


def bulk(e, v, pose):
    rings, placed = pose.bulk()
    snap = spot(v, pose.back(13, 0, 0))
    melt = (1 - pose.snow) * 46

    def coat(s):
        k = s.a / 360 * LOCKS
        line = snowline(s.a) + melt
        ch = shag(s.light - .06, s.t, k, LOCKS)
        if 0 < line - s.t < 2.4:
            ch = DARK.get(ch, ch)                   # (the snow throws a shade on it)
        return ch
    e.lay('bulk', look(v, Frame(), rings, DEPTH, snap, caps=False, placed=placed), coat)
    if pose.snow > .02:
        k = min(1, pose.snow * 2)
        rings, placed = pose.bulk(3 * k, rough=k)

        def drift(s):
            up = s.t - snowline(s.a) - melt
            if up < 0:
                return None
            ch = snow(s.light, s.t, s.a * .4)
            return DARK[ch] if up < 1.1 and s.light < .5 else ch
        e.lay('bulk', look(v, Frame(), rings, DEPTH, snap, caps=False, placed=placed), drift)
    return snap


def fringe(cv, v, pose, e, snap):
    """The tips of his locks where they stand out from his sides, and the hem of his pelt. (They lie under his bulk: only what stands out is seen.)"""
    p = Part(cv, 'bulk')
    melt = (1 - pose.snow) * 46
    for row in range(-1, 6):
        for j in range(LOCKS):
            k = j + .5 - .5 * (row % 2) - .17 * math.sin(2.1 * row)
            a = (k / LOCKS * 360 + 180) % 360 - 180
            hem = row == -1
            u = row * ROW - HANG * (.7 + .3 * math.sin(5.3 * (math.floor(k + .5 * (row % 2) + .17 * math.sin(2.1 * row)) % LOCKS) + 2.7 * row))
            if u + 5 > snowline(a) + melt or (hem and u < -16):
                continue
            u = max(u, -10.4)
            w = 360 / LOCKS * .42
            q = [pose.on(u + 5.5, a - w, .2), pose.on(u - (2.6 if hem else .6), a, 3.4 if hem else 2.6), pose.on(u + 5.5, a + w, .2)]
            if not all(e.sees(x, 2.5, snap) for x in q):                              # an arm hangs before it
                continue
            pts = [tuple(c + d for c, d in zip(v.at(*x), snap)) for x in q]
            lit = pts[1][0] < v.at(*pose.back(u, 0, 0))[0]
            p.fill(pts, '3' if lit else '2')
    return p


# ---- his limbs
SLEEVE = [(-.34, 4), (-.26, 8), (-.1, 10), (.12, 10.6), (.4, 9.8), (.75, 8.8), (1.04, 8.2)]
CUFF = [(-.3, 5.4), (-.18, 7.8), (0, 8.6), (.36, 9.2), (.6, 10), (.84, 10.4), (.98, 9.6), (1.06, 7)]


def arm(e, v, pose, side):
    s_, el, w = pose.arm(side)
    name, g = f'{SIDE[side]} arm', pose.ground()
    snap = spot(v, el)
    front = g.way(1, 0, 0)
    long = math.dist(s_, el)

    def upper(s):
        k = s.a / 360 * 12
        edge = 6 + 2.2 * math.sin(math.radians(s.a) * 3 + side) + 1.4 * math.sin(math.radians(s.a) * 5 + 2)
        if s.t < edge * pose.snow:                  # there is snow on his shoulder
            return snow(s.light, s.t, s.a * .2)
        ch = shag(s.light - .04, -s.t + 60, k, 12)
        return DARK.get(ch, ch) if s.t < edge + 2 and pose.snow > .1 else ch
    e.lay(name, tube(v, s_, el, SLEEVE, snap, front), upper)
    fore = math.dist(el, w)

    def lower(s):
        k = s.a / 360 * 12
        edge = fore * (.42 + .07 * math.sin(math.radians(s.a) * 4 + side) + .05 * math.sin(math.radians(s.a) * 7 + 1))
        if s.t > edge + (1 - pose.snow) * 30:       # and his fists are caked with it
            ch = snow(s.light, s.t * 1.3, s.a * .2)
            return DARK[ch] if s.t > fore * .99 else ch
        ch = shag(s.light - .04, -s.t + 60 - long, k, 12)
        return DARK.get(ch, ch) if s.t > edge - 1.6 + (1 - pose.snow) * 30 else ch
    e.lay(name, tube(v, el, w, CUFF, snap, front), lower)


def hand_frame(pose, side):
    """His hand's: away from the elbow is up in it, its back is its front."""
    _, el, w = pose.arm(side)
    return along(w, tuple(2 * q - p for p, q in zip(el, w)), pose.ground().way(1, 0, .2))


def finger(s, mid, wide, tones=0):
    """Skin, with a line down either side of a finger."""
    return 'p' if abs(s.p[1] - mid) > wide * .78 else skin(s, tones)


def hand(e, v, pose, side):
    f, name = hand_frame(pose, side), f'{SIDE[side]} hand'
    snap = spot(v, f.o)
    how = pose.rp if side > 0 else pose.lp
    e.lay(name, ball(v, f, (-.4, 0, 3), (5, 6.6, 5.2), snap), skin)
    for i in range(4):
        r = (i - 1.5) * 3.2
        if how == 'fist':
            e.lay(name, ball(v, f, (1.4, r, 7.4 - .35 * abs(i - 1.5)), (3.7, 1.9, 3), snap, 12, 7), lambda s, r=r: finger(s, r, 1.9))
        else:
            out = 1.3 if how == 'open' else 1.0
            a, b = f(.4, r, 6), f(1.6 if how == 'open' else 4.6, r * 1.1 * out, 11.4)
            c = f(3.4 if how == 'open' else 9.4, r * 1.25 * out, 15.4 if how == 'open' else 13)
            for p, q, rows in ((a, b, ((-.1, 1.8), (1, 2.2))), (b, c, ((0, 2.2), (.7, 2.1), (1.1, 1.2)))):
                e.lay(name, tube(v, p, q, rows, snap, f.f, 10), skin)
    t = -side
    if how == 'fist':
        e.lay(name, ball(v, f, (2.4, t * 5.6, 4.6), (2.6, 2.2, 3.4), snap, 12, 7), skin)
    else:
        e.lay(name, tube(v, f(.6, t * 4.6, 2.6), f(2.4, t * 10.4, 8.4), ((-.1, 2.2), (.6, 2.3), (1.05, 1.4)), snap, f.f, 10), skin)


def leg(e, v, pose, side):
    a, knee, ankle, foot = pose.leg(side)
    name = f'{SIDE[side]} leg'
    snap = spot(v, ankle)
    front = pose.ground().way(1, 0, 0)
    e.lay(name, tube(v, a, knee, ((-.4, 6), (-.1, 9), (.5, 9), (1, 8.2)), snap, front), lambda s: shag(s.light - .1, -s.t + 40, s.a / 360 * 11, 11))
    e.lay(name, tube(v, knee, ankle, ((-.1, 7.6), (.4, 7.8), (.9, 7.2), (1.12, 5.4)), snap, front), lambda s: shag(s.light - .1, -s.t + 24, s.a / 360 * 11, 11))
    g = pose.ground()
    paw(e, v, name, Frame(g(foot[0], foot[1], foot[2]), g.f, g.r, g.u).turned(yaw=foot[4], pitch=-foot[3]), snap)


def paw(e, v, name, sole, snap):
    e.lay(name, ball(v, sole, (.6, 0, 3.2), (7.4, 5.4, 3.6), snap), skin)
    for i in (-1, 0, 1):
        r = i * 3.5
        e.lay(name, ball(v, sole, (7.2 - .9 * abs(i), r, 2.3), (3, 2.1, 2.4), snap, 12, 7), lambda s, r=r: 't' if s.p[0] > 8.4 and abs(s.p[1] - r) < 1.2 and s.p[2] > 1.6 else finger(s, r, 2.1))


# ---- his head: (so far up from its middle; how far it goes to the front, the back and each side)
SKULL = [(-10, 2, 3, 4), (-9, 6.4, 6.6, 8), (-5.4, 9.4, 9.4, 11), (-1, 10.2, 10.8, 12), (3.4, 9.8, 11.2, 12), (7, 8.4, 10.4, 10.8), (9.6, 5.6, 7.6, 8), (11.2, 2, 3, 3.4)]
EYE = 10.4, 5.2, 1.4                                 # where an eye is, before his middle, to its side, up
HINGE = 1.0, 0.0, -4.4


def jaw_frame(pose):
    return pose.skull().turned(HINGE, pitch=pose.jaw)


def head(e, v, pose):
    f = pose.skull()
    snap = spot(v, f.o)

    def face(s):
        a, u = abs(s.a), s.t
        if a < 60 and -8.4 < u < 6:                 # bare skin; his eyes lie deep in the shade of his brow
            r = abs(s.p[1])
            if (r - EYE[1]) ** 2 / 13 + (u - 1.4) ** 2 / 8 < 1:
                return 'o' if (r - EYE[1]) ** 2 / 9 + (u - 1.2) ** 2 / 5 < 1 else 'p'
            return skin(s, 1)
        return shag(s.light, u + 30, s.a / 360 * 15, 15, row_=6.4, hang=5.4)
    e.lay('head', look(v, f, turned(*SKULL, n=28), DEPTH, snap, caps=False), face)
    e.lay('head', ball(v, f, (8.4, 0, -3.6), (5.4, 7.8, 3.6), snap), skin)                 # the upper lip
    e.lay('head', ball(v, f, (13.6, 0, -.6), (4, 4.4, 3.5), snap, 16, 8), lambda s: 'p' if s.p[2] < -2.4 and 1 < abs(s.p[1]) < 3 else 'pqrst'[step(s.light, -.4, 0, .34, .7)])   # his nose
    for side in (1, -1):                            # his brows are snow
        b = f.turned((9.4, side * 5.6, 5.2), roll=side * pose.brow, yaw=side * 16)
        e.lay('head', ball(v, b, (0, 0, 0), (3, 6, 2.1), snap, 14, 7), lambda s: snow(s.light, 0, 0))
    j = jaw_frame(pose)
    e.lay('head', ball(v, j, (6, 0, -3.4), (7, 7.8, 3.9), snap), lambda s: ('k' if s.p[0] < 5 else 'm') if s.p[2] > -1.4 and pose.jaw > 8 and s.n[2] > .5 else skin(s))
    if pose.jaw > 8:
        e.lay('head', ball(v, j, (6.6, 0, -.6), (4.6, 4.4, 1.6), snap, 14, 6), lambda s: 'n' if s.light > .75 else 'M')      # his tongue
        e.lay('head', ball(v, f, (3.6, 0, -6), (4.6, 7, 5 + pose.jaw * .08), snap, 14, 8), lambda s: 'k')
        for side in (1, -1):
            cheek(e, v, pose, side, snap)
    return snap


def cheek(e, v, pose, side, snap):
    """The skin at the corner of his mouth, from the upper lip to the lower, stretched as it opens."""
    up, low, n = pose.skull(), jaw_frame(pose), 5
    rings, placed = [], []
    for j in range(5):
        k = j / 4                                   # from the hinge forward
        ring, at = [], []
        for i in range(2 * n + 2):
            out = i <= n
            w = (i if out else 2 * n + 1 - i) / n
            a, b = up(1 + 5.4 * k * (1 - .5 * math.sin(math.pi * w)), side * (8 - 1.2 * k), -4), low(0 + 5.4 * k * (1 - .5 * math.sin(math.pi * w)), side * (7.4 - .8 * k), -1)
            q = tuple(c + d * ((.9 if out else -.5) - 1.6 * math.sin(math.pi * w)) for c, d in zip(mix(a, b, w), up.way(0, side, 0)))
            ring.append((1 if out else -1, w, k))
            at.append(q)
        rings.append(ring if side > 0 else ring[::-1])
        placed.append(at if side > 0 else at[::-1])
    e.lay('head', look(v, Frame(up.o), rings, DEPTH, snap, caps=False, inside=True, placed=placed), lambda s: 'k' if s.p[0] < 0 else 'q' if s.t < .8 else 'r')


# ---- his nightcap
BAND = [(6.2, 10, 11.4, 12), (6.8, 11, 12.4, 13), (8.6, 11, 12.2, 12.8), (10.4, 9.8, 11, 11.4), (11, 8, 9.4, 9.6)]
HANGS = [(-1, 0, 8.6), (-3, -1, 16), (-8, -4.4, 21.6), (-14.4, -9.6, 22.4), (-19.6, -14.8, 18), (-22.4, -18.6, 11)]                   # over his back, to his left
STANDS = [(-1, 0, 8.6), (-1.4, -.8, 16), (-3, -3, 23), (-7, -6.4, 28), (-12.6, -10.6, 28.4), (-17.4, -14.6, 24)]          # thrown up, its tip still bent over
CONE = [(0, 9.4), (.16, 8.4), (.36, 6.5), (.6, 4.8), (.82, 3.4), (1, 2.4)]
STRIPES = 9


def along_cone(t):
    k = next(j for j in range(len(CONE) - 1) if t <= CONE[j + 1][0] + 1e-9)
    (a, p), (b, q) = CONE[k:k + 2]
    return mix(p, q, (t - a) / (b - a))


def cap_line(pose, n=15):
    """Its middle, from his crown to its tip, as places: what is further out comes later."""
    pts, m = [], len(HANGS) - 1
    for i in range(n + 1):
        t = i / n
        p = pose.past(pose.late * max(0, t - .14) * 1.9)                               # (where it sits on his head it goes with it)
        u = t * m
        j = min(m - 1, int(u))
        c = clamp(p.crown, -.3, 1)
        row = [mix(a, b, c) for a, b in zip(HANGS, STANDS)]
        q = [row[clamp(j + k, 0, m)] for k in (-1, 0, 1, 2)]
        w = u - j
        x = [.5 * (2 * b + (c_ - a) * w + (2 * a - 5 * b + 4 * c_ - d) * w * w + (3 * b - a - 3 * c_ + d) * w ** 3) for a, b, c_, d in zip(*q)]
        sway = 2.2 * math.sin(TAU * (pose.flow - .3 * t)) * t * t
        pts.append(p.skull()(x[0], x[1] + p.flop * t * t + sway, x[2] - .06 * abs(p.flop) * t * t))
    long = sum(math.dist(a, b) for a, b in zip(HANGS, HANGS[1:])) * BIG / n
    out, way = [pts[0]], unit(pose.skull().u)       # wool gives a little, no more: the rest of the way it is pulled along; and it bends no tighter than it is thick
    for i, q in enumerate(pts[1:]):
        d = math.dist(out[-1], q) or 1
        way = bent(way, unit(tuple(b - a for a, b in zip(out[-1], q))), min(30, math.degrees(long / (1.5 * BIG * along_cone(i / n)))))
        q = tuple(a + b * clamp(d, long * .8, long * 1.05) for a, b in zip(out[-1], way))
        if i > 3:                                   # it lies on his back, not in it
            q = pose.clear(q, 3 + BIG * (along_cone(i / n) if i < n - 2 else 4))
            way = unit(tuple(b - a for a, b in zip(out[-1], q)))
        out.append(q)
    return out


def bent(a, b, most):
    """The way b, but no more than so many degrees off the way a."""
    w = math.acos(clamp(dot(a, b), -1, 1))
    if w <= math.radians(most) or math.sin(w) < 1e-6:
        return b
    k = math.radians(most) / w
    return unit(tuple((p * math.sin((1 - k) * w) + q * math.sin(k * w)) / math.sin(w) for p, q in zip(a, b)))


def cap(e, v, pose, snap, pts=None, aside=None):
    f = pose.skull()

    def band(s):
        return 'C' if (s.a / 360 * 24) % 1 < .3 else 'GHI'[step(s.light, .02, .5)]
    e.lay('cap', ball(v, f, (-.8, 0, 8.6), (8.6, 9.8, 6.4), snap), lambda s: 'uvwx'[step(s.light, -.3, .16, .62)])               # what it is on his crown, whichever way the rest is thrown
    e.lay('cap', look(v, f, turned(*BAND, n=28), DEPTH, snap, caps=False), band)
    pts = pts or cap_line(pose)
    e.lay('cap', hose(v, pts, [BIG * along_cone(i / (len(pts) - 1)) for i in range(len(pts))], aside or f.r, snap), knit)
    end = tuple(q + 3 * (q - p) for p, q in zip(pts[-2], pts[-1]))
    e.lay('cap', ball(v, Frame(mix(pts[-1], end, .5)), (0, 0, 0), (5.4, 5.4, 5.1), spot(v, pts[-1]), 16, 8), bobble)


def hose(v, pts, thick, aside, snap):
    """What one sees of a tube through these places, so thick at each; aside: about where its side is."""
    n, rings, placed = len(pts) - 1, [], []
    ring = [(math.cos(TAU * j / 16), math.sin(TAU * j / 16)) for j in range(16)]
    for i, q in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(n, i + 1)]
        way = unit(tuple(y - x for x, y in zip(a, b)))
        d = dot(aside, way)
        r = unit(tuple(p - d * w for p, w in zip(aside, way)))
        ahead = cross(r, way)
        rings.append([(c, s, i / n) for c, s in ring])
        placed.append([tuple(q[m] + thick[i] * (c * ahead[m] + s * r[m]) for m in range(3)) for c, s in ring])
    return look(v, Frame(pts[0]), rings, DEPTH, snap, caps=False, placed=placed)


def knit(s):
    """Red and cream, stripe by stripe."""
    x = s.t * STRIPES + .3
    tone = step(s.light, -.3, .16, .62)
    if x % 1 > .86:
        tone = max(0, tone - 1)
    return ('uvwx' if int(x) % 2 == 0 else 'CGHI')[tone]


def bobble(s):
    return 'CGHI'[step(s.light + .16 * math.sin(math.radians(s.a) * 5 + s.p[2] * 2), -.3, .1, .6)]


# ---- what the pen adds
TUSK = [(9.4, 5.4, -1.4), (10.8, 6.6, .2), (11, 7.4, 2.2), (10.2, 7.6, 4)]


def tusks(cv, v, pose, e, snap):
    p = Part(cv, 'tusks')
    j = jaw_frame(pose)
    for side in (1, -1):
        pts = [j(a, side * r, u) for a, r, u in TUSK]
        if not e.sees(pts[1], 3.4, snap):
            continue
        line = curve([(*(c + d for c, d in zip(v.at(*q), snap)), False) for q in pts], closed=False, n=4)
        n = len(line) - 1
        p.fill(ribbon(line, [3.8 - 2.2 * (i / n) ** 1.6 for i in range(n + 1)]), 'T')
        p.tone(ribbon([(x + .9, z) for x, z in line], [1.2] * (n + 1)), 'S')
    return p.tidy(gap=0, passes=1)


# his eyes, his nose to the right of them: near us, half turned away, at the edge
EYES = {'glare': (['DE..', 'EFED', '.DE.'], ['ED.', 'EFD', '.D.'], ['E.', 'ED']), 'lit': (['EE..', 'FWFE', '.EFE'], ['EE.', 'FWE', '.E.'], ['F.', 'FE']),
        'shut': (['....', 'pppp', '.qq.'], ['...', 'ppp', '.q.'], ['..', 'pp']), 'wide': (['.EE.', 'EWFE', 'EFFE', '.EE.'], ['.E.', 'EWE', 'EFE', '.E.'], ['EE', 'WE', 'EE']),
        'sleepy': (['....', 'qqqq', 'DEED'], ['...', 'qqq', 'DED'], ['..', 'ED']), 'dizzy': (['F..F', '.EE.', '.EE.', 'F..F'], ['F.F', '.E.', 'F.F'], ['F.', '.F'])}


def eyes(cv, v, pose, e, snap):
    p = Part(cv, 'eyes', edge=None, crease=False)
    if pose.eye == 'none':
        return p
    f = pose.skull()
    nose = v.at(*f.way(1, 0, 0))[0]
    for side in (1, -1):
        q = f(EYE[0], side * EYE[1], EYE[2])
        out = f.way(.86, side * .5, 0)
        facing = dot(out, unit((-v.s, v.c, DEPTH)))
        if facing < .12 or not e.sees(q, 4.5, snap):
            continue
        rows = EYES[pose.eye][0 if facing > .72 else 1 if facing > .42 else 2]
        x, z = v.at(*q)
        way = nose if abs(nose) > .3 else -v.at(*f.way(0, side, 0))[0]
        if way < 0:
            rows = [r[::-1] for r in rows]
        p.stamp(rows, near(x + snap[0]) - len(rows[0]) // 2, near(z + snap[1]) + len(rows) // 2)
    return p


def ear(cv, v, pose, e, side, snap):
    """A long one that hangs."""
    p = Part(cv, f'{SIDE[side]} ear')
    f = pose.skull()
    q = [f(-1, side * 10.6, 4.6), f(-1.4, side * 10.6, -3), f(-3, side * 17, 4.4), f(-4.4, side * 23.4, -2.6), f(-2.4, side * 16, -5)]
    if not e.sees(q[2], 3, snap):
        return p
    a, b, top, tip, low = [tuple(c + d for c, d in zip(v.at(*x), snap)) for x in q]
    if abs(a[0] - tip[0]) < 3:
        return p
    shape = curve([(*a, True), (*top, False), (*tip, True), (*low, False), (*b, True)])
    p.fill(shape, 'r')
    p.tone([((x - top[0]) * .8 + top[0], z + 1.6) for x, z in shape], 's')
    if dot(f.way(1, 0, 0), (-v.s, v.c, 0)) > -.2:
        p.tone(curve([(*mix(a, b, .5), True), (*mix(top, low, .42), False), (*mix(tip, low, .3), True), (*mix(low, top, .3), False)]), 'p')
    return p.tidy(gap=0, passes=1)


def smear(cv, v, pose):
    """The way a fist has just come, too fast to be seen, and the snow it takes along."""
    p = Part(cv, 'smear', edge=None, crease=False)
    for pts, wide in pose.smears:
        line = curve([(*v.at(*q), False) for q in pts], closed=False, n=6)
        n = len(line) - 1
        w = [wide * (.12 + .88 * (i / n) ** 1.3) * (1 if i < n * .9 else 1 - .5 * (i / n - .9) / .1) for i in range(n + 1)]
        p.fill(ribbon(line, w), 'c')
        p.tone(ribbon(line, [q * .5 for q in w], 1, .12 * wide), 'e')
    return p.tidy(gap=0, passes=1)


def bits(cv, v, pose, e):
    """Clods of snow in the air: those behind him, and those before him."""
    out = Part(cv, 'far bits', edge='O'), Part(cv, 'bits', edge='O')
    for f, r, z, big in pose.bits:
        p = out[e.sees((f, r, z), 3)]
        x, y = v.at(f, r, z)
        x, y = near(x), near(y)
        rows = [['de', 'cd'], ['.de.', 'ddec', 'cddb', '.cb.'], ['.dee.', 'ddeed', 'cdddc', 'ccdcb', '.bbb.'], ['..dee..', '.ddeed.', 'cddeedd', 'cdddddc', 'ccdddcb', '.bcccb.', '..bbb..']][clamp(big, 0, 3)]
        p.stamp(rows, x - len(rows[0]) // 2, y + len(rows) // 2)
    return out


def layers(draw, pose):
    return compose([p for p in draw(pose) if p], DARK, least=((5, '54321'), (5, 'edcba'), (3, 'tsrqp')))


def ink(draw, pose):
    return flat(layers(draw, pose), PAL)
