"""How the beastkin build: with whole logs on a foot of fieldstone, under steep roofs of moss or split shakes, and with round doors, because a round door lets a bear in and keeps the wind out. Over every gable two boards
cross, and their ends are carved into the heads of whoever lives there. ("Right now it's houses and props quality are low, remake them until they reach the level of Wickhaven", the user, 2027-01-02. Until then
nearly all of them were the same smooth green mound with a door in it.)

They are put together as the houses of Wickhaven are, from solids that have their place in space (maps/houses.py), at the same measure and from the same 25 degrees; only what they are made of is another: `Skin` is what
lies on a roof, `MORE` what a wall is of. What one tells them apart by, from far to near: the outline (one steep gable, a long back, three gables under one roof of turf, a tree stump, a store on legs, a round tower),
then its roof (moss, rust-red heather, silver or cedar shakes, reed, shell), then the carving."""
import functools
import math

import numpy as np
from PIL import Image

from maps import houses as Q
from maps import mosskit as K
from maps import pieces as P
from maps.houses import COT, FAR, GROUND, LOW, MID, STRAW, TOP, UP, House, S, _hash, bays
from maps.kit import rgb
from maps.slant import Pad

STONE = ['#2f2a34', '#4f4a50', '#6c6666', '#8a827a', '#aca292', '#cfc4aa']                  # the fieldstone of their foots and chimneys: warm grey
RING = ['#3a3238', '#5e5450', '#847868', '#a59a82', '#c4b89c', '#e4d8b8']                   # the stones round a door
LOG = ['#35202a', '#5a3628', '#7d4e2e', '#9f6a38', '#bf8a48', '#dcae66']                     # a log: dark under it, light along its back
TAR = ['#261c28', '#3e2c30', '#573e38', '#735444', '#907058', '#b09074']                     # a log that was tarred against the rain
CARVED = ['#3c2028', '#6a3a26', '#9a5c30', '#c4843e', '#e6b05a', '#f8d890']                  # boards and posts that somebody took a knife to
GREEN = ['#26352a', '#3c532f', '#567038', '#748c42', '#96a852', '#bcc672']
ROOM = 70                                                                        # px: how high the eaves of a long house are, so that a round door fits under them
PAINT = {'rust': ['#4e1f20', '#7c3226', '#a24a2e', '#bc6238', '#d88a50'], 'teal': ['#1f3a40', '#2e565a', '#427472', '#5c908a', '#86b4a6'], 'cream': ['#8c7454', '#bca27a', '#d8c49a', '#e8d8b4', '#f8eed0'],
         'ochre': ['#6a4420', '#98682a', '#c08c38', '#d8a84c', '#f0cc78'], 'slate': ['#2e3450', '#46506e', '#616e8c', '#8090a8', '#a8b6c4']}


# ---- what lies on a roof

class Skin(list):
    """Five tones, dark to light, as any roof has them, and how they lie on it: `skin(d, t, seed, light)`, d px down from the ridge, t px along it. `soft`: it grows over the ridge."""
    cap = (2, 3, 3, 2, 1, 0)                                                                 # the tones of its ridge, from left to right

    def __init__(self, tones, how, soft=False, **k):
        super().__init__(tones)
        self.how, self.soft, self.more = how, soft or how is shakes, k                          # (shakes: its ridge is Lodge's)

    def skin(self, d, t, seed, light):
        return self.how(d, t, self, seed, light, **self.more)


def _tones(ramp, k, light):
    """Light moves a tone up or down the ramp rather than to a colour of its own: so the whole roof keeps to five."""
    c = np.array([rgb(q) for q in ramp], float)
    k = k + (light > 1.04) * 0.55 - (light < 0.95) * 0.45 - (light < 0.80) * 0.55
    return c[np.clip(np.floor(k + 0.5), 0, len(ramp) - 1).astype(int)]


def _soft(x, y, sx, sy, seed):
    """Slow noise, 0 to 1."""
    a, b = x / sx, y / sy
    i, j = np.floor(a), np.floor(b)
    u, v = a - i, b - j
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    at = lambda p, q: _hash(p, q, seed)
    return (at(i, j) * (1 - u) + at(i + 1, j) * u) * (1 - v) + (at(i, j + 1) * (1 - u) + at(i + 1, j + 1) * u) * v


def _cushions(d, t, seed, wide=12.0, high=7.0):
    """Moss grows in cushions, each before the one above it: lit from the upper left, dark where the next one begins. -> (tone, which one)"""
    best, tone, who = np.full(d.shape, -1e9), np.zeros(d.shape), np.zeros(d.shape)
    r0 = np.floor(d / high)
    for dr in (-1, 0, 1, 2):
        r = r0 + dr
        off = np.mod(r, 2) * wide / 2
        c0 = np.floor((t - off) / wide)
        for dc in (-1, 0, 1):
            c = c0 + dc
            a, b, n = _hash(r, c, seed), _hash(r, c, seed + 3), _hash(r, c, seed + 7)
            cx, cy = off + (c + 0.5) * wide + (a - 0.5) * 6, (r + 0.5) * high + (b - 0.5) * 3
            rx, ry = wide * (0.50 + 0.22 * n), high * (0.66 + 0.24 * a)
            u, v = (t - cx) / rx, (d - cy) / ry
            inside = (u * u + v * v < 1) & (cy > best)
            q = v * 0.95 + u * 0.35
            k = 2 + (q < -0.18) + (q < -0.74) - (q > 0.50) - (q > 0.84) + (n > 0.82) * 0.6 - (n < 0.16) * 0.6
            best, tone, who = np.where(inside, cy, best), np.where(inside, k, tone), np.where(inside, n, who)
    return tone, who


def moss(d, t, ramp, seed, light, flowers=None):
    """Cushions of moss, blades of grass between them, and in drifts what came up there by itself: {colour of the petals: how much of it}."""
    k, who = _cushions(d, t, seed)
    dot = _hash(t, d, seed + 11)
    k = k + (dot > 0.93) * 1.0 - (dot < 0.06) * 0.8 + (_soft(t, d, 34, 20, seed + 5) - 0.5) * 1.5
    got = _tones(ramp, k, light)
    for i, (c, eye, many) in enumerate(flowers or ()):
        u, v = np.floor(t / 11), np.floor(d / 8)
        cx, cy = u * 11 + 2 + np.floor(_hash(u, v, seed + 20 + i) * 7), v * 8 + 2 + np.floor(_hash(v, u, seed + 30 + i) * 4)
        here = (_soft(u * 11, v * 8, 40, 24, seed + 41 + i) > 1 - many) & (_hash(u, v, seed + 50 + i) > 0.34)
        x, y = np.abs(np.floor(t) - cx), np.abs(np.floor(d) - cy)
        got[here & (x + y == 1)] = rgb(c)
        got[here & (x + y == 0)] = rgb(eye)
        got[here & (np.floor(t) == cx) & (np.floor(d) == cy + 2)] = rgb(ramp[0])
    return got


def shakes(d, t, ramp, seed, light, mossy=0.34, green=None):
    """Split boards in rows, no two as wide as each other, their lower ends ragged; where the damp sits moss has come over them."""
    row = np.floor(d / 8)
    q = t + _hash(row, 1, seed) * 9
    edge = lambda c: c * 7 + np.floor(_hash(row, c, seed + 1) * 4)
    col = np.floor(q / 7)
    col = np.where(q < edge(col), col - 1, col)
    u, wide, v = q - edge(col), edge(col + 1) - edge(col), np.mod(d, 8)
    n = _hash(row, col, seed + 2)
    low = 7 - np.floor(_hash(col, row, seed + 3) * 2.4)                                       # where this one ends
    k = 2 + (n > 0.66) - (n < 0.24)
    k = np.where(_hash(np.floor(q), row, seed + 4) > 0.84, k - 1, k)                            # its grain
    k = np.where(u < 1, k + 1, k)
    k = np.where(v < 2, k - 1, np.where((v >= low - 2) & (v < low), k + 1, k))
    k = np.where((u >= wide - 1) | (v >= low), 0, k)
    got = _tones(ramp, k.astype(float), light)
    if mossy:
        m = _soft(t, d, 24, 13, seed + 8) + (_hash(np.floor(t / 2), np.floor(d / 2), seed + 9) - 0.5) * 0.24
        on = m > 1 - mossy
        c, _ = _cushions(d, t, seed + 6, 8.0, 5.0)
        got[on] = _tones(green or GREEN[:5], c + 0.3, light)[on]
        rim = ~on & (m > 1 - mossy - 0.05)
        got[rim] *= 0.72                                                                      # (it stands up over the boards)
    return got


def reed(d, t, ramp, seed, light):
    return Q.straw(d, t, seed) * light[..., None]


WHITE, GOLD, PINK, BLUE = ('#f6f0dc', '#e8b040'), ('#f0c04c', '#fff2b0'), ('#e08a92', '#fff0d0'), ('#8cb0d8', '#f4f4e0')
MOSS = Skin(GREEN[:5], moss, True, flowers=((*WHITE, 0.30), (*GOLD, 0.24)))
MEADOW = Skin(['#33402c', '#4e6232', '#6e8240', '#92a04e', '#b8c26e'], moss, True, flowers=((*GOLD, 0.34), (*PINK, 0.30), (*BLUE, 0.22)))
HEATHER = Skin(['#3c2a34', '#64403e', '#8c5a44', '#b07c50', '#d0a468'], moss, True, flowers=((*PINK, 0.34),))        # moss that the autumn has turned rusty
DEEP = Skin(['#1e3230', '#2c4c3e', '#3f6846', '#5a8450', '#82a464'], moss, True, flowers=((*WHITE, 0.26),))             # as it grows where the sun never comes
SHAKES = Skin(['#332a34', '#54464a', '#766660', '#978678', '#b9a894'], shakes, mossy=0.34)                                # split long ago: silver
CEDAR = Skin(['#45222a', '#70382e', '#975334', '#b97540', '#d89c5a'], shakes, mossy=0.22)                                 # split last year
REED = Skin(STRAW, reed, True)


# ---- what a wall is made of

def _logs(w, h, c=LOG, high=8, seed=5):
    """Whole logs, one on the other, moss in the joints; cracks along them, here and there a knot."""
    r = np.random.default_rng(seed)
    C = np.array([rgb(q) for q in c], float)
    yy, xx = np.mgrid[0:h, 0:w]
    up = h - 1 - yy
    row, v = up // high, up % high
    k = np.array([0, 1, 2, 3, 3, 4, 4, 3])[v].astype(float)
    for j in range(h // high + 1):
        x = -int(r.integers(0, 120))
        while x < w:
            n, t = int(r.integers(90, 190)), r.choice([-0.6, 0, 0, 0.5])
            k[(row == j) & (xx >= x) & (xx < x + n)] += t
            k[(row == j) & (xx == x) & (v > 0)] = 0                                              # (here one ends and the next begins)
            x += n
        for _ in range(w // 26):                                                               # cracks
            x, n, q = int(r.integers(0, w)), int(r.integers(5, 17)), int(r.integers(3, 6))
            m = (row == j) & (xx >= x) & (xx < x + n)
            k[m & (v == q)] -= 1.6
            k[m & (v == q - 1)] += 0.6
        for _ in range(w // 110):                                                              # knots
            x = int(r.integers(4, w - 4))
            d = np.hypot((xx - x) / 1.5, v - 4) + 9 * (row != j)
            k[d < 2.4] = 1.4
            k[d < 1.3] = 3.4
    got = C[np.clip(np.round(k), 0, 5).astype(int)]
    green = (v >= 7) & (_hash(xx // 5, row, 3) > 0.80) | (v == 0) & (_hash((xx + 2) // 5, row + 1, 3) > 0.80) & (row > 0)
    got[green] = np.array(rgb(GREEN[3]), float)
    got[green & (v == 0)] = np.array(rgb(GREEN[1]), float)
    return got


def _field(w, h, c=STONE, seed=4):
    """Fieldstones as they came out of the ground, moss between them."""
    r = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h, 0:w]
    n = w * h // 74
    px, py, tone = r.uniform(0, w, n), r.uniform(0, h, n), r.integers(0, 3, n)
    best, second, who = np.full((h, w), 1e9), np.full((h, w), 1e9), np.zeros((h, w), int)
    for i in range(n):
        s = np.s_[max(0, int(py[i]) - 30):int(py[i]) + 31, max(0, int(px[i]) - 30):int(px[i]) + 31]
        d = np.hypot(xx[s] - px[i], (yy[s] - py[i]) * 1.3)
        closer = d < best[s]
        second[s] = np.where(closer, best[s], np.minimum(second[s], d))
        who[s] = np.where(closer, i, who[s])
        best[s] = np.where(closer, d, best[s])
    k = 2 + tone[who]
    lean = (xx - px[who]) * 0.7 + (yy - py[who])
    k = np.where(lean < -2.5, k + 1, np.where(lean > 2.5, k - 1, k))
    joint = second - best < 1.4
    k = np.where(joint, 0, k)
    got = np.array([rgb(q) for q in c], float)[np.clip(k, 0, 5)]
    wet = joint & (_soft(xx, yy, 15, 11, 5) > 0.56)
    got[wet] = np.array(rgb(GREEN[2]), float)
    got[wet & (_hash(xx, yy, 1) > 0.6)] = np.array(rgb(GREEN[3]), float)
    return got


def _boards(w, h, c, seed=6):
    """Upright boards, painted or not, and a lath over every joint."""
    C = np.array([rgb(q) for q in c], float)
    im, x, r = np.zeros((h, w, 3)), 0, np.random.default_rng(seed)
    while x < w:
        n, t = int(r.integers(7, 11)), 2 + int(r.random() > 0.62) - int(r.random() < 0.18)
        im[:, x:x + n] = C[t]
        im[:, x:x + 1] = C[min(len(c) - 1, t + 1)]
        im[:, min(w, x + n) - 1] = C[0]
        im[:, max(0, min(w, x + n) - 2)] = C[max(0, t - 1)]
        for _ in range(7):
            y = int(r.integers(0, h))
            im[y:y + int(r.integers(3, 10)), min(w - 1, x + 2 + int(r.integers(0, max(1, n - 5))))] = C[max(0, t - 1)]
        x += n
    return im


def _sod(w, h):
    """A wall of turf: sods laid like bricks, grass hanging out of every joint."""
    yy, xx = np.mgrid[0:h, 0:w]
    return moss(yy.astype(float), xx.astype(float), GREEN[:5], 9, np.full((h, w), 0.90))


def _bark(w, h):
    """The bark of a tree that five men can't reach round: long furrows, running together and apart."""
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    c = np.array([rgb(q) for q in ('#33202a', '#573628', '#7a4e30', '#9c6a3a', '#be8a4a', '#d8ac68')], float)
    u = xx + 3.2 * np.sin(yy * 0.085 + xx * 0.05) + 2.0 * np.sin(yy * 0.17 + xx * 0.11)
    n = np.floor(u / 7)
    v = u / 7 - n
    k = 2.4 + (_hash(n, 2, 5) - 0.5) * 1.5 - 2.4 * (v < 0.17) + 1.2 * ((v > 0.20) & (v < 0.42)) - 0.9 * (v > 0.82)
    k -= 1.3 * ((_hash(n, np.floor((yy + _hash(n, 9, 1) * 20) / 13), 4) > 0.60) & (np.mod(yy + _hash(n, 9, 1) * 20, 13) < 1.5))
    got = c[np.clip(np.round(k), 0, 5).astype(int)]
    green = _soft(xx, yy, 26, 15, 6) + (_hash(np.floor(xx / 2), np.floor(yy / 2), 3) - 0.5) * 0.3 > 0.84
    got[green & (v > 0.17)] = np.array(rgb(GREEN[3]), float)
    got[green & (v > 0.5)] = np.array(rgb(GREEN[2]), float)
    return got


Q.MORE.update({'logs': _logs, 'tarred': lambda w, h: _logs(w, h, TAR, 8, 8), 'field': _field, 'sod': _sod, 'bark': _bark, 'boards': lambda w, h: _boards(w, h, CARVED[:5]),
               **{k + ' boards': (lambda w, h, c=c: _boards(w, h, c)) for k, c in PAINT.items()}})


# ---- carving: the heads at the ends of the boards, looking out over the village. Tones 1 to 5; . nothing

HEADS = {
    'wolf': ['.........54....', '........5432...', '.......54422...', '.......54432...', '.....5554433...', '...555444433...', '..5544144433 2.', '.54444444433 2.', '1444444444432..', '.1122244444332.', '...3333444332..', '......33444332.', '.......3344332.'],
    'fox': ['..........5....', '.........553...', '........5532...', '.......55432...', '......554432...', '.....55444432..', '....55144443 2.', '..5554444443 2.', '15444444444332.', '.1333344444332.', '....4444444332.', '......44444332.', '.......4444332.'],
    'bear': ['.......4443....', '......453232...', '....55543232...', '...55544443 2..', '..555414444332.', '.5554444444432.', '15444444444432.', '11444344444432.', '.4433444444332.', '..322244444332.', '...3334444432..', '.....44444332..', '......4444332..'],
    'hare': ['..........554..', '.........55432.', '........554322.', '........54432..', '.......544322..', '.....5544432...', '...555444432...', '..5551444433...', '.55444444443...', '14444444444 32.', '.1133444444332.', '....3344444332.', '......44444332.'],
    'owl': ['...5.....5.....', '..554...554....', '..554444543....', '.5411541 1443..', '.5111 411 1443.', '.541154114433..', '..544554444 3..', '..4543443443 2.', '..4434434343 2.', '..4344343433 2.', '...444444332...', '....4444332....', '.....444332....'],
    'tortoise': ['...............', '....55555......', '..555444443....', '.5544444444 3..', '.5441144444433.', '55444444444433.', '14444444444433.', '.1222444444332.', '..3333444443 2.', '.....444443 32.', '......44444332.', '.......4444332.', '........444332.']}
HEADS = {k: [line.replace(' ', '')[:15].ljust(15, '.') for line in v] for k, v in HEADS.items()}
WOODEN = {'1': '#24151e', '2': CARVED[1], '3': CARVED[2], '4': CARVED[3], '5': CARVED[4]}


@functools.lru_cache(None)
def head(kind, right=False):
    rows = HEADS[kind]
    im = Image.new('RGBA', (len(rows[0]), len(rows)))
    for y, line in enumerate(rows):
        for x, k in enumerate(line):
            if k != '.':
                im.putpixel((x, y), (*rgb(WOODEN[k]), 255))
    return im.transpose(Image.FLIP_LEFT_RIGHT) if right else im


@functools.lru_cache(None)
def round_gate(r, c, stone=True, glass=True):
    """Their door: planks in a ring of stones, a knob in its middle. Its step is the house's (Lodge.door)."""
    w, h = 2 * r + 20, 2 * r + 16
    a, Y, X, _ = K.canvas(w, h)
    K.round_door(a, X, Y, w / 2, h - 6, r, Q.LEAVES[c % len(Q.LEAVES)], RING if stone else None, glass)
    a[h - 6:] = 0
    return Image.fromarray(a, 'RGBA').crop(Image.fromarray(a, 'RGBA').getbbox())


@functools.lru_cache(None)
def roundel(r=8, flowers=None):
    w = 2 * r + 14
    a, Y, X, _ = K.canvas(w, w + 4)
    K.round_window(a, X, Y, w / 2, w / 2, r, flowers)
    im = Image.fromarray(a, 'RGBA')
    return im.crop(im.getbbox())


@functools.lru_cache(None)
def shield(c='rust', r=8):
    """A round shield of painted wood on the wall, a paw on it."""
    p, k = Pad(r * 2 + 1, r * 2 + 1), PAINT[c]
    p.disc(r, r, r, r, CARVED[1])
    p.disc(r, r, r - 1, r - 1, CARVED[3])
    p.disc(r, r, r - 2, r - 2, k[2])
    p.disc(r - 0.6, r - 0.6, r - 3, r - 3, k[3])
    for x, y, q in ((0, 1.6, 2.2), (-2.6, -1.4, 0.9), (0, -2.6, 0.9), (2.6, -1.4, 0.9)):
        p.disc(r + x, r + y, q + 0.2, q, '#f6ecd0')
    return p.im


@functools.lru_cache(None)
def paw_banner(c='rust'):
    """A banner of the tribes, hung from a pole under the eaves."""
    a, y, x, lay = Q._picture(17, 36)
    k = PAINT[c]
    lay((y == 1) | (y == 2), CARVED[2])
    lay(y == 1, CARVED[4])
    tail = 33 - np.where(abs(x - 8) < 7, (7 - abs(x - 8)) * 0.9, 0)
    m = (x >= 2) & (x < 15) & (y >= 3) & (y < tail)
    lay(m, k[2])
    lay(m & (x % 5 == 2), k[3])
    lay(m & ((x == 2) | (x == 14)), '#f0dcae')
    lay(m & (y < 5), k[1])
    lay(m & (y >= tail - 1.6), '#f0dcae')
    for cx, cy, r in ((8, 17, 2.9), (4.8, 12.6, 1.3), (8, 11.2, 1.3), (11.2, 12.6, 1.3)):
        lay(np.hypot(x - cx, y - cy) <= r, '#f8eed0')
    return Image.fromarray(a, 'RGBA')


@functools.lru_cache(None)
def firewood(n=5, rows=3, seed=0):
    """Firewood in a stack before the wall, between two stakes: cut ends that look at us, and of the upper row the bark, running back to the wall. (Until 2027-01-02 it was log ends painted on the wall: "Bug", the user.)"""
    from maps.flora import BARK
    from maps.slant import log_end, pole
    d, back = 6.6, 8                                                                         # how thick a log is; how far back the stack goes, as one sees it from above
    w, high = round(n * d) + 8, back + round(rows * 5.6) + 8
    p, foot = Pad(w, high), high - 5
    for x in (1, w - 4):                                                                     # the stakes behind
        p.box(x, foot - rows * 5.6 - back - 2, x + 3, foot - back, CARVED[2])
    for j in range(rows):
        m = n if j % 2 == 0 else n - 1
        for i in range(m):
            x, y = 4 + d / 2 + (j % 2) * d / 2 + i * d, foot - j * 5.6
            pole(p, x, y - back - int(2 * Q._hash(i, j, seed)), y, d / 2, BARK, seed * 5 + i + j * 7)
        for i in range(m):
            log_end(p, 4 + d / 2 + (j % 2) * d / 2 + i * d, foot - j * 5.6, d / 2 - 0.3, i * 3 + j + seed)
    for x in (1, w - 4):                                                                     # and in front
        p.box(x, foot - rows * 5.6 - 3, x + 3, foot + 4, CARVED[3])
        p.box(x, foot - rows * 5.6 - 3, x + 1, foot + 4, CARVED[5])
        p.box(x, foot - rows * 5.6 - 4, x + 3, foot - rows * 5.6 - 3, CARVED[5])
    return p.ink()


@functools.lru_cache(None)
def herbs(kind=0):
    """What dries under the eaves: bunches of herbs, a string of mushrooms, maize."""
    p = Pad(26, 15)
    p.box(0, 0, 26, 1, CARVED[2])
    for i, x in enumerate((3, 9, 15, 21)):
        c = [(GREEN[1], GREEN[3], GREEN[4]), ('#6a3a5e', '#a86a90', '#d8a0b4'), ('#8a5a1e', '#d8a03c', '#f6d878'), ('#7c2c26', '#c8503a', '#f09a70')][(i + kind) % 4]
        p.line(x, 1, x, 4, '#5c3628')
        for j in range(8):
            half = (1, 1, 2, 2, 3, 2, 2, 1)[j]
            for q in range(-half, half + 1):
                if (q + j) % 4 or j < 2:
                    p.dot(x + q, 4 + j, c[0 if q == half else 2 if q == -half or (q + j) % 3 == 0 else 1])
        p.box(x - 1, 5, x + 2, 6, '#e8d4a4')
    return p.im


class Lodge(House):
    """A house of the beastkin: as any house (maps/houses.py), and what only they do with wood."""
    def __init__(self, seed=0):
        super().__init__(seed)
        self.roof = None

    # ---- walls
    def wall(self, x0, x1, up, high, kind, beams=False, plinth=None, ends=True):
        plinth = up == 0 if plinth is None else plinth
        super().wall(x0, x1, up, high, kind, beams, False)
        mine = self.now
        if kind in ('logs', 'tarred') and ends:
            self.corners(x0, x1, up, high, LOG if kind == 'logs' else TAR)
        if plinth:                                                                         # its foot: fieldstone, a hand deeper than the wall, with a ledge that catches the light
            z = self.V - round(S * self.back)
            foot = (self.U > x0 - 2) & (self.U < x1 + 2) & (z > 0) & (z < 9)
            self._put(foot, self._tex('field', x0 + MID, GROUND - round(S * self.back)), self.back - 1, 'w')
            self._paint(foot & (z > 8), STONE[5])
            self._paint(foot & (z > 7) & (z < 8) & (_hash(self.X, 2, self.seed) > 0.72), GREEN[3])
            self._dim(foot & (z < 2) & (self.part == self.now), 0.7)
            self.now = mine
        return self

    def corners(self, x0, x1, up, high, c=LOG):
        """Where two walls of logs meet, each log runs on through the other: every second one sticks out, and between them one sees the ends of the others."""
        z, U = self.V - round(S * self.back) - up, self.U
        for j in range(int(high) // 8):
            m = (z > j * 8) & (z < j * 8 + 8)
            v = np.floor(z - j * 8)
            for s, x in ((-1, x0), (1, x1)):
                q = (U - x) * s                                                           # px out of the corner
                if j % 2 == 0:
                    far = 5 - (v < 1) - (v > 6)
                    here = m & (q > -5) & (q < far)
                    for k, t in enumerate((1, 1, 2, 3, 3, 4, 4, 3)):
                        self._put(here & (v == k), c[t], self.back - 1)
                    self._paint(here & (q > far - 1.01), c[1])
                else:
                    d = np.hypot(q + 3.4, v - 3.5)
                    for r, t in ((4.4, c[0]), (3.5, c[4]), (2.5, c[5]), (1.2, c[3])):
                        self._put(m & (d < r), t, self.back - 0.5)

    def _edge(self, mask, z, depth, thatch):
        """A roof's edge: a board, and if something grows on the roof, it hangs over it."""
        if getattr(self.roof, 'how', None) in (None, shakes, reed):
            return super()._edge(mask, z, depth, self.roof is not None and self.roof.how is reed or thatch)
        super()._edge(mask, z - 1, depth, False)
        x = np.floor(self.X / 2)
        n = _hash(x, 5, self.seed)
        hang = 1.6 + 4.6 * n * (_hash(np.floor(self.X / 9), 6, self.seed) > 0.24)
        c = self.roof
        for lo, hi, k in ((-9, 0.3, 2), (0.3, 99, 1)):
            self._put(mask & (z > max(lo, -1.5)) & (z < np.minimum(hang, hi)), c[k], depth - 0.2, None, True)
        self._put(mask & (z > -1.5) & (z < hang - 1.2) & (_hash(self.X, 7, self.seed) > 0.72), c[3], depth - 0.25, None, True)

    def long_roof(self, x0, x1, eave, deep, rise, ramp, hip=0, over=6, thatch=False, heads=None):
        self.roof = ramp
        super().long_roof(x0, x1, eave, deep, rise, ramp, hip, over, thatch)
        if getattr(ramp, 'how', None) is shakes and not hip:
            top, y = eave + rise + S * (self.back + deep / 2), self.back + deep / 2 - 1
            for v, k in ((1, 4), (0, 3), (-1, 1)):
                self._put((self.U > x0 - over) & (self.U < x1 + over) & (self.V > top + v - 1) & (self.V <= top + v), ramp[k], y, None, True)
        if heads and not hip:                                                              # the ridge beam looks out at both ends
            for s, x in ((-1, x0 - over), (1, x1 + over)):
                im = head(heads, s > 0)
                self.carve(im, x - (im.width - 4 if s < 0 else 4), eave + rise - 4, self.back + deep / 2 - 2)
        return self

    def gable(self, x0, x1, eave, rise, deep, ramp, kind='boards', over=7, front=7, rear=4, thatch=False, beams=False, heads=None, bark=CARVED):
        self.roof = ramp
        super().gable(x0, x1, eave, rise, deep, ramp, kind, over, front, rear, thatch, beams)
        if getattr(ramp, 'how', None) is shakes:                                           # two boards along the ridge, one in the light
            mid, y0 = int((x0 + x1) / 2 + MID), self.back
            top = eave + rise - S * 0
            for dx, k in ((-2, 3), (-1, 4), (0, 2), (1, 0)):
                m = (self.X == mid + dx) & (self.V > top + S * (y0 - front) - 2 - abs(dx)) & (self.V < top + S * (y0 + deep + rear) - 1 - abs(dx + 0.5) * rise / ((x1 - x0) / 2))
                self._put(m, ramp[k], y0 - front + (self.V - top - S * (y0 - front)) / S - 1, None, True)
        if heads:
            self.crown(x0, x1, eave, rise, over, front, heads, bark)
        return self

    def crown(self, x0, x1, eave, rise, over, front, heads, c=CARVED, run=13):
        """The two boards along the edge of a gable: they cross over its tip and end in heads. Notches are cut along them."""
        mid, half = (x0 + x1) / 2, (x1 - x0) / 2
        p, y = rise / half, self.back - front - 1
        z = self.V - S * (y + 1)
        for s in (1, -1):                                                                  # (the one that rises to the right, then the other over it)
            u = (self.U - mid) * s                                                         # -half at its foot, 0 under the tip
            v = z - (eave + rise + p * u)
            m = (u > -half - over - 1) & (u < run) & (v > -6) & (v < 1.5)
            for lo, hi, k in ((-6, -5, 0), (-5, -3, 2), (-3, 0.4, 3), (0.4, 1.5, 5)):
                self._put(m & (v > lo) & (v <= hi), c[k], y - (s < 0) * 0.2)
            cut = np.mod(np.floor(u + 400), 8)
            self._put(m & (v > -3.4) & (v < -1) & (cut < 2), c[1], y - (s < 0) * 0.2)
            self._put(m & (v > -4.4) & (v <= -3.4) & (cut < 2), c[4], y - (s < 0) * 0.2)
            if s < 0:                                                                      # its shade on the other one
                here = (abs(u) < run) & (v > -8) & (v < -6) & (self.near < y + 1)
                self._dim(here, 0.5)
        for s in (1, -1):
            im = head(heads, s > 0)
            self.carve(im, mid + s * (run - 2) - (4 if s > 0 else im.width - 4), eave + rise + p * run - 7, y - 0.5)
        return self

    def carve(self, im, x0, up, depth, edge=True):
        """A picture in the open, at this depth: nothing of the house has to stand behind it. `up`: its lower edge over the ground of that depth."""
        a = np.array(im.convert('RGBA'), float)
        h, w = a.shape[:2]
        x, y = int(MID + round(x0)), int(GROUND - round(S * depth) - round(up) - h)
        on, s = a[..., 3] > 128, np.s_[y:y + h, x:x + w]
        ring = np.zeros((h + 2, w + 2), bool)                                                # a dark line round it, where something lies behind (`edge`; not if it has one of its own)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)) if edge else ():
            ring[1 + dy:h + 1 + dy, 1 + dx:w + 1 + dx] |= on
        ring[1:-1, 1:-1] &= ~on
        q = np.s_[y - 1:y + h + 1, x - 1:x + w + 1]
        behind = ring & (self.near[q] < FAR) & (self.near[q] >= depth - 1)
        self.a[q][behind] = (*rgb(CARVED[0]), 255)
        self.near[q][behind] = depth
        self.a[s][on] = a[on]
        self.near[s][on], self.tiled[s][on], self.own[s][on] = depth, False, 0
        self.kinds.append('s')
        self.part[s][on] = len(self.kinds) - 1
        return self

    # ---- doors and windows
    def door(self, x, kind='round', c=None, n=0, out=0, r=21, stone=True):
        if kind != 'round':
            return super().door(x, kind, c, n, out)
        im, n, back, wall = round_gate(r, self.seed if c is None else c, stone), n or 1, self.back, self.now
        for i in range(n):
            w = im.width / 2 + 1 + 4 * (n - 1 - i)
            self.solid(x - w, x + w, back - out - 8 * (n - i), back, 3 * i, 3 * i + 3, STONE[3], STONE[4], STONE[5], flat='s')
            y = (self.V - 3 * i - 3) / S
            self._paint((self.U > x - w) & (self.U < x + w) & (np.mod(np.floor(self.U - x + 200), 13) == 6), STONE[2])
        self.now = wall
        self.pic(im, int(x) - im.width // 2, 3 * n, f'door at {x}', 1.5)
        self.ways.append(int(x))
        return self

    def roundels(self, xs, up, r=8, flowers=None, tower=None):
        im = roundel(r, flowers)
        for x in xs:
            one, low = Q.bent(im, x - tower[0], tower[1]) if tower else (im, 0)
            self.pic(one, int(x) - one.width // 2, up + low, f'round window at {x}, {up}')
        return self

    def shuttered(self, xs, up, c='teal', kind='win2', flowers=True):
        """A window with painted shutters, a heart in each, and a box of flowers."""
        k = PAINT[c]
        z = self.V - round(S * self.back)
        half = Q.parts()[kind].width // 2
        for x in xs:
            for s in (-1, 1):
                u = (self.U - x) * s - half - 1
                here = (u > 0) & (u < 8) & (z > up + 1) & (z < up + 22)
                self._put(here, k[2], self.back - 0.3)
                for m, q in ((u < 1, 0), (u > 7, 1), ((u > 1) & (u < 2), 3), (z > up + 21, 4), (z < up + 2, 1), (np.floor(z) % 4 == 0, 1)):
                    self._put(here & m, k[q], self.back - 0.3)
                d = (abs(u - 4.5) + abs(z - up - 15)) < 2.2
                self._put(here & d, CARVED[0], self.back - 0.3)
        return self.windows(xs, up, kind, flowers=flowers)

    # ---- what stands before them
    def posts(self, xs, y, high, c=CARVED, wide=6):
        """Carved posts that carry a roof before the door: a band of notches round each."""
        for x in xs:
            self.solid(x - wide / 2, x + wide / 2, y, y + 5, 0, high, c[3], c[4])
            z = self.V - S * y
            here = (self.U > x - wide / 2) & (self.U < x + wide / 2) & (z > 0) & (z < high)
            self._paint(here & (self.U < x - wide / 2 + 1), c[4])
            self._paint(here & (self.U > x + wide / 2 - 2), c[2])
            for b in (high * 0.30, high * 0.66):
                self._paint(here & (abs(z - b) < 2.6), c[2])
                self._paint(here & (abs(z - b) < 2.6) & (np.mod(np.floor(self.U - x + z), 3) == 0), c[5])
            self._put((self.U > x - wide / 2 - 1) & (self.U < x + wide / 2 + 1) & (z > 0) & (z < 4), STONE[3], y - 0.2)
        return self

    def rack(self, x0, x1, up, n=4, seed=0):
        """Shields along a beam."""
        kinds = ['rust', 'teal', 'ochre', 'slate']
        for i in range(n):
            im = shield(kinds[(i + seed) % 4])
            x = x0 + (x1 - x0) * (i + 0.5) / n
            self.pic(im, int(x) - im.width // 2, up, f'shield at {x:.0f}')
        return self

    def dome(self, x, r, yc, low, high, paint, over=0, rim=None, roof=True, kind='r'):
        """Half an egg over a round wall: a toadstool's cap, a hive, a tortoise's shell. paint(turn, up, light, U, V) -> colours; turn: round it, 0 at the right, pi at the left; up: 0 at its rim, 1 at its top."""
        R, U, V = r + over, self.U - x, self.V
        q = V - low - S * yc
        A, B, C = 1 / R ** 2 + S * S / high ** 2, q * S / high ** 2, q * q / high ** 2 + U * U / R ** 2 - 1
        root = B * B - A * C
        t = (B - np.sqrt(np.maximum(0, root))) / A
        z = q - S * t
        m = (root >= 0) & (z >= 0)
        n = np.stack([U / R ** 2, t / R ** 2, z / high ** 2])
        n = n / np.maximum(1e-9, np.sqrt((n ** 2).sum(0)))
        light = np.clip(-0.42 * n[0] + 0.10 * n[1] + 0.90 * n[2], -1, 1)
        turn = np.arctan2(-t, U)
        self._put(m, paint(turn, np.clip(z / high, 0, 1), light, U, V), yc + t, kind, roof)
        if rim:                                                                            # what one sees under its edge
            y = yc - np.sqrt(np.maximum(0, R * R - U * U))
            d = low + S * y - V
            for i, c in enumerate(rim):
                self._put((abs(U) < R - i * 0.8) & (d > i - 0.5) & (d <= i + 0.5), c, y + 0.2)
        self.deep = max(self.deep, yc + r)
        return self

    def smokestack(self, x, y, top, wide=17, deep=14, fire=True):
        """A chimney of fieldstone with a slab on it, moss on its shoulders. It comes out of the roof `y` behind the wall in hand and ends `top` over the ground."""
        y, u = self.back + y, self.U - x
        z = self.V - S * y
        tex = self._tex('field', x + MID, GROUND - round(S * y)) * np.where(u < -wide / 2 + 3, 1.10, np.where(u > wide / 2 - 5, 0.74, 1.0))[..., None]
        got = self._put((abs(u) < wide / 2) & (z > 0) & (z < top - 5), tex, y, 'w')
        self._dim(got & (z > top - 8), 0.55)
        half, near, lid = wide / 2 + 2, y - 2, (self.V - top) / S
        z = self.V - S * near
        got |= self._put((abs(u) < half) & (z > top - 5) & (z < top), STONE[3], near)
        self._paint((abs(u) < half) & (z > top - 5) & (z < top - 4), STONE[1])
        flat = (abs(u) < half) & (lid >= near) & (lid < y + deep)
        got |= self._put(flat, STONE[4], np.maximum(lid, near), 'f')
        self._put(flat & ((z < top + 1) | (u < -half + 1)), STONE[5], np.maximum(lid, near))
        self._put(flat & (abs(u) < half - 4) & (lid > near + 4) & (lid < y + deep - 4), '#2a1e28', np.maximum(lid, near))
        green = (abs(u) < half) & (z > top - 3) & (z < top + 2) & (_hash(np.floor(self.X / 2), 4, self.seed) > 0.62)
        self._put(green, GREEN[3], near - 0.1)
        self._put(green & (z > top), GREEN[4], near - 0.1)
        self.whole.append((f'chimney at {x}', int(got.sum())))
        self.own[got & (self.near <= y + deep)] = len(self.whole)
        self.deep = max(self.deep, y + deep)
        if fire:
            self.fires.append((x, int(top + S * (y + deep / 2))))
        return self

    def limb(self, points, c, seed=0, part='w'):
        """Something round that runs through space, a root or a branch: through these points (x, y, z, its radius). Its bark runs along it."""
        C = np.array([rgb(q) for q in c], float)
        self.kinds.append(part)
        self.now = len(self.kinds) - 1
        for (x0, y0, z0, r0), (x1, y1, z1, r1) in zip(points, points[1:]):
            ax, ay, bx, by = MID + x0, GROUND - z0 - S * y0, MID + x1, GROUND - z1 - S * y1
            n = max(1, int(math.hypot(bx - ax, by - ay) * 1.6))
            d = max(1e-6, math.hypot(bx - ax, by - ay))
            nx, ny = -(by - ay) / d, (bx - ax) / d
            for i in range(n + 1):
                t = i / n
                x, y, r, back = ax + (bx - ax) * t, ay + (by - ay) * t, r0 + (r1 - r0) * t, y0 + (y1 - y0) * t
                s = np.s_[max(0, int(y - r - 1)):int(y + r + 2), max(0, int(x - r - 1)):int(x + r + 2)]
                u, v = (self.X[s] + 0.5 - x) / r, (self.Y[s] + 0.5 - y) / r
                m = (u * u + v * v < 1) & (back - r * 0.5 <= self.near[s] + 1e-6)
                q = u * nx + v * ny
                k = 2.9 - 1.0 * u - 1.5 * v - 1.3 * (np.abs(np.mod(q * 1.7 + seed * 0.37, 1) - 0.5) < 0.16)
                self.a[s][m] = np.concatenate([C[np.clip(np.round(k), 0, len(c) - 1).astype(int)], np.full(k.shape + (1,), 255.0)], -1)[m]
                self.near[s][m], self.part[s][m], self.own[s][m], self.tiled[s][m] = back - r * 0.5, self.now, 0, False
        return self

    def heart(self, x, up, c=CARVED[0]):
        """Cut out of the boards under a gable, for the owls."""
        z = self.V - round(S * self.back) - up
        u = np.abs(self.U - x)
        self._put((z > 0) & (z < 7) & ((z < 4) & (u < z + 0.6) | (z >= 4) & (np.hypot(u - 2, z - 4) < 2.5)), c, self.back - 0.3)
        return self

    def lantern(self, x, up):
        """It hangs beside the door and burns at night."""
        p = Pad(9, 15)
        p.box(3, 0, 6, 1, '#33222e')
        p.box(4, 1, 5, 3, '#33222e')
        p.box(1, 3, 8, 5, CARVED[1])
        p.box(2, 3, 7, 4, CARVED[3])
        p.box(1, 5, 8, 12, CARVED[1])
        p.box(2, 5, 7, 12, P.PANE[2])
        p.box(3, 6, 5, 10, P.PANE[4])
        p.box(4, 5, 5, 12, CARVED[2])
        p.box(1, 12, 8, 14, CARVED[2])
        self.pic(p.im, int(x) - 4, up, f'lantern at {x}', 1)
        return self


# ---- the houses

def cabin(s=0, c=MOSS, w=96, wall='logs', front='boards', heads='bear', side=1, rise=46, shut='teal', stack=True):
    """One steep gable over a wall of logs: a round door, a window with shutters, a round one up under the roof."""
    a, b = -w // 2, w // 2
    h = Lodge(s).wall(a, b, 0, 52, wall).gable(a, b, 52, rise, 70, c, front, heads=heads)
    if stack:
        h.smokestack(-side * (w // 2 - 20), 40, 52 + rise * 0.62 + 22)
    h.roundels([0], 52 + round(rise * 0.24), 7)
    return h.shuttered([-side * (w // 4 - 1)], 16, shut).door(side * (w // 4 - 1)).done()


def longhouse(s=0, c=MOSS, w=230, wall='logs', heads='wolf', dormers=3, rise=38, c2=None, shut='rust'):
    """A long house for a large family. Its ridge beam looks out at both ends; windows push up through the moss."""
    a, b, eave = -w // 2, w // 2, ROOM
    h = Lodge(s).wall(a, b, 0, eave, wall).long_roof(a, b, eave, 70, rise, c, over=8, heads=heads)
    xs = [round(-w / 2 + w * (i + 1) / (dormers + 1)) for i in range(dormers)]
    for x in xs:
        h.dormer(x, 1, eave, 70, rise, c2 or c, wall='boards')
    free = [x for x in range(a + 20, b - 19) if all(abs(x - q) > 27 for q in xs)]
    one = min(free, key=lambda x: abs(x - a - 44))
    h.smokestack(one, 26, eave + rise + 13)
    d = -w // 5
    h.door(d)
    h.carve(firewood(4, 3, s), d + 32, 0, -11)
    x0, x1 = d + 88, b - 27
    return h.shuttered([x0, x1] if x1 - x0 > 37 else [(x0 + x1) // 2 + 2], 18, shut).shuttered([a + 21] if d - a > 62 else [], 18, shut).done()


def porched(s=0, c=MOSS, w=168, wall='logs', heads='bear', c2=None, rise=36, shut='teal', front='boards', roundel_=True):
    """A broad house with a porch before its door: a small gable on carved posts."""
    a, b = -w // 2, w // 2
    h = Lodge(s).at(20).wall(a, b, 0, ROOM, wall).long_roof(a, b, ROOM, 66, rise, c, over=8, hip=26 if s % 2 else 0, heads=None if s % 2 else heads)
    h.smokestack(b - 34, 26, ROOM + rise + 12)
    h.at(20)
    xs = [x for x in (a + 26, b - 26)]
    h.shuttered(xs, 17, shut)
    h.door(0, r=22)
    h.at(-6).posts((-35, 35), -6, 76)
    h.solid(-39, 39, -7, -1, 74, 79, CARVED[2], CARVED[4], CARVED[5])
    h.gable(-37, 37, 78, 32, 50, c2 or c, front, over=6, front=5, rear=8, heads=heads)
    return h.at(-6).heart(0, 87).done()


def turfrow(s=0, c=MOSS, fronts=('rust', 'cream', 'teal'), heads='hare', w=58, rise=34):
    """Three gables of painted boards under one back of turf: so the hares build, who like to hear each other through the wall. Turf stands between them as thick as a man is long."""
    n, gap = len(fronts), 16
    full = n * w + (n - 1) * gap
    a = -full // 2
    h = Lodge(s).at(26).wall(a - 18, a + full + 18, 0, 34, 'sod', plinth=False).long_roof(a - 18, a + full + 18, 34, 56, 30, c, hip=26, over=5)
    h.smokestack(a + w + gap // 2, 30, 34 + 30 + 24)
    for i, k in enumerate(fronts):
        x0 = a + i * (w + gap)
        h.seed = s + i
        h.at(0).wall(x0 - 11, x0 + w + 11, 0, 26, 'sod', plinth=False)
        h.at(-4 - 3 * (i % 2)).wall(x0, x0 + w, 0, 38, k + ' boards').gable(x0, x0 + w, 38, rise, 60, c, k + ' boards', over=6, front=6, heads=heads if i == n // 2 else None)
        if i == n // 2:
            h.door(x0 + w / 2, c=s, r=20)
        else:
            h.windows([round(x0 + w / 2)], 17, 'win', flowers=True)
        h.heart(round(x0 + w / 2), 46 if i != n // 2 else 57)
    return h.done()


def store(s=0, c=SHAKES, heads='owl'):
    """The store on legs: of stone, with a slab on each, so that no mouse gets up. Below it is narrow, above it is broad."""
    h = Lodge(s).at(4)
    h.solid(-33, 33, 6, 44, -1, 14, '#2a2028', '#2a2028')                                       # the dark under it
    for x in (-30, 0, 30):
        h.solid(x - 5, x + 5, 0, 9, 0, 9, STONE[3], STONE[4], STONE[5])
        h.solid(x - 9, x + 9, -2, 11, 9, 13, STONE[4], STONE[5], STONE[5])
    h.at(2).wall(-36, 36, 13, 48, 'tarred', plinth=False)
    h.at(-4).solid(-47, 47, -4, 4, 59, 64, CARVED[2], CARVED[3], CARVED[5])
    h.at(-4).wall(-45, 45, 64, 24, 'boards', plinth=False)
    h.gable(-45, 45, 88, 42, 66, c, 'boards', heads=heads)
    h.roundels([0], 96, 6).shuttered([-22, 22], 65, 'rust', 'small', flowers=False)
    h.at(2)
    for i in range(3):                                                                     # three steps up to it
        h.solid(-15 + i, 15 - i, -22 + 7 * i, 2, 4 * i, 4 * i + 4, CARVED[2], CARVED[4], CARVED[5], flat='s')
    h.pic(Q.door(26, 40, 7, Q.LEAVES[s % 5]), -13, 13, 'door', 1)
    h.ways.append(0)
    return h.done()


def stump(s=0, c=CEDAR, r=44, high=82, leaf=None, over=11, rise=58):
    """Somebody lives in what is left of an oak as old as the hills: a door between its roots, windows in its bark, a roof of shakes where its crown was."""
    yc, bark = r, ['#33202a', '#573628', '#7a4e30', '#9c6a3a', '#be8a4a', '#d8ac68']
    h = Lodge(s).round_wall(0, r, yc, 0, high, 'bark')
    wall = h.now
    for i, (turn, out, up, thick) in enumerate(((-88, 24, 33, 9), (90, 22, 31, 9), (-66, 20, 25, 8), (68, 21, 27, 8), (-45, 17, 24, 7), (47, 16, 22, 7))):       # its roots
        a = math.radians(turn)
        at = lambda d, z, q: ((r + d) * math.sin(a), yc - (r + d) * math.cos(a), z, q)
        h.limb([at(-3, up, 1.5), at(-1.5, up * 0.70, thick * 0.55), at(1, up * 0.42, thick * 0.85), at(out * 0.34, up * 0.17 + 3, thick * 0.92), at(out * 0.70, 5, thick * 0.66), at(out, 2.5, thick * 0.42), at(out * 1.25, 1, 1.2)], bark, i + s)
    h.roof = c
    h.cone(0, r, yc, high - 6, rise, c, over=over)
    h.smokestack(24, yc + 8, high + rise * 0.84, 15, 12)
    h.now = wall
    h.at(0).roundels([-27, 27], high - 36, 6, tower=(0, r))
    h.door(0, c=s if leaf is None else leaf, r=20, stone=False)
    U, V = h.U, h.V
    for x, z, n in ((-36, 32, 7), (37, 24, 6), (39, 33, 5), (-34, 25, 5)):                         # shelves of fungus on its bark
        y = yc - math.sqrt(max(0, r * r - x * x))
        for j, (half, tone) in enumerate(((n * 0.7, '#f0d8a8'), (n, '#d89a5c'), (n, '#b8683c'), (n * 0.6, '#7a3e2c'))):
            zz = V - S * y - z
            h._put((abs(U - x) < half) & (zz > -j) & (zz < 1 - j), tone, y - 3)
    return h.done()


def rondel(s=0, c=REED, r=46, high=66, wall='field', heads=None, rise=58):
    """A round house under a pointed roof that comes down low over its wall."""
    h = Lodge(s).round_wall(0, r, r, 0, high, wall)
    wall_ = h.now
    h.roof = c
    h.cone(0, r, r, high - 6, rise, c, over=11)
    h.now = wall_
    return h.at(0).roundels([-32, 32], 24, 6, tower=(0, r)).door(0, r=20).done()


def loft(s=0, c=CEDAR, w=104, heads='fox', wall='field', front='logs', shut='ochre', rise=48):
    """Two floors: fieldstone below, logs above, and before these a gallery where things are dried."""
    a, b = -w // 2, w // 2
    low = LOW + 11
    h = Lodge(s).wall(a, b, 0, low, wall).wall(a - 5, b + 5, low, 42, front, plinth=False)
    h.gable(a - 5, b + 5, low + 42, rise, 74, c, 'boards', heads=heads)
    h.smokestack((1 if s % 2 else -1) * (w // 2 - 20), 42, low + 42 + rise * 0.62 + 24)
    h.roundels([0], low + 42 + 12, 7)
    h.at(0).windows([-24, 24], low + 12, 'win2')
    h.solid(a - 9, b + 9, -13, 0, low - 4, low + 1, CARVED[2], CARVED[4], CARVED[5])
    y = -13
    z = h.V - S * y - low - 1
    rail = (h.U > a - 9) & (h.U < b + 9)
    h._put(rail & (z > 9) & (z < 12), CARVED[3], y)
    h._put(rail & (z > 11) & (z < 12), CARVED[5], y)
    h._put(rail & (z > 0) & (z < 9) & (np.mod(np.floor(h.U + 400), 9) < 2), CARVED[2], y)
    h.now = h.part[GROUND - 30, MID + a + 6]
    for x in (a - 6, b + 6):
        h.solid(x - 2.5, x + 2.5, y, y + 4, 0, low - 4, CARVED[3], CARVED[4])
    h.now = h.part[GROUND - 30, MID + a + 9]
    d = (w // 4 - 1) * (1 if s % 2 else -1)
    h.shuttered([-d], 15, shut).door(d, r=20)
    return h.done()


def hall(s=3):
    """Chief Ashfang's hall, the greatest house of the hills: a long back of moss with the chief's own gable before it, and on its ridge a second one, as they built when the Hearth still burned. The shields over the door
    are those of the tribes that sat down under this roof together."""
    eave = COT + 4
    h = Lodge(s).at(38).wall(-154, 154, 0, eave, 'tarred').long_roof(-154, 154, eave, 76, 40, MOSS, over=9, heads='wolf')
    for x in (-114, 114):
        h.dormer(x, 1, eave, 76, 40, MOSS, wall='boards')
    h.smokestack(-84, 30, eave + 40 + 15).smokestack(84, 30, eave + 40 + 15)
    h.shuttered([-132, -94, 94, 132], 19, 'rust')
    h.seed = s + 1
    top = 94
    h.at(40).wall(-42, 42, top + 10, 46, 'boards', plinth=False)                                  # the roof on the roof
    h.gable(-42, 42, top + 56, 46, 62, SHAKES, 'boards', heads='wolf')
    h.roundels([0], top + 64, 8)
    h.at(0).wall(-64, 64, 0, top, 'logs').gable(-64, 64, top, 58, 104, SHAKES, 'boards', over=9, front=9, heads='wolf')
    h.solid(-66, 66, -6, 0, top - 5, top + 1, CARVED[2], CARVED[4], CARVED[5])
    z = h.V + S * 6 - top + 5                                                                     # a row of suns cut into the beam
    h._paint((z > 1) & (z < 5) & (np.mod(np.floor(h.U + 400), 10) < 4) & (abs(h.U) < 62), CARVED[4])
    h.now = h.part[GROUND - 40, MID - 58]
    h.roundels([0], top + 16, 9)
    h.at(0).rack(-58, 58, top - 25, 5, s).windows([-45, 45], 20, 'arch', flowers=True)
    h.lantern(-36, 45).lantern(36, 45)
    return h.door(0, c=3, r=27, n=2).done()


def felt_wall(w, h):
    """Felt over a lattice: soft folds, a seam now and then."""
    yy, xx = np.mgrid[0:h, 0:w]
    c = np.array([rgb(q) for q in K.FELT], float)
    k = 2.9 + 0.7 * np.sin(xx * 0.42) * (0.4 + 0.6 * _hash(xx // 15, 3, 2)) - 1.2 * (np.mod(xx, 46) < 1.01) - 0.4 * (_hash(xx // 3, yy // 9, 4) > 0.86)
    return c[np.clip(np.round(k), 1, 4).astype(int)]


Q.MORE['felt'] = felt_wall


def tent(s=0, r=48, c=('teal', 'rust'), high=57, rise=34, shop=False):
    """A round tent of felt, as those have it who come down from the hills for the winter: panels sewn on in the colours of their family, a woven band under the eaves, ropes, a painted door."""
    one, two = PAINT[c[0]], PAINT[c[1]]
    felt = [rgb(q) for q in K.FELT]
    h = Lodge(s).round_wall(0, r, r, 0, high, 'felt')
    wall = h.now
    U, V = h.U, h.V
    bow = r - np.sqrt(np.clip(r * r - U * U, 0, None))
    z = V - S * bow
    on = (abs(U) < r) & (h.part == wall)
    turn = np.arcsin(np.clip(U / r, -1, 1)) * r
    for lo, hi, ramp, kind in ((high - 21, high - 6, one, 0), (7, 15, two, 1)):                     # the bands
        m = on & (z > lo) & (z < hi)
        q, mid, half = np.mod(turn + 200, 14) - 7, (lo + hi) / 2, (hi - lo) / 2
        h._paint(m, ramp[2])
        h._paint(m & (abs(q) / 7 + abs(z - mid) / half < 0.92), K.FELT[4])
        h._paint(m & (abs(q) / 7 + abs(z - mid) / half < 0.50), (two if not kind else one)[3])
        h._paint(m & ((z < lo + 1) | (z > hi - 1)), ramp[4])
    for b in (20, 24):
        h._paint(on & (abs(z - b) < 0.8), '#9a7a50')
    h._dim(on & (U > r * 0.62), 0.84)
    h._dim(on & (U > r * 0.88), 0.80)
    h._dim(on & (U < -r * 0.90), 0.88)

    def sewn(turn_, up, light, U_, V_):
        k = 2.75 + light * 1.35 + (_soft(U_, V_, 8, 5, s) - 0.5) * 0.5
        got = np.zeros(turn_.shape + (3,))
        rho, n = 1 - up, 16
        p = np.mod(turn_ / math.tau * n + 0.5, 1)
        seam = np.abs(p - 0.5) * 2                                                              # 0 in the middle of a panel, 1 at its seam
        C = lambda ramp: np.array([rgb(q) for q in ramp], float)[np.clip(np.round(k if len(ramp) > 4 else k), 1, 4).astype(int)]
        got[:] = C(K.FELT)
        tooth = (up < 0.10 + 0.34 * (1 - seam))                                                  # a long tooth of colour in each panel, from the rim up
        got[tooth] = C(one)[tooth]
        inner = (up < 0.02 + 0.22 * (1 - seam))
        got[inner] = C(K.FELT)[inner]
        heart = (up < -0.04 + 0.15 * (1 - seam))
        got[heart] = C(two)[heart]
        ring = (up > 0.80) & (up < 0.87)
        got[ring] = C(two)[ring]
        rope = (seam > 1 - 0.07 / np.maximum(0.15, np.sqrt(rho))) & (up < 0.9)
        got[rope] *= 0.80
        crown = up > 0.986
        got[crown] = rgb(CARVED[3])
        got[crown & (V_ > np.median(V_[crown]) if crown.any() else crown)] = rgb(CARVED[5])
        got[up > 0.9925] = rgb('#2a1c26')
        got[(up > 0.9925) & (np.abs(np.abs(U_) - 2.5) < 0.6)] = rgb(CARVED[2])
        return got
    h.dome(0, r, r, high - 2, rise, sewn, over=8, rim=(K.FELT[1], K.FELT[0], '#4a3a34'))
    h.fires.append((0, int(high + rise + S * r)))
    h.now = wall
    h.at(0)
    im = Q.door(34, 46, 5, [one[0], one[1], one[2], one[3], one[4]], True)
    h.solid(-21, 21, -6, 2, 0, 3, CARVED[2], CARVED[3], CARVED[4], flat='s')
    h.now = wall
    h.pic(im, -17, 2, 'door', 2)
    h.ways.append(0)
    if shop:
        h.posts((-32, 32), -30, 72)                                                              # a roof of striped felt before its door
        for i in range(8):
            h.solid(-36 + 9 * i, -27 + 9 * i, -32, 0, 72, 75, (one if i % 2 else K.FELT)[2], (one if i % 2 else K.FELT)[3], (one if i % 2 else K.FELT)[4])
    return h.done()


def coils(turn, up, light, U, V):
    """Straw, coiled and sewn, as the hives are made."""
    c = np.array([rgb(q) for q in STRAW], float)
    n = 10.0
    row, v = np.floor(up * n), np.mod(up * n, 1)
    k = 1.55 + light * 1.7 + 0.9 * (v > 0.5) - 1.5 * (v < 0.16)
    along = turn * 58 * np.sqrt(np.clip(1 - up * up, 0.02, 1))
    k += 0.7 * (_hash(np.floor(along / 3), row, 3) > 0.74) - 0.7 * (_hash(np.floor(along / 2), row, 5) > 0.86)
    k -= 1.2 * (np.mod(along + v * 5 + row * 5, 13) < 1.6)
    return c[np.clip(np.round(k), 0, 4).astype(int)]


def spotted(ramp, spots):
    """The skin of a toadstool: white warts on it. spots: [(round it, in parts of pi; how high, 0 to 1; how big)]"""
    def paint(turn, up, light, U, V):
        c = np.array([rgb(q) for q in ramp], float)
        k = 1.55 + light * 2.3 - 0.9 * (up < 0.07) + (_soft(U, V, 9, 6, 3) - 0.5) * 0.9
        got = c[np.clip(np.round(k), 0, 4).astype(int)]
        rho = np.sqrt(np.clip(1 - up * up, 0, 1))
        x, y = np.cos(turn) * rho, np.sin(turn) * rho
        w = np.array([rgb(q) for q in ('#a88a84', '#d8c4b4', '#f0e4d0', '#fffaf0')], float)
        for a, b, size in spots:
            q = math.sqrt(1 - b * b)
            dx, dy, dz = x - math.cos(a * math.pi) * q, y - math.sin(a * math.pi) * q, up - b
            d = np.sqrt(dx * dx + dy * dy + dz * dz) / size
            got[(d < 1.16) & (dz < 0)] = c[0]
            m = d < 1
            got[m] = w[np.clip(np.round(1.6 + light * 1.3 - 1.6 * (d > 0.78) * (dz < 0)), 0, 3).astype(int)][m]
        return got
    return paint


CAP = ['#6a1a2a', '#98262c', '#c43c34', '#de6048', '#f29070']
TAN = ['#5c3426', '#8a5230', '#b4763c', '#d49a50', '#eec47c']


def _stem(w, h):
    """What holds a toadstool up: pale, with fine lines down it."""
    yy, xx = np.mgrid[0:h, 0:w]
    c = np.array([rgb(q) for q in ('#a8927c', '#cdb89c', '#e4d4b8', '#f2e8d0', '#fbf6e6')], float)
    k = 2.6 - 1.1 * (_hash(xx // 2, yy // 23, 2) > 0.80) + 0.6 * (_hash(xx // 3, yy // 17, 5) > 0.80)
    return c[np.clip(np.round(k), 0, 4).astype(int)]


Q.MORE['stem'] = _stem


def _jars(w, h, seed=0):
    """A shop window full of honey."""
    from maps.shops import bottle, vitrine
    def jar(i):
        p = Pad(13, 14)
        p.box(1, 4, 11, 12, K.HONEY[2])
        p.box(1, 4, 4, 12, K.HONEY[4])
        p.box(9, 4, 11, 12, K.HONEY[1])
        p.box(2, 7, 10, 10, '#f8ecd2')
        p.box(1, 2, 11, 4, ('#c8503a', '#5c908a', '#8a5638')[i % 3])
        p.box(1, 2, 11, 3, ('#f09a70', '#a8c8b8', '#c48c5c')[i % 3])
        return p.ink()
    low = [(jar(i + seed), 11 + 13 * i, 0) for i in range((w - 8) // 13)]
    high = [(jar(i + 1 + seed), 11 + 13 * i, 1) for i in range((w - 8) // 13)]
    return vitrine(w, h, low + high, CARVED, shelf=(h - 4) // 2)


def honey(s=0):
    """Hazel's: honey. She lives in a hive, of coiled straw; beside it is the shop, every shelf of its window full of jars, and on its roof stands a pot as big as a bear."""
    from maps import mossshops as M
    from maps.shops import on_posts
    r = 46
    h = Lodge(s).at(14).wall(30, 114, 0, COT, 'boards').long_roof(34, 114, COT, 52, 24, SHAKES, over=7)
    h.at(14).pic(_jars(58, 32), 51, 9, 'window')
    h.awning(48, 112, 56, ['#8a4a1c', '#b8701e', '#e09a30', '#f0bc50', '#fbe08c'], 14)
    h.at(0).round_wall(0, r, r, 0, 60, 'cream boards')
    wall = h.now
    h.dome(0, r, r, 56, 78, coils, over=11, rim=(STRAW[1], STRAW[0], '#3e2226'))
    h.now = wall
    h.roundels([-33, 33], 26, 6, tower=(0, r)).door(0, c=1, r=20)
    im = trim_(M.pot())
    h.at(20).pic(on_posts(im), 76 - im.width // 2, COT + 12, 'emblem').at(0)
    return h.done()


def trim_(im):
    return im.crop(im.getbbox())


def healer(s=0):
    """Juniper's: what helps. Two toadstools have grown together here; in the red one she lives, in the brown one she sells, and under both caps her herbs are drying."""
    from maps.shops import AMBER, EMERALD, ROSY, RUBY, SKY, bottle, vitrine
    r = 37
    h = Lodge(s).round_wall(78, 31, 43, 0, 60, 'stem')
    side = h.now
    h.dome(78, 31, 43, 56, 34, spotted(TAN, [(0.30, 0.34, 0.15), (0.62, 0.56, 0.17), (0.84, 0.18, 0.11), (0.10, 0.66, 0.12), (0.46, 0.14, 0.10), (0.34, 0.84, 0.13)]), over=15, rim=('#e4cca4', '#c0a078', '#8a6a54', '#5c4440'))
    h.now = side
    shelf = [(bottle(c, k), 9 + 9 * i, 1) for i, (c, k) in enumerate(((RUBY, 0), (AMBER, 1), (EMERALD, 0), (SKY, 2)))] + [(bottle(c, k), 9 + 9 * i, 0) for i, (c, k) in enumerate(((EMERALD, 1), (ROSY, 2), (SKY, 0), (AMBER, 2)))]
    h.at(12).pic(vitrine(44, 38, shelf, CARVED, shelf=18), 59, 5, 'window', 4)
    h.at(0).round_wall(0, r, r, 0, 78, 'stem')
    wall = h.now
    h.dome(0, r, r, 74, 60, spotted(CAP, [(0.50, 0.46, 0.17), (0.22, 0.20, 0.13), (0.78, 0.22, 0.14), (0.08, 0.52, 0.13), (0.92, 0.56, 0.12), (0.36, 0.80, 0.13), (0.68, 0.82, 0.11), (0.50, 0.12, 0.09), (0.34, 0.50, 0.08), (0.66, 0.44, 0.09)]), over=26,
           rim=('#f0dcb4', '#d4b48c', '#a8866a', '#6e5048', '#4a3438'))
    h.smokestack(-26, r + 18, 74 + 60 + 4, 14, 12)
    h.now = wall
    for x, k in ((-25, 0), (25, 2)):                                                              # her herbs, drying under the cap
        h.carve(herbs(k).crop((0, 0, 20, 15)), x - 10, 44, r - math.sqrt(r * r - 25 * 25) - 6)
    h.at(0).door(0, c=3, r=20)
    return h.done()


def carver(s=0):
    """Ashfang's brother carves. Under the open roof beside his house stands what he is working on; over his door hang three that are done."""
    from maps import mossshops as M
    a, b = -60, 48
    h = Lodge(s).at(8)
    h.shed(50, 122, 52, 66, 22, CEDAR)
    h.at(0).wall(a, b, 0, 58, 'tarred').gable(a, b, 58, 56, 76, CEDAR, 'boards', heads='bear')
    h.smokestack(a + 20, 46, 58 + 54)
    h.shuttered([a + 27], 18, 'rust').door(18, c=0, r=21)
    h.at(0).pic(three_masks(), -6 - 31, 49, 'masks', 1)
    im = half_done()
    h.carve(im, 88 - im.width // 2, 2, 24)
    return h.done()


@functools.lru_cache(None)
def half_done():
    """A post on two trestles: a bear's head is out of the wood already, the rest is still a log; chips all round it."""
    p = Pad(58, 40)
    p.disc(28, 35, 27, 4.5, '#8a5a34')
    for i in range(26):
        p.dot(4 + 48 * _hash(i, 1, 3), 31 + 8 * _hash(i, 2, 3), CARVED[4 + i % 2])
    for x in (16, 46):
        p.line(x - 5, 34, x, 20, CARVED[1], 2)
        p.line(x + 5, 34, x, 20, CARVED[2], 2)
    for y in range(11, 23):
        v = (y - 16.5) / 6
        for x in range(18, 56):
            p.dot(x, y, LOG[max(0, min(5, int(round(3 - 2.2 * v - 1.2 * (_hash(x // 7, y, 2) > 0.8)))))])
    p.disc(55, 16.5, 2.6, 5.6, CARVED[4])
    p.disc(55, 16.5, 1.4, 3.4, CARVED[5])
    p.seal()
    p.over(head('bear'), 5, 9, 0)
    return p.seal().im


@functools.lru_cache(None)
def three_masks():
    p = Pad(62, 36)
    for x, y, kind in ((12, 12, 'wolf'), (48, 12, 'bear'), (30, 2, 'fox')):
        q = K.Pad(62, 40)
        K._face(q, x, y, kind)
        m = Pad(62, 36)
        m.im = q.im.crop((0, 0, 62, 36)).copy()
        p.over(m.seal().im, 0, 0, 2)
    return p.im


@functools.lru_cache(None)
def kite(wide=30, high=38, c=('rust', 'ochre', 'teal', 'cream'), tail=True):
    """One with four panels, a cross of laths, and bows on its tail."""
    p = Pad(wide + 2, high + (18 if tail else 2))
    cx, cy, top, foot = wide / 2 + 1, high * 0.36, 1, high
    for y in range(top, foot + 1):
        half = (wide / 2) * ((y - top) / (cy - top) if y < cy else (foot - y) / (foot - cy))
        for x in range(-int(half), int(half) + 1):
            k = PAINT[c[(x > 0) + 2 * (y > cy)]]
            p.dot(cx + x, y, k[1 if abs(x) > half - 1.2 and x > 0 else 4 if abs(x) > half - 1.4 else 3 if (x * 3 + y * 2) % 17 < 2 else 2 + (x < 0)])
    p.line(cx, top, cx, foot, CARVED[1])
    p.line(cx - wide / 2, cy, cx + wide / 2, cy, CARVED[1])
    if tail:
        for i in range(16):
            x = cx + 2.6 * math.sin(i * 0.5)
            p.dot(x, foot + i, CARVED[1])
            if i % 5 == 3:
                for d in (-2, -1, 1, 2):
                    p.dot(x + d, foot + i + (abs(d) > 1) * (-1 if d < 0 else 1), PAINT[c[i % 4]][3])
    return p.seal().im


def kites(s=0):
    """Dart's big sister makes kites. Three hang on her gable to be seen, and the biggest of all flies from her roof."""
    w = 104
    a, b = -w // 2, w // 2
    h = Lodge(s).wall(a, b, 0, 54, 'tarred').gable(a, b, 54, 62, 70, SHAKES, 'teal boards', heads='fox')
    h.smokestack(a + 20, 44, 54 + 56)
    h.pic(kite(22, 28, ('rust', 'ochre', 'cream', 'rust'), False), -11, 62, 'kite', 1)
    h.pic(kite(14, 18, ('cream', 'teal', 'ochre', 'teal'), False), -32, 53, 'kite', 1)
    h.pic(kite(14, 18, ('ochre', 'rust', 'rust', 'cream'), False), 17, 53, 'kite', 1)
    h.shuttered([-26], 16, 'rust').door(24, c=2, r=20)
    big = kite()
    h.carve(big, 30 - big.width // 2, 54 + 52, 34)
    return h.done()


def scutes(ramp=None, n=7):
    """A tortoise's shell: a row of plates along its back, one on both sides, small ones round its rim, each with rings in it."""
    ramp = ramp or K.SHELL

    def paint(turn, up, light, U, V):
        c = np.array([rgb(q) for q in ramp], float)
        rho = np.sqrt(np.clip(1 - up * up, 0, 1))
        x, y = np.cos(turn) * rho, np.sin(turn) * rho
        best, second, who = np.full(x.shape, 9.0), np.full(x.shape, 9.0), np.zeros(x.shape)
        pts = [(0.0, 0.0)] + [(0.52 * math.cos(math.tau * i / 6 + 0.52), 0.52 * math.sin(math.tau * i / 6 + 0.52)) for i in range(6)] + [(0.93 * math.cos(math.tau * i / 14 + 0.1), 0.93 * math.sin(math.tau * i / 14 + 0.1)) for i in range(14)]
        for i, (px, py) in enumerate(pts):
            d = np.hypot(x - px, y - py) * (1.0 if i < 7 else 1.28)
            closer = d < best
            second = np.where(closer, best, np.minimum(second, d))
            who = np.where(closer, i, who)
            best = np.where(closer, d, best)
        seam = second - best
        k = 2.4 + light * 2.4 - 2.4 * (seam < 0.045) + 0.9 * ((seam > 0.045) & (seam < 0.10)) - 0.8 * (np.abs(np.mod(best * 9, 1) - 0.5) < 0.16) + 0.5 * (_hash(who, 3, 1) > 0.6)
        got = c[np.clip(np.round(k), 0, len(ramp) - 1).astype(int)]
        green = (_soft(U, V, 19, 11, 7) > 0.70) & (up > 0.12)
        g = np.array([rgb(q) for q in GREEN], float)
        got[green] = g[np.clip(np.round(1.6 + light * 2.2 + (_hash(np.floor(U / 2), np.floor(V / 2), 2) - 0.5) * 1.6), 0, 5).astype(int)][green]
        return got
    return paint


def shellhouse(s=0, r=46, high=62, rise=52, wall='field', ramp=None, chimney=True):
    """The tortoise-folk roof their houses with the shells of their dead. It keeps the rain out, and nobody has to say goodbye."""
    h = Lodge(s).round_wall(0, r, r, 0, high, wall)
    w = h.now
    h.dome(0, r, r, high - 4, rise, scutes(ramp), over=12, rim=('#cdbb86', '#8c7c52', '#54482e', '#33281e'))
    if chimney:
        h.smokestack(r * 0.5, r + 12, high + rise + 6, 15, 12)
    h.now = w
    return h.roundels([-round(r * 0.78), round(r * 0.78)], 24, 6, tower=(0, r)).door(0, r=20 if r > 43 else 19).done()


def den(s=0, c=MOSS, heads='fox', front='boards', window=0):
    """A door into the hill: before the rock a small gable on logs, turf on it, and beside it a window in a ring of stones."""
    h = Lodge(s).at(0).wall(-32, 32, 0, 56, 'logs').gable(-32, 32, 56, 27, 20, c, front, over=7, front=7, rear=0, heads=heads)
    h.heart(0, 62)
    h.door(0, r=20)
    if window:
        im = roundel(8, (('#e8b04b', '#fff0a8')))
        h.carve(im, window * 56 - im.width // 2, 22, 4)
    return h.done()


def barn(s=0, c=CEDAR, w=136):
    """The bears' barn: logs below, red boards above, a door for a cart, hay behind the hatch."""
    a, b = -w // 2, w // 2
    h = Lodge(s).wall(a, b, 0, 56, 'tarred').gable(a, b, 56, 52, 92, c, 'rust boards', over=9, heads='bear')
    h.barn_door(0, 60, 48)
    z = h.V - 72
    m = (abs(h.U) < 12) & (z > 0) & (z < 22)
    h._put(m, '#33222e', -0.3)
    h._put(m & (z < 9 + 4 * _hash(np.floor(h.X / 3), 2, 3)), STRAW[3], -0.4)
    h._put(m & (z < 7) & (_hash(h.X, h.Y, 3) > 0.6), STRAW[1], -0.4)
    for lo, hi in ((-2, 0), (22, 24)):
        h._put((abs(h.U) < 15) & (z > lo) & (z < hi), CARVED[4], -0.5)
    for q in (-1, 1):
        h._put((h.U * q > 12) & (h.U * q < 15) & (z > 0) & (z < 22), CARVED[3], -0.5)
    h.now = h.part[GROUND - 30, MID + a + 12]
    return h.windows([a + 19, b - 19], 20, 'win2').done()


def sheet():
    """Every one of them, to look at."""
    return [cabin(1), cabin(2, SHAKES, 92, 'tarred', 'ochre boards', 'wolf', -1, 48, 'ochre'), cabin(3, HEATHER, 100, 'field', 'boards', 'fox', 1, 44, 'cream'), longhouse(1), longhouse(2, CEDAR, 200, 'tarred', 'bear', 2, shut='ochre'),
            porched(1), porched(2, SHAKES, 176, 'field', 'wolf', MOSS, shut='rust'), turfrow(1), turfrow(2, HEATHER, ('ochre', 'teal', 'rust'), 'fox'), store(1), store(2, MOSS, 'owl'), stump(1), stump(2, MOSS, 46, 84), rondel(1), rondel(2, MOSS, 46, 66, 'logs'),
            loft(1), loft(2, MOSS, 110, 'hare', 'field', 'tarred', 'teal'), hall(), tent(1), tent(2, 54, ('rust', 'ochre')), tent(3, 60, ('ochre', 'teal'), shop=True), honey(1), healer(2), carver(3), kites(5), shellhouse(1), shellhouse(2, 50, wall='logs'), den(1, window=1), den(2, window=-1), barn(1)]
