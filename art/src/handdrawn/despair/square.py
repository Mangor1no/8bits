"""The square before Concord's shut doors, as Aldric remembers it (despair-floor.png). In the middle lies the sun of Concord, and the flagstones lie in rings round it. The doors are shut, the shutters
are closed, nobody sits on the benches, and the trees beside the square have lost their leaves. Wide as every arena is (lib/wide.py), and in the fights' measures: x = 120 is the middle, and the houses
stand on the square at FOOT.

It is painted once, in eight tones, 0 to 7 (and the sky over the roofs in four of its own), and then coloured six times: LIGHTS. The game takes each pixel from the picture whose light falls there.
"""
import math
from functools import lru_cache

from PIL import Image

from lib.trees import bare, mess, near
from lib.wide import BAYER, HIGH, WIDE, X0, Y0, darker

TAU = math.tau
FOOT = 34                                           # the row where the houses stand on the square
MID = 120, 166                                      # the middle of the sun that is laid into it
KERB = -75, 315                                     # where the pavements beside it begin, a step higher
STEPS = 307                                         # and where stairs lead down from it
LIGHTS = [((8, 7, 16), (11, 10, 22), (14, 12, 28), (18, 15, 35), (22, 19, 42), (27, 23, 50), (33, 29, 59), (41, 37, 71)),                                         # the night
          ((13, 10, 22), (22, 16, 31), (32, 22, 40), (43, 30, 49), (55, 39, 57), (69, 49, 66), (85, 62, 76), (104, 78, 86)),                                      # the rim of the light
          ((28, 19, 32), (45, 31, 42), (64, 45, 51), (82, 59, 60), (102, 75, 70), (124, 94, 81), (150, 117, 94), (182, 148, 114)),                              # in the light
          ((46, 30, 36), (72, 49, 47), (99, 70, 59), (125, 91, 70), (151, 114, 82), (178, 140, 97), (206, 170, 119), (234, 204, 150)),                         # right beside the lantern
          ((22, 20, 38), (36, 34, 58), (52, 50, 82), (70, 68, 106), (90, 88, 130), (113, 111, 155), (141, 139, 182), (176, 174, 210)),                            # the other light
          ((52, 42, 62), (76, 64, 84), (102, 88, 104), (130, 112, 122), (158, 138, 140), (185, 163, 154), (210, 189, 170), (236, 217, 192))]                      # the morning
DARK_SKY = (7, 6, 14), (9, 8, 19), (12, 10, 24), (16, 13, 31), (58, 52, 86)                                                                                        # from above down to the roofs; and a star
SKIES = [DARK_SKY, DARK_SKY, DARK_SKY, DARK_SKY, ((20, 19, 36), (28, 26, 50), (38, 36, 66), (50, 48, 84), (120, 116, 160)), ((132, 112, 146), (172, 138, 154), (212, 166, 160), (238, 198, 174), (212, 166, 160))]


def clamp(v, lo, hi):
    return lo if v < lo else hi if v > hi else v


# ---- the ground
def sun(x, y):
    """The sun of Concord in the middle: six rays. (whether that is stone of the sun, 0 to 1 how far out; or None)"""
    dx, dy = x + .5 - MID[0], 2 * (y + .5 - MID[1])
    d, a = math.hypot(dx, dy), math.degrees(math.atan2(dy, dx))
    if d < 21:
        return 1, d
    off = abs((a + 90 + 30 + 360) % 60 - 30)
    return (2, d) if 26 < d < 60 and math.radians(off) * d < 9.4 * (1 - (d - 26) / 36) else (0, d)


def stone(x, y):
    """The tone of the square there. Its flagstones lie in rings round the sun."""
    dx, dy = x + .5 - MID[0], 2 * (y + .5 - MID[1])
    what, d = sun(x, y)
    a = math.atan2(dy, dx)
    if d < 64:
        rim = any(sun(x + i, y + j)[0] != what for i, j in ((1, 0), (0, 1)))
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


def pavement(x, y):
    """Beside the square: slabs, a step higher."""
    e = KERB[0] - 1 - x if x < MID[0] else x - KERB[1]
    if e < 7:                                       # its edge: long stones
        if (y + 11 + (4 if x > 0 else 0)) % 26 == 0:
            return 1
        return (6 if x < MID[0] else 4) if e < 1 else 1 if e == 6 else 5 if e < 4 else 4
    row = (y + 400) // 14
    off = x + 700 + 15 * (row % 2) + 4 * (row % 3)
    u, v, m = off % 30, (y + 400) % 14, mess(row, off // 30, 5)
    if u == 0 or v == 0:
        return 1
    if m > .93 and abs((u - 15) - (v - 7) * (1.9 if m > .965 else -1.6)) < 1:                                          # a crack
        return 1
    return clamp(2 + (m > .3) + (m > .74) + (v == 1 or u == 1) - (v > 11) - (mess(x // 2, y, 9) > .97), 1, 5)


def ground(x, y):
    if y >= STEPS:                                  # stairs, down into the town
        v = (y - STEPS) % 9
        if x < KERB[0] - 7 or x >= KERB[1] + 7 or y - STEPS > 45:
            return pavement(x, y)
        joint = (x + 700 + 17 * ((y - STEPS) // 9 % 2)) % 38 == 0
        return 6 if v == 0 else 1 if joint else 4 if v < 4 else 0 if v == 4 else 2
    if KERB[0] <= x < KERB[1]:
        t = stone(x, y)
        low = 2 if x == KERB[0] or y < FOOT + 2 else 1 if x < KERB[0] + 3 or y < FOOT + 4 or x >= KERB[1] - 1 else 0                                   # the shade at the foot of the houses, and of the step
        return max(0, t - low)
    return max(0, pavement(x, y) - (2 if y < FOOT + 2 else 1 if y < FOOT + 4 else 0))


# ---- the houses. All of them are shut
FRONTS = [(-284, -236, 'w'), (-236, -188, 's'), (-188, -140, 'w'), (-140, -92, 'd'), (-92, -48, 'a'), (-48, 0, 's'), (0, 44, 'w'), (44, 92, 'd'), (92, 148, 'g'), (148, 196, 'd'), (196, 240, 'w'), (240, 288, 'd'),
          (288, 332, 'a'), (332, 380, 's'), (380, 424, 'w'), (424, 472, 'd'), (472, 524, 'w')]
RIDGES = {-284: -34, -236: -28, -188: -40, -140: -30, -92: -22, -48: -36, 0: -30, 44: -41, 148: -36, 196: -27, 240: -39, 288: -24, 332: -34, 380: -41, 424: -30, 472: -36}                         # how high each roof goes
ROOFS = {-284: 'row', -236: 'row', -188: 'row', -140: 'gable', -92: 'hip', -48: 'row', 0: 'row', 44: 'hip', 148: 'hip', 196: 'row', 240: 'gable', 288: 'hip', 332: 'row', 380: 'row', 424: 'gable', 472: 'row'}      # row: it goes on over the next house
CHIMNEYS = [(-176, 9, -46), (-20, 8, -45), (62, 9, -47), (178, 8, -45), (262, 9, -46), (404, 8, -47), (-256, 9, -44), (446, 8, -42)]


def front(x, y):
    """The tone of the houses there, from their eaves down."""
    x0, x1, kind = next(q for q in FRONTS if q[0] <= x < q[1])
    u, mid = x - x0, (x0 + x1) / 2
    a = abs(x + .5 - mid)
    if y >= FOOT - 3:                               # a step along all of them
        return 5 if y == FOOT - 3 else 3 if y == FOOT - 2 else 1
    if x in (x0, x1 - 1):
        return 0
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
    if y < 4:
        return 1 if y == 3 else 3 if (x // 5 + y // 2) % 2 else 2                                 # the eaves
    if kind == 'a':                                 # an archway into a lane, and its gate is locked
        arch = 14.5 if y > 15 else 14.5 * math.sqrt(max(0, 1 - ((15 - y) / 10.5) ** 2))
        if a < arch:
            return 5 if int(a) % 4 == 2 or y in (17, 27) else 4 if y in (18, 28) else 0
        if a < arch + 4:
            return 5 if int(y * .7 + a * .7) % 5 else 1
        return 1 if y % 8 == 0 or (x + 7 * (y // 8 % 2)) % 14 == 0 else 3 if mess(x // 14, y // 8) > .5 else 4
    if kind == 's':                                 # a shop: a broad shutter, and a sign over it
        if a < 17 and 14 < y < 28:
            return 5 if a > 16 or y in (15, 27) else 1 if y % 3 == 0 else 3 if y % 3 == 1 else 2
        if a < 12 and 6 < y < 13:
            return 6 if y == 7 else 1 if a > 11 or y == 12 else 2 if (int(x) % 5 == 0 or abs(y - 9.5) > 2) else 5
        if y == 28 and a < 18:
            return 6
        return 1 if (y in (13, 14) and a > 17) or abs(u - 23.5) in (22, 21) else 4 if mess(x // 6, y // 3, x0) > .35 else 3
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


def roof(x, y):
    """Over their eaves: tiles, row over row; and over the great door a gable with the sun of Concord in it. (None: the sky)"""
    x0, x1, kind = next(q for q in FRONTS if q[0] <= x < q[1])
    mid = (x0 + x1) / 2
    a = abs(x + .5 - mid)
    if kind == 'g':
        half = (y + 47) * .68
        if a < half:
            if half - a < 2.4:
                return 6 if x < mid else 5
            if half - a < 4:
                return 1
            d = math.hypot(x + .5 - mid, y + 11.5)
            if d < 12.5:
                ray = abs((math.degrees(math.atan2(y + 11.5, x + .5 - mid)) + 120 + 360) % 60 - 30)
                return 5 if d > 11.2 else 1 if d > 10 else 5 if d < 3.6 else 1 if d < 4.8 else 4 if math.radians(ray) * d < 2.5 * (1 - (d - 4.8) / 6) else 0
            return 1 if y % 8 == 0 or (x + 7 * (y // 8 % 2)) % 14 == 0 else 3 if mess(x // 14, y // 8) > .45 else 2
    # the roofs beside it end behind the gable
    if kind == 'g':
        x0, x1 = (44, 100) if x < mid else (140, 196)
    top = RIDGES[x0 if x0 in RIDGES else 44 if x < mid else 148]
    how = ROOFS.get(x0 if x0 in ROOFS else 44 if x < mid else 148, 'hip')
    slant = (4 - y) * (.3 if how == 'hip' else 0)
    if y < top or not x0 + slant - 2 <= x < x1 - slant + 2:
        return None
    if how == 'gable':                              # beams and plaster, up to its point
        half = (y + 46) * .56
        if a >= half:
            return None
        if half - a < 3.2:
            return (5 if x < mid else 4) if half - a > 1.4 else 1
        if half - a < 4.4 or abs(y + 6) < 1:
            return 1
        if a < 5 and -20 < y < -8:                  # a small window up there, and that is shut, too
            return 5 if a > 4 or y in (-19, -9) else 1 if a < .6 or y % 3 == 0 else 3
        return 2 if a < 1 or abs(a - (y + 26) * .8) < .9 else 4 if mess(x // 5, y // 4, x0) > .4 else 3
    if y < top + 2:
        return 5 if y == top and (x // 6) % 5 else 2
    r = (y - top) // 5
    v, u = (y - top) % 5, (x + 700 + 3 * (r % 2)) % 7
    if x < x0 + slant or x >= x1 - slant:           # its edge
        return 1
    if v == 4 and 1 < u < 6 or v == 3 and u in (1, 6) or u == 0:                                  # each tile ends round
        return 0 if v >= 3 else 1
    m = mess(r, (x + 700 + 3 * (r % 2)) // 7, 3)
    return clamp(1 + (m > .25) + (m > .8) + (v < 2 and u < 4), 1, 4)


# ---- what stands beside the square
class Square:
    """The tones, place by place; -1 to -5 is the sky."""
    def __init__(self):
        self.at = [[0] * WIDE for _ in range(HIGH)]
        for y in range(Y0, Y0 + HIGH):
            for x in range(X0, X0 + WIDE):
                if y >= FOOT:
                    t = ground(x, y)
                else:
                    t = front(x, y) if y >= 4 else roof(x, y)
                    if t is None:
                        k = (y + 48) / 46 + (BAYER[(y % 8) * 8 + x % 8] / 64 - .5) * .3 + .08 * math.sin(x * .023 + 2 * math.sin(x * .011))
                        t = -5 if mess(x, y, 77) > .9955 and y < -20 else -1 - clamp(int(k * 4), 0, 3)
                self.at[y - Y0][x - X0] = t
        for x, w, top in CHIMNEYS:
            self.chimney(x, w, top)
        for it, _ in sorted(STANDS, key=lambda q: q[1]):
            it(self)
        for x, y in LEAVES:                         # what has fallen off them
            self.p(x, y, 5)
            self.p(x + 1, y + (mess(x, y) > .5), 4)

    def p(self, x, y, t):
        x, y = near(x), near(y)
        if X0 <= x < X0 + WIDE and Y0 <= y < Y0 + HIGH:
            self.at[y - Y0][x - X0] = t

    def darkens(self, x, y, by=1):
        x, y = near(x), near(y)
        if X0 <= x < X0 + WIDE and FOOT <= y < Y0 + HIGH:
            self.at[y - Y0][x - X0] = max(0, self.at[y - Y0][x - X0] - by)

    def shade(self, cx, foot, half, deep=3):
        for y in range(foot - deep, foot + deep + 1):
            for x in range(cx - half, cx + half + 5):
                if math.hypot((x - cx - 2) / (half + 2), (y - foot) / deep) < 1:
                    self.darkens(x, y, 2)

    def chimney(self, x0, w, top):
        for y in range(top, 0):
            for x in range(x0, x0 + w):
                u = x - x0
                if y > top + 9 and (roof(x, y) is not None and y > top + 14):
                    continue
                t = 5 if y == top else 3 if y < top + 3 else 1 if (y - top) % 5 == 0 or (u + 3 * ((y - top) // 5 % 2)) % 6 == 5 else 3 if u < w // 2 else 2
                self.p(x + (0 if y > top + 2 else 0), y, t)

    def lamp(self, x, foot):
        """A lamp post. Nobody has lit it."""
        self.shade(x, foot, 6, 3)
        for y in range(foot - 41, foot + 1):
            half = 4 if y > foot - 3 else 3 if y > foot - 7 or foot - 31 < y < foot - 28 else 2 if y > foot - 12 else 1
            for a in range(-half, half + 1):
                self.p(x + a, y, 0 if a == half else 4 if a == -half else 2 if a < 1 else 1)
        glass = ['.01222110.'] + ['.02632110.', '.03621110.', '.02211110.', '.01211110.', '..0111100.', '..0111100.']
        for j, r in enumerate(['.....4.....', '....421....', '...42211...', '..4222111..', '.422222111.', '.000000000.', *glass, '..4222110..', '...42110...', '....421....']):
            for a, ch in enumerate(r):
                if ch != '.':
                    self.p(x - 5 + a, foot - 56 + j, int(ch))

    def bench(self, cx, foot, w=30):
        """Nobody sits there."""
        self.shade(cx, foot, w // 2, 3)
        for x in range(w):
            for y, t in ((-15, 5), (-14, 3), (-13, 0), (-11, 4), (-10, 3), (-9, 0), (-7, 6), (-6, 5), (-5, 4), (-4, 1)):
                if y > -9 or 0 < x < w - 1:
                    self.p(cx - w // 2 + x, foot + y, t if (x + 3 * y) % 11 or t < 3 else t - 1)
        for x in (2, w - 5):                        # its iron feet
            for y in range(-15, 1):
                for a in range(3):
                    if y > -4 or y < -7:
                        self.p(cx - w // 2 + x + a, foot + y, 3 if a == 0 else 1 if a == 1 else 0)
            for a in range(-1, 5):
                self.p(cx - w // 2 + x + a, foot + 1, 0)

    def tree(self, cx, foot, high=78, seed=1):
        """A tree in a ring of stones, and it has no leaves."""
        for y in range(foot - 8, foot + 9):
            for x in range(cx - 21, cx + 22):
                e = math.hypot((x + .5 - cx) / 20, (y + .5 - foot) / 7.4)
                if e < 1:
                    q = math.degrees(math.atan2((y - foot) * 2.7, x - cx)) % 360
                    self.p(x, y, (1 if q % 30 < 4 else 5 if y < foot or x < cx - 8 else 4) if e > .74 else 0 if e > .66 else 1 if (x * 3 + y * 5) % 7 else 2)
        bare(self.p, cx, foot, high, seed)


STANDS = [(lambda s, a=a: s.tree(*a), a[1]) for a in ((-122, 112, 82, 3), (362, 112, 82, 8), (-126, 204, 84, 5), (366, 204, 84, 12), (-120, 296, 80, 14), (360, 296, 80, 21),
                                                       (-202, 158, 80, 7), (442, 158, 80, 17), (-206, 250, 82, 11), (446, 250, 82, 2), (-198, 340, 80, 19), (438, 340, 80, 24))]
STANDS += [(lambda s, a=a: s.bench(*a), a[1]) for a in ((-164, 132), (404, 132), (-164, 226), (404, 226), (-164, 316), (404, 316))]
STANDS += [(lambda s, a=a: s.lamp(*a), a[1]) for a in ((-91, 74), (331, 74), (-91, 176), (331, 176), (-91, 278), (331, 278))]
LEAVES = [(x, y) for x, y in ((near(-280 + 800 * mess(i, 5, 2)), near(FOOT + 14 + 300 * mess(i, 2, 9))) for i in range(300)) if (x < -62 or x > 300) or mess(x, y, 3) > .82]


@lru_cache(None)
def square():
    return Square()


def picture(k):
    """All of it in the light `k`."""
    im = Image.new('RGBA', (WIDE, HIGH))
    px, at = im.load(), square().at
    for j in range(HIGH):
        for i in range(WIDE):
            t, x, y = at[j][i], i + X0, j + Y0
            c = SKIES[k][-1 - t] if t < 0 else LIGHTS[k][t]
            c = darker(c, x, y, side=205, over=66 if y < FOOT else 54, first=0)
            px[i, j] = (*c[:3], 255)
    return im
