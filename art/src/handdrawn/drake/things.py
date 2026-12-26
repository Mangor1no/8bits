"""What the Magma Drake's fight is played with, for the game (game/scripts/actors/magma_drake.gd, crater.gd) and the preview page (page/js/combat-drake.js). It is all about weight: the
top of the Ember Beacon's rock is a raft of six-sided basalt columns in a lake of lava, loose as the keys of a piano. What comes down on one goes down, and another comes up:

    sprites/enemies/magma-drake-crater.png    the rock and the crater round it, 800 x 400 (lib/wide.py); where the lake is one sees through it
    sprites/enemies/magma-drake-lake.png      the lake, the same size: a loop of 6, two in a row
    sprites/enemies/magma-drake-flood.png     what comes over the rock's rim when it dips, in cells of 440 x 310 that lie at (-100, 20): eight drawings, four in a row, in and out again
    sprites/enemies/magma-drake-beacon.png    the Ember Beacon, unlit, in cells of 56 x 84, its foot at (28, 70)
    sprites/enemies/magma-drake-coil.png      the Drake asleep round it, in cells of 176 x 116, the Beacon's foot at (88, 78): it breathes (4), opens an eye, lifts its head
    sprites/enemies/magma-drake-spew.png      the Drake as its lava goes round, in the cells of its own sheet: from 24 sides, the right one first, clockwise; a loop of 4
    sprites/enemies/magma-drake-caps.png      the two columns as this place has them, in cells of 44 x 68, their foot at (22, 56)
    sprites/enemies/magma-drake-key.png       a column of the floor, in cells of 24 x 40, the middle of its top at (12, 28): from 6 px down to 16 px up; four kinds of stone, the golden
                                              one (a loop of 4), the one it came down on, and those that hang together with the golden one
    sprites/enemies/magma-drake-stream.png    lava that is spat, in round bits, in cells of 32 x 32, their middle at (16, 16): 2 to 13 px; its edge, its body, its heart
    sprites/enemies/magma-drake-plunge.png    where it comes down, in cells of 144 x 104, its foot at (72, 68): a loop of 4
    sprites/enemies/magma-drake-pool.png      what stays there, in cells of 88 x 48, its middle at (44, 24): three of them, each as it cools (7)
    sprites/enemies/magma-drake-spout.png     and where the lake finds a way up between two columns, in cells of 104 x 152, its foot at (52, 128): nine drawings
    sprites/enemies/magma-drake-thud.png      a piece of its coat comes down, in cells of 128 x 88, its foot at (64, 60): seven drawings
    sprites/enemies/magma-drake-whump.png     what comes down, comes down hard, in cells of 208 x 124, its foot at (104, 84): seven drawings
    sprites/enemies/magma-drake-puff.png      dust, in cells of 36 x 36, its middle at (18, 18): four sizes, six drawings
    sprites/enemies/magma-drake-rubble.png    its old coat: pieces as they stand about, in cells of 60 x 68, their foot at (30, 54): four, and what is left of each
    sprites/enemies/magma-drake-lump.png      a piece that flies, in cells of 36 x 36, its middle at (18, 18): three of them, as they turn (4), and lying (1)
    sprites/enemies/magma-drake-tail.png      its old tail: it hasn't noticed yet, in cells of 72 x 56, its middle at (36, 38): eight ways, a hop of 6
    sprites/enemies/magma-drake-shard.png     splinters, in cells of 14 x 14: black (2), hot (2); they turn (4), and lie there (2)
    sprites/enemies/magma-drake-glint.png     a glint of gold, in cells of 16 x 16, its middle at (8, 8): five drawings
    sprites/enemies/magma-drake-word.png      what one hears, letter by letter (WORD), in cells of 22 x 26, its foot at (11, 20), two drawings each: the Drake's, and Lio's

    python3 -m handdrawn.drake.things [name ...]
"""
import math
import os
import random
import sys
from concurrent.futures import ProcessPoolExecutor

from PIL import Image

from builders.common import out
from handdrawn.golem.things import GLINTS, SHARDS, cloud, star, streaks
from handdrawn.golem.things import STROKES as HEARD
from handdrawn.scorpion.things import STROKES as THIN
from handdrawn.troll.things import LETTERS as FAT
from handdrawn.troll.things import oval
from lib.pen import Canvas, Part, compose, curve, flat, ribbon
from lib.plate import Frame
from lib.wide import HIGH, WIDE, X0, Y0, darker

from . import drawing
from .drawing import Eye, clamp, column, edged, loft, near, rock, step
from .drawing import cell as crust
from .palette import DARK, PAL
from .poses import poses
from .skeleton import Pose, View
from .views import HEAD, PARTS, VIEWS

TAU = math.tau
RIM = 14                                            # px of canvas round a cell, so that the pen has room at its edges
MORE = {'J': (33, 32, 52), 'K': (49, 48, 72), 'L': (63, 63, 89), 'M': (76, 77, 104), 'N': (93, 95, 123), 'O': (118, 121, 150), 'P': (152, 156, 184),                    # the floor: cold basalt
        'Q': (112, 62, 34), 'R': (198, 126, 44), 'S': (250, 202, 84), 'T': (255, 240, 176),                                                                              # gold: Lio's
        'U': (13, 11, 28), 'V': (22, 18, 44), 'W': (36, 29, 62), 'X': (168, 168, 214),                                                                                   # the night
        'A': (54, 44, 60), 'Y': (90, 78, 92), 'Z': (132, 118, 128), '9': (178, 164, 168), '0': (255, 255, 255)}                                                          # the Beacon's stone
INK = {**PAL, **MORE}
SHADE = {**DARK, 'P': 'N', 'O': 'M', 'N': 'L', 'M': 'K', 'L': 'J', 'K': 'J', 'J': 'o', 'T': 'R', 'S': 'R', 'R': 'Q', 'Q': 'o', 'X': 'W', 'W': 'U', 'V': 'U', 'U': 'o', '0': '9', '9': 'Y', 'Z': 'A', 'Y': 'A', 'A': 'o'}
DOWN = VIEWS['down']
COLD, WARM = Pose(heat=0), Pose(heat=1)


# ---- canvases
def room(w, h, x, y, dx=0, dy=0):
    return Canvas(w + 2 * RIM, h + 2 * RIM, x + RIM + dx, y + RIM + dy)


def cell(cv, parts, least=(), cut=False):
    parts = [p for p in parts if p.mask.getbbox()]
    im = flat(compose(parts, SHADE, least=least), INK) if parts else Image.new('RGBA', (cv.w, cv.h))
    x0, y0, x1, y1 = im.getbbox() or (RIM, RIM, RIM, RIM)
    if not cut and (min(x0, y0) < RIM or x1 > cv.w - RIM or y1 > cv.h - RIM):
        raise SystemExit(f'it is cut off: {x0 - RIM, y0 - RIM, x1 - RIM, y1 - RIM} in {cv.w - 2 * RIM, cv.h - 2 * RIM}')
    return im.crop((RIM, RIM, cv.w - RIM, cv.h - RIM))


def eye(cv, view=DOWN):
    e = Eye(cv, view)
    e.k, e.head, e.view = 1.0, 1.0, 'down'
    return e


def solid(w, h, x, y, lay, names=('it',), view=DOWN, cut=False):
    cv = room(w, h, x, y)
    e = eye(cv, view)
    lay(e)
    return cell(cv, [*e.parts(names).values()], cut=cut)


def dots(im, ox, oy, pts):
    """Sparks, by the pixel: (x, z up, tone, how big)"""
    px = im.load()
    for x, z, ch, n in pts:
        for a in range(n):
            for b in range(n):
                X, Y = near(ox + x) + a, near(oy - z) + b
                if 0 <= X < im.width and 0 <= Y < im.height:
                    px[X, Y] = (*INK[ch], 255)
    return im


# ---- the floor: columns, seen from above
LEFT, RIGHT, TOP, FOOT = -67, 307, 41, 290           # the rock's edges
UPS = range(-6, 17)                                 # px: so far a key goes down, and up
STONE = ['LKJMN', 'MLJNO', 'LKJNM', 'KKJLM']        # its top, its shade, the joint, its light, and what glitters on it


def keys():
    """Every column whose top is seen, back to front: (c, r, x, y). On the rock itself c goes from 1 to 23."""
    got = [(c, r, -72 + 16 * c, 50 + 12 * r + 6 * ((c + 1) % 2)) for c in range(-14, 39) for r in range(-2, 27)]
    return sorted(got, key=lambda q: (q[3], q[2]))


def kind(c, r):
    """Which stone it is."""
    return (0, 0, 1, 0, 2, 0, 3, 1, 0)[(c * 7 + r * 13 + (c * r) % 5) % 9]


ISLES = [(-124, 84, 27, 30), (-146, 172, 21, 17), (-112, 246, 17, 12), (-150, 306, 30, 26), (356, 66, 19, 15), (384, 132, 28, 33), (350, 206, 17, 11), (392, 262, 30, 28), (30, 336, 17, 5), (214, 340, 21, 7)]
# out in the lake: where, how far they go, and how high they stand


def rock_on(x, y):
    return LEFT <= x - 10 and x + 10 <= RIGHT and TOP <= y - 5 and y + 5 <= FOOT


def stands(c, r):
    """How high: the rock isn't level, and at its rim it goes down into the lake. Out there are a few isles, and the crater's wall stands round it all like the pipes of an organ.
    None: there is none."""
    x, y = -72 + 16 * c, 50 + 12 * r + 6 * ((c + 1) % 2)
    if rock_on(x, y):
        return (0, 1, 0, 2, 1, 0, 0, 1, 2, 0, 1)[(c * 5 + r * 3 + (c * c + r) % 7) % 11]
    n, some = (c * 31 + r * 17 + c * r) % 7, (c * 53 + r * 97 + c * c * 7) % 11
    out_ = max(LEFT - 2 - x, x - RIGHT - 2, y - FOOT - 2, TOP - y)
    if out_ < 19 and y > 30:                        # it goes down into it
        return None if n < 3 or 100 < x < 140 and y < 60 else (-7, -9, -8, -10)[n % 4]
    if y < 34:
        return None
    wall = max(-184 + 17 * math.sin(y / 29 + 1) + some * 1.6 - x, x - 424 + 17 * math.sin(y / 33 + 2.4) + some * 1.6)
    if wall > 0:
        return near(5 + wall * 1.4 + some * 2)
    if wall > -15 and n > 4:
        return -8
    for at, foot, w, high in ISLES:
        d = math.hypot((x - at) / w, (y - foot) / (w * .62))
        if d < 1:
            return max(1, near(high * (1 - d ** 1.7) + some * .5 - 1))
        if d < 1.35 and n > 3:
            return -8
    return None


def inside(dx, dy):
    """How far inside a column's edge that is (its corners lie at (+-11, 0) and (+-5, +-6))."""
    return min(11 - abs(dy) - abs(dx), 6 - abs(dy))


def top_tone(k, dx, dy):
    """One pixel of a column's top."""
    face, shade_, joint, light, glitter = STONE[k]
    m = inside(dx, dy)
    if m < 1:
        return joint if dx + dy * 1.4 > -3 else shade_
    if m < 2 and dx + dy * 1.6 < -4 and k != 3:
        return light
    if k == 2 and abs(dx - dy * .8 - 1) < .7 and dy > -3:                                                           # one that is cracked
        return shade_
    if k == 1 and (near(dx), near(dy)) in ((3, -2), (4, -2)):
        return glitter
    return face


def side_tone(dx, k=0):
    """And one under its edge: it has three sides that one sees."""
    return ('LKJJ' if k != 3 else 'KJJJ')[0 if dx < -5 else 1 if dx < 5 else 2]


def key(row, i):
    """A column by itself, so far up or down. row: its kind; from 4 the golden one; 8: where the Drake came down; 9: one of those that hang together with the golden one"""
    h, k = UPS[i], row if row < 4 else 0
    im = Image.new('RGBA', (24, 40))
    px = im.load()
    for y in range(40):
        for x in range(24):
            dx, dy = x + .5 - 12, y + .5 - 28
            up, ground = inside(dx, dy + h), inside(dx, dy)
            ch = None
            if h >= 0:
                if up >= 0:
                    ch = top_tone(k, dx, dy + h)
                elif abs(dx) <= 11 and -h < dy <= min(6, 11 - abs(dx)):                                                  # one of its sides
                    ch = side_tone(dx, k)
                    if dy + h < min(6, 11 - abs(dx)) + 1.2 and row < 4:
                        ch = 'J'
            elif ground >= 0:
                ch = 'o' if up < 0 and dy + h < 0 else top_tone(3 if k != 3 else k, dx, dy + h) if up >= 0 else 'J'
            if ch is None:
                continue
            if row in (4, 5, 6, 7):                 # it is loose, and light runs over it
                t = row - 4
                if up >= 0:
                    m, run = inside(dx, dy + h), (dx + 11) / 22 + (dy + h) / 30
                    lit = abs(run - (.1 + .27 * t)) < .13
                    ch = 'S' if m < 1 else 'T' if m < 2 and lit else ('T' if lit and m >= 2 and t < 3 else 'R' if m < 2.2 else ('R', 'S', 'R', 'R')[t] if (near(dx) + near(dy + h)) % 2 == 0 and m < 3.4 else 'R')
                else:
                    ch = 'R' if dx < -5 and h >= 0 else 'Q'
            if row == 9 and up >= 0 and inside(dx, dy + h) < 1:
                ch = 'S' if dx + dy + h < -2 else 'R'
            if row == 8:
                if up >= 0 and inside(dx, dy + h) < 1:
                    ch = 'G' if dx + dy + h < 0 else 'F'
                elif up >= 0 and inside(dx, dy + h) < 2:
                    ch = 'E'
                elif h < 0 and up < 0:
                    ch = 'F'
            px[x, y] = (*INK[ch], 255)
    return im


def crater():
    """The rock, the crater round it and the night over it. Where the lake is it is left open."""
    im = Image.new('RGBA', (WIDE, HIGH))
    px, rnd, sky = im.load(), random.Random(15), set()

    def put(x, y, ch):
        if X0 <= x < X0 + WIDE and Y0 <= y < Y0 + HIGH:
            px[x - X0, y - Y0] = (*INK[ch], 255)
    bowl = lambda x, w: 1 - math.exp(-((x - 120) / w) ** 2)                                                       # it is lowest behind the Beacon
    far = lambda x: 11 - 24 * bowl(x, 170) - 5 * math.sin(x / 31 + .6) - 3 * math.sin(x / 11 + 2) - 1.5 * math.sin(x / 4.6)               # its far wall, a jagged one
    for y in range(Y0, 32):                         # the night
        for x in range(X0, X0 + WIDE):
            step_ = (y + 48) / 17 + ((x * 3 + y * 5) % 8 - 3.5) / 26 * ((x + y) % 2)
            put(x, y, 'U' if step_ < 1.4 else 'V' if step_ < 2.6 else 'W')
            sky.add((x, y))
    for _ in range(150):
        x, y = rnd.randrange(X0 + 2, X0 + WIDE - 2), rnd.randrange(Y0 + 1, 12)
        if y < far(x) - 3:
            put(x, y, rnd.choice('XXOP'))
    for x in range(X0, X0 + WIDE):
        a = far(x)
        slope = far(x + 1) - a
        for y in range(Y0, 33):
            if y >= near(a):
                put(x, y, 'k' if slope < .1 else 'b')
                sky.discard((x, y))
    x, was = X0 - 3, 0                              # and before it, lower and darker, its pipes: they stand in groups, and here and there one has broken off
    while x < X0 + WIDE:
        w = rnd.choice((7, 9, 10, 12))
        was = rnd.uniform(-9, 5) if rnd.random() < .3 else was + rnd.uniform(-1.6, 1.6)
        top = min(29, near(20 - 20 * bowl(x + w / 2, 170) + was + (9 if rnd.random() < .12 else 0)))
        cuts = [top + rnd.randrange(6, 12) + n * rnd.randrange(9, 13) for n in range(5)]
        for X in range(x, x + w):
            u = (X - x + .5) / w
            for y in range(top + (1 if u < .14 or u > .86 else 0), 33):
                ch = 'L' if y < top + 1.5 and .14 < u < .86 else 'K' if u < .5 else 'J' if u < .86 else 'a'
                if y in cuts and u < .9:
                    ch = {'L': 'K', 'K': 'J', 'J': 'a'}.get(ch, ch)
                glow = 32 - y + (x * 7 % 5) * .5
                if glow < 5.5:                      # (the lake shines on their feet)
                    ch = 'D' if glow < 2.2 else 'C' if glow < 4 else 'B'
                put(X, y, ch)
                sky.discard((X, y))
        x += w
    ground = {}
    for c, r, x, y in keys():
        h = stands(c, r)
        if h is None:
            continue
        on, low = rock_on(x, y), h < 0
        k, deep = kind(c, r), 9 if not on or y > FOOT - 20 or low or x < LEFT + 17 or x > RIGHT - 17 or y < 54 else 3
        tall = 0 if on or low else h
        deep += tall
        for Y in range(y - 8 - max(0, h), y + 8 + deep - tall + abs(h if low else 0)):
            for X in range(x - 11, x + 11):
                dx, dy = X + .5 - x, Y + .5 - y
                m = inside(dx, dy + h)
                if m >= 0:
                    ch = top_tone(k, dx, dy + h)
                    if low:                         # nearly under: hot at its edge
                        ch = 'E' if m < 1 else 'D' if m < 2 else 'BC'[(X * 3 + Y * 5) % 7 == 0]
                    ground[X, Y] = ch
                elif dy + h > 0 and abs(dx) < 11 and dy + h < min(6, 11 - abs(dx)) + deep and not low:
                    down = dy + h - min(6, 11 - abs(dx))
                    left = deep - down
                    ch = side_tone(dx, k)
                    if tall and (near(down) + (c * 5 + r * 3 + (0 if dx < -5 else 4 if dx < 5 else 9)) % 13) % 14 == 9:                  # (basalt is cracked across, too)
                        ch = {'L': 'J', 'K': 'J', 'J': 'a'}[ch]
                    if deep > 3:
                        ch = ch if left > 5 else {'L': 'K', 'K': 'J', 'J': 'a', 'a': 'a'}[ch] if left > 3 else 'C' if left > 1.6 else 'D' if left > .6 else 'F'
                    ground[X, Y] = ch
    for (x, y), ch in ground.items():
        put(x, y, ch)
        sky.discard((x, y))
    for _ in range(80):                             # ash that lies about, and grit
        x, y, n = rnd.randrange(LEFT + 7, RIGHT - 13), rnd.randrange(56, 280), rnd.randrange(2, 4)
        for q in range(n):
            if ground.get((x + q, y)) in ('M', 'L'):
                put(x + q, y, {'M': 'N', 'L': 'M'}[ground[x + q, y]])
    for c, r, x, y in keys():                       # near its rim the lake shines up through the joints
        h = stands(c, r)
        d = min(x - LEFT, RIGHT - x, FOOT - y, y - TOP + 14)
        if h is None or h < 0 or not rock_on(x, y) or d > 40 or rnd.random() > .5 - d / 110:
            continue
        for Y in range(y - 7 - h, y + 7 - h):
            for X in range(x - 11, x + 11):
                dx, dy = X + .5 - x, Y + .5 - y + h
                if 0 <= inside(dx, dy) < 1 and dx + dy * 1.4 > -3 and ground.get((X, Y)) == 'J':
                    put(X, Y, 'D' if d > 18 or (X + Y) % 5 == 0 else 'E')
    for y in range(Y0, Y0 + HIGH):
        for x in range(X0, X0 + WIDE):
            c = px[x - X0, y - Y0]
            if c[3]:
                px[x - X0, y - Y0] = darker(c, x, y, side=205, over=72, first=0) if (x, y) in sky else darker(c, x, max(y, 0), over=60, row=y)
    return im


def open_water():
    """Where the lake is seen."""
    px = crater().load()
    return {(x, y) for y in range(24, Y0 + HIGH) for x in range(X0, X0 + WIDE) if not px[x - X0, y - Y0][3]}


BLISTERS = [(-76, 120, 0), (-82, 214, 3), (316, 166, 1), (318, 98, 4), (-50, 312, 2), (118, 310, 5), (276, 309, 0), (62, 35, 3), (178, 36, 1), (-108, 148, 2), (-128, 212, 5), (-10, 326, 1), (344, 156, 3), (366, 226, 0), (160, 330, 4),
            (330, 300, 2), (-96, 278, 4), (244, 36, 5), (-30, 35, 0)]
BLISTER = [['.F.', 'FGF'], ['.GG.', 'FHGF', 'FGGF'], ['.GGG.', 'GHHGF', 'GHGGF', '.FFF.'], ['G...G', '.....', 'F...F'], ['.....'], ['.....']]


def lake(i):
    """It moves slowly: plates of dull crust, and what lies under them comes up between them and goes down again. Further out it has a thicker skin."""
    im = Image.new('RGBA', (WIDE, HIGH))
    px, seen = im.load(), open_water()
    for x, y in seen:
        who, edge = crust(x + 2.2 * math.sin(y / 5 + TAU * i / 6), y * 1.9, 21, 4)
        k, off = math.sin(TAU * (i / 6 + who / 255)), max(LEFT - 14 - x, x - RIGHT - 14, y - FOOT - 20, 0)
        thin = 1 / (1 + off / 34)
        ch = 'G' if edge < (.9 + .5 * k) * thin else 'F' if edge < (2.1 + .8 * k) * thin else 'E' if edge < (4 + 1.4 * k) * thin else 'D'
        if ch == 'D' and (who % 3 == 0 and edge > 7 or off > 14 + who % 5 * 7):
            ch = 'C' if off < 44 + who % 4 * 9 or edge < 4 else 'B'
        if any((x + a, y + b) not in seen and X0 <= x + a < X0 + WIDE and y + b < Y0 + HIGH for a, b in (((1, 0), (-1, 0), (0, -1)) if off < 16 else ((0, -1),))):
            ch = ('G' if (x + y + i) % 4 else 'H') if off < 30 else 'F'                                          # it is bright where it touches the rock
        px[x - X0, y - Y0] = darker((*INK[ch], 255), x, max(y, 0), side=205, over=72)
    for x, y, late in BLISTERS:                     # and a blister now and then
        rows = BLISTER[(i + late) % 6]
        for b, row in enumerate(rows):
            for a, ch in enumerate(row):
                q = x - len(row) // 2 + a, y - len(rows) + b
                if ch != '.' and q in seen:
                    px[q[0] - X0, q[1] - Y0] = (*INK[ch], 255)
    return im


OVERFLOWS = [(12, 0), (30, 0), (43, 0), (46, 0), (45, 1), (44, 2), (42, 3), (39, 4)]                                 # how far in it comes, how much of it has cooled


SPILL = -100, 20, 440, 310                          # where its cell lies, and how big it is


def flood(i):
    """It comes over the rim, and runs back, and what it leaves goes black."""
    reach, cold = OVERFLOWS[i]
    x0, y0, w, h = SPILL
    im = Image.new('RGBA', (w, h))
    px = im.load()
    for y in range(33 if cold < 2 else TOP, y0 + h if cold < 2 else FOOT + 9):
        for x in range(x0, x0 + w) if cold < 2 else range(LEFT, RIGHT):
            sides = x - LEFT, RIGHT - 1 - x, y - TOP, FOOT - y
            d = min(sides)
            s = y if d in sides[:2] else x + 60
            if 0 < min(sides[0], sides[1]) < 36 and 0 < min(sides[2], sides[3]) < 36:                               # a round corner
                d = 36 - math.hypot(36 - min(sides[0], sides[1]), 36 - min(sides[2], sides[3]))
            wave = 2.6 * math.sin(s / 8.5 + (d in sides[1::2]) * 2) + 1.6 * math.sin(s / 3.7 + 1)
            far = reach + wave - d
            if far < 0 or d < 0 and max(LEFT - x, x - RIGHT + 1, TOP - y, y - FOOT - 9) > 11 + wave:                # (it is the lake again out there)
                continue
            who, edge = crust(x, y * 1.7, 13, 7)
            if cold < 2:                            # white where it comes, then it runs, then it carries plates of its old skin: the bigger, the further back
                plate, thick = crust(x + 3 * math.sin(y / 9), y * 1.8 + 3 * math.sin(x / 11), 25, 5)
                runs = math.sin(far / 5.2 - s / 23 + 1.7 * math.sin(s / 31)) + .5 * math.sin(s / 9 + far / 3)
                ch = 'H' if far < 1.8 - cold else 'G' if far < 4 - 2 * cold else 'F' if far < 9 else 'F' if runs > .75 - .01 * far else 'E'
                if far > 15 and thick > 2 + 30 / far and plate % 5 > (0 if far > 30 else 2):
                    ch = 'D' if thick < 4.4 or plate % 2 else 'C'
                elif far > 15 and thick < 1.2 and ch == 'E':
                    ch = 'F'
            else:                                   # it has a skin: big plates, and small ones where the front was
                plate, thick = crust(x + 3 * math.sin(y / 9), y * 1.8 + 3 * math.sin(x / 11), 25, 5) if far > 15 else (who, edge)
                if cold == 2:
                    ch = 'F' if thick < 1.3 else 'E' if thick < 2.6 else 'D' if thick < 5 or plate % 2 else 'C'
                elif cold == 3:
                    ch = 'E' if thick < 1.1 else 'D' if thick < 2 else 'C' if plate % 4 else 'B'
                else:
                    ch = 'D' if thick < .9 and plate % 2 else 'C' if plate % 3 == 0 else 'B' if plate % 3 == 1 and thick > 3 else None
            if ch:
                px[x - x0, y - y0] = (*INK[ch], 255)
    return im


# ---- the Beacon, and the Drake asleep round it
def six(r, z, turn=0):
    return [(r * math.cos(math.radians(turn) + TAU * i / 6), r * math.sin(math.radians(turn) + TAU * i / 6), z) for i in range(6)]


BUILT = ['step', 'plinth', 'shaft', 'collar', 'coal', 'basket']
RUNES = [(-6, 27, ['#..', '##.', '#.#', '##.', '#..']), (4, 27, ['#.#', '.#.', '#.#', '.#.', '.#.']), (-7, 18, ['.#.', '#.#', '#.#', '.#.', '#.#']), (4, 18, ['##.', '#.#', '##.', '#..', '#..'])]       # where in the picture


def beacon(e, at=(0, 0, 0)):
    """The dwarves built it: two steps, a shaft with runes on it, and an iron basket. There has been no fire in it for a long time. (It is laid out as the picture has it, whatever the view.)"""
    v = e.v
    f = Frame(at, (-v.s, v.c, 0), (-v.c, -v.s, 0), (0, 0, 1))
    snap = drawing.spot(v, at)

    def block(name, rows, tones, course=0):
        seen = loft(e, f, [six(r, z) for z, r in rows], snap)
        px = {q: tones[clamp(step(s.light, -.15, .25, .6) + (s.cap == 1), 0, 3)] for q, s in seen.items()}
        if course:                                  # its stones
            for q, s in seen.items():
                row, side = int(s.t // course), int((s.a + 180) // 60)
                if not s.cap and (s.t % course < 1 or abs((s.a + 180) % 60 - (18 if (row + side) % 2 else 42)) < 4.5 and s.t > course and row % 2 == side % 2):
                    px[q] = {tones[3]: tones[2], tones[2]: tones[1]}.get(px[q], tones[0])
        e.lay(name, seen, edged(px, seen, tones[:3], tones[1:]))
    block('step', ((0, 20), (4.4, 20)), 'oAYZ')
    block('plinth', ((4, 15), (10, 14.4)), 'oAYZ')
    block('shaft', ((10, 10.6), (34, 8.4)), 'oAYZ', 6)
    for x, z, rows in RUNES:
        for b, row in enumerate(rows):
            for a, ch in enumerate(row):
                k = near(v.at(*at)[0]) + x + a, near(v.at(*at)[1]) + z - b
                if ch == '#' and e.at.get(k, (0, 0, ''))[2] == 'shaft':
                    e.at[k] = e.at[k][0], 'o' if x > 0 else 'A', 'shaft', True
    block('collar', ((33.6, 11.6), (36.8, 12.2)), 'abcd')
    for q in range(8):                              # coal, long cold
        a = TAU * q / 8 + .3
        e.lay('coal', drawing.ball(e, f(5.6 * math.cos(a), 5.6 * math.sin(a), 39 + q % 3), 4.2, snap), lambda s: 'oabb'[step(s.light, 0, .5, .85)])
    ring_ = lambda r, z: [(r * math.cos(TAU * i / 16), r * math.sin(TAU * i / 16), z) for i in range(16)]
    for z, r in ((42.6, 12.8), (49, 14.8)):         # two hoops, the far half of each first
        e.lay('basket', loft(e, f, [ring_(r, z), ring_(r, z + 2.4)], snap, caps=False, inside=True), lambda s: 'aab'[step(s.light, .2, .8)])
    for q in range(8):                              # its bars
        a = TAU * q / 8 + .2
        e.lay('basket', drawing.rod(e, f(10.6 * math.cos(a), 10.6 * math.sin(a), 36), f(14.4 * math.cos(a), 14.4 * math.sin(a), 50), ((0, 1.4), (1, 1.4)), snap), lambda s: 'abcd'[step(s.light, -.1, .3, .7)])
    for z, r in ((42.6, 12.8), (49, 14.8)):
        e.lay('basket', loft(e, f, [ring_(r, z), ring_(r, z + 2.4)], snap, caps=False), lambda s: 'abcde'[step(s.light, -.1, .3, .6, .84)])


def stands_alone():
    return solid(56, 84, 28, 70, beacon, BUILT)


ROUND = [(-27, -6, 8), (-37, -17, 6), (-37, -31, 6), (-28, -43, 6), (-15, -49, 6)]                                  # its tail, round behind the Beacon


def coil(i):
    """Like a cat round a cold stove. Then something comes up the rock."""
    s = (0, 1, 1, 0, 0, 0)[i]
    kw = dict(at=(0, 0, -9 + s), feet={(1, 1): (24, 25, 0, 0), (1, -1): (25, -22, 0, 0), (-1, 1): (-17, 28, 0, 0), (-1, -1): (-17, -26, 0, 0)}, bend=10, look=30, nod=8, neck=(4, 5, -14 - .5 * s), eye='shut', flap=8, heat=.34 + .14 * s, swell=.4 + .5 * s, tail=ROUND)
    if i == 4:
        kw.update(eye='lit', heat=.6)
    if i == 5:
        kw.update(eye='mad', heat=.95, look=22, nod=-2, neck=(2, 3, -5), whirr=1, flap=40, tail=[(f - 1, r, z + 1) for f, r, z in ROUND])
    pose = Pose(coat=1, **kw)
    view = VIEWS['side']
    cv = room(176, 116, 88, 78)
    e = Eye(cv, view)
    e.k, e.head, e.view = pose.px(), HEAD[1], 'side'
    off = (0, 28, 0)                                # it lies before it
    ground = Pose.ground
    try:
        Pose.ground = lambda self: Frame(off).turned(yaw=self.turn)
        wear(e, pose)
    finally:
        Pose.ground = ground
    beacon(e)
    parts = e.parts([*PARTS, *BUILT], {n for n in PARTS if n.startswith('left')})
    return cell(cv, [*parts.values()])


# ---- the Drake, while its lava goes round
SIDES = 24
NAMES = ['side', 'down-side', 'down', 'down-side-left', 'side-left', 'up-side-left', 'up', 'up-side']               # from the right clockwise


def spew(row, i):
    """All that weight goes round with its head, and eight views would be far too few for that: each is drawn."""
    turn = 360 / SIDES * row
    name = NAMES[near(turn / 45) % 8]
    view, pose = View(-turn), poses('breath')[i]
    cv = room(164, 164, 82, 115)
    e = Eye(cv, view)
    e.k, e.head, e.view = pose.px(), HEAD[1], name
    wear(e, pose)
    far = 'left' if view.c > .3 else 'right' if view.c < -.3 else None
    on = e.parts([n for n in PARTS if n not in pose.gone], {n for n in PARTS if far and n.startswith(far)})
    return cell(cv, [*on.values()])


def wear(e, pose):
    """All of it."""
    drawing.body(e, pose)
    drawing.tail(e, pose)
    for pair in (1, -1):
        for side in (1, -1):
            drawing.leg(e, pose, pair, side)
    drawing.head(e, pose)
    for side in (1, -1):
        drawing.wing(e, pose, side)
    drawing.eyes(e, pose)


# ---- its coat, in pieces
def cluster(rows, w, h, x, y, pose=WARM):
    """Columns: (across the picture, to us, how thick, how high, lean to the side, lean to us, which, how far up it still glows)."""
    def lay(e):
        for X, Y, r, top, side, on, seed, hot in rows:
            o = (Y, -X, 0)                          # (the view from the front looks along its forward: the picture's right is its left)
            f = Frame(o).turned(pitch=on, roll=-side)
            column(e, pose, 'it', f, r, -1.5, top, seed, hot=hot, snap=drawing.spot(e.v, (0, 0, 0)))
    return solid(w, h, x, y, lay)


CAPS = [[(-7, -3, 6.6, 34, -2, 0, 1, 0), (5, -4, 7, 43, 2, 0, 2, 0), (-1, 4, 6.4, 27, 0, 3, 3, 0), (10.4, 3, 5.4, 19, 4, 3, 4, 0), (-11, 4, 5, 13, -4, 4, 5, 0)],
        [(6.6, -3, 6.6, 36, 2, 0, 2, 0), (-5, -4, 7, 41, -1, 0, 5, 0), (1, 4, 6.4, 30, 1, 3, 1, 0), (-10.4, 3, 5.4, 21, -4, 3, 3, 0), (11, 4, 5, 11, 5, 4, 4, 0)]]


def cap(k):
    return cluster(CAPS[k], 44, 68, 22, 56, COLD)


RUBBLE = [[(-8, -2, 6.4, 25, -8, 0, 1, 7), (4, -3, 7, 34, 6, 0, 2, 9), (0, 5, 6, 17, -2, 8, 3, 6), (12, 4, 5, 11, 12, 6, 4, 4)],
          [(7, -2, 6.8, 30, 10, 0, 5, 8), (-5, -2, 6.4, 22, -10, 0, 2, 7), (-1, 6, 6.4, 14, 0, 10, 1, 5), (-14, 4, 4.6, 9, -14, 5, 3, 4)],
          [(0, -3, 7.4, 37, 2, -2, 4, 10), (-10, 1, 5.8, 19, -14, 2, 1, 6), (10, 2, 5.8, 23, 13, 3, 3, 6), (1, 7, 5.2, 11, 3, 12, 2, 4)],
          [(-6, -3, 7, 31, -5, -3, 3, 8), (7, 0, 6.6, 26, 9, 2, 1, 7), (-13, 4, 5, 13, -14, 6, 5, 4), (1, 7, 5, 9, 0, 12, 4, 3)]]
LEFT_OF_IT = [[(x * 1.12, y * 1.1, r * .84, max(3.4, h * .17), side * 1.6, on * 1.5, seed, min(hot, 2)) for x, y, r, h, side, on, seed, hot in rows] for rows in RUBBLE]


def rubble(k, i):
    return cluster((RUBBLE, LEFT_OF_IT)[i][k], 60, 68, 30, 54)


def lump(k, i):
    """It turns over and over. Then it lies there."""
    long, thick = ((14, 6.6), (10, 7.4), (17, 5))[k]

    def lay(e):
        f = Frame().turned(yaw=20 + 40 * k, pitch=90 * i + 24 if i < 4 else 84, roll=30 - 14 * k + (24 * i if i < 4 else 0))
        column(e, Pose(heat=1.2 if i < 4 else .8), 'it', Frame(f(0, 0, -long / 2), f.f, f.r, f.u), thick, 0, long, k + 1, hot=5, snap=(0, 0))
        column(e, Pose(heat=1.2 if i < 4 else .8), 'it', Frame(f(thick * .9, thick * .5, -long / 2 + 2), f.f, f.r, f.u), thick * .7, 0, long * .62, k + 3, hot=3, snap=(0, 0))
    return solid(36, 36, 18, 18, lay)


def old_tail(view, i):
    """It hops along without its Drake."""
    u = TAU * i / 6
    up = (0, 5, 9, 7, 2, 0)[i]
    line = [(22 - 9.4 * k, 7 * math.sin(u + 1.15 * k), 7 + up * (.5 + .5 * math.sin(.7 * k + .6)) + (2.6 * k if k > 3 else 0)) for k in range(5)]
    pose = Pose(coat=1, heat=.7 + .3 * math.sin(u), tail=[(-q[0], q[1], q[2]) for q in line], gone=())
    cv = room(72, 56, 36, 38)
    e = Eye(cv, VIEWS[view])
    e.k, e.head, e.view = .84, 1, view
    pts = [(24 - 9.2 * k, 6.4 * math.sin(u + 1.1 * k), 6 + up * (.55 + .45 * math.sin(.8 * k + .5))) for k in range(6)]                 # from its torn end (ahead) to its club
    bits = [tuple(q) for q in pts]
    fine = [tuple(a + (b - a) * t / 3 for a, b in zip(p, q)) for p, q in zip(bits, bits[1:]) for t in range(3)] + [bits[-1]]
    pose.bits = lambda n=4: fine
    drawing.tail(e, pose)
    seen = drawing.rod(e, fine[1], fine[0], ((0, 9.4), (1, 9.8)), drawing.spot(e.v, drawing.big(e, fine[len(fine) // 2])), n=12)                              # it is hollow: there was a tail in it
    e.lay('tail', seen, lambda s: ('B' if math.hypot(s.p[0], s.p[1]) < 5.4 else 'D' if math.hypot(s.p[0], s.p[1]) < 7 else 'G') if s.cap == 1 else rock(s, -1))
    return cell(cv, [*e.parts(['tail', 'club']).values()])


# ---- lava
def disc(r, seed=0):
    """A round bit, by the pixel, its middle between four of them."""
    return [(x, y) for x in range(-15, 16) for y in range(-15, 16) if math.hypot(x + .5, y + .5) <= r + .35 * math.sin(4 * math.atan2(y + .5, x + .5) + seed)]


def stream(k, i):
    r = 2 + i
    im = Image.new('RGBA', (32, 32))
    px = im.load()
    for x, y in disc((r + 1, r - .6, r * .56 - .5)[k], i):
        ch = ('D', 'F', 'H')[k]
        if k == 1 and math.hypot(x + .5 + r * .2, y + .5 + r * .25) < r * .66:
            ch = 'G'
        if k == 2 and math.hypot(x + 1, y + 1) < r * .3:
            ch = 'I'
        px[16 + x, 16 + y] = (*INK[ch], 255)
    return im


def clots(cv, spots, name='clots', cools=0):
    """Lava that flies: round, white-hot where it is thick. (x, z, how big)"""
    p = Part(cv, name, edge='DDC'[cools], crease=False)
    low, mid, high, white = ('EFGH', 'EFGG', 'DEFF')[cools]
    for x, z, r in spots:
        p.fill(oval(r, r * 1.06, x, z, 14), low)
    for x, z, r in spots:
        if r > 1.4:
            p.tone(oval(r * .74, r * .78, x - r * .14, z + r * .16, 12), mid)
        if r > 2.6:
            p.tone(oval(r * .48, r * .5, x - r * .24, z + r * .28, 10), high)
        if r > 4.4:
            p.tone(oval(r * .24, r * .24, x - r * .3, z + r * .34, 8), white)
    return p


def tongues(cv, r, high, flare, n, back, seed=0, base=2.4, cools=0):
    """A crown of it: the half of it that is behind, or the half before us. r: its ring, high: its tips."""
    p = Part(cv, 'behind' if back else 'before', edge='DDC'[cools], crease=False)
    rnd = random.Random(seed)
    low, mid, light = ('EFG', 'DEF', 'CDE')[cools] if back else ('FGH', 'EFG', 'DEF')[cools]
    all_ = [(TAU * (k + .5 * rnd.random()) / n, high * (.55 + .45 * rnd.random()) * (1 if k % 2 else .7)) for k in range(n)]
    for a, t in sorted(all_, key=lambda q: -math.sin(q[0])):
        if (math.sin(a) > 0) != back:
            continue
        x, z = r * math.cos(a), r * .5 * math.sin(a)
        way = curve([(x, z, False), (x + flare * .3 * math.cos(a), z + t * .6, False), (x + flare * math.cos(a), z + t, False)], False, 6)
        m = len(way)
        w = [base * 2 * (1 - q / m) ** .7 + 1 for q in range(m)]
        p.fill(ribbon(way, w), low)
        p.tone(ribbon([(q - .5, s) for q, s in way], [v * .56 for v in w]), mid)
        p.tone(ribbon([(q - .7, s) for q, s in way[:m * 2 // 3]], [v * .26 for v in w[:m * 2 // 3]]), light)
        p.dot(*way[-1], light)
    return p


def bath(cv, r, i, seed=0, cools=0):
    """It lies on the floor, and moves: a pool that something stands in."""
    p = Part(cv, 'bath', edge='DDC'[cools], crease=False)
    low, mid, high = ('FGH', 'EFG', 'DEF')[cools]
    p.fill(oval(r, r * .5, 0, 0, 34, .05, seed + i), low)
    p.tone(oval(r * .78, r * .37, -.6, .5, 30, .07, seed + i + 1), mid)
    p.tone(oval(r * .46, r * .2, -1, .8, 24, .06, seed + i + 2), high)
    return p


def plunge(i):
    """Where all of that comes down: it is never done."""
    cv, rnd = room(144, 104, 72, 68), random.Random(8)
    r = (31, 33, 32, 30)[i]
    drops = []
    for q in range(19):
        a, t = TAU * (q + .4 * rnd.random()) / 19, ((i + q * 1.7 + rnd.random()) / 4) % 1
        far, high, big_ = 16 + 30 * t, 4 * (24 + 15 * rnd.random()) * t * (1 - t), (4 + 1.6 * rnd.random()) * (1 - .6 * t)
        drops.append((far * math.cos(a), 2 + far * .5 * math.sin(a) + high, big_, math.sin(a) > 0))
    return cell(cv, [bath(cv, r, i), tongues(cv, 21, 17 + 2 * (i % 2), 12, 13, True, i), clots(cv, [d[:3] for d in drops if d[3]], 'far'), tongues(cv, 21, 15 + 2 * (i % 2), 12, 13, False, i + 4),
                     clots(cv, [d[:3] for d in drops if not d[3]], 'near')])


POOLS = [[(0, 0, 27, 12.6), (-17, -3, 14, 7.6), (18, 4, 15, 7.4), (7, -7, 14, 5.6)], [(-5, 1, 23, 12.4), (16, -2.6, 17, 9.4), (-24, 4, 9, 5.2), (4, 8, 12, 4.6)],
         [(4, -1, 24, 11.6), (-18, 3, 15, 8.6), (25, -4.4, 10, 5.4), (-6, -8, 13, 4.6)]]


def pool(k, i):
    """It runs together, glows, gets a skin, goes black, and crumbles."""
    w, h = 88, 48
    cv = room(w, h, w // 2, h // 2)
    p = Part(cv, 'pool', edge=('D', 'D', 'D', 'C', 'B', 'o', 'o')[i], crease=False)
    grow = (1.06, 1, 1, .98, .96, .92, .8)[i]
    for x, z, a, b in POOLS[k]:
        p.fill(oval(a * grow, b * grow, x, z, 34, .05, k + x), 'FFEDCBa'[i])
    for x, z, a, b in POOLS[k]:
        p.tone(oval(a * .76 * grow, b * .7 * grow, x - .8, z + .6, 30, .07, k + x + (i % 2)), 'GGFEDCb'[i])
    if i < 3:
        for x, z, a, b in POOLS[k][:3]:
            p.tone(oval(a * .42, b * .36, x - 1.4 + (i % 2), z + .9, 20, .06, k), 'HHG'[i])
    im = cell(cv, [p])
    px = im.load()
    for y in range(h):
        for x in range(w):
            if not px[x, y][3]:
                continue
            if i in (3, 4, 5) and px[x, y][:3] in [INK[c] for c in 'EDCBab']:                                   # it gets a skin, and that cracks
                who, edge = crust(x, y * 1.7, 13, 3 + k)
                if edge < (1.7, 1.2, 0)[i - 3]:
                    px[x, y] = (*INK['GED'[i - 3]], 255)
                elif i == 5 and edge < 1:
                    px[x, y] = (*INK['o'], 255)
                elif i == 5 and edge > 3.4 and who % 2:
                    px[x, y] = (*INK['c'], 255)
            if i == 6 and crust(x, y * 1.6, 8, 5 + k)[0] % 5 > 1:                                               # crumbs
                px[x, y] = (0, 0, 0, 0)
    return im


def spout(i):
    """The lake finds a way up between two columns: it swells, shoots up, stands, breaks, and falls back in clots."""
    cv, rnd = room(104, 152, 52, 128), random.Random(21)
    cools = 0 if i < 6 else 1 if i < 8 else 2
    flies = []
    for q in range(17):                             # each of them has a way of its own, up and out and down
        a, out_, fast, big_ = TAU * (q + .5 * rnd.random()) / 17, 3.4 + 4.6 * rnd.random(), 44 + 16 * rnd.random(), 3.4 + 3.2 * rnd.random()
        t = i - 1.4 - .5 * rnd.random()
        x, z = out_ * t * math.cos(a), out_ * .5 * t * math.sin(a) + 14 + fast * t - 10 * t * t
        if t > .3 and z > -8 - out_ * t * .1:
            flies.append((x, z, max(1.1, big_ * (1.1 - .13 * t)), math.sin(a) > 0))
    parts = []
    r = (13, 19, 24, 26, 27, 27, 26, 24, 20)[i]
    if i < 8:
        parts.append(bath(cv, r, i, 3, cools))
    if i == 0:
        p = Part(cv, 'swell', edge='D', crease=False)
        p.fill(curve([(-12, -1), (-9, 8), (-2, 13), (6, 11), (12, 3), (12, -2), (4, -5.6), (-7, -5.4)]), 'F')
        p.tone(curve([(-9.4, 1), (-7, 8), (-1.6, 11.6), (4, 9.4), (5, 2), (-3, -1)]), 'G')
        p.tone(curve([(-7, 4), (-5, 8.4), (-1, 10), (1, 7), (-3, 3)]), 'H')
        parts += [p, clots(cv, [(-9, 17, 2.2), (4, 20, 2.8), (12, 12, 2)])]
    elif i < 5:
        top = (0, 52, 84, 88, 70)[i]
        foot = (0, -2, -2, -2, 30)[i]
        wide = [(0, 25, 23, 20, 9)[i], (0, 19, 18, 16, 14)[i], (0, 15, 15, 14, 13)[i], (0, 9, 13, 13, 9)[i]]
        sway = (0, 0, 1.6, -1.6, 1.2)[i]
        line = curve([(0, foot, False), (sway, foot + (top - foot) * .34, False), (-sway, foot + (top - foot) * .68, False), (0, top, False)], False, 5)
        n = len(line)

        def at(q):
            t = q / (n - 1) * 3
            k = min(2, int(t))
            return wide[k] + (wide[k + 1] - wide[k]) * (t - k)
        jet = Part(cv, 'jet', edge='D', crease=False)
        w = [at(q) for q in range(n)]
        jet.fill(ribbon(line, w), 'E')
        jet.tone(ribbon([(x - v * .1, z) for (x, z), v in zip(line, w)], [v * .76 for v in w]), 'F')
        jet.tone(ribbon([(x - v * .16, z) for (x, z), v in zip(line, w)], [v * .48 for v in w]), 'G')
        jet.tone(ribbon([(x - v * .2, z) for (x, z), v in zip(line, w)][:-1], [v * .2 for v in w][:-1]), 'H')
        for q in range(6):                          # skin that goes up with it
            t = (q / 6 + .29 * i) % 1
            k = min(n - 2, int(t * (n - 1)))
            x, z, v = line[k][0], line[k][1], w[k]
            s = (-.3, .26, .02, .34, -.12, .16)[q]
            jet.tone(ribbon([(x + s * v, z - 3), (x + s * v + .6, z + 4)], [1.8, 1.2]), 'D')
        parts += [tongues(cv, r * .72, (0, 20, 22, 18, 13)[i], 11, 11, True, 5), jet, clots(cv, [(x, z, b) for x, z, b, far in flies if far], 'far')]
        head = {1: [(-3, 52, 7), (4, 49, 6), (0, 60, 5)], 2: [(-6, 86, 8), (6, 84, 8), (0, 93, 8), (-1, 103, 5)], 3: [(-9, 89, 7.6), (8, 92, 7), (0, 97, 7), (3, 84, 7)], 4: [(-8, 70, 6), (5, 74, 6)]}[i]
        parts += [clots(cv, head, 'head'), tongues(cv, r * .72, (0, 17, 19, 16, 11)[i], 11, 11, False, 6), clots(cv, [(x, z, b) for x, z, b, far in flies if not far], 'near')]
    else:
        high = (12, 7, 3, 0)[i - 5]
        if high:
            parts += [tongues(cv, r * .74, high, 8, 11, True, 5, 2.2, cools), tongues(cv, r * .74, high * .9, 8, 11, False, 6, 2.2, cools)]
        parts.append(clots(cv, [(x, z, b) for x, z, b, _ in flies], 'flies', cools))
    im = cell(cv, parts)
    if 0 < i < 7:
        dots(im, 52, 128, [(a * (1 + .18 * i), 20 + b * min(3, i) * .34 - 2.4 * max(0, i - 3) ** 2, 'IHGFED'[min(5, i)], 1) for a, b in [(-14, 70), (11, 86), (-22, 44), (19, 58), (-7, 98), (26, 30), (6, 104), (-29, 24), (15, 40)]
                              if 20 + b * min(3, i) * .34 - 2.4 * max(0, i - 3) ** 2 < 124])
    return im


# ---- what comes down
def puff_at(w, h, x, y, dx, dz, r, tones, i, seed):
    """One ball of dust, off the middle."""
    cv = room(w, h, x, y, near(dx), -near(dz))
    return cloud(cv, r, tones, (.5, .56, .64, .74, .84, .94)[min(5, i)], (.74, .72, .62, .44, 0, 0)[min(5, i)], (.46, .46, .42, .36, .28, .18)[min(5, i)], seed, i)


def whump(i):
    """All of it at once: a flat white star, dust in a ring, grit, and the lava that it had in its cracks."""
    w, h, x, y = 208, 124, 104, 84
    cv, rnd, parts = room(w, h, x, y), random.Random(3), []
    out_, size, age = (34, 52, 66, 76, 82, 85, 86)[i], (9, 12, 13, 12, 10, 8, 6)[i], (0, 0, 1, 2, 3, 4, 5)[i]
    ring_ = sorted(((TAU * (q + .3 * rnd.random()) / 14, rnd.uniform(.86, 1.08), rnd.uniform(.8, 1.15), q) for q in range(14)), key=lambda q: math.sin(q[0]))
    for a, far, big_, q in ring_:
        parts.append(puff_at(w, h, x, y, out_ * far * math.cos(a), -out_ * far * .5 * math.sin(a) + size * .5 + 2 * i, size * big_, 'klmn' if i < 5 else 'kllm', age, q))
    if i < 3:
        parts.append(star(cv, 'flash', (58, 74, 44)[i], (24, 18, 7)[i], 11, 'nHm'[i], .42, 1))
        if i < 2:
            parts.append(star(cv, 'heart', (42, 44)[i], (17, 10)[i], 11, '0I'[i], .42, 1))
    im = cell(cv, parts)
    dots(im, x, y, streaks(rnd, 34, (i + .7) / 7.2, 88, 60, ('nmF', 'mnF', 'mFE', 'mlE', 'lED', 'lkD', 'kC')[i]))
    return im


def thud(i):
    """A piece of a mountain. The same, for a smaller one."""
    w, h, x, y = 128, 88, 64, 60
    cv, rnd, parts = room(w, h, x, y), random.Random(11), []
    out_, size, age = (15, 25, 32, 36, 38, 39, 40)[i], (7, 9, 9.6, 9, 7.6, 6, 4.6)[i], (0, 0, 1, 2, 3, 4, 5)[i]
    ring_ = sorted(((TAU * (q + .4 * rnd.random()) / 10, rnd.uniform(.84, 1.06), rnd.uniform(.8, 1.16), q) for q in range(10)), key=lambda q: math.sin(q[0]))
    ring_ = [q for q in ring_ if q[3] % (1, 1, 1, 1, 2, 3, 4)[i] == 0]                                         # (many of them come down at once: their dust is gone soon)
    for a, far, big_, q in ring_:
        if math.sin(a) <= 0:
            parts.append(puff_at(w, h, x, y, out_ * far * math.cos(a), -out_ * far * .5 * math.sin(a) + size * .5 + 2 * i, size * big_, 'klmn' if i < 5 else 'kllm', age, q))
    if i < 5:
        c = (0, 0, 0, 1, 2)[i]
        parts += [tongues(cv, (9, 13, 16, 18, 19)[i], (18, 28, 27, 18, 8)[i], (7, 14, 18, 20, 21)[i], 11, back, 9 - back, (2.6, 2.6, 2.2, 1.8, 1.4)[i], c) for back in (True, False)]
    for a, far, big_, q in ring_:
        if math.sin(a) > 0:
            parts.append(puff_at(w, h, x, y, out_ * far * math.cos(a), -out_ * far * .5 * math.sin(a) + size * .5 + 2 * i, size * big_, 'klmn' if i < 5 else 'kllm', age, q))
    if i < 2:
        parts += [star(cv, 'flash', (34, 40)[i], (15, 11)[i], 9, 'nH'[i], .42, 1), star(cv, 'heart', (24, 24)[i], (10, 6)[i], 9, '0I'[i], .42, 1)]
    im = cell(cv, parts)
    dots(im, x, y, streaks(rnd, 22, (i + .7) / 7.2, 50, 44, ('nmF', 'mnF', 'mFE', 'mlE', 'lED', 'lkD', 'kC')[i]))
    return im


PUFFS = 3.5, 6, 9, 13


def puff(k, i):
    cv, r = room(36, 36, 18, 18), PUFFS[k] * (.8, 1, 1.05, 1.05, 1, .9)[i]
    return cell(cv, [cloud(cv, r, 'klmn' if i < 4 else 'kllm', (.5, .56, .64, .74, .84, .94)[i], (.74, .72, .62, .44, 0, 0)[i], (.46, .46, .42, .36, .28, .18)[i], k, i)])


def shard(k, i):
    im = Image.new('RGBA', (14, 14))
    rows = SHARDS[k][i] if i < 4 else [['dcb', 'b..'], ['dc'], ['FE.', '.ED'], ['E']][k] if i == 4 else [['.b.', 'b.a'], ['b'], ['D.D'], ['D']][k]
    x0, y0 = 7 - len(rows[0]) // 2, 7 - len(rows) // 2
    px, got = im.load(), {(x0 + x, y0 + y): c for y, row in enumerate(rows) for x, c in enumerate(row) if c != '.'}
    for x, y in got:
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + a, y + b) not in got and i < 4 and k in (0, 2):
                px[x + a, y + b] = (*INK['oD'[k == 2]], 255)
    for (x, y), c in got.items():
        px[x, y] = (*INK[c], 255)
    return im


def glint(i):
    im = Image.new('RGBA', (16, 16))
    px = im.load()
    for y, row in enumerate(GLINTS[i]):
        for x, ch in enumerate(row):
            if ch != '.':
                px[6 + x, 6 + y] = (*INK[{'0': '0', '9': 'T', '8': 'S'}[ch]], 255)
    if i == 2:
        for x, y in ((8, 4), (8, 12), (4, 8), (12, 8)):
            px[x, y] = (*INK['S'], 255)
    return im


# ---- what one hears
WORD = 'WHUMPKRABONFTLC!'
STROKES = {**HEARD, **{ch: FAT[ch] for ch in 'UM'}, 'P': THIN['P'],
           'H': [[(1.6, .8), (1.6, 12.2)], [(8.4, .8), (8.4, 12.2)], [(1.6, 6.6), (8.4, 6.6)]],
           'W': [[(.8, 12.2), (2.6, .8)], [(2.6, .8), (5, 8)], [(5, 8), (7.4, .8)], [(7.4, .8), (9.2, 12.2)]]}


def word(tone, ch, i):
    """Fat strokes: the Drake's of hot stone, Lio's of gold. The second drawing is squashed: it lands."""
    cv = room(22, 26, 11, 20)
    p = Part(cv, 'letter', edge='o')
    low, mid, high = ('E', 'F', 'H') if tone == 0 else ('R', 'S', 'T')
    wide, tall = (1, 1) if i == 0 else (1.16, .82)
    ways = []
    for line in STROKES[ch]:
        way = [((x - 5) * wide, z * tall) for x, z in line]
        ways.append(curve([(x, z, False) for x, z in way], False, 4) if len(way) > 3 else way)
        p.fill(ribbon(ways[-1], [3.5] * len(ways[-1])), low)
    for way in ways:
        p.tone(ribbon([(x - .4, z + .4) for x, z in way], [2.1] * len(way)), mid)
    for way in ways:
        top = [(x - .7, z + .9) for x, z in way if z > 4 * tall]
        if len(top) > 1:
            p.tone(ribbon(top, [1.1] * len(top)), high)
    return cell(cv, [p])


ROWS = {'crater': [[(crater,)]],
        'lake': [[(lake, i + j) for i in range(2)] for j in (0, 2, 4)],
        'flood': [[(flood, i + j) for i in range(4)] for j in (0, 4)],
        'beacon': [[(stands_alone,)]],
        'coil': [[(coil, i) for i in range(6)]],
        'spew': [[(spew, r, i) for i in range(4)] for r in range(SIDES)],
        'caps': [[(cap, k) for k in range(2)]],
        'key': [[(key, k, i) for i in range(len(UPS))] for k in range(10)],
        'stream': [[(stream, k, i) for i in range(12)] for k in range(3)],
        'plunge': [[(plunge, i) for i in range(4)]],
        'pool': [[(pool, k, i) for i in range(7)] for k in range(3)],
        'spout': [[(spout, i) for i in range(9)]],
        'thud': [[(thud, i) for i in range(7)]],
        'whump': [[(whump, i) for i in range(7)]],
        'puff': [[(puff, k, i) for i in range(6)] for k in range(4)],
        'rubble': [[(rubble, k, i) for i in range(2)] for k in range(4)],
        'lump': [[(lump, k, i) for i in range(5)] for k in range(3)],
        'tail': [[(old_tail, v, i) for i in range(6)] for v in NAMES],
        'shard': [[(shard, k, i) for i in range(6)] for k in range(4)],
        'glint': [[(glint, i) for i in range(5)]],
        'word': [[(word, tone, ch, i) for ch in WORD for i in range(2)] for tone in range(2)]}


def _one(job):
    try:
        return job[0](*job[1:])
    except SystemExit as e:
        return f'{job[0].__name__}{job[1:]}: {e}'


def build(names=None):
    jobs = [(name, j, i, job) for name in names or ROWS for j, row in enumerate(ROWS[name]) for i, job in enumerate(row)]
    jobs.sort(key=lambda q: q[0] not in ('lake', 'flood', 'coil', 'spew'))
    with ProcessPoolExecutor(8) as ex:
        done = list(ex.map(_one, [q[3] for q in jobs], chunksize=1))
    if any(isinstance(q, str) for q in done):
        raise SystemExit('\n'.join(q for q in done if isinstance(q, str)))
    sheets = {}
    for (name, j, i, _), im in zip(jobs, done):
        if name not in sheets:
            sheets[name] = Image.new('RGBA', (im.width * len(ROWS[name][0]), im.height * len(ROWS[name])))
        sheets[name].paste(im, (i * im.width, j * im.height))
    for name, im in sheets.items():
        where = out('sprites', 'enemies', f'magma-drake-{name}.png')
        im.save(where, optimize=True)
        print('wrote', where, im.size, os.path.getsize(where) // 1024, 'KB')


if __name__ == '__main__':
    build(sys.argv[1:])
