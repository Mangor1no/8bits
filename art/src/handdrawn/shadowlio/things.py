"""What the fight with Shadow Lio is played with, for the game (game/scripts/actors/shadow_lio.gd, bargain.gd) and the preview page (page/js/combat-bargain.js). From art/src:

    python3 -m handdrawn.shadowlio.things [sheet ...]      writes art/sprites/enemies/shadow-lio-<sheet>.png

    plaza     800 x 400, two of them: the place where six armies hold a ring of light; the lamps of those who stand behind it flicker (place.py)
    dome      320 x 140, five of them: its upper middle, from x -40 on, as the dome opens; and there he sits
    bird      72 x 80, its shadow at (36, 72): 2 the Book shuts, 4 it flutters off like a bird
    writes    72 x 80, its shadow at (36, 72), six rows: 6 for each of four strokes: the ink runs over the Book's pages, and it writes; 6 they are black, and the letters burn; 6 all of it runs off them (writing.py)
    lines     64 x 124, his feet at (32, 114), two rows for each stroke, behind him and before him: 16 what it writes goes round him; and for the last 2 more, as it is drawn together
    end       22 x 22, its foot at (11, 18), four rows: T, H, E, N and D, as they come, white, there, and gone
    blaze     40 x 68, its foot at (20, 60), three rows: black fire runs up, it stands, it sinks away; 6 drawings of each of four tongues
    twin      140 x 126, its feet at (70, 100), a row for each of the eight views: 2 there lies one of his shadows, 3 it gets up, 3 it is ready, it flies, it brakes
    whirl     288 x 184, its middle at (144, 92): 5 he swings it once round himself
    stream    24 x 84, its foot at (12, 78): 4 the ink runs out of the Book
    blot      28 x 16, its middle at (14, 8): 4 spots of ink
    crack     13 x 13, its middle at (6, 6), a row for each of the six lights: 1 it breaks open, 2 it glows
    flake     9 x 9: 2 bits of dried ink, each at 4 turns
    name      52 x 26: 4 a name in red paint writes itself
"""
import math
import os
import random
import sys
from concurrent.futures import ProcessPoolExecutor

from PIL import Image

from builders.common import out
from lib.pen import flat
from handdrawn.hollow.road import BAYER, noise
from handdrawn.hollow.things import outlined, paint

from . import place, writing
from .drawing import CRACKS, CX, GY, LIGHTS, layers
from .palette import PAL
from .poses import poses
from .project import EIGHT
from .views import DRAW

TAU = math.tau
FLAT = .62                                          # the ground lies so flat (Lesson.FLAT)
RED = {'r': (66, 8, 26), 's': (132, 18, 38), 't': (190, 34, 44), 'u': (226, 66, 58), 'v': (248, 120, 92)}
FIRE = PAL['p'], PAL['q'], PAL['r'], PAL['s'], PAL['t']


# ---- one hand has cut the letters of THE END, thick where the pen goes down and thin where it goes across: (how wide it is, against its height), and its strokes: a stem, a thin line, a thick slope, a bow
GLYPHS = {
    'E': (.66, [('stem', .14, 0, 1), ('thin', .14, 1, .60, 1), ('thin', .14, .52, .46, .52), ('thin', .14, 0, .62, 0), ('tick', .60, .76, 1), ('tick', .46, .42, .62), ('tick', .62, 0, .26)]),
    'T': (.74, [('stem', .37, 0, 1), ('thin', .02, 1, .72, 1), ('tick', .03, .76, 1), ('tick', .71, .76, 1)]),
    'H': (.80, [('stem', .14, 0, 1), ('stem', .66, 0, 1), ('thin', .14, .52, .66, .52)]),
    'N': (.84, [('stem', .14, 0, 1), ('stem', .70, 0, 1), ('thick', .16, 1, .68, 0)]),
    'D': (.80, [('stem', .14, 0, 1), ('bow', .34, .5, .42, .5, -90, 90), ('thin', .14, 1, .36, 1), ('thin', .14, 0, .36, 0)]),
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


# ---- his fire
TONGUES = [(9.6, 45, 6.0, 0, (1, .30, 5.2, 19)), (7.6, 33, -5.0, 2.1, (-1, .22, 4.4, 14)), (11.2, 54, 4.4, 4.0, (-1, .34, 5.8, 22)), (6.6, 26, 5.4, 5.2, None)]      # half as wide at its foot, how high, how far its tip leans, its beat; and a second tongue out of its side: which side, how far up, half as wide, how long
BLAZE = 40, 68, 20, 60                              # the cell, and its foot in it


def blaze(row, i):
    """Black fire, as his lantern spills it over the whole place: black to the heart, and only its edge burns. Four tongues, six drawings of each. Up it runs, it stands, it sinks away."""
    wide, high, ax, ay = BLAZE
    half, tall, lean, beat, side = TONGUES[i // 6]
    w = TAU * (i % 6) / 6 + beat
    tall, half = tall * (.50, 1, .62)[row] * (1 + .10 * math.sin(w)), half * (.90, 1, .72)[row]
    whole = [[False] * high for _ in range(wide)]

    def runs(x0, y0, half, tall, lean, w):
        for y in range(high):
            t = (ay - y - .5 - y0) / tall
            if t >= 1:
                continue
            t = max(0, t)
            mid = ax + x0 + lean * t ** 1.4 + 3.4 * math.sin(w + 1.1 - 3.0 * t) * t
            h = half * (1 - t) ** .70 * (1 + .16 * math.sin(4.6 * t - w)) * (1 - .22 * max(0, 1 - 5 * t)) + (.55 if t < .92 else 0)
            for x in range(max(0, math.ceil(mid - h - .5)), min(wide, math.floor(mid + h - .5) + 1)):
                if y <= ay + 1:
                    whole[x][y] = True
    runs(0, 0, half, tall, lean, w)
    if side and row != 0:
        way, at, thick, long = side
        runs(way * half * .62, tall * at * .3, thick, long * (1, 1, .6)[row] + tall * at * .4, way * 7, w + 1.7)
    im = Image.new('RGBA', (wide, high))
    put = im.load()
    for x in range(wide):
        for y in range(high):
            if not whole[x][y]:
                continue
            d = min((max(abs(u), abs(v)) + .5 * min(abs(u), abs(v)) for u in range(-6, 7) for v in range(-6, 7) if y + v <= ay and not (0 <= x + u < wide and 0 <= y + v < high and whole[x + u][y + v])), default=9)
            up = (ay - y) / tall
            if row == 2 and d > 2 and BAYER[y % 4][x % 4] < 4:
                continue
            lit = not (x and whole[x - 1][y])
            c = ('s' if lit and up > .30 else 'r' if lit or up > .62 else 'q') if d < 1.1 else ('q' if lit or up > .2 else 'p') if d < 2.1 else 'p' if d < 3.2 or up > .74 else 'N'
            if up < .10 and d < 2.1:
                c = 'p' if d < 1.1 else 'N'         # at its foot it goes over into the fire before it
            put[x, y] = (*PAL[c], 255)
    return im


def whirl(i):
    """Once round himself he swings it, and the fire comes after: a ring from 30 to 138 px, and in its middle, at his feet, there is none."""
    im = Image.new('RGBA', (288, 184))
    put = im.load()
    rag, tongue, lick = noise(61, 6), noise(62, 3.4), noise(63, 9)
    head = (-60, 90, 235, 330, 330)[i]              # degrees: so far it has got
    for y in range(184):
        for x in range(288):
            u, v = x + .5 - 144, (y + .5 - 92) / FLAT
            r, a = math.hypot(u, v), math.degrees(math.atan2(v, u))
            behind = (head - a) % 360
            span = (150, 260, 345, 360, 360)[i]
            if behind > span or r > 138:
                continue
            old = behind / 360 + (0, 0, .1, .42, .72)[i]
            q = r + 9 * (rag(a * 1.5 + 300, r * .4 - 9 * i) - .5) - 8 * old
            inner, outer = 31 + 26 * old * (i > 2), 138 - 5 * old
            if not inner < q < outer:
                continue
            m = (q - inner) / (outer - inner)
            body = math.sin(math.pi * min(1, m * 1.02)) ** .5
            heat = body * (1.04 - .72 * old) + .36 * (tongue(a * 1.7 + 700 - 12 * i, r * .3) - .5) + .30 * (lick(a * 1.1 + 500, r * .9 - 14 * i) - .5)
            b = (BAYER[y % 4][x % 4] + .5) / 16
            if heat < .18 + .20 * b or i == 4 and tongue(a * 1.4 + 700, r * .26) < .56:
                continue
            put[x, y] = (*(FIRE[4] if heat > .98 else FIRE[3] if heat > .80 else FIRE[2] if heat > .56 else FIRE[1] if heat > .32 else FIRE[0]), 255)
    return im


TWIN = 140, 126, 70, 100                            # his shadow when it stands: the cell, and where its feet are
STANDS = [None, None, ('form', 3), ('form', 5), ('form', 7), ('cut_windup', 0), ('dash', 1), ('dash', 2)]


def pool(i):
    """There he lies before he gets up: a spot of ink no broader than he is. In the second drawing something lifts it."""
    w, h, ax, ay = TWIN
    lobes = [((0, 0, 15), (-15, 2, 9), (14, -3, 10), (4, 9, 8), (-6, -9, 8), (24, 4, 4.4)), ((0, 0, 14), (-13, 3, 8), (12, -3, 9), (3, 8, 8), (-5, -8, 8), (-22, -2, 4))][i]
    there = {(x, y) for x in range(-34, 35) for y in range(-16, 17) if min(math.hypot(x + .5 - a, (y + .5) / FLAT - b) - r for a, b, r in lobes) < 0}
    if i:                                           # the top of his head
        there |= {(x, y) for x in range(-8, 9) for y in range(-13, 1) if (x / 7.4) ** 2 + ((y + 1) / 11.5) ** 2 < 1}
    im = Image.new('RGBA', (w, h))
    put = im.load()
    for x, y in there:
        edge, lit = not all((x + u, y + v) in there for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1))), (x - 1, y) not in there or (x, y - 1) not in there
        inner = not edge and not all((x + u, y + v) in there for u, v in ((2, 0), (-2, 0), (0, 2), (0, -2), (1, 1), (-1, -1)))
        put[ax + x, ay + y] = (*PAL['s' if edge and lit else 'q' if edge else 'p' if inner and lit else 'N'], 255)
    return im


def twin(row, i):
    """One of his six shadows, up from the floor: he himself, drawn in nothing but ink, with light along its edge and none in its face."""
    if i < 2:
        return pool(i)
    action, n = STANDS[i]
    w, h, ax, ay = TWIN
    him = flat(layers(DRAW[EIGHT[row]], poses(action)[n]), PAL).convert('RGBA').crop((CX - ax, GY - ay, CX - ax + w, GY - ay + h))
    see, im = him.load(), Image.new('RGBA', (w, h))
    put = im.load()

    def there(x, y):
        return 0 <= x < w and 0 <= y < h and see[x, y][3] > 0
    for y in range(h):
        for x in range(w):
            if not there(x, y):
                continue
            r, g, b, _ = see[x, y]
            light = .3 * r + .59 * g + .11 * b
            edge, lit = not all(there(x + u, y + v) for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1))), not there(x - 1, y) or not there(x, y - 1)
            put[x, y] = (*PAL['s' if edge and lit else 'q' if edge else 'N' if light < 26 else 'B' if light < 44 else '7' if light < 66 else 'p' if light < 118 else 'q' if light < 190 else 'r'], 255)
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


# ---- the sheets: (rows, columns, how each is drawn)
SHEETS = {
    'plaza': (1, 2, lambda row, i: place.plaza(i)),
    'dome': (5, 1, lambda row, i: place.dome(row)),
    'bird': (1, 6, lambda row, i: bird(i)),
    'writes': (6, 6, writing.writes),
    'lines': (8, writing.STEPS + 2, writing.lines),
    'end': (4, 5, writing.end),
    'blaze': (3, 24, blaze),
    'twin': (8, len(STANDS), twin),
    'whirl': (1, 5, lambda row, i: whirl(i)),
    'stream': (1, 4, lambda row, i: stream(i)),
    'blot': (1, 4, lambda row, i: blot(i)),
    'crack': (6, 3, crack),
    'flake': (1, 8, lambda row, i: flake(i)),
    'name': (1, 4, lambda row, i: name(i)),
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
