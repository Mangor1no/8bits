"""The place of chapter 26: "The armies hold a ring of six lights against the dark. Lio walks into the middle." (docs/script/arc-9-once-and-for-all.md) A great place of pale flagstones, laid in rings, and it goes on to both sides as
far as one can see (lib/wide.py). In it lies a circle of silver, on which the six lamps stand, and an inlaid line runs to each of them from the middle. Behind it is the dome of the Heart of Night, and on both sides of that the six armies,
row behind row, each with its own light. At the very end the dome opens (dome), and there he sits and waits."""
import bisect
import functools
import math
import os
import random

from PIL import Image

from builders.common import ROOT
from handdrawn.hollow.road import BAYER, noise
from lib.wide import HIGH, WIDE, X0, Y0

MID = 120, 190
FLAT = .62
LAMPS = ((-30, 190), (270, 190), (45, 112), (45, 268), (195, 268), (195, 112))                                      # ember, frost, conch, hearth, lantern, star (Bargain.LAMPS)
LIGHT = ((255, 150, 72), (134, 212, 244), (111, 232, 212), (255, 184, 112), (255, 214, 110), (230, 240, 255))
STONE = ((15, 12, 27), (31, 26, 50), (43, 37, 67), (55, 48, 83), (67, 59, 99), (80, 71, 116), (99, 89, 138), (134, 123, 174))
SILVER = ((52, 54, 80), (98, 104, 136), (158, 164, 190), (214, 220, 234))
VOID = ((7, 5, 14), (11, 8, 21), (16, 12, 30), (24, 18, 44))
RINGS = 0, 34, 41, 72, 107, 144, 151, 184, 218, 252, 287, 322, 358, 394, 430, 468, 506, 544                                 # over the ground: where one ring of stones ends. The second is of silver, and the sixth: there the lamps stand
DOME = 120, 86, 148, 84                             # its middle on the ground, and how far it reaches
UPPER = -40, 280                                    # so much of the picture, from its top down to y 92, the dome's drawings show
LAND = 31                                           # from there on down it is hills, and not sky
XS, YS = range(X0, X0 + WIDE), range(Y0, Y0 + HIGH)


def over(x, y):
    return x + .5 - MID[0], (y + .5 - MID[1]) / FLAT


def edge(x):
    """The place ends there, at its upper side: a kerb of long stones, and it bends as a very great circle does."""
    return round(85.4 + 5 * ((x - 120) / 400) ** 2)


@functools.lru_cache(None)
def _cuts(k):
    """Where the stones of a ring part, in degrees."""
    rnd = random.Random(260 + k)
    many = max(6, round(math.tau * (RINGS[k] + RINGS[k + 1]) / 2 / 33))
    at = [360 * i / many + rnd.uniform(-.16, .16) * 360 / many + 11 * k for i in range(many)]
    return sorted(a % 360 for a in at)


@functools.lru_cache(None)
def stone(x, y):
    """Which one lies there: (ring, number), or None beyond the edge."""
    if y < edge(x) + 5:
        return None
    u, v = over(x, y)
    r = math.hypot(u, v)
    k = bisect.bisect_right(RINGS, r) - 1
    if k in (0, 1, 5):
        return k, 0
    a = math.degrees(math.atan2(v, u)) % 360
    return k, bisect.bisect_right(_cuts(k), a) % len(_cuts(k))


def dark(x, y):
    """How far a place is inside the dome (over 0: in it)."""
    return 1 - math.hypot((x + .5 - DOME[0]) / DOME[2], (y + .5 - DOME[1]) / DOME[3])


def inlay(x, y):
    """The lines of silver: how far one is, over the ground, from the nearest that runs from the middle to a lamp; and which one that is."""
    u, v = over(x, y)
    best = 99, 0
    for i, (lx, ly) in enumerate(LAMPS):
        a, b = lx - MID[0], (ly - MID[1]) / FLAT
        far = math.hypot(a, b)
        t = (u * a + v * b) / far
        if 41 < t < 145:
            d = abs(u * b - v * a) / far
            best = min(best, (d, i))
    return best


# ---- those who have come
KINDS = ('beast', 3, -400, -128), ('sea', 2, -128, -80), ('dwarf', 0, -80, 60), ('elf', 5, 180, 318), ('human', 4, 318, 366), ('orc', 1, 366, 700)                  # who stands where, and whose light it is


def army(x):
    return next((kind, lamp) for kind, lamp, a, b in KINDS if a <= x < b or a == 180 and 60 <= x < b)


def shine(x):
    """The light of those who stand there, on the sky: where two armies meet, one colour runs over into the other."""
    mids = [(-215, 3), (-104, 2), (-57, 0), (296, 5), (342, 4), (420, 1)]
    if x <= mids[0][0] or x >= mids[-1][0]:
        return LIGHT[mids[0 if x < 120 else -1][1]]
    (a, i), (b, j) = next((p, q) for p, q in zip(mids, mids[1:]) if p[0] <= x < q[0])
    f = (x - a) / (b - a)
    return tuple(p + (q - p) * f for p, q in zip(LIGHT[i], LIGHT[j]))


def pure(c):
    return tuple(max(0, v - .62 * min(c)) for v in c)


def folk(put, x, y, kind, seed, lamp=None, tone=2):
    """One of them, a shape in the dark: orcs have horns, elves are tall, dwarves are broad, and so on."""
    rnd = random.Random(seed)
    body, rim, deep = (((23, 18, 43), (56, 45, 96), (12, 9, 25)), ((29, 23, 54), (78, 63, 128), (14, 11, 29)), ((36, 29, 66), (102, 85, 158), (17, 13, 34)))[tone - 1]
    high, wide = {'orc': (14, 4), 'dwarf': (9, 4), 'elf': (15, 2), 'human': (12, 3), 'sea': (12, 3), 'beast': (13, 3)}[kind]

    def dot(a, b, c):
        put(x + a, y - b, c)
    for b in range(0, high - 4):
        half = wide - (b > high - 6) - (b < 1)
        for a in range(-half, half + 1):
            dot(a, b, rim if a == -half and b > 1 else deep if b < 2 else body)
    for b in range(high - 4, high):
        for a in range(-2, 2):
            if not (b == high - 1 and a == -2):
                dot(a, b, rim if a == -2 or b == high - 1 else body)
    if kind == 'orc':
        for a in (-3, 2):
            dot(a, high - 1, rim)
            dot(a - (a < 0) + (a > 0), high, rim)
    elif kind == 'elf':
        dot(-3, high - 3, rim)
        for b in range(1, high + 2):                # with a bow
            dot(3 + (2 < b < high - 1), b, rim)
    elif kind == 'human':
        for b in range(0, high + 5):                # a spear
            dot(4, b, rim if b < high + 3 else (120, 112, 160))
    elif kind == 'beast':
        dot(-2, high, rim)
        dot(1, high, rim)
    elif kind == 'sea':
        for b in range(high - 2, high + 2):
            dot(0, b, rim)
    elif kind == 'dwarf':
        dot(-1, high, rim)
        for a in range(3, 6):
            dot(a, high - 2 + (a == 4), rim)
    if rnd.random() < .12:                          # a banner, in the colour of their light; it has two tails, and the wind is in it
        dye = [tuple(round(max(0, v - .5 * min(LIGHT[army(x)[1]])) * k + w * .55) for v, w in zip(LIGHT[army(x)[1]], body)) for k in (.24, .36, .52)]
        for b in range(high, high + 17):
            dot(-4, b, rim)
        for j in range(7):
            for a in range(11 - max(0, 4 - abs(j - 3))):
                wave = (0, 0, 1, 1, 1, 0, 0, -1, -1, 0, 0)[a]
                dot(a - 3, high + 16 - j + wave, dye[2 if j == 0 or a in (2, 3) and j < 6 else 0 if j == 6 or a in (6, 7) else 1])
    if lamp:
        glow, big = lamp
        for a in range(-8, 9):
            for b in range(-7, 8):
                d = math.hypot(a, b * 1.1)
                if d < 7.6 and (1 - d / 7.6) * (.85 if big else .6) > (BAYER[(y - b) % 4][(x + a) % 4] + .5) / 16:
                    put(x + wide + a, y - 5 - b, tuple(round(c * .34) for c in glow), True)
        for a, b in ((0, 0), (1, 0), (0, 1), (1, 1)) + (((0, 2), (1, 2)) if big else ()):
            dot(wide + a, 5 + b, glow)
        dot(wide, 5, (255, 255, 246))


def hosts(px, light):
    """They stand in rows, up the slopes beside the dome, as far as one can see: far off there are only their lights."""
    def put(x, y, c, brighter=False):
        if x in XS and y in YS and y < edge(x) and dark(x, y) < -.012:
            px[x, y] = tuple(max(o, v) for o, v in zip(px[x, y], c)) if brighter else c
    rnd, n = random.Random(9), 0
    for y in range(LAND + 1, 50, 3):                # heads, and a light here and there
        for x in range(X0 - 2 + y % 4, X0 + WIDE, 4):
            at, up = x + rnd.choice((-1, 0, 0, 1)), y + rnd.choice((0, 0, 1))
            n += 1
            for a, b, c in ((0, 0, 0), (1, 0, 0), (0, 1, 1), (1, 1, 1), (-1, 2, 2), (0, 2, 2), (1, 2, 2), (2, 2, 2)):
                put(at + a, up + b, ((38, 30, 66), (24, 19, 45), (17, 13, 33))[c])
            if n * 7 % 5 < 2 and (n + light) % 7:
                put(at + 2, up + 1, tuple(round(v * (.62 + .1 * (y > 40))) for v in LIGHT[army(at)[1]]))
    for y in (54, 60, 66):                          # smaller ones
        for x in range(X0 - 3 + y % 7, X0 + WIDE, 7):
            at, up, near = x + rnd.choice((-1, 0, 1)), y + rnd.choice((0, 0, 1)), army(x)
            n += 1
            high = {'dwarf': 5, 'orc': 8, 'elf': 8}.get(near[0], 7)
            for b in range(high):
                for a in range(-1 - (b < high - 3), 2 - (b >= high - 2)):
                    put(at + a, up - b, (58, 47, 98) if a == -1 - (b < high - 3) or b == high - 1 else (27, 21, 50))
            if near[0] in ('human', 'elf') and n % 2:
                for b in range(high + 3):
                    put(at + 2, up - b, (52, 42, 90))
            if near[0] in ('orc', 'beast'):
                put(at - 1, up - high, (58, 47, 98))
                put(at + 1, up - high, (58, 47, 98))
            if n % 3 == 0:
                glow = LIGHT[near[1]]
                for a in range(-4, 5):
                    for b in range(-4, 5):
                        d = math.hypot(a, b)
                        if d < 4.6 and (1 - d / 4.6) * (.8 if (n + light) % 2 else .6) > (BAYER[(up - b) % 4][(at + a) % 4] + .5) / 16:
                            put(at + 2 + a, up - 3 - b, tuple(round(v * .3) for v in glow), True)
                put(at + 2, up - 3, glow)
                put(at + 2, up - 4, tuple(round(v * .86) for v in glow) if (n + light) % 2 else glow)
    for row, y in enumerate((74, 84)):
        for x in range(X0 + 5 * row, X0 + WIDE, 11):
            at, up, (kind, lamp) = x + rnd.choice((-1, 0, 0, 1)), y + rnd.choice((0, 0, 1)), army(x)
            n += 1
            folk(put, at, up, kind, n, (LIGHT[lamp], (n + light) % 2 == 0) if n % 3 == 0 else None, 2 + row)


def plaza(light=0):
    """800 x 400, its corner at (X0, Y0). The lamps of those who stand behind it flicker."""
    im = _bare().copy()
    px = _At(im.load())
    hosts(px, light)
    return im.convert('RGBA')


class _At:
    """The picture's pixels by the fights' measures."""
    def __init__(self, put):
        self.put = put

    def __getitem__(self, q):
        return self.put[q[0] - X0, q[1] - Y0]

    def __setitem__(self, q, c):
        if 0 <= q[0] - X0 < WIDE and 0 <= q[1] - Y0 < HIGH:
            self.put[q[0] - X0, q[1] - Y0] = c


@functools.lru_cache(None)
def _bare():
    """All of it but those who have come."""
    im = Image.new('RGB', (WIDE, HIGH))
    px = _At(im.load())
    big, small, cloud, swirl = noise(3, 9), noise(5, 4), noise(21, 24), noise(31, 11)
    rnd = random.Random(6)
    tones, step = {}, random.Random(17)

    def tone(q):
        if q not in tones:
            tones[q] = random.Random(f'26 {q}').choice((2, 3, 3, 3, 4, 4))
        return tones[q]
    parts, x = [], X0
    while x < X0 + WIDE:                            # the kerb
        x += step.choice((34, 40, 46, 52))
        parts.append(x)
    rays = [math.atan2((ly - MID[1]) / FLAT, lx - MID[0]) for lx, ly in LAMPS]
    for y in YS:
        for x in XS:
            b = (BAYER[y % 4][x % 4] + .5) / 16
            q = stone(x, y)
            u, v = over(x, y)
            r = math.hypot(u, v)
            if q is None:
                e = y - edge(x)
                if e >= 0:                          # its edge: long stones, one beside the other
                    px[x, y] = STONE[7 if e < 1 else 1 if e >= 4 or x in parts else 5 if e < 2 else 4]
                else:
                    n = cloud(x, y * 2.2)
                    px[x, y] = VOID[(n > .5) + (n > .66)]
                    slope = LAND + 3 * math.sin(x * .021 + 1) + 2 * math.sin(x * .05)                        # hills, and over them the light of so many lanterns
                    if y >= slope:
                        px[x, y] = (15, 12, 29) if y > slope + 1.4 else (38, 31, 66)
                    elif dark(x, y) < 0 and (y - slope + 26) / 26 * .62 > b:
                        px[x, y] = tuple(round(o + (v - o) * .13) for o, v in zip(px[x, y], (24, 14, 40) if y < slope - 20 else pure(shine(x))))
                continue
            up, left, down, right = stone(x, y - 1), stone(x - 1, y), stone(x, y + 1), stone(x + 1, y)
            t = tone(q)
            t += (big(x, y) > .64) - (big(x, y) < .32)
            if q != up or q != left:
                t = 1
            elif stone(x, y - 2) != q:
                t = tone(q) + 2
            elif stone(x - 2, y) != q:
                t = tone(q) + 1
            elif q != down or q != right:
                t = tone(q) - 1
            elif small(x, y) > .82:
                t += 1
            if q[0] in (1, 5):                      # a ring of silver round the middle, and one on which the lamps stand
                m = r - RINGS[q[0]]
                c = SILVER[0] if m < 1.4 or m > 5.8 else SILVER[2 if v < 0 or u < 0 else 1] if m < 3.4 else SILVER[1]
                if q[0] == 1 and int(math.degrees(math.atan2(v, u)) + 360) % 30 < 3 and 1.4 < m < 5.8:
                    c = SILVER[3]
                px[x, y] = c
                continue
            if q[0] == 0:                           # and in it the Keepers' sign: a small sun with six rays, each of them for one of the lamps
                a = math.atan2(v, u)
                ray = max(math.cos(a - w) for w in rays)
                wide = r * math.sqrt(max(0, 1 - ray * ray)) if ray > 0 else 99
                if r < 10.5:
                    c = SILVER[3 if r < 3.4 else 1 if r < 5 else 2 if r < 8.6 else 0]
                elif r < 29 and wide < 4.6 * (1 - (r - 8) / 23):
                    c = SILVER[2 if u * .5 + v < 0 else 1] if wide > .9 else SILVER[3]
                elif 11 < r < 31 and wide < 5.8 * (1 - (r - 8) / 25):
                    c = SILVER[0]
                else:
                    c = STONE[2 + (big(x, y) > .55)]
                px[x, y] = c
                continue
            d, _ = inlay(x, y)
            if d < 1.15:
                px[x, y] = SILVER[2]
                continue
            if d < 2.5:
                t = 1
            if t > 1 and (62 - r) / 90 > b:
                t += 1
            if t > 1 and y < 112 and abs(x - 120) < 170 and (112 - y) / 34 * (1 - abs(x - 120) / 170) > b:       # the dome takes some of the light
                t -= 1
            px[x, y] = STONE[max(0, min(7, t))]
    for i, (lx, ly) in enumerate(LAMPS):            # a plate for each of the lamps
        for y in range(ly - 10, ly + 11):
            for x in range(lx - 15, lx + 16):
                r = math.hypot(x + .5 - lx, (y + .5 - ly) / FLAT)
                if r < 14:
                    px[x, y] = SILVER[0] if r > 12.6 else SILVER[2 if y < ly else 1] if r > 10.6 else STONE[1] if r > 9.4 else STONE[3 + (small(x, y) > .6)]
    for _ in range(26):                             # some of the stones have a crack
        x, y = rnd.randrange(X0 + 10, X0 + WIDE - 10), rnd.randrange(104, Y0 + HIGH - 24)
        q, way = stone(x, y), rnd.choice((-1, 1))
        while stone(x, y) == q and q and q[0] > 1 and q[0] != 5 and X0 < x < X0 + WIDE - 1 and y < Y0 + HIGH - 1 and inlay(x, y)[0] > 4:
            px[x, y] = STONE[1]
            if stone(x + 1, y) == q:
                px[x + 1, y] = STONE[min(7, tone(q) + 2)]
            x += way * rnd.choice((0, 1, 1, 0, -1))
            y += rnd.choice((0, 1, 1))
    for y in range(Y0, 92):                         # behind it, the dome
        for x in XS:
            if y >= edge(x):
                continue
            d = dark(x, y)
            if d > 0:
                a = math.atan2(y - DOME[1], x - DOME[0])
                n = swirl(12 * a + 60, 40 * d + 2 * a) if math.hypot(x - DOME[0], y - DOME[1]) > 16 else 0
                px[x, y] = (5, 4, 10) if n < .6 or d < .02 else (9, 7, 18) if n < .74 else (15, 11, 28)
                if d < .013 and swirl(x, y) > .25:
                    px[x, y] = (62, 47, 112)
            elif -d / .07 < 1 - (BAYER[y % 4][x % 4] + .5) / 16:
                px[x, y] = (18, 13, 34)
    return im


# ---- at the very end
HE = """
......hhhhhh......
....hhhhhhhhhh....
....hhHnnnnhhh....
....hHnnnnnnhh....
....hnDDnnDDnh....
....hnnnnnnnnh....
....hHnnMMnnhh....
....hHBBBBBBhh....
..rcdHBBBBBBhdcr..
.rccddHBBBBhdccbr.
.rcbddcHBBhcdcbbr.
.rcbbdccbbccdbbbr.
.rcb.dccebccd.bbr.
.rcb.dccebccd.bbr.
.rcb.ddccccdd.bbr.
.rcc.dddccddd.bbr.
..nnbbdddddbbbnn..
..nnbbbdddbbbbnn..
...bcccbbbbcccb...
...rcccbbbbcccb...
...rccb.bb.bccb...
...rccb....bccb...
...rccb....bccb...
...rccb....bccb...
...rddb....bddb...
..rcccb....bcccb..
..bbbbb....bbbbb..
""".strip().split('\n')
HIS = {'h': (118, 114, 150), 'H': (168, 164, 196), 'n': (206, 196, 216), 'D': (22, 14, 38), 'M': (132, 104, 140), 'B': (186, 182, 208), 'r': (128, 100, 196), 'c': (44, 36, 70), 'd': (70, 60, 104), 'b': (24, 18, 42), 'e': (206, 206, 224)}


def dome(row):
    """320 x 140, the upper middle of the place, from UPPER[0] and the picture's top on: 0 shut, 1 to 3 it parts, 4 open."""
    x0, x1 = UPPER
    base = plaza(0).crop((x0 - X0, 0, x1 - X0, 140)).convert('RGB')
    if row:
        put, rag = base.load(), noise(41, 8)
        wide = (0, 17, 46, 82, 128)[row]
        black, rim = (8, 6, 15), (150, 122, 204)
        for y in range(Y0, 92):
            for x in range(x0, x1):
                if dark(x, y) <= .015 or y >= edge(x):
                    continue
                w = wide * (.62 + .38 * math.sin(math.pi * min(1, (y + 14) / 96))) + 9 * (rag(x * .4, y) - .5)
                e = abs(x + .5 - 120) - w
                if e > 0:
                    if e < 2:
                        put[x - x0, y - Y0] = (74, 56, 128)
                    elif e < 5 and (x + y) % 2:
                        put[x - x0, y - Y0] = (30, 22, 56)
                    continue
                k = min(1, math.hypot((x - 120) / 112, (y - 40) / 62))
                band = int(k * 5 + (BAYER[y % 4][x % 4] + .5) / 16)
                put[x - x0, y - Y0] = ((112, 84, 168), (84, 62, 138), (60, 44, 106), (40, 30, 76), (26, 19, 52), (16, 12, 34))[min(5, band)]
        solid = set()
        for half, y0, y1 in ((74, 80, 91), (58, 74, 81), (44, 69, 75), (32, 64, 70)):                          # four steps
            solid |= {(x, y) for y in range(y0, y1) for x in range(120 - half, 120 + half)}
        solid |= {(x, y) for y in range(52, 65) for x in range(105, 135) if y > 55 or x < 109 or x > 130}
        for y in range(30, 56):                     # its back
            half = 10.5 + (56 - y) * .1
            solid |= {(x, y) for x in range(round(120 - half), round(120 + half))}
        for y in range(0, 42):                      # and above it, a sun that is black
            for x in range(104, 137):
                if math.hypot(x + .5 - 120, y + .5 - 27) < 12.2:
                    solid.add((x, y))
        for a, long in ((0, 23), (30, 23), (-30, 23), (60, 24), (-60, 24), (90, 22), (-90, 22)):
            c, s = math.sin(math.radians(a)), math.cos(math.radians(a))
            for k in range(10 * 4, long * 4):
                r = k / 4
                w = 2.9 * (1 - (r - 10) / (long - 10))
                for m in range(-6, 7):
                    if abs(m / 2) <= w:
                        solid.add((round(119.5 + c * r + s * m / 2), round(26.5 - s * r + c * m / 2)))
        for x, y in solid:
            if y < edge(x) and abs(x + .5 - 120) < wide - 3 and x0 <= x < x1:
                top, left = (x, y - 1) not in solid, (x - 1, y) not in solid
                put[x - x0, y - Y0] = rim if top and y > 42 else (112, 88, 172) if top or left else black
        for j, line in enumerate(HE):               # and there he sits
            for i, c in enumerate(line):
                x, y = 111 + i, 40 + j
                if c != '.' and abs(x + .5 - 120) < wide - 3:
                    put[x - x0, y - Y0] = HIS[c]
    return base.convert('RGBA')


# ---- two people whom one knows
def cut_out(path, cell=(64, 56), anchor=(32, 46)):
    im = Image.open(os.path.join(ROOT, 'sprites', path)).convert('RGBA').crop((0, 0, *cell))
    return {(x - anchor[0], anchor[1] - 1 - y): im.getpixel((x, y))[:3] for y in range(cell[1]) for x in range(cell[0]) if im.getpixel((x, y))[3] > 200}


def hero():
    return cut_out('hero/full/male-keeper.png')


def mae():
    return cut_out('npc/wickhaven/mae.png')
