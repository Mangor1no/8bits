"""The Bramblebeast's skeleton: hips and a chest with the back bent between them, a heavy head on hardly any neck, four short legs.
A pose is set once, in his own frame (f forward, r to his right, z up), and every view is that same pose turned and projected.
All eight views are drawn, none is mirrored: the brambles are not wound alike on his two sides.
"""
import copy
import math

from handdrawn.hound.skeleton import DEPTH, _leg, clamp, near, turned  # noqa: F401 (the drawing takes them from here)
from handdrawn.thornmother.skeleton import View, mix  # noqa: F401
from lib.plate import Frame

# at rest, in f, z
HIPS, CHEST, NECK = (-22.0, 23.0), (8.0, 26.0), (18.0, 29.0)
FORE = {'shoulder': (9.0, 22.0), 'elbow': (4.2, 13.4), 'wrist': (8.0, 7.2), 'toe': (8.6, 2.8), 'tip': (13.6, 1.2)}
HIND = {'hip': (-24.0, 23.0), 'knee': (-17.6, 14.0), 'hock': (-27.0, 9.0), 'toe': (-24.4, 2.8), 'tip': (-19.4, 1.2)}
JOINTS = {'rf': ('shoulder', 'elbow', 'wrist', 'toe', 'tip'), 'rh': ('hip', 'knee', 'hock', 'toe', 'tip')}
WIDE = {'f': 8.2, 'h': 7.8}                         # the legs' distance from his middle
MIDDLE = 25.0                                       # the height of the line he rolls about
SNOUT = (33, 0, -4), (17, 0, -9)                    # what is lowest on his head as he bows it: his nose and his chin

PARAMS = dict(at=(0.0, 0.0, 0.0), roll=0.0, hips=(0.0, 0.0, 0.0), chest=(0.0, 0.0, 0.0), neck=(0.0, 0.0), head=-17.0, look=0.0, cock=0.0, jaw=0.0,
              ears=0.0, rf=(6.0, 0, 0), lf=(13.0, 0, 0), rh=(-28.0, 0, 0), lh=(-19.0, 0, 0), scap=(0.0, 0.0), spread=(0.0, 0.0), sway=(0.0, 0.0), stretch=1.0,
              bristle=0.0, flow=0.0, tail=0.0, curl=0.0)


class Pose:
    """at: how far he is from where he stands; roll: about his own length, to his right, in degrees. hips, chest: (forward, up,
    pitch, nose up) from rest. neck: how far his head is stretched out, and up; head: its own pitch, nose up, whatever the chest
    does; look: to his right; cock: tilted to his right; jaw: how far it hangs open; ears: how far laid back.
    rf, lf, rh, lh: his feet: (forward, height, how far the heel is lifted); scap: how far each shoulder slides forward; spread:
    how far the forefeet and the hind feet stand out to their sides; sway: how far chest and hips swing to his right.
    bristle: how the brambles on his back stand up (0 to 1, below 0: they lie flat); flow: their place in their sway, 0 to 1.
    tail: how far it is lifted, curl: how far it is pulled straight (below 0: wound tight). eye: 'rest', 'lit', 'shut', 'dazed'.
    sweep: his tusks have just swept up from where the pose before had them. seen: what a view shows otherwise. before: the poses
    that led here. bare: the parts that this drawing leaves out."""

    def __init__(self, eye='rest', seen=None, before=(), bare=(), sweep=False, **kw):
        self.eye, self.seen, self.before, self.bare, self.sweep, self.solved = eye, seen or {}, before, bare, sweep, False
        for n, v in PARAMS.items():
            setattr(self, n, kw.pop(n, v))
        if kw:
            raise TypeError(f'no such part: {sorted(kw)}')

    # ---- he as a whole: rolled about his length, then moved
    def way(self, d):
        c, s = math.cos(math.radians(self.roll)), math.sin(math.radians(self.roll))
        return d[0], d[1] * c + d[2] * s, d[2] * c - d[1] * s

    def put(self, q):
        f, r, z = self.way((q[0], q[1], q[2] - MIDDLE))
        return f + self.at[0], r + self.at[1], z + MIDDLE + self.at[2]

    def solve(self):
        if self.solved:
            return self
        self.solved = True
        sx, sz = self.stretch, self.stretch ** -.5
        self.of_hips = turned(HIPS, (HIPS[0] + self.hips[0], HIPS[1] + self.hips[1]), self.hips[2], sx, sz)
        self.of_chest = turned(CHEST, (CHEST[0] + self.chest[0], CHEST[1] + self.chest[1]), self.chest[2], sx, sz)
        self.joints = {}
        for k, name in enumerate(('rf', 'lf')):
            root = self.of_chest(FORE['shoulder'][0] + self.scap[k], FORE['shoulder'][1])
            self.joints[name] = _leg(root, JOINTS['rf'], FORE, getattr(self, name), -1)
        for name in ('rh', 'lh'):
            self.joints[name] = _leg(self.of_hips(*HIND['hip']), JOINTS['rh'], HIND, getattr(self, name), 1)
        self.nose = self.head
        while abs(self.roll) < 60 and self.nose < 20 and min(self.skull()(*q)[2] for q in SNOUT) < 1:       # it never goes into the ground
            self.nose += 1
        return self

    def back(self, f, r, z):
        """Where a point of his body at rest is now: it goes with his chest or his hips, or bends between them."""
        self.solve()
        k = clamp((f - HIPS[0] - 3) / (CHEST[0] - HIPS[0] - 6), 0, 1)
        k = k * k * (3 - 2 * k)
        a, b = self.of_hips(f, z), self.of_chest(f, z)
        return self.put((a[0] + (b[0] - a[0]) * k, r + self.sway[1] + (self.sway[0] - self.sway[1]) * k, a[1] + (b[1] - a[1]) * k))

    def leg(self, name):
        """Its five joints, from the shoulder or hip to the tip of the hoof."""
        self.solve()
        side, kind = 1 if name[0] == 'r' else -1, name[1]
        top, out = WIDE[kind], self.spread[0 if kind == 'f' else 1]
        sway = self.sway[0 if kind == 'f' else 1]
        pts = [self.put((f, side * (top + out * k) + sway * (1 - k), z)) for (f, z), k in zip(self.joints[name], (0, .4, .8, 1, 1))]
        if kind == 'f' and pts[1][2] < 6 and abs(self.roll) < 60:                                # he lies: so do his forearms, from elbows drawn back
            elbow = pts[0][0] - 6, pts[1][1], 5.6
            pts[1:3] = elbow, mix(elbow, pts[3], .6)
        return [(f, r, max(z, low)) for (f, r, z), low in zip(pts, (6, 5.6, 3.8, 2.4, 1.6))]

    def lies(self, name):
        return name[1] == 'f' and abs(self.roll) < 60 and self.leg(name)[1][2] < 5.7

    def skull(self):
        """The frame of his head: its origin where it sits on the neck."""
        self.solve()
        f, z = self.of_chest(NECK[0], NECK[1])
        h = Frame((f + self.neck[0], self.sway[0], z + self.neck[1])).turned(yaw=self.look, pitch=-self.nose, roll=self.cock)
        return Frame(self.put(h.o), self.way(h.f), self.way(h.r), self.way(h.u))

    def past(self, n):
        """Where the middle of his back was, n drawings ago."""
        def mid(p):
            return p.back(-4, 0, 41)
        if not self.before or n <= 0:
            return mid(self)
        i = min(int(n), len(self.before) - 1)
        return mix(mid(self if i == 0 else self.before[i - 1]), mid(self.before[i]), min(1.0, n - i))


def then(pose, n):
    """How he stood n drawings ago, between two of them too: for the paths things travel, never drawn."""
    i = min(int(n), len(pose.before) - 1)
    a, b = pose if i == 0 else pose.before[i - 1], pose.before[i]
    return Pose(**{name: mix(getattr(a, name), getattr(b, name), min(1, n - i)) for name in PARAMS})


def staged(name, pose):
    """The pose as this view shows it."""
    if name in pose.seen:
        pose = copy.copy(pose)
        vars(pose).update(pose.seen[name], solved=False)
    return pose
