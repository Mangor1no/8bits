"""What the shadows' camps are made of, drawn for this game: palisades, stakes, gates, torn tents, heaps of the lanterns they stole, cages with light in them, roosts, burrows,
a drain, a wreck, a mine's mouth, drums, altars, a watchtower. Light from the top left, a dark plum line round everything, violet for all that is the Night's; warm is only
what they took from people."""
import functools
import math

import numpy as np
from PIL import Image

from maps import flora as F
from maps.kit import RED, ramped, rgb, trim, vendor
from maps.life import LINE, WOOD, Pad, grid

BARK = F.BARK
NIGHT = ['#241c3c', '#3c2f5e', '#574782', '#7861a6', '#a890ce']                      # the Night's cloth
IRON = ['#241f36', '#454762', '#6c7494', '#9aa6c0', '#d2dcea']
STONE = ['#241f36', '#3a3a5a', '#545a7c', '#737e9c', '#949fb6', '#b6c2ce']
STRAW = ['#5c3a24', '#8a5c28', '#b98630', '#dcae44', '#f2d066']
MUD = ['#33222e', '#573830', '#7a5238', '#a4744a', '#c8985e']
THORN = ['#1b162e', '#2d2444', '#44365e', '#5e4c7c', '#7c689c', '#a28ec0', '#cec0e0']  # leaves that the Night has touched
BRIAR = ['#141c2c', '#1e3438', '#2c5042', '#3e6e4a', '#5c8e50', '#8cb45e', '#c4d884']
CUTWOOD = '#ecb668'


def ink(im, c=LINE):
    """A dark line all round it."""
    a = np.pad(np.array(im.convert('RGBA')), ((1, 1), (1, 1), (0, 0)))
    s = a[..., 3] > 0
    near = np.zeros_like(s)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        near |= np.roll(s, (dy, dx), (0, 1))
    a[near & ~s] = (*rgb(c), 255)
    return trim(Image.fromarray(a, 'RGBA').copy())


def trunk(p, x, foot, high, wide=6, seed=0, tip=5, dark=0):
    """A trunk that stands on the pad p, its left side at x, its foot at y = foot; `tip`: how long its point is."""
    for i in range(wide):
        u = (i + 0.5) / wide * 2 - 1
        top = foot - high + int(abs(u) * tip)
        k = 3 if u < -0.55 else 4 if u < 0.05 else 3 if u < 0.45 else 2 if u < 0.8 else 1
        for y in range(top, foot):
            q = k - dark - (1 if (y * 3 + i * 5 + seed * 7) % 13 == 0 else 0)
            if tip and y < foot - high + tip + 2:
                q = 5 if u < 0.2 else 4
            p.dot(x + i, y, BARK[max(1, min(5, q))])


# ---- fences

def palisade(pts, seed=0):
    """Sharpened trunks side by side, their feet on these points, lashed together."""
    rng = np.random.default_rng(seed)
    x0, y1 = min(x for x, y in pts) - 6, max(y for x, y in pts) + 2
    top = min(y for x, y in pts) - 40
    p = Pad(int(max(x for x, y in pts) - x0 + 8), int(y1 - top))
    for i, (x, y) in sorted(enumerate(pts), key=lambda q: q[1][1]):
        h = int(rng.integers(25, 32))
        trunk(p, int(x - x0) - 3, int(y - top), h, 6, seed + i)
        for up in (9, 19):                                                               # the rope
            p.box(int(x - x0) - 3, int(y - top) - up, int(x - x0) + 3, int(y - top) - up + 2, '#d8b478')
            p.box(int(x - x0) - 3, int(y - top) - up + 1, int(x - x0) + 3, int(y - top) - up + 2, '#8a5c38')
        for j in range(h - 4):
            p.dot(int(x - x0) + 3, int(y - top) - 1 - j, LINE)
    return ink(p.im), int((x0 + x0 + p.w) / 2), int(y1) - 1


def stake(seed, side=1):
    """Two sharpened poles crossed, their points out to the side `side`."""
    p = Pad(34, 30)
    for x0, x1, y1, k in ((25, 6, 3, 2), (6, 27, 6, 0)):
        if side < 0:
            x0, x1 = 33 - x0, 33 - x1
        n = 26
        for i in range(n + 1):
            x, y = x0 + (x1 - x0) * i / n, 28 + (y1 - 28) * i / n
            c = 5 if i > n - 5 else 4 - k // 2 if i % 7 else 2
            for w in range(4):
                p.dot(x + w - 2, y, BARK[max(1, c - (1 if w == 3 else 0) - (0 if w else -0))])
    p.box(13, 15, 21, 18, '#d8b478')
    p.box(13, 17, 21, 18, '#8a5c38')
    return ink(p.im)


def lantern(p, x, y, lit=False, lying=False):
    """One of the town's, 8 x 11."""
    g, c = ('#f0a040', '#ffe9a4') if lit else ('#3c4470', '#93a2d0')
    rows = ['..kkkk..', '.k....k.', '.kkkkkk.', 'kiiiiiIk', '.kgcggk.', '.kccggk.', '.kcgggk.', '.kgggdk.', 'kiiiiiIk', '.kkkkkk.']
    if lying:
        rows = [''.join(r[i] for r in rows) for i in range(8)]
    p.im.alpha_composite(grid(rows, {'k': LINE, 'i': IRON[3], 'I': IRON[1], 'g': g, 'c': c, 'd': '#c8702c' if lit else '#262c50'}), (int(x), int(y)))


def heap(seed, n=9, lit=1):
    """What they carried off: the town's lanterns on a heap, all out but one or two."""
    rng = np.random.default_rng(seed)
    wide = 6 if n > 12 else 5 if n > 7 else 4 if n > 4 else 3
    p = Pad(wide * 8 + 16, 48)
    at, j = [], 0
    while len(at) < n:                                                                   # row over row, each narrower; the lowest stands in front
        m = max(1, wide - j)
        at += [(p.w / 2 + (i - (m - 1) / 2) * 7.4 - 4 + int(rng.integers(-1, 2)), 34 - j * 6 + int(rng.integers(0, 2)) - (3 if i in (0, m - 1) and j == 0 else 0), (i * 3 + j + seed) % 5 == 0) for i in range(m)][:n - len(at)]
        j += 1
    alight = set(rng.choice(n, lit, replace=False))
    for k in sorted(range(n), key=lambda k: (at[k][1], k)):
        x, y, lying = at[k]
        lantern(p, x, y, k in alight, lying)
    return trim(p.im)


warm = lambda a: (a[..., 0] > 225) & (a[..., 1] > 140) & (a[..., 2] < 180)               # what is alight in these pictures at night
pale = lambda a: (a[..., 2] > 225) & (a[..., 0] > 190)
bloom = lambda a: (a[..., 2].astype(int) >= a[..., 0]) & (a[..., :3].astype(int).sum(2) > 420)
pale.violet = bloom.violet = True                                                          # (these two glow violet, not like a window)


def rag(p, x, y, wide, high, seed=0, dark=0):
    """A torn violet cloth that hangs, its upper edge at y."""
    for i in range(wide):
        end = high - (i * 7 + seed * 3) % 5 - (3 if (i + seed) % 6 == 0 else 0)
        fold = math.sin(i * 0.9 + seed)
        for j in range(max(2, end)):
            k = 3 if fold > 0.35 else 2 if fold > -0.5 else 1
            p.dot(x + i, y + j, NIGHT[max(0, k - dark - (1 if j > end - 3 else 0) + (1 if j == 0 else 0))])


MOON = ['.xxx.', 'xx...', 'xx...', 'xx...', '.xxx.']


def gate(wide=58, seed=0):
    """Two trunks, a beam over them, rags and stolen lanterns: one walks through under it."""
    p = Pad(wide + 14, 66)
    for x in (3, wide + 3):
        trunk(p, x, 64, 58, 8, seed + x)
    for i in range(wide + 14):
        y = 12 + int(2.2 * math.sin(i / (wide + 14) * math.pi))
        for w, c in enumerate((BARK[4], BARK[3], BARK[3], BARK[2], BARK[1])):
            p.dot(i, y + w, c)
    p.box(4, 9, 11, 21, BARK[3])
    for x in (2, wide + 2):
        for j in range(0, 10, 3):
            p.box(x, 11 + j, x + 10, 12 + j, '#d8b478')
    rag(p, 14, 18, 13, 17, seed)
    rag(p, wide - 12, 19, 12, 14, seed + 3)
    im = ink(p.im)
    q = Pad(im.width, im.height)
    q.im.alpha_composite(im)
    for i, x in enumerate((im.width // 2 - 11, im.width // 2 + 3)):
        q.box(x + 3, 19, x + 5, 23 + i * 3, LINE)
        lantern(q, x, 22 + i * 3, i == seed % 2)
    return q.im


def post(seed=0, light=True):
    """A trunk by the way, a rag on it and one of the town's lanterns."""
    p = Pad(30, 52)
    trunk(p, 8, 50, 47, 7, seed)
    p.box(10, 13, 25, 16, BARK[3])
    p.box(10, 13, 25, 14, BARK[5])
    rag(p, 3 if seed % 2 else 15, 22, 9, 15, seed)
    im = ink(p.im)
    q = Pad(im.width, im.height)
    q.im.alpha_composite(im)
    lantern(q, im.width - 9, 16, light)
    return q.im


def totem(seed=0):
    """A trunk with the Night's sign cut into it."""
    p = Pad(22, 58)
    trunk(p, 4, 56, 52, 14, seed, 3)
    for y, c in ((13, NIGHT[3]), (14, NIGHT[2]), (30, NIGHT[3]), (31, NIGHT[2]), (46, NIGHT[3]), (47, NIGHT[1])):
        p.box(4, y, 18, y + 1, c)
    for j, r in enumerate(MOON):
        for i, c in enumerate(r):
            if c == 'x':
                for a in (0, 1):
                    p.dot(6 + i * 2 + a, 18 + j * 2, '#e8d8ff')
                    p.dot(6 + i * 2 + a, 19 + j * 2, '#b496e6')
    for k in range(3):
        p.line(6 + k * 4, 40, 9 + k * 4, 36, BARK[1])
        p.line(6 + k * 4, 41, 9 + k * 4, 37, BARK[5])
    return ink(p.im)


# ---- what they live in and with

@functools.lru_cache(None)
def tent(i, night=True):
    im = trim(vendor('fields-tileset', '2 Objects', '8 Camp', f'{i}.png'))
    im = ramped(im, WOOD[1:], RED)
    if night:
        cols = ['#3a2d5c', '#483a70', '#574784', '#675598', '#7966aa', '#9b88c4']
        im = ramped(im, cols, lambda h, s, l: (l > 118) & (h > 20) & (h < 70))
        a = np.array(im)
        rng = np.random.default_rng(i)
        cloth = (a[..., :3] == rgb(cols[4])).all(-1) | (a[..., :3] == rgb(cols[5])).all(-1)
        ys, xs = np.nonzero(cloth)
        for q in rng.integers(0, len(ys), 3):                                            # patches, sewn on
            y, x = ys[q], xs[q]
            box = np.s_[max(0, y - 3):y + 4, max(0, x - 3):x + 4]
            m = cloth[box]
            a[box][m] = (*rgb(NIGHT[1]), 255)
            a[max(0, y - 3), max(0, x - 3):x + 4][cloth[max(0, y - 3), max(0, x - 3):x + 4]] = (*rgb('#c0afe0'), 255)
        im = Image.fromarray(a, 'RGBA').copy()
    return im


@functools.lru_cache(None)
def spikes(which='D_2', frame=5):
    """The pack's barricades, in our wood: D_2 a row of spears towards us, U_2 away from us, S_2 to the side, D_4 a wall between two posts."""
    im = vendor('magic-and-traps', '2 Barricades', which + '.png')
    return trim(ramped(im.crop((frame * 36, 0, frame * 36 + 36, 64)), WOOD, lambda h, s, l: (s > 0.3) & (l > 45)))


def cage(seed=0):
    """Light that they caught, in a cage: it hangs from a bent pole."""
    p = Pad(32, 52)
    pts = [(6 + 0.02 * j * j * 0.5, 50 - j) for j in range(40)]
    for x, y in pts:
        for w, c in enumerate((BARK[4], BARK[3], BARK[2], BARK[1])):
            p.dot(x + w, y, c)
    p.line(22, 11, 26, 13, BARK[3], 2)
    im = ink(p.im)
    q = Pad(im.width + 6, im.height)
    q.im.alpha_composite(im)
    x, y = im.width - 11, 14
    q.box(x + 6, 8, x + 7, y + 1, LINE)
    q.im.alpha_composite(grid(['...kkkkk...', '..kiiiiik..', '.k.k.k.k.k.', 'k..k.k.k..k', 'k.kwwwkk..k', 'k.wyyywk..k', 'k.wyyywk..k', 'k.kwwwkk..k', 'k..k.k.k..k', 'kiiiiiiiiik', '.kkkkkkkkk.'],
                              {'k': LINE, 'i': IRON[3], 'w': '#ffc860', 'y': '#fff2b8'}), (x + 1, y))
    return q.im


def roost(seed=0):
    """A dead tree with a nest in its fork, and in it what glitters: spoons, coins, a lantern."""
    rng = np.random.default_rng(seed)
    p = Pad(104, 104)
    R = ['#2a1a2a', '#4a3040', '#6a4a54', '#8c6a68', '#b4928a']

    def limb(x, y, a, long, wide):
        n = int(long)
        for i in range(n):
            t = i / n
            x += math.cos(a)
            y += math.sin(a)
            a += rng.normal(0, 0.035)
            w = max(1.0, wide * (1 - 0.45 * t))
            for k in range(int(math.ceil(w))):
                u = k / max(1, w - 1) if w > 1 else 0
                p.dot(x - w / 2 + k, y, R[3 if u < 0.35 else 2 if u < 0.7 else 1])
        if wide > 2.2:
            for s in (-1, 1):
                limb(x, y, a + s * rng.uniform(0.35, 0.75), long * rng.uniform(0.55, 0.8), wide * 0.62)
    for i in range(30):                                                                  # the trunk, on its roots
        w = 9 + max(0, i - 21) * 0.9
        for k in range(int(w)):
            u = k / w
            p.dot(52 - w / 2 + k, 72 + i, R[4 if u < 0.16 else 3 if u < 0.45 else 2 if u < 0.75 else 1] if (k * 3 + i) % 11 else R[1])
    limb(48, 73, -2.25, 27, 6)
    limb(55, 73, -0.85, 29, 6)
    limb(52, 72, -1.6, 20, 5)
    im = ink(p.im)
    q = Pad(im.width, im.height)
    q.im.alpha_composite(im)
    cx, cy = im.width // 2 + 1, im.height - 40
    for i in range(150):                                                                 # twigs, crosswise
        a = rng.uniform(0, math.pi * 2)
        r = math.sqrt(rng.random())
        x, y = cx + math.cos(a) * r * 20, cy + math.sin(a) * r * 6 + (abs(math.cos(a) * r) ** 2) * -4
        d = rng.uniform(-0.5, 0.5)
        k = (2 if i < 60 else 3) + (1 if rng.random() < 0.3 else 0)
        q.line(x - 4, y - d * 4, x + 4, y + d * 4, [LINE, STRAW[0], STRAW[1], STRAW[2], STRAW[3]][k])
    lantern(q, cx - 13, cy - 13, True)
    for x, y, c in ((cx + 1, cy - 7, '#ffd268'), (cx + 5, cy - 8, '#d2dcea'), (cx - 3, cy - 6, '#ffd268'), (cx + 9, cy - 6, '#ffe9a4')):
        q.box(int(x), int(y), int(x) + 2, int(y) + 2, c)
    return trim(q.im)


CROW = {'o': '#1e1834', 'b': '#3a2c62', 'l': '#6a54a0', 'e': '#ffd268', 'k': '#4a4668'}
CROWS = [['..ooo...', '.obloo..', 'kkoebo..', '..obbbo.', '..obllbo', '...obbbo', '....oooo', '....k.k.'], ['...ooo..', '..obloo.', '.kkoebo.', '..obbbo.', '..obllbo', '...obbbo', '....oooo', '....k.k.']]
CROWFLY = [['oo........oo', '.obo....obo.', '..obo..obo..', '...obbbbo...', '..kkoebbo...', '....obbbbo..', '......ooo...'],
           ['............', '............', 'ooooo..ooooo', '.obllbbllbo.', '..kkoebbo...', '....obbbbo..', '......ooo...'],
           ['............', '............', '............', '...oobboo...', '..kkoebbbo..', '.oblobbblbo.', 'oblo.oo.olbo', 'oo........oo']]


def burrow(seed=0):
    """The mound of a hare's hole."""
    p = Pad(48, 30)
    p.disc(24, 18, 22, 11, MUD[1])
    p.disc(22, 16, 20, 9.5, MUD[2])
    p.disc(19, 13, 13, 6, MUD[3])
    p.disc(16, 11, 6, 2.6, MUD[4])
    p.disc(27, 21, 9, 6.5, LINE)
    p.disc(27, 22, 7.5, 5, '#170f1c')
    for i in range(11):
        a = i * 2.4 + seed
        p.box(int(24 + 19 * math.cos(a)), int(20 + 7 * math.sin(a)), int(24 + 19 * math.cos(a)) + 2, int(20 + 7 * math.sin(a)) + 2, MUD[4 if i % 2 else 1])
    im = ink(p.im)
    q = Pad(im.width, im.height + 6)
    q.im.alpha_composite(im, (0, 6))
    for x in (9, 14, 33, 38):
        for i in range(-2, 3):
            for j in range(6 - abs(i)):
                q.dot(x + i + (i * j) // 5, 12 - j, F.LEAF[3 if j < 3 else 5])
    return trim(q.im)


def drain():
    """Where the town's drains come out: an arch of stone, its bars bent, and what lives in there runs out of it."""
    p = Pad(56, 44)
    for y in range(44):
        for x in range(56):
            u, v = (x - 27.5) / 27, (y - 27) / 26
            r = math.hypot(u, min(v, 0))
            if r > 1:
                continue
            if r > 0.62 or abs(u) > 0.62:
                a = math.atan2(min(v, 0), u) if v < 0 else u * 9 + y // 9
                edge = int(a * 5.2) != int((math.atan2(min(v - 0.05, 0), u + 0.03) if v < 0 else a) * 5.2)
                k = 1 if edge or y % 9 == 0 and v >= 0 else 4 if u < -0.2 or v < -0.7 else 3
                p.dot(x, y, STONE[k])
            else:
                p.dot(x, y, '#140f1e' if r < 0.5 else '#221a30')
    for x, bend in ((17, -3), (24, 0), (38, 4)):
        for y in range(12, 43):
            p.dot(x + bend * math.sin((y - 12) / 30 * math.pi), y, IRON[2])
            p.dot(x + 1 + bend * math.sin((y - 12) / 30 * math.pi), y, IRON[1])
    for i, (x, n) in enumerate(((20, 7), (26, 11), (31, 9), (35, 5))):
        for j in range(n):
            p.box(x, 43 - j, x + 4 - j // 4, 44 - j, ['#5cb85a', '#86dc6c', '#4aa05a'][(i + j) % 3])
    return ink(p.im)


def puddle(rx, ry, cols, seed=0, bubbles=5):
    """Something flat: ooze or mud, with a rim and a few bubbles; to be stamped on the ground."""
    rng = np.random.default_rng(seed)
    w, h = int(rx * 2 + 8), int(ry * 2 + 8)
    ys, xs = np.mgrid[0:h, 0:w]
    a = np.arctan2((ys - h / 2) / ry, (xs - w / 2) / rx)
    r = np.hypot((ys - h / 2) / ry, (xs - w / 2) / rx) / (1 + 0.10 * np.sin(a * 3 + seed) + 0.07 * np.sin(a * 5 + seed * 2) + 0.04 * np.sin(a * 9))
    o = np.zeros((h, w, 4), np.uint8)
    for lim, c in ((1.0, cols[0]), (0.93, cols[1]), (0.80, cols[2])):
        o[r < lim] = (*rgb(c), 255)
    p = Pad(w, h)
    p.im = Image.fromarray(o, 'RGBA').copy()
    for i in range(int(rx * ry / 150) + 2):                                              # long soft glints
        t, q = rng.uniform(0, 6.28), rng.uniform(0.1, 0.66)
        x, y = w / 2 + math.cos(t) * rx * q, h / 2 + math.sin(t) * ry * q
        p.box(int(x), int(y), int(x) + int(rng.integers(4, 10)), int(y) + 1, cols[3])
    for i in range(bubbles):
        t, q = rng.uniform(0, 6.28), rng.uniform(0, 0.6)
        x, y = w / 2 + math.cos(t) * rx * q, h / 2 + math.sin(t) * ry * q
        p.disc(x, y, 2.6, 2, cols[0])
        p.disc(x, y, 1.8, 1.4, cols[3])
        p.dot(x - 1, y - 1, '#ffffff')
    return p.im


OOZE, SLOP = ['#22433f', '#34674e', '#528858', '#8fb87a'], ['#4a2e2c', '#6a4434', '#84583e', '#a87a52']


def wheel(p, cx, cy, r, squash=1.0):
    p.disc(cx, cy, r, r * squash, WOOD[0])
    p.disc(cx, cy, r - 1.2, (r - 1.2) * squash, WOOD[3])
    p.disc(cx, cy, r - 3, (r - 3) * squash, '#241828')
    for i in range(4):
        a = i * math.pi / 4 + 0.2
        p.line(cx - math.cos(a) * (r - 2), cy - math.sin(a) * (r - 2) * squash, cx + math.cos(a) * (r - 2), cy + math.sin(a) * (r - 2) * squash, WOOD[3])
    p.disc(cx, cy, 2.4, 2.4 * squash, WOOD[4])


def wagon(seed=0):
    """A farmer's wagon on its side, its load spilt."""
    p = Pad(86, 60)
    wheel(p, 62, 14, 12)
    for j in range(24):                                                                  # its bed, seen from below
        for i in range(56):
            x, y = 8 + i + j * 0.25, 18 + j
            p.dot(x, y, WOOD[1 if j % 6 == 0 else 4 if j % 6 == 1 else 3 if (i * 5 + j) % 23 else 2])
    for i in (10, 34, 58):
        p.line(i, 18, i + 6, 42, WOOD[1], 3)
        p.line(i, 18, i + 6, 42, WOOD[4], 1)
    wheel(p, 22, 38, 12)
    p.line(66, 30, 84, 44, WOOD[3], 3)                                                   # the shaft
    p.line(66, 32, 84, 46, WOOD[1], 1)
    im = ink(p.im)
    q = Pad(im.width, im.height + 12)
    q.im.alpha_composite(im)
    for i, (x, y) in enumerate(((44, 37), (52, 41), (36, 44), (60, 38), (59, 46), (46, 48), (28, 47))):
        turnip(q, x, y)
    return trim(q.im)


def turnip(p, x, y):
    p.im.alpha_composite(grid(['..g.g..', '.glgg..', '..kkk..', '.kvVvk.', '.kwvvk.', '.kwwwk.', '..kwk..', '...k...'], {'g': '#4c9a3e', 'l': '#8ed04a', 'k': LINE, 'v': '#c05a9a', 'V': '#e89ac4', 'w': '#f6ecdc'}), (int(x), int(y)))


def tomb(seed=0):
    """A grave that stands open: its slab is pushed aside, and a pale light comes up out of it."""
    p = Pad(50, 42)
    for y in range(16):                                                                  # the headstone,
        half = 9 if y > 4 else (5, 7, 8, 8, 9)[y]
        p.box(19 - half, y, 19 + half, y + 1, STONE[4 if y < 3 else 3])
        p.box(19 + half - 3, y, 19 + half, y + 1, STONE[2])
        p.dot(19 - half, y, STONE[5])
    for x, y in ((15, 6), (16, 7), (17, 8), (22, 5), (22, 6), (21, 7), (18, 11), (19, 11)):
        p.dot(x + seed % 2, y, STONE[1])
    p.box(3, 14, 37, 37, STONE[4])                                                       # the kerb round the hole, seen from the south
    p.box(3, 31, 37, 37, STONE[2])
    p.box(3, 14, 37, 15, STONE[5])
    for x in (11, 20, 30):
        p.box(x, 31, x + 1, 37, STONE[1])
    p.box(7, 18, 33, 30, '#110c1e')
    for y in range(22, 30):
        p.box(9 + (29 - y) // 2, y, 31 - (29 - y) // 2, y + 1, NIGHT[min(4, (y - 20) // 2)])
    for j in range(17):                                                                  # the slab
        x = 30 + j // 3
        p.box(x - 1, 20 + j, x + 15, 21 + j, LINE)
        p.box(x, 20 + j, x + 14, 21 + j, STONE[5 if j < 2 else 4 if j < 13 else 2])
    for x, y in ((36, 25), (37, 26), (38, 26), (39, 27), (35, 31), (36, 32)):
        p.dot(x, y, STONE[2])
    return ink(p.im)


def thorns(seed=0):
    """An arch of thorns, and it is dark in there."""
    left, right, top = F.bush(30 + seed, THORN, 0.86), F.bush(40 + seed, THORN, 0.8), F.bush(50 + seed, THORN, 0.92)
    w, h = left.width + right.width + 14, 54
    p = Pad(w, h)
    p.im.alpha_composite(top, ((w - top.width) // 2, 0))
    m = left.width + 7
    p.disc(m, 36, 15, 17, LINE)
    p.disc(m, 38, 13, 16, '#130d1e')
    p.im.alpha_composite(left, (0, h - left.height - 1))
    p.im.alpha_composite(right, (w - right.width, h - right.height))
    return trim(p.im)


def straw(seed=0):
    """Bales put together to a cave, as children do it. But no child lives in there."""
    from maps.life import hay
    bale = hay()
    p = Pad(76, 50)
    p.box(22, 16, 54, 49, '#1b1420')
    p.im.alpha_composite(bale.crop((6, 0, 36, 26)), (0, 23))
    p.im.alpha_composite(bale.crop((0, 0, 30, 26)), (46, 24))
    p.im.alpha_composite(bale, (20 + seed % 3 - 1, 4))
    for x in (0, 75):
        p.box(x, 24, x + 1, 49, LINE)
    for i in range(9):
        p.box(28 + (i * 7) % 20, 46 + i % 3, 31 + (i * 7) % 20, 47 + i % 3, STRAW[2 + i % 3])
    return ink(p.im)


def mine():
    """The mouth of the old mine: a frame of beams in a heap of rock, and it is dark in there."""
    rock = F.boulder(77, 112, 78)
    p = Pad(rock.width, rock.height + 4)
    p.im.alpha_composite(rock)
    w, h = p.w, rock.height
    x0, x1, y0 = w // 2 - 27, w // 2 + 27, h - 54
    p.box(x0 + 4, y0 + 6, x1 - 4, h + 1, '#150e1a')
    p.box(x0 + 10, y0 + 14, x1 - 10, h + 1, '#0c0812')
    for x in (x0, x1 - 9):
        p.box(x - 1, y0 - 1, x + 10, h + 2, LINE)
        for i, c in enumerate((4, 5, 4, 4, 3, 3, 2, 2, 1)):
            for y in range(y0, h + 1):
                p.dot(x + i, y, BARK[max(1, c - (1 if (y * 3 + i * 5) % 17 == 0 else 0))])
    p.box(x0 - 7, y0 - 9, x1 + 7, y0 + 4, LINE)
    for y in range(11):
        for x in range(x0 - 6, x1 + 6):
            p.dot(x, y0 - 8 + y, BARK[5 if y == 0 else 4 if y < 4 else 3 if y < 8 else 2] if (x * 3 + y * 7) % 19 else BARK[2])
    for x in (x0 + 2, x1 - 5):
        p.box(x, y0 - 4, x + 3, y0 - 1, IRON[3])
    for s, x in ((1, x0 + 9), (-1, x1 - 10)):                                            # braces
        for i in range(11):
            for t in range(3):
                p.dot(x + s * i, y0 + 14 - i + t, BARK[4 - t])
    lantern(p, w // 2 - 4, y0 + 5, True)
    return trim(p.im)


def rails(long):
    """Rails that run down the picture, for the ground."""
    p = Pad(30, long)
    for y in range(2, long, 9):
        p.box(1, y, 29, y + 5, LINE)
        p.box(2, y, 28, y + 4, WOOD[2])
        p.box(2, y, 28, y + 1, WOOD[4])
    for x in (6, 21):
        p.box(x - 1, 0, x + 4, long, LINE)
        p.box(x, 0, x + 1, long, IRON[4])
        p.box(x + 1, 0, x + 3, long, IRON[2])
    return p.im


def drum(seed=0):
    p = Pad(38, 34)
    for y in range(9, 32):
        half = 15.5 - ((y - 20) / 13) ** 2 * 2.5
        for x in range(int(19 - half), int(19 + half)):
            u = (x - 19) / half
            p.dot(x, y, [WOOD[1], WOOD[2], WOOD[3], WOOD[4]][3 if u < -0.45 else 2 if u < 0.15 else 1 if u < 0.7 else 0] if not 17 < y < 24 else NIGHT[3 if u < -0.3 else 2 if u < 0.5 else 1])
    for i in range(5):
        p.line(6 + i * 6, 12, 9 + i * 6, 29, '#e6d2a8')
        p.line(9 + i * 6, 29, 12 + i * 6, 12, '#a8885c')
    p.disc(19, 9, 16, 6.5, '#a8885c')
    p.disc(19, 8, 15, 5.5, '#f0e0ba')
    p.disc(16, 7, 8, 2.6, '#fff6e0')
    for j, r in enumerate(MOON):
        for i, c in enumerate(r):
            if c == 'x' and j % 2 == 0:
                p.box(15 + i * 2, 5 + j, 17 + i * 2, 6 + j, NIGHT[2])
    return ink(p.im)


def altar():
    """A slab on two stones, with candles that burn violet."""
    p = Pad(70, 46)
    for x in (10, 46):
        for y in range(24, 44):
            for i in range(14):
                p.dot(x + i, y, STONE[4 if i < 4 else 3 if i < 10 else 2] if (i * 3 + y * 5) % 17 else STONE[1])
    for y in range(14, 27):
        for x in range(2, 68):
            k = 5 if y < 16 else 4 if y < 20 else 3 if y == 20 else 2
            p.dot(x, y, STONE[k - (1 if (x * 7 + y * 3) % 29 < 2 else 0)])
    p.line(40, 14, 44, 20, STONE[1])
    p.line(44, 20, 42, 26, STONE[0])
    rag(p, 25, 21, 20, 16, 2)
    im = ink(p.im)
    q = Pad(im.width, im.height + 14)
    q.im.alpha_composite(im, (0, 14))
    for x, h in ((8, 9), (15, 6), (54, 10), (61, 6), (47, 5)):
        q.box(x - 1, 28 - h, x + 4, 29, LINE)
        q.box(x, 29 - h, x + 3, 28, '#e8dcf0')
        q.box(x + 2, 29 - h, x + 3, 28, '#b8a6d0')
        q.im.alpha_composite(grid(['.v.', '.V.', 'vwv', '.w.'], {'v': '#a070f0', 'V': '#d0a4ff', 'w': '#fdf4ff'}), (x, 24 - h))
    return trim(q.im)


def boat():
    """A fishing boat that was thrown ashore; its planks are stove in."""
    p = Pad(98, 60)
    for x in range(98):
        u = (x - 48) / 48
        if abs(u) > 1:
            continue
        top, foot = 24 - 12 * abs(u) ** 2.4, 44 - 13 * abs(u) ** 2.2
        for y in range(int(top), int(foot) + 1):
            t = (y - top) / max(1, foot - top)
            k = 4 if t < 0.12 else 3 if t < 0.4 else 2 if t < 0.8 else 1
            if int(t * 4) != int((y + 1 - top) / max(1, foot - top) * 4):
                k = max(0, k - 2)
            p.dot(x, y, WOOD[k])
        for y in range(int(top) + 1, int(top + 7 * (1 - u * u)) + 1):
            p.dot(x, y, '#3a2432' if y < top + 5 * (1 - u * u) else WOOD[1])
    for x, y, r in ((62, 33, 8), (70, 30, 5)):                                           # the hole
        p.disc(x, y, r, r * 0.75, '#1c1222')
    for x0, y0, x1, y1 in ((55, 29, 60, 35), (64, 27, 62, 34), (70, 33, 66, 37)):
        p.line(x0, y0, x1, y1, WOOD[4], 2)
    p.line(36, 27, 23, 1, WOOD[3], 3)                                                    # the mast, broken
    p.line(39, 27, 26, 1, WOOD[1], 1)
    rag(p, 25, 4, 15, 15, 1)
    im = ink(p.im)
    return im


def watchtower(seed=0):
    """A platform on four legs, a rail of spears, a roof of the Night's cloth."""
    p = Pad(66, 116)
    for x in (12, 46):                                                                   # the back legs
        p.box(x, 48, x + 4, 100, WOOD[1])
    p.line(14, 98, 48, 60, WOOD[1], 3)
    p.line(48, 98, 14, 60, WOOD[1], 3)
    for x in (6, 53):                                                                    # the front legs
        trunk(p, x, 114, 68, 7, seed + x, 0)
    p.line(10, 110, 55, 66, WOOD[3], 4)
    p.line(10, 113, 55, 69, WOOD[1], 1)
    for y in range(66, 112, 7):                                                          # the ladder
        p.box(27, y, 39, y + 2, WOOD[4])
    for x in (26, 38):
        p.box(x, 56, x + 2, 114, WOOD[2])
    p.box(1, 48, 65, 58, WOOD[2])                                                        # the platform
    p.box(1, 48, 65, 51, WOOD[4])
    for x in range(2, 64, 8):
        p.box(x, 51, x + 1, 58, WOOD[0])
    for x in (5, 57):
        p.box(x, 18, x + 4, 48, WOOD[3])
        p.box(x + 3, 18, x + 4, 48, WOOD[1])
    for i in range(9):                                                                   # its rail
        x = 3 + i * 7
        p.box(x, 32, x + 4, 48, BARK[3])
        p.box(x + 3, 32, x + 4, 48, BARK[1])
        p.dot(x + 1, 30, BARK[5])
        p.box(x, 31, x + 3, 32, BARK[5])
    p.box(1, 38, 65, 40, '#d8b478')
    for y in range(20):                                                                  # the roof
        half = 6 + y * 1.4
        for x in range(int(33 - half), int(33 + half) + 1):
            u = (x - 33) / half
            f = math.sin(u * 9)
            p.dot(x, 2 + y, NIGHT[4 if u < -0.55 and y < 14 else 3 if f > 0 and u < 0.35 else 2 if u < 0.7 else 1])
    rag(p, 1, 21, 64, 8, seed + 1)
    p.box(32, 0, 35, 4, WOOD[4])
    return ink(p.im)


def bed(seed=0):
    """Straw and a blanket: one of them sleeps here."""
    p = Pad(40, 24)
    rng = np.random.default_rng(seed)
    p.disc(20, 13, 18, 9, STRAW[1])
    for i in range(90):
        a, r = rng.uniform(0, 6.28), math.sqrt(rng.random())
        x, y = 20 + math.cos(a) * r * 17, 13 + math.sin(a) * r * 8.5
        p.line(x - 2, y, x + 2, y + rng.integers(-1, 2), STRAW[int(rng.integers(1, 5))])
    for x in range(20, 35):
        for y in range(7, 19):
            if ((x - 20) / 18) ** 2 + ((y - 13) / 8) ** 2 < 1:
                p.dot(x, y, NIGHT[3 if (x + y) % 9 < 4 else 2])
    return ink(p.im)


def pot():
    """A pot on three legs over the coals; what cooks in it is violet, too."""
    p = Pad(34, 40)
    for x0, x1 in ((17, 3), (17, 30), (17, 17)):
        p.line(x0, 3, x1, 37, BARK[3], 2)
    p.line(17, 4, 17, 14, IRON[1])
    p.disc(17, 23, 9.5, 8.5, IRON[1])
    p.disc(15, 22, 7, 6.5, IRON[2])
    p.disc(13, 20, 3, 2.6, IRON[3])
    p.disc(17, 16, 9, 3.2, IRON[0])
    p.disc(17, 16, 7.4, 2.2, '#8a5ae0')
    p.box(13, 15, 16, 16, '#d8b4ff')
    p.box(6, 34, 28, 37, '#3c2430')
    for x in range(7, 27, 3):
        p.dot(x, 34, '#a070f0')
    return ink(p.im)


def woodpile(seed=0):
    p = Pad(46, 30)
    for j, n in enumerate((5, 4, 3)):
        for i in range(n):
            x, y = 6 + j * 4.5 + i * 9, 24 - j * 7
            p.disc(x, y, 4.6, 4.4, BARK[2])
            p.disc(x - 0.4, y - 0.4, 3.6, 3.4, BARK[4])
            p.disc(x - 0.4, y - 0.4, 2, 1.9, BARK[5])
            p.dot(x - 0.5, y - 0.5, BARK[3])
    return ink(p.im)


def rack(seed=0):
    """Spears and blades of the hollow knights."""
    p = Pad(48, 46)
    for x in (4, 40):
        p.box(x, 14, x + 4, 44, WOOD[3])
        p.box(x + 3, 14, x + 4, 44, WOOD[1])
    for y in (20, 34):
        p.box(2, y, 46, y + 3, WOOD[4])
        p.box(2, y + 2, 46, y + 3, WOOD[1])
    for i, x in enumerate((11, 18, 25, 32)):
        top = (2, 6, 3, 8)[i]
        p.box(x, top + 8, x + 2, 42, BARK[4 if i % 2 else 3])
        for j in range(9):
            half = min(j, 9 - j) * 0.6 if i % 2 == 0 else (1.5 if j < 7 else 2.6)
            p.box(int(x + 1 - half), top + j, int(x + 1 + half) + 1, top + j + 1, IRON[4 if j < 5 else 3])
    return ink(p.im)


def charred():
    """What is left of the farmhouse: black posts, a beam that still glows."""
    B = ['#1a1420', '#2c2230', '#443642', '#5e4c56', '#7c6870']
    p = Pad(112, 84)

    def beam(x0, y0, x1, y1, w=6):
        n = int(max(abs(x1 - x0), abs(y1 - y0)))
        for i in range(n + 1):
            x, y = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n
            up = abs(y1 - y0) > abs(x1 - x0)
            for k in range(w):
                c = B[4 if k == 0 else 3 if k < 2 else 2 if k < w - 1 else 1]
                if (i * 5 + k * 3) % 17 < 2:
                    c = B[0]
                p.dot(x + (k if up else 0), y + (0 if up else k), c)
    beam(12, 80, 12, 22, 7)
    beam(94, 80, 94, 34, 7)
    beam(52, 78, 52, 8, 7)
    beam(10, 24, 58, 6, 6)
    beam(55, 8, 98, 36, 6)
    beam(24, 78, 78, 50, 6)
    beam(66, 80, 104, 62, 6)
    beam(16, 46, 50, 40, 4)
    for x, y in ((30, 74), (33, 73), (58, 60), (62, 58), (80, 73), (84, 71), (70, 53), (54, 40), (96, 50)):
        p.box(x, y, x + 3, y + 1, '#ffb050')
        p.box(x, y + 1, x + 2, y + 2, '#e05a2c')
    return ink(p.im)


def sawbench():
    """The saw of the old mill, its blade still in a log."""
    p = Pad(76, 46)
    for x in (6, 62):
        p.box(x, 26, x + 6, 44, WOOD[2])
        p.box(x + 5, 26, x + 6, 44, WOOD[1])
    p.box(1, 22, 75, 29, WOOD[3])
    p.box(1, 22, 75, 24, WOOD[4])
    p.box(1, 28, 75, 29, WOOD[1])
    for y in range(11):                                                                  # the log
        for x in range(4, 60):
            p.dot(x, 12 + y, BARK[4 if y < 3 else 3 if y < 7 else 2] if (x * 3 + y * 5) % 17 else BARK[1])
    p.disc(60, 17, 3.5, 5.5, BARK[3])
    p.disc(60, 17, 2.4, 4, BARK[5])
    for y in range(24):                                                                  # the blade
        for x in range(26):
            r, a = math.hypot(x - 12.5, y - 13), math.atan2(y - 13, x - 12.5)
            if r < 11 + (1.6 if int(a * 5) % 2 else 0) and y < 14:
                p.dot(24 + x, 2 + y, IRON[4 if x < 9 else 3 if r < 9 else 2])
    p.box(35, 13, 39, 16, IRON[1])
    return ink(p.im)


def sacks(seed=0):
    """Flour or grain, one of them torn."""
    p = Pad(44, 32)
    for x, y, r in ((12, 20, 9), (31, 21, 9), (21, 13, 9)):
        p.disc(x, y, r, r * 1.05, '#9a7a54')
        p.disc(x - 1, y - 1, r - 1.6, r - 1.2, '#cdae7c')
        p.disc(x - 3, y - 4, r * 0.42, r * 0.42, '#e8d2a0')
        p.box(x - 2, int(y - r - 2), x + 3, int(y - r + 1), '#8a6440')
    for i in range(9):
        p.box(30 + i, 29 - i % 2, 33 + i, 31, '#fff6e0')
    return ink(p.im)


def candle(seed=0):
    """On the ground, burning violet."""
    h = (9, 6, 12)[seed % 3]
    p = Pad(9, 22)
    p.box(2, 20 - h, 7, 20, '#e8dcf0')
    p.box(5, 20 - h, 7, 20, '#b8a6d0')
    p.box(1, 18, 8, 20, '#d4c4e4')
    im = ink(p.im)
    q = Pad(im.width, im.height + 6)
    q.im.alpha_composite(im, (0, 6))
    q.im.alpha_composite(grid(['..v..', '.vVv.', '.VwV.', '.vwV.', '..w..'], {'v': '#a070f0', 'V': '#d0a4ff', 'w': '#fdf4ff'}), (im.width // 2 - 2, 1))
    return trim(q.im)


def rune(rx=58, ry=36):
    """A circle that the Night's folk have burnt into the ground, with its sign in the middle."""
    w, h = rx * 2 + 4, ry * 2 + 4
    p = Pad(w, h)
    for y in range(h):
        for x in range(w):
            u, v = (x - w / 2 + 0.5) / rx, (y - h / 2 + 0.5) / ry
            r, a = math.hypot(u, v), math.atan2(v, u)
            if 0.90 < r < 1 or 0.70 < r < 0.75 or (0.75 <= r <= 0.90 and int((a + math.pi) / math.tau * 16) % 2 == 0 and abs(r - 0.825) < 0.028):
                p.dot(x, y, '#9a72d8' if v < 0 else '#7a52bc')
    for j, r in enumerate(MOON):
        for i, c in enumerate(r):
            if c == 'x':
                p.box(int(w / 2 - 12 + i * 5), int(h / 2 - 10 + j * 4), int(w / 2 - 7 + i * 5), int(h / 2 - 6 + j * 4), '#9a72d8')
    return p.im


def basket(seed=0):
    """What was meant for the market: a basket of apples or eggs."""
    p = Pad(28, 24)
    for i, (x, y) in enumerate(((7, 8), (13, 6), (19, 8), (10, 10), (16, 10))):
        c = ('#d0524a', '#ff9a7c') if seed % 2 else ('#f0e4cc', '#ffffff')
        p.disc(x, y, 3.4, 3.2, c[0])
        p.dot(x - 1, y - 1, c[1])
    for y in range(10, 22):
        half = 12 - (y - 10) * 0.25
        for x in range(int(14 - half), int(14 + half)):
            p.dot(x, y, STRAW[1] if (x // 3 + y // 2) % 2 else STRAW[3] if x < 14 else STRAW[2])
    p.box(2, 10, 26, 12, STRAW[4])
    return ink(p.im)


def feather(seed=0, cols=('#fdf8f0', '#c8c0d8', '#8e86a8')):
    """Lies on the ground."""
    p = Pad(14, 9)
    for i in range(12):
        w = 2 if 2 < i < 9 else 1
        y = 6 - i * 0.4
        for k in range(-w, w + 1):
            p.dot(1 + i, y + k, cols[0] if k < 0 else cols[1] if k else cols[2])
    im = p.im
    return im if seed % 2 else im.transpose(Image.FLIP_LEFT_RIGHT)


def claws(seed=0):
    """Four strokes that something tore into the ground."""
    p = Pad(34, 20)
    for i in range(4):
        x = 5 + i * 7
        p.line(x + 5, 2 + i % 2, x - 2, 16 - i % 2, '#7a4426', 2)
        p.line(x + 6, 2 + i % 2, x - 1, 16 - i % 2, '#dea448', 1)
    return p.im


# ---- what moves there (for life.png)

def fire(n=8, warm=False):
    """The Night's fire: it burns violet, with sparks that rise from it, in a ring of stones. `warm`: the same one when its camp is free."""
    C = ['#b8401e', '#e8702a', '#ffa63c', '#ffd86a', '#fffbe0'] if warm else ['#4a2690', '#7a48d8', '#aa78f6', '#d8b0ff', '#fdf2ff']
    got = []
    for f in range(n):
        p = Pad(40, 66)
        for i in range(7):                                                               # sparks
            t = ((f / n) + i * 0.37) % 1
            x, y = 20 + math.sin(i * 2.1 + t * 5) * (4 + 7 * t), 40 - 38 * t
            if t < 0.92:
                p.box(int(x), int(y), int(x) + (2 if t < 0.35 else 1), int(y) + (2 if t < 0.35 else 1), C[4 if t < 0.3 else 3 if t < 0.6 else 2])
        for c, wide, high, ph in ((0, 12.5, 33, 0), (1, 10.5, 29, 0.9), (2, 8, 22, 1.9), (3, 5.4, 15, 2.8), (4, 3, 8, 3.6)):   # tongues, one before the other
            for x in range(-13, 14):
                w = f / n * math.tau
                u = x / wide
                if abs(u) >= 1:
                    continue
                tongue = 0.62 + 0.38 * math.sin(x * 0.62 + w + ph) * math.cos(x * 0.21 - w + ph)
                h = high * (1 - abs(u) ** 1.7) * tongue
                lean = math.sin(w + ph) * 1.6
                for y in range(int(h) + 1):
                    p.dot(20 + x + lean * (y / 30) ** 1.2 * 2.2, 56 - y, C[c])
        for i in range(9):                                                               # the stones and the logs in them
            a = math.pi * (i / 8) if i < 9 else 0
            x, y = 20 - math.cos(a) * 15, 57 + math.sin(a) * 4.5
            p.disc(x, y, 3.8, 3, LINE)
            p.disc(x, y - 0.4, 2.8, 2.1, STONE[3])
            p.dot(x - 1, y - 1.4, C[3])
        got.append(p.im)
    return got


def banner(n=8):
    """The Night's banner on its pole: torn, long, and never still."""
    got = []
    for f in range(n):
        p = Pad(38, 66)
        for y in range(3, 65):
            for i, c in enumerate((WOOD[4], WOOD[3], WOOD[1])):
                p.dot(5 + i, y, c)
        p.box(2, 6, 34, 8, WOOD[4])
        p.box(2, 8, 34, 9, WOOD[1])
        p.dot(6, 1, IRON[4])
        p.box(5, 2, 8, 4, IRON[3])
        for i in range(22):
            x0 = 11 + i
            end = 40 - abs(i - 10.5) * -0.5 - (i * 7 % 5) - (9 if 8 < i < 13 else 0)
            for j in range(int(end)):
                t = j / 40
                sway = math.sin(f / n * math.tau - t * 4.2 + i * 0.12) * 3.4 * t
                fold = math.sin(i * 0.75 + f / n * math.tau - t * 3)
                k = 3 if fold > 0.45 else 2 if fold > -0.55 else 1
                p.dot(x0 + sway, 9 + j, NIGHT[k])
        f2 = math.sin(f / n * math.tau - 0.4 * 4.2) * 1.4
        for j, r in enumerate(MOON):
            for i, c in enumerate(r):
                if c == 'x':
                    p.box(int(15 + i * 3 + f2), 14 + j * 3, int(18 + i * 3 + f2), 17 + j * 3, '#e8d8ff')
        got.append(ink_all(p.im))
    return got


def ink_all(im):
    a = np.array(im)
    s = a[..., 3] > 0
    near = np.zeros_like(s)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        near |= np.roll(s, (dy, dx), (0, 1))
    a[near & ~s] = (*rgb(LINE), 255)
    return Image.fromarray(a, 'RGBA').copy()


SHEETS = {'gloomfire': (fire, 90), 'campfire': (lambda: fire(8, True), 90), 'banner-night': (banner, 130), 'crow-fly': (lambda: [grid(g, CROW) for g in (CROWFLY[0], CROWFLY[1], CROWFLY[2], CROWFLY[1])], 120),
          'crow': (lambda: [grid(CROWS[i], CROW) for i in (0, 0, 1, 0, 1, 1)], 420)}
