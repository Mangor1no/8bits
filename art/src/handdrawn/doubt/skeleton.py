"""The skeleton of Lio's Doubt: hips, a chest, a head, two legs, two arms; in his right hand the broom, on his left the cake, and round his neck a scarf that is too long. A pose is set once, in his own frame
(f forward, r to his right, z up), in his own units, and every view is that same pose turned and projected. All eight views are drawn, none is mirrored.

He has three sizes, and each of them is drawn, never scaled: SIZES says how many pixels a unit of his body has, and how much bigger his head is for it than the rest of him. A line stays one pixel wide.
Big, he is a boy as tall as a door. Small, he is as tall as Lio, and Lio is what he looks like."""
import copy
import math

from handdrawn.sentinel.skeleton import DEPTH, View, clamp, heading, joint, mix, near  # noqa: F401 (the drawing takes them from here)
from lib.plate import Frame, unit

HIP = 21.0                                          # how high his hips are
THIGH, SHIN, ANKLE = 8.8, 8.8, 4.0
UPPER, LOWER = 9.4, 9.0                             # his arms, to the elbow and to the wrist
SHOULDER = -.4, 9.4, 16.6                           # in his chest's frame
NECK = 1.4, 0.0, 20.0                               # where his head sits, in his chest's frame
SKULL = 10.4                                        # how high the middle of his head lies over that, in the head's own units
HANDLE, TWIGS = 42.0, 17.0                          # the broom: its handle, and its twigs
SIZES = {'big': dict(k=1.0, hk=1.0, fat=1.0), 'mid': dict(k=.70, hk=1.13, fat=1.06), 'small': dict(k=.37, hk=1.82, fat=1.3)}
VIEWS = {'down': -90, 'down-side': -45, 'side': 0, 'up-side': 45, 'up': 90, 'up-side-left': 135, 'side-left': 180, 'down-side-left': 225}

PARAMS = dict(tame=0.0, at=(0.0, 0.0, 0.0), turn=0.0, lean=4.0, tilt=0.0, twist=0.0, nod=6.0, look=0.0, cock=0.0, lift=0.0, rise=0.0, hang=0.0, flow=0.0, late=2.2, drag=0.0, wind=(0.0, 0.0, 0.0), wisps=1.0, k=1.0, hk=1.0,
              fat=1.0, puff=0.0, glow=1.0, tin=(0.0, 0.0), thrust=0.0, veil=False)
LOWER_CAKE = {'big': 0.0, 'mid': 2.4, 'small': 4.0}                                            # the bigger his head is for him, the lower he holds the cake, or it would hide his mouth
STANCE = {1: (-2.4, 5.8, 0.0, 0.0, 20.0), -1: (2.6, -5.4, 0.0, 0.0, -12.0)}                  # (f, r, z, toes up, toes out to his right)
BROOM, TIN = (2.6, 16.0, 9.0), (12.6, -10.4, 3.4)                                              # his fists at rest, in his chest's frame
RESTS = {'side': dict(twist=6.0, lh=(16.4, -8.0, 25.4)), 'side-left': dict(twist=-6.0, rh=(13.0, 13.0, 32.0))}               # as he stands, so that the hand behind him is seen, too


class Pose:
    """at: how far his hips are from where he stands; turn: they turn to his right, in degrees. lean, tilt, twist: his chest on them: bowed forward, to his right, turned to his right. nod, look, cock: his
    head: down, to his right, tilted. rf, lf: his feet (f, r, z, toes up, toes out), or None: as he stands. rh, lh: his fists, or None: at rest. broom: the way its twigs point from his fist (to his right,
    up), or None: he hasn't got it; hold: how far his fist is from the twigs, 0 to 1. cake: he has it on his left hand; tin: how it is tilted (forward, to his right); candle: 'out' or 'lit'; glow: how much
    of it still glows. rope: where the end of his scarf goes: 'floor' it drags behind him, or it flies where the wind blows (wind: ahead, to his right, up), or 'under' his foot. face: which one he makes; tears: how
    far they have run, 0 to 1. palms: his open hands: which way their fingers point (f, r, u of his chest) or None: a fist. lift, rise, hang: his chest, his head and his fists ride with his breath. flow:
    where his scarf and his smoke are in their sway, 0 to 1. drag: how fast the ground goes by under the scarf. puff: how much smoke comes out of him, 0 to 1. sweep: the way the broom has just come: [(fist, the way it pointed), ...]; thrust: it has
    come straight out, so fast. veil: his hands are before his eyes. k, hk, fat: his size (SIZES). lies: his body lies so far down, 0 upright, 90 flat on his front. both: both hands hold the tin. tame: his hair lies down, 0 to 1. seen: what a view shows otherwise. gone: what isn't there. before: the poses that led here. rests: he holds what he holds as he does when he stands."""

    def __init__(self, rf=None, lf=None, rh=None, lh=None, broom=(84, -80), hold=.37, cake=True, candle='out', rope='floor', face='scared', tears=0.0, palms=(None, None), sweep=(), gone=(), seen=None, before=(), rests=False, size='big', lies=0.0, both=False, **kw):
        self.rf, self.lf, self.rh, self.lh, self.broom, self.hold = rf, lf, rh, lh, broom, hold
        self.cake, self.candle, self.rope, self.face, self.tears, self.palms, self.sweep = cake, candle, rope, face, tears, palms, sweep
        self.gone, self.seen, self.before, self.rests, self.size, self.lies, self.both = gone, seen or {}, before, rests, size, lies, both
        for n, v in {**PARAMS, **SIZES[size]}.items():
            setattr(self, n, kw.pop(n, v))
        if kw:
            raise TypeError(f'no such part: {sorted(kw)}')

    def hips(self):
        f, r, z = self.at
        return Frame((f, r, HIP + z)).turned(yaw=self.turn).turned(pitch=self.lies)

    def chest(self):
        return self.hips().turned((0, 0, 2 + self.lift), self.twist, self.lean, self.tilt)

    def head(self):
        """He holds it level, however he bends. Its origin is the middle of his skull."""
        f, r, z = NECK
        c = self.chest()
        h = c.turned((f, r, z + self.rise), self.look, self.nod - self.lean - self.lies, self.cock)
        up = SKULL * self.hk - (self.hk - 1) * 2.0
        return Frame(h(0, 0, up), h.f, h.r, h.u)

    def leg(self, side):
        """hip, knee, ankle, and the foot it stands on."""
        foot = (self.rf if side > 0 else self.lf) or STANCE[side]
        a = self.hips()(0, side * 4.2, -1)
        hint = unit((1, side * .2, .1)) if not self.lies else self.hips().way(1, side * .2, -.3)
        return (a, *joint(a, (foot[0] - .4, foot[1], foot[2] + ANKLE), THIGH, SHIN, hint), foot)

    def fist(self, side):
        if self.veil:
            h = self.hk
            return self.head()(12.6 * h, side * 4.8 * h, -6.6 * h)
        f, r, z = BROOM if side > 0 else TIN
        f, r, z = (self.rh if side > 0 else self.lh) or self.chest()(f, r, z + self.hang)
        return (f, r, z - LOWER_CAKE[self.size]) if (side < 0 or self.both) and self.cake else (f, r, z)

    def arm(self, side):
        """shoulder, elbow, wrist."""
        a = self.chest()(SHOULDER[0], side * SHOULDER[1], SHOULDER[2])
        long = 1.2 if self.veil else 1.0            # (or he wouldn't reach round his own head)
        return (a, *joint(a, self.fist(side), long * UPPER, long * LOWER, (-.4, side * .9, -.8) if self.veil else (-.7, side * .7, -.7)))

    def stick(self):
        """The broom: where the end of its handle is, where the twigs begin, and where they end."""
        fist, way = self.arm(1)[2], heading(*self.broom)
        d = self.hold * HANDLE
        neck = tuple(p + d * q for p, q in zip(fist, way))
        return tuple(p - (HANDLE - d) * q for p, q in zip(fist, way)), neck, tuple(p + TWIGS * q for p, q in zip(neck, way))

    def tray(self):
        """The tin on his hand: its middle, level but for how he tilts it."""
        w = self.arm(-1)[2]
        return Frame().turned((w[0], w[1], w[2] + 2.8), yaw=self.turn + self.twist, pitch=self.tin[0], roll=self.tin[1])

    def past(self, n, of):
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
    f, r, u = pose.wind
    if f < -.6 and name in ('down', 'up'):          # straight behind him it would stand on his head like a stick
        pose.wind = f * .55, .74 * (1 if name == 'down' else -1), u * .5 + .1
    away = AWAY.get(name, 0)
    if pose.twist * away > 14:                      # seen from the side he would turn his back on us in his own blow, and hide his face
        pose.twist = away * (14 + (pose.twist * away - 14) * .3)
    over = (pose.twist + pose.look) * away - 6
    if over > 0:
        pose.look -= away * over
    return pose
