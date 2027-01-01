"""Of every small thing several kinds ("make some variants of smaller props like the benches/carts/kios/boxes so the game has more depth", the user, 2027-01-02). Until then each was drawn once and stood everywhere: one bench,
one stack of crates, one stall in four colours.

    bench(i)   6: planks, painted slats with arms of iron (three colours), a slab of stone, half a trunk, one with a blanket, one with a pot of flowers
    boxes(i)  10: the stack (three fillings), bottles in straw, trays of fruit, jars, pumpkins, a pile under a waxed cloth, cases of somebody who travels, one long one
    cask(i)    7: upright, lying with a tap, full of rain, three kegs, with apples, with fish, two together
    cart(i)    7: empty, hay, turnips, logs, milk churns, kegs, pumpkins;  handcart(i) 5, each in another paint and with another load;  barrow(i) 7
    kiosk(i)   5: a booth for tea, one for cheese under straw, a round one for juice, a fishmonger's, a potter's table
    basket(i)  8, table(i) 4, well(i) 3

`i` is any number: whoever puts one somewhere gives it what belongs there, or a number of its own. All of them are of the slant of maps/slant.py."""
import math

import numpy as np
from PIL import Image

from maps import flora as F
from maps import goods as G
from maps.carts import COPPER, NAVY, cloth, jug, kettle, parasol, shafts, under, wheels
from maps.goods import APPLES, BARK, CANVAS, EGGS, FISH, GREENS, HAY, LOAVES, PLUMS, ROOTS, SHINGLE, STRAW, heap, little_roof, tone
from maps.houses import TEAL
from maps.kit import makers, trim
from maps.shops import AMBER, CREAM, EMERALD, GOLD, LEAFY, ROSY, RUBY, SKY, STEEL
from maps.slant import CRATE, GREY, IRON, LINE, SLANT, WOOD, Pad, hash_, log_end
from maps.slant import barrel as _barrel, crate as _crate

GOURDS = ('#8e3c1c', '#e07c2c', '#ffc266')
ICE = ['#6f9cc0', '#a4cbe2', '#cfe6f2', '#eef8fd', '#ffffff']
WHITE = ['#8a8494', '#b9b2bc', '#dcd4d6', '#f2ecea', '#ffffff']


# ---- to sit on

def slats(ramp=LEAFY, seed=0):
    """Painted: two slats for its back, three for its seat, its ends of iron."""
    p = Pad(42, 32)
    for x in (4, 34):
        p.box(x, 3, x + 3, 30, IRON[1])
        p.box(x, 3, x + 1, 30, IRON[3])
    for y in (1, 7):
        p.box(1, y, 40, y + 5, ramp[3])
        p.box(1, y, 40, y + 1, ramp[4])
        p.box(1, y + 4, 40, y + 5, ramp[1])
    p.seal()
    s = Pad(42, 32)
    for y in (13, 16, 19):
        s.box(2, y, 39, y + 3, ramp[3])
        s.box(2, y, 39, y + 1, ramp[4])
        s.box(2, y + 2, 39, y + 3, ramp[2])
    s.box(2, 22, 39, 24, ramp[1])
    p.over(s.seal().im, 0, 0, 3)
    for x in (1, 37):                                                                    # its arms come towards us and curl down
        a = Pad(42, 32)
        a.box(x, 10, x + 3, 21, IRON[3])
        a.box(x, 10, x + 1, 21, IRON[5])
        a.disc(x + 1, 21, 1.9, 1.9, IRON[2])
        a.dot(x + 0.5, 20.4, IRON[5])
        p.over(a.seal(LINE).im, 0, 0, 1)
    return trim(p.im)


def slab(seed=0):
    """Of stone: a slab on two blocks, moss where nobody sits."""
    p = Pad(44, 28)
    for x in (5, 29):
        for y in range(12, 25):
            for u in range(9):
                p.dot(x + u, y, GREY[1 if u == 8 else 3 if u == 0 else 2 - (y == 18)])
    p.seal()
    s = Pad(44, 20)
    for y in range(1, 11):
        for x in range(1, 42):
            n = hash_(x // 5, y // 3, seed)
            s.dot(x, y, GREY[5 if y == 1 or n > 0.86 else 3 if n < 0.12 else 4])
    for x in range(1, 42):
        for y in range(11, 16):
            s.dot(x, y, GREY[3 if y == 11 else 1 if y == 15 or x == 41 else 2])
    for i in range(16):
        x = 1 + int(hash_(i, 2, seed) * 9) if i % 3 else 33 + int(hash_(i, 5, seed) * 8)
        s.dot(x, 1 + int(hash_(i, 7, seed) * 4), LEAFY[3 if i % 2 else 2])
    p.over(s.seal().im, 0, 0, 3)
    return trim(p.im)


def half_log(seed=0):
    """Half a trunk, its cut side up, on two stumps."""
    p = Pad(48, 28)
    for x in (10, 35):
        p.round(x, 15, 4.4, 8, lambda t, u: tone(BARK, 3 if u < -0.2 else 2 if u < 0.5 else 1), 5)
    p.seal()
    t = Pad(48, 20)
    for y in range(1, 17):
        for x in range(1, 46):
            end = min(x - 1, 45 - x)
            if y < 10 and end >= (0, 2, 1, 0, 0, 0, 0, 0, 1, 1)[min(9, y)]:
                n = hash_(x // 7, y, seed)
                t.dot(x, y, WOOD[5 if y == 1 or n > 0.72 else 3 if y % 4 == 3 and n > 0.2 else 4])
            elif 10 <= y < 16 - (end < 3) - (end < 1):
                t.dot(x, y, tone(BARK, (3 if y == 10 else 2 if y < 14 else 1) + (hash_(x // 3, y // 2, seed + 1) > 0.7)))
    t.disc(43, 5.5, 1.4, 3.4, WOOD[3])
    p.over(t.seal().im, 0, 0, 3)
    return trim(p.im)


def blanket(seed=0):
    """A plank bench on which somebody left a checked blanket."""
    im = G.bench(seed)
    p = Pad(im.width, im.height + 1)
    p.im.alpha_composite(im)
    c, d = ((ROSY, CREAM), (SKY, CREAM), (EMERALD, AMBER))[seed % 3]
    b = Pad(im.width, im.height + 1)
    for x in range(22, 35):
        for y in range(4, 25 - (x % 4 == 0)):
            a, e = (x // 3) % 2, (y // 3) % 2
            b.dot(x, y, (c[3] if a and e else c[2] if a or e else d[3]) if y > 10 else (c[2] if a and e else c[1] if a or e else d[2]))
    p.over(b.seal(c[0]).im, 0, 0, 1)
    return trim(p.im)


def potted(seed=0):
    """And one with a pot of flowers at its side."""
    im, p = slats((SKY, RUBY, LEAFY)[seed % 3], seed), Pad(56, 34)
    p.im.alpha_composite(im, (0, 2))
    t = Pad(16, 24)
    t.round(7, 12, 5.6, 9, lambda q, u: ('#e09060', '#c06a42', '#8e4630')[0 if u < -0.3 else 1 if u < 0.5 else 2], 4)
    t.lid(7, 12, 6.2, '#e8a070')
    t.lid(7, 12.4, 4.8, '#3e2628')
    r = (ROSY, AMBER, WHITE)[seed % 3]
    for i, (x, y) in enumerate(((3, 8), (8, 5), (11, 9), (6, 10), (9, 11), (4, 4))):
        t.disc(x, y + 1, 2.4, 2.2, LEAFY[2])
        t.disc(x, y, 1.9, 1.8, r[3])
        t.dot(x, y, GOLD[3])
    p.over(t.seal().im, 41, 8, 2)
    return trim(p.im)


LONG, HIGH = 27, 8                                                                       # a bench seen from its end: how far its length runs back from us, and how far its back stands over its seat (px)


def from_its_end(ramp=LEAFY, iron=True):
    """A bench with a back, from its end; whoever sits there looks to the right. One sees the end of its frame: the post that bears its back, the arm, the leg."""
    p, y0 = Pad(26, 52), 12
    A, B = (IRON[3], IRON[5]) if iron else (WOOD[2], WOOD[4])

    def frame(y, legs):                                                       # the iron at one of its ends, the seat's height at y
        q = Pad(26, 52)
        q.box(6, y - 5, 18, y - 3, A)
        q.box(6, y - 5, 18, y - 4, B)
        q.box(17, y - 4, 19, y + legs, A)
        q.box(17, y - 4, 18, y + legs, B)
        if legs > 3:
            q.box(3, y - 2, 6, y + legs, A)
            q.box(3, y - 2, 4, y + legs, B)
        return q.seal()
    p.over(frame(y0, 2).im, 0, 0, 0)
    s = Pad(26, 52)                                                           # the seat: three slats that run away from us
    for k in range(3):
        x = 6 + k * 4
        s.box(x, y0, x + 4, y0 + LONG, ramp[3])
        s.box(x, y0, x + 1, y0 + LONG, ramp[4])
        s.box(x + 3, y0, x + 4, y0 + LONG, ramp[1])
    s.box(6, y0 + LONG, 18, y0 + LONG + 3, ramp[1])
    s.box(6, y0 + LONG, 18, y0 + LONG + 1, ramp[2])
    p.over(s.seal().im, 0, 0, 2)
    p.dim(7, y0, 10, y0 + LONG, 0.84)                                         # (its back throws a shade on it)
    p.over(frame(y0 + LONG, 9).im, 0, 0, 0)
    b = Pad(26, 52)                                                           # its back: we look down at the upper edge of it, and, near us, on the ends of its slats
    b.box(2, y0 - HIGH - 1, 6, y0 - HIGH + LONG, ramp[3])
    b.box(2, y0 - HIGH - 1, 3, y0 - HIGH + LONG, ramp[4])
    b.box(5, y0 - HIGH - 1, 6, y0 - HIGH + LONG, ramp[2])
    b.box(2, y0 - HIGH + LONG, 6, y0 + LONG - 1, ramp[1])
    b.box(2, y0 - HIGH + LONG, 6, y0 - HIGH + LONG + 1, ramp[2])
    p.over(b.seal().im, 0, 0, 0)
    return trim(p.im)


def from_behind(ramp=LEAFY, iron=True):
    """A bench from behind: the posts that bear its back stand before the slats; between these one sees a little of the seat."""
    p = Pad(44, 34)
    A, B, C = (IRON[3], IRON[5], IRON[1]) if iron else (WOOD[2], WOOD[4], WOOD[1])
    for x in (7, 34):                                                         # the far legs, in its shade
        p.box(x, 19, x + 3, 25, C)
    s = Pad(44, 34)                                                           # the seat behind it
    s.box(3, 7, 40, 17, ramp[2])
    s.box(3, 16, 40, 19, ramp[1])
    p.over(s.seal().im, 0, 0, 2)
    for y in (3, 10):
        b = Pad(44, 34)
        b.box(2, y, 41, y + 5, ramp[3])
        b.box(2, y, 41, y + 1, ramp[4])
        b.box(2, y + 4, 41, y + 5, ramp[2])
        p.over(b.seal().im, 0, 0, 1)
    q = Pad(44, 34)
    for x in (4, 36):
        q.box(x, 2, x + 3, 30, A)
        q.box(x, 2, x + 1, 30, B)
        q.disc(x + 1, 1.4, 1.6, 1.4, B)
    p.over(q.seal().im, 0, 0, 0)
    return trim(p.im)


def slab_end(seed=0):
    p = Pad(24, 46)
    for x in range(4, 18):
        for y in range(33, 42):
            p.dot(x, y, GREY[1 if x == 17 else 3 if x == 4 else 2 - (y == 37)])
    p.seal()
    s = Pad(24, 46)
    for y in range(4, 32):
        for x in range(2, 20):
            n = hash_(x // 4, y // 4, seed)
            s.dot(x, y, GREY[5 if x == 2 or y == 4 or n > 0.86 else 3 if n < 0.12 else 4])
    for x in range(2, 20):
        for y in range(32, 37):
            s.dot(x, y, GREY[3 if y == 32 else 1 if y == 36 or x == 19 else 2])
    for i in range(12):
        s.dot(3 + int(hash_(i, 2, seed) * 15), 5 + int(hash_(i, 7, seed) * 5), LEAFY[3 if i % 2 else 2])
    p.over(s.seal().im, 0, 0, 3)
    return trim(p.im)


def trunk_end(seed=0):
    """Half a trunk, its cut side up, its end towards us: the rings."""
    p = Pad(26, 50)
    p.round(11, 38, 4.4, 6, lambda t, u: tone(BARK, 3 if u < -0.2 else 2 if u < 0.5 else 1), 5)
    p.seal()
    t = Pad(26, 50)
    for y in range(4, 33):
        for x in range(3, 20):
            n = hash_(x, y // 7, seed)
            t.dot(x, y, WOOD[5 if x == 3 or n > 0.76 else 3 if x % 5 == 4 else 4])
    for y in range(0, 8):
        half = 8.5 * math.sqrt(max(0, 1 - (y / 8.0) ** 2))
        for x in range(math.ceil(11 - half), math.floor(11 + half) + 1):
            d = math.hypot((x - 11) / 8.5, y / 8.0)
            t.dot(x, 33 + y, tone(BARK, 2) if d > 0.84 else WOOD[5 if int(d * 7) % 2 else 4])
    p.over(t.seal().im, 0, 0, 2)
    return trim(p.im)


def turned(im):
    """The same thing seen from its other side."""
    out = im.transpose(Image.FLIP_LEFT_RIGHT)
    for k in ('flat', 'roofs'):
        if getattr(im, k, None) is not None:
            setattr(out, k, getattr(im, k)[:, ::-1])
    if getattr(im, 'what', None):
        out.what = im.what
    return out


def bench(i=0, face='down'):
    """Eight kinds, and each looks where there is something to see: `face` is where whoever sits there looks ("create different variant for the bench in how they are placed, right now they always face
    directly to the player view"). One without a back is the same from both sides."""
    i %= 8
    front = (lambda: G.bench(i), lambda: slats(LEAFY), lambda: slab(i), lambda: half_log(i), lambda: blanket(i // 6), lambda: slats(SKY), lambda: potted(i // 6), lambda: slats(RUBY))[i]
    if face == 'down' or i in (2, 3) and face == 'up':
        return front()
    wood = i in (0, 4)
    ramp = WOOD[1:] if wood else {1: LEAFY, 5: SKY, 6: SKY, 7: RUBY}.get(i)
    if face == 'up':
        return from_behind(ramp, not wood)
    im = slab_end(i) if i == 2 else trunk_end(i) if i == 3 else from_its_end(ramp, not wood)
    return turned(im) if face == 'left' else im


# ---- boxes

def open_box(wide, deep, high, inside, seed=0, ramp=CRATE, handle=True):
    """An open box: one looks into it (`inside(pad)` fills it, from its upper left corner), its front of boards."""
    up = 12
    p = Pad(wide + 2, up + deep + high + 2)
    p.box(1, up + 1, wide + 1, up + deep + 1, ramp[1])
    p.box(1, up + 1, wide + 1, up + 2, ramp[3])
    inside(p, 1, up + 1)
    f = Pad(wide + 2, up + deep + high + 2)
    y = up + deep
    f.boards(1, y + 1, wide + 1, y + high + 1, ramp, 3, 5, seed)
    f.box(1, y - 1, wide + 1, y + 1, ramp[5])
    for x in (1, wide - 1):
        f.box(x, y + 1, x + 2, y + high + 1, ramp[2 if x > 1 else 4])
    if handle:
        m = wide // 2
        f.box(m - 3, y + 4, m + 5, y + 6, ramp[0])
    p.seal()
    p.over(f.seal().im, 0, 0, 0)
    return p


def bottles(seed=0):
    """Bottles in straw: green, red, amber."""
    def inside(p, x, y):
        for i in range(60):
            a, b = x + 1 + hash_(i, 1, seed) * 28, y + 1 + hash_(i, 2, seed) * 7
            p.line(a, b, a + 2, b + (i % 3) - 1, HAY[2 + i % 3])
        for i in range(5):
            r, u = (EMERALD, RUBY, AMBER, EMERALD, SKY)[(i + seed) % 5], x + 3 + i * 6
            v = y + (i % 2) * 2
            p.box(u, v - 7, u + 2, v + 1, r[2])
            p.box(u, v - 7, u + 1, v + 1, r[3])
            p.box(u - 1, v - 9, u + 3, v - 6, '#c89a68')
            p.disc(u + 0.5, v + 3, 2.2, 3, r[2])
            p.dot(u, v + 1, r[4])
    return trim(open_box(31, 10, 11, inside, seed).im)


def jars(seed=0):
    """Jam: a little cloth on every lid."""
    def inside(p, x, y):
        for j in range(2):
            for i in range(3):
                u, v = x + 5 + i * 8 + j * 1, y + 0 + j * 5
                c = (RUBY, AMBER, ROOTS and ROSY, EMERALD)[(i + j * 2 + seed) % 4]
                p.disc(u, v + 1, 3.4, 4.2, c[1])
                p.disc(u - 0.4, v + 1, 2.6, 3.4, c[2])
                p.dot(u - 1.6, v + 1, c[4])
                p.disc(u, v - 3, 3.6, 2.2, CREAM[1])
                p.disc(u, v - 3.4, 3.0, 1.6, CREAM[3])
                p.dot(u - 1, v - 3.6, c[2])
                p.dot(u + 1, v - 3.2, c[2])
    return trim(open_box(27, 10, 10, inside, seed).im)


def pumpkins(seed=0):
    """Too big for their box."""
    def one(p, x, y, r):
        p.disc(x, y, r, r * 0.84, GOURDS[0])
        for k, q in ((-0.5, 0.5), (0.5, 0.5), (0, 0.62)):
            p.disc(x + k * r, y - 0.5, r * q, r * 0.74, GOURDS[1])
            p.line(x + k * r - 0.5, y - r * 0.55, x + k * r - 1, y + r * 0.1, GOURDS[2])
        p.box(x - 0.5, y - r - 1, x + 1.5, y - r * 0.5, LEAFY[2])

    def inside(p, x, y):
        one(p, x + 7, y + 1, 6.4)
        one(p, x + 20, y + 0, 7)
        one(p, x + 13, y + 5, 6)
    return trim(open_box(28, 10, 9, inside, seed, WOOD, False).im)


def tray(three, wide=28, deep=11, seed=0):
    """Flat, of thin slats with light between them."""
    p = Pad(wide + 2, deep + 9)
    p.box(1, 1, wide + 1, deep + 1, CRATE[1])
    heap(p, wide / 2 + 0.5, deep / 2 + 0.4, wide / 2 - 4, deep / 2 - 2.4, three, seed, 2.7, 4.4)
    for x in (1, wide - 1):
        p.box(x, 1, x + 2, deep + 1, CRATE[4])
    for y, k in ((deep, 5), (deep + 1, 4), (deep + 2, 2), (deep + 4, 4), (deep + 5, 3), (deep + 6, 1)):
        p.box(1, y, wide + 1, y + 1, CRATE[k])
    p.box(1, deep + 3, wide + 1, deep + 4, '#2a1a26')
    for x in (1, wide // 2, wide - 2):
        p.box(x, deep, x + 3, deep + 7, CRATE[3])
    return p.ink()


def trays(seed=0):
    """Two of them, one across the other."""
    kinds = (APPLES, PLUMS, GREENS, ('#a8742a', '#dcb43c', '#fff0a0'))
    low, top = tray(kinds[seed % 4], 30, 12, seed), tray(kinds[(seed + 1) % 4], 22, 12, seed + 2)
    p = Pad(36, 36)
    p.over(low, 1, 36 - low.height, 0)
    p.over(top, 3 + seed % 2 * 7, 1, 3)
    return trim(p.im)


def under_cloth(seed=0):
    """What has to stay dry: a pile under a waxed cloth, and a rope round it."""
    r = (['#3a4436', '#566a4a', '#748a5c', '#96a874', '#bcc896'], ['#4a3a34', '#6e5a4a', '#927c62', '#b49e7e', '#d6c4a0'], ['#2c3c54', '#43597a', '#5f7a9c', '#86a0bc', '#b4c8d8'])[seed % 3]
    wide, p = 42, Pad(46, 40)
    box = _crate(15, 11, 8, seed)
    top = [13 - 9 * math.exp(-((x - 13) / 8.5) ** 4) - 4.5 * math.exp(-((x - 31) / 9.5) ** 4) for x in range(wide)]
    for x in range(wide):
        low = 33 - 4 * ((x - wide / 2) / (wide / 2)) ** 2 + 1.5 * math.sin(x * 0.8 + seed)
        for y in range(int(top[x]), int(low)):
            deep = y - top[x]                                                            # first what lies on top, in the light, then what hangs down in folds
            fold = math.sin(x * 0.55 + seed) + 0.5 * math.sin(x * 1.3)
            k = 4 if deep < 2 else 3 if deep < 9 else 2 + (fold > 0.7) - (fold < -0.5) - (y > low - 3)
            p.dot(2 + x, 2 + y, r[max(0, min(4, k))])
    p.seal()
    for x0, y0, x1, y1 in ((15, 4, 15, 34), (33, 9, 33, 33)):
        p.line(x0, y0, x1, y1, '#e0c890', 1)
        p.line(x0 + 1, y0, x1 + 1, y1, '#8a6840', 1)
    for x in range(2, 43):
        y = top[min(wide - 1, x - 2)] + 13 + 1.4 * math.sin(x * 0.3)
        p.dot(x, y, '#e0c890')
        p.dot(x, y + 1, '#8a6840')
    q = Pad(50, 42)
    q.over(box, 33, 42 - box.height, 0)
    q.over(p.im, 0, 2, 2)
    return trim(q.im)


def case(wide, deep, high, r, seed=0):
    """A case of leather: two straps, a handle on its lid."""
    p = Pad(wide + 2, deep + high + 2)
    p.box(1, 1, wide + 1, deep + 1, r[3])
    p.box(1, 1, wide + 1, 2, r[4])
    p.box(1, deep + 1, wide + 1, deep + high + 1, r[2])
    p.box(1, deep + 1, wide + 1, deep + 2, r[1])
    p.box(1, deep + high, wide + 1, deep + high + 1, r[1])
    for x in (4, wide - 6):
        p.box(x, 1, x + 3, deep + high + 1, CREAM[1])
        p.box(x, 1, x + 1, deep + high + 1, CREAM[2])
        p.box(x - 1, deep + 3, x + 4, deep + 6, GOLD[3])
        p.box(x, deep + 4, x + 3, deep + 5, GOLD[0])
    for x in (1, wide - 1):
        for y in (1, deep + high - 1):
            p.box(x, y, x + 2, y + 2, GOLD[2])
    return p.ink()


def luggage(seed=0):
    """Somebody is going away, or has just come: two cases and a hat box."""
    brown, green = ['#3c2028', '#6a3a30', '#94543a', '#b8764c', '#dca878'], ['#1e3434', '#2c5250', '#427470', '#62988c', '#9cc8b4']
    a, b = (brown, green) if seed % 2 else (green, brown)
    p = Pad(48, 44)
    low, top = case(32, 11, 13, a, seed), case(25, 9, 9, b, seed + 1)
    p.over(low, 1, 44 - low.height, 0)
    p.over(top, 4, 44 - low.height - top.height + 10, 3)
    h = Pad(18, 24)
    h.round(8, 6, 6.6, 12, lambda t, u: ROSY[1] if int((u + 1) * 4.5) % 2 and t > 0.18 else CREAM[3 if u < 0.2 else 2])
    h.lid(8, 6, 7.2, ROSY[3])
    h.lid(8, 5.6, 5.8, ROSY[4])
    h.line(8, 3, 8, 8, ROSY[1])
    p.over(h.seal().im, 32, 20, 2)
    return trim(p.im)


def long_box(seed=0):
    """A long one, with ropes at both ends."""
    p = Pad(44, 30)
    p.over(_crate(36, 11, 9, seed, WOOD), 2, 5, 0)
    for x in (3, 36):
        for k in range(7):
            p.dot(x + k * 0.8 - (x < 9) * 2, 19 + 3 * math.sin(math.pi * k / 6), '#e0c890')
            p.dot(x + k * 0.8 - (x < 9) * 2, 20 + 3 * math.sin(math.pi * k / 6), '#8a6840')
    return trim(p.im)


def boxes(i=0):
    return (lambda: G.crates(0), lambda: trays(i // 10), lambda: under_cloth(i // 10), lambda: G.crates(1), lambda: bottles(i // 10), lambda: pumpkins(i), lambda: long_box(i), lambda: jars(i // 10), lambda: G.crates(2),
            lambda: luggage(i // 10))[i % 10]()


# ---- barrels

def end_on(p, cx, cy, r, deep, seed=0, tap=False):
    """It lies, its end looks at us: behind that its staves run back, with their hoops."""
    for d in range(deep, 0, -1):
        t = d / deep
        rr = r + 1.1 * math.sin(math.pi * t)
        for a in range(0, 181, 3):
            u = math.cos(math.radians(a))
            k = 4 if 100 < a < 150 else 3 if a > 60 else 2 if a > 24 else 1
            hoop = 0.14 < t < 0.30 or 0.70 < t < 0.86
            p.dot(cx + rr * u, cy - d - rr * math.sin(math.radians(a)) + 0.5, IRON[k] if hoop else WOOD[k - (int(a / 15) % 3 == 0)])
            p.dot(cx + rr * u, cy - d - rr * math.sin(math.radians(a)) + 1.5, IRON[k] if hoop else WOOD[k - (int(a / 15) % 3 == 0)])
    p.disc(cx, cy, r + 0.8, r + 0.8, LINE)
    p.disc(cx, cy, r, r, IRON[3])
    p.disc(cx + 0.4, cy + 0.5, r - 0.9, r - 0.9, IRON[2])
    p.disc(cx, cy, r - 1.7, r - 1.7, WOOD[1])
    for x in range(-int(r), int(r) + 1):
        for y in range(-int(r), int(r) + 1):
            if x * x + y * y < (r - 2.4) ** 2:
                p.dot(cx + x, cy + y, WOOD[2 if (x + 20 + seed) % 4 == 0 else 4 if x < 0 or y < -2 else 3])
    if tap:
        p.box(cx - 1, cy + r * 0.34, cx + 2, cy + r * 0.34 + 4, GOLD[1])
        p.box(cx - 2, cy + r * 0.34 - 1, cx + 3, cy + r * 0.34 + 1, GOLD[3])


def tapped(seed=0):
    """On its cradle, with a tap, and a jug under it."""
    p = Pad(36, 46)
    end_on(p, 15, 24, 11, 11, seed, True)
    p.seal()
    c = Pad(36, 46)
    for x in (2, 23):
        c.box(x, 30, x + 5, 43, WOOD[2])
        c.box(x, 30, x + 1, 43, WOOD[4])
    c.box(1, 35, 29, 39, WOOD[3])
    c.box(1, 35, 29, 36, WOOD[5])
    p.over(c.seal().im, 0, 0, 2)
    j = jug(SKY, 11)
    p.over(j, 24, 46 - j.height, 1)
    return trim(p.im)


def kegs(seed=0):
    """Three little ones, two below and one above."""
    p = Pad(38, 38)
    for cx, cy in ((9, 28), (26, 28), (17.5, 14)):
        q = Pad(38, 38)
        end_on(q, cx, cy, 7.4, 8, seed + int(cx))
        p.over(q.seal().im, 0, 0, 2)
    return trim(p.im)


def rain(seed=0):
    """Under the eaves: full to the brim, and a ladle on its edge."""
    im = _barrel(9, 19, seed)
    p = Pad(im.width + 6, im.height + 2)
    p.im.alpha_composite(im, (0, 2))
    cx, cy = im.width / 2 - 0.5, 9 * SLANT + 4
    p.lid(cx, cy, 8, WOOD[1])
    p.lid(cx, cy + 0.5, 7.2, '#2f6a8c')
    p.lid(cx - 1, cy + 1.2, 5, '#4f92b4')
    p.line(cx - 4, cy, cx, cy, '#cfe8f4')
    p.line(cx + 4, cy, cx + 11, cy - 4, WOOD[4], 2)
    return trim(p.im)


def two_barrels(seed=0):
    a, b = _barrel(8.5, 18, seed), _barrel(7, 14, seed + 1)
    p = Pad(40, 42)
    p.over(a, 0, 0, 0)
    p.over(b, 17, a.height - b.height + 4, 2)
    return trim(p.im)


def cask(i=0):
    return (lambda: _barrel(8.5, 18, i), lambda: rain(i), lambda: two_barrels(i), lambda: tapped(i), lambda: _barrel(8.5, 18, i, full=APPLES), lambda: kegs(i), lambda: _barrel(8.5, 18, i, full=FISH))[i % 7]()


# ---- on wheels

def churn(high=15):
    """A milk churn."""
    p = Pad(14, high + 9)
    p.round(6, 7, 4.6, high - 2, lambda t, u: STEEL[4 if -0.6 < u < -0.3 else 3 if u < 0.2 else 2 if u < 0.7 else 1] if t > 0.08 else STEEL[1], 5)
    p.lid(6, 7, 4.8, STEEL[3])
    p.round(6, 3, 2.6, 4, lambda t, u: STEEL[3 if u < 0.2 else 2])
    p.lid(6, 3, 3.4, STEEL[4])
    p.lid(6, 3.2, 1.6, STEEL[2])
    return p.ink()


def sack(seed=0):
    C = ['#6a4c40', '#94744e', '#b89664', '#d2b27e', '#e8d09e', '#fbf0d0']
    p = Pad(20, 22)
    for y in range(16):
        half = 7.5 * math.sqrt(max(0, 1 - ((y - 9) / 10) ** 2))
        for x in range(-int(half), int(half) + 1):
            p.dot(9 + x, 4 + y, tone(C, 4 if x < -1 and y < 9 else 3 if x < 4 and y < 12 else 2))
    p.disc(9, 3, 2.6, 2, C[4])
    p.box(7, 4, 12, 6, '#8a4034')
    return p.ink()


def load_of(i):
    """What lies or stands in a bed: [(picture, from its left, its foot)], the far ones first."""
    if i == 'churns':
        return [(churn(), 4 + k * 13, 13 + k % 2 * 4) for k in (0, 2, 1, 3)]
    if i == 'kegs':
        got = []
        for k in range(3):
            q = Pad(20, 28)
            end_on(q, 9, 18, 7.2, 7, k)
            got.append((q.seal().im, 1 + k * 18, 20))
        return got
    if i == 'logs':
        got = []
        for k, y in enumerate((8, 13, 18)):
            q = Pad(58, 12)
            for x in range(1, 55):
                for v in range(8):
                    q.dot(x, 1 + v, tone(BARK, (4 if v == 1 else 3 if v < 4 else 2 if v < 7 else 1) - (hash_(x // 4, v, k) > 0.78)))
            q.disc(53, 4.6, 2.2, 3.8, '#e4b46c')
            q.disc(53, 4.6, 1.1, 2.2, '#c08646')
            got.append((q.seal().im, k % 2, y))
        return got
    if i == 'gourds':
        got = []
        for k, (x, y, r) in enumerate(((6, 10, 7), (22, 9, 8), (38, 11, 7), (14, 17, 7), (31, 18, 8))):
            q = Pad(20, 22)
            q.disc(9, 11, r, r * 0.84, GOURDS[0])
            for u, w in ((-0.5, 0.5), (0.5, 0.5), (0, 0.62)):
                q.disc(9 + u * r, 10.6, r * w, r * 0.74, GOURDS[1])
                q.line(9 + u * r - 0.5, 11 - r * 0.6, 9 + u * r - 1, 11 + r * 0.1, GOURDS[2])
            q.box(9, 11 - r - 1, 11, 11 - r * 0.5, LEAFY[2])
            got.append((q.seal().im, x, y))
        return got
    if i == 'sacks':
        return [(sack(k), 1 + k * 14, 12 + k % 2 * 6) for k in (0, 2, 1, 3)]
    if i == 'pots':
        return [(jug(r, h), x, y) for r, h, x, y in ((SKY, 15, 3, 12), (CREAM, 12, 17, 11), (COPPER, 16, 30, 13), (RUBY, 11, 10, 19), (EMERALD, 12, 38, 19))]
    return []


def cart(i=0):
    """The farmer's cart of goods.py with one load or another."""
    i %= 7
    if i < 3:
        return G.cart(i, i)
    im = G.cart(i, 0)
    q = Pad(im.width, im.height + 14)
    q.im.alpha_composite(im, (0, 14))
    near = im.crop((0, 31, im.width, im.height))                                          # its near side stands before what it bears
    for one, x, y in load_of((None, None, None, 'logs', 'churns', 'kegs', 'gourds')[i]):
        one = trim(one)
        q.over(one, 5 + x, 30 + int(y * 0.8) - one.height + (3 if i != 3 else 0), 2)
    q.im.alpha_composite(near, (0, 45))
    return trim(q.im)


def barrow(i=0):
    i %= 7
    return G.barrow(i, (None, None, None, None, GOURDS, (HAY[1], HAY[3], HAY[5]), ('#a43c5e', '#f0929c', '#fff0c8'))[i])


def handcart(i=0):
    """Two wheels, a painted side, a bar to push it by."""
    i %= 5
    ramp = (TEAL, RUBY, AMBER, SKY, LEAFY)[i]
    ramp = ramp if len(ramp) == 5 else ramp[:5]
    wide, q = 48, Pad(86, 62)
    q.box(4, 20, 4 + wide, 24, WOOD[2])
    under(q, 4, 22, wide, 12, 12, ramp, i, GOLD[3])
    b = Pad(86, 62)
    for one, x, y in load_of(('pots', 'churns', 'sacks', 'gourds', 'pots')[i]):
        one = trim(one)
        if x + one.width < wide + 2:
            b.over(one, 5 + x, 21 + min(11, y * 0.6) - one.height + 3, 2)
    q.over(b.im, 0, 0, 2)
    side = Pad(86, 62)
    under(side, 4, 22, wide, 12, 12, ramp, i, GOLD[3])
    near = side.im.crop((0, 33, 86, 62))
    q.im.alpha_composite(near, (0, 33))
    shafts(q, 4 + wide, 34, 16)
    wheels(q, 48, 15, 42, r=9)
    return trim(q.im)


# ---- kiosks

def sign(p, x, y, kind):
    """A round board on the ridge: what there is to have."""
    b = Pad(26, 26)
    b.disc(12, 12, 10.5, 10.5, WOOD[1])
    b.disc(11.6, 11.6, 9.4, 9.4, CREAM[3])
    if kind == 'tea':
        b.disc(11, 13, 4.6, 3.8, RUBY[2])
        b.disc(10, 12, 3, 2, RUBY[3])
        b.line(15, 12, 18, 9, RUBY[2], 2)
        b.line(5, 11, 5, 15, RUBY[1], 2)
        b.box(9, 7, 14, 9, RUBY[1])
        b.dot(11, 5, '#a89aa8')
        b.dot(12, 4, '#a89aa8')
    elif kind == 'cheese':
        for yy in range(9):
            b.box(18 - 12 * (yy / 8) if yy < 4 else 5, 8 + yy, 19, 9 + yy, AMBER[3 if yy < 4 else 2])
        for a, c in ((9, 14), (14, 15), (16, 11)):
            b.disc(a, c, 1.3, 1.2, AMBER[1])
    elif kind == 'fish':
        b.disc(11, 12, 5.6, 3.2, SKY[2])
        b.disc(10.4, 11.4, 4.6, 2, SKY[3])
        for k in range(4):
            b.line(16 + k * 0.8, 12 - k, 16 + k * 0.8, 12 + k, SKY[1])
        b.dot(7.5, 11, LINE)
    p.over(b.seal().im, x - 12, y - 12, 2)


def lantern(p, x, y):
    """A small one that hangs under its eave."""
    q = Pad(10, 16)
    q.line(4, 0, 4, 3, IRON[1])
    q.box(1, 4, 8, 5, IRON[2])
    q.box(2, 5, 7, 12, '#7388b8')
    q.box(3, 5, 5, 12, '#9fb4dc')
    q.box(1, 12, 8, 13, IRON[1])
    p.over(q.seal().im, x, y, 0)


def booth(kind='tea', seed=0):
    """A booth of planks: a shelf at its back, a counter before it, a roof of its own, a sign on the ridge."""
    paint, roof = (TEAL, SHINGLE) if kind == 'tea' else (AMBER, HAY)
    q = Pad(76, 104)
    for y in range(40, 74):
        for x in range(8, 68):
            q.dot(x, y, '#4a3040' if y < 46 else '#5c3c44' if (x - 8) % 10 else '#442c38')
    for y in (56,):                                                                      # the shelf
        q.box(9, y, 67, y + 2, WOOD[4])
        q.box(9, y + 2, 67, y + 3, WOOD[1])
    if kind == 'tea':
        for k, (r, h) in enumerate(((RUBY, 9), (SKY, 11), (CREAM, 8), (EMERALD, 10), (COPPER, 9))):
            j = jug(r, h)
            q.over(j, 11 + k * 11, 56 - j.height + 1, 0)
    else:
        for k in range(4):                                                               # wheels of cheese, standing
            q.disc(16 + k * 13, 50, 5.4, 5.4, LINE)
            q.disc(16 + k * 13, 50, 4.6, 4.6, (AMBER, RUBY, AMBER, CREAM)[k][2])
            q.disc(15 + k * 13, 49, 3, 2.6, (AMBER, RUBY, AMBER, CREAM)[k][3])
    for x in (4, 67):
        q.box(x, 30, x + 5, 98, WOOD[3])
        q.box(x, 30, x + 1, 98, WOOD[5])
        q.box(x + 4, 30, x + 5, 98, WOOD[1])
    q.seal()
    t = Pad(76, 44)                                                                      # the counter: its top, its painted front
    t.boards(1, 3, 74, 13, WOOD, 4, 5, seed)
    for x in range(1, 74):
        k = (x - 1) % 9
        t.box(x, 13, x + 1, 34, paint[1 if k == 8 else 3 if k == 0 else 2])
    t.box(1, 13, 74, 15, paint[4 if len(paint) > 4 else 3])
    t.box(1, 31, 74, 34, WOOD[2])
    t.seal()
    q.over(t.im, 0, 66, 3)
    c = Pad(76, 30)
    if kind == 'tea':
        k = kettle(COPPER)
        c.over(k, 9, 24 - k.height, 0)
        for x in (36, 46, 56):                                                           # cups, and steam over them
            c.disc(x, 20, 3.4, 1.8, WHITE[2])
            c.disc(x, 18, 2.6, 2.4, WHITE[3])
            c.disc(x, 16.6, 2.2, 1, '#8a4a2a')
            c.line(x, 13, x + 1, 10, '#e8e0ec')
        c.seal()
    else:
        for x, r in ((14, 9), (36, 8), (57, 9)):
            c.round(x, 15, r, 6, lambda t_, u: AMBER[2 if u < 0.3 else 1])
            c.lid(x, 15, r, AMBER[3])
            c.lid(x - 1, 14.6, r - 2.4, AMBER[4])
        for yy in range(4):                                                              # a piece is cut out of one
            c.line(36, 15, 36 + 7 - yy, 18 + yy * 0.6, AMBER[1])
        c.seal()
    q.over(c.im, 0, 52, 2)
    if kind == 'tea':
        r_ = little_roof(74, 28, roof, seed)
        q.over(r_, 0, 12, 6, 0.6)
    else:                                                                                # straw, thick and soft, cut off below in an uneven line
        s = Pad(78, 46)
        for x in range(76):
            over = 1.6 * math.sin(x * 0.5) + 1.2 * math.sin(x * 1.7)
            for y in range(int(3 + 2 * ((x - 38) / 38) ** 4 * 3), int(33 + over)):
                n = hash_(x // 2, y // 5, seed)
                s.dot(1 + x, y, tone(HAY, (5 if y < 6 else 4 if y < 14 else 3 if y < 26 else 2) - (n > 0.75) + (n < 0.14) - (y > 30 + over)))
        for x in range(0, 76, 7):                                                        # the ridge is sewn down with a cord
            s.line(1 + x, 7, 4 + x, 11, HAY[1])
            s.line(4 + x, 11, 8 + x, 7, HAY[1])
        q.over(s.seal().im, -1, 10, 6, 0.6)
    sign(q, 38, 12, kind)
    lantern(q, 58, 40)
    return trim(q.im)


def juice(seed=0):
    """A round bar under a round cloth: a board all the way round the pole, glasses on it, a press, and a bowl of oranges."""
    roof = parasol(31, 15, AMBER)
    q, cx, cy = Pad(76, 104), 37, 70

    def panels(t, u):
        a = math.asin(max(-1, min(1, u))) / math.pi + 0.5
        k = int(a * 9.99)
        edge = int(a * 9.99) != int((a + 0.03) * 9.99)
        r = LEAFY if k % 2 else CREAM
        return WOOD[1] if edge or t > 0.9 else r[3 if a < 0.35 else 2 if a < 0.8 else 1]
    q.round(cx, cy, 21, 18, panels, 20)
    q.seal()
    b = Pad(76, 104)                                                          # the board stands out over it
    b.round(cx, cy, 26, 3, lambda t, u: WOOD[3 if u < -0.3 else 2 if u < 0.6 else 1])
    b.lid(cx, cy, 26, WOOD[4])
    b.lid(cx, cy - 0.6, 25, WOOD[5])
    b.lid(cx, cy, 24, WOOD[4])
    for k in range(7):                                                        # its planks
        x = cx - 21 + k * 7
        h = 24 * SLANT * math.sqrt(max(0, 1 - ((x - cx) / 24) ** 2))
        b.line(x, cy - h + 1, x, cy + h - 1, WOOD[3])
    q.over(b.seal().im, 0, 0, 4)
    m = Pad(76, 104)                                                          # the pole goes through its middle
    m.box(cx - 2, 26, cx + 2, cy + 1, WOOD[3])
    m.box(cx - 2, 26, cx - 1, cy + 1, WOOD[5])
    m.box(cx + 1, 26, cx + 2, cy + 1, WOOD[2])
    q.over(m.seal().im, 0, 0, 1)
    for k, (a, r, d) in enumerate(((200, EMERALD, 18), (338, RUBY, 18), (168, AMBER, 19), (10, ROSY, 19), (140, RUBY, 19), (44, AMBER, 19), (118, AMBER, 18))):                     # glasses, each with a straw
        x, y = cx + d * math.cos(math.radians(a)), cy + d * SLANT * math.sin(math.radians(a))
        g = Pad(76, 104)
        g.line(x + 1, y - 8, x + 2, y - 11, '#f4f9fc')
        g.box(x - 2, y - 7, x + 2, y, r[3])
        g.box(x - 2, y - 7, x - 1, y, r[4])
        g.box(x + 1, y - 7, x + 2, y, r[2])
        g.box(x - 2, y - 8, x + 2, y - 7, '#f4f9fc')
        q.over(g.seal().im, 0, 0, 1)
    bowl = Pad(76, 104)                                                       # the bowl
    bowl.round(cx + 2, cy + 6, 7, 4, lambda t, u: SKY[4 if u < -0.4 else 3 if u < 0.4 else 2], 4)
    bowl.seal()
    f = Pad(76, 104)
    heap(f, cx + 2, cy + 6, 6, 2.6, (AMBER[1], AMBER[2], AMBER[4]), seed, 2.6, 5)
    bowl.over(f.seal().im, 0, -2, 0)
    q.over(bowl.im, 0, 0, 2)
    q.over(roof, cx - roof.width // 2, 6, 0)
    return trim(q.im)


def fishmonger(seed=0):
    """Fish on ice, on a slanting board, under a blue cloth."""
    q = Pad(76, 88)
    for x in (4, 68):
        q.box(x, 24, x + 4, 84, WHITE[2])
        q.box(x, 24, x + 1, 84, WHITE[4])
        q.box(x + 3, 24, x + 4, 84, WHITE[0])
    q.seal()
    t = Pad(76, 50)
    for y in range(22):                                                                  # the ice
        for x in range(1, 71):
            n = hash_(x // 3, y // 2, seed)
            t.dot(x, 2 + y, ICE[4 if n > 0.75 else 1 if n < 0.12 else 3 if n > 0.4 else 2])
    for k, (x, y) in enumerate(((7, 6), (29, 5), (50, 7), (17, 13), (40, 14), (59, 15), (6, 19), (28, 20), (48, 21))):
        r = (FISH, ('#8a3c48', '#d8707c', '#ffc8c0'), FISH, ('#3c5a70', '#6a90a8', '#c8e0ec'))[(k + seed) % 4]
        t.disc(x + 5, y + 1, 6.4, 2.9, r[0])
        t.disc(x + 4.6, y + 0.6, 5.4, 1.9, r[1])
        t.line(x + 1, y - 0.4, x + 7, y - 0.6, r[2])
        for d in range(4):
            t.line(x + 11 + d * 0.8, y + 1 - d, x + 11 + d * 0.8, y + 1 + d, r[0])
        t.dot(x + 1, y + 0.4, LINE)
    t.box(1, 24, 71, 26, WHITE[4])
    for x in range(1, 71):
        t.box(x, 26, x + 1, 44, NAVY[3 if (x - 1) % 10 == 0 else 2 if (x - 1) % 10 < 9 else 1])
    t.box(1, 42, 71, 44, NAVY[0])
    t.seal()
    q.over(t.im, 2, 42, 2)
    q.over(cloth(74, 24, SKY), 0, 8, 6, 0.62)
    sign(q, 37, 12, 'fish')
    return trim(q.im)


def potter(seed=0):
    """A long table on trestles with a cloth on it, and pots of every kind."""
    q = Pad(76, 58)
    for x in (8, 56):
        q.line(x, 30, x + 10, 54, WOOD[2], 3)
        q.line(x + 10, 30, x, 54, WOOD[3], 3)
    q.seal()
    t = Pad(76, 46)
    c = ['#5c3a50', '#865a6c', '#b08490', '#d8b4b4', '#f2dcd4']
    for y in range(13, 26):
        for x in range(1, 72):
            t.dot(x, y, c[4 if y == 13 else 3 if (x + y) % 9 else 2])
    for x in range(1, 72):
        fold = math.sin(x * 0.45)
        t.box(x, 26, x + 1, 38 - (x % 12 in (0, 11)), c[2 if fold > 0 else 1])
    t.box(1, 35, 72, 36, c[4])
    t.seal()
    q.over(t.im, 1, 8, 3)
    p = Pad(76, 46)
    for r, h, x, y in ((SKY, 17, 3, 21), (CREAM, 13, 18, 19), (COPPER, 18, 31, 21), (EMERALD, 14, 46, 20), (RUBY, 17, 58, 21), (COPPER, 10, 12, 27), (SKY, 9, 27, 28), (AMBER, 11, 42, 28), (CREAM, 9, 55, 28)):
        j = jug(r, h)
        p.over(j, x, y - j.height + 4, 1)
    q.over(p.im, 1, 0, 2)
    return trim(q.im)


def kiosk(i=0):
    return (lambda: booth('tea', i), lambda: fishmonger(i), lambda: juice(i), lambda: potter(i), lambda: booth('cheese', i))[i % 5]()


# ---- baskets, tables, wells

def pannier(seed=0):
    """A tall one that one carries on one's back: leeks and carrots look out of it."""
    p = Pad(26, 42)
    for k in range(6):
        x = 6 + k * 2.4
        p.line(x, 18, x + (k - 2.5) * 1.1, 5 + k % 3 * 2, LEAFY[2 if k % 2 else 3], 2)
        p.dot(x + (k - 2.5) * 1.1, 4 + k % 3 * 2, LEAFY[4])

    def weave(t, u):
        over = (int(t * 8.99) + int((math.asin(u) / math.pi + 0.5) * 7.99)) % 2
        return STRAW[max(0, (4 if u < -0.3 else 3 if u < 0.3 else 2) - (0 if over else 1))]
    p.round(12, 17, 8.4, 19, weave, 6.4)
    for k in range(30):
        a = math.pi * k / 29
        p.dot(12 - 8.8 * math.cos(a), 17 + 4.2 * math.sin(a), STRAW[4])
        p.dot(12 - 8.8 * math.cos(a), 18 + 4.2 * math.sin(a), STRAW[2])
    return p.ink()


def flat_basket(seed=0):
    """A flat one with a handle: berries."""
    three = (('#7a1c34', '#c83c50', '#ff9c94'), PLUMS, ('#2c3c74', '#4c6cb0', '#a8c4f4'))[seed % 3]
    p = Pad(36, 32)
    for k in range(40):                                                                  # the handle stands over it
        a = math.pi * k / 39
        for d in (0, 1):
            p.dot(17 - 12 * math.cos(a), 17 - (14 - d) * math.sin(a), STRAW[3 - d * 2 + (k < 20)])
    p.seal()
    q = Pad(36, 32)
    q.round(17, 16, 14, 7, lambda t, u: STRAW[(3 if u < 0 else 2) - ((int(t * 4) + int((u + 1) * 6)) % 2)], 11.6)
    q.lid(17, 16, 14.4, STRAW[4])
    q.lid(17, 16.4, 12.6, '#3f2620')
    heap(q, 17, 15.6, 9.6, 3.8, three, seed, 2.1, 3.2)
    p.over(q.seal().im, 0, 0, 0)
    return trim(p.im)


def basket(i=0):
    return (lambda: G.basket(1), lambda: pannier(i), lambda: flat_basket(i // 8), lambda: G.basket(3), lambda: G.basket(0), lambda: flat_basket(1 + i // 8), lambda: G.basket(2), lambda: G.basket(4))[i % 8]()


def laid(seed=0):
    """A square table with a checked cloth, a jug and two cups."""
    c = (ROSY, SKY, LEAFY)[seed % 3]
    p = Pad(36, 34)
    for x in (4, 27):
        p.box(x, 16, x + 3, 31, WOOD[2])
        p.box(x, 16, x + 1, 31, WOOD[4])
    p.seal()
    t = Pad(36, 30)
    for y in range(8, 20):
        for x in range(1, 33):
            a, b = (x // 4) % 2, ((y + 1) // 3) % 2
            t.dot(x, y, c[3] if a and b else CREAM[4] if not a and not b else c[4])
    for x in range(1, 33):
        for y in range(20, 26 - (x % 8 in (0, 7))):
            t.dot(x, y, c[2] if (x // 4) % 2 else CREAM[2])
    t.seal()
    p.over(t.im, 0, 0, 2)
    u = Pad(36, 30)
    j = jug(CREAM if seed % 2 else COPPER, 11)
    u.over(j, 11, 16 - j.height, 0)
    for x in (6, 26):
        u.disc(x, 15, 2.2, 2.4, WHITE[2])
        u.disc(x, 13.6, 2, 1, '#7a4428')
    p.over(u.seal().im, 0, 0, 1)
    return trim(p.im)


def cask_table(seed=0):
    """A barrel, a mug on it, and a stool on either side."""
    p = Pad(44, 34)
    for x in (6, 36):
        for k in (-3, 2):
            p.box(x + k, 20, x + k + 2, 29, WOOD[2])
        p.round(x, 19, 5.6, 2, lambda t, u: WOOD[2])
        p.lid(x, 19, 5.8, WOOD[5])
        p.lid(x, 19.4, 4.6, WOOD[4])
    p.seal()
    b = _barrel(8, 13, seed)
    p.over(b, 21 - b.width // 2, 32 - b.height + 1, 2)
    m = Pad(44, 34)
    m.box(22, 6, 26, 12, '#c08a3c')
    m.box(22, 6, 23, 12, '#e8b85c')
    m.box(22, 5, 26, 7, '#fff6e4')
    m.box(26, 8, 28, 9, '#c08a3c')
    p.over(m.seal().im, 0, 0, 1)
    return trim(p.im)


def long_table(seed=0):
    """For eight, with a bench on both sides: what an inn has before its door."""
    p = Pad(74, 44)
    for y, k in ((3, 0), (34, 1)):                                                       # the far bench, and the near one
        b = Pad(74, 44)
        for x in (8, 58):
            b.box(x, y + 4, x + 3, y + 9, WOOD[2])
        b.box(4, y, 68, y + 3, WOOD[4])
        b.box(4, y, 68, y + 1, WOOD[5])
        b.box(4, y + 3, 68, y + 5, WOOD[2])
        if not k:
            p.over(b.seal().im, 0, 0, 0)
        else:
            near = b.seal().im
    t = Pad(74, 44)
    for x in (8, 60):
        t.box(x, 20, x + 4, 33, WOOD[2])
        t.box(x, 20, x + 1, 33, WOOD[4])
    t.seal()
    s = Pad(74, 30)
    s.boards(1, 1, 71, 13, WOOD, 4, 4, seed)
    s.box(1, 13, 71, 16, WOOD[2])
    s.box(1, 13, 71, 14, WOOD[3])
    t.over(s.seal().im, 0, 9, 3)
    p.over(t.im, 0, 0, 2)
    u = Pad(74, 34)
    for x, y in ((8, 15), (20, 18), (50, 14), (62, 18)):
        u.box(x, y - 5, x + 4, y + 1, '#c08a3c')
        u.box(x, y - 5, x + 1, y + 1, '#e8b85c')
        u.box(x, y - 6, x + 4, y - 4, '#fff6e4')
    u.disc(35, 16, 7, 3.4, WHITE[2])
    u.disc(35, 15.4, 6.2, 2.8, WHITE[4])
    u.disc(35, 13.4, 4.8, 2.8, '#8a5028')
    u.disc(34.6, 12.8, 4, 2, '#dc9c50')
    p.over(u.seal().im, 0, 0, 1)
    p.over(near, 0, 0, 1)
    return trim(p.im)


def table(i=0):
    return (lambda: G.table(i), lambda: laid(i), lambda: cask_table(i), lambda: laid(i + 1))[i % 4]()


def open_well(seed=0):
    """A ring of stone, two forked posts and a pole across, a bucket on its rim. It has no roof."""
    p = Pad(58, 72)
    cx, cy = 28, 38
    for s in (-1, 1):
        x = cx + s * 20 - 2
        p.box(x, 10, x + 4, cy + 4, BARK[2])
        p.box(x, 10, x + 1, cy + 4, BARK[4] if len(BARK) > 4 else BARK[3])
        p.line(x + 1, 13, x - 3, 7, BARK[2], 2)
        p.line(x + 1, 13, x + 5, 7, BARK[2], 2)
    p.box(4, 9, 54, 13, WOOD[3])
    p.box(4, 9, 54, 10, WOOD[5])
    for x in range(-4, 5, 2):
        p.box(cx + x, 8, cx + x + 1, 14, '#e8dcb8')
    p.box(cx, 14, cx + 1, 34, '#e8dcb8')
    p.seal()
    r = Pad(58, 72)
    r.round(cx, cy, 21, 20, G._courses(['#3a2c34', '#5c4844', '#7e6658', '#a08670', '#c2aa8c', '#e2d0ae'], 3, 6, seed + 3), 23)
    r.lid(cx, cy, 21.5, '#e2d0ae')
    for i in range(13):
        a = i * math.tau / 13 + 0.4
        r.line(cx + math.cos(a) * 16, cy + math.sin(a) * 16 * SLANT, cx + math.cos(a) * 21, cy + math.sin(a) * 21 * SLANT, '#a08670')
    r.lid(cx, cy, 15.5, '#5c4844')
    r.lid(cx, cy + 1.4, 13.6, '#1c3550')
    r.lid(cx, cy + 3, 10, '#28506e')
    r.line(cx - 5, cy + 4, cx + 1, cy + 4, '#5f9cbc')
    r.seal()
    rope = Pad(58, 72)
    rope.box(cx, 14, cx + 1, cy + 4, '#e8dcb8')
    p.over(r.im, 0, 0, 0)
    p.over(rope.im, 0, 0, 0)
    b = Pad(14, 16)
    b.round(6, 3, 5, 7, lambda t, u: IRON[3] if 0.3 < t < 0.5 else WOOD[4 if u < -0.2 else 3 if u < 0.5 else 2], 4)
    b.lid(6, 3, 5.2, WOOD[5])
    b.lid(6, 3.3, 3.8, '#3f7a9a')
    p.over(b.ink(), 38, 32, 2)
    return trim(p.im)


def pump(seed=0):
    """A pump of iron over a trough of stone."""
    p = Pad(62, 60)
    for y in range(6, 42):                                                               # its shaft
        for x in range(8):
            p.dot(12 + x, y, IRON[1 if x == 7 else 4 if x == 1 else 3 if x < 4 else 2])
    p.box(10, 4, 22, 7, IRON[3])
    p.box(10, 4, 22, 5, IRON[5])
    p.disc(16, 3, 2.6, 2.4, GOLD[3])
    p.line(19, 14, 29, 14, IRON[3], 3)                                                   # its spout
    p.line(28, 14, 30, 19, IRON[2], 3)
    p.line(13, 11, 4, 8, IRON[2], 2)                                                     # its handle
    p.line(4, 8, 2, 25, IRON[3], 2)
    p.disc(2.6, 26, 2, 2, GOLD[2])
    p.seal()
    t = Pad(62, 60)
    for y in range(30, 42):
        for x in range(8, 58):
            edge = x < 11 or x > 54 or y < 32 or y > 39
            t.dot(x, y, GREY[5 if y == 30 else 4] if edge else ('#3f7a9a' if y < 35 else '#5f9cbc') if (x + y) % 11 else '#cfe8f4')
    for y in range(42, 56):
        for x in range(8, 58):
            j = (y - 42) // 7
            t.dot(x, y, GREY[1 if (y - 42) % 7 == 6 or (x + j * 8) % 16 == 0 else 3 if (y - 42) % 7 == 0 else 2])
    t.seal()
    p.over(t.im, 0, 0, 0)
    d = Pad(62, 60)
    for y in range(20, 34, 1):
        if y % 4 != 3:
            d.dot(30, y, '#cfe8f4')
    p.im.alpha_composite(d.im)
    return trim(p.im)


def well(i=0):
    return (lambda: G.well(i), lambda: open_well(i), lambda: pump(i))[i % 3]()


def signpost(i=0):
    """Where roads part: a post a little higher than a man, its boards cut to points, one for each way; what is carved into them nobody reads from here."""
    p = Pad(46, 50)
    R, x = WOOD, 21
    p.box(x, 4, x + 4, 47, R[3])
    p.box(x, 4, x + 1, 47, R[4])
    p.box(x + 3, 4, x + 4, 47, R[2])
    p.box(x, 3, x + 4, 5, R[5])
    for y in (30, 38):
        p.dot(x + 1 + y % 3, y, R[2])
    p.seal()
    ways = (((1, 9, 20), (-1, 20, 17)), ((-1, 9, 19), (1, 20, 20)), ((1, 9, 17), (-1, 18, 20), (1, 27, 15)), ((-1, 10, 20), (-1, 21, 16)))[i % 4]
    for k, (side, y, long) in enumerate(ways):
        b = Pad(30, 12)
        for j in range(7):
            tip = 4 - abs(j - 3)                                                       # (a point, as of an arrow)
            n = long + tip
            for u in range(n):
                t = 5 if j == 0 else 2 if j == 6 else 4 if (u * 7 + j * 3 + i + k) % 11 else 3
                b.dot((2 + u) if side > 0 else (27 - u), 2 + j, R[t])
        for u in range(5, long - 3):                                                   # letters, or what stands for them
            if (u * 5 + k * 3 + i) % 4:
                b.dot((2 + u) if side > 0 else (27 - u), 5, R[1])
            if (u * 3 + k) % 5 == 0:
                b.dot((2 + u) if side > 0 else (27 - u), 4, R[1])
        b.dot(4 if side > 0 else 25, 5, '#dce4ee')                                      # the nail
        b.seal()
        p.over(b.im, x - 4 if side > 0 else x + 8 - 30, y - 3, 1)
    for u, n in ((x - 3, 3), (x - 1, 5), (x + 4, 4), (x + 6, 3)):                          # grass at its foot
        for d in range(n):
            p.dot(u + (d > 2), 47 - d, F.LEAF[2 if d < 1 else 4 if d > n - 2 else 3])
    return p.cut()


makers(globals(), signpost='sign', from_its_end='bench', from_behind='bench', slab_end='bench', trunk_end='bench', slats='bench', slab='bench', half_log='bench', blanket='bench', potted='bench', boxes='crates', bottles='crates', jars='crates', pumpkins='crates', trays='crates', under_cloth='crates', luggage='crates',
       long_box='crates', tapped='barrel', kegs='barrel', rain='barrel', two_barrels='barrel', cask='barrel', handcart='cart', barrow='cart', booth='stall', juice='stall', fishmonger='stall', potter='stall',
       kiosk='stall', pannier='basket', flat_basket='basket', laid='table', cask_table='table', long_table='table', open_well='well', pump='well')
