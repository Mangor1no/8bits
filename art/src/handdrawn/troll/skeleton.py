"""The Avalanche Troll's skeleton: a mountain on two short legs. His back is highest over his shoulders, his head hangs low before it, his arms are longer than his
legs and he walks on their knuckles, as the big apes do. A pose is set once, in his own frame (f forward, r to his right, z up from the ground), and every
view is that same pose turned and projected; all eight are drawn, because his nightcap hangs to his left.
"""
import copy
import math

from handdrawn.sentinel import skeleton
from handdrawn.sentinel.skeleton import clamp, joint, mix, near  # noqa: F401 (the drawing takes them from here)
from lib.plate import Frame, unit

DEPTH = .4                                          # how much of the ground's depth shows up the picture


class View(skeleton.View):
    def at(self, f, r, z, depth=DEPTH):
        return super().at(f, r, z, depth)


HIP, BACK = 17.0, 11.0                              # how high his hips are, and how far up his spine from there it bends
SEAT = -9.0                                         # his hips are behind the middle of what he stands on
THIGH, SHIN, ANKLE = 9.4, 8.4, 3.6
UPPER, LOWER = 20.0, 22.0                           # his arms, to the elbow and to the wrist: columns
SHOULDER = .5, 24.0, 20.0                           # in his chest's frame
NECK = 17.6, 0.0, 22.4                              # the middle of his head, in his chest's frame
BIG = 1.24                                          # how many px his head's own unit has

PARAMS = dict(at=(0.0, 0.0, 0.0), turn=0.0, lean=35.0, tilt=0.0, twist=0.0, nod=6.0, look=0.0, cock=0.0, jaw=0.0, breath=0.0, flow=0.0, late=1.5, flop=0.0, crown=0.0,
              brow=-18.0, squat=0.0, snow=1.0, reach=0.0)
FEET = {1: (-7.0, 13.0, 0.0, 0.0, 18.0), -1: (-7.0, -13.0, 0.0, 0.0, -18.0)}               # (f, r, z, toes up, toes out to his right)
FISTS = {1: (15.0, 27.5, 9.6), -1: (15.0, -27.5, 9.6)}                                     # his wrists, as he stands

# his bulk: (up his spine from his hips; how far it goes out before it, behind it and to each side)
ROWS = [(-10.6, 4, 5, 7), (-9, 9.6, 10, 14.6), (-5, 14.6, 13.6, 19.8), (0, 16.8, 15.2, 22.6), (6, 17.6, 16, 24), (13, 17.2, 16.6, 25), (20, 16.4, 17, 26), (27, 15.2, 17.2, 26.6),
        (34, 13, 16.4, 25), (40, 10, 14, 20.4), (45, 6.8, 10.4, 14), (48.4, 3.4, 5.6, 7), (49.6, .8, 1.2, 1.6)]
ROUND = 40


def smooth(k):
    k = clamp(k, 0, 1)
    return k * k * (3 - 2 * k)


class Pose:
    """at: how far his hips are from where he stands; turn: all of him, turned to his right, in degrees. lean, tilt, twist: his chest on his hips: bowed forward, to his
    right, turned to his right. nod, look, cock: his head: down, to his right, tilted; jaw: how far his mouth is open. rf, lf: his feet (f, r, z, toes up, toes
    out), rh, lh: his wrists (f, r, z), or None: as he stands; rp, lp: how each hand is held: 'fist' (on its knuckles), 'open', 'scoop'. elbow: which way they
    bend, or None. breath: his chest swells. squat: his bulk sinks and spreads. brow: how his brows tilt: below 0 he scowls. flow: where his cap is in its sway, 0 to 1; flop: how far it swings to his right
    (or left, below 0), crown: how far it stands up; late: how many drawings behind him it follows. snow: how much of it lies on him still, 0 to 1. eye: 'glare',
    'lit', 'shut', 'wide', 'sleepy' or 'none'. held: (where, how big, how far it is turned): snow in his hands. smears, bits: what a blow leaves in the air.
    seen: what a view shows otherwise. gone: what isn't there. before: the poses that led here."""

    def __init__(self, rf=None, lf=None, rh=None, lh=None, rp='fist', lp='fist', elbow=None, eye='glare', held=None, smears=(), bits=(), gone=(), seen=None, before=(), **kw):
        self.rf, self.lf, self.rh, self.lh, self.rp, self.lp, self.elbow = rf, lf, rh, lh, rp, lp, elbow
        self.eye, self.held, self.smears, self.bits, self.gone, self.seen, self.before = eye, held, smears, bits, gone, seen or {}, before
        for n, v in PARAMS.items():
            setattr(self, n, kw.pop(n, v))
        if kw:
            raise TypeError(f'no such part: {sorted(kw)}')

    def ground(self):
        return Frame().turned(yaw=self.turn)

    def hips(self):
        f, r, z = self.at
        g = self.ground()
        return Frame(g(f + SEAT, r, HIP + z), g.f, g.r, g.u)

    def chest(self):
        return self.hips().turned((0, 0, BACK), self.twist, self.lean, self.tilt)

    def skull(self):
        """He holds his head level, however he bends."""
        c = self.chest()
        g = self.ground()
        f = Frame(c(NECK[0] + self.reach, NECK[1], NECK[2]), g.f, g.r, g.u).turned(yaw=self.twist * .5 + self.look, pitch=self.nod, roll=self.cock)
        return Frame(f.o, *(tuple(BIG * q for q in w) for w in (f.f, f.r, f.u)))

    def back(self, u, f, r):
        """A place of his bulk: so far up his spine, so far before it and to his right. He bends between his hips and his chest."""
        k = smooth((u + 1) / 16)
        a, b = self.hips(), self.chest()
        return mix(a(f, r, u), b(f, r, u - BACK), k)

    def rib(self, u):
        """How far his bulk goes out there: before, behind, to each side."""
        front, back, side = along(ROWS, u)
        b = self.breath * math.exp(-((u - 22) / 14) ** 2) * 1.5
        s = 1 + .14 * self.squat * smooth((22 - u) / 26)
        return (front + b) * s, (back + b * .6) * s, (side + b) * s

    def on(self, u, a, off=0.0):
        """A place on his bulk: a degrees round it from its front to his right, so far off it."""
        front, back, side = self.rib(u)
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        return self.back(u, ((front if c >= 0 else back) + off) * c, (side + off) * s)

    def drifts(self, u, a):
        """How much thicker the snow lies there: a mountain's ridges, one over each shoulder and one down the middle."""
        x = math.radians(a)
        return 1.5 * math.sin(3 * x + .16 * u + .9) + 1.2 * math.sin(5 * x - .27 * u + 2) + 1.1 * math.sin(.42 * u + 2 * x)

    def bulk(self, off=0.0, n=ROUND, us=None, rough=0.0):
        """His bulk as rings: (degrees round it as cos and sin, how far up) and where each point of them is."""
        rings, placed = [], []
        for u in us or [ROWS[0][0], -9.8, -9, -7, -5, -2.5, 0, 3, 6, 9.5, 13, 16.5, 20, 23.5, 27, 30.5, 34, 37, 40, 42.5, 45, 46.8, 48.4, 49.6]:
            rings.append([(math.cos(math.tau * i / n), math.sin(math.tau * i / n), u) for i in range(n)])
            placed.append([self.on(u, 360 * i / n, max(off * .3, off + rough * self.drifts(u, 360 * i / n))) for i in range(n)])
        return rings, placed

    def clear(self, q, off):
        """That place, or if it lies in his bulk the one just out of it, so far off."""
        c = self.chest()
        d = [a - b for a, b in zip(q, c.o)]
        f, r, u = (sum(a * b for a, b in zip(d, w)) for w in (c.f, c.r, c.u))
        if not -4 < u + BACK < 50:
            return q
        front, back, side = self.rib(u + BACK)
        f0, s0 = (front if f >= 0 else back) + off, side + off
        k = math.hypot(f / f0, r / s0)
        return q if k >= 1 or k < .05 else c(f / k, r / k, u)

    def leg(self, side):
        """hip, knee, ankle, and the foot it stands on."""
        foot = (self.rf if side > 0 else self.lf) or FEET[side]
        g = self.ground()
        a = self.hips()(0, side * 11, -3)
        c = g(foot[0], foot[1], foot[2] + ANKLE)
        return (a, *joint(a, c, THIGH, SHIN, unit(g.way(1, side * .5, .2))), foot)

    def arm(self, side):
        """shoulder, elbow, wrist."""
        g, c = self.ground(), self.chest()
        f, r, u = SHOULDER
        a = c(f, side * r, u)
        w = g(*((self.rh if side > 0 else self.lh) or FISTS[side]))
        hint = self.elbow or (-.7, .75, -.1)
        return (a, *joint(a, w, UPPER, LOWER, unit(g.way(hint[0], side * hint[1], hint[2]))))

    def past(self, n):
        """How he was n drawings ago, between two of them if need be."""
        if not self.before or n <= 0:
            return self
        i = min(int(n), len(self.before) - 1)
        a, b, k = (self if i == 0 else self.before[i - 1]), self.before[i], min(1.0, n - i)
        p = copy.copy(self)
        for name in ('at', 'turn', 'lean', 'tilt', 'twist', 'nod', 'look', 'cock', 'reach', 'flop', 'crown'):
            setattr(p, name, mix(getattr(a, name), getattr(b, name), k))
        return p


def along(rows, t):
    """The row at t of a table [(t, ...)], along a smooth line through its rows."""
    t = clamp(t, rows[0][0], rows[-1][0])
    i = max(k for k in range(len(rows) - 1) if rows[k][0] <= t)
    a, b = rows[i], rows[i + 1]
    k = (t - a[0]) / (b[0] - a[0])

    def slope(j, q):
        lo, hi = rows[max(0, j - 1)], rows[min(len(rows) - 1, j + 1)]
        return (hi[q] - lo[q]) / (hi[0] - lo[0]) * (b[0] - a[0])
    return tuple((2 * k ** 3 - 3 * k * k + 1) * a[q] + (k ** 3 - 2 * k * k + k) * slope(i, q) + (3 * k * k - 2 * k ** 3) * b[q] + (k ** 3 - k * k) * slope(i + 1, q)
                 for q in range(1, len(a)))


YAWS = {'down': -90, 'down-side': -45, 'side': 0, 'up-side': 45, 'up': 90, 'up-side-left': 135, 'side-left': 180, 'down-side-left': 225}


AWAY = {'side': -1, 'side-left': 1}                 # which way he turns his back on us there
OUT = {'up-side': (1,), 'up-side-left': (-1,), 'up': (1, -1)}                       # whose fist would be hidden behind its own arm there


def staged(name, pose):
    """The pose as this view shows it, and those before it, which his nightcap comes after."""
    def eased(p):
        p = copy.copy(p)
        vars(p).update(p.seen.get(name, {}))
        away = AWAY.get(name, 0)
        if p.twist * away > 14:                     # seen from the side he would turn his back on us in his own blow, and hide his face
            p.twist = away * (14 + (p.twist * away - 14) * .3)
        over = (p.twist * .5 + p.look) * away - 3
        if over > 0:
            p.look -= away * over
        if name == 'down-side':                     # (his nightcap would lie straight behind itself, a cone without a tip)
            p.flop += 15
        for side in OUT.get(name, ()):
            q = (p.rh if side > 0 else p.lh) or FISTS[side]
            w = smooth((abs(q[1]) - 18) / 8) * smooth((26 - q[2]) / 10)
            q = (q[0] - 9 * w, q[1] + side * 4 * w, q[2])
            if side > 0:
                p.rh = q
            else:
                p.lh = q
        return p
    out = eased(pose)
    out.before = tuple(eased(p) for p in pose.before)
    return out
