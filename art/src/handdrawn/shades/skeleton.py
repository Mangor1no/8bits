"""The skeleton of the shadow folk: hips, a chest, a head, two legs, two arms, and what is in their hands. A pose is set once, in its own frame (f forward, r to its right, z up), in pixels, and every view is that same
pose turned and projected. A Build says how one kind is made: how high its hips are, how broad its shoulders. All eight views are drawn, none is mirrored: what it holds is in its right hand wherever one sees it from."""
import copy
import math

from handdrawn.sentinel.skeleton import DEPTH, View, clamp, heading, joint, mix, near  # noqa: F401 (the drawing takes them from here)
from lib.plate import Frame, cross, dot, unit  # noqa: F401

VIEWS = {'down': -90, 'down-side': -45, 'side': 0, 'up-side': 45, 'up': 90, 'up-side-left': 135, 'side-left': 180, 'down-side-left': 225}
EYES = {name: View(yaw) for name, yaw in VIEWS.items()}
PARAMS = dict(at=(0.0, 0.0, 0.0), turn=0.0, lean=4.0, tilt=0.0, twist=0.0, nod=4.0, look=0.0, cock=0.0, lift=0.0, rise=0.0, hang=0.0, flow=0.0, wind=(0.0, 0.0, 0.0), flap=0.0, lies=0.0, melt=0.0, grow=1.0, glow=0.0)


class Build:
    """How one kind is made, in pixels."""

    def __init__(self, hip=5.4, thigh=2.7, shin=2.6, ankle=.9, wide=1.7, neck=6.0, shoulder=(-.1, 3.1, 4.6), upper=3.0, lower=2.9, skull=4.2, feet=((-1.0, 2.0, 0, 0, 20), (1.1, -2.0, 0, 0, -12)), hands=((1.6, 4.3, .3), (1.8, -4.3, .3))):
        self.hip, self.thigh, self.shin, self.ankle, self.wide, self.neck, self.shoulder, self.upper, self.lower, self.skull, self.feet, self.hands = hip, thigh, shin, ankle, wide, neck, shoulder, upper, lower, skull, feet, hands


class Pose:
    """at: how far its hips are from where it stands; turn: they turn to its right, in degrees. lean, tilt, twist: its chest on them: bowed forward, to its right, turned to its right. nod, look, cock: its head: down, to
    its right, tilted. rf, lf: its feet (f, r, z, toes up, toes out), or None: as it stands. rh, lh: its fists, or None: at rest. way: the way what is in its right hand points (to its right, up); off: the same of what is in
    its left one (or the way its shield looks). lift, rise, hang: its chest, its head and its fists ride with its breath. flow: where its hem and its smoke are in their sway, 0 to 1; wind: where they blow (ahead, to its right, up);
    flap: how far a cape stands out behind it. eyes: which ones it makes. before: the poses that led here, the last one first. lies: its body lies so far down, in degrees. melt: so much of it is gone into smoke, 0 to 1.
    seen: what a view shows otherwise. gone: what isn't there. loose: what has come off it, and lies or flies somewhere (drawing.fallen). more: what only its own kind knows."""

    def __init__(self, rf=None, lf=None, rh=None, lh=None, way=(24, -38), off=(-34, 4), eyes='open', before=(), seen=None, gone=(), loose=None, elbow=None, **kw):
        self.rf, self.lf, self.rh, self.lh, self.way, self.off, self.eyes, self.before, self.seen, self.gone, self.loose, self.elbow = rf, lf, rh, lh, way, off, eyes, before, seen or {}, gone, loose or {}, elbow
        for n, v in PARAMS.items():
            setattr(self, n, kw.pop(n, v))
        self.more = kw
        self.build, self.yaw = None, 0.0

    def __getattr__(self, name):                    # (what only its own kind knows: 0 where nothing is said)
        if name.startswith('__') or name == 'more':
            raise AttributeError(name)
        return self.more.get(name, 0.0)

    def ground(self):
        return Frame().turned(yaw=self.turn)

    def hips(self):
        f, r, z = self.at
        return Frame((f, r, self.build.hip + z)).turned(yaw=self.turn).turned(pitch=self.lies)

    def chest(self):
        return self.hips().turned((0, 0, 1 + self.lift), self.twist, self.lean, self.tilt)

    def head(self):
        """It holds it level, however it bends. Its origin is the middle of its skull."""
        h = self.chest().turned((.4, 0, self.build.neck + self.rise), self.look, self.nod - self.lean, self.cock)
        o = h(0, 0, self.build.skull)
        return Frame(o, h.f, h.r, h.u)

    def leg(self, side):
        """hip, knee, ankle, and the foot it stands on."""
        b, g = self.build, self.ground()
        foot, still = (self.rf if side > 0 else self.lf), b.feet[side < 0]
        if not foot:
            foot = (*g(*still[:3]), *still[3:])
        elif self.turn:
            foot = (*g(*foot[:3]), *foot[3:])
        a = self.hips()(0, side * b.wide, -.4)
        up = math.radians(foot[3])
        heel = g.way(-.3, 0, 0)
        ankle = foot[0] + heel[0], foot[1] + heel[1], foot[2] + b.ankle + max(0, -math.sin(up)) * 1.0
        return (a, *joint(a, ankle, b.thigh, b.shin, unit(self.hips().way(1, side * .25, .1))), foot)

    def fist(self, side):
        q = self.rh if side > 0 else self.lh
        if q is None:
            f, r, z = self.build.hands[side < 0]
            return self.chest()(f, r, z + self.hang)
        return self.ground()(*q) if self.turn else q

    def shoulder(self, side):
        f, r, z = self.build.shoulder
        return self.chest()(f, side * r, z)

    def arm(self, side):
        """shoulder, elbow, wrist."""
        a, hint = self.shoulder(side), self.elbow if side > 0 and self.elbow else (-.8, side * .7, -.6)
        return (a, *joint(a, self.fist(side), self.build.upper, self.build.lower, self.ground().way(*hint)))

    def palm(self, side=1):
        """The middle of a fist: what it holds goes through it."""
        _, el, w = self.arm(side)
        return tuple(b + .8 * v for b, v in zip(w, unit(tuple(b - a for a, b in zip(el, w)))))

    def points(self, side=1):
        """The way what it holds points."""
        az, el = self.way if side > 0 else self.off
        return heading(az + self.turn, el)

    def past(self, n, of):
        """Where a place of its was n drawings ago, between two of them if need be."""
        if not self.before or n <= 0:
            return of(self)
        i = min(int(n), len(self.before) - 1)
        a, b = (self if i == 0 else self.before[i - 1]), self.before[i]
        return mix(of(a), of(b), min(1.0, n - i))

    def lag(self, n, of, most):
        """How far behind it a loose place still is."""
        d = tuple(p - q for p, q in zip(self.past(n, of), of(self)))
        far = math.sqrt(sum(v * v for v in d))
        return tuple(v * min(1, most / far) for v in d) if far > .01 else (0.0, 0.0, 0.0)


def staged(name, pose):
    """The pose as this view shows it."""
    pose = copy.copy(pose)
    vars(pose).update(pose.seen.get(name, {}))
    pose.yaw = VIEWS[name]
    return pose
