"""The Night Herald's skeleton: a waist that hangs in the air, a chest, a head, two arms, and a horn that is taller than he is. He has no legs, and nobody has ever seen what is under his robe. A pose is set once, in his
own frame (f forward, r to his right, z up from the ground), and every view is that same pose turned and projected. The horn is in his right hand: so all eight views are drawn, none is mirrored."""
import copy
import math

from handdrawn.sentinel.skeleton import DEPTH, View, clamp, heading, joint, mix, near  # noqa: F401 (the drawing takes them from here)
from lib.plate import Frame, dot, unit

WAIST = 46.0                                        # how high his waist is
UPPER, LOWER = 15.5, 15.0                           # his arms: to the elbow, to the wrist
SHOULDER = -.6, 9.6, 18.0                           # in his chest's frame
NECK = 1.2, 0.0, 21.0                               # where his head sits
SKULL = 9.0                                         # so high the middle of his head lies over that
LIPS = 8.2, 0.0, -5.4                               # his mouth, in his head's frame
LONG = 46.0                                         # his horn, from its bend up to its neck
BEND = -8.0, 0.0, -1.0                              # and its mouthpiece, from there
YAWS = {'down': -90, 'down-side': -45, 'side': 0, 'up-side': 45, 'up': 90, 'up-side-left': 135, 'side-left': 180, 'down-side-left': 225}

PARAMS = dict(at=(0.0, 0.0, 0.0), turn=0.0, lean=2.0, tilt=0.0, twist=0.0, nod=-4.0, look=0.0, cock=0.0, lift=0.0, rise=0.0, hang=0.0, flow=0.0, late=2.4, gape=.25, glow=0.0, puff=0.0, flare=0.0, ruffle=0.0, empty=0.0, crack=0.0)
CARRIED = (4.0, 17.0, 14.0), (0.0, 87.0), .34       # his right fist at rest in his chest's frame, the way the horn points there (to his right, up), and how far up the horn he has hold of it
FREE = 5.0, -14.5, -2.0                             # his left hand


class Pose:
    """at: how far his waist is from where he hangs; turn: all of him, to his right, in degrees. lean, tilt, twist: his chest: bowed forward, to his right, turned to his right. nod, look, cock: his head: down, to his
    right, tilted. lift, rise, hang: his chest, his head and his hands ride with his breath. rh, lh: his fists (f, r, z), or None: at rest. horn: the way it points (to his right, up); hold: how far up it his right
    fist has it; lips: he has it at his mouth, and then both hands are on it (`both`: how far up it the left one is, or None: that hand is free). gape: how far the cock's beak is open; glow: how bright it is in
    there. palm: the way the fingers of his left hand point (in his chest's frame), or None: a fist; finger: only the first one. puff: how full his chest is. flow: where his robe and his feathers are in their sway; late:
    how many drawings they come after him; flare: how much the robe is blown out behind him; ruffle: his feathers stand on end. eye: 'shut', 'tight', 'half', 'open'; mouth: 'o', 'horn', 'wide', 'small'. empty: there is
    nobody in the robe any more, 0 to 1: it sinks; fallen: where his mask is then (f, r, z, bowed, tilted), and cap: where that is. crack: his horn has cracks (1), and light comes out of them (2). rpalm: the way the fingers of his right hand point, when
    it is empty. gone: what isn't there. seen: what a view shows otherwise. rests: he only hangs there. two: he swings it with both hands, and there his left one has it; peck: so far the horn is turned round itself (0: the cock looks ahead); sweep: where it has just come from: (his right fist, the way it pointed), the oldest first. before: the poses that led here."""

    def __init__(self, rh=None, lh=None, horn=None, hold=None, lips=False, both=.42, palm=None, rpalm=None, finger=False, fallen=None, cap=None, eye='shut', mouth='o', gone=(), seen=None, before=(), rests=False, two=None, peck=0.0, sweep=(), **kw):
        self.rh, self.lh, self.horn, self.hold, self.lips, self.both, self.palm, self.finger = rh, lh, horn or CARRIED[1], CARRIED[2] if hold is None else hold, lips, both, palm, finger
        self.rpalm, self.fallen, self.cap = rpalm, fallen, cap
        self.two, self.peck, self.sweep = two, peck, sweep
        self.eye, self.mouth, self.gone, self.seen, self.before, self.rests = eye, mouth, gone, seen or {}, before, rests
        for n, v in PARAMS.items():
            setattr(self, n, kw.pop(n, v))
        if kw:
            raise TypeError(f'no such part: {sorted(kw)}')

    def ground(self):
        return Frame().turned(yaw=self.turn)

    def hips(self):
        f, r, z = self.at
        return Frame((f, r, WAIST + z)).turned(yaw=self.turn).turned(pitch=.4 * self.lean, roll=.4 * self.tilt)

    def chest(self):
        return self.hips().turned((0, 0, 1 + self.lift), self.twist, .6 * self.lean, .6 * self.tilt)

    def head(self):
        """He carries it high, however he bends. Its origin is the middle of his skull."""
        f, r, z = NECK
        if self.fallen:
            f, r, z, bowed, tilted = self.fallen
            return Frame((f, r, z)).turned(pitch=bowed, roll=tilted)
        h = self.chest().turned((f, r, z + self.rise), self.look, self.nod - self.lean, self.cock)
        return Frame(h(0, 0, SKULL), h.f, h.r, h.u)

    def tube(self):
        """The horn's own frame: its origin is the bend at its lower end, up is along it, and forward is where the cock looks."""
        g = self.chest() if not self.lips else Frame().turned(yaw=self.turn + self.twist)
        az, el = self.horn
        u = unit(Frame().turned(yaw=self.turn + self.twist).way(*heading(az, el)))
        ahead = Frame().turned(yaw=self.turn + self.twist).way(*heading(az, el - 90))
        d = dot(ahead, u)
        f = unit(tuple(a - d * b for a, b in zip(ahead, u)))
        r = (u[1] * f[2] - u[2] * f[1], u[2] * f[0] - u[0] * f[2], u[0] * f[1] - u[1] * f[0])
        if self.peck:
            c, s = math.cos(math.radians(self.peck)), math.sin(math.radians(self.peck))
            f, r = tuple(c * a + s * b for a, b in zip(f, r)), tuple(c * b - s * a for a, b in zip(f, r))
        if self.lips:
            m = self.head()(*LIPS)
            o = tuple(m[k] - BEND[0] * f[k] - BEND[1] * r[k] - BEND[2] * u[k] for k in range(3))
        else:
            q = self.rh or g(CARRIED[0][0], CARRIED[0][1], CARRIED[0][2] + self.hang)
            o = tuple(q[k] - self.hold * LONG * u[k] for k in range(3))
        return Frame(o, f, r, u)

    def fist(self, side):
        t = self.tube()
        if side > 0:
            if 'horn' in self.gone and self.rh is None:
                return self.chest()(5, 14.5, -2 + self.hang)
            return self.rh if self.rh and not self.lips else t(0, 0, self.hold * LONG)
        if self.lips and self.both is not None:
            return t(0, 0, self.both * LONG)
        if self.two is not None:
            return t(0, 0, self.two * LONG)
        f, r, z = FREE
        return self.lh or self.chest()(f, r, z + self.hang)

    def arm(self, side):
        """shoulder, elbow, wrist."""
        a = self.chest()(SHOULDER[0], side * SHOULDER[1], SHOULDER[2])
        if self.empty > .3:                         # only sleeves: they fall in with its shoulders, and then they lie there
            e, c = self.empty, self.chest()
            a = c(SHOULDER[0], side * SHOULDER[1], SHOULDER[2] * (1 - .66 * e))
            w = c(3, side * (12 + 11 * e * e), SHOULDER[2] * (1 - .66 * e) - 13 * (1 - e) - 3 * e)
            return a, (w[0], w[1], max(4.4, w[2])), w
        hint = self.chest().way(-.5, side * .8, -.7)
        return (a, *joint(a, self.fist(side), UPPER, LOWER, hint))

    def bell(self):
        """Where the cock's open beak is: that is where the sound comes from."""
        return self.tube()(13, 0, LONG + 6)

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
        far = math.sqrt(dot(d, d))
        return tuple(v * min(1, most / far) for v in d) if far > .01 else (0.0, 0.0, 0.0)


RESTS = {'down-side': dict(rh=(-2.0, 21.0, 12.0)), 'side': dict(rh=(15.0, 14.0, 13.0)), 'up-side': dict(rh=(9.0, 17.0, 13.0)), 'side-left': dict(rh=(9.0, 17.0, 14.0))}         # as he hangs there: so that the horn doesn't stand before his face


def staged(name, pose):
    """The pose as this view shows it."""
    pose = copy.copy(pose)
    if pose.rh is None and not pose.lips and name in RESTS and 'horn' not in pose.gone:
        f, r, z = RESTS[name]['rh']
        pose.rh = pose.chest()(f, r, z + pose.hang)
    elif name == 'down-side' and pose.rh and not pose.lips and abs(pose.horn[0]) < 60 and pose.horn[1] > 60:                                             # there it would stand right before his face
        pose.rh = pose.rh[0] - 6, pose.rh[1] + 6, pose.rh[2]
    vars(pose).update(pose.seen.get(name, {}))
    return pose
