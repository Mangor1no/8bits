"""The ground of a region, painted: grass of drawn blades in three tones with scalloped edges, golden earth, cobbles, ploughed rows, cliffs of boulders with a
bright lip, wooden stairs up them, banks round the water, waterfalls. What lies where is the plan's (kit.Land); how it looks is all in here."""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from scipy.spatial import cKDTree

LIGHT = ['#5f6e37', '#747f41', '#7d8847', '#98a25c']                    # grass: the small tufts, the floor, where it is lighter, a tuft's tip. The floor keeps still, so that what stands on it is seen
SHADE = ['#4b5a34', '#5d693a', '#646f3e', '#7b864c']                    # at the foot of a cliff: as dark as every other shadow
TROD = ['#878549', '#949050', '#9f9a5a', '#b0aa6c']                     # grass that feet have pressed flat: one sees its light side
UNDER = ['#46562f', '#263f2b']                                          # round a patch of tall grass, which shades it, and under it: a gap between two tufts looks deep (maps/grass.py)
EARTH = ['#6c4028', '#926034', '#b38146', '#c49754', '#d0a862', '#e4c888']
COBBLE = ['#4a3c44', '#6e5c5c', '#8a766c', '#a18c7c', '#b8a48e', '#cdbba2']
FLAG = ['#423a40', '#675e5a', '#877e70', '#a1977f', '#bab095', '#d3cbae']                 # the beastkin's paving: flat stones as the hills give them,
JOINT = ['#3d4a2c', '#566738', '#71833f', '#90a04e']                                      # laid in moss
ROCK = ['#241a26', '#42301f', '#664828', '#8c6632', '#b18640', '#d2a850', '#eecb6c']
SOIL = ['#4e2e2a', '#6b4232', '#83543c', '#9a6848']
SAND = ['#86684a', '#ab8a5e', '#c4a574', '#d8bf8c', '#e5d1a2', '#f5eac8']                 # wet at its edge, wet, in its hollows, the floor, where it is lighter, its crests
NACRE = ['#8a7462', '#b8a794', '#d6cabb', '#e9e1d4', '#f8f3ea', '#ffffff']                # the merfolk's paving: rounds of shell in sand, some of them coral or sea glass
CRACK = ['#4a3a3a', '#77635a', '#98836c', '#ab967a', '#bba68a', '#d2bf9f']                # mud that has dried: its cracks, its plates, their edges curled up into the light
WHARF = ['#2c3446', '#46546a', '#5f6f84', '#7b8b9a', '#9ba8ae', '#c6cdc8']                # the quay's wall, and the kerb on it
WOOD = ['#3c2430', '#6a4028', '#94602f', '#bc843e', '#dfae5c']
PLAKA = ['#9a949a', '#aea49e', '#beb3a9', '#cbc1b6', '#d9d0c5', '#f6f3ec']                # the islands' paving: slabs of slate, and the whitewash that they draw into every joint,
ROSE, SLATE = ['#b39488', '#c4a698', '#d0b5a6', '#dfc9ba'], ['#9aa3b0', '#aab3be', '#b9c1c9', '#cbd1d6']      # one in six rosy, one in six blue
LIMED = ['#7f8cb0', '#aab6d0', '#ccd4e4', '#e6eaf2', '#f6f7f8', '#ffffff']                 # and whitewash on everything that keeps still: blue in its shade
LIQUID = {'ooze': ['#24423a', '#3a6a4c', '#4b8155', '#5d945c', '#84b26c', '#dcf0b0'], 'mud': ['#3c262a', '#583a30', '#6c4a38', '#7e5a42', '#a27c56', '#dcbc90'],         # its edge, under the far
          'suds': ['#4a748e', '#6f9fb8', '#88b6c8', '#a2c8d6', '#d2e6ee', '#ffffff'], 'flood': ['#2a5163', '#35687c', '#47828f', '#5b97a3', '#86bdc0', '#d8efe8'],
          'dew': ['#2f6076', '#3f7f96', '#5a9fb0', '#7cbac2', '#b6dfdc', '#ffffff']}       # bank, deep, shallow, the sky on it, a glint


GREEN, LIME, GLINT = LIGHT, '#bcc070', '#fff0c0'                          # what grows on the rocks; the bright rim of a cliff; the light on a pebble
SUMMER = dict(LIGHT=LIGHT, SHADE=SHADE, TROD=TROD, UNDER=UNDER, EARTH=EARTH, COBBLE=COBBLE, FLAG=FLAG, JOINT=JOINT, ROCK=ROCK, SOIL=SOIL, SAND=SAND, NACRE=NACRE, CRACK=CRACK, WHARF=WHARF, WOOD=WOOD, GREEN=GREEN, LIME=LIME, GLINT=GLINT, LIQUID=LIQUID, PLAKA=PLAKA, ROSE=ROSE, SLATE=SLATE, LIMED=LIMED)
# under snow: the same land in another set of colours. The snow is blue in its hollows, trodden on the ways, and lies on every ledge
WINTER = dict(LIGHT=['#c4d4f0', '#dbe6f8', '#ecf3fd', '#ffffff'], SHADE=['#9daad3', '#afb8da', '#bdc2df', '#cccce0'], TROD=['#aebcdc', '#bccae6', '#cad6ee', '#dee8f8'], UNDER=['#a9bedc', '#6f8cae'],
              EARTH=['#5c5474', '#857c98', '#a9a2b8', '#c4c0d0', '#d6d6e4', '#f2f4fc'], COBBLE=['#4a4660', '#6c6a86', '#8d8da6', '#a9abc2', '#c6cadc', '#eef2fb'],
              FLAG=['#4a4660', '#6c6a86', '#8d8da6', '#a9abc2', '#c6cadc', '#eef2fb'], JOINT=['#aebcdc', '#bccae6', '#dbe6f8', '#ffffff'],
              ROCK=['#221c30', '#3c3444', '#5c5058', '#80727a', '#a89ca2', '#dce6f6', '#ffffff'], SOIL=['#5e5068', '#8c7e92', '#c0bccf', '#e4eaf6'],
              SAND=['#7c7490', '#9c92a8', '#c6cade', '#dde6f6', '#ecf2fc', '#ffffff'], NACRE=['#8f92b4', '#a9b0cc', '#c8d0e4', '#dde4f2', '#eef3fb', '#ffffff'],
              CRACK=['#4a4260', '#6c6480', '#9a94ae', '#bab8cc', '#d4d8e8', '#f2f6fd'], WHARF=['#2c3048', '#464e6a', '#5f6a86', '#7f8ba4', '#c4d0e4', '#f4f8fe'],
              WOOD=['#3a2a3c', '#5e4642', '#8a6c5c', '#dfe8f6', '#ffffff'], GREEN=['#5a8a78', '#7eb0a0', '#c4d8ee', '#ffffff'], LIME='#ffffff', GLINT='#ffffff',
              PLAKA=['#7c80a2', '#9a9eba', '#b6bcd2', '#ccd2e4', '#dfe6f4', '#ffffff'], ROSE=['#8a86a6', '#a8a6c0', '#c2c2d6', '#d8dcec'], SLATE=['#7c86a8', '#969fbe', '#b0bad2', '#ccd6e8'], LIMED=['#7080ac', '#98a8ce', '#bccae4', '#dce6f6', '#f0f5fd', '#ffffff'],
              LIQUID={**LIQUID, 'mud': ['#4a3f58', '#64566c', '#7c6d82', '#93849a', '#b8acc0', '#f2f4fc'], **dict.fromkeys(('suds', 'flood', 'dew'), ['#7088ba', '#93abd6', '#b4c8e6', '#c8d8ee', '#e4eefa', '#ffffff'])})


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


def blades(h, w, seed, crowd=None):
    """Which tone each pixel of the grass has (0 to 3): one floor, and small tufts of two to four short blades that stand together in places."""
    rng = np.random.default_rng(seed)
    t = np.ones((h, w), np.int8)
    n = h * w // 95
    ys, xs = rng.integers(6, h - 2, n), rng.integers(4, w - 5, n)
    if crowd is not None:
        on = crowd[ys, xs] > 0.36 + 0.42 * rng.random(n)
        ys, xs = ys[on], xs[on]
    kind, big = rng.integers(0, 4, len(ys)), rng.random(len(ys))
    TUFTS = [((-2, 2), (0, 4), (2, 3)), ((-1, 3), (1, 2)), ((-3, 1), (-1, 3), (1, 4), (3, 2)), ((0, 3), (2, 2))]                    # (blade's place, its height)
    for i, tuft in enumerate(TUFTS):
        y, x = ys[kind == i], xs[kind == i]
        for dx, high in tuft:
            for j in range(high):
                t[y - j, x + dx] = 0
        tip = big[kind == i] < 0.45
        dx, high = max(tuft, key=lambda q: q[1])
        t[y[tip] - high + 1, x[tip] + dx] = 3
    return t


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
    border = (L.X < 80) | (L.X > L.w - 80) | (L.Y < 80) | (L.Y > L.h - 80)                        # (not where it runs over into the next region: maps/world.py)
    L.road &= ~((far > 26) & (L.wobble + 0.3 * L.ripple > 0.62) & ~L.soil & ~border)
    L.road = scallop(L.road & ~L.soil, 7, 5, L.seed + 40) | L.soil | L.stairs
    L.road &= ~L.water & ~solid & ~(L.face & ~L.stairs)
    L.cobble &= ~L.water & ~solid
    if L.flags:
        _whole_flags(L)
    if L.plaka:
        _whole_slabs(L)
    if L.nacre.any():
        _whole_rounds(L)
    L.lagoon &= ~L.cobble & ~L.walled & ~L.water & ~solid
    L.road &= ~L.lagoon | L.cobble
    L.cracked &= ~L.water & ~solid & ~L.road & ~L.cobble & ~L.face & ~L.sand & ~L.high
    if L.cracked.any():
        L.cracked = scallop(L.cracked, 9, 7, L.seed + 62) & ~L.water & ~solid & ~L.road & ~L.face
    L.road |= L.cobble
    L.grove = scallop(L.grove, 13, 10, L.seed + 41) & ~L.water


def paint(L, colours=SUMMER):
    """`L`: a Land with its plan laid out and its edges cut (edges). Gives the picture."""
    globals().update(colours)
    h, w = L.h, L.w
    solid = L.solid
    big = L.wobble + 0.35 * L.ripple
    crowd = ndimage.zoom(ndimage.gaussian_filter(np.random.default_rng(L.seed + 41).random((h // 12 + 2, w // 12 + 2)), 1.7), 12, order=1)[:h, :w]
    crowd = np.clip((crowd - 0.5) * 3.6 + 0.5, 0, 1)
    t = blades(h, w, L.seed + 42, crowd)
    t[(t == 1) & (big > 0.70)] = 2                                                                # lighter in places, never darker: that reads as a stain
    g = ramp(LIGHT)[t]
    _shade(L, g, t)
    _under(L, g)
    _trodden(L, g)
    grass = ~L.road & ~L.water & ~solid & ~L.face & ~L.sand & ~L.cracked & ~L.lagoon & ~L.walled
    if L.sand.any():
        _sand(L, g)
    if L.cracked.any():
        _cracks(L, g)
    _earth(L, g)
    if L.cobble.any():
        (_flags if L.flags else _plaka if L.plaka else _cobbles)(L, g)
    if L.nacre.any():
        _rounds(L, g)
    if L.soil.any():
        _furrows(L, g)
    _fringe(L, g, grass)
    if L.sand.any():
        _fringe(L, g, grass, L.sand & ~L.road & ~L.water, SAND)
    if L.cracked.any():
        _fringe(L, g, grass, L.cracked, CRACK)
    _liquids(L, g)
    _banks(L, g)
    if L.face.any():
        _cliffs(L, g)
    if L.quay.any():
        _wharf(L, g)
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


def _under(L, g):
    """Under tall grass the ground is dark, and round a patch a short fringe of it is shaded, more of it before the patch than behind."""
    rows, cols = np.nonzero(L.tall)
    if not len(rows):
        return
    from maps import grass
    h, w = L.h, L.w
    m = np.zeros((h, w), bool)
    xs, ys = grass.spots(cols, rows)
    for dy in range(-6, 4):
        half = int(9.5 * (1 - ((dy + 1.5) / 5.2) ** 2) ** 0.5) if abs(dy + 1.5) < 5.2 else 0
        for dx in range(-half, half + 1):
            y, x = ys + dy, xs + dx
            ok = (y >= 0) & (y < h) & (x >= 0) & (x < w)
            m[y[ok], x[ok]] = True
    rng = np.random.default_rng(L.seed + 57)
    r = rng.random((h // 9 + 2, w))
    r = np.repeat(np.clip(0.55 * r + 0.25 * np.roll(r, 1, 1) + 0.25 * np.roll(r, 2, 1), 0, 1), 9, 0)[:h]       # how long each blade of the fringe is, side by side
    dark, mid = m.copy(), m.copy()
    for i in range(1, 12):
        south = np.zeros_like(m)
        south[i:] = m[:-i]
        dark |= south & (i <= r * 8 - 0.6)
        mid |= south & (i <= r * 9 + 2.4)
        if i < 5:
            side = np.zeros_like(m)
            side[:, i:] |= m[:, :-i]
            side[:, :-i] |= m[:, i:]
            mid |= side & (i <= r * 6 - 0.4)
    g[mid], g[dark] = ramp(UNDER)[0], ramp(UNDER)[1]


def _trodden(L, g):
    """A lane in the grass: blades that lie, in short strokes along the ground, a few still up at its edges, and earth showing where most feet go."""
    m = L.trod & ~L.road & ~L.water & ~L.solid & ~L.face
    if not m.any():
        return
    h, w = m.shape
    m = scallop(m, 6, 4, L.seed + 53) & ~L.road & ~L.water & ~L.solid & ~L.face
    rng = np.random.default_rng(L.seed + 54)
    r, off = rng.random((h, w // 6 + 3)), rng.integers(0, 6, h)
    v = r[np.arange(h)[:, None], (np.arange(w)[None, :] + off[:, None]) // 6]                    # strokes that lie, 6 px long
    k = np.where(v < 0.07, 0, np.where(v < 0.90, 1, np.where(v < 0.985, 2, 3)))
    deep = ndimage.distance_transform_edt(m)
    g[m] = ramp(TROD)[k[m]]
    edge = m & (deep < 3) & (v < 0.55)                                                            # it frays out into the standing grass
    g[edge] = ramp(LIGHT)[np.minimum(3, k[edge] + 2)]
    bare = ndimage.binary_opening((deep > 8) & (L.wobble + 0.12 * L.ripple > 0.70), np.ones((3, 5)), iterations=4)      # (no dots of it: a place or none)
    bare = scallop(bare, 5, 3, L.seed + 55) & (deep > 6)
    g[bare] = ramp(EARTH)[np.where(v[bare] < 0.2, 2, np.where(v[bare] > 0.85, 4, 3))]
    rim_ = ndimage.binary_dilation(bare) & ~bare
    g[rim_] = ramp(TROD)[0]


def _earth(L, g):
    E = ramp(EARTH)
    m = L.road & ~L.cobble & ~L.soil
    rng = np.random.default_rng(L.seed + 44)
    h, w = m.shape
    r = rng.random((h, w // 5 + 3))
    off = rng.integers(0, 5, h)
    v = r[np.arange(h)[:, None], (np.arange(w)[None, :] + off[:, None]) // 5]                    # low waves, lying
    big = L.wobble * 0.5 + L.ripple * 0.2
    k = np.where(v + big * 0.25 < 0.07, 2, np.where(v + big * 0.25 > 0.955, 4, 3))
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


def _sand(L, g):
    """The beach: pale sand, lighter in broad patches, with the marks that the wind leaves in it, short bows with their light above and their shade below. Where the sea has just been it is wet, a band whose edge winds, and along
    that lies what the last wave left: a thin line of foam with gaps, a shell, a bit of weed."""
    S, m = ramp(SAND), (L.sand | L.lagoon) & ~L.road & ~L.cobble & ~L.water & ~L.face
    h, w = m.shape
    rng = np.random.default_rng(L.seed + 58)
    big = L.wobble * 0.7 + L.ripple * 0.12
    k = np.where(big > 0.30, 4, 3)
    d = ndimage.distance_transform_edt(~(L.sea | L.lagoon)).astype(np.float32)
    d = np.minimum(d, ndimage.distance_transform_edt(~L.water).astype(np.float32) * 2.1)                # (along a river less of it is wet)
    reach = 13 + 6 * np.sin(L.X * 0.023 + 1.7 * np.sin(L.Y * 0.031)) + 3 * np.sin(L.X * 0.071 + L.Y * 0.05) + L.ripple * 2.2
    wet = d < reach
    k[wet] = 2
    k[d < reach * 0.45] = 1
    g[m] = S[k[m]]
    line = m & wet & (d > reach - 1.3) & (np.sin(L.X * 0.19 + 2.2 * np.sin(L.Y * 0.11)) + np.sin(L.X * 0.043) > -0.35)
    g[line] = S[5]
    dry = ndimage.binary_erosion(m & ~wet, iterations=5)
    ys, xs = np.nonzero(dry & (rng.random((h, w)) < 0.0017))
    for y, x, q, n in zip(ys, xs, rng.random(len(ys)), rng.integers(7, 17, len(ys))):
        if y + 6 >= h or x + n + 2 >= w:
            continue
        if q < 0.84:                                                                             # a mark of the wind
            for i in range(n):
                v = y + int(round(2.4 * np.sin(np.pi * i / (n - 1)) * (1 if q < 0.42 else -1)))
                if 0 < v < h - 2 and m[v + 1, x + i]:
                    g[v, x + i] = S[5]
                    if 0 < i < n - 1:
                        g[v + 1, x + i] = S[2]
        else:                                                                                    # a pebble
            g[y:y + 2, x:x + 3] = S[5] if q < 0.93 else rgb('#a8a4a4')
            g[y + 2, x:x + 3] = S[1]
    ys, xs = np.nonzero(ndimage.binary_erosion(m, iterations=3) & (d > reach - 4) & (d < reach + 9) & (rng.random((h, w)) < 0.0016))
    for y, x, q in zip(ys, xs, rng.random(len(ys))):
        if y + 4 >= h or x + 5 >= w:
            continue
        if q < 0.5:                                                                              # a shell
            c, s = (('#f4e4d8', '#c89484'), ('#f2c8bc', '#b87468'), ('#e8e4ec', '#9a94ac'))[int(q * 6) % 3]
            g[y, x + 1:x + 3] = g[y + 1, x:x + 4] = rgb(c)
            g[y + 2, x:x + 4] = rgb(s)
        else:                                                                                    # weed
            for dx, dy in ((0, 0), (1, 1), (2, 1), (3, 0), (4, 1), (2, 2)):
                g[y + dy, x + dx] = rgb('#5a6a3c' if dx % 2 else '#40522f')


def _liquids(L, g):
    """What lies about in puddles. Each is one shape with one edge, however many were poured into it (kit.Land.liquids), and lies in a hollow of bare earth. We look into it at a
    slant: it is dark under its far bank, shines along the near one, is deeper in the middle, and the sky lies on it in long strokes."""
    for of, whole in L.liquids.items():
        C = ramp(LIQUID[of])
        lab, _ = ndimage.label(whole)
        for i, (sy, sx) in enumerate(ndimage.find_objects(lab)):
            y0, x0 = max(0, sy.start - 4), max(0, sx.start - 4)
            here = np.s_[y0:sy.stop + 4, x0:sx.stop + 4]
            m, out = lab[here] == i + 1, g[here]
            h, w = m.shape
            rng = np.random.default_rng(L.seed + x0 * 7 + y0)
            down, up = np.zeros((h, w), int), np.zeros((h, w), int)                               # how many of its pixels lie above and below each
            for y in range(1, h):
                down[y] = np.where(m[y], down[y - 1] + 1, 0)
            for y in range(h - 2, -1, -1):
                up[y] = np.where(m[y], up[y + 1] + 1, 0)
            far, rip = ndimage.distance_transform_edt(m), L.ripple[here]
            t = np.where(far > 6.5 + 4 * L.wobble[here], 2, 3)
            t[down <= 4 + rip * 1.6] = 1
            out[m] = C[t[m]]
            taken = np.zeros((h, w), bool)
            spots = np.argwhere(m & (far > 3.5) & (down > 6))
            for k in rng.permutation(len(spots))[:60]:                                            # the sky
                y, x = spots[k]
                n = int(rng.integers(5, 14))
                a, b = max(1, x - n // 2), min(w - 1, x + n // 2)
                if m[y, a:b].all() and far[y, a:b].min() > 2 and not taken[max(0, y - 4):y + 5, max(0, a - 4):b + 4].any():
                    out[y, a:b] = C[4]
                    if n > 8:
                        out[y, a + 2:a + 4] = C[5]
                        out[y + 1, a + 3:b - 1] = C[3]
                    taken[y - 1:y + 2, a:b] = True
            if of in ('ooze', 'suds'):                                                            # bubbles, on the ooze a few, of suds whole banks along the edges
                foam = m & (far > 1) & (L.wobble[here] + rip * 0.5 > 0.28) if of == 'suds' else None
                spots = np.argwhere(foam if foam is not None else m & (far > 5))
                for k in rng.permutation(len(spots))[:len(spots) if foam is not None else max(2, int(m.sum()) // 420)]:
                    y, x = spots[k]
                    r = int(rng.integers(1, 3)) + (foam is not None)
                    if y < r + 1 or x < r + 1 or y + r + 2 > h or x + r + 2 > w or taken[y - r:y + r + 1, x - r:x + r + 1].any() or not m[y - r:y + r + 1, x - r:x + r + 1].all():
                        continue
                    for v in range(-r, r + 1):
                        for u in range(-r, r + 1):
                            q = (u + 0.2) ** 2 + (v * 1.15) ** 2
                            if q <= (r + 0.4) ** 2:
                                edge = q > (r - 0.6) ** 2
                                out[y + v, x + u] = C[(4 if u + v < 1 else 1) if edge else 5 if u + v < 0 or foam is not None else 3]
                    taken[y - r:y + r + 1, x - r:x + r + 1] = True
            out[m & (up <= 1) & (rip > -0.45) & ~ndimage.binary_dilation(L.sea[here], iterations=3)] = C[4]        # its near edge is wet
            line = ndimage.binary_dilation(m) & ~m & ~L.sea[here]
            out[line] = C[0]


def _whole_flags(L):
    """Which flat stones lie there: only whole ones, those that are more in than out. So a paved place has no cut edge, it peters out stone by stone, and the way up to a door is a row of them."""
    near = ndimage.binary_dilation(L.cobble, iterations=13) & ~L.water & ~L.solid & ~(L.face & ~L.stairs)
    ys, xs = np.nonzero(near)
    n, far, u, v = stones(ys, xs, 20, 0.64, L.seed + 45, 0.36)
    m = n.max() + 1
    part = np.bincount(n, L.cobble[ys, xs], m) / np.maximum(1, np.bincount(n, minlength=m))
    keep = part[n] > 0.52
    L.cobble[:] = False
    L.cobble[ys[keep], xs[keep]] = True
    L.slabs = ys[keep], xs[keep], n[keep], far[keep], u[keep], v[keep]


def _flags(L, g):
    """Each stone has its own tone, light along its upper left edge and a dark one below, for it lies a finger's breadth over the moss; some are cracked, on some the moss has come further."""
    C, J = ramp(FLAG), ramp(JOINT)
    ys, xs, n, far, u, v = L.slabs
    on = L.cobble[ys, xs] & ~L.water[ys, xs] & ~L.stairs[ys, xs]
    ys, xs, n, far, u, v = ys[on], xs[on], n[on], far[on], u[on], v[on]
    rng = np.random.default_rng(L.seed + 46)
    m = n.max() + 1
    own, turn, off = rng.integers(0, 100, m)[n], (rng.random(m) * np.pi)[n], ((rng.random(m) - 0.5) * 0.7)[n]
    spot = (np.sin(xs * 12.9898 + ys * 78.233) * 43758.5453) % 1
    k = 3 + (own > 76).astype(int) - (own < 24)
    lean = -u * 0.75 - v * 1.15
    rim = far < 4.3
    k = np.where(rim & (lean > 0.35), k + 1, np.where(rim & (lean < -0.35), k - 1, k))
    k = np.where((spot > 0.955) & ~rim, k - 1, k)
    crack = (own % 11 == 3) & (np.abs(u * np.cos(turn) + v * np.sin(turn) - off) < 0.055)
    k = np.where(crack, 1, k)
    g[ys, xs] = C[np.clip(k, 1, 5)]
    low = (far < 2.9) & (lean < 0)
    g[ys[low], xs[low]] = C[0]
    wet = (ndimage.zoom(rng.random((L.h // 14 + 2, L.w // 14 + 2)), 14, order=1)[:L.h, :L.w][ys, xs] + 0.35 * (1 - np.clip(far / 8, 0, 1)) + (spot - 0.5) * 0.2) > 1.02
    gap = (far < 1.9) | wet & (far < 9)
    tone = np.where(spot > 0.80, 3, np.where(spot > 0.42, 2, np.where(spot > 0.14, 1, 0)))
    g[ys[gap], xs[gap]] = J[tone[gap]]


def _whole_slabs(L):
    """The islands' paving: which slabs lie there, whole ones only."""
    near = ndimage.binary_dilation(L.cobble & ~L.nacre, iterations=10) & ~L.nacre & ~L.water & ~L.solid & ~L.walled & ~(L.face & ~L.stairs)
    ys, xs = np.nonzero(near)
    n, far, u, v = stones(ys, xs, 14, 0.70, L.seed + 45, 0.27)
    m = n.max() + 1
    part = np.bincount(n, L.cobble[ys, xs], m) / np.maximum(1, np.bincount(n, minlength=m))
    keep = (part[n] > 0.52) | L.quay[ys, xs]
    L.cobble[~L.nacre] = False
    L.cobble[ys[keep], xs[keep]] = True
    L.slabs = ys[keep], xs[keep], n[keep], far[keep], u[keep], v[keep]


def _plaka(L, g):
    """Slabs of slate, each of its own grey, now and then a rosy or a blue one, and in the joints, as broad as a hand, fresh whitewash; they draw it along the edge, too, so that one finds home at night."""
    C = ramp(PLAKA)
    ys, xs, n, far, u, v = L.slabs
    on = L.cobble[ys, xs] & ~L.water[ys, xs] & ~L.stairs[ys, xs]
    ys, xs, n, far, u, v = ys[on], xs[on], n[on], far[on], u[on], v[on]
    own = np.random.default_rng(L.seed + 46).integers(0, 120, n.max() + 1)[n]
    spot = (np.sin(xs * 12.9898 + ys * 78.233) * 43758.5453) % 1
    lean = -u * 0.75 - v * 1.15
    k = 2 + (own % 10 > 5).astype(int) - (own % 10 < 2)
    rim = far < 4.6
    k = np.where(rim & (lean > 0.40), k + 1, np.where(rim & (lean < -0.40), k - 1, k))
    k = np.where((spot > 0.965) & ~rim, k - 1, k)
    g[ys, xs] = C[np.clip(k, 0, 4)]
    for c, pick in ((ramp(ROSE), own % 9 == 1), (ramp(SLATE), own % 9 == 4)):
        g[ys[pick], xs[pick]] = c[np.clip(k[pick], 0, 3)]
    joint = (far < 2.0) | (far < 4.4) & (np.hypot(u, v) > 1.02)                                     # (round at their corners: everybody has walked here)
    g[ys[joint], xs[joint]] = C[5]
    m = L.cobble & ~L.nacre & ~L.stairs
    out = ~m & ~L.stairs & ~L.walled & ~L.water
    edge = m & ndimage.binary_dilation(out, np.ones((3, 3)), iterations=2)
    g[edge] = C[5]
    line = out & np.roll(m, 1, 0)                                                                 # it lies a finger's breadth over the sand
    g[line] = C[0]
    line = out & (np.roll(m, 1, 1) | np.roll(m, -1, 1)) & ~line
    g[line] = C[2]


def _whole_rounds(L):
    """Of the paving of shells, too, only whole pieces lie there (as in `_whole_flags`)."""
    near = ndimage.binary_dilation(L.cobble & L.nacre, iterations=11) & L.nacre & ~L.water & ~L.solid & ~(L.face & ~L.stairs)
    ys, xs = np.nonzero(near)
    n, far, u, v = stones(ys, xs, 15, 0.70, L.seed + 64, 0.26)
    m = n.max() + 1
    part = np.bincount(n, L.cobble[ys, xs], m) / np.maximum(1, np.bincount(n, minlength=m))
    keep = (part[n] > 0.52) & ~L.lagoon[ys, xs] | L.quay[ys, xs]                                  # (a platform is paved right to its edge)
    L.cobble[L.nacre] = False
    L.cobble[ys[keep], xs[keep]] = True
    L.rounds = ys[keep], xs[keep], n[keep], far[keep], u[keep], v[keep]


def _rounds(L, g):
    """Rounds of shell, laid in sand: pale, each with its light along the upper left and a ring or two as a shell grows; one in nine is of coral or of sea glass, ground smooth by those who walk on it."""
    C, S = ramp(NACRE), ramp(SAND)
    ys, xs, n, far, u, v = L.rounds
    on = L.cobble[ys, xs] & ~L.water[ys, xs]
    ys, xs, n, far, u, v = ys[on], xs[on], n[on], far[on], u[on], v[on]
    own = np.random.default_rng(L.seed + 65).integers(0, 100, n.max() + 1)[n]
    lean = -u * 0.75 - v * 1.15
    k = 3 + (own > 70).astype(int) - (own < 26)
    k = np.where((far < 4) & (lean > 0.3), k + 1, np.where((far < 4) & (lean < -0.3), k - 1, k))
    ring = np.abs(np.hypot(u, v) - 0.34) < 0.07
    k = np.where(ring & (own % 3 == 0), k - 1, k)
    g[ys, xs] = C[np.clip(k, 1, 5)]
    for i, tones in enumerate((('#b0655c', '#d68f80', '#f0bda8'), ('#4f8f8c', '#7cb8ae', '#b4dccc'), ('#5a86a8', '#8ab4cc', '#c0dce6'), ('#b08a4c', '#d8b878', '#f0dcac'))):
        here = own == i * 24 + 7
        t = np.clip(k - 2, 0, 2)
        g[ys[here], xs[here]] = np.array([rgb(c) for c in tones])[t[here]]
    low = (far < 2.8) & (lean < 0)
    g[ys[low], xs[low]] = C[0]
    gap = far < 1.7
    g[ys[gap], xs[gap]] = np.where(L.quay[ys[gap], xs[gap]][:, None], C[1], S[2])


def _cracks(L, g):
    """Mud that has dried: plates with their edges curled up, one dark line between each two, in broad patches paler where it has been dry the longest; here and there a reed that stayed."""
    C = ramp(CRACK)
    ys, xs = np.nonzero(L.cracked)
    xs_, ys_ = xs + (3 * np.sin(ys * 0.21)).astype(int), ys + (2.4 * np.sin(xs * 0.17)).astype(int)
    n, far, u, v = stones(ys_, xs_, 37, 0.62, L.seed + 66, 0.46)
    own = np.random.default_rng(L.seed + 67).integers(0, 100, n.max() + 1)[n]
    big = (L.wobble * 0.8 + L.ripple * 0.15)[ys, xs]
    k = 3 + (big > 0.30).astype(int) - (own < 18)
    lean = -u * 0.7 - v * 1.1
    k = np.where((far < 3.2) & (lean > 0.45), k + 1, np.where((far < 3.0) & (lean < -0.35), k - 1, k))                       # (a thin plate, curled a little: no stone)
    spot = (np.sin(xs * 12.9898 + ys * 78.233) * 43758.5453) % 1
    k = np.where((spot > 0.985) & (far > 4), k - 1, k)
    k = np.where(far < 1.5, 0, k)
    fine = (own % 3 == 1) & (np.abs(u * np.cos(own) + v * np.sin(own) + 0.10 * np.sin(u * 7)) < 0.045) & (far > 1.5)            # a fine crack across
    k = np.where(fine, 1, k)
    g[ys, xs] = C[np.clip(k, 0, 5)]


def _wharf(L, g):
    """The quay: a kerb of long stones wherever its paving ends at the water, and under its near edge the wall, in courses, dark and green where the tide reaches."""
    C = ramp(WHARF)
    edge = ndimage.binary_dilation(L.water | L.walled | L.lagoon, np.ones((3, 3)), iterations=6 if not L.low.any() else 4) & L.quay
    line = ndimage.binary_dilation(~edge & L.quay, np.ones((3, 3))) & edge
    along = np.where(np.roll(L.walled | L.water, -1, 0) | np.roll(L.walled | L.water, -5, 0) | np.roll(L.water, 5, 0), L.X, L.Y)            # its joints run across it, whichever way it goes
    g[edge] = C[5]
    g[edge & (along % 19 == 0)] = C[3]
    g[line] = C[3]
    lip = L.quay & (np.roll(L.walled, -1, 0) | np.roll(L.water, -1, 0))
    g[lip] = C[4]
    f = L.walled
    down = np.zeros(f.shape, np.int32)
    for y in range(1, f.shape[0]):
        down[y] = np.where(f[y], down[y - 1] + 1, 0)
    row = (down - 1) // 6
    x = L.X + row * 9
    n = (np.sin((x // 17) * 12.9898 + row * 78.233) * 43758.5453) % 1
    k = np.where(n > 0.66, 3, np.where(n < 0.24, 1, 2)) + (row == 0)
    k = np.where(((down - 1) % 6 == 5) | (x % 17 == 0), 0, np.where((down - 1) % 6 == 0, k + 1, k))
    k = np.where(down <= 2, 0, k)                                                                 # the shade of its kerb
    g[f] = C[np.clip(k, 0, 5)][f]
    if L.low.any():
        t = f & L.low
        g[t] = C[np.where(down <= 1, 2, np.where((L.X + row * 9) % 21 == 0, 2, np.where(down > 5, 2, 3)))][t]
    wet = f & ~L.low & (down > 11 + 1.6 * np.sin(L.X * 0.21) + L.ripple * 2)
    g[wet] = (g[wet] * 0.60 + np.array(rgb('#1f3c38')) * 0.40).astype(int)
    weed = wet & ((np.sin(L.X * 1.7 + 2 * np.sin(L.X * 0.37)) > 0.2) & (down < 17))
    g[weed] = rgb('#3c6248')


def _cobbles(L, g):
    C = ramp(COBBLE)
    ys, xs = np.nonzero(L.cobble & ~L.nacre)
    if not len(ys):
        return
    n, far, u, v = stones(ys, xs, 9.5, 0.76, L.seed + 45, 0.16)
    rng = np.random.default_rng(L.seed + 46)
    own = rng.integers(0, 100, n.max() + 1)[n]
    k = np.where(own < 16, 2, np.where(own > 84, 4, 3))
    k = np.where(-u - v * 1.2 > 0.75, k + 1, np.where(u + v * 1.2 > 0.85, k - 1, k))
    k = np.where(far < 1.15, 1, k)
    g[ys, xs] = C[np.clip(k, 0, 5)]
    m = L.cobble & ~L.nacre                                                                       # a kerb of longer stones round it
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


def _fringe(L, g, grass, road=None, of=None):
    """The grass lies higher than the earth: it hangs over it with a shade below, and stands up before it in blades."""
    rng = np.random.default_rng(L.seed + 47)
    E, road = ramp(of or EARTH), L.road & ~L.cobble if road is None else road                     # (of sand, too)
    h, w = road.shape
    hang, up = rng.integers(1, 5, w), rng.integers(1, 6, w)
    G = ramp(LIGHT)
    ys, xs = np.nonzero(grass[:-10] & road[1:-9])
    for y, x in zip(ys, xs):
        n = int(hang[(x + y * 7) % w])
        g[y:y + 1 + n, x] = G[0]
        g[max(0, y - 1), x] = G[1]
        g[y + 1 + n, x] = E[0]
        g[y + 2 + n:y + 4 + n, x] = E[1]
        g[y + 4 + n, x] = E[2]
    ys, xs = np.nonzero(road[:-1] & grass[1:])
    for y, x in zip(ys, xs):
        n = int(up[(x + y * 5) % w])
        g[max(0, y + 1 - n):y + 2, x] = G[2]
        g[max(0, y + 1 - n), x] = G[3]
        g[min(h - 1, y + 2), x] = G[0]
    for s in (1, -1):
        e = grass & np.roll(road, s, 1)
        g[e] = G[0]
        g[np.roll(e, -s, 1) & road] = E[1]


def _banks(L, g):
    """The shore. North of the water one looks at the bank: brown earth that goes down to it, uneven, with roots and stones in it, and grass that hangs over its edge. On the near side the
    ground is only wet. No light line runs round the water: that would make a plate of it."""
    W, E = L.water, ramp(EARTH)
    if not W.any():
        return
    land = ~W & ~L.solid & ~(L.face & ~L.road)
    rng = np.random.default_rng(L.seed + 48)
    h, w = W.shape
    x = np.arange(w) + L.X[0, 0]
    high = (5.6 + 1.7 * np.sin(x * 0.31 + 2 * np.sin(x * 0.07)) + 1.1 * np.sin(x * 0.83)).astype(int)
    root, stone = (x * 7919 % 23) == 0, (x * 104729 % 61) == 0
    near = np.zeros_like(W)                                                                       # wet ground: more of it on the near side
    long = (2.2 + 1.3 * np.sin(x * 0.37 + 1.5 * np.sin(x * 0.11)))[None, :] + L.ripple * 1.2
    for i in range(1, 6):
        near[i:] |= W[:-i] & (i <= long[i:])
        if i < 4:
            near[:, i:] |= W[:, :-i] & (i <= long[:, i:] - 0.6)
            near[:, :-i] |= W[:, i:] & (i <= long[:, :-i] - 0.6)
    near &= land & ~L.sand                                                                        # (a beach has no bank: `_sand`)
    g[near] = (g[near] * 0.55 + E[1] * 0.45 * 0.82).astype(int)
    for s, ax in ((1, 0), (1, 1), (-1, 1)):
        e = land & ~L.sand & np.roll(W, s, ax)
        g[e] = E[0]
    ys, xs = np.nonzero((land & ~L.sand)[:-14] & W[1:-13])
    for y, i in zip(ys, xs):
        a = max(1, y + 1 - high[i])
        n = y + 1 - a
        g[a - 1, i] = ramp(UNDER)[0] if not L.road[a - 1, i] else E[2]
        g[a, i] = E[0]
        g[a + 1:a + 1 + max(1, n // 2), i] = E[2]
        g[a + 1 + max(1, n // 2):y + 1, i] = E[1]
        g[y, i] = E[0]
        if root[i]:
            g[a:y + 1, i] = E[0]
        elif stone[i] and n > 4 and i + 3 < w:
            g[a + 2:a + 4, i:i + 3] = E[4]
            g[a + 4, i:i + 3] = E[0]


def _steps(L, g):
    """Stairs up a wall of rock: steps of stone, each of a few slabs, worn hollow in the middle, between two rows of boulders that wind with the rock beside them ("I don't like this stair, change it": until then it was a
    ladder of planks, as flat as a floor, cut off straight on both sides)."""
    C, R, green = ramp(COBBLE), ramp(ROCK), ramp(GREEN)
    lab, n = ndimage.label(L.stairs)
    for i, (sy, sx) in enumerate(ndimage.find_objects(lab)):
        h, w = sy.stop - sy.start, sx.stop - sx.start
        if L.limed[sy, sx].any():
            _white_steps(L, g, sy, sx)
            continue
        out, rng, mid, high = g[sy, sx], np.random.default_rng(L.seed + 90 + i), (w - 1) / 2, 9
        rows = h // high + 2
        cuts = [np.cumsum(rng.integers(13, 25, w // 12 + 3)) - int(rng.integers(0, 12)) for _ in range(rows)]
        own = rng.random((rows, w // 12 + 6))
        for x in range(w):
            sag = 1.7 * (1 - ((x - mid) / (w / 2)) ** 2)
            for y in range(h):
                j, q = divmod(max(0, int(y - sag + 2)), high)
                s = int(np.searchsorted(cuts[j], x, 'right'))
                k = (2, 3, 3, 3, 3, 5, 2, 1, 0)[q]
                if 0 < q < 5:                                                                # what one treads on
                    k += int(own[j, s] > 0.72) - int(own[j, s] < 0.16) + int(rng.random() > 0.955)
                if x in cuts[j] and q != 8:                                                  # the joint between two slabs
                    k = 1 if q < 6 else 0
                elif x + 1 in cuts[j] and 0 < q < 5:
                    k = max(2, k - 1)
                out[y, x] = C[max(0, min(5, k))]
        for side in (0, 1):                                                                  # the boulders at both its sides, the near ones last
            y = -3.0
            while y < h - 3:
                ry, rx = rng.uniform(5.5, 8.5), rng.uniform(5.0, 8.0)
                cx, cy = (1.5 if side == 0 else w - 2.5) + rng.uniform(-1.5, 1.5), y + ry
                Y, X = np.mgrid[max(0, int(cy - ry - 1)):min(h, int(cy + ry + 2)), max(0, int(cx - rx - 1)):min(w, int(cx + rx + 2))]
                u, v = (X - cx) / rx, (Y - cy) / ry
                d, l = np.hypot(u, v), -0.8 * u - 1.1 * v
                tone = np.where(l > 0.75, 5, np.where(l > 0.25, 4, np.where(l > -0.45, 3, 2)))
                here = out[Y[:, 0][0]:Y[:, 0][-1] + 1, X[0][0]:X[0][-1] + 1] if Y.size else None
                if here is not None:
                    here[d < 1.14] = R[0]
                    here[d < 1] = R[tone][d < 1]
                y += ry * 1.55
        for _ in range(h // 14):                                                             # moss in the corners
            j, side = int(rng.integers(0, max(1, h // high))), int(rng.integers(0, 2))
            x, y = (int(rng.integers(7, 13)) if side == 0 else w - int(rng.integers(8, 14))), j * high + 1
            for a in range(int(rng.integers(3, 6))):
                for b in range(int(rng.integers(1, 3))):
                    if 0 <= x + a < w and y + b < h:
                        out[y + b, x + a] = green[1 if b else 2]


def _limed(L, g):
    """The wall of a terrace: a broad white cap on it, whitewash over rough stone, blue in its own shade and at its foot; where it bends round to the east it turns away from the light."""
    C = ramp(LIMED)
    F = L.limed & ~L.stairs & ~L.water
    h, w = F.shape
    d, f = L.depth, L.foot
    edge = np.where(L.face & L.limed | L.stairs, 0, L.high).astype(np.float32)
    top = np.zeros((h, w), np.float32)                                                           # the height of the wall's upper edge in each column, smoothed: which way the wall looks there
    yy = L.Y - d
    yy = np.where(F, yy, 0)
    gx = np.zeros((h, w), np.float32)
    gx[:, 6:-6] = np.where(F[:, 6:-6] & F[:, 12:] & F[:, :-12], yy[:, 12:] - yy[:, :-12], 0)
    gx = ndimage.uniform_filter1d(gx, 9, axis=1)
    soft = ((np.sin((L.X // 5) * 31.7 + (L.Y // 4) * 17.3) * 43758.5453) % 1 - 0.5) * 7
    k = np.where(gx + soft < -7, 2, np.where(gx + soft > 7, 4, 3))                                 # (its edge rises to the right: it looks east)
    patch = np.sin((L.X // 9) * 12.9898 + (L.Y // 5) * 78.233) * 43758.5453 % 1
    k = np.where((patch > 0.90) & (d > 9), k + 1, k)
    k = np.where((patch < 0.045) & (d > 12) & (f > 8), k - 1, k)
    k = np.where(f <= 7, k - 1, k)
    k = np.where(d <= 6, 5, k)
    k = np.where((d > 6) & (d <= 8), 1, k)
    k = np.where((d > 8) & (d <= 11), np.minimum(k, 2), k)
    k = np.where(f <= 1, 0, k)
    g[F] = C[np.clip(k, 0, 5)][F]
    rim_ = L.high & ~L.stairs & (np.roll(F & (d <= 2), -1, 0) | np.roll(F & (d <= 2), -2, 0) | np.roll(F & (d <= 2), -3, 0))
    g[rim_] = C[5]
    line = L.high & ~L.stairs & ~rim_ & np.roll(rim_, -1, 0)
    g[line] = C[1]


def _white_steps(L, g, sy, sx):
    """Steps of stone under whitewash: the edge of each in the full light, and a low wall on both sides to hold on to."""
    C = ramp(LIMED)
    h, w = sy.stop - sy.start, sx.stop - sx.start
    out = g[sy, sx]
    for y in range(h):
        q = (y + 2) % 9
        out[y, :] = C[(5, 4, 4, 4, 4, 4, 2, 2, 1)[q]]
        if 0 < q < 6:
            for x in range(9, w - 9, 1):
                if (x * 7 + (y // 9) * 31) % 47 in (0, 1, 2, 3, 4) and q in (3, 4):
                    out[y, x] = C[3]
    for x in range(8):
        for X, side in ((x, 0), (w - 1 - x, 1)):
            out[:, X] = C[(1, 5, 5, 5, 4, 4, 3, 1)[x]] if side == 0 else C[(1, 4, 5, 5, 5, 4, 3, 1)[x]]


def _cliffs(L, g):
    """Boulders, round and lit from the top left; a lip of lit earth and bright grass over them, rubble at the foot; stairs of stone. Nothing grows in the wall itself ("I don't like these grasses on the rock wall, it
    looks fake")."""
    R = ramp(ROCK)
    if L.limed.any():
        _limed(L, g)
    F = L.face & ~L.stairs & ~L.water & ~L.limed
    h, w = F.shape
    depth, foot = L.depth, L.foot
    rng = np.random.default_rng(L.seed + 50)
    ys, xs = np.nonzero(F)
    n, far, u, v = stones(ys, xs, 13, 0.80, L.seed + 51, 0.42)
    own = rng.normal(0, 0.45, n.max() + 1)[n]
    d, f = depth[ys, xs], foot[ys, xs]
    l = 2.7 + own - 0.85 * u - 1.0 * v - 1.15 * L.down[ys, xs] + rng.normal(0, 0.16, len(ys)) + 0.4 * L.wobble[ys, xs]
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
    for y, x in zip(*np.nonzero(F & (depth > 0) & (depth <= 1))):
        q = int(hang[(x + y) % w])
        g[y:y + q, x] = green[2]
        g[min(len(g) - 1, y + q), x] = green[0]
        g[max(0, y - 1), x] = lime
        g[max(0, y - 2), x] = green[3]
    # its other edges: a line of light grass, so that one sees where the high ground ends
    m = L.high & ~L.road & ~L.water
    out = L.face & (L.depth < 4) & ~L.limed                                                                  # (only where rock begins: at its back a hill runs out into the meadow)
    e = m & (np.roll(out, 1, 1) | np.roll(out, -1, 1))
    e2 = m & (np.roll(out, 2, 1) | np.roll(out, -2, 1)) & ~e
    g[e] = ramp(EARTH)[2]
    g[e2] = lime
    top = m & np.roll(out, 1, 0)
    g[top] = green[3]
    # rubble
    pick = np.nonzero(np.roll(F, 3, 0) & ~F & ~L.stairs & ~L.water & (rng.random((h, w)) < 0.05))
    for y, x in zip(*pick):
        q = int(rng.integers(2, 5))
        if y + 6 >= h or x + 8 >= w:
            continue
        g[y:y + q, x:x + q + 2] = R[3]
        g[y, x:x + q + 1] = R[5]
        g[y + q, x:x + q + 2] = R[0]
        g[y:y + q, x + q + 2] = R[1]
    if L.stairs.any():
        _steps(L, g)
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
