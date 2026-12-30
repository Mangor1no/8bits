"""Houses of any size and shape. The packs have four; a town of four shapes looks as if one builder had put it up in a week. So each one here is put together
out of parts: walls of stone, cobble, planks or plaster on timber, roofs along the street or with the gable to it, wings, dormers, sheds, thatch,
and the packs' own windows, doors and chimneys. The sun stands high behind them: eaves, chimneys, dormers and wings throw their shadow straight
down on what lies under them, in soft steps (`SOFT`), and the left and the right of a house are lit alike. Nothing is scaled: every tile and window has the same size on a hut as on the inn."""
import functools
import math

import numpy as np
from PIL import Image

from maps import pieces as P
from maps.kit import ramped, rgb, tiled, trim, vendor

W, H, MID, GROUND = 360, 280, 180, 262
RED = ['#4e1228', '#7c1c2c', '#a83030', '#cc4c36', '#ea7e5c']
STRAW = ['#5a3a26', '#86582e', '#b07c3a', '#d2a24e', '#ecca7c']
TEAL = ['#1e3a44', '#2c5660', '#3f7a80', '#5f9e9c', '#92c6ba']
BROWN = ['#3a2230', '#5c3834', '#805040', '#a27050', '#c89870']
WOOD = ['#3c2430', '#6a4028', '#94602f', '#bc843e', '#dfae5c']


def _hash(a, b, s=0):
    v = np.sin(np.asarray(a) * 127.1 + np.asarray(b) * 311.7 + s * 74.7) * 43758.5453
    return v - np.floor(v)


SOFT = 0.6                                                                       # how much of a shade is left ("a little bit too harsh")


def soft(k):
    return k if k > 1 else 1 - (1 - k) * SOFT


def chimney_stack(ramp):
    """A chimney seen from a little above: a cap of stone with the flue in it, and the courses of its front. As everywhere on a house there is no black line round it:
    it ends in its own darker tone. 18 x 22."""
    R = [rgb(c) for c in ramp]
    a = np.zeros((22, 18, 4), np.uint8)

    def box(x0, y0, x1, y1, c):
        a[y0:y1, x0:x1] = (*c, 255)
    box(0, 0, 18, 7, R[3])                                                       # the cap: its top, with the light along both rims,
    box(1, 0, 17, 1, R[4])
    box(1, 4, 17, 5, R[4])
    box(4, 1, 14, 4, R[0])                                                       # the flue,
    box(5, 1, 13, 2, tuple(int(v * 0.62) for v in R[0]))
    box(0, 5, 18, 7, R[2])                                                       # and its front
    box(0, 1, 1, 7, R[1])
    box(17, 1, 18, 7, R[1])
    for y in range(7, 22):
        row, v = (y - 8) // 4, (y - 8) % 4
        for x in range(2, 16):
            u = (x + row % 2 * 3) % 6
            k = 0 if y == 7 else 1 if x in (2, 15) or v == 3 or u == 0 else 3 if v == 0 and u < 4 else 2
            a[y, x] = (*R[k], 255)
    return Image.fromarray(a, 'RGBA')


@functools.lru_cache(None)
def parts():
    c = tiled('main-characters-home', ['House_wall', 'windows1', 'windows2', 'House_roof'])
    c = trim(c.crop((0, 12, c.width, c.height)))
    t = tiled('glassblowers-workshop', ['Walls', 'Windows_top', 'Roof', 'stovepipe', 'Roof_detail'])
    g = P.guild()
    return {'win': c.crop((13, 98, 26, 114)), 'win2': t.crop((33, 118, 46, 133)), 'arch': g.crop((56, 54, 69, 71)), 'door': c.crop((87, 95, 107, 122)), 'gate': t.crop((54, 124, 72, 146)), 'hall': g.crop((59, 97, 87, 131)),
            'pot': chimney_stack(['#454f6c', '#5a6884', '#73839d', '#93a4ba', '#c0ccd9']), 'brick': chimney_stack(['#62333a', '#82463e', '#a45e46', '#c58058', '#e6b284']), 'stack': chimney_stack(['#4c3c44', '#645052', '#816a64', '#a08877', '#c8b096']), 'dormer': t.crop((54, 50, 75, 61))}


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
def stuff(kind, w=360, h=120):
    if kind == 'stone':
        return _blocks(['#3a4658', '#55667c', '#5f7288', '#687c92', '#8298ac'], None, w, h, 7, 8, 17, 3)
    if kind == 'white':
        return _blocks(['#a89aa2', '#dccfca', '#e6dbd2', '#eee6da', '#fbf6ea'], None, w, h, 8, 10, 20, 9)
    if kind == 'brick':
        im = np.tile(np.array(rgb('#e0b982'), float), (h, w, 1))
        b = _blocks(['#45407a', '#5f5aa0', '#7470b8', '#8884ca', '#a4a2de'], None, w, h, 5, 8, 14, 5)
        yy, xx = np.mgrid[0:h, 0:w]
        on = _hash(yy // 5, (xx + (yy // 5) * 5) // 13, 2) > 0.70
        return np.where(on[..., None], b, im)
    if kind == 'cobble':
        r = np.random.default_rng(4)
        yy, xx = np.mgrid[0:h, 0:w]
        n = w * h // 62
        px, py, tone = r.uniform(0, w, n), r.uniform(0, h, n), r.integers(0, 3, n)
        best, second, who = np.full((h, w), 1e9), np.full((h, w), 1e9), np.zeros((h, w), int)
        for i in range(n):
            y0, y1, x0, x1 = max(0, int(py[i]) - 16), int(py[i]) + 17, max(0, int(px[i]) - 16), int(px[i]) + 17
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
            n, t = int(r.integers(5, 9)), int(r.integers(1, 4))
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
        self.seed, self.fires, self.ways = seed, [], []
        self.Y, self.X = np.mgrid[0:H, 0:W]

    def _lay(self, mask, colour):
        self.a[mask, :3] = colour[mask] if getattr(colour, 'ndim', 0) == 3 else np.array(rgb(colour), float)
        self.a[mask, 3] = 255

    def _box(self, x0, y0, x1, y1, c):
        self._lay((self.X >= x0) & (self.X < x1) & (self.Y >= y0) & (self.Y < y1), c)

    def _dim(self, mask, k):
        k = soft(k)
        self.a[mask & (self.a[..., 3] > 0) & ~P.PANES(self.a), :3] *= np.array([k, k * 0.98, min(1, k + 0.06)])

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
        self.fires += h.fires
        self.ways += h.ways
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
        self._dim(m & ((self.X < x0 + 3) | (self.X >= x1 - 3)), 0.86)                # its corners
        self._dim(m & (self.Y >= y1 - 9), 0.90)
        self._dim(m & (self.Y < y0 + 9), 0.80)                                       # under the eaves
        self._dim(m & (self.Y < y0 + 6), 0.66)
        if plinth:
            self._box(x0 - 1, y1 - 4, x1 + 1, y1, '#cdb49c')
            self._box(x0 - 1, y1 - 4, x1 + 1, y1 - 2, '#f6e6c8')
            for x in range(x0 + 9, x1, 17):
                self._box(x, y1 - 4, x + 1, y1, '#8a6e68')
        return self

    def _tex(self, kind, x0, y1):
        t = stuff(kind)
        return t[(self.Y - y1) % t.shape[0], (self.X - x0 + self.seed * 31) % t.shape[1]]

    def frame(self, x0, x1, y0, y1, step=26):
        """Timber on plaster: posts, a rail, a brace at each end."""
        def beam(m):
            self._lay(m, '#7a4a2c')
        inside = (self.X >= x0) & (self.X < x1) & (self.Y >= y0) & (self.Y < y1)
        n = max(2, round((x1 - x0) / step))
        for i in range(n + 1):
            x = round(x0 + (x1 - 3 - x0) * i / n)
            beam(inside & (self.X >= x) & (self.X < x + 3))
            self._lay(inside & (self.X == x), '#a8703c')
        for y in (y0, y1 - 3):
            beam(inside & (self.Y >= y) & (self.Y < y + 3))
            self._lay(inside & (self.Y == y), '#a8703c')
        wide = (x1 - x0) / n
        for s, x in ((1, x0), (-1, x1)):
            t = (self.Y - y0) / max(1, y1 - y0)
            line = x + s * t * wide if s > 0 else x - t * wide
            beam(inside & (abs(self.X - line) < 1.6) & (abs(self.X - x) < wide))

    # ---- roofs
    def long_roof(self, x0, x1, eave, high, ramp, hip=0, over=5, thatch=False):
        """A roof along the street: we see its one side. `eave`: how high over the ground its lower edge is; `hip`: how far its ends lean in."""
        x0, x1, y1 = x0 + MID - over, x1 + MID + over, GROUND - eave
        y0 = y1 - high
        t = np.clip((y1 - self.Y) / high, 0, 1)
        lean = hip * t + (over * 0.4) * t
        edge = np.where(((self.X - x0) % 6 < 5), 1, 0) if not thatch else (2 * _hash(self.X, 3, self.seed)).astype(int) + (np.sin(self.X * 0.33) > 0.2)
        m = (self.X >= x0 + lean) & (self.X < x1 - lean) & (self.Y >= y0) & (self.Y < y1 + edge)
        self._lay(m, straw(self.Y - y0, self.X, self.seed) if thatch else tiles(ramp, self.Y - y0, self.X, self.seed))
        self._dim(m & (t > 0.72), 1.10)                                              # bright at the ridge, darker towards the eaves
        self._dim(m & (t < 0.42), 0.88)
        self._dim(m & (t < 0.18), 0.86)
        self._dim(m & (self.Y >= y1 - 2), 0.60)
        self._dim(m & ((self.X > x1 - lean - 3) | (self.X < x0 + lean + 2)), 0.86)
        ridge = STRAW if thatch else ramp
        a, b = x0 + hip + 2, x1 - hip - 2
        for i, c in enumerate((ridge[4], ridge[3], ridge[1])):
            self._box(a, y0 - 2 + i, b, y0 - 1 + i, c)
        for x in range(int(a) + 7, int(b), 12):
            self._box(x, y0 - 2, x + 1, y0 + 1, ridge[1])
        return self

    def gable(self, x0, x1, eave, slope, deep, ramp, kind='cream', over=5, foot=0, thatch=False, beams=False, peak=None):
        """A house with its gable to the street: the wall runs up to a point, and both sides of the roof run back from it. `deep`: how far."""
        a, b, y = x0 + MID, x1 + MID, GROUND + foot - eave
        mid = (a + b) / 2
        up = lambda x: y - slope * ((b - a) / 2 + over) + slope * abs(x + 0.5 - mid)          # the front edge of the roof
        rake = up(self.X)
        sag = np.where(abs(self.X + 0.5 - mid) > (b - a) / 2 - 3, 0, 0)
        roof = (abs(self.X + 0.5 - mid) < (b - a) / 2 + over) & (self.Y >= rake - deep + sag) & (self.Y < rake + 3)
        ty = np.floor(self.Y - rake + deep + 200)
        self._lay(roof, straw(ty, self.X, self.seed) if thatch else tiles(ramp, ty, self.X, self.seed))
        down = abs(self.X + 0.5 - mid) / ((b - a) / 2 + over)
        self._dim(roof & (down < 0.36), 1.10)                                        # bright at the ridge, darker towards the eaves, on both sides
        self._dim(roof & (down > 0.58), 0.84)
        self._dim(roof & (down > 0.82), 0.82)
        self._dim(roof & (self.Y > rake - 4), 0.80)
        wall = (self.X >= a) & (self.X < b) & (self.Y >= rake + 3) & (self.Y < y)
        self._lay(wall, self._tex(kind, a, int(y)))
        if beams:
            m = wall & ((abs(self.X + 0.5 - mid) < 1.6) | (self.Y >= y - 3) | (abs(self.Y - (y - slope * (b - a) / 4)) < 1.5))
            self._lay(m, '#7a4a2c')
        self._dim(wall & (self.Y < rake + 13), 0.82)                                 # the roof stands out over the gable
        self._dim(wall & (self.Y < rake + 9), 0.66)
        board = (abs(self.X + 0.5 - mid) < (b - a) / 2 + over) & (self.Y >= rake) & (self.Y < rake + 4)       # the boards along its edge
        self._lay(board, '#6a3c28')
        self._lay(board & (self.Y < rake + 2), '#b0763c')
        top = int(up(mid) - deep)                                                 # the ridge
        c = STRAW if thatch else WOOD
        self._box(mid - 1.5, top, mid + 1.5, up(mid), c[3])
        self._box(mid + 0.5, top, mid + 1.5, up(mid), c[2])
        return self

    def cone(self, x, wide, eave, high, ramp):
        """A round roof, to a point."""
        x += MID
        y1 = GROUND - eave
        t = np.clip((y1 - self.Y) / high, 0, 1)
        half = (wide / 2 + 5) * (1 - t) ** 0.86
        u = (self.X + 0.5 - x) / np.maximum(1, half)
        curve = np.sqrt(np.clip(1 - u * u, 0, 1)) * 5
        m = (abs(u) < 1) & (self.Y >= y1 - high) & (self.Y < y1 + curve)
        self._lay(m, tiles(ramp, np.floor(self.Y - curve + 400), np.floor(np.arcsin(np.clip(u, -1, 1)) * wide * 0.5 + 300), self.seed))
        self._dim(m & (abs(u) > 0.5), 0.84)
        self._dim(m & (abs(u) > 0.8), 0.80)
        self._box(x - 1, y1 - high - 7, x + 1, y1 - high + 2, '#d9a441')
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
            self.pic(im, MID + x - im.width // 2, GROUND - up - im.height, 2)
            if flowers:
                y = GROUND - up - 1
                self._box(MID + x - 8, y, MID + x + 8, y + 4, '#6a4028')
                for i in range(7):
                    self._box(MID + x - 7 + i * 2, y - 2 + i % 2, MID + x - 5 + i * 2, y + i % 2, ('#e85a5a', '#4c7a3a', '#ffd060', '#4c7a3a')[(i + self.seed) % 4])
        return self

    def door(self, x, kind='door', foot=0):
        im = parts()[kind]
        self.pic(im, MID + x - im.width // 2, GROUND + foot - im.height)
        self.ways.append(x)
        return self

    def shutters(self, xs, up, c='#4c7a5a'):
        for x in xs:
            for s in (-10, 7):
                self._box(MID + x + s, GROUND - up - 14, MID + x + s + 3, GROUND - up - 1, c)
        return self

    def barn_door(self, x, wide, high):
        x += MID
        self._box(x - wide // 2 - 2, GROUND - high - 2, x + wide // 2 + 2, GROUND, '#e8d4a8')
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

    def dormer(self, x, up, ramp, wide=26):
        """A small window house on a roof."""
        h = House(self.seed + 3)
        h.wall(x - wide // 2 + 3, x + wide // 2 - 3, -up, 17, 'cream', plinth=False)
        h.gable(x - wide // 2 + 3, x + wide // 2 - 3, 15, 0.7, 9, ramp, foot=-up, over=3)
        return self.over(h, 7).windows([x], up + 1)

    def awning(self, x0, x1, up, ramp, deep=13):
        x0, x1, y = x0 + MID, x1 + MID, GROUND - up
        for i in range(deep):
            for x in range(x0 - i // 5, x1 + i // 5):
                on = ((x - x0) // 6) % 2 == 0
                c = ramp[3] if on else '#f6ecd8'
                if i < 2:
                    c = ramp[4] if on else '#ffffff'
                if i > deep - 4:
                    c = ramp[2] if on else '#d8c8c0'
                    if i == deep - 1 and (x - x0) % 6 in (0, 5):
                        continue
                self.a[y + i, x] = (*rgb(c), 255)
        m = (self.X >= x0) & (self.X < x1) & (self.Y >= y + deep) & (self.Y < y + deep + 5)
        self._dim(m, 0.72)
        return self

    def shed(self, x0, x1, eave, high, ramp, glow=False, posts=True):
        """A roof on posts, leaning on the house: open in front."""
        a, b = x0 + MID, x1 + MID
        self._box(a + 2, GROUND - eave, b - 2, GROUND - 5, '#3a2430')
        if glow:                                                                 # a forge
            self._box(a + 8, GROUND - 20, a + 30, GROUND - 5, '#5a4a54')
            self._box(a + 8, GROUND - 21, a + 30, GROUND - 18, '#8a7680')
            self._box(a + 12, GROUND - 16, a + 26, GROUND - 7, '#e8602c')
            self._box(a + 14, GROUND - 13, a + 24, GROUND - 7, '#ffb040')
            self._box(a + 17, GROUND - 10, a + 21, GROUND - 7, '#fff2b0')
        self.long_roof(x0, x1, eave, high, ramp, over=3)
        if posts:
            for x in (a, (a + b) // 2 - 1, b - 4):
                self._box(x, GROUND - eave, x + 4, GROUND, '#6a4028')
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
        return {'im': im.crop((x0, y0, x1, y1)), 'fires': [(x + off, up) for x, up in self.fires], 'doors': [x + off for x in self.ways], 'off': off}


# ---- the houses of a town

def hut(s=0, c=STRAW, w=44, wall='cobble'):
    return House(s).wall(-w // 2, w // 2, 0, 24, wall).gable(-w // 2, w // 2, 24, 0.85, 20, c, wall if wall != 'cobble' else 'planks', thatch=c is STRAW).door(0).done()


def cot(s=0, c=STRAW, w=84, wall='cream', beams=True, high=36, fire=1):
    """Low and broad, its roof pulled down over its ears."""
    h = House(s).wall(-w // 2, w // 2, 0, 28, wall, beams)
    h.chimney(fire * (w // 2 - 16), 28 + high + 16)
    h.long_roof(-w // 2, w // 2, 26, high, c, hip=12, over=7, thatch=c is STRAW)
    d = -fire * (w // 2 - 20)
    return h.windows([x for x in range(-w // 2 + 14, w // 2 - 8, 24) if abs(x - d) > 18], 7, 'win2').door(d).done()


def narrow(s=0, c=RED, w=54, wall='rose', storeys=3, below='stone', sign=False):
    """A town house: one room wide, and up."""
    h = House(s).wall(-w // 2, w // 2, 0, 30, below)
    top = 30
    for i in range(storeys - 1):
        h.wall(-w // 2 - 2, w // 2 + 2, -top, 26, wall, True, plinth=False)
        top += 26
    h.chimney(w // 2 - 8, top + 48, 'stack')
    h.gable(-w // 2 - 2, w // 2 + 2, top, 0.95, 26, c, wall, over=4, beams=True)
    for i in range(storeys - 1):
        h.windows([-w // 4, w // 4], 35 + 26 * i, 'win', flowers=(i + s) % 2 == 0)
    return h.windows([w // 4 + 1], 8).door(-w // 4 + 2).done()


def long(s=0, c=P.MOSS, w=180, wall='stone', high=48, dormers=3, two=False):
    """A long house along the street."""
    base = 30
    h = House(s).wall(-w // 2, w // 2, 0, 30, wall)
    if two:
        h.wall(-w // 2 - 2, w // 2 + 2, -30, 26, 'cream', True, plinth=False)
        base = 56
    h.chimney(-w // 2 + 24, base + high + 15).chimney(w // 2 - 30, base + high + 15, 'pot', fire=not two)
    h.long_roof(-w // 2, w // 2, base - 2, high, c, hip=10 if two else 0)
    for i in range(dormers):
        h.dormer(round(-w / 2 + w * (i + 1) / (dormers + 1)), base + 8, c)
    if two:
        h.windows(range(-w // 2 + 16, w // 2 - 6, 26), 35, 'win')
    d = -w // 6
    return h.windows([x for x in range(-w // 2 + 16, w // 2 - 8, 26) if abs(x - d) > 20 and abs(x + d) > 16], 9, 'win').door(d).door(-d, 'gate').done()


def wing(s=0, c=RED, w=112, wall='cobble', upper='cream', side=1, tall=0, c2=None):
    """Two houses that grew together: a long one, and one with its gable to the street that stands a little further out."""
    a, b = (-w // 2, w // 2)
    h = House(s).wall(a, b, -8, 28 + tall, wall)
    h.chimney(-side * (w // 2 - 18), 28 + tall + 60)
    h.long_roof(a, b, 34 + tall, 38, c2 or c, hip=0)
    g0, g1 = (b - 58, b + 4) if side > 0 else (a - 4, a + 58)
    far = [x for x in range(a + 14, b - 8, 24) if (x < g0 - 10 if side > 0 else x > g1 + 14)]
    h.windows(far, 16, 'win2')
    g = House(s + 1).wall(g0, g1, 0, 32, wall)
    if tall:
        g.wall(g0 - 2, g1 + 2, -32, tall, upper, True, plinth=False)
    g.gable(g0 - 2 * bool(tall), g1 + 2 * bool(tall), 32 + tall, 0.9, 34, c, upper, beams=not tall)
    h.over(g, 10)
    m = (g0 + g1) // 2
    h.windows([m], 34 + tall + 4, 'arch').windows([m - 14, m + 14] if tall else [m + side * 14], 38 if tall else 9, 'win')
    if tall:
        h.windows([m + side * 14], 9)
    return h.door(m - side * 12).done()


def barn(s=0, c=BROWN, w=108, wall='red'):
    h = House(s).wall(-w // 2, w // 2, 0, 42, wall, plinth=False).gable(-w // 2, w // 2, 42, 0.62, 44, c, wall, over=6)
    return h.barn_door(0, 44, 36).windows([0], 48, 'arch').windows([-38, 38], 14, 'win2').done()


def round_house(s=0, c=TEAL, w=52, high=74):
    h = House(s).round_wall(0, w, high, 'white').cone(0, w, high - 4, 58, c)
    return h.windows([-10, 12], 44, 'arch').door(0).done()


def row_of(s, *who):
    """Town houses wall to wall, none like the next: (width, storeys, wall, roof, gable or not)."""
    h = House(s)
    x = -sum(w for w, *_ in who) // 2
    for i, (w, n, wall, c, g) in enumerate(who):
        a, b, top = x, x + w, 28 + 25 * (n - 1)
        h.seed = s + i
        if g:
            h.gable(a, b, top, 0.9, 24, c, wall, over=2, beams=True)
        else:
            h.chimney(b - 12, top + 48, 'stack')
            h.long_roof(a, b, top - 1, 34, c, over=2)
        for k in range(1, n):
            h.wall(a, b, -28 - 25 * (k - 1), 25, wall, True, plinth=False)
            h.windows([a + w // 4 + 1, b - w // 4 - 1] if w > 40 else [(a + b) // 2], 32 + 25 * (k - 1), 'win', flowers=(i + k) % 2 == 0)
        h.wall(a, b, 0, 28, ('stone', 'cobble', 'brick')[(i + s) % 3])
        h.door(a + 14 if i % 2 else b - 14).windows([b - 14 if i % 2 else a + 14], 8)
        x += w
    return h.done()


def smithy(s=0):
    back = House(s + 1).shed(18, 82, 30, 24, BROWN, glow=True)
    h = House(s).wall(-62, 22, 0, 34, 'stone')
    h.chimney(4, 34 + 62, 'pot')
    h.gable(-62, 22, 34, 0.8, 34, P.SLATE, 'cobble', beams=True)
    h.windows([-46], 11).windows([-20], 38, 'arch').door(-22, 'gate')
    return back.over(h, 9).done()


def shop(s=0, c=RED, wall='ochre', w=92, stripes=RED):
    h = House(s).wall(-w // 2, w // 2, 0, 34, 'cobble').wall(-w // 2 - 2, w // 2 + 2, -34, 22, wall, True, plinth=False)
    h.chimney(-w // 2 + 16, 56 + 56).long_roof(-w // 2 - 2, w // 2 + 2, 54, 40, c, hip=8).dormer(w // 5, 62, c)
    h.windows([-w // 4, 0, w // 4], 37).windows([-w // 4 - 4, -w // 4 + 9], 9).door(w // 4)
    return h.awning(-w // 2 + 4, 4, 34, stripes).done()


def inn(s=0):
    """The Lantern Inn: the greatest house of the town but for the hall."""
    h = House(s).wall(-104, 60, 0, 32, 'cobble').wall(-106, 62, -32, 28, 'cream', True, plinth=False)
    h.chimney(-84, 60 + 66).chimney(20, 60 + 66)
    h.long_roof(-106, 62, 58, 50, TEAL, hip=0)
    h.dormer(-78, 68, TEAL).dormer(-40, 68, TEAL).dormer(-2, 68, TEAL)
    g = House(s + 1).wall(34, 104, 0, 32, 'cobble').wall(32, 106, -32, 28, 'cream', True, plinth=False).wall(32, 106, -60, 22, 'cream', True, plinth=False)
    g.gable(32, 106, 82, 0.86, 44, TEAL, 'cream', beams=True)
    h.over(g, 10)
    h.windows([-94, -70, -46, -22, 2], 38, 'win', flowers=True).windows([52, 86], 38).windows([69], 66, 'arch').windows([69], 90, 'arch')
    h.windows([-92, -68, 10], 10).windows([88], 9).door(-30, 'hall').door(60, 'gate')
    return h.done()


def hall(s=0):
    """The town hall of the pack, with the wings that later mayors gave it."""
    h = House(s).wall(-126, 126, -14, 40, 'white')
    h.chimney(-108, 54 + 60, fire=False).chimney(108, 54 + 60)
    h.long_roof(-126, 126, 52, 46, RED, hip=14).dormer(-94, 62, RED).dormer(94, 62, RED)
    h.windows([-112, -92, 92, 112], 24, 'arch')
    h.pic(P.town_hall(), MID - 72, GROUND - 135, 9)
    h.ways.append(0)
    return h.done()


def mill(s=0):
    h = House(s).wall(-32, 32, 0, 44, 'stone').wall(-34, 34, -44, 26, 'planks', plinth=False)
    h.chimney(-20, 70 + 50, 'pot').gable(-34, 34, 70, 1.0, 26, BROWN, 'planks', over=6)
    return h.windows([-14, 16], 50).windows([0], 78, 'arch').windows([16], 14).door(-12, 'gate').done()


def deepen(im, ramp=None):
    """A house of the packs' with a roof in our colours (`ramp`), in the same light as ours: its eaves and beams throw a shadow on the walls."""
    a = np.array(ramped(im, ramp, P.RED) if ramp else im).astype(float)
    on, glass = a[..., 3] > 128, P.PANES(a)
    roof = on & (np.array(ramped(im, P.MOSS, P.RED)) != np.array(im)).any(-1)
    h, w = on.shape
    X, Y = np.meshgrid(np.arange(w), np.arange(h))

    def dim(m, k):
        k = soft(k)
        a[m & on & ~glass, :3] *= np.array([k, k * 0.98, min(1, k + 0.06)])
    under = lambda far: np.any([np.roll(roof, i, 0) for i in range(1, far + 1)], 0) & ~roof
    dim(under(8), 0.82)
    dim(under(4), 0.76)
    foot = np.array([np.nonzero(c)[0].max() if c.any() else 0 for c in roof.T])[None, :]
    dim(roof & (Y > foot - 7) & (foot > h * 0.4), 0.84)                          # and it is darker towards its eaves
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')


def pack(kind, ramp=None):
    """One of the packs' own."""
    im = {'cottage': lambda: trim(tiled('main-characters-home', ['House_wall', 'windows1', 'windows2', 'House_roof']).crop((0, 12, 999, 999))), 'timber': lambda: tiled('glassblowers-workshop', ['Walls', 'Windows_top', 'Roof', 'stovepipe', 'Roof_detail']),
          'guild': P.guild, 'chapel': lambda: P.CHAPEL(129, 0, 256, 159)}[kind]()
    im = trim(im)
    if kind == 'cottage':                                                        # without its painted smoke
        a = np.array(im)
        a[:11, :38] = 0
        im = Image.fromarray(a, 'RGBA')
    if kind in ('cottage', 'timber'):
        im = deepen(im, ramp)
    elif ramp:
        im = ramped(im, ramp, P.RED)
    dx, up = {'cottage': (-41, im.height - 14), 'timber': (-17, im.height - 2)}.get(kind, (0, 0))
    return {'im': im, 'fires': [(dx, up)] if up else [], 'doors': [34 if kind == 'cottage' else 0], 'off': 0}


def sheet():
    """Every one of them, to look at."""
    return [hut(1), hut(2, P.SLATE, 48, 'planks'), hut(3, P.MOSS, 40, 'grey'), cot(1), cot(2, P.PLUM, 96, 'sky', fire=-1), cot(3, RED, 76, 'cobble', False), narrow(1), narrow(2, P.SLATE, 50, 'cream', 2), narrow(3, TEAL, 58, 'ochre', 3, 'brick'),
            long(1), long(2, RED, 150, 'cobble', 42, 2, True), wing(1), wing(2, TEAL, 126, 'stone', 'ochre', -1, 24), wing(3, STRAW, 104, 'cobble', 'sage', -1), wing(4, P.PLUM, 134, 'brick', 'cream', 1, 26, P.SLATE), barn(1), barn(2, STRAW, 92, 'grey'), round_house(1),
            row_of(1, (46, 3, 'rose', RED, True), (38, 2, 'cream', P.MOSS, False), (52, 3, 'sky', P.SLATE, True), (36, 2, 'ochre', P.PLUM, False)), row_of(5, (50, 2, 'sage', STRAW, False), (44, 3, 'cream', TEAL, True)), smithy(1), shop(1), shop(2, P.SLATE, 'rose', 104, TEAL), inn(1), hall(1), mill(1)]
