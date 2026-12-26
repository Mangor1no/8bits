"""The skeleton of the six, one for them all: a waist, a chest, a head, two arms, two feet under a robe, and a staff as tall as they are, with their people's Beacon on it. What makes each of them who he is are his measures
(Build). A pose is set once, in his own frame (f forward, r to his right, z up from the ground) and in lengths of his arm, so that one set of poses fits a dwarf and a king; and every view is that same pose turned and
projected. The staff is in the right hand: so all eight views are drawn, none is mirrored."""
import copy
import math

from handdrawn.sentinel.skeleton import DEPTH, View, clamp, heading, joint, mix, near  # noqa: F401 (the drawing takes them from here)
from lib.plate import Frame, dot, unit

YAWS = {'down': -90, 'down-side': -45, 'side': 0, 'up-side': 45, 'up': 90, 'up-side-left': 135, 'side-left': 180, 'down-side-left': 225}


class Build:
    """waist: how high it is; tall: from there to his shoulders; wide: half of them; neck: (f, z) in his chest's frame, skull: how high the middle of his head is over it; arm: (to the elbow, to the wrist); long: his staff; stand:
    how far his feet are apart; hem: how high his robe ends; bow: how he always bends; fist: where he holds his staff (ahead, to his right, and how far up it); rest: where his other hand is, from its shoulder, in lengths of his arm."""

    def __init__(self, name, waist, tall, wide, neck, skull, arm, long, stand=5.5, hem=1.0, bow=2.0, fist=(13.0, 5.6, .53), rest=(.2, -.12, -.93)):
        self.name, self.waist, self.tall, self.wide, self.neck, self.skull, self.arm, self.long, self.stand, self.hem, self.bow, self.fist, self.rest = name, waist, tall, wide, neck, skull, arm, long, stand, hem, bow, fist, rest


BUILDS = {
    'king': Build('king', 43, 17.5, 8.4, (1.0, 20.0), 8.6, (14.5, 14.0), 86, stand=4.6, hem=.6, bow=-1, rest=(.5, .1, -.5)),
    'dwarf': Build('dwarf', 21, 17.0, 14.6, (1.6, 17.6), 8.8, (10.6, 10.2), 61, stand=7.6, hem=6.6, bow=3, fist=(11.0, 5.0, .58), rest=(.34, -.2, -.82)),
    'orc': Build('orc', 32, 20.0, 15.4, (5.6, 19.4), 7.6, (15.0, 15.0), 80, stand=8.2, hem=11.0, bow=9, fist=(14.0, 6.4, .56), rest=(.3, -.2, -.88)),
    'queen': Build('queen', 42, 16.0, 7.8, (.6, 18.8), 8.2, (14.0, 13.6), 84, stand=3.6, hem=.4, bow=-2, rest=(.34, -.34, -.7)),
    'chief': Build('chief', 34, 18.0, 11.2, (3.4, 18.6), 8.0, (14.0, 14.0), 80, stand=6.0, hem=13.0, bow=6, fist=(13.0, 5.6, .56), rest=(.3, -.24, -.86)),
    'elf': Build('elf', 39, 15.8, 7.8, (.8, 18.4), 8.2, (13.6, 13.4), 82, stand=4.2, hem=.8, bow=0, rest=(.46, .02, -.62)),
}
PARAMS = dict(at=(0.0, 0.0, 0.0), turn=0.0, lean=0.0, tilt=0.0, twist=0.0, nod=0.0, look=0.0, cock=0.0, lift=0.0, rise=0.0, flow=0.0, late=2.2, lap=0.0, flare=0.0, glow=0.0, gape=0.0, flat=0.0, clear=0.0, deep=0.0, broad=1.0)


class Pose:
    """at: how far his waist is from where he stands; turn: all of him, to his right, in degrees. lean, tilt, twist: his chest: bowed forward, to his right, turned to his right. nod, look, cock: his head: down, to his right,
    tilted. lift, rise: his chest and his head ride with his breath. rh, lh: his fists from where his shoulder is at rest, in lengths of his arm (f, r, z), or None: at rest. staff: the way it points (to his right, up); down: its
    foot stands on the road, and his fist holds it wherever it comes to be; or else it is held where he always holds it. palm: the way the fingers of his left hand point, or None: a fist. both: his left hand is on the staff, so
    far above the right one. rf, lf: his feet (f, r, z, toes up), or None: as he stands. lap: he sits, 0 to 1. flow: where his robe is in its sway; late: how many drawings it comes after him; flare: how much it is blown out
    behind him. eye: 'open', 'shut', 'down', 'wide', 'tight', mouth: 'shut', 'small', 'open', 'no'. gape: how far a muzzle is open; flat: how far a wolf's ears are laid back. glow: the fire in his Beacon. clear: how far the foot of his staff
    is off the road. deep: he stands in a shaft. broad: how much bigger the flat of his hand is. sweep: where his staff came from as he strikes: dict(rh, staff) of each drawing before. lit: he is himself again, in his own colours. gone: what isn't there. seen: what a view shows otherwise.
    before: the poses that led here."""

    def __init__(self, b, rh=None, lh=None, staff=(0, 90), down=True, palm=None, both=None, rf=None, lf=None, eye='open', mouth='shut', lit=False, gone=(), sweep=(), seen=None, before=(), **kw):
        self.b, self.rh, self.lh, self.staff, self.down, self.palm, self.both, self.rf, self.lf = b, rh, lh, staff, down, palm, both, rf, lf
        self.eye, self.mouth, self.lit, self.gone, self.sweep, self.seen, self.before = eye, mouth, lit, gone, sweep, seen or {}, before
        for n, v in PARAMS.items():
            setattr(self, n, kw.pop(n, v))
        if kw:
            raise TypeError(f'no such part: {sorted(kw)}')

    def ground(self):
        return Frame().turned(yaw=self.turn)

    def hips(self):
        f, r, z = self.at
        return Frame((f, r, self.b.waist + z)).turned(yaw=self.turn).turned(pitch=.35 * (self.lean + self.b.bow), roll=.4 * self.tilt)

    def chest(self):
        n = self.lean + self.b.bow
        return self.hips().turned((0, 0, 1 + self.lift), self.twist, .65 * n, .6 * self.tilt)

    def head(self):
        """He carries it level, however he bends. Its origin is the middle of his skull."""
        f, z = self.b.neck
        h = self.chest().turned((f, 0, z + self.rise), self.look, self.nod - (self.lean + self.b.bow), self.cock)
        return Frame(h(0, 0, self.b.skull), h.f, h.r, h.u)

    def foot(self, side):
        q = self.rf if side > 0 else self.lf
        f, r, z, up = q or ((-1.6, 1.8)[side < 0], side * self.b.stand, 0.0, 0.0)
        g = self.ground()
        return (*g(f, r, z), up)

    def stands(self):
        """The middle between his feet, on the road, and how far they are apart, ahead and to the side."""
        a, b = self.foot(1), self.foot(-1)
        air = min(a[2], b[2])
        return ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, air), math.dist(a[:2], b[:2])

    def _fist(self, side, q):
        """A place that is given from his shoulder at rest, in lengths of his arm."""
        b, n = self.b, sum(self.b.arm)
        g = self.ground()
        x = g(q[0] * n, side * b.wide + q[1] * n, b.waist + b.tall + q[2] * n)
        return x[0] + self.at[0], x[1] + self.at[1], x[2] + self.at[2]

    def rest(self):
        """Where his right fist is as he stands: beside him, on the staff."""
        f, r, z = self.b.fist
        g = self.ground()
        x = g(f, self.b.wide + r, z * self.b.long)
        return x[0] + self.at[0], x[1] + self.at[1], x[2]

    def rod(self):
        """The staff's own frame: its origin is its foot, up is along it."""
        u = unit(self.ground().way(*heading(*self.staff)))
        q = self._fist(1, self.rh) if self.rh else self.rest()
        hold = (q[2] - self.clear) / max(.2, u[2]) if self.down else self.b.fist[2] * self.b.long
        o = tuple(q[k] - hold * u[k] for k in range(3))
        f = self.ground().way(1, 0, 0)
        d = dot(f, u)
        f = unit(tuple(p - d * w for p, w in zip(f, u)))
        r = (u[1] * f[2] - u[2] * f[1], u[2] * f[0] - u[0] * f[2], u[0] * f[1] - u[1] * f[0])
        return Frame(o, f, r, u)

    def fist(self, side):
        if side > 0:
            return self._fist(1, self.rh) if self.rh else self.rest()
        if self.both is not None:
            q, t = self.fist(1), self.rod()
            return tuple(a + self.both * u for a, u in zip(q, t.u))
        if self.lh:
            return self._fist(-1, self.lh)
        c = self.chest()
        n = sum(self.b.arm)
        f, r, z = self.b.rest
        return c(f * n, -self.b.wide + r * n, self.b.tall + z * n)

    def arm(self, side):
        """shoulder, elbow, wrist. An elbow hangs, however he bends, and a little outwards."""
        a = self.chest()(-.6, side * self.b.wide, self.b.tall - 1.4)
        return (a, *joint(a, self.fist(side), *self.b.arm, self.ground().turned(yaw=self.twist).way(-.34, side * .34, -1)))

    def top(self):
        """Where the fire of his Beacon is."""
        return self.rod()(0, 0, self.b.long - 6)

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


# as he stands there, his staff must not come before his face: from his front quarter it is further out to his side, from his side further ahead
RESTS = {'down-side': (-7.0, 6.0), 'side': (5.0, -2.0), 'side-left': (5.0, 0.0), 'up-side-left': (-1.0, 5.0), 'up-side': (0.0, 2.0)}


def staged(name, pose):
    """The pose as this view shows it."""
    pose = copy.copy(pose)
    seen = pose.seen.get(name, {})
    if name in RESTS and 'rh' not in seen and 'staff' not in pose.gone and pose.staff[1] > 68:
        f, r = RESTS[name]
        if pose.rh is None:
            pose.b = copy.copy(pose.b)
            pose.b.fist = pose.b.fist[0] + f, pose.b.fist[1] + r, pose.b.fist[2]
        else:
            n = sum(pose.b.arm)
            pose.rh = pose.rh[0] + f / n, pose.rh[1] + r / n, pose.rh[2]
    vars(pose).update(seen)
    return pose
