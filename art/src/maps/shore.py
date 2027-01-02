"""What stands about on the coast of Saltmere, in the white town (maps/islands.py), on its beach, and under the clear water of the merfolk's lagoon.

"The props are all over the place, making the map too crowded", "the props are really flat, not following the 25 deg rule", "the coconut tree is too ugly" (the user, 2027-01-02, on the first ones, maps/seagoods.py). So there are
few kinds here, each where somebody needs it, and each is a solid of which one sees the top: a table its board, a jar its mouth, a parasol all of its cloth. And **coral grows in the sea**: whatever is a coral stands in the water here
(`reef`), its foot in the water's own colour and a line of light round it where it breaks the surface."""
import functools
import math

import numpy as np
from PIL import Image

from maps import flora as F
from maps.houses import H, W, _hash
from maps.islands import LIME, PINK, SEA, Isle, entrance, opening
from maps.kit import makers, rgb
from maps.slant import SLANT, Pad, hash_, trim

CLAY = ('#8a4a30', '#c07448', '#e0a070')
OLIVE = ['#33402f', '#4e5f42', '#6c7d54', '#8b9b6a', '#aab584', '#c9cfa6', '#e6e6cc']          # silver green: olives
SPIRE = ['#16302c', '#234a3c', '#32654a', '#4a8055', '#6c9c62', '#93b776', '#bcd092']          # cypress
AGAVE = ['#1f4a4c', '#37706a', '#569285', '#82b4a0', '#b8d8bc']
PEAR = ['#264a30', '#3f6f3e', '#5f9148', '#8ab45c', '#bcd684']
TIMBER = ['#3c2430', '#6a4028', '#94602f', '#bc843e', '#dfae5c']
GLOW = ('#ffd27a', '#fff0b8', '#ffe29a')


def glows(a):
    """What of it burns at night."""
    return np.any([(a[..., :3] == np.array(rgb(c))).all(-1) for c in GLOW], 0) & (a[..., 3] > 0)


def made(h):
    return h.done()['im']


# ---- what grows here

PALM = ['#163c36', '#226046', '#34824a', '#58a24c', '#8cc052', '#c0d860', '#eaf09a']
DRY = ['#6e4426', '#a06c34', '#cc9c4c']


def palm(seed=0, big=1.0, wide=8.6, comb=0.52, many=1):
    """A coconut palm. Its trunk is slender and bends out to the light, a ring for each leaf that it has shed, a foot like an onion in the sand. Its crown one sees from above: leaves as broad as paddles that go out in all directions, each
    lit along its rib and cut in at its edge, their oldest tips burnt by the salt; and where they all meet hang the nuts."""
    r = np.random.default_rng(seed + 300)
    w, h = 176, 190
    side = 1 if seed % 2 == 0 else -1
    high, lean = r.uniform(84, 100) * big, side * r.uniform(12, 24) * big
    x0, y0 = w / 2 - lean * 0.6, h - 8
    way = lambda t: (x0 + lean * (1.5 * t - 0.5 * t * t) ** 1.15 if t > 0 else x0, y0 - high * t)
    wood = Pad(w, h)
    B = ['#4a3430', '#7a5a44', '#a58260', '#c8a67e', '#e6cca2']
    n = int(high)
    for i in range(n * 2 + 1):
        t = i / (n * 2)
        x, y = way(t)
        half = (3.0 - 0.9 * t) * big + 3.2 * math.sqrt(max(0, 1 - ((t - 0.034) / 0.046) ** 2))
        ring = (n * t) % 6
        for d in range(-int(half + 1), int(half + 2)):
            if abs(d) <= half:
                u = d / half
                yy = y + 1.3 * math.sqrt(max(0, 1 - u * u))                                     # (its rings sag: one looks down on it)
                k = (3 if u < -0.25 else 2 if u < 0.35 else 1) + (ring < 1.4) * 1 - (ring > 4.6) * 1
                wood.dot(x + d, yy, B[max(0, min(4, k))])
    cx, cy = way(1.0)
    cy -= 1
    o = Image.new('RGBA', (w, h))

    def leaf(turn, long, shade=0, up=0.62, bow=1.30, wide=wide, burnt=0.0):
        """`turn`: where it points, seen from above, 0 to the right, 90 away from us."""
        p, a = Pad(w, h), math.radians(turn)
        c, s = math.cos(a), math.sin(a)
        steps = int(long * 2.6)
        teeth = r.uniform(3.6, 4.4)
        spine = []
        for i in range(steps + 1):
            t = i / steps
            out, z = long * (t - 0.10 * t * t * t), long * (up * t - bow * 0.62 * t ** 2.2)
            spine.append((cx + c * out, cy - z - SLANT * s * out, t))
        for edge in (1, -1):                                                                   # the half that lies further from us, then the near one
            nx, ny, nz = -s * edge, c * edge, -0.62
            far = ny > 0.15
            for i, (x, y, t) in enumerate(spine):
                body = math.sin(math.pi * min(1, 0.10 + 0.90 * t ** 0.86)) ** 0.66
                q = (t * long / teeth) % 1
                reach = wide * big * body * (1 - comb * q)                                     # the edge: cut in like a comb, its teeth towards the tip
                for j in range(int(reach * 1.7) + 1):
                    v = j / 1.7
                    f = v / max(1, wide * big)
                    px, py = x + nx * v * 0.94 + c * v * 0.42, y - SLANT * ny * v - nz * v * 0.78 - s * SLANT * v * 0.42
                    k = 4.3 - shade - f * 1.7 - far * 0.35 + (0.6 if nx < -0.2 else -0.5 if nx > 0.5 else 0) - (q < 0.26) * 1.0 * (f > 0.10) - (t < 0.16) * 1.6
                    if t > 1 - burnt - 0.10 * f:
                        p.dot(px, py, DRY[max(0, min(2, int(k - 1.6)))])
                    else:
                        p.dot(px, py, PALM[max(1, min(6, int(k + 0.5)))])
        for x, y, t in spine:
            if 0.06 < t < 0.95:
                p.dot(x, y, PALM[max(3, min(6, int(6.0 - shade)))] if t < 1 - burnt else DRY[2])
        im = np.array(p.im)
        on = np.pad(im[..., 3] > 0, 1)
        rim = (on[:-2, 1:-1] | on[2:, 1:-1] | on[1:-1, :-2] | on[1:-1, 2:]) & ~on[1:-1, 1:-1]
        im[rim] = (*rgb(PALM[0]), 255)
        o.alpha_composite(Image.fromarray(im, 'RGBA'))
    L, j = 47 * big, lambda d: d + r.uniform(-7, 7)
    for t, long, shade in ((90, 0.70, 1.4), (66, 0.84, 1.1), (114, 0.84, 1.1), (42, 0.94, 0.8), (138, 0.94, 0.8)):      # those behind rise, and one sees them over the others
        leaf(j(t), L * long, shade, up=0.74, bow=1.06)
    o.alpha_composite(wood.seal('#4a3430').im)
    for t, long, shade, dry in ((17, 1.05, 0.5, 0.0), (163, 1.05, 0.5, 0.0), (-9, 1.0, 0.1, 0.12), (189, 1.0, 0.1, 0.12)):
        leaf(j(t), L * long * r.uniform(0.95, 1.05), shade, burnt=dry * (r.random() < 0.7))
    nuts = Pad(w, h)
    for dx, dy in ((-6, 8), (6, 9), (0, 12), (-3, 14))[: 3 + seed % 2]:
        for rr, c in ((4.4, '#3e2620'), (3.5, '#7a4c2e')):
            nuts.disc(cx + dx * big, cy + dy * big, rr * big, rr * 1.05 * big, c)
        nuts.disc(cx + dx * big - 1, cy + dy * big - 1.2, 1.3, 1.3, '#b88450')
    o.alpha_composite(nuts.im)
    for t, long, shade, dry in ((-34, 0.94, 0, 0.16), (214, 0.94, 0, 0.16), (-62, 0.70, -0.2, 0.0), (242, 0.70, -0.2, 0.0)):
        leaf(j(t), L * long, shade, up=0.50, bow=1.16, burnt=dry * (r.random() < 0.8))
    heart = Pad(w, h)
    heart.disc(cx, cy - 1, 3.4 * big, 2.4 * big, PALM[1])
    heart.disc(cx - 0.6, cy - 2, 1.8 * big, 1.2 * big, PALM[3])
    o.alpha_composite(heart.im)
    return trim(o)


def olive(seed=0, big=1.0):
    """An olive tree: as broad as it is high, its trunk wrung like a cloth, its leaves silver."""
    w, h = 96, 104
    s = big
    r = np.random.default_rng(seed + 20)
    a = np.zeros((h, w, 4), np.uint8)
    R = [rgb(c) for c in ('#3a2c2c', '#64524a', '#8a7666', '#ac9a84', '#ccbda4')]
    cx, y0, n = 48, h - 6, int(40 * s)
    for i in range(n * 2):
        t = i / (n * 2)
        x = cx + 5 * s * math.sin(t * 3.4 + seed) * (t > 0.05)
        half = (6.2 - 2.4 * math.sin(t * math.pi) + 4.5 * max(0, 1 - t / 0.16)) * s
        for d in range(-int(half + 1), int(half + 2)):
            if abs(d) <= half:
                u = d / half
                k = (3 if u < -0.2 else 2 if u < 0.45 else 1) + (1 if math.sin(u * 5 + t * 16) > 0.72 else -1 if math.sin(u * 5 + t * 16) < -0.66 else 0)
                a[int(y0 - t * n), int(x + d)] = (*R[max(0, min(4, k))], 255)
    F.rim(a, R[0])
    y = h - 6 - 54 * s
    balls = [(cx - 2, y - 13 * s, 20 * s, 12 * s), (cx - 20 * s, y - 1 * s + r.uniform(-3, 3), 15 * s, 11 * s), (cx + 20 * s, y - 2 * s + r.uniform(-3, 3), 15 * s, 11 * s), (cx - 9 * s, y + 9 * s, 16 * s, 10 * s), (cx + 11 * s, y + 9 * s, 15 * s, 10 * s), (cx, y, 20 * s, 12 * s)]
    return F.over(a, F.crown(w, h, balls, OLIVE, seed + 31, 3.2))


def cypress(seed=0, tall=1.0):
    """A cypress: a flame that doesn't flicker."""
    w, h = 44, int(104 * tall) + 8
    balls = []
    for i in range(7):
        t = i / 6
        balls.append((22 + math.sin(i * 2.1 + seed) * 1.2, 12 + (h - 34) * t, 4.5 + 9 * math.sin(math.pi * (0.10 + 0.74 * t)), 11 * tall))
    return F.over(F.trunk(w, h, 22, h - 24, h - 6, 6, seed), F.crown(w, h, balls[::-1], SPIRE, seed + 7, 3.0))


def bougain(seed=0, big=1.0):
    """Bougainvillea that nobody has tied up: a cushion of it, more flower than leaf."""
    c = PINK[seed % 2]
    ramp = ['#4e1636', c[0], c[0], c[1], c[2], c[3], '#fff0f4'] if seed % 2 == 0 else ['#5a2018', c[0], c[0], c[1], c[2], c[3], '#fff2e0']
    w, h, s = 64, 52, big
    balls = [(32, 18, 16 * s, 11 * s), (18, 28, 12 * s, 9 * s), (46, 27, 12 * s, 9 * s), (32, 32, 17 * s, 11 * s)]
    green = F.crown(w, h, [(32, 34, 24 * s, 12 * s)], F.LEAF, seed)
    o = Image.fromarray(green, 'RGBA').copy()
    o.alpha_composite(Image.fromarray(F.crown(w, h, balls, ramp, seed + 3, 3.1), 'RGBA'))
    p = Pad(w, h)
    p.im = o
    r = np.random.default_rng(seed + 9)
    for _ in range(26):                                                                          # leaves that look out between
        x, y = int(r.uniform(12, 52)), int(r.uniform(12, 42))
        if o.getpixel((x, y))[3]:
            p.dot(x, y, F.LEAF[3])
            p.dot(x + 1, y, F.LEAF[4])
    return trim(p.im)


def agave(seed=0, big=1.0):
    """An agave: a star of thick leaves, each with a spine at its tip. One looks right down into it."""
    r = np.random.default_rng(seed + 40)
    w, h = 64, 46
    p = Pad(w, h)
    cx, cy = 32, 28
    rows = [(k * 36 + r.uniform(-7, 7), 26 * big * r.uniform(0.92, 1.05), 0) for k in range(10)] + [(k * 51 + 20 + r.uniform(-6, 6), 17 * big, 1) for k in range(7)]
    for turn, long, inner in sorted(rows, key=lambda q: (q[2], -math.sin(math.radians(q[0])))):
        a = math.radians(turn)
        c, s = math.cos(a), math.sin(a)
        rise = 0.30 if not inner else 0.85
        for pass_ in (0, 1):
            for i in range(int(long * 2) + 1):
                t = i / (long * 2)
                x, y = cx + c * long * t, cy - s * long * t * SLANT - long * rise * t + long * 0.16 * t * t
                half = (3.9 - inner * 0.7) * big * (1 - t ** 1.7) * (0.72 + 0.5 * t)
                n = -s, c * 0.62
                for j in range(-int(half * 2) - 1, int(half * 2) + 2):
                    v = j / 2
                    if abs(v) <= half + (1 - pass_):
                        u = v / max(0.5, half)
                        k = 0 if not pass_ else 2 + inner + (1 if u * (n[0] + 0.4) > 0.25 else 0) - (1 if u * (n[0] + 0.4) < -0.45 else 0) - (t < 0.22)
                        p.dot(x + n[0] * v, y - n[1] * v, AGAVE[max(0, min(4, k))])
            if pass_:
                p.dot(cx + c * long, cy - s * long * SLANT - long * rise + long * 0.16, '#f0e4b0')
    return trim(p.im)


def prickly(seed=0):
    """A prickly pear: one pad has grown out of the other, and on the uppermost sit the fruits."""
    r = np.random.default_rng(seed + 60)
    p = Pad(56, 58)

    def pad(x, y, rx, ry, tilt, shade=0):
        for g in (1, 0):
            for yy in range(int(y - ry - 3), int(y + ry + 4)):
                for xx in range(int(x - rx - 4), int(x + rx + 5)):
                    u, v = (xx - x) * math.cos(tilt) + (yy - y) * math.sin(tilt), -(xx - x) * math.sin(tilt) + (yy - y) * math.cos(tilt)
                    d = math.hypot(u / (rx + g), v / (ry + g))
                    if d < 1:
                        l = -0.5 * u / rx - 0.8 * v / ry
                        k = 0 if g else 3 if l > 0.42 else 2 if l > -0.4 else 1
                        if not g and d < 0.84 and (xx * 2 + yy) % 7 == 0 and yy % 4 == 0:
                            p.dot(xx, yy, PEAR[4])
                        else:
                            p.dot(xx, yy, PEAR[max(0, k - (shade if k else 0))])
    pads = [(27, 44, 8.5, 10, 0.1), (16, 31, 7.5, 9.5, -0.5), (37, 30, 8, 10, 0.45), (27, 24, 7, 9, 0.0), (11, 17, 5.6, 7.4, -0.3), (42, 14, 6, 8, 0.25)][: 6 if seed % 3 else 4]
    for i, (x, y, rx, ry, t) in enumerate(pads):
        pad(x, y, rx, ry, t + r.uniform(-0.1, 0.1), 0)
    for x, y in ((8, 9), (14, 9), (38, 6), (45, 6), (24, 15), (31, 15)) if len(pads) > 4 else ((12, 21), (18, 21), (35, 20), (41, 21), (26, 14)):
        p.disc(x, y, 2.3, 2.9, '#7c1c3c')
        p.disc(x, y, 1.5, 2.1, ('#e0486a', '#f09a3c')[seed % 2])
        p.dot(x - 1, y - 1, '#ffd0b0')
    return trim(p.im)


def vine(seed=0):
    """A vine as they grow it where the wind would tear down any other: wound into a nest on the sand, and the grapes lie in it out of the wind."""
    r = np.random.default_rng(seed + 80)
    p = Pad(40, 30)
    p.disc(20, 17, 13, 7.5, '#9c8258')
    leaves = []
    for i in range(30):
        t = i * math.tau / 30 + r.uniform(-0.1, 0.1)
        q = r.uniform(0.78, 1.06)
        leaves.append((20 + 15 * q * math.cos(t), 15 + 8.4 * q * math.sin(t) - r.uniform(0, 3), math.sin(t)))
    leaves.sort(key=lambda q: q[2])
    for k, (x, y, s) in enumerate(leaves):
        if k == 15:                                                                              # what lies in it, before the near half closes round it
            for gx, gy in ((15, 15), (18, 17), (21, 15), (24, 17), (20, 13), (16, 18), (23, 14)):
                p.disc(gx, gy, 1.9, 1.9, '#3c2450')
                p.disc(gx - 0.3, gy - 0.4, 1.2, 1.2, '#7c4c98')
                p.dot(gx - 1, gy - 1, '#d0a8e0')
        c = ('#2f5a34', '#4f8440', '#7cab50', '#b0cc6c')
        p.disc(x, y + 1, 3.2, 2.6, '#2a4a30')
        p.disc(x, y, 2.7, 2.1, c[1 + (hash_(k, seed) > 0.45)])
        p.disc(x - 0.8, y - 0.8, 1.3, 0.9, c[3 if s < 0.4 else 2])
    return trim(p.im)


# ---- in the town

def gateway(seed=0, wide=112):
    """The town's gate: a wall with one great arch, and over it three little ones with the bells that ring for a boat that has come home. One walks through under it."""
    h = Isle(seed)
    U, V = h.U, h.V
    half, out, deep = wide / 2, wide / 2 + 20, 15
    zf = V
    top = np.where(np.abs(U) < 15, 152 + 9 * np.sqrt(np.clip(1 - (U / 15) ** 2, 0, 1)), np.where(np.abs(U) < 36, 128, np.where(np.abs(U) < half + 4, 102, 92)))
    hole = (np.abs(U) < half) & ((zf < 50) | ((U / half) ** 2 + ((zf - 50) / 34) ** 2 < 1)) & (zf > -1)
    small = lambda x, lo, hi, r: (np.abs(U - x) < r) & (zf > lo) & ((zf < hi - r) | ((U - x) ** 2 + (zf - hi + r) ** 2 < r * r))
    bells = ((-21, 108, 126, 6.5), (21, 108, 126, 6.5), (0, 130, 150, 7))
    holes = hole.copy()
    for b in bells:
        holes |= small(*b)
    body = (np.abs(U) < out) & (zf > 0) & (zf < top) & ~holes
    inner = hole & ~np.roll(hole, -int(0), 0)
    yb = V - SLANT * deep                                                                       # the inside of the arch: the underside of its bow and the western cheek are not seen, the floor is the road
    h._put(body, h._lime(-out, out, 7), 0, 'w')
    wall = h.now
    y = (V - top) / SLANT
    h._put((np.abs(U) < out) & (y > 0) & (y < deep), LIME[5], y, 'f')
    h._put(body & (top - zf < 1.6), LIME[5], -0.1)
    ring = (np.abs(U) < half + 6) & ((zf < 50) | ((U / (half + 6)) ** 2 + ((zf - 50) / 40) ** 2 < 1)) & body & (zf > 46)
    h._put(ring, LIME[5], -0.1)
    h._put(ring & ((U / (half + 4.6)) ** 2 + ((zf - 50) / 38.4) ** 2 > 1), SEA[3], -0.15)
    for x, lo, hi, r in bells:
        yy = (V - lo) / SLANT
        h._put((np.abs(U - x) < r) & (yy > 0) & (yy < deep), LIME[4], yy, 'f')
        u, v = U - x, V - SLANT * 5 - hi + 3
        shape = (v < 0) & (v > -14) & (np.abs(u) < np.where(v > -3, 2.0, np.where(v > -11, 3.0 + (-v - 3) * 0.2, 4.8)))
        h._put(shape, '#c08a38', 5, 's')
        h._put(shape & (u < -1), '#f2c85c', 4.9)
        h._put(shape & (u > 1.8), '#7a4c20', 4.9)
    for s in (-1, 1):                                                                           # a seat at the foot of either side
        h.solid(s * (half + 10) - 11, s * (half + 10) + 11, -9, 0, 0, 10, LIME[3], LIME[5], LIME[5])
    h.now = wall
    h.at(0).climber(out - 3, 0, 0, 92, 6.5, seed + 3)
    return made(h)


def lamp(seed=0):
    """A lamp of the town: a white post, and on it a lantern in a blue frame."""
    h = Isle(seed)
    h.solid(-7, 7, 0, 12, 0, 5, LIME[2], LIME[4], LIME[5])
    h.solid(-4.5, 4.5, 2, 10, 5, 36, LIME[3], LIME[5])
    h._put((h.U > -4.5) & (h.U < -2.5) & (h.V - S_(2) > 5) & (h.V - S_(2) < 36), LIME[5], 1.9)
    h._put((h.U > 2.5) & (h.U < 4.5) & (h.V - S_(2) > 5) & (h.V - S_(2) < 36), LIME[2], 1.9)
    h.solid(-6.5, 6.5, 0, 12, 36, 39, LIME[3], LIME[5], LIME[5])
    h.solid(-5, 5, 1, 10, 39, 52, SEA[1], SEA[2])
    v = h.V - S_(1)
    for a, b in ((-4, -0.5), (0.5, 4)):
        h._put((h.U > a) & (h.U < b) & (v > 40.5) & (v < 50.5), GLOW[0], 0.9)
        h._put((h.U > a + 1) & (h.U < b - 1) & (v > 42) & (v < 48), GLOW[1], 0.85)
    for i in range(5):
        h.solid(-7 + i * 1.4, 7 - i * 1.4, -1 + i * 1.3, 12 - i * 1.3, 52 + i * 1.5, 54 + i * 1.5, SEA[2], SEA[3] if i < 4 else SEA[4])
    return made(h)


S_ = lambda y: SLANT * y


def jars(seed=0, n=3):
    """Jars for oil and water, as high as a child."""
    h = Isle(seed)
    for x, y, high, plant in (((-11, 9, 20, 0), (4, 0, 17, 0), (17, 7, 14, 1)) if n == 3 else ((-7, 4, 18, 0), (8, 0, 15, 0)) if n == 2 else ((0, 0, 15, 1 + seed % 3),)):
        big_jar(h, x, y, high, plant, (CLAY, ('#9a7a5c', '#c8a67e', '#eacfa4'), CLAY)[(seed + int(x)) % 3])
    return made(h)


def big_jar(h, x, y, high, plant, c):
    wall = h.now
    belly = high * 0.40
    for i in range(high * 2 + 1):
        t = i / (high * 2)
        half = belly * (0.56 + 0.52 * math.sin(math.pi * min(1, t * 1.05 + 0.08)) ** 0.9) - (t > 0.86) * 1.0
        v = h.V - S_(y) - high * t + S_(1) * half * 0.6 * np.sqrt(np.clip(1 - (h.U - x) ** 2 / half ** 2, 0, 1))
        m = (abs(h.U - x) < half) & (abs(v) < 0.8)
        h._put(m, c[1], y - 0.4, 's' if i == 0 else None)
        h._put(m & (h.U < x - half * 0.30), c[2], y - 0.45)
        h._put(m & (h.U > x + half * 0.52), c[0], y - 0.45)
        if 0.52 < t < 0.60:
            h._put(m, c[2] if t < 0.56 else c[0], y - 0.46)
    u, v = h.U - x, h.V - S_(y + 2) - high - 1
    rim = belly * 0.72
    h._put((u / rim) ** 2 + (v / (rim * 0.5)) ** 2 < 1, c[2], y - 0.5)
    h._put((u / (rim - 1.6)) ** 2 + (v / (rim * 0.5 - 1)) ** 2 < 1, '#45282a', y - 0.55)
    if plant:
        for i in range(6):
            h.bloom(x + (i - 2.5) * 2.8, y - 0.6 - i % 2 * 0.1, high + 5 + (i % 3) * 3, 4.6, plant * 7 + i, PINK[plant % 3])
    h.now = wall


def parasol(seed=0, c=None):
    """A table in the shade: of the parasol one sees all of its cloth, and under its edge the table and two chairs."""
    h = Isle(seed)
    a, b = c or ((SEA[2], LIME[5]), ('#d8a430', LIME[5]), ('#c2453c', LIME[5]))[seed % 3]
    lo = lambda q, k: np.clip(np.array(rgb(q), float) * k, 0, 255)
    yc, R, z, high = 16, 33, 42, 17
    for x in (-21, 21):                                                                         # the chairs: blue, with seats of straw
        h.solid(x - 6, x + 6, yc - 6, yc + 5, 9, 12, TIMBER[3], '#e8cc88')
        for dx in (-5, 4):
            h.solid(x + dx, x + dx + 2, yc - 6, yc - 4, 0, 9, SEA[1], SEA[2])
        s = 1 if x > 0 else -1
        h.solid(x + s * 6 - 1.5, x + s * 6 + 1.5, yc - 6, yc + 5, 9, 27, SEA[2], SEA[3])
    h.round_wall(0, 2, yc, 0, 20, 'plaster', LIME[3])
    y = (h.V - 21) / SLANT
    d = np.hypot(h.U, y - yc)
    h._put((abs(h.U) < 15) & (abs(h.V - 20 - S_(yc) + S_(1) * np.sqrt(np.clip(225 - h.U ** 2, 0, None))) < 1.6), LIME[2], yc - 15, 's')
    h._put(d < 15, LIME[4], y, 'f')
    h._put(d < 13.6, LIME[5], y - 0.05)
    for x, y0, col in ((-6, yc - 3, '#c07448'), (6, yc - 1, SEA[3]), (1, yc - 8, '#e8cc88')):
        h._put(np.hypot(h.U - x, (h.V - 23 - S_(y0)) * 1.3) < 2.6, col, y0 - 4, 's')
    h._put((abs(h.U) < 1.2) & (h.V > S_(yc) + 21) & (h.V < S_(yc) + z + high), TIMBER[2], yc - 1, 's')

    def cloth(u, zz, up, turn):
        n = np.floor(turn / (2 * np.pi) * 12)
        f = np.mod(turn / (2 * np.pi) * 12, 1)
        light = np.where(u < -0.3, 1.0, np.where(u > 0.45, 0.80, 0.92)) * np.where(f < 0.08, 0.84, 1.0)
        col = np.where((n % 2 == 0)[..., None], np.array(rgb(a), float), np.array(rgb(b), float))
        return np.clip(col * light[..., None], 0, 255)
    prof = lambda zs: (R + 1) * np.clip(1 - (zs - z) / high, 0, 1) ** 0.94 + 0.6
    h.turned(0, yc, prof, z, z + high, cloth, 'r', False)
    for i in range(24):                                                                         # its hem, in scallops
        t = math.pi * (i + 0.5) / 24
        x, y0 = R * math.cos(t), yc - R * math.sin(t)
        n = int((math.pi * 2 - t) / (2 * math.pi) * 12) % 2
        h._put((np.hypot(h.U - x, (h.V - S_(y0) - z + 1) * 0.9) < 3.0) & (h.V - S_(y0) - z < 0.5), lo((a, b)[n == 1] if False else (a if int(t / (2 * math.pi) * 12) % 2 == 0 else b), 0.82) * np.ones((H, W, 1)), y0 - 0.5)
    h._put(np.hypot(h.U, h.V - S_(yc) - z - high - 2) < 2.2, '#f2c85c', yc - 2, 's')
    return made(h)


def seat(seed=0, way='down', wide=40):
    """A seat that is walled and whitewashed like everything else, with a blue rug on it. `way`: where who sits there looks."""
    h = Isle(seed)
    rug = ((SEA[2], SEA[3]), ('#c2453c', '#e0705c'), ('#d8a430', '#f4cf6a'))[seed % 3]
    a, b = -wide / 2, wide / 2
    if way in ('down', 'up'):
        if way == 'down':
            h.solid(a, b, 11, 17, 0, 23, LIME[3], LIME[5], LIME[5])
        h.solid(a, b, 0, 11, 0, 11, LIME[2], LIME[4], LIME[5])
        h.solid(a + 5, b - 5, 0, 11, 10, 12.5, rug[0], rug[1])
        on = ((h.V - 12.5) / SLANT > 0) & ((h.V - 12.5) / SLANT < 11)
        for x in (a + 8, b - 8):
            h._put((abs(h.U - x) < 1.1) & on, LIME[5], -0.3)
        if way == 'up':
            h.solid(a, b, -6, 0, 0, 22, LIME[3], LIME[5], LIME[5])
            v = h.V - S_(-6)
            cloth = (abs(h.U) < wide / 2 - 6) & (v > 7)
            h._put(cloth & (v <= 22), rug[0], -6.1)
            h._put(cloth & (v > 22) & ((h.V - 22) / SLANT < 0), rug[1], -6.1)
            h._put(cloth & (v <= 22) & (abs(abs(h.U) - wide / 2 + 9) < 1.1), LIME[5], -6.2)
    else:
        s = 1 if way == 'right' else -1
        h.solid(-9, 9, 0, 30, 0, 11, LIME[2], LIME[4], LIME[5])
        h.solid(-7, 7, 3, 27, 10, 12.5, rug[0], rug[1])
        h.solid(-9 if s > 0 else 4, -4 if s > 0 else 9, 0, 30, 0, 22, LIME[3], LIME[5], LIME[5])
    return made(h)


def well(seed=0):
    """The well: a ring of stone under lime, blue posts with a roof of boards over it, a bucket on its edge."""
    h = Isle(seed)
    yc, r = 20, 19
    h.round_wall(0, r, yc, 0, 17, 'plaster')
    y = (h.V - 17) / SLANT
    d = np.hypot(h.U, y - yc)
    h._put(d < r, LIME[5], y, 'f')
    h._put(d < r - 5, '#22405c', y - 0.05)
    h._put((d < r - 5) & (y > yc + 3), '#16283e', y - 0.06)
    h._put((d < r - 6) & (np.hypot(h.U + 4, y - yc + 5) < 5), '#5aa0cc', y - 0.07)
    for x in (-17, 17):
        h.solid(x - 2, x + 2, yc - 2, yc + 2, 0, 52, SEA[1], SEA[3])
    h.solid(-18, 18, yc - 1, yc + 2, 41, 44, TIMBER[2], TIMBER[3])
    h._put((abs(h.U) < 0.7) & (h.V > S_(yc) + 24) & (h.V < S_(yc) + 41), '#dcb67c', yc - 1.2)
    h.solid(-4, 4, yc - 4, yc + 2, 17, 25, TIMBER[2], TIMBER[1], TIMBER[4])
    for i in range(7):                                                                          # the roof: two slopes, its near one towards us
        t = i / 6
        h.solid(-25, 25, yc - 15 + t * 15, yc - 15 + t * 15 + 3, 50 + t * 9, 52 + t * 9, SEA[1], SEA[2] if i % 2 else SEA[3], SEA[4] if i == 6 else None)
    h.solid(-25, 25, yc, yc + 15, 50, 58, SEA[1], SEA[3])
    return made(h)


def column(seed=0):
    """In the middle of the square: three steps, a white column, and on it a ship of gold that sails for all who didn't come back. Their names stand on the steps, and there is room for more."""
    h = Isle(seed)
    yc = 34
    for i, r in enumerate((38, 31, 24)):
        h.round_wall(0, r, yc, i * 6, 6, 'plaster', LIME[4])
    z = h.V - S_(yc - np.sqrt(np.clip(38 ** 2 - h.U ** 2, 0, None)))
    for row in (2.0, 4.0):                                                                       # names
        h._put((abs(h.U) < 31) & (abs(z - row) < 0.6) & (_hash(h.X // 2, int(row), 3) > 0.34), LIME[1], yc - 38.2)
    h.solid(-12, 12, yc - 11, yc + 11, 18, 31, LIME[3], LIME[4], LIME[5])
    h._put((abs(h.U) < 8) & (h.V - S_(yc - 11) > 20) & (h.V - S_(yc - 11) < 29), '#b0762c', yc - 11.2)
    for q in (22, 24, 26):
        h._put((abs(h.U) < 6) & (abs(h.V - S_(yc - 11) - q - 0.5) < 0.6) & (_hash(h.X // 2, q, 5) > 0.3), '#f2d078', yc - 11.3)
    h.round_wall(0, 6.5, yc, 31, 52, 'plaster')
    z = h.V - S_(yc - np.sqrt(np.clip(6.5 ** 2 - h.U ** 2, 0, None)))
    for u in (-3.5, 0, 3.5):
        h._put((abs(h.U - u) < 0.7) & (z > 33) & (z < 82) & (abs(h.U) < 6), LIME[1], yc - 6.8)
    h.round_wall(0, 10, yc, 83, 5, 'plaster')
    zz = h.V - S_(yc) - 88                                                                       # the ship
    hull = (zz > 0) & (zz < 9) & (abs(h.U) < 9 + zz * 0.9) & (abs(h.U) ** 2 / 300 + (zz - 9) ** 2 / 90 < 1)
    h._put(hull, '#c08a38', yc - 9, 's')
    h._put(hull & (zz > 6.5), '#fff0a8', yc - 9.1)
    h._put(hull & (h.U < -3) & (zz < 6.5), '#f2c85c', yc - 9.1)
    h._put((abs(h.U) < 1) & (zz >= 9) & (zz < 35), '#8a5a24', yc - 9)
    sail = (zz > 11) & (zz < 32) & (h.U > 1) & (h.U < 1 + (32 - zz) * 0.62)
    h._put(sail, '#f2c85c', yc - 9)
    h._put(sail & (h.U < 1 + (32 - zz) * 0.24), '#fff0a8', yc - 9.1)
    jib = (zz > 11) & (zz < 28) & (h.U < -1) & (h.U > -1 - (28 - zz) * 0.55)
    h._put(jib, '#e0ac48', yc - 9)
    return made(h)


def stall(kind='fish', seed=0, wide=76):
    """A stall on the quay: a counter of masonry, four posts, and a cloth over them that falls towards us; on the counter one looks down."""
    h = Isle(seed)
    a, b = -wide / 2, wide / 2
    c = {'fish': SEA, 'fruit': ['#5c1c24', '#8a2c34', '#c2453c', '#e0705c', '#f4a890', '#fff'], 'sponge': ['#5c4410', '#8a6a18', '#d8a430', '#f4cf6a', '#fbe6a8', '#fff']}[kind]
    for x in (a + 2, b - 2):
        h.solid(x - 1.6, x + 1.6, 26, 29, 0, 55, TIMBER[1], TIMBER[3])
    h.solid(a, b, 2, 20, 0, 18, LIME[3], LIME[4], LIME[5])
    z = h.V - S_(2)
    for x in range(int(a) + 6, int(b) - 4, 10):                                                   # blue tiles along it
        h._put((abs(h.U - x - 2) + abs(z - 9) < 4.6), c[2], 1.9)
        h._put((abs(h.U - x - 2) + abs(z - 9) < 1.8), LIME[5], 1.85)
    y = (h.V - 18) / SLANT
    top = (h.U > a + 3) & (h.U < b - 3) & (y > 3.5) & (y < 18.5)
    if kind == 'fish':
        h._put(top, '#d6ecf2', y - 0.05)
        h._put(top & (_hash(h.X // 2, h.Y, 3) > 0.7), '#ffffff', y - 0.06)
        for i in range(9):
            x, yy = a + 9 + (i % 5) * 13 + (i // 5) * 6, 7 + (i // 5) * 7
            lo, mi, hi = (('#3c5c7c', '#6c9ab8', '#c4dce4'), ('#8a3c3c', '#d07868', '#f4c0a8'), ('#4a5a5c', '#8ca094', '#dce4d4'))[(i * 2 + seed) % 3]
            u, v = h.U - x, h.V - 18 - S_(yy) - 1.5
            body = (u / 5) ** 2 + (v / 2.2) ** 2 < 1
            h._put(body | ((u > 4) & (u < 7.5) & (abs(v) < (u - 3.6) * 0.7)), lo, yy - 1)
            h._put((u / 4) ** 2 + ((v - 0.3) / 1.4) ** 2 < 1, mi, yy - 1.1)
            h._put((u / 3) ** 2 + ((v - 1) / 0.7) ** 2 < 1, hi, yy - 1.2)
    else:
        for i in range(4):                                                                     # baskets, heaped
            x = a + 12 + i * (wide - 24) / 3
            col = {'fruit': (('#c8642c', '#f09a3c', '#ffd078'), ('#6a8a2c', '#a4c24c', '#dcea8c'), ('#8a2440', '#cc4a5c', '#f49a98'), ('#b0902c', '#ecd04c', '#fff4a8')), 'sponge': (('#b0803c', '#dcb060', '#f4d898'), ('#c89a80', '#ecc8b0', '#fbe8d8'), ('#a8703c', '#cc9858', '#ecc890'), ('#5c8c98', '#8cbcc4', '#c8e6e4'))}[kind][i]
            h._put(np.hypot((h.U - x) / 7.6, (h.V - 18 - S_(11)) / 4.6) < 1, '#7e4e2c', 7, 's')
            h._put(np.hypot((h.U - x) / 6.6, (h.V - 19 - S_(11)) / 3.8) < 1, '#c48c46', 6.9)
            for j in range(9):
                t = j * 2.4
                px, pz = x + 4.2 * math.sqrt(j / 9) * math.cos(t), 21 + S_(11) + 2.2 * math.sqrt(j / 9) * math.sin(t) + 1.5 * (1 - j / 9)
                h._put(np.hypot(h.U - px, h.V - pz) < 2.3, col[0], 6.8 - 0.01 * (9 - j))
                h._put(np.hypot(h.U - px + 0.4, h.V - pz - 0.5) < 1.6, col[1], 6.75 - 0.01 * (9 - j))
                h._put(np.hypot(h.U - px + 0.9, h.V - pz - 1) < 0.7, col[2], 6.7 - 0.01 * (9 - j))
    for x in (a + 2, b - 2):
        h.solid(x - 1.6, x + 1.6, 0, 3, 0, 40, TIMBER[2], TIMBER[3])
    zf = lambda u, ys: 46 + (ys - 0) * 0.62 - 2.2 * np.sin(np.clip((ys + 4) / 34, 0, 1) * np.pi)
    stripe = lambda u, y: np.array([rgb(c[2]), rgb(LIME[5])], float)[(np.floor((u + 400) / 9) % 2).astype(int)] * np.where(np.mod(u + 400, 9) < 1, 0.90, 1.0)[..., None]
    h.surface(zf, a - 5, b + 5, -6, 30, stripe, roof=False, kind='r')
    lip = h.V - S_(-6) - zf(0, np.array([-6.0]))[0]
    m = (h.U > a - 5) & (h.U < b + 5) & (lip < 0.5) & (lip > -5 - 1.6 * np.abs(np.sin((h.U + 400) * np.pi / 9)))
    h._put(m, np.where((np.floor((h.U + 400) / 9) % 2 == 0)[..., None], np.array(rgb(c[1]), float), np.array(rgb(LIME[3]), float)), -6.2)
    return made(h)


def crates(seed=0, n=2):
    """What came in this morning: shallow boxes of fish on ice, one looks into them."""
    h = Isle(seed)
    for x, y, z in ((-13, 0, 0), (13, 3, 0), (0, 5, 9))[: n if n < 3 else 3]:
        h.solid(x - 12, x + 12, y, y + 17, z, z + 9, TIMBER[3], TIMBER[4], TIMBER[4])
        for q in (4.5,):
            h._put((h.U > x - 12) & (h.U < x + 12) & (abs(h.V - S_(y) - z - q) < 0.6), TIMBER[1], y - 0.1)
        yy = (h.V - z - 9) / SLANT
        inside = (h.U > x - 10) & (h.U < x + 10) & (yy > y + 2) & (yy < y + 15)
        h._put(inside, '#d6ecf2', yy - 0.05)
        h._put(inside & (yy > y + 12.5), '#8ab0c4', yy - 0.06)
        for i in range(4):
            px, py = x - 5 + (i % 2) * 9 + (i // 2) * 2, y + 5 + (i // 2) * 5.5
            lo, mi, hi = (('#3c5c7c', '#6c9ab8', '#c4dce4'), ('#8a3c3c', '#d07868', '#f4c0a8'))[(i + seed + int(z)) % 2]
            u, v = h.U - px, h.V - z - 9 - S_(py) - 1
            h._put(inside & (((u / 4.4) ** 2 + (v / 1.9) ** 2 < 1) | (u > 3) & (u < 6) & (abs(v) < (u - 2.6) * 0.7)), lo, py - 2)
            h._put(inside & ((u / 3.4) ** 2 + ((v - 0.2) / 1.1) ** 2 < 1), mi, py - 2.1)
            h._put(inside & ((u / 2.4) ** 2 + ((v - 0.8) / 0.6) ** 2 < 1), hi, py - 2.2)
    return made(h)


def net(seed=0):
    """A net laid out in the sun, its corks round it, and the needle that somebody has put down."""
    r = np.random.default_rng(seed + 5)
    p = Pad(62, 30)
    cx, cy = 31, 16
    for k, (rx, ry, c) in enumerate(((27, 11, '#8a8a70'), (25.5, 9.8, '#b4b292'))):
        for y in range(30):
            for x in range(62):
                a = math.atan2((y - cy) / ry, (x - cx) / rx)
                d = math.hypot((x - cx) / rx, (y - cy) / ry) / (1 + 0.12 * math.sin(a * 5 + seed) + 0.07 * math.sin(a * 9 + 1))
                if d < 1:
                    if k and ((x + y * 2) % 7 in (0,) or (x - y * 2) % 7 in (0,)):
                        p.dot(x, y, '#e2e0c2')
                    else:
                        p.dot(x, y, c)
    for i in range(7):
        t = i * math.tau / 7 + 0.3
        x, y = cx + 25 * math.cos(t) * (1 + 0.1 * math.sin(t * 5)), cy + 10 * math.sin(t)
        p.disc(x, y, 2.5, 2.1, '#8a3c24')
        p.disc(x - 0.3, y - 0.5, 1.7, 1.3, '#e07a48')
        p.dot(x - 1, y - 1, '#ffc8a0')
    return trim(p.seal('#7c785e').im)


def bollard(seed=0):
    """What a boat is tied to: short, round, of iron, painted blue, its head white."""
    h = Isle(seed).round_wall(0, 5.5, 6, 0, 3, 'plaster', LIME[4])
    h.round_wall(0, 4, 6, 3, 9, 'plaster', SEA[3])
    z = h.V - S_(6 - np.sqrt(np.clip(16 - h.U ** 2, 0, None)))
    m = (abs(h.U) < 4) & (z > 3) & (z < 12)
    h._put(m, SEA[2], 1.9)
    h._put(m & (h.U < -1), SEA[3], 1.8)
    h._put(m & (h.U > 2), SEA[1], 1.8)
    h.round_wall(0, 5.5, 6, 12, 3, 'plaster', LIME[5])
    return made(h)


def rack(seed=0):
    """Split cod on a frame of poles, two rows of it, one behind the other: in a week they are as hard as the poles."""
    h = Isle(seed)
    half_at = lambda t: np.interp(t, [0, 2, 5, 9, 14, 17, 19, 21], [2.8, 1.2, 1.0, 2.6, 3.3, 2.7, 1.7, 0])
    for y in (20, 0):
        for x in (-39, 39):
            h.solid(x - 2, x + 2, y, y + 3, 0, 41, TIMBER[1], TIMBER[3])
            h._put((h.U > x - 2) & (h.U < x - 0.5) & (h.V > S_(y)) & (h.V < S_(y) + 41), TIMBER[2], y - 0.05)
        h.solid(-43, 43, y, y + 3, 37, 41, TIMBER[2], TIMBER[3], TIMBER[4])
        for i in range(9):
            x, t = -32 + i * 8, 38 - (h.V - S_(y))
            lo, mi, hi = (('#8a7048', '#cdb07c', '#f0dcb0'), ('#8a6a50', '#c8a080', '#ecd0b0'))[(i + seed + (y > 0)) % 2]
            u, w = h.U - x, half_at(t)
            m = (t > -1) & (t < 21) & (np.abs(u) < w)
            h._put(m, mi, y - 0.4, 's' if i == 0 else None)
            h._put(m & (u < -w * 0.35), hi, y - 0.45)
            h._put(m & ((u > w * 0.5) | (np.abs(u) < 0.5) & (t > 6)), lo, y - 0.46)
    for x in (-39, 39):                                                                       # what holds the two together
        h.solid(x - 1.5, x + 1.5, 2, 21, 36, 39, TIMBER[2], TIMBER[4])
    return made(h)


def rope(seed=0):
    """A coil of rope: one looks into it from above."""
    p = Pad(30, 20)
    for i, (r, c) in enumerate(((12, '#7a5632'), (11, '#d8b078'), (9, '#8a6238'), (8, '#ecca94'), (6, '#8a6238'), (5, '#d8b078'), (3, '#5c3c28'))):
        p.disc(15, 12 - i * 0.55, r, r * 0.52, c)
    for k in range(14):
        t = k * math.tau / 14
        p.dot(15 + 10 * math.cos(t), 11 + 5 * math.sin(t), '#8a6238')
    p.line(25, 13, 29, 17, '#d8b078', 2)
    return trim(p.seal('#6e4c30').im)


def driftwood(seed=0):
    """A trunk that the sea has peeled: silver, round, its broken end towards us."""
    r = np.random.default_rng(seed + 30)
    p = Pad(64, 30)
    x0, y0, x1, y1 = 6, 20 - r.uniform(0, 4), 56, 11 + r.uniform(0, 5)
    C = ['#6c6468', '#968c86', '#b8ada0', '#d6ccba', '#eee6d4']

    def limb(x0, y0, x1, y1, w0, w1, bow=3.0):
        n = int(math.hypot(x1 - x0, y1 - y0) * 2)
        for i in range(n + 1):
            t = i / n
            x, y, half = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t - bow * math.sin(t * math.pi), w0 + (w1 - w0) * t
            for d in range(-int(half * 2) - 1, int(half * 2) + 2):
                v = d / 2
                if abs(v) <= half:
                    u = v / half
                    k = 4 if u < -0.45 else 3 if u < 0.05 else 2 if u < 0.55 else 1
                    if (int(x) * 3 + int(v * 2)) % 13 == 0:
                        k -= 1
                    p.dot(x, y + v, C[max(0, k)])
    limb(x0 + 20, y0 - 6, x0 + 30, y0 - 17, 2.4, 1.0, 1)
    limb(x0, y0, x1, y1, 5.4, 2.0)
    p.disc(x0, y0, 3.0, 5.2, C[1])
    p.disc(x0 - 0.3, y0, 2.0, 4.0, C[3])
    p.disc(x0 - 0.3, y0, 1.0, 2.0, C[1])
    return trim(p.seal('#57505a').im)


def shells(seed=0):
    """What the tide leaves: a shell, a starfish."""
    p = Pad(22, 14)
    r = np.random.default_rng(seed + 3)
    if seed % 3 != 1:
        c = (('#b87468', '#f2c8bc', '#fff0e6'), ('#9a8aa4', '#dcd4e4', '#ffffff'), ('#b08a4c', '#f0dcac', '#fff8e0'))[seed % 3]
        for k in range(9):
            t = math.pi * (k + 0.5) / 9
            p.line(7, 11, 7 + 5.6 * math.cos(t), 11 - 7 * math.sin(t), c[1 + k % 2], 1)
            p.dot(7 + 5.6 * math.cos(t), 11 - 7 * math.sin(t), c[0])
        p.box(5, 10, 9, 12, c[0])
    if seed % 3 != 0:
        x, y = 15, 8
        for k in range(5):
            t = k * math.tau / 5 - 1.5
            p.line(x, y, x + 5 * math.cos(t), y + 3.4 * math.sin(t), '#d8683c', 2)
            p.dot(x + 4 * math.cos(t), y + 2.8 * math.sin(t), '#ffb080')
        p.dot(x, y, '#ffb080')
    return trim(p.im)


# ---- in the merfolk's Court, which stands in the lagoon

GLASS = ('#3a4c86', '#5a7cc0', '#8cb0e4', '#dcecfc')                                              # a ball of glass (maps/coral.py, lit): cold blue, and at night it shines


def orbs(a):
    return np.any([(a[..., :3] == np.array(rgb(c))).all(-1) for c in GLASS], 0) & (a[..., 3] > 0)


orbs.cool = True


def orb_lamp(seed=0):
    """A lamp of the Court: a white stem out of the water, a shell on it, and in the shell a ball of glass."""
    from maps import coral as Co
    h = Isle(seed)
    h.round_wall(0, 6, 6, 0, 5, 'plaster', LIME[4])
    h.round_wall(0, 2.6, 6, 5, 30, 'plaster')
    c = (Co.TEAL, Co.CORAL, Co.AMBER)[seed % 3]
    for i in range(5):                                                                          # the cup: scallops that open upwards
        u = (i - 2) * 3.4
        v = h.V - S_(6) - 34
        h._put(np.hypot((h.U - u) / 2.6, (v - 2 + abs(i - 2) * 0.6) / 6.0) < 1, c[3 if i % 2 else 2], 2.0 - 0.01 * (2 - abs(i - 2)))
    h.orb(0, 4, 45, 7.5)
    return made(h)


def shellgate(seed=0, wide=92):
    """Through this one wades into the Court: an arch of white stone, a scallop over it, and on either side a ball of glass."""
    from maps import coral as Co
    h = Isle(seed)
    U, V = h.U, h.V
    half, out, deep = wide / 2, wide / 2 + 15, 13
    top = 62 + 30 * np.sqrt(np.clip(1 - (U / out) ** 2, 0, 1))
    hole = (np.abs(U) < half) & ((V < 42) | ((U / half) ** 2 + ((V - 42) / 32) ** 2 < 1)) & (V > -1)
    body = (np.abs(U) < out) & (V > 0) & (V < top) & ~hole
    h._put(body, h._lime(-out, out, 7), 0, 'w')
    wall = h.now
    y = (V - top) / SLANT
    h._put((np.abs(U) < out) & (y > 0) & (y < deep), LIME[5], y, 'f')
    ring = body & (np.abs(U) < half + 5) & ((V < 42) | ((U / (half + 5)) ** 2 + ((V - 42) / 37) ** 2 < 1)) & (V > 38)
    h._put(ring, Co.SHELL[3], -0.1)
    h._put(ring & (np.mod(np.arctan2(V - 42, U) * 9, 1) < 0.18), Co.SHELL[1], -0.15)
    d = np.hypot(U / 19, (V - 84) / 20)                                                         # the scallop
    a = np.arctan2(U, np.maximum(0.5, V - 78))
    q = np.mod(a * 3.6 + 0.5, 1) - 0.5
    fan = (d < 1) & (V > 80)
    tone = np.clip((3.0 - np.abs(q) * 3.2 - (d > 0.9) * 1.0 - (np.mod(d * 4, 1) < 0.14) * 0.6 + 0.5).astype(int), 0, 4)
    h._put(fan, np.array([rgb(c) for c in Co.CORAL], float)[tone], -1, 'r', True)
    h.pearl(0, -2, 82, 5)
    for s in (-1, 1):
        h.solid(s * (out - 7) - 6, s * (out - 7) + 6, 1, 11, 60, 72, LIME[3], LIME[5], LIME[5])
        h.orb(s * (out - 7), 5, 78, 6.5)
    return made(h)


def shellstall(kind='pearls', seed=0, wide=70):
    """A stall of the Court: under half a shell, and on white stone lies what the sea gives."""
    from maps import coral as Co
    h = Isle(seed)
    a, b = -wide / 2, wide / 2
    c = {'pearls': Co.CORAL, 'weed': Co.TEAL, 'glass': Co.AMBER}[kind]
    h.solid(a, b, 0, 20, 0, 17, LIME[3], LIME[4], LIME[5])
    for i in range(5):                                                                          # a row of scallops on its front
        x = a + 7 + i * (wide - 14) / 4
        d = np.hypot((h.U - x) / 5.4, (h.V - 5) / 7)
        q = np.mod(np.arctan2(h.U - x, np.maximum(0.5, h.V - 3)) * 2.2 + 0.5, 1) - 0.5
        h._put((d < 1) & (h.V > 5), np.array([rgb(t) for t in c], float)[np.clip((3.2 - np.abs(q) * 3.4).astype(int), 0, 4)], -0.1)
    y = (h.V - 17) / SLANT
    for i in range(6):
        x, yy = a + 9 + i * (wide - 18) / 5, 7 + i % 2 * 5
        u, v = h.U - x, h.V - 17 - S_(yy) - 2
        if kind == 'pearls':
            h._put(np.hypot(u / 5, v / 3) < 1, '#3c5c8c', yy - 1, 's')
            for dx, dz in ((-1.8, 0), (1.8, 0), (0, 1.4)):
                h._put(np.hypot(u - dx, v - dz - 1) < 1.5, '#f4f0e2', yy - 1.2)
                h._put(np.hypot(u - dx + 0.5, v - dz - 1.5) < 0.7, '#ffffff', yy - 1.3)
        elif kind == 'glass':
            t = (('#2f7c78', '#5cc0aa', '#c8f4e0'), ('#2c5c9c', '#5a94d4', '#c8e4fc'), ('#a86a30', '#e0a85c', '#fce4b0'))[i % 3]
            for rr, q in ((4.4, t[0]), (3.5, t[1])):
                h._put(np.hypot(u, v - 2) < rr, q, yy - 1.1 - (4.4 - rr) * 0.1, None)
            h._put(np.hypot(u + 1.3, v - 3.4) < 1.1, t[2], yy - 1.4)
        else:
            t = (('#234f3c', '#3f8058', '#7cba74'), ('#5c2a44', '#94486a', '#d08aa0'))[i % 2]
            h._put(np.hypot(u / 5, v / 3) < 1, t[0], yy - 1, 's')
            h._put((np.hypot(u / 4, (v - 1.2) / 2.4) < 1) & (np.mod(np.floor(h.U + h.V), 3) > 0), t[1], yy - 1.1)
            h._put((np.hypot(u / 3, (v - 1.8) / 1.4) < 1) & (np.mod(np.floor(h.U + h.V), 3) == 1), t[2], yy - 1.2)
    for x in (a + 3, b - 3):
        h.round_wall(x, 2.4, 20, 0, 44, 'plaster')
    h.dome(0, 20, wide / 2 - 1, 42, 25, c, 9, 4)
    return made(h)


def beacon(seed=0, lit=False):
    """The Tide Beacon, the merfolk's own light: a horn of white stone, turned as a narwhal's is, and where it ends a great ball of glass in a crown of shell. It has been dark for three years."""
    from maps import coral as Co
    h = Isle(seed)
    yc, R, high = 34, 30, 150
    for i, r in enumerate((44, 37)):
        h.round_wall(0, r, yc + 6, i * 7, 7, 'plaster', LIME[4])
    z0 = 14
    prof = lambda zs: (R * (1 - 0.62 * np.clip((zs - z0) / high, 0, 1) ** 0.8)) * (0.94 + 0.07 * np.abs(np.sin(np.pi * 7 * np.clip((zs - z0) / high, 0, 1) ** 0.85)))
    L = np.array([rgb(c) for c in LIME], float)

    def skin(u, z, up, turn):
        t = np.clip((z - z0) / high, 0, 1)
        f = np.mod(t ** 0.85 * 7 + turn / (2 * np.pi), 1)
        k = np.where(u < -0.35, 4, np.where(u < 0.30, 3, np.where(u < 0.7, 2, 1)))
        k = np.where(f < 0.10, 1, np.where(f > 0.84, k + 1, k))
        col = L[np.clip(k, 0, 5)]
        band = (f > 0.38) & (f < 0.56)
        T = np.array([rgb(c) for c in Co.TEAL], float)[np.clip(k - 1, 0, 4)]
        return np.where(band[..., None], T, col)
    h.turned(0, yc, prof, z0, z0 + high, skin, 'w')
    top = z0 + high
    for i in range(9):                                                                          # the crown: shells that open round the glass
        t = math.pi * (i + 0.5) / 9
        x, y = 15 * math.cos(t), yc - 15 * math.sin(t)
        v = h.V - S_(y) - top + 2
        h._put(np.hypot((h.U - x * 1.15) / 5, (v - 8) / 13) < 1, Co.SHELL[3 if x < 4 else 2], y - 0.5)
        h._put((np.hypot((h.U - x * 1.15) / 5, (v - 8) / 13) < 1) & (abs(h.U - x * 1.15) < 0.9), Co.SHELL[4 if x < 4 else 3], y - 0.6)
    g = ('#3a4c86', '#5a7cc0', '#8cb0e4', '#dcecfc') if lit else ('#3c4660', '#5a6880', '#7c8ca2', '#b4c4d2')
    u, v = h.U, h.V - S_(yc) - top - 24
    for k, (rr, c) in enumerate(((19, g[0]), (17.4, g[1]), (14.5, g[2]))):
        h._put(np.hypot(u + k * 1.0, v - k * 1.0) < rr, c, yc - 6 - k * 0.1, 's' if not k else None)
    h._put(np.hypot(u + 7, v - 8) < 3.6, g[3], yc - 7)
    for i in range(7):                                                                          # those before it
        t = math.pi * (i + 0.5) / 7
        x, y = 17 * math.cos(t), yc - 17 * math.sin(t)
        v = h.V - S_(y) - top + 2
        q = np.hypot((h.U - x * 1.1) / 5, (v - 5) / 9)
        h._put(q < 1, Co.SHELL[3 if x < 4 else 2], y - 9)
        h._put((q < 1) & (q > 0.72) & (v > 5), Co.SHELL[4], y - 9.1)
    return made(h)


def jibs(n=8):
    """The wheel of a windmill on the islands: eight arms of wood, and at each a three-cornered sail. It turns against the clock; an eighth of a turn, and it looks as it did."""
    got, c, far = [], 52, 47
    Y, X = np.mgrid[0:c * 2, 0:c * 2] + 0.5 - c
    for f in range(n):
        p = np.zeros((c * 2, c * 2, 4), np.uint8)
        for i in range(8):                                                                      # the sails first, the arms over them
            t = -f / n * math.tau / 8 + i * math.tau / 8 + 0.2
            u, v = X * math.cos(t) + Y * math.sin(t), -X * math.sin(t) + Y * math.cos(t)
            reach = np.clip((u - 9) / (far - 9), 0, 1) * 17
            cloth = (u > 11) & (u < far - 1) & (v > 0) & (v < reach - 0.02 * (u - 11) * 0)
            rim_ = (u > 9.5) & (u < far + 0.4) & (v > -0.5) & (v < reach + 1.2)
            p[rim_ & (p[..., 3] == 0)] = (*rgb(LIME[0]), 255)
            p[cloth] = (*rgb(LIME[4]), 255)
            p[cloth & (v > reach * 0.56)] = (*rgb(LIME[3]), 255)
            p[cloth & (v < 2.4)] = (*rgb(LIME[5]), 255)
        for i in range(8):
            t = -f / n * math.tau / 8 + i * math.tau / 8 + 0.2
            u, v = X * math.cos(t) + Y * math.sin(t), -X * math.sin(t) + Y * math.cos(t)
            p[(abs(v) < 1.5) & (u > 0) & (u < far + 1)] = (*rgb(TIMBER[1]), 255)
            p[(v > -1.5) & (v < 0) & (u > 0) & (u < far + 1)] = (*rgb(TIMBER[2]), 255)
        d = np.hypot(X, Y)
        ring = abs(d - 21) < 0.8                                                                # a rope from arm to arm
        p[ring & (p[..., 3] > 0) | ring] = (*rgb('#a8845c'), 255)
        for r, q in ((5.4, TIMBER[0]), (4.2, TIMBER[2]), (2.0, TIMBER[4])):
            p[d < r] = (*rgb(q), 255)
        got.append(Image.fromarray(p, 'RGBA'))
    return got


# ---- under the clear water

CORALS = {'red': ['#8c3450', '#c05468', '#e88478', '#fcb49c', '#ffe0cc'], 'amber': ['#9a5c30', '#cc8c44', '#f0b860', '#fbdc94', '#fff4d0'], 'rose': ['#9c4c80', '#cc7ca4', '#f0a8c0', '#fccfdc', '#fff0f4'],
          'teal': ['#1f6470', '#379088', '#66bca4', '#a2dfc4', '#dcf8e8'], 'cream': ['#a08a78', '#ccb8a0', '#ecdcc4', '#fbf2e2', '#ffffff']}
WATER = ('#8ed4d6', '#78c4d4', '#e6fbf2')                                                         # the lagoon's tones (maps/saltmere.py, SEA)


def _stands(im, deep=6, tone=WATER):
    """It stands in the water: so many px of its foot have the water's colour, and where it breaks the surface lies a line of light."""
    a = np.array(im.convert('RGBA'))
    a = np.pad(a, ((0, 3), (3, 3), (0, 0)))
    on = a[..., 3] > 0
    h, w = on.shape
    low = np.full(w, -1)
    for x in range(w):
        ys = np.nonzero(on[:, x])[0]
        if len(ys):
            low[x] = ys[-1]
    base = low.max()
    line = np.where(low >= base - 9, low - deep + np.round(0.8 * np.sin(np.arange(w) * 0.7)), 9999).astype(int)     # (only where it goes down to the ground: a branch hangs over it)
    for x in range(w):
        for y in range(max(0, line[x] + 1), h):
            if on[y, x]:
                k = min(1.0, 0.44 + 0.07 * (y - line[x]))
                a[y, x, :3] = (a[y, x, :3] * (1 - k) + np.array(rgb(tone[1])) * k).astype(np.uint8)
        if line[x] < h and low[x] >= 0:
            a[line[x], x] = (*rgb(tone[2]), 255)
    return trim(Image.fromarray(a, 'RGBA').copy())


def reef(kind='brain', seed=0, c='red', big=1.0):
    """Coral, where coral grows. 'brain': round and furrowed; 'horn': a thicket of antlers; 'table': flat, on a foot; 'tube': chimneys, one looks into them."""
    C = CORALS[c]
    r = np.random.default_rng(seed + 90)
    if kind == 'brain':
        rx, ry = 15 * big, 12 * big
        p = Pad(int(rx * 2 + 6), int(ry * 2 + 8))
        cx, cy = rx + 3, ry + 3
        for y in range(p.h):
            for x in range(p.w):
                u, v = (x - cx) / rx, (y - cy) / (ry if y < cy else ry * 0.86)
                d = math.hypot(u, v)
                if d >= 1:
                    continue
                f = math.sin(x * 0.72 + 2.1 * math.sin(y * 0.52 + seed)) + math.sin(y * 0.95 + 1.6 * math.sin(x * 0.41))
                k = 2.5 - 0.9 * u - 1.3 * v - (abs(f) < 0.42) * 1.2 - (d > 0.88) * 0.9
                p.dot(x, y, C[max(0, min(4, int(k + 0.5)))])
        return _stands(p.im, int(5 * big))
    if kind == 'table':
        p = Pad(58, 40)
        cx, cy = 29, 13
        for y in range(18, 36):
            half = 4.5 + max(0, y - 30) * 0.6
            for x in range(int(cx - half), int(cx + half) + 1):
                p.dot(x, y, C[2 if x < cx - 1 else 1 if x < cx + 2 else 0])
        for k, (dy, tone) in enumerate(((4, 0), (3, 1), (2, 1))):
            p.disc(cx, cy + dy, 25 * big, 10.5 * big, C[tone])
        for y in range(40):
            for x in range(58):
                u, v = (x - cx) / (25 * big), (y - cy) / (10.5 * big)
                a = math.atan2(v, u)
                d = math.hypot(u, v) / (1 + 0.05 * math.sin(a * 7 + seed))
                if d < 1:
                    k = 3 + (d < 0.35) - (abs(d - 0.52) < 0.05) - (abs(d - 0.80) < 0.05) + (hash_(x // 2, y // 2, seed) > 0.86) - (d > 0.94)
                    p.dot(x, y, C[max(1, min(4, k))])
        return _stands(p.im, 5)
    if kind == 'tube':
        p = Pad(44, 46)
        for x, y, rad, high in sorted(((14, 20, 5, 16), (25, 15, 5.5, 24), (33, 24, 4.5, 12), (20, 29, 4.5, 10), (9, 30, 3.6, 7)), key=lambda q: q[1]):
            top = y
            p.round(x, top, rad * big, high, lambda t, u: C[3 if u < -0.35 else 2 if u < 0.35 else 1], foot=rad * big * 0.84)
            p.lid(x, top, rad * big, C[4])
            p.lid(x, top + 0.4, rad * big - 1.5, C[0])
        return _stands(p.im, 5)
    p = Pad(64, 56)                                                                           # 'horn': its branches come from one foot and spread all round, the hindmost first
    cx, cy = 32, 46
    arms = []
    for i in range(int(13 * big)):
        t = i * 2.399 + r.uniform(-0.3, 0.3)
        out = r.uniform(5, 21) * big
        arms.append((cx + out * math.cos(t), cy - 4 - r.uniform(15, 30) * big * (1 - out / 46) - SLANT * out * math.sin(t), math.sin(t), cx + 5 * math.cos(t), cy - 2 * math.sin(t)))
    for x, y, s, bx, by in sorted(arms, key=lambda q: -q[2]):
        n = int(math.hypot(x - bx, y - by) * 2)
        for pas in (0, 1):
            for i in range(n + 1):
                q = i / n
                xx, yy = bx + (x - bx) * q ** 1.15, by + (y - by) * q
                half = (2.7 - 1.0 * q) * big + (0.9 if not pas else 0)
                for d in range(-4, 5):
                    if abs(d) <= half:
                        p.dot(xx + d, yy, C[0] if not pas else C[3 if d < -0.6 else 2 if d < 1 else 1])
            if pas:
                p.disc(x, y, 2.0 * big, 1.7 * big, C[4])
                for sgn in (-1, 1):                                                          # two short ones near its end
                    a, b = bx + (x - bx) * 0.66, by + (y - by) * 0.66
                    p.line(a, b, a + sgn * 4.4 * big, b - 4.6 * big, C[2], 2)
                    p.disc(a + sgn * 4.6 * big, b - 5 * big, 1.5, 1.3, C[4])
    return _stands(p.im, 5)


def kelp(seed=0, high=30):
    """Sea grass that stands in the lagoon, all of it leaning the way that the water goes."""
    r = np.random.default_rng(seed + 7)
    p = Pad(40, high + 12)
    C = ['#2c6a58', '#3f8c68', '#66b07a', '#a4d492']
    for i in range(9):
        x, n, lean = 8 + i * 2.7 + r.uniform(-1, 1), int(high * r.uniform(0.55, 1.0)), r.uniform(3, 9)
        for j in range(n):
            t = j / n
            xx = x + lean * t * t + 1.2 * math.sin(t * 5 + i)
            p.dot(xx, high + 8 - j, C[1 if t < 0.3 else 2])
            p.dot(xx + 1, high + 8 - j, C[0 if t < 0.5 else 1])
        p.dot(x + lean + 1.2 * math.sin(5 + i), high + 8 - n, C[3])
    return _stands(p.im, 4)


def rock(seed=0, wide=50, high=36):
    """A rock of the reef: the sea goes round it, white."""
    im = F.boulder(seed + 700, wide, high, grass=False)
    return _stands(im, 5)


def clam(seed=0, pearl=True):
    """A giant clam on the floor of the lagoon, open: its two halves in waves, between them its mantle, blue and green, and now and then a pearl."""
    c = (CORALS['cream'], CORALS['rose'], CORALS['cream'])[seed % 3]
    m = (('#1c4c7c', '#2f86a8', '#6cc8c8', '#c8f4dc'), ('#1f5c64', '#3c9c88', '#8cdcb0', '#e4fbd8'))[seed % 2]
    p = Pad(62, 46)
    cx, cy = 31, 22
    for y in range(46):
        for x in range(62):
            u, v = (x - cx) / 25, (y - cy) / 13
            a = math.atan2(v, u)
            d = math.hypot(u, v) / (1 + 0.12 * math.cos(a * 9))
            back = v < 0
            if d < 1:
                rib = math.cos(a * 9)
                p.dot(x, y + (0 if back else 2), c[max(0, min(4, 3 + (rib > 0.3) - (rib < -0.5) - (not back) - (d > 0.94)))])
    for y in range(46):                                                                        # the near half stands up over the sand
        for x in range(62):
            u, v = (x - cx) / 25, (y - cy - 2) / 13
            a = math.atan2(max(0, v), u)
            wave = 1 + 0.12 * math.cos(a * 9)
            lip = cy + 2 + 13 * wave * math.sqrt(max(0, 1 - (u / wave) ** 2)) if abs(u) < wave else None
            if lip and lip - 1 <= y < lip + 7 * math.sqrt(max(0, 1 - abs(u) ** 3)):
                rib = math.cos(a * 9)
                p.dot(x, y, c[max(0, min(4, 2 + (rib > 0.3) - (rib < -0.4) - (y > lip + 4)))])
    for rx, ry, q in ((20, 8.6, m[0]), (18, 7.4, m[1]), (14, 5.0, m[2])):
        for y in range(46):
            for x in range(62):
                u, v = (x - cx) / rx, (y - cy - 1) / ry
                if math.hypot(u, v) < 1 + 0.14 * math.sin(math.atan2(v, u) * 11 + seed):
                    p.dot(x, y, q if (x * 3 + y * 5) % 11 else m[3])
    p.disc(cx, cy + 1, 9, 2.6, m[0])
    if pearl:
        for r, q in ((5.0, '#a4a8c4'), (4.2, '#e8e6e2'), (2.0, '#ffffff')):
            p.disc(cx - (5 - r) * 0.4, cy - 1 - (5 - r) * 0.4, r, r, q)
    return _stands(p.im, 4)


def oldbell(seed=0):
    """What is left of the bell that rang the tide for the Court: a white wall with one arch, its crown fallen in, and in it, green with the sea, the bell."""
    h = Isle(seed)
    U, V = h.U, h.V
    half, out, deep = 25, 44, 16
    block = np.floor((U + 400) / 9)                                                             # (it broke off along its stones)
    top = np.where(U < -12, 100 + np.floor(_hash(block, 1, 4) * 3) * 6, np.floor((92 - (U + 10) * 0.72) / 7) * 7 + np.floor(_hash(block, 2, 4) * 2) * 5)
    hole = (np.abs(U) < half) & ((V < 56) | ((U / half) ** 2 + ((V - 56) / 22) ** 2 < 1)) & (V > -1)
    body = (np.abs(U) < out) & (V > 0) & (V < top) & ~hole
    h._put(body, h._lime(-out, out, 7), 0, 'w')
    wall = h.now
    bare = body & (np.sin(U * 0.21 + 1.3 * np.sin(V * 0.15)) + np.sin(V * 0.17 + U * 0.06) > 1.05)                # the whitewash has come off in places
    h._put(bare, '#c8b49c', -0.05)
    h._put(bare & ((np.floor(V) % 8 == 0) | (np.floor(U + np.floor(V / 8) * 7) % 15 == 0)), '#9c846c', -0.06)
    y = (V - top) / SLANT
    h._put((np.abs(U) < out) & (y > 0) & (y < deep), LIME[4], y, 'f')
    h._put(body & (top - V < 1.6), LIME[5], -0.1)
    h.solid(-half - 2, half + 2, 5, 9, 68, 73, TIMBER[1], TIMBER[3])                             # the beam, and the bell on it
    G = ['#1f3f40', '#2f6058', '#4a8674', '#78ae94', '#b4d8b8']
    v = V - S_(7) - 30
    w = np.where(v > 33, 5, np.where(v > 26, 11 + (33 - v) * 0.4, np.where(v > 8, 14 + (26 - v) * 0.12, 16.5 + (8 - v) * 0.5)))
    shape = (v > 0) & (v < 37) & (np.abs(U) < w)
    k = np.clip(np.where(U < -w * 0.3, 3, np.where(U < w * 0.35, 2, 1)) + (np.abs(v - 7) < 0.8) - (np.abs(v - 9) < 0.8), 0, 4)
    h._put(shape, np.array([rgb(c) for c in G], float)[k], 4, 's')
    h._put((np.hypot(U, (v + 1) * 1.1) < 3.4) & (v < 1), G[0], 4.1)
    h.now = wall
    for x, yy, r in ((34, -9, 8), (22, -14, 5), (46, -3, 6)):                                       # what has come down
        h.solid(x - r, x + r, yy, yy + r * 1.5, 0, r, LIME[2], LIME[4], LIME[5])
    return made(h)


def ruin(seed=0):
    """Columns that carried a way over the water, when there was water: one still stands, the other is broken."""
    h = Isle(seed)
    a, b = ((-16, 12), (14, -14))[seed % 2]
    for x, y, high in ((a, 8, 44 + seed % 3 * 6), (b, 2, 17 + seed % 2 * 6)):
        h.round_wall(x, 9, y + 9, 0, 5, 'plaster', LIME[4])
        h.round_wall(x, 6, y + 9, 5, high, 'plaster', LIME[3])
        z = h.V - S_(y + 9 - np.sqrt(np.clip(36 - (h.U - x) ** 2, 0, None)))
        for u in (-3.4, 0, 3.4):
            h._put((abs(h.U - x - u) < 0.7) & (abs(h.U - x) < 5.6) & (z > 6) & (z < high + 3), LIME[1], y + 2.5)
        if high > 30:
            h.solid(x - 9, x + 9, y, y + 18, high + 5, high + 10, LIME[3], LIME[5], LIME[5])
    return made(h)


def heap(seed=0):
    """Salt, raked together: a cone that the sun goes through."""
    h = Isle(seed)
    R = 17 + seed % 3 * 3
    C = np.array([rgb(c) for c in ('#9db4d0', '#c4d4e6', '#e2ebf4', '#f6f9fc', '#ffffff')], float)

    def skin(u, z, up, turn):
        n = _hash(h.X // 2, h.Y // 2, seed)
        k = np.where(u < -0.25, 3.4, np.where(u < 0.35, 2.4, 1.3)) + (n > 0.84) * 0.8 - (n < 0.1) * 0.8
        return C[np.clip((k + 0.3).astype(int), 0, 4)]
    h.turned(0, R, lambda zs: (R + 1) * np.clip(1 - zs / (R * 0.9), 0, 1) ** 0.85 + 0.5, 0, R * 0.9, skin, 's')
    return made(h)


def cascade(seed=0, high=46):
    """Bougainvillea that has come over the edge of a wall and hangs down it."""
    r = np.random.default_rng(seed + 200)
    h = Isle(seed)
    c = PINK[seed % 2]
    for i in range(7):
        x = (i - 3) * 6.5 + r.uniform(-2, 2)
        n = high * r.uniform(0.35, 1.0) * (1 - abs(i - 3) * 0.10)
        for j in range(int(n / 5)):
            h.bloom(x + 2.0 * math.sin(j * 0.9 + i), -0.01 * j - i % 2 * 0.1, high - j * 5, 5.4 - 2.6 * j / max(1, n / 5), seed * 9 + i * 5 + j, c)
    for i in range(8):
        h.bloom((i - 3.5) * 6.4 + r.uniform(-2, 2), -1 - i % 2 * 0.1, high + 3 + r.uniform(-2, 3), r.uniform(5, 6.6), seed + i, c)
    return made(h)


def nest(seed=0):
    """A gardener's ring of shells, and an agave in it or what else can live on sand and wind."""
    from maps import coral as Co
    plant = (agave(seed % 3, 0.86), prickly(seed), agave(seed + 1, 0.8))[seed % 3]
    C = (Co.SHELL, Co.CORAL, Co.AMBER)[seed % 3]
    cx, cy, p = 32, 60, Pad(64, 76)
    ring = [(cx + 23 * math.cos(t), cy + 11 * math.sin(t), t) for t in (k * math.tau / 15 for k in range(15))]

    def shell(x, y):
        for k in range(7):
            a = math.pi * (k + 0.5) / 7
            p.line(x, y + 2, x + 4.6 * math.cos(a), y + 2 - 6 * math.sin(a), C[2 + k % 2], 1)
        p.line(x - 4, y + 2, x + 4, y + 2, C[1])
        p.dot(x - 2, y - 2, C[4])
    p.disc(cx, cy, 20, 9, '#d6ba86')
    for near in (False, True):
        if near:
            p.over(plant, cx - plant.width // 2, cy + 4 - plant.height, 2)
        for x, y, t in ring:
            if (math.sin(t) >= 0) == near:
                shell(x, y)
    return trim(p.seal('#8c5c50').im)


makers(globals(), clam='shell', oldbell='monument', ruin='ruin', heap='sacks', cascade='blossoms', nest='planter', palm='tree', olive='tree', cypress='tree', bougain='bush', agave='fern', prickly='bush', vine='tuft', gateway='gate', lamp='lamp', jars='pot', parasol='table', seat='bench', well='well', column='monument', stall='stall', crates='crates',
       orb_lamp='lamp', shellgate='gate', shellstall='stall', beacon='monument', net='basket', bollard='post', rack='rack', rope='basket', driftwood='log', shells='rubble', reef='coral', kelp='coral', rock='boulder')

def wade(n=4):
    """Round the feet of whoever goes through shallow water: foam at his ankles, and a ring that runs off."""
    got = []
    for f in range(n):
        p = Pad(30, 13)
        rx, ry = 7.5 + 1.9 * f, 2.9 + 0.75 * f
        for y in range(13):
            for x in range(30):
                u, v = x + 0.5 - 15, y + 0.5 - 6
                d = math.hypot(u / rx, v / ry) - math.hypot(u / max(1, rx - 1), v / max(1, ry - 1)) * 0
                on = d <= 1 and math.hypot(u / (rx - 1.05), v / (ry - 0.95)) > 1
                if on and not (f > 1 and (x * 5 + y * 3 + f) % 7 < f):                            # (as it runs off it breaks)
                    p.dot(x, y, '#f2fffa' if f < 2 else '#d2f4ec' if f == 2 else '#b4e6e2')
        for x in range(10, 20):                                                                 # the water stands over his shoes
            if (x + f) % 5:
                p.dot(x, 6, '#f2fffa')
        for x in range(11, 19):
            p.dot(x, 7, '#c8f0e8')
        got.append(p.im)
    return got


SHEETS = {'jibs': (jibs, 110), 'wade': (wade, 160)}


def sheet():
    """One of each, for looking at."""
    return [palm(), palm(1), palm(2, 0.9), palm(3, 1.05), olive(), olive(1, 0.9), cypress(), cypress(1, 0.8), bougain(), bougain(1, 0.9), agave(), agave(1, 0.8), prickly(), prickly(1), vine(), vine(1), gateway(), lamp(), jars(), jars(1, 2), jars(2, 1), parasol(), parasol(1), parasol(2), seat(), seat(1, 'right'),
            seat(2, 'left'), seat(0, 'up'), well(), column(), stall(), stall('fruit', 1), stall('sponge', 2), crates(), crates(1, 3), net(), net(1), bollard(), rack(), rope(), driftwood(), driftwood(1), shells(), shells(1), shells(2), clam(), clam(1), clam(2, False), oldbell(), ruin(), ruin(1), heap(), heap(1), cascade(), cascade(1), nest(), nest(1), nest(2), reef(), reef('brain', 1, 'teal', 0.8), reef('horn', 0, 'red'), reef('horn', 1, 'amber', 0.85),
            orb_lamp(), orb_lamp(1), shellgate(), shellstall(), shellstall('weed', 1), shellstall('glass', 2), beacon(), beacon(0, True), jibs()[0], jibs()[3], reef('table', 0, 'rose'), reef('tube', 0, 'amber'), reef('tube', 1, 'cream', 0.9), kelp(), kelp(1, 22), rock(), rock(1, 64, 44)]
