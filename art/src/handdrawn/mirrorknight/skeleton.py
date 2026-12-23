"""The Mirror Knight's skeleton: hips, a chest, a head, two legs, two arms, a sword, a round shield and a cape. A pose is set once,
in his own frame (f forward, r to his right, z up), and every view is that same pose turned and projected.

He is Lio's reflection, so he is the other way round: the sword is in his left hand and the shield on his right arm. His poses are
written as Lio would take them, sword in the right hand (poses.py), and `reflected` turns them over. All eight views are drawn, none
is mirrored.
"""
import copy
import math

from handdrawn.sentinel.skeleton import DEPTH, View, clamp, heading, joint, mix, near  # noqa: F401 (the drawing takes them from here)
from lib.plate import Frame, unit

HIP = 26.6                                          # how high his hips are
THIGH, SHIN = 11.8, 11.4
ANKLE = 3.8
UPPER, LOWER = 9.4, 9.2                             # his arms: to the elbow, to the wrist
SHOULDER = -.4, 11.6, 15.6                          # in his chest's frame
NECK = .8, 0.0, 21.4
SWORD, SHIELD = -1, 1                               # which hand holds what

PARAMS = dict(at=(0.0, 0.0, 0.0), turn=0.0, lean=2.0, tilt=0.0, twist=0.0, nod=2.0, look=0.0, cock=0.0, lift=0, rise=0, hang=0, out=0.0, fore=0.0, aft=0.0,
              flow=0.0, wind=0.0, late=2.0, glint=0, crack=0, light=0.0, flash=0.0, thrust=0.0, dip=22)
STANCE = {1: (-4.6, 7.4, 0.0, 0.0, 24.0), -1: (4.8, -6.6, 0.0, 0.0, -10.0)}       # as Lio would stand: (f, r, z, toes up, toes out to his right)


def reflected(kw):
    """A pose as Lio would take it -> the same in the mirror: left for right."""
    def at(q):
        return q and (q[0], -q[1], q[2], *q[3:4], *(-w for w in q[4:5]))

    def way(q):
        return (-q[0], *q[1:2], *(-w for w in q[2:3]))
    out = dict(kw)
    for a, b in (('rf', 'lf'), ('rh', 'lh')):
        for p, q in ((a, b), (b, a)):
            out.pop(q, None)
            if p in kw:
                out[q] = at(kw[p])
    for k in ('turn', 'tilt', 'twist', 'look', 'cock'):
        if k in kw:
            out[k] = -kw[k]
    for k in ('blade', 'shield'):
        if k in kw:
            out[k] = way(kw[k])
    if 'at' in kw:
        out['at'] = at(kw['at'])
    if 'sweep' in kw:
        out['sweep'] = [(at(p), way(w)) for p, w in kw['sweep']]
    if 'apart' in kw:
        out['apart'] = {n: (at(q[0]), way(q[1])) if n == 'sword' else (at(q[0]), -q[1], q[2], -q[3]) for n, q in kw['apart'].items()}
    if 'seen' in kw:
        out['seen'] = {v: reflected(k) for v, k in kw['seen'].items()}
    return out


class Pose:
    """at: how far his hips are from where he stands; turn: they turn to his right, in degrees. lean, tilt, twist: his chest on
    them: bowed forward, to his right, turned to his right. nod, look, cock: his head: down, to his right, tilted. rf, lf: his feet
    (f, r, z, toes up, toes out), or None: as he stands. rh, lh: his fists, or None: at rest. blade: the way his sword points (to
    his right, up); shield: the way its face looks, how far it leans back, how far it is turned in its own plane. lift, rise, hang:
    his chest, his head and his fists ride up or down with his breath, by whole pixels. out, fore: how much further out and ahead
    than usual his sword hand is at rest, aft: how much further back his shield. sweep: the way his blade has just come: [(fist,
    the way it pointed), ...]; dip: how far the cut leans towards each view (views.tilted); thrust: how long the streak of light is that it leaves behind it, 0 to 1. flow: where his cape is in
    its sway, 0 to 1; wind: how far it streams out behind him, 0 to 1; late: how many drawings behind him its hem follows. glint:
    how far the light has wandered over his mirror, in pixels; flash: how brightly it shines, 0 to 1. crack: how far he is cracked,
    0 to 3; light: how much of him has gone to light, from the feet up. eye, mouth: his face. apart: {'sword': (where its grip is, the way it points), 'shield': (where, yaw, pitch,
    roll)}, what has left his hands; gone: what isn't there. seen: what a view shows otherwise. before: the poses that led here."""

    def __init__(self, rf=None, lf=None, rh=None, lh=None, blade=(-56, -32), shield=(34, 4, 0), eye='rest', mouth='smile', sweep=(), apart=None, gone=(),
                 seen=None, before=(), **kw):
        self.rf, self.lf, self.rh, self.lh = rf, lf, rh, lh
        self.blade, self.shield, self.eye, self.mouth, self.sweep, self.apart, self.gone = blade, shield, eye, mouth, sweep, apart or {}, gone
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

    def head(self):
        """He holds it level, however he bends."""
        f, r, z = NECK
        return self.chest().turned((f, r, z + self.rise), self.look, self.nod - self.lean, self.cock)

    def leg(self, side):
        """hip, knee, ankle, and the foot it stands on."""
        foot = (self.rf if side > 0 else self.lf) or tuple(reflected(dict(rf=STANCE[1], lf=STANCE[-1]))['rf' if side > 0 else 'lf'])
        a = self.hips()(0, side * 5, -1)
        up = math.radians(foot[3])
        c = foot[0] - 2 * math.cos(up) + 2, foot[1], foot[2] + ANKLE
        knee, ankle = joint(a, c, THIGH, SHIN, unit((1, side * .26, .1)))
        return a, knee, ankle, foot

    def fist(self, side):
        chest = self.chest()
        held = self.rh if side > 0 else self.lh
        return held or chest(*((7 + self.fore, side * (15.4 + self.out), -.2 + self.hang) if side == SWORD else (5.4 - self.aft, side * 14.6, 2 + self.hang)))

    def arm(self, side):
        """shoulder, elbow, wrist."""
        a = self.chest()(SHOULDER[0], side * SHOULDER[1], SHOULDER[2])
        return (a, *joint(a, self.fist(side), UPPER, LOWER, (-.75, side * .6, -.7)))

    def past(self, n, of=lambda p: p.chest()(-6, 0, 16)):
        """Where a place of his was n drawings ago, between two of them if need be."""
        if not self.before or n <= 0:
            return of(self)
        i = min(int(n), len(self.before) - 1)
        a, b = (self if i == 0 else self.before[i - 1]), self.before[i]
        return mix(of(a), of(b), min(1.0, n - i))


def staged(name, pose):
    """The pose as this view shows it."""
    if name in pose.seen:
        pose = copy.copy(pose)
        vars(pose).update(pose.seen[name])
    return pose
