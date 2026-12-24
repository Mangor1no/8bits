"""The Black Knight's skeleton: hips, a chest, a helm, two legs, two arms; the greatsword in his right hand and in his left the black lantern, which he never
puts down. A pose is set once, in his own frame (f forward, r to his right, z up), and every view is that same pose turned and projected. All eight views are drawn,
none is mirrored. However he stands, his left foot is forward.
"""
import copy

from handdrawn.sentinel.skeleton import DEPTH, View, clamp, heading, joint, mix, near  # noqa: F401 (the drawing takes them from here)
from lib.plate import Frame, unit

HIP = 30.0                                          # how high his hips are
THIGH, SHIN, ANKLE = 13.2, 12.8, 4.2
UPPER, LOWER = 12.2, 12.0                           # his arms, to the elbow and to the wrist
SHOULDER = -.8, 14.6, 19.0                          # in his chest's frame
NECK = 2.2, 0.0, 22.4
POMMEL, GUARD, BLADE = 13.6, 7.4, 43.0              # his sword, from the middle of his fist

PARAMS = dict(at=(0.0, 0.0, 0.0), turn=0.0, lean=3.0, tilt=0.0, twist=0.0, nod=7.0, look=0.0, cock=0.0, lift=0, rise=0, hang=0, flow=0.0, wind=0.12, late=2.2, flame=1.0, thrust=0.0, dip=0.0)
STANCE = {1: (-6.4, 8.0, 0.0, 0.0, 38.0), -1: (6.6, -6.4, 0.0, 0.0, -6.0)}                  # (f, r, z, toes up, toes out to his right)
SWORD, LAMP = (11.0, 19.6, -2.0), (12.0, -18.6, 13.0)                                         # his fists at rest, in his chest's frame
RESTS = {'side': dict(twist=14.0, look=-12.0, lh=(20.0, -13.0, 46.0)), 'side-left': dict(twist=-22.0, look=18.0, rh=(20.5, 15.0, 33.0), blade=(16, -36))}      # as he stands, so that the hand behind him is seen, too
VIEWS = {'down': -90, 'down-side': -45, 'side': 0, 'up-side': 45, 'up': 90, 'up-side-left': 135, 'side-left': 180, 'down-side-left': 225}


class Pose:
    """at: how far his hips are from where he stands; turn: they turn to his right, in degrees. lean, tilt, twist: his chest on them: bowed forward, to his right,
    turned to his right. nod, look, cock: his helm: down, to his right, tilted. rf, lf: his feet (f, r, z, toes up, toes out), or None: as he stands. rh, lh: his
    fists, or None: at rest. blade: the way his sword points (to his right, up). swing: the way the lantern is flung from where it would hang (to his right, how far:
    0 plumb, 90 level); flame: how high its flame burns. lift, rise, hang: his chest, his helm and his fists ride up or down with his breath, by whole pixels.
    flow: where his cloak is in its sway, 0 to 1; wind: how far it streams out behind him; late: how many drawings behind him its hem follows. eye: 'lit', 'dim',
    'wide' or 'out'. sweep: the way his blade has just come: [(fist, the way it pointed), ...]; dip: how far a level cut leans towards each view; thrust: how long the
    streak is that a lunge leaves, 0 to 1. bits: snow in the air [(f, r, z, how big)]. seen: what a view shows otherwise. gone: what isn't there. before: the poses
    that led here. rests: he holds sword and lantern as he does when he stands (RESTS)."""

    def __init__(self, rf=None, lf=None, rh=None, lh=None, blade=(52, -34), swing=(0, 0), eye='lit', sweep=(), bits=(), gone=(), seen=None, before=(), rests=False, **kw):
        self.rests = rests
        self.rf, self.lf, self.rh, self.lh, self.blade, self.swing = rf, lf, rh, lh, blade, swing
        self.eye, self.sweep, self.bits, self.gone, self.seen, self.before = eye, sweep, bits, gone, seen or {}, before
        for n, v in PARAMS.items():
            setattr(self, n, kw.pop(n, v))
        if kw:
            raise TypeError(f'no such part: {sorted(kw)}')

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
        a = self.hips()(0, side * 5.4, -1)
        return (a, *joint(a, (foot[0] - .6, foot[1], foot[2] + ANKLE), THIGH, SHIN, unit((1, side * .24, .1))), foot)

    def fist(self, side):
        f, r, z = SWORD if side > 0 else LAMP
        return (self.rh if side > 0 else self.lh) or self.chest()(f, r, z + self.hang)

    def way(self):
        """Which way his sword points."""
        return heading(*self.blade)

    def arm(self, side):
        """shoulder, elbow, wrist."""
        a = self.chest()(SHOULDER[0], side * SHOULDER[1], SHOULDER[2])
        return (a, *joint(a, self.fist(side), UPPER, LOWER, (-.75, side * .6, -.6)))

    def past(self, n, of=lambda p: p.chest()(-6, 0, 16)):
        """Where a place of his was n drawings ago, between two of them if need be."""
        if not self.before or n <= 0:
            return of(self)
        i = min(int(n), len(self.before) - 1)
        a, b = (self if i == 0 else self.before[i - 1]), self.before[i]
        return mix(of(a), of(b), min(1.0, n - i))


AWAY = {'side': -1, 'side-left': 1}                 # which way he turns his back on us there


def staged(name, pose):
    """The pose as this view shows it."""
    pose = copy.copy(pose)
    for n, q in (RESTS.get(name, {}) if pose.rests else {}).items():
        setattr(pose, n, tuple(a + b for a, b in zip(q, (*pose.at[:2], pose.at[2] + pose.lift + pose.hang))) if n in ('rh', 'lh') else q)
    vars(pose).update(pose.seen.get(name, {}))
    away = AWAY.get(name, 0)
    if pose.twist * away > 14:                      # seen from the side he would turn his back on us in his own blow, and hide his visor
        pose.twist = away * (14 + (pose.twist * away - 14) * .3)
    over = (pose.twist + pose.look) * away - 6
    if over > 0:
        pose.look -= away * over
    return pose
