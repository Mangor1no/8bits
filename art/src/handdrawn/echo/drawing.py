"""How the Echo is drawn. It is night, poured into the shape of somebody who shouts: solids laid out once (lib/plate.py) and seen from all eight sides, dark, with the light of the
water along every edge that looks up and to the left. Smoke winds up through it. Behind it stands what it was a moment ago, and a moment before that, flat and paler: its echoes. Its
eyes, the signs and the links of its chain are placed by the pixel."""
import math

from handdrawn.scorpion import drawing as glass
from handdrawn.sentinel.drawing import spot
from PIL import Image, ImageChops

from lib.pen import AROUND, Canvas, Part, compose, flat, patches, pinholes
from lib.plate import Frame, along, cross, dot, look, ring, step, turned, unit

from .palette import DARK, PAL
from .skeleton import DEPTH, ROUND, TOP, clamp, mix, near

W, H, CX, GY = 224, 184, 112, 136                   # the cell, its middle and the ground row under it
TAU = math.tau
SIDE = {1: 'right', -1: 'left'}
NIGHT = 'abcdefg'


def canvas():
    return Canvas(W, H, CX, GY)


class Eye(glass.Eye):
    dark = DARK
    deep = dict(zip('gfedcbmlkjirqp', 'edcbbakjihhqpp'))

    over = None                                     # what lies lower than this is still in the table

    def lay(self, part, seen, paint):
        if self.over is not None and part in ('body', 'head', 'chain', 'right arm', 'left arm'):
            seen = {q: s for q, s in seen.items() if (q[1] + .5 + DEPTH * s.near) / (1 + DEPTH * DEPTH) > self.over}
        super().lay(part, seen, paint)

    def depth(self, q):
        return -self.v.s * q[0] + self.v.c * q[1] + DEPTH * q[2]


def loft(e, f, rings, snap=None, caps=True, hard=False, placed=None, inside=False):
    return look(e.v, f, rings, DEPTH, spot(e.v, f.o) if snap is None else snap, hard=hard, caps=caps, placed=placed, inside=inside)


def rod(e, a, b, rows, snap, front=(1, 0, 0), n=14, hard=False):
    """A limb from a to b: rows of (how far along, 0 to 1, how thick)."""
    d = math.dist(a, b)
    return loft(e, along(a, b, front), turned(*((t * d, r) for t, r in rows), n=n), snap, hard=hard)


def ball(e, q, big, snap, n=16):
    return loft(e, Frame(q), turned(*((big * math.sin(math.radians(a)), max(.3, big * math.cos(math.radians(a)))) for a in (-80, -52, -24, 0, 24, 52, 80)), n=n), snap)


def hose(e, pts, thick, aside, snap, n=14, inside=False):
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
    return look(e.v, Frame(pts[0]), rings, DEPTH, snap, caps=False, placed=placed, inside=inside)


# ---- what it is made of
def night(e, seen, dim=0, winds=0.0, flow=0.0, up=1.0, turns=2, at=(.06, .6, .93)):
    """The tone of each bit of it: it is hardly lit, for it is dark itself. winds: so strongly one sees the smoke go round and up in it."""
    out = {}
    for q, s in seen.items():
        lit = s.light
        if winds and not s.cap:
            lit += winds * math.sin(turns * math.radians(s.a) + up * s.t - TAU * flow)
        out[q] = 'abcd'[clamp(step(lit, *at) - dim, 0, 3)]
    return out


def ragged(a, flow, much=1.0):
    """How far a hem of smoke hangs down at a: it burns away in tongues that wander round."""
    a = math.radians(a)
    return much * (2.4 * math.sin(4 * a + TAU * flow) + 1.8 * math.sin(7 * a - TAU * flow + 1) + 1.0 * math.sin(11 * a + 2 * TAU * flow))


# the sky that stands in it: it is a hole, and what one sees through it doesn't move with it. Where from its foot, and how bright: a cross, a dot, a faint one
STARS = [(-31, 58, 2), (-22, 45, 1), (-12, 69, 1), (-27, 30, 1), (-9, 54, 0), (4, 77, 0), (13, 62, 1), (24, 71, 1), (30, 50, 1), (19, 41, 2), (35, 61, 1), (-37, 45, 0), (-18, 78, 0), (8, 37, 1), (-5, 28, 1), (27, 27, 0), (-40, 66, 1), (41, 41, 0),
         (-16, 60, 1), (16, 51, 0), (1, 64, 1), (-34, 73, 0), (33, 79, 1), (-24, 88, 1), (22, 92, 0), (4, 96, 1), (-44, 84, 0), (46, 72, 1), (-8, 88, 0), (44, 92, 0), (-30, 98, 0), (12, 84, 1), (-48, 54, 1), (50, 54, 0), (-52, 74, 0), (56, 66, 1),
         (-29, 39, 0), (-6, 41, 0), (26, 36, 1), (-14, 36, 0), (2, 48, 1), (-24, 66, 0), (28, 65, 0), (10, 70, 0), (-3, 71, 1), (-20, 53, 0), (22, 58, 0), (-35, 51, 1), (36, 53, 0), (-10, 22, 0), (6, 24, 0), (31, 43, 0), (-32, 35, 0)]


def stars(e, parts):
    for x, y, big in STARS:
        for dx, dy, ch in (((0, 0, 'g'), (1, 0, 'd'), (-1, 0, 'd'), (0, 1, 'd'), (0, -1, 'd')) if big == 2 else ((0, 0, 'f'),) if big else ((0, 0, 'd'),)):
            it = e.at.get((x + dx, y + dy))
            if it and it[2] in parts and not it[3] and it[1] in 'ab' and all((x + i, y + j) in e.at and e.at[x + i, y + j][2] in parts for i, j in ((2, 0), (-2, 0), (0, 2), (0, -2))):
                e.at[x + dx, y + dy] = it[0], ch, it[2], True


def rim(e, parts):
    """The water's light lies along whatever looks up or to the left, wherever something further away begins there."""
    lit = {}
    for (x, y), (d, ch, part, kept) in e.at.items():
        if part not in parts or kept or ch not in NIGHT:
            continue
        up, left = e.at.get((x, y + 1)), e.at.get((x - 1, y))
        a, b = up is None or d - up[0] > 5, left is None or d - left[0] > 5
        if a or b:
            lit[x, y] = 'f' if a and b else 'e'
    for line in patches(lit, AROUND):
        if len(line) >= 5:
            for q in line:
                d, ch, part, _ = e.at[q]
                e.at[q] = d, max(ch, lit[q]), part, False


# ---- the table of the Council: round, of grey stone, six signs cut into its edge
SIGNS = {                                           # five by five: a lantern, a paw, waves, a mountain, a hammer, a leaf
    'lantern': ('..#..', '.###.', '.#o#.', '.###.', '..#..'), 'paw': ('#.#.#', '.....', '.###.', '#####', '.#.#.'), 'waves': ('.#..#', '#.##.', '.....', '.#..#', '#.##.'),
    'mountain': ('..#..', '.#o#.', '.#.#.', '#...#', '#####'), 'hammer': ('####.', '#o##.', '..#..', '..#..', '..#..'), 'leaf': ('..###', '.#o##', '.##o#', '.###.', '#....')}
PEOPLES = ['lantern', 'leaf', 'hammer', 'mountain', 'waves', 'paw']                             # round it, from the one at our left
MEDALS = [0, 52, 118, 180, 242, 308]                # where each hangs on the chain


def board(e):
    """The frame of the table: it looks at us, whichever way the Echo turns."""
    v = e.v
    f = (-v.s, v.c, 0)
    return Frame((0, 0, 0), f, cross((0, 0, 1), f), (0, 0, 1))


def table(e, pose):
    f, flow = board(e), pose.flow
    snap = (0, round(pose.jolt))
    seen = loft(e, f, turned((0, 17), (2.4, 17), (3, 14.6), (6, 13.4), n=28), snap)
    e.lay('table', seen, {q: 'hijk'[clamp(step(s.light, 0, .4, .8) - (s.t > 3), 0, 3)] for q, s in seen.items()})
    seen = loft(e, f, turned((5, ROUND - 3), (6, ROUND), (TOP, ROUND), n=36), snap)
    px, more = {}, clamp(pose.out, 0, 1)
    for q, s in seen.items():
        if s.cap == 1:
            r, a = math.hypot(s.p[0], s.p[1]), math.atan2(s.p[1], s.p[0])
            pool = more * (15.4 + 2.6 * math.sin(3 * a + TAU * flow) + 1.8 * math.sin(5 * a - TAU * flow + 1))
            px[q] = 'c' if r < pool - 1.6 else 'd' if r < pool else 'h' if r < pool + 1.2 else 'l' if r > ROUND - 1.5 else 'i' if ROUND - 4.4 < r < ROUND - 3 else 'k'
        elif s.t > TOP - 1:
            px[q] = 'm' if s.light > .3 else 'l'
        else:
            px[q] = 'hijk'[step(s.light, -.1, .3, .72)]
    e.lay('table', seen, px)
    for i, name in enumerate(PEOPLES):
        a = 30 + 60 * i
        sign(e, 'table', name, f(ROUND * math.cos(math.radians(a)), ROUND * math.sin(math.radians(a)), 9.4), math.cos(math.radians(a)), snap)


def sign(e, part, name, q, facing, snap=(0, 0), tones='tu'):
    """One of the six, where it faces us."""
    if facing < .5:
        return
    x, z = e.v.at(*q)
    x, z = near(x + snap[0] - 2.5), near(z + snap[1] + 1.5)
    d = e.depth(q)
    for j, row in enumerate(SIGNS[name]):
        for i, ch in enumerate(row):
            k = x + i, z - j
            it = e.at.get(k)
            if ch != '.' and it and it[2] == part and it[0] <= d + 16:
                e.at[k] = it[0], tones[ch == 'o'], part, True


# ---- its body: smoke that comes up out of the table, a robe of it over shoulders as broad as a gate, a round head without a neck
ROBE = [ring(t, a, b, c, n=48) for t, a, b, c in ((-13, 14.6, 19, 31), (-8, 15.4, 19.4, 32.4), (-2, 15.8, 19, 32.4), (3, 15.4, 17.6, 30.6), (7, 14, 16, 26.6), (10.6, 11.4, 13.4, 19), (13, 8.6, 10.4, 12), (14.8, 5.4, 7, 7.6))]
SKULL = [(-9, 3), (-7.6, 6.2), (-4.6, 9), (0, 10.2), (4.6, 9.4), (7.8, 7), (9.8, 3.8), (10.6, 1)]


def body(e, pose):
    c, r = pose.chest(), pose.root()
    snap = spot(e.v, c.o)
    side = pose.ground().r
    a = c(-1, 0, -4)
    n = 8
    pts = [tuple(p + (q - p) * k ** (1.0 if j == 2 else 1.5) for j, (p, q) in enumerate(zip(r, a))) for k in (i / n for i in range(n + 1))]
    swell = 1 + .05 * pose.swell
    pts.append(c(-.5, 0, 6))
    thick = [(14.4, 17), (11.4, 13.4), (9.4, 11), (8.6, 10.4), (8.6, 10.4), (9.4, 12), (10.6, 15), (12, 19), (13, 22), (12, 20)]
    seen = hose(e, pts, thick, side, snap, n=24)
    e.lay('body', seen, night(e, seen, 0, .5, pose.flow, 8.5, at=(.3, .95, 2)))
    rings = []
    for q in ROBE:
        row = []
        for x, y, z in q:                           # it billows, like a cloud
            a = math.atan2(y, x)
            k = swell * (1 + .05 * math.sin(5 * a + TAU * pose.flow + z * .3) + .035 * math.sin(8 * a - TAU * pose.flow + z * .55 + 1) * clamp((14 - z) / 10, 0, 1))
            row.append((x * k, y * k, z + .7 * math.sin(4 * a - TAU * pose.flow)))
        rings.append(row)
    hem = lambda s: -8.4 + ragged(s.a, pose.flow, 1.15)                                              # noqa: E731
    seen = loft(e, c, rings, snap, inside=True, caps=False)
    px = night(e, seen, 0, .2, pose.flow, .3)
    for q, s in seen.items():
        if s.t < hem(s):
            px[q] = None
        elif s.n[2] < 0 or s.t < hem(s) + 1.4:
            px[q] = 'a'
    e.lay('body', seen, px)


def head(e, pose):
    f = pose.head()
    snap = e.head_snap = spot(e.v, f.o)
    seen = loft(e, f, turned(*SKULL, n=24), snap)
    e.lay('head', seen, night(e, seen))
    wisp(e, pose, f, snap)


def wisp(e, pose, f, snap):
    """What rises from a flame that has just gone out: off the back of its head, and it comes late."""
    n, pts, thick = 16, [], []
    now = f.o
    for i in range(n + 1):
        k = i / n
        then = pose.past(3.6 * k, lambda p: p.head().o)
        lag = [(p - q) * min(1, k * 1.6) for p, q in zip(then, now)]
        far = math.hypot(*lag)
        if far > 11 * k:                            # (it streams, it isn't stretched)
            lag = [q * 11 * k / far for q in lag]
        a = TAU * (pose.flow - 1.15 * k)
        q = f(-1.6 - 10 * k - 5.4 * math.sin(math.pi * k) + 3.2 * k * math.cos(a), 6.2 * k ** 1.2 * math.sin(a), 5.4 + 21 * k ** 1.15)
        pts.append(tuple(a + b for a, b in zip(q, lag)))
        thick.append(7.4 * (1 - k) ** 2.1 + 1.25 - .5 * k)
    seen = hose(e, pts, thick, f.r, snap, n=12)
    e.lay('head', seen, night(e, seen, 0, .3, pose.flow, 6))


LOOKS = {                                           # its right eye, seen from the front: rows from above, the side towards its nose on the right
    'lit': ('.....', 'EFFE.', '.FGGF', '..EE.'),
    'mad': ('EE...', 'FGFE.', '.EGGF', '...EE'),
    'wide': ('.EFE.', 'EGGGE', 'FGGGF', '.EFE.'),
    'shut': ('.....', '.....', 'EFFFE', '.....'),
    'dizzy': ('F.F..', '.G...', 'F.F..', '.....'),
    'sad': ('...EE', '.EFGF', 'FGFE.', '.....'),
    'out': ('.....', '.....', '.....', '.....'),
}


def eyes(e, pose):
    f, v, snap = pose.head(), e.v, e.head_snap
    for side in (1, -1):
        a = math.radians(27)
        q = f(11.2 * math.cos(a), side * 11.2 * math.sin(a), -.6)
        if v.near(*f.way(math.cos(a), side * math.sin(a), 0)[:2]) < .12:                          # that side of its face is turned away
            continue
        x, z = v.at(*q)
        x, z = near(x + snap[0]), near(z + snap[1])
        for j, row in enumerate(LOOKS[pose.eye]):
            for i, ch in enumerate(row if side > 0 else row[::-1]):
                k = x - 2 + i, z + 1 - j
                it = e.at.get(k)
                if ch != '.' and it and it[2] == 'head' and it[0] <= e.depth(q) + 5:
                    e.at[k] = it[0], ch, 'head', True


# ---- the chain of office: six medals, one for each people
def cloth(a, t, more=0.0):
    """A place on the robe: a degrees round it to its right, so high; more: so far off it."""
    rows = [(q[0][2], q[0][0], -q[len(q) // 2][0], q[len(q) // 4][1]) for q in ROBE]
    i = clamp(next((k for k, r in enumerate(rows) if r[0] > t), len(rows) - 1), 1, len(rows) - 1)
    lo, hi = rows[i - 1], rows[i]
    k = clamp((t - lo[0]) / (hi[0] - lo[0]), 0, 1)
    f, b, s = (p + (q - p) * k + more for p, q in zip(lo[1:], hi[1:]))
    c, n = math.cos(math.radians(a)), math.sin(math.radians(a))
    return (f if c > 0 else b) * c, s * n, t


def chain_at(a, low=0.0, more=.6):
    """Where the chain lies there."""
    k = math.cos(math.radians(a))
    return cloth(a, 6.6 - (11.4 if k > 0 else 6.4) * abs(k) ** 1.6 - low, more)


def over(seen, much=9.0):
    """It lies on its shoulders, too: what is hardly nearer to us doesn't cover it."""
    for s in seen.values():
        s.near += much
    return seen


def chain(e, pose):
    c = pose.chest()
    snap = spot(e.v, c.o)
    pts = [c(*chain_at(10 * i)) for i in range(37)]
    seen = over(hose(e, pts, [1.5] * 37, c.r, snap, n=6))
    e.lay('chain', seen, lambda s: 'rq'[s.light < .2] if int(s.t * 60) % 3 else 'p')
    for a, name in zip(MEDALS, PEOPLES):
        q, o = c(*chain_at(a, 2.6, 1.6)), c(0, 0, 0)
        x, y = unit((q[0] - o[0], q[1] - o[1], 0))[:2]
        medal(e, name, q, unit((x, y, .12 + .9 * abs(math.sin(math.radians(a))))), snap)


def medal(e, name, q, out, snap):
    """A round one, that turns with the chest it lies on."""
    v = e.v
    f = Frame(q, out, unit(cross((0, 0, 1), out)) if abs(out[2]) < .97 else (0, 1, 0), (0, 0, 1))
    f = Frame(q, *[cross(f.r, out), f.r, out])
    seen = over(loft(e, f, turned((-.6, 4.6), (1.4, 4.6), n=16), snap, hard=True))
    e.lay('chain', seen, lambda s: ('r' if s.light > .35 else 'q') if s.cap != 1 or math.hypot(s.p[0], s.p[1]) > 3.4 else 'a')
    facing = dot(out, unit((-v.s, v.c, DEPTH)))
    if facing > .5:
        sign(e, 'chain', name, tuple(a + 1.6 * b for a, b in zip(q, out)), facing, snap)


# ---- its arms, in wide sleeves that hang and burn away at their hems, and its hands
def arm(e, pose, side):
    a, el, w = pose.arm(side)
    name, snap = f'{SIDE[side]} arm', spot(e.v, w)
    g = pose.ground()
    pts = [mix(a, el, k) for k in (.1, .4, .7)] + [el] + [mix(el, w, k) for k in (.16, .32, .48, .64, .8)]
    thick = [8.4, 8.6, 8.2, 8, 8.4, 9, 9.8, 10.6, 11.2]
    drop = [0, 0, 0, .6, 1.4, 2.2, 3, 3.8, 4.4]                                               # (the sleeve is wider than the arm, and hangs)
    pts = [(p[0], p[1], p[2] - d) for p, d in zip(pts, drop)]
    seen = hose(e, pts, thick, g.f if abs(dot(unit(tuple(q - p for p, q in zip(el, w))), g.f)) < .8 else g.r, snap, n=20, inside=True)
    px = night(e, seen, 0, .24, pose.flow, 5)
    for q, s in seen.items():
        hem = .9 + .034 * ragged(s.a, pose.flow, .8)
        if s.t > hem:
            px[q] = None
        elif s.n[2] < 0 or s.t > hem - .05:
            px[q] = 'a'
    e.lay(name, seen, px)
    seen = rod(e, mix(el, w, .5), w, ((0, 4.6), (1, 4.4)), snap)
    e.lay(name, seen, lambda s: 'cd'[s.light > .4])
    hand(e, pose, side, snap)


FINGERS = {                                         # what a hand does: how its fingers spread, how far each bends at its root and at its middle; and so its thumb
    'open': (15, [(4, 10)] * 3, (-34, 0, 6)), 'flat': (4, [(0, 4)] * 3, (-4, 4, 4)), 'claw': (14, [(6, 62)] * 3, (-22, 20, 50)),
    'cup': (3, [(18, 24)] * 3, (6, 14, 14)), **{f'tap{i}': (6, [(-26, 34) if k == i else (4, 10) for k in range(3)], (-14, 4, 4)) for i in range(3)}}


def pale(e, seen):
    """A hand is a tone lighter than the arm it is on."""
    return {q: 'bcde'[step(s.light, -.3, .3, .82)] for q, s in seen.items()}


def hand(e, pose, side, snap):
    kind, t = pose.hand(side)
    name = f'{SIDE[side]} hand'
    if kind == 'gone':
        return
    if kind == 'fist':
        g = Frame(t.o, t.u, tuple(-q for q in t.r), t.f)                                        # (its rings along the way its knuckles look: up, to its left)
        seen = loft(e, g, [ring(at, a, b, c, n=20, square=.42) for at, a, b, c in ((-5.6, 3.6, 3.8, 4.4), (-3.4, 4.8, 4.8, 5.8), (1, 5.2, 5, 6.8), (4.2, 5, 4.8, 6.6), (6, 3.8, 4, 5.4))], snap)
        px = pale(e, seen)
        for q, s in seen.items():
            if s.t > 1.4 and s.p[0] > -3.4 and min(abs(s.p[1] - k) for k in (-2.3, 2.3)) < .5:       # between its fingers
                px[q] = 'a'
            elif s.t > 4.4 and abs(s.p[0] + .6) < .5:
                px[q] = 'b'
        e.lay(name, seen, px)
        seen = rod(e, t(-.6, -side * 6.4, -1.4), t(5.6, -side * 2.4, -4), ((-.1, 2.2), (.5, 2.5), (1, 1.8)), snap, t.r, 8)
        e.lay(name, seen, pale(e, seen))
        return
    spread, bends, (yaw, up, bend) = FINGERS[kind]
    palm = [[(f_, r_, u) for f_, r_ in ((-5, -4.4), (-5, 4.4), (-2.6, 6.2), (3.4, 6.6), (5, 5), (5, -5), (3.4, -6.6), (-2.6, -6.2))] for u in (-3.6, 3.4)]
    seen = loft(e, t, palm, snap, hard=True)
    e.lay(name, seen, pale(e, seen))
    seen = loft(e, t, [[(f_ * .8, r_ * .8, u) for f_, r_, _ in palm[0]] for u in (3.4, 4.6)], snap, hard=True)
    e.lay(name, seen, pale(e, seen))
    for k, r in enumerate((-4.4, 0, 4.4)):          # (the first one is the one beside its thumb)
        r *= side
        one, two = bends[k]
        g = t.turned((4.4, r, .6), yaw=side * (k - 1) * spread, pitch=one)
        p, q = g(0, 0, 0), g(5.4, 0, 0)
        h = Frame(q, g.f, g.r, g.u).turned(pitch=two)
        tip = h(5.2, 0, 0)
        for a, b, rows in ((p, q, ((-.15, 2.5), (.95, 2.6))), (q, tip, ((-.1, 2.6), (.7, 2.3), (1.05, 1.2)))):
            seen = rod(e, a, b, rows, snap, t.r, 6, True)
            e.lay(name, seen, pale(e, seen))
    g = t.turned((-1.4, -side * 5.8, -.6), yaw=-side * 44 + side * yaw, pitch=up)
    p, q = g(0, 0, 0), g(5, 0, 0)
    h = Frame(q, g.f, g.r, g.u).turned(yaw=side * bend)
    for a, b, rows in ((p, q, ((-.2, 2.6), (.95, 2.6))), (q, h(4.6, 0, 0), ((-.1, 2.6), (.7, 2.2), (1.05, 1.2)))):
        seen = rod(e, a, b, rows, snap, t.r, 8)
        e.lay(name, seen, pale(e, seen))


PALER = [{}, dict(zip('abcdefgrqpk', 'bbccdeeqqpk')), dict(zip('oabcdefg', 'a1111eef')), dict(zip('oabcdefg', '21111111'))]                      # as it falls silent


def echo(cv, masks):
    """What it was a moment ago, and a moment before that."""
    p = Part(cv, 'echo', edge=None, crease=False)
    for k, m in reversed(list(enumerate(masks))):
        p.mask.paste(255, (0, 0), m)
        p.ink.paste(ord('12'[min(k, 1)]), (0, 0), m)
    return p


def layers(draw, pose):
    laid = [tuple(k) for k in compose([p for p in draw(pose) if p], DARK, least=((4, 'fedcb'), (3, 'lkji')))]
    solid = Image.new('L', (W, H))
    for _, _, mask in laid:
        solid = ImageChops.lighter(solid, mask)
    for patch in pinholes(solid, 14):               # what is still open between it and its echoes
        _, ink_, mask = laid[0]
        for q in patch:
            ink_.putpixel(q, ord('1' if laid[0][0] == 'echo' else 'o'))
            mask.putpixel(q, 255)
    px, (x0, y0, x1, y1) = solid.load(), solid.getbbox()
    for patch in patches(((x, y) for y in range(y0, y1) for x in range(x0, x1) if px[x, y]), AROUND)[1:]:
        if len(patch) < 14:                         # a crumb
            for _, _, mask in laid:
                for q in patch:
                    mask.putpixel(q, 0)
    return laid


def ink(draw, pose):
    return flat(layers(draw, pose), PAL)
