"""The skeleton of the Gloom Colossus: hips, a chest, a black sun where others have a head, two long legs, two long arms with hands. A pose is set once, in its own frame (f forward, r to its right, z up, in pixels), and
every view is that same pose turned and projected. All eight views are drawn, none is mirrored.

It is the long shadow that a man throws in the evening, stood up: half of it is legs, its hands hang below its knees. Millet stretched his Sower the same way, to make a giant of him. It stoops, for all that it looks for
is so far down."""
import copy
import math

from handdrawn.sentinel.skeleton import DEPTH, View, clamp, heading, joint, mix, near  # noqa: F401 (the drawing takes them from here)
from lib.plate import Frame, unit

HIP = 74.0                                          # how high its hips are
THIGH, SHIN, ANKLE = 36.0, 34.0, 5.0
UPPER, LOWER = 33.0, 31.0                           # its arms, to the elbow and to the wrist
SHOULDER = 1.0, 21.0, 36.0                          # in its chest's frame
NECK = 38.0                                         # how high in its chest's frame the neck begins that carries the sun
SUN = 12.4                                          # how big the black sun is, and
OVER = 14.0                                         # how high its middle hangs over the neck
VIEWS = {'down': -90, 'down-side': -45, 'side': 0, 'up-side': 45, 'up': 90, 'up-side-left': 135, 'side-left': 180, 'down-side-left': 225}

PARAMS = dict(tip=0.0, at=(0.0, 0.0, 0.0), turn=0.0, lean=30.0, tilt=0.0, twist=0.0, crane=10.0, look=0.0, lift=0.0, rise=0.0, hang=0.0, flow=0.0, glow=1.0, bead=1.0, sunk=0.0, loose=0.0, light=-1.0, ash=-1.0, awake=0.38,
              spread=1.0)
STANCE = {1: (-9.0, 12.0, 0.0), -1: (10.0, -11.0, 0.0)}                                        # (f, r, z)
FISTS = {1: (27.0, 27.0, -25.0), -1: (31.0, -26.0, -23.0)}                                       # its wrists at rest, in its chest's frame


class Pose:
    """tip: all of it leans over its feet, in degrees, forward or back, as a tower does. at: how far its hips are from where it stands; turn: they turn to its right. lean, tilt, twist: its chest on them: bowed forward, to
    its right, turned to its right. crane: how far ahead of its chest the sun hangs; look: how far to its right. rf, lf: its feet (f, r, z), or None: as it stands. rh, lh: its wrists in its chest's frame (with a fourth number:
    in the frame it stands in), or None: at rest.
    spread: how far its fingers are apart. lift, rise, hang: its chest, the sun and its hands ride with its breath. sunk: so much of it is still in the crowd under it: it is raised from below. loose: how far they have lost
    hold of one another. light: they have turned to light from the top down to that height, ash: and down to that one they are gone (-1: none). awake: how many of those who look out have their eyes wide open. flow: where
    what streams from the sun is in its sway, 0 to 1; glow: how far it streams; bead: how big the bead on its ring is, 0 none. gone: what isn't there. seen: what a view shows otherwise."""

    def __init__(self, rf=None, lf=None, rh=None, lh=None, gone=(), seen=None, before=(), **kw):
        self.rf, self.lf, self.rh, self.lh, self.gone, self.seen, self.before = rf, lf, rh, lh, gone, seen or {}, before
        for n, v in PARAMS.items():
            setattr(self, n, kw.pop(n, v))
        if kw:
            raise TypeError(f'no such part: {sorted(kw)}')

    def root(self):
        return Frame((0, 0, -self.sunk)).turned(pitch=self.tip)

    def hips(self):
        f, r, z = self.at
        return self.root().turned((f, r, HIP + z), yaw=self.turn)

    def chest(self):
        return self.hips().turned((0, 0, 4 + self.lift), self.twist, self.lean, self.tilt)

    def neck(self):
        return self.chest()(self.crane, self.look, NECK)

    def sun(self):
        """The middle of the black sun. It hangs straight over what carries it, however that bends."""
        q, u = self.neck(), self.root().u
        return tuple(p + (OVER + self.rise) * w for p, w in zip(q, u))

    def leg(self, side):
        """hip, knee, ankle"""
        f, r, z = (self.rf if side > 0 else self.lf) or STANCE[side]
        a, root = self.hips()(0, side * 7.0, 0), self.root()
        return (a, *joint(a, root(f, r, z + ANKLE), THIGH, SHIN, root.way(1, side * .15, .05)))

    def arm(self, side):
        """shoulder, elbow, wrist"""
        c = self.chest()
        a = c(SHOULDER[0], side * SHOULDER[1], SHOULDER[2])
        f, r, z, *stands = (self.rh if side > 0 else self.lh) or FISTS[side]
        return (a, *joint(a, (self.root() if stands else c)(f, r, z + self.hang), UPPER, LOWER, self.root().way(-.5, side * .8, -.6)))


def staged(name, pose):
    """The pose as this view shows it."""
    pose = copy.copy(pose)
    vars(pose).update(pose.seen.get(name, {}))
    return pose
