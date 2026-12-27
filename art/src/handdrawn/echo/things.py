"""What the Echo's fight is played with, for the game (game/scripts/actors/last_night.gd, whispers.gd) and the preview page (page/js/combat-echo.js). The council hall of Concord is an
oval, and an oval has two places where one hears everything: what is said at the one, the walls bring to the other, and all of it at once. At the one stands the table, on the left.
At the other lies the Listening Stone. The brass lines in the floor are the ways that sound takes, from the table by the six seats to the Stone:

    sprites/enemies/echo-hall.png      the hall, the square of Concord round it and the drowned city, in cells of 800 x 400 (lib/wide.py), two in a row, three rows: a loop of 6, for the
                                       light of the sea wanders over it, and the kelp sways
    sprites/enemies/echo-stone.png     the Listening Stone, in cells of 72 x 44, its middle at (36, 22): still (1), it hums (3), it has heard (3)
    sprites/enemies/echo-knot.png      a shout that has come together there, in cells of 84 x 84, its foot at (42, 60): a loop of 6
    sprites/enemies/echo-burst.png     and how it bursts, in cells of the same size: four drawings; and the same in gold, as he answers
    sprites/enemies/echo-ghost.png     those who sat here, in cells of 48 x 48, their foot at (24, 42), six rows: they shout across the hall (6), are quiet (4), have been heard (4),
                                       and come or go (4). Three of them stand at the back and look at us, three stand before us with their backs to us
    sprites/enemies/echo-shout.png     what they shout, in cells of 76 x 60, its middle at (38, 30): as it is shouted (3), and as it comes back from the wall (3); and how either pops (3)
    sprites/enemies/echo-balloon.png   what they say, in cells of 44 x 36, its middle at (22, 18): "..." (3); and six signs, in gold
    sprites/enemies/echo-lamp.png      the lamp of a seat, in cells of 24 x 56, its foot at (12, 51): cold (4), snuffed (3), lit (4)
    sprites/enemies/echo-column.png    the two columns that still stand, in cells of 44 x 68, their foot at (22, 56)
    sprites/enemies/echo-fist.png      its fist, thrown, in cells of 104 x 128, its foot at (52, 108): five sizes, each falling (1), landed (1), lying there (1), and gone (3)
    sprites/enemies/echo-arc.png       where its arm has swept, in cells of 296 x 148, the table's middle at (148, 82): eight ways, four drawings; and the same, as its echo
    sprites/enemies/echo-bang.png      BOOM!, in cells of 256 x 164, its foot at (128, 96): six drawings, for each of the sizes in BANGS
    sprites/enemies/echo-medal.png     the six of its chain, as they fly, in cells of 18 x 18, their middle at (9, 9): a turn of 4; and in gold
    sprites/enemies/echo-shard.png     bits of a shout (2 kinds), and of an answer (2), in cells of 14 x 14: they turn (4), and lie there (2)
    sprites/enemies/echo-puff.png      smoke, in cells of 36 x 36, its middle at (18, 18): four sizes, six drawings
    sprites/enemies/echo-glint.png     a glint of gold, in cells of 16 x 16, its middle at (8, 8): five drawings
    sprites/enemies/echo-word.png      what one hears, letter by letter (WORD), in cells of 22 x 26, its foot at (11, 20), two drawings each: the Echo's, its echo's, and Lio's

    python3 -m handdrawn.echo.things [name ...]
"""
import math
import os
import random
import sys
from concurrent.futures import ProcessPoolExecutor

from PIL import Image

from builders.common import ROOT, out
from handdrawn.drake.things import STROKES as HEARD
from handdrawn.golem.things import GLINTS, SHARDS, cloud, star
from handdrawn.scorpion.things import STROKES as THIN
from handdrawn.troll.things import LETTERS as FAT
from handdrawn.troll.things import oval
from lib.pen import Canvas, Part, compose, curve, flat, ribbon
from lib.plate import Frame, ring, turned
from lib.wide import HIGH, WIDE, X0, Y0, darker

from .drawing import PEOPLES, SIGNS, Eye, clamp, loft, near, rod, step
from .palette import DARK, PAL
from .views import VIEWS

TAU = math.tau
RIM = 14                                            # px of canvas round a cell, so that the pen has room at its edges
MID, HALF, DEEP = (120, 172), 200, 86               # the hall lies on its side: its middle, half as wide, and half as deep as it looks (its ground lies at one to two)
TABLE, STONE = (18, 172), (222, 172)                # the two places
SEATS = [(-18, 98), (120, 76), (258, 98), (-27, 253), (120, 278), (267, 253)]                     # human, dwarf, merfolk, at the back; and before us beastkin, orc, elf
MORE = {'I': (14, 30, 44), 'J': (22, 44, 60), 'K': (30, 62, 78), 'L': (42, 82, 96), 'M': (62, 108, 118), 'N': (98, 146, 148), 'O': (150, 192, 184),                # the floor: green stone under water
        'A': (84, 74, 50), 'B': (138, 118, 70), 'C': (190, 166, 100),                                                                                             # brass, long under water
        'Q': (112, 62, 34), 'R': (198, 126, 44), 'S': (250, 202, 84), 'T': (255, 240, 176),                                                                       # gold: Lio's
        'U': (7, 13, 28), 'V': (11, 22, 42), 'W': (17, 34, 58), 'X': (26, 52, 80), 'Y': (44, 82, 110),                                                            # the sea
        'v': (30, 54, 88), 'w': (58, 96, 128), 'x': (104, 154, 172), 'y': (166, 210, 208), 'z': (226, 250, 240),                                                  # a memory
        '3': (34, 66, 58), '4': (58, 104, 76), '5': (104, 58, 78), '6': (156, 92, 100), '0': (255, 255, 255)}                                                     # seaweed, coral
INK = {**PAL, **MORE}
SHADE = {**DARK, 'O': 'M', 'N': 'L', 'M': 'K', 'L': 'J', 'K': 'I', 'J': 'I', 'I': 'o', 'C': 'A', 'B': 'A', 'A': 'I', 'T': 'R', 'S': 'R', 'R': 'Q', 'Q': 'o', 'z': 'x', 'y': 'w', 'x': 'v', 'w': 'v', 'v': 'v', '4': '3', '3': 'I', '6': '5', '5': 'I', '0': 'S'}
DOWN = VIEWS['down']
BRIGHTER = {'I': 'J', 'J': 'K', 'K': 'L', 'L': 'M', 'M': 'N', 'N': 'O', 'A': 'B', 'B': 'C', '3': '4', '5': '6', 'V': 'W', 'W': 'X', 'X': 'Y'}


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


def solid(w, h, x, y, lay, names=('it',), view=DOWN, cut=False, behind=()):
    cv = room(w, h, x, y)
    e = Eye(cv, view)
    lay(e)
    return cell(cv, [*behind, *e.parts(names).values()], cut=cut)


def put(im, x, y, ch):
    x, y = near(x), near(y)
    if 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((x, y), (*INK[ch], 255))


def rows(im, lines, x, y, table=None):
    """A few pixels, placed by hand."""
    for j, row in enumerate(lines):
        for i, ch in enumerate(row):
            if ch not in '. ':
                put(im, x + i, y + j, (table or {}).get(ch, ch))


# ---- the hall
def inside(x, y, k=0):
    """How far out that is in the oval, or in the k-th step round it: 1 is its rim."""
    return math.hypot((x - MID[0]) / (HALF + 12 * k), (y - MID[1]) / (DEEP + 8.5 * k))


def way_of(x, y):
    """Which way that is from its middle, over the ground, in degrees."""
    return math.degrees(math.atan2(2 * (y - MID[1]), x - MID[0])) % 360


def seat(i):
    """Where the wall is that a seat stands at."""
    x, y = SEATS[i]
    r = inside(x, y)
    return MID[0] + (x - MID[0]) / r, MID[1] + (y - MID[1]) / r


def to_line(x, y, a, b):
    """How far that is from the line from a to b (across the ground), and how far along it (0 to 1)."""
    ax, ay, bx, by = a[0], 2 * a[1], b[0], 2 * b[1]
    dx, dy, px, py = bx - ax, by - ay, x - ax, 2 * y - ay
    n = dx * dx + dy * dy
    t = clamp((px * dx + py * dy) / n, 0, 1)
    return math.hypot(px - t * dx, py - t * dy), t


def mess(*n):
    """A number from 0 to 1 that belongs to these."""
    q = 0
    for v in n:
        q = (q * 31 + int(v) * 7919 + 104729) % 1000003
    return (q * 48271 % 65521) / 65521


POSTS = [(106, 118), (134, 226)]                     # the two columns that still stand in it
PLINTHS = [(194, 135), (46, 209)]                    # where the other two stood
DRIFTS = [(-38, 214, 24, 9), (270, 146, 18, 7), (8, 122, 11, 4), (186, 240, 21, 6)]               # sand has come in
GONE = {2: [(33, 43), (150, 156)], 3: [(28, 52), (118, 130), (146, 162), (196, 207), (300, 306), (336, 343)]}                       # pieces of the steps that have broken off, in degrees


def floor_tone(x, y):
    """One pixel of the hall's floor."""
    dx, dy = x + .5 - MID[0], y + .5 - MID[1]
    e = inside(x + .5, y + .5)
    a = way_of(x + .5, y + .5)
    if e > .97:
        return 'M' if e < .985 and 170 < a < 300 else 'L'
    if e > .955 or .9 < e <= .912:
        return 'I'
    if e > .912:                                    # a band of small stones round it
        k = int(a / 3.6)
        return 'I' if a % 3.6 < .4 else 'LMLKMLNKLM'[int(mess(k) * 10)]
    for px, py in PLINTHS:
        r = math.hypot(x + .5 - px, 2 * (y + .5 - py))
        if r < 15:
            return 'I' if r > 13.4 or 8.6 < r < 9.8 else 'N' if r > 11.6 and dx + dy < px + py - sum(MID) else 'M' if r > 8 else 'K' if mess(x // 3, y // 2) < .8 else 'J'
    r1, r2 = math.hypot(x + .5 - TABLE[0], 2 * (y + .5 - TABLE[1])), math.hypot(x + .5 - STONE[0], 2 * (y + .5 - STONE[1]))
    for r, far, at in ((r1, 40, TABLE), (r2, 38, STONE)):
        q = math.degrees(math.atan2(2 * (y + .5 - at[1]), x + .5 - at[0])) % 360
        if far - 2.4 < r < far + 2.4:
            return 'C' if abs(r - far) < .8 and mess(int(q / 5), far) > .2 else 'B' if abs(r - far) < 1.5 else 'I'
        if r < far:
            return 'LK'[int(q / 30) % 2]
    for i in range(6):                              # the ways of the sound
        w = seat(i)
        for q in (TABLE, STONE):
            d, t = to_line(x + .5, y + .5, q, w)
            if d < 1.9:
                worn = mess(int(t * 23), i, q[0]) < .16
                return ('K' if worn else 'C' if d < .7 and mess(int(t * 31), i) > .45 else 'B') if d < 1.25 else 'J'
    row = int((y - 60) // 10)
    off = x + 700 + 11 * (row % 2) + 3 * (row % 3)
    col, u, v = off // 22, off % 22, (y - 60) % 10
    m = mess(row, col)
    if u == 0 or v == 0:
        return 'J'
    if m < .1 and abs((u - 11) - (v - 5) * (1.7 if m < .05 else -1.4)) < 1:                       # cracked
        return 'J'
    base = 'K' if m < .34 else 'L'
    if v == 1 and u < 20 or u == 1:
        return BRIGHTER[base] if m > .24 else base
    if .5 < m < .62 and 3 < u < 8 and 3 < v < 6:
        return 'K'
    return base


def steps_tone(x, y):
    """The steps round it, where they sat. None: the square outside."""
    dx, dy = x + .5 - MID[0], y + .5 - MID[1]
    a = way_of(x + .5, y + .5)
    k = next((k for k in (1, 2, 3) if inside(x + .5, y + .5, k) <= 1), None)
    if k is None or any(p < a + 2.2 * math.sin(y * .9) < q for p, q in GONE.get(k, [])) or k == 3 and any(p < a < q for p, q in GONE[2]):
        return None
    r = math.hypot(dx, dy)
    ux, uy = dx / r, dy / r
    lo, hi = (1 / math.hypot(ux / (HALF + 12 * q), uy / (DEEP + 8.5 * q)) for q in (k - 1, k))
    t = (r - lo) / (hi - lo)
    tall = .58 * abs(uy)
    rises = t < tall if uy < 0 else t > 1 - tall
    if rises:
        edge = t > tall - .14 if uy < 0 else t < 1 - tall + .14
        return 'I' if (t < .12 if uy < 0 else t > .9) else 'J' if not edge else 'K'
    if a % (9 - .5 * k) < .5:
        return 'J'
    edge = t < tall + .2 if uy < 0 else t > 1 - tall - .2
    if abs(uy) < .3 and abs(uy) < .04 + .26 * mess(int(a * 1.3), k, 3):                             # (at its two ends one looks along them)
        edge = False
    return ('N' if uy < 0 else 'M') if edge else 'L' if mess(int(a / (9 - .5 * k)), k) > .3 else 'K'


# ---- the drowned city, and the square round the hall
LAND = 60                                           # there its square ends, and the houses stand
FAR = [(-300, 44, 6, 'dome'), (-262, 14, -26, 'spire'), (-240, 34, 14, 'flat'), (-212, 26, -4, 'dome'), (-180, 13, -30, 'spire'), (-160, 38, 10, 'flat'), (-128, 24, 20, 'dome'), (-96, 14, -14, 'spire'),
       (-74, 30, 18, 'flat'), (-36, 34, 6, 'dome'), (4, 13, -20, 'spire'), (22, 32, 20, 'flat'), (60, 12, -6, 'spire'), (76, 40, 8, 'dome'), (122, 26, 22, 'flat'), (150, 14, -24, 'spire'), (170, 34, 14, 'dome'),
       (210, 24, 24, 'flat'), (238, 13, -10, 'spire'), (256, 36, 10, 'dome'), (298, 30, 20, 'flat'), (330, 14, -28, 'spire'), (348, 40, 6, 'dome'), (394, 30, 16, 'flat'), (428, 13, -18, 'spire'), (444, 38, 8, 'dome'),
       (486, 40, 18, 'flat')]                       # its houses, far away: x, how wide, their top
NEAR = [(-286, 50, -18, 'arches'), (-232, 26, -40, 'tower'), (-203, 52, 8, 'temple'), (-146, 38, 24, 'broken'), (344, 40, 20, 'broken'), (388, 58, 4, 'temple'), (450, 28, -34, 'tower'), (482, 52, -12, 'arches')]


def far_top(x):
    """How high the drowned city stands there, far away."""
    top = 999
    for x0, w, y, kind in FAR:
        u = (x - x0) / w
        if 0 <= u < 1:
            c = abs(u - .5) * 2
            top = min(top, y + (0 if kind == 'flat' else 7 * (1 - math.sqrt(max(0, 1 - c * c))) if kind == 'dome' else 22 * c))
            if kind == 'flat' and int(x - x0) % 4 < 2:
                top = min(top, y - 2)
    return top


def house(x, y):
    """One pixel of the houses at the square's edge, or None: a tower without its top, a front with columns, two rows of arches, a wall that has come down."""
    for x0, w, top, kind in NEAR:
        u, v = x - x0, y - top
        if not 0 <= u < w or y >= LAND + 3:
            continue
        side = 'K' if u < 2 else 'I' if u > w - 4 else 'J'                                         # lit from the left
        if kind == 'tower':
            if v < 5 * abs(math.sin(u * .31 + 1)) + 3 * mess(u // 3, x0):
                continue
            if v % 17 in (0, 1) and v > 8:
                return 'K' if v % 17 == 0 else 'I'
            if v > 14 and abs(u - w / 2) < 3 and v % 34 in (20, 21, 22, 23, 24, 25, 26, 27, 28):
                return 'U'
            return side if (v // 5 + u // 7) % 5 or (u + 3 * (v // 5)) % 7 else 'I'
        if kind == 'temple':
            peak = 15 * abs(u - w / 2) / (w / 2)
            if v < peak:
                continue
            if v < 16:                              # its gable
                return 'L' if v < peak + 1.5 else 'K' if v > 13 else 'I' if v < peak + 3.5 else 'J'
            if v < 20:
                return 'K' if v < 17 else 'J' if v < 19 else 'I'
            p = (u - 3) % 9
            if 2 < u < w - 3 and p < 5 and not (30 < u < 38 and v < 34):                            # its columns: one has lost its upper half
                return 'KJJIK'[int(p)] if p < 3.5 else 'I'
            return 'U' if v < 48 else 'I'
        if kind == 'arches':
            if v < (3 if int(u) % 8 < 4 else 0):
                continue
            if v < 6:
                return 'K' if v < 4 else 'I'
            q, r = (u + 2) % 16 - 8, (v - 6) % 30
            if 8 < r < 28 and math.hypot(q, min(0, r - 15)) < 5.4:
                return 'U'
            if 7 < r < 28 and math.hypot(q, min(0, r - 15)) < 6.6:
                return 'K' if q < 0 else 'I'
            return 'K' if r in (0,) else 'I' if r == 1 else side
        if v < 22 * (u / w) ** 1.6 + 4 * abs(math.sin(u * .7)) + 2 * mess(u // 2, x0):                                                     # broken: only a wall stands
            continue
        q, r = u - w * .34, v - 22
        if math.hypot(q, min(0, r - 6)) < 5 and 0 < r < 18:
            return 'V'
        return side if (v % 6 and (u + 4 * (v // 6 % 2)) % 9) else 'I'
    return None


def shaft(x, y, i):
    """Light falls down through the water."""
    return math.sin((x + y * .55) * .052 + .5 * math.sin(TAU * i / 6)) + .4 * math.sin((x + y * .5) * .13 + 2)


def sea_tone(x, y, i):
    """Over the houses, and between them."""
    lit = shaft(x, y, i) > .84
    ch = house(x, y)
    if ch:
        return BRIGHTER.get(ch, ch) if lit and ch in 'JK' and y < 30 else ch
    top = far_top(x)
    if y > top:
        if y > top + 5 and (x * 5 + 3) % 11 < 2 and (y - int(top)) % 9 in (4, 5, 6) and y < 44:       # their windows are dark
            return 'U'
        return 'W' if lit else 'V'
    return 'Y' if lit and y < 26 else 'X' if y < -6 + 5 * math.sin(x * .05 + TAU * i / 6) or lit else 'W'


def lump(x, y):
    """Soft hills, 0 to 1: where the sand lies."""
    return .5 + .28 * math.sin(x * .031 + 1.3 * math.sin(y * .043 + 1)) + .22 * math.sin(y * .067 + x * .017 + 2.1 * math.sin(x * .021 + 4))


def square_tone(x, y, i):
    """The square of Concord: big slabs, and the sand that the sea has laid over them. Darker than the hall, so that nobody takes it for a floor to walk on."""
    e = inside(x + .5, y + .5, 3)
    if y < LAND + 9:                                # at the houses' feet
        return 'V' if y < LAND + 5 or (x + y) % 2 else 'W'
    k = lump(x, y) + .09 * math.sin(x * .5 + y * 1.3) + (.2 if e < 1.05 and y > MID[1] else 0)
    if k > .6:                                      # sand, in ripples
        r = (y + 2.6 * math.sin(x * .062 + y * .02) + 1.3 * math.sin(x * .15)) % 7
        return 'Y' if r < 1 and k > .68 else 'X' if r < 3.6 or k > .8 else 'W' if (x + y) % 2 or k > .66 else 'V'
    if e < 1.07 and (x + .5 - MID[0]) + (y + .5 - MID[1]) > 0:                                      # the hall's own shade
        return 'V'
    row = (y + 48) // 14
    off = x + 700 + 17 * (row % 2) + 5 * (row % 3)
    u, v, m = off % 34, (y + 48) % 14, mess(row, off // 34, 5)
    if u < 1 or v < 1:
        return 'V'
    if m < .16 and abs((u - 17) - (v - 7) * (1.9 if m < .08 else -1.5)) < 1:
        return 'V'
    if v < 2 or u < 2:
        return 'X' if m > .4 else 'W'
    return 'W' if m > .22 or (x + y) % 2 else 'V'


def net(x, y, i):
    """Where the light of the sea falls just now."""
    p = TAU * i / 6
    n = math.sin(x * .085 + 1.7 * math.sin(y * .12 + p) + .6) + math.sin(y * .17 + 1.4 * math.sin(x * .07 - p) + 2) + .7 * math.sin((x + 1.6 * y) * .052 + p)
    return abs(n) < .085


# ---- what stands and lies out there
ROOF = 262, 132                                     # once a ring of columns bore a roof over it all
RINGED = [(180, 34), (198, 78), (216, 78), (234, 44), (252, 78), (270, 0), (288, 78), (306, 78), (324, 50), (342, 78), (0, 26), (18, 60), (36, 20), (54, 13), (126, 12), (144, 28), (162, 78)]                # which way, and how high they still are
BEAMS = [(198, 216), (288, 306)]                    # and here a piece of what they bore still lies on them
CORAL = [['..6.6..', '6.66.6.', '66.666.', '.66566.', '..655..', '..55...'], ['.6...6', '66.6.6', '.6665.', '..655.', '...5..'],
         ['....6...6..', '.6..66.66..', '.66.666.6.6', '6.666.6666.', '66.66.665..', '.665566.66.', '..66665665.', '...566655..', '....5555...', '.....55....']]
WEED = [['.4..', '.44.', '..4.', '.34.', '.3..', '.33.', '..3.', '..3.'], ['4...4', '44.44', '.4.4.', '.434.', '..33.', '..3..']]
BALUSTERS = [a for a in range(200, 341, 4) if not 207 < a < 214 and not 262 < a < 266 and not 318 < a < 326]


def at_ring(a, rx, ry):
    q = math.radians(a)
    return MID[0] + rx * math.cos(q), MID[1] + ry * math.sin(q)


def pillar(p, cx, foot, high, seed, half=9):
    """One of the ring of columns: fluted drums, one on the other; whole, with its head, or broken off."""
    whole = high >= 78
    for y in range(foot - 4, foot + 3):             # what it stands on
        w = half + (5 if y > foot - 2 else 3)
        for x in range(cx - w, cx + w + 1):
            p(x, y, 'N' if y in (foot - 4, foot - 1) and x < cx + 4 else 'M' if y in (foot - 4, foot - 1) else 'I' if y == foot + 2 or x > cx + w - 3 else 'K' if x < cx else 'J')
    for x in range(cx - half, cx + half + 1):
        u = (x - cx) / half
        jag = 0 if whole else near(5 * abs(math.sin(u * 2.1 + seed)) + 4 * mess(x // 3, seed) + 3 * u)
        for y in range(foot - high + jag, foot - 4):
            v = foot - y
            flute = (x - cx + 40) % 4
            ch = 'MLLKKJJII'[clamp(int((u + 1) / 2 * 9), 0, 8)]
            if flute == 0:
                ch = SHADE.get(ch, ch)
            elif flute == 2 and u < .2:
                ch = BRIGHTER.get(ch, ch)
            if v % 15 == 8:                         # where one drum stands on the next
                ch = 'I' if u > .1 else 'J'
            if y < foot - high + jag + 2 and not whole:
                ch = 'N' if u < .5 else 'M'
            if mess(x // 2, y // 3, seed) < .035:   # a chip
                ch = 'J' if u < .3 else 'I'
            p(x, y, ch)
    if whole:
        for y, w in ((-1, half + 1), (-2, half + 2), (-3, half + 4), (-4, half + 4), (-5, half + 5), (-6, half + 5)):
            for x in range(cx - w, cx + w + 1):
                p(x, foot - high + y + 1, 'O' if y == -6 and x < cx + 3 else 'N' if y == -6 else 'I' if y == -1 or x > cx + w - 2 else 'M' if x < cx - 2 else 'L' if x < cx + 5 else 'K')
    else:                                           # weed hangs from it
        rows_ = WEED[seed % 2]
        for j, row in enumerate(rows_):
            for q, ch in enumerate(row):
                if ch != '.':
                    p(cx - half + 2 + (seed * 5) % 11 + q, foot - high + 4 + j, ch)


def beam(p, a, b):
    """A piece of the roof's edge, from the head of one to the head of the other."""
    (x0, y0), (x1, y1) = a, b
    for x in range(near(x0) - 11, near(x1) + 12):
        y = y0 + (y1 - y0) * (x - x0) / (x1 - x0)
        end = 3 * mess(x // 2, 9) if x > x1 + 6 else 0
        for d in range(0, 14):
            ch = 'O' if d == 0 else 'N' if d == 1 else 'I' if d in (4, 13) else 'L' if d in (2, 3) else ('J' if (x - near(x0) + 99) % 12 < 5 and (x - near(x0) + 99) % 12 % 2 == 0 else 'K') if d < 11 else 'J'
            if d >= end:
                p(x, near(y) - 14 + d, ch)


def lying(p, x0, y0, long, r, lean, seed):
    """A piece of a column that has come down."""
    for x in range(-4, long + 5):
        for v in range(-r, r + 1):
            bend = math.sqrt(max(0, 1 - (v / r) ** 2)) * r * .42
            if not -bend - (2 * mess(v, seed) if x < 0 else 0) <= x <= long + bend:
                continue
            y = near(y0 + v * .9 + x * lean)
            t = (v + r) / (2 * r)
            if x > long - bend:                     # the end that we see
                p(x0 + x, y, 'M' if t < .3 else 'K' if t < .75 else 'J')
                continue
            ch = 'MLLKKJJII'[clamp(int(t * 9), 0, 8)]
            if v % 3 == 0:
                ch = SHADE.get(ch, ch)
            if (x + 3) % 15 == 0:
                ch = 'I'
            p(x0 + x, y, ch)
    for x in range(-3, long + 4):
        for d in (1, 2):
            p(x0 + x + 2, near(y0 + r * .9 + x * lean) + d, 'V')


def kelp(p, x, foot, high, seed, i):
    """A strand of it, that sways: two waves run up it, one after the other."""
    for h in range(high):
        way = .5 + 2.6 * (h / high) * math.sin(TAU * i / 6 - h * .11 + seed) + 3 * math.sin(h * .05 + seed)
        X, y = near(x + way), foot - h
        thick = 2 if h < high * .7 else 1
        for d in range(thick):
            p(X + d, y, '4' if d == 0 and h > 8 else '3')
        if h % 7 == seed % 7 and 5 < h < high - 3:  # its leaves
            s = 1 if (h // 7) % 2 else -1
            for q in range(1, 5):
                p(X + s * q + (1 if s > 0 else 0), y - q // 2 - 1, '4' if q > 1 else '3')
                if q < 4:
                    p(X + s * q + (1 if s > 0 else 0), y - q // 2, '3')


KELP = [(-176, 330, 74), (-184, 338, 58), (-168, 340, 47), (-118, 318, 40), (-126, 322, 55), (402, 326, 70), (410, 334, 52), (394, 338, 44), (352, 316, 38), (-188, 214, 46), (-196, 220, 62), (424, 212, 58), (432, 218, 44),
        (-152, 118, 34), (392, 112, 36), (-246, 300, 80), (486, 296, 76), (-228, 330, 50), (468, 330, 56)]
CORALS = [(-104, 288, 2), (-72, 300, 0), (-88, 296, 1), (318, 302, 2), (336, 294, 0), (300, 306, 1), (-150, 262, 2), (388, 252, 2), (372, 262, 1), (12, 312, 1), (228, 314, 0), (-160, 150, 1), (404, 160, 0), (70, 322, 2), (182, 326, 1)]
WEEDS = [(-60, 292, 0), (-118, 270, 1), (290, 298, 0), (330, 276, 1), (-20, 306, 0), (258, 310, 1), (110, 318, 0), (-134, 206, 0), (374, 206, 1), (-96, 132, 1), (340, 126, 0), (150, 312, 1)]


def hall(i):
    im = Image.new('RGB', (WIDE, HIGH), NIGHT_SEA)
    px, sky = im.load(), set()

    def p(x, y, ch):
        if X0 <= x < X0 + WIDE and Y0 <= y < Y0 + HIGH and ch not in '. ':
            px[x - X0, y - Y0] = INK[ch]
            sky.discard((x, y))
    for y in range(Y0, Y0 + HIGH):
        for x in range(X0, X0 + WIDE):
            if inside(x + .5, y + .5) <= 1:
                ch = floor_tone(x, y)
                for sx, sy, w, h in DRIFTS:
                    e = math.hypot((x - sx) / w, (y - sy) / h) + .12 * math.sin(x * .5 + sy) + .1 * math.sin(y * .9 + x * .2)
                    if e < 1:
                        ch = 'N' if e < .55 and (x + 2 * y) % 5 == 0 else 'M' if e < .86 or (x + y) % 2 else ch
                if net(x, y, i):
                    ch = BRIGHTER.get(ch, ch)
            else:
                ch = steps_tone(x, y)
                if ch is None:
                    ch = sea_tone(x, y, i) if y < LAND + 3 else square_tone(x, y, i)
                    if y >= LAND + 9 and net(x, y, i):
                        ch = BRIGHTER.get(ch, ch)
                elif net(x, y, i) and ch != 'I':
                    ch = BRIGHTER.get(ch, ch)
            px[x - X0, y - Y0] = INK[ch]
            if y < LAND + 3 and house(x, y) is None:
                sky.add((x, y))
    stand = []                                      # whatever stands about, back to front
    heads = {}
    for n, (a, high) in enumerate(RINGED):
        if high:
            x, y = at_ring(a, *ROOF)
            heads[a] = (near(x), near(y) - high - 6)
            stand.append((near(y), lambda x=near(x), y=near(y), high=high, n=n: pillar(p, x, y, high, n)))
    for a, b in BEAMS:
        (x0, y0), (x1, y1) = heads[a], heads[b]
        stand.append((max(y0, y1) + 90, lambda q=(x0, y0), r=(x1, y1): beam(p, *((q, r) if q[0] < r[0] else (r, q)))))
    for x, y, high in KELP:
        stand.append((y, lambda x=x, y=y, high=high: kelp(p, x, y, high, x % 13, i)))

    def few(lines, x, y):
        for j, row in enumerate(lines):
            for q, ch in enumerate(row):
                p(x + q, y + j - len(lines), ch)
    for x, y, k in CORALS:
        stand.append((y, lambda x=x, y=y, k=k: few(CORAL[k], x, y)))
    for x, y, k in WEEDS:
        stand.append((y, lambda x=x + (1 if i in (1, 2) and k == 0 else 0), y=y, k=k: few(WEED[k], x, y)))
    for x, y, long, r, lean, seed in ((26, 306, 46, 7, .04, 1), (-172, 288, 40, 8, -.12, 2), (346, 330, 34, 7, .1, 3), (206, 334, 26, 6, -.05, 4), (-60, 338, 30, 6, .02, 5)):
        stand.append((y + r, lambda x=x, y=y, long=long, r=r, lean=lean, seed=seed: lying(p, x, y, long, r, lean, seed)))
    rails = []
    for a in range(1960, 3440):                     # the rail along the back
        if not any(q < a / 10 < b for q, b in ((206, 215), (261, 267), (317, 327))):
            q = math.radians(a / 10)
            k = 1 / math.hypot(math.cos(q) / (HALF + 34), math.sin(q) / (2 * (DEEP + 23)))
            rails.append((MID[0] + k * math.cos(q), MID[1] + k * math.sin(q) / 2))

    def rail():
        for x, y in rails:
            for d, ch in ((0, 'N'), (1, 'L'), (2, 'I')):
                p(near(x), near(y) - 10 + d, ch)
        for a in BALUSTERS:
            q = math.radians(a)
            k = 1 / math.hypot(math.cos(q) / (HALF + 34), math.sin(q) / (2 * (DEEP + 23)))
            few(['MK', 'LJ', 'NK', 'NK', 'MK', 'LJ', 'MK', 'NLJ'], near(MID[0] + k * math.cos(q)) - 1, near(MID[1] + k * math.sin(q) / 2) + 1)
    stand.append((62, rail))
    for _, it in sorted(stand, key=lambda q: q[0]):
        it()
    for y in range(Y0, Y0 + HIGH):
        for x in range(X0, X0 + WIDE):
            c = px[x - X0, y - Y0]
            px[x - X0, y - Y0] = darker(c, x, y, side=205, over=72, first=0) if (x, y) in sky else darker(c, x, max(y, 0), side=205, over=60, row=y)
    return im


NIGHT_SEA = (11, 22, 42)


# ---- the Listening Stone
def stone(i):
    """i: 0 it is still; 1 to 3 it hums, rings run in; 4 to 6 it has heard, and is all gold."""
    im = Image.new('RGBA', (72, 44))
    for y in range(44):
        for x in range(72):
            gx, gy = x + .5 - 36, 2 * (y + .5 - 22)
            r, a = math.hypot(gx, gy), math.atan2(gy, gx)
            if r > 30:
                if r < 34 and y > 22 and math.hypot(gx, 2 * (y - 1.5 - 22)) <= 30:                       # it stands a little out of the floor
                    put(im, x, y, 'I')
                continue
            turn = (r / 6.4 - a / TAU - .1) % 1
            lit = gx * -.6 + gy * -.8 > 4
            ch = 'O' if r > 28 and lit else 'N' if r > 26.4 else 'I' if r > 24.8 else 'M' if turn > .42 else 'B' if turn > .1 else 'J'
            if r < 24.8 and ch == 'B' and .3 < turn:
                ch = 'C'
            if r < 5.4:
                ch = 'I' if r < 3.6 else 'C'
            if 1 <= i <= 3:
                k = (r / 9 + i / 3) % 1
                if k < .34 and r > 4:
                    ch = {'M': 'O', 'N': 'O', 'O': 'z', 'B': 'z', 'C': 'z', 'J': 'M', 'I': 'K'}[ch]
            if i > 3:
                ch = {'O': 'T', 'N': 'S', 'M': ('N', 'S', 'R')[i - 4], 'B': 'S', 'C': 'T', 'J': 'Q', 'I': 'Q'}[ch] if r > 3.6 else 'T'
            put(im, x, y, ch)
    return im


# ---- a shout: jagged
def jagged(cv, name, r, n, i, edge='o', ch='f', wide=1.0, z=0.0, deep=.66):
    """A balloon with as many points; no two of them alike, and in each drawing they are others."""
    p = Part(cv, name, edge=edge, crease=edge is not None)
    pts = []
    for q in range(2 * n):
        a = TAU * q / (2 * n) + .11 * math.sin(q * 2.4 + i * 2.1)
        k = r * (1 + .13 * math.sin(q * 1.7 + i * 2.6)) if q % 2 == 0 else r * deep
        pts.append((k * wide * math.cos(a), z + k * math.sin(a)))
    p.last = pts
    return p.fill(pts, ch)


def scribble(p, r, i, tones, z=0.0):
    """What is in it: nobody could say."""
    for k, ch in enumerate(tones):
        a = TAU * (k / len(tones) + i / 6)
        p.line([(r * .62 * math.cos(a + .5 * q) * (1 - .1 * q), z + r * .52 * math.sin(a + .5 * q) + (1.6 if q % 2 else -1.6)) for q in range(6)], ch)
    return p


def knot(i):
    cv, z = room(84, 84, 42, 60), 18
    p = jagged(cv, 'it', (21, 23, 21, 25, 22, 23)[i], 11, i, ch='s', z=z, deep=.64)
    for r, ch in ((16.4, 't'), (11, 'g'), (5.4, '0')):
        p.tone([(r * (1 if q % 2 == 0 else .7) * math.cos(TAU * q / 18 + i), z + r * (1 if q % 2 == 0 else .7) * math.sin(TAU * q / 18 + i)) for q in range(18)], ch)
    return cell(cv, [scribble(scribble(p, 20, i, 's', z), 15, i + 2, 't', z)])


def burst(gold, i):
    cv, z = room(84, 84, 42, 60), 18
    tones = '0TSR' if gold else '0gts'
    if i == 0:
        p = star(cv, 'it', 36, 21, 10, '0', .92, z, .2)
        p.edge = 'o'
        return cell(cv, [p], cut=True)
    parts = []
    for q in range(22):                             # lines that fly out, long at first, then short
        a, far = TAU * (q + .4 * math.sin(q * 2.7)) / 22 + .1, 1 + .16 * math.sin(q * 1.9)
        r0, r1 = (v * far for v in ((13, 36), (25, 40), (35, 42))[i - 1])
        s = Part(cv, 'lines', edge=None, crease=False)
        s.fill(ribbon([(r0 * math.cos(a), z + r0 * .92 * math.sin(a)), (r1 * math.cos(a), z + r1 * .92 * math.sin(a))], ((1.4, 2.8), (1.2, 2), (1, 1.2))[i - 1]), tones[i] if q % 3 else tones[i - 1])
        parts.append(s)
    return cell(cv, parts, cut=True)


# ---- those who sat here: the people of the six lands, as the hall remembers them
FOLK = [('npc/wickhaven/king.png', 0), ('npc/embermines/thane-brokk.png', 0), ('npc/saltmere/caravan-merfolk.png', 8), ('npc/mossback/wolf-villager.png', 0), ('npc/frostpeak/orc-villager.png', 0),
        ('npc/sylvanreach/elf-harpist.png', 0)]     # the cast's sheets, and so far one stands lower (the merfolk of today ride in tubs of water; here is water enough)
CUT = [30, 28, 25, 30, 31, 31]                       # so much of each is seen, from the head down
FIRST = 'human dwarf merfolk beastkin orc elf'.split()


def folk(k, row, f):
    """One drawing of one of them, off its sheet, 64 x 56."""
    path, _ = FOLK[k]
    return Image.open(os.path.join(ROOT, 'sprites', *path.split('/'))).convert('RGBA').crop((f * 64, row * 56, f * 64 + 64, row * 56 + 56))


def faded(im, k, table, at, thin=0.0, up=0, on=None):
    """It in the tones of a memory, from the head down, and it ends in mist. at: where its feet are in the cell; thin: so much of it isn't there yet"""
    res = Image.new('RGBA', (48, 48))
    top = im.getbbox()[1]
    dx, dy = at[0] - 32, at[1] - 46 + FOLK[k][1] - up
    foot = top + CUT[k]
    src = im.load()
    for y in range(56):
        for x in range(64):
            r, g, b, a = src[x, y]
            if a < 128 or y >= foot + 1:
                continue
            down = foot - y
            wave = 1.6 * math.sin(x * .9 + (on or 0)) + 1.2 * math.sin(x * .43 + 2)
            if down < 3.6 + wave or down < 8 + wave and (x + y) % 2 or down < 5.6 + wave and (x * 2 + y) % 3:
                continue
            if thin and mess(x // 2, y // 2, k) < thin:
                continue
            v = .3 * r + .56 * g + .14 * b
            ch = table[step(v, 52, 92, 136, 190)]
            X, Y = x + dx, y + dy
            if 0 <= X < 48 and 0 <= Y < 48:
                res.putpixel((X, Y), (*INK[ch], 255))
    return res


def ghost(k, i):
    back = k > 2                                    # it stands before us, and looks into the hall (the sheets' rows: 0 to 3 it stands there, 8 to 11 it talks: down, left, right, up)
    faces, way = (11, -1) if back else (8, 1)
    if i < 6:                                       # it shouts: it leans out over the hall, and shakes its fist
        lean, up = (0, 2, 3, 3, 2, 1)[i], (0, 1, 1, 0, 0, 0)[i]
        im = faded(folk(k, faces, i), k, 'vwxyz', (24 + way * (lean // 2), 42), up=up, on=i)
        head = im.getbbox()[1]
        z = (13, 6, 3, 4, 9, 12)[i]                 # (its fist: so far under the top of its head)
        x0, y0, x1, y1 = 24 + way * (lean // 2 + 6), head + 19, 24 + way * (lean + 11), head + z
        way_ = [(x0 + (x1 - x0) * u + way * 2.6 * math.sin(math.pi * u), y0 + (y1 - y0) * u, 2.6 - .5 * u) for u in (q / 14 for q in range(15))]
        for grow, low, high in ((1, 'v', 'v'), (0, 'w', 'x')):                                     # an arm in its sleeve, lit from the upper left
            for x, y, w in way_:
                for dy in range(-4, 5):
                    for dx in range(-4, 5):
                        if math.hypot(dx, dy) <= w - .9 + grow:
                            put(im, x + dx, y + dy, high if dx + dy < 1 else low)
        fist_ = ['.vvvvv.', 'vzyvyxv', 'vzyvyxv', 'vyyvxxv', 'vyxxxwv', '.vvvvv.']
        rows(im, fist_ if way < 0 else [r[::-1].translate(str.maketrans('zx', 'xz')) for r in fist_], near(x1) - 3, near(y1) - 4)
        return im
    if i < 10:                                      # it is quiet, and looks at him
        return faded(folk(k, 3 if back else 0, (i - 6) * 2), k, 'vwxyz', (24, 42), on=i)
    if i < 14:                                      # somebody has listened (and she turns round to us)
        return faded(folk(k, 8, (0, 1, 2, 1)[i - 10]), k, 'QRSTT', (24, 42), up=(0, 1, 1, 0)[i - 10], on=i)
    return faded(folk(k, faces, 0), k, 'vwxyz', (24, 42), (.82, .6, .36, .14)[i - 14], up=(-3, -2, -1, 0)[i - 14], on=i)


# ---- what they say
def shout(kind, i):
    cv = room(76, 60, 38, 30)
    if kind < 2:                                    # shouted; and it comes back smaller
        r, n, k = (21, 14.6)[kind], (13, 11)[kind], (1.5, 1.06)[kind]
        p = jagged(cv, 'it', r, n, i, ch=('f', 'e')[kind], wide=1.3, deep=.74)
        p.tone([(x * .9 - .8 * k, z * .88 + 1.1 * k) for x, z in jagged(cv, 'light', r, n, i, wide=1.3, deep=.74).last], ('g', 'f')[kind])
        z = 4.8 * k
        for q, x in enumerate((-r * .66, 0, r * .66)):                                           # a word, and another, and none of them means anything
            if (q + i) % 3 == 1:
                p.tone(ribbon([(x - 2 * k, z), (x + 2 * k, z * .34), (x - 2 * k, -z * .3), (x + 2 * k, -z)], [1.5 * k] * 4), 'b')
            else:
                p.tone([(x - 1.2 * k, z), (x + 1.2 * k, z), (x + .8 * k, -z * .2), (x - .8 * k, -z * .2)], 'b')
                p.tone([(x - .9 * k, -z * .56), (x + .9 * k, -z * .56), (x + .9 * k, -z), (x - .9 * k, -z)], 'b')
        return cell(cv, [p])
    k = (1.5, 1.06)[kind - 2]                       # it pops
    p = star(cv, 'it', (15, 18, 19)[i] * k, (9, 8, 6)[i] * k, 11, ('0', 'g', 'e')[i], .84, 0, .3 * i)
    if i:
        q = Part(cv, 'hole', edge=None, crease=False).fill(oval((0, 10, 15)[i] * k, (0, 8, 12.6)[i] * k, 0, 0, 20, .14, i), '0')
        p.mask.paste(0, (0, 0), q.mask)
    return cell(cv, [p], cut=True)


def balloon(kind, i):
    cv = room(44, 36, 22, 18)
    p = Part(cv, 'it')
    p.fill(oval(12, 8.6, 0, 2), 'T' if kind else 'z')
    p.fill([(-3.4, -4), (3.4, -4), (0, -12)], 'T' if kind else 'z')
    p.tone(oval(12, 8.6, 1.4, .4), 'S' if kind else 'z')
    p.tone(oval(11, 7.4, -.4, 2.8), 'T' if kind else 'z')
    if not kind:                                    # somebody has something to say
        for k in range(i + 1):
            p.stamp(['bb', 'bb'], -7 + 6 * k, 3)
    else:
        p.stamp([row.replace('#', 'Q').replace('o', 'R') for row in SIGNS[FOLKS[kind - 1]]], -2, 5 - (i == 1))
    return cell(cv, [p])


FOLKS = ['lantern', 'hammer', 'waves', 'paw', 'mountain', 'leaf']                                 # the signs, in the order of the seats


# ---- a seat's lamp
def lamp(i):
    """0 to 3: a cold little flame; 4 to 6: out; 7 to 10: it burns for one who was heard"""
    im = Image.new('RGBA', (24, 56))
    foot, z = 51, 0
    rows(im, ['..IIIIII..', '.IMMLLKKI.', 'INMMLLKKJI', '.IIIIIIII.'], 7, foot - 3)
    for y in range(foot - 33, foot - 3):
        rows(im, ['INKI' if y % 9 else 'IOLI'], 10, y)
    rows(im, ['.INLKI.', 'INMLKJI', '.IIIII.'], 9, foot - 36)
    glass = {'cold': ('w', 'v'), 'out': ('J', 'I'), 'lit': ('S', 'R')}['cold' if i < 4 else 'out' if i < 7 else 'lit']
    rows(im, ['....II....', '...ILMI...', '..IIIIII..', '.INMLKJI..', '.IIIIIII..'], 7, foot - 51)
    for y in range(9):
        w = 3 if y in (0, 8) else 4
        for x in range(-w, w):
            ch = 'I' if x in (-w, w - 1) else glass[0] if x < 1 else glass[1]
            put(im, 12 + x - (0 if w == 4 else 0), foot - 46 + y, ch)
    rows(im, ['IMMLLKKI', '.IIIIII.'], 8, foot - 37)
    if i < 4:
        rows(im, [['.t.', '.u.', 'tut', '.t.'], ['..t', '.ut', '.ut', '.t.'], ['.t.', '.t.', 'tut', '.t.'], ['t..', 'tu.', 'tu.', '.t.']][i], 11, foot - 43)
    elif i < 7:
        rows(im, [['.k.', 'k..', '.k.'], ['k..', '.k.', '..k'], ['..k', '.k.', 'k..']][i - 4], 11, foot - 55)
        put(im, 12, foot - 40, 'j')
    else:
        rows(im, [['.T..', '.TT.', 'T00T', 'T00T', '.TT.'], ['..T.', '.TT.', '.00T', 'T00T', '.TT.'], ['.TT.', '.TT.', 'T00T', 'T00T', '.TT.'], ['.T..', '.TT.', 'T00.', 'T00T', '.TT.']][i - 7], 10, foot - 44)
        for x, y in ((0, -42), (23, -42), (3, -51), (20, -51), (3, -34), (20, -34)):
            if (i + x) % 2:
                put(im, x, foot + y, 'S')
    return im


# ---- the two columns
def column(k):
    tall = (38, 41)[k]

    def lay(e):
        f = Frame((0, 0, 0))
        base = loft(e, f, turned((0, 13), (3, 13), (3.6, 11.4), (6, 10.6), n=30), (0, 0))
        e.lay('it', base, lambda s: 'NM'[s.light < .5] if s.n[1] > .6 else 'JKLM'[step(s.light, -.1, .3, .7)])
        rings = [ring(z, r, r, r, n=48) for z, r in ((5, 9.4), (8, 8.8), (tall * .5, 8.6), (tall, 8))]
        shaft = loft(e, f, rings, (0, 0), caps=True)
        px = {}
        for q, s in shaft.items():
            jag = tall - 4 + 2.6 * math.sin(s.a * .05 + 2) + 1.3 * math.sin(s.a * .13)
            if s.cap == 1 or s.t > jag and k == 0:
                px[q] = 'O' if (q[0] + q[1]) % 5 else 'N'
                continue
            groove = (s.a + 7.5) % 15 < 5.4
            tone = step(s.light, -.35, .05, .42, .78)
            if abs(s.t % 13.4 - 6) < .55:            # where one drum stands on the next
                px[q] = 'J'
            else:
                px[q] = 'IJKLM'[clamp(tone - groove, 0, 4)] if s.light < .92 else 'N'
        e.lay('it', shaft, px)
        if k:                                       # this one still has its head
            cap = loft(e, f, turned((tall - 1, 8.4), (tall + 2, 10.4), (tall + 4, 12), (tall + 7, 12), n=30), (0, 0))
            e.lay('it', cap, lambda s: 'O' if s.cap == 1 and s.light > .5 else 'N' if s.cap == 1 else 'JKLMN'[step(s.light, -.2, .1, .45, .8)])
    im = solid(44, 68, 22, 56, lay)
    for x, y, m in ((13, 57, 0), (30, 55, 1)) if k == 0 else ((29, 58, 0),):
        rows(im, WEED[m], x - 2, y - len(WEED[m]))
    if k:
        rows(im, ['4..4.', '4.34.', '3..4.', '...3.', '...3.'], 25, 14)
    return im


# ---- its fist, thrown
SIZES = 2.5, 2.2, 1.9, 1.6, 1.3


def fist(k, i):
    """As it comes down on somebody, its knuckles first: four fingers, the thumb over them, and behind them its arm of smoke. (The smaller ones aren't the big one made smaller: they are drawn
    at their own size, and are darker, as an echo is.)"""
    s = SIZES[k]
    cv = room(104, 128, 52, 108)
    if i >= 3:                                      # and it is smoke again
        q = i - 3
        return cell(cv, [_shift(cloud(cv, (8.6, 9.4, 9)[q] * s, 'abcd' if q < 2 else 'aabb', (.6, .8, .95)[q], (.72, .5, 0)[q], (.46, .36, .22)[q], k, q), 8 * s)], cut=True)
    dim = ({}, {'f': 'e', 'e': 'd', 'd': 'c', 'c': 'b'}, {'f': 'd', 'e': 'c', 'd': 'c', 'c': 'b', 'b': 'a'})[(k + 1) // 2]
    wide, low, z0 = ((.97, 1.06, 1.5), (1.14, .8, 0), (1, 1, 0))[i]                               # it falls long, lands broad, and lies there

    def at(*pts):
        return curve([(x * s * wide, z0 + z * s * low, False) for x, z in pts], True, 5)

    def tone(ch):
        return dim.get(ch, ch)
    top = z0 + 14.5 * s * low
    arm = Part(cv, 'arm')
    long = min(104, top + (18, 11, 12)[i] * s) - top
    spine = [(.4 * s, top - 4 * s), *((x * s, top + long * u) for x, u in (((.4, .2), (-.8, .5), (.4, .8), (0, 1)), ((1.4, .3), (5, .7), (9, .9), (12, .72)), ((-1.4, .3), (-1.2, .62), (2, .84), (4.6, .74)))[i])]
    way = curve([(x, z, False) for x, z in spine], False, 5)
    arm.fill(ribbon(way, [6.4 * s * (1 - (q / (len(way) - 1)) ** 1.35) + .7 for q in range(len(way))]), tone('b'))        # it ends in a curl of smoke, as its head does
    arm.tone(ribbon([(x - 1.2 * s * (1 - q / len(way)), z + .5 * s) for q, (x, z) in enumerate(way[2:-6])], [2 * s * (1 - q / len(way)) for q in range(len(way) - 8)]), tone('c'))
    back = Part(cv, 'back')                         # the back of its hand, that we look down on
    back.fill(at((-6.8, 8), (-6.9, 11.6), (-5, 14.4), (-1.6, 15.6), (2.4, 15.4), (5.4, 13.8), (6.9, 11), (6.8, 8)), tone('c'))
    back.tone(at((-6.4, 10), (-4.9, 13.8), (-1.6, 15.2), (1.6, 14.6), (-1.4, 12.6), (-3.4, 10)), tone('d'))
    back.tone(at((-4.6, 12.4), (-2.6, 14.4), (-.6, 14.4), (-2.6, 12.6)), tone('e'))
    fingers = []
    for q, (x, foot, h) in enumerate(((-5.5, 3.2, 11.2), (-1.8, 2.8, 12.2), (1.9, 3, 11.8), (5.4, 3.8, 10.6))):
        f, w = Part(cv, f'finger {q}'), (2.15, 2.2, 2.15, 1.95)[q]
        f.fill(at(*[(x + w * a, z) for a, z in ((-.7, foot), (-1.02, foot + 1.8), (-1, h - 2), (-.7, h - .3), (0, h + .3), (.7, h - .3), (1, h - 2), (1.02, foot + 1.8), (.7, foot))]), tone('d' if q < 3 else 'c'))
        f.tone(at(*[(x + w * a, z) for a, z in ((-.8, h - 4.4), (-.8, h - 1.6), (-.2, h - .1), (.5, h - .8), (.3, h - 3), (-.2, h - 4.6))]), tone('e' if q < 3 else 'd'))
        if q < 3:
            f.tone(at(*[(x + w * a, z) for a, z in ((-.7, h - 2.6), (-.5, h - .9), (.1, h - .6), (0, h - 2.4))]), tone('f'))
        f.tone(at(*[(x + w * a, z) for a, z in ((-.9, foot - .4), (-1, foot + 2), (0, foot + 1.3), (1, foot + 2.4), (.9, foot - .4))]), tone('b' if q else 'c'))
        fingers.append(f)
    thumb = Part(cv, 'thumb')                       # and its thumb, under them
    thumb.fill(at((-7.7, 5.4), (-7.6, 2.6), (-5.4, .4), (-1, .1), (2.4, .5), (3.6, 2), (2.6, 3.6), (-1, 3.7), (-3.8, 4.2), (-5.2, 6.4), (-6.8, 7)), tone('d'))
    thumb.tone(at((-7.3, 5), (-6.6, 6.5), (-5.6, 6), (-4.2, 3.8), (-1, 3.2), (2, 3.1), (1.6, 2.5), (-1, 2.3), (-4.8, 2.7), (-6.4, 4)), tone('e'))
    thumb.tone(at((-5.4, .2), (-6.4, 1.6), (-1, 1), (3, 1.4), (2.6, .2)), tone('b'))
    return cell(cv, [arm, back, *fingers, thumb])


def _shift(p, z):
    """A part, so far further up."""
    from PIL import ImageChops
    p.mask, p.ink = (ImageChops.offset(m, 0, -near(z)) for m in (p.mask, p.ink))
    return p


# ---- its arm, over the table and all round
def arc(row, i):
    """row: which way it faces (from the right, clockwise), and from 8 on the same, as it comes back out of the walls."""
    im = Image.new('RGBA', (296, 148))
    pale = row >= 8
    way = (row % 8) * 45
    lead = (62, -8, -78, -104)[i]                   # from its right to its left: so far its hand has come
    if pale:
        lead = -lead                                # (and the echo, from the other side)
    long = (54, 112, 96, 50)[i]
    for y in range(148):
        for x in range(296):
            gx, gy = x + .5 - 148, 2 * (y + .5 - 82 + 9)
            r = math.hypot(gx, gy)
            a = (math.degrees(math.atan2(gy, gx)) - way + 180) % 360 - 180
            behind = (a - lead) * (1 if not pale else -1)
            if not 0 <= behind <= long:
                continue
            u = behind / long
            lo, hi = 46 + 44 * u, 131 - 17 * u ** 2
            if i == 3:
                lo, hi = 84 + 16 * u, 124 - 10 * u
            if not lo < r < hi:
                continue
            k = (r - lo) / (hi - lo)
            if u > .3 and mess(int(r / 3.2), row % 8) < (u - .3) * 1.35:                                    # it is torn into streaks
                continue
            ch = ('g' if u < .07 else 'f' if u < .15 or k > .9 and u < .5 else 'e' if k > .62 else 'd' if k > .25 else 'c') if not pale else ('x' if u < .07 else 'w' if u < .2 or k > .86 else 'v')
            put(im, x, y, ch)
    return im


# ---- BOOM!
BANGS = 110, 92, 80, 62, 54, 46, 38, 30             # px over the ground: so far (both its fists on the table, or one; the star as it bursts; and its fists, one after another)


def teeth(r, i, seed, much=.05):
    """A ring of sound, as it runs over the floor: jagged."""
    n = near(r / 3.4)
    pts = [(r * (1 + much * (1 if q % 2 else -1) + .02 * math.sin(q * 2.3 + seed + i)) * math.cos(TAU * q / (2 * n) + .07 * i), .5 * r * (1 + much * (1 if q % 2 else -1)) * math.sin(TAU * q / (2 * n) + .07 * i)) for q in range(2 * n)]
    return pts + pts[:2]


def bang(k, i):
    cv, R, parts = room(256, 164, 128, 96), BANGS[k], []
    u = min(1, R / 96)
    for at, wide, ch in (((.5, 3.4, 't'),), ((.62, 2.6, 's'), (.8, 4.4, 't')), ((.72, 2.4, 's'), (.85, 3.2, 's'), (.97, 4.4, 't')), ((.8, 1.6, 's'), (1, 2.8, 's')), ((1.02, 1.4, 's'),), ())[i]:           # rings of it run out over the floor
        w = Part(cv, 'waves', edge=None, crease=False)
        pts = teeth(at * R, i, k)
        w.fill(ribbon(pts, [max(1, wide * (.55 + .45 * u))] * len(pts)), ch)
        if i > 2:                                   # (and end)
            for q in range(0, 26):
                if mess(q, i, k) < (.3 if i == 3 else .55):
                    a = TAU * q / 26
                    w.mask.paste(0, (0, 0), Part(cv, 'gap', edge=None, crease=False).fill([(0, 0), (2 * R * math.cos(a), R * math.sin(a)), (2 * R * math.cos(a + TAU / 26), R * math.sin(a + TAU / 26))], '0').mask)
        parts.append(w)
    z = 6 + 9 * u
    if i in (2, 3):                                 # what is left of it are lines that fly out
        many = 12 + near(14 * u)
        for q in range(many):
            a, far = TAU * (q + .5 * math.sin(q * 2.7)) / many, 1 + .16 * math.sin(q * 1.9)
            r0, r1 = (((.42, .68), (.64, .78))[i - 2][n] * R * far * .8 for n in (0, 1))
            s = Part(cv, 'lines', edge=None, crease=False)
            s.fill(ribbon([(r0 * 1.25 * math.cos(a), z + r0 * .56 * math.sin(a)), (r1 * 1.25 * math.cos(a), z + r1 * .56 * math.sin(a))], [max(1, w * (.6 + .6 * u)) for w in ((1.4, 3), (1.8, 1))[i - 2]]), 'gt'[i - 2] if q % 3 else 'ts'[i - 2])
            parts.append(s)
    if i < 2:
        r = (.36, .54)[i] * R
        p = Part(cv, 'it', edge='o', crease=False)
        n = 9 + near(7 * u)
        pts = []
        for q in range(2 * n):
            a = TAU * q / (2 * n) + .06 * math.sin(3 * q)
            k = r * (1 + .16 * math.sin(q * 1.9 + i)) if q % 2 == 0 else r * (.6, .62)[i]
            pts.append((k * 1.25 * math.cos(a), z + k * .56 * math.sin(a)))
        p.fill(pts, '0g'[i])
        if i == 1:
            p.tone([(x * .8, z + (y - z) * .8) for x, y in pts], '0')
            hole = Part(cv, 'hole', edge=None, crease=False).fill(oval(r * .62, r * .27, 0, z, 30, .06, i), '0')
            p.mask.paste(0, (0, 0), hole.mask)
        parts.append(p)
    many = 6 + near(18 * u)
    for q in range(many):                           # and all that lay there flies up
        a, k = TAU * (q + .4 * math.sin(q * 5)) / many, (.32, .62, .84, .97, 1.06, 1.1)[i]
        far = R * k * (.62 + .3 * abs(math.sin(q * 3.1)))
        x, h = far * math.cos(a), .5 * far * math.sin(a) + (16 + 22 * u) * math.sin(math.pi * min(1, k * .92)) * (.5 + .5 * abs(math.sin(q * 2.3)))
        big = (3 if q % 4 == 0 and u > .7 else 2) if i < 4 and q % 2 == 0 else 1
        s = Part(cv, 'bits', edge=None, crease=False)
        s.fill([(x, h), (x + big, h), (x + big, h + big), (x, h + big)], 'kltm'[q % 4] if i < 4 else 'ij'[q % 2])
        parts.append(s)
    return cell(cv, parts, cut=True)


# ---- the six medals
def medal(row, i):
    im = Image.new('RGBA', (18, 18))
    name, gold = PEOPLES[row % 6], row >= 6
    half = (6, 4.4, 1.4, 4.4)[i]
    edge, body, low = ('Q', 'S', 'R') if gold else ('p', 'r', 'q')
    for y in range(18):
        for x in range(18):
            e = math.hypot((x + .5 - 9) / half, (y + .5 - 9) / 6)
            if e <= 1.14:
                put(im, x, y, 'o' if e > 1 and half > 2 or e > 1.14 else body if e > .72 and x + y < 17 else low if e > .72 else 'Q' if gold else 'a')
    if half < 2:
        rows(im, [body + low] * 12, 8, 3)
    elif i == 0:
        rows(im, SIGNS[name], 7, 7, {'#': 'T' if gold else 't', 'o': '0' if gold else 'u'})
    else:
        rows(im, [r[1:4] for r in SIGNS[name]], 8, 7, {'#': 'T' if gold else 't', 'o': '0' if gold else 'u'})
    return im


# ---- small things
BITS = [[['t...', '.t..', 'gt..', '..tt'], ['..t', '.g.', '.t.', 't..'], ['tt..', '..gt', '..t.', '...t'], ['..t', 'tg.', '.t.']], [['cb', 'bc'], ['.c', 'cb'], ['bc', 'c.'], ['c.', 'bc']],
        [['.S.', 'STR', '.R.']] * 4, SHARDS[4]]


def shard(k, i):
    im = Image.new('RGBA', (14, 14))
    lines = BITS[k][i] if i < 4 else [['t.t'], ['b'], ['S'], ['S']][k] if i == 4 else [['s'], ['b'], ['R'], ['R']][k]
    rows(im, lines, 7 - len(lines[0]) // 2, 7 - len(lines) // 2, {'9': 'T', '8': 'S'})
    return im


PUFFS = 3.5, 6, 9, 13


def puff(k, i):
    cv, r = room(36, 36, 18, 18), PUFFS[k] * (.8, 1, 1.05, 1.05, 1, .9)[i]
    return cell(cv, [cloud(cv, r, 'bcde' if i < 4 else 'bccd', (.5, .56, .64, .74, .84, .94)[i], (.74, .72, .62, .44, 0, 0)[i], (.46, .46, .42, .36, .28, .18)[i], k, i)])


def glint(i):
    im = Image.new('RGBA', (16, 16))
    rows(im, GLINTS[i], 6, 6, {'9': 'T', '8': 'S'})
    if i == 2:
        for x, y in ((8, 4), (8, 12), (4, 8), (12, 8)):
            put(im, x, y, 'S')
    return im


# ---- what one hears
WORD = 'BOMHEY!'
STROKES = {**THIN, **FAT, **HEARD, 'Y': [[(1.2, 12.2), (5, 6.2)], [(8.8, 12.2), (5, 6.2)], [(5, 6.4), (5, .8)]]}


def word(tone, ch, i):
    """Fat strokes: the Echo's of ice, its echo's hardly there, Lio's of gold. The second drawing is squashed: it lands."""
    cv = room(22, 26, 11, 20)
    p = Part(cv, 'letter', edge='o' if tone != 1 else 'v')
    low, mid, high = (('d', 'f', 'g'), ('v', 'w', 'x'), ('R', 'S', 'T'))[tone]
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


ROWS = {'hall': [[(hall, 2 * j + i) for i in range(2)] for j in range(3)],
        'stone': [[(stone, i) for i in range(7)]],
        'knot': [[(knot, i) for i in range(6)]],
        'burst': [[(burst, gold, i) for i in range(4)] for gold in range(2)],
        'ghost': [[(ghost, k, i) for i in range(18)] for k in range(6)],
        'shout': [[(shout, k, i) for i in range(3)] for k in range(4)],
        'balloon': [[(balloon, k, i) for i in range(3)] for k in range(7)],
        'lamp': [[(lamp, i) for i in range(11)]],
        'column': [[(column, k) for k in range(2)]],
        'fist': [[(fist, k, i) for i in range(6)] for k in range(5)],
        'arc': [[(arc, r, i) for i in range(4)] for r in range(16)],
        'bang': [[(bang, k, i) for i in range(6)] for k in range(len(BANGS))],
        'medal': [[(medal, r, i) for i in range(4)] for r in range(12)],
        'shard': [[(shard, k, i) for i in range(6)] for k in range(4)],
        'puff': [[(puff, k, i) for i in range(6)] for k in range(4)],
        'glint': [[(glint, i) for i in range(5)]],
        'word': [[(word, tone, ch, i) for ch in WORD for i in range(2)] for tone in range(3)]}


def _one(job):
    try:
        return job[0](*job[1:])
    except SystemExit as e:
        return f'{job[0].__name__}{job[1:]}: {e}'


def build(names=None):
    jobs = [(name, j, i, job) for name in names or ROWS for j, row in enumerate(ROWS[name]) for i, job in enumerate(row)]
    jobs.sort(key=lambda q: q[0] not in ('hall', 'arc'))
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
        where = out('sprites', 'enemies', f'echo-{name}.png')
        im.save(where, optimize=True)
        print('wrote', where, im.size, os.path.getsize(where) // 1024, 'KB')


if __name__ == '__main__':
    build(sys.argv[1:])
