"""The Codex Guardian's skeleton: a giant that has poured itself out of the ink on the floor and has dressed in loose pages. It has no legs: from its waist down it runs into its own pool. Its head is an open
book. A pose is set once, in its own frame (f forward, r to its right, z up from the ground), and every view is that same pose turned and projected. It writes and follows the line with its right
hand, whose first finger ends in a nib: so all eight views are drawn, none is mirrored.
"""
import copy
import math

from handdrawn.golem.skeleton import DEPTH, YAWS, View, clamp, joint, mix, near  # noqa: F401 (the drawing takes them from here)
from lib.plate import Frame, dot, unit

WAIST = 34.0                                        # how high its waist is
UPPER, LOWER = 21.0, 20.5                           # its arms: to the elbow, to the wrist
SHOULDER = 1.0, 17.0, 17.6                          # in its chest's frame
NECK = 10.0, 0.0, 28.0                              # to the middle of its head

PARAMS = dict(at=(0.0, 0.0, 0.0), turn=0.0, lean=14.0, tilt=0.0, twist=0.0, nod=13.0, look=0.0, cock=0.0, neck=(0.0, 0.0, 0.0), breath=0.0, flow=0.0, sway=(0.0, 0.0), open=1.0, ruffle=0.0, sink=0.0, pour=1.0,
              scan=0.0, spread=.35, flat=0.0, bed=(5.0, 0.0, 2.6), slope=-78.0, thin=0.0, afloat=0.0)
HANDS = {1: (13.0, 27.0, 21.0), -1: (13.0, -27.0, 21.0)}                                       # its hands, as it stands


class Pose:
    """at: how far its waist is from where it stands; turn: all of it, turned to its right, in degrees. lean, tilt, twist: its chest: bowed forward, to its right, turned to its right. nod, look, cock:
    its head: down, to its right, tilted; neck: so far that is thrust out (f, r, z of its chest). open: how far the book is open: 0 shut, 1 as it looks at somebody, 1.5 flat. rh, lh: its hands (f, r, z), or
    None: as it stands; elbows: the way they bend {side: (…)}; hands: (right, left): 'loose', 'open', 'fist', 'point' or 'flat'; ways: the way the fingers point. holds: it has its head in both hands. breath: its chest swells. flow: how far
    the ink has run, 0 to 1, round and round; sway: so far its hem is off to the front and to its right. ruffle: its pages stand on end, 0 to 1. sink: so far it has gone down into its pool; pour: how big
    that is. scan: where in the line its eyes are, -1 to 1. spread: its fingers. flat: 0 to 1, its head is off, and lies at `bed`, tipped back by
    `slope`: on the pool, or in its hands. thin: 0 to 1, the ink runs out of it, afloat: 0 to 1, its pages lie on
    the pool. eye: 'look', 'wide', 'read', 'mad', 'shut', 'dizzy', 'sad' or 'blank'. swept: what went too fast to be seen since the drawing before: 'right' or 'left'. sweep: the way its right hand came (and the
    left one, on its own side): from where, and by where: each leaves a smear in the air; smears: which of them does (1 the right one, -1 the left one). gone: what isn't there. seen: what a view
    shows otherwise. before: the poses that led here."""

    def __init__(self, rh=None, lh=None, elbows=None, hands=('loose', 'loose'), ways=(None, None), holds=False, eye='look', swept=(), gone=(), seen=None, before=(), sweep=(), smears=(1, -1), **kw):
        self.rh, self.lh, self.elbows, self.hands, self.ways, self.holds, self.eye, self.swept, self.gone, self.seen, self.before = rh, lh, elbows or {}, hands, ways, holds, eye, swept, gone, seen or {}, before
        self.sweep, self.smears = sweep, smears
        for n, v in PARAMS.items():
            setattr(self, n, kw.pop(n, v))
        if kw:
            raise TypeError(f'no such part: {sorted(kw)}')

    def ground(self):
        return Frame().turned(yaw=self.turn)

    def hips(self):
        f, r, z = self.at
        g = self.ground()
        return Frame(g(f, r, WAIST + z - self.sink), g.f, g.r, g.u).turned(pitch=self.lean * .35, roll=self.tilt * .35)

    def chest(self):
        return self.hips().turned((0, 0, 1.0), self.twist, self.lean * .65, self.tilt * .65)

    def head(self):
        """It holds it as `nod` says, however it bends."""
        f, r, z = (a + b for a, b in zip(NECK, self.neck))
        h = self.chest().turned((f, r, z), self.look, self.nod - self.lean, self.cock - self.tilt * .6)
        if self.flat > 0:
            g, k = self.ground(), self.flat
            q = g(*self.bed)
            return Frame(tuple(a + (c - a) * k for a, c in zip(h.o, q)), g.f, g.r, g.u).turned(yaw=self.look, pitch=self.nod * (1 - k) + self.slope * k, roll=self.cock)
        return h

    def arm(self, side):
        """shoulder, elbow, wrist."""
        g, c = self.ground(), self.chest()
        f, r, z = SHOULDER
        a = c(f, side * r, z)
        a = (a[0], a[1], max(a[2], 3.0))            # (gone down into its pool it still reaches out of it)
        q = self.rh if side > 0 else self.lh
        w = self.head()(-5.4, side * 14.6, -11.4) if self.holds else g(*q) if q else g(*HANDS[side][:2], HANDS[side][2] - self.sink * .92)
        hint = self.elbows.get(side, (-.7, .8, -.2))
        return (a, *joint(a, w, UPPER, LOWER, unit(g.way(hint[0], side * hint[1], hint[2]))))

    def past(self, n, of):
        """Where a place of it was n drawings ago, between two of them if need be."""
        if not self.before or n <= 0:
            return of(self)
        i = min(int(n), len(self.before) - 1)
        a, b = (self if i == 0 else self.before[i - 1]), self.before[i]
        return mix(of(a), of(b), min(1.0, n - i))

    def lag(self, n, of, most=7.0):
        """How far behind it a loose place is."""
        d = tuple(p - q for p, q in zip(self.past(n, of), of(self)))
        far = math.sqrt(dot(d, d))
        return tuple(v * min(1, most / far) for v in d) if far > .01 else (0.0, 0.0, 0.0)


# from the side a book is a board: there it opens a little further, and turns its face to us, so that one sees what it looks at
LOOKS = {'side': (40, .3), 'side-left': (-40, .3), 'down-side': (12, .1), 'down-side-left': (-12, .1), 'up-side': (30, .2), 'up-side-left': (-30, .2)}


def staged(name, pose):
    """The pose as this view shows it."""
    pose = copy.copy(pose)
    if name in LOOKS and pose.flat < .5:
        turn, wide = LOOKS[name]
        pose.look += turn
        pose.open += wide * clamp(pose.open, 0, 1)
        if pose.nod > 24 and not name.startswith('up'):                                       # bent down to read it would show us a board again
            pose.look += 14 if turn > 0 else -14
            pose.nod = 24 + .2 * (pose.nod - 24)
    vars(pose).update(pose.seen.get(name, {}))
    return pose
