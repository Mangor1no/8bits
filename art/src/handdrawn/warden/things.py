"""What the Ice Warden's fight is played with, for the game (game/scripts/actors/ice_warden.gd, winters.gd) and the preview page (page/js/combat-warden.js). All of it
is what he is: something that was on its way, and froze. It hangs in the air until he stamps, and then it goes on:

    sprites/enemies/ice-warden-lance.png     the light of a thrust, frozen where it was, in cells of 104 x 104, its middle at (52, 52): a row for each of sixteen ways, from
                                             the right clockwise; it freezes (1), hangs (2), flies (1), sticks in the ground (1, its point at the cell's middle), its shadow (1)
    sprites/enemies/ice-warden-shard.png     the same of a cut, smaller, in cells of 60 x 60, its middle at (30, 30)
    sprites/enemies/ice-warden-icicle.png    a winter's icicle, in cells of 44 x 96, its point at (22, 91): it grows (4), hangs (2), falls (1)
    sprites/enemies/ice-warden-shatter.png   ice that bursts, in cells of 112 x 88, its middle on the ground at (56, 62): three sizes, seven drawings
    sprites/enemies/ice-warden-chip.png      what flies then, and lies there, in cells of 14 x 14: four of them; they turn (4), and lie there (2)
    sprites/enemies/ice-warden-statue.png    him, running, all of ice, in cells of 160 x 120, his foot at (80, 100): eight ways, from the right clockwise, four moments of his run
    sprites/enemies/ice-warden-spike.png     frost that shoots up out of the ground, in cells of 16 x 26, its foot at (8, 22): three of them, five drawings
    sprites/enemies/ice-warden-crag.png      the road itself, that freezes and stands up, in cells of 44 x 58, its foot at (22, 49): three of them; it shoots up (3), stands
                                             there (1), and falls apart (1)
    sprites/enemies/ice-warden-plinth.png    seventy winters round his legs, in cells of 88 x 56, his middle at (44, 40): what is behind him, what is before him; whole, cracked, about to burst
    sprites/enemies/ice-warden-block.png     whoever moved, in cells of 40 x 56, their foot at (20, 48): it closes (2), the light wanders over it (2), it cracks (2)
    sprites/enemies/ice-warden-word.png      what he calls, letter by letter: H A L T ! . in cells of 24 x 32, its foot at (12, 24), two drawings each
    sprites/enemies/ice-warden-gate.png      the frozen gate and the wall it is in, 800 x 72, its corner at (-280, -16): frozen, cracked, thawed
    sprites/enemies/ice-warden-frost.png     the frost that runs from the butt of his spear over all that is seen, 800 x 400, its corner at (-280, -48): how far it has come (6,
                                             three in a row)
    sprites/enemies/ice-warden-rime.png      what of it is on the two columns, in cells of 19 x 33

    python3 -m handdrawn.warden.things [name ...]
"""
import heapq
import math
import os
import random
import sys
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager

from PIL import Image

from builders.common import out
from lib.pen import Canvas, Part, compose, curve, flat, ribbon
from lib.plate import Frame, dot, ring, step
from lib.wide import FOOT, HIGH, LEFT, NIGHT, RIGHT, STANDS, TEMPLE_OVER, WALL, WIDE, X0, Y0, Temple, darker

from . import drawing, skeleton
from .drawing import SPLINTERS, Eye, edges, loft, rod
from .palette import DARK, PAL
from .poses import poses
from .skeleton import View, clamp, mix, near
from .views import DRAW

TAU = math.tau
RIM = 14                                            # px of canvas round a cell, so that the pen has room at its edges
WAYS = ['side', 'down-side', 'down', 'down-side-left', 'side-left', 'up-side-left', 'up', 'up-side']                  # from the right clockwise
FLAT = .62                                          # the floor is seen so flat: what flies over it flies along lines on it
AT = 97, 105                                        # where the butt of his spear meets the road: there the frost begins
COLD = {'5': (52, 60, 108), '6': (68, 80, 132), '7': (84, 100, 152), '8': (98, 116, 168), '9': (116, 136, 186), '0': (146, 168, 210)}              # the frozen floor
INK = {**PAL, **COLD}
SHADE = {**DARK, 'X': 'Y', 'Y': 'd', 'g': 'Y', 'f': 'e'}


def room(w, h, x, y):
    return Canvas(w + 2 * RIM, h + 2 * RIM, x + RIM, y + RIM)


def cell(cv, parts, least=((3, 'gXYfed'),)):
    parts = [p for p in parts if p.mask.getbbox()]
    im = flat(compose(parts, SHADE, least=least), INK) if parts else Image.new('RGBA', (cv.w, cv.h))
    x0, y0, x1, y1 = im.getbbox() or (RIM, RIM, RIM, RIM)
    if min(x0, y0) < RIM or x1 > cv.w - RIM or y1 > cv.h - RIM:
        raise SystemExit(f'it is cut off: {x0 - RIM, y0 - RIM, x1 - RIM, y1 - RIM} in {cv.w - 2 * RIM, cv.h - 2 * RIM}')
    return im.crop((RIM, RIM, cv.w - RIM, cv.h - RIM))


@contextmanager
def seen_from(deep):
    """With so much of the ground's depth in the picture."""
    was = skeleton.DEPTH, drawing.DEPTH, View.at.__defaults__
    skeleton.DEPTH = drawing.DEPTH = deep
    View.at.__defaults__ = (deep,)
    try:
        yield
    finally:
        skeleton.DEPTH, drawing.DEPTH, View.at.__defaults__ = was


def clear(seen, wander=0, rime=2.0, dim=0):
    """Clear ice: what light it has caught it keeps. One tone to a facet, and a hard bright line where a facet meets the next on the side of the light."""
    res = {}
    for q, s in seen.items():
        k = step(s.light, -.2, .22, .62) - dim
        if s.n[1] > rime:
            res[q] = 'ijkk'[clamp(k, 0, 3)]
            continue
        if edges(seen, q, s):
            k += 2 if s.light > 0 else 1
        elif s.n[2] > .3 and (q[0] - q[1] - 3 * wander) % 13 < 1.4:
            k += 1
        res[q] = 'cdeYXg'[clamp(k + 1, 0, 5)]
    return res


def way_of(k, n=16):
    """The way on the ground that goes at so many of n turns, clockwise on the picture, from the right."""
    a = TAU * k / n
    x, y = math.cos(a), math.sin(a) / FLAT
    d = math.hypot(x, y)
    return x / d, y / d


# ---- what a thrust leaves, and what a cut leaves
LANCE = (0, 1.2), (.08, 2.6), (.26, 3.4), (.5, 3.9), (.66, 3.2), (1, .2)
SHARD = (0, 1), (.12, 2.6), (.4, 3.4), (.6, 2.8), (1, .2)
BARBS = [(.05, 1, 9, 5.4, 1.7), (.05, -1, 8, 4.6, 1.6), (.24, 1, 12, 5.6, 2.1), (.3, -1, 13, 6, 2.2), (.02, .1, 9, 0, 1.6)]              # it splashed as it froze: along it, to which side, how far back, how far out, how thick
CHIPPED = [(.06, 1, 6, 3.6, 1.5), (.14, -1, 7, 4.2, 1.6)]


def splinter(big, k, i):
    """big: a lance, or a shard of it."""
    long, rows, wide, barbs = (52, LANCE, 104, BARBS) if big else (26, SHARD, 60, CHIPPED)
    with seen_from(FLAT):
        cv = room(wide, wide, wide // 2, wide // 2)
        e, (x, y) = Eye(cv, View(0)), way_of(k)
        dx, dz = x, -y * FLAT                       # its way on the picture, and across that
        size = math.hypot(dx, dz)
        side_ = -dz / size, dx / size
        if i == 5:                                  # its shadow
            p = Part(cv, 'shade', edge=None, crease=False)
            p.fill(ribbon([(dx * long * t, dz * long * t) for t in (-.5, -.2, .1, .34, .48)], [2, 3.4, 3.6, 3, 1.2]), 'o')
            im = cell(cv, [p], least=())
            im.putalpha(im.getchannel('A').point(lambda a: 84 if a else 0))
            return im
        parts = []
        if i == 4:                                  # it stands in the ground, askew
            a, b = (-x * long * .54, -y * long * .46, long * .46), (x * 5, y * 5, -4)
        else:
            a, b = (tuple(s * long / 2 * w for w in (x, y, 0)) for s in (-1, 1))
        lies = tuple((q - p) / long for p, q in zip(a, b))

        def kept(seen):
            return {q: s for q, s in seen.items() if i != 4 or q[1] >= -1 - .5 * (q[0] % 3 == 0)}

        def put(seen, dim=0):
            e.lay('ice', seen, clear(seen, i, dim=dim) if i else {q: 'g' if s.light > .1 else 'X' for q, s in seen.items()})
        put(kept(rod(e, a, b, [(t, r * (1.2 if i == 0 else 1)) for t, r in rows], (0, 0), (0, 0, 1), 6)))
        for t, side, back, out_, r in barbs:
            at = mix(a, b, t + (.1 if i == 0 else 0))
            tip = tuple(p - back * w for p, w in zip(at, lies))
            tip = tip[0] + side * out_ * side_[0], tip[1] + (0 if abs(side) == 1 else 0), tip[2] + side * out_ * side_[1]
            root = tuple(p + 5 * w for p, w in zip(at, lies))
            put(kept(rod(e, root, tip, ((0, r * .7), (.4, r), (1, .2)), (0, 0), (0, 0, 1), 5)), int(side < 0))
        on = e.parts(('ice',))['ice']
        on.edge = 'O' if i else 'Y'
        if i == 3:                                  # on its way: the light it was comes after it
            p = Part(cv, 'streak', edge=None, crease=False)
            for wide_, ch, end in ((8, 'd', 1), (6, 'Y', .9), (3.4, 'X', .82)):
                p.fill(ribbon([(dx * long * t, dz * long * t) for t in (0, -.4, -.66 * end, -.96 * end)], [wide_ * q * (1 if big else .74) for q in (1, 1, .7, .14)]), ch)
            parts.append(p)
        parts.append(on)
        if i == 4:                                  # and what it has thrown up there
            p = Part(cv, 'crumbs', edge='O', crease=False)
            for a_, b_, n in ((-6, 0, 1), (5, -1, 1), (0, -3, 0), (8, 1, 0)):
                p.stamp(SPLINTERS[n], a_, b_)
            parts.append(p)
        return cell(cv, parts)


def lance(k, i):
    return splinter(True, k, i)


def shard(k, i):
    return splinter(False, k, i)


# ---- a winter's icicle: a bit of an eave that isn't there
THICK = 1.34                                        # so much bigger than the first of them, and drawn at that size


def icicle(i):
    K = THICK
    cv = room(44, 96, 22, 92)
    with seen_from(.3):
        e = Eye(cv, View(0))
        grow = (.24, .5, .78, 1, 1, 1, 1)[i]
        top = 50 * K
        for f, long, thick in ((0, 47, 5.2), (-6.4, 24, 3.4), (6, 30, 3.8), (2.4, 15, 2.8), (-10, 11, 2.4), (10, 14, 2.4)):
            f, long, thick = f * K, long * K, thick * K
            l_ = long * grow
            a, b = (f, 0 if abs(f) < 3 * K else 2, top - .6 * abs(f)), (f * .9, 0, top - l_)
            seen = rod(e, a, b, ((-.02, thick * (.6 + .4 * grow)), (.3, thick * .8), (.62, thick * .5), (1, .3)), (0, 0), (1, 0, 0), 6)
            e.lay('ice', seen, clear(seen, i))
        crust = [ring(t * K, a_ * K, a_ * K, b_ * K, n=11) for t, a_, b_ in ((-3.4, 4, 9), (-1, 6, 12.6 * (.5 + .5 * grow)), (1.6, 5.6, 12 * (.5 + .5 * grow)), (3.6, 2.4, 7))]
        crust = [[(r, f, t + 1.4 * math.sin(2.1 * j + 1)) for j, (f, r, t) in enumerate(line)] for line in crust]
        seen = loft(e, Frame((0, 0, top)), crust, (0, 0))
        e.lay('rime', seen, lambda s: 'ijkk'[step(s.light, .1, .4, .72)])
        on = e.parts(('ice', 'rime'))
        on['ice'].edge = on['rime'].edge = 'O'
        parts = [on['ice'], on['rime']]
        if i == 6:
            p = Part(cv, 'streak', edge=None, crease=False)
            for x, z, l_ in ((-9, 85, 18), (0, 90, 18), (9, 87, 20)):
                p.fill(ribbon([(x, z - l_), (x, z)], [3, .8]), 'Y')
                p.tone(ribbon([(x, z - l_), (x, z - 3)], [1.4, .8]), 'X')
            parts.insert(0, p)
        return cell(cv, parts)


# ---- ice that bursts
def star(cv, r, n=8, turn=0.2, ch='Yg', z=8.0):
    """The light that was in it."""
    p = Part(cv, 'flash', edge=None, crease=False)
    for k, c in zip((1, .62), ch):
        p.fill([(r * k * (1 if j % 2 == 0 else .34) * (1 - .2 * (j % 4 == 2)) * math.cos(TAU * j / (2 * n) + turn), z + .8 * r * k * (1 if j % 2 == 0 else .34) * math.sin(TAU * j / (2 * n) + turn)) for j in range(2 * n)], c)
    return p


def sliver(p, x, z, turn, long, wide):
    """A splinter, longer than it is wide, that points that way: one side of it in the light, one in the shade."""
    c, s_ = math.cos(turn), math.sin(turn)
    if -s_ * -.56 + c * .62 < 0:                    # its left side is the one towards the light
        c, s_ = -c, -s_
    ends = (x + c * long / 2, z + s_ * long / 2), (x - c * long / 2, z - s_ * long / 2)
    left, right = ((x + c * long * .1 - k * s_ * wide / 2, z + s_ * long * .1 + k * c * wide / 2) for k in (1, -1))
    p.fill([ends[0], left, ends[1], right], 'X')
    p.tone([ends[0], (x, z), ends[1], (x + 3 * s_ * wide, z - 3 * c * wide)], 'e')
    p.tone([ends[0], left, ends[1], (x - .2 * s_, z + .2 * c)], 'g')


def shatter(big, i):
    cv = room(112, 88, 56, 62)
    s, n, rnd = (.5, .74, 1.05)[big], (9, 14, 22)[big], random.Random(5 + big)
    parts = []
    if i < 2:
        parts.append(star(cv, s * (24, 30)[i], (6, 7, 8)[big], .2 + .2 * i, ('Xg', 'YX')[i]))
    behind, before = [], []
    for q in range(n):
        a = TAU * (q + .7 * rnd.random()) / n
        far, high, long, spin = rnd.uniform(18, 46), rnd.uniform(18, 44), rnd.choice((6, 8, 10, 13, 16)) * (.7 + .3 * s), rnd.uniform(-1.2, 1.2)
        t = (i + .9) / 6.6 * rnd.uniform(.9, 1.2)
        k = 1 - (1 - min(1, t)) ** 1.7
        x, y = s * far * k * math.cos(a), s * far * k * .5 * math.sin(a)
        z = s * (4 * high * t * (1 - t) + 9 * (1 - t)) if t < 1 else 0
        if i == 6 and q % 2:
            continue
        p = Part(cv, 'splinter', edge='O')
        (behind if math.sin(a) > 0 else before).append(p)
        if t < 1:                                   # it flies point first, and turns over
            up = math.atan2(s * (4 * high * (1 - 2 * t) - 9), s * far * 1.7 * max(.1, 1 - t) ** .7 * math.cos(a) or .1)
            sliver(p, x, y + z, up + spin * t, long * (1 - .4 * (i > 4)), 3.4 if long > 7 else 2.8)
        else:
            p.stamp(SPLINTERS[i < 6], near(x), near(y) + 1)
    dust = Part(cv, 'glitter', edge=None, crease=False)
    for q in range(n + 8):
        a, r = TAU * rnd.random(), s * rnd.uniform(8, 40) * (.4 + .13 * i)
        if (q + i) % 3 and i < 6:
            dust.stamp(['g' if q % 2 else 'X'], near(r * math.cos(a)), near(.6 * r * math.sin(a) + s * (14 + 2 * i)))
    return cell(cv, [*parts, *behind, dust, *before], least=())


CHIPS = (9, 3.6), (6, 3.2), (11, 3.2), (4, 2.6)


def chip(k, i):
    cv = room(14, 14, 7, 7)
    p = Part(cv, 'chip', edge='O', crease=False)
    long, wide = CHIPS[k]
    if i < 4:
        sliver(p, .5, .5, math.pi * i / 4 + .3, long, wide)
    elif i == 4:
        sliver(p, .5, 0, .16 + .4 * (k % 2), long * .9, wide * .9)
    else:
        p.stamp(['.f..', 'fed.'] if k < 3 else ['f'], -2, 0)
    return cell(cv, [p], least=())


# ---- himself, as he ran: all of it clear ice, the cloak and the spear and the tube, too, and no fire in his eyes
ICED = dict(zip('abcdefg', 'cdeYXgg')) | dict(zip('hijk', 'dYXg')) | dict(zip('1234yz', 'cdeYXg')) | dict(zip('pqrs', 'cdYX')) | dict(zip('BCGH', 'dYXg')) | dict(zip('LMN', 'cdY')) | dict(zip('tuv', 'eXg')) | {'o': 'b', 'O': 'c'}
MOMENTS = 0, 2, 4, 6


def statue(way, i):
    pose = poses('run')[MOMENTS[i]]
    was, pose.eye = pose.eye, 'out'
    im = drawing.ink(DRAW[WAYS[way]], pose, ICED)
    pose.eye = was
    x0, y0 = drawing.CX - 80, drawing.GY - 100
    box = im.getbbox()
    if box[0] < x0 or box[2] > x0 + 160 or box[1] < y0 or box[3] > y0 + 120:
        raise SystemExit(f'it is cut off: {box}')
    im = im.crop((x0, y0, x0 + 160, y0 + 120))
    px, line = im.load(), {}                        # a dark line round all of it, so that it stands off the ice on the floor
    for y in range(im.height):
        for x in range(im.width):
            if px[x, y][3] and any(not (0 <= x + a < im.width and 0 <= y + b < im.height) or not px[x + a, y + b][3] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                line[x, y] = (*PAL['O'], 255)
    for q, c in line.items():
        px[q] = c
    return im


# ---- frost that shoots up out of the ground
SPIKES = [[(0, 0, 15, 3.4)], [(-2.4, 0, 12, 2.8), (2.6, 1, 8, 2.4)], [(2.2, 0, 13, 2.8), (-3, 1, 7, 2.2), (.4, 2, 5, 2)]]


def spike(k, i):
    cv = room(16, 26, 8, 23)
    p = Part(cv, 'spike', edge='O')
    high = (.5, 1.14, 1, .72, 0)[i]
    for x, back, h, w in SPIKES[k]:
        if not high:
            continue
        l_, lean = h * high, x * .3
        p.fill([(x - w * .8, 0 - back * .4), (x - w * .5 + lean * .3, l_ * .5), (x + lean, l_), (x + w * .5 + lean * .3, l_ * .5), (x + w * .8, -back * .4)], 'Y' if i < 3 else 'e')
        p.tone([(x + .3, -2), (x + lean + .3, l_), (x + w, l_ * .5), (x + w, -2)], 'd')
        p.tone([(x - w, -1), (x - w * .5 + lean * .3, l_ * .5), (x + lean, l_), (x - w * .1, -1)], 'X' if i < 3 else 'Y')
        p.tone(ribbon([(x - w * .32, 0), (x + lean - .2, l_ - 1)], [.9, .8]), 'g')
    if not high:
        for q, (x, n) in enumerate(((-4, 1), (1, 0), (4, 1), (-1, 0))):
            p.stamp(SPLINTERS[n], x - 1, 1 + q % 2)
    return cell(cv, [p], least=())


# ---- and more than frost: the road freezes to its bottom, and stands up. Of each blade of it: where, how far back, how high, half how wide, how it leans
CRAGS = [[(5.6, 2.2, 21, 4.6, 3.6), (-7.4, 1.6, 17, 4.4, -4), (0, 0, 35, 6.2, .8), (8.8, -.6, 9, 2.8, 3.6)],
         [(6.6, 1.8, 25, 5, 3.4), (-5, .4, 31, 5.8, -2.6), (1.4, -.8, 14, 3.8, .8), (-10.4, -.4, 10, 3, -4)],
         [(-6.6, 2, 22, 4.8, -3.4), (4.4, .6, 33, 6, 2.4), (-1.8, -.8, 16, 4, -1.4), (11, 0, 11, 3, 4.4)]]


def crag(k, i):
    cv = room(44, 58, 22, 50)
    high, parts, rnd = (.46, 1.12, 1, .97, 0)[i], [], random.Random(11 * k + 3)
    if not high:                                    # what is left of it
        p = Part(cv, 'crumbs', edge='O')
        for q in range(9):
            x, z = rnd.uniform(-12, 12), rnd.uniform(-3.4, 4)
            if q % 3 == 0:
                sliver(p, x, z + 1.6, rnd.uniform(-.5, .5), rnd.uniform(7, 10), 3.6)
            else:
                p.stamp(SPLINTERS[q % 2], near(x), near(z) + 1)
        return cell(cv, [p], least=())
    for n, (x, back, h, w, lean) in enumerate(CRAGS[k]):
        l_, foot = h * high, back * .8
        lean, tip = lean * high, (x + lean * high, foot + l_)
        left, right, mid = (x - w * .74 + lean * .42, foot + l_ * .5), (x + w * .62 + lean * .5, foot + l_ * .56), (x + w * .06 + lean * .46, foot + l_ * .44)
        p = Part(cv, f'blade{n}', edge='O')
        p.fill([(x - w, foot), left, tip, right, (x + w, foot), (x, foot - 1.6)], 'Y')
        p.tone([(x + w * .1, foot - 2), mid, tip, right, (x + w, foot - 1)], 'e')                 # the side away from the light,
        p.tone([(x + w * .62, foot - 1), (x + w * .42 + lean * .5, foot + l_ * .5), right, (x + w + 1, foot - 1)], 'd')
        p.tone([(x - w, foot - 1), left, tip, mid, (x - w * .1, foot - 1)], 'X')                  # the one that has it,
        p.tone([left, (x - w * .4 + lean * .46, foot + l_ * .56), (x - w * .52 + lean * .2, foot + l_ * .18), (x - w * .96, foot + l_ * .16)], 'Y')
        p.tone(ribbon([(x - w * .12 + lean * .2, foot + l_ * .2), mid, (x + lean * .97 - .2, foot + l_ * .95)], [.9, 1.5, .9]), 'g')          # and the edge between them
        if h > 24:                                  # something is shut in, in there
            p.tone(ribbon([(x - w * .5 + lean * .34, foot + l_ * .3), (x + w * .3 + lean * .36, foot + l_ * .37)], [1.1, 1.1]), 'e')
            p.tone(ribbon([(x - w * .4 + lean * .6, foot + l_ * .6), (x + w * .2 + lean * .64, foot + l_ * .68)], [1, 1]), 'Y')
        parts.append(p)
    p = Part(cv, 'rime', edge='O')                  # the frost round its foot
    for x, z, r in ((-9.6, -.6, 2.6), (-4.6, -1.8, 3), (1, -2.2, 3.2), (6.6, -1.8, 2.8), (11, -.4, 2.4)):
        r *= .7 + .3 * high
        p.fill([(x + r * 1.3 * math.cos(TAU * q / 12), z + r * .72 * math.sin(TAU * q / 12)) for q in range(12)], 'j')
        p.tone([(x - .4 + r * .9 * math.cos(TAU * q / 12), z + .5 + r * .44 * math.sin(TAU * q / 12)) for q in range(12)], 'k')
    parts.append(p)
    if i == 1:                                      # it has only just burst out
        p = Part(cv, 'glitter', edge=None, crease=False)
        for q in range(9):
            a = math.pi * (q + .5) / 9
            p.stamp(['g' if q % 2 else 'X'], near((15 + 4 * (q % 2)) * math.cos(a)), near(6 + (22 + 9 * (q % 3)) * math.sin(a)))
        parts.append(p)
    return cell(cv, parts, least=())


# ---- the ice round his legs
LUMPS = [(-172, 5), (-140, 9), (-104, 7), (-66, 10), (-30, 12), (4, 8), (32, 13), (64, 9), (98, 12), (130, 8), (160, 11)]


def plinth(front, i):
    cv = room(88, 56, 44, 40)
    e, n = Eye(cv, View(-90)), 11
    rows = [(0, 1.1), (4, 1.0), (10, .8), (14, .6), (12, .46)]
    rings = []
    for t, k in rows:
        line = []
        for j in range(n):
            a = TAU * j / n
            r = k * (1 + .1 * math.sin(3 * a + 1) + .07 * math.sin(5 * a + t * .2) + (.05 if j % 2 else -.05))
            line.append((25 * r * math.cos(a), 25 * r * math.sin(a), t * (1 + .24 * math.sin(2 * a + 2) + .14 * math.sin(5 * a)) if t else 0))
        rings.append(line)
    seen = loft(e, Frame(), rings, (0, 0), caps=False)
    kept = (lambda s: s.p[0] > 0) if front else (lambda s: s.p[0] <= 0)
    seen = {q: s for q, s in seen.items() if kept(s)}
    e.lay('ice', seen, drawing.glass(seen, 0, .62, 1))
    for deg, high in LUMPS:                         # crystals that have grown out of it
        a = math.radians(deg)
        if (math.cos(a) > 0) != front:
            continue
        lean = .5 + .2 * math.sin(3 * a)
        p, q = (22 * math.cos(a), 22 * math.sin(a), 1), ((22 + high * lean) * math.cos(a), (22 + high * lean) * math.sin(a), 3 + high)
        got = rod(e, p, q, ((-.1, 3.4), (.5, 2.9), (1, .4)), (0, 0), (0, 0, 1), 5)
        e.lay('ice', got, drawing.glass(got, -1, .97, 1))
    on = e.parts(('ice',))['ice']
    parts = [on]
    if i and front:
        c = Part(cv, 'cracks', edge=None, crease=False)
        for line in (((-4, 12), (-9, 7), (-7, 2), (-13, -4)), ((3, 12), (7, 8), (12, 7), (15, 1)))[:1 + i] + (((-7, 2), (-1, -1), (2, -7)), ((12, 7), (19, 9)), ((-9, 7), (-17, 9), (-20, 4)))[:3 * (i - 1)]:
            for a, b in zip(line, line[1:]):
                for j in range(9):
                    x, z = mix(a, b, j / 8)
                    for w in range(i):
                        if on.has(near(x) + w, near(z)):
                            c.stamp(['gY'[w]], near(x) + w, near(z))
        parts.append(c)
    return cell(cv, parts, least=((4, 'gfedcb'),))


# ---- whoever moved
def block(i):
    """One looks into it: only its edges and the light on it are drawn, and between them every fourth pixel."""
    cv = room(40, 56, 20, 48)
    grow = (.45, .8, 1, 1, 1, 1)[i]
    low, high, wide = -3, 38 * grow, 13.5
    f = [(-wide, low + 3), (-5, low), (7, low + .5), (wide, low + 4)]                         # its foot, from the left to the right; and above
    t = [(-wide + 2, high - 3), (-6, high - 6), (6, high - 5), (wide - 1, high - 2)]
    back = [(-4, high + 2), (6, high + 3)]
    im = Image.new('RGBA', (cv.w, cv.h))
    px = im.load()

    def draw(a, b, ch, wide_=1):
        k = max(abs(near(b[0]) - near(a[0])), abs(near(b[1]) - near(a[1])), 1)
        for j in range(k + 1):
            x, z = near(a[0] + (b[0] - a[0]) * j / k), near(a[1] + (b[1] - a[1]) * j / k)
            for w in range(wide_):
                px[cv.cx + x + w, cv.gy - 1 - z] = (*INK[ch], 255)
    for face, tone in (([f[0], f[1], t[1], t[0]], 'X'), ([f[1], f[2], t[2], t[1]], 'Y'), ([f[2], f[3], t[3], t[2]], 'd'), ([t[0], t[1], t[2], t[3], back[1], back[0]], 'k')):
        m = cv.mask(face)
        mp = m.load()
        for y in range(cv.h):
            for x in range(cv.w):
                if mp[x, y]:
                    u, v = x - cv.cx, cv.gy - 1 - y
                    w = u - .5 * v + (15, 15, 15, 12, 17, 17)[i]            # the light in it lies low on the left and high on the right: his face stays clear
                    bar = 4 < v < 15 and tone == 'X' and 0 <= w < 2 or v > 26 and tone == 'd' and 9 <= w + 1 < 11
                    if tone == 'k' or bar or (x + y) % 2 == 0 and x % 2 == 0 and not (tone == 'Y' and 14 < v < 32):
                        px[x, y] = (*INK['j' if tone == 'k' and (x + y) % 5 == 0 else 'g' if bar else tone], 255)
    for a, b, ch in ((f[0], f[1], 'O'), (f[1], f[2], 'O'), (f[2], f[3], 'O'), (f[0], t[0], 'O'), (f[3], t[3], 'O'), (t[0], back[0], 'O'), (back[0], back[1], 'O'), (back[1], t[3], 'O'),
                     (f[1], t[1], 'g'), (f[2], t[2], 'X'), (t[0], t[1], 'g'), (t[1], t[2], 'g'), (t[2], t[3], 'X')):
        draw(a, b, ch)
    if i > 3:
        for line in ([(-2, 24), (2, 18), (-1, 12), (4, 6), (2, 0)], [(2, 18), (8, 20), (11, 26)], [(-1, 12), (-8, 14), (-11, 20)])[:3 if i > 4 else 1]:
            for a, b in zip(line, line[1:]):
                draw(a, b, 'g', 2 if i > 4 else 1)
    p = Part(cv, 'rime', edge='O', crease=False)    # it lies there in a heap round their feet
    for x, z, r in ((-11, -1, 3.4), (-5, -3, 4), (2, -3, 3.6), (8, -2, 4), (12, 0, 2.6)):
        p.fill([(x + r * math.cos(TAU * j / 10), z + r * .62 * math.sin(TAU * j / 10)) for j in range(10)], 'j')
        p.tone([(x - .8 + r * .66 * math.cos(TAU * j / 10), z + .7 + r * .4 * math.sin(TAU * j / 10)) for j in range(10)], 'k')
    foot = flat(compose([p], SHADE), INK)
    im.alpha_composite(foot)
    return im.crop((RIM, RIM, cv.w - RIM, cv.h - RIM))


# ---- what he calls: strokes of ice with rime on them, and it drips
LETTERS = {'H': [[(1.6, 1), (1.6, 12.4)], [(8.6, 1), (8.6, 12.4)], [(1.6, 6.8), (8.6, 6.8)]],
           'A': [[(1.2, .8), (4.2, 12.4)], [(5.4, 12.4), (8.8, .8)], [(2.6, 4.6), (7.4, 4.6)], [(4, 12), (5.6, 12)]],
           'L': [[(1.8, 12.4), (1.8, 1.4)], [(1.8, 1.4), (8.6, 1.4)]],
           'T': [[(1, 12), (9.2, 12)], [(5.1, 12), (5.1, .8)]],
           '!': [[(5, 12.4), (5, 5.4)], [(5, 1.4), (5, .8)]],
           '.': [[(5, 4.4), (5, 2.6)]]}


def word(ch, i):
    """The second drawing is squashed: it lands."""
    cv = room(24, 32, 12, 24)
    p = Part(cv, 'letter', edge='o')
    wide, high = (1.12, 1.24) if i == 0 else (1.3, .96)
    ways = [[((x - 5) * wide, z * high) for x, z in line] for line in LETTERS[ch]]
    fat = 1.75 if ch == '.' else 1                  # (nobody answers: three lumps of it)
    for way in ways:
        p.fill(ribbon(way, [4.2 * fat] * len(way)), 'd')
    for way in ways:
        p.tone(ribbon([(x - .6, z + .4) for x, z in way], [2.6 * fat] * len(way)), 'Y')
        p.tone(ribbon([(x - 1.1, z + .5) for x, z in way], [1.2 * fat] * len(way)), 'X')
    img = p.mask.load()                             # rime on every upper edge of it, and icicles under every lower one
    for x in range(-11, 12):
        for z in range(20, -4, -1):
            X, Y = cv.cx + x, cv.gy - 1 - z
            if img[X, Y] and not img[X, Y - 1]:
                for q in range(2 + (x % 3 > 0)):
                    if img[X, Y + q]:
                        p.stamp(['g' if q < 2 else 'X'], x, z - q)
    if i == 0:
        for x, z, l_ in {'H': [(-4, 0, 4), (0, 6, 3), (3, 0, 3)], 'A': [(-4, 0, 3), (4, 0, 4), (0, 4, 2)], 'L': [(-2, 0, 4), (2, 0, 3), (4, 0, 2)], 'T': [(0, 0, 4), (-4, 13, 3), (4, 13, 4)], '!': [(0, 0, 3)], '.': []}[ch]:
            q = Part(cv, 'drip', edge='o')
            q.fill([(x - 1.4, z + 1), (x, z - l_), (x + 1.4, z + 1)], 'X')
            p.fill([(x - 1.4, z + 1), (x, z - l_), (x + 1.4, z + 1)], 'X')
    return cell(cv, [p], least=())


# ---- the gate he holds
DOOR = 103, 124, 29                                 # from there to there, and so far down


def noise(x, a, b, c):
    return math.sin(x * a + b) + .6 * math.sin(x * a * 2.3 + c) + .4 * math.sin(x * a * 4.1 + b * c)


EAVES = -16                                         # the wall's upper edge


def eaves(x):
    """The upper edge of the wall there: at both ends it has fallen, course by course."""
    k = (-132 - x) // 9 if x < -132 else (x - 372) // 9 if x >= 372 else 0
    return min(33, EAVES + 8 * k + 3 * (k % 2))


def gate(i):
    """The wall has icicles along its eaves and rime on its head and its foot; the gate is shut with water that froze as it fell. At the end only the drops are left."""
    im, rnd = Image.new('RGBA', (WIDE, 72)), random.Random(70)
    px = im.load()
    x0, x1, low = DOOR

    def put(x, y, ch):
        if X0 <= x < X0 + WIDE and EAVES <= y < EAVES + 72:
            px[x - X0, y - EAVES] = (*darker(PAL[ch], x, y, over=TEMPLE_OVER), 255)
    if i < 2:
        for x in range(x0 - 3, x1 + 3):             # the curtain: columns of ice, side by side
            u = (x - x0) / (x1 - x0)
            col = noise(x, .9, 1, 2)
            foot = low + 3 + near(2.2 * math.sin(math.pi * clamp(u, 0, 1)) + .8 * math.sin(x * 1.3))
            for y in range(-3 + near(1.4 * math.sin(x * .8)), foot + 1):
                t = .2 + .34 * col + .16 * math.sin(y * .31 + 2 * col) - .5 * (abs(u - .5) < .34 and y > 7) * (1 - abs(u - .5) * 2)
                ch = 'abcdYXg'[step(t, -.46, -.12, .2, .5, .84, 1.2)]
                if x in (x0 - 3, x1 + 2) or y == foot:
                    ch = 'O'
                put(x, y, ch)
        for x in range(x0 - 7, x1 + 7):             # and it has come out over the threshold
            u = (x - (x0 + x1) / 2) / 17
            for y in range(low + 1, low + 1 + near(6 * math.sqrt(max(0, 1 - u * u)))):
                put(x, y, 'O' if y == low + near(6 * math.sqrt(max(0, 1 - u * u))) else 'gXYf'[(x * 3 + y * 5) % 4] if y < low + 3 else 'e')
    here = {(x, y) for x in range(x0 - 3, x1 + 3) for y in range(-4, 40) if px[x - X0, y - EAVES][3]}
    for x in range(X0, X0 + WIDE):                  # rime along the foot of the wall, and on its head
        head = eaves(x)
        if head > 24 or i == 2 and not (x0 - 12 < x < x1 + 12):
            continue
        deep = near(1.6 + 1.1 * noise(x, .21, 0, 3)) - (i == 2) * 2
        for q in range(deep):
            if (x, 27 + q) not in here and not x0 <= x <= x1:
                put(x, 27 + q, 'k' if q == 0 else 'j' if q < deep - 1 else 'i')
        if i < 2:
            for q in range(near(2.6 + noise(x, .17, 2, 1))):
                put(x, head + q, 'k' if q < 1 else 'j')
    x = X0 + 2
    while x < X0 + WIDE:                            # and icicles from its eaves, the longest of them down over the banners
        head = eaves(x)
        long = rnd.choice((6, 9, 11, 14, 18, 23, 29)) * (.55 + .45 * abs(math.sin(x * .05 + .4)))
        if head > EAVES:
            long = min(long, 26 - head)
        if i == 2:
            long *= .4
        if long > 2:
            wide = 3 if long > 9 else 2
            for y in range(near(long)):
                k = y / long
                for a_ in range(wide if k < .45 else max(1, wide - 1) if k < .8 else 1):
                    if (x + a_, head + 1 + y) not in here:
                        put(x + a_, head + 1 + y, 'g' if a_ == 0 else 'X' if a_ < wide - 1 else 'd')
                if k < .5 and wide > 2 and (x + wide, head + 1 + y) not in here:
                    put(x + wide, head + 1 + y, 'O')
            if (x, head + 1 + near(long)) not in here:
                put(x, head + 1 + near(long), 'O' if i < 2 else 'X')
        x += rnd.choice((3, 4, 4, 5, 7)) + (i == 2) * 6
    if i == 1:
        for line in ([(113, -3), (109, 4), (112, 11), (107, 18), (110, 25), (106, 33)], [(112, 11), (118, 15), (117, 22), (122, 28)], [(109, 4), (104, 7)], [(118, 15), (124, 11)]):
            for a_, b_ in zip(line, line[1:]):
                for x, y in drawing._line(a_, b_):
                    put(x, y, 'g')
                    put(x + 1, y, 'o')
    return im


# ---- all that is seen, as the frost runs over it
def ferns(temple):
    """Frost ferns: from the butt of his spear long stems run out over the road, each bends as it goes, and off both sides of it, at sixty degrees, come its fronds, and theirs. When each bit of them is there."""
    rnd, res = random.Random(11), {}

    def grow(x, y, a, long, t, rank, bend):
        n, since, side = int(long), 0, 1
        for j in range(n):
            x, y, a, t = x + math.cos(a), y + math.sin(a) * .8, a + bend + rnd.uniform(-.02, .02), t + (1 if rank == 0 else 1.5)
            q = near(x), near(y)
            if not (LEFT - 60 < x < RIGHT + 60 and 26 < y < FOOT + 20):
                return
            if temple.what(*q) not in (STANDS, WALL) and (q not in res or res[q][1] > rank):               # (it runs on behind what stands there)
                res[q] = t, rank
            since += 1
            if rank < 2 and since >= (8, 4)[rank]:
                since, side = 0, -side
                left = (n - j) / n
                grow(x, y, a + side * math.radians(58), ((40, 8)[rank]) * (.35 + .65 * left) * rnd.uniform(.7, 1.1), t, rank + 1, -side * (.010, .03)[rank])
    for deg, long, bend in ((-13, 290, -.0006), (8, 330, .0014), (30, 330, .0004), (50, 300, -.0008), (72, 270, .0008), (97, 250, -.0012), (118, 260, .0010), (139, 270, -.0006),
                            (160, 250, -.0008), (178, 230, .0018), (207, 170, .0016), (322, 90, -.006)):
        grow(*AT, math.radians(deg), long, 0, 0, bend)
    return res


def cold(rgb, steps=(98, 132, 158, 176, 200)):
    """The same, seen through ice."""
    return '567890'[step(.3 * rgb[0] + .59 * rgb[1] + .11 * rgb[2], *steps)]


def frost():
    """The floor first, and then what stands round it: rime on every upper edge of it, and on each clump of leaves."""
    temple, foot, n = Temple(), 31, 6
    lines = ferns(temple)
    what = {(x, y): temple.what(x, y) for y in range(Y0 - 1, Y0 + HIGH) for x in range(X0, X0 + WIDE)}
    here = {q for q, k in what.items() if q[1] >= Y0 and (q[1] >= foot or k == STANDS)}
    when, todo = {}, []
    for q, (t, rank) in lines.items():
        if q in here:
            when[q] = t
            heapq.heappush(todo, (t, q))
    while todo:                                     # from every line of it the ice closes over what lies between
        t, (x, y) = heapq.heappop(todo)
        if when[x, y] < t:
            continue
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = x + a, y + b
            if q in here and t + 2.4 < when.get(q, 1e9):
                when[q] = t + 2.4
                heapq.heappush(todo, (t + 2.4, q))
    last = max(t for (x, y), t in when.items() if LEFT <= x < RIGHT and foot <= y < FOOT)
    ends = [last * ((f + 1) / (n - 1)) ** 1.25 for f in range(n - 1)] + [1e9]
    res = Image.new('RGBA', (WIDE * 3, HIGH * 2))
    dpx = res.load()
    for (x, y), t in when.items():
        c = temple.bare(x, y)
        rank = lines.get((x, y), (0, 9))[1]
        if what[x, y] == STANDS:
            leaf = c[1] > c[0] + 8 and c[1] > c[2] + 8
            ch = cold(c, (46, 62, 76, 90, 108)) if leaf else cold(c)
            if what[x, y - 1] != STANDS or leaf and c[1] > 150 and (x + y) % 3:
                ch = 'k' if what[x, y - 1] != STANDS and x % 3 else 'j'
        else:
            ch = base = cold(c)
            calm = clamp(math.hypot((x - 120) / 165, (y - 180) / 120), 0, 1)                  # where he is fought there is less of it
            if rank == 0:
                ch = 'i' if calm < .55 else 'j'
            elif rank == 1:
                ch = '0' if calm < .7 else 'i'
            elif rank == 2 and calm > .4:
                ch = '0' if base < '9' else 'i'
        for f in range(n):
            if t <= ends[f]:
                edge = f < n - 1 and t > ends[f] - 7
                dpx[f % 3 * WIDE + x - X0, f // 3 * HIGH + y - Y0] = (*darker(INK['k' if edge and rank < 3 else 'j' if edge and (x + y) % 2 else ch], x, y, over=TEMPLE_OVER), 255)
    return res


def rime(k):
    """The two columns, seen through ice, and rime on what is broken off."""
    im = Image.open(out('sprites', 'arena', f'column-{"ab"[k]}.png')).convert('RGBA')
    px, res = im.load(), Image.new('RGBA', im.size)
    dpx = res.load()
    for x in range(im.width):
        top = next((y for y in range(im.height) if px[x, y][3]), None)
        for y in range(im.height):
            r, g, b, a = px[x, y]
            if not a:
                continue
            v = .3 * r + .59 * g + .11 * b
            ch = 'O56789ijk'[step(v, 50, 80, 110, 140, 170, 196, 216, 236)]
            if y - top < 3 + near(1.1 + 1.2 * math.sin(x * 1.1 + k)) and top < 14 and ch != 'O':
                ch = 'k' if x < im.width * .6 else 'j'
            dpx[x, y] = (*INK[ch], 255)
    return res


ROWS = {'lance': [[(lance, k, i) for i in range(6)] for k in range(16)], 'shard': [[(shard, k, i) for i in range(6)] for k in range(16)],
        'icicle': [[(icicle, i) for i in range(7)]], 'shatter': [[(shatter, k, i) for i in range(7)] for k in range(3)], 'chip': [[(chip, k, i) for i in range(6)] for k in range(4)],
        'statue': [[(statue, w, i) for i in range(4)] for w in range(8)], 'spike': [[(spike, k, i) for i in range(5)] for k in range(3)],
        'crag': [[(crag, k, i) for i in range(5)] for k in range(3)],
        'plinth': [[(plinth, front, i) for i in range(3)] for front in (False, True)], 'block': [[(block, i) for i in range(6)]],
        'word': [[(word, ch, i) for ch in LETTERS for i in range(2)]], 'gate': [[(gate, i)] for i in range(3)], 'frost': [[(frost,)]], 'rime': [[(rime, k) for k in range(2)]]}


def _one(job):
    try:
        return job[0](*job[1:])
    except SystemExit as e:
        return f'{job[0].__name__}{job[1:]}: {e}'


def build(names=None):
    jobs = [(name, j, i, job) for name in names or ROWS for j, row in enumerate(ROWS[name]) for i, job in enumerate(row)]
    jobs.sort(key=lambda q: q[0] not in ('frost', 'statue'))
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
        where = out('sprites', 'enemies', f'ice-warden-{name}.png')
        im.save(where, optimize=True)
        print('wrote', where, im.size, os.path.getsize(where) // 1024, 'KB')


if __name__ == '__main__':
    build(sys.argv[1:])
