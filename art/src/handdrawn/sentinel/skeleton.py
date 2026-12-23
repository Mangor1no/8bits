"""The Shade Sentinel's skeleton: hips, a chest, a helm, two legs, two arms, a sword and a shield. A pose is set once, in his own
frame (f forward, r to his right, z up), and every view is that same pose turned and projected. He is not alike on both sides (the
sword is in his right hand, the shield on his left arm), so all eight views are drawn, none is mirrored.
"""
import copy
import math

from handdrawn.hound.skeleton import DEPTH, clamp, near  # noqa: F401 (the drawing takes them from here)
from handdrawn.thornmother.skeleton import View, mix  # noqa: F401
from lib.plate import Frame, dot, unit

HIP = 25.0                                          # how high his hips are
THIGH, SHIN = 11.0, 10.6
ANKLE = 4.0
UPPER, LOWER = 10.0, 9.6                            # his arms: to the elbow, to the wrist
SHOULDER = -.5, 14.0, 16.8                          # in his chest's frame
NECK = 1.6, 0.0, 21.0

PARAMS = dict(at=(0.0, 0.0, 0.0), turn=0.0, lean=8.0, tilt=0.0, twist=0.0, nod=6.0, look=0.0, cock=0.0, flow=0.0, burst=0.0, lift=0, rise=0,
              shrug=0, hang=0, out=0.0, late=2.4, smoke=1.0)
STANCE = {1: (-4.4, 8.8, 0.0, 0.0, 20.0), -1: (5.0, -8.0, 0.0, 0.0, -12.0)}       # (f, r, z, toes up, toes out to his right)


def joint(a, c, l1, l2, hint):
    """The elbow or knee between a and c, bent towards `hint`; c comes nearer if it is out of reach. -> joint, end"""
    d = max(1e-6, math.dist(a, c))
    most = (l1 + l2) * .998
    if d > most:
        c, d = mix(tuple(a), tuple(c), most / d), most
    d = max(d, abs(l1 - l2) + .01)
    k = (l1 ** 2 - l2 ** 2 + d * d) / (2 * d)
    out = math.sqrt(max(0, l1 ** 2 - k ** 2))
    way = unit(tuple(q - p for p, q in zip(a, c)))
    n = unit(tuple(h - dot(hint, way) * w for h, w in zip(hint, way)))
    return tuple(p + k * w + out * h for p, w, h in zip(a, way, n)), tuple(c)


def heading(az, el):
    """The way that points az degrees to his right and el degrees up."""
    a, e = math.radians(az), math.radians(el)
    return math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)


class Pose:
    """at: how far his hips are from where he stands; turn: they turn to his right, in degrees. lean, tilt, twist: his chest on
    them: bowed forward, to his right, turned to his right. nod, look, cock: his helm: down, to his right, tilted. rf, lf: his feet
    (f, r, z, toes up, toes out), or None: as he stands. rh, lh: his fists, or None: at rest. blade: the way his sword points (to
    his right, up); shield: the way its face looks, how far it leans back, how far it is turned in its own plane.
    Nothing but shadow holds his plates, so they ride on it, each in its own time, by whole pixels: lift: his chest off his hips;
    rise: his helm off his neck; shrug: the plates on his shoulders; hang: his fists with all they hold. out: how much further out
    than usual his sword hand is at rest. apart: what has come off
    him: {piece: (where, yaw, pitch, roll)}, the sword {'sword': (where its grip is, the way it points)}; gone: what isn't there.
    sweep: the way his blade has just come: [(fist, the way it pointed), ...]. flow: where his smoke is in its sway, 0 to 1; burst:
    how much of it breaks out of him, smoke: how much there is; late: how many drawings behind him its tips follow. eye: 'rest',
    'lit' or 'out'. seen: what a view shows otherwise. before: the poses that led here."""

    def __init__(self, rf=None, lf=None, rh=None, lh=None, blade=(135, 58), shield=(-46, 4, 0), eye='rest', sweep=(), apart=None, gone=(), seen=None, before=(), **kw):
        self.rf, self.lf, self.rh, self.lh = rf, lf, rh, lh
        self.blade, self.shield, self.eye, self.sweep, self.apart, self.gone = blade, shield, eye, sweep, apart or {}, gone
        self.seen, self.before = seen or {}, before
        for n, v in PARAMS.items():
            setattr(self, n, kw.pop(n, v))
        if kw:
            raise TypeError(f'no such part: {sorted(kw)}')

    def hips(self):
        f, r, z = self.at
        return Frame((f, r, HIP + z)).turned(yaw=self.turn)

    def chest(self):
        return self.hips().turned((0, 0, 3 + self.lift), self.twist, self.lean, self.tilt)

    def helm(self):
        """He holds it level, however he bends."""
        f, r, z = NECK
        return self.off('helm') or self.chest().turned((f, r, z + self.rise), self.look, self.nod - self.lean, self.cock)

    def off(self, piece):
        """Where a piece is that has come off him, or None."""
        if piece in self.apart:
            at, yaw, pitch, roll = self.apart[piece]
            return Frame(at).turned(yaw=yaw, pitch=pitch, roll=roll)
        return None

    def leg(self, side):
        """hip, knee, ankle, and the foot it stands on."""
        foot = (self.rf if side > 0 else self.lf) or STANCE[side]
        a = self.hips()(0, side * 6.2, -1)
        up = math.radians(foot[3])
        c = foot[0] - 2.4 * math.cos(up) + 2.4, foot[1], foot[2] + ANKLE
        knee, ankle = joint(a, c, THIGH, SHIN, unit((1, side * .34, .1)))
        return a, knee, ankle, foot

    def fist(self, side):
        chest = self.chest()
        return (self.rh if side > 0 else self.lh) or (chest(9, 15.4 + self.out, 2.4 + self.hang) if side > 0 else chest(6, -15.6, .4 + self.hang))

    def arm(self, side):
        """shoulder, elbow, wrist."""
        a = self.chest()(SHOULDER[0], side * SHOULDER[1], SHOULDER[2])
        return (a, *joint(a, self.fist(side), UPPER, LOWER, (-.75, side * .55, -.7)))

    def past(self, n):
        """Where he was n drawings ago, between two of them if need be: (his neck)."""
        if not self.before or n <= 0:
            return self.chest()(*NECK)
        i = min(int(n), len(self.before) - 1)
        a, b = (self if i == 0 else self.before[i - 1]), self.before[i]
        return mix(a.chest()(*NECK), b.chest()(*NECK), min(1.0, n - i))


def staged(name, pose):
    """The pose as this view shows it."""
    if name in pose.seen:
        pose = copy.copy(pose)
        vars(pose).update(pose.seen[name])
    return pose
