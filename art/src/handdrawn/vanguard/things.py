"""What the Vanguard's fight is played with, for the game (game/scripts/actors/long_night_vanguard.gd, ranks.gd) and the preview page (page/js/combat-vanguard.js). A street of Concord, on the night
when nobody came: six houses, one of each people, the gate shut, and the flood coming up between the stones:

    sprites/enemies/vanguard-street.png    the street and the houses at its end, 240 x 304: a loop of 6, for black water runs in its gutters
    sprites/enemies/vanguard-dawn.png      the same street, once the sun has come over the roofs: 240 x 304
    sprites/enemies/vanguard-window.png    the six windows, a row each, in cells of 24 x 26, where they are (WINDOWS): lit (2), the shutters close (2), shut (1)
    sprites/enemies/vanguard-pool.png      their light on the stones, a row each, in cells of 72 x 64, its top middle under the window, at the houses' foot: bright, dim, nearly gone
    sprites/enemies/vanguard-soldier.png   one of the crowd, in cells of 96 x 80, his foot at (48, 57): two kinds of helmet, sixteen rows each: he faces the eight ways (from the right,
                                           clockwise). In the first eight he comes up (4), stands (2), levels his spear (4, a step), marches (4), thrusts (3); and stands (2), levels (4) and
                                           marches (4) with nobody beside him, in gold. In the other eight he falls: to his left, to his right, forward (4 each, stiff as a domino), and goes
                                           under where he lies (2 each)
    sprites/enemies/vanguard-puddle.png    the flood round his feet, in cells of 40 x 22, its middle at (20, 11): it comes (3), a loop of 4, it goes (3)
    sprites/enemies/vanguard-splash.png    somebody comes up, or falls in, in cells of 56 x 48, its foot at (28, 36): 6 drawings; and the captain himself, in cells twice as large (crash)
    sprites/enemies/vanguard-swirl.png     where the banner has swept, all round, in cells of 176 x 108, his middle at (88, 62): eight ways (he sets off where he looks, and goes round to
                                           his right), 5 drawings each
    sprites/enemies/vanguard-spark.png     a blow on a covered one: in cells of 28 x 28, its middle at (14, 14): 4 drawings; and the same in gold
    sprites/enemies/vanguard-shard.png     bits of iron, of a red shield, of bronze, of gold, in cells of 14 x 14: they turn (4), and lie there (2)
    sprites/enemies/vanguard-glint.png     a glint of gold, in cells of 16 x 16, its middle at (8, 8): five drawings
    sprites/enemies/vanguard-word.png      what one hears, letter by letter (WORD), in cells of 22 x 26, its foot at (11, 20), two drawings each: the crowd's, the captain's, and what rings

    python3 -m handdrawn.vanguard.things [name ...]
"""
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor

from PIL import Image

from builders.common import out
from handdrawn.drake.things import STROKES as HEARD
from handdrawn.golem.things import GLINTS
from handdrawn.scorpion.things import STROKES as THIN
from handdrawn.troll.things import LETTERS as FAT
from handdrawn.troll.things import oval
from lib.pen import Canvas, Part, compose, curve, flat, ribbon
from lib.plate import Frame

from .drawing import LEAST, Eye, man
from .palette import DARK, PAL
from .skeleton import Man, clamp, near
from .views import VIEWS

TAU = math.tau
RIM = 14                                            # px of canvas round a cell, so that the pen has room at its edges
WIDE, HIGH = 240, 304                               # the arena
FOOT = 34                                           # the row where the houses stand on the street
PEOPLES = ['human', 'elf', 'dwarf', 'orc', 'merfolk', 'beastkin']
HOUSES = [(0, 30), (31, 62), (63, 92), (148, 177), (178, 209), (210, 240)]                    # theirs, three on each side of the gate
WINDOWS = [(15, 17), (47, 16), (78, 18), (163, 18), (194, 16), (225, 19)]                     # the middle of each one's window
MORE = {'A': (13, 11, 25), 'B': (21, 19, 38), 'C': (29, 27, 51), 'H': (37, 36, 65), 'I': (47, 47, 80), 'J': (60, 62, 99), 'K': (80, 86, 128),                     # stones, at night
        'L': (44, 32, 48), 'M': (66, 46, 56), 'N': (94, 66, 64), 'O': (128, 92, 74), 'P': (168, 126, 86),                                                         # the same, in the light of a window
        'U': (34, 26, 44), 'V': (52, 40, 58), 'W': (74, 58, 72), 'X': (100, 82, 90),                                                                              # plaster, beams
        '!': (122, 58, 30), '@': (214, 128, 44), '$': (250, 194, 88), '%': (255, 240, 178), '0': (255, 255, 255)}                                                 # light
INK = {**PAL, **MORE}
WARM = {'A': 'L', 'B': 'L', 'C': 'M', 'H': 'M', 'I': 'N', 'J': 'O', 'K': 'P', '5': 'L', '6': 'M', '7': 'N', '8': 'O', '9': 'P'}
WAYS = ['side', 'down-side', 'down', 'down-side-left', 'side-left', 'up-side-left', 'up', 'up-side']                                                              # from the right, clockwise


# ---- canvases
def room(w, h, x, y, dx=0, dy=0):
    return Canvas(w + 2 * RIM, h + 2 * RIM, x + RIM + dx, y + RIM + dy)


def cell(cv, parts, least=(), cut=False):
    parts = [p for p in parts if p.mask.getbbox()]
    im = flat(compose(parts, DARK, least=least), INK) if parts else Image.new('RGBA', (cv.w, cv.h))
    x0, y0, x1, y1 = im.getbbox() or (RIM, RIM, RIM, RIM)
    if not cut and (min(x0, y0) < RIM or x1 > cv.w - RIM or y1 > cv.h - RIM):
        raise SystemExit(f'it is cut off: {x0 - RIM, y0 - RIM, x1 - RIM, y1 - RIM} in {cv.w - 2 * RIM, cv.h - 2 * RIM}')
    return im.crop((RIM, RIM, cv.w - RIM, cv.h - RIM))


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


def mess(*n):
    """A number from 0 to 1 that belongs to these."""
    q = 0
    for v in n:
        q = (q * 73 + int(v) * 179 + 41) % 10007
    return (q * q % 9973) / 9973


# ---- one of the crowd
W, H, CX, CY = 96, 80, 48, 57
KINDS = (1, 0)                                      # a kettle hat; a cone with a guard for the nose
COMES = [dict(sunk=26, arm='none', shield=None), dict(sunk=15, arm='none', eye='wide'), dict(sunk=5, reach=-2), dict(sunk=-1.4, reach=1.5, pitch=-3)]
STANDS = [dict(), dict(up=.7, reach=.6)]
LEVELS = [dict(arm='level', pitch=4), dict(arm='level', pitch=7, up=1.6, reach=1.2, roll=2), dict(arm='level', pitch=5, reach=.6), dict(arm='level', pitch=7, up=1.6, reach=1.2, roll=-2)]
MARCHES = [dict(pitch=2, roll=-3), dict(pitch=1, up=1.8), dict(pitch=2, roll=3), dict(pitch=1, up=1.8)]
THRUSTS = [dict(arm='level', pitch=-8, reach=-6.4, sway=8), dict(arm='level', pitch=16, reach=9, eye='wide'), dict(arm='level', pitch=12, reach=7.4)]
OVER = (13, 38, 66, 87)                             # how far he has fallen over in each drawing: he tips slowly, and comes down fast


def soldier(kind, row, i):
    """row: the way he faces; and from 8 on the same, as he falls."""
    gold = False
    if row < 8:
        acts = COMES + STANDS + LEVELS + MARCHES + THRUSTS
        if i >= len(acts) + 10:
            return Image.new('RGBA', (W, H))
        gold = i >= len(acts)
        how = dict((acts + STANDS + LEVELS + MARCHES)[i])
    else:
        if i >= 18:
            return Image.new('RGBA', (W, H))
        side, k = divmod(i, 6)
        a, sunk = (OVER + (88, 88))[k], (0, 0, 0, .6, 3.4, 6)[k]
        how = dict(arm='flail' if k < 4 else 'none', eye='wide' if k < 3 else 'shut', sunk=sunk, **[dict(roll=-a), dict(roll=a), dict(pitch=a)][side])
    cv = room(W, H, CX, CY)
    e = Eye(cv, VIEWS[WAYS[row % 8]])
    man(e, Man((0, 0), kind=KINDS[kind], **how), Frame(), 'man')
    names = ['man', 'man spear', 'man shield', 'man hand']
    im = cell(cv, list(e.parts(names).values()), least=LEAST)
    if gold:                                        # nobody is beside him: that is his whole outline
        px, clear = im.load(), im.copy().load()
        for y in range(H):
            for x in range(W):
                if clear[x, y][3] and any(not (0 <= x + a < W and 0 <= y + b < H) or not clear[x + a, y + b][3] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    px[x, y] = (*INK['S' if x + y < CX + CY - 26 + 12 or (x + y) % 9 < 2 else 'R'], 255)
    return im


# ---- the street
def paved(x, y):
    """Old paving: it is laid in arches, one beside the other. (the tone of the stone there, or None for a joint; how far up on it)"""
    gy = 2 * (y - FOOT)
    c = x // 48
    dx = x + .5 - 48 * c - 24
    v = gy + (34 - math.sqrt(34 * 34 - dx * dx)) + (9 if c % 2 else 0) + 400
    k = int(v // 10)
    s = 34 * math.asin(dx / 34) + (5.2 if k % 2 else 0) + 200
    n = int(s // 10.4)
    if v % 10 < 2.1 or s % 10.4 < 1.3:
        return None, 0
    return 2 + (mess(c, k, n) > .32) + (mess(n, c, k, 7) > .8), (10 - v % 10) / 10


SPILLS = [(58, 226, 15, 6), (187, 246, 18, 7), (34, 150, 11, 5), (203, 128, 12, 5), (118, 286, 20, 6), (92, 92, 9, 4), (150, 176, 8, 3.4)]                            # where the flood stands between the stones
GRATE = (120, 131, 17, 8.5)                         # and where it comes from


def water(x, y, i, d):
    """Black water: d: how far that is from its edge, in px."""
    w = math.sin(x * .3 + y * .55 + 2 * math.sin(y * .2 + TAU * i / 6)) + .5 * math.sin(y * 1.1 - TAU * i / 6)
    return '7' if d < 1 else '6' if d < 2 or w > .95 else '5'


def street(i):
    im = Image.new('RGBA', (WIDE, HIGH))
    for y in range(HIGH):
        for x in range(WIDE):
            if y < FOOT:
                put(im, x, y, 'A')
                continue
            tone, up = paved(x, y)
            ch = 'B' if tone is None else 'ABCHIJ'[tone + (up > .72 and tone > 1)]
            side = min(x, WIDE - 1 - x)
            if side < 4:                            # a kerb, and the gutter along it
                ch = 'A' if (y + (3 if x < 9 else 9)) % 15 == 0 else 'IHC'[min(2, side // 2)] if side < 3 else 'A'
            elif side < 10:
                d = min(side - 4, 9 - side)
                run = math.sin((y + (8 if x > 99 else 0)) * .34 - TAU * i / 6 + math.sin(side * 1.3)) + .4 * math.sin(y * .9 - TAU * i / 3)
                ch = '6' if d == 0 else '7' if run > 1.05 else '6' if run > .5 else '5'
            elif side == 10:
                ch = 'I'
            elif side == 11:
                ch = 'A'
            for cx, cy, rx, ry in SPILLS:
                e = math.hypot((x + .5 - cx) / (rx * (1 + .12 * math.sin(3 * math.atan2(y - cy, x - cx) + cx))), (y + .5 - cy) / ry)
                if e < 1:
                    ch = water(x, y, i, (1 - e) * ry)
                elif e < 1.18 and side > 11 and tone is not None:
                    ch = 'BC'[tone > 2]             # the stones round it are wet
            cx, cy, rx, ry = GRATE
            e = math.hypot((x + .5 - cx) / rx, (y + .5 - cy) / ry)
            if e < 1.16:                            # the drain
                ch = 'A' if e > 1.06 else 'cd'[x + y < cx + cy - 6] if e > .86 else '5' if (x - cx + 30) % 6 in (1, 2, 3, 4) and abs(y - cy) > .5 else 'bc'[x < cx]
                if e < .86 and ch == '5' and math.sin(x * .7 + y + TAU * i / 6) > .8:
                    ch = '6'
            put(im, x, y, ch)
    for k in range(6):
        house(im, k)
    gate(im)
    for x in range(WIDE):                           # the shade at their feet
        for y, q in ((FOOT, 'A'), (FOOT + 1, 'A'), (FOOT + 2, 'B')):
            if 11 < x < WIDE - 12:
                put(im, x, y, q)
    return im


def dawn():
    """The same stones, each colour of the night with one of the morning in its place; and the windows are shut."""
    im = street(0)
    for k, (x, y) in enumerate(WINDOWS):
        w = window(k, 4)
        im.paste(w, (x - 12, y - 13), w)
    to = {}
    px = im.load()
    for y in range(HIGH):
        for x in range(WIDE):
            c = px[x, y][:3]
            if c not in to:
                light = sum(c) / 765
                to[c] = tuple(min(255, round(v * 1.42 + a + b * light)) for v, a, b in zip(c, (30, 22, 24), (74, 44, 6)))
            px[x, y] = (*to[c], 255)
    return im


WALLS = {'human': 'UVW', 'elf': 'bcd', 'dwarf': 'CHI', 'orc': 'mst', 'merfolk': '678', 'beastkin': 'stu'}


def hole(kind, x, y):
    """Whether that is in the window, from its middle. Each people has its own."""
    a = abs(x)
    if kind == 'human':
        return a <= 5 and abs(y) <= 5
    if kind == 'elf':
        return -8 < y <= 6 and a <= (4.4 if y > -2 else 4.4 * math.sqrt(max(0, 1 - ((y + 2) / 6.4) ** 2)))
    if kind == 'dwarf':
        return a <= 5 and abs(y) <= 4
    if kind == 'orc':
        return -6 <= y <= 5 and a <= (y + 7) * .5
    if kind == 'merfolk':
        return x * x + y * y <= 34
    return y <= 5 and (a <= 6 if y > 0 else (a / 6.4) ** 2 + (y / 5.4) ** 2 <= 1)


def house(im, k):
    kind, (x0, x1), (wx, wy) = PEOPLES[k], HOUSES[k], WINDOWS[k]
    low, mid, top = WALLS[kind]
    for x in range(x0, x1):
        for y in range(FOOT):
            u, a = x - x0, abs(x + .5 - wx)
            ch = mid
            if kind == 'human':                     # beams and plaster
                ch = low if x in (x0, x0 + 1, x1 - 1, x1 - 2) or y in (3, 4, 27, 28) or abs(abs(u - 14.5) - (y - 5) * .5 - 2) < .9 and y < 27 and a > 8 else 'W' if mess(k, x // 5, y // 3) > .3 else 'V'
            elif kind == 'elf':                     # tall pale stones, and a vine
                ch = low if x in (x0, x1 - 1) or y % 11 == 0 else top if a < 9 and y < 6 or mess(k, u // 4, y // 11) > .72 else mid
                if u in (3, 4, 5) and math.sin(y * .7) * 1.4 + 4 > u > math.sin(y * .7) * 1.4 + 2:
                    ch = 'I'
            elif kind == 'dwarf':                   # great blocks
                r = y // 7
                ch = low if y % 7 == 0 or (u + 7 * (r % 2)) % 14 == 0 else top if y % 7 == 1 or mess(k, (u + 7 * (r % 2)) // 14, r) > .75 else mid
            elif kind == 'orc':                     # logs
                ch = low if y % 5 == 0 or u < 2 or x > x1 - 3 else top if y % 5 == 1 and mess(k, u // 6, y // 5) > .3 else mid
            elif kind == 'merfolk':                 # scales
                r = y // 4
                e = math.hypot(((u + 3 * (r % 2)) % 6) - 2.5, (y % 4) - .5)
                ch = low if e > 3 or x in (x0, x1 - 1) else top if e < 1.2 and mess(k, u // 6, r) > .45 else mid
            else:                                   # earth and straw
                ch = (low if (x * 3 + y) % 5 < 2 else 'u' if (x * 3 + y) % 5 == 2 else mid) if y < 6 + (x * 5 % 4) else mid if mess(k, x // 3, y // 2) > .25 else low
            if hole(kind, x - wx, y - wy):
                ch = 'A'
            elif any(hole(kind, x - wx + p, y - wy + q) for p, q in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                ch = top if x < wx + 2 else mid
                if low == 'U':
                    ch = 'U'
            if y == wy + 8 and a < 9:               # the sill
                ch = 'I' if x < wx + 4 else 'H'
            elif y == wy + 9 and a < 9:
                ch = 'A'
            if y > FOOT - 3:
                ch = 'B' if y < FOOT - 1 else 'A'
            put(im, x, y, ch)


def gate(im):
    """Two leaves of oak, a bar across, an arch of stone round it. It is shut."""
    cx = 120
    for x in range(93, 147):
        for y in range(FOOT):
            a = abs(x + .5 - cx)
            arch = 21.4 if y > 14 else 21.4 * math.sqrt(max(0, 1 - ((14 - y) / 17) ** 2))
            if a > arch:
                ring_ = arch + 5
                ch = ('I' if x < cx else 'H') if a < ring_ and int(y * .9 + a * .6) % 6 else 'B' if a < ring_ else 'C' if (y % 8 and (x + 6 * (y // 8 % 2)) % 12) else 'B'
            else:
                ch = 'A' if a < 1 else 'stm'[(int(a) // 5) % 2 * 2 if int(a) % 5 else 2]
                if int(a) % 5 == 0 and a > 1:
                    ch = 'm'
                if y in (9, 10, 27, 28):            # iron bands
                    ch = 'c' if y in (9, 27) else 'a'
                    if int(a) % 5 == 2 and y in (9, 27):
                        ch = 'e'
                if 17 <= y <= 20 and a < 19:        # the bar
                    ch = 'u' if y == 17 else 't' if y < 20 else 'm'
                if 15 <= y <= 22 and 11 < a < 14:
                    ch = 'd' if y < 17 else 'b'
            if y > FOOT - 2:
                ch = 'A'
            put(im, x, y, ch)


# somebody stands behind it, and looks out
WATCHER = {'human': ['.###.', '#####', '#####', '.###.', '#####', '#####'], 'elf': ['..##..', '######', '.####.', '..##..', '.####.', '.####.', '.####.'], 'dwarf': ['.####.', '######', '######', '######', '######'],
           'orc': ['.##.', '####', '####', '.##.', '####', '####'], 'merfolk': ['...#...', '..###..', '.#####.', '..###..', '...#...', '.#####.', '#######'], 'beastkin': ['#...#', '##.##', '#####', '#####', '.###.', '#####', '#####']}


def window(k, i):
    """It is lit, and somebody looks out of it (2); the shutters close (2); shut (1)."""
    im = Image.new('RGBA', (24, 26))
    kind, (wx, wy) = PEOPLES[k], WINDOWS[k]
    shut = (0, 0, 4, 1, 0)[i]                       # so wide open the shutters are yet, from the middle
    for y in range(26):
        for x in range(24):
            u, v = x - 12, y - 13
            if not hole(kind, u, v):
                continue
            if i < 2 or abs(u + .5) < shut:
                e = math.hypot(u / 6, (v - 1) / 6)
                ch = '%$@!'[clamp(int(e * 3.4 + (.3 if i == 1 else 0) + (i == 3)), 0, 3)]
                if kind in ('human', 'dwarf') and u == 0 or kind == 'human' and v == 0 or kind == 'dwarf' and u in (-3, 3):
                    ch = 'U'                        # its bars
            else:                                   # planks
                ch = 'A' if u in (-1, 0) and i == 4 else 'V' if (u + 12) % 3 == 0 else 'W' if u < 0 else 'V'
                if v in (-3, 3):
                    ch = 'b'
            put(im, x, y, ch)
    if i < 2:
        w = WATCHER[kind]
        rows(im, [''.join('U' if c == '#' and hole(kind, p - len(r) // 2, q + 7 - len(w)) else '.' for p, c in enumerate(r)) for q, r in enumerate(w)], 12 - len(w[0]) // 2 + (i if kind in ('elf', 'orc') else 0), 13 + 6 - len(w) + (kind == 'dwarf') * -1)
    return im


def pool(k, i):
    """Its light on the stones."""
    im, (wx, wy) = Image.new('RGBA', (72, 64)), WINDOWS[k]
    base = _street()
    long, slim = (56, 40, 24)[i], (1, .8, .6)[i]
    for y in range(64):
        for x in range(72):
            gx, gy = wx + x - 36, FOOT + 3 + y
            if not (0 <= gx < WIDE and gy < HIGH) or y >= long:
                continue
            u = y / long
            half = (6.5 + 13 * (y / 56)) * slim * math.sqrt(max(0, 1 - max(0, (u - .72) / .28) ** 2))
            a = abs(x + .5 - 36)
            if a > half:
                continue
            ch = NAMED[base.getpixel((gx, gy))[:3]]
            to = WARM.get(ch, ch)
            if i == 0 and a < half * .62 and u < .74:
                to = {'L': 'M', 'M': 'N', 'N': 'O', 'O': 'P', 'P': 'P'}.get(to, to)
            if i == 2 and to in 'L':
                continue
            put(im, x, y, to)
    return im


NAMED, _base = {}, []


def _street():
    if not _base:
        for ch, c in INK.items():
            NAMED.setdefault(c, ch)
        _base.append(street(0))
    return _base[0]


# ---- the flood, wherever one of them stands
def puddle(i):
    im = Image.new('RGBA', (40, 22))
    k = (.35, .68, .92, 1, 1, 1, 1, .82, .56, .28)[i]
    for y in range(22):
        for x in range(40):
            a = math.atan2(2 * (y + .5 - 11), x + .5 - 20)
            d = k * (13.6 + 1 * math.sin(3 * a + i * TAU / 4) + .7 * math.sin(5 * a - i * TAU / 4)) - math.hypot(x + .5 - 20, 2 * (y + .5 - 11))
            if d > 0:
                put(im, x, y, '8' if d < 1.7 and math.sin(4 * a - i * TAU / 4) > -.2 else '7' if d < 1.7 else '6' if d < 3.4 else '5')
    return im


def splash(big, i):
    """A crown of black water: a thin wall that leans outwards, its rim in round lobes, and from each of them a drop comes off. Then all of it falls back, and a ring runs out."""
    w, h, cx, cy = ((56, 48, 28, 36), (112, 96, 56, 70))[big]
    im = Image.new('RGBA', (w, h))
    s, n = (1, 1.75)[big], (7, 11)[big]
    r = (7, 9.5, 11.5, 13, 16, 19.5)[i] * s                                 # its foot,
    tall = (6, 12.5, 14, 6, 0, 0)[i] * s                                    # its wall,
    lean = (1, 3, 5.2, 5.6, 0, 0)[i] * s                                    # and how far it leans out

    def lobe(a):
        """How high the rim is there: 0 to 1, round at the top."""
        q = a * n / TAU
        k = int(math.floor(q)) % n
        return (.62 + .38 * mess(k, big, 5)) * abs(math.sin(math.pi * (q % 1))) ** .62

    def at(a, up):
        """A place on the wall: up: 0 at its foot, 1 at its rim."""
        out_ = r + lean * up ** 1.4
        return cx + out_ * math.cos(a), cy + out_ * .5 * math.sin(a) - tall * (.36 + .64 * lobe(a)) * up

    if tall:
        for y in range(h):                                                  # black water stands in it
            for x in range(w):
                d = math.hypot(x + .5 - cx, 2 * (y + .5 - cy))
                if d < r:
                    put(im, x, y, '7' if i == 3 and r - 7 < d < r - 4 and math.sin(3 * math.atan2(y - cy, x - cx)) > .2 else '6' if d > r * .62 else '5')
        steps = int(9 * r)
        for side in (-1, 1):                                                # its far half, seen from within, and then the near one
            for q in range(steps):
                a = TAU * q / steps
                if (math.sin(a) < 0) != (side < 0):
                    continue
                high = tall * (.36 + .64 * lobe(a))
                m = max(2, int(2 * high))
                for j in range(m + 1):
                    up = j / m
                    x, y = at(a, up)
                    left = high * (1 - up)                                  # px below the rim
                    streak = mess(int(a * n * 2.2), 3) > .62
                    if side < 0:
                        ch = '8' if left < 1 else '6' if left < 4 * s and not streak else '5'
                    else:
                        lit = math.cos(a) < -.15
                        ch = '9' if left < 1 else '8' if left < (3.2 if lit else 1.8) * s ** .6 else '7' if lit or streak and up > .3 else '6'
                        if up < .08:
                            ch = '8'
                    put(im, int(x), int(y), ch)
    else:                                                                   # it has fallen back
        for y in range(h):
            for x in range(w):
                a = math.atan2(2 * (y + .5 - cy), x + .5 - cx)
                d = math.hypot(x + .5 - cx, 2 * (y + .5 - cy))
                rim = r * (1 + .05 * math.sin(3 * a + big) + .03 * math.sin(7 * a))
                broad = ((3.4, 2.2), (5.4, 3))[big][i - 4]
                if rim - broad < d < rim and (i == 4 or math.sin(5 * a + 1) > -.35):
                    put(im, x, y, '9' if d > rim - 1.3 and math.sin(a) > -.2 and i == 4 else '8' if d > rim - 2.2 else '7')
        if i == 4:                                                          # and one last drop jumps up out of its middle
            jet = int(9 * s)
            for j in range(jet):
                wide = 1 + int(2.6 * s * (1 - j / jet) ** 2.2)
                for x in range(-wide, wide):
                    put(im, cx + x, cy - j, '9' if x == -wide else '8' if x < 0 else '7')
            ball(im, cx, cy - jet - 2 * s, 1.5 * s ** .7)
    if 0 < i < 6:                                                           # a drop from each lobe
        for k in range(n):
            a = TAU * (k + .5) / n
            up = (.62 + .38 * mess(k, big, 5))
            far = (0, 11.6, 16.8, 21, 24, 26)[i] * s * (.94 + .12 * mess(k, 8))
            high = (0, 13.5, 19.5, 20, 13, 1)[i] * s * up ** 1.2
            if i == 5 and k % 2:
                continue
            ball(im, cx + far * math.cos(a), cy + far * .5 * math.sin(a) - high, (0, 1.2, 1.5, 1.4, 1.1, .7)[i] * s ** .6 * (.8 + .5 * mess(k, 2)))
    return im


def ball(im, x, y, r):
    """A drop: pale where the light comes from."""
    for py in range(int(y - r) - 1, int(y + r) + 2):
        for px in range(int(x - r) - 1, int(x + r) + 2):
            dx, dy = px + .5 - x, py + .5 - y
            if dx * dx + dy * dy <= r * r + .3:
                put(im, px, py, '9' if dx + dy < 0 else '8' if dx + dy < r else '7')


def crash(i):
    return splash(1, i)


# ---- the banner, all round
def swirl(row, i):
    im = Image.new('RGBA', (176, 108))
    way = row * 45
    lead, long = (14, 104, 200, 286, 330)[i], (46, 118, 130, 112, 70)[i]
    for y in range(108):
        for x in range(176):
            gx, gy = x + .5 - 88, 2 * (y + .5 - 62 + 12)
            r = math.hypot(gx, gy)
            a = (math.degrees(math.atan2(gy, gx)) - way) % 360
            behind = (lead - a) % 360
            if behind > long:
                continue
            u = behind / long
            lo, hi = 34 + 14 * u, 68 - 9 * u ** 2
            if i == 4:
                lo, hi = 46 + 8 * u, 64 - 8 * u
            if not lo < r < hi or u > .35 and mess(int(r / 3.4), row) < (u - .35) * 1.5:                    # it tears into streaks
                continue
            k = (r - lo) / (hi - lo)
            put(im, x, y, 'l' if k > .86 and u < .3 else 'k' if k > .84 else 'j' if k > .72 else '4' if k > .4 and u < .7 else '3')
    return im


# ---- small things
def spark(gold, i):
    """Iron on iron."""
    im = Image.new('RGBA', (28, 28))
    hot, warm, low = ('T', 'S', 'R') if gold else ('0', 'g', 'e')
    n = 9
    for q in range(n):
        a = TAU * (q + .35 * math.sin(q * 2.9)) / n
        r0, r1 = ((0, 6), (3, 11.5), (7, 13), (11, 13.4))[i]
        r1 *= .72 + .28 * abs(math.sin(q * 1.9))
        r = r0
        while r <= r1:
            put(im, 13.5 + r * math.cos(a), 13.5 + r * math.sin(a), hot if r < r1 - 3 else warm if i < 3 else low)
            r += .5
    if i < 2:
        for y in range(28):
            for x in range(28):
                if math.hypot(x - 13.5, y - 13.5) < (4.4, 2.6)[i]:
                    put(im, x, y, hot)
    return im


BITS = [[['de', 'cd'], ['.d', 'dc'], ['ed', 'c.'], ['d.', 'cd']], [['.ij', 'ijk', 'fe.'], ['jk.', 'ije', '.if'], ['ef.', 'kji', '.ji'], ['.fi', 'eji', '.kj']], [['pq', 'np'], ['.q', 'qp'], ['qp', 'n.'], ['p.', 'qn']],
        [['.S.', 'STR', '.R.'], ['S.S', '.T.', 'R.R'], ['.S.', 'STR', '.R.'], ['S.S', '.T.', 'R.R']]]


def shard(k, i):
    im = Image.new('RGBA', (14, 14))
    lines = BITS[k][i] if i < 4 else [['dc'], ['jie'], ['qp'], ['S']][k] if i == 4 else [['c'], ['i'], ['n'], ['R']][k]
    rows(im, lines, 7 - len(lines[0]) // 2, 7 - len(lines) // 2)
    return im


def glint(i):
    im = Image.new('RGBA', (16, 16))
    rows(im, GLINTS[i], 6, 6, {'9': 'T', '8': 'S'})
    if i == 2:
        for x, y in ((8, 4), (8, 12), (4, 8), (12, 8)):
            put(im, x, y, 'S')
    return im


# ---- what one hears
WORD = 'WEI?.CLANG'
STROKES = {**THIN, **FAT, **HEARD, '?': [[(1.6, 9.4), (2.4, 11.6), (5, 12.6), (7.8, 11.4), (8.2, 9), (6.4, 7), (5, 5.8), (5, 4.4)], [(5, 1.2), (5.2, 1.2)]], '.': [[(4.8, 1.2), (5.2, 1.2)]]}


def word(tone, ch, i):
    """Fat strokes: the crowd's of iron, the captain's of bronze, and what rings is white. The second drawing is squashed: it lands."""
    cv = room(22, 26, 11, 20)
    p = Part(cv, 'letter', edge='o')
    low, mid, high = (('D', 'E', 'F'), ('p', 'q', 'r'), ('d', 'f', '0'))[tone]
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


ROWS = {'street': [[(street, i) for i in range(6)]],
        'dawn': [[(dawn,)]],
        'window': [[(window, k, i) for i in range(5)] for k in range(6)],
        'pool': [[(pool, k, i) for i in range(3)] for k in range(6)],
        'soldier': [[(soldier, k, r, i) for i in range(27)] for k in range(2) for r in range(16)],
        'puddle': [[(puddle, i) for i in range(10)]],
        'splash': [[(splash, 0, i) for i in range(6)]],
        'crash': [[(crash, i) for i in range(6)]],
        'swirl': [[(swirl, r, i) for i in range(5)] for r in range(8)],
        'spark': [[(spark, g, i) for i in range(4)] for g in range(2)],
        'shard': [[(shard, k, i) for i in range(6)] for k in range(4)],
        'glint': [[(glint, i) for i in range(5)]],
        'word': [[(word, tone, ch, i) for ch in WORD for i in range(2)] for tone in range(3)]}


def _one(job):
    try:
        return job[0](*job[1:])
    except SystemExit as e:
        return f'{job[0].__name__}{job[1:]}: {e}'


def build(names=None):
    jobs = [(name, j, i, job) for name in names or ROWS for j, row in enumerate(ROWS[name]) for i, job in enumerate(row)]
    jobs.sort(key=lambda q: q[0] not in ('street',))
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
        where = out('sprites', 'enemies', f'vanguard-{name}.png')
        im.save(where, optimize=True)
        print('wrote', where, im.size, os.path.getsize(where) // 1024, 'KB')


if __name__ == '__main__':
    build(sys.argv[1:])
