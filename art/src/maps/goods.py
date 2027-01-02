"""What people made and what stands about with them (and with the shadows, who took a good deal of it): crates, carts, wells, stalls, tables, tents, hay, wood, boats, graves. All of it drawn for this game on
one slant (maps/slant.py): one looks down on a thing, sees its top first and its front below it."""
import functools
import math

import numpy as np
from PIL import Image

from maps import flora as F
from maps.kit import makers, rgb, trim
from maps.slant import CRATE, GREY, IRON, LINE, SLANT, WOOD, Pad, barrel as _barrel, crate as _crate, hash_, log_end, pole

BARK = F.BARK
NIGHT = ['#241c3c', '#3a2d5c', '#4c3c78', '#63529a', '#8670b8', '#b09ad8']               # the Night's cloth
CANVAS = ['#6a5468', '#a88c78', '#cbb08c', '#e4cfa6', '#f4e6c4', '#fffaea']              # and that of people
HAY = ['#7a4e24', '#a8742c', '#c99538', '#e0b44e', '#f0cf6c', '#fae59a']
STRAW = ['#5c3a24', '#8a5c28', '#b98630', '#dcae44', '#f2d066']
MUD = ['#33222e', '#573830', '#7a5238', '#a4744a', '#c8985e']
SHINGLE = ['#3a2230', '#5c3834', '#805040', '#a27050', '#c89870', '#e2bc90']
APPLES, EGGS, COALS, ROOTS, GREENS, LOAVES, PLUMS, FISH = (('#8e2c38', '#d0524a', '#ff9a7c'), ('#b49a78', '#f0e4cc', '#ffffff'), ('#16121e', '#2e2a3c', '#565470'), ('#7a4070', '#b86c96', '#f0c4d8'), ('#35583a', '#5f8f55', '#a4c868'),
                                                           ('#8a5028', '#cf8c44', '#f2c47c'), ('#46305c', '#74508c', '#b490cc'), ('#4c6684', '#84a4bc', '#d6e8ee'))


def tone(ramp, k):
    return ramp[max(0, min(len(ramp) - 1, int(k)))]


def heap(p, cx, cy, rx, ry, three, seed=0, r=3.0, step=4.6):
    """Round things in a heap, seen from above: row by row, the near ones last."""
    dark, skin, light = three
    n, y, j = np.random.default_rng(seed), cy - ry, 0
    while y <= cy + ry:
        half = rx * math.sqrt(max(0, 1 - ((y - cy) / max(ry, 1)) ** 2))
        x = cx - half + (j % 2) * step / 2
        while x <= cx + half:
            a, b = x + n.uniform(-0.5, 0.5), y + n.uniform(-0.4, 0.4)
            p.disc(a, b, r, r * 0.92, dark)
            p.disc(a - 0.3, b - 0.5, r - 0.9, r - 1.0, skin)
            p.dot(a - 1, b - 1.3, light)
            x += step
        y += step * 0.72
        j += 1


def wheel(p, cx, cy, r, seed=0.2):
    """A wheel that looks at us."""
    p.disc(cx, cy, r + 0.6, r + 0.6, LINE)
    p.disc(cx, cy, r - 0.4, r - 0.4, WOOD[4])
    p.disc(cx + 0.5, cy + 0.6, r - 0.9, r - 0.9, WOOD[3])
    p.disc(cx, cy, r - 2.6, r - 2.6, '#2a1c2a')
    for i in range(4):
        a = i * math.pi / 4 + seed
        p.line(cx - math.cos(a) * (r - 2), cy - math.sin(a) * (r - 2), cx + math.cos(a) * (r - 2), cy + math.sin(a) * (r - 2), WOOD[3 if i % 2 else 4])
    p.disc(cx, cy, 2.2, 2.2, WOOD[1])
    p.disc(cx - 0.4, cy - 0.4, 1.2, 1.2, IRON[3])


def rag(p, x, y, wide, high, seed=0, ramp=NIGHT, dark=0):
    """A torn cloth that hangs, its upper edge at y."""
    for i in range(wide):
        end, fold = high - (i * 7 + seed * 3) % 5 - (3 if (i + seed) % 6 == 0 else 0), math.sin(i * 0.9 + seed)
        for j in range(max(2, end)):
            k = 4 if fold > 0.35 else 3 if fold > -0.5 else 2
            p.dot(x + i, y + j, tone(ramp, k - dark - (j > end - 3) + (j == 0)))


# ---- boxes and barrels

def crates(seed=0):
    """Three of them: two side by side, and one on top."""
    big, small = _crate(21, 15, 10, seed), _crate(17, 13, 9, seed + 3, full=(None, GREENS, APPLES)[seed % 3])
    top = _crate(17, 12, 8, seed + 7)
    p = Pad(44, 46)
    a, b = (1, 24) if seed % 2 else (20, 1)
    p.over(small, b, 46 - small.height - 2)
    p.over(big, a, 46 - big.height)
    p.over(top, a + 2, 46 - big.height - top.height + 9, 2)
    return p.cut()


def crate(seed=0, full=None):
    return _crate(20, 15, 10, seed, full=full)


def coal(seed=0):
    return _crate(22, 13, 11, seed, full=COALS)


def barrel(seed=0, full=None):
    return _barrel(8.5, 18, seed, full)


def sacks(seed=0):
    """Flour or grain: three that lean on each other, each tied under its mouth; a little has run out of one."""
    C = ['#6a4c40', '#94744e', '#b89664', '#d2b27e', '#e8d09e', '#fbf0d0']
    p = Pad(50, 46)

    def sack(x, foot, r, lean, s):
        q = Pad(34, 38)
        cx, cy = 16, 26
        for dy in range(-12, 11):
            half = r * (math.sqrt(max(0, 1 - (dy / 11.5) ** 2)) if dy < 0 else 1 - 0.10 * (dy / 10) ** 2 - 0.5 * max(0, dy - 7) / 4)
            half = max(half, 3.4) if dy < -6 else half
            for k in range(-int(half + 0.5), int(half + 0.5) + 1):
                u = k / max(1, half)
                q.dot(cx + k + (lean * (-dy) / 12 if dy < 0 else 0), cy + dy, tone(C, (4 if u < -0.1 and dy < 2 else 3 if u < 0.5 and dy < 6 else 2) + (abs(u + 0.3) < 0.2 and dy < -3) - (u > 0.85) - (hash_(k, dy // 3, s) > 0.9)))
        for k in range(-4, 5):                                                           # its mouth: one looks into it
            h = 3 - abs(k) // 2
            q.box(int(cx + lean + k), cy - 15 - h // 2, int(cx + lean + k) + 1, cy - 11, C[5 if k < 1 else 4])
        q.box(int(cx + lean) - 2, cy - 15, int(cx + lean) + 3, cy - 14, C[1])
        q.box(int(cx + lean) - 3, cy - 12, int(cx + lean) + 4, cy - 10, '#8a4034')
        q.box(int(cx + lean) - 3, cy - 12, int(cx + lean) + 1, cy - 11, '#c06a50')
        im = q.ink()
        p.over(im, x - im.width // 2, foot - im.height, 3)
    sack(25, 33, 9, 0, seed)
    sack(12, 44, 9, -2, seed + 1)
    sack(36, 45, 9.5, 2, seed + 2)
    for i in range(10):
        p.box(41 + i % 6, 43 + i % 3, 43 + i % 6, 44 + i % 3, '#fff6e0' if i % 3 else '#e4d4b0')
    return trim(p.im)


LINEN = (('#aaa4c0', '#dcd8e8', '#ffffff'), ('#4a68a8', '#7ca0dc', '#bcd6f8'), ('#b45a80', '#e48cae', '#facada'), ('#b88a38', '#ecc460', '#fce8a4'), ('#4c7a4c', '#78a868', '#b0d494'))


def basket(seed=0, linen=False):
    """A round basket, one looks into it from above: apples or eggs for the market, or the washing from the lines beside it."""
    p, cx, cy = Pad(34, 40), 16.5, 9.5 + 4 * linen
    three = (EGGS, APPLES, PLUMS, LOAVES, GREENS, ROOTS)[seed % 6]

    def weave(t, u):
        over = (int(t * 5.99) + int((math.asin(u) / math.pi + 0.5) * 9.99)) % 2
        return STRAW[max(0, (3 if u < 0.1 else 2) - (0 if over else 1) - (u > 0.72) - (t > 0.9))]
    p.round(cx, cy, 13.6, 13, weave, 10.6)
    p.lid(cx, cy, 14.4, STRAW[3])
    p.lid(cx, cy, 13.4, STRAW[1])
    p.lid(cx, cy + 0.6, 11.8, '#3f2620')
    if linen:                                                                            # a sheet as it was thrown in, its folds and corners
        dark, mid, light = LINEN[0]
        top = (0, -2, -4, -5, -7, -8, -9, -8, -9, -10, -11, -10, -9, -7, -8, -9, -8, -6, -6, -4, -3, -1, 0)       # its upper edge, column by column: peaks, not a ball
        for i, y0 in enumerate(top):
            for y in range(y0, 5):
                fold = (i * 2 + y * 3 + seed * 5) % 13
                p.dot(cx - 11 + i, cy + y, light if y <= y0 + 1 or fold in (4, 5) else dark if fold in (0, 1) and y > y0 + 2 else mid)
    else:
        heap(p, cx, cy - 1.4, 8.8, 3.6, three, seed, 3.5, 5.6)
    for k in range(40):                                                                  # the near rim lies before them
        a = math.pi * k / 39
        for d, one, two in ((0, 4, 3), (1, 3, 2), (2, 1, 0)):
            p.dot(cx - 13.9 * math.cos(a), cy + 5.8 * math.sin(a) + d, STRAW[one if k % 4 < 2 else two])
    if linen:                                                                            # and two more that hang out over it: a shirt by its sleeve, a towel
        for (x0, wide, high, up), (dark, mid, light) in zip(((-10, 7, 13, 7), (4, 6, 10, 6)), (LINEN[1 + seed % 4], LINEN[1 + (seed + 2) % 4])):
            for y in range(-up, high - up + 3):
                for x in range(wide + (y < -2)):
                    u = cx + x0 + x + (y * 0.25 if x0 > 0 else -y * 0.2)
                    edge = math.sqrt(max(0, 1 - ((u - cx) / 13.9) ** 2)) * 5.8
                    p.dot(u, cy + y + edge * (0.5 if y > -3 else 0.25), dark if x == wide - 1 or y == high - up + 2 else light if x == 1 or y == -up else dark if x == wide // 2 and y > 0 else mid)
    return p.ink()


def tub(seed=0):
    """A wooden wash tub, full of suds."""
    p, cx, cy = Pad(40, 40), 19.5, 10

    def staves(t, u):
        a = math.asin(u) / math.pi + 0.5
        if 0.14 < t < 0.28 or 0.66 < t < 0.80:
            return IRON[4 if 0.15 < a < 0.35 else 3 if a < 0.6 else 2]
        return tone(WOOD, (4 if 0.1 < a < 0.4 else 3 if a < 0.66 else 2) - (int(a * 12) != int((a + 0.035) * 12)) - (t > 0.9))
    p.round(cx, cy, 16.5, 15, staves, 14.6)
    p.lid(cx, cy, 17, WOOD[5])
    p.lid(cx, cy + 0.5, 15.4, WOOD[1])
    p.lid(cx, cy + 1.0, 14.6, '#5b97b8')
    p.disc(cx - 4, cy + 3.4, 8, 2.2, '#86bdd0')
    for x, y, r in ((-7, -1.6, 4.0), (0, -3.2, 4.6), (7, -1, 3.6), (2, 1.6, 3.6), (-5, 2, 2.9), (10, 1.6, 2)):
        p.disc(cx + x, cy + y, r, r * 0.78, '#bcd8ea')
        p.disc(cx + x - 0.5, cy + y - 0.7, r * 0.8, r * 0.58, '#e4f2fa')
        p.disc(cx + x - 1, cy + y - 1.2, r * 0.45, r * 0.34, '#ffffff')
    return p.ink()


def hive(seed=0):
    """A skep of straw on its bench."""
    p = Pad(32, 46)
    for x in (4, 23):
        p.box(x, 34, x + 4, 45, WOOD[2])
        p.box(x, 34, x + 1, 45, WOOD[4])
    p.boards(1, 23, 30, 32, WOOD, 4, 4, seed)
    p.box(1, 32, 30, 36, WOOD[2])
    p.box(1, 32, 30, 33, WOOD[4])
    p.seal()
    d = Pad(26, 34)
    for y in range(30):                                                                  # rings of straw, one on the other
        r = 10.4 * math.sqrt(max(0, 1 - ((15 - y) / 15.0) ** 2)) if y < 15 else 10.4
        for x in range(-11, 12):
            if abs(x) < r:
                bow = 4.8 * (math.sqrt(max(0, 1 - (x / 11) ** 2)) - 1)
                if y > 27 + bow:
                    continue
                v = (y - bow) % 5
                d.dot(12 + x, 1 + y, tone(HAY, (4 if x < 0 and y < 15 else 3 if x < 5 else 2) + (y < 7) - (v < 1) * 2))
    d.disc(12, 23, 2.8, 2.6, '#33222e')
    d.lies(lambda X, Y: Y < 8)                                                           # snow lies on its crown
    im = d.ink('#7a4e24')                                                                # (the dark of its own straw, no black)
    p.over(im, 16 - im.width // 2, 0, 4)
    return p.cut()


# ---- on wheels

def cart(seed=0, load=0):
    """A farmer's cart on two wheels, its shafts to the right: one looks down into its bed; of the far wheel one sees only the upper rim. `load`: 1 hay, 2 turnips, or nothing."""
    q = Pad(96, 62)
    wheel(q, 35, 15, 11)
    for y in (26, 35):                                                                   # the shafts, down to the ground
        q.line(60, y - 1, 90, y + 9, WOOD[1], 4)
        q.line(60, y - 1, 90, y + 8, WOOD[4], 2)
    q.line(87, 34, 89, 44, WOOD[3], 3)
    q.seal()
    b = Pad(62, 40)
    b.boards(4, 4, 58, 21, WOOD, 3, 4, seed)                                                # its bed, its four boards
    b.dim(4, 4, 58, 9, 0.7)
    b.dim(4, 4, 8, 21, 0.8)
    if load == 1:
        r = np.random.default_rng(seed)
        for i in range(560):
            a, s = r.uniform(0, math.tau), math.sqrt(r.random())
            x, y = 31 + math.cos(a) * s * 27, 10 + math.sin(a) * s * 10
            lit = 3.4 - math.cos(a) * s - math.sin(a) * s * 1.6 + r.uniform(-0.8, 0.8)
            b.line(x - 2, y, x + 2, y + r.integers(-1, 2), tone(HAY, lit))
    elif load == 2:
        heap(b, 31, 12, 23, 5.5, ROOTS, seed, 4, 6.4)
    for x0, y0, x1, y1 in ((1, 1, 4, 23), (58, 1, 61, 23), (1, 20, 61, 23)) + (((1, 1, 61, 4),) if load != 1 else ()):
        b.box(x0, y0, x1, y1, WOOD[5])
        b.box(x0, y1 - 1, x1, y1, WOOD[4])
    b.boards(1, 23, 61, 36, WOOD, 3, 5, seed + 3)
    b.box(1, 23, 61, 24, WOOD[4])
    for x in (7, 29, 52):
        b.box(x, 22, x + 3, 37, WOOD[2])
        b.box(x, 22, x + 1, 37, WOOD[4])
    b.seal()
    q.over(b.im, 3, 14, 3)
    w = Pad(26, 26)
    wheel(w, 12.5, 12.5, 11)
    q.over(w.im, 22, 36, 3)
    return trim(q.im)


def barrow(seed=0, load=None):
    """A wheelbarrow: its tray from above, the wheel before it, two handles."""
    q = Pad(56, 44)
    for y0, y1 in ((13, 17), (23, 27)):
        q.line(14, y0, 51, y1, WOOD[2], 3)
        q.line(14, y0, 51, y1, WOOD[5], 1)
    for x, y in ((37, 19), (37, 29)):
        q.box(x, y, x + 3, y + 10, WOOD[2])
        q.box(x, y, x + 1, y + 10, WOOD[4])
    q.disc(6, 26, 3.6, 9, WOOD[1])
    q.disc(5.4, 25.4, 2.6, 8, WOOD[3])
    q.disc(6, 26, 1.4, 5.5, '#2a1c2a')
    q.disc(6, 26, 1.2, 1.6, IRON[3])
    q.seal()
    t = Pad(34, 34)
    for y in range(16):
        a, b = 1 + (15 - y) // 5, 32 - (15 - y) // 7
        t.box(a, 2 + y, b, 3 + y, WOOD[5 if y < 2 else 4])
        if 1 < y < 14:
            t.box(a + 2, 2 + y, b - 2, 3 + y, WOOD[1 if y < 6 else 2])
    heap(t, 16, 8, 11, 4, load or (COALS, ROOTS, GREENS, ('#573830', '#7a5238', '#a4744a'))[seed % 4], seed, 3.2, 5)
    t.box(1, 16, 32, 18, WOOD[5])
    t.boards(1, 18, 32, 28, WOOD, 3, 5, seed)
    t.seal()
    q.over(t.im, 7, 5, 3)
    return trim(q.im)


def wagon(seed=0):
    """A farmer's wagon that broke down: a wheel has come off and lies before it, it has sunk to that corner."""
    q = Pad(118, 84)
    wheel(q, 24, 15, 11)
    q.line(78, 34, 112, 50, WOOD[1], 4)
    q.line(78, 34, 112, 49, WOOD[4], 2)
    q.seal()
    lean = lambda x: round(x * 0.10)                                                     # (it stands lower on its right)
    bed = Pad(78, 26)
    bed.boards(0, 0, 78, 24, WOOD, 3, 4, seed)
    bed.dim(0, 0, 78, 7, 0.66)
    bed.dim(0, 0, 5, 24, 0.8)
    heap(bed, 52, 14, 20, 6, ROOTS, seed, 4, 6.4)
    for x0, y0, x1, y1 in ((0, 0, 78, 3), (0, 0, 3, 24), (75, 0, 78, 24), (0, 21, 78, 24)):
        bed.box(x0, y0, x1, y1, WOOD[5])
        bed.box(x0, y1 - 1, x1, y1, WOOD[4])
    side = Pad(78, 15)
    side.boards(0, 0, 78, 15, WOOD, 3, 5, seed + 2)
    side.box(0, 0, 78, 1, WOOD[5])
    for x in (5, 37, 69):
        side.box(x, 0, x + 3, 15, WOOD[2])
        side.box(x, 0, x + 1, 15, WOOD[4])
    b = Pad(80, 54)
    for x in range(78):
        b.im.paste(bed.im.crop((x, 0, x + 1, 24)), (x + 1, 1 + lean(x)))
        b.im.paste(side.im.crop((x, 0, x + 1, 15)), (x + 1, 25 + lean(x)))
    b.seal()
    q.over(b.im, 2, 15, 3)
    w = Pad(26, 26)
    wheel(w, 12.5, 12.5, 11)
    q.over(w.im, 12, 42, 3)
    off = Pad(36, 26)                                                                    # the one that came off lies flat
    for r, c in ((14, WOOD[2]), (13, WOOD[4]), (10, '#3a2a30')):
        off.lid(17, 9, r, c)
    for i in range(4):
        a = i * math.pi / 4 + 0.3
        off.line(17 - math.cos(a) * 11, 9 - math.sin(a) * 5.2, 17 + math.cos(a) * 11, 9 + math.sin(a) * 5.2, WOOD[4])
    off.disc(17, 9, 2.4, 1.4, WOOD[1])
    q.over(off.ink(), 72, 58, 2)
    return trim(q.im)


# ---- of stone

def _courses(ramp, rows, cols, seed=0, k=3):
    """Dressed stone round something: `rows` courses, `cols` stones in half of it."""
    def skin(t, u):
        a = math.asin(u) / math.pi + 0.5
        j = min(rows - 1, int(t * rows))
        i, f = divmod(a * cols + (j % 2) * 0.5, 1)
        v = t * rows - j
        own = hash_(int(i), j, seed)
        q = k + (own > 0.7) - (own < 0.25) + (a < 0.34) - (a > 0.68) - (a > 0.88)
        if f < 1.2 / max(4, 60 / cols) or v > 1 - 0.9 / 6:
            q = 1
        elif v < 0.2:
            q += 1
        return tone(ramp, q)
    return skin


def well(seed=0):
    """A town's or a farm's well: a ring of stone with water far down in it, a windlass, a bucket, and a little roof of its own."""
    p, cx, cy = Pad(56, 60), 27, 14
    p.round(cx, cy, 21, 20, _courses(GREY, 3, 6, seed), 22)
    p.lid(cx, cy, 21.5, GREY[5])
    for i in range(14):                                                                  # the joints of its rim
        a = i * math.tau / 14 + 0.2
        p.line(cx + math.cos(a) * 16, cy + math.sin(a) * 16 * SLANT, cx + math.cos(a) * 21, cy + math.sin(a) * 21 * SLANT, GREY[3])
    p.lid(cx, cy, 15.5, GREY[2])
    for y in range(-8, 9):                                                               # one sees the far side of its shaft, and low down the water
        for x in range(-15, 16):
            if (x / 14.6) ** 2 + (y / 6.6) ** 2 < 1:
                w = (x / 14.6) ** 2 + ((y - 4.5) / 6.6) ** 2 < 1
                p.dot(cx + x, cy + y, ('#3f7a9a' if abs(y - 4) < 1 and x < 2 else '#28506e' if y > 1 else '#1c3550') if w else GREY[1 if y > -4 or x > 6 else 2])
    p.seal()
    q = Pad(66, 96)
    q.im.alpha_composite(p.im, (5, 38))
    cx, cy = 32, 52
    for s in (-1, 1):                                                                    # the two posts that bear the roof
        x = cx + s * 18 - 2
        q.box(x - 1, cy - 38, x + 5, cy + 4, LINE)
        q.box(x, cy - 38, x + 4, cy + 3, WOOD[3])
        q.box(x, cy - 38, x + 1, cy + 3, WOOD[4])
        q.box(x + 3, cy - 38, x + 4, cy + 3, WOOD[1])
    q.box(cx - 16, cy - 22, cx + 17, cy - 17, LINE)                                            # the windlass
    q.box(cx - 16, cy - 21, cx + 17, cy - 18, WOOD[3])
    q.box(cx - 16, cy - 21, cx + 17, cy - 20, WOOD[5])
    for x in range(-5, 6, 2):
        q.box(cx + x, cy - 22, cx + x + 1, cy - 17, '#e8dcb8')
    q.box(cx, cy - 17, cx + 1, cy - 8, '#e8dcb8')
    bucket = Pad(14, 16)
    bucket.round(6, 3, 5, 7, lambda t, u: IRON[3] if 0.3 < t < 0.5 else WOOD[4 if u < -0.2 else 3 if u < 0.5 else 2], 4)
    bucket.lid(6, 3, 5.2, WOOD[5])
    bucket.lid(6, 3.3, 3.8, '#3f7a9a')
    q.over(bucket.ink(), cx - 6, cy - 9, 2)
    roof = little_roof(54, 20, SHINGLE, seed)
    q.over(roof, cx - roof.width // 2, 0, 4)
    return trim(q.im)


def little_roof(wide, high, ramp, seed=0):
    """Shingles over something small: the slope that looks at us, the ridge over it, and the board along its edge."""
    p = Pad(wide, high + 5)
    for y in range(high):
        row, v = divmod(y, 5)
        for x in range(wide):
            u = (x + row % 2 * 3) % 7
            n = hash_(row, (x + row % 2 * 3) // 7, seed)
            k = 3 + (n > 0.66) - (n < 0.2) - (y > high * 0.72)
            k -= 2 if v == 4 else 1 if u == 0 else -1 if v == 0 and u < 4 else 0
            p.dot(x, 2 + y, tone(ramp, k))
    p.box(0, 0, wide, 2, ramp[5])
    p.box(0, 2, wide, 3, ramp[1])
    for x in range(4, wide, 8):
        p.box(x, 0, x + 1, 2, ramp[3])
    p.box(0, high + 2, wide, high + 5, WOOD[2])
    p.box(0, high + 2, wide, high + 3, WOOD[4])
    for x0, c in ((0, WOOD[4]), (1, WOOD[2]), (wide - 2, WOOD[2]), (wide - 1, WOOD[1])):
        p.box(x0, 2, x0 + 1, high + 5, c)
    return p.ink()


def grave(i=0):
    """A headstone: one sees how thick it is, from above; what was written on it, and the grass at its foot."""
    w, h = (15, 17, 14, 16, 13)[i % 5], (19, 17, 21, 16, 18)[i % 5]
    R = ['#33304c', '#4c5470', '#67738f', '#8592aa', '#a8b6c8', '#ccd8e2']
    p = Pad(w + 8, h + 12)

    def inside(x, y):
        u = abs(x + 0.5 - w / 2) / (w / 2)
        if i % 5 in (0, 2):
            return y >= h * 0.42 - math.sqrt(max(0, 1 - u * u)) * h * 0.42
        if i % 5 == 1:
            return y >= 2 * (u > 0.66)
        if i % 5 == 3:
            return y >= u * h * 0.34
        return y >= 3 * (u > 0.5)
    for y in range(h):
        for x in range(w):
            if inside(x, y):
                for d in range(4):                                                       # its back edge lies further up: it is as thick as a hand is broad
                    p.dot(4 + x, 2 + y + 3 - d, R[5 if d > 1 else 4])
    for y in range(h):
        for x in range(w):
            if inside(x, y):
                k = 3 - (x > w - 4) + (x < 2) - (y > h - 4) - (hash_(x // 2, y // 2, i) > 0.88)
                p.dot(4 + x, 5 + y, R[max(1, k)])
    for y, a, b in ((h * 0.42, 3, w - 4), (h * 0.58, 4, w - 3), (h * 0.74, 3, w - 6)):
        p.box(4 + a, int(5 + y), 4 + b, int(6 + y), R[1])
    im = p.ink()
    q = Pad(im.width + 6, im.height + 3)
    q.im.alpha_composite(im, (3, 0))
    r = np.random.default_rng(i)
    for x in range(1, q.w - 1, 2):
        n = int(r.integers(3, 7))
        for d in range(n):
            q.dot(x + (d > 2) * int(r.integers(-1, 2)), q.h - 1 - d, F.LEAF[2 if d < 1 else 4 if d > n - 2 else 3])
    return q.im




def altar(seed=0):
    """A slab on two blocks, its cloth hangs down in front; candles that burn violet stand on it."""
    S, out = GREY, Pad(84, 76)
    for x in (13, 55):
        out.box(x, 46, x + 16, 70, S[2])
        out.box(x, 46, x + 3, 70, S[3])
        out.box(x, 46, x + 16, 51, S[1])
        out.box(x + 13, 46, x + 16, 70, S[1])
    out.seal()
    t = Pad(78, 34)
    for y in range(18):
        for x in range(74):
            t.dot(1 + x, 1 + y, S[4 + (y < 1 or x < 1) - (hash_(x // 3, y // 2, 4) > 0.90)])
    t.box(1, 19, 75, 28, S[2])
    t.box(1, 19, 75, 20, S[5])
    t.box(1, 27, 75, 28, S[1])
    for a, b, c, d, k in ((51, 1, 55, 7, 2), (55, 7, 52, 13, 2), (52, 13, 56, 19, 2), (56, 19, 53, 28, 0)):
        t.line(a, b, c, d, S[k])
    t.seal()
    out.over(t.im, 4, 22, 4)
    c = Pad(30, 48)                                                                      # the runner: flat on the slab, then down over its edge
    for x in range(24):
        fold = math.sin(x * 0.8 + 1)
        for y in range(18):
            c.dot(1 + x, 1 + y, NIGHT[5 if x in (1, 22) else 4])
        for y in range(18, 18 + 22 - (x * 5) % 4):
            c.dot(1 + x, 1 + y, NIGHT[5 if x in (1, 22) else 3 if fold > 0 else 2])
    c.disc(12.5, 28, 6, 6, NIGHT[5])                                                       # (the moon that the Night has for a sign)
    c.disc(14.5, 27, 5, 5, NIGHT[3])
    out.over(c.ink(), 29, 22, 2)
    for x, y, h in ((10, 30, 10), (19, 36, 7), (13, 40, 5), (62, 29, 11), (70, 35, 7), (64, 40, 6)):
        out.box(x - 1, y - h - 1, x + 5, y + 1, LINE)
        out.box(x, y - h, x + 4, y, '#e0d2ec')
        out.box(x + 3, y - h, x + 4, y, '#b8a6d0')
        out.box(x, y - h, x + 4, y - h + 2, '#fbf4ff')
        for dy, row in enumerate(('.vV.', 'vVwv', '.ww.')):
            for dx, ch in enumerate(row):
                if ch != '.':
                    out.dot(x + dx, y - h - 3 + dy, {'v': '#a070f0', 'V': '#d0a4ff', 'w': '#fdf4ff'}[ch])
    return trim(out.im)


# ---- of wood

def bench(seed=0):
    """Its seat from above, and its back behind it."""
    p = Pad(40, 30)
    for x in (4, 31):                                                                    # what bears its back
        p.box(x, 9, x + 4, 15, WOOD[1])
    p.box(1, 1, 38, 10, WOOD[3])
    p.box(1, 1, 38, 3, WOOD[5])
    p.box(1, 6, 38, 7, WOOD[1])
    p.box(1, 9, 38, 10, WOOD[1])
    for x in (4, 31):
        p.box(x, 21, x + 4, 28, WOOD[2])
        p.box(x, 21, x + 1, 28, WOOD[4])
    p.boards(1, 13, 38, 20, WOOD, 4, 4, seed)
    p.box(1, 13, 38, 14, WOOD[2])
    p.box(1, 20, 38, 23, WOOD[2])
    p.box(1, 20, 38, 21, WOOD[3])
    return p.ink()


def table(seed=0):
    """A round table for two or three, as high as Lio's belt ("The table is quite huge in size": it had been as high as he is): a mug, a loaf on a plate; under it the foot it stands on."""
    p, cx = Pad(36, 32), 17
    p.disc(cx, 25, 6.6, 3.2, WOOD[1])
    p.disc(cx, 24.4, 5.8, 2.5, WOOD[3])
    p.box(cx - 2, 15, cx + 3, 24, WOOD[2])
    p.box(cx - 2, 15, cx - 1, 24, WOOD[3])
    p.seal()
    t, cx, cy, r = Pad(34, 24), 16, 8, 13
    t.round(cx, cy, r, 3, lambda a, u: WOOD[1 if a > 0.7 else 3 if u < 0.2 else 2])
    t.lid(cx, cy, r, WOOD[5])
    for y in range(-6, 7):
        for x in range(-r, r + 1):
            if (x / (r - 1.1)) ** 2 + (y / (r * SLANT - 0.9)) ** 2 < 1:
                t.dot(cx + x, cy + y, WOOD[2 if (y + 20) % 4 == 0 else 5 if (y + 20) % 4 == 1 and hash_(x // 5, y, seed) > 0.5 else 4])
    x, y = cx + 7, cy + 1
    t.disc(x, y, 2.6, 3.2, LINE)
    t.disc(x, y + 0.4, 1.8, 2.4, '#c08a3c')
    t.disc(x, y - 1.5, 2.0, 1.1, '#fff6e4')
    t.disc(cx - 3, cy - 0.6, 4.6, 2.5, '#b8a8b0')
    t.disc(cx - 3, cy - 1, 4.1, 2.0, '#f4eee2')
    t.disc(cx - 3, cy - 2, 2.9, 1.9, '#8a5028')
    t.disc(cx - 3.2, cy - 2.4, 2.3, 1.4, '#dc9c50')
    im = t.ink()
    p.over(im, 17 - im.width // 2, 0, 3)
    return trim(p.im)


def board(seed=0):
    """The notice board on the square, under a little roof."""
    q = Pad(60, 62)
    for x in (10, 46):
        q.box(x, 14, x + 4, 60, WOOD[3])
        q.box(x, 14, x + 1, 60, WOOD[4])
        q.box(x + 3, 14, x + 4, 60, WOOD[1])
    q.box(7, 14, 53, 46, WOOD[1])
    q.boards(8, 15, 52, 45, WOOD, 3, 6, 2)
    for x, y, w, h, c in ((11, 22, 11, 15, '#fff6e4'), (24, 23, 13, 9, '#f0dcae'), (39, 22, 10, 16, '#fff6e4'), (25, 35, 10, 8, '#dcecf6')):
        q.box(x, y + 1, x + w, y + h + 1, WOOD[1])
        q.box(x, y, x + w, y + h, c)
        for k in range(y + 3, y + h - 1, 2):
            q.box(x + 2, k, x + w - 2, k + 1, '#a08a90')
        q.dot(x + w // 2, y + 1, '#d0524a')
    q.seal()
    roof = little_roof(56, 14, ['#4e1228', '#7c1c2c', '#a83030', '#cc4c36', '#ea7e5c', '#f8b08c'], seed)
    q.over(roof, 30 - roof.width // 2, 0, 4)
    return trim(q.im)


def stall(ramp, seed=0):
    """A market stall: a cloth on four posts that slopes down to us, and before it the table with what there is to buy."""
    q = Pad(66, 80)
    for x in (4, 58):                                                                    # the posts
        q.box(x, 20, x + 4, 78, WOOD[3])
        q.box(x, 20, x + 1, 78, WOOD[4])
        q.box(x + 3, 20, x + 4, 78, WOOD[1])
    q.box(8, 30, 58, 54, '#3c2a34')
    q.seal()
    t = Pad(60, 36)                                                                      # the table
    t.boards(1, 1, 59, 14, WOOD, 4, 4, seed)
    wares = [(APPLES, GREENS, ROOTS), (LOAVES, LOAVES, EGGS), (FISH, FISH, GREENS), (PLUMS, APPLES, LOAVES), (ROOTS, GREENS, EGGS)][seed % 5]
    for i, three in enumerate(wares):
        x = 3 + i * 19
        t.box(x, 2, x + 17, 13, CRATE[1])
        t.box(x + 1, 2, x + 16, 12, CRATE[4])
        t.box(x + 2, 3, x + 15, 11, CRATE[1])
        heap(t, x + 8, 6, 5.6, 2.6, three, seed + i, 2.9, 4.6)
        t.box(x + 1, 11, x + 16, 13, CRATE[5])
    for x in range(58):                                                                  # a cloth of the same colour hangs over its edge
        fold = math.sin(x * 0.7 + seed)
        t.box(1 + x, 14, 2 + x, 32 - (1 if x % 8 in (0, 7) else 0), ramp[2 if fold > -0.3 else 1])
        t.box(1 + x, 14, 2 + x, 15, ramp[3])
    t.box(1, 27, 59, 28, '#f6ecd8')
    t.seal()
    q.over(t.im, 3, 47, 3)
    a = Pad(66, 46)                                                                      # the cloth
    for y in range(36):
        for x in range(64):
            on, hang, edge = x // 8 % 2 == 0, y >= 27, (0, 1, 2, 2, 2, 2, 1, 0)[x % 8]
            if hang and y > 32 + edge:
                continue
            if hang:
                c = ramp[2] if on else '#cdbdc4'
            else:
                c = ramp[4 if y < 8 else 3] if on else ('#ffffff' if y < 8 else '#fdf4e2' if y < 18 else '#f0e2cc')
                if on and y > 22:
                    c = ramp[2 if (x + y) % 2 or y > 24 else 3]
            a.dot(1 + x, 1 + y, c)
    a.box(1, 1, 65, 2, '#fff8ea')
    a.box(1, 28, 65, 29, '#fff8ea')
    q.over(a.ink(), 0, 0, 7, 0.6)
    return trim(q.im)


def hay(seed=0, wide=36):
    """A bale of straw: one sees most of its top, lit; strands along it, two cords, and its front in the shade."""
    r = np.random.default_rng(900 + seed)
    top, high = 11, 17
    p = Pad(wide + 8, top + high + 6)
    cords = (4 + round(wide * 0.26) + seed % 2, 4 + round(wide * 0.70) - seed % 3 // 2)
    for y in range(top + high):
        x = 0
        while x < wide:                                                                  # each row is laid in strands
            own, end = int(r.choice([-1, 0, 0, 0, 1])), x + int(r.integers(3, 10))
            while x < min(end, wide):
                u, edge = x + 4, min(x, wide - 1 - x)
                x += 1
                dent = any(abs(u - c) <= 1 for c in cords)
                if edge == 0 and (y < 2 or y > top + high - 2) or edge == 1 and y == 0 or dent and y == 0:
                    continue
                if y < top:
                    k = 4 + (own > 0 or y == 1) - (own < 0)
                else:
                    k = 2 + (own if own < 0 or y < top + 11 else 0) - (y > top + 13) + (y == top) * 2
                k -= (x > wide - 3) + (u - 1 in cords)
                p.dot(u, y + 2, tone(HAY, k))
        for c in cords:
            if y:
                p.dot(c, y + 2, '#8c4a30' if y >= top else '#b06a40')
    for k in range(5):                                                                   # what has come loose
        u, v = int(r.integers(5, wide)), int(r.choice([2, top + high + 1]))
        p.line(u, v, u + int(r.choice([-3, 3])), v + (-1 if v == 2 else 1), HAY[3 if k % 2 else 4])
    return p.ink('#43281f')


def woodpile(seed=0):
    """Logs in a stack: they run away from us up the picture, their cut ends look at us."""
    p, long = Pad(66, 66), 21
    for j, n in enumerate((5, 4, 3)):
        foot = 58 - j * 9
        for i in range(n):
            x = 10 + j * 5.5 + i * 11
            over = int(hash_(i, j, seed) * 5)
            pole(p, x, foot - long - over, foot, 5.4, BARK, seed * 7 + i + j * 5)
            p.line(x - 6, foot - long - over + 3, x - 6, foot, LINE)
        for i in range(n):
            log_end(p, 10 + j * 5.5 + i * 11, foot, 4.9, i * 3 + j + seed)
        if j < 2:                                                                        # the row above throws its shade on the ends of this one
            p.dim(0, foot - 8, 66, foot - 3, 0.78)
    return p.ink()


def log(i=0):
    """A trunk that lies there, with a stub, a cut end that one sees into, and some moss."""
    long, r, tilt = (50, 42, 46)[i % 3], 7, (0, 6, -6)[i % 3]
    p = Pad(long + 20, 40)
    x0, y0 = 9, 20 - tilt / 2
    if i % 3 != 1:                                                                       # a stub of a branch
        for k in range(5):
            for d in range(8):
                p.dot(x0 + long * 0.42 + k + d * 0.5, y0 - r - 5 + d, BARK[4 if k == 1 else 3 if k < 3 else 2])
        p.disc(x0 + long * 0.42 + 2, y0 - r - 5, 2.6, 1.8, '#ecb668')
    for t in range(long):
        for k in range(-r, r + 1):
            v = k / r
            q = 5 if -0.62 < v < -0.3 else 4 if v < 0.05 else 3 if v < 0.45 else 2 if v < 0.8 else 1
            q -= (hash_(t // 6, k, i) > 0.84) + (v < -0.86)
            if abs(k) <= r * (1 - (1 - min(1, t / 3)) ** 2 * 0.5):                            # the far end is round
                p.dot(x0 + t, y0 + tilt * t / long + k, BARK[max(1, q)])
    for t in range(6, long - 9):                                                         # moss on its back: that is what one sees first
        n = int(5 * hash_(t // 5, 1, i) + 2 * hash_(t, 2, i)) - 1
        for k in range(max(0, n)):
            p.dot(x0 + t, y0 + tilt * t / long - r + 2 + k, F.LEAF[5 if k == 0 else 4 if k < 3 else 3])
    x, y = x0 + long, y0 + tilt
    p.disc(x, y, 4.4, r + 0.6, LINE)
    p.disc(x, y, 3.8, r, BARK[2])
    p.disc(x, y, 3.0, r - 1, '#f4d494')
    p.disc(x, y, 1.9, r - 2.8, '#e0aa62')
    p.disc(x, y, 0.9, r - 5, BARK[2])
    return p.ink()


def drum(seed=0):
    """A war drum as high as a man's belt: its skin from above."""
    p, cx, cy = Pad(44, 50), 21, 10

    def side(t, u):
        a = math.asin(u) / math.pi + 0.5
        if t < 0.14 or t > 0.88:
            return tone(NIGHT, 5 if 0.1 < a < 0.36 else 4 if a < 0.6 else 3)
        z = (a * 7 + (t - 0.14) / 0.74 * 0.5) % 1, (a * 7 - (t - 0.14) / 0.74 * 0.5) % 1       # the cords that hold it, in points
        if min(z) < 0.11:
            return '#f0e0ba' if a < 0.6 else '#b89a70'
        return tone(WOOD, 4 if 0.1 < a < 0.36 else 3 if a < 0.64 else 2 if a < 0.88 else 1)
    p.round(cx, cy, 17.4, 12, lambda t, u: side(t / 2, u), 18.6)
    p.round(cx, cy + 12, 18.6, 11, lambda t, u: side(0.5 + t / 2, u), 16.6)
    p.lid(cx, cy, 18, NIGHT[5])
    p.lid(cx, cy, 16.6, '#a8885c')
    p.lid(cx, cy + 0.4, 15.8, '#e8d4a8')
    p.disc(cx - 2, cy - 1, 11, 4.4, '#f8ecc8')
    p.disc(cx, cy + 0.4, 5.4, 2.4, '#dcc08c')
    for s in (-1, 1):                                                                    # its sticks lie on it
        p.line(cx - 12 * s, cy - 2, cx + 7 * s, cy + 4, WOOD[1], 2)
        p.line(cx - 12 * s, cy - 3, cx + 7 * s, cy + 3, WOOD[4], 1)
    return p.ink()


def totem(seed=0):
    """A trunk with notches cut into it and violet bands round it; one sees its flat top."""
    p, cx, cy = Pad(24, 66), 11.5, 6.5
    high = 46

    def side(t, u):
        a = math.asin(u) / math.pi + 0.5
        y = t * high
        for b in (3, 21, 39):
            if b <= y < b + 2.6:
                return tone(NIGHT, 5 if a < 0.35 else 4 if a < 0.62 else 3)
        for b in (12, 30):                                                               # notches, in rows
            if b - 4 < y < b + 4:
                f = (a * 5 + (y - b) / 9) % 1
                if f < 0.24:
                    return BARK[1]
                if f < 0.4:
                    return BARK[5]
        return tone(BARK, (4 if 0.08 < a < 0.38 else 3 if a < 0.64 else 2 if a < 0.88 else 1) - (hash_(int(a * 14), int(y / 5), seed) > 0.84))
    p.round(cx, cy, 8, high, side, 8.6)
    p.lid(cx, cy, 8, BARK[5])
    p.lid(cx, cy + 0.3, 6.6, '#e0aa62')
    p.lid(cx, cy + 0.3, 4.4, '#c88c48')
    p.lid(cx, cy + 0.3, 2.6, '#f0c882')
    p.line(cx, cy, cx + 5, cy - 2, BARK[2])
    return p.ink()


def rack(seed=0):
    """Spears and blades of the hollow knights, leaning in a frame; behind them the ground under it."""
    p = Pad(56, 60)
    for x in (4, 46):                                                                    # its feet run away from us
        p.line(x + 1, 44, x + 1, 56, WOOD[1], 5)
        p.line(x + 1, 44, x + 1, 55, WOOD[4], 2)
    for x in (4, 47):
        p.box(x, 20, x + 4, 50, WOOD[3])
        p.box(x, 20, x + 1, 50, WOOD[5])
        p.box(x + 3, 20, x + 4, 50, WOOD[1])
    im = p.ink()
    q = Pad(58, 62)
    q.im.alpha_composite(im, (1, 62 - im.height))
    for i, x in enumerate((12, 20, 28, 36, 43)):
        one, top = Pad(14, 58), (0, 5, 2, 7, 3)[i]
        for y in range(top, 54):
            one.box(6, y, 8, y + 1, BARK[4 if i % 2 else 3])
            one.box(7, y, 8, y + 1, BARK[2])
        for j in range(12):
            half = (min(j, 12 - j) * 0.6, 1.5 if j < 9 else 3)[i % 2]
            one.box(int(7 - half), top + j, int(7 + half) + 1, top + j + 1, IRON[5 if j < 5 else 4])
            one.box(7, top + j, int(7 + half) + 1, top + j + 1, IRON[3])
        im = one.ink()
        q.over(im, x - im.width // 2, 2 + top, 2)
    bar = Pad(54, 8)
    bar.boards(0, 0, 54, 6, WOOD, 4, 6, seed)
    bar.box(0, 0, 54, 2, WOOD[5])
    q.over(bar.ink(), 1, 26, 3)
    return trim(q.im)


def sawbench(seed=0):
    """The saw of the old mill, its blade still in a log. One looks down on its table."""
    out = Pad(102, 92)
    for x in (16, 79):                                                                   # the hind legs, in the shade of the table
        out.box(x, 50, x + 6, 74, WOOD[1])
    out.box(16, 62, 85, 66, WOOD[1])
    for x in (7, 86):
        out.box(x, 52, x + 8, 86, WOOD[2])
        out.box(x, 52, x + 2, 86, WOOD[4])
        out.box(x + 7, 52, x + 8, 86, WOOD[1])
    out.seal()
    t = Pad(100, 44)
    t.boards(1, 1, 99, 29, WOOD, 4, 7, seed)
    t.box(1, 1, 99, 2, WOOD[5])
    t.box(1, 29, 99, 39, WOOD[2])
    t.box(1, 29, 99, 30, WOOD[4])
    t.box(1, 38, 99, 39, WOOD[1])
    t.seal()
    out.over(t.im, 1, 20, 5)
    body = Pad(78, 26)                                                                   # the log
    r = 9
    for x in range(2, 66):
        for k in range(-r, r + 1):
            v = k / r
            c = 5 if -0.66 < v < -0.34 else 4 if v < 0 else 3 if v < 0.45 else 2 if v < 0.8 else 1
            body.dot(x, 11 + k, BARK[max(1, c - (hash_(x // 5, k, 3) > 0.84))])
    body.disc(66, 11, 5, r + 0.5, LINE)
    body.disc(66, 11, 4.3, r, BARK[2])
    body.disc(66, 11, 3.4, r - 1.2, '#f4d494')
    body.disc(66, 11, 2, r - 3.6, '#e0aa62')
    out.over(body.ink(), 13, 20, 4)
    blade = Pad(40, 24)                                                                  # the blade stands in its cut: its lower half is in the wood
    for y in range(20):
        for x in range(36):
            d, a = math.hypot(x - 17.5, y - 17.5), math.atan2(y - 17.5, x - 17.5)
            if d < 15 + (2.2 if int((a + math.pi) * 7) % 2 else 0) and y < 18:
                blade.dot(1 + x, 1 + y, IRON[1 if d < 2.6 else 5 if x - y < -2 and d < 13 else 4 if d < 13 else 3])
    out.over(blade.ink(), 27, 10, 0)
    out.box(25, 28, 67, 29, '#2e1a22')
    for x, y in ((28, 43), (34, 45), (41, 44), (47, 46), (53, 43), (60, 45), (70, 44)):       # sawdust
        out.box(x, y, x + 4, y + 2, '#f2d9a0')
        out.box(x, y + 1, x + 4, y + 2, '#d8b070')
    return trim(out.im)


def boat(seed=0, sail=True):
    """A fishing boat that was thrown ashore: one looks down into it, at its floor, its benches and the hole in its side; its mast has broken over it."""
    long, beam, deep = 50, 13.5, 14
    p = Pad(116, 74)
    cx, cy = 56, 30
    half = lambda u: beam * max(0.0, 1 - abs(u) ** 2.5) ** 0.72
    for x in range(-long, long + 1):
        u = x / long
        h, down = half(u), deep * (1 - u * u) ** 0.5
        rise = -7 * abs(u) ** 3                                                           # its two ends stand higher
        for y in range(int(h + rise), int(h + rise + down) + 1):                            # its near side, from outside
            t = (y - h - rise) / max(1, down)
            k = 3 if t < 0.34 else 2 if t < 0.8 else 1
            p.dot(cx + x, cy + y, WOOD[1] if 0.34 < t < 0.46 else tone(WOOD, k + (u < -0.4) - (u > 0.6)))
        for y in range(int(-h + rise), int(h + rise) + 1):
            e = h - abs(y - rise)
            if e < 2.2:
                c = WOOD[5 if y < rise or e > 1 else 4]
            elif y - rise < -h * 0.42:                                                       # the far side, from inside
                c = WOOD[3 if int((y - rise + h) / 3) % 2 else 2]
            else:
                c = WOOD[1] if (y + 40) % 5 == 0 else WOOD[2 if hash_(x // 7, (y + 40) // 5, 1) > 0.3 else 3]
            p.dot(cx + x, cy + y, c)
    im = p.ink()
    q = Pad(im.width + 4, im.height + 22)
    q.im.alpha_composite(im, (2, 20))
    ox, oy = 2 + 1 + long, 20 + im.height - deep - beam
    for x in (-26, 2, 26):                                                               # three benches from side to side
        h = half(x / long) - 1
        b = Pad(8, int(h * 2) + 4)
        b.boards(0, 0, 7, int(h * 2), WOOD, 4, 7, x, True)
        q.over(b.ink(), ox + x - 4, int(oy - h - 7 * abs(x / long) ** 3), 2)
    for dx, dy, r in ((15, 9, 7), (21, 7, 5), (11, 12, 4)):                                # stove in
        q.disc(ox + dx, oy + dy, r, r * 0.72, '#1c1222')
    for x0, y0, x1, y1 in ((8, 6, 12, 11), (17, 4, 15, 10), (25, 5, 22, 11), (10, 15, 13, 12)):
        q.line(ox + x0, oy + y0, ox + x1, oy + y1, WOOD[5], 2)
    m = Pad(64, 62)                                                                      # the mast lies over her side
    m.line(8, 6, 50, 42, WOOD[1], 4)
    m.line(8, 5, 50, 41, WOOD[4], 2)
    rag(m, 9, 10, 22, 19, 1, NIGHT if sail else CANVAS)
    im = m.ink()
    q.over(im, ox - 46, oy - 36, 3)
    return trim(q.im)


def watchtower(seed=0):
    """A platform on four legs with a rail of stakes, open to the sky (the user, 2027-01-02: "Remove the purple top of this watch tower"): one looks down on its floor. Up there stand a basket of iron for a signal fire
    and a horn on its hook."""
    q = Pad(88, 124)
    for x in (20, 63):                                                                   # the back legs
        q.box(x, 52, x + 5, 108, WOOD[1])
    q.line(22, 104, 66, 64, WOOD[1], 3)
    for x in (9, 72):                                                                    # and the front ones
        q.box(x, 64, x + 7, 122, WOOD[3])
        q.box(x, 64, x + 2, 122, WOOD[4])
        q.box(x + 6, 64, x + 7, 122, WOOD[1])
    q.line(15, 117, 72, 72, WOOD[1], 5)
    q.line(15, 116, 72, 71, WOOD[4], 2)
    for y in range(72, 120, 8):                                                          # the ladder
        q.box(37, y, 51, y + 3, WOOD[5])
        q.box(37, y + 2, 51, y + 3, WOOD[2])
    for x in (35, 50):
        q.box(x, 64, x + 3, 122, WOOD[3])
        q.box(x, 64, x + 1, 122, WOOD[5])
    q.seal()
    f = Pad(82, 64)
    f.boards(1, 12, 80, 47, WOOD, 3, 7, seed, True)                                          # its floor, in the shade of the far rail
    f.dim(1, 12, 80, 18, 0.72)
    f.box(1, 47, 80, 58, WOOD[2])
    f.box(1, 47, 80, 48, WOOD[5])
    f.box(1, 57, 80, 58, WOOD[1])
    f.seal()
    q.over(f.im, 3, 14, 6)

    def rail_(y, n):                                                                     # stakes, and a pole across them
        for i in range(n):
            s = Pad(8, 24)
            s.box(1, 4, 5, 22, BARK[3])
            s.box(1, 4, 2, 22, BARK[5])
            s.box(4, 4, 5, 22, BARK[1])
            s.box(2, 1, 4, 4, BARK[5])
            q.over(s.ink(), 9 + i * 8, y, 1)
        q.box(4, y + 9, 84, y + 13, LINE)
        q.box(4, y + 10, 84, y + 12, '#d8b478')
    rail_(8, 9)
    for x in (3, 78):                                                                    # the corner posts, and the rails at both sides
        q.box(x - 1, 2, x + 7, 72, LINE)
        q.box(x, 3, x + 6, 72, WOOD[3])
        q.box(x, 3, x + 2, 72, WOOD[4])
        q.box(x, 3, x + 6, 5, WOOD[5])
    b = Pad(22, 30)                                                                      # the basket for the fire: iron, and wood laid in it
    for x0, x1 in ((7, 2), (11, 16), (9, 9)):                                            # on three legs that stand apart
        b.line(x0, 13, x1, 25, IRON[2], 2)
    b.round(9, 7, 7, 4, lambda t, u: IRON[1] if t > 0.7 else '#2a1c2a' if int((u + 1) * 5) % 2 else IRON[3], 5)
    b.lid(9, 7, 7.6, IRON[4])
    b.lid(9, 7.4, 6.2, '#2a1c2a')
    for x0, y0, x1, y1 in ((4, 8, 14, 4), (5, 4, 13, 8), (9, 9, 10, 2)):
        b.line(x0, y0, x1, y1, BARK[2], 2)
        b.dot(x1, y1, '#ecb668')
    q.over(b.seal().im, 52, 18, 2)
    h = Pad(14, 12)                                                                      # and the horn
    for k in range(9):
        t = k / 8
        h.disc(2 + 8 * t, 3 + 5 * t * t, 0.9 + 1.7 * t, 0.9 + 1.7 * t, '#e8d8b0' if k < 7 else '#c8a468')
    q.over(h.seal().im, 16, 20, 1)
    rail_(42, 9)
    return trim(q.im)


def jetty(long, wide=54, ends=True, seed=0):
    """A landing stage from above: planks across it, no two of a length or a colour, worn light along their edges. `ends`: its near end stands in the water, so one sees the beam there, and the dark under it."""
    under = 15 if ends else 2
    p, r = Pad(wide + 8, long + under), np.random.default_rng(seed)
    y, n = 0, 0
    while y < long:
        high = min(long - y, int(r.integers(7, 10)))
        a, b = 4 - int(r.integers(0, 3)), wide + 4 + int(r.integers(0, 3))
        k = int(r.choice([2, 3, 3, 3, 4]))
        for v in range(high):
            for x in range(a, b):
                q = k + (v == 0) - (hash_(n * 7 + v, (x + n * 13) // 7, seed) > 0.80) - (x > b - 3)
                p.dot(x, y + v, WOOD[1] if v == high - 1 else WOOD[max(1, min(5, q + 1 if v == 0 else q))])
        for x in (9, wide - 2):                                                          # its nails
            p.dot(x, y + 2, WOOD[1])
        y, n = y + high, n + 1
    if ends:
        for x in range(4, wide + 4):
            for v, c in enumerate((WOOD[4], WOOD[3], WOOD[3], WOOD[2], WOOD[1], '#14202c', '#16283a', '#1b3446', '#22425a')):
                p.dot(x, long + v, c)
            if (x * 7) % 5 < 3:
                p.dot(x, long + 9, '#22425a')
        for x in (10, wide - 6):                                                         # two piles that bear it there, and the line of light round them
            p.box(x - 1, long + 5, x + 6, long + 13, LINE)
            p.box(x, long + 5, x + 5, long + 12, BARK[2])
            p.box(x, long + 5, x + 1, long + 12, BARK[3])
            p.box(x - 3, long + 12, x + 8, long + 13, '#a8d4dc')
    return p.seal().im


def pile(wet=True, seed=0):
    """What a landing stage hangs on: a trunk with a flat head, tarred below; in the water with a ring of light round it."""
    p = Pad(14, 32)
    p.round(6, 4, 3.6, 19, lambda t, u: BARK[1] if t > 0.72 else BARK[4 if u < -0.3 else 3 if u < 0.25 else 2], 3.9)
    p.lid(6, 4, 4, '#ecb668')
    p.lid(6, 4, 2.6, '#d49a50')
    p.dot(6, 4, BARK[2])
    for x in range(2, 11):
        p.dot(x, 11 + (x in (4, 5, 6, 7, 8)), '#e0c890')                                 # a rope round it
        p.dot(x, 12 + (x in (4, 5, 6, 7, 8)), '#a07c4c')
    p.seal()
    if wet:
        for x, y in ((0, 25), (1, 26), (2, 27), (3, 27), (4, 28), (5, 28), (6, 28), (7, 28), (8, 28), (9, 27), (10, 27), (11, 26), (12, 25)):
            p.dot(x, y - 1, '#a8d4dc')
    return trim(p.im)


def cone(rx, high, panels, ramp, seed=0, hang=6):
    """A round roof of cloth, from above: panels that run from its tip to its rim, and a torn hem."""
    ry, tip = rx * SLANT, high
    p = Pad(int(rx * 2) + 4, int(tip + ry * 2) + hang + 6)
    cx, cy = rx + 1.5, tip + ry + 3                                                       # (the middle of its rim)
    k = tip + ry * 0.0
    for y in range(p.h):
        for x in range(p.w):
            u, q = x - cx, y - (cy - ry - tip + ry)                                          # below the tip
            A, B = (high / rx) ** 2 - SLANT ** 2, q * high / rx
            D = B * B - A * (q * q + (SLANT * u) ** 2)
            if q <= 0 or D < 0:
                continue
            rho = (B - math.sqrt(D)) / A if abs(A) > 1e-3 else 1e9
            if rho > rx or rho < abs(u) - 0.01:
                continue
            a = math.acos(max(-1, min(1, u / max(rho, 0.5))))
            f = a / math.pi * panels
            t = 4 if a > 2.2 else 3 if a > 1.3 else 2 if a > 0.7 else 1
            t += (f % 1 < 0.5) * 0.5 + (rho < rx * 0.25)
            if f % 1 < 0.07 * rx / max(rho, 6):
                t -= 1.2
            p.dot(x, y, tone(ramp, round(t)))
    for i in range(int(rx * 2)):                                                         # the hem hangs from its near rim
        u = (i - rx + 0.5) / rx
        y = cy + ry * math.sqrt(max(0, 1 - u * u))
        n = hang - (i * 7 + seed) % 4 - 2 * (i % 9 == 0)
        for d in range(max(1, n)):
            p.dot(cx - rx + i, y + d, tone(ramp, (3 if u < 0 else 2) - (d > 2)))
    p.box(int(cx) - 1, int(cy - tip) - 1, int(cx) + 2, int(cy - tip) + 3, WOOD[5])
    return p.ink()


# ---- where they sleep

@functools.lru_cache(None)
def tent(i=0, night=True):
    """Four kinds: with its gable to us and its ridge running back; along the way; round; a cloth over a pole, open in front. `night`: the shadows', in violet and patched."""
    R = NIGHT if night else CANVAS
    p, seed = Pad(84, 84), i
    dark = '#1c1428' if night else '#3a2834'
    kind = i % 4

    def patch(at, q):
        x, y, w, h = at
        for dy in range(h):
            for dx in range(w):
                if p.im.getpixel((min(83, x + dx), min(83, y + dy)))[3]:
                    p.dot(x + dx, y + dy, R[max(0, q)] if 0 < dx < w - 1 and 0 < dy < h - 1 else R[min(5, q + 2)] if (dx + dy) % 2 else R[q])
    if kind == 0:
        cx, foot, half, high, deep = 42, 76, 26, 38, 25
        rake = lambda d: foot - high * (1 - (d / half) ** 0.86)
        for x in range(-half, half + 1):
            d, y1 = abs(x), rake(abs(x))
            for y in range(int(y1 - deep), int(y1) + 1):                                    # the two slopes
                t = y - (y1 - deep)
                k = 4 if x < 0 else 2
                k += (d < 5) + (t % 12 < 1.0) * -1 - (d > half - 3) + (x < 0 and 9 < d < 14 and t > 4) * 0
                p.dot(cx + x, y, tone(R, k))
            for y in range(int(y1) + 1, foot + 1):                                          # its front, and the way in
                v = (foot - y) / high
                gap = 9.5 * (1 - v / 0.84) if v < 0.84 else 0
                c = dark if d < gap else R[5 if d < gap + 2.5 else 3 if x < 0 else 2]
                p.dot(cx + x, y, c)
        for y in range(int(foot - high - deep) - 2, foot - high + 2):
            p.dot(cx, y, R[5])
            p.dot(cx + 1, y, tone(R, 1))
        p.box(cx - 1, foot - high - 5, cx + 2, foot - high + 3, WOOD[4])
        if night:
            patch((25, 44, 8, 7), 2)
            patch((51, 42, 7, 8), 1)
        ropes = [(cx - half, foot - 2, cx - half - 8, foot + 3), (cx + half, foot - 2, cx + half + 8, foot + 3), (cx - half, foot - deep + 4, cx - half - 8, foot - deep + 9), (cx + half, foot - deep + 4, cx + half + 8, foot - deep + 9)]
    elif kind == 1:
        x0, x1, foot, high, back = 10, 74, 66, 42, 3
        for x in range(x0, x1 + 1):
            sag = 3 * math.sin((x - x0) / (x1 - x0) * math.pi)
            lean = min(x - x0, x1 - x)
            y0 = foot - high + sag
            for y in range(int(y0 - back), foot + 1):
                if lean < (foot - y) * 0.12:
                    continue
                t = (y - y0) / high
                k = 5 if y < y0 else 4 if t < 0.34 else 3 if t < 0.8 else 2
                k -= (x - x0) % 13 == 0
                mid = abs(x - 42)
                gap = 8.5 * max(0, t - 0.22) / 0.78
                p.dot(x, y, dark if t > 0.22 and mid < gap else tone(R, k + 1) if t > 0.22 and mid < gap + 2.5 else tone(R, k))
            p.dot(x, y0, R[5])
            p.dot(x, y0 + 1, tone(R, 2))
        for x in (x0 + 4, x1 - 6):
            p.box(x, foot - high - 8, x + 3, foot - high + 1, WOOD[4])
        if night:
            patch((18, 34, 9, 7), 2)
            patch((58, 44, 8, 8), 1)
        ropes = [(x0, foot - 2, x0 - 7, foot + 3), (x1, foot - 2, x1 + 7, foot + 3)]
    elif kind == 2:
        c = cone(27, 40, 7, R, seed, 2)
        p.im.alpha_composite(c, (42 - c.width // 2, 10))
        foot = 10 + c.height - 4
        for y in range(28):                                                              # the way in, its flaps turned back
            half = 8.5 * (y / 27) ** 0.9
            for x in range(-11, 12):
                if abs(x) < half:
                    p.dot(42 + x, foot - 26 + y - 1, dark)
                elif abs(x) < half + 3 * (y / 27):
                    p.dot(42 + x, foot - 26 + y - 1 - abs(x) // 6, R[5 if x < 0 else 4])
        for a, b in ((36, 4), (47, 3), (42, 1), (51, 7)):                                  # the poles cross over its tip
            p.line(42, 15, a, b, WOOD[4], 2)
        if night:
            patch((26, 44, 7, 7), 2)
        ropes = []
    else:
        x0, x1, foot, high, back = 12, 72, 62, 24, 20
        for x in range(x0, x1 + 1):                                                      # dark under the cloth, a bed of straw in it
            for y in range(foot - high, foot + 1):
                p.dot(x, y, dark if y < foot - 9 else MUD[1 if (x * 3 + y) % 5 else 2])
        r = np.random.default_rng(seed)
        for n in range(70):
            x, y = r.uniform(x0 + 8, x1 - 20), r.uniform(foot - 9, foot - 2)
            p.line(x, y, x + 4, y + r.integers(-1, 2), HAY[int(r.integers(1, 4))])
        for x in range(36, 60):
            for y in range(foot - 10, foot - 2):
                p.dot(x, y, R[4 if (x + y) % 9 < 4 else 3])
        for x in range(x0 - 2, x1 + 3):
            sag = 2 * math.sin((x - x0) / (x1 - x0) * math.pi)
            y1 = foot - high + sag
            for y in range(int(y1 - back), int(y1) + 1):
                t = (y1 - y) / back
                p.dot(x, y, tone(R, (4 if t < 0.5 else 5 if t < 0.8 else 4) - ((x - x0) % 12 == 0)))
            for d in range(3 + (x * 5) % 3):
                p.dot(x, y1 + 1 + d, tone(R, 2))
        for x in (x0, x1 - 3):
            p.box(x, foot - high - 2, x + 3, foot + 1, WOOD[4])
            p.box(x + 2, foot - high - 2, x + 3, foot + 1, WOOD[1])
        if night:
            patch((22, 23, 9, 8), 2)
        ropes = [(x0, foot - high, x0 - 8, foot + 2), (x1, foot - high, x1 + 8, foot + 2)]
    im = p.ink()
    box = p.im.getbbox()
    q = Pad(100, 100)
    ox, oy = 8 + box[0] - 1, 8 + box[1] - 1
    for a, b, c, d in ropes:                                                             # its ropes and pegs
        q.line(a + 8, b + 8, c + 8, d + 8, '#d8c8a0')
        q.box(int(c) + 7, int(d) + 6, int(c) + 10, int(d) + 11, LINE)
        q.box(int(c) + 8, int(d) + 7, int(c) + 9, int(d) + 10, WOOD[4])
    q.im.alpha_composite(im, (ox, oy))
    return trim(q.im)


def straw(seed=0):
    """Bales put together to a cave, as children do it, with loose straw for a roof: one looks down on it. But no child lives in there: a violet rag hangs at its door."""
    r = np.random.default_rng(700 + seed)
    p, brown = Pad(108, 104), '#43281f'
    cx, foot = 54, 98
    for y in range(foot - 42, foot + 1):                                                 # inside: dark, and the floor runs in from the light
        for x in range(cx - 15, cx + 16):
            floor = y > foot - 15 and abs(x - cx) < 9 + (y - foot + 15) * 0.5
            p.dot(x, y, (HAY[0] if y < foot - 11 else HAY[1] if y < foot - 7 else HAY[2 + ((x * 5 + y * 3) % 7 < 3)]) if floor else '#1f1426' if y < foot - 28 else '#2b1b28')
    for side in (-1, 1):
        for i in (1, 0):                                                                 # two bales on either side of the door; the upper ones first, they lie further back
            b = hay(seed * 4 + i + side + 1, 34)
            x = cx + side * 30 - b.width // 2 + side * i * 2
            p.over(b, x, foot - b.height - 13 * i + 1, 0)
    dome = Pad(108, 74)
    ox, oy, rx, up, ry = 54, 44, 47, 38, 21                                               # round, 47 to each side: it rises `up` over its middle, and its near edge hangs `ry` under it
    inside = lambda x, y, g=0: ((x - ox) / (rx + g)) ** 2 + ((y - oy) / ((up if y < oy else ry) + g)) ** 2
    for y in range(74):                                                                  # (closed underneath)
        for x in range(108):
            if inside(x, y) < 1:
                dome.dot(x, y, HAY[3 if x < ox else 2])
    tx, ty = ox - 2, oy - 26                                                             # its top: from there the strands run down on all sides
    for n in range(2300):
        a, s = r.uniform(0, math.tau), math.sqrt(r.random()) * 0.98
        x = ox + math.cos(a) * s * rx
        y = oy + math.sin(a) * s * (up if math.sin(a) < 0 else ry)
        dx, dy = x - tx, (y - ty)
        d = max(1, math.hypot(dx, dy))
        long = r.uniform(3, 6.5)
        light = 3.2 - dx / rx * 1.0 - dy / (up + ry) * 1.5 + r.uniform(-0.8, 0.8)
        dome.line(x, y, x + dx / d * long, y + dy / d * long, tone(HAY, max(1, light)))
    keep = np.array(dome.im)
    Y, X = np.mgrid[0:74, 0:108]
    keep[((X - ox) / (rx + 2)) ** 2 + ((Y - oy) / (np.where(Y < oy, up, ry) + 2)) ** 2 > 1] = 0
    dome.im = Image.fromarray(keep, 'RGBA').copy()
    for i in range(96):                                                                  # and hang over its near edge
        a = math.pi * (i / 95)
        x, y = ox - math.cos(a) * (rx + 0.5), oy + math.sin(a) * (ry + 0.5)
        for k in range(int(r.integers(2, 6))):
            dome.dot(x, y + k, HAY[2 if k < 2 else 1])
    for z, w in ((9, 0.94), (21, 0.78)):                                                   # two cords hold it, round it at two heights
        for i in range(60):
            t = i / 59 * math.pi
            x, y = ox - math.cos(t) * rx * w, oy - z + math.sin(t) * ry * w
            dome.dot(x, y, '#b06a40')
            dome.dot(x, y + 1, '#8c4a30')
    p.over(dome.ink(brown), 54 - ox + 2, 10, 7, 0.6)
    hang = Pad(12, 24)
    rag(hang, 1, 1, 8, 16, seed)
    p.over(hang.ink(), cx - 17 if seed % 2 else cx + 7, foot - 33, 2)
    for i in range(18):                                                                  # what they tread out of it
        x, y = cx + r.normal(0, 12), foot - 1 + r.uniform(0, 4)
        p.line(x - 2, y, x + 2, y + r.integers(-1, 2), HAY[int(r.integers(1, 4))])
    return trim(p.im)


def pot(seed=0):
    """A pot on a tripod over the coals: one looks into it; what cooks in there is violet."""
    p = Pad(44, 56)
    p.lid(21, 44, 15, '#2c2030')
    for i in range(16):
        a = i * 2.4
        s = math.sqrt((i + 1) / 16) * 11
        x, y = 21 + math.cos(a) * s, 44 + math.sin(a) * s * SLANT
        p.disc(x, y, 2.2, 1.7, '#3c2c44')
        p.dot(x, y, ('#a070f0', '#d0a4ff', '#6a44b8')[i % 3])
    p.line(21, 3, 21, 30, BARK[2], 3)                                                    # the hind leg
    q = Pad(44, 56)
    q.im.alpha_composite(p.im)
    k = Pad(30, 34)
    k.round(14, 9, 10.5, 7, lambda t, u: IRON[3 if u < -0.35 else 2 if u < 0.4 else 1], 12)
    k.round(14, 16, 12, 6, lambda t, u: IRON[3 if u < -0.45 else 2 if u < 0.25 else 1], 7)
    k.lid(14, 9, 11.4, IRON[4])
    k.lid(14, 9.4, 9.6, IRON[0])
    k.lid(14, 10, 8.8, '#6a3cc0')
    k.disc(12, 9, 5, 2.6, '#9a64ee')
    for x, y, c in ((9, 8, '#e8d0ff'), (16, 11, '#cf9cff'), (18, 7.4, '#cf9cff'), (12, 12, '#e8d0ff')):
        k.disc(x, y, 1.4, 1.1, c)
    q.over(k.ink(), 6, 16, 3)
    for x0, x1 in ((20, 4), (22, 38)):                                                   # the two before it
        q.line(x0, 2, x1, 51, LINE, 4)
        q.line(x0 + 1, 2, x1 + 1, 50, BARK[3], 2)
        q.line(x0 + 1, 2, x1 + 1, 50, BARK[5], 1)
    q.box(18, 4, 26, 8, '#8c97b4')
    q.box(18, 4, 26, 5, '#dce4ee')
    return trim(q.im)


def charred(seed=0):
    """What is left of the farmhouse, from above: its walls, as high as a man's belt, ashes between them, burnt beams that fell in, and the chimney, which still stands."""
    B = ['#16111c', '#2a2230', '#40343e', '#5a4a50', '#786468', '#9a8484']
    S = ['#2a2436', '#4a4450', '#665c62', '#84787a', '#a69a98', '#c4bab4']
    w, d, high, oy = 122, 54, 14, 60
    q = Pad(w + 6, oy + d + high + 4)
    for y in range(d):                                                                   # ashes
        for x in range(w):
            n = hash_(x // 4, y // 3, 5) * 0.6 + hash_(x // 11, y // 8, 6) * 0.4
            q.dot(3 + x, oy + y, B[1 if n < 0.42 else 2 if n < 0.8 else 3])

    def stones(x0, y0, x1, y1, front=0):
        for y in range(y0, y1):
            for x in range(x0, x1):
                j, i = (y - y0) // 7, (x - x0 + ((y - y0) // 7) % 2 * 6) // 12
                own = hash_(i, j + x0, 9)
                seam = (x - x0 + j % 2 * 6) % 12 == 0 or (y - y0) % 7 == 6
                q.dot(3 + x, oy + y, S[1] if seam else tone(S, 4 + (own > 0.7) - (own < 0.3) - 2 * front))
    stones(0, 0, w, 6)                                                                   # the far wall: its top, and its inner side, sooty
    stones(8, 6, w - 8, 6 + high, 1)
    q.dim(11, oy + 6, 3 + w - 8, oy + 6 + high, 0.62)
    stones(0, 6, 8, d - 6)
    stones(w - 8, 6, w, d - 6)
    for a, b in ((0, 44), (74, w)):                                                       # before it is the gap where the door was
        stones(a, d - 6, b, d)
        stones(a, d, b, d + high, 1)
        q.box(3 + a, oy + d, 3 + b, oy + d + 1, S[5])
    q.seal()
    stack = Pad(30, 76)                                                                  # the chimney
    R = ['#3a2430', '#62333a', '#82463e', '#a45e46', '#c58058', '#e6b284']
    for y in range(56):
        for x in range(24):
            row, v = y // 5, y % 5
            u = (x + row % 2 * 4) % 8
            own = hash_(row, (x + row % 2 * 4) // 8, 3)
            stack.dot(2 + x, 13 + y, R[0] if v == 4 or u == 0 else tone(R, 2 + (own > 0.6) + (x < 4) - (x > 18) - (y > 42)))
    stack.box(0, 1, 28, 11, R[4])
    stack.box(0, 1, 28, 2, R[5])
    stack.box(5, 3, 23, 8, '#16111c')
    stack.box(0, 10, 28, 15, R[2])
    stack.box(0, 10, 28, 11, R[5])
    q.over(stack.ink(), 16, 0, 4)

    def beam(x0, y0, x1, y1, wide=7):
        b = Pad(q.w, q.h)
        n = int(max(abs(x1 - x0), abs(y1 - y0)))
        up = abs(y1 - y0) > abs(x1 - x0)
        for i in range(n + 1):
            x, y = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n
            for k in range(wide):
                c = B[5 if k == 0 else 4 if k < 3 else 3 if k < wide - 2 else 1]
                if hash_(i // 5, k // 2, x0) > 0.78:
                    c = B[1]
                b.dot(x + (k if up else 0), y + (0 if up else k), c)
        im, box = b.ink(), b.im.getbbox()
        q.over(im, box[0] - 1, box[1] - 1, 4)
    beam(18, oy + 44, 88, oy + 26)
    beam(108, oy + 16, 54, oy + 42)
    beam(72, oy + 2, 80, oy + 48)
    beam(52, oy + 24, 44, oy + 50, 6)
    for x, y in ((40, 38), (50, 34), (66, 29), (78, 36), (90, 24), (60, 42), (30, 42), (98, 20), (84, 44), (100, 36), (26, 32)):
        q.box(x, oy + y, x + 4, oy + y + 1, '#ffc060')
        q.box(x, oy + y + 1, x + 3, oy + y + 2, '#e8602c')
    return trim(q.im)


def planter(blooms, i=0):
    """A round tub of stone, full of flowers: `blooms`, little pictures of them."""
    p, cx, cy = Pad(40, 46), 19, 10
    p.round(cx, cy, 15, 12, _courses(GREY, 2, 5, i), 14)
    p.lid(cx, cy, 16, GREY[5])
    p.lid(cx, cy + 0.4, 13.4, GREY[2])
    p.lid(cx, cy + 0.8, 12.6, '#46292a')
    p.disc(cx - 2, cy, 9, 3.4, '#5c382e')
    im = p.ink()
    q = Pad(im.width, im.height + 14)
    q.im.alpha_composite(im, (0, 14))
    cx, cy = im.width / 2 - 0.5, 14 + 8
    for j, (x, y) in enumerate(((-7, -3), (1, -4), (8, -2), (-9, 1), (-2, 0), (6, 2), (0, 4))):
        b = blooms[j % len(blooms)]
        q.im.alpha_composite(b, (max(0, int(cx + x - b.width / 2 + 1)), max(0, int(cy + y + 3 - b.height))))
    return trim(q.im)


def fence(seed=0):
    """32 px of a fence from west to east: two posts, whose cut tops one sees, and two rails."""
    p = Pad(32, 24)
    for y in (8, 15):
        p.box(0, y, 32, y + 4, WOOD[3])
        p.box(0, y, 32, y + 1, WOOD[5])
        p.box(0, y + 3, 32, y + 4, WOOD[1])
        for x in range(32):
            if hash_(x // 5, y, seed) > 0.8:
                p.dot(x, y + 2, WOOD[2])
    a = np.array(p.im)
    for y in (7, 12, 14, 19):                                                            # (its two ends go on in the next piece: no line there)
        a[y] = (*rgb(LINE), 255)
    p.im = Image.fromarray(a, 'RGBA').copy()
    for x in (6, 22):
        q = Pad(8, 24)
        q.box(1, 5, 6, 22, WOOD[2])
        q.box(1, 5, 2, 22, WOOD[4])
        q.box(5, 5, 6, 22, WOOD[1])
        q.box(1, 1, 6, 5, WOOD[5])
        q.box(2, 2, 5, 4, '#f4d494')
        p.over(q.ink(), x - 1, 0, 0)
    return trim(p.im)


def fence_up(seed=0):
    """32 px of one from north to south: its rail from above, and two posts."""
    p = Pad(9, 46)
    for x, c in ((2, LINE), (3, WOOD[5]), (4, WOOD[4]), (5, WOOD[2]), (6, LINE)):
        p.box(x, 1, x + 1, 33, c)
    for y in (4, 20):
        q = Pad(8, 24)
        q.box(1, 5, 6, 22, WOOD[2])
        q.box(1, 5, 2, 22, WOOD[4])
        q.box(5, 5, 6, 22, WOOD[1])
        q.box(1, 1, 6, 5, WOOD[5])
        q.box(2, 2, 5, 4, '#f4d494')
        p.over(q.ink(), 1, y - 4, 0)
        for x, c in ((3, WOOD[5]), (4, WOOD[4]), (5, WOOD[2])):                              # (it goes on over the near side of each post)
            p.box(x, y + 6, x + 1, y + (16 if y < 12 else 9), c)
    return trim(p.im)


def pillar(lantern, seed=0):
    """A square pillar of the town's stone; on its slab stands `lantern`."""
    p = Pad(32, 76)

    def block(wide, deep, high, k=3):
        q = Pad(wide + 2, deep + high + 2)
        q.box(1, 1, wide + 1, deep + 1, GREY[5])
        for y in range(high):
            for x in range(wide):
                row = y // 7
                seam = y % 7 == 6 or (x + row % 2 * 5) % 10 == 0
                q.dot(1 + x, deep + 1 + y, GREY[1 if seam and high > 7 else min(4, k + (x < 2) - (x > wide - 4) + (hash_(row, (x + row % 2 * 5) // 10, seed) > 0.6))])
        q.box(1, deep + 1, wide + 1, deep + 2, GREY[4])
        return q.seal().im
    p.over(block(26, 12, 6), 2, 55, 0)
    p.over(block(18, 8, 30), 6, 24, 2)
    p.over(block(23, 11, 6), 3, 18, 3)
    p.im.alpha_composite(lantern, (15 - lantern.width // 2, 27 - lantern.height))
    return trim(p.im)


def flat_ring(p, cx, cy, r, joints, ramp=GREY, wide=5, turn=0.0):
    """The edge of something round, from above: a pale ring of slabs `wide` px broad."""
    p.lid(cx, cy, r, ramp[5])
    for i in range(joints):
        a = i * math.tau / joints + turn
        p.line(cx + math.cos(a) * (r - wide), cy + math.sin(a) * (r - wide) * SLANT, cx + math.cos(a) * r, cy + math.sin(a) * r * SLANT, ramp[3])


def fountain(n=8):
    """The fountain on the market place: one looks down into its basin and into the bowl in its middle, out of which the water leaps and falls."""
    cx, cy, got = 39, 45, []
    low, top, z0 = cy + 4, cy - 25, 29                                                  # the water in the basin, the rim of the bowl, and how far that is over the water
    for f in range(n):
        p = Pad(80, 80)
        p.round(cx, cy, 36.5, 13, _courses(GREY, 2, 14, 3), 37.5)
        flat_ring(p, cx, cy, 38, 18, turn=0.1)
        for y in range(-16, 17):                                                         # the far side of the basin, and its water
            for x in range(-33, 34):
                if (x / 32.6) ** 2 + (y / 15.0) ** 2 < 1:
                    q = (x / 32.6) ** 2 + ((y - 4) / 15.0) ** 2
                    p.dot(cx + x, cy + y, ('#3478b4' if q > 0.80 else '#3f8ac8' if q > 0.42 else '#58a4d6') if q < 1 else GREY[2 if y > -12 else 1])
        for k in range(2):                                                               # rings that run out
            r = 7 + ((f / n + k / 2) % 1) * 24
            for i in range(90):
                a = i / 90 * math.tau
                x, y = math.cos(a) * r, 4 + math.sin(a) * r * SLANT
                if (i + k * 3) % 5 and (x / 31) ** 2 + (y / 14) ** 2 < 1:
                    p.dot(cx + x, cy + y, '#8cc8ea')

        def stream(i):                                                                   # eight of them, each a row of drops
            a = (i + 0.5) / 8 * math.tau
            for k in range(8):
                t = ((f / n) + k) / 8
                r, z = 13 + t * 13, z0 + 7 * t - (z0 + 7) * t * t
                x, y = cx + math.cos(a) * r, low + math.sin(a) * r * SLANT - z
                p.dot(x, y, '#ffffff' if (k + i) % 3 == 0 else '#d6eef8')
                p.dot(x, y + 1, '#a8d8f0')
                if t > 0.55:
                    p.dot(x, y + 2, '#8cc8ea')
            x, y = cx + math.cos(a) * 26, low + math.sin(a) * 26 * SLANT                         # where it meets the water
            p.box(x - 2, y, x + 3, y + 1, '#d6eef8')
            p.box(x - 1, y - 1, x + 2, y, '#ffffff' if (f + i) % 2 else '#d6eef8')
        for i in (4, 5, 6, 7):
            stream(i)
        for x in range(-6, 7):                                                           # the pillar and its bowl
            for y in range(top + 6, low + 2 - (abs(x) > 4)):
                p.dot(cx + x, y, LINE if abs(x) == 6 else GREY[5 if x < -3 else 4 if x < 0 else 3 if x < 4 else 2])
        b = Pad(40, 26)
        b.round(19, 9, 15, 8, lambda t, u: GREY[max(1, (4 if u < -0.3 else 3 if u < 0.4 else 2) - (t > 0.6))], 6)
        b.lid(19, 9, 15.5, GREY[5])
        b.lid(19, 9.4, 13, GREY[2])
        b.lid(19, 10.2, 12.4, '#8cc8ea')
        b.lid(18, 10.4, 8, '#c0e4f4')
        im = b.ink()
        p.im.alpha_composite(im, (cx - im.width // 2, top - 8))
        for k in range(7):                                                               # the one in the middle leaps straight up
            t = ((f / n) + k) / 7
            y = top + 1 - 15 * math.sin(t * math.pi)
            p.box(cx - (t < 0.5), y, cx + 1 + (t >= 0.5), y + 2, '#ffffff' if k % 2 else '#e6f8fc')
        for i in (3, 0, 2, 1):
            stream(i)
        got.append(p.seal().im)
    return got


def fire(n=8, warm=False):
    """The Night's fire: it burns violet, in a ring of stones that one sees into from above, over two logs. `warm`: the same one when its camp is free."""
    C = ['#b8401e', '#e8702a', '#ffa63c', '#ffd86a', '#fffbe0'] if warm else ['#4a2690', '#7a48d8', '#aa78f6', '#d8b0ff', '#fdf2ff']
    R = ['#241f36', '#3a3a5a', '#545a7c', '#737e9c', '#949fb6', '#b6c2ce']
    cx, cy, got = 21, 55, []
    for f in range(n):
        p = Pad(44, 68)

        def stones(front):
            for i in range(11):
                a = (i + 0.5) / 11 * math.tau
                if (math.sin(a) > 0.12) == front:
                    x, y, r = cx + math.cos(a) * 16, cy + math.sin(a) * 7.8, 3.4 + (i * 7 % 3) * 0.4
                    p.disc(x, y, r + 1, 3.8, LINE)
                    p.disc(x, y, r, 2.8, R[2])
                    p.disc(x - 0.4, y - 0.9, r - 0.5, 1.9, R[4])
                    p.disc(x + (cx - x) * 0.12, y + (cy - y) * 0.30, 1.4, 0.9, C[3])        # (the side that it lights)
        p.disc(cx, cy, 15, 6.8, '#2a1c2a')
        p.disc(cx, cy, 11, 4.6, '#4a2c34' if warm else '#33224c')
        stones(False)
        for x0, y0, x1, y1 in ((-9, 3, 8, -2), (-8, -3, 9, 2)):
            p.line(cx + x0, cy + y0, cx + x1, cy + y1, LINE, 5)
            p.line(cx + x0, cy + y0 - 1, cx + x1, cy + y1 - 1, BARK[3], 3)
            p.line(cx + x0, cy + y0 - 2, cx + x1, cy + y1 - 2, BARK[4], 1)
        for i in range(7):                                                               # sparks
            t = ((f / n) + i * 0.37) % 1
            x, y = cx + math.sin(i * 2.1 + t * 5) * (4 + 7 * t), cy - 16 - 38 * t
            if t < 0.92:
                p.box(int(x), int(y), int(x) + (2 if t < 0.35 else 1), int(y) + (2 if t < 0.35 else 1), C[4 if t < 0.3 else 3 if t < 0.6 else 2])
        for c, wide, high, ph in ((0, 12, 34, 0), (1, 10, 29, 0.9), (2, 7.8, 22, 1.9), (3, 5.2, 15, 2.8), (4, 3, 8, 3.6)):   # tongues, one before the other
            for x in range(-13, 14):
                w = f / n * math.tau
                u = x / wide
                if abs(u) >= 1:
                    continue
                tongue = 0.62 + 0.38 * math.sin(x * 0.62 + w + ph) * math.cos(x * 0.21 - w + ph)
                h = high * (1 - abs(u) ** 1.7) * tongue
                lean = math.sin(w + ph) * 1.6
                for y in range(int(h) + 1):
                    p.dot(cx + x + lean * (y / 30) ** 1.2 * 2.2, cy + 2 + 3 * math.sqrt(1 - u * u) - y, C[c])
        stones(True)
        got.append(p.im)
    return got


def mine():
    """The mouth of the old mine: a frame of beams in a heap of rock. One sees the trodden floor of its first steps, then it is dark."""
    rock = F.boulder(77, 112, 78)
    p = Pad(rock.width, rock.height + 6)
    p.im.alpha_composite(rock)
    w, h = p.w, rock.height + 2
    x0, x1, y0 = w // 2 - 29, w // 2 + 29, h - 56
    p.box(x0 + 4, y0 + 6, x1 - 4, h + 2, '#0c0812')
    for y in range(18):                                                                  # its floor runs away from us
        c = ('#7a5238', '#64422f', '#4a3028', '#33222a', '#1f151f')[min(4, y * 5 // 18)]
        p.box(x0 + 8, h + 1 - y, x1 - 8, h + 2 - y, c)
    for y, c in ((1, '#6a4028'), (7, '#4c2e26'), (13, '#2c1c22')):                          # with the rails on it
        p.box(w // 2 - 14, h - y - 2, w // 2 + 14, h - y, c)
    for x in (w // 2 - 9, w // 2 + 7):
        for y in range(16):
            p.box(x, h + 1 - y, x + 2, h + 2 - y, IRON[3 if y < 4 else 2 if y < 9 else 1])
    for x in (x0, x1 - 10):                                                              # its posts
        p.box(x - 1, y0 - 1, x + 11, h + 3, LINE)
        for i, c in enumerate((5, 5, 4, 4, 4, 3, 3, 2, 2, 1)):
            for y in range(y0, h + 2):
                p.dot(x + i, y, BARK[max(1, c - (1 if (y * 3 + i * 5) % 17 == 0 else 0))])
    p.box(x0 - 8, y0 - 15, x1 + 8, y0 + 4, LINE)                                            # the beam on them: its top and its front
    for y in range(17):
        for x in range(x0 - 7, x1 + 7):
            own = (x * 3 + y * 7) % 19 == 0
            p.dot(x, y0 - 14 + y, BARK[(5 if y < 5 else 4 if y < 10 else 3) - own] if y != 5 else BARK[2])
    for x in (x0 + 3, x1 - 6):
        p.box(x, y0 - 5, x + 3, y0 - 2, IRON[3])
    for s, x in ((1, x0 + 10), (-1, x1 - 11)):                                           # braces
        for i in range(11):
            for t in range(3):
                p.dot(x + s * i, y0 + 15 - i + t, BARK[4 - t])
    for y, a, b in ((y0 + 4, 0, 1), (y0 + 5, -2, 3), (y0 + 6, -3, 4), (y0 + 7, -4, 5), (y0 + 16, -4, 5)):   # a lantern hangs from it: somebody went in
        p.box(w // 2 + a, y, w // 2 + b, y + 1, IRON[2])
    for y in range(y0 + 8, y0 + 16):
        p.box(w // 2 - 4, y, w // 2 + 5, y + 1, IRON[1])
        p.box(w // 2 - 3, y, w // 2 + 4, y + 1, '#ffc860')
    p.box(w // 2 - 1, y0 + 10, w // 2 + 2, y0 + 14, '#fff2b8')
    return trim(p.im)


def monument():
    """Aldric on his stone: two round steps, a drum with his plate on it, a slab, and he (maps/aldric.py)."""
    from maps import aldric
    him = aldric.figure()
    p, cx = Pad(122, 112), 60
    cy = p.h - 3 - 59 * SLANT
    side = lambda t, u: GREY[4 if u < -0.3 else 3 if u < 0.45 else 2 if u < 0.85 else 1]
    for r, z, n in ((59, 6, 26), (46, 12, 20)):                                              # the steps
        p.round(cx, cy - z, r, 6, side, r)
        flat_ring(p, cx, cy - z, r, n, wide=11, turn=z * 0.1)
        p.lid(cx, cy - z, r - 11, GREY[3])
    p.disc(cx, cy - 12 + 5, 35, 17.4, GREY[2])                                             # (the shade of the drum on them)
    p.round(cx, cy - 40, 32, 28, _courses(GREY, 4, 11, 1), 32)
    for x in range(-33, 34):                                                             # and that of the slab on the drum
        y = cy - 40 + 33 * SLANT * math.sqrt(1 - (x / 33.5) ** 2)
        p.dim(cx + x, int(y + 1), cx + x + 1, int(y + 5), 0.72)
    p.round(cx, cy - 46, 36, 6, side, 36)
    flat_ring(p, cx, cy - 46, 36, 16, wide=36)
    p.lid(cx, cy - 46, 33, GREY[4])
    p.disc(cx + 1, cy - 44, 24, 8, GREY[3])
    x, y = cx - 16, int(cy - 21)                                                            # his name, and what they wrote under it
    p.box(x, y, x + 33, y + 13, '#46302d')
    p.box(x + 1, y + 1, x + 32, y + 12, '#a87845')
    p.box(x + 2, y + 2, x + 32, y + 12, '#865b39')
    for dy, row in ((3, '.xxx.xx.xxxx.xxx.xx.xxx.xxx'), (7, '...xx.xxx.xx.xxxx.xx.xxx...')):
        for i, c in enumerate(row):
            if c == 'x':
                p.dot(x + 3 + i, y + dy, '#ead09a')
                p.dot(x + 3 + i, y + dy + 1, '#46302d')
    im = p.ink()
    up = aldric.GY - int(im.height - 2 - 59 * SLANT - 46 + 3)                                  # he stands in the middle of it
    q = Image.new('RGBA', (im.width, im.height + up))
    q.alpha_composite(im, (0, up))
    q.alpha_composite(him, (im.width // 2 - aldric.CX - 1, 0))
    return trim(q)


def ashes(seed=0):
    """A campfire that went out: a ring of stones, and in it what is left of two logs."""
    p, cx, cy = Pad(44, 30), 21, 14

    def stones(front):
        for i in range(10):
            a = (i + 0.5) / 10 * math.tau
            if (math.sin(a) > 0.12) == front:
                x, y, r = cx + math.cos(a) * 15, cy + math.sin(a) * 7.4, 3.3 + (i * 7 % 3) * 0.4
                p.disc(x, y, r + 1, 3.8, LINE)
                p.disc(x, y, r, 2.8, GREY[2])
                p.disc(x - 0.4, y - 0.9, r - 0.5, 1.9, GREY[4])
    p.disc(cx, cy, 14, 6.4, '#4a3a3e')
    p.disc(cx - 1, cy, 9, 3.8, '#786a6a')
    stones(False)
    for x0, y0, x1, y1 in ((-8, 3, 7, -2), (-7, -3, 8, 2)):
        p.line(cx + x0, cy + y0, cx + x1, cy + y1, '#1e1620', 5)
        p.line(cx + x0, cy + y0 - 1, cx + x1, cy + y1 - 1, '#40343e', 3)
        p.line(cx + x0, cy + y0 - 2, cx + x1, cy + y1 - 2, '#786468', 1)
    stones(True)
    return trim(p.im)


def tram(seed=0):
    """The cart of the old mine on its rails, which run down the picture: one looks at the ore in it."""
    p = Pad(36, 40)
    for x in (5, 25):                                                                    # its wheels
        p.box(x, 27, x + 6, 36, IRON[1])
        p.box(x + 1, 28, x + 5, 35, IRON[3])
        p.box(x + 2, 30, x + 4, 33, IRON[1])
    p.seal()
    t = Pad(34, 36)
    t.box(1, 1, 33, 15, WOOD[4])
    t.box(1, 1, 33, 2, WOOD[5])
    t.box(4, 4, 30, 14, '#2a1c2a')
    heap(t, 16, 8, 11.5, 4, COALS if seed % 2 else ('#4a5478', '#8492b4', '#ccd8ec'), seed, 3.4, 5)
    t.box(1, 14, 33, 16, WOOD[5])
    t.boards(1, 16, 33, 28, WOOD, 3, 6, seed)
    for x in (1, 14, 29):
        t.box(x, 15, x + 4, 28, IRON[3])
        t.box(x, 15, x + 1, 28, IRON[5])
    t.box(1, 27, 33, 29, IRON[2])
    t.seal()
    p.over(t.im, 1, 0, 3)
    return trim(p.im)


makers(globals(), fence_up='fence', pillar='pier', barrow='cart', coal='coal', grave='grave', crate='crates', fire='gloomfire', ashes='campfire', tram='cart')
GRAVES = [grave(i) for i in range(5)]
