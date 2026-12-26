"""The Siren's skeleton. She sits on a black rock in the bay, her tail over its edge and its fin in the water; her hair floats about her as if
she were still under it. A pose is set once, in her own frame (f forward, r to her right, z up from the water; the rock's middle is 0, 0), and
every view is that same pose turned and projected; all eight are drawn, because the white flag is in her left hand.
"""
import copy
import math

from handdrawn.sentinel.skeleton import DEPTH, View, clamp, joint, mix, near  # noqa: F401 (the drawing takes them from here)
from lib.plate import Frame, unit

SEAT = 21.0                                         # how high she sits: the top of the rock
WAIST, CHEST, NECK = 6.5, 13.0, 20.4                # up her back, from her hips
SHOULDER = 6.5, 17.2                                # how far out, how high up her back
UPPER, LOWER = 9.4, 9.2                             # her arms: to the elbow, to the wrist
SKULL = 7.6                                         # from her neck to her head's middle
STAFF = 12.0, 27.0                                  # the flag's staff: so far below her hand, and above it
# her tail, from her hips to the root of its fin, in the frame of her hips: over the edge of the rock, down it, round to her right
TAIL = [(0, 0, .6), (9, .4, 1.6), (16, 1.6, -4.6), (18.6, 5, -13), (15.4, 13, -17.6), (9.4, 21, -15.6)]
FIN = {'down': 148, 'down-side': 160, 'side': 172, 'up-side': 28, 'up': 30, 'up-side-left': 36, 'side-left': 142, 'down-side-left': 150}      # the way its fin points on the picture, degrees
FLAG = (8.6, -13.4, 9.0)                            # where her left hand holds the flag, from her hips
REST = (6.4, 9.6, 3.4)                              # and her right hand lies: on her lap

PARAMS = dict(at=(0.0, 0.0, SEAT), turn=0.0, pitch=0.0, roll=0.0, lean=(1.0, 0.0), lift=0.0, twist=0.0, breath=0, nod=0.0, look=0.0, cock=0.0,
              flow=0.0, late=2.2, float_=1.0, fan=0.0, sway=1.0, spread=1.0, voice=0.0, hugs=0, staff=(0.0, 0.0), droop=0.0, wind=0.0, wave=1.0, wet=0.0, grip=0.0)


class Pose:
    """at: her hips; turn, pitch, roll: her whole body turned to her right, bowed forward (90: she lies on the air, face down), tilted to her right.
    lean: how far her neck goes forward and to her right from above her hips; lift: how much taller she stretches; twist: her shoulders turned
    to her right; breath: her chest and what is above it, up by whole pixels. nod, look, cock: her head down, to her right, tilted.
    rh, lh: her wrists, from her hips, in her own frame; rp, lp: how a hand is held (drawing.HANDS), rw, lw: the way it points on the picture;
    rk, lk: the way its elbow goes.
    tail: its points, from her hips to the root of its fin; fin: the way that points on the picture, {view: degrees}; spread: how wide it is; sway: how
    far its end swings. flow: where hair, fin and cloth are in their sway, 0 to 1. float_: her hair is under water (1) or it hangs, wet (0);
    fan: it stands out all round her; late: how many drawings behind her its tips follow. voice: how brightly her throat glows.
    eye, mouth: her face. flag: False: it isn't in her hand; staff: how far the flag leans forward and to her right, in degrees; hugs: she holds it to her; droop: its cloth hangs down;
    wind: that much wilder it flies; fly: the way it flies on the picture, 1 right, -1 left, None: as the view has it.
    points: the way the flag goes from her hand (f, r, z), whatever `staff` says: so she strikes with it; grip: so far down it she has it; streams: the way its cloth flies then, in her own frame. sweep: where
    she had it before that, [(her hand, the way it pointed)], the oldest first: it leaves a crescent in the air.
    cut: what is under water isn't drawn; (f, r): where she goes through it. drops: [(where, how big)]; splash: (which, where).
    smears: [(a path, its width, its tones)]; gone: what isn't drawn. seen: what a view shows otherwise. before: the poses that led here."""

    def __init__(self, eye='half', mouth='hum', rh=REST, lh=FLAG, rp='rest', lp='fist', rw=None, lw=None, rk=None, lk=None, tail=None, fin=FIN, flag=True, fly=None, cut=None, drops=(),
                 splash=None, smears=(), gone=(), seen=None, before=(), points=None, streams=None, sweep=(), **kw):
        self.eye, self.mouth, self.rh, self.lh, self.rp, self.lp, self.rw, self.lw, self.rk, self.lk = eye, mouth, rh, lh, rp, lp, rw, lw, rk, lk
        self.tail, self.fin, self.flag, self.fly, self.cut, self.drops = tail or TAIL, fin, flag, fly, cut, drops
        self.splash, self.smears, self.gone, self.seen, self.before = splash, smears, gone, seen or {}, before
        self.points, self.streams, self.sweep = points, streams, sweep
        for n, v in PARAMS.items():
            setattr(self, n, kw.pop(n, v))
        if kw:
            raise TypeError(f'no such part: {sorted(kw)}')

    def hips(self):
        return Frame(self.at).turned(yaw=self.turn, pitch=self.pitch, roll=self.roll)

    def middle(self, z):
        """Her back's middle line, so high above her hips: it bends, more the higher it is."""
        k = clamp(z / NECK, 0, 1.4)
        b = k ** 1.4
        return self.lean[0] * b, self.lean[1] * b, z + self.lift * k - .016 * b * (self.lean[0] ** 2 + self.lean[1] ** 2)

    def body(self, f, r, z):
        """Where a place on her body is: so far from its middle, so high above her hips."""
        k = clamp(z / CHEST, 0, 1)
        a = math.radians(self.twist * k)
        f, r = f * math.cos(a) - r * math.sin(a), f * math.sin(a) + r * math.cos(a)
        m = self.middle(z)
        q = self.hips()(m[0] + f, m[1] + r, m[2])
        return q[0], q[1], q[2] + self.breath * (z > WAIST)

    def head(self):
        """The frame of her head, its origin at its middle."""
        base = self.hips().turned(yaw=self.twist)
        up = Frame(self.body(.4, 0, NECK), base.f, base.r, base.u).turned(yaw=self.look, pitch=self.nod, roll=self.cock)
        return Frame(up(1.0, 0, SKULL), up.f, up.r, up.u)

    def past(self, n):
        """How she was n drawings ago, between two of them if need be."""
        if not self.before or n <= 0:
            return self
        i = min(int(n), len(self.before) - 1)
        a, b, k = (self if i == 0 else self.before[i - 1]), self.before[i], min(1.0, n - i)
        p = copy.copy(self)
        for name in ('at', 'turn', 'pitch', 'roll', 'lean', 'lift', 'twist', 'nod', 'look', 'cock'):
            setattr(p, name, mix(getattr(a, name), getattr(b, name), k))
        return p

    def arm(self, side):
        """Her shoulder, elbow and wrist; side: 1 her right, -1 her left."""
        a = self.body(0, side * SHOULDER[0], SHOULDER[1])
        c = self.hips()(*(self.rh if side > 0 else self.lh))
        to = (self.rk if side > 0 else self.lk) or (-.35, side * .5, -1)
        return (a, *joint(a, c, UPPER, LOWER, unit(self.hips().way(*to))))

    def tail_at(self, n=16):
        """The points of her tail's middle, from her hips to the root of its fin: its end swings, late."""
        pts, frame, m = [], self.hips(), len(self.tail) - 1
        for i in range(n + 1):
            u = i / n * m
            j = min(m - 1, int(u))
            p = [self.tail[max(0, min(m, j + k))] for k in (-1, 0, 1, 2)]
            q = _spline(p, u - j)
            t = i / n
            swing = self.sway * 2.4 * max(0, t - .45) / .55 * math.sin(math.tau * (self.flow - .35 * t))
            f, r, z = frame(*q)
            pts.append((f, r + swing * .5, z + swing * .8))
        return pts


def _spline(p, u):
    """Between the second and the third of four points."""
    return tuple(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3) for a, b, c, d in zip(*p))


# where her left hand holds the flag at rest, in the views in which it would stand before her face or be hidden by her
HELD = {'side': (13.4, -9, 9), 'up-side': (15.6, 1.6, 12), 'down-side-left': (0, -18, 9), 'side-left': (11.6, -11, 8), 'up-side-left': (6, -14, 9)}


FLY = {'down': 1, 'down-side': 1, 'side': 1, 'up-side': 1, 'up': -1, 'up-side-left': -1, 'side-left': -1, 'down-side-left': 1}    # the way its cloth flies on the picture
YAWS = {'down': -90, 'down-side': -45, 'side': 0, 'up-side': 45, 'up': 90, 'up-side-left': 135, 'side-left': 180, 'down-side-left': 225}


def staff_of(pose):
    """The flag's staff, its two ends, and the way it points."""
    f = pose.hips()
    way = unit(f.way(*pose.points)) if pose.points else unit(f.way(math.tan(math.radians(pose.staff[0])), math.tan(math.radians(pose.staff[1])), 1))
    w = f(*pose.lh)
    return tuple(p - q * (STAFF[0] - pose.grip) for p, q in zip(w, way)), tuple(p + q * (STAFF[1] + pose.grip) for p, q in zip(w, way)), way


REACH = {'up-side': 13.0}                           # (there her left hand is behind her: it has to come round)


ROOM = {'side': 13.5, 'side-left': 13.5, 'up-side': 14.0}      # how far from her head's middle the staff stands: 11 px where nothing is said


def clear(name, pose):
    """She never holds the flag before her face: on the picture its staff stands beside her head, on the side to which the cloth flies. If it doesn't, her
    hand goes further out, as far as it reaches, and then the staff leans the rest of the way."""
    a, room = math.radians(YAWS[name]), ROOM.get(name, 11.0)
    w = FLY[name] * math.cos(a), FLY[name] * math.sin(a)
    hips, head = pose.hips(), pose.head().o
    f, r, z = pose.lh
    s0, s1 = (math.tan(math.radians(q)) for q in pose.staff)

    def out(q):
        return q[0] * w[0] + q[1] * w[1]
    hand = hips(f, r, z)
    up = max(0, min(26, head[2] - hand[2]))
    lacks = out(head) + room - out(hand) - up * (w[0] * s0 + w[1] * s1)
    if lacks > 0:
        go = min(lacks if name != 'up-side' else lacks + 6, REACH.get(name, 6.0))
        f, r = f + w[0] * go, r + w[1] * go
        far = math.dist((f, r, z), (pose.lean[0] * .8, -SHOULDER[0], SHOULDER[1])) / (UPPER + LOWER - .4)
        if far > 1:                                                             # (as long as her arm is)
            f, r = f / far, -SHOULDER[0] + (r + SHOULDER[0]) / far
        if pose.hugs:                                                           # (both her hands are on it)
            pose.rh = pose.rh[0] + f - pose.lh[0], pose.rh[1] + r - pose.lh[1], pose.rh[2]
        pose.lh = f, r, z
        lacks = out(head) + room - out(hips(f, r, z)) - up * (w[0] * s0 + w[1] * s1)
        if lacks > 0 and up > 5:
            s0, s1 = s0 + w[0] * lacks / up, s1 + w[1] * lacks / up
            pose.staff = tuple(max(-48, min(48, math.degrees(math.atan(q)))) for q in (s0, s1))


SPREAD = {'down-side': (-10, 1, 1), 'up-side-left': (-10, 1, 1), 'side': (-13, -2, -3)}


def staged(name, pose):
    """The pose as this view shows it."""
    pose = copy.copy(pose)
    if pose.lh == FLAG and name in HELD:
        pose.lh = HELD[name]
    vars(pose).update(pose.seen.get(name, {}))
    if pose.rp == 'open' and pose.rh[1] > 9 and name in SPREAD:                 # her open arm is seen from its side, not from its end
        pose.rh = tuple(p + q for p, q in zip(pose.rh, SPREAD[name]))
    if name == 'side' and not pose.pitch and pose.lh[2] > 11 and not pose.points:                   # (her far arm goes by under her chin)
        pose.lh = pose.lh[0], pose.lh[1], 11 + (pose.lh[2] - 11) * .3
    if pose.flag and pose.lp == 'fist' and not pose.pitch and not pose.points and 'staff' not in pose.gone:
        clear(name, pose)
    return pose
