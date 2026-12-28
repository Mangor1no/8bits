"""What Lio holds: laid as solids into the same eye, so that it is before him or behind him wherever it is."""
import math

from handdrawn.doubt.drawing import loft, rod
from lib.plate import Frame, cross, dot, ring, turned, unit

from .skeleton import DEPTH, heading


def across(e, way):
    """The way that is square to `way` in the picture: a cross guard shows its whole width from everywhere."""
    eye = unit((-e.v.s, e.v.c, .5))
    q = cross(way, eye)
    return unit(q) if dot(q, q) > .02 else (0.0, 0.0, 1.0)


def steel(s):
    return '()[{'[sum(s.light > t for t in (-.05, .34, .72))]


SWORDS = {                                          # how long and how wide the blade is, how wide the guard, what the grip is wound with
    'plain-sword': (15.0, 1.25, 2.7, '-='), 'arming-sword': (14.4, 1.2, 2.5, 'tu'), 'broadsword': (15.4, 1.6, 3.2, '-='), 'longsword': (17.6, 1.35, 3.6, 'GH')}
SHIELDS = {'arming-sword': 'buckler', 'broadsword': 'heater', 'longsword': 'tower'}


def sword(e, pose, kind):
    long, wide, bar, wound = SWORDS[kind]
    if pose.dropped:
        return laid(e, pose, kind)
    hand, way = pose.arm(1)[2], pose.blade()
    a, el, w = pose.arm(1)
    arm = unit(tuple(q - p for p, q in zip(el, w)))
    q = tuple(p + .9 * x for p, x in zip(hand, arm))                                           # the middle of his fist
    snap = e.spot(q)
    at = lambda d: tuple(p + d * x for p, x in zip(q, way))
    e.lay('grip', rod(e, at(-2.9), at(1.8), ((0, .85), (1, .85)), snap, n=8), lambda s: wound[s.light > .3])
    e.lay('grip', rod(e, at(-3.9), at(-2.6), ((0, .5), (.4, 1.15), (1, .9)), snap, n=8), lambda s: '^' if s.light > .6 else '>')
    g = across(e, way)
    m = at(2.0)
    e.lay('guard', rod(e, tuple(p - bar * x for p, x in zip(m, g)), tuple(p + bar * x for p, x in zip(m, g)), ((0, .7), (.3, .8), (.7, .8), (1, .7)), snap, n=8), lambda s: '^' if s.light > .5 else '>' if s.light > -.1 else '<')
    blade(e, at(2.5), way, g, long, wide, snap)


def laid(e, pose, kind):
    """It has slipped from his hand: flat on the ground, or hopping over it."""
    long, wide, bar, wound = SWORDS[kind]
    x, y, z, deg = pose.dropped
    c, s, z = e.v.c, e.v.s, z + .8
    b = (y - .4) / DEPTH
    q = x * c + b * s, x * s - b * c, z
    a, k = math.cos(math.radians(deg)), math.sin(math.radians(deg)) / DEPTH
    way = unit((a * c + k * s, a * s - k * c, 0))
    g = unit(cross((0, 0, 1), way))
    snap = e.spot(q)
    at = lambda d: tuple(p + d * v for p, v in zip(q, way))
    e.lay('grip', rod(e, at(-2.9), at(1.8), ((0, .85), (1, .85)), snap, n=8), lambda s: wound[s.light > .3])
    e.lay('grip', rod(e, at(-3.9), at(-2.6), ((0, .5), (.4, 1.15), (1, .9)), snap, n=8), lambda s: '^' if s.light > .6 else '>')
    m, up = at(2.0), tuple(v * 1.5 for v in g)
    e.lay('guard', rod(e, tuple(p - bar * .7 * v for p, v in zip(m, up)), tuple(p + bar * .7 * v for p, v in zip(m, up)), ((0, .7), (.3, .8), (.7, .8), (1, .7)), snap, n=8), lambda s: '^' if s.light > .5 else '>' if s.light > -.1 else '<')
    blade(e, at(2.5), way, tuple(v * 1.5 for v in g), long, wide, snap)


def blade(e, a, way, g, long, wide, snap):
    """Two edges and a ridge between them: one half in the light, one not."""
    n = unit(cross(g, way))
    if n[2] * .5 - n[0] * e.v.s + n[1] * e.v.c < 0:
        n = tuple(-v for v in n)
    f = Frame(a, n, g, way)
    rows = [[(.55, 0, t), (0, k * wide, t), (-.55, 0, t), (0, -k * wide, t)] for t, k in ((0, 1), (long * .5, 1), (long * .82, .9), (long, .12))]
    lit = 1 if g[2] * .7 - (g[0] * e.v.c + g[1] * e.v.s) * .6 > 0 else -1

    e.lay('blade', loft(e, f, rows, snap, hard=True), lambda s: '{' if s.p[1] * lit > .05 else ')')


# ---- the shield, on his left arm
def shield(e, pose):
    a, el, w = pose.arm(-1)
    az, el_, roll = pose.shield
    face = heading(az + pose.turn, el_)
    r = unit(cross((0, 0, 1), face))
    u = cross(face, r)
    c, s = math.cos(math.radians(roll)), math.sin(math.radians(roll))
    r, u = tuple(p * c + q * s for p, q in zip(r, u)), tuple(q * c - p * s for p, q in zip(r, u))
    o = mid(el, w)
    fist = tuple(p + .9 * q for p, q in zip(w, unit(tuple(q - p for p, q in zip(el, w)))))     # his hand is behind it, whichever way his arm points
    off = max(1.5, dot(tuple(p - q for p, q in zip(fist, o)), face) + 1.62 + .5)
    f = Frame(tuple(p + off * q for p, q in zip(o, face)), r, u, face)
    snap = e.spot(f.o)

    kind = SHIELDS[pose.holds]

    def edge(t, k):
        """Its outline (across, up, along the way it looks): a buckler is round, a heater flat above and pointed below, a tower shield tall."""
        out = []
        for i in range(28):
            x, y = math.cos(math.tau * i / 28), math.sin(math.tau * i / 28)
            if kind == 'buckler':
                x2, y2 = 3.9 * x, 3.9 * y
            elif kind == 'tower':
                x2, y2 = 4.4 * math.copysign(min(1, abs(x) * 1.45), x), 7.2 * math.copysign(min(1, abs(y) * 1.25), y)
            else:
                y2 = 4.6 * min(1, y * 1.5) if y > 0 else 6.0 * y
                x2 = 4.7 * x * (max(0, 1 - ((-y - .2) / .8) ** 1.7) * .97 + .03 if y < -.2 else 1) if y <= 0 else 4.7 * math.copysign(min(1, abs(x) * 1.35), x)
            out.append((x2 * k, y2 * k, t))
        return out
    rows = [edge(-.3, 1), edge(.4, 1), edge(1.0, .78), edge(1.3, .3)] if kind != 'buckler' else [edge(-.3, 1), edge(.4, 1), edge(.9, .6), edge(1.2, .42), edge(2.0, .34), edge(2.3, .1)]

    def paint(s):
        if s.cap < 0:
            return '=' if abs(s.p[0]) > .8 else '+'
        x, y = s.p[0], s.p[1]
        if kind == 'buckler':
            r = math.hypot(x, y)
            return ('^' if s.light > .5 else '>' if s.light > 0 else '<') if r < 1.5 or r > 3.0 and s.t < .5 else '!@#$'[sum(s.light > t for t in (0, .4, .8))]
        if kind == 'tower':
            if s.t < .45 and (4.4 - abs(x) < 1.05 or 7.2 - abs(y) < 1.05):
                return '[' if s.light > .2 else ')'
            if abs(x) < .8 and abs(y - .8) < 3.0 or abs(y - .8) < .8 and abs(x) < 2.6:
                return '{' if s.light > .3 else '['
            return 'CDEF'[sum(s.light > t for t in (0, .42, .84))]
        d = min(4.7 - abs(x), 4.6 - y, 6.0 + y)
        if s.t < .45 and (d < 1.15 or y < 0 and abs(x) > 4.7 * max(0, 1 - (-y / 6.0) ** 1.9) - 1.0):
            return '[' if s.light > .2 else ')'
        if abs(x) < .8 or abs(y - .9) < .8:
            return '^' if s.light > .3 else '>'
        return '!@#$'[sum(s.light > t for t in (0, .4, .8))]
    e.lay('shield', loft(e, f, rows, snap, hard=False), paint)


def mid(a, b, t=.72):
    return tuple(p + (q - p) * t for p, q in zip(a, b))


def lay(e, pose):
    if pose.holds in SWORDS:
        sword(e, pose, pose.holds)
    if pose.holds in SHIELDS:
        shield(e, pose)
