"""How the Sandshade Scorpion is drawn. All of it is solids laid out once (lib/plate.py) and seen from all eight sides (warden/drawing.Eye). Black glass is a few big
facets, each of one tone: dark where one looks into it, a hard line of light along the edges that look to the light, wine-red below, where the desert stands in it. In the
joints lies packed sand. The glasses of its tail are round, and one sees what is in them. Its eyes, its jaws and the grains are placed by the pixel."""
import math

from handdrawn.sentinel.drawing import spot
from handdrawn.warden import drawing as ice
from lib.pen import Canvas, Part, compose, curve, flat, ribbon
from lib.plate import Frame, along, cross, dot, look, ring, step, turned, unit

from .palette import DARK, PAL
from .skeleton import BACK, DEPTH, clamp, mix, near

W, H, CX, GY = 208, 176, 104, 122                   # the cell, its middle and the ground row under it
TAU = math.tau
SIDE = {1: 'right', -1: 'left'}
LEGS = [f'{s} leg {i + 1}' for s in ('right', 'left') for i in range(4)]


def canvas():
    return Canvas(W, H, CX, GY)


def high(y, near_):
    """How high over the ground a place is that one sees at row y, so near."""
    return (y + .5 + DEPTH * near_) / (1 + DEPTH * DEPTH)


class Eye(ice.Eye):
    dark = DARK
    deep = dict(zip('gfedcbrq54321', 'edcbbaqp43211'))
    sunk = None

    def lay(self, part, seen, paint):
        if self.sunk is not None:                   # what is under the sand isn't seen
            seen = {q: s for q, s in seen.items() if high(q[1], s.near) > self.sunk}
            if isinstance(paint, dict):
                paint = {q: ch for q, ch in paint.items() if q in seen}
        super().lay(part, seen, paint)

    def depth(self, q):
        return -self.v.s * q[0] + self.v.c * q[1] + DEPTH * q[2]

    def mark(self, part, q, ch, snap=(0, 0), slack=2.6):
        """One pixel on a part of it, if one sees that place."""
        x, z = self.v.at(*q)
        k = math.floor(x + snap[0]), math.floor(z + snap[1])
        it = self.at.get(k)
        if it and it[2] == part and it[0] <= self.depth(q) + slack:
            self.at[k] = it[0], ch, part, True


def loft(e, f, rings, snap=None, caps=True, hard=True, placed=None, inside=False):
    return look(e.v, f, rings, DEPTH, spot(e.v, f.o) if snap is None else snap, hard=hard, caps=caps, placed=placed, inside=inside)


def rod(e, a, b, rows, snap=None, front=(1, 0, 0), n=6, hard=True):
    d = math.dist(a, b)
    return loft(e, along(a, b, front), turned(*((t * d, *r) if isinstance(r, tuple) else (t * d, r) for t, r in rows), n=n), spot(e.v, b) if snap is None else snap, hard=hard)


def hose(e, pts, thick, aside, snap, n=10):
    """A tube through these places, so thick at each; aside: about where its side is."""
    m, rings, placed = len(pts) - 1, [], []
    wheel = [(math.cos(TAU * j / n), math.sin(TAU * j / n)) for j in range(n)]
    for i, q in enumerate(pts):
        way = unit(tuple(y - x for x, y in zip(pts[max(0, i - 1)], pts[min(m, i + 1)])))
        d = dot(aside, way)
        r = unit(tuple(p - d * w for p, w in zip(aside, way)))
        ahead = cross(r, way)
        rings.append([(c, s, i / m) for c, s in wheel])
        placed.append([tuple(q[k] + thick[i] * (c * ahead[k] + s * r[k]) for k in range(3)) for c, s in wheel])
    return look(e.v, Frame(pts[0]), rings, DEPTH, snap, caps=False, placed=placed)


def lying(f):
    """The same frame, its rings along the way it points: their 0 degrees is up, their 90 its left."""
    return Frame(f.o, f.u, tuple(-q for q in f.r), f.f)


# ---- black glass, and packed sand
def facet(s, n):
    """Which side of a cut piece that is."""
    return round((s.a + 180) / (360 / n) - .5) % n


def glass(seen, n=8, at=(.2, .6, .9), dim=0, line=True):
    """Black glass, cut in n sides. at: from how much light on it is a tone lighter. line: where a side that looks to the light begins, it has an edge of light."""
    out = {}
    for q, s in seen.items():
        k = step(s.light, *at)
        x, y = q
        if s.n[1] < -.3 and not s.cap:              # it looks down: the desert stands in it
            out[q] = 'pqr'[clamp(step(-s.n[1], .6, .85) - (dim > 0), 0, 2)]
            continue
        if line and s.light > .3 and not s.cap:
            for o in (seen.get((x, y + 1)), seen.get((x - 1, y))):
                if o and not o.cap and facet(o, n) != facet(s, n):
                    k = max(k + 1, 4 if s.light > .62 else 3)
                    break
        out[q] = 'abcdefg'[clamp(k - dim, 0, 6)]
    return out


def thin(s, dim=0):
    """The glass of what is thin: dark, with one line of light along it."""
    if s.n[1] < -.5:
        return 'p'
    return 'abde'[clamp(step(s.light, .3, .78, .95) - dim, 0, 3)]


def sand(s, dim=0):
    return '1234'[clamp(step(s.light, 0, .46, .88) - dim, 0, 3)]


# ---- its body: the shield, the five plates of the back, each over the next, sand between them
SHIELD = [(-2.4, 8.4, 5, 12.6), (3, 9, 6, 13.6), (9.6, 7.6, 6, 12.4), (15.4, 4.4, 5.2, 9.8), (19, .8, 3.6, 7)]        # along it: up, down, to each side
PLATES, LEAN = 5, 3.4


def girth(u):
    """How broad and how high its back is, u of the way to its tail."""
    return 13.8 + 2.6 * math.sin(math.pi * min(1, u * 1.3)) - 8.2 * max(0, u - .5) / .5, 8.6 + 2.0 * math.sin(math.pi * min(1, u * 1.2)) - 4.0 * max(0, u - .5) / .5


def body(e, pose):
    s, b = pose.shield(), pose.back()
    snap = spot(e.v, pose.body().o)
    seen = loft(e, lying(s), [ring(t, a, d, c, n=8) for t, a, d, c in SHIELD], snap)
    e.lay('shield', seen, glass(seen))
    glint(e, 'shield', seen)
    core = [ring(-BACK * u, h - 2.2, 6.2 - 1.4 * u, w - 1.4, n=12) for u in (1, .8, .6, .4, .2, 0) for w, h in (girth(u),)]
    seen = loft(e, lying(b), core, snap, hard=False)
    e.lay('back', seen, lambda s: sand(s, (s.n[1] < -.2) + (abs(s.a) > 108 and (s.t + 40) % 5.4 < 1.1)))       # (its belly has its folds, too)
    def rim(u, more, n=8):
        """An edge of a plate: at the flanks it reaches further forward."""
        out = []
        for i in range(n):
            a = TAU * i / n
            c, s = math.cos(a), math.sin(a)
            at = -BACK * u + LEAN * (min(math.pi - abs(a - math.pi), 2.2) / (math.pi / 2)) ** 2
            w, h = girth(clamp(-at / BACK, 0, 1))
            out.append(((h + more if c >= 0 else 3) * c, (w + more) * s, at))
        return out
    for i in range(PLATES):                         # each stands up a little at its rear edge, over the one behind it
        k = pose.swell * math.sin(math.pi * (i + .5) / PLATES)
        u1 = (i + .72) / PLATES
        rings = [rim(u1, .9 + k), rim(i / PLATES, -.5 + k)]
        seen = loft(e, lying(b), rings, snap)
        px, rear, hem = glass(seen, line=False), -BACK * u1, 112
        for q, s in seen.items():
            if abs(s.a) > hem:                      # it covers the back, not the flanks: there one sees the sand
                px[q] = None
            elif s.cap:
                px[q] = 'a'
            elif s.t - LEAN * (abs(s.a) / 90) ** 2 < rear + 1.3 and s.light > .2:
                px[q] = 'bcdef'['abcde'.index(px[q])] if px[q] in 'abcde' else px[q]
        e.lay('back', seen, px)


def glint(e, part, seen, at=(-.2, .16), long=8, wide=2):
    """The sky in a piece of glass: a bar of light across it, up to the left, and a thin one beside it."""
    lit = [q for q, s in seen.items() if not s.cap and s.light > .1]
    if len(lit) < 50:
        return
    x0, x1, y0, y1 = min(q[0] for q in lit), max(q[0] for q in lit), min(q[1] for q in lit), max(q[1] for q in lit)
    x, y = near((x0 + x1) / 2 + at[0] * (x1 - x0)), near((y0 + y1) / 2 + at[1] * (y1 - y0))
    for j in range(long):
        for i in range(wide + 2):
            if i == wide:
                continue
            q = x + i + near((j - long / 2) * .7), y + j - long // 2
            it = e.at.get(q)
            if it and it[2] == part and q in seen and not seen[q].cap and seen[q].light > .1 and (i < wide or 1 < j < long - 1):
                e.at[q] = it[0], 'g' if i < wide and j >= long - 3 else 'f' if i < wide else 'e', part, False


# ---- its legs
def leg(e, pose, i, side):
    a, knee, tip = pose.leg(i, side)
    name = f'{SIDE[side]} leg {i + 1}'
    snap = spot(e.v, tip)
    out = unit((tip[0] - a[0], tip[1] - a[1], 0))
    e.lay(name, rod(e, a, knee, ((0, 3), (.3, 3.4), (.9, 2.6)), snap, out, n=10, hard=False), thin)
    e.lay(name, loft(e, Frame(knee), turned((-2.2, 1), (-1, 2.2), (1, 2.2), (2.2, 1), n=8), snap, hard=False), sand)
    e.lay(name, rod(e, knee, tip, ((.04, 2.2), (.28, 2.9), (.7, 1.9), (1, .7)), snap, out, n=10, hard=False), thin)


# ---- its pincers
def arm(e, pose, side):
    a, el, w = pose.arm(side)
    name = f'{SIDE[side]} arm'
    snap = spot(e.v, w)
    e.lay(name, rod(e, a, el, ((0, 3.4), (.4, 4), (.95, 3.4)), snap, (0, 0, 1), n=10, hard=False), thin)
    e.lay(name, loft(e, Frame(el), turned((-3.2, 1.4), (-1.6, 3.2), (1.6, 3.2), (3.2, 1.4), n=8), snap, hard=False), sand)
    e.lay(name, rod(e, el, w, ((.05, 3), (.5, 4.6), (.92, 3.4)), snap, (0, 0, 1), n=10, hard=False), thin)
    claw(e, pose, side, snap)


PALM = [(-1, 2.4, 2.4, 2.8), (2.4, 5, 4, 6), (7, 5.6, 4.6, 7), (11, 4, 3.4, 5.8), (12.4, 2.4, 2.4, 4)]


def claw(e, pose, side, snap):
    f = pose.claw(side)
    name, open_ = f'{SIDE[side]} claw', pose.ro if side > 0 else pose.lo
    e.lay(name, loft(e, Frame(f.o), turned((-2.8, 1.2), (-1.2, 2.8), (1.2, 2.8), (2.8, 1.2), n=8), snap, hard=False), sand)
    seen = loft(e, lying(f), [ring(t, a, b, c, n=6) for t, a, b, c in PALM], snap)
    e.lay(name, seen, glass(seen, 6))
    glint(e, name, seen, (-.16, .1), 5, 1)
    for out in (1, -1):                             # the outer finger moves, the inner one is the hand's own
        g = f.turned((10.4, out * side * 3.9, 0), yaw=out * side * (4 + 40 * open_ * (1 if out > 0 else .5)))
        pts = [g(t, out * side * r, 0) for t, r in ((0, 0), (4.4, 2.2), (9, 2.8), (13.4, 1.4), (17, -1.6))]
        e.lay(name, hose(e, pts, (3.1, 3.1, 2.5, 1.8, .7), f.r, snap), thin)


# ---- its tail: five glasses, and the bulb with the sting
HOT = 'DEFGHI'


def tail(e, pose):
    at = pose.bits()
    aside = pose.back().r
    for i, (a, b) in enumerate(zip(at[:5], at[1:6])):
        big = (5.0, 5.3, 5.6, 5.9, 6.2)[i]
        name = f'tail {i + 1}'
        snap = spot(e.v, mix(a, b, .5))
        d = math.dist(a, b)
        rows = ((-.08, 2.6), (.06, big * .72), (.3, big), (.62, big), (.9, big * .74), (1.0, 2.8))
        seen = loft(e, along(a, b, cross(aside, unit(tuple(q - p for p, q in zip(a, b))))), turned(*((t * d, r) for t, r in rows), n=14), snap, hard=False)
        full = clamp(pose.load - (4 - i), 0, 1)

        def vessel(s, i=i, d=d, full=full):
            if s.cap or s.t < .05 * d or s.t > .91 * d:
                return sand(s, 1)
            if s.light > .93:
                return 'g'
            rim = s.n[2]
            if rim < .6:                            # its wall, seen from the side
                return 'abce'[step(s.light, .1, .5, .8)]
            if full <= 0 or s.t / d > .16 + .74 * full:
                return 'BC'[step(s.light, .55)]
            return HOT[clamp(1 + (i > 1) + (i > 3) + step(rim, .8) - (s.light < -.05), 0, 5)]
        e.lay(name, seen, vessel)
    a, b, c = at[5:]
    snap = spot(e.v, b)
    way = unit(tuple(q - p for p, q in zip(a, b)))
    seen = loft(e, along(a, b, cross(aside, way)), turned((-.6, 2.4), (1.4, 4.8), (4.2, 6), (7, 4.8), (9.2, 3), n=14), snap, hard=False)
    hot = pose.heat

    def bulb(s):
        if s.light > .93:
            return 'g'
        if s.n[2] < .5:
            return 'abce'[step(s.light, .1, .5, .8)]
        return HOT[clamp(int(1 + 2.4 * hot + step(s.n[2], .8)), 0, 5)] if hot > .05 else 'BC'[step(s.light, .55)]
    e.lay('sting', seen, bulb)
    def needle(s):
        if hot <= .05:
            return 'abce'[step(s.light, .1, .5, .8)]
        return HOT[clamp(int(1 + 2.2 * hot + 2 * s.t + (s.light > .4) - (s.light < -.2)), 0, 5)]
    e.lay('sting', hose(e, pose.hook(), (3.2, 3, 2.5, 2, 1.4, .5), aside, snap), needle)


# ---- its face: two big ember eyes under the edge of its shield, two small ones beside each, and the jaws
def face(e, pose):
    """The jaws. (Its eyes are laid on by the pixel: eyes.)"""
    s = pose.shield()
    snap = spot(e.v, pose.body().o)
    for side in (1, -1):
        g = s.turned((17.0, side * 2.9, -1.6), yaw=side * (2 + 30 * pose.jaw), pitch=34)
        e.lay('jaws', rod(e, g(0, 0, 0), g(6.6, -side * 1.2, 0), ((0, 2.2), (.45, 2.3), (1, .5)), snap, (0, 0, 1), n=8, hard=False), lambda s: '2345'[step(s.light, 0, .45, .85)])


LOOKS = {                                           # its right eye, seen from the front: rows from above, the side towards its nose on the right; '.' leaves the glass
    'lit': ('oo...', 'EFoo.', 'FHHFo', '.EFE.'),
    'mad': ('oo...', 'Fooo.', 'GHFoo', '.EGF.'),
    'wide': ('.FFF.', 'FHHHF', 'FHoHF', '.FFF.'),
    'shut': ('.....', '.....', 'ooooo', '.....'),
    'dizzy': ('G...G', '.GoG.', '.oGo.', 'G...G'),
    'out': ('.....', '.BBB.', '.BBB.', '.....'),
}


def eyes(e, pose):
    """On the slope of the shield, one to each side of its middle, and the two small ones that sit out at its edge."""
    s, v = pose.shield(), e.v
    if v.near(*s.f[:2]) < -.3:                      # its face is turned away
        return
    snap = spot(v, pose.body().o)

    def put(k, ch, near_):
        it = e.at.get(k)
        if it and it[2] == 'shield' and it[0] <= near_ + 4:
            e.at[k] = it[0], ch, 'shield', True
    for side in (1, -1):
        q = s(14.2, side * 5.2, 4.8)
        x, z = v.at(*q)
        x, z = near(x + snap[0]), near(z + snap[1])
        for j, row in enumerate(LOOKS[pose.eye]):
            for i, ch in enumerate(row if side > 0 else row[::-1]):
                if ch != '.':
                    put((x - 2 + i, z + 1 - j), ch, e.depth(q))
        for t, r, up in ((11.2, 9.6, 3.0), (8.0, 11.2, 2.6)):
            q = s(t, side * r, up)
            x, z = v.at(*q)
            put((math.floor(x + snap[0]), math.floor(z + snap[1])), 'BEFF'[('out', 'shut').count(pose.eye) and 0 or 2], e.depth(q))


# ---- what is in the air: grains of sand, and the light that the hot sting leaves
CRUMBS = ['3'], ['4'], ['43', '32'], ['.43', '432', '32.']


def grains(cv, v, pose, e):
    """Those behind it, and those before it."""
    out = Part(cv, 'far grains', edge=None), Part(cv, 'grains', edge=None)
    for f, r, z, big in pose.grains:
        p = out[e.sees((f, r, z), 3)]
        x, y = v.at(f, r, z)
        rows = CRUMBS[clamp(big, 0, 3)]
        p.stamp(rows, near(x) - len(rows[0]) // 2, near(y) + len(rows) // 2)
    return out


SMEAR = {'hot': ('E', 'F', 'H'), 'glass': ('c', 'e', 'g')}


def smear(cv, v, way, thick, of='hot'):
    """The way of what went by too fast: thin where it came from, wide where it is; its outer edge is dull, its heart is bright."""
    p = Part(cv, 'smear', edge=None)
    pts = [v.at(*q) for q in way]
    line = curve([(*q, False) for q in pts], closed=False)
    if sum(math.dist(a, b) for a, b in zip(line, line[1:])) < 8:
        return p
    n = len(line) - 1
    for k, (ch, wide, begin) in enumerate(zip(SMEAR[of], (1, .62, .3), (0, .22, .5))):
        i0 = int(begin * n)
        part = line[i0:]
        rows = [max(.5, thick * wide * ((i + 1) / len(part)) ** .8) for i in range(len(part))]
        (p.fill if k == 0 else p.tone)(ribbon(part, rows), ch)
    return p


def layers(draw, pose):
    return compose([p for p in draw(pose) if p], DARK, least=((4, 'edcba'), (3, '4321')))


def ink(draw, pose, table=None):
    res = layers(draw, pose)
    if table:
        lut = [ord(table.get(chr(k), chr(k))) if k else 0 for k in range(256)]
        res = [(n, i.point(lut), m) for n, i, m in res]
    return flat(res, PAL)


def fin(view, i):
    """What sticks out of the sand as it runs below: its sting, bent back by the speed."""
    e = Eye(canvas(), view)
    sway = .9 * math.sin(TAU * i / 4)
    flat_ = curve([(-5, 0, False), (-8.6, 6, False), (-8.4, 12, False), (-4.4, 16.2, False), (1.4, 15.2, False), (4.8, 11, False)], closed=False, n=4)
    pts = [(x, sway * min(1, z / 12), z) for x, z in flat_]
    n = len(pts) - 1
    seen = hose(e, pts, [mix(3.3, .7, (q / n) ** 1.3) for q in range(n + 1)], (0, 1, 0), (0, 0))
    e.lay('sting', seen, {q: 'IHGF'[clamp(int((1 - s.t) * 9), 0, 3)] if s.t > .62 else thin(s) for q, s in seen.items()})
    return flat(compose(list(e.parts(['sting'], set()).values()), DARK), PAL)
