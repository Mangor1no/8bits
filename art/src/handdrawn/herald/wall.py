"""The wall of Wickhaven in the siege, as wide as every arena is (lib/wide.py) and in the fights' measures: x = 120 is the middle, and Lio walks as far as one sees. Two pictures, for the black army stands
between them: the sky with the sun out, and the wall itself, with nothing where one looks out over it.

The parapet has a gap every 40 px, and in any of them a ladder may come up; two gaps are a stretch, and the six in the middle are the six races'. A step runs along it for whoever defends it. On it, before the
merlons between two stretches, stands what Wickhaven has carried up: lanterns, barrels, sacks, a kettle of soup. The wall-walk of old stone before it is bare, from one edge of the picture to the other. Below it
one sees the roofs of the town.
"""
import math

from PIL import Image

from handdrawn.colossus.drawing import mess
from lib.wide import FOOT, HIGH, LEFT, NIGHT, RIGHT, WIDE, X0, Y0, darker, into_night

BAY, FIRST, MANY = 80, -120, 6                      # a stretch, where the first one begins, and so many of them (the wall goes on beyond them just the same)
GAPS = (11, 29), (51, 69)                           # the two gaps in each: their middles are 20 px to either side of its middle
TOP, SILL, UNDER, STEP = 46, 60, 74, 90             # the merlons begin, the gaps begin, the parapet's foot, the edge of the step
DOWN = 76                                           # so far down the sky is painted
TAU = math.tau
SKY = (13, 10, 28), (19, 14, 38), (28, 18, 50), (42, 24, 62), (64, 31, 70), (94, 40, 74), (130, 54, 74), (170, 76, 76), (208, 112, 84)
STONE = (24, 22, 38), (35, 33, 54), (46, 43, 68), (59, 55, 84), (76, 71, 104), (100, 93, 128)
FLOOR = (30, 28, 47), (39, 37, 60), (45, 43, 68), (50, 48, 75), (58, 55, 84), (70, 67, 98)
ROSE = (128, 72, 96), (182, 104, 104)               # the light of the horizon on its edges
MOSS = (38, 45, 63), (45, 56, 71)
WOOD = (17, 13, 26), (46, 33, 48), (68, 49, 62), (94, 69, 77), (124, 93, 92), (158, 122, 110)
CLOTH = (17, 14, 28), (62, 55, 78), (86, 77, 101), (112, 101, 122), (142, 130, 146)
IRON = (13, 11, 25), (38, 36, 60), (60, 60, 92), (92, 94, 128), (136, 142, 174)
EMBER, LAMP, GLOW = (206, 72, 34), (255, 214, 132), (246, 160, 78)
TILES = (15, 12, 26), (26, 22, 44), (34, 29, 56), (44, 38, 70), (58, 50, 88)


def noise(x, y, big, seed=5):
    """Soft hills from 0 to 1, so big."""
    x, y = x / big, y / big
    i, j = math.floor(x), math.floor(y)
    u, v = x - i, y - j
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    a, b, c, d = (mess(i + p + 400, j + q + 400, seed) for q in (0, 1) for p in (0, 1))
    return (a * (1 - u) + b * u) * (1 - v) + (c * (1 - u) + d * u) * v


# ---- the sky, and what stands on the horizon
def engine(px, x, foot, high, wide, kind):
    """What they have brought: 0 a tower on wheels, 1 a stone-thrower, 2 a tent, 3 a banner. Black against the evening."""
    ink, rim = (15, 11, 27), (60, 29, 58)

    def put(a, b, c=ink):
        if X0 <= a < X0 + WIDE and Y0 <= b < DOWN:
            px[a - X0, b - Y0] = c
    if kind == 0:
        for b in range(high):
            w = wide / 2 * (1 - .22 * b / high)
            for a in range(math.floor(-w), math.ceil(w) + 1):
                put(x + a, foot - b, rim if a == math.floor(-w) and b % 3 else ink)
        for a in range(-wide // 2, wide // 2 + 1):   # its roof
            if a % 3:
                put(x + a, foot - high)
        put(x - 1, foot - high + 4, EMBER)
        put(x + 1, foot - high // 2 - 1, EMBER)
    elif kind == 1:
        for i in range(high):
            for s in (-1, 1):
                put(x + round(s * (high - i) * .36), foot - i)
        for i in range(-high // 2, high):           # its arm
            a, b = x + round(i * .8), foot - high + round(-i * .55)
            put(a, b)
            put(a, b + 1)
        for a in range(-2, 3):
            for b in range(4):
                put(x - round(high * .4) + a, foot - high + round(high * .28) + b)
    elif kind == 2:
        for b in range(high):
            w = wide / 2 * (1 - b / high) ** .8
            for a in range(math.floor(-w), math.ceil(w) + 1):
                put(x + a, foot - b, rim if a == math.floor(-w) else ink)
    else:
        for b in range(high):
            put(x, foot - b)
        for a in range(1, 8):
            for b in range(5 - (a > 5)):
                put(x + a, foot - high + b + (a // 3) % 2, (72, 26, 50) if b and a < 7 else ink)


def sky():
    """800 x 124: evening all round the horizon, at noon, and in the middle of it the sun that is out. A camp as wide as the land."""
    im = Image.new('RGB', (WIDE, DOWN - Y0), SKY[0])
    px = im.load()
    for y in range(Y0, DOWN):
        for x in range(X0, X0 + WIDE):
            k = max(0, y - 6) / 46 * 8.6 + .5 * ((x + y) % 2) - 1.2 * noise(x, y * 3, 34) * (y > 14)
            px[x - X0, y - Y0] = SKY[max(0, min(8, int(k)))]
    for n in range(210):                            # stars, the more the higher up
        x, y = X0 + int(mess(n, 1) * WIDE), Y0 + int(mess(n, 2) ** 1.15 * (24 - Y0))
        if math.hypot(x - 120, y - 14) > 18:
            px[x - X0, y - Y0] = (150, 144, 196) if mess(n, 3) > .6 else (92, 84, 142) if mess(n, 3) > .25 else (58, 50, 98)
    for y in range(-12, 13):                        # the black sun
        for x in range(-12, 13):
            r, at = math.hypot(x, y), (120 + x - X0, 14 + y - Y0)
            if r < 6.6:
                px[at] = (6, 4, 14)
            elif r < 7.8:
                px[at] = (255, 246, 226) if x * .5 - y * .8 > -4 else (222, 190, 200)
            elif r < 9.2 and (x + y) % 2 == 0:
                px[at] = (138, 92, 128)
    hills = [5 + 5 * noise(x + 400, 3, 50) + 2 * noise(x, 9, 11) for x in range(X0, X0 + WIDE)]
    for x, high, wide, kind in ((-262, 30, 13, 0), (-226, 15, 0, 1), (-196, 11, 18, 2), (-161, 34, 15, 0), (-128, 20, 0, 3), (-104, 12, 20, 2), (-70, 15, 0, 1), (-34, 28, 12, 0), (-8, 10, 16, 2), (28, 23, 0, 3), (62, 24, 11, 0),
                                (176, 25, 11, 0), (206, 15, 0, 1), (238, 11, 18, 2), (262, 33, 14, 0), (292, 22, 0, 3), (322, 12, 20, 2), (352, 17, 0, 1), (388, 35, 15, 0), (424, 11, 17, 2), (448, 21, 0, 3), (480, 29, 13, 0), (508, 15, 0, 1)):
        engine(px, x, 50, high, wide, kind)
    for x in range(X0, X0 + WIDE):                  # hills, and Dawnlight Meadow in the dark
        h = hills[x - X0]
        for y in range(int(52 - h), DOWN):
            px[x - X0, y - Y0] = (22, 14, 34) if y < 53 - h else (15, 11, 27)
    for n in range(46):                             # their fires
        x = X0 + int(mess(n, 21) * WIDE)
        px[x - X0, 47 + int(3 * mess(n, 22)) - Y0] = EMBER if n % 3 else GLOW
    return into_night(im, over=70.0)


# ---- the wall-walk
SLABS = []                                          # its rows: where each begins, how high it is
at_, n_ = STEP, 0
while at_ < FOOT:
    h_ = 13 + int(4 * mess(n_, 71))
    SLABS.append((at_, h_, n_))
    at_, n_ = at_ + h_, n_ + 1


def joints(n):
    """Where the slabs of that row begin, one after another."""
    out, left, i = [], X0 - int(26 * mess(n, 72)), 0
    while left < X0 + WIDE:
        w = 20 + int(17 * mess(n * 31 + i, 73))
        out.append((left, w, i))
        left, i = left + w, i + 1
    return out


JOINTS = {n: {x: q for q in joints(n) for x in range(q[0], q[0] + q[1])} for _, _, n in SLABS}


def floor(x, y):
    at, h, n = next(q for q in SLABS if q[0] <= y < q[0] + q[1])
    left, w, i = JOINTS[n][x]
    u, v = x - left, y - at
    worn = noise(x, y * 1.5, 7, 9)
    if u == 0 or v == 0:                            # the joints
        return MOSS[0] if noise(x, y, 18, 4) > .66 else FLOOR[0]
    tone = 1 + int(2.6 * mess(n * 17 + i, 74))
    if v == 1 or u == 1:                            # light on the edge it turns to the horizon
        tone += 1
    elif v == h - 1 or u == w - 1:
        tone -= 1
    if worn > .8:
        tone -= 1
    if mess(n * 13 + i, 75) > .9:                   # one is cracked
        c = u - (w * .3 + v * .8 + 2.2 * math.sin(v * .9))
        if abs(c) < .7:
            return FLOOR[0]
    grown = .55 * noise(x, y, 24, 4) + .45 * noise(x, y, 7, 14)
    if grown > .72 and v < h - 1:
        return MOSS[grown > .79]
    return FLOOR[max(1, min(5, tone))]


def gap_at(x):
    """Whether one looks out there, and if not, whether it is the lit (1) or the dark side (-1) of a merlon."""
    u = (x - FIRST) % BAY
    if any(a <= u < b for a, b in GAPS):
        return True, 0
    return False, 1 if any(b <= u < b + 2 for a, b in GAPS) else -1 if any(a - 2 <= u < a for a, b in GAPS) else 0


def masonry(x, y, top, tone=2):
    """Courses of stone, from there on down."""
    v = y - top
    row = v // 7
    u = (x + (row % 2) * 9 + 1800) % 18
    t = tone + (mess((x + (row % 2) * 9 + 1800) // 18, row + 9, 3) > .5)
    return tone - 1 if v % 7 == 0 or u == 0 else t + 1 if v % 7 == 1 else t


# ---- what Wickhaven has carried up there
def shape(px, x0, y0, w, h, inside, tone, edge=None):
    """Paints whatever `inside` says, with a dark line round it."""
    got = {(x, y) for x in range(w) for y in range(h) if inside(x, y)}
    for x, y in got:
        px[x0 + x, y0 + y] = tone(x, y)
    for x, y in got:
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + a, y + b) not in got:
                px.setdefault((x0 + x + a, y0 + y + b), edge or WOOD[0])
                if (x0 + x + a, y0 + y + b) in px and edge is None:
                    px[x0 + x + a, y0 + y + b] = WOOD[0]


def barrel(px, x, foot):
    def in_(a, b):
        return abs(a - 8.5) <= 7.2 + 1.3 * math.sin(math.pi * (b + 1) / 22)

    def tone(a, b):
        if b in (4, 5, 15, 16):
            return IRON[3 if a < 6 else 2 if a < 13 else 1]
        k = (4, 4, 3, 3, 3, 2, 2, 2, 1)[min(8, a // 2)]
        return WOOD[max(1, k - (a % 4 == 0))] if b > 1 else WOOD[4 if a < 12 else 3]
    shape(px, x - 8, foot - 21, 18, 22, in_, tone)
    for a in range(-5, 7):                          # its lid
        px[x + a, foot - 20] = WOOD[3]


def crate(px, x, foot, w=20, h=17):
    def tone(a, b):
        rim = a < 3 or a >= w - 3 or b < 3 or b >= h - 3
        cross = abs(a / w - b / h) < .09
        k = 4 if rim else 3 if cross else 2
        if b == 0 or a == 0:
            k += 1
        if a in (3, w - 4) or b in (3, h - 4) or a == w - 1:
            k -= 1 if rim or a == w - 1 else 1
        return WOOD[max(1, min(5, k))]
    shape(px, x - w // 2, foot - h + 1, w, h, lambda a, b: True, tone)
    for a in range(1, w - 1):                       # and its top, seen from above
        for b in range(1, 6):
            px[x - w // 2 + a + b // 3, foot - h + 1 - b] = WOOD[4 if b < 5 else 5] if a % 5 else WOOD[2]
    for a in range(w):
        px[x - w // 2 + a + 1, foot - h - 5] = WOOD[0]


def sack(px, x, foot, w=17, h=11, seed=1):
    def in_(a, b):                                  # it sags, and its bottom lies flat
        u, v = (a - w / 2 + .5) / (w / 2), (b + .5) / h
        return abs(u) ** 2.6 + abs((v - .56) / .5) ** 2.4 <= 1

    def tone(a, b):
        k = 3.7 - 1.5 * a / w - 1.9 * (b / h) ** 1.6
        if a in (w // 2 + seed % 3, w // 2 + 4 + seed % 2) and 2 < b < h - 3 - seed % 3:                              # a fold or two
            k -= 1
        return CLOTH[max(1, min(4, round(k)))]
    shape(px, x - w // 2, foot - h + 1, w, h + 1, in_, tone, CLOTH[0])
    for a in range(4, w - 4, 2):                    # its seam
        px[x - w // 2 + a, foot - h + 3] = CLOTH[1]


def sacks(px, x, foot):
    for a, b, s in ((-9, -9, 1), (8, -9, 2), (0, -1, 3), (-15, 0, 4), (15, 0, 5)):
        sack(px, x + a, foot + b, 17, 11, s)


def post(px, x, foot, lit):
    """A lantern on a pole."""
    for b in range(38):
        for w, k in ((-1, 0), (0, 4), (1, 2), (2, 0)):
            px[x + w, foot - b] = WOOD[k]
    for a in range(-4, 6):
        for b in range(12):
            rim = a in (-4, 5) or b in (0, 11)
            px[x + a, foot - 49 + b] = IRON[0] if rim else LAMP if 0 <= a < 3 and 3 < b < 10 else GLOW if b > 2 else IRON[2]
            if not rim and b > 2:
                lit.add((x + a, foot - 49 + b))
    for a in range(-3, 5):
        px[x + a, foot - 50] = IRON[3 if a < 1 else 2]
    px[x, foot - 51] = px[x + 1, foot - 51] = IRON[1]


def kettle(px, x, foot, lit):
    """Somebody has thought of the soup."""
    for s in (-1, 1):
        for b in range(30):
            for w in range(2):
                px[x + round(s * (15 - b * .4)) + w, foot - b] = WOOD[3 if s < 0 else 2]
    for a in range(-5, 6):
        px[x + a, foot - 30] = WOOD[4]
    shape(px, x - 11, foot - 20, 23, 15, lambda a, b: abs(a - 11) <= 11 * min(1, (1 - (b / 15.5) ** 3) ** .5), lambda a, b: IRON[3 if a < 5 and b > 2 else 2 if a < 15 else 1], IRON[0])
    for a in range(-9, 10):                         # what is in it
        px[x + a, foot - 20] = (196, 132, 84) if abs(a) < 8 else IRON[1]
        px[x + a, foot - 19] = (168, 104, 72) if abs(a) < 8 else IRON[1]
    for a in range(-10, 11):                        # and the fire under it
        h = 4.4 * (1 - (a / 11) ** 2) + 1.6 * math.sin(a * 1.9)
        for b in range(max(0, round(h)) + 1):
            c = (EMBER, GLOW, LAMP)[min(2, int((h - b) / 1.8))]
            px[x + a, foot - b] = c
            lit.add((x + a, foot - b))


def things(lit):
    """What stands on the step, before the merlons between two stretches. (Where they come up there is nothing, and in the middle of a stretch is the place of those who hold it.)"""
    px = {}
    for x in (-284, -124, 36, 356, 516):
        post(px, x, 88, lit)
    crate(px, -270, 89, 18, 15)
    barrel(px, -203, 89)
    sack(px, -190, 89, 15, 10, 2)
    sack(px, -111, 89, 16, 11, 4)
    crate(px, -44, 89, 19, 15)
    sack(px, -29, 89, 14, 10, 5)
    barrel(px, 48, 89)
    for a, b, k in ((112, 89, 1), (127, 89, 2), (119, 82, 3)):
        sack(px, a, b, 16, 11, k)
    kettle(px, 200, 88, lit)
    barrel(px, 274, 89)
    crate(px, 289, 89, 16, 13)
    sack(px, 368, 89, 16, 11, 7)
    barrel(px, 434, 89)
    barrel(px, 449, 90)
    return px


# ---- the town, below
def roofs(x, y):
    """What one sees of it from up here: tiles, ridges, a chimney; and somebody has a light on."""
    row = 0 if y < 326 else 1
    foot, high = (326, 20) if row == 0 else (354, 28)
    u = x + 700 + row * 37
    house, left = 0, 0
    while True:
        w = 38 + int(30 * mess(house, row, 91))
        if left <= u < left + w:
            break
        left, house = left + w, house + 1
    a, up = u - left, foot - y
    ridge = high - 5 - int(5 * mess(house, row, 92))
    chimney = 8 + int((w - 20) * mess(house, row, 93))
    if chimney <= a < chimney + 5 and ridge - 3 <= up < ridge + 6:
        return TILES[4 if a == chimney else 0 if up == ridge + 5 else 2]
    if up > ridge or a == 0 or a == w - 1:
        return TILES[0]
    if up == ridge:
        return TILES[4]
    if mess(house, row, 94) > .55 and abs(a - w * .6) < 3 and 4 < up < 10:                                            # a window under the roof
        return LAMP if abs(a - w * .6) < 2 and 5 < up < 9 else TILES[0]
    return TILES[1 + ((a + (up // 3) * 2) % 5 != 0) + (up % 3 == 2) - (up % 3 == 0)]


def wall():
    im = Image.new('RGBA', (WIDE, HIGH))
    px = im.load()
    lit = set()
    stands = things(lit)
    for x in range(X0, X0 + WIDE):
        gap, side = gap_at(x)
        top = SILL if gap else TOP
        for y in range(max(top, Y0), Y0 + HIGH):
            if y < UNDER:                         # the parapet: courses of stone
                tone = masonry(x, y, TOP)
                if side and y < SILL:
                    tone = 4 if side > 0 else 1
                c = STONE[max(0, min(5, tone))]
                if y == top:
                    c = ROSE[0] if gap else ROSE[1]
                elif y == top + 1:
                    c = STONE[4] if gap else STONE[5]
                elif y >= UNDER - 2:
                    c = STONE[0]
            elif y < STEP:                          # the step that they stand on
                v = y - UNDER
                u = (x + 306) % 30
                tone = 3 if v > 1 else 1
                if u == 0:
                    tone = 1
                elif u == 1 or v == STEP - UNDER - 4:
                    tone = 4
                if noise(x, y, 6, 2) > .72:
                    tone -= 1
                if v >= STEP - UNDER - 3:
                    tone = 1 if v < STEP - UNDER - 1 else 0
                c = STONE[tone]
            elif y < FOOT:
                c = floor(x, y)
                if y < STEP + 5:                    # in the shade of the step
                    c = tuple(int(a * (.62 + .07 * (y - STEP))) for a in c)
                if y > FOOT - 7:                    # and the edge towards the town
                    c = STONE[(3, 4, 2, 2, 1, 1, 0)[y - FOOT + 7]] if (x + 291) % 26 else STONE[0]
            else:
                c = roofs(x, y)
            px[x - X0, y - Y0] = (*c, 255)
    for (x, y), c in stands.items():
        for a in range(3):                          # their shade on the step
            q = x + a - X0, y + 1 - Y0
            if y >= UNDER + 2 and (x + a, y + 1) not in stands and 0 <= q[0] < WIDE and y + 1 < STEP - 1:
                px[q] = (*(int(v * .62) for v in px[q][:3]), 255)
    for (x, y), c in stands.items():
        if 0 <= x - X0 < WIDE and 0 <= y - Y0 < HIGH:
            px[x - X0, y - Y0] = (*c, 255)
    into_night(im, keep=lambda x, y: (x, y) in lit)
    return im


if __name__ == '__main__':
    import sys
    o = Image.new('RGBA', (WIDE, HIGH), (*NIGHT, 255))
    o.paste(sky(), (0, 0))
    o.alpha_composite(wall())
    k = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    o.resize((WIDE * k, HIGH * k), 0).save(sys.argv[1])
    print(LEFT, RIGHT, o.size)
