"""The Cinder Golem's skeleton: a stove on two short legs. Its belly is the furnace, over it lies a yoke as broad as a door with a dome on each end, and between the domes
sits a small helmet, sunk in to the ears; a chimney stands behind its left shoulder. Its right forearm ends in the head of a sledgehammer, its left in a hand of three
fingers and a thumb. A pose is set once, in its own frame (f forward, r to its right, z up from the ground), and every view is that same pose turned and projected. It is not
alike on both sides, so all eight views are drawn, none is mirrored.
"""
import copy
import math

from handdrawn.sentinel import skeleton
from handdrawn.sentinel.skeleton import clamp, heading, joint, mix, near  # noqa: F401 (the drawing takes them from here)
from lib.plate import Frame, cross, dot, unit

DEPTH = .4                                          # how much of the ground's depth shows up the picture
HIP = 19.0                                          # how high its hips are
THIGH, SHIN, ANKLE = 9.4, 8.6, 4.6
UPPER, LOWER = 15.0, 21.0                           # its arms: to the elbow, and to the middle of its hammer, or of its hand
SHOULDER = .5, 25.0, 33.0                           # in its chest's frame
NECK = 8.4, 0.0, 36.0
STACK = (-12.0, -10.0, 35.0), (-16.0, -13.0, 59.0)                                             # its chimney: from there, to there
MOUTH = 17.6, 0.0, 11.4                             # the middle of the grate in its belly

PARAMS = dict(at=(0.0, 0.0, 0.0), turn=0.0, lean=5.0, tilt=0.0, twist=0.0, nod=6.0, look=0.0, cock=0.0, rise=0.0, breath=0.0, heat=1.0, fire=1.0, door=0.0, jaw=0.0, grip=.45, roll=0.0,
              palm=55.0, squash=0.0)
STANCE = {1: (-3.0, 12.0, 0.0, 0.0, 16.0), -1: (4.0, -12.0, 0.0, 0.0, -14.0)}                # its feet (f, r, z, toes up, toes out to its right)
HANDS = {1: (6.0, 34.0, 15.6), -1: (9.0, -33.0, 20.0)}                                       # its hammer and its hand, as it stands


class Pose:
    """at: how far its hips are from where it stands; turn: all of it, turned to its right, in degrees. lean, tilt, twist: its chest on its hips: bowed forward, to its right,
    turned to its right. nod, look, cock: its helmet: down, to its right, tilted; rise: out of its yoke (or, below 0, down into it). rf, lf: its feet (f, r, z, toes up, toes
    out), rh, lh: its hammer and its hand (f, r, z), or None: as it stands; elbows: the way they bend, or None. roll: its hammer turned round its forearm, palm: its hand, in
    degrees; grip: how far that is closed, 0 to 1. held: what it has in its hands: ('sword', the way it points: to
    its right, up) or ('anvil', f, r, z, bowed). strikes: the way its hammer's face looks (to its right, up), or None: as its forearm has it. heat: how bright its joints glow, fire: its belly,
    0 to 2; door: how far the grate stands open, jaw: how far its beard hangs open, 0 to 1. breath: its belly swells; squash: it is pressed down. eye: 'lit', 'mad', 'wide', 'shut',
    'dizzy', 'soft', 'glad' or 'out'. smoke, sparks: what is in the air [(f, r, z, how big)]; plume: what comes out of its chimney [(how far
    up it is, 0 to 1, how big)]. swept: what of it went too fast to be seen since the drawing before: 'hammer' or 'hand'.
    seen: what a view shows otherwise. gone: what isn't there. before: the poses that led here. rests: it stands as it does at
    rest (OPEN)."""

    def __init__(self, rf=None, lf=None, rh=None, lh=None, elbows=None, held=(), strikes=None, eye='lit', smoke=(), plume=(), sparks=(), swept=(), gone=(), seen=None, before=(), rests=False, **kw):
        self.rests = rests
        self.rf, self.lf, self.rh, self.lh, self.elbows, self.held, self.strikes, self.eye = rf, lf, rh, lh, elbows, held, strikes, eye
        self.smoke, self.plume, self.sparks, self.swept, self.gone, self.seen, self.before = smoke, plume, sparks, swept, gone, seen or {}, before
        for n, v in PARAMS.items():
            setattr(self, n, kw.pop(n, v))
        if kw:
            raise TypeError(f'no such part: {sorted(kw)}')

    def ground(self):
        return Frame().turned(yaw=self.turn)

    def hips(self):
        f, r, z = self.at
        g = self.ground()
        return Frame(g(f, r, HIP + z), g.f, g.r, g.u)

    def chest(self):
        return self.hips().turned((0, 0, 2), self.twist, self.lean, self.tilt)

    def helm(self):
        """It holds it level, however it bends."""
        f, r, z = NECK
        return self.chest().turned((f - clamp(-self.rise - 4, 0, 6), r, z + self.rise), self.look, self.nod - self.lean, self.cock)

    def leg(self, side):
        """hip, knee, ankle, and the foot it stands on."""
        foot = (self.rf if side > 0 else self.lf) or STANCE[side]
        g = self.ground()
        a = self.hips()(0, side * 9.4, -2)
        return (a, *joint(a, g(foot[0], foot[1], foot[2] + ANKLE), THIGH, SHIN, unit(g.way(1, side * .3, .1))), foot)

    def arm(self, side):
        """shoulder, elbow, and the middle of its hammer, or of its hand."""
        g, c = self.ground(), self.chest()
        f, r, z = SHOULDER
        a = c(f, side * r, z)
        w = g(*((self.rh if side > 0 else self.lh) or HANDS[side]))
        hint = (self.elbows or {}).get(side, (-.5, .8, .1))
        return (a, *joint(a, w, UPPER, LOWER, unit(g.way(hint[0], side * hint[1], hint[2]))))

    def tool(self, side):
        """The frame of its hammer (up: the way it strikes), or of its hand (up: the way its palm looks); forward goes on along its forearm."""
        _, el, w = self.arm(side)
        g = self.ground()
        way = unit(tuple(q - p for p, q in zip(el, w)))
        out = g.r
        d = dot(out, way)
        if abs(d) > .94:                            # (stretched out sideways)
            out, d = g.f, dot(g.f, way)
        r = unit(tuple(p - d * q for p, q in zip(out, way)))
        u = cross(r, way) if side > 0 else tuple(-side * q for q in r)
        if side > 0 and self.strikes:               # it is held square to what it strikes
            u = g.way(*heading(*self.strikes))
            d = dot(way, u)
            way = unit(tuple(p - d * q for p, q in zip(way, u))) if abs(d) < .97 else g.f
        r = cross(u, way)
        return Frame(w, way, r, u).turned(roll=self.roll if side > 0 else self.palm)

    def way(self, what, off=0.0):
        """The arc that its hammer or its hand went along since the drawing before, or a line so far outside of it."""
        side = 1 if what == 'hammer' else -1
        a, b, c = self.before[0].arm(side)[2], self.arm(side)[2], self.arm(side)[0]
        u, v = tuple(p - q for p, q in zip(a, c)), tuple(p - q for p, q in zip(b, c))
        ru, rv = math.dist(a, c), math.dist(b, c)
        out = []
        for i in range(9):
            k = i / 8
            w = unit(tuple(p / ru * (1 - k) + q / rv * k for p, q in zip(u, v)))
            r = mix(ru, rv, k) + off
            out.append(tuple(o + r * x for o, x in zip(c, w)))
        return out


class View(skeleton.View):
    def at(self, f, r, z, depth=DEPTH):
        return super().at(f, r, z, depth)


YAWS = {'down': -90, 'down-side': -45, 'side': 0, 'up-side': 45, 'up': 90, 'up-side-left': 135, 'side-left': 180, 'down-side-left': 225}


OPEN = {'side': 1, 'side-left': -1}                 # from the side it turns to us a little, so that one sees its fire, and both its arms: more as it stands than as it strikes


def staged(name, pose):
    """The pose as this view shows it."""
    pose = copy.copy(pose)
    if name in OPEN:
        by = OPEN[name] * (26.0 if pose.rests else 15.0)
        if pose.rests:                              # (its arms go with its chest)
            for side, n in ((1, 'rh'), (-1, 'lh')):
                if getattr(pose, n) is None:
                    f, r, z = HANDS[side]
                    a = math.radians(by * .7)
                    setattr(pose, n, (f * math.cos(a) - r * math.sin(a), r * math.cos(a) + f * math.sin(a), z))
        pose.twist += by
        pose.look -= by * .55
    vars(pose).update(pose.seen.get(name, {}))
    return pose
