"""How they build in Saltmere: white cubes that lean on a hill, with lime on everything that keeps still; flat roofs on which one dries figs and sleeps in summer, domes as blue as the sea, doors and shutters in the same pot of paint,
steps up the outside because nobody wants to lose a room to a stair, and over every second wall a bougainvillea ("I want it to have more sand and santorini vibe", the user, 2027-01-02).

What was wrong with their first houses (maps/harbour.py): one looked at them from in front ("The props are really flat, not following the 25 deg rule"). So here every house is a solid that is as deep as it is broad: of each one sees its
front and, over that, its roof from above (`Isle.cube`): a white rim with round corners, behind it the floor of the terrace, sunk in. Nothing has a sharp edge; lime has been put on every spring for three hundred years.

They are put together as all houses are (maps/houses.py), from solids that have their place in space, at the same measure and from the same 25 degrees."""
import functools
import math

import numpy as np
from PIL import Image

from maps import houses as Q
from maps import pieces as P
from maps.coral import Reef
from maps.houses import FAR, GROUND, H, MID, W, S, _hash
from maps.kit import rgb
from maps.slant import Pad

LIME = ['#7f8cb0', '#aab6d0', '#ccd4e4', '#e6eaf2', '#f6f7f8', '#ffffff']                   # whitewash: blue in its shade, never grey
WARM = {'lime': LIME, 'ochre': ['#a87a50', '#cfa06a', '#e4bd84', '#f0d2a0', '#f8e4bc', '#fff4da'], 'rose': ['#a8686c', '#cc9088', '#e2b0a2', '#f0cabc', '#f8dfd2', '#fff2ea'], 'sky': ['#5f88b0', '#86aecc', '#a8cadf', '#c6dfec', '#deeff6', '#f4fbfd']}
SEA = ['#123468', '#1c4f96', '#2c74c4', '#5a9fe0', '#9ccdf4', '#e0f4ff']                       # the blue: domes, doors, shutters, beams
FLOOR = ['#a88468', '#cca888', '#e2c6a4', '#eed8ba', '#f6e8d0']                               # the floors of the terraces: pale tiles
THATCH = ['#5c4634', '#8a6a48', '#b09060', '#cfb482', '#ead6a8']
PINK = [('#8a1c4c', '#d23a78', '#f27aa8', '#ffc0d4'), ('#a02c2c', '#dc5040', '#f48a68', '#ffcaa8'), ('#9a5a14', '#e09a30', '#f8c860', '#fff0b4')]
GREEN = ['#1c4634', '#2f6b42', '#4d8f4c', '#82b45c']
DEEP = '#233252'                                                                             # inside


def limed(im):
    """A thing of the town's grey stone (slant.GREY), whitewashed."""
    from maps.slant import GREY
    a = np.array(im.convert('RGBA'))
    for g, c in zip(GREY, ('#3c4666', '#7f8cb0', '#b4bed6', '#d8dfea', '#eef1f6', '#ffffff')):
        a[(a[..., :3] == np.array(rgb(g))).all(-1) & (a[..., 3] > 0), :3] = rgb(c)
    return Image.fromarray(a, 'RGBA').copy()


class Isle(Reef):
    """A house of the island."""
    # ---- solids
    def _round(self, x0, x1, r):
        """How far the front of something with round corners lies back in each column: 0 in its middle, r at its ends."""
        e = np.clip(np.maximum(x0 + r - self.U, self.U - (x1 - r)), 0, r)
        return r - np.sqrt(np.clip(r * r - e * e, 0, None))

    def _lime(self, x0, x1, r, c=LIME, z=None, low=0.0):
        """Whitewash over a wall: light at its left corner, darker as it turns away at the right, a little blue at its foot; here and there the stone under it pushes through."""
        U = self.U
        k = np.full((H, W), 3.0)
        k += (U < x0 + r * 0.9) * 1.0 - (U > x1 - r * 0.9) * 1.0 - (U > x1 - 2) * 0.6
        if z is not None:
            k -= ((z - low) < 5) * 0.8
        patch = _hash(self.X // 7, self.Y // 4, self.seed + 3) > 0.94
        k += patch * 0.5
        return np.array([rgb(q) for q in c], float)[np.clip((k + 0.5).astype(int), 0, 5)]

    def mass(self, x0, x1, y0, y1, z0, z1, r=7, c=LIME, kind='w'):
        """The walls of a block with round corners. Its roof is put on it by `flat`, `terrace`, `vault` or `cupola`."""
        back = self._round(x0, x1, r)
        yf = y0 + back
        z = self.V - S * yf
        self._put((self.U > x0) & (self.U < x1) & (z > z0) & (z < z1), self._lime(x0, x1, r, c, z, z0), yf, kind)
        self.deep = max(self.deep, y1)
        return self

    def flat(self, x0, x1, y0, y1, z, r=7, colour=LIME[4]):
        """A lid: what of a block lies under the sky."""
        back = self._round(x0, x1, r)
        y = (self.V - z) / S
        self._put((self.U > x0) & (self.U < x1) & (y >= y0 + back) & (y <= y1 - back), colour, y, 'f')
        return self

    def terrace(self, x0, x1, y0, y1, z, r=7, rim=5, sunk=8, floor=FLOOR, c=LIME, tiles=9):
        """A flat roof that one lives on: a broad rim, and behind it the floor, `sunk` lower. One sees the inside of the far rim, never that of the near one."""
        U, V = self.U, self.V
        out, inn = self._round(x0, x1, r), self._round(x0 + rim, x1 - rim, max(2, r - 2))
        y = (V - z) / S
        whole = (U > x0) & (U < x1) & (y >= y0 + out) & (y <= y1 - out)
        hole = (U > x0 + rim) & (U < x1 - rim) & (y > y0 + rim + inn) & (y < y1 - rim - inn)
        col = np.array([rgb(q) for q in c], float)
        k = np.where(y > y1 - rim * 1.6, 5, 4)                                                   # the rim: its far side in the full light
        k = np.where((U > x1 - 2.5), 3, k)
        self._put(whole & ~hole, col[k], y, 'f')
        in_x = (U > x0 + rim) & (U < x1 - rim)
        far = y1 - rim - inn
        zb = V - S * far
        self._put(in_x & (zb > z - sunk) & (zb < z), col[np.where(U > x1 - rim - 5, 1, 2)], far, 'w')          # the far rim from inside: in the shade
        yf = (V - z + sunk) / S
        ground = in_x & (yf > y0 + rim + inn) & (yf < far)
        t = np.array([rgb(q) for q in floor], float)
        line = (np.floor(U + 400) % tiles == 0) | (np.floor(yf + 400) % (tiles + 3) < 1.6)
        n = _hash(np.floor((U + 400) / tiles), np.floor((yf + 400) / (tiles + 3)), self.seed)
        q = np.where(line, 1, 2 + (n > 0.34) + (n > 0.9))
        q = np.where(far - yf < 9, q - 1, q)                                                     # what the far rim throws
        q = np.where(U < x0 + rim + 3, q - 1, q)
        self._put(ground, t[np.clip(q, 0, 4)], yf, 'f')
        return self

    def cube(self, x0, x1, y0, y1, z0, z1, r=7, c=LIME, roof=True, **k):
        self.mass(x0, x1, y0, y1, z0, z1, r, c)
        wall = self.now
        self.terrace(x0, x1, y0, y1, z1, r, c=c, **k) if roof else self.flat(x0, x1, y0, y1, z1, r, c[4])
        self.now = wall
        return self

    def vault(self, x0, x1, y0, y1, z, high, c=LIME, rim=4):
        """A barrel roof with its round end to us, as they build it in the caves of the cliff."""
        U, V = self.U, self.V
        mid, half = (x0 + x1) / 2, (x1 - x0) / 2
        u = (U - mid) / half
        arch = np.where(np.abs(u) < 1, z + high * np.sqrt(np.clip(1 - u * u, 0, 1)), -999)
        zf = V - S * y0
        front = (np.abs(u) < 1) & (zf > z - 0.5) & (zf < arch)
        self._put(front, self._lime(x0, x1, 6, c), y0, 'w')
        wall = self.now
        col = np.array([rgb(q) for q in c], float)
        y = (V - arch) / S
        k = np.where(u < -0.45, 5, np.where(u < 0.15, 4, np.where(u < 0.6, 3, 2)))
        k = np.where(y < y0 + rim / S * 0.5, np.minimum(5, k + 1), k)
        self._put((np.abs(u) < 1) & (y > y0) & (y < y1), col[k], y, 'f')
        for off, tone in ((2.2, 2), (3.4, 4)):                                                   # a raised band round its face
            edge = front & (np.abs(arch - zf - off - 1) < 0.8)
            self._put(edge, c[tone], y0 - 0.2)
        self.now = wall
        self.deep = max(self.deep, y1)
        return self

    def cupola(self, x, yc, r, z, high=None, drum=0, c=SEA, star=True, windows=()):
        """A blue dome, on a drum if it is a great one. Smooth: its light lies on it in rounds, upper left."""
        if drum:
            self.round_wall(x, r + 1, yc, z, drum, 'plaster', LIME[4])
            base = self.now
            for t in map(math.radians, windows):                                                 # (where round it: 0 at its right, 90 towards us)
                xx = x - (r + 1) * math.cos(t)
                im, low = Q.bent(slit(), xx - x, r + 1)
                self.at(yc - r - 1).pic(im, int(xx) - im.width // 2, z + 9 + low, 'drum window', 6 - (r + 1) * (1 - math.sin(t)))
            self.now = base
            z += drum
        high = high or r * 0.92
        prof = lambda zs: r * np.sqrt(np.clip(1 - np.clip((zs - z) / high, 0, 1) ** 2, 0, 1))
        col = np.array([rgb(q) for q in c], float)

        def skin(u, zz, up, turn):
            l = 0.92 * up - 0.66 * u + np.where(turn > np.pi, 0.1, 0)
            k = np.where(l > 1.02, 4, np.where(l > 0.62, 3, np.where(l > -0.02, 2, np.where(l > -0.5, 1, 0))))
            f = (zz - z) / high
            k = np.where(f < 0.07, np.maximum(0, k - 1), k)                                      # (a dark line where it sits down)
            return col[k]
        self.turned(x, yc, prof, z, z + high, skin, 'r', True)
        part = self.now
        u, v = self.U - x + r * 0.34, self.V - S * (yc - r * 0.2) - z - high * 0.74                 # the sun on it
        self._put(((u / (r * 0.20)) ** 2 + (v / (r * 0.13)) ** 2 < 1) & (self.part == part), c[5], self.near - 0.01)
        if star:
            uu, vv, q = self.U - x, self.V - S * yc - z - high, max(2.6, r * 0.12)            # a ball of gold on a white foot: it is the sun that they steer by
            self._put((abs(uu) < q + 0.6) & (vv > -1.5) & (vv < 3), LIME[4], yc - 1, 's')
            self._put((abs(uu) < 1) & (vv >= 3) & (vv < 6), '#c08a38', yc - 1)
            d = np.hypot(uu, vv - 5 - q)
            self._put(d < q + 0.4, '#b0762c', yc - 1.1)
            self._put(np.hypot(uu + q * 0.2, vv - 5 - q * 1.2) < q * 0.82, '#f2c85c', yc - 1.2)
            self._put(np.hypot(uu + q * 0.4, vv - 5 - q * 1.45) < q * 0.34, '#fff6c8', yc - 1.3)
        self.now = part
        return self

    def steps(self, x0, y0, z0, n, run=8, rise=7, deep=16, side=1, c=LIME):
        """Steps up the outside of a wall, each a block; `side`: 1 they climb to the right. A rim runs up along their outer edge."""
        wall = self.now
        for i in range(n):
            a = x0 + i * run * side
            a, b = (a, a + run) if side > 0 else (a - run, a)
            z1 = z0 + (i + 1) * rise
            z = self.V - S * y0
            m = (self.U > a) & (self.U <= b)
            self._put(m & (z > 0) & (z < z1), c[3] if i else c[4], y0, 'w' if i == 0 else None)
            self._put(m & (z > 0) & (z < z1) & ((self.U - a) < 1), c[2], y0)
            y = (self.V - z1) / S
            self._put(m & (y >= y0) & (y < y0 + deep), c[4] if side > 0 else c[5], y)
            self._put(m & (y >= y0) & (y < y0 + 2.2), c[5], y - 0.05)
        self.now = wall
        return self

    # ---- what is in the walls
    def panes(self, xs, up, w=17, h=21, arch=6, c=SEA, shut=True, box=None):
        for x in xs:
            im = opening(w, h, arch, tuple(c), shut, box)
            self.pic(im, int(x) - im.width // 2, up - (6 if box is not None else 2), f'window at {x}, {up}')
        return self

    def leaf(self, x, w=25, h=44, arch=10, c=SEA, double=False, n=1, glass=False):
        im, back = entrance(w, h, arch, tuple(c), double, glass), self.back
        wall = self.part[int(GROUND - round(S * back) - 3 * n - 20), int(MID + x)]
        for i in range(n):
            half = w / 2 + 4 + 4 * (n - 1 - i)
            self.solid(x - half, x + half, back - 8 * (n - i), back, 3 * i, 3 * i + 3, LIME[2], LIME[4], LIME[5], flat='s')
        self.now = wall
        self.pic(im, int(x) - im.width // 2, 3 * n, f'door at {x}', 1.5)
        self.ways.append(int(x))
        return self

    def lantern(self, x, up):
        """A lamp of iron on the wall."""
        p = Pad(9, 14)
        p.box(3, 0, 6, 2, '#2c3a5c')
        p.box(1, 2, 8, 4, '#3c4c74')
        p.box(2, 4, 7, 10, '#ffd27a')
        p.box(3, 5, 5, 9, '#fff0b8')
        p.box(1, 10, 8, 12, '#2c3a5c')
        return self.pic(p.im, int(x) - 4, up, 'lantern', 0.6)

    def smoke(self, x, y, z, high=12):
        """A chimney: a white block with holes in its sides and a slab on it."""
        y0 = self.back + y
        self.cube(x - 6, x + 6, y0, y0 + 11, z, z + high, 3, roof=False)
        for dx in (-2.5, 2.5):
            zz = self.V - S * y0 - z - high + 5
            self._put((abs(self.U - x - dx) < 1.2) & (zz > 0) & (zz < 3), LIME[0], y0 - 0.1)
        self.solid(x - 8, x + 8, y0 - 2, y0 + 13, z + high, z + high + 3, LIME[3], LIME[5], LIME[5])
        self.fires.append((x, int(z + high + 3 + S * (y0 + 5))))
        return self

    # ---- and what people have put up
    def pergola(self, x0, x1, y0, y1, z, high=40, n=6, c=SEA, vine=0, seed=0, legs=4):
        """Beams over a terrace, on posts: one looks down on them, and through them. `vine`: how much of it the bougainvillea has."""
        for x in np.linspace(x0 + 3, x1 - 3, max(2, legs // 2)):
            for y in (y1 - 3, y0 + 1):
                self.solid(x - 2, x + 2, y, y + 3, z, z + high, c[1], c[3])
                v = self.V - S * y - z
                self._put((self.U > x - 2) & (self.U < x - 1) & (v > 0) & (v < high), c[3], y - 0.05)
                self.solid(x - 3.5, x + 3.5, y - 1, y + 4, z, z + 4, LIME[3], LIME[5])
        for y in (y0, y1 - 4):                                                                  # two long beams, and on them the short ones that run away from us
            self.solid(x0 - 3, x1 + 3, y, y + 4, z + high, z + high + 4, c[1], c[3], c[4])
        for i in range(n):
            x = x0 + (x1 - x0) * (i + 0.5) / n
            self.solid(x - 2.5, x + 2.5, y0 - 4, y1 + 4, z + high + 4, z + high + 8, c[2], c[3], c[4])
        if vine:
            r = np.random.default_rng(seed + 61)
            for i in range(int(vine * (x1 - x0) * (y1 - y0) / 42)):
                x, y = r.uniform(x0 - 4, x1 + 4), r.uniform(y0 - 4, y1 + 4)
                if _hash(int(x / 16), int(y / 12), seed) < 0.28 + vine * 0.5:
                    self.bloom(x, y, z + high + 8 + r.uniform(0, 4), r.uniform(4.5, 7), seed + i)
            for i in range(int(vine * 7)):                                                       # it hangs over the edge
                x = r.uniform(x0, x1)
                for k in range(int(r.integers(2, 5))):
                    self.bloom(x + r.uniform(-3, 3), y0 - 5, z + high + 5 - k * 5, 4.4 - k * 0.5, seed + i + k)
        return self

    def bloom(self, x, y, z, r, seed=0, c=None):
        """A tuft of bougainvillea: leaves under it, petals in the light."""
        c = c or PINK[0]
        u, v = self.U - x, self.V - S * y - z
        d = np.hypot(u, v * 1.12)
        m = d < r + 0.6 * np.sin(np.arctan2(v, u) * 5 + seed)
        if not m.any():
            return self
        n = _hash(self.X, self.Y, seed)
        k = np.where(v * 0.8 - u * 0.5 > r * 0.25, 2, np.where(v * 0.8 - u * 0.5 < -r * 0.42, 0, 1))
        col = np.array([rgb(q) for q in c], float)[np.clip(k + (n > 0.80), 0, 3)]
        leaf = np.array([rgb(q) for q in GREEN], float)[np.clip(k + (n > 0.6), 0, 3)]
        green = (_hash(self.X // 2, self.Y // 2, seed + 1) > 0.70) | (d > r - 1.0) & (v < 0)
        self._put(m, np.where(green[..., None], leaf, col), y, 's')
        return self

    def climber(self, x, y, z0, z1, r=7, seed=0, over=14, c=None):
        """A bougainvillea that has climbed up a corner and lies over the roof's edge."""
        wall, q = self.now, np.random.default_rng(seed + 71)
        for i in range(int((z1 - z0) / 11)):                                                    # its stem, a little green on it
            z = z0 + i * 11
            self.solid(x - 1 + math.sin(i) * 1.5, x + 1 + math.sin(i) * 1.5, y - 1.2, y - 0.4, z, z + 11, '#5c4034', '#7c5a44')
        for i in range(9):
            t = i / 8
            self.bloom(x + q.uniform(-3, 3), y - 1.5 - t * 0.1, z0 + (z1 - z0) * (0.34 + 0.62 * t), r * (0.5 + 0.45 * t), seed + i, c)
        for i in range(8):
            self.bloom(x + q.uniform(-over, over), y - 1 + q.uniform(0, 9), z1 + q.uniform(-4, 4), r * q.uniform(0.75, 1.1), seed + 20 + i, c)
        self.now = wall
        return self

    def jar(self, x, y, z, c=('#8a4a30', '#c07448', '#e0a070'), plant=0, high=12):
        """A pot on a terrace or beside a door, round, with its mouth open to the sky."""
        wall = self.now
        for i in range(high + 1):
            t = i / high
            half = 4.2 + 1.6 * math.sin(t * math.pi * 0.95) - (t > 0.82) * 0.8
            v = self.V - S * y - z - i
            m = (abs(self.U - x) < half) & (abs(v) < 0.9)
            self._put(m, c[1], y - 0.4, 's' if i == 0 else None)
            self._put(m & (self.U < x - half * 0.3), c[2], y - 0.45)
            self._put(m & (self.U > x + half * 0.5), c[0], y - 0.45)
        u, v = self.U - x, self.V - S * (y + 2) - z - high
        self._put((u / 4.6) ** 2 + (v / 2.2) ** 2 < 1, c[2], y - 0.5)
        self._put((u / 3.2) ** 2 + (v / 1.3) ** 2 < 1, '#4a2c28', y - 0.55)
        if plant:
            for i in range(5):
                self.bloom(x + (i - 2) * 2.6, y - 0.6 - i % 2 * 0.1, z + high + 4 + (i % 2) * 3, 4.2, plant * 7 + i, PINK[plant % 3])
        self.now = wall
        return self


# ---- doors and windows: recessed, as the walls are a yard thick

def _shape(w, h, arch):
    """What is open of something so broad and high with a round head."""
    u, y = np.arange(w) + 0.5 - w / 2, np.arange(h) + 0.5
    X, Y = np.meshgrid(u, y)
    return (Y >= arch) | ((X / (w / 2)) ** 2 + ((arch - Y) / max(1, arch)) ** 2 < 1)


@functools.lru_cache(None)
def opening(w=17, h=21, arch=6, c=tuple(SEA), shut=True, box=None):
    """A window: a band of fresh lime round it, its panes deep in the wall, blue shutters folded back on both sides, a sill that one could put a cake on. `box`: flowers."""
    side = w // 2 + 1 if shut else 0
    p = Pad(w + 2 * side + 6, h + 8)
    x0, y0 = side + 3, 3
    open_, band = _shape(w, h, arch), _shape(w + 4, h + 3, arch + 2 if arch else 0)
    for y in range(h + 3):
        for x in range(w + 4):
            if band[y, x]:
                p.dot(x0 - 2 + x, y0 - 2 + y, LIME[5] if x < 3 or y < 3 else LIME[4])
    for y in range(h):
        for x in range(w):
            if not open_[y, x]:
                continue
            edge = not (x > 0 and open_[y, x - 1]) or not (y > 0 and open_[y - 1, x])
            inner = not (x < w - 1 and open_[y, x + 1])
            deep = y < 3 or not open_[y - 3, x]
            if edge or inner:
                q = c[1] if edge else c[2]
            elif abs(x - (w - 1) / 2) < 1 or abs(y - h * 0.46) < 0.6:
                q = c[3] if not deep else c[1]
            else:
                q = Q.PANE[0] if deep else Q.PANE[3] if (x + y) % 9 in (2, 3) and y < h * 0.8 else Q.PANE[2] if y > h * 0.4 else Q.PANE[1]
            p.dot(x0 + x, y0 + y, q)
    for s in (-1, 1) if shut else ():                                                         # a shutter: seen a little from the side, its slats
        for y in range(1 if not arch else arch // 2, h):
            for i in range(side - 1):
                x = x0 - 3 - i if s < 0 else x0 + w + 2 + i
                top = arch // 2 + (i * arch // (2 * max(1, side)) if arch else 0)
                if y < top:
                    continue
                rim = i in (0, side - 2) or y in (top, h - 1) or y == h // 2
                p.dot(x, y0 + y, c[3] if rim else c[1] if (y - top) % 3 == 1 else c[2])
    p.box(x0 - 3, y0 + h, x0 + w + 3, y0 + h + 2, LIME[5])
    p.box(x0 - 3, y0 + h + 2, x0 + w + 3, y0 + h + 4, LIME[1])
    im = p.im
    if box is not None:
        q = Pad(im.width, im.height + 4)
        q.im.alpha_composite(im, (0, 0))
        for i in range(w // 2 + 3):
            x, y = x0 - 3 + i * 2, y0 + h - 1 + (i * 5) % 3
            q.disc(x, y, 1.9, 1.7, GREEN[1 + i % 2])
        for i in range(w // 2 + 1):
            x, y = x0 - 2 + i * 2.2, y0 + h - 2 + (i * 7) % 4
            q.disc(x, y, 1.3, 1.2, PINK[box % 3][1 + i % 2])
        im = q.im
    return im


@functools.lru_cache(None)
def slit():
    """A window of a drum: a narrow arch."""
    p = Pad(9, 15)
    for y in range(15):
        for x in range(9):
            d = math.hypot(x - 4, y - 4.5) if y < 4.5 else abs(x - 4)
            if d < 4.6:
                p.dot(x, y, LIME[5])
            if d < 3:
                p.dot(x, y, SEA[0] if y < 4 else Q.PANE[1] if (x + y) % 5 else Q.PANE[3])
    return p.im


@functools.lru_cache(None)
def entrance(w=25, h=44, arch=10, c=tuple(SEA), double=False, glass=False):
    """A door, as deep in the wall as the window: planks in blue, a ring to knock with."""
    p = Pad(w + 8, h + 4)
    x0, y0 = 4, 4
    open_, band = _shape(w, h, arch), _shape(w + 8, h + 4, arch + 4)
    for y in range(h + 4):
        for x in range(w + 8):
            if band[y, x]:
                p.dot(x, y, LIME[5] if x < 4 or y < 4 else LIME[3] if x > w + 5 else LIME[4])
    for y in range(h):
        for x in range(w):
            if not open_[y, x]:
                continue
            deep = y < 4 or not open_[y - 4, x]
            left = not (x > 0 and open_[y, x - 1])
            q = 1 if deep or left else 2
            board = x % 5
            if not deep:
                q = 3 if board == 1 else 1 if board == 0 else 2
                if y in (h - 10, h - 9, arch + 7, arch + 8):
                    q = 3 if y % 2 == 0 else 1
            if double and abs(x - (w - 1) / 2) < 0.8:
                q = 0
            p.dot(x0 + x, y0 + y, c[q])
    if glass:
        for y in range(arch // 2 + 3, arch + 6):
            for x in range(4, w - 4):
                if open_[y - 3, x] and abs(x - (w - 1) / 2) > 1:
                    p.dot(x0 + x, y0 + y, Q.PANE[3] if (x + y) % 6 in (1, 2) else Q.PANE[2])
    for dx in ((-3, 3) if double else (w // 2 - 4,)):
        x, y = x0 + w // 2 + dx, y0 + h - 21
        p.disc(x, y, 1.7, 1.7, '#f2c85c')
        p.dot(x - 1, y - 1, '#fff6c8')
    return p.im


def _plaster(w, h):
    im = np.tile(np.array(rgb(LIME[3]), float), (h, w, 1))
    yy, xx = np.mgrid[0:h, 0:w]
    im[_hash(xx // 7, yy // 4, 5) > 0.93] = rgb(LIME[4])
    return im


Q.MORE.update(plaster=_plaster)


# ---- the houses

def cube(s=0, w=92, deep=74, high=58, c='lime', side=1, top='smoke', vine=True):
    """One room and a roof to sit on."""
    a, b = -w // 2, w // 2
    k = WARM[c]
    h = Isle(s).cube(a, b, 0, deep, 0, high, 8, k)
    wall = h.now
    if w < 70:                                                                                  # (a hut: a door and a hole to look out of)
        h.at(0).leaf(-side * 9)
        h.panes([side * 19], 24, 10, 13, 5, shut=False)
    else:
        h.at(0).panes([side * (w // 2 - 23)], 20, shut=w >= 90, box=s % 3 if s % 2 else None)
        h.leaf(-side * (w // 2 - 30))
    if top == 'smoke':
        h.at(0).smoke(side * (w // 2 - 20), deep - 26, high - 8, 20)
    elif top == 'jars':
        for i in range(3):
            h.jar(side * (w // 2 - 18 - i * 14), deep - 18 - i % 2 * 5, high - 8, plant=(i + s) % 3)
    elif top == 'dome':
        h.cupola(side * (w // 2 - 30), deep * 0.56, 19, high - 8, drum=7, star=s % 2 == 0)
    h.now = wall
    return (h.climber(-side * (w // 2 - 5), 0, 0, high, 7, s) if vine else h).done()


def vaulted(s=0, w=74, deep=72, low=36, c='lime', n=1):
    """Under a barrel roof: half of it still is the cave that it was. `n`: how many of them lean on each other."""
    h = Isle(s)
    total = n * w
    for i in range(n):
        k = WARM[(c, 'rose', 'ochre', 'lime')[i % 4] if n > 1 else c]
        x0 = -total // 2 + i * w
        y0 = (0, 7, 3)[i % 3]
        h.mass(x0, x0 + w, y0, y0 + deep, 0, low, 2, k)
        h.vault(x0, x0 + w, y0, y0 + deep, low, w * 0.42, k)
        wall, m = h.now, x0 + w // 2
        z = h.V - S * y0 - low - w * 0.42 + 13                                                   # a round hole under its top, for the smoke
        for rr, q in ((6.4, LIME[5]), (4.4, SEA[1]), (3.4, DEEP)):
            h._put(np.hypot(h.U - m, z) < rr, q, y0 - 0.3 - (7 - rr) * 0.01)
        h.now = wall
        h.at(y0).leaf(m, 24, 39, 11)
        if w >= 76:
            h.panes([x0 + 12, x0 + w - 12], 22, 10, 14, 5, shut=False)
    return h.done()


def stepped(s=0, w=118, side=1, c='lime', c2='lime', vine=True):
    """Two rooms: the upper one stands back on the roof of the lower, steps lead up to it, and before its door lies the terrace."""
    a, b = -w // 2, w // 2
    k, k2 = WARM[c], WARM[c2]
    low, up, deep = 56, 48, 88
    h = Isle(s).cube(a, b, 0, deep, 0, low, 8, k)
    wall = h.now
    x0, x1 = (b - 64, b - 3) if side > 0 else (a + 3, a + 64)
    h.cube(x0, x1, 40, deep - 2, low - 8, low - 8 + up, 7, k2)
    upper = h.now
    h.at(40).pic(entrance(21, 36, 8), (x0 + x1) // 2 - 22 if side > 0 else (x0 + x1) // 2 - 6, low - 8, 'upper door', 1)
    h.now = upper
    h.at(40).panes([(x0 + x1) // 2 + 18 * side], low + 8, 11, 15, 5, shut=False)
    h.at(0)
    h.pergola(*((a + 8, x0 - 4) if side > 0 else (x1 + 4, b - 8)), 42, deep - 12, low - 8, 34, 4, vine=0.5 if vine else 0, seed=s)
    h.now = wall
    h.at(0).panes([side * (w // 2 - 24)], 20, box=s % 3)
    h.leaf(-side * 6, glass=True)
    h.now = wall
    return h.done()


def staired(s=0, w=104, side=1, c='lime'):
    """Its steps go up over its own front, to a door on the roof."""
    a, b = -w // 2, w // 2
    k = WARM[c]
    low, deep = 58, 76
    h = Isle(s).cube(a, b, 16, 16 + deep, 0, low, 8, k)
    wall = h.now
    n = 7
    x0 = (a + 40) if side > 0 else (b - 40)
    h.steps(x0, 0, 0, n, 8, 8, 16, side)
    h.cube(*((b - 46, b - 2) if side > 0 else (a + 2, a + 46)), 52, 16 + deep - 2, low - 8, low + 34, 6, k)
    h.at(52).pic(entrance(19, 32, 8), side * (w // 2 - 24) - 13, low - 8, 'upper door', 1)
    h.now = wall
    h.at(16).leaf(-side * (w // 2 - 21), n=1)
    h.jar(x0 + side * 7, 3, 8, plant=s % 3, high=10)
    return h.done()


def lane(s=0, side=1):
    """Three houses that have grown together in two hundred years, as they do here: a cube, a vault and a little dome, all at their own height."""
    h = Isle(s)
    o = lambda a, b: (a, b) if side > 0 else (-b, -a)
    h.cube(*o(-104, -20), 8, 92, 0, 60, 8)
    one = h.now
    h.cube(*o(-96, -50), 48, 90, 52, 94, 7)
    top = h.now
    h.mass(*o(-22, 46), 0, 80, 0, 42, 3, WARM['ochre'])
    h.vault(*o(-22, 46), 0, 80, 42, 30, WARM['ochre'])
    two = h.now
    h.cube(*o(44, 106), 14, 88, 0, 52, 8, WARM['lime'])
    three = h.now
    h.cupola(side * 76, 54, 20, 44, drum=8, star=True)
    h.now = top
    h.at(48).pic(entrance(19, 32, 8), side * -74 - 13, 52, 'upper door', 1)
    h.now = one
    h.at(8).leaf(side * -76)
    h.panes([side * -41], 20, 16, 20, box=0, shut=False)
    h.now = two
    h.at(0).leaf(side * 8, 25, 40, 12)
    h.panes([side * 37], 20, 10, 15, 5, shut=False)
    h.panes([side * 12], 53, 12, 7, 3, shut=False)
    h.now = three
    h.at(14).panes([side * 76], 20, box=1)
    h.now = one
    h.at(0).pergola(*o(-50, -24), 24, 70, 52, 30, 3, vine=0.7, seed=s, legs=4)
    h.climber(side * 49, 13, 0, 52, 6, s + 4)
    return h.done()


def steep(s=0, side=1):
    """And four, one over the other: who lives on top has the view, who lives below has the shade."""
    h = Isle(s)
    o = lambda a, b: (a, b) if side > 0 else (-b, -a)
    h.cube(*o(-92, 10), 0, 84, 0, 54, 8)
    a = h.now
    h.cube(*o(8, 92), 10, 92, 0, 68, 8, WARM['rose'])
    b = h.now
    h.cube(*o(-74, 0), 36, 92, 46, 92, 7)
    c = h.now
    h.cube(*o(-40, 24), 60, 104, 84, 124, 7)
    d = h.now
    h.cupola(side * -8, 84, 16, 116, drum=6)
    h.now = a
    h.at(0).leaf(side * -66)
    h.panes([side * -30], 19, box=2)
    h.now = b
    h.at(10).leaf(side * 65, glass=True)
    h.panes([side * 29], 24, 14, 20, box=0)
    h.now = c
    h.at(36).pic(entrance(20, 34, 8), side * -50 - 14, 46, 'middle door', 1)
    h.panes([side * -22], 64, 12, 15, 5, shut=False)
    h.now = d
    h.at(60).panes([side * -8], 95, 14, 17, 6)
    h.jar(side * -84, 12, 46, plant=1).jar(side * 2, 20, 46, plant=2)
    h.at(0).pergola(*o(30, 84), 40, 84, 60, 30, 5, vine=0.35, seed=s + 3)
    h.climber(side * 90, 9, 0, 68, 5, s + 1, 9)
    return h.done()


def church(s=0):
    """Our Lady of the Two Lights, over the whole town: the great dome, a small one for the children, and the wall with the three bells."""
    h = Isle(s)
    h.cube(-62, 62, 20, 112, 0, 78, 8, roof=False)                                            # the nave
    nave = h.now
    h.cupola(0, 70, 42, 78, high=42, drum=32, windows=(48, 132))
    h.cube(-112, -58, 34, 100, 0, 50, 8, roof=False)                                          # two lower sides
    left = h.now
    h.cupola(-85, 67, 21, 50, drum=7)
    h.mass(58, 112, 34, 100, 0, 40, 3)
    h.vault(58, 112, 34, 100, 40, 24)
    right = h.now
    U, V = h.U, h.V                                                                           # the gable before it: steps up to a round head, in it the door
    zf = V - S * 8
    edge = np.where(np.abs(U) < 22, 88 + 10 * np.sqrt(np.clip(1 - (U / 22) ** 2, 0, 1)), np.where(np.abs(U) < 36, 76, 64))
    face = (np.abs(U) < 48) & (zf > 0) & (zf < edge)
    h._put(face, h._lime(-48, 48, 6), 8, 'w')
    front = h.now
    y = (V - edge) / S
    h._put((np.abs(U) < 48) & (y > 8) & (y < 20), LIME[5], y, 'f')
    h._put(face & (edge - zf < 2), LIME[5], 7.9)
    h._put(face & (edge - zf >= 2) & (edge - zf < 3.2), LIME[2], 7.9)
    h.now = front
    h.at(8).leaf(0, 34, 48, 16, double=True, n=3)
    h.now = front
    h.at(8).pic(rose(), -11, 69, 'round window', 1)
    h.panes([-32, 32], 26, 12, 24, 6, shut=False)
    h.now = left
    h.at(34).panes([-85], 18, 14, 20, 6, shut=False)
    h.now = right
    h.at(34).panes([85], 18, 14, 20, 6, shut=False)
    return h.done()


def rose():
    p = Pad(23, 23)
    p.disc(11, 11, 11, 11, LIME[5])
    p.disc(11, 11, 9.4, 9.4, LIME[1])
    p.disc(11, 11.4, 8.4, 8.4, Q.PANE[1])
    for k in range(8):
        t = k * math.tau / 8
        for d in range(3, 9):
            p.dot(11 + d * math.cos(t), 11 + d * math.sin(t), SEA[3])
    for k in range(8):
        t = (k + 0.5) * math.tau / 8
        p.disc(11 + 5.6 * math.cos(t), 11 + 5.6 * math.sin(t), 1.4, 1.4, Q.PANE[3])
    p.disc(11, 11, 2.6, 2.6, '#f2c85c')
    return p.im


def windmill(s=0, r=31, high=78):
    """Round and white, its cap of thatch. The wheel turns before it (life: `jibs`), its hub so high over its foot: HUB."""
    h = Isle(s).round_wall(0, r, r, 0, high, 'plaster', LIME[4])
    wall = h.now
    thatch = np.array([rgb(c) for c in THATCH], float)

    def straw(u, z, up, turn):
        n = _hash(np.floor(turn * 26), np.floor(z / 9), s)
        k = 2.3 - u * 1.1 + (n > 0.66) * 0.8 - (n < 0.24) * 0.9 - (np.mod(z - 74, 9) < 1.4) * 0.9
        return thatch[np.clip((k + 0.5).astype(int), 0, 4)]
    prof = lambda zs: (r + 6) * np.clip(1 - (zs - high + 4) / 40, 0, 1) ** 0.86 + 1
    h.turned(0, r, prof, high - 4, high + 36, straw, 'r', True)
    roof = h.now
    u, v = h.U, h.V - S * (r * 0.06) - high - 9                                                 # the axle that comes out of it
    h._put((np.hypot(u, v) < 4.4), '#5c3628', -7, 's')
    h._put((np.hypot(u + 0.8, v - 0.8) < 2.6), '#a26c36', -7.1)
    h.now = wall
    h.at(0).leaf(0, 24, 42, 11)
    for x, z in ((-16, 45),):
        im, low = Q.bent(opening(11, 14, 5, tuple(SEA), False), x, r)
        h.now = wall
        h.pic(im, x - im.width // 2, z + low, f'window at {x}')
    return h.done()


HUB = 89                                                                                      # px: how high over its foot the wheel of a windmill turns


def light(s=0, r=25, high=128):
    """The lighthouse: white, its gallery and its cap blue."""
    h = Isle(s).round_wall(0, r, r, 0, high, 'plaster')
    wall, z = h.now, h.V - S * (r - np.sqrt(np.clip(1 - (h.U / r) ** 2, 0, 1)) * r)
    for lo, hi in ((34, 56), (84, 106)):
        band = (abs(h.U) < r) & (z > lo) & (z < hi) & (h.part == wall)
        u = h.U / r
        k = np.where(u < -0.35, 3, np.where(u < 0.35, 2, 1))
        h.a[band, :3] = np.array([rgb(c) for c in SEA], float)[k[band]]
    yc = r
    h.round_wall(0, r + 8, yc, high, 6, 'plaster', LIME[3])
    R = r + 6
    for k in range(30):
        t = k * math.tau / 30
        x, y = R * math.cos(t), yc + R * math.sin(t)
        v = h.V - S * y - high - 6
        h._put((abs(h.U - x) < 0.8) & (v > 0) & (v < 11), SEA[2], y)
    for zz in (10, 11):
        for sgn in (1, -1):
            y = yc - sgn * np.sqrt(np.clip(R * R - h.U ** 2, 0, None))
            h._put((abs(h.U) < R) & (abs(h.V - S * y - high - 6 - zz) < 0.9), SEA[4 if zz == 11 else 2], y - 0.1)
    h.round_wall(0, 14, yc, high + 6, 24, 'plaster')
    room = h.now
    v = h.V - S * (yc - np.sqrt(np.clip(14 * 14 - h.U ** 2, 0, None))) - high - 6
    on = (abs(h.U) < 14) & (h.part == room)
    k = np.where(abs(h.U + 2) < 4, 2, np.where(abs(h.U) < 9, 1, 0))
    h.a[on, :3] = np.array([rgb(c) for c in ('#e8b04a', '#ffe08a', '#fff6cc')], float)[k[on]]
    h.a[on & ((np.floor(h.U + 400) % 7 == 0) | (v < 2)), :3] = rgb(SEA[1])
    h.cupola(0, yc, 17, high + 29, high=15)
    h.now = wall
    h.at(0)
    for x, up in ((-9, 62), (9, 90)):
        im, low = Q.bent(opening(10, 13, 5, tuple(SEA), False), x, r)
        h.pic(im, x - im.width // 2, up + low, 'window')
    return h.leaf(0, 24, 42, 11, n=2).done()


def boathouses(s=0, n=4):
    """Where the boats sleep in winter: a row of them right on the sand, each with a door as broad as a boat in its owner's colour, and over that a room with a balcony for the owner."""
    h, w = Isle(s), 62
    doors = [('#8a2c34', '#c2453c', '#e0705c'), ('#1c4f96', '#2c74c4', '#5a9fe0'), ('#8a6a18', '#d8a430', '#f4cf6a'), ('#1e6a54', '#38967a', '#74c4a4'), ('#9a4a20', '#dc7a38', '#f4a868')]
    a = -n * w // 2
    for i in range(n):
        x0, hh = a + i * w, (92, 98, 90, 96, 93)[i % 5]
        h.cube(x0, x0 + w, 0, 62, 0, hh, 4)
        wall, c = h.now, doors[(i + s) % 5]
        z, u = h.V, h.U - x0 - w / 2
        g = (abs(u) < 23) & (z > 0) & (z < 44)
        h._put((abs(u) < 25) & (z > 0) & (z < 46), LIME[5], -0.2)
        h._put(g, c[1], -0.4)
        h._put(g & (np.floor(u + 400) % 6 == 0), c[0], -0.45)
        h._put(g & (np.floor(u + 400) % 6 == 1), c[2], -0.45)
        h._put(g & (z > 40), c[0], -0.46)
        h._put(g & (abs(u) < 0.9), c[0], -0.47)
        h._put(g & ((abs(z - 9) < 1.4) | (abs(z - 33) < 1.4)), c[2], -0.46)
        h._put((abs(abs(u) - 4) < 1.2) & (abs(z - 21) < 2), '#f2c85c', -0.5)
        h.solid(x0 + 3, x0 + w - 3, -9, 0, 49, 52, LIME[2], LIME[4], LIME[5])                   # the balcony, with a rail in the same colour
        zz = h.V + S * 9 - 52
        rail = (abs(u) < 27)
        h._put(rail & (zz > 11) & (zz < 13.5), c[1], -9)
        h._put(rail & (zz > 12.6) & (zz < 13.5), c[2], -9.1)
        h._put(rail & (zz > 0) & (zz < 11) & (np.floor(u + 400) % 6 < 1.5), c[1], -9)
        h.now = wall
        h.at(0).pic(entrance(19, 32, 7, tuple([c[0], c[0], c[1], c[2], c[2], LIME[5]])), int(x0 + 14) - 13, 52, None, 1)
        h.now = wall
        h.panes([x0 + 43], 64, 12, 15, 5, tuple([c[0], c[0], c[1], c[2], c[2], LIME[5]]), shut=False)
        h.ways.append(int(x0 + w / 2)) if i == 0 else None
    return h.done()


def keel_inn(s=2, w=212):
    """The Upturned Keel. They drew her up in the winter of the great storm, turned her over so that the snow wouldn't fill her, and somebody put a barrel under her. Since then she gets her coat of blue every spring, as if she were to sail again."""
    from maps import harbour as Hb
    keep, paint = Hb.HULL[:], ['#1c3a5c', '#2c5a86', '#3f79ac', '#5f9ac8', '#a4cce4']
    wood, Hb.KEEL[:] = list(Hb.KEEL), paint
    Hb.HULL[:] = ['#18304e', '#244a70', '#8a5a34', '#c08a4c', '#e8c88c']
    try:
        return Hb.keel_inn(s, w, 'plaster', tuple(SEA))
    finally:
        Hb.KEEL[:], Hb.HULL[:] = wood, keep


def shop(kind='fish', s=0, w=112, deep=78, high=62):
    """A shop is a cube like the others, but under its awning lies what it has, and over its door hangs what it is."""
    from maps import harbour as Hb
    a, b = -w // 2, w // 2
    h = Isle(s).cube(a, b, 0, deep, 0, high, 8)
    wall = h.now
    emblem = {'fish': 'fish', 'rope': 'anchor', 'glass': 'bottle', 'cloth': 'sail'}[kind]
    im = Hb.emblem(emblem)
    h.carve(im, -b + 14 if kind != 'cloth' else -b + 18, high - 6, 10)
    x0, x1 = a + 8, a + 62 - max(0, 112 - w)
    U, V = h.U, h.V
    h._put((U > x0 - 2) & (U < x1 + 2) & (V > 15) & (V < 50), LIME[5], -0.2)
    h._put((U > x0) & (U < x1) & (V > 17) & (V < 48), DEEP, -0.3)
    for row in (0, 1):                                                                           # shelves in the dark behind it, and what is on them
        zz = V - 24 - row * 13
        h._put((U > x0 + 2) & (U < x1 - 2) & (zz > 0) & (zz < 2), '#4c628c', -0.35)
        for i in range(7):
            x = x0 + 7 + i * 7.4
            col = {'fish': ('#c4dce4', '#d07868', '#8ca094'), 'rope': ('#dcb67c', '#b88a50', '#e8cc88'), 'glass': ('#7cd0b0', '#7cb0e0', '#e0b87c'), 'cloth': ('#d8705c', '#f0cc70', '#8cb4d0')}[kind][(i + row) % 3]
            if kind == 'cloth':
                h._put((np.abs(U - x) < 3) & (zz > 2) & (zz < 8), col, -0.36)
            else:
                h._put(np.hypot(U - x, (zz - 5) * (1.0 if kind != 'glass' else 0.7)) < 2.8, col, -0.36)
    h.solid(x0 - 3, x1 + 3, -26, 0, 0, 16, LIME[3], '#e8d2a8' if kind != 'fish' else '#d6ecf2', LIME[5])
    zz = V - S * -26
    for x in range(int(x0) + 2, int(x1) - 1, 10):
        h._put(np.abs(U - x - 2) + np.abs(zz - 8) < 4.6, SEA[2], -26.1)
        h._put(np.abs(U - x - 2) + np.abs(zz - 8) < 1.8, LIME[5], -26.2)
    lay = Pad(66, 15)
    if kind == 'fish':
        for i in range(44):
            lay.dot(1 + (i * 37) % 64, 1 + (i * 11) % 13, '#ffffff' if i % 3 else '#a8c8d8')
        for i, (x, y, c) in enumerate(((7, 3, 0), (20, 4, 1), (34, 3, 0), (47, 4, 2), (59, 3, 1), (12, 10, 2), (27, 10, 0), (41, 10, 1), (55, 10, 0))):
            lo, mi, hi = (('#3c5c7c', '#6c9ab8', '#c4dce4'), ('#8a3c3c', '#d07868', '#f4c0a8'), ('#4a5a5c', '#8ca094', '#dce4d4'))[c]
            lay.disc(x - 1, y, 5, 2.4, lo)
            lay.disc(x - 1, y - 0.4, 4.2, 1.7, mi)
            lay.disc(x - 1.6, y - 1, 2.8, 0.8, hi)
            lay.line(x + 4, y, x + 6, y - 2, lo)
            lay.line(x + 4, y, x + 6, y + 2, lo)
    elif kind == 'rope':
        for x in (9, 30, 52):
            for r, c in ((8, '#8a6238'), (6.6, '#dcb67c'), (5, '#8a6238'), (3.6, '#c89a5c'), (2, '#5c3c28')):
                lay.disc(x, 7, r, r * 0.62, c)
    elif kind == 'glass':
        for i, c in enumerate(('#5cae94', '#4c8cc0', '#9ccc7c', '#d8a05c', '#5cae94', '#a8d8e0', '#4c8cc0', '#d8a05c')):
            x, y = 5 + i * 8, 5 + i % 2 * 5
            lay.disc(x, y, 3.4, 2.8, c)
            lay.disc(x - 1, y - 1, 1.2, 1, '#f2fbf4')
    else:
        for i, c in enumerate((('#a4403a', '#d8705c'), ('#e0d4b8', '#fbf6ea'), ('#2f5076', '#6494b8'), ('#cc9a3c', '#f0cc70'))):
            lay.box(2 + i * 16, 2, 15 + i * 16, 13, c[0])
            lay.box(2 + i * 16, 2, 15 + i * 16, 6, c[1])
    h.carve(lay.im.crop((0, 0, x1 - x0 + 2, 15)), x0 - 1, 16 + S * 2, -26, edge=False)
    h.now = wall
    h.at(0).awning(x0 - 5, x1 + 5, 54, SEA, 13)
    h.now = wall
    h.at(0).leaf(b - 22)
    return h.done()


def master(s=0):
    """The harbourmaster's: a porch of three arches on the quay, and beside it a tower from which he counts his ships."""
    h = Isle(s)
    h.cube(-78, 34, 14, 86, 0, 62, 8)
    hall = h.now
    h.cube(28, 78, 10, 62, 0, 116, 7)
    tower = h.now
    h.cupola(53, 36, 19, 108, drum=7)
    h.now = hall
    h.at(14).panes([-56, -22, 12], 74 - 74 + 20, 13, 20, 6, shut=False) if False else None
    h.at(0).mass(-80, 30, 0, 14, 0, 42, 4)                                                       # the porch
    porch = h.now
    h.flat(-80, 30, 0, 14, 42, 4)
    h.now = porch
    for x in (-62, -25, 12):
        u, z = h.U - x, h.V
        hole = (np.abs(u) < 13) & (z > 0) & ((z < 22) | (u * u + (z - 22) ** 2 < 169))
        h._put(hole, '#6c7ca4', -0.1)
        h._put(hole & (z < 6), '#c8b89c', -0.15)
        h._put(hole & (u < -9), '#8f9dc0', -0.16)
        ring = (np.abs(u) < 15.5) & (z > 18) & (u * u + (z - 22) ** 2 < 240) & ~hole
        h._put(ring, LIME[5], -0.12)
    im = entrance(20, 32, 8)
    h.now = porch
    h.at(0).pic(im, -25 - im.width // 2, 2, 'door', 0.3)
    h.ways.append(-25)
    h.now = tower
    h.at(10).panes([53], 22, 14, 20, 6)
    h.panes([53], 70, 16, 22, 7, box=0)
    for x in (-66, -46):
        h.jar(x, 60, 54, plant=1 + (x < -50))
    return h.done()


def sheet():
    """One of each, for looking at."""
    return [cube(1), cube(2, 84, 70, 56, 'rose', -1, 'jars'), cube(3, 108, 78, 60, 'lime', 1, 'dome'), vaulted(1), vaulted(2, 70, 66, 34, 'ochre', 2), stepped(1), stepped(2, 112, -1, 'lime', 'ochre'), staired(1), staired(2, 100, -1, 'sky'), lane(1), lane(2, -1),
            steep(1), church(), windmill(), light(), boathouses(), master(), keel_inn(), shop('fish', 1), shop('rope', 2), shop('glass', 3), shop('cloth', 4)]
