"""What the shadows' camps are made of, drawn for this game: palisades, stakes, gates, torn tents, cages with light in them, roosts, burrows,
a wash tub, a wreck, a mine's mouth, drums, altars, a watchtower. Light from the top left, a dark plum line round everything, violet for all that is the Night's; warm is only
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
    """A trunk with notches cut into it and violet bands round it."""
    p = Pad(22, 58)
    trunk(p, 4, 56, 52, 14, seed, 3)
    for y, c in ((13, NIGHT[3]), (14, NIGHT[2]), (30, NIGHT[3]), (31, NIGHT[2]), (46, NIGHT[3]), (47, NIGHT[1])):
        p.box(4, y, 18, y + 1, c)
    for k in range(3):                                                                   # notches, in rows
        p.line(6 + k * 4, 24, 9 + k * 4, 20, BARK[1])
        p.line(6 + k * 4, 25, 9 + k * 4, 21, BARK[5])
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
    """A dead tree with a nest in its fork, and in it what glitters: a spoon, coins."""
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
    def twigs(n, front):
        for i in range(n):                                                               # crosswise
            a = rng.uniform(0, math.pi) + (0 if front else math.pi)
            r = math.sqrt(rng.uniform(0.25 if front else 0.1, 1))
            x, y = cx + math.cos(a) * r * 20, cy + math.sin(a) * r * 6 - (math.cos(a) * r) ** 2 * 4
            d = rng.uniform(-0.5, 0.5)
            k = (2 if i < n * 0.4 else 3) + (1 if rng.random() < 0.3 else 0)
            q.line(x - 4, y - d * 4, x + 4, y + d * 4, [LINE, STRAW[0], STRAW[1], STRAW[2], STRAW[3]][k])
    twigs(80, False)
    q.disc(cx, cy - 3, 14, 3.4, STRAW[0])                                                # its hollow, and what glitters in there: a spoon, coins. The near rim lies before them
    for x, y, w, h, c, lit in ((-6, -5, 3, 2, '#d9982c', '#ffe9a4'), (-1, -8, 2, 6, '#93a2d0', '#eef2ff'), (4, -4, 4, 2, '#c8702c', '#ffc860')):
        q.box(int(cx + x), int(cy + y), int(cx + x) + w, int(cy + y) + h, c)
        q.box(int(cx + x), int(cy + y), int(cx + x) + w - 1, int(cy + y) + 1, lit)
    twigs(90, True)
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


def tub(seed=0):
    """A wooden wash tub, full of suds."""
    p = Pad(36, 26)
    for y in range(8, 24):
        half = 15.5 - (y - 8) * 0.16
        for x in range(int(18 - half), int(18 + half)):
            u = (x - 18) / half
            c = WOOD[3 if u < -0.4 else 2 if u < 0.35 else 1]
            p.dot(x, y, WOOD[1] if (x + seed) % 5 == 0 else c)
    for y in (12, 20):                                                           # its hoops
        for x in range(4, 33):
            p.dot(x, y, NIGHT[2] if x > 22 else '#8c97b4' if x < 12 else '#626d8e') if p.im.getpixel((x, y))[3] else None
    p.disc(18, 8, 16, 6, WOOD[4])
    p.disc(18, 8, 14, 4.6, '#7fb2cc')
    for i, (x, y, r) in enumerate(((11, 6, 3.6), (17, 5, 4.4), (24, 7, 3.4), (20, 8, 3), (12, 9, 2.4))):
        p.disc(x, y, r, r * 0.8, '#d6eaf4')
        p.disc(x - 0.8, y - 0.8, r * 0.6, r * 0.5, '#ffffff')
    return ink(p.im)



def wheel(p, cx, cy, r, squash=1.0):
    p.disc(cx, cy, r, r * squash, WOOD[0])
    p.disc(cx, cy, r - 1.2, (r - 1.2) * squash, WOOD[3])
    p.disc(cx, cy, r - 3, (r - 3) * squash, '#241828')
    for i in range(4):
        a = i * math.pi / 4 + 0.2
        p.line(cx - math.cos(a) * (r - 2), cy - math.sin(a) * (r - 2) * squash, cx + math.cos(a) * (r - 2), cy + math.sin(a) * (r - 2) * squash, WOOD[3])
    p.disc(cx, cy, 2.4, 2.4 * squash, WOOD[4])


def wagon(seed=0):
    """A farmer's wagon on its side."""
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
    return trim(im)


def turnip(i=0):
    """It lies on the ground, with the shade that lies under it."""
    cols = {'g': '#4c8a3e', 'l': '#8cc050', 'k': '#4a2c44', 'v': '#a8608c', 'V': '#d294b4', 'w': '#f6ecec', 'q': '#d8c4d0'}
    im = grid([['..g..kkkk....', 'glg.kVVwwk...', '.lglvVwwwwkk.', 'glg.kvwwqqkkk', '..g..kkkk....'],
               ['....kkkk..g..', '...kwwVVk.glg', '.kkwwwwVvlgl.', 'kkkqqwwvk.glg', '....kkkk..g..'],
               ['.g..g..g.', 'glggl.lg.', '.glglgl..', '..kVVvk..', '.kVwwwvk.', '.kwwwqqk.', '..kqqqk..', '...kkk...']][i % 3], cols)
    p = Pad(im.width + 2, im.height + 3)
    d = np.zeros((p.h, p.w, 4), np.uint8)
    ys, xs = np.mgrid[0:p.h, 0:p.w]
    d[((xs + 0.5 - p.w / 2) / (p.w / 2 - 0.5)) ** 2 + ((ys + 0.5 - (p.h - 3)) / 2.6) ** 2 < 1] = (48, 44, 70, 92)
    p.im = Image.fromarray(d, 'RGBA').copy()
    p.im.alpha_composite(im, (1, 0))
    return p.im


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
    """A thicket of thorns with a way into it: two stems, twisted into an arch, and the trodden floor runs in under it. A violet rag hangs there, as at all their doors."""
    p = Pad(112, 84)
    m, foot = 56, 80
    put = lambda s, big, x, y: (lambda b: p.im.alpha_composite(b, (int(x - b.width / 2), int(y - b.height / 2))))(F.bush(s + seed, THORN, big))
    for s, big, x, y in ((50, 0.98, 34, 26), (60, 0.98, 79, 27), (70, 1.0, m, 18), (30, 1.0, 22, 48), (40, 1.0, 91, 49)):
        put(s, big, x, y)
    for y in range(34, foot):                                                            # inside
        for x in range(m - 14, m + 15):
            if y > 48 or ((x - m) / 14.5) ** 2 + ((y - 48) / 14) ** 2 < 1:
                floor = y > 64 and abs(x - m) < 7 + (y - 64) * 0.5
                p.dot(x, y, MUD[1 if y < 69 else 2 if y < 75 or (x * 3 + y) % 7 else 3] if floor else '#150f22' if y < 54 else '#1f1730' if y < 66 else '#2a2040')
    for s, big, x, y in ((80, 0.95, 24, 64), (90, 0.92, 89, 65)):
        put(s, big, x, y)
    stem = ['#2a1a2a', '#573c4a', '#7c5a62', '#a8857e']
    for k in (1, 0):                                                                     # the arch, of two stems that wind round each other
        for i in range(150):
            t = i / 149
            if t < 0.28 or t > 0.72:
                side, v = (-1, t / 0.28) if t < 0.28 else (1, (1 - t) / 0.28)
                x, y = m + side * (15.5 + math.sin(v * math.pi) * 1.5), foot - 1 - v * 31
            else:
                a = math.pi * (1 - (t - 0.28) / 0.44)
                x, y = m + math.cos(a) * 15.5, 48 - math.sin(a) * 14.5
            w = math.sin(t * 34 + k * math.pi) * 1.8
            p.disc(x + w, y + w * 0.4, 2.2, 2.2, stem[0])
            p.disc(x + w - 0.4, y + w * 0.4 - 0.4, 1.5, 1.5, stem[2 if (i // 5 + k) % 3 else 1])
            if i % 19 == 9 + k * 5:
                a = math.atan2(y - 52, x - m)
                for d in range(5):
                    p.dot(x + math.cos(a) * (2 + d), y + math.sin(a) * (2 + d) - d * 0.3, stem[1] if d < 2 else THORN[6])
    hang = Pad(10, 20)
    rag(hang, 1, 1, 7, 13, seed)
    p.im.alpha_composite(ink(hang.im), (m + (6 if seed % 2 else -14), 38))
    return trim(p.im)


def straw(seed=0):
    """Bales put together to a cave, as children do it, with a beam over its door and loose straw for a roof. But no child lives in there: a violet rag hangs at the door."""
    from maps.life import hay, HAY
    r = np.random.default_rng(700 + seed)
    p, brown = Pad(100, 74), '#43281f'
    for y in range(28, 70):                                                              # inside: dark under the roof, and the floor runs in from the light
        for x in range(36, 64):
            floor = y > 56 and abs(x - 50) < 8 + (y - 56) * 0.5
            p.dot(x, y, (HAY[0] if y < 60 else HAY[1] if y < 64 else HAY[2 + ((x * 5 + y * 3) % 7 < 3)]) if floor else '#1f1426' if y < 44 else '#2b1b28' if y < 54 else '#3a2526')
    for x, w, k in ((39, 2, 0), (59, 2, 1)):                                             # the straw of its walls, just inside
        p.box(x, 36, x + w, 60, brown if k else '#5c3a24')
    left, right = (hay(seed * 4 + i, 34) for i in (0, 1)), (hay(seed * 4 + i, 34) for i in (2, 3))
    for side, bales in ((-1, left), (1, right)):
        for i, b in enumerate(bales):
            p.im.alpha_composite(b, (50 + side * 28 - b.width // 2 + (side * 2 if i else 0), 70 - b.height - (17 if i else 0) - (seed + side) % 2 * i))
    for x in range(30, 71):                                                              # the beam
        for y in range(5):
            p.dot(x, 31 + y + (x - 50) // 16 * (1 if seed % 2 else -1), BARK[1 if y == 4 else 2 if y > 1 or x % 9 == 4 else 3])
    roof = Pad(100, 74)
    for y in range(6, 33):                                                               # (closed underneath)
        for x in range(100):
            if ((x - 50) / 42) ** 2 + ((y - 33) / 26) ** 2 < 1:
                roof.dot(x, y, HAY[3 if x < 44 else 2])
    for n in range(1500):                                                                # the roof: strands that lie down its slope
        a, q = r.uniform(math.pi, math.tau), math.sqrt(r.random())
        x, y = 50 + math.cos(a) * q * 42, 33 + math.sin(a) * q * 26
        slope = math.cos(a) * q * 0.75
        light = -math.cos(a) * 0.9 * q - math.sin(a) * q * 1.6 + r.uniform(-0.7, 0.7)
        long = r.uniform(3, 6)
        roof.line(x, y, x + long * (1 if slope > 0 else -1), y + long * abs(slope), HAY[max(1, min(5, int(2.2 + light)))])
    for x in range(7, 94):                                                               # and hang over its edge
        y = 32 - ((x - 50) / 44) ** 2 * 2
        for k in range(int(r.integers(1, 5)) + (2 if x % 7 == 0 else 0)):
            roof.dot(x + (k // 3) * (1 if x > 50 else -1), y + k, HAY[2 if k < 2 else 1])
    p.im.alpha_composite(ink_all(roof.im, brown))
    rag = Pad(12, 20)
    for y in range(14 + seed % 3):
        for x in range(8):
            if y < 11 + (x * 3 + seed) % 5:
                rag.dot(2 + x + (y > 7) * (seed % 2), 1 + y, NIGHT[1 if y < 2 or x > 5 else 3 if x in (1, 2) else 2])
    p.im.alpha_composite(ink(rag.im), (31 if seed % 2 else 59, 34))
    for i in range(16):                                                                  # what they tread out of it
        x, y = 50 + r.normal(0, 11), 68 + r.uniform(0, 4)
        p.line(x - 2, y, x + 2, y + r.integers(-1, 2), HAY[int(r.integers(1, 4))])
    return trim(p.im)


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
    """Logs in a stack, their ends to us; one sees along the backs of the upper ones."""
    p = Pad(58, 46)
    long = 12
    for j, n in enumerate((5, 4, 3)):
        for i in range(n):                                                               # their backs run away from us
            x, y = 9 + j * 5 + i * 10, 38 - j * 8
            for k in range(-5, 6):
                for d in range(long):
                    tone = 4 if k in (-3, -2) else 3 if k < 2 else 2 if k < 5 else 1
                    p.dot(x + k, y - 4 - d, BARK[max(1, tone - ((k * 7 + d * 3 + i * 5) % 13 == 0) - (d > long - 3))])
        for i in range(n):                                                               # and their ends
            x, y = 9 + j * 5 + i * 10, 38 - j * 8
            p.disc(x, y, 5.4, 5.2, LINE)
            p.disc(x, y, 4.9, 4.7, BARK[2])
            p.disc(x, y, 4.0, 3.8, BARK[4])
            p.disc(x - 0.3, y - 0.3, 3.0, 2.8, BARK[5])
            p.disc(x, y, 1.8, 1.6, BARK[4])
            p.dot(x, y, BARK[2])
            if (i * 3 + j + seed) % 4 == 0:
                p.line(x, y, x + 3, y - 2, BARK[2])
    return ink(p.im)


def log(i=0):
    """A trunk that lies there, with a stub, a cut end that one sees into, and some moss."""
    long, r, tilt = (50, 42, 46)[i % 3], 6, (0, 5, -5)[i % 3]
    p = Pad(long + 18, 34)
    rng = np.random.default_rng(300 + i)
    streak = rng.integers(0, 9, 400)
    x0, y0 = 8, 17 - tilt / 2
    if i % 3 != 1:                                                                       # a stub of a branch
        for k in range(5):
            for d in range(7):
                p.dot(x0 + long * 0.42 + k + d * 0.5, y0 - r - 5 + d, BARK[4 if k == 1 else 3 if k < 3 else 2])
    for t in range(long):
        for k in range(-r, r + 1):
            v = k / r
            tone = 4 if -0.75 < v < -0.3 else 3 if v < 0.25 else 2 if v < 0.75 else 1
            if streak[(t // 6 * 7 + (k + r) * 13) % 400] == 0 or streak[(t + (k + r) * 31) % 400] == 1:
                tone = max(1, tone - 1)
            edge = r * (1 - (1 - min(1, t / 3)) ** 2 * 0.5)                              # the far end is round
            if abs(k) <= edge:
                p.dot(x0 + t, y0 + tilt * t / long + k, BARK[tone])
    for t in range(6, long - 8):                                                         # moss on its back
        n = 1 + (streak[(t // 5) * 3 % 400] > 4) + (streak[(t // 5) * 3 % 400] > 6)
        if streak[(t // 9) * 11 % 400] > 3:
            for k in range(n):
                p.dot(x0 + t, y0 + tilt * t / long - r + k, F.LEAF[5 if k == 0 else 4 if k == 1 else 3])
    x, y = x0 + long, y0 + tilt
    p.disc(x, y, 4.2, r + 0.6, LINE)
    p.disc(x, y, 3.6, r, BARK[2])
    p.disc(x, y, 2.9, r - 1, BARK[5])
    p.disc(x, y, 1.9, r - 2.6, BARK[4])
    p.disc(x, y, 0.9, r - 4.2, BARK[2])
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
    """The saw of the old mill, its blade still in a log. One looks down on the table: its top is as deep as it is, its hind legs stand further back."""
    p = Pad(94, 64)
    for x in (16, 72):                                                                   # the hind legs, in the shade of the table
        p.box(x, 38, x + 5, 53, WOOD[1])
        p.box(x, 38, x + 1, 53, WOOD[2])
    p.box(16, 46, 77, 49, WOOD[1])
    for y in range(21, 40):                                                              # its top: four planks
        for x in range(3, 91):
            n = (y - 21) * 4 // 19
            seam = (y - 21) * 4 // 19 != (y - 20) * 4 // 19
            p.dot(x, y, WOOD[1 if seam or (x == 30 + n * 17 % 50) else 4 if (x * 5 + y * 11 + n * 7) % 23 else 3])
    p.box(3, 40, 91, 45, WOOD[2])                                                        # its edge
    p.box(3, 40, 91, 41, WOOD[3])
    p.box(3, 44, 91, 45, WOOD[1])
    for x in (6, 81):                                                                    # the legs before it
        p.box(x, 45, x + 7, 62, WOOD[2])
        p.box(x, 45, x + 2, 62, WOOD[3])
        p.box(x + 6, 45, x + 7, 62, WOOD[1])
    r, x0, x1, y0 = 7, 9, 68, 25
    for x in range(x0, x1 + 3):                                                          # what the log throws on the table
        p.dot(x, y0 + r + 1, WOOD[1])
        p.dot(x + 1, y0 + r + 2, WOOD[2])

    def wood(a, b):
        for k in range(a, b):
            for x in range(x0, x1):
                v = k / r
                tone = 4 if -0.75 < v < -0.3 else 3 if v < 0.25 else 2 if v < 0.75 else 1
                p.dot(x, y0 + k, BARK[tone - ((x // 5 * 3 + k * 5) % 11 == 0 and tone > 1)])
    wood(-r, 0)
    for y in range(16):                                                                  # the blade stands in its cut: its lower half is in the wood
        for x in range(32):
            d, a = math.hypot(x - 15.5, y - 15.5), math.atan2(y - 15.5, x - 15.5)
            if d < 13 + (2 if int((a + math.pi) * 6) % 2 else 0):
                p.dot(24 + x, 8 + y, IRON[1 if d < 2.4 else 4 if x - y < 1 and d < 12 else 3 if d < 12 else 2])
    p.box(23, y0 - 1, 57, y0, '#2e1a22')
    wood(0, r + 1)
    p.disc(x1, y0, 4, r + 0.6, LINE)
    p.disc(x1, y0, 3.4, r, BARK[2])
    p.disc(x1, y0, 2.7, r - 1, BARK[5])
    p.disc(x1, y0, 1.5, r - 3, BARK[4])
    for x, y in ((28, 36), (33, 37), (39, 36), (45, 37), (50, 35), (36, 38), (42, 35)):  # sawdust
        p.box(x, y, x + 3, y + 1, '#f2d9a0')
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





def turned(p, cx, rings, skin, squash=0.38):
    """Something round that stands, seen from above at a slant, as everything here is. `rings`: [(y, half its width)] from its rim down to its foot; one sees the front half of
    each. `skin(t, u)`: its colour, t from the rim (0) to the foot (1), u from the left (-1) to the right (1)."""
    for i, (y, r) in enumerate(rings):
        for k in range(-round(r), round(r) + 1):
            u = max(-1.0, min(1.0, k / r))
            c = skin(i / max(1, len(rings) - 1), u)
            for n in (0, 1):
                p.dot(cx + k, y + r * squash * math.sqrt(1 - u * u) + n, c)


def basket(seed=0):
    """What was meant for the market: a round basket of apples or eggs, one looks into it from above."""
    p = Pad(34, 30)
    p.disc(16.5, 10, 14, 5.6, STRAW[1])                                                  # the rim behind, and the dark in it
    p.disc(16.5, 9.4, 14, 5.6, STRAW[3])
    p.disc(16.5, 10.2, 12, 4.4, '#3f2620')
    dark, skin, shine = ('#8e2c38', '#d0524a', '#ff9a7c') if seed % 2 else ('#b49a78', '#f0e4cc', '#ffffff')
    for x, y in ((-6, -2), (0, -3.4), (6, -2), (-9, 0.4), (-3, -0.4), (3, -0.6), (9, 0.4), (-6, 2.4), (0, 2.8), (6, 2.4)):
        p.disc(16.5 + x, 9 + y, 3.7, 3.4, dark)
        p.disc(16.5 + x, 8.6 + y, 2.9, 2.6, skin)
        p.dot(15.6 + x, 7.4 + y, shine)
        p.dot(16.6 + x, 7.4 + y, shine)

    def weave(t, u):
        over = (int(t * 4.99) + int((math.asin(u) / math.pi + 0.5) * 9.99)) % 2
        return STRAW[max(0, (3 if u < 0.1 else 2) - (0 if over else 1) - (u > 0.72) - (t > 0.92))]
    turned(p, 16.5, [(11 + i, 13.6 - i * 0.34) for i in range(10)], weave)
    turned(p, 16.5, [(10 + i * 0.5, 14) for i in range(4)], lambda t, u: STRAW[(4 if t < 0.5 else 3) - (u > 0.45)])         # the rim before it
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
        got.append(ink_all(p.im))
    return got


def ink_all(im, c=LINE):
    a = np.array(im)
    s = a[..., 3] > 0
    near = np.zeros_like(s)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        near |= np.roll(s, (dy, dx), (0, 1))
    a[near & ~s] = (*rgb(c), 255)
    return Image.fromarray(a, 'RGBA').copy()


SHEETS = {'gloomfire': (fire, 90), 'campfire': (lambda: fire(8, True), 90), 'banner-night': (banner, 130), 'crow-fly': (lambda: [grid(g, CROW) for g in (CROWFLY[0], CROWFLY[1], CROWFLY[2], CROWFLY[1])], 120),
          'crow': (lambda: [grid(CROWS[i], CROW) for i in (0, 0, 1, 0, 1, 1)], 420)}
