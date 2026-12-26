"""The road of chapter 25: "a road of black stone, heading into total darkness" (docs/script/arc-9-once-and-for-all.md). Its stones are laid once and seen in three lights: at night there is nothing beside it; under the queen's marsh it
is flooded; and at NOON one sees what this land was before the Night: a road through meadows. At its upper end stands a dome of darkness, and at the very end that opens (dome)."""
import math
import random

from PIL import Image

W, H = 240, 304
L, R = 40, 200                                      # between the kerbs
KERB = 8
SEATS = ((220, 118), (20, 118), (220, 192), (20, 192), (220, 266), (20, 266))                                   # dwarf, orc, chief, queen, elf, king: where the middle of a chair stands
TOP = 96                                            # above that it is the dome's
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
SIX = {'dwarf': (255, 122, 36), 'orc': (134, 212, 244), 'queen': (111, 232, 212), 'chief': (255, 176, 104), 'king': (255, 208, 96), 'elf': (230, 240, 255)}

STONES = {'night': ((7, 5, 14), (13, 11, 24), (18, 16, 32), (24, 21, 41), (31, 27, 51), (41, 36, 66), (59, 52, 90), (84, 75, 122)),
          'marsh': ((5, 11, 20), (8, 20, 31), (10, 26, 38), (13, 33, 46), (18, 42, 56), (27, 56, 69), (46, 84, 95), (92, 140, 146)),
          'noon': ((92, 66, 48), (136, 108, 80), (160, 132, 100), (182, 154, 120), (202, 176, 140), (220, 198, 162), (238, 222, 188), (254, 246, 222))}
VOID = {'night': ((7, 5, 14), (11, 8, 21), (16, 12, 30), (24, 18, 44)), 'marsh': ((5, 13, 23), (8, 22, 34), (13, 34, 47), (40, 82, 92)), 'noon': ((62, 104, 50), (82, 130, 58), (106, 156, 68), (142, 188, 86))}


def noise(seed, cell):
    rnd = random.Random(seed)
    grid = {}

    def at(i, j):
        if (i, j) not in grid:
            grid[i, j] = random.Random(f'{seed} {i} {j}').random()
        return grid[i, j]
    del rnd

    def f(x, y):
        x, y = x / cell, y / cell
        i, j = math.floor(x), math.floor(y)
        a, b = x - i, y - j
        a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
        return (at(i, j) * (1 - a) + at(i + 1, j) * a) * (1 - b) + (at(i, j + 1) * (1 - a) + at(i + 1, j + 1) * a) * b
    return f


def slabs():
    """{(x, y): tone 0 to 7} of the road between its kerbs, from the dome down."""
    rnd, out = random.Random(25), {}
    big, small = noise(3, 9), noise(5, 4)
    y, last = 58, []
    while y < H:
        high = rnd.choice((17, 18, 19, 20, 21))
        while True:
            cuts, x = [L], L
            while x < R:
                x += rnd.choice((26, 29, 32, 35, 38, 41))
                cuts.append(min(R, x))
            if cuts[-1] - cuts[-2] >= 18 and all(min((abs(c - d) for d in last), default=99) > 5 for c in cuts[1:-1]):
                break
        last = cuts[1:-1]
        for a, b in zip(cuts, cuts[1:]):
            base = rnd.choice((2, 2, 3, 3, 3, 4))
            crack = None
            if rnd.random() < .3:                   # one that has given way
                p = [rnd.uniform(a + 5, b - 5), y + 1]
                crack = {}
                way = rnd.choice((-1, 1))
                while p[1] < y + high - 1 and a + 2 < p[0] < b - 2:
                    crack[int(p[0]), int(p[1])] = 1
                    p[0] += way * rnd.choice((0, 0, 1, 1, -1))
                    p[1] += rnd.choice((1, 1, 0)) or 1
            chip = rnd.random() < .3 and (rnd.choice((a + 1, b - 1)), rnd.choice((y + 1, y + high - 1)), rnd.uniform(2, 4))
            for py in range(y, min(H, y + high)):
                for px in range(a, b):
                    if px == a or py == y:
                        t = 0
                    else:
                        t = base + (big(px, py) > .62) - (big(px, py) < .34) + (small(px, py) > .8)
                        if py == y + 1:
                            t = base + 2
                        elif px == a + 1:
                            t = base + 1
                        elif py == y + high - 1 or px == b - 1:
                            t = base - 1
                        if crack and (px, py) in crack:
                            t = 0
                        elif crack and (px - 1, py) in crack:
                            t = base + 2
                        if chip and math.hypot(px - chip[0], py - chip[1]) < chip[2]:
                            t = 1
                    out[px, py] = max(0, min(6, t))
        y += high
    return out


def kerbs():
    rnd, out = random.Random(9), {}
    for x0 in (L - KERB, R):
        y = 60
        while y < H:
            long = rnd.choice((21, 24, 26, 28))
            for py in range(y, min(H, y + long)):
                for px in range(x0, x0 + KERB):
                    i, j = px - x0, py - y
                    t = 0 if j == 0 or i in (0, KERB - 1) else 6 if j == 1 else 5 if i == 1 else 3 if i == KERB - 2 or j == long - 1 else 4
                    out[px, py] = t
            y += long
    return out


def bays():
    """What the chairs stand on: a block beside the road, and its front goes down into nothing. {(x, y): tone}"""
    out = {}
    for x, y in SEATS:
        x0, x1 = (0, L - KERB + 1) if x < 120 else (R + KERB - 1, W)
        wave = noise(x + y, 5)
        for py in range(y - 13, y + 27):
            for px in range(x0, x1):
                top = py <= y + 11
                if top:
                    t = 6 if py == y - 12 else 0 if py == y - 13 else 5 if py == y + 11 else 3 + (wave(px, py) > .6) - (wave(px, py) < .3)
                    if py == y - 1 and False:
                        t = 1
                else:
                    deep = py - y - 11
                    if deep > 10 + 5 * wave(px, 7):
                        continue
                    t = 2 if deep < 3 else 1 if deep < 9 else 0
                    if (px - x0 + 7 * (deep // 6)) % 15 == 0:
                        t = 0
                out[px, py] = t
        for py in range(y - 12, y + 12):            # its joint in the middle, and its outer edge
            for px in ((x0 + x1) // 2,):
                out[px, py] = 1
    return out


def dark(x, y):
    """How far a place is inside the dome (over 0: in it)."""
    return 1 - math.hypot((x + .5 - 120) / 113, (y + .5 - 104) / 97)


def ground(light):
    im = Image.new('RGB', (W, H))
    px = im.load()
    road, edge, seat = slabs(), kerbs(), bays()
    far, fine, drift = noise(11, 26), noise(12, 7), noise(13, 60)
    rnd = random.Random(4)
    tones, void = STONES[light], VOID[light]
    for y in range(H):
        for x in range(W):
            b = (BAYER[y % 4][x % 4] + .5) / 16
            q = (x, y)
            t = seat.get(q) if q in seat and not (L - KERB <= x < R + KERB) else edge.get(q, road.get(q))
            if t is None:
                n = far(x, y * (2.2 if light != 'noon' else 1.2)) * .7 + fine(x, y * 2) * .3
                if light == 'noon':                 # grass
                    k = 1 + (n > .56) - (n < .38)
                    if (x * 7 + y * 13 + int(9 * fine(x, y))) % 11 == 0:
                        k = min(3, k + 1)
                else:
                    k = (n > .5) + (n > .64)
                px[x, y] = void[k]
                continue
            if light == 'night':                    # darker towards the dome; behind Lio come six lights
                shade = (150 - y) / 46 if y < 150 else 0
                t = max(0 if t == 0 else 1, t - (int(shade) + (shade % 1 > b))) if shade > 0 else t
                up = (y - 246) / 58
                if up > b and t:
                    t = min(7, t + 1)
            px[x, y] = tones[t]
    if light == 'night':
        _lanterns(px, road, edge)
        for _ in range(46):                         # dust, out there
            x, y = rnd.choice((rnd.randrange(0, L - KERB - 2), rnd.randrange(R + KERB + 2, W))), rnd.randrange(TOP, H)
            if (x, y) not in seat:
                px[x, y] = void[3]
    if light == 'marsh':
        _water(px, seat)
    if light == 'noon':
        _meadow(px, road, edge, seat, rnd)
    _dome(px, light, road, edge)
    return im


def _lanterns(px, road, edge):
    """Six armies walk behind him, and each has its own light: so the stones are coloured there, each as far as it is lit."""
    order = [SIX[w] for w in ('dwarf', 'king', 'chief', 'elf', 'orc', 'queen')]
    for y in range(222, H):
        for x in range(L - KERB, R + KERB):
            t = edge.get((x, y), road.get((x, y), 0))
            if not t:
                continue
            u = max(0, min(4.999, (x - (L - KERB)) / (R - L + 2 * KERB) * 6 - .5))
            i, f = int(u), u - int(u)
            f = min(1, max(0, (f - .3) / .4))
            c = tuple(p + (q - p) * f for p, q in zip(order[i], order[i + 1]))
            k = ((y - 222) / (H - 222)) ** 1.3 * (.8 + .2 * math.cos(math.tau * (u + .5)))
            m = int(k * 5 + (BAYER[y % 4][x % 4] + .5) / 16) / 5
            glow = tuple(v * (.10 + .115 * t) for v in c)
            px[x, y] = tuple(round(a + (max(a, b) - a) * m * .8) for a, b in zip(px[x, y], glow))


def _water(px, seat):
    """It stands a hand high: the stones shine through, and it is never quite still."""
    rnd = random.Random(8)
    line, light = STONES['marsh'][6], STONES['marsh'][7]
    for _ in range(330):
        x, y, long = rnd.randrange(-4, W), rnd.randrange(TOP - 20, H - 1), rnd.choice((4, 5, 6, 8, 11))
        for i in range(long):
            q = x + i, y + (1 if i in (0, long - 1) else 0)
            if 0 <= q[0] < W and q[1] < H and q not in seat and (q[1] > TOP or dark(*q) < 0):
                px[q] = light if long > 7 and 2 < i < long - 3 else line
    for _ in range(60):                             # reeds stand in it, beside the road
        x, y = rnd.choice((rnd.randrange(1, L - KERB - 2), rnd.randrange(R + KERB + 2, W - 1))), rnd.randrange(TOP + 14, H)
        if (x, y) in seat or (x, y - 6) in seat:
            continue
        for i in range(rnd.choice((5, 7, 9))):
            q = x + (i > 5) * rnd.choice((1, 1, -1)), y - i
            if 0 <= q[0] < W and q not in seat:
                px[q] = (22, 60, 46) if i < 3 else (40, 92, 62) if i < 6 else (84, 132, 78)


def _meadow(px, road, edge, seat, rnd):
    """What was here. Grass comes up between the stones."""
    for y in range(TOP - 10, H):
        for x in range(L - KERB, R + KERB):
            if road.get((x, y)) == 0 and edge.get((x, y)) is None and (x * 5 + y * 3) % 7 < 3:
                px[x, y] = VOID['noon'][(x + y) % 2]
    flowers = ((255, 250, 236), (250, 214, 92), (130, 160, 236), (240, 132, 128))
    for _ in range(150):
        x, y = rnd.choice((rnd.randrange(2, L - KERB - 3), rnd.randrange(R + KERB + 2, W - 3))), rnd.randrange(TOP, H - 3)
        if any((x + i, y + j) in seat for i in range(-1, 3) for j in range(-1, 4)):
            continue
        c = rnd.choice(flowers)
        for i, j in ((0, 0), (1, 0), (0, 1), (1, 1)) if rnd.random() < .5 else ((0, 0),):
            px[x + i, y + j] = c
        px[x, y + 2] = (54, 92, 44)
    for _ in range(90):                             # tufts
        x, y = rnd.choice((rnd.randrange(2, L - KERB - 4), rnd.randrange(R + KERB + 2, W - 4))), rnd.randrange(TOP, H - 4)
        if (x, y) in seat or (x + 2, y + 3) in seat:
            continue
        for i, j in ((0, 0), (1, 1), (2, 2), (3, 1), (4, -1 + 1)):
            if x + i < W:
                px[x + i, y + j] = VOID['noon'][3]


def _dome(px, light, road, edge):
    swirl = noise(31, 11)
    for y in range(0, 112):
        for x in range(W):
            d = dark(x, y)
            if y > TOP - 26 and d > 0 and (L - KERB <= x < R + KERB):   # the road goes on into it, for a little
                keep = (y - (TOP - 26)) / 34
                if keep > (BAYER[y % 4][x % 4] + .5) / 16:
                    continue
            if d > 0 and y < 104:
                a = math.atan2(y - 104, x - 120)
                n = swirl(12 * a + 60, 40 * d + 2 * a)
                px[x, y] = (5, 4, 10) if n < .6 or d < .02 else (9, 7, 18) if n < .74 else (15, 11, 28)
                if d < .016 and swirl(x, y) > .3:
                    px[x, y] = {'night': (58, 44, 104), 'marsh': (40, 92, 104), 'noon': (120, 96, 150)}[light]
            elif y < 104 and light == 'night' and d > -.09 and -d / .09 < 1 - (BAYER[y % 4][x % 4] + .5) / 16:
                px[x, y] = (18, 13, 34)
            elif y < TOP and light == 'noon':       # a sky
                k = y / TOP
                px[x, y] = tuple(round(a + (b - a) * (int(k * 5 + (BAYER[y % 4][x % 4]) / 16) / 5)) for a, b in zip((96, 162, 222), (214, 232, 226)))


# ---- at the very end
def dome(i):
    """240 x 100, over the road's upper end: 0 shut, 1 to 3 it parts, 4 open: what stands there."""
    base = ground('night').crop((0, 0, W, 100)).convert('RGB')
    if not i:
        return base.convert('RGBA')
    px, rag = base.load(), noise(41, 8)
    wide = (0, 13, 34, 60, 92)[i]
    for y in range(100):
        for x in range(W):
            if dark(x, y) <= .02:
                continue
            w = wide * (.62 + .38 * math.sin(math.pi * min(1, (y + 14) / 108))) + 9 * (rag(x * .4, y) - .5)
            e = abs(x + .5 - 120) - w
            if e > 0:
                if e < 2:
                    px[x, y] = (74, 56, 128)
                elif e < 5 and (x + y) % 2:
                    px[x, y] = (30, 22, 56)
                continue
            keep = (y - (TOP - 26)) / 34            # the road, up to its steps
            if y > TOP - 26 and L <= x < R and keep > (BAYER[y % 4][x % 4] + .5) / 16:
                continue
            k = min(1, math.hypot((x - 120) / 80, (y - 44) / 60))
            band = int(k * 5 + (BAYER[y % 4][x % 4] + .5) / 16)
            px[x, y] = ((112, 84, 168), (84, 62, 138), (60, 44, 106), (40, 30, 76), (26, 19, 52), (16, 12, 34))[min(5, band)]
    _throne(px, wide)
    return base.convert('RGBA')


def _throne(px, wide):
    black, rim = (8, 6, 15), (150, 122, 204)
    solid = set()
    for half, y0, y1 in ((44, 84, 92), (34, 78, 85), (25, 72, 79)):                                             # three steps
        solid |= {(x, y) for y in range(y0, y1) for x in range(120 - half, 120 + half)}
    solid |= {(x, y) for y in range(60, 73) for x in range(105, 135) if y > 62 or x < 109 or x > 130}           # its seat and arms
    for y in range(36, 62):                         # its back
        half = 9.5 + (62 - y) * .1
        solid |= {(x, y) for x in range(round(120 - half), round(120 + half))}
    for y in range(24, 50):                         # and above it, a sun that is black
        for x in range(104, 137):
            if math.hypot(x + .5 - 120, y + .5 - 37) < 12.2:
                solid.add((x, y))
    for a, long in ((0, 28), (30, 25), (-30, 25), (60, 23), (-60, 23), (90, 21), (-90, 21)):
        c, s = math.sin(math.radians(a)), math.cos(math.radians(a))
        for k in range(10 * 4, long * 4):
            r = k / 4
            w = 2.9 * (1 - (r - 10) / (long - 10))
            for m in range(-6, 7):
                if abs(m / 2) <= w:
                    solid.add((round(119.5 + c * r + s * m / 2), round(36.5 - s * r + c * m / 2)))
    for x, y in solid:
        if 0 <= y < 100 and abs(x + .5 - 120) < wide - 3:
            top, left = (x, y - 1) not in solid, (x - 1, y) not in solid
            px[x, y] = rim if top and y > 55 else (112, 88, 172) if top or left else black
    for y in range(47, 72):                         # nobody sits there
        for x in range(112, 128):
            if abs(x + .5 - 120) < wide - 3:
                px[x, y] = (30, 22, 50) if y > 66 else (17, 13, 30)
