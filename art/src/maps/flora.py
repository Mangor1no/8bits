"""What grows, drawn for this game: crowns laid leaf by leaf like tiles on a roof, firs in tiers of needles, trunks with bark and roots, bushes, tufts, ferns.

The rule for all of them (learnt by laying our first map beside Stardew Valley's): a tree shows its trunk, its light comes from the top left, its darkest tone is a
blue-green and never black, and there are only a few kinds of it, each in a few cuts."""
import math

import numpy as np
from PIL import Image

from maps.kit import rgb, trim

LEAF = ['#0c3a3c', '#12524a', '#1a6e4c', '#2a8c48', '#4bab44', '#83cc4c', '#c0ea70']          # the broad trees and the bushes
DEEP = ['#0a3038', '#0e4446', '#145c4e', '#1c7654', '#2f9460', '#58b872', '#98dc94']          # firs, and all that grows in shade
ROSE = ['#4e2038', '#7c3450', '#ac4e64', '#d6727c', '#f09a98', '#fcc4b8', '#ffeadc']          # a blossoming one, here and there
GOLD = ['#4a2a1c', '#7a4620', '#a86a26', '#cf9030', '#e8b444', '#f6d468', '#fff0a8']          # fields of grain
BARK = ['#2e1a22', '#54301f', '#7e4a24', '#a8682e', '#cf8c42', '#ecb668']

LEAVES = (['.hh.', 'hmmm', 'mmmd', '.dd.'], ['.hm.', 'hmmd', '.md.'], ['hh..', 'hmmm', '.mmd', '..d.'], ['.hh', 'hmm', 'mmd', '.d.'])


def crown(w, h, balls, ramp, seed, gap=3.4, bright=0.0):
    """Leaves over some balls [(x, y, rx, ry)], the hindmost first. Each leaf lies over the one below it."""
    rng = np.random.default_rng(seed)
    a = np.zeros((h, w, 4), np.uint8)
    R = [rgb(c) for c in ramp]

    def dot(x, y, c):
        if 0 <= x < w and 0 <= y < h:
            a[y, x] = (*R[c], 255)

    x0, x1 = min(b[0] - b[2] for b in balls), max(b[0] + b[2] for b in balls)                      # the whole crown is one round body, too: its far side lies in shade
    y0, y1 = min(b[1] - b[3] for b in balls), max(b[1] + b[3] for b in balls)
    for bx, by, rx, ry in balls:
        ys, xs = np.mgrid[0:h, 0:w]
        a[np.hypot((xs + 0.5 - bx) / rx, (ys + 0.5 - by) / ry) < 1] = (*R[1], 255)                # the shade between the leaves
        y = by + ry + 0.5
        while y > by - ry - 1.5:
            v = (y - by) / ry
            half = rx * math.sqrt(max(0, 1 - min(1, abs(v)) ** 2)) + 0.8
            x = bx - half + rng.uniform(0, 2)
            while x < bx + half:
                u = (x - bx) / rx
                far = 0.62 * ((2 * y - y0 - y1) / (y1 - y0))
                l = -0.16 * u - 0.86 * v + 0.16 + bright - far + rng.normal(0, 0.16)                 # lit from above
                k = 1 if l < -1.0 else 2 if l < -0.45 else 3 if l < 0.15 else 4 if l < 0.62 else 5
                s = LEAVES[int(rng.integers(len(LEAVES)))]
                ox, oy = int(round(x)) - 2, int(round(y + rng.uniform(-0.8, 0.8))) - 2
                for j, row in enumerate(s):                                                        # its own shade first, one pixel round its lower side
                    for i, c in enumerate(row):
                        if c != '.':
                            dot(ox + i, oy + j + 1, 1 if k > 2 else 0)
                for j, row in enumerate(s):
                    for i, c in enumerate(row):
                        if c != '.':
                            dot(ox + i, oy + j, min(6, k + 1) if c == 'h' else k if c == 'm' else k - 1)
                x += gap + rng.uniform(0, 1.6)
            y -= 2.7
    return rim(a, R[0])


def rim(a, c):
    """The dark line all round."""
    s = a[..., 3] > 0
    p = np.pad(s, 1)
    near = p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
    inside = s & ~(p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:])
    a[inside & (np.arange(a.shape[1])[None, :] % 5 > 0)] = (*c, 255)
    return a


def trunk(w, h, cx, y0, y1, wide, seed, ramp=BARK):
    """From y0 down to y1, spreading into roots."""
    rng = np.random.default_rng(seed)
    a = np.zeros((h, w, 4), np.uint8)
    R = [rgb(c) for c in ramp]
    for y in range(y0, y1 + 1):
        t = (y - y0) / max(1, y1 - y0)
        half = wide / 2 * (1 + 0.75 * max(0, t - 0.62) ** 1.4 * 4.2)
        for x in range(int(cx - half), int(cx + half) + 1):
            u = (x - cx) / half
            if t > 0.90 and abs(math.sin(u * 5.2 + seed)) < 0.42 and abs(u) > 0.2:                 # between two roots
                continue
            k = 4 if u < -0.35 else 3 if u < 0.15 else 2 if u < 0.6 else 1
            if (x * 3 + int(y * 0.55 + math.sin(x) * 2)) % 7 == 0:                                 # the bark's furrows
                k -= 1
            if rng.random() < 0.06:
                k += 1
            a[y, x] = (*R[max(1, min(5, k if t > 0.14 else k - 1))], 255)
    return rim(a, R[0])


def over(*layers):
    """One before the other; a crown throws its shadow on the trunk under it."""
    if len(layers) == 2:
        wood, on = layers[0], layers[1][..., 3] > 0
        for far, k in ((10, 1), (5, 1)):
            m = np.zeros_like(on)
            for i in range(1, far + 1):
                m |= np.roll(on, i, 0)
            old = wood.copy()
            for n in range(2, len(BARK)):
                wood[m & (old[..., :3] == rgb(BARK[n])).all(-1) & (old[..., 3] > 0), :3] = rgb(BARK[n - k])
    o = Image.fromarray(layers[0], 'RGBA').copy()
    for l in layers[1:]:
        o.alpha_composite(Image.fromarray(l, 'RGBA'))
    return trim(o)


def broad(seed, ramp=LEAF, big=1.0):
    """A broad tree: some 60 px wide, 92 high, its trunk free for a quarter of it."""
    rng = np.random.default_rng(seed)
    w, h = 90, 112
    cx, s = 45, big
    y = 40
    balls = [(cx + rng.uniform(-3, 3), y - 13 * s, 17 * s, 14 * s), (cx - 16 * s, y - 3 * s + rng.uniform(-3, 3), 14 * s, 12 * s), (cx + 16 * s, y - 2 * s + rng.uniform(-3, 3), 14 * s, 12 * s),
             (cx - 9 * s, y + 10 * s, 14 * s, 11 * s), (cx + 10 * s, y + 11 * s, 13 * s, 10 * s), (cx + rng.uniform(-2, 2), y + 2 * s, 18 * s, 14 * s)]
    return over(trunk(w, h, cx, int(y + 12 * s), int(y + 47 * s), 10 * s, seed), crown(w, h, balls, ramp, seed))


def slim(seed, ramp=LEAF):
    """A young one: an egg on a thin trunk, some 34 px wide, 74 high."""
    w, h = 60, 96
    return over(trunk(w, h, 30, 40, 80, 6, seed), crown(w, h, [(30, 24, 13, 15), (24, 34, 11, 12), (36, 35, 11, 12), (30, 36, 14, 14)], ramp, seed))


def fir(seed, ramp=DEEP, tall=1.0):
    """A fir: skirts of needles that hang down, one over the other; some 48 px wide, 96 high."""
    rng = np.random.default_rng(seed)
    w, h = 70, 124
    cx, top, foot = 35, 8, int(8 + 98 * tall)
    a = np.zeros((h, w, 4), np.uint8)
    R = [rgb(c) for c in ramp]
    n = 7
    for t in range(n - 1, -1, -1):                                                                # the lowest skirt first
        y0 = top + (foot - top - 26) * t / (n - 1) * 0.86
        half = 1.2 + 23 * ((t + 0.25) / n) ** 0.85
        deep = (foot - top) * (0.16 + 0.09 * t / n)
        for u in sorted(np.linspace(-1, 1, int(half * 2.3)), key=lambda u: -abs(u) + rng.uniform(-0.12, 0.12)):
            x1 = cx + u * half
            y1 = y0 + deep * (0.98 - 0.42 * abs(u) ** 1.6) + rng.uniform(-2, 2.4)
            x0, yb = cx + u * half * 0.28, y0
            l = -0.30 * abs(u) + 0.34 + rng.normal(0, 0.16)
            steps = int(max(abs(x1 - x0), y1 - yb)) + 1
            for i in range(steps + 1):
                f = i / steps
                x, y = int(round(x0 + (x1 - x0) * f)), int(round(yb + (y1 - yb) * f ** 1.15))
                k = 1 if f < 0.26 else 2 + int(np.clip((l + f * 0.75) * 2.2, 0, 3))
                if f > 0.93:
                    k = max(1, k - 1)
                for dx in (0, 1):
                    if 0 <= x + dx < w and 0 <= y < h:
                        a[y, x + dx] = (*R[max(0, k - dx)], 255)
    return over(trunk(w, h, cx, foot - 28, foot, 8, seed), rim(a, R[0]))


def bush(seed, ramp=LEAF, big=1.0):
    w, h = 64, 54
    s = big
    return trim(Image.fromarray(crown(w, h, [(32, 24, 13 * s, 10 * s), (23, 30, 10 * s, 9 * s), (41, 30, 10 * s, 9 * s), (32, 32, 14 * s, 10 * s)], ramp, seed), 'RGBA').copy())


def shrub(seed, ramp=DEEP):
    """Something upright that fills the gaps: 14 px wide, 24 high."""
    w, h = 30, 40
    return trim(Image.fromarray(crown(w, h, [(15, 28, 7, 7), (15, 20, 6, 7), (15, 12, 4.5, 6)], ramp, seed, 3.0), 'RGBA').copy())


def tuft(seed, ramp=LEAF, blades=7, high=9):
    rng = np.random.default_rng(seed)
    w, h = 20, 16
    a = np.zeros((h, w, 4), np.uint8)
    R = [rgb(c) for c in ramp]
    for i in range(blades):
        u = (i - (blades - 1) / 2) / max(1, (blades - 1) / 2)
        n = int(high * (1 - 0.35 * abs(u)) + rng.integers(-1, 2))
        for j in range(n):
            x = int(round(10 + u * 3 + u * 4.5 * (j / n) ** 1.6))
            if 0 <= h - 1 - j < h and 0 <= x < w:
                a[h - 1 - j, x] = (*R[1 if j == 0 else 3 if j < n * 0.5 else 4 if j < n - 1 else 5], 255)
    return trim(Image.fromarray(a, 'RGBA').copy())


def fern(seed, ramp=DEEP):
    """Fronds from one root to all sides."""
    rng = np.random.default_rng(seed)
    w, h = 34, 26
    a = np.zeros((h, w, 4), np.uint8)
    R = [rgb(c) for c in ramp]
    for ang in (-2.95, -0.2, -2.6, -0.55, -2.2, -0.95, -1.57):
        n = 13 + int(rng.integers(0, 3))
        for j in range(n):
            f = j / n
            x, y = 17 + math.cos(ang) * n * f, 18 + math.sin(ang) * n * f * 0.85 + 7 * f * f
            for s in (-1, 1):
                m = int((1 - f) * 3.4) + 1 if j % 2 else 1
                for q in range(m + 1):
                    X, Y = int(round(x - math.sin(ang) * s * q)), int(round(y + math.cos(ang) * s * q + q * 0.4))
                    if 0 <= X < w and 0 <= Y < h:
                        a[Y, X] = (*R[2 if q == m else 4 if s * math.sin(ang) > 0 or q == 0 else 3], 255)
    return trim(Image.fromarray(rim(a, R[0]), 'RGBA').copy())


def blossoms(seed, colours, n=5):
    """A small patch of flowers: each a cross of four petals round a yellow eye, on short stems."""
    rng = np.random.default_rng(seed)
    w, h = 22, 18
    a = np.zeros((h, w, 4), np.uint8)
    G, P = [rgb(c) for c in LEAF], [rgb(c) for c in colours]
    for i in sorted(range(n), key=lambda i: i * 7 % 5):
        x, y = 3 + int((i + 0.5) / n * 16 + rng.integers(-1, 2)), int(rng.integers(3, 10))
        for j in range(y + 2, min(h, y + 8)):
            a[j, x] = (*G[3 if j % 2 else 2], 255)
        for dx, dy, c in ((0, -1, 1), (-1, 0, 1), (1, 0, 0), (0, 1, 0)):
            a[y + dy, x + dx] = (*P[c], 255)
        a[y, x] = (*rgb('#ffe27a'), 255)
        a[min(h - 1, y + 6), max(0, x - 1)] = (*G[4], 255)
    return trim(Image.fromarray(a, 'RGBA').copy())


def twig(seed):
    a = np.zeros((14, 18, 4), np.uint8)
    R = [rgb(c) for c in BARK]
    d = 1 if seed % 2 else -1
    for i in range(12):
        x, y = 3 + i, 7 + int(round((i - 6) * 0.55 * d))
        a[y, x] = (*R[4], 255)
        a[y + 1, x] = (*R[3], 255)
        a[y + 2, x] = (*R[1], 255)
        if 5 < i < 10:
            yy = y - (i - 5)
            a[max(0, yy), x - 1] = (*R[4], 255)
            a[max(0, yy + 1), x - 1] = (*R[2], 255)
    return trim(Image.fromarray(a, 'RGBA').copy())


def stump(seed):
    a = trunk(30, 30, 15, 6, 24, 13, seed)
    R = [rgb(c) for c in BARK]
    for y in range(2, 11):
        for x in range(7, 24):
            q = math.hypot((x - 15) / 7.6, (y - 6.5) / 4)
            if q < 1:
                a[y, x] = (*(R[1] if q > 0.86 else R[5] if int(q * 7) % 2 else R[4]), 255)
    return trim(Image.fromarray(a, 'RGBA').copy())


def boulder(seed, w=34, h=28, ramp=None):
    """A stone with facets: the side that faces the sky is light, the foot dark."""
    rng = np.random.default_rng(seed)
    R = np.array([rgb(c) for c in (ramp or ['#2c2028', '#5a4030', '#866038', '#b08644', '#d4ac5c', '#f2d284'])])
    ys, xs = np.mgrid[0:h, 0:w]
    u, v = (xs + 0.5 - w / 2) / (w / 2), (ys + 0.5 - h * 0.52) / (h * 0.48)
    ang = np.arctan2(v, u)
    edge = 0.94 + 0.07 * np.sin(ang * 3 + seed) + 0.05 * np.sin(ang * 5 + seed * 2)
    inside = (np.abs(u) ** 2.4 + np.abs(v) ** 2.4) ** (1 / 2.4) < edge
    pts = np.stack([rng.uniform(-0.9, 0.9, 9), rng.uniform(-0.9, 0.9, 9)], 1)
    d = np.hypot(u[..., None] - pts[:, 0], v[..., None] - pts[:, 1])
    near = np.argsort(d, -1)
    l = -0.16 * pts[near[..., 0], 0] - 1.05 * pts[near[..., 0], 1]
    k = np.clip(2.6 + l * 1.7, 1, 5).astype(int)
    two = np.sort(d, -1)
    k = np.where(two[..., 1] - two[..., 0] < 0.07, np.maximum(1, k - 1), k)
    a = np.zeros((h, w, 4), np.uint8)
    a[..., :3] = R[k]
    a[..., 3] = np.where(inside, 255, 0)
    return trim(Image.fromarray(rim(a, tuple(R[0])), 'RGBA').copy())


def lily(seed):
    a = np.zeros((9, 14, 4), np.uint8)
    for y in range(9):
        for x in range(14):
            u, v = (x - 6.5) / 6, (y - 4) / 3.6
            if u * u + v * v < 1 and not (u > 0.1 and abs(v) < u * 0.45):
                a[y, x] = (*rgb('#7cd05a' if v < -0.1 else '#3f9c4e'), 255)
    if seed % 2:
        for x, y, c in ((5, 3, '#ffd6ea'), (6, 3, '#ffffff'), (5, 4, '#f49ac0'), (6, 4, '#ffd6ea')):
            a[y, x] = (*rgb(c), 255)
    return trim(Image.fromarray(rim(a, rgb('#17605a')), 'RGBA').copy())
