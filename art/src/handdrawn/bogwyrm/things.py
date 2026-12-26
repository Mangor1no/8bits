"""What the Bog Wyrm's fight is played with, for the game (game/scripts/actors/bog_wyrm.gd, mire.gd) and the preview page (page/js/combat-wyrm.js), all of the
mud that it is drawn with. What is dark is wet and is best kept off; what is pale is dry, and breaks:

    sprites/enemies/bog-wyrm-leap.png    the whole of it, from one hole over to another, in cells of 156 x 132, the middle between the holes at (78, 84): a row
                                         for each of sixteen ways, from the right clockwise, twelve drawings
    sprites/enemies/bog-wyrm-loop.png    a stitch of the seam it sews with itself, in cells of 116 x 96, the middle between its two holes at (58, 62): sixteen
                                         ways; its head goes through (4), it stands (2), it dries (2), it is pulled flat (2), it goes under (2)
    sprites/enemies/bog-wyrm-hole.png    a hole of its own, in cells of 76 x 48, its middle at (38, 24): it opens (4), and it closes and dries (5); two rows, one
                                         as big as its leaps need, one as big as the one it stands in
    sprites/enemies/bog-wyrm-heave.png   the floor over it as it goes by underneath, in cells of 56 x 44, its middle at (28, 28): three rows, seven drawings
    sprites/enemies/bog-wyrm-burst.png   the floor where it breaks through, in cells of 128 x 96, its foot at (64, 70), eight drawings
    sprites/enemies/bog-wyrm-gob.png     a gob of mud, in cells of 80 x 64, its middle (or its foot) at (40, 44): it flies (4), it lands and dries (8)
    sprites/enemies/bog-wyrm-shard.png   a piece of the dry coat, in cells of 20 x 20: six of them; it turns (4), and lies there in crumbs (2)
    sprites/enemies/bog-wyrm-maw.png     its mouth, open in the floor, in cells of 128 x 84, its middle at (64, 42): it opens (4), it turns (8), it shuts (4)
    sprites/enemies/bog-wyrm-swirl.png   the mud that turns round it and draws in what stands on it, 272 x 178, eight drawings that go round
    sprites/enemies/bog-wyrm-marsh.png   the floor, 240 x 304: it cracks (5), and in the end the water comes back (7) and lies there (4)
    sprites/enemies/bog-wyrm-lily.png    and what opens on it, in cells of 28 x 24, on the water at (14, 16): four drawings
    sprites/enemies/bog-wyrm-word.png    what it says, letter by letter: G L R B H I C !, in cells of 22 x 26, its foot at (11, 18), two drawings each

    python3 -m handdrawn.bogwyrm.things [name ...]
"""
import math
import os
import random
import sys
from concurrent.futures import ProcessPoolExecutor

from PIL import Image

from builders.common import out
from lib.pen import Canvas, Part, compose, curve, flat, ribbon
from lib.wide import FOOT, GRASS, LEFT, RIGHT, Temple

from .drawing import whole
from .growth import lip, pool, ring_of
from .palette import DARK, PAL
from .skeleton import mix, near

TAU = math.tau
RIM = 14                                            # px of canvas round a cell, so that the pen has room at its edges
FLOOR = {'0': (40, 29, 50), '7': (60, 46, 66), '8': (98, 81, 92), '9': (118, 99, 104), 'X': (128, 108, 110), 'Y': (150, 130, 126), 'Z': (174, 154, 144)}   # the dry marsh: a crack, its edge; a plate in the shade, two that lie flat, the edge in the light
INK = {**PAL, **FLOOR}
SHADE = {**DARK, '0': 'o', '7': '0', '8': '7', '9': '8', 'X': '8', 'Y': '9', 'Z': 'X'}


def room(w, h, x, y):
    return Canvas(w + 2 * RIM, h + 2 * RIM, x + RIM, y + RIM)


def cell(cv, parts, least=((3, '654321'), (3, 'fedcba'))):
    parts = [p for p in parts if p.mask.getbbox()]
    im = flat(compose(parts, SHADE, least=least), INK) if parts else Image.new('RGBA', (cv.w, cv.h))
    x0, y0, x1, y1 = im.getbbox() or (RIM, RIM, RIM, RIM)
    if min(x0, y0) < RIM or x1 > cv.w - RIM or y1 > cv.h - RIM:
        raise SystemExit(f'it is cut off: {x0 - RIM, y0 - RIM, x1 - RIM, y1 - RIM} in {cv.w - 2 * RIM, cv.h - 2 * RIM}')
    return im.crop((RIM, RIM, cv.w - RIM, cv.h - RIM))


def oval(r, d, x=0.0, z=0.0, n=40, rough=0.0, seed=0):
    return [(x + r * k * math.cos(TAU * i / n), z + d * k * math.sin(TAU * i / n)) for i in range(n) for k in (1 + rough * (math.sin(5 * TAU * i / n + seed) + .7 * math.sin(8 * TAU * i / n + 2 * seed)),)]


# ---- the words for what lies and flies
def slab(p, x, z, big, turn, tilt=0.0, tones='XY8', seed=0):
    """A plate of the dry floor, or of the dry coat: a rough piece with a thick edge. tilt: how far it stands up."""
    rnd = random.Random(seed)
    n = 5 + seed % 2
    pts = []
    for k in range(n):
        a = turn + TAU * (k + .5 * rnd.random()) / n
        r = big * (.78 + .34 * rnd.random())
        pts.append((x + r * math.cos(a), z + r * math.sin(a) * (.5 + .5 * abs(tilt)) + r * math.cos(a) * tilt * .7))
    thick = max(1.4, big * .3)
    p.fill([(q, w - thick) for q, w in pts], tones[2])
    p.fill([q for a, b in zip(pts, pts[1:] + pts[:1]) for q in (a, b, (b[0], b[1] - thick), (a[0], a[1] - thick))][:0] or pts, tones[0])
    for a, b in zip(pts, pts[1:] + pts[:1]):
        p.fill([a, b, (b[0], b[1] - thick), (a[0], a[1] - thick)], tones[2])
    p.fill(pts, tones[0])
    mx, mz = sum(q[0] for q in pts) / n, sum(q[1] for q in pts) / n
    p.tone([mix((mx - big * .2, mz + big * .16), q, .62) for q in pts], tones[1])
    p.tone([mix((mx + big * .14, mz - big * .1), q, .6) for q in pts], tones[0])
    return p


def blob(p, x, z, r, way=(0, 0)):
    """A lump of wet mud; way: how far it is drawn out as it flies."""
    n = 18
    pts = []
    for k in range(n):
        a = TAU * k / n
        c, s = math.cos(a), math.sin(a)
        along = c * way[0] + s * way[1]
        pts.append((x + r * c - max(0, -along) * way[0] / (math.hypot(*way) or 1), z + r * s - max(0, -along) * way[1] / (math.hypot(*way) or 1)))
    p.fill(pts, '3')
    p.tone([(q - r * .22, w + r * .2) for q, w in pts], '4')
    if r > 2.2:
        p.tone(oval(r * .42, r * .34, x - r * .32, z + r * .36, 10), '5')
        p.stamp(['W'] if r < 4 else ['WW', '6.'], near(x - r * .45), near(z + r * .55))
    p.tone([(q, w - r * 1.5) for q, w in oval(r, r * .8, x, z, 14)], '2')
    return p


def lobes(cv, r, high, flare, n, back, seed=0, wide=4.4, name='mud'):
    """A crown of mud, thrown up: fat arms of it, round at their ends. The half of it that is behind, or the half before us."""
    p = Part(cv, f'{name} behind' if back else name)
    rnd = random.Random(seed)
    arms = []
    for k in range(n):
        a = TAU * (k + .6 * rnd.random()) / n
        arms.append((a, high * (.55 + .45 * rnd.random()), flare * (.6 + .6 * rnd.random()), wide * (.8 + .4 * rnd.random())))
    arc = sorted((TAU * k / 48 for k in range(48)), key=lambda a: math.cos(a))
    arc = [a for a in arc if (math.sin(a) > -.02) == back]
    low = [(r * math.cos(a), r * .5 * math.sin(a)) for a in arc]
    top = [((r + flare * .16) * math.cos(a), r * .5 * math.sin(a) + high * (.36 + .06 * math.sin(6 * a + seed))) for a in arc]
    if high > 2:
        p.fill(low + top[::-1], '2' if back else '3')
        if not back:
            p.tone(ribbon([(x - .6, z - 1.2) for x, z in top], [2.2] * len(top)), '4')
    for a, up, out_, w in sorted(arms, key=lambda q: -math.sin(q[0])):
        if (math.sin(a) > 0) != back:
            continue
        x, z = r * math.cos(a), r * .5 * math.sin(a)
        tip = x + out_ * math.cos(a), z + up
        way = curve([(x, z, False), (x + out_ * .3 * math.cos(a), z + up * .6, False), (*tip, False)], False, 6)
        m = len(way) - 1
        w_ = [w * (1.7 - .9 * (i / m) ** .8) for i in range(m + 1)]
        p.fill(ribbon(way, w_), '2' if back else '3')
        p.fill(oval(w * .56, w * .62, *tip, 12), '2' if back else '3')
        p.tone(ribbon([(q - w * .16, s) for q, s in way], [q * .5 for q in w_]), '3' if back else '4')
        p.tone(oval(w * .34, w * .34, tip[0] - w * .16, tip[1] + w * .14, 10), '3' if back else '5')
        if not back:
            p.stamp(['W'], near(tip[0] - w * .3), near(tip[1] + w * .3))
    return whole(p) if p.mask.getbbox() else p


def puddle(cv, r, d, dry=0, name='puddle', seed=0):
    """Mud that lies there: wet and shining; dry: 1 pale at its edge, 2 pale all over, 3 in pieces."""
    p = Part(cv, name, edge='o' if not dry else 'O')
    if dry < 3:
        p.fill(oval(r, d, rough=.07, seed=seed), '3' if dry < 1 else 'c')
        p.tone(oval(r * .84, d * .8, -r * .05, d * .1, rough=.07, seed=seed), '4' if dry < 1 else 'd')
        if dry < 2:
            p.tone(oval(r * .7, d * .62, r * .04, -d * .08, rough=.08, seed=seed + 1), '3')
            p.tone(ribbon([(-r * .5, d * .22), (-r * .22, d * .44), (r * .1, d * .46)], [1, 1.6, 1]), '6')
        else:
            for a in range(5):
                q = TAU * (a + .3 * math.sin(a * 3 + seed)) / 5
                p.line([(r * .1 * math.cos(q + 1), d * .1), (r * .55 * math.cos(q), d * .55 * math.sin(q)), (r * math.cos(q + .16), d * math.sin(q + .16))], 'O')
    else:
        rnd = random.Random(seed)
        for k in range(6):
            a = TAU * (k + rnd.random() * .5) / 6
            slab(p, r * .62 * math.cos(a), d * .62 * math.sin(a), max(1.6, r * .2), a, 0, 'dec', k)
    return p


# ---- where its holes open and close
def hole(k, i):
    cv = room(76, 48, 38, 24)
    if i < 4:
        if i == 0:                                  # the floor gives way: cracks, and the first pieces tip in
            p = Part(cv, 'cracks', edge=None, crease=False)
            for a in range(7):
                q = TAU * (a + .25 * math.sin(a * 2.3)) / 7
                p.fill(ribbon([(3 * k * math.cos(q), 2 * k * math.sin(q)), (13 * k * math.cos(q + .12), 7 * k * math.sin(q + .12)), (24 * k * math.cos(q - .05), 12.6 * k * math.sin(q - .05))], [2, 1.6, .9]), '0')
            p.fill(oval(6 * k, 3.4 * k, rough=.12), '0')
            return cell(cv, [p])
        big = (0, .56, .86, 1.06)[i] * k
        return cell(cv, [pool(cv, big), lip(cv, big)])
    j = i - 4
    if j == 0:
        p = Part(cv, 'still')
        p.fill(ring_of(.9, k), '3')
        p.tone(ring_of(.6, k, up=.6, aside=-.6), '4')
        p.tone(ring_of(-.6, k), '3')
        p.tone(ribbon([(x * .6, z * .6) for x, z in ring_of(0, k)[4:20]], [1.2] * 16), '5')
        return cell(cv, [p])
    r, d = 27.4 * k * (1, 1, .97, .92, .86)[j], 14.4 * k * (1, 1, .97, .92, .86)[j]
    if j < 4:
        p = puddle(cv, r, d, (0, 1, 2, 2)[j], seed=3)
        p.edge = ('o', 'O', '7', '8')[j]
        im = cell(cv, [p])
        if j == 3:                                  # it is the floor again, but for its cracks
            im = Image.eval(im, lambda q: q)
            px = im.load()
            turn = {PAL['d']: FLOOR['X'], PAL['c']: FLOOR['9'], PAL['O']: FLOOR['7'], PAL['b']: FLOOR['8'], PAL['e']: FLOOR['Y']}
            for y in range(im.height):
                for x in range(im.width):
                    if px[x, y][3]:
                        px[x, y] = (*turn.get(px[x, y][:3], px[x, y][:3]), 255)
        return im
    p = Part(cv, 'cracks', edge=None, crease=False)
    for a in range(5):
        q = TAU * (a + .3 * math.sin(a * 3 + 3)) / 5
        p.fill(ribbon([(r * .1 * math.cos(q + 1), d * .1), (r * .55 * math.cos(q), d * .55 * math.sin(q)), (r * .9 * math.cos(q + .16), d * .9 * math.sin(q + .16))], [1, 1, .8]), '7')
    return cell(cv, [p])


# ---- the floor over it, as it goes by underneath: its plates stand up along their inner edges and fall back
CORNERS = [[(0, 34, 17), (62, 30, 16), (118, 26, 17), (188, 36, 16), (246, 30, 17), (304, 32, 16)],
           [(24, 36, 16), (88, 28, 17), (142, 30, 16), (206, 30, 17), (262, 34, 16), (326, 28, 17)],
           [(8, 30, 17), (70, 36, 16), (136, 32, 17), (194, 28, 16), (252, 32, 17), (314, 30, 16)]]          # a plate: where it lies round the middle, how broad (degrees each way), how far out


def heave(kind, i):
    cv = room(56, 44, 28, 28)
    rnd = random.Random(kind * 7 + 3)
    up = (.22, .7, 1.0, .84, .5, .2, 0)[i]
    under = Part(cv, 'under', edge=None, crease=False)
    parts = [under]
    if i == 6:
        for a, _, _ in CORNERS[kind]:
            q = math.radians(a + 30)
            under.fill(ribbon([(2 * math.cos(q), math.sin(q)), (9 * math.cos(q + .14), 4.8 * math.sin(q + .14)), (17 * math.cos(q), 9 * math.sin(q))], [1.6, 1.2, .8]), '7')
        return cell(cv, parts)
    under.fill(oval(19, 10, rough=.05, seed=kind), '0')
    if up > .3:                                     # its back, under them
        under.fill(oval(12.5, 5 + 6 * up, 0, 5.6 * up, rough=.03, seed=kind), '2')
        under.tone(oval(9, 4 + 4 * up, -2, 6.6 * up + 1, rough=.03, seed=kind), '3')
        under.tone(oval(5, 2 + 2 * up, -3.4, 9 * up + 1, rough=.03, seed=kind), '4')
    for n, (a, half, far) in sorted(enumerate(CORNERS[kind]), key=lambda q: -math.sin(math.radians(q[1][0]))):
        inner = 5.5 + 2.6 * up
        lift = (9.6 + 2 * rnd.random()) * up
        pts = []
        for d, r, z in ((-half * .82, far + 3, 0), (half * .82, far + 2, 0), (half * .5, inner, lift), (-half * .56, inner + 1, lift * .9)):
            q = math.radians(a + d)
            pts.append((r * math.cos(q), r * .54 * math.sin(q) + z))
        p = Part(cv, f'plate {n}', edge='0')
        front = math.sin(math.radians(a)) < .1
        thick = 2.6
        p.fill([(x, z - thick) for x, z in pts] , '8')
        for k in range(4):
            c, d = pts[k], pts[(k + 1) % 4]
            p.fill([c, d, (d[0], d[1] - thick), (c[0], c[1] - thick)], '8')
        light = math.cos(math.radians(a - 130)) > .1
        p.fill(pts, 'X' if light else '9')
        p.tone(ribbon([pts[3], pts[2]], [1.6, 1.6]), 'Z' if light else 'Y')
        if light:
            p.tone(ribbon([pts[0], pts[3]] if a > 90 else [pts[1], pts[2]], [1.3, 1.3]), 'Y')
        parts.append(p)
    if 1 <= i <= 4:
        crumbs = Part(cv, 'crumbs', edge='7', crease=False)
        for k in range(4):
            a = TAU * (k + rnd.random()) / 4
            crumbs.stamp(['YX', 'X8'] if k % 2 else ['Y'], near((9 + 4 * i) * math.cos(a)), near(17 * up + 3 - 4 * (i - 2) * (i > 2) + 4 * math.sin(a)))
        parts.append(crumbs)
    return cell(cv, parts)


# ---- where it breaks through
def burst(i):
    cv = room(128, 96, 64, 70)
    parts = []
    r, high, flare, wide = ((12, 10, 4, 7), (17, 34, 11, 7), (21, 42, 19, 6.4), (24, 33, 25, 5.6), (27, 17, 27, 4.8), (29, 7, 18, 3.8), (0, 0, 0, 0), (0, 0, 0, 0))[i]
    fly = (i + .7) / 6.4
    rnd = random.Random(12)
    if high:
        parts.append(lobes(cv, r, high, flare, 9, True, 4, wide))
    flat_ = Part(cv, 'splash', edge=None if i > 5 else 'o', crease=False)
    if i >= 4:
        for k in range(12):
            a = TAU * (k + .5 * rnd.random()) / 12
            far = 27 + 9 * rnd.random() + 1.6 * (i - 4)
            blob_ = max(1.0, (3.4 - .8 * (i - 4)) * (.6 + .5 * rnd.random()))
            flat_.fill(oval(blob_ * 1.7, blob_ * .8, far * math.cos(a), far * .5 * math.sin(a), 12), '3' if i < 7 else '9')
        parts.insert(0, flat_)
    rnd = random.Random(5)
    for k in range(11):                             # plates of the floor and lumps of mud, thrown out
        a, far, up = TAU * (k + .5 * rnd.random()) / 11, 30 + 16 * rnd.random(), 44 + 26 * rnd.random()
        t = fly * (1 + .24 * rnd.random())
        z = 4 * up * t * (1 - t)
        x, y = (6 + far * t) * math.cos(a), (6 + far * t) * .5 * math.sin(a)
        if not (0 < t < 1) or z <= 0 or y + z > 62:
            continue
        p = Part(cv, f'thrown {k}', edge='7' if k % 2 else 'o')
        if k % 2:
            slab(p, x, y + z, 4.6 + 2 * rnd.random(), a + 4 * t, math.sin(9 * t + k), 'XY8', k)
        else:
            blob(p, x, y + z, 2 + 1.6 * rnd.random(), (3 * math.cos(a), 5 * (1 - 2 * t)))
        parts.append(p)
    if high:
        parts.append(lobes(cv, r, high * .8, flare, 9, False, 9, wide * 1.06))
    return cell(cv, parts)


# ---- a gob of it, shaken off
def gob(i):
    cv = room(80, 64, 40, 44)
    if i < 4:
        p = Part(cv, 'gob')
        s = (1, 1.12, 1, .9)[i]
        n = 24
        pts = [((8.4 * s + 1.1 * math.sin(3 * a + i * 1.5)) * math.cos(a), (8.4 / s + 1.1 * math.sin(2 * a - i * 1.5)) * math.sin(a)) for a in (TAU * k / n for k in range(n))]
        p.fill(pts, '3')
        p.tone([(x - 1.6, z + 1.6) for x, z in pts], '4')
        p.tone([(x + 1.8, z - 3.8) for x, z in pts], '3')
        p.tone([(x * .5 - 2.2, z * .44 + 3) for x, z in pts], '5')
        p.tone([(x * .9, z - 12.7) for x, z in pts], '2')
        p.stamp(['WW', 'W6', '6.'], -5, 6)
        bits = Part(cv, 'bits', edge=None, crease=False)
        for k in range(3):
            a = TAU * (k / 3 + i / 12)
            bits.stamp(['55', '33'], near(13 * math.cos(a)), near(5 + 8 * math.sin(a) + 4))
        return cell(cv, [p, bits])
    j = i - 4
    if j < 4:                                       # it lands
        r, high, flare, wide = ((9.6, 18, 7, 4.6), (13.8, 23, 11, 4.4), (17.4, 15, 12, 3.7), (19.4, 5.4, 5.4, 3))[j]
        parts = [puddle(cv, r + 4, (r + 4) * .5, seed=2), lobes(cv, r, high, flare, 9, True, 2, wide), lobes(cv, r, high * .84, flare, 9, False, 6, wide)]
        if j < 3:
            fly = Part(cv, 'bits', edge=None, crease=False)
            for k in range(8):
                a = TAU * (k + .4) / 8
                fly.stamp(['55', '33'] if k % 2 else ['5', '3'], near((11 + 7 * j) * math.cos(a)), near((19, 30, 21)[j] + 5.4 * math.sin(a * 2)))
            parts.append(fly)
        return cell(cv, parts)
    return cell(cv, [puddle(cv, (23.4, 23.4, 22.6, 22)[j - 4], (11.8, 11.8, 11.4, 11)[j - 4], j - 4, seed=2)])


# ---- a piece of the dry coat: it is violet inside, and it turns as it flies
def shard(kind, i):
    cv = room(20, 20, 10, 10)
    p = Part(cv, 'shard', edge='O')
    big = (6.0, 5.2, 4.6, 4.0, 3.4, 2.6)[kind]
    if i < 4:
        inside = i == 2
        slab(p, 0, .6, big, kind + TAU * i / 7, (0, .8, .1, -.8)[i], '324' if inside else ('dec', 'dfb')[kind % 2], kind + 3)
    else:
        rnd = random.Random(kind)
        p = Part(cv, 'crumbs', edge='O' if i == 4 else None)
        for k in range(5 if i == 4 else 4):
            x, z = (big + 1) * .9 * (2 * rnd.random() - 1), 1.6 * (2 * rnd.random() - 1) - 1
            p.stamp((['de', 'cd'] if k % 2 else ['ed', '.c']) if i == 4 else ['d' if k % 2 else 'c'], near(x), near(z))
    return cell(cv, [p], least=())


# ---- its mouth, open in the floor
def maw(i):
    cv = room(128, 84, 64, 42)
    phase = 0.0
    if i < 4:
        k = (.34, .66, 1.05, 1.0)[i]
    elif i < 12:
        k, phase = 1 + .03 * math.sin(TAU * (i - 4) / 8), (i - 4) / 8
    else:
        k = (1.08, .8, .42, .16)[i - 12]
    R, D = 46 * k, 26.6 * k
    p = Part(cv, 'mouth')
    p.fill(oval(R + 7.4 * min(1, k), D + 4.8 * min(1, k), rough=.018, seed=1), '4')           # its lip: heaped mud, lit from the upper left
    p.tone(oval(R + 6.2, D + 3.8, -1.3, 1.2, rough=.018, seed=1), '5')
    p.tone(oval(R + 5, D + 3, 1.1, -1, rough=.018, seed=1), '4')
    p.tone(oval(R + 2.6, D + 1.4, 0, 0, rough=.018, seed=1), 'n')                               # the gum
    p.tone(oval(R, D, 0, -.8), 'M')
    folds = 6
    for f in range(folds):                                                                  # its throat, ring by ring, going down and round
        t = (f + (phase * 2) % 1) / folds
        s = 1 - t * .86
        x, z = .5 * math.sin(TAU * phase + t * 5) * 4 * t, -7.4 * t * k
        ch = 'nMMmmkkk'[min(7, int(t * 8))]
        dark = 'MmmmkkkO'[min(7, int(t * 8))]
        p.tone(oval(R * s, D * s, x, z, rough=.03, seed=f + TAU * phase), dark)
        p.tone(oval(R * s - 1.7, D * s - 1.2, x, z - .4, rough=.03, seed=f + TAU * phase), ch)
    p.tone(oval(R * .22, D * .2, 0, -6.6 * k), 'k')
    p.tone(oval(R * .15, D * .12, 0, -6.8 * k), 'o')
    parts = [p]
    n = 13
    teeth = {True: Part(cv, 'fangs behind'), False: Part(cv, 'fangs')}
    for j in range(n):                                                                      # fangs of mud, that hang inwards from its lip
        a = TAU * (j + .24 * math.sin(j * 2.1)) / n + .12 * math.sin(TAU * phase + j)
        long = (12.8 + 4 * math.sin(j * 4.3)) * min(1, k) ** .7
        root = (R + 2) * math.cos(a), (D + 1.2) * math.sin(a)
        tip = root[0] - long * math.cos(a), root[1] - long * .72 * math.sin(a) - 2.2
        q = teeth[math.sin(a) > 0]
        way = [root, mix(root, tip, .5), tip]
        q.fill(ribbon(way, [8 * min(1, k), 5.2 * min(1, k), 1.3]), '3')
        q.tone(ribbon([(x - .8, z + .5) for x, z in way], [4, 2.6, .9]), '4')
        q.stamp(['6'], near(root[0] - long * .28 * math.cos(a) - .6), near(root[1] - long * .2 * math.sin(a) + .4))
    parts += [teeth[True], teeth[False]]
    if i >= 13:                                                                             # it has shut: mud folds over
        shut = Part(cv, 'shut')
        shut.fill(oval(R + 6, D + 4, rough=.03, seed=2), '3')
        shut.tone(oval(R + 3.6, D + 2.4, -1, 1, rough=.03, seed=2), '4')
        shut.tone(oval(R * .8, D * .7, 0, 0), '3')
        shut.tone(ribbon([(-R * .7, 0), (-R * .2, -1.6), (R * .3, .8), (R * .7, -.4)], [1, 2.4, 2.4, 1]), '1')
        shut.tone(ribbon([(-R * .7, 2), (-R * .2, .8), (R * .3, 3)], [1, 1.4, 1]), '6')
        parts = [shut]
        if i == 13:
            parts = [lobes(cv, 27, 17, 12, 9, True, 3, 4.6), shut, lobes(cv, 30, 15, 12, 9, False, 5, 4.6)]
    return cell(cv, parts)


# ---- the mud that turns round it. Pixel by pixel: arms of it wind inwards, each row a little faster than the one outside it
def swirl():
    w, h, frames = 272, 178, 8
    res = Image.new('RGBA', (w * frames, h))
    R, D = 126.0, 79.0
    ramp = [PAL['1'], PAL['2'], PAL['3'], PAL['4'], PAL['5'], PAL['6']]
    for f in range(frames):
        im = Image.new('RGBA', (w, h))
        px = im.load()
        for y in range(h):
            for x in range(w):
                u, v = (x + .5 - w / 2) / R, (y + .5 - h / 2) / D
                r = math.hypot(u, v)
                a = math.atan2(v, u)
                edge = 1 - .035 * (1 + math.sin(7 * a - TAU * f / frames)) - .025 * math.sin(11 * a + 1)
                if r > edge:
                    continue
                wind = a * 3 + 7.4 * math.log(r + .12) - TAU * f / frames                   # three arms, wound tighter towards the middle
                s = math.sin(wind) + .35 * math.sin(wind * 2 + 1.2 + 3 * r)
                tone = 2 if s > -.55 else 1
                if s > .62:
                    tone = 3
                if s > 1.02 and (x + y) % 9:
                    tone = 4 if u + v < .35 else 3
                if s > 1.19 and u + v < .1:
                    tone = 5
                tone -= (r < .56) + (r < .42)
                if r > edge - .03 * (1.2 + math.sin(a)):                                    # its rim: a dark line, and the floor's edge over it
                    tone = 0
                px[x, y] = (*ramp[max(0, tone)], 255)
        # pieces of the floor, drawn in
        cv = Canvas(w, h, w // 2, h // 2)
        parts = []
        for k in range(12):
            t = ((k / 12) + f / frames / 4) % 1
            r = .92 - .52 * t
            a = -(TAU * k * .382 + 2.4 * t + 1.2 * t * t)
            p = Part(cv, f'piece {k}', edge='1')
            slab(p, R * r * math.cos(a), D * r * math.sin(a), 6.4 - 3.4 * t, a, .3 * math.sin(k + 6 * t), 'XY8', k)
            parts.append(p)
        im.alpha_composite(flat(compose(parts, SHADE), INK))
        res.paste(im, (f * w, 0))
    return res


# ---- the marsh that dried up: the floor cracks into plates; and the water, when it comes back up through the cracks
WATER = [(40, 76, 118), (52, 104, 142), (76, 140, 166), (110, 178, 186), (166, 220, 206), (244, 255, 240)]
MIDDLE = 120 - LEFT, 176
CRACKING, RISING, LYING = 5, 7, 4


def marsh():
    """Sixteen drawings, eight in a row. The mud lies over all the temple's floor, up to the grass on both sides."""
    temple = Temple()
    w, h = RIGHT - LEFT, FOOT
    rnd, wide, deep = random.Random(21), 30, 19
    sites = {}
    for j in range(-1, h // deep + 2):
        for i in range(-1, w // wide + 2):
            sites[i, j] = i * wide + (15 if j % 2 else 0) + rnd.uniform(-9, 9), j * deep + rnd.uniform(-5.5, 5.5), rnd.random()
    who, edge = {}, {}
    for y in range(40, h):
        j = y // deep
        for x in range(w):
            if temple.what(x + LEFT, y):
                continue
            X = x + 1.6 * math.sin(y * .31) + 1.1 * math.sin(y * .13 + x * .07)
            Y = y + 1.3 * math.sin(x * .27 + 1) + 1.0 * math.sin(x * .11 - y * .05)
            i, best = int(X // wide), []
            for b in range(j - 2, j + 3):
                for a in range(i - 2, i + 3):
                    if (a, b) in sites:
                        cx, cy, _ = sites[a, b]
                        best.append((math.hypot(X - cx, (Y - cy) / .62), (a, b)))
            best.sort()
            who[x, y], edge[x, y] = best[0][1], best[1][0] - best[0][0]
    # the plates that are mud: not where jars and rubble stand along the wall
    mud = {k for k, (x, y, _) in sites.items() if 70 + 5 * math.sin(x * .05) < y < 291}
    when = {k: math.hypot(x - MIDDLE[0], (y - MIDDLE[1]) / .8) / 40 + .7 * n for k, (x, y, n) in sites.items()}          # in which drawing it dries out
    last = max(when[k] for k in mud)
    res = Image.new('RGBA', (w * 8, h * 2))
    pal = {k: (*c, 255) for k, c in FLOOR.items()}

    def crack(x, y, more=0.0):
        n = sites[who[x, y]][2]
        return edge[x, y] < 1.5 + .9 * math.sin(x * .09 + y * .13 + 6 * n) + more

    def plate(x, y):
        """The tone of the dry floor there."""
        if crack(x, y):
            return '0' if crack(x, y, -1.2) else '7'
        a, b = (x - 1, y - 1), (x + 1, y + 1)
        if a in who and (crack(*a) or who[a] != who[x, y]):
            return 'Y' if (x + 2 * y) % 11 else 'Z'
        if b in who and (crack(*b) or who[b] != who[x, y]):
            return '8'
        n = sites[who[x, y]][2]
        # a hair of a crack across some of the bigger plates
        if n > .45 and abs(math.sin(x * (.07 + .05 * n) + y * (.19 - .1 * n) + 9 * n)) < .035 and edge[x, y] > 3:
            return '8'
        return 'X' if n > .5 else '9'
    dry = {q: plate(*q) for q in who if who[q] in mud}
    for f in range(CRACKING):
        px = Image.new('RGBA', (w, h))
        p = px.load()
        for q, ch in dry.items():
            t = when[who[q]] / last * CRACKING * .92
            if t < f + .3 or f == CRACKING - 1:
                p[q] = pal[ch]
            elif t < f + 1.5 and ch in '07':        # the cracks run on ahead
                p[q] = pal['7' if ch == '0' else '8']
        res.paste(px, (f % 8 * w, f // 8 * h))
    far = {q: math.hypot(q[0] - MIDDLE[0], (q[1] - MIDDLE[1]) / .8) for q in dry}
    rnd = random.Random(8)
    spots = {}
    for j in range(-2, h // 17 + 3):
        for i in range(-2, w // 32 + 3):
            spots[i, j] = i * 32 + (16 if j % 2 else 0) + rnd.uniform(-9, 9), j * 17 + rnd.uniform(-5, 5), rnd.uniform(0, TAU), rnd.choice((-1, 1))
    for f in range(RISING + LYING):
        px = Image.new('RGBA', (w, h))
        p = px.load()
        lying = f >= RISING
        t = TAU * (f - RISING) / LYING
        now = {k: (x + 4 * math.cos(t * way + beat), (y + 2.4 * math.sin(t * way + beat)) / .56) for k, (x, y, beat, way) in spots.items()}
        for q, ch in dry.items():
            x, y = q
            level = 40.0 if lying else ((f + 1) * 62 - far[q]) / 11 + .8 * math.sin(x * .2 + y * .3)
            under = level - edge[q]
            if under < 0:
                p[q] = pal[ch]
                continue
            tone = 0 if ch == '0' else 1 if ch in '78' else 2                                # the plates show through it
            if not lying:
                if under < 1.5:
                    tone = 5 if (x + y) % 5 else 4
                elif under < 3.4:
                    tone = 3
            else:
                X, U = x + 5 * math.sin(y * .11 + t), (y + 3 * math.sin(x * .07 - t)) / .56
                i, j, first, second = int(X // 32), y // 17, 1e9, 1e9
                for b in range(j - 1, j + 3):
                    for a in range(i - 1, i + 2):
                        if (a, b) in now:
                            cx, cy = now[a, b]
                            d = (X - cx) * (X - cx) + (U - cy) * (U - cy)
                            if d < first:
                                first, second = d, first
                            elif d < second:
                                second = d
                gap = math.sqrt(second) - math.sqrt(first)
                swell = math.sin(y * .05 + x * .013 - t) + .6 * math.sin(y * .02 - x * .03 + 2 + t)
                if gap < 1.0 and swell > .9:
                    tone = 5
                elif gap < 1.7 and swell > 0:
                    tone = 4
                elif gap < 2.7 and swell > -.9:
                    tone = 3
            if any(n not in dry and (n in who or temple.what(n[0] + LEFT, n[1]) == GRASS) for n in ((x, y - 1), (x - 1, y), (x + 1, y), (x, y + 1))):    # its shore
                tone = 4
            p[q] = (*WATER[tone], 255)
        res.paste(px, ((CRACKING + f) % 8 * w, (CRACKING + f) // 8 * h))
    return res


# ---- a lily, when the water is back: its leaf comes up, the bud, and it opens
def lily(i):
    cv = room(28, 24, 14, 16)
    leaf = Part(cv, 'leaf', edge='H')
    r = (7.5, 9.6, 10, 10)[i]
    leaf.fill([(0, .4)] + [(r * math.cos(math.radians(a)), r * .5 * math.sin(math.radians(a))) for a in range(-52, 292, 12)], 'I')
    leaf.tone([(-1, 1)] + [((r - 1.4) * math.cos(math.radians(a)) - .8, (r - 1.4) * .46 * math.sin(math.radians(a)) + .6) for a in range(-30, 270, 12)], 'J')
    for a in (20, 80, 140, 200):
        leaf.line([(0, .6), (r * .8 * math.cos(math.radians(a)), r * .4 * math.sin(math.radians(a)) + .4)], 'I')
    leaf.tone(oval(2.4, 1, -4, 2.2), 'K')
    parts = [leaf]
    if i:
        rows = {1: [(0, 8.4, 3.6, 'Q'), (-.8, 7.6, 1.8, 'R')],
                2: [(-4.6, 6.4, 3, 'P'), (4.6, 6.2, 3, 'P'), (0, 8.6, 3.6, 'Q'), (-2.4, 7.4, 3, 'Q'), (2.4, 7.2, 3, 'Q'), (0, 6, 3, 'R')],
                3: [(-4, 8.4, 3, 'P'), (4, 8.2, 3, 'P'), (0, 9.4, 3.4, 'Q'), (-7.6, 4.4, 3, 'Q'), (7.6, 4.2, 3, 'Q'), (-4.6, 5.2, 3.2, 'R'), (4.6, 5, 3.2, 'R'), (0, 4.4, 3.4, 'R')]}[i]
        for k, (x, z, w, ch) in enumerate(rows):
            p = Part(cv, f'petal {k}', edge='P')
            way = curve([(x * .16, .4, False), (x * .8, z * .46, False), (x, z, False)], False, 4)
            m = len(way) - 1
            p.fill(ribbon(way, [max(.8, w * math.sin(math.pi * (.16 + .84 * j / m)) ** .7) for j in range(m + 1)]), ch)
            parts.append(p)
        if i == 3:
            heart = Part(cv, 'heart', edge=None, crease=False)
            heart.stamp(['.F.', 'FEF', '.E.'], -1, 5)
            parts.append(heart)
    return cell(cv, parts, least=())


# ---- what it says: fat strokes of mud, 10 wide and 13 high. What Lio's lantern makes it say is lit
LETTERS = {'G': [[(8.6, 10), (6.6, 12.2), (3.4, 12), (1.2, 9), (1.2, 4.4), (3.4, 1.2), (6.8, 1.2), (8.8, 3.4), (8.6, 6), (5.6, 6)]],
           'L': [[(1.8, 12.4), (1.6, 6), (1.8, 1.4), (5, 1.2), (8.6, 1.4)]],
           'R': [[(1.6, .8), (1.6, 6), (1.6, 12)], [(1.6, 12), (6.4, 12), (8.4, 9.6), (6.6, 6.8), (2, 6.4)], [(4.6, 6.2), (8.8, .8)]],
           'B': [[(1.6, 1), (1.6, 6), (1.6, 12)], [(1.6, 12), (6, 12), (7.8, 9.6), (6, 7), (2, 6.8)], [(5.4, 6.8), (8.6, 4.2), (6.6, 1.2), (1.6, 1.2)]],
           'H': [[(1.4, 12), (1.6, .8)], [(8.6, 12), (8.4, .8)], [(1.6, 6.4), (8.4, 6.6)]],
           'I': [[(5, 12), (5, .8)], [(2, 12), (8, 12)], [(2, 1), (8, 1)]],
           'C': [[(8.6, 10), (6.6, 12.2), (3.4, 12), (1.2, 9), (1.2, 4.4), (3.4, 1.2), (6.6, 1.2), (8.8, 3.2)]],
           '!': [[(5, 12.4), (5, 5.4)], [(5, 1.4), (5, .8)]]}
DRIPS = {'G': (3, 6), 'L': (6, 5), 'R': (1.6, 6), 'B': (5, 6)}


def word(ch, i):
    """The second drawing is squashed: it lands."""
    cv = room(22, 26, 11, 18)
    lit = ch not in DRIPS
    p = Part(cv, 'letter', edge='A' if lit else 'o')
    wide, high = (1, 1) if i == 0 else (1.16, .82)
    for line in LETTERS[ch]:
        way = [((x - 5) * wide, z * high) for x, z in line]
        way = curve([(x, z, False) for x, z in way], False, 4) if len(way) > 3 else way
        p.fill(ribbon(way, [3.3] * len(way)), 'G' if lit else '4')
    for line in LETTERS[ch]:
        way = [((x - 5) * wide - .5, z * high + .6) for x, z in line]
        way = curve([(x, z, False) for x, z in way], False, 4) if len(way) > 3 else way
        p.tone(ribbon(way, [1.7] * len(way)), 'V' if lit else '5')
    p.tone(oval(1.6, 1, (LETTERS[ch][0][0][0] - 5) * wide - .6, LETTERS[ch][0][0][1] * high + .2, 8), 'F' if lit else '6')
    if not lit:
        x, long = DRIPS[ch]
        p.fill(ribbon([((x - 5) * wide, 2), ((x - 5) * wide, -long * (.8 if i else .4))], [2.4, 1.8]), '4')
        p.fill(oval(1.5, 1.7, (x - 5) * wide, -long * (.8 if i else .4), 10), '4')
    return cell(cv, [p], least=())


def _leap(k, i):
    from . import whole as long_
    return long_.leap(k, i)


def _loop(k, i):
    from . import whole as long_
    return long_.loop(k, i)


ROWS = {'leap': [[(_leap, k, i) for i in range(12)] for k in range(16)],
        'loop': [[(_loop, k, i) for i in range(12)] for k in range(16)],
        'hole': [[(hole, k, i) for i in range(9)] for k in (.8, 1.0)],
        'heave': [[(heave, k, i) for i in range(7)] for k in range(3)],
        'burst': [[(burst, i) for i in range(8)]],
        'gob': [[(gob, i) for i in range(12)]],
        'shard': [[(shard, k, i) for i in range(6)] for k in range(6)],
        'maw': [[(maw, i) for i in range(16)]],
        'swirl': [[(swirl,)]],
        'marsh': [[(marsh,)]],
        'lily': [[(lily, i) for i in range(4)]],
        'word': [[(word, ch, i) for ch in LETTERS for i in range(2)]]}


def _one(job):
    try:
        return job[0](*job[1:])
    except SystemExit as e:
        return f'{job[0].__name__}{job[1:]}: {e}'


def build(names=None):
    jobs = [(name, j, i, job) for name in names or ROWS for j, row in enumerate(ROWS[name]) for i, job in enumerate(row)]
    jobs.sort(key=lambda q: q[0] not in ('marsh', 'swirl'))
    with ProcessPoolExecutor(7) as ex:
        done = list(ex.map(_one, [q[3] for q in jobs], chunksize=1))
    if any(isinstance(q, str) for q in done):
        raise SystemExit('\n'.join(q for q in done if isinstance(q, str)))
    sheets = {}
    for (name, j, i, _), im in zip(jobs, done):
        if name not in sheets:
            sheets[name] = Image.new('RGBA', (im.width * len(ROWS[name][0]), im.height * len(ROWS[name])))
        sheets[name].paste(im, (i * im.width, j * im.height))
    for name, im in sheets.items():
        where = out('sprites', 'enemies', f'bog-wyrm-{name}.png')
        im.save(where, optimize=True)
        print('wrote', where, im.size, os.path.getsize(where) // 1024, 'KB')


if __name__ == '__main__':
    build(sys.argv[1:])
