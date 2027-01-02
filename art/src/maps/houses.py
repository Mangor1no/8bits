"""Houses of any size and shape. The packs have four; a town of four shapes looks as if one builder had put it up in a week. So each one here is put together
out of parts: walls of stone, cobble, planks or plaster on timber, roofs along the street or with the gable to it, wings, dormers, sheds, thatch, doors, windows and chimneys.
**They are built for the people who live in them**, who are 33 to 35 px tall: a door is 45 high, a ground floor LOW, every floor over it UP. Nothing is scaled: every tile, plank and window has
the same size on a hut as on the inn.

**Each part is a solid with a place in space** (x to the right, y back from the front wall, z up), and the picture is what one sees of them from `SLANT` (25 degrees, maps/slant.py): a point is drawn
at z + SLANT * y over the ground line, and of two things in one pixel the nearer one is seen (`House.near`). So roofs meet in valleys, a chimney comes out of the slope it stands on and a dormer runs back
into the roof, without anybody having to draw it. (Laid over each other like paper they met in upright cuts, and hid half of their neighbours' windows and chimneys.) **Nothing is half hidden**:
`done` counts what is seen of each window, door, bell, sign and chimney, and refuses a house that covers one.

The sun stands high behind them: eaves, chimneys and dormers throw their shade down on what lies under them, in soft steps (`SOFT`); of two slopes the left one has more light."""
import functools
import math

import numpy as np
from PIL import Image

from maps import pieces as P
from maps.kit import rgb
from maps.slant import SLANT

W, H, MID, GROUND = 540, 470, 270, 446
LOW, UP = 52, 37                                                                 # px: how high the rooms are, below and above
COT, TOP = 62, 42                                                                # and where a roof comes down in front of them: its eaves hide the uppermost 11 px of a wall
RED = ['#4e1228', '#7c1c2c', '#a83030', '#cc4c36', '#ea7e5c']
STRAW = ['#5a3a26', '#86582e', '#b07c3a', '#d2a24e', '#ecca7c']
TEAL = ['#1e3a44', '#2c5660', '#3f7a80', '#5f9e9c', '#92c6ba']
BROWN = ['#3a2230', '#5c3834', '#805040', '#a27050', '#c89870']
WOOD = ['#3c2430', '#6a4028', '#94602f', '#bc843e', '#dfae5c']
FRAME = ['#4a2230', '#74382e', '#9c5236', '#c47c4c', '#e6b078']
PANE = P.PANE                                                                    # (cold blue: at night this is what is lit)
LEAVES = [['#3e2428', '#63392e', '#865038', '#a86a42', '#cc8e56'], ['#20332e', '#2f4f42', '#43705a', '#5e9272', '#8cb898'], ['#263250', '#364c78', '#4c6c9c', '#6c90bc', '#9cbcd8'],
          ['#401a2a', '#682838', '#8e3c44', '#b05a52', '#d48870'], ['#4e3220', '#7c5228', '#a47636', '#c89a4c', '#e6c278']]           # what doors are painted with


def _hash(a, b, s=0):
    v = np.sin(np.asarray(a) * 127.1 + np.asarray(b) * 311.7 + s * 74.7) * 43758.5453
    return v - np.floor(v)


SOFT = 0.6                                                                       # how much of a shade is left ("a little bit too harsh")


def soft(k):
    return k if k > 1 else 1 - (1 - k) * SOFT


def _picture(w, h):
    a = np.zeros((h, w, 4), np.uint8)
    y, x = np.mgrid[0:h, 0:w]

    def lay(m, c):
        a[m] = (*(rgb(c) if isinstance(c, str) else c), 255)
    return a, y, x, lay


def window(w, h, arch=0, cols=2, bar=0.5, wood=FRAME):
    """A window from in front: its lintel shades the panes, bars part them, the sill stands out."""
    a, y, x, lay = _picture(w, h)
    foot, u = h - 3, x + 0.5 - w / 2

    def shape(g):
        m = (x >= g) & (x < w - g) & (y >= g) & (y < foot)
        return m & ((y >= arch) | ((u / (w / 2 - g)) ** 2 + ((arch - y - 0.5) / (arch - g)) ** 2 < 1)) if arch else m
    frame, pane = shape(0), shape(2)
    below = lambda m, n: m & ~np.pad(m, ((n, 0), (0, 0)))[:h]                    # its upper n rows, whatever its shape
    lay(frame, wood[2])
    lay(frame & (x < 1), wood[3])
    lay(frame & (x >= w - 1), wood[1])
    lay(below(frame, 1), wood[4])
    lay(pane, PANE[2])
    lay(below(pane, 3), PANE[1])
    lay(below(pane, 1), PANE[0])
    level = 2 + round((foot - 2) * bar)
    for x0, y0 in [(round(2 + (w - 4) * i / cols), v) for i in range(cols) for v in (3, level + 1)]:      # the sky in each of them
        q = (x - x0) + (y - y0)
        here = pane & (x >= x0 + 1) & (x < x0 + (w - 4) // cols) & (y >= y0 + 1) & (y < y0 + (foot - 2) * 0.46)
        lay(here & (q >= 5) & (q <= 7), PANE[3])
        lay(here & (q == 6) & (y > y0 + 2), PANE[4])
    for i in range(1, cols):
        c = round(w * i / cols)
        lay(pane & (x == c - 1), wood[3])
        lay(pane & (x == c), wood[1])
    lay(pane & (y == level), wood[3])
    lay(pane & (y == level + 1), wood[1])
    for i, c in enumerate((wood[4], wood[3], wood[1])):
        lay(y == foot + i, c)
    return Image.fromarray(a, 'RGBA')


def door(w=26, h=45, arch=7, leaf=LEAVES[0], double=False, stone=None, glass=True):
    """A door that people walk upright through: planks, two bands of iron, a handle, a pane to look out by. `stone`: the arch round it is of stone, not of wood."""
    rim = 7 if stone else 3
    a, y, x, lay = _picture(w, h)
    foot, u = h, x + 0.5 - w / 2

    def shape(g):
        half, top = w / 2 - rim + g, rim - g
        m = (abs(u) < half) & (y >= top) & (y < foot)
        return m & ((y >= rim + arch) | ((u / half) ** 2 + ((rim + arch - y - 0.5) / (arch + g)) ** 2 < 1))
    hole, whole = shape(0), shape(rim)
    below = lambda m, n: m & ~np.pad(m, ((n, 0), (0, 0)))[:h]
    ring = whole & ~hole
    if stone:
        q = np.where(y >= rim + arch, (foot - y) // 8, 40 + np.floor(np.arctan2(rim + arch - y, u) * (w / 2) / 7)).astype(int)
        for k in range(3):
            lay(ring & ((q * 7 + (u > 0) * 3) % 3 == k), stone[1 + k])
        joint = ring & ((np.pad(q, ((1, 0), (0, 0)))[:h] != q) | (np.pad(q, ((0, 0), (1, 0)))[:, :-1] != q) & (y < rim + arch))
        lay(joint, stone[0])
        lay(below(whole, 1), stone[4])
    else:
        lay(ring, FRAME[1])
        lay(below(whole, 1), FRAME[4])
        lay(below(whole, 2) & ~below(whole, 1), FRAME[3])
        lay(ring & (abs(u) > w / 2 - 1) & (u < 0), FRAME[3])
    half = w / 2 - rim
    s = np.floor(u + half).astype(int)
    lay(hole, leaf[2])
    tone = (s // 5 * 5 + 3) % 4
    lay(hole & (tone == 1), leaf[3])
    lay(hole & (s % 5 == 0), leaf[1])
    lay(hole & (s % 5 == 1), leaf[3])
    lay(hole & (s % 5 == 1) & (tone == 1), leaf[4])
    lay(hole & ((x * 7 + y * 5) % 37 == 0), leaf[1])
    for b in (foot - 9, rim + arch + 7):                                         # iron
        lay(hole & (y >= b) & (y < b + 3), '#3c3a50')
        lay(hole & (y == b), '#80829e')
    lay(below(hole, 3), leaf[1])
    lay(below(hole, 1), leaf[0])
    if double:
        lay(hole & (abs(u) < 1), leaf[0])
    if glass:
        for c in ((-half / 2 - 0.5, half / 2 + 0.5) if double else (0,)):
            r = min(4, half / 2 - 1) if double else 5
            m = (abs(u - c) < r) & (y >= rim + 5) & (y < rim + arch + 6)
            lay(m & hole, leaf[0])
            m = (abs(u - c) < r - 1) & (y >= rim + 6) & (y < rim + arch + 5)
            lay(m & hole, PANE[2])
            lay(m & hole & (y == rim + 6), PANE[1])
            lay(m & hole & (u - c + y - rim - 6 > 1) & (u - c + y - rim - 6 < 4), PANE[3])
            lay(m & hole & (abs(u - c) < 0.6), leaf[0])
    hy = foot - 18
    for c in ((-2.5, 2.5) if double else (half - 3.5,)):
        lay((abs(u - c) < 1.1) & (y >= hy) & (y < hy + 4), '#e8b84a')
        lay((abs(u - c) < 1.1) & (y == hy), '#fff0a8')
        lay((abs(u - c) < 1.1) & (y == hy + 4), leaf[0])
    return Image.fromarray(a, 'RGBA')


BLUE = ['#4a4878', '#6a66a4', '#7a78b8', '#8c8ccc', '#b4b6e4']                    # the stone round the great doors
SAND = ['#8a7a80', '#c4b4ac', '#d8cabe', '#e8dccc', '#fbf6ea']


CHIMNEY = {'pot': ['#454f6c', '#5a6884', '#73839d', '#93a4ba', '#c0ccd9'], 'brick': ['#62333a', '#82463e', '#a45e46', '#c58058', '#e6b284'], 'stack': ['#4c3c44', '#645052', '#816a64', '#a08877', '#c8b096']}


@functools.lru_cache(None)
def parts():
    return {'win': window(20, 25), 'win2': window(18, 21), 'arch': window(18, 28, 9), 'small': window(14, 19, 7), 'attic': window(14, 16, 5), 'slit': window(10, 24, 5, 1)}


@functools.lru_cache(None)
def doors(kind, c):
    leaf = LEAVES[c % len(LEAVES)]
    return door(leaf=leaf) if kind == 'door' else door(34, 45, 6, leaf, True) if kind == 'gate' else door(44, 54, 14, leaf, True, BLUE if kind == 'hall' else SAND)


# ---- what things are made of: a colour for each pixel of (h, w)

def tiles(ramp, ty, x, seed=0):
    """Tiles in rows, `ty` down the roof."""
    row = np.floor(ty / 5).astype(int)
    q = x + (row % 2) * 3
    col, u, v = np.floor(q / 6).astype(int), q % 6, ty % 5
    n = _hash(row, col, seed)
    k = 2 + (n > 0.62).astype(int) - (n < 0.16)
    k = np.where((v == 0) & (u >= 1) & (u <= 3) & (n > 0.25), k + 1, k)
    k = np.where(u == 0, k - 1, k)
    k = np.where(v == 4, 1 - ((u == 0) | (u == 5)), k)
    return np.array([rgb(c) for c in ramp], float)[np.clip(k, 0, 4)]


def straw(ty, x, seed=0):
    """Thatch: strands that run down, in layers."""
    n = _hash(np.floor(x), np.floor((ty + _hash(np.floor(x), 1, seed) * 9) / 9), seed)
    k = np.where(n > 0.84, 4, np.where(n > 0.5, 3, np.where(n > 0.2, 2, 1)))
    layer = (ty + 2 * np.sin(x * 0.5)) % 15
    k = np.where(layer < 2, k - 1, k)
    return np.array([rgb(c) for c in STRAW], float)[np.clip(k, 0, 4)]


def _blocks(cols, joint, w, h, high, least, most, seed):
    r = np.random.default_rng(seed)
    im = np.zeros((h, w, 3))
    c = [np.array(rgb(q), float) for q in cols]
    for j in range(0, h, high):
        x = -int(r.integers(0, most))
        while x < w:
            n = int(r.integers(least, most))
            t = c[1 + int(r.integers(0, len(c) - 2))]
            a, b = max(0, x), min(w, x + n)
            if b > a:
                im[j:j + high, a:b] = t
                im[j:j + 1, a:b] = c[min(len(c) - 1, len(c) - 1 if r.random() < 0.4 else len(c) - 2)]
                im[min(h, j + high) - 1, a:b] = c[0]
                im[j:j + high, a] = c[0]
            x += n
    return im


MORE = {}                                                                        # what other builders' walls are made of: {kind: f(w, h)} (maps/lodges.py)


@functools.lru_cache(None)
def stuff(kind, w=540, h=160):
    if kind in MORE:
        return MORE[kind](w, h)
    if kind == 'stone':
        return _blocks(['#3a4658', '#55667c', '#5f7288', '#687c92', '#8298ac'], None, w, h, 8, 10, 21, 3)
    if kind == 'white':
        return _blocks(['#a89aa2', '#dccfca', '#e6dbd2', '#eee6da', '#fbf6ea'], None, w, h, 10, 13, 25, 9)
    if kind == 'brick':
        im = np.tile(np.array(rgb('#e0b982'), float), (h, w, 1))
        b = _blocks(['#45407a', '#5f5aa0', '#7470b8', '#8884ca', '#a4a2de'], None, w, h, 6, 10, 17, 5)
        yy, xx = np.mgrid[0:h, 0:w]
        on = _hash(yy // 6, (xx + (yy // 6) * 6) // 16, 2) > 0.70
        return np.where(on[..., None], b, im)
    if kind == 'cobble':
        r = np.random.default_rng(4)
        yy, xx = np.mgrid[0:h, 0:w]
        n = w * h // 92
        px, py, tone = r.uniform(0, w, n), r.uniform(0, h, n), r.integers(0, 3, n)
        best, second, who = np.full((h, w), 1e9), np.full((h, w), 1e9), np.zeros((h, w), int)
        for i in range(n):
            y0, y1, x0, x1 = max(0, int(py[i]) - 34), int(py[i]) + 35, max(0, int(px[i]) - 34), int(px[i]) + 35
            s = np.s_[y0:y1, x0:x1]
            d = np.hypot(xx[s] - px[i], (yy[s] - py[i]) * 1.25)
            closer = d < best[s]
            second[s] = np.where(closer, best[s], np.minimum(second[s], d))
            who[s] = np.where(closer, i, who[s])
            best[s] = np.where(closer, d, best[s])
        c = np.array([rgb(q) for q in ('#4a3a42', '#7a6262', '#8a7068', '#9a8074', '#b89e8c')], float)
        k = 1 + tone[who]
        k = np.where((xx - px[who]) + (yy - py[who]) < -3, k + 1, k)
        k = np.where(second - best < 1.3, 0, k)
        return c[k]
    if kind in ('planks', 'red', 'grey'):
        ramp = {'planks': ['#5c3428', '#8a5630', '#a86c36', '#bc7e3e', '#d49c58'], 'red': ['#4a1a2a', '#7a2a30', '#963a36', '#a84a3e', '#c46a52'], 'grey': ['#3c3848', '#5c566a', '#726a7c', '#847c8a', '#a49aa4']}[kind]
        c = np.array([rgb(q) for q in ramp], float)
        im, x, r = np.zeros((h, w, 3)), 0, np.random.default_rng(6)
        while x < w:
            n, t = int(r.integers(6, 11)), int(r.integers(1, 4))
            im[:, x:x + n] = c[t]
            im[:, x:x + 1] = c[min(4, t + 1)]
            im[:, min(w, x + n) - 1] = c[0]
            for _ in range(5):
                y = int(r.integers(0, h))
                im[y:y + int(r.integers(3, 9)), min(w - 1, x + 1 + int(r.integers(0, max(1, n - 3))))] = c[max(1, t - 1)]
            x += n
        return im
    base = {'cream': '#ecdcb8', 'rose': '#e2b8a0', 'sky': '#c4d0dc', 'ochre': '#e0b870', 'sage': '#c8d0a4'}[kind]
    im = np.tile(np.array(rgb(base), float), (h, w, 1))
    yy, xx = np.mgrid[0:h, 0:w]
    spot = _hash(yy // 3, xx // 5, 8) > 0.93
    im[spot] *= 0.94
    return im


S = SLANT
FAR = 1e9
STRICT = True                                                                    # no house may hide half a window


def bent(im, off, r):
    """A window in a round wall, its middle `off` px beside the wall's: the farther aside it is, the narrower it looks (columns of glass go that are like their neighbours, never a bar, never the frame), and its sill
    follows the courses of the stones. Put there flat it hung over the corner of the house ("Bug in potion house window"). -> the picture, and how many px its lowest column lies higher than the wall's middle would have it"""
    im, a, half = np.array(im.convert('RGBA')), math.asin(off / r), im.width / 2 / r
    wide = round(r * (math.sin(min(1.5, a + half)) - math.sin(max(-1.5, a - half))))
    while im.shape[1] > wide:
        w = im.shape[1]
        like = np.abs(np.diff(im.astype(int), axis=1)).sum((0, 2)).astype(float)
        like[:3] = like[-3:] = like[w // 2 - 2:w // 2 + 2] = np.inf
        im = np.delete(im, int(np.argmin(like)) + 1, 1)
    w = im.shape[1]
    up = [round(S * (r - math.sqrt(r * r - min(r - 1, abs(off - w // 2 + i + 0.5)) ** 2))) for i in range(w)]
    got = np.zeros((im.shape[0] + max(up) - min(up), w, 4), np.uint8)
    for i, z in enumerate(up):
        got[max(up) - z:max(up) - z + im.shape[0], i] = im[:, i]
    return Image.fromarray(got, 'RGBA'), min(up)


class House:
    def __init__(self, seed=0):
        self.a = np.zeros((H, W, 4))
        self.seed, self.fires, self.ways, self.sills = seed, [], [], []
        self.near = np.full((H, W), FAR)                                         # how far back lies what one sees in each pixel,
        self.part, self.kinds = np.zeros((H, W), int), [' ']                     # which part of the house it is: 'w' a wall, 'r' a roof, 'f' a floor,
        self.own, self.whole = np.zeros((H, W), int), []                         # and which window, door or sign: those must be seen whole
        self.tiled = np.zeros((H, W), bool)                                      # what of it is roof: there snow lies
        self.back, self.deep, self.now = 0, 0, 0                                 # px: how far back the wall stands that is worked at; how deep the house is; the part in hand
        self.Y, self.X = np.mgrid[0:H, 0:W]
        self.U, self.V = self.X + 0.5 - MID, GROUND - self.Y - 0.5               # px to the right of its middle, and over the line on which it stands

    # ---- how anything gets into the picture
    def _put(self, mask, colour, depth, kind=None, roof=False):
        """What lies nearer than all that is there already is seen. `kind`: it is a new part of the house."""
        if kind:
            self.kinds.append(kind)
            self.now = len(self.kinds) - 1
        depth = np.broadcast_to(depth, mask.shape)
        m = mask & (depth <= self.near + 1e-6)
        self.a[m, :3] = np.clip(colour[m], 0, 255) if getattr(colour, 'ndim', 0) == 3 else np.array(rgb(colour), float)
        self.a[m, 3] = 255
        self.near[m], self.part[m], self.tiled[m], self.own[m] = depth[m], self.now, roof, 0
        return m

    def _paint(self, mask, colour):
        """On the part in hand only."""
        m = mask & (self.part == self.now)
        self.a[m, :3] = colour[m] if getattr(colour, 'ndim', 0) == 3 else np.array(rgb(colour), float)

    def _dim(self, mask, k):
        k = soft(k)
        here = mask & (self.a[..., 3] > 0)
        here[here] = ~STAINED(self.a[here])                                      # (glass keeps its colours, or it would not burn at night)
        self.a[here, :3] = np.minimum(255, self.a[here, :3] * np.array([k, k * 0.98, min(1, k + 0.06) if k < 1 else k]))

    def at(self, back):
        """What comes now stands so far back."""
        self.back = back
        return self

    def solid(self, x0, x1, y0, y1, z0, z1, front, top, edge=None, kind='w', flat='f'):
        """A block: its front at y0, its top at z1. `edge`: a line of light where they meet. `flat`: 's', a step: the house's own shade doesn't darken it."""
        x = (self.U > x0) & (self.U < x1)
        z = self.V - S * y0
        self._put(x & (z > z0) & (z < z1), front, y0, kind)
        y = (self.V - z1) / S
        self._put(x & (y >= y0) & (y <= y1), top, y, flat)
        if edge:
            self._put(x & (abs(z - z1 + 0.5) < 0.5), edge, y0 - 0.1)
        self.deep = max(self.deep, y1)
        return self

    def pic(self, im, x0, up, name='', back=0.0):
        """A picture on the wall in hand: its left edge at x0, its lower edge `up` over the ground that the wall stands on."""
        im = np.array(im.convert('RGBA'), float)
        h, w = im.shape[:2]
        x, y = int(MID + x0), int(GROUND - round(S * self.back) - up - h)
        on, s = im[..., 3] > 128, np.s_[y:y + h, x:x + w]
        m = on & (self.back - back <= self.near[s] + 1e-6)
        self.a[s][m] = im[m]
        self.near[s][m] = self.back - back
        self.own[s][m] = 0
        if name is not None:                                                     # (None: something may stand before it, a rail before a balcony's door)
            self.whole.append((name, int(on.sum())))
            self.own[s][m] = len(self.whole)
        self.part[s][m] = self.now
        self.tiled[s][m] = False
        return self

    # ---- walls
    def wall(self, x0, x1, up, high, kind, beams=False, plinth=None):
        z = self.V - round(S * self.back)
        m = (self.U > x0) & (self.U < x1) & (z > up) & (z < up + high)
        self._put(m, self._tex(kind, x0 + MID, GROUND - round(S * self.back) - up), self.back, 'w')
        if beams:
            self.frame(x0, x1, up, up + high)
        mine = m & (self.part == self.now)
        self._dim(mine & ((self.U < x0 + 4) | (self.U > x1 - 4)), 0.86)              # its corners
        self._dim(mine & (z < up + 12), 0.90)
        if up == 0 if plinth is None else plinth:
            foot = (self.U > x0 - 1) & (self.U < x1 + 1) & (z > 0)
            self._put(foot & (z < 6), '#cdb49c', self.back - 1, 'w')
            self._paint(foot & (z < 6) & (z > 4), '#f6e6c8')
            self._paint(foot & (z < 6) & ((self.X - int(x0 + MID)) % 23 == 11), '#8a6e68')
        return self

    def _tex(self, kind, x0, y1):
        t = stuff(kind)
        return t[(self.Y - int(y1)) % t.shape[0], (self.X - int(x0) + self.seed * 31) % t.shape[1]]

    def frame(self, x0, x1, z0, z1, step=36):
        """Timber on plaster: posts, a rail, a brace at each end."""
        z, x = self.V - round(S * self.back), self.U
        inside = (x > x0) & (x < x1) & (z > z0) & (z < z1)

        def beam(m, lit, low):
            self._paint(inside & m, '#7a4a2c')
            self._paint(inside & lit, '#a8703c')
            self._paint(inside & low, '#5c3424')
        n = max(2, round((x1 - x0) / step))
        for i in range(n + 1):
            a = round(x0 + (x1 - 4 - x0) * i / n)
            beam((x > a) & (x < a + 4), (x > a) & (x < a + 1), (x > a + 3) & (x < a + 4))
        for b in (z0, z1 - 4):
            beam((z > b) & (z < b + 4), (z > b + 3) & (z < b + 4), (z > b) & (z < b + 1))
        for s, a in ((1, x0 + 3), (-1, x1 - 3)):                                 # a brace in both its upper corners, beside the windows
            q = (x - a) * s + (z1 - 3 - z)
            self._paint(inside & (abs(q - 13) < 1.9) & ((x - a) * s >= 0) & (z <= z1 - 3), '#7a4a2c')

    # ---- roofs
    def _skin(self, d, t, ramp, thatch, light, seed=0):
        """Tiles or thatch: `d` px down from the ridge, `t` px along it."""
        d, t = np.floor(np.clip(d, -99, 999)), np.floor(np.clip(t, -999, 1999))
        if hasattr(ramp, 'skin'):                                                  # (another builder's roof: lodges.Skin)
            return ramp.skin(d, t, self.seed + seed, np.broadcast_to(light, d.shape))
        return (straw(d, t, self.seed + seed) if thatch else tiles(ramp, d, t, self.seed + seed)) * np.broadcast_to(light, d.shape)[..., None]

    def _edge(self, mask, z, depth, thatch):
        """The edge of a roof, which looks at us: a board, or a hand's breadth of straw. `z`: px under the tiles."""
        if thatch:
            n = _hash(self.X, 5, self.seed)
            self._put(mask & (z > 0) & (z < 5.5 + 1.6 * n), straw(z * 3 + 40, self.X, self.seed + 2) * 0.74, depth, None, True)
        else:
            self._put(mask & (z > 0) & (z < 4), '#6a3c28', depth)
            self._paint(mask & (z > 0) & (z < 1.01), '#b0763c')
            self._paint(mask & (z > 3) & (z < 4), '#3e2226')

    def long_roof(self, x0, x1, eave, deep, rise, ramp, hip=0, over=6, thatch=False):
        """A roof along the street, over a house that is `deep`: its ridge runs from west to east, `rise` over the eaves. `hip`: its ends are not gables but fall to the sides as well, so far in."""
        U, V, y0 = self.U, self.V, self.back
        p, a, b, yr, zr = rise / (deep / 2), x0 - over, x1 + over, y0 + deep / 2, eave + rise
        low, front, rear = eave - p * over, y0 - over, y0 + deep + over              # where its edge runs
        top, foot = zr + S * yr, low + S * front                                    # where one sees its ridge, and its edge
        y = front + (V - foot) / (p + S)
        z = low + p * (y - front)
        edge = np.minimum(U - a, b - U)
        near = (edge > 0) & (y >= front) & (y <= yr)
        t = np.clip((V - foot) / (top - foot), 0, 1)                                # light at the ridge, darker towards the eaves
        light = np.where(t > 0.72, 1.07, np.where(t < 0.24, 0.90, 1.0))
        ends = None
        if hip:
            q = (zr - low) / (hip + over)
            near &= z <= low + q * edge
            zs = low + q * edge
            ys = (V - zs) / S
            ends = (edge > 0) & (zs <= zr) & (ys >= front + (zs - low) / p) & (ys <= rear - (zs - low) / p)
        self._put(near, self._skin(top - V, self.X, ramp, thatch, light), y, 'r', True)
        if ends is not None:
            self._put(ends, self._skin(hip + over - edge, self.Y, ramp, thatch, np.where(U < (a + b) / 2, 1.10, 0.76), 2), ys, None, True)
        self._edge((U > a) & (U < b), foot - V, front, thatch)                         # its edge
        if not thatch and not getattr(ramp, 'soft', False):
            self._put((U > a) & (U < b) & (V > foot - 1.5) & (V < foot + 0.5) & ((self.X - int(a + MID)) % 6 < 5), rgb_of(ramp[1]), front - 0.1, None, True)
        cap, inner = STRAW if thatch else ramp, edge > (hip + over if hip else 0) + 999 * getattr(ramp, 'soft', False)      # (turf has no ridge of tiles)
        self._put(inner & (V > top - 1) & (V < top + 2), cap[4], yr - 1, None, True)      # the ridge, and what it throws
        self._put(inner & (V > top - 1) & (V < top + 2) & ((self.X - int(a + MID)) % 9 == 4), cap[2], yr - 1, None, True)
        self._put(inner & (V > top - 3) & (V < top - 1), cap[1], yr - 1, None, True)
        if hip and not getattr(ramp, 'soft', False):                             # the ridges that run down to its corners
            along = edge / (hip + over)
            for v0, k in ((foot, 4), (low + S * rear, 3)):
                m = (edge > 0) & (along < 1) & (abs(V - v0 - (top - v0) * along) < (1.5 if (top - v0) / (hip + over) > 0.8 else 1.1))
                self._put(m & (near | ends), cap[k], np.where(near, y, ys) - 1, None, True)
        elif not hip:                                                            # a board along each end
            for m, c in ((U < a + 1, '#b0763c'), ((U > a + 1) & (U < a + 3), '#7a4a2c'), ((U > b - 3) & (U < b - 1), '#6a3c28'), (U > b - 1, '#4e2c24')):
                self._put((edge > 0) & m & (V > foot - 3) & (V < top + 1), STRAW[1] if thatch else c, np.minimum(y, yr) - 1)
        self.deep = max(self.deep, y0 + deep)
        return self

    def gable(self, x0, x1, eave, rise, deep, ramp, kind='cream', over=6, front=6, rear=4, thatch=False, beams=False):
        """A house with its gable to the street: its wall runs up to a point, and from there its ridge runs back."""
        U, V, y0 = self.U, self.V, self.back
        mid, half = (x0 + x1) / 2, (x1 - x0) / 2
        p, d = rise / half, abs(U - mid)
        z = eave + rise - p * d
        zw = V - round(S * y0)
        wall = (d < half) & (zw > eave) & (zw < z)
        self._put(wall, self._tex(kind, x0 + MID, GROUND - round(S * y0) - eave), y0, 'w')
        if beams:
            self._paint(wall & ((d < 2.1) | (zw < eave + 4) | (abs(zw - eave - rise * 0.5) < 2)), '#7a4a2c')
            self._paint(wall & ((zw > eave + 3) & (zw < eave + 4) | (abs(zw - eave - rise * 0.5 - 1.5) < 0.5) | (U > mid - 2.1) & (U < mid - 1)), '#a8703c')
        y = (V - z) / S
        roof = (d < half + over) & (y >= y0 - front) & (y < y0 + deep + rear)
        light = np.where(U < mid, 1.10, 0.77) * np.where(d < half * 0.3, 1.05, 1.0) * np.where(d > half + over - 2, 0.74, 1.0)
        self._put(roof, self._skin(d, V, ramp, thatch, light), y, 'r', True)
        v = V - S * (y0 - front)
        self._edge(d < half + over, z - v, y0 - front - 0.1, thatch)                       # the boards along its edge
        cap = STRAW if thatch else ramp                                          # the ridge: a row of its own tiles, over both slopes
        for i, k in () if getattr(ramp, 'soft', False) else zip(range(-3, 3), getattr(ramp, 'cap', (3, 4, 4, 3, 2, 1))):
            m = (self.X == int(mid + MID) + i) & (V > eave + rise + S * (y0 - front) - 2) & (V < eave + rise + S * (y0 + deep + rear) + 1)
            self._put(m, cap[k], np.minimum(y, y0 - front + (V - eave - rise - S * (y0 - front)) / S) - 1, None, True)
            self._put(m & ((self.Y - 3) % 9 == 8), cap[max(0, k - 2)], np.minimum(y, y0 - front + (V - eave - rise - S * (y0 - front)) / S) - 1, None, True)
        self.deep = max(self.deep, y0 + deep)
        return self

    def cone(self, x, r, yc, low, high, ramp, over=7):
        """A round roof over a wall of the radius `r`, whose middle lies at (x, yc): its edge `low` over the ground, its tip `high` over that."""
        R, U, V = r + over, self.U - x, self.V
        k = high / R
        q = low + high + S * yc - V
        root = (q * k) ** 2 - (k * k - S * S) * (q * q + (S * U) ** 2)
        rho = np.where((root >= 0) & (q > 0), (q * k - np.sqrt(np.maximum(0, root))) / (k * k - S * S), FAR)     # how far from its middle, on the slope that we see
        m = rho <= R
        y = yc - (q - k * np.minimum(rho, R)) / S
        turn = np.arccos(np.clip(U / np.maximum(rho, 0.5), -1, 1))                  # round it: 0 at its right, pi at its left
        row = np.floor(rho * (k + S) / 5)
        light = np.where(turn > 1.9, 1.10, np.where(turn < 0.7, 0.70, np.where(turn < 1.25, 0.84, 1.0))) * np.where(rho > R - 1.8, 0.76, 1.0)
        self._put(m, self._skin(rho * (k + S), np.floor(turn * np.maximum(row, 1) * 5 / (k + S) + 300), ramp, False, light), y, 'r', True)
        rim = yc - np.sqrt(np.maximum(0, R * R - U * U))
        z = V - S * rim
        self._put((abs(U) < R) & (z > low - 3) & (z < low + 0.5), '#4e2c24', rim - 0.1)
        self.finial(x, yc, low + high)
        return self

    def finial(self, x, yc, z):
        """A ball on a rod."""
        v, u = self.V - z - S * yc, self.U - x
        for h, half in ((0, 1), (1, 1), (2, 1), (3, 1), (4, 1), (5, 1), (6, 1), (7, 1), (8, 2), (9, 2), (10, 2), (11, 1)):
            self._put((abs(u) < half) & (v > h - 1) & (v < h), '#d9a441', yc - 2)
            self._put((u > -half) & (u < -half + 1) & (v > h - 1) & (v < h), '#ffe08a', yc - 2)
        return self

    def round_wall(self, x, r, yc, up, high, kind, top=None, light=1.0):
        """The wall of something round, its middle at (x, yc); its foot is an arc, for one sees the ground from above. `top`: the colour of the floor on it."""
        U = self.U - x
        u = U / r
        bow = np.sqrt(np.clip(1 - u * u, 0, 1)) * r
        z = self.V - S * (yc - bow)
        t = stuff(kind)
        k = np.where((u < -0.3) & (u > -0.8), 1.05, np.where(u > 0.88, 0.72, np.where(u > 0.66, 0.80, np.where((u > 0.35) | (u < -0.92), 0.92, 1.0)))) * light
        tex = t[(np.floor(400 * t.shape[0] - z)).astype(int) % t.shape[0], np.floor(np.arcsin(np.clip(u, -1, 1)) * r + 400).astype(int) % t.shape[1]] * k[..., None]
        self._put((abs(u) < 1) & (z > up) & (z < up + high), tex, yc - bow, 'w')
        wall = self.now
        if top:
            y = (self.V - up - high) / S
            self._put(U ** 2 + (y - yc) ** 2 < r * r, top, y, 'f')
        self.now = wall
        self.deep = max(self.deep, yc + r)
        return self

    # ---- what is in the walls and on the roofs
    def windows(self, xs, up, kind='win', flowers=False, tower=None):
        """`tower`: (its middle, its radius), if the wall is round: then they bend with it."""
        im = parts()[kind]
        for x in xs:
            x, one = int(x), im
            if flowers:                                                          # a box of flowers under it
                one = Image.new('RGBA', (22, im.height + 5))
                one.paste(im, (11 - im.width // 2, 0))
                h = im.height
                one.paste((*rgb('#6a4028'), 255), (0, h, 22, h + 5))
                one.paste((*rgb('#a8703c'), 255), (0, h, 22, h + 1))
                for i in range(10):
                    one.paste((*rgb(('#4c7a3a', '#e85a5a', '#4c7a3a', '#ffd060', '#6a9a4a')[(i + self.seed) % 5]), 255), (1 + i * 2, h - 2 + i % 2 * 2, 3 + i * 2, h + i % 2 * 2))
            low = 0
            if tower:
                one, low = bent(one, x - tower[0], tower[1])
            self.pic(one, x - one.width // 2, up - 5 * bool(flowers) + low, f'window at {x}, {up}')
            if up < 24 and not self.back:
                self.sills.append(x)
        return self

    def door(self, x, kind='door', c=None, n=0, out=0):
        """A door, and what one steps on before it: `n` steps, which begin `out` px before the wall."""
        im, x, back, wall = doors(kind, self.seed if c is None else c), int(x), self.back, self.now
        n, half = n or (2 if kind in ('hall', 'great') else 1), im.width / 2
        wall = self.part[int(GROUND - round(S * back) - 3 * n - 20), int(MID + x)]
        for i in range(n):
            w = half + 2 + 4 * (n - 1 - i) - (kind in ('door', 'gate'))
            self.solid(x - w, x + w, back - out - 7 * (n - i), back, 3 * i, 3 * i + 3, '#a88c80', '#dcc8b0', '#f6e6c8', flat='s')
        self.now = wall                                                          # (the door is the wall's, not its step's)
        self.pic(im, x - im.width // 2, 3 * n, f'door at {x}', 1.5)
        self.ways.append(x)
        return self

    def shutters(self, xs, up, c='#4c7a5a'):
        z = self.V - round(S * self.back)
        for x in xs:
            for s in (-15, 10):
                here = (self.U > x + s) & (self.U < x + s + 5) & (z > up + 1) & (z < up + 22)
                self._paint(here, c)
                self._paint(here & (self.U > x + s + 1) & (self.U < x + s + 4) & (np.floor(z) % 3 == 0), '#2f5542')
        return self

    def barn_door(self, x, wide, high):
        z = self.V - round(S * self.back)
        self._put((abs(self.U - x) < wide / 2 + 3) & (z > 0) & (z < high + 3), '#e8d4a8', self.back - 0.3)
        m = (abs(self.U - x) < wide / 2) & (z > 0) & (z < high)
        self._put(m, self._tex('planks', x + MID, GROUND), self.back - 0.3)
        for s in (-1, 1):
            q, t = (self.U - x) * s / (wide / 2), z / high
            self._paint(m & (q > 0) & ((abs(q - t) < 0.12) | (abs(q - 1 + t) < 0.12) | (q > 0.86) | (t < 0.08) | (t > 0.92)), '#e8d4a8')
        self._paint(m & (abs(self.U - x) < 1), '#4a2a28')
        self.ways.append(x)
        return self

    def chimney(self, x, y, top, kind='pot', fire=True, wide=16, deep=13):
        """It comes out of the roof `y` behind the wall in hand, and ends `top` over the ground. What of it is below the slope, is inside the house."""
        R = [np.array(rgb(c), float) for c in CHIMNEY['brick' if kind == 'pot' and (self.seed + int(x)) % 3 == 0 else kind]]
        y, u = self.back + y, self.U - x
        z = self.V - S * y
        row, col = np.floor((top - z) / 5).astype(int), np.floor(u + 400).astype(int)
        v, h = np.floor(top - z).astype(int) % 5, (col + row % 2 * 4) % 8
        k = np.where((v == 4) | (h == 0), 1, np.where((v == 0) & (h < 6), 3, 2))
        k = np.where((u < -wide / 2 + 1) | (u > wide / 2 - 1), 1, k)
        k = np.where(z > top - 6, 0, k)                                            # (the shade of its cap)
        got = self._put((abs(u) < wide / 2) & (z > 0) & (z < top - 4), np.array(R)[k], y, 'w')
        cap, z, lid = abs(u) < wide / 2 + 2, self.V - S * (y - 2), (self.V - top) / S
        want = cap & (z > top - 4) & (z < top)
        got |= self._put(want, CHIMNEY_TONE(R, 2), y - 2)
        flat = cap & (lid >= y - 2) & (lid < y + deep)
        got |= self._put(flat, CHIMNEY_TONE(R, 3), np.maximum(lid, y - 2), 'f')
        rim = flat & ((z < top + 1) | (lid > y + deep - 2.2))
        self._put(rim, CHIMNEY_TONE(R, 4), np.maximum(lid, y - 2))
        hole = flat & (abs(u) < wide / 2 - 2.5) & (lid > y + 0.6) & (lid < y + deep - 3.4)
        self._put(hole, CHIMNEY_TONE(R, 0, 0.66), np.maximum(lid, y - 2))
        self.whole.append((f'chimney at {x}', int((got | want | flat).sum())))
        self.own[got & (self.near <= y + deep)] = len(self.whole)
        self.deep = max(self.deep, y + deep)
        if fire:
            self.fires.append((x, int(top + S * (y + deep / 2))))
        return self

    def dormer(self, x, y, eave, deep, rise, ramp, wide=22, kind='attic', wall='cream'):
        """A small window house on a roof along the street (`eave`, `deep` and `rise` are the roof's): its front `y` behind the wall, its own roof runs back into the great one."""
        keep, slope = self.back, rise / (deep / 2)
        im = parts()[kind]
        sill = math.ceil(eave + slope * y) + 2
        high = im.height + 3
        self.at(keep + y)
        self.wall(x - wide / 2, x + wide / 2, sill - 4, high + 4, wall, plinth=False)
        self.gable(x - wide / 2, x + wide / 2, sill + high, wide * 0.30, deep / 2 - y - 2, ramp, wall, over=3, front=3, rear=0)
        self.windows([x], sill, kind)
        self.at(keep)
        return self

    def awning(self, x0, x1, up, ramp, deep=18):
        """Cloth over a shop's window: one looks down on it."""
        z = self.V - round(S * self.back)
        for i in range(deep):
            a, b = x0 - i // 7, x1 + i // 7
            here = (z > up - i - 1) & (z < up - i) & (self.U > a) & (self.U < b)
            on = (np.floor(self.U - x0).astype(int) // 8) % 2 == 0
            hang, n = i > deep - 7, np.floor(self.U - x0).astype(int) % 8
            if i >= deep - 2:
                here &= ~np.isin(n, (0, 7) if i == deep - 2 else (0, 1, 6, 7))
            one, two = (ramp[4], '#ffffff') if i < 3 or i == deep - 6 else (ramp[2], '#d8c8c0') if hang else (ramp[3], '#f6ecd8')
            self._put(here & on, one, self.back - 1 - i * 0.6)
            self._put(here & ~on, two, self.back - 1 - i * 0.6)
        return self

    def shed(self, x0, x1, deep, eave, rise, ramp, glow=False):
        """A roof on posts, leaning on the house: open in front, so that one sees its floor and its back wall."""
        y0 = self.back
        self.solid(x0 + 2, x1 - 2, y0, y0 + deep, -1, 0.5, '#4c3234', '#6a4a3c', kind='f')
        self.at(y0 + deep)
        self.wall(x0 + 2, x1 - 2, 0, eave, 'planks', plinth=False)
        self._dim(self.part == self.now, 0.30)
        self.at(y0)
        if glow:                                                                 # a forge: its hearth with the fire in it, an anvil on its block
            self.solid(x0 + 7, x0 + 39, y0 + 6, y0 + 34, 0, 13, '#6a5862', '#8a7680', '#b4a0a6')
            for a, b, c in ((4, 4, '#3c2024'), (6, 6, '#e8602c'), (8, 9, '#ffb040'), (12, 12, '#fff2b0')):
                y = (self.V - 13) / S
                self._put((self.U > x0 + 7 + a) & (self.U < x0 + 39 - a) & (y > y0 + 6 + b) & (y < y0 + 34 - b), c, y - 0.1)
            self.solid(x0 + 56, x0 + 66, y0 + 9, y0 + 17, 0, 9, '#7e4e2c', '#94602f')
            self.solid(x0 + 51, x0 + 71, y0 + 7, y0 + 18, 9, 14, '#8490ac', '#b0bccc', '#dce4ee')
        self.long_roof(x0, x1, eave, deep, rise, ramp, over=4)
        for x in (x0, (x0 + x1) // 2 - 2, x1 - 5):
            self.solid(x, x + 5, y0, y0 + 5, 0, eave - 1, '#7e4e2c', '#94602f')
            self._put((self.U > x) & (self.U < x + 1) & (self.V - S * y0 > 0) & (self.V - S * y0 < eave - 3), '#bc843e', y0 - 0.1)
        return self

    # ---- and the light on all of it
    def _light(self):
        """What stands out throws its shade straight down: eaves on the wall under them, chimneys and dormers on the slope before them. Where a part ends before another lies a darker line, and one
        in every valley between two roofs."""
        near, part = self.near, self.part
        kind = np.array([{' ': 0, 'w': 1, 'r': 2, 'f': 3, 's': -1}[k] for k in self.kinds])[part]
        on, shade = near < FAR, np.zeros((H, W), int)
        for i in range(1, 12):
            q, k = np.full((H, W), FAR), np.zeros((H, W), int)                       # what one sees i px higher up
            q[i:], k[i:] = near[:-i], kind[:-i]
            over = on & (q < near - 3.2)
            stands = on & (k == 1) & (kind >= 2) & (q < FAR) & (q >= near - 1) & (i < 9)
            shade = np.where((shade == 0) & (over | stands), i, shade)
        self._dim((shade > 0) & (shade < 7), 0.64)
        self._dim(shade >= 7, 0.82)
        ends, joins = np.zeros((H, W), bool), np.zeros((H, W), bool)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            q, n, k = np.roll(near, (dy, dx), (0, 1)), np.roll(part, (dy, dx), (0, 1)), np.roll(kind, (dy, dx), (0, 1))
            ends |= on & (q < near - 5)
            joins |= on & (n != part) & (abs(q - near) <= 5) & (kind == 2) & ((k == 2) | (k == 1))
        self._dim(ends, 0.52)
        self._dim(joins & ~ends, 0.58)

    def done(self):
        """Its picture with a dark line round it, and where its fires, doors and middle are."""
        for i, (name, n) in enumerate(self.whole):
            seen = int((self.own == i + 1).sum())
            if seen < n:
                wrong = f'house {self.seed}: {n - seen} of {n} px of the {name} are hidden'
                assert not STRICT, wrong
                print('   ', wrong)
        self._light()
        a = self.a
        on = a[..., 3] > 0
        edge, near = np.zeros_like(on), np.zeros((H, W, 3))
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            m = np.roll(on, (dy, dx), (0, 1)) & ~on
            near[m] = np.roll(a[..., :3], (dy, dx), (0, 1))[m]
            edge |= m
        a[edge, :3] = near[edge] * 0.25 + np.array([26, 10, 24])
        a[edge, 3] = 255
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')
        x0, y0, x1, y1 = im.getbbox()
        off = MID - (x0 + x1) / 2
        im = im.crop((x0, y0, x1, y1))
        im.roofs = self.tiled[y0:y1, x0:x1]
        low = y1 - 1 - GROUND                                                    # (its steps lie before the line on which its wall stands)
        return {'im': im, 'fires': [(x + off, up + low) for x, up in self.fires], 'doors': [x + off for x in self.ways], 'sills': [x + off for x in self.sills], 'off': off,
                'deep': int(S * self.deep) + low}


rgb_of = lambda c: c
CHIMNEY_TONE = lambda R, k, f=1.0: '#%02x%02x%02x' % tuple(int(v * f) for v in R[k])


# ---- the houses of a town

def bays(a, b):
    """The middles of the bays between the posts of a timbered wall (`frame`): there its windows are, and its door."""
    n = max(2, round((b - a) / 36))
    return [a + (b - a) * (i + 0.5) / n for i in range(n)]


def hut(s=0, c=STRAW, w=68, wall='cobble'):
    """One room and a door."""
    a, b = -w // 2, w // 2
    return House(s).wall(a, b, 0, 46, wall).gable(a, b, 46, 27, 50, c, wall if wall != 'cobble' else 'planks', thatch=c is STRAW).door(0).done()


def cot(s=0, c=STRAW, w=122, wall='cream', beams=True, rise=33, fire=1):
    """Low and broad, its roof pulled down over its ears on all four sides."""
    a, b = -w // 2, w // 2
    eave = COT + 3 * (c is STRAW)                                                # (straw hangs lower)
    h = House(s).wall(a, b, 0, eave, wall, beams).long_roof(a, b, eave, 62, rise, c, hip=30, over=6, thatch=c is STRAW)
    h.chimney(fire * (w // 2 - 42), 24, eave + rise + 11)
    q = bays(a, b)
    d = q[0] if fire > 0 else q[-1]
    return h.windows([x for x in q if x != d], 14, 'win2').door(d).done()


def narrow(s=0, c=RED, w=76, wall='rose', storeys=3, below='stone'):
    """A town house: one room wide, and up."""
    a, b, top = -w // 2, w // 2, LOW + UP * (storeys - 1)
    h = House(s).wall(a, b, 0, LOW, below)
    for i in range(storeys - 1):
        h.wall(a - 2, b + 2, LOW + UP * i, UP, wall, True)
    h.gable(a - 2, b + 2, top, 30, 66, c, wall, beams=True)
    h.chimney((b - 17) * (1 if s % 2 else -1), 34, top + 36, 'stack')
    for i in range(storeys - 1):
        h.windows(bays(a - 2, b + 2), LOW + 8 + UP * i, 'win2', flowers=(i + s) % 2 == 0)
    return h.windows([w // 4 + 1], 16).door(-w // 4 + 2).done()


def long(s=0, c=P.MOSS, w=226, wall='stone', rise=34, dormers=3, two=False):
    """A long house along the street."""
    a, b, eave = -w // 2, w // 2, LOW + TOP if two else COT
    h = House(s).wall(a, b, 0, LOW if two else COT, wall)
    if two:
        h.wall(a - 2, b + 2, LOW, TOP, 'cream', True)
    h.long_roof(a, b, eave, 66, rise, c, hip=28 if s % 2 else 0)
    xs = [round(-w / 2 + w * (i + 1) / (dormers + 1)) for i in range(dormers)]
    for x in xs:
        h.dormer(x, 1, eave, 66, rise, c)
    room = 42 if s % 2 else 18
    free = [x for x in range(a + room, b - room + 1) if all(abs(x - q) > 27 for q in xs)]   # a chimney stands between two dormers, or at the end
    one, two_ = min(free, key=lambda x: abs(x - a - 50)), min(free, key=lambda x: abs(x - b + 50))
    h.chimney(one, 26, eave + rise + 12)
    if two_ - one > 40:                                                          # (a short one has room for one only)
        h.chimney(two_, 26, eave + rise + 12, fire=not two)
    if two:
        h.windows(bays(a - 2, b + 2), LOW + 8, 'win2')
    d = -w // 6
    return h.windows([x for x in range(a + 22, b - 12, 36) if abs(x - d) > 27 and abs(x + d) > 31], 16, 'win').door(d).door(-d, 'gate').done()


def wing(s=0, c=RED, w=164, wall='cobble', upper='cream', side=1, tall=False, c2=None):
    """Two houses that grew together: a long one, and one with its gable to the street that stands a little further out."""
    a, b, t = -w // 2, w // 2, UP * bool(tall)
    g0, g1 = (b - 82, b + 4) if side > 0 else (a - 4, a + 82)
    eave, m = COT + t, (g0 + g1) // 2
    x0, x1 = (a, m - 6) if side > 0 else (m + 6, b)                                # (it runs on under the other's ridge)
    h = House(s).at(14).wall(x0, x1, 0, eave, wall).long_roof(x0, x1, eave, 62, 30, c2 or c)
    h.chimney(-side * (w // 2 - 24), 24, eave + 30 + 12)
    far = [x for x in range(a + 20, b - 10, 33) if (x < g0 - 18 if side > 0 else x > g1 + 18)]
    h.windows(far, 16, 'win2')
    if tall:
        h.windows(far, 16 + UP, 'win2')
    k = 2 * bool(tall)
    h.seed = s + 1
    h.at(0).wall(g0, g1, 0, LOW, wall)
    if tall:
        h.wall(g0 - k, g1 + k, LOW, UP, upper, True)
    h.gable(g0 - k, g1 + k, LOW + t, 40, 72, c, upper, beams=not tall)
    if tall:
        h.windows(bays(g0 - 2, g1 + 2), LOW + 8, 'win2', flowers=s % 2 == 0)
    else:
        h.windows([m], LOW + 5, 'small')
    return h.windows([m + side * 21], 16, 'win').door(m - side * 19).done()


def barn(s=0, c=BROWN, w=146, wall='red'):
    a, b = -w // 2, w // 2
    h = House(s).wall(a, b, 0, 58, wall, plinth=False).gable(a, b, 58, 42, 92, c, wall, over=8)
    return h.barn_door(0, 60, 50).windows([0], 64, 'small').windows([a + 21, b - 21], 20, 'win2').done()


def round_house(s=0, c=TEAL, r=40, high=98):
    """A round one under a pointed roof."""
    h = House(s).round_wall(0, r, r, 0, high, 'white').cone(0, r, r, high - 10, 72, c, over=8)
    return h.windows([-16, 16], 50, 'arch', tower=(0, r)).door(0).done()


def row_of(s, *who):
    """Town houses wall to wall, none like the next: (width, storeys, wall, roof, gable or not)."""
    h = House(s)
    x = -sum(w for w, *_ in who) // 2
    for i, (w, n, wall, c, g) in enumerate(who):
        a, b = x, x + w
        eave = LOW + UP * (n - 2) + (UP if g else TOP)
        h.seed = s + i
        h.wall(a, b, 0, LOW, ('stone', 'cobble', 'brick')[(i + s) % 3])
        for k in range(1, n):
            h.wall(a, b, LOW + UP * (k - 1), UP if k < n - 1 or g else TOP, wall, True)
        if g:
            h.gable(a, b, eave, 26, 64, c, wall, over=3, beams=True)
        else:
            h.long_roof(a, b, eave, 64, 30, c, over=3)
            h.chimney(a + w // 2, 24, eave + 30 + 11, 'stack')
        for k in range(1, n):
            h.windows(bays(a, b), LOW + 8 + UP * (k - 1), 'win2', flowers=(i + k) % 2 == 0)
        d, q = (a + 20, b - 18) if i % 2 else (b - 20, a + 18)
        h.door(d)
        if w >= 62:
            h.windows([q], 16)
        x += w
    return h.done()


def inn(s=0):
    """The Lantern Inn: the greatest house of the town but for the hall."""
    low = LOW + 10
    eave = low + TOP
    h = House(s).at(10).wall(-140, 66, 0, low, 'cobble').wall(-142, 66, low, TOP, 'cream', True)
    h.long_roof(-142, 87, eave, 70, 36, TEAL)
    for x in (-94, -54, -14):
        h.dormer(x, 1, eave, 70, 36, TEAL)
    h.chimney(-124, 28, eave + 48).chimney(16, 28, eave + 48)
    h.windows([x for x in bays(-142, 66) if x < 26], low + 8, 'win2', flowers=True).windows([-122, -87, 8], 18).door(-38, 'hall')
    h.seed = s + 1
    h.at(0).wall(44, 142, 0, low, 'cobble').wall(42, 144, low, UP, 'cream', True)
    h.gable(42, 144, low + UP, 41, 82, TEAL, 'cream', beams=True)
    return h.windows(bays(42, 144), low + 8, 'win2').windows([93], low + UP + 6, 'small').windows([120], 18).door(74, 'gate').done()


FONT = {'T': ['#####', '  #  ', '  #  ', '  #  ', '  #  ', '  #  ', '  #  '], 'O': [' ### ', '#   #', '#   #', '#   #', '#   #', '#   #', ' ### '], 'W': ['#   #', '#   #', '#   #', '# # #', '# # #', '## ##', '#   #'],
        'N': ['#   #', '##  #', '##  #', '# # #', '#  ##', '#  ##', '#   #'], 'H': ['#   #', '#   #', '#   #', '#####', '#   #', '#   #', '#   #'], 'A': [' ### ', '#   #', '#   #', '#####', '#   #', '#   #', '#   #'],
        'L': ['#    ', '#    ', '#    ', '#    ', '#    ', '#    ', '#####']}


def board(left, right):
    """A sign over a door: two words with a star between them."""
    w = len(left + right) * 6 + 37
    a, y, x, lay = _picture(w, 21)
    lay((y >= 3) & (y < 18), '#6a3f2a')
    lay((y >= 4) & (y < 17) & (x > 0) & (x < w - 1), '#a87444')
    lay((y == 4) & (x > 0) & (x < w - 1), '#d09a60')
    lay((y == 16) & (x > 0) & (x < w - 1), '#84542f')
    for word, x0 in ((left, 5), (right, w - 4 - len(right) * 6)):
        for i, c in enumerate(word):
            for j, line in enumerate(FONT[c]):
                for k, on in enumerate(line):
                    if on == '#':
                        lay((x == x0 + i * 6 + k) & (y == 7 + j), '#3e2428')
    u, v = x - w // 2, y - 10
    for r, k, c in ((10.6, 1, '#39445c'), (9.4, 1, '#5a6ea0'), (8.4, 0, '#8fd0f0')):                      # the star of the first Keeper on its shield
        d, t = np.hypot(u, v), np.arctan2(v, u)
        lay(d < (r if k else r * (0.3 + 0.7 * np.maximum(np.abs(np.cos(t * 2)) ** 5, 0.55 * np.abs(np.sin(t * 2)) ** 5))), c)
    lay(np.hypot(u, v) < 2.2, '#f4fcff')
    return Image.fromarray(a, 'RGBA')


def banner(c=RED):
    """A banner on an iron rod: red, with a golden star."""
    a, y, x, lay = _picture(17, 34)
    lay((y == 1) | (y == 2), '#3c3a50')
    lay(y == 1, '#80829e')
    tail = 31 - abs(x - 8) * 0.0 - np.where(abs(x - 8) < 7, (7 - abs(x - 8)) * 0.8, 0)
    m = (x >= 2) & (x < 15) & (y >= 3) & (y < tail)
    lay(m, c[2])
    lay(m & (x % 5 == 2), c[3])
    lay(m & ((x == 2) | (x == 14)), '#e8b84a')
    lay(m & (y < 5), c[1])
    lay(m & (y >= tail - 1.6), '#e8b84a')
    d = np.hypot(x - 8, y - 13)
    lay(d < 5 * (0.3 + 0.7 * np.abs(np.cos(np.arctan2(y - 13, x - 8) * 2)) ** 3), '#ffd86a')
    return Image.fromarray(a, 'RGBA')


def turret(h, x, y, up, high, ramp):
    """A little tower on a ridge, open on its sides, with a bell in it. `y`: how far back; `up`: how high its floor is."""
    a, yy, xx, lay = _picture(28, high)
    lay(yy >= 0, '#3a2a3c')
    for q in (0, 23):
        lay((xx >= q) & (xx < q + 5), '#8ea6c2')
        lay(xx == q, '#c4d2e4')
        lay(xx == q + 4, '#54698a')
    lay(yy >= high - 5, '#8ea6c2')
    lay(yy == high - 5, '#c4d2e4')
    for i, half in enumerate((6, 6, 5, 5, 4, 4, 3)):                             # the bell
        lay((abs(xx + 0.5 - 14) < half) & (yy == high - 9 - i), '#c8923a' if i else '#8a5c2a')
        lay((xx + 0.5 - 14 > -half) & (xx + 0.5 - 14 < 2 - half) & (yy == high - 9 - i), '#ffd86a' if i else '#c8923a')
    lay((abs(xx + 0.5 - 14) < 1) & (yy >= high - 8) & (yy < high - 6), '#5c3a2a')
    keep = h.back
    h.at(y).wall(x - 14, x + 14, up - 16, high + 16, 'stone', plinth=False)
    h.pic(Image.fromarray(a, 'RGBA'), x - 14, up, 'bell')
    h.wall(x - 14, x + 14, up + high, 12, 'stone', plinth=False)
    h.long_roof(x - 14, x + 14, up + high + 11, 28, 28, ramp, hip=14, over=3).finial(x, y + 14, up + high + 39)
    return h.at(keep)


def hall(s=0):
    """The town hall: in the middle the old one, of sandstone and timber, with a bell on its ridge, its name over the door and two banners; on both sides the wings that later mayors gave it."""
    h = House(s).at(18).wall(-154, 154, 0, COT, 'white').long_roof(-154, 154, COT, 66, 34, RED, hip=30)
    for x in (-110, 110):
        h.dormer(x, 1, COT, 66, 34, RED)
    h.chimney(-85, 26, COT + 46, fire=False).chimney(85, 26, COT + 46)
    h.windows([-134, -98, 98, 134], 16, 'arch')
    h.seed = s + 1
    top = 64 + 50
    h.at(0).wall(-66, 66, 0, 64, 'brick').wall(-68, 68, 64, 50, 'cream', True)
    h.gable(-68, 68, top, 46, 96, RED, 'cream', beams=True)
    turret(h, 0, 30, top + 46 + 6, 20, RED)
    h.windows([-45, 45], 18, 'arch').windows([-10, 10], top + 6, 'small')
    for x in (-51, 51):
        h.pic(banner(), x - 8, 74, 'banner', 1)
    h.windows([-20, 20], 87, 'win2').door(0, 'hall')
    b = board('TOWN', 'HALL')
    return h.pic(b, -b.width // 2, 62, 'sign', 2).done()


GLASS = {'deep': '#3448b8', 'blue': '#4a78e0', 'sky': '#8cc8ff', 'violet': '#8a4ac8', 'red': '#d04a50', 'gold': '#ffc850', 'pale': '#fff0b0'}
STAINED = lambda a: P.PANES(a) | np.any([(a[..., :3] == np.array(rgb(c))).all(-1) for c in GLASS.values()], 0)


def stained(w, h):
    """The great window of the chapel: the first Keeper's star, and its light over the hills and the sea, in coloured glass between bars of lead."""
    a, y, x, lay = _picture(w, h)
    u, spring, foot = x + 0.5 - w / 2, w * 0.79, h - 4

    def shape(g):                                                                # a pointed arch
        r, half = w * 0.86, w / 2
        top = (np.hypot(u + r - half, np.minimum(0, y + 0.5 - spring)) < r - g) & (np.hypot(u - r + half, np.minimum(0, y + 0.5 - spring)) < r - g)
        return top & (y < foot - g)
    lay(shape(0), '#cdbfb4')
    lay(shape(0) & (u < 0) & ~shape(1.4), '#fbf6ea')
    lay(shape(2.4), '#3a3450')
    pane = shape(3.6)
    d, t = np.hypot(u, y + 0.5 - spring - 1), np.arctan2(y + 0.5 - spring - 1, u)
    turn = (t / math.tau + 1) * 12 + 0.5                                         # twelve rays run out from the star, one straight up
    ray = np.floor(turn).astype(int) % 12
    tone = np.where(d < 13, 'deep', np.where(d < 21, np.where(ray % 2 == 0, 'sky', 'blue'), np.where(ray % 2 == 0, 'blue', 'violet')))
    star = d < 11 * (0.3 + 0.7 * np.maximum(np.abs(np.cos(t * 2)) ** 5, 0.6 * np.abs(np.sin(t * 2)) ** 5))
    left, right = np.hypot(u + 13, y - foot - 12), np.hypot(u - 15, y - foot - 16)      # and two hills under it
    tone = np.where(left < 27, 'violet', tone)
    tone = np.where(right < 29, 'red', tone)
    tone = np.where(star, 'gold', tone)
    tone = np.where(d < 3, 'pale', tone)
    for k, c in GLASS.items():
        lay(pane & (tone == k), c)
    land = (left < 27) | (right < 29)
    lead = pane & ~star & ((abs(d - 13) < 0.6) | (abs(d - 21) < 0.6) | (d > 13) & (abs((turn % 1) - 0.0) * math.tau / 12 * d < 0.9)) & ~land
    lay(lead | pane & (abs(right - 29) < 0.6) | pane & (abs(left - 27) < 0.6) & (right > 29), '#3a3450')
    lay((y >= foot) & (y < foot + 2), '#f6ecdc')
    lay(y >= foot + 2, '#a89aa2')
    return Image.fromarray(a, 'RGBA')


def bell(h, x, up):
    """An opening in a wall, with a bell in it."""
    a, y, u, lay = _picture(24, 36)
    u = u + 0.5 - 12
    for g, c in ((0, '#a89aa2'), (1, '#fbf6ea'), (3, '#3a2a3c')):
        lay((abs(u) < 12 - g) & (y < 34) & ((y >= 12) | (np.hypot(u, y + 0.5 - 12) < 12 - g)), c)
    lay((abs(u) < 9) & (y >= 10) & (y < 12), '#6a4028')
    for i, half in enumerate((2, 3, 4, 4, 5, 5, 5, 6, 7, 7)):
        lay((abs(u) < half) & (y == 13 + i), '#c8923a' if i < 9 else '#8a5c2a')
        lay((u > -half) & (u < -half + 2) & (y == 13 + i), '#ffd86a')
    lay((abs(u) < 1) & (y >= 23) & (y < 26), '#5c3a2a')
    lay(y >= 34, '#fbf6ea')
    h.pic(Image.fromarray(a, 'RGBA'), x - 12, up, 'bell')


def church(s=0):
    """The chapel of the first Keeper, of white stone: a high nave with its great window, an aisle on either side, and the bell tower that was built a hundred years later, on one side only."""
    pale, face, low = '#fbf6ea', '#e6dbd2', '#c0b2ae'
    h = House(s).at(30).wall(-92, 104, 0, COT, 'white').long_roof(-92, 104, COT, 60, 32, RED, hip=28)
    h.windows([83], 16, 'arch')
    h.seed = s + 2                                                               # the nave
    h.at(0).wall(-44, 60, 0, 82, 'white').gable(-44, 60, 82, 50, 104, RED, 'white', over=7)
    for x in (-44, 50):                                                          # its buttresses: each step of them has a top that one sees
        for wide, y0, z1 in ((12, -9, 34), (10, -6, 68)):
            h.solid(x + 5 - wide / 2, x + 5 + wide / 2, y0, 0, 0, z1, face, pale, pale)
            h._paint((h.U > x + 2 + wide / 2), low)
    h.now = h.part[GROUND - 40, MID + 30]
    g = stained(42, 58)
    h.pic(g, 8 - g.width // 2, 64, 'great window', 0.3)
    h.door(8, 'great')
    h.seed = s + 1                                                               # the tower
    h.at(-4).wall(-104, -58, 0, 140, 'white')
    for up in (48, 85, 128):                                                     # a band of stone round each floor
        h.solid(-106, -56, -6, -4, up, up + 4, face, pale, pale)
    h.at(-4).long_roof(-104, -58, 141, 46, 60, RED, hip=23, over=3).finial(-81, 19, 201)
    h.now = h.part[GROUND - 112, MID - 101]
    bell(h, -81, 90)
    h.windows([-81], 58, 'slit').windows([-81], 18, 'slit')
    out = h.done()
    out['lit'] = STAINED
    return out


def mill(s=0):
    """The mill at the river. Its high part has the door; before its low wing, on the right, the river's bank bends in, and there turns the wheel (`life.wheel`), its middle `wheel` px to the right of the mill's."""
    h = House(s).at(12).wall(0, 74, 0, 62, 'stone').long_roof(4, 74, 62, 60, 24, BROWN)
    h.seed = s + 1
    h.at(0).wall(-76, 12, 0, 56, 'stone').wall(-78, 14, 56, 32, 'planks')
    h.gable(-78, 14, 88, 38, 80, BROWN, 'planks').chimney(-58, 40, 88 + 42, 'pot')
    h.windows([-54, -10], 56 + 5, 'win2').windows([-32], 88 + 5, 'small').windows([-8], 18).door(-38, 'gate')
    return {**h.done(), 'wheel': 45}


def windmill(s=0):
    """It stands where the wind is: a white tower on a foot of stone, a walk of planks round it, a cap of shingles. Its sails are `life.sails`, their hub `hub` px over its foot."""
    r, yc = 33, 40
    h = House(s).round_wall(0, r + 2, yc, 0, 14, 'stone').round_wall(0, r, yc, 14, 94, 'white')
    h.at(yc - r).windows([-14, 14], 58, 'small', tower=(0, r)).at(0)
    h.round_wall(0, r + 3, yc, 104, 7, 'planks', '#a8703c').cone(0, r, yc, 110, 34, BROWN, over=4)
    h.at(yc - r - 2).door(0)
    return {**h.done(), 'hub': 110}


def keepers_tower(s=0):
    """The Keeper's Tower: round, of the wall's own stone, a gallery, and over it the lamp room with the Great Lantern. A door as for anybody else."""
    dark, rim, pale, r, yc = '#1e2132', '#6f87a8', '#b9cbe0', 44, 52
    h = House(s).round_wall(0, 52, yc, 0, 8, 'stone', '#9fb2cb', 1.16).round_wall(0, r, yc, 8, 150, 'stone')
    wall = h.now
    top = 158
    h.round_wall(0, 58, yc, top - 9, 9, 'stone', '#9fb2cb', 1.1)                         # the gallery: one sees its floor
    U, V = h.U, h.V
    y = (V - top) / S
    rho, a = np.hypot(U, y - yc), np.arctan2(y - yc, U)
    floor = (rho < 58) & (h.near > y - 1) & (h.near < y + 1)
    h.a[floor & (np.floor(a * 14 / math.pi) % 2 == 0)] *= (0.94, 0.94, 0.96, 1)          # its slabs
    u = U / 31                                                                  # the lamp room: panes between bars of iron
    bow = yc - np.sqrt(np.clip(1 - u * u, 0, 1)) * 31
    z = V - S * bow - top
    room = (abs(u) < 1) & (z > 0) & (z < 54)
    h._put(room, '#7388b8', bow, 'w')
    h._paint(room & (u < -0.3), '#8fa6d0')
    h._paint(room & (u > 0.45), '#5a6c9c')
    v = V - S * (yc - 31) - top - 11                                                    # the Great Lantern, as big as a man
    for i, half in enumerate((5, 6, 8, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 8, 6, 4)):
        h._paint(room & (abs(U) < half) & (v > i) & (v < i + 1), '#ffd268' if 1 < i < 16 else '#8a6434')
    h._paint(room & (abs(U) < 4) & (v > 4) & (v < 14), '#fff6cf')
    h._paint(room & (abs(U) < 1) & (v > 18), '#8a6434')
    for q in (-0.97, -0.8, -0.5, -0.17, 0.17, 0.5, 0.8, 0.97):
        h._paint(room & (abs(u - q) < 0.035), dark)
    h._paint(room & (abs(z - 31) < 0.6), dark)
    h._paint(room & (z < 5), rim)
    h._paint(room & (z < 5) & (z > 4), pale)
    h.cone(0, 31, yc, top + 46, 56, RED, over=9)
    for i in range(150):                                                        # the rail round the gallery: half of it lies behind the lamp room
        t = math.tau * i / 150
        x, q = math.cos(t) * 56, yc + math.sin(t) * 56
        up = top + S * q
        h._put((abs(U - x) < 1.6) & (V > up + 13) & (V < up + 16), '#4d607e', q)
        h._put((abs(U - x) < 1.6) & (V > up + 15) & (V < up + 16), pale, q - 0.1)
        if i % 10 == 5:
            h._put((abs(U - x) < 1) & (V > up) & (V < up + 13), '#2f3a54', q)
    h.now = wall
    h.at(yc - r)
    h.windows([-20], 70, 'slit', tower=(0, r)).windows([18], 92, 'slit', tower=(0, r)).windows([-8], 116, 'slit', tower=(0, r))
    h.door(0, 'great', n=3, out=8)
    return h.done()


def sheet():
    """Every one of them, to look at."""
    return [hut(1), hut(2, P.SLATE, 68, 'planks'), hut(3, P.MOSS, 66, 'grey'), cot(1), cot(2, P.PLUM, 132, 'sky', fire=-1), cot(3, RED, 118, 'cobble', False), narrow(1), narrow(2, P.SLATE, 72, 'cream', 2), narrow(3, TEAL, 80, 'ochre', 3, 'brick'),
            long(1), long(2, RED, 204, 'cobble', 34, 2, True), wing(1), wing(2, TEAL, 170, 'stone', 'ochre', -1, True), wing(3, STRAW, 156, 'cobble', 'sage', -1), wing(4, P.PLUM, 180, 'brick', 'cream', 1, True, P.SLATE), barn(1), barn(2, STRAW, 130, 'grey'), round_house(1),
            row_of(1, (64, 3, 'rose', RED, True), (52, 2, 'cream', P.MOSS, False), (72, 3, 'sky', P.SLATE, True), (52, 2, 'ochre', P.PLUM, False)), row_of(5, (68, 2, 'sage', STRAW, False), (62, 3, 'cream', TEAL, True)),
            smithy(1), shop(1), shop(2, P.SLATE, 'rose', 146, TEAL), inn(1), hall(1), church(1), mill(1), keepers_tower(1)]
