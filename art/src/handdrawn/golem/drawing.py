"""How the Cinder Golem is drawn. All of it is solids laid out once (lib/plate.py) and seen from all eight sides (scorpion/drawing.Eye). Black iron is dull: a few flat
tones, a lighter edge where a plate begins, bands and rivets, and rust-red on every side that looks to its own fire. In the joints glows slag, brightest where one looks right
into it. Its eyes, the bars of its grate and what is in the air are placed by the pixel."""
import math

from handdrawn.scorpion import drawing as glass
from handdrawn.sentinel.drawing import spot
from lib.pen import AROUND, Canvas, Part, compose, curve, flat, patches, ribbon
from lib.plate import Frame, along, cross, dot, look, ring, step, turned, unit

from .palette import DARK, PAL
from .skeleton import DEPTH, MOUTH, STACK, clamp, heading, mix, near

W, H, CX, GY = 208, 176, 104, 128                   # the cell, its middle and the ground row under it
TAU = math.tau
SIDE = {1: 'right', -1: 'left'}
HOT = 'BCDEFGHI'


def canvas():
    return Canvas(W, H, CX, GY)


class Eye(glass.Eye):
    dark = DARK
    deep = dict(zip('gfedcbsrq5432', 'edcbbarqp4321'))

    def depth(self, q):
        return -self.v.s * q[0] + self.v.c * q[1] + DEPTH * q[2]


def loft(e, f, rings, snap=None, caps=True, hard=True, placed=None, inside=False):
    return look(e.v, f, rings, DEPTH, spot(e.v, f.o) if snap is None else snap, hard=hard, caps=caps, placed=placed, inside=inside)


def rod(e, a, b, rows, snap, front=(1, 0, 0), n=10, hard=False):
    """A limb from a to b: rows of (how far along, 0 to 1, how thick)."""
    d = math.dist(a, b)
    return loft(e, along(a, b, front), turned(*((t * d, r) for t, r in rows), n=n), snap, hard=hard)


def ball(e, q, big, snap):
    return loft(e, Frame(q), turned(*((big * math.sin(math.radians(a)), max(.3, big * math.cos(math.radians(a)))) for a in (-80, -52, -24, 0, 24, 52, 80)), n=12), snap, hard=False)


def lying(f):
    """The same frame, its rings along the way it points: their 0 degrees is up, their 90 its left."""
    return Frame(f.o, f.u, tuple(-q for q in f.r), f.f)


# ---- iron, and what shines on it
IRON = -.12, .3, .68, .9


def glow(e, pose, f, s):
    """How much of its own fire falls there: from the grate."""
    if pose.fire <= .05:
        return 0
    c = pose.chest()
    m = c(MOUTH[0] + 5, MOUTH[1], MOUTH[2])
    q = f(*s.p)
    to = tuple(a - b for a, b in zip(m, q))
    d = math.sqrt(dot(to, to))
    v = e.v
    n = tuple(s.n[0] * a + s.n[1] * u + s.n[2] * t for a, u, t in zip((v.c, v.s, 0), (0, 0, 1), (-v.s, v.c, 0)))
    return pose.fire * max(0, dot(n, to) / max(1, d)) / (1 + (d / 20) ** 2)


def lighter(px, cells, least=5):
    """These bits are a tone lighter: an edge that catches the light. A few of them alone are dirt."""
    for line in patches(cells, AROUND):
        if len(line) >= least:
            for q in line:
                if px[q] in 'abcde':
                    px[q] = 'bcdef'['abcde'.index(px[q])]


def iron(e, pose, f, seen, dim=0, at=IRON, line=True):
    """The tone of each bit of a plate. line: a facet that looks to the light has a lighter edge where it begins."""
    out, edge = {}, set()
    for q, s in seen.items():
        k = step(s.light, *at) - dim
        x, y = q
        if line and s.light > .2 and any(o and dot(o.n, s.n) < .93 for o in (seen.get((x, y + 1)), seen.get((x - 1, y)))):
            edge.add(q)
        w = glow(e, pose, f, s)
        out[q] = 'pqrs'[step(w, .28, .44, .66)] if w > .17 and k < 4 else 'abcdef'[clamp(k, 0, 5)]
    lighter(out, edge)
    return out


def slag(heat, dim=0):
    """What glows in a joint."""
    def tone(s):
        k = heat * (3.1 + 1.0 * step(s.n[2], .55, .86)) - (s.n[1] < -.4)
        return HOT[clamp(int(k) - dim, 0, 7)]
    return tone


def rivets(px, seen, at, every, band, start=0.0):
    """A row of them round a plate at height `at`: a light dot, and its shade under it."""
    best = {}
    for q, s in seen.items():
        if s.cap or abs(s.t - at) > 1.0:
            continue
        i = round((s.a - start) / every)
        off = abs((s.a - start) - i * every) * band / 57.3
        if off < .9 and s.n[2] > .25:
            key = i % round(360 / every)
            w = off + abs(s.t - at)
            if key not in best or best[key][0] > w:
                best[key] = w, q
    for _, (x, y) in best.values():
        if px.get((x, y), 'o') in 'abcd':
            px[x, y] = 'bcdef'['abcd'.index(px[x, y]) + 1]
            if px.get((x, y - 1), 'o') in 'bcd':
                px[x, y - 1] = 'abc'['bcd'.index(px[x, y - 1])]


# ---- its body: the hips, the furnace, the yoke, the chimney
BELLY = turned((-2, 9, 8, 10), (.4, 13.8, 11.4, 14.6), (5.4, 17.6, 13.4, 17.8), (11.4, 19, 14.4, 19.2), (17.6, 17.8, 14.4, 18.4), (22.6, 14.8, 13, 16.6), n=28)
HIPS = turned((-7, 6, 6, 8.4), (-4.6, 9.4, 9.2, 12.6), (0, 10.8, 10.4, 14.2), (3, 9.6, 9.6, 12.4), n=8)
YOKE = [ring(t, a, b, c, n=12, square=q) for t, a, b, c, q in ((22.6, 13.4, 12.4, 17, 0), (26, 17, 14.6, 23, .1), (33, 16.4, 16, 26, .14), (38.4, 11.6, 13.4, 20.6, .1), (41, 7.4, 10.4, 13, 0))]


def body(e, pose):
    h, c = pose.hips(), pose.chest()
    snap = spot(e.v, c.o)
    seen = loft(e, h, HIPS, spot(e.v, h.o))
    e.lay('hips', seen, iron(e, pose, h, seen, 1))
    b = pose.breath
    rings = [[(x * (1 + .05 * b), y * (1 + .05 * b), z) for x, y, z in r] for r in BELLY]
    seen = loft(e, c, rings, snap, hard=False)
    px = iron(e, pose, c, seen, line=False)
    for q, s in seen.items():                       # two bands hold it together, and the seams of its plates run between them
        if s.cap:
            continue
        ch = px[q]
        if 1.8 <= s.t < 4.4 or 18.4 <= s.t < 21:
            px[q] = 'bcdef'['abcde'.index(ch)] if ch in 'abcde' else ch
        elif .8 <= s.t < 1.8 or 17.4 <= s.t < 18.4:
            px[q] = 'oab'['bcd'.index(ch)] if ch in 'bcd' else 'o' if ch == 'a' else ch
        elif min(abs(abs(s.a) - a) for a in (58, 122, 180)) < 2.6:
            px[q] = 'aab'['bcd'.index(ch)] if ch in 'bcd' else ch
    rivets(px, seen, 3.1, 30, 17, 15)
    rivets(px, seen, 19.7, 30, 17, 15)
    e.lay('belly', seen, px)
    grate(e, pose, c, snap)
    seen = loft(e, c, [ring(20.4, 13.6, 12.4, 15.6, n=20), ring(23.8, 13.6, 12.4, 15.6, n=20)], snap, hard=False)
    e.lay('belly', seen, slag(pose.heat))           # (its waist is a joint, too)
    seen = loft(e, c, YOKE, snap)
    px = iron(e, pose, c, seen)
    rivets(px, seen, 28, 30, 20, 0)
    for q, s in seen.items():                       # whoever made it has put a mark on its back
        k = math.hypot(s.p[1], (s.t - 31.4) * 1.05)
        if not s.cap and abs(s.a) > 90 and (abs(abs(s.p[1]) + abs(s.t - 31.4) - 4.6) < .75 or k < 1):
            px[q] = HOT[clamp(int(3.2 * pose.heat), 1, 5)]
    e.lay('yoke', seen, px)
    stack(e, pose, c, snap)


def arch(w, h, t, n=6):
    """A door's outline: straight up, and round over the top. In its plane: up, to its left."""
    r = w
    pts = [(-h, r)] + [(h - r + r * math.sin(math.pi * i / n), r * math.cos(math.pi * i / n)) for i in range(n + 1)] + [(-h, -r)]
    return [(x, y, t) for x, y in pts]


def fire(u, side, k):
    """The embers behind the grate: white-hot low in the middle, darker up and out."""
    v = 2.4 + 2.6 * k + 1.7 * (-u / 8) - abs(side) / 5.5
    return HOT[clamp(int(v), 1, 7)]


def grate(e, pose, c, snap):
    """The door of its furnace: a frame, two bars, and what glows behind them; or the door swung open, and nothing before the heat."""
    out = MOUTH[0] + .72 * max(0, pose.breath)       # (the belly takes it along as it swells)
    g = lying(c.turned((out - 2.4, 0, MOUTH[2]), pitch=0))
    seen = loft(e, g, [arch(9.6, 9.8, 0), arch(9.6, 9.8, 4.4), arch(8.8, 9, 5.2)], snap)
    px = iron(e, pose, g, seen, 0)
    for q, s in seen.items():
        if s.cap == 1:
            u, l = s.p[0], s.p[1]
            if u < -6.6 or abs(l) > 6.8 or u > 6.8 - .075 * l * l:
                px[q] = 'e' if l > 5 or u > 5 else 'c'
            elif pose.door < .5 and 1.5 < abs(l) < 3.5:
                px[q] = 'a'
            else:
                px[q] = fire(u, l, pose.fire) if pose.fire > .05 else 'B'
    e.lay('grate', seen, px)
    if pose.door > 0:                               # its wing, hinged on its right
        w = c.turned((out + 2.8, 8.6, MOUTH[2]), yaw=-90 + 118 * pose.door)
        seen = loft(e, Frame(w(0, 0, 0), w.u, tuple(-q for q in w.r), w.f), [[(x, y, t) for x, y, _ in arch(1.1, 8.8, 0, 2)] for t in (.4, 14.6)], snap)
        e.lay('grate', seen, iron(e, pose, w, seen))


def stack(e, pose, c, snap):
    """Its chimney: a pipe, two rings round it, and a glow in its mouth."""
    a, b = c(*STACK[0]), c(*STACK[1])
    d = math.dist(a, b)
    f = along(a, b)
    seen = loft(e, f, turned((0, 5.4), (d * .5, 5), (d * .8, 4.8), (d * .81, 6.2), (d, 6.6), n=12), snap, hard=False)
    px = iron(e, pose, f, seen, line=False)
    for q, s in seen.items():
        if s.cap == 1:
            r = math.hypot(s.p[0], s.p[1])
            px[q] = 'e' if r > 5 else 'o' if r > 3 or pose.fire < .1 else HOT[clamp(int(2 + 2 * pose.fire), 2, 5)]
        elif not s.cap and (d * .3 < s.t < d * .3 + 2.4):
            px[q] = 'bcdef'['abcde'.index(px[q])] if px[q] in 'abcde' else px[q]
        elif not s.cap and (d * .3 - 1 < s.t <= d * .3 or d * .8 - 1.2 < s.t < d * .8):
            px[q] = 'a'
    e.lay('chimney', seen, px)


# ---- its helmet: a dwarf's, with a bar down over the nose and a beard of iron
HELM = [ring(t, a, b, c, n=8) for t, a, b, c in ((-3, 6.4, 7, 6.8), (0, 8, 8.2, 8.4), (6.4, 8.6, 8.8, 9.2), (10.4, 7.8, 8, 8.4), (14, 4.8, 5, 5.4), (15.4, 1.6, 1.8, 2))]
SLOT = 3.4, 7.4                                     # so high its eyes look out


def head(e, pose):
    f, c = pose.helm(), pose.chest()
    snap = spot(e.v, f.o)
    e.helm_snap = snap
    lay = e.lay
    if pose.rise < -6:                              # driven into its shoulders: there is only what stands out over their rim
        def lay(name, seen, px):
            seen = {q: s for q, s in seen.items() if glass.high(q[1], s.near) > c(6, 0, 38.4)[2]}
            e.lay(name, seen, {q: ch for q, ch in px.items() if q in seen} if isinstance(px, dict) else px)
    seen = loft(e, f, HELM, snap)
    px = iron(e, pose, f, seen)
    for q, s in seen.items():
        if s.cap:
            continue
        if SLOT[0] <= s.t < SLOT[1] and abs(s.a) < 66:
            px[q] = 'o'
        elif SLOT[1] <= s.t < SLOT[1] + 2 and abs(s.a) < 78:
            px[q] = 'e' if s.light > .1 else 'd'     # its brow
        elif abs(s.a) > 90 and 2.2 <= s.t < 3.4:
            px[q] = 'a'
    lay('head', seen, px)
    seen = loft(e, f.turned((8.2, 0, 0)), [[(x, y, t) for x, y in ((1.6, -1.1), (1.6, 1.1), (-1, 1.3), (-1, -1.3))] for t in (1.6, 9.4)], snap)
    lay('head', seen, iron(e, pose, f, seen))
    crest = f.turned((0, 0, 0))
    seen = loft(e, Frame(crest.o, crest.u, tuple(-q for q in crest.r), crest.f), [[(up + d, y, t) for d, y in ((-3, 1.1), (1.3, .9), (1.3, -.9), (-3, -1.1))] for t, up in ((-9, 7), (-7.4, 11), (-3, 14.6), (3, 14.6), (7.4, 11.4), (9, 8.6))], snap)
    lay('head', seen, iron(e, pose, f, seen))
    j = f.turned((5 + 1.4 * pose.jaw, 0, 2.4 - 4.4 * pose.jaw), pitch=pose.jaw * 12)
    if pose.jaw > .05:
        seen = loft(e, f, [ring(t, 8.4, 4, 7.4, n=12) for t in (-3.4, 3.4)], snap, hard=False)
        lay('head', seen, lambda s: (HOT[clamp(int(4.4 + 1.6 * pose.fire - abs(s.a) / 40), 3, 7)] if abs(s.a) < 62 else None) if not s.cap else None)
    for r, wide, long in ((-6.1, 1.9, 7.6), (6.1, 1.9, 7.6), (-3.1, 1.9, 11.4), (3.1, 1.9, 11.4), (0, 2.0, 15)):     # the beard: five tongues of it, the middle one the longest
        g = j.turned((3.9 - abs(r) * .42, r, 0), roll=-r * 1.2)
        rows = [(0, 2.2, wide), (-long * .55, 3.2, wide), (-long * .84, 2.2, wide * .86), (-long, .8, .6)]
        seen = loft(e, g, [[(d, -w, t), (d, w, t), (-1.4, w, t), (-1.4, -w, t)] for t, d, w in rows[::-1]], snap)
        px = iron(e, pose, g, seen, -1)
        for q, s in seen.items():
            if not s.cap and wide - 1.0 < s.p[1] < wide - .02 and s.p[0] > .5:                            # dark between them
                px[q] = 'o'
        lay('head', seen, px)


LOOKS = {                                           # its right eye, seen from the front: rows from above, the side towards its nose on the right; '.' leaves the dark
    'lit': ('....', 'FHF.', 'EGE.'),
    'mad': ('D...', 'EGF.', '.EHF'),
    'wide': ('EGE.', 'GIG.', 'EGE.'),
    'shut': ('....', 'EDE.', '....'),
    'dizzy': ('G.G.', '.H..', 'G.G.'),
    'soft': ('.FF.', 'FIG.', 'EFE.'),
    'glad': ('.GG.', 'G..G', '....'),
    'out': ('....', '....', '....'),
}


def eyes(e, pose):
    """Two embers in the slot, one to each side of the bar."""
    f, v = pose.helm(), e.v
    snap = e.helm_snap
    if pose.rise < -6:
        return

    def put(k, ch, near_):
        it = e.at.get(k)
        if it and it[2] == 'head' and it[1] in 'oB' and it[0] <= near_ + 5:
            e.at[k] = it[0], ch, 'head', True
    for side in (1, -1):
        a = math.radians(34)
        q = f(8.2 * math.cos(a), side * 8.6 * math.sin(a), sum(SLOT) / 2)
        if v.near(*f.way(math.cos(a), side * math.sin(a), 0)[:2]) < .05:                           # that side of its face is turned away
            continue
        x, z = v.at(*q)
        x, z = near(x + snap[0]), near(z + snap[1])
        for j, row in enumerate(LOOKS[pose.eye]):
            for i, ch in enumerate(row if side > 0 else row[::-1]):
                if ch != '.':
                    put((x - 2 + i, z + 1 - j), ch, e.depth(q))


# ---- its legs
def leg(e, pose, side):
    a, knee, ankle, foot = pose.leg(side)
    name = f'{SIDE[side]} leg'
    g = pose.ground().turned(yaw=foot[4])
    snap = spot(e.v, ankle)
    seen = rod(e, a, knee, ((0, 6.4), (.5, 7), (.95, 6)), snap)
    e.lay(name, seen, iron(e, pose, along(a, knee), seen, 1, line=False))
    e.lay(name, ball(e, knee, 5.4, snap), slag(pose.heat, 1))
    f = along(ankle, knee, g.f)
    d = math.dist(ankle, knee)
    seen = loft(e, f, turned((-1.6, 8), (1.6, 8.4), (d * .55, 7.4), (d * .92, 6.4), n=8), snap)
    e.lay(name, seen, iron(e, pose, f, seen))
    s = Frame(ankle, g.f, g.r, g.u).turned(pitch=-foot[3])
    sole = [[(f_, r_ * k, t) for f_, r_ in ((12.4, -4.6), (12.4, 4.6), (8.6, 7.8), (-6.4, 7.8), (-8.4, 5), (-8.4, -5), (-6.4, -7.8), (8.6, -7.8))] for t, k in ((-ANKLE_, 1), (-1.4, 1), (1.4, .84))]
    seen = loft(e, s, sole, snap)
    px = iron(e, pose, s, seen)
    for q, w in seen.items():
        if not w.cap and w.p[0] > 9 and w.t < -.6 and abs(abs(w.p[1]) - 2.4) < .55:
            px[q] = 'a'                             # its toes
    e.lay(name, seen, px)


ANKLE_ = 4.6


# ---- its arms: a dome on the shoulder, slag, a bracer, and what it works with
def block(*steps):
    """Blocks on top of one another, each smaller, their corners cut: rows of (from, to, half as long, half as wide)."""
    out = []
    for a, b, f, r in steps:
        for u, k in ((a, 1), (b, .95)):
            c = 3.4 * k
            out.append([(x * k, y * k, u) for x, y in ((f, r - c), (f - c, r), (c - f, r), (-f, r - c), (-f, c - r), (c - f, -r), (f - c, -r), (f, c - r))])
    return out


DOME = block((-7.4, -1.6, 13, 12.4), (-1.5, 3.6, 10.8, 10.2), (3.7, 8, 8.2, 7.6))            # its shoulders are steps, as dwarves build


def arm(e, pose, side):
    a, el, w = pose.arm(side)
    name = f'{SIDE[side]} arm'
    snap = spot(e.v, w)
    c = pose.chest()
    e.lay(name, ball(e, a, 8, spot(e.v, a)), slag(pose.heat))
    seen = rod(e, a, el, ((.1, 5.4), (.5, 5.8), (.9, 5)), snap)
    e.lay(name, seen, iron(e, pose, along(a, el), seen, 1, line=False))
    e.lay(name, ball(e, el, 5.6, snap), slag(pose.heat))
    f = along(el, w)
    d = math.dist(el, w) - 5
    seen = loft(e, f, turned((.5, 5.4), (3, 7.2), (d * .55, 8), (d * .9, 6.8), (d, 6.2), n=10), snap)
    px = iron(e, pose, f, seen)
    for q, s in seen.items():
        if not s.cap and d * .72 < s.t < d * .72 + 1:
            px[q] = 'a'
    e.lay(name, seen, px)
    # the dome rides on its upper arm, half as far as that turns
    way = unit(tuple(q - p for p, q in zip(a, el)))
    out = unit(tuple(.95 * s + .75 * u - .42 * q for s, u, q in zip(c.way(0, side, 0), c.u, way)))
    g = along(tuple(p + 1.2 * o for p, o in zip(a, out)), tuple(p + 20 * o for p, o in zip(a, out)), c.f)
    seen = loft(e, g, DOME, spot(e.v, a))
    px = iron(e, pose, g, seen, line=False)
    lighter(px, {q for q, s in seen.items() if s.light > .2 and (not s.cap and any(k - 1.3 < s.t < k for k in (-1.6, 3.6, 8)) or s.cap and max(abs(s.p[0]) - 5.4, abs(s.p[1]) - 4.8) > 0)}, 7)
    e.lay(f'{SIDE[side]} dome', seen, px)
    (hammer if side > 0 else hand)(e, pose, snap)


def bar(rows):
    """Rings of a thing with four sides, along its length: rows of (where, its top, its foot, half as wide)."""
    return [[(a, w, t), (a, -w, t), (b, -w, t), (b, w, t)] for t, a, b, w in rows]


def anvil(e, pose, g, name='held', hot=0):
    """As London smiths have them: a horn, a step, the face, a heel that hangs over, a waist and a broad foot. g: where its foot stands; it lies across it."""
    f = Frame(g.o, g.u, g.f, tuple(-q for q in g.r))                                          # (its rings run along it, from the heel to the horn: up, forward)
    snap = spot(e.v, g.o)
    for rows in (bar(((-12, 4.4, 0, 8.6), (-10, 4.8, 0, 9), (8, 4.8, 0, 9), (10, 4.4, 0, 8.6))), bar(((-7.4, 10.4, 4.6, 5.4), (6, 10.4, 4.6, 5.4)))):
        seen = loft(e, f, rows, snap)
        e.lay(name, seen, iron(e, pose, f, seen))
    top = [(-19, 17.4, 12.4, 5), (-10, 17.4, 9.6, 6.6), (8.4, 17.4, 9.6, 6.6)]
    seen = loft(e, f, bar(top), snap)
    px = iron(e, pose, f, seen)
    for q, s in seen.items():                       # its face is worn bright
        if s.n[1] > .8 and s.p[0] > 17:
            px[q] = '3' if s.p[1] > -5 else '4'
    e.lay(name, seen, px)
    horn = [[(m + r * math.cos(TAU * i / 10), r * 1.0 * math.sin(TAU * i / 10), t) for i in range(10)] for t, m, r in ((8.4, 12.6, 4), (13, 12.9, 3.6), (18, 13.7, 2.4), (22, 14.7, .7))]
    seen = loft(e, f, horn, snap, hard=False)
    e.lay(name, seen, iron(e, pose, f, seen))


BLADE = 33.0                                        # how long a half-made sword is, before its tang


def sword(e, pose, g, name='held', heat=1.0, snap=None):
    """A half-made sword: a flat bar with a tang, no guard, no edge, and its point is only cut off askew. g: where it is held, forward along it."""
    f = Frame(g.o, g.r, g.u, g.f)
    rows = [[(w, d, t), (w, -d, t), (-w2, -d, t), (-w2, d, t)] for t, w, w2, d in ((-7, 1.2, 1.2, .9), (3.6, 1.4, 1.4, 1), (4, 3.4, 3.4, 1.2), (BLADE - 6, 3.6, 3.4, 1.2), (BLADE, -1.4, 3.2, 1))]
    seen = loft(e, f, rows, spot(e.v, g.o) if snap is None else snap)

    def tone(s):
        k = heat * (4.6 + 1.2 * min(1, s.t / 20)) + (1 if s.light > .5 else 0) - (1.4 if s.t < 3.8 else 0)
        return HOT[clamp(int(k), 2, 7)]
    e.lay(name, seen, tone)


def hammer(e, pose, snap):
    """A sledge: a block as long as its foot, banded, its two faces worn bright."""
    t = pose.tool(1)
    g = Frame(t.o, t.f, t.r, t.u)
    rings = [[(x, y, u) for x, y in ((k, c), (c, k), (-c, k), (-k, c), (-k, -c), (-c, -k), (c, -k), (k, -c))] for u, k, c in ((-15, 6.6, 4), (-13.4, 8.4, 5), (-8.4, 8.4, 5), (-7.6, 7, 4), (7.6, 7, 4), (8.4, 8.4, 5), (13.4, 8.4, 5), (15, 6.6, 4))]
    seen = loft(e, g, rings, snap)
    px = iron(e, pose, g, seen)
    for q, s in seen.items():
        if s.cap:
            far = max(abs(s.p[0]), abs(s.p[1]), (abs(s.p[0]) + abs(s.p[1])) * .74)
            px[q] = '1234'[step(s.light, -.2, .3, .72)] if far < 5.4 else '2345'[step(s.light, -.2, .3, .72)]
        elif abs(s.t) > 12.8:
            px[q] = '1234'[step(s.light, -.1, .4, .8)]
    e.lay('hammer', seen, px)


FINGERS = (-5.0, -6), (0, 0), (5.0, 6)              # where each begins across its palm, and how far it spreads


def held(e, pose):
    """What it has in its hands."""
    for what, *how in pose.held or ():
        if what == 'sword':
            az, el = how
            way = pose.ground().way(*heading(az, el))
            t = pose.tool(-1)
            side = unit(cross(way, (0, 0, 1))) if abs(way[2]) < .98 else pose.ground().r
            o = t(3.4, 0, 3.4)
            sword(e, pose, Frame(o, way, side, cross(side, way)), snap=spot(e.v, pose.arm(-1)[2]))
        elif what == 'chain':                       # up from its hand to what hangs above the picture: a link that faces us, a link from its edge
            o, v, snap = pose.tool(-1)(3, 0, 2), e.v, spot(e.v, pose.arm(-1)[2])
            to, over = (-v.s, v.c, 0), (v.c, v.s, 0)
            for i in range(16):
                f = Frame((o[0], o[1], o[2] - 6 + 6 * i), *((over, to) if i % 2 else (to, over)), (0, 0, 1))
                seen = loft(e, f, [[(x, y, z) for x, y in ((1, 2.6), (1, -2.6), (-1, -2.6), (-1, 2.6))] for z in (-.6, 6.6)], snap)
                e.lay('held', seen, lambda s, i=i: 'o' if not i % 2 and abs(s.p[1]) < 1.0 and 1.4 < s.t < 4.8 else 'e' if s.p[1] < -1 else 'd')
        elif what == 'anvil':
            f, r, z, tilt = how
            g = pose.ground()
            anvil(e, pose, Frame(g(f, r, z), g.f, g.r, g.u).turned(pitch=tilt))


def hand(e, pose, snap):
    t = pose.tool(-1)
    palm = [[(f_, r_, u) for f_, r_ in ((-5.6, -5), (-5.6, 5), (-2, 7.6), (5, 7.6), (5, -7.6), (-2, -7.6))] for u in (-4.2, 3.8)]
    k = pose.grip
    seen = loft(e, t, palm, snap)
    e.lay('left hand', seen, iron(e, pose, t, seen))
    for r, spread in FINGERS:
        g = t.turned((4.6, r, .2), yaw=spread * (1 - k), pitch=-(6 + 70 * k))
        p, q = g(0, 0, 0), g(7.4, 0, 0)
        g2 = Frame(q, g.f, g.r, g.u).turned(pitch=-(12 + 84 * k))
        seen = rod(e, p, q, ((-.1, 2.8), (.9, 3.1)), snap, t.r, 6, True)
        e.lay('left hand', seen, iron(e, pose, along(p, q, t.r), seen))
        seen = rod(e, q, g2(6.4, 0, 0), ((-.12, 3), (.7, 2.6), (1, 1.4)), snap, t.r, 6, True)
        e.lay('left hand', seen, iron(e, pose, along(q, g2(6.4, 0, 0), t.r), seen))
    g = t.turned((-1.4, 7.0, .8), yaw=50 - 40 * k, pitch=-(6 + 64 * k))
    seen = rod(e, g(0, 0, 0), g(8.6, 0, 0), ((-.1, 3), (.7, 2.8), (1, 1.5)), snap, t.r, 6, True)
    e.lay('left hand', seen, iron(e, pose, along(g(0, 0, 0), g(8.6, 0, 0), t.r), seen))


# ---- what is in the air
PUFFS = (['.vww.', 'vvwwv', 'uvvv.', '.uu..'],
         ['...vww..', '.vvwxxv.', 'vwwwxwvv', 'vvwwvvwv', 'uuvvvvv.', '..uuuu..'],
         ['....vwww...', '..vvwxxxv..', '.vwwwxxwwv.', 'vvwxwwwvwwv', 'uvwwvvvwwvv', 'uuvvvvvvvvu', '.uuuvvuuuu.', '...uuuu....'],
         ['......vww.....', '...vvwwxxwv...', '..vwwxwxxxww..', '.vvwxxwwxwwwv.', 'uvwwwwwvwwxwwv', 'uvvwwvvvvwwwvv', 'uuvvvvvvvvvvvu', '.uuuvvuuvvvuu.', '...uuu..uuuu..'])
CRUMBS = ['F'], ['H'], ['.G', 'HF'], ['.H.', 'HIG', '.F.']


def air(cv, v, pose, e):
    """Smoke and sparks behind it, and before it."""
    out = Part(cv, 'far air', edge=None), Part(cv, 'air', edge=None)
    c = pose.chest()(*STACK[1])
    plume = [(c[0] - 9 * u, c[1] - 5 * u, c[2] + 2 + 21 * u, big) for u, big in pose.plume]   # out of its chimney, wherever that is
    for bits, table in ((plume, PUFFS), (pose.smoke, PUFFS), (pose.sparks, CRUMBS)):
        for f, r, z, big in bits:
            p = out[e.sees((f, r, z), 3)]
            x, y = v.at(f, r, z)
            rows = table[clamp(big, 0, len(table) - 1)]
            p.stamp(rows, near(x) - len(rows[0]) // 2, near(y) + len(rows) // 2)
    return out


# what a thing leaves behind it that goes too fast to be seen, a streak each: how far out from its middle, how much of its way, how thick, its tone
SMEAR = {'hammer': ((-6.5, .62, 4, 'c'), (.5, .8, 5.5, 'd'), (7, 1, 4.6, 'e'), (3.4, .5, 2.4, 'f')), 'hand': ((-3, .7, 4.4, 'F'), (4, 1, 5.4, 'G'), (12, .86, 5, 'H'), (8, .55, 2.6, 'I'))}


def smear(cv, v, pose, what):
    """The way of its hammer, or of the hot iron in its hand, since the drawing before: streaks that end together and begin where they like."""
    p = Part(cv, 'smear', edge=None)
    for off, much, thick, ch in SMEAR[what]:
        line = curve([(*v.at(*q), False) for q in pose.way(what, off)], closed=False)
        if sum(math.dist(a, b) for a, b in zip(line, line[1:])) < 14:
            continue
        line = line[int((1 - much) * (len(line) - 1)):]
        p.fill(ribbon(line, [max(.5, thick * ((i + 1) / len(line)) ** .7) for i in range(len(line))]), ch)
    return p


def layers(draw, pose):
    return compose([p for p in draw(pose) if p], DARK, least=((4, 'edcba'), (3, 'rqp')))


def ink(draw, pose, table=None):
    res = layers(draw, pose)
    if table:
        lut = [ord(table.get(chr(k), chr(k))) if k else 0 for k in range(256)]
        res = [(n, i.point(lut), m) for n, i, m in res]
    return flat(res, PAL)
