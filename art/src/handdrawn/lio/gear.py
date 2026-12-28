"""What Lio holds: laid as solids into the same eye, so that it is before him or behind him wherever it is."""
import functools
import math

from handdrawn.doubt.drawing import ball, hose, loft, rod
from lib.plate import Frame, cross, dot, ring, turned, unit

from .skeleton import CRANK, DEPTH, VIEWS, heading, lying_open, staged

BITS = 'string', 'arrow', 'point'                    # of a bow, besides its limbs and its grip: the string and an arrow's shaft are a pixel thin and have no line round them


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


def lying(e, pose, up=.8, left=False):
    """It has slipped from his hand: flat on the ground, or hopping over it. As haft()."""
    x, y, z, deg = pose.let_go if left else pose.dropped
    c, s, z = e.v.c, e.v.s, z + up
    b = (y - .4) / DEPTH
    q = x * c + b * s, x * s - b * c, z
    a, k = math.cos(math.radians(deg)), math.sin(math.radians(deg)) / DEPTH
    way = unit((a * c + k * s, a * s - k * c, 0))
    return e.spot(q), lambda d: tuple(p + d * v for p, v in zip(q, way)), way, unit(cross((0, 0, 1), way))


def laid(e, pose, kind):
    long, wide, bar, wound = SWORDS[kind]
    snap, at, way, g = lying(e, pose)
    e.lay('grip', rod(e, at(-2.9), at(1.8), ((0, .85), (1, .85)), snap, n=8), lambda s: wound[s.light > .3])
    e.lay('grip', rod(e, at(-3.9), at(-2.6), ((0, .5), (.4, 1.15), (1, .9)), snap, n=8), lambda s: '^' if s.light > .6 else '>')
    m, up = at(2.0), tuple(v * 1.5 for v in g)
    e.lay('guard', rod(e, tuple(p - bar * .7 * v for p, v in zip(m, up)), tuple(p + bar * .7 * v for p, v in zip(m, up)), ((0, .7), (.3, .8), (.7, .8), (1, .7)), snap, n=8), lambda s: '^' if s.light > .5 else '>' if s.light > -.1 else '<')
    blade(e, at(2.5), way, tuple(v * 1.5 for v in g), long, wide, snap)


def blade(e, a, way, g, long, wide, snap, part='blade', bend=lambda t: 0.0, steps=0):
    """Two edges and a ridge between them: one half in the light, one not. bend: how far it lies aside, along it."""
    n = unit(cross(g, way))
    if n[2] * .5 - n[0] * e.v.s + n[1] * e.v.c < 0:
        n = tuple(-v for v in n)
    f = Frame(a, n, g, way)
    down = [(long * i / steps, 1 if i < steps - 2 else .7 if i < steps - 1 else .5 if i < steps else .1) for i in range(steps + 1)] if steps else ((0, 1), (long * .5, 1), (long * .82, .9), (long, .12))
    rows = [[(.55, bend(t), t), (0, bend(t) + k * wide, t), (-.55, bend(t), t), (0, bend(t) - k * wide, t)] for t, k in down]
    lit = 1 if g[2] * .7 - (g[0] * e.v.c + g[1] * e.v.s) * .6 > 0 else -1

    e.lay(part, loft(e, f, rows, snap, hard=True), lambda s: '{' if (s.p[1] - bend(s.p[2])) * lit > .05 else ')')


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


# ---- axes and hammers: a haft for both his hands, and a head that shows its flat side to whoever looks (as the guard of a sword does)
HEAVY = {                                           # from his right hand to the middle of the head; how far the haft goes on behind that hand, and beyond the head; how thick it is
    'woodsmans-axe': (12.0, 6.4, 1.9, .85), 'bearded-axe': (12.4, 6.8, 1.7, .85), 'great-axe': (13.0, 7.4, 2.6, .95), 'mallet': (12.0, 6.4, 1.0, .9), 'warhammer': (12.8, 6.8, 1.4, .85), 'great-maul': (12.8, 7.2, .8, 1.0)}


def bow_out(y, a, b, top, power=1.5):
    """How wide a blade is at y: it opens from a to b, to `top` more."""
    return top * max(0.0, min(1.0, (y - a) / (b - a))) ** power


def axe(kind, t, y):
    """The tone at t (along the haft, + beyond its middle) and y (towards its edge) of an axe's head; None: it isn't there."""
    if kind == 'great-axe':
        y = abs(y)
        up = down = 2.0 + bow_out(y, 1.6, 6.6, 4.4)
        rim = 7.4 - .05 * t * t
    elif kind == 'bearded-axe':
        if y < -1.9:
            return None
        up, down, rim = 1.8 + bow_out(y, 1.4, 6.6, 2.0), 1.8 + bow_out(y, 2.0, 6.2, 4.8, 1.2), 7.0 - .035 * (t + 1.4) ** 2
    else:
        if y < -2.3:
            return None
        up, down, rim = 1.8 + bow_out(y, 1.4, 6.6, 2.4), 1.8 + bow_out(y, 1.4, 6.6, 2.8), 6.9 - .045 * t * t
    if t > up or t < -down or y > rim:
        return None
    if y > rim - 1.1:
        return '{'
    if y > rim - 2.2:
        return '['
    if kind != 'woodsmans-axe' and abs(t) < 1.0 and 1.6 < y < 2.8:
        return '>'
    if y < .9:
        return '(' if t < -.4 else ')'
    return ']' if t > -.8 else ')'


def haft(e, pose):
    """What he holds with both hands, at the middle of the picture's pixels: where a place on it is, how it lies, and which way across it is its edge's."""
    q, way = pose.palm(), pose.blade()
    g = across(e, way)
    x = heading(pose.edge[0] + pose.turn, pose.edge[1]) if pose.edge else (0, 0, -1) if abs(way[2]) < .8 else heading(pose.turn, 0)
    if dot(x, g) < 0:
        g = tuple(-v for v in g)
    return e.spot(q), lambda d: tuple(p + d * v for p, v in zip(q, way)), way, g


def heavy(e, pose, kind):
    long, butt, past, thick = HEAVY[kind]
    long, butt = long - pose.slide, butt + pose.slide
    whole, butt = pose.butt is None, butt if pose.butt is None else pose.butt
    snap, at, way, g = lying(e, pose, 3.0 if kind in ('mallet', 'great-maul') else 1.6) if pose.dropped else haft(e, pose)
    if pose.dropped and dot(g, (e.v.s, -e.v.c, 0)) > 0:
        g = tuple(-v for v in g)                    # (its edge towards us)
    flat = 1.5 if pose.dropped else 1               # on the ground, seen at a slant, its head would be half as wide
    wood = lambda s: '-=+'[sum(s.light > t for t in (-.1, .5))]
    e.lay('grip', rod(e, at(-butt), at(long + past), ((0, thick), (1, thick)), snap, n=8), lambda s: 'tu'[s.light > .2] if butt - 2.6 < s.t < butt + 1.6 or s.t < 2.4 and kind != 'mallet' else wood(s))
    if whole and kind in ('great-axe', 'great-maul', 'warhammer'):
        e.lay('grip', rod(e, at(-butt - .9), at(-butt + .5), ((0, 1.0), (.5, 1.35), (1, 1.1)), snap, n=8), lambda s: '^' if s.light > .5 else '>')
    m = at(long)
    side = lambda k: tuple(p + k * v for p, v in zip(m, g))
    if kind.endswith('axe'):
        n = unit(cross(g, way))
        if n[2] * .5 - n[0] * e.v.s + n[1] * e.v.c < 0:
            n = tuple(-v for v in n)
        rows = [[(x, y * flat, z) for x, y in ((-8, -8), (8, -8), (8, 8), (-8, 8))] for z in (-.5, .5)]
        e.lay('blade', loft(e, Frame(m, way, g, n), rows, snap, hard=True), lambda s: axe(kind, s.p[0], s.p[1] / flat) if s.cap else None)
    elif kind == 'mallet':
        e.lay('blade', rod(e, side(-4.4), side(4.4), ((0, 2.7), (.08, 3.1), (.92, 3.1), (1, 2.7)), snap, n=12), lambda s: '=' if s.cap else '-' if 2.6 < abs(s.t - 4.4) < 3.4 else '-=+'[sum(s.light > t for t in (-.1, .45))])
    elif kind == 'warhammer':
        e.lay('blade', rod(e, side(.2), side(5.0), ((0, 1.7), (.45, 1.8), (.5, 2.7), (1, 2.7)), snap, n=8), lambda s: '{' if s.cap or s.t > 4.0 and s.light > .2 else steel(s))
        e.lay('blade', rod(e, side(-.2), side(-5.6), ((0, 1.7), (.35, 1.5), (1, .4)), snap, n=8), steel)
        e.lay('blade', rod(e, at(long - 1.8), at(long + 2.0), ((0, 1.7), (1, 1.7)), snap, n=8), lambda s: '^' if s.light > .4 else '>')
    else:
        e.lay('blade', rod(e, side(-5.4), side(5.4), ((0, 3.2), (.08, 3.8), (.92, 3.8), (1, 3.2)), snap, n=12), lambda s: ']' if s.cap else ('^' if s.light > .4 else '>' if s.light > -.1 else '<') if 1.8 < abs(s.t - 5.4) < 3.2 else steel(s))


# ---- a pair of daggers, one in each hand
DAGGERS = {                                         # how long the blade is, half its width, half the guard's, what the grip is wound with
    'twin-knives': (8.6, 1.15, 1.5, 'tu'), 'fang-daggers': (9.2, 1.7, 1.3, 'CD'), 'kris-pair': (10.6, 1.25, 2.2, 'GH')}


def dagger(e, pose, kind, side):
    """Twin knives are straight, a fang is one, a kris goes in waves. `left ...` is what his left hand has."""
    long, wide, bar, wound = DAGGERS[kind]
    n = '' if side > 0 else 'left '
    if pose.dropped if side > 0 else pose.let_go:
        snap, at, way, g = lying(e, pose, left=side < 0)
    else:
        q, way = pose.palm(side), pose.blade(side)
        g, snap = across(e, way), e.spot(q)
        at = lambda d: tuple(p + d * v for p, v in zip(q, way))
        out = pose.ground().way(.3, side, -.6)      # its edge is on the outer side
        if dot(g, out) < 0:
            g = tuple(-v for v in g)
    e.lay(n + 'grip', rod(e, at(-2.5), at(1.6), ((0, .85), (1, .85)), snap, n=8), lambda s: wound[s.light > .3])
    if kind != 'fang-daggers':
        e.lay(n + 'grip', rod(e, at(-3.3), at(-2.2), ((0, .5), (.5, 1.05), (1, .8)), snap, n=8), lambda s: ('^' if s.light > .5 else '>') if kind == 'kris-pair' else ')' if s.light > .3 else '(')
    m = at(1.7)
    e.lay(n + 'guard', rod(e, tuple(p - bar * x for p, x in zip(m, g)), tuple(p + bar * x for p, x in zip(m, g)), ((0, .7), (1, .7)), snap, n=8), lambda s: ('^' if s.light > .5 else '>' if s.light > -.1 else '<') if kind != 'twin-knives' else ')' if s.light > .2 else '(')
    a = at(2.1)
    if kind == 'twin-knives':
        return blade(e, a, way, g, long, wide, snap, part=n + 'blade')
    if kind == 'kris-pair':
        return blade(e, a, way, g, long, wide, snap, part=n + 'blade', bend=lambda t: .8 * math.sin(t * .92 - .3) * min(1, t / 2), steps=12)
    pts = [tuple(p + t * v - (.9 * t / long - 3.4 * (t / long) ** 2.2) * x for p, v, x in zip(a, way, g)) for t in (long * i / 7 for i in range(8))]
    e.lay(n + 'blade', hose(e, pts, [(wide * k, wide * k) for k in (.92, 1, .96, .88, .76, .6, .42, .16)], g, snap, n=10), lambda s: 'àáâã'[sum(s.light > t for t in (-.25, .12, .62))])


# ---- a bow in his left hand, and an arrow on it
BOWS = {                                            # how long a limb is, how far the string is from the grip at rest, how thick a limb is there and at its tip, how far its ends turn ahead again, its wood, what the grip is wound with
    'shortbow': (9.6, 4.6, 1.0, .7, 0, 'äåæ', 'tu'), 'recurve-bow': (11.4, 4.6, 1.05, .75, 130, 'èéê', 'CD'), 'longbow': (13.0, 4.6, 1.0, .66, 0, 'ìíî', 'GH')}
ARROW = 13.4                                        # from its nock to its point
OVER = 1.7                                          # how far over his fist it lies


HOOK = .82                                          # where the string is tied to a recurve: from there on its ends turn ahead


def limb(kind, bend, n=17):
    """A limb, from the grip to its tip, (along the bow, towards what he aims at): bent back by so many degrees. The ends of a recurve turn ahead again."""
    long, curl = BOWS[kind][0], BOWS[kind][4]
    u = a = 0.0
    out = [(u, a)]
    for i in range(n):
        t = (i + .5) / n
        turn = math.radians(bend * min(1, t / HOOK) - curl * max(0, t - HOOK) / (1 - HOOK) if curl else bend * t)
        u, a = u + long / n * math.cos(turn), a - long / n * math.sin(turn)
        out.append((u, a))
    return out


def tied(kind):
    """Which of its points the string is tied to."""
    return round(17 * HOOK) if BOWS[kind][4] else 17


@functools.lru_cache(None)
def bent(kind, pull):
    """How far its limbs are bent with the string so far behind the grip: a limb keeps its length, and so does the string."""
    brace = BOWS[kind][1]

    def find(off):
        lo, hi = 2.0, 170.0
        for _ in range(26):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if off(*limb(kind, m)[tied(kind)]) < 0 else (lo, m)
        return lo
    rest = find(lambda u, a: -a - brace)
    if pull <= brace + .05:
        return rest
    half = limb(kind, rest)[tied(kind)][0]
    return find(lambda u, a: half - math.hypot(u, pull + a))


def thread(e, a, b, part, paint, snap, over=.4):
    """A line a pixel wide from a to b, for what is too thin for a solid. paint: its tone, so far along it (0 to 1)."""
    (x0, y0), (x1, y1), (d0, d1) = e.px(a), e.px(b), (e.v.near(*q[:2]) + DEPTH * q[2] for q in (a, b))
    n = max(1, math.ceil(max(abs(x1 - x0), abs(y1 - y0))))
    for i in range(n + 1):
        t = i / n
        q, d = (math.floor(x0 + (x1 - x0) * t + snap[0]), math.floor(y0 + (y1 - y0) * t + snap[1])), d0 + (d1 - d0) * t + over
        if (q not in e.at or e.at[q][0] < d) and (q[1] + .5 + DEPTH * d) / (1 + DEPTH * DEPTH) > -.3:      # (not under the ground)
            e.at[q] = d, paint(t), part, True


def arrow(e, nock, way, snap, long=ARROW):
    """Its shaft; its head, and three feathers, of which one sees two."""
    at = lambda d: tuple(p + d * v for p, v in zip(nock, way))
    thread(e, at(.6), at(long - 1.6), 'arrow', lambda t: 'ò' if .18 < t else 'ñ', snap)
    e.lay('point', rod(e, at(long - 2.6), at(long + .4), ((0, 1.0), (.25, 1.15), (.7, .7), (1, .1)), snap, n=8), lambda s: '{' if s.light > .3 else ']')
    e.lay('point', rod(e, at(1.5), at(4.5), ((0, 1.05), (.75, 1.05), (1, .4)), snap, n=8), lambda s: 'õ' if 1.1 < s.t < 2.0 else 'ô' if s.light > .1 else 'ó')


def held_bow(e, pose):
    """Where it is: the middle of its grip, the way he aims, the way of its upper limb, how far behind the grip the string is, and where his right hand has it."""
    p, aim, nock = pose.palm(-1), pose.blade(), None

    def limbs(aim):
        x = heading(pose.edge[0] + pose.turn, pose.edge[1]) if pose.edge else across(e, aim)
        x = unit(tuple(v - dot(x, aim) * w for v, w in zip(x, aim)))
        return tuple(-v for v in x) if not pose.edge and (x[2] < -.05 or abs(x[2]) <= .05 and x[1] < 0) else x
    if pose.pull is True:
        nock = pose.palm(1)
        for _ in range(3):                          # (the arrow lies over his fist, so that is where it goes to)
            aim = unit(tuple(a + OVER * b - c for a, b, c in zip(p, limbs(aim), nock)))
    x = limbs(aim)
    return p, aim, x, dot(tuple(a - b for a, b in zip(p, nock)), aim) if nock else pose.pull, nock


def curve(e, pose, kind):
    """Where all of it is: the points of its two limbs in one row, the two that the string is tied to, the middle of the string, what holds the arrow, and which ways it aims and its upper limb goes."""
    brace, flat = BOWS[kind][1], 1.0
    if pose.let_go:
        snap, along_, x, aim = lying(e, pose, left=True)
        p, pull, nock, flat = along_(0), None, None, 1.5
    else:
        p, aim, x, pull, nock = held_bow(e, pose)
        snap = e.spot(p)
    line = limb(kind, bent(kind, round(pull, 2) if nock else 0))
    spot = lambda u, a: tuple(q + u * v + flat * a * w for q, v, w in zip(p, x, aim))
    pts = [spot(-u, a) for u, a in line[:0:-1]] + [spot(u, a) for u, a in line]
    rest = tuple(q - brace * w + OVER * v for q, v, w in zip(p, x, aim))
    return snap, pts, (pts[17 - tied(kind)], pts[17 + tied(kind)]), nock or (spot(0, -pull) if pull is not None else None), nock or rest, aim, x


def bow(e, pose, kind):
    long, brace, thick, thin, curl, wood, wound = BOWS[kind]
    snap, pts, (a, b), middle, at, aim, x = curve(e, pose, kind)
    n = len(pts) - 1

    def paint(s):
        k = abs(2 * s.t - 1)                        # 0 at the grip, 1 at its tips
        if k < .17:
            return wound[s.light > .2]
        if curl and .2 < k < .3:
            return '^' if s.light > .3 else '>'
        if curl and k > HOOK:
            return 'ã' if s.p[0] > 0 else 'â'
        return wood[2 if s.p[0] > .1 else 1 if s.light > -.2 else 0]                             # (its outer side is the lighter one)
    e.lay('blade', hose(e, pts, [(r, r) for i in range(n + 1) for r in [thick + (thin - thick) * abs(2 * i / n - 1) ** 1.2]], cross(x, aim), snap, n=8), lambda s: None if abs(2 * s.t - 1) < .17 else paint(s))
    e.lay('grip', hose(e, pts, [(1.12, 1.12)] * (n + 1), cross(x, aim), snap, n=8), lambda s: paint(s) if abs(2 * s.t - 1) < .17 else None)
    for end in (a, b) if middle else ():
        thread(e, end, middle, 'string', lambda t: 'ð', snap)
    if not middle:
        thread(e, a, b, 'string', lambda t: 'ð', snap)
    if pose.arrow == 'string':
        arrow(e, at, aim, snap)
    if pose.arrow == 'hand':
        q = pose.palm(1)
        way = heading(pose.off[0] + pose.turn, pose.off[1])
        arrow(e, tuple(c - 2.4 * v for c, v in zip(q, way)), way, e.spot(q))


# ---- a staff in his right hand: in its head the light gathers
STAVES = {'walking-staff': '-=+', 'crook-staff': 'ìíî', 'orb-staff': 'çëï'}                    # their wood
TOP, FOOT = 15.0, 12.0                              # from his fist to the middle of its head, and to its foot
OPENS = {'down': 1, 'side-left': 1, 'down-side': 1, 'down-side-left': 1, 'side': -1, 'up-side': -1, 'up': -1, 'up-side-left': -1}               # to which side of it the crook bends over, where he stands: away from him


def staff(e, pose, kind):
    wood, top, foot = STAVES[kind], TOP - pose.slide, FOOT + pose.slide if pose.butt is None else pose.butt
    if pose.dropped:
        snap, at, way, g = lying(e, pose, 1.4)
    else:
        q, way = pose.palm(), pose.blade()
        g, snap = across(e, way), e.spot(q)
        at = lambda d: tuple(p + d * v for p, v in zip(q, way))
    name = next(n for n, yaw in VIEWS.items() if math.isclose(math.cos(math.radians(yaw)), e.v.c, abs_tol=.01) and math.isclose(math.sin(math.radians(yaw)), e.v.s, abs_tol=.01))
    g = tuple(OPENS[name] * v for v in g) if not pose.dropped else unit((*(v * (1 if g[0] * e.v.s - g[1] * e.v.c > 0 else -1) for v in g[:2]), 1.1))      # (lying there, its bend leans on its leaves, or one would see it from its edge)
    off = lambda d, k: tuple(p + k * v for p, v in zip(at(d), g))
    bark = lambda s: wood[sum(s.light > t for t in (-.1, .45))]
    grip = {'walking-staff': 'öø', 'crook-staff': 'tu', 'orb-staff': '<>'}[kind]
    end = {'walking-staff': top - 2.6, 'crook-staff': top - 3.6, 'orb-staff': top - 3.0}[kind]

    def shaft(s):
        k = s.t - foot                              # from his fist
        if -2.4 < k < 1.8 and kind != 'orb-staff':
            return grip[s.light > .2]
        if kind == 'orb-staff' and (abs(k - 3.4) < .6 or abs(k + 4.0) < .6):
            return '^' if s.light > .3 else '>'
        if kind == 'crook-staff' and hashed(round(k)) < .2:
            return wood[0]
        return bark(s)
    e.lay('grip', rod(e, at(-foot), at(end), ((0, .8), (1, .8)), snap, n=8), shaft)
    if pose.butt is None:
        e.lay('grip', rod(e, at(-foot - .5), at(-foot + 1.0), ((0, .85), (1, 1.0)), snap, n=8), lambda s: '>' if s.light > .3 else '<')
    hot = lambda s, ch: 'ª«®»'[sum(s.light > t for t in (-.35, .0, .5))] if pose.glow > .35 else ch
    if kind == 'walking-staff':
        e.lay('guard', rod(e, at(top - 3.6), at(top - 1.3), ((0, .8), (.3, 1.1), (.9, 1.75), (1, 1.6)), snap, n=10), lambda s: '^' if s.light > .5 else '>' if s.light > -.1 else '<')
        ribbon_(e, pose, name, at(top - 3.8), snap)
        e.lay('blade', ball(e, at(top), 2.15 + .25 * pose.glow, snap), lambda s: hot(s, 'ùúûü'[sum(s.light > t for t in (-.25, .25, .86))]))
    elif kind == 'crook-staff':
        bend = [(-4.6, 0), (-3.2, -.9), (-1.4, -2.4), (.8, -2.7), (2.6, -1.5), (3.1, .5), (2.2, 2.3), (.4, 2.7), (-.8, 1.9)]
        e.lay('guard', hose(e, [off(top + u, k) for u, k in bend], [(r, r) for r in (.82, .9, .95, .95, .95, .9, .82, .72, .6)], tuple(-v for v in cross(g, way)), snap, n=8), bark)
        for (a, b), (c, d) in (((-1.6, -2.7), (-.4, -5.0)), ((2.7, -1.9), (4.6, -3.3))):
            e.lay('guard', rod(e, off(top + a, b), off(top + c, d), ((0, .5), (.4, 1.05), (1, .2)), snap, n=8), lambda s: '¦§©'[sum(s.light > t for t in (-.1, .4))])
        x, y, z = off(top - .8, 1.9)
        e.lay('guard', ball(e, (x, y, z - 1.9), 1.1, snap, n=8), lambda s: '^' if s.light > .3 else '>' if s.light > -.3 else '<')
        if pose.glow > .35:
            e.lay('blade', ball(e, at(top + .1), 1.2 + .9 * pose.glow, snap), lambda s: hot(s, ''))
    else:
        e.lay('guard', rod(e, at(top - 4.2), at(top - 2.4), ((0, .9), (.25, 1.35), (.7, 1.35), (1, .9)), snap, n=10), lambda s: '^' if s.light > .4 else '>' if s.light > -.1 else '<')
        for k in (1, -1):
            claw = [(-3.0, .7), (-1.9, 2.0), (-.2, 2.75), (1.4, 2.4), (2.5, 1.5)]
            e.lay('guard', hose(e, [off(top + u, k * v) for u, v in claw], [(r, r) for r in (.7, .75, .75, .65, .4)], tuple(-v for v in cross(g, way)), snap, n=8), lambda s: '^' if s.light > .35 else '>' if s.light > -.25 else '<')
        e.lay('blade', ball(e, at(top + .1), 1.95 + .3 * pose.glow, snap), lambda s: hot(s, '¢£¤¥'[sum(s.light > t for t in (-.3, .1, .72))]))


def hashed(i):
    return (i * 37 % 17) / 17


def ribbon_(e, pose, name, q, snap):
    """The red ribbon under its knob: two tails that hang, and come after it when it moves."""
    was = staged(name, pose.before[0]) if pose.before else pose
    d = (0, 0, 0) if pose.dropped or was.dropped else tuple(a + (TOP - 3.8 - pose.slide) * b - c for a, b, c in zip(was.palm(), was.blade(), q))
    far = math.sqrt(sum(v * v for v in d)) or 1
    d = tuple(v / far * min(1.0, far / 6) for v in d)
    for k, long in ((1, 5.2), (-1, 4.0)):
        way = unit(tuple(1.5 * a + 1.1 * w + v for a, w, v in zip(d, pose.wind, (.12 * k * -e.v.s, .12 * k * e.v.c, -.9 if not pose.dropped else -.05))))
        side = across(e, way)
        pts = [tuple(p + long * t * w + .8 * math.sin(3.6 * t + 6.3 * pose.flow + k) * t * s for p, w, s in zip(q, way, side)) for t in (0, .3, .65, 1)]
        e.lay('guard', hose(e, pts, [(.45, .8), (.45, .95), (.45, .9), (.4, .6)], side, snap, n=8), lambda s: 'uvw'[sum(s.light > t for t in (0, .5))])


# ---- a crossbow: his right fist is behind its trigger, the left one under its front, at its string or on its winch
CROSSBOWS = {                                       # from his fist to the bow at its front, and to its butt; half its span; how far its tips lie back; how thick a limb is in the middle and at its tip; how far ahead of his fist the nut is
    'hand-crossbow': (7.8, 3.2, 7.0, 3.4, 1.05, .7, 1.7), 'windlass-crossbow': (9.8, 6.2, 8.2, 3.8, 1.15, .75, 2.0), 'arbalest': (10.6, 6.8, 8.8, 4.1, 1.4, .9, 2.2)}
STOCK = {'hand-crossbow': '-=+', 'windlass-crossbow': 'äåæ', 'arbalest': '¡¬¯'}
brass = lambda s: '^' if s.light > .45 else '>' if s.light > -.15 else '<'
iron = lambda s: '¡¬¯¨'[sum(s.light > t for t in (-.1, .3, .76))]
ember = lambda s: '°±²³'[sum(s.light > t for t in (-.4, -.05, .4))]


def crossbow(e, pose, kind):
    front, butt, half, back, thick, thin, nut = CROSSBOWS[kind]
    if pose.dropped:                                # on the ground, its upper side up
        snap, at, way, g = lying(e, pose, 1.3)
        g, n = tuple((-1.35 if dot(g, (e.v.s, -e.v.c, 0)) < 0 else 1.35) * v for v in g), (0, 0, 1)
    else:
        q, way = pose.palm(), pose.blade()
        (g, n), snap = lying_open(pose.yaw, way), e.spot(q)
        at = lambda d: tuple(p + d * v for p, v in zip(q, way))
    off = lambda d, k, up=0.0: tuple(p + k * a + up * b for p, a, b in zip(at(d), g, n))
    wood, end = STOCK[kind], front + butt

    def stock(s):
        k = s.t - butt                              # from his fist
        if abs(k - front + 2.2) < .65:
            return brass(s)
        if kind == 'arbalest' and -2.6 < k < 2.2:   # its grip is wound with red leather
            return 'tu'[s.light > .1]
        return wood[sum(s.light > t for t in (-.15, .4))]
    pose.lines = [(at(-butt), at(front + .3))]
    e.lay('grip', rod(e, at(-butt), at(front + .3), ((0, 1.3), (.45 * butt / end, 1.7), ((butt - 1.7) / end, .85), ((butt + 1.3) / end, .85), ((butt + 2.4) / end, 1.15), (.92, 1.1), (1, .95)), snap, n=10), stock)
    # its bow, bent back; the more so when the string is drawn
    pull, tight = pose.span, 1 - .06 * pose.span
    pts = [off(front - (back + 1.2 * pull) * abs(u) ** 1.9, u * half * tight) for u in (i / 7 - 1 for i in range(15))]
    paint = {'hand-crossbow': lambda s: 'äåæ'[sum(s.light > t for t in (-.4, .05))], 'windlass-crossbow': iron, 'arbalest': lambda s: '^' if s.t < .07 or s.t > .93 else iron(s)}[kind]
    e.lay('blade', hose(e, pts, [(r, r) for u in (abs(i / 7 - 1) for i in range(15)) for r in [thick + (thin - thick) * u]], n, snap, n=8), paint)
    e.lay('guard', rod(e, off(front - .9, -1.2), off(front - .9, 1.2), ((0, 1.35), (1, 1.35)), snap, n=8), brass)               # and what binds it to the stock
    if kind == 'arbalest':
        loop = [(-.2, -2.0), (1.6, -2.1), (2.9, -1.2), (3.2, 0), (2.9, 1.2), (1.6, 2.1), (-.2, 2.0)]
        e.lay('guard', hose(e, [off(front + a, b) for a, b in loop], [(.55, .55)] * 7, n, snap, n=8), iron)
    winch(e, pose, kind, off, snap)
    rest = front - back - 1.2 * pull
    middle = off((front - back) + (nut - front + back) * pull, 0, 1.0)
    pose.lines += [*zip(pts, pts[1:])]
    for tip in (pts[0], pts[-1]):
        pose.lines.append((tip, middle if pull > .05 else off(rest, 0, 1.0)))
        thread(e, *pose.lines[-1], 'string', lambda t: 'ã', snap)
    if pose.arrow in ('string', 'brand'):
        bolt(e, lambda d: off(d, 0, 1.05), nut + .4, front + 3.0, snap, pose.glow)
    if pose.arrow == 'charge':                      # a round charge sits on its front: red, a band of brass, and a fuse
        c = off(front + .8, 0, 1.4)
        e.lay('point', ball(e, c, 2.75, snap), lambda s: brass(s) if abs(dot(s.n, way)) < .24 else 'óô'[s.light > .1] if s.light < .72 else 'Y')
        e.lay('point', rod(e, tuple(p + 2.3 * u for p, u in zip(c, unit(tuple(a + b for a, b in zip(g, n))))), tuple(p + 4.0 * u for p, u in zip(c, unit(tuple(a + .8 * b + .3 * w for a, b, w in zip(g, n, way))))), ((0, .6), (.6, .6), (.62, .9 + .5 * pose.glow), (1, .7 + .4 * pose.glow)), snap, n=8), lambda s: 'E' if s.t < 1.0 else '³' if s.light > -.2 else '²')


def bolt(e, at, a, b, snap, glow=0.0):
    """What it shoots is short and stout: a steel head, a shaft, and two red vanes. As he winds it, it begins to glow, from its head on."""
    hot = lambda s, ch, k: ember(s) if glow > k else ch
    e.lay('point', rod(e, at(a + 1.6), at(b - 2.2), ((0, .62), (1, .62)), snap, n=8), lambda s: hot(s, 'ñò'[s.light > .1], .8))
    e.lay('point', rod(e, at(b - 3.0), at(b + .5), ((0, .9), (.25, 1.3), (.6, .95), (1, .1)), snap, n=8), lambda s: hot(s, '{' if s.light > .4 else ']' if s.light > -.1 else '(', .2))
    e.lay('point', rod(e, at(a), at(a + 2.6), ((0, 1.15), (.7, 1.15), (1, .5)), snap, n=8), lambda s: 'õ' if 1.0 < s.t < 1.6 else 'ô' if s.light > .1 else 'ó')


def winch(e, pose, kind, off, snap):
    """A wheel of brass by its butt, and a crank that he turns to draw it."""
    back, long = CRANK[kind]
    t = math.radians(205 if pose.crank is None else pose.crank)
    e.lay('guard', rod(e, off(-back, 0, .7), off(-back, 0, 1.75), ((0, 1.7), (.6, 1.85), (1, 1.5)), snap, n=10), lambda s: brass(s) if s.cap and math.hypot(s.p[0], s.p[1]) < .8 else iron(s))
    a, b = off(-back, 0, 2.0), off(-back + long * math.cos(t), long * math.sin(t), 2.0)
    e.lay('guard', rod(e, a, b, ((0, .6), (1, .6)), snap, n=8), iron)
    if pose.crank is None:
        e.lay('guard', ball(e, b, .95, snap, n=8), lambda s: 'w' if s.light > .3 else 'v' if s.light > -.3 else 'u')


def mid(a, b, t=.72):
    return tuple(p + (q - p) * t for p, q in zip(a, b))


def stick(kind):
    """What he holds, for order.py: how far it goes on behind his right hand and before it, where its head is and how far that reaches round there (0: it has none)."""
    if kind in SWORDS:
        return 3.0, SWORDS[kind][0] + 2.5, 0, 0
    if kind in DAGGERS:
        return 2.6, DAGGERS[kind][0] + 2.1, 0, 0
    if kind in STAVES:
        return FOOT, TOP + 2.6, TOP, 2.4
    if kind in CROSSBOWS:
        return CROSSBOWS[kind][1], CROSSBOWS[kind][0] + 3.4, CROSSBOWS[kind][0], CROSSBOWS[kind][2]
    long, butt, past, _ = HEAVY[kind]
    return butt, long + past, long, {'mallet': 4.4, 'warhammer': 5.0, 'great-maul': 5.4, 'great-axe': 7.0}.get(kind, 6.0)


def lay(e, pose):
    if pose.holds in SWORDS:
        sword(e, pose, pose.holds)
    if pose.holds in HEAVY:
        heavy(e, pose, pose.holds)
    if pose.holds in STAVES and 'blade' not in pose.gone:
        staff(e, pose, pose.holds)
    if pose.holds in DAGGERS:
        for side, name in ((1, 'blade'), (-1, 'left blade')):
            if name not in pose.gone:
                dagger(e, pose, pose.holds, side)
    if pose.holds in BOWS and 'blade' not in pose.gone:
        bow(e, pose, pose.holds)
    if pose.holds in CROSSBOWS and 'blade' not in pose.gone:
        crossbow(e, pose, pose.holds)
    if pose.holds in SHIELDS:
        shield(e, pose)
