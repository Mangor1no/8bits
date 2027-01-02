"""What the houses of Saltmere have from the sea: the Upturned Keel, an inn under a ship that was turned over (limed and painted by maps/islands.py), the signs of the shops, and `Quay`, a house with bowed surfaces, portholes and things
hung out, which the merfolk's houses (maps/coral.py) and the white town's (maps/islands.py) are built on. Put together from solids as all houses are (maps/houses.py), from the same 25 degrees."""
import functools
import math

import numpy as np
from PIL import Image

from maps import houses as Q
from maps import pieces as P
from maps.houses import COT, FAR, GROUND, H, LOW, MID, TOP, UP, W, House, S, _hash, bays
from maps.kit import rgb
from maps.lodges import Lodge, Skin, _soft, _tones, shakes
from maps.slant import LINE, Pad

FOOT = ['#4c5668', '#76808e', '#98a0a6', '#b6b8b4', '#d6d2c6']                              # the stone that all of it stands on
TAR = ['#221c2a', '#332b36', '#453a42', '#5a4c50', '#7a6a66']
PAINT = {'white': ['#8e96a4', '#c6c8c8', '#dcdad2', '#ebe7da', '#faf6ea'], 'sea': ['#2c4a62', '#436a86', '#5c87a0', '#7aa4b6', '#a6c8d0'], 'brick': ['#562430', '#843a3a', '#a65046', '#c06c56', '#dc9478'],
         'ochre': ['#76502a', '#a87834', '#cc9c46', '#e0b866', '#f2d898'], 'mint': ['#3c6058', '#5a867a', '#7ba696', '#9ec2ae', '#c8e0ca'], 'rose': ['#7e4850', '#b07470', '#cc9488', '#e0b0a0', '#f2d2c0'],
         'grey': ['#4a5060', '#6c7480', '#8a9098', '#a6aaac', '#c8c8c2']}
TRIM = ['#7c8494', '#b8bcc0', '#dedcd4', '#f2eee2', '#ffffff']                              # white woodwork round windows and doors
LEAF = {'blue': ['#1e3450', '#2f5076', '#44709a', '#6494b8', '#98c0d4'], 'red': ['#4a1a24', '#7a2a2e', '#a4403a', '#c65e4a', '#e49070'], 'green': ['#1e3a34', '#2e584c', '#447866', '#649a82', '#98c4a6'], 'yellow': ['#6a4420', '#a0702a', '#cc9a3c', '#e6bc5c', '#f8de98'],
        'white': TRIM, 'tar': TAR}


# ---- what the walls are of

def _rubble(tones, seed, n_=92):
    def make(w, h):
        r = np.random.default_rng(seed)
        yy, xx = np.mgrid[0:h, 0:w]
        n = w * h // n_
        px, py, tone = r.uniform(0, w, n), r.uniform(0, h, n), r.integers(0, 3, n)
        best, second, who = np.full((h, w), 1e9), np.full((h, w), 1e9), np.zeros((h, w), int)
        for i in range(n):
            s = np.s_[max(0, int(py[i]) - 30):int(py[i]) + 31, max(0, int(px[i]) - 30):int(px[i]) + 31]
            d = np.hypot(xx[s] - px[i], (yy[s] - py[i]) * 1.35)
            closer = d < best[s]
            second[s] = np.where(closer, best[s], np.minimum(second[s], d))
            who[s] = np.where(closer, i, who[s])
            best[s] = np.where(closer, d, best[s])
        c = np.array([rgb(q) for q in tones], float)
        k = 1 + tone[who]
        k = np.where((xx - px[who]) + (yy - py[who]) < -3, k + 1, k)
        return c[np.where(second - best < 1.3, 0, np.minimum(k, 4))]
    return make


def _clap(name):
    """Boards that lie, each over the one below it."""
    def make(w, h):
        c = np.array([rgb(q) for q in PAINT[name]], float)
        r = np.random.default_rng(len(name) * 7)
        yy, xx = np.mgrid[0:h, 0:w]
        v, row = yy % 6, yy // 6
        off = r.integers(0, 90, h // 6 + 2)[row]
        col = (xx + off) // 74
        n = _hash(row, col, 5)
        k = 2 + (n > 0.62) * 1 - (n < 0.16) * 0
        k = np.where(v == 0, 4, np.where(v == 5, 1, k))
        k = np.where(((xx + off) % 74 == 0) & (v > 0), 1, k)
        worn = (_hash(xx // 3, yy // 2, 9) > 0.965) & (v > 0) & (v < 5)
        return c[np.where(worn, 1, k)]
    return make


def _tarred(w, h):
    c, im, x, r = np.array([rgb(q) for q in TAR], float), np.zeros((h, w, 3)), 0, np.random.default_rng(16)
    while x < w:
        n, t = int(r.integers(6, 10)), int(r.integers(1, 3))
        im[:, x:x + n] = c[t]
        im[:, x:x + 1] = c[min(4, t + 2)]
        im[:, min(w, x + n) - 1] = c[0]
        for _ in range(4):
            y = int(r.integers(0, h))
            im[y:y + int(r.integers(4, 12)), min(w - 1, x + 2 + int(r.integers(0, max(1, n - 4))))] = c[min(4, t + 1)]
        x += n
    return im


def _strakes(w, h):
    """A ship's side: long planks that lie, tarred, each with its nails."""
    c = np.array([rgb(q) for q in HULL], float)
    yy, xx = np.mgrid[0:h, 0:w]
    v, row = yy % 8, yy // 8
    n = _hash(row, (xx + row * 41) // 96, 3)
    k = 2 + (n > 0.6) * 1 - (n < 0.22) * 1
    k = np.where(v == 0, k + 1, np.where(v == 7, 0, k))
    k = np.where(((xx + row * 41) % 96 == 0) & (v < 7), 0, k)
    k = np.where((v == 3) & ((xx + row * 13) % 24 == 5), 0, k)
    return c[np.clip(k, 0, 4)]


HULL = ['#2c2028', '#4a3232', '#68463a', '#86604a', '#ac8664']
Q.MORE.update({'lime': _rubble(['#a8a8b0', '#d4d0ca', '#e2ddd2', '#ebe6da', '#faf6ea'], 24), 'flint': _rubble(['#454c5c', '#6e7886', '#868e98', '#9ca2a4', '#c6c8c2'], 25, 70), 'tar': _tarred, 'strakes': _strakes,
               'ashlar': lambda w, h: Q._blocks(['#868e9c', '#b6babc', '#c6c6c0', '#d4d0c4', '#ece6d6'], None, w, h, 9, 12, 24, 19), **{'clap-' + k: _clap(k) for k in PAINT}})


# ---- and what the roofs are of

def pan(d, t, ramp, seed, light):
    """Pantiles: each a wave, so the roof is ribbed from its ridge to its eaves; every row throws its shade on the next."""
    u, v, row, col = np.mod(t, 7), np.mod(d, 9), np.floor(d / 9), np.floor(t / 7)
    n = _hash(row, col, seed)
    k = np.select([u < 1, u < 3, u < 5, u < 6], [1.9, 3.1, 2.2, 1.2], 0.2) + (n > 0.74) * 0.7 - (n < 0.18) * 0.7
    k = np.where(v < 1, k + 0.5, np.where(v >= 8, k - 1.5, k))
    return _tones(ramp, k, light)


def slates(d, t, ramp, seed, light):
    return Q.tiles(ramp, d, t, seed) * light[..., None]


def strakes(d, t, ramp, seed, light):
    """A hull: planks that run from stem to stern."""
    row, v = np.floor(d / 8), np.mod(d, 8)
    n = _hash(row, np.floor((t + row * 53) / 110), seed)
    k = 2 + (n > 0.64) * 0.8 - (n < 0.2) * 0.8 + (v < 1) * 0.9 - (v >= 7) * 2.2
    k = np.where((np.mod(t + row * 53, 110) < 1) & (v < 7), 0.4, k)
    k = np.where((v >= 3) & (v < 4) & (np.mod(t + row * 17, 26) < 1), 0.4, k)
    weed = _soft(t, d, 30, 10, seed + 4) > 0.80                                                # where the weed has dried on it
    got = _tones(ramp, k, light)
    got[weed] = _tones(['#2e3a30', '#40523c', '#5a6e48', '#788a58', '#9aa870'], k, light)[weed]
    return got


PAN = Skin(['#57232a', '#8a3c30', '#b0573e', '#cf7c54', '#eaaa80'], pan)
GREY = Skin(['#2c3444', '#485466', '#64728a', '#8492a4', '#aeb8c2'], pan)
SLATE = Skin(P.SLATE, slates)
SILVER = Skin(['#3a3a48', '#5c5e6c', '#7e828c', '#a0a4a8', '#c6c8c4'], shakes, mossy=0.0)
KEEL = Skin(HULL, strakes)


Q.CHIMNEY.update({'limed': ['#5c6272', '#9aa0a8', '#cfccc6', '#e8e3d8', '#faf6ea'], 'clay': ['#4e2630', '#82443c', '#a45e46', '#c27c58', '#e2ac82']})


class Quay(Lodge):
    """A house of the harbour: as any house (maps/houses.py), and what only they have."""
    def _edge(self, mask, z, depth, thatch):
        return House._edge(self, mask, z, depth, False)                                        # (nothing grows on these roofs, so nothing hangs over their edge)

    def stack(self, x, y, top, kind='limed', pots=1, wide=15, deep=12):
        """A chimney with pots of clay on it, for the wind comes from the sea."""
        self.chimney(x, y, top, kind, True, wide, deep)
        y0 = self.back + y + deep / 2 - 3
        for i in range(pots):
            c = x + (i - (pots - 1) / 2) * 8
            z, lid = self.V - S * y0, (self.V - top - 7) / S
            p = ('#8a3c30', '#b0573e', '#dc8a60', '#eaaa80') if kind == 'limed' else ('#8a6a50', '#c8a880', '#e6d0a8', '#f6e8c8')
            m = self._put((abs(self.U - c) < 2.6) & (z > top - 1) & (z < top + 7), p[1], y0, 's')
            m |= self._put((self.U > c - 2.6) & (self.U < c - 1.2) & (z > top - 1) & (z < top + 7), p[2], y0 - 0.1)
            m |= self._put((self.U > c + 1.4) & (self.U < c + 2.6) & (z > top - 1) & (z < top + 7), p[0], y0 - 0.1)
            m |= self._put((abs(self.U - c) < 3.1) & (z > top + 5) & (z < top + 7), p[2], y0 - 0.2)
            m |= self._put((abs(self.U - c) < 3.1) & (lid >= y0) & (lid < y0 + 5), p[3], y0 - 0.1)
            m |= self._put((abs(self.U - c) < 1.7) & (lid >= y0 + 1) & (lid < y0 + 4), '#3a2028', y0 - 0.2)
            self.own[m] = len(self.whole)                                                      # (they belong to it)
        x, up = self.fires[-1]
        self.fires[-1] = (x, up + 6)
        return self

    def wall(self, x0, x1, up, high, kind, beams=False, plinth=None, ends=True):
        plinth = up == 0 if plinth is None else plinth
        House.wall(self, x0, x1, up, high, kind, beams, False)
        if kind.startswith('clap') or kind == 'tar':                                          # boards at its corners
            z, c = self.V - round(S * self.back), TRIM if kind != 'tar' else TAR
            for a, b, k in ((x0, x0 + 3, 3), (x1 - 3, x1, 2)) if ends else ():
                self._paint((self.U > a) & (self.U < b) & (z > up) & (z < up + high), c[k])
        mine = self.now
        if plinth:
            z = self.V - round(S * self.back)
            foot = (self.U > x0 - 1) & (self.U < x1 + 1) & (z > 0) & (z < 8)
            q = np.floor(self.U + 400 + np.floor(z / 4) * 7).astype(int)
            k = 2 + (_hash(q // 13, np.floor(z / 4), self.seed) > 0.6) - (q % 13 == 0) * 2
            self._put(foot, np.array([rgb(c) for c in FOOT], float)[np.clip(np.where(z > 7, 4, k), 0, 4)], self.back - 1, 'w')
        self.now = mine
        return self

    def panes(self, xs, up, w=18, h=22, cols=2, arch=0, trim=TRIM, box=False, name='window'):
        """Windows with white woodwork round them. `box`: flowers under them."""
        for x in xs:
            im = Q.window(w, h, arch, cols, 0.5, trim)
            if box:
                one = Image.new('RGBA', (w + 4, h + 5))
                one.paste(im, (2, 0))
                one.paste((*rgb('#44709a'), 255), (0, h, w + 4, h + 5))
                one.paste((*rgb('#6494b8'), 255), (0, h, w + 4, h + 1))
                for i in range((w + 2) // 2):
                    one.paste((*rgb(('#5e8a4a', '#f2eee2', '#5e8a4a', '#e0705c', '#7aa65a')[(i + self.seed) % 5]), 255), (1 + i * 2, h - 2 + i % 2 * 2, 3 + i * 2, h + i % 2 * 2))
                im = one
            self.pic(im, int(x) - im.width // 2, up - 5 * bool(box), f'{name} at {x}, {up}')
        return self

    def boards(self, xs, up, c='#44709a', high=21, half=9):
        """Shutters: a board on each side of a window."""
        lo, hi = '#%02x%02x%02x' % tuple(int(v * 0.66) for v in rgb(c)), '#%02x%02x%02x' % tuple(min(255, int(v * 1.28)) for v in rgb(c))
        z = self.V - round(S * self.back)
        for x in xs:
            for s in (-1, 1):
                u = (self.U - x) * s - half - 1
                here = (u > 0) & (u < 7) & (z > up) & (z < up + high)
                self._put(here, c, self.back - 0.3)
                for m, k in ((u < 1, lo), (u > 6, lo), (z > up + high - 1, hi), (z < up + 1, lo), (np.floor(z - up) % 4 == 2, lo), ((np.floor(z - up) % 4 == 3) & (u > 1) & (u < 6), hi)):
                    self._put(here & m, k, self.back - 0.3)
        return self

    def porthole(self, x, up, r=7, glass=('#3a4c86', '#5a7cc0', '#8cb0e4')):
        """A round window in a ring of brass."""
        p = Pad(r * 2 + 1, r * 2 + 1)
        p.disc(r, r, r, r, '#6e4a24')
        p.disc(r, r, r - 0.8, r - 0.8, '#c8963c')
        p.disc(r - 0.4, r - 0.4, r - 1.2, r - 1.2, '#f0cc70')
        p.disc(r, r, r - 2.2, r - 2.2, '#4a3040')
        p.disc(r, r, r - 2.8, r - 2.8, glass[1])
        for i in range(-r, r + 1):
            for j in (0, 1):
                x_, y_ = r + i, r - i * 0.8 - 1 + j
                if math.hypot(x_ - r, y_ - r) < r - 3:
                    p.dot(x_, y_, glass[2])
        for y in range(r + 1, 2 * r):
            for x_ in range(2 * r):
                if math.hypot(x_ - r, y - r) < r - 3 and y > r + 2:
                    p.dot(x_, y, glass[0])
        return self.pic(p.im, int(x) - r, up, f'porthole at {x}')

    def leaf(self, x, c='blue', w=26, h=45, arch=4, double=False, n=1):
        """A door in this colour, on a step of stone."""
        im, back, wall = Q.door(w, h, arch, LEAF[c], double), self.back, self.now
        wall = self.part[int(GROUND - round(S * back) - 3 * n - 20), int(MID + x)]
        for i in range(n):
            half = w / 2 + 1 + 4 * (n - 1 - i)
            self.solid(x - half, x + half, back - 7 * (n - i), back, 3 * i, 3 * i + 3, FOOT[2], FOOT[3], FOOT[4], flat='s')
        self.now = wall
        self.pic(im, int(x) - w // 2, 3 * n, f'door at {x}', 1.5)
        self.ways.append(x)
        return self

    def hoist(self, x, z, long=17, load=None, front=7):
        """A beam under the gable with a block and a hook on it, for whatever has to go up."""
        y0 = self.back - front - long
        self.solid(x - 2, x + 2, y0, self.back, z, z + 4, TAR[2], TAR[4], '#a08c80')
        v = self.V - S * y0
        drop = 30 if load is None else 22
        self._put((abs(self.U - x) < 0.6) & (v > z - drop) & (v < z), '#d8c090', y0 - 0.2)
        self._put((abs(self.U - x) < 2.5) & (v > z - 6) & (v < z - 1), '#8a5a34', y0 - 0.3)
        self._put((abs(self.U - x) < 1.5) & (v > z - 5) & (v < z - 2), '#c08a4c', y0 - 0.4)
        if load is not None:
            self.carve(load, x - load.width // 2, z - drop - load.height, y0)
        return self

    def net(self, x0, x1, z0, z1):
        """A net hung out to dry on the wall, with its floats along the top."""
        z, u, mid = self.V - round(S * self.back), self.U, (x0 + x1) / 2
        sag = 5 * (1 - ((u - mid) / ((x1 - x0) / 2)) ** 2)
        m = (u > x0) & (u < x1) & (z < z1 - sag) & (z > z0 + 3 * np.sin(u * 0.4))
        a, b = np.floor(u + z + 400).astype(int) % 5, np.floor(u - z + 800).astype(int) % 5
        self._put(m & ((a == 0) | (b == 0)), '#cdbb92', self.back - 0.4)
        top = (u > x0) & (u < x1) & (abs(z - z1 + sag) < 1)
        self._put(top, '#8a6a44', self.back - 0.5)
        for i in range(int((x1 - x0) // 9) + 1):
            c = x0 + 2 + i * 9
            s = 5 * (1 - ((c - mid) / ((x1 - x0) / 2)) ** 2)
            self._put((np.hypot(u - c, z - z1 + s) < 2.3), '#d8683c', self.back - 0.6)
            self._put((np.hypot(u - c + 0.6, z - z1 + s - 0.6) < 1.1), '#f2a06c', self.back - 0.7)
        return self

    def surface(self, zf, x0, x1, y0, y1, colour, roof=True, kind='r', step=0.25):
        """Any bowed thing: `zf(u, ys)` its height over these places (NaN: not there), `colour(U, Y)`: what it is painted with. What one sees of a column is where it climbs up the picture."""
        y_at, on = np.zeros((H, W)), np.zeros((H, W), bool)
        ys = np.arange(y0, y1 + step, step)
        for i in range(max(0, int(MID + x0)), min(W, int(MID + x1) + 1)):
            z = zf(i + 0.5 - MID, ys)
            ok = np.isfinite(z)
            if not ok.any():
                continue
            v, yy = z[ok] + S * ys[ok], ys[ok]
            top = np.maximum.accumulate(v)
            new = np.r_[True, top[1:] > top[:-1]]
            line = self.V[:, i]
            on[:, i] = (line >= v[0]) & (line <= top[-1])
            y_at[:, i] = np.interp(line, v[new], yy[new])
        self._put(on, colour(self.U, y_at), y_at, kind, roof)
        return self


def emblem(kind):
    """What a shop has over its door, so that one knows it from the other side of the harbour."""
    if kind == 'fish':
        p = Pad(50, 26)
        p.disc(21, 12, 17, 8.4, '#3c5c7c')
        p.disc(21, 11.4, 16, 7.4, '#6c9ab8')
        p.disc(20, 9.6, 13, 4.6, '#a4c8d4')
        for i in range(12):
            p.line(36 + i * 0.9, 12 - i * 0.75, 36 + i * 0.9, 12 + i * 0.75, '#4c7494' if i % 3 else '#3c5c7c')
        for i in range(9):
            p.line(14 + i, 4 - math.sin(i / 8 * math.pi) * 3.4, 14 + i, 5, '#4c7494')
        for x, y in ((16, 12), (20, 15), (24, 11), (28, 14), (22, 8), (12, 15)):
            p.dot(x, y, '#dceef0')
            p.dot(x + 1, y, '#4c7494')
        p.disc(8, 10, 2.4, 2.4, '#f6f2e4')
        p.disc(8, 10, 1.2, 1.2, '#221c2a')
        p.line(4, 15, 8, 16, '#2c4460')
        return p.ink()
    if kind == 'anchor':
        p = Pad(36, 40)
        for dx, c in ((0, '#5c6484'), (1, '#8490ac'), (2, '#b0bccc')):
            p.line(16 + dx, 9, 16 + dx, 33, c)
        p.disc(17, 6, 4.6, 4.6, '#8490ac')
        p.disc(17, 6, 2.4, 2.4, '#00000000'[:7])
        p.box(9, 13, 26, 16, '#8490ac')
        p.box(9, 13, 26, 14, '#dce4ee')
        for s in (-1, 1):
            for i in range(14):
                t = i / 13
                x, y = 17 + s * 14 * math.sin(t * 1.5), 34 - 11 * (1 - math.cos(t * 1.5))
                p.disc(x, y, 1.9, 1.9, '#8490ac' if s < 0 else '#5c6484')
            p.line(17 + s * 15, 20, 17 + s * 10, 25, '#b0bccc' if s < 0 else '#8490ac', 2)
        im = p.ink()
        a = np.array(im)
        yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
        a[np.hypot(xx - 18 + (40 - a.shape[1]) * 0, yy - 7) < 2.1] = 0
        return Image.fromarray(a, 'RGBA')
    if kind == 'bottle':                                                                       # a ship in it
        p = Pad(50, 26)
        p.disc(20, 13, 18, 10.5, '#3c7264')
        p.disc(20, 13, 16.6, 9.2, '#7cb8a4')
        p.disc(20, 17, 14.6, 4.6, '#4c86a0')
        p.box(36, 8, 44, 18, '#5a9684')
        p.box(36, 8, 44, 10, '#a8d8c4')
        p.box(43, 7, 48, 19, '#a8703c')
        p.box(43, 7, 48, 9, '#d8a868')
        p.line(12, 16, 28, 16, '#6a4028', 2)
        p.line(14, 18, 26, 18, '#6a4028')
        p.line(20, 6, 20, 16, '#6a4028')
        for i in range(7):
            p.line(21, 7 + i, 21 + i, 7 + i, '#fbf6ea')
            p.line(19 - i * 0.8, 8 + i, 19, 8 + i, '#e6dcc8')
        p.line(8, 6, 22, 4, '#e2f4ea')
        p.line(6, 9, 9, 7, '#e2f4ea')
        return p.ink()
    if kind == 'wheel':                                                                        # a ship's wheel
        p = Pad(40, 40)
        for k in range(8):
            t = k * math.tau / 8
            p.line(19 + 4 * math.cos(t), 19 + 4 * math.sin(t), 19 + 17 * math.cos(t), 19 + 17 * math.sin(t), '#a8703c', 2)
            p.disc(19 + 17 * math.cos(t), 19 + 17 * math.sin(t), 1.9, 1.9, '#d8a868')
        for k in range(150):
            t = k * math.tau / 150
            for r, c in ((10, '#7a4a2c'), (11, '#a8703c'), (12, '#d8a868'), (13, '#7a4a2c')):
                p.dot(19 + r * math.cos(t), 19 + r * math.sin(t), c)
        p.disc(19, 19, 4, 4, '#c8963c')
        p.disc(18.4, 18.4, 2, 2, '#f6dc90')
        return p.ink()
    p = Pad(40, 44)                                                                            # a sail on its yard
    p.line(19, 2, 19, 42, '#7a4a2c', 2)
    p.box(4, 6, 36, 8, '#a8703c')
    for y in range(26):
        t = y / 25
        half = 14 + 2.5 * math.sin(t * math.pi)
        for x in range(int(-half), int(half) + 1):
            p.dot(20 + x, 9 + y, ('#cfc0a0', '#e8dcc0', '#f6eeda')[1 + (x < -3) - (x > half * 0.55)] if (x + 15) % 8 else '#cfc0a0')
    for i in range(7):
        p.line(13 + i * 0.3, 16 + i * 2, 27 - i * 0.3, 16 + i * 2, '#c2584a' if i < 6 else '#e8dcc0', 1) if i % 3 == 1 else None
    return p.ink()


# ---- the houses


def keel_inn(s=2, w=222, walls='flint', trim=None):
    """The Upturned Keel. They drew her up in the winter of the great storm, turned her over so that the snow wouldn't fill her, and somebody put a barrel under her."""
    long, deep, high, rim = w / 2, 42.0, 56.0, 58.0
    mid, y0 = 6 + deep, 14
    h = Quay(s).at(y0).wall(-long + 14, 80, 0, 66, walls)
    ends = lambda u: np.clip((u / long - 0.42) / 0.58, 0, 1)                                     # 0 as far as she is broad, 1 at her stem
    half = lambda u: deep * np.where(u < 0, 1 - 0.10 * np.clip(-u / long, 0, 1) ** 3, np.sqrt(np.clip(1 - ends(u) ** 2.2, 0, 1)))
    tall = lambda u: high * np.where(u < 0, 1 - 0.05 * np.clip(-u / long, 0, 1) ** 2, np.clip(1 - ends(u) ** 2.8, 0, 1) ** 0.5)
    sheer = lambda u: -5 * np.clip(u / long, 0, 1) ** 2 - 2 * np.clip(-u / long, 0, 1) ** 2                                  # (her gunwale bends down to the ground at her bow)
    bow = lambda d: np.clip(1 - np.abs(d) ** 2.5, 0, 1) ** 0.60

    def z(u, y):
        d = (y - mid) / max(0.1, half(u))
        return np.where((np.abs(d) <= 1) & (abs(u) < long), rim + sheer(u) + tall(u) * bow(d), np.nan)

    def colour(u, y):
        above, below = rim + sheer(u) + tall(u) + S * mid, rim + sheer(u) + S * (mid - half(u))
        f = np.clip((above - h.V) / np.maximum(1, above - below), 0, 1)                            # 0 at her keel, 1 at her gunwale: each plank runs from stem to stern
        run = 72 * (0.62 * f + 0.38 * (1 - (1 - f) ** 2)) + 0.01                                   # (up there one looks along them, so they are narrower)
        light = np.where(run < 15, 1.08, np.where(run > 55, 0.90, 0.99)) * np.where(ends(u) > 0.62, 0.90, 1.0)
        return KEEL.skin(np.minimum(run, 71.9), u + 300, s, light)
    h.surface(z, -long, long, mid - deep, mid + deep, colour)
    U = h.U
    on = np.abs(U) < long
    yf = mid - half(U)
    lip = h.V - (rim + sheer(U)) - S * yf                                                        # her gunwale: a clean line round her
    for lo, hi, c in ((-4, -3, HULL[0]), (-3, -1, HULL[2]), (-1, 1, HULL[3]), (1, 2, HULL[4]), (2, 3, HULL[0])):
        h._put(on & (lip > lo) & (lip <= hi), c, yf - 1, None, True)
    top = rim + sheer(U) + tall(U) + S * mid                                                     # her keel, down to the stem
    along = on & (U < long - 1)
    for lo, hi, c in ((-2, -1, HULL[0]), (-1, 2, HULL[2]), (2, 4, HULL[4])):
        h._put(along & (h.V > top + lo) & (h.V <= top + hi), c, mid - 2, None, True)
    h.solid(-long - 6, -long + 1, mid - 3, mid + 2, rim + 4, rim + 50, '#a8703c', '#ecd4a0', '#ecd4a0')        # the rudder
    h.stack(40, mid + 12, int(rim + high + 20), 'limed' if trim else 'clay', 2, 20, 13)
    h.now = h.part[GROUND - 24, MID - 60]
    h.at(y0)
    h.panes([-long + 27, -long + 57, 46], 17, 22, 24, 3, trim=list(trim[:5]) if trim else LEAF['yellow'])
    h.porthole(68, 22, 7)
    h.leaf(0, 'blue' if trim else 'red', 40, 44, 6, True, 2)
    for sgn in (-1, 1):
        h.solid(sgn * 28 - 3, sgn * 28 + 3, -6, -1, 0, 62, HULL[2], HULL[4], HULL[4])
    h.solid(-36, 36, -8, 8, 62, 67, HULL[2], HULL[3], HULL[4])
    h.carve(emblem('wheel'), -21, 66, -9)
    return h.done()
