"""How the Ice Warden is drawn. All of him is solids laid out once (lib/plate.py) and seen from all eight sides; at each place one sees what is nearest there
(Eye), so nothing has to be told which part lies before which. Black ice is a few big facets, each of one tone, dark where one looks into it, with a hard line of
light along the edges that look to the light; rime lies on all that looks up. His spear, his icicles and his eyes are the pen's, placed by the pixel."""
import math

from handdrawn.sentinel.drawing import spot
from lib.pen import AROUND, Canvas, Part, compose, curve, flat, patches, ribbon
from lib.plate import Frame, along, cross, dot, look, ring, step, turned, unit

from .palette import DARK, PAL
from .skeleton import DEPTH, LONG, clamp, heading, mix, near

W, H, CX, GY = 192, 168, 96, 126                    # the cell, his middle and the ground row under him
TAU = math.tau
SIDE = {1: 'right', -1: 'left'}
FAR = dict(zip('gfedcbkjihsrq', 'edcbbajiihrqp'))
JUMP = 3.6                                          # px of depth between two bits of one part next to each other: a line runs there


def canvas():
    return Canvas(W, H, CX, GY)


class Eye:
    """What one sees of him: at each place the nearest bit of all his solids. dark: a step darker, for a crease; deep: a tone darker, for his far side."""
    dark, deep = DARK, FAR

    def __init__(self, cv, v):
        self.cv, self.v, self.at = cv, v, {}

    def lay(self, part, seen, paint):
        """paint: the tone of each bit (None: a hole), or a table of them that is made already."""
        for q, s in seen.items():
            if q in self.at and self.at[q][0] >= s.near:
                continue
            ch = paint.get(q) if isinstance(paint, dict) else paint(s)
            if ch:
                self.at[q] = s.near, ch, part, False

    def pen(self, part, drawn, depth, kept=True):
        """What the pen drew, so near at each place: depth(across, up)."""
        box = drawn.mask.getbbox()
        for Y in range(box[1], box[3]) if box else ():
            for X in range(box[0], box[2]):
                if drawn.mask.getpixel((X, Y)):
                    q = X - self.cv.cx, self.cv.gy - 1 - Y
                    d = depth(q[0] + .5, q[1] + .5)
                    if q not in self.at or self.at[q][0] < d:
                        self.at[q] = d, chr(drawn.ink.getpixel((X, Y))), part, kept

    def depth(self, q):
        return -self.v.s * q[0] + self.v.c * q[1] + DEPTH * q[2]

    def sees(self, q, slack=2.0):
        """Whether that place on him is before all else there."""
        x, z = self.v.at(*q)
        it = self.at.get((math.floor(x), math.floor(z)))
        return it is None or it[0] <= self.depth(q) + slack

    def parts(self, names, far=()):
        """far: the parts on his far side, which are a tone darker, or they run together with the near ones."""
        out, at = {n: Part(self.cv, n) for n in names}, self.at
        deep = {(x, y) for (x, y), (d, ch, n, kept) in at.items()
                if not kept and any(o and o[2] == n and o[0] - d > JUMP for o in (at.get((x + 1, y)), at.get((x - 1, y)), at.get((x, y + 1)), at.get((x, y - 1))))}
        deep = {q for line in patches(deep, AROUND) if len(line) > 6 for q in line}           # a crease is a line: a few dark pixels alone are dirt
        px = {n: (p.ink.load(), p.mask.load(), p.kept.load()) for n, p in out.items()}
        for (x, y), (d, ch, n, kept) in at.items():
            X, Y = self.cv.cx + x, self.cv.gy - 1 - y
            if not (0 <= X < self.cv.w and 0 <= Y < self.cv.h):
                continue
            if (x, y) in deep:
                ch = self.dark.get(ch, ch)
            elif n in far:
                ch = self.deep.get(ch, ch)
            ink, mask, mark = px[n]
            ink[X, Y], mask[X, Y] = ord(ch), 255
            if kept:
                mark[X, Y] = 255
        return out


# ---- solids
def loft(e, f, rings, snap=None, caps=True, hard=True, placed=None, inside=False):
    return look(e.v, f, rings, DEPTH, spot(e.v, f.o) if snap is None else snap, hard=hard, caps=caps, placed=placed, inside=inside)


def rod(e, a, b, rows, snap=None, front=(1, 0, 0), n=6, hard=True):
    """A limb from a to b: rows of (how far along, 0 to 1, how thick)."""
    d = math.dist(a, b)
    return loft(e, along(a, b, front), turned(*((t * d, r) for t, r in rows), n=n), spot(e.v, b) if snap is None else snap, hard=hard)


def edges(seen, q, s):
    """Whether another facet begins to the left of this place, or above it."""
    x, y = q
    return any(o and dot(o.n, s.n) < .97 for o in (seen.get((x - 1, y)), seen.get((x, y + 1))))


ICE = 0, .42, .72, .93


def glass(seen, dim=0, rime=.7, least=0):
    """Black ice. rime: from which slope on it lies on it."""
    out = {}
    for q, s in seen.items():
        k = step(s.light, *ICE)
        if s.n[1] > rime:
            out[q] = 'hijk'[clamp(step(s.light, .3, .62, .9) - (dim > 0), 0, 3)]
            continue
        if edges(seen, q, s):
            k += 3 if s.light > .5 else 2 if s.light > .1 else 1
        out[q] = 'abcdefg'[clamp(k - dim, least, 6)]
    return out


def skin(s, dim=0):
    return 'pqrs'[clamp(step(s.light, -.1, .36, .76) - dim, 0, 3)]


def hose(e, pts, thick, aside, snap, n=10):
    """What one sees of a tube through these places, so thick at each; aside: about where its side is."""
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


# ---- his body
CHEST = [ring(t, a, b, c, n=8, at=(o, 0)) for t, a, b, c, o in ((-3, 7.6, 7, 9, 0), (8, 11, 9.4, 13.4, .4), (17, 11, 10, 14.6, .2), (22.6, 6, 7.4, 8.6, 0))]
SKIRT = turned((-8.6, 10.6, 10.4, 12.8), (-2.6, 9.4, 9.2, 11.2), (2.4, 7.8, 7.4, 9.2), n=8)


def body(e, pose):
    c, h = pose.chest(), pose.hips()
    seen = loft(e, c, CHEST)
    px = glass(seen, rime=.8)
    for q, s in seen.items():                       # the strap of the tube, from his right shoulder to his left hip, seen through the ice
        if abs(s.p[1] * .8 - (s.t - 9) * 1.0) < 1.5 and s.t < 18 and not s.cap:
            px[q] = 'N' if s.light > .5 else 'M' if s.light > .1 else 'L'
    glints(e, c, seen, px, pose.glint)
    e.lay('chest', seen, px)
    e.lay('skirt', *twice(loft(e, h, SKIRT), glass, 0, .8))
    for a, long in ((-150, 5), (-104, 7), (-58, 5), (-22, 7), (20, 5), (56, 8), (102, 6), (150, 7)):         # icicles all round its hem
        x = math.radians(a)
        at = h((10.4 if abs(a) < 90 else 10.2) * math.cos(x), 12.4 * math.sin(x), -8)
        icicle(e, 'skirt', at, tuple(q - long * k for q, k in zip(at, h.u)), 3)


def glints(e, f, seen, px, way=0):
    """The light that stands in a pane: two bars of it across what faces us, and as it wanders they go with it."""
    x0, z0 = e.v.at(*f(0, 0, 9))
    for (x, y), s in seen.items():
        if s.n[2] > .45 and px.get((x, y), 'o') in 'abcd':
            d = (x - near(x0)) + .8 * (y - near(z0)) + 4 - 2 * way
            if -1 < d < 1.1 or 3 < d < 4:
                px[x, y] = 'bcdef'['abcd'.index(px[x, y]) + 1]


def leg(e, pose, side):
    a, knee, ankle, foot = pose.leg(side)
    name = f'{SIDE[side]} leg'
    out = Frame().turned(yaw=foot[4]).f
    dim = 0
    e.lay(name, *twice(rod(e, a, knee, ((-.1, 5.4), (.5, 5.8), (1.05, 5)), spot(e.v, ankle), out), glass, dim))
    e.lay(name, *twice(rod(e, knee, ankle, ((-.16, 4.8), (.2, 5.6), (1.0, 5.8), (1.3, 5)), spot(e.v, ankle), out), glass, dim))
    sole = Frame(foot[:3]).turned(yaw=foot[4], pitch=-foot[3])
    shoe = Frame(sole.o, sole.u, tuple(-q for q in sole.r), sole.f)                          # (its rings run along the foot)
    rings = [[(u * h, -r * w, f) for r, u in ((-1, 0), (1, 0), (1, .55), (.5, 1), (-.5, 1), (-1, .55))] for f, w, h in ((-5.6, 3.6, 5.4), (-4, 4.8, 7), (2.6, 5.2, 6.8), (7.4, 4.8, 5), (10.4, 2.4, 2.6))]
    e.lay(name, *twice(loft(e, shoe, rings, spot(e.v, ankle)), glass, dim))


def twice(seen, paint, *how):
    return seen, paint(seen, *how)


# ---- his arms
def arm(e, pose, side):
    a, el, w = pose.arm(side)
    name = f'{SIDE[side]} arm'
    snap = spot(e.v, w)
    e.lay(name, *twice(rod(e, a, el, ((-.1, 5), (.6, 5.2), (1.1, 4.4)), snap), glass, 0))
    e.lay(name, *twice(rod(e, el, w, ((-.18, 3.4), (.08, 5.2), (.62, 6), (.8, 5), (.92, 3.4)), snap, (1, 0, .3)), glass, 0, .75))
    fist(e, pose, side, el, w, snap)


def fist(e, pose, side, el, w, snap):
    """Closed round what it holds: its fingers go round that."""
    way = pose.way() if side > 0 else heading(*pose.tube)
    f = along(w, tuple(p + q for p, q in zip(w, way)), tuple(p - q for p, q in zip(w, el)))
    big = 3.9 if side > 0 else 4.4
    rings = [ring(t, r, r + .5, r, n=10) for t, r in ((-4, big - 1.2), (-3.2, big), (3.2, big), (4, big - 1.2))]
    e.lay(f'{SIDE[side]} hand', loft(e, f, rings, snap, hard=False), lambda s: 'p' if abs(abs(s.t) - 1.3) < .42 and not s.cap else skin(s))


CAP = [ring(t, a, b, c, n=7) for t, a, b, c in ((-6.4, 7.2, 7.4, 6.6), (-1.6, 8.6, 9, 8.6), (4.4, 6.4, 7, 6.6), (8.4, 2, 2.6, 2.4))]
SPIKES = {1: [((-1, 1, 3), (-12, -4, 13), 4.4), ((-3, 4.4, 0), (-12, 2, 7), 3)], -1: [((-1, 1, 3), (-11, -8, 13), 4.4), ((-1, -5, 1), (-8, -14, 7), 3.2)]}                 # they grew as the wind blew


def shoulder(e, pose, side):
    """What has grown on his shoulders in seventy winters."""
    a, el, _ = pose.arm(side)
    out = clamp(math.degrees(math.atan2((el[1] - a[1]) * side, max(1, a[2] - el[2]))), 0, 70)
    c = pose.chest()
    f = c.turned((-.8, side * 16, 18.6), roll=side * (8 + .25 * out))
    name, snap = f'{SIDE[side]} shoulder', spot(e.v, c.o)
    e.lay(name, *twice(loft(e, f, CAP, snap), glass, 0, .5, 1))
    for p, q, r in SPIKES[side]:
        e.lay(name, *twice(rod(e, f(*p), f(*q), ((-.2, r), (.36, r * .8), (1, .3)), snap, n=5), glass, 0, .97))
    for k, long in ((-44, 5), (4, 8)):
        x = math.radians(k * side)
        at = f(7 * math.sin(x), side * 7.4 * math.cos(x), -5.6)
        icicle(e, name, at, tuple(p - long * u for p, u in zip(at, c.u)), 3)


# ---- ice that hangs, and the splinters that fly
def icicle(e, part, a, b, wide, light=0):
    """From a, where it is so wide, to its tip."""
    cv, v = e.cv, e.v
    (x0, z0), (x1, z1) = v.at(*a), v.at(*b)
    x0, z0 = near(x0) + .5, near(z0) + .5
    x1, z1 = x0 + near(x1 - v.at(*a)[0]), z0 + (z1 - v.at(*a)[1])
    p = Part(cv, part)
    p.fill(ribbon([(x0, z0 + 1), mix((x0, z0), (x1, z1), .55), (x1, z1)], [wide, wide * .66, .7]), 'efg'[light])
    p.tone(ribbon([(x0 + 1.2, z0 + 1), (x1 + 1.4, z1)], [1.4, 1.2]), 'def'[light])
    p.tone(ribbon([(x0 - 1.1, z0), mix((x0 - 1.1, z0), (x1, z1), .7)], [1.1, .9]), 'g')
    d = e.depth(a) + 1.2
    e.pen(part, p, lambda x, y: d)


# ---- his cloak: it stands out behind him to his left, as it blew when he stopped
ACROSS, DOWN, FALL = 20, 12, 53.0


def cloth(u, t):
    """A place on it, in his chest's frame: u: across it, -1 (his left) to 1; t: down it, 0 to 1."""
    f0, r0, z0 = -9.4 - 2 * (1 - u * u), 14.8 * u, 22.4 - 2.6 * u * u
    # it falls steeply at first and then the wind has it, the side that the wind left most of all
    n, down, out = 8, 0.0, 0.0
    for i in range(n):
        a = math.radians(8 + (40 - 16 * u) * ((i + .5) / n * t) ** .85)
        down += math.cos(a) * t * FALL / n
        out += math.sin(a) * t * FALL / n
    fold = math.sin(TAU * (1.5 * u + .34 * t) + .4)
    out += (1.4 + 3 * t) * fold
    return f0 - out * .72, r0 + u * 3 * t - out * .8, z0 - down + 1.4 * t * math.sin(TAU * .8 * u + 2)


def hem(u):
    """How far down it goes there: it is torn, and froze so."""
    return .95 - .1 * abs(((u * 1.8 + 4.2) % 1) * 2 - 1) - .05 * math.sin(4.2 * u + 1)


def cloak(e, pose):
    c = pose.chest()
    us, ts = [-1 + 2 * i / ACROSS for i in range(ACROSS + 1)], [j / DOWN for j in range(DOWN + 1)]
    rings = [[(0, u, t) for u in us] + [(1, u, t) for u in us[::-1]] for t in ts]
    placed = []
    for t in ts:
        out = [cloth(u, t) for u in us]
        placed.append([c(*q) for q in out] + [c(q[0] + .9, q[1], q[2] - .3) for q in out[::-1]])

    def paint(s):
        u, t = s.p[1], s.p[2]
        end = hem(u)
        if t > end:
            return None
        k = step(s.light, -.24, .16, .56)
        if s.p[0] > .5:                             # its inner side
            return 'aab'[min(2, k)] if t > end - .045 else '1122'[k]
        if t > end - .05 or t < .1 + .03 * math.sin(9 * u + 1) + .02 * math.sin(17 * u):
            return 'hijk'[k]                        # rime along its hem, and on his shoulders
        if .78 < t / end < .85:
            return 'yyzz'[k]
        return '1234'[k]
    snap = spot(e.v, c.o)
    e.lay('cloak', look(e.v, Frame(), rings, DEPTH, snap, caps=False, placed=placed), paint)
    for u, long in ((-.9, 7), (-.5, 10), (.06, 6), (.44, 9), (.86, 7)):
        at = c(*cloth(u, hem(u) - .03))
        icicle(e, 'cloak', at, tuple(q - long * k for q, k in zip(at, c.u)), 2.4)


# ---- his head: an orc's, bald, with a cap of rime on it, and brows and a beard that have long been ice
SKULL = [ring(t, a, b, c, n=18) for t, a, b, c in ((-3.4, 5, 2, 4.4), (-1.6, 9.2, 5.6, 8), (1.6, 10.6, 7.6, 9.6), (5, 9.4, 9, 9.2), (8, 8.6, 9.4, 8.8), (10.4, 9.8, 9.6, 9), (13.4, 8.2, 9.2, 8.4),
                                                   (16.4, 5.4, 7, 6), (18.2, 1.4, 2, 2))]
EAR = [(-1.6, 8, 5), (-2.4, 8, 9.4), (-5.4, 14, 12.4), (-10, 18.4, 12), (-5.4, 13, 7)]
FEATHERS = ((-2, 0, 15.4), (-13, -7.6, 22.4), 4), ((-6.4, 3.6, 12), (-15.6, -1, 16.4), 3.2)


def capped(a):
    """How far down the rime comes, a degrees round his head from his nose."""
    x = math.radians(a)
    return 14.4 - 1.5 * (1 - math.cos(x)) + .9 * math.sin(5 * x + .8) + .7 * math.sin(8 * x)


def head(e, pose):
    f = pose.head()
    snap = spot(e.v, f.o)

    def face(s):
        r, t, before = abs(s.p[1]), s.t, s.p[0] > 0
        if t > capped(s.a):
            return 'hijk'[clamp(step(s.light, .16, .5, .84), 0, 3)]
        if before and 5.2 < t < 9 and 1.7 < r < 6.6:
            return 'o'                              # his eyes lie deep
        lip = 1.4 + .03 * r * r
        if before and r < 7 and lip - .55 - (pose.jaw if r < 5 else 0) < t < lip + .55:
            return 'o'                              # his mouth: its corners go down
        return skin(s, 1 if t > 9 or t < -.4 else 0)
    e.lay('head', loft(e, f, SKULL, snap, hard=False), face)
    nose = f.turned((9.6, 0, 5))
    e.lay('head', loft(e, nose, turned((-1.8, 1.6), (-.8, 2.8), (.8, 2.2), (3.4, .8), n=8), snap, hard=False), lambda s: 'p' if s.n[1] < -.4 else 'qrs'[step(s.light, .2, .6)])
    for side in (1, -1):                            # his brows: rime, thick and low
        b = f.turned((9.4, side * 4.4, 10), roll=side * -16, yaw=side * 24)
        e.lay('head', loft(e, b, turned((-1.5, .8, .8, 2.4), (-.8, 1.8, 1.8, 3.8), (.8, 1.8, 1.8, 3.8), (1.6, .8, .8, 2.4), n=10), snap, hard=False), lambda s: 'hijk'[step(s.light, 0, .36, .74)])
        ear(e, f, side, snap)
    for a, b, r in FEATHERS:                        # what the wind has blown up on him
        e.lay('head', *twice(rod(e, f(*a), f(*b), ((-.1, r), (.34, r * .84), (1, .3)), snap, n=5), glass, 0, .97))
    for r, t, long in ((-6.6, .8, 5), (-3.8, -1.8, 8), (0, -2.6, 11), (3.8, -1.8, 9), (6.6, .8, 6)):
        at = f(math.sqrt(max(0, 1 - (r / 9.4) ** 2)) * 8.8 + .8, r, t - pose.jaw)
        icicle(e, 'head', at, tuple(q - long * k for q, k in zip(at, f.u)), 3.6)
    for side in (1, -1):                            # and his tusks clear ice
        icicle(e, 'head', f(10, side * 5, 1 - pose.jaw * .7), f(10.8, side * 6, 6.4 - pose.jaw * .7), 3, 2)
    return snap


def ear(e, f, side, snap, line=EAR):
    """Long and pointed, laid back."""
    pts = [e.v.at(*f(a, side * r, u)) for a, r, u in line]
    pts = [(x + snap[0], z + snap[1]) for x, z in pts]
    p = Part(e.cv, 'head')
    low, high, up, tip, down = pts
    shape = curve([(*low, True), (*high, True), (*up, False), (*tip, True), (*down, False)])
    p.fill(shape, 'q')
    p.tone(curve([(*high, True), (*up, False), (*tip, True), (*mix(up, down, .4), False)]), 'r')
    d0, d1, x0, x1 = e.depth(f(line[0][0], side * line[0][1], line[0][2])), e.depth(f(line[3][0], side * line[3][1], line[3][2])), low[0], tip[0]
    if p.mask.getbbox():
        e.pen('head', p, lambda x, y: d0 + (d1 - d0) * clamp((x - x0) / (x1 - x0) if abs(x1 - x0) > .5 else 0, 0, 1), False)


# his eyes, his nose to the right of them: straight at us, half turned away, from the side
EYES = {'lit': (['EE..', 'WFE.', '.EED'], ['EE.', 'WFE', '.ED'], ['EE', 'FW', 'DE']), 'dim': (['....', 'DDE.', '..DD'], ['...', 'DED', '..D'], ['..', 'DE', '.D']),
        'wide': (['.EE.', 'EWWE', 'EWWE', '.EE.'], ['.E.', 'EWE', 'EWE', '.E.'], ['EE', 'WW', 'EE']), 'shut': (['....', 'pppp', '....'], ['...', 'ppp', '...'], ['..', 'pp', '..'])}
EYE = 9.4, 4.4, 7


def eyes(cv, v, pose, e, snap):
    p = Part(cv, 'eyes', edge=None, crease=False)
    if pose.eye == 'out':
        return p
    f = pose.head()
    nose = v.at(*f.way(1, 0, 0))[0]
    for side in (1, -1):
        facing = dot(f.way(.9, side * .44, 0), unit((-v.s, v.c, DEPTH)))
        q = f(EYE[0] - (1.8 if abs(nose) > .9 else 0), side * EYE[1], EYE[2])
        if facing < .1 or not e.sees(q, 4.5):
            continue
        rows = EYES[pose.eye][0 if facing > .8 else 1 if facing > .42 else 2]
        x, z = v.at(*q)
        way = nose if abs(nose) > .3 else -v.at(*f.way(0, side, 0))[0]
        if way < 0:
            rows = [r[::-1] for r in rows]
        p.stamp(rows, near(x + snap[0]) - len(rows[0]) // 2, near(z + snap[1]) + len(rows) // 2)
    return p


# ---- the message tube: brass, as long as his hand is wide and as much again above it and below
def tube(e, pose):
    a, el, w = pose.arm(-1)
    way = heading(*pose.tube)
    f = along(w, tuple(p + q for p, q in zip(w, way)), pose.chest().f)
    snap = spot(e.v, w)

    def brass(s):
        if s.cap:
            return 'H' if s.light > .2 else 'G'
        k = step(s.light, -.2, .3, .74)
        if 7 < abs(s.t) < 7.9 or abs(s.t) > 9.4:
            return 'BBCC'[k]
        return 'BCGH'[k]
    e.lay('tube', loft(e, f, turned((-9.6, 2.6), (-9.2, 3.1), (-7, 3.1), (-6.8, 2.5), (6.8, 2.5), (7, 3.1), (9.2, 3.1), (9.6, 2.6), n=12), snap, hard=False), brass)


# ---- his spear, along its own line: butt, shaft, leather where he holds it, a tuft of fur, and a long leaf of iron
LEAF, NECK = 21.0, 25.0


def spear(e, pose):
    cv, v = e.cv, e.v
    at, way = pose.arm(1)[2], pose.way()
    dx, dz = spot(v, at)
    ends = [tuple(p + (t - pose.grip) * q for p, q in zip(at, way)) for t in (0, LONG)]
    (ax, az), (bx, bz) = ((x + dx, z + dz) for x, z in (v.at(*q) for q in ends))
    full = math.dist((ax, az), (bx, bz)) or 1
    x, z = (bx - ax) / full, (bz - az) / full
    k = full / LONG
    left = (-z, x) if -z * -.56 + x * .62 > 0 else (z, -x)                                    # its side towards the light
    leaf, neck = (max(q * k, least * min(1, 2.2 * k)) for q, least in ((LEAF, 12), (NECK, 15.5)))

    def on(t, side=0.0):
        """t: px of the picture from its butt."""
        return ax + x * t + left[0] * side, az + z * t + left[1] * side
    d0, d1, trunk = e.depth(ends[0]), e.depth(ends[1]), pose.chest()

    def depth(X, Y):
        t = clamp(((X - ax) * x + (Y - az) * z) / full, 0, 1)
        q = tuple(a - b for a, b in zip(mix(ends[0], ends[1], t), trunk.o))                     # (where it would go through his cloak one sees the cloak)
        behind = dot(q, trunk.f) < 1 and v.s > -.3 and (v.s > .3 or v.c > 0 and dot(q, trunk.r) < 15.5)
        return d0 + (d1 - d0) * t - 60 * behind
    p = Part(cv, 'spear')
    p.fill([on(0, 1.5), on(full - leaf, 1.5), on(full - leaf, -1.5), on(0, -1.5)], 'M')
    p.tone([on(0, 1.7), on(full, 1.7), on(full, .5), on(0, .5)], 'N')
    p.tone([on(0, -.6), on(full, -.6), on(full, -2), on(0, -2)], 'L')
    g = pose.grip * k
    for i in range(-3, 4):                          # leather, wound round it
        c = g + i * 3.4
        p.tone([on(c - .6, 2), on(c + .6, 2), on(c + .6, -2), on(c - .6, -2)], 'L')
    p.fill([on(-1, 1.9), on(4.4 * k + .6, 1.9), on(4.4 * k + .6, -1.9), on(-1, -1.9)], 'u')
    p.tone([on(-1, -.4), on(5, -.4), on(5, -2), on(-1, -2)], 't')
    for c, long in ((.27, 4), (.55, 5), (.66, 3)):  # rime along its shaft
        p.tone([on(c * full, 1.8), on(c * full + long * k, 1.8), on(c * full + long * k, .2), on(c * full, .2)], 'j')
    e.pen('spear', p, depth)
    p = Part(cv, 'spear')
    a, b = full - leaf - 1, full + .4
    line = [on(a, 1.3), on(a + (b - a) * .2, 3.9), on(a + (b - a) * .36, 4.3), on(a + (b - a) * .74, 2.5), on(b, 0), on(a + (b - a) * .74, -2.5), on(a + (b - a) * .36, -4.3), on(a + (b - a) * .2, -3.9), on(a, -1.3)]
    p.fill(line, 'u')
    p.tone([on(a, .2), on(b, .2), on(b, 5), on(a, 5)], 'v')
    p.tone([on(a, -2.6), on(b, -2.6), on(b, -5), on(a, -5)], 't')
    p.tone([on(a, .5), on(b - 4, .5), on(b - 4, -.6), on(a, -.6)], 't')
    e.pen('spear', p, lambda X, Y: depth(X, Y) + .3)
    p = Part(cv, 'spear')                           # the tuft: fur, its tips towards his hand
    c = full - neck
    tips = [on(c + 4.6, 0), on(c + 4, 3.4), on(c + .6, 4.6), on(c - 5.4, 4.4), on(c - 3, 2.4), on(c - 7.4, 1), on(c - 3.4, -.8), on(c - 6.4, -3), on(c - 2.4, -3.2), on(c - 4.2, -5), on(c + .6, -4.6), on(c + 4, -3.4)]
    p.fill(tips, 'i')
    p.tone([on(c + 5, 5), on(c - 9, 5), on(c - 9, 1.6), on(c + 5, .6)], 'j')
    p.tone([on(c + 5, 5), on(c - 4, 5), on(c - 3, 2.8), on(c + 5, 2)], 'k')
    p.tone([on(c + 5, -2.4), on(c - 9, -2), on(c - 9, -6), on(c + 5, -6)], 'h')
    e.pen('spear', p, lambda X, Y: depth(X, Y) + 1.6)
    if pose.thrust:
        e.pen('smear', streak(cv, v, pose, at), lambda X, Y: depth(X, Y) + 2)
    return at


# ---- what a blow leaves in the air: the way his spear went, too fast to be seen, and splinters
def streak(cv, v, pose, at):
    """One long line of light along the way of his spear, from its point back past him."""
    way = pose.way()
    p = Part(cv, 'smear', edge='d')
    ks = [i / 9 for i in range(10)]
    line = [v.at(*(a + (LONG - pose.grip + 3 - k * (34 + 56 * pose.thrust)) * q for a, q in zip(at, way))) for k in ks]
    p.fill(ribbon(line, [11 * k ** .6 * (1 - k) ** .5 + .2 for k in ks]), 'Y')
    p.tone(ribbon(line, [7.2 * k ** .6 * (1 - k) ** .5 + .1 for k in ks]), 'X')
    p.tone(ribbon(line, [3.8 * k ** .6 * (1 - k) ** .5 for k in ks]), 'g')
    return p.tidy() if p.mask.getbbox() else p


def swoosh(cv, v, pose, at):
    """The way of a cut, one clean crescent: its outer edge is where the point went, and it thins out to nothing where it came from."""
    keys = [(q, heading(*way)) for q, way in pose.sweep] + [(at, pose.way())]
    n, tips, inner = 10, [], []
    steps = [(i, j / n) for i in range(len(keys) - 1) for j in range(n)] + [(len(keys) - 2, 1.0)]
    far = LONG - pose.grip
    for m, (i, k) in enumerate(steps):
        u = m / (len(steps) - 1)
        q, way = mix(keys[i][0], keys[i + 1][0], k), unit(mix(keys[i][1], keys[i + 1][1], k))
        close = far - 30 * u ** 1.8 - .4
        tips.append(v.at(*(a + far * b for a, b in zip(q, way))))
        inner.append(v.at(*(a + close * b for a, b in zip(q, way))))
    p = Part(cv, 'smear', edge='d')
    p.fill(tips + inner[::-1], 'Y')
    m = len(tips) // 5
    p.tone(tips[m:] + [mix(a, b, .6) for a, b in zip(tips, inner)][:m - 1:-1], 'X')
    p.tone(tips[2 * m:] + [mix(a, b, .3) for a, b in zip(tips, inner)][:2 * m - 1:-1], 'g')
    return p.tidy() if p.mask.getbbox() else p


SPLINTERS = [['gf', 'fd'], ['.g.', 'gfd', '.d.'], ['.gg.', 'gffd', '.ffd', '..d.'], ['..gg.', '.gffd', 'gfeed', '.feed', '..dd.']]


def bits(cv, v, pose, e):
    """Splinters in the air: those behind him, and those before him."""
    out = Part(cv, 'far bits', edge='O'), Part(cv, 'bits', edge='O')
    for f, r, z, big in pose.bits:
        p = out[e.sees((f, r, z), 3)]
        x, y = v.at(f, r, z)
        rows = SPLINTERS[clamp(big, 0, 3)]
        p.stamp(rows, near(x) - len(rows[0]) // 2, near(y) + len(rows) // 2)
    return out


# (across his chest to his right, up it): where the cracks run, from the blow outwards, and how badly he has to be cracked for each
CRACKS = [(1, ((1, 11), (4, 14), (3, 18), (8, 22))), (1, ((1, 11), (-3, 9), (-4, 4), (-9, 1))), (1, ((1, 11), (5, 8), (4, 3), (8, -2))),
          (2, ((-3, 9), (-7, 13), (-6, 18), (-12, 21))), (2, ((-4, 4), (-2, -2), (-5, -8), (-3, -14))), (2, ((5, 8), (10, 9), (12, 5), (16, 3))), (2, ((3, 18), (0, 24), (2, 29), (-1, 34))),
          (3, ((2, 29), (6, 33), (5, 38))), (3, ((4, 3), (2, -5), (5, -11), (4, -18), (7, -24))), (3, ((-9, 1), (-14, 4), (-16, 10))), (3, ((-5, -8), (-10, -12), (-9, -20)))]
LIT = dict(zip('oOabchpq1LtB' + 'direy23MCu4' + 'eskjfzNGv', 'YYYYYYYYYYYY' + 'XXXXXXXXXXX' + 'ggggggggg'))
TALL = 78


def _line(a, b):
    n = max(abs(b[0] - a[0]), abs(b[1] - a[1]), 1)
    return [(near(a[0] + (b[0] - a[0]) * i / n), near(a[1] + (b[1] - a[1]) * i / n)) for i in range(n + 1)]


def _write(res, x, y, ch):
    """Puts a pixel on whatever lies on top there, if it is his body or his cloak."""
    for name, ink_, mask in reversed(res) if 0 <= x < W and 0 <= y < H else ():
        if mask.getpixel((x, y)):
            if name in ('chest', 'skirt', 'cloak') or name[-3:] in ('leg', 'der'):
                ink_.putpixel((x, y), ord(ch))
            return


def layers(draw, pose):
    parts = [p for p in draw(pose) if p]
    res = compose(parts, DARK, least=((4, 'edcba'), (4, '4321'), (3, 'kjih'), (3, 'srqp')))
    v = parts[0].view
    if pose.crack:
        c, away = pose.chest(), v.near(*pose.chest().f[:2]) < -.2
        for bad, line in CRACKS:
            if bad <= pose.crack:
                pts = [v.at(*c(-13 if away else 10 - .03 * r * r, r, t)) for r, t in line]
                pts = [(near(CX + x), near(GY - 1 - z)) for x, z in pts]
                for a, b in zip(pts, pts[1:]):
                    for x, y in _line(a, b):
                        _write(res, x, y, 'g' if bad < 3 else 'X')
                        if pose.crack > 1 and bad == 1:
                            _write(res, x + 1, y, 'Y')
    if pose.light:
        for _, ink_, mask in res:
            for y in range(H):
                for x in range(W):
                    if mask.getpixel((x, y)) and GY - 1 - y < pose.light * TALL + 2.6 * math.sin(.8 * x) + 1.6 * math.sin(1.9 * x + 1) and (c := chr(ink_.getpixel((x, y)))) in LIT:
                        ink_.putpixel((x, y), ord(LIT[c]))
    return res


def ink(draw, pose, table=None):
    """table: other tones for all of him (a statue of ice)."""
    res = layers(draw, pose)
    if table:
        lut = [ord(table.get(chr(k), chr(k))) if k else 0 for k in range(256)]
        res = [(n, i.point(lut), m) for n, i, m in res]
    return flat(res, PAL)
