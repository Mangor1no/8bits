"""What the Lost Caravan's fight is played with, for the game (game/scripts/actors/lost_caravan.gd) and the preview page
(page/js/combat-caravan.js), all from the same solids and the same pen as the wagon itself:

    sprites/enemies/caravan-hand.png    the hand at the end of a sleeve that comes over the floor, in cells of 40 x 40, its wrist in the middle:
                                        a row for each of sixteen ways, from the right round by the bottom; open (as it flies), a claw, shut,
                                        and shut round a light
    sprites/enemies/caravan-sleeve.png  the sleeve, bit by bit: discs of its line, its cloth, its shade, its dark and its light, and a patch; the
                                        game strings them along the way of the arm
    sprites/enemies/caravan-cargo.png   what it throws, in cells of 44 x 40, its foot at (22, 30): a row each for a crate, the company's barrel
                                        and a sack: its wreck as it lies, six drawings of it whole, tumbling through the air, two in which it
                                        goes to pieces on the floor, and six of the wreck as it is batted away
    sprites/enemies/caravan-crash.png   what comes off it then (crash.py), in cells of 76 x 72, its foot at (38, 50): for each of the three a row of
                                        what lies on the floor and one of what flies, six drawings
    sprites/enemies/caravan-wheel.png   a wheel it has lost, in cells of 36 x 36, its foot at (18, 30): rolling to the right, three drawings, and
                                        five in which it topples over; the last one lies
    sprites/enemies/caravan-cart.png    a barrel cart out of the fog, with somebody in it, in cells of 56 x 56, its foot at (28, 42): a row for each
                                        of the eight directions (right first, clockwise), four drawings of its wheels; and two rows more, in which it
                                        comes apart and is fog again
    sprites/enemies/caravan-light.png   a light that it took, in cells of 16 x 16, six drawings, and four in which it goes out
    sprites/enemies/caravan-mine.png    MINE!, in letters that can't let go, four drawings of 76 x 34

    python3 -m handdrawn.caravan.things
"""
import math
import os

from PIL import Image

from builders.common import out
from lib.pen import Canvas, Part, compose, curve, flat, ribbon
from lib.plate import Frame, dot, look, step, turned

from . import crash
from .drawing import SIDES, crate, disc, lay
from .palette import DARK, PAL
from .skeleton import DEPTH, SMALL, SMALL_TURN, TAU, Pose, View, near

FOG = {**PAL, 'y': (134, 96, 78)}
RIM = 10                                            # px of canvas round a cell, so that the pen has room at its edges


def cell(cv, parts, pal=PAL, least=()):
    parts = [p for p in parts if p.mask.getbbox()]
    im = flat(compose(parts, DARK, least=least), pal) if parts else Image.new('RGBA', (cv.w, cv.h))
    x0, y0, x1, y1 = im.getbbox() or (RIM, RIM, RIM, RIM)
    assert min(x0, y0) >= RIM and x1 <= cv.w - RIM and y1 <= cv.h - RIM, 'it is cut off'
    return im.crop((RIM, RIM, cv.w - RIM, cv.h - RIM))


def sheet(name, rows):
    w, h = rows[0][0].size
    im = Image.new('RGBA', (w * max(map(len, rows)), h * len(rows)))
    for j, row in enumerate(rows):
        for i, c in enumerate(row):
            im.paste(c, (i * w, j * h))
    where = out('sprites', 'enemies', f'{name}.png')
    im.save(where)
    print('wrote', where, im.size)


# ---- the hand that comes over the floor. The floor is seen more from above than the wagon is, so its fingers stay long wherever it goes
FLOOR, UP = .78, .62
# (for each finger how far to the side it goes, how high its knuckle, how far ahead and how high its tip)
GRASP = {'open': [(-8, 1.4, 9, 2), (-3, 2, 12, 1.4), (2.6, 2, 12.2, 1.4), (7.4, 1.4, 9.4, 2)], 'claw': [(-7.4, 4.6, 8.4, -5), (-2.8, 5.6, 10.4, -5.4), (2.4, 5.6, 10.6, -5.4), (6.8, 4.6, 8.8, -5)], 'shut': [(-3.8, 3, 4, -3), (-1.3, 3.6, 4.8, -3.2), (1.3, 3.6, 4.8, -3.2), (3.8, 3, 4.2, -3)]}
SIZE = 1.12


def hand(way, how, light=False):
    cv = Canvas(40 + 2 * RIM, 40 + 2 * RIM, 20 + RIM, 20 + RIM)
    s, c = -math.sin(math.radians(way)) / FLOOR, math.cos(math.radians(way))        # the way it goes over the floor to go that way on the screen
    d = math.hypot(s, c)
    f, r = (c / d, s / d), (s / d, -c / d)

    def at(a, b, z):
        return SIZE * (a * f[0] + b * r[0]), SIZE * ((a * f[1] + b * r[1]) * FLOOR + z * UP)
    p, side = Part(cv, 'hand'), 1
    palm = curve([(*at(*q), False) for q in ((-2.4, -2.8, 0), (1.6, -4.4, 1), (4.4, -3.8, 1.4), (4.4, 3.8, 1.4), (1.6, 4.4, 1), (-2.4, 2.8, 0))])
    shut = how == 'shut'
    thumb = [at(0, -side * 3, 0), at(1.6, -side * 7.6, 1.6), at(5.4 if not shut else 4.2, -side * (9 if not shut else 3.4), -1.6)]
    lines = [thumb] + [[at(3, b * .72, .8), at(3 + (a - 3) * .48, b, z), at(a, b * 1.12, t)] for b, z, a, t in GRASP[how]]
    glow = Part(cv, 'light', edge=None, crease=False)
    if light:
        x, z = at(5.4, 0, .4)
        glow.stamp(['..w..', '.wxw.', 'wxxxw', '.wxw.', '..w..'], near(x) - 2, near(z) + 2)
    for q in sorted(lines, key=lambda q: -q[1][1]):
        t = curve([(*x, False) for x in q], False, 4)
        p.fill(ribbon(t, [3.1 - 1.3 * i / len(t) for i in range(len(t))]), '4')
        p.tone(ribbon([(x - .5, z + .7) for x, z in t], [1.3] * len(t)), '5')
        p.dot(*t[-1], '6')
    p.fill(palm, '4')
    p.tone([(x - .8, z + 1.2) for x, z in palm], '5')
    x, z = at(1.4, 0, 2)
    p.tone([(x - 2.4, z + .8), (x + 1, z + 1.6), (x + .8, z - .2), (x - 1.8, z - .6)], '6')
    p.tidy(gap=2, passes=1)
    cuff = Part(cv, 'cuff')
    cuff.fill(ribbon([at(-6.2, 0, .4), at(-2.6, 0, .4)], [8, 9.4]), 'C')
    cuff.tone(ribbon([(x + .9, z - 1.8) for x, z in (at(-6.2, 0, .4), at(-2.6, 0, .4))], [4, 5]), 'B')
    cuff.tone(ribbon([(x - .8, z + 2) for x, z in (at(-6.2, 0, .4), at(-2.6, 0, .4))], [2, 2.6]), 'D')
    return cell(cv, [cuff, p, glow] if f[1] < .3 else [p, glow, cuff])


def sleeve():
    """The bits a sleeve is strung of: its line, its cloth, its shade, its dark, its light; a seam, and a patch."""
    res = []
    for ch, r in (('o', 5.2), ('C', 4.2), ('B', 2.7), ('A', 1.5), ('D', 1.2)):
        cv = Canvas(12 + 2 * RIM, 12 + 2 * RIM, 6 + RIM, 6 + RIM)
        p = Part(cv, 'bit', edge=None)
        for x in range(-6, 6):
            for z in range(-6, 6):
                if math.hypot(x + .5, z + .5) <= r:
                    p.stamp([ch], x, z)
        res.append(cell(cv, [p]))
    for rows in (['.A..A.', 'A.AA.A'], ['.EPE.', 'EPQPE', 'PQQQP', 'EPQPE', '.EPE.']):
        cv = Canvas(12 + 2 * RIM, 12 + 2 * RIM, 6 + RIM, 6 + RIM)
        p = Part(cv, 'bit', edge=None)
        p.stamp(rows, -(len(rows[0]) // 2), len(rows) // 2)
        res.append(cell(cv, [p]))
    return res


# ---- its load
DOWN = View(-90)


def room(w, h, x, y):
    return Canvas(w + 2 * RIM, h + 2 * RIM, x + RIM, y + RIM)


def cargo(kind, i):
    """A piece of it, whole, on its way through the air."""
    cv, turn = room(44, 40, 22, 30), i * 60
    if kind == 'crate':
        return cell(cv, [crate(cv, DOWN, Frame((0, 0, 9)).turned(yaw=-24, pitch=turn, roll=22 * math.sin(TAU * i / 6)), (0, 0), 'crate', 7.6)])
    p = Part(cv, kind)
    if kind == 'barrel':
        c = Frame((0, 0, 9)).turned(yaw=-24, pitch=turn, roll=22 * math.sin(TAU * i / 6))
        base = Frame(c(0, 0, -8), c.f, c.r, c.u)
        rows = turned((0, 5.6), (2, 6.6), (8, 7.4), (14, 6.6), (16, 5.6), n=28)
        lay(p, look(DOWN, base, rows, DEPTH, (0, 0)), lambda s: ('B' if math.hypot(s.p[0], s.p[1]) < 4.6 else 'h') if s.cap else 'kl'[step(s.light, .4)] if 2 < s.t < 3.8 or 12 < s.t < 13.8 else
            'E' if abs(s.a - 0) < 40 and abs(s.t - 8 - 1.4 * math.sin(math.radians(s.a * 9))) < .62 else 'ABCD'[step(s.light + (.1 if int(s.a / 24) % 2 else 0), .05, .5, .92)])
        return cell(cv, [p])
    c = Frame((0, 0, 9)).turned(yaw=14, pitch=turn)
    base = Frame(c(0, 0, -7), c.f, c.r, c.u)
    rows = turned((0, 6.4), (2, 8), (5, 8.2), (9, 6), (11, 2.6), (12.4, 2.2), (14.6, 3.8), n=26)
    lay(p, look(DOWN, base, rows, DEPTH, (0, 0)), lambda s: 'r' if 10.6 < s.t < 12.4 else 'bcdef'[step(s.light + .16 * math.sin(math.radians(s.a) * 7 + s.t * .4) * (s.t > 6), -.02, .3, .62, .95)] if not (abs(s.a - 24) < 26 and 3 < s.t < 7.4) else 'CB'[s.light < .2])
    return cell(cv, [p.tidy(gap=0, passes=1)])


def wrecked(kind):
    """The rest of its row: as it lies, the whole ones, and how it breaks."""
    pal = {**PAL, **crash.MORE}

    def of(draw, *how):
        cv = room(44, 40, 22, 30)
        return cell(cv, draw(cv, kind, *how), pal)
    return [of(crash.wreck)] + [cargo(kind, i) for i in range(6)] + [of(crash.hits, i) for i in range(2)] + [of(crash.wreck, i) for i in range(6)]


def bits(kind, layer):
    pal, res = {**PAL, **crash.MORE}, []
    for i in range(crash.DRAWINGS):
        cv = room(76, 72, 38, 50)
        res.append(cell(cv, crash.bits(cv, kind, i)[layer], pal))
    return res


# ---- the wheel it loses
def wheel(i):
    cv = Canvas(36 + 2 * RIM, 36 + 2 * RIM, 18 + RIM, 30 + RIM)
    v = View(0)
    lies = math.radians((0, 0, 0, 14, 40, 66, 96, 90)[i])
    g = Frame((0, 0, 0)).turned(yaw=-12 if i < 3 else -12 - 6 * (i - 2))
    axle = tuple(math.cos(lies) * o + math.sin(lies) * u for o, u in zip(g.r, (0, 0, 1)))
    down = tuple(-math.cos(lies) * u + math.sin(lies) * o for o, u in zip(g.r, (0, 0, 1)))
    w = Frame((0, 0, SMALL * max(0, math.cos(lies)) + 1.6), g.f, down, axle)
    return cell(cv, [disc(cv, v, Pose(), 'wheel', w, SMALL + 1, 6, SMALL_TURN * i)])


# ---- the barrel carts of the caravan, in the fog
WAYS = [0, -45, -90, -135, 180, 135, 90, 45]        # the views, from the right clockwise
CART = 8.0                                          # its wheels


def cart(way, i, gone=0.0):
    """Half a barrel on two wheels, somebody's eyes over its rim, and a hand on it. gone: how far it has come apart."""
    cv = Canvas(56 + 2 * RIM, 56 + 2 * RIM, 28 + RIM, 42 + RIM)
    v, pose = View(WAYS[way]), Pose(spin=i, fog=1)
    k, parts = i / 4, []
    c = Frame((0, 0, (0, 1, 0, 0)[i])).turned(roll=2.4 * math.sin(TAU * k))
    tub = Part(cv, 'tub')
    rows = turned((0, 8.2), (2, 9.4), (7, 10.2), (12, 9.8), (14, 9.2), n=30)
    base = Frame(c(0, 0, 4.4), c.f, c.r, c.u)
    lay(tub, look(v, base, rows, DEPTH, (0, 0)), lambda s: ('O' if math.hypot(s.p[0], s.p[1]) < 8 else 'i') if s.cap > 0 else 'kl'[step(s.light, .4)] if 1.8 < s.t < 3.6 or 10.4 < s.t < 12 else
        'E' if min(abs(abs(s.a) - 90), 99) < 24 and abs(s.t - 7 - 1.2 * math.sin(math.radians(s.a * 12))) < .6 else 'ABC'[step(s.light + (.14 if int(s.a / 22) % 2 else 0), .1, .62)])
    parts.append((0, tub))
    for side in (1, -1):
        w = Frame(c(0, side * 12, CART), c.f, tuple(-q for q in c.u), c.r)
        parts.append(((20 if v.near(0, side) > .1 else -20) + v.near(0, side), disc(cv, v, pose, f'{SIDES[side]} wheel', w, CART, 6, i * 22.5)))
        shaft = Part(cv, 'shaft')
        a, b = v.at(*c(7, side * 6, 8)), v.at(*c(22, side * 5, 5.4))
        shaft.fill(ribbon([a, b], [2.2, 1.8]), 'i')
        shaft.tone(ribbon([(a[0], a[1] + .4), (b[0], b[1] + .4)], [.8, .8]), 'j')
        parts.append((10 if v.near(1, 0) > 0 else -10, shaft))
    # who is in it: a head of dark that only shows its eyes, a sleeve over the rim
    head = Part(cv, 'head')
    x, z = v.at(*c(0, 0, 21 + .8 * math.sin(TAU * k)))
    head.fill(curve([(x + 6.4 * math.cos(q), z + 5.6 * math.sin(q) + (2.4 if math.sin(q) > .8 else 0), False) for q in [TAU * j / 12 for j in range(12)]]), '2')
    head.tone(curve([(x - 1.6 + 3.8 * math.cos(q), z + 1.6 + 3 * math.sin(q), False) for q in [TAU * j / 10 for j in range(10)]]), '3')
    n = v.near(1, 0)
    if n > -.2:
        e = near(x + 3.2 * v.at(1, 0, 0)[0])
        rows = ['vw..wv', 'wx..xw'] if n > .5 else ['wv', 'xw'] if abs(n) < .3 else ['vw.wv', 'wx.xw']
        head.stamp(rows, e - len(rows[0]) // 2, near(z) + 1)
    parts.append((2, head))
    lip = Part(cv, 'lip')                               # the near half of its rim lies over them
    pts = [v.at(*base(9.4 * math.cos(q), 9.4 * math.sin(q), 13.6)) for q in [TAU * j / 28 for j in range(28)] if v.near(math.cos(q), math.sin(q)) > -.05]
    pts.sort()
    if len(pts) > 2:
        lip.fill(ribbon(pts, [2] * len(pts)), 'i')
        lip.tone(ribbon([(a, b + .5) for a, b in pts], [.9] * len(pts)), 'j')
        parts.append((3, lip))
    for side in (1, -1):
        q = c(5.6, side * 8.2, 19)
        if v.near(5.6, side * 8.2) < -4:
            continue
        paw = Part(cv, 'paw')
        x, z = v.at(*q)
        paw.stamp(['.BCD.', '45454', '4.4.4'] if v.near(1, 0) > -.3 else ['.BCC.', '.454.'], near(x) - 2, near(z) + 2)
        parts.append((30, paw))
    im = cell(cv, [p for _, p in sorted(parts, key=lambda q: q[0])])
    return veil(im, gone, i) if gone else im


def veil(im, gone, i):
    """It is fog again, from the ground up: a checker of it, then wisps, then nothing."""
    px, res = im.load(), im.copy()
    to = res.load()
    for y in range(im.height):
        for x in range(im.width):
            if not px[x, y][3]:
                continue
            k = gone * 1.9 - (im.height - y) / im.height * .7 - .34 * math.sin(x * .55 + y * .21 + i) - .2
            if k > .62 or k > .3 and (x + y) % 2:
                to[x, y] = (0, 0, 0, 0)
            elif k > 0:
                to[x, y] = (*(PAL['N'] if (x + y * 2) % 5 < 2 else PAL['n']), 255)
    return res


# ---- the light it took
def light(i):
    cv = Canvas(16 + 2 * RIM, 16 + 2 * RIM, 8 + RIM, 8 + RIM)
    p = Part(cv, 'light', edge=None)
    rows = [['..w..', '.wxw.', 'wxxxw', '.wxw.', '..w..'], ['..w..', '..w..', '.wxw.', 'wwxxxww', '.wxw.', '..w..', '..w..'], ['...w...', '..wxw..', '.wxxxw.', 'wxxxxxw', '.wxxxw.', '..wxw..', '...w...'],
            ['..w..', '..w..', '.wxw.', 'wwxxxww', '.wxw.', '..w..', '..w..'], ['..w..', '.wxw.', 'wxxxw', '.wxw.', '..w..'], ['.w.', 'wxw', '.w.'],
            ['..v..', '.vwv.', 'vwxwv', '.vwv.', '..v..'], ['.v.', 'vwv', '.v.'], ['v'], ['u']][i]
    if i in (1, 3):
        rows = ['...w...', '...w...', '..wxw..', 'wwxxxww', '..wxw..', '...w...', '...w...']
    p.stamp(rows, -(len(rows[0]) // 2), len(rows) // 2)
    return cell(cv, [p])


# ---- what it says
LETTERS = [([[(0, 0), (.8, 14)], [(.8, 14), (5.6, 5)], [(5.6, 5), (10.6, 14.6)], [(10.6, 14.6), (11.6, 0)]], 11.6, 0, -3), ([[(.2, 0), (.8, 14.4)]], 1, 2, 2),
           ([[(0, 0), (.8, 13.8)], [(.8, 13.8), (8, .6)], [(8, .6), (8.8, 14.6)]], 8.8, -1, 4), ([[(0, .4), (.6, 13.8)], [(.6, 13.4), (7.6, 14.4)], [(.3, 7), (6, 7.4)], [(0, .6), (8, 0)]], 7.8, 1, -4),
           ([[(1.6, 14.4), (.8, 5.6)], [(.2, 1.2), (.4, .4)]], 1.4, 2, 5)]


def stroke(a, b, w):
    """A straight one, a little longer than from a to b."""
    d = math.dist(a, b)
    f, r = ((b[0] - a[0]) / d * .8, (b[1] - a[1]) / d * .8), (-(b[1] - a[1]) / d * w / 2, (b[0] - a[0]) / d * w / 2)
    return [(a[0] - f[0] + r[0], a[1] - f[1] + r[1]), (b[0] + f[0] + r[0], b[1] + f[1] + r[1]), (b[0] + f[0] - r[0], b[1] + f[1] - r[1]), (a[0] - f[0] - r[0], a[1] - f[1] - r[1])]


def above(pts, z):
    """What of a shape lies over that line."""
    res = []
    for (a, b), (c, d) in zip(pts, pts[1:] + pts[:1]):
        if b >= z:
            res.append((a, b))
        if (b >= z) != (d >= z):
            res.append((a + (c - a) * (z - b) / (d - b), z))
    return res or [(-99, -99)] * 3


def mine(i):
    """It comes out small, too big, and then it trembles. Every letter leans another way, and none of them stands on the line."""
    cv = Canvas(76 + 2 * RIM, 34 + 2 * RIM, RIM, 27 + RIM)
    k, gap = (.66, 1.16, 1, 1)[i], (4.6, 6, 5.4, 5.4)[i]
    fat = (2.2, 3.6, 3, 3)[i]
    parts, x = [], 38 - (sum(q[1] for q in LETTERS) * k + gap * 4 + 2) / 2
    for j, (strokes, wide, up, lean) in enumerate(LETTERS):
        p = Part(cv, 'letter', edge='o')
        t = math.radians(lean + (0, 0, 2, -2)[i] * (1 if j % 2 else -1))
        at = [[(x + k * (a * math.cos(t) + z * math.sin(t)), k * (z * math.cos(t) - a * math.sin(t)) + up * k + (0, 0, j % 2, (j + 1) % 2)[i]) for a, z in q] for q in strokes]
        for q in at:
            p.fill(stroke(*q, fat), 'v')
        half = 6.4 * k + up * k
        for q in at:
            p.tone(above(stroke(*q, fat), half), 'w')
        parts.append(p)
        x += wide * k + gap
    return cell(cv, parts)


if __name__ == '__main__':
    sheet('caravan-hand', [[hand(k * 22.5, how, lit) for how, lit in (('open', False), ('claw', False), ('shut', False), ('shut', True))] for k in range(16)])
    sheet('caravan-sleeve', [sleeve()])
    sheet('caravan-cargo', [wrecked(kind) for kind in ('crate', 'barrel', 'sack')])
    sheet('caravan-crash', [bits(kind, layer) for kind in ('crate', 'barrel', 'sack') for layer in (0, 1)])
    sheet('caravan-wheel', [[wheel(i) for i in range(8)]])
    sheet('caravan-cart', [[cart(k, i) for i in range(4)] for k in range(8)] + [[cart(k, i, (i + 1) / 4.4) for i in range(4)] for k in (0, 4)])
    sheet('caravan-light', [[light(i) for i in range(10)]])
    sheet('caravan-mine', [[mine(i) for i in range(4)]])
