"""How the Thornwall Sentinel is drawn. All of it is solids laid out once (lib/plate.py) and seen from all eight sides; at each place one sees what is nearest there. What it is made of is a pattern
of its own, laid on the solid itself: canes twisted like a rope (`cord`), plaited on the slant like a basket (`plait`), or woven in and out between posts, as hurdles are (`hurdle`). Each cane is round, and
lit from the upper left like all the rest, whichever way it is turned. Eyes, the bird and the silver leaf are placed by the pixel."""
import math

from handdrawn.sentinel.drawing import spot
from handdrawn.warden import drawing as ice
from lib.pen import Canvas, Part, compose, flat
from lib.plate import LIGHT, Frame, along, cross, dot, look, ring, step, turned, unit

from .palette import DARK, PAL
from .skeleton import DEPTH, NEST, clamp, mix, near

W, H, CX, GY = 196, 156, 98, 120                    # the cell, its middle and the ground row under it
TAU = math.tau
SIDE = {1: 'right', -1: 'left'}
CANE, WILLOW, ROT = 'abcdef', '123456', 'pqrs'


def canvas():
    return Canvas(W, H, CX, GY)


class Eye(ice.Eye):
    dark = DARK
    deep = dict(zip('fedcb65432vutihgxw', 'edcba54321utbhgawc'))

    def depth(self, q):
        return -self.v.s * q[0] + self.v.c * q[1] + DEPTH * q[2]

    def mark(self, part, q, ch, snap=(0, 0), slack=2.6):
        """One pixel on a part of it, if one sees that place."""
        x, z = self.v.at(*q)
        k = math.floor(x + snap[0]), math.floor(z + snap[1])
        it = self.at.get(k)
        if it and it[2] == part and it[0] <= self.depth(q) + slack:
            self.at[k] = it[0], ch, part, True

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


def hose(e, pts, thick, aside, snap, n=14):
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


# ---- what it is made of
def lit(s, axis, da, dt):
    """The light where its surface rises by da for each pixel round it and by dt for each along its axis (as one sees that)."""
    r = cross(s.n, axis)
    return dot(unit(tuple(n - da * a - dt * u for n, a, u in zip(s.n, r, axis))), LIGHT)


def tone(light, ramp=CANE, dim=0, at=(-.12, .3, .64, .87)):
    return ramp[clamp(step(light, *at) - dim, 0, len(ramp) - 1)]


def cord(e, s, axis, thick, strands=4, pitch=9.0, start=0.0, ramp=CANE, dim=0, deep=1.1):
    """A rope of canes: so many strands round it, each goes round once in strands x pitch pixels."""
    p = s.a / 360 * strands + s.t / pitch + start
    y = p - math.floor(p)
    u, w = strands / (TAU * max(1, thick)), 1 / pitch
    k = -deep * (2 * y - 1) / math.hypot(u, w)
    if y < .16:
        return ramp[clamp(step(s.light, .5) - dim, 0, 5)]
    return tone(lit(s, axis, k * u, k * w), ramp, dim)


def plait(s, u, v, ramp=CANE, dim=0):
    """Canes plaited on the slant, over one and under the next: u and v count the strands that go down to the right and up to the right."""
    a, b = math.floor(u), math.floor(v)
    falls = (a + b) % 2 == 0                        # which of the two lies on top here
    q, l = (u - a, v - b) if falls else (1 - (v - b), u - a)                                  # across the strand, 1 at its upper side; along it
    k = step(s.light, -.08, .4, .8) - 1
    if q < .17:
        return ramp[clamp(k - dim, 0, 1)]
    end = min(l, 1 - l)                             # (where it dives under its neighbour it is darker)
    n = 1 + (q > .36) + (q > .6) + (q > .8 and end > .2 and not falls) - (end < .13)
    return ramp[clamp(n + k - dim, 0, 5)]


def hurdle(s, k, w, up, dim=0):
    """Rods of grey willow woven in and out between posts of living cane (in one colour it was a brick wall). k: which post one is at (whole numbers are posts), w: which rod; up: whether the light
    falls on that rod's upper or its lower side."""
    row = math.floor(w)
    q = w - row if up else 1 - (w - row)
    i = round(k)
    d, h, b = k - i, math.cos(math.pi * (k + row)), step(s.light, .02, .56) - 1
    if (i + row) % 2 and abs(d) < .17:              # a post stands before the rod here
        return CANE[clamp((2 if d > .07 else 3 if d > -.07 else 4) + b - dim, 0, 5)]
    if q < .24:                                     # between two rods it is dark
        return WILLOW[clamp(b - dim, 0, 1)]
    return WILLOW[clamp(1 + (q > .42) + (q > .66 and h > .1) - (h < -.55) + b - dim, 0, 5)]  # (and darker where one dives behind a post)


def rotten(s, x, z, dim=0):
    """The rot: black, with a wet edge, and a little mould."""
    k = math.sin(x * .9 + 1.7 * math.sin(z * .5)) + math.sin(z * .8 - x * .35)
    return ROT[clamp(step(s.light + .16 * k, .2, .78, 1.02) - dim, 0, 3)]


def ragged(a):
    a = math.radians(a)
    return 2.2 * math.sin(3 * a + 1) + 1.6 * math.sin(5 * a) + .9 * math.sin(9 * a + 2)


def thorn(e, part, f, at, way, long=6.0, big=1.5, snap=(0, 0), hook=.35, down=(0, 0, -1)):
    """A thorn: pale, broad at its root and hooked down at its point."""
    a = f(*at)
    d = unit(f.way(*way))
    m = tuple(p + .55 * long * q for p, q in zip(a, d))
    b = tuple(p + .5 * long * (q + hook * w) for p, q, w in zip(m, d, down))
    e.lay(part, hose(e, [a, tuple((p + q) / 2 for p, q in zip(a, m)), m, b], [big, big * .85, big * .6, .28], (0, 0, 1) if abs(d[2]) < .8 else (1, 0, 0), snap, n=8), lambda s: 'tuv'[step(s.light, .05, .5)] if s.t > .14 else 'b')


# ---- the two gateposts it stands on
ROTTED = {1: 5.4, -1: 17.0}                         # how high the rot has climbed


def leg(e, pose, side):
    hip, knee, ankle, foot = pose.leg(side)
    name, snap = f'{SIDE[side]} leg', spot(e.v, hip)
    base = ankle[0], ankle[1], ankle[2] - 3.4
    g = pose.ground()
    top = ROTTED[side] * pose.rot

    def bark(thick, a, b, start):
        f = along(a, b, (1, 0, 0))
        ax = e.way(f.u)

        def paint(s):
            z = f(*s.p)[2] - foot[2]
            if z < top + ragged(s.a) * min(1, pose.rot * 2):
                return rotten(s, s.a / 9, z)
            return cord(e, s, ax, thick, 4, 10.0, start)
        return paint
    e.lay(name, rod(e, hip, knee, ((-.1, 7.2), (.4, 7.6), (1.05, 6.6)), snap), bark(7.2, hip, knee, 0))
    e.lay(name, rod(e, knee, base, ((-.08, 6.6), (.5, 6.4), (.86, 7.6), (1, 9.0)), snap), bark(6.8, knee, base, .3))
    toe = foot[4]
    fan = g.turned((0, 0, 0), toe)
    for i, (d, long, big) in enumerate(((-78, 6, 2.6), (-34, 9.4, 3.0), (6, 11, 3.2), (46, 9, 3.0), (94, 5.6, 2.6), (180, 5, 2.8))):
        c, q = math.cos(math.radians(d)), math.sin(math.radians(d))
        way = fan.way(c, q, 0)
        a = tuple(p + 3.4 * w for p, w in zip(base, way))
        z = foot[2] + max(0, foot[3]) * c * .08
        b = (base[0] + (5 + long * .55) * way[0], base[1] + (5 + long * .55) * way[1], z + 2.0)
        c_ = (base[0] + (5 + long) * way[0], base[1] + (5 + long) * way[1], z + .8)
        e.lay(name, hose(e, [a, tuple((p + r) / 2 for p, r in zip(a, b)), b, c_], [big, big, big * .8, .5], (0, 0, 1), snap, n=10),
              lambda s: rotten(s, s.a / 9, s.t * 9) if top > 3 else tone(s.light))


# ---- its body: a basket, with a nest in it
ROWS = (-4, 10.4, 9.8, 12.4), (0, 12.6, 11.2, 15), (7, 14.8, 12.6, 18.2), (15, 16.2, 13.8, 21), (22, 16.4, 14.6, 23), (28, 14.6, 13.8, 22.4), (33, 11, 11.2, 17), (36.4, 6, 7, 10)
ROUND, HIGH_ = 16, 7.6                              # how many strands go round it, and how high one of its diamonds is


def hole(a, t, undone):
    """Less than 1 inside the niche in its breast, that has a pointed arch as the gate had. Undone, that is torn wide open."""
    z = t - NEST[2] + 1.6
    wide = 25 + 24 * undone
    up = 11.4 + 2.2 * undone
    g = max(abs(a) / wide, -z / (7.4 + 3 * undone)) if z < 0 else math.hypot(a / wide, 0) + (z / up) ** 1.7
    if z < 0:
        g = max(g, math.hypot(a / wide / 1.08, -z / (8 + 3 * undone)))
    if undone > .15:
        g /= 1 + .15 * undone * math.sin(7 * math.atan2(z, a / 3.2) + 1)
    return g


def back(a, t):
    """Less than 1 where its back has rotted away."""
    b = (a % 360) - 180
    q = math.atan2(t - 15, b / 3.2)
    return math.hypot((b + 5) / 42, (t - 15) / 10.6) / (1 + .16 * math.sin(5 * q + 1) + .09 * math.sin(9 * q))


def basket(e, pose):
    c, h = pose.chest(), pose.hips()
    snap = e.body_snap = spot(e.v, h.o)
    b = pose.breath
    rings = [[(x * (1 + .045 * b * (t > 3)), y * (1 + .03 * b * (t > 3)), t) for x, y, _ in ring(t, f, k, w, n=30, square=.1)] for t, f, k, w in ROWS]
    shine = clamp(pose.glow, 0, 2)

    def lining(s):                                  # what one sees through the holes: the dark in there, and the light of the nest on it
        d = math.hypot(s.p[1], (s.p[2] - NEST[2] - 1) * .9)
        k = shine * (17 - d) / 9
        return 'o' if k < .22 else 'a' if k < .5 else 'B' if k < 1.15 else 'C'
    e.lay('nest', loft(e, c, [[(x * .84, y * .84, z) for x, y, z in r[::-1]] for r in rings], snap, caps=False), lining)                                  # (its far inner side)

    def weave(s):
        a, t = s.a, s.t
        if s.cap:
            return 'b'
        g, r = hole(a, t, pose.undone), 9 if pose.rot <= 0 else back(a, t) + 2 * (1 - pose.rot)
        if g < 1 or r < 1:
            return None
        base = plait(s, a / 360 * ROUND + t / HIGH_, a / 360 * ROUND - t / HIGH_)
        if r < 1.36:
            return rotten(s, a / 4, t)
        if g < 1.24:                                # the canes bend round the hollow
            if g < 1.13 and shine > .3:             # (the light of the nest lies on them)
                return ('CDE' if shine > 1.2 else 'BCD')[step(t, NEST[2] - 4, NEST[2] + 4)]
            return 'cde'[step(s.light, .1, .6)]
        return base
    e.lay('basket', loft(e, c, rings, snap), weave)
    belt = turned((-3.6, 11, 10.4, 14), (-1.6, 13.4, 12.4, 16.6), (1.2, 13.4, 12.4, 16.6), (3.0, 11, 10.4, 14.4), n=24)
    e.lay('belt', loft(e, h, belt, snap), lambda s: cord(e, s, e.way(h.u), 15, 9, 7.0, 0, dim=0) if not s.cap else 'b')
    nest(e, pose, c, snap)


def nest(e, pose, c, snap):
    """Moss and twigs, and somebody small asleep on them."""
    f = c.turned((NEST[0] + .6, 0, NEST[2] - 5.4 + clamp(-pose.lean * .17, -1, 4.6)), 0, -pose.lean * .5)              # (as it leans back one still looks in at them)
    bowl = turned((-5.4, 3.0), (-4.4, 5.4), (-2, 7.2), (0, 7.6), (0, 5.8), (-2, 4.6), n=18)

    def twigs(s):
        k = math.sin(math.radians(s.a) * 7 + s.t * 1.7)                                      # (twigs, laid round and round)
        return 'ghi'[clamp(step(s.light + .45 * k, .1, .74), 0, 2)]
    e.lay('nest', loft(e, f, bowl, snap, caps=False, inside=True), twigs)
    if 'bird' not in pose.gone:
        bird(e, pose, f, snap)


# the nightingale, asleep: from the side as it sits across the nest, and from the front or from behind. It shines of its own accord
BIRD = {'side': ('......EE..', '.....EFFE.', '....EFFCEi', '.DEEFFFFE.', 'DDCDEEFFE.', 'C.CCDDEE..'), 'front': ('..EE..', '.EFFE.', '.CiCE.', 'EFFFED', 'DEFFED', '.DEED.')}


def bird(e, pose, f, snap):
    across = e.way(f.r)[0]                          # it looks to the Sentinel's left
    rows = BIRD['side' if abs(across) > .5 else 'front']
    if across > 0:
        rows = [r[::-1] for r in rows]
    q = f(0, 0, 0)
    x, z = e.v.at(*q)
    x, z, w = near(x + snap[0] - len(rows[0]) / 2), near(z + snap[1]) - 1, len(rows[0])
    dull = dict(zip('FEDCi', 'ihhgi'))
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch != '.':
                k = x + i, z + len(rows) - 1 - j
                it = e.at.get(k)
                if it is None or it[2] == 'nest' and it[0] < e.depth(q) + 9 or it[0] < e.depth(q):
                    e.at[k] = max(e.depth(q) + 2, it[0] if it and it[2] == 'nest' else -99), ch if pose.glow > .3 else dull[ch], 'nest', True


# ---- its shoulders, and the two halves of the arch
def shoulder(e, pose, side):
    c = pose.chest()
    name, snap = f'{SIDE[side]} shoulder', e.body_snap
    f = c.turned((SHOULDER_AT[0], side * SHOULDER_AT[1], SHOULDER_AT[2]), 0, 0, side * 24)
    rows = turned((-8.6, 5.0), (-5.4, 9.0), (-1, 11.0), (3.4, 10.6), (7.4, 7.8), (9.8, 3.4), n=20)
    ax = e.way(f.u)
    e.lay(name, loft(e, f, rows, snap), lambda s: 'b' if s.cap else cord(e, s, ax, 9.4, 6, 13.0 * side, .2))
    for at, way, long in (((3, side * 9.6, 3), (.2, side * 1, .5), 8), ((8.6, side * 4.6, 2.4), (.9, side * .5, .35), 7), ((-7, side * 7.4, 2), (-.7, side * .8, .4), 7)):
        thorn(e, name, f, at, way, long, 1.9, snap)


SHOULDER_AT = 0.0, 22.6, 30.0


def horn_path(pose, side):
    """Along half of the arch: [(a place, how thick it is there)]"""
    c = pose.chest()
    tip = lambda p: p.chest()(-6, side * 12, 58)
    lag = pose.lag(1.6, tip, 7)
    near_ = pose.arch                               # 1: the halves meet
    out = []
    path = ((-3, 20.6, 33), (-4.6, 25.2, 38.4), (-5.6, 27, 44), (-6.2, 26, 49.6), (-6.4, 22.4, 54.8), (-6.2, 17.4 - 2 * near_, 59.2), (-5.8, 11.8 - 10 * near_, 62.8 + near_))
    for i, (x, y, z) in enumerate(path):
        k = i / (len(path) - 1)
        q = c(x + pose.sway[0] * k * k, side * y + pose.sway[1] * k * k, z)
        out.append((tuple(p + w * k * k for p, w in zip(q, lag)), (5.2, 5.0, 4.6, 4.1, 3.6, 3.1, 2.5)[i]))
    return out


def horn(e, pose, side):
    """Half of the arch that stood over the gate: three canes in one, broken off."""
    c, near_ = pose.chest(), pose.arch
    name, snap = f'{SIDE[side]} arch', e.body_snap
    pts, thick = zip(*horn_path(pose, side))

    def bark(s):
        p = s.a / 360 * 3 + s.t * 5.2
        y = p - math.floor(p)
        if y < .17:
            return 'a'
        return tone(s.light - .55 * (2 * y - 1.1) * (1 if s.light > .2 else .6))
    e.lay(name, hose(e, pts, thick, c.f, snap, n=14), bark)
    g = Frame((0, 0, 0), c.f, c.r, c.u)
    for i, way, long in ((1, (.35, side * 1, .1), 7), (2, (-.5, side * 1, .4), 8), (3, (.3, side * 1, .6), 7.6), (4, (-.3, side * .9, .8), 6.6)):
        q = pts[i]
        d = unit(c.way(*way))
        thorn(e, name, Frame(tuple(p + thick[i] * .6 * w for p, w in zip(q, d)), g.f, g.r, g.u), (0, 0, 0), way, long, 1.7, snap, .3)
    if near_ < .6:                                  # it is splintered where it broke
        for (x, y, z), (fx, fy, fz), big in (((0, -.2, .6), (0, -3.6, 6.4), 2.2), ((1.0, -1.8, -.6), (.6, -3.4, 1.8), 1.5), ((-.8, 1.6, .4), (-.4, -.4, 3.4), 1.4)):
            a = tuple(p + w for p, w in zip(pts[-1], c.way(x, side * y, z - 1.4)))
            b = tuple(p + w for p, w in zip(a, c.way(fx, side * fy, fz)))
            e.lay(name, hose(e, [a, tuple((p + q) / 2 for p, q in zip(a, b)), b], [big, big * .7, .3], c.f, snap, n=8), lambda s: tone(s.light + .25))


# ---- its head: a knot of canes with a dark door in it
SKULL = (-8.4, 3.4, 4.6, 4.4), (-5.2, 7.4, 7.2, 7.6), (-.6, 8.8, 8.4, 8.6), (4.0, 8.2, 8.4, 8.0), (8.4, 5.6, 6.6, 5.8), (12, 2.6, 3.6, 2.6), (14, .5, .9, .5)


def door(a, t):
    """Less than 1 inside the opening it looks out of: a pointed arch."""
    top = 7.6 - abs(a) * .13
    if t > 0:
        return max(abs(a) / 50, t / max(.5, top))
    return max(abs(a) / 50, -t / 5.6)


def head(e, pose):
    f = pose.head()
    snap = e.head_snap = spot(e.v, f.o)
    ax = e.way(f.u)

    def knot(s):
        g = door(s.a, s.t)
        if g < 1:
            return 'o'
        if g < 1.3 and abs(s.a) < 66:
            return tone(s.light + .3)
        return cord(e, s, ax, 7, 5, 11.0, .1)
    e.lay('head', loft(e, f, [ring(t, a, b, c, n=20) for t, a, b, c in SKULL], snap), knot)
    for side in (1, -1):
        thorn(e, 'head', f, (5.4, side * 4.8, 8.0), (.5, side * .75, .6), 7, 1.6, snap, -.25)
        thorn(e, 'head', f, (-1, side * 7.4, 5.8), (-.3, side * 1, .6), 6.4, 1.6, snap, -.25)
    eyes(e, pose, f, snap)


# its eyes: by the pixel, from the outer corner to its nose; front, half, side
EYES = {
    'lit': (('H..', 'IH.', '.HG'), ('IH', 'HG')), 'mad': (('IH.', 'JIH', '.HG'), ('JI', 'HH')), 'wide': (('HIH', 'IJI', 'HIH'), ('IJ', 'HI')), 'shut': (('...', 'GGG', '...'), ('GG', '..')),
    'dizzy': (('H.H', '.I.', 'H.H'), ('H.', '.H')), 'soft': (('.I.', 'IJI', '.I.'), ('IJ', '.I')), 'out': ((), ()),
}


def eyes(e, pose, f, snap):
    turn = dot(f.f, unit((-e.v.s, e.v.c, 0)))       # 1: it looks at us, 0: from the side
    if turn < -.3:
        return
    for side in (1, -1):
        facing = dot(unit(f.way(.9, side * .42, 0)), unit((-e.v.s, e.v.c, 0)))
        if facing < .12:
            continue
        rows = EYES[pose.eye][0 if facing > .5 else 1]
        q = f(7.8, side * 3.7, .4)
        x, z = e.v.at(*q)
        out = 1 if e.v.at(*f.way(0, side, 0))[0] > 0 else -1
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch != '.':
                    k = near(x + snap[0] - .5) + (len(row) // 2 - i) * out, near(z + snap[1] - .5) + 1 - j
                    it = e.at.get(k)
                    if it and it[2] == 'head' and it[0] <= e.depth(q) + 5:
                        e.at[k] = it[0], ch, 'head', True


# ---- its arms, and the two wings of the gate on them
def arm(e, pose, side):
    a, el, w = pose.arm(side)
    name, snap = f'{SIDE[side]} arm', e.body_snap
    f1, f2 = along(a, el, (1, 0, 0)), along(el, w, (1, 0, 0))
    e.lay(name, rod(e, a, el, ((-.1, 6.0), (.4, 6.2), (1.05, 5.4)), snap), lambda s: 'b' if s.cap else cord(e, s, e.way(f1.u), 6, 4, 9.0 * side))
    e.lay(name, rod(e, el, w, ((-.16, 4.4), (.1, 5.8), (.6, 5.0), (1, 4.2)), snap), lambda s: 'b' if s.cap else cord(e, s, e.way(f2.u), 5.2, 4, 9.0 * side, .4))
    b = unit(tuple(p - q for p, q in zip(el, w)))
    thorn(e, name, Frame(el), (0, 0, 0), tuple(.8 * p + q for p, q in zip(b, (-.3, side * .5, .3))), 9, 2.2, snap, .2)
    hand(e, pose, side, el, w, f'{SIDE[side]} hand', snap)
    wing(e, pose, side, snap)


LONG, HIGH, FAT, ROD, POSTS = 33.0, 11.4, 1.7, 3.8, 4.6    # a wing of the gate: how long, half as high as it is, half as thick; how thick its rods are, how many posts it has


def wing(e, pose, side, snap):
    """A hurdle: seven rows of rods woven round five uprights, which stick out above and below; at its edge one half of the silver leaf."""
    f, name = pose.wing(side), f'{SIDE[side]} wing'
    off = 6.0                                       # it lies on the outside of the arm
    o = f(off, 0, -6.0)
    f = Frame(o, f.f, f.r, f.u)
    r = e.way(f.r)
    lies = r[0] * LIGHT[0] + r[1] * LIGHT[1] > 0      # which side of its rods is the lit one
    up = side                                       # which way the upper edge of the gate is on it
    rings = [[(x, y, t) for x, y in ((FAT, -HIGH), (FAT, -HIGH / 3), (FAT, HIGH / 3), (FAT, HIGH), (-FAT, HIGH), (-FAT, HIGH / 3), (-FAT, -HIGH / 3), (-FAT, -HIGH))] for t in (0, LONG / 3, LONG * 2 / 3, LONG)]
    gap = LONG / POSTS

    def rods(s):
        x, y, t = s.p
        if abs(x) < FAT - .05 and (abs(y) > HIGH - .05 or s.cap):
            return tone(s.light, WILLOW, 1)
        return hurdle(s, t / gap - .3, (y + HIGH) / ROD, lies)
    e.lay(name, loft(e, f, rings, snap, hard=True), rods)
    for i in range(5):                              # its uprights, pointed above, short below
        t = (i + .3) * gap
        if t > LONG - 1:
            continue
        for way, long in ((up, 4.6), (-up, 2.4)):
            a, b = f(0, way * (HIGH - .4), t), f(0, way * (HIGH + long), t)
            e.lay(name, rod(e, a, b, ((0, 1.5), (.5, 1.4), (1, .5)), snap, n=8), lambda s: tone(s.light, CANE, 0, (-.1, .3, .6, .85, .96)))
    leaf(e, f, side, name, snap)


def leaf(e, f, side, name, snap):
    """Its half of the clasp: a leaf of silver, cut along its rib."""
    for x in (FAT + 1.0, -FAT - 1.0):
        q = f(x, 0, LONG)
        if dot(f.way(1 if x > 0 else -1, 0, 0), (-e.v.s, e.v.c, DEPTH)) <= .05:
            continue
        r, u = e.way(f.r), e.way(f.u)
        X, Z = e.v.at(*q)
        shape = []
        for y in range(-7, 8):
            wide = 5.6 * math.cos(y / 7.6 * math.pi / 2) ** .8
            for d in range(0, 7):
                if d <= wide:
                    shape.append((y, d, wide))
        for y, d, wide in shape:
            for hy in (-.25, .25):
                for hd in (-.25, .25):
                    p = X + r[0] * (y + hy) - u[0] * (d + hd) + snap[0], Z + r[1] * (y + hy) - u[1] * (d + hd) + snap[1] + DEPTH * -(r[2] * (y + hy) - u[2] * (d + hd))
                    k = math.floor(p[0]), math.floor(p[1])
                    it = e.at.get(k)
                    if it and it[2] == name and it[0] < e.depth(q) + 14:
                        ch = 'E' if d < 1 else 'D' if wide - d < 1.2 else 'F' if (y * side) % 3 == 1 and d > 1 else 'E'
                        e.at[k] = it[0], ch, name, True


def hand(e, pose, side, el, w, name, snap):
    """Four long fingers and a thumb, all thorn at their ends."""
    i = 0 if side > 0 else 1
    how, points = pose.hands[i], pose.ways[i]
    g = pose.ground()
    way = unit(g.way(*points)) if points else unit(tuple(q - p for p, q in zip(el, w)))
    palm = tuple(p + 2.4 * q for p, q in zip(w, way))
    e.lay(name, ball(e, palm, 4.6, snap, 12), lambda s: tone(s.light))
    face = pose.wing(side)
    out = face.f                                    # the back of its hand looks where the wing looks
    d = dot(out, way)
    out = unit(tuple(p - d * q for p, q in zip(out, way))) if abs(d) < .95 else g.r
    broad = cross(way, out)
    curl = {'loose': .55, 'open': .05, 'fist': 1.5, 'flat': -.1}[how]
    long = {'loose': 1, 'open': 1.15, 'fist': .8, 'flat': 1.1}[how]
    for k in (-1.5, -.5, .5, 1.5):
        v = unit(tuple(p + pose.spread * .55 * k * q for p, q in zip(way, broad)))
        a = tuple(p + 1.6 * q + 1.7 * k * r for p, q, r in zip(palm, v, broad))
        b = tuple(p + 5.6 * long * (q - .3 * curl * o) for p, q, o in zip(a, v, out))
        c = tuple(p + 5.4 * long * unit(tuple(m * math.cos(curl) - n * math.sin(curl) for m, n in zip(v, out)))[j] for j, p in enumerate(b))
        e.lay(name, hose(e, [a, tuple((p + q) / 2 for p, q in zip(a, b)), b, tuple((p + q) / 2 for p, q in zip(b, c)), c], [1.9, 1.8, 1.6, 1.1, .3], broad, snap, n=8), lambda s: 'tuv'[step(s.light, .0, .5)] if s.t > .62 else tone(s.light))
    t = unit(tuple(.5 * p - side * q - .5 * o for p, q, o in zip(way, broad, out)))
    a = tuple(p + 2.0 * q for p, q in zip(palm, t))
    b = tuple(p + 5 * q for p, q in zip(a, t))
    e.lay(name, hose(e, [a, tuple((p + q) / 2 for p, q in zip(a, b)), b], [1.8, 1.4, .3], broad, snap, n=8), lambda s: 'tuv'[step(s.light, .0, .5)] if s.t > .55 else tone(s.light))


# ---- what still hangs from its back: the canes it tore off when it left the wall
TRAILS = ((-9, -14, 30, 17, .0), (-12, -5, 25, 23, .3), (-12.6, 5, 30, 20, .55), (-9, 14, 26, 15, .8))


def trails(e, pose):
    c, g = pose.chest(), pose.ground()
    short = clamp(1 + pose.lean / 34, .34, 1)       # (as it leans back they lie under it)
    for n, (f, r, z, long, late) in enumerate(TRAILS):
        long *= short
        root = lambda p, q=(f, r, z): p.chest()(*q)
        a = root(pose)
        pts = []
        for i in range(8):
            k = i / 7
            then = tuple(p + w for p, w in zip(a, pose.lag(2.2 * k, root, 6.5 * k + .01)))
            s = math.sin(TAU * (pose.flow - .35 * k + late)) * 1.8 * k
            out = c.way(-1, r * .03, 0)
            q = [then[j] + out[j] * short * (6 * math.sin(math.pi * min(1, k * .8)) ** .8 + 2 * k) + c.r[j] * s + g.f[j] * pose.sway[0] * k + g.r[j] * pose.sway[1] * k for j in range(3)]
            q[2] = max(1.2, then[2] + 5 * math.sin(math.pi * min(1, k * 2.2)) * (k < .46) - (long * k * k) * .98)
            pts.append(tuple(q))
        thick = [1.7, 1.7, 1.6, 1.5, 1.3, 1.1, .8, .3]
        e.lay('trails', hose(e, pts, thick, c.r, e.body_snap, n=10), lambda s: tone(s.light - .2 * math.sin(s.t * 40)))
        for i in (3, 5):
            side = 1 if (i + n) % 2 else -1
            thorn(e, 'trails', Frame(pts[i], c.f, c.r, c.u), (0, 0, 0), (-.5, side, .1), 3.6, 1.0, e.body_snap, .3)


# ---- blackthorn flowers before it has a leaf: white, all over the bare black wood
FLOWER = ('x',), ('.x.', 'xzx', '.x.'), ('xyx', 'yzy', 'xyx'), ('.yy.', 'yxzy', 'yzxy', '.yy.')


def girth(t):
    """How far it is from its middle to the front, the back and the side of the basket at t."""
    for a, b in zip(ROWS, ROWS[1:]):
        if a[0] <= t <= b[0]:
            k = (t - a[0]) / (b[0] - a[0])
            return tuple(p + (q - p) * k for p, q in zip(a[1:], b[1:]))
    return ROWS[-1][1:]


def sprigs(pose):
    """Where the blossom opens: [(the place, the parts it may lie on, when: 0 to 1)]"""
    c, out = pose.chest(), []
    for n in range(76):
        a, t = 360 * (n * .7549 % 1), 1 + 34 * (n * .5698 % 1)
        if hole((a + 180) % 360 - 180, t, 0) < 1.5:
            continue
        f, b, w = girth(t)
        x, y = math.cos(math.radians(a)), math.sin(math.radians(a))
        out.append((c(x * (f if x > 0 else b), y * w, t), ('basket', 'belt'), .15 + .75 * (n * .382 % 1)))
    for side in (1, -1):
        name, path = SIDE[side], horn_path(pose, side)
        for n in range(40):
            i, a = 6 * (n * .7549 % 1), math.tau * (n * .5698 % 1)
            j = min(int(i), len(path) - 2)
            q = mix(path[j][0], path[j + 1][0], i - j)
            thick = path[j][1] * .8
            out.append((tuple(p + thick * w for p, w in zip(q, c.way(math.cos(a), math.sin(a) * .7, math.sin(a) * .7))), (f'{name} arch', f'{name} shoulder'), .05 + .8 * (n * .618 % 1)))
        for n in range(20):
            a, t = 360 * (n * .7549 % 1), -6 + 14 * (n * .5698 % 1)
            f = c.turned((SHOULDER_AT[0], side * SHOULDER_AT[1], SHOULDER_AT[2]), 0, 0, side * 24)
            out.append((f(10 * math.cos(math.radians(a)), 10 * math.sin(math.radians(a)), t), (f'{name} shoulder', f'{name} arm', f'{name} arch'), .1 + .7 * (n * .382 % 1)))
        a, el, w = pose.arm(side)
        for n in range(16):
            q = mix(a, el, .2 + .8 * (n * .7549 % 1)) if n % 2 else mix(el, w, .8 * (n * .5698 % 1))
            out.append((tuple(p + 5.4 * d for p, d in zip(q, unit((math.cos(n * 2.1), math.sin(n * 2.1), .5)))), (f'{name} arm',), .3 + .6 * (n * .382 % 1)))
        hip, knee, ankle, _ = pose.leg(side)
        for n in range(11):
            q = mix(hip, knee, n * .7549 % 1) if n % 2 else mix(knee, ankle, n * .5698 % 1)
            out.append((tuple(p + 6.4 * d for p, d in zip(q, (math.cos(n * 2.1), math.sin(n * 2.1), .1))), (f'{name} leg',), .4 + .55 * (n * .382 % 1)))
    h = pose.head()
    for n in range(14):
        a, t = 360 * (n * .7549 % 1), 3 + 8 * (n * .5698 % 1)
        if abs((a + 180) % 360 - 180) < 62 and t < 9.6:                                        # (its face stays free)
            continue
        out.append((h((8 - .5 * t) * math.cos(math.radians(a)), (8 - .5 * t) * math.sin(math.radians(a)), t), ('head',), .35 + .5 * (n * .382 % 1)))
    return out


def blossom(e, pose):
    if pose.bloom > 0:
        flowers(e, sprigs(pose), pose.bloom)


def flowers(e, places, much):
    for q, on, when in places:
        size = int(clamp((much * 1.3 - when) * 7, 0, 4))
        if not size:
            continue
        rows, snap = FLOWER[size - 1], e.head_snap if on == ('head',) else e.body_snap
        x, z = e.v.at(*q)
        x, z, d = near(x + snap[0] - len(rows) / 2), near(z + snap[1] - len(rows) / 2), e.depth(q)
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                k = x + i, z + len(rows) - 1 - j
                it = e.at.get(k)
                if ch != '.' and it and it[2] in on and it[0] <= d + 3.4:
                    e.at[k] = it[0], ch, it[2], True


LEAST = (4, 'fedcba'), (4, '654321'), (4, 'srqp'), (3, 'vut'), (3, 'ihg')


def layers(draw, pose):
    return compose([p for p in draw(pose) if p], DARK, least=LEAST)


def ink(draw, pose):
    return flat(layers(draw, pose), PAL)
