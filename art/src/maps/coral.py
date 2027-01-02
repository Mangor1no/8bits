"""How the merfolk build: under shells that were left empty, on platforms of stone in their lagoon. Walls as white as the harbour's, for once they bought their lime there; no coral on them, for coral is alive and lives in the water (maps/shore.py, `reef`); domes of scales that overlap as on a fish, spires turned like a whelk; round doors, round windows, pearls for lamps.
Nothing has a corner, for a corner catches weed.

They are put together as the other houses are (maps/houses.py), from solids that have their place in space, at the same measure and from the same 25 degrees. What is round all round is `turned`: a radius for each height.
Colours: pearl, teal, coral and a little gold, never violet, for violet is the Night's."""
import math

import numpy as np
from PIL import Image

from maps import houses as Q
from maps import pieces as P
from maps.harbour import Quay
from maps.houses import FAR, GROUND, H, MID, W, S, _hash
from maps.kit import rgb
from maps.lodges import Skin, _soft, _tones
from maps.slant import Pad

PEARL = ['#7f8cb0', '#b0bbd2', '#d4dae6', '#ecedf0', '#fbfaf6']
TEAL = ['#163c48', '#21606a', '#34888a', '#5ab2a6', '#9cdcc8']
CORAL = ['#742c44', '#aa4658', '#d66e70', '#f09a8a', '#fccab2']
SHELL = ['#7c4c4c', '#b88070', '#dcae94', '#f0d2b4', '#fcefd8']                            # the inside of a shell, and the paler ones from without
AMBER = ['#70402c', '#a8683a', '#d4964e', '#eec078', '#fbe4b0']
SAND = ['#8a7a70', '#bca888', '#d8c8a4', '#ecdfc0', '#fbf4e0']
GOLD = ['#7a4c20', '#b07c30', '#dca84a', '#f2d078', '#fff2b8']
LEAF = ['#1a3c52', '#28607c', '#3e88a4', '#68b0c0', '#a8dcdc']                             # the doors
DARK = '#14303e'


def lit(a):
    """What of a house shines at night: its windows, its balls of glass, and the great pearl."""
    return P.PANES(a) | np.any([(a[..., :3] == np.array(rgb(c))).all(-1) for c in ('#3a4c86', '#5a7cc0', '#8cb0e4', '#dcecfc', '#d8dce0', '#f4f0e2', '#ffffff')], 0)


lit.cool = True


def _reef(w, h):
    """Pale stone in rounded blocks, grown together at their joints; near the ground the sea has greened it."""
    im = Q._blocks(PEARL, None, w, h, 9, 11, 22, 41)
    yy, xx = np.mgrid[0:h, 0:w]
    pit = _hash(xx // 2, yy // 2, 43) > 0.972
    im[pit] = rgb(PEARL[1])
    return im


Q.MORE.update({'reef': _reef})


# ---- what lies on a roof

def scales(d, t, ramp, seed, light):
    """As on a fish: half rounds in rows, each over the two below it."""
    row = np.floor(d / 6)
    q = t + np.mod(row, 2) * 4.5
    col, u, v = np.floor(q / 9), np.mod(q, 9) - 4.5, np.mod(d, 6)
    n = _hash(row, col, seed)
    edge = np.hypot(u / 4.8, v / 6.4)
    k = 2.2 + (n > 0.7) * 0.7 - (n < 0.2) * 0.7 + (v < 2) * 0.7 * (np.abs(u) < 2.6)
    k = np.where(edge > 1.0, 0.3, np.where(edge > 0.80, k - 0.9, k))
    return _tones(ramp, k, light)


SCALE = {'teal': Skin(TEAL, scales), 'coral': Skin(CORAL, scales), 'pearl': Skin(PEARL, scales), 'amber': Skin(AMBER, scales)}


class Reef(Quay):
    """A house of the merfolk."""
    def turned(self, x, yc, prof, z0, z1, skin, kind='w', roof=False, step=0.25):
        """Something turned on a wheel, its middle at (x, yc): `prof(zs)` its radius at each height. `skin(u, z, up, turn)` its colour: u from its left (-1) to its right edge (1), `up` how much it looks at the sky (-1 to 1),
        `turn` the angle round it, 0 at its right, pi at its left, over pi behind."""
        zs = np.arange(z0, z1 + step, step)
        rs = np.asarray(prof(zs), float)
        up = -np.gradient(rs, step)
        up = up / np.sqrt(1 + up * up)
        y_at, z_at, u_at, n_at = np.full((H, W), FAR), np.zeros((H, W)), np.zeros((H, W)), np.zeros((H, W))
        R = rs.max()
        for i in range(max(0, int(MID + x - R) - 1), min(W, int(MID + x + R) + 2)):
            u = i + 0.5 - MID - x
            ok = rs > abs(u)
            if not ok.any():
                continue
            half = np.sqrt(rs[ok] ** 2 - u * u)
            y = np.concatenate([yc + half, yc - half])
            z = np.tile(zs[ok], 2)
            rows = np.floor(GROUND - z - S * y).astype(int)
            o = np.argsort(-y, kind='stable')
            o = o[(rows[o] >= 0) & (rows[o] < H)]
            y_at[rows[o], i], z_at[rows[o], i], u_at[rows[o], i], n_at[rows[o], i] = y[o], z[o], (u / np.tile(rs[ok], 2))[o], np.tile(up[ok], 2)[o]
        on = y_at < FAR / 2
        turn = np.arccos(np.clip(u_at, -1, 1))
        turn = np.where(y_at > yc, 2 * np.pi - turn, turn)
        self._put(on, skin(u_at, z_at, n_at, turn), np.where(on, y_at, FAR), kind, roof)
        self.deep = max(self.deep, yc + R)
        return self

    def dome(self, x, yc, r, z, high, ramp, ribs=0, lip=3, kind='r', power=2.0):
        """A dome of scales, or (`ribs`) ribbed like a shell, its edge a little wider than the wall it lies on."""
        prof = lambda zs: (r + lip) * np.clip(1 - np.clip((zs - z) / high, 0, 1) ** power, 0, 1) ** (1 / power)
        tone = ramp if isinstance(ramp, list) and not isinstance(ramp, Skin) else list(ramp)

        def skin(u, zz, up, turn):
            light = np.where(u < -0.25, 1.08, np.where(u > 0.62, 0.74, np.where(u > 0.30, 0.90, 1.0)))
            f = np.clip((zz - z) / high, 0, 1)
            down = (1 - np.arcsin(f) / (np.pi / 2)) * math.hypot(r, high) * 1.06
            if ribs:
                a = np.mod(turn * ribs / np.pi, 1) - 0.5                                         # a rib: light on its left, dark between two of them
                near = np.clip(prof(zz) / (r + lip) * 2.6 - 0.35, 0, 1)                            # (at the top, where they all meet, they run out)
                k = 2.3 - a * 1.9 * near - (np.abs(a) > 0.40) * 1.3 * (near > 0.55) + (up > 0.75) * 0.5
                k = k - (np.mod(down, 11) < 1.2) * 0.8 * (near > 0.3)                             # how it grew, year by year
                return _tones(tone, k, light)
            n = np.maximum(1, np.round(prof(zz) * 2 * np.pi / 9))
            row = np.floor(down / 6)
            n = np.maximum(3, np.round((r + lip) * np.sin(np.clip((row + 0.5) * 6 / (math.hypot(r, high) * 1.06), 0, 1) * np.pi / 2) * 2 * np.pi / 9))
            return scales(down, turn / (2 * np.pi) * n * 9, tone, self.seed, light)
        self.turned(x, yc, prof, z, z + high, skin, kind, True)
        part = self.now
        rim = yc - np.sqrt(np.clip((r + lip) ** 2 - (self.U - x) ** 2, 0, None))                   # its edge
        v = self.V - S * rim - z
        for lo, hi, c in ((-4, -3, tone[0]), (-3, -1, tone[1]), (-1, 0.6, tone[4])):
            self._put((abs(self.U - x) < r + lip) & (v > lo) & (v <= hi), c, rim - 0.2, None, True)
        if ribs:                                                                                 # a shell's edge goes in waves
            for i in range(ribs):
                t = (i + 0.5) * np.pi / ribs
                cx, cy = x + (r + lip) * math.cos(t), yc - (r + lip) * math.sin(t)
                w = max(1.6, (r + lip) * np.pi / ribs / 2 * math.sin(t))
                q = np.hypot((self.U - cx) / w, (self.V - S * cy - z + 1) / 4.2)
                low = (q < 1) & (self.V - S * cy - z < 0.5)
                self._put(low, tone[2 if i >= ribs / 2 else 3], cy - 0.5, None, True)
                self._put((q >= 1) & (q < 1.30) & (self.V - S * cy - z < 0), tone[0], cy - 0.45, None, True)
        self.now = part
        return self

    def spire(self, x, yc, r, z, high, ramp, turns=5, lip=4, tip='pearl'):
        """A roof turned like a whelk: each whorl bulges over the one below it, and a seam winds round it."""
        def prof(zs):
            t = np.clip((zs - z) / high, 0, 1)
            q = 1 - (1 - t) ** 1.25                                                              # the whorls get lower towards the tip
            return (r + lip) * (1 - t) ** 0.86 * (0.90 + 0.13 * np.abs(np.sin(np.pi * turns * q))) + 1.2

        def skin(u, zz, up, turn):
            t = np.clip((zz - z) / high, 0, 1)
            q = (1 - (1 - t) ** 1.25) * turns + (turn / (2 * np.pi)) * 0.9
            f = np.mod(q, 1)
            light = np.where(u < -0.25, 1.08, np.where(u > 0.60, 0.74, np.where(u > 0.28, 0.90, 1.0)))
            k = 1.5 + 2.1 * f - (f < 0.13) * 1.9 + (np.mod(np.floor(turn * 9 + q * 3), 3) == 0) * (f > 0.35) * (f < 0.75) * -0.8
            return _tones(ramp, k, light)
        self.turned(x, yc, prof, z, z + high, skin, 'r', True)
        part = self.now
        if tip:
            self.pearl(x, yc, z + high + 3, 4)
        self.now = part
        return self

    def pearl(self, x, y, z, r, c=('#8e96b0', '#c8ccd4', '#eeeae0', '#ffffff')):
        """A ball that shines softly."""
        u, v = self.U - x, self.V - S * y - z
        d = np.hypot(u, v)
        self._put(d < r, c[1], y - 1, 's')
        self._put(d < r, np.where((np.hypot(u + r * 0.22, v - r * 0.25) < r * 0.74)[..., None], np.array(rgb(c[2]), float), np.where(((u + -v) > r * 0.75)[..., None], np.array(rgb(c[0]), float), np.array(rgb(c[1]), float))), y - 1.1)
        self._put(np.hypot(u + r * 0.34, v - r * 0.36) < max(0.8, r * 0.26), c[3], y - 1.2)
        return self

    def orb(self, x, y, z, r=6):
        """A ball of glass with the sea's light in it, in a ring of gold (cold blue: at night it is lit)."""
        u, v = self.U - x, self.V - S * y - z
        d = np.hypot(u, v)
        self._put((abs(u) < 2.5) & (v > -r - 3) & (v < -r + 1), GOLD[2], y - 0.9, 's')
        for rr, c in ((r, '#3a4c86'), (r - 1, '#5a7cc0'), (r - 2.2, '#8cb0e4')):
            self._put(np.hypot(u + (r - rr) * 0.3, v - (r - rr) * 0.3) < rr, c, y - 1 - (r - rr) * 0.01)
        self._put(np.hypot(u + r * 0.36, v - r * 0.36) < r * 0.24, '#dcecfc', y - 1.2)
        return self

    def branch(self, x, y, z, high, c=CORAL, seed=0, spread=0.55):
        """Coral that grows out of a wall or a roof, its tips pale."""
        r = np.random.default_rng(seed + 11)
        todo, done = [(x, z, math.pi / 2 + r.uniform(-0.15, 0.15), high * 0.46, 2.6)], []
        while todo:
            a, b, t, n, w = todo.pop()
            e, f = a + math.cos(t) * n, b + math.sin(t) * n
            done.append((a, b, e, f, w))
            if n > high * 0.13 and len(done) < 26:
                for s in (-1, 1):
                    todo.append((e, f, t + s * r.uniform(0.25, spread + 0.25), n * r.uniform(0.62, 0.80), max(1.1, w * 0.76)))
        U, V = self.U, self.V - S * y
        for k, (off, grow) in enumerate(((0, 0.9), (1, 0), (2, -0.8))):
            for i, (a, b, e, f, w) in enumerate(done):
                n = max(0.1, math.hypot(e - a, f - b))
                t = np.clip(((U - a) * (e - a) + (V - b) * (f - b)) / (n * n), 0, 1)
                d = np.hypot(U - a - t * (e - a) + (k == 2) * 0.5, V - b - t * (f - b) - (k == 2) * 0.4)
                self._put(d < w + grow, c[(0, 2, 3)[k]], y - k * 0.05, 's' if k == i == 0 else None)
        for a, b, e, f, w in done:
            if f > z + high * 0.62:
                self._put(np.hypot(U - e, V - f) < 1.3, c[4], y - 0.3)
        return self

    def grown(self, r, n=2):
        """What has settled at its foot: coral, and sponges like little chimneys."""
        q = np.random.default_rng(self.seed * 7 + 5)
        for i in range(n):
            s = (-1, 1)[(i + self.seed) % 2]
            x = s * (r * 0.80 + q.uniform(0, 5))
            y = r - math.sqrt(max(0, r * r - min(r, abs(x)) ** 2)) - 4
            if q.random() < 0.6:
                self.branch(x, y, 0, int(q.integers(15, 23)), (CORAL, AMBER, TEAL)[int(q.integers(0, 3))], self.seed + i)
            else:                                                                            # a brain coral: a low half ball with furrows
                c, rr = (AMBER, TEAL, CORAL)[int(q.integers(0, 3))], float(q.uniform(6, 8.5))
                u, v = self.U - x, self.V - S * y
                d = np.hypot(u / rr, v / (rr * 1.05))
                m = (d < 1) & (v > -1)
                k = 2.3 - u / rr * 0.9 + v / rr * 0.7 - (d > 0.84) * 1.2 - (np.abs(np.sin(u * 0.95 + 1.6 * np.sin(v * 0.75))) < 0.34) * 1.1
                self._put(m, _tones(c, k, np.ones((H, W))), y, 's')
        return self

    def arches(self, xs, up, wide, high, depth=7, ramp=PEARL, inside=DARK, curtain=None):
        """Openings with a round head, a pillar between them: one looks into the cool behind. `curtain`: weed that hangs there."""
        z, y0 = self.V - round(S * self.back) - up, self.back
        for j, x in enumerate(xs):
            u = self.U - x
            r = wide / 2
            shape = lambda g: (abs(u) < r + g) & (z > 0) & ((z < high - r) | (u * u + (z - high + r) ** 2 < (r + g) ** 2)) & (z < high + g)
            ring, hole = shape(3), shape(0)
            self._put(ring, ramp[3], y0 - 0.3)
            self._put(ring & (u > r), ramp[1], y0 - 0.32)
            self._put(ring & (z > high - r) & (u * u + (z - high + r) ** 2 > (r + 1.9) ** 2), ramp[4], y0 - 0.33)
            self._put(hole, inside, y0 - 0.4)
            self._put(hole & (z < 5), '#234a58', y0 - 0.41)                                          # the floor within, and the light that falls in on it
            self._put(hole & (u < -r + 2.5), '#1d3f4e', y0 - 0.42)
            if curtain:
                n = _hash(np.floor(u + 50), j, self.seed)
                fall = high * (0.30 + 0.34 * n * (np.mod(np.floor(u + 50), 3) != 0)) + 2 * np.sin(u * 0.9)
                hang = hole & (z > high - fall) & (np.mod(np.floor(u + 50), 4) != 3)
                self._put(hang, curtain[2], y0 - 0.44)
                self._put(hang & (np.mod(np.floor(u + 50), 4) == 0), curtain[3], y0 - 0.45)
                self._put(hang & (z < high - fall + 2), curtain[1], y0 - 0.46)
        return self

    def round_door(self, x, r=17, c=LEAF, n=1, tower=None):
        """A round door as the beastkin have, but of scales, with a pearl to pull it by, in a ring of shell."""
        p = Pad(r * 2 + 9, r * 2 + 12)
        cx, cy = r + 4, r + 5
        for y in range(p.h):
            for xx in range(p.w):
                d = math.hypot(xx - cx, y - cy)
                low = y > cy and abs(xx - cx) <= r + 4
                out, hole = d <= r + 3.4 or low, d <= r - 0.4 or (y > cy and abs(xx - cx) <= r - 0.6)
                if not out:
                    continue
                if not hole:
                    k = int((math.atan2(cy - y, xx - cx) % math.tau) * 7.5) if y <= cy else 40 + y // 6
                    p.dot(xx, y, SHELL[(4, 3, 4, 2)[k % 4]] if d > r + 1 or y > cy else SHELL[2])
                    continue
                row, side = (y - cy + 60) // 6, 0
                q = (xx - cx + 60 + (row % 2) * 4.5) % 9 - 4.5
                v = (y - cy + 60) % 6
                e = math.hypot(q / 4.8, v / 6.4)
                t = 0 if e > 1 else 1 if e > 0.8 else 3 if v < 2 and abs(q) < 2.6 else 2
                p.dot(xx, y, c[max(0, t - (xx - cx > r * 0.55))])
        for y in range(cy - r + 1, p.h):
            p.dot(cx, y, c[0])
        p.disc(cx + 4, cy + 3, 2.4, 2.4, GOLD[1])
        p.disc(cx + 4, cy + 3, 1.6, 1.6, '#faf6ea')
        p.disc(cx, cy - r - 2, 3, 2.6, GOLD[1])
        p.disc(cx, cy - r - 2, 2, 1.8, GOLD[3])
        im, back, wall = p.cut(), self.back, self.now
        for i in range(n):
            w = im.width / 2 + 1 + 4 * (n - 1 - i)
            self.solid(x - w, x + w, back - 8 * (n - i), back, 3 * i, 3 * i + 3, PEARL[2], PEARL[3], PEARL[4], flat='s')
        self.now = wall
        self.pic(im, int(x) - im.width // 2, 3 * n, f'door at {x}', 1.5)
        self.ways.append(int(x))
        return self

    def rounds(self, xs, up, r=7, tower=None):
        """Round windows in a ring of shell."""
        for x in xs:
            p = Pad(r * 2 + 3, r * 2 + 3)
            c = r + 1
            p.disc(c, c, r + 0.9, r + 0.9, SHELL[1])
            p.disc(c - 0.3, c - 0.4, r + 0.2, r + 0.2, SHELL[4])
            p.disc(c, c, r - 1.4, r - 1.4, Q.PANE[0])
            p.disc(c, c + 0.4, r - 2, r - 2.2, Q.PANE[2])
            for i in range(-r, r + 1):
                if math.hypot(i, -i * 0.8 - 1) < r - 2.6:
                    p.dot(c + i, c - i * 0.8 - 1, Q.PANE[4])
                    p.dot(c + i, c - i * 0.8, Q.PANE[3])
            p.line(c, c - r + 2, c, c + r - 2, SHELL[3])
            im, low = Q.bent(p.im, x - tower[0], tower[1]) if tower else (p.im, 0)
            self.pic(im, int(x) - im.width // 2, up + low, f'round window at {x}, {up}')
        return self


# ---- the houses

def scallop(s=0, c=CORAL, r=34, high=64, ribs=9, rise=40):
    """A round house under half a scallop."""
    h = Reef(s).round_wall(0, r, r, 0, high, 'plaster')
    wall = h.now
    h.dome(0, r, r, high - 7, rise, c, ribs, 9)
    h.pearl(0, r, high - 7 + rise + 3, 5)
    h.now = wall
    h.at(0).rounds([-25, 25], 18, 6, (0, r))
    h.round_door(0, 15)
    return h.done()


def limpet(s=0, c=AMBER, r=30, high=60, rise=44):
    """The least of them: a limpet on a ring of stone."""
    h = Reef(s).round_wall(0, r, r, 0, high, 'plaster')
    wall = h.now
    h.dome(0, r, r, high - 6, rise, c, 11, 8, power=1.35)
    h.now = wall
    h.at(0).round_door(0, 15)
    return h.done()


def whelk(s=0, c=Skin(SHELL, scales), r=28, high=92, rise=86, turns=5):
    """A tower under a whelk: three rooms, and a stair that turns the same way as the shell."""
    h = Reef(s).round_wall(0, r, r, 0, high, 'plaster')
    wall = h.now
    h.spire(0, r, r, high - 7, rise, c, turns, 6)
    h.now = wall
    h.at(0).rounds([-11, 13], high - 34, 6, (0, r))
    h.round_door(0, 15)
    return h.done()


def nautilus(s=0, c=('#7c3a34', '#b4584a', '#d8846a'), R=78, flip=False):
    """Somebody very large moved out long ago. The door is where it looked out."""
    p = Pad(R * 2 + 20, R * 2)
    cx, cy, b, mouth = int(R * 0.80) + 6, int(R * 0.80) + 4, 0.118, math.radians(40)
    wide = lambda a: R * math.exp(-b * a)                                                       # the outer edge of its whorl, `a` back from its mouth, which lies on the ground at its right
    foot = cy + R * 0.60
    for y in range(p.h):
        for x in range(p.w):
            dx, dy = x + 0.5 - cx, y + 0.5 - cy
            d = math.hypot(dx, dy)
            if d < 0.5 or y > foot:
                continue
            a = (math.atan2(-dy, dx) + mouth) % math.tau
            n = 0
            while d <= wide(a + math.tau * (n + 1)) and n < 5:
                n += 1
            q = a + math.tau * n
            if d > wide(q):
                continue
            inner = wide(q + math.tau)
            t = (d - inner) / max(0.5, wide(q) - inner)                                          # 0 where it lies on the whorl within, 1 at its back
            bow = (t - 0.44) * 2                                                                 # which way this spot looks: out from its middle, over the tube
            k = 2.65 - bow * (dy / d * 1.30 + dx / d * 0.70) - (abs(bow) > 0.88) * 0.7 - (t < 0.08) * 1.3
            tone = max(0, min(4, int(k + 0.5)))
            band = (q * 3.1 + math.sin(t * 2.6) * 0.9) % 1.0                                      # red flames that run out over its back
            if q > 0.42 and band < 0.42 * min(1, max(0, t - 0.10) * 1.7):
                p.dot(x, y, c[2 if tone > 2 else 1 if tone > 0 else 0])
            else:
                p.dot(x, y, SHELL[tone])
    for i in range(60):                                                                          # the lip of its mouth, thick and pale
        t = i / 59
        r = R * (0.475 + 0.535 * t)
        x, y = cx + r * math.cos(mouth), cy + r * math.sin(mouth)
        if y < foot:
            p.disc(x, y, 2.4, 2.4, SHELL[4] if t < 0.8 else SHELL[3])
    im = p.ink()
    wide_, at = im.width, cx + int(R * 0.56)                                                      # where its door stands in the picture
    box = p.im.getbbox()
    at = at - box[0] + 1
    if flip:
        im, at = im.transpose(Image.FLIP_LEFT_RIGHT), wide_ - at
    h = Reef(s)
    x0 = -im.width // 2
    h.solid(x0 + 6, x0 + im.width - 6, 6, 40, 0, 5, PEARL[1], PEARL[2], PEARL[3], flat='s')
    h.carve(im, x0, 2, 4, edge=False)
    shell = len(h.kinds)
    m = h.near == 4
    h.kinds.append('w')
    h.part[m] = shell
    h.tiled |= m & (h.V > im.height * 0.60)
    h.now, h.deep = shell, 46
    h.at(4).round_door(x0 + at, 15)
    return h.done()


def clam(s=0, r=46):
    """The pearl merchant's: two halves of a shell, and between them what the whole court reads by at night."""
    h = Reef(s).round_wall(0, r - 4, r, 0, 52, 'plaster')
    low = h.now
    yc = r
    prof = lambda zs: (r + 4) * np.clip((zs - 46) / 16, 0, 1) ** 0.5

    def skin(u, z, up, turn):
        a = np.mod(turn * 9 / np.pi, 1) - 0.5
        return _tones(CORAL, 2.1 - a * 1.9 - (np.abs(a) > 0.40) * 1.2 - (z < 52) * 0.8, np.where(u < -0.2, 1.06, np.where(u > 0.55, 0.78, 0.98)))
    h.turned(0, yc, prof, 46, 64, skin, 'w')
    y = (h.V - 64) / S
    d = np.hypot(h.U, y - yc)
    for rr, c in ((r + 4, SHELL[4]), (r + 1, SHELL[3]), (r - 4, SHELL[2]), (r - 12, '#f6c8b0')):
        h._put(d < rr, c, y - 0.05, 'f' if rr == r + 4 else None)
    U = h.U                                                                                      # the upper half stands open behind it
    zb = h.V - S * (yc + r * 0.55) - 22
    half, top = r + 6, 74
    fan = (np.abs(U) < half) & (zb > 34) & (np.hypot(U / half, (zb - 42) / top) < 1)
    a = np.arctan2(U, np.maximum(1, zb - 20))
    q = np.mod(a * 6.4 + 0.5, 1) - 0.5
    rad = np.hypot(U / half, (zb - 42) / top)
    tone = 2.9 - np.abs(q) * 2.4 - (rad < 0.45) * 0.9 + (rad > 0.80) * 0.5
    h._put(fan, _tones(SHELL, tone, np.where(U > half * 0.5, 0.9, 1.0)), yc + r * 0.55, 'w')
    h._put((np.hypot(U / half, (zb - 42) / top) >= 1) & (np.hypot(U / (half + 4), (zb - 42) / (top + 4)) < 1) & (zb > 38), _tones(CORAL, 2.6 - np.abs(q) * 2.2, np.where(U > 0, 0.9, 1.05)), yc + r * 0.55 + 1, 'r', True)
    h.pearl(0, yc + 4, 82, 19, ('#a4a8c4', '#d8dce0', '#f4f0e2', '#ffffff'))
    u, v = h.U, h.V - S * (yc + 4) - 82
    h._put((np.hypot(u, v) < 19) & (np.hypot(u + 1, v + 9) < 16) & (v < -8), '#b8d0dc', yc + 2.7)
    h.now = low
    h.at(4).round_door(0, 15, n=1)
    return h.done()


def school(s=0, w=170, c=SCALE['teal']):
    """Maris teaches here: a long hall with arches to the water, so that whoever would rather swim can."""
    a, b = -w // 2, w // 2
    h = Reef(s).at(10).wall(a, b, 0, 70, 'plaster', plinth=False)
    wall = h.now
    deep, high = 62.0, 40.0
    mid = 10 + deep / 2

    def z(u, y):
        d = (y - mid) / (deep / 2 + 7)
        return np.where(np.abs(d) <= 1, 64 + high * np.sqrt(np.clip(1 - d * d, 0, 1)), np.nan)
    lo, hi = a - 7, b + 7

    def colour(u, y):
        d = np.clip((mid - y) / (deep / 2 + 7), -1, 1)
        down = np.arccos(np.clip(np.sqrt(np.clip(1 - d * d, 0, 1)), 0, 1)) * 46
        down = np.where(d < 0, -down, down) + 12
        return c.skin(down, u + 300, s, np.where(down < 20, 1.08, np.where(down > 62, 0.84, 1.0)))
    h.surface(z, lo, hi, mid - deep / 2 - 7, mid + deep / 2 + 7, colour)
    yf = mid - deep / 2 - 7
    v = h.V - 64 - S * yf
    for q0, q1, t in ((-4, -3, 0), (-3, -1, 1), (-1, 1, 4)):
        h._put((h.U > lo) & (h.U < hi) & (v > q0) & (v <= q1), TEAL[t], yf - 0.3, None, True)
    for x in (lo + 2, hi - 2):                                                                   # a rib of shell along each end
        m = np.abs(h.U - x) < 2.6
        on = m & (h.part == h.now)
        h.a[on, :3] = rgb(SHELL[3])
        h.a[on & (h.U > x), :3] = rgb(SHELL[1])
    for x in (-56, 0, 56):
        h.pearl(x, mid + 6, 64 + high + 4, 4)
    h.now = wall
    h.at(10).arches([a + 22, a + 52, b - 52, b - 22], 9, 20, 40, curtain=('#1c4a44', '#2c6e58', '#46946a', '#78b886'))
    h.solid(a - 3, b + 3, 0, 10, 0, 5, PEARL[2], PEARL[3], PEARL[4], flat='s')
    h.now = wall
    h.at(10)
    h.round_door(0, 18, n=2)
    return h.done()


def palace(s=3):
    """Queen Nerissa's: the great dome of scales, two towers that were shells, and between them the arches through which one can see right down to the water, or could, when there still was water."""
    h = Reef(s)
    R, yc = 62, 92
    h.at(0)
    for sgn in (-1, 1):                                                                          # the towers
        x = sgn * 128
        h.round_wall(x, 26, 40, 0, 126, 'plaster')
        tower = h.now
        h.spire(x, 40, 26, 120, 92, Skin(SHELL, scales), 5, 7)
        h.now = tower
        h.at(14).rounds([x - 9, x + 11], 92, 6, (x, 26))
        h.rounds([x], 58, 7, (x, 26))
        h.now = tower
    h.round_wall(0, R, yc, 0, 104, 'plaster')                                                       # the drum and its dome
    drum = h.now
    h.dome(0, yc, R, 98, 74, TEAL, 0, 9)
    for k, rr in enumerate((11, 9)):
        h.round_wall(0, rr, yc, 168, 12 if k == 0 else 15, 'plaster', PEARL[4])
    h.pearl(0, yc, 196, 12, ('#a4a8c4', '#d8dce0', '#f4f0e2', '#ffffff'))
    h.now = drum
    h.at(yc - R)
    for x in (-47, 47):
        h.rounds([x], 73, 7, (0, R))
    h.at(16).wall(-101, 101, 0, 62, 'plaster', plinth=False)                                         # the hall before it, with its arches; it ends where the towers begin, so one sees all of them
    hall = h.now
    h.solid(-101, 101, 12, 36, 62, 69, PEARL[3], PEARL[3], PEARL[4])
    top = h.now
    U = h.U
    z = h.V - S * 12 - 62
    h._put((abs(U) < 101) & (z > 2) & (z < 5) & (np.mod(np.floor(U + 400), 10) < 5), TEAL[2], 11.8)
    for x in range(-88, 89, 16):                                                               # shells along its edge
        d = np.hypot((h.U - x) / 7, (h.V - S * 13 - 69) / 8)
        q = np.mod(np.arctan2(h.U - x, np.maximum(0.5, h.V - S * 13 - 67)) * 3.0 + 0.5, 1) - 0.5
        m = (d < 1) & (h.V - S * 13 - 69 > 0)
        h._put(m, _tones(CORAL, 3.0 - np.abs(q) * 3.0 - (d > 0.84) * 1.2, np.ones((H, W))), 12.9, 's' if x == -88 else None, True)
    h.now = hall
    h.at(16).arches([-84, -56, 56, 84], 10, 21, 42, curtain=('#1c4a44', '#2c6e58', '#46946a', '#78b886'))
    # the gate stands out before it, under half a scallop
    h.at(6).wall(-37, 37, 0, 74, 'plaster', plinth=False)
    front = h.now
    d = np.hypot(h.U / 42, (h.V - S * 2 - 70) / 40)
    a = np.arctan2(h.U, np.maximum(0.5, h.V - S * 2 - 64))
    q = np.mod(a * 4.3 + 0.5, 1) - 0.5
    fan = (d < 1) & (h.V - S * 2 - 70 > -3)
    h._put(fan, _tones(CORAL, 2.9 - np.abs(q) * 2.8 - (np.mod(d * 5, 1) < 0.14) * 0.7 - (d > 0.92) * 1.0, np.where(h.U > 20, 0.86, np.where(h.U < -10, 1.06, 1.0))), 2, 'r', True)
    h._put(fan & (h.V - S * 2 - 70 < 1), SHELL[4], 1.9)
    h.pearl(0, 1, 79, 8)
    h.now = front
    for x in (-32, 32):
        h.solid(x - 4, x + 4, 0, 6, 0, 66, PEARL[3], PEARL[4], PEARL[4])
        z = h.V
        m = (h.U > x - 4) & (h.U < x + 4) & (z > 0) & (z < 66)
        h._paint(m & (h.U > x + 1), PEARL[2])
        h._paint(m & (np.mod(np.floor(z + h.U - x), 12) < 2), PEARL[1])
        h.solid(x - 6, x + 6, -2, 6, 62, 68, GOLD[2], GOLD[3], GOLD[4])
    h.now = front
    h.at(6).round_door(0, 21, n=3)
    for sgn in (-1, 1):
        h.orb(sgn * 46, -6, 20, 7)
        h.solid(sgn * 46 - 4, sgn * 46 + 4, -10, -3, 0, 11, PEARL[2], PEARL[4], PEARL[4])
    return h.done()


def sheet():
    """One of each, for looking at."""
    return [scallop(1), scallop(2, TEAL, 31, 62, 8, 36), scallop(3, AMBER, 38, 68, 10, 46), limpet(1), limpet(2, CORAL), limpet(3, TEAL, 27, 58, 40), whelk(1), whelk(2, SCALE['coral'], 26, 84, 74, 4), nautilus(1), nautilus(2, ('#1f4a54', '#34757a', '#5aa09a'), 74, True), clam(1), school(1), palace()]
