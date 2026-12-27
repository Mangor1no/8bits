"""Shadow Lio's skeleton: hips, a chest, a head, two legs, two arms; in his right hand a sword that is a pen, in his left the black lantern. A pose is set once, in his own frame (f forward, r to his right, z up),
and every view is that same pose turned and projected. All eight views are drawn, none is mirrored. However he stands, his left foot is forward: he was taught by the same man."""
import copy

from handdrawn.sentinel.skeleton import DEPTH, View, clamp, heading, joint, mix, near  # noqa: F401 (the drawing takes them from here)
from lib.plate import Frame, unit

HIP = 31.4                                          # how high his hips are
THIGH, SHIN, ANKLE = 14.0, 13.8, 4.0
UPPER, LOWER = 11.8, 11.8                           # his arms, to the elbow and to the wrist
SHOULDER = -.6, 9.8, 16.6                           # in his chest's frame
NECK = 1.0, 0.0, 19.6
POMMEL, GUARD, BLADE = 9.4, 5.6, 45.0               # his sword, from the middle of his fist

PARAMS = dict(at=(0.0, 0.0, 0.0), turn=0.0, lean=1.0, tilt=0.0, twist=0.0, nod=3.0, look=0.0, cock=0.0, lift=0, rise=0, hang=0, flow=0.0, late=2.2, flame=1.0, trail=0.0, dip=0.0, flare=0.0, bell=0.0, soar=0.0, drip=1.0, wet=0.0, shut=0.0)
STANCE = {1: (-5.2, 5.6, 0.0, 0.0, 32.0), -1: (5.6, -4.4, 0.0, 0.0, -8.0)}                  # (f, r, z, toes up, toes out to his right)
SWORD, LAMP = (4.6, 15.4, -3.4), (8.6, -15.6, 1.6)                                            # his fists at rest, in his chest's frame
RESTS = {'side': dict(twist=10.0, look=-8.0, lh=(17.0, -11.0, 37.4)), 'side-left': dict(twist=-16.0, look=12.0, rh=(13.0, 13.0, 31.4), blade=(22, -42)),
         'down-side': dict(blade=(96, -42)), 'up-side-left': dict(blade=(108, -40))}   # as he stands, so that the hand behind him is seen, too
VIEWS = {'down': -90, 'down-side': -45, 'side': 0, 'up-side': 45, 'up': 90, 'up-side-left': 135, 'side-left': 180, 'down-side-left': 225}


class Pose:
    """at: how far his hips are from where he stands; turn: they turn to his right, in degrees. lean, tilt, twist: his chest on them: bowed forward, to his right, turned to his right. nod, look, cock: his head: down, to his
    right, tilted. rf, lf: his feet (f, r, z, toes up, toes out), or None: as he stands. rh, lh: his fists, or None: at rest. blade: the way his sword points (to his right, up). swing: the way the lantern is flung from where
    it would hang (to his right, how far: 0 plumb, 90 level); flame: how high its flame burns. lift, rise, hang: his chest, his head and his fists ride up or down with his breath, by whole pixels. flow: where his coat is in
    its sway, 0 to 1; flare: how far it streams out behind him; bell: how far it stands out all round him, as he spins; soar: how far it stands up round him, as he falls; late: how many drawings behind him its hem follows. eye: 'rest', 'wide', 'shut', 'tight', 'down'; mouth: 'calm', 'smile', 'open', 'grim'. sweep: the way his blade
    has just come: [(fist, the way it pointed), ...]; dip: how far a level cut leans towards each view; trail: how far round him the flame of the lantern is still to be seen behind it, in degrees. palm: the way the fingers of his right hand point, when there is no
    sword in it. drip: how much ink runs off him, upwards. wet: he isn't done yet: so much of him, from the top down, is only ink, 0 to 1. shut: how far his coat is closed. knee: he is down on his right one. dust: how far he has crumbled, 0 to 1.
    seen: what a view shows otherwise. gone: what isn't there. before: the poses that led here. rests: he holds sword and lantern as he does when he stands (RESTS)."""

    def __init__(self, rf=None, lf=None, rh=None, lh=None, blade=(58, -44), swing=(0, 0), eye='rest', mouth='calm', sweep=(), gone=(), palm=None, knee=False, dust=0.0, seen=None, before=(), rests=False, **kw):
        self.rests, self.palm, self.knee, self.dust = rests, palm, knee, dust
        self.rf, self.lf, self.rh, self.lh, self.blade, self.swing = rf, lf, rh, lh, blade, swing
        self.eye, self.mouth, self.sweep, self.gone, self.seen, self.before = eye, mouth, sweep, gone, seen or {}, before
        for n, v in PARAMS.items():
            setattr(self, n, kw.pop(n, v))
        if kw:
            raise TypeError(f'no such part: {sorted(kw)}')
        if self.turn:                               # all that is given is given as he sees it
            g = self.ground()
            self.rh, self.lh = (q and g(*q) for q in (self.rh, self.lh))
            self.rf, self.lf = (q and (*g(*q[:3]), q[3], q[4]) for q in (self.rf, self.lf))
            self.blade, self.swing = (self.blade[0] + self.turn, self.blade[1]), (self.swing[0] + self.turn, self.swing[1])
            self.sweep = [(g(*q), (a + self.turn, up)) for q, (a, up) in self.sweep]

    def ground(self):
        return Frame().turned(yaw=self.turn)

    def hips(self):
        f, r, z = self.at
        return Frame((f, r, HIP + z)).turned(yaw=self.turn)

    def chest(self):
        return self.hips().turned((0, 0, 2.6 + self.lift), self.twist, self.lean, self.tilt)

    def head(self):
        """He holds it level, however he bends. Its origin is his chin."""
        f, r, z = NECK
        return self.chest().turned((f, r, z + self.rise), self.look, self.nod - self.lean, self.cock)

    def leg(self, side):
        """hip, knee, ankle, and the foot it stands on."""
        foot, g = self.rf if side > 0 else self.lf, self.ground()
        if not foot:
            foot = (*g(*STANCE[side][:3]), *STANCE[side][3:])
        a = self.hips()(0, side * 4.0, -1)
        bend = (.45, .1, -1) if self.knee and side > 0 else (1, side * .2, .1)
        back = g.way(-.4, 0, 0)
        return (a, *joint(a, (foot[0] + back[0], foot[1] + back[1], foot[2] + ANKLE), THIGH, SHIN, unit(g.way(*bend))), foot)

    def fist(self, side):
        f, r, z = SWORD if side > 0 else LAMP
        return (self.rh if side > 0 else self.lh) or self.chest()(f, r, z + self.hang)

    def way(self):
        """Which way his sword points."""
        return heading(*self.blade)

    def arm(self, side):
        """shoulder, elbow, wrist."""
        a = self.chest()(SHOULDER[0], side * SHOULDER[1], SHOULDER[2])
        return (a, *joint(a, self.fist(side), UPPER, LOWER, self.ground().way(-.8, side * .5, -.6)))

    def past(self, n, of=lambda p: p.chest()(-6, 0, 14)):
        """Where a place of his was n drawings ago, between two of them if need be."""
        if not self.before or n <= 0:
            return of(self)
        i = min(int(n), len(self.before) - 1)
        a, b = (self if i == 0 else self.before[i - 1]), self.before[i]
        return mix(of(a), of(b), min(1.0, n - i))

    def lag(self, n, of, most):
        """How far behind him a loose place still is."""
        d = tuple(p - q for p, q in zip(self.past(n, of), of(self)))
        far = sum(v * v for v in d) ** .5
        return tuple(v * min(1, most / far) for v in d) if far > .01 else (0.0, 0.0, 0.0)


AWAY = {'side': -1, 'side-left': 1}                 # which way he turns his back on us there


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
