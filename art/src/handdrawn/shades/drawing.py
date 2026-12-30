"""The tools the shadow folk are drawn with: solids laid out once (lib/plate.py), at the size they have in the game, and seen from all eight sides; at each place one sees what is nearest there (Eye). Their eyes and all
that is brightest on them are placed by the pixel. The lines round and between the parts are pen.compose's."""
import math

from PIL import Image, ImageChops

from handdrawn.doubt.drawing import Eye as Base
from handdrawn.doubt.drawing import _level, ball, hose, loft, rod, tones  # noqa: F401
from lib.pen import Canvas, Part, compose, flat, lick, pinholes
from lib.plate import Frame, cross, dot, ring, turned, unit  # noqa: F401

from .palette import DARK, FAR, PAL
from .skeleton import DEPTH, EYES, clamp, mix, near, staged  # noqa: F401

W, H, CX, GY = 112, 104, 56, 72                     # what they are drawn on: more than a cell, so that nothing is cut off
TAU = math.tau
SIDE = {1: 'right', -1: 'left'}


def canvas():
    return Canvas(W, H, CX, GY)


class Eye(Base):
    dark, deep, k = DARK, FAR, 1.0
    burnt, things = frozenset(), ()                 # the places where its body is gone already, and the parts that don't burn: the things it had

    def lay(self, part, seen, paint):
        if self.burnt and part not in self.things:
            seen = {q: s for q, s in seen.items() if q not in self.burnt}
        super().lay(part, seen, paint)


SMOKE = tones('abcde', -.42, .04, .5, .88)
IRON = tones('klmnp', -.3, .16, .56, .9)
WINE = tones('qrstu', -.3, .2, .62, .93)
WOOD = tones('wxyz', -.2, .3, .8)
BRASS = tones('BCDE', -.2, .3, .8)
LINEN = tones('FGHI', -.3, .16, .66)
PLATE = tones('JKLMNO', -.45, -.1, .24, .6, .9)
FROST = tones('STUV', -.35, .1, .6)
PLUM = tones('WXYZ', -.25, .25, .8)
LEAF = tones('1234', -.2, .3, .78)
OCHRE = tones('5678', -.25, .25, .75)


def jag(a, wide):
    """0 to 1 and back again, once in so many degrees: a ragged edge."""
    return abs(((a / wide) % 1) * 2 - 1)


# ---- the body
def torso(e, pose, rings, paint, part='body'):
    c = pose.chest()
    e.chest_snap = e.spot(c.o)
    e.lay(part, loft(e, c, rings, e.chest_snap, caps=False), paint)


def skirt(e, pose, rings, paint, part='skirt', wave=.5):
    """What hangs from its hips: it comes after them, a knee that comes up lifts it, and the wind has it."""
    h = pose.hips()
    snap = e.hip_snap = e.spot(h.o)
    g = Frame(h.o, *_level(h, .5)) if not pose.lies else h
    lag, w = pose.lag(1.4, lambda p: p.hips().o, 2.6), pose.wind
    legs = [pose.leg(s)[1] for s in (1, -1)]
    long = -min(p[2] for r in rings for p in r)

    def swung(p):
        q, k = g(*p), clamp(-p[2] / long, 0, 1)
        a = math.atan2(p[1], p[0])
        out = [q[i] + lag[i] * k + 2.2 * w[i] * k * k for i in range(3)]
        r = wave * k * math.sin(3 * a + TAU * pose.flow)
        out[0] += r * math.cos(a)
        out[1] += r * math.sin(a)
        for knee in legs:
            d = knee[0] - h.o[0]
            if d > 1.2 and p[0] > 0:
                out[0] += .4 * (d - 1.2) * k
                out[2] += .3 * (d - 1.2) * k
        return tuple(out)
    e.lay(part, loft(e, g, rings, snap, placed=[[swung(p) for p in r] for r in rings], caps=False, inside=True), paint)


def cape(e, pose, rows, paint, part='cape', wave=.7, at=(-1.3, 0, 4.4), most=3.6):
    """What hangs down its back. rows: (so far down, half as wide, how thick, so far behind it); it comes after the body, and the wind has it."""
    c, g = pose.chest(), pose.ground().turned(yaw=.5 * pose.twist)
    o, w = c(*at), pose.wind
    lag, long = pose.lag(1.5, lambda p: p.chest()(*at), most), rows[-1][0]
    rings, placed = [], []
    for down, wide, thick, back in rows:
        k = down / long
        m = g.way(-back - 3.0 * pose.flap * k * k, wave * k * math.sin(TAU * pose.flow + 1.6 * k), 0)
        q = [o[i] + m[i] + lag[i] * k + 2.4 * w[i] * k * k for i in range(3)]
        q[2] = max(.6, q[2] - down)
        rings.append(ring(-down, thick, thick, wide, n=20))
        placed.append([tuple(p + d for p, d in zip(q, g.way(a, b, 0))) for a, b, _ in rings[-1]])
    e.lay(part, loft(e, Frame(o), rings, e.spot(o), placed=placed, caps=False, inside=True), paint)


def leg(e, pose, side, cloth, boot, thick=(1.5, 1.35), shoe=(2.5, 1.35, 1.6), shaft=2.0):
    """cloth, boot: painters. shoe: how long, how broad, how high it is; shaft: so high up the boot goes."""
    hip, knee, ankle, foot = pose.leg(side)
    name, snap = f'{SIDE[side]} leg', e.hip_snap
    e.lay(name, rod(e, hip, knee, ((-.1, thick[0]), (1.08, thick[1])), snap, n=10), cloth)
    e.lay(name, rod(e, knee, ankle, ((-.08, thick[1]), (1, thick[1] * .92)), snap, n=10), cloth)
    x, r, z, up, out = foot
    g = Frame((x, r, z)).turned(yaw=out + pose.turn, pitch=-up)
    snap = e.spot((x, r, z))
    f = Frame(g.o, g.u, tuple(-q for q in g.r), g.f)
    L, B, T = shoe
    e.lay(name, loft(e, f, [ring(t * L, T * a, .1, B * c, n=12, square=.25) for t, a, c in ((-.62, .6, .6), (-.46, 1.0, .95), (.2, 1.0, 1.0), (.74, .8, .95), (1.0, .5, .55))], snap), boot)
    if shaft:
        e.lay(name, rod(e, g(-.3, 0, .8), g(-.3, 0, shaft), ((0, thick[1] * 1.05), (1, thick[1] * 1.16)), snap, n=10), boot)


def arm(e, pose, side, sleeve, hand, cuff=None, thick=(1.4, 1.3), big=1.4):
    a, el, w = pose.arm(side)
    name, snap = f'{SIDE[side]} arm', e.chest_snap
    e.lay(name, rod(e, a, el, ((-.1, thick[0]), (1.05, thick[1])), snap, n=10), sleeve)
    d = max(.1, math.dist(el, w))
    e.lay(name, rod(e, el, w, ((-.08, thick[1]), (.5, thick[1]), (.55, thick[1] * (1.18 if cuff else 1)), (1, thick[1] * (1.12 if cuff else .9))), snap, n=10), lambda s: (cuff or sleeve)(s) if s.t > .55 * d else sleeve(s))
    e.lay(f'{SIDE[side]} hand', ball(e, pose.palm(side), big, snap, n=10), hand)


def pad(e, pose, side, big, paint, out=.5, up=.9):
    """What it has on a shoulder."""
    q = pose.chest()(pose.build.shoulder[0], side * (pose.build.shoulder[1] + out), pose.build.shoulder[2] + up)
    e.lay(f'{SIDE[side]} pad', ball(e, q, big, e.chest_snap, n=12, f=pose.chest()), paint)


# ---- the head: it turns by eighths, so in each view it is always the same drawing
def head_frame(e, pose):
    """The head as this view shows it, and which eighth of a turn from us it looks: 0 at us, 1 to 3 to our right, 4 away, -1 to -3 to our left."""
    f = pose.head()
    a = math.degrees(math.atan2(f.f[1], f.f[0])) - e.v.yaw
    if abs(f.f[2]) > .94:
        a = math.degrees(math.atan2(f.u[1], f.u[0])) - e.v.yaw
    k = near((a - 90) / 45)
    turn = (4 - k) % 8 - 4
    nod = near(math.degrees(math.asin(clamp(-f.f[2], -1, 1))) / 12)
    roll = near(math.degrees(math.asin(clamp(f.r[2], -1, 1))) / -9)
    return Frame(f.o).turned(yaw=e.v.yaw + 90 + 45 * k, pitch=12 * nod, roll=clamp(9 * roll, -90, 90)), turn if turn > -4 else 4


def skull(e, pose, big=4.2, paint=lambda s: 'v', flat_=1.0):
    e.head, e.facing = head_frame(e, pose)
    e.head_snap = e.spot(e.head.o)
    e.lay('head', loft(e, e.head, turned(*((flat_ * big * math.sin(math.radians(a)), max(.3, big * math.cos(math.radians(a)))) for a in (-80, -50, -20, 20, 50, 80)), n=16), e.head_snap), paint)


def worn(e, pose, at=(0, 0, 0)):
    """The frame of what it has on its head, or of where that lies now, and how it is pushed onto whole pixels."""
    if pose and 'hat' in pose.loose:
        return fallen(e, pose, 'hat')
    return Frame(e.head(*at), e.head.f, e.head.r, e.head.u), e.head_snap


def hat(e, rings, paint, at=(0, 0, 0), part='hat', caps=True, inside=False, pose=None):
    f, snap = worn(e, pose, at)
    e.lay(part, loft(e, f, rings, snap, caps=caps, inside=inside), paint)


def fallen(e, pose, what):
    """Something that has come off it. pose.loose[what]: (f, x, y, z, yaw, pitch, roll): so far ahead of where it stood, then so far aside in the picture (to where its right hand shows), towards us, up; and how it
    lies, seen by us: from every side it shows the same face."""
    f, x, y, z, yaw, pitch, roll = pose.loose[what]
    g = Frame(aside(e, f, x, y, z)).turned(yaw=e.v.yaw + 90 + yaw, pitch=pitch, roll=roll)
    return g, e.spot(g.o)


def aside(e, f, x, y, z):
    v = e.v
    x *= -1 if v.s < -.3 or v.s < .3 and v.c < 0 else 1
    return f + x * v.c - y * v.s, x * v.s + y * v.c, z


# where its eyes are, from the middle of its skull, for each turn of its head: the top left pixel of each (across, up)
SPOTS = {0: ((-3, 0), (1, 0)), 1: ((-1, 0), (3, 0)), 2: ((2, 0),)}
LOOKS = {'open': ('ih', 'hg'), 'low': ('hh',), 'shut': ('gg',), 'wide': ('ji', 'ih', 'hg'), 'hurt': ('h.', '.h')}


def eyes(e, pose, spots=SPOTS, looks=LOOKS, drop=0, on=('head',), part='head'):
    """Two embers, two pixels by two; from the side there is one. Flared (glow) they are a row higher, and white-hot."""
    k = abs(e.facing)
    if k > 2 or pose.eyes == 'none':
        return
    rows = looks[pose.eyes]
    x, z = e.px(e.head.o)
    x, z = near(x + e.head_snap[0]), near(z + e.head_snap[1]) - drop
    nod = clamp(near(-e.head.f[2] * 5), -1, 2)
    for n, (dx, dz) in enumerate(spots[k]):
        dx = -dx - len(rows[0]) if e.facing < 0 else dx
        lit = [r[::-1] if e.facing < 0 else r for r in rows]
        e.stamp((x + dx, z + dz - nod + (len(rows) > 2)), lit, part, on)


# ---- smoke that comes off it
def wisps(e, pose, roots, part='wisp', ink='bc', reach=5.0, wide=3.0):
    """Licks of smoke. roots: (where from, which way in degrees in the picture, how long, its beat); the wind bends them."""
    p = Part(e.cv, part)
    v, w = e.v, pose.wind
    ax, az = w[0] * v.c + w[1] * v.s, w[2] + DEPTH * (w[0] * v.s - w[1] * v.c)
    for q, deg, long, beat in roots:
        x, z = e.px(q)
        s = math.sin(TAU * (pose.flow + beat))
        tx, tz = math.cos(math.radians(deg)) + 1.4 * ax, math.sin(math.radians(deg)) + 1.4 * az
        a = math.degrees(math.atan2(tz, tx)) + 9 * s
        p.fill(lick(x, z, a, reach * long * (1 + .16 * s), wide, 26 * s), ink[0])
        p.tone(lick(x, z, a, reach * long * .6, wide * .6, 26 * s), ink[1])
    if p.mask.getbbox():
        d = min(e.far(q) for q, *_ in roots) - 6
        e.pen(part, p.tidy(), lambda a, b: d)


STAR = ('.i..', 'ijj.', '.jji', '..i.'), ('i..i', '.jj.', '.jj.', 'i..i'), ('..i.', '.jji', 'ijj.', '.i..')


def spark(e, q, n, part='spark'):
    """A burning end: white-hot, and its rays are others in each drawing."""
    x, y = (near(v) for v in e.px(q))
    for j, row in enumerate(STAR[int(n) % 3]):
        for i, ch in enumerate(row):
            if ch != '.':
                e.at[x - 2 + i, y + 2 - j] = e.far(q) + 40, ch, part, True


# ---- what it holds
def across(e, way):
    """The way that is square to `way` in the picture."""
    q = cross(way, unit((-e.v.s, e.v.c, .5)))
    return unit(q) if dot(q, q) > .02 else (0.0, 0.0, 1.0)


def grip_of(e, pose, side=1):
    """The middle of its fist, how it is pushed onto whole pixels, and the places along what it holds."""
    q, way = pose.palm(side), pose.points(side)
    what = 'held' if side > 0 else 'left held'
    if what in pose.loose:
        f, x, y, z, a, flat_ = pose.loose[what]     # a: the way it points in the picture; flat: whether it lies on the ground
        q, o = aside(e, f, x, y, z), aside(e, 0, 1, 0, 0)
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        way = unit(tuple(c * p + (s / DEPTH * w if flat_ else 0) for p, w in zip(o, (e.v.s, -e.v.c, 0))) if flat_ else (c * o[0], c * o[1], s))
    return e.spot(q), (lambda d: tuple(p + d * x for p, x in zip(q, way))), way, across(e, way)


def blade(e, a, way, g, long, wide, snap, part='held', ink='pm', tip=.82, core=None):
    """Two edges and a ridge between them: one half in the light, one not. core: what glows along its middle."""
    n = unit(cross(g, way))
    if n[2] * .5 - n[0] * e.v.s + n[1] * e.v.c < 0:
        n = tuple(-v for v in n)
    rows = [[(.5, 0, t), (0, k * wide, t), (-.5, 0, t), (0, -k * wide, t)] for t, k in ((0, 1), (long * .5, 1), (long * tip, .92), (long, .14))]
    lit = 1 if g[2] * .7 - (g[0] * e.v.c + g[1] * e.v.s) * .6 > 0 else -1
    e.lay(part, loft(e, Frame(a, n, g, way), rows, snap, hard=True), lambda s: core if core and abs(s.p[1]) < .34 and s.t < .8 * long else ink[0] if s.p[1] * lit > .05 else ink[1])


def sword(e, pose, long=9.5, wide=1.25, bar=2.2, ink='pm', guard='CDE', wound='wy', side=1, core=None):
    snap, at, way, g = grip_of(e, pose, side)
    part = 'held' if side > 0 else 'left held'
    e.lay(part, rod(e, at(-2.4), at(1.4), ((0, .95), (.25, .7), (1, .7)), snap, n=8), lambda s: wound[s.light > .3])
    m = at(1.7)
    e.lay(part, rod(e, tuple(p - bar * x for p, x in zip(m, g)), tuple(p + bar * x for p, x in zip(m, g)), ((0, .7), (1, .7)), snap, n=8), lambda s: guard[(s.light > -.1) + (s.light > .5)])
    blade(e, at(2.2), way, g, long, wide, snap, part, ink, core=core)


def staff(e, pose, long, back, paint, thick=.62, part='held', side=1):
    """A pole: so far on from the fist, and so far back from it."""
    snap, at, way, g = grip_of(e, pose, side)
    e.lay(part, rod(e, at(-back), at(long), ((0, thick), (1, thick)), snap, n=8), paint)
    return snap, at, way, g


def bent(e, at, g, points, thick, snap, paint, part='held'):
    """Something thin and bent at the end of what it holds: points (along it, across it), so thick at each."""
    e.lay(part, hose(e, [tuple(p + c * q for p, q in zip(at(d), g)) for d, c in points], thick, unit(cross(g, tuple(b - a for a, b in zip(at(0), at(1))))), snap, n=8), paint)


def sickle(e, pose, big=3.9, ink='pnm', part='held', side=1):
    """A short handle, and a blade like the moon, that curls away from whoever has it."""
    snap, at, way, g = staff(e, pose, 2.2, 1.6, WOOD, .75, part, side)
    if part not in pose.loose:
        a, b = e.px(at(2.0)), e.px(tuple(p + big * q for p, q in zip(at(2.0), g)))
        if (b[0] - a[0]) * (a[0] - e.px(pose.chest().o)[0]) + .4 * (b[1] - a[1]) < 0:
            g = tuple(-q for q in g)
    arc = [(2.0 + big * math.cos(math.radians(a)), big + big * math.sin(math.radians(a))) for a in (-90, -55, -20, 15, 50, 85, 115)]
    bent(e, at, g, arc, [.9, 1.05, 1.15, 1.1, .95, .7, .25], snap, lambda s: ink[0] if s.light > .25 else ink[1] if s.light > -.35 else ink[2], part)


def snuffer(e, pose, long=14.5, back=7.4, big=3.2, part='held', side=1):
    """A lamplighter's pole with a brass bell at its end, that goes over a flame and puts it out. It hangs with its mouth down, or looks where pose.mouth has it (ahead, to its right, up)."""
    snap, at, way, g = staff(e, pose, long, back, lambda s: WOOD(s, -.05), .62, part, side)
    fwd = pose.ground().way(1, 0, 0)
    flat_ = unit((way[0], way[1], 0)) if math.hypot(way[0], way[1]) > .5 else fwd
    down = pose.ground().way(*pose.mouth) if pose.mouth else (0, 0, -1)
    down = unit(tuple(d - .1 * v for d, v in zip(down, pose.lag(1.2, lambda p: p.palm(side), 4))))
    tip = at(long)
    o = tuple(p + 2.2 * q for p, q in zip(tip, flat_)) if not pose.mouth else at(long + .8)
    if not pose.mouth:
        e.lay(part, hose(e, [tip, tuple(p + 1.2 * q + (.8 if i == 2 else 0) for i, (p, q) in enumerate(zip(tip, flat_))), o], [.62] * 3, across(e, flat_), snap, n=8), lambda s: 'D' if s.light > .2 else 'C')
    r = unit(cross(down, fwd if abs(dot(down, fwd)) < .9 else (0, 0, 1)))
    f = Frame(o, cross(r, down), r, down)
    e.lay(part, loft(e, f, turned((-.3, .6), (.3, 1.5), (1.4, big * .62), (2.9, big * .78), (3.9, big), (4.5, big * 1.04), n=18), snap), lambda s: 'B' if s.cap > 0 else 'E' if s.t > 3.9 and s.light > .3 else BRASS(s, .06))


def gaff(e, pose, long=11.5, back=6.0, part='held', side=1):
    """A fisher's pole with a spike and a hook."""
    snap, at, way, g = staff(e, pose, long, back, lambda s: WOOD(s, -.05), .62, part, side)
    tone = lambda s: 'p' if s.light > .2 else 'n'
    if part not in pose.loose:                      # (the hook looks away from him)
        a, b = e.px(at(long)), e.px(tuple(p + 4 * q for p, q in zip(at(long), g)))
        if (b[0] - a[0]) * (a[0] - e.px(pose.chest().o)[0]) < 0:
            g = tuple(-q for q in g)
    e.lay(part, rod(e, at(long - .6), at(long + 3.2), ((0, .95), (.4, .7), (1, .3)), snap, n=8), tone)
    bent(e, at, g, [(long - .2, 0), (long + 1.6, 1.4), (long + 2.0, 3.2), (long + .8, 4.7), (long - 1.2, 4.9), (long - 2.4, 3.9)], [.55, .6, .62, .6, .5, .25], snap, tone, part)


def feather(e, pose, long=12.5, wide=1.9, bend=1.6, tone='IHG', stain='Pb', part='held', side=1):
    """A quill as long as a sabre: bent, two tones to either side of its shaft, split here and there, its end soaked with ink."""
    snap, at, way, g = grip_of(e, pose, side)
    e.lay(part, rod(e, at(-3.0), at(2.2), ((0, .35), (.4, .7), (1, .6)), snap, n=8), lambda s: stain[1] if s.t < 1.2 else tone[1])
    n = unit(cross(g, way))
    if n[2] * .5 - n[0] * e.v.s + n[1] * e.v.c < 0:
        n = tuple(-v for v in n)
    rows = [(0, .3), (.12, .8), (.3, 1.0), (.55, .96), (.78, .74), (.93, .4), (1.0, .08)]
    c = lambda k: bend * (k * k - .3 * k)
    lit = 1 if g[2] * .7 - (g[0] * e.v.c + g[1] * e.v.s) * .6 > 0 else -1

    def paint(s):
        k = s.t / long
        y = s.p[1] - c(k)
        if (abs(k - .42) < .035 and y > .5) or (abs(k - .66) < .035 and y < -.5):
            return None
        if k > .84 + .05 * math.sin(3 * y):
            return stain[0] if y * lit > 0 else stain[1]
        return tone[2] if abs(y) < .3 else tone[0] if y * lit > 0 else tone[1]
    e.lay(part, loft(e, Frame(at(1.6), n, g, way), [[(.4, c(k), k * long), (0, c(k) + w * wide, k * long), (-.4, c(k), k * long), (0, c(k) - w * wide, k * long)] for k, w in rows], snap, hard=True), paint)


def pool(e, big, paint, part='pool', at=(0, 0), wave=0.0, flow=0.0):
    """What stands on the ground under it: a flat, uneven pool."""
    edge = lambda k, z: [(at[0] + big * k * (1 + wave * math.sin(3 * a + TAU * flow)) * math.cos(a), at[1] + big * k * (1 + wave * math.sin(3 * a + TAU * flow)) * math.sin(a), z) for a in (TAU * i / 24 for i in range(24))]
    e.lay(part, loft(e, Frame(), [edge(1, .02), edge(.98, .1), edge(.86, .22)], (0, 0)), paint)


def shield(e, pose, outline, rows, paint, off=1.9, side=-1):
    """On its arm: its face looks `off` (to its right, up). outline(k): its edge, k times as large; rows: (how far before it, k)."""
    _, el, w = pose.arm(side)
    face = pose.points(side)
    r = unit(cross((0, 0, 1), face))
    u = cross(face, r)
    o = mix(el, w, .6)
    f = Frame(tuple(p + off * q for p, q in zip(o, face)), r, u, face)
    if 'shield' in pose.loose:
        g, _ = fallen(e, pose, 'shield')
        f = Frame(g.o, g.f, g.r, g.u)               # (its face is up when nothing is said)
    e.lay('shield', loft(e, f, [[(x, y, t) for x, y in outline(k)] for t, k in rows], e.spot(f.o)), paint)


def heater(w=3.7, up=3.2, down=5.4):
    """A knight's shield: straight on top, round at its sides, and it runs down to a point."""
    side = [(w, up), (w * 1.04, up * .2), (w * .94, -down * .3), (w * .7, -down * .6), (w * .36, -down * .86)]
    full = side + [(0, -down)] + [(-x, y) for x, y in side[::-1]] + [(-w * .5, up * 1.02), (0, up * 1.06), (w * .5, up * 1.02)]
    return lambda k: [(x * k, y * k) for x, y in full[::-1]]


def disc(big, n=20):
    return lambda k: [(big * k * math.cos(TAU * i / n), big * k * math.sin(TAU * i / n)) for i in range(n)]


# ---- all of it together
def by_sight(at, names):
    """The parts, back to front: each where the fewest of its neighbours in the picture lie wrong: under what is nearer than it is where they touch, over what is farther."""
    over = {}
    for (x, y), (d, _, part, _) in at.items():
        for q in ((x + 1, y), (x, y + 1), (x + 1, y + 1), (x + 1, y - 1)):
            o = at.get(q)
            if o and o[2] != part:
                k = (part, o[2]) if d > o[0] else (o[2], part)
                over[k] = over.get(k, 0) + 1
    out = []
    for turn in range(3):
        for n in names:
            home = out.index(n) if n in out else len(out)
            if n in out:
                out.remove(n)
            wrong = lambda i: (sum(over.get((m, n), 0) for m in out[:i]) + sum(over.get((n, m), 0) for m in out[i:]), abs(i - home))
            out.insert(min(range(len(out) + 1), key=wrong), n)
    return out


THINGS = 'hat', 'shield', 'held', 'left held'
PALE = {'open': ('VR', 'RQ'), 'low': ('QQ',), 'shut': ('PP',), 'wide': ('VV', 'VR', 'RQ'), 'hurt': ('R.', '.R')}          # the eyes of what the Book has touched


def noise(x, y):
    """0 to 1, the same for the same place always, in soft patches of three pixels."""
    def at(i, j):
        n = (i * 374761393 + j * 668265263) & 0xFFFFFFFF
        n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
        return ((n ^ (n >> 16)) & 1023) / 1023
    u, w = x / 3.0, y / 3.0
    i, j = math.floor(u), math.floor(w)
    a, b = u - i, w - j
    return (at(i, j) * (1 - a) + at(i + 1, j) * a) * (1 - b) + (at(i, j + 1) * (1 - a) + at(i + 1, j + 1) * a) * b


def burning(at, k):
    """Where the fire has eaten the smoke already: from the outside in, and in patches."""
    left, out = set(at), set()
    if not left:
        return out
    deep, ring_, n = {}, left, 0
    while ring_:                                    # how far inside it each place lies
        n += 1
        rim = {q for q in ring_ if any((q[0] + i, q[1] + j) not in ring_ for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
        deep.update(dict.fromkeys(rim, n))
        ring_ = ring_ - rim
    return {q for q in left if deep[q] / n * .5 + noise(*q) * .5 < k}


LEAST = (3, 'fedcba'), (3, 'utsrq'), (3, 'zyxw'), (2, 'pnmlk'), (2, 'EDCB'), (2, 'IHGF'), (3, 'ONMLKJ'), (2, 'VUTS'), (3, 'ZYXW'), (3, '4321'), (3, '8765')


def parts(kind, name, pose, cv=None, keep=None):
    """One drawing of one of them: its parts, back to front."""
    pose = staged(name, pose)
    pose.build = kind.BUILD
    for p in pose.before:
        p.build = kind.BUILD
    e = Eye(cv or canvas(), EYES[name])
    if pose.melt:
        body = Eye(e.cv, e.v)
        kind.draw(body, pose)
        body.close()
        e.things = getattr(kind, 'THINGS', THINGS)
        e.burnt = frozenset(burning({q for q, a in body.at.items() if a[2] not in e.things}, pose.melt))
    kind.draw(e, pose)
    e.close()
    if pose.melt:                                   # its edge is on fire
        for q in [q for q, a in e.at.items() if a[2] not in e.things]:
            open_ = sum((q[0] + i, q[1] + j) not in e.at for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if open_:
                d, _, part, _ = e.at[q]
                e.at[q] = d, 'j' if open_ > 1 else 'i', part, True
    if keep is not None:
        keep.update(at=dict(e.at), pose=pose, eye=e)
    order = by_sight(e.at, list(dict.fromkeys(a[2] for a in e.at.values())))
    v = e.v
    far = 'left' if v.c > .3 else 'right' if v.c < -.3 else None
    on = e.parts(order, {f'{far} {n}' for n in ('leg', 'arm', 'hand', 'pad')})
    for n, edge in (('wisp', 'a'), ('spark', 'g'), ('string', '')):
        if n in on:
            on[n].edge = edge
    if pose.melt:
        for n in on:
            if n not in e.things and n != 'string':
                on[n].edge = 'h'
    return [on[n] for n in order if on[n].mask.getbbox()]


def layers(kind, name, pose, least=LEAST):
    got = compose(parts(kind, name, pose), DARK, seal=4, shade='o', least=least)
    solid = Image.new('L', got[0][1].size)
    for _, _, mk in got:
        solid = ImageChops.lighter(solid, mk)
    for patch in pinholes(solid, 3):
        for x, y in patch:
            ink, mk = next((ink, mk) for _, ink, mk in got[::-1] if any(mk.getpixel((x + i, y + j)) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))))
            ink.putpixel((x, y), ord('o'))
            mk.putpixel((x, y), 255)
    return got


def ink(kind, name, pose):
    return flat(layers(kind, name, pose), {**PAL, **getattr(kind, 'PAL', {})})
