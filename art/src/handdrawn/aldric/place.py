"""The place of chapter 27, the Hollow Throne: inside the dome that opened at the end of the last chapter (shadowlio/place.py), whose broken ribs stand up beside it still. In front of the throne lies the Keepers' sun, inlaid in the floor
as large as the hall, and round it a ring with marks on it, as on a sundial. A black sun has gone before the sun: as in a real eclipse the sky is dark over it, and all round the horizon it is evening, orange and rose. Before
that light stand the six armies; Lio has brought everyone. It is painted in four lights: the eclipse, the dark when he has put that out, too, the first gold as the sun comes round again, and the morning. The sun itself is a picture of
its own (things.py), for he takes it down from there."""
import functools
import math
import random

from PIL import Image

from handdrawn.hollow.road import BAYER, noise
from handdrawn.shadowlio.place import _At
from lib.wide import HIGH, WIDE, X0, Y0

FLAT = .62
SUN = 120, 28, 21                                   # its middle, and how large: just behind his head as he sits
SEAT = 120, 76                                      # where the throne stands (things.throne)
HUB = 120, 84                                       # from here the rays in the floor go out
STEPS = (60, 79, 84, 44), (84, 87, 92, 64), (92, 94, 99, 84)                                    # three of them: where its top begins, where its front begins, and ends, and how broad to either side
FAR = 47                                            # the horizon
XS, YS = range(X0, X0 + WIDE), range(Y0, Y0 + HIGH)
LIGHT = ((255, 150, 72), (134, 212, 244), (111, 232, 212), (255, 184, 112), (255, 214, 110), (230, 240, 255))                                       # ember, frost, conch, hearth, lantern, star (Bargain.LAMPS)
ECLIPSE, DARK, GOLD, MORNING = range(4)
SKY = (((9, 7, 22), (13, 10, 30), (19, 14, 41), (28, 19, 55), (43, 26, 68), (66, 34, 80), (99, 45, 88), (142, 60, 90), (188, 84, 84), (226, 122, 86), (250, 170, 104), (255, 214, 146)),
       ((4, 4, 12), (6, 5, 16), (8, 7, 21), (10, 9, 27), (13, 12, 34), (17, 16, 42), (22, 21, 51), (27, 27, 60), (33, 34, 70), (39, 41, 80), (45, 48, 89), (54, 58, 101)),
       ((16, 12, 34), (25, 17, 46), (38, 24, 58), (56, 33, 70), (80, 43, 80), (110, 56, 86), (144, 74, 88), (180, 98, 88), (214, 130, 92), (240, 168, 106), (253, 206, 136), (255, 236, 182)),
       ((74, 84, 156), (92, 100, 170), (114, 116, 182), (140, 132, 188), (168, 148, 190), (196, 164, 186), (220, 180, 178), (238, 196, 168), (249, 211, 160), (254, 224, 164), (255, 236, 180), (255, 245, 206)))
FLOOR = (((16, 14, 29), (25, 22, 43), (35, 32, 58), (45, 42, 73), (56, 53, 88), (68, 65, 104), (86, 83, 127), (120, 118, 164)),
         ((9, 9, 20), (14, 14, 30), (19, 20, 40), (25, 26, 50), (31, 33, 60), (38, 41, 71), (48, 52, 85), (64, 70, 106)),
         ((24, 17, 32), (38, 28, 48), (54, 40, 64), (70, 54, 80), (87, 69, 96), (106, 86, 112), (134, 111, 132), (178, 152, 158)),
         ((58, 45, 74), (82, 65, 96), (108, 87, 116), (134, 110, 134), (159, 134, 150), (184, 158, 164), (212, 187, 182), (242, 222, 204)))
BRASS = (((58, 46, 52), (98, 78, 66), (142, 116, 84)), ((32, 30, 44), (44, 42, 58), (60, 58, 76)), ((176, 112, 58), (250, 190, 92), (255, 236, 164)), ((166, 116, 74), (226, 176, 104), (255, 230, 168)))
FROST = ((62, 74, 118), (112, 134, 180), (178, 202, 232)), ((36, 46, 80), (58, 74, 114), (92, 114, 158)), ((92, 88, 126), (150, 150, 178), (214, 214, 224)), None
# the rays in the floor: which way (degrees from straight ahead of the throne), how long, how broad at the root
RAYS = [(0, 330, 25), (24, 236, 16), (-24, 236, 16), (47, 430, 25), (-47, 430, 25), (66, 262, 15), (-66, 262, 15), (81.5, 540, 21), (-81.5, 540, 21)]
WAYS = [(math.sin(math.radians(a)), math.cos(math.radians(a)), long, wide) for a, long, wide in RAYS]
DIAL, OUTER = 134, 306


def far(x, y):
    """Over the ground, from the throne: how far to the right, and how far ahead of it."""
    return x + .5 - HUB[0], (y + .5 - HUB[1]) / FLAT


def edge(x):
    """The floor ends there, at its upper side."""
    return round(88 + 4 * ((x - 120) / 400) ** 2)


def hills(x):
    return FAR + 2.6 * math.sin(x * .019 + 1) + 1.6 * math.sin(x * .053 + 2)


@functools.lru_cache(None)
def slab(x, y):
    """The stones lie cornerwise, as in a great hall."""
    a, b = (x - 120) / 46, (y - 99) / 28.5
    return math.floor(a + b), math.floor(a - b)


def ray(u, v):
    """(how far inside a ray, which one), over 0: in it."""
    best = -99, 0
    for i, (s, c, long, wide) in enumerate(WAYS):
        on, off = u * s + v * c, abs(u * c - v * s)
        if 30 < on < long:
            best = max(best, (wide * (1 - on / long) - off, i))
    return best


@functools.lru_cache(None)
def ribs():
    """What is left of the dome: its ribs stand open to both sides like the petals of a flower that has withered. {(x, y): how far across, -1 on the side of the sun to 1}"""
    out = {}
    for foot, lean, high, broad in ((112, 54, 106, 9), (178, 86, 132, 11), (262, 96, 118, 12), (346, 74, 96, 11)):
        for way in (-1, 1):
            rnd = random.Random(foot * way)
            n = 160
            for i in range(n + 1):
                t = i / n
                x = 120 + way * (foot + lean * (.25 * t + .75 * t * t) - 26 * math.sin(math.pi * t) * .6)
                y = 92 - high * t
                w = broad * (1 - .8 * t ** 1.4) * .5 + (.5 if rnd.random() < .5 else 0)
                if t > .9 and way * foot % 3:        # broken off
                    break
                for k in range(-math.ceil(w), math.ceil(w) + 1):
                    if abs(k) <= w:
                        out[round(x + k), round(y)] = way * k / max(1, w)
    return out


# ---- those who have come
KINDS = ('beast', 3, -400, -150), ('sea', 2, -150, -96), ('dwarf', 0, -96, 60), ('elf', 5, 180, 330), ('human', 4, 330, 386), ('orc', 1, 386, 700)
SHAPES = {'orc': (15, 4), 'dwarf': (10, 4), 'elf': (16, 2), 'human': (13, 3), 'sea': (13, 3), 'beast': (14, 3)}


def army(x):
    return next((kind, lamp) for kind, lamp, a, b in KINDS if a <= x < b or a == 180 and 60 <= x < b)


# body, the edge that the light behind them catches, feet
TONES = ((((40, 23, 52), (150, 76, 92), (22, 14, 34)), ((30, 18, 44), (122, 62, 88), (17, 12, 30)), ((23, 15, 37), (98, 54, 88), (13, 10, 24))),
         (((16, 17, 38), (34, 37, 70), (10, 11, 26)), ((13, 13, 31), (29, 31, 62), (8, 9, 21)), ((10, 10, 25), (25, 27, 56), (6, 7, 17))),
         (((62, 36, 58), (232, 158, 98), (34, 21, 38)), ((48, 29, 50), (206, 134, 88), (27, 17, 33)), ((37, 23, 42), (176, 110, 82), (21, 14, 28))),
         (((126, 98, 132), (250, 214, 160), (88, 68, 104)), ((106, 82, 120), (246, 200, 148), (74, 57, 92)), ((88, 68, 108), (238, 184, 140), (60, 47, 80))))


def folk(put, x, y, kind, seed, tones, lamp=None, banner=None):
    rnd = random.Random(seed)
    body, rim, deep = tones
    high, wide = SHAPES[kind]

    def dot(a, b, c):
        put(x + a, y - b, c)
    for b in range(0, high - 4):
        half = wide - (b > high - 6) - (b < 1)
        for a in range(-half, half + 1):
            dot(a, b, rim if a == (-half if x > 120 else half) and b > 1 else deep if b < 2 else body)
    for b in range(high - 4, high):
        for a in range(-2, 2):
            if not (b == high - 1 and a == -2):
                dot(a, b, rim if a == (-2 if x > 120 else 1) or b == high - 1 else body)
    if kind == 'orc':
        for a in (-3, 2):
            dot(a, high - 1, rim)
            dot(a - (a < 0) + (a > 0), high, rim)
    elif kind == 'elf':
        for b in range(1, high + 2):                # with a bow
            dot(3 + (2 < b < high - 1), b, rim)
    elif kind == 'human':
        for b in range(0, high + 5):                # a spear
            dot(4, b, rim)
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
    if banner and rnd.random() < .15:               # it has two tails, and the wind is in it: to the left, as in his hair
        for b in range(high, high + 19):
            dot(4, b, rim)
        for j in range(8):
            for a in range(13 - max(0, 5 - abs(j - 3) * 2)):
                wave = (0, 0, -1, -1, -1, 0, 0, 1, 1, 1, 0, 0, 0)[a]
                dot(3 - a, high + 18 - j + wave, banner[2 if j == 0 or a in (2, 3) and j < 7 else 0 if j == 7 or a in (7, 8) else 1])
    if lamp:
        glow, big, k = lamp
        for a in range(-9, 10):
            for b in range(-8, 9):
                d = math.hypot(a, b * 1.1)
                if d < 8.6 and (1 - d / 8.6) * (.9 if big else .66) > (BAYER[(y - b) % 4][(x + a) % 4] + .5) / 16:
                    put(x + wide + a, y - high - 1 - b, tuple(round(c * k) for c in glow), True)
        for a, b in ((0, 0), (1, 0), (0, 1), (1, 1)) + (((0, 2), (1, 2)) if big else ()):
            dot(wide + a, high + b, glow)
        dot(wide, high, (255, 255, 246))


def hosts(px, state, flick):
    """They stand in rows as far as one can see, and hold their lights up: far off there are only those."""
    rib = ribs()

    def put(x, y, c, brighter=False):
        if x in XS and y in YS and y < edge(x) and (x, y) not in rib and not on_steps(x, y):
            px[x, y] = tuple(max(o, v) for o, v in zip(px[x, y], c)) if brighter else c
    rnd, n = random.Random(9), 0
    lit = (3, 11, 2, 4)[state]                      # in the dark nearly all of them have gone out
    tones = TONES[state]
    for y in range(FAR + 4, 60, 3):
        for x in range(X0 - 2 + y % 4, X0 + WIDE, 4):
            at, up = x + rnd.choice((-1, 0, 0, 1)), y + rnd.choice((0, 0, 1))
            n += 1
            for a, b, c in ((0, 0, 1), (1, 0, 1), (0, 1, 0), (1, 1, 0), (-1, 2, 2), (0, 2, 2), (1, 2, 2), (2, 2, 2)):
                put(at + a, up + b, tones[0][c])
            if n * 7 % 5 < 2 and n % lit == 0:
                put(at + 2, up, tuple(round(v * (.8 if (n + flick) % 3 else .55)) for v in LIGHT[army(at)[1]]))
    for y in (65, 71):
        for x in range(X0 - 3 + y % 7, X0 + WIDE, 7):
            at, up, near = x + rnd.choice((-1, 0, 1)), y + rnd.choice((0, 0, 1)), army(x)
            n += 1
            high = {'dwarf': 6, 'orc': 9, 'elf': 9}.get(near[0], 8)
            for b in range(high):
                for a in range(-1 - (b < high - 3), 2 - (b >= high - 2)):
                    put(at + a, up - b, tones[1][1] if a == -1 - (b < high - 3) and x > 120 or b == high - 1 else tones[1][0])
            if near[0] in ('human', 'elf') and n % 2:
                for b in range(high + 3):
                    put(at + 2, up - b, tones[1][1])
            if n % lit == 0:
                glow = LIGHT[near[1]]
                for a in range(-4, 5):
                    for b in range(-4, 5):
                        d = math.hypot(a, b)
                        if d < 4.8 and (1 - d / 4.8) * (.8 if (n + flick) % 2 else .6) > (BAYER[(up - b) % 4][(at + a) % 4] + .5) / 16:
                            put(at + 2 + a, up - high - 1 - b, tuple(round(v * .44) for v in glow), True)
                put(at + 2, up - high - 1, glow)
                put(at + 2, up - high, tuple(round(v * .86) for v in glow) if (n + flick) % 2 else glow)
    for row, y in enumerate((79, 88)):
        for x in range(X0 + 5 * row, X0 + WIDE, 12):
            at, up, (kind, lamp) = x + rnd.choice((-1, 0, 0, 1)), y + rnd.choice((0, 0, 1)), army(x)
            n += 1
            dye = [tuple(round(min(255, max(0, v - .5 * min(LIGHT[lamp])) * k + w * m)) for v, w in zip(LIGHT[lamp], tones[2][0])) for k, m in (((.34, .6), (.5, .6), (.72, .6)) if state != DARK else ((.12, .7), (.17, .7), (.24, .8)))]
            folk(put, at, up, kind, n, tones[2] if row else tones[1], (LIGHT[lamp], (n + flick) % 2 == 0, .24 if state == DARK else .4) if n % lit == 0 else None, dye)


def on_steps(x, y):
    return any(a <= y < c and abs(x + .5 - 120) < half for a, _, c, half in STEPS)


def behind(px, state, flick):
    """And at the foot of the picture stand those who came in with him. One sees their heads, from behind, and the lights they hold up."""
    rnd, n = random.Random(31), 0
    body, rim, deep = TONES[state][2]
    lit = (2, 7, 2, 3)[state]
    for y in (318, 330, 342, 352):
        for x in range(X0 + y % 9, X0 + WIDE, 13):
            at, up = x + rnd.choice((-2, -1, 0, 1, 2)), y + rnd.choice((-1, 0, 0, 1))
            kind, lamp = army(at if at < 60 or at > 180 else at + 2 * (at - 120) + (1 if at < 120 else 180))
            n += 1
            tall = {'dwarf': -4, 'orc': 3, 'elf': 2, 'beast': 1}.get(kind, 0)
            top = up - tall
            for b in range(0, 26):
                half = 3 if b < 7 else 5 + (b > 9)
                if b == 0:
                    half = 2
                for a in range(-half, half + 1):
                    if y + b < Y0 + HIGH:
                        px[at + a, top + b] = rim if b == 0 or b == 7 and abs(a) > 3 or abs(a) == half and b < 3 else body if b < 15 else deep
            if kind == 'orc':
                for a in (-4, 4):
                    px[at + a, top] = rim
                    px[at + a + (1 if a > 0 else -1), top - 1] = rim
            if kind == 'elf':
                for a in (-4, 4):
                    px[at + a, top + 3] = rim
            if n % lit == 0:                        # a light on a staff
                high = max(299, top - 13 - rnd.randrange(4))
                for b in range(high, top + 12):
                    px[at + 6, b] = rim if state != DARK else body
                glow, big = LIGHT[lamp], (n + flick) % 2 == 0
                for a in range(-9, 10):
                    for b in range(-8, 9):
                        d = math.hypot(a, b)
                        X, Y = at + 6 + a, high - 1 + b
                        if d < 8.8 and Y >= 296 and X in XS and (1 - d / 8.8) * (.9 if big else .7) > (BAYER[Y % 4][X % 4] + .5) / 16:
                            px[X, Y] = tuple(max(o, round(v * .4)) for o, v in zip(px[X, Y], glow))
                for a, b in ((0, 0), (1, 0), (0, -1), (1, -1)) + (((0, -2), (1, -2)) if big else ()):
                    px[at + 6 + a, high + b] = glow
                px[at + 6, high] = (255, 255, 246)


def ferns(px, tones, reach):
    """Frost has grown over the floor from where he sat: ferns of it, each of them out of the one before."""
    rnd = random.Random(271)

    def grow(x, y, way, long, deep):
        for i in range(long):
            X, Y = round(x), round(y)
            u, v = far(X, Y)
            if Y < 100 or math.hypot(u, v) > reach:
                return
            px[X, Y] = tones[2 if deep == 0 and i < long * .6 else 1 if deep < 2 else 0]
            if deep < 2 and i % 4 == 2 and i < long - 2:
                for side in (-1, 1):
                    grow(x, y, way + side * 56, round((long - i) * (.5 if deep == 0 else .4)) + 1, deep + 1)
            x += math.sin(math.radians(way))
            y += math.cos(math.radians(way)) * FLAT
            way += rnd.uniform(-5, 5)
    for i in range(21):
        a = -80 + 8 * i + rnd.uniform(-3, 3)
        x = 120 + math.sin(math.radians(a)) * 94 * (1 if abs(a) > 60 else 1 / max(.5, math.cos(math.radians(a))) * .9)
        x = max(120 - 86, min(120 + 86, x))
        grow(x, 100, a + rnd.uniform(-9, 9), rnd.choice((13, 18, 24, 30, 36)), 0)


@functools.lru_cache(None)
def _bare(state):
    """All of it but those who have come."""
    im = Image.new('RGB', (WIDE, HIGH))
    px = _At(im.load())
    big, small, cloud, streak = noise(3, 9), noise(5, 4), noise(21, 30), noise(33, 13)
    sky, floor, brass = SKY[state], FLOOR[state], BRASS[state]
    rib, last = ribs(), len(sky) - 1

    def tone(q):
        return random.Random(f'27 {q}').choice((-1, 0, 0, 0, 0, 1)) + (q[0] + q[1]) % 2
    for y in YS:
        for x in XS:
            b = (BAYER[y % 4][x % 4] + .5) / 16
            e = edge(x)
            if y < e:
                line = hills(x)
                if y >= line:                       # far land
                    px[x, y] = TONES[state][0][1] if y < line + 1 else TONES[state][0][0]
                else:
                    t = (y - Y0) / (line - Y0)
                    d = math.hypot(x - SUN[0], (y - SUN[1]) * 1.15)
                    k = t ** 1.9 * (last + .9)
                    if state == MORNING:
                        k = 2 + t ** 1.1 * (last - 3) + 6 * math.exp(-(d / 74) ** 2)
                    elif state != DARK:             # over the black sun it is night, and round it, too
                        k -= 2.2 * math.exp(-(d / 80) ** 2) - (2.4 if state == GOLD else 0) * math.exp(-(d / 130) ** 2)
                    c = cloud(x * .7, y * 3)        # long clouds, dark against the light behind them
                    if state == MORNING:            # and in the morning the dark itself breaks up, and is only clouds
                        k += 2.1 if c > .62 and streak(x * .5, y * 2.4) > .35 else 0
                    elif c > .6:
                        k -= 1.5 if t > .5 else .8
                    k = max(0, min(last, k))
                    px[x, y] = sky[min(last, int(k + b))]
                if (x, y) in rib:                   # what is left of the dome
                    q = rib[x, y]
                    lit = (0, 0, 2, 3)[state] + 2
                    px[x, y] = floor[lit + 1] if q < -.72 else floor[lit - 1] if q < -.2 else floor[max(0, lit - 2)]
                continue
            if y < e + 5:                           # a kerb of long stones
                d = y - e
                px[x, y] = floor[6 if d < 1 else 1 if d == 4 or (x + 3 * (x // 41)) % 41 == 0 else 4 if d < 3 else 3]
                continue
            q = slab(x, y)
            u, v = far(x, y)
            r = math.hypot(u, v)
            inside, _ = ray(u, v)
            t = 3 + tone(q) + (big(x, y) > .66) - (big(x, y) < .3)
            if inside > 0:
                t += 2
            up, left, right, down = slab(x, y - 1), slab(x - 1, y), slab(x + 1, y), slab(x, y + 1)
            if q != up:
                t = 1 if inside <= 0 else 2
            elif q != slab(x, y - 2):
                t += 1
            elif q != down:
                t -= 1
            elif small(x, y) > .84:
                t += 1
            if r > 330 and (r - 330) / 320 > b:     # far from it the light is less
                t -= 1
            if r < DIAL and state != MORNING and (DIAL - r) / 150 > b:
                t -= 1
            c = floor[max(0, min(7, t))]
            if abs(inside) < 1.05 and r > 34:       # brass runs round the rays, and in two rings round the throne
                c = brass[1 + (inside > .1 and x < 120)]
            elif -2.1 < inside <= -1.05:
                c = floor[1]
            a = math.degrees(math.atan2(u, v))
            if abs(r - DIAL) < 1.3 or abs(r - DIAL - 9) < .8:
                c = brass[2 if v > abs(u) * .4 and abs(r - DIAL) < 1.3 else 1]
            elif DIAL < r < DIAL + 9:
                c = brass[1] if abs((a + 3.75) % 7.5 - 3.75) * r < 80 else floor[2]
            elif abs(r - OUTER) < 1.2:
                c = brass[1]
            elif 1.3 <= abs(r - DIAL - 4.5) - 4.5 < 2.4 or 1.2 <= abs(r - OUTER) < 2.2:
                c = floor[1]
            if state == GOLD and c not in brass:    # its lines are lit, and the stones beside them
                g = max(0, 1 - min(abs(inside) / 7 if r > 34 else 9, abs(r - DIAL - 4.5) / 14, abs(r - OUTER) / 8))
                if g * .62 > b:
                    c = tuple(min(255, round(o + (n - o) * .3)) for o, n in zip(c, (255, 190, 96)))
            px[x, y] = c
    rnd = random.Random(6)
    for _ in range(34):                             # some of the stones have a crack
        x, y = rnd.randrange(X0 + 10, X0 + WIDE - 10), rnd.randrange(104, Y0 + HIGH - 24)
        q, way = slab(x, y), rnd.choice((-1, 1))
        while slab(x, y) == q and X0 < x < X0 + WIDE - 1 and y < Y0 + HIGH - 1 and abs(ray(*far(x, y))[0]) > 2:
            px[x, y] = floor[1]
            px[x + 1, y] = floor[5]
            x += way * rnd.choice((0, 1, 1, 0, -1))
            y += rnd.choice((0, 1, 1))
    for a, front, low, half in STEPS:               # the steps, and what is worn off them
        for y in range(a, low):
            for x in range(120 - half, 120 + half):
                b = (BAYER[y % 4][x % 4] + .5) / 16
                side = min(x - 120 + half, 119 + half - x)
                if y < front:
                    t = 4 + (y == front - 1) * 2 - (y - a < 2 and a != STEPS[0][0]) * 2 + (big(x, y) > .6)
                else:
                    t = (3 if y == front else 2) - (y == low - 1) - ((x + 17 * a) % 37 == 0)
                if side < 1:
                    t = 1 if y >= front else 5
                px[x, y] = floor[max(0, min(7, t))]
            if y >= low - 1:
                for x in range(120 - half, 120 + half):                                          # its shadow
                    if px[x, low] and low < 100:
                        px[x, low] = floor[1]
    if FROST[state]:
        ferns(px, FROST[state], 150 if state != GOLD else 96)
        rnd = random.Random(5)
        for a, front, low, half in STEPS:           # it hangs over the edges of the steps
            for x in range(120 - half, 120 + half):
                long = rnd.choice((0, 0, 0, 1, 1, 2, 3)) if state != GOLD else rnd.choice((0, 0, 0, 0, 1))
                for y in range(front - 1, front - 1 + long):
                    px[x, y] = FROST[state][2 if y < front else 1]
    return im


def ground(state, flick=0):
    """800 x 400, its corner at (X0, Y0). The lamps of those who stand there flicker."""
    im = _bare(state).copy()
    px = _At(im.load())
    hosts(px, state, flick)
    behind(px, state, flick)
    return im.convert('RGBA')
