"""What the Black Knight's fight is played with, for the game (game/scripts/actors/black_knight.gd, lesson.gd) and the preview page (page/js/combat-knight.js). The duel
is a lesson, and the snow is a page of Aldric's journal: what he will strike is drawn on it before he strikes, with the one place to stand.

    sprites/enemies/black-knight-dial.png    the circle that a fencing master draws on the floor, as wide as the road, and in it the Keepers' sun, in cells of 356 x 226, its
                                             middle at (178, 113): it comes behind the point of his sword as he turns (8), its lines run through it (3), all of it (1), it lights
                                             up (1), it goes (3)
    sprites/enemies/black-knight-wave.png    what goes out from his blade over all that was red, up to the circle, in cells of 384 x 254, his feet at (192, 127): the five ways that
                                             he strikes, from the right clockwise, six drawings; black fire
    sprites/enemies/black-knight-dawn.png    the same, turned to gold
    sprites/enemies/black-knight-slash.png   a cut that has left the blade, the great one, in cells of 120 x 120, its middle at (60, 60): sixteen ways; black fire (3), gold (3)
    sprites/enemies/black-knight-blaze.png   a tall flame, in cells of 40 x 64, its foot at (20, 58): six drawings; black, gold
    sprites/enemies/black-knight-feet.png    where to stand, and how: the left foot forward, in cells of 40 x 28, their middle at (20, 14): eight ways, from the right
                                             clockwise; the ones after these (1), these (2), and somebody stands in them (1)
    sprites/enemies/black-knight-ring.png    how long there still is, a ring that closes round them, in cells of 64 x 44, its middle at (32, 22): eight drawings
    sprites/enemies/black-knight-flare.png   a small one, for chapter 21, in cells of 72 x 72, its middle at (36, 36): sixteen ways; black fire (3), turned to gold (3)
    sprites/enemies/black-knight-sun.png     the Dawnbreaker, in cells of 280 x 168, its middle on the ground at (140, 150): a black sun rises, eight drawings; and a gold one
    sprites/enemies/black-knight-flame.png   what goes on burning on the snow, in cells of 20 x 32, its foot at (10, 28): six drawings; black, gold
    sprites/enemies/black-knight-clang.png   steel on steel, in cells of 104 x 88, its middle at (52, 48): six drawings
    sprites/enemies/black-knight-page.png    a page of the journal, in cells of 48 x 60, its middle at (24, 30): four lessons, one a row; it opens (2), the pen draws (3),
                                             it is all there (1), it is understood (1), the wind has it (1)
    sprites/enemies/black-knight-word.png    his few words, letter by letter (LETTERS), in cells of 12 x 14; below them the same for those who answer him
    sprites/enemies/black-knight-glow.png    what is seen of him in the dark: two eyes and a flame, in cells of 128 x 128, his feet at (64, 104): eight ways, eight drawings of
                                             his walk and three before his lunge
    sprites/enemies/black-knight-beacon.png  the Frost Beacon, a pillar of blue ice, in cells of 72 x 72, its foot at (36, 60): four drawings, a light that wanders in it
    sprites/enemies/black-knight-peak.png    the peak by night, 800 x 400, its corner at (-280, -48)
    sprites/enemies/black-knight-snow.png    the snow on it that is fought on, 400 x 304; and the same, trodden down
    sprites/enemies/black-knight-caps.png    the two columns by night, with snow on them, in cells of 19 x 33
    sprites/enemies/black-knight-guard.png   "Not today.": Thorga under her shield, in cells of 64 x 56, her feet at (32, 46): she holds it up (1), and it holds (1); to the
                                             left, and to the right

    python3 -m handdrawn.blackknight.things [name ...]
"""
import math
import os
import random
import sys
from concurrent.futures import ProcessPoolExecutor

from PIL import Image

from builders.common import out
from lib.pen import Canvas, Part, compose, flat, ribbon
from lib.wide import FOOT, HIGH, LEFT, RIGHT, WIDE as ACROSS, X0, Y0, darker

from .drawing import CX, GY, ink
from .palette import DARK, PAL
from .poses import poses
from .views import DRAW

TAU = math.tau
RIM = 14                                            # px of canvas round a cell, so that the pen has room at its edges
FLAT = .62                                          # the ground is seen so flat
WAYS = ['side', 'down-side', 'down', 'down-side-left', 'side-left', 'up-side-left', 'up', 'up-side']                  # from the right clockwise
WIDE, INNER, NEAR = 168, 168 * math.cos(math.radians(67.5)), 38            # px: the circle, as far as what he strikes goes; the one that the star's lines leave free; and the one in which one stands
NIGHT = {'6': (72, 76, 120), '7': (92, 97, 143), '8': (105, 111, 157), '9': (120, 128, 173), '0': (172, 182, 218),          # the snow at night, calmer than he is
         'Y': (80, 84, 129), 'Z': (90, 95, 141)}                                                                              # trodden down
SKY = [(19, 17, 40), (28, 25, 56), (39, 35, 74), (52, 47, 94), (68, 62, 114)]
ICE = {'A': (34, 48, 104), 'C': (50, 76, 144), 'K': (74, 112, 186), 'P': (112, 156, 220), 'U': (168, 206, 244), 'n': (232, 247, 255)}
GOLD = {'Q': (168, 88, 40), 'R': (232, 148, 52), 'S': (255, 209, 100), 'T': (255, 248, 214)}
INK = {**PAL, **ICE, **GOLD}
FIRE = 'BVWX', 'SRQT'                               # its heart, its body, its edge, and where it is hottest: black fire, and gold


def near(x):
    return int(math.floor(x + .5))


def mix(a, b, t):
    return tuple(p + (q - p) * t for p, q in zip(a, b))


def room(w, h, x, y):
    return Canvas(w + 2 * RIM, h + 2 * RIM, x + RIM, y + RIM)


def cell(cv, parts, least=()):
    parts = [p for p in parts if p.mask.getbbox()]
    im = flat(compose(parts, {**DARK, 'Q': 'Q', 'R': 'Q', 'S': 'R', 'T': 'S'}, least=least), INK) if parts else Image.new('RGBA', (cv.w, cv.h))
    x0, y0, x1, y1 = im.getbbox() or (RIM, RIM, RIM, RIM)
    if min(x0, y0) < RIM or x1 > cv.w - RIM or y1 > cv.h - RIM:
        raise SystemExit(f'it is cut off: {x0 - RIM, y0 - RIM, x1 - RIM, y1 - RIM} in {cv.w - 2 * RIM, cv.h - 2 * RIM}')
    return im.crop((RIM, RIM, cv.w - RIM, cv.h - RIM))


# ---- the circle in the snow
DIAL = 356, 226
CORNERS = [(WIDE * math.cos(TAU * (k + .5) / 8), WIDE * math.sin(TAU * (k + .5) / 8)) for k in range(8)]             # of the star: between the eight ways
CHORDS = [(k, (k + 3) % 8) for k in range(8)]        # each line of it leaves out two corners, and goes by the inner circle


def walk(a, b, step=.4):
    n = max(1, int(math.dist(a, b) / step))
    return [mix(a, b, m / n) for m in range(n + 1)]


def dial(i):
    """i < 8: so far his sword has come, from before him (down) round by his left; 8-10: the star's lines; 11: all of it; 12: he strikes; 13-15: snow falls on it."""
    im = Image.new('RGBA', DIAL)
    px, cx, cy = im.load(), DIAL[0] // 2, DIAL[1] // 2
    drawn = {}

    def put(x, y, k):
        q = near(cx + x), near(cy + y * FLAT)
        drawn[q] = max(k, drawn.get(q, 0))
    far = (i + 1) / 8 if i < 8 else 1
    for m in range(int(3000 * far)):                   # two lines, one inside the other, with the marks of a clock between them
        a = TAU / 4 + TAU * m / 3000
        new = i < 8 and m > 3000 * (far - 1 / 8)
        put(WIDE * math.cos(a), WIDE * math.sin(a), 3 if new else 2)
        put((WIDE - 8) * math.cos(a), (WIDE - 8) * math.sin(a), 2 if new else 1)
        if m % 125 == 0:
            for r in range(1, 8):
                put((WIDE - r) * math.cos(a), (WIDE - r) * math.sin(a), 1)
    if i >= 8:
        long = (.36, .72, 1)[i - 8] if i < 11 else 1
        for a, b in CHORDS:                            # they run out from their middle, where one stands
            p, q = CORNERS[a], CORNERS[b]
            mid = mix(p, q, .5)
            for e in (p, q):
                for x, y in walk(mid, mix(mid, e, long)):
                    put(x, y, 1 if i < 12 else 2)
        for m in range(1200):
            a = TAU * m / 1200
            put(INNER * math.cos(a), INNER * math.sin(a), 1 if i < 12 else 2)
            put(NEAR * math.cos(a), NEAR * math.sin(a), 2)
        for k in range(8):                             # between the points of the star, so many hours: a short stroke, and a long one where one can stand
            a = TAU * k / 8
            for r in [WIDE + 2 + q * .5 for q in range(7)] + [NEAR + 3 + q * .5 for q in range(9)]:
                put(r * math.cos(a), r * math.sin(a), 2)
    dim = {13: 2, 14: 3, 15: 5}.get(i, 0)
    tones = {1: (146, 132, 200), 2: (172, 154, 226), 3: (228, 210, 255)} if i < 12 else {1: (170, 130, 236), 2: (206, 176, 255), 3: (246, 236, 255)}
    if i > 12:
        tones = {1: (122, 122, 172), 2: (136, 130, 186), 3: (160, 150, 210)}
    for (x, y), k in drawn.items():
        if dim and (x * 7 + y * 11 + (x * y) % 5) % 6 < dim:
            continue
        if 0 <= x < DIAL[0] and 0 <= y < DIAL[1]:
            px[x, y] = (*tones[k], 255)
    for (x, y), k in drawn.items():                    # the furrow: a sword's point throws up a lip of snow on the far side of the light
        if not dim and k > 1 and (x, y + 1) not in drawn and y + 1 < DIAL[1]:
            px[x, y + 1] = (*NIGHT['6'], 255)
    return im


# ---- where to stand
def sole(a, b, turn=0.0):
    """Is it in a print, seen from above, its toes that way? 2: in its heel, which stands apart from the rest of it."""
    c, s = math.cos(turn), math.sin(turn)
    a, b = a * c + b * s, -a * s + b * c
    if math.hypot((a - 1.9) / 1.62, b / (1.0 + .05 * a)) < 2.9:
        return 1
    return 2 if math.hypot(a + 5.4, b) < 2.15 else 0


def feet(k, i):
    im = Image.new('RGBA', (40, 28))
    px, t = im.load(), TAU * k / 8
    u, left = (math.cos(t), math.sin(t)), (math.sin(t), -math.cos(t))
    got = {}
    for y in range(28):
        for x in range(40):
            n = [0, 0, 0]
            for dx, dy in ((.25, .25), (.75, .25), (.25, .75), (.75, .75)):
                gx, gy = x + dx - 20, (y + dy - 14) / .72
                a, b = gx * u[0] + gy * u[1], gx * left[0] + gy * left[1]
                n[sole(a - 6, b - 4.6, .05) or sole(a + 5, b + 5, -.55)] += 1
            if n[1] + n[2] >= 2:
                got[x, y] = 1 if n[1] >= n[2] else 2
    body, light, line = [((214, 170, 138), None, None), ((255, 206, 96), (255, 240, 190), (84, 42, 60)), ((255, 190, 74), (255, 226, 146), (84, 42, 60)), ((255, 250, 226), (255, 255, 255), (214, 122, 48))][i]
    for (x, y), part in got.items():
        rim = any((x + a, y + b) not in got for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        if i == 0:                                      # the next ones: no more than their edge
            if rim and (x + y) % 5:
                px[x, y] = (*body, 255)
            continue
        px[x, y] = (*(body if (x + 1, y) not in got or (x, y + 1) not in got else light), 255)
    if line:
        for x, y in got:
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, 1)):
                q = x + a, y + b
                if q not in got and 0 <= q[0] < 40 and 0 <= q[1] < 28:
                    px[q] = (*line, 255)
    return im


def ring(i):
    im = Image.new('RGBA', (64, 44))
    px, r = im.load(), 27 - i * 1.9
    for m in range(500):
        a = TAU * m / 500
        if i < 6 and int(m / 500 * 16 + .5) % 2 and i % 2 == 0 and False:
            continue
        x, y = near(32 + r * math.cos(a) - .5), near(22 + r * .68 * math.sin(a) - .5)
        px[x, y] = (*((255, 206, 96) if i < 6 else (255, 244, 200)), 255)
        if y + 1 < 44 and not px[x, y + 1][3]:
            px[x, y + 1] = (118, 64, 60, 255)
    return im


# ---- fire: black, and turned to gold
def tongue(p, root, way, long, wide, bend, ch):
    """A lick of it: from its root, that way, thinning out to a point, and bent as it goes."""
    n = 6
    line = []
    for m in range(n + 1):
        t = m / n
        a = way + bend * t
        line.append((root[0] + long * t * math.cos(a), root[1] + long * t * math.sin(a)))
    p.fill(ribbon(line, [wide * (1 - (m / n) ** 1.5) for m in range(n)] + [0]), ch)


def tone_tongue(p, root, way, long, wide, bend, ch):
    n = 6
    line = [(root[0] + long * m / n * math.cos(way + bend * m / n), root[1] + long * m / n * math.sin(way + bend * m / n)) for m in range(n + 1)]
    p.tone(ribbon(line, [wide * (1 - (m / n) ** 1.5) for m in range(n)] + [0]), ch)


def flare(k, gold, i, K=1.0, size=72):
    """A crescent that flies flat over the ground, its round side first, and behind it what is left of where it just was: two more, thinner, and torn."""
    cv = room(size, size, size // 2, size // 2)
    heart, fire, edge, hot = FIRE[gold]
    t = TAU * k / 16
    c, s = math.cos(t), math.sin(t)

    def at(a, b):
        return a * c - b * s, -(a * s + b * c) * .72

    def bow(name, back, R, half, wide, ragged, tones):
        """back: px behind the first; ragged: how deep the wind has bitten into its hollow side."""
        half = math.radians(half)
        back, R, wide, ragged = back * K, R * K, wide * K, ragged * K
        fs = [half * (2 * m / 48 - 1) for m in range(49)]

        def deep(f, m, k_=1.0):
            w = wide * max(0.0, math.cos(f / half * math.pi / 2)) ** .8
            return w * k_ + ragged * max(0.0, math.cos(f / half * math.pi / 2)) * max(0, math.sin(m * .92 + i * TAU / 3 + back)) ** 2 * k_
        tip = 8 * K - back
        outer = [at(tip - R + R * math.cos(f), R * math.sin(f)) for f in fs]
        inner = [at(tip - R + (R - deep(f, m)) * math.cos(f), (R - deep(f, m)) * math.sin(f) * 1.0) for m, f in enumerate(fs)]
        p = Part(cv, name, edge=tones[1], gap=tones[0])
        p.fill(outer + inner[::-1], tones[0])
        if len(tones) > 2:
            lip = [at(tip - R + (R - 2.6) * math.cos(f), (R - 2.6) * math.sin(f)) for f in fs[6:-6]]
            core = [at(tip - R + (R - deep(f, m, .72)) * math.cos(f), (R - deep(f, m, .72)) * math.sin(f)) for m, f in enumerate(fs)][6:-6]
            p.tone(lip + core[::-1], tones[2])
            p.tone(outer[8:-8] + [at(tip - R + (R - 1.5) * math.cos(f), (R - 1.5) * math.sin(f)) for f in fs[8:-8]][::-1], tones[3])
        return p
    sway = (0, 1.2, -.8)[i]
    far = bow('far', 21 + sway, 15, 46, 2.0, 0, (fire, fire))
    mid = bow('mid', 13 - sway, 20, 62, 3.4, 1.2, (fire, edge if gold else fire))
    first = bow('first', 0, 23, 80, 8.6, 4.4, (fire, edge, heart, hot))
    bits = Part(cv, 'bits', edge=None, crease=False)
    for m, (a, b) in enumerate(((-17, 9), (-20, -6), (-24, 3), (-12, -15), (-27, -3), (-14, 15))):
        if (m + i) % 3:
            x, z = at((a - 2 * ((m + i) % 3)) * K, b * K)
            bits.stamp([edge if (m + i) % 2 else fire], near(x), near(z))
    return cell(cv, [far, mid, bits, first.tidy()])


def slash(k, gold, i):
    return flare(k, gold, i, 1.62, 120)


GOES = [(54, 22, .62), (98, 38, .92), (136, 40, 1), (160, 30, 1), (168, 15, 1), (168, 7, 1)]              # how far it has come, how deep it is, and how much of the fan it covers


def wave(k, gold, i):
    """What goes out from his blade, over all that was red: the crescent of the great cut, black in its heart, its round side first, and behind it the tongues that the wind
    tears off it. At the circle it burns down to them."""
    w, h, cx, cy = 384, 254, 192, 127
    im = Image.new('RGBA', (w, h))
    px = im.load()
    heart, fire, edge, hot = (INK[c] for c in FIRE[gold])
    far, deep, share = GOES[i]
    way, half = TAU * k / 8, 1.4 * share
    rnd = random.Random(k * 7 + 3)
    licks = []                                         # each tongue: where it is on the arc, how long, how broad, how it leans
    a = -half
    while a < half:
        licks.append((a, rnd.uniform(.35, 1) * (34, 40, 40, 38, 40, 30)[i], rnd.uniform(4.5, 8.5), rnd.uniform(-.35, .35)))
        a += rnd.uniform(9, 16) / far
    there = {}
    for y in range(h):
        for x in range(w):
            gx, gy = x + .5 - cx, (y + .5 - cy) / FLAT
            r = math.hypot(gx, gy)
            if r > far or r < 14:
                continue
            a = (math.atan2(gy, gx) - way + math.pi) % TAU - math.pi
            if abs(a) >= half:
                continue
            thin = math.cos(a / half * math.pi / 2) ** .55
            body, d = deep * thin, far - r
            if i < 4 and d <= body:                    # the crescent itself
                there[x, y] = hot if d < 1.7 and abs(a) < half * .8 else edge if d < 3 else heart if d < body * .62 else fire
                continue
            if i >= 4 and d <= 2.2 and int((a + 4) * far / 7) % 3 < 2 + (i == 4) - 1:
                there[x, y] = edge
                continue
            for at, long, broad, lean in licks:        # and what it leaves behind
                root = body * .8 if i < 4 else 0
                u = (d - root) / (long * (.4 + .6 * thin))
                if 0 <= u < 1 and abs((a - at) * far - lean * (d - root)) < broad * (1 - u) ** .8:
                    there[x, y] = fire if u > .3 or i < 4 else heart
                    break
            else:
                back = far - deep - (24, 30, 34, 30, 0, 0)[i]
                if 0 < i < 4 and abs(a) < half * .66 and 0 <= back - r < deep * .16 * math.cos(a / half / .66 * math.pi / 2) ** .6 + 1:            # where it was a moment ago
                    there[x, y] = fire
    for (x, y), c in there.items():
        if c in (fire, heart) and any((x + p, y + q) not in there for p, q in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            c = edge
        px[x, y] = (*c, 255)
    return im


def blaze(gold, i):
    """A tall one: three tongues out of one root, and they take turns."""
    cv = room(40, 64, 20, 58)
    heart, fire, edge, hot = FIRE[gold]
    p = Part(cv, 'blaze', edge=edge)
    high, wide = [(12, 9), (32, 11), (48, 12), (43, 11), (28, 9), (12, 6)][i]
    lean = (.1, -.3, .34, -.38, .4, -.2)[i]
    turn = (-1) ** i
    tongue(p, (0, 0), math.pi / 2, high, wide, lean, fire)
    if high > 20:
        tongue(p, (6.5 * turn, 0), math.pi / 2 - .2 * turn, high * .62, wide * .8, .7 * turn, fire)
        tongue(p, (-7 * turn, 0), math.pi / 2 + .26 * turn, high * .42, wide * .72, -.75 * turn, fire)
        tone_tongue(p, (0, 0), math.pi / 2, high * .66, wide * .55, lean, heart)
        tone_tongue(p, (6.5 * turn, 0), math.pi / 2 - .2 * turn, high * .36, wide * .42, .7 * turn, heart)
    return cell(cv, [p.tidy()])


SUNS = [(37, -23, 0, 0), (62, -18, 12, 0), (77, -9, 32, 0), (82, -3, 46, 0), (83, 0, 48, 0), (84, 2, 41, 0), (95, 3, 33, 1), (110, 5, 17, 2)]             # how big, how high its middle, its rays; and at last there are only those
RAYS = [(10, .62), (26, 1.1), (42, .6), (58, 1.14), (74, .62), (90, 1.2), (106, .62), (122, 1.14), (138, .6), (154, 1.1), (170, .62)]                 # long and short by turns, as on the Keepers' cloaks


def sun(gold, i):
    cv = room(280, 168, 140, 150)
    heart, fire, edge, hot = FIRE[gold]
    big, up, long, gone = SUNS[i]
    p = Part(cv, 'sun', edge=edge)

    def disc(r):
        a0 = math.asin(max(-1, min(1, (0 - up) / r))) if r > abs(up) else -math.pi / 2
        return [(r * math.cos(a0 + (math.pi - 2 * a0) * m / 40), max(0, up + r * math.sin(a0 + (math.pi - 2 * a0) * m / 40))) for m in range(41)]
    if not gone:
        p.fill(disc(big), fire)
    for m, (deg, k) in enumerate(RAYS):
        a = math.radians(deg)
        far = long * k * (1 + .08 * math.sin(i * 1.9 + m * 2.3))
        if far < 4 or gone == 2 and k < 1:
            continue
        r = big - (5 if not gone else 0)
        root = r * math.cos(a), max(1.5, up + r * math.sin(a))
        lean = .22 * math.sin(i * 1.3 + m * 1.7)
        broad = (20 if k > 1 else 14) if not gone else 9 if gone == 1 else 6
        tongue(p, root, a, far + 5, broad, lean, fire)
        if gone < 2:
            tone_tongue(p, (r * .985 * math.cos(a), max(1.5, up + r * .985 * math.sin(a))), a, (far + 5) * .66, broad * .5, lean, heart)
    if not gone and big > 45:
        p.tone(disc(big - 6), heart)
        rings = {1: [(.5, edge)], 2: [(.36, hot), (.66, edge)], 3: [(.3, hot), (.56, edge), (.8, fire)], 4: [(.56, edge), (.8, edge)], 5: [(.84, edge)]}[i]
        for q, ch in rings:                            # rings of light run out through it, as on water
            r = big * q
            p.tone(ribbon([(r * math.cos(math.pi * m / 40), max(0, up + r * math.sin(math.pi * m / 40))) for m in range(41)], [2.1] * 41), ch)
    bits = Part(cv, 'bits', edge=None, crease=False)
    if i > 3:                                          # and it goes up in sparks
        rnd = random.Random(3)
        for m in range(64):
            a, r = math.pi * (m + rnd.random()) / 64, rnd.uniform(28, 86) * (.72 + .1 * (i - 4))
            z = up + r * math.sin(a) + 7 * (i - 4) * rnd.random()
            if (m + i) % 4 and (i > 5 or r > big - 4) and z < 146:
                bits.stamp([hot if m % 5 == 0 else edge if m % 2 else fire], near(r * math.cos(a) * 1.15), near(max(1, z)))
    return cell(cv, [p.tidy() if not gone else p, bits])


def flame(gold, i):
    cv = room(20, 32, 10, 28)
    heart, fire, edge, hot = FIRE[gold]
    p = Part(cv, 'flame', edge=edge)
    high, wide = [(6, 5), (15, 8), (22, 9), (19, 8), (12, 6.5), (6, 4)][i]
    lean = (.1, -.12, .16, -.2, .22, -.1)[i]
    tongue(p, (0, 0), math.pi / 2, high, wide, lean, fire)
    if high > 10:
        tongue(p, (2.6 * (-1) ** i, 0), math.pi / 2 - .3 * (-1) ** i, high * .6, wide * .6, .4 * (-1) ** i, fire)
        tone_tongue(p, (0, 0), math.pi / 2, high * .66, wide * .55, lean, heart)
    return cell(cv, [p])


def clang(i):
    """Steel on steel: a star, thrown long across the way of the two blades, and then what flies off it."""
    cv = room(104, 88, 52, 48)
    rnd = random.Random(8)
    parts = []

    def star(r, n, turn, thin, ch, edge=None, stretch=1.0):
        p = Part(cv, 'star', edge=edge, crease=False)
        pts = []
        for j in range(2 * n):
            a = TAU * j / (2 * n) + turn
            k = 1 if j % 2 == 0 else thin
            k *= 1 if j % 4 else 1.0
            pts.append((r * k * math.cos(a) * stretch, r * k * math.sin(a) * .86))
        p.fill(pts, ch)
        return p
    if i == 0:
        parts += [star(17, 5, .3, .5, 'T', 'S')]
    elif i == 1:
        parts += [star(34, 8, .16, .2, 'R', None, 1.3), star(25, 8, .16, .3, 'S', None, 1.2), star(15, 8, .16, .52, 'T')]
    elif i == 2:
        parts += [star(38, 7, .42, .1, 'S', None, 1.25), star(15, 7, .42, .4, 'T')]
        p = Part(cv, 'ring', edge=None, crease=False)
        p.fill([(33 * math.cos(TAU * m / 40), 27 * math.sin(TAU * m / 40)) for m in range(41)], 'S')
        q = [(31 * math.cos(TAU * m / 40), 25 * math.sin(TAU * m / 40)) for m in range(41)]
        hole = Part(cv, 'hole', edge=None)
        hole.fill(q, 'S')
        a, b = hole.mask.load(), p.mask.load()
        for y in range(cv.h):
            for x in range(cv.w):
                if a[x, y]:
                    b[x, y] = 0
                    p.ink.putpixel((x, y), 0)
        parts.insert(0, p)
    fly = Part(cv, 'sparks', edge=None, crease=False)
    for q in range(26):
        a, v = TAU * rnd.random(), rnd.uniform(.45, 1)
        if i < 1:
            continue
        t = i / 5
        r = 46 * v * (1 - (1 - t) ** 2.2)
        x, z = r * math.cos(a), r * .82 * math.sin(a) - 8 * t * t
        long = (0, 7, 6, 4, 2.4, 1.2)[i] * v
        if i == 5 and q % 2 or i == 4 and q % 4 == 0:
            continue
        ch = ('T', 'S', 'R', 'W')[(q + (i > 3)) % 4]
        if long > 2:
            fly.fill(ribbon([(x, z), (x - long * math.cos(a), z - long * .82 * math.sin(a) + long * t * .5)], [1.7, .9]), ch)
        else:
            fly.stamp([ch], near(x), near(z))
    return cell(cv, [*parts, fly])


# ---- a page of the journal: what he strikes is on it
PAPER = {'a': (126, 100, 104), 'b': (176, 152, 142), 'c': (208, 188, 166), 'd': (228, 212, 184), 'e': (244, 234, 208), 'i': (74, 38, 58), 'j': (120, 74, 84), 'r': (164, 62, 58), 'o': (30, 20, 40)}


def arc(cx, cy, r, a, b, flat_=1.0, n=26):
    return [(cx + r * math.cos(math.radians(a + (b - a) * m / n)), cy + r * flat_ * math.sin(math.radians(a + (b - a) * m / n))) for m in range(n + 1)]


STAR = [(13 + 11 * math.cos(TAU * (k + .5) / 8), 13 + 11 * math.sin(TAU * (k + .5) / 8)) for k in range(8)]
LESSONS = [
    [arc(28, -4, 27, 176, 100), arc(-2, -4, 27, 4, 80), [(13, 1), (13, 26)], [(9.5, 22), (13, 26), (16.5, 22)]],                               # the chain: there, back, and down, as fencing books draw it
    [arc(13, 13, 11, 0, 360), [STAR[0], STAR[3]], [STAR[3], STAR[6]], [STAR[6], STAR[1]], [STAR[1], STAR[4]]],                                 # the flare: along the lines
    [[(9, 6), (17, 6), (19, 10), (17, 20), (9, 20), (7, 10), (9, 6)], [(11, 6), (13, 2), (15, 6)], arc(13, 13, 3.4, 0, 360), [(0, 13), (4, 13)], [(22, 13), (26, 13)]],          # the lantern
    [[(1, 20), (25, 20)], arc(13, 20, 8, 180, 360), [(13, 9), (13, 3)], [(4, 13), (1, 8)], [(22, 13), (25, 8)], [(7, 26), (11, 23), (15, 26), (19, 23)]],                       # the Dawnbreaker: like the sun rising
]


def page(k, i):
    im = Image.new('RGBA', (48, 60))
    px = im.load()
    wide = (7, 19, 33, 33, 33, 33, 33, 0)[i]
    lean = (0, 2, 3, 2, 2, 3, 2, 0)[i]
    gold = i == 6
    tones = {**PAPER, 'c': (255, 214, 110), 'd': (255, 236, 164), 'e': (255, 250, 220), 'b': (236, 166, 70), 'i': (176, 74, 38), 'j': (214, 116, 52), 'r': (150, 40, 40)} if gold else PAPER
    if i == 7:                                          # the wind has it
        rnd = random.Random(k)
        for q in range(15):
            x, y, w, h = rnd.randrange(3, 43), rnd.randrange(6, 52), rnd.choice((2, 3, 4)), rnd.choice((2, 3))
            for a in range(w):
                for b in range(h):
                    if (a, b) != (0, 0) or q % 2:
                        px[x + a, y + b] = (*tones['d' if b == 0 else 'c'], 255)
        return im
    high, y0 = 44, 8

    def at(u, v):
        """A place on the sheet, 0 to 1 each way: it hangs in the air, bent a little."""
        x = 24 + (u - .5) * wide + lean * (.5 - v) + (1.3 * math.sin(v * 3.1 + i) if wide > 10 else 0)
        return x, y0 + v * high + (u - .5) * (1.6 if i % 2 else -1.6)
    body = {}
    for y in range(60):
        for x in range(48):
            v = (y + .5 - y0) / high
            u = (x + .5 - 24 - lean * (.5 - v) - (1.3 * math.sin(v * 3.1 + i) if wide > 10 else 0)) / wide + .5
            v = (y + .5 - y0 - (u - .5) * (1.6 if i % 2 else -1.6)) / high
            if not (0 <= u < 1 and 0 <= v < 1) or u + v > 1.93 and i > 1:
                continue
            if u < .05 + .03 * math.sin(v * 40) and wide > 10:        # torn out of its book
                continue
            body[x, y] = 'e' if u + v < .5 and wide > 10 else 'c' if u + v > 1.5 or wide < 10 else 'd'
    for (x, y), c in body.items():
        rim = [(a, b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (x + a, y + b) not in body]
        px[x, y] = (*tones['b' if rim and (rim[0][0] > 0 or rim[0][1] > 0) else c], 255)
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = x + a, y + b
            if q not in body and 0 <= q[0] < 48 and 0 <= q[1] < 60:
                px[q] = (*tones['o' if not gold else 'i'], 255)
    if i < 2:
        return im
    lines = LESSONS[k]
    total = sum(math.dist(a, b) for ln in lines for a, b in zip(ln, ln[1:]))
    left = total * (.34, .7, 1, 1, 1)[i - 2]
    for ln in lines:                                    # the pen
        for a, b in zip(ln, ln[1:]):
            d = math.dist(a, b)
            for m in range(int(d * 2) + 1):
                if m / 2 > left:
                    break
                x, y = mix(a, b, m / 2 / max(d, .01))
                q = at(.12 + x / 34, .07 + y / 46)
                q = near(q[0] - .5), near(q[1] - .5)
                if q in body:
                    px[q] = (*tones['i'], 255)
            left -= d
            if left <= 0:
                break
        if left <= 0:
            break
    rnd = random.Random(31 + k)
    for row in range(3):                                # and what he wrote under it
        if i - 2 < row / 1.5:
            continue
        u = .14
        while u < (.86, .8, .52)[row]:
            w = rnd.uniform(.06, .16)
            for m in range(int(w * 33)):
                q = at(u + m / 33, .7 + row * .085 + (.012 if m % 3 == 1 else 0))
                q = near(q[0] - .5), near(q[1] - .5)
                if q in body:
                    px[q] = (*tones['j'], 255)
            u += w + .055
    return im


# ---- his few words
LETTERS = {
    'A': ['..#..', '..#..', '.#.#.', '.#.#.', '.###.', '#...#', '#...#'], 'B': ['###.', '#..#', '#..#', '###.', '#..#', '#..#', '###.'], 'C': ['.###', '#...', '#...', '#...', '#...', '#...', '.###'],
    'D': ['###..', '#..#.', '#...#', '#...#', '#...#', '#..#.', '###..'], 'E': ['####', '#...', '#...', '###.', '#...', '#...', '####'], 'F': ['####', '#...', '#...', '###.', '#...', '#...', '#...'],
    'G': ['.###.', '#....', '#....', '#..##', '#...#', '#...#', '.###.'], 'H': ['#...#', '#...#', '#...#', '#####', '#...#', '#...#', '#...#'], 'I': ['#', '#', '#', '#', '#', '#', '#'],
    'K': ['#..#', '#..#', '#.#.', '##..', '#.#.', '#..#', '#..#'], 'L': ['#...', '#...', '#...', '#...', '#...', '#...', '####'], 'N': ['#...#', '##..#', '##..#', '#.#.#', '#..##', '#..##', '#...#'],
    'O': ['.###.', '#...#', '#...#', '#...#', '#...#', '#...#', '.###.'], 'P': ['###.', '#..#', '#..#', '###.', '#...', '#...', '#...'], 'R': ['###.', '#..#', '#..#', '###.', '#.#.', '#..#', '#..#'],
    'S': ['.###', '#...', '#...', '.##.', '...#', '...#', '###.'], 'T': ['#####', '..#..', '..#..', '..#..', '..#..', '..#..', '..#..'], 'U': ['#...#', '#...#', '#...#', '#...#', '#...#', '#...#', '.###.'],
    'W': ['#...#', '#...#', '#...#', '#.#.#', '#.#.#', '##.##', '#...#'], 'Y': ['#...#', '#...#', '.#.#.', '.#.#.', '..#..', '..#..', '..#..'], '.': ['.', '.', '.', '.', '.', '.', '#'],
    ',': ['..', '..', '..', '..', '..', '.#', '#.'], '?': ['###.', '...#', '...#', '.##.', '.#..', '....', '.#..'],
}


def word(ch, theirs):
    im = Image.new('RGBA', (12, 14))
    px, rows = im.load(), LETTERS[ch]
    x0 = 2
    got = {(x0 + x, 3 + y) for y, row in enumerate(rows) for x, c in enumerate(row) if c == '#'}
    for x, y in got:
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                if (x + a, y + b) not in got:
                    px[x + a, y + b] = (18, 12, 32, 255)
    for x, y in got:
        px[x, y] = (*(((255, 240, 196) if y < 6 else (255, 214, 120)) if theirs else ((240, 234, 255) if y < 6 else (198, 182, 236))), 255)
    return im


# ---- what is left of him in the dark
EMBER = {PAL[c] for c in 'DEFqrst'}


def glow(view, act, i):
    im = ink(DRAW[view], poses(act)[i])
    px = im.load()
    res = Image.new('RGBA', (128, 128))
    dpx = res.load()
    got = {(x, y) for y in range(im.height) for x in range(im.width) if px[x, y][3] and px[x, y][:3] in EMBER}
    eyes = {PAL[c] for c in 'DEF'}
    for x, y in got:                                    # and round them a faint light, in one hard step
        ember = px[x, y][:3] in eyes
        n = 3 if ember else 2 if px[x, y][:3] in (PAL['s'], PAL['t']) else 0
        for a in range(-n, n + 1):
            for b in range(-n, n + 1):
                q = x + a - CX + 64, y + b - GY + 104
                far = abs(a) + abs(b) * (1.5 if ember else 1)
                if (x + a, y + b) not in got and far <= n and 0 <= q[0] < 128 and 0 <= q[1] < 128:
                    if ember and far <= 1.5:            # (they burn)
                        dpx[q] = (214, 84, 32, 255)
                    elif dpx[q][:3] != (214, 84, 32):
                        dpx[q] = (98, 34, 30, 255) if ember else (46, 28, 92, 255)
    for x, y in got:
        q = x - CX + 64, y - GY + 104
        if 0 <= q[0] < 128 and 0 <= q[1] < 128:
            dpx[q] = px[x, y]
    return res


# ---- the peak
def beacon(i):
    """The oldest of the lights, and it went out first: a pillar of blue ice, higher than the picture, and in it, dark, the bowl that the fire was in."""
    w, h, cx, foot = 72, 72, 36, 60
    im = Image.new('RGBA', (w, h))
    px = im.load()
    for y in range(h):
        z = foot - y                                    # px over its foot
        half = 17 + 7 * math.exp(-max(0, z) / 6) + 1.2 * math.sin(z * .21)
        for x in range(w):
            u = (x + .5 - cx) / half
            if abs(u) > 1 or z < 0 or z < 5 * (abs(u) ** 2) - 3:
                continue
            face = 0 if u < -.42 + .05 * math.sin(z * .3) else 1 if u < .38 + .04 * math.sin(z * .22 + 2) else 2       # three sides of six
            c = 'PKC'[face]
            vein = math.sin(u * 5.2 + z * .11 + 1.4 * math.sin(z * .07 + face)) + .5 * math.sin(z * .19 - u * 9)
            c = 'ACKPUn'['ACKPUn'.index(c) + (1 if vein > 1.12 else -1 if vein < -1.05 else 0)]
            for m in (-.42 + .05 * math.sin(z * .3), .38 + .04 * math.sin(z * .22 + 2)):
                if abs((u - m) * half) < .75:
                    c = 'U' if m < 0 else 'P'
            bowl = abs(u * half) < 9 - .6 * abs(z - 34) and 26 < z < 38 or abs(u * half) < 2.2 and 12 < z < 28 or abs(u * half) < 5.5 and 9 < z < 13
            if bowl:                                    # the old bowl, in there
                c = 'C' if c in 'PKU' else 'A'
            sheen = (z + u * 22 - (i * 19 - 6)) % 76
            if i and sheen < 5 and not bowl:
                c = 'n' if sheen < 2 else 'U'
            if 1 - abs(u) < 1.6 / half:
                c = 'U' if u < 0 else 'A'
            if z < 8.5 + 1.6 * math.sin(x * .24 + 1) - 4 * (1 - abs(u)):          # snow has blown up against it
                c = None
                px[x, y] = (*NIGHT['0' if z > 6.8 + 1.6 * math.sin(x * .24 + 1) - 4 * (1 - abs(u)) else '9'], 255)
            if c:
                px[x, y] = (*ICE[c], 255)
    return im


def drift(x, y):
    """How high the snow lies there."""
    return math.sin(x * .036 + 1.5 * math.sin(y * .024 + 2) + 1.1) + .9 * math.sin(y * .055 - 1.2 * math.sin(x * .028) + .7) + .3 * math.sin(x * .1 + y * .075 + 1.1 * math.sin(y * .05))


EDGE = 33                                           # where the snow ends and the sky begins
CRAG = ((30, 28, 58), (44, 42, 78), (58, 56, 98), (76, 74, 120), (98, 98, 146))
CRAGS = [                                           # the rocks round it, from the back to the front: the middle of its foot, half its width, its height, which one
    (-262, 40, 30, 40, 5), (-214, 44, 34, 58, 2), (-160, 40, 26, 34, 8), (-116, 42, 22, 26, 3), (-46, 40, 16, 12, 9), (24, 41, 21, 17, 1), (184, 43, 13, 9, 4), (224, 40, 15, 14, 6),
    (286, 42, 18, 15, 2), (348, 42, 24, 30, 7), (398, 44, 32, 50, 1), (452, 42, 28, 42, 9), (500, 40, 30, 60, 3),
    (-104, 84, 23, 38, 6), (346, 90, 25, 46, 4), (-160, 104, 36, 66, 1), (402, 112, 38, 74, 8), (-236, 120, 44, 84, 9), (478, 134, 44, 86, 2), (-94, 134, 13, 16, 2), (333, 140, 12, 14, 5),
    (-122, 172, 28, 44, 4), (358, 182, 30, 50, 3), (-186, 196, 42, 78, 7), (424, 204, 42, 72, 6), (-97, 214, 16, 21, 5), (336, 222, 15, 22, 9), (-140, 246, 34, 58, 3), (376, 254, 36, 62, 1),
    (-214, 276, 46, 80, 6), (456, 284, 48, 84, 4), (-102, 288, 21, 30, 8), (342, 296, 22, 34, 7), (-152, 322, 38, 56, 2), (398, 330, 40, 58, 5), (-70, 326, 22, 25, 1), (-26, 322, 19, 17, 6),
    (26, 332, 24, 21, 9), (76, 326, 17, 14, 4), (124, 334, 23, 18, 2), (170, 326, 18, 15, 7), (216, 332, 24, 24, 5), (262, 324, 19, 18, 3), (306, 328, 23, 27, 8)]


def ridge(x, seed, rough):
    return sum(rough / (1 + m) * math.sin(x * (.021 + .034 * m) * (1 + .13 * seed) + seed * (m + 1) * 1.9) for m in range(5))


def crag(put, cx, foot, half, high, seed):
    """A rock: two or three teeth of it, broken in planes (one to the light, one to us, one in the dark), snow on all that looks up, and a drift against its foot."""
    rnd = random.Random(seed * 7 + half)
    teeth = [(cx + rnd.uniform(-.16, .2) * half, high, .9)]
    if half > 14:
        side = rnd.choice((-1, 1))
        teeth += [(cx + side * rnd.uniform(.4, .5) * half, high * rnd.uniform(.58, .76), .58), (cx - side * rnd.uniform(.5, .62) * half, high * rnd.uniform(.3, .46), .46)]
    planes = []                                     # of each: its outline from the left to the right, and how its two edges run down from the top
    for tx, h, w in teeth:
        w *= half
        way = [(-1, 0), (-rnd.uniform(.82, .9), .3), (-rnd.uniform(.5, .62), rnd.uniform(.52, .66)), (-rnd.uniform(.14, .26), rnd.uniform(.86, .95)), (rnd.uniform(0, .1), 1),
               (rnd.uniform(.26, .36), rnd.uniform(.78, .9)), (rnd.uniform(.56, .68), rnd.uniform(.44, .56)), (rnd.uniform(.84, .92), .24), (1, 0)]
        planes.append(([(tx + u * w, v * h) for u, v in way], tx, h, -rnd.uniform(.34, .46) * w, rnd.uniform(.26, .42) * w))

    def stands(way, x):
        for (x0, h0), (x1, h1) in zip(way, way[1:]):
            if x0 <= x <= x1 and x1 > x0:
                return h0 + (h1 - h0) * (x - x0) / (x1 - x0)
        return 0
    tops = {}
    for x in range(near(cx - 1.6 * half), near(cx + 1.6 * half) + 1):
        h, k = max((stands(way, x), k) for k, (way, *_) in enumerate(planes))
        if h > 0:
            tops[x] = foot - near(h + .7 * math.sin(x * .9 + seed)), k
    x0, x1 = min(tops), max(tops)
    round_ = {x: near(2.8 * (1 - ((x - (x0 + x1) / 2) / ((x1 - x0) / 2 + 1)) ** 2)) for x in tops}                      # (its foot is round)
    for x, (top, k) in tops.items():
        _, tx, h, left, right = planes[k]
        ends = foot + round_[x]
        steep = tops.get(x + 2, (foot, 0))[0] - tops.get(x - 2, (foot, 0))[0]      # below nothing: this side looks to the left; over it: to the right
        cap = max(2, near((5.2 if steep < -2 else 4.4 if steep < 3 else 2.4) + 1.3 * math.sin(x * .55 + seed) + h * .035))
        for y in range(top, ends):
            deep, down = y - top, (y - (foot - h)) / h
            a_, b_ = tx + left * down + 1.2 * math.sin(y * .23 + seed), tx + right * down + 1.2 * math.sin(y * .29 + 2 * seed)
            face = 0 if x < a_ else 1 if x < b_ else 2
            t = (3, 2, 1)[face]
            if min(abs(x - a_), abs(x - b_)) < .7 and deep > 3:
                t += 1 if face < 2 else 0           # (an edge catches the light)
            crack = (y + near(x * (.7, -.25, .55)[face]) + 3 * k) % 13
            if crack < 1 and math.sin(x * .19 + y * .07 + seed + face) > .1:
                t -= 1
            if y > foot - 2 - h * .08:
                t -= 1
            c = CRAG[max(0, min(4, t))]
            if deep < cap:
                c = NIGHT['0' if deep < cap - 1 and (face < 2 or deep < 1) else '9' if deep < cap - 1 or face < 2 else '8']
            elif face < 2 and crack == 1 and math.sin(x * .19 + y * .07 + seed + face) > .35:       # and on a ledge
                c = NIGHT['9']
            elif y > ends - 2 - (1.2 + 1.2 * math.sin(x * .33 + seed)):               # snow has blown up against it
                c = NIGHT['9' if y < ends - 1 else '8']
            put(x, y, c)
    for x in range(x0 + 4, x1 + 7):                 # and it keeps the light off the snow at its right
        u = (x - (x0 + x1) / 2 - 3) / ((x1 - x0) / 2 + 2)
        for y in range(foot + round_.get(x, -1), foot + 4):
            if y >= foot and y - foot < 3.6 * math.sqrt(max(0, 1 - u * u)):
                put(x, y, NIGHT['6'])


def _peak():
    """The peak by night: all that is seen of it. And of each place in the field, how it looks when it is trodden down."""
    rnd, res, trod = random.Random(4), {}, {}
    marks, sky = {}, set()
    for _ in range(620):
        x, y, long = rnd.randrange(X0, X0 + ACROSS), rnd.randrange(EDGE, Y0 + HIGH), rnd.choice((2, 3, 3, 4, 5))
        for q in range(long):
            marks[x + q, y] = '7'
            if 0 < q < long - 1:
                marks[x + q, y - 1] = '9'
    stars = {(rnd.randrange(X0, X0 + ACROSS), rnd.randrange(Y0, 20)) for _ in range(230)}
    for x in range(X0, X0 + ACROSS):
        lip = EDGE + near(1.3 * math.sin(x * .07 + 1) + .8 * math.sin(x * .19))
        away = abs(x - 120) / 400                   # the mountains stand higher at both sides
        far = 21 - 15 * away + ridge(x, 1.0, 6.4) - 7 * max(0, math.sin(x * .013 + .5)) ** 3
        mid = 29 - 5 * away + ridge(x, 2.4, 3.6)
        for y in range(Y0, Y0 + HIGH):
            if y < lip:
                if y >= mid:
                    c = NIGHT['7'] if y < mid + 1.4 and math.sin(x * .33) > -.4 else (58, 57, 102)
                elif y >= far:
                    c = (112, 116, 164) if y < far + 1.5 + 1.8 * (math.sin(x * .27 + 2) > 0) else (46, 44, 86)
                else:
                    k = (y + 40) / 66 * 4.4 + .5 * math.sin(x * .02 + 1)
                    c = SKY[max(0, min(4, int(k + (.5 if (x + y) % 2 else 0) * (k % 1 > .7))))]
                    if (x, y) in stars and y < far - 2:
                        c = (206, 204, 244) if (x + y) % 3 else (132, 128, 184)
                    elif (x - 1, y) in stars and (x + y) % 5 == 0 and y < far - 3:
                        c = (132, 128, 184)
            elif y < lip + 2:
                c = NIGHT['0' if y < lip + 1 else '9']
            else:
                slope = drift(x - 1.5, y - 1.5) - drift(x + 1.5, y + 1.5)                   # what light there is comes from the upper left
                ch = '9' if slope < -.185 else '7' if slope > .2 else '8'
                if ch == '8' and (x, y) in marks:
                    ch = marks[x, y]
                elif ch != '7' and (x * 7 + y * 13) % 113 == 0 and (x * 3 + y * 5) % 11 < 4:
                    ch = '0'                            # it glitters
                c = NIGHT[ch]
                trod[x, y] = NIGHT['Y' if (x * 5 + y * 3) % 7 == 0 or ch in '67' else 'Z']
            res[x, y] = c
            if y < mid:
                sky.add((x, y))

    def put(x, y, c):
        if (x, y) in res:
            res[x, y] = c
            trod.pop((x, y), None)
            sky.discard((x, y))
    for one in sorted(CRAGS, key=lambda q: q[1]):
        crag(put, *one)
    return {(x, y): darker(c, x, 0, side=205, first=0) if (x, y) in sky else darker(c, x, max(y, 0), over=52) for (x, y), c in res.items()}, trod


def peak():
    im = Image.new('RGB', (ACROSS, HIGH))
    px = im.load()
    for (x, y), c in _peak()[0].items():
        px[x - X0, y - Y0] = tuple(c)
    return im


def ground():
    """What is fought on, 400 px of it: as it lies there, and trodden down."""
    seen, trod = _peak()
    im = Image.new('RGBA', ((RIGHT - LEFT) * 2, FOOT))
    px = im.load()
    for y in range(FOOT):
        for x in range(LEFT, RIGHT):
            px[x - LEFT, y] = (*seen[x, y], 255)
            px[x - LEFT + RIGHT - LEFT, y] = (*trod.get((x, y), seen[x, y]), 255)
    return im


NIGHT_STONE = ((38, 34, 62), (66, 64, 104), (98, 100, 146), (134, 138, 182), (176, 182, 216))


def caps(k):
    """A column of the temple as the night has it, snow on its broken top and heaped at its foot, where there it is grass that grows."""
    im = Image.open(out('sprites', 'arena', f'column-{"ab"[k]}.png')).convert('RGBA')
    px, res = im.load(), Image.new('RGBA', im.size)
    dpx = res.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a:                                       # (five tones of it are enough by night)
                dpx[x, y] = (*NIGHT_STONE[min(4, (r + g + b) * 5 // 768)], 255)
    for x in range(im.width):
        y = next((y for y in range(im.height) if px[x, y][3]), None)
        if y is None or y > 24:
            continue
        deep = 3 + round(1.1 + 1.2 * math.sin(x * 1.1 + k))
        for q in range(deep + 1):
            if y + q < im.height and px[x, y + q][3]:
                dpx[x, y + q] = (*NIGHT['0' if q < deep - 1 and x < im.width * .6 else '9' if q < deep else '6'], 255)
    for x in range(im.width):                           # (all of the grass has to be under it)
        green = [y for y in range(im.height) if px[x, y][3] and px[x, y][1] > px[x, y][2] + 24 and px[x, y][1] > px[x, y][0]]
        u = (x + .5 - im.width / 2) / (im.width / 2)
        top = round(26.4 + 2.6 * u * u + .9 * math.sin(x * .9 + 2 * k))
        for y in range(min([top] + green), im.height):
            if px[x, y][3] or y >= top:
                if y == im.height - 1 and abs(u) > .8:
                    continue
                dpx[x, y] = (*NIGHT['0' if y <= top + 1 and u < .3 else '9' if y < im.height - 2 else '8'], 255)
    return res


def guard(i, right):
    """Thorga under the blow that was meant for Lio: her own stance (sprites/companions/thorga.png), and her shield over her head, in both hands."""
    im = Image.open(out('sprites', 'companions', 'thorga.png')).convert('RGBA').crop((64, 9 * 56, 128, 10 * 56))
    px = im.load()
    for y in range(20, 44):                             # (as she carries it, one sees only its edge)
        for x in range(8, 27):
            r, g, b, a = px[x, y]
            if a and (b > r + 20 or x < 24 and y > 27):
                px[x, y] = (0, 0, 0, 0)
    res = Image.new('RGBA', (64, 56))
    low = i                                             # (it is heavy: she gives by a pixel)
    res.alpha_composite(im, (0, low))
    dpx = res.load()
    line, skin, light, cuff = (24, 28, 52), (104, 126, 104), (142, 164, 136), (232, 238, 246)
    for x0, x1 in ((24, 22), (40, 42)):                 # her arms, up beside her head
        for y in range(15 + low, 32 + low):
            x = round(x0 + (x1 - x0) * (32 + low - y) / 17)
            for k, c in ((-2, line), (-1, cuff if y > 28 + low else light), (0, cuff if y > 28 + low else skin), (1, line)):
                dpx[x + k, y] = (*c, 255)
    cx, cy, w, h = 32, 12.5 + low, 13.5, 6.2
    for y in range(56):
        for x in range(64):
            u, v = (x + .5 - cx) / w, (y + .5 - cy - (x + .5 - cx) * .06) / h
            d = math.hypot(u, v)
            if d > 1.12:
                if d < 1.7 and v > 0 and math.hypot(u, v - .34) < 1.1:     # its edge, from below
                    dpx[x, y] = (*((66, 106, 168) if math.hypot(u, v - .34) < .98 else line), 255)
                continue
            if d > .97:
                c = line
            elif d > .76:
                c = (240, 252, 255) if u + v < .1 else (156, 206, 240)
            elif d > .58:
                c = (66, 106, 168)
            elif d > .27:
                c = (156, 210, 244) if u + v < .15 else (112, 166, 218)
            else:
                c = (246, 253, 255) if u + v < 0 else (180, 220, 246)
            dpx[x, y] = (*c, 255)
    return res.transpose(Image.FLIP_LEFT_RIGHT) if right else res


ROWS = {
    'dial': [[(dial, j * 8 + i) for i in range(8)] for j in range(2)], 'feet': [[(feet, k, i) for i in range(4)] for k in range(8)], 'ring': [[(ring, i) for i in range(8)]],
    'flare': [[(flare, k, g, i) for g in (0, 1) for i in range(3)] for k in range(16)], 'slash': [[(slash, k, g, i) for g in (0, 1) for i in range(3)] for k in range(16)],
    'wave': [[(wave, k, 0, i) for i in range(6)] for k in range(5)], 'dawn': [[(wave, k, 1, i) for i in range(6)] for k in range(5)], 'blaze': [[(blaze, g, i) for i in range(6)] for g in (0, 1)],
    'sun': [[(sun, g, i) for i in range(8)] for g in (0, 1)], 'flame': [[(flame, g, i) for i in range(6)] for g in (0, 1)],
    'clang': [[(clang, i) for i in range(6)]], 'page': [[(page, k, i) for i in range(8)] for k in range(4)], 'word': [[(word, ch, t) for ch in LETTERS] for t in (0, 1)],
    'glow': [[(glow, v, a, i) for a, n in (('walk', 8), ('lunge_windup', 3)) for i in range(n)] for v in WAYS], 'beacon': [[(beacon, i) for i in range(4)]], 'snow': [[(ground,)]], 'peak': [[(peak,)]], 'caps': [[(caps, k) for k in range(2)]],
    'guard': [[(guard, i, r) for i in range(2)] for r in (False, True)],
}


def _one(job):
    try:
        return job[0](*job[1:])
    except SystemExit as e:
        return f'{job[0].__name__}{job[1:]}: {e}'


def build(names=None):
    jobs = [(name, j, i, job) for name in names or ROWS for j, row in enumerate(ROWS[name]) for i, job in enumerate(row)]
    jobs.sort(key=lambda q: q[0] not in ('snow', 'glow'))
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
        where = out('sprites', 'enemies', f'black-knight-{name}.png')
        im.save(where, optimize=True)
        print('wrote', where, im.size, os.path.getsize(where) // 1024, 'KB')


if __name__ == '__main__':
    build(sys.argv[1:])
