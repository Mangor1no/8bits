"""The Lost Caravan's skeleton: a wagon with a boat's bed on four wheels, a canvas over its bows, and before it the harness of a horse that is
not there. A pose is set once, in its own frame (f forward, r to its right, z up), and every view is that same pose turned and projected.
It isn't alike on both sides (its barrel hangs on the left, its rope and its bucket on the right), so all eight are drawn, none is mirrored.
"""
import copy
import math

from handdrawn.sentinel.skeleton import DEPTH, View, clamp, joint, mix, near  # noqa: F401 (the drawing takes them from here)
from lib.plate import Frame

TAU = 2 * math.pi
REAR, FRONT = -19.0, 16.5                           # its axles
BIG, SMALL = 12.0, 9.0                              # the wheels on them
TRACK = 14.4                                        # how far out they stand
BIG_TURN, SMALL_TURN = 15.0, 20.0                   # how far they turn from one drawing to the next: both go 3.14 px over the ground
BOWS = 5                                            # the bays of cloth between its bows
HEM = 21.0

PARAMS = dict(at=(0.0, 0.0, 0.0), turn=0.0, up=0.0, roll=0.0, rise=0, sway=0.0, swell=0.0, lean=0.0, wave=0.0, flow=0.0, spin=0.0, blur=0, steer=0.0,
              gape=0.0, brow=.35, flat=0.0, fog=1.0, nod=0.0, pull=0.0, yoke=0.0, rear=0.0, swing=0.0, glow=1, late=1.6, bulge=0.0, peep=0, ring_=0, hand=1.0, peek=0, fallen=0.0, smear=0)


class Pose:
    """at: how far it is from where it stands; turn: it turns to its right, in degrees. up: its nose goes up, on its hind wheels (less than 0:
    down, on its front wheels); roll: it leans over to its right, wheels and all; rise, sway: the bed on its springs. swell: how far the wind
    fills its cloth; bulge: how far they push out from inside; lean: how far its top streams back; wave: how much it flaps; flow: where the
    cloth is in its sway. spin: how many drawings its wheels have turned; blur: they turn too fast to be seen. steer: its front wheels.
    gape: how far its mouth stands open; brow: how low the edge of its hood hangs between its eyes. glow: how bright they are, 0 to 2; swing:
    how far they swing forward. flat: how far the cloth has sunk down. The harness: pull: how far it strains ahead;
    rear: how high it goes up; yoke: how far it has sunk to the ground (less than 0); ring_: its bells ring. peep: who looks out of which hole shuts their eyes;
    peek: how the small hands under its cloth move. cargo: where the piece is that it holds. fog: 0 by day, with nobody in it but its crew. fallen: how far its wheels have rolled away and lain
    down; smear: 1 its wheels, 2 its hands go too fast to be seen. off: the wheels it has lost. rh, lh: where its great
    hands are (f, r, z); rp, lp: how they are held (drawing.HOLDS); rw, lw: the way they point, or None: as the arm goes; hand: how big. gone: what isn't there. seen: what a view shows otherwise. before: the poses that led here."""

    def __init__(self, rh=(54, 15, 4.6), lh=(47, -17, 4.6), rp='flat', lp='flat', rw=None, lw=None, cargo=None, off=(), gone=(), seen=None, before=(), **kw):
        self.rh, self.lh, self.rp, self.lp, self.rw, self.lw = rh, lh, rp, lp, rw, lw
        self.cargo, self.off, self.gone, self.seen, self.before = cargo, off, gone, seen or {}, before
        for n, v in PARAMS.items():
            setattr(self, n, kw.pop(n, v))
        if kw:
            raise TypeError(f'no such part: {sorted(kw)}')

    def ground(self):
        return Frame((self.at[0], self.at[1], 0)).turned(yaw=self.turn)

    def chassis(self):
        """The frame its axles are in: it goes up on its hind wheels, or down on its front ones."""
        pivot = REAR if self.up >= 0 else FRONT
        a = self.ground().turned((pivot, 0, self.at[2]), pitch=-self.up, roll=self.roll)
        return Frame(a(-pivot, 0, 0), a.f, a.r, a.u)

    def bed(self):
        a = self.chassis().turned((0, 0, 12 + self.rise), roll=self.sway)
        return Frame(a(0, 0, -12), a.f, a.r, a.u)

    def past(self, n):
        """How it stood n drawings ago, between two of them if need be."""
        if not self.before or n <= 0:
            return self
        i = min(int(n), len(self.before) - 1)
        a, b, k = (self if i == 0 else self.before[i - 1]), self.before[i], min(1.0, n - i)
        p = copy.copy(self)
        for name in ('up', 'roll', 'rise', 'sway', 'lean', 'swing', 'rear', 'pull', 'nod', 'yoke'):
            setattr(p, name, getattr(a, name) + (getattr(b, name) - getattr(a, name)) * k)
        p.at = mix(a.at, b.at, k)
        return p


def staged(name, pose):
    """The pose as this view shows it."""
    if name in pose.seen:
        pose = copy.copy(pose)
        vars(pose).update(pose.seen[name])
    return pose
