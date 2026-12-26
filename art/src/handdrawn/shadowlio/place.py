"""The place of chapter 26: "The armies hold a ring of six lights against the dark. Lio walks into the middle." (docs/script/arc-9-once-and-for-all.md) A round place of pale flagstones; an inlaid line runs from its middle to each of
the six lamps, and it stands opposite another. Behind it is the dome of the Heart of Night, and beside that, small and in the dark, all those who have come. At the very end the dome opens (dome), and there he sits and waits."""
import functools
import math
import os
import random

from PIL import Image

from builders.common import ROOT
from handdrawn.hollow.road import BAYER, noise

W, H = 240, 304
MID = 120, 190
FLAT = .62
LAMPS = ((20, 190), (220, 190), (70, 112), (70, 268), (170, 268), (170, 112))                                       # ember, frost, conch, hearth, lantern, star (Bargain.LAMPS)
LIGHT = ((255, 150, 72), (134, 212, 244), (111, 232, 212), (255, 184, 112), (255, 214, 110), (230, 240, 255))
STONE = ((15, 12, 27), (31, 26, 50), (43, 37, 67), (55, 48, 83), (67, 59, 99), (80, 71, 116), (99, 89, 138), (134, 123, 174))
SILVER = ((52, 54, 80), (98, 104, 136), (158, 164, 190), (214, 220, 234))
VOID = ((7, 5, 14), (11, 8, 21), (16, 12, 30), (24, 18, 44))
RINGS = 0, 34, 41, 70, 101, 133, 165, 197           # over the ground: where one ring of stones ends
EDGE = 197
DOME = 120, 86, 102, 86                             # its middle on the ground, and how far it reaches


def over(x, y):
    return x + .5 - MID[0], (y + .5 - MID[1]) / FLAT


@functools.lru_cache(None)
def _cuts(k):
    """Where the stones of a ring part, in degrees."""
    rnd = random.Random(260 + k)
    many = max(6, round(math.tau * (RINGS[k] + RINGS[k + 1]) / 2 / 33))
    at = [360 * i / many + rnd.uniform(-.16, .16) * 360 / many + 11 * k for i in range(many)]
    return sorted(a % 360 for a in at)


def stone(x, y):
    """Which one lies there: (ring, number), or None beyond the edge."""
    u, v = over(x, y)
    r = math.hypot(u, v)
    if r >= EDGE:
        return None
    k = max(i for i, a in enumerate(RINGS) if r >= a)
    if k in (0, 1):
        return k, 0
    a = math.degrees(math.atan2(v, u)) % 360
    return k, sum(a >= c for c in _cuts(k)) % len(_cuts(k))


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
        if 41 < t < far - 17:
            d = abs(u * b - v * a) / far
            best = min(best, (d, i))
    return best


# ---- those who have come
def folk(px, x, y, kind, seed, lamp=None, tone=2):
    """One of them, a shape in the dark: orcs have horns, elves are tall, dwarves are broad, and so on."""
    rnd = random.Random(seed)
    body, rim, deep = (((23, 18, 43), (56, 45, 96), (12, 9, 25)), ((29, 23, 54), (78, 63, 128), (14, 11, 29)), ((36, 29, 66), (102, 85, 158), (17, 13, 34)))[tone - 1]
    high, wide = {'orc': (14, 4), 'dwarf': (9, 4), 'elf': (15, 2), 'human': (12, 3), 'sea': (12, 3), 'beast': (13, 3)}[kind]

    def dot(a, b, c):
        if 0 <= x + a < W and 0 <= y - b < H:
            px[x + a, y - b] = c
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
    if rnd.random() < .14 and tone < 3:             # a banner
        for b in range(high, high + 13):
            dot(-4, b, rim)
        for b in range(high + 6, high + 13):
            for a in range(-3, 4 - (b < high + 8) * 2):
                dot(a, b, (30, 23, 54) if a > -3 else rim)
    if lamp:
        glow, big = lamp
        for a in range(-7, 8):
            for b in range(-6, 7):
                d = math.hypot(a, b * 1.1)
                if d < 6.6 and (1 - d / 6.6) * (.8 if big else .55) > (BAYER[(y - b) % 4][(x + a) % 4] + .5) / 16 and 0 <= x + wide + a < W and 0 <= y - 5 - b < H:
                    q = x + wide + a, y - 5 - b
                    px[q] = tuple(max(o, round(c * .30)) for o, c in zip(px[q], glow))
        for a, b in ((0, 0), (1, 0), (0, 1), (1, 1)) + (((0, 2), (1, 2)) if big else ()):
            dot(wide + a, 5 + b, glow)
        dot(wide, 5, (255, 255, 246))


def hosts(px, light):
    """They stand in rows, up a slope, beside the dome."""
    kinds = ('dwarf', 'orc', 'sea', 'beast', 'human', 'elf')
    rnd = random.Random(9)
    n = 0
    for row in range(5):
        for west in (True, False):
            for k in range(6):
                x = (4 + 11 * k + (row % 2) * 5) + rnd.choice((-1, 0, 0, 1))
                y = 54 + 9 * row + rnd.choice((0, 0, 1))
                u, v = over(x, y)
                if math.hypot(u, v) < EDGE + 7 or x > 46 - 3 * row + 4 * (row > 2):
                    continue
                n += 1
                near = (2, 0, 3)[(k + row) % 3] if west else (5, 1, 4)[(k + row) % 3]                        # those of the lamps on that side
                folk(px, x if west else W - 1 - x, y, kinds[near], n, (LIGHT[near], (n + light) % 2 == 0) if n % 3 == 0 else None, 1 + (row > 1) + (row > 3))


def plaza(light=0):
    im = Image.new('RGB', (W, H))
    px = im.load()
    big, small, cloud, swirl = noise(3, 9), noise(5, 4), noise(21, 24), noise(31, 11)
    rnd = random.Random(6)
    tones = {}
    cracked = {}

    def tone(q):
        if q not in tones:
            tones[q] = random.Random(f'26 {q}').choice((2, 3, 3, 3, 4, 4))
        return tones[q]
    for y in range(H):
        for x in range(W):
            b = (BAYER[y % 4][x % 4] + .5) / 16
            q = stone(x, y)
            u, v = over(x, y)
            r = math.hypot(u, v)
            if q is None:
                if v > 0 and r < EDGE + 3:          # its edge, and steps that go down into the dark
                    px[x, y] = STONE[6]
                elif v > 0 and r < EDGE + 40:
                    n, f = divmod(r - EDGE - 3, 13)
                    px[x, y] = STONE[max(0, 3 - int(n))] if f < 7 else STONE[max(0, 5 - int(n) - (f > 8))] if f < 9 else STONE[max(0, 1 - int(n))]
                elif r < EDGE + 3:
                    px[x, y] = STONE[6 if (x * 7) % 5 else 5]
                else:
                    n = cloud(x, y * 2.2)
                    px[x, y] = VOID[(n > .5) + (n > .66)]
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
            if q[0] == 1:                           # a ring of silver round the middle
                m = r - RINGS[1]
                c = SILVER[0] if m < 1.4 or m > 5.8 else SILVER[2 if v < 0 or u < 0 else 1] if m < 3.4 else SILVER[1]
                if int(math.degrees(math.atan2(v, u)) + 360) % 30 < 3 and 1.4 < m < 5.8:
                    c = SILVER[3]
                px[x, y] = c
                continue
            if q[0] == 0:                           # and in it the Keepers' sign: a small sun with six rays, each of them for one of the lamps
                a = math.atan2(v, u)
                ray = max((math.cos(a - math.atan2((ly - MID[1]) / FLAT, lx - MID[0])), i) for i, (lx, ly) in enumerate(LAMPS))[0]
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
            vig = (r - 150) / 60                    # a little darker, out there
            if t > 1 and vig > b:
                t -= 1
            if t > 1 and (62 - r) / 90 > b:
                t += 1
            px[x, y] = STONE[max(0, min(7, t))]
    for _ in range(9):                              # some of them have a crack
        x, y = rnd.randrange(10, W - 10), rnd.randrange(100, H - 24)
        q, way = stone(x, y), rnd.choice((-1, 1))
        while stone(x, y) == q and q and q[0] > 1 and 0 < x < W - 1 and y < H - 1:
            px[x, y] = STONE[1]
            if stone(x + 1, y) == q:
                px[x + 1, y] = STONE[min(7, tone(q) + 2)]
            cracked[x, y] = 1
            x += way * rnd.choice((0, 1, 1, 0, -1))
            y += rnd.choice((0, 1, 1))
    for y in range(0, 100):                         # behind it, the dome; and a sky without a star
        for x in range(W):
            u, v = over(x, y)
            if math.hypot(u, v) < EDGE + 3:
                continue
            d = dark(x, y)
            if d > 0:
                a = math.atan2(y - DOME[1], x - DOME[0])
                n = swirl(12 * a + 60, 40 * d + 2 * a)
                px[x, y] = (5, 4, 10) if n < .6 or d < .02 else (9, 7, 18) if n < .74 else (15, 11, 28)
                if d < .017 and swirl(x, y) > .25:
                    px[x, y] = (62, 47, 112)
            elif -d / .10 < 1 - (BAYER[y % 4][x % 4] + .5) / 16:
                px[x, y] = (18, 13, 34)
    hosts(px, light)
    return im.convert('RGBA')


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
    """240 x 100, over the upper end of the place: 0 shut, 1 to 3 it parts, 4 open."""
    base = plaza(0).crop((0, 0, W, 100)).convert('RGB')
    if row:
        px, rag = base.load(), noise(41, 8)
        wide = (0, 13, 34, 58, 86)[row]
        black, rim = (8, 6, 15), (150, 122, 204)
        for y in range(100):
            for x in range(W):
                u, v = over(x, y)
                if dark(x, y) <= .02 or math.hypot(u, v) < EDGE + 3:
                    continue
                w = wide * (.62 + .38 * math.sin(math.pi * min(1, (y + 14) / 96))) + 9 * (rag(x * .4, y) - .5)
                e = abs(x + .5 - 120) - w
                if e > 0:
                    if e < 2:
                        px[x, y] = (74, 56, 128)
                    elif e < 5 and (x + y) % 2:
                        px[x, y] = (30, 22, 56)
                    continue
                k = min(1, math.hypot((x - 120) / 80, (y - 32) / 56))
                band = int(k * 5 + (BAYER[y % 4][x % 4] + .5) / 16)
                px[x, y] = ((112, 84, 168), (84, 62, 138), (60, 44, 106), (40, 30, 76), (26, 19, 52), (16, 12, 34))[min(5, band)]
        solid = set()
        for half, y0, y1 in ((46, 62, 76), (35, 57, 63), (26, 52, 58)):                                 # three steps
            solid |= {(x, y) for y in range(y0, y1) for x in range(120 - half, 120 + half)}
        solid |= {(x, y) for y in range(40, 53) for x in range(105, 135) if y > 43 or x < 109 or x > 130}
        for y in range(18, 44):                     # its back
            half = 10.5 + (44 - y) * .1
            solid |= {(x, y) for x in range(round(120 - half), round(120 + half))}
        for y in range(0, 28):                      # and above it, a sun that is black
            for x in range(104, 137):
                if math.hypot(x + .5 - 120, y + .5 - 16) < 12.2:
                    solid.add((x, y))
        for a, long in ((0, 20), (30, 22), (-30, 22), (60, 23), (-60, 23), (90, 21), (-90, 21)):
            c, s = math.sin(math.radians(a)), math.cos(math.radians(a))
            for k in range(10 * 4, long * 4):
                r = k / 4
                w = 2.9 * (1 - (r - 10) / (long - 10))
                for m in range(-6, 7):
                    if abs(m / 2) <= w:
                        solid.add((round(119.5 + c * r + s * m / 2), round(15.5 - s * r + c * m / 2)))
        for x, y in solid:
            u, v = over(x, y)
            if 0 <= y < 100 and abs(x + .5 - 120) < wide - 3 and math.hypot(u, v) >= EDGE + 3:
                top, left = (x, y - 1) not in solid, (x - 1, y) not in solid
                px[x, y] = rim if top and y > 30 else (112, 88, 172) if top or left else black
        for j, line in enumerate(HE):               # and there he sits
            for i, c in enumerate(line):
                x, y = 111 + i, 28 + j
                if c != '.' and abs(x + .5 - 120) < wide - 3:
                    px[x, y] = HIS[c]
    return base.convert('RGBA')


# ---- two people whom one knows
def cut_out(path, cell=(64, 56), anchor=(32, 46)):
    im = Image.open(os.path.join(ROOT, 'sprites', path)).convert('RGBA').crop((0, 0, *cell))
    return {(x - anchor[0], anchor[1] - 1 - y): im.getpixel((x, y))[:3] for y in range(cell[1]) for x in range(cell[0]) if im.getpixel((x, y))[3] > 200}


def hero():
    return cut_out('hero/full/male-keeper.png')


def mae():
    return cut_out('npc/wickhaven/mae.png')
