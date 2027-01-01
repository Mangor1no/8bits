"""What the creatures round the town live in, and what lies about there: nests, hives, mounds of earth, toadstools, turnips. All seen from the one slant (maps/slant.py)."""
import math

import numpy as np

from maps import flora as F
from maps import goods
from maps.goods import EGGS, HAY, MUD, tone
from maps.kit import makers, trim
from maps.slant import SLANT, WOOD, Pad, hash_

LEAF = ['#22402c', '#35603a', '#4f8446', '#74a854', '#a4cc6c', '#d4ea9c']
CAP = ['#5a1e30', '#8c2a36', '#bc4238', '#dc6444', '#f09060', '#ffc890']
STEM = ['#7a5a58', '#a88870', '#d0b48e', '#ecd8b0', '#fbf0d4']
ROOT = ['#6c3050', '#a24a72', '#cc7a9c', '#e8b4c8', '#f6e6ea', '#ffffff']
GLOW = ['#8a5a30', '#c08838', '#e8b850', '#f8dc80', '#fff2b8', '#fffbe6']                   # a cap that shines a little of its own


def nest(seed=0):
    """A goose's: a low ring of straw on the ground, as broad as she is, and in it what she guards."""
    r = np.random.default_rng(seed + 20)
    p, cx, cy, rx = Pad(56, 34), 27.5, 14, 21
    p.round(cx, cy, rx, 7, lambda t, u: tone(HAY, 3.4 - u * 1.2 - t * 1.6), rx - 1.5)
    p.lid(cx, cy, rx, HAY[4])
    p.lid(cx, cy + 0.6, 15, HAY[0])
    p.lid(cx + 0.5, cy + 1.6, 13, HAY[1])
    for i, (x, y) in enumerate(((-6.5, -0.4), (1.4, -2.0), (8, 0.4), (0.6, 2.4))[:3 + seed % 2]):                        # the eggs, as big as her head
        p.disc(cx + x, cy + y, 4.1, 4.6, EGGS[0])
        p.disc(cx + x - 0.4, cy + y - 0.5, 3.1, 3.5, EGGS[1])
        p.disc(cx + x - 1.1, cy + y - 1.5, 1.1, 1.3, EGGS[2])
    for i in range(46):                                                                   # straw, laid round and round; some of it sticks out
        a, k = r.uniform(0, math.tau), r.uniform(0.80, 1.0)
        x, y, s = cx + math.cos(a) * rx * k, cy + math.sin(a) * rx * SLANT * k + (r.uniform(0, 6) if math.sin(a) > 0 else 0), r.uniform(4, 8)
        t = a + math.pi / 2 + r.uniform(-0.5, 0.5)
        p.line(x, y, x + math.cos(t) * s, y + math.sin(t) * s * SLANT, tone(HAY, r.integers(1, 6)))
    return p.ink()


def washstone(seed=0):
    """A flat stone beside the water, polished by a hundred years of elbows; a wet cloth lies on it, and its suds run off."""
    r = np.random.default_rng(seed + 60)
    p, cx, cy = Pad(54, 32), 26.5, 12
    grey = ['#3e3c54', '#585672', '#77758f', '#9593a9', '#aeadc0', '#c6c6d4']
    for dx, rx in ((-5, 18), (6, 17), (0, 19)):
        p.round(cx + dx, cy + abs(dx) * 0.1, rx, 8, lambda t, u: grey[max(0, min(5, int(3.0 - u * 1.1 - t * 1.8)))], rx - 1)
    for dx, rx in ((-5, 18), (6, 17), (0, 19)):
        p.lid(cx + dx, cy + abs(dx) * 0.1, rx, grey[4])
    for dx, rx in ((-5, 16), (6, 15), (0, 17)):
        p.lid(cx + dx, cy - 0.6 + abs(dx) * 0.1, rx, grey[5])
    for _ in range(7):                                                                    # it is wet: pale pools of light, and a hollow or two
        x, y = r.uniform(-16, 16), r.uniform(-4, 4)
        p.line(cx + x, cy + y, cx + x + r.integers(2, 6), cy + y, grey[int(r.integers(3, 5))])
    dark, mid, light = goods.LINEN[1 + seed % 4]
    x0 = cx - 11 + seed % 3 * 3
    for y in range(9):                                                                    # the cloth, folded once, one corner over the edge
        for x in range(20 - abs(y - 5) // 2):
            p.dot(x0 + x - y * 0.5, cy - 4 + y, light if y < 2 else dark if y in (5, 8) or x in (0,) else mid)
    for y in range(6):
        for x in range(7):
            p.dot(x0 - 3 + x - y * 0.2, cy + 5 + y, dark if x in (0, 6) or y == 5 else mid)
    for x, y, q in ((12, 2, 2.2), (15, -1, 1.6), (9, 4.4, 1.6), (18, 2.4, 1.2)):              # suds
        p.disc(cx + x, cy + y, q + 0.6, q * 0.8 + 0.4, '#a8c8e8')
        p.disc(cx + x - 0.3, cy + y - 0.4, q, q * 0.8, '#ffffff')
    return p.ink()


def mound(seed=0):
    """Loose earth, thrown up from below. What grows on it only looks like a radish bed."""
    r = np.random.default_rng(seed + 40)
    p, cx, foot, half = Pad(66, 46), 32.5, 38, 26 + seed % 2 * 2
    for x in range(-half, half + 1):
        u = x / half
        up = 15 * (1 - abs(u) ** 2.1) ** 0.8 * (1 + 0.14 * math.sin(x * 0.5 + seed))
        low = 7 * math.sqrt(max(0, 1 - u * u))
        for y in range(-int(up), int(low) + 1):
            t = (y + up) / (up + low + 1)
            k = 3.9 - u * 1.1 - t * 2.3 + (hash_((x + 40) // 3, (y + 40) // 2, seed) - 0.5) * 1.5
            p.dot(cx + x, foot - 8 + y, tone(MUD, max(0, k)))
    for i in range(15):                                                                   # clods, some have rolled off it
        a = r.uniform(0.1, math.pi - 0.1)
        x, y = cx + math.cos(a) * half * r.uniform(0.5, 1.12), foot - 8 + math.sin(a) * 8 * r.uniform(0.3, 1.1)
        b = r.uniform(1.4, 2.8)
        p.disc(x, y, b + 0.7, b * 0.8 + 0.5, MUD[0])
        p.disc(x - 0.3, y - 0.3, b, b * 0.75, MUD[3])
        p.dot(x - 0.8, y - 1, MUD[4])
    im = p.ink()
    q = Pad(im.width + 4, im.height + 16)
    q.im.alpha_composite(im, (2, 16))
    for i, (x, big) in enumerate(((-12, 0.8), (1, 1.0), (13, 0.78))[seed % 2:] if seed % 3 else ((-12, 0.8), (1, 1.0), (13, 0.78))):           # leaves, and under them a rosy shoulder
        u = x / half
        gx, gy = q.w / 2 + x, 16 + 15 - 15 * (1 - abs(u) ** 2.1) ** 0.8 + 4
        t = Pad(34, 34)
        for a, s, k in ((-2.5, 9, 1), (-0.64, 9, 1), (-2.1, 12, 2), (-1.05, 12, 2), (-1.57, 14, 3)):
            s *= big
            x1, y1 = 17 + math.cos(a) * s, 24 + math.sin(a) * s
            for j in range(13):
                v = j / 12
                wide = 2.5 * big * math.sin(math.pi * min(1, v * 0.86 + 0.14)) + 0.4
                t.disc(17 + (x1 - 17) * v, 24 + (y1 - 24) * v + v * v * 2.2 * abs(math.cos(a)), wide, wide, LEAF[k])
            t.line(17, 24, x1, y1 + 1, LEAF[min(5, k + 2)])
        t.disc(17, 25, 5.2 * big, 3.0 * big, ROOT[1])
        t.disc(16.4, 24.4, 3.6 * big, 1.9 * big, ROOT[2])
        t.dot(15, 23.6, ROOT[3])
        lim = t.ink('#2c2a34')
        q.over(lim, gx - lim.width / 2, gy - lim.height + 5, 2)
    return trim(q.im)


def toadstool(r=14, high=17, seed=0, ramp=CAP):
    """One: a stem as thick as an arm, a red cap with cream spots, seen from above."""
    w = int(r * 2 + 8)
    p = Pad(w, int(r * 1.45 + high + 10))
    cx, top = w / 2 - 0.5, 2
    up, ry = r * 0.98, r * SLANT
    oy = top + up
    for y in range(int(high) + 1):                                                        # its stem, in the shade of the cap
        t = y / high
        half = r * (0.27 + 0.13 * t * t)
        for x in range(-int(half + 0.5), int(half + 0.5) + 1):
            u = x / max(1, half)
            p.dot(cx + x, oy + 1 + y + half * SLANT * math.sqrt(max(0, 1 - min(1, u * u))), tone(STEM, 3.6 - u * 1.2 - (1.9 if t < 0.34 else 0)))
    cap = Pad(w, int(up + ry + 8))
    for y in range(-int(up), int(ry) + 1):
        for x in range(-int(r), int(r) + 1):
            d = (x / r) ** 2 + (y / (up if y < 0 else ry)) ** 2
            if d <= 1:
                l = 3.5 - x / r * 1.1 - (y / up if y < 0 else y / ry * 1.0 + 0.2) * 1.5
                cap.dot(cx + x, oy + y, tone(ramp, max(0.6, min(4.6, l))))
    n = np.random.default_rng(seed + 60)
    for a, k, b in ((3.9, 0.52, 0.19), (5.3, 0.50, 0.15), (2.7, 0.66, 0.13), (0.3, 0.60, 0.16), (1.55, 0.50, 0.15), (4.7, 0.02, 0.14))[:4 + (r > 10) * 2]:
        a += n.uniform(-0.25, 0.25)
        x, y = cx + math.cos(a) * r * k, oy - up * 0.16 + math.sin(a) * (up if math.sin(a) < 0 else ry) * k
        cap.disc(x, y, r * b + 0.6, r * b * 0.72 + 0.5, '#f6e4c4')
        cap.disc(x - 0.4, y - 0.4, max(0.8, r * b - 0.4), max(0.7, r * b * 0.72 - 0.4), '#fffaf0')
    im = cap.im
    p.over(im, 0, 0, 0)
    return p.ink()


def toadstools(seed=0):
    """Where toadlings come out: three that grow from one root, the biggest as high as Lio, with moss and leaves about their feet."""
    p = Pad(86, 74)
    s = 1 if seed % 2 else -1
    foot = 66
    for r, high, x, y, i in ((11, 15, 20 * s, -7, 1), (17, 21, -4 * s, 0, 0), (8, 10, 21 * s, 2, 2), (6, 7, -24 * s, 2, 3)):
        im = toadstool(r, high, seed * 5 + i)
        p.over(im, 42 + x - im.width / 2, foot + y - im.height, 3)
    for i, (x, y) in enumerate(((-13, 2), (4, 4), (28, 4), (-31, 4))):
        t = F.tuft(seed * 3 + i, F.LEAF, 5, 8)
        p.over(trim(t), 42 + x * s - t.width / 2, foot + y - trim(t).height + 2, 0)
    return trim(p.im)


def hives(seed=0):
    """Two skeps beside each other, and a third behind them: a whole people lives here."""
    a = goods.hive(seed)
    p = Pad(a.width * 2 + 8, a.height + 12)
    p.over(a, a.width // 2 + 2, 0, 0)
    p.over(a, 1, 10, 3)
    p.over(goods.hive(seed + 1), a.width + 5, 11, 3)
    return trim(p.im)


def trellis(seed=0):
    """Beans on a frame of poles, half as high again as Lio: two posts, a rail on top, thin canes between them, and up every cane a vine with leaves, red flowers for the bees, and long pods that hang down.
    One sees through between the canes: as a closed green mass it was a fir tree."""
    n = np.random.default_rng(seed + 80)
    p, x0, x1, top, foot = Pad(64, 60), 6, 57, 12, 55
    for x in (x0, x1 - 4):                                                                 # the posts
        p.box(x, top - 4, x + 4, foot, WOOD[2])
        p.box(x, top - 4, x + 1, foot, WOOD[4])
        p.box(x + 3, top - 4, x + 4, foot, WOOD[1])
        p.box(x, top - 5, x + 4, top - 3, WOOD[5])
    canes = [x0 + 12, x0 + 23, x0 + 34]
    for x in canes:
        p.box(x, top, x + 2, foot - 1, WOOD[3])
        p.box(x + 1, top, x + 2, foot - 1, WOOD[1])
    p.box(x0 - 2, top, x1 + 2, top + 4, WOOD[3])                                           # the rail
    p.box(x0 - 2, top, x1 + 2, top + 1, WOOD[5])
    p.box(x0 - 2, top + 3, x1 + 2, top + 4, WOOD[1])
    leaf = lambda x, y, k, s: (p.disc(x, y + 0.5, 3.0, 2.5, LEAF[max(0, k - 2)]), p.disc(x - 0.2, y, 2.3, 1.9, LEAF[k]), p.line(x - s * 2, y + 1, x + s, y - 1, LEAF[min(5, k + 2)]))
    for c, x in enumerate([x0 + 2, *canes, x1 - 2]):
        high = foot - 3 if 0 < c < 4 else foot - 16
        for i in range(int((high - top) / 5.4) + 2):                                       # the vine: a leaf to the left, one to the right
            y, s = high - i * 5.4, (i + c + seed) % 2 * 2 - 1
            if y < top - 5:
                break
            p.line(x - s * 1.5, y + 4, x + s * 1.5, y, LEAF[1], 1)
            leaf(x + s * 4.0 + n.uniform(-0.5, 0.5), y + n.uniform(-0.8, 0.8), 3 if i % 3 else 4, s)
    for i in range(7):                                                                     # over the rail it bushes out
        leaf(x0 + 3 + i * 7.6 + n.uniform(-1, 1), top - 1 + n.uniform(-1.5, 1.5), 4 if i % 2 else 3, i % 2 * 2 - 1)
    im = p.ink('#22302c')
    q = Pad(im.width, im.height)
    q.im.alpha_composite(im)
    ox, oy = im.width / 2 - (x0 + x1) / 2, im.height - foot - 1
    for i, (x, y) in enumerate(((13, 24), (24, 20), (35, 27), (19, 34), (42, 19), (30, 40), (46, 31))):           # the pods, in the gaps between the canes
        u, v = ox + x0 + x + n.uniform(-1, 1), oy + y
        if (i + seed) % 7 in (0, 2, 3, 5):
            q.line(u - 1, v, u, v + 9, '#33502e', 3)
            q.line(u, v, u + 1, v + 8, '#a6cc5c', 1)
            q.dot(u, v + 2, '#dcf09c')
        else:                                                                             # and the flowers
            for dx, dy, c in ((0, 0, '#d84a40'), (1, 0, '#ff9078'), (0, 1, '#a82c38'), (1, 1, '#d84a40'), (-1, 0, '#d84a40'), (0, -1, '#ffb8a0')):
                q.dot(u + dx, v + dy, c)
    return trim(q.im)


PAD = {1: '#2c5a3c', 2: '#4f8a46', 3: '#86b85c', 4: '#f6c4d4'}


def lily(seed=0):
    """A lily pad for a puddle (flora.lily is one of a pond's, in the water's own tones)."""
    a = F.lily(seed)
    p = Pad(a.shape[1], a.shape[0])
    for y, x in zip(*np.nonzero(a)):
        p.dot(x, y, PAD[int(a[y, x])])
    return p.im


def cloth(seed=0):
    """A chequered cloth spread on the grass to eat from: it lies flat, a fold runs through it, and one corner is turned back. What is left of the meal lies on it."""
    p, red, pale = Pad(86, 46), ['#8c3a3c', '#b4504a', '#cc7060'], ['#b8a48c', '#e2d2b4', '#f4e9d0']
    for y in range(38):
        lean = (y - 19) * 0.16                                                    # (the near edge lies a little to the left: nobody spreads it square)
        for x in range(74):
            wave = 1.1 * math.sin(x * 0.21 + 0.6) + 0.7 * math.sin(x * 0.5)
            u, v = x // 9, y // 5
            tone_ = red if (u + v) % 2 else pale
            k = 1 + (math.sin(x * 0.21 + 0.6) > 0.55) - (x in (0, 73) or y > 36) - (abs(x - 41 + y * 0.3) < 0.8)
            p.dot(5 - lean + x, 3 + y + wave, tone_[max(0, min(2, k))])
    for y in range(8):                                                            # the corner that the wind has turned back
        for x in range(12 - int(y * 1.4)):
            p.dot(79 - x - y * 0.4, 39 - y, pale[0] if x == 0 or y == 0 else pale[1])
    for x, y in ((30, 16), (50, 26)):                                              # two plates, one with a slice of pie
        p.disc(x, y, 6, 3.2, '#8a86a8')
        p.disc(x, y - 0.7, 6, 3.0, '#f4f0f4')
        p.disc(x, y - 0.6, 4, 1.8, '#d4cfe0')
    for j in range(4):
        for i in range(6 - j):
            p.dot(48 + i, 23 + j, '#e0a860' if j < 2 else '#a8503c')
    return p.ink()


def turnip(i=0):
    """As it was pulled out of the ground: a white root with a rosy crown, its leaves still on it. It lies, or stands."""
    p = Pad(34, 30)
    lies = i % 3
    cx, cy, a = ((19, 18, math.pi), (14, 18, 0.0), (16, 19, -math.pi / 2))[lies]
    for d, s, k in ((-0.62, 11, 1), (0.62, 11, 1), (-0.3, 13, 2), (0.3, 13, 2), (0, 14, 3)):           # the leaves
        t = a + d
        x1, y1 = cx + math.cos(t) * (s + 1), cy + math.sin(t) * (s - 1) * (0.86 if lies < 2 else 1.0)
        for j in range(5, 15):
            v = j / 14
            w = 2.4 * math.sin(math.pi * min(1, v * 0.8 + 0.1))
            p.disc(cx + (x1 - cx) * v, cy + (y1 - cy) * v, w, w * 0.9, LEAF[k])
        p.line(cx + (x1 - cx) * 0.4, cy + (y1 - cy) * 0.4, x1, y1, LEAF[min(5, k + 2)])
    p.disc(cx, cy, 6.6, 6.0, ROOT[3])                                                     # the root
    for y in range(-7, 8):
        for x in range(-8, 9):
            if (x / 6.6) ** 2 + (y / 6.0) ** 2 <= 1:
                side = x * math.cos(a) + y * math.sin(a)                                  # towards the leaves it is rosy
                light = -x * 0.12 - y * 0.2
                p.dot(cx + x, cy + y, tone(ROOT, (1.9 if side > 1.6 else 2.6 if side > 0.4 else 4.3) + light))
    for j in range(5):                                                                    # its tail
        p.dot(cx - math.cos(a) * (6 + j), cy - math.sin(a) * (6 + j) + (j > 2), ROOT[3 if j < 3 else 2])
    return p.ink()


makers(globals(), trellis='trellis', nest='nest', mound='mound', washstone='table', toadstool='mushroom', toadstools='tree', hives='hives', turnip='turnip')
