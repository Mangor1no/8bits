"""Aldric's skeleton in the last chapter: the Hollow Keeper's (handdrawn/hollowkeeper/skeleton.py), and he stands upright again: the Night is off his back, and has become a black sun behind his head. The
lantern is in his left hand, the great sword in his right. All eight views are drawn, none is mirrored."""
import copy
import math

from handdrawn.blackknight import skeleton as knight
from handdrawn.hollowkeeper import skeleton as keeper
from handdrawn.hollowkeeper.skeleton import ANKLE, BLADE, DEPTH, GUARD, POMMEL, SHIN, SHOULDER, THIGH, VIEWS, View, clamp, heading, joint, mix, near  # noqa: F401 (the drawing takes them from here)
from lib.plate import Frame

PARAMS = {**knight.PARAMS, 'lean': 3.0, 'nod': 1.0, 'late': 2.4, 'wind': .1}
STANCE = {1: (-7.0, 8.4, 0.0, 0.0, 40.0), -1: (6.8, -7.0, 0.0, 0.0, -10.0)}
SWORD, LAMP = (5.0, 22.4, -4.6), (9.0, -22.4, -.4)                                             # his fists at rest, in his chest's frame: the sword's point at the ground beside him, the lantern hangs low
CARRIED = 74, -46                                                                              # the way his sword points then
# as he stands, so that from every side one sees what he holds
RESTS = {'down': dict(blade=(98, -40)), 'up': dict(blade=(104, -40)), 'side': dict(twist=12.0, look=-9.0, lh=(17.5, -15.0, 38.0), blade=(140, -44)), 'side-left': dict(twist=-18.0, look=13.0, rh=(17.0, 17.0, 31.0), blade=(10, -42)),
         'up-side': dict(blade=(128, -42)), 'up-side-left': dict(blade=(66, -44)), 'down-side': dict(blade=(116, -42)), 'down-side-left': dict(blade=(48, -42))}


class Pose(keeper.Pose):
    """As the Hollow Keeper's, and: old: his armour has broken open, and one sees who is in it. halo: how much of the black sun stands behind his head, 0 to 1; flare: how far its light streams. gold: the
    light in him is gold. loose: how wild his hair is. chain: his left fist holds a chain and not the lantern: (to his right, up), the way it goes off. open: his left hand is empty and open."""

    def __init__(self, old=False, halo=1.0, flare=1.0, gold=False, loose=0.0, chain=None, **kw):
        kw = {**PARAMS, 'load': None, 'bare': True, 'hung': 'left', 'blade': CARRIED, **kw}
        super().__init__(**kw)
        self.old, self.halo, self.flare, self.gold, self.loose, self.chain = old, 0 if old else halo, flare, gold, loose, chain

    def leg(self, side):
        if self.knee and side > 0:
            return super().leg(side)
        if (self.rf if side > 0 else self.lf) is None:
            here = copy.copy(self)
            setattr(here, 'rf' if side > 0 else 'lf', STANCE[side])
            return knight.Pose.leg(here, side)
        return knight.Pose.leg(self, side)

    def fist(self, side):
        f, r, z = SWORD if side > 0 else LAMP
        return (self.rh if side > 0 else self.lh) or self.chest()(f, r, z + self.hang)

    def halo_at(self):
        """The middle of the black sun: behind his head, and it comes after him a little late."""
        f = self.head()
        return Frame(f(-5.4, 0, 9.6), f.f, f.r, f.u)


AWAY = knight.AWAY


def staged(name, pose):
    """The pose as this view shows it."""
    pose = copy.copy(pose)
    for n, q in (RESTS.get(name, {}) if pose.rests else {}).items():
        setattr(pose, n, tuple(a + b for a, b in zip(q, (*pose.at[:2], pose.at[2] + pose.lift + pose.hang))) if n in ('rh', 'lh') else q)
    vars(pose).update(pose.seen.get(name, {}))
    away = AWAY.get(name, 0)
    if pose.twist * away > 14:                      # seen from the side he would turn his back on us in his own blow, and hide his face
        pose.twist = away * (14 + (pose.twist * away - 14) * .3)
    over = (pose.twist + pose.look) * away - 6
    if over > 0:
        pose.look -= away * over
    return pose


def lag(pose, n, cap):
    """How far that long ago he was from where he is now, and no more than so far."""
    a, b = pose.past(n), pose.past(0)
    d = tuple(p - q for p, q in zip(a, b))
    k = min(1.0, cap / (math.sqrt(sum(q * q for q in d)) or 1))
    return tuple(q * k for q in d)
