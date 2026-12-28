"""What the last fight is played with, for the game (game/scripts/actors/last_keeper.gd, throne.gd) and the preview page (page/js/combat-throne.js). From art/src:

    python3 -m handdrawn.aldric.things [sheet ...]      writes art/sprites/enemies/hollow-keeper-<sheet>.png

    ground    the hall, 800 x 400 (place.py): 2 the lights flicker; a row for each of its four lights
    sun       the sky's own: 4 it streams; rows: the eclipse, the dark (he has put out what streams from it), the first gold comes round it, the sun as it is; and a row of 8, the black one breaks and falls away like burnt paper
    throne    he sits in it 8, he looks up 4, he rises 6; and a row for the empty one: whole, and what is left when it has been torn out
    thrown    the throne as it turns over in the air, 8
    shard     what breaks off it and off his armour, one kind a row (4): 8 it turns as it falls
    sword     the great sword, spinning flat over the ground: 8 times once round
    lantern   on its long chain, as it is swung: sixteen ways, from the right clockwise; rows: 2 it flickers
    halfsun   what it leaves on the ground: a black sun that goes down there: 2 it comes up, 4 it streams, 2 it goes down
    crescent  what his strokes throw: thirty-two ways, one below the other: 3
    arc       what Lio's strokes throw back at last, gold: sixteen ways, one below the other: 2
    eclipse   a small black sun, in the air: rows: 4 it comes, 4 it streams, 5 it bursts
    blacksun  the great one, down here: rows: 4 it flies, 3 it comes down, 6 it breaks, 4 it comes nearer
    frost     where his fist comes down: 7
    blast     an eclipse that lies on the floor: 7 drawings; rows: 100 px, 62 px, 84 px
    quake     where his sword comes down, or his throne: the flagstones leap, 92 px round: 8
    end       from the front alone: he goes down on his knee 6, he kneels 4, he holds out his hand 6, the light in him is gold 4, and he is all light, from his feet up 10
"""
import functools
import importlib
import math
import os
import random
import sys
from concurrent.futures import ProcessPoolExecutor

from PIL import Image

from builders.common import out
from handdrawn.hollow.road import BAYER, noise
from handdrawn.hollowkeeper.things import mess, splits
from handdrawn.sentinel.drawing import spot
from handdrawn.warden.drawing import loft
from lib.pen import Canvas, Part, compose, curve, flat
from lib.plate import Frame, step, turned

from . import drawing as D
from . import place, throne
from .palette import DARK, PAL
from .skeleton import Pose, near
from .views import VIEWS, draw

TAU = math.tau
FLAT = .62
BLACK = PAL['n']
PALE = PAL['p'], PAL['q'], PAL['C'], PAL['K'], PAL['t'], PAL['%']                                # what streams from the black sun, from its ends in
GOLDEN = (96, 50, 58), (170, 88, 58), (226, 142, 66), (255, 200, 98), (255, 232, 160), (255, 252, 232)
RIM = 16


def b4(x, y):
    return (BAYER[y % 4][x % 4] + .5) / 16


def turn(a, b):
    return (a - b + 180) % 360 - 180


class Sheet:
    """A picture one sets pixels in, and what lies outside it doesn't count."""
    def __init__(self, w, h):
        self.im = Image.new('RGBA', (w, h))
        self.px, self.w, self.h = self.im.load(), w, h

    def __call__(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (*(PAL[c] if isinstance(c, str) else c), 255)

    def on(self, x, y):
        return 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] > 0


# ---- what streams from behind a black sun
# which way (0 to the right, 90 up), how far, how broad: longest to its two sides, as in the real one
STREAMS = [(4, 46, 15), (-19, 26, 9), (27, 24, 8), (52, 15, 8), (80, 12, 9), (103, 15, 7), (131, 21, 9), (157, 30, 9), (181, 50, 14), (206, 27, 9), (236, 14, 9), (268, 11, 10), (301, 15, 9)]


def corona(put, cx, cy, big, i, tones=PALE, k=1.0, flat=1.0, bare=5.0, n=4, spin=0.0, inner=0.0, seed=3, heat=1.0):
    """k: how far it streams, 1 as in the sky; flat: it lies on the ground; inner: from there on out."""
    hair = noise(seed, 1.0)
    far = big + 62 * k
    for y in range(math.floor(cy - far * flat), math.ceil(cy + far * flat)):
        for x in range(math.floor(cx - far), math.ceil(cx + far)):
            u, v = x + .5 - cx, (y + .5 - cy) / flat
            r = math.hypot(u, v)
            if r < max(big - 1, inner) or r > far:
                continue
            a = math.degrees(math.atan2(-v, u)) - spin
            long = bare * k + sum(h * k * (1 + .13 * math.sin(TAU * i / n + at)) * math.exp(-(turn(a, at) / w) ** 2) for at, h, w in STREAMS)
            s = (r - big) / long
            if s >= 1:
                continue
            c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
            m = (1 - max(0, s)) ** 1.35 * heat + .30 * (hair(40 + 15 * c, 40 + 15 * q) - .5) * min(1, 4 * s) + .10 * (hair(90 + 7 * c + r * .16, 90 + 7 * q - i * .9) - .5)
            t = int(m * 5.6 + b4(x, y) - .5)
            if t > 0:
                put(x, y, tones[min(5, t)])


def disc(put, cx, cy, big, rim=1.6, edge='%', inner='K', high=1.0):
    """The black of it, and its thin white-hot edge."""
    for y in range(math.floor(cy - big * high - 1), math.ceil(cy + big * high + 1)):
        for x in range(math.floor(cx - big - 1), math.ceil(cx + big + 1)):
            r = math.hypot(x + .5 - cx, (y + .5 - cy) / high)
            if r < big:
                put(x, y, BLACK if r < big - rim else edge if r > big - .6 * rim - .4 else inner)


SKY = 256, 136, 128, 68


def sun(row, i):
    w, h, cx, cy = SKY
    put, big = Sheet(w, h), place.SUN[2]
    if row == 0:
        corona(put, cx, cy, big, i)
        disc(put, cx, cy, big)
    elif row == 1:                                  # it is put out: only the thinnest edge of it can still be seen
        corona(put, cx, cy, big, i, (PAL['P'], PAL['P'], PAL['p'], PAL['p'], PAL['q'], PAL['q']), .16, bare=9)
        disc(put, cx, cy, big, 1.2, 'q', 'p')
        for a in range(-60, 61, 2) if i % 2 else range(-52, 53, 2):
            put(round(cx - .5 + (big - .4) * math.cos(math.radians(a + 90))), round(cy - .5 - (big - .4) * math.sin(math.radians(a + 90))), 'C' if abs(a) > 24 else 'r')
    elif row == 2:                                  # the first of it comes round the edge: a ring with one stone
        corona(put, cx, cy, big, i, GOLDEN, 1.06)
        disc(put, cx, cy, big, 1.8, (255, 232, 160), (255, 200, 98))
        a = math.radians(44)
        bead(put, cx + (big - .5) * math.cos(a), cy - (big - .5) * math.sin(a), i)
    else:
        rays(put, cx, cy, big, i)
    return put.im


def bead(put, x, y, i):
    k = (1, 1.12, .94, 1.06)[i % 4]
    points = [(0, 40, 2.6), (180, 27, 2.4), (90, 34, 2.6), (270, 27, 2.4), (45, 19, 2), (135, 16, 2), (225, 16, 2), (315, 19, 2)]
    for yy in range(round(y - 40), round(y + 41)):
        for xx in range(round(x - 46), round(x + 47)):
            u, v = xx + .5 - x, y - yy - .5
            r, star = math.hypot(u, v), -9
            for at, long, w in points:
                c, q = math.cos(math.radians(at)), math.sin(math.radians(at))
                on = u * c + v * q
                if on > 0:
                    star = max(star, w * (1 - on / (long * k)) - abs(u * q - v * c))
            if r < 6.2 * k:
                put(xx, yy, (255, 255, 250))
            elif r < 8.4 * k or star > .9:
                put(xx, yy, GOLDEN[5])
            elif star > .1:
                put(xx, yy, GOLDEN[4])
            elif (1 - r / (17 * k)) > b4(xx, yy):
                put(xx, yy, GOLDEN[3])


@functools.lru_cache(None)
def beams():
    """So far its light reaches in every direction, 720 of them: a calm round glow, and out of it rays of many lengths, thin ones."""
    rnd, long = random.Random(12), [0.0] * 720
    for n in range(34):
        at, far, wide = 720 * (n + rnd.uniform(-.3, .3)) / 34, rnd.choice((.34, .5, .7, .86, 1)), rnd.uniform(3.2, 7)
        for m in range(-40, 41):
            long[round(at + m) % 720] = max(long[round(at + m) % 720], far * max(0, 1 - abs(m) / wide / 2.2))
    return long


def rays(put, cx, cy, big, i, much=1.0):
    """The sun as it is."""
    long = beams()
    for y in range(put.h):
        for x in range(put.w):
            u, v = x + .5 - cx, y + .5 - cy
            r, a = math.hypot(u, v), math.degrees(math.atan2(-v, u)) % 360
            if r < big:
                put(x, y, (255, 255, 246) if r < big - 2.5 else (255, 246, 196))
                continue
            s = (r - big) / (46 * much)
            m = max(0, 1 - s * .92) ** 1.5 * .86
            q = (r - big) / ((64 if (int(a) // 9 + i) % 3 else 56) * much)
            on = long[int(a * 2) % 720]
            if q < on:
                m = max(m, .30 + .62 * (1 - q / on) * (1 - .55 * q))
            t = int(m * 4.4 + b4(x, y) - .2)
            if t > 0:
                put(x, y, GOLDEN[min(5, 1 + t)])


def breaks(i):
    """The black one breaks: light comes through the cracks, its pieces glow at their edges, and fall away as burnt paper does."""
    w, h, cx, cy = SKY
    put, big = Sheet(w, h), place.SUN[2]
    if i >= 2:
        rays(put, cx, cy, big - 1, i, (0, 0, .34, .6, .84, 1, 1, 1)[i])
    else:
        corona(put, cx, cy, big, i, GOLDEN, 1.06 + .1 * i)
    pieces = {}
    for y in range(cy - big, cy + big + 1):
        for x in range(cx - big, cx + big + 1):
            if math.hypot(x + .5 - cx, y + .5 - cy) < big:
                piece, gap = splits(x + 300, y + 300, 11, 11, 12)
                pieces.setdefault(piece, []).append((x, y, gap))
    for piece, all_ in sorted(pieces.items()):
        mx, my = sum(q[0] for q in all_) / len(all_) + .5 - cx, sum(q[1] for q in all_) / len(all_) + .5 - cy
        k = mess(*piece, 5)
        t = max(0, i - 1.6 - 1.7 * k)
        dx, dy = mx * .16 * t + 1.6 * math.sin(3 * t + 9 * k) * t, my * .10 * t + 1.15 * t * t
        keep = 1 - max(0, t - 1) / 4.6
        wide = (.8, 1.5, 2.1, 2.3, 2.6, 3, 3.4, 4)[i]
        for x, y, gap in all_:
            u, v = x + .5 - cx - mx, y + .5 - cy - my
            if gap < wide:
                if i < 2:
                    put(x, y, (255, 252, 232) if gap < wide * .6 else (255, 200, 98))
                continue
            if keep <= 0 or mess(x // 2, y // 2, 8) > keep + .12:
                continue
            X, Y = round(x + dx - u * (1 - keep) * .5), round(y + dy - v * (1 - keep) * .5)
            put(X, Y, GOLDEN[2] if gap < wide + 1 else GOLDEN[1] if gap < wide + 1.8 and t > 0 else BLACK)
    return put.im


# ---- the throne
SEATED = 148, 122, 74, 98


def seat(row, i):
    w, h, cx, gy = SEATED
    cv = Canvas(w + 2 * RIM, h + 2 * RIM, cx + RIM, gy + RIM)
    if row == 3:
        if i:
            return stump()
        parts = throne.solid(cv, Frame((-6, 0, 0)))
    else:
        parts = throne.held(cv, throne.poses(('sits', 'looks', 'rises')[row])[i])
    return cut(cv, parts, w, h)


def cut(cv, parts, w, h, least=D.LEAST):
    im = flat(compose([p for p in parts if p.mask.getbbox()], DARK, least=least), PAL)
    x0, y0, x1, y1 = im.getbbox()
    if min(x0, y0) < RIM or x1 > RIM + w or y1 > RIM + h:
        raise SystemExit(f'it is cut off: {x0 - RIM, y0 - RIM, x1 - RIM, y1 - RIM} in {w, h}')
    return im.crop((RIM, RIM, RIM + w, RIM + h))


def stump():
    """What is left: a hole in the step, broken stone round it, and the light of the lantern has burnt it."""
    w, h, cx, gy = SEATED
    put = Sheet(w, h)
    tones = place.FLOOR[0]
    for y in range(gy - 16, gy + 7):
        for x in range(cx - 36, cx + 36):
            u, v = (x + .5 - cx) / 30, (y + .5 - gy + 4) / 9
            piece, gap = splits(x + 200, (y + 100) * 1.7, 9, 9, 4)
            r = math.hypot(u, v) + .30 * (mess(*piece) - .5)
            if r < .74:
                put(x, y, BLACK if r < .62 else tones[1])
            elif r < 1.16:
                put(x, y, tones[1] if gap < 1.2 else tones[6] if gap < 2.4 and (x + y) % 2 == 0 else tones[4 + round(mess(*piece, 2))])
    rnd = random.Random(3)
    for n in range(26):
        a, r = TAU * rnd.random(), rnd.uniform(.9, 1.5)
        x, y, b = round(cx + 30 * r * math.cos(a)), round(gy - 4 + 9 * r * math.sin(a)), rnd.choice((1, 2, 2, 3))
        for q in range(b):
            for p in range(b + 1):
                put(x + p, y - q, tones[6] if q == b - 1 else tones[3 if p < b else 2])
    return put.im


FLUNG = 124, 116, 62, 58


def thrown(i):
    w, h, cx, cy = FLUNG
    cv = Canvas(w + 2 * RIM, h + 2 * RIM, cx + RIM, cy + RIM)
    f = Frame((0, 0, 0)).turned(yaw=18, pitch=-45 * i, roll=11).turned((0, 0, -36))
    return cut(cv, throne.solid(cv, f, cold=0), w, h)


# ---- pieces
PIECES = [([(-7, -4), (-2, -6), (6, -3), (7, 2), (1, 6), (-6, 3)], 3.4), ([(-6, -5), (5, -4), (8, 0), (0, 5), (-7, 1)], 2.6), ([(-8, -2), (0, -3.4), (9, 0), (0, 3.4), (-8, 2)], 2.6), ([(-4, -4), (3, -5), (5, 1), (-1, 5)], 3)]


def shard(kind, i):
    w = 28
    cv = Canvas(w + 2 * RIM, w + 2 * RIM, w // 2 + RIM, w // 2 + RIM)
    e = D.Eye(cv, VIEWS['down'])
    f = Frame((0, 0, 0)).turned(yaw=45 * i + 30 * kind, pitch=90 * math.sin(TAU * i / 8 + kind), roll=45 * i)
    pts, thick = PIECES[kind]
    pts = throne.right_way(pts)

    def tone(seen, q, s):
        k = step(s.light, -.3, .1, .5, .8)
        if s.cap and kind == 2 and abs(s.p[1]) < 1:
            return 'z' if s.light > 0 else 'y'
        return 'abcdef'[min(5, k + (1 if s.cap and (s.p[0] - s.p[1]) % 9 < 1.2 else 0))]
    seen = loft(e, f, [[(a, b, -thick / 2) for a, b in pts], [(a, b, thick / 2) for a, b in pts]], spot(e.v, f.o))
    e.lay('slab', seen, {q: tone(seen, q, s) for q, s in seen.items()})
    return cut(cv, list(e.parts(['slab']).values()), w, w, least=())


# ---- the great sword in the air
SPIN = 112, 80, 56, 40
HILT = 17.0                                         # so far from the end of its pommel it turns


def sword(i):
    """It turns flat, and tears the light open behind its point, as every stroke of his does."""
    w, h, cx, cy = SPIN
    a0 = 45 * i
    put = Sheet(w, h)
    tip = D.knight.GUARD + D.knight.BLADE + 4 - HILT + 10
    for y in range(h):                              # the crescent behind it
        for x in range(w):
            u, v = x + .5 - cx, (y + .5 - cy) / FLAT
            r, a = math.hypot(u, v), math.degrees(math.atan2(v, u))
            late = (a0 - a) % 360
            if late > 150:
                continue
            k = 1 - late / 150
            outer, deep = tip + 2.4, 21 * k ** .8
            if not outer - deep < r < outer + 1.4 * k:
                continue
            d = outer - r
            put(x, y, '%' if d < 1.7 and k > .12 else 'K' if d < 2.8 or deep - d < 1.3 else 'C' if deep - d < 3 * k + .6 else 'n')
        for x in range(w):                          # and behind its pommel, a small one
            u, v = x + .5 - cx, (y + .5 - cy) / FLAT
            r, a = math.hypot(u, v), math.degrees(math.atan2(v, u))
            late = (a0 + 180 - a) % 360
            if late < 95 and HILT - 5 * (1 - late / 95) < r < HILT + 1:
                put(x, y, 'K' if r > HILT - .6 else 'C')
    c, s = math.cos(math.radians(a0)), math.sin(math.radians(a0))
    cv = Canvas(w, h, cx, cy)

    def at(t, side, up=0.0):
        return t * c - side * s, -(t * s + side * c) * FLAT + up
    p = Part(cv, 'sword')
    root = tip - D.knight.BLADE
    long = [at(root, 3.6), at(tip - 8, 3), at(tip, 0), at(tip - 8, -3), at(root, -3.6)]
    p.fill(long, 'v')
    lit = 1 if c * .56 + s * .62 > 0 else -1       # the side that the light falls on
    p.tone([at(root, 4 * lit), at(tip - 8, 3.6 * lit), at(tip, .4 * lit), at(tip - 7, 1.3 * lit), at(root, 1.6 * lit)], 'x')
    p.tone([at(root, 1.7 * lit), at(tip - 7, 1.3 * lit), at(tip - 1, 0), at(tip - 7, .2 * lit), at(root, .3 * lit)], 'w')
    p.tone([at(root, .5), at(tip - 12, .5), at(tip - 12, -.5), at(root, -.5)], 'q')
    g = Part(cv, 'hilt')
    g.fill([at(-HILT + 3, 1.4), at(root - 1, 1.4), at(root - 1, -1.4), at(-HILT + 3, -1.4)], 'H')
    g.tone([at(-HILT + 3, 1.6 * lit), at(root - 1, 1.6 * lit), at(root - 1, .2 * lit), at(-HILT + 3, .2 * lit)], 'I')
    g.fill([at(root - 2, 8.6), at(root + 1.4, 8), at(root + 1.4, -8), at(root - 2, -8.6)], 'y')
    g.tone([at(root - 2, 8.8 * lit), at(root + 1.4, 8.2 * lit), at(root + 1.4, 0), at(root - 2, 0)], 'z')
    g.fill([at(-HILT - 1.4 + 2.6 * math.cos(TAU * k / 8), 2.6 * math.sin(TAU * k / 8)) for k in range(8)], 'z')
    top = flat(compose([p, g], DARK, least=()), PAL)
    put.im.alpha_composite(top)
    return put.im


# ---- the lantern on its chain
LAMP = 44, 40, 22, 20


def lantern(row, k):
    """Swung so fast it lies in the air, its bottom outwards; the light in it streams back."""
    w, h, cx, cy = LAMP
    cv = Canvas(w + 2 * RIM, h + 2 * RIM, cx + RIM, cy + RIM)
    e = D.Eye(cv, VIEWS['down'])
    a = math.radians(22.5 * k)                      # clockwise from our right: down is towards us, his front
    way = math.sin(a), -math.cos(a), -.34           # (his right is our left)
    from lib.plate import along, unit
    f = along((0, 0, 0), unit(way), (0, 0, 1))
    snap = spot(e.v, f.o)

    def glass(s):
        r = abs((s.a + 30) % 60 - 30)
        if r > 23:
            return 'c'
        d = abs(s.t + (.6 if row else -.4)) / 5.4 + abs((s.a) % 360 - 180) / 420
        return 't' if d < .34 else 's' if d < .62 else 'r' if d < .86 else 'q'
    for rows, paint, n in ((((-11.4, 1), (-9.6, 2.2), (-8.4, 5.4), (-6.8, 7)), lambda s: 'bcde'[step(s.light, -.2, .2, .6)], 6), (((-6.8, 5.4), (0, 6), (6.4, 5.4)), glass, 6), (((6.2, 6.8), (8.2, 6.8), (10, 4.2)), lambda s: 'bcde'[step(s.light, -.2, .2, .6)], 6)):
        seen = loft(e, f, turned(*rows, n=n), snap)
        e.lay('lamp', seen, {q: paint(s) for q, s in seen.items()})
    return cut(cv, list(e.parts(['lamp']).values()), w, h, least=())


# ---- what it leaves: black suns that go down on the floor
HALF = 56, 44, 28, 34


def halfsun(i):
    w, h, cx, gy = HALF
    put = Sheet(w, h)
    up = (.35, 1.15, 1, 1.06, .97, 1.04, .7, .3)[i]
    big = 10.5
    cy = gy - big * (2 * up - 1) * .62 + 2          # (it stands in the floor up to its middle, and sinks)
    corona(put, cx, cy, big, i, k=(.3, .5, .4, .44, .38, .42, .3, .2)[i], bare=9, seed=8, spin=9 * (i % 4) - 14)
    disc(put, cx, cy, big, 1.5)
    for x in range(w):                              # the floor hides what is under it, and is lit along the line
        line = gy + round(1.6 * math.cos((x + .5 - cx) / 9))
        for y in range(line, h):
            put.px[x, y] = (0, 0, 0, 0)
    half = math.sqrt(max(0, big * big - (gy - cy) ** 2)) if abs(gy - cy) < big else 0
    for x in range(round(cx - half - 7), round(cx + half + 7)):
        if put.on(x, gy + round(1.6 * math.cos((x + .5 - cx) / 9)) - 1) or b4(x, i) < .5:
            put(x, gy + round(1.6 * math.cos((x + .5 - cx) / 9)), 'K' if abs(x + .5 - cx) < half else 'q')
    return put.im


# ---- what a stroke throws
def moon(k, ways, i, bow, half, thick, high, size, tones, streams):
    """A crescent that runs over the ground on its edge: the black stands up from the floor, its upper edge burns, and what streams from it is left behind."""
    w, h, cx, cy = size
    a = TAU * k / ways
    c, s = math.cos(a), math.sin(a)
    core, hot, warm, cool, faint = tones
    there = {}

    def put(f, q, z, ch):
        X, Y = f * c - q * s, (f * s + q * c) * FLAT
        x, y = math.floor(cx + X), math.floor(cy + Y - z)
        if (x, y) not in there or there[x, y][0] <= Y + z * .02:
            there[x, y] = Y + z * .02, ch
    rnd = random.Random(7 * i + 3)
    for n in range(streams):                        # what streams back from it
        q = half * (-1 + 2 * (n + .5) / streams) + rnd.uniform(-1.5, 1.5)
        k_ = 1 - (q / half) ** 2
        front = -(bow - math.sqrt(max(0, bow * bow - q * q)))
        long = (8 + 17 * k_) * rnd.uniform(.55, 1.15)
        for m in range(int(long * 2)):
            t = m / (long * 2)
            wide = 1.7 * (1 - t)
            for j in (-wide, 0, wide):
                put(front - thick * k_ ** .6 - t * long, q * (1 - .12 * t) + j, 1.5 * (1 - t), cool if t < .5 else faint)
    m = -half
    while m <= half:
        k_ = max(0, 1 - (m / half) ** 2)
        front = -(bow - math.sqrt(max(0, bow * bow - m * m)))
        deep, tall = thick * k_ ** .6 + .6, high * k_ ** .7
        d = deep
        while d >= 0:
            top = tall * (1 - d / deep) ** .7
            z = 0.0
            while z <= top:
                put(front - d, m, z, hot if z > top - 1.2 and d < deep * .34 else warm if z > top - 2.2 and d < deep * .42 or d > deep - 1 else core)
                z += .5
            d -= .45
        put(front + .8, m, 0, warm)
        m += .4
    im = Sheet(w, h)
    for (x, y), (_, ch) in there.items():
        im(x, y, ch)
    return im.im


CRESCENT = 132, 100, 66, 54


def crescent(k, i):
    return moon(k, 32, i, 50, 40, (14, 15.5, 14.6)[i], (13, 14, 13.4)[i], CRESCENT, ('n', '%', 'K', 'C', 'q'), 17)


ARC = 76, 60, 38, 32


def arc(k, i):
    return moon(k, 16, i, 26, 20, 7, 7, ARC, ((255, 200, 98), (255, 252, 232), (255, 232, 160), (226, 142, 66), (170, 88, 58)), 9)


# ---- small ones, that hang in the air
SMALL = 40, 40, 20, 20


def eclipse(row, i):
    w, h, cx, cy = SMALL
    put = Sheet(w, h)
    if row == 0:
        big = (2, 4, 7.4, 6.4)[i]
        corona(put, cx, cy, big, i, k=(.1, .2, .34, .26)[i], bare=8, seed=5, spin=30 * i)
        disc(put, cx, cy, big, 1.5)
    elif row == 1:
        corona(put, cx, cy, 6, i, k=(.22, .26, .23, .27)[i], bare=8, seed=5, spin=22 * i + 10)
        disc(put, cx, cy, 6, 1.5)
    else:                                           # its edge flies apart
        r = (8, 11.5, 14.5, 17, 18.5)[i]
        rnd = random.Random(4)
        for y in range(h):
            for x in range(w):
                d = math.hypot(x + .5 - cx, y + .5 - cy)
                if i < 2 and d < r - 2:
                    put(x, y, '%' if d < (6, 0)[i] else 'n' if d > r - 4.4 else (0, 0, 0)) if i == 0 or d > r - 5 else None
                if r - (2.6, 2.4, 2, 1.4, 1)[i] < d < r and (i < 2 or int(math.degrees(math.atan2(y + .5 - cy, x + .5 - cx)) // 15) % (2 if i < 4 else 4) == 0):
                    put(x, y, ('%', '%', 'K', 'C', 'q')[i])
        for n in range(9):
            a, v = TAU * (n + rnd.random() * .6) / 9, rnd.uniform(2.6, 4.2)
            x, y = cx + (5 + v * i) * math.cos(a), cy + (5 + v * i) * math.sin(a) * .8
            if i < 4 or n % 2:
                for p, q in ((0, 0), (1, 0), (0, 1), (1, 1)) if i < 3 else ((0, 0),):
                    put(round(x) + p, round(y) + q, 'n' if n % 2 and i < 3 else ('%', 't', 'K', 'C', 'q')[i])
    return put.im


# ---- the great one, when he has pulled it down
GREAT = 212, 188, 106, 134                          # the cell, and the place on the floor under it
BIG = 46


def blacksun(row, i):
    w, h, cx, gy = GREAT
    put = Sheet(w, h)
    if row in (0, 3):
        big = BIG if row == 0 else (22, 30, 38, 44)[i]
        cy = gy - BIG + 2
        corona(put, cx, cy, big, i, k=.72 if row == 0 else (.8, .84, .8, .76)[i], bare=9, seed=11, spin=7 * (i % 2))
        disc(put, cx, cy, big, 2.2)
        if big > 36:                                # it is a ball: a little of the light it has swallowed lies along its lower edge, inside
            for y in range(cy - big, cy + big):
                for x in range(cx - big, cx + big):
                    r, d = math.hypot(x + .5 - cx, y + .5 - cy), math.hypot(x + .5 - cx + 7, y + .5 - cy + 10)
                    if r < big - 3 and d > big - 6 + 5 * b4(x, y):
                        put(x, y, 'P' if d < big + 1 else 'p')
    elif row == 1:                                  # it comes down on the floor, and is pressed flat by its own weight; what streams from it is pressed out to its sides
        rx, ry = ((55, 34), (52, 38), (47, 45))[i]
        cy = gy - ry + 4
        low = (56, 58, 60)[i]
        corona(put, cx, gy - 1, low, i, k=(.72, .8, .56)[i], bare=10, seed=11, flat=.5)
        for y in range(gy - 32, gy + 32):           # it lies on it, and the floor under it is as black
            for x in range(cx - low, cx + low):
                if math.hypot(x + .5 - cx, (y + .5 - gy + 1) / .5) < low:
                    put(x, y, 'n')
        corona(put, cx, cy, rx - 6, i, k=.4, bare=8, seed=12, flat=ry / rx)
        for y in range(cy - ry - 1, cy + ry + 1):
            for x in range(cx - rx - 1, cx + rx + 1):
                r = math.hypot((x + .5 - cx) / rx, (y + .5 - cy) / ry)
                if r < 1:
                    m = (1 - r) * (rx + ry) / 2
                    put(x, y, '%' if m < 1.3 else 'K' if m < 2.4 else 'n')
    else:                                           # and it breaks into pieces, with the day in it
        cy = gy - BIG + 6
        if i < 4:
            rays(put, cx, cy, (40, 30, 15, 4)[i], i, (.72, .9, .8, .56)[i])
        pieces = {}
        for y in range(cy - BIG, cy + BIG + 1):
            for x in range(cx - BIG, cx + BIG + 1):
                if math.hypot(x + .5 - cx, y + .5 - cy) < BIG:
                    piece, gap = splits(x + 300, y + 300, 24, 24, 6)
                    pieces.setdefault(piece, []).append((x, y, gap))
        for piece, all_ in sorted(pieces.items()):
            mx, my = sum(q[0] for q in all_) / len(all_) + .5 - cx, sum(q[1] for q in all_) / len(all_) + .5 - cy
            k, wide = mess(*piece, 5), max(math.hypot(q[0] + .5 - cx - mx, q[1] + .5 - cy - my) for q in all_)
            t = max(0, i - .3 * k)
            dx, dy = mx * .34 * t, my * .30 * t - (5 + 5 * k) * t + 1.9 * t * t
            keep = 1 - max(0, t - 1.2) / 4.4
            for x, y, gap in all_:
                if gap < (1.6, 2.2, 2.4, 2.4, 2.4, 2.4)[i] or keep <= 0:
                    continue
                u, v = x + .5 - cx - mx, y + .5 - cy - my
                if math.hypot(u, v) + 2 * mess(x // 2, y // 2) > wide * keep:
                    continue
                X, Y = round(x + dx), round(min(y + dy, gy + 26 - (y % 5)))
                put(X, Y, '%' if gap < 3.2 and i < 3 else 'K' if gap < 4.2 and i < 5 else 'n')
    return put.im


# ---- his fist: ice runs out from it over the floor
FROSTY = 188, 128, 94, 72
COLD = 78.0


@functools.lru_cache(None)
def ferns():
    """[(x, y over the ground, how far out, how thick)]: nineteen branches, and out of each of them others, as frost grows on a window."""
    rnd, pts = random.Random(78), []

    def grow(x, y, way, long, deep, gone):
        n = int(long / .6)
        for m in range(n):
            pts.append((x, y, gone + m * .6, deep))
            if deep < 2 and m % (9 if deep == 0 else 6) == 5 and m < n - 5:
                for side in (-1, 1):
                    grow(x, y, way + side * 58, (long - m * .6) * (.44 if deep == 0 else .40), deep + 1, gone + m * .6)
            x += .6 * math.cos(math.radians(way))
            y += .6 * math.sin(math.radians(way))
            if math.hypot(x, y) > COLD:
                return
            way += rnd.uniform(-2, 2)
    for k in range(19):
        a = 360 * k / 19 + rnd.uniform(-4, 4)
        grow(7 * math.cos(math.radians(a)), 7 * math.sin(math.radians(a)), a, rnd.uniform(64, 71) if k % 2 else rnd.uniform(56, 66), 0, 7)
    return pts


def frost(i):
    w, h, cx, cy = FROSTY
    put = Sheet(w, h)
    front, thaw = (34, 64, 84, 84, 84, 84, 84)[i], noise(44, 5)
    for y in range(h):                              # the cold itself, a breath of it on the stones
        for x in range(w):
            r = math.hypot(x + .5 - cx, (y + .5 - cy) / FLAT)
            m = (.9, .8, .72, .6, .4, .2, 0)[i] * (1.12 - r / min(front, COLD + 2)) + (.5 if i < 4 and abs(r - min(front, COLD)) < 2.6 else 0)
            if r < min(front, COLD + 1) and m > b4(x, y) * .8:
                put(x, y, 'O' if m < .4 or i > 2 else 'h')
    for n, (u, v, gone, deep) in enumerate(ferns()):
        if gone > front or i > 3 and thaw(u + 300, v + 300) < (.38, .55, .7)[i - 4]:
            continue
        x, y = math.floor(cx + u), math.floor(cy + v * FLAT)
        hot = front - gone < 14 and i < 3
        put(x, y, 'k' if hot or deep == 0 and i < 4 else 'j' if deep == 0 or deep == 1 and i < 4 else 'i' if i < 5 else 'h')
        if deep == 0 and gone < 34:
            put(x, y + 1, 'i' if i < 4 else 'h')
    cv = Canvas(w, h, cx, cy)                       # and where it struck ice stands up, leaning away from it
    parts = []
    tall = (.62, 1.14, 1, 1, .9, .6, 0)[i]
    for a, r, high, wide in sorted(((20 + 40 * k + (k * 37) % 17, 15 + (k * 7) % 9, (23, 15, 27, 18, 21, 14, 25, 17, 20)[k], (4.6, 3.4, 5, 3.8, 4.4)[k % 5]) for k in range(9)), key=lambda q: math.sin(math.radians(q[0])) * q[1]) if tall else ():
        x0, z0 = r * math.cos(math.radians(a)), -r * math.sin(math.radians(a)) * FLAT
        lean = .42 * math.cos(math.radians(a)) * high * tall
        p = Part(cv, 'ice')
        top = high * tall
        p.fill([(x0 - wide, z0), (x0 - wide * .7 + lean * .6, z0 + top * .66), (x0 + lean, z0 + top), (x0 + wide * .7 + lean * .6, z0 + top * .6), (x0 + wide, z0), (x0, z0 - 2)], 'i')
        p.tone([(x0 - wide - 1, z0 - 1), (x0 - wide * .8 + lean * .6, z0 + top * .66), (x0 + lean, z0 + top + 1), (x0 + lean * .5, z0 + top * .5), (x0 - wide * .1, z0 - 2)], 'k' if i < 5 else 'j')
        p.tone([(x0 + wide * .35, z0 - 3), (x0 + lean * .62 + wide * .3, z0 + top * .55), (x0 + lean, z0 + top), (x0 + wide + lean, z0 + top * .6), (x0 + wide + 1, z0 - 1)], 'h')
        parts.append(p)
    if parts:
        put.im.alpha_composite(flat(compose(parts, DARK, least=()), PAL))
    return put.im


# ---- an eclipse that lies on the floor
BLASTS = {0: (100, (264, 168, 132, 84)), 1: (62, (172, 112, 86, 56)), 2: (84, (224, 142, 112, 71))}


def blast(row, i):
    """Out it goes: black, its edge white-hot, and what streams from it runs on over the stones; then it breaks up from the middle."""
    far, (w, h, cx, cy) = BLASTS[row]
    put = Sheet(w, h)
    K = far / 100
    r1 = (.46, .82, 1, 1.02, 1.03, 1.04, 1.05)[i] * far
    r0 = (0, 0, .30, .60, .80, .92, 1)[i] * far
    if i < 6:
        corona(put, cx, cy, r1 - 2, i, k=(.5, .5, .46, .36, .24, .12)[i] * (.6 + .4 * K), flat=FLAT, bare=16, seed=15 + row, spin=11, heat=(1.1, 1.1, 1, .84, .66, .5)[i])
    rag, hair = noise(27 + row, 7), noise(29 + row, 3)
    for y in range(h):
        for x in range(w):
            u, v = x + .5 - cx, (y + .5 - cy) / FLAT
            r = math.hypot(u, v)
            inner = r0 + (16 * (rag(u + 300, v + 300) - .5) + 6 * (hair(u + 300, v + 300) - .5)) * (i > 1) * K
            if not inner < r < r1:
                continue
            if i > 3 and rag(u * 1.4 + 500, v * 1.4 + 90 * i) < (.36, .52, .64)[i - 4]:
                continue
            m = r1 - r
            if m < (3.4, 3.4, 2.6, 2, 1.2, 0, 0)[i]:
                put(x, y, '%' if i < 4 else 'K')
            elif m < (6, 6, 5, 4, 2.4, 1, 0)[i]:
                put(x, y, 'K' if i < 4 else 'C')
            elif i == 0 and r < .22 * far:
                put(x, y, '%')
            elif r - inner < 1.5 and i > 1:
                put(x, y, 'C' if i < 4 else 'q')
            else:
                put(x, y, 'n' if i < 5 else 'p')
    return put.im


# ---- the floor, where something comes down on it
STONES = 256, 176, 128, 112
BREAKS = 92


def quake(i):
    """Flagstone by flagstone it leaps, those further out later; under them it is as black as his sun, and white-hot at the edge. Then they lie there again, a little askew."""
    w, h, cx, cy = STONES
    put, cells, size = Sheet(w, h), {}, 27
    for y in range(cy - round(BREAKS * FLAT) - 12, cy + round(BREAKS * FLAT) + 13):
        for x in range(cx - BREAKS - 12, cx + BREAKS + 12):
            u, v = x + .5 - cx, (y + .5 - cy) / FLAT                                             # they are laid cornerwise, as the whole floor is
            piece, gap = splits((u + v) * .7071 + 400, (v - u) * .7071 + 400, size, size, 11)
            cells.setdefault(piece, []).append((x, y, gap))
    slabs, open_ = [], set()
    for piece, all_ in cells.items():
        mx, my = sum(q[0] for q in all_) / len(all_) + .5 - cx, (sum(q[1] for q in all_) / len(all_) + .5 - cy) / FLAT
        r = math.hypot(mx, my) / BREAKS
        if r > .92:
            continue
        t = i + .75 - 2.2 * r                           # (its own time)
        up = 22 * (.7 + .7 * mess(*piece, 31)) * math.sin(math.pi * max(0, min(1, t / 4.7))) * (.26 + .8 * math.sin(math.pi * .85 * r))
        if t > 0:
            slabs.append((my, mx, piece, all_, up))
        if up > 1:
            open_ |= {(x, y) for x, y, _ in all_}
    for x, y in open_:
        put(x, y, 'n')
    rim = {(x, y) for x, y in open_ if any((x + a, y + b) not in open_ for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
    for x, y in rim:
        put(x, y, '%' if i < 3 else 'K' if i < 4 else 'C' if i < 5 else 'q')
    if i < 4:                                           # and light comes up through all the cracks
        for x, y in open_ - rim:
            if any((x + a, y + b) in rim for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                put(x, y, 'K' if i < 3 else 'C')
    for my, mx, piece, all_, up in sorted(slabs, key=lambda q: q[0]):
        if up <= 1:                                     # it lies there again
            for x, y, gap in all_:
                if gap < (1.6 if i < 7 else 1):
                    put(x, y, 'n' if i < 7 else 'a')
                elif gap < 2.8 and mess(x // 5, y // 3, 2) < .6:
                    put(x, y, 'd' if x + y < cx + mx + cy + my * FLAT else 'b')
            continue
        d, lean = math.hypot(mx, my) or 1, up * .9 / size
        own, top = {(x, y) for x, y, gap in all_ if gap > 1.4}, set()

        def lifted(x, y):                               # (its inner edge goes up first)
            return y - near(up - lean * ((x - cx - mx) * mx + ((y - cy) / FLAT - my) * my) / d)
        for x, y in own:
            to = lifted(x, y)
            top |= {(x, q) for q in range(to, max(to + 1, lifted(x, y + 1) if (x, y + 1) in own else 0))}
        rows = {}
        for x, y in top:
            rows.setdefault(x, []).append(y)
        for x, ys in rows.items():                      # how thick it is, and lit from under it
            for q in range(1, 6):
                put(x, max(ys) + q, 'o' if q == 5 else ('K' if i < 3 else 'C') if q == 4 and up > 5 and i < 5 else 'a')
        face = 'c' if mx * .6 + my * .8 > 0 else 'b'    # (tipped towards the light, or away from it)
        if mess(*piece, 3) > .74:                       # (some of them are paler, as in the floor)
            face = {'c': 'd', 'b': 'c'}[face]
        edge_on = sum(max(ys) - min(ys) + 1 for ys in rows.values()) < 3.4 * len(rows)
        for x, ys in rows.items():
            for y in range(min(ys), max(ys) + 1):
                put(x, y, 'e' if y == min(ys) or (x - 1) not in rows and not edge_on else 'a' if edge_on or y == max(ys) or (x + 1) not in rows else face)
    rnd = random.Random(9)
    for n in range(34):                                 # crumbs of it
        a, v, high = TAU * (n + rnd.random() * .7) / 34, rnd.uniform(.08, .2) * BREAKS, rnd.uniform(6, 11) * 1.05
        t, b = i + .5, rnd.choice((1, 2, 2, 3))
        x, y, z = v * t * math.cos(a), v * t * math.sin(a), high * t - 1.5 * t * t
        if z < 0 or math.hypot(x, y) > BREAKS * 1.1:
            continue
        for q in range(b):
            for p_ in range(b):
                put(near(cx + x) + p_, near(cy + FLAT * y - z) + q, ('%' if p_ + q == 0 else 'K' if p_ + q < b else 'C') if n % 2 else ('e' if q == 0 else 'c'))
    return put.im


# ---- the end, and one sees it from the front alone
LAST = 168, 128, 84, 108


def end(row, i):
    P = importlib.import_module('handdrawn.aldric.poses')                                        # (the package has a function of that name)
    w, h, cx, gy = LAST
    calm = dict(P.KNEE, old=True, loose=.4, wind=.08, at=(-3, 0, -19))
    beat = (0, 1, 1, 0)
    if row == 0:
        d = dict(P.kneel(i), old=True, loose=.5, wind=.12, gold=i in (2, 3))
    elif row == 1:                                  # it is only his breath that one sees
        d = dict(calm, lean=(30, 28, 27, 29)[i], nod=(20, 17, 16, 19)[i], lift=beat[i], flow=i / 4, gold=i in (1, 2), face='tired' if i else 'shut')
    elif row == 2:                                  # he lets go of the sword, looks up, and holds out his hand
        d = dict(calm, lean=(26, 22, 18, 15, 13, 13)[i], nod=(14, 8, 2, -3, -6, -6)[i], flow=i / 6, gold=i % 2 == 0 or i > 3, face=('tired', 'tired', 'look', 'look', 'gentle', 'gentle')[i],
                 lh=((17, 6, 46), (18, -6, 45), (18, -17, 42), (16, -26, 39), (14, -32, 37), (14, -32, 36.4))[i])
    else:
        d = dict(calm, lean=13, nod=-6 + (0, 1, 1, 0)[i % 4], lift=beat[i % 4], flow=(i % 4) / 4, gold=True, face='gentle', lh=(14, -32, 37))
    cv = Canvas(w + 2 * RIM, h + 2 * RIM, cx + RIM, gy + RIM)
    im = cut(cv, [p for p in draw('down', Pose(**d), cv) if p], w, h)
    if row == 4:                                    # from his feet up he is light, and it goes
        px, front = im.load(), 8 + 92 * (i + 1) / 10
        for y in range(h):
            for x in range(w):
                if px[x, y][3]:
                    up = gy - y + 5 * math.sin(x * .7 + i) + 9 * (mess(x // 2, y // 2, 3) - .5)
                    if up < front - 16:
                        px[x, y] = (0, 0, 0, 0)
                    elif up < front:
                        px[x, y] = (*(255, 252, 232), 255) if up > front - 6 else (*(255, 232, 160), 255) if up > front - 11 else (*(255, 200, 98), 255) if mess(x, y, i) > .5 else (0, 0, 0, 0)
    return im


SHEETS = {'ground': (4, 2, place.ground), 'sun': (5, 8, lambda r, i: breaks(i) if r == 4 else sun(r, i) if i < 4 else None), 'throne': (4, 8, lambda r, i: seat(r, i) if i < (8, 4, 6, 2)[r] else None), 'thrown': (1, 8, lambda r, i: thrown(i)),
          'shard': (4, 8, shard), 'sword': (1, 8, lambda r, i: sword(i)), 'lantern': (2, 16, lantern), 'halfsun': (1, 8, lambda r, i: halfsun(i)), 'crescent': (32, 3, crescent), 'arc': (16, 2, arc),
          'eclipse': (3, 5, lambda r, i: eclipse(r, i) if i < (4, 4, 5)[r] else None), 'blacksun': (4, 6, lambda r, i: blacksun(r, i) if i < (4, 3, 6, 4)[r] else None), 'frost': (1, 7, lambda r, i: frost(i)), 'blast': (3, 7, blast), 'quake': (1, 8, lambda r, i: quake(i)),
          'end': (5, 10, lambda r, i: end(r, i) if i < (6, 4, 6, 4, 10)[r] else None)}


def drawn(job):
    name, row, i = job
    return SHEETS[name][2](row, i)


def build(names):
    with ProcessPoolExecutor() as ex:
        done = {n: [[ex.submit(drawn, (n, r, i)) for i in range(SHEETS[n][1])] for r in range(SHEETS[n][0])] for n in names}
        for n in names:
            rows = [[f.result() for f in row] for row in done[n]]
            w, h = max(im.width for row in rows for im in row if im), max(im.height for row in rows for im in row if im)
            sheet = Image.new('RGBA', (w * SHEETS[n][1], h * SHEETS[n][0]))
            for r, row in enumerate(rows):
                for i, im in enumerate(row):
                    if im:
                        sheet.paste(im, (i * w, r * h))
            path = out('sprites', 'enemies', f'hollow-keeper-{n}.png')
            sheet.save(path)
            print('wrote', os.path.relpath(path), sheet.size, 'cells', (w, h))


if __name__ == '__main__':
    build([a for a in sys.argv[1:] if a in SHEETS] or list(SHEETS))
