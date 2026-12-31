"""What grows, drawn for this game: crowns laid leaf by leaf like tiles on a roof, firs in tiers of needles, trunks with bark and roots, bushes, tufts, ferns.

The rule for all of them (learnt by laying our first map beside Stardew Valley's): a tree shows its trunk, its light comes from the top left, its darkest tone is a
blue-green and never black, and there are only a few kinds of it, each in a few cuts."""
import math

import numpy as np
from PIL import Image

from maps.ground import ROCK as CLIFF
from maps.kit import makers, rgb, trim

LEAF = ['#12343a', '#1c4a44', '#2b6046', '#427648', '#64904e', '#93b05e', '#c2cc80']          # the broad trees and the bushes
DEEP = ['#0e2c36', '#154040', '#20544a', '#306a52', '#4a845e', '#76a674', '#aac898']          # firs, and all that grows in shade
ROSE = ['#4a2236', '#72384e', '#9e5264', '#c4747a', '#de9a96', '#f0c0b4', '#fae4d6']          # a blossoming one, here and there
GOLD = ['#46291e', '#6e4526', '#98682e', '#bc8c3c', '#d6ac52', '#e8c874', '#f8e8ae']          # fields of grain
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


def boulder(seed, w=34, h=28, ramp=None, grass=True, wet=False):
    """A rock of the same stone as the cliffs, painted by the same rule (ground._cliffs): rounded lumps, the big ones behind and small ones at their feet, each lit from the top
    left, with dark joints and grass in them. `ramp`: seven tones, dark to light. `wet`: it stands in water, its foot is dark and nothing grows on it."""
    rng = np.random.default_rng(seed)
    R = np.array([rgb(c) for c in (ramp or CLIFF)])
    n = 2 if w < 24 else 4 if w < 34 else 6 if w < 46 else 8
    plan = [(0.47, 0.44, 0.45), (0.80, 0.70, 0.22), (0.17, 0.72, 0.19), (0.55, 0.84, 0.17), (0.80, 0.40, 0.24), (0.15, 0.48, 0.20), (0.34, 0.86, 0.14), (0.90, 0.84, 0.11)][:n]
    if n >= 6:
        plan[0] = (0.46, 0.38, 0.37)
    flip = rng.random() < 0.5
    ys, xs = np.mgrid[0:h, 0:w] + 0.5
    k, own = np.full((h, w), -1), np.full((h, w), -1)
    size = (w + h) / 2
    for i in sorted(range(len(plan)), key=lambda i: plan[i][1] + plan[i][2]):                 # what stands further down is in front
        x, y, r = plan[i]
        x, y = (1 - x if flip else x) * w + rng.uniform(-0.03, 0.03) * w, y * h + rng.uniform(-0.03, 0.03) * h
        rx, ry = r * size * rng.uniform(1.02, 1.16), r * size * rng.uniform(0.88, 0.98)
        x, y = min(max(x, rx + 0.5), w - rx - 0.5), min(max(y, ry + 0.5), h - ry - 0.5)
        u, v = (xs - x) / rx, (ys - y) / ry
        a = np.arctan2(v, u)
        p = rng.uniform(0, 6.28, 3)
        q = (np.abs(u) ** 2.15 + np.abs(v) ** 2.15) ** (1 / 2.15) / (1 + 0.06 * np.sin(3 * a + p[0]) + 0.05 * np.sin(5 * a + p[1]) + 0.03 * np.sin(9 * a + p[2]))
        on = q < 1
        m = max(3, int(rx * ry / 26))                                                         # its faces: the stone is hewn, and still round
        f = np.stack([rng.uniform(-1, 1, m), rng.uniform(-1, 1, m), rng.normal(0, 0.42, m)], 1)
        d = np.hypot(u[..., None] - f[:, 0], v[..., None] - f[:, 1])
        face, two = np.argmin(d, -1), np.sort(d, -1)
        l = 3.15 - 0.95 * u - 1.2 * v + f[face, 2] - 0.8 * (ys / h - 0.45) + rng.normal(0, 0.17, (h, w))
        t = np.clip(np.round(l), 1, 5).astype(int)
        t = np.where((two[..., 1] - two[..., 0] < 1.5 / rx) & (u + v > -0.7), np.maximum(1, t - 1), t)
        t = np.where((-u - v > 0.62) & (q < 0.86) & (f[face, 2] > -0.3), np.minimum(6, t + 1), t)
        t = np.where(q > 1 - 1.3 / min(rx, ry), np.where(u + v > -0.2, 1, np.maximum(1, t - 1)), t)
        k[on], own[on] = t[on], i
    if wet:
        k = np.where((ys > h * 0.70 + 1.5 * np.sin(xs * 0.7)) & (k > 0), np.maximum(1, k - 1), k)
    a = np.zeros((h, w, 4), np.uint8)
    a[..., :3] = R[np.maximum(k, 0)]
    a[..., 3] = np.where(k >= 0, 255, 0)
    a = rim(a, tuple(R[0]))
    if grass and not wet:
        G = [rgb(c) for c in ('#43612f', '#6a8240', '#9db058')]
        joint = (own[1:-1, 1:-1] >= 0) & (own[1:-1, 1:-1] != own[2:, 1:-1]) & (own[2:, 1:-1] >= 0)
        jy, jx = np.nonzero(joint)
        for i in rng.permutation(len(jy))[:w // 20]:
            tuft_on(a, jx[i] + 1, jy[i] + 2, G, rng)
        for x in ((0.12, 0.9) if w > 20 else (0.2,)):
            x = int(x * (w - 1))
            foot = np.nonzero(a[:, x, 3])[0]
            if len(foot):
                tuft_on(a, x, foot[-1], G, rng)
    return trim(Image.fromarray(a, 'RGBA').copy())


def stone(seed, w=28, h=23, **k):
    """A small rock. Drawn as a big one is, but one steps over it (kit.HITBOX)."""
    return boulder(seed, w, h, **k)


def tuft_on(a, x, y, G, rng):
    """Blades of grass out of a joint."""
    h, w = a.shape[:2]
    for i in range(-2, 3):
        n = 5 - abs(i) + int(rng.integers(0, 2))
        for q in range(n):
            X, Y = x + i + (i // 2 if q > n - 3 else 0), y - q
            if 0 <= X < w and 0 <= Y < h:
                a[Y, X] = (*G[2 if q == n - 1 else 1 if (i + q) % 2 else 0], 255)


def menhir(seed, w=30, h=58, ramp=None, rune=None):
    """A stone that somebody set up: tall, narrower at the top, worn round, with cracks, moss at its foot, and perhaps a sign cut into it."""
    rng = np.random.default_rng(seed)
    R = np.array([rgb(c) for c in (ramp or ['#241f36', '#3a3a5a', '#545a7c', '#737e9c', '#949fb6', '#b6c2ce', '#dce6e6'])])
    ys, xs = np.mgrid[0:h, 0:w] + 0.5
    lean = rng.uniform(-0.09, 0.09)
    v = (ys - h / 2) / (h / 2 - 1)
    half = (w / 2 - 1) * (0.72 + 0.24 * (v + 1) / 2) * (1 + 0.05 * np.sin(v * 5 + seed) + 0.03 * np.sin(v * 11 + seed * 2))
    u = (xs - w / 2 + lean * (ys - h) * 0.5) / half
    on = (np.abs(u) ** 3.2 + np.abs(v) ** 5) < 1
    m = 11
    f = np.stack([rng.uniform(-1, 1, m), np.linspace(-1, 1, m) + rng.uniform(-0.1, 0.1, m), rng.normal(0, 0.4, m)], 1)
    d = np.hypot((u[..., None] - f[:, 0]) * 0.8, (v[..., None] - f[:, 1]) * 1.9)
    face, two = np.argmin(d, -1), np.sort(d, -1)
    l = 3.1 - 1.35 * u - 0.55 * v + f[face, 2] + rng.normal(0, 0.17, (h, w)) + 1.2 * (v < -0.86)
    k = np.clip(np.round(l), 1, 5).astype(int)
    k = np.where((two[..., 1] - two[..., 0] < 0.10) & (u > -0.75), np.maximum(1, k - 1), k)
    k = np.where((u < -0.62) & (f[face, 2] > -0.2), np.minimum(6, k + 1), k)
    a = np.zeros((h, w, 4), np.uint8)
    a[..., :3] = R[k]
    a[..., 3] = np.where(on, 255, 0)
    a = rim(a, tuple(R[0]))
    if rune:
        for x, y in RUNES[seed % len(RUNES)]:
            X, Y = w // 2 - 3 + x, int(h * 0.36) + y
            a[Y, X] = (*rgb(rune), 255)
            if a[Y + 1, X, 3] and tuple(a[Y + 1, X, :3]) != rgb(rune):
                a[Y + 1, X] = (*R[1], 255)
    G = [rgb(c) for c in ('#43612f', '#6a8240', '#9db058')]
    for x in range(1, w - 1):                                                                 # moss that climbs up its foot
        foot = np.nonzero(a[:, x, 3])[0]
        if len(foot):
            n = 3 + int(2.5 * abs(math.sin(x * 0.9 + seed)))
            for q in range(n):
                a[foot[-1] - q, x] = (*G[2 if q == n - 1 else (x + q) % 2], 255)
    return trim(Image.fromarray(a, 'RGBA').copy())


RUNES = [[(3, 0), (3, 1), (3, 2), (3, 3), (3, 4), (3, 5), (3, 6), (4, 1), (5, 2), (4, 3)], [(1, 0), (5, 0), (1, 1), (5, 1), (2, 2), (4, 2), (3, 3), (2, 4), (4, 4), (1, 5), (5, 5), (1, 6), (5, 6)],
         [(3, 0), (3, 1), (3, 2), (3, 3), (3, 4), (3, 5), (3, 6), (2, 1), (1, 2), (4, 1), (5, 2)], [(1, 0), (2, 0), (3, 0), (4, 0), (4, 1), (3, 2), (2, 3), (3, 4), (4, 5), (4, 6), (3, 6), (2, 6), (1, 6)]]


def lily(seed):
    """A lily pad, in the water's own tones (kit.Land.WATER, 10 to 13): 1 its rim, 2, 3 where the light falls, 4 a blossom."""
    rng = np.random.default_rng(seed)
    w, h, notch = 9 + seed % 3 * 2, 6 + seed % 3, rng.uniform(0, math.tau)
    y, x = np.mgrid[0:h, 0:w]
    u, v = (x - (w - 1) / 2) / (w / 2), (y - (h - 1) / 2) / (h / 2)
    d = np.hypot(u, v)
    turn = np.abs((np.arctan2(v, u) - notch + math.pi) % math.tau - math.pi)
    a = np.where((d < 1.02) & ~((turn < 0.34) & (d > 0.25)), 2, 0).astype(np.uint8)
    p = np.pad(a > 0, 1)
    a[(a > 0) & ~(p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:])] = 1
    a[(a == 2) & (v < -0.05) & (u < 0.45)] = 3
    if seed % 4 == 1:
        m, n = h // 2, w // 2
        a[m - 1, n - 1:n + 2] = a[m, n] = 4
        a[m, n - 1] = a[m, n + 1] = 3
    return a


REED = ['#26392c', '#40582f', '#667a3c', '#98a452']
CLUB = ['#33211e', '#5e3a26', '#8a5a34']


def reeds(seed):
    """What stands in shallow water: long stiff leaves that part from one place, a few of them bent over, and the brown clubs of the cattail between them."""
    rng = np.random.default_rng(700 + seed)
    w, h = 26, 34
    a = np.zeros((h, w, 4), np.uint8)
    G, C = [rgb(c) for c in REED], [rgb(c) for c in CLUB]
    stalks = sorted(((i + 0.5) / 7 * 2 - 1 + rng.uniform(-0.12, 0.12) for i in range(7)), key=lambda s: -abs(s))
    for i, s in enumerate(stalks):
        high, club = int((24 - 9 * abs(s)) * rng.uniform(0.78, 1.1)), i >= 4 and (i + seed) % 3 != 0
        bend = s * rng.uniform(5, 10) if not club else s * 2.5
        path = [(int(round(w / 2 + s * 4.5 + bend * (j / high) ** 1.7)), h - 2 - j) for j in range(high)]
        for j, (x, y) in enumerate(path):
            for d in (-1, 1):
                if 0 <= x + d < w and not a[y, x + d, 3]:
                    a[y, x + d] = (*G[0], 255)
            if 0 <= x < w:
                a[y, x] = (*G[1 if j < high * 0.25 or club else 2 if j < high * 0.7 or i % 2 else 3], 255)
        x, y = path[-1]
        if club and 1 <= x < w - 1:
            for j in range(-1, 6):
                for d in (-1, 0, 1):
                    if 0 <= y + j < h and (0 <= j < 5 or d == 0):
                        a[y + j, x + d] = (*C[0 if j in (-1, 5) or d == 1 else 2 if d == -1 and j < 3 else 1], 255)
        elif 0 <= x < w and y > 0 and not a[y - 1, x, 3]:
            a[y - 1, x] = (*G[0], 255)
    return trim(Image.fromarray(a, 'RGBA').copy())


makers(globals(), broad='tree', slim='tree', fir='tree', shrub='bush')
