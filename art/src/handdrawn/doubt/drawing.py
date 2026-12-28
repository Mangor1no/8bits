"""How Lio's Doubt is drawn. Solids laid out once (lib/plate.py), seen from all eight sides, at each place what is nearest (Eye); all of them in his own units, and `k` says how many pixels a unit has, so each of
his three sizes is drawn anew and a line is always one pixel wide. His face is placed pixel by pixel, for each size and for each view. The hair is Lio's, and it won't lie down."""
import math

from PIL import Image, ImageChops

from handdrawn.sentinel.drawing import spot as _spot
from handdrawn.vanguard.drawing import Eye as Base
from lib.pen import Canvas, Part, compose, curve, flat, lick, pinholes, ribbon
from lib.plate import Frame, along, cross, dot, look, ring, step, turned, unit

from .palette import DARK, FAR, PAL
from .skeleton import DEPTH, HANDLE, TWIGS, clamp, heading, mix, near

W, H, CX, GY = 148, 142, 74, 114                    # the cell, its middle and the ground row under it
TAU = math.tau
SIDE = {1: 'right', -1: 'left'}


def canvas():
    return Canvas(W, H, CX, GY)


class Eye(Base):
    """k: how many pixels a unit of him has. All places are given in his units."""
    dark, deep, k = DARK, FAR, 1.0

    def px(self, q):
        """Where a place of his shows, in pixels."""
        return self.v.at(*(self.k * c for c in q))

    def far(self, q):
        return self.depth(tuple(self.k * c for c in q))

    def spot(self, q):
        return _spot(self.v, tuple(self.k * c for c in q))

    def lay(self, part, seen, paint):
        super(Base, self).lay(part, {q: s for q, s in seen.items() if (q[1] + .5 + DEPTH * s.near) / (1 + DEPTH * DEPTH) > -.3}, paint)

    def close(self):
        """A place that nothing covers, with something on all four sides of it, is no hole: it takes what is beside it."""
        beside = lambda x, y: [self.at.get(q) for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))]
        for x, y in {(x + i, y + j) for x, y in self.at for i, j in ((1, 0), (0, 1))} - set(self.at):
            by = beside(x, y)
            if all(by):
                d, ch, part, _ = max(by, key=lambda o: o[0])
                self.at[x, y] = d, ch, part, False

    def put(self, q, ch, part, over=0.0, on=None):
        """One pixel at (across, up), on a part of his that one sees there; over: so much nearer."""
        it = self.at.get(q)
        if it and it[2] in (on or (part,)):
            self.at[q] = it[0] + over, ch, part, True
            return True

    def stamp(self, q, rows, part, on, flip=False):
        """Rows of tones, top first, from (across, up)."""
        for j, row in enumerate(rows):
            for i, ch in enumerate(row[::-1] if flip else row):
                if ch != '.':
                    self.put((q[0] + i, q[1] - j), ch, part, on=on)


def loft(e, f, rings, snap=None, caps=True, hard=False, placed=None, inside=False, grow=1.0):
    if e.k == grow == 1 and not placed:
        return look(e.v, f, rings, DEPTH, e.spot(f.o) if snap is None else snap, hard=hard, caps=caps, inside=inside)
    there = placed or [[f(*(grow * c for c in p)) for p in r] for r in rings]
    return look(e.v, f, rings, DEPTH, e.spot(f.o) if snap is None else snap, hard=hard, caps=caps, placed=[[tuple(e.k * c for c in q) for q in r] for r in there], inside=inside)


def rod(e, a, b, rows, snap, front=(1, 0, 0), n=12, hard=False):
    """A limb or a stick from a to b: rows of (how far along, how thick)."""
    d = math.dist(a, b)
    return loft(e, along(a, b, front), turned(*((t * d, r) for t, r in rows), n=n), snap, hard=hard)


def ball(e, q, big, snap, n=12, f=None):
    f = f or Frame()
    return loft(e, Frame(q, f.f, f.r, f.u), turned(*((big * math.sin(math.radians(a)), max(.3, big * math.cos(math.radians(a)))) for a in (-80, -50, -20, 20, 50, 80)), n=n), snap)


def hose(e, pts, thick, aside, snap, n=12, inside=False):
    """A tube through these places, so thick at each (or so deep and so wide); aside: about where its side is."""
    m, rings, placed = len(pts) - 1, [], []
    wheel = [(math.cos(TAU * j / n), math.sin(TAU * j / n)) for j in range(n)]
    for i, q in enumerate(pts):
        way = unit(tuple(y - x for x, y in zip(pts[max(0, i - 1)], pts[min(m, i + 1)])))
        side = aside[i] if isinstance(aside, list) else aside
        d = dot(side, way)
        r = unit(tuple(p - d * w for p, w in zip(side, way)))
        ahead = cross(r, way)
        a, b = thick[i] if isinstance(thick[i], tuple) else (thick[i],) * 2
        rings.append([(c, s, i / m) for c, s in wheel])
        placed.append([tuple(q[k] + a * c * ahead[k] + b * s * r[k] for k in range(3)) for c, s in wheel])
    return loft(e, Frame(pts[0]), rings, snap, caps=False, placed=placed, inside=inside)


def tones(ramp, *at):
    """A painter: the tones of a ramp, from where so much light falls."""
    return lambda s, more=0.0, dim=0: ramp[clamp(step(s.light + more, *at) - dim, 0, len(ramp) - 1)]


CLOTH = tones('abcd', -.02, .46, .84)
SKIN = tones('jklm', -.05, .3, .74)
APRON = tones('fghi', .0, .42, .8)
WOOL = tones('tuvwx', -.3, .0, .42, .86)
LEATHER = tones('yzAB', .0, .5, .86)
WOOD = tones('CDEF', -.1, .36, .8)


# ---- his body
CHEST = [ring(t, a, b, c, n=22) for t, a, b, c in ((-2.4, 6.7, 6.2, 7.2), (2, 7.0, 6.5, 7.7), (7, 7.2, 6.6, 8.4), (12, 6.8, 6.4, 9.0), (15.6, 5.8, 5.8, 8.6), (18.2, 3.9, 4.2, 5.8), (19.4, 2.4, 2.4, 3.2))]
SKIRT = [ring(t, a, b, c, n=26) for t, a, b, c in ((-9.6, 9.4, 8.8, 10.2), (-6, 8.6, 8.0, 9.3), (-2, 7.6, 7.0, 8.1), (1.6, 7.0, 6.5, 7.5))]
FLAP = [ring(t, a, a, c, n=30) for t, a, c in ((-15.4, 10.9, 12.0), (-10, 10.4, 11.4), (-5, 9.1, 10.0), (-1.2, 7.9, 8.6), (1.4, 7.5, 8.1))]


def body(e, pose):
    c, h = pose.chest(), pose.hips()
    snap = e.hip_snap = e.spot(h.o)
    e.chest_snap = e.spot(c.o)
    f = pose.fat

    def tunic(s):
        a, t = abs(s.a), s.t
        if a < 42 - .5 * max(0, t - 6) and t < 14.4:                                          # the bib
            return 'f' if a > 37 - .5 * max(0, t - 6) or t > 13.4 else APRON(s)
        if t >= 14.4 and 21 < a < 38:                                                          # its straps, over his shoulders
            return 'g' if s.light > .2 else 'f'
        if a > 138 and t > 1:
            x = 180 - a
            if abs(x - (t - 1) * 2.1) < 5.5:                                                   # and crossed on his back
                return 'g' if s.light > .2 else 'f'
        if t < 1.4:
            return 'f'                                                                         # its strings
        return CLOTH(s, .14 * math.sin(math.radians(s.a) * 5 + .4 * t))
    e.lay('body', loft(e, c, CHEST, e.chest_snap, grow=f ** .5, caps=False), tunic)
    g = Frame(h.o, *_level(h, .55))
    lag = _lag(pose, lambda p: p.hips().o, 1.6, 4)

    def swung(rings, more=0.0):
        return [[tuple(q + lag[k] * max(0, -p[2] / 12) ** 1.3 for k, q in enumerate(g(p[0] * f ** .5, p[1] * f ** .5, p[2]))) for p in r] for r in rings]
    e.lay('skirt', loft(e, g, SKIRT, snap, placed=swung(SKIRT), caps=False, inside=True), lambda s: 'a' if s.t < -8.6 else CLOTH(s, .34 * math.sin(math.radians(s.a) * 7 + 2 * math.sin(TAU * pose.flow)) * (s.t < -1)))

    def flap(s):
        a, t = abs(s.a), s.t
        if a > 60 + .9 * t * (t > -12):
            return None
        if t < -14.4 or a > 54 + .9 * t * (t > -12):
            return 'f'
        if t < -3 and abs(a - 26) < 13 and t > -9.4:                                           # a pocket on it, with a cloth sticking out
            if t > -4.2:
                return 'f'
        return APRON(s, .22 * math.sin(math.radians(s.a) * 8 + 1))
    e.lay('apron', loft(e, g, FLAP, snap, placed=swung(FLAP), caps=False, inside=True), flap)
    bow(e, pose, c)


def bow(e, pose, c):
    """The bow of his apron, at his back."""
    q = c(-7.0 * pose.fat ** .5, 0, .6)
    back = dot(c.f, unit((-e.v.s, e.v.c, 0)))       # -1: his back is to us
    if back > .3:
        return
    snap = e.chest_snap
    late = _lag(pose, lambda p: p.chest()(-7, 0, .6), 1.4, 5)
    for side in (1, -1):
        w = c.way(-.35, side * .9, .35)
        a = tuple(p + 4.8 * x + .3 * z for p, x, z in zip(q, w, late))
        e.lay('bow', rod(e, q, a, ((0, .7), (.5, 2.0), (.85, 1.7), (1, .5)), snap, n=8), APRON)
        b = tuple(p + x + .8 * z for p, x, z in zip(q, c.way(-1.6, side * 2.2, -7.6), late))
        e.lay('bow', rod(e, q, b, ((0, .8), (1, 1.1)), snap, n=6), lambda s: 'f' if s.light < .3 else 'g')


def _level(f, k):
    """A frame's axes, but tilted only so far (0 upright, 1 as it is)."""
    u = unit(tuple(a * k + b * (1 - k) for a, b in zip(f.u, (0, 0, 1))))
    d = dot(f.f, u)
    x = unit(tuple(a - d * b for a, b in zip(f.f, u)))
    return x, cross(u, x), u


def _lag(pose, of, n, most):
    """How far behind him that place still is."""
    here = of(pose)
    return tuple(clamp(a - b, -most, most) for a, b in zip(pose.past(n, of), here))


# ---- legs: his trousers are too short, his socks have stripes, and his boots are too big
def leg(e, pose, side):
    hip, knee, ankle, foot = pose.leg(side)
    name, snap, f = f'{SIDE[side]} leg', e.hip_snap, pose.fat
    e.lay(name, rod(e, hip, knee, ((-.1, 4.0 * f), (.6, 3.7 * f), (1.05, 3.3 * f)), snap), lambda s: CLOTH(s, -.12))
    d = math.dist(knee, ankle)

    def sock(s):
        t = s.t / d
        if t < .34:
            return CLOTH(s, -.12)
        if t < .42:
            return 'a'
        return ('6' if s.light > .3 else 'P') if int((t - .42) * 6.4) % 2 else ('w' if s.light > .3 else 'v')
    e.lay(name, rod(e, knee, ankle, ((-.05, 3.3 * f), (.33, 3.5 * f), (.36, 2.6 * f), (1, 2.4 * f)), snap), sock)
    x, r, z, up, out = foot
    g = Frame((x, r, z)).turned(yaw=out + pose.turn, pitch=-up)
    snap = e.spot((x, r, z))
    shoe = Frame(g(0, 0, 0), g.u, tuple(-q for q in g.r), g.f)                                  # (along the foot, so that it can be rounded at the toe)
    rows = [ring(t, a, .1, c, n=16, square=.25) for t, a, c in ((-5.0, 1.6, 1.2), (-4.4, 4.2, 3.0), (-1.4, 5.4, 3.8), (1.6, 5.2, 3.9), (5.0, 4.8, 4.5), (8.0, 4.3, 4.3), (10.0, 2.8, 2.8), (10.8, .8, .9))]
    e.lay(name, loft(e, shoe, rows, snap, grow=f ** .5), lambda s: 'y' if s.p[0] < 1.1 else 'z' if 3.2 < s.t < 4.2 else LEATHER(s))
    e.lay(name, rod(e, g(-.4, 0, 3), g(-.4, 0, 7.6), ((0, 3.8 * f), (.7, 4.1 * f), (1, 4.3 * f)), snap), lambda s: 'y' if s.cap else 'A' if s.t > 3.6 else LEATHER(s))


# ---- arms: his sleeves are rolled up, as they are when one bakes
def arm(e, pose, side):
    a, el, w = pose.arm(side)
    name, snap, f = f'{SIDE[side]} arm', e.chest_snap, pose.fat
    e.lay(name, rod(e, a, el, ((-.14, 2.6 * f), (0, 3.6 * f), (.6, 3.3 * f), (.74, 3.0 * f), (.76, 3.7 * f), (1.02, 3.6 * f)), snap), lambda s, d=math.dist(a, el): 'd' if .77 < s.t / d < .84 else CLOTH(s, .1))
    e.lay(name, rod(e, el, w, ((-.05, 2.5 * f), (.5, 2.4 * f), (1, 1.9 * f)), snap), SKIN)
    hand(e, pose, side, el, w, snap)


def hand(e, pose, side, el, w, snap):
    name, f, points = f'{SIDE[side]} hand', pose.fat, pose.palms[0 if side > 0 else 1]
    way = unit(tuple(q - p for p, q in zip(el, w)))
    c = pose.chest()
    if side < 0 and pose.cake and not points:       # flat under the tin
        e.lay(name, ball(e, tuple(p + q for p, q in zip(w, (0, 0, .6))), 2.7 * f, snap), SKIN)
        return
    if not points:
        e.lay(name, ball(e, tuple(p + 1.2 * q for p, q in zip(w, way)), 2.9 * f, snap), SKIN)
        return
    way = unit(c.way(*points))
    palm = tuple(p + 1.6 * q for p, q in zip(w, way))
    e.lay(name, ball(e, palm, 2.6 * f, snap), SKIN)
    out = c.way(0, side, 0)
    d = dot(out, way)
    out = unit(tuple(p - d * q for p, q in zip(out, way)))
    for i, (k, long) in enumerate(((-1.0, 3.6), (-.35, 5.2), (.35, 5.2), (1.0, 4.4))):
        v = unit(tuple(p + .55 * k * q for p, q in zip(way, out)))
        e.lay(name, rod(e, tuple(p + 1.2 * q for p, q in zip(palm, v)), tuple(p + long * f * q for p, q in zip(palm, v)), ((0, 1.1), (.8, 1.0), (1, .5)), snap, n=6), lambda s: SKIN(s, .12))


# ---- his head. It turns by eighths, so in each view it is always the same drawing
SKULL = turned((-10.2, 4.8, 2.0, 3.2), (-9.2, 7.4, 3.6, 5.9), (-7.2, 9.4, 5.8, 8.5), (-4.2, 10.6, 8.4, 10.4), (-.4, 10.9, 10.0, 11.0), (4, 10.4, 10.6, 10.8), (8, 8.4, 9.0, 8.8), (10.4, 5, 5.8, 5.4), (11.2, 1.4, 1.6, 1.5), n=30)
HAIR = turned((-9.0, 6.6, 7.2, 7.6), (-5.4, 10.3, 10.4, 10.9), (-1.4, 11.7, 12.0, 12.1), (3.2, 12.2, 12.6, 12.5), (7.2, 11.2, 11.8, 11.7), (10.4, 8.6, 9.3, 9.2), (12.6, 4.9, 5.7, 5.5), (13.4, 1.5, 2.1, 1.9), n=40)
# where a tuft of his hair stands, and where its tip is (forward, to his right, up), how wide: at his crown it won't lie down
TUFTS = [((-3.0, -1.0, 11.4), (-8.4, 2.6, 17.6), 6.4), ((-5.6, 1.6, 9.8), (-13.6, 5.0, 14.4), 6.0), ((.6, 2.4, 12.0), (-1.2, 8.8, 15.4), 5.6), ((-8.6, -3.2, 6.6), (-15.2, -6.4, 8.8), 5.6), ((-9.2, 3.4, -.4), (-14.4, 6.6, -3.0), 5.2), ((-8.8, -4.4, -3.4), (-13.0, -8.0, -7.2), 4.8)]


def head_frame(e, pose):
    """His head as this view shows it, and which eighth of a turn from us it looks: 0 at us, 1 to 3 to our right, 4 away, -1 to -3 to our left; how far it is bowed, in steps, and how far to one side."""
    f = pose.head()
    a = math.degrees(math.atan2(f.f[1], f.f[0])) - e.v.yaw
    if abs(f.f[2]) > .94:                           # (he lies on his face)
        a = math.degrees(math.atan2(f.u[1], f.u[0])) - e.v.yaw
    k = near((a - 90) / 45)
    nod = round(clamp(math.degrees(math.asin(clamp(-f.f[2], -1, 1))) / 12, -3, 3))
    turn = (4 - k) % 8 - 4
    roll = near(math.degrees(math.asin(clamp(f.r[2], -1, 1))) / -9) * 9
    return Frame(f.o).turned(yaw=e.v.yaw + 90 + 45 * k, pitch=12 * nod, roll=clamp(roll, -18, 18)), turn if turn > -4 else 4, nod


def strand(a, t):
    """How much a strand of his hair stands out there."""
    return .22 * math.sin(math.radians(a) * 7 + .3 * t) + .12 * math.sin(math.radians(a) * 13 - .4 * t)


def hairline(a):
    """How low his hair comes, so far round from his brow: a fringe in points, a lock before each ear, ragged at his neck."""
    jag = abs(((a / 23 + .30) % 1) * 2 - 1)
    a = abs(a)
    return 3.4 + 2.8 * jag if a < 74 else -3.4 + 2.2 * jag if a < 90 else .2 if a < 112 else -8.4 + 2.6 * jag


def size_of(pose):
    """Which of his three faces fits him now."""
    r = 11 * pose.k * pose.hk
    return 'big' if r > 9.7 else 'mid' if r > 7.9 else 'small'


def head(e, pose):
    f, turn, nod = head_frame(e, pose)
    h = pose.hk
    snap = e.head_snap = e.spot(f.o)
    e.lay('head', loft(e, f, SKULL, snap, grow=h), lambda s: SKIN(s, .1).replace('m', 'l' if abs(s.a) < 74 else 'm'))         # (lit, his face would be as pale as his eyes)
    if abs(turn) in (1, 2, 3):                      # an ear
        side = 1 if turn > 0 else -1
        ear = f.turned((-2.4 * h, side * 10.4 * h, -1.6 * h))
        e.lay('head', loft(e, ear, turned((-3.0, .8), (-1.6, 2.0), (1.4, 2.5), (3.0, 1.0)), snap, grow=h), lambda s: 'k' if s.light < .5 or s.p[0] > 1.2 else 'l')

    def paint(s):
        if s.t < hairline(s.a):
            return None
        return 'pqrs'[step(s.light + strand(s.a, s.t), .04, .5, .94)]
    e.lay('head', loft(e, f, HAIR, snap, grow=h), paint)
    late = _lag(pose, lambda p: p.head().o, 1.0, 5)
    for i, (a, b, w) in enumerate(TUFTS):
        sway = 1.1 * math.sin(TAU * pose.flow + i)
        b = tuple(q + (p - q) * (1 - .62 * pose.tame) for p, q in zip(b, a))
        a, b = f(*(h * q for q in a)), f(h * b[0], h * b[1] + sway * (i < 3), h * b[2])
        b = tuple(p + .7 * q for p, q in zip(b, late))
        d = math.dist(a, b)
        e.lay('head', rod(e, a, b, ((0, w * h / 2), (.4, w * h / 2.4), (.75, w * h / 4.6), (1, .3)), snap, n=8), lambda s: 'pqr'[step(s.light, .1, .7)])
    face(e, pose, f, turn, nod, snap)
    return f, turn, nod


# ---- his face, pixel by pixel: a string for each row down, as seen from the front (0), and from his right quarter (1) and side (2), turned to our right: (the rows, the column of the first pixel from the middle
# of his head, the row of the first above it)
BROWS = {
    'big': {'up': {0: (['...pp......pp...', '.pp..........pp.', 'p..............p'], -8, 5), 1: (['...pp...pp..', '.pp.......pp', 'p...........'], -3, 5), 2: (['pp..', '..pp'], 5, 4)},
            'odd': {0: (['.ppp............', 'p...p...........', '..........pppp..', '..............p.'], -8, 5), 1: (['.ppp........', 'p...p.......', '........ppp.'], -3, 5), 2: (['.pp.', 'p..p'], 5, 5)},
            'high': {0: (['.ppp........ppp.', 'p...p......p...p'], -8, 6), 1: (['.ppp.....pp.', 'p...p...p..p'], -3, 6), 2: (['.pp.', 'p..p'], 5, 6)},
            'down': {0: (['pp............pp', '..ppp......ppp..'], -8, 3), 1: (['pp.........p', '..ppp....pp.'], -3, 3), 2: (['p...', '.ppp'], 5, 3)}},
    'mid': {'up': {0: (['..pp....pp..', 'pp........pp'], -6, 4), 1: (['..pp..p..', 'pp.....pp'], -2, 4), 2: (['pp.', '..p'], 4, 3)},
            'odd': {0: (['.pp.........', 'p..p....pppp'], -6, 4), 1: (['.pp......', 'p..p..ppp'], -2, 4), 2: (['.pp', 'p..'], 4, 4)},
            'high': {0: (['.ppp....ppp.'], -6, 4), 1: (['.ppp..pp.'], -2, 4), 2: (['pp.'], 4, 4)},
            'down': {0: (['pp........pp', '..pp....pp..'], -6, 3), 1: (['pp......p', '..pp..pp.'], -2, 3), 2: (['p..', '.pp'], 4, 3)}},
    'small': {'up': {0: (['...p..p...', '.pp....pp.'], -5, 3), 1: (['...p.p..', '.pp...p.'], -2, 3), 2: (['.p', 'p.'], 4, 3)}, 'odd': {0: (['.pp.......', 'p.....ppp.'], -5, 3), 1: (['.pp.....', 'p.....pp'], -2, 3), 2: (['pp'], 4, 3)},
              'high': {0: (['.pp....pp.'], -5, 4), 1: (['.pp...p.'], -2, 4), 2: (['pp'], 4, 4)}, 'down': {0: (['pp......pp', '..p....p..'], -5, 3), 1: (['pp.....p', '..p...p.'], -2, 3), 2: (['p.', '.p'], 4, 3)}},
}
EYES = {
    'big': {'scared': {0: (['ooooo......ooooo', 'oSSSo......oSSSo', 'SRSSS......SRSSS', 'SSUUS......SUUSS', 'SSUUS......SUUSS', 'TSSST......TSSST', '.TTT........TTT.'], -8, 1),
                       1: (['ooooo...oooo', 'oSSSo...oSSo', 'SRSSS...RSSS', 'SSUUS...SUUS', 'SSUUS...SUUS', 'TSSST...TSST', '.TTT.....TT.'], -3, 1), 2: (['oooo', 'oSSo', 'RSSS', 'SUUS', 'SUUS', 'TSST', '.TT.'], 6, 1)},
            'wide': {0: (['.ooo........ooo.', 'oSSSo......oSSSo', 'SSSSS......SSSSS', 'SRSSS......SRSSS', 'SSUSS......SSUSS', 'SSSSS......SSSSS', 'TSSST......TSSST', '.TTT........TTT.'], -8, 2),
                     1: (['.ooo.....oo.', 'oSSSo...oSSo', 'SSSSS...SSSS', 'SRSSS...RSSS', 'SSUSS...SUSS', 'SSSSS...SSSS', 'TSSST...TSST', '.TTT.....TT.'], -3, 2), 2: (['.oo.', 'oSSo', 'SSSS', 'RSSS', 'SSUS', 'SSSS', 'TSST', '.TT.'], 6, 2)},
            'shut': {0: (['jjjjj......jjjjj', 'o...o......o...o', '.ooo........ooo.'], -8, -1), 1: (['jjjjj...jjjj', 'o...o...o..o', '.ooo.....oo.'], -3, -1), 2: (['jjjj', 'o..o', '.oo.'], 6, -1)},
            'tight': {0: (['oo............oo', '..oo........oo..', '....o......o....', '..oo........oo..', 'oo............oo'], -8, 0), 1: (['oo.........o', '..oo.....oo.', '....o...o...', '..oo.....oo.', 'oo.........o'], -3, 0), 2: (['o...', '.oo.', '...o', '.oo.', 'o...'], 6, 0)},
            'low': {0: (['jjjjj......jjjjj', 'ooooo......ooooo', 'oSSSo......oSSSo', 'SUUSS......SSUUS', 'TUUST......TSUUT', '.TTT........TTT.'], -8, 1), 1: (['jjjjj...jjjj', 'ooooo...oooo', 'oSSSo...oSSo', 'SUUSS...SUUS', 'TUUST...TUUT', '.TTT.....TT.'], -3, 1),
                    2: (['jjjj', 'oooo', 'oSSo', 'SSUU', 'TSUU', '.TT.'], 6, 1)}},
    'mid': {'scared': {0: (['.ooo....ooo.', 'oRSS....RSSo', 'SSUS....SUSS', 'SSUS....SUSS', '.TT......TT.'], -6, 1), 1: (['.ooo..oo.', 'oRSS..RSo', 'SSUS..SUS', 'SSUS..SUS', '.TT....T.'], -2, 1), 2: (['.oo', 'oRS', 'SUS', 'SUS', '.T.'], 5, 1)},
            'wide': {0: (['.oo......oo.', 'SSSS....SSSS', 'SRSS....SRSS', 'SSUS....SUSS', 'SSSS....SSSS', '.TT......TT.'], -6, 2), 1: (['.oo...oo.', 'SSSS..SSS', 'SRSS..RSS', 'SSUS..SUS', 'SSSS..SSS', '.TT....T.'], -2, 2), 2: (['.oo', 'SSS', 'RSS', 'SUS', 'SSS', '.T.'], 5, 2)},
            'shut': {0: (['jjjj....jjjj', 'o..o....o..o', '.oo......oo.'], -6, 0), 1: (['jjjj..jjj', 'o..o..o.o', '.oo....o.'], -2, 0), 2: (['jjj', 'o.o', '.o.'], 5, 0)},
            'tight': {0: (['oo........oo', '..oo....oo..', 'oo........oo'], -6, 0), 1: (['oo......o', '..oo..oo.', 'oo......o'], -2, 0), 2: (['o..', '.oo', 'o..'], 5, 0)},
            'low': {0: (['.jjj....jjj.', '.ooo....ooo.', 'oUSS....SSUo', 'TUST....TSUT'], -6, 1), 1: (['.jjj..jj.', '.ooo..oo.', 'oUSS..SUo', 'TUST..TUT'], -2, 1), 2: (['.jj', '.oo', 'oUS', 'TUT'], 5, 1)}},
    'small': {'scared': {0: (['.oo....oo.', 'oRS....SRo', 'SSU....USS', '.TT....TT.'], -5, 1), 1: (['.oo...o.', 'oRS...So', 'SSU...US', '.TT...T.'], -2, 1), 2: (['.o', 'oR', 'SU', 'TT'], 5, 1)},
              'wide': {0: (['.o......o.', 'SSS....SSS', 'RUS....SUR', 'SSS....SSS'], -5, 1), 1: (['.o....o.', 'SSS...SS', 'RUS...US', 'SSS...SS'], -2, 1), 2: (['.o', 'SS', 'RU', 'SS'], 5, 1)},
              'shut': {0: (['jjj....jjj', 'ooo....ooo'], -5, 0), 1: (['jjj...jj', 'ooo...oo'], -2, 0), 2: (['jj', 'oo'], 5, 0)}, 'tight': {0: (['oo......oo', '..o....o..', 'oo......oo'], -5, 0), 1: (['oo.....o', '..o...o.', 'oo.....o'], -2, 0), 2: (['o.', '.o', 'o.'], 5, 0)},
              'low': {0: (['.jj....jj.', '.oo....oo.', 'oUS....SUo', '.TT....TT.'], -5, 1), 1: (['.jj...j.', '.oo...o.', 'oUS...So', '.TT...T.'], -2, 1), 2: (['.j', '.o', 'oU', '.T'], 5, 1)}},
}
MOUTHS = {
    'big': {'wavy': {0: (['.oo..oo.', 'o..oo..o'], -4, -7), 1: (['.oo..o', 'o..oo.'], 1, -7), 2: (['oo.', '..o'], 8, -7)}, 'cry': {0: (['.oooooo.', 'oWWWWWWo', 'oWYYYYWo', '.oYYYYo.', '..oooo..'], -4, -5), 1: (['.oooo.', 'oWWWWo', 'oWYYWo', '.oYYo.', '..oo..'], 1, -5), 2: (['.ooo', 'oWWW', 'oWYY', '.ooo'], 7, -5)},
            'oh': {0: (['.oo.', 'oWWo', 'oWWo', '.oo.'], -2, -6), 1: (['.oo.', 'oWWo', 'oWWo', '.oo.'], 2, -6), 2: (['oo', 'WW', 'WW', 'oo'], 9, -6)}, 'talk': {0: (['oooooo', 'oWWWWo', '.oooo.'], -3, -6), 1: (['ooooo', 'oWWWo', '.ooo.'], 1, -6), 2: (['ooo', 'oWW', '.oo'], 8, -6)},
            'grit': {0: (['oooooooo', 'oihiihio', 'oooooooo'], -4, -6), 1: (['oooooo', 'oihiho', 'oooooo'], 1, -6), 2: (['ooo', 'oih', 'ooo'], 8, -6)}, 'small': {0: (['.oo.'], -2, -7), 1: (['.oo.'], 2, -7), 2: (['oo'], 9, -7)}},
    'mid': {'wavy': {0: (['.o..o.', 'o.oo.o'], -3, -5), 1: (['.o..', 'o.oo'], 1, -5), 2: (['o.', '.o'], 6, -5)}, 'cry': {0: (['.oooo.', 'oWWWWo', 'oWYYWo', '.oooo.'], -3, -4), 1: (['.ooo.', 'oWWWo', 'oYYWo', '.ooo.'], 1, -4), 2: (['ooo', 'oWW', 'oYY', '.oo'], 5, -4)},
            'oh': {0: (['oo', 'WW', 'oo'], -1, -5), 1: (['oo', 'WW', 'oo'], 2, -5), 2: (['o', 'W', 'o'], 7, -5)}, 'talk': {0: (['oooo', 'oWWo', '.oo.'], -2, -5), 1: (['oooo', 'oWWo', '.oo.'], 1, -5), 2: (['oo', 'WW', 'oo'], 6, -5)},
            'grit': {0: (['oooooo', 'oiihio', 'oooooo'], -3, -5), 1: (['ooooo', 'oihio', 'ooooo'], 1, -5), 2: (['oo', 'ih', 'oo'], 6, -5)}, 'small': {0: (['oo'], -1, -6), 1: (['oo'], 2, -6), 2: (['o'], 7, -6)}},
    'small': {'wavy': {0: (['.oo.', 'o..o'], -2, -4), 1: (['.oo', 'o..'], 1, -4), 2: (['oo'], 5, -5)}, 'cry': {0: (['oooo', 'oYYo', '.oo.'], -2, -4), 1: (['ooo', 'oYo', '.o.'], 1, -4), 2: (['oo', 'oY', '.o'], 5, -4)}, 'oh': {0: (['oo', 'WW'], -1, -4), 1: (['oo', 'WW'], 2, -4), 2: (['o', 'W'], 6, -4)},
              'talk': {0: (['ooo', '.W.'], -1, -4), 1: (['oo', 'W.'], 2, -4), 2: (['oo'], 5, -4)}, 'grit': {0: (['oooo', 'oiio'], -2, -4), 1: (['ooo', 'oio'], 1, -4), 2: (['oo', 'oi'], 5, -4)}, 'small': {0: (['oo'], -1, -5), 1: (['oo'], 2, -5), 2: (['o'], 6, -5)}},
}
# his freckles, and the shade under eyes that haven't slept
MARKS = {'big': {0: (['j.j..........j.j', '.j............j.'], -8, -6), 1: (['j.j.......j.', '.j..........'], -3, -6), 2: (['j.j.', '.j..'], 4, -6)}, 'mid': {0: (['j.j......j.j'], -6, -4), 1: (['j.j....j.'], -2, -4), 2: (['j.j'], 3, -4)}, 'small': {0: (['j........j'], -5, -3), 1: (['j......j'], -2, -3), 2: (['j.'], 4, -3)}}
# (as he is in the light, freed.py: white round the blue of his eyes, and he can smile)
EYES['small'].update({'kind': {0: (['.UU....UU.', 'RUU....UUR', 'RST....TSR'], -5, 1), 1: (['.UU...U.', 'RUU...UR', 'RST...TR'], -2, 1)}, 'calm': {0: (['U..U..U..U', '.UU....UU.'], -5, 0), 1: (['U..U..UU', '.UU.....'], -2, 0)},
                      'wet': {0: (['.UU....UU.', 'RUU....UUR', 'RSR....RSR', '.VV....VV.'], -5, 1), 1: (['.UU...U.', 'RUU...UR', 'RSR...RS', '.VV...V.'], -2, 1)}})
MOUTHS['small'].update({'smile': {0: (['W..W', '.WW.'], -2, -4), 1: (['W..W', '.WW.'], 0, -4), 2: (['.W', 'W.'], 5, -4)}, 'grin': {0: (['WWWW', 'WYYW', '.WW.'], -2, -3), 1: (['WWW', 'WYW', '.W.'], 1, -3)}, 'soft': {0: (['.WW.'], -2, -4), 1: (['WW'], 1, -4)}, 'awe': {0: (['WW', 'XX'], -1, -4), 1: (['WW', 'XX'], 2, -4)}})
FACES = {'scared': ('up', 'scared', 'wavy'), 'talk': ('up', 'scared', 'talk'), 'unsure': ('odd', 'scared', 'small'), 'wide': ('high', 'wide', 'oh'), 'cry': ('up', 'shut', 'cry'), 'call': ('up', 'wide', 'cry'), 'shut': ('up', 'shut', 'wavy'), 'hurt': ('down', 'tight', 'grit'), 'try': ('down', 'scared', 'grit'), 'low': ('up', 'low', 'small'),
         'glad': ('high', 'kind', 'grin'), 'smile': ('high', 'kind', 'smile'), 'wish': ('high', 'calm', 'smile'), 'awed': ('high', 'wet', 'awe'), 'moved': ('up', 'wet', 'soft'), 'dries': ('up', 'calm', 'soft'), 'rests': ('high', 'shut', 'smile')}


def face(e, pose, f, turn, nod, snap):
    k, big = abs(turn), size_of(pose)
    if k > 2 or 'face' in pose.gone:
        return
    x, z = e.px(f.o)
    x, z = near(x + snap[0]), near(z + snap[1]) - {'big': (2, 2, 0), 'mid': (2, 2, 0), 'small': (1, 1, 0)}[big][k] - nod

    def put(rows, left, up):
        if turn < 0:
            wide = max(map(len, rows))
            rows, left = [r.ljust(wide, '.')[::-1] for r in rows], -left - wide
        e.stamp((x + left, z + up), rows, 'head', ('head',))
    brow, eye, mouth = FACES[pose.face]
    for table, which in ((MARKS, None), (BROWS, brow), (EYES, eye), (MOUTHS, mouth)):
        put(*(table[big][which] if which else table[big])[k])
    nose = {'big': {0: (['k', 'j'], 0, -4), 1: (['l', 'j'], 6, -4), 2: (['m', 'k'], 11, -3)}, 'mid': {0: (['j'], 0, -4), 1: (['j'], 4, -4), 2: (['m'], 9, -3)}, 'small': {0: ([], 0, 0), 1: ([], 0, 0), 2: (['l'], 8, -2)}}[big][k]
    if nose[0]:
        put(*nose)
    if pose.tears:                                  # they run down from under his eyes
        long = {'big': 6, 'mid': 4, 'small': 3}[big]
        n = near(long * pose.tears)
        for col in {'big': {0: (-7, 6), 1: (-2, 7), 2: (7,)}, 'mid': {0: (-5, 4), 1: (-1, 5), 2: (6,)}, 'small': {0: (-4, 3), 1: (-1, 4), 2: (5,)}}[big][k]:
            put(['V'] * n + ['R'], col, {'big': -5, 'mid': -4, 'small': -3}[big])


# ---- the scarf: twice round his neck, and it is still too long
WRAP = turned((-3.4, 7.2), (-2.6, 9.2), (-.9, 9.7), (.1, 8.8), (.9, 9.6), (2.8, 9.0), (3.8, 6.2), n=26)
LONG = 78.0


def scarf(e, pose):
    c = pose.chest()
    f = c.turned((1.0, 0, 18.4), pose.look * .3, -5)
    grow = 1 + .55 * (pose.hk - 1)
    snap = e.scarf_snap = e.spot(f.o)

    def paint(s):
        rib = math.sin(math.radians(s.a) * 10 + s.t)
        return 't' if -.2 < s.t < .4 and s.light < .7 else WOOL(s, .18 * rib)
    e.lay('scarf', loft(e, f, WRAP, snap, grow=grow), paint)
    k = f(3.6 * grow, -7.6 * grow, -1.6)
    e.lay('scarf', ball(e, k, 2.9 * grow, snap), WOOL)                                         # its knot, on his left
    pts = rope(pose)
    n = len(pts) - 1
    wide = [3.6 * (.8 + .2 * min(1, 4 * i / n)) * grow ** .5 for i in range(n + 1)]

    def cloth(s):
        t = s.t
        if t > .965 and math.sin(math.radians(s.a) * 1 + 9 * s.p[1]) > .1:                     # its fringe
            return None
        band = (t * 11.5) % 1
        if t > .52 and band < .3:                                                              # stripes, towards its end
            return 'u' if s.light < .55 else 'v'
        return WOOL(s, .1)
    turn = [1.0 * math.sin(TAU * (1.25 * i / n - pose.flow)) * clamp((q[2] - 2) / 8, 0, 1) for i, q in enumerate(pts)]           # it turns as it hangs, and lies flat on the floor
    e.lay('scarf end', hose(e, pts, [(1.1, w) for w in wide], [tuple(math.cos(a) * p + math.sin(a) * q for p, q in zip(c.r, c.f)) for a in turn], snap), cloth)


def rope(pose):
    """Where the long end lies: from the knot over his shoulder, down his back and behind him over the floor, or where the wind takes it."""
    c, g = pose.chest(), Frame().turned(yaw=pose.turn)
    grow = 1 + .55 * (pose.hk - 1)
    pts = [c(1.0, -9.0 * grow, 18.0), c(-4.6, -8.8 * grow, 19.0), c(-9.0 * grow, -6.4, 15.6)]
    n, seg = 16, (LONG - 14) / 13
    w = pose.wind
    blows = min(1.0, math.sqrt(dot(w, w)))
    seg *= 1 - .16 * blows                          # (it flutters, too)
    if pose.rope == 'under':                        # his own foot stands on it
        end = pose.rf if pose.rf else (0, 0, 0)
        a = pts[-1]
        return pts + [mix(a, (end[0] - 2, end[1] - 3, 1.0), t) for t in (.2, .4, .6, .8, 1.0)] + [(end[0] - 8, end[1] - 6, .8), (end[0] - 14, end[1] - 6, .8)]
    root = lambda p: p.chest()(-9.0, -6.4, 15.6)
    for i in range(n - 3 + 1):
        t = i / (n - 3)
        q = pts[-1]
        down = clamp((q[2] - 1.0) / 5.0, 0, 1)
        sway = (.34 * math.sin(TAU * (pose.flow - .9 * t)) + .95 * (1 - down) * math.sin(8.4 * t + 1.6)) * (.3 + t)
        way = unit(tuple(d * (1 - blows) + v for d, v in zip((-.16 - .84 * (1 - down), sway * (1 - .4 * down) - .10 * (1 - down), -down * 1.1), w)))
        if blows > .3:                              # it flutters
            wave = (.2 + t) * blows * math.sin(TAU * (pose.flow - 1.25 * t))
            way = unit((way[0], way[1] + .30 * wave, way[2] + .62 * wave - .12))
        way = tuple(g.f[j] * way[0] + g.r[j] * way[1] + (way[2] if j == 2 else 0) for j in range(3))
        q = tuple(a + seg * b for a, b in zip(q, way))
        pts.append((q[0], q[1], max(1.0, q[2])))
    here = root(pose)
    out = pts[:3]
    for i, q in enumerate(pts[3:]):                 # it comes after him
        t = (i + 1) / (n - 2)
        then = pose.past(3.2 * t, root)
        d = [a - b for a, b in zip(then, here)]
        far = math.sqrt(dot(d, d))
        most = 15 * t + 1
        k = min(1, most / far) if far else 0
        out.append((q[0] + d[0] * k, q[1] + d[1] * k, max(1.0, q[2] + d[2] * k * .6)))
    return out


# ---- the broom
def broom(e, pose):
    top, neck, end = pose.stick()
    snap = e.spot(pose.arm(1)[2])
    f = max(1, pose.fat ** .6)
    e.lay('broom', rod(e, top, neck, ((-.0, 1.2 * f), (1.0, 1.3 * f)), snap, n=8), lambda s: 'F' if s.light > .55 else 'E' if s.light > -.1 else 'D')
    rows = ((0, 1.7 * f), (.08, 2.7 * f), (.2, 2.4 * f), (.42, 4.0 * f), (.72, 5.6 * f), (1.0, 6.4 * f))

    def twigs(s):
        t = s.t / TWIGS
        if s.cap:                                                                             # their ends, looked at from in front
            x, y = s.p[0] / f, s.p[1] / f
            return 'F' if math.sin(2.3 * x + .7 * y) + math.sin(2.1 * y - .9 * x) > .9 else 'D' if math.sin(1.9 * x - 2.2 * y) > -.2 else 'C'
        if .1 < t < .24:
            return 'B' if s.light > .3 else 'z'                                                # a cord round them
        if t > .86 + .13 * math.sin(math.radians(s.a) * 7) * math.sin(math.radians(s.a) * 3 + 1):
            return None
        return WOOD(s, .4 * math.sin(math.radians(s.a) * 9 + 2 * t))
    e.lay('twigs', rod(e, neck, end, rows, snap, n=20), twigs)


# ---- the cake, in its tin. It is still on fire inside
TINS = turned((-1.6, 8.4), (-1.0, 9.6), (.2, 10.6), (1.0, 10.8), n=26)
CAKE = turned((.4, 8.3), (1.4, 9.0), (4.6, 9.3), (7.4, 9.1), (8.6, 8.0), n=26)


def cracks(x, y):
    """Where it has burst open on top."""
    a, r = math.atan2(y, x), math.hypot(x, y)
    return min(abs(((a - b + .22 * math.sin(r * .9 + b)) + math.pi) % TAU - math.pi) * r for b in (.5, 1.9, 3.3, 4.9)) if r > 1.2 else 0


def cake(e, pose):
    f = pose.tray()
    k = 1 + .22 * (pose.hk - 1)
    snap = e.spot(f.o)
    tall = 1.7 if e.k < .5 else 1.0                 # (small, its rim would be thinner than a pixel)
    e.lay('tin', loft(e, f, [[(x, y, z * tall) for x, y, z in r] for r in TINS], snap, grow=k, hard=True), lambda s: 'O' if s.t < -.4 else 'Q' if s.light > .6 else 'P' if s.light > .1 else 'O')
    if pose.cake is True:
        dough(e, pose, f, 'cake', snap, k)


def dough(e, pose, f, part, snap, k=1.0, candle=None, long=7.4):
    """long: what is left of the candle, or None: none is on it."""
    g, lit = pose.glow, (candle or pose.candle) == 'lit'

    def paint(s):
        if s.cap:
            d = cracks(s.p[0], s.p[1])
            if d < .9 and math.hypot(s.p[0], s.p[1]) < 7.4:
                return 'M' if d < .4 and g > .7 else 'L' if g > .35 else 'K'
            return 'H' if s.p[0] * e.v.s * .6 + s.p[1] * -.7 + 3 * math.sin(s.p[0] * 1.3) < 1 else 'I'
        a = math.radians(s.a)
        drip = 6.4 + 1.3 * math.sin(5 * a) + .8 * math.sin(9 * a + 1)
        if s.t > drip:
            return 'H' if s.light < .5 else 'I'                                                # what ran over its edge
        if abs(math.sin(3.5 * a + .5)) < .16 and s.t < 4.4:
            return 'L' if g > .5 else 'K'
        return 'G' if s.light < -.1 else 'H' if s.light < .4 else 'I' if s.light < .8 else 'J'
    e.lay(part, loft(e, f, CAKE, snap, grow=k), paint)
    if long is None:
        return
    a, b = f(0, 0, 8.4 * k), f(.12 * long * k, .07 * long * k, (8.4 + long) * k)                # one candle, and it leans
    r = max(1.25 * k, .8 / e.k)
    e.lay('candle', rod(e, a, b, ((0, r), (1, .94 * r)), snap, n=8), lambda s: 'Q' if s.light > .2 or s.cap else 'P')
    x, z = e.px(b)
    q, d = (near(x + snap[0] - .5), near(z + snap[1]) + 1), e.far(b) + (6 if lit else 1)
    if q not in e.at or e.at[q][0] < d:
        e.at[q] = d, 'G', 'flame', True
    if lit:
        for j, row in enumerate(('.L.', '.M.', 'LNL', 'MNM', 'LML') if e.k > .8 else ('.L.', 'MNM', 'LNL')):
            for i, ch in enumerate(row):
                if ch != '.':
                    e.at[q[0] - 1 + i, q[1] + (len(('.....' if e.k > .8 else '...')) - 1 - j)] = d, ch, 'flame', True


# ---- what the pen adds: the smoke that comes off him, and what his broom leaves behind it in the air
# (from his head, how far across; how high it sets out and how far it rises; when; how big)
FLECKS = (-11, 6, 13, .00, 2), (-7, 13, 12, .42, 3), (-1, 15, 14, .78, 2), (5, 13, 11, .20, 3), (10, 8, 14, .60, 2), (-13, -3, 12, .30, 1), (13, 0, 13, .90, 1), (2, 13, 10, .55, 1)
BITS = {1: ('2',), 2: ('.2', '22', '2.'), 3: ('.2.', '232', '232', '.2.')}


def smoke(cv, v, pose, e):
    """He burns away at his edges, as soot does: flakes come off his hair and rise. (As licks of smoke they were horns.)"""
    p = Part(cv, 'smoke', edge=None, crease=False)
    f, k = pose.head(), pose.k * pose.hk
    x, z = e.px(f.o)
    late = _lag(pose, lambda q: q.head().o, 2.0, 9)
    lx, lz = e.px(tuple(a + b for a, b in zip(f.o, late)))
    for q, up, rise, when, big in FLECKS:
        t = (pose.flow + when) % 1
        if t > .3 + .6 * pose.wisps:
            continue
        s = 1 - t
        big = max(1, near(big * (.4 + .9 * s) * (1 + pose.puff)))
        X = x + (lx - x) * (.4 + t) + k * (q * (1 + .16 * t) + 1.6 * math.sin(TAU * t + q))
        Z = z + (lz - z) * (.4 + t) + k * (up + rise * t * (1 + pose.puff))
        p.stamp(BITS[min(3, big)], near(X), near(Z))
    return p


def haze(cv, v, pose, e):
    """From the cake: it goes up behind his head, never over his face."""
    p = Part(cv, 'haze', edge=None, crease=False)
    if pose.cake is not True or pose.candle == 'lit' or 'haze' in pose.gone:
        return p
    x, z = e.px(pose.tray()(1, 0, 17))
    t, k = pose.flow, max(.62, pose.k)
    pts = [(x + k * (2.6 * math.sin(TAU * (t - u)) * u * 1.4), z + k * 13 * u) for u in (0, .25, .5, .75, 1)]
    p.fill(ribbon(pts, [1.2 * k, 2.4 * k, 2.8 * k, 2.0 * k, .8 * k]), '3')
    return p


def swoosh(cv, v, pose, e):
    """The way the twigs have just come: a band of dust, bright at its outer edge; or, straight out, streaks along the broom."""
    p = Part(cv, 'smear', edge=None, crease=False)
    if pose.thrust:
        _, neck, end = pose.stick()
        way, side = heading(*pose.broom), heading(pose.broom[0] + 90, 0)
        for off, up, ch, long in ((-4.6, 1.5, '4', 30), (0, 3.6, 'g', 38), (4.6, -1, '4', 26), (1.4, -3.4, '3', 22)):
            a = tuple(q + off * s + (up if j == 2 else 0) for j, (q, s) in enumerate(zip(mix(neck, end, .5), side)))
            b = tuple(q - long * pose.thrust * w for q, w in zip(a, way))
            p.fill(ribbon([e.px(a), e.px(mix(a, b, .5)), e.px(b)], [2.6 * e.k ** .5, 2.0, .6]), ch)
        return p
    ways = [*pose.sweep, (pose.arm(1)[2], pose.broom)]
    fine = []
    for (fa, a), (fb, b) in zip(ways, ways[1:]):
        for i in range(8):
            t = i / 8
            fine.append((mix(fa, fb, t), (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)))
    fine.append(ways[-1])
    d = pose.hold * HANDLE

    def edge(r):
        return [e.px(tuple(p0 + r * w for p0, w in zip(q, heading(*way)))) for q, way in fine]
    n = len(fine) - 1
    for out, inn, ch, late in ((d + TWIGS, d + 2, '3', 0), (d + TWIGS, d + 7, '4', .3), (d + TWIGS, d + 12.5, 'g', .55)):
        a, b = edge(out), edge(inn)
        s = int(n * late)
        thin = [mix((*x, 0), (*y, 0), .5 + .5 * ((i - s) / (n - s)) ** .6 if n > s else 1)[:2] for i, (x, y) in enumerate(zip(a, b)) if i >= s]
        if len(thin) > 2:
            p.fill([(x, y) for x, y in a[s:]] + [(x, y) for x, y in thin[::-1]], ch)
    return p


LEAST = (4, 'dcba'), (4, 'srqp'), (4, 'ihgf'), (4, 'xwvut'), (3, 'mlkj'), (4, 'BAzy'), (3, 'FEDC'), (3, 'JIHG'), (4, '4321')


def layers(draw, pose, dark=DARK):
    got = compose([p for p in draw(pose) if p], dark, least=LEAST)
    solid = Image.new('L', got[0][1].size)
    for _, _, mk in got:
        solid = ImageChops.lighter(solid, mk)
    for patch in pinholes(solid, 12):               # between two flakes of soot
        for x, y in patch:
            ink, mk = next((ink, mk) for _, ink, mk in got[::-1] if any(mk.getpixel((x + i, y + j)) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))))
            ink.putpixel((x, y), ord('2'))
            mk.putpixel((x, y), 255)
    return got


def ink(draw, pose):
    return flat(layers(draw, pose), PAL)
