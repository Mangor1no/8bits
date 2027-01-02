"""What is sold in the open, on wheels ("I want some flowers here, along with a few carts (different variants of market) selling other stuff", the user, 2027-01-01): six carts, and no two have the same shape, so that one knows from
afar who has what. Flowers under a scalloped cloth; Marlo's wagon, patched like his coat, with a diamond on its roof; a heap of cabbages; a tinker's frame hung with pans; toys under a round parasol; books in a little house with
shelves. Besides, what stands before the doors of the shops (maps/shops.py), and the flowers of the beds.

Drawn with the pen of maps/slant.py, from the same 25 degrees: a bed from above and its near side below it, wheels that look at us."""
import math

import numpy as np
from PIL import Image

from maps import pieces as P
from maps.goods import SHINGLE, heap, wheel
from maps.houses import BROWN, RED, TEAL
from maps.kit import makers, rgb, trim
from maps.shops import AMBER, CREAM, CRUST, EMERALD, GOLD, LEAFY, ROSY, RUBY, SKY, STEEL, bottle, dress, helmet, posy, sword
from maps.slant import CRATE, GREY, IRON, LINE, SLANT, WOOD, Pad, barrel, hash_

COPPER = ['#5a2418', '#96442a', '#c8683c', '#ec9a5c', '#ffd29a']
NAVY = ['#1c2450', '#2a3a78', '#3c56a4', '#6284cc', '#a4c0f0']
DIAMOND = ['#2a7a98', '#4cb4d4', '#7fe0f0', '#c4f6ff', '#ffffff']
PATCHES = (['#3a4a66', '#4e6280', '#6a80a0', '#8aa0bc'], ['#8a4424', '#b05c30', '#cc7a48', '#e8a070'], ['#3e7440', '#588e4c', '#74ae60', '#9ccc84'], ['#a08040', '#c4a45c', '#e0c27a', '#f4e0a8'], ['#7a3040', '#9c4450', '#c06068', '#dc8c88'])


# ---- its parts

def under(q, x0, y0, wide, deep, high, ramp, seed=0, trimmed=None):
    """The bed of a cart: its floor from above, its near side below it, painted."""
    b = Pad(wide + 2, deep + high + 2)
    b.boards(1, 1, wide + 1, deep + 1, WOOD, 3, 4, seed)
    b.dim(1, 1, wide + 1, 5, 0.72)
    b.boards(1, deep + 1, wide + 1, deep + high + 1, ramp, 2, 5, seed + 3)
    b.box(1, deep + 1, wide + 1, deep + 2, ramp[4])
    for x in (1, wide - 1):
        b.box(x, deep + 1, x + 2, deep + high + 1, ramp[1 if x > 1 else 3])
    if trimmed:
        b.box(3, deep + high - 2, wide - 1, deep + high - 1, trimmed)
    q.over(b.seal().im, x0 - 1, y0 - 1, 2)
    return q


def wheels(q, y, *at, r=11):
    """Wheels before the near side, their hubs on the line `y`."""
    for i, x in enumerate(at):
        w = Pad(r * 2 + 4, r * 2 + 4)
        wheel(w, r + 1.5, r + 1.5, r, 0.2 + i * 0.5)
        q.over(w.im, x - r - 1, y - r - 1, 2)
    return q


def shafts(q, x, y, long=22, s=1):
    """By these somebody pulls it: down to the ground at their end."""
    for d in (0, 10):
        q.line(x - s * 5, y + d - 1, x + s * long, y + d + 7, WOOD[2], 3)                       # (they begin under its side)
        q.line(x - s * 5, y + d - 1, x + s * long, y + d + 7, WOOD[4], 1)
    for k, c in enumerate((WOOD[4], WOOD[3], WOOD[2])):                                     # the bar between them
        q.line(x + s * (long - 1 + k) - (s < 0) * 2, y + 6, x + s * (long - 1 + k) - (s < 0) * 2, y + 19, c)
    return q


def cloth(wide, high, ramp, other='#fdf4e2', hang=7, step=8):
    """A striped cloth that slopes down to us, its edge cut in scallops."""
    a = Pad(wide, high + hang + 3)
    for y in range(high + hang + 3):
        for x in range(wide):
            on, over, edge = x // step % 2 == 0, y >= high, round(3 * math.sin(math.pi * ((x % step) + 0.5) / step))
            if over and y >= high + hang - 3 + edge:
                continue
            if over:
                c = ramp[2] if on else '#d8c6c4'
            else:
                c = ramp[4 if y < 3 else 3] if on else ('#ffffff' if y < 3 else other)
            a.dot(x, y, c)
    a.box(0, 0, wide, 1, '#fff8ea')
    a.box(0, high, wide, high + 1, '#fff8ea')
    return a.ink()


def post(q, x, y0, y1, ramp=WOOD, wide=3):
    q.box(x, y0, x + wide, y1, ramp[2])
    q.box(x, y0, x + 1, y1, ramp[4])
    return q


def parasol(r, high, ramp, other=CREAM, n=12):
    """A round cloth on a pole, from above: its far half, then its near one, which hides it; a fringe along its edge."""
    deep = r * SLANT
    p, cx, cy = Pad(r * 2 + 4, int(high + deep * 2) + 12), r + 1.5, high + deep + 3
    for part in (-1, 1):
        for i in range(r * 14):
            a = math.pi * i / (r * 14) * part
            k = int((a % math.tau) / math.tau * n)
            on = k % 2 == 0
            for j in range(r + high):
                t = j / (r + high - 1)
                x, y = cx + r * t * math.cos(a), cy - high * (1 - t ** 1.25) + deep * t * math.sin(a)
                light = 3 if math.cos(a) < 0.25 else 2
                light += (t < 0.22) - (t > 0.9) + (part < 0 and math.cos(a) < 0)
                p.dot(x, y, (ramp if on else other)[max(0, min(4, light))])
            if part > 0:                                                                # the fringe hangs down from its near edge
                x, y = cx + r * math.cos(a), cy + deep * math.sin(a)
                u = (a % math.tau) / math.tau * n % 1
                for v in range(1, 3 + round(3 * math.sin(math.pi * u))):
                    p.dot(x, y + v, (ramp if on else other)[1 if on else 2])
    p.disc(cx, cy - high - 1, 2, 2, GOLD[2])
    p.dot(cx - 0.6, cy - high - 2, GOLD[4])
    return p.ink()


def cabbage(r=6.5, seed=0):
    p, c = Pad(int(r * 2) + 4, int(r * 2) + 3), r + 1
    dark, mid, leaf, pale, vein = '#2e5636', '#4c7e44', '#78a850', '#a8cc6c', '#dcecac'
    p.disc(c, c, r, r * 0.94, dark)
    p.disc(c - 0.4, c - 0.3, r - 1, r * 0.94 - 1, mid)
    p.disc(c - 0.2, c - 0.6, r - 2, r - 2.4, leaf)
    p.disc(c - 0.8, c - 1.6, r - 3.4, r - 4, pale)
    for a in (0.5, 1.5, 2.6):                                                            # the veins of its outer leaves
        for i in range(2, int(r)):
            p.dot(c + math.cos(a + seed) * i, c + math.sin(a + seed) * i * 0.9, vein if i < r - 2 else leaf)
    p.line(c - 2, c - 3, c + 1, c - 4, vein)
    return p.ink('#22402c')


# ---- the six

def flower_cart(seed=0):
    """Dora's: buckets of flowers in two rows, one over the other, under a small pink cloth."""
    q = Pad(104, 88)
    shafts(q, 72, 58)
    for x in (9, 69):
        post(q, x, 12, 58)
    q.seal()
    under(q, 7, 44, 66, 14, 12, LEAFY, seed, CREAM[3])
    for row, (y, off, kinds) in enumerate(((50, 3, (AMBER, RUBY, CREAM, SKY)), (60, -1, (ROSY, CREAM, AMBER, RUBY)))):
        for i, c in enumerate(kinds):
            im = posy(c, '#8490ac', 5, '#c4d2e0')
            q.over(im, 9 + off + i * 15, y - im.height, 2)
    wheels(q, 73, 28, r=12)
    post(q, 62, 69, 84)
    q.over(cloth(74, 14, ROSY), 3, 2, 4, 0.7)
    return trim(q.im)


def gem(ramp=DIAMOND, r=8):
    """A cut stone: a table, a girdle, a point."""
    p, c = Pad(int(r * 2) + 3, int(r * 1.8) + 3), r + 0.5
    for y in range(int(r * 1.7)):
        half = r * (0.62 + 0.38 * y / (r * 0.5)) if y < r * 0.5 else r * (1 - (y - r * 0.5) / (r * 1.2))
        for x in range(-round(half), round(half) + 1):
            if y < r * 0.5:
                k = 4 if x < -half * 0.3 else 3 if x < half * 0.4 else 2
            else:
                k = 3 if x < -half * 0.35 else 2 if x < half * 0.3 else 1
            p.dot(c + x, y + 1, ramp[k])
    p.line(c - r + 1, 1 + r * 0.5, c + r - 1, 1 + r * 0.5, ramp[4])
    p.dot(c - r * 0.4, 2, '#ffffff')
    return p.ink('#1c4a68')


def gem_wagon(seed=0):
    """Marlo's Glimmer Cart (docs/systems/economy.md): a traveller's wagon, its cloth roof patched like his coat; a hatch in its side, and on dark velvet what glitters."""
    q = Pad(110, 104)
    shafts(q, 82, 66, 20)
    q.seal()
    b = Pad(82, 50)                                                                      # its side
    b.boards(1, 1, 77, 40, NAVY, 2, 8, 3, True)
    for x in (1, 74):
        b.box(x, 1, x + 3, 40, GOLD[1])
        b.box(x, 1, x + 1, 40, GOLD[3])
    b.box(1, 36, 77, 40, GOLD[1])
    b.box(1, 36, 77, 37, GOLD[3])
    b.box(11, 3, 67, 29, GOLD[1])                                                        # the hatch: a lit room, a shelf with stones on velvet
    b.box(11, 3, 67, 4, GOLD[4])
    b.box(13, 5, 65, 28, '#6a2440')
    b.box(13, 5, 65, 8, '#451630')
    b.box(13, 18, 65, 20, GOLD[2])
    b.box(13, 20, 65, 21, '#3a1228')
    for i, c in enumerate((RUBY, DIAMOND, EMERALD, DIAMOND, AMBER)):
        g = gem(c, 4)
        b.im.alpha_composite(g, (15 + i * 10, 19 - g.height))
    q.over(b.seal().im, 4, 38, 2)
    d = Pad(62, 20)                                                                      # the board before it, a cloth of velvet, and the best of them
    d.box(1, 1, 59, 9, '#7a2844')
    d.box(1, 1, 59, 2, '#b04a64')
    for x in range(1, 59):
        for y in range(9, 13 + (x // 4 % 2)):
            d.dot(x, y, '#5a1c36' if y < 12 else GOLD[2])
    q.over(d.seal().im, 13, 64, 3)
    for i, (c, r) in enumerate(((DIAMOND, 4), (AMBER, 3), (DIAMOND, 5), (RUBY, 3), (DIAMOND, 4), (EMERALD, 3))):
        g = gem(c, r)
        q.over(g, 16 + i * 9, 73 - g.height, 1)
    wheels(q, 84, 19, 66, r=11)
    wide = 86                                                                            # the roof: a hoop of cloth over it, one looks on its near side and its top
    a = Pad(wide, 40)
    for y in range(36):
        t = y / 35                                                                       # 0 its far edge, 1 the near one
        lit = 3 if 0.12 < t < 0.42 else 2 if t < 0.74 else 1
        for x in range(wide - 2):
            v = y // 12
            u = (x + v * 7) // 15
            c = PATCHES[int(hash_(u, v, 4) * 5)]
            k = lit - (hash_(x // 3, y // 2, 2) < 0.12)
            if y % 12 == 0 or (x + v * 7) % 15 == 0:                                       # its seams, in big stitches
                a.dot(x + 1, y + 1, c[0] if (x + y) % 3 else '#f4ead0')
            else:
                a.dot(x + 1, y + 1, c[max(0, min(3, k))])
    a.box(1, 34, wide - 1, 37, GOLD[2])
    a.box(1, 34, wide - 1, 35, GOLD[4])
    m = np.array(a.ink())                                                                # round at its ends, where the hoop goes up
    for x in range(m.shape[1]):
        cut = {0: 9, 1: 6, 2: 4, 3: 3, 4: 2, 5: 1}.get(min(x, m.shape[1] - 1 - x), 0)
        m[:cut, x] = 0
        if cut:
            m[cut, x] = (*rgb(LINE), 255)
    q.over(Image.fromarray(m, 'RGBA').copy(), 0, 8, 4, 0.7)
    for x in (2, 78):                                                                    # a lantern at both ends
        q.box(x + 2, 44, x + 3, 47, LINE)
        q.box(x, 47, x + 5, 54, LINE)
        q.box(x + 1, 48, x + 4, 53, P.PANE[3])
        q.box(x + 1, 48, x + 2, 53, P.PANE[4])
    g = gem(DIAMOND, 8)                                                                  # and his sign
    post(q, 41, 14, 22)
    q.over(g, 43 - g.width // 2, 3, 2)
    return trim(q.im)


def cabbage_cart(seed=0):
    """Odo's. He has so many cabbages."""
    q = Pad(104, 84)
    shafts(q, 70, 57)
    wheel(q, 34, 34, 12)
    q.seal()
    under(q, 3, 40, 68, 17, 12, BROWN, seed, None)
    for y, x0, n, step in ((43, 9, 5, 11.5), (35, 15, 4, 11.5), (51, 4, 6, 11), (27, 21, 3, 11.5), (43, 9, 5, 11.5), (35, 15, 4, 11.5), (20, 27, 2, 11.5)):
        for i in range(n):
            c = cabbage(6.6, i * 1.3 + y)
            q.over(c, x0 + i * step - 1, y - 8, 1)
    wheels(q, 69, 34, r=12)
    s = Pad(22, 20)                                                                      # and a slate with their price on it
    s.box(1, 1, 19, 14, WOOD[3])
    s.box(1, 1, 19, 2, WOOD[5])
    s.box(3, 3, 17, 12, '#34384e')
    s.disc(8, 7, 2.6, 2.4, '#a8cc6c')
    s.box(12, 5, 13, 11, '#f0ead8')
    q.over(s.ink(), 50, 58, 1)
    return trim(q.im)


def pan(r=6, ramp=COPPER):
    """It hangs by its handle; one looks at its bottom."""
    p = Pad(int(r * 2) + 4, int(r * 2) + 14)
    c = r + 1
    p.box(c - 1, 0, c + 1, 10, ramp[1])
    p.box(c - 1, 0, c, 10, ramp[3])
    p.disc(c, 9 + r, r, r, ramp[1])
    p.disc(c - 0.3, 8.7 + r, r - 1, r - 1, ramp[2])
    p.disc(c - 0.8, 8 + r, r - 2.4, r - 2.4, ramp[3])
    p.disc(c - r * 0.35, 8 + r * 0.55, 1.2, 1, ramp[4])
    return p.ink()


def jug(ramp, high=14, handle=True):
    p = Pad(18, high + 4)
    for y in range(high):
        t = y / (high - 1)
        half = 3 if t < 0.18 else 2.4 if t < 0.3 else 2.4 + 3.4 * math.sin(math.pi * min(1, (t - 0.3) / 0.9))
        for x in range(-round(half), round(half) + 1):
            p.dot(6 + x, 1 + y, ramp[3 if x < -half * 0.3 else 2 if x < half * 0.5 else 1])
        if 0.5 < t < 0.64:
            p.box(6 - round(half), 1 + y, 7 + round(half), 2 + y, CREAM[3])
    if handle:
        for y in range(3, 9):
            p.dot(11 + (1 if 4 <= y < 8 else 0), y, ramp[2])
    p.box(4, 1, 9, 2, ramp[4])
    return p.ink()


def kettle(ramp=STEEL):
    p = Pad(22, 20)
    p.disc(9, 11, 6.4, 5.4, ramp[1])
    p.disc(8.6, 10.6, 5.4, 4.4, ramp[2])
    p.disc(7.4, 9.4, 3, 2.2, ramp[3])
    p.line(15, 11, 19, 6, ramp[2], 2)
    p.box(7, 4, 12, 6, ramp[1])
    for a in range(12):
        t = math.pi * a / 11
        p.dot(9 - math.cos(t) * 6, 5 - math.sin(t) * 5, WOOD[3])
    return p.ink()


def pan_cart(seed=0):
    """The tinker's: a frame under a roof of shingles, pans and a kettle on its hooks, jugs in three glazes on the boards."""
    q = Pad(106, 96)
    shafts(q, 76, 67)
    for x in (8, 74):
        post(q, x, 16, 70, WOOD, 4)
    q.box(12, 24, 74, 27, WOOD[2])
    q.box(12, 24, 74, 25, WOOD[4])
    q.seal()
    under(q, 5, 54, 74, 13, 12, TEAL, seed + 1, CREAM[3])
    for x, im in ((12, pan(6)), (27, pan(4.6, STEEL)), (39, kettle()), (58, pan(5.4))):
        q.over(im, x, 27, 0)
    for x, y, im in ((8, 66, jug(SKY)), (21, 64, jug(CREAM, 11)), (33, 67, jug(COPPER, 15)), (47, 65, jug(EMERALD, 11, False)), (58, 67, jug(SKY, 12)), (70, 65, jug(AMBER, 10, False))):
        q.over(im, x - 1, y - im.height, 2)
    wheels(q, 82, 22, 62, r=11)
    a = Pad(84, 26)                                                                      # its roof
    for y in range(22):
        for x in range(82):
            row, col = y // 5, (x + (y // 5 % 2) * 4) // 8
            k = 3 + (hash_(row, col, 5) > 0.66) - (hash_(row, col, 5) < 0.22) + (y < 4)
            if y % 5 == 4 or (x + (y // 5 % 2) * 4) % 8 == 0:
                k = 1
            a.dot(1 + x, 1 + y, SHINGLE[max(0, min(5, k))])
    a.box(1, 1, 83, 2, SHINGLE[5])
    a.box(1, 21, 83, 24, WOOD[2])
    a.box(1, 21, 83, 22, WOOD[4])
    q.over(a.ink(), 0, 2, 4, 0.66)
    return trim(q.im)


def horse():
    """A little horse of wood on wheels."""
    p = Pad(20, 19)
    c = ['#7a3a24', '#b0603a', '#d88c58', '#f4bc88']
    p.box(4, 7, 13, 12, c[2])
    p.box(4, 7, 13, 8, c[3])
    p.box(11, 2, 15, 9, c[2])
    p.box(13, 2, 18, 5, c[2])
    p.box(11, 1, 13, 8, '#f4ead0')
    p.dot(15, 3, LINE)
    for x in (4, 11):
        p.box(x, 12, x + 2, 15, c[1])
    p.box(6, 7, 10, 9, RUBY[2])
    p.box(2, 15, 16, 16, EMERALD[2])
    for x in (4, 13):
        p.disc(x, 17, 1.4, 1.4, AMBER[3])
    p.line(3, 8, 1, 12, '#f4ead0')
    return p.ink()


def drum_toy():
    p = Pad(14, 13)
    p.round(6, 4, 5, 6, lambda t, u: RUBY[3 if u < -0.4 else 2 if u < 0.5 else 1] if 0.16 < t < 0.84 else GOLD[3])
    p.lid(6, 4, 5, CREAM[3])
    return p.ink()


def ball(ramp=SKY):
    p = Pad(12, 12)
    p.disc(5, 5, 4.6, 4.6, ramp[2])
    p.disc(5, 5, 2, 4.6, CREAM[3])
    p.disc(3.6, 3.4, 1.4, 1.2, ramp[4])
    return p.ink()


def toy_cart(seed=0):
    """Toys under a great round parasol; the pinwheels on it turn (`life`)."""
    q = Pad(100, 100)
    shafts(q, 74, 71)
    post(q, 40, 30, 62, WOOD, 4)
    q.seal()
    under(q, 7, 56, 68, 15, 12, RUBY, seed + 2, AMBER[3])
    for x, y, im in ((9, 63, horse()), (29, 62, ball()), (44, 62, drum_toy()), (57, 63, horse()), (18, 72, ball(EMERALD)), (31, 71, drum_toy()), (45, 72, ball(AMBER)), (60, 72, ball(ROSY))):
        q.over(im, x, y - im.height, 2)
    wheels(q, 84, 24, 60, r=11)
    c = parasol(36, 14, RUBY, CREAM)
    q.over(c, 42 - c.width // 2, 5, 4, 0.66)
    for x in (6, 74):                                                                    # the sticks of the pinwheels
        post(q, x, 40, 62, WOOD, 2)
    return trim(q.im)


def book_cart(seed=0):
    """Books and maps: a little house on wheels whose front is open, two shelves of books, a barrel of rolled maps beside it, a lantern under its roof."""
    q = Pad(104, 100)
    shafts(q, 72, 66)
    q.seal()
    b = Pad(72, 48)
    b.boards(1, 1, 69, 46, WOOD, 2, 6, 7, True)
    b.box(4, 4, 66, 42, '#33202c')
    r = np.random.default_rng(3)
    for foot in (22, 41):
        x = 5
        while x < 62:
            c = (RUBY, SKY, EMERALD, AMBER, CREAM, ROSY, TEAL)[int(r.integers(0, 7))]
            w, h = int(r.integers(3, 6)), int(r.integers(11, 16))
            if r.random() < 0.12:                                                        # one that leans
                b.line(x + 4, foot - h, x, foot - 1, c[2], 3)
                x += 7
                continue
            b.box(x, foot - h, x + w, foot, c[2])
            b.box(x, foot - h, x + 1, foot, c[3])
            b.box(x + w - 1, foot - h, x + w, foot, c[1])
            b.box(x, foot - h + 3, x + w, foot - h + 4, GOLD[3] if c is not CREAM else '#a06a50')
            x += w
        b.box(3, foot, 67, foot + 3, WOOD[4])
        b.box(3, foot + 2, 67, foot + 3, WOOD[1])
    for x in (1, 66):
        b.box(x, 1, x + 3, 46, WOOD[3])
        b.box(x, 1, x + 1, 46, WOOD[5])
    q.over(b.seal().im, 4, 32, 2)
    wheels(q, 84, 20, 58, r=11)
    a = Pad(84, 36)                                                                      # its roof: blue shingles, the ridge along the street
    for y in range(30):
        cut = max(0, 7 - y // 2) if y < 14 else 0
        for x in range(cut, 82 - cut):
            row, col = y // 5, (x + (y // 5 % 2) * 4) // 8
            k = 2 + (hash_(row, col, 9) > 0.66) - (hash_(row, col, 9) < 0.22) + (y < 6)
            if y % 5 == 4 or (x + (y // 5 % 2) * 4) % 8 == 0:
                k = 1
            a.dot(1 + x, 1 + y, P.SLATE[max(0, min(4, k))])
    a.box(7, 1, 77, 3, P.SLATE[4])
    a.box(1, 29, 83, 32, WOOD[2])
    a.box(1, 29, 83, 30, WOOD[4])
    q.over(a.ink(), 0, 4, 4, 0.66)
    q.box(73, 40, 74, 44, LINE)
    q.box(71, 44, 77, 53, LINE)
    q.box(72, 45, 76, 52, P.PANE[3])
    q.box(72, 45, 74, 52, P.PANE[4])
    return trim(q.im)


# ---- what stands before the shops, so that one knows them by their wares too

def arms(seed=0):
    """A barrel with swords in it: before the smithy."""
    b = barrel(9, 20, seed)
    p = Pad(b.width + 16, b.height + 20)
    cx = p.w // 2
    for s, c in ((0, '#2c4a78'), (-1, '#7a2a30'), (1, '#3c5a34')):                          # their hilts stick out, each leans its own way
        q = Pad(p.w, p.h)
        sword(q, cx + s * 11, 4 if s else 1, cx + s * 3, 30, 3, GOLD, c)
        p.im.alpha_composite(q.seal().im)
    p.im.alpha_composite(b, (cx - b.width // 2, 17))
    return trim(p.im)


def suit(seed=0):
    """A suit of armour on its stand."""
    p = Pad(30, 52)
    p.box(13, 30, 16, 46, WOOD[2])
    p.box(13, 30, 14, 46, WOOD[4])
    p.disc(14, 46, 8, 3, WOOD[1])
    p.disc(14, 45, 7.4, 2.6, WOOD[4])
    p.seal()
    b = Pad(30, 52)
    for y in range(24):                                                                  # breast, belt, and the skirt of plates
        half = 9 if y < 3 else 7.4 - (y - 3) * 0.16 if y < 12 else 6 + (y - 12) * 0.34
        for x in range(-round(half), round(half) + 1):
            k = 4 if -5 < x < -2 and y < 12 else 3 if x < 1 else 2 if x < 5 else 1
            if y in (15, 19):
                k = max(0, k - 2)
            b.dot(14 + x, 15 + y, STEEL[k])
    b.box(8, 26, 21, 28, GOLD[2])
    b.box(13, 26, 16, 28, GOLD[4])
    for s in (-1, 1):
        b.disc(14 + s * 9, 17, 3.6, 3.2, STEEL[2 if s > 0 else 3])
        b.dot(14 + s * 9 - 1, 15, STEEL[4])
    p.over(b.seal().im, 0, 0, 2)
    h = helmet()
    p.over(h, 14 - h.width // 2, 1, 2)
    return trim(p.im)


def bolts(seed=0):
    """Rolls of cloth in a crate: before the tailor's."""
    p = Pad(44, 42)
    for row, (y, off, ramps) in enumerate(((20, 5, (SKY, ROSY, AMBER)), (27, 1, (RUBY, EMERALD, CREAM, SKY)))):
        for i, c in enumerate(ramps):
            x = 5 + off + i * 9
            r = Pad(44, 42)
            r.round(x, y - 15, 4, 18, lambda t, u, c=c: c[3 if u < -0.3 else 2 if u < 0.5 else 1])
            r.lid(x, y - 15, 4, c[4], 2)
            r.dot(x, y - 15, c[1])
            r.dot(x - 1, y - 15, c[1])
            p.over(r.seal().im, 0, 0, 0)
    c = Pad(44, 42)
    c.boards(1, 24, 41, 36, CRATE, 3, 6, seed)
    c.box(1, 24, 41, 25, CRATE[5])
    c.box(1, 35, 41, 36, CRATE[1])
    p.over(c.seal().im, 0, 0, 0)
    return trim(p.im)


def dummy(ramp=LEAFY, kind=2, seed=0):
    """A cloak, a coat or a dress on a dummy."""
    return dress(ramp, kind=kind, high=28)


def breads(seed=0):
    """A table with two baskets: loaves and buns, long ones standing. Before the bakery."""
    p = Pad(48, 44)
    for x in (4, 38):
        p.box(x, 24, x + 4, 40, WOOD[2])
        p.box(x, 24, x + 1, 40, WOOD[4])
    p.box(6, 22, 40, 32, '#3c2a34')
    p.seal()
    t = Pad(48, 44)
    t.boards(1, 13, 45, 25, WOOD, 4, 4, seed)
    for x in range(44):
        t.box(1 + x, 25, 2 + x, 30 - (x % 6 in (0, 5)), '#f8ecd2' if x // 6 % 2 else RED[3])
    p.over(t.seal().im, 0, 0, 2)
    for x, n in ((3, 0), (25, 1)):
        b = Pad(24, 22)
        if n:                                                                            # long loaves
            for i, u in enumerate((5, 9, 13, 16)):
                b.line(u, 12, u + (i - 1.5) * 1.6, 1 + i % 2, CRUST[1], 4)
                b.line(u, 12, u + (i - 1.5) * 1.6, 1 + i % 2, CRUST[3], 2)
        else:
            heap(b, 10, 8, 7, 3, (CRUST[1], CRUST[3], CRUST[4]), seed, 3.4, 5.4)
        b.box(2, 11, 19, 18, '#a8743c')
        for u in range(2, 19):
            for v in range(11, 18):
                b.dot(u, v, ('#c89450', '#8a5a2c')[(u // 2 + v // 2) % 2])
        b.box(2, 11, 19, 12, '#e8bc74')
        p.over(b.seal().im, x, 2, 1)
    return trim(p.im)


def cauldron(seed=0):
    """It bubbles over its coals, as green as what is in the flask over the door. Before the apothecary's."""
    p = Pad(36, 36)
    p.lid(17, 29, 14, '#5c5a6c')
    for a in range(9):
        t = a * math.tau / 9
        p.disc(17 + math.cos(t) * 12, 29 + math.sin(t) * 12 * SLANT, 3, 2.4, GREY[3 if math.sin(t) < 0 else 4])
    for x, c in ((12, '#ffb040'), (16, '#e8602c'), (21, '#ffb040'), (18, '#fff2b0')):
        p.disc(x, 30, 2, 1.6, c)
    p.seal()
    k = Pad(36, 36)
    k.round(16, 9, 11, 8, lambda t, u: IRON[3 if u < -0.35 else 2 if u < 0.4 else 1], 12.6)
    k.round(16, 17, 12.6, 7, lambda t, u: IRON[3 if u < -0.45 else 2 if u < 0.25 else 1], 7)
    k.lid(16, 9, 12, IRON[4])
    k.lid(16, 9.4, 10, IRON[0])
    k.lid(16, 10, 9.2, EMERALD[2])
    k.disc(14, 9, 5, 2.4, EMERALD[3])
    for x, y, r in ((10, 8, 1.6), (19, 11, 1.4), (21, 8, 1.2), (14, 12, 1.0)):
        k.disc(x, y, r, r * 0.9, EMERALD[4])
    p.over(k.seal().im, 1, 1, 2)
    return trim(p.im)


def vials(seed=0):
    """A little table with bottles in all colours."""
    p = Pad(42, 42)
    for x in (4, 32):
        p.box(x, 24, x + 4, 39, WOOD[2])
        p.box(x, 24, x + 1, 39, WOOD[4])
    p.seal()
    t = Pad(42, 42)
    t.boards(1, 15, 39, 26, WOOD, 4, 4, seed)
    t.box(1, 26, 39, 30, WOOD[2])
    p.over(t.seal().im, 0, 0, 2)
    for x, y, c, k in ((3, 20, RUBY, 1), (13, 19, AMBER, 0), (25, 20, SKY, 1), (7, 26, EMERALD, 0), (18, 26, ROSY, 2), (28, 25, AMBER, 2)):
        b = bottle(c, k)
        p.over(b, x, y - b.height, 1)
    return trim(p.im)


def flower_steps(seed=0):
    """Three steps with pots on them: before the flower shop."""
    p = Pad(56, 54)
    for i, y in enumerate((20, 31, 42)):
        s = Pad(56, 54)
        x0, x1 = 8 - i * 3, 46 + i * 3
        s.boards(x0, y - 4, x1, y + 2, WOOD, 4, 3, seed + i)
        s.box(x0, y + 2, x1, y + 9, WOOD[1])
        s.box(x0, y + 2, x1, y + 3, WOOD[3])
        p.over(s.seal().im, 0, 0, 1)
        for j in range(3):
            f = posy((RUBY, CREAM, AMBER, SKY, ROSY)[(i * 2 + j * 3) % 5], n=5 if (i + j) % 3 else 4)
            p.over(f, x0 + 1 + j * (x1 - x0 - 16) // 2, y + 1 - f.height, 1)
    return trim(p.im)


def kennel(seed=0):
    """A small house for a small dog, and its bowl: before June's."""
    p = Pad(44, 44)
    b = Pad(44, 44)
    b.boards(5, 18, 31, 36, WOOD, 3, 5, seed, True)
    for y in range(18):                                                                  # its gable
        half = 13 * (1 - (17 - y) / 13) if y > 4 else 0
        if half > 0:
            b.box(18 - half, y + 1, 18 + half, y + 2, WOOD[3])
    b.disc(18, 27, 6, 7, '#2a1c2a')
    b.box(12, 27, 25, 36, '#2a1c2a')
    b.box(13, 33, 24, 36, '#c0913e')
    p.im.alpha_composite(b.seal().im)
    r = Pad(44, 44)
    for s in (-1, 1):                                                                    # its roof runs back
        for d in range(17):
            for k in range(13):
                x, y = 18 + s * d, 4 + d * 0.95 - k * 0.0
                r.dot(x, y + 8 - k, RED[(3 if s < 0 else 2) - ((d + k // 4) % 4 == 3) + (d < 2)])
    p.over(r.seal().im, 0, 0, 2)
    c = Pad(16, 12)
    c.round(6, 4, 5, 4, lambda t, u: SKY[3 if u < -0.3 else 2], 5.6)
    c.lid(6, 4, 5, SKY[4])
    c.lid(6, 4.4, 3.8, '#8a5028')
    p.over(c.ink(), 29, 31, 0)
    return trim(p.im)


# ---- the flowers of the beds: each a clump as a gardener plants them, close together, one kind and one colour
# No black round them ("check the props that have bold black border and reduce theirs (flowers, beehives, etc)", the user, 2027-01-02): each had two dark rings, its own and the clump's.

def petal(ramp):
    """The line round a bloom: a darker shade of its own colour, between the darkest two of its ramp."""
    a, b = rgb(ramp[0]), rgb(ramp[1])
    return '#%02x%02x%02x' % tuple(int(u * 0.25 + v * 0.75) for u, v in zip(a, b))


def leafed(p, heads):
    """The green with a thin line of dark green, and before it the blooms, each with its own."""
    q = Pad(p.w + 2, p.h + 2)
    q.im.alpha_composite(p.im, (1, 1))
    q.seal(LEAFY[1])
    for im in heads:
        q.im.alpha_composite(im, (1, 1))
    return trim(q.im)


def tulips(ramp=RUBY, seed=0, n=5):
    """Cups on straight stems, broad blades of leaves."""
    p, r = Pad(30, 27), np.random.default_rng(seed)
    at = [(4 + i * 5 + r.uniform(-0.8, 0.8), (9, 4, 7, 3, 8)[(i + seed) % 5] + r.uniform(-1, 1)) for i in range(n)]
    for x, y in at:
        for s, k in ((-1, 3), (1, 2)):
            p.line(x, 24, x + s * 2.6, 15 + r.integers(0, 3), LEAFY[k], 2)
        p.line(x, y + 4, x, 24, LEAFY[3])
    heads = []
    for x, y in sorted(at, key=lambda q: q[1]):
        c = Pad(30, 27)
        c.box(x - 2, y, x + 3, y + 5, ramp[2])
        c.box(x - 2, y, x, y + 4, ramp[3])
        c.box(x - 1, y + 5, x + 2, y + 6, ramp[1])
        c.dot(x - 2, y - 1, ramp[3])
        c.dot(x, y - 1, ramp[4])
        c.dot(x + 2, y - 1, ramp[2])
        c.dot(x + 2, y + 4, ramp[1])
        heads.append(c.seal(petal(ramp)).im)
    return leafed(p, heads)


def daisies(ramp=CREAM, seed=0, n=7, heart=GOLD):
    """Stars round a golden heart, over a cushion of leaves."""
    p, r = Pad(30, 25), np.random.default_rng(seed)
    for x, y, q in ((8, 17, 6.5), (19, 17, 6.8), (14, 14, 7.5)):
        p.disc(x, y, q, q * 0.72, LEAFY[1])
    for x, y, q in ((7, 15, 5.4), (18, 15, 5.6), (13, 12, 6.2)):
        p.disc(x, y, q, q * 0.7, LEAFY[2])
    for i in range(30):
        x, y = r.uniform(2, 25), r.uniform(8, 20)
        p.line(x, y, x + r.integers(-1, 2), y - 2, LEAFY[3])
    heads = []
    for x, y in ((5, 9), (13, 4), (21, 8), (10, 13), (18, 14), (3, 15), (24, 15), (13, 9))[:n]:
        x, y = x + r.integers(-1, 2), y + r.integers(0, 2)
        c = Pad(30, 25)
        for j, row in enumerate(('..ab..', '.aabb.', 'abyzab', 'bcyzbc', '.bbcc.', '..cb..')):           # six petals' width, and a golden eye
            for i, q in enumerate(row):
                if q != '.':
                    c.dot(x - 2 + i, y - 2 + j, {'a': ramp[4], 'b': ramp[3], 'c': ramp[2], 'y': heart[4], 'z': heart[2]}[q])
        heads.append(c.seal(petal(ramp)).im)
    a = np.array(p.im)
    a[22:] = 0
    return leafed(Pad_of(a), heads)


def roses(ramp=ROSY, seed=0, n=7):
    """A low bush full of round blooms."""
    p = Pad(28, 24)
    r = np.random.default_rng(seed)
    for x, y, q in ((8, 14, 6), (18, 14, 6.4), (13, 10, 7), (13, 16, 8)):
        p.disc(x, y, q, q * 0.84, LEAFY[1])
    for x, y, q in ((7, 12, 5), (17, 12, 5.4), (12, 8, 6)):
        p.disc(x, y, q, q * 0.8, LEAFY[2])
    for i in range(26):
        p.dot(r.uniform(3, 23), r.uniform(5, 18), LEAFY[3])
    for x, y in ((6, 10), (13, 5), (20, 10), (10, 13), (17, 15), (4, 16), (13, 10), (22, 16))[:n]:
        p.disc(x, y, 2.8, 2.6, ramp[1])
        p.disc(x - 0.3, y - 0.4, 2, 1.8, ramp[2])
        p.disc(x - 0.7, y - 0.9, 1.1, 0.9, ramp[3])
        p.dot(x - 1, y - 1, ramp[4])
    a = np.array(p.im)
    a[22:] = 0
    return leafed(Pad_of(a), [])


def sunflowers(ramp=AMBER, seed=0, n=3):
    """As high as a child, each leaf where the stem gives it room."""
    p, r = Pad(34, 44), np.random.default_rng(seed)
    at = [(6 + i * 10 + r.uniform(-1, 1), (12, 6, 10)[(i + seed) % 3] + r.uniform(-1, 1)) for i in range(n)]
    for i, (x, y) in enumerate(at):
        p.line(x, y + 3, x, 41, LEAFY[2], 2)
        p.line(x, y + 3, x, 41, LEAFY[3])
        for s, v in ((-1, 20 + i * 3), (1, 27 - i), (-1, 34 + i % 2)):                       # leaves like hearts, their tips down
            for k in range(5):
                p.box(x + (s > 0) + s * (1 + k) - (s < 0), v - 1 + k * 0.7, x + (s > 0) + s * (1 + k) + 1 - (s < 0), v + 3 + k * 0.5 - (k == 4) * 2, LEAFY[3 if s < 0 else 2])
    p.seal(LEAFY[1])
    for x, y in sorted(at, key=lambda q: q[1]):
        f = Pad(34, 44)
        for a in range(12):
            t = a * math.tau / 12
            f.disc(x + math.cos(t) * 4.6, y + math.sin(t) * 4.4, 1.7, 1.6, ramp[3 if math.sin(t) < 0.4 else 2])
        f.disc(x, y, 3.1, 3, '#6a3a1c')
        f.disc(x - 0.5, y - 0.6, 1.9, 1.7, '#96582a')
        p.im.alpha_composite(f.seal(petal(ramp)).im)
    return trim(p.im)


def bells(ramp=SKY, seed=0, n=5):
    """Spikes of small blooms, blue as the evening."""
    p, r = Pad(30, 28), np.random.default_rng(seed)
    at = [(4 + i * 5 + r.uniform(-0.8, 0.8), (7, 3, 6, 2, 8)[(i + seed) % 5] + r.uniform(-1, 1)) for i in range(n)]
    for x, y in at:
        p.line(x, y, x, 25, LEAFY[2])
        p.line(x - 1, 24, x - 3, 16, LEAFY[2], 2)
        p.line(x + 1, 24, x + 3, 17, LEAFY[3], 2)
    heads = []
    for x, y in sorted(at, key=lambda q: q[1]):
        c = Pad(30, 28)
        for i in range(6):
            w = (0, 1, 1, 2, 2, 1)[i]
            for dx in range(-w, w + 1):
                c.dot(x + dx, y + i * 2, ramp[3 if dx < 0 else 2 if dx == 0 else 1])
                if (dx + i) % 2 == 0:
                    c.dot(x + dx, y + i * 2 + 1, ramp[4 if dx < 0 else 2])
        heads.append(c.seal(petal(ramp)).im)
    return leafed(p, heads)


def Pad_of(a):
    p = Pad(a.shape[1], a.shape[0])
    p.im = Image.fromarray(a, 'RGBA').copy()
    return p


def bed_ground(rx, ry, seed=0):
    """The earth of a bed from above, dark and soft, and the stones round it: no two alike, none in a straight line. It is painted on the ground (`Land.stamp`)."""
    r = np.random.default_rng(seed)
    w, h = int(rx * 2.5), int(ry * 2.5)
    p, cx, cy = Pad(w, h), w / 2, h / 2
    a1, a2 = r.uniform(0, 6, 2)
    edge = lambda t: 1 + 0.07 * math.sin(3 * t + a1) + 0.05 * math.sin(5 * t + a2)
    for y in range(h):
        for x in range(w):
            u, v = (x - cx) / rx, (y - cy) / ry
            d = math.hypot(u, v) / edge(math.atan2(v, u))
            if d < 1:
                n = hash_(x // 3, y // 2, seed)
                p.dot(x, y, '#5a3a2e' if n > 0.66 else '#3e2628' if n < 0.24 else '#4c3029')
    t, ring = 0.0, []
    while t < math.tau:                                                                  # its stones, the near ones last
        ring.append((t, r.uniform(0.9, 1.25)))
        t += 7.6 * ring[-1][1] / math.hypot(rx * math.sin(t), ry * math.cos(t))
    for t, k in sorted(ring, key=lambda q: math.sin(q[0])):
        x, y = cx + rx * edge(t) * math.cos(t), cy + ry * edge(t) * math.sin(t)
        q = Pad(w, h)
        q.disc(x, y, 3.4 * k, 2.5, GREY[2])
        q.disc(x - 0.2, y - 0.8, 3.2 * k, 1.9, GREY[4])
        q.disc(x - 0.8, y - 1.2, 1.9 * k, 1.0, GREY[5])
        p.im.alpha_composite(q.seal('#4a3a40').im)
    return p.im


makers(globals(), flower_cart='stall', gem_wagon='stall', cabbage_cart='stall', pan_cart='stall', toy_cart='stall', book_cart='stall', arms='barrel', suit='post', bolts='crates', dummy='post', breads='table', cauldron='pot', vials='table', flower_steps='planter', kennel='crates',
       tulips='blossoms', daisies='blossoms', roses='blossoms', sunflowers='blossoms', bells='blossoms')
