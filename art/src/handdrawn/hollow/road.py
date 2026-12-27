"""The road of chapter 25: "a road of black stone, heading into total darkness" (docs/script/arc-9-once-and-for-all.md), and the land it runs through, as far as the screen reaches to both sides (lib/wide.py). It is laid
once and seen in three lights: at night the meadows are dead and the hills hardly to be told from the sky; under the queen's marsh it is all flooded; and at NOON one sees what this land was before the Night. Behind the ground
runs a step of stone, on which the chairs of the Council stand (council.gd), and at the road's upper end a dome of darkness, which opens at the very end (dome)."""
import functools
import math
import random

from PIL import Image

from lib.trees import bare
from lib.wide import HIGH, WIDE, X0, Y0

W, H = 240, 304                                     # what the dome's drawings are cut from
L, R = 8, 232                                       # the road runs between its kerbs, which lie flat in the ground; beside them is a meadow
KERB = 8
FLAT = .62                                          # the ground is seen at a slant
STEP, RISER, GROUND = 76, 97, 104                   # the step for the chairs: its top begins, its front begins, and from here on down one walks
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
SIX = {'dwarf': (255, 122, 36), 'orc': (134, 212, 244), 'queen': (111, 232, 212), 'chief': (255, 176, 104), 'king': (255, 208, 96), 'elf': (230, 240, 255)}
XS, YS = range(X0, X0 + WIDE), range(Y0, Y0 + HIGH)

STONES = {'night': ((7, 5, 14), (13, 11, 24), (18, 16, 32), (24, 21, 41), (31, 27, 51), (41, 36, 66), (59, 52, 90), (84, 75, 122)),
          'marsh': ((5, 11, 20), (8, 20, 31), (10, 26, 38), (13, 33, 46), (18, 42, 56), (27, 56, 69), (46, 84, 95), (92, 140, 146)),
          'noon': ((92, 66, 48), (136, 108, 80), (160, 132, 100), (182, 154, 120), (202, 176, 140), (220, 198, 162), (238, 222, 188), (254, 246, 222))}
# beside the road: the ground in five tones, a blade's shade, its middle, its light
LAND = {'night': ((18, 15, 30), (22, 18, 35), (26, 22, 40), (30, 25, 46), (35, 30, 52), (14, 11, 24), (42, 36, 62), (56, 48, 80)),
        'marsh': ((10, 25, 36), (12, 30, 41), (15, 35, 46), (18, 41, 52), (22, 48, 58), (7, 18, 28), (26, 60, 62), (44, 88, 80)),
        'noon': ((88, 134, 58), (96, 144, 62), (106, 156, 66), (118, 168, 74), (132, 182, 82), (70, 112, 52), (146, 194, 88), (176, 214, 108))}
SKY = {'night': ((7, 5, 14), (10, 8, 20), (13, 10, 26)), 'marsh': ((5, 13, 23), (7, 19, 30), (10, 26, 38)), 'noon': ((96, 162, 222), (150, 202, 230), (214, 232, 226))}
HILLS = {'night': (((16, 12, 31), (30, 23, 54)), ((11, 8, 22), (22, 17, 41))), 'marsh': (((11, 31, 44), (24, 58, 70)), ((8, 22, 33), (17, 44, 56))), 'noon': (((126, 172, 158), (158, 198, 176)), ((92, 142, 74), (128, 178, 90)))}
WOOD = {'night': ((7, 5, 14), (17, 13, 31), (26, 20, 46), (38, 30, 64), (56, 45, 90), (56, 45, 90)), 'marsh': ((5, 11, 20), (9, 24, 34), (14, 36, 48), (24, 54, 66), (44, 84, 92), (44, 84, 92)),
        'noon': ((66, 42, 36), (88, 58, 44), (116, 78, 54), (146, 102, 68), (180, 134, 88), (180, 134, 88))}
CROWN = (44, 88, 50), (62, 114, 54), (88, 146, 62), (124, 180, 76), (170, 212, 102)
TREES = (-176, 64, 3), (-108, 52, 8), (-50, 58, 5), (289, 55, 11), (348, 60, 2), (420, 64, 14)                  # behind the chairs: x, how high, its number


def noise(seed, cell):
    def at(i, j):
        n = (i * 374761393 + j * 668265263 + seed * 2246822519) & 0xFFFFFFFF
        n = (n ^ (n >> 13)) * 1274126177 & 0xFFFFFFFF
        return ((n ^ (n >> 16)) & 0xFFFF) / 65536
    at = functools.lru_cache(None)(at)

    def f(x, y):
        x, y = x / cell, y / cell
        i, j = math.floor(x), math.floor(y)
        a, b = x - i, y - j
        a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
        return (at(i, j) * (1 - a) + at(i + 1, j) * a) * (1 - b) + (at(i, j + 1) * (1 - a) + at(i + 1, j + 1) * a) * b
    return f


def slabs(x0=L, x1=R, y0=58, y1=Y0 + HIGH, seed=25):
    """{(x, y): tone 0 to 7} of the road: blocks of black lava with as many sides as they have neighbours, each cut to fit the ones round it (as in the Via Appia), and worn round at their edges. It lies on the ground, so it is as flat
    as the ground (FLAT); laid in straight rows it was a wall of bricks under an arch."""
    rnd, out = random.Random(seed), {}
    big, small = noise(3, 9), noise(5, 4)
    wide, deep = 27, 15.5                           # from one stone to the next
    sites = {}
    for j in range(math.floor((y0 - 40) / deep), math.ceil((y1 + 40) / deep)):
        for i in range(math.floor((x0 - 60) / wide), math.ceil((x1 + 60) / wide)):
            x, y = (i + .5 * (j % 2) + rnd.uniform(-.27, .27)) * wide, (j + rnd.uniform(-.27, .27)) * deep
            worn = abs(x - 120) < 62                # here they all walked
            sites[i, j] = (x, y / FLAT, rnd.choice((2, 3, 3, 3) if worn else (2, 2, 3, 3)), rnd.random(), rnd.uniform(-.9, .9))
    for y in range(y0, y1):
        for x in range(x0, x1):
            px, py = x + .5, (y + .5) / FLAT
            gi, gj = round(px / wide), round((y + .5) / deep)
            near = [sites[i, j] for j in range(gj - 2, gj + 3) for i in range(gi - 2, gi + 3) if (i, j) in sites]
            near.sort(key=lambda s: (s[0] - px) ** 2 + (s[1] - py) ** 2)
            me = near[0]
            d0 = (me[0] - px) ** 2 + (me[1] - py) ** 2
            soft, e, side = 0, 99, None
            for s in near[1:8]:
                gap = math.hypot(s[0] - me[0], s[1] - me[1])
                far = ((s[0] - px) ** 2 + (s[1] - py) ** 2 - d0) / (2 * gap)
                soft += math.exp(-.9 * far)
                if far < e:
                    e, side = far, ((s[0] - me[0]) / gap, (s[1] - me[1]) / gap)
            e = -math.log(soft) / .9 + .35          # (its corners are worn off)
            lit = -.6 * side[0] - .8 * side[1]      # which way this edge looks
            t = me[2] + (big(x, y) > .64) - (big(x, y) < .33)
            if e < 1.15:
                t = 0 if e < .55 else 1
            elif e < 2.7:
                t = me[2] + (2 if lit > .55 else 1 if lit > .05 else 0 if lit > -.45 else -1)
            elif e < 4.4 and lit > .55:
                t = me[2] + 1
            elif small(x, y) > .86:
                t += 1
            if me[3] < .16 and e > .9:              # one that has given way
                along = (px - me[0]) * math.cos(me[4]) + (py - me[1]) * math.sin(me[4])
                off = -(px - me[0]) * math.sin(me[4]) + (py - me[1]) * math.cos(me[4]) + 2.4 * math.sin(along * .5 + me[3] * 40)
                t = 1 if abs(off) < .8 else t + 1 if .8 <= off < 1.9 else t
            out[x, y] = max(0, min(6, t))
    return out


def kerbs():
    """The road's edge: long stones, laid flush with the ground, one behind the other."""
    rnd, out = random.Random(9), {}
    for x0 in (L - KERB, R):
        y = GROUND
        while y < Y0 + HIGH:
            long = rnd.choice((21, 24, 26, 28))
            for py in range(y, min(Y0 + HIGH, y + long)):
                for px in range(x0, x0 + KERB):
                    i, j = px - x0, py - y
                    out[px, py] = 0 if j == 0 or i in (0, KERB - 1) else 5 if j == 1 else 4 if i == 1 else 2 if i == KERB - 2 or j == long - 1 else 3
            y += long
    return out


def step():
    """Where the chairs stand: a step of broad slabs behind the ground, on both sides of the road, seen from above, and its front. {(x, y): tone}"""
    rnd, out = random.Random(17), {}
    wave = noise(77, 9)
    for x0, x1 in ((X0, L), (R, X0 + WIDE)):
        x = x0
        while x < x1:
            long = rnd.choice((44, 50, 56, 62))
            end = x1 if x1 - x - long < 30 else x + long
            base = rnd.choice((3, 4, 4))
            for px in range(x, end):
                for py in range(STEP, GROUND):
                    if py < RISER:                  # what one stands on
                        t = 0 if px == x else 5 if py == STEP else base + (wave(px, py * 1.6) > .66) - (wave(px, py * 1.6) < .34)
                    else:                           # its front
                        t = 7 if py == RISER else 0 if px == x or py >= GROUND - 1 else 2 if py == RISER + 1 else 1
                    out[px, py] = t
            x = end
    return out


def dark(x, y):
    """How far a place is inside the dome (over 0: in it)."""
    return 1 - math.hypot((x + .5 - 120) / 113, (y + .5 - 104) / 97)


def ridges(x):
    """How high the hills stand there: the far ones, the near ones."""
    return 50 + 8 * math.sin(x * .0125 + 1.2) + 4 * math.sin(x * .031 + .4), 64 + 5 * math.sin(x * .019 + 2.6) + 3 * math.sin(x * .047)


def blades():
    """Grass, as it stands in the meadow: {(x, y): 5 its shade, 6, 7 its light}, and where flowers are."""
    rnd, out, heads = random.Random(12), {}, []
    clump = noise(23, 34)
    for _ in range(2900):
        x, y = rnd.choice(XS), rnd.randrange(GROUND + 4, Y0 + HIGH - 1)
        if L - KERB - 6 <= x < R + KERB + 1 or clump(x, y * 1.6) < .5 and rnd.random() < .92:
            continue
        for i, high, lean in ((0, 3, -1), (2, 4, 0), (4, 3, 1))[:rnd.choice((1, 2, 3, 3))]:
            for k in range(high):
                out[x + i + (lean if k == high - 1 else 0), y - k] = 7 if k == high - 1 else 6
        for i in range(5):
            out.setdefault((x + i - 1, y + 1), 5)
    for _ in range(620):
        x, y = rnd.choice(XS), rnd.randrange(GROUND + 5, Y0 + HIGH - 2)
        if L - KERB - 3 <= x < R + KERB + 1 or clump(x + 40, y * 1.6) < .5:
            continue
        heads.append((x, y, rnd.randrange(4), rnd.random() < .5))
    return out, heads


@functools.lru_cache(None)
def ground(light):
    """The whole picture, 800 x 400, its corner at (X0, Y0)."""
    im = Image.new('RGB', (WIDE, HIGH))
    put = im.load()
    px = At(put)
    road, edge, seat = slabs(), kerbs(), step()
    far, fine, lie = noise(11, 26), noise(12, 7), noise(13, 60)
    tones, land = STONES[light], LAND[light]
    grass, heads = blades()
    for y in YS:
        for x in XS:
            q = (x, y)
            b = (BAYER[y % 4][x % 4] + .5) / 16
            t = seat.get(q)
            if t is None and y >= GROUND or 0 <= x < W and y >= 58 and dark(x, y) > -.02:
                t = edge.get(q, road.get(q))
            if t is None and y >= GROUND:           # the meadow
                n = far(x, y * 1.5) * .5 + fine(x, y * 1.8) * .2 + lie(x, y) * .3
                k = max(0, min(4, int((n - .22) * 8.6 + (b - .5) * .7)))
                g = grass.get(q)
                px[x, y] = land[k if g is None else g]
                continue
            if t is None:
                px[x, y] = _behind(x, y, light, b)
                continue
            if light == 'night':                    # darker towards the dome
                shade = 3.0 * (1 - math.hypot((x - 120) / 190, (y - 98) / 60))
                t = max(0 if t == 0 else 1, t - (int(shade) + (shade % 1 > b))) if shade > 0 else t
            px[x, y] = tones[t]
    _trees(px, light, seat)
    if light == 'night':
        _lanterns(px)
    if light == 'marsh':
        _water(px, seat)
    if light == 'noon':
        _meadow(px, road, edge, seat, heads)
    else:
        for x, y, _, _ in heads[::3]:               # dry heads, that were flowers
            px[x, y] = land[7]
    _dome(px, light)
    return im


class At:
    """The picture's pixels by the fights' measures; what lies outside is let go."""
    def __init__(self, put):
        self.put = put

    def __getitem__(self, q):
        return self.put[q[0] - X0, q[1] - Y0]

    def __setitem__(self, q, c):
        if 0 <= q[0] - X0 < WIDE and 0 <= q[1] - Y0 < HIGH:
            self.put[q[0] - X0, q[1] - Y0] = c


swirl = noise(31, 13)
CLOUDS = (-262, 14, 1.1), (-196, 30, .8), (-134, 6, 1), (-26, 24, 1.05), (66, 2, .75), (182, 4, .8), (262, 20, 1), (330, 0, .8), (398, 26, 1.1), (470, 8, .9)          # at noon: x, its flat foot, how big
PUFFS = (-19, -3, 6.5), (-9, -6, 10), (4, -9, 12.5), (15, -4, 8.5), (23, -2, 5)


def _cloud(x, y):
    """Its colour there: heaped up, lit from the top left, and flat below."""
    for cx, foot, k in CLOUDS:
        if y > foot or abs(x - cx) > 32 * k:
            continue
        lit = [(-.6 * (x - cx - a * k) - .8 * (y - foot - b * k)) / (r * k) for a, b, r in PUFFS if math.hypot(x - cx - a * k, y - foot - b * k) <= r * k]
        if lit:
            return (254, 254, 250) if max(lit) > .1 else (232, 242, 244) if max(lit) > -.35 and y < foot - 1 else (204, 224, 234)
    return None


def _behind(x, y, light, b):
    """The sky, and the hills."""
    one, two = ridges(x)
    if y >= two or y >= one:
        body, rim = HILLS[light][int(y >= two)]
        top = two if y >= two else one
        return rim if y < top + 1.6 else body if y - top > 5 or b < .5 else tuple((p + q) // 2 for p, q in zip(body, rim)) if y - top < 3 else body
    sky = SKY[light]
    if light == 'noon':
        k = max(0, min(1.999, (y + 48) / 100 * 2 + (b - .5) * .4))
        cloud = _cloud(x, y)
        if cloud:
            return cloud
        i = int(k)
        f = int((k - i) * 5 + b) / 5
        return tuple(round(p + (q - p) * f) for p, q in zip(sky[i], sky[i + 1]))
    n = swirl(x * .5, y * 1.7)
    return sky[(n > .5) + (n > .72)]


def _trees(px, light, seat):
    """They stand behind the step. They bear leaves at noon only."""
    for cx, high, n in TREES:
        got = {}
        bare(lambda x, y, t: got.__setitem__((x, y), t), cx, STEP - 1, high, n)
        for (x, y), t in got.items():
            if y < STEP and (x, y) not in seat:
                px[x, y] = WOOD[light][t]
        if light == 'noon':
            _crown(px, cx, STEP - 1, high, n, seat)


def _crown(px, cx, foot, high, n, seat):
    rnd, lumps = random.Random(n), []
    for i in range(19):
        a = math.tau * i / 19 + rnd.uniform(-.15, .15)
        r = high * (.36 if i % 3 else .16)
        lumps.append((cx + r * math.cos(a) * 1.2, foot - high * .74 + r * math.sin(a) * .9, high * rnd.uniform(.16, .21)))
    leaf = noise(n + 90, 2.2)
    for lx, ly, r in sorted(lumps, key=lambda q: q[1]):
        for y in range(math.floor(ly - r - 2), math.ceil(ly + r + 2)):
            for x in range(math.floor(lx - r - 2), math.ceil(lx + r + 2)):
                d = math.hypot(x + .5 - lx, y + .5 - ly) / r + .3 * (leaf(x, y) - .5)
                if d < 1 and (x, y) not in seat:
                    lit = -.62 * (x - lx) / r - .74 * (y - ly) / r + .8 * (leaf(x + 9, y) - .5)
                    px[x, y] = CROWN[0 if d > .9 and lit < .2 else 4 if lit > .72 else 3 if lit > .3 else 2 if lit > -.25 else 1]


def _lanterns(px):
    """Six armies walk behind him, and each has its own light: so the ground is coloured there, each part of it as far as it is lit."""
    order = [(255, 158, 76)] + [SIX[w] for w in ('king', 'chief', 'elf', 'orc', 'queen')]
    for y in range(214, Y0 + HIGH):
        k0 = min(1, (y - 214) / 90) ** 1.35
        for x in XS:
            u = max(0, min(4.999, (x + 160) / 560 * 6 - .5))
            i, f = int(u), u - int(u)
            f = min(1, max(0, (f - .25) / .5))
            c = tuple(p + (q - p) * f for p, q in zip(order[i], order[i + 1]))
            k = k0 * (.82 + .18 * math.cos(math.tau * ((x + 160) / 560 * 6)))
            m = int(k * 6 + (BAYER[y % 4][x % 4] + .5) / 16) / 6
            if m <= 0:
                continue
            was = px[x, y]
            bright = .12 + sum(was) / 3 / 150
            glow = tuple(v * min(.92, bright) for v in c)
            px[x, y] = tuple(round(a + (max(a, b) - a) * m * .8) for a, b in zip(was, glow))


def _water(px, seat):
    """It stands a hand high: the stones shine through, and it is never quite still."""
    rnd = random.Random(8)
    line, light = STONES['marsh'][6], STONES['marsh'][7]
    for _ in range(1250):
        x, y, long = rnd.choice(XS), rnd.randrange(GROUND + 2, Y0 + HIGH - 1), rnd.choice((4, 5, 6, 8, 11))
        for i in range(long):
            px[x + i, y + (1 if i in (0, long - 1) else 0)] = light if long > 7 and 2 < i < long - 3 else line
    for x in XS:                                    # where it meets the step
        if (x, GROUND - 1) in seat:
            px[x, GROUND - 1] = light if (x * 7) % 23 < 9 else line
            px[x, GROUND] = STONES['marsh'][5]


def _meadow(px, road, edge, seat, heads):
    """What was here. Grass comes up between the stones."""
    land = LAND['noon']
    for (x, y), t in list(road.items()) + list(edge.items()):
        if t == 0 and y >= GROUND - 6 and (x * 5 + y * 3) % 7 < 3 and dark(x, y) < -.05:
            px[x, y] = land[(x + y) % 3]
    flowers = ((255, 250, 236), (250, 214, 92), (130, 160, 236), (240, 132, 128))
    for x, y, i, big in heads:
        for a, b in ((0, 0), (1, 0), (0, 1), (1, 1)) if big else ((0, 0),):
            px[x + a, y + b] = flowers[i]
        px[x, y + 2] = land[5]
    rnd = random.Random(3)
    for x in XS:                                    # and in front of the step
        if (x, GROUND - 1) in seat:
            for k in range(rnd.choice((0, 1, 2, 3, 4))):
                px[x, GROUND - k] = land[6 if k > 1 else 2]


def _dome(px, light):
    curl = noise(31, 11)
    for y in range(Y0, 112):
        for x in range(-12, W + 12):
            d = dark(x, y)
            if y > STEP - 6 and d > 0 and L - KERB <= x < R + KERB:       # the road goes on into it, for a little
                if (y - (STEP - 6)) / 34 > (BAYER[y % 4][x % 4] + .5) / 16:
                    continue
            if d > 0 and y < GROUND:
                a = math.atan2(y - 104, x - 120)
                n = curl(12 * a + 60, 40 * d + 2 * a)
                px[x, y] = (5, 4, 10) if n < .6 or d < .02 else (9, 7, 18) if n < .74 else (15, 11, 28)
                if d < .016 and curl(x, y) > .3:
                    px[x, y] = {'night': (58, 44, 104), 'marsh': (40, 92, 104), 'noon': (120, 96, 150)}[light]
            elif y < GROUND and light == 'night' and d > -.09 and -d / .09 < 1 - (BAYER[y % 4][x % 4] + .5) / 16:
                px[x, y] = (18, 13, 34)


# ---- at the very end
def dome(i):
    """240 x 100, over the road's upper end: 0 shut, 1 to 3 it parts, 4 open: what stands there."""
    base = ground('night').crop((-X0, -Y0, W - X0, 100 - Y0)).convert('RGB')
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
            keep = (y - (STEP - 6)) / 34            # the road, up to its steps
            if y > STEP - 6 and L <= x < R and keep > (BAYER[y % 4][x % 4] + .5) / 16:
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
