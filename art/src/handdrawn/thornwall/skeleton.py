"""The Thornwall Sentinel's skeleton: a gate that got up. Its legs are the gateposts, its body is a wicker basket, on its forearms it carries the two wings of the gate, and on its shoulders stand the
two halves of the arch, broken off. A pose is set once, in its own frame (f forward, r to its right, z up from the ground), and every view is that same pose turned and projected. It is not alike on
both sides (the rot has climbed its left leg to the knee), so all eight views are drawn, none is mirrored.
"""
import copy
import math

from handdrawn.golem import skeleton
from handdrawn.golem.skeleton import DEPTH, YAWS, View, clamp, joint, mix, near  # noqa: F401 (the drawing takes them from here)
from lib.plate import Frame, along, dot, unit

HIP = 23.0                                          # how high its hips are
THIGH, SHIN, ANKLE = 11.0, 10.4, 4.4
UPPER, LOWER = 17.0, 19.0                           # its arms: to the elbow, to the wrist
SHOULDER = 1.0, 23.0, 27.0                          # in its chest's frame
NECK = 11.4, 0.0, 36.0
NEST = 9.0, 0.0, 17.4                               # the nest, in its chest

PARAMS = dict(at=(0.0, 0.0, 0.0), turn=0.0, lean=9.0, tilt=0.0, twist=0.0, nod=6.0, look=0.0, cock=0.0, rise=0.0, breath=0.0, undone=0.0, glow=1.0, flow=0.0, sway=(0.0, 0.0), spread=.35, rot=1.0, bloom=0.0,
              arch=0.0, shiver=0.0)
STANCE = {1: (-1.0, 13.6, 0.0, 0.0, 16.0), -1: (2.0, -13.6, 0.0, 0.0, -16.0)}                 # its feet (f, r, z, toes up, toes out to its right)
HANDS = {1: (12.0, 32.0, 20.0), -1: (12.0, -32.0, 20.0)}                                      # its hands, as it stands
FACES = 1.0, .62, .06                               # the way the wings of the gate look then: forward, outward, up


class Pose:
    """at: how far its hips are from where it stands; turn: all of it, turned to its right, in degrees. lean, tilt, twist: its chest on its hips: bowed forward, to its right, turned to its right.
    nod, look, cock: its head: down, to its right, tilted; rise: out of its shoulders. rf, lf: its feet (f, r, z, toes up, toes out), rh, lh: its hands (f, r, z), or None: as it stands; elbows:
    the way they bend, faces: the way the wings of the gate look (forward, outward, up), each {side: (…)}. hands: (right, left): 'loose', 'open', 'fist' or 'flat'; ways: the way open fingers point.
    breath: its basket swells; undone: 0 to 1, the weave of its breast has come loose. glow: how bright the nest is in there, 0 to 2. flow: where the loose canes are in their sway, 0 to 1; sway: so far
    they are blown (f, r). spread: how far its fingers are spread. rot: how much of the rot there is, bloom: how far it is in flower, both 0 to 1. arch: how near the halves of the arch have come to
    each other. shiver: the strain it is under. eye: 'lit', 'mad', 'wide', 'shut', 'dizzy', 'soft' or 'out'. swept: what went too fast to be seen since the drawing before: 'right' or 'left' (its
    hands). gone: what isn't there. seen: what a view shows otherwise. before: the poses that led here."""

    def __init__(self, rf=None, lf=None, rh=None, lh=None, elbows=None, faces=None, hands=('loose', 'loose'), ways=(None, None), eye='lit', swept=(), gone=(), seen=None, before=(), **kw):
        self.rf, self.lf, self.rh, self.lh, self.elbows, self.faces, self.hands, self.ways = rf, lf, rh, lh, elbows or {}, faces or {}, hands, ways
        self.eye, self.swept, self.gone, self.seen, self.before = eye, swept, gone, seen or {}, before
        for n, v in PARAMS.items():
            setattr(self, n, kw.pop(n, v))
        if kw:
            raise TypeError(f'no such part: {sorted(kw)}')

    def ground(self):
        return Frame().turned(yaw=self.turn)

    def hips(self):
        f, r, z = self.at
        g = self.ground()
        return Frame(g(f, r, HIP + z), g.f, g.r, g.u).turned(pitch=self.lean * .3, roll=self.tilt * .3)

    def chest(self):
        return self.hips().turned((0, 0, 1.6), self.twist, self.lean * .7, self.tilt * .7)

    def head(self):
        """It holds it level, however it bends."""
        f, r, z = NECK
        return self.chest().turned((f, r, z + self.rise), self.look, self.nod - self.lean * .9, self.cock - self.tilt * .5)

    def leg(self, side):
        """hip, knee, ankle, and the foot it stands on."""
        foot = (self.rf if side > 0 else self.lf) or STANCE[side]
        g = self.ground()
        a = self.hips()(0, side * 10.4, -1)
        return (a, *joint(a, g(foot[0], foot[1], foot[2] + ANKLE), THIGH, SHIN, unit(g.way(1, side * .5, .1))), foot)

    def arm(self, side):
        """shoulder, elbow, wrist."""
        g, c = self.ground(), self.chest()
        f, r, z = SHOULDER
        a = c(f, side * r, z)
        w = g(*((self.rh if side > 0 else self.lh) or HANDS[side]))
        hint = self.elbows.get(side, (-.6, .9, -.1))
        return (a, *joint(a, w, UPPER, LOWER, unit(g.way(hint[0], side * hint[1], hint[2]))))

    def wing(self, side):
        """The frame of a wing of the gate: up goes on along the forearm, forward is the way it looks; its own right is the upper edge of the gate for the right one, the lower for the left."""
        _, el, w = self.arm(side)
        g = self.ground()
        f, r, z = self.faces.get(side, FACES)
        return along(el, w, unit(g.way(f, side * r, z)))

    def past(self, n, of):
        """Where a place of it was n drawings ago, between two of them if need be."""
        if not self.before or n <= 0:
            return of(self)
        i = min(int(n), len(self.before) - 1)
        a, b = (self if i == 0 else self.before[i - 1]), self.before[i]
        return mix(of(a), of(b), min(1.0, n - i))

    def lag(self, n, of, most=8.0):
        """How far behind it a loose place is."""
        d = tuple(p - q for p, q in zip(self.past(n, of), of(self)))
        far = math.sqrt(dot(d, d))
        return tuple(v * min(1, most / far) for v in d) if far > .01 else (0.0, 0.0, 0.0)


OPEN = {'side': 1, 'side-left': -1}                 # from the side it turns to us a little, so that one sees the nest and both its wings


def staged(name, pose):
    """The pose as this view shows it."""
    pose = copy.copy(pose)
    if name in OPEN:
        pose.twist += OPEN[name] * 22.0
        pose.look -= OPEN[name] * 10.0
        n, k = ('rh', 1) if name == 'side' else ('lh', -1)
        if getattr(pose, n) is None:                # and the near arm hangs further back
            f, r, z = HANDS[k]
            setattr(pose, n, (f - 11, r, z))
    vars(pose).update(pose.seen.get(name, {}))
    return pose
