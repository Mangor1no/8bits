"""Houses of any size and shape. The packs have four; a town of four shapes looks as if one builder had put it up in a week. So each one here is put together
out of parts: walls of stone, cobble, planks or plaster on timber, roofs along the street or with the gable to it, wings, dormers, sheds, thatch, doors, windows and chimneys.
**They are built for the people who live in them**, who are 33 to 35 px tall: a door is 46 high, a ground floor LOW, every floor over it UP. The sun stands high behind them: eaves,
chimneys, dormers and wings throw their shadow straight down on what lies under them, in soft steps (`SOFT`), and the left and the right of a house are lit alike. Nothing is
scaled: every tile, plank and window has the same size on a hut as on the inn."""
import functools
import math

import numpy as np
from PIL import Image

from maps import pieces as P
from maps.kit import ramped, rgb, tiled, trim, vendor

W, H, MID, GROUND = 540, 470, 270, 446
LOW, UP = 50, 40                                                                 # px: how high the rooms are, below and above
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


def chimney_stack(ramp):
    """A chimney seen from a little above: a cap of stone with the flue in it, and the courses of its front. As everywhere on a house there is no black line round it:
    it ends in its own darker tone. 24 x 32."""
    R = [rgb(c) for c in ramp]
    a, y, x, lay = _picture(24, 32)

    def box(x0, y0, x1, y1, c):
        a[y0:y1, x0:x1] = (*c, 255)
    box(0, 0, 24, 9, R[3])                                                       # the cap: its top, with the light along both rims,
    box(1, 0, 23, 1, R[4])
    box(1, 5, 23, 6, R[4])
    box(5, 1, 19, 5, R[0])                                                       # the flue,
    box(6, 1, 18, 2, tuple(int(v * 0.62) for v in R[0]))
    box(0, 6, 24, 9, R[2])                                                       # and its front
    box(0, 1, 1, 9, R[1])
    box(23, 1, 24, 9, R[1])
    for y in range(9, 32):
        row, v = (y - 10) // 5, (y - 10) % 5
        for x in range(2, 22):
            u = (x + row % 2 * 4) % 8
            k = 0 if y == 9 else 1 if x in (2, 21) or v == 4 or u == 0 else 3 if v == 0 and u < 6 else 2
            a[y, x] = (*R[k], 255)
    return Image.fromarray(a, 'RGBA')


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


def door(w=26, h=46, arch=7, leaf=LEAVES[0], double=False, stone=None, steps=1, glass=True):
    """A door that people walk upright through: planks, two bands of iron, a handle, a pane to look out by, and what one steps on. `stone`: the arch round it is of stone, not of wood."""
    rim = 7 if stone else 3
    a, y, x, lay = _picture(w + 2 * steps, h)
    foot, u = h - 3 * steps, x + 0.5 - w / 2 - steps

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
    for i in range(steps):
        wide = w / 2 + i - (0 if stone else 1)
        m = (abs(u) < wide) & (y >= foot + i * 3) & (y < foot + i * 3 + 3)
        lay(m, '#cdb49c')
        lay(m & (y == foot + i * 3), '#f6e6c8')
        lay(m & (y == foot + i * 3 + 2), '#8a6e68')
    return Image.fromarray(a, 'RGBA')


BLUE = ['#4a4878', '#6a66a4', '#7a78b8', '#8c8ccc', '#b4b6e4']                    # the stone round the great doors
SAND = ['#8a7a80', '#c4b4ac', '#d8cabe', '#e8dccc', '#fbf6ea']


@functools.lru_cache(None)
def parts():
    return {'win': window(20, 25), 'win2': window(18, 21), 'arch': window(18, 28, 9), 'small': window(14, 20, 7), 'slit': window(10, 24, 5, 1),
            'pot': chimney_stack(['#454f6c', '#5a6884', '#73839d', '#93a4ba', '#c0ccd9']), 'brick': chimney_stack(['#62333a', '#82463e', '#a45e46', '#c58058', '#e6b284']),
            'stack': chimney_stack(['#4c3c44', '#645052', '#816a64', '#a08877', '#c8b096'])}


@functools.lru_cache(None)
def doors(kind, c):
    leaf = LEAVES[c % len(LEAVES)]
    return door(leaf=leaf) if kind == 'door' else door(34, 46, 6, leaf, True) if kind == 'gate' else door(44, 60, 14, leaf, True, BLUE if kind == 'hall' else SAND, 3)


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


@functools.lru_cache(None)
def stuff(kind, w=540, h=160):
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


class House:
    def __init__(self, seed=0):
        self.a = np.zeros((H, W, 4))
        self.seed, self.fires, self.ways, self.sills = seed, [], [], []
        self.tiled = np.zeros((H, W), bool)                                      # what of it is roof: there snow lies
        self.Y, self.X = np.mgrid[0:H, 0:W]

    def _lay(self, mask, colour):
        self.a[mask, :3] = colour[mask] if getattr(colour, 'ndim', 0) == 3 else np.array(rgb(colour), float)
        self.a[mask, 3] = 255
        self.tiled[mask] = False

    def _roof(self, mask, colour):
        self._lay(mask, colour)
        self.tiled[mask] = True

    def _box(self, x0, y0, x1, y1, c):
        self._lay((self.X >= x0) & (self.X < x1) & (self.Y >= y0) & (self.Y < y1), c)

    def _dim(self, mask, k):
        k = soft(k)
        here = mask & (self.a[..., 3] > 0)
        here[here] = ~STAINED(self.a[here])                                          # (only there: to look through the whole house for each shadow took a minute)
        self.a[here, :3] *= np.array([k, k * 0.98, min(1, k + 0.06)])

    def shadow(self, body, far, k=0.62):
        """What `body` (a mask) throws on all that is drawn already: so far down."""
        m = np.zeros_like(body)
        for i in range(1, far + 1):
            m |= np.roll(body, i, 0)
        self._dim(m & ~body, k)

    def over(self, h, far=8):
        """Another part of the house, in front of this one: its shadow first."""
        on = h.a[..., 3] > 0
        self.shadow(on, far)
        self._dim(np.any([np.roll(on, i, 1) for i in (-2, -1, 1, 2)], 0) & ~on, 0.78)
        self.a[on] = h.a[on]
        self.tiled[on] = h.tiled[on]
        self.fires += h.fires
        self.ways += h.ways
        self.sills += h.sills
        return self

    def pic(self, im, x, y, far=0):
        im = np.array(im.convert('RGBA'), float)
        h, w = im.shape[:2]
        x, y = int(x), int(y)
        on = im[..., 3] > 128
        if far:
            body = np.zeros((H, W), bool)
            body[y:y + h, x:x + w] = on
            self.shadow(body, far, 0.66)
        self.a[y:y + h, x:x + w][on] = im[on]

    # ---- walls
    def wall(self, x0, x1, foot, high, kind, beams=False, plinth=True):
        x0, x1, y1, y0 = x0 + MID, x1 + MID, GROUND + foot, GROUND + foot - high
        m = (self.X >= x0) & (self.X < x1) & (self.Y >= y0) & (self.Y < y1)
        self._lay(m, self._tex(kind, x0, y1))
        if beams:
            self.frame(x0, x1, y0, y1)
        self._dim(m & ((self.X < x0 + 4) | (self.X >= x1 - 4)), 0.86)                # its corners
        self._dim(m & (self.Y >= y1 - 12), 0.90)
        self._dim(m & (self.Y < y0 + 12), 0.80)                                      # under the eaves
        self._dim(m & (self.Y < y0 + 7), 0.66)
        if plinth:
            self._box(x0 - 1, y1 - 6, x1 + 1, y1, '#cdb49c')
            self._box(x0 - 1, y1 - 6, x1 + 1, y1 - 3, '#f6e6c8')
            for x in range(x0 + 11, x1, 23):
                self._box(x, y1 - 6, x + 1, y1, '#8a6e68')
        return self

    def _tex(self, kind, x0, y1):
        t = stuff(kind)
        return t[(self.Y - y1) % t.shape[0], (self.X - x0 + self.seed * 31) % t.shape[1]]

    def frame(self, x0, x1, y0, y1, step=36):
        """Timber on plaster: posts, a rail, a brace at each end."""
        def beam(m):
            self._lay(m, '#7a4a2c')
        inside = (self.X >= x0) & (self.X < x1) & (self.Y >= y0) & (self.Y < y1)
        n = max(2, round((x1 - x0) / step))
        for i in range(n + 1):
            x = round(x0 + (x1 - 4 - x0) * i / n)
            beam(inside & (self.X >= x) & (self.X < x + 4))
            self._lay(inside & (self.X == x + 3), '#5c3424')
            self._lay(inside & (self.X == x), '#a8703c')
        for y in (y0, y1 - 4):
            beam(inside & (self.Y >= y) & (self.Y < y + 4))
            self._lay(inside & (self.Y == y + 3), '#5c3424')
            self._lay(inside & (self.Y == y), '#a8703c')
        for s, x in ((1, x0 + 3), (-1, x1 - 4)):                                 # a brace in both its upper corners, beside the windows
            q = (self.X - x) * s + (self.Y - y0 - 3)
            beam(inside & (abs(q - 13) < 1.9) & ((self.X - x) * s >= 0) & (self.Y >= y0 + 3))

    # ---- roofs
    def long_roof(self, x0, x1, eave, high, ramp, hip=0, over=7, thatch=False):
        """A roof along the street: we see its one side. `eave`: how high over the ground its lower edge is; `hip`: how far its ends lean in."""
        x0, x1, y1 = x0 + MID - over, x1 + MID + over, GROUND - eave
        y0 = y1 - high
        t = np.clip((y1 - self.Y) / high, 0, 1)
        lean = hip * t + (over * 0.4) * t
        edge = np.where(((self.X - x0) % 6 < 5), 1, 0) if not thatch else (2 * _hash(self.X, 3, self.seed)).astype(int) + (np.sin(self.X * 0.33) > 0.2)
        m = (self.X >= x0 + lean) & (self.X < x1 - lean) & (self.Y >= y0) & (self.Y < y1 + edge)
        self._roof(m, straw(self.Y - y0, self.X, self.seed) if thatch else tiles(ramp, self.Y - y0, self.X, self.seed))
        self._dim(m & (t > 0.72), 1.10)                                              # bright at the ridge, darker towards the eaves
        self._dim(m & (t < 0.42), 0.88)
        self._dim(m & (t < 0.18), 0.86)
        self._dim(m & (self.Y >= y1 - 2), 0.60)
        self._dim(m & ((self.X > x1 - lean - 3) | (self.X < x0 + lean + 2)), 0.86)
        ridge = STRAW if thatch else ramp
        a, b = x0 + hip + 2, x1 - hip - 2
        for i, c in enumerate((ridge[4], ridge[3], ridge[2], ridge[1])):
            self._box(a, y0 - 3 + i, b, y0 - 2 + i, c)
        for x in range(int(a) + 9, int(b), 15):
            self._box(x, y0 - 3, x + 1, y0 + 1, ridge[1])
        return self

    def gable(self, x0, x1, eave, slope, deep, ramp, kind='cream', over=7, foot=0, thatch=False, beams=False, peak=None):
        """A house with its gable to the street: the wall runs up to a point, and both sides of the roof run back from it. `deep`: how far."""
        a, b, y = x0 + MID, x1 + MID, GROUND + foot - eave
        mid = (a + b) / 2
        up = lambda x: y - slope * ((b - a) / 2 + over) + slope * abs(x + 0.5 - mid)          # the front edge of the roof
        rake = up(self.X)
        sag = np.where(abs(self.X + 0.5 - mid) > (b - a) / 2 - 3, 0, 0)
        roof = (abs(self.X + 0.5 - mid) < (b - a) / 2 + over) & (self.Y >= rake - deep + sag) & (self.Y < rake + 3)
        ty = np.floor(self.Y - rake + deep + 200)
        self._roof(roof, straw(ty, self.X, self.seed) if thatch else tiles(ramp, ty, self.X, self.seed))
        down = abs(self.X + 0.5 - mid) / ((b - a) / 2 + over)
        self._dim(roof & (down < 0.36), 1.10)                                        # bright at the ridge, darker towards the eaves, on both sides
        self._dim(roof & (down > 0.58), 0.84)
        self._dim(roof & (down > 0.82), 0.82)
        self._dim(roof & (self.Y > rake - 4), 0.80)
        wall = (self.X >= a) & (self.X < b) & (self.Y >= rake + 3) & (self.Y < y)
        self._lay(wall, self._tex(kind, a, int(y)))
        if beams:
            m = wall & ((abs(self.X + 0.5 - mid) < 2.1) | (self.Y >= y - 4) | (abs(self.Y - (y - slope * (b - a) / 4)) < 2))
            self._lay(m, '#7a4a2c')
        self._dim(wall & (self.Y < rake + 17), 0.82)                                 # the roof stands out over the gable
        self._dim(wall & (self.Y < rake + 11), 0.66)
        board = (abs(self.X + 0.5 - mid) < (b - a) / 2 + over) & (self.Y >= rake) & (self.Y < rake + 5)       # the boards along its edge
        self._lay(board, '#6a3c28')
        self._lay(board & (self.Y < rake + 2), '#b0763c')
        top = int(up(mid) - deep)                                                 # the ridge
        c = STRAW if thatch else WOOD
        self._box(mid - 2, top, mid + 2, up(mid), c[3])
        self._box(mid + 1, top, mid + 2, up(mid), c[2])
        return self

    def cone(self, x, wide, eave, high, ramp):
        """A round roof, to a point."""
        x += MID
        y1 = GROUND - eave
        t = np.clip((y1 - self.Y) / high, 0, 1)
        half = (wide / 2 + 7) * (1 - t) ** 0.86
        u = (self.X + 0.5 - x) / np.maximum(1, half)
        curve = np.sqrt(np.clip(1 - u * u, 0, 1)) * 5
        m = (abs(u) < 1) & (self.Y >= y1 - high) & (self.Y < y1 + curve)
        self._roof(m, tiles(ramp, np.floor(self.Y - curve + 400), np.floor(np.arcsin(np.clip(u, -1, 1)) * wide * 0.5 + 300), self.seed))
        self._dim(m & (abs(u) > 0.5), 0.84)
        self._dim(m & (abs(u) > 0.8), 0.80)
        for y, half in ((-13, 1), (-12, 2), (-11, 2), (-10, 2), (-9, 1), (-8, 1), (-7, 1), (-6, 1), (-5, 1), (-4, 1), (-3, 1), (-2, 1), (-1, 1), (0, 1), (1, 1)):      # a ball on a rod
            self._box(x - half, y1 - high + y, x + half, y1 - high + y + 1, '#d9a441')
            self._box(x - half, y1 - high + y, x - half + 1, y1 - high + y + 1, '#ffe08a')
        return self

    def round_wall(self, x, wide, high, kind):
        x += MID
        u = (self.X + 0.5 - x) / (wide / 2)
        curve = np.sqrt(np.clip(1 - u * u, 0, 1)) * 5
        m = (abs(u) < 1) & (self.Y >= GROUND - high) & (self.Y < GROUND - 5 + curve)
        t = stuff(kind)
        self._lay(m, t[np.floor(GROUND - self.Y + curve).astype(int) % t.shape[0], np.floor(np.arcsin(np.clip(u, -1, 1)) * wide * 0.5 + 100).astype(int) % t.shape[1]])
        for q, k in ((0.5, 0.9), (0.74, 0.84), (0.9, 0.8)):
            self._dim(m & (abs(u) > q), k)
        self._dim(m & (self.Y < GROUND - high + 8), 0.74)
        return self

    # ---- what is in the walls and on the roofs
    def windows(self, xs, up, kind='win', flowers=False):
        im = parts()[kind]
        for x in xs:
            x = int(x)
            self.pic(im, MID + x - im.width // 2, GROUND - up - im.height, 2)
            if up < 24:
                self.sills.append(x)
            if flowers:
                y = GROUND - up - 1
                self._box(MID + x - 11, y, MID + x + 11, y + 5, '#6a4028')
                self._box(MID + x - 11, y, MID + x + 11, y + 1, '#a8703c')
                for i in range(10):
                    self._box(MID + x - 10 + i * 2, y - 3 + i % 2 * 2, MID + x - 8 + i * 2, y - 1 + i % 2 * 2, ('#4c7a3a', '#e85a5a', '#4c7a3a', '#ffd060', '#6a9a4a')[(i + self.seed) % 5])
        return self

    def door(self, x, kind='door', foot=0, c=None):
        im, x = doors(kind, self.seed if c is None else c), int(x)
        self.pic(im, MID + x - im.width // 2, GROUND + foot - im.height + (3 if kind == 'hall' else 0))
        self.ways.append(x)
        return self

    def shutters(self, xs, up, c='#4c7a5a'):
        for x in xs:
            for s in (-15, 10):
                self._box(MID + x + s, GROUND - up - 22, MID + x + s + 5, GROUND - up - 1, c)
                for y in range(GROUND - up - 20, GROUND - up - 2, 3):
                    self._box(MID + x + s + 1, y, MID + x + s + 4, y + 1, '#2f5542')
        return self

    def barn_door(self, x, wide, high):
        x += MID
        self._box(x - wide // 2 - 3, GROUND - high - 3, x + wide // 2 + 3, GROUND, '#e8d4a8')
        m = (abs(self.X + 0.5 - x) < wide / 2) & (self.Y >= GROUND - high) & (self.Y < GROUND)
        self._lay(m, self._tex('planks', x, GROUND))
        for s in (-1, 1):
            q = (self.X + 0.5 - x) * s / (wide / 2)
            t = (GROUND - self.Y) / high
            self._lay(m & (q > 0) & ((abs(q - t) < 0.12) | (abs(q - 1 + t) < 0.12) | (q > 0.86) | (t < 0.08) | (t > 0.92)), '#e8d4a8')
        self._box(x - 1, GROUND - high, x + 1, GROUND, '#4a2a28')
        self.ways.append(x - MID)
        return self

    def chimney(self, x, up, kind='pot', fire=True, behind=False):
        im = parts()['brick' if kind == 'pot' and (self.seed + x) % 3 == 0 else kind]
        y = GROUND - up
        if behind:
            keep = self.a.copy()
        self.pic(im, MID + x - im.width // 2, y, 8)
        if behind:
            on = keep[..., 3] > 0
            self.a[on] = keep[on]
        if fire:
            self.fires.append((x, up - 6))
        return self

    def dormer(self, x, up, ramp, wide=36):
        """A small window house on a roof."""
        h = House(self.seed + 3)
        h.wall(x - wide // 2 + 4, x + wide // 2 - 4, -up, 25, 'cream', plinth=False)
        h.gable(x - wide // 2 + 4, x + wide // 2 - 4, 23, 0.7, 12, ramp, foot=-up, over=5)
        return self.over(h, 9).windows([x], up + 2, 'win2')

    def awning(self, x0, x1, up, ramp, deep=18):
        x0, x1, y = x0 + MID, x1 + MID, GROUND - up
        for i in range(deep):
            for x in range(x0 - i // 5, x1 + i // 5):
                on = ((x - x0) // 8) % 2 == 0
                c = ramp[3] if on else '#f6ecd8'
                if i < 2:
                    c = ramp[4] if on else '#ffffff'
                if i > deep - 4:
                    c = ramp[2] if on else '#d8c8c0'
                    if i == deep - 1 and (x - x0) % 8 in (0, 7):
                        continue
                self.a[y + i, x] = (*rgb(c), 255)
        m = (self.X >= x0) & (self.X < x1) & (self.Y >= y + deep) & (self.Y < y + deep + 7)
        self._dim(m, 0.72)
        return self

    def shed(self, x0, x1, eave, high, ramp, glow=False, posts=True):
        """A roof on posts, leaning on the house: open in front."""
        a, b = x0 + MID, x1 + MID
        self._box(a + 2, GROUND - eave, b - 2, GROUND - 7, '#3a2430')
        if glow:                                                                 # a forge
            self._box(a + 11, GROUND - 29, a + 43, GROUND - 7, '#5a4a54')
            self._box(a + 9, GROUND - 31, a + 45, GROUND - 26, '#8a7680')
            self._box(a + 9, GROUND - 31, a + 45, GROUND - 30, '#b4a0a6')
            self._box(a + 16, GROUND - 23, a + 38, GROUND - 9, '#e8602c')
            self._box(a + 19, GROUND - 19, a + 35, GROUND - 9, '#ffb040')
            self._box(a + 23, GROUND - 15, a + 31, GROUND - 9, '#fff2b0')
        self.long_roof(x0, x1, eave, high, ramp, over=4)
        if posts:
            for x in (a, (a + b) // 2 - 2, b - 5):
                self._box(x, GROUND - eave, x + 5, GROUND, '#6a4028')
                self._box(x, GROUND - eave, x + 1, GROUND, '#bc843e')
        return self

    def done(self):
        """Its picture with a dark line round it, and where its fires, doors and middle are."""
        a = self.a
        on = a[..., 3] > 0
        out = np.zeros_like(on)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            out |= np.roll(on, (dy, dx), (0, 1))
        edge = out & ~on
        near = np.zeros((H, W, 3))
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            m = np.roll(on, (dy, dx), (0, 1)) & edge
            near[m] = np.roll(a[..., :3], (dy, dx), (0, 1))[m]
        a[edge, :3] = near[edge] * 0.25 + np.array([26, 10, 24])
        a[edge, 3] = 255
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')
        x0, y0, x1, y1 = im.getbbox()
        off = MID - (x0 + x1) / 2
        im = im.crop((x0, y0, x1, y1))
        im.roofs = self.tiled[y0:y1, x0:x1]
        return {'im': im, 'fires': [(x + off, up) for x, up in self.fires], 'doors': [x + off for x in self.ways], 'sills': [x + off for x in self.sills], 'off': off}


# ---- the houses of a town

def bays(a, b):
    """The middles of the bays between the posts of a timbered wall (`frame`): there its windows are, and its door."""
    n = max(2, round((b - a) / 36))
    return [a + (b - a) * (i + 0.5) / n for i in range(n)]


def hut(s=0, c=STRAW, w=66, wall='cobble'):
    """One room and a door."""
    return House(s).wall(-w // 2, w // 2, 0, 36, wall).gable(-w // 2, w // 2, 36, 0.85, 28, c, wall if wall != 'cobble' else 'planks', thatch=c is STRAW).door(0).done()


def cot(s=0, c=STRAW, w=118, wall='cream', beams=True, high=50, fire=1):
    """Low and broad, its roof pulled down over its ears."""
    h = House(s).wall(-w // 2, w // 2, 0, LOW + 2, wall, beams)
    h.chimney(fire * (w // 2 - 26), LOW + high + 21)
    h.long_roof(-w // 2, w // 2, LOW, high, c, hip=16, over=9, thatch=c is STRAW)
    b = bays(-w // 2, w // 2)
    d = b[0] if fire > 0 else b[-1]
    return h.windows([x for x in b if x != d], 13, 'win2').door(d).done()


def narrow(s=0, c=RED, w=74, wall='rose', storeys=3, below='stone'):
    """A town house: one room wide, and up."""
    a, b, top = -w // 2, w // 2, LOW
    h = House(s).wall(a, b, 0, LOW, below)
    for i in range(storeys - 1):
        h.wall(a - 2, b + 2, -top, UP, wall, True, plinth=False)
        top += UP
    h.chimney(b - 13, top + 72, 'stack')
    h.gable(a - 2, b + 2, top, 0.95, 34, c, wall, over=6, beams=True)
    for i in range(storeys - 1):
        h.windows(bays(a - 2, b + 2), LOW + 8 + UP * i, 'win', flowers=(i + s) % 2 == 0)
    return h.windows([w // 4 + 1], 14).door(-w // 4 + 2).done()


def long(s=0, c=P.MOSS, w=226, wall='stone', high=58, dormers=3, two=False):
    """A long house along the street."""
    a, b, base = -w // 2, w // 2, LOW + UP * two
    h = House(s).wall(a, b, 0, LOW + 1, wall)
    if two:
        h.wall(a - 2, b + 2, -LOW, UP, 'cream', True, plinth=False)
    h.chimney(a + 34, base + high + 20).chimney(b - 42, base + high + 20, 'pot', fire=not two)
    h.long_roof(a, b, base - 2, high, c, hip=14 if two else 0)
    for i in range(dormers):
        h.dormer(round(-w / 2 + w * (i + 1) / (dormers + 1)), base + 9, c)
    if two:
        h.windows(bays(a - 2, b + 2), LOW + 8, 'win')
    d = -w // 6
    return h.windows([x for x in range(a + 22, b - 12, 36) if abs(x - d) > 27 and abs(x + d) > 30], 14, 'win').door(d).door(-d, 'gate').done()


def wing(s=0, c=RED, w=158, wall='cobble', upper='cream', side=1, tall=False, c2=None):
    """Two houses that grew together: a long one, and one with its gable to the street that stands a little further out."""
    a, b, t = -w // 2, w // 2, UP * bool(tall)
    h = House(s).wall(a, b, -10, LOW + t, wall)
    h.chimney(-side * (w // 2 - 28), LOW + 8 + t + 52 + 20)
    h.long_roof(a, b, LOW + 8 + t, 52, c2 or c, hip=0)
    g0, g1 = (b - 76, b + 5) if side > 0 else (a - 5, a + 76)
    far = [x for x in range(a + 21, b - 11, 34) if (x < g0 - 13 if side > 0 else x > g1 + 13)]
    h.windows(far, 24, 'win2')
    if tall:
        h.windows(far, LOW + 14, 'win2')
    k = 2 * bool(tall)
    g = House(s + 1).wall(g0, g1, 0, LOW, wall)
    if tall:
        g.wall(g0 - k, g1 + k, -LOW, UP, upper, True, plinth=False)
    g.gable(g0 - k, g1 + k, LOW + t, 0.9, 44, c, upper, beams=not tall)
    h.over(g, 12)
    m = (g0 + g1) // 2
    h.windows([m], LOW + t + 5, 'arch')
    if tall:
        h.windows(bays(g0 - 2, g1 + 2), LOW + 8, 'win', flowers=s % 2 == 0)
    return h.windows([m + side * 19], 14, 'win').door(m - side * 18).done()


def barn(s=0, c=BROWN, w=146, wall='red'):
    a, b = -w // 2, w // 2
    h = House(s).wall(a, b, 0, 58, wall, plinth=False).gable(a, b, 58, 0.62, 56, c, wall, over=8)
    return h.barn_door(0, 60, 52).windows([0], 64, 'arch').windows([a + 21, b - 21], 20, 'win2').done()


def round_house(s=0, c=TEAL, w=74, high=106):
    h = House(s).round_wall(0, w, high, 'white').cone(0, w, high - 5, 80, c)
    return h.windows([-16, 17], 62, 'arch').door(0).done()


def row_of(s, *who):
    """Town houses wall to wall, none like the next: (width, storeys, wall, roof, gable or not)."""
    h = House(s)
    x = -sum(w for w, *_ in who) // 2
    for i, (w, n, wall, c, g) in enumerate(who):
        a, b, top = x, x + w, LOW + UP * (n - 1)
        h.seed = s + i
        if g:
            h.gable(a, b, top, 0.9, 32, c, wall, over=3, beams=True)
        else:
            h.chimney(b - 17, top + 64, 'stack')
            h.long_roof(a, b, top - 1, 45, c, over=3)
        for k in range(1, n):
            h.wall(a, b, -LOW - UP * (k - 1), UP, wall, True, plinth=False)
            h.windows(bays(a, b), LOW + 8 + UP * (k - 1), 'win', flowers=(i + k) % 2 == 0)
        h.wall(a, b, 0, LOW, ('stone', 'cobble', 'brick')[(i + s) % 3])
        d, q = (a + 20, b - 17) if i % 2 else (b - 20, a + 17)
        h.door(d)
        if w >= 62:
            h.windows([q], 14)
        x += w
    return h.done()


def smithy(s=0):
    back = House(s + 1).shed(26, 116, 46, 32, BROWN, glow=True)
    h = House(s).wall(-86, 32, 0, LOW, 'stone')
    h.chimney(8, LOW + 86, 'pot')
    h.gable(-86, 32, LOW, 0.78, 44, P.SLATE, 'cobble', beams=True)
    h.windows([-62], 15).windows([-27], LOW + 9, 'arch').door(-27, 'gate').windows([8], 15)
    return back.over(h, 10).done()


def shop(s=0, c=RED, wall='ochre', w=128, stripes=RED):
    a, b = -w // 2, w // 2
    h = House(s).wall(a, b, 0, LOW, 'cobble').wall(a - 2, b + 2, -LOW, UP, wall, True, plinth=False)
    h.chimney(a + 24, LOW + UP + 72).long_roof(a - 2, b + 2, LOW + UP - 2, 52, c, hip=10).dormer(w // 5, LOW + UP + 9, c)
    h.windows(bays(a - 2, b + 2), LOW + 8).windows([-w // 4 - 14, -w // 4 + 10], 9).door(w // 4 + 2)
    return h.awning(a + 5, 8, 47, stripes).done()


def inn(s=0):
    """The Lantern Inn: the greatest house of the town but for the hall."""
    h = House(s).wall(-138, 70, 0, LOW, 'cobble').wall(-140, 72, -LOW, UP, 'cream', True, plinth=False)
    h.chimney(-114, LOW + UP + 82).chimney(24, LOW + UP + 82)
    h.long_roof(-140, 72, LOW + UP - 2, 62, TEAL, hip=0)
    for x in (-106, -52, 2):
        h.dormer(x, LOW + UP + 9, TEAL)
    g = House(s + 1).wall(46, 138, 0, LOW, 'cobble').wall(44, 140, -LOW, UP, 'cream', True, plinth=False)
    g.gable(44, 140, LOW + UP, 0.84, 50, TEAL, 'cream', beams=True)
    h.over(g, 12)
    up = [x for x in bays(-140, 72) if x < 30]
    h.windows(up, LOW + 8, 'win', flowers=True).windows(bays(44, 140), LOW + 8).windows([82, 102], LOW + UP + 6, 'small')
    h.windows([-122, -87, 12], 15).windows([116], 15).door(-38, 'hall').door(76, 'gate')
    return h.done()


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


def turret(h, x, up, wide, high, ramp, roof=40):
    """A little tower on a roof, open on its sides, with a bell in it."""
    a, b, y1, y0 = MID + x - wide // 2, MID + x + wide // 2, GROUND - up, GROUND - up - high
    h._box(a, y0, b, y1, '#3a2a3c')
    h._box(a, y1 - 7, b, y1, '#8ea6c2')
    h._box(a, y1 - 7, b, y1 - 5, '#c4d2e4')
    for q in (a, b - 5):
        h._box(q, y0, q + 5, y1, '#8ea6c2')
        h._box(q, y0, q + 1, y1, '#c4d2e4')
        h._box(q + 4, y0, q + 5, y1, '#54698a')
    m, y = (a + b) // 2, y1 - 13                                                  # the bell, on its beam
    h._box(a + 5, y0 + 5, b - 5, y0 + 7, '#6a4028')
    for i, half in enumerate((6, 6, 5, 5, 4, 4, 4, 3, 2)):
        h._box(m - half, y - i, m + half, y - i + 1, '#c8923a' if i else '#8a5c2a')
        h._box(m - half + 1, y - i, m - half + 3, y - i + 1, '#ffd86a' if i else '#c8923a')
    h._box(m - 1, y + 1, m + 1, y + 3, '#5c3a2a')
    return h.cone(x, wide + 4, up + high - 2, roof, ramp)


def hall(s=0):
    """The town hall: in the middle the old one, of sandstone and timber, with a bell over its ridge, its name over the door and two banners; on both sides the wings that later mayors gave it."""
    h = House(s).wall(-150, 150, -14, LOW + 2, 'white')
    h.chimney(-126, LOW + 86, fire=False).chimney(126, LOW + 86)
    h.long_roof(-150, 150, LOW + 14, 54, RED, hip=18).dormer(-104, LOW + 24, RED).dormer(104, LOW + 24, RED)
    h.windows([-132, -100, 100, 132], 30, 'arch')
    g = House(s + 1)
    turret(g, 0, 190, 32, 32, RED, 34)
    g.wall(-64, 64, 0, 64, 'brick').wall(-66, 66, -64, UP + 2, 'cream', True, plinth=False)
    g.gable(-66, 66, 64 + UP + 2, 0.72, 34, RED, 'cream', beams=True)
    h.over(g, 12)
    h.windows([-16, 16], 64 + 8, 'arch').windows([-44, 44], 20, 'arch').windows([-9, 9], 64 + UP + 8, 'small')
    for x in (-50, 50):
        h.pic(banner(), MID + x - 8, GROUND - 64 - 38, 2)
    h.door(0, 'hall')
    b = board('TOWN', 'HALL')
    h.pic(b, MID - b.width // 2, GROUND - 76, 3)
    return h.done()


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
    h.pic(Image.fromarray(a, 'RGBA'), MID + x - 12, GROUND - up - 36, 2)


def church(s=0):
    """The chapel of the first Keeper, of white stone: a high nave with its great window, an aisle on either side, and the bell tower that was built a hundred years later, on one side only."""
    h = House(s).wall(-78, 92, -12, 56, 'white').long_roof(-78, 92, 66, 34, RED, hip=10)
    h.windows([72], 28, 'arch')
    t = House(s + 1)
    t.cone(-72, 44, 168, 74, RED)
    t.wall(-93, -51, -4, 168, 'white')
    for up in (60, 118, 164):                                                    # a band of stone round each floor
        t._box(MID - 95, GROUND - up - 4, MID - 49, GROUND - up, '#fbf6ea')
        t._box(MID - 95, GROUND - up, MID - 49, GROUND - up + 1, '#a89aa2')
    h.over(t, 10)
    n = House(s + 2).wall(-46, 54, 0, 108, 'white')
    n.gable(-46, 54, 108, 1.06, 46, RED, 'white', over=8)
    for x in (-46, 48):                                                          # its buttresses
        n._box(MID + x - 4, GROUND - 92, MID + x + 10, GROUND, '#e6dbd2')
        n._box(MID + x - 4, GROUND - 92, MID + x - 2, GROUND, '#fbf6ea')
        n._box(MID + x + 7, GROUND - 92, MID + x + 10, GROUND, '#c0b2ae')
        for up, wide in ((92, 1), (50, 2)):
            n._box(MID + x - 4 - wide, GROUND - up, MID + x + 10 + wide, GROUND - up + 3, '#fbf6ea')
            n._box(MID + x - 4 - wide, GROUND - up + 3, MID + x + 10 + wide, GROUND - up + 4, '#a89aa2')
        n._box(MID + x - 6, GROUND - 7, MID + x + 12, GROUND, '#cdbfb4')
        n._box(MID + x - 6, GROUND - 7, MID + x + 12, GROUND - 5, '#fbf6ea')
    h.over(n, 12)
    g = stained(46, 70)
    h.pic(g, MID + 4 - g.width // 2, GROUND - 72 - g.height, 3)
    bell(h, -72, 124)
    h.windows([-72], 74, 'slit').windows([-72], 18, 'slit')
    h.door(4, 'great')
    out = h.done()
    out['lit'] = STAINED
    return out


def mill(s=0):
    a, b = -46, 46
    h = House(s).wall(a, b, 0, 62, 'stone').wall(a - 2, b + 2, -62, UP, 'planks', plinth=False)
    h.chimney(-28, 62 + UP + 70, 'pot').gable(a - 2, b + 2, 62 + UP, 0.95, 34, BROWN, 'planks', over=7)
    return h.windows([-20, 22], 62 + 8).windows([0], 62 + UP + 8, 'arch').windows([24], 22).door(-17, 'gate').done()


def keepers_tower(s=0):
    """The Keeper's Tower: round, of the wall's own stone, a gallery, and over it the lamp room with the Great Lantern. A door as for anybody else."""
    h = House(s).round_wall(0, 86, 160, 'stone')
    for wide, high, up in ((96, 13, 0), (92, 7, 156)):
        r = House(s + 1).round_wall(0, wide, high, 'stone')
        on = r.a[..., 3] > 0
        lit = np.clip(r.a[..., :3] * 1.22 + 30, 0, 255)
        lit[on & ~np.roll(on, 2, 0)] = rgb('#b9cbe0')
        h.a[:H - up][on[up:]] = np.dstack([lit, np.full(on.shape, 255.)])[up:][on[up:]]
    y0, dark, rim, pale = GROUND - 163, '#1e2132', '#6f87a8', '#b9cbe0'
    for x in range(MID - 48, MID + 48, 12):                                       # what bears the gallery
        h._box(x + 2, y0 - 2, x + 8, y0 + 5, '#54698a')
        h._box(x + 2, y0 - 2, x + 3, y0 + 5, rim)
    h._box(MID - 56, y0 - 10, MID + 56, y0, rim)
    h._box(MID - 56, y0 - 10, MID + 56, y0 - 7, pale)
    h._box(MID - 56, y0 - 1, MID + 56, y0, '#39445c')
    room, top = y0 - 10, y0 - 10 - 44
    h._box(MID - 34, top, MID + 34, room, '#7388b8')                               # the lamp room: panes between bars of iron
    h._box(MID - 34, top, MID - 12, room, '#8fa6d0')
    h._box(MID + 14, top, MID + 34, room, '#5a6c9c')
    for i, half in enumerate((4, 6, 8, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 8, 6, 5)):    # the Great Lantern, as big as a man
        h._box(MID - half, top + 14 + i, MID + half, top + 15 + i, '#ffd268' if 1 < i < 16 else '#8a6434')
    h._box(MID - 4, top + 18, MID + 4, top + 28, '#fff6cf')
    h._box(MID - 1, top, MID + 1, top + 14, '#8a6434')
    for x in (-34, -20, -7, 5, 18, 32):
        h._box(MID + x, top, MID + x + 2, room, dark)
    h._box(MID - 34, top + 21, MID + 34, top + 22, dark)
    for x in range(MID - 54, MID + 55, 9):                                        # the rail, as high as one's belt
        h._box(x, room - 15, x + 2, room, '#2f3a54')
    h._box(MID - 56, room - 17, MID + 56, room - 14, '#4d607e')
    h._box(MID - 56, room - 17, MID + 56, room - 16, pale)
    h.cone(0, 76, GROUND - top + 1, 58, RED)
    h.windows([-20], 62, 'slit').windows([16], 92, 'slit').windows([-10], 120, 'slit').door(0, 'great')
    return h.done()


def sheet():
    """Every one of them, to look at."""
    return [hut(1), hut(2, P.SLATE, 66, 'planks'), hut(3, P.MOSS, 62, 'grey'), cot(1), cot(2, P.PLUM, 130, 'sky', fire=-1), cot(3, RED, 108, 'cobble', False), narrow(1), narrow(2, P.SLATE, 72, 'cream', 2), narrow(3, TEAL, 80, 'ochre', 3, 'brick'),
            long(1), long(2, RED, 200, 'cobble', 56, 2, True), wing(1), wing(2, TEAL, 170, 'stone', 'ochre', -1, True), wing(3, STRAW, 146, 'cobble', 'sage', -1), wing(4, P.PLUM, 180, 'brick', 'cream', 1, True, P.SLATE), barn(1), barn(2, STRAW, 130, 'grey'), round_house(1),
            row_of(1, (64, 3, 'rose', RED, True), (52, 2, 'cream', P.MOSS, False), (72, 3, 'sky', P.SLATE, True), (52, 2, 'ochre', P.PLUM, False)), row_of(5, (68, 2, 'sage', STRAW, False), (62, 3, 'cream', TEAL, True)),
            smithy(1), shop(1), shop(2, P.SLATE, 'rose', 142, TEAL), inn(1), hall(1), church(1), mill(1), keepers_tower(1)]
