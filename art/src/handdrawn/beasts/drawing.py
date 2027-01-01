"""The skeleton of the beasts on four legs, and what they are drawn with: the tools of the shadow folk (shades/drawing.py). A pose is set once, in the beast's own frame (ahead, to its right, up), in pixels, and every
view is that same pose turned and projected: a back that can arch and stretch, four legs with a joint each (a wrist that bends forward, a hock that bends back), a neck, a head with jaws and ears, a tail that comes after
the rest. All eight views are drawn, none is mirrored. What they have alike stands here; a kind's own file has its shape, its colours, its blows.

Where the Night lets go of one of them, something grows that it had trodden down: a briar rose, clover, a fern (sprout)."""
import math

from handdrawn.shades.drawing import *  # noqa: F401,F403
from handdrawn.shades.drawing import TAU, Frame, ball, cross, dot, head_frame, hose, loft, near, ring, rod, tones, turned, unit, wisps  # noqa: F401
from handdrawn.shades.palette import ramp  # noqa: F401
from handdrawn.shades.skeleton import Pose as Base
from handdrawn.shades.skeleton import clamp, joint, mix  # noqa: F401

# the letters that they all use alike, in every one's own colours (PAL): abcdef its coat, dark to light; klmnp what is light on it; qrstu what is bright; wxyz its legs and hooves; 1234 leaves, moss; FGHI bone; ghij embers
COAT = tones('abcdef', -.5, -.1, .3, .68, .93)
PALE = tones('klmnp', -.3, .1, .5, .86)
GAY = tones('qrstu', -.3, .15, .6, .92)
DARKS = tones('wxyz', -.15, .35, .8)
LEAF = tones('1234', -.15, .3, .75)
BONE = tones('FGHI', -.4, .0, .45)
LEGS = 'right arm', 'left arm', 'right leg', 'left leg'                          # front right, front left, hind right, hind left: whichever is on its far side is a tone darker (drawing.parts)


class Build:
    """How one of them is made, in pixels, all measured from the middle of its body. high: how high that is; half: half as long as its back is; fore, hind: where a leg comes out of it and how long its two bones are
    (ahead, aside, up, bone, bone); stand: where its feet stand (ahead, aside), the front ones, the hind ones; neck: (ahead, up, how steep, how long); ankle: how high the joint over its foot is."""

    def __init__(self, high, half, fore, hind, neck, stand=None, ankle=.8):
        self.high, self.half, self.fore, self.hind, self.neck, self.ankle = high, half, fore, hind, neck, ankle
        self.stand = stand or ((fore[0] + .5, fore[1]), (hind[0] - .5, hind[1]))


class Pose(Base):
    """at: how far its middle is from where it stands; turn: to its right, in degrees; lean: its chest goes down (below 0: up); tilt: to its right. bend: its back is arched by so many px (below 0: hollow); long: it is
    stretched by so many px (below 0: drawn together). neck: its head is carried so many degrees higher; nod, look, cock: its head: down (from level), to its right, tilted; jaw: its mouth is open, in degrees; ears: laid
    back, 0 to 1. feet: how far each of the four is from where it stands, in the order of LEGS: (ahead, to its right, up, toes up); free: they go with the body, and don't stand on the ground. tail: (so much higher, to its
    right, curled), in degrees. The rest is as the shadow folk have it: before, seen, melt, eyes, wind, flow."""

    def body(self):
        f, r, z = self.at
        return Frame((f, r, self.build.high + z)).turned(yaw=self.turn, pitch=self.lean, roll=self.tilt)

    hips = body

    def place(self, f, r=0.0, u=0.0):
        """A place of its body, wherever that is when its back arches and stretches."""
        k = clamp(f / self.build.half, -1.3, 1.3)
        return self.body()(f + .5 * self.long * k, r, u + self.bend * (1 - k * k))

    def leg(self, n):
        """Where it comes out of the body, its joint, its ankle, its foot, and its toes."""
        b, side, hind = self.build, -1 if n % 2 else 1, n > 1
        f, r, u, one, two = b.hind if hind else b.fore
        a = self.place(f, side * r, u)
        df, dr, dz, toes = self.feet[n] if self.feet else (0, 0, 0, 0)
        sf, sr = b.stand[hind]
        q = self.body()(sf + df, side * sr + dr, dz - b.high) if self.free else self.ground()(sf + df, side * sr + dr, dz)
        g = self.body() if self.free else self.ground()
        knee, c = joint(a, tuple(p + b.ankle * w for p, w in zip(q, g.u)), one, two, unit(g.way(-1 if hind else 1, side * .12, 0)))
        return a, knee, c, tuple(p - b.ankle * w for p, w in zip(c, g.u)), toes

    def nape(self):
        """Where its neck begins, and where it ends."""
        f, u, steep, far = self.build.neck
        a, s, y = self.place(f, 0, u), math.radians(steep + self.neck), math.radians(.45 * self.look)
        w = self.body().way(math.cos(s) * math.cos(y), math.cos(s) * math.sin(y), math.sin(s))
        return a, tuple(p + far * q for p, q in zip(a, w))

    def head(self):
        return Frame(self.nape()[1]).turned(yaw=self.turn + self.look, pitch=self.nod, roll=self.cock + .6 * self.tilt)


def _with(pose, **kw):
    import copy
    p = copy.copy(pose)
    p.more = dict(p.more)
    for k, v in kw.items():
        setattr(p, k, v)
    return p


# ---- its body
def lying(f):
    """A frame along its back: a ring's `front` is then up, its `back` down, and it goes from the tail on to the nose."""
    return Frame(f.o, f.u, tuple(-q for q in f.r), f.f)


def trunk(e, pose, rows, paint, part='body', n=22):
    """From its tail on to its chest. rows: (how far ahead, how far up from its middle line, how far down, half as broad[, the middle line so much higher])."""
    b = pose.body()
    e.body_snap = e.hip_snap = e.chest_snap = e.spot(b.o)
    rings = [ring(t, up, down, wide, n=n) for t, up, down, wide, *_ in rows]
    e.lay(part, loft(e, lying(b), rings, e.body_snap, placed=[[pose.place(t, -y, x + (row[4] if len(row) > 4 else 0)) for x, y, t in r] for r, row in zip(rings, rows)]), paint)


def skin(pose, rows, t, a, out=0.0):
    """A place on its hide: so far ahead, and so many degrees round from the top of its back to its right; out: so much over it. -> the place, the way it looks there."""
    rows = sorted(rows)
    lo = max([r for r in rows if r[0] <= t] or rows[:1], key=lambda r: r[0])
    hi = min([r for r in rows if r[0] >= t] or rows[-1:], key=lambda r: r[0])
    k = (t - lo[0]) / (hi[0] - lo[0]) if hi[0] > lo[0] else 0
    up, down, wide, z = (x * (1 - k) + y * k for x, y in zip((*lo[1:4], lo[4] if len(lo) > 4 else 0), (*hi[1:4], hi[4] if len(hi) > 4 else 0)))
    c, n = math.cos(math.radians(a)), math.sin(math.radians(a))
    return pose.place(t, (wide + out) * n, ((up if c > 0 else down) + out) * c + z), pose.body().way(0, n, c)


def fur(s, big=1.0):
    """The coat's locks: a little lighter and darker in slanting strokes, 3 or 4 px long. s.a: round it, s.t: along it."""
    return .13 * math.sin(s.t * 1.15 / big + .05 * s.a)


def mass(e, pose, at, big, paint, part='body'):
    """A haunch, a shoulder: round, and it only shows by the light on it. big: how long, how broad, how high."""
    f = pose.body()
    L, B, T = big
    e.lay(part, loft(e, Frame(pose.place(*at), f.u, tuple(-q for q in f.r), f.f), [ring(L * math.sin(math.radians(a)), *(max(.2, c * math.cos(math.radians(a))) for c in (T, T, B)), n=16) for a in (-80, -52, -20, 20, 52, 80)], e.body_snap), paint)


def grown(e, pose, n):
    """Whether one sees that leg grow out of the body: then it is a part of it, and no line runs between the two ("The foots are not connected to the body"). The others stand behind it."""
    b, side = pose.body(), -1 if n % 2 else 1
    return side * (e.v.c * math.cos(math.radians(pose.turn)) + e.v.s * math.sin(math.radians(pose.turn))) > .3 or e.far(pose.leg(n)[0]) > e.far(b.o) + .2


def limb(e, pose, n, thick, paint, foot=None, shoe=(1.9, 1.25, 1.3), sock=None):
    """A leg. thick: where it leaves the haunch, at the joint, over the foot; paint: as the body there is; foot: what its paw or hoof is painted with; shoe: how long, how broad, how high that is; sock: (from how far down
    the lower bone on, its painter)."""
    a, knee, c, q, toes = pose.leg(n)
    part = 'body' if grown(e, pose, n) else LEGS[n]
    e.lay(part, rod(e, a, knee, ((-.05, thick[0]), (.45, (thick[0] + thick[1]) * .5), (1.06, thick[1])), e.body_snap, n=12), paint)
    snap, d = e.spot(q) if not pose.free else e.body_snap, max(.1, math.dist(knee, c))
    e.lay(part, rod(e, knee, c, ((-.06, thick[1]), (1.05, thick[2])), snap, n=10), lambda s: sock[1](s) if sock and s.t > sock[0] * d else paint(s))
    g = pose.body().turned(pitch=-toes) if pose.free else Frame(q).turned(yaw=pose.turn, pitch=-toes)
    L, B, T = shoe
    f = Frame(q, g.u, tuple(-v for v in g.r), g.f)
    e.lay(part, loft(e, f, [ring(t * L, T * k, .1, B * w, n=12, square=.2) for t, k, w in ((-.62, .5, .6), (-.42, 1, .95), (.3, 1, 1), (.8, .72, .8), (1.02, .25, .3))], snap), foot or paint)


def tail(e, pose, root, lift, far, thick, paint, part='tail', turns=6, curl=0.0, late=2.0, most=5.0, sway=7.0, aside=0.0, beat=0.0):
    """It grows out at `root` and comes after the body. lift: how steep, in degrees (0: straight back, 90: up); far: how long; thick: at each of its places; curl: each bit of it goes so many degrees higher than the one
    before it. -> its places"""
    f, (up, side, rolled) = pose.body(), pose.tail or (0, 0, 0)
    n, pts = len(thick) - 1, [pose.place(*root)]
    lag = pose.lag(late, lambda p: p.place(*root), most)
    for i in range(1, n + 1):
        k = i / n
        a = math.radians(lift + up + (curl + rolled) * (i - 1) + sway * .5 * k * math.sin(TAU * (pose.flow + beat) - 2.0 * k))
        y = math.radians(aside + side * (.4 + .6 * k) + sway * k * math.cos(TAU * (pose.flow + beat) - 2.2 * k))
        w = f.way(-math.cos(a) * math.cos(y), math.cos(a) * math.sin(y), math.sin(a))
        pts.append(tuple(p + far / n * q for p, q in zip(pts[-1], w)))
    w = pose.wind
    pts = [tuple(p + (i / n) ** 1.5 * (l + 1.6 * v) for p, l, v in zip(q, lag, w)) for i, q in enumerate(pts)]
    pts = [(x, y, max(z, t * .8)) for (x, y, z), t in zip(pts, thick)]
    e.lay(part, hose(e, pts, list(thick), f.r, e.body_snap, n=12), paint)
    return pts


def tuft(e, q, way, long, thick, paint, part, snap=None, n=6):
    """A lock of fur, a bristle, a thorn."""
    way = unit(way)
    e.lay(part, rod(e, tuple(a - .6 * b for a, b in zip(q, way)), tuple(a + long * b for a, b in zip(q, way)), ((0, thick), (.5, thick * .72), (1, .2)), snap or e.body_snap, n=n), paint)


def nape(e, pose, thick, paint, part='body', back=2.4):
    """Its neck, out of its chest and into its head. thick: (up and down, aside) at its root, in the middle, behind its skull."""
    a, b = pose.nape()
    w = unit(tuple(q - p for p, q in zip(a, b)))
    e.lay(part, hose(e, [tuple(p - back * v for p, v in zip(a, w)), a, mix(a, b, .5), b], [thick[0], thick[0], thick[1], thick[2]], pose.body().r, e.body_snap, n=16), paint)


# ---- its head: it turns by eighths, and nods by twelfths, so that it is always the same drawing
def skull(e, pose, rows, paint, part='head', n=18):
    """rows: from the back of its skull on to its nose: (how far ahead, up, down, half as broad[, so much higher])."""
    e.head, e.facing = head_frame(e, pose)
    e.head_snap = e.spot(e.head.o)
    headed(e, rows, paint, part, n)


def headed(e, rows, paint, part='head', n=18, f=None, caps=True):
    f = f or e.head
    e.lay(part, loft(e, lying(f), [ring(t, up, down, wide, n=n, at=((z or (0,))[0], 0)) for t, up, down, wide, *z in rows], e.head_snap, caps=caps), paint)


def jaws(e, pose, rows, paint, hinge=(1.0, -1.2), part='jaw'):
    """The lower one: shut, it lies under the other. Its upper side is the inside of the mouth."""
    f = e.head.turned((hinge[0], 0, hinge[1]), pitch=pose.jaw)
    headed(e, rows, paint, part, 14, f)
    return f


def ear(e, pose, side, at, way, long, wide, paint, back=(-.9, .25, .1), part='ears', thin=.75, bend=(0, 0, 0), open=.35, flat=None):
    """A leaf. at: where it grows; way: where its tip is (ahead, outward, up), when it pricks it; back: when it is laid back; open: how far outward it listens (0: ahead).
    flat (long ears): laid back they lie along its neck and its back, wherever those are, (so far outward, so far up) from them: out behind its head they were two sticks in the air."""
    k = min(1.0, pose.ears + max(0.0, side * pose.flick))                           # (flick: one of them alone, above 0 the right one)
    if flat:
        a, b = pose.nape()
        down, out, up = unit(tuple(p - q for p, q in zip(a, b))), e.head.way(0, side, 0), pose.body().u
        lies = unit(tuple(d + flat[0] * o + flat[1] * u for d, o, u in zip(down, out, up)))
        w = unit(tuple(p * (1 - k) + q * k for p, q in zip(unit(e.head.way(way[0], side * way[1], way[2])), lies)))
    else:
        w = unit(tuple(a * (1 - k) + b * k for a, b in zip(way, back)))
        w = e.head.way(w[0], side * w[1], w[2])
    q, m = e.head(at[0], side * at[1], at[2]), e.head.way(bend[0], side * bend[1], bend[2])
    out = unit(cross(w, e.head.way(1, side * open, 0) if abs(dot(w, e.head.f)) < .9 else e.head.u))
    pts = [tuple(a + long * t * b + t * t * c for a, b, c in zip(q, w, m)) for t in (-.12, .22, .6, 1)]
    e.lay(part, hose(e, pts, [(thin, wide * .8), (thin, wide), (thin * .9, wide * .72), (.2, .2)], out, e.head_snap, n=10), paint)


LOOKS = {'open': ('ih', 'hg'), 'low': ('hh',), 'shut': ('gg',), 'wide': ('ji', 'ih', 'hg'), 'hurt': ('h.', '.h'), 'none': ()}


def embers(e, pose, at=(2.6, 2.4, 1.6), part='head', on=('head',), looks=LOOKS, front=0.0, quarter=0.0):
    """Its eyes: two embers, placed by the pixel; from the side there is one. front, quarter: seen from there they sit so much closer together."""
    k, rows = abs(e.facing), looks[pose.eyes]
    if k > 2 or not rows:
        return
    x0, z0 = e.px(e.head.o)
    for side in (1, -1):
        if k == 2 and side * e.facing < 0:                                         # (the one on the far side)
            continue
        x, z = e.px(e.head(at[0], side * (at[1] - (front if not k else quarter if k == 1 else 0)), at[2]))
        d, w = x - x0, len(rows[0])
        col = near(d - w / 2) if d >= 0 else -near(-d - w / 2) - w
        lit = [r[::-1] for r in rows] if d < 0 and pose.eyes == 'hurt' or e.facing < 0 and pose.eyes != 'hurt' else rows
        e.stamp((near(x0 + e.head_snap[0]) + col, near(z + e.head_snap[1]) + len(rows) // 2), lit, part, on)


def dabs(e, q, rows, part, snap=None, on=None):
    """A few pixels, drawn one by one: a nostril, a tooth. q: where its middle is."""
    x, z = (near(a + b) for a, b in zip(e.px(q), snap or e.head_snap))
    w = len(rows[0])
    e.stamp((x - w // 2, z + len(rows) // 2), rows, part, on or (part,))


# ---- what grows where it was
def sprout(e, pose, rows, at=(0, 0, 0), part='sprout'):
    """Drawn pixel by pixel, the same from every side: rows, top first; the last one stands on the ground."""
    q = pose.ground()(*at)
    x, z = (near(v) for v in e.px(q))
    w = len(rows[0])
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch != '.':
                e.at[x - w // 2 + i, z + len(rows) - 1 - j] = e.far(q) + 30, ch, part, True
