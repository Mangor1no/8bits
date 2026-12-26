"""How the Night Herald is drawn. Solids laid out once (lib/plate.py) and seen from all eight sides; at each place one sees what is nearest there (Eye). He is a robe that hangs in the air, and over it a herald's
tabard, which is a board of cloth before him and one behind him and stands off him like a playing card; the coat of arms goes with the cloth. His mask and the cock on his horn have what is small on them placed by the
pixel."""
import copy
import math

from handdrawn.doubt.drawing import Eye as Base
from handdrawn.doubt.drawing import head_frame, tones
from lib.pen import Canvas, Part, compose, flat
from lib.plate import Frame, along, cross, dot, look, ring, step, turned, unit

from .palette import DARK, FAR, PAL
from .skeleton import DEPTH, LONG, WAIST, clamp, mix, near  # noqa: F401 (WAIST: for the bones)

W, H, CX, GY = 172, 172, 86, 156                    # the cell, his middle and the ground row under him
TAU = math.tau
SIDE = {1: 'right', -1: 'left'}


def canvas():
    return Canvas(W, H, CX, GY)


class Eye(Base):
    dark, deep = DARK, FAR


# ---- solids
def loft(e, f, rings, snap=None, caps=True, hard=False, placed=None, inside=False):
    return look(e.v, f, rings, DEPTH, e.spot(f.o) if snap is None else snap, hard=hard, caps=caps, placed=placed, inside=inside)


def rod(e, a, b, rows, snap, front=(1, 0, 0), n=12, hard=False):
    """A limb or a stick from a to b: rows of (how far along, how thick), or (how far along, how thick ahead, and to its sides)."""
    d = math.dist(a, b)
    return loft(e, along(a, b, front), [ring(r[0] * d, r[1], r[1], r[-1], n=n) for r in rows], snap, hard=hard)


def ball(e, q, big, snap, n=12, f=None):
    f = f or Frame()
    return loft(e, Frame(q, f.f, f.r, f.u), turned(*((big * math.sin(math.radians(a)), max(.3, big * math.cos(math.radians(a)))) for a in (-80, -50, -20, 20, 50, 80)), n=n), snap)


def hose(e, pts, thick, aside, snap, n=12, inside=False):
    """A tube through these places, so thick at each (or so deep and so wide); aside: about where its side is."""
    m, rings, placed = len(pts) - 1, [], []
    wheel = [(math.cos(TAU * j / n), math.sin(TAU * j / n)) for j in range(n)]
    for i, q in enumerate(pts):
        way = unit(tuple(y - x for x, y in zip(pts[max(0, i - 1)], pts[min(m, i + 1)])))
        d = dot(aside, way)
        r = unit(tuple(p - d * w for p, w in zip(aside, way)))
        ahead = cross(r, way)
        a, b = thick[i] if isinstance(thick[i], tuple) else (thick[i],) * 2
        rings.append([(c, s, i / m) for c, s in wheel])
        placed.append([tuple(q[k] + a * c * ahead[k] + b * s * r[k] for k in range(3)) for c, s in wheel])
    return loft(e, Frame(pts[0]), rings, snap, caps=False, placed=placed, inside=inside)


def between(rows, t, k):
    """The k-th measure of a row, so far up."""
    if t <= rows[0][0]:
        return rows[0][k]
    for a, b in zip(rows, rows[1:]):
        if t <= b[0]:
            return a[k] + (b[k] - a[k]) * (t - a[0]) / (b[0] - a[0])
    return rows[-1][k]


ROBE = tones('abcde', .02, .44, .8, .96)
WINE = tones('fghij', -.04, .4, .76, .94)
IVORY = tones('klmnp', -.24, .1, .42, .84)
BRASS = tones('qrst', -.05, .36, .78)
COMB = tones('uvwx', -.1, .4, .86)
PLUME = tones('yzABC', .0, .34, .68, .92)

# ---- his robe: nobody has ever seen what is under it
GOWN = (-44, 3.6, 6.6, 4.6), (-38, 5.8, 8.6, 6.8), (-30, 7.6, 9.6, 8.8), (-22, 8.4, 9.4, 9.6), (-14, 8.0, 8.4, 9.2), (-6, 7.2, 7.2, 8.4), (1.5, 6.4, 6.4, 7.6)
TRUNK = (-1, 6.4, 6.2, 7.4), (6, 6.4, 6.0, 8.0), (12, 6.2, 5.8, 8.8), (16.4, 5.0, 5.0, 8.4), (18.6, 3.2, 3.4, 4.6), (21.5, 2.6, 2.6, 2.8)


def hangs(pose, f, x, y, t):
    """Where a place of his robe is, or of the tabard over it, that hangs so far under his waist: it comes after him, and it sways. (Both by one rule, or the robe swings out through the board before it.)"""
    k = max(0.0, -t / 44)
    lag = pose.lag(pose.late, lambda p: p.hips().o, 13)
    sway = math.sin(TAU * (pose.flow - .8 * k))
    q = f(x - 12 * pose.flare * k ** 1.5, y, t + 7 * pose.flare * k * k)
    g = pose.ground()
    return tuple(a + b * k ** 1.3 + (g.r[i] * 2.6 * sway + g.f[i] * 1.6 * math.sin(TAU * (pose.flow + .2 - .8 * k))) * k ** 1.5 for i, (a, b) in enumerate(zip(q, lag)))


def heaped(pose, q, k=.36):
    """Cloth can't go into the ground: what comes down there lies in folds round the place."""
    low = 1.0
    if q[2] >= low:
        return q
    x, y = q[0] - pose.at[0], q[1] - pose.at[1]
    r = math.hypot(x, y) or 1
    a = math.atan2(y, x)
    out = k * (low - q[2]) * (1 + .3 * math.sin(5 * a + .3 * q[2]))
    return q[0] + x / r * out, q[1] + y / r * out, low + .8 * (1 + math.sin(7 * a + .5 * q[2]))


def inner(e, f, s):
    """Whether one looks at the inner side of a shell there."""
    x, y, z = f.way(s.p[0], s.p[1], 0)
    return (x * e.v.c + y * e.v.s) * s.n[0] + z * s.n[1] + (y * e.v.c - x * e.v.s) * s.n[2] < 0


def level(f, k):
    """A frame, but tilted only so far (0 upright, 1 as it is)."""
    u = unit(tuple(a * k + b * (1 - k) for a, b in zip(f.u, (0, 0, 1))))
    d = dot(f.f, u)
    x = unit(tuple(a - d * b for a, b in zip(f.f, u)))
    return Frame(f.o, x, cross(u, x), u)


def tatters(a, flow):
    """How far down the robe goes there: it runs out in tongues, each of another length."""
    a = math.radians(a)
    return -30.5 - 8.4 * abs(math.sin(2.5 * a + .4)) ** 1.5 - 3.4 * math.sin(2 * a + 1 + TAU * flow) - 1.6 * math.sin(5 * a - TAU * flow)


def robe(e, pose):
    h, c = pose.hips(), pose.chest()
    e.hip_snap, e.chest_snap = e.spot(h.o), e.spot(c.o)
    g = level(h, .35)
    rings = [ring(*r, n=30) for r in GOWN]
    full = 1 + .06 * pose.puff

    def paint(s):
        if s.t < tatters(s.a, pose.flow):
            return None
        fold = .42 * math.sin(math.radians(s.a) * 6 + .8 * math.sin(TAU * pose.flow)) * clamp(-s.t / 18, 0, 1)
        return ROBE(s, fold - .1 - .012 * max(0, -s.t - 12))
    e.lay('robe', loft(e, g, rings, e.hip_snap, placed=[[heaped(pose, hangs(pose, g, *p)) for p in r] for r in rings], caps=False, inside=True), paint)
    if pose.empty < .5:
        rows = [ring(t, a * full, b * full, w * full, n=22) for t, a, b, w in TRUNK]
        e.lay('robe', loft(e, c, rows, e.chest_snap, caps=False), lambda s: ROBE(s, -.1))


# ---- his tabard, and the arms on it
CLOTH = (-26, 10.8, 11.2, 13.4), (-18, 9.6, 9.8, 12.7), (-9, 8.4, 8.4, 11.7), (0, 7.8, 7.6, 11.0), (6, 7.8, 7.4, 11.0), (13, 7.4, 7.2, 11.2), (17.4, 5.6, 5.8, 9.8), (19.6, 3.4, 3.8, 6.0)
SUN = -4.4                                          # how high the black sun stands on it


def arms_on(y, t):
    """What is on the cloth there, so far from its middle and so far up: the black sun with its ring, and its rays."""
    x, z = y, t - SUN
    r = math.hypot(x, z)
    if r < 4.4:
        return 'o'
    if r < 6.0:
        return 'p' if x * -.5 + z > 1.5 else 'n'
    if r < 9.6 and abs(((math.degrees(math.atan2(z, x)) + 22.5) % 45) - 22.5) < 9.5 - .9 * (r - 6):
        return 'm'


def tabard(e, pose):
    h, c = pose.hips(), pose.chest()
    g = level(h, .35)

    def at(x, y, t):
        if t >= 0:                                  # (with nobody in it its shoulders fall in)
            flat_ = 1 - .72 * pose.empty
            return heaped(pose, c(x * (1 - .3 * pose.empty), y, t * flat_), .3)
        k = min(1, -t / 9)
        return heaped(pose, tuple(a * (1 - k) + b * k for a, b in zip(c(x, y, t), hangs(pose, g, x, y, t))), .44)
    rings = [ring(*r, n=32, square=.72) for r in CLOTH]

    def paint(s):
        x, y, t = s.p
        front = x > 0
        a = abs(math.degrees(math.atan2(y / between(CLOTH, t, 3), abs(x) / between(CLOTH, t, 1 if front else 2))))
        if t < 11.5 and a > 66:                     # it is open at his sides
            return None
        if inner(e, c, s):
            return 'f'
        if t < -23.6 or (t < 11.5 and a > 57):
            return IVORY(s, .1)
        if t < 13:
            ch = arms_on(y, t)
            if ch:
                return ch
        if t < -22.4 or (t < 11.5 and a > 53):
            return 'f'                              # a line inside its edge
        return WINE(s, .12 * math.sin(.55 * y + 1))
    e.lay('tabard', loft(e, c, rings, e.chest_snap, placed=[[at(*p) for p in r] for r in rings], caps=False, inside=True), paint)
    if pose.empty > .5:
        return
    f = c.turned((.8, 0, 19.4), 0, -4)              # a collar, that stands
    e.lay('collar', loft(e, f, turned((-.8, 5.4), (.6, 6.4), (2.6, 7.2), (3.2, 7.0), n=24), e.chest_snap, inside=True, caps=False), lambda s: 'k' if s.light < -.5 else IVORY(s, .22 * math.sin(math.radians(s.a) * 12)))


# ---- his arms: the sleeves of a tabard are boards, too, and stand off
def arm(e, pose, side):
    a, el, w = pose.arm(side)
    name, snap = SIDE[side], e.chest_snap
    d = math.dist(a, el)

    def sleeve(s):
        t = s.t / d
        if s.light < -.62 and t > .5:
            return 'f'
        if t > .9:
            return IVORY(s, .1)
        return 'f' if t > .8 else WINE(s, .05)
    e.lay(f'{name} sleeve', loft(e, along(a, el), [ring(t * d, r, r, r, n=18) for t, r in ((-.2, 2.6), (-.06, 4.6), (.3, 5.2), (.7, 6.0), (1.06, 6.9))], snap, caps=False, inside=True), sleeve)
    if pose.empty > .3:
        return
    e.lay(f'{name} arm', rod(e, a, el, ((.2, 2.7), (1.03, 2.7)), snap), lambda s: ROBE(s, -.1))
    e.lay(f'{name} arm', rod(e, el, w, ((-.06, 2.7), (.5, 2.5), (.95, 2.1)), snap), lambda s: ROBE(s, .06))
    hand(e, pose, side, el, w, snap)


def hand(e, pose, side, el, w, snap):
    """Ivory gloves. On the horn the fingers go round it, one over the other."""
    name = f'{SIDE[side]} hand'
    held = 'horn' not in pose.gone and (side > 0 or (pose.lips and pose.both is not None) or pose.two is not None)
    if held:
        t = pose.tube()
        a, b = tuple(p - 3.1 * q for p, q in zip(w, t.u)), tuple(p + 3.1 * q for p, q in zip(w, t.u))
        e.lay(name, rod(e, a, b, ((0, 1.6), (.12, 2.9), (.88, 3.0), (1, 1.6)), snap), lambda s: 'l' if (s.t + .2) % 2.1 < .55 and s.light < .85 else IVORY(s, .15))
        return
    way = unit(tuple(q - p for p, q in zip(el, w)))
    points = pose.palm if side < 0 else pose.rpalm
    if not points:
        e.lay(name, ball(e, tuple(p + 1.2 * q for p, q in zip(w, way)), 2.8, snap), lambda s: IVORY(s, .1))
        return
    c = pose.chest()
    way = unit(c.way(*points))
    palm = tuple(p + 1.4 * q for p, q in zip(w, way))
    e.lay(name, ball(e, palm, 2.6, snap), lambda s: IVORY(s, .1))
    out = c.way(0, side, .2)
    d = dot(out, way)
    out = unit(tuple(p - d * q for p, q in zip(out, way)))
    fingers = ((0, 8.4),) if pose.finger and side < 0 else ((-1.0, 4.4), (-.35, 6.6), (.35, 6.8), (1.0, 5.4))
    for k, long in fingers:                         # long ones
        v = unit(tuple(p + .5 * k * q for p, q in zip(way, out)))
        e.lay(name, rod(e, tuple(p + 1.2 * q for p, q in zip(palm, v)), tuple(p + long * q for p, q in zip(palm, v)), ((0, 1.2), (.8, 1.0), (1, .5)), snap, n=6), lambda s: IVORY(s, .2))


# ---- his head: a mask, and nothing behind it
COIF = turned((-9.4, 3.6), (-7, 6.4), (-2, 7.9), (3, 7.9), (6.4, 6.6), (8.4, 3), n=24)
MASK = (-12.4, 3.2, 1.8), (-11.0, 5.8, 3.7), (-7.4, 7.9, 5.8), (-1.8, 9.0, 7.6), (3.6, 9.0, 8.4), (7.6, 7.8, 7.6)


def shell(f, rows, n=18, thin=.8):
    """A half shell: round its front from one ear to the other, and back again on its inner side (there its places are marked 0, 0). -> its rings, and where they are"""
    rings, placed = [], []
    for t, a, w in rows:
        far = 92 + 1.2 * t
        round_ = [math.radians(-far + 2 * far * i / (n - 1)) for i in range(n)]
        out = [((a if math.cos(q) > 0 else 6) * math.cos(q), w * math.sin(q), t) for q in round_]
        rings.append([*out, *((0, 0, t) for _ in out)])
        placed.append([*(f(*q) for q in out), *(f(x - thin * math.cos(q), y - thin * math.sin(q), z) for q, (x, y, z) in zip(round_[::-1], out[::-1]))])
    return rings, placed


BRIM = turned((0, 9.6), (.5, 11.4), (1.7, 11.2), (2.2, 8.8), n=28)
CROWN = turned((1.6, 8.8), (3.4, 9.6), (5.6, 9.0), (7.0, 6.4), (7.6, 2.0), n=26)
# the long feathers of a cock's tail: from where on his cap each comes, over which place it goes, and where its tip hangs (forward, to his right, up), how broad it is
SICKLES = [((-4.0, 3.4, 9.4), (-8.0, 7.6, 27.0), (-24.0, 15.0, 17.0), 2.6), ((-5.0, .6, 9.8), (-12.0, .6, 23.5), (-28.0, 1.0, 10.0), 2.7), ((-3.6, -2.6, 9.8), (-7.0, -8.0, 23.0), (-20.0, -14.6, 14.0), 2.4),
           ((-5.8, 4.0, 8.4), (-13.0, 9.0, 16.0), (-21.0, 14.0, 2.0), 2.2), ((-5.6, -3.2, 8.4), (-12.0, -8.0, 16.0), (-18.0, -13.0, 5.0), 2.1)]


def head(e, pose):
    f, turn, nod = head_frame(e, pose)
    snap = e.head_snap = e.spot(f.o)
    if 'mask' not in pose.gone:
        if not pose.fallen:                         # (nobody is behind it, but as long as he hangs there one doesn't see that)
            e.lay('head', loft(e, f, COIF, snap), lambda s: ROBE(s, -.2))
        rings, placed = shell(f, MASK)
        e.lay('mask', loft(e, f, rings, snap, placed=placed, inside=True, caps=False), lambda s: ('b' if s.light < .3 else 'k') if math.hypot(s.p[0], s.p[1]) < 1.7 else IVORY(s, .14))
        e.lay('mask', rod(e, f(8.4, 0, 2.6), f(9.7, 0, -2.4), ((0, .5), (.7, 1.3), (1, .9)), snap, n=8), lambda s: IVORY(s, .2))
        face(e, pose, f, turn, nod, snap)
    if 'cap' in pose.gone:
        return
    if pose.cap:
        x, r, z, bowed, tilted = pose.cap
        f = Frame((x, r, z)).turned(pitch=bowed, roll=tilted)
        snap = e.spot(f.o)
    g = f.turned((-.8, 0, 6.2), pitch=-9, roll=-9)
    e.lay('cap', loft(e, g, BRIM, snap), lambda s: 'a' if s.cap < 0 or s.light < -.3 else 'n' if s.t > .3 and s.t < 1.5 and s.light > .3 and abs(s.a) < 200 and False else ROBE(s, .16))
    e.lay('cap', loft(e, g, CROWN, snap), lambda s: 'm' if 1.7 < s.t < 2.7 else ROBE(s, .1 + .16 * math.sin(math.radians(s.a) * 8)))
    late = pose.lag(1.7, lambda p: p.cap[:3] if p.cap else p.head().o, 9)
    for i, (a, b, c, wide) in enumerate(SICKLES):
        n = 9
        sway = 1.3 * math.sin(TAU * (pose.flow + .17 * i))
        up = 7 * pose.ruffle
        pts = []
        for j in range(n + 1):
            t = j / n
            q = tuple(p * (1 - t) ** 2 + 2.1 * o * t * (1 - t) + r * t * t for p, o, r in zip(a, b, c))
            q = g((q[0] + .8) + 6 * pose.ruffle * t, q[1] + sway * t * t + 3 * pose.ruffle * t * (1 if a[1] > 0 else -1), q[2] - 6.2 + up * t)
            pts.append(tuple(x + y * t ** 1.4 for x, y in zip(q, late)))
        flat_ = abs(e.v.s)                          # (seen from the front or from behind a feather would be a twig)
        thick = [(w, max(.7, w * (.45 + .5 * flat_))) for w in (wide * (.35 + 1.3 * t if t < .5 else 1.0 if t < .8 else (1 - t) * 4.6 + .08) for t in (j / n for j in range(n + 1)))]
        e.lay('feathers', hose(e, pts, thick, f.r, snap, n=10), lambda s, i=i: PLUME(s, .1 + .3 * (i == 0) - .25 * (i == 3)) if abs(s.p[0]) > .3 or s.t > .9 else 'B')


# his face, pixel by pixel: a string for each row down, as seen from the front (0), and from his right quarter (1) and side (2), turned to our right: (the rows, the column of the first pixel from the middle of his head,
# the row of the first above it)
EYES = {
    'shut': {0: (['.ll......ll.', 'l..........l', '............', 'o..o....o..o', '.oo......oo.', '..l......l..', '..l......l..'], -6, 4), 1: (['.ll....l.', 'l.......l', '.........', 'o..o..o.o', '.oo....o.', '..l....l.', '..l....l.'], -3, 4),
             2: (['ll.', '..l', '...', 'o.o', '.o.', '.l.', '.l.'], 4, 4)},
    'tight': {0: (['o..........o', '.oo......oo.', '...o....o...', '.oo......oo.', '..l......l..'], -6, 3), 1: (['o.......o', '.oo...oo.', '...o.o...', '.oo...oo.', '..l....l.'], -3, 3), 2: (['o..', '.oo', 'oo.', '.l.'], 4, 3)},
    'half': {0: (['.ll......ll.', 'l..........l', '............', 'oooo....oooo', 'oHHo....oHHo', '.II......II.', '..l......l..'], -6, 4), 1: (['.ll....l.', 'l.......l', '.........', 'oooo..ooo', 'oHHo..oHo', '.II....I.', '..l....l.'], -3, 4),
             2: (['ll.', '..l', '...', 'ooo', 'oHo', '.I.', '.l.'], 4, 4)},
    'open': {0: (['.ll......ll.', 'l..........l', '.oo......oo.', 'oHHo....oHHo', 'HHJH....HJHH', 'HHJH....HJHH', 'oIIo....oIIo', '.oo......oo.'], -6, 5), 1: (['.ll....l.', 'l.......l', '.oo....o.', 'oHHo..oHo', 'HHJH..HJH', 'HHJH..HJH', 'oIIo..oIo', '.oo....o.'], -3, 5),
             2: (['ll.', '..l', '.oo', 'oHH', 'HHJ', 'HHJ', 'oII', '.oo'], 4, 5)},
}
MOUTHS = {
    'o': {0: (['.oo.', 'oDDo', 'oDDo', 'oDDo', '.oo.'], -2, -4), 1: (['.oo', 'oDD', 'oDD', 'oDD', '.oo'], 2, -4), 2: (['.o', 'oD', 'oD', '.o'], 6, -4)},
    'horn': {0: (['.oo.', 'oDDo', '.oo.'], -2, -5), 1: (['.oo', 'oDD', '.oo'], 2, -5), 2: (['oo', 'DD', 'oo'], 6, -5)},
    'wide': {0: (['.oooo.', 'oDDDDo', 'oDDDDo', 'oDDDDo', 'oDDDDo', '.oDDo.', '..oo..'], -3, -3), 1: (['.ooo', 'oDDD', 'oDDD', 'oDDD', 'oDDD', '.oDD', '..oo'], 1, -3), 2: (['.oo', 'oDD', 'oDD', 'oDD', 'oDD', '.oo'], 5, -3)},
    'small': {0: (['oo'], -1, -6), 1: (['oo'], 3, -6), 2: (['oo'], 6, -6)},
}
NOSE = {0: (['.l', '.l', 'lk'], -1, 1), 1: (['.l', 'lk'], 4, 0), 2: (['.'], 0, 0)}


def face(e, pose, f, turn, nod, snap):
    k = abs(turn)
    if k > 2 or 'face' in pose.gone:
        return
    x, z = e.px(f.o)
    x, z = near(x + snap[0]), near(z + snap[1]) - (2, 2, 1)[k] - nod

    def put(rows, left, up):
        if turn < 0:
            wide = max(map(len, rows))
            rows, left = [r.ljust(wide, '.')[::-1] for r in rows], -left - wide
        e.stamp((x + left, z + up), rows, 'mask', ('mask',))
    for rows in (NOSE[k], EYES[pose.eye][k], MOUTHS[pose.mouth][k]):
        put(*rows)


# ---- his horn: a carnyx, that is taller than he is, and at its end a cock that crows in the night
def horn(e, pose):
    t = pose.tube()
    snap = e.horn_snap = e.spot(pose.fist(1))
    pts = [t(*q) for q in ((-8, 0, -1), (-5.4, 0, -3.0), (-2.4, 0, -2.8), (-.4, 0, -.6), (0, 0, 3))]
    n = 16
    pts += [t(0, 0, 3 + (LONG - 3) * (i + 1) / n) for i in range(n)] + [t(.6, 0, LONG + 2.4), t(2.2, 0, LONG + 4.6)]
    m = len(pts) - 1

    def tube(s):
        u = s.t * m
        if u < 1.2:
            return BRASS(s, .2)
        long = (u - 4) / n * LONG
        if pose.crack and long > 0:                 # a crack runs up it, and it has branches
            a = (s.a + 180) % 120 - 60 - 44 * (abs((long / 9) % 2 - 1) * 2 - 1)
            if abs(a) < 13:
                return 'G' if pose.crack > 1 else 'F' if pose.glow > .5 else 'D'
        if any(abs(long - q) < 1.15 for q in (3, 21, 37, 46)):
            return BRASS(s, .16)
        return IVORY(s, .02)
    thick = [1.7, 1.2, 1.3, 1.45, 1.5] + [1.5 + .9 * ((i + 1) / n) ** 1.6 for i in range(n)] + [2.9, 3.6]
    e.lay('horn', hose(e, pts, thick, t.r, snap, n=12), tube)
    cock(e, pose, t, snap)


def cock(e, pose, t, snap):
    h = t.turned((3.4, 0, LONG + 6.4), pitch=-14 * pose.gape)
    g = pose.gape
    lit = pose.glow
    e.lay('cock', loft(e, Frame(h.o, tuple(-q for q in h.u), h.r, h.f), [ring(x, a, a, w, n=16) for x, a, w in ((-5.6, 1.4, 1.2), (-4.4, 3.2, 2.8), (-1.6, 4.3, 3.7), (1.6, 4.1, 3.5), (4.2, 3.0, 2.7), (5.2, 1.6, 1.6))], snap),
          lambda s: 'k' if -3.4 < s.t < -2.5 else IVORY(s, .02))                              # (a line is cut round it, behind its cheeks)
    e.lay('throat', ball(e, h(4.0, 0, -1.0), 2.7, snap), lambda s: 'G' if lit > .8 else 'F' if lit > .4 else 'E' if lit > .1 else 'D')
    up = [h(3.0, 0, 1.2), h(7.0, 0, 2.2 + .8 * g), h(11.0, 0, 1.6 + 1.6 * g), h(13.6, 0, -1.2 + 1.6 * g)]                                                        # a beak like a hook
    e.lay('beak', hose(e, up, [(3.0, 2.7), (2.5, 2.1), (1.7, 1.4), (.5, .5)], h.r, snap, n=10), lambda s: BRASS(s, .1) if s.t > .62 else IVORY(s, .02))
    down = [h(2.6, 0, -2.0), h(2.6 + 4.2 * math.cos(g), 0, -2.6 - 4.6 * math.sin(g)), h(2.6 + 8.2 * math.cos(.95 * g), 0, -2.4 - 9.0 * math.sin(.95 * g))]
    e.lay('beak', hose(e, down, [(1.7, 2.4), (1.4, 1.8), (.5, .5)], h.r, snap, n=10), lambda s: BRASS(s) if s.t > .7 else IVORY(s, -.1))
    for a, b, wide in (((4.4, 3.0), (3.4, 8.4), 1.7), ((1.8, 3.6), (-1.0, 11.2), 2.1), ((-1.2, 3.8), (-5.4, 11.4), 2.2), ((-3.8, 2.8), (-9.4, 8.8), 2.1), ((-5.0, .4), (-11.4, 4.2), 1.9), ((-4.4, -3.0), (-10.2, -1.4), 1.6)):  # its comb runs down its nape
        e.lay('comb', rod(e, h(a[0], 0, a[1]), h(b[0], 0, b[1]), ((0, wide, .9), (.5, .8 * wide, .8), (1, .4, .4)), snap, front=h.f, n=8), lambda s: COMB(s, -.12))
    for side in (1, -1):
        q = h(2.2, side * 3.4, 1.3)                 # its eye: a hole
        x, z = e.px(q)
        at = near(x + snap[0] - .5), near(z + snap[1] - .5)
        for i, ch in ((0, 'F' if lit > .4 else 'o'), (-1 if e.v.c * dot(h.f, (1, 0, 0)) > 0 else 1, 'o')):
            it = e.at.get((at[0] + i, at[1]))
            if it and it[2] == 'cock' and it[0] <= e.far(q) + 1.6:
                e.at[at[0] + i, at[1]] = it[0], ch, 'cock', True


def halfway(pose):
    """Where the cock's head was in the middle of its way here."""
    a, then = pose.sweep[-1], copy.copy(pose)
    then.rh, then.horn = mix(a[0], pose.rh, .4), tuple(p + (q - p) * .4 for p, q in zip(a[1], pose.horn))
    return then.bell()


def swoosh(cv, v, pose):
    """The horn's way through the air as he swings it: one clean crescent, broad behind the cock's head, and it thins out to where it came from."""
    keys, tips, inner, n = [*pose.sweep, (pose.rh, pose.horn)], [], [], 8
    steps = [(i, j / n) for i in range(len(keys) - 1) for j in range(n)] + [(len(keys) - 2, 1.0)]
    for m, (i, k) in enumerate(steps):
        u, then = m / (len(steps) - 1), copy.copy(pose)
        then.rh, then.horn = mix(keys[i][0], keys[i + 1][0], k), tuple(a + (b - a) * k for a, b in zip(keys[i][1], keys[i + 1][1]))
        t = then.tube()
        tips.append(v.at(*t(2, 0, LONG + 11)))
        inner.append(v.at(*t(0, 0, LONG + 10 - (LONG * .62) * u ** 1.6)))
    p = Part(cv, 'smear', edge='f')
    p.fill(tips + inner[::-1], 'h')
    m = len(tips)
    for since, deep, ch in ((.2, .8, 'k'), (.42, .55, 'l'), (.62, .3, 'n')):
        a = int(m * since)
        p.tone(tips[a:] + [mix(x, y, deep) for x, y in zip(tips, inner)][:a - 1 if a else None:-1], ch)
    return p.tidy()


LEAST = (4, 'edcba'), (4, 'jihgf'), (3, 'pnmlk'), (3, 'tsrq'), (3, 'xwvu'), (4, 'CBAzy')


def layers(draw, pose, dark=DARK):
    return compose([p for p in draw(pose) if p], dark, least=LEAST, shade='a')


def ink(draw, pose):
    return flat(layers(draw, pose), PAL)
