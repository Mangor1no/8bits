"""What there is besides Elise and Mae in the fight with the Shadows of Despair. From art/src:

    python3 -m handdrawn.despair.things [sheet ...]        writes art/sprites/enemies/despair-<sheet>.png

    floor     the square before Concord's shut doors, 240 x 304, six times, one below the other: each stone in the tones of the night, of the rim of the light, of the light, of right beside the
              lantern, of the light when it has turned grey-violet, and of the morning. The game takes each pixel from the one whose light falls there (page: dsLays; game: lamplight.gdshader)
    folk      the people of the town, five of them (a bowler, a straw hat, a basket, a shawl and stick, a boy with a cap), eight rows each, the way they face from the right clockwise:
              3 come up out of the floor, 2 stand, 4 walk, 4 go up in smoke because somebody looks them in the face
    lantern   4 it burns, 4 it slides and rocks, 2 it is low, 1 it is out, 4 it burns grey-violet, 2 that low
    hand      three hands of smoke: 2 come up, 3 feel about, 1 closes, 1 goes down
    moth      eight rows, the way it flies: 2
    glow      a bit of light that comes back: 4
    puff      a blow goes through her as through smoke: 5
    slash     his one swing, at the end: 6
    page      a torn page: 4 it comes down, 1 it lies there
    word      the letters of what is said, three rows: theirs, his in gold, and the Book's, dark ink with a light round it
"""
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor

from PIL import Image

from builders.common import out
from handdrawn.blackknight.things import LETTERS
from lib.pen import Canvas, Part, compose, flat, ribbon
from lib.plate import Frame, along, look, ring, turned, unit

from .drawing import APRON, CLOTH, HAIR, LEAST, SKIN, TAU, Eye, ball, embers, face, hose, loft, rod, spot, vanish
from .palette import DARK, PAL
from .skeleton import DEPTH, Pose, clamp, joint, near
from .views import VIEWS

RIM = 14                                            # px of canvas round a cell, so that the pen has room at its edges
WIDE, HIGH = 240, 304                               # the arena
FOOT = 34                                           # the row where the houses stand on the square
WAYS = ['side', 'down-side', 'down', 'down-side-left', 'side-left', 'up-side-left', 'up', 'up-side']                                                              # from the right, clockwise
MORE = {'!': (122, 58, 30), '@': (214, 128, 44), '$': (250, 194, 88), '%': (255, 240, 178), '0': (255, 255, 255),                                                 # light
        'P': (34, 30, 44), 'Q': (62, 56, 74), 'R': (104, 98, 116), 'S': (156, 150, 164), 'T': (212, 208, 214),                                                    # iron
        'L': (74, 44, 34), 'M': (128, 80, 42), 'N': (188, 132, 62), 'O': (238, 194, 110),                                                                         # brass
        '4': (62, 56, 100), '5': (106, 98, 158), '6': (164, 156, 208), '7': (222, 218, 242),                                                                      # the other light: grey-violet
        '8': (120, 98, 78), '9': (184, 158, 122), 'U': (226, 208, 170)}                                                                                           # old paper
INK = {**PAL, **MORE}
DIM = {**DARK, 'O': 'M', 'N': 'L', 'M': 'P', 'L': 'o', 'T': 'R', 'S': 'Q', 'R': 'P', 'Q': 'o', 'P': 'o', '%': '@', '$': '!', '@': '!', '!': 'o', '7': '5', '6': '4', '5': 'P', '4': 'o', 'U': '8', '9': '8', '8': 'o'}


# ---- canvases
def room(w, h, x, y):
    return Canvas(w + 2 * RIM, h + 2 * RIM, x + RIM, y + RIM)


def cell(cv, parts, least=(), cut=False):
    parts = [p for p in parts if p.mask.getbbox()]
    im = flat(compose(parts, DIM, least=least), INK) if parts else Image.new('RGBA', (cv.w, cv.h))
    x0, y0, x1, y1 = im.getbbox() or (RIM, RIM, RIM, RIM)
    if not cut and (min(x0, y0) < RIM or x1 > cv.w - RIM or y1 > cv.h - RIM):
        raise SystemExit(f'it is cut off: {x0 - RIM, y0 - RIM, x1 - RIM, y1 - RIM} in {cv.w - 2 * RIM, cv.h - 2 * RIM}')
    return im.crop((RIM, RIM, cv.w - RIM, cv.h - RIM))


def put(im, x, y, ch):
    x, y = near(x), near(y)
    if 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((x, y), (*INK[ch], 255))


def stamp(im, lines, x, y):
    for j, row in enumerate(lines):
        for i, ch in enumerate(row):
            if ch not in '. ':
                put(im, x + i, y + j, ch)


def mess(*n):
    """A number from 0 to 1 that belongs to these."""
    q = 0
    for v in n:
        q = (q * 73 + int(v) * 179 + 41) % 10007
    return (q * q % 9973) / 9973


# ---- the square
MID = 120, 166                                      # the middle of the sun that is laid into it
LIGHTS = [((8, 7, 16), (11, 10, 22), (14, 12, 28), (18, 15, 35), (22, 19, 42), (27, 23, 50), (33, 29, 59), (41, 37, 71)),                                         # the night
          ((13, 10, 22), (22, 16, 31), (32, 22, 40), (43, 30, 49), (55, 39, 57), (69, 49, 66), (85, 62, 76), (104, 78, 86)),                                      # the rim of the light
          ((28, 19, 32), (45, 31, 42), (64, 45, 51), (82, 59, 60), (102, 75, 70), (124, 94, 81), (150, 117, 94), (182, 148, 114)),                              # in the light
          ((46, 30, 36), (72, 49, 47), (99, 70, 59), (125, 91, 70), (151, 114, 82), (178, 140, 97), (206, 170, 119), (234, 204, 150)),                         # right beside the lantern
          ((22, 20, 38), (36, 34, 58), (52, 50, 82), (70, 68, 106), (90, 88, 130), (113, 111, 155), (141, 139, 182), (176, 174, 210)),                            # the other light
          ((52, 42, 62), (76, 64, 84), (102, 88, 104), (130, 112, 122), (158, 138, 140), (185, 163, 154), (210, 189, 170), (236, 217, 192))]                      # the morning


def sun(x, y):
    """The sun of Concord in the middle: six rays. (whether that is stone of the sun, 0 to 1 how far out; or None)"""
    dx, dy = x + .5 - MID[0], 2 * (y + .5 - MID[1])
    d, a = math.hypot(dx, dy), math.degrees(math.atan2(dy, dx))
    if d < 21:
        return 1, d
    off = abs((a + 90 + 30 + 360) % 60 - 30)
    return (2, d) if 26 < d < 60 and math.radians(off) * d < 9.4 * (1 - (d - 26) / 36) else (0, d)


def stone(x, y):
    """The tone (0 to 7) of the square there. Its flagstones lie in rings round the sun."""
    dx, dy = x + .5 - MID[0], 2 * (y + .5 - MID[1])
    what, d = sun(x, y)
    a = math.atan2(dy, dx)
    if d < 64:
        rim = min(abs(sun(x + i, y + j)[0] - what) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))) if False else any(sun(x + i, y + j)[0] != what for i, j in ((1, 0), (0, 1)))
        if rim or 61.4 < d < 64:
            return 1
        if what == 1:
            k = int(d // 7), int((a + 4) * 3)
            return 0 if d > 20 else (5 + (mess(*k) > .5)) if d % 7 > 1.2 else 3
        if what == 2:
            return 6 if mess(int(d // 9), int(a * 5) + 40) > .3 else 5
        return (3 if mess(int(d // 9), int((a + 4) * 4), 3) > .35 else 2) if d % 9 > 1 else 1
    r = int((d - 64) // 17)
    n = 12 + 5 * r
    u = ((a / TAU + .5 + .37 * r) * n) % 1
    k = int((a / TAU + .5 + .37 * r) * n) % n
    arc = TAU * d / n
    if (d - 64) % 17 < 1.9 or u * arc < 1.5:
        return 1 if mess(r, k, x // 5) > .2 else 0
    q = mess(r, k, 7)
    tone = 2 + (q > .3) + (q > .72)
    if (d - 64) % 17 > 14.6 or (1 - u) * arc < 1.6:  # its edge to the light
        tone += 1
    elif (d - 64) % 17 < 3.6:
        tone -= 1
    if mess(x // 2, y, 5) > .965:                   # worn
        tone -= 1
    if q > .9 and abs(math.sin(x * .31 + y * .43 + 3 * math.sin(x * .11 + q * 9))) < .08:                              # a crack in some
        return 1
    return clamp(tone, 1, 6)


# the fronts of the houses: three doors and four windows, all of them shut
FRONTS = [(0, 44, 'w'), (44, 92, 'd'), (92, 148, 'g'), (148, 196, 'd'), (196, 240, 'w')]


def front(x, y):
    """The tone of the houses there."""
    x0, x1, kind = next(q for q in FRONTS if q[0] <= x < q[1])
    u, mid = x - x0, (x0 + x1) / 2
    a = abs(x + .5 - mid)
    if y >= FOOT - 3:                               # a step along all of them
        return 5 if y == FOOT - 3 else 3 if y == FOOT - 2 else 1
    if x in (x0, x1 - 1):
        return 0
    if y < 4:
        return 1 if y == 3 else 3 if (x // 5 + y // 2) % 2 else 2                                 # the eaves
    if kind == 'g':                                 # the great door of the hall: two leaves, a bar across
        if a < 17 and y > 6 + 9 * (1 - math.sqrt(max(0, 1 - (a / 17.4) ** 2))):
            if a < .8:
                return 0
            if y in (19, 20, 21):
                return (6, 5, 2)[y - 19] if a < 15 else 1
            if y in (11, 29):
                return 5 if int(a) % 4 == 1 else 2
            return 1 if int(a) % 5 == 0 else 3
        if a < 20.5 and y > 3:
            return 5 if int(y * .8 + a * .5) % 5 else 1
        return 1 if y % 8 == 0 or (x + 7 * (y // 8 % 2)) % 14 == 0 else 3 if mess(x // 14, y // 8) > .4 else 4
    if kind == 'd':
        if a < 7.5 and y > 11:                      # a door, and nobody opens
            if a > 6.4 or y == 12:
                return 5
            return 1 if int(x) % 4 == 0 else 2 if (y > 21) == (int(x) % 4 == 2) else 3
        if a < 3 and 6 < y < 10:
            return 2
        for wx in (-15, 15):
            b = abs(x + .5 - mid - wx)
            if b < 5 and 9 < y < 22:
                return 5 if b > 4 or y in (10, 21) else 1 if b < .6 or y % 3 == 0 else 3
        return 1 if (y in (24, 25) or abs(u - 23.5) in (22, 21)) else 4 if mess(x // 6, y // 3, x0) > .35 else 3
    for wx in (-10, 10):                            # windows with their shutters closed
        b = abs(x + .5 - mid - wx)
        if b < 6 and 9 < y < 24:
            return 5 if b > 5 or y in (10, 23) else 1 if b < .6 or y % 3 == 0 else 3
        if b < 7 and y == 24:
            return 6
    return 1 if y % 7 == 0 or (x + 6 * (y // 7 % 2)) % 12 == 0 else 3 if mess(x // 12, y // 7, x0) > .5 else 4


def floor(k):
    im = Image.new('RGBA', (WIDE, HIGH))
    for y in range(HIGH):
        for x in range(WIDE):
            t = front(x, y) if y < FOOT else max(0, stone(x, y) - (2 if y < FOOT + 2 else 1 if y < FOOT + 4 else 0))
            im.putpixel((x, y), (*LIGHTS[k][t], 255))
    return im


# ---- the people of the town
W, H, CX, CY = 48, 72, 24, 60
KINDS = ['bowler', 'straw', 'basket', 'shawl', 'boy']
#             how high: the hem of the coat or dress, the waist, the shoulders, the middle of the head; how broad there; bent
SIZES = {'bowler': (9, 24, 36, 43.4, 5.4, 0), 'straw': (12, 23, 35, 42, 5.2, 0), 'basket': (2, 23, 34, 40.8, 4.8, 0), 'shawl': (2, 19, 28.4, 33.4, 5.2, 20), 'boy': (10, 15, 23, 29.4, 3.9, 0)}
COMES = [dict(sink=32), dict(sink=15), dict(sink=-1.6)]
STANDS = [dict(), dict(up=.7, nod=3)]
WALKS = [dict(step=.125), dict(step=.375), dict(step=.625), dict(step=.875)]
GOES = [dict(eye='wide', lean=-9, nod=-10), dict(eye='wide', lean=-13, nod=-14, gone=.26), dict(eye='lit', lean=-14, nod=-14, gone=.56), dict(eye='lit', lean=-15, nod=-14, gone=.86)]


def person(e, kind, sink=0.0, up=0.0, nod=6.0, step=0.0, eye='shut', lean=3.0, gone=0.0):
    hem, waist, top, brain, broad, bent = SIZES[kind]
    lean += bent
    bob = 1.0 * abs(math.sin(TAU * step)) if step else up
    g = Frame((0, 0, bob - sink))
    snap = (0, 0)
    c = g.turned((0, 0, waist), pitch=lean)
    h = c.turned((.4, 0, brain - waist), pitch=nod - lean * .7)
    child = kind == 'boy'
    legs = kind in ('bowler', 'straw', 'boy')
    if legs:
        for side in (1, -1):
            s = math.sin(TAU * step) * side if step else 0
            a, b = g(0, side * 2.1, hem + 2), g(2.8 * s, side * 2.2, 1.6 + 1.5 * max(0, s) - bob)
            e.lay('legs', rod(e, a, b, ((0, 2.1), (1, 1.8)), snap, n=8), lambda s_: CLOTH(e, s_, -.1, 0))
            e.lay('legs', ball(e, tuple(p + q for p, q in zip(b, (1.1, 0, -.1))), 1.9, snap, 10), lambda s_: 'a' if s_.light < .5 else 'b')
    k = broad
    rows = ((hem, k + (1.0 if legs else 3.4)), (hem + 4, k + (.7 if legs else 2.4)), ((hem + waist) / 2, k + .3), (waist, k - 1), (waist + .1, k - 1))
    skirt = [ring(t, r * .92, r, r * 1.02, n=18) for t, r in rows]
    flow = step or up * .3

    def coat(s):
        a, t = abs(s.a), s.t
        if s.cap:
            return 'a'
        fold = .26 * math.sin(math.radians(s.a) * (5 if legs else 7)) * clamp((waist - t) / 10, 0, 1)
        if kind == 'bowler' and a < 5:
            return 'a'
        if kind == 'basket' and a < 42 and t < waist:
            return APRON(e, s, fold)
        if t < hem + 1.2:
            return 'a' if e.warm(s) < .5 else 'A'
        return CLOTH(e, s, fold)
    e.lay('coat', loft(e, g, skirt, snap), coat)
    trunk = [ring(t, a, b, w, n=18) for t, a, b, w in ((-.4, k - 1, k - 1, k - .8), ((top - waist) * .5, k - .5, k - .7, k), (top - waist - 1.6, k - 1.1, k - 1, k + .5), (top - waist + .8, k - 2.4, k - 2.4, k - 1.6), (top - waist + 2.4, 1.6, 1.6, 1.7))]

    def chest(s):
        a, t = abs(s.a), s.t
        if kind == 'straw' and abs(abs(s.p[1]) - 2.2) < .6:
            return 'a' if e.warm(s) < .4 else 'B'    # braces
        if kind == 'straw':
            return APRON(e, s)
        if kind == 'bowler' and a < 24 and t > 4:
            return 'x' if a > 5 else 'a'
        if kind == 'basket' and (t > top - waist - 5 - 3 * math.cos(math.radians(s.a))):
            return 'x' if t < top - waist - 4 - 3 * math.cos(math.radians(s.a)) else APRON(e, s)                    # a kerchief over her shoulders
        return CLOTH(e, s, .1)
    e.lay('trunk', loft(e, c, trunk, snap), chest)
    long = 6.0 if child else 8.4
    for side in (1, -1):
        s = math.sin(TAU * step) * -side if step else 0
        a = c(0, side * (k + .2), top - waist - 1)
        if kind == 'basket' and side < 0:
            b = c(4.2, -k - 1.6, 4.4)
        elif kind == 'shawl' and side > 0:
            b = g(9.4 + 1.2 * s, k + .8, 14.6)
        else:
            b = g(1.6 + 3.2 * s + c(0, 0, top - waist)[0] * .8, side * (k + 2.2), top - (13.4 if child else 17.4) + .6 * abs(s))
        el, b = joint(a, b, long, long, unit((-.8, side * .5, -.2)))
        name = 'right arm' if side > 0 else 'left arm'
        e.lay(name, rod(e, a, el, ((-.1, 2.1), (1.04, 1.8)), snap, n=8), lambda s_: APRON(e, s_) if kind == 'straw' else CLOTH(e, s_, .06))
        e.lay(name, rod(e, el, b, ((-.04, 1.8), (.84, 1.8)), snap, n=8), lambda s_: APRON(e, s_) if kind == 'straw' else CLOTH(e, s_, .06))
        e.lay(name, ball(e, b, 1.6, snap, 8), lambda s_: SKIN(e, s_, .1))
        if kind == 'basket' and side < 0:
            f = Frame(tuple(p + q for p, q in zip(b, (0, -.6, -5.4))))
            e.lay('basket', loft(e, f, turned((-2.4, 2.6), (2.0, 4.0), (2.6, 4.2), (2.8, 3.2), n=14), snap), lambda s_: 'm' if s_.cap else ('p' if (int(s_.a // 24) + int(s_.t + 9)) % 2 else 'n') if e.warm(s_) < .5 else 'q')
            e.lay('basket', hose(e, [f(0, -3.4, 2), f(0, -2.4, 5.2), f(0, 0, 6.6), f(0, 2.4, 5.2), f(0, 3.4, 2)], [.6] * 5, (1, 0, 0), snap, n=6), lambda s_: 'p')
        if kind == 'shawl' and side > 0:
            e.lay('stick', rod(e, tuple(p + q for p, q in zip(b, (.4, 0, 3))), g(11 + 2 * s, k + 1.4, .4 - bob), ((0, .9), (1, .8)), snap, n=6), lambda s_: 'q' if s_.light > .3 else 'n')
    head(e, kind, h, eye, snap)
    e.lay('trunk', rod(e, c(0, 0, top - waist), h(0, 0, -2), ((0, 1.9), (1, 1.8)), snap), lambda s_: SKIN(e, s_, 0, 1))
    pose = Pose(gone=0.0, flow=.37 * gone)
    if gone:
        pose.gone = gone * .64
        vanish(e, pose)


def head(e, kind, h, eye, snap):
    r = 4.4 if kind == 'boy' else 4.7
    skull = [ring(t, a, b, c, n=18) for t, a, b, c in ((-5, 2, 1.6, 2), (-3.6, 4.1, 3.4, 3.7), (-1, r + .2, r - .1, r - .2), (2, r, r + .1, r - .3), (4.2, r - 1.4, r - 1.2, r - 1.5), (5.6, .8, .8, .8))]
    e.lay('head', loft(e, h, skull, snap), lambda s: 't' if s.light > .3 else 's')
    old = kind == 'shawl'

    def locks(s):
        a, t = abs(s.a), s.t
        if a < (64 if kind != 'basket' else 58) and t < 2.6:
            return None
        if old:
            return CLOTH(e, s, .1)
        if t < -2.6 and kind in ('bowler', 'straw', 'boy'):
            return None
        return HAIR(e, s, .2 * math.sin(s.a * .3 + t))
    o = 1.0 if old else .6
    e.lay('head', loft(e, h, [ring(t, a + o, b + o, c + o, n=20) for t, a, b, c in ((-5.4 if old else -4.2, 2.6, 3.4, 3.2), (-2.6, 4, 4.2, 4.2), (1, r, r + .2, r - .1), (3.8, r - 1, r - .8, r - 1.1), (5.6, .6, .6, .6))], snap), locks)
    if kind == 'bowler':
        hat = turned((2.5, 6.6), (3.0, 7.0), (3.6, 6.6), (3.7, 5.0), (6.6, 4.9), (8.8, 3.6), (9.6, .5), n=20)
        e.lay('hat', loft(e, h, hat, snap), lambda s: 'j' if False else 'a' if 3.6 < s.t < 5 or s.cap == -1 else ('B' if e.warm(s) > .5 else 'bcd'[clamp(int((s.light + .3) * 2.2), 0, 2)]))
    elif kind == 'straw':
        hat = turned((2.4, 8.8), (2.8, 9.2), (3.3, 8.8), (3.5, 5.0), (6.6, 4.6), (7.6, 3.4), (7.9, .5), n=22)
        e.lay('hat', loft(e, h, hat, snap), lambda s: 'm' if s.cap == -1 else 'n' if 3.5 < s.t < 4.7 else ('r' if e.warm(s) > .74 else 'q' if e.warm(s) > .3 or s.light > .8 else 'p') if (round(s.a / 9) + round(s.t)) % 3 else 'n')
    elif kind == 'boy':
        cap = turned((2.2, 5.0), (3.0, 6.2), (4.6, 6.2), (6.2, 4.2), (6.6, .5), n=18)
        e.lay('hat', loft(e, h, cap, snap), lambda s: CLOTH(e, s, .1))
        e.lay('hat', loft(e, h.turned((3.4, 0, 2.6)), turned((-.4, 4.0), (.4, 4.0), (.7, 3.0), n=14), snap), lambda s: 'a' if s.cap == -1 else 'b')
    elif kind == 'basket':
        e.lay('head', ball(e, h(-3.6, 0, 4.8), 2.7, snap, 10), lambda s: HAIR(e, s, .2 * math.sin(s.a * .4)))
    face(e, None, h, snap, eye, 'head', FACES, 1.9, -.6, r - .2, -3.2)


FACES = {'shut': (('H',), ('H',)), 'lit': (('H',), ('H',)), 'wide': (('J', 'I'), ('J', 'I'))}                                  # two coals; and then somebody looks at them


def folk(k, row, i):
    how = (COMES + STANDS + WALKS + GOES)[i]
    cv = room(W, H, CX, CY)
    v = VIEWS[WAYS[row]]
    e = Eye(cv, v)
    e.lamp = v.lamp((-1, 0, -.12))
    person(e, KINDS[k], **how)
    parts = e.parts(['legs', 'coat', 'trunk', 'left arm', 'right arm', 'stick', 'basket', 'head', 'hat'])
    return cell(cv, list(parts.values()), least=LEAST)


# ---- the lantern
def six(t, r, dent=0.0):
    return [(r * (1 - .3 * dent * (i == 0)) * math.cos(TAU * (i + .5) / 6), r * (1 - .3 * dent * (i == 0)) * math.sin(TAU * (i + .5) / 6), t + 1.4 * dent * (i == 0)) for i in range(6)]


def lantern(i):
    """The lantern of the family: six panes under a roof of brass, one corner of it dented."""
    cv = room(24, 28, 12, 23)
    violet = i >= 11
    n = i % 4 if i < 8 else (i - 11) % 4
    tilt = (0, 0, 0, 0, -13, -4, 12, 4)[i] if i < 8 else 0
    size = 1.0 if i < 8 or 11 <= i < 15 else 0 if i == 10 else .46
    beat = TAU * n / 4
    e = Eye(cv, VIEWS['down'])
    f = Frame().turned((0, 0, 0), roll=tilt)
    f = Frame(f.way(0, 0, 0) if not tilt else (0, -.14 * tilt * .4, 0), f.f, f.r, f.u)
    snap = (0, 0)
    x0, z0 = e.v.at(*f(0, 0, 3.2))
    tall, late = 7.0 * size, -.13 * tilt
    hot, warm_, glass, dark = ('7', '6', '5', '4') if violet else ('%', '$', '@', '!')

    def pane(q, s):
        edge = min((s.a - 30) % 60, 60 - (s.a - 30) % 60)
        if s.cap:
            return 'M'
        if edge < 7:
            return 'N' if s.light > .3 else 'M'
        if not size:
            return 'c' if s.light > .5 else 'b'
        x, y = q[0] + .5 - x0, q[1] + .5 - z0
        k = y / tall
        if 0 <= k < 1:
            mid = (.8 * math.sin(beat + 3 * k) + late) * k
            d = abs(x - mid) - 2.3 * math.sin(math.pi * min(1, .2 + k) ** .8) ** .8 * (1 - .2 * k)
            if d < 0:
                return hot if d < -.8 else warm_
        return glass if math.hypot(x, y - 2.4) < 5.6 * size else dark
    seen = look(e.v, f, [six(2.2, 3.7), six(9.4, 3.5)], DEPTH, snap, hard=True)
    e.lay('lantern', seen, {q: pane(q, s) for q, s in seen.items()})
    brass = 'LMNO'
    for rings in ([six(0, 3.4), six(.6, 4.5), six(2.2, 4.4), six(2.4, 3.6)], [six(9.1, 5.3, 1), six(10.1, 5.1, 1), six(12.4, 2.5), six(13.4, 1.4), six(14.2, 1.4)]):
        e.lay('lantern', look(e.v, f, rings, DEPTH, snap, hard=True), lambda s: brass[clamp(int((s.light + .25) * 2.6), 0, 3)])
    x, z = e.v.at(*f(0, 0, 14.2))
    p = Part(cv, 'ring', edge='o')                  # the ring one carries it by
    p.fill(ribbon([(x - 1.8, z + .2), (x - 2.2, z + 2.2), (x, z + 3.8), (x + 2.2, z + 2.2), (x + 1.8, z + .2)], [1.2] * 5), brass[2])
    return cell(cv, [p, *e.parts(['lantern']).values()])


# ---- hands of smoke
def hand(k, i):
    """It comes up out of the floor, feels about, closes, and goes down."""
    cv = room(26, 40, 13, 35)
    e = Eye(cv, VIEWS['down'])
    e.lamp = 0, -1, 0
    up = (.42, .8, 1, 1, 1, .92, .4)[i]
    shut = (.9, .4, .06, -.06, .1, 1, .8)[i]
    lean = ((-3, 0, 4, 1, -4, 0, 2), (2, 0, -5, -2, 3, 0, -2), (0, 2, 3, 6, 1, 2, 0))[k][i]
    side = (1, -1, 1)[k]
    tall = (19, 22, 16)[k] * up
    snap = (0, 0)
    sway = lean * .5
    pts = [(0, 0, -3), (.4, -sway * .1, tall * .35), (.2, -sway * .5, tall * .7), (0, -sway, tall)]
    e.lay('hand', hose(e, pts, [3.6, 2.4, 1.8, 1.6], (0, 1, 0), snap, n=10), lambda s: '2' if s.t < .22 else 'abcd'[clamp(int((s.light + .3) * 2.6), 0, 3)] if s.t < .9 else 'c')
    palm = Frame((0, -sway, tall + 2.0)).turned((0, 0, 0), roll=-lean * 2.4)
    e.lay('hand', loft(e, palm, turned((-2.4, 1.4), (-.8, 2.6), (1.4, 2.7), (2.6, 2.0), (3, .6), n=12), snap), lambda s: 'cde'[clamp(int((s.light + .2) * 2.2), 0, 2)])
    for j, (at, out_, long) in enumerate(((-2.0, -20, 5.0), (-.7, -7, 6.2), (.7, 6, 6.4), (1.9, 19, 5.4), (2.5 * side, 58 * side, 4.2))):
        a = palm(0, at, 2.2 if j < 4 else -.4)
        t = math.radians(out_ * (1 - .5 * max(0, shut)) + 5 * math.sin(i * 2.1 + j))
        b = tuple(p + long * .55 * q for p, q in zip(a, palm.way(.1 + .3 * shut, math.sin(t), math.cos(t))))
        c = tuple(p + long * .55 * q for p, q in zip(b, palm.way(.3 + 1.2 * shut, math.sin(t) * (1 - shut), math.cos(t) * (1 - 1.7 * max(0, shut)))))
        e.lay('hand', hose(e, [a, b, c], [1.1, 1.0, .6], (1, 0, 0), snap, n=6), lambda s: 'f' if s.t > .62 else 'e' if s.light > .3 else 'd')
    parts = list(e.parts(['hand']).values())
    pool = Part(cv, 'pool', edge=None)
    w = 5.4 * (1 if i < 6 else 1.2)
    pool.fill([(-w, -.6), (-w * .5, 1.2), (w * .5, 1.2), (w, -.4), (w * .4, -2), (-w * .5, -2)], '1')
    return cell(cv, [pool, *parts])


# ---- moths: they turn their backs to the light, and so they fly round it
MOTHS = {0: ([['..dd...', '.ceed..', 'bcddxz.', '.ceed..', '..dd...'], ['.......', '..cd...', 'bbddxz.', '..cd...', '.......']]),
         1: ([['..ce...', '.ceed..', 'dcddd..', '.ddbxz.', '...b.y.'], ['.......', '..cd...', '.cddb..', '..bbxz.', '.....y.']]),
         2: ([['cd...dc', 'eed.dee', '.edbde.', '..bxb..', '...z...'], ['.......', '.cd.dc.', '.ddbdd.', '..bxb..', '...z...']])}


def moth(row, i):
    im = Image.new('RGBA', (11, 11))
    d = row % 8
    base = {0: 0, 1: 1, 2: 2, 3: 1, 4: 0, 5: 1, 6: 2, 7: 1}[d]
    lines = MOTHS[base][i]
    if d in (3, 4, 5):
        lines = [r[::-1] for r in lines]
    if d in (5, 6, 7):
        lines = lines[::-1]
    stamp(im, lines, 2, 3)
    return im


GLOWS = [['..$..', '.$%$.', '$%0%$', '.$%$.', '..$..'], ['.....', '.@$@.', '.$%$.', '.@$@.', '.....'], ['..@..', '..$..', '@$%$@', '..$..', '..@..'], ['.....', '..$..', '.$%$.', '..$..', '.....']]


def glow(i):
    im = Image.new('RGBA', (9, 9))
    stamp(im, GLOWS[i], 2, 2)
    return im


def puff(i):
    """Smoke that a blow has gone through: it opens, and closes again behind it."""
    im = Image.new('RGBA', (32, 26))
    k = i / 4
    for y in range(26):
        for x in range(32):
            dx, dy = x + .5 - 16, (y + .5 - 13) * 1.25
            d, a = math.hypot(dx, dy), math.atan2(dy, dx)
            r = 5 + 9.4 * k ** .7 + 1.8 * math.sin(3 * a + 1 + 2 * k) + 1.1 * math.sin(5 * a - 3 * k)
            hole = r * (.1 + .8 * k ** 1.4) + 1.2 * math.sin(4 * a + 2) - .6
            if hole < d < r:
                e = (r - d) / max(1, r - hole)
                put(im, x, y, 'fedc'[clamp(int(e * 2.2 + 1.6 * k + (dy > 3)), 0, 3)])
    return im


def slash(i):
    """One swing: a half-moon of grey-violet light across the whole square. 240 x 150."""
    im = Image.new('RGBA', (WIDE, 150))
    lead, tail_ = ((-.1, -.5), (.35, -.4), (.86, -.2), (1.2, .22), (1.2, .62), (1.2, .92))[i]
    for y in range(150):
        for x in range(WIDE):
            dx, dy = (x + .5 - 120) / 126, (y + .5 - 14) / 118
            d, a = math.hypot(dx, dy), math.atan2(dy, dx) / math.pi
            u = 1 - a                               # from the left (0) under it to the right (1)
            if dy < 0 or not tail_ < u < lead or d > 1:
                continue
            k = math.sin(math.pi * clamp((u - tail_) / max(.01, lead - tail_), 0, 1)) ** .7 * math.sin(math.pi * clamp(u, 0, 1)) ** .5
            e = (1 - d) / max(.02, .3 * k)
            if e < 1:
                put(im, x, y, '0' if e < .34 else '7' if e < .55 else '6' if e < .76 else '5' if e < .9 else '4')
    return im


PAGES = [['.....8....', '...89U8...', '..9UU9U8..', '.8U9UUU9..', '..9UU9U8..', '...8UUU9..', '....89U...', '......8...'], ['..........', '.89UUU98..', '8UU9U9UU9.', '9U9UU9UUU8', '.89UUU9U9.', '...8899...'],
         ['...8......', '..8U98....', '..9UUU98..', '.8U9U9UU8.', '..9UU9U9..', '...89UU8..', '.....89...'], ['..........', '..889988..', '.9UU9UUU9.', '8U9UU9U9U8', '.8UUU9UU9.', '..899988..'],
         ['..........', '...8UUU98.', '..8U9U9U9.', '.8UU9UU98.', '8U9U9U98..', '.89UU98...', '..8898....']]


def page(i):
    im = Image.new('RGBA', (14, 12))
    stamp(im, PAGES[i], 2, 2)
    px, dots = im.load(), []
    for y in range(12):                             # its line
        for x in range(14):
            if not px[x, y][3] and any(0 <= x + a < 14 and 0 <= y + b < 12 and px[x + a, y + b][3] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                dots.append((x, y))
    for x, y in dots:
        put(im, x, y, 'o')
    return im


ABC = {**LETTERS, 'M': ['#...#', '##.##', '#.#.#', '#.#.#', '#...#', '#...#', '#...#'], 'V': ['#...#', '#...#', '#...#', '.#.#.', '.#.#.', '..#..', '..#..'], "'": ['#', '#', '.', '.', '.', '.', '.']}
SAID = "ABCDEFGHIKLMNOPRSTUVWY.,?'"
TONES = [((226, 218, 246), (160, 146, 206), (18, 12, 32)), ((255, 240, 196), (255, 206, 110), (30, 14, 20)), ((26, 16, 40), (26, 16, 40), (206, 198, 238))]        # above, below, round it


def word(row, i):
    im = Image.new('RGBA', (12, 14))
    px, (high, low, edge) = im.load(), TONES[row]
    got = {(2 + x, 3 + y) for y, line in enumerate(ABC[SAID[i]]) for x, c in enumerate(line) if c == '#'}
    for x, y in got:
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                if (x + a, y + b) not in got:
                    px[x + a, y + b] = (*edge, 255)
    for x, y in got:
        px[x, y] = (*(high if y < 6 else low), 255)
    return im


ROWS = {'floor': [[(floor, k)] for k in range(6)],
        'folk': [[(folk, k, r, i) for i in range(13)] for k in range(5) for r in range(8)],
        'lantern': [[(lantern, i) for i in range(17)]],
        'hand': [[(hand, k, i) for i in range(7)] for k in range(3)],
        'moth': [[(moth, r, i) for i in range(2)] for r in range(8)],
        'glow': [[(glow, i) for i in range(4)]],
        'puff': [[(puff, i) for i in range(5)]],
        'slash': [[(slash, i)] for i in range(6)],
        'page': [[(page, i) for i in range(5)]],
        'word': [[(word, r, i) for i in range(len(SAID))] for r in range(3)]}


def _one(job):
    try:
        return job[0](*job[1:])
    except SystemExit as e:
        return f'{job[0].__name__}{job[1:]}: {e}'


def build(names=None):
    jobs = [(name, j, i, job) for name in names or ROWS for j, row in enumerate(ROWS[name]) for i, job in enumerate(row)]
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
        where = out('sprites', 'enemies', f'despair-{name}.png')
        im.save(where, optimize=True)
        print('wrote', where, im.size, os.path.getsize(where) // 1024, 'KB')


if __name__ == '__main__':
    build(sys.argv[1:])
