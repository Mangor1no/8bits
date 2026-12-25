"""The Vanguard's skeleton: four of the crowd up to their knees in the flood, a great shield on their hands, and on the shield their captain with the banner. A pose is set once, in its
own frame (f forward, r to its right, z up from the ground), and every view is that same pose turned and projected. No view is the mirror of another: the banner is in his right hand.
"""
import copy
import math

from handdrawn.echo import skeleton
from handdrawn.echo.skeleton import DEPTH, YAWS  # noqa: F401 (the drawing takes them from here)
from handdrawn.sentinel.skeleton import clamp, heading, joint, mix, near  # noqa: F401
from lib.plate import Frame, unit

RIDE = 41.0                                         # how high they carry the shield
DISC = 19.0                                         # from its middle to its rim
PLACES = [(9.0, 9.6), (9.0, -9.6), (-8.4, 9.6), (-8.4, -9.6),                                 # the four under it: ahead right and left, behind right and left;
          (20.0, 17.0), (22.0, -13.0), (-5.0, 25.0), (-17.0, -17.0)]                          # and round them those who are about to come up
PEEK = 17.5                                         # so far down these still are: one sees their helmets, and their eyes
HIP = 7.4                                           # how high the captain's hips are: he is no taller than Lio
SHOULDER = 0.0, 6.6, 8.6                            # in his chest's frame
NECK = .8, 0.0, 15.6                                # to the middle of his helm
UPPER, LOWER = 6.4, 6.2
STAFF = 64.0                                        # his banner, from its foot to its point
HOIST, FLY = 27.0, 33.0                             # its cloth: along the staff, and out from it

PARAMS = dict(lift=0.0, tip=0.0, roll=0.0, turn=0.0, at=(0.0, 0.0, 0.0), lean=0.0, tilt=0.0, twist=0.0, nod=0.0, look=0.0, cock=0.0, grip=15.0, flow=0.0, wind=1.0, slack=0.0, out=1.0,
              step=0.0, askew=0.0, long=30.0, duck=0.0, spin=0.0, heap=0.0)
FEET = {1: (-1.2, 4.0, 0.0), -1: (1.6, -4.0, 0.0)}
RIGHT, LEFT = (2.0, 12.6, 9.0), (2.6, -9.6, 5.0)   # his fists at rest, in his chest's frame: on the staff, and on his hip


class View(skeleton.View):
    def aside(self, f, r):
        """How far one sees that way from the side: 0 it looks at us or away from us, 1 across."""
        return abs(f * self.c + r * self.s)


class Man:
    """One of the crowd. at: where he stands (f, r); yaw: the way he faces, to its right, in degrees. pitch, roll: he bows, or falls: forward, to his right (stiff as a domino, over the
    edge of his feet). sunk: so far he is still down in the flood; up: so far he has just lifted himself. arm: what his right hand does: 'up' (it bears the shield, at `hold`), 'spear'
    (upright), 'level' (over his neighbour's shield), 'thrust', or 'none'. kind: his helmet. bare: he has nobody beside him."""

    def __init__(self, at=(0, 0), yaw=0, pitch=0, roll=0, sunk=0.0, up=0.0, arm='spear', hold=None, kind=0, eye='lit', bare=False, reach=0.0, sway=0.0, shield=34):
        self.at, self.yaw, self.pitch, self.roll, self.sunk, self.up, self.arm, self.hold = at, yaw, pitch, roll, sunk, up, arm, hold
        self.kind, self.eye, self.bare, self.reach, self.sway, self.shield = kind, eye, bare, reach, sway, shield

    def frame(self, ground=None):
        g = (ground or Frame()).turned((self.at[0], self.at[1], 0), self.yaw)
        if self.pitch or self.roll:                 # he tips over the edge he falls to
            edge = (4.0 * (self.pitch > 0) - 4.0 * (self.pitch < 0), 4.6 * (self.roll > 0) - 4.6 * (self.roll < 0), 0)
            f = g.turned(edge, 0, self.pitch, self.roll)
            g = Frame(f(-edge[0], -edge[1], 0), f.f, f.r, f.u)
        return Frame(g(0, 0, self.up - self.sunk), g.f, g.r, g.u)


class Pose:
    """The great shield: lift: so much higher or lower they hold it (below -RIDE all of it is under water still, and what is under water isn't seen); tip, roll: it leans forward, or to its right; turn: all of them turn to the right. shield: where it is when nobody
    carries it (its middle, yaw, tip, roll), or None. men: how the four stand: {which: what is otherwise with him}; step: where they are in their march, 0 to 1.
    The captain: spin: he turns on his feet to his right; at: so far his hips are from where he stands on the shield; root: where he is when he isn't on it (a place on the ground), or None. lean, tilt, twist: his chest: bowed
    forward, to his right, turned to his right; nod, look, cock: his helm: down, to his right, tilted; askew: so far it has slipped round. rf, lf: his feet; rh, lh: his fists (in his
    chest's frame), or None: at rest; free: his fists are given from the ground up. pole: the way the staff points (to his right, up); grip: from its foot to his fist, staff: where it lies
    when he doesn't hold it (its foot, and the way it points). flow: where the cloth is in its waving, 0 to 1; wind: how hard it blows (it blows from our left to our right, whichever way he
    looks), or the way it streams, in his frame (f, r, z); slack: so far it hangs, 0 to 1. long: his cloak. out: how far the flood reaches; duck: 0 to 1, those who are about to come up go under again. heap: 0 to 1, he has fallen in: his cloak, and his helmet on it. eye: 'lit', 'mad', 'wide', 'shut', 'dizzy' or
    'out'. gone: what isn't there. seen: what a view shows otherwise. before: the poses that led here."""

    def __init__(self, men=None, shield=None, root=None, rf=None, lf=None, rh=None, lh=None, pole=(0, 86), staff=None, eye='lit', gone=(), seen=None, before=(), free=False, **kw):
        self.men, self.shield, self.root, self.rf, self.lf, self.rh, self.lh, self.pole, self.staff = men or {}, shield, root, rf, lf, rh, lh, pole, staff
        self.eye, self.gone, self.seen, self.before, self.free = eye, gone, seen or {}, before, free
        for n, v in PARAMS.items():
            setattr(self, n, kw.pop(n, v))
        if kw:
            raise TypeError(f'no such part: {sorted(kw)}')

    def ground(self):
        return Frame().turned(yaw=self.turn)

    def bob(self):
        """The shield on their hands as they march: up with each step, and over to the side whose foot is down."""
        return 1.3 * abs(math.sin(math.tau * self.step)) if self.step else 0.0

    def disc(self):
        """The great shield: its middle, and the way it leans."""
        if self.shield:
            at, yaw, tip, roll = self.shield
            return self.ground().turned(at, yaw, tip, roll)
        sway = 4.2 * math.sin(math.tau * self.step) if self.step else 0.0
        return self.ground().turned((0, 0, RIDE + self.lift + self.bob()), 0, self.tip, self.roll + sway)

    def man(self, i):
        f, r = PLACES[i]
        if i > 3:
            m = Man((f, r), yaw=(10, -14, 26, -30)[i - 4], arm='none', kind=(2, 3, 0, 1)[i - 4], sunk=PEEK + 1.6 * math.sin(math.tau * self.flow + 1.7 * i) + 16 * self.duck, shield=None)
            for k, v in self.men.get(i, {}).items():
                setattr(m, k, v)
            return m
        side = 1 if (i in (0, 3)) else -1
        up = (2.6 * max(0.0, math.sin(math.tau * self.step) * side)) if self.step else 0.0
        d = self.disc()
        m = Man((f, r), yaw=(8, -8, 20, -20)[i], arm='up', hold=d(f * 1.34, r * 1.3, -1.4), kind=(1, 0, 0, 2)[i], up=up, shield=(40, 40, 78, 78)[i], sunk=max(0.0, -self.lift) if not self.shield else 0.0)
        for k, v in self.men.get(i, {}).items():
            setattr(m, k, v)
        return m

    def stands(self):
        """What the captain stands on."""
        if self.root:
            return self.ground().turned(self.root)
        d = self.disc()
        return Frame(d(0, 0, 3.2), d.f, d.r, d.u)

    def hips(self):
        f, r, z = self.at
        s = self.stands()
        g = self.ground()
        return Frame(s(f, r, HIP + z), g.f, g.r, g.u).turned(yaw=self.spin)

    def chest(self):
        return self.hips().turned((0, 0, 0), self.twist, self.lean, self.tilt)

    def head(self):
        """He holds it level, however he bends."""
        return self.chest().turned(NECK, self.look, self.nod - self.lean, self.cock - self.tilt * .7)

    def leg(self, side):
        """hip, knee, ankle."""
        f, r, z = (self.rf if side > 0 else self.lf) or FEET[side]
        h = self.hips()
        a, s = h(0, side * 3.0, 0), self.stands()
        return (a, *joint(a, Frame(s.o, h.f, h.r, s.u)(f, r, z + 1.8), 3.6, 3.4, unit((1, side * .5, .2))))

    def arm(self, side):
        """shoulder, elbow, wrist."""
        c = self.chest()
        a = c(SHOULDER[0], side * SHOULDER[1], SHOULDER[2])
        h = self.rh if side > 0 else self.lh
        w = Frame(self.stands().o, *(getattr(self.hips(), k) for k in 'fru'))(*h) if h and self.free else c(*(h or (RIGHT if side > 0 else LEFT)))
        return (a, *joint(a, w, UPPER, LOWER, (-.7, side * 1.0, -.35)))

    def pole_ends(self):
        """Its foot, its point, and the way it goes."""
        if self.staff:
            at, way = self.staff
            foot, way = self.ground()(*at), self.ground().way(*heading(*way))
        else:
            w, way = self.arm(1)[2], self.hips().way(*heading(*self.pole))
            foot = tuple(p - self.grip * q for p, q in zip(w, way))
        return foot, tuple(p + STAFF * q for p, q in zip(foot, way)), way

    def past(self, n, of):
        """Where a place of theirs was n drawings ago, between two of them if need be."""
        if not self.before or n <= 0:
            return of(self)
        i = min(int(n), len(self.before) - 1)
        a, b = (self if i == 0 else self.before[i - 1]), self.before[i]
        return mix(of(a), of(b), min(1.0, n - i))


AHEAD = {'side': 8.0, 'side-left': 6.0}             # there his staff would stand before his face, or right behind it: he holds it further out


def staged(name, pose):
    """The pose as this view shows it."""
    if name in AHEAD and pose.rh is None and not pose.staff:
        pose = copy.copy(pose)
        f, r, z = RIGHT
        pose.rh = f + AHEAD[name], r - 3.0, z
    if name in pose.seen:
        pose = copy.copy(pose)
        vars(pose).update(pose.seen[name])
    return pose
