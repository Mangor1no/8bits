"""What the fight with the Night Herald is played with, for the game (game/scripts/actors/night_herald.gd, rampart.gd) and the preview page (page/js/combat-herald.js). From art/src:

    python3 -m handdrawn.herald.things [sheet ...]      writes art/sprites/enemies/herald-<sheet>.png

    sky       800 x 124, its corner at (-280, -48): behind the wall, with the sun out (wall.py)
    wall      800 x 400, its corner there, too: the parapet, the wall-walk, and what stands beside it; one looks out where there is nothing
    army      28 x 36, its foot at (14, 34), six of them: 4 they stand, 3 they fall over, 1 they lie, 2 they get up
    soldier   38 x 38, its feet at (19, 30), a row for each way it faces (from the right, clockwise): 2 it stands, 4 it runs, 3 it leaps, 3 it lands on its face, 3 it is ink again, 2 it draws back its spear, 1 it swings it
    whirl     76 x 56, its feet at (38, 40): 4 a spear goes round, once and a bit
    stomp     64 x 48, its middle at (32, 32): 6 the dust where somebody has landed
    halo      30 x 16, its middle at (15, 8), a row for each of the six: 2 a light on the ground under one of ours
    ladder    24 x 44, its top at (12, 8): 2 it hits the wall, 1 it stands there, 4 it is pushed off
    arrow     10 x 26, its point at (5, 23): 2 it comes down, 1 it sticks in the floor, 2 it breaks
    mark      64 x 40, its middle at (32, 20), where nine of them will fall: 4 it fills, 1 they are there
    word      the letters of his orders, 10 x 12: as they come out of the horn, as they stand there, as they lie on the floor
    gate      400 x 74: a portcullis, its teeth at the lower edge
    crash     40 x 26, its foot at (20, 22): 6 where that comes down
    flag      36 x 48, its bed at (18, 38), a row for each of two sizes: 8 a flagstone that this throws out of its bed, to either side of it
    night     184 x 152, its middle at (92, 92), a piece of the night: 3 it comes down, 4 it lies there, 4 it is cut open
    bump      30 x 26, its foot at (15, 22): 4 somebody is under it
    fire      26 x 38, its foot at (13, 35): 1 a basket of iron, 3 it is lit, 6 it burns
    pennant   22 x 34, its foot at (3, 32), a row for each of the six: 4 it flies
    shard     16 x 16: a row for each of six bits of the horn, 4 as it turns
    sound     30 x 30, the beak in the middle: a row for each of eight ways: 3 it goes out
"""
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor

from PIL import Image

from builders.common import out
from handdrawn.colossus.drawing import mess

from .palette import PAL
from .wall import sky, wall

TAU = math.tau
FLAT = .62                                          # the ground lies so flat (Lesson.FLAT)
WAYS = ['r', 'dr', 'd', 'dl', 'l', 'ul', 'u', 'ur']
# the colours of a soldier: his line, his cloak and hood (1 to 4), his iron hat (5 to 8), the wine of his arms (w, W), his eyes (v), the shaft of his spear (h, H), its point (s, S), and what is under his hood (t)
MEN = {'#': (13, 10, 24), '1': (28, 23, 46), '2': (42, 35, 68), '3': (60, 50, 94), '4': (82, 70, 122), '5': (46, 48, 74), '6': (78, 82, 116), '7': (122, 128, 164), '8': (186, 192, 218), 'w': (78, 26, 58), 'W': (116, 42, 78), 'v': (240, 232, 214), 'u': (120, 108, 150),
       'h': (58, 42, 58), 'H': (92, 68, 78), 's': (150, 152, 182), 'S': (236, 236, 246), 't': (18, 14, 32)}


def paint(size, px, foot=(0, 0), pal=None):
    """A picture out of {(across, up from the foot): letter or colour}."""
    im = Image.new('RGBA', size)
    put = im.load()
    pal = pal or PAL
    for (x, y), ch in px.items():
        q = foot[0] + x, foot[1] - y
        if not (0 <= q[0] < size[0] and 0 <= q[1] < size[1]):
            raise SystemExit(f'it is cut off: {q} in {size}')
        put[q] = (*(pal[ch] if isinstance(ch, str) else ch), 255)
    return im


def rows(px, table, x, up, only=None):
    """Lays these rows down, the first at the top, its left edge at x, its last row at `up`."""
    for j, row in enumerate(table):
        for i, ch in enumerate(row):
            if ch != '.':
                px[x + i, up + len(table) - 1 - j] = ch


def line(a, b):
    """The pixels from a to b."""
    n = max(1, round(max(abs(b[0] - a[0]), abs(b[1] - a[1]))))
    return [(round(a[0] + (b[0] - a[0]) * i / n), round(a[1] + (b[1] - a[1]) * i / n)) for i in range(n + 1)]


def outlined(px, ink='#'):
    for x, y in list(px):
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            px.setdefault((x + a, y + b), ink)
    return px


# ---- a soldier of the black army: an iron hat, two eyes under it, a spear
HATS = {
    'd': ['...####...', '..#8765#..', '.#877655#.', '#88777655#', '.########.', '..#vttv#..', '..#tttt#..'],
    'dr': ['...####...', '..#8765#..', '.#877655#.', '#88777655#', '.########.', '..#2vtv#..', '..#1ttt#..'],
    'dl': ['...####...', '..#8765#..', '.#877655#.', '#88777655#', '.########.', '..#vtv2#..', '..#ttt1#..'],
    'r': ['...####...', '..#8765#..', '.#877655#.', '#88777655#', '.########.', '..#22tv#..', '..#21tt#..'],
    'l': ['...####...', '..#8765#..', '.#877655#.', '#88777655#', '.########.', '..#vt22#..', '..#tt21#..'],
    'u': ['...####...', '..#8765#..', '.#877655#.', '#88777655#', '.########.', '..#3322#..', '..#2211#..'],
}
HATS['ul'] = HATS['ur'] = HATS['u']
BODY = {'d': ['.#3WW22#.', '#33Ww221#', '#32Ww221#', '#22ww211#', '.#######.'], 'u': ['.#33222#.', '#3332221#', '#3322211#', '#2222111#', '.#######.'], 's': ['..#322#..', '.#3W221#.', '.#3W211#.', '.#2w211#.', '..#####..']}
AHEAD = {'r': (1, 0), 'dr': (.7, -.7), 'd': (0, -1), 'dl': (-.7, -.7), 'l': (-1, 0), 'ul': (-.7, .7), 'u': (0, 1), 'ur': (.7, .7)}
STRIDE = [((-3, 0), (3, 1)), ((-1, 0), (1, 1)), ((3, 0), (-3, 1)), ((1, 0), (-1, 1))]


def spear(px, foot, tip, under=False):
    """Its shaft and its point; under: behind whatever is there."""
    got = {}
    way = tip[0] - foot[0], tip[1] - foot[1]
    d = math.hypot(*way) or 1
    path = line(foot, tip)
    for i, q in enumerate(path):
        left = len(path) - 1 - i
        got[q] = 'S' if left == 0 else 's' if left < 3 else 'H' if left % 5 else 'h'
    a = path[-3] if len(path) > 3 else tip
    side = (-way[1] / d, way[0] / d)
    for k in (-1, 1):
        q = round(a[0] + k * side[0]), round(a[1] + k * side[1])
        got.setdefault(q, 's')
    outlined(got)
    for q, ch in got.items():
        if ch == '#' or under:
            px.setdefault(q, ch)
        else:
            px[q] = ch


def soldier(row, i):
    way = WAYS[row]
    a = AHEAD[way]
    side = 'l' if a[0] < -.1 else 'r' if a[0] > .1 else ''
    px = {}
    s = -1 if side == 'l' else 1
    trunk = BODY['s'] if way in 'rl' else BODY['u'] if a[1] > 0 else BODY['d']
    pal = MEN
    if i < 2:                                       # he stands, his spear beside him
        px.update({(-2, 0): '#', (-1, 0): '#', (1, 0): '#', (2, 0): '#'})
        rows(px, trunk, -4, 1 - (i and 0))
        rows(px, HATS[way], -5, 5 - i)
        x = (5 if side != 'l' else -5) if a[1] <= 0 else (-5 if side == 'r' else 5)
        spear(px, (x, 1), (x, 22 - i))
        px[x, 5 - i] = px[x - (1 if x > 0 else -1), 5 - i] = 'u'
    elif i < 6:                                     # he runs, his spear before him
        k = i - 2
        for f, z in STRIDE[k]:
            f = f * s if side else (-2 if f > 0 else 2)
            z = z if side else (z * 2)
            for d in (-1, 0, 1) if side else (0, 1):
                px[f + d, z] = '#'
        lift = (0, 1, 0, 1)[k]
        rows(px, trunk, -4, 1 + lift)
        rows(px, HATS[way], -5 + round(a[0] * 1.4), 5 + lift)
        low = 3 if side and a[1] <= 0 else 6                                                     # under his eyes
        far = (13 * a[0], low + 6 * a[1] + lift)
        spear(px, (round(-8 * a[0]) + (0 if side else 4), round(low - 6 * a[1]) + lift), (round(far[0]) + (0 if side else 4), round(far[1]) + (0 if side else (-4 if a[1] < 0 else 6))), under=a[1] > 0)
    elif i < 9:                                     # he leaps, his arms and legs out
        k = i - 6
        lean = (1, 0, -2)[k]
        rows(px, trunk, -4, 4 - k)
        rows(px, HATS[way], -5 + round(a[0] * (1, 2, 3)[k]), 8 - (0, 1, 3)[k])
        for q in ((-6, 9 - k), (6, 9 - k), (-5, 2 + k), (5, 2 + k)):
            for p in line((q[0] * .6, q[1] * .8 + 1), q):
                px.setdefault(p, '2')
            px[q] = 'u' if q[1] > 5 else '#'
        outlined(px)
        far = 14 * a[0], 5 + 8 * a[1]
        spear(px, (round(-6 * a[0]) + 4 * (not side), 9 - lean), (round(far[0]) + 4 * (not side), round(far[1]) + 3 - 2 * k), under=a[1] > 0)
    elif i < 12:                                    # flat on his face
        k = i - 9
        if side:
            t = ['......####..', '.#######876#', '#33222#87765', '#2w2211#####', '.#########..'] if k else ['.......###..', '.######8765#', '#4333#877655', '#3Ww221#####', '#2222111##..', '.#######....']
            t = [r[::-1] for r in t] if side == 'l' else t
            rows(px, t, -6, 0)
            spear(px, (-9 * s, 1), (12 * s, 0 if k else 2), under=True)
        else:
            t = ['..##..##..', '..#2##2#..', '.#322221#.', '#33222211#', '#33Www221#', '#33Www221#', '#32222211#', '.#8776651#', '#887776655#', '#877665555#', '.########..']
            t = t if a[1] < 0 else ['...####...', '..#8765#..', '.#877655#.', '#88776555#', '.########.', '#33222211#', '#33222211#', '#32222111#', '.#322211#.', '..#2##2#..', '..##..##..']
            rows(px, t, -5, -3)
            spear(px, (8, 7), (8, -5) if a[1] < 0 else (8, 17), under=True) if a[1] < 0 else spear(px, (8, -2), (8, 13), under=True)
        if k == 1:                                  # he bounces
            px = {(x, y + 1): ch for (x, y), ch in px.items()}
        if k == 0:                                  # dust
            for x, y in ((-10, 1), (-11, 3), (10, 1), (12, 3), (-8, 0), (9, 0)):
                px.setdefault((x, y), '7')
    elif i > 14:                                    # his spear drawn back, far round his other side; and then he goes round with it (whirl)
        k = i - 15
        low = (0, -1, 1)[k]
        for q in ((-3, 0), (-2, 0), (-1, 0), (2, 0), (3, 0), (4, 0)) if k < 2 else ((-1, 0), (0, 0), (-3, 1), (-2, 1), (3, 2)):
            px[q] = '#'
        rows(px, trunk, -4, 1 + low + (k == 2))
        rows(px, HATS[way], -5 + round(a[0] * (-1, -2, 1)[k]), 5 + low + (k == 2))
        if k < 2:
            turn = math.radians((118, 140)[k])
            bx, bz = a[0] * math.cos(turn) - a[1] * math.sin(turn), a[0] * math.sin(turn) + a[1] * math.cos(turn)
            hands = round(3 * bx), 6 + low
            spear(px, (round(hands[0] - 6 * bx), round(hands[1] - 4 * bz)), (round(hands[0] + 13 * bx), max(-1, round(hands[1] + 9 * bz) + 1)), under=bz > .3)
            px[hands] = px[hands[0] + (1 if bx > 0 else -1), hands[1]] = 'u'
        else:
            for s_ in (-1, 1):
                for q in line((3 * s_, 8), (8 * s_, 9)):
                    px[q] = '3' if s_ < 0 else '2'
                px[8 * s_, 9] = px[8 * s_, 8] = 'u'
            outlined(px)
    else:                                           # and he runs out over the floor as ink
        k = i - 12
        big = (8.6, 7.0, 4.2)[k]
        for x in range(-10, 11):
            for y in range(-3, 6):
                d = math.hypot(x, (y - 1) * 2.1) + 1.3 * math.sin(x * 1.3 + k) + .8 * math.sin(y * 2 + x)
                if d < big:
                    px[x, y] = '1' if d < big - 2.4 else '#'
        if k == 0:
            rows(px, ['.####.', '#8765#', '######'], -3, 2)
        for n in range(3 + k):
            px[round(8 * math.sin(n * 2.4 + 1)), 3 + n * 2 + 2 * k] = '2'
    return paint((38, 38), px, (19, 30), pal)


# ---- the black army, behind the wall
INK, RIM, TIP, EYE, WINE = (9, 7, 17), (46, 27, 54), (232, 214, 232), (238, 226, 214), (92, 30, 62)


def army(row, i):
    """Three ranks of them. As they fall, each spear goes over to the side, and the helmets go down behind the wall."""
    px = {}
    lift = (0, 1, 1, 0, 0, 0, 0, 0, 0, 0)[i] if row % 2 else (0, 0, 1, 1, 0, 0, 0, 0, 0, 0)[i]
    over = (0, 0, 0, 0, 14, 44, 78, 96, 66, 24)[i]
    sinks = (0, 0, 0, 0, 1, 5, 12, 17, 11, 4)[i]
    for n, (x, up, tall) in enumerate(((-5 + int(3 * mess(row, 1)), 14, 13), (4 - int(3 * mess(row, 2)), 11, 15), (-1 + int(3 * mess(row, 3)), 7, 12))):
        z = up + (lift if n != 1 else lift // 2) - sinks
        side = 1 if row % 2 else -1
        lean = math.radians(over) * side + (.08 if mess(row, n, 4) > .5 else 0)
        foot = x + 3, z - 2
        long = tall + 4 * mess(row, n, 5)
        tip = foot[0] + long * math.sin(lean), foot[1] + long * math.cos(lean)
        path = line(foot, tip)
        for k, q in enumerate(path):
            if -14 <= q[0] < 14 and q[1] >= -1:
                px[q] = TIP if k >= len(path) - 2 else RIM if k % 4 == 0 else INK
        if n == 1 and row == 2 and over < 60:       # one of them has the banner
            for a in range(7):
                for u in range(7 - (a > 4) * 2):
                    q = round(tip[0]) + 1 + a, round(tip[1]) - 1 - u - (a // 3) % 2
                    if q[0] < 14 and q[1] >= 0:
                        px[q] = WINE if u and a < 6 else RIM
        kettle = (row + n) % 3
        for a in range(-2, 3):                      # helmets of three kinds, eyes, and shoulders
            for u in range(-9, 1):
                if z + u >= -1:
                    px[x + a, z + u] = INK
        for a in range(-3 if kettle == 0 else -2, 4 if kettle == 0 else 3):
            if z + 1 >= -1:
                px[x + a, z + 1] = RIM if a < 0 else INK
        for a in range(-1, 2):
            if z + 2 >= -1:
                px[x + a, z + 2] = RIM if a < 1 else INK
        if kettle == 1 and z + 3 >= -1:
            px[x, z + 3] = RIM
        if n and z - 1 >= 0 and over < 70:
            px[x - 1, z - 1] = px[x + 1, z - 1] = EYE
    return paint((28, 36), {q: c for q, c in px.items() if -14 <= q[0] < 14 and -1 <= q[1] < 35}, (14, 34))


# ---- a ladder against the wall: one sees its top
WOOD = {'a': (13, 10, 24), 'b': (62, 44, 60), 'c': (98, 72, 82), 'd': (140, 108, 104), 'e': (186, 152, 130)}


def ladder(i):
    """It comes up out of the gap; pushed off it stands there for a moment, and goes over backwards."""
    up, lean, wide = ((3, 0, 1), (-1, 0, 1), (0, 0, 1), (1, 0, 1), (5, 0, .96), (2, 0, .86), (-9, 0, .7))[i]
    px = {}
    top = 8 + up
    for s in (-1, 1):
        x = round(s * 6 * wide)
        for y in range(-26, top + 1):
            px[x, y] = 'd' if s < 0 else 'c'
            px[x + 1, y] = 'c' if s < 0 else 'b'
        px[x, top] = px[x + 1, top] = 'e'
    for k in range(5):
        y = top - 4 - k * 6
        for x in range(round(-6 * wide) + 2, round(6 * wide)):
            px[x, y] = 'd'
            px[x, y - 1] = 'b'
    outlined(px, 'a')
    if i == 0:
        for q in ((-10, 0), (11, 1), (-9, 3), (10, -2)):
            px[q] = (150, 140, 176)
    return paint((24, 44), {q: c for q, c in px.items() if -26 <= q[1] <= 14}, (12, 16), WOOD)


# ---- arrows
def arrow(i):
    px = {}
    if i < 2:
        for y in range(0, 22):
            px[0, y] = MEN['S'] if y < 2 else MEN['s'] if y < 4 else MEN['H'] if y % 5 else MEN['h']
        px[-1, 3] = px[1, 3] = MEN['s']
        for y in (17, 19, 21):
            px[-1, y] = px[1, y] = MEN['W'] if (y + i) % 4 else MEN['8']
    elif i == 2:
        for k, q in enumerate(line((0, 0), (3, 13))):
            px[q] = MEN['H'] if k % 5 else MEN['h']
        for k in (10, 12):
            px[3 - (k < 12) - 1, k] = px[3 - (k < 12) + 1, k] = MEN['W']
        for q in ((-1, 0), (1, 0), (-2, -1), (2, -1), (0, -1)):
            px[q] = MEN['#']
    else:
        for q in (((-2, 1), (-1, 2), (0, 3), (2, 0), (3, 0), (4, 1)), ((-4, 0), (-3, 0), (3, -1), (4, -1)))[i - 3]:
            px[q] = MEN['H']
    outlined(px, MEN['#'])
    return paint((10, 26), {q: c for q, c in px.items() if -5 <= q[0] < 5 and -2 <= q[1] < 24}, (5, 23))


HAIL = 37, 19                                       # half a square of the floor: so wide and so deep (Rampart.Rain.HALF)


def in_square(x, y):
    """How far out of its middle that is: 1 on the edge of a square with round corners."""
    return ((abs(x) / HAIL[0]) ** 5 + (abs(y) / HAIL[1]) ** 5) ** .2


def mark(i):
    """As every strike is shown on the ground (Boss.Marker): red, its edge solid, filled in a checker from the edge inward; white as it lands."""
    red, white = (224, 80, 58), (255, 246, 220)
    im = Image.new('RGBA', (76, 40))
    px = im.load()
    for y in range(40):
        for x in range(76):
            r = in_square(x - 37.5, y - 19.5)
            rim = r <= 1 and (in_square(abs(x - 37.5) + 2, y - 19.5) > 1 or in_square(x - 37.5, abs(y - 19.5) + 1) > 1)
            if r <= 1 and (rim or r > 1 - min(1, (i + 1) / 4) and (x + y) % 2 == 0):
                px[x, y] = (*(white if i == 4 else red), 255)
    return im


# ---- a spear goes round
def whirl(i):
    """76 x 56: he is in the middle of it. Its point is the brightest, and what is behind it fades."""
    px = {}
    head = math.radians(-150 - 118 * i)             # over the ground, from the right, up the picture is minus
    for x in range(-37, 38):
        for y in range(-24, 25):
            gx, gy = x, y / FLAT
            r = math.hypot(gx, gy)
            if not 15 < r <= 35:
                continue
            behind = (math.atan2(gy, gx) - head) % TAU          # (it goes against the clock: what lies behind it is on this side)
            k = behind / math.radians(178)
            if k > 1:
                continue
            inner = 34.6 - 15.5 * (1 - k) ** .75
            if r < inner or r > 34.6 - 2.2 * k:
                continue
            out_ = (r - inner) / max(1, 34.6 - inner)
            tone = 3 - 2.6 * k + 1.3 * (out_ > .62)
            if k > .55 and (x + y) % 2 or k > .84 and x % 2:
                continue
            px[x, -y + 6] = MEN['S'] if tone > 3 else (198, 196, 226) if tone > 2.1 else MEN['7'] if tone > 1.2 else MEN['4']
    a = head
    for r in range(12, 37):                         # and the spear itself, for as much as one sees of it
        q = round(r * math.cos(a)), round(-r * math.sin(a) * FLAT) + 6
        px[q] = MEN['S'] if r > 33 else MEN['s'] if r > 29 else MEN['H']
        px.setdefault((q[0], q[1] - 1), MEN['#'])
    return paint((76, 56), px, (38, 34))


def stomp(i):
    """64 x 48: dust, all round him, and it goes outwards."""
    px = {}
    t = (i + 1) / 6
    for n in range(17):
        a = TAU * (n + .6 * mess(n, 41)) / 17
        r = 13 + 13.5 * t ** .55 + 2 * mess(n, 42)
        x, y = r * math.cos(a), r * math.sin(a) * FLAT + 5 * t * mess(n, 43)
        big = (4.4 * (1 - t) ** .6 + .5) * (.6 + .6 * mess(n, 44))
        for u in range(-5, 6):
            for v in range(-5, 6):
                if math.hypot(u, v) < big:
                    q = round(x) + u, round(y) + v
                    if t < .7 or (q[0] + q[1]) % 2:
                        px[q] = (96, 90, 124) if u + v > 1 else (148, 142, 176) if u + v > -2 else (176, 170, 202)
    for n in range(9):                              # chips
        a = TAU * (n + .5) / 9 + .3
        r = 8 + 20 * t
        z = 22 * t * (1.15 - t) * (.6 + mess(n, 45)) * 1.5
        px[round(r * math.cos(a)), round(r * math.sin(a) * FLAT + z)] = (206, 200, 224)
    return paint((64, 48), {q: c for q, c in px.items() if -32 <= q[0] < 32 and -15 <= q[1] < 32}, (32, 32))


# ---- the letters of his orders, cut in ivory
ABC = 'ACEFGHIKLMNOPRSTWXY?.B'
FONT = {
    'A': '..##.. .####. ##..## ##..## ###### ##..## ##..## ##..##', 'E': '###### ##...# ##.... ####.. ##.... ##.... ##...# ######', 'F': '###### ##...# ##.... ####.. ##.... ##.... ##.... ####..', 'G': '.####. ##..## ##.... ##.### ##..## ##..## ##..## .####.',
    'H': '##..## ##..## ##..## ###### ##..## ##..## ##..## ##..##', 'I': '.####. ..##.. ..##.. ..##.. ..##.. ..##.. ..##.. .####.', 'K': '##..## ##.##. ####.. ###... ####.. ##.##. ##..## ##..##', 'L': '####.. .##... .##... .##... .##... .##... .##..# ######',
    'M': '##..## ###### ###### ##..## ##..## ##..## ##..## ##..##', 'N': '##..## ###.## ###### ##.### ##..## ##..## ##..## ##..##', 'O': '.####. ##..## ##..## ##..## ##..## ##..## ##..## .####.', 'P': '#####. ##..## ##..## #####. ##.... ##.... ##.... ####..',
    'R': '#####. ##..## ##..## #####. ####.. ##.##. ##..## ##..##', 'S': '.##### ##...# ##.... .####. ....## #...## ##..## .####.', 'T': '###### #.##.# ..##.. ..##.. ..##.. ..##.. ..##.. .####.', 'W': '##..## ##..## ##..## ##..## ##..## ###### ###### ##..##',
    'Y': '##..## ##..## ##..## .####. ..##.. ..##.. ..##.. .####.', 'C': '.####. ##..## ##.... ##.... ##.... ##.... ##..## .####.', 'X': '##..## ##..## .####. ..##.. ..##.. .####. ##..## ##..##',
    'B': '#####. ##..## ##..## #####. ##..## ##..## ##..## #####.',
    '?': '.####. ##..## ....## ...##. ..##.. ..##.. ...... ..##..', '.': '...... ...... ...... ...... ...... ...... ..##.. ..##..',
}


def letter(row, i):
    """10 x 12. i: the letter; row: 0 as it comes out of the horn, 1 as it stands there, 2 as it lies on the floor, cracked."""
    px = {}
    for j, r in enumerate(FONT[ABC[i]].split()):
        for c, ch in enumerate(r):
            if ch == '#':
                px[c + 2, 9 - j] = ((255, 250, 226), (255, 226, 160))[j > 4] if row == 0 else ((234, 224, 206), (196, 184, 184), (146, 132, 150))[(j > 3) + (j > 6)] if row == 1 else ((146, 132, 150), (112, 98, 126))[j > 4]
    if row == 2:                                    # a crack
        for j in range(8):
            q = 2 + int(1 + 1.6 * abs(math.sin(j * 1.9 + i))) + j // 3, 9 - j
            if q in px:
                px[q] = (52, 40, 70)
    line_ = PAL['o'] if row else PAL['E']
    for x, y in list(px):
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                px.setdefault((x + a, y + b), line_ if row else (PAL['E'] if a == 0 or b == 0 else PAL['D']))
    return paint((10, 12), px, (0, 11))


# ---- the gate: a portcullis
IRON = (13, 11, 25), (30, 28, 50), (48, 47, 76), (74, 76, 110), (112, 118, 154), (166, 174, 204)


def gate():
    """640 x 74, a grating of iron as wide as the wall-walk; its teeth are the last 10 of it."""
    im = Image.new('RGBA', (640, 74))
    px = im.load()

    def dot(x, y, k):
        if 0 <= x < 640 and 0 <= y < 74:
            px[x, y] = (*IRON[k], 255)
    for y in (4, 24, 44):                           # the bars across, one behind the uprights
        for x in range(640):
            for v, k in enumerate((0, 3, 2, 1, 0)):
                dot(x, y + v, k)
    for n in range(29):
        x = 12 + n * 22
        for y in range(0, 63):
            for v, k in enumerate((0, 4, 3, 2, 1, 0)):
                dot(x - 3 + v, y, k)
        for t in range(10):                         # a tooth
            w = (4, 4, 3, 3, 2, 2, 1, 1, 0, 0)[t]
            for v in range(-w, w + 1):
                dot(x + v, 63 + t, 0 if abs(v) == w and w else 5 if v < 0 else 4 if v == 0 else 2)
        for y in (4, 24, 44):                       # a rivet where they cross
            for v, k in ((-1, 5), (0, 4), (1, 2)):
                dot(x + v, y + 1, k)
                dot(x + v, y + 2, max(1, k - 1))
                dot(x + v, y + 3, 1)
    return im


def crash(i):
    """40 x 26: stone dust, and chips."""
    px = {}
    t = (i + 1) / 6
    for n in range(9):
        a = TAU * (n + .5 * mess(n, 3)) / 9
        r = 5 + 12 * t ** .6
        x, y = r * math.cos(a), 3 + r * .34 * math.sin(a) + 9 * t * mess(n, 4)
        big = (3.6 * (1 - t) ** .7 + .4) * (.7 + .6 * mess(n, 5))
        for u in range(-4, 5):
            for v in range(-4, 5):
                if math.hypot(u, v) < big:
                    px[round(x) + u, round(y) + v] = (96, 90, 124) if u + v > 0 else (148, 142, 176)
    for n in range(6):
        x = (6 + 13 * t) * (mess(n, 8) * 2 - 1)
        y = 18 * t * (1.3 - t) * (.5 + mess(n, 9)) * 1.6
        px[round(x), round(y)] = (196, 190, 214)
    return paint((40, 26), {q: c for q, c in px.items() if -20 <= q[0] < 20 and -3 <= q[1] < 23}, (20, 22))


# ---- a flagstone of the wall-walk, thrown out of its bed and back into it
STONE = {'top': (74, 66, 108), 'lit': (112, 102, 152), 'low': (52, 46, 80), 'face': (40, 35, 62), 'edge': (17, 13, 29), 'bed': (20, 16, 34), 'rim': (62, 55, 90)}
FLIES = [(2, 8, 3), (10, 24, 9), (17, 46, 17), (20, 62, 21), (15, 40, 12), (6, 16, -6), (1, 5, -4), (0, 0, 0)]     # how high its middle is, how far it is tipped up, and to one side (degrees), drawing by drawing


def flag(row, i):
    """36 x 48: up goes the edge that is nearer to the gate, all of it hangs there on end, and it falls flat again. Its bed is dark as long as it is out of it."""
    wide, deep, thick = (12.5, 8.5, 4.4) if row == 0 else (8.5, 8, 4.0)
    up, tip, lean = FLIES[i]
    a, b = math.radians(tip), math.radians(lean if row == 0 else -lean)
    px = {}

    def spot(x, y, z):                              # the stone turns about its middle, from left to right; y goes back, z up
        yy, zz = y * math.cos(a) - z * math.sin(a), y * math.sin(a) + z * math.cos(a)
        sx, sz = x, zz + yy * FLAT
        return sx * math.cos(b) - sz * math.sin(b), sx * math.sin(b) + sz * math.cos(b) + up

    def face(corners, tone):
        n = len(corners)
        for x in range(-18, 18):
            for v in range(-10, 38):
                inside = False
                for k in range(n):
                    (ax, ay), (bx, by) = corners[k], corners[(k + 1) % n]
                    if (ay > v + .5) != (by > v + .5) and x + .5 < (bx - ax) * (v + .5 - ay) / (by - ay) + ax:
                        inside = not inside
                if inside:
                    px[x, v] = tone(x, v)
    if i < 7:                                       # the bed
        for x in range(-round(wide), round(wide)):
            for v in range(-round(deep * FLAT), round(deep * FLAT) + 1):
                px[x, v] = STONE['rim'] if v == -round(deep * FLAT) else STONE['bed']
    stone = {}
    for name, corners in (('top', [spot(-wide, -deep, thick), spot(wide, -deep, thick), spot(wide, deep, thick), spot(-wide, deep, thick)]),
                          ('face', [spot(-wide, -deep, 0), spot(wide, -deep, 0), spot(wide, -deep, thick), spot(-wide, -deep, thick)])):
        keep, px_ = dict(px), px
        px.clear()
        face(corners, lambda x, v: name)
        for q in px:
            stone[q] = name
        px.clear()
        px.update(keep)
    dark = tip > 30                                 # (on end it turns its top to us, away from the light above)
    for (x, v), name in stone.items():
        at = STONE['face'] if name == 'face' else STONE['low'] if dark and mess(x // 6, v // 4, row) > .7 else STONE['top'] if not mess(x // 5, v // 3, row + 2) > .8 else STONE['low']
        if name == 'top' and stone.get((x, v + 1)) != 'top' or stone.get((x - 1, v)) != name and name == 'top':
            at = STONE['lit']
        px[x, v] = at
    for x, v in list(stone):
        for u, w in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + u, v + w) not in stone:
                px[x + u, v + w] = STONE['edge']
    for n in range(7):                              # what it takes along, and the dust as it falls back
        x = (wide + 2) * (mess(n, row, 5) * 2 - 1)
        if 0 < i < 6:
            z = (up * .8 + 6 * mess(n, 7)) * (.4 + .8 * mess(n, 8)) - (4 if i > 3 else 0)
            if z > 0:
                px[round(x), round(z)] = STONE['lit'] if n % 3 else (190, 182, 214)
        elif i >= 6:
            for s in (-1, 1):
                r = 2.2 if i == 6 else 1.2
                for u in range(-2, 3):
                    for w in range(-2, 3):
                        if math.hypot(u, w) <= r and n < 3:
                            px[round(s * (wide + 1 + n * .8 + (i - 6) * 1.5)) + u, round(-deep * FLAT + 2 + n * 3) + w] = (112, 104, 142) if u + w > 0 else (146, 138, 176)
    return paint((36, 48), {q: c for q, c in px.items() if -18 <= q[0] < 18 and -9 <= q[1] < 38}, (18, 38))


# ---- a piece of the night
CLOTH = (11, 9, 26), (17, 14, 38), (25, 20, 52), (36, 29, 70), (54, 44, 96)
WIDE, DEEP = 84.0, 50.0                             # half as wide as it lies, and half as deep (over the floor it is round)


def cloth_edge(a, flow=0.0):
    """How far its hem goes that way, for 1."""
    return 1 + .05 * math.sin(5 * a + 1) + .035 * math.sin(9 * a - TAU * flow)


STARS = [(-38, 8, 2), (-22, -14, 1), (-9, 15, 1), (6, -4, 2), (20, 18, 1), (31, -9, 1), (44, 5, 2), (-47, -5, 1), (-30, 21, 1), (12, 25, 1), (-2, -24, 1), (26, -22, 1), (-14, 2, 1), (38, 15, 1), (-26, -1, 1), (2, 10, 1),
         (-68, 6, 2), (-60, -16, 1), (-55, 20, 1), (-40, -31, 1), (-24, 37, 1), (-12, -39, 2), (14, -37, 1), (18, 38, 1), (36, 30, 2), (46, -28, 1), (58, 18, 1), (66, -10, 1), (72, 6, 1), (-48, 32, 1), (54, -6, 1), (-8, 31, 1), (30, 5, 1), (-74, -6, 1)]


def night(i):
    """184 x 152. It comes down like a sheet that somebody has let go of; it lies there, and the stars are still on it; it is cut open, and it was thin."""
    px = {}
    up, k, bow = ((32, .84, 17), (16, .94, 12), (3, 1.02, 6), (0, 1, 0), (0, 1, 0), (0, 1, 0), (0, 1, 0), (0, 1, 0), (0, 1, 0), (0, 1, 0), (0, 1, 0))[i]
    flow = ((i - 3) % 4) / 4
    cut = max(0, i - 6) / 4                         # 0 to 1
    lines = 0
    for x in range(-91, 92):
        for y in range(-59, 92):
            v = y - up + bow * (1 - (x / 87) ** 2) * (-1 if y - up < 0 else -.4)
            a = math.atan2(v / DEEP, x / WIDE)
            r = math.hypot(x / WIDE, v / DEEP) / (k * cloth_edge(a, flow))
            if r >= 1:
                continue
            if cut:                                 # from the middle out it goes, in tongues
                hole = cut * (1.12 + .2 * math.sin(6 * a + 2) + .1 * math.sin(11 * a))
                if r < hole:
                    continue
                if r < hole + .05:
                    px[x, y] = (222, 190, 200) if cut < .6 else CLOTH[4]
                    continue
            fold = math.sin(x * .11 + 1.5 * math.sin(v * .09) + (0 if i > 2 else i)) + .6 * math.sin(v * .16 - x * .05 + 2)
            tone = 1 + (fold > .3) + (fold > 1.0) - (fold < -1.0)
            if r > .968:
                tone = 4 if v > 0 or i < 3 else 2
            elif r > .936:
                tone = 0
            px[x, y] = CLOTH[max(0, min(4, tone))]
    for n, (x, y, big) in enumerate(STARS):
        x, y = round(x * k), round((y + (bow * .4 if i < 3 else 0)) * k + up)
        if (x, y) in px and px[x, y] in CLOTH[:4]:
            lit = (n + i) % 4
            px[x, y] = (255, 250, 236) if lit else (168, 160, 214)
            if big > 1 and lit > 1:
                for q in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if (x + q[0], y + q[1]) in px:
                        px[x + q[0], y + q[1]] = (134, 122, 188)
    return paint((184, 152), {q: c for q, c in px.items() if -92 <= q[0] < 92 and -59 <= q[1] < 92}, (92, 92))


def bump(i):
    """30 x 26: somebody walks under it, and his light shines through."""
    px = {}
    tall = (16, 17, 16, 15)[i]
    sway = (0, 1, 0, -1)[i]
    for y in range(-3, 20):
        k = max(0, y) / tall                        # a head, shoulders, and from there it spreads out over the floor
        w = 0 if k > 1 else 4.6 * math.sqrt(max(0, 1 - ((k - .74) / .27) ** 2)) if k > .8 else 4.6 + 5.4 * ((.8 - k) / .8) ** 1.25
        if y < 0:
            w -= 1.5 * -y
        if w < 1.6:
            continue
        for x in range(-13, 14):
            u = x - sway * k
            if abs(u) > w:
                continue
            fold = math.sin(u * 1.45 + 2.2 * (1 - k) * (1 if u > 0 else -1) + i * .5)                # it hangs in folds from his head
            tone = 2 + (fold > .45) - (fold < -.5)
            if u < -w + 1.3 or y > tall - 1:
                tone = 4
            elif u > w - 1.3:
                tone = 0
            c = CLOTH[tone]
            glow = math.hypot((u - 2) / 4.4, (y - 6) / 4.8) + (0 if i % 2 else .12) + (.34 if fold < -.5 else 0)   # and his lantern shines through, but for the folds
            if glow < .55:
                c = (255, 214, 140)
            elif glow < .95:
                c = (206, 140, 104)
            elif glow < 1.5:
                c = (112, 74, 108)
            px[x, y] = c
    for x, y in ((-5, 4), (-3, 11), (6, 11)):
        if px.get((x, y)) in CLOTH:
            px[x, y] = (214, 206, 240)
    return paint((30, 26), px, (15, 22))


# ---- a watch-fire
FIRE = (132, 38, 30), (206, 72, 34), (246, 134, 48), (255, 196, 92), (255, 242, 196)


def fire(i):
    px = {}
    if i:
        t = (0, .34, .9, 1.08, 1, 1, 1, 1, 1, 1)[i]
        beat = TAU * (i - 4) / 6
        for x in range(-9, 10):
            for y in range(12, 36):
                h = (y - 12) / (20.5 * t)
                sway = 1.9 * math.sin(beat + h * 4) * h
                w = 6.4 * min(1, t + .2) * (1 - h) ** .62 * (1 + .55 * math.sin(math.pi * min(1, h * 1.5))) if h < 1 else -1
                tongue = 1.5 * math.sin(x * 1.5 + beat * 2) * h
                d = abs(x - sway) + max(0, tongue)
                if d < w:
                    core = d / max(.01, w) + h * .95
                    px[x, y] = FIRE[4] if core < .42 else FIRE[3] if core < .74 else FIRE[2] if core < 1.06 else FIRE[1] if core < 1.34 else FIRE[0]
        if i > 3:
            for n in range(2):                      # sparks
                h = ((i - 4) / 6 + n * .5) % 1
                q = round(4 * math.sin(n * 3 + h * 4)), round(28 + 7 * h)
                px.setdefault(q, FIRE[3] if h < .6 else FIRE[1])
    lit = i > 1
    for y in range(12):                             # a basket on a post
        w = (4, 3, 1, 1, 1, 1, 2, 4, 5, 6, 6, 7)[y]
        for x in range(-w, w + 1):
            bars = y > 6 and (x % 3 == 0 or y in (7, 11)) or y <= 6
            if bars:
                px[x, y] = IRON[4] if x < 0 and y in (0, 11) else IRON[3] if x <= 0 else IRON[2]
            elif lit:
                px[x, y] = FIRE[2] if (x + y + i) % 3 else FIRE[3]
            else:
                px[x, y] = (40, 30, 40)
    outlined(px, IRON[0])
    return paint((26, 38), {q: c for q, c in px.items() if q[1] >= -1 and q[1] < 36}, (13, 36))


# ---- the pennants of the six (gold, orange, blue-green, ice blue, red, silver as the beacons are), from left to right as they stand on the wall
SIX = {'elves': ((92, 98, 126), (150, 158, 186), (208, 216, 232), (244, 248, 255)), 'humans': ((120, 74, 30), (190, 126, 44), (238, 184, 74), (255, 228, 140)), 'merfolk': ((16, 80, 92), (28, 126, 132), (62, 178, 170), (148, 226, 206)),
       'orcs': ((48, 86, 142), (84, 140, 198), (142, 196, 236), (214, 238, 255)), 'beastkin': ((128, 54, 24), (190, 88, 32), (236, 130, 52), (255, 186, 106)), 'dwarves': ((96, 18, 30), (150, 30, 38), (206, 54, 50), (246, 116, 88))}


def brand(i):
    """A stick out of the fire, burning at one end, as it is thrown: it goes round, and its flame comes after it."""
    px, a = {}, i * TAU / 8
    for k in range(-9, 8):                          # the stick
        x, y = 6.5 + k * .5 * math.cos(a), 6.5 + k * .5 * math.sin(a)
        px[int(x), int(y)] = (124, 93, 92) if k > -6 else (94, 69, 77)
    for n in range(26):                             # the fire at its end, and what it leaves behind on its way round
        late = n / 26
        b, r = a - 1.5 * late, 4.1 - .7 * late
        for u, v in ((0, 0), (1, 0), (0, 1)) if late < .55 else ((0, 0),):
            px[int(6.2 + r * math.cos(b)) + u, int(6.2 + r * math.sin(b)) + v] = FIRE[4 if late < .22 else 3 if late < .5 else 2 if late < .76 else 1]
    return paint((14, 14), {(x, 12 - y): c for (x, y), c in px.items()}, (0, 13))


def pennant(row, i):
    """22 x 34, the foot of its pole at (3, 32)."""
    ramp = list(SIX.values())[row]
    px = {}
    for y in range(0, 31):
        px[0, y] = MEN['H'] if y % 6 else MEN['h']
    px[0, 31] = MEN['S']
    for x in range(1, 17):
        t = x / 16
        wave = 1.7 * math.sin(TAU * (t * 1.1 - i / 4)) * t
        half = 5.4 * (1 - t * .92) + .4
        mid = 24.5 + wave - 1.2 * t
        for y in range(math.ceil(mid - half), math.floor(mid + half) + 1):
            slope = math.cos(TAU * (t * 1.1 - i / 4))
            tone = 2 + (slope < -.3) - (slope > .55)
            if abs(y - mid) < 1.1 and x < 12:
                tone = 3 if tone > 1 else 2
            if y < mid - half + 1:
                tone = max(0, tone - 1)
            px[x, y] = ramp[tone]
    outlined(px, MEN['#'])
    return paint((22, 34), {q: c for q, c in px.items() if q[1] >= -1 and q[1] < 33}, (3, 32))


def halo(row, i):
    """30 x 16: whose it is one sees by its colour."""
    ramp = list(SIX.values())[row]
    px = {}
    for x in range(-15, 15):
        for y in range(-8, 8):
            r = math.hypot((x + .5) / 13.6, (y + .5) / 6.9)
            if .84 < r <= 1 + .04 * i:
                px[x, y] = ramp[3 if y > 1 else 2]
            elif r <= .84 and (x + y) % 2 == 0 and r > (.5, .36)[i]:
                px[x, y] = ramp[1]
    return paint((30, 16), px, (15, 7))


# ---- what is left of the horn
BITS = ['tube', 'tube', 'ring', 'beak', 'comb', 'chip']


def shard(row, i):
    kind, a = BITS[row], TAU * i / 8 + row
    px = {}
    long, wide = {'tube': (6, 1.7), 'ring': (3, 2.4), 'beak': (5.6, 2.2), 'comb': (4, 1.7), 'chip': (2.2, 1.4)}[kind]
    c, s = math.cos(a), math.sin(a)
    for x in range(-7, 8):
        for y in range(-7, 8):
            u, v = x * c + y * s, -x * s + y * c
            w = wide * (1 - max(0, u / long) ** 1.4 * .9) if kind in ('beak', 'comb') else wide
            if abs(u) < long + (.7 * math.sin(v * 2.2 + row) if kind == 'tube' else 0) and abs(v) < w:
                light = -x * .5 + y * .7
                k = (light > 1.2) + (light > -.6) + (light > -2)
                px[x, y] = PAL['lmnp'[k]] if kind in ('tube', 'chip') else PAL['qrst'[k]] if kind == 'ring' else PAL['klmn'[k]] if kind == 'beak' and u < 3 else PAL['uvwx'[k]] if kind == 'comb' else PAL['rsst'[k]]
    outlined(px, PAL['o'])
    return paint((16, 16), px, (8, 8))


# ---- a sound, as it leaves the beak
def sound(row, i):
    """30 x 30, the beak in the middle: three strokes of a bow, and they go out."""
    px, a = {}, TAU * row / 8
    for n in range(3):
        r = 5 + 3.4 * n + 2.2 * i
        if r > 14 or i == 2 and n == 0:
            continue
        for d in range(-46, 47, 3):
            q = a + math.radians(d)
            x, y = r * math.cos(q), -r * math.sin(q) * (.62 if row in (2, 6) else .84)
            if abs(d) > 40 - 5 * i:
                continue
            px[round(x), round(y)] = ((255, 250, 226), (255, 226, 160), (222, 170, 150))[min(2, n * (i + 1) // 2)]
    return paint((30, 30), px, (15, 15))


# ---- the sheets: (rows, columns, how each is drawn)
SHEETS = {
    'sky': (1, 1, lambda row, i: sky().convert('RGBA')),
    'wall': (1, 1, lambda row, i: wall()),
    'army': (6, 10, army),
    'soldier': (8, 18, soldier),
    'whirl': (1, 4, lambda row, i: whirl(i)),
    'stomp': (1, 6, lambda row, i: stomp(i)),
    'halo': (6, 2, halo),
    'ladder': (1, 7, lambda row, i: ladder(i)),
    'arrow': (1, 5, lambda row, i: arrow(i)),
    'mark': (1, 5, lambda row, i: mark(i)),
    'word': (3, len(ABC), letter),
    'gate': (1, 1, lambda row, i: gate()),
    'crash': (1, 6, lambda row, i: crash(i)),
    'flag': (2, 8, flag),
    'night': (1, 11, lambda row, i: night(i)),
    'bump': (1, 4, lambda row, i: bump(i)),
    'fire': (1, 10, lambda row, i: fire(i)),
    'brand': (1, 8, lambda row, i: brand(i)),
    'pennant': (6, 4, pennant),
    'shard': (6, 4, shard),
    'sound': (8, 3, sound),
}


def drawn(job):
    name, row, i = job
    return SHEETS[name][2](row, i)


def build(names):
    jobs = [(name, r, i) for name in names for r in range(SHEETS[name][0]) for i in range(SHEETS[name][1])]
    with ProcessPoolExecutor(8) as at_once:
        made = dict(zip(jobs, at_once.map(drawn, jobs, chunksize=2)))
    for name in names:
        rows_, cols, _ = SHEETS[name]
        w, h = made[name, 0, 0].size
        sheet = Image.new('RGBA', (cols * w, rows_ * h))
        for r in range(rows_):
            for i in range(cols):
                sheet.paste(made[name, r, i], (i * w, r * h))
        path = out('sprites', 'enemies', f'herald-{name}.png')
        sheet.save(path, optimize=True)
        print(os.path.basename(path), sheet.size, 'cell', (w, h), os.path.getsize(path) // 1024, 'KB')


if __name__ == '__main__':
    build(sys.argv[1:] or list(SHEETS))
