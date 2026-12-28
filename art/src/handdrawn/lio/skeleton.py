"""Lio's skeleton: hips, a chest, a head, two legs, two arms, and what he holds. A pose is set once, in his own frame (f forward, r to his right, z up), in pixels, and every view is that same pose turned and
projected. All eight views are drawn, none is mirrored: his sword is in his right hand, his shield on his left arm, the scarf's end hangs over his left shoulder, wherever one sees him from."""
import copy
import math

from handdrawn.sentinel.skeleton import DEPTH, View, clamp, heading, joint, mix, near  # noqa: F401 (the drawing takes them from here)
from lib.plate import Frame, unit

HIP = 8.8                                           # how high his hips are
THIGH, SHIN, ANKLE = 4.1, 4.1, 1.7
UPPER, LOWER = 4.3, 4.3                             # his arms, to the elbow and to the wrist
SHOULDER = -.2, 4.0, 5.9                            # in his chest's frame
NECK = .5, 0.0, 7.7                                 # where his head sits, in his chest's frame
SKULL = 6.0                                         # the middle of his head, over that
LYING = 6.4                                         # and over the ground, when he lies on it
VIEWS = {'down': -90, 'down-side': -45, 'side': 0, 'up-side': 45, 'up': 90, 'up-side-left': 135, 'side-left': 180, 'down-side-left': 225}

PARAMS = dict(at=(0.0, 0.0, 0.0), turn=0.0, lean=3.0, tilt=0.0, twist=0.0, nod=3.0, look=0.0, cock=0.0, lift=0.0, rise=0.0, hang=0.0, flow=0.0, wind=(0.0, 0.0, 0.0), flap=0.0, lies=0.0, swing=0.0)
STANCE = {1: (-1.5, 3.0, 0.0, 0.0, 24.0), -1: (1.4, -2.9, 0.0, 0.0, -10.0)}                  # (f, r, z, toes up, toes out to his right)
HANDS = {1: (2.4, 6.0, -.6), -1: (2.8, -6.0, .2)}                                             # his fists at rest, in his chest's frame


HOLDS = {'sword': 'plain-sword', 'knight': 'broadsword'}                                      # what he holds, unless a pose says otherwise


class Pose:
    """at: how far his hips are from where he stands; turn: they turn to his right, in degrees. lean, tilt, twist: his chest on them: bowed forward, to his right, turned to his right. nod, look, cock: his head:
    down, to his right, tilted. rf, lf: his feet (f, r, z, toes up, toes out), or None: as he stands. rh, lh: his fists, or None: at rest. way: the way what is in his right hand points (to his right, up); shield:
    the way its face looks (to his right, up), and how far it is turned. lift, rise, hang: his chest, his head and his fists ride with his breath. flow: where his scarf is in its sway, 0 to 1; wind: where it blows
    (ahead, to his right, up); flap: how far his capelet stands out behind him. face: which one he makes. sweep: the way his blade has just come: [(fist, way), ...]. before: the poses that led here, the last one
    first. rests: he stands as he always does. lies: his body lies so far down. seen: what a view shows otherwise; sure: that this is how it holds the sword (order.py leaves it). gone: what isn't there. dropped: what he held lies on the ground: where in the picture its grip is (across, up), how high over that spot, and
    how it is turned there. kit: which weapons he fights with, so how he moves; holds: which one it is (gear.py). swing: how far the lantern swings to his right."""

    def __init__(self, rf=None, lf=None, rh=None, lh=None, way=(24, -38), shield=(-34, 4, 0), face='calm', sweep=(), before=(), rests=False, seen=None, sure=False, gone=(), dropped=None, kit='sword', holds=None, **kw):
        self.rf, self.lf, self.rh, self.lh, self.way, self.shield, self.face, self.sweep, self.before = rf, lf, rh, lh, way, shield, face, sweep, before
        self.rests, self.seen, self.sure, self.gone, self.dropped, self.kit, self.holds = rests, seen or {}, sure, gone, dropped, kit, holds or HOLDS.get(kit)
        for n, v in PARAMS.items():
            setattr(self, n, kw.pop(n, v))
        if kw:
            raise TypeError(f'no such part: {sorted(kw)}')

    def ground(self):
        return Frame().turned(yaw=self.turn)

    def hips(self):
        f, r, z = self.at
        return Frame((f, r, HIP + z)).turned(yaw=self.turn).turned(pitch=self.lies)

    def chest(self):
        return self.hips().turned((0, 0, 1 + self.lift), self.twist, self.lean, self.tilt)

    def head(self):
        """He holds it level, however he bends. Its origin is the middle of his skull. When he lies his chin is on the ground."""
        f, r, z = NECK
        h = self.chest().turned((f, r, z + self.rise), self.look, self.nod - self.lean, self.cock)
        o = h(0, 0, SKULL)
        return Frame((o[0], o[1], LYING + self.rise) if self.lies > 50 else o, h.f, h.r, h.u)

    def leg(self, side):
        """hip, knee, ankle, and the foot it stands on."""
        foot, g = self.rf if side > 0 else self.lf, self.ground()
        if not foot:
            foot = (*g(*STANCE[side][:3]), *STANCE[side][3:])
        elif self.turn:
            foot = (*g(*foot[:3]), *foot[3:])
        a = self.hips()(0, side * 1.9, -.6)
        up = math.radians(foot[3])
        heel = g.way(-.5, 0, 0)
        ankle = foot[0] + heel[0], foot[1] + heel[1], foot[2] + ANKLE + max(0, -math.sin(up)) * 1.6
        return (a, *joint(a, ankle, THIGH, SHIN, unit(self.hips().way(1, side * .25, .1))), foot)

    def fist(self, side):
        q = self.rh if side > 0 else self.lh
        if q is None:
            f, r, z = HANDS[side]
            return self.chest()(f, r, z + self.hang)
        return self.ground()(*q) if self.turn else q

    def arm(self, side):
        """shoulder, elbow, wrist."""
        a = self.chest()(SHOULDER[0], side * SHOULDER[1], SHOULDER[2])
        return (a, *joint(a, self.fist(side), UPPER, LOWER, self.ground().way(-.8, side * .7, -.6)))

    def blade(self):
        """The way what he holds points."""
        return heading(self.way[0] + self.turn, self.way[1])

    def past(self, n, of):
        """Where a place of his was n drawings ago, between two of them if need be."""
        if not self.before or n <= 0:
            return of(self)
        i = min(int(n), len(self.before) - 1)
        a, b = (self if i == 0 else self.before[i - 1]), self.before[i]
        return mix(of(a), of(b), min(1.0, n - i))

    def lag(self, n, of, most):
        """How far behind him a loose place still is."""
        d = tuple(p - q for p, q in zip(self.past(n, of), of(self)))
        far = math.sqrt(sum(v * v for v in d))
        return tuple(v * min(1, most / far) for v in d) if far > .01 else (0.0, 0.0, 0.0)


def staged(name, pose):
    """The pose as this view shows it."""
    pose = copy.copy(pose)
    vars(pose).update(pose.seen.get(name, {}))
    return pose
