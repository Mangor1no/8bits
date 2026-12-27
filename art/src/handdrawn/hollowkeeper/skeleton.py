"""The Hollow Keeper's skeleton: the Black Knight's (handdrawn/blackknight/skeleton.py), and what he carries now. On his shoulders lies the Night, a slab of it broken into six; his left hand is up at its
edge and never lets go, so he fights with the right one alone, and his lantern hangs from his belt. He goes bowed under it, as a porter does: his hips low, his back sloping, his head pushed forward
under the edge. All eight views are drawn, none is mirrored."""
import copy
import math

from handdrawn.blackknight import skeleton as knight
from handdrawn.blackknight.skeleton import ANKLE, BLADE, DEPTH, GUARD, POMMEL, SHIN, SHOULDER, THIGH, VIEWS, View, clamp, heading, joint, mix, near  # noqa: F401 (the drawing takes them from here)
from lib.plate import Frame, unit

PARAMS = {**knight.PARAMS, 'at': (0.0, 0.0, -4.0), 'lean': 23.0, 'nod': 1.0, 'late': 1.8}
SWORD = 1.0, 21.6, -1.0                             # his right fist at rest, in his chest's frame: he drags the sword
STANCE = {1: (-9.4, 9.6, 0.0, 0.0, 44.0), -1: (8.4, -8.6, 0.0, 0.0, -10.0)}
LOAD = -1.0, 0.0, 26.2                              # where the Night lies on him, in his chest's frame
HOLD = -2.0, -30.6, 4.6                             # and where his left hand has hold of it, in its frame
HOOK = 6.0, -18.4, 9.0                              # the lantern's, at his belt
UPRIGHT, DEEP = (20, -84), 9.0                     # how his sword stands in the ground, and how deep
RESTS = {'side': dict(twist=6.0), 'side-left': dict(twist=-10.0)}                                                  # as he stands, so that the hand behind him is seen, too
# He drags his sword, and its point lies on the ground. From some sides it would point away from us, and be a stump: so each view has its own way for it, and shows it whole; and how far
# ahead of him his hand is then, or his body would hide it
DRAGS = 118
TRAIL = {'down': (98, 0), 'down-side': (128, 0), 'side': (144, 0), 'up-side': (150, 0), 'up': (116, 0), 'up-side-left': (144, 0), 'side-left': (12, 15), 'down-side-left': (44, 7)}


class Pose(knight.Pose):
    """As the Black Knight's, and: load: where the Night is moved to from where it lies (f, r, z), and how it is turned there (pitch, roll, yaw), or None: he doesn't carry it. apart: how far its six
    shards have come away from each other, 0 to 1. bare: his helm is off; face: which one he makes then. halves: his helm in two, on its way down: how far apart they are, how far they have fallen,
    how far each has turned. crack: how much of the line shows along which it breaks, 0 to 1. hung: the lantern hangs from his belt (or he has it in his left hand). both: his right hand is at the
    Night, too. stuck: his sword stands in the ground there (f, r), and nobody holds it. knee: he is down on his right one. trail: he drags his sword (or he isn't using it): TRAIL. into: he
    has put it into the ground; else its point never goes under it. heap: how much earth lies round it there, and how high the clods still fly."""

    def __init__(self, load=(0, 0, 0, 0, 0, 0), apart=0.0, bare=False, face='tired', hung=True, halves=None, crack=0.0, both=False, stuck=None, knee=False, trail=False, into=False, heap=(1.0, 0), **kw):
        kw = {**PARAMS, 'blade': (DRAGS, -33), **kw}
        super().__init__(**kw)
        self.load, self.apart, self.bare, self.face, self.hung, self.halves, self.crack, self.both, self.stuck, self.knee = load, apart, bare, face, hung, halves, crack, both, stuck, knee
        self.trail, self.into, self.heap = trail, into, heap

    def leg(self, side):
        if self.knee and side > 0:
            foot = self.rf
            a = self.hips()(0, 5.4, -1)
            return (a, *joint(a, (foot[0] - .6, foot[1], foot[2] + ANKLE), THIGH, SHIN, unit((.45, .1, -1))), foot)
        if (self.rf if side > 0 else self.lf) is None:
            here = copy.copy(self)
            setattr(here, 'rf' if side > 0 else 'lf', STANCE[side])
            return knight.Pose.leg(here, side)
        return super().leg(side)

    def slab(self):
        """The frame of the Night: it lies all but level, however he is bowed."""
        f, r, z, pitch, roll, yaw = self.load
        c = self.chest()
        at = c(LOAD[0], LOAD[1], LOAD[2])
        flat = Frame().turned(yaw=self.turn + self.twist)
        at = tuple(a + b for a, b in zip(at, flat.way(f, r, z)))
        return Frame(at, flat.f, flat.r, flat.u).turned(yaw=yaw, pitch=.38 * self.lean + pitch, roll=.6 * self.tilt + roll)

    def fist(self, side):
        if side > 0:
            f, r, z = SWORD
            return self.rh or (self.slab()(HOLD[0], -HOLD[1], HOLD[2]) if self.both and self.load else self.chest()(f, r, z + self.hang))
        return self.lh or (self.slab()(*HOLD) if self.load else self.chest()(12, -18.6, 13))

    def way(self):
        """Which way his sword points. Its point lies on the ground, it doesn't sink into it."""
        to, up = self.blade
        if not self.into:
            up = max(up, -math.degrees(math.asin(clamp((self.arm(1)[2][2] - 1.8) / (GUARD + BLADE), 0, 1))))
        return heading(to, up)

    def sword(self):
        """Where its grip is, and which way it points."""
        if self.stuck:
            way = heading(*UPRIGHT)
            return tuple(q - (GUARD + BLADE - DEEP) * w for q, w in zip((*self.stuck, 0), way)), way
        return self.arm(1)[2], self.way()

    def hook(self):
        """Where the lantern hangs from."""
        if self.hung is True:                           # (when he is on his knee it stands on the ground)
            f, r, z = self.hips()(*HOOK)
            return f, r, max(z, 26.2 * math.cos(math.radians(self.swing[1])))
        return self.arm(-1)[2]


AWAY = knight.AWAY


def staged(name, pose):
    """The pose as this view shows it."""
    pose = copy.copy(pose)
    for n, q in (RESTS.get(name, {}) if pose.rests else {}).items():
        setattr(pose, n, tuple(a + b for a, b in zip(q, (*pose.at[:2], pose.at[2] + pose.lift + pose.hang))) if n in ('rh', 'lh') else q)
    if pose.trail:
        to, ahead = TRAIL[name]
        pose.blade = to + pose.blade[0] - DRAGS, pose.blade[1]
        if ahead:
            f, r, z = pose.fist(1)
            pose.rh = f + ahead, r, z
    vars(pose).update(pose.seen.get(name, {}))
    away = AWAY.get(name, 0)
    if pose.twist * away > 14:
        pose.twist = away * (14 + (pose.twist * away - 14) * .3)
    over = (pose.twist + pose.look) * away - 6
    if over > 0:
        pose.look -= away * over
    return pose
