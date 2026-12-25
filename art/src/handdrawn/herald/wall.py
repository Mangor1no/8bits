"""The wall of Wickhaven in the siege, 240 x 304: the sky with the sun out, the parapet with its six gaps, a step along it for whoever defends it, and the wall-walk of old stone. The black army stands between the
sky and the wall, so they are two pictures: what is behind it, and the wall itself, with nothing where one looks out."""
import math

from PIL import Image

from handdrawn.colossus.drawing import mess

WIDE, HIGH = 240, 304
GAP, EACH = 22, 40                                  # so wide is a gap, and from one to the next it is so far; their middles are at 20, 60, 100 ..
TOP, SILL, FOOT, STEP = 46, 60, 74, 90              # the merlons begin, the gaps begin, the parapet's foot, the edge of the step
TAU = math.tau
SKY = (13, 10, 28), (19, 14, 38), (28, 18, 50), (42, 24, 62), (64, 31, 70), (94, 40, 74), (130, 54, 74), (170, 76, 76), (208, 112, 84)
STONE = (24, 22, 38), (35, 33, 54), (46, 43, 68), (59, 55, 84), (76, 71, 104), (100, 93, 128)
FLOOR = (30, 28, 47), (39, 37, 60), (45, 43, 68), (50, 48, 75), (58, 55, 84), (70, 67, 98)
ROSE = (128, 72, 96), (182, 104, 104)               # the light of the horizon on its edges
MOSS = (38, 45, 63), (45, 56, 71)


def noise(x, y, big, seed=5):
    """Soft hills from 0 to 1, so big."""
    x, y = x / big, y / big
    i, j = math.floor(x), math.floor(y)
    u, v = x - i, y - j
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    a, b, c, d = (mess(i + p + 40, j + q + 40, seed) for q in (0, 1) for p in (0, 1))
    return (a * (1 - u) + b * u) * (1 - v) + (c * (1 - u) + d * u) * v


def sky():
    """240 x 76: evening all round the horizon, at noon, and in the middle of it the sun that is out."""
    im = Image.new('RGB', (WIDE, 76), SKY[0])
    px = im.load()
    for y in range(76):
        for x in range(WIDE):
            k = max(0, y - 6) / 46 * 8.6 + .5 * ((x + y) % 2) - 1.2 * noise(x, y * 3, 34) * (y > 14)
            px[x, y] = SKY[max(0, min(8, int(k)))]
    for n in range(34):
        x, y = int(mess(n, 1) * WIDE), int(mess(n, 2) * 20)
        if abs(x - 120) > 16:
            px[x, y] = (150, 144, 196) if mess(n, 3) > .5 else (92, 84, 142)
    for y in range(-12, 13):                        # the black sun
        for x in range(-12, 13):
            r = math.hypot(x, y)
            if r < 6.6:
                px[120 + x, 14 + y] = (6, 4, 14)
            elif r < 7.8:
                px[120 + x, 14 + y] = (255, 246, 226) if x * .5 - y * .8 > -4 else (222, 190, 200)
            elif r < 9.2 and (x + y) % 2 == 0:
                px[120 + x, 14 + y] = (138, 92, 128)
    for x in range(WIDE):                           # hills, and Dawnlight Meadow in the dark
        h = 5 + 5 * noise(x + 400, 3, 50) + 2 * noise(x, 9, 11)
        for y in range(int(52 - h), 76):
            px[x, y] = (22, 14, 34) if y < 53 - h else (15, 11, 27)
    return im


def slabs(y):
    """The rows of the wall-walk: (where a row begins, how high it is, how far its joints are shifted)."""
    at, n = STEP, 0
    while at < HIGH:
        h = 13 + int(4 * mess(n, 71))
        if at <= y < at + h:
            return at, h, n
        at, n = at + h, n + 1


def floor(x, y):
    at, h, n = slabs(y)
    left, i = -int(26 * mess(n, 72)), 0
    while True:
        w = 20 + int(17 * mess(n * 31 + i, 73))
        if left <= x < left + w:
            break
        left, i = left + w, i + 1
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
    if mess(n * 13 + i, 75) > .86:                  # one is cracked
        c = u - (w * .3 + v * .8 + 2.2 * math.sin(v * .9))
        if abs(c) < .7:
            return FLOOR[0]
    grown = .55 * noise(x, y, 24, 4) + .45 * noise(x, y, 7, 14)
    if grown > .7 and v < h - 1:
        return MOSS[grown > .77]
    return FLOOR[max(1, min(5, tone))]


def wall():
    im = Image.new('RGBA', (WIDE, HIGH))
    px = im.load()
    for x in range(WIDE):
        g = abs((x % EACH) - EACH // 2 + .5)        # how far from the middle of a gap
        gap = g < GAP / 2
        top = SILL if gap else TOP
        for y in range(top, HIGH):
            if y < FOOT:                            # the parapet: courses of stone
                v = y - TOP
                row = v // 7
                u = (x + (row % 2) * 9 + 200) % 18
                tone = 2 + (mess((x + (row % 2) * 9 + 200) // 18, row, 3) > .5)
                if v % 7 == 0 or u == 0:
                    tone = 1
                elif v % 7 == 1:
                    tone += 1
                if not gap and g < GAP / 2 + 2:     # the side of a merlon, in the light of the sky or not
                    tone = 4 if x % EACH > EACH // 2 else 1
                c = STONE[max(0, min(5, tone))]
                if y == top:
                    c = ROSE[1] if not gap else ROSE[0]
                elif y == top + 1:
                    c = STONE[5] if not gap else STONE[4]
                elif y >= FOOT - 2:
                    c = STONE[0]
            elif y < STEP:                          # the step that they stand on
                v = y - FOOT
                u = (x + 6) % 30
                tone = 3 if v > 1 else 1
                if u == 0:
                    tone = 1
                elif u == 1 or v == STEP - FOOT - 4:
                    tone = 4
                if noise(x, y, 6, 2) > .72:
                    tone -= 1
                if v >= STEP - FOOT - 3:
                    tone = 1 if v < STEP - FOOT - 1 else 0
                c = STONE[tone]
            else:
                c = floor(x, y)
                if y < STEP + 5:                    # in the shade of the step
                    c = tuple(int(a * (.62 + .07 * (y - STEP))) for a in c)
                if y > HIGH - 7:                    # and the edge towards the town
                    c = STONE[(3, 4, 2, 2, 1, 1, 0)[y - HIGH + 7]] if (x + 11) % 26 else STONE[0]
            px[x, y] = (*c, 255)
    return im


if __name__ == '__main__':
    import sys
    o = Image.new('RGBA', (WIDE, HIGH), (0, 0, 0, 255))
    o.paste(sky(), (0, 0))
    o.alpha_composite(wall())
    o.resize((WIDE * 3, HIGH * 3), 0).save(sys.argv[1])
