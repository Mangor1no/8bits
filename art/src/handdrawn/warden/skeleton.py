"""The Ice Warden's skeleton: hips, a chest, a head, two legs, two arms; a spear in his right hand, and in his left, against his chest, the message tube. A pose is
set once, in his own frame (f forward, r to his right, z up), and every view is that same pose turned and projected. All eight views are drawn, none is mirrored.

He is frozen: his cloak stands out behind him as it blew when he stopped, and goes with his chest like a board.
"""
import copy

from handdrawn.sentinel.skeleton import DEPTH, View, clamp, heading, joint, mix, near  # noqa: F401 (the drawing takes them from here)
from lib.plate import Frame, unit

HIP = 27.0                                          # how high his hips are
THIGH, SHIN, ANKLE = 11.8, 11.6, 4.2
UPPER, LOWER = 11.8, 11.6                           # his arms, to the elbow and to the wrist
SHOULDER = -.8, 15.4, 18.0                          # in his chest's frame
NECK = 3.2, 0.0, 20.6                               # his head is before his shoulders, as an orc's is
LONG = 98.0                                         # his spear, from its butt to its point

PARAMS = dict(at=(0.0, 0.0, 0.0), turn=0.0, lean=2.0, tilt=0.0, twist=0.0, nod=4.0, look=0.0, cock=0.0, lift=0, rise=0, grip=43.0, up=0.0, glint=0, light=0.0, crack=0, dim=0.0, dip=0.0, thrust=0.0)
STANCE = {1: (.6, 7.0, 0.0, 0.0, 18.0), -1: (.6, -7.0, 0.0, 0.0, -18.0)}                    # at attention: (f, r, z, toes up, toes out to his right)
STANDS = 21.6, 17.0                                 # where the butt of his spear rests
TUBE = 12.6, -5.0, 3.6                              # his left fist, in his chest's frame
VIEWS = {'down': -90, 'down-side': -45, 'side': 0, 'up-side': 45, 'up': 90, 'up-side-left': 135, 'side-left': 180, 'down-side-left': 225}
ASIDE = {'down-side': (4.0, 28.0), 'up-side-left': (4.0, 28.0)}                             # where it stands in the views in which it would stand before his face


class Pose:
    """at: how far his hips are from where he stands; turn: they turn to his right, in degrees. lean, tilt, twist: his chest on them: bowed forward, to his right,
    turned to his right. nod, look, cock: his head: down, to his right, tilted. rf, lf: his feet (f, r, z, toes up, toes out), or None: as he stands. rh: his right
    fist, or None: by his side, on the spear that stands upright; spear: the way it points (to his right, up), or None: straight up; grip: how far from its butt he
    holds it; up: how far it is lifted off the ground as it stands. lh: his left fist, or None: at his chest, with the tube; tube: the way that points. lift, rise: his chest and his head ride up or down, by whole
    pixels. eye: 'lit', 'dim', 'out', 'wide' or 'shut'. jaw: how far his mouth is open, in pixels. glint: how far the light has wandered over his ice. light: how much cold light is in him. crack: how far his
    ice is cracked, 0 to 3. sweep: the way his spear has just come: [(fist, the way it pointed), ...]; dip: how far a level cut leans towards each view; thrust: how
    long the streak is that a thrust leaves, 0 to 1. bits: splinters in the air [(f, r, z, how big)]. seen: what a view shows otherwise. gone: what isn't there. before: the poses that led here."""

    def __init__(self, rf=None, lf=None, rh=None, lh=None, spear=None, tube=(70, 50), eye='lit', jaw=0, sweep=(), bits=(), gone=(), seen=None, before=(), **kw):
        self.rf, self.lf, self.rh, self.lh, self.spear, self.tube = rf, lf, rh, lh, spear, tube
        self.eye, self.jaw, self.sweep, self.bits, self.gone, self.seen, self.before = eye, jaw, sweep, bits, gone, seen or {}, before
        for n, v in PARAMS.items():
            setattr(self, n, kw.pop(n, v))
        if kw:
            raise TypeError(f'no such part: {sorted(kw)}')
        self.stands = STANDS

    def hips(self):
        f, r, z = self.at
        return Frame((f, r, HIP + z)).turned(yaw=self.turn)

    def chest(self):
        return self.hips().turned((0, 0, 3 + self.lift), self.twist, self.lean, self.tilt)

    def head(self):
        """He holds it level, however he bends."""
        f, r, z = NECK
        return self.chest().turned((f, r, z + self.rise), self.look, self.nod - self.lean, self.cock)

    def leg(self, side):
        """hip, knee, ankle, and the foot it stands on."""
        foot = (self.rf if side > 0 else self.lf) or STANCE[side]
        a = self.hips()(0, side * 5.8, -1)
        return (a, *joint(a, (foot[0] - .6, foot[1], foot[2] + ANKLE), THIGH, SHIN, unit((1, side * .2, .1))), foot)

    def fist(self, side):
        if side > 0:
            return self.rh or (self.stands[0], self.stands[1], self.grip + self.up)
        return self.lh or self.chest()(*TUBE)

    def way(self):
        """Which way his spear points."""
        return heading(*self.spear) if self.spear else (0, 0, 1)

    def arm(self, side):
        """shoulder, elbow, wrist."""
        a = self.chest()(SHOULDER[0], side * SHOULDER[1], SHOULDER[2])
        return (a, *joint(a, self.fist(side), UPPER, LOWER, (-.7, side * .7, -.6)))


AWAY = {'side': -1, 'side-left': 1}                 # which way he turns his back on us there


def staged(name, pose):
    """The pose as this view shows it."""
    pose = copy.copy(pose)
    pose.stands = ASIDE.get(name, STANDS)
    vars(pose).update(pose.seen.get(name, {}))
    if pose.rh and name in ASIDE and (pose.spear is None or pose.spear[1] > 70):
        pose.rh = tuple(p + a - b for p, a, b in zip(pose.rh, ASIDE[name], STANDS)) + pose.rh[2:]
    away = AWAY.get(name, 0)
    if pose.twist * away > 12:                      # seen from the side he would turn his back on us in his own blow, and hide his face
        pose.twist = away * (12 + (pose.twist * away - 12) * .3)
    over = (pose.twist + pose.look) * away - 6
    if over > 0:
        pose.look -= away * over
    return pose
