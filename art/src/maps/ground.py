"""The ground of a region, painted: grass of drawn blades in three tones with scalloped edges, golden earth, cobbles, ploughed rows, cliffs of boulders with a
bright lip, wooden stairs up them, banks round the water, waterfalls. What lies where is the plan's (kit.Land); how it looks is all in here."""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from scipy.spatial import cKDTree

LIGHT = ['#3c8f34', '#4fa636', '#62b83c', '#86d048']                    # open grass
DARK = ['#2a7b3a', '#388d3b', '#469f3f', '#64b749']                     # the floor of a wood
SHADE = ['#2f6f2c', '#3e812e', '#4d8f33', '#6aa23d']                    # at the foot of a cliff: as dark as every other shadow
EDGE = '#236f3a'
EARTH = ['#7a4426', '#a8642c', '#cc8a38', '#dea448', '#e9b659', '#f5d07c']
COBBLE = ['#4a3c44', '#6e5c5c', '#8a766c', '#a18c7c', '#b8a48e', '#cdbba2']
ROCK = ['#241a26', '#42301f', '#664828', '#8c6632', '#b18640', '#d2a850', '#eecb6c']
SOIL = ['#4e2e2a', '#6b4232', '#83543c', '#9a6848']
WOOD = ['#3c2430', '#6a4028', '#94602f', '#bc843e', '#dfae5c']


GREEN, LIME, GLINT = LIGHT, '#d6ea5a', '#fff0c0'                          # what grows on the rocks; the bright rim of a cliff; the light on a pebble
SUMMER = dict(LIGHT=LIGHT, DARK=DARK, SHADE=SHADE, EDGE=EDGE, EARTH=EARTH, COBBLE=COBBLE, ROCK=ROCK, SOIL=SOIL, WOOD=WOOD, GREEN=GREEN, LIME=LIME, GLINT=GLINT)
# under snow: the same land in another set of colours. The snow is blue in its hollows, trodden on the ways, and lies on every ledge
WINTER = dict(LIGHT=['#c4d4f0', '#dbe6f8', '#ecf3fd', '#ffffff'], DARK=['#aabde3', '#c1d1ee', '#d4e1f6', '#ecf2fc'], SHADE=['#9daad3', '#afb8da', '#bdc2df', '#cccce0'], EDGE='#9fb2dc',
              EARTH=['#5c5474', '#857c98', '#a9a2b8', '#c4c0d0', '#d6d6e4', '#f2f4fc'], COBBLE=['#4a4660', '#6c6a86', '#8d8da6', '#a9abc2', '#c6cadc', '#eef2fb'],
              ROCK=['#221c30', '#3c3444', '#5c5058', '#80727a', '#a89ca2', '#dce6f6', '#ffffff'], SOIL=['#5e5068', '#8c7e92', '#c0bccf', '#e4eaf6'],
              WOOD=['#3a2a3c', '#5e4642', '#8a6c5c', '#dfe8f6', '#ffffff'], GREEN=['#5a8a78', '#7eb0a0', '#c4d8ee', '#ffffff'], LIME='#ffffff', GLINT='#ffffff')


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


ramp = lambda cs: np.array([rgb(c) for c in cs])


def scallop(m, rx, ry, seed):
    """The same shape with an edge of small round bites, as leaves of grass and lumps of earth have it."""
    h, w = m.shape
    rng = np.random.default_rng(seed)
    im = Image.new('1', (w, h))
    d = ImageDraw.Draw(im)
    for y in np.arange(0, h + ry, ry * 0.8):
        for x in np.arange(0, w + rx, rx * 0.9):
            X, Y = x + rng.uniform(-0.3, 0.3) * rx, y + rng.uniform(-0.3, 0.3) * ry
            if m[min(h - 1, max(0, int(Y))), min(w - 1, max(0, int(X)))]:
                a, b = rx * rng.uniform(0.85, 1.15), ry * rng.uniform(0.85, 1.15)
                d.ellipse((X - a, Y - b, X + a, Y + b), fill=1)
    return np.array(im)


def blades(h, w, seed):
    """Which tone each pixel of grass has (0 to 3): short upright strokes, every column's set off from its neighbour's."""
    rng = np.random.default_rng(seed)
    r = rng.random((h // 3 + 3, w))
    off = rng.integers(0, 3, w)
    rows = (np.arange(h)[:, None] + off[None, :]) // 3
    v = r[rows, np.arange(w)[None, :]]
    v = v * 0.72 + np.roll(v, 1, 1) * 0.28
    return np.where(v < 0.24, 0, np.where(v < 0.60, 1, np.where(v < 0.90, 2, 3)))


def stones(ys, xs, size, squash, seed, jitter=0.38):
    """A wall or a floor of round stones over these pixels: which stone each belongs to, how far from its edge it is, and where on it (u, v: -1 to 1)."""
    rng = np.random.default_rng(seed)
    y0, y1, x0, x1 = ys.min() - 20, ys.max() + 20, xs.min() - 20, xs.max() + 20
    gy, gx = np.mgrid[y0:y1:size * squash, x0:x1:size]
    gx = gx + (np.arange(gx.shape[0]) % 2 * size / 2)[:, None]
    p = np.stack([(gy + rng.uniform(-jitter, jitter, gy.shape) * size * squash).ravel(), (gx + rng.uniform(-jitter, jitter, gx.shape) * size).ravel()], 1)
    q = p / (squash, 1)
    d, i = cKDTree(q).query(np.stack([ys / squash, xs], 1).astype(np.float32), 2, workers=4)
    return i[:, 0], d[:, 1] - d[:, 0], (xs - p[i[:, 0], 1]) / size * 2, (ys - p[i[:, 0], 0]) / (size * squash) * 2


def edges(L):
    """The plan's areas take their final outlines, once and for both seasons."""
    solid = L.solid
    far = ndimage.distance_transform_edt(L.road & ~L.soil)                                        # wide earth has islets of grass in it
    L.road &= ~((far > 26) & (L.wobble + 0.3 * L.ripple > 0.62) & ~L.soil)
    L.road = scallop(L.road & ~L.soil, 7, 5, L.seed + 40) | L.soil | L.stairs
    L.road &= ~L.water & ~solid & ~(L.face & ~L.stairs)
    L.cobble &= ~L.water & ~solid
    L.road |= L.cobble
    L.grove = scallop(L.grove, 13, 10, L.seed + 41) & ~L.water
    deep = ndimage.distance_transform_edt(L.grove)                                                # only a real wood has a dark floor, without lobes: a dark patch in a
    parts, n = ndimage.label(deep > 36)                                                           # meadow or between houses looks like a shadow that nothing throws
    big = ndimage.maximum(deep, parts, np.arange(n + 1)) > 72
    big[0] = False
    L.wooded = scallop(ndimage.distance_transform_edt(~big[parts]) < 36, 13, 10, L.seed + 49) & L.grove


def paint(L, colours=SUMMER):
    """`L`: a Land with its plan laid out and its edges cut (edges). Gives the picture."""
    globals().update(colours)
    h, w = L.h, L.w
    solid = L.solid
    t = blades(h, w, L.seed + 42)
    big = L.wobble + 0.35 * L.ripple
    t = np.minimum(t + (big > 0.75), 3)                                                           # lighter in places, never darker: that reads as a stain
    g = ramp(LIGHT)[t]
    dark = L.wooded
    g[dark] = ramp(DARK)[t[dark]]
    # the edge between the two: the dark lies on the light, with a line under it
    low = dark & ~np.roll(dark, -1, 0)
    g[low] = rgb(EDGE)
    g[np.roll(low, -1, 0)] = ramp(DARK)[0]
    side = dark & (~np.roll(dark, 1, 1) | ~np.roll(dark, -1, 1)) & ~low
    g[side & (L.ripple > -0.2)] = ramp(DARK)[0]
    _shade(L, g, t)
    grass = ~L.road & ~L.water & ~solid & ~L.face
    _earth(L, g)
    if L.cobble.any():
        _cobbles(L, g)
    if L.soil.any():
        _furrows(L, g)
    _fringe(L, g, grass)
    _banks(L, g)
    if L.face.any():
        _cliffs(L, g)
    _lawns(L, g, t)
    return Image.fromarray(np.dstack([g, np.full((h, w), 255)]).astype(np.uint8), 'RGBA')


def _shade(L, g, t):
    """A cliff's own shade on the grass at its foot."""
    f = L.face & ~L.stairs
    if not f.any():
        return
    s = np.zeros_like(f)
    for i in range(1, 15):
        s[i:] |= f[:-i]
    s &= ~f & ~L.high
    s = scallop(s, 5, 4, L.seed + 43) & ~f
    g[s] = ramp(SHADE)[t[s]]
    L.dim = s


def _earth(L, g):
    E = ramp(EARTH)
    m = L.road & ~L.cobble & ~L.soil
    rng = np.random.default_rng(L.seed + 44)
    h, w = m.shape
    r = rng.random((h, w // 5 + 3))
    off = rng.integers(0, 5, h)
    v = r[np.arange(h)[:, None], (np.arange(w)[None, :] + off[:, None]) // 5]                    # low waves, lying
    big = L.wobble * 0.5 + L.ripple * 0.2
    k = np.where(v + big * 0.25 < 0.13, 2, np.where(v + big * 0.25 > 0.90, 4, 3))
    k = np.where(big > 0.42, np.minimum(4, k + 1), k)
    g[m] = E[k[m]]
    if L.dim is not None:                                                                        # in a cliff's shade
        d = m & L.dim
        g[d] = (g[d] * 0.70 + np.array(rgb('#4a2c50')) * 0.16).astype(int)
    inner = ndimage.binary_erosion(m, iterations=7)
    ys, xs = np.nonzero(inner & (rng.random((h, w)) < 0.0022))
    for y, x, q in zip(ys, xs, rng.random(len(ys))):
        if y + 5 >= h or x + 7 >= w:
            continue
        if q < 0.45:                                                                             # a pebble
            g[y:y + 2, x:x + 3] = E[5]
            g[y, x + 1:x + 3] = rgb(GLINT)
            g[y + 2, x:x + 3] = E[1]
        elif q < 0.75:                                                                           # a dent
            g[y, x:x + 6] = E[2]
            g[y + 1, x - 1] = g[y + 2, x - 1] = E[2]
            g[y + 3, x:x + 6] = E[5]
        else:                                                                                    # crumbs
            for dx, dy in ((0, 0), (3, 1), (1, 3), (5, 2)):
                g[y + dy, x + dx] = E[1]


def _cobbles(L, g):
    C = ramp(COBBLE)
    ys, xs = np.nonzero(L.cobble)
    n, far, u, v = stones(ys, xs, 9.5, 0.76, L.seed + 45, 0.16)
    rng = np.random.default_rng(L.seed + 46)
    own = rng.integers(0, 100, n.max() + 1)[n]
    k = np.where(own < 16, 2, np.where(own > 84, 4, 3))
    k = np.where(-u - v * 1.2 > 0.75, k + 1, np.where(u + v * 1.2 > 0.85, k - 1, k))
    k = np.where(far < 1.15, 1, k)
    g[ys, xs] = C[np.clip(k, 0, 5)]
    m = L.cobble                                                                                 # a kerb of longer stones round it
    rim = m & ~ndimage.binary_erosion(m, np.ones((3, 3)), iterations=4)
    g[rim] = C[4]
    g[rim & ((L.X + L.Y) % 11 == 0)] = C[1]
    line = m & ~ndimage.binary_erosion(m, np.ones((3, 3)))
    g[line] = C[0]
    line = rim & ndimage.binary_dilation(m & ~rim, np.ones((3, 3)))
    g[line] = C[1]


def _furrows(L, g):
    S = ramp(SOIL)
    row = (L.Y + (L.wobble * 1.2).astype(int)) % 16
    for lo, hi, c in ((0, 2, 0), (2, 5, 1), (5, 12, 2), (12, 16, 3)):
        g[L.soil & (row >= lo) & (row < hi)] = S[c]
    g[L.soil & (L.ripple > 0.62)] = S[1]
    g[L.soil & (L.ripple < -0.74)] = S[3]


def _fringe(L, g, grass):
    """The grass lies higher than the earth: it hangs over it with a shade below, and stands up before it in blades."""
    rng = np.random.default_rng(L.seed + 47)
    E, road = ramp(EARTH), L.road & ~L.cobble
    h, w = road.shape
    hang, up = rng.integers(1, 5, w), rng.integers(1, 6, w)
    lt, dk = ramp(LIGHT), ramp(DARK)
    ys, xs = np.nonzero(grass[:-10] & road[1:-9])
    for y, x in zip(ys, xs):
        G, n = dk if L.wooded[y, x] else lt, int(hang[(x + y * 7) % w])
        g[y:y + 1 + n, x] = G[0]
        g[max(0, y - 1), x] = G[1]
        g[y + 1 + n, x] = E[0]
        g[y + 2 + n:y + 4 + n, x] = E[1]
        g[y + 4 + n, x] = E[2]
    ys, xs = np.nonzero(road[:-1] & grass[1:])
    for y, x in zip(ys, xs):
        G, n = dk if L.wooded[y + 1, x] else lt, int(up[(x + y * 5) % w])
        g[max(0, y + 1 - n):y + 2, x] = G[2]
        g[max(0, y + 1 - n), x] = G[3]
        g[min(h - 1, y + 2), x] = G[0]
    for s in (1, -1):
        e = grass & np.roll(road, s, 1)
        g[e] = np.where(L.wooded[e][:, None], dk[0], lt[0])
        g[np.roll(e, -s, 1) & road] = E[1]


def _banks(L, g):
    """The shore: a lip of light earth, a brown bank below it where one looks at it (north of the water), stones at its foot."""
    W, E = L.water, ramp(EARTH)
    if not W.any():
        return
    land = ~W & ~L.solid & ~(L.face & ~L.road)
    rng = np.random.default_rng(L.seed + 48)
    h, w = W.shape
    lump = (3 + 1.6 * np.sin(np.arange(w) * 0.55 + 2 * np.sin(np.arange(w) * 0.13))).astype(int)
    ys, xs = np.nonzero(land[:-14] & W[1:-13])
    for y, x in zip(ys, xs):
        n = int(lump[x])
        a = max(0, y - 4 - n)
        g[a, x] = E[1]
        g[a + 1:a + 4, x] = E[5]
        g[a + 4:y + 1, x] = E[2]
        if x % 7 == 0:
            g[a + 3:y + 1, x] = E[1]
        g[y - 1:y + 1, x] = E[0]
    ys, xs = np.nonzero(W[:-1] & land[1:])
    for y, x in zip(ys, xs):
        g[y + 1, x] = E[1]
        g[min(h - 1, y + 2):y + 4, x] = E[5]
        g[min(h - 1, y + 4), x] = E[2]
    for s in (1, -1):
        for i, c in ((1, 0), (2, 1), (3, 5), (4, 5), (5, 2)):
            e = land & np.roll(W, s * i, 1) & ~np.roll(W, s * (i - 1), 1) if i > 1 else land & np.roll(W, s, 1)
            g[e] = E[c]


def _cliffs(L, g):
    """Boulders, round and lit from the top left; a lip of lit earth and bright grass over them, tufts on the ledges, rubble at the foot; stairs of planks."""
    R = ramp(ROCK)
    F = L.face & ~L.stairs & ~L.water
    h, w = F.shape
    depth, foot = np.zeros((h, w), np.int16), np.zeros((h, w), np.int16)
    for y in range(1, h):
        depth[y] = np.where(F[y], depth[y - 1] + 1, 0)
    for y in range(h - 2, -1, -1):
        foot[y] = np.where(F[y], foot[y + 1] + 1, 0)
    rng = np.random.default_rng(L.seed + 50)
    ys, xs = np.nonzero(F)
    n, far, u, v = stones(ys, xs, 13, 0.80, L.seed + 51, 0.42)
    own = rng.normal(0, 0.45, n.max() + 1)[n]
    d, f = depth[ys, xs], foot[ys, xs]
    tall = d + f
    l = 2.7 + own - 0.85 * u - 1.0 * v - 1.15 * (d / np.maximum(1, tall)) + rng.normal(0, 0.16, len(ys)) + 0.4 * L.wobble[ys, xs]
    k = np.clip(np.round(l), 1, 5).astype(int)
    k = np.where((far > 2.2) & (-u - v > 0.55) & (own > -0.3), k + 1, k)                          # a glint on its shoulder
    k = np.where(far < 1.5, np.maximum(1, k - 1), k)
    k = np.where((far < 0.75) & (u + v > -0.5), np.minimum(k, 1), k)
    lip = 9 + (2.4 * np.sin(xs * 0.42 + 1.7 * np.sin(xs * 0.11))).astype(int)                     # the lip: lumps of lit earth
    inlip = d <= lip
    lump = np.sin(xs * 0.42 + 1.7 * np.sin(xs * 0.11))
    k = np.where(inlip, np.where(d <= 4, 6, np.where(lump > -0.5, 5, 4)), k)
    k = np.where((d == lip + 1) | (d == lip + 2), 1, k)
    k = np.where(f <= 5, np.maximum(1, k - 1), k)
    k = np.where(f <= 1, 0, k)
    g[ys, xs] = R[np.clip(k, 0, 6)]
    # bright grass that hangs over the edge
    hang = rng.integers(1, 5, w)
    lime, green = rgb(LIME), ramp(GREEN)
    for y, x in zip(*np.nonzero(F & (depth == 1))):
        q = int(hang[(x + y) % w])
        g[y:y + q, x] = green[2]
        g[y + q, x] = green[0]
        g[max(0, y - 1), x] = lime
        g[max(0, y - 2), x] = green[3]
    # its other edges: a line of light grass, so that one sees where the high ground ends
    m = L.high & ~L.road & ~L.water
    e = m & (~np.roll(L.high, 1, 1) | ~np.roll(L.high, -1, 1))
    e2 = m & (~np.roll(L.high, 2, 1) | ~np.roll(L.high, -2, 1)) & ~e
    g[e] = ramp(EARTH)[2]
    g[e2] = lime
    top = m & ~np.roll(L.high, 1, 0)
    g[top] = green[3]
    # tufts and rubble
    pick = np.nonzero(F & (depth > 16) & (foot > 8) & (rng.random((h, w)) < 0.0011))
    for y, x in zip(*pick):
        for i in range(-3, 4):
            q = 4 - abs(i) // 2 + int(rng.integers(0, 2))
            if 0 <= x + i < w:
                g[y - q:y, x + i] = green[1 if i % 2 else 2]
                g[y - q, x + i] = green[3]
        g[y:y + 2, max(0, x - 3):x + 4] = R[5]
    pick = np.nonzero(np.roll(F, 3, 0) & ~F & ~L.stairs & ~L.water & (rng.random((h, w)) < 0.05))
    for y, x in zip(*pick):
        q = int(rng.integers(2, 5))
        if y + 6 >= h or x + 8 >= w:
            continue
        g[y:y + q, x:x + q + 2] = R[3]
        g[y, x:x + q + 1] = R[5]
        g[y + q, x:x + q + 2] = R[0]
        g[y:y + q, x + q + 2] = R[1]
    S = L.stairs                                                                                 # stairs
    if S.any():
        K = ramp(WOOD)
        q = L.Y % 8
        for lo, hi, c in ((0, 1, 4), (1, 5, 3), (5, 7, 1), (7, 8, 0)):
            g[S & (q >= lo) & (q < hi)] = K[c]
        g[S & (q >= 1) & (q < 5) & (L.X % 23 == 0)] = K[2]
        e = S & ~ndimage.binary_erosion(S, np.ones((1, 9)))
        g[e] = K[2]
        g[S & ~ndimage.binary_erosion(S, np.ones((1, 3)))] = K[0]
    fall = L.face & L.water                                                                      # where the river goes over the edge
    if fall.any():
        B = ramp(['#2f7cc0', '#4c9ad6', '#7cc0ea', '#b4e2f8', '#ffffff'])
        r = rng.integers(0, 100, w)
        c = np.where(r < 22, 0, np.where(r < 60, 1, np.where(r < 86, 2, 3)))
        yy, xx = np.nonzero(fall)
        kk = c[xx] + ((yy + r[xx] * 3) % 23 < 5)
        g[yy, xx] = B[np.minimum(4, kk)]


def _lawns(L, g, t):
    """Beds: a kerb of pale stone, dark earth in it."""
    if not L.lawn.any():
        return
    K, S = ramp([COBBLE[0], COBBLE[3], COBBLE[5], '#efe2c8' if LIME != GLINT else '#ffffff']), ramp(SOIL)
    m = L.lawn
    a = ndimage.binary_erosion(m, np.ones((3, 3)))
    b = ndimage.binary_erosion(m, np.ones((3, 3)), iterations=4)
    g[m] = K[0]
    g[a] = K[2]
    g[a & ((L.X + L.Y) % 10 == 0)] = K[1]
    g[a & ~ndimage.binary_erosion(m, np.ones((3, 3)), iterations=2)] = K[3]
    g[b] = S[1]
    g[b & (L.ripple > 0.3)] = S[2]
