"""Tall grass. A clump is a handful of blades, drawn once for each way that it can lean: in the wind it steps from drawing to drawing, and no pixel is ever bent.

The sheet (sprites/overworld/grass.png) has a column for each pose: LEANS says how many px the tips go to the left or the right; then come half trodden down, lying flat,
and cut. It has a row for each cut of each height of each kind, and its lower half is the same under snow. Where the grass stands is a grid of CELL px over the map, three numbers
for each place (`lay`): what stands there; how far it is to the nearest camp by the way that one walks, for the gusts run there; and which way it bends in them.
The game (scripts/levels/meadow.gd, shaders/tallgrass.gdshader) and the page (page/js/grass.js) set the clumps from it."""
import base64
import heapq
import math
import zlib

import numpy as np
from PIL import Image
from scipy import ndimage

from maps.ground import rgb

W, H, CELL = 24, 28, (12, 8)                                                        # a picture; how far the clumps stand apart
LEANS = [-5, -4, -3, -2, -1, 0, 1, 2, 3, 4, 5]
REST, HALF, FLAT, CUT = LEANS.index(0), len(LEANS), len(LEANS) + 1, len(LEANS) + 2
CUTS = 4                                                                            # drawings of each kind and height
KINDS = ['green', 'gold', 'blue', 'night', 'dune']
HIGH = [12, 15, 18]                                                                 # three heights
RAMPS = {'green': ['#263f2b', '#3f5a30', '#678040', '#98ad54', '#abbe66', '#e0e2a6'],                                  # its foot, the dark round the blades, a blade below and above, bent into the light, seeds
         'gold': ['#32452c', '#53622f', '#84853f', '#b3a552', '#c9ba68', '#f0e2ae'],
         'blue': ['#1b3a38', '#2c5040', '#4c7350', '#7d9f62', '#93b374', '#d6e4b0'],
         'night': ['#2a2148', '#403268', '#5e4c8e', '#8a74b8', '#a48eca', '#e2d6f4'],
         'dune': ['#86704a', '#8f8252', '#a8a063', '#c6c07c', '#d9d494', '#f4edc4']}              # marram, on the sand: silver in the sun, nothing dark in it
SNOWY = {'green': ['#2c5058', '#466c6c', '#7a9a92', '#b0c8cc', '#dce8f6', '#ffffff'], 'gold': ['#4c4e4c', '#6e6c5c', '#a49c80', '#ccc6b6', '#eceef6', '#ffffff'],
         'blue': ['#1c4458', '#2e6070', '#5a8c98', '#9cc0d2', '#d8e6f8', '#ffffff'], 'night': ['#2a2048', '#453668', '#6e5c98', '#a698cc', '#dcd8f4', '#ffffff'], 'dune': ['#7c7c98', '#9698ae', '#b6bccc', '#d2dae8', '#eef2fa', '#ffffff']}
# the four tufts, blade by blade: where it leaves the foot, where its tip is (px from the middle), how high (of the whole), and whether it stands behind (0) or in front. They part from
# near one place like the sides of a goblet: the V between two of them is what the eye takes for grass. The last is a shade darker: a depth among the others
TUFTS = [[(0, -1, 0.70, 0), (2, 3, 0.62, 0), (-1, -5, 0.92, 1), (1, 4, 1.00, 1), (-3, -8, 0.60, 1), (3, 8, 0.70, 1)],
         [(1, 1, 0.74, 0), (-2, -5, 0.60, 0), (-2, -3, 1.00, 1), (0, 5, 0.90, 1), (2, 9, 0.62, 1), (-3, -8, 0.76, 1)],
         [(-1, -1, 0.72, 0), (2, 4, 0.56, 0), (1, 2, 0.94, 1), (-1, -5, 1.00, 1), (-3, -9, 0.58, 1), (3, 7, 0.80, 1)],
         [(-1, -3, 0.66, 0), (1, 1, 0.80, 0), (-2, -6, 0.88, 1), (0, -1, 1.00, 1), (2, 5, 0.92, 1), (3, 9, 0.56, 1)]]


def clump(kind, high, cut, pose, snow=False):
    """One tuft: a fan of a few light blades, hardly wider than the way to the next one, so that each stays a tuft of its own among many. A blade is a stair of whole pixels with full
    corners, dark all round, above its tip too; between them, lower down, a middle tone; the foot is solid and round, so that nothing shows through there."""
    a = np.zeros((H, W, 4), np.uint8)
    R = [rgb(c) for c in (SNOWY if snow else RAMPS)[kind]]
    lean = LEANS[pose] if pose < len(LEANS) else 0
    lit = abs(lean) > 2                                                             # bent far over it shows its light side: so a gust is seen as it runs
    dim = 1 if cut == 3 or pose in (HALF, FLAT) else 0                              # (trodden down it lies in the shade of the rest)
    up, wide = {HALF: (0.62, 1.1), FLAT: (0.36, 1.25), CUT: (0.34, 0.45)}.get(pose, (1.0, 1.0))

    def dot(x, y, k, under=False):
        if 0 <= x < W and 0 <= y < H and not (under and a[y, x, 3]):
            a[y, x] = (*R[k], 255)

    paths = []
    for root, tip, tall, front in TUFTS[cut]:
        m = max(3, int(round(max(3.0, high * tall * up) - lean * lean / 14 * tall)))
        way = lambda t: t * t * (3 - 2 * t)                                          # upright at the foot, then away from the others, upright again at the tip
        x = [int(math.floor(W / 2 + root + (tip - root) * wide * way(j / (m - 1)) + lean * tall * (j / (m - 1)) ** 1.5 + 0.5)) for j in range(m)]
        paths.append((front, [(j, min(x[j], x[max(0, j - 1)]), max(x[j], x[max(0, j - 1)])) for j in range(m)]))
    solid = max(3, int(high * up * 0.46))
    for j in range(solid):                                                          # the foot
        inset = (3, 1, 0)[min(j, 2)]
        for x in range(min(q[j][1] for _, q in paths if j < len(q)) - 1 + inset, max(q[j][2] for _, q in paths if j < len(q)) + 2 - inset):
            dot(x, H - 1 - j, 0 if j == 0 else 1)
    for front, q in paths:                                                          # first what stands behind, then the ones in front
        n = len(q)
        for j, l, r in q:
            for x in range(l - 1, r + 2):
                dot(x, H - 2 - j, 1, not front)
        for x in range(q[-1][1], q[-1][2] + 1):
            dot(x, H - 2 - n, 1, True)
        for j, l, r in q:
            t = j / (n - 1)
            k = 2 if not front or t < 0.30 else 3
            if front and (lit and t > 0.5 or pose == CUT and t > 0.6):
                k = 4
            for x in range(l, r + 1):
                dot(x, H - 2 - j, max(1, k - dim))
    for y in range(H - 2 - int(high * up * 0.62), H - 3):                            # the middle tone: where a dark place is shut in between two blades
        for x in range(1, W - 1):
            if tuple(a[y, x, :3]) == R[1] and a[y, x, 3] and tuple(a[y, x - 1, :3]) in R[2:5] and tuple(a[y, x + 1, :3]) in R[2:5]:
                a[y, x] = (*R[2 if not dim else 1], 255)
    if pose < HALF and kind == 'gold' and not dim:                                   # it bears seeds
        for front, q in paths:
            if front and len(q) > high * 0.8:
                j, l, r = q[-1]
                for dx, dy, k in ((0, 1, 4), (0, 0, 5), (0, -1, 4), (1, 0, 4)):
                    dot(l + dx, H - 2 - j - dy, k)
    return a


def spots(c, r):
    """Where the foot of the clump in that column and row is (as in the game and on the page)."""
    k = ((np.asarray(c).astype(np.int64) * 73856093) ^ (np.asarray(r).astype(np.int64) * 19349663)) & 0x7FFFFFFF
    return c * CELL[0] + CELL[0] // 2 + (r & 1) * 6 + k % 7 - 3, r * CELL[1] + 8 + (k >> 3) % 5 - 2


def rows():
    return [(k, h, c) for k in KINDS for h in range(len(HIGH)) for c in range(CUTS)]


def sheet():
    r, n = rows(), len(LEANS) + 3
    a = np.zeros((H * len(r) * 2, W * n, 4), np.uint8)
    for s in (0, 1):
        for j, (k, h, c) in enumerate(r):
            for p in range(n):
                y = (j + s * len(r)) * H
                a[y:y + H, p * W:(p + 1) * W] = clump(k, HIGH[h], c, p, s == 1)
    return Image.fromarray(a, 'RGBA')


def far(stop, goals):
    """How many px it is from each cell to the nearest goal [(column, row)], round everything that stops one."""
    h, w = stop.shape
    d = np.full((h, w), np.inf)
    heap = [(0.0, y, x) for x, y in goals]
    for _, y, x in heap:
        d[y, x] = 0
    steps = [(dy, dx, math.hypot(dy * CELL[1], dx * CELL[0])) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx]
    while heap:
        k, y, x = heapq.heappop(heap)
        if k > d[y, x]:
            continue
        for dy, dx, s in steps:
            b, a = y + dy, x + dx
            if 0 <= b < h and 0 <= a < w and not stop[b, a] and k + s < d[b, a]:
                d[b, a] = k + s
                heapq.heappush(heap, (k + s, b, a))
    return d


def lay(L, camps):
    """The three numbers of each cell, as text for the map's json. `L.tall`: 0, or 1 + 3 * its kind + how high; `camps`: [(x, y)]"""
    (cw, ch), (rows_, cols) = CELL, L.tall.shape
    cut = lambda m: m[:rows_ * ch, :cols * cw].reshape(rows_, ch, cols, cw).mean((1, 3)) > 0.5
    stop = cut((L.water & ~L.free_way) | (L.face & ~L.road) | L.solid)
    d = far(stop, [(min(cols - 1, int(x) // cw), min(rows_ - 1, int(y) // ch)) for x, y in camps])
    near = ndimage.distance_transform_edt(np.isinf(d), return_distances=False, return_indices=True)       # what nobody can reach has its neighbour's wind
    d = ndimage.gaussian_filter(d[near[0], near[1]], 1.6)
    gy, gx = np.gradient(d)
    way = -gx / cw / np.maximum(1e-6, np.hypot(gx / cw, gy / ch))
    way = ndimage.gaussian_filter(way, 2.5)
    way = np.where(np.abs(way) < 0.45, np.where(way < 0, -0.45, 0.45), way)                              # where the wind blows up or down the map the grass bends aside a little, or one wouldn't see it
    a = np.stack([L.tall, (d / WAVE * 256).astype(int) & 255, np.clip(way * 127 + 128, 0, 255).astype(int)]).astype(np.uint8)
    return {**FACTS, **({'home': KINDS.index('dune')} if (L.tall > 12).any() else {}), 'cell': list(CELL), 'cols': cols, 'rows': rows_, 'data': base64.b64encode(zlib.compress(a.tobytes(), 9)).decode()}


WAVE = 512                                                                          # px from one gust to the next
FACTS = {'sheet': 'overworld/grass.png', 'size': [W, H], 'poses': len(LEANS) + 3, 'rest': REST, 'most': LEANS[-1], 'half': HALF, 'flat': FLAT, 'cut': CUT, 'cuts': CUTS, 'highs': len(HIGH), 'kinds': len(KINDS), 'wave': WAVE}
