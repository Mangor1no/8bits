"""What the Sandshade Scorpion's fight is played with, for the game (game/scripts/actors/sandshade.gd, dunes.gd) and the preview page (page/js/combat-scorpion.js). Sand is its
element; where its hot sting or its burning glass meets the sand, that turns to glass, and glass is Lio's:

    sprites/enemies/sandshade-scorpion-glass.png    glass that lies in the sand, in cells of 72 x 48, its middle at (36, 24): how it cools (5), cold (1), cracked (1), and how the
                                                    sand covers it (3); a row for each layer (its rim, its inside within the bevel, what shines on it, all of its inside with the bevel), for
                                                    two sheets. All rims are drawn first, then all bevels, then all insides, then the shine: so pieces that lie over one another are one
    sprites/enemies/sandshade-scorpion-lake.png     the same as large as a sting melts it, in cells of 168 x 104, its middle at (84, 52)
    sprites/enemies/sandshade-scorpion-splash.png   molten glass that splashes up round the sting, in cells of 96 x 88, its foot at (48, 64), seven drawings
    sprites/enemies/sandshade-scorpion-melt.png     the same where all of the red ring melts, in cells of 208 x 168, its foot at (104, 118), eight drawings
    sprites/enemies/sandshade-scorpion-gob.png      a drop of it as it flies, in cells of 28 x 28, its middle at (14, 14), a loop of 4
    sprites/enemies/sandshade-scorpion-gust.png     the sand before a pincer as it shuts, one crescent that runs out as far as that reaches, in cells of 300 x 176, its feet at (150, 94):
                                                    six drawings; for each of the eight ways it looks its right one and its left one (35 degrees beside that)
    sprites/enemies/sandshade-scorpion-clap.png     and before both, in cells of 340 x 196, its feet at (170, 104): eight ways, six drawings
    sprites/enemies/sandshade-scorpion-burst.png    sand thrown up, in cells of 144 x 120, its foot at (72, 90): two sizes, eight drawings
    sprites/enemies/sandshade-scorpion-puff.png     dust, in cells of 36 x 36, its middle at (18, 18): four sizes, six drawings that roll on
    sprites/enemies/sandshade-scorpion-ridge.png    the sand over its back as it runs below, in cells of 104 x 80, its foot at (52, 46): eight ways, from the right clockwise, a loop of 4
    sprites/enemies/sandshade-scorpion-shade.png    itself, as one sees it through the glass: in cells of 176 x 136, its foot at (88, 92): eight ways, a loop of 4
    sprites/enemies/sandshade-scorpion-hole.png     where it went in or came out, in cells of 112 x 64, its middle at (56, 30): how it fills again, five drawings
    sprites/enemies/sandshade-scorpion-pit.png      the funnel, in cells of 208 x 116, its middle at (104, 56): it opens (3), and it runs (a loop of 6)
    sprites/enemies/sandshade-scorpion-wave.png     the ring of sand that bursts out of it, over all that is seen, in cells of 640 x 271, its middle at (320, 137): 22 drawings (WAVE)
    sprites/enemies/sandshade-scorpion-shard.png    a splinter of glass, in cells of 14 x 14: four of them; they turn (4), and lie there (2)
    sprites/enemies/sandshade-scorpion-spot.png     where the sun burns, in cells of 104 x 64, its middle at (52, 34), a loop of 4
    sprites/enemies/sandshade-scorpion-word.png     what one hears, letter by letter (WORD), in cells of 22 x 26, its foot at (11, 20), two drawings each
    sprites/enemies/sandshade-scorpion-desert.png   all of the desert that is seen, 800 x 400 (lib/wide.py): the sky and its sun, table mountains, rocks, dunes
    sprites/enemies/sandshade-scorpion-sand.png     what is fought on, 400 x 304 of it, and the same all trodden
    sprites/enemies/sandshade-scorpion-caps.png     the two columns as the desert has them, in cells of 19 x 33

    python3 -m handdrawn.scorpion.things [name ...]
"""
import math
import os
import random
import sys
from concurrent.futures import ProcessPoolExecutor

from PIL import Image

from builders.common import out
from handdrawn.troll.things import LETTERS as FAT
from handdrawn.troll.things import oval
from lib.pen import Canvas, Part, compose, curve, flat, lick, ribbon
from lib.wide import FOOT, HIGH, LEFT, RIGHT, X0, Y0, darker
from lib.wide import WIDE as ACROSS

from . import drawing
from .palette import DARK, PAL
from .poses import poses
from .skeleton import DEPTH
from .views import DRAW, VIEWS

TAU = math.tau
MIDDLE = 170                                        # the row of the arena's middle
RIM = 14                                            # px of canvas round a cell, so that the pen has room at its edges
WAYS = ['side', 'down-side', 'down', 'down-side-left', 'side-left', 'up-side-left', 'up', 'up-side']                  # from the right clockwise
SAND = {'S': (104, 70, 88), 'T': (134, 94, 103), 'U': (161, 119, 117), 'V': (186, 144, 130), 'W': (205, 167, 146), 'X': (227, 196, 167), 'Y': (247, 227, 198)}            # the desert, calmer than it is
INK = {**PAL, **SAND}
PANE = {**PAL, 'a': (56, 64, 88), 'b': (84, 100, 124), 'c': (108, 126, 150), 'd': (144, 166, 186), 'e': (190, 208, 218), 'f': (228, 240, 242), 'g': (250, 254, 255),
        'p': (112, 78, 98), 'q': (92, 46, 64)}      # glass that has cooled: smoky, and lighter than itself, or it can't be told from what it stands on
SHADE = {**DARK, 'Y': 'W', 'X': 'V', 'W': 'U', 'V': 'T', 'U': 'S', 'T': 'S', 'S': 'O'}


def clamp(x, a, b):
    return max(a, min(b, x))


def near(x):
    return math.floor(x + .5)


def room(w, h, x, y):
    return Canvas(w + 2 * RIM, h + 2 * RIM, x + RIM, y + RIM)


def cell(cv, parts, least=()):
    parts = [p for p in parts if p.mask.getbbox()]
    im = flat(compose(parts, SHADE, least=least), INK) if parts else Image.new('RGBA', (cv.w, cv.h))
    x0, y0, x1, y1 = im.getbbox() or (RIM, RIM, RIM, RIM)
    if min(x0, y0) < RIM or x1 > cv.w - RIM or y1 > cv.h - RIM:
        raise SystemExit(f'it is cut off: {x0 - RIM, y0 - RIM, x1 - RIM, y1 - RIM} in {cv.w - 2 * RIM, cv.h - 2 * RIM}')
    return im.crop((RIM, RIM, cv.w - RIM, cv.h - RIM))


def dots(im, ox, oy, pts):
    """Grains, by the pixel: (x, z up, tone, how big)"""
    px = im.load()
    for x, z, ch, n in pts:
        for a in range(n):
            for b in range(n):
                X, Y = near(ox + x) + a, near(oy - z) + b
                if 0 <= X < im.width and 0 <= Y < im.height:
                    px[X, Y] = (*INK[ch], 255)
    return im


# ---- glass that lies in the sand: it cools from its edge inwards
PIECES = [(26, 13, 1.0), (26, 13, 4.1)]             # how broad, how deep, which one
HEAT = ['IHG', 'IHF', 'HGF', 'GFE', 'EDD']          # its middle, its body, its edge


def inside(x, y, rx, ry, seed, rag=0.0):
    a = math.atan2(y / ry, x / rx)
    r = 1 + .028 * math.sin(3 * a + seed) + .03 * math.sin(5 * a + 2.3 * seed)
    if rag:
        r += rag * (math.sin(7 * a + seed) * .6 + math.sin(12 * a + 2 * seed) * .5)
    return math.hypot(x / rx, y / ry) <= r


CRACKS = [[(-3, 1), (-9, -3), (-15, -2), (-23, -6)], [(-3, 1), (2, -5), (0, -8), (4, -12)], [(-3, 1), (7, 0), (12, 4), (22, 3)], [(-3, 1), (-6, 6), (-3, 9), (-6, 12)], [(-9, -3), (-12, 3), (-19, 5)],
          [(7, 0), (12, -4), (18, -5)], [(7, 0), (8, 6), (13, 9)]]


def glass(kind, layer, i):
    im = Image.new('RGBA', (72, 48))
    px = im.load()
    rx, ry, seed = PIECES[kind]
    k = {0: .7, 7: .82, 8: .58, 9: .3}.get(i, 1)      # it spreads; and later the sand comes over it
    rag = .13 if i > 6 else 0
    def has(x, y, more=0.0, down=0.0):
        return inside(x, y - down, rx * k + more, ry * k + more * .8, seed, rag)
    def bevel(x, y):
        if not has(x, y - 1.2, -1.2) and x < rx * .3:
            return 'e' if x < -rx * .12 else 'd'                    # the light on its upper edge
        return 'p' if not has(x, y, -2.6, -1.6) and y > 0 else None
    lines = set()
    if i == 6:
        for line in CRACKS:
            for (ax, ay), (bx, by) in zip(line, line[1:]):
                n = max(abs(bx - ax), abs(by - ay))
                lines |= {(near(ax + (bx - ax) * q / n), near(ay + (by - ay) * q / n)) for q in range(n + 1)}
    for Y in range(48):
        for X in range(72):
            x, y = X + .5 - 36, Y + .5 - 24
            c = None
            if layer == 0:                          # its rim: a line in the sand, and below it how thick it is
                if has(x, y, 1.4) or has(x, y, 1.2, 1.6):
                    c = 'E' if i < 2 else 'D' if i < 4 else 'O' if not has(x, y, .4, 1.2) or y < 0 else 'q'
                elif i < 5 and has(x, y, 3.4) and (X + Y) % 2:
                    c = 'T'                         # it has scorched the sand
            elif layer == 1:
                if has(x, y):
                    if i < 5:
                        heart, body, edge = HEAT[i]
                        c = heart if has(x * 1.9, y * 1.9) else body if has(x * 1.25, y * 1.25) else edge
                    elif has(x, y, -1.2) and not bevel(x, y):
                        c = 'b'
            elif layer == 3:
                if i > 4 and has(x, y):
                    c = has(x, y, -1.2) and bevel(x, y) or 'b'
            elif has(x, y, -1.2) and i > 4:
                u = x + 1.6 * y + (3 if kind % 2 else 0)            # the sky stands in it, in bars, as on its plates; and the desert, at its lower edge
                if has(x, y, -2.4) and (has(x, y, -2.6, -1.6) or y <= 0):
                    c = 'd' if -20 < u < -15.6 else 'c' if -22.5 < u < -13 or 5 < u < 9.5 else None
                if (X - 36, Y - 24) in ((-13, -6), (-12, -6), (-13, -5), (-14, -6), (-13, -7)):
                    c = 'g' if (X - 36, Y - 24) == (-13, -6) else 'f'
                if (X - 36, Y - 24) in lines and has(x, y, -1.4):
                    c = 'g'
                elif (X - 36, Y - 25) in lines and has(x, y, -1.4):
                    c = 'a'
            if c:
                px[X, Y] = (*(PANE if i > 4 else INK)[c], 255)
            if i in (7, 8) and layer == 2 and has(x, y, -1) and (X * 7 + Y * 11 + X * Y % 5) % 9 == 0:
                px[X, Y] = (*INK['V'], 255)
    return im


LAKE = (73, 36.5)                                   # as broad and as deep as what a sting melts
BARS = [(-66, -52, 'c'), (-62, -56, 'd'), (-30, -25, 'c'), (-4, 13, 'c'), (1, 8, 'd'), (44, 50, 'c'), (70, 88, 'c'), (75, 82, 'd')]             # the sky that stands in it
SPLIT = [[(-14, -4), (-26, -9), (-38, -8), (-52, -15), (-64, -12)], [(-14, -4), (-6, -13), (-9, -21), (-1, -32)], [(-14, -4), (4, -2), (17, 5), (34, 4), (52, 12), (66, 9)], [(-14, -4), (-19, 9), (-12, 18), (-20, 32)],
         [(-26, -9), (-34, 3), (-50, 6), (-62, 16)], [(-34, 3), (-40, 17), (-36, 26)], [(17, 5), (24, -9), (40, -14), (50, -24)], [(17, 5), (19, 17), (30, 24), (32, 32)], [(24, -9), (20, -20), (26, -31)], [(34, 4), (46, -4), (64, -6)]]


def lobed(x, y, rx, ry, rag=0.0):
    a = math.atan2(y / ry, x / rx)
    r = .955 + .036 * math.sin(2 * a + .7) + .032 * math.sin(3 * a + 2.2) + .022 * math.sin(5 * a + 4) + .012 * math.sin(8 * a + 1)
    if rag:
        r += rag * (math.sin(9 * a + 1) * .6 + math.sin(16 * a + 2) * .5)
    return math.hypot(x / rx, y / ry) <= r


def _plates():
    """The skin it gets as it cools: places that go dark, and between them it still glows."""
    rnd = random.Random(5)
    return [((c + .5 * (r % 2) + rnd.uniform(-.3, .3)) * 25, (r + rnd.uniform(-.28, .28)) * 11.5) for r in range(-4, 5) for c in range(-4, 5)]


SKIN = _plates()


def lake(layer, i):
    im = Image.new('RGBA', (168, 104))
    px = im.load()
    rx, ry = LAKE
    k = {0: .74, 7: .84, 8: .6, 9: .32}.get(i, 1)
    rag = .1 if i > 6 else 0

    def has(x, y, more=0.0, down=0.0):
        return lobed(x, y - down, rx * k + more, ry * k + more * .7, rag)

    def bevel(x, y):
        if not has(x, y - 1.4, -1.4) and x < rx * .3:
            return 'e' if x < -rx * .1 else 'd'
        return 'p' if not has(x, y, -3.4, -2.4) and y > 0 else None
    lines = set()
    if i == 6:
        for line in SPLIT:
            for (ax, ay), (bx, by) in zip(line, line[1:]):
                n = max(abs(bx - ax), abs(by - ay))
                lines |= {(near(ax + (bx - ax) * q / n), near(ay + (by - ay) * q / n)) for q in range(n + 1)}
    for Y in range(104):
        for X in range(168):
            x, y = X + .5 - 84, Y + .5 - 52
            c = None
            if layer == 0:
                if has(x, y, 1.6) or has(x, y, 1.4, 2.4):
                    c = 'E' if i < 2 else 'D' if i < 4 else 'O' if not has(x, y, .4, 1.8) or y < 0 else 'q'
                elif i < 5 and (has(x, y, 3) or has(x, y, 5) and (X + Y) % 2):
                    c = 'T'
            elif layer == 1 and has(x, y):
                if i > 4:
                    c = 'b' if has(x, y, -1.4) and not bevel(x, y) else None
                else:                               # (a wavy border to each heat, or it is a target)
                    u, v = x + 3 * math.sin(y * .35 + 1), y + 1.6 * math.sin(x * .16)
                    zone = 0 if lobed(u, v, rx * .52, ry * .52) else 1 if lobed(u, v, rx * .82, ry * .82) else 2
                    if i < 2:
                        c = ('IIH', 'IHG')[i][zone]
                    else:
                        far = sorted(math.hypot(x - a, (y - b) * 2) for a, b in SKIN)
                        glows = far[1] - far[0] < ((5.6, 4.6, 3.6), (4.4, 3.4, 2.4), (3.2, 2.2, 0))[i - 2][zone]
                        c = (('HGF', 'GFE', 'EED') if not glows else ('IIH', 'IHG', 'HGG'))[i - 2][zone]
            elif layer == 3 and has(x, y) and i > 4:
                c = has(x, y, -1.4) and bevel(x, y) or 'b'
            elif layer == 2 and has(x, y, -1.4) and i > 4:
                u = x + 1.6 * y
                if has(x, y, -3) and (has(x, y, -3.4, -2.4) or y <= 0):
                    for a, b, ch in BARS:
                        if a < u < b:
                            c = ch
                if any(abs(X - 84 - a) + abs(Y - 52 - b) <= 1 for a, b in ((-40, -15), (18, -20))):
                    c = 'g' if (X - 84, Y - 52) in ((-40, -15), (18, -20)) else 'f'
                if (X - 84, Y - 52) in lines:
                    c = 'g'
                elif (X - 84, Y - 53) in lines:
                    c = 'a'
            if c:
                px[X, Y] = (*(PANE if i > 4 else INK)[c], 255)
            if i in (7, 8) and layer == 2 and has(x, y, -1) and (X * 7 + Y * 11 + X * Y % 5) % 9 == 0:
                px[X, Y] = (*INK['V'], 255)
    return im


# ---- molten glass, and sand, thrown up: tongues that leave the ground and thin out
def crown(cv, tongues, grow, tones):
    """tongues: (which way round it, how long, how wide, how curled), those behind first; tones: line-less, from the outside in"""
    reach, up, root, wide = grow
    parts = {}
    for a, long, width, curl in sorted(tongues, key=lambda q: math.sin(q[0])):
        back = math.sin(a) < -.05
        p = parts.setdefault(back, Part(cv, 'behind' if back else 'before', edge=None, crease=False))
        c, s = math.cos(a), math.sin(a) * DEPTH
        x0, z0 = c * reach * .45, -s * reach * .45 + root * long
        x1, z1 = c * reach * long, -s * reach * long + up * long
        way, far = math.degrees(math.atan2(z1 - z0, x1 - x0)), math.dist((x0, z0), (x1, z1))
        for n, ch in enumerate(tones[back]):
            w = wide * width * (1 - .3 * n)
            if w > .8 and far > 2:
                p.tone(lick(x0, z0, way, far * (1 - .16 * n), w, curl * (1 if c > 0 else -1)), ch) if n else p.fill(lick(x0, z0, way, far, w, curl * (1 if c > 0 else -1)), ch)
    return [parts[k] for k in (True, False) if k in parts]


def flies(rnd, n, t, far, high, tones, most):
    """Bits on their arcs, t of the way."""
    got = []
    for q in range(n):
        a, r, h, k = TAU * (q + .7 * rnd.random()) / n, far * rnd.uniform(.45, 1), high * rnd.uniform(.5, 1), t * rnd.uniform(.85, 1.2)
        ch, big = rnd.choice(tones), rnd.randint(1, most)
        if k < 1:
            got.append((r * k * math.cos(a), -r * k * DEPTH * math.sin(a) + 4 * h * k * (1 - k), ch, big))
    return got


def splash(i):
    cv, rnd = room(96, 88, 48, 64), random.Random(3)
    ways = [(TAU * (q + .5 * rnd.random()) / 11, rnd.uniform(.7, 1.1), rnd.uniform(.8, 1.15), rnd.uniform(-20, 26)) for q in range(11)]
    grow = [(12, 12, 0, 8), (20, 27, 0, 8.5), (27, 33, 3, 7), (32, 30, 9, 5.2), (36, 22, 11, 3.2), (0, 0, 0, 0), (0, 0, 0, 0)][i]
    tones = [('GH', 'HI'), ('GH', 'HI'), ('FG', 'GH'), ('EF', 'FG'), ('DE', 'EF'), ('', ''), ('', '')][i]
    parts = crown(cv, ways, grow, tones) if grow[3] else []
    if i < 2:                                       # and where it strikes it is white
        p = Part(cv, 'flash', edge=None, crease=False)
        n, a, b = 8, (20, 34)[i], (7, 8)[i]
        p.fill([((a if q % 2 == 0 else b) * (1 if q % 4 == 0 else .62) * math.cos(TAU * q / (2 * n)), 3 + (a if q % 2 == 0 else b) * (.5 if q % 4 else .7) * math.sin(TAU * q / (2 * n))) for q in range(2 * n)], 'I' if i == 0 else 'H')
        parts.append(p)
    im = cell(cv, parts)
    return dots(im, 48, 64, flies(rnd, 20, (i + .6) / 7, 40, 44, ['IHG', 'IHG', 'HGF', 'HGF', 'GFE', 'FED', 'EDD'][i], 2))


def melt(i):
    """The same where all of the ring melts: one crown in the other, the inner one tall."""
    cv, rnd = room(208, 168, 104, 118), random.Random(5)
    def ways(n, a, b):
        return [(TAU * (q + .5 * rnd.random()) / n, rnd.uniform(a, b), rnd.uniform(.8, 1.15), rnd.uniform(-20, 26)) for q in range(n)]
    outer, inner = ways(19, .74, 1.06), ways(9, .7, 1.05)
    out_ = [(20, 14, 0, 9), (44, 34, 0, 11), (60, 46, 4, 10), (70, 46, 13, 7.6), (76, 34, 18, 5), (80, 16, 13, 2.8), None, None][i]
    in_ = [(15, 26, 0, 11), (25, 62, 0, 13), (31, 84, 6, 11), (37, 90, 24, 7.6), (41, 74, 34, 4.4), (44, 44, 26, 2.4), None, None][i]
    tones = [('GH', 'HI'), ('GH', 'HI'), ('FG', 'GH'), ('EF', 'FG'), ('DE', 'EF'), ('DD', 'DE'), None, None][i]
    parts = []
    if out_:
        rim, heart = crown(cv, outer, out_, tones), crown(cv, inner, in_, [('GH', 'HI'), ('GH', 'HI'), ('GH', 'HI'), ('FG', 'GH'), ('EF', 'FG'), ('DE', 'EF')][i])
        parts = [q for q in rim if q.name == 'behind'] + heart + [q for q in rim if q.name == 'before']
    if i < 2:                                       # and where it strikes it is white
        p = Part(cv, 'flash', edge=None, crease=False)
        n, a, b = 11, (36, 70)[i], (13, 17)[i]
        p.fill([((a if q % 2 == 0 else b) * (1 if q % 4 == 0 else .66) * math.cos(TAU * q / (2 * n)), 4 + (a if q % 2 == 0 else b) * (.5 if q % 4 else .62) * math.sin(TAU * q / (2 * n))) for q in range(2 * n)], 'I' if i == 0 else 'H')
        parts.append(p)
    im = cell(cv, parts)
    return dots(im, 104, 118, flies(rnd, 46, (i + .6) / 8, 82, 88, ['IHG', 'IHG', 'IHG', 'HGF', 'HGF', 'GFE', 'FED', 'EDD'][i], 3 if i < 5 else 2))


def gob(i):
    """A drop of it, as it flies: it wobbles, and turns."""
    cv = room(28, 28, 14, 14)
    p = Part(cv, 'gob', edge=None, crease=False)
    rx, rz = ((8.4, 7), (7.2, 8.2), (7, 8.6), (8.2, 7.4))[i]
    p.fill(oval(rx + 1.6, rz + 1.6, n=18), 'E')
    p.tone(oval(rx, rz, n=18), 'G')
    p.tone(oval(rx * .74, rz * .74, -.9, .9, 16), 'H')
    p.tone(oval(rx * .42, rz * .42, -1.8, 1.9, 12), 'I')
    for q in range(3):                              # what comes off it
        t = TAU * (q / 3 + i / 12)
        p.fill(oval(1.7, 1.7, (rx + 3.2) * math.cos(t), (rz + 3.2) * math.sin(t), 8), 'F')
    return cell(cv, [p])


def plume(w, h, clumps, tones, least=.3):
    """Clumps that run into one another: where there is enough of them there is sand, lit from the upper left. clumps: (x, z, how big, the way it flies, how drawn out)"""
    field = [[0.0] * (w + 2) for _ in range(h + 2)]
    for x, z, r, way, k in clumps:
        c, s, long = math.cos(way), math.sin(way), r * k
        for Y in range(max(0, int(z - long) - 1), min(h + 2, int(z + long) + 2)):
            for X in range(max(0, int(x - long) - 1), min(w + 2, int(x + long) + 2)):
                a, b = X + .5 - x, Y + .5 - z
                q = ((a * c + b * s) / long) ** 2 + ((b * c - a * s) / r) ** 2
                if q < 1:
                    field[Y][X] += (1 - q) ** 2
    im = Image.new('RGBA', (w, h))
    px = im.load()
    for Y in range(1, h):
        for X in range(1, w):
            f = field[Y][X]
            if f > least:
                lit = 1.5 * (field[Y + 1][X] - field[Y - 1][X]) + 1.0 * (field[Y][X + 1] - field[Y][X - 1]) + .18 * min(f, 2)
                px[X, Y] = (*INK[tones[sum(lit > q for q in (-.04, .26, .62))]], 255)
    return im


def burst(big, i):
    rnd, s, t = random.Random(21 + big), (.56, 1)[big], (i + .55) / 7.6
    im = Image.new('RGBA', (144, 120))
    ring = [(TAU * (q + .6 * rnd.random()) / 22, rnd.uniform(.35, 1), rnd.uniform(.55, 1.05), rnd.uniform(.75, 1.25), rnd.uniform(.9, 1.12)) for q in range(22)]
    for behind in (True, False):
        clumps = []
        for a, far, high, r, late in ring:
            if (math.sin(a) < -.1) != behind:
                continue
            for n in range(4):                      # each a gush: what comes after it is slower, and smaller
                k = t * late - .07 * n
                if not 0 < k < 1:
                    continue
                f, g = far * (1 - .16 * n), high * (1 - .2 * n)
                x, y = 60 * f * k, 4 * 64 * g * k * (1 - k)
                vx, vy = 60 * f * math.cos(a), 4 * 64 * g * (1 - 2 * k)
                size = r * (9.5 - 7.6 * k) * (1 - .1 * n)
                if size > 1.2:
                    clumps.append((72 + s * (x * math.cos(a) + 7 * math.cos(a)), 90 + s * ((x + 7) * DEPTH * math.sin(a) - y), max(1.3, s * size), math.atan2(-vy, vx), 1 + min(1.1, abs(vy) / 130)))
        if not behind and i < 3:                    # its heart goes straight up
            for n in range(6):
                clumps.append((72 + s * 5 * math.sin(2.1 * n), 90 - s * (4 + n * (5, 11, 10)[i] + (0, 0, 10)[i]), s * (12, 12, 8.5)[i] * (1 - .09 * n), math.pi / 2, 1.3))
            for n in range(7):
                a = math.pi * (n + .5) / 7
                clumps.append((72 + s * (17, 21, 26)[i] * math.cos(a), 90 + s * ((17, 21, 26)[i] * DEPTH * math.sin(a) - 4), s * (8, 7, 4.5)[i], 0, 1.2))
        im.alpha_composite(plume(144, 120, clumps, 'TTUV' if behind else 'UVWX'))
    return dots(im, 72, 90, flies(rnd, 54 if big else 30, min(.98, (i + .8) / 8.2), s * 66, s * 80, 'UVWXXY', 2))


PUFFS = 3.5, 6, 9, 13


def puff(k, i):
    """Dust: a ball of smaller ones that rolls on and comes apart."""
    cv, r = room(36, 36, 18, 18), PUFFS[k] * (.8, 1, 1.05, 1.05, 1, .9)[i]
    p = Part(cv, 'puff', edge=None, crease=False)
    apart = (.5, .56, .64, .74, .84, .94)[i]
    lobes = [(0, 0, (.74, .72, .62, .44, 0, 0)[i])] + [(apart * math.cos(a), apart * math.sin(a), (.46, .46, .42, .36, .28, .18)[i] + .06 * math.sin(3 * q + k)) for q in range(6) for a in (-TAU * i / 30 + TAU * q / 6 + .3 * math.sin(2 * q + k),)]
    for a, b, w in lobes:
        if r * w > .7:
            p.fill(oval(r * w, r * w, r * a, r * b, 16), 'T')
    for a, b, w in lobes:
        if r * w > .9:
            p.tone(oval(r * w * .84, r * w * .84, r * a - r * .07, r * b + r * .1, 14), 'W')
    for a, b, w in lobes:
        if b - a * .7 > -.3 and r * w > 1.4:
            p.tone(oval(r * w * .66, r * w * .6, r * a - r * .13, r * b + r * .2, 14), 'X')
    for a, b, w in lobes:
        if b - a * .8 > .12 and r * w > 2 and i < 4:
            p.tone(oval(r * w * .42, r * w * .36, r * a - r * .16, r * b + r * .26, 12), 'Y')
    return cell(cv, [p])


# ---- sand as it lies: a height over every place, lit from the upper left
LIGHT = -.56, -.2, .8


def relief(w, h, ox, oy, high, rough=0.0, least=.45, seed=0, steps=(.3, .5, .69, .85, .965)):
    """Painted from the back to the front, so what stands before a hollow hides it. high(x, y): over the ground, y towards us, in its own measure."""
    im = Image.new('RGBA', (w, h))
    px = im.load()
    m, e = math.sqrt(sum(q * q for q in LIGHT)), .6
    for X in range(w):
        x, Y = X + .5 - ox, 0.0
        while Y < h + 14:
            y = (Y - oy) / DEPTH
            z = high(x, y)
            row = math.floor(Y - .87 * z)
            if 0 <= row < h:
                if abs(z) < least:
                    px[X, row] = (0, 0, 0, 0)
                else:
                    a, b = (high(x + e, y) - high(x - e, y)) / (2 * e), (high(x, y + e) - high(x, y - e)) / (2 * e)
                    lit = (-a * LIGHT[0] - b * LIGHT[1] + LIGHT[2]) / math.sqrt(1 + a * a + b * b) / m
                    if rough:
                        lit += rough * math.sin(x * 1.3 + y * .7 + seed) * math.sin(y * .9 - x * .4 + 2 * seed)
                    px[X, row] = (*INK['STUVWX'[sum(lit > q for q in steps)]], 255)
            Y += .25
    return tidied(im)


def tidied(im, least=5):
    """No crumbs: a bit of one tone smaller than this takes the tone that lies most round it."""
    px, w, h = im.load(), im.width, im.height
    for _ in range(2):
        seen = set()
        for y in range(h):
            for x in range(w):
                if (x, y) in seen:
                    continue
                c, heap, at = px[x, y], [(x, y)], {(x, y)}
                while heap:
                    a, b = heap.pop()
                    for q in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                        if q not in at and 0 <= q[0] < w and 0 <= q[1] < h and px[q] == c:
                            at.add(q)
                            heap.append(q)
                seen |= at
                if len(at) < least:
                    round_ = {}
                    for a, b in at:
                        for q in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                            if q not in at and 0 <= q[0] < w and 0 <= q[1] < h:
                                round_[px[q]] = round_.get(px[q], 0) + 1
                    if round_:
                        to = max(round_, key=round_.get)
                        for q in at:
                            px[q] = to
    return im


def bump(q):
    """1 at 0, 0 from 1 on, round."""
    return (1 - q * q) ** 2 if abs(q) < 1 else 0.0


def ridge(way, i):
    """The sand over its back: steep before it, a furrow behind it that falls in again. And its sting sticks out, like a shark's fin."""
    a = TAU * way / 8
    c, s = math.cos(a), math.sin(a)

    def high(x, y):
        u, v = x * c + y * s, -x * s + y * c
        wide = 16.5 if u > 0 else 16.5 + .235 * u     # (it runs out behind it to a point)
        if wide < 1:
            return 0.0
        z = 10.5 * (bump(math.hypot(u / 18, v / wide)) if u > 0 else bump(u / 52) * bump(v / wide))
        z -= 5 * bump((v - .8 * math.sin(u * .22 + TAU * i / 4)) / (.34 * wide)) * bump((u + 30) / 22)
        return z + (.8 * math.sin(u * .55 + TAU * i / 4) * math.sin(v * .6 + 1) if z > 2 else 0)
    im = relief(104, 80, 52, 46, high, rough=.04, seed=i, steps=(.26, .46, .66, .85, .97))
    rnd = random.Random(way * 9 + i)
    pts = []
    for q in range(9):                              # it throws grains up before it
        t = ((q * .37 + i * .25) % 1)
        u, v, z = 10 + 15 * t, (q % 5 - 2) * 5 + rnd.uniform(-1, 1), 7 + 16 * t * (1 - t) * 1.6 - 6 * t
        pts.append((u * c - v * s, -(u * s + v * c) * DEPTH + z, 'WXYX'[q % 4], 1 + (q % 3 == 0)))
    fin = drawing.fin(VIEWS[WAYS[way]], i)
    im.alpha_composite(fin.crop((drawing.CX - 52, drawing.GY - 46, drawing.CX + 52, drawing.GY + 34)))
    return dots(im, 52, 46, pts)


def hole(i):
    k = (1, .86, .66, .42, .2)[i]

    def high(x, y):
        r = math.hypot(x, y) / (1 + .07 * math.sin(5 * math.atan2(y, x) + 1) + .05 * math.sin(9 * math.atan2(y, x)))
        return k * (5.4 * bump((r - 35) / 13) * (1 + .25 * math.sin(7 * math.atan2(y, x) + 2)) - 11 * bump(r / 33))
    return relief(112, 64, 56, 30, high, rough=.04, seed=i)


def pit(i):
    """The sand runs round and down into it, in terraces."""
    k, turn = ((.34, 0), (.62, .5), (.86, 1))[i] if i < 3 else (1, TAU * (i - 3) / 6)

    def high(x, y):
        r, a = math.hypot(x, y), math.atan2(y, x)
        d = r / (92 * k)
        if d >= 1:
            return 0.0
        return -(20 * k * (1 - d) ** 1.25 + .3) - 1.5 * math.sin(3 * a + r * .2 + turn) * (1 - d) ** .5 * min(1, r / 14)
    return relief(208, 116, 104, 56, high, least=.3, steps=(.22, .5, .7, .86, .955))


WAVE = [14 + 13.5 * i for i in range(22)]           # px from the middle, over the ground: there its crest is, drawing by drawing, to the edges of the floor


def wave(i):
    """The sand that bursts out of the funnel, all of it one ring: it leans the way it goes. Its middle is the arena's (MIDDLE), its top the edge of the sky."""
    r0, tall = WAVE[i], 15 * min(1, .55 + .2 * i) * (1 - .3 * max(0, i - 8) / 13)

    def high(x, y):
        r = math.hypot(x, y)
        if not r0 - 26 < r < r0 + 12:
            return 0.0
        a = math.atan2(y, x)
        u = r - r0 - 2.2 * math.sin(9 * a + i) - 1.4 * math.sin(17 * a + 2 * i)
        return (tall + 1.4 * math.sin(13 * a + 2 * i) + 1.2 * math.sin(31 * a + i)) * (bump(u / 8.5) if u > 0 else bump(u / 23))
    im = relief(640, FOOT - EDGE, 320, MIDDLE - EDGE, high, rough=.05, seed=i, steps=(.2, .4, .6, .8, .95))
    rnd, pts = random.Random(i), []
    for q in range(70):
        a, t = TAU * (q + rnd.random()) / 70, rnd.random()
        r = r0 + 5 + 9 * t
        pts.append((r * math.cos(a), -r * DEPTH * math.sin(a) + tall * (1 - t * t) + 3 * t, rnd.choice('WXYY'), rnd.choice((1, 1, 2))))
    im = dots(im, 320, MIDDLE - EDGE, pts)
    px, stands = im.load(), {p for _, it in standing() for p in it}                       # beside the field it goes on, behind the rocks, and into the dark
    for y in range(im.height):
        for x in range(im.width):
            if px[x, y][3]:
                at = x - 320 + 120, y + EDGE
                px[x, y] = (0, 0, 0, 0) if at in stands else darker(px[x, y], *at, over=52)
    return im


GUSTS = {'gust': ((300, 176), (150, 94), 55, (36, 66, 94, 116, 130, 134), 15), 'clap': ((340, 196), (170, 104), 75, (42, 78, 110, 134, 149, 153), 17)}         # its cell, its feet there; degrees to either side; how far out it is; how high
BESIDE = 35                                         # degrees: so far to its side one of them sweeps


def gust(what, way, i):
    """The sand before its pincers as they shut: one crescent, that runs out as far as they reach, and falls."""
    (w, h), (ox, oy), half, fronts, most = GUSTS[what]
    deg = way * 45 if what == 'clap' else way // 2 * 45 + (-BESIDE if way % 2 else BESIDE)
    r0, tall, a0, wide = fronts[i], most * (.72, 1, 1, .86, .6, .3)[i], math.radians(deg), math.radians(half)

    def crest(x, y, r1, up, broad):
        r = math.hypot(x, y)
        if not r1 - broad < r < r1 + 10:
            return 0.0
        a = (math.atan2(y, x) - a0 + math.pi) % TAU - math.pi
        end = min(1.0, (1 - abs(a) / wide) * 3.4)     # it runs out to a point on both sides
        if end <= 0:
            return 0.0
        u = r - r1 - 2.4 * math.sin(9 * a + i) - 1.5 * math.sin(17 * a + 2 * i) + 9 * (1 - end) ** 2
        high = (up + 1.4 * math.sin(13 * a + 2 * i) + 1.2 * math.sin(29 * a + i)) * end ** .7
        return high * (bump(u / 8.5) if u > 0 else bump(u / (broad * (.45 + .55 * end))))

    def high(x, y):
        got = crest(x, y, r0, tall, 27)
        return got or (crest(x, y, r0 - 40, tall * .42, 15) if 0 < i < 5 else 0.0)          # (and after it a smaller one)
    im = tidied(relief(w, h, ox, oy, high, rough=.03, seed=i, steps=(.2, .4, .6, .8, .95)), 14)
    rnd, pts = random.Random(way * 7 + i), []
    for q in range(46 if what == 'gust' else 62):
        a, t = a0 + wide * .94 * (2 * rnd.random() - 1), rnd.random()
        r = min(r0 + 4 + 13 * t, fronts[-1] + 6)
        pts.append((r * math.cos(a), -r * DEPTH * math.sin(a) + (tall + 5) * (1 - t * t) + 3 * t, rnd.choice('WXYY'), rnd.choice((1, 1, 2))))
    return dots(im, ox, oy, pts)


# ---- itself, seen through the glass
def shade(way, i):
    view = WAYS[way]
    im = drawing.ink(DRAW[view], poses('run')[i]).convert('RGBA')
    px, w, h = im.load(), 176, 136
    res = Image.new('RGBA', (w, h))
    to = res.load()
    names = {v: k for k, v in PAL.items()}
    for y in range(h):
        for x in range(w):
            X, Y = x - 88 + drawing.CX, y - 92 + drawing.GY
            if 0 <= X < im.width and 0 <= Y < im.height and px[X, Y][3]:
                ch = names.get(px[X, Y][:3], 'o')
                to[x, y] = (*INK[{'I': 'H', 'H': 'G', 'G': 'G', 'F': 'F', 'E': 'E', 'D': 'D', 'd': 'c', 'e': 'd', 'f': 'd', 'g': 'd'}.get(ch, 'o')], 255)
    return res


SHARDS = [[['.fe', 'fed', 'edc', 'c..'], ['ffe.', '.edc', '..cb'], ['..f', '.fe', 'edc', 'cb.'], ['c...', 'edf.', '.cef']], [['f..', 'ee.', 'ddc', '.cb'], ['.fee', 'edc.', 'c...'], ['bc.', 'cdd', '.ee', '..f'], ['...c', '.cde', 'eef.']],
          [['fe', 'dc'], ['.f', 'ed', 'c.'], ['cd', 'ef'], ['c.', 'de', '.f']], [['g'], ['f'], ['g'], ['e']]]


def shard(k, i):
    im = Image.new('RGBA', (14, 14))
    rows = SHARDS[k][i] if i < 4 else [['fed', 'c..'], ['ed'], ['fe'], ['e']][k] if i == 4 else [['.d.', 'd.c'], ['d'], ['d'], ['d']][k]
    x0, y0 = 7 - len(rows[0]) // 2, 7 - len(rows) // 2
    px, got = im.load(), {(x0 + x, y0 + y): c for y, row in enumerate(rows) for x, c in enumerate(row) if c != '.'}
    for x, y in got:
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + a, y + b) not in got and i < 4 and k < 3:
                px[x + a, y + b] = (*INK['o'], 255)
    for (x, y), c in got.items():
        px[x, y] = (*PANE[c], 255)
    return im


def spot(i):
    """All the noon that it has swallowed, in one place: as wide as it burns."""
    cv = room(104, 64, 52, 34)
    p = Part(cv, 'spot', edge=None, crease=False)
    def edge(r, deep, seed):                         # light through old glass: it never lies there quite round
        return [(k * math.cos(a), k * .5 * math.sin(a)) for q in range(48) for a in (TAU * q / 48,) for k in (r * (1 + deep * math.sin(3 * a + seed + TAU * i / 4) + .6 * deep * math.sin(7 * a - 2 * seed + TAU * i / 2)),)]
    for q in range(16):                             # it glitters round about
        a = TAU * (q + .5 * (i % 2)) / 16 + .1 * math.sin(5 * q)
        k = 35 + (9, 2, 6, 0)[(q + i) % 4]
        p.fill(ribbon([(20 * math.cos(a), 10 * math.sin(a)), (k * math.cos(a), k * .5 * math.sin(a))], [3.6, .8]), 'G')
    p.fill(edge(32, .05, 1), 'G')
    p.tone(edge(26, .07, 2.4), 'H')
    p.tone(edge(18, .09, 4), 'I')
    im = cell(cv, [p])
    px = im.load()
    for y in range(im.height):                      # and the sand round it glows
        for x in range(im.width):
            u = math.hypot(x + .5 - 52, (y + .5 - 34) * 2)
            if not px[x, y][3] and (x + y + i) % 2 == 0 and u < 40:
                px[x, y] = (*INK['F' if u < 36 else 'E'], 255)
    return im


# ---- what one hears
WORD = 'BONKSIPACL!'
STROKES = {**{ch: FAT[ch] for ch in 'BL!'},
           'O': [[(5, 12.2), (2, 10.8), (1.2, 6.6), (2, 2.4), (5, 1), (8, 2.4), (8.8, 6.6), (8, 10.8), (5, 12.2)]],
           'N': [[(1.4, .8), (1.4, 12.2)], [(1.6, 12), (8.4, 1.2)], [(8.6, .8), (8.6, 12.2)]],
           'K': [[(1.6, .8), (1.6, 12.2)], [(8.6, 12.2), (2.4, 6.2)], [(3.6, 7), (9, .8)]],
           'S': [[(8.4, 10.6), (6.4, 12.2), (3.4, 12.2), (1.6, 10), (3, 7.4), (6.8, 6), (8.4, 3.6), (6.6, 1.1), (3.4, 1), (1.2, 2.8)]],
           'I': [[(5, .8), (5, 12.2)]],
           'P': [[(1.6, .8), (1.6, 6), (1.6, 12)], [(1.6, 12), (6.4, 12), (8.6, 9.2), (6.6, 6.2), (2, 5.8)]],
           'A': [[(1, .8), (5, 12.4)], [(5, 12.4), (9, .8)], [(2.6, 4.4), (7.4, 4.4)]],
           'C': [[(8.6, 10), (6.6, 12.2), (3.4, 12), (1.2, 9), (1.2, 4.4), (3.4, 1.2), (6.8, 1.2), (8.8, 3.4)]]}


def word(ch, i):
    """Fat strokes of hot glass. The second drawing is squashed: it lands."""
    cv = room(22, 26, 11, 20)
    p = Part(cv, 'letter', edge='o')
    wide, high = (1, 1) if i == 0 else (1.16, .82)
    ways = []
    for line in STROKES[ch]:
        way = [((x - 5) * wide, z * high) for x, z in line]
        ways.append(curve([(x, z, False) for x, z in way], False, 4) if len(way) > 3 else way)
        p.fill(ribbon(ways[-1], [3.5] * len(ways[-1])), 'F')
    for way in ways:
        p.tone(ribbon([(x - .4, z + .4) for x, z in way], [2.1] * len(way)), 'G')
    for way in ways:
        p.tone(ribbon([(x - .7, z + .9) for x, z in way if z > 4 * high], [1.1] * len([q for q in way if q[1] > 4 * high])), 'H') if len([q for q in way if q[1] > 4 * high]) > 1 else None
    return cell(cv, [p])


# ---- the desert
EDGE = 33
SKY = [(66, 38, 66), (96, 50, 74), (124, 62, 82), (150, 74, 88), (186, 98, 92), (216, 130, 100), (238, 170, 120), (250, 206, 150)]              # from high up down to the horizon
STONE = ((58, 34, 48), (94, 54, 62), (134, 82, 78), (174, 116, 98), (212, 160, 128))
SUN = 60, 11
# table mountains, that stand beside it: their middle, their foot, half as wide, as high, and a seed. Below them a slope of rubble in steps, over it the bare cliff with its cracks, on top a cap
BUTTES = [(-226, 88, 62, 62, 3), (-150, 78, 30, 34, 9), (-246, 184, 66, 84, 5), (-162, 176, 40, 50, 2), (-232, 282, 66, 74, 8), (-146, 262, 24, 26, 4), (-178, 356, 60, 54, 6),
          (392, 82, 36, 42, 7), (470, 98, 58, 70, 1), (412, 188, 48, 62, 4), (510, 204, 62, 88, 6), (384, 264, 27, 30, 3), (466, 292, 62, 70, 9), (412, 356, 54, 48, 5)]
ROCKS = [(-62, 42, 18, 14), (-24, 39, 9, 7), (26, 41, 21, 17), (96, 38, 8, 6), (150, 39, 11, 8), (204, 41, 13, 9), (262, 42, 19, 16), (302, 40, 12, 10),                 # at the edge of the sky,
         (-94, 62, 14, 13), (-98, 122, 18, 22), (-88, 176, 8, 8), (-97, 226, 16, 17), (-90, 290, 12, 12), (330, 66, 11, 11), (336, 128, 17, 21), (328, 188, 9, 9), (338, 238, 18, 22), (331, 292, 11, 11),
         (-70, 322, 26, 24), (-18, 330, 22, 22), (36, 324, 15, 15), (84, 334, 27, 25), (140, 326, 14, 14), (190, 332, 24, 25), (246, 325, 18, 17), (298, 330, 25, 26)]         # beside what is fought on, and before it


def _crests():
    """Of the dunes: from the left to the right, and how broad the shade behind each. Long ones and short ones, none right over another."""
    rnd, res, taken = random.Random(21), [], []
    for tries in range(1500):
        long = (190 if tries < 90 else 140 if tries < 500 else rnd.choice((64, 88, 104))) + rnd.randrange(-14, 15)
        x, y, high = rnd.uniform(X0 - 60, X0 + ACROSS - 40), rnd.uniform(62, Y0 + HIGH + 10), .055 * long + 3
        box = x - 9, y - 1.8 * high - 15, x + long + 9, y + 15
        if any(box[0] < q[2] and q[0] < box[2] and box[1] < q[3] and q[1] < box[3] for q in taken):
            continue
        taken.append((x, y - 1.8 * high, x + long, y))
        w = [rnd.uniform(.7, 1.05), rnd.uniform(.25, .6), rnd.uniform(1.2, 1.7), rnd.uniform(.9, 1.2)]
        res.append(([(x, y)] + [(x + (i + 1) * long / 4, y - k * high) for i, k in enumerate(w)], 4 if long < 80 else 6 if long < 140 else 8))
    return res


CRESTS = _crests()


def dunes():
    """Low ones: before a crest the light lies on the sand, along it runs one bright line, and behind it is shade."""
    got = {}
    for pts, wide in CRESTS:
        line = curve([(x, y, False) for x, y in pts], False, 80)
        x0, x1 = pts[0][0], pts[-1][0]
        row = {}
        for x, y in line:
            row[near(x)] = y
        for x, y in row.items():
            u = clamp((x - x0) / (x1 - x0), 0, 1)
            k = math.sin(math.pi * u) ** .75
            top, low = near(y), near(y + wide * k + .8 * math.sin(x * .31 + y))
            for q in range(top, low):
                got[x, q] = 'U'
            for q in range(top - near(1.5 * wide * k), top):               # the wind has combed it
                if (q + near(1.6 * math.sin(x * .09 + y) + .7 * math.sin(x * .21))) % 4 < (3 if q > top - wide * k * .8 else 1) or q == top - 1:
                    got.setdefault((x, q), 'W')
            if k > .35:
                got[x, top - 1] = 'X'
    return got


def ripple(x, y):
    """The wind's: lines that run across, and only here and there."""
    if math.sin(x * .021 + 2.2) + math.sin(y * .033 + x * .012 + .6) < .9:
        return False
    return math.sin(y * 1.02 + 2.1 * math.sin(x * .07 + y * .02) + .9 * math.sin(x * .17)) > .84 and math.sin(x * .13 + y * 1.7) > -.55


def mesa(x, seed, tall):
    """Table mountains: steep sides, a flat top."""
    k = math.sin(x * .031 + seed) + .5 * math.sin(x * .083 + 2 * seed)
    return tall * clamp((k + .1) * 2.2, 0, 1) + .8 * math.sin(x * .4 + seed)


def rock(cx, foot, w, h):
    """A rock that the wind has worn round, in layers: place by place, what one sees there."""
    res = {}
    for y in range(near(foot - 1.2 * h), foot):
        for x in range(cx - w - 2, cx + w + 3):
            u = (x + .5 - cx) / (w + 1.4 * math.sin(y * .7 + cx))
            top = foot - h * max(0, 1 - abs(u) ** 2.6) * (1 + .12 * math.sin(u * 7 + cx))
            if not (abs(u) < 1 and top <= y < foot - 2.2 * u * u):
                continue
            up, deep = (foot - y) / h, y - top
            k = 3.4 - 2.2 * (u + .5) - 1.1 * (1 - up) - .9 * (math.sin(y * 1.15 + .3 * math.sin(x * .3)) > .62)
            c = STONE[4 if deep < 1.2 and u < .5 else clamp(near(k), 0, 3)]
            if foot > 60 and up < .16 or up < .1:
                c = SAND['W' if u < 0 else 'V']                                                          # and the sand has drifted against it
            res[x, y] = c
    return res


def butte(cx, foot, half, high, seed):
    """A table mountain: broad towers of bare rock, flat on top, cut by a few cracks from top to foot; and under the cliff the slope of all that has come down from it."""
    rnd, res = random.Random(seed * 31 + half), {}
    left, right = -rnd.uniform(.72, .78), rnd.uniform(.72, .78)
    n = 3 if half < 34 else 4
    cuts = [left + (right - left) * (i + (rnd.uniform(-.24, .24) if 0 < i < n else 0)) / n for i in range(n + 1)]
    main = rnd.randrange(1, n - 1) if n > 2 else 0
    tops = [1 if i == main else .97 if 0 < i < n - 1 else rnd.uniform(.7, .9) for i in range(n)]
    bands = [rnd.uniform(.42, .5), rnd.uniform(.6, .68), rnd.uniform(.8, .86)]                       # its layers: as high as this
    for x in range(near(cx - half), near(cx + half) + 1):
        u = (x + .5 - cx) / half
        i = next((i for i in range(n) if cuts[i] <= u < cuts[i + 1]), None)
        slope = .3 * clamp((1 - abs(u)) / .3, 0, 1) ** .9 + .02 * math.sin(x * .35 + seed)
        h = max(slope, 0 if i is None else tops[i]) * high
        if i is not None:                           # (the corners of its top are broken off)
            to = min(u - cuts[i], cuts[i + 1] - u) * half
            h -= 2 if to < 1.5 else 1 if to < 3.5 else 0
        top, low = foot - near(h), foot + near(2.4 * (1 - u * u))
        for y in range(top, low):
            up, deep = (foot - y) / high, y - top
            if i is not None and up > slope + .015:
                a_, b_ = x + .5 - cx - cuts[i] * half, cuts[i + 1] * half - x - .5 + cx
                k = 3.1 - 2.1 * (u + .5) - (.5 if b_ < .3 * (a_ + b_) else 0)             # each tower has its own dark side,
                if a_ < 1.5 and i:
                    k += .8                         # its lit edge,
                if b_ < 1.1 and i < n - 1:
                    k = 0 if deep > 2 else 1        # and the crack that parts it from the next
                for q, at in enumerate(bands):
                    d = near((up - at) * high + .8 * math.sin(x * .13 + q + seed))
                    if d == 0 and math.sin(x * .37 + 2 * q + seed) > -.6:
                        k -= 1                      # a layer: the ledge's shade, and its light
                    elif d == 1:
                        k += .7
                if deep < 1:
                    k = 4 if u < .45 else 3
                elif deep < 2:
                    k = max(k, 2.6 if u < .45 else 1.6)
                elif deep == 3:
                    k -= .8                         # (under its cap)
            else:
                g = math.sin(x * .55 - up * 30 * u + seed) + .6 * math.sin(x * 1.3 + 3 * seed)                       # gullies, the way the rubble runs
                k = 2.7 - 1.7 * (u + .35) - (.9 if g > 1 else 0) + (.6 if g < -1.1 else 0)
                if up > slope - .035:
                    k += .6
            c = STONE[clamp(near(k), 0, 4)]
            if y > low - 3 - 1.6 * math.sin(x * .3 + seed) and abs(u) < .98:
                c = SAND['W' if u < -.1 and y > low - 3 else 'V' if u < .4 else 'U']
            res[x, y] = c
    return res


def standing():
    """What stands there: where its foot is, and place by place what one sees of it."""
    return sorted([(foot, rock(cx, foot, w, h)) for cx, foot, w, h in ROCKS] + [(q[1], butte(*q)) for q in BUTTES], key=lambda q: q[0])


def _desert():
    """All that is seen of it, as the sun goes down. And of each place on the sand, how it looks when it is trodden."""
    rnd, low, res, trod, sky = random.Random(8), dunes(), {}, {}, set()
    glints = {(rnd.randrange(X0, X0 + ACROSS), rnd.randrange(EDGE + 4, Y0 + HIGH)) for _ in range(560)}
    stones = {}
    for _ in range(110):                            # small ones, that the wind has laid bare
        x, y = rnd.randrange(X0, X0 + ACROSS), rnd.randrange(EDGE + 14, Y0 + HIGH - 4)
        for a, b, c in ((0, 0, 'W'), (1, 0, 'U'), (2, 0, 'T'), (0, 1, 'S'), (1, 1, 'S'), (2, 1, 'S')) if rnd.random() < .4 else ((0, 0, 'U'), (1, 0, 'S')):
            stones[x + a, y + b] = c
    for x in range(X0, X0 + ACROSS):
        lip = EDGE + near(1.3 * math.sin(x * .07 + 1) + .8 * math.sin(x * .19))
        far, mid = 24 - mesa(x, 1.3, 10), 31 - mesa(x, 4.4, 7)
        for y in range(Y0, Y0 + HIGH):
            if y < lip:
                d = math.hypot(x + .5 - SUN[0], y + .5 - SUN[1])
                if y >= mid:
                    c = STONE[2] if y < mid + 1.2 else STONE[1] if (y + (x // 9)) % 4 else (108, 62, 68)
                elif y >= far:
                    c = (206, 124, 104) if y < far + 1.2 else (176, 98, 94)
                elif d < 7.5:
                    c = (255, 252, 232)
                elif d < 9:
                    c = (255, 232, 158)
                elif d < 26 and (near(math.degrees(math.atan2(y - SUN[1], x - SUN[0])) / 15) % 2 == 0) and d > 11 and (d < 17 or (x + y) % 2):
                    c = (255, 220, 160)
                else:
                    k = 3 + clamp(y / 26 * 4.4 + 1.4 * max(0, 1 - d / 40) + .4 * math.sin(x * .02 + 1), 0, 4) if y >= 0 else 3 + y / 13 + 1.4 * max(0, 1 - d / 40) + .3 * math.sin(x * .02 + 1)
                    k = clamp(k, 0, 7)
                    c = SKY[min(7, int(k + (.5 if (x + y) % 2 else 0) * (k % 1 > .7)))]
                if y < mid:
                    sky.add((x, y))
            elif y < lip + 2:
                c = SAND['X' if y < lip + 1 else 'W']
                trod[x, y] = c
            else:
                ch = low.get((x, y)) or ('W' if ripple(x, y) else 'V')
                if (x, y) in stones:
                    ch = stones[x, y]
                elif (x, y) in glints:
                    ch = 'X' if ch in 'WX' else 'W'
                c = SAND[ch]
                trod[x, y] = SAND['T' if (x * 5 + y * 3) % 7 == 0 or ch in 'ST' else 'U']
            res[x, y] = c
    for foot, it in standing():
        far = 1 if foot < 60 else 2 if len(it) < 1200 else 4
        shade = {(x + a, y + b) for x, y in it for a, b in ((1, 1), (3, 1), (5, 2), (2, 3), (7, 3), (9, 3), (12, 4), (15, 5))[:far * 2]}                                     # (the sun stands to the left)
        for p in shade:
            if p in res and p in trod:
                res[p] = trod[p] = SAND['T']
        for p, c in it.items():
            if p in res:
                res[p] = c
                trod.pop(p, None)
                sky.discard(p)
    return {(x, y): darker(c, x, y, side=205, over=64, first=0) if (x, y) in sky else darker(c, x, max(y, 0), over=52) for (x, y), c in res.items()}, trod


def desert():
    im = Image.new('RGB', (ACROSS, HIGH))
    px = im.load()
    for (x, y), c in _desert()[0].items():
        px[x - X0, y - Y0] = tuple(c)
    return im


def ground():
    """What is fought on, as it lies there and trodden."""
    seen, trod = _desert()
    im = Image.new('RGBA', ((RIGHT - LEFT) * 2, FOOT))
    px = im.load()
    for y in range(FOOT):
        for x in range(LEFT, RIGHT):
            px[x - LEFT, y] = (*seen[x, y], 255)
            px[x - LEFT + RIGHT - LEFT, y] = (*trod.get((x, y), seen[x, y]), 255)
    return im


def caps(k):
    """A column of the temple as the desert has it: worn red stone, and the sand has drifted up its foot, where there it is grass that grows."""
    im = Image.open(out('sprites', 'arena', f'column-{"ab"[k]}.png')).convert('RGBA')
    px, res = im.load(), Image.new('RGBA', im.size)
    dpx = res.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a:
                dpx[x, y] = (*STONE[clamp((r + g + b) * 6 // 768 - 1, 0, 4)], 255)
    for x in range(im.width):                       # (all of the grass has to be under it)
        green = [y for y in range(im.height) if px[x, y][3] and px[x, y][1] > px[x, y][2] + 24 and px[x, y][1] > px[x, y][0]]
        u = (x + .5 - im.width / 2) / (im.width / 2)
        top = round(27 + 1.6 * u + 2.4 * u * u + .9 * math.sin(x * .9 + 2 * k))
        for y in range(min([top] + green), im.height):
            if px[x, y][3] or y >= top:
                if y == im.height - 1 and abs(u) > .8:
                    continue
                dpx[x, y] = (*SAND['X' if y <= top + 1 and u < .1 else 'W' if y < im.height - 2 and u < .5 else 'V'], 255)
    return res


ROWS = {'glass': [[(glass, k, n, i) for i in range(10)] for k in range(2) for n in range(4)],
        'lake': [[(lake, n, i) for i in range(10)] for n in range(4)],
        'splash': [[(splash, i) for i in range(7)]],
        'melt': [[(melt, i) for i in range(8)]],
        'gob': [[(gob, i) for i in range(4)]],
        'gust': [[(gust, 'gust', w, i) for i in range(6)] for w in range(16)],
        'clap': [[(gust, 'clap', w, i) for i in range(6)] for w in range(8)],
        'burst': [[(burst, k, i) for i in range(8)] for k in range(2)],
        'puff': [[(puff, k, i) for i in range(6)] for k in range(4)],
        'ridge': [[(ridge, w, i) for i in range(4)] for w in range(8)],
        'shade': [[(shade, w, i) for i in range(4)] for w in range(8)],
        'hole': [[(hole, i) for i in range(5)]],
        'pit': [[(pit, i) for i in range(3)], [(pit, i) for i in range(3, 6)], [(pit, i) for i in range(6, 9)]],
        'wave': [[(wave, i) for i in range(r, min(r + 6, len(WAVE)))] for r in range(0, len(WAVE), 6)],
        'shard': [[(shard, k, i) for i in range(6)] for k in range(4)],
        'spot': [[(spot, i) for i in range(4)]],
        'word': [[(word, ch, i) for ch in WORD for i in range(2)]],
        'desert': [[(desert,)]],
        'sand': [[(ground,)]],
        'caps': [[(caps, k) for k in range(2)]]}


def _one(job):
    try:
        return job[0](*job[1:])
    except SystemExit as e:
        return f'{job[0].__name__}{job[1:]}: {e}'


def build(names=None):
    jobs = [(name, j, i, job) for name in names or ROWS for j, row in enumerate(ROWS[name]) for i, job in enumerate(row)]
    jobs.sort(key=lambda q: q[0] not in ('desert', 'sand', 'pit', 'wave'))
    with ProcessPoolExecutor(8) as ex:
        done = list(ex.map(_one, [q[3] for q in jobs], chunksize=1))
    if any(isinstance(q, str) for q in done):
        raise SystemExit('\n'.join(q for q in done if isinstance(q, str)))
    sheets = {}
    for (name, j, i, _), im in zip(jobs, done):
        if name not in sheets:
            sheets[name] = Image.new(im.mode, (im.width * len(ROWS[name][0]), im.height * len(ROWS[name])))
        sheets[name].paste(im, (i * im.width, j * im.height))
    for name, im in sheets.items():
        where = out('sprites', 'enemies', f'sandshade-scorpion-{name}.png')
        im.save(where, optimize=True)
        print('wrote', where, im.size, os.path.getsize(where) // 1024, 'KB')


if __name__ == '__main__':
    build(sys.argv[1:])
