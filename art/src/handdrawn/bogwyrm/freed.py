"""Who was in all that mud: the Marshmother, the last great salamander of the drained marsh. Round and blue, with rosy gills, a smile as wide as her head, and
the lily that was shut on the Wyrm's brow, open. From the front alone, as the others who were rooted. From art/src:

    python3 -m handdrawn.bogwyrm.freed [--force]          writes art/handdrawn/marshmother.pxo; then scripts/art cast

    idle 8, talk 6      she stands on her stubby legs, and her gills and her tail move as if there were water round them
    shake 8             the last of the mud flies off; then she drops on her side and rolls over, for a rub
    wag 8               on her back, her paws in the air
"""
import math
import os
import sys

from handdrawn.siren import project
from lib.pen import Canvas, Part, compose, curve, flat, ribbon

from .palette import PAL as MUD
from .skeleton import mix, near

TAU = math.tau
W, H, CX, GY = 136, 88, 66, 68
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
PAL = {**{k: MUD[k] for k in 'pqrst12345'},
       'o': (16, 26, 62), 'a': (112, 144, 194), 'b': (160, 188, 220), 'c': (206, 224, 238), 'd': (242, 248, 252),                        # her line; her belly
       'u': (112, 34, 74), 'v': (172, 58, 102), 'w': (226, 104, 140), 'x': (250, 160, 178), 'y': (255, 212, 216),                          # her gills
       'k': (30, 18, 44), 'g': (84, 56, 112), 'F': (255, 255, 255), 'n': (240, 132, 156), 'm': (142, 44, 84), 'e': (112, 160, 232),         # eyes, mouth, cheeks
       'H': (26, 66, 58), 'I': (44, 108, 76), 'J': (88, 156, 92), 'K': (152, 206, 118), 'P': (206, 138, 180), 'Q': (244, 202, 222), 'R': (255, 246, 244), 'V': (255, 204, 92)}
DARK = {'t': 's', 's': 'r', 'r': 'q', 'q': 'p', 'p': 'o', 'd': 'b', 'c': 'a', 'b': 'a', 'a': 'q', 'y': 'w', 'x': 'v', 'w': 'u', 'v': 'u', 'u': 'o', 'F': 'e', 'n': 'm', 'm': 'k', 'g': 'k', 'k': 'o', 'e': 'r',
        'K': 'I', 'J': 'H', 'I': 'H', 'H': 'o', 'R': 'P', 'Q': 'P', 'P': 'v', 'V': 'P', '5': '3', '4': '2', '3': '1', '2': '1', '1': 'o'}


def oval(r, d, x=0.0, z=0.0, n=44, box=2.0, turn=0.0):
    """box: 2 is an ellipse, more is squarer: a salamander's head is a cushion."""
    pts = []
    for k in range(n):
        a = TAU * k / n
        c, s = math.cos(a), math.sin(a)
        c, s = math.copysign(abs(c) ** (2 / box), c) * r, math.copysign(abs(s) ** (2 / box), s) * d
        t = math.radians(turn)
        pts.append((x + c * math.cos(t) - s * math.sin(t), z + c * math.sin(t) + s * math.cos(t)))
    return pts


def ball(cv, name, r, d, x, z, tones='pqrst', box=2.0, turn=0.0, shine=True):
    """A round of her, lit from the upper left."""
    p = Part(cv, name)
    p.fill(oval(r, d, x, z, box=box, turn=turn), tones[1])
    p.tone(oval(r * .95, d * .93, x - r * .07, z + d * .1, box=box, turn=turn), tones[2])
    p.tone(oval(r * .72, d * .6, x - r * .2, z + d * .3, box=box, turn=turn), tones[3])
    if shine:
        p.tone(oval(r * .36, d * .2, x - r * .36, z + d * .6, turn=turn), tones[4])
    p.tone([(q, w - d * 1.72) for q, w in oval(r, d, x, z, box=box, turn=turn)], tones[0])
    return p


def limb(cv, name, line, wide, tones='pqrst'):
    p = Part(cv, name)
    way = curve([(*q, False) for q in line], False, 5) if len(line) > 2 else line
    n = len(way) - 1
    w = [wide[0] + (wide[1] - wide[0]) * i / n for i in range(n + 1)]
    p.fill(ribbon(way, w), tones[1])
    p.fill(oval(w[-1] / 2, w[-1] / 2, *way[-1], 14), tones[1])
    p.tone(ribbon([(x - .7, z + .5) for x, z in way], [q * .72 for q in w]), tones[2])
    p.tone(ribbon([(x - 1.2, z + 1) for x, z in way], [q * .3 for q in w]), tones[3])
    return p


def paw(cv, name, x, z, toes, r=4.6, sole=False):
    """toes: the ways they point, in degrees."""
    p = Part(cv, name)
    for a in toes:
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        p.fill(ribbon([(x, z), (x + r * 1.5 * c, z + r * 1.2 * s)], [3.4, 2.8]), 'r')
        p.fill(oval(1.7, 1.6, x + r * 1.5 * c, z + r * 1.2 * s, 10), 's')
    p.fill(oval(r, r * .8, x, z, 20), 'r')
    p.tone(oval(r * .7, r * .5, x - r * .2, z + r * .24, 16), 's')
    if sole:
        p.tone(oval(r * .62, r * .5, x, z, 14), 'x')
        for a in toes:
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            p.dot(x + r * 1.5 * c, z + r * 1.2 * s, 'x')
    return p


def gill(cv, name, root, way, long, flow, side):
    """A stalk that curls up at its end, feathered all along."""
    p = Part(cv, name, edge='u')
    c, s = math.cos(math.radians(way)), math.sin(math.radians(way))
    pts = []
    for k in range(9):
        t = k / 8
        bend = 5.4 * t * t + 1.7 * math.sin(TAU * flow - 2.4 * t) * t
        pts.append((root[0] + side * c * long * t, root[1] + s * long * t + bend * (.6 if way > 30 else 1)))
    line = curve([(x, z, False) for x, z in pts], False, 3)
    n = len(line) - 1
    for k in range(3, n, 3):
        x, z = line[k]
        far = 4.8 * math.sin(math.pi * (.2 + .72 * k / n))
        nx, nz = line[min(n, k + 1)][0] - line[k - 1][0], line[min(n, k + 1)][1] - line[k - 1][1]
        m = math.hypot(nx, nz) or 1
        for sgn, ch in ((1, 'x'), (-1, 'w')):
            tip = x + (-nz / m * sgn * .84 + nx / m * .6) * far, z + (nx / m * sgn * .84 + nz / m * .6) * far
            p.fill(ribbon([(x, z), tip], [2.2, 1.2]), ch)
            p.dot(*tip, 'y' if sgn > 0 else 'x')
    p.fill(ribbon(line, [3 * (1 - .6 * i / n) for i in range(n + 1)]), 'v')
    p.tone(ribbon([(x - .3, z + .5) for x, z in line], [1.3 * (1 - .4 * i / n) for i in range(n + 1)]), 'w')
    return p


def lily(cv, x, z, tilt=0.0, low=0.0):
    """Open: a pad for a hat, eight petals, a heart of gold."""
    pad = Part(cv, 'pad', edge='H')
    pad.fill(oval(10.4, 4.2, x, z, turn=tilt), 'I')
    pad.tone(oval(8.8, 2.9, x - .9, z + .7, turn=tilt), 'J')
    pad.tone(oval(3, 1, x - 5.6, z + 1.6, turn=tilt), 'K')
    parts = [pad]
    c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    for k, (dx, dz, w, ch) in enumerate([(-4.6, 9, 3.2, 'P'), (4.6, 9, 3.2, 'P'), (0, 10.4, 3.8, 'Q'), (-8, 5, 3.2, 'Q'), (8, 5, 3.2, 'Q'), (-5, 5.6, 3.6, 'R'), (5, 5.6, 3.6, 'R'), (0, 5, 3.8, 'R')]):
        p = Part(cv, f'petal {k}', edge='P')
        dz -= low
        tip = x + dx * c - dz * s, z + 1 + dx * s + dz * c
        root = x + dx * .16, z + 1.2
        way = curve([(*root, False), (*mix(root, (tip[0] + dx * .2, tip[1] - 1), .55), False), (*tip, False)], False, 4)
        n = len(way) - 1
        p.fill(ribbon(way, [max(.8, w * math.sin(math.pi * (.16 + .84 * i / n)) ** .7) for i in range(n + 1)]), ch)
        parts.append(p)
    heart = Part(cv, 'heart', edge=None, crease=False)
    heart.stamp(['.V.', 'VRV', '.V.'], near(x) - 1, near(z + 5 - low))
    return parts + [heart]


EYE = {'open': ['.kkkk.', 'kFFkkk', 'kFFkgk', 'kkkkgk', 'kkkggk', 'kkgeFk', '.kkkk.'],
       'half': ['......', 'pppppp', 'kFkkkk', 'kkkkgk', 'kkkggk', 'kkgeFk', '.kkkk.'],
       'shut': ['......', '......', '......', 'k....k', '.k..k.', '..kk..', '......'],
       'glad': ['......', '......', '..kk..', '.kkkk.', 'kk..kk', 'k....k', '......'],
       'tight': ['......', 'kk....', '..kk..', '....kk', '..kk..', 'kk....', '......']}


def face(cv, x, z, eye='open', mouth=0, wide=11.5, name='face'):
    """x, z: between her eyes. mouth: 0 the smile, 1 to 3 open wider."""
    p = Part(cv, name, edge=None, crease=False)
    rows = EYE[eye]
    for side in (-1, 1):
        r = rows if side < 0 or eye != 'tight' else [q[::-1] for q in rows]
        p.stamp(r, near(x + side * wide) - 3, near(z) + 4)
    for side in (-1, 1):                            # her cheeks
        p.stamp(['.nn.', 'nxnn', '.nn.'], near(x + side * (wide + 2.4)) - 2, near(z) - 5)
    l = near(x)
    if mouth == 0:                                  # as wide as her head: it goes up at both ends
        smile = [(-12, -6), (-11, -7), (-9, -8), (-6, -9), (-2, -10), (2, -10), (6, -9), (9, -8), (11, -7), (12, -6)]
        for (a, b), (c, d) in zip(smile, smile[1:]):
            n = max(1, c - a)
            for i in range(n):
                p.stamp(['p'], l + a + i, near(z) + near(b + (d - b) * i / n))
    else:
        w, h = ((7, 3), (9, 6), (10, 8))[mouth - 1]
        m = Part(cv, 'mouth', edge='p', crease=False)
        m.fill([(l - w, near(z) - 7)] + [(l + w * math.cos(a), near(z) - 7 - h * math.sin(a)) for a in (math.pi * (1 - k / 14) for k in range(15))], 'm')
        m.tone([(l - w, near(z) - 7), (l + w, near(z) - 7), (l + w, near(z) - 8.4), (l - w, near(z) - 8.4)], 'k')
        m.tone(oval(w * .62, h * .5, l, near(z) - 7 - h, 16), 'n')
        return [p, m]
    return [p]


def spots(p, at, ch='t'):
    for x, z, big in at:
        p.tone(oval(big, big * .8, x, z, 10), ch)


def drops(cv, at):
    p = Part(cv, 'drops', edge=None, crease=False)
    for x, z, big in at:
        rows = {1: ['4', '2'], 2: ['.4.', '453', '.2.'], 3: ['.33.', '4532', '3321', '.11.']}[big]
        p.stamp(rows, near(x) - len(rows[0]) // 2, near(z) + len(rows) // 2)
    return p


def tail(cv, line, wide=11.0, name='tail', fin=5.0):
    """Long, and flat on edge: a fin of paler skin runs over it and under it."""
    way = curve([(*q, False) for q in line], False, 6)
    n = len(way) - 1
    w = [wide * (1 - .86 * (i / n) ** 1.2) for i in range(n + 1)]
    f = Part(cv, f'{name} fin')
    f.fill(ribbon(way, [w[i] + 2 * fin * math.sin(math.pi * min(1, .1 + .95 * i / n)) ** .8 for i in range(n + 1)]), 's')
    f.tone(ribbon(way, [w[i] + 1.1 * fin * math.sin(math.pi * min(1, .1 + .95 * i / n)) for i in range(n + 1)]), 'r')
    for k in range(4, n, 5):
        (x, z), (a, b) = way[k], way[min(n, k + 1)]
        d = math.hypot(a - x, b - z) or 1
        nx, nz = -(b - z) / d, (a - x) / d
        for s in (1, -1):
            f.line([(x, z), (x + s * nx * (w[k] / 2 + fin), z + s * nz * (w[k] / 2 + fin))], 'q')
    p = Part(cv, name)
    p.fill(ribbon(way, w), 'q')
    p.tone(ribbon([(x - .6, z + .8) for x, z in way], [q * .8 for q in w]), 'r')
    p.tone(ribbon([(x - 1, z + 1.6) for x, z in way[:n * 3 // 4]], [q * .34 for q in w[:n * 3 // 4]]), 's')
    return [f, p]


class Pose:
    def __init__(self, kind='stand', **kw):
        self.kind, self.name, self.view = kind, '', 'down'
        self.kw = dict(up=0.0, sway=0.0, flat=0.0, eye='open', mouth=0, flow=0.0, wag=0.0, mud=0, fly=(), kick=0.0, jolt=0.0)
        self.kw.update(kw)
        self.__dict__.update(self.kw)
        self.gone, self.seen, self.before = (), {}, None


def stand(cv, q):
    """Her head to us, her back behind it, her tail round to the side."""
    flat_, up = q.flat, q.up
    hx, hz = -7 + q.sway * 6, 17.5 + up - flat_ * 3
    bx, bz = 15 + q.sway * 2, 18 + up * 1.6 - flat_ * 2.6
    a = q.wag
    parts = tail(cv, [(30, 8), (45, 8.5), (54 + 2 * a, 17), (52 + 5 * a, 29), (43 + 8 * a, 36 + 2 * a)])
    parts.append(limb(cv, 'hind leg', [(31, 12), (37, 7), (36, 3)], (9, 7)))
    parts.append(paw(cv, 'hind paw', 37, 2.6, (-10, -50, -100, -150)))
    back = ball(cv, 'body', 27 + 2 * flat_, 17.4 + up * .7 - flat_ * 2, bx, bz)
    spots(back, [(14, 31, 1.8), (22, 29, 2.2), (30, 25, 1.6), (26, 33 + up, 1.3), (36, 21, 1.4), (19, 25, 1.2)])
    parts.append(back)
    for side in (1, -1):
        for i, (dx, dz, way, long) in enumerate(((17, 9, 52, 17), (20.5, 3.5, 20, 19), (20, -3, -12, 16))):
            lag = -q.sway * 26 * side * (1 if i else .8)
            parts.append(gill(cv, f'{"right" if side < 0 else "left"} gill {i}', (hx + side * dx, hz + dz), way + lag, long, q.flow - .14 * i, side))
    for side, x in ((-1, -28), (1, 14)):
        parts.append(limb(cv, f'{"right" if side < 0 else "left"} arm', [(hx + side * 13, hz - 7), (x - side * 0.5, 7), (x, 3)], (9, 7.4)))
        parts.append(paw(cv, f'{"right" if side < 0 else "left"} paw', x, 2.4, (-170, -125, -80, -30) if side < 0 else (-150, -100, -55, -10)))
    head = ball(cv, 'head', 22.5 + 1.2 * flat_, 14 - flat_ * 1.4, hx, hz, box=2.5)
    head.tone(oval(17, 5.2, hx, hz - 11.4, box=2.3), 'c')                        # her chin is pale
    head.tone(oval(13, 3.2, hx - 1.4, hz - 11), 'd')
    spots(head, [(hx - 3, hz + 9.6, 1.3), (hx + 14, hz + 6, 1.5), (hx + 11, hz + 9.4, 1), (hx + 17.6, hz + 1.4, 1)])
    parts.append(head)
    parts += face(cv, hx, hz + 1.4, q.eye, q.mouth)
    parts += lily(cv, hx + 3 - q.sway * 3, hz + 13.4 - flat_, -8 * q.sway - 4)
    if q.mud:                                                                    # what is still on her
        m = Part(cv, 'mud')
        for x, z, r, d, runs in ((hx - 16, hz + 9.4, 6, 3.4, ((-.7, 9), (-.2, 4))), (bx + 6, bz + 14, 9, 4, ((-.4, 6), (.1, 4), (.6, 9))), (hx + 15, hz + 9, 5.4, 3, ((.3, 4), (.8, 8))), (bx + 19, bz + 6, 5, 4, ((-.3, 5), (.4, 8))))[:2 * q.mud]:
            m.fill(oval(r, d, x, z, 18), '3')
            for k, long in runs:
                m.fill(ribbon([(x + r * k, z), (x + r * k, z - long)], [3.2, 2.2]), '3')
            m.tone(oval(r * .7, d * .5, x - 1, z + 1, 16), '4')
            m.tone(oval(r * .3, d * .24, x - 2, z + 1.8, 10), '5')
        parts.append(m)
    parts.append(drops(cv, q.fly))
    return parts


def rolling(cv, q):
    """One drawing: over her side, all four paws after her."""
    parts = tail(cv, [(24, 14), (40, 12), (52, 20), (54, 34), (46, 44)], 10)
    parts.append(ball(cv, 'body', 25, 18.5, 6, 18.5, turn=24))
    parts[-1].tone(oval(18, 9.5, 15, 13, turn=48), 'b')
    parts[-1].tone(oval(14.6, 6.8, 14.4, 13.6, turn=48), 'c')
    spots(parts[-1], [(-2, 32, 1.8), (6, 34, 2), (-9, 29, 1.4)])
    for k, (a, b, c) in enumerate((((22, 24), (31, 32), (34, 38)), ((26, 14), (37, 20), (42, 24)))):
        parts.append(limb(cv, f'{"left arm" if k else "hind leg"}', [a, b], (8, 6.6)))
        parts.append(paw(cv, f'{"left paw" if k else "hind paw"}', *c, (10, 50, 90, 130), 4.2, True))
    for i, (dx, dz, way, long) in enumerate(((-6, 11, 80, 15), (-16, 9, 128, 17), (-20, 1, 160, 16))):
        parts.append(gill(cv, f'right gill {i}', (-15 + dx * .7, 17 + dz), way, long, q.flow, 1))
    head = ball(cv, 'head', 19.5, 14, -15, 16, box=2.4, turn=30)
    head.tone(oval(13, 4.6, -7.6, 6.6, box=2.3, turn=30), 'c')
    parts.append(head)
    f = Part(cv, 'face', edge=None, crease=False)
    for x, z in ((-25, 14), (-9, 23)):
        f.stamp(['..kk.', '.kkkk', 'kk..k', 'k....'], x - 2, z + 2)
    for x, z in ((-23, 8), (-4, 18)):
        f.stamp(['.nn.', 'nxnn', '.nn.'], x - 1, z + 1)
    for x, z in ((-20, 6), (-18, 5), (-16, 5), (-14, 5), (-12, 6), (-10, 7), (-8, 9), (-7, 11), (-19, 5), (-17, 5), (-15, 5), (-13, 5), (-11, 6), (-9, 8), (-8, 10), (-6, 13), (-7, 12)):
        f.stamp(['p'], x, z)
    parts.append(f)
    parts += lily(cv, -23, 28, 34, 1)
    parts.append(drops(cv, q.fly))
    return parts


def belly(cv, q):
    """On her back, seen from above: her head away from us, all of her belly to us, her paws in the air."""
    j, k = q.jolt, q.kick
    a = q.wag
    parts = tail(cv, [(13, 4), (30, 1.4 + a), (44, 4 + 4 * a), (54, 13 + 6 * a)], 10.5, fin=4.4)
    for side in (1, -1):
        for i, (dx, dz, way, long) in enumerate(((16, 8, 44, 15), (20, 2.6, 12, 18), (19, -3.6, -18, 14))):
            parts.append(gill(cv, f'{"right" if side < 0 else "left"} gill {i}', (side * dx, 34 - j + dz), way - 8 * j, long, q.flow - .14 * i, side))
    head = ball(cv, 'head', 22, 13 - .6 * j, 0, 35 - 1.4 * j, box=2.5)
    head.tone(oval(17, 5, 0, 24.6 - 1.4 * j, box=2.3), 'c')
    spots(head, [(3, 45 - j, 1.3), (14, 42 - j, 1.4), (-15, 41 - j, 1)])
    parts += lily(cv, 5, 47.4 - 1.6 * j, -10, 1.5)
    body = ball(cv, 'body', 24.6 + 1.8 * j, 17.6 - 1.4 * j, 0, 16 - .6 * j, box=2.15)
    body.tone(oval(20 + 1.8 * j, 14.6 - 1.2 * j, 0, 16.6 - .6 * j, box=2.1), 'b')
    body.tone(oval(18.6 + 1.8 * j, 13 - 1.2 * j, -.9, 17.6 - .6 * j, box=2.1), 'c')
    body.tone(oval(11, 5.6, -4.6, 22 - j), 'd')
    body.line([(-1, 9 - .4 * j), (1, 8 - .4 * j), (3, 9 - .4 * j)], 'a')            # her navel
    parts += [body, head]                                                          # (her chin lies on her chest)
    parts += face(cv, 0, 36 - 1.4 * j, q.eye, q.mouth)
    for side in (1, -1):
        s = k * side
        n = 'right' if side < 0 else 'left'
        parts.append(limb(cv, f'{n} leg', [(side * 19, 8), (side * (24 + s), 7.5), (side * (26 + s), 10 + 2 * s)], (9.5, 7.4)))
        parts.append(paw(cv, f'{n} hind paw', side * (27 + s), 12 + 2.4 * s, (20, 62, 104, 150), 4.8, True))
        parts.append(limb(cv, f'{n} arm', [(side * 20, 22), (side * (25 - s), 23), (side * (25 - 1.4 * s), 26 - 2 * s)], (7.8, 6.2)))
        parts.append(paw(cv, f'{n} paw', side * (25 - 1.6 * s), 28 - 2.4 * s, (25, 65, 105, 145), 4.0, True))
    parts.append(drops(cv, q.fly))
    return parts


HOW = {'stand': stand, 'roll': rolling, 'belly': belly}


def draw(q):
    cv = Canvas(W, H, CX, GY)
    return [p for p in HOW[q.kind](cv, q) if p.mask.getbbox()]


def layers(q):
    return compose(draw(q), DARK, least=((4, 'tsrqp'), (3, 'dcba'), (3, 'yxwvu')))


def ink(q):
    return flat(layers(q), PAL)


def _breath(i, n=8):
    return (0, .5, 1, 1.4, 1.4, 1, .5, 0)[i * 8 // n]


ACTIONS = {
    'idle': [Pose(up=_breath(i), eye='half' if i == 5 else 'shut' if i == 6 else 'open', flow=i / 8, wag=math.sin(TAU * i / 8)) for i in range(8)],
    'talk': [Pose(up=(0, .6, 1, .6, .2, 0)[i], mouth=(1, 3, 2, 1, 2, 0)[i], flow=i / 6, wag=.6 * math.sin(TAU * i / 6)) for i in range(6)],
    'shake': [Pose(mud=2, eye='tight', flat=.5, flow=.1),
              Pose(mud=1, eye='tight', sway=-1, flow=.3, wag=1, fly=[(-44, 34, 3), (-38, 46, 2), (-50, 22, 2), (-30, 54, 1), (30, 48, 2)]),
              Pose(mud=1, eye='tight', sway=1.1, flow=.6, wag=-1, fly=[(38, 44, 3), (30, 54, 2), (50, 34, 2), (-52, 12, 2), (-46, 40, 1)]),
              Pose(eye='tight', sway=-.6, flow=.9, wag=.8, fly=[(-42, 30, 2), (54, 14, 2), (-34, 46, 1), (46, 48, 1)]),
              Pose(eye='glad', flat=1, flow=.1, wag=-.4),
              Pose('roll', flow=.4),
              Pose('belly', eye='glad', mouth=2, jolt=1.6, kick=0, flow=.6, wag=-.6, fly=[(-36, 4, 1), (38, 26, 1), (-34, 32, 1)]),
              Pose('belly', eye='glad', mouth=1, jolt=-.7, kick=.6, flow=.8, wag=.6)],
    'wag': [Pose('belly', eye='glad' if i < 6 else 'open', mouth=(1, 1, 2, 2, 1, 1, 0, 0)[i], jolt=.5 * math.sin(TAU * i / 4), kick=1.5 * math.sin(TAU * i / 4), flow=i / 8, wag=math.sin(TAU * i / 8 + 1)) for i in range(8)]}
for _a, _ps in ACTIONS.items():
    for _i, _p in enumerate(_ps):
        _p.name = f'{_a} {_i}'


class Flat:
    """Her drawings are laid out on the picture itself: across, and up."""
    at = staticmethod(lambda x, z: (x, z))


class Figure(project.Figure):
    size, pal, loose, root = (W, H), PAL, ('drops', 'mud', 'tail', 'fin', 'gill', 'petal', 'pad', 'heart', 'paw', 'arm', 'leg', 'face', 'mouth'), 'body'
    actions = {a: (len(ps), 2 if a != 'shake' else 1) for a, ps in ACTIONS.items()}

    def __init__(self):
        self.name, self.view = 'down', Flat
        self.sort({id(p): layers(p) for ps in ACTIONS.values() for p in ps}, {})

    def rest(self):
        return ACTIONS['idle'][0]

    def poses(self, action):
        return ACTIONS[action]

    def canvas(self):
        return Canvas(W, H, CX, GY)

    def ends(self, part, pose):
        """A part's handle lies in its middle, and points up it."""
        x0, y0, x1, y1 = next((mask.getbbox() for name, _, mask in self.drawn(pose) if name == part and mask.getbbox()), (CX, GY - 20, CX, GY - 10))
        return ((x0 + x1) / 2 - CX, GY - (y0 + y1) / 2), ((x0 + x1) / 2 - CX, GY - y0)


PATH = os.path.join(ROOT, 'handdrawn', 'marshmother.pxo')

if __name__ == '__main__':
    if os.path.exists(PATH) and '--force' not in sys.argv:
        raise SystemExit(f'{PATH} exists: it is the master now (edit it in Pixelorama); pass --force to redo it')
    print('wrote', PATH, len(project.build(Figure(), PATH)), 'frames')
