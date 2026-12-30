"""What every map is built with (maps/<name>.py holds one map's plan: what stands where, and why).

A map is a whole region, some sixty screens of it, and a place first: landmarks to walk towards, ways that lead there, and things
that stand together because somebody put them there. Roads, water, hills, houses, glades and hunting grounds are laid out by hand in
its plan; what fills a wood or a meadow is strewn by rules of the plan's own.

`Land` keeps the ground as masks one pixel fine (road, water, paving, lawn) and paints it: turf that overhangs its edges, bricks
that wear out towards the edge of a road, kerbs round a lawn, banks along the water. `bake` then writes, under sprites/overworld/:
  <id>/props.png, props-snow.png  all that stands on it, packed; and the same under snow, which lies on what faces the sky and leaves the walls bare
  <id>/<layer>-<column>-<row>.png the ground in pieces, because a region is far too big for one picture:
      ground, snow                the ground, bare and white
      water                       the distance from land (the water shader)
      shade-day, shade-afternoon  the shadows that the sun casts: short at noon, long and to the east in the afternoon
      lit                         window panes and lamp glass alight, where nothing stands in front of them
      wet                         puddles
  <id>.json                       what stands where, what stops one, lamps, hunting grounds, people, ways out
Needs numpy and scipy (scripts/art maps) and the CraftPix packs."""
import colorsys
import functools
import json
import math
import multiprocessing
import os
import queue

import numpy as np
from PIL import Image
from scipy import ndimage

from builders.common import ROOT, out
from lib.tmx import Map

VENDOR = os.path.join(ROOT, 'vendor', 'craftpix')
SPRITES = os.path.join(ROOT, 'sprites')


def rgb(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


@functools.lru_cache(None)
def vendor(*p):
    return grade(Image.open(os.path.join(VENDOR, *p)))


def trim(im):
    return im.crop(im.getbbox())


def grade(im):
    """The packs' colours, tuned to ours: greens away from yellow, everything fuller, the dark tones towards blue-violet."""
    a = np.array(im.convert('RGBA')).astype(np.float32)
    m = a[..., 3] > 0
    if not m.any():
        return im
    h, s = hue_sat(a)
    l = lum(a)[..., None]
    c = a[..., :3]
    c = l + (c - l) * np.where((h > 60) & (h < 170), np.where(s > 0.62, 0.86, 1.40), 1.12)[..., None]
    leaf = ((h > 60) & (h < 150) & (s > 0.2))[..., None]
    c = np.where(leaf, c * (0.82, 1.02, 0.98) + (0, 0, 6), c)
    c = (c - 118) * 1.08 + 118
    c = c + np.clip((70 - l) / 70, 0, 1) * np.array((2, -4, 12))
    a[..., :3] = np.clip(c, 0, 255)
    return Image.fromarray(a.astype(np.uint8), 'RGBA').copy()


def alone(im):
    """A thing cut from a sheet without what its neighbour left in the box: small pieces that the box's edge cuts through."""
    a = np.array(im)
    n, k = ndimage.label(a[..., 3] > 0, np.ones((3, 3)))
    if k < 2:
        return im
    size = np.bincount(n.ravel())
    size[0] = 0
    for i in set(np.concatenate([n[0], n[-1], n[:, 0], n[:, -1]])) - {0}:
        if size[i] < 0.3 * size.max():
            a[n == i] = 0
    return Image.fromarray(a, 'RGBA').copy()


def tiled(pack, layers, plan='Tiled_files/Exterior.tmx'):
    return grade(trim(Map(os.path.join(VENDOR, pack, plan)).render(layers)))


def lum(a):
    return a[..., 0] * 0.3 + a[..., 1] * 0.59 + a[..., 2] * 0.11


def hue_sat(a):
    """Hue in degrees and saturation, of an array of colours."""
    a = a[..., :3].astype(float) / 255
    hi, lo = a.max(-1), a.min(-1)
    d = np.where(hi > lo, hi - lo, 1)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    h = np.where(hi == r, (g - b) / d % 6, np.where(hi == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    return np.where(hi > lo, h, 0), np.where(hi > 0, (hi - lo) / np.where(hi > 0, hi, 1), 0)


def ramped(im, ramp, pick=None):
    """The picture in another ramp, tone for tone by brightness. `pick(hue, sat, lum)` says which of its pixels."""
    a = np.array(im.convert('RGBA'))
    h, s = hue_sat(a)
    l = lum(a)
    m = a[..., 3] > 0
    if pick:
        m &= pick(h, s, l)
    if not m.any():
        return im
    lo, hi = np.percentile(l[m], [2, 98])
    r = np.array([rgb(c) for c in ramp])
    k = np.clip(((l - lo) / max(1, hi - lo) * len(r)).astype(int), 0, len(r) - 1)
    a[m, :3] = r[k[m]]
    return Image.fromarray(a, 'RGBA').copy()


RED = lambda h, s, l: ((h < 14) | (h > 335)) & (s > 0.45)


def noise(shape, scale, seed):
    """Smooth noise, 0 to 1, with bumps about `scale` pixels wide."""
    rng = np.random.default_rng(seed)
    h, w = shape
    g = rng.random((h // scale + 3, w // scale + 3))
    n = ndimage.zoom(g.astype(np.float32), scale, order=3)[scale // 2:scale // 2 + h, scale // 2:scale // 2 + w]
    return np.clip((n - 0.5) * 1.15 + 0.5, 0, 1)


class Land:
    WATER = ['#2a66a8', '#3478ba', '#3f8ac8', '#58a4d6', '#8cc8ea', '#e6f8fc']                 # deep, mid, shallow, shoal, a wave, foam

    def __init__(self, w, h, seed):
        self.w, self.h, self.seed = w, h, seed
        self.rng = np.random.default_rng(seed)
        self.Y, self.X = np.mgrid[0:h, 0:w].astype(np.int32)
        z = lambda: np.zeros((h, w), bool)
        self.road, self.water, self.lawn, self.solid, self.high, self.soil, self.free = z(), z(), z(), z(), z(), z(), z()
        self.grove, self.cobble, self.stairs, self.dim = z(), z(), z(), None
        self.wobble = (noise((h, w), 22, seed + 1) - 0.5) * 2
        self.ripple = (noise((h, w), 7, seed + 2) - 0.5) * 2
        self.free_way = z()                             # where one walks over water: bridges
        self.face = z()                                 # the rock faces of the high ground
        self.doors = []
        self.stamps, self.props, self.blocks, self.lamps, self.glass = [], [], [], [], []

    # ---- the plan
    def _far(self, points, most):
        """The distance of each pixel from a line, and how far along it (0 to 1) its nearest point lies. Nothing is reckoned further off than `most`."""
        best, along = np.full((self.h, self.w), 1e9, np.float32), np.zeros((self.h, self.w), np.float32)
        pts = self._curve(points)
        n = len(pts) - 1
        for i in range(n):
            (ax, ay), (bx, by) = pts[i], pts[i + 1]
            x0, x1 = int(max(0, min(ax, bx) - most)), int(min(self.w, max(ax, bx) + most + 1))
            y0, y1 = int(max(0, min(ay, by) - most)), int(min(self.h, max(ay, by) + most + 1))
            if x0 >= x1 or y0 >= y1:
                continue
            here = np.s_[y0:y1, x0:x1]
            X, Y = self.X[here], self.Y[here]
            dx, dy = bx - ax, by - ay
            k = np.clip(((X - ax) * dx + (Y - ay) * dy) / max(1e-6, dx * dx + dy * dy), 0, 1)
            d = np.hypot(X - ax - k * dx, Y - ay - k * dy)
            near = d < best[here]
            best[here][near], along[here][near] = d[near], (i + k[near]) / n
        return best, along

    @staticmethod
    def _curve(p, steps=8):
        """Through every point, rounded (Catmull-Rom)."""
        if len(p) < 3:
            return p
        q = [p[0]] + list(p) + [p[-1]]
        got = []
        for i in range(1, len(q) - 2):
            for s in range(steps):
                t = s / steps
                got.append(tuple(0.5 * (2 * q[i][k] + (q[i + 1][k] - q[i - 1][k]) * t + (2 * q[i - 1][k] - 5 * q[i][k] + 4 * q[i + 1][k] - q[i + 2][k]) * t * t
                                       + (3 * q[i][k] - q[i - 1][k] - 3 * q[i + 1][k] + q[i + 2][k]) * t ** 3) for k in (0, 1)))
        return got + [p[-1]]

    def way(self, points, wide, rough=3.0):
        """A road through these points, so wide."""
        d, _ = self._far(points, wide)
        edge = wide / 2 + self.wobble * rough + self.ripple * 1.2
        self.road |= d < edge

    def stream(self, points, wide):
        """`wide`: at its beginning and its end."""
        d, a = self._far(points, max(wide))
        self.water |= d < (wide[0] + (wide[1] - wide[0]) * a) / 2 + self.wobble * 5 + self.ripple * 1.5

    def pool(self, x, y, rx, ry):
        self.water |= np.hypot((self.X - x) / rx, (self.Y - y) / ry) < 1 + self.wobble * 0.10

    def hill(self, points, face=64, under=None):
        """High ground: inside this outline of straight edges. Its southern edges are a wall of rock, so high. `under`: points of a lower terrace may lie inside
        a higher one; its wall stays."""
        from PIL import ImageDraw
        im = Image.new('1', (self.w, self.h))
        ImageDraw.Draw(im).polygon([tuple(map(int, p)) for p in points], fill=1)
        m = np.array(im)
        dy, dx = (self.wobble * 5 + self.ripple * 1.5).astype(int), (np.roll(self.wobble, 40, 1) * 5).astype(int)
        m = m[np.clip(self.Y + dy, 0, self.h - 1), np.clip(self.X + dx, 0, self.w - 1)]
        wall = np.zeros_like(m)
        for i in range(1, face + 1):
            wall[i:] |= m[:-i]
        self.face |= wall & ~m & ~self.high
        self.high |= m & ~self.face

    def stair(self, x, y0, y1, wide=44):
        """Wooden stairs up a wall of rock, between these heights."""
        x0, x1 = int(x - wide / 2), int(x + wide / 2)
        self.stairs[y0:y1, x0:x1] = self.face[y0:y1, x0:x1].any(1)[:, None]
        self.free[y0 - 40:y1 + 60, x0 - 30:x1 + 30] = True

    def spread(self, x, y, rx, ry, of='road'):
        """A patch of earth (or of another ground) with an uneven outline."""
        x0, x1, y0, y1 = max(0, int(x - rx * 1.5)), int(x + rx * 1.5), max(0, int(y - ry * 1.5)), int(y + ry * 1.5)
        here = np.s_[y0:y1, x0:x1]
        a = np.arctan2((self.Y[here] - y) / ry, (self.X[here] - x) / rx)
        k = 1 + 0.10 * np.sin(a * 3 + x * 0.7) + 0.08 * np.sin(a * 5 + y * 0.3) + self.wobble[here] * 0.13
        getattr(self, of)[here] |= np.hypot((self.X[here] - x) / rx, (self.Y[here] - y) / ry) < k

    def shore(self, least=12, most=30):
        """Earth all round the water."""
        d = ndimage.distance_transform_edt(~self.water).astype(np.float32)
        self.road |= (d < least + (most - least) * np.clip(self.wobble * 0.7 + 0.5, 0, 1)) & ~self.water & ~self.high

    def field(self, x, y, w, h):
        """Ploughed earth."""
        self.soil[y:y + h, x:x + w] = True
        self.free[max(0, y - 24):y + h + 84, max(0, x - 34):x + w + 34] = True
        self.road[y:y + h, x:x + w] = True

    def clear(self, x, y, rx, ry):
        """No tree grows here: a glade."""
        x0, x1, y0, y1 = max(0, int(x - rx * 1.4)), int(x + rx * 1.4), max(0, int(y - ry * 1.4)), int(y + ry * 1.4)
        here = np.s_[y0:y1, x0:x1]
        self.free[here] |= np.hypot((self.X[here] - x) / rx, (self.Y[here] - y) / ry) < 1 + self.wobble[here] * 0.25

    def room(self):
        """How far each pixel is from anything that a tree may not stand on."""
        return ndimage.distance_transform_edt(~(self.road | self.water | self.lawn | self.solid | self.face | self.free | self.cobble | self.stairs)).astype(np.float32)

    def wood(self, inside, kinds, gap, room, off=14, taken=None, seed=0, block=True, lit=None):
        """Trees wherever `inside(x, y)` gives a chance above 0, no two nearer than `gap` px. `kinds`: [(picture, weight)]. `off`: so far from any road."""
        rng = np.random.default_rng(self.seed + 100 + seed)
        taken = {} if taken is None else taken
        cell, n = 32, 0
        weights = np.array([k[1] for k in kinds], float)
        weights /= weights.sum()
        spots = [(x + rng.uniform(-0.42, 0.42) * gap, y + rng.uniform(-0.42, 0.42) * gap) for y in np.arange(gap / 2, self.h + 40, gap * 0.72) for x in np.arange(gap / 2, self.w, gap)]
        for x, y in spots:
            if not 0 <= x < self.w or rng.random() >= inside(x, y):
                continue
            yy = min(self.h - 1, int(y))
            if room[yy, int(x)] < off:
                continue
            cx, cy = int(x) // cell, int(y) // cell
            if any(math.hypot(x - a, (y - b) * 1.35) < gap * 0.8 for i in (-2, -1, 0, 1, 2) for j in (-2, -1, 0, 1, 2) for a, b in taken.get((cx + i, cy + j), ())):
                continue
            taken.setdefault((cx, cy), []).append((x, y))
            im = kinds[int(rng.choice(len(kinds), p=weights))][0]
            wide = max(8, int(im.width * 0.22))
            self.put(im, x, y, (wide, 7) if block else None, lit=lit)
            self.props[-1]['tree'] = block
            n += 1
        return n

    def bed(self, x, y, w, h):
        """A lawn with a kerb round it, in the paving."""
        self.lawn[y:y + h, x:x + w] = True

    def stamp(self, im, x, y):
        """Something flat, painted on the ground at its top left corner."""
        self.stamps.append((im, int(x), int(y)))

    def put(self, im, x, base, block=None, shadow=True, lit=None, sun=True, high=None):
        """Something that stands: its middle at x, its foot on the line `base`. `block`: how wide and how deep its foot is, or None. `lit`: which of
        its pixels are glass. `high`: it hangs, or stands on something, so far over the ground."""
        im = trim(im)
        px, py = int(round(x - im.width / 2)), int(round(base - im.height - (high or 0)))
        self.props.append({'im': im, 'pos': [px, py], 'base': int(base), 'shadow': shadow, 'lit': lit, 'sun': sun})
        if block:
            bw, bh = block
            self.blocks.append([int(round(x - bw / 2)), int(base - bh), int(bw), int(bh)])
        return self.props[-1]

    def door(self, im, x, base, when, block=None):
        """Something that is there at some times of the day only (the gate's leaves at night)."""
        self.put(im, x, base, None, shadow=False, sun=False)
        self.props[-1]['when'] = when
        self.doors.append((self.props[-1], block))

    def lamp(self, x, y, r, colour='#ffd884'):
        self.lamps.append([int(x), int(y), int(r), colour])

    # ---- the ground
    def pave(self, x0, y0, x1, y1):
        self.cobble[y0:y1, x0:x1] = True

    def island(self, x, y, rx, ry):
        self.water &= ~(np.hypot((self.X - x) / rx, (self.Y - y) / ry) < 1 + self.wobble * 0.14)

    def light(self, near=52, more=()):
        """Which grass lies open and which under the trees: open along the roads and in the places [(x, y, rx, ry)], dark in between, and in some islands."""
        d = ndimage.distance_transform_edt(~(self.road | self.cobble | self.water | self.soil)).astype(np.float32)
        m = d < near + self.wobble * 30
        for x, y, rx, ry in more:
            here = np.s_[max(0, int(y - ry * 1.5)):int(y + ry * 1.5), max(0, int(x - rx * 1.5)):int(x + rx * 1.5)]
            m[here] |= np.hypot((self.X[here] - x) / rx, (self.Y[here] - y) / ry) < 1 + self.wobble[here] * 0.22
        big = noise((self.h, self.w), 34, self.seed + 60)
        self.grove = (~m | ((big > 0.70) & (d > 14))) & ~self.water

    def paint(self, snow=False):
        from maps import ground
        im = ground.paint(self, ground.WINTER if snow else ground.SUMMER)
        for s, x, y in self.stamps:
            im.alpha_composite(self.snow_prop(s, x) if snow and s.height > 20 else s, (max(0, x), max(0, y)), (max(0, -x), max(0, -y)))
        return im

    # ---- under snow
    SNOW = ['#8fa3cc', '#b4c5e4', '#d3dff2', '#e9f0fa', '#fbfdff']

    def snow_prop(self, im, seed, house=False):
        """Snow on whatever faces the sky: the top of every edge, the lit side of leaves and roofs. Walls stay as they are."""
        a = np.array(im.convert('RGBA'))
        S = np.array([rgb(c) for c in self.SNOW])
        solid = a[..., 3] > 0
        h, w = solid.shape
        hue, sat = hue_sat(a)
        l = lum(a)
        leaf = solid & (hue > 58) & (hue < 178) & (sat > 0.18)
        roof = solid & RED(hue, sat, l)
        blue = solid & (hue > 185) & (hue < 250) & (sat > 0.42) & (l < 130) & (l > 24)
        if house:                                                             # its shaded side is nearly plum
            roof = solid & ((hue < 13) | (hue > 300)) & (sat > 0.36)
        else:                                                                 # a tree in blossom is a tree
            leaf |= solid & ((hue > 318) | (hue < 14)) & (sat > 0.16) if (solid & (hue > 318) & (sat > 0.16)).mean() > 0.2 else False
            roof[:] = False
            blue[:] = False
        for m in (leaf, roof, blue):                                          # only if it is a real part of the thing: no flower turns white
            if m.sum() < 0.16 * solid.sum():
                m[:] = False
        n = noise((h + 8, w + 8), 6, seed)[:h, :w]
        b = a.copy()
        tops = solid & ~np.vstack([np.zeros((1, w), bool), solid[:-1]])          # the uppermost pixel of each column's pieces
        wide = ndimage.uniform_filter1d(tops.any(0).astype(float), 3)
        for m, share in ((leaf, 0.62), (roof | blue, 0.94)):
            if not m.any():
                continue
            ys = np.nonzero(m.any(1))[0]
            top, low = ys[0], ys[-1]
            v = (np.arange(h) - top)[:, None] / max(1, low - top)
            lo, hi = np.percentile(l[m], [5, 97])
            k = np.clip((l - lo) / max(1, hi - lo), 0, 1)
            lit = m & (k > 0.18 + v * share * (0.9 if share < 0.7 else 0.15) + (n - 0.5) * 0.35)
            if share > 0.7:                                                   # the roof's last row of tiles shows its colour
                under = ndimage.binary_dilation(~m & solid, iterations=1) | ~np.vstack([m[4:], np.zeros((4, w), bool)])
                lit = m & ~(under & (n > 0.25))
                k = k * 0.8 + 0.2
            q = np.clip((k * 2.6 + 1.9 + (n - 0.5)).astype(int), 1, 4)
            b[lit, :3] = S[q[lit]]
            b[lit & ~np.vstack([lit[1:], np.zeros((1, w), bool)]), :3] = S[1]
        cap = np.zeros((h, w), bool)
        for x in range(w):
            for y in np.nonzero(tops[:, x])[0]:
                if y > h * 0.86:
                    continue
                run = solid[y:y + 6, x].sum()
                d = min(run - 1, 1 + int(n[y, x] * 3.4))
                if run >= 4 and d > 0:
                    cap[y + (0 if y == 0 else 0):y + d, x] = True
        cap = cap & ndimage.binary_opening(np.pad(cap, 1), np.ones((1, 3)))[1:-1, 1:-1]
        b[cap, :3] = S[4]
        b[cap & ~np.vstack([cap[1:], np.zeros((1, w), bool)]), :3] = S[2]
        return Image.fromarray(b, 'RGBA')

    # ---- the sun, the lamps, the rain
    def shade(self, kx, ky, short=1.0):
        """Everything's shadow on the ground, as one: the thing itself, laid down from its foot. `kx`, `ky`: how far a pixel's height carries it."""
        m = np.zeros((self.h, self.w), bool)
        laid = {}
        for p in self.props:
            if not p['sun']:
                continue
            key = id(p['im'])
            if key not in laid:
                ys, xs = np.nonzero(np.array(p['im'])[..., 3] > 120)
                up = (p['im'].height - ys) * short
                laid[key] = np.unique(np.concatenate([np.stack([xs + (up + o) * kx, (up + o) * ky], 1).astype(int) for o in (0, 0.5)]), axis=0)
            x, y = laid[key][:, 0] + p['pos'][0], laid[key][:, 1] + p['base'] - 2
            ok = (x >= 0) & (x < self.w) & (y >= 0) & (y < self.h)
            m[y[ok], x[ok]] = True
        if self.face.any():                                                      # the hills cast one, too
            f = self.face & ~self.road
            for i in range(1, int(26 * short)):
                m[int(i * ky):, int(i * kx):] |= np.roll(f, 0, 0)[:self.h - int(i * ky), :self.w - int(i * kx)]
            m &= ~f
        m = ndimage.binary_closing(m, iterations=1) & ~self.solid
        return one_bit(m)

    def lit(self):
        """The panes that are alight at night, in lamplight, and only where nothing stands before them."""
        o = Image.new('RGBA', (self.w, self.h))
        ramp = [rgb(c) for c in ('#c8702c', '#f0a040', '#ffc860', '#ffe9a4')]
        for p in sorted((p for p in self.props if 'when' not in p), key=lambda p: p['base']):
            im = np.array(p['im'])
            solid = im[..., 3] > 0
            gone = Image.fromarray((solid * 255).astype(np.uint8))
            o.paste((0, 0, 0, 0), (p['pos'][0], p['pos'][1]), gone)
            if p['lit'] is None:
                continue
            m = p['lit'](im) & solid
            if not m.any():
                continue
            l = lum(im)
            lo, hi = np.percentile(l[m], [5, 95])
            k = np.clip(((l - lo) / max(1, hi - lo) * 4).astype(int), 0, 3)
            g = np.zeros_like(im)
            g[m, :3] = np.array(ramp)[k[m]]
            g[m, 3] = 255
            o.paste(Image.fromarray(g, 'RGBA'), tuple(p['pos']), Image.fromarray(g[..., 3]))
        return o

    def wet(self):
        """Puddles, where the road lies low: how far each pixel is from the puddle's edge (R, 16 a pixel)."""
        low = noise((self.h, self.w), 26, self.seed + 12) + self.ripple * 0.05 + noise((self.h, self.w), 11, self.seed + 13) * 0.22
        ok = ndimage.binary_erosion(self.road & ~self.water & ~self.lawn & ~self.solid, iterations=4)
        m = ndimage.binary_opening(ok & (low > np.percentile(low[ok], 86)), iterations=2)
        squash = ndimage.distance_transform_edt(m)
        r = np.clip(squash * 16, 0, 255).astype(np.uint8)
        return Image.fromarray(np.dstack([r, r, r, m.astype(np.uint8) * 255]), 'RGBA')

    def water_map(self):
        """R: how far each pixel is from the land (8 a pixel); G: 255 where the water falls down a rock face."""
        d = ndimage.distance_transform_edt(self.water)
        r = np.clip(d * 8, 0, 255).astype(np.uint8)
        fall = self.water & self.face
        return Image.fromarray(np.dstack([r, fall.astype(np.uint8) * 255, np.zeros_like(r), self.water.astype(np.uint8) * 255]), 'RGBA')

    def ground_blocks(self, cell=8):
        """Rectangles over the water and the rock faces, that nobody walks into: their cells, run together, first along and then down."""
        stop = (self.water | (self.face & ~self.road)) & ~self.free_way
        h, w = self.h // cell, self.w // cell
        c = stop[:h * cell, :w * cell].reshape(h, cell, w, cell).mean((1, 3)) > 0.5
        rows, last = [], {}
        for y in range(h):
            now, x = {}, 0
            line = c[y]
            while x < w:
                if line[x]:
                    x0 = x
                    while x < w and line[x]:
                        x += 1
                    if (x0, x) in last:
                        r = last[(x0, x)]
                        r[3] += cell
                    else:
                        r = [x0 * cell, y * cell, (x - x0) * cell, cell]
                        rows.append(r)
                    now[(x0, x)] = r
                x += 1
            last = now
        return rows


def pack(ims, wide=1024):
    """Shelves, the tallest first: the sheet and where each picture is on it."""
    order = sorted(range(len(ims)), key=lambda i: -ims[i].height)
    at, x, y, row = {}, 0, 0, 0
    for i in order:
        im = ims[i]
        if x + im.width > wide:
            x, y, row = 0, y + row + 1, 0
        at[i] = [x, y, im.width, im.height]
        x += im.width + 1
        row = max(row, im.height)
    sheet = Image.new('RGBA', (wide, y + row))
    for i, r in at.items():
        sheet.paste(ims[i], (r[0], r[1]))
    return sheet, at


PIECE = 1024, 960                                        # px: the ground is cut into pieces of this size; the game holds only the ones in view


def one_bit(m):
    """A mask as a picture: white and nothing."""
    im = Image.fromarray(m.astype(np.uint8), 'P')
    im.putpalette([0, 0, 0, 255, 255, 255])
    im.info['transparency'] = 0
    return im


def few(im):
    """The ground in at most 256 colours: a third of the size, and no visible change (it hasn't many more)."""
    return im.convert('RGB').quantize(256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)


def cut(im, mid, layer):
    """Into pieces: overworld/<id>/<layer>-<column>-<row>.png. Returns which of them hold anything."""
    os.makedirs(os.path.join(SPRITES, 'overworld', mid), exist_ok=True)
    got = []
    for j in range(math.ceil(im.height / PIECE[1])):
        for i in range(math.ceil(im.width / PIECE[0])):
            box = (i * PIECE[0], j * PIECE[1], min(im.width, (i + 1) * PIECE[0]), min(im.height, (j + 1) * PIECE[1]))
            p, path = im.crop(box), os.path.join(SPRITES, 'overworld', mid, f'{layer}-{i}-{j}.png')
            some = p.convert('RGBA').getchannel('A').getbbox() if im.mode != 'RGB' else True
            if not some:
                if os.path.exists(path):
                    os.remove(path)
                continue
            if 'transparency' in im.info:
                p.save(path, transparency=0, optimize=True)
            else:
                p.save(path, optimize=True)
            got.append(f'{i}-{j}')
    return got


# The light of each time of the day and what each weather does to it: the picture is multiplied by `mul`, then `add` is added.
# `grey`: how much of the colour goes out of it. The page and the game both read these numbers from the map's json.
TIMES = {'day': {'mul': [1, 1, 1], 'add': [0, 0, 0]}, 'afternoon': {'mul': [1, 0.85, 0.65], 'add': [10, 0, 18]}, 'night': {'mul': [0.30, 0.38, 0.62], 'add': [12, 8, 26]}}
WEATHERS = {'clear': {'mul': [1, 1, 1], 'add': [0, 0, 0], 'grey': 0}, 'rain': {'mul': [0.74, 0.80, 0.92], 'add': [4, 6, 14], 'grey': 0.28}, 'snow': {'mul': [0.94, 0.97, 1], 'add': [0, 0, 0], 'grey': 0},
            'fog': {'mul': [0.88, 0.90, 0.96], 'add': [10, 10, 18], 'grey': 0.30}, 'storm': {'mul': [0.60, 0.66, 0.82], 'add': [4, 5, 14], 'grey': 0.34}}


def sky_tiles(size=512):
    """What drifts over every map: the shadows of clouds and the banks of fog, both without a seam (one is laid beside the other)."""
    os.makedirs(out('sprites', 'overworld', 'sky'), exist_ok=True)

    def soft(seed, *waves):
        n = np.random.default_rng(seed).normal(size=(size, size))
        total = 0
        for (sy, sx), much in waves:
            g = ndimage.gaussian_filter(n, (sy, sx), mode='wrap')
            total = total + g / g.std() * much
        return total
    c = soft(3, ((34, 46), 1), ((10, 14), 0.24))
    one_bit(c > np.percentile(c, 74)).save(out('sprites', 'overworld', 'sky', 'clouds.png'), transparency=0, optimize=True)
    f = soft(8, ((20, 70), 1), ((6, 20), 0.30))
    steps = np.zeros((size, size), np.uint8)
    for least in (45, 65, 82):
        steps += (f > np.percentile(f, least)).astype(np.uint8)
    Image.fromarray(np.dstack([np.full((size, size, 3), 255, np.uint8), np.array([0, 46, 86, 122], np.uint8)[steps]]), 'RGBA').save(out('sprites', 'overworld', 'sky', 'fog.png'), optimize=True)


# what falls out of a shadow: a coin that turns, a heap of coins, a mote of light, and a pouch (its cloth in five colours, by rarity)
DROPS = [
    ['..oooo..', '.oyyyyo.', 'oylwyyao', 'oywyyyao', 'oyyyyaao', 'oyyyaaao', '.oaaaao.', '..oooo..'],
    ['...ooo..', '..oyyyo.', '..olwyao', '..owyyao', '..oyyyao', '..oyyaao', '..oaaao.', '...ooo..'],
    ['...oo...', '..oyyo..', '..owyo..', '..owyo..', '..oyao..', '..oyao..', '..oaao..', '...oo...'],
    ['..ooo...', '.oyyyo..', 'oyywlo..', 'oyyywo..', 'oayyyo..', 'oaayyo..', '.oaaao..', '..ooo...'],
    ['....oooo....', '...oywyao...', '...oyyaao...', '.ooooooooo..', 'oywyaoywyao.', 'oyyaaoyyaao.', '.oooooooooo.', '............'],
    ['...w....', '..wyw...', '.wyyyw..', '..wyw...', '...w....'],
    ['....w...', '...w....', '..wyw...', '...w....', '..w.....'],
    ['...o...o....', '..oDo.oDo...', '...oDoDo....', '..oorrroo...', '..oMMLMMo...', '.oMMLLMMMo..', 'oMMLLMMMMDo.', 'oMMMMMMMDDo.', 'oDMMMMMDDDo.', '.oDDDDDDDo..', '..ooooooo...'],
]
CLOTH = {'common': ('#5e6878', '#8b96a6', '#c2ccd8'), 'uncommon': ('#3a7d3a', '#6cbf4a', '#b4e67c'), 'rare': ('#2f6fc4', '#64b3f0', '#b8e2ff'), 'epic': ('#6d3aa8', '#a974e0', '#dcb8ff'), 'legendary': ('#b8742c', '#f2b84b', '#ffe9a4')}


def drops_sheet():
    """overworld/drops.png: cells of 12 px in a row: 0 to 3 the coin, 4 the heap, 5 and 6 the mote, 7 to 11 the pouches."""
    base = {'o': '#4a2a30', 'y': '#f2b84b', 'l': '#ffe9a4', 'w': '#fffbe0', 'a': '#c07a2c', 'r': '#f2d16b'}
    im = Image.new('RGBA', (12 * 12, 12))
    rows = [(g, base) for g in DROPS[:7]] + [(DROPS[7], {**base, 'D': c[0], 'M': c[1], 'L': c[2]}) for c in CLOTH.values()]
    for i, (grid, cols) in enumerate(rows):
        x0, y0 = i * 12 + (12 - len(grid[0])) // 2, 12 - len(grid)
        for y, line in enumerate(grid):
            for x, ch in enumerate(line):
                if ch != '.':
                    im.putpixel((x0 + x, y0 + y), rgb(cols[ch]) + (255,))
    im.save(out('sprites', 'overworld', 'drops.png'))


def small(land, ground, mid):
    """The whole map as one small picture, a pixel for every sixteen: what the page and the game show to find one's way."""
    g = ground.copy()
    for q in sorted((q for q in land.props if 'when' not in q), key=lambda q: q['base']):
        x, y = q['pos']
        if x < g.width and y < g.height:
            g.alpha_composite(q['im'], (max(0, x), max(0, y)), (max(0, -x), max(0, -y)))
    a = np.array(g.convert('RGB'))
    deep = ndimage.binary_erosion(land.water & ~land.face, iterations=5)
    a[land.water & ~land.face], a[deep] = rgb(land.WATER[3]), rgb(land.WATER[1])
    a = Image.fromarray(a)
    a.resize((land.w // 16, land.h // 16), Image.BOX).save(out('sprites', 'overworld', mid, 'small.png'), optimize=True)
    a.resize((land.w // 10, land.h // 10), Image.BOX).quantize(200, dither=Image.Dither.NONE).save(out('sprites', 'overworld', mid, 'map.png'), optimize=True)      # the game's map screen


def settle(land, blocks, extra):
    """Everything that lives there stands where one can stand: what was planned in the water, a trunk or a wall goes to the nearest free spot.
    A hunting ground gets its `spots`, one for each of its shadows, spread like the seeds of a sunflower."""
    free = ~(land.water | land.face | land.solid)
    for x, y, w, h in blocks:
        free[max(0, y):y + h, max(0, x):x + w] = False
    free[:, :20] = free[:, -20:] = free[:30] = free[-20:] = False
    free = ndimage.binary_erosion(free, iterations=9)
    near = ndimage.distance_transform_edt(~free, return_distances=False, return_indices=True)
    moved = []

    def at(p, what=None):
        x, y = min(land.w - 1, max(0, int(p[0]))), min(land.h - 1, max(0, int(p[1])))
        q = [int(near[1][y, x]), int(near[0][y, x])]
        if what and math.dist(q, (x, y)) > 1:
            moved.append(f'{what} {math.dist(q, (x, y)):.0f} px')
        return q
    for g in extra['grounds']:
        g['spots'] = []
        for i in range(g['many']):
            r, a = g['r'] * 0.78 * math.sqrt((i + 0.6) / g['many']), i * 2.39996 + g['at'][0]
            g['spots'].append(at((g['at'][0] + math.cos(a) * r, g['at'][1] + math.sin(a) * r * 0.66)))
    for c in extra['chests']:
        c['pos'] = at(c['pos'], 'a chest')
    for c in extra['people']:
        c['pos'] = at(c['pos'], c['sheet'].split('/')[-1][:-4])
    for c in extra['lairs']:
        c['at'] = at(c['at'], c['boss'])
    extra['posts'] = [at(p, 'a post') for p in extra['posts']]
    extra['spawns'] = {k: at(p, k) for k, p in extra['spawns'].items()}
    return moved


def bake(mid, name, land, sky, extra):
    """All of a map's files. `sky`: what the weather is like at each time of the day; `extra`: people, spawns, exits, what else its json holds."""
    import time
    t0 = time.time()
    say = lambda what: print(f'  {time.time() - t0:5.1f} s  {what}', flush=True)
    from maps import ground as painter
    painter.edges(land)
    say('the edges')
    # the layers don't depend on each other: each is drawn and cut by a process of its own, which has all of the land as it is now
    def in_summer():
        g = land.paint()
        small(land, g, mid)
        return few(g)

    jobs = {'ground': in_summer, 'snow': lambda: few(land.paint(True)), 'shade-day': lambda: land.shade(0.30, 0.10, 0.75), 'shade-afternoon': lambda: land.shade(0.95, 0.14, 1.0),
            'lit': land.lit, 'wet': land.wet, 'water': land.water_map}
    mp = multiprocessing.get_context('fork')
    done = mp.Queue()

    def work(names):
        for n in names:
            done.put((n, cut(jobs[n](), mid, n)))

    hands = [mp.Process(target=work, args=(names,)) for names in (['snow'], ['ground'], ['shade-day', 'water'], ['shade-afternoon'], ['lit', 'wet'])]
    for p in hands:
        p.start()
    kinds, ims, first = {}, [], {}                        # the same picture is packed once
    for q in land.props:
        if id(q['im']) not in kinds:
            key = q['im'].tobytes(), q['im'].size
            if key not in first:
                first[key] = len(ims)
                ims.append(q['im'])
            kinds[id(q['im'])] = first[key]
        q['i'] = kinds[id(q['im'])]
    sheet, at = pack(ims)
    sheet.save(out('sprites', 'overworld', mid, 'props.png'))
    white = Image.new('RGBA', sheet.size)
    roofs = {q['i'] for q in land.props if q.get('roof')}
    for i, q in at.items():
        white.paste(land.snow_prop(ims[i], i + 1, i in roofs), (q[0], q[1]))
    white.save(out('sprites', 'overworld', mid, 'props-snow.png'))
    say('the things')
    got = {}
    while len(got) < len(jobs):
        try:
            n, pieces = done.get(timeout=5)
            got[n] = pieces
        except queue.Empty:
            if any(p.exitcode for p in hands):
                raise SystemExit('a layer failed: see above')
    layers = {n: got[n] for n in jobs}
    for p in hands:
        p.join()
    say('snow, shadows, lamps and water')
    blocks = land.blocks + land.ground_blocks()
    moved = settle(land, blocks, extra)
    d = {'id': mid, 'name': name, 'size': [land.w, land.h], 'piece': list(PIECE), 'layers': layers, 'props_sheet': f'overworld/{mid}/props.png',
         'props_snow': f'overworld/{mid}/props-snow.png', 'water_colours': land.WATER,
         'kinds': [at[i] for i in range(len(ims))],         # each picture's place on the sheet
         'things': [[q['i'], q['pos'][0], q['pos'][1], q['base']] for q in sorted(land.props, key=lambda q: q['base']) if 'when' not in q],
         'doors': [{'thing': [q['i'], q['pos'][0], q['pos'][1], q['base']], 'when': q['when'], 'block': b} for q, b in land.doors],
         'blocks': blocks, 'lamps': land.lamps, 'small': f'overworld/{mid}/small.png',
         'sky': {**sky, 'times': TIMES, 'weathers': WEATHERS},
         'source': 'CraftPix packs, laid out for this map; licence: use in the game, no raw files'}
    d.update(extra)
    with open(out('sprites', 'overworld', f'{mid}.json'), 'w') as f:
        f.write('{\n' + ',\n'.join(f'{json.dumps(k)}: {json.dumps(v, separators=(",", ":"))}' for k, v in d.items()) + '\n}\n')
    say(f'{len(land.props)} things of {len(ims)} kinds on a sheet of {sheet.size}, {len(d["blocks"])} blocks')
    say('moved to where one can stand: ' + (', '.join(moved) or 'nothing'))
