"""A waterfall, as a loop of whole pictures: overworld/cascade.png. The water grows *darker* as it bends over the lip, comes down in strands one pixel wide that close up
to white further down, throws up puffs at the foot, and runs out in a field of foam that tears into lace and drifts off downstream. What the foam leaves open is
clear, so the river's own water (its shader) shows through. After a scene of Medievara that the user showed us: its order of tones and its foam, none of its pixels."""
import math

import numpy as np
from PIL import Image
from scipy import ndimage

from maps.kit import rgb

# from the lip's shadow to the puffs: the river's own blues, then the whites
TONES = ['#23475a', '#2f6075', '#47828f', '#6da8b3', '#a2ced0', '#d2eae6', '#fbfffc']
FRAMES, MS, COLS = 24, 83, 6


def _tile(shape, sigma, seed):
    """Smooth noise without a seam, its ranks spread evenly from 0 to 1."""
    n = ndimage.gaussian_filter(np.random.default_rng(seed).normal(size=shape), sigma, mode='wrap')
    return (np.argsort(np.argsort(n.ravel())).reshape(shape) + 0.5) / n.size


def _at(tile, y, x):
    return tile[np.floor(y).astype(int) % tile.shape[0], np.floor(x).astype(int) % tile.shape[1]]


def cascade(edge, high, wide, reach=104, rocks=(), run=(-0.35, 1.0), seed=1):
    """`edge(y)`: from where to where the water goes at this height of the fall ([left, right] from the picture's left edge; y from the lip, up to `high` and a
    little beyond). `reach`: how far the foam runs out. `rocks`: [(x, half its width)] standing in the lip: the water parts there. `run`: where the river goes on to.
    Gives the pictures, and where the lip's middle lies in them."""
    over = 16                                                                       # px above the lip: the river draws together and darkens
    h, w = over + high + reach, wide
    Y, X = np.mgrid[0:h, 0:w].astype(float)
    y = Y - over
    sides = np.array([edge(min(high, v)) for v in range(-over, high + reach)])
    left, right = sides[:, 0][:, None], sides[:, 1][:, None]
    mid, half = (left + right) / 2, (right - left) / 2
    hang = 5 * (1 - ((X - mid) / half) ** 2)                                        # the lip curves: its middle hangs over the furthest
    v = np.clip((y - 2 + hang) / high, 0, 1)
    inside = (X >= left) & (X < right)
    foot = high + 4 * (1 - ((X - mid) / half) ** 2)
    rng = np.random.default_rng(seed)
    pace = rng.choice([2, 3, 3, 4], w)                                              # whole turns of the pattern in one loop: each strand has its own
    strand = np.zeros((96, w))
    for i, sig in enumerate((2.2, 4.5)):
        strand += ndimage.gaussian_filter1d(np.random.default_rng(seed + 5 + i).normal(size=(96, w)), sig, axis=0, mode='wrap') * sig ** 0.5
    strand = (np.argsort(np.argsort(strand.ravel())).reshape(strand.shape) + 0.5) / strand.size
    broad = np.repeat(_tile((64, w // 3 + 1), (9, 1.1), seed + 9), 3, 1)[:, :w]        # bundles of strands, that come and go
    lace, fine = _tile((128, 256), (2.6, 4.2), seed + 11), _tile((128, 256), (1.0, 1.9), seed + 12)
    part = np.zeros((h, w))                                                         # below a rock in the lip the water is thin, and closes up again
    for x, r in rocks:
        part = np.maximum(part, np.clip(1 - abs(X - x) / (r * np.clip(1.15 - y / (high * 0.75), 0.02, 1.2)), 0, 1) * (y > -4) * (y < high * 0.8))
    # the foam: from the foot it runs out and away with the river
    out = np.clip(y - foot + 3, 0, None)
    aside = np.clip(abs((X - mid - run[0] * out) / (half * (1.04 + out / reach * 0.30))) - 0.74, 0, None) / 0.34
    thick = np.clip(1.14 - (out / reach) ** 1.1 * 1.12 - aside ** 2 * (0.35 + out / reach * 1.5), 0, 1)
    lip = -3 - 4 * ndimage.gaussian_filter1d(rng.normal(size=w), 1.0, mode='wrap')[None, :]      # no ruler's line: each strand bends over at a place of its own
    dx, dy = (X - mid) / half * 0.55 + run[0], np.full_like(X, run[1])
    puffs = [((i + rng.uniform(0.1, 0.9)) / 15, rng.uniform(0, 1), rng.uniform(4.2, 7.6), rng.choice([2, 3])) for i in range(15)]
    drops = [(rng.uniform(0.04, 0.96), rng.uniform(0, 1), rng.uniform(7, 17), rng.uniform(-9, 9), rng.choice([2, 3])) for _ in range(34)]
    ramp = np.array([rgb(c) for c in TONES])
    got = []
    for f in range(FRAMES):
        t = f / FRAMES
        tone = np.full((h, w), -1)
        # what comes down
        s = strand[np.floor(y - pace[X.astype(int)] * 96 * t).astype(int) % 96, X.astype(int)]
        b = _at(broad, y * 0.5 - 64 * t, X)
        k = 0.15 + v ** 0.9 * 5.0 + (s - 0.5) * (1.1 + 2.7 * np.sin(np.clip(v, 0, 1) * math.pi) ** 0.7) + (b - 0.5) * 1.3 * (v > 0.05) - part * 2.6
        face = inside & (y >= lip) & (y < foot)
        aside_ = np.minimum(X - left, right - 1 - X)                                # no fall ends along a ruler: at its sides it comes apart into single threads
        face &= ~((aside_ < 9) & (y > 3) & (s < 0.24 + 0.62 * (1 - np.clip(aside_, 0, 9) / 9)))
        tone[face] = np.clip(np.floor(k), 0, 5).astype(int)[face]
        # the river above the lip: thin lines that are drawn towards it
        up = inside & (y < lip)
        line = _at(fine, y * 0.7 - 128 * t, X * 0.5) > 0.93
        tone[up & (y > lip - 5 - 2 * np.sin(X * 0.21))] = 1
        tone[up & line & (Y > 2)] = 3
        # the field of foam, two patterns that take turns: so it drifts for ever, and the loop has no seam
        total = 0
        for q in (t % 1, (t + 0.5) % 1):
            go = (q - 0.5) * 46
            total = total + (1 - abs(2 * q - 1)) * ((_at(lace, Y - dy * go + 50 * (q == t % 1), X - dx * go) * 0.66 + _at(fine, Y - dy * go, X - dx * go + 90 * (q == t % 1)) * 0.34) - 0.5)
        total = total / math.hypot(1 - abs(2 * t - 1), 1 - abs(2 * ((t + 0.5) % 1) - 1)) + 0.5
        water = (y >= foot) & (thick > 0)
        rise = np.clip((y - foot + 13) / 13, 0, 1) ** 1.6                           # (it swallows the ends of the strands)
        low = inside & (y < foot) & (rise > 0.03) & (total < rise * 0.95)
        tone[low] = np.maximum(tone[low], 5)
        tone[low & (total < rise * 0.42)] = 6
        some = water & (total < thick * 0.98 - 0.10)
        tone[water & (total < thick * 0.98 - 0.02)] = 3
        tone[some] = 4
        tone[some & (total < thick * 0.86 - 0.20)] = 5
        tone[some & (total < thick * 0.52 - 0.22)] = 6
        # the puffs at the foot, and drops
        for at, p0, r, turns in puffs:
            q = (t * turns + p0) % 1
            if q > 0.86:
                continue
            x = sides[over + high, 0] + 4 + at * (sides[over + high, 1] - sides[over + high, 0] - 8)
            yy = high + 3 - 9 * math.sin(q * math.pi) * (r / 7)
            rr = r * (0.45 + 0.75 * math.sin(min(1, q * 1.5) * math.pi / 2))
            d = np.hypot(X - x, (y - yy) * 1.15) + (_at(fine, Y, X + p0 * 200) - 0.5) * 4.4
            open_ = _at(fine, Y + 40, X * 1.3 + p0 * 99) < (q - 0.42) * 2.3                    # it comes apart
            tone[(d < rr) & ~open_ & (Y < h)] = 6
            tone[(d < rr) & ~open_ & (y - yy > rr * 0.42)] = 5
        for at, p0, up_, side, turns in drops:
            q = (t * turns + p0) % 1
            if q < 0.72:
                u = q / 0.72
                x = int(sides[over + high, 0] + at * (sides[over + high, 1] - sides[over + high, 0]) + side * u)
                yy = int(over + high + 2 - up_ * 4 * u * (1 - u))
                if 0 <= x < w and 0 <= yy < h:
                    tone[yy, x] = 6
        im = np.zeros((h, w, 4), np.uint8)
        m = tone >= 0
        im[m, :3], im[m, 3] = ramp[tone[m]], 255
        got.append(Image.fromarray(im, 'RGBA'))
    return got, (int(round(float(mid[over, 0]))), over)


def sheet(frames):
    w, h = frames[0].size
    im = Image.new('RGBA', (w * COLS, h * math.ceil(len(frames) / COLS)))
    for i, f in enumerate(frames):
        im.paste(f, (i % COLS * w, i // COLS * h))
    return im
