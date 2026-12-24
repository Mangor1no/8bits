"""The Magma Drake's skeleton: a lizard's, low, on four short legs that stand out to its sides, with a big head on a short neck. Over it lies what isn't its own: a mountain of
basalt columns on its back, a club of them at the end of its tail, a crust all over. It wears that until half its strength is gone (coat 1); then it is out of it, slimmer and a
fifth smaller, and only its head and its wings are as big as before (coat 0): those were always its own. A pose is set once, in its own frame (f forward, r to its right, z up from
the ground), and every view is that same pose turned and projected. The mountain isn't alike on both sides, so all eight views are drawn, none is mirrored.
"""
import copy
import math

from handdrawn.sentinel import skeleton
from handdrawn.sentinel.skeleton import clamp, heading, joint, mix, near  # noqa: F401 (the drawing takes them from here)
from lib.pen import curve
from lib.plate import Frame, cross, dot, unit

DEPTH = .5                                          # how much of the ground's depth shows up the picture: it is long and low, and seen from a little higher than one who stands upright
SIZE = {1: 1.0, 0: .8}                              # px for a unit, in its coat and out of it
HIGH = {1: 18.0, 0: 14.4}                           # how high the middle of its body is
HIPS, CHEST = -13.0, 10.0                           # where they are along it
SHOULDER, HIP = (5.0, 11.0, -2.0), (-1.0, 10.5, -1.0)                                          # where its legs begin, in its chest's and its hips' frame
BONES = {1: (12.4, 12.4), -1: (12.8, 12.8)}         # its forelegs, its hind legs
FEET = {(1, 1): (20.0, 21.0, 0.0, 0.0), (1, -1): (20.0, -21.0, 0.0, 0.0), (-1, 1): (-15.0, 23.0, 0.0, 0.0), (-1, -1): (-15.0, -23.0, 0.0, 0.0)}        # (which pair, which side): f, r, z, toes up
ANKLE = 4.0
TAIL = ((-30, 0, 15), (-40, 3, 10), (-48, 11, 7), (-48, 22, 6), (-41, 30, 6))                 # it lies round behind it to its right
NECK = (12.0, 0.0, 5.0)                             # where its neck begins, in its chest's frame,
CRANE = {1: (23.0, 0.0, 15.0), 0: (26.0, 0.0, 17.0)}          # and where its head sits
WING = {1: (8.6, 11.0, 9.6), 0: (3.0, 7.0, 8.4)}    # where its wings begin, in its chest's frame

PARAMS = dict(at=(0.0, 0.0, 0.0), turn=0.0, pitch=0.0, roll=0.0, bend=0.0, arch=0.0, swell=0.0, look=0.0, nod=0.0, cock=0.0, neck=(0.0, 0.0, 0.0), jaw=0.0, heat=1.0, fire=0.0, coat=1, fly=0, flap=44.0,
              fold=0.0, whirr=0, sweep=38.0, tilt=58.0, crack=0.0, flat=0.0, size=0.0)


class Pose:
    """at: how far its middle is from where it stands; turn, pitch, roll: all of its body turned to its right, bowed forward, tilted to its right. bend: its back bends sideways, the
    chest to its right; arch: upward. swell: it breathes in. neck: how far its head is from where it holds it (f, r, z); look, nod, cock: its head to its right, down, tilted. jaw: how
    far its mouth is open, in degrees. feet: {(which pair: 1 fore, -1 hind; side): (f, r, z, toes up)} for those that aren't where they stand, on the ground, or with fly in its body's
    frame. tail: the places it goes through, on the ground, or with fly in its hips' frame. flap: how high its wings are held, in degrees; fold: folded, 0 to 1; whirr: they go too
    fast to be seen; sweep: laid back; tilt: how steep they hang from their arms, like sails. heat: how bright the lava in its cracks is, 0 (black) to 1.5; fire: what glows in its throat; crack: how far its coat has burst. coat: 1 in it,
    0 out of it. flat: it lies on its belly. eye: 'lit', 'mad', 'wide', 'shut', 'dizzy', 'glad', 'out'. smoke, sparks: in the air [(f, r, z, how big)]. swept: what of it went too fast
    to be seen since the drawing before: 'tail'. gone, seen, before: as the Golem's."""

    def __init__(self, feet=None, tail=None, eye='lit', smoke=(), sparks=(), swept=(), gone=(), seen=None, before=(), **kw):
        self.feet, self.tail, self.eye, self.smoke, self.sparks, self.swept, self.gone, self.seen, self.before = feet or {}, tail or TAIL, eye, smoke, sparks, swept, gone, seen or {}, before
        for n, v in PARAMS.items():
            setattr(self, n, kw.pop(n, v))
        if kw:
            raise TypeError(f'no such part: {sorted(kw)}')

    def px(self):
        return self.size or SIZE[self.coat]

    def ground(self):
        return Frame().turned(yaw=self.turn)

    def body(self):
        f, r, z = self.at
        g = self.ground()
        return Frame(g(f, r, HIGH[self.coat] + z), g.f, g.r, g.u).turned(pitch=self.pitch, roll=self.roll)

    def hips(self):
        return self.body().turned((HIPS, -self.bend * .12, 0), yaw=-self.bend * .6, pitch=-self.arch)

    def chest(self):
        return self.body().turned((CHEST, -self.bend * .12, 0), yaw=self.bend, pitch=self.arch)

    def back(self):
        """The middle of it, where the mountain stands."""
        h, c = self.hips(), self.chest()
        o = tuple((a + b) / 2 for a, b in zip(h.o, c.o))
        up = self.body().u
        o = tuple(a + b * self.arch * .16 for a, b in zip(o, up))
        f = unit(tuple(a - b for a, b in zip(c.o, h.o)))
        d = dot(up, f)
        u = unit(tuple(a - d * b for a, b in zip(up, f)))
        return Frame(o, f, cross(u, f), u)

    def head(self):
        """Its neck's end; it holds it level, however its body lies."""
        c, b = self.chest(), self.body()
        at = c(*(p + q for p, q in zip(CRANE[self.coat], self.neck)))
        return Frame(at, c.f, c.r, c.u).turned(yaw=self.look, pitch=self.nod - (self.pitch + self.arch) * (0 if self.fly else 1), roll=self.cock - (0 if self.fly else self.roll))

    def leg(self, pair, side):
        """hip, knee, ankle, and the foot."""
        foot = self.feet.get((pair, side)) or FEET[pair, side]
        b = self.chest() if pair > 0 else self.hips()
        f, r, z = SHOULDER if pair > 0 else HIP
        a = b(f, side * r, z)
        g = self.body() if self.fly else self.ground()
        to = g(foot[0], foot[1], foot[2] + (0 if self.fly else ANKLE))
        way = b.way(-.35 if pair > 0 else .35, side * 1.0, .55)
        return (a, *joint(a, to, *BONES[pair], unit(way)), foot)

    def bits(self, n=4):
        """Its tail's middle line, from inside its rump to its tip."""
        h = self.hips()
        root = [h(-4, 0, 1), h(-13, 0, 0)]
        g = h if self.fly else self.ground()
        pts = [*root, *(g(*q) for q in self.tail)]
        a = curve([(q[0], q[1], False) for q in pts], closed=False, n=n)
        b = curve([(i * 9.0, q[2], False) for i, q in enumerate(pts)], closed=False, n=n)
        return [(p[0], p[1], q[1]) for p, q in zip(a, b)]

    def club(self):
        """The end of its tail: forward goes on along it."""
        line = self.bits()
        a, b = line[-3], line[-1]
        f = unit(tuple(q - p for p, q in zip(a, b)))
        up = (0, 0, 1) if abs(f[2]) < .9 else self.hips().f
        d = dot(up, f)
        u = unit(tuple(p - d * q for p, q in zip(up, f)))
        return Frame(b, f, cross(u, f), u)

    def wing(self, side):
        """The frame of a wing at its root: its body's."""
        f, r, z = WING[self.coat]
        return self.chest().turned((f, side * r, z))

    def past(self, n, of=lambda p: p.body().o):
        """Where a place of its was n drawings ago, between two of them if need be."""
        if not self.before or n <= 0:
            return of(self)
        i = min(int(n), len(self.before) - 1)
        a, b = (self if i == 0 else self.before[i - 1]), self.before[i]
        return mix(of(a), of(b), min(1.0, n - i))


class View(skeleton.View):
    def at(self, f, r, z, depth=DEPTH):
        return super().at(f, r, z, depth)


YAWS = {'down': -90, 'down-side': -45, 'side': 0, 'up-side': 45, 'up': 90, 'up-side-left': 135, 'side-left': 180, 'down-side-left': 225}


def staged(name, pose):
    """The pose as this view shows it."""
    pose = copy.copy(pose)
    vars(pose).update(pose.seen.get(name, {}))
    return pose
