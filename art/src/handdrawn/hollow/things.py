"""What the fight with the Hollow Vanguard is played with, for the game (game/scripts/actors/hollow_vanguard.gd, council.gd) and the preview page (page/js/combat-council.js). From art/src:

    python3 -m handdrawn.hollow.things [sheet ...]      writes art/sprites/enemies/hollow-vanguard-<sheet>.png

    seat      72 x 104, the middle of the chair at (30, 92), a row for each of the six in the Council's order (dwarf, orc, queen, chief, king, elf): 1 the empty chair, 2 he sits, 3 he hurls a word; and the last five once more, lit
    road      800 x 400, its corner at (-280, -48), three of them: the land at night, under water, at noon (road.py)
    dome      240 x 100, five of them: the road's upper end, as it opens
    word      26 x 28, its middle at (13, 12), two rows, of stone and of light: N O E, each as it leans to the left, stands, leans to the right
    chip      12 x 12: 4 bits of stone, each at 4 turns; a second row of light
    wall      132 x 86, its foot at (66, 80), a row for N, O, E, so broad that five of them reach over the page's stage, and three rows more for the game's: whole, 2 cracked, its rubble, of light
    giant     88 x 66, the middle of the letter at (44, 28), it lies on the road; a row for N, O: 4 its mark, 1 it lands, of stone, 3 it crumbles, of light
    shaft     48 x 34, its middle at (24, 17): 3 it opens, 1 it is open, 2 there is light in it
    mound     30 x 22, its foot at (15, 16): 3 somebody is under it
    reed      48 x 42, its foot at (20, 38): 3 they sway, 1 a wave leans on them, 1 cut
    wave      96 x 48, one over the other, its crest at 70 (from the left; the second row from the right): 4 as it runs
    crest     96 x 16, where a wave ends (7 px of it), a row for each way it runs: 4 its upper end, 4 its lower end
    foam      32 x 30, its foot at (16, 24): 5 where it breaks
    border    18 x 32, its foot at (9, 28): 4 a flame of the border
    post      18 x 42, its foot at (9, 39): a boundary post, and it lies broken
    lamp      16 x 30, its foot at (8, 27), a row for each of the six: 1 unlit, 3 lit
    glow      60 x 38, a row for each of the six: light on the ground
    lantern   22 x 28, a row for each of the six: three sizes, 2 of each
    light     128 x 84: 4 an ON goes up, 2 it stays
    rock      22 x 22, its middle at (11, 11): 3 stones of the road, each at 4 turns
    crash     76 x 62, its middle at (38, 40): 10 the ground breaks up where a stone comes down
    quake     188 x 138, its middle at (94, 88): 10 and where one of the six comes down on it
    spark     11 x 11, a row for each of the six: 3
"""
import math
import os
import random
import sys
from concurrent.futures import ProcessPoolExecutor

from PIL import Image

from builders.common import out
from handdrawn.hollowkeeper.things import mess, splits

from . import road
from .road import BAYER

TAU = math.tau
FLAT = .62                                          # the ground lies so flat (Lesson.FLAT)
SIX = 'dwarf', 'orc', 'queen', 'chief', 'king', 'elf'                                                       # as they spoke at the Council
STONE = {'o': (9, 7, 18), 's': (36, 28, 62), 'S': (56, 45, 92), 'f': (100, 86, 146), 'F': (122, 107, 170), 'e': (178, 164, 222), 'd': (74, 61, 116), 'c': (30, 23, 52)}
LIGHT = {'o': (70, 34, 12), 's': (140, 74, 22), 'S': (186, 108, 32), 'f': (250, 196, 84), 'F': (255, 222, 124), 'e': (255, 250, 214), 'd': (226, 150, 52), 'c': (186, 108, 32)}
RED, WHITE = (0xE0, 0x50, 0x3A), (0xFF, 0xF6, 0xDC)


def paint(size, px, foot, pal=None):
    """A picture out of {(across, up from the foot): letter or colour}."""
    im = Image.new('RGBA', size)
    put = im.load()
    for (x, y), ch in px.items():
        q = foot[0] + x, foot[1] - y
        if not (0 <= q[0] < size[0] and 0 <= q[1] < size[1]):
            raise SystemExit(f'it is cut off: {q} in {size}')
        put[q] = (*(pal[ch] if isinstance(ch, str) else ch), 255)
    return im


def outlined(px, ink='o', diagonal=False):
    near = [(1, 0), (-1, 0), (0, 1), (0, -1)] + ([(1, 1), (-1, 1), (1, -1), (-1, -1)] if diagonal else [])
    for x, y in {(x + i, y + j) for x, y in px for i, j in near} - set(px):
        px[x, y] = ink
    return px


# ---- letters: one hand has cut them all, at whatever size
def cut(ch, a, b, s, t=None):
    """Whether a place is on this letter, half as wide as a, half as high as b, its strokes s wide (and t high)."""
    t = t or s

    def f(u, v):
        if abs(u) > a or abs(v) > b:
            return False
        if ch == 'N':
            return abs(u) > a - s or abs(u + (a - s / 2) * v / b) < .66 * s
        if ch == 'O':
            return (abs(u) / a) ** 2.6 + (abs(v) / b) ** 2.6 <= 1 and (abs(u) / (a - s)) ** 2.3 + (abs(v) / (b - t)) ** 2.3 > 1
        return u < -a + s or abs(v) > b - .92 * t and u < a * .96 or abs(v) < .46 * t and u < a * .68
    return f


def faces(ch, a, b, s, tilt=0.0, t=None):
    f, c, d = cut(ch, a, b, s, t), math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    n = math.ceil(max(a, b)) + 3
    return {(x, y) for x in range(-n, n) for y in range(-n, n) if f((x + .5) * c + (y + .5) * d, -(x + .5) * d + (y + .5) * c)}


def carved(face, side, seed=0, up=False, crack=()):
    """Its face, lit from the left above, and the side of it that one sees: below, as it lies or flies, or above it, as it stands."""
    px = {}
    for x, y in face:
        for d in range(1, side + 1):
            q = (x, y + d) if up else (x, y - d)
            if q not in face:
                px[q] = ('F' if d > side - 2 else 'S') if up else 'S' if d <= side // 2 else 's'
    wave = road.noise(seed + 50, 4)
    top = max(y for _, y in face)
    low = min(y for _, y in face)
    for x, y in face:
        lit = (x - 1, y) not in face or (x, y + 1) not in face
        dim = (x + 1, y) not in face or (x, y - 1) not in face
        k = (y - low) / max(1, top - low)
        px[x, y] = 'e' if lit and not (dim and (x - 1, y) not in face and (x, y + 1) in face) else 'd' if dim else 'F' if wave(x, y) + .5 * k > .95 else 'f'
    for x, y in crack:
        if (x, y) in face:
            px[x, y] = 'c'
            if px.get((x + 1, y)) in ('f', 'F'):
                px[x + 1, y] = 'e'
    return px


def cracks(seed, n, box, long=(9, 17)):
    """Lines of a break: n of them, from an edge inwards."""
    rnd, out_ = random.Random(seed), set()
    x0, y0, x1, y1 = box
    for _ in range(n):
        x, y = rnd.choice((x0, x1)), rnd.uniform(y0 + 4, y1 - 4)
        way = 1 if x == x0 else -1
        for _ in range(rnd.randrange(*long)):
            out_.add((round(x), round(y)))
            x += way * rnd.choice((.6, 1))
            y += rnd.choice((-1, -1, 0, 1))
    return out_


def word(row, i):
    ch, tilt = 'NOE'[i // 3], (14, 0, -14)[i % 3]
    face = faces(ch, 6.5 if ch != 'E' else 5.6, 7.5, 4.0, tilt)
    return paint((26, 28), outlined(carved(face, 3, i // 3)), (13, 12), (STONE, LIGHT)[row])


def chip(row, i):
    kind, a = i // 4, TAU * (i % 4) / 16 + i // 4
    shape = [((-4, -2), (1, -4), (4, 0), (0, 4)), ((-3, -3), (3, -2), (2, 3)), ((-2, -4), (2, -4), (3, 4), (-3, 3)), ((-3, 0), (0, -3), (3, 1), (-1, 3))][kind]
    pts = [(x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)) for x, y in shape]
    face = set()
    for x in range(-6, 6):
        for y in range(-6, 6):
            if all((q[0] - p[0]) * (y + .5 - p[1]) - (q[1] - p[1]) * (x + .5 - p[0]) >= 0 for p, q in zip(pts, pts[1:] + pts[:1])):
                face.add((x, y))
    return paint((12, 12), outlined(carved(face, 0)), (6, 6), (STONE, LIGHT)[row])


BROAD = 108, 128                                    # px from one letter to the next: five of them reach over the page's stage, and over the game's ground
COURSE = 16                                         # px: so high is a stone of it


def wall(row, i):
    """A letter as high as two men, built of stones, and as broad as a house."""
    ch, wide = 'NOE'[row % 3], BROAD[row // 3]
    size, foot = (132, 86), (66, 80)
    pal = LIGHT if i == 4 else STONE
    if i == 3:                                      # what is left of it
        rnd, px = random.Random(row), {}
        heap = []
        for n in range(34):
            x = rnd.uniform(-.42, .42) * wide
            heap.append((x, max(0, rnd.uniform(0, 15) * (1 - abs(x) / wide * 1.7)), rnd.uniform(3.0, 6.6), rnd.uniform(-.4, .4)))
        for n, (x, y, r, lean) in enumerate(sorted(heap, key=lambda q: -q[1])):
            face = {(u, v) for u in range(-64, 64) for v in range(0, 30) if abs(u + .5 - x + lean * (v - y)) + .85 * abs(v + .5 - y - r * .5) < r}
            px.update(outlined(carved(face, 2, n, up=True)) if face else {})
        return paint(size, {q: c for q, c in px.items() if -1 <= q[1]}, foot, pal)
    a, b, s = wide / 2 - 3, 32.0, wide * .22
    f = cut(ch, a, b, s, 17.0)
    face = {(x, y) for x in range(-66, 66) for y in range(0, 64) if f(x + .5, y + .5 - b)}
    broken = cracks(row * 7 + 3, (0, 7, 17, 0, 0)[i], (-round(a), 0, round(a), 63), (14, 34))
    px = carved(face, 8, row, up=True, crack=broken)
    for x, y in face:                               # stone upon stone
        course = y // COURSE
        joint = (x + 200 + 15 * (course % 2) + 4 * (course % 3)) % 31 == 0
        if (y % COURSE == 0 and y or joint) and px[x, y] not in 'e':
            px[x, y] = 'd'
        elif (y % COURSE == COURSE - 1 or (x - 1 + 200 + 15 * (course % 2) + 4 * (course % 3)) % 31 == 0) and px[x, y] == 'f':
            px[x, y] = 'F'
        if (x, y) in broken:
            px[x, y] = 'c'
    return paint(size, outlined(px), foot, pal)


def giant(row, i):
    """One that lies on the road, 76 px wide and as deep: one can stand in it."""
    ch, a, b, s = 'NO'[row], 38.0, 38.0 * FLAT, 19.0
    face = faces(ch, a, b, s, t=s * FLAT)
    at = 44, 28
    if i < 5:
        rim = {(x, y) for x, y in face if any(q not in face for q in ((x + 2, y), (x - 2, y), (x, y + 1), (x, y - 1)))}
        far, ring_, n = {}, set(face), 0
        while ring_:                                # how far each place is from its edge
            n += 1
            edge = {(x, y) for x, y in ring_ if any(q not in ring_ for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))}
            far.update({q: n for q in edge})
            ring_ -= edge
        k = min(4, i + 1) / 4
        px = {q: RED if i < 4 else WHITE for q in face if q in rim or (q[0] + q[1]) % 2 == 0 and far[q] <= n * k}
        return paint((88, 66), px, at)
    pal = LIGHT if i == 9 else STONE
    broken = max(0, i - 5) if i < 9 else 0
    px = carved(face, 8, row, crack=cracks(row + 4, 4 + 5 * broken, (-38, -23, 37, 23)) if broken else cracks(row + 4, 3, (-38, -23, 37, 23)) if i == 5 else ())
    outlined(px)
    if broken:                                      # it goes to dust: more and more of it is missing
        gone = road.noise(row + 70, 6)
        px = {(x, y): c for (x, y), c in px.items() if gone(x, y * 1.5) * .7 + BAYER[y % 4][x % 4] / 16 * .3 > (0, .36, .5, .63)[broken]}
    return paint((88, 66), px, at, pal)


# ---- the dwarf's tunnels
def shaft(i):
    """46 px wide with what lies round it, the hole itself 32 x 20."""
    px, rnd = {}, random.Random(6)
    wide = (.34, .66, .92, 1, 1, 1)[i]
    a, b = 16.5 * wide, 10.4 * wide
    for x in range(-22, 23):
        for y in range(-15, 16):
            d = math.hypot((x + .5) / a, (y + .5) / b)
            if d < 1:
                deep = (b * math.sqrt(max(0, 1 - ((x + .5) / a) ** 2)) - y)                                   # how far under its upper edge
                if i > 3:
                    k = d + .14 * math.sin(x * .9 + i)
                    px[x, y] = (255, 210, 126) if k < .3 and i == 5 else (246, 150, 56) if k < .52 else (180, 74, 34) if k < .74 else (92, 36, 40)
                    if deep < 5:
                        px[x, y] = (122, 60, 48) if (x // 5 + int(deep) // 3) % 2 else (90, 42, 42)
                else:
                    px[x, y] = (40, 33, 64) if deep < 2.5 else (28, 22, 46) if deep < 5 and (x // 5) % 2 else (18, 14, 30) if deep < 6 else (5, 4, 10)
    if i > 1:                                       # the ends of a ladder: one can go down there
        for side in (-5, 4):
            for y in range(-3, 14):
                px[side, y], px[side + 1, y] = (150, 116, 100), (92, 66, 70)
            px[side, 14] = px[side + 1, 14] = (186, 152, 130)
        for y in (1, 6, 11):
            for x in range(-3, 4):
                px[x, y] = (150, 116, 100) if y != 11 else (186, 152, 130)
                px[x, y - 1] = (70, 50, 58)
    stones = []
    for n in range(11):
        t = TAU * n / 11 + .2
        r = 1.12 + .1 * rnd.random()
        stones.append((a * r * math.cos(t), b * (r + .04) * math.sin(t), rnd.uniform(2.6, 4.0) * (.5 + .5 * wide), rnd.uniform(-.5, .5)))
    for x0, y0, r, lean in sorted(stones, key=lambda q: -q[1]):
        face = {(x, y) for x in range(-24, 24) for y in range(-16, 17) if abs(x + .5 - x0 + lean * (y - y0)) + 1.25 * abs(y + .5 - y0) < r + .5}
        px.update({q: c for q, c in outlined(carved(face, 1, n)).items() if -23 < q[0] < 23 and -16 <= q[1] <= 16} if face else {})
    return paint((48, 34), px, (24, 17), STONE)


def mound(i):
    px, rnd = {}, random.Random(3)
    high = (6, 9, 7)[i]
    for n in range(9):
        t = n / 8
        x0 = -11 + 22 * t + (i - 1) * .8 * (-1) ** n
        y0 = high * math.sin(math.pi * t) ** .8 + rnd.uniform(-1, 1) - 1
        r = rnd.uniform(3.4, 5.0)
        face = {(x, y) for x in range(-14, 14) for y in range(-4, 16) if abs(x + .5 - x0) + 1.1 * abs(y + .5 - y0) < r}
        px.update(outlined(carved(face, 2, n)) if face else {})
    return paint((30, 22), {q: c for q, c in px.items() if -5 <= q[1] <= 16 and -15 <= q[0] < 15}, (15, 16), STONE)


# ---- a road that breaks up
def rock(i):
    """A stone of it, torn out; at four turns."""
    kind, a = i // 4, TAU * (i % 4) / 16 + i // 4
    shape = [((-7, -4), (0, -7.4), (7.4, -2), (5, 5), (-4, 7)), ((-6, -6), (5, -5), (8, 2), (1, 7.4), (-7, 3)), ((-8, -1), (-2, -7), (6, -6), (7, 3), (-1, 6))][kind]
    pts = [(x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)) for x, y in shape]
    face = {(x, y) for x in range(-11, 11) for y in range(-10, 11) if all((q[0] - p[0]) * (y + .5 - p[1]) - (q[1] - p[1]) * (x + .5 - p[0]) >= 0 for p, q in zip(pts, pts[1:] + pts[:1]))}
    return paint((22, 22), {q: c for q, c in outlined(carved({(x, y + 1) for x, y in face}, 3, i)).items() if -11 <= q[0] < 11 and -11 < q[1] <= 11}, (11, 11), STONE)


BREAKS = (76, 62, 38, 40, 26, 11, 9), (188, 138, 94, 88, 74, 20, 22)                                         # its cell, its middle, and in px: how far over the ground, how big a stone, how high it leaps


def breaks(k, i):
    """Along the lines that were in it: stone by stone it leaps, those further out later, and between them it is dark. They fall back into their places; the cracks stay for a while."""
    w, h, cx, cy, far, size, jump = BREAKS[k]
    px, cells = {}, {}
    deep = math.ceil(far * FLAT)
    for y in range(cy - deep - 10, cy + deep + 11):
        for x in range(cx - far - 12, cx + far + 12):
            piece, gap = splits(x + .5 - cx + 400, (y + .5 - cy) / FLAT + 400, size, size, 3 + k)
            cells.setdefault(piece, []).append((x, y, gap))
    slabs, open_ = [], set()
    for piece, all_ in cells.items():
        mx, my = sum(q[0] for q in all_) / len(all_) - cx, (sum(q[1] for q in all_) / len(all_) - cy) / FLAT
        r = math.hypot(mx, my) / far
        if r > .9:
            continue
        t = i + .6 - 2.3 * r                        # (its own time)
        up = jump * (.7 + .7 * mess(*piece, 31)) * math.sin(math.pi * min(1, max(0, t / 4.8))) * (.3 + .8 * math.sin(math.pi * .85 * r))
        if t > 0:
            slabs.append((my, mx, all_, up, t))
        if up > 1:
            open_ |= {(x, y) for x, y, _ in all_}
    for x, y in open_:                              # what is under it
        near_ = any((x + a, y + b) not in open_ for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        px[x, y] = ('e' if i < 1 else 'F' if i < 3 else 'd') if near_ else 'n'
    for my, mx, all_, up, t in sorted(slabs, key=lambda q: q[0]):
        if up <= 1:                                 # it lies there again, a little askew
            for x, y, gap in all_:
                if gap < (1.5 if i < 7 else 1.0) and (i < 8 or mess(x // 2, y // 2, 7) < (.62, .3)[min(1, i - 8)]):
                    px[x, y] = 'n'
                elif gap < 2.5 and mess(x // 4, y // 3, 2) < (.55 if i < 8 else .2):
                    px[x, y] = 'd' if (x - cx - mx) + (y - cy - my * FLAT) < 0 else 'S'
            continue
        d = math.hypot(mx, my) or 1
        lean = up * .9 / size * (1 if t < 3 else .5)
        own, top = {(x, y) for x, y, gap in all_ if gap > 1.4}, set()

        def lifted(x, y):                           # (its inner edge goes up first)
            return y - math.floor(up - lean * ((x - cx - mx) * mx + ((y - cy) / FLAT - my) * my) / d + .5)
        for x, y in own:
            to = lifted(x, y)
            top |= {(x, q) for q in range(to, max(to + 1, lifted(x, y + 1) if (x, y + 1) in own else 0))}
        rows_ = {}
        for x, y in top:
            rows_.setdefault(x, []).append(y)
        for x, ys in rows_.items():                 # how thick it is
            for q in range(1, (4, 6)[k]):
                px[x, max(ys) + q] = 'o' if q == (3, 5)[k] else 's'
        face = 'f' if mx * .6 + my * .8 > 0 else 'd'                                                         # (tipped towards the light, or away from it)
        edge_on = sum(max(ys) - min(ys) + 1 for ys in rows_.values()) < 3.4 * len(rows_)
        for x, ys in rows_.items():
            for y in range(min(ys), max(ys) + 1):
                px[x, y] = 'e' if y == min(ys) or (x - 1) not in rows_ and not edge_on else 'S' if edge_on or y == max(ys) or (x + 1) not in rows_ else face
    rnd = random.Random(9 + k)
    many = (14, 34)[k]
    for n in range(many):                           # crumbs of it
        a, v, high = TAU * (n + rnd.random() * .7) / many, rnd.uniform(.08, .2) * far, rnd.uniform(6, 11) * (.7, 1.05)[k]
        t, b = i + .5, rnd.choice((1, 2, 2, 3))
        x, y, z = v * t * math.cos(a), v * t * math.sin(a), high * t - 1.5 * t * t
        if z < 0 or math.hypot(x, y) > far * 1.1:
            continue
        for q in range(b):
            for p in range(b):
                px[round(cx + x) + p, round(cy + FLAT * y - z) + q] = 'e' if q == 0 else 'd'
    im = Image.new('RGBA', (w, h))
    put, pal = im.load(), {**STONE, 'n': (6, 5, 12)}
    for (x, y), ch in px.items():
        if 0 <= x < w and 0 <= y < h:
            put[x, y] = (*pal[ch], 255)
    return im


# ---- the queen's marsh
REED = {'o': (6, 18, 22), '1': (18, 54, 44), '2': (34, 88, 60), '3': (70, 126, 74), '4': (128, 170, 92), 'b': (72, 44, 30), 'B': (122, 78, 46), 'w': (92, 140, 146)}


def reed(i):
    px, rnd = {}, random.Random(12)
    stems = [(-13.0 + 4.35 * n, (17, 27, 22, 33, 25, 31, 20)[n], (n - 3) * .9 + rnd.uniform(-.8, .8), n % 2 == 1) for n in range(7)] + [(-10.4 + 5.2 * n, (13, 18, 15, 12, 16)[n], (n - 2) * 1.2, False) for n in range(5)]
    for x0, high, lean, cob in stems[::-1]:
        sway = (0, 1.6, -1.4, 7.5, 0)[i]
        if i == 4:
            high = 5 + (x0 * 7 % 3)
        n = int(high)
        for k in range(n):
            t = k / high
            x = x0 + lean * t + sway * t * t * (1 if i != 3 else 1.1)
            y = k * (1 if i != 3 else .84)
            q = round(x), round(y)
            px[q] = '1' if t < .3 else '2' if t < .75 else '3'
            px[q[0] - 1, q[1]] = '2' if t < .3 else '3' if t < .75 else '4'
        if i != 4 and cob:                          # a reedmace
            for k in range(6):
                for d in (0, 1):
                    px[q[0] - d, q[1] - 1 - k] = 'B' if d else 'b'
        if i == 4:
            px[q[0], q[1] + 1] = px[q[0] - 1, q[1] + 1] = '4'
    outlined(px)
    for x in range(-12, 12):                        # it stands in water
        for y in (-1, -2):
            if (x + y * 3) % 7 < 4 and abs(x) < 12 + 2 * y:
                px[x, y] = 'w'
    return paint((48, 42), px, (20, 38), REED)


WATER = (8, 24, 38), (14, 44, 60), (24, 74, 92), (46, 118, 132), (112, 188, 190), (226, 250, 244)


ENDS = 7                                            # px: so soon it falls away beside a clump of reeds. Any longer, and the still water behind them can't be seen


def wave(row, i, high=48):
    """A wall of water that runs across the land. Its front is on the right; one tile stands on the other."""
    f, part = i % 4, i // 4 + (high < 48)
    im = Image.new('RGBA', (96, high))
    put = im.load()
    for y in range(high):
        q = TAU * y / 48
        a = TAU * f / 4
        crest = 70 + 3.0 * math.sin(q + a) + 1.7 * math.sin(3 * q - a + 1) + .8 * math.sin(7 * q + a)
        back = 11 + 4.8 * math.sin(q - a) + 2.4 * math.sin(4 * q + a) + 1.4 * math.sin(9 * q - a)
        front = 88 + 2.6 * math.sin(2 * q + a) + 1.4 * math.sin(7 * q - a)
        if part:                                    # an end of it: it falls away there
            k = (y + .5 - (16 - ENDS)) / ENDS if part == 1 else 1 - (y + .5) / ENDS
            if k <= 0:
                continue
            r = math.sqrt(max(0, 1 - (1 - k) ** 2))
            mid = 58
            crest, back, front = mid + (crest - mid) * r, mid + (back - mid) * r, mid + (front - mid) * r
        for x in range(96):
            if x < back or x > front:
                continue
            t = (x - back) / max(1, crest - back)
            if x >= crest:                          # its hollow front
                d = (x - crest) / max(1, front - crest)
                c = 5 if d < .17 else 1 if d < .5 else 2 if d < .7 else 3 if d < .82 else 5 if (x + y + f) % 3 else 4
            else:
                stripe = math.sin(TAU * (t * 4.6 - f / 4) + 1.7 * math.sin(2 * q) + 1.0 * math.sin(5 * q + 1) + .6 * math.sin(3 * q + 9 * t))
                c = 5 if t > .93 or t < .04 and (y + f) % 3 else 4 if t > .86 or stripe > .9 else 3 if stripe > .5 and t > .2 or t > .78 else 2 if t > .1 else 3
                if c == 2 and stripe < -.72 and .15 < t < .75:
                    c = 1
            if part and (r < .5 or x - back < 1.5 or front - x < 1.5):
                c = 5 if (x + y) % 3 else 4
            put[x if row == 0 else 95 - x, y] = (*WATER[c], 255)
    return im


def foam(i):
    px, rnd = {}, random.Random(2)
    for n in range(15):
        a = math.pi * (.08 + .84 * n / 14)
        v = rnd.uniform(.6, 1.0)
        x = math.cos(a) * 13 * v * (.3 + .2 * i)
        y = math.sin(a) * 21 * v * ((i + 1) / 3) * (1 - .17 * (i + 1)) * 1.5
        r = (3.4, 3.6, 3.0, 2.0, 1.2)[i] * rnd.uniform(.7, 1.1)
        for u in range(-15, 15):
            for w in range(-3, 23):
                d = math.hypot(u + .5 - x, w + .5 - y)
                if d < r:
                    px[u, w] = WATER[5] if (u - x) * -.6 + (w - y) * .8 > -.3 * r else WATER[4] if d < r * .8 else WATER[3]
    return paint((32, 30), px, (16, 24))


# ---- the chief's border
COLD = (30, 16, 52), (74, 36, 108), (134, 66, 160), (206, 112, 190), (255, 206, 226)


def border(i):
    """A flame of it. It is no fire that warms."""
    px = {}
    for x in range(-8, 9):
        for y in range(-2, 27):
            t = max(0, y) / 25
            mid = 2.2 * math.sin(TAU * (t * .9 - i / 4)) * t
            half = 6.6 * (1 - t) ** .75 * (1 + .16 * math.sin(TAU * (t * 2.2 - i / 4)))
            lick = 3.0 * (1 - abs(t - .42) / .3) if .12 < t < .72 else 0
            side = (-1 if i % 2 else 1)
            d = abs(x + .5 - mid) / max(.1, half) if t < 1 else 9
            e = abs(x + .5 - mid - side * 5.2) / max(.1, lick) if lick > .3 else 9
            k = min(d, e + .25)
            if k < 1 and (y >= 0 or abs(x) < 6):
                heat = k + .75 * t
                px[x, y] = COLD[4] if heat < .3 else COLD[3] if heat < .58 else COLD[2] if heat < .86 else COLD[1]
    return paint((18, 32), outlined(px, COLD[0]), (9, 28))


WOOD = {'o': (13, 9, 22), 'a': (46, 32, 52), 'b': (76, 54, 72), 'c': (112, 84, 96), 'r': (112, 38, 70), 'R': (168, 62, 92), 'w': (196, 186, 214), 'W': (140, 128, 170)}


def post(i):
    """A boundary post: a pole, a wolf's skull, a red cloth."""
    px = {}
    if i == 0:
        for y in range(0, 36):
            for x in range(-1, 2):
                px[x, y] = 'abc'[1 - x] if y < 35 else 'c'
        for y, half in ((27, 4), (26, 5), (25, 5), (24, 4), (23, 3), (22, 2), (21, 2), (20, 1)):               # it looks at us
            for x in range(-half, half + 1):
                px[x, y] = 'w' if x < half - 1 else 'W'
        for x in (-3, -2, 2, 3):
            px[x, 25] = px[x, 24] = 'o'
        for side in (-1, 1):
            px[side * 5, 29] = px[side * 4, 28] = px[side * 5, 28] = 'w'
        for y in range(6, 19):
            for x in range(2, 7 - (y < 9) * 1 + (y % 5 == 0)):
                px[x, y] = 'R' if x < 5 else 'r'
        for x in range(-2, 4):
            px[x, 18] = 'r'
    else:
        for k in range(17):
            x, y = -8 + k, round(1 + .26 * k)
            for d in range(3):
                px[x, y + d] = 'abc'[d]
        for x in range(-2, 3):
            for y in range(0, 6):
                px[x, y] = 'abc'[min(2, x + 2)]
        px[-1, 6] = px[1, 7] = 'c'
        px[1, 6] = 'b'
    return paint((18, 42), {q: c for q, c in outlined(px).items() if q[1] >= -1 and -9 <= q[0] < 9}, (9, 39), WOOD)


# ---- six lights
RAMP = {'dwarf': ((106, 20, 8), (200, 52, 16), (255, 122, 36), (255, 210, 122)), 'orc': ((28, 76, 128), (63, 148, 204), (134, 212, 244), (228, 251, 255)), 'queen': ((14, 90, 88), (34, 164, 154), (111, 232, 212), (220, 255, 244)),
        'chief': ((122, 52, 16), (214, 104, 38), (255, 166, 84), (255, 232, 180)), 'king': ((138, 74, 20), (224, 144, 48), (255, 208, 96), (255, 244, 192)), 'elf': ((86, 98, 140), (150, 166, 206), (212, 224, 246), (255, 255, 255))}
IRON = {'o': (8, 6, 16), '1': (24, 20, 42), '2': (42, 36, 68), '3': (70, 61, 106), '4': (112, 100, 154), 'g': (24, 18, 44), 'h': (40, 30, 70)}


def lamp(row, i):
    r = RAMP[SIX[row]]
    px = {}
    for y in range(0, 13):
        for x in (-1, 0):
            px[x, y] = '3' if x < 0 else '1'
    for x in range(-4, 4):
        px[x, 0] = '2' if x < 1 else '1'
        px[x, 1] = '3' if x < 0 else '2'
    for y in range(13, 23):
        for x in range(-4, 4):
            px[x, y] = '3' if x == -4 else '1' if x == 3 else ('h' if y > 17 else 'g') if not i else r[0]
    for x in range(-5, 5):
        px[x, 12] = px[x, 23] = '3' if x < 1 else '2'
    for y, half in ((24, 4), (25, 2), (26, 1)):
        for x in range(-half, half):
            px[x, y] = '4' if x < -half + 2 else '2'
    if i:
        tall, lean = (6.4, 7.4, 6.8)[i - 1], (0, .7, -.6)[i - 1]
        for x in range(-3, 3):
            for y in range(13, 23):
                t = (y - 13) / tall
                w = 3.1 * max(0, 1 - t) ** .6
                d = abs(x + .5 - lean * t)
                px[x, y] = r[3] if d < w - 1.4 and t < .6 else r[2] if d < w else r[1] if d < w + 1.3 and t < 1.2 else r[0]
    return paint((16, 30), outlined(px), (8, 27), IRON)


def disc(size, r, tones, deep, heart=.0, seed=1):
    """Light on the ground: so far it is that tone, and at its edge it thins out in a checker."""
    im = Image.new('RGBA', size)
    put = im.load()
    for y in range(size[1]):
        for x in range(size[0]):
            d = math.hypot(x + .5 - size[0] / 2, (y + .5 - size[1] / 2) / FLAT) / r
            b = (BAYER[y % 4][x % 4] + .5) / 16
            if d < 1 and (1 - d) * deep > b:
                k = 1 - d + heart
                put[x, y] = (*tones[min(len(tones) - 1, int(k * len(tones) * .8 + b * .7))], 255)
    return im


def glow(row, i):
    r = ((158, 72, 14), (246, 132, 30)) if row == 0 else RAMP[SIX[row]]             # (his red would look like a mark that warns)
    return disc((60, 38), 29, [tuple(int(v * .5) for v in r[0]), tuple(int(v * .72) for v in r[0]), r[0], tuple((a + b) // 2 for a, b in zip(r[0], r[1])), r[1]], .95)


def lantern(row, i):
    """One of paper, as they let them go: a flame, and a belly round it."""
    r = RAMP[SIX[row]]
    size, f = i // 2, i % 2
    high, wide = ((20, 7.6), (13, 5.0), (8, 3.0))[size]
    px = {}
    for y in range(high):
        t = y / (high - 1)
        half = wide * (.66 + .34 * math.sin(math.pi * min(1, t * 1.05 + .1)) ** .8) * (1 if t < .88 else .8)
        for x in range(-9, 9):
            u = (x + .5) / half
            if abs(u) < 1:
                heat = 1.15 - t - .5 * abs(u) - .12 * f
                c = r[3] if heat > .72 else r[2] if heat > .3 else r[1] if heat > -.08 else r[0]
                if size < 2 and abs(abs(u) - .5) < .5 / half:
                    c = r[max(0, r.index(c) - 1)]
                px[x, y] = c
    for x in range(-round(wide * .5), round(wide * .5)):
        px[x, -1] = r[0]
        if size == 0 and abs(x) < 2:
            px[x, 0] = (255, 255, 255)
    return paint((22, 28), outlined(px, tuple(int(v * .4) for v in r[0])), (11, 24 - 3 * size))


GOLD = (64, 40, 34), (120, 74, 38), (190, 122, 46), (244, 190, 84), (255, 236, 160), (255, 252, 226)


def light(i):
    if i < 4:
        r = (27, 48, 58, 62)[i]
        im = disc((128, 84), r, GOLD[(2, 1, 1, 0)[i]:], (2.4, 1.8, 1.0, .5)[i], (.5, .35, .1, 0)[i])
        put = im.load()
        ring_ = r * (.9, .96, .98, 1)[i]
        for a in range(1080):                       # and its rim runs out
            for w in ((0, -1, -2), (0, -1), (0,), ())[i]:
                x, y = 64 + (ring_ + w) * math.cos(math.radians(a / 3)), 42 + (ring_ + w) * FLAT * math.sin(math.radians(a / 3))
                if 0 <= x < 128 and 0 <= y < 84:
                    put[int(x), int(y)] = (*GOLD[5 if i < 2 else 4], 255)
        return im
    return disc((128, 84), 43 + (i == 5), GOLD[:5], 1.0, .04 * (i == 5))


def spark(row, i):
    r = RAMP[SIX[row]]
    px, long = {}, (5, 3, 1)[i]
    for k in range(-long, long + 1):
        c = r[3] if abs(k) < 2 else r[2] if abs(k) < 4 else r[1]
        px[k, 0] = px[0, k] = c
    if i == 0:
        for x, y in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
            px[x, y] = r[2]
    return paint((11, 11), px, (5, 5))


def seat(row, i):
    from .seat import picture
    return picture(SIX[row], None if i == 0 else (i - 1) % 5, i > 5)


# ---- the sheets: (rows, columns, how each is drawn)
SHEETS = {
    'seat': (6, 11, seat),
    'road': (1, 3, lambda row, i: road.ground(('night', 'marsh', 'noon')[i]).convert('RGBA')),
    'dome': (5, 1, lambda row, i: road.dome(row)),
    'word': (2, 9, word),
    'chip': (2, 16, chip),
    'wall': (6, 5, wall),
    'giant': (2, 10, giant),
    'shaft': (1, 6, lambda row, i: shaft(i)),
    'mound': (1, 3, lambda row, i: mound(i)),
    'reed': (1, 5, lambda row, i: reed(i)),
    'wave': (2, 4, wave),
    'crest': (2, 8, lambda row, i: wave(row, i, 16)),
    'foam': (1, 5, lambda row, i: foam(i)),
    'border': (1, 4, lambda row, i: border(i)),
    'post': (1, 2, lambda row, i: post(i)),
    'lamp': (6, 4, lamp),
    'glow': (6, 1, glow),
    'lantern': (6, 6, lantern),
    'light': (1, 6, lambda row, i: light(i)),
    'spark': (6, 3, spark),
    'rock': (1, 12, lambda row, i: rock(i)),
    'crash': (1, 10, lambda row, i: breaks(0, i)),
    'quake': (1, 10, lambda row, i: breaks(1, i)),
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
        path = out('sprites', 'enemies', f'hollow-vanguard-{name}.png')
        sheet.save(path, optimize=True)
        print(os.path.basename(path), sheet.size, 'cell', (w, h), os.path.getsize(path) // 1024, 'KB')


if __name__ == '__main__':
    build(sys.argv[1:] or list(SHEETS))
