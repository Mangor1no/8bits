"""What the fight with Shadow Lio is played with, for the game (game/scripts/actors/shadow_lio.gd, bargain.gd) and the preview page (page/js/combat-bargain.js). From art/src:

    python3 -m handdrawn.shadowlio.things [sheet ...]      writes art/sprites/enemies/shadow-lio-<sheet>.png

    plaza     240 x 304, two of them: the place where six armies hold a ring of light; the lamps of those who stand behind it flicker (place.py)
    dome      240 x 100, five of them: its upper end, as the dome opens; and there he sits
    bird      72 x 80, its shadow at (36, 72): 2 the Book shuts, 4 it flutters off like a bird
    button    232 x 218, three rows: ACCEPT THE BOOK, whole; and each time that somebody has done so, a little smaller
    tile      44 x 32: 1 NO, 2 it is pressed, 3 it has cracked
    paint     232 x 218: a name in red paint: 5 of its L, 4 of its i, upside down, 6 of its o
    crackle   120 x 92, its middle at (60, 46): 3 a crack in the button spreads
    chunk     16 x 16: 3 bits of the button, each at 4 turns
    number    116 x 40, its middle at (58, 18), five rows: 9%, 99%, 999%, 9,999%, 0%
    blade     48 x 146, its grip at (24, 138), four rows: the sword of ink as it grows, 2 of each
    flame     24 x 36, its foot at (12, 32), two rows, big and small: 4 the fire of his lantern
    whirl     168 x 112, its middle at (84, 56): 5 he swings it once round himself
    stream    24 x 84, its foot at (12, 78): 4 the ink runs out of the Book
    blot      28 x 16, its middle at (14, 8): 4 spots of ink
    crack     13 x 13, its middle at (6, 6), a row for each of the six lights: 1 it breaks open, 2 it glows
    flake     9 x 9: 2 bits of dried ink, each at 4 turns
    name      52 x 26: 4 a name in red paint writes itself
    vision    140 x 100: what he would have had
"""
import math
import os
import random
import sys
from concurrent.futures import ProcessPoolExecutor

from PIL import Image

from builders.common import out
from handdrawn.blackknight.things import LETTERS
from handdrawn.hollow.road import BAYER, noise
from handdrawn.hollow.things import disc, faces, outlined, paint

from . import place
from .drawing import CRACKS, LIGHTS
from .palette import PAL

TAU = math.tau
FLAT = .62                                          # the ground lies so flat (Lesson.FLAT)
GOLD = {'o': (34, 18, 38), 'a': (92, 50, 44), 'b': (146, 88, 48), 'c': (200, 136, 58), 'd': (240, 188, 88), 'e': (255, 228, 148), 'f': (255, 250, 222)}
VIOLET = {'1': (24, 14, 44), '2': (40, 24, 72), '3': (58, 36, 102), '4': (80, 50, 138), '5': (108, 72, 180), '6': (146, 104, 224), '7': (194, 160, 250), '8': (236, 220, 255)}
RED = {'r': (66, 8, 26), 's': (132, 18, 38), 't': (190, 34, 44), 'u': (226, 66, 58), 'v': (248, 120, 92)}
FIRE = PAL['p'], PAL['q'], PAL['r'], PAL['s'], PAL['t']


def smooth(t):
    t = max(0, min(1, t))
    return t * t * (3 - 2 * t)


# ---- one hand has cut these letters too, thick where the pen goes down and thin where it goes across: (how wide it is, against its height), and its strokes: a stem, a thin line, a thick slope, a bow
GLYPHS = {
    'A': (.80, [('thin', .06, 0, .40, 1), ('thick', .40, 1, .74, 0), ('thin', .18, .34, .60, .34), ('foot', .06, 0), ('foot', .74, 0)]),
    'C': (.74, [('bow', .42, .5, .36, .5, 48, 312), ('tick', .68, .70, .96), ('tick', .68, .06, .26)]),
    'E': (.66, [('stem', .14, 0, 1), ('thin', .14, 1, .60, 1), ('thin', .14, .52, .46, .52), ('thin', .14, 0, .62, 0), ('tick', .60, .76, 1), ('tick', .46, .42, .62), ('tick', .62, 0, .26)]),
    'P': (.68, [('stem', .14, 0, 1), ('bow', .32, .74, .30, .26, -90, 90), ('thin', .14, 1, .34, 1), ('thin', .14, .48, .34, .48)]),
    'T': (.74, [('stem', .37, 0, 1), ('thin', .02, 1, .72, 1), ('tick', .03, .76, 1), ('tick', .71, .76, 1)]),
    'H': (.80, [('stem', .14, 0, 1), ('stem', .66, 0, 1), ('thin', .14, .52, .66, .52)]),
    'B': (.70, [('stem', .14, 0, 1), ('bow', .32, .76, .26, .24, -90, 90), ('bow', .32, .27, .32, .27, -90, 90), ('thin', .14, 1, .34, 1), ('thin', .14, .53, .34, .53), ('thin', .14, 0, .34, 0)]),
    'O': (.82, [('bow', .41, .5, .37, .5, 0, 360)]),
    'K': (.78, [('stem', .14, 0, 1), ('thin', .16, .40, .66, 1), ('thick', .32, .58, .68, 0), ('foot', .66, 1), ('foot', .70, 0)]),
    '9': (.66, [('bow', .33, .66, .29, .34, 0, 360), ('hook', .60, .62, .22, 0)]),
    '0': (.68, [('bow', .34, .5, .30, .5, 0, 360)]),
    ',': (.28, [('dot', .13, .07), ('thin', .17, .04, .06, -.16)]),
    '%': (.98, [('oval', .20, .76, .17, .24), ('oval', .76, .24, .17, .24), ('thin', .22, 0, .76, 1)]),
    '+': (.62, [('thin', .30, .18, .30, .74), ('thin', .04, .46, .56, .46)]),
}


def glyph(ch, h, s):
    """The pixels of a letter h high with stems s wide: {(x, up)}, from its left foot."""
    wide, strokes = GLYPHS[ch]
    n, thin, got = math.ceil(wide * h) + 2, max(1.0, s * .34), set()

    def near_line(x, y, x0, y0, x1, y1):
        dx, dy = x1 - x0, y1 - y0
        t = max(0, min(1, ((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy or 1)))
        return math.hypot(x - x0 - t * dx, y - y0 - t * dy)
    for j in range(-math.ceil(.2 * h) - 1, math.ceil(h) + 1):
        for i in range(-3, n + 2):
            x, y = i + .5, j + .5
            for kind, *q in strokes:
                q = [v * h if kind != 'bow' or k < 4 else v for k, v in enumerate(q)]
                if kind == 'stem':
                    on = q[1] <= y <= q[2] and (abs(x - q[0]) <= s / 2 or min(y - q[1], q[2] - y) < max(1, h * .055) and abs(x - q[0]) <= s * .95)
                elif kind == 'thin':
                    flat = abs(q[1] - q[3]) < .1
                    lift = (thin / 2 if q[1] < h * .02 else -thin / 2 if q[1] > h * .98 else 0) if flat else 0
                    on = near_line(x, y, q[0], q[1] + lift, q[2], q[3] + lift) <= thin / 2 + .08 and 0 <= y + (h if ch == ',' else 0) and y <= h
                elif kind == 'thick':
                    on = 0 <= y <= h and near_line(x, y, *q) <= s / 2 * .92
                elif kind == 'foot':
                    on = (0 <= y < max(1, h * .055) if q[1] < h / 2 else h - max(1, h * .055) <= y <= h) and abs(x - q[0]) <= s * .8
                elif kind == 'tick':
                    on = q[1] <= y <= q[2] and abs(x - q[0]) <= max(.5, thin * .55)
                elif kind == 'dot':
                    on = math.hypot(x - q[0], y - q[1]) <= max(1, s * .52)
                elif kind == 'hook':                # the tail of a nine
                    t = (q[1] - y) / max(.1, q[1] - q[3])
                    at = q[0] - (q[0] - q[2]) * max(0, t) ** 1.9
                    on = 0 <= y <= q[1] and abs(x - at + s * .2) <= s * (.42 - .16 * max(0, t))
                else:
                    a, b = q[2], q[3]
                    u, v = (x - q[0]) / a, (y - q[1]) / b
                    ang = math.degrees(math.atan2(v, u)) % 360
                    lo, hi = (q[4], q[5]) if kind == 'bow' else (0, 360)
                    inside = hi - lo >= 360 or (ang - lo) % 360 <= hi - lo
                    w = max(thin, (s if kind == 'bow' else s * .66) * abs(math.cos(math.radians(ang))) ** .8)
                    d = math.hypot(u, v)
                    # how far in from the outer edge, along the way to the middle
                    on = inside and d <= 1 and (1 - d) * math.hypot(a * math.cos(math.radians(ang)), b * math.sin(math.radians(ang))) <= w
                if on:
                    got.add((i, j))
                    break
    return got, wide * h


def line(text, h, s, gap=None):
    """A word: its pixels, from its left foot, and how long it is."""
    got, x, gap = set(), 0.0, h * .10 if gap is None else gap
    for ch in text:
        if ch == ' ':
            x += h * .34
            continue
        g, w = glyph(ch, h, s)
        got |= {(i + round(x), j) for i, j in g}
        x += w + gap
    return got, round(x - gap)


def gilt(face, deep=2, tones='abcdef', low=None, top=None):
    """Letters of gold that stand out from what they lie on: lit from the left above, and under them their own thickness."""
    px, low, top = {}, min(y for _, y in face) if low is None else low, max(y for _, y in face) if top is None else top
    for x, y in face:
        for d in range(1, deep + 1):
            if (x, y - d) not in face:
                px[x, y - d] = tones[0] if d == deep else tones[1]
    for x, y in face:
        k = (y - low) / max(1, top - low)
        lit = (x - 1, y) not in face or (x, y + 1) not in face
        dim = (x + 1, y) not in face or (x, y - 1) not in face
        i = 3 + (k > .30) + (k > .78) - (.42 < k < .54)
        px[x, y] = tones[min(5, i + 1) if lit and not dim else max(2, i - 1) if dim and not lit else i]
    return px


def small(text):
    """The letters that people speak with, for the small print: {(x, down)} and how long it is."""
    got, x = set(), 0
    more = {'+': ('.....', '..#..', '..#..', '#####', '..#..', '..#..', '.....'), '9': ('.##.', '#..#', '#..#', '.###', '...#', '#..#', '.##.'), '%': ('#...#', '#..#.', '...#.', '..#..', '.#...', '.#..#', '#...#')}
    for ch in text:
        if ch == ' ':
            x += 4
            continue
        rows = more.get(ch) or LETTERS[ch]
        got |= {(x + i, j) for j, r in enumerate(rows) for i, c in enumerate(r) if c == '#'}
        x += max(len(r) for r in rows) + 1
    return got, x - 1


# ---- the offer
BUTTON = (232, 218)
SIZES = (232, 218), (200, 188), (168, 158)          # each time that somebody has pressed it
STAND = 34                                          # px: on so much of it, at its head, stands he who makes it


def button(row):
    """The most beautiful button there is. A frame of gold with stones of violet, and it glows from within."""
    w, h = SIZES[row]
    im = Image.new('RGBA', BUTTON)
    put = im.load()
    ox, oy = (BUTTON[0] - w) // 2, (BUTTON[1] - h) // 2
    fine, wide, deep = noise(77, 9), 11, 8
    cx, cy = w / 2, (h - deep) * .56

    def corner(x, y, r, inset=0):
        """How far inside the rounded edge a place is."""
        dx = min(x - inset, w - 1 - inset - x)
        dy = min(y - inset, h - 1 - inset - y)
        if dx < r and dy < r:
            return r - math.hypot(r - dx, r - dy)
        return min(dx, dy)
    for y in range(h):
        for x in range(w):
            d = corner(x + .0, y + .0, 13)
            if d < 0:
                continue
            b = (BAYER[y % 4][x % 4] + .5) / 16
            if d < 1:
                c = GOLD['o']
            elif y > h - deep - 1 and corner(x, y + deep, 13) < 1 + 0:                                      # its thickness, below
                c = GOLD['a'] if y < h - 3 else GOLD['o']
            else:
                e = min(d, corner(x, y + deep, 13)) if y > h / 2 else d
                if e < wide:                        # the frame: it rises to a ridge, and falls again
                    up = x + y < (w + h) / 2
                    lit = (x < w / 2) == up if abs(x - w / 2) > abs(y - h / 2) * w / h else y < h / 2
                    lit = x < e + 2 or y < e + 2 or (x < w / 2 and y < h / 2)
                    side = min(x, w - 1 - x) < min(y, h - 1 - deep - y)
                    near = x < w / 2 if side else y < h / 2
                    k = 4 if e < 2.2 else (4 if near else 1) if e < 4.6 else 5 if e < 5.8 and near else 3 if e < 6.8 else (1 if near else 3) if e < 9.4 else 0
                    if 4.6 <= e < 6.8 and fine(x * 1.3, y * 1.3) > .7:
                        k = min(5, k + 1)
                    c = GOLD['abcdef'[k]] if k else GOLD['o']
                else:                               # it glows from within; a net of thin lines lies over it
                    g = 1 - math.hypot((x - cx) / (w * .62), (y - cy) / (h * .60))
                    k = max(0, min(3.99, 3.3 * smooth(g + .12)))
                    k = int(k) + (k % 1 > b)
                    net = (x + y - ox) % 22 == 0 or (x - y + 400) % 22 == 0
                    knot = (x + y - ox) % 22 in (0, 1, 21) and (x - y + 400) % 22 in (0, 1, 21)
                    c = VIOLET['12345'[min(4, k + (1 if net else 0) + (1 if knot else 0))]]
                    if e < wide + 2:
                        c = VIOLET['1']
            put[ox + x, oy + y] = (*c, 255)

    def lay(px, at, pal):
        for (x, y), c in px.items():
            q = ox + round(at[0]) + x, oy + round(at[1]) - y
            if 0 <= q[0] < BUTTON[0] and 0 <= q[1] < BUTTON[1]:
                put[q] = (*(pal[c] if isinstance(c, str) else c), 255)
    k = w / 232
    for text, high, stem, foot in (('ACCEPT', 38 * k, 8.2 * k, 86 * k), ('THE BOOK', 21 * k, 5.0 * k, 118 * k), ('+9,999%', 27 * k, 6.2 * k, 160 * k)):
        face, long = line(text, round(high), stem)
        px = gilt(face, 2)
        outlined(px, 'o', True)
        lay(px, (cx - long / 2, foot), GOLD)
    y = round(127 * k)                              # a line with a stone in the middle
    for x in range(round(cx - 62 * k), round(cx + 62 * k)):
        t = abs(x - cx) / (62 * k)
        if abs(x + .5 - cx) > 7:
            put[ox + x, oy + y] = (*GOLD['d' if t < .6 else 'c' if t < .85 else 'b'], 255)
            put[ox + x, oy + y + 1] = (*GOLD['a'], 255)
    text = 'ATTACK. WIN INSTANTLY.'
    face, long = small(text)
    base = round(170 * k)
    for x, v in sorted(face):
        q = ox + round(cx - long / 2) + x, oy + base + v
        put[q[0], q[1] + 1] = (*VIOLET['1'], 255)
    for x, v in face:
        put[ox + round(cx - long / 2) + x, oy + base + v] = (*VIOLET['8' if v < 3 else '7'], 255)
    stones = [(round(cx), y + .5, 5.4)] + [(a, b, 8.4) for a in (9, w - 10) for b in (9, h - deep - 10)] + [(round(cx), 7, 7.4), (round(cx), h - deep - 8, 7.4), (7, (h - deep) // 2, 7.4), (w - 8, (h - deep) // 2, 7.4)]
    for sx, sy, r in stones:                        # cut like a brilliant, set in gold
        mx, my = ox + sx, oy + sy
        for y in range(math.floor(my - 10), math.ceil(my + 11)):
            for x in range(math.floor(mx - 10), math.ceil(mx + 11)):
                u, v = x - mx, y - my
                d = abs(u) + abs(v)
                if d > r + 1.6 or not (0 <= x < BUTTON[0] and 0 <= y < BUTTON[1]):
                    continue
                c = GOLD['o'] if d > r + .6 else GOLD['f' if u + v < -2 else 'e' if u + v < 0 else 'b'] if d > r - 1.2 else VIOLET['8' if u < 0 and v < 0 and d < r - 3 else '7' if u + v < -1 else '6' if u < 0 or v < 0 else '4' if d > r - 3.2 else '5']
                put[x, y] = (*c, 255)
    return im


def tile(i):
    """The other one: small and plain."""
    w, h, sunk = 44, 30, 2 if i == 1 else 0
    im = Image.new('RGBA', (44, 32))
    put = im.load()
    grey = ((30, 27, 40), (66, 62, 80), (104, 100, 118), (134, 130, 146), (168, 164, 178), (206, 203, 212))
    rough = noise(12, 3)
    for y in range(h):
        for x in range(w):
            dx, dy = min(x, w - 1 - x), min(y, h - 1 - y)
            if dx + dy < 2:
                continue
            if dx < 1 or dy < 1:
                c = 0
            elif y > h - 5 + sunk:
                c = 1
            elif y == 1 and not sunk or x == 1:
                c = 5 if not sunk else 1
            elif x == w - 2 or y == h - 5 + sunk:
                c = 2
            else:
                c = (3 if sunk else 4) - (rough(x, y) < .24)
            put[x, y + 1] = (*grey[c], 255)
    glow = i >= 1
    for ch, at in (('N', 14.5), ('O', 29.5)):
        for x, y in faces(ch, 5.0, 7.0, 3.0):
            q = round(at) + x, 14 + sunk - y
            put[q] = (*((255, 214, 120) if glow and y > 0 else (246, 170, 74) if glow else (40, 36, 52)), 255)
    if i == 2:
        for a, b in ((2, 9), (5, 11), (8, 10), (11, 13), (13, 17), (16, 19), (19, 18), (22, 21), (25, 25), (27, 28), (13, 12), (15, 9), (16, 5), (18, 2), (22, 16), (26, 14), (30, 15), (34, 12), (38, 13), (42, 10)):
            for u in range(3):
                q = a + u, b + (u > 1)
                if 0 <= q[0] < 44 and 0 <= q[1] < 32 and put[q][3]:
                    put[q] = (*(grey[0] if u else (255, 236, 170)), 255)
    return im


# ---- a name, in red paint: the middle of each stroke, on the button; the brush is as broad as a man is wide
BRUSH = 17.0
STROKES = [[[(46, 44), (46, 176), (98, 176)]], [[(124, 64), (124, 126)], [(124, 172), (124, 173)]], [[(184 + 24 * math.sin(TAU * k / 28), 118 - 36 * math.cos(TAU * k / 28)) for k in range(29)]]]
STAGES = 5, 4, 6


def along(lines, x, y):
    """(how far from the nearest stroke, how far along all of them, on which side)"""
    whole = sum(math.dist(p, q) for ln in lines for p, q in zip(ln, ln[1:]))
    best, gone = (1e9, 0, 0), 0
    for ln in lines:
        for p, q in zip(ln, ln[1:]):
            dx, dy = q[0] - p[0], q[1] - p[1]
            long = math.hypot(dx, dy)
            t = max(0, min(1, ((x - p[0]) * dx + (y - p[1]) * dy) / long ** 2))
            d = math.hypot(x - p[0] - t * dx, y - p[1] - t * dy)
            if d < best[0]:
                best = d, (gone + t * long) / whole, ((x - p[0]) * dy - (y - p[1]) * dx) / long
            gone += long
    return best


def stroke(which, stage):
    """A stroke of the name, as far as the brush has got."""
    im = Image.new('RGBA', BUTTON)
    put = im.load()
    rag, hair = noise(5 + which, 5), noise(15 + which, 2.2)
    got = {}
    for y in range(BUTTON[1]):
        for x in range(BUTTON[0]):
            d, t, side = along(STROKES[which], x + .5, y + .5)
            edge = BRUSH + 1.6 * (rag(x, y) - .5) * 2 - (0 if t < .94 else 0)
            far = (stage + 1) / STAGES[which] * 1.06 + .05 * (hair(side * 1.4 + 60, 3) - .5)
            if d <= edge and t <= far:
                got[x, y] = d, side, t, far
    for (x, y), (d, side, t, far) in got.items():
        streak = hair(side * 1.7 + 80, t * 26)
        c = 't'
        if any((x + i, y + j) not in got for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            c = 'r'
        elif d > BRUSH - 3.4:
            c = 's' if side > 0 or streak < .5 else 't'
        elif streak > .66:
            c = 'u'
        elif streak < .24:
            c = 's'
        if c == 'u' and far - t < .10 or c == 'u' and hair(side * 1.7 + 80, t * 9) > .82:
            c = 'v'
        put[x, y] = (*RED[c], 255)
    if stage == STAGES[which] - 1:                  # and it runs
        for x, y, long in ((38, 190, 17), (58, 191, 9), (90, 191, 14), (120, 141, 11), (128, 141, 6), (131, 188, 9), (176, 169, 13), (192, 170, 8))[slice(*((0, 3), (3, 6), (6, 8))[which])]:
            for v in range(-4, long):
                for u in (0, 1, 2) if v > long - 5 else (0, 1):
                    q = x + u - (v > long - 5), y + v
                    if 0 <= q[1] < BUTTON[1]:
                        put[q] = (*RED['s' if u == 0 or v == long - 1 else 't'], 255)
    return im


def crackle(i):
    """A crack in it spreads: dark, and there is light along it."""
    im = Image.new('RGBA', (120, 92))
    put = im.load()
    rnd = random.Random(26)
    dark, pale = (12, 6, 22), (255, 232, 160)
    lines = []
    for a in range(9):
        ang, x, y = TAU * a / 9 + rnd.uniform(-.2, .2), 60.0, 46.0
        way = []
        for _ in range(12):
            ang += rnd.uniform(-.5, .5) * .9
            x, y = x + 5.2 * math.cos(ang), y + 4.0 * math.sin(ang)
            way.append((x, y))
            if rnd.random() < .22 and len(way) > 2:
                b, u, v = ang + rnd.choice((-1, 1)) * .9, x, y
                fork = [(u, v)]
                for _ in range(rnd.randrange(2, 5)):
                    u, v = u + 4.6 * math.cos(b), v + 3.6 * math.sin(b)
                    fork.append((u, v))
                lines.append((len(way), fork))
        lines.append((0, [(60, 46), *way]))
    reach = (5, 9, 13)[i]
    got = set()
    for at, way in lines:
        for n, (p, q) in enumerate(zip(way, way[1:])):
            if at + n >= reach:
                break
            for k in range(9):
                t = k / 8
                x, y = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t
                got.add((int(x), int(y)))
                if at + n < reach - 5:
                    got.add((int(x) + 1, int(y)))
    for x, y in got:
        for u, v in ((-1, -1), (-1, 0)):
            if (x + u, y + v) not in got and 0 <= x + u < 120 and 0 <= y + v < 92:
                put[x + u, y + v] = (*pale, 255)
    for x, y in got:
        if 0 <= x < 120 and 0 <= y < 92:
            put[x, y] = (*dark, 255)
    return im


def chunk(i):
    kind, a = i // 4, TAU * (i % 4) / 16 + i // 4
    shape = [((-5, -3), (2, -6), (6, 1), (-1, 5)), ((-6, -2), (1, -5), (5, 3)), ((-4, -5), (4, -4), (5, 4), (-3, 5))][kind]
    pts = [(x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)) for x, y in shape]
    face = {(x, y) for x in range(-8, 8) for y in range(-8, 8) if all((q[0] - p[0]) * (y + .5 - p[1]) - (q[1] - p[1]) * (x + .5 - p[0]) >= 0 for p, q in zip(pts, pts[1:] + pts[:1]))}
    px = {}
    for x, y in face:
        lit, dim = (x - 1, y) not in face or (x, y + 1) not in face, (x + 1, y) not in face or (x, y - 1) not in face
        px[x, y] = (GOLD['e'] if lit else GOLD['b'] if dim else GOLD['c' if y < 0 else 'd']) if kind != 1 else (VIOLET['7'] if lit else VIOLET['3'] if dim else VIOLET['4' if y < 0 else '5'])
    return paint((16, 16), outlined(px, GOLD['o']), (8, 8))


# ---- all alone
NUMBERS = ('9%', 12), ('99%', 15), ('999%', 19), ('9,999%', 24), ('0%', 13)


def number(row):
    text, h = NUMBERS[row]
    face, long = line(text, h, h * .23)
    tones = {'a': (30, 14, 58), 'b': (66, 34, 122), 'c': (122, 78, 204), 'd': (176, 132, 250), 'e': (224, 200, 255), 'f': (255, 255, 255)} if row < 4 else {'a': (26, 24, 34), 'b': (52, 50, 64), 'c': (92, 90, 106), 'd': (130, 128, 144), 'e': (170, 168, 182), 'f': (204, 202, 214)}
    px = {q: tones[c] for q, c in gilt(face, 1 + (h > 14)).items()}
    outlined(px, PAL['o'], True)
    return paint((116, 40), {(x - round(long / 2), y - h // 2): c for (x, y), c in px.items()}, (58, 18))


TALL = 62, 84, 106, 126                             # px: so tall it stands over his hand
WIDE = 7.0, 9.5, 12.5, 16.0                         # and so far it goes to either side


def edge_of(t, wide):
    """Half as wide as it is, so far from its grip to its point: it is drawn in above the guard, broad in the last third, and runs out into the point of a nib."""
    return wide * (.50 - .12 * math.sin(math.pi * min(1, t / .34)) + .5 * smooth((t - .16) / .44)) * (1 if t < .66 else max(0, 1 - ((t - .66) / .34) ** 1.7))


def blade(row, i):
    """His sword, and what the ink makes of it."""
    tall, wide, px = TALL[row], WIDE[row], {}
    rag = noise(40 + 7 * i, 5)
    for y in range(8, tall + 8):
        t = (y - 8) / tall
        half = edge_of(t, wide) + .9 * (rag(3, y) - .5) * (t > .1)
        for x in range(-22, 23):
            u = x + .5
            if abs(u) < half:
                k = u / half
                c = 'y' if u < -half + 1.3 else 'x' if u < -half + 2.4 else 'v' if u > half - 1.2 else '2'
                if -.42 < k < -.24 and t < .80:     # its light
                    c = 'E' if (y + 3 * i) % 17 < 11 else 'V'
                elif abs(k) < .09 and .1 < t < .62:                                                       # the slit of a nib,
                    c = 'o'
                elif c == '2' and rag(x * 1.5 + 40, y * .8 - 5 * i) > .66:
                    c = '3'
                px[x, y] = c
    for x in range(-2, 2):                          # and its breathing hole
        for y in range(round(.62 * tall) + 6, round(.62 * tall) + 10):
            if row and (x, y) in px and abs(x + .5) + abs(y + .5 - round(.62 * tall) - 8) < 2.6:
                px[x, y] = 'o'
    outlined(px)
    for n in range(3 + row):                        # drops come off it, upwards
        a = random.Random(90 + n + 10 * row).random()
        y = 20 + (a * 97 + 9 * i + 31 * n) % (tall - 10)
        x = (1 if n % 2 else -1) * (edge_of((y - 8) / tall, wide) + 3 + (i + n) % 2)
        for u, v, c in ((0, 0, 'N'), (0, 1, 'N'), (0, 2, 'P')):
            px.setdefault((round(x) + u, round(y) + v), c)
    return paint((48, 146), {(x, y): PAL[c] for (x, y), c in px.items()}, (24, 138))


def flame(row, i):
    """The fire of his lantern, on the ground."""
    high, broad = ((28, 8.4), (17, 5.6))[row]
    px = {}
    for x in range(-11, 11):
        for y in range(-2, high):
            t = max(0, y) / high
            mid = 2.4 * math.sin(TAU * (t * .9 - i / 4)) * t * (1 if row == 0 else .7)
            half = broad * (1 - t) ** .72 * (1 + .15 * math.sin(TAU * (t * 2.1 - i / 4)))
            side = -1 if i % 2 else 1
            lick = .46 * broad * (1 - abs(t - .40) / .28) if .14 < t < .68 else 0
            d = abs(x + .5 - mid) / max(.1, half) if t < 1 else 9
            e = abs(x + .5 - mid - side * broad * .82) / max(.1, lick) if lick > .3 else 9
            k = min(d, e + .25)
            if k < 1 and (y >= 0 or abs(x + .5) < broad - 2):
                heat = k + .75 * t
                px[x, y] = FIRE[4] if heat < .26 else FIRE[3] if heat < .5 else FIRE[2] if heat < .78 else FIRE[1]
    return paint((24, 36), outlined(px, FIRE[0]), (12, 32))


def whirl(i):
    """Once round himself he swings it, and the fire comes after: a ring from 26 to 74 px, and in its middle, at his feet, there is none."""
    im = Image.new('RGBA', (168, 112))
    put = im.load()
    rag, tongue = noise(61, 6), noise(62, 3.4)
    head = (-60, 90, 235, 330, 330)[i]              # degrees: so far it has got
    for y in range(112):
        for x in range(168):
            u, v = x + .5 - 84, (y + .5 - 56) / FLAT
            r, a = math.hypot(u, v), math.degrees(math.atan2(v, u))
            behind = (head - a) % 360
            span = (150, 260, 345, 360, 360)[i]
            if behind > span:
                continue
            old = behind / 360 + (0, 0, .1, .42, .72)[i]
            q = r + 7 * (rag(a * .9 + 200, r * .5 - 9 * i) - .5) - 6 * old
            inner, outer = 27 + 10 * old * (i > 2), 74 - 3 * old
            if not inner < q < outer or r > 74:
                continue
            m = (q - inner) / (outer - inner)
            body = math.sin(math.pi * min(1, m * 1.02)) ** .6
            heat = body * (1.06 - .72 * old) + .34 * (tongue(a * 1.1 + 300 - 12 * i, r * .34) - .5)
            b = (BAYER[y % 4][x % 4] + .5) / 16
            if heat < .18 + .20 * b or i == 4 and tongue(a * .8, r * .3) < .56:
                continue
            put[x, y] = (*(FIRE[4] if heat > .94 else FIRE[3] if heat > .76 else FIRE[2] if heat > .54 else FIRE[1] if heat > .32 else FIRE[0]), 255)
    return im


def stream(i):
    """It runs out of the pages, down to the floor."""
    px, rag = {}, noise(33, 6)
    for y in range(0, 78):
        t = y / 78
        half = 2.2 + 3.4 * (1 - t) ** 2.4 + 1.8 * (rag(1, y + 8 * i) - .5) * 2 * (1 - t * .5)
        mid = 1.6 * math.sin(TAU * (t * 1.3 + i / 4))
        for x in range(-12, 12):
            if abs(x + .5 - mid) < half:
                px[x, y] = 'P' if x + .5 - mid < -half + 1.1 else '3' if (y + 5 * i) % 13 < 5 and abs(x - round(mid) - 1) < 1 else 'N'
    for n in range(7):                              # where it lands
        a = TAU * n / 7 + i
        x, y = 8.5 * math.cos(a), -1 + 3.0 * math.sin(a) + 2 * ((i + n) % 3)
        for u in (0, 1):
            px[round(x) + u, max(-4, round(y))] = 'N' if u else 'P'
    return paint((24, 84), {q: PAL[c] for q, c in outlined(px).items() if -5 <= q[1] and -12 <= q[0] < 12}, (12, 78))


def blot(i):
    px, rnd = {}, random.Random(70 + i)
    lobes = [(0, 0, 5.6 + i % 2)] + [(rnd.uniform(4, 9) * math.cos(a), rnd.uniform(4, 9) * math.sin(a), rnd.uniform(1.4, 3)) for a in (TAU * k / 6 + rnd.uniform(-.4, .4) for k in range(6))]
    for x in range(-14, 14):
        for y in range(-8, 8):
            u, v = x + .5, (y + .5) / FLAT
            d = min(math.hypot(u - a, v - b) - r for a, b, r in lobes)
            if d < 0:
                px[x, y] = 'N' if d < -1.4 or v < 0 else 'P' if u < 0 else '4'
    return paint((28, 16), {q: PAL[c] for q, c in px.items()}, (14, 8))


def crack(row, i):
    """In what he is made of, and behind it is the light of that one who has struck him."""
    light = PAL[LIGHTS[row]]
    px, cells = {}, [(x, -y) for x, y in CRACKS[row]]
    if i == 0:
        for x, y in cells:
            for u in (-1, 0, 1):
                for v in (-1, 0, 1):
                    px.setdefault((x + u, y + v), light)
        for x, y in cells:
            px[x, y] = (255, 255, 255)
        for x, y in ((-5, 3), (5, 2), (-4, -4), (4, -5), (0, 6)):
            px[x, y] = light
    else:
        dim = tuple(round(v * .62 + w * .1) for v, w in zip(light, PAL['o']))
        for n, (x, y) in enumerate(cells):
            px[x, y] = light if i == 1 or n % 3 else dim
        for x, y in cells:
            for u, v in ((1, 0), (0, -1)):
                px.setdefault((x + u, y + v), PAL['o'])
    return paint((13, 13), {q: c for q, c in px.items() if abs(q[0]) <= 6 and abs(q[1]) <= 6}, (6, 6))


def flake(i):
    kind, a = i // 4, TAU * (i % 4) / 16 + i // 4
    shape = [((-3, -1.4), (0, -3.2), (3.4, .4), (-.4, 3))][0] if kind == 0 else ((-2.4, -2), (2.6, -1.2), (.2, 2.8))
    pts = [(x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)) for x, y in shape]
    face = {(x, y) for x in range(-4, 5) for y in range(-4, 5) if all((q[0] - p[0]) * (y + .5 - p[1]) - (q[1] - p[1]) * (x + .5 - p[0]) >= 0 for p, q in zip(pts, pts[1:] + pts[:1]))}
    px = {(x, y): 'P' if (x - 1, y) not in face and (x, y + 1) not in face else '3' if (x, y + 1) not in face else 'N' for x, y in face}
    return paint((9, 9), {q: PAL[c] for q, c in px.items()}, (4, 4))


def name(i):
    """L, i, o; and as on that banner the second of them is upside down."""
    strokes = [[(6, 3), (6, 20)], [(6, 20), (15, 19)], [(24, 4), (24, 11)], [(24, 20), (24, 20.5)], [(39 + 6.5 * math.sin(TAU * k / 16), 12 - 8 * math.cos(TAU * k / 16)) for k in range(17)]]
    shown = strokes[:(2, 3, 4, 5)[i]]
    im, rag = Image.new('RGBA', (52, 26)), noise(9, 3)
    put, got = im.load(), {}
    for y in range(26):
        for x in range(52):
            d = min(along([ln], x + .5, y + .5)[0] for ln in shown)
            if d < 2.5 + 1.1 * (rag(x, y) - .4):
                got[x, y] = d
    for n, (x, long) in enumerate(((5, 4), (13, 2), (37, 4), (44, 2))[:(2, 2, 2, 4)[i]]):
        for v in range(long):
            y = max(b for a, b in got if a == x) + 1
            if y < 26:
                got[x, y] = 2
    for x, y in got:
        for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + u, y + v) not in got and 0 <= x + u < 52 and 0 <= y + v < 26:
                put[x + u, y + v] = (*RED['r'], 255)
    for (x, y), d in got.items():
        put[x, y] = (*RED['v' if d < .9 and (x + y) % 5 < 2 else 's' if (x + 1, y) not in got or (x, y + 1) not in got else 'u' if (x - 1, y) not in got or (x, y - 1) not in got else 't'], 255)
    return im


# ---- the Book goes
def bird(i):
    """It shuts, with a clap; and then it flies off as a bird does that has been frightened, its covers for wings."""
    from handdrawn.despair import freed as b
    from lib.pen import Canvas, Part, compose, flat
    cv = Canvas(b.W, b.H, b.CX, b.GY)
    left, right, bob = ((120, 60, 2), (96, 84, 0), (150, 30, 5), (186, -6, 1), (212, -32, -4), (180, 0, 0))[i]       # degrees: so far its covers stand
    mid, parts = (0, b.HOVER + bob), []
    ground = Part(cv, 'shadow', edge=None, crease=False)
    r = 7 + 7 * abs(math.cos(math.radians(right)))
    ground.fill([(r * math.cos(TAU * k / 16), .3 * r * math.sin(TAU * k / 16)) for k in range(16)], '4')
    parts.append(ground)
    for side in (right, left):
        parts.append(b.cover(cv, 'back' if side == right else 'front', float(side), mid))
        base = b.half(1, float(side), 1.0)
        q = Part(cv, 'page')

        def at(u, v, up=0.0, base=base):
            x, z = base(u, v, up)
            return x + mid[0], z + mid[1] + .5
        if (side < 88) == (side == right) or True:
            q.fill(b.outline(at, 0, .93), 's' if side == left else 'r')
            q.tone(b.outline(at, .28, .66), 't' if side == left else 's')
            q.tone(b.outline(at, 0, .14), 'q')
        if i >= 2:
            parts.append(q)
    if i >= 2:                                      # a page is loose already
        q = Part(cv, 'page')
        base = b.half(1, 90.0 + (22, -14, 8, -24)[i - 2], 1.6)

        def loose(u, v, up=0.0):
            x, z = base(u, v, up)
            return x + mid[0], z + mid[1] + 1.5
        q.fill(b.outline(loose, 0, .9), 's')
        q.tone(b.outline(loose, .3, .7), 't')
        parts.append(q)
    im = Image.new('RGBA', (b.W, b.H))
    im.alpha_composite(flat(compose([q for q in parts if q.mask.getbbox()], b.DARK, least=((4, 'fedcba'), (3, 'tsrqp'))), b.PAL).convert('RGBA'))
    return im


# ---- what he would have had
BRONZE = (48, 28, 34), (84, 50, 42), (128, 80, 48), (172, 116, 60), (214, 160, 84), (246, 208, 128), (255, 240, 188)


def vision():
    """Wickhaven, saved, by day. A statue of him, new. Nobody stands before it. And in her window somebody lights a candle for one who doesn't come home."""
    w, h = 140, 100
    im = Image.new('RGBA', (w, h))
    put = im.load()
    soft, fine = noise(3, 9), noise(4, 3)
    for y in range(h):
        for x in range(w):
            b = (BAYER[y % 4][x % 4] + .5) / 16
            k = int(y / 60 * 4 + b)
            c = ((104, 172, 226), (128, 190, 232), (158, 208, 238), (192, 224, 240), (222, 236, 236))[min(4, k)]
            if y < 40 and soft(x * .8, y * 1.8) > .66:
                c = (246, 250, 252) if soft(x * .8, y * 1.8 + 1) > .7 else (218, 232, 242)
            if y >= 66:                             # a square, swept clean
                c = ((214, 190, 150), (200, 174, 134), (226, 204, 166))[(fine(x, y * 2) > .62) + 2 * (fine(x, y * 2) < .3)]
                if (y - 66) % 9 == 0 or (x + 7 * ((y - 66) // 9)) % 17 == 0:
                    c = (176, 148, 112)
            put[x, y] = (*c, 255)

    def box(x0, y0, x1, y1, c):
        for y in range(max(0, y0), min(h, y1)):
            for x in range(max(0, x0), min(w, x1)):
                put[x, y] = (*c, 255)
    for x0, wide, high, wall, roof in ((-6, 32, 26, (226, 210, 180), (150, 70, 62)), (28, 22, 20, (206, 186, 160), (92, 90, 122)), (54, 24, 24, (232, 218, 190), (164, 92, 62))):    # houses, far off
        top = 66 - high
        box(x0, top, x0 + wide, 66, wall)
        box(x0 + wide - 3, top, x0 + wide, 66, tuple(int(v * .82) for v in wall))
        for k in range(12):
            box(x0 - 2 + k, top - k, x0 + wide + 2 - k, top - k + 1, tuple(int(v * (1.15 if k > 9 else 1 - .04 * (k % 3))) for v in roof))
        for a in (6, wide - 11):
            box(x0 + a, top + 6, x0 + a + 5, top + 12, (74, 82, 116))
            box(x0 + a, top + 6, x0 + a + 5, top + 7, (120, 140, 172))
    for n in range(17):                             # bunting
        x, y = n * 6, round(24 + 7 * math.sin(math.pi * ((n * 6) % 51) / 51))
        c = ((214, 70, 66), (250, 206, 96), (86, 150, 206), (98, 176, 120))[n % 4]
        for v in range(4):
            box(x + v // 2, y + v, x + 4 - v // 2, y + v + 1, c)
        box(x, y - 1, x + 6, y, (92, 70, 74))
    box(24, 74, 66, 88, (150, 146, 160))            # the plinth
    box(24, 74, 66, 76, (202, 200, 208))
    box(62, 74, 66, 88, (112, 108, 126))
    box(20, 86, 70, 92, (170, 166, 178))
    box(20, 86, 70, 87, (214, 212, 220))
    box(20, 91, 70, 93, (112, 108, 126))
    box(18, 93, 74, 95, (168, 142, 110))
    box(34, 79, 56, 84, (214, 172, 92))
    for x in range(36, 54, 2):
        put[x, 81] = put[x, 82 - (x % 3 > 0)] = (120, 80, 48, 255)
    got = place.hero()                              # he himself, in bronze
    for (x, y), c in got.items():
        l = (.3 * c[0] + .59 * c[1] + .11 * c[2]) / 255
        put[45 + x, 73 - y] = (*BRONZE[min(6, int(1 + 6 * l ** .8)) if l > .13 else 0], 255)
    top = max(y for _, y in got)
    head = [x for x, y in got if y == top]
    px, py = 45 + sum(head) // len(head), 73 - top - 1
    for v, row in enumerate(('..gg....', '.gkgg...', 'yggvgg..', '..ggggg.', '..ggggGG', '...gGG..', '...r.r..')):                                                  # and a pigeon on his head
        for u, c in enumerate(row):
            if c != '.':
                put[px - 4 + u, py - 6 + v] = (*{'g': (150, 156, 176), 'G': (108, 114, 138), 'k': (30, 26, 40), 'v': (120, 168, 150), 'y': (238, 190, 92), 'r': (220, 108, 92)}[c], 255)
    box(92, 14, 140, 100, (196, 168, 136))          # a house close by, and its window
    box(92, 14, 94, 100, (232, 208, 174))
    for y in range(20, 100, 8):
        for x in range(94, 140):
            if fine(x, y) > .3:
                put[x, y] = (172, 144, 116, 255)
    for k in range(7):
        box(88, 8 + k, 140, 9 + k, ((120, 56, 54), (150, 70, 62), (166, 84, 70))[k // 3 if k < 6 else 0])
    box(99, 28, 133, 74, (74, 48, 46))
    box(101, 30, 131, 72, (44, 34, 58))
    for y in range(30, 72):                         # it is dark in there, but for one small light
        for x in range(101, 131):
            d = math.hypot(x + .5 - 108.5, (y + .5 - 57) * .9)
            b = (BAYER[y % 4][x % 4] + .5) / 16
            k = int(max(0, 4 - d / 5.4) + b)
            if k:
                put[x, y] = (*((44, 34, 58), (84, 52, 62), (140, 82, 62), (206, 132, 70), (246, 190, 104))[min(4, k)], 255)
    mae = place.mae()
    for (x, y), c in mae.items():
        q = 121 + x, 71 - y
        if 101 <= q[0] < 131 and 30 <= q[1] < 72:
            put[q] = (*c, 255)
    box(107, 61, 110, 71, (238, 226, 206))
    box(109, 61, 110, 71, (196, 180, 170))
    for x, y, c in ((108, 60, (90, 60, 50)), (108, 58, (255, 252, 224)), (108, 57, (255, 240, 170)), (108, 56, (255, 214, 110)), (107, 58, (255, 208, 104)), (109, 58, (255, 208, 104)), (108, 55, (250, 170, 74)), (107, 59, (255, 240, 170)), (109, 59, (255, 220, 130)), (108, 59, (255, 252, 224))):
        put[x, y] = (*c, 255)
    box(97, 72, 135, 76, (142, 96, 74))
    box(97, 72, 135, 73, (190, 138, 104))
    frame = Image.new('RGBA', (w, h))
    f = frame.load()
    for y in range(h):                              # as it is in the Book: a page round it, and it frays
        for x in range(w):
            d = min(x, y, w - 1 - x, h - 1 - y) + 1.6 * (fine(x, y) - .5)
            if d < .6:
                continue
            f[x, y] = (*PAL['o'], 255) if d < 1.8 else (*PAL['Y'], 255) if d < 4 else (*PAL['X'], 255) if d < 5 else put[x, y]
    return frame


# ---- the sheets: (rows, columns, how each is drawn)
SHEETS = {
    'plaza': (1, 2, lambda row, i: place.plaza(i)),
    'dome': (5, 1, lambda row, i: place.dome(row)),
    'bird': (1, 6, lambda row, i: bird(i)),
    'button': (3, 1, lambda row, i: button(row)),
    'tile': (1, 3, lambda row, i: tile(i)),
    'paint': (1, sum(STAGES), lambda row, i: stroke(*[(w, n) for w in range(3) for n in range(STAGES[w])][i])),
    'crackle': (1, 3, lambda row, i: crackle(i)),
    'chunk': (1, 12, lambda row, i: chunk(i)),
    'number': (5, 1, lambda row, i: number(row)),
    'blade': (4, 2, blade),
    'flame': (2, 4, flame),
    'whirl': (1, 5, lambda row, i: whirl(i)),
    'stream': (1, 4, lambda row, i: stream(i)),
    'blot': (1, 4, lambda row, i: blot(i)),
    'crack': (6, 3, crack),
    'flake': (1, 8, lambda row, i: flake(i)),
    'name': (1, 4, lambda row, i: name(i)),
    'vision': (1, 1, lambda row, i: vision()),
}


def drawn(job):
    what, row, i = job
    return SHEETS[what][2](row, i)


def build(names):
    jobs = [(what, r, i) for what in names for r in range(SHEETS[what][0]) for i in range(SHEETS[what][1])]
    with ProcessPoolExecutor(8) as at_once:
        made = dict(zip(jobs, at_once.map(drawn, jobs)))
    for what in names:
        rows_, cols, _ = SHEETS[what]
        w, h = made[what, 0, 0].size
        sheet = Image.new('RGBA', (cols * w, rows_ * h))
        for r in range(rows_):
            for i in range(cols):
                sheet.paste(made[what, r, i], (i * w, r * h))
        path = out('sprites', 'enemies', f'shadow-lio-{what}.png')
        sheet.save(path, optimize=True)
        print(os.path.basename(path), sheet.size, 'cell', (w, h), os.path.getsize(path) // 1024, 'KB')


if __name__ == '__main__':
    build(sys.argv[1:] or list(SHEETS))
