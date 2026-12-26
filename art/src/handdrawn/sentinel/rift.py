"""What the Shade Sentinel's blade does beyond its own length: the shadow that flies off it with every cleave, and the ground that
splits where he brings it straight down. From art/src:

    python3 -m handdrawn.sentinel.rift       writes to art/sprites/enemies/
        sentinel-cut.png     152 x 108, his feet at (76, 60): the shadow of one cleave, 4 drawings; a row for each of the eight
                             directions (from east clockwise), first from his right to his left, then the eight back again
        sentinel-rift.png    72 x 76, its foot at (36, 58): a piece of the split ground with the shadow bursting out of it, 7
                             drawings, 3 kinds
"""
import math

from PIL import Image

from builders.common import out
from lib.pen import Canvas, Part, compose, curve, flat, points, ribbon

from .drawing import TAU, disc, lit
from .palette import DARK, PAL

FLAT = .62                                          # the ground lies so flat
REACH, HALF = 66.0, 75.0                            # px over the ground, and degrees to either side of the way he strikes
CUT = 152, 108, 76, 60
RIFT = 72, 76, 36, 58


def hashed(*n):
    v = math.sin(sum((q + 1) * k for q, k in zip(n, (127.1, 311.7, 74.7, 53.3)))) * 43758.5453
    return v - math.floor(v)


def cut(way, back, i):
    """The crescent, i drawings after it left his blade: its head runs ahead of its tail from one side to the other, and it is thickest
    just behind its head; at the end only streaks of it are left."""
    w, h, cx, fy = CUT
    im = Image.new('RGBA', (w, h))
    head, tail = ((.55, 0), (1, .04), (1, .34), (1, .58))[i]
    px = {}
    for y in range(h):
        for x in range(w):
            gx, gy = x + .5 - cx, (y + .5 - fy + 5) / FLAT
            r = math.hypot(gx, gy)
            if not 26 < r <= REACH:
                continue
            off = (math.degrees(math.atan2(gy, gx)) - way + 180) % 360 - 180
            if abs(off) > HALF:
                continue
            u = (HALF + off) / (2 * HALF)
            u = u if back else 1 - u                # (from his right to his left; screen angles run clockwise)
            if not tail <= u <= head:
                continue
            k = (u - tail) / max(.01, head - tail)  # 0 at its tail, 1 at its head
            broad = (30, 30, 20, 11)[i] * math.sin(math.pi * min(1, k ** .7 * .86 + .06)) ** .8
            streak = hashed(int(r / 2.4), way + 9 * back)
            deep = REACH - r
            edge = broad * (.62 + .5 * streak)
            if deep > edge or i == 3 and streak < .45:
                continue
            q = deep / max(1, edge)
            px[x, y] = ('v' if deep < 1.6 and k > .45 and i < 2 else '5' if q < .3 and i < 3 else '4' if q < .62 else '3' if q < .84 else '2')
    for (x, y), ch in px.items():
        im.putpixel((x, y), (*PAL[ch], 255))
    for (x, y) in list(px):                         # its line, on the outside only: inside it thins out
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = x + a, y + b
            if q not in px and 0 <= q[0] < w and 0 <= q[1] < h and math.hypot(q[0] + .5 - cx, (q[1] + .5 - fy + 5) / FLAT) > REACH - 1:
                im.putpixel(q, (*PAL['1'], 255))
    return im


# the split: where it runs (across, down the ground); the slabs of the floor along it: (where, half as wide, half as deep, which way it is
# tilted, how far it is flung up); and the shadow that breaks out of it, trail by trail: (where, its lean, how high, how wide, its place in the sway)
SPLIT = ['-26,2! -17,6 -9,3! -2,8 7,4! 14,7 25,1! 16,-4 8,-2! 1,-7 -8,-3! -16,-6', '-25,-2! -15,4 -6,2! 2,7 10,3! 18,6 26,2! 17,-3 9,-6! 0,-3 -9,-7! -17,-3',
         '-26,1! -18,5 -10,7! 0,4 6,8! 15,3 25,-1! 18,-6 7,-3! -1,-6 -10,-2! -19,-5']
SLABS = [[(-17, 8, 8, 4, .5, 6), (13, 9, 9, 4, -.45, 8), (-13, -9, 7, 3, .35, 3), (9, -10, 9, 3, -.3, 4), (24, -3, 5, 3, -.6, 5)],
         [(-21, 5, 7, 4, .55, 7), (1, 10, 9, 4, .2, 6), (19, 7, 7, 4, -.55, 8), (-4, -10, 9, 3, .3, 3), (16, -9, 7, 3, -.4, 4)],
         [(-23, -3, 6, 3, .6, 5), (-10, 10, 8, 4, .4, 8), (17, 8, 8, 4, -.4, 6), (2, -10, 8, 3, -.25, 3), (22, -6, 6, 3, -.5, 4)]]
SMOKE = [[(-16, -.35, 30, 11, .1), (-6, -.05, 48, 14, .45), (6, .12, 38, 13, .8), (17, .4, 28, 11, .3)],
         [(-19, -.42, 24, 10, .6), (-9, -.1, 40, 13, .2), (3, .02, 50, 14, .7), (15, .32, 32, 12, .05)],
         [(-13, -.25, 40, 13, .35), (-1, -.02, 34, 13, .9), (10, .16, 48, 14, .55), (20, .42, 24, 10, .15)]]
HIGH = (.42, 1.1, 1.0, .92, .66, .34, 0)            # of its height, drawing by drawing
OPEN = (.5, 1, 1, 1, .95, .85, .7)                  # and of the split's width


def billow(cv, x, lean, tall, wide, beat, i):
    """One trail, as those that leak out of him: it swells, billows run up its sides by turns, and it thins out to a tongue."""
    p, n, flow = Part(cv, 'shadow', edge='O'), 14, i / 5
    a = math.pi / 2 - lean

    def go(t):
        wave = (1 + 5 * t) * math.sin(TAU * (1.05 * t - flow + beat))
        return x + math.cos(a) * tall * t - math.sin(a) * wave, -2 + math.sin(a) * tall * t + math.cos(a) * wave * .5
    pts = [go(k / n) for k in range(n + 1)]
    w = [wide * (1 + .24 * math.sin(TAU * (2.1 * k / n - 2 * flow + beat))) * min(1, .6 + 2 * k / n) * (1 - k / n) ** .62 for k in range(n + 1)]
    p.fill(ribbon(pts, w), '2')
    for k in range(5):
        u = ((k + 2 * flow + beat) % 5) / 5
        at, j = go(u), min(n - 1, int(u * n))
        r = wide * .36 * (1 - u) ** .5
        if r > 1.4:
            p.fill(disc(at[0] + (.34 if k % 2 else -.34) * w[j], at[1], r), '2')
    p.tone(ribbon(lit(pts, .16 * wide), [q * .52 for q in w]), '3')
    p.tone(ribbon(lit(pts[:10], .22 * wide), [q * .26 for q in w[:10]]), '4')
    if i in (1, 2):
        p.tone(ribbon(lit(pts[:6], .2 * wide), [q * .12 for q in w[:6]]), '5')
    return p.tidy()


def rift(kind, i):
    cv = Canvas(*RIFT)
    k, up = OPEN[i], HIGH[i]
    gap = Part(cv, 'gap', edge='o', crease=False)
    line = [(x * (.8 + .2 * k), z * k) for x, z in curve(points(SPLIT[kind]))]
    gap.fill(line, '1')
    gap.tone([(x * .84, z * .5) for x, z in line], '3' if i < 5 else '2')
    if i in (0, 1, 2, 3):
        gap.tone([(x * .66, z * .3) for x, z in line], '5')

    def slab(x, z, w, d, tilt, fling):              # a piece of the floor: its top, and its broken side towards us
        p = Part(cv, 'slab', edge='o')
        rise = fling * (.5, 1.5, 1.2, .7, .3, .1, .1)[i]
        tilt = tilt * (.6, 1.5, 1.3, 1.1, 1, 1, 1)[i]
        top = [(x + a * w + b * d * .4, z + rise + a * w * tilt * .55 + b * d) for a, b in ((-1, -.8), (-.86, .7), (.1, 1), (.94, .75), (1, -.7), (.05, -1))]
        side = [top[0], top[5], top[4], (top[4][0], top[4][1] - 3), (top[5][0], top[5][1] - 4), (top[0][0], top[0][1] - 3)]
        p.fill(top, 'c')
        p.fill(side, 'a')
        p.tone([top[0], top[5], top[4], (top[4][0], top[4][1] - 1.2), (top[5][0], top[5][1] - 1.2), (top[0][0], top[0][1] - 1.2)], 'b')
        p.tone([top[1], top[2], top[3], (top[3][0] - 1, top[3][1] - 1.6), (top[2][0], top[2][1] - 1.7), (top[1][0] + 1, top[1][1] - 1.6)], 'd')
        return p
    far = [slab(*s) for s in SLABS[kind] if s[1] > 0]
    near = [slab(*s) for s in SLABS[kind] if s[1] < 0]
    smoke = [billow(cv, x, lean, tall * up, wide * (.7 if i == 0 else 1 if i < 5 else .75), beat, i) for x, lean, tall, wide, beat in SMOKE[kind]] if up else []
    bits = Part(cv, 'bits', edge=None, crease=False)
    for n in range(7):                              # stones flung up, and embers
        t = (i + .6) / 5
        x = (-22 + 7.4 * n) * (.7 + .5 * t)
        z = (30 + 24 * hashed(kind, n)) * 4 * t * (1 - t) if t < 1 else -9
        if z > 3:
            bits.stamp(['cd', 'bc'] if n % 3 else ['F'], round(x), round(z))
    return flat(compose([gap] + far + smoke[::2] + smoke[1::2] + near + [bits], DARK), PAL)


if __name__ == '__main__':
    w, h = CUT[:2]
    sheet = Image.new('RGBA', (4 * w, 16 * h))
    for n in range(16):
        for i in range(4):
            sheet.paste(cut(n % 8 * 45, n > 7, i), (i * w, n * h))
    sheet.save(out('sprites', 'enemies', 'sentinel-cut.png'), optimize=True)
    w, h = RIFT[:2]
    sheet = Image.new('RGBA', (7 * w, 3 * h))
    for kind in range(3):
        for i in range(7):
            sheet.paste(rift(kind, i), (i * w, kind * h))
    sheet.save(out('sprites', 'enemies', 'sentinel-rift.png'), optimize=True)
    print('wrote sentinel-cut.png and sentinel-rift.png in', out('sprites', 'enemies'))
