"""What the fight with the Gloom Colossus is played with, for the game (game/scripts/actors/gloom_colossus.gd, crowd.gd) and the preview page (page/js/combat-colossus.js). From art/src:

    python3 -m handdrawn.colossus.things [sheet ...]      writes art/sprites/enemies/colossus-<sheet>.png

    field     the Eclipse Fields, 800 x 400 (lib/wide.py): in the dark | in the light of the motes; the wind goes over them in 6 (fields.py)
    small     one of the thousand, a row for each way it faces (from the right, clockwise), three hoods one below the other: 2 it stands, 4 it runs, 2 it is dazed, 4 it tumbles, 2 it holds something up, 1 it covers its
              head, 3 it turns to light
    sun       the black sun: 6 it hangs, 4 it lies in the wheat, 3 it is struck
    hand      its hand on the ground, a row for each way it points, first its right one, then its left one: 1 it comes, 1 it is down, 1 it lies there
    mark      where that will be: 4 it fills, 1 it is there
    thud      6 its foot or its hand comes down, and the wheat lies down all round, 46 px far; and all of it comes down, 74 px far (THUDS)
    plop      5 one of them comes down, 24 px far
    print     and what is left of the wheat, a circle pressed into it: 3 it stands up again; in the dark, in the light
    sheaf     sheaves that stand because they lean on one another: 2 the wind; in the dark, in the light
    tuft      wheat before somebody's feet: 3 the wind; in the dark, in the light
    free      6 a light gets out
    mote      4 and hangs over the field
    bubble    4 what it says
    glow      4 a lantern, seen through them
    count     how many are still in it: 10 figures and a hood
    army      4 on the horizon, as wide as the picture, one below the other
"""
import math
import os
import random
import sys
from concurrent.futures import ProcessPoolExecutor

from PIL import Image

from builders.common import out
from lib.pen import flat, compose
from lib.wide import WIDE, X0, into_night

from . import drawing as D
from . import fields
from .fields import GOLD, INKS, NIGHT, TUFTS
from .palette import HOODS, PAL
from .skeleton import SUN, Pose
from .small import ACTS, HEADS, TRUNKS, WAYS, inked, one
from .views import VIEWS

TAU = math.tau
FLAT = .62                                          # the ground lies so flat (Lesson.FLAT)
RED, WHITE = (224, 80, 58), (255, 246, 220)         # a telegraph (Boss.Marker)
mess = D.mess


def paint(size, px, foot=(0, 0), pal=PAL):
    """A picture out of {(across, up from the foot): letter or colour}."""
    im = Image.new('RGBA', size)
    put = im.load()
    for (x, y), ch in px.items():
        q = foot[0] + x, foot[1] - y
        if not (0 <= q[0] < size[0] and 0 <= q[1] < size[1]):
            raise SystemExit(f'it is cut off: {q} in {size}')
        put[q] = (*(pal[ch] if isinstance(ch, str) else ch), 255)
    return im


# ---- one of them
def small(row, i):
    """18 x 18, its foot at (9, 16)."""
    act, k = next((a, i - at) for a, at in COLUMNS.items() if at <= i < at + ACTS[a])
    return paint((18, 18), inked(one(WAYS[row % 8], act, k), HOODS[row // 8], 2, act == 'light'), (9, 15))


COLUMNS = {a: sum(list(ACTS.values())[:n]) for n, a in enumerate(ACTS)}


# ---- the black sun
class Alone(Pose):
    """Only what the sun of a pose asks for."""

    def __init__(self, high, **kw):
        super().__init__(**kw)
        self.high = high

    def sun(self):
        return 0, 0, self.high


def black_sun(i):
    """72 x 64, the ground under it at (36, 46): it hangs with its middle 14 over that; it lies with it 9 over that."""
    lies = 6 <= i < 10
    if i < 6:
        pose = Alone(14, flow=i / 6)
    elif lies:
        pose = Alone(9, flow=(i - 6) / 4, bead=(.8, 1, 1.2, 1)[i - 6], glow=(.8, .9, 1, .9)[i - 6])
    else:
        pose = Alone(9, flow=.3 * (i - 9), bead=(3, 2.2, 1.4)[i - 10], glow=(2.0, 1.6, 1.2)[i - 10])
    cv = D.canvas()
    e = D.Eye(cv, VIEWS['down'], pose)
    D.sun(e, pose)
    px = {q: v[1] for q, v in e.at.items() if q[1] >= -9}
    if i >= 6:                                      # it has sunk into the wheat, and the blades before it are lit from behind
        for n in range(9):
            x = -17 + n * 4 + int(3 * mess(n, 5))
            tall = 7 - abs(x) // 5 + int(3 * mess(n, 8))
            foot = -8 + int(3 * mess(n, 2))
            for k in range(tall):
                px[x + (k > 3) * (1 if mess(n, 4) > .5 else -1), foot + k] = NIGHT['wheat'][min(4, k // 2 + 1)] if k < tall - 1 else (196, 190, 206)
            px[x + 1, foot] = px[x, foot] = NIGHT['wheat'][0]
        px = {q: ch for q, ch in px.items() if q[1] > -6 or not isinstance(ch, str)}
    return paint((72, 64), px, (36, 46))


# ---- its hand on the ground
PALM = 29.0
FINGERS = [(-50, 88), (-17, 104), (17, 104), (50, 88)]                                          # (how far to the side of where it points, how long from the middle of the palm)
THUMB = 100, 62                                     # and that is on its left if it is its right hand
THICK = 9.0                                         # half as wide as a finger: two of them side by side


def reaches(way, hand):
    """[(degrees, how long)]: its fingers, over the ground. way: 0 to the right, clockwise in eighths; hand: 0 its right one, 1 its left."""
    return [(way * 45 + a, long) for a, long in FINGERS] + [(way * 45 + THUMB[0] * (-1 if hand == 0 else 1), THUMB[1])]


def holds(x, y, way, hand, more=0.0):
    """How far inside of it that place on the ground is (below 0: outside)."""
    best = PALM - math.hypot(x, y)
    for a, long in reaches(way, hand):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        along, across = x * c + y * s, abs(-x * s + y * c)
        d = across if 0 <= along <= long - THICK else math.hypot(across, along - (long - THICK)) if along > 0 else 99
        best = max(best, THICK - d)
    return best + more


def hand(row, i):
    """240 x 156, the middle of its palm at (120, 86)."""
    way, which = row % 8, row // 8
    who = []
    for k, (r, n) in enumerate(((4, 3), (13, 9), (22, 15))):
        for j in range(n):
            a = TAU * (j + .5 * k) / n
            who.append((r * math.cos(a), r * math.sin(a), 6 - k, 60 + 20 * k + j))
    for f, (a, long) in enumerate(reaches(way, which)):
        a = math.radians(a)
        reach = long * (.9 if i == 0 else 1)
        n = round((reach - 28) / 6.4) + 1
        for j in range(n):
            u = j / (n - 1)
            r = 26 + (reach - 5 - 26) * u
            z = 4 + (8 * math.sin(math.pi * u) if i == 0 else 3 * math.sin(math.pi * u) if i == 1 else 4 * math.sin(math.pi * u))
            for side in (-1, 1) if j < n - 1 else (0,):                                         # two abreast, and one goes ahead
                q = r + 1.6 * side
                who.append((q * math.cos(a) - 4.3 * side * math.sin(a), q * math.sin(a) + 4.3 * side * math.cos(a), z, 100 * f + 10 * j + side))
    px = {}
    if i:                                           # what is dark between them
        for x in range(-114, 115):
            for y in range(-76, 77):
                if holds(x, y / FLAT, way, which) > 2:
                    px[x, 3 - y] = 'a'
    for x, y, z, seed in sorted(who, key=lambda q: (q[1], q[0])):
        seed += 1000 * row
        look = mess(seed, 1) > (.8 if i < 2 else .7)
        head = WAYS[[2, 1, 3][int(mess(seed, 6) * 3)]] if look else WAYS[[6, 5, 7][int(mess(seed, 6) * 3)]]
        level = 1 + (mess(seed, 9) > .35) + ((-.56 * x - .8 * y) > 20) - ((-.56 * x - .8 * y) < -44)
        hood = HOODS[(0, 0, 1, 2)[int(mess(seed, 7) * 4)]]
        x0, y0 = round(x), round(-y * FLAT + z)
        for j, r in enumerate(HEADS[head] + TRUNKS['up'][:3]):
            for k, ch in enumerate(r):
                q = x0 - 4 + k, y0 + 5 - j
                if ch == '.':
                    continue
                if ch == '#':
                    if q in px:
                        px[q] = 'o' if level < 1 else hood[0]
                    continue
                px[q] = hood[max(0, min(5, int(ch) - 2 + level))] if ch in '1234' else ('x' if level > 1 else 'w') if ch == 'x' else 'u' if ch == 'v' and i == 1 else ch
    edge = {(x + a, y + b) for x, y in px for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))} - set(px)
    px.update({q: 'o' for q in edge})
    return paint((240, 156), px, (120, 86))


def mark(row, i):
    way, which = row % 8, row // 8
    im = Image.new('RGBA', (240, 156))
    put = im.load()
    for X in range(240):
        for Y in range(156):
            x, y = X - 119.5, (Y - 85.5) / FLAT
            d = holds(x, y, way, which)
            if d < 0:
                continue
            line = min(holds(x + a, y + b / FLAT, way, which) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))) < 0
            full = math.hypot(x, y) < 108 * (i + 1) / 4 and (X + Y) % 2 == 0
            if line or full:
                put[X, Y] = (*(RED if i < 4 else WHITE), 255)
    return im


# ---- the wheat
def straws(rnd, n, r0, r1, high, k):
    """Bits of straw that fly up and out, so far (0 to 1)."""
    px = {}
    for j in range(n):
        a, r = TAU * (j + .7 * rnd.random()) / n, r0 + (r1 - r0) * (.5 + .5 * rnd.random()) * k
        z = high * (.5 + rnd.random()) * 4 * k * (1 - k)
        x, y = r * math.cos(a), -r * math.sin(a) * FLAT + z
        turn = a + 3 * k + rnd.random() * 6
        tone = [(76, 94, 100), (104, 116, 116), (140, 142, 134)][j % 3]
        for d in range(3 if j % 2 else 2):
            px[round(x + d * math.cos(turn)), round(y + d * math.sin(turn))] = tone
    return px


THUDS = 46, 74                                      # px, over the ground: so far the wheat lies down when a foot or a hand of its comes down; and when all of it does
DUST = [(58, 62, 86), (84, 88, 114), (120, 122, 146)]
BOWED = [(43, 56, 68), (62, 80, 90), (92, 112, 116), (134, 146, 140), (186, 188, 170)]


def lies_down(px, rnd, r, many, long, back=0.0):
    """Blades that bow outwards, their light tips on a ring so far out. back: how far they have stood up again."""
    for j in range(many):
        a = TAU * (j + .7 * rnd.random()) / many
        far, n = r - 5 * rnd.random() * rnd.random() - 1, long + rnd.randrange(3)
        for d in range(n):
            u = d / (n - 1)
            q = far - n + 1 + d * (1 - .5 * back)
            px[round(q * math.cos(a)), round(-q * math.sin(a) * FLAT + back * 5 * u + (1 - back) * 2.4 * math.sin(math.pi * u))] = BOWED[min(4, int(u * 5))]


def rolls(px, rnd, r, many, big, torn, k):
    """Dust that rolls away over the ground, and tears."""
    for j in range(many):
        a = TAU * (j + .6 * rnd.random()) / many
        q, size = r * (.88 + .12 * rnd.random()), big * (.6 + .6 * rnd.random())
        x0, y0 = q * math.cos(a), -q * math.sin(a) * FLAT + 1 + 4 * k
        if rnd.random() < torn:
            continue
        for x in range(math.floor(x0 - size), math.ceil(x0 + size) + 1):
            for y in range(math.floor(y0 - size), math.ceil(y0 + size) + 1):
                d = math.hypot((x - x0) * (.8 - .1 * (k > .6)), (y - y0) * (1.25 + .3 * (k > .6))) + .9 * mess(x + 160, y + 160, j)
                if d <= size:
                    light = (-(x - x0) + (y - y0)) / size
                    px[x, y] = DUST[2 if light > .75 else 1 if light > -.35 else 0]


def thud(row, i):
    """176 x 124, the foot at (88, 70)."""
    px, far, k = {}, THUDS[row], (.3, .6, .84, 1, 1, 1)[i]
    r = far * k
    if i > 1:                                       # the ring that is on its way behind it
        lies_down(px, random.Random(31), far * (0, 0, .56, .72, .74, .74)[i], (0, 0, 50, 60, 36, 18)[i] * far // 46, 9, (0, 0, 0, .1, .5, .9)[i])
    rolls(px, random.Random(5), r - 8, 26 * far // 40, (5.4, 7.6, 8.0, 6.6, 4.8, 3.2)[i] * (1 if row == 0 else 1.2), (0, 0, .1, .34, .62, .84)[i], (.2, .4, .6, .75, .9, 1)[i])
    lies_down(px, random.Random(8), r, int((60, 96, 120, 120, 76, 36)[i] * far / 46), (7, 11, 13, 12, 10, 7)[i], (0, 0, 0, .1, .5, .9)[i])
    px.update(straws(random.Random(9), 16 + 12 * row, 8, far, 18 + 8 * row, (.12, .34, .55, .74, .9, 1)[i]))
    return paint((176, 124), px, (88, 70))


def plop(i):
    """64 x 48, whoever comes down there at (32, 30)."""
    px, r = {}, 24 * (.5, .84, 1, 1, 1)[i]
    rolls(px, random.Random(15), r - 5, 17, (4.2, 5.2, 4.8, 3.8, 2.6)[i], (0, .04, .22, .54, .8)[i], (.2, .5, .7, .9, 1)[i])
    lies_down(px, random.Random(18), r, (34, 56, 58, 36, 16)[i], (6, 8, 8, 7, 6)[i], (0, 0, .1, .5, .9)[i])
    px.update(straws(random.Random(19), 9, 4, 22, 12, (.14, .42, .68, .88, 1)[i]))
    return paint((64, 48), px, (32, 30))


def trodden(row, i):
    """104 x 68, its middle at (52, 34): where the giant has stood. It lies there in a circle, all of it one way round."""
    ink = (NIGHT, GOLD)[row]
    rnd = random.Random(12)
    px = {}
    if i == 0:
        for x in range(-46, 47):
            for y in range(-29, 30):
                d = math.hypot(x, y / FLAT) / 45 + .05 * (mess(x // 3 + 50, y // 2 + 50, 3) - .5)
                if d < 1:
                    px[x, y] = ink['soil'][mess(x + 70, y + 70) > .72] if d > .2 else ink['soil'][0]
    many = (230, 120, 56)[i]
    for j in range(many):                           # and all of it leans the same way, further out the longer
        r = 45 * math.sqrt((j + .5 * rnd.random()) / many)
        a = 2.399963 * j
        long = 5 + int(4 * rnd.random())
        if r < 5:
            continue
        for d in range(long):
            b = a + d / max(7, r)
            q = r + .28 * d
            x, y = q * math.cos(b), -q * math.sin(b) * FLAT + (0, 1.6, 3.4)[i] * d / long
            px[round(x), round(y)] = ink['wheat'][min(4, (1 if i else 0) + d * 4 // long)]
    return paint((104, 68), px, (52, 34))


def sheaf(row, i):
    """44 x 48, its foot at (22, 43)."""
    return paint((44, 48), fields.stook(INKS[row], i), (22, 43))


def tuft(row, i):
    """16 x 8, the feet it hides at (8, 7)."""
    im = Image.new('RGBA', (16, 8))
    put = im.load()
    ink = (NIGHT, GOLD)[row]['wheat']
    for x, k, y in ((-1, 0, 6), (9, 1, 6), (4, 2, 7)):
        for j, r in enumerate(TUFTS[i][k]):
            for c, ch in enumerate(r):
                q = x + c, y - 5 + j
                if ch != '.' and 0 <= q[0] < 16 and 0 <= q[1] < 8:
                    put[q] = (*ink[int(ch)], 255)
    return im


# ---- what they turn into
def free(i):
    """32 x 32, the one it was at (16, 26)."""
    px, k = {}, i / 5
    if i < 3:                                       # a flash where it stood
        r = (5, 7, 5)[i]
        for x in range(-r, r + 1):
            for y in range(-r, r + 1):
                d = abs(x) + abs(y) * .8
                if d <= r:
                    px[x, 6 + y] = 'O' if d < r * .55 else 'N' if d < r * .8 else 'M'
    for j in range(8):                              # and what is left of its hood
        a = TAU * j / 8 + .3
        r = 4 + 11 * (1 - (1 - k) ** 2)
        x, y = r * math.cos(a), 6 + r * .8 * math.sin(a)
        for d in range(max(0, 3 - i // 2)):
            px[round(x + d * math.cos(a)), round(y + d * .8 * math.sin(a))] = 'NML'[min(2, d + i // 3)]
        if i in (1, 2, 3) and j % 2:
            px[round(x * .7), round(6 + (y - 6) * .7)] = 'd'
            px[round(x * .7) + 1, round(6 + (y - 6) * .7)] = 'c'
    return paint((32, 32), px, (16, 22))


def mote(i):
    """11 x 11, its middle at (5, 5)."""
    px = {(0, 0): 'O', (1, 0): 'N', (-1, 0): 'N', (0, 1): 'N', (0, -1): 'M'}
    if i in (1, 3):
        px.update({(2, 0): 'M', (-2, 0): 'M', (0, 2): 'M', (0, -2): 'L'})
    if i == 2:
        px.update({(1, 1): 'M', (-1, 1): 'M', (1, -1): 'M', (-1, -1): 'M', (1, 0): 'O', (-1, 0): 'O', (0, 1): 'O', (0, -1): 'O', (2, 0): 'N', (-2, 0): 'N', (0, 2): 'N', (0, -2): 'N', (4, 0): 'M', (-4, 0): 'M', (0, 4): 'M', (0, -4): 'L', (3, 0): 'M', (-3, 0): 'M', (0, 3): 'M',
                   (0, -3): 'M'})
    return paint((11, 11), px, (5, 5))


BUBBLE = [
    ['.........', '..#####..', '.#22222#.', '#2222222#', '.#22222#.', '..##2#...', '...##....'],
    ['..#############..', '.#2222222222222#.', '#222222222222222#', '#222222222222222#', '#222222222222222#', '#222222222222222#', '#222222222222222#', '#122222222222221#', '.#1111111111111#.', '..####22#######..', '.....#2#.........', '.....##..........'],
]


def bubble(i):
    """24 x 20, its tip at (9, 18). There is nothing in it."""
    ink = {'#': (30, 26, 52), '1': (176, 176, 208), '2': (236, 236, 250)}
    px = {}
    table = BUBBLE[0 if i in (0, 3) else 1]
    lift = 1 if i == 2 else 0
    for j, r in enumerate(table):
        for c, ch in enumerate(r):
            if ch != '.':
                px[c - (4 if len(r) < 12 else 6), len(table) - 1 - j + lift] = ink[ch]
    return paint((24, 20), px, (9, 18))


def glow(i):
    """32 x 36, its middle at (16, 18): somebody in there has a light, and it comes out wherever two of them don't stand close."""
    rnd = random.Random(3)
    px, k = {}, (.75, 1, 1.12, .9)[i]
    for j in range(11):
        a = TAU * (j + .5 * rnd.random()) / 11
        r0, r1 = 2 + 2 * rnd.random(), (7 + 7 * rnd.random()) * k
        n = int(r1 - r0)
        for d in range(n):
            r = r0 + d
            x, y = r * math.cos(a) * .8 + (.8 * math.sin(d * 1.7 + j)), r * math.sin(a)
            px[round(x), round(y)] = 'O' if d < n * .3 else 'N' if d < n * .55 else 'M' if d < n * .8 else 'L'
    for x in range(-2, 3):
        for y in range(-3, 4):
            if abs(x) + abs(y) * .7 < 3.2 * k:
                px[x, y] = 'O'
    return paint((32, 36), px, (16, 18))


FIGURES = ['.##. #..# #..# #..# #..# #..# .##.', '.#.. ##.. .#.. .#.. .#.. .#.. ###.', '.##. #..# ...# ..#. .#.. #... ####', '###. ...# ...# .##. ...# ...# ###.', '..#. .##. #.#. #.#. #### ..#. ..#.',
           '#### #... ###. ...# ...# #..# .##.', '.##. #... #... ###. #..# #..# .##.', '#### ...# ..#. ..#. .#.. .#.. .#..', '.##. #..# #..# .##. #..# #..# .##.', '.##. #..# #..# .### ...# ...# .##.']


def count(i):
    """10 x 11: a figure, pale, with its shade; the last is a hood."""
    px = {}
    if i == 10:
        for q, ch in inked(one('d', 'stand', 0), HOODS[0], 2).items():
            if q[1] >= 4:
                px[q[0] + 5, q[1] - 4] = ch
        return paint((10, 11), px, (0, 9))
    for j, r in enumerate(FIGURES[i].split()):
        for c, ch in enumerate(r):
            if ch == '#':
                px[c + 2, 8 - j] = (214, 208, 240) if j < 4 else (168, 158, 212)
    for x, y in list(px):
        for a, b in ((1, 0), (0, -1), (1, -1), (-1, 0), (0, 1)):
            px.setdefault((x + a, y + b), PAL['o'])
    return paint((10, 11), px, (0, 9))


def army(i):
    """800 x 26, as wide as the picture: "a black army as wide as the land". It comes up behind the hills, in 4."""
    rnd = random.Random(23)
    im = Image.new('RGBA', (WIDE, 26))
    put = im.load()
    up = (4, 9, 13, 15)[i]
    ink, rim, tip = (7, 5, 14), (28, 20, 48), (206, 190, 236)

    def dot(x, y, c):
        if 0 <= x < WIDE and 0 <= y < 26:
            put[x, y] = (*c, 255)
    for rank, (gap, high, off) in enumerate(((5, 0, 0), (6, -3, 2))):
        x = off
        while x < WIDE:
            base = 25 - (up - 9) - high - 4 + round(1.5 * math.sin(x * .05))
            lance = 9 + int(5 * rnd.random())
            lean = rnd.choice((0, 0, 1))
            for u in range(lance):                  # a lance, and its point catches what light there is
                dot(x + 2 + (lean if u > lance // 2 else 0), base - u - 1, tip if u == lance - 1 else ink)
            for a in range(-1, 3):                  # a helm and shoulders
                dot(x + a, base, rim if a == -1 else ink)
            for a in range(-2, 4):
                for u in range(1, 26):
                    dot(x + a, base + u, ink)
            if rnd.random() > .9:                   # a banner
                for a in range(6):
                    for u in range(4 - a // 3):
                        dot(x + 3 + a, base - lance + u + (a // 2) % 2, rim if u == 0 else ink)
            x += gap + int(2 * rnd.random())
    return into_night(im, X0, 0)


# ---- the sheets: (rows, columns, how each is drawn)
FLAT_ONES = 'field',
SHEETS = {
    'field': (6, 2, lambda row, i: fields.field(row, (NIGHT, GOLD)[i]).convert('RGBA')),
    'small': (24, sum(ACTS.values()), small),
    'sun': (1, 13, lambda row, i: black_sun(i)),
    'hand': (16, 3, hand),
    'mark': (16, 5, mark),
    'thud': (2, 6, thud),
    'plop': (1, 5, lambda row, i: plop(i)),
    'print': (2, 3, trodden),
    'sheaf': (2, 2, sheaf),
    'tuft': (2, 3, tuft),
    'free': (1, 6, lambda row, i: free(i)),
    'mote': (1, 4, lambda row, i: mote(i)),
    'bubble': (1, 4, lambda row, i: bubble(i)),
    'glow': (1, 4, lambda row, i: glow(i)),
    'count': (1, 11, lambda row, i: count(i)),
    'army': (4, 1, lambda row, i: army(row)),
}


def drawn(job):
    name, row, i = job
    return SHEETS[name][2](row, i)


def build(names):
    jobs = [(name, r, i) for name in names for r in range(SHEETS[name][0]) for i in range(SHEETS[name][1])]
    with ProcessPoolExecutor(8) as at_once:
        made = dict(zip(jobs, at_once.map(drawn, jobs, chunksize=4)))
    for name in names:
        rows, cols, _ = SHEETS[name]
        w, h = made[name, 0, 0].size
        sheet = Image.new('RGBA', (cols * w, rows * h))
        for r in range(rows):
            for i in range(cols):
                sheet.paste(made[name, r, i], (i * w, r * h))
        path = out('sprites', 'enemies', f'colossus-{name}.png')
        if name in FLAT_ONES:                       # (few colours, and big: a third of the size)
            sheet = sheet.convert('RGB').quantize(256, dither=0)
        sheet.save(path, optimize=True)
        print(os.path.basename(path), sheet.size, 'cell', (w, h), os.path.getsize(path) // 1024, 'KB')


if __name__ == '__main__':
    build(sys.argv[1:] or list(SHEETS))
