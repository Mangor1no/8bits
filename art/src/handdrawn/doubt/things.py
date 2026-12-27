"""What the fight with Lio's Doubt is played with, for the game (game/scripts/actors/lios_doubt.gd, birthday.gd) and the preview page (page/js/combat-doubt.js). From art/src:

    python3 -m handdrawn.doubt.things [sheet ...]      writes art/sprites/enemies/doubt-<sheet>.png

    ground    the square of Wickhaven, 800 x 400 (lib/wide.py), one below the other: as he dreams it; as it is (square.py)
    banner    HAPPY 16TH, LIO!, and the small flags all over the square, 800 x 88, one below the other: as he dreams it; as it is
    table     laid for five and nobody came; and as it is
    statue    the hero's legs on their plinth: 1 he stands, 6 he goes, one foot after the other; 1 as they are
    candle    one for each guest: 1 out, 3 it burns
    shade     the five who are still missing, a row for each way they go (down, left, right, up): 1 they stand, 8 they walk
    cake      4 it flies, its candle lit; 10 it lies there and the candle burns down, two flickers for each of five lengths; 3 eaten
    soot      what his broom sweeps up: small clouds, of which many are one (first all their edges are laid, then all their insides): 7 ages, their edges; 7, their insides; rows: three sizes, two of each
    boom      the same of fire and smoke, for a cake that nobody has eaten
    drop      3 what he says to himself, on its way down
    eye       the windows of the crooked houses: 4 they open, 1 their pupil; rows: on the left, on the right
    look      what they see, on the ground: 3 it opens, 2 it looks, 2 it has seen you
    ink       what he says to himself lies in the way: 3 it runs out, 4 it lies, 4 it breaks up; a row for each
    step      where Lio stands: 2 prints, 2 they glow, 1 he has stayed
    puff      7 what he drops goes up in soot
    hug       he is in Lio's arms: 1 he runs into them, 1 they close, 6 his colours come back, 4 they stand there and breathe
    word      what is said, letter by letter: his; and what is answered
"""
import math
import os
import random
import sys
from concurrent.futures import ProcessPoolExecutor

from PIL import Image, ImageDraw

from builders.common import ROOT, out
from handdrawn.blackknight import things as lesson
from lib.pen import Canvas, Part, compose, curve, flat, ribbon
from lib.plate import Frame
from lib.wide import into_night

from . import drawing as D
from . import square, views
from .palette import DARK, PAL
from .skeleton import Pose, near
from .views import VIEWS

TAU = math.tau
RIM = 14                                            # px of canvas round a cell, so that the pen has room at its edges
FRIENDS = 'wren', 'thorga', 'coralie', 'bramble', 'kara'


def room(w, h, x, y):
    return Canvas(w + 2 * RIM, h + 2 * RIM, x + RIM, y + RIM)


def cell(cv, parts, ink=PAL, least=((3, 'JIHG'),)):
    parts = [p for p in parts if p.mask.getbbox()]
    im = flat(compose(parts, DARK, least=least), ink) if parts else Image.new('RGBA', (cv.w, cv.h))
    x0, y0, x1, y1 = im.getbbox() or (RIM, RIM, RIM, RIM)
    if min(x0, y0) < RIM or x1 > cv.w - RIM or y1 > cv.h - RIM:
        raise SystemExit(f'it is cut off: {x0 - RIM, y0 - RIM, x1 - RIM, y1 - RIM} in {cv.w - 2 * RIM, cv.h - 2 * RIM}')
    return im.crop((RIM, RIM, cv.w - RIM, cv.h - RIM))


# ---- the table
def table(end):
    """124 x 30, its foot in the last row. A cloth that hangs down in front, five plates, and a gap where the cake belongs."""
    C = square.DAWN if end else square.DREAM
    cloth = [(150, 122, 128), (192, 164, 158), (226, 204, 188), (250, 236, 214)] if end else [(62, 62, 100), (88, 90, 134), (120, 123, 168), (158, 162, 202)]
    line = C['shade']
    im = Image.new('RGBA', (124, 30))
    px = im.load()
    for y in range(0, 13):                          # its top, seen at a slant
        a = 4 - y / 4
        for x in range(124):
            if a <= x < 124 - a:
                px[x, y] = cloth[3 if y > 0 and x < 124 - a - 2 else 2]
    for y in range(13, 26):                         # the cloth hangs down, in folds
        for x in range(1, 123):
            hem = 23 + 1.5 * math.sin(x * .52)
            if y > hem:
                continue
            f = math.sin(x * .52 + .5) + .4 * math.sin(x * .21)
            px[x, y] = cloth[0 if y == 13 else 2 if f > .5 else 1 if f > -.7 else 0]
            if end and int(hem) - y == 2:
                px[x, y] = (206, 72, 66)
    for x in (4, 5, 6, 117, 118, 119):              # its legs
        for y in range(22, 30):
            if not px[x, y][3]:
                px[x, y] = C['wood'][1 if x % 3 else 0]
    for i, x in enumerate(square.CHAIRS):           # a plate for each, and a cup
        x -= 58
        for y, half in ((2, 4), (3, 6), (4, 6), (5, 5), (6, 3)):
            for q in range(-half, half + 1):
                px[x + q, y] = line if y == 6 or abs(q) == half else (236, 230, 226) if end else (188, 192, 222) if y < 5 else (150, 154, 192)
        for y in range(3, 8):
            for q in range(3):
                px[x + (8 if i < 4 else -11) + q, y] = C['flag'][i % 4] if y > 3 else line
    edge = [(x, y) for y in range(30) for x in range(124) if px[x, y][3] and any(not (0 <= x + a < 124 and 0 <= y + b < 30) or not px[x + a, y + b][3] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
    for q in edge:
        px[q] = line
    return im


# ---- the hero's boots
BRONZE = {'c': (20, 22, 42), 'd': (34, 38, 63), 'e': (54, 60, 87), 'f': (82, 88, 112), 'g': (120, 124, 140), 'h': (168, 162, 156), '7': (52, 84, 98), '8': (74, 112, 120), 'k': (24, 21, 45), 'l': (36, 32, 63), 'm': (52, 47, 85)}
LIT = {'c': (66, 40, 48), 'd': (104, 66, 56), 'e': (146, 96, 66), 'f': (190, 136, 82), 'g': (228, 182, 108), 'h': (255, 228, 164), '7': (98, 128, 116), '8': (128, 160, 138), 'k': (92, 50, 58), 'l': (124, 66, 66), 'm': (158, 88, 78)}


class Statue(D.Eye):
    dark = {'h': 'f', 'g': 'e', 'f': 'd', 'e': 'c', 'd': 'c', 'c': 'o', '7': 'd', '8': 'e', 'm': 'k', 'l': 'k', 'k': 'o'}


def statue(i):
    """Seen from the front, from where the picture ends down to his toes, his heels on the 74th row of 84. i: 0 he stands; 1 to 3 his left foot goes up, out of the picture; 4 he has stepped off with it; 5, 6 the other goes; 7 as he is, in the light."""
    cv = room(76, 84, 38, 74)
    e = Statue(cv, VIEWS['down'])
    up = {1: (6, 0), 2: (26, 0), 3: (56, 0), 4: (None, 0), 5: (None, 14), 6: (None, 48)}.get(i, (0, 0))
    sway = (0, 2, 4, 7, 10, 13, 16, 0)[i]

    def metal(s, more=0):
        k = max(0, min(5, int(1.2 + more + 3.4 * s.light)))
        across = round(s.p[1] * 1.1)
        long = 44 * square.mess(across, 5)          # verdigris: it runs down him in streaks
        if s.p[2] > 11 and square.mess(across, 9) > .62 and s.p[2] < 12 + long and k < 5:
            return '7' if k < 3 else '8'
        return 'cdefgh'[k]

    def shoe(s):
        return 'c' if s.p[2] < 1.4 else metal(s)
    if i < 6 or i == 7:                             # his cloak hangs down behind him
        e.lay('cloak', D.loft(e, Frame((-9, sway, 2)), [D.ring(t, 2.4, 2.4, w, n=30) for t, w in ((0, 28), (14, 26), (44, 23), (90, 21))], (0, 0)), lambda s: None if s.t < 2.2 + 1.8 * math.sin(math.radians(s.a) * 6) else 'klm'[max(0, min(2, int(1.2 + 1.6 * math.sin(s.p[1] * .55 + .2) + s.light)))])
    for side, lift in ((-1, up[0]), (1, up[1])):
        if lift is None:
            continue
        x = side * 13 + (sway * .3 if side > 0 else 0)
        f = Frame((0, x, lift))
        toe = Frame(f(0, 0, 0), (0, 0, 1), (0, -1, 0), (1, 0, 0))
        e.lay('boots', D.loft(e, toe, [D.ring(t, a, .1, c, n=18, square=.2) for t, a, c in ((-8, 6, 5), (-3, 11, 8), (4, 10, 8.4), (11, 7.6, 7.8), (14.5, 4.4, 5.6), (15.6, 1, 2))], (0, 0)), shoe)
        e.lay('boots', D.loft(e, f, D.turned((6, 7.4), (12, 8.0), (13, 9.6), (15, 9.8), (16, 8.0), (26, 9.0), (38, 10.4), (41, 11.4), (43, 11.4), n=24), (0, 0)), metal)
        e.lay('boots', D.loft(e, f, D.turned((43, 8.8), (58, 10.2), (84, 11.6), n=24), (0, 0)), lambda s: metal(s, -.6))                                           # his breeches,
        e.lay('boots', D.ball(e, f(4.5, 0, 46), 8.6, (0, 0), n=18), lambda s: metal(s, .3))                                                                      # and a plate over his knee
    if i in (0, 1, 2, 7):                           # and the hem of his tabard
        e.lay('cloak', D.loft(e, Frame((3, sway * .5, 0)), [D.ring(t, 8, 8, w, n=30) for t, w in ((62, 19), (74, 18), (90, 17))], (0, 0)), lambda s: None if abs(s.a) > 96 or s.t < 63.5 + 1.5 * math.sin(math.radians(s.a) * 5) else 'lm'[int(s.light > .35 + .3 * math.sin(s.p[1] * .7))])
    e.close()
    parts = e.parts(('cloak', 'boots'))
    im = flat(compose([p for p in parts.values() if p.mask.getbbox()], Statue.dark), {**PAL, **(LIT if i == 7 else BRONZE), 'o': square.DAWN['shade'] if i == 7 else (11, 10, 24)})
    im = im.crop((RIM, RIM, cv.w - RIM, cv.h - RIM))
    return into_night(im, 120 - 38, 26 - 74)


# ---- a candle for each of them
FLAME = [['..L..', '..M..', '.LML.', '.MNM.', '.MNM.', '..M..'], ['.L...', '..ML.', '.LMM.', '.MNML', '.MNM.', '..M..'], ['...L.', '.LM..', '.MML.', 'LMNM.', '.MNM.', '..M..']]
STICK = ['.QP.', '.QP.', '.QP.', '.QP.', '.QP.', 'OPPO', '.OO.']


def candle(i):
    im = Image.new('RGBA', (9, 16))
    px = im.load()
    rows = [(2, 8 + j, r) for j, r in enumerate(STICK)] + ([(2, 2 + j, r) for j, r in enumerate(FLAME[i - 1])] if i else [(3, 7, '.G')])
    for x, y, row in rows:
        for k, ch in enumerate(row):
            if ch != '.':
                px[x + k, y] = PAL[ch]
    return outlined(im, only=8)


def outlined(im, only=0, ink=PAL['o']):
    """With a line round it (from the row `only` on: a flame has none)."""
    px = im.load()
    solid = {(x, y) for y in range(only, im.height) for x in range(im.width) if px[x, y][3]}
    for x, y in solid:
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= q[0] < im.width and only <= q[1] < im.height and not px[q][3]:
                px[q] = ink
    return im


# ---- the shades of his friends, as one sees somebody go in the dark
MOON = 132, 126, 190
SHADES = [(22, 19, 42), (33, 29, 60), (48, 43, 82), (68, 62, 112), (96, 89, 148)]


def shade(row, i):
    who, way = FRIENDS[row // 4], row % 4
    im = Image.open(os.path.join(ROOT, 'sprites', 'companions', f'{who}.png')).convert('RGBA')
    im = im.crop(((0 if i == 0 else i - 1) * 64, ((0 if i == 0 else 4) + way) * 56, (1 if i == 0 else i) * 64, ((0 if i == 0 else 4) + way + 1) * 56))
    px = im.load()
    for y in range(56):
        for x in range(64):
            r, g, b, a = px[x, y]
            if a:
                k = (.3 * r + .55 * g + .15 * b) / 255
                px[x, y] = (*(PAL['o'] if k < .17 else SHADES[min(4, int((k - .17) * 5.4))]), a)
    for x, y in [(x, y) for y in range(1, 56) for x in range(1, 64) if px[x, y][3] and (not px[x, y - 1][3] or not px[x - 1, y][3] and y < 38)]:
        px[x, y] = (*MOON, 255)                     # a thin light on their upper left side, or nobody finds them in the dark
    return im


# ---- Burnt Cake
def on_table(cv, f, candle_='lit', long=7.4, k=1.0):
    e = D.Eye(cv, VIEWS['down'])
    D.dough(e, Pose(glow=1.2), f, 'cake', (0, 0), k, candle_, long)
    e.close()
    parts = e.parts(('cake', 'candle', 'flame'))
    parts['flame'].edge = None
    return [parts[n] for n in ('cake', 'candle', 'flame')]


def cake(i):
    """28 x 40; it stands on the 32nd row, the middle of the ground under it 5 rows higher."""
    if i < 4:                                       # it turns over in the air: its flame stays on, for it is that kind of a dream
        cv = room(28, 40, 14, 26)
        return cell(cv, on_table(cv, Frame((0, 0, 5)).turned(pitch=(0, 70, 180, 250)[i], roll=(0, 14, 0, -14)[i]).turned((0, 0, -4.5))))
    cv = room(28, 40, 14, 27)
    if i < 14:
        long = (7.4, 5.8, 4.2, 2.6, 1.0)[(i - 4) // 2]
        parts = on_table(cv, Frame((0, 0, 0)), 'lit', long)
        im = cell(cv, parts)
        if (i - 4) % 2:                             # the flame leans the other way
            px = im.load()
            hot = [(x, y) for y in range(im.height) for x in range(im.width) if px[x, y][:3] in (PAL['L'], PAL['M'], PAL['N']) and y < 27 - 8.4 - long + 1]
            top = min((y for _, y in hot), default=0)
            for x, y in [q for q in hot if q[1] < top + 3]:
                px[x, y] = (0, 0, 0, 0)
            for x, y in [q for q in hot if q[1] < top + 3]:
                px[x + 1, y] = PAL['M' if y > top else 'L']
        return im
    im = on_floor(i - 14)
    return im


def on_floor(i):
    """Somebody has eaten of it: a slice is gone, most of it is gone, crumbs. It is burnt without and raw within."""
    cv = room(28, 40, 14, 27)
    e = D.Eye(cv, VIEWS['down'])
    if i < 2:
        a0, a1 = ((-52, 44), (-96, 128))[i]         # what is missing: from which side of it to which (0 is ours)
        gone = lambda a: a0 < (a + 180) % 360 - 180 < a1
        f = Frame((0, 0, 0))
        e.lay('cake', D.loft(e, f, D.CAKE, (0, 0)), lambda s: None if gone(s.a) else ('H' if math.sin(s.p[0] * 1.7 + s.p[1]) < 0 else 'I') if s.cap else 'G' if s.light < 0 else 'H' if s.light < .4 else 'I')
        for a in (a0, a1):                          # where it was cut
            c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
            for t in range(0, 17):
                for z in range(0, 15):
                    p = 9.0 * t / 16 * c, 9.0 * t / 16 * q, z * .6
                    u, w = e.px(p)
                    k, d = (near(u), near(w)), e.far(p)
                    if k not in e.at or e.at[k][0] < d:
                        e.at[k] = d, 'H' if z < 2 or z > 12 or t > 14 else '8' if z in (2, 12) or t > 13 else '9' if (t * 3 + z * 5) % 11 else '8', 'cake', False
        e.close()
    parts = e.parts(('cake',))
    p = Part(cv, 'crumbs', edge='o')
    rnd = random.Random(7 + i)
    for _ in range((5, 7, 10)[i]):
        a, r = rnd.random() * TAU, 7 + 5 * rnd.random()
        x, z = r * math.cos(a), .5 * r * math.sin(a) - 1
        p.stamp([('I9', 'J', '9I', '9')[_ % 4]], near(x), near(z))
    return cell(cv, [p, parts['cake']], ink={**PAL, '8': (176, 128, 88), '9': (232, 196, 140)}, least=())


# ---- soot. One of them is a small cloud; many of them are one, for first all their edges are laid, and then all their insides
CELL = 36                                           # px, its middle in the middle
SOOT = [(30, 27, 58), (52, 47, 92), (82, 76, 136), (122, 115, 178), (172, 166, 216)]
SMOKE = [(27, 21, 36), (45, 34, 50), (68, 53, 74), (98, 80, 108), (134, 116, 146)]
AGES = .62, .92, 1.0, .96, .84, .62, .36            # how big it is, at each age


def lumps(row, i, big):
    """Where the lumps of it are, and how big. The older, the further apart."""
    rnd = random.Random(row * 7 + 3)
    grow, apart = AGES[i], (0, 0, .04, .12, .24, .40, .56)[i]
    got = [(0.0, 0.0, big * (.74 - .5 * apart) * grow)]
    n, a0 = 5, rnd.random() * TAU
    for q in range(n):
        a, r = a0 + TAU * (q + .5 * rnd.random()) / n, big * (.40 + .16 * rnd.random() + apart) * (.6 + .4 * grow)
        got.append((r * math.cos(a), .82 * r * math.sin(a) + apart * 5, big * (.40 + .16 * rnd.random()) * grow * (1 - .5 * apart)))
    return [q for q in got if q[2] > .9]


def small_cloud(row, i, tones, hot=None):
    """Its edge (a dark line all round it), and its inside: lit from the upper left, as all is here."""
    big = (14.2, 10.6, 7.2)[row // 2]
    all_ = lumps(row, i, big)
    def inside(x, y):
        best = None
        for a, b, r in all_:
            u, v = x - a, y + b
            d = u * u + v * v
            if d < r * r and (best is None or r - math.sqrt(d) > best[0]):
                z = math.sqrt(r * r - d)
                best = r - math.sqrt(d), (-.56 * u - .62 * v + .55 * z) / r
        return best
    im = [Image.new('RGBA', (CELL, CELL)) for _ in range(2)]
    edge, body = (q.load() for q in im)
    there = {}
    for y in range(CELL):
        for x in range(CELL):
            got = inside(x + .5 - CELL / 2, y + .5 - CELL / 2)
            if got:
                there[x, y] = got
    for (x, y), (d, light) in there.items():
        k = 0 if light < .02 else 1 if light < .34 else 2 if light < .68 else 3 if light < .93 else 4
        if hot:
            u, v = x + .5 - CELL / 2, y + .5 - CELL / 2
            heart = 1 - math.hypot(u, v) / (big * AGES[i]) + .12 * math.sin(u * 1.3 + row) * math.sin(v * 1.1 + i)
            c = hot(heart, k)
        else:
            c = tones[max(0, min(4, k - (i > 4)))]
        body[x, y] = (*c, 255)
    for x, y in there:
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = x + a, y + b
            if q not in there and 0 <= q[0] < CELL and 0 <= q[1] < CELL:
                edge[q] = (*PAL['o'], 255)
    crumbs = {}
    for q in there:                                 # no speck of one tone alone
        c = body[q]
        by = [body[r] for r in ((q[0] + 1, q[1]), (q[0] - 1, q[1]), (q[0], q[1] + 1), (q[0], q[1] - 1)) if r in there]
        if by and c not in by:
            crumbs[q] = max(set(by), key=by.count)
    for q, c in crumbs.items():
        body[q] = c
    return im


def soot(row, i):
    return small_cloud(row, i % 7, SOOT)[i // 7]


def boom(row, i):
    """Fire first, and then the smoke of it, with a red heart that goes out."""
    age = i % 7
    def hot(heart, k):
        if age < 2:
            return PAL['N' if heart > (.42, .62)[age] else 'M' if heart > (.2, .36)[age] else 'L' if heart > (.04, .14)[age] else 'K']
        if age < 4 and heart > (.44, .7)[age - 2]:
            return PAL['M' if heart > (.62, .9)[age - 2] else 'L']
        if age < 5 and heart > (.26, .5, .72)[age - 2]:
            return PAL['K']
        return SMOKE[max(0, k - (age > 5))]
    return small_cloud(row, age, SMOKE, hot)[i // 7]


def drop(i):
    """24 x 44, its lower end in the 40th row: a heavy drop of ink, and what comes after it."""
    cv = room(24, 44, 12, 40)
    p = Part(cv, 'ink', edge='o')
    s = (-1, 0, 1)[i]
    p.fill(curve([(0, 38 + s, True), (2.2 + .5 * s, 26, False), (6.4, 14, False), (9.0 - .4 * s, 6, False), (6.6, .8, False), (0, -.8, False), (-6.6, .8, False), (-9.0 - .4 * s, 6, False), (-6.4, 14, False), (-2.2 + .5 * s, 26, False)]), '1')
    p.tone(curve([(-1, 27, True), (3.0, 14, False), (5.4, 6.4, False), (3.2, 3, False), (-2, 3.4, False), (-5.6, 7, False), (-4.2, 14, False)]), '2')
    p.tone(curve([(-3.4, 13, False), (-2.2, 8, False), (-3.8, 5.6, False), (-5.6, 8, False)]), '4')
    b = Part(cv, 'bits', edge='o')
    for n, (x, z, r) in enumerate(((3.6, 34, 1.7), (-3.8, 36.4, 1.3))):
        b.fill(curve([(x + r * math.cos(q), z - s * (1 - 2 * n) + r * math.sin(q), False) for q in (0, 1.05, 2.1, 3.14, 4.2, 5.2)]), '2')
    return cell(cv, [b, p], least=())


# ---- "Don't look."
def eye(row, i):
    """13 x 17, over a window of 9 x 13, whose middle is the 7th column and the 9th row."""
    im = Image.new('RGBA', (13, 17))
    px = im.load()
    if i == 4:
        for y, r in enumerate(['.oo.', 'oUUo', 'oUUo', 'oUUo', '.oo.']):
            for x, ch in enumerate(r):
                if ch != '.':
                    px[4 + x, 6 + y] = PAL[ch]
        return im
    lean, open_ = (-1, 1)[row], (1.2, 3.2, 5.4, 6.2)[i]
    for j in range(13):
        s = round(lean * (6.5 - j) * -.22)
        half = 4.6 * math.sqrt(max(0, 1 - ((j - 6) / (open_ + .4)) ** 2)) if abs(j - 6) <= open_ else -1
        for k in range(9):
            x, y = 2 + k + s, 2 + j
            if not 0 <= x < 13:
                continue
            if abs(k - 4) <= half - .2:
                top = 6 - j > open_ - 1.6
                px[x, y] = PAL['T' if top or k > 6 else 'S']
            else:                                   # the lids: they are the shutters
                px[x, y] = (9, 8, 20) if abs(k - 4) > half + 1.2 or half < 0 else PAL['j']
    return im


LOOK = [(36, 34, 74), (66, 66, 122), (108, 116, 178), (166, 184, 226), (222, 232, 252)]


def look(i):
    """136 x 88, its middle in the middle. An eye's look on the ground: a pale shape like an eye, a ring round what it looks at. When it has seen somebody, it narrows and burns."""
    im = Image.new('RGBA', (136, 88))
    px = im.load()
    wide, high = [(60, 5), (64, 22), (65, 37), (65, 37), (64, 36), (67, 41), (67, 33)][i]
    hot = i > 4
    for y in range(88):
        for x in range(136):
            u, v = x + .5 - 68, y + .5 - 44
            lid = high * (1 - (abs(u) / wide) ** 1.75) if abs(u) < wide else 0
            d = lid - abs(v)
            if d <= 0:
                continue
            r = math.hypot(u, v / .62)
            iris = (31.4, 32.0, 29.6)[(i - 2) % 3 if not hot else 2]
            a = (math.degrees(math.atan2(v / .62, u)) + 3 * i) % 15
            if d < 2 or i > 1 and abs(r - iris) < 1.3:
                c = LOOK[4 if hot else 3]           # the lids, and the ring
            elif i > 1 and r < 10.5:
                c = LOOK[0] if math.hypot(u + 3, v + 2) > 2.6 else LOOK[4]                    # (with a glint)
            elif i > 1 and r < 12.2:
                c = LOOK[2]
            elif i > 1 and r < iris:
                c = LOOK[3 if hot else 2] if a < 3.4 and r > 14 + 4 * square.mess(int((math.degrees(math.atan2(v / .62, u)) + 3 * i) // 15), 4) else LOOK[2 if hot else 1] if (x + y) % 2 else None
            else:
                c = LOOK[2] if hot and (x + y) % 2 else LOOK[1] if (x + 2 * (y % 2)) % 4 == 0 else None
            if c:
                px[x, y] = (*c, 255)
    return im


# ---- what he says to himself. It lies in the way, and one gets stuck in it
DOUBTS = ["THEY'RE BUSY", 'NOT NOW', "DON'T BOTHER", 'TOO LATE', 'WHY WOULD THEY?']
INKS = {'0': (16, 13, 32), '1': (30, 25, 56), '2': (48, 41, 84), '3': (134, 124, 188), '4': (188, 180, 226)}
BLOT = 40, 24.8                                     # px: so big it lies there, and as big is the ring in which it comes down


def said(text):
    """The places of the letters' dots of it, across from its middle, down; and which letter it is: on two lines."""
    lesson.LETTERS.update(MORE)
    words = text.split(' ')
    lines = [' '.join(words[:-1]), words[-1]]
    got = []
    for n, line in enumerate(lines):
        rows = [lesson.LETTERS[ch] if ch != ' ' else ['...'] * 7 for ch in line]
        wide = sum(len(r[0]) + 1 for r in rows) - 1
        x = -(wide // 2)
        for m, r in enumerate(rows):
            got += [(x + i, (-10, 1)[n] + j + round(.7 * math.sin(m * 2.1 + n)), m + 9 * n) for j, row in enumerate(r) for i, c in enumerate(row) if c == '#']
            x += len(r[0]) + 1
    return got


def ink(row, i):
    """112 x 68, its middle in the middle: 3 it comes down and bursts, 4 it lies there, 4 it breaks up."""
    im = Image.new('RGBA', (112, 68))
    px = im.load()
    dots = said(DOUBTS[row])
    wide, tall = BLOT
    grow = (.50, .92, 1.08, 1, 1, 1, 1, 1.04, .84, .58, .32)[i]
    flow = (i - 3) / 4 if 3 <= i < 7 else 0

    def edge(a):
        return .93 + .05 * math.sin(3 * a + row) + .035 * math.sin(5 * a + TAU * flow + 2 * row) + .03 * math.sin(8 * a - TAU * flow)
    blobs, rnd = [], random.Random(row * 5 + 1)
    if i < 4:                                       # tongues of it with round heads, and drops that fly on
        for n in range(15):
            a = TAU * (n + .6 * rnd.random()) / 15
            far = (.62, 1.04, 1.16, 1.12)[i] + .16 * rnd.random()
            for q, big in ((far, (3.4, 3.6, 2.8, 1.7)[i]), (far - .12, (2.8, 2.6, 1.8, .9)[i])):
                blobs.append((wide * q * math.cos(a), tall * q * math.sin(a), big * (.7 + .5 * rnd.random())))
    if i > 6:                                       # it runs apart into drops
        for n in range(13):
            a, far = TAU * n / 13 + row, (i - 6) * 4.4
            blobs.append((wide * .66 * math.cos(a) + far * math.cos(a), tall * .62 * math.sin(a) + .6 * far * math.sin(a), 8.4 - (i - 6) * 1.7))
    depth = {}
    for y in range(68):
        for x in range(112):
            u, v = x + .5 - 56, y + .5 - 34
            a = math.atan2(v / tall, u / wide)
            r = math.hypot(u / wide, v / tall) / (grow * edge(a))
            if i > 6:
                r = r * 1.5 if i < 9 else 9
            r = min([r] + [math.hypot(u - p, (v - q) / .7) / max(.6, big) for p, q, big in blobs])
            if r < 1:
                depth[x, y] = r
    for (x, y), r in depth.items():
        rim = any((x + a, y + b) not in depth for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        shine = (x, y - 2) not in depth and (x, y - 1) in depth and math.sin(x * .32 + row) > -.2
        px[x, y] = (*INKS['3' if shine else '0' if rim else '2' if r > .86 else '1'], 255)
    if i > 1:
        for x, y, m in dots:
            if i > 6:                               # the letters come loose
                x, y = x + round((i - 6) * 2.2 * math.cos(m * 1.9)), y + round((i - 6) * 1.6 * math.sin(m * 2.7)) - (i - 6)
            X, Y = 56 + x, 34 + y
            if 0 <= X < 112 and 0 <= Y < 68 and (i < 7 or (x + y + m) % 5 > i - 7):
                px[X, Y] = (*INKS['3' if i in (2, 9, 10) else '4'], 255)
    return im


# ---- "Don't go."
SOLE = ['.##.', '####', '####', '####', '.##.', '.##.', '####', '.##.']


def step(i):
    """36 x 22, its middle in the middle: where Lio stands, both his feet. A ring round them, like the light of his lantern."""
    im = Image.new('RGBA', (36, 22))
    px = im.load()
    tone = [(150, 140, 196), (222, 214, 246), (255, 236, 178), (255, 246, 214), (255, 214, 120)][i]
    for x0 in (11, 20):
        for j, row in enumerate(SOLE):
            for k, c in enumerate(row):
                if c == '#':
                    px[x0 + k + (1 if x0 > 15 else 0), 7 + j] = (*tone, 255)
    if i:
        r = (0, 13, 14.5, 16, 17)[i]
        for y in range(22):
            for x in range(36):
                u, v = x + .5 - 18, (y + .5 - 11) / .62
                if abs(math.hypot(u, v) - r) < .8 and (i > 2 or (round(math.degrees(math.atan2(v, u))) % 30) < 18):
                    px[x, y] = (*tone, 255)
    return im


def puff(i):
    """44 x 44, its middle in the 26th row: a broom or a cake that isn't there any more."""
    cv = room(44, 44, 22, 26)
    t, p, b = i / 6, Part(cv, 'soot', edge='o' if i < 4 else None), Part(cv, 'bits', edge=None, crease=False)
    rnd = random.Random(5)
    for n in range(8):
        a = TAU * n / 8 + rnd.random()
        far, big = 4 + 10 * t ** .6, (6.4 + 2 * rnd.random()) * (1 - t) ** .8
        x, z = far * math.cos(a), .8 * far * math.sin(a) + 7 * t
        if big > 1.4:
            p.fill(curve([(x + big * math.cos(q), z + big * math.sin(q), False) for q in (0, 1.05, 2.1, 3.14, 4.2, 5.2)]), '1')
            p.tone(curve([(x - .2 * big + .55 * big * math.cos(q), z + .28 * big + .45 * big * math.sin(q), False) for q in (0, 1.05, 2.1, 3.14, 4.2, 5.2)]), '2')
        x, z = (5 + 15 * t) * math.cos(a + .4), (4 + 11 * t) * math.sin(a + .4) + 9 * t
        if i < 6 or n % 2:
            b.stamp(['2', '3'] if n % 2 else ['3'], round(x), round(z))
    return cell(cv, [p, b], least=((3, '1'), (3, '2')))


# ---- somebody stays
HUG = 48, 52, 24, 44                                # the cell, its middle, the ground row
RISE = 0, 0, 5, 11, 17, 23, 30, 40, 60, 60, 60, 60                                              # how far up him his colours have come


def hug(i):
    """He is in Lio's arms, from his left side; Lio stands to the left of him and looks to the right. 1 he runs into them, 1 they close, 6 his colours come back from the ground up, 4 they stand there and breathe."""
    from . import freed
    w, h, cx, gy = HUG
    b = (0, 0, 1, 0, 1, 0, 1, 0, 0, 1, 1, 0)[i]     # he sobs, and then he breathes
    more = dict(size='small', broom=None, cake=False, both=False, rope='floor', flow=i / 12, tears=(.2, .6, 1, 1, 1, .8, .5, 0, 0, 0, 0, 0)[i], lean=(8, 50, 46, 48, 46, 48, 46, 46, 46, 46, 46, 46)[i], nod=(4, 40, 36, 38, 36, 38, 36, 36, 36, 34, 34, 36)[i], lift=1.2 * b,
                at=(0, 0, 0 if i == 0 else -13 if i == 1 else -11), rh=((15, 12, 20) if i == 0 else (25, 8, 15 + b)), lh=((15, -12, 22) if i == 0 else (26, -9, 17 + b)), palms=((1, 0, .2), (1, 0, .2)), tame=(0, 0, 0, 0, .2, .5, .8, 1, 1, 1, 1, 1)[i])
    dark, light = Pose(face='shut', puff=1, **more), Pose(face='shut' if i < 7 else 'rests', puff=0, **more)
    x, y = D.CX - cx, D.GY - gy
    a = flat(D.layers(lambda p: views.draw('side-left', p), dark), PAL).crop((x, y, x + w, y + h))
    c = Image.new('RGBA', (freed.W, freed.H))
    got = flat(freed.layers(light, 'side-left'), freed.TRUE)
    c = Image.new('RGBA', (w, h))
    c.paste(got, (cx - freed.CX, gy - freed.GY))
    im, px, true = a.copy(), a.load(), c.load()
    to = im.load()
    for y in range(h):
        for x in range(w):
            edge = gy - RISE[i] - 1.6 * math.sin(x * .9 + i) if RISE[i] < 60 else -9
            if RISE[i] and y > edge:
                to[x, y] = true[x, y]
                if y < edge + 1.2 and true[x, y][3]:
                    to[x, y] = (255, 236, 178, 255)
    if i:                                           # Lio's hands: one on his back, one on his hair
        for rows, v in ((['.ooo.', 'ollko', 'okkjo', '.ooo.'], gy - 13 - b), (['.oo..', 'ollo.', 'olkko', '.ooo.'], gy - 23 - b)):
            u = max(x for x in range(6, 34) if to[x, v + 1][3]) - 3
            for j, row in enumerate(rows):
                for k, ch in enumerate(row):
                    if ch != '.' and (ch != 'o' or to[u + k, v + j][3]):
                        to[u + k, v + j] = (*freed.TRUE[{'o': 'j', 'l': 'm', 'k': 'k', 'j': 'j'}[ch]], 255)
    return im


SPOKEN = "ABCDEFGHIKLMNOPRSTUVWY.,?'-!J"                  # (a new one goes to the end: Birthday.LETTERS, LD_LETTERS)
MORE = {'M': ['#...#', '##.##', '#.#.#', '#.#.#', '#...#', '#...#', '#...#'], 'V': ['#...#', '#...#', '#...#', '.#.#.', '.#.#.', '..#..', '..#..'], '-': ['..', '..', '..', '##', '..', '..', '..'], "'": ['#', '#', '.', '.', '.', '.', '.'], '!': ['#', '#', '#', '#', '#', '.', '#'], 'J': ['...#', '...#', '...#', '...#', '...#', '#..#', '.##.']}


def word(row, i):
    lesson.LETTERS.update(MORE)
    return lesson.word(SPOKEN[i], bool(row))


ROWS = {
    'ground': [[(square.ground,)]],
    'banner': [[(square.banner, k)] for k in range(2)],
    'table': [[(table, k) for k in range(2)]],
    'statue': [[(statue, i) for i in range(8)]],
    'candle': [[(candle, i) for i in range(4)]],
    'shade': [[(shade, r, i) for i in range(9)] for r in range(20)],
    'cake': [[(cake, i) for i in range(17)]],
    'soot': [[(soot, r, i) for i in range(14)] for r in range(6)],
    'boom': [[(boom, r, i) for i in range(14)] for r in range(6)],
    'drop': [[(drop, i) for i in range(3)]],
    'eye': [[(eye, r, i) for i in range(5)] for r in range(2)],
    'look': [[(look, i) for i in range(7)]],
    'ink': [[(ink, r, i) for i in range(11)] for r in range(5)],
    'step': [[(step, i) for i in range(5)]],
    'puff': [[(puff, i) for i in range(7)]],
    'hug': [[(hug, i) for i in range(12)]],
    'word': [[(word, r, i) for i in range(len(SPOKEN))] for r in range(2)],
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
            path = out('sprites', 'enemies', f'doubt-{n}.png')
            sheet.save(path)
            print('wrote', os.path.relpath(path), sheet.size, 'cells', (w, h))


if __name__ == '__main__':
    build([a for a in sys.argv[1:] if a in ROWS] or list(ROWS))
