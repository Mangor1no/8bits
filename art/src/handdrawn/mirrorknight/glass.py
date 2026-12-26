"""What his moves are made of, for the game (game/scripts/actors/mirrors.gd) and the preview page (page/js/combat-mirrors.js):

    sprites/enemies/mirror-knight-pool.png      the shrine's mirror pool over the temple's floor: dawn on still water, with the wall, the
                                                columns and all that stands on the floor upside down in it
    sprites/enemies/mirror-knight-cracks.png    the cracks that run through it when his smile cracks
    sprites/enemies/mirror-knight-mirror.png    a standing mirror, in cells of 40 x 72: its frame of steel, its frame of gold (he is in that
                                                one), its glass, and the light that lies on the glass
    sprites/enemies/mirror-knight-shards.png    splinters: five shapes (rows), each in four turns
    sprites/enemies/mirror-knight-blow.png      a blow that his shield throws back: a crescent, in 16 directions from the right, clockwise

    python3 -m handdrawn.mirrorknight.glass
"""
import math
import os

from PIL import Image

from builders.common import out
from builders.shatter import DARK as SHARD_DARK, PAL as SHARD_PAL, _shard
from lib.pen import Canvas, Part, compose, flat
from lib.wide import GRASS, HIGH, LEFT, RIGHT, STANDS, WIDE, X0, Y0, Temple, darker

from .palette import DARK, PAL

# ---- the pool (its picture lies as the temple's own does: lib/wide.py)
WALL = 31                                              # the first row of the floor
WATER = [(168, 112, 146), (146, 100, 144), (122, 88, 140), (100, 76, 134), (80, 66, 126), (64, 57, 114), (50, 47, 98)]        # dawn by the wall, night at our feet
BANDS = [44, 78, 118, 162, 208, 256]                   # the rows where each of these gives way to the next
COLUMNS = [('column-a.png', -5, 108), ('column-b.png', 221, 196)]       # (arena.gd: PILLARS)
CLOUDS = [(20, 50, 46, 2), (166, 70, 58, 3), (-34, 92, 38, 2), (262, 104, 44, 3), (72, 128, 64, 3), (228, 146, 38, 2), (-12, 178, 48, 3), (142, 190, 46, 2), (272, 222, 34, 2),
          (52, 234, 58, 3), (176, 262, 50, 2), (-30, 284, 40, 2), (250, 306, 48, 3), (84, 322, 60, 2)]        # light that lies on it: x, y, half as wide, half as high


def _rnd(*k):
    n = 0
    for v in k:
        n = n * 157 + int(v) + 71
    return (math.sin(n * 12.9898) * 43758.5453) % 1.0


def _wave(x, y):
    """How far a row of the water is moved aside there: ripples, a pixel or two."""
    return round(1.3 * math.sin(y * .9 + 1.2 * math.sin(x * .05)))


def _tone(x, y):
    """Which water: bands that lap over one another in long flat tongues."""
    y += 5 * math.sin(x * .045 + y * .35) + 3 * math.sin(x * .11 - y * .8)
    t = sum(y > b for b in BANDS)
    for cx, cy, a, b in CLOUDS:
        if ((x - cx - 6 * math.sin(y * .9)) / a) ** 2 + ((y - cy) / b) ** 2 < 1:
            return max(0, t - 1)
    return t


def pool():
    temple = Temple()

    def floor(x, y):                                    # there is water: where nothing stands on it, as far as the grass
        return WALL <= y < Y0 + HIGH and LEFT - 18 <= x < RIGHT + 18 and temple.what(x, y) == 0

    im = Image.new('RGBA', (WIDE, HIGH))
    q = im.load()
    above = {}                                          # what stands in the water, upside down
    for x in range(LEFT - 18, RIGHT + 18):
        for k in range(WALL):
            above[x, WALL + k] = temple.at(x, WALL - 1 - k)
        for y in range(WALL + 1, Y0 + HIGH - 1):
            kind = temple.what(x, y)
            if kind and floor(x, y + 1):                # the bank's grass, too, a few rows of it
                k = 0
                while k < (60 if kind == STANDS else 5) and y - k >= WALL and temple.what(x, y - k) == kind:
                    above[x, y + 1 + k] = temple.at(x, y - k)
                    k += 1
    here = out('sprites', 'arena')
    for name, x0, foot in COLUMNS:
        c = Image.open(os.path.join(here, name)).convert('RGBA')
        for y in range(c.height):
            for x in range(c.width):
                r = c.getpixel((x, y))
                if r[3]:
                    above[x0 + 12 - c.width // 2 + x, foot + c.height - 1 - y] = r[:3]
    line = {(136, 127, 117), (129, 119, 110), (149, 142, 128), (123, 113, 105), (132, 124, 112)}
    for y in range(WALL, Y0 + HIGH):
        for x in range(LEFT - 18, RIGHT + 18):
            if not floor(x, y):
                continue
            t = _tone(x, y)
            c = WATER[min(len(WATER) - 1, t + (temple.at(x, y) in line and _rnd(x // 7, y // 5) > .3))]        # the flags show through, faintly
            r = above.get((x - _wave(x, y), y))
            if r:
                c = tuple(round(a * .52 + b * .48) for a, b in zip(c, r))
            elif temple.what(x, y + 1) == GRASS and _rnd(x // 5, y, 3) > .35:
                c = WATER[max(0, t - 2)]                # light along the bank on our side
            elif GRASS in (temple.what(x - 1, y), temple.what(x + 1, y)):
                c = WATER[min(len(WATER) - 1, t + 1)]
            q[x - X0, y - Y0] = (*darker(c, x, y, over=62), 255)
    return im


def cracks():
    """As glass breaks: long splits from the middle of the floor out to its edges, and short ones across from one to the next."""
    im = Image.new('RGBA', (WIDE, HIGH))
    q = im.load()
    N, MID, RINGS = 9, (118, 160), (34, 72, 118, 176, 240)
    way = [math.tau * k / N + .5 * (_rnd(k, 1) - .5) for k in range(N)]

    def dot(x, y, c):
        if LEFT - 18 <= x < RIGHT + 18 and WALL < y < Y0 + HIGH - 1:
            q[x - X0, y - Y0] = c + (255,)

    def split(x0, y0, x1, y1, wide):
        n = max(1, round(max(abs(x1 - x0), abs(y1 - y0))))
        run = [(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)) for i in range(n + 1)]
        if wide:                                        # its far lip, in the shade
            for x, y in run:
                if q[x - X0, y + 1 - Y0][3] == 0 if X0 <= x < X0 + WIDE and Y0 <= y + 1 < Y0 + HIGH else False:
                    dot(x, y + 1, PAL['b'])
        for x, y in run:
            dot(x, y, PAL['e'])

    def at(k, r):
        a = way[k % N] + .22 * (_rnd(k % N, r, 2) - .5)
        return MID[0] + math.cos(a) * r, MID[1] + math.sin(a) * r * .72

    for k in range(N):
        far = [6, *RINGS, 290 + 70 * _rnd(k, 7)]
        for a, b in zip(far, far[1:]):
            split(*at(k, a), *at(k, b), True)
        for i, r in enumerate(RINGS):                   # not every one goes all the way across
            if _rnd(k, i, 9) > .42:
                (x0, y0), (x1, y1) = at(k, r), at(k + 1, r)
                t = 1 if _rnd(k, i, 4) > .5 else .55
                split(x0, y0, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, False)
    return im


# ---- a standing mirror
CW, CH, CX, GY = 40, 72, 20, 70                        # its cell, and where it stands in it


def _arch(wide, low, spring, top):
    """An arch: straight sides from `low` up to `spring`, round to `top`."""
    pts = [(-wide, low), (-wide, spring)]
    pts += [(-wide * math.cos(math.pi * k / 16), spring + (top - spring) * math.sin(math.pi * k / 16)) for k in range(1, 16)]
    return pts + [(wide, spring), (wide, low)]


def frame(gold):
    lo, mid, hi, top = ('h', 'i', 'j', 'X') if gold else ('c', 'd', 'e', 'f')
    cv = Canvas(CW, CH, CX, GY)
    p = Part(cv, 'frame')
    p.fill(_arch(16, 0, 45, 62), mid)
    p.tone(_arch(15, 0, 45, 61), lo)
    for x in (-15, -14):                                # lit from the upper left
        p.tone([(x - .5, 3), (x - .5, 47), (x + .5, 47), (x + .5, 3)], hi)
    p.tone([(-15, 45), (-13, 53), (-8, 59), (0, 62), (0, 60), (-7, 57), (-11.5, 52), (-13, 45)], hi)
    p.tone([(-18, -1), (-18, 4), (18, 4), (18, -1)], mid)                # its foot
    foot = Part(cv, 'foot')
    foot.fill([(-18, 0), (-18, 4), (18, 4), (18, 0)], mid)
    foot.tone([(-18, 2.5), (-18, 4), (18, 4), (18, 2.5)], hi)
    star = Part(cv, 'star')                             # the shrine's rising sun, as on his breast
    star.fill([(-5, 62), (0, 68.6), (5, 62), (0, 57)], mid)
    star.tone([(-3, 62), (0, 66), (1.5, 62), (0, 59)], top)
    im = flat(compose([p, foot, star], DARK), PAL)
    q = im.load()
    hole = Canvas(CW, CH, CX, GY).mask(_arch(12.5, 5, 45, 57.6)).load()
    for y in range(CH):
        for x in range(CW):
            if hole[x, y]:
                q[x, y] = (0, 0, 0, 0)
    for y in range(CH):                                 # the inner edge has its line, too
        for x in range(CW):
            if q[x, y][3] and any(0 <= x + a < CW and 0 <= y + b < CH and hole[x + a, y + b] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                q[x, y] = (*PAL['o'], 255)
    return im


def glass():
    """The night in it, deeper to its foot."""
    im = Image.new('RGBA', (CW, CH))
    q = im.load()
    hole = Canvas(CW, CH, CX, GY).mask(_arch(12.5, 5, 45, 57.6)).load()
    for y in range(CH):
        for x in range(CW):
            if hole[x, y]:
                t = (GY - y) + 3 * math.sin(x * .5) + 2 * math.sin(x * .23 + y)
                q[x, y] = (*PAL['c' if t > 47 else 'b' if t > 24 else 'a'], 255)
    return im


def light():
    """Two bars of light that lie across it, as on his shield."""
    im = Image.new('RGBA', (CW, CH))
    q = im.load()
    hole = Canvas(CW, CH, CX, GY).mask(_arch(11.5, 6, 45, 56.6)).load()
    for y in range(CH):
        for x in range(CW):
            if hole[x, y]:
                k = x + (y - 10) * .8
                if 15 <= k < 17 and y < 24 or 56 <= k < 59 and y > 34:
                    q[x, y] = (*PAL['e' if k < 40 else 'd'], 255)
                elif k == 17 and y < 20:
                    q[x, y] = (*PAL['f'], 255)
    return im


S = 15


def shards():
    im = Image.new('RGBA', (S * 4, S * 5))
    for k in range(5):
        for i in range(4):
            cv = Canvas(S, S, S // 2, S // 2)
            p = _shard(cv, k * 3 + 1, 0, 0, (5.6, 4.8, 4, 3.2, 2.4)[k], math.tau * i / 4 + k, 'glass', False)
            im.paste(flat(compose([p], SHARD_DARK), SHARD_PAL), (i * S, k * S))
    return im


Q = 30


def blow(i):
    a = math.tau * i / 16
    cv = Canvas(Q, Q, Q // 2, Q // 2)

    def turned(x, z):
        return x * math.cos(a) + z * math.sin(a), -x * math.sin(a) + z * math.cos(a)

    def moon(r, thick, n=14):                           # its belly ahead, its horns trailing
        t = [math.radians(-78 + 156 * k / n) for k in range(n + 1)]
        return [turned(r * math.cos(b) - 6, r * math.sin(b)) for b in t] + [turned((r - thick * math.cos(b) ** 1.2) * math.cos(b) - 6, r * math.sin(b) * .97) for b in reversed(t)]
    p = Part(cv, 'blow', edge='c')
    p.fill(moon(12.5, 7), 'd')
    p.tone(moon(12.5, 4.6), 'e')
    p.tone(moon(12.5, 2.6), 'f')
    return flat(compose([p.tidy(gap=0, passes=1)], DARK), PAL)


if __name__ == '__main__':
    pool().save(out('sprites', 'enemies', 'mirror-knight-pool.png'))
    cracks().save(out('sprites', 'enemies', 'mirror-knight-cracks.png'))
    sheet = Image.new('RGBA', (CW * 4, CH))
    for i, im in enumerate((frame(False), frame(True), glass(), light())):
        sheet.paste(im, (i * CW, 0))
    sheet.save(out('sprites', 'enemies', 'mirror-knight-mirror.png'))
    shards().save(out('sprites', 'enemies', 'mirror-knight-shards.png'))
    sheet = Image.new('RGBA', (Q * 16, Q))
    for i in range(16):
        sheet.paste(blow(i), (i * Q, 0))
    sheet.save(out('sprites', 'enemies', 'mirror-knight-blow.png'))
    print('wrote', out('sprites', 'enemies', 'mirror-knight-{pool,cracks,mirror,shards,blow}.png'))
