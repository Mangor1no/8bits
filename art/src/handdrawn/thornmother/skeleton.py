"""The Thornmother's skeleton. She is rooted: her gown of roots stands still and looks the same from every side; from the waist
up she bends, turns to Lio and reaches out. A pose is set once, in her own frame (f forward, r to her right, z up), and every
view is that same pose turned and projected, so all eight directions are one creature.
"""
import copy
import math

from handdrawn.hound.skeleton import DEPTH, clamp, near  # noqa: F401 (the views take them from here)

WAIST, NECK, HEAD = 38.0, 66.0, 76.0                # heights of what she bends at, and of her face's middle
SHOULDER = 11.0, 61.0                               # how far out, how high
UPPER, LOWER = 19.0, 20.0                           # her arms: to the elbow, to the wrist
HEART = 17.0, 0.0, 59.4                             # the last light in her, held before her breast; let go of, it lies in it
ASLEEP = 11.0, 0.0, 57.0

PARAMS = dict(lean=(0.0, 0.0), lift=0.0, twist=0.0, nod=0.0, tip=0.0, bristle=0.0, wilt=0.0, splay=(0.2, 0.2), reach=(0.35, 0.35),
              glow=0.5, heart=1.0, sink=0.0, flow=0.0, late=2.6, gape=0.0)


def mix(a, b, k):
    return tuple(p + (q - p) * k for p, q in zip(a, b)) if isinstance(a, tuple) else a + (b - a) * k


class Pose:
    """lean: how far her neck goes forward and to her right, from the waist up; lift: how much taller she stretches; twist: how
    far her shoulders turn to her right, in degrees. nod: her face down (+) or up; tip: her head to her right.
    rh, lh: her wrists, in her own frame, or None: that hand holds the light; splay: how far the fingers of each spread, 0 to 1;
    reach: how far each hand points down (-1) or up (1) from the way of its arm.
    bristle: her thorns stand up and out, 0 to 1; wilt: they hang, 0 to 1, on the ground beyond that. flow: where they are in
    their sway, 0 to 1; late: how many drawings behind her their tips follow. glow, heart: how brightly the sparks burn, and the light at her breast; sink: how much lower she
    holds it. gape: her mouth.
    eye: 'rest' (half shut), 'wide' or 'shut'. whip: the lash that her right hand throws, from the hand to its tip; crack: its tip
    cracks: (its first drawing or its second, where); sweeps: the smears of what goes too fast to be seen: [(the path, its width, its tones: none, and it is
    the whip's tip)]; drops: her tears: [(where, how big)]; every place in her own frame. seen: what a view shows otherwise, by its
    name. before: the poses that led here: her thorns follow them, late."""

    def __init__(self, eye='rest', whip=None, crack=None, sweeps=(), drops=(), rh=None, lh=None, seen=None, before=(), **kw):
        self.eye, self.whip, self.crack, self.sweeps, self.drops = eye, whip, crack, sweeps, drops
        self.rh, self.lh, self.seen, self.before = rh, lh, seen or {}, before
        for n, v in PARAMS.items():
            setattr(self, n, kw.pop(n, v))
        if kw:
            raise TypeError(f'no such part: {sorted(kw)}')

    def body(self, f, r, z):
        """Where a point of the body at rest is now: it bends from the waist, more the higher it is."""
        k = clamp((z - WAIST) / (NECK - WAIST), 0, 1.6)
        if k <= 0:
            return f, r, z
        a = math.radians(self.twist * min(1, k * 1.3))
        f, r = f * math.cos(a) - r * math.sin(a), f * math.sin(a) + r * math.cos(a)
        bend = k ** 1.35
        return f + self.lean[0] * bend, r + self.lean[1] * bend, z + self.lift * k - .012 * bend * (self.lean[0] ** 2 + self.lean[1] ** 2)

    def past(self, n):
        """Her body as it was n drawings ago, between two of them if need be."""
        if not self.before or n <= 0:
            return self
        i = min(int(n), len(self.before) - 1)
        return between(self if i == 0 else self.before[i - 1], self.before[i], min(1.0, n - i))

    def head(self):
        """Her face's middle."""
        f, r, z = self.body(0, 0, NECK)
        return f + 3 + .16 * self.nod, r + .14 * self.tip, z + HEAD - NECK - .09 * max(0, self.nod)

    def light(self):
        """Where the light is."""
        f, r, z = self.body(*(HEART if self.rh is None or self.lh is None else ASLEEP))
        return f, r, z - self.sink

    def hand(self, side):
        f, r, z = self.light()
        return (self.rh if side > 0 else self.lh) or (f + (side > 0), r + 5 * side, z - 8.4)

    def arm(self, side):
        """Her shoulder, elbow and wrist; side: 1 her right, -1 her left."""
        a = self.body(0, side * SHOULDER[0], SHOULDER[1])
        c = self.hand(side)
        d = max(1e-6, math.dist(a, c))
        most = (UPPER + LOWER) * .995
        if d > most:
            c, d = mix(a, c, most / d), most
        d = max(d, abs(UPPER - LOWER) + .01)
        along = (UPPER ** 2 - LOWER ** 2 + d * d) / (2 * d)
        out = math.sqrt(max(0, UPPER ** 2 - along ** 2))
        way = [(q - p) / d for p, q in zip(a, c)]
        hint = [-.3, side * .8, -1.2]                               # her elbows hang down, out to the side
        dot = sum(p * q for p, q in zip(hint, way))
        hint = [p - dot * q for p, q in zip(hint, way)]
        n = math.sqrt(sum(p * p for p in hint)) or 1
        return a, tuple(p + along * q + out * h / n for p, q, h in zip(a, way, hint)), tuple(c)


def staged(name, pose):
    """The pose as this view shows it."""
    if name in pose.seen:
        pose = copy.copy(pose)
        vars(pose).update(pose.seen[name])
    return pose


def between(a, b, k):
    """The pose k of the way from a to b: for the lag only, it is never drawn."""
    return Pose(**{n: mix(getattr(a, n), getattr(b, n), k) for n in PARAMS if n != 'flow'})


class View:
    """yaw: the way she faces, 0 right, -90 at us, 90 away."""

    def __init__(self, yaw):
        self.yaw = yaw
        self.c, self.s = round(math.cos(math.radians(yaw)), 6), round(math.sin(math.radians(yaw)), 6)

    def at(self, f, r, z, depth=DEPTH):
        """Where a point shows: (across, up)."""
        return f * self.c + r * self.s, z + depth * (f * self.s - r * self.c)

    def near(self, f, r):
        """How far towards us it lies."""
        return r * self.c - f * self.s
