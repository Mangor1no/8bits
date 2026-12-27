"""How the Codex Guardian is drawn. All of it is solids laid out once (lib/plate.py) and seen from all eight sides; at each place one sees what is nearest there. Two things make it: ink, that is wet,
nearly black, with small hard lights on it, and never stops running; and pages, thin and flat and bright, each of them a sheet of its own with a few lines on it, that hangs where it was put and comes late.
Its eyes are two blots on the open book that is its head: placed by the pixel."""
import math

from handdrawn.sentinel.drawing import spot
from handdrawn.warden import drawing as ice
from lib.pen import Canvas, Part, compose, flat
from lib.plate import LIGHT, Frame, along, cross, dot, look, step, turned, unit

from .palette import DARK, PAL
from .skeleton import DEPTH, SHOULDER, WAIST, clamp, mix, near  # noqa: F401 (SHOULDER: for the bones)

W, H, CX, GY = 156, 154, 78, 124                    # the cell, its middle and the ground row under it
TAU = math.tau
SIDE = {1: 'right', -1: 'left'}


def canvas():
    return Canvas(W, H, CX, GY)


class Eye(ice.Eye):
    dark = DARK
    deep = dict(zip('gfedcbtsrqpEDCB4321UTS', 'fedcbbsrqppDCBA321aTSR'))

    def lay(self, part, seen, paint):
        if part != 'pool':                          # only what is over the floor
            seen = {q: s for q, s in seen.items() if (q[1] + .5 + DEPTH * s.near) / (1 + DEPTH * DEPTH) > .2}
        super().lay(part, seen, paint)

    def depth(self, q):
        return -self.v.s * q[0] + self.v.c * q[1] + DEPTH * q[2]

    def way(self, q):
        """A direction of the creature, as one sees it: across, up, to us."""
        v = self.v
        return q[0] * v.c + q[1] * v.s, q[2], -q[0] * v.s + q[1] * v.c


def loft(e, f, rings, snap=None, caps=True, hard=False, placed=None, inside=False):
    return look(e.v, f, rings, DEPTH, spot(e.v, f.o) if snap is None else snap, hard=hard, caps=caps, placed=placed, inside=inside)


def rod(e, a, b, rows, snap, front=(1, 0, 0), n=12, hard=False):
    d = math.dist(a, b)
    return loft(e, along(a, b, front), turned(*((t * d, r) for t, r in rows), n=n), snap, hard=hard)


def ball(e, q, big, snap, n=12, f=None):
    f = f or Frame()
    return loft(e, Frame(q, f.f, f.r, f.u), turned(*((big * math.sin(math.radians(a)), max(.3, big * math.cos(math.radians(a)))) for a in (-80, -50, -20, 20, 50, 80)), n=n), snap)


def hose(e, pts, thick, aside, snap, n=12):
    """A tube through these places, so thick at each; aside: about where its side is."""
    m, rings, placed = len(pts) - 1, [], []
    wheel = [(math.cos(TAU * j / n), math.sin(TAU * j / n)) for j in range(n)]
    for i, q in enumerate(pts):
        way = unit(tuple(y - x for x, y in zip(pts[max(0, i - 1)], pts[min(m, i + 1)])))
        d = dot(aside, way)
        r = unit(tuple(p - d * w for p, w in zip(aside, way)))
        ahead = cross(r, way)
        rings.append([(c, s, i / m) for c, s in wheel])
        placed.append([tuple(q[k] + thick[i] * (c * ahead[k] + s * r[k]) for k in range(3)) for c, s in wheel])
    return look(e.v, Frame(pts[0]), rings, DEPTH, snap, caps=False, placed=placed)


# ---- ink
SHINE = unit((LIGHT[0], LIGHT[1], LIGHT[2] + 1))    # what looks this way throws the light right into our eyes


def wet(s, more=0.0, dim=0):
    """Nearly black; and where it throws the light back a hard, narrow glint."""
    k = dot(s.n, SHINE) + .35 * more
    n = 2 + step(k, .938, .962, .978, .991) if k > .915 else step(s.light + more, .34, .68)
    return 'abcdefg'[clamp(n - dim, 0, 6)]


def pool(e, pose):
    """What it stands in, and comes out of. It never quite holds still."""
    big = pose.pour
    if big <= 0:
        return
    g, flow = pose.ground(), pose.flow
    o = g(pose.at[0] * .5 + pose.sway[0], pose.at[1] * .5 + pose.sway[1], 0)
    f = Frame(o, g.f, g.r, g.u)
    n = 40

    def edge(a):
        return (22.6 + 1.9 * math.sin(3 * a + TAU * flow) + 1.3 * math.sin(5 * a - TAU * flow + 1)) * big
    rings = [[(1.12 * 25.6 * big * k * math.cos(TAU * i / n), 1.12 * 25.6 * big * k * math.sin(TAU * i / n), z) for i in range(n)] for k, z in ((1, 0), (.02, .1))]

    def paint(s):
        x, y, _ = s.p
        d = math.hypot(x, y) / edge(math.atan2(y, x))
        if d > 1:
            return None
        w = e.way(f.way(*unit((x, y, 0))))
        up = w[0] * -.62 + w[2] * -.6               # towards the light, on the floor
        if d > .87:
            return 'e' if up > .82 else 'd' if up > .5 else 'b'
        if .56 < d < .64 and up > .1:
            return 'c' if up < .72 else 'd'
        return 'a'
    e.lay('pool', loft(e, f, rings, (0, 0), caps=False, hard=True), paint)


def robe(e, pose):
    """From its waist down it is poured out: narrow at first, then it runs out over the floor."""
    h, g = pose.hips(), pose.ground()
    snap = e.body_snap = spot(e.v, h.o)
    top = h.o[2]
    if top < 5:
        return
    foot = g(pose.at[0] * .5 + pose.sway[0], pose.at[1] * .5 + pose.sway[1], 0)
    then = pose.past(2, lambda p: p.ground()(p.at[0] * .5 + p.sway[0], p.at[1] * .5 + p.sway[1], 0))
    lag = tuple(clamp(p - q, -6, 6) for p, q in zip(then, foot))
    k = clamp(top / WAIST, .25, 1.1)
    rows, n = ((0.0, 8.8, 8.0, 10.0), (.2, 8.8, 8.4, 10.0), (.42, 9.2, 9.2, 10.4), (.64, 10.4, 10.8, 11.8), (.82, 13.0, 13.4, 14.4), (.94, 16.6, 17, 18), (1.0, 20.4, 20.8, 21.8)), 30
    rings, placed = [], []
    for t, a, b, c in rows:
        s = t * t * (3 - 2 * t)
        mid = tuple(h.o[j] + (foot[j] - h.o[j]) * s + lag[j] * t * t * .8 for j in range(2))
        z = top * (1 - t)
        line, there = [], []
        for i in range(n):
            q = TAU * i / n
            r = (1 + .1 * t * math.sin(6 * q + .8 * math.sin(TAU * pose.flow))) * (1 + .3 * (1 - k) * t) * (1 - .35 * pose.thin)
            x, y = (a if math.cos(q) > 0 else b) * math.cos(q) * r, c * math.sin(q) * r
            line.append((x, y, -t))
            there.append(tuple(mid[j] + g.f[j] * x + g.r[j] * y for j in range(2)) + (z,))
        rings.append(line)
        placed.append(there)

    def paint(s):
        t = -s.t
        a = math.radians(s.a)
        runs = math.sin(TAU * (1.35 * t - pose.flow) + 3 * a + 1.2 * math.sin(2 * a))           # it runs down it, all the time
        return wet(s, .2 * math.sin(6 * a) * t + (.24 * max(0, runs) ** 3 - .05))
    e.lay('robe', loft(e, g, rings[::-1], snap, placed=placed[::-1], caps=False), paint)


BODY = ((-1.4, 8.4, 7.6, 9.6), (4, 9.2, 8.0, 11.2), (10, 10.6, 9.0, 14.4), (15, 10.8, 9.6, 17.2), (19, 9.0, 9.0, 16.4), (22, 6.0, 6.6, 10.4), (25, 3.8, 4.0, 5.0))


def written(x, row, seed=0):
    """Whether there is a stroke of writing at x of a line: words, and gaps between them."""
    k = (int(x) + row * 5 + seed * 3) % 13
    return k not in (3, 8, 12)


def body(e, pose):
    c, snap = pose.chest(), e.body_snap
    if c.o[2] < -14:
        return
    puff = pose.breath
    rings = [[(x * (1 + .045 * puff), y * (1 + .03 * puff), z + .4 * puff * (z > 6)) for x, y, z in r] for r in turned(*BODY, n=24)]

    def paint(s):
        row = math.floor(s.t / 3)
        if not s.cap and abs(s.a) < 74 and 1 < s.t < 17 and s.t - row * 3 < 1 and written(s.a / 5.2 + 30, row):                                                  # what it has read runs over it
            return 'e' if s.light > .1 else 'd'
        return wet(s)
    e.lay('body', loft(e, c, rings, snap), paint)
    h = pose.head()
    if pose.flat < .5:
        e.lay('body', hose(e, [c(.6, 0, 20), c(3, 0, 24), h(-6.4, 0, -4.5), h(-4.4, 0, 0)], [6.0, 4.8, 3.8, 3.0], c.r, snap, n=10), lambda s: wet(s))


# ---- pages
def torn(y, t, wide, long, seed):
    """Whether that is still page: no two of them have come out of their books alike."""
    kind = seed % 5
    if kind == 0:                                   # a corner is gone
        return (wide / 2 - y) + (long - t) > 4.6
    if kind == 1:                                   # torn off across
        return t < long - .5 - .34 * (y + wide / 2)
    if kind == 2:
        return (wide / 2 + y) + (long - t) > 3.6
    if kind == 3:
        return t < long - .4 - .28 * (wide / 2 - y) and (wide / 2 + y) + (long - t) > 2
    return True


def leaf(e, part, q, way, face, wide, long, snap, seed=0, lag=(0, 0, 0), curl=0.0, text=True, dim=0, whole=False):
    """A loose page: from its root q it goes off along `way`, and looks towards `face`. curl: how far its end bends that way. It comes late by `lag`."""
    u = unit(way)
    d = dot(face, u)
    n = unit(tuple(p - d * w for p, w in zip(face, u)))
    r = cross(u, n)
    rings, placed = [], []
    for k in (0, .34, .67, 1):
        mid = tuple(q[j] + u[j] * long * k + n[j] * curl * k * k + lag[j] * k ** 1.4 for j in range(3))
        rings.append([(x, y, long * k) for x, y in ((.5, -wide / 2), (.5, wide / 2), (-.5, wide / 2), (-.5, -wide / 2))])
        placed.append([tuple(mid[j] + n[j] * x + r[j] * y for j in range(3)) for x, y, _ in rings[-1]])
    lies = e.way(r)[0] * LIGHT[0] + e.way(r)[1] * LIGHT[1] > 0                                 # which of its long edges is the lit one

    def paint(s):
        x, y, t = s.p
        if not whole and not torn(y, t, wide, long, seed):
            return None
        edge = not whole and not torn(y, t + 1, wide, long, seed) or t > long - .95
        y = y if lies else -y
        k = step(s.light, -.16, .22, .6, .82) - dim
        if abs(x) < .45:
            return 'pqrs'[clamp(k, 0, 3)]
        if edge or y < -wide / 2 + .8:
            return 'pqrrs'[clamp(k, 0, 4)]           # its edge
        row = math.floor((t - 1.8) / 3)
        if text and 1.8 < t < long - 2 and t - 1.8 - row * 3 < 1 and -wide / 2 + 1.6 < y < wide / 2 - 1.6 - (seed * 7 + row * 5) % 4 and written(y + 20, row, seed):
            return 'puuvv'[clamp(k, 0, 4)]
        return 'pqrst'[clamp(k, 0, 4)]
    e.lay(part, look(e.v, Frame(q, n, r, u), rings, DEPTH, snap, hard=True, caps=True, placed=placed), paint)


def flutter(pose, n, most=1.0):
    """How a page stirs of its own accord."""
    return most * math.sin(TAU * pose.flow + n * 2.1)


def collar(e, pose):
    """Behind its head they stand up like a ruff."""
    c, snap = pose.chest(), e.body_snap
    if 'pages' in pose.gone or c.o[2] < -10:
        return
    for i, (a, wide, long) in enumerate(((-108, 9, 13), (-80, 11, 20), (-52, 9, 15), (-26, 11, 21.5), (3, 9, 17), (29, 11, 22), (55, 9, 15.5), (81, 11, 21), (108, 9, 13))):
        s, k = math.sin(math.radians(a)), math.cos(math.radians(a))
        root = lambda p, s=s, k=k: p.chest()(-3.4 - 1.4 * k, 9.4 * s, 20.4 + 1.6 * k)
        way = c.way(-.42 - .34 * max(0, k) + .3 * pose.ruffle + .05 * flutter(pose, i), s * (1.0 + .1 * pose.ruffle), .42 + .6 * max(0, k))
        leaf(e, 'collar', root(pose), way, c.way(1, .5 * s, .3), wide, long + 2.4 * pose.ruffle, snap, i, pose.lag(1.4, root, 5), -1.6 + flutter(pose, i, .7), dim=1 + i % 2)


CLOAK = [(tier, z, big, long, drop, a) for tier, (z, big, long, drop, turns) in enumerate((                                                                    # the lower ones first: (how high, how far out, how long, how steep, where round it)
    (8.0, 12.6, 18.0, -1.5, (128, 154, 180)), (13.6, 15.4, 17.0, -1.25, (70, 98, 126, 160)), (18.4, 15.0, 15.0, -.9, (34, 62, 90, 118, 146, 176)), (21.6, 10.6, 12.6, -.6, (24, 58, 92, 128, 164)))) for a in turns]


def cape(e, pose):
    """From its shoulders and down its back they hang like feathers, the upper ones over the lower ones. In front it is open."""
    c, snap = pose.chest(), e.body_snap
    if 'pages' in pose.gone or c.o[2] < -10:
        return
    for side in (1, -1):
        a_, el, _ = pose.arm(side)
        arm = unit(tuple(q - p for p, q in zip(a_, el)))
        for i, (tier, z, big, long, drop, a) in enumerate(CLOAK):
            if a > 175 and side < 0:
                continue
            f, r = math.cos(math.radians(a)), math.sin(math.radians(a)) * side
            root = lambda p, f=f, r=r, z=z, big=big: p.chest()(big * .66 * f - .4, big * r, z)
            out = .5 + .6 * pose.ruffle + .12 * math.sin(i * 2.7 + side)
            rest = c.way(f * out, r * out, drop + .9 * pose.ruffle)
            over = (0, .3, .6, .4)[tier] * max(0, math.sin(math.radians(a))) ** 2               # those over its arm go with it
            way = unit(tuple(p * (1 - over) + q * over * 1.2 for p, q in zip(rest, arm)))
            seed = i * 3 + 5 * (side > 0) + tier
            leaf(e, ('tail', f'{SIDE[side]} cape', f'{SIDE[side]} cape', 'mantle')[tier], root(pose), way, c.way(f, r, .9 - .8 * (tier == 0)), 10.4 + (seed % 3) * 1.1, long + (seed * 5 % 4) * 1.2, snap, seed, pose.lag(1.8, root, 5),
                 1.4 + flutter(pose, i + 3 * tier, .7) - 2.4 * pose.ruffle, text=tier != 1 and a < 150, dim=(i + tier) % 2 + (tier < 2))


STUCK = (24, .2, 12, 12), (100, .46, 10, 11), (208, .3, 11, 12.6), (286, .56, 10, 11), (334, .7, 9, 9.6), (160, .72, 10, 10)                                  # pages that go down it with the ink: where round it, how far down, how large


def stuck(e, pose):
    h, g = pose.hips(), pose.ground()
    if 'pages' in pose.gone or h.o[2] < 14:
        return
    for i, (a, t, wide, long) in enumerate(STUCK):
        a = math.radians(a)
        r = 10.4 + 8 * t ** 3
        q = g(pose.at[0] * (1 - .5 * t) + pose.sway[0] * t + r * math.cos(a), pose.at[1] * (1 - .5 * t) + pose.sway[1] * t + 1.1 * r * math.sin(a), h.o[2] * (1 - t))
        lean = .35 * math.sin(i * 2.3)
        way = g.way(.35 * math.cos(a) - lean * math.sin(a), .35 * math.sin(a) + lean * math.cos(a), -1)
        leaf(e, 'stuck', q, way, g.way(math.cos(a), math.sin(a), .35), wide, long, e.body_snap, i + 30, curl=flutter(pose, i, .5), dim=i % 2)


# ---- its arms
def arms(e, pose):
    for side in (1, -1):
        a, el, w = pose.arm(side)
        name, snap = f'{SIDE[side]} arm', e.body_snap
        if a[2] < 2 and w[2] < 2:
            continue
        thin = 1 - .4 * pose.thin
        e.lay(name, hose(e, [a, tuple((p + q) / 2 for p, q in zip(a, el)), el, tuple(p * .6 + q * .4 for p, q in zip(el, w)), w], [5.6 * thin, 5.0 * thin, 4.0 * thin, 4.0 * thin, 2.9 * thin], pose.chest().r, snap),
              lambda s: wet(s, .16 * max(0, math.sin(TAU * (2.2 * s.t - pose.flow) + math.radians(s.a))) ** 3))
        if 'pages' not in pose.gone:
            sleeve(e, pose, side, a, el, w, snap)
        hand(e, pose, side, el, w, f'{SIDE[side]} hand', snap)


def sleeve(e, pose, side, a, el, w, snap):
    """Pages along its arm. They hang from it as from a line: when it lifts its arms, it has wings."""
    c = pose.chest()
    for i, (bone, k, wide, long) in enumerate(((0, .62, 10, 13), (1, .02, 10.6, 15), (1, .34, 10, 13), (1, .64, 9.4, 11))):
        def root(p, bone=bone, k=k):
            a, el, w = p.arm(side)
            p0, p1 = (el, w) if bone else (a, el)
            return tuple(m + (n - m) * k for m, n in zip(p0, p1))
        p0, p1 = (el, w) if bone else (a, el)
        along_ = unit(tuple(q - p for p, q in zip(p0, p1)))
        out = unit(c.way(-.25, side, .1))
        down = max(0, -along_[2] - .35)             # along an arm that hangs they stand off from it, or they are the stripes of a stocking
        way = tuple(.42 * p + (.42 + .55 * down) * q + (-.86 * (1 - down) if j == 2 else 0) for j, (p, q) in enumerate(zip(along_, out)))
        q = tuple(p + 1.6 * v for p, v in zip(root(pose), out))
        leaf(e, f'{SIDE[side]} sleeve', q, way, tuple(p + (.35 if j == 2 else 0) for j, p in enumerate(out)), wide, long, snap, i * 4 + 41 + (side > 0), pose.lag(1.6, root, 6), .8 + flutter(pose, i, .8) - 2 * pose.ruffle, dim=i % 2)


CURL = {'loose': .62, 'open': .06, 'fist': 1.5, 'flat': -.08, 'point': 1.45}


def hand(e, pose, side, el, w, name, snap):
    """Four long fingers of ink and a thumb. The first one of its right hand ends in a nib of silver: with that it writes, and follows the line."""
    i = 0 if side > 0 else 1
    how, points = pose.hands[i], pose.ways[i]
    g, h = pose.ground(), pose.head()
    way = h.way(0, -side * .1, 1) if pose.holds else unit(g.way(*points)) if points else unit(tuple(q - p for p, q in zip(el, w)))
    palm = tuple(p + 2.6 * q for p, q in zip(w, way))
    e.lay(name, ball(e, palm, 4.2, snap, 12), lambda s: wet(s, .04))
    out = h.way(-1, 0, 0) if pose.holds else g.way(.5, side * .75, .35) if abs(way[2]) < .9 else g.way(.75, side * .65, 0)                                         # the back of its hand
    d = dot(out, way)
    out = unit(tuple(p - d * q for p, q in zip(out, way)))
    broad = cross(way, out)                         # (for the right hand that goes to the thumb's side)
    first = 1 if side > 0 else -1
    for k in (-1.5, -.5, .5, 1.5):
        index = k * first > 1
        curl = CURL[how] if not (how == 'point' and index) else 0.0
        long = 1.0 if curl < 1 else .74
        if index:
            long *= 1.16
        v = unit(tuple(p + pose.spread * .5 * k * q for p, q in zip(way, broad)))
        a = tuple(p + 1.2 * q + 1.6 * k * r for p, q, r in zip(palm, v, broad))
        b = tuple(p + 6.6 * long * (q - .28 * curl * o) for p, q, o in zip(a, v, out))
        c = tuple(p + 7.4 * long * unit(tuple(m * math.cos(curl) - n * math.sin(curl) for m, n in zip(v, out)))[j] for j, p in enumerate(b))
        nib = index and side > 0
        e.lay(name, hose(e, [a, tuple((p + q) / 2 for p, q in zip(a, b)), b, tuple((p + q) / 2 for p, q in zip(b, c)), c], [2.0, 1.8, 1.6, 1.15 if not nib else 1.6, .25], broad, snap, n=8),
              (lambda s: '234'[step(s.light, .0, .5)] if s.t > .56 else wet(s, .06)) if nib else (lambda s: wet(s, .06)))
    if pose.holds:                                  # behind the book, and its thumb round the edge of it; of the far one that would be a stub at its rim
        if e.depth(h(0, side * 10, 0)) > e.depth(h(0, 0, 0)) - 4:
            e.lay(name, hose(e, [h(-4, side * 16, -7), h(-.6, side * 19.6, -6.6), h(3.6, side * 18.4, -5.8), h(4.4, side * 13.6, -4.6)], [1.9, 1.8, 1.7, .5], h.u, e.head_snap, n=8), lambda s: wet(s, .06))
        return
    t = unit(tuple(.55 * p + first * .9 * q - .45 * o for p, q, o in zip(way, broad, out)))
    a = tuple(p + 1.6 * q for p, q in zip(palm, t))
    b = tuple(p + 5.0 * q for p, q in zip(a, t))
    e.lay(name, hose(e, [a, tuple((p + q) / 2 for p, q in zip(a, b)), b], [1.6, 1.3, .3], broad, snap, n=8), lambda s: wet(s, .06))


# ---- its head: an open book, and nobody has ever written in it
LEAFWIDE, TALL = 16.6, 11.0                         # how wide one half of it is, half as high as it is
BULGE = (0, 1.0), (.1, 2.7), (.26, 4.0), (.5, 3.9), (.78, 3.1), (.97, 2.3)                    # its pages: how thick they lie on the cover, from the fold to the edge


class Half:
    """One half of the book: u: from the fold (0) to the edge (1), d: off the cover to its inside."""

    def __init__(self, pose, side):
        a = math.radians(clamp(88 - 66 * pose.open, 2, 88))
        self.side, self.s, self.c = side, math.sin(a), math.cos(a)
        self.fold = 1.5 + 3.2 * (1 - clamp(pose.open, 0, 1)) ** 1.4

    def at(self, u, d):
        w = u * LEAFWIDE
        return -4.4 + w * self.s + d * self.c, self.side * (self.fold + w * self.c - d * self.s)

    def of(self, x, y):
        x, y = x + 4.4, self.side * y - self.fold
        return (x * self.s + y * self.c) / LEAFWIDE, x * self.c - y * self.s

    def closed(self, q):
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1]))
        return q if area > 0 else q[::-1]

    def board(self):
        return self.closed([self.at(u, -.9) for u in (-.04, .35, .72, 1.1)] + [self.at(1.1, .3), self.at(.5, .3), self.at(0, .1)])

    def pages(self):
        return self.closed([self.at(u, .2) for u in (0, .5, .97)] + [self.at(u, d) for u, d in reversed(BULGE)])


def head(e, pose):
    f = pose.head()
    snap = e.head_snap = spot(e.v, f.o)
    halves = {s: Half(pose, s) for s in (1, -1)}
    fold = halves[1].fold
    rim = TALL + 1.5
    band = [[(x, y, t) for x, y in ((-3.6, -fold - .3), (-3.6, fold + .3), (-5.5, fold + .1), (-5.9, 0), (-5.5, -fold - .1))] for t in (-rim, rim)]
    e.lay('head', loft(e, f, band, snap, hard=True), lambda s: 'BCDE'[clamp(step(s.light, .0, .4, .75) + (abs(abs(s.t) - 5.5) < .8 or abs(s.t) < .8), 0, 3)])                                   # its spine, with three bands
    for side, h in halves.items():
        def board(s, h=h):
            u, _ = h.of(s.p[0], s.p[1])
            out, up = (1.1 - u) * LEAFWIDE, rim - abs(s.t)
            k = step(s.light, -.05, .35, .7)
            if out + up < 6.2 or out < 4 and up < 4:                                          # silver on its corners
                return '1234'[k]
            return ('ABCD' if out < 1.2 or up < 1.2 else 'BCDE')[k]
        e.lay('head', loft(e, f, [[(x, y, t) for x, y in h.board()] for t in (-rim, 0, rim)], snap, hard=True), board)

        def page(s, h=h):
            u, d = h.of(s.p[0], s.p[1])
            if s.cap:                               # one looks down on the edges of its pages
                return 'qs'[int(d * 1.25) % 2]
            if u > .955:
                return 'qrs'[clamp(step(s.light, .1, .6) - int(d * 1.25) % 2 + 1, 0, 2)]
            if u < .05:
                return 'p'
            return 'pqrst'[step(s.light + .16 - (.5 if u < .13 else 0), -.1, .22, .46, .7)]
        e.lay('head', loft(e, f, [[(x, y, t) for x, y in h.pages()] for t in (-TALL, 0, TALL)], snap, hard=True), page)
    eyes(e, pose, f, halves, snap)


def ribbon(e, pose):
    """The ribbon of a book that was never read to its end: it hangs from its spine, and comes late."""
    if 'ribbon' in pose.gone:
        return
    n, long = 7, 24.0
    pts = []
    for i in range(n):
        k = i / (n - 1)
        h = pose.past(3.2 * k * (1 - pose.flat), lambda p: p.head()(-3.6, 0, -TALL - 1))
        g = pose.ground()
        wave = 1.5 * k * math.sin(TAU * pose.flow - 4 * k)
        ahead = .9 * k + pose.flat * (1 if pose.bed[2] < 12 else .2) * long * .8 * k             # on the pool it lies there
        q = tuple(h[j] + g.r[j] * wave + g.f[j] * ahead for j in range(2)) + (max(1.6, h[2] - long * k),)
        pts.append(q)
    r = pose.head().r
    u = pose.ground().f
    rings, placed = [], []
    for i, q in enumerate(pts):
        w = 1.7 + .35 * i / (n - 1)
        rings.append([(x, y, i * long / (n - 1)) for x, y in ((.4, -w), (.4, w), (-.4, w), (-.4, -w))])
        placed.append([tuple(q[j] + u[j] * x + r[j] * y for j in range(3)) for x, y, _ in rings[-1]])

    def paint(s):
        if s.t > long - 3.4 and abs(s.p[1]) < (s.t - long + 3.4) * .6:                      # its end is cut like a swallow's tail
            return None
        fold = math.sin(s.t * .42 - TAU * pose.flow)
        return 'RSTU'[clamp(step(s.light + .3 * fold, -.1, .3, .86), 0, 3)]
    e.lay('ribbon', look(e.v, Frame(pts[0], u, r, (0, 0, -1)), rings, DEPTH, e.head_snap, hard=True, caps=True, placed=placed), paint)


# its eyes are two blots of ink: from the edge of the page to the fold, from above; wide, narrow
EYES = {
    'look': (('.aaaa.', 'aggbaa', 'agbbaa', 'abbbaa', 'aaaaaa', '.aaaa.', '..aa..', '...a..', '...a..'), ('.aa.', 'agaa', 'abba', 'aaaa', '.aa.', '..a.', '..a.')),
    'wide': (('.aaaa.', 'aggbaa', 'agaaba', 'abaaba', 'abbbba', 'aabbaa', '.aaaa.', '..a.a.', '..a...'), ('.aa.', 'agba', 'abaa', 'abba', '.aa.', '.a..', '.a..')),
    'read': (('......', '......', '......', 'aaaaaa', 'aabgga', '.abba.', '..aa..', '......', '......'), ('....', '....', 'aaaa', 'abga', '.aa.', '....', '....')),
    'mad': (('a.....', 'aaa...', 'agbaa.', 'abbbaa', 'aaaaaa', '.aaaa.', '..aa..', '...a..', '...a..'), ('a...', 'aaa.', 'agba', 'aaaa', '.aa.', '..a.', '..a.')),
    'shut': (('......', '......', '......', 'a....a', 'aa..aa', '.aaaa.', '......', '..a...', '......'), ('....', '....', 'a..a', 'aaaa', '....', '.a..', '....')),
    'dizzy': (('aa..aa', '.aaaa.', '..aa..', '..aa..', '.aaaa.', 'aa..aa', '......', '......', '......'), ('a..a', '.aa.', '.aa.', 'a..a', '....', '....', '....')),
    'sad': (('....aa', '..aaaa', '.aabga', 'aabbba', 'aaaaaa', '.aaaa.', '..aa..', '..aa..', '...a..'), ('..aa', 'aaga', 'abba', 'aaaa', '.aa.', '.aa.', '..a.')),
    'blank': ((), ()),
}


def eyes(e, pose, f, halves, snap):
    us = unit((-e.v.s, e.v.c, DEPTH))
    for side, h in halves.items():
        facing = dot(f.way(h.c, -side * h.s, 0), us)
        if facing < .16:
            continue
        rows = EYES[pose.eye][0 if facing > .5 else 1]
        x, y = h.at(.5 + .1 * pose.scan * side, 4.2)
        q = f(x, y, 1.2)
        x, z = e.v.at(*q)
        out = 1 if e.v.at(*f.way(0, side, 0))[0] > 0 else -1
        w = max((len(r) for r in rows), default=0)
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch != '.':
                    k = near(x + snap[0] - w / 2) + (i if out < 0 else w - 1 - i), near(z + snap[1] + len(rows) / 2) - 1 - j
                    it = e.at.get(k)
                    if it and it[2] == 'head' and it[1] in 'pqrst' and it[0] <= e.depth(q) + 5:
                        e.at[k] = it[0], ch, 'head', True


# ---- what drips off it drips upwards
DRIPS = ((15, 9, 2), (-6, -21, 1), (-17, 6, 3), (4, 22, 1), (19, -12, 2), (-12, 18, 1))


def drips(e, pose):
    g = pose.ground()
    if pose.pour <= 0 or 'drips' in pose.gone:
        return
    for n, (f, r, z) in enumerate(DRIPS):
        k = (pose.flow + n * .382) % 1
        if k > .86:
            continue
        q = g(f * pose.pour, r * pose.pour, z + 19 * k * k + 3 * k)
        x, y = e.v.at(*q)
        rows = ('.a.', 'aea', 'aaa', '.a.') if k < .3 else ('a', 'e', 'a') if k < .62 else ('b', 'a')
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch != '.':
                    k_ = near(x - len(row) / 2) + i, near(y) - j
                    if k_ not in e.at or e.at[k_][0] < e.depth(q):
                        e.at[k_] = e.depth(q), ch, 'drips', True


RAFT = ((21, -3, 20), (13, 17, 70), (-3, 22, 110), (-18, 12, 160), (-21, -8, 200), (-7, -21, 250), (12, -17, 310), (-12, 2, 30))


def raft(e, pose):
    """Its pages, lying on the pool."""
    if pose.afloat <= 0:
        return
    g = pose.ground()
    for n, (f, r, turn) in enumerate(RAFT):
        k = pose.afloat
        z = 1.2 + .5 * math.sin(TAU * pose.flow + n * 1.7) + 16 * (1 - k)
        a = math.radians(turn + 6 * math.sin(TAU * pose.flow + n))
        way = g.way(math.cos(a), math.sin(a), .06 * math.sin(TAU * pose.flow + n * 2))
        q = g(f * k - 5 * math.cos(a), r * k - 5 * math.sin(a), z)
        leaf(e, 'raft', q, way, (0, 0, 1), 8, 10.6, (0, 0), n + 60, curl=.6)


def came(pose, u, side=1):
    """Where that hand was, on its way here: 0 as it set off, 1 here. It goes in a bow. (As if it were the right one.)"""
    a, b, c = *pose.sweep, pose.rh if side > 0 else (pose.lh[0], -pose.lh[1], pose.lh[2])
    return tuple((1 - u) ** 2 * p + 2 * u * (1 - u) * q + u * u * r for p, q, r in zip(a, b, c))


def swoosh(cv, v, pose, side):
    """The way a hand came, and the pages along its arm after it: a crescent, broad where the two meet, and it thins out to where it came from."""
    n, g, tips, inner = 18, pose.ground(), [], []
    since = .3 if v.c < -.1 else 0                  # (from behind one sees the last of it)
    for m in range(n + 1):
        u = since + (1 - since) * m / n
        q = came(pose, u, side)
        out = unit((q[0] - 4, q[1], .5 * (q[2] - 40)))
        for to, line in ((15, tips), (14 - 27 * (m / n) ** 1.4, inner)):
            f, r, z = (a + to * b for a, b in zip(q, out))
            line.append(v.at(*g(f, side * r, max(1.0, z))))
    p = Part(cv, f'{SIDE[side]} smear', edge='p')
    p.fill(tips + inner[::-1], 'q')
    for since, deep, ch in ((.25, .8, 'r'), (.45, .55, 's'), (.62, .3, 't')):
        a = int((n + 1) * since)
        p.tone(tips[a:] + [mix(x, y, deep) for x, y in zip(tips, inner)][:a - 1:-1], ch)
    return p.tidy()


LEAST = (4, 'cba'), (3, 'tsrqp'), (3, 'EDCBA'), (3, 'UTSR')


def layers(draw, pose):
    return compose([p for p in draw(pose) if p], DARK, least=LEAST)


def ink(draw, pose):
    return flat(layers(draw, pose), PAL)
