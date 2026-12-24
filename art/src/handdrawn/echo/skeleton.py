"""The Echo's skeleton: a giant from the waist up, made of night. It grows out of the middle of a round stone table and leans on it with both fists, as one does who has stopped
listening. A pose is set once, in its own frame (f forward, r to its right, z up from the ground), and every view is that same pose turned and projected; the table stands where it
stands, and doesn't turn with it. No view is the mirror of another: its right hand is the one that strikes.
"""
import copy
import math

from handdrawn.sentinel import skeleton
from handdrawn.sentinel.skeleton import clamp, heading, joint, mix, near  # noqa: F401 (the drawing takes them from here)
from lib.plate import Frame, cross, dot, unit

DEPTH = .5                                          # how much of the ground's depth shows up the picture
TOP, ROUND = 13.0, 26.0                             # the table: how high, how far from its middle to its edge
ROOT = -5.0, 0.0                                    # where it grows out of it
CHEST = 33.0                                        # how high over the table its chest is
UPPER, LOWER = 21.0, 22.0                           # its arms: to the elbow, and to the wrist
SHOULDER = 2.0, 17.0, 1.0                           # in its chest's frame
NECK = 10.0, 0.0, 16.0

PARAMS = dict(at=(0.0, 0.0, 0.0), turn=0.0, lean=22.0, tilt=0.0, twist=0.0, nod=10.0, look=0.0, cock=0.0, neck=(0.0, 0.0, 0.0), swell=0.0, flow=0.0, out=1.0, jolt=0.0, fade=0, sink=0.0)
HANDS = {1: (13.0, 17.0, TOP + 5.0), -1: (13.0, -17.0, TOP + 5.0)}                              # its fists, on the table's edge
FIST = 'fist', (-6, -12, 0)                          # what a hand does, and the way its knuckles look: to its right, up, and turned round that


class Pose:
    """at: how far its chest is from where it stands at rest; turn: all of it, turned to its right. lean, tilt, twist: its chest: bowed forward, to its right, turned to its right.
    nod, look, cock: its head: down, to its right, tilted; neck: so far that is thrust out of its shoulders. rh, lh: its hands (f, r, z), or None: on the table; rg, lg: what they do
    (FIST); elbows: the way they bend, or None. swell: its chest, full of air. flow: where its smoke is on its way round, 0 to 1. out: how far its smoke pours over the table, 0 to 1; sink:
    so far it is still down in it. jolt: the table jumps. fade: 0 to 3, it falls silent.
    eye: 'lit', 'mad', 'wide', 'shut', 'dizzy', 'sad' or 'out'. echoes: how many of the drawings before still stand behind it. seen: what a view shows otherwise. gone: what isn't
    there. before: the poses that led here."""

    def __init__(self, rh=None, lh=None, rg=FIST, lg=FIST, elbows=None, eye='lit', echoes=2, swept=(), gone=(), seen=None, before=(), **kw):
        self.rh, self.lh, self.rg, self.lg, self.elbows, self.eye, self.echoes, self.swept, self.gone, self.seen, self.before = rh, lh, rg, lg, elbows, eye, echoes, swept, gone, seen or {}, before
        for n, v in PARAMS.items():
            setattr(self, n, kw.pop(n, v))
        if kw:
            raise TypeError(f'no such part: {sorted(kw)}')

    def ground(self):
        return Frame().turned(yaw=self.turn)

    def root(self):
        return self.ground()(ROOT[0], ROOT[1], TOP)

    def chest(self):
        f, r, z = self.at
        g = self.ground()
        return Frame(g(ROOT[0] + 2 + f, r, TOP + CHEST + z - self.sink), g.f, g.r, g.u).turned(yaw=self.twist, pitch=self.lean, roll=self.tilt)

    def head(self):
        """It holds it level, however it bends."""
        f, r, z = (a + b for a, b in zip(NECK, self.neck))
        return self.chest().turned((f, r, z), self.look, self.nod - self.lean, self.cock - self.tilt * .6)

    def arm(self, side):
        """shoulder, elbow, wrist."""
        g, c = self.ground(), self.chest()
        f, r, z = SHOULDER
        a = c(f, side * r, z)
        w = g(*((self.rh if side > 0 else self.lh) or HANDS[side]))
        hint = (self.elbows or {}).get(side, (-.35, 1.0, .25))
        return (a, *joint(a, w, UPPER, LOWER, unit(g.way(hint[0], side * hint[1], hint[2]))))

    def hand(self, side):
        """What it does, and its frame: forward the way its knuckles look, up out of its back."""
        kind, way = self.rg if side > 0 else self.lg
        _, el, w = self.arm(side)
        g = self.ground()
        if way is None:                             # it goes on along its forearm
            f = unit(tuple(q - p for p, q in zip(el, w)))
            roll = 0
        else:
            f, roll = g.way(*heading(way[0] * side, way[1])), way[2] * side
        up = g.f if abs(dot(f, (0, 0, 1))) > .9 else (0, 0, 1)
        d = dot(up, f)
        u = unit(tuple(p - d * q for p, q in zip(up, f)))
        return kind, Frame(w, f, cross(u, f), u).turned(roll=roll)

    def past(self, n, of):
        """Where a place of its was n drawings ago, between two of them if need be."""
        if not self.before or n <= 0:
            return of(self)
        i = min(int(n), len(self.before) - 1)
        a, b = (self if i == 0 else self.before[i - 1]), self.before[i]
        return mix(of(a), of(b), min(1.0, n - i))


class View(skeleton.View):
    def at(self, f, r, z, depth=DEPTH):
        return super().at(f, r, z, depth)


YAWS = {'down': -90, 'down-side': -45, 'side': 0, 'up-side': 45, 'up': 90, 'up-side-left': 135, 'side-left': 180, 'down-side-left': 225}


OPEN = {'side': 1, 'side-left': -1}                 # from the side it turns to us a little, so that one sees its eyes and the medals on its chest


def staged(name, pose):
    """The pose as this view shows it."""
    pose = copy.copy(pose)
    if name in OPEN:
        pose.twist += OPEN[name] * 20
        pose.look += OPEN[name] * 8
    vars(pose).update(pose.seen.get(name, {}))
    return pose
