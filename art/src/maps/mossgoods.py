"""What stands about among the beastkin: the stalls of their market, carved posts, lanterns, blankets on a rail, rune stones, the ring round the council fire, peat drying in stacks; and the Fallen Giant, an oak as old as the
hills. All of it from the same 25 degrees (maps/slant.py), and of what their houses are made of (maps/lodges.py)."""
import functools
import math

import numpy as np
from PIL import Image

from maps import houses as Q
from maps import mosskit as K
from maps import pieces as P
from maps.houses import GROUND, MID, S, _hash
from maps.kit import makers, named, rgb
from maps.lodges import CARVED, CEDAR, GREEN, LOG, MOSS, PAINT, REED, SHAKES, STONE, WOODEN, Lodge, _soft, head
from maps.slant import LINE, Pad, log_end

BERRY = {'blue': ('#2a2c58', '#4c5a9c', '#a4b4e4'), 'red': ('#6a1a2a', '#c23a3e', '#f89a88'), 'black': ('#241a30', '#4a3658', '#9a84b0'), 'gold': ('#8a5418', '#e0a036', '#fbe08c'), 'green': ('#2c4a30', '#6a9444', '#c0d880')}


# ---- what lies on their counters

def pile(three, wide=16, high=11, seed=0, basket=True):
    """A basket heaped with something round."""
    p = Pad(wide + 2, high + 6)
    r = 2.5
    for j in range(3):
        n = int((wide - 2 - j * 4) / 4)
        for i in range(n):
            x, y = wide / 2 + 0.5 + (i - (n - 1) / 2) * 4.0 + (_hash(i, j, seed) - 0.5), high - 3 - j * 2.7
            p.disc(x, y, r, r - 0.1, three[0])
            p.disc(x - 0.3, y - 0.4, r - 0.9, r - 1.0, three[1])
            p.dot(x - 0.8, y - 1, three[2])
    if basket:
        p.box(1, high - 3, wide + 1, high + 4, CARVED[2])
        for y in range(high - 3, high + 4):
            for x in range(1, wide + 1):
                p.dot(x, y, CARVED[(3 if (x + y * 2) % 4 < 2 else 2) + (y == high - 3)])
        p.box(1, high + 3, wide + 1, high + 4, CARVED[1])
    return p.ink()


def roots(kind=0):
    """A bunch with its leaves on: carrots, radishes, or leeks."""
    p = Pad(17, 17)
    c = [('#9c3a18', '#ee8432', '#ffc080'), ('#8a2040', '#e0607c', '#fbc4cc'), ('#a8a888', '#eef0d8', '#ffffff')][kind % 3]
    for i, x in enumerate((3, 7, 11)):
        for j in range(9):
            half = (2.2, 2.2, 2, 1.8, 1.5, 1.2, 1, .7, .4)[j] if kind != 1 else (1.8, 2.6, 2.8, 2.8, 2.4, 1.6, .9, .5, .3)[j]
            for q in range(-3, 4):
                if abs(q) <= half:
                    p.dot(x + q + 0.5, 7 + j, c[0] if q > half - 1 else c[2] if q < -half + 1 and j < 5 else c[1])
        for q, n in ((-2, 5), (0, 7), (2, 5)):
            p.line(x + 0.5, 7, x + q, 7 - n, GREEN[3 if q else 4])
    return p.ink()


def rolls(seed=0):
    """Felt in rolls, their ends to us."""
    p, k = Pad(30, 21), ['rust', 'teal', 'ochre', 'slate', 'cream']
    for x, y, i in ((7, 15, 0), (19, 15, 1), (13, 7, 2)):
        c = PAINT[k[(i + seed) % 5]]
        p.disc(x + 0.5, y, 5.6, 5.0, c[1])
        p.disc(x + 0.3, y - 0.3, 4.6, 4.1, c[3])
        for t in range(40):
            a, r = t * 0.42, 4.2 * (1 - t / 44)
            p.dot(x + 0.5 + math.cos(a) * r, y + math.sin(a) * r * 0.9, c[1] if t % 3 else c[4])
    return p.ink()


def yarn(c='rust'):
    p, k = Pad(13, 12), PAINT[c]
    p.disc(6, 6, 5, 4.6, k[1])
    p.disc(5.7, 5.6, 4.2, 3.8, k[2])
    for a, b, t in ((2, 4, 3), (3, 7, 3), (6, 2, 4), (8, 6, 3), (5, 5, 4)):
        p.line(a, b, a + 2.4, b + 2, k[t])
    return p.ink()


def caps(kind=0):
    """Mushrooms from the wood, in a flat box."""
    p = Pad(24, 15)
    c = [('#7a2026', '#d0483a', '#fff0e0'), ('#6a3a1e', '#c48a44', '#f0cc88'), ('#a8702a', '#f0b040', '#fff0a8')][kind % 3]
    for x, y in ((5, 6), (12, 4), (19, 6), (8, 9), (16, 9)):
        p.box(x - 1, y, x + 1, y + 4, '#f2e6cc')
        p.disc(x - 0.3, y, 3.4, 2.4, c[0])
        p.disc(x - 0.6, y - 0.5, 2.7, 1.7, c[1])
        p.dot(x - 1.4, y - 1, c[2])
        p.dot(x + 0.6, y - 0.4, c[2])
    p.box(0, 10, 24, 15, CARVED[2])
    p.box(0, 10, 24, 11, CARVED[4])
    p.box(0, 14, 24, 15, CARVED[1])
    return p.ink()


def fish():
    """A smoked one, hung up by its tail."""
    p = Pad(9, 18)
    for j, half in enumerate((2.4, 1.6, 0.8, 1, 1.6, 2.2, 2.7, 3, 3, 3, 2.8, 2.4, 1.9, 1.2)):
        for q in range(-4, 5):
            if abs(q) <= half:
                p.dot(4 + q, 2 + j, '#8a5428' if q > half - 1 else '#f0c070' if q < -half + 1.4 else '#cc8a3c')
    p.dot(3, 13, '#2a1c26')
    p.line(4, 0, 4, 2, '#d8c8a0')
    return p.ink()


def _jar(i=0):
    p = Pad(13, 14)
    p.box(1, 4, 11, 12, K.HONEY[2])
    p.box(1, 4, 4, 12, K.HONEY[4])
    p.box(9, 4, 11, 12, K.HONEY[1])
    p.box(2, 7, 10, 10, '#f8ecd2')
    c = PAINT[('rust', 'teal', 'ochre')[i % 3]]
    p.box(1, 2, 11, 4, c[2])
    p.box(1, 2, 11, 3, c[4])
    return p.ink()


STALLS = {'berries': (MOSS, 'boards'), 'wool': (None, 'teal boards'), 'roots': (REED, 'rust boards'), 'smoke': (CEDAR, 'boards'), 'caps': (SHAKES, 'ochre boards')}


@functools.lru_cache(None)
def stall(kind='berries', s=0):
    """A counter of boards under a small roof on four posts; behind it a wall, on it what there is."""
    roof, front = STALLS[kind]
    h = Lodge(s)
    h.at(28).wall(-38, 38, 0, 50, 'boards', plinth=False, ends=False)
    h._dim(h.part == h.now, 0.42)
    back = h.now
    if kind == 'smoke':                                                                  # a beam, and fish on it
        for x in range(-28, 29, 11):
            h.carve(fish(), x - 5, 15, 24)
    h.at(0).solid(-40, 40, 0, 15, 0, 17, CARVED[2], CARVED[3], CARVED[5])
    z = h.V
    face = (abs(h.U) < 40) & (z > 0) & (z < 15)
    h._put(face, h._tex(front, -40 + MID, GROUND), -0.2, 'w')
    for lo, hi, c in ((13, 15, CARVED[1]), (0, 2, CARVED[1]), (2, 3, CARVED[4])):
        h._put(face & (z > lo) & (z < hi), c, -0.3)
    goods = {'berries': [pile(BERRY['blue'], 16), pile(BERRY['red'], 16, seed=1), pile(BERRY['gold'], 16, seed=2), pile(BERRY['black'], 16, seed=3)],
             'wool': [rolls(0), rolls(2), yarn('rust')], 'roots': [roots(0), roots(1), roots(2), roots(0)], 'smoke': [pile(BERRY['gold'], 16, 9), _jar(1), _jar(2)], 'caps': [caps(0), caps(1), caps(2)]}[kind]
    full = sum(g.width for g in goods) + 2 * (len(goods) - 1)
    x = -full / 2
    for g in goods:
        h.carve(g, x, 17, 5)
        x += g.width + 2
    for x in (-38, 38):
        for y in (26, -8):
            h.solid(x - 2, x + 2, y, y + 4, 0, 54, CARVED[3], CARVED[4])
            zz = h.V - S * y
            h._put((h.U > x - 2) & (h.U < x - 1) & (zz > 0) & (zz < 54), CARVED[5], y - 0.1)
    h.at(-9)
    if roof is None:                                                                     # felt in stripes instead of a roof
        one, two = PAINT['rust'], K.FELT
        for i in range(10):
            c = one if i % 2 else two
            a, b = -45 + 9 * i, -36 + 9 * i
            h.solid(a, b, -10, 30, 54, 59, c[2], c[3], c[4])
            h._put((h.U > a + 1) & (h.U < b - 1) & (h.V + S * 10 > 49) & (h.V + S * 10 <= 54), c[1], -10)
        y = (h.V - 59) / S
        h.tiled |= (abs(h.U) < 45) & (y >= -10) & (y <= 30)                                 # (snow lies on it as on any roof)
    else:
        h.long_roof(-42, 42, 54, 42, 14, roof, over=4)
    im = h.done()['im']
    return named('stall', im)


# ---- the bees

@functools.lru_cache(None)
def _skep(seed=0):
    """A hive of straw, as round as it is: ropes of straw one on the other, each a bow that hangs lower in front, its door at the foot."""
    d = Pad(26, 34)
    for y in range(30):
        r = 10.4 * math.sqrt(max(0, 1 - ((15 - y) / 15.0) ** 2)) if y < 15 else 10.4
        for x in range(-11, 12):
            if abs(x) < r:
                bow = 4.8 * (math.sqrt(max(0, 1 - (x / 11) ** 2)) - 1)
                if y <= 27 + bow:
                    v = (y - bow + seed * 2) % 5
                    d.dot(12 + x, 1 + y, K.HAY[max(0, min(5, (4 if x < 0 and y < 15 else 3 if x < 5 else 2) + (y < 7) - (v < 1) * 2))])
    d.disc(12, 23, 2.8, 2.6, LINE)
    return d.ink(STRAW_LINE)


STRAW_LINE = '#7a4e24'                                                                      # round the hives: the dark of their own straw, no black


def skeps(seed=0):
    """Three hives on a bench, and over them a roof against the rain: one looks on the roof from above, and on the boards that the hives stand on ("The beehive on the left is flat", the user, 2027-01-02, of the one
    that was drawn from in front; the three on their stools beside it were "ok")."""
    h = Lodge(seed + 40)
    h.at(29).wall(-43, 43, 12, 42, 'boards', plinth=False, ends=False)                      # boards behind them, in the shade
    h._dim(h.part == h.now, 0.50)
    for x in (-43, 43):                                                                     # four posts carry it all
        for y in (28, 1):
            h.solid(x - 2, x + 2, y, y + 4, 0, 57, CARVED[3], CARVED[4])
            z = h.V - S * y
            h._put((h.U > x - 2) & (h.U < x - 1) & (z > 0) & (z < 57), CARVED[5], y - 0.1)
    h.at(0).solid(-45, 45, 0, 27, 9, 14, CARVED[2], CARVED[4], CARVED[5])                   # the bench: its boards seen from above
    y = (h.V - 14) / S
    on = (abs(h.U) < 45) & (y >= 0) & (y <= 27)
    h._put(on & (abs(y - 6.5) < 1.1), CARVED[2], y - 0.05)                                    # (the joint between two of them)
    h._put(on & (abs(y - 1) < 1.1), CARVED[5], y - 0.05)
    h._put((abs(h.U) < 45) & (h.V > 9) & (h.V < 10.2), CARVED[1], -0.1)
    for i, x in enumerate((-28, 0, 28)):
        im = _skep((seed + i) % 3)
        h._put(on & (((h.U - x) / 13) ** 2 + ((y - 13) / 11) ** 2 < 1), CARVED[2], y - 0.1)  # its shade on the boards
        h.carve(im, x - im.width // 2, 12, 12, edge=False)
    for x, n in ((-15, 6), (12, 9), (36, 5)):                                               # honey runs over the edge
        run = (h.U > x) & (h.U < x + 3) & (h.V > 14 - n) & (h.V < 17)
        h._put(run, K.HONEY[3], -0.3)
        h._put(run & (h.U < x + 1), K.HONEY[5], -0.4)
    h.at(1)
    h.long_roof(-43, 43, 60, 31, 9, (REED, CEDAR, SHAKES)[seed % 3], over=4)
    return named('hives', h.done()['im'])


# ---- carved posts

FACES = {   # the left half of each, to its middle; P p: the paint and its light, e: the eye, k: dark
    'wolf': ['4...........', '43..........', '4P3.........', '4PP33.......', '4PPP3.444444', '44PP34445555', '444445555544', '144455554433', '1444PPP55444', '13PPPPPP5444', '13P1111PP454', '13Pkee1PP454', '1331kk13P455', '133331134555',
             '.13333345555', '.133333455kk', '..1333344kkk', '..11333344kk', '...113333444', '....11333311', '.....1133333', '......111111'],
    'bear': ['.333........', '34443.......', '34P43.......', '34PP43444444', '.34444455555', '.14445555544', '144455555433', '144555554444', '1445PP555444', '13455P115554', '1345p1ee1554', '1334511k1555', '133344111555', '133334445555',
             '13333455555k', '1333345555kk', '.13333455kkk', '.133333455kk', '..1333334445', '...133333411', '....11333333', '......111111'],
    'fox': ['3...........', '43..........', '4k3.........', '4kk3........', '4PPk3...4444', '4PPPk3445555', '4PPPP4455554', '1PPPP4555544', '1PPPPP555444', '13PPPPP55PPP', '13PPP11PP5PP', '1pPP1ee1P5PP', '1ppPP1k1PPPP', '1pppPP11PPPP',
            '.1pppppPPPPP', '.1ppppppPPkk', '..1ppppppkkk', '...1ppppppkk', '....1ppppppp', '.....11ppp11', '.......11pp3', '.........111'],
    'owl': ['43..........', '4443........', '.44443..4444', '.14444445555', '.14PPPPP5554', '144PPPPPP554', '14PP111PPP54', '14P1eee1PP44', '14P1eke1PP4P', '14P1eee1PP4P', '14PP111PPPPp', '144PPPPPPPpp', '1444PPPPP4pp', '134444444446',
            '13454545454p', '134545454544', '.13454545454', '.13345454545', '..1334545454', '...133454545', '....11333333', '......111111'],
    'tortoise': ['............', '......444444', '....44455555', '...444555544', '..4445PPPP44', '..445PPPPPP4', '.1445PPPPPPP', '.144PPPPPPPP', '.14PPP111PPP', '.14PP1ee1PPP', '.13PP11k1PPP', '.13PPP11PPPP', '.133PPPPPPPP', '..13PPPPPPPP',
                 '..133PPPPP11', '..1333PPPP1k', '...1333PPPPP', '...11333PP11', '....113333PP', '......113333', '........1111', '............']}
TINT = {'wolf': ('#5a6a80', '#a8b6c4'), 'bear': ('#8a5230', '#d8a060'), 'fox': ('#bc5228', '#f4e2c0'), 'owl': ('#c89a4c', '#f4c04c'), 'tortoise': ('#6a8446', '#a8bc6a')}


@functools.lru_cache(None)
def face(kind, big=False):
    """A head of one of the folks, seen from in front as it is cut into a post: the wood shows, only ears, brows and cheeks are painted."""
    rows = [r.ljust(12, '.')[:12] for r in FACES[kind]]
    one, two = TINT[kind]
    c = {'1': CARVED[0], '2': CARVED[1], '3': CARVED[2], '4': CARVED[3], '5': CARVED[4], '6': CARVED[5], 'P': one, 'p': two, 'e': '#fbf4e0', 'k': '#2a1a24'}
    im = Image.new('RGBA', (24, len(rows)))
    for y, row in enumerate(rows):
        for x, k in enumerate(row):
            if k == '.':
                continue
            im.putpixel((x, y), (*rgb(c[k]), 255))
            dark = {'5': '4', '4': '3', '3': '2'}.get(k, k)                                  # the light comes from the left
            im.putpixel((23 - x, y), (*rgb(c[dark]), 255))
    return im


def totem(*folk, seed=0, wings=False):
    """A post as thick as a man, one head over the other, a band of notches between; whoever is uppermost may have wings. From 25 degrees one sees its top, and the stones it is wedged in with."""
    n = len(folk)
    p = Pad(64, 26 * n + 26)
    cx = 32
    top = 10
    foot = top + 26 * n + 2
    for y in range(top, foot + 4):                                                        # the trunk behind the heads
        for x in range(-9, 10):
            u = x / 9.5
            k = 3.2 - 1.9 * u - (abs(u) > 0.86) * 1.2 - 1.0 * (_hash(x, y // 7, seed) > 0.8)
            p.dot(cx + x, y + 4.4 * math.sqrt(max(0, 1 - u * u)) * 0.9, LOG[int(max(0, min(5, round(k))))])
    p.disc(cx, top, 9.4, 4.4, CARVED[2])
    p.disc(cx, top, 8.4, 3.7, CARVED[5])
    for r in (6.2, 3.8, 1.6):
        for t in range(60):
            p.dot(cx + math.cos(t * 0.105) * r, top + math.sin(t * 0.105) * r * 0.45, CARVED[3])
    p.seal()
    if wings:
        w = Pad(64, 30)
        for s in (-1, 1):
            for j in range(4):                                                            # four feathers on each side, the uppermost the longest
                long = 21 - j * 3.4
                for i in range(int(long)):
                    for q in range(5):
                        c = PAINT[('rust', 'cream', 'teal', 'cream')[j]]
                        p_ = (32 + s * (8 + i), 4 + j * 5 + q - i * 0.34 + (i > long - 3) * (q in (0, 4)) * 1)
                        w.dot(*p_, c[1 if q == 4 else 4 if q == 0 else 3 if s < 0 else 2])
        p.over(w.seal().im, 0, top + 4, 2)
    for k, kind in enumerate(folk):
        y = top + 3 + k * 26
        p.over(_sealed(face(kind)), cx - 13, y, 2)
        if k < n - 1:
            for x in range(-9, 10):
                for j in range(3):
                    p.dot(cx + x, y + 23 + j + 1.6 * math.sqrt(max(0, 1 - (x / 9.5) ** 2)), CARVED[(5, 3, 1)[j]] if (x + 20) % 4 else CARVED[1])
    st = Pad(64, 20)                                                                      # wedged in with stones
    for i, (x, y, r) in enumerate(((-12, 8, 4.6), (12, 8, 4.2), (-6, 11, 4.8), (5, 11.5, 5), (0, 13, 3.6))):
        st.disc(32 + x, y, r, r * 0.74, STONE[2])
        st.disc(32 + x - 0.6, y - 0.8, r - 1.1, r * 0.74 - 1.1, STONE[4 - i % 2])
        st.dot(32 + x - 1, y - 2, STONE[5])
    p.over(st.seal().im, 0, foot - 6, 1)
    return p.im


def _sealed(im):
    p = Pad(im.width + 2, im.height + 2)
    p.im.alpha_composite(im, (1, 1))
    return p.seal().im


# ---- light

GLASS = ('#f0b45c', '#fbd888', '#fff2c0')
GLOWS = lambda a: np.any([(a[..., 0] == r) & (a[..., 1] == g) & (a[..., 2] == b) for r, g, b in map(rgb, GLASS)], 0)


def lamp(seed=0):
    """Their lantern: a carved post with an arm, the arm's end a head, and under it a lantern of horn in a frame. `seed`: which folk carved it, and to which side it hangs."""
    kind = ('wolf', 'fox', 'bear', 'hare', 'owl')[seed % 5]
    p = Pad(44, 76)
    x = 12
    for y in range(8, 70):                                                                # the post: notches in two bands, its left side in the light
        for i, k in enumerate((5, 4, 3, 2)):
            p.dot(x + i, y, CARVED[k])
    for b in (24, 46):
        for j in range(7):
            for i in range(-1, 5):
                p.dot(x + i, b + j, CARVED[1 if (i + j) % 3 == 0 else 4 if i < 2 else 3])
    p.box(x - 1, 6, x + 5, 8, CARVED[5])
    for i in range(20):                                                                   # the arm, and a strut under it
        for j, k in enumerate((5, 3, 2)):
            p.dot(x + 4 + i, 13 + j - i * 0.12, CARVED[k])
    for i in range(9):
        p.dot(x + 4 + i, 25 - i, CARVED[3])
        p.dot(x + 4 + i, 26 - i, CARVED[1])
    for r, k in ((6, 2), (5, 4)):
        p.disc(x + 1.5, 70, r, r * 0.55, STONE[k])
    p.seal()
    q = Pad(44, 76)
    q.im.alpha_composite(head(kind, True).resize((15, 13), 0), (x + 19, 3))
    p.over(q.seal().im, 0, 0, 0)
    l = Pad(44, 76)
    X = x + 15
    l.box(X + 4, 15, X + 5, 20, LINE)
    l.box(X + 1, 19, X + 8, 21, CARVED[1])
    l.box(X, 21, X + 9, 22, CARVED[4])
    l.box(X, 22, X + 9, 32, CARVED[1])
    l.box(X + 1, 22, X + 8, 32, GLASS[0])
    l.box(X + 2, 23, X + 7, 31, GLASS[1])
    l.box(X + 3, 24, X + 5, 30, GLASS[2])
    l.box(X + 4, 22, X + 5, 32, CARVED[2])
    l.box(X, 32, X + 9, 34, CARVED[3])
    l.box(X + 2, 34, X + 7, 35, CARVED[1])
    p.over(l.seal().im, 0, 0, 0)
    return p.im.transpose(Image.FLIP_LEFT_RIGHT) if seed // 5 % 2 else p.im


# ---- the border

def paling(dx=0, seed=0, rails=True, gap=40, high=31):
    """One post of the border fence and the two rails from it to the next one behind it, which stands `gap` further up the picture and `dx` to the side: so a fence that runs away from us can wind, and one sees it as a fence.
    New wood, as its builders left it; one sees the cut tops of the posts."""
    p = Pad(74, high + gap + 12)
    cx, foot = 37, p.h - 4
    if rails:
        for up, off, t0 in ((12, -1, 0), (23, 1, 1)):
            for t in range(gap + 1):
                x, y = cx + dx * t / gap + off, foot - up - t
                for i, k in enumerate((3, 5, 5, 4, 2)):
                    p.dot(x - 2 + i, y, CARVED[max(0, k - ((t * 3 + i + seed) % 19 == 0))])
        p.seal()
    q = Pad(p.w, p.h)
    for y in range(foot - high, foot + 3):
        for i in range(-5, 6):
            u = i / 5.4
            bow = 2.2 * math.sqrt(max(0, 1 - u * u))
            if y + bow < foot + 3:
                k = 3.4 - 1.7 * u - 0.9 * (_hash(i, (y + seed * 7) // 8, seed) > 0.80)
                q.dot(cx + i, y + bow, LOG[int(max(1, min(5, round(k))))])
    q.disc(cx, foot - high, 5.4, 2.7, CARVED[3])
    q.disc(cx, foot - high, 4.3, 1.9, CARVED[5])
    q.dot(cx, foot - high, CARVED[2])
    for up in (11, 22):                                                                   # lashed on with rope
        for i in range(-5, 6):
            b = 2.2 * math.sqrt(max(0, 1 - (i / 5.4) ** 2))
            for j, c in enumerate(('#ecd8a8', '#d0b47c', '#8a6c44')):
                q.dot(cx + i, foot - up + b + j, c if (i + j) % 3 else '#a88a58')
    p.over(q.seal().im, 0, 0, 0)
    for x, h_ in ((-8, 4), (-6, 6), (6, 5), (8, 3)):
        for j in range(h_):
            p.dot(cx + x + j // 3 * (1 if x > 0 else -1), foot + 3 - j, GREEN[2 + j // 2])
    return p.im


# ---- what hangs out to air

def blankets(seed=0):
    """Two or three of their blankets over a rail: one sees where they bend over it, folds, and each family's pattern."""
    p = Pad(78, 52)
    for x in (4, 72):
        p.line(x, 6, x, 48, CARVED[3], 3)
        p.line(x, 6, x, 48, CARVED[5])
        p.line(x - 2, 4, x, 9, CARVED[3], 2)
        p.line(x + 4, 4, x + 2, 9, CARVED[2], 2)
    p.box(3, 8, 76, 11, CARVED[3])
    p.box(3, 8, 76, 9, CARVED[5])
    p.seal()
    kinds = [('rust', 'cream', 'teal'), ('teal', 'ochre', 'cream'), ('ochre', 'rust', 'slate'), ('slate', 'cream', 'rust')]
    x = 9
    for i, (wide, high) in enumerate(((28, 32), (29, 27)) if seed % 2 else ((19, 30), (18, 25), (20, 33))):
        a, b, c = (PAINT[k] for k in kinds[(i + seed) % 4])
        q = Pad(78, 52)
        for v in range(-3, high):
            for u in range(wide):
                fold = math.sin(u * 0.62 + i * 2 + seed) + 0.5 * math.sin(u * 1.7 + seed)
                k = 3 if fold > 0.5 else 2 if fold > -0.7 else 1
                t, s_ = a, v
                if s_ in (4, 5, high - 7, high - 6):
                    t = b
                elif 8 < s_ < high - 9:
                    d = abs((u - wide / 2 + 0.5) % 10 - 5) / 5 + abs(s_ - high / 2) / 7
                    t = b if d < 0.95 else a
                    t = c if d < 0.5 else t
                if v < 0:                                                                # over the rail it lies in the light
                    k = 4 if v > -3 else 3
                q.dot(x + u, 10 + v, t[k])
        for u in range(0, wide, 2):
            q.dot(x + u, 10 + high, b[3])
            q.dot(x + u, 11 + high, b[2])
        p.over(q.seal().im, 0, 0, 2)
        x += wide + 3
    return p.im


# ---- stones with a story on them

def runestone(seed=0, w=34, h=52, glow=None):
    """A slab set up on its end, moss on its shoulder; a beast winds round it in one line, as they tell their histories."""
    from scipy import ndimage
    r = np.random.default_rng(seed)
    W, H = w + 18, h + 22
    Y, X = np.mgrid[0:H, 0:W] + 0.5
    cx, foot = W / 2, H - 7
    u = (X - cx) / (w / 2)
    t = (foot - Y) / h
    lean = 0.10 * (r.random() - 0.5)
    half = (0.98 - 0.16 * t - 0.5 * np.clip(t - 0.72, 0, 1) ** 1.3 * 2.2) + 0.05 * np.sin(t * 9 + seed)
    front = (np.abs(u - lean * t) < half) & (t > 0) & (t < 1 - 0.10 * (u + 0.3) ** 2 - 0.05 * np.sin(u * 4 + seed))
    c = np.array([rgb(q) for q in STONE])
    a = np.zeros((H, W, 4), np.uint8)
    deep = 6                                                                              # the upper side of it, which one sees from above
    back = np.zeros_like(front)
    for i in range(1, deep + 1):
        back[:-i] |= front[i:]
    k = 3.0 - 1.0 * u - 0.7 * (1 - t) ** 2 + (_soft(X, Y, 9, 7, seed) - 0.5) * 1.6 + 0.5 * (_hash(X // 2, Y // 2, seed) > 0.86)
    a[front, :3], a[front, 3] = c[np.clip(np.round(k), 1, 4).astype(int)][front], 255
    lid = back & ~front
    a[lid, :3], a[lid, 3] = c[5], 255
    a[lid & (_soft(X, Y, 7, 3, seed + 2) > 0.52), :3] = rgb(GREEN[4])
    # a spiral, as they draw the sun's way, and runes under it
    x0, y0 = cx + lean * w * 0.5, foot - h * 0.64
    line = np.zeros_like(front)
    for i in range(300):
        q = i / 299
        ang, ra = math.tau * 2.15 * q + seed, 1.2 + (w * 0.27 - 1.2) * q
        line[int(y0 + math.sin(ang) * ra * 1.02), int(x0 + math.cos(ang) * ra)] = True
    RUNES = [('#.#', '##.', '#.#', '#..', '#..'), ('#..', '##.', '#.#', '##.', '#..'), ('.#.', '###', '.#.', '.#.', '.#.'), ('#.#', '#.#', '###', '#.#', '#.#'), ('.#.', '#.#', '.#.', '#.#', '#.#'), ('##.', '#.#', '##.', '#.#', '#.#')]
    for j in range(2):
        for i in range(3):
            g = RUNES[(seed * 3 + j * 3 + i) % 6]
            for v, row in enumerate(g):
                for u_, k_ in enumerate(row):
                    if k_ == '#':
                        line[int(foot - h * 0.34 + j * 8 + v), int(x0 - 7 + i * 6 + u_)] = True
    under = np.roll(line, 1, 0) & front & ~line
    a[under, :3] = c[5]
    a[line, :3] = rgb(glow) if glow else c[0]
    green = front & (_soft(X, Y, 10, 8, seed + 5) > 0.66) & (u < 0.3) & ~line & ~under
    a[green, :3] = np.array([rgb(q) for q in GREEN])[np.clip(np.round(3 - u + (_hash(X, Y, 2) - 0.5) * 1.8), 1, 5).astype(int)][green]
    p = Pad(W, H)
    p.im = Image.fromarray(a, 'RGBA').copy()
    p.seal()
    for x in range(int(cx - w / 2 - 4), int(cx + w / 2 + 5)):                                 # grass leans on it
        for j in range(1 + int(5 * _hash(x, 3, seed))):
            p.dot(x, foot + 2 - j - 2 * abs((x - cx) / (w / 2 + 4)) ** 2, GREEN[2 + (j > 1) + (j > 3)])
    return p.im


def fire_ring(rx=44):
    """Big stones in a ring round the council fire, and the ground in it black from many winters. It lies flat: one walks over it."""
    ry = rx * 0.47
    p = Pad(int(rx * 2) + 26, int(ry * 2) + 24)
    cx, cy = p.w / 2, p.h / 2 - 1
    for y in range(p.h):
        for x in range(p.w):
            d = math.hypot((x + 0.5 - cx) / (rx - 3), (y + 0.5 - cy) / (ry - 1))
            if d < 1:
                n = _hash(x // 2, y // 2, 4)
                p.dot(x, y, ('#3a2c30', '#4a3834', '#5e463a', '#765840')[int(min(3, max(0, d * 3.6 - 0.6 + n)))])
    n = 17
    for i in sorted(range(n), key=lambda i: math.sin(math.tau * (i + 0.5) / n)):
        a = math.tau * (i + 0.5) / n
        x, y, r = cx + math.cos(a) * rx, cy + math.sin(a) * ry, 7 + 1.6 * _hash(i, 2, 7)
        p.disc(x, y + 3, r, r * 0.66, STONE[1])
        p.disc(x, y + 1, r, r * 0.66, STONE[2 + i % 2])
        p.disc(x - 0.6, y - 0.4, r - 1.4, r * 0.66 - 1.4, STONE[4 - i % 2])
        p.disc(x - 1.4, y - 1.4, r - 4, r * 0.5 - 2.2, STONE[5 - i % 2])
        if i % 4 == 1:
            p.disc(x + 1, y - 1, 2.6, 1.5, GREEN[3])
            p.dot(x, y - 2, GREEN[4])
    return p.ink()


# ---- in the camps

def peat(seed=0, wide=5, rows=3):
    """Peat, cut in bricks and stacked crosswise to dry: one sees the tops of the upper ones, and the gaps through which the wind goes."""
    C = ['#1f1720', '#35262a', '#4b3530', '#654a38', '#836146', '#a07c58']
    w, d, h = 13, 7, 6
    p = Pad(wide * w + 14, rows * (h + 1) + d + 10)
    foot = p.h - 4
    for j in range(rows):
        n = wide - j
        for i in range(n):
            x, y = 5 + j * w / 2 + i * w + (_hash(i, j, seed) - 0.5) * 1.5, foot - j * (h + 1)
            t = 2 + (_hash(i, j, seed + 2) > 0.55)
            p.box(x, y - h, x + w - 2, y, C[t])
            p.box(x, y - h, x + 1, y, C[t + 1])
            p.box(x + w - 3, y - h, x + w - 2, y, C[t - 1])
            for q in range(3):
                p.box(x + 2 + 3 * q, y - 2 - (q + i) % 3, x + 4 + 3 * q, y - 1 - (q + i) % 3, C[t - 1])
            p.box(x, y - h - 4, x + w - 2, y - h, C[t + 2])                                 # its top
            p.box(x, y - h - 4, x + w - 2, y - h - 3, C[5])
            p.dot(x + 3 + i % 4, y - h - 2, C[t])
            p.dot(x + 7, y - h - 1, C[t])
            p.box(x + w - 2, y - h - 4, x + w, y, C[0])
    return p.ink()


def _giant():
    """-> (its picture, which row of ground each of its columns stands on: px over the picture's lowest row)"""
    Lx, Hx, Wx = 232.0, 230, 320
    turn = math.radians(43)
    ux, uy = math.cos(turn), math.sin(turn)                                                # its axis over the ground: to the right, and away from us
    a = np.zeros((Hx, Wx, 4), np.uint8)
    near = np.full((Hx, Wx), 1e9)
    ground = np.full(Wx, -1.0)
    X0, Y0 = 62.0, Hx - 20.0
    bark = np.array([rgb(q) for q in ('#2c1c26', '#4a3028', '#6a4630', '#8a6038', '#aa7c46', '#c89a5c')], float)
    moss_ = np.array([rgb(q) for q in GREEN], float)
    wood = np.array([rgb(q) for q in ('#6e4a30', '#8a5a34', '#b07c44', '#d2a25e', '#eecb88')], float)
    radius = lambda s: 37 - 11 * s + 2.2 * math.sin(s * 9) + (6 * max(0, 0.10 - s) / 0.10)
    k_ = math.sqrt(1 + S * S)
    light = lambda n: -0.42 * n[0] + 0.10 * n[1] + 0.90 * n[2]

    def plot(x, y, z, c):
        px, py = X0 + x, Y0 - (z + S * y)
        i, j = int(px), int(py)
        d = (y - z * S) / k_
        for jj in (j, j + 1):
            if 0 <= i < Wx and 0 <= jj < Hx and d < near[jj, i] - 1e-6:
                near[jj, i] = d
                a[jj, i] = (*c, 255)
    n_s = 520
    for q in range(n_s):                                                                  # its bark, ring by ring
        s = q / (n_s - 1)
        R = radius(s)
        bx, by = s * Lx * ux, s * Lx * uy
        tear = 1.0
        for w in range(300):
            th = math.pi * (w / 299 * 1.5 - 0.25)                                          # over its back, from the far side down to where it touches the ground
            if s > 0.90 + 0.10 * abs(math.sin(w * 0.23)) * (0.5 + 0.5 * _hash(w // 7, 1, 3)):      # splinters, where it broke
                continue
            e1, e2 = math.cos(th), math.sin(th)
            lump = 1 + 0.030 * math.sin(th * 5 + s * 7) + 0.018 * math.sin(s * 40 + th * 3)
            r = R * lump
            x, y, z = bx + uy * e1 * r, by - ux * e1 * r, R + e2 * r
            if z < 0:
                continue
            nrm = (uy * e1, -ux * e1, e2)
            l = light(nrm)
            along, round_ = s * Lx, th * R
            f = math.sin(round_ * 0.62 + 2.2 * math.sin(along * 0.05 + round_ * 0.05) + 1.2 * math.sin(along * 0.13))
            k = 2.0 + l * 2.1 + (0.9 if f > 0.55 else -1.3 if f < -0.72 else 0) - 0.9 * (_hash(int(round_ / 6), int(along / 11), 5) > 0.84)
            c = bark[int(max(0, min(5, round(k))))]
            m = e2 - 0.42 + 0.55 * (float(_soft(np.array(along), np.array(round_), 26.0, 13.0, 8)) - 0.5) * 2 + 0.16 * (_hash(int(along / 2), int(round_ / 2), 3) - 0.5)
            if m > 0.16:
                bump = float(_soft(np.array(along), np.array(round_), 7.0, 5.0, 12))
                c = moss_[int(max(0, min(5, round(1.2 + l * 2.2 + (bump - 0.5) * 3.2))))]
            elif m > 0.08:
                c = bark[1]
            plot(x, y, z, tuple(int(v) for v in c))
    R = radius(0)
    face_ = [rgb(q) for q in ('#8a5630', '#b0743c', '#cc9450', '#e4b46c', '#f2d08e', '#fbe6b4')]
    for i in range(-int(R * 1.2) * 2, int(R * 1.2) * 2 + 1):                               # its near end: sound wood, ring in ring, a hundred years and more; the bark round it, moss over its brow
        for jz in range(0, int(R * 2.3) * 2):
            e1, e2 = i / 2 / R, (jz / 2 - R) / R
            d, th = math.hypot(e1, e2), math.atan2(e2, e1)
            out = 1.02 + 0.035 * math.sin(th * 5 + 1) + 0.02 * math.sin(th * 11)
            if d > out:
                continue
            x, y, z = uy * i / 2, -ux * i / 2, jz / 2
            if d > out - 0.13:                                                             # bark
                k = 2.4 + 1.3 * math.sin(th) - 0.9 * math.cos(th) - 1.4 * (math.sin(th * 31) > 0.72) - 0.8 * (d < out - 0.10)
                c = bark[int(max(0, min(5, round(k))))]
                if e2 > 0.35 + 0.30 * math.sin(th * 7) and _hash(int(th * 9), 2, 3) > 0.25:
                    c = moss_[int(max(1, min(5, round(3.2 + 1.2 * math.sin(th) - math.cos(th) + (_hash(i // 3, jz // 3, 4) - 0.5) * 1.6))))]
            else:
                h1, h2 = e1 + 0.10, e2 + 0.06                                               # (its heart lies a little beside the middle)
                q = math.hypot(h1, h2) * (1 + 0.035 * math.sin(math.atan2(h2, h1) * 4 + 1) + 0.02 * math.sin(math.atan2(h2, h1) * 9))
                ring = (q * 5.4 + 0.2) % 1
                k = 3.3 + 0.5 * math.sin(th) - 0.45 * math.cos(th) - 1.7 * (ring < 0.20) + 0.7 * (0.20 <= ring < 0.55) - 0.6 * (q < 0.13)
                for a_, l_ in ((0.7, 0.55), (2.5, 0.42), (4.25, 0.62)):                       # cracks, from the heart outwards
                    off = abs(math.atan2(math.sin(math.atan2(h2, h1) - a_ - 0.05 * math.sin(q * 20)), math.cos(math.atan2(h2, h1) - a_ - 0.05 * math.sin(q * 20)))) * q * R
                    if off < 0.9 and 0.10 < q < l_ + 0.22:
                        k = 0.4
                c = face_[int(max(0, min(5, round(k))))]
            plot(x - ux * 0.6, y - uy * 0.6, z, tuple(int(v) for v in c))
    for s, th, long, thick, up in ((0.30, 1.25, 30, 7.5, 0.75), (0.55, 1.95, 26, 6.5, 0.55), (0.74, 1.10, 22, 5.5, 0.9)):        # stubs of three limbs; out of the last one green has come again
        R = radius(s)
        bx, by = s * Lx * ux + uy * math.cos(th) * R * 0.9, s * Lx * uy - ux * math.cos(th) * R * 0.9
        bz = R + math.sin(th) * R * 0.9
        dx, dy, dz = uy * math.cos(th) * 0.5 - ux * 0.35, -ux * math.cos(th) * 0.5 - uy * 0.35, up
        g = math.sqrt(dx * dx + dy * dy + dz * dz)
        dx, dy, dz = dx / g, dy / g, dz / g
        for i in range(int(long * 2.4)):
            t = i / (long * 2.4)
            r = thick * (1 - 0.34 * t)
            cx, cy, cz = bx + dx * long * t, by + dy * long * t, bz + dz * long * t
            for w in range(44):
                ph = math.tau * w / 44
                for v in (0.0, 0.5, 1.0):
                    ex, ez = math.cos(ph) * r * v, math.sin(ph) * r * v
                    l = -0.5 * math.cos(ph) * v + 0.5 * math.sin(ph) * v
                    k = 2.3 + 1.9 * l - 1.0 * (math.sin(ph * 4 + t * 3) < -0.7)
                    c = bark[int(max(0, min(5, round(k))))] if t < 0.93 else wood[int(max(0, min(4, round(3.4 - 2.2 * (v > 0.9) + 0.5 * math.sin(v * 9)))))]
                    plot(cx + ex, cy - math.sqrt(max(0, 1 - v * v)) * r * 0.6, cz + ez, tuple(int(q) for q in c))
    im = Image.fromarray(a, 'RGBA').copy()
    p = Pad(Wx, Hx)
    p.im = im
    for x, y, kind, n in ((112, 134, 0, 3), (186, 106, 1, 2), (150, 136, 1, 2), (212, 98, 0, 2)):      # mushrooms on its flank, as big as plates
        for i in range(n):
            q = Pad(Wx, Hx)
            c = [('#7a2026', '#d0483a', '#fff0e0'), ('#7a4a24', '#d89a5c', '#f8dca8')][kind]
            cx, cy, r = x + i * 9 - (i % 2) * 2, y + (i % 2) * 7, 6.2 - i * 0.9
            q.box(cx - 1, cy, cx + 2, cy + 5, '#f2e6cc')
            q.disc(cx, cy, r, r * 0.62, c[0])
            q.disc(cx - 0.5, cy - 0.7, r - 1.1, r * 0.62 - 1, c[1])
            q.dot(cx - 2, cy - 1.4, c[2])
            q.dot(cx + 1.6, cy - 0.8, c[2])
            p.over(q.seal().im, 0, 0, 2)
    return p.seal().im, (X0, Y0, ux * Lx, S * uy * Lx)


@functools.lru_cache(None)
def giant():
    """The Fallen Giant, cut into upright strips: [(picture, x of its middle, row of the ground it stands on)], both from the near end's foot. It lies slantwise, so whoever stands before its far end stands further up the
    picture than its near end does; in strips each part of it has its own place in the order of things."""
    im, (X0, Y0, dx, dy) = _giant()
    got, step = [], 13
    for x in range(0, im.width, step):
        q = im.crop((x, 0, min(im.width, x + step), im.height))
        box = q.getbbox()
        if not box:
            continue
        t = max(0.0, min(1.0, (x + step / 2 - X0 - 14) / dx))
        foot = Y0 - dy * t + 6 * (t < 0.02)
        got.append((named('trunk', q.crop(box)), x + (box[0] + box[2]) / 2 - X0, int(foot - Y0), box[3] - int(foot)))
    return got


makers(globals(), skeps='hives', _skep=None, paling='fence', totem='idol', lamp='lamp', blankets='rack', runestone='menhir', fire_ring='stones', peat='woodpile', pile=None, roots=None, rolls=None, yarn=None, caps=None, fish=None, face=None, head=None, _giant=None, giant=None, _sealed=None, _jar=None, stall='stall')
