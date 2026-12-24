"""The Bog Wyrm at full length: strung over the floor from one hole to another, for its leaps and for the seam that it sews with itself. The same mud on the
same solids as in drawing.py; only its middle line is another one: half an ellipse from hole to hole, and straight down from both."""
import math

from lib.pen import Canvas, compose, flat
from lib.plate import Frame, cross, unit

from .drawing import body, eyes, fangs
from .growth import gill, lily, lily_behind, lip, reed
from .palette import DARK, PAL
from .skeleton import NECK, Pose, View, near

HOLE = .8                                           # how big a hole its body needs, beside the one it stands in
SIXTEEN = [View(-22.5 * k) for k in range(16)]      # which way it goes: from the right, clockwise


class Strung(Pose):
    """s: how far its nape has come, from the first hole; span, high: the arc; length: how long it is behind its nape; thick: half its width."""

    def __init__(self, s, span, high, length=120.0, thick=12.6, taper=True, **kw):
        super().__init__(NECK, **{'long': length, 'root': -1, 'late': 1.0, 'flare': .3, 'sweep': .7, **kw})
        self.s, self.span, self.high, self.length, self.thick, self.taper = s, span, high, length, thick, taper
        self.arc = math.pi * math.sqrt(((span / 2) ** 2 + high ** 2) / 2)

    def line(self, s):
        """Where its middle is, so far from the first hole along the way: (f, r, z), f from the middle of the arc."""
        half = self.span / 2
        if s < 0:
            return -half, 0, s
        if s > self.arc:
            return half, 0, self.arc - s
        a = math.pi * s / self.arc
        return -half * math.cos(a), 0, self.high * math.sin(a)

    def spine(self, n=None):
        n = n or max(12, int(self.length / 4))
        return [self.line(self.s - self.length * (1 - i / n)) for i in range(n + 1)]

    def in_hole(self, v, t):
        """Whether that bit of it stands in the farther one of the two holes: that one's lip lies over it, and all the rest of it over the lip."""
        s = self.s - self.length * (1 - t)
        return s < 15 if v.near(1, 0) > .05 else s > self.arc - 15

    def girth(self, t):
        g = self.thick * self.fat
        if self.taper:                              # its tail, thin at its end
            g *= min(1.0, .01 + t * 2.5) ** .75
        return g * (1 - .12 * max(0, t - .86) / .14)

    def tube(self, n=26, more=0.0):
        pts, rings, placed = self.spine(), [], []
        m = len(pts) - 1
        for i, q in enumerate(pts):
            a, b = pts[max(0, i - 1)], pts[min(m, i + 1)]
            way = unit(tuple(y - x for x, y in zip(a, b)))
            back = cross(way, (0, 1, 0))
            g = self.girth(i / m) + more
            ring = [(math.cos(math.tau * k / n), -math.sin(math.tau * k / n)) for k in range(n)]
            rings.append([(c, s, i / m) for c, s in ring])
            placed.append([(q[0] + g * c * back[0], g * s, q[2] + g * c * back[2]) for c, s in ring])
        return rings, placed

    def on(self, t, a, off=0.0):
        q, p = self.line(self.s - self.length * (1 - t)), self.line(self.s - self.length * (1 - t) - 2)
        way = unit(tuple(y - x for x, y in zip(p, q)))
        back, g = cross(way, (0, 1, 0)), self.girth(t) + off
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        return q[0] + g * c * back[0], g * s, q[2] + g * c * back[2]

    def head(self):
        """Its head points the way it goes, a little ahead of the bend."""
        a, b = self.line(self.s + 2), self.line(self.s + 24)
        way = unit(tuple(y - x for x, y in zip(a, b)))
        pitch = -math.degrees(math.atan2(way[2], way[0]))
        return Frame(self.line(self.s)).turned(pitch=pitch + self.pitch)


def draw(cv, v, pose, holes=(HOLE, HOLE), grown=(3, 4, 5, 6)):
    """holes: which of the two its near lips are drawn at (their size there)."""
    h = pose.head()
    ahead = v.near(*h.f[:2])
    if ahead <= -.5 and h.f[2] >= .3:               # (from behind, thrown back, it would have a sad face on the back of its head)
        pose.eye = 'none'
    foot, top = body(cv, v, pose)
    parts = [(0, foot), (10, top)]
    if h(16, 0, 0)[2] > -8 and pose.s < pose.arc + 6:
        parts += [(10.2, eyes(cv, v, pose)), (10.1, fangs(cv, v, pose)), (9.6 if lily_behind(v, pose) else 10.4, lily(cv, v, pose))]
        for side in (1, -1) if h.o[2] > 4 or pose.s > pose.arc / 2 else ():
            for i in range(3):
                out = v.near(*h.way(0, side, 0)[:2])
                if out < -.2 and ahead > -.3:
                    continue
                parts.append((10 + (.3 + .01 * i if out > .2 or ahead < -.3 else -.3 - .01 * i), gill(cv, v, pose, side, i)))
    for j in grown:
        parts.append((10.05 + .001 * j, reed(cv, v, pose, j)))
    half = pose.span / 2
    for at, k in zip((-half, half), holes):
        if k:
            x, z = v.at(at, 0, 0)
            far = at * v.near(1, 0) < 0 if abs(v.near(1, 0)) > .05 else at > 0
            parts.append((1 if far else 20, lip(Canvas(cv.w, cv.h, cv.cx + near(x), cv.gy - near(z)), k, name=f'lip {at}')))
    parts = [p for _, p in sorted(parts, key=lambda q: q[0]) if p.mask.getbbox()]
    for p in parts:
        p.view = v
    return parts


def ink(cv, v, pose, **kw):
    return flat(compose(draw(cv, v, pose, **kw), DARK, least=((4, '654321'), (4, 'jihg'), (4, 'fedcba'))), PAL)


# ---- the leap: out of one hole, jaws first, over, and down into the other; the rest of it comes after
LEAP = dict(span=88, high=46, length=122, thick=13.4)
LEAPS = [-22, 6, 32, 54, 73, 92, 112, 137, 164, 191, 219, 246]                  # where its nape is, drawing by drawing: it hangs a little at the top
LEAP_CELL = 156, 132, 78, 84                        # and the middle of the arc, on the ground, in its cell


def leap(k, i):
    w, h, cx, gy = LEAP_CELL
    s = LEAPS[i]
    pose = Strung(s, jaw=(44, 40, 34, 26, 18, 10, 5, 3, 2, 2, 2, 2)[i], eye='lit' if i < 6 else 'glare', flow=i / 6, pitch=(0, 0, 0, 4, 6, 6, 2, 0, 0, 0, 0, 0)[i], **LEAP)
    tail = s - LEAP['length']
    return ink(Canvas(w, h, cx, gy), SIXTEEN[k], pose, holes=(HOLE if tail < 6 else 0, HOLE if s > 96 else 0))


# ---- the seam: it sews itself through the floor; its loops stand, dry from the first one on, and are pulled tight
LOOP = dict(span=60, high=35, length=196, thick=11.4, taper=False)
LOOPS = 12                                          # four in which its head goes through, two in which the loop stands, two in which it dries, two in which it is pulled flat, two in which it goes under
LOOP_CELL = 116, 96, 58, 62


def loop(k, i):
    w, h, cx, gy = LOOP_CELL
    kw = dict(LOOP)
    if i < 4:
        return ink(Canvas(w, h, cx, gy), SIXTEEN[k], Strung((-14, 26, 66, 108)[i], jaw=(20, 14, 6, 3)[i], eye='lit', flow=i / 4, **kw), holes=(HOLE, HOLE if i > 1 else 0))
    kw['high'] = {8: 19, 9: 3, 10: 5, 11: -4}.get(i, 35)
    pose = Strung(170, jaw=2, slid=(0, 0, 0, 0, 0, 4.2, 0, 0, 3, 5, 5, 5)[i], dry={6: .62, 7: 1}.get(i, 0), crack={7: 2}.get(i, 0), fat={9: 1.14, 10: 1.04}.get(i, 1), **kw)
    return ink(Canvas(w, h, cx, gy), SIXTEEN[k], pose, grown=())
