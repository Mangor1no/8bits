"""What the shadows' camps are made of, drawn for this game: stakes, torn tents, cages with light in them, roosts, burrows,
a wash tub, a wreck, a mine's mouth, drums, altars, a watchtower. Light from the top left, a dark plum line round everything, violet for all that is the Night's; warm is only
what they took from people."""
import math

import numpy as np
from PIL import Image

from maps import flora as F
from maps.kit import makers, ramped, rgb, trim, vendor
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


def spikes(which='D_2', frame=5):
    """The pack's barricades, in our wood: D_2 a row of spears towards us, U_2 away from us, S_2 to the side, D_4 a wall between two posts (barricade)."""
    im = vendor('magic-and-traps', '2 Barricades', which + '.png')
    return trim(ramped(im.crop((frame * 36, 0, frame * 36 + 36, 64)), WOOD, lambda h, s, l: (s > 0.3) & (l > 45)))


def barricade():
    """A wall of planks between two posts, as high as a man."""
    return spikes('D_4')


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


SHEETS = {'banner-night': (banner, 130), 'crow-fly': (lambda: [grid(g, CROW) for g in (CROWFLY[0], CROWFLY[1], CROWFLY[2], CROWFLY[1])], 120),
          'crow': (lambda: [grid(CROWS[i], CROW) for i in (0, 0, 1, 0, 1, 1)], 420)}


makers(globals(), roost='tree', barricade='wall')
