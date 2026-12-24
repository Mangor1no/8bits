"""The Sandshade Scorpion's skeleton. As in a real one all six pairs of limbs sit on the front part, under the one-piece shield: the small jaws, the pincers, four pairs
of legs; behind it lie the broad plates of the back, and then the tail, five glasses and the bulb with the sting, about as long as all the rest, carried in an arch over
the back. A pose is set once, in its own frame (f forward, r to its right, z up from the ground), and every view is that same pose turned and projected. All eight views
are drawn, none is mirrored: it carries its tail over its right side.
"""
import copy
import math

from handdrawn.sentinel import skeleton
from handdrawn.sentinel.skeleton import clamp, heading, joint, mix, near  # noqa: F401 (the drawing takes them from here)
from lib.plate import Frame, unit

DEPTH = .5                                          # how much of the ground's depth shows up the picture: it is seen from a little higher than one who stands upright,
                                                    # or its legs and its back would be one line
HIGH = 13.0                                         # how high the middle of its body is
WAIST = 3.0                                         # where the shield ends and the back begins
BACK = 27.0                                         # how long its back is
TAIL = (8.6, 9.6, 10.8, 12.0, 13.4)                 # its five glasses
BULB, STING = 9.0, 14.0                             # and what it stings with
HIPS = ((16.0, 8.0), (11.4, 9.4), (6.8, 10.0), (2.2, 9.6))                                    # where its legs begin (f, r), front to back
BONES = ((12.6, 14.0), (14.0, 15.6), (15.0, 17.0), (17.0, 19.6))                               # thigh and shin
TIPS = ((28.0, 23.0), (17.0, 31.0), (0.0, 33.0), (-20.0, 28.0))                                # where they stand
ARM = 20.0, 6.4, -1.0                               # where a pincer begins, in its shield's frame
UPPER, LOWER = 13.0, 12.0
REACH = 34.0, 19.0, 1.0                             # and where its wrist is at rest, in its body's frame

PARAMS = dict(at=(0.0, 0.0, 0.0), turn=0.0, pitch=0.0, roll=0.0, bow=0.0, sag=0.0, swell=0.0, load=5.0, heat=1.0, jaw=0.2, sunk=0.0, long=1.0, fly=0, bare=0)
REST = (38, 70, 100, 134, 164, 208, 276)            # its tail: how each glass points, the bulb and the sting: 0 back, 90 up, 180 ahead
ASIDE = (10, 14, 10, 0, -14, -20, -20)              # and how far each leans to its right


class Pose:
    """at: how far its middle is from where it stands; turn, pitch, roll: all of its body turned to its right, bowed forward, tilted to its right. bow: its shield bows
    against its back; sag: its back hangs. swell: it breathes. feet: {(leg, side): (f, r, z)} for those that aren't where they stand, on the ground, or
    with fly in its body's frame. rh, lh: its wrists in its body's frame, or None: at rest; rw, lw: the way its pincers point (inward, up); ro, lo: how far they are open, 0 to 1. tail: how each of its seven bits points (REST), aside: how far each leans to its
    right; long: it stretches. load: how many of its five glasses are full of hot sand, the last ones first; heat: how much the sting glows, 0 to 1. eye: 'lit', 'mad', 'wide', 'shut', 'dizzy' or
    'out'. jaw: how far its jaws are open. sunk: what lies below that height isn't seen, it is under the sand. grains: sand in the air [(f, r, z, how big)]. swept: what of it
    went too fast to be seen since the drawing before: 'tail', 'right' or 'left'. bare: its far legs show from the side, too. gone, seen, before: as the Knight's."""

    def __init__(self, feet=None, rh=None, lh=None, rw=(12, -6), lw=(12, -6), ro=.5, lo=.5, tail=REST, aside=ASIDE, eye='lit', grains=(), swept=(), gone=(), seen=None, before=(), **kw):
        self.feet, self.rh, self.lh, self.rw, self.lw, self.ro, self.lo = feet or {}, rh, lh, rw, lw, ro, lo
        self.tail, self.aside, self.eye, self.grains, self.swept, self.gone, self.seen, self.before = tail, aside, eye, grains, swept, gone, seen or {}, before
        for n, v in PARAMS.items():
            setattr(self, n, kw.pop(n, v))
        if kw:
            raise TypeError(f'no such part: {sorted(kw)}')

    def body(self):
        f, r, z = self.at
        return Frame((f, r, HIGH + z)).turned(yaw=self.turn, pitch=self.pitch, roll=self.roll)

    def shield(self):
        """Its origin where the back begins."""
        return self.body().turned((WAIST, 0, 0), pitch=self.bow)

    def back(self):
        return self.body().turned((WAIST, 0, 0), pitch=-self.sag)

    def leg(self, i, side):
        """hip, knee, tip."""
        f, r = HIPS[i]
        a = self.shield()(f - WAIST, side * r, -3)
        tf, tr = TIPS[i]
        tip = self.feet.get((i, side)) or (tf, side * tr, -HIGH if self.fly else 0)
        l1, l2 = BONES[i]
        d = self.body()
        if self.fly:
            tip = d(*tip)
        out = d.way(0, side * (.3 if d.u[2] > 0 else 1.6), 1 if d.u[2] > 0 else -.2)
        return (a, *joint(a, tip, l1, l2, unit((out[0], out[1], out[2] + .4))))

    def arm(self, side):
        """shoulder, elbow, wrist."""
        s = self.shield()
        f, r, z = ARM
        a = s(f - WAIST, side * r, z)
        f, r, z = REACH
        w = self.body()(*((self.rh if side > 0 else self.lh) or (f, side * r, z)))
        return (a, *joint(a, w, UPPER, LOWER, s.way(-.1, side * 1.0, .55)))

    def claw(self, side):
        """The frame of a pincer: at its wrist, forward along it, up its broad side."""
        way, up = self.rw if side > 0 else self.lw
        b = self.body()
        w = self.arm(side)[2]
        return Frame(w, b.f, b.r, b.u).turned(yaw=-side * way, pitch=-up)

    def bits(self):
        """The joints of its tail, from its root to the tip of its sting: [(f, r, z)], eight of them."""
        b = self.back()
        q = b(-BACK, 0, 1.0)
        out = [q]
        for a, s, long in zip(self.tail, self.aside, (*TAIL, BULB, STING)):
            a, s = math.radians(a), math.radians(s)
            way = b.way(-math.cos(a) * math.cos(s), math.sin(s), math.sin(a) * math.cos(s))
            q = tuple(p + long * self.long * w for p, w in zip(q, way))
            out.append(q)
        return out

    def hook(self):
        """The middle line of its sting: it goes on the way the bulb points, and ends the way the sting does."""
        a, b, c = self.bits()[5:]
        way, end = unit(tuple(q - p for p, q in zip(a, b))), unit(tuple(q - p for p, q in zip(b, c)))
        pts = [tuple(p - 1.4 * w for p, w in zip(b, way))]
        for i in range(5):
            to = unit(mix(way, end, min(1, i / 3)))
            pts.append(tuple(p + STING / 4.6 * w for p, w in zip(pts[-1], to)))
        return pts

    def way(self, what):
        """The arc that its sting, or the points of a pincer, went along since the drawing before."""
        def tip(p):
            return p.hook()[-1] if what == 'tail' else p.claw(1 if what == 'right' else -1)(24, 0, 0)
        a, b = tip(self.before[0]), tip(self)
        c = self.bits()[1] if what == 'tail' else self.arm(1 if what == 'right' else -1)[0]
        u, v = tuple(p - q for p, q in zip(a, c)), tuple(p - q for p, q in zip(b, c))
        ru, rv = math.dist(a, c), math.dist(b, c)
        out = []
        for i in range(9):
            k = i / 8
            w = unit(tuple(p / ru * (1 - k) + q / rv * k for p, q in zip(u, v)))
            r = mix(ru, rv, k) * (1 + .12 * math.sin(math.pi * k))
            out.append(tuple(o + r * x for o, x in zip(c, w)))
        return out

    def past(self, n, of=lambda p: p.body()(0, 0, 0)):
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


HIDDEN = {'side': [f'left leg {i}' for i in (1, 2, 3, 4)], 'side-left': [f'right leg {i}' for i in (1, 2, 3, 4)]}                    # of its far legs one would see the knees alone, humps on its back
HANDS = {'down': -34, 'up': 44, 'down-side': -12, 'down-side-left': -12, 'up-side': 14, 'up-side-left': 14}


def staged(name, pose):
    """The pose as this view shows it."""
    pose = copy.copy(pose)
    if name in HIDDEN and not pose.bare:
        pose.gone = (*pose.gone, *HIDDEN[name])
    if name in HANDS:                               # pointing right at us or away from us a pincer is a lump: there it hangs down, or stands up, if it isn't raised anyway
        pose.rw, pose.lw = ((way, up + HANDS[name] * clamp(1 - abs(up) / 24, 0, 1)) for way, up in (pose.rw, pose.lw))
    for near_, w, h in (('side', 'rw', 'rh'), ('side-left', 'lw', 'lh')):                       # and a near one, raised, points away from us, or one sees a lump again
        way, up = getattr(pose, w)
        if name.endswith(near_) and not name.startswith('up') and up > 24 and way < 0:
            f, r, z = getattr(pose, h) or REACH
            setattr(pose, w, (22 - way, up))
            setattr(pose, h, (f, r * .8, z + 4))
    vars(pose).update(pose.seen.get(name, {}))
    return pose
