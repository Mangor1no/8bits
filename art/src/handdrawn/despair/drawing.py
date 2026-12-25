"""How Elise and little Mae are drawn. They are shadows: solids laid out once (lib/plate.py), seen from all eight sides, at each place what is nearest (Eye). Two lights fall on them. The night's is
cold and faint and comes from the upper left, so that one sees their forms at all; the lantern's is warm and low and always comes from behind them, for a shadow turns away from the light:
so it lies on their backs, on the red scarf and on the braid, and their faces are dark. Their faces, the bow of the apron and the glow of an ember are placed by the pixel."""
import math

from handdrawn.echo.drawing import hose, ragged
from handdrawn.sentinel.drawing import spot
from handdrawn.vanguard.drawing import Eye as Base
from lib.pen import Canvas, compose, flat
from lib.plate import Frame, along, dot, look, ring, step, turned, unit

from .palette import DARK, PAL
from .skeleton import DEPTH, WAIST, clamp, near

W, H, CX, GY = 128, 116, 64, 94                     # the cell, its middle and the ground row under it
TAU = math.tau
SIDE = {1: 'right', -1: 'left'}


def canvas():
    return Canvas(W, H, CX, GY)


class Eye(Base):
    """lamp: where the lantern's light comes from, as one sees it."""
    dark = DARK
    deep = dict(zip('fedcbkjiqpnutszyxEDCB', 'edcbbjihpnmtsoyxbDCBA'))
    lamp = 0, 0, 0
    burn = 0.0

    def lay(self, part, seen, paint):
        if part != 'pool':                          # only what is over the floor
            seen = {q: s for q, s in seen.items() if (q[1] + .5 + DEPTH * s.near) / (1 + DEPTH * DEPTH) > .3}
        super(Base, self).lay(part, seen, paint)

    def warm(self, s):
        """How much of the lantern's light falls there."""
        return dot(s.n, self.lamp)


def loft(e, f, rings, snap=None, caps=True, hard=False, placed=None, inside=False):
    return look(e.v, f, rings, DEPTH, spot(e.v, f.o) if snap is None else snap, hard=hard, caps=caps, placed=placed, inside=inside)


def rod(e, a, b, rows, snap, front=(1, 0, 0), n=10, hard=False):
    d = math.dist(a, b)
    return loft(e, along(a, b, front), turned(*((t * d, r) for t, r in rows), n=n), snap, hard=hard)


def ball(e, q, big, snap, n=12, f=None):
    f = f or Frame()
    return loft(e, Frame(q, f.f, f.r, f.u), turned(*((big * math.sin(math.radians(a)), max(.3, big * math.cos(math.radians(a)))) for a in (-80, -50, -20, 20, 50, 80)), n=n), snap)


# ---- what they are made of: the cold tones, and over them the warm ones where the lantern is
def tones(cold, hot, cat=(.1, .52, .88), hat=(.5, .78, .93)):
    """A painter: `cold` from the night's light, `hot` where more than hat[0] of the lantern's falls."""
    def paint(e, s, more=0.0, dim=0):
        w = e.warm(s) + more
        k = step(w, *hat)
        if k:
            return hot[clamp(k - 1 - dim, 0, len(hot) - 1)]
        return cold[clamp(step(s.light + more, *cat) - dim, 0, len(cold) - 1)]
    return paint


CLOTH = tones('abcd', 'ABC', hat=(.42, .74, .93))
SKIN = tones('sttu', 'npq', hat=(.6, .84, .95))
HAIR = tones('mnnp', 'npqr', (.0, .3, .62), (.36, .6, .84, .96))
WOOL = tones('hijk', 'jkkl', (-.2, .16, .5), (.3, .5, .9, .97))
APRON = tones('cxyy', 'BCD', hat=(.5, .8, .95))


# ---- the smoke that runs out from under them, away from the light
def pool(e, pose):
    big = pose.spread
    if big <= 0:
        return
    g, flow = pose.ground(), pose.flow
    kid = pose.mae() if not pose.alone else None

    def far(f, r):
        """Less than 1 inside: round her, round Mae, and one tongue of it ahead of each."""
        a = math.atan2(r, f)
        wob = 1 + .1 * math.sin(3 * a + TAU * flow) + .07 * math.sin(5 * a - TAU * flow + 1)
        one = math.hypot((f - 3) / 15, r / 12.4) / wob / big
        if kid:
            x, y = f - MAE_AT[0] - pose.kid[0], r - MAE_AT[1] - pose.kid[1]
            one = min(one, math.hypot((x - 2) / 9.6, y / 7.6) / wob / big)
        return one
    n = 40
    rings = [[(26 * k * math.cos(TAU * i / n) + 4, 27 * k * math.sin(TAU * i / n) + 4, z) for i in range(n)] for k, z in ((1, 0), (.02, .1))]

    def paint(s):
        d = far(s.p[0], s.p[1])
        if d > 1:
            return None
        return '1' if d < .62 else '2' if d < .86 else '3'
    e.lay('pool', loft(e, g, rings, (0, 0), caps=False, hard=True), paint)


MAE_AT = 1.0, 16.4


# ---- Elise
def folds(a, flow, k):
    """The folds of her skirt: they stand still, only their feet stir."""
    return math.sin(7 * math.radians(a) + .8 * k * math.sin(TAU * flow))


def skirt(e, pose):
    """From her waist to the floor, narrow and long; its hem burns away in smoke."""
    h, g = pose.hips(), pose.ground()
    snap = e.hip_snap
    waist = h.o
    foot = g(pose.at[0] * .35 + pose.sway[0], pose.at[1] * .35 + pose.sway[1], 0)
    then = pose.past(2, lambda p: p.ground()(p.at[0] * .35 + p.sway[0], p.at[1] * .35 + p.sway[1], 0))
    lag = tuple(clamp(p - q, -7, 7) for p, q in zip(then, foot))
    top = waist[2]
    rows, n = ((1.0, 11.0, 12.6, 11.4), (.86, 9.4, 10.4, 9.8), (.66, 7.8, 8.4, 8.2), (.44, 6.7, 7.1, 7.3), (.22, 6.1, 6.6, 6.9), (.08, 4.9, 5.1, 5.6), (0.0, 4.2, 4.2, 4.9)), 28
    rings, placed = [], []
    for t, a, b, c in rows:
        s = t * t * (3 - 2 * t)
        mid = tuple(waist[k] + (foot[k] - waist[k]) * s + lag[k] * t * t for k in range(2))
        z = top * (1 - t)
        line, there = [], []
        for i in range(n):
            q = TAU * i / n
            r = 1 + .055 * t * folds(math.degrees(q), pose.flow, t)
            x, y = (a if math.cos(q) > 0 else b) * math.cos(q) * r, c * math.sin(q) * r
            line.append((x, y, -t))
            there.append(tuple(mid[k] + g.f[k] * x + g.r[k] * y for k in range(2)) + (z,))
        rings.append(line)
        placed.append(there)

    def paint(s):
        t = -s.t
        z = top * (1 - t)
        if z < 3 + ragged(s.a, pose.flow, .9):       # smoke
            return None if z < .4 + ragged(s.a, pose.flow, .5) else '2' if z < 1.6 + ragged(s.a, pose.flow, .8) else 'a'
        fold = .3 * folds(s.a, pose.flow, t) * (.25 + t)
        front = abs(s.a) < 46 - 9 * t and .02 < t < .76                                       # her apron
        if front:
            return 'c' if abs(s.a) > 41 - 9 * t or t > .73 else APRON(e, s, fold)
        return CLOTH(e, s, fold)
    e.lay('skirt', loft(e, g, rings, snap, placed=placed, caps=False), paint)


CHEST = [ring(t, a, b, c, n=18) for t, a, b, c in ((-.8, 4.2, 4.2, 4.9), (4, 4.6, 4.2, 5.1), (9, 5.2, 4.3, 5.9), (13, 4.6, 4.2, 6.6), (15.6, 3.4, 3.6, 5.4), (17.4, 2.4, 2.6, 3.2))]


def body(e, pose):
    c, snap = pose.chest(), e.hip_snap

    def paint(s):
        a, t = abs(s.a), s.t
        if t < .9:
            return 'x' if a < 120 else 'y'          # the strings of the apron, round her waist
        if a < 34 and 1 < t < 12.4:
            return 'c' if a > 27 or t > 11.8 else APRON(e, s)
        return CLOTH(e, s, .12 * math.sin(math.radians(s.a) * 6))
    puff = pose.swell
    e.lay('body', loft(e, c, [[(x * (1 + .05 * puff), y * (1 + .03 * puff), z + .5 * puff * (z > 3)) for x, y, z in r] for r in CHEST], snap), paint)
    e.lay('body', rod(e, c(0, 0, 15.6), c(.2, 0, 22), ((0, 2.4), (1, 2.2)), snap), lambda s: SKIN(e, s, 0, 1))
    x, z = e.v.at(*c(-4.4, 0, .4))                  # the bow of the apron at her back
    if e.lamp[2] > .2 or abs(e.lamp[0]) > .9:
        rows = ['yy.yy', 'zyyyz', '.y.y.', 'y...y', 'y...y'] if e.lamp[2] > .8 else ['yy.y', 'zyyy', '.y..', 'y.y.', 'y.y.'] if e.lamp[2] > .2 else ['yy', 'yz', 'y.', 'y.']
        if e.lamp[0] > 0:
            rows = [r[::-1] for r in rows]
        w = len(rows[0])
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                q = near(x + snap[0] - w / 2) + i, near(z + snap[1]) + 1 - j
                it = e.at.get(q)
                if ch != '.' and it and it[2] in ('body', 'skirt'):
                    e.at[q] = it[0] + .2, ch, it[2], True


HEAD = [ring(t, a, b, c, n=20) for t, a, b, c in ((-7.2, 2.0, 1.4, 1.8), (-5.6, 4.6, 3.6, 3.8), (-3, 5.9, 5.4, 5.3), (0, 6.3, 6.2, 6), (3, 6, 6.4, 5.9), (5.6, 4.4, 4.9, 4.4), (7.2, 1.2, 1.4, 1.2))]
LOCKS = [ring(t, a, b, c, n=24) for t, a, b, c in ((-6.8, 3.4, 4.8, 4.9), (-4.4, 5.0, 6.4, 6.1), (-1.4, 6.0, 7.3, 6.8), (1.8, 6.7, 7.5, 7), (4.8, 5.9, 6.5, 6), (6.8, 3.6, 3.9, 3.6), (7.8, .6, .8, .6))]


def head(e, pose):
    f, snap = pose.head(), None
    snap = e.head_snap = spot(e.v, f.o)
    e.lay('head', loft(e, f, HEAD, snap), lambda s: 'u' if s.light > .72 else 't' if s.light > .1 else 's')
    e.lay('head', ball(e, f(6.1, 0, -1.9), 1.15, snap, 8), lambda s: 'u' if s.light > .1 else 't')                                                       # her nose

    wide = 44 + 18 * abs(e.v.c * f.f[0] + e.v.s * f.f[1])                                     # from the side one sees more of her cheek

    def locks(s):
        a, t = abs(s.a), s.t
        brow = 2.2 + 3.0 * math.cos(math.radians(min(90, a * 1.35)))                          # parted in the middle; it falls beside her face, and is drawn back over her ears
        if a < 72 and t < brow and (a < wide + 1.4 * t * (t < 0) * -.6):
            return None
        return HAIR(e, s, .34 * math.sin(s.a * .2 + t * .55) + .1)
    e.lay('head', loft(e, f, LOCKS, snap), locks)
    for x, z in ((6.3, 4.9), (5.5, 5.8), (4.3, 6.7), (2.8, 7.4), (.8, 7.8)):                     # the parting
        e.mark('head', f(x, 0, z), 'm', snap)
    braid(e, pose, f)
    face(e, pose, f, snap, pose.eye, 'head', FACES)


def braid(e, pose, f):
    """Loose, down her back, tied at its end; it comes after her head."""
    c = pose.chest()
    root = f(-5.6, 0, -3.4)
    then = pose.past(1.4, lambda p: p.head()(-5.6, 0, -3.4))
    lag = tuple(clamp(p - q, -9, 9) for p, q in zip(then, root))
    s = pose.stream
    pts = []
    for i in range(9):
        k = i / 8
        q = c(-5.8 - 2.0 * math.sin(math.pi * min(1, k * 1.1)) - .6 * k, .8 + 1.0 * k * math.sin(TAU * pose.flow + 3 * k), 22 - 19 * k)
        q = tuple(root[j] * (1 - min(1, k * 4)) + q[j] * min(1, k * 4) for j in range(3))
        pts.append(tuple(q[j] + (lag[j] + .55 * s[0] * c.f[j] + .55 * s[1] * c.r[j] + (.7 * s[2] if j == 2 else 0)) * k ** 1.4 for j in range(3)))
    thick = [2.6, 2.9, 2.9, 2.7, 2.6, 2.3, 1.9, 1.3, 2.0]

    def paint(s):
        if .84 < s.t < .9:
            return 'j'                              # a ribbon: the same wool
        plait = math.sin(TAU * 4.6 * s.t + (1.7 if s.a > 0 else -1.7) * abs(math.cos(math.radians(s.a))) + (math.pi if abs(s.a) > 90 else 0))
        return HAIR(e, s, .34 * plait)
    e.lay('braid', hose(e, pts, thick, c.r, e.head_snap, n=10), paint)


# her face: it is in her own shadow. t, u, v: the light there; the lids are two lines; open, two coals.   (from her temple to her nose; front, half, side)
FACES = {
    'shut': (('vv', 'aa'), ('v', 'a')), 'lit': (('HI', 'HH'), ('H', 'H')), 'wide': (('IJ', 'IJ', 'HI'), ('I', 'J', 'H')), 'sad': (('v.', 'Hv', 'HI'), ('v', 'H')), 'out': ((), ()),
}


def face(e, pose, f, snap, eye, part, table, wide=2.55, high=-.2, ahead=5.4, mouth=-4.0):
    """The eyes, a nose, a mouth: by the pixel, where the skull has them."""
    turn = dot(f.f, unit((-e.v.s, e.v.c, 0)))       # 1: she looks at us, 0: from the side
    if turn < -.35:
        return

    def put(q, ch, slack=3.0, dx=0, dz=0):
        x, z = e.v.at(*q)
        k = near(x + snap[0] - .5) + dx, near(z + snap[1] - .5) + dz
        it = e.at.get(k)
        if it and it[2] == part and it[0] <= e.depth(q) + slack:
            e.at[k] = it[0], ch, part, True
    for side in (1, -1):
        facing = dot(f.way(.93, side * .37, 0), unit((-e.v.s, e.v.c, 0)))
        if facing < .16:
            continue
        rows = table[eye][0 if facing > .55 else 1]
        q = f(ahead, side * wide, high)
        out = 1 if e.v.at(*f.way(0, side, 0))[0] > 0 else -1
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):            # (the first is the one at her temple)
                if ch != '.':
                    put(q, ch, 4.2, (len(row) - 1 - i) * -out + (out if len(row) > 1 else 0), len(rows) // 2 - j)
    if turn > .3:
        put(f(ahead + .8, 0, -2.0), 'u', 4)
        put(f(ahead + .2, 0, mouth), 'a', 4)
        if turn > .8:
            put(f(ahead + .2, 0, mouth), 'a', 4, 1)


# ---- the scarf
WRAP = turned((-3.0, 4.6), (-1.9, 6.3), (-.3, 6.5), (.2, 6.0), (.7, 6.4), (2.2, 5.9), (3.2, 4.2), n=22)


def scarf(e, pose):
    """Wrapped once; one end hangs before her, the long one flies behind."""
    c = pose.chest()
    f = c.turned((.2, 0, 18.4), pose.look * .4, -4)
    snap = e.scarf_snap = spot(e.v, f.o)

    def paint(s):
        rib = math.sin(math.radians(s.a) * 11)
        if -.1 < s.t < .5:
            return 'i' if e.warm(s) < .5 else 'j'
        return WOOL(e, s, .16 * rib)
    e.lay('scarf', loft(e, f, WRAP, snap, inside=pose.gone > .7, caps=pose.gone <= .7), paint)
    tail(e, pose, lambda p: p.chest()(-5.6, -3.2, 18), c, 18.5, 5.4, 'scarf end', snap, 1.0, -1)
    tail(e, pose, lambda p: p.chest()(4.8, 2.4, 17), c, 12.0, 4.6, 'scarf front', snap, .35, 1)


def tail(e, pose, root, c, long, broad, name, snap, light, way):
    """An end of it: a strip of wool with a fringe. It hangs, blows where the wind of her going takes it, and comes late."""
    q0 = root(pose)
    s = pose.stream if way < 0 else tuple(.3 * v for v in pose.stream)
    ts = [i / 8 for i in range(9)]
    b = s[0] - .16 if way < 0 else s[0] * .5 + .12
    pull = unit((c.f[0] * b + c.r[0] * s[1], c.f[1] * b + c.r[1] * s[1], -1 + min(1.9, s[2])))
    side = c.r
    d = dot(side, pull)
    side = unit(tuple(a - d * b for a, b in zip(side, pull)))
    face_ = (pull[1] * side[2] - pull[2] * side[1], pull[2] * side[0] - pull[0] * side[2], pull[0] * side[1] - pull[1] * side[0])
    rings, placed = [], []
    for t in ts:
        then = pose.past(2.6 * t * light, root)
        lag = [a - b for a, b in zip(then, q0)]
        far = math.sqrt(dot(lag, lag))
        if far > 13 * t + .01:
            lag = [v * 13 * t / far for v in lag]
        wave = (1.0 + 1.6 * min(1, abs(s[0]) + abs(s[1]))) * t * math.sin(TAU * (pose.flow - .8 * t) + (0 if way < 0 else 2))
        mid = tuple(q0[k] + pull[k] * long * t + face_[k] * wave + lag[k] for k in range(3))
        w = broad / 2 * (.86 + .2 * t)
        row, there = [], []
        for u, th in ((-1, 0), (-.5, 0), (0, 0), (.5, 0), (1, 0), (1, 1), (.5, 1), (0, 1), (-.5, 1), (-1, 1)):
            row.append((th, u, t))
            there.append(tuple(mid[k] + side[k] * u * w + face_[k] * th * .9 for k in range(2)) + (max(.7, mid[2] + side[2] * u * w + face_[2] * th * .9),))
        rings.append(row)
        placed.append(there)

    def paint(s):
        u, t = s.p[1], s.p[2]
        if t > .9 and (u * 2.5 + 9) % 1 < .4:        # its fringe
            return None
        k = (t * long) % 5.2
        if k < 1.2 and t < .88:
            return 'i'                              # the same stripes as Lio's
        return 'j' if t > .88 else WOOL(e, s, .06)
    e.lay(name, loft(e, Frame(), rings[::-1], snap, caps=False, placed=placed[::-1]), paint)


# ---- her arms
def arms(e, pose):
    for side in (1, -1):
        a, el, w = pose.arm(side)
        name = f'{SIDE[side]} arm'
        i = 0 if side > 0 else 1
        snap = e.hip_snap
        e.lay(name, rod(e, a, el, ((-.06, 2.5), (.5, 2.3), (1.03, 2.0)), snap), lambda s: CLOTH(e, s))
        e.lay(name, rod(e, el, w, ((-.04, 2.0), (.5, 2.2), (.8, 2.5), (.82, 1.5), (1, 1.3)), snap), lambda s, d=math.dist(el, w): SKIN(e, s) if s.t > .81 * d else 'a' if s.t > .77 * d else CLOTH(e, s))
        hand(e, w, unit(tuple(q - p for p, q in zip(el, w))), pose.chest(), side, pose.hands[i], pose.ways[i], pose.fingers, f'{SIDE[side]} hand', snap)


def hand(e, w, way, c, side, how, points, more, name, snap):
    """A closed one is a small fist. An open one has four long fingers and a thumb."""
    if how == 'shut':
        e.lay(name, ball(e, tuple(p + 1.1 * q for p, q in zip(w, way)), 2.0, snap, 10), lambda s: SKIN(e, s, .1))
        return
    way = unit(c.way(*points)) if points else way
    palm = tuple(p + 1.4 * q for p, q in zip(w, way))
    e.lay(name, ball(e, palm, 1.9, snap, 10), lambda s: SKIN(e, s, .1))
    out = c.way(0, side, 0)
    d = dot(out, way)
    out = unit(tuple(p - d * q for p, q in zip(out, way)))
    up = (way[1] * out[2] - way[2] * out[1], way[2] * out[0] - way[0] * out[2], way[0] * out[1] - way[1] * out[0]) if way[2] < .7 else out                   # (held up, one sees the flat of it)
    for i, (k, long) in enumerate(((-.75, 4.6), (-.25, 5.6), (.25, 5.8), (.75, 4.8))):
        v = unit(tuple(p + (.55 + .3 * more) * k * q for p, q in zip(way, up)))
        a = tuple(p + 1.2 * q for p, q in zip(palm, v))
        b = tuple(p + (long + 2 * more) * q for p, q in zip(palm, v))
        e.lay(name, rod(e, a, b, ((0, .85), (.7, .7), (1, .4)), snap, n=6), lambda s: 'v' if s.light > .3 else 'u')


# ---- little Mae
KID_SKIRT = [ring(t, a, b, c, n=18) for t, a, b, c in ((6.4, 7.0, 7.4, 7.2), (9, 6.4, 6.6, 6.6), (13, 5, 5.1, 5.3), (15.4, 3.8, 3.8, 4.2), (18, 3.8, 3.7, 4.3), (20.6, 3.4, 3.4, 4.4), (22.4, 1.8, 1.8, 2.2))]
KID_HEAD = [ring(t, a, b, c, n=18) for t, a, b, c in ((-5.4, 2.4, 1.8, 2.4), (-3.8, 4.8, 4.0, 4.6), (-1, 5.6, 5.2, 5.4), (2, 5.4, 5.5, 5.3), (4.6, 3.8, 4.1, 3.8), (6, 1, 1.2, 1))]
KID_LOCKS = [ring(t, a, b, c, n=22) for t, a, b, c in ((-4, 4.6, 5.4, 5.0), (-1.4, 5.8, 6.2, 6), (1.6, 6.1, 6.4, 6.1), (4.2, 5, 5.3, 4.8), (6, 2.8, 3, 2.8), (6.9, .5, .6, .5))]


def mae(e, pose):
    m, h = pose.mae(), pose.mae_head()
    snap = e.kid_snap = spot(e.v, m.o)
    beat = pose.kid_step
    for side in (1, -1):
        s = math.sin(TAU * beat) * side if beat else 0
        a, b = m(0, side * 2.0, 8.5), m(2.6 * s, side * 2.0, 1.6 + 1.6 * max(0, s))
        e.lay('mae legs', rod(e, a, b, ((0, 1.5), (1, 1.4)), snap, n=8), lambda s: SKIN(e, s, 0, 1))
        toe = tuple(p + q for p, q in zip(b, m.way(1.0, 0, -.2)))
        e.lay('mae legs', ball(e, toe, 1.9, snap, 10), lambda s: 'a' if s.light < .5 else 'c')

    def frock(s):
        a, t = abs(s.a), s.t
        if s.cap:
            return 'a'
        fold = .28 * math.sin(6 * math.radians(s.a)) * clamp((16 - t) / 8, 0, 1)
        if t < 7.6:
            return 'b' if e.warm(s) < .5 else 'B'
        if a < 40 and t < 20 and not 14.6 < t < 15.6:
            return APRON(e, s, fold)
        return CLOTH(e, s, fold + .1)
    e.lay('mae', loft(e, m, KID_SKIRT, snap), frock)
    for side in (1, -1):
        a, el, w = pose.mae_arm(side)
        name = f'mae {SIDE[side]} arm'
        e.lay(name, rod(e, a, el, ((-.1, 1.9), (1.04, 1.7)), snap, n=8), lambda s: CLOTH(e, s, .1))
        e.lay(name, rod(e, el, w, ((-.04, 1.7), (.7, 1.8), (.72, 1.2), (1, 1.1)), snap, n=8), lambda s, d=math.dist(el, w): SKIN(e, s) if s.t > .71 * d else CLOTH(e, s, .1))
        e.lay(name, ball(e, w, 1.6, snap, 8), lambda s: SKIN(e, s, .1))
    if pose.kid_hands[0] is None:                   # her candle, for the window. It isn't lit
        w = pose.mae_arm(1)[2]
        way = m.way(.1, 0, 1)
        e.lay('candle', rod(e, tuple(p - 1.0 * q for p, q in zip(w, way)), tuple(p + 5.0 * q for p, q in zip(w, way)), ((0, 1.0), (1, 1.0)), snap, n=8), lambda s: 'w' if s.light > .3 or s.cap else 'v')
        x, z = e.v.at(*tuple(p + 5.4 * q for p, q in zip(w, way)))
        q = near(x + snap[0] - .5), near(z + snap[1])
        if w[2] > 1:
            e.at[q] = e.depth(w) + 8, 'o', 'candle', True
    kid_head(e, pose, h)


def kid_head(e, pose, h):
    snap = e.kid_head_snap = spot(e.v, h.o)
    e.lay('mae head', loft(e, h, KID_HEAD, snap), lambda s: 't' if s.light > .3 else 's')

    def locks(s):
        a, t = abs(s.a), s.t
        brow = 2.2 + .9 * math.cos(math.radians(a * 3))                                        # a fringe
        if a < 64 and t < brow:
            return None
        return HAIR(e, s, .2 * math.sin(s.a * .24 + t))
    e.lay('mae head', loft(e, h, KID_LOCKS, snap), locks)
    top = h(0, 0, 0)
    then = pose.past(1.2, lambda p: p.mae_head()(0, 0, 0))
    lag = tuple(clamp(.7 * (p - q), -2, 2) for p, q in zip(then, top))
    for side in (1, -1):                            # two bunches; each has a ribbon
        a = h(-1.0, side * 4.4, 4.0)
        b = tuple(p + q for p, q in zip(h(-1.6, side * 8.2, 4.6), lag))
        c = tuple(p + 1.6 * q for p, q in zip(h(-2.0, side * 9.8, -.4), lag))
        e.lay('bunches', hose(e, [a, tuple((p + q) / 2 for p, q in zip(a, b)), b, tuple((p + q) / 2 for p, q in zip(b, c)), c], [1.3, 2.0, 2.7, 2.4, .8], h.f, snap, n=8), lambda s: 'j' if s.t < .1 else HAIR(e, s, .1))
    face(e, pose, h, snap, pose.kid_eye, 'mae head', FACES, 2.2, -.8, 5.0, -3.6)


def embers(e, pose):
    """The light goes through them: their edges burn."""
    if pose.burn <= 0:
        return
    k = pose.burn
    at = dict(e.at)
    for (x, y), it in at.items():
        if it[2] == 'pool':
            continue
        edge = any(o is None or o[2] == 'pool' for o in (at.get((x + 1, y)), at.get((x - 1, y)), at.get((x, y + 1)), at.get((x, y - 1))))
        two = any((x + i, y + j) not in at for i, j in ((2, 0), (-2, 0), (0, 2), (0, -2)))
        noise = (x * 7 + y * 13 + int(pose.flow * 16) * 5) % 11
        if edge and noise < 11 * k:
            e.at[x, y] = it[0], 'I' if noise < 6 * k else 'H', it[2], True
        elif two and noise < 7 * k:
            e.at[x, y] = it[0], 'H' if noise < 3 * k else 'G', it[2], True


def vanish(e, pose):
    """She goes as smoke does, from her feet up. What stays the longest is the scarf."""
    if pose.gone <= 0:
        return
    line = -16 + 108 * pose.gone
    for (x, y), it in list(e.at.items()):
        tongue = line + 5 * math.sin(x * .55 + TAU * pose.flow) + 3.4 * math.sin(x * 1.3 - 2 * TAU * pose.flow)
        if y < tongue - 7 or (y < tongue and (x * 5 + y * 3 + it[0] // 3) % 4 > (y - tongue + 7) / 2):
            del e.at[x, y]
        elif y < tongue + 4 and not it[3]:
            e.at[x, y] = it[0], DARK.get(it[1], it[1]) if DARK.get(it[1]) != 'o' else it[1], it[2], False


LEAST = (4, 'edcba'), (4, 'lkjih'), (4, 'rqpnm'), (4, 'EDCBA'), (3, 'zyx'), (4, '321')


def layers(draw, pose):
    return compose([p for p in draw(pose) if p], DARK, least=LEAST)


def ink(draw, pose):
    return flat(layers(draw, pose), PAL)
