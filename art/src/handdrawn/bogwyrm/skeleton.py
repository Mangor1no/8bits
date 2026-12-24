"""The Bog Wyrm's skeleton: a neck that comes up out of a hole in the mud, its head on it, and two small hands that hold on to the hole's rim. What else there is of
it stays under the floor (or is strung over it by the game: things.py). A pose is set once, in its own frame (f forward, r to its right, z up from the
ground; the hole's middle is 0, 0), and every view is that same pose turned and projected; all eight are drawn, because the lily sits on one side of its head.
"""
import copy
import math

from handdrawn.sentinel import skeleton
from handdrawn.sentinel.skeleton import clamp, joint, mix, near  # noqa: F401 (the drawing takes them from here)
from lib.plate import Frame, cross, unit

DEPTH = .5                                          # how much of the ground's depth shows up the picture: it is seen from a little higher than the others,
                                                    # because its strikes land out on the floor


class View(skeleton.View):
    def at(self, f, r, z, depth=DEPTH):
        return super().at(f, r, z, depth)


# its neck at rest, from under the ground up to its nape: an S that leans back, then carries its head out ahead of it
NECK = [(1.5, 0, -13), (-1.6, 0, 2), (-7.6, 0, 19), (-7.2, 0, 37), (1.6, 0, 51)]
GIRTH = [(0, 16.6), (.12, 16), (.3, 14.2), (.55, 12.6), (.8, 11.4), (1, 10.4)]           # and how thick it is, along it
STEPS = 22                                          # its rings, as it is laid out
RIM = 21.0, 13.6                                    # where its hands hold on: so far ahead of the hole's middle, and to each side

PARAMS = dict(pitch=0.0, look=0.0, cock=0.0, jaw=4.0, breath=0.0, sway=0.0, lift=0.0, turn=0.0, flow=0.0, flare=0.0, late=2.2, sunk=0.0, fat=1.0, dry=0.0, crack=0, bare=0, hollow=0, drip=1.0, wide=1.0, sweep=0.0, shine=0.0, tip=0.0, long=74.0, slid=0.0, root=.36)


class Pose:
    """neck: its middle line, from under the ground to its nape. sway: that bends to its right, the more the higher; lift: it stretches, by so many px;
    breath: its throat swells. turn: all of it, turned to its right. pitch, look, cock: its head bowed, turned to its right, tilted to its right; jaw: how
    far its mouth is open, in degrees. flare: its gills stand out (1) or lie back (below 0); flow: where they are in their sway, 0 to 1; late: how many
    drawings behind it they follow. bulge: (where along its neck, how much thicker, how long): what it has swallowed; shine: how far his lantern shows through. fat: thicker or thinner all over.
    sweep: its gills lie back along its neck, 0 to 1. tip: all of it leans over ahead, stiff, by so many degrees (its old skin). sunk: that much of it is still down in its hole. rh, lh: where its hands are, or None: they hold the rim. dry: how far down from its head the mud on it is dry and pale, 0 to 1; crack: how far
    it has cracked, 0 to 3; bare: how much of it has broken off, 0 to 3; hollow: there is nobody in it. long: how many px it is, by which the folds of its mud
    are counted; slid: they have moved on by so many; root: so much of it stands in the hole, behind the near lip, the rest can lie over that. eye, gone,
    drops, smears, seen, before: as the Siren's."""

    def __init__(self, neck=None, eye='glare', rh=None, lh=None, bulge=None, drops=(), smears=(), gone=(), seen=None, before=(), **kw):
        self.neck, self.eye, self.rh, self.lh, self.bulge = neck or NECK, eye, rh, lh, bulge
        self.drops, self.smears, self.gone, self.seen, self.before = drops, smears, gone, seen or {}, before
        for n, v in PARAMS.items():
            setattr(self, n, kw.pop(n, v))
        if kw:
            raise TypeError(f'no such part: {sorted(kw)}')

    def ground(self):
        return Frame().turned(yaw=self.turn)

    def spine(self, n=STEPS):
        """Its neck's middle line, n + 1 points from below up: [(f, r, z)]."""
        pts, g, m = [], self.ground(), len(self.neck) - 1
        for i in range(n + 1):
            u = i / n * m
            j = min(m - 1, int(u))
            p = [self.neck[max(0, min(m, j + k))] for k in (-1, 0, 1, 2)]
            f, r, z = _spline(p, u - j)
            t = i / n
            f, r, z = f, r + self.sway * t ** 1.6, z + self.lift * t - self.sunk
            if self.tip:
                c, s = math.cos(math.radians(self.tip)), math.sin(math.radians(self.tip))
                f, z = 8 + (f - 8) * c + z * s, z * c - (f - 8) * s
            pts.append(g(f, r, z))
        return pts

    def in_hole(self, v, t):
        """Whether that bit of it stands in the hole, behind the near lip."""
        return t < self.root

    def girth(self, t):
        g = _along(GIRTH, t) * self.fat
        if self.bulge:
            at, more, long = self.bulge
            g += more * math.exp(-((t - at) / long) ** 2)
        return g

    def tube(self, n=26, more=0.0):
        """Its neck as rings: (degrees round it from its spine to its right as cos and sin, how far along) and where each point of them is."""
        pts = self.spine()
        side0 = self.ground().r
        rings, placed = [], []
        for i, q in enumerate(pts):
            a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
            way = unit(tuple(y - x for x, y in zip(a, b)))
            d = sum(p * w for p, w in zip(side0, way))
            side = unit(tuple(p - d * w for p, w in zip(side0, way)))
            back = cross(way, side)
            t = i / STEPS
            g = self.girth(t) + more + (self.breath * .9 * max(0, 1 - abs(t - .8) / .3))
            ring = [(math.cos(math.tau * k / n), -math.sin(math.tau * k / n)) for k in range(n)]
            rings.append([(c, s, t) for c, s in ring])
            placed.append([tuple(q[j] + g * (c * back[j] + s * side[j] * self.wide) for j in range(3)) for c, s in ring])
        return rings, placed

    def on(self, t, a, off=0.0):
        """A place on its neck: so far along it, a degrees round it from its spine to its right, so far off it."""
        pts = self.spine()
        u = clamp(t, 0, 1) * STEPS
        i = min(STEPS - 1, int(u))
        q = mix(pts[i], pts[i + 1], u - i)
        way = unit(tuple(y - x for x, y in zip(pts[max(0, i - 1)], pts[min(STEPS, i + 2)])))
        side0 = self.ground().r
        d = sum(p * w for p, w in zip(side0, way))
        side = unit(tuple(p - d * w for p, w in zip(side0, way)))
        back = cross(way, side)
        g = self.girth(t) + off
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        return tuple(q[j] + g * (c * back[j] + s * side[j]) for j in range(3))

    def head(self):
        """The frame of its head, its origin where the neck goes into it, forward along its snout."""
        pts = self.spine()
        g = self.ground()
        return Frame(pts[-1], g.f, g.r, g.u).turned(yaw=self.look, pitch=self.pitch + self.tip, roll=self.cock)

    def past(self, n):
        """How it was n drawings ago, between two of them if need be."""
        if not self.before or n <= 0:
            return self
        i = min(int(n), len(self.before) - 1)
        a, b, k = (self if i == 0 else self.before[i - 1]), self.before[i], min(1.0, n - i)
        p = copy.copy(self)
        for name in ('pitch', 'look', 'cock', 'sway', 'lift', 'turn', 'sunk', 'jaw'):
            setattr(p, name, mix(getattr(a, name), getattr(b, name), k))
        if len(a.neck) == len(b.neck):
            p.neck = [mix(x, y, k) for x, y in zip(a.neck, b.neck)]
        return p

    def hand(self, side):
        """Its shoulder, at the foot of its neck, its elbow and its wrist. side: 1 its right, -1 its left."""
        g = self.ground()
        w = (self.rh if side > 0 else self.lh) or (RIM[0], side * RIM[1], 1.6)
        s = self.on(.24, side * 128, -3)
        return (s, *joint(s, g(*w), 8.6, 8.0, unit(g.way(-.3, side * 1.0, .5))))


def _along(points, t):
    for (a, p), (b, q) in zip(points, points[1:]):
        if t <= b:
            return p + (q - p) * clamp((t - a) / ((b - a) or 1), 0, 1)
    return points[-1][1]


def _spline(p, u):
    """Between the second and the third of four points."""
    return tuple(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3) for a, b, c, d in zip(*p))


YAWS = {'down': -90, 'down-side': -45, 'side': 0, 'up-side': 45, 'up': 90, 'up-side-left': 135, 'side-left': 180, 'down-side-left': 225}


SWEEP = {'side': .85, 'side-left': .85, 'down-side': .3, 'down-side-left': .3, 'up-side': .2, 'up-side-left': .2}
FACE = {'down': -5, 'down-side': -13, 'down-side-left': -13, 'up': -9, 'up-side': -26, 'up-side-left': -26}
AGAPE = {'up-side': 17, 'up-side-left': 17, 'up': 17}                                    # from behind, a jaw that drops is a duck's bill
HIDDEN = {'up-side': 'left hand', 'up-side-left': 'right hand'}                         # what the neck covers but for a crumb
REACH = {'up': (19.0, 19.0)}                        # from behind, its hands hold on wide of its neck, or it hides them


def staged(name, pose):
    """The pose as this view shows it."""
    pose = copy.copy(pose)
    pose.sweep = max(pose.sweep, SWEEP.get(name, 0))
    most = FACE.get(name, -90)
    if pose.pitch < most and not pose.sunk:         # a head thrown back is a flat hat from the front, and from behind its eyes look sad: there it goes less far
        if pose.jaw > 10:
            pose.jaw = min(pose.jaw, 44) - .3 * (pose.pitch - most)
        pose.pitch = most
    if name == 'up' and pose.pitch < -30:
        pose.eye = 'none'                           # (coming up, seen from behind, it would have a sad face on the back of its head)
    pose.jaw = max(2, min(pose.jaw, AGAPE.get(name, 60), 60 - pose.pitch - pose.tip))       # (it can't open it into its own neck)
    if name in HIDDEN:
        pose.gone = (*pose.gone, HIDDEN[name])
    if name in REACH:
        f, r = REACH[name]
        pose.rh, pose.lh = pose.rh or (f, r, 1.6), pose.lh or (f, -r, 1.6)
    vars(pose).update(pose.seen.get(name, {}))
    return pose
