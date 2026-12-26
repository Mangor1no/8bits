"""What the Avalanche Troll's fight is played with, for the game (game/scripts/actors/avalanche_troll.gd, drift.gd) and the preview page (page/js/combat-troll.js).
All of it is snow, and all of it starts small and grows as it goes:

    sprites/enemies/avalanche-troll-ball.png      him, rolled up, in cells of 128 x 128, his foot at (64, 110): eight drawings of a turn; eight ways, from the right
                                                  clockwise, for each of three sizes (27, 37 and 48 px from his middle)
    sprites/enemies/avalanche-troll-snowball.png  a snowball, in cells of 76 x 76, its foot at (38, 68): a row for each of nine sizes (SIZES), and one with Lio in it;
                                                  six drawings of a turn for each of the eight ways
    sprites/enemies/avalanche-troll-heap.png      what is left where one bursts, in cells of 78 x 64, its foot at (39, 42): four sizes; it lands (2), lies (1), falls apart (4)
    sprites/enemies/avalanche-troll-burst.png     snow thrown up, in cells of 128 x 96, its foot at (64, 72): two sizes, eight drawings
    sprites/enemies/avalanche-troll-puff.png      powder snow, in cells of 36 x 36, its middle at (18, 18): five sizes, six drawings that roll on
    sprites/enemies/avalanche-troll-angel.png     him, flat on his belly, in cells of 160 x 120, his middle at (80, 64): he lands (1), his arms and legs go up and down (5), he lies
                                                  there (2); below them his shadow as he comes down (5), and the print that he leaves (1)
    sprites/enemies/avalanche-troll-sleeper.png   the heap that he sleeps in, in cells of 112 x 96, its foot at (56, 72): it breathes (4), two eyes open (2), it shakes (2)
    sprites/enemies/avalanche-troll-cornice.png   the snow that hangs over the back wall, 800 x 64: little, more, all of it (4), and how it cracks (3)
    sprites/enemies/avalanche-troll-snow.png      the snow on the floor, 400 x 304: how it settles (4), all of it, and all of it trodden down
    sprites/enemies/avalanche-troll-far.png       and on all that is seen beside it, 800 x 400: how it settles (4), and all of it
    sprites/enemies/avalanche-troll-caps.png      what of it lies on the two columns, in cells of 19 x 33
    sprites/enemies/avalanche-troll-clod.png      clods, in cells of 14 x 14: four of them; they turn (4), and lie there (2)
    sprites/enemies/avalanche-troll-word.png      what he says, letter by letter: G R U M B L E ! Z, in cells of 22 x 26, its foot at (11, 20), two drawings each

    python3 -m handdrawn.troll.things [name ...]
"""
import math
import os
import random
import sys
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager

from PIL import Image, ImageChops, ImageFilter

from builders.common import out
from lib.pen import Canvas, Part, compose, curve, flat, ribbon
from lib.plate import Frame, along, look, step
from lib.wide import FOOT, GRASS, HIGH, LEFT, RIGHT, STANDS, TEMPLE_OVER, WIDE, X0, Y0, Temple, darker, kept

from . import drawing, skeleton
from .drawing import SIDE, Eye, arm, ball, bobble, bulk, cap, cap_line, fringe, hand, head, hose, knit, leg, shag, skin, snow
from .palette import DARK, PAL
from .skeleton import Pose, mix, near, smooth
from .views import VIEWS

TAU = math.tau
RIM = 14                                            # px of canvas round a cell, so that the pen has room at its edges
WAYS = ['side', 'down-side', 'down', 'down-side-left', 'side-left', 'up-side-left', 'up', 'up-side']                  # from the right clockwise
SIZES = 4, 6, 8, 11, 14, 17, 20, 25, 31             # px from a snowball's middle: up to the fourth, one blow sends it back
HIM = 27, 37, 48
HEAPS = (13, 10), (17, 13), (21, 17), (27, 22)      # how broad and how high
PUFFS = 3, 5, 7.5, 10.5, 14
FLOOR = {'6': (104, 118, 170), '7': (146, 162, 204), '8': (160, 176, 213), '9': (182, 198, 229), 'X': (226, 236, 252),                    # the snow on the floor, calmer than he is
         'Y': (108, 122, 172), 'Z': (126, 141, 188), '0': (84, 96, 148),                                                                    # trodden down; its lip
         'B': (58, 36, 44), 'A': (98, 62, 50), 'K': (146, 98, 68), 'J': (52, 58, 104)}                                                       # Lio's boots, his trousers
INK = {**PAL, **FLOOR}
SHADE = {**DARK, 'B': 'o', 'A': 'B', 'K': 'A', 'J': 'o'}


def room(w, h, x, y):
    return Canvas(w + 2 * RIM, h + 2 * RIM, x + RIM, y + RIM)


def cell(cv, parts, least=((4, 'edcba'), (3, '54321'))):
    parts = [p for p in parts if p.mask.getbbox()]
    im = flat(compose(parts, SHADE, least=least), INK) if parts else Image.new('RGBA', (cv.w, cv.h))
    x0, y0, x1, y1 = im.getbbox() or (RIM, RIM, RIM, RIM)
    if min(x0, y0) < RIM or x1 > cv.w - RIM or y1 > cv.h - RIM:
        raise SystemExit(f'it is cut off: {x0 - RIM, y0 - RIM, x1 - RIM, y1 - RIM} in {cv.w - 2 * RIM, cv.h - 2 * RIM}')
    return im.crop((RIM, RIM, cv.w - RIM, cv.h - RIM))


def oval(r, d, x=0.0, z=0.0, n=40, rough=0.0, seed=0):
    return [(x + r * k * math.cos(TAU * i / n), z + d * k * math.sin(TAU * i / n)) for i in range(n) for k in (1 + rough * (math.sin(5 * TAU * i / n + seed) + .7 * math.sin(8 * TAU * i / n + 2 * seed)),)]


@contextmanager
def seen_from(deep):
    """With so much of the ground's depth in the picture: a ball is round where there is little of it, who lies on the ground is seen best with much."""
    was = skeleton.DEPTH, drawing.DEPTH, skeleton.View.at.__defaults__
    skeleton.DEPTH = drawing.DEPTH = deep
    skeleton.View.at.__defaults__ = (deep,)
    try:
        yield
    finally:
        skeleton.DEPTH, drawing.DEPTH, skeleton.View.at.__defaults__ = was


# ---- what rolls: a ball lies on the ground and turns the way it goes
ROUND = .14


def place(r, a, b=0.0):
    """Where on a ball so big: a degrees round the way it rolls, from its front up; b: to its right."""
    a, b = math.radians(a), math.radians(b)
    return r * math.cos(b) * math.cos(a), r * math.sin(b), r * math.cos(b) * math.sin(a)


def lies(f, r, a, b=0.0):
    """A frame that stands on the ball there: its up is away from the ball's middle, its forward the way it rolls."""
    o, up, on = f(*place(r, a, b)), f(*place(r + 1, a, b)), f.way(*place(1, a - 90, 0))
    return along(o, up, on)


def lump(light, p, dim=0.0):
    """Snow pressed into a ball, with hollows that go round with it."""
    x, y, z = p
    return 'abcde'[step(light - dim + .13 * math.sin(4.1 * x + 2.3 * y + 1.7 * math.sin(3 * z) + 1) + .1 * math.sin(5.3 * z - 3.1 * y + 2 * x), -.34, .06, .46, .84)]


def him(size, way, i):
    """Rolled up: less and less of him, more and more snow."""
    with seen_from(ROUND):
        return _him(size, way, i)


def _him(size, way, i):
    cv, v, R = room(128, 128, 64, 110), VIEWS[WAYS[way]], HIM[size]
    f, e, snap = Frame((0, 0, R)).turned(pitch=45 * i), Eye(cv, v), (0, 0)
    bare = (.3, -.46, -1.02)[size]                   # how much of his pelt is left

    def coat(s):
        x, y, z = p = [q / R for q in s.p]
        on = .6 * math.sin(3.3 * x + 1.9 * y + 1.2 * math.sin(2.6 * z) + 1) + .42 * math.sin(3.7 * z - 2.9 * y + 2.2 * x + 2) + .2 * math.sin(6.1 * y + 3 * z)
        if on < bare:
            return shag(s.light, (math.atan2(z, x) + 4) * R, y * R / 4.8 + 40, 40)
        ch = lump(s.light, p)
        return DARK[ch] if on < bare + .07 and s.light < .6 else ch
    e.lay('ball', ball(v, f, (0, 0, 0), (R, R, R), snap, 40, 22), coat)
    sunk = (0, 2.4, 4.6)[size]

    def sleeve(s):                                  # his arms, round his knees; there is snow on his cuffs
        return snow(s.light, s.t * 30, s.a * .2) if s.t > .62 + .06 * math.sin(math.radians(s.a) * 4) else shag(s.light, s.t * 40, s.a / 360 * 10, 10)
    for side in (1, -1):
        if size < 2:
            e.lay('ball', hose(v, [f(*place(R - sunk + q, a_, side * b_)) for a_, b_, q in ((78, 62, -5), (56, 58, 0), (30, 50, 2), (4, 42, 2), (-22, 34, 1))], [6, 7.6, 7.6, 7.8, 7], f.r, snap), sleeve)
        g = lies(f, R - sunk, -34, side * 27)
        e.lay('ball', ball(v, g, (0, 0, .6), (6.4, 5.4, 4.6), snap), lambda s: 'p' if abs(s.p[1] % 3.2 - 1.6) < .35 and s.p[0] < 1 else skin(s))
        g = lies(f, R - sunk, -74, side * 20)
        e.lay('ball', ball(v, g, (0, 0, .4), (7.2, 5, 4), snap), lambda s: 't' if s.p[0] < -4.6 and abs(s.p[1] % 3.2 - 1.6) > .5 else skin(s))
    g = lies(f, R - sunk, 6)
    e.lay('ball', ball(v, g, (0, 0, -.6), (7.6, 9, 3.6), snap), lambda s: skin(s, 1))                     # his face, tucked in; his nose
    e.lay('ball', ball(v, g, (1, 0, 3), (4, 4.6, 3.6), snap, 14, 8), skin)
    for side in (1, -1):
        e.lay('ball', ball(v, g, (-5.6, side * 5, 1.4), (2.4, 5.4, 2.4), snap, 12, 6), lambda s: snow(s.light, 0, 0))
    g = lies(f, R - sunk * .7, 34)                  # and his nightcap, wound round him
    e.lay('cap', ball(v, g, (0, 0, 1.4), (5, 12, 6.4), snap, 24, 8), lambda s: 'C' if (s.a / 360 * 24) % 1 < .3 else 'GHI'[step(s.light, .02, .5)])
    n, k, far = 15, R + 3.2 - sunk * .5, (152, 122, 100)[size]
    pts = [f(*place(k - (4 if j == 0 else 1 if j == 1 else 0), 36 + far * j / n, 6 * math.sin(3 * j / n))) for j in range(n + 1)]
    thick = [mix(9.6, 3, (j / n) ** .8) * (.7 if j == 0 else 1) for j in range(n + 1)]
    e.lay('cap', hose(v, pts, thick, f.r, snap), knit)
    e.lay('cap', ball(v, Frame(pts[-1]), (0, 0, 0), (5.4, 5.4, 5.2), snap, 16, 8), bobble)
    on = e.parts(('ball', 'cap'))
    return cell(cv, [on['ball'], on['cap']])


# what sticks in a ball: where (round it, to its side), how big, and what
STUCK = [(20, 12, 1.0, 'dent'), (150, -24, .9, 'dent'), (262, 20, 1.0, 'dent'), (80, -40, .7, 'dent'), (205, 40, .7, 'dent'), (320, -30, .8, 'dent')]
GOT = [(60, 26, 'stone'), (186, -10, 'twig'), (300, 30, 'stone'), (120, -46, 'stone'), (10, -30, 'twig')]


def rolls(k, r, way, i, more=None):
    with seen_from(ROUND):
        return _rolls(k, r, way, i, more)


def _rolls(k, r, way, i, more):
    v, cv = VIEWS[WAYS[way]], room(76, 76, 38, 68)
    f, e, snap = Frame((0, 0, r)).turned(pitch=60 * i), Eye(cv, VIEWS[WAYS[way]]), (0, 0)
    small = r <= 8
    dents = [(place(1, a, b), big) for a, b, big, _ in STUCK[:3 if small else 6]]

    def coat(s):
        p = [q / r for q in s.p]
        d = min(math.dist(p, q) / (big * (.5 if small else .34)) for q, big in dents)
        light = s.light + (.22 if small else -.1) + (0 if small else .12 * math.sin(6 * p[0] + 4 * p[2] + 3 * p[1]))
        tone = step(light, -.42, .02, .42, .8) if small else step(light, -.3, .12, .5, .92)
        if d < 1:
            tone -= 1 if d > .5 or small else 2
        return 'abcde'[max(1 if small else 0, tone)]
    e.lay('ball', ball(v, f, (0, 0, 0), (r, r, r), snap, 26, 14), coat)
    if r > 10:
        for a, b, what in GOT[:2 if r < 13 else 5]:
            g = lies(f, r - .6, a, b)
            if what == 'stone':
                e.lay('stuff', ball(v, g, (0, 0, .2), (2.8, 2.2, 1.7), snap, 10, 6), lambda s: 'qrst'[step(s.light, -.1, .3, .7)])
            else:
                e.lay('stuff', hose(v, [g(-3, -1, 0), g(0, .6, 1.6), g(3.4, 0, 3.4), g(6, 1.6, 4)], [1.2, 1.2, 1, .8], g.r, snap), lambda s: 'u')
    if more:
        more(e, v, f, snap)
    on = e.parts(('ball', 'stuff', 'boots'))
    return cell(cv, [on['ball'], on['stuff'], on['boots']], least=((3, 'edcba'),))


def snowball(k, way, i):
    return rolls(k, SIZES[k], way, i)


CAUGHT = 25                                         # so big it is with him in it


def caught(way, i):
    """A big one, and two boots that kick."""
    def boots(e, v, f, snap):
        for side in (1, -1):
            kick = 16 if (i + (side > 0)) % 2 else -14
            a, b = f(*place(CAUGHT - 3, 96, side * 12)), f(*place(CAUGHT + 6, 96 + kick, side * 19))
            if b[2] < 5:                            # (they are under it now)
                continue
            e.lay('boots', hose(v, [a, mix(a, b, .5), b], [3, 2.9, 2.6], f.r, snap), lambda s: 'J')
            g = along(b, f(*place(CAUGHT + 9, 96 + kick, side * 19)), f.way(*place(1, 6, 0)))
            e.lay('boots', ball(v, g, (0, 0, .6), (2.9, 2.8, 3.2), snap, 12, 7), lambda s: 'BAK'[step(s.light, -.1, .5)])
            e.lay('boots', ball(v, g, (2.4, 0, 2.6), (4.4, 2.6, 2.2), snap, 12, 7), lambda s: 'BAK'[step(s.light, -.1, .5)])
    return rolls(7, CAUGHT, way, i, boots)


# ---- heaps
def mound(e, v, r, h, seed=0, squash=1.0, at=(0, 0), name='heap', dim=0.0):
    """Snow that lies there: a rough dome."""
    rows = [(0, 1.0), (.16, .985), (.34, .93), (.52, .83), (.68, .69), (.82, .51), (.92, .33), (1, .1), (1.01, .004)]
    n, rings = 30, []
    for t, k in rows:
        ring = []
        for j in range(n):
            a = TAU * j / n
            rough = 1 + (.07 * math.sin(3 * a + seed) + .05 * math.sin(5 * a + 2 * seed + 4 * t) + .03 * math.sin(9 * a + seed)) * (1 - .4 * t)
            lift = 1 + .1 * math.sin(2 * a + seed * 1.7) * k
            ring.append((at[0] + r * k * rough * math.cos(a) / math.sqrt(squash), at[1] + r * k * rough * math.sin(a) / math.sqrt(squash), h * t * lift * squash))
        rings.append(ring)

    def coat(s):
        ch = 'abcde'[step(s.light - dim + .08 * math.sin(s.p[0] * .5 + seed) + .07 * math.sin(s.p[1] * .6 + s.p[2] * .4), -.3, .08, .5, .84)]
        return DARK[ch] if s.p[2] < 1.2 and s.light < .5 else ch
    e.lay(name, look(v, Frame(), rings, .5, (0, 0), caps=False), coat)


def clods(cv, name, pts, front=True):
    p = Part(cv, name, edge='O')
    for x, z, big in pts:
        rows = [['d', 'c'], ['de', 'cd'], ['.de.', 'ddec', 'cddb', '.cb.'], ['.dee.', 'ddeed', 'cdddc', 'ccdcb', '.bbb.'], ['..dee..', '.ddeed.', 'cddeedd', 'cdddddc', 'ccdddcb', '.bcccb.', '..bbb..']][max(0, min(4, big))]
        p.stamp(rows, near(x) - len(rows[0]) // 2, near(z) + len(rows) // 2)
    return p


def heap(k, i):
    cv, v = room(78, 64, 39, 42), VIEWS['down']
    r, h = HEAPS[k]
    e = Eye(cv, v)
    rnd = random.Random(k * 5 + 2)
    if i < 3:
        mound(e, v, r, h, k * 2 + 1, (.62, 1.14, 1)[i])
        return cell(cv, [e.parts(('heap',))['heap']])
    if i == 3:                                      # it bursts
        mound(e, v, r, h, k * 2 + 1, .94)
        cracks = Part(cv, 'cracks', edge=None, crease=False)
        for a, far in ((80, .8), (150, .7), (215, .6), (20, .8), (320, .62)):
            q, m = math.radians(a), h * .5 - r * .1
            cracks.fill(ribbon([(0, m), (r * far * .5 * math.cos(q + .3), m + h * far * .45 * math.sin(q + .3)), (r * far * math.cos(q), m + h * far * .7 * math.sin(q))], [2.4, 1.8, .8]), 'a')
        return cell(cv, [e.parts(('heap',))['heap'], cracks, clods(cv, 'clods', [(rnd.uniform(-r, r), h * rnd.uniform(.5, 1.3), rnd.choice((0, 1, 2))) for _ in range(6)])])
    if i == 4:
        mound(e, v, r * .62, h * .7, 4, at=(-2, -r * .5))
        mound(e, v, r * .54, h * .58, 7, at=(2, r * .52))
        return cell(cv, [e.parts(('heap',))['heap'], clods(cv, 'clods', [(rnd.uniform(-r * 1.1, r * 1.1), h * rnd.uniform(.1, 1.3), rnd.choice((1, 2, 2, 3))) for _ in range(9)])])
    low = Part(cv, 'low', edge='b' if i == 5 else None)
    k_ = (1.04, 1.1)[i - 5]
    low.fill(oval(r * k_, r * .46 * k_, 0, -1, rough=.09, seed=k), 'd' if i == 5 else '9')
    low.tone(oval(r * .7, r * .26, -2, .6, rough=.1, seed=k), 'e' if i == 5 else 'X')
    if i == 6:
        return cell(cv, [low], least=())
    return cell(cv, [low, clods(cv, 'clods', [(rnd.uniform(-r, r), rnd.uniform(-r * .4, r * .4), rnd.choice((1, 1, 2))) for _ in range(7)])])


# ---- snow in the air: powder is round and rolls, and has no line but its own shade
def cloud(p, x, z, r, turn=0.0, seed=0, dim=0):
    """A ball of powder made of smaller ones."""
    tones = 'abcde'
    lobes = [(0, 0, .74)] + [(.56 * math.cos(a), .56 * math.sin(a), .46 + .08 * math.sin(3 * q + seed)) for q in range(6) for a in (turn + TAU * q / 6 + .3 * math.sin(2 * q + seed),)]
    for a, b, k in lobes:
        p.fill(oval(r * k, r * k, x + r * a, z + r * b, 16), tones[max(0, 1 - dim)])
    for a, b, k in lobes:
        p.tone(oval(r * k * .86, r * k * .86, x + r * a - r * .07, z + r * b + r * .1, 14), tones[max(0, 2 - dim)])
    for a, b, k in sorted(lobes, key=lambda q: q[1] - q[0]):
        if b - a * .7 > -.3:
            p.tone(oval(r * k * .7, r * k * .66, x + r * a - r * .13, z + r * b + r * .2, 14), tones[3 - dim])
    for a, b, k in lobes:
        if b - a * .8 > .12:
            p.tone(oval(r * k * .46, r * k * .4, x + r * a - r * .16, z + r * b + r * .26, 12), tones[4 - dim])
    return p


def puff(k, i):
    cv = room(36, 36, 18, 18)
    p = Part(cv, 'puff', edge=None, crease=False)
    cloud(p, 0, 0, PUFFS[k], -TAU * i / 36, k)
    return cell(cv, [p], least=())


def burst(big, i):
    cv = room(128, 96, 64, 72)
    parts, rnd = [], random.Random(9 + big)
    out_, up, r = ((8, 6, 9), (17, 12, 11), (25, 15, 10), (32, 14, 8), (37, 11, 6), (41, 8, 4), (44, 6, 2.6), (0, 0, 0))[i]
    s = (.62, 1)[big]
    ring = sorted(((TAU * (q + .4 * rnd.random()) / 11, .8 + .4 * rnd.random()) for q in range(11)), key=lambda q: -math.sin(q[0]))
    if r:
        for behind in (True, False):
            p = Part(cv, 'powder behind' if behind else 'powder', edge=None, crease=False)
            for a, k in ring:
                if (math.sin(a) > 0) == behind:
                    cloud(p, s * out_ * k * math.cos(a), s * (out_ * k * .5 * math.sin(a) + up * k + 2), max(1.4, s * r * k), a + i * .3, a, int(behind))
            parts.append(p)
        if i < 2:
            heart = Part(cv, 'heart', edge=None, crease=False)
            cloud(heart, 0, s * (10 + 14 * i), s * (15 - i), i, 3)
            parts.insert(1, heart)
    fly = []
    for q in range(14):
        a, far, high = TAU * (q + .6 * rnd.random()) / 14, rnd.uniform(26, 52), rnd.uniform(30, 58)
        t = (i + .8) / 7.4 * rnd.uniform(1, 1.3)
        x, y, z = far * t * math.cos(a), far * .5 * t * math.sin(a), 4 * high * t * (1 - t) + 6 * (1 - t)
        if t < 1:
            fly.append((s * x, s * (y + z), rnd.choice((1, 2, 2, 3)) + big - 1))
        else:
            fly.append((s * far * math.cos(a), s * far * .5 * math.sin(a), 0 if i > 6 else 1))
    return cell(cv, [*parts, clods(cv, 'clods', [q for q in fly if q[1] < 68])], least=())


CLODS = [[['.dee.', 'ddeed', 'cdddc', 'ccdcb', '.bbb.'], ['.eed.', 'eeddc', 'ddddc', 'cddcb', '.cbb.'], ['.ded.', 'deedc', 'dedcc', 'cddcb', '.bcb.'], ['.dde.', 'ddeec', 'ccddc', 'cdccb', '.bbb.']],
         [['.de.', 'ddec', 'cddb', '.cb.'], ['.ed.', 'eedc', 'ddcb', '.bb.'], ['.dd.', 'dedc', 'cdcb', '.cb.'], ['.de.', 'cdec', 'dccb', '.bb.']],
         [['.dee..', 'cdeed.', 'ccddcb', '.bccb.'], ['.ed.', 'eedc', 'dddc', 'ddcb', 'ccbb', '.b..'], ['..eed.', '.ddeed', 'bcddcc', '.bccb.'], ['..e.', '.eed', 'cddc', 'cddb', 'bccb', '.bb.']],
         [['de', 'cb'], ['ed', 'dc'], ['dd', 'cb'], ['ec', 'db']]]


def clod(k, i):
    cv = room(14, 14, 7, 7)
    p = Part(cv, 'clod', edge='O' if i < 4 else 'b', crease=False)
    if i < 4:
        rows = CLODS[k][i]
        p.stamp(rows, -(len(rows[0]) // 2), len(rows) // 2)
    elif i == 4:
        p.stamp(['.ed.', 'dedc'] if k < 3 else ['de'], -2, 0)
        p.stamp(['d'], 3, -1)
    else:
        p.stamp(['.d..', 'd.d'] if k < 3 else ['d'], -2, 0)
    return cell(cv, [p], least=())


# ---- the snow angel: seen from above, he lies on his belly, his head up the picture
class Flat(Pose):
    """His whole body bowed forward till it lies there: what was up is now ahead."""

    def ground(self):
        f = Frame((0, 0, 8)).turned(pitch=90)
        return Frame(f.o, tuple(.42 * q for q in f.f), f.r, f.u)                    # (and no thicker than he looks from there)


ABOVE = .9                                          # that much of the ground's depth shows here: he is seen from high above
SWEEP = [(-30, 16), (-30, 16), (8, 32), (46, 46), (8, 32), (-30, 16), (-18, 22), (-18, 22)]                          # how far his arms are up from his sides, and his legs apart, in degrees


def flat_pose(i, how=None):
    a, b = how or SWEEP[i]
    s = (1.06, 1, 1, 1, 1, 1, 1, 1)[i]
    arms = {side: (0, side * (24 + 38 * s * math.cos(math.radians(a))), 26 + 38 * s * math.sin(math.radians(a))) for side in (1, -1)}
    feet = {side: (4, side * (11 + 18 * math.sin(math.radians(b))), -14 - 18 * math.cos(math.radians(b)), 0, side * 30) for side in (1, -1)}
    return Flat(at=(9, 0, -26), lean=0, nod=-4, rh=arms[1], lh=arms[-1], rf=feet[1], lf=feet[-1], rp='open', lp='open', elbow=(-1, .2, 0), eye='none', crown=.75, flop=10 + 3 * math.sin(i), squat=.7,
                breath=(0, 0, 0, 0, 0, 0, 0, 1)[i], snow=.92)


def angel(i, how=None):
    with seen_from(ABOVE):
        cv, v, pose = room(160, 120, 80, 74), VIEWS['up'], flat_pose(i, how)
        e = Eye(cv, v)
        snap = bulk(e, v, pose)
        e.lay('bulk', ball(v, pose.hips(), (0, 0, -8), (7, 14, 9), snap), lambda s: shag(s.light - .1, s.p[2] + 40, s.p[1] / 5 + 20, 40))
        for side in (1, -1):
            leg(e, v, pose, side)
            arm(e, v, pose, side)
            hand(e, v, pose, side)
        brow = head(e, v, pose)
        cap(e, v, pose, brow)
        on = e.parts(('right leg', 'left leg', 'bulk', 'right arm', 'left arm', 'right hand', 'left hand', 'head', 'cap'))
        parts = [on[n] for n in ('right leg', 'left leg', 'head', 'right hand', 'left hand', 'right arm', 'left arm')] + [fringe(cv, v, pose, e, snap), on['bulk'], on['cap']]
        return cell(cv, parts, least=((5, '54321'), (5, 'edcba'), (3, 'tsrqp')))


def shape(*ways):
    """Where he lies as he holds his arms and legs like this."""
    m = None
    for how in ways:
        a = angel(1, how).getchannel('A')
        m = a if m is None else ImageChops.lighter(m, a)
    return m


def shade(i):
    """His shadow as he comes down: bigger and bigger, and at last with an edge that burns."""
    m = shape(SWEEP[1])
    for _ in range((13, 9, 5, 1, 0)[i]):
        m = m.filter(ImageFilter.MinFilter(3))
    m = m.filter(ImageFilter.ModeFilter(5))
    res = Image.new('RGBA', m.size)
    px, q = res.load(), m.load()
    for y in range(m.height):
        for x in range(m.width):
            if q[x, y]:
                rim = any(not (0 <= x + a < m.width and 0 <= y + b < m.height) or not q[x + a, y + b] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                px[x, y] = (*(PAL['E'] if rim and i > 2 else (70, 80, 134)), 255) if i > 1 or (x + y) % 2 else (0, 0, 0, 0)
    return res


def dented():
    """What he leaves there: his arms and his legs have wiped two fans on either side of him."""
    m = shape(*[(a, mix(16, 46, (a + 30) / 76)) for a in range(-30, 47, 8)]).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.ModeFilter(7))
    res = Image.new('RGBA', m.size)
    px, q = res.load(), m.load()

    def has(x, y):
        return 0 <= x < m.width and 0 <= y < m.height and q[x, y] > 0
    for y in range(m.height):
        for x in range(m.width):
            if has(x, y):
                deep = not has(x - 1, y - 1) or not has(x, y - 2)
                light = not has(x + 1, y + 1)
                px[x, y] = (*INK['0' if deep else '9' if light else 'Y' if math.sin(x * .13 + y * .21 + 2 * math.sin(y * .07)) + .8 * math.sin(y * .31 - x * .05) > 1.25 else 'Z'], 255)
            elif has(x - 1, y - 1) or has(x, y - 1):
                px[x, y] = (*INK['X'], 255)
    return res


# ---- the heap that he sleeps in, his nightcap on top of it
def sleeper(i):
    cv, v = room(112, 96, 56, 72), VIEWS['down']
    e = Eye(cv, v)
    b = (0, .7, 1, .4, .2, .6, .5, 1.1)[i]
    shake = (0, 0, 0, 0, 0, 0, -1, 1)[i]
    h = 33 + 2.4 * b
    mound(e, v, 44 - .8 * b, h, 5, at=(0, shake))
    mound(e, v, 25, 17 + b, 2, at=(15, 24 + shake))
    mound(e, v, 23, 15 + b, 8, at=(17, -24 + shake))
    f = Frame((9, -3 + shake, h - 4)).turned(yaw=-90 + 90, pitch=12, roll=4)
    e.lay('cap', ball(v, f, (0, 0, 0), (12.4, 14.6, 6), (0, 0), 28, 8), lambda s: 'C' if (s.a / 360 * 26) % 1 < .3 else 'GHI'[step(s.light, .02, .5)])
    sway = 1.6 * math.sin(TAU * i / 4)
    path = [(0, 0, 2), (0, 0, 10), (-1, -3, 18), (-1, -9, 23.4), (1, -17, 22.4 + b), (3, -25 - sway, 15 + b), (5, -30 - sway, 7 + b)]
    n = 14
    pts = []
    for j in range(n + 1):
        t = j / n * (len(path) - 1)
        q = min(len(path) - 2, int(t))
        w = smooth(t - q) * .3 + (t - q) * .7
        pts.append(f(*mix(path[q], path[q + 1], w)))
    e.lay('cap', hose(v, pts, [mix(12, 3.2, (j / n) ** .85) for j in range(n + 1)], f.r, (0, 0)), knit)
    e.lay('cap', ball(v, Frame(pts[-1]), (0, 0, -1), (6, 6, 5.6), (0, 0), 16, 8), bobble)
    on = e.parts(('heap', 'cap'))
    parts = [on['heap'], on['cap']]
    if i >= 4:                                      # under the edge of the cap something looks out
        dark = Part(cv, 'dark', edge='O', crease=False)
        x, z = -shake, 13
        dark.fill(oval(15, 4.4 if i > 4 else 2.6, x, z, rough=.05), 'o')
        eyes = Part(cv, 'eyes', edge=None, crease=False)
        rows = ['DEED'] if i == 4 else ['DE...', 'EFFE.', '.EFED']
        for side in (-1, 1):
            r = rows if side < 0 else [q[::-1] for q in rows]
            eyes.stamp(r, near(x + side * 7) - 2, z + len(r) // 2)
        parts += [dark, eyes]
    if i >= 6:
        p = Part(cv, 'cracks', edge=None, crease=False)
        for a, long in ((205, 24), (250, 17), (318, 22), (28, 20), (150, 18)):
            q = math.radians(a)
            p.fill(ribbon([(10 * math.cos(q), 14 + 7 * math.sin(q)), ((10 + long * .5) * math.cos(q + .16), 14 + (7 + long * .4) * math.sin(q + .16)), ((10 + long) * math.cos(q), 13 + (7 + long * .6) * math.sin(q))], [2, 1.5, .8]), 'O')
        parts.insert(1, p)
        parts.append(clods(cv, 'clods', [(-34 + shake * 2, 36, 2), (30, 40 - shake * 2, 2), (40, 24, 1), (-44, 20 + shake, 1)]))
    return cell(cv, parts)


# ---- the snow over the back wall
OVER = 24                                           # px of it over y = 0: the wall's top is at y = -15


def cornice(i):
    """As long as the wall is, 800 px: its left end is at x = -280, its upper edge at y = -24."""
    w, h = WIDE, OVER + 40
    im = Image.new('RGBA', (w, h))
    px = im.load()
    full = (.24, .5, .76, 1, 1, 1, 1)[i]
    rnd = random.Random(4)
    ice = {x: rnd.uniform(.4, 1) for x in range(3, w, 1) if rnd.random() < .11}

    def lip(x):
        return OVER + full * (21 + 3.4 * math.sin(x * .052 + 1) + 2.2 * math.sin(x * .13 + 2) + 1.3 * math.sin(x * .29)) + 1.5

    def put(x, y, ch):
        px[x, y] = (*darker(PAL[ch], x + X0, y - OVER), 255)
    for x in range(w):
        low = lip(x)
        turn = lip(x + 2) - lip(x - 2)              # which way its edge faces there
        top = round(9 - 5 * full + 1.2 * math.sin(x * .037 + 2) + .8 * math.sin(x * .11))
        for y in range(top, h):
            if y > low:
                break
            u = low - y
            roll = min(1, u / (9 * full + 2))       # it bulges, and bends back under itself
            light = 1.25 * roll - .42 - .14 * turn + .1 * math.sin(x * .21 + y * .5) + .07 * math.sin(x * .07 - y * .3)
            ch = 'abcde'[step(light, -.2, .12, .46, .78)]
            if u < 1 or y == top:
                ch = 'O'
            elif u < 2.2:
                ch = 'a'
            elif y == top + 1:
                ch = 'c'
            put(x, y, ch)
    for x, k in ice.items():                        # icicles
        if full < .4:
            continue
        long, top = int(k * 7 * full), int(lip(x))
        for y in range(top, min(h, top + long + 2)):
            for a, ch in ((0, 'd' if y < top + long else 'c'), (1, 'b')) if y < top + long * .55 else ((0, 'c'),):
                if x + a < w:
                    put(x + a, y, ch)
    if i > 3:                                       # the crown line: it runs out from the middle, and all below it hangs loose
        reach = (76, 146, 206)[i - 4]
        for x in range(120 - X0 - reach, 120 - X0 + reach):
            y = OVER + 8 + round(2.4 * math.sin(x * .19) + 1.7 * math.sin(x * .47 + 1) + (x % 5 == 0))
            thick = 2 if abs(x - 120 + X0) < reach - 18 else 1
            for q in range(thick):
                put(x, y + q, 'O' if q < 1 else 'o')
            put(x, y + thick, 'e')
    return im


# ---- the snow on the floor, and on all that stands round it
WALL = 31                                           # px: the foot of the back wall
COLD = (70, 84, 140)                                # what isn't white is blue: the light comes off the snow


def drift(x, y):
    """How high the snow lies there."""
    return math.sin(x * .043 + 1.7 * math.sin(y * .026 + 1) + .4) + .9 * math.sin(y * .061 - 1.3 * math.sin(x * .031) + 2) + .34 * math.sin(x * .11 + y * .083 + 1.2 * math.sin(y * .05))


def _cooler(c, k):
    return tuple(round(v + (n - v) * k) for v, n in zip(c, COLD))


def _snowed():
    """All of the temple, snowed in: of each place its colour, whether the snow there can be trodden down, and when it is white (0 to 4)."""
    temple, rnd = Temple(), random.Random(12)
    what = {(x, y): temple.what(x, y) for y in range(Y0 - 6, Y0 + HIGH + 3) for x in range(X0 - 3, X0 + WIDE + 3)}
    seeds = {}
    for _ in range(440):
        a, b, c = rnd.uniform(X0, X0 + WIDE), rnd.uniform(30, Y0 + HIGH), rnd.random()
        seeds.setdefault((int(a // 40), int(b // 40)), []).append((a, b, c))
    marks = {}                                      # little hollows, and lumps with their shade
    for _ in range(560):
        x, y, long = rnd.randrange(X0, X0 + WIDE), rnd.randrange(WALL, Y0 + HIGH), rnd.choice((2, 3, 3, 4))
        for q in range(long):
            marks[x + q, y] = '7'
            if 0 < q < long - 1 or long < 3:
                marks[x + q, y - 1] = '9'
    res = {}
    for y in range(Y0, Y0 + HIGH):
        for x in range(X0, X0 + WIDE):
            kind = what[x, y]
            up = kind == STANDS
            if y < WALL and not up:                 # (the wall itself stays bare)
                continue
            slope = drift(x - 1.5, y - 1.5) - drift(x + 1.5, y + 1.5)                   # the light comes from the upper left
            ch = '9' if slope < -.17 else '7' if slope > .19 else '8'
            if ch == '8' and (x, y) in marks:
                ch = marks[x, y]
            elif ch != '7' and (x * 7 + y * 13) % 97 == 0 and (x * 3 + y * 5) % 11 < 3:
                ch = 'X'                            # it glitters
            colour = None
            if up:
                c = temple.bare(x, y)
                capped = any(what[x, y - k] != STANDS for k in range(1, 3 + int(1.2 + 1.2 * math.sin(x * .9))))
                if capped:                          # snow on its upper edges
                    ch = 'X' if what[x, y - 1] != STANDS else '9'
                elif c[1] > c[0] + 8 and c[1] > c[2] + 8:                                 # leaves: it lies on every clump that the light falls on
                    bright = .3 * c[0] + .59 * c[1] + .11 * c[2]
                    if bright > 92:
                        ch = 'X' if bright > 112 else '9'
                    elif bright > 74:
                        ch = '7'
                    else:
                        colour = _cooler(c, .3)
                elif max(c) - min(c) < 34 and 118 < c[1] < 196 and temple.bare(x, y - 2)[1] < c[1] - 26:       # stone: on each ledge that looks up
                    ch = '9'
                else:
                    colour = _cooler(c, .16)
            elif kind == GRASS:                     # it lies over the grass as well: only the blades at its edge look out
                near = min((abs(a) + abs(b) for a in range(-2, 3) for b in range(-2, 3) if what[x + a, y + b] == 0), default=9)
                tuft = math.sin(x * .41 + 1.7 * math.sin(y * .23)) + math.sin(y * .37 - 1.1 * math.sin(x * .19) + 2)                 # (in tufts, or it is a line)
                if near <= 2 and tuft > -.35 or near < 4 and tuft > .8 or (x * 13 + y * 7) % 61 == 0 and x * y % 3 == 0:
                    colour = _cooler(temple.bare(x, y), .42)
                elif near < 5:
                    ch = '9'
            elif any(what[x + a, y + b] == STANDS for a, b in ((-1, -1), (0, -1), (-1, 0), (0, -2))):
                ch = '7'                            # in the lee of what stands there
            elif y < WALL + 3:
                ch = '6' if y < WALL + 1 else '7'
            i, j = x // 40, y // 40
            near = min((math.hypot(x - a, (y - b) * 1.5) + 26 * c for p in range(i - 2, i + 3) for q in range(j - 2, j + 3) for a, b, c in seeds.get((p, q), ())), default=99)
            res[x, y] = ch, colour, not up and colour is None, near / 9.4 + .4 * math.sin(x * .6) * math.sin(y * .7), up
    return res


def _still(f, ch, when, up):
    """The tone of a snowy place while it settles, in the f-th of its first four drawings (None: nothing lies there yet)."""
    return (ch if f > 1 else '7' if ch != 'X' else '8') if when < f + .6 or up and f > 0 else None


def ground():
    """The fight's floor, 400 px of it: how the snow settles (4), all of it, and all of it trodden down."""
    w, h = RIGHT - LEFT, FOOT
    res = Image.new('RGBA', (w * 6, h))
    px = res.load()
    for (x, y), (ch, colour, soft, when, up) in _snowed().items():
        if not (LEFT <= x < RIGHT and 0 <= y < FOOT):
            continue
        for f in range(4):
            tone = _still(f, ch, when, up)
            if tone:
                px[f * w + x - LEFT, y] = (*(colour or INK[tone]), 255)
        px[4 * w + x - LEFT, y] = (*(colour or INK[ch]), 255)
        t = 'Y' if (x * 5 + y * 3) % 7 == 0 or ch == '7' else 'Z'
        px[5 * w + x - LEFT, y] = (*(colour or INK[t if soft else ch]), 255)
    return res


def far():
    """All that lies round the floor, 800 x 400: how it is snowed in (4), and all of it white."""
    res = Image.new('RGBA', (WIDE * 5, HIGH))
    px = res.load()
    for (x, y), (ch, colour, _, when, up) in _snowed().items():
        if LEFT <= x < RIGHT and 0 <= y < FOOT or kept(x, y, over=TEMPLE_OVER) < .02:
            continue
        for f in range(5):
            tone = ch if f == 4 else _still(f, ch, when, up)
            if tone:
                px[f * WIDE + x - X0, y - Y0] = (*darker(colour or INK[tone], x, y, over=TEMPLE_OVER), 255)
    return res


def caps(k):
    """On the column's broken top."""
    im = Image.open(out('sprites', 'arena', f'column-{"ab"[k]}.png')).convert('RGBA')
    px, res = im.load(), Image.new('RGBA', im.size)
    dpx = res.load()
    for x in range(im.width):
        y = next((y for y in range(im.height) if px[x, y][3]), None)
        if y is None or y > 24:
            continue
        deep = 3 + round(1.1 + 1.2 * math.sin(x * 1.1 + k))
        for q in range(deep + 1):
            if y + q < im.height and px[x, y + q][3]:
                dpx[x, y + q] = (*PAL['O' if q == 0 and False else 'e' if q < deep - 1 and x < im.width * .6 else 'd' if q < deep else 'b'], 255)
    return res


# ---- what he says: fat strokes of ice with snow on them, 10 wide and 13 high
LETTERS = {'G': [[(8.6, 10), (6.6, 12.2), (3.4, 12), (1.2, 9), (1.2, 4.4), (3.4, 1.2), (6.8, 1.2), (8.8, 3.4), (8.6, 6), (5.6, 6)]],
           'R': [[(1.6, .8), (1.6, 6), (1.6, 12)], [(1.6, 12), (6.4, 12), (8.4, 9.6), (6.6, 6.8), (2, 6.4)], [(4.6, 6.2), (8.8, .8)]],
           'U': [[(1.4, 12), (1.4, 5), (2.8, 1.6), (5, 1), (7.4, 1.6), (8.8, 5), (8.8, 12)]],
           'M': [[(1.2, .8), (1.6, 12)], [(1.6, 12), (5, 5)], [(5, 5), (8.6, 12)], [(8.6, 12), (9, .8)]],
           'B': [[(1.6, 1), (1.6, 6), (1.6, 12)], [(1.6, 12), (6, 12), (7.8, 9.6), (6, 7), (2, 6.8)], [(5.4, 6.8), (8.6, 4.2), (6.6, 1.2), (1.6, 1.2)]],
           'L': [[(1.8, 12.4), (1.6, 6), (1.8, 1.4), (5, 1.2), (8.6, 1.4)]],
           'E': [[(1.8, .8), (1.8, 12.2)], [(1.8, 12), (8.2, 12)], [(1.8, 6.6), (7, 6.6)], [(1.8, 1.2), (8.4, 1.2)]],
           '!': [[(5, 12.4), (5, 5.4)], [(5, 1.4), (5, .8)]],
           'Z': [[(1.6, 11.8), (8.4, 11.8)], [(8.2, 11.4), (2, 1.6)], [(1.8, 1.2), (8.8, 1.2)]]}


def word(ch, i):
    """The second drawing is squashed: it lands."""
    cv = room(22, 26, 11, 20)
    p = Part(cv, 'letter', edge='o')
    wide, high = (1, 1) if i == 0 else (1.16, .82)
    ways = []
    for line in LETTERS[ch]:
        way = [((x - 5) * wide, z * high) for x, z in line]
        ways.append(curve([(x, z, False) for x, z in way], False, 4) if len(way) > 3 else way)
        p.fill(ribbon(ways[-1], [3.5] * len(ways[-1])), 'b')
    for way in ways:
        p.tone(ribbon([(x - .5, z + .5) for x, z in way], [1.9] * len(way)), 'c')
    img = p.mask.load()                             # and the snow lies on every upper edge of it
    for x in range(-9, 10):
        for z in range(18, -4, -1):
            X, Y = cv.cx + x, cv.gy - 1 - z
            if img[X, Y] and not img[X, Y - 1]:
                for q in range(2 + (x % 3 > 0)):
                    if img[X, Y + q]:
                        p.stamp(['e' if q < 2 else 'd'], x, z - q)
    return cell(cv, [p], least=())


ROWS = {'ball': [[(him, k, w, i) for i in range(8)] for k in range(3) for w in range(8)],
        'snowball': [[(snowball, k, w, i) for w in range(8) for i in range(6)] for k in range(9)] + [[(caught, w, i) for w in range(8) for i in range(6)]],
        'heap': [[(heap, k, i) for i in range(7)] for k in range(4)],
        'burst': [[(burst, k, i) for i in range(8)] for k in range(2)],
        'puff': [[(puff, k, i) for i in range(6)] for k in range(5)],
        'angel': [[(angel, i) for i in range(8)], [(shade, i) for i in range(5)] + [(dented,)]],
        'sleeper': [[(sleeper, i) for i in range(8)]],
        'cornice': [[(cornice, i)] for i in range(7)],
        'snow': [[(ground,)]],
        'far': [[(far,)]],
        'caps': [[(caps, k) for k in range(2)]],
        'clod': [[(clod, k, i) for i in range(6)] for k in range(4)],
        'word': [[(word, ch, i) for ch in LETTERS for i in range(2)]]}


def _one(job):
    try:
        return job[0](*job[1:])
    except SystemExit as e:
        return f'{job[0].__name__}{job[1:]}: {e}'


def build(names=None):
    jobs = [(name, j, i, job) for name in names or ROWS for j, row in enumerate(ROWS[name]) for i, job in enumerate(row)]
    jobs.sort(key=lambda q: q[0] not in ('snow', 'angel'))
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
        where = out('sprites', 'enemies', f'avalanche-troll-{name}.png')
        im.save(where, optimize=True)
        print('wrote', where, im.size, os.path.getsize(where) // 1024, 'KB')


if __name__ == '__main__':
    build(sys.argv[1:])
