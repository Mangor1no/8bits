"""Truffle: who the Bramblebeast was, and is again once the brambles have burned off. A round, tiny piglet with mud on his snout, who
has no idea how he got here; and at his back the curly pink tail that was there all the time.

    python3 -m handdrawn.bramblebeast.truffle      writes art/handdrawn/truffle.pxo (from the side, facing right), truffle-down.pxo,
                                                   truffle-up.pxo and truffle-side-left.pxo, the masters from then on: he is in the
                                                   cast (cast/beasts.py reads the projects). It refuses to overwrite them unless
                                                   given --force.
"""
import math
import os
import sys

from builders.common import ROOT
from handdrawn.sentinel import project
from handdrawn.sentinel.drawing import spot
from handdrawn.thornmother.project import build
from lib.pen import Canvas, Part, compose, curve, flat
from lib.plate import Frame, along, dot, look, step, turned

from .drawing import behind, between, lathe, lay
from .palette import PAL as BRAMBLE
from .skeleton import DEPTH, View, mix, near

W, H, CX, GY = 64, 56, 32, 46                       # the cast's cell, his middle and the ground row under him
TAU = 2 * math.pi
K = .8                                              # pixels to a unit of all that follows


class Small(View):
    def at(self, *q):
        x, z = super().at(*q)
        return K * x, K * z


def seen(v, f, rings, snap):
    s = look(v, f, rings, DEPTH, snap, placed=[[tuple(K * c for c in f(*q)) for q in r] for r in rings])
    return {q: at for q, at in s.items() if q[1] >= 0}


VIEWS = {'down': Small(-90), 'side': Small(0), 'up': Small(90), 'side-left': Small(180)}
PAL = {'o': (78, 32, 52), 'a': (146, 64, 86), 'b': (196, 102, 120), 'c': (230, 144, 154), 'd': (249, 184, 184), 'e': (255, 220, 212),
       'p': BRAMBLE['p'], 'q': BRAMBLE['q'], 'r': BRAMBLE['r'], 'w': (255, 206, 206),        # his tail and snout: the very same pinks
       'm': (92, 60, 50), 'n': (136, 96, 66), 'l': (174, 132, 90),                            # mud
       's': (84, 50, 58), 't': (124, 80, 82), 'k': (38, 24, 42), 'W': (255, 255, 250)}       # hooves, eyes
DARK = {'e': 'c', 'd': 'b', 'c': 'a', 'b': 'a', 'a': 'o', 'r': 'q', 'q': 'p', 'p': 'o', 'l': 'n', 'n': 'm', 'm': 'o', 't': 's', 's': 'o', 'w': 'q'}

# (behind his middle, up, down, half his width)
BODY = [(-6.8, 2.2, 2, 2.2), (-5.4, 4.2, 3.6, 4.2), (-2.4, 5.5, 4.6, 5.6), (1.2, 5.9, 4.8, 5.9), (4.6, 5.1, 4.2, 5), (6.7, 3.2, 2.8, 3.2), (7.6, 1.2, 1.2, 1.2)]
HEAD = [(-5.6, 2.6, 2.6, 2.9), (-4.2, 4.2, 3.7, 4.5), (-1, 5.7, 4.7, 6), (2, 5.5, 4.7, 5.8), (4.4, 3.4, 3.3, 3.6), (5.3, 1.4, 1.4, 1.4)]
SNOUT = [(-2.6, 2, 1.9, 2.8), (0, 2.3, 2.1, 3)]
RINGS = {k: lathe(v, 20) for k, v in (('body', BODY), ('head', HEAD), ('snout', SNOUT))}


class Pose:
    """up: how high he bounces; roll: his body, look, nod, cock: his head (to his right, nose up, tilted), in degrees; feet: (forward,
    height) of his right and left forefoot and hind foot; flop: how far each ear hangs; eye: 'open', 'shut', 'wide'; oink: his mouth
    is open; flow, tail: the curl's sway and how far it is lifted; mud: how far the mud has flown off him, 0 to 1."""

    def __init__(self, up=0.0, roll=0.0, look=0.0, nod=0.0, cock=0.0, feet=((0, 0),) * 4, flop=(.5, .5), eye='open', oink=False, flow=0.0, tail=0.0, mud=0.0, brow=0):
        self.up, self.roll, self.look, self.nod, self.cock, self.feet, self.flop = up, roll, look, nod, cock, feet, flop
        self.eye, self.oink, self.flow, self.tail, self.mud, self.brow = eye, oink, flow, tail, mud, brow
        self.body = Frame((-3.4, 0, 8.6 + up)).turned(roll=roll)
        self.head = Frame((4.2, 0, 12.4 + up)).turned(yaw=look, pitch=-nod, roll=cock)


def idle(i):
    """Where is he? He looks to one side, tilts his head at it, blinks, looks to the other; nothing there either."""
    return Pose(look=(0, -14, -30, -30, 0, 14, 30, 30)[i], cock=(0, 0, -14, -14, 0, 0, 12, 12)[i], nod=(0, 0, 4, 4, 0, 0, 5, 4)[i], up=(0, 0, 0, .6, 0, 0, 0, .6)[i],
                flop=((.5, .5), (.5, .5), (.2, .6), (.3, .5), (.7, .7), (.5, .5), (.6, .2), (.5, .3))[i], eye='shut' if i == 4 else 'open', flow=i / 8,
                tail=(0, .6, 1, .6, 0, -.6, -.6, 0)[i], brow=(0, 0, 1, 1, 0, 0, -1, -1)[i])


def walk(i):
    """A trot on legs far too short for it: two feet at a time, and he bounces."""
    t = TAU * i / 8
    a, b = (2.6 * math.cos(t), 2 * max(0, -math.sin(t))), (-2.6 * math.cos(t), 2 * max(0, math.sin(t)))
    hop = abs(math.sin(t))
    return Pose(up=1.6 * hop - .4, feet=(a, b, b, a), nod=3 * hop, roll=3 * math.sin(t), flop=(.4 + .4 * hop,) * 2, flow=i / 8, tail=1.6 * hop - .8)


def talk(i):
    o = i in (1, 2, 4)
    return Pose(up=.4 * o, nod=12 if o else 2, oink=o, flop=(.3, .3) if o else (.55, .55), flow=i / 6, tail=.8 * o, cock=(0, 4, 4, 0, -4, 0)[i])


def shake(i):
    """He shakes the last of it off him, as a dog does, the mud with it; and stands there."""
    if i > 5:
        return Pose(eye='wide', cock=(-12, -14)[i - 6], look=(-10, -16)[i - 6], flop=((.2, .7), (.3, .6))[i - 6], flow=.2 * i, tail=(1.4, .4)[i - 6], brow=1)
    s = 1 if i % 2 else -1
    big = (.6, 1, 1, 1, .8, .5)[i]
    return Pose(up=.5, roll=-15 * s * big, look=26 * s * big, cock=24 * s * big, nod=-6, flop=(1.1, -.3) if s > 0 else (-.3, 1.1), eye='shut', flow=.5 * i, tail=1.4 * s, mud=.12 + i / 6)


ACTIONS = {'idle': (idle, 8), 'walk': (walk, 8), 'talk': (talk, 6), 'shake': (shake, 8)}
_made = {a: [make(i) for i in range(n)] for a, (make, n) in ACTIONS.items()}


def coat(s, more=0.0):
    return 'abcde'[step(s.light + more, -.16, .24, .62, .97)]


def on(p, part, t, a, lift=0.0):
    up, down, wide = between(HEAD if part == 'head' else BODY, t)
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return getattr(p, part)(-t, (wide + lift) * s, ((up if c >= 0 else down) + lift) * c)


def draw(view, p):
    cv, v = Canvas(W, H, CX, GY), VIEWS[view]
    parts = []

    def key(q):
        return v.near(q[0], q[1]) + DEPTH * q[2]
    for k, (name, f, side) in enumerate((('right foreleg', 1.6, 1), ('left foreleg', 1.6, -1), ('right hind leg', -7.6, 1), ('left hind leg', -7.6, -1))):
        go, high = p.feet[k]
        a, b = p.body(f + 3.4, side * 3, -3.4), (f + go, side * 3.1, .9 + high)
        leg = Part(cv, name)
        far = abs(v.c) > .5 and side * v.c > 0          # (his right is ours as he faces right: v.c > 0)
        near_ = abs(v.c) > .5 and not far
        lay(leg, (seen(v, along(a, b), turned((0, 1.9), (math.dist(a, b), 1.8), n=10), spot(v, b)),
                  lambda s, d=math.dist(a, b), shade=near_: ('st'[s.light > .5] if s.t > d - 1.7 else 'abc'[step(s.light, 0, .5 + .4 * shade)])))
        parts.append((-100 + key(b), leg.tidy(gap=0, passes=1)))
    # the body, with a splash of mud on one side of it
    body = Part(cv, 'body')

    def hide(s):
        if (s.t - 1.6) ** 2 / 5 + (s.a - 74) ** 2 / 420 < 1 or (s.t + 1.6) ** 2 / 2.4 + (s.a - 104) ** 2 / 260 < 1 or (s.t - 4) ** 2 / 3 + (s.a + 96) ** 2 / 340 < 1:
            return 'mnl'[step(s.light, .1, .8)]
        return coat(s)
    lay(body, (seen(v, behind(p.body), RINGS['body'], spot(v, p.body.o)), hide))
    mid = key(p.body.o)
    parts.append((mid, body.tidy(gap=0)))
    if view != 'down':
        parts.append((mid + 20, tail(cv, v, p)))
    # his head
    ahead = v.near(*p.head.f[:2])
    top = mid + 10 if ahead > -.5 else mid - 10
    snap = spot(v, p.head.o)
    head = Part(cv, 'head')
    lay(head, (seen(v, behind(p.head), RINGS['head'], snap), lambda s: 'q' if (abs(s.a) > 74 and abs(s.a) < 108 and -3.4 < s.t < -1.4) else coat(s)))
    parts.append((top, head.tidy(gap=0)))
    if ahead > -.5:
        snout = Part(cv, 'snout')

        def nose(s):
            if s.cap:
                return 'n' if s.p[0] > .9 and s.p[1] > -.6 else 'qr'[s.p[0] > -1.2]
            return 'nl'[s.light > .6] if abs(s.a) < 50 and s.t < -1 else 'qr'[s.light > .35]
        f = p.head.turned((5, 0, -1.2))
        if abs(v.c) < .5:                               # a face so small is placed pixel by pixel
            x, z = v.at(*f(.6, 0, 0))
            snout = Part(cv, 'snout', edge='a')
            snout.stamp(SNOUT_AHEAD, near(x + snap[0]) - 3, near(z + snap[1]) + 2)
            parts.append((top + 2, snout))
        else:
            lay(snout, (seen(v, behind(f), RINGS['snout'], snap), nose))
            parts.append((top + 2, snout.tidy(gap=0)))
        if p.oink:
            m = Part(cv, 'mouth', edge=None, crease=False)
            x, z = v.at(*p.head(4.6, 0, -4.2))
            m.stamp(['kk'] if abs(v.c) > .5 else ['kkk', '.p.'], near(x + snap[0]) - 1, near(z + snap[1]))
            parts.append((top + 3, m))
        parts.append((top + 4, eyes(cv, v, p, snap)))
    for side in (1, -1):
        parts.append((top + (3 if v.near(*(side * q for q in p.head.r[:2])) > -.5 else -1), ear(cv, v, p, side, snap)))
    if 0 < p.mud < 1:                                   # what flies off him
        mud = Part(cv, 'mud', edge=None, crease=False)
        for k in range(7):
            w = math.radians(20 + 24 * k)
            r = 9 + 11 * p.mud + 2 * (k % 3)
            mud.stamp([['n', 'm'][k % 2]] if k % 3 else ['nn', 'mn'], round(r * math.cos(w)), round(9 + r * math.sin(w) * .8 - 9 * p.mud ** 2))
        parts.append((500, mud))
    return [q for _, q in sorted(parts, key=lambda q: q[0]) if q.mask.getbbox()]


SNOUT_AHEAD = ['.wrln.', 'rrrrnn', 'rprrpn', 'rprrpq', '.qqqq.']
EYES = {'open': ['Wk', 'kk', 'kk'], 'wide': ['WWk', 'Wkk', 'kkk'], 'shut': ['kk']}


def eyes(cv, v, p, snap):
    e = Part(cv, 'eyes', edge=None, crease=False)
    for side in (1, -1):
        a = side * (58 if abs(v.c) > .5 else 36)
        q, out = on(p, 'head', -3.1, a), on(p, 'head', -3.1, a, 1)
        if dot(tuple(b - a for a, b in zip(q, out)), (-v.s, v.c, 0)) < .2 and abs(v.c) > .5 or dot(p.head.f, (-v.s, v.c, 0)) < -.4:
            continue
        rows = EYES[p.eye]
        x, z = v.at(*q)
        x, z = near(x + snap[0]) - 1, near(z + snap[1]) + (1 if p.eye != 'shut' else 0)
        e.stamp(rows, x, z)
        if p.brow * side > 0:                           # one brow up: he is puzzled
            e.stamp(['aa'], x, z + 3)
    return e


def ear(cv, v, p, side, snap):
    e = Part(cv, f'{"right" if side > 0 else "left"} ear')
    a, b = on(p, 'head', -.6, side * 16), on(p, 'head', 1, side * 58)
    m = mix(a, b, .5)
    k = p.flop[0 if side > 0 else 1]
    w = math.radians(100 * k - 10)                      # from standing up, over his brow, to hanging
    way = p.head.way(.62 * math.sin(w), side * (.5 + .3 * math.sin(w)), math.cos(w))
    n = math.sqrt(dot(way, way))
    tip = tuple(q + 6.4 * d / n for q, d in zip(m, way))
    belly = tuple(q + 3 * d / n + (.8 if i == 2 else 0) for i, (q, d) in enumerate(zip(m, way)))
    (ax, az), (bx, bz), (tx, tz), (mx, mz) = [(x + snap[0], z + snap[1]) for x, z in (v.at(*q) for q in (a, b, tip, belly))]
    if math.hypot(ax - bx, az - bz) < 3:
        ax, bx = (ax + bx) / 2 - 1.6, (ax + bx) / 2 + 1.6
    dx, dz = tx - (ax + bx) / 2, tz - (az + bz) / 2
    d = math.hypot(dx, dz) or 1
    ox, oz = -dz / d * 1.8, dx / d * 1.8
    if (ax - bx) * ox + (az - bz) * oz < 0:
        ox, oz = -ox, -oz
    e.fill(curve([(ax, az, True), (mx + ox, mz + oz, False), (tx, tz, True), (mx - ox, mz - oz, False), (bx, bz, True)]), 'c')
    e.tone([((x - mx) * .5 + mx, (z - mz) * .5 + mz) for x, z in ((ax, az), (tx, tz), (bx, bz))], 'b')
    return e.tidy(gap=0, passes=1)


# one loop and the stem that it grows on, behind him as he faces right, as he faces left, and seen from behind
LOOP = {'side': ['..ppp...', '.pwrrp..', 'pwrprqp.', 'prp.prp.', 'prrpqqpp', '.pqrqrrq', '..pppppp'],
        'side-left': ['...ppp..', '..pwrrp.', '.pwrprqp', '.prp.prp', 'pprrpqqp', 'qrrqrqp.', 'pppppp..'],
        'up': ['..ppp..', '.pwrrp.', 'pwrprqp', 'prp.prp', 'prrpqqp', '.pqrqp.', '..pqp..', '...p...']}
STEM = {'side': 6, 'side-left': 1, 'up': 3}             # the column of it that sits on his rump


def tail(cv, v, p):
    t = Part(cv, 'tail', edge=None, crease=False)
    name = next(k for k, q in VIEWS.items() if q is v)
    x, z = v.at(*p.body(-7.2, 0, 1.4 if name != 'up' else .4))
    rows = LOOP[name]
    lift = near(p.tail * .8 + .6 * math.sin(TAU * p.flow))
    if lift > 0:                                        # held higher the stem is longer
        rows = rows[:-2] + [rows[-2]] + rows[-2:] if name == 'up' else rows
    t.stamp(rows, near(x) - STEM[name], near(z) + len(rows) - 2 + (lift if name != 'up' else 0))
    return t


def layers(view, p):
    return compose(draw(view, p), DARK)


def ink(view, p):
    return flat(layers(view, p), PAL)


class Figure(project.Figure):
    """Him in one view."""
    size, pal, loose, root, rest = (W, H), PAL, ('mud', 'tail', 'eyes', 'mouth'), 'body', Pose
    actions = {a: (n, 2 if a != 'shake' else 1) for a, (_, n) in ACTIONS.items()}

    def __init__(self, view):
        self.name, self.view = view, VIEWS[view]
        self.sort({id(p): layers(view, p) for ps in _made.values() for p in ps}, {'eyes': 'head', 'snout': 'head', 'mouth': 'head'})

    def poses(self, action):
        return _made[action]

    def canvas(self):
        return Canvas(W, H, CX, GY)

    def ends(self, part, p):
        if part.endswith('leg'):
            k = ['right foreleg', 'left foreleg', 'right hind leg', 'left hind leg'].index(part)
            f, side = (1.6, 1.6, -7.6, -7.6)[k], (1, -1)[k % 2]
            return p.body(f + 3.4, side * 3, -3.4), (f + p.feet[k][0], side * 3.1, .9 + p.feet[k][1])
        if part.endswith('ear'):
            side = 1 if part == 'right ear' else -1
            return on(p, 'head', 0, side * 36), on(p, 'head', 0, side * 36, 6)
        return {'body': (p.body.o, p.body(6, 0, 0)), 'head': (p.head.o, p.head(7, 0, 0)), 'tail': (p.body(-7.4, 0, 1.6), p.body(-12, 0, 4))}.get(
            part, (p.body(0, 0, 6), p.body(0, 0, 14)))


def path_of(view):
    return os.path.join(ROOT, 'handdrawn', 'truffle.pxo' if view == 'side' else f'truffle-{view}.pxo')


if __name__ == '__main__':
    if os.path.exists(path_of('side')) and '--force' not in sys.argv:
        raise SystemExit(f'{path_of("side")} exists: it is the master now (edit it in Pixelorama); pass --force to redo them all')
    for name in VIEWS:
        print('wrote', path_of(name), len(build(Figure(name), path_of(name))), 'frames')
