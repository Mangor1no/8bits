"""What there is besides the Guardian in its fight. From art/src:

    python3 -m handdrawn.codex.things [sheet ...]      writes art/sprites/enemies/codex-<sheet>.png

    ground    the deepest vault of the library, 240 x 304, one below the other: its floor of stone, with the way down inlaid in it, a spiral; and two pages that lie on that floor once it has turned them.
              Behind it the shelves, between the roots of the Great Tree, and the niche
    pedestal  2 as it stands there, its writing under the ink that runs over it; 6 the ink runs down into the letters; 2 one can read it
    quill     its nib is the cell's anchor: 4 it hangs in the air; 2 it writes to the right, 2 to the left; 4 it has been struck, and tumbles; 2 it stands up straight, and shakes a drop off
    drop      a drop of ink: 3 it falls; 5 it bursts; 4 what flies when something is torn, or washed away
    blot      wet ink on the floor, one kind a row (small, middle, large): 2 it glints, 2 it dries, 1 it is all but gone
    stroke    what is crossed out, three rows: \\ and / and straight through: 2 wet, 2 it dries, 1 all but gone
    print     what boots leave, sixteen ways: rows: the left one, the right one; wet, dry, and read
    script    the letters it writes, two rows: wet, dry
    leaf      a loose page: 8 it flutters; 4 it lies; 2 it stands up on its edge
    dart      a page that flies edge on, sixteen ways
    snail     from the margin, two rows (to the right, to the left): 4 it is drawn, 2 it stands up, 6 it crawls, 3 it is in its shell, 4 it bursts
    moth      4 it flies, 2 it sits
    dust      7 what flies out between its hands when it claps them shut: the dust of a thousand years, and scraps of paper
    hole      what moths have eaten into a page, and what a sword has cut: 3 and 1; below them the same, as what is not there
    word      the letters of what is said
"""
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor

from PIL import Image

from builders.common import out
from handdrawn.blackknight.things import LETTERS
from lib.pen import Canvas, Part, compose, curve, flat, ribbon
from lib.plate import Frame, unit

from .drawing import LEAST, TAU, Eye, ball, hose, loft, rod, torn, wet, written
from .palette import DARK, PAL
from .skeleton import clamp, near
from .views import VIEWS

RIM = 14                                            # px of canvas round a cell, so that the pen has room at its edges
WIDE, HIGH = 240, 304                               # the arena
FOOT = 88                                           # the row where its back wall stands on the floor
FRONT = VIEWS['down']
MORE = {'0': (22, 18, 34), '5': (36, 30, 54), '6': (52, 45, 74), '7': (72, 64, 98), '8': (94, 85, 122), '9': (118, 109, 148), '@': (146, 137, 174), '$': (178, 170, 202),                # stone, and the pages underfoot
        'h': (30, 21, 30), 'i': (50, 35, 44), 'j': (74, 53, 60), 'k': (102, 76, 78), 'l': (134, 106, 100),                                                                                 # roots and boards
        'G': (56, 72, 46), 'H': (120, 150, 74), 'I': (196, 222, 118), 'J': (246, 255, 206),                                                                                                 # what glows
        'K': (52, 32, 50), 'L': (88, 46, 62), 'M': (122, 66, 72), 'N': (36, 46, 74), 'O': (56, 74, 104), 'P': (40, 58, 58), 'Q': (62, 88, 78), 'V': (96, 78, 52), 'W': (134, 112, 72),        # the backs of the books
        'X': (112, 44, 38), 'Y': (176, 76, 54), 'Z': (222, 132, 84)}                                                                                                                       # red chalk: the snail's shell
INK = {**PAL, **MORE}
DIM = {**DARK, '$': '9', '@': '8', '9': '7', '8': '6', '7': '5', '6': '0', '5': '0', '0': 'o', 'l': 'j', 'k': 'i', 'j': 'h', 'i': 'h', 'h': 'o', 'J': 'I', 'I': 'H', 'H': 'G', 'G': 'o', 'M': 'K', 'L': 'K', 'K': 'o',
       'O': 'N', 'N': 'o', 'Q': 'P', 'P': 'o', 'W': 'V', 'V': 'i', 'Z': 'Y', 'Y': 'X', 'X': 'o'}


# ---- canvases
def room(w, h, x, y):
    return Canvas(w + 2 * RIM, h + 2 * RIM, x + RIM, y + RIM)


def cell(cv, parts, least=LEAST, cut=False, shade=DIM):
    parts = [p for p in parts if p.mask.getbbox()]
    im = flat(compose(parts, shade, least=least), INK) if parts else Image.new('RGBA', (cv.w, cv.h))
    x0, y0, x1, y1 = im.getbbox() or (RIM, RIM, RIM, RIM)
    if not cut and (min(x0, y0) < RIM or x1 > cv.w - RIM or y1 > cv.h - RIM):
        raise SystemExit(f'it is cut off: {x0 - RIM, y0 - RIM, x1 - RIM, y1 - RIM} in {cv.w - 2 * RIM, cv.h - 2 * RIM}')
    return im.crop((RIM, RIM, cv.w - RIM, cv.h - RIM))


def put(im, x, y, ch):
    x, y = near(x), near(y)
    if 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((x, y), (*INK[ch], 255))


def stamp(im, lines, x, y, turn=None):
    for j, row in enumerate(lines):
        for i, ch in enumerate(row):
            if ch not in '. ':
                put(im, x + i, y + j, (turn or {}).get(ch, ch))


def mess(*n):
    """A number from 0 to 1 that belongs to these."""
    q = 0
    for v in n:
        q = (q * 73 + int(v) * 179 + 41) % 10007
    return (q * q % 9973) / 9973


def cloud(x, y, big, seed=0):
    """A soft, uneven number from 0 to 1 over the ground."""
    u, v = x / big, y / big
    i, j = math.floor(u), math.floor(v)
    a, b = u - i, v - j
    a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
    top, low = (mess(i + 50, k + 50, seed) * (1 - a) + mess(i + 51, k + 50, seed) * a for k in (j, j + 1))
    return top * (1 - b) + low * b


def oval(rx, ry, x, z, n=16):
    return [(x + rx * math.cos(TAU * k / n), z + ry * math.sin(TAU * k / n)) for k in range(n)]


# ---- the vault
MIDDLE = 120, 196                                   # of the floor
BACKS = ('NO', 'KL', 'PQ', '67', 'LM', 'VW', '56', 'NO', '78', 'KL', 'hj')                    # the books: a dark tone and a light one


def shelf(im, x0, x1, y0, y1):
    """Books on a board. No two stand alike, here and there one leans, and one is missing."""
    seed = x0 * 7 + y0
    for y in range(y0, y1):
        for x in range(x0, x1):
            put(im, x, y, 'o' if y < y0 + 3 else '0')
    x, n = x0 + 1, 0
    while x < x1 - 2:
        n += 1
        q = mess(n, seed, 1)
        wide = 3 + int(4 * mess(n, seed, 2))
        tall = y1 - y0 - 2 - int(4.4 * mess(n, seed, 3) ** 1.6)
        if q < .1:                                  # it is out
            x += wide
            continue
        dark, light = BACKS[int(mess(n, seed, 4) * len(BACKS))]
        lean = q > .9 and x + wide + 4 < x1
        for j in range(tall):
            dx = near((tall - j) * .28) if lean else 0
            for i in range(wide):
                if x + i + dx >= x1:
                    continue
                ch = light if i == 0 or i == 1 and wide > 4 else 'o' if i == wide - 1 else dark
                put(im, x + i + dx, y1 - tall + j, ch)
            if not lean and j in (2, tall - 3) and wide > 3 and mess(n, seed, 5) > .35:              # the bands on its back
                for i in range(1, wide - 1):
                    put(im, x + i, y1 - tall + j, 'W' if mess(n, seed, 6) > .7 else light)
        x += wide + (4 if lean else 0)
    for x in range(x0, x1):
        put(im, x, y1, 'k' if mess(x // 5, y1) > .2 else 'l')
        put(im, x, y1 + 1, 'j')
        put(im, x, y1 + 2, 'h')


def root(cv, name, pts, thick, seed=0):
    """A root of the Great Tree, lit from the left."""
    p = Part(cv, name, edge='o')
    line = curve([(*q, False) for q in pts], closed=False)
    m = len(line)
    wide = [thick[0] + (thick[1] - thick[0]) * k / (m - 1) + .8 * math.sin(k * .5 + seed) for k in range(m)]
    p.fill(ribbon(line, wide), 'i')
    p.tone(ribbon([(x - w * .16, y + w * .1) for (x, y), w in zip(line, wide)], [w * .62 for w in wide]), 'j')
    p.tone(ribbon([(x - w * .28, y + w * .14) for (x, y), w in zip(line, wide)], [w * .24 for w in wide]), 'k')
    return p


def vault(im):
    """The back wall: shelves in the rock, roots that have grown down through it, and in the middle the niche where it lay for a thousand years."""
    for y in range(FOOT):
        for x in range(WIDE):
            put(im, x, y, '0' if cloud(x, y, 7, 2) > .4 else 'o')
    for a, b in ((8, 50), (54, 88), (152, 186), (190, 232)):
        for y0 in (2, 19, 36, 53, 69):
            shelf(im, a, b, y0, y0 + 14)
    for a in (6, 50, 88, 150, 186, 232):             # the uprights
        for y in range(FOOT - 1):
            for i, ch in enumerate('kjih' if a not in (6, 150) else 'hjki'):
                put(im, a + i, y, ch)
    for y in range(4, FOOT):                        # the niche: its rim of cut stone, and deep dark
        for x in range(92, 150):
            u, v = (x + .5 - 121) / 25, (34 - y) / 27 if y < 34 else 0
            d = math.hypot(u, v)
            if d < 1:
                put(im, x, y, 'o' if d < .9 - .1 * (y > 60) else '0')
            elif d < 1.17:
                up = -u * .6 + v * .8
                joint = (int(math.atan2(v, u) * 9) if v else y // 9) % 2 == 0 and abs((y % 9) if not v else (math.atan2(v, u) * 9) % 1) < (.9 if not v else .16)
                put(im, x, y, '5' if joint else '8' if up > .7 else '7' if up > .1 else '6')
    cv = room(WIDE, FOOT + 6, 0, FOOT)
    roots = [root(cv, 'far', [(66, 96), (71, 70), (66, 44), (73, 20), (70, 1)], (5, 3), 3), root(cv, 'far2', [(176, 98), (170, 74), (176, 48), (168, 22), (171, 1)], (5, 3), 1),
             root(cv, 'left', [(-6, 98), (4, 70), (1, 44), (7, 22), (1, -4)], (15, 11), 2), root(cv, 'right', [(247, 98), (236, 72), (240, 46), (232, 24), (238, -4)], (15, 11), 5),
             root(cv, 'over', [(84, 99), (92, 80), (89, 58), (94, 36), (86, 14), (92, -4)], (11, 8), 4), root(cv, 'over2', [(158, 99), (149, 82), (153, 60), (146, 40), (154, 16), (148, -4)], (11, 8), 6),
             root(cv, 'top', [(-8, 92), (34, 82), (78, 90), (120, 80), (164, 90), (206, 81), (250, 92)], (9, 9), 7)]
    im.alpha_composite(cell(cv, roots, cut=True), (0, 0))


def spiral(x, y):
    """How far that is from the line of the spiral that goes down in the middle, in px."""
    dx, dy = x + .5 - MIDDLE[0], (y + .5 - MIDDLE[1]) * 1.5
    r, a = math.hypot(dx, dy), math.atan2(dy, dx) / TAU
    turn = 27.0
    k = r / turn - a
    return abs(k - round(k)) * turn, r


def stone(x, y):
    """The tone of the floor there: slabs that somebody has worn hollow, with the way down inlaid in them."""
    j = math.floor((y + 3) / 15)
    off = 13 * (j % 2) + 5 * (mess(j + 5, 3) - .5)
    i = math.floor((x + off) / 26)
    u, v = (x + off) - i * 26, (y + 3) - j * 15
    d, r = spiral(x, y)
    lit = 2 + (mess(i + 9, j + 9, 1) > .42) - (mess(i + 9, j + 9, 2) > .84)
    k = .7 * cloud(x, y, 34, 5) + .3 * cloud(x, y, 8, 6) + (.04 if (x + y) % 2 else -.04)
    if k > .68:
        lit += 1
    if u < 1 or v < 1:
        lit = 1
    elif u < 2 or v < 2:
        lit += 1
    elif u > 24.6 or v > 13.4:
        lit -= 1
    if 8 < r < 118 and d < 1.5:                     # the inlay
        lit = 0 if d < .8 else 1
    if mess(x // 2, y, 8) > .985:
        lit -= 1
    return '56789'[clamp(lit, 0, 4)]


def page(x, y, n):
    """The tone of a page there: ruled, with a margin, and the fibres in it."""
    k = .55 * cloud(x, y, 40, 21 + n) + .3 * cloud(x, y, 11, 23 + n) + .15 * cloud(x, y * 3, 5, 25 + n) + (.03 if (x + y) % 2 else -.03)
    lit = 2 + (k > .47) - (k < .24)
    if (y - 100) % 24 in (0,) and 18 < x < 222 and y > 98:                                   # ruled
        lit = 1 if (x * 7 + y) % 11 else 2
    if x in (16, 223) and y > 92:
        lit = 1
    edge = min(x, WIDE - 1 - x) - 1.6 * cloud(1, y, 6, 31) - 1
    if edge < 3 or y > HIGH - 5 - 2 * cloud(x, 1, 6, 32):                                     # it has gone brown at its edges
        lit -= 1
    if mess(x, y, 27 + n) > .991:
        lit += 1 if mess(x, y, 28) > .5 else -1
    return '6789@'[clamp(lit, 0, 4)]


VINE = [['..7..', '.777.', '..7..'], ['.7', '77'], ['7.', '77'], ['77.', '.7.']]


def initial(im, x, y, n):
    """An illuminated letter, long faded: a square with a vine in it, and what it began."""
    for j in range(30):
        for i in range(30):
            rim_ = min(i, j, 29 - i, 29 - j)
            q = math.sin(i * .6 + 2.2 * math.sin(j * .33 + n)) + math.sin(j * .52 - i * .21)
            put(im, x + i, y + j, '6' if rim_ in (0, 2) else '9' if rim_ == 1 else '7' if q > .9 else '6' if q > .55 else '8')
    big = LETTERS['WHO'[n % 3]]
    for j, row in enumerate(big):
        for i, ch in enumerate(row):
            if ch == '#':
                for p in range(4):
                    put(im, x + 15 - len(row) + i * 2 + p % 2, y + 15 - len(big) + j * 2 + p // 2, '5')


def ground(k):
    im = Image.new('RGBA', (WIDE, HIGH))
    for y in range(FOOT, HIGH):
        for x in range(WIDE):
            put(im, x, y, page(x, y, k) if k else stone(x, y))
    if k:
        initial(im, 24 if k == 1 else 186, 106, k)
        for n in range(22):                         # a vine down its margin
            y = 104 + n * 9
            s = math.sin(n * .9)
            x = (8 if k == 1 else 228) + 2.4 * s
            stamp(im, VINE[n % 4], x, y, {'7': '7' if n % 3 else '6'})
    for y in range(FOOT, FOOT + 11):                # under the wall it is dark
        for x in range(WIDE):
            reach = 4 + 5 * cloud(x, 1, 13, 41)
            if y - FOOT < reach:
                px = im.getpixel((x, y))[:3]
                ch = next(c for c in '056789@$' if INK[c] == px)
                put(im, x, y, DIM[ch] if y - FOOT > reach - 2.4 else DIM[DIM[ch]] if ch not in '05' else 'o')
    vault(im)
    return im


# ---- the pedestal
WORDS = 'WHOEVER', 'READS,', 'PAYS.'
CUT = {'W': ['#...#', '#...#', '#.#.#', '#.#.#', '.#.#.'], 'H': ['#.#', '#.#', '###', '#.#', '#.#'], 'O': ['.#.', '#.#', '#.#', '#.#', '.#.'], 'E': ['##', '#.', '##', '#.', '##'], 'V': ['#.#', '#.#', '#.#', '#.#', '.#.'],
       'R': ['##.', '#.#', '##.', '#.#', '#.#'], 'A': ['.#.', '#.#', '###', '#.#', '#.#'], 'D': ['##.', '#.#', '#.#', '#.#', '##.'], 'S': ['.##', '#..', '.#.', '..#', '##.'], 'P': ['##.', '#.#', '##.', '#..', '#..'],
       'Y': ['#.#', '#.#', '.#.', '.#.', '.#.'], ',': ['.', '.', '.', '#', '#'], '.': ['.', '.', '.', '.', '#']}


def lectern(cv, i, sway=0):
    """A lectern of stone, 42 px wide. The ink of a thousand years has run over it. i: 0 and 1 it still does; 2 to 5 it runs down into the letters; from 6 on one can read them; from 7 on there hangs one
    ribbon, that marks no page any more, sway px off to its right."""
    e = Eye(cv, FRONT)
    snap = (0, 0)
    g = Frame()
    tones = '56789@'

    def slab(part, z0, z1, wide, deep, more=0.0, top='9'):
        rings = [[(x, y, z) for x, y in ((deep, -wide), (deep, wide), (-deep, wide), (-deep, -wide))] for z in (z0, z1)]
        e.lay(part, loft(e, g, rings, snap, hard=True), lambda s: ('@' if s.p[0] > deep - 1.6 else top) if s.cap else tones[clamp(int(2.2 + 2.4 * s.light + more), 0, 5)])
    slab('foot', 0, 3, 21, 11)
    slab('foot', 3, 6, 19, 9.4, .8)
    slab('stem', 6, 28, 17, 7)
    slab('head', 28, 30, 18.6, 8.4, .8)
    slab('head', 30, 33, 21, 10, .3)
    parts = list(e.parts(['foot', 'stem', 'head']).values())
    cut = Part(cv, 'letters', edge=None, crease=False)
    full = {2: .05, 3: .3, 4: .55, 5: .8}.get(i, 1)                                           # so much of its letters is filled
    for row, word_ in enumerate(WORDS if i > 1 else ()):
        x = -((sum(len(CUT[c][0]) + 1 for c in word_) - 1) // 2)
        for c in word_:
            for b, line in enumerate(CUT[c]):
                for a, ch in enumerate(line):
                    if ch == '#':
                        cut.stamp(['a' if (row + b / 5) / 3 < full else '6'], x + a, 21 - row * 6 - b)
            x += len(CUT[c][0]) + 1
    parts.append(cut)
    cover = {0: 1, 1: 1, 2: .82, 3: .5, 4: .24, 5: .08}.get(i, 0)                             # what the ink still hides
    if cover:
        p = Part(cv, 'ink', edge='o', crease=False)
        down = [(-18, 15), (-11, 23), (-4, 18), (3, 26), (10, 20), (17, 13)]
        z1 = 33
        line = [(-21.6, z1 + 3)]
        for k, (x, long) in enumerate(down):
            d = max(1.4, long * cover + (1.4 if (i + k) % 2 else 0))
            line += [(x - 3.3, z1 - 5 - d * .5), (x - 1.8, z1 - 6 - d), (x + 1.6, z1 - 6 - d), (x + 3.0, z1 - 5 - d * .4)]
        line += [(21.6, z1 + 3), (17, z1 + 6.4), (-17, z1 + 6.4)]
        p.fill(line, 'a')
        p.tone([(-19, z1 + 3.4), (-15, z1 + 5.6), (4, z1 + 5.6), (-4, z1 + 3.6)], 'c')
        p.stamp(['ee', 'f.'], -15, near(z1 + 5))
        for k, (x, long) in enumerate(down):
            d = long * cover
            if d > 5:
                p.stamp(['d', 'e', 'd'] if (k + i) % 3 else ['c', 'd'], near(x - 1.6), near(z1 - 4 - d * .5))
        parts.append(p)
    if i > 6:
        p = Part(cv, 'ribbon', edge='o')
        s = sway
        p.fill([(17, 33), (20.4, 33), (20.8, 27), (20.6 + s, 15), (19 + s, 12.6), (17.4 + s, 15), (16.6 + s, 13), (17.4, 27)], 'S')
        p.tone([(17, 33), (18.8, 33), (19.2, 27), (18.8 + s, 16), (17.4 + s, 16), (17.6, 27)], 'T')
        p.stamp(['U', 'U'], 18, 27)
        parts.append(p)
    return parts


def pedestal(i):
    cv = room(64, 60, 32, 50)
    return cell(cv, lectern(cv, i, i % 2), least=(), cut=True)


# ---- its quill
def feather(cv, tilt, bend=0.0, wide=1.0, name='quill', at=(0, 0)):
    """A great grey goose's feather, its nib at the anchor. tilt: how far it leans over to the right, from upright; bend: how far its end hangs back."""
    a = math.radians(90 - tilt)
    u, v = (math.cos(a), math.sin(a)), (math.sin(a), -math.cos(a))

    def q(t, s):
        """t: along it, from its nib; s: to its right."""
        s += bend * (max(0, t) / 48) ** 2.2
        return at[0] + u[0] * t + v[0] * s, at[1] + u[1] * t + v[1] * s
    p = Part(cv, name, edge='o')
    left = [(11, .6), (13, 3.2), (16, 2.2), (17, 4.8), (22, 6.8), (28, 7.6), (28.6, 4.2), (30.6, 7.8), (37, 7.6), (43, 5.8), (43.4, 3.4), (45.4, 4.8), (49, 1.8), (51, -1.2)]      # (where its vane has split it goes in, and out again)
    right = [(49.6, -2.4), (45, -3.8), (38, -4.4), (37.4, -2.4), (35.4, -4.6), (28, -4.8), (20, -3.8), (15.4, -2.8), (14.6, -1.4), (12.4, -2.4), (11, -.6)]
    p.fill([q(t, -s * wide) for t, s in left + right], 'r')
    p.tone([q(t, -s * wide) for t, s in left] + [q(t, -.5) for t in (50, 40, 28, 16, 11)], 's')
    p.tone([q(t, -s * wide) for t, s in ((18, 4.8), (22, 6.8), (27.6, 7.6), (27, 4.6), (22, 3.4))], 't')
    p.tone([q(t, -s * wide) for t, s in ((31, 7.4), (37, 7.6), (41, 6.2), (39, 4), (32, 4.2))], 't')
    for t0, t1, a, b in ((39, 52, 'q', 'p'), (30.6, 33.4, 'r', 'q'), (22.6, 25, 'r', 'q')):    # its dark tip, and two bars
        p.tone([q(t0, -8), q(t1, -9.4), q(t1 - 1, 0), q(t0 - 2, 0)], a)
        p.tone([q(t0 - 2, 0), q(t1 - 1, 0), q(t1 - 2, 6), q(t0 - 3, 6)], b)
    p.line([q(t, .7) for t in (48, 40, 32, 24, 16)], 'p')
    p.line([q(t, -.3) for t in (49, 40, 32, 24, 12)], 't')
    shaft = Part(cv, name, edge='o')
    shaft.fill([q(15, -.9), q(15, .9), q(6, 1.3), q(6, -1.3)], 'q')
    shaft.tone([q(15, -.9), q(15, 0), q(6, 0), q(6, -1.3)], 's')
    nib = Part(cv, name, edge='o')
    nib.fill([q(7.4, -1.7), q(7.4, 1.7), q(3.4, 1.9), q(-.4, .3), q(-.4, -.3), q(3.4, -1.9)], '2')
    nib.tone([q(7.4, -1.7), q(7.4, -.2), q(1.2, -.2), q(3.4, -1.9)], '4')
    nib.tone([q(2.2, -1.1), q(2.2, 1.1), q(-.4, .3), q(-.4, -.3)], 'a')
    return [p, shaft, nib]


QUILL = [[(22, 7), (26, 9), (30, 6), (26, 3)], [(40, 13), (36, 14)], [(2, -8), (6, -10)], [(76, 8), (128, 9), (196, 7), (300, 6)], [(6, 4), (1, 0)]]


def quill(row, i):
    tilt, bend = QUILL[row][i]
    if row == 3:                                    # struck, it tumbles round its middle
        a = math.radians(90 - tilt)
        cv = room(96, 72, 40, 58)
        return cell(cv, feather(cv, tilt, bend, at=(-24 * math.cos(a) + 2, 22 - 24 * math.sin(a))), cut=True)
    cv = room(96, 72, 40, 58)
    return cell(cv, feather(cv, tilt, bend))


# ---- ink
def drop(i):
    cv = room(44, 40, 22, 30)
    if i < 3:                                       # it falls
        p = Part(cv, 'drop', edge='o')
        long = (7, 9, 11)[i]
        p.fill(curve([(0, long, True), (2.6, 3, False), (2, -.6, False), (-2, -.6, False), (-2.6, 3, False)]), 'a')
        p.tone(curve([(0, long - 1, True), (1.4, 3, False), (.4, .8, False), (-1.4, 3, False)]), 'c')
        p.stamp(['f', 'e'], -1, 4)
        return cell(cv, [p], least=())
    parts = []
    if i < 8:                                       # it bursts: a crown of it, that falls apart
        k = i - 3
        r, high = ((7, 5), (11, 12), (14, 13), (16, 8), (17, 3))[k]
        back, front = Part(cv, 'far', edge='o'), Part(cv, 'near', edge='o')
        for n in range(9):
            a = TAU * (n + .3) / 9
            x, z = r * math.cos(a), r * .46 * math.sin(a)
            tall = high * (.72 + .5 * mess(n, 3)) * (1 if k < 3 else .8)
            lean = 1.2 * math.cos(a) * (k + 1)
            p = back if z > 0 else front
            if k < 4:
                p.fill(ribbon([(x, z), (x + lean * .4, z + tall * .55), (x + lean, z + tall)], [4.8 - .5 * k, 2.6, .8]), 'b' if z > 0 else 'a')
            if k and (n + k) % 2:                   # its beads come off
                q = Part(cv, 'bead', edge='o')
                up = (0, 3, 6, 5, 2)[k]
                q.fill(oval(1.6, 1.6, x + lean * 1.3, z + tall + up, 8), 'b')
                q.stamp(['e'], x + lean * 1.3 - 1, z + tall + up + 1)
                parts.append(q)
        if k < 4:
            ring = Part(cv, 'ring', edge='o')
            ring.fill(oval(r + 2.4, (r + 2.4) * .46, 0, 0), 'a')
            ring.tone(oval(r - 1, (r - 1) * .4, 0, .4), 'b')
            parts = [back, ring, *parts, front] if k < 2 else [ring, back, *parts, front]
            front.stamp(['ee', 'f.'], -r * .6, 2 + high * .3)
        return cell(cv, parts, least=(), cut=True)
    k = i - 8                                       # flecks
    p = Part(cv, 'flecks', edge=None)
    for n in range(7):
        a = TAU * (n + mess(n, 5)) / 7
        r = (4, 8, 12, 15)[k] * (.7 + .5 * mess(n, 6))
        p.stamp([['ab', 'aa'], ['aa', 'ab'], ['a', 'a'], ['a']][min(3, k + n % 2)], r * math.cos(a), 6 + r * .8 * math.sin(a) + (0, 3, 3, 0)[k])
    return cell(cv, [p], least=())


PUFFS = (12, 9, 5), (21, 10, 7), (27.5, 8.6, 8), (31, 6.4, 10), (33.5, 4.2, 12.5), (35, 2.4, 15)                              # how far out it is, how thick, how high


def dust(i):
    """One ragged cloud rolls out over the ground from where its hands met, tears, and thins out; and scraps of paper fly up out of the middle."""
    cv, parts = room(100, 64, 50, 42), []
    if i < 6:
        out_, big, up = PUFFS[i]
        lumps = []
        for n in range(26):                         # large ones and small ones by turns, so that its edge is torn and no string of pearls
            a = TAU * (n + .8 * mess(n, 42)) / 26
            far = max(0.0, math.sin(a))
            b = big * ((.95 if n % 2 else .56) + .5 * (mess(n, 44) - .5))
            if mess(n, 45) < (0, 0, .06, .3, .5, .62)[i]:
                continue
            r = out_ * (.86 + .26 * mess(n, 43))
            lumps.append((r * math.cos(a), r * .5 * math.sin(a) + up * (.25 + .5 * mess(n, 46) + .6 * far), b))
        for near_, name in ((False, 'far'), (True, 'near')):
            p = Part(cv, name, edge='p' if i < 5 else None, crease=False)
            mine = [q for q in lumps if (q[1] < up * .6) == near_]
            for x, z, b in mine:
                p.fill(oval(b * 1.15, b * .82, x, z, 14), 'q')
            for x, z, b in mine:
                if b > 2.4:
                    p.tone(oval(b * .95, b * .56, x - .2 * b, z + .26 * b, 12), 'r')
            for n, (x, z, b) in enumerate(mine):
                if b > 4.4 and n % 3 != 1:
                    p.tone(oval(b * .62, b * .3, x - .3 * b, z + .5 * b, 10), 's')
            parts.append(p)
        if i < 2:                                   # and through the middle of it one sees that it was squeezed out there
            p = Part(cv, 'burst', edge=None)
            for n in range(9):
                a = TAU * (n + .3 * mess(n, 41)) / 9
                r0, r1 = (2, 15)[i], (17, 27)[i]
                p.fill(ribbon([(r0 * math.cos(a), 5 + r0 * .5 * math.sin(a)), (r1 * math.cos(a), 5 + r1 * .5 * math.sin(a))], [3 - i, .8]), 't')
            parts.insert(1, p)
    p = Part(cv, 'scraps', edge='o' if i < 5 else None)
    for n in range(8):
        a, t = TAU * (n + .7 * mess(n, 47)) / 8, (i + .7) / 7
        r = (9 + 27 * t ** .7) * (.6 + .5 * mess(n, 48))
        x, z = r * math.cos(a), r * .4 * math.sin(a) + 40 * t * (1.25 - t) * (.5 + .8 * mess(n, 49)) + 2
        p.stamp((['.tts', 'tvs.', 'ss..'], ['tts', 'tvs', 'sss'], ['ts.', 'tvs', '.ss'], ['tttt', 'svvs'])[(n + i) % 4] if i < 5 else ['ts', 's.'] if i < 6 else ['s'], x - 1, z + 1)
    return cell(cv, [*parts, p], least=())


SIZES = (13, 6.2), (20, 9.6), (28, 13.2)


def shore(rx, ry, seed, n=30):
    """The edge of a blot: it has run out in round tongues, no two alike."""
    pts = []
    for k in range(n):
        a = TAU * k / n
        r = .9 + .085 * math.sin(3 * a + seed) + .06 * math.sin(5 * a + seed * 2.1) + .045 * math.sin(8 * a + seed * 1.3)
        pts.append((rx * r * math.cos(a), ry * r * math.sin(a), False))
    return curve(pts)


def blot(kind, i):
    rx, ry = SIZES[kind]
    cv = room(72, 40, 36, 20)
    p = Part(cv, 'blot', edge='o' if i < 2 else None, crease=False)
    line = shore(rx, ry, kind * 2 + 1)
    p.fill(line, 'abab5'[i] if i != 2 else 'b')
    if i < 2:                                       # wet: the light lies in it
        s = .9 if i else 1
        p.tone(curve([(-rx * .74, ry * .1, False), (-rx * .5, ry * .62, False), (rx * .1, ry * .74, False), (-rx * .2, ry * .46, False), (-rx * .52, ry * .3, False)]), 'c')
        p.tone(curve([(-rx * .6, ry * .24, False), (-rx * .42, ry * .54, False), (-rx * .1 * s, ry * .62, False), (-rx * .34, ry * .42, False)]), 'e')
        p.stamp(['gg', 'f.'], -rx * .44 + 2 * i, ry * .5)
        p.stamp(['d'], rx * .5 - i, -ry * .3)
        p.stamp(['dd'], rx * .3, -ry * .56)
    for n in range(5 + kind * 2):                   # what has spattered round it
        a = TAU * (n + .8 * mess(n, kind, 11)) / (5 + kind * 2)
        x, z = (rx + 3 + 3 * mess(n, kind, 12)) * math.cos(a), (ry + 2 + 2 * mess(n, kind, 13)) * math.sin(a)
        p.stamp([['aa', 'aa'], ['a'], ['aa']][n % 3] if i < 3 else [['5']], x, z)
    im = cell(cv, [p], least=())
    if i >= 3:                                      # it has gone into the ground: a stain, and then only its rim
        px = im.load()
        for y in range(im.height):
            for x in range(im.width):
                if px[x, y][3] and ((x + y) % 2 if i == 3 else (x + y) % 2 or (x // 2 + y) % 3):
                    px[x, y] = (0, 0, 0, 0)
    return im


STROKES = (-1, 1), (1, 1), (0, 1)                   # which way it goes down as it goes to the right


def stroke(kind, i):
    """A line drawn through him with a wet quill: it sets on with a blob, and at its end the hairs of it part."""
    cv = room(168, 92, 84, 46)
    x0, x1 = (-66, 66) if kind < 2 else (-78, 78)
    slope = {0: -.5, 1: .5, 2: 0}[kind]
    p = Part(cv, 'stroke', edge='o' if i < 2 else None, crease=False)
    n = 24
    pts, wide = [], []
    for k in range(n + 1):
        t = k / n
        x = x0 + (x1 - x0) * t
        pts.append((x, slope * x + 2.2 * math.sin(t * 5 + kind), False))
        wide.append((9.4 + 3.6 * math.exp(-((t - .03) / .05) ** 2) + 1.4 * math.sin(t * 9 + kind)) * (1 if t < .8 else 1 - .62 * (t - .8) / .2))
    line = curve(pts, closed=False)
    w = [wide[min(n, int(k * n / max(1, len(line) - 1)))] for k in range(len(line))]
    p.fill(ribbon(line, w), 'a' if i < 2 else 'b')
    if i < 2:
        p.tone(ribbon([(x, y + a * .2) for (x, y), a in zip(line, w)][3:-14], [a * .26 for a in w][3:-14]), 'c')
        for k in range(5, n - 5, 3):
            x, y = pts[k][:2]
            p.stamp(['ee', 'f.'] if (k // 3 + i) % 2 else ['d'], x, y + 2)
    im = cell(cv, [p], least=(), cut=True)
    px = im.load()
    for y in range(im.height):                      # the hairs part
        for x in range(im.width):
            if not px[x, y][3]:
                continue
            t = (x + .5 - 84 - x0) / (x1 - x0)
            off = (46 - y) - slope * (x - 84)
            if t > .7 and mess(int(off + 40), kind, 14) < (t - .7) * 2.6:
                px[x, y] = (0, 0, 0, 0)
            elif i == 3 and (x + y) % 2 or i == 4 and ((x + y) % 2 or (x // 2 + y) % 3):
                px[x, y] = (0, 0, 0, 0)
    return im


def print_(row, i):
    """A boot's: its sole and its heel, turned sixteen ways, seen from above at a slant."""
    im = Image.new('RGBA', (17, 13))
    side_, state = (-1 if row % 2 == 0 else 1), row // 2
    a = TAU * i / 16
    c, s = math.cos(a), math.sin(a)
    for y in range(13):
        for x in range(17):
            p, q = x - 8, (y - 6) * 2                # (back onto the ground)
            along, across = p * c + q * s, -p * s + q * c
            toe = ((along - 1.8) / 4.5) ** 2 + ((across - .4 * side_) / 3.1) ** 2 < 1
            heel = ((along + 5.2) / 2.3) ** 2 + (across / 2.7) ** 2 < 1
            if toe or heel:
                if state == 0:
                    put(im, x, y, 'c' if toe and abs(along - 2) < 1.4 and abs(across) < 1.4 else 'a')
                elif state == 1:
                    put(im, x, y, 'b')
                elif (x + y) % 2:                   # it has been read: there is hardly anything left of it
                    put(im, x, y, '5')
    return im


# the hand it writes: a round one, as they wrote for a thousand years. Two rows over the line for the long ones, two under it for the tails
HAND = {
    'a': ['.##.', '...#', '.###', '#..#', '.###'], 'b': ['#...', '#...', '###.', '#..#', '#..#', '#..#', '###.'], 'c': ['.##', '#..', '#..', '#..', '.##'], 'd': ['...#', '...#', '.###', '#..#', '#..#', '#..#', '.###'],
    'e': ['.##.', '#..#', '####', '#...', '.###'], 'f': ['.##', '#..', '###', '#..', '#..', '#..', '#..'], 'g': ['.###', '#..#', '#..#', '.###', '...#', '...#', '.##.'], 'h': ['#...', '#...', '###.', '#..#', '#..#', '#..#', '#..#'],
    'i': ['#', '.', '#', '#', '#', '#', '#'], 'j': ['.#', '..', '.#', '.#', '.#', '.#', '.#', '#.'], 'k': ['#...', '#...', '#..#', '#.#.', '##..', '#.#.', '#..#'], 'l': ['#.', '#.', '#.', '#.', '#.', '#.', '.#'],
    'm': ['##.#.', '#.#.#', '#.#.#', '#.#.#', '#.#.#'], 'n': ['###.', '#..#', '#..#', '#..#', '#..#'], 'o': ['.##.', '#..#', '#..#', '#..#', '.##.'], 'p': ['###.', '#..#', '#..#', '#..#', '###.', '#...', '#...'],
    'q': ['.###', '#..#', '#..#', '#..#', '.###', '...#', '...#'], 'r': ['#.##', '##..', '#...', '#...', '#...'], 's': ['.###', '#...', '.##.', '...#', '###.'], 't': ['.#.', '.#.', '###', '.#.', '.#.', '.#.', '..#'],
    'u': ['#..#', '#..#', '#..#', '#..#', '.###'], 'v': ['#..#', '#..#', '#..#', '.##.', '.##.'], 'w': ['#.#.#', '#.#.#', '#.#.#', '#.#.#', '.#.#.'], 'x': ['#..#', '.##.', '.##.', '.##.', '#..#'], 'y': ['#..#', '#..#', '#..#', '.###', '...#', '.##.'],
    'z': ['####', '..#.', '.#..', '#...', '####'], '.': ['#'], ',': ['.#', '.#', '#.'], "'": ['#', '#'], '?': ['##.', '..#', '.#.', '...', '.#.']}
TALLS, TAILS = 'bdfhiklt', 'gjpqy'
ORDER = 'abcdefghijklmnopqrstuvwxyz.,\'?'


def script(row, i):
    c = ORDER[i]
    lines = HAND[c]
    im = Image.new('RGBA', (7, 11))
    y = {'.': 7, ',': 6, "'": 1, '?': 3}.get(c, 1 if c in TALLS or c == 'j' else 3)
    for j, line in enumerate(lines):
        for k, ch in enumerate(line):
            if ch == '#':
                put(im, 1 + k, y + j, ('a' if j + k < 3 or (j + k) % 3 else 'c') if row == 0 else '5' if (j + k + i) % 4 else '6')
    return im


# ---- loose pages
def leaf(i):
    """It flutters: from the one side to the other, and shows its back as it turns over."""
    cv = room(22, 18, 11, 9)
    p = Part(cv, 'leaf', edge='o')
    if i < 8:
        a = TAU * i / 8
        wide = 6.4 * abs(math.cos(a)) + 1.2
        lean = 2.6 * math.sin(a * 2)
        back = 2 <= i < 6
        q = [(-wide, 3.6 - lean), (wide, 4.6 + lean), (wide - .6, -3.8 + lean), (-wide - .4, -4.4 - lean)]
        p.fill(q, 'r' if back else 's')
        p.tone([q[0], ((q[0][0] + q[1][0]) / 2, q[0][1]), ((q[2][0] + q[3][0]) / 2, q[3][1]), q[3]], 's' if back else 't')
        if not back and wide > 3:
            for z in (2, -1):
                p.line([(-wide + 1.6, z - lean * .5), (wide - 2, z + lean * .4)], 'v')
    elif i < 12:                                    # it lies there
        k = i - 8
        turn = (.2, -.5, .9, -1.2)[k]
        c, s = math.cos(turn), math.sin(turn)
        q = [(x * c - y * s, (x * s + y * c) * .56) for x, y in ((-6.4, 5), (4 if k % 2 else 6.4, 5), (6.4, 3 if k % 2 else 5), (6.4, -5), (-6.4, -5))]
        p.fill(q, 's')
        p.tone([q[0], q[1], q[3]], 't')
        for z in (2.2, -.6):
            p.line([((-4 * c - z * s), (-4 * s + z * c) * .56), ((3.6 * c - z * s), (3.6 * s + z * c) * .56)], 'v')
    else:                                           # it stands up on its edge
        k = i - 12
        h = (5, 9)[k]
        p.fill([(-6, -4), (6, -3), (6.4 - k, h - 3), (-5.6 + k, h - 4)], 's')
        p.tone([(-6, -4), (0, -3.6), (-5.6 + k, h - 4)], 't')
        p.line([(-3.4, -4 + h * .5), (3.4, -3.2 + h * .5)], 'v')
    return cell(cv, [p], least=())


def dart(i):
    """Edge on, and fast: one can shave with it."""
    im = Image.new('RGBA', (23, 23))
    a = TAU * i / 16
    c, s = math.cos(a), math.sin(a)
    for y in range(23):
        for x in range(23):
            p, q = x - 11, y - 11
            along, across = p * c + q * s, -p * s + q * c
            if abs(along) < 10.6:
                w = 1.5 * min(1, (10.6 - along) / 6, (10.6 + along) / 3)
                if abs(across) < w + 1:
                    put(im, x, y, 'o' if abs(across) > w else 't' if across * (1 if c > 0 or c == 0 and s < 0 else -1) < .3 else 's')
    return im


# ---- from the margin
def snail(row, i):
    """A snail out of a book of hours: parchment, an ink outline, a shell in red chalk. Knights have fought them in the margins for seven hundred years."""
    s = 1 if row == 0 else -1
    cv = room(48, 40, 24, 32)

    def m(pts):
        return [(x * s, z, *r) for x, z, *r in pts]
    drawn = i < 4                                   # it is being drawn: only its lines, and no colour yet
    k = i - 6
    crawl = 0 <= k < 6
    wave = math.sin(TAU * k / 6) if crawl else 0
    hid = 12 <= i < 15
    if i >= 15:                                     # it bursts
        n = i - 15
        parts = []
        for q in range(9):
            a = TAU * (q + .5 * mess(q, 21)) / 9
            r = (6, 12, 17, 20)[n] * (.7 + .4 * mess(q, 22))
            x, z = r * math.cos(a), 9 + r * .8 * math.sin(a) - (0, 0, 3, 9)[n]
            p = Part(cv, f'bit {q}', edge='o')
            size = (4.4, 3.6, 2.6, 1.7)[n]
            if q % 3 == 0:
                p.fill([(x - size, z), (x + size * .4, z + size), (x + size, z - size * .5)], 'Y')
                p.tone([(x - size, z), (x + size * .4, z + size), (x, z)], 'Z')
            else:
                p.fill(oval(size * .7, size * .7, x, z, 8), 'a')
                p.stamp(['e'], x - 1, z + 1)
            parts.append(p)
        if n < 2:
            p = Part(cv, 'burst', edge='o')
            p.fill([((5 + 9 * (q % 2)) * (1 + .4 * n) * math.cos(TAU * q / 14), 9 + (4 + 6 * (q % 2)) * (1 + .3 * n) * math.sin(TAU * q / 14)) for q in range(14)], 'a')
            p.tone(oval(4, 3, -1, 10), 'c')
            parts.insert(0, p)
        return cell(cv, parts, least=(), cut=True)
    parts = []
    lift = (0, 2.4)[i - 4] if 4 <= i < 6 else 0
    if not hid:
        b = Part(cv, 'body', edge='o')
        up = 1.4 * wave
        rise = 0 if drawn or i > 5 else (-2, 3)[i - 4]
        b.fill(curve(m([(-15 - wave, 0, True), (-9, 3.4, False), (0, 5, False), (7, 6, False), (9.4, 13 + up + rise, False), (13, 17 + up + rise, False), (17, 15.4 + up + rise, False), (16.4, 11.4 + up + rise, False), (14, 6, False), (15 + wave, .4, False), (6, -.6, False), (-6, -.6, False)])),
               't' if not drawn else 'r')
        if not drawn:
            b.tone(curve(m([(-12, .4, False), (0, 1.4, False), (9, 1.6, False), (13, 5, False), (14, 1, False), (4, -.4, False)])), 'r')
            b.tone(curve(m([(9.4, 10 + rise, False), (12, 15.4 + up + rise, False), (14, 15.8 + up + rise, False), (12.4, 9 + rise, False)])), 's')
        horns = Part(cv, 'horns', edge=None)
        for x, z in ((11.4, 22), (17.2, 21)):       # its eyes on their stalks
            a, b_ = (13.4 + (x - 13) * .4, 15 + up + rise), (x + .9 * wave, z + up + rise)
            for q in range(9):
                horns.stamp(['o'], (a[0] + (b_[0] - a[0]) * q / 8) * s, a[1] + (b_[1] - a[1]) * q / 8)
            horns.stamp(['aa', 'aa'], b_[0] * s - (0 if s > 0 else 1), b_[1] + 1.6)
        parts.append(horns)
        parts.append(b)
        if not drawn:
            eye = Part(cv, 'mouth', edge=None)
            eye.stamp(['a'], 15.6 * s, 13.2 + up + rise)
            parts.append(eye)
    sh = Part(cv, 'shell', edge='o')
    z0 = 0 if hid else 3 + lift * .4
    x0 = -3 if not hid else (0, -1, 1)[i - 12]
    r = 10.4
    sh.fill(curve(m([(x0 - r, z0 + 4, False), (x0 - r * .86, z0 + 12, False), (x0 - 1, z0 + 17.4, False), (x0 + r * .8, z0 + 13.4, False), (x0 + r, z0 + 6, False), (x0 + r * .7, z0 + .6, False), (x0 - r * .7, z0 + .4, False)])), 'r' if drawn else 'Y')
    if not drawn:
        sh.tone(curve([(x0 * s - r * .8, z0 + 7, False), (x0 * s - r * .5, z0 + 13, False), (x0 * s + 1, z0 + 15.4, False), (x0 * s - 1, z0 + 11, False), (x0 * s - r * .4, z0 + 7, False)]), 'Z')
        sh.tone(curve([(x0 * s + r * .9, z0 + 6, False), (x0 * s + r * .5, z0 + 1.4, False), (x0 * s - r * .3, z0 + 1, False), (x0 * s + r * .3, z0 + 4, False)]), 'X')
    whole = [(.5 + .92 * q / 30) for q in range(int(30 * ((i + 1) / 4 if drawn else 1)) + 1)]
    line = [(x0 + (1 - t) * 10.6 * math.cos(TAU * t * 2.1 + 1.2), z0 + 8 + (1 - t) * 10 * math.sin(TAU * t * 2.1 + 1.2)) for t in [q / 30 * .96 for q in range(len(whole))]]
    if len(line) > 2:
        sh.line(m(line), 'a' if not drawn else 'o')
    parts.append(sh)
    if hid and i == 13:
        p = Part(cv, 'glint', edge=None)
        p.stamp(['t', 'Z'], (x0 - 6) * s, z0 + 14)
        parts.append(p)
    im = cell(cv, parts, least=(), cut=True)
    if drawn:                                       # stroke by stroke
        px = im.load()
        for y in range(im.height):
            for x in range(im.width):
                q = px[x, y]
                if q[3] and q[:3] == INK['r']:
                    px[x, y] = (*INK['s'], 255) if i == 3 and (x + y) % 2 else (0, 0, 0, 0)
                elif q[3] and (x - 24) * s > (-8, 2, 12, 30)[i]:
                    px[x, y] = (0, 0, 0, 0)
    return im


MOTH = [['.HH.....HH.', 'HIIH...HIIH', 'HIJIH.HIJIH', '.HIJIGIJIH.', '..HIJGJIH..', '....GJG....', '.....G.....'], ['...........', '.HHHH.HHHH.', 'HIJIIGIIJIH', 'HIIJIGIJIIH', '.HHIJGJIHH.', '....GJG....', '.....G.....'],
        ['...........', '....GGG....', '..HIIGIIH..', '.HIJIGIJIH.', 'HIJIH.HIJIH', 'HIIH...HIIH', '.HH.....HH.'], ['...........', '.HHHH.HHHH.', 'HIIIIGIIIIH', 'HIJJIGIJJIH', '.HHIIGIIHH.', '....GGG....', '...........'],
        ['....G.G....', '....HG.....', '...HIIG....', '..HIJIG....', '..HIIJG....', '...HIIG....', '....HH.....'], ['...........', '.HHH.G.HHH.', 'HIIIHGHIIIH', 'HIJJIGIJJIH', '.HIIIGIIIH.', '..HHHGHHH..', '.....G.....']]


def moth(i):
    im = Image.new('RGBA', (11, 7))
    stamp(im, MOTH[i], 0, 0)
    return im


# ---- what is not there
def hole(row, i):
    """Eaten by moths: a hole of several bites, 40 x 22. The last one is a cut: a sword's. row 1: what is missing, all of it white."""
    im = Image.new('RGBA', (52, 32))
    bites = [[(0, 0, 13, 7.6), (-9, 2, 9, 6), (9, -2, 9, 5.6), (3, 4, 9, 5)], [(-6, -1, 11, 6.6), (7, 1, 11, 7), (-13, 2, 6, 4.4), (1, -5, 7, 4)], [(0, 1, 14, 7.4), (-10, -3, 8, 4.8), (11, 3, 7.4, 4.6), (4, -4, 8, 4.6)], []][i]

    def gone(x, y):
        p, q = x + .5 - 26, y + .5 - 16
        if i < 3:
            return any(((p - a) / (rx + .5 * math.sin(3 * math.atan2(q - b, p - a) + a))) ** 2 + ((q - b) / ry) ** 2 < 1 for a, b, rx, ry in bites)
        u = p / 20
        return abs(u) < 1 and abs(q - p * .16) < 8.4 * (1 - u * u) + .8 * math.sin(p * 1.1)
    for y in range(32):
        for x in range(52):
            if row:
                if gone(x, y):
                    im.putpixel((x, y), (255, 255, 255, 255))
            elif not gone(x, y):
                d = min((math.hypot(a, b * 1.6) for a in range(-3, 4) for b in range(-3, 4) if gone(x + a, y + b)), default=9)
                if d < 2.4:                         # its edge has curled, and is lit
                    under = gone(x, y - 1) or gone(x, y - 2)
                    put(im, x, y, ('$' if d < 1.5 else '@') if under else ('6' if d < 1.5 else '7'))
            elif y and not gone(x, y - 1) or y > 1 and not gone(x, y - 2):                       # the page throws its shadow into it
                put(im, x, y, 'o' if not gone(x, y - 1) else '0')
    return im


# ---- what it says
SPOKEN = sorted(set('WHOREADS?.')) + sorted(set('PAYSINTHEDARK') - set('WHOREADS?.'))


def word(i):
    """A letter as it says it: pale as a page, with ink round it that runs."""
    im = Image.new('RGBA', (12, 14))
    got = {(2 + x, 2 + y) for y, line in enumerate(LETTERS[SPOKEN[i]]) for x, c in enumerate(line) if c == '#'}
    for x, y in got:
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                if (x + a, y + b) not in got:
                    put(im, x + a, y + b, 'o')
    for x, y in got:
        put(im, x, y, 't' if y < 5 else 's' if y < 7 else 'r')
    low = max(y for _, y in got)
    for n, x in enumerate(sorted(x for x, y in got if y == low)):
        if (n + i) % 2 == 0:                        # it runs
            put(im, x, low + 2, 'a')
            if (n + i) % 4 == 0:
                put(im, x, low + 3, 'a')
    return im


ROWS = {
    'ground': [[(ground, k)] for k in range(3)],
    'pedestal': [[(pedestal, i) for i in range(10)]],
    'quill': [[(quill, r, i) for i in range(len(row))] for r, row in enumerate(QUILL)],
    'drop': [[(drop, i) for i in range(12)]],
    'blot': [[(blot, r, i) for i in range(5)] for r in range(3)],
    'stroke': [[(stroke, r, i) for i in range(5)] for r in range(3)],
    'print': [[(print_, r, i) for i in range(16)] for r in range(6)],
    'script': [[(script, r, i) for i in range(len(ORDER))] for r in range(2)],
    'leaf': [[(leaf, i) for i in range(14)]],
    'dart': [[(dart, i) for i in range(16)]],
    'snail': [[(snail, r, i) for i in range(19)] for r in range(2)],
    'moth': [[(moth, i) for i in range(6)]],
    'dust': [[(dust, i) for i in range(7)]],
    'hole': [[(hole, r, i) for i in range(4)] for r in range(2)],
    'word': [[(word, i) for i in range(len(SPOKEN))]],
}


def drawn(job):
    fn, *args = job
    return fn(*args)


def build(names):
    with ProcessPoolExecutor() as ex:
        done = {n: [ex.submit(drawn, job) for row in ROWS[n] for job in row] for n in names}
        for n in names:
            ims = iter([f.result() for f in done[n]])
            rows = [[next(ims) for _ in row] for row in ROWS[n]]
            w, h = max(im.width for row in rows for im in row), max(im.height for row in rows for im in row)
            sheet = Image.new('RGBA', (w * max(map(len, rows)), h * len(rows)))
            for j, row in enumerate(rows):
                for i, im in enumerate(row):
                    sheet.paste(im, (i * w, j * h))
            path = out('sprites', 'enemies', f'codex-{n}.png')
            sheet.save(path)
            print('wrote', os.path.relpath(path), sheet.size, 'cells', (w, h))


if __name__ == '__main__':
    build([a for a in sys.argv[1:] if a in ROWS] or list(ROWS))
