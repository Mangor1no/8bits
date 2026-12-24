"""How the Lost Caravan's load goes to pieces as it hits the ground, in twelfths of a second, from the solids of things.py.

A piece of it comes down whole. In the first drawing it is squashed on the floor and its boards spring, in the second they fly (that is as far
as it goes), then they rain down and lie where they fall. What is left is a wreck, and that is what the fight is played on with: a crate stove
in, with its straw hanging out; the stump of a barrel (the merfolk of the crew ride in barrels of water: it bursts in a splash); a sack
split from end to end, in a cloud of flour.

wreck(kind, turn): what is left, lying (None) or on its way through the air; hits(kind, i): it, in the first two drawings.
bits(kind, i): all that comes off it, what lies on the floor and what flies, for the 76 x 72 cells of caravan-crash.png, its foot at (38, 50).
"""
import math

from lib.pen import Part, curve, ribbon
from lib.plate import Frame, look, step

from .drawing import lay
from .skeleton import DEPTH, TAU, View, clamp

DOWN = View(-90)
DRAWINGS = 6                                        # of what flies
FLAT = .62                                          # the ground, as the fight sees it
WOOD, BLUE, INSIDE = 'hij', 'ABCD', 'gh'
MORE = {'7': (240, 240, 248)}                       # flour


def on(x, y, z=0.0):
    """So far to the right, towards us and up, on the floor of the fight."""
    return y * FLAT / DEPTH, -x, z


def slab(p, c, long, wide, thick, tones, ends=None):
    """A board, its middle at the frame c, along its r."""
    rings = [[(wide, -long, z), (wide, long, z), (-wide, long, z), (-wide, -long, z)] for z in (-thick, thick)]

    def paint(s):
        if ends and abs(s.p[1]) > long - 1.2:
            return ends
        return tones[step(s.light, *((-.05, .42) if len(tones) == 3 else (-.1, .3, .7)))]
    return lay(p, look(DOWN, c, rings, DEPTH, (0, 0), hard=True), paint)


# ---- a crate, stove in
K = 7.6


def torn(wall, a):
    """How high a wall of it still stands, at a (-1 to 1 along it)."""
    rows = {'front': (-.05, -.35, -.2, -.62, -.4, -.7, -.25, .1), 'left': (.2, .55, .3, .8, 1, 1, 1, 1), 'back': (1, 1, .7, .95, .55, .75, .35, .6), 'right': (.5, .1, .35, -.1, .15, -.3, -.1, -.4)}[wall]
    k = clamp((a + 1) / 2 * (len(rows) - 1), 0, len(rows) - 1.001)
    return rows[int(k)] + (rows[int(k) + 1] - rows[int(k)]) * (k % 1)


def wall_of(f, r):
    return ('front' if f > 0 else 'back') if abs(f) > .985 else ('left' if r > 0 else 'right')


def crate(cv, c, lean=0.0, tall=1.0):
    """Its walls, seen from within and from without, and its straw. lean: how far they have sprung outward."""
    p = Part(cv, 'crate')
    ring_ = [(1, -1), (1, 1), (-1, 1), (-1, -1)]

    def rings(order):
        return [[(f * K * (1 + (lean if z > 0 else 0)), r * K * (1 + (lean if z > 0 else 0)), z * K * tall) for f, r in order] for z in (-1, 1)]

    def bare(s):
        k = 1 + lean * (s.p[2] / (K * tall) + 1) / 2
        return s.p[0] / K / k, s.p[1] / K / k, s.p[2] / (K * tall)

    def within(s):
        f, r, z = bare(s)
        if s.cap:
            return 'g'
        w = wall_of(f, r)
        return None if z > torn(w, r if w in ('front', 'back') else f) else INSIDE[step(s.light, .1)]

    def without(s):
        f, r, z = bare(s)
        if s.cap:
            return None if s.cap > 0 else 'g'
        w = wall_of(f, r)
        a = r if w in ('front', 'back') else f
        top = torn(w, a)
        if z > top:
            return None
        if z > top - .16:                           # where it broke the wood is pale
            return 'j'
        edge = max(abs(a), abs(z)) > .7
        tone = 'hij' if edge or abs(a - z) < .22 else 'ghi'
        return tone[step(s.light, -.05, .42)] if edge or (z * 2.4) % 1 > .2 else 'g'
    slab(p, Frame(c(0, 0, -K * tall + .4), c.f, c.r, c.u), K, K, .4, 'ghi')
    lay(p, look(DOWN, c, rings(ring_[::-1]), DEPTH, (0, 0), hard=True, caps=False), within)
    straw = Part(cv, 'straw', edge='o')
    x, z = DOWN.at(*c(0, 0, -K * tall * .45))
    for dx, dz, bend in ((-4.4, 4.6, -1.4), (-1.6, 6, -.6), (1.4, 5.2, .8), (4.2, 5.6, 1.6), (6.4, 3.4, 2.4), (-6.6, 2.4, -2)):
        t = curve([(x + dx * .5, z - 1, False), (x + dx, z + dz * .6, False), (x + dx + bend, z + dz, False)], False, 4)
        straw.fill(ribbon(t, [3, 2.6, 2.2, 1.8, 1.4, 1.2, 1.1, 1, 1][:len(t)] + [1] * max(0, len(t) - 9)), 's')
        straw.tone(ribbon([(i + .8, j - .5) for i, j in t], [1] * len(t)), 'r')
    front = Part(cv, 'front')
    lay(front, look(DOWN, c, rings(ring_), DEPTH, (0, 0), hard=True, caps=False), without)
    return [p, straw, front]


# ---- the stump of a barrel, its staves sprung open
STAVES = [(0, 7, .5), (36, 5, -.5), (72, 10, .6), (108, 13, -.7), (144, 9, .4), (180, 14, .7), (216, 11, -.5), (252, 14.6, .5), (288, 8, .8), (324, 10, -.6)]       # where, how high it still stands, which way it broke
HOOP = 3.4


def stave(p, c, high, cut, sign=False):
    """One, standing up from the frame c, which looks outward."""
    rings = [[(f, r, z) for f, r in ((.6, -2.3), (.6, 2.3), (-.6, 2.3), (-.6, -2.3))] for z in (0, high)]

    def paint(s):
        f, r, z = s.p
        if z > high - 1.4 + cut * r:
            return None
        if s.cap or f < .5 and abs(r) < 2.2:            # its inner side
            return 'A' if s.light < .3 else 'B'
        if abs(z - HOOP) < .95:
            return 'kl'[step(s.light, .4)]
        if sign and abs(z - 7.6 - .9 * math.sin(r * 1.6)) < .6:
            return 'E'
        return BLUE[step(s.light, .05, .45, .85)]
    return lay(p, look(DOWN, c, rings, DEPTH, (0, 0), hard=True), paint)


def barrel(cv, c, lean=14, k=1.0):
    p, res = Part(cv, 'floor'), []
    ring_ = [(5.6 * math.cos(TAU * i / 16), 5.6 * math.sin(TAU * i / 16)) for i in range(16)]
    lay(p, look(DOWN, c, [[(f, r, z) for f, r in ring_] for z in (0, .8)], DEPTH, (0, 0), hard=True), lambda s: 'A' if s.cap > 0 else 'B')
    res.append((-99, p))
    for at, high, cut in STAVES:
        a = math.radians(at)
        s = c.turned(at=(5.6 * math.cos(a), 5.6 * math.sin(a), 0), yaw=at, pitch=lean * (1 + .5 * math.sin(at * 2.3)))
        res.append((s.o[0], stave(Part(cv, f'stave {at}'), s, high * k, cut, sign=at in (0, 36, 324, 72))))
    res.sort(key=lambda q: q[0])
    return [q[1] for q in res]


# ---- a sack, split
def turn(pts, a, k=(1, 1), at=(0, 0)):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return [(at[0] + x * k[0] * c - z * k[1] * s, at[1] + x * k[0] * s + z * k[1] * c, *q) for x, z, *q in pts]


def shape(pts, *how):
    return curve(turn([(x, z, False) for x, z in pts], *how))


def sack(cv, a=0, k=(1, 1), at=(0, 0), heap=1.0):
    """It has slumped, its neck still tied, and its flour runs out of the split in front of it. a: turned so far; heap: how much of the flour is still there."""
    how = (a, k, at)
    neck = Part(cv, 'neck')
    neck.fill(shape(((3, 9.6), (3.6, 11.6), (1.8, 14.8), (5, 14), (8.4, 14.6), (7.2, 11), (6.4, 8.8)), *how), 'd')
    neck.tone(shape(((2.4, 14.6), (5, 13.8), (4.8, 11.6), (3.6, 11.6)), *how), 'e')
    neck.fill(ribbon(turn([(2.8, 10.4), (7, 9.4)], *how), [2, 2]), 'r')
    p = Part(cv, 'sack')
    p.fill(shape(((-9.4, .2), (-10.8, 3), (-8.8, 7), (-4.6, 9.4), (-.6, 9.8), (3.4, 10.6), (6.4, 9), (8.6, 6), (10.6, 2.8), (9.2, .2), (0, -.6)), *how), 'd')
    p.tone(shape(((-10.6, 3.4), (-8.6, 7.4), (-4.6, 9.8), (-.6, 10.2), (-1.4, 8), (-5, 7.2), (-7.6, 4.6), (-8.4, 2.2)), *how), 'e')
    p.tone(shape(((-9.4, 5.4), (-6.4, 8.4), (-4, 9), (-5.6, 7.2), (-7.8, 5)), *how), 'f')
    p.tone(shape(((3.4, 9.8), (6.6, 8.6), (10.8, 3), (9.6, -.4), (4, -.6), (7, 2.6), (6, 5.6)), *how), 'c')
    p.tone(shape(((2, 9.6), (3.4, 6.6), (3.2, 4), (4.4, 4.4), (4.8, 7)), *how), 'b')
    split = Part(cv, 'split', edge=None)
    split.fill(shape(((-6.6, .4), (-4.4, 3.4), (-3.6, 6.2), (-1.4, 8.2), (.4, 6.2), (2, 4.6), (4.6, .4)), *how), 'a')
    flour = Part(cv, 'flour', edge=None)
    if heap:
        w = .55 + .45 * heap
        flour.fill(shape(((-9 * w, -1 * heap), (-6.4 * w, .6), (-3.4 * w, 3.2), (-1.2, 5.4), (1 * w, 3.4), (4.4 * w, 1), (8 * w, -1.2 * heap), (5.4 * w, -2.9 * heap), (2.4 * w, -2.1 * heap), (-1.4 * w, -3.6 * heap), (-5 * w, -2.1 * heap), (-7.6 * w, -2.7 * heap)), *how), 'E')
        flour.tone(shape(((-7 * w, -.8 * heap), (-3.6 * w, 3), (-1.4, 5.6), (.2, 4), (1.2 * w, 1.4), (-1.6, .2), (-4.4 * w, -1.4 * heap)), *how), '7')
    return [neck, p, split, flour]


# ---- what is left of each: lying, in the first two drawings, and struck
def wreck(cv, kind, i=None):
    if kind == 'sack':
        if i is None:
            return sack(cv)
        q = math.radians(-60 * i)
        return sack(cv, -60 * i, (.9, .9), (-5 * math.sin(-q), 9 - 5 * math.cos(q)), .35)
    if i is None:
        return crate(cv, Frame((0, 0, K)).turned(yaw=-24)) if kind == 'crate' else barrel(cv, Frame().turned(yaw=12))
    c = Frame((0, 0, 9)).turned(yaw=-24, pitch=60 * i, roll=20 * math.sin(TAU * i / 6))
    return crate(cv, c) if kind == 'crate' else barrel(cv, Frame(c(0, 0, -5), c.f, c.r, c.u), 10)


def hits(cv, kind, i):
    """i: 0, squashed on the floor; 1, it springs."""
    if kind == 'crate':
        return crate(cv, Frame((0, 0, K * (.62, 1.06)[i])).turned(yaw=-24, roll=(0, 5)[i]), (.3, .2)[i], (.62, 1.1)[i])
    if kind == 'barrel':
        return barrel(cv, Frame((0, 0, (0, 1.6)[i])).turned(yaw=12), (54, 32)[i], (1.05, 1.12)[i])
    return sack(cv, (0, 5)[i], ((1.24, .62), (1.02, 1.16))[i], (0, (0, 1.4)[i]))


# ---- and what flies off it. A bit: where it comes down (across, towards us), how high it goes, when it is down (in drawings), how it lies then (degrees),
# how often it turns over on its way, half its length and half its width
BOARDS = [(-23, 3, 15, 3.1, 14, 1.5, 8, 2), (-13, 20, 9, 2.7, -38, 1, 6.6, 2), (9, 24, 13, 3.3, 8, -1.5, 7.6, 2), (24, 9, 11, 2.9, -30, 1, 7.4, 2), (21, -10, 17, 3.6, 24, -2, 6.6, 2), (-19, -16, 19, 3.8, -48, 1.5, 6, 1.9),
          (5, -25, 24, 4.2, 10, 2, 7, 2)]
STAVES_OFF = [(-23, 8, 14, 3.2, 20, 1.5, 7.4, 2), (23, 1, 20, 3.8, -34, -1.5, 7.4, 2), (-9, 24, 9, 2.8, -12, 1, 6, 2), (-14, -21, 25, 4.3, 40, -2, 6.4, 2)]
SCRAPS = [(-20, 8, 17, 3.7, 20, 1, 3.4, 2.6), (18, 15, 13, 3.3, -30, -1, 3, 2.4), (13, -19, 22, 4.1, 50, 1.5, 2.8, 2.2)]
STICKS = [(-30, 14, 8, 2.4), (31, 2, 9, 2.6), (15, 31, 7, 2.3), (-25, -14, 20, 3.4), (27, -20, 18, 3.3), (-5, 31, 6, 2.2), (33, 17, 12, 2.8), (-32, -3, 14, 2.9), (-6, -28, 26, 4)]
DROPS = [(-27, 4, 16, 3), (-20, 17, 10, 2.5), (-7, 26, 8, 2.3), (9, 27, 10, 2.5), (22, 15, 13, 2.8), (29, 0, 18, 3.2), (-24, -12, 22, 3.6), (20, -15, 24, 3.8), (-8, -20, 27, 4), (7, -22, 30, 4.3), (0, 6, 33, 4.5), (-14, -4, 27, 4), (15, 3, 25, 3.8)]


def flight(b, i, start=5.0):
    """Where a bit is in drawing i: across, towards us, how high, and how much of its way it has behind it."""
    x, y, high, down = b[:4]
    t = i + .55
    k = min(1, t / down)
    far = .2 + .8 * (1 - (1 - min(1, t / (down + .7))) ** 1.7)
    z = start * (1 - k) + 4 * high * k * (1 - k)
    if down <= t < down + .9:                       # it jumps once more
        z = high * .16 * 4 * (t - down) / .9 * (1 - (t - down) / .9)
    return x * far, y * far, max(0, z), k


def board(cv, b, i, tones, name='board'):
    """One of them: whether it is down, how near to us, and its drawing. It broke off at one end, and there is a nail in the other."""
    x, y, z, k = flight(b, i)
    left, long, wide = 1 - k, b[6] * (1.25 if i < 1 else 1), b[7]                       # (first it is drawn out along its way)
    c = Frame(on(x, y, z + .9)).turned(yaw=b[4] + 150 * left * (1 if b[5] > 0 else -1), roll=180 * b[5] * left, pitch=70 * left)
    rings = [[(wide, -long, q), (wide, long, q), (-wide, long, q), (-wide, -long, q)] for q in (-.8, .8)]

    def paint(s):
        f, r, _ = s.p
        if name != 'scrap':
            if r > long - (2.6 if f > .3 else .2 if f > -1 else 1.6):
                return None
            if r > long - 3.6 + (0 if f > .3 else 2) or r < -long + 1:
                return tones[2]
            if s.cap and abs(r + long - 2.6) < .55 and abs(f) < .6:
                return 'g' if tones == WOOD else 'A'
        return tones[step(s.light, -.05, .42) if s.cap else 0]
    return k >= 1 and z < 1, y, lay(Part(cv, name), look(DOWN, c, rings, DEPTH * 1.25, (0, 0), hard=True), paint)


def strokes(cv, rows, i, ch, dark, long=3.4, fades=9):
    """Splinters and drops: each a line along its way, long as it sets off and short as it lies."""
    p = Part(cv, 'splinters', edge=None)
    for j, b in enumerate(rows):
        (x, y, z, k), (u, w, q, _) = flight(b, i), flight(b, i - .7)
        if k >= 1 and i >= fades:
            continue
        a, e = (x, z - y * FLAT), (u, q - w * FLAT)
        d = math.dist(a, e) or 1
        way = ((e[0] - a[0]) / d, (e[1] - a[1]) / d) if k < 1 else (math.cos(j * 2.1), .5 * math.sin(j * 2.1))
        n = round(long * (2 if i < 1 else 1.3) if k < 1 else 2)
        for tone, dx, dz in ((dark, 1, -1), (ch, 0, 0)):
            for t in range(n):
                p.stamp([tone], round(a[0] + way[0] * t) + dx, round(a[1] + way[1] * t) + dz)
    return p


def puffs(cv, i, far, big, tones, up=0.0, n=9, seed=0.0, name='puffs'):
    """What it whirls up, from the floor outward: round, lit from above, and torn to a net of pixels as it goes."""
    p = Part(cv, name, edge=None)
    if i >= len(far):
        return p
    cells = {}
    for j in range(n):
        a = TAU * j / n + seed
        r = big[i] * (.72 + .28 * math.sin(j * 2.4 + 1))
        x, z = math.cos(a) * far[i] * (.86 + .14 * math.sin(j * 3.1)), -math.sin(a) * far[i] * .5 + r * .5 + up * i * (.6 + .4 * math.sin(j * 1.9))
        for px in range(math.floor(x - r), math.ceil(x + r) + 1):
            for pz in range(math.floor(z - r), math.ceil(z + r) + 1):
                u, w = (px + .5 - x) / r, (pz + .5 - z) / r
                if u * u + w * w <= 1:
                    lit = step(w * .8 - u * .45, *((-.35, .38) if len(tones) == 3 else (-.1,)))
                    if (px, pz) not in cells or lit > cells[px, pz]:
                        cells[px, pz] = lit
    thin = i - len(far) + 3
    for (x, z), lit in cells.items():
        if not (thin == 1 and (x + z) % 2 or thin == 2 and (x % 2 or z % 2)):
            p.stamp([tones[lit]], x, z)
    return p


def pool(cv, wide, tones, seed, rim=False):
    """What is spilt lies flat on the floor, in an uneven patch with a few splashes round it. rim: it thins out in a net of pixels."""
    p = Part(cv, 'pool', edge=None)

    def far(a):
        return wide * (1 + .13 * math.sin(3 * a + seed) + .09 * math.sin(5 * a + seed * 2) + .05 * math.sin(9 * a))
    spots = [(math.cos(a) * wide * k, -math.sin(a) * wide * k * .46 - 1, r) for a, k, r in ((.5, 1.3, 1.6), (2.4, 1.26, 2), (3.7, 1.34, 1.3), (5.5, 1.3, 1.9))]
    for x in range(-34, 35):
        for z in range(-18, 17):
            u, w = x + .5, (z + 1.5) / .46
            k = math.hypot(u, w) / far(math.atan2(-w, u))
            drop = any((u - a) ** 2 + ((z + .5 - b) * 1.6) ** 2 < r * r for a, b, r in spots)
            if k > 1 and not drop or rim and k > .72 and (x + z) % 2 and not drop:
                continue
            tone = tones[1] if .8 > k else tones[0]
            if len(tones) > 2 and k < .8 and z % 3 == 0 and math.sin(x * .33 + z * 1.7 + seed) > .72:
                tone = tones[2]
            p.stamp([tone], x, z)
    return p


def hoop(cv, i):
    """The upper one of the barrel's two: up it goes, over, and down on the floor."""
    x, y, z, k = flight((13, 17, 21, 3.7), i)
    c = Frame(on(x, y, z + .8)).turned(yaw=30, roll=200 * (1 - k), pitch=60 * (1 - k))
    rings = [[(6.6 * math.cos(TAU * j / 20), 6.6 * math.sin(TAU * j / 20), q) for j in range(20)] for q in (-.9, .9)]
    return k >= 1 and z < 1, y, lay(Part(cv, 'hoop'), look(DOWN, c, rings, DEPTH * 1.4, (0, 0), caps=False, inside=True), lambda s: 'klm'[step(s.light, .1, .75)])


def bits(cv, kind, i):
    """All that is off it: what lies on the floor, under whoever is there, and what is in the air."""
    if kind == 'crate':
        flat_, up = [puffs(cv, i, (9, 18, 23, 26), (3.6, 4.8, 4, 3), 'nN', n=10, seed=.2)], []
        them, stick = [board(cv, b, i, WOOD if j % 3 else 'ghi') for j, b in enumerate(BOARDS)], strokes(cv, STICKS, i, 'j', 'g')
    elif kind == 'barrel':
        flat_, up = [pool(cv, (9, 14, 17, 18, 18, 18)[i], 'lCD', .6)], [puffs(cv, i, (7, 14, 19, 22), (3, 3.8, 3, 2), 'CDE', up=1.6, n=11, seed=.1)]
        them, stick = [board(cv, b, i, 'BCD', 'stave') for b in STAVES_OFF] + [hoop(cv, i)], strokes(cv, DROPS, i, 'E', 'C', 3, 0)
    else:
        flat_, up = [pool(cv, (8, 13, 16, 17, 17, 17)[i], 'E7', 2.2, True)], [puffs(cv, i, (7, 14, 18, 20, 21), (5.6, 9, 9.4, 7.6, 5.6), 'NE7', up=2.6, n=9, seed=.5, name='flour')]
        them, stick = [board(cv, b, i, 'cde', 'scrap') for b in SCRAPS], strokes(cv, STICKS if i else [], i, '7', 'N', 1.6, 0)
    down = i >= DRAWINGS - 1
    for lies, _, p in sorted(them, key=lambda q: q[1]):
        (flat_ if lies or down else up).append(p)
    (flat_ if down else up).append(stick)
    return flat_, up
