"""What Mossback Hills is built of, drawn for this game: houses under the turf with round doors, the tortoise-folk's houses under shells, felt tents, the chief's hall, doors in a cliff,
carved posts, the border fence and the holes it once stood in, the Hearth, the Shrine of Dawn, and Bramble, who looks like a hill. And what stands in the camps there. As on the other maps the
light comes from above, people's measure holds (a door is 46 high), and every thing ends in a dark line of its own colour (edge)."""
import functools
import math

import numpy as np
from PIL import Image
from scipy import ndimage

from maps import campkit as C
from maps import flora as F
from maps import goods
from maps import houses as Q
from maps import pieces as P
from maps.kit import makers, named, noise, rgb, trim
from maps.life import HAY, LINE, WOOD, Pad, grid
from maps.slant import SLANT
from maps.slant import Pad as Slanted

TURF = ['#2d3a2c', '#42522f', '#5a6a38', '#717e43', '#8a9550', '#a6b062', '#c6ca80']      # the meadow's own grass, grown on a roof: darker in its depth, lighter where the sun lies
ROCK = ['#211d28', '#3b3533', '#5b5243', '#7f7455', '#a39668', '#c6b881', '#e6d9a4']      # the hills' stone: weathered, a little green in it
HEARTH = ['#5a241c', '#8e3f22', '#c8642e', '#ea8c4a', '#f8c088']                          # the tribes' orange
FELT = ['#6a5848', '#a08a70', '#cdb894', '#e6d8b8', '#f8f0da']
SHELL = ['#2a2822', '#48422e', '#6b623e', '#8c8152', '#ada068', '#cdc08c']
SKIN = ['#3e4a30', '#5e6a44', '#849462', '#a4b47a', '#c4d49a']                            # Bramble's
OAK, PANE, FRAME = F.BARK, P.PANE, Q.FRAME
HONEY = ['#5a2c18', '#9c5a1c', '#cc8a24', '#e8b040', '#fad87c', '#fff6cc']
CARROT = ['#7a2c1a', '#c8561e', '#ee8432', '#ffb468']


def canvas(w, h):
    a = np.zeros((h, w, 4), np.uint8)
    Y, X = np.mgrid[0:h, 0:w] + 0.5

    def lay(m, c):
        a[m] = (*(rgb(c) if isinstance(c, str) else c), 255)
    return a, Y, X, lay


def tint(a, m, k):
    """As houses.House._dim: a soft shade, or a light, on what is drawn already. What is glass keeps its colours, or it would not burn at night."""
    k = Q.soft(k)
    m = m & (a[..., 3] > 0)
    m[m] = ~P.PANES(a[m][None])[0]
    a[m, :3] = np.clip(a[m, :3] * np.array([k, k * 0.98, min(1, k + 0.06) if k < 1 else k]), 0, 255)


def edge(a, roofs=None, room=2):
    """The picture with a dark line round it, as the houses have; `roofs`: where snow lies."""
    a = np.pad(a, ((room, room), (room, room), (0, 0)))
    on = a[..., 3] > 0
    near, out = np.zeros(a.shape[:2] + (3,)), np.zeros_like(on)
    for s in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        m = np.roll(on, s, (0, 1)) & ~on
        near[m] = np.roll(a[..., :3], s, (0, 1))[m]
        out |= m
    a[out, :3] = near[out] * 0.25 + np.array([26, 10, 24])
    a[out, 3] = 255
    im = Image.fromarray(a, 'RGBA')
    x0, y0, x1, y1 = im.getbbox()
    im = im.crop((x0, y0, x1, y1))
    if roofs is not None:
        im.roofs = np.pad(roofs, room)[y0:y1, x0:x1]
    return im, x0 - room, y0 - room


# ---- grass on a roof

BLADES = [((-2, 3), (0, 5), (2, 4)), ((-1, 4), (1, 3)), ((-3, 2), (-1, 4), (1, 5), (3, 3)), ((0, 4), (2, 3))]


def turf(a, m, l, seed, thick=0.55):
    """Grass that grows over `m`, in tufts, each before the one above it. `l`: how much light falls there, 0 to 1."""
    rng = np.random.default_rng(seed)
    h, w = m.shape
    R = np.array([rgb(c) for c in TURF], np.uint8)
    k = np.clip(np.round(l * 4.6 - 0.1 + (noise((h + 8, w + 8), 9, seed)[:h, :w] - 0.5) * 1.5).astype(int), 1, 5)
    a[m, :3], a[m, 3] = R[k[m]], 255
    for y in range(0, h, 3):
        x = rng.uniform(0, 6)
        while x < w - 1:
            X = int(x)
            if m[y, X] and rng.random() < thick:
                q = int(np.clip(k[y, X] + rng.integers(0, 2), 1, 5))
                for dx, n in BLADES[int(rng.integers(4))]:
                    for j in range(n):
                        u, v = X + dx + (0 if j < n - 2 else (dx > 0) - (dx < 0)), y - j
                        if 0 <= u < w and 0 <= v < h:
                            a[v, u] = (*R[q - 1 if j == 0 else min(6, q + 1) if j == n - 1 else q], 255)
            x += rng.uniform(4, 8)


def blooms(a, m, seed, n, kinds=(('#f4efe0', '#f0c050'), ('#e8b04b', '#fff0a8'), ('#d8604e', '#ffd268'))):
    """Small flowers that came up there by themselves: four petals round a light eye."""
    rng = np.random.default_rng(seed + 5)
    ys, xs = np.nonzero(ndimage.binary_erosion(m, iterations=4))
    taken = []
    for i in rng.permutation(len(ys)):
        if len(taken) >= n:
            break
        y, x = int(ys[i]), int(xs[i])
        if any(abs(x - u) < 9 and abs(y - v) < 7 for u, v in taken):
            continue
        taken.append((x, y))
        c = kinds[int(rng.integers(len(kinds)))]
        a[y + 1:y + 4, x, :3] = rgb(TURF[1])
        for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1)):
            a[y + dy, x + dx] = (*rgb(c[0]), 255)
        a[y, x] = (*rgb(c[1]), 255)


DEEP, CUT = 0.44, 0.58                                                                    # a mound: how far it goes back from its middle, as a part of its width, and how far before that it is cut off upright


def rise(u, v, h, pw=2.3, q=0.72):
    """How high a mound of the height h is, so far out from its middle (1: where it ends)."""
    return h * np.clip(1 - np.hypot(u, v) ** pw, 0, None) ** q


def back(u, w, deep=DEEP, cut=CUT):
    """So far up the picture its foot line lies there (px): the foot of a mound is round, and its sides stand further back."""
    ry = w * deep
    return SLANT * np.maximum(0, ry * cut - ry * np.sqrt(np.clip(1 - u * u, 0, 1)))


def dome(X, Y, cx, foot, w, h, pw=2.3, q=0.72, deep=DEEP, cut=CUT):
    """A mound as one sees it from 25 degrees above ("Remember the 25 deg top-down rule"): (where it is, where the light lies on it, how far out, 0 to 1). It is a real body, `w` wide and `h` high, and goes `deep` * w back from
    its middle. What lies further than `cut` of that before its middle is cut off: there its front is built, on the line `foot`. Of its back one sees as much as the slant shows, and its foot runs up the picture at both sides."""
    H, W = X.shape
    rx, ry = w / 2, w * deep
    yc = ry * cut
    u = (X[0] - cx) / rx
    body = lambda y: rise(u, (y - yc) / ry, h, pw, q)
    near, light = np.full((H, W), np.inf), np.zeros((H, W))
    L = np.array([-0.40, 0.14, 0.90])
    ys = np.arange(yc + ry, -0.01, -0.34)
    was = None
    for y in ys:
        z = body(y)
        on = z > 0
        v = np.where(on, z + SLANT * y, np.nan)
        if was is not None and on.any():
            zx, zy = np.gradient(z), (body(y + 0.5) - body(y - 0.5))
            n = (-zx * L[0] - zy * L[1] + L[2]) / np.sqrt(zx ** 2 + zy ** 2 + 1)
            lo, hi = np.where(np.isnan(was), v, np.minimum(v, was)), np.where(np.isnan(was), v, np.maximum(v, was))
            for k in range(int(min(40, np.nanmax(hi - lo) + 2))):
                r = np.ceil(foot - lo - k) - 1
                good = on & (lo + k <= hi + 1) & (r >= 0) & (r < H)
                c = np.nonzero(good)[0]
                rows = r[c].astype(int)
                near[rows, c], light[rows, c] = y, np.clip(0.16 + 0.84 * n[c], 0, 1)
        was = v
    z0 = body(0.0)                                                                       # the bank beside what is built, upright
    bank = (Y < foot) & (Y > foot - z0) & (z0 > 0)
    light[bank] = np.clip(0.50 - 0.34 * np.abs(u[None] * np.ones((H, 1))) - 0.16 * (1 - (foot - Y) / np.maximum(1, z0)), 0, 1)[bank]
    near[bank] = 0
    return np.isfinite(near), light, np.clip(np.abs((X - cx) / rx), 0, 1)


def bun(X, Y, cx, foot, w, h, pw=2.3, q=0.72):
    """A small mound, hardly deeper than high (a burrow): (where it is, where the light lies on it, how far out, 0 to 1)."""
    u = np.clip(abs(X - cx) / (w / 2), 0, 1)
    top, low = foot - h * (1 - u ** pw) ** q, foot - 7 * u ** 3
    t = (Y - top) / np.maximum(1, low - top)
    return (abs(X - cx) < w / 2) & (Y >= top) & (Y < low), np.clip(1.04 - 0.66 * np.clip(t, 0, 1) ** 0.8 - 0.30 * u ** 2, 0, 1), u


def deepen(a, px, top, line=None):
    """What stands upright has a thickness, and from 25 degrees one sees the upper side of it: the whole shape once more, `px` further up the picture, behind itself, in the colours of its `top` (the first, and where its joints run)."""
    on = a[..., 3] > 0
    up = np.zeros_like(on)
    for i in range(1, px + 1):
        up[:-i] |= on[i:]
    up &= ~on
    a[up] = (*rgb(top), 255)
    edge_ = up & ~np.vstack([np.zeros((1, on.shape[1]), bool), (up | on)[:-1]])
    a[edge_] = (*rgb(line or top), 255)
    return a


# ---- round doors, round windows

def round_door(a, X, Y, cx, foot, r, leaf, stone=None, glass=True):
    """Planks, two bands of iron, a knob in the middle as the hill-folk have it, and a pane to look out by. Its frame is of wood, or of stones set in a ring."""
    lay = lambda m, c: a.__setitem__(m, (*(rgb(c) if isinstance(c, str) else c), 255))
    cy, on = foot - r + 2, Y < foot
    d, ang = np.hypot(X - cx, Y - cy), np.arctan2(Y - cy, X - cx)
    hole, ring = on & (d < r), on & (d >= r) & (d < r + (6 if stone else 4.6))
    if stone:
        q = np.floor((ang / math.pi + 1) * 9.5).astype(int)
        for k in range(4):
            lay(ring & ((q * 7 + 3) % 4 == k), stone[(2, 3, 4, 3)[k]])
        lay(ring & (np.abs(((ang / math.pi + 1) * 9.5) % 1 - 0.5) > 0.43), stone[1])
        lay(ring & (d > r + 5) & (Y < cy), stone[5])
        lay(ring & (d < r + 1), stone[1])
    else:
        lay(ring, FRAME[2])
        lay(ring & (d > r + 3.4) & (Y < cy + 4), FRAME[4])
        lay(ring & (d < r + 1.2), FRAME[0])
        lay(ring & (Y > cy + r * 0.5), FRAME[1])
        lay(ring & (np.abs((ang / math.pi * 4) % 1 - 0.5) > 0.47), FRAME[0])
    s = np.floor(X - cx + r).astype(int)
    lay(hole, leaf[2])
    tone = (s // 6 * 5 + 3) % 4
    lay(hole & (tone == 1), leaf[3])
    lay(hole & (s % 6 == 1), leaf[3])
    lay(hole & (s % 6 == 1) & (tone == 1), leaf[4])
    lay(hole & (s % 6 == 0), leaf[1])
    lay(hole & ((s * 7 + np.floor(Y).astype(int) * 5) % 41 == 0), leaf[1])
    for b in (round(cy - r * 0.42), round(cy + r * 0.44)):
        lay(hole & (Y > b) & (Y < b + 3), '#3c3a50')
        lay(hole & (Y > b) & (Y < b + 1), '#80829e')
    lay(hole & (Y < cy) & (d > r - 3), leaf[1])
    lay(hole & (Y < cy) & (d > r - 1.3), leaf[0])
    if glass:
        e = np.hypot(X - cx, Y - (cy - r * 0.50))
        lay(hole & (e < 5.6), leaf[0])
        lay(hole & (e < 4.4), PANE[2])
        lay(hole & (e < 4.4) & (Y < cy - r * 0.5 - 2), PANE[1])
        lay(hole & (e < 4.4) & (abs(X - cx) < 0.6), leaf[0])
    k = (abs(X - cx) < 2) & (abs(Y - cy - 1) < 2)
    lay(k, '#e8b84a')
    lay(k & (Y < cy) & (X < cx), '#fff0a8')
    lay((abs(X - cx) < 2) & (abs(Y - cy - 3.5) < 0.6), leaf[0])
    step = (abs(X - cx) < r * 0.86 + 3) & (Y >= foot - 1) & (Y < foot + 4)
    lay(step, '#a89a84')
    lay(step & (Y < foot + 1), '#e0d4b4')
    lay(step & (Y >= foot + 3), '#6e6256')


def round_window(a, X, Y, cx, cy, r, flowers=None):
    lay = lambda m, c: a.__setitem__(m, (*(rgb(c) if isinstance(c, str) else c), 255))
    d = np.hypot(X - cx, Y - cy)
    lay(d < r + 2.6, FRAME[2])
    lay((d < r + 2.6) & (d > r + 1.4) & (Y < cy), FRAME[4])
    lay((d < r + 2.6) & (Y > cy + r * 0.6), FRAME[1])
    p = d < r
    lay(p, PANE[2])
    lay(p & (d > r - 2.6) & (Y < cy), PANE[1])
    lay(p & (d > r - 1.2) & (Y < cy), PANE[0])
    for ox, oy in ((-r, -r), (0, 0)):
        q = (X - cx - ox) + (Y - cy - oy)
        lay(p & (q > r * 0.7) & (q < r * 0.7 + 3) & (X > cx + ox) & (Y > cy + oy) & (X < cx + ox + r) & (Y < cy + oy + r), PANE[3])
    lay(p & (abs(X - cx) < 1), FRAME[3])
    lay(p & (abs(Y - cy) < 1), FRAME[3])
    sill = (abs(X - cx) < r + 4) & (Y > cy + r + 0.5) & (Y < cy + r + 4)
    lay(sill, FRAME[2])
    lay(sill & (Y < cy + r + 1.6), FRAME[4])
    if flowers:
        y = int(cy + r)
        for i, x in enumerate(range(int(cx - r), int(cx + r) + 1, 2)):
            lay((X > x) & (X < x + 2) & (Y > y - 2 - i % 3) & (Y < y + 1), F.LEAF[3 + i % 2])
            if i % 2 == 0:
                lay((X > x) & (X < x + 2) & (Y > y - 4 - i % 3) & (Y < y - 2 - i % 3), flowers[i // 2 % 2])


def hung(a, x, y):
    """A lantern on a hook beside a door, its glass of the panes' blue: at night it burns with them."""
    im = np.array(grid(['..kkk...', '....k...', '..kkkk..', '.kiiiik.', '.kgcgGk.', '.kcgGgk.', '.kgGggk.', '.kiiiik.', '..kkkk..'], {'k': '#33222e', 'i': '#8a7a90', 'g': PANE[2], 'c': PANE[4], 'G': PANE[3]}))
    h, w = im.shape[:2]
    on = im[..., 3] > 0
    a[y:y + h, x:x + w][on] = im[on]


# ---- houses

STONEWORK = ['#2b2430', '#5a4e50', '#7c6e66', '#9a8c7c', '#b8ab94', '#d8ccb0']


def _front(a, X, Y, fx, foot, fw, fh, wall, seed):
    """The one side of a hill-house that is built: an arch of wall, a beam bent round it."""
    arch = lambda g: (abs(X - fx) / max(1, fw - g)) ** 2.5 + (np.maximum(0, foot - Y) / max(1, fh - g)) ** 2.5 < 1
    whole, inner = arch(0) & (Y < foot), arch(5) & (Y < foot)
    t = Q.stuff(wall)
    a[inner, :3] = t[((Y - foot).astype(int) % t.shape[0])[inner], ((X - fx).astype(int) + 200 + seed * 31)[inner] % t.shape[1]]
    a[inner, 3] = 255
    for g, k in ((0, 0.66), (7, 0.80), (13, 0.92)):                                   # the beam's shade on the wall
        tint(a, inner & ~arch(12 + g) & (Y < foot - fh * 0.34), k)
    tint(a, inner & (Y > foot - 9), 0.88)
    ring = whole & ~inner
    ang = np.arctan2(foot - Y, X - fx)
    for m, c in ((ring, FRAME[2]), (ring & ~arch(1.6) & (Y < foot - fh * 0.3), FRAME[4]), (ring & arch(4), FRAME[0]), (ring & (Y > foot - fh * 0.34), FRAME[1]), (ring & (np.abs((ang / math.pi * 5) % 1 - 0.5) > 0.485), FRAME[0])):
        a[m] = (*rgb(c), 255)
    return whole


def _fringe(a, whole, X, Y, seed, foot):
    """The roof's grass hangs down over the beam, and shades it."""
    rng = np.random.default_rng(seed + 9)
    h, w = whole.shape
    for x in range(w):
        col = np.nonzero(whole[:, x])[0]
        if not len(col) or col[0] > foot - 14:
            continue
        n = int(rng.integers(1, 5)) + (2 if x % 7 == 0 else 0)
        y = col[0]
        m = np.zeros_like(whole)
        m[y:min(h, y + n + 3), x] = True
        tint(a, m, 0.62)
        for j in range(-1, n):
            if 0 <= y + j < h:
                a[y + j, x] = (*rgb(TURF[4 if j < 1 else 3 if j < n - 1 else 1]), 255)


def _plates(a, m, l, X, Y, cx, foot, w, h, seed):
    """The tortoise-folk roof theirs with the shells of their dead: big plates, each in rings, moss in the joints."""
    R = np.array([rgb(c) for c in SHELL], np.uint8)
    rng, h = np.random.default_rng(seed + 3), foot - np.nonzero(m.any(1))[0][0]                # (so high it is in the picture, its back with it)
    at = [(cx, foot - h * 0.86)]
    for q, r, n in ((0.60, 0.42, 4), (0.34, 0.70, 5), (0.08, 0.90, 7)):
        at += [(cx + w / 2 * r * (2 * i / (n - 1) - 1), foot - h * q + rng.uniform(-2, 2)) for i in range(n)]
    d = np.sort(np.stack([np.hypot(X - x, (Y - y) * 1.12) for x, y in at], -1), -1)
    who = np.argmin(np.stack([np.hypot(X - x, (Y - y) * 1.12) for x, y in at], -1), -1)
    gap, own = d[..., 1] - d[..., 0], rng.normal(0, 0.35, len(at))[who]
    k = np.clip(np.round(l * 3.4 + 0.6 + own + 0.7 * (gap > 11) - 0.9 * ((gap > 5) & (gap < 7.4)) - 0.9 * ((gap > 12) & (gap < 14))), 1, 5).astype(int)
    k = np.where(gap < 2.4, 0, np.where(gap < 4, np.maximum(1, k - 1), k))
    a[m, :3], a[m, 3] = R[k[m]], 255
    moss = m & (noise((a.shape[0] + 8, a.shape[1] + 8), 9, seed + 4)[:a.shape[0], :a.shape[1]] + (l - 0.80) * 0.9 + 0.22 * (gap < 4) > 0.74)
    turf(a, ndimage.binary_opening(moss, iterations=1), l, seed, 0.7)


@functools.lru_cache(None)
def _stack(kind, seed=0):
    """A chimney by itself, as the houses of the plain have them (Q.House.chimney), seen from the same slant."""
    return Q.House(seed).chimney(0, 6, 34, kind, fire=False).done()['im']


def hill_house(seed=0, w=150, h=88, front=92, wall='cobble', leaf=0, windows=(), stack=None, lobe=None, skin='turf', r=21, high=None, dx=0, flowers=7, glow=True, rim=None):
    """A house under a mound of turf (or a shell). `front`: how wide its built side is; `windows`: where beside the door (px); `stack`: (where on its back, which chimney);
    `lobe`: (to which side, how wide, how high, has it a window?), a smaller mound that leans on it; `rim`: the door's ring is of these stones. The same facts as houses.House.done gives."""
    W, H = w + 2 * (lobe[1] if lobe else 0) + 24, int(h + SLANT * w * DEEP * (1 + CUT)) + 56
    a, Y, X, lay = canvas(W, H)
    cx, foot, fh = W / 2, H - 10, high or min(h - 16, 2 * r + 24)
    roofs, fires = np.zeros((H, W), bool), []
    if stack:                                                                       # it stands in the turf, which grows up round it
        sx, kind = stack
        im = np.array(_stack(kind, seed))
        y = int(foot - SLANT * w * DEEP * CUT - float(rise(sx / (w / 2), 0, h))) - im.shape[0] + 15          # on the middle of its back
        x = int(cx + sx - im.shape[1] / 2)
        y0 = max(0, -y)
        a[y + y0:y + im.shape[0], x:x + im.shape[1]][im[y0:, :, 3] > 0] = im[y0:][im[y0:, :, 3] > 0]
        fires.append((sx, foot - y + 6))
    def mound(x, ww, hh, s, before=False):
        m, l, u = dome(X, Y, x, foot, ww, hh)
        if before:
            shade = np.zeros_like(m)
            for i in range(1, 9):
                shade |= np.roll(m, (i, 0), (0, 1)) | np.roll(m, (i // 2, (-1 if x > cx else 1) * i // 2), (0, 1))
            tint(a, shade & ~m, 0.74)
        if skin == 'shell':
            _plates(a, m, l, X, Y, x, foot, ww, hh, s)
        else:
            turf(a, m, l, s)
        roofs[a[..., 3] > 0] |= m[a[..., 3] > 0]
        return m
    if lobe:
        side, lw, lh, pane = lobe
        x = cx + side * (w * 0.47)
        mound(x, lw, lh, seed + 21)
        if pane:
            px = x + side * lw * 0.16
            whole = _front(a, X, Y, px, foot, 19, 36, wall, seed + 1)
            _fringe(a, whole, X, Y, seed + 1, foot)
            roofs &= ~whole
            round_window(a, X, Y, px, foot - 17, 8)
    m = mound(cx, w, h, seed, bool(lobe))
    fx = cx + dx
    whole = _front(a, X, Y, fx, foot, front / 2, fh, wall, seed)
    blooms(a, m & ~ndimage.binary_dilation(whole, iterations=5), seed, flowers)
    _fringe(a, whole, X, Y, seed, foot)
    roofs &= ~whole
    for i, x in enumerate(windows):
        round_window(a, X, Y, fx + x, foot - 24, 9, (('#d8604e', '#f6c0a0'), ('#e8b04b', '#fff0b0'), ('#f4efe0', '#dcd4e4'))[(seed + i) % 3] if (seed + i) % 2 == 0 else None)
    round_door(a, X, Y, fx, foot, r, Q.LEAVES[leaf % len(Q.LEAVES)], rim)
    if glow and not any(x > 0 for x in windows):                                     # (where a window is, the window is its light)
        hung(a, int(fx + r + 8), int(foot - 2 * r + 4))
    for s in (-1, 1):                                                               # two stones hold the bank beside it
        b = np.array(F.boulder(seed * 2 + s + 60, 20, 17, ROCK, grass=False))
        y, x = int(foot + 1 - b.shape[0]), int(fx + s * (front / 2 + 5) - b.shape[1] / 2)
        here = b[..., 3] > 0
        a[y:y + b.shape[0], x:x + b.shape[1]][here] = b[here]
        roofs[y:y + b.shape[0], x:x + b.shape[1]] &= ~here
    im, x0, y0 = edge(a, roofs)
    off, low = cx - x0 - im.width / 2, y0 + im.height - foot
    return {'im': named('house', im), 'fires': [(x + off, up + low) for x, up in fires], 'doors': [fx - cx + off], 'sills': [], 'off': off, 'deep': int(SLANT * w * DEEP * (1 + CUT) * 0.86)}


def cliff_door(seed=0, r=21, window=0):
    """A door straight into the rock, as the foxes have them: stones set round it, a sod over it; `window`: one beside it, on this side."""
    w, h = 2 * r + 96, 2 * r + 26
    a, Y, X, lay = canvas(w, h)
    cx, foot = w / 2, h - 8
    if window:
        d = np.hypot(X - cx - window * 40, Y - foot + 24)
        lay(d < 15, ROCK[2])
        lay((d < 15) & (d > 13) & (Y < foot - 24), ROCK[5])
        round_window(a, X, Y, cx + window * 40, foot - 24, 9, ('#d8604e', '#f6c0a0') if seed % 2 else None)
    round_door(a, X, Y, cx, foot, r, Q.LEAVES[seed % 5], STONEWORK)
    rng, top = np.random.default_rng(seed), foot - 2 * r - 4
    for x in range(int(cx - r), int(cx + r)):                                       # the sod, and what hangs from it
        u = (x - cx) / r
        y = top + 7 * u * u - 2
        for j in range(-5, int(rng.integers(1, 5))):
            a[int(y + j), x] = (*rgb(TURF[5 if j < -3 else 4 if j < -1 else 3 if j < 2 else 1]), 255)
    hung(a, int(cx + (-window or 1) * (r + 12) - 4), int(foot - 2 * r + 6))
    im, x0, y0 = edge(a)
    return named('house', im)


# ---- tents of felt, and the chief's hall

BANDS = [('#8e3f22', '#ea8c4a', '#f8f0da'), ('#2c5660', '#5f9e9c', '#f8f0da'), ('#7a4e1c', '#d8a03a', '#8e3f22'), ('#4a5a30', '#8a9a50', '#f8f0da')]


def yurt(seed=0, w=118, wall=50, roof=34, band=0, leaf=0):
    """A round tent of felt, from 25 degrees above: its wall bends round, a woven band runs along under the eaves, one looks down on its roof and into the ring at the top through which the smoke goes."""
    r = w / 2
    ry, R = r * SLANT, r + 7
    W, H = w + 30, int(wall + roof + 2 * ry + 34)
    a, Y, X, lay = canvas(W, H)
    cx, foot = W / 2, H - 8
    u, low = (X - cx) / r, foot - ry                                                 # (the middle of the ground that it stands on, in the picture)
    curve = ry * np.sqrt(np.clip(1 - u * u, 0, 1))
    top = low - wall
    side = (abs(u) < 1) & (Y > top + curve) & (Y < low + curve)
    t, turn = (Y - top - curve) / wall, np.arcsin(np.clip(u, -1, 1))
    k = np.clip(np.round(3.2 - 1.15 * u - 0.5 * np.abs(u) ** 3 - 0.35 * (t > 0.92)), 1, 4).astype(int)
    F_ = np.array([rgb(c) for c in FELT], np.uint8)
    a[side, :3], a[side, 3] = F_[k[side]], 255
    fold = np.abs(((turn / 0.40) % 1) - 0.5) < 0.05                                  # the seams of the felt, closer together the further round it goes
    lay(side & fold, FELT[1])
    for h in (0.42, 0.72):                                                           # two ropes round it
        lay(side & (abs(t - h) * wall < 1.0), '#a8865c')
        lay(side & (abs(t - h - 0.02) * wall < 0.5), '#7a5c40')
    c0, c1, c2 = BANDS[band % 4]                                                     # the band
    belt, q = side & (t * wall > 5) & (t * wall < 16), (turn / 0.21) % 1
    lay(belt, c0)
    lay(belt & (np.abs(q - 0.5) * 2 < 1 - np.abs(t * wall - 10.5) / 5), c1)
    lay(belt & (np.abs(q - 0.5) * 2 < 0.55 - np.abs(t * wall - 10.5) / 7), c2)
    lay(side & ((abs(t * wall - 5.5) < 0.6) | (abs(t * wall - 16) < 0.6)), c2)
    lid = np.zeros((H, W), bool)                                                     # the roof, ring by ring from the eaves up: what comes later lies nearer to the top
    rings = 90
    light = np.zeros((H, W))
    for i in range(rings + 1):
        f = i / rings
        rr, yy = R * (1 - f * 0.93), top - roof * (1 - (1 - f) ** 1.18)
        m = ((X - cx) / rr) ** 2 + ((Y - yy) / (rr * SLANT)) ** 2 < 1
        th = np.arctan2((Y - yy) / SLANT, X - cx)
        lid |= m
        light[m] = (2.9 - 0.95 * np.cos(th) - 0.55 * np.sin(th) + 0.5 * f)[m] - 1.15 * (np.abs(((th / math.tau * 14 + 0.5) % 1) - 0.5) < (0.035 + 0.05 * f))[m] - 0.9 * (f < 0.035)
    a[lid, :3], a[lid, 3] = F_[np.clip(np.round(light[lid]), 1, 4).astype(int)], 255
    under = np.zeros_like(lid)
    for i in range(1, 6):
        under |= np.roll(lid, i, 0)
    tint(a, under & ~lid & side, 0.66)
    hem = lid & ~np.roll(lid, -3, 0)                                                 # its edge: a rolled hem
    lay(hem, FELT[1])
    lay(hem & np.roll(lid, -2, 0), FELT[2])
    peak = top - roof
    crown = ((X - cx) / 11) ** 2 + ((Y - peak - 1) / 5.2) ** 2
    lay(crown < 1.0, WOOD[1])
    lay((crown < 1.0) & (Y < peak), WOOD[4])
    lay(crown < 0.56, '#2a1c26')
    for s in (-1, 1):
        for i in range(9):
            lay((abs(X - cx - s * (4 + i * 0.9)) < 1) & (abs(Y - peak + i) < 0.8), WOOD[3])
    dw, leafc = 14, Q.LEAVES[(3, 1, 4, 0)[leaf % 4]]                                   # its door, with the rolled-up flap over it
    hole = (abs(X - cx) < dw) & (Y > foot - 46) & (Y < foot + 0.5)
    lay((abs(X - cx) < dw + 3) & (Y > foot - 49) & (Y < foot + 0.5), FRAME[2])
    lay((abs(X - cx) < dw + 3) & (Y > foot - 49) & (Y < foot - 47.5), FRAME[4])
    lay((abs(X - cx) > dw) & (abs(X - cx) < dw + 1) & (Y > foot - 46) & (Y < foot), FRAME[0])
    lay(hole, leafc[2])
    lay(hole & (np.floor(X - cx + 40).astype(int) % 7 == 0), leafc[1])
    lay(hole & (abs(X - cx) < 1), leafc[0])
    lay(hole & (abs(abs(X - cx) - 7) < 4) & (Y > foot - 40) & (Y < foot - 29), leafc[0])
    lay(hole & (abs(abs(X - cx) - 7) < 3) & (Y > foot - 39) & (Y < foot - 30), PANE[2])
    lay(hole & (abs(abs(X - cx) - 7) < 3) & (Y > foot - 39) & (Y < foot - 37), PANE[1])
    lay(hole & (abs(abs(X - cx) - 7) < 1) & (Y > foot - 37) & (Y < foot - 32), PANE[3])
    lay(hole & (abs(abs(X - cx) - 7) < 4) & (Y > foot - 23) & (Y < foot - 8), leafc[1])
    lay(hole & (abs(abs(X - cx) - 7) < 3) & (Y > foot - 22) & (Y < foot - 9), leafc[3])
    lay((abs(abs(X - cx) - 2.5) < 1) & (Y > foot - 21) & (Y < foot - 17), '#e8b84a')
    tint(a, hole & (Y < foot - 43), 0.6)
    lay((abs(X - cx) < dw + 5) & (Y > foot + 0.5) & (Y < foot + 4), '#a89a84')
    lay((abs(X - cx) < dw + 5) & (Y > foot + 0.5) & (Y < foot + 2), '#e0d4b4')
    im, x0, y0 = edge(a, lid & ~hem)
    off, down = cx - x0 - im.width / 2, y0 + im.height - foot
    return {'im': named('house', im), 'fires': [(off, foot - peak + 6 + down)], 'doors': [off], 'sills': [], 'off': off, 'deep': int(2 * ry * 0.9)}


def _face(p, cx, y, kind, big=1.0):
    """The head of one of the four folks, cut into a trunk and painted: 22 px wide, 20 high. Its middle at cx, its upper edge at y."""
    col = {'wolf': ('#3e4252', '#6c7488', '#98a2b6', '#ccd4e0'), 'fox': ('#6e2c1a', '#b8562a', '#e27e3c', '#f6b072'), 'bear': ('#43281e', '#704630', '#9a6a42', '#c49462'), 'tortoise': ('#36432a', '#5e6e3e', '#869858', '#b2c080')}[kind]
    if kind in ('wolf', 'fox'):
        for s in (-1, 1):
            for j in range(9):
                for i in range(j // 2 + 2):
                    p.dot(cx + s * (9 - i), y + j - 1, col[1 if i else 0 if kind == 'fox' and j < 3 else 2])
    if kind == 'bear':
        for s in (-1, 1):
            p.disc(cx + s * 8, y + 4, 3.6, 3.6, col[1])
            p.disc(cx + s * 8, y + 4, 1.8, 1.8, col[3])
    p.disc(cx, y + 11, 10.5, 8.5 if kind != 'tortoise' else 9.5, col[1])
    p.disc(cx, y + 10, 9.5, 7.2, col[2])
    for s in (-1, 1):                                                                # its eyes look down at whoever comes
        p.box(cx + s * 5 - 2, y + 9, cx + s * 5 + 2, y + 10, col[0])
        p.box(cx + s * 5 - 1, y + 10, cx + s * 5 + 1, y + 12, '#f6ecd0')
        p.dot(cx + s * 5 - (s > 0), y + 11, '#2b1c24')
    if kind == 'tortoise':
        p.line(cx - 5, y + 16, cx + 5, y + 16, col[0])
        p.dot(cx - 6, y + 15, col[0])
        p.dot(cx + 6, y + 15, col[0])
        p.line(cx - 4, y + 4, cx + 4, y + 4, col[3])
        p.line(cx - 2, y + 6, cx + 2, y + 6, col[3])
    else:
        p.disc(cx, y + 15, 5.4, 4.2, col[3])
        p.box(cx - 2, y + 12, cx + 3, y + 14, '#2b1c24')
        p.line(cx, y + 14, cx, y + 17, col[0])
        p.line(cx - 3, y + 18, cx + 3, y + 18, col[0])


def totem(*folk, seed=0):
    """A carved post of the tribes, one head over the other, painted. As high as two men."""
    high = 16 + 23 * len(folk)
    p = Pad(40, high + 12)
    C.trunk(p, 12, high + 6, high - 4, 16, seed, 2)
    for k, kind in enumerate(folk):
        y = 8 + k * 23
        _face(p, 20, y, kind)
        p.box(11, y + 20, 30, y + 22, HEARTH[2 if k % 2 else 3])
        p.box(11, y + 21, 30, y + 22, HEARTH[1])
    im = C.ink(p.im)
    a = np.array(im)
    for x in range(im.width):                                                        # moss at its foot
        col = np.nonzero(a[:, x, 3])[0]
        if len(col) and col[-1] > im.height - 4:
            n = 2 + int(2.4 * abs(math.sin(x * 0.9 + seed)))
            for q in range(n):
                a[col[-1] - q, x] = (*rgb(TURF[5 if q == n - 1 else 3]), 255)
    return Image.fromarray(a, 'RGBA').copy()


def hall(seed=3):
    """Chief Ashfang's hall, the biggest mound in the hills: a door for bears, windows on both sides, two beams that cross over it and end in wolves' heads."""
    h = hill_house(seed, 262, 138, 168, 'planks', 3, (-54, 54), (-88, 'stack'), None, r=29, high=100, flowers=16, glow=False, rim=STONEWORK)
    im = h['im']
    W, H = im.width, im.height + 26
    cx, p = round(W / 2 + h['doors'][0]), Pad(W, H)
    for s in (-1, 1):                                                                # the beams, from the ground beside the arch to over the roof
        x0, y0, x1, y1 = cx - s * 124, H - 8, cx + s * 34, 20
        n = 210
        for i in range(n + 1):
            t = i / n
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + 7 * math.sin(t * math.pi)              # (grown a little crooked)
            for k, c in enumerate((OAK[4], OAK[5], OAK[5], OAK[4], OAK[4], OAK[4], OAK[3], OAK[3], OAK[2], OAK[2], OAK[1])):
                p.dot(x + k - 5, y, HEARTH[(4, 3, 3, 3, 2, 2, 2, 2, 1, 1, 0)[k]] if 0.06 < t % 0.25 < 0.085 else c if (i * 3 + k * 5) % 37 else OAK[2])
    beams = C.ink(p.im)
    q = Pad(W, H)
    q.im.alpha_composite(im, (0, 26))
    a = np.array(q.im)
    b = np.zeros((H, W), bool)
    bx, by = round((W - beams.width) / 2 + h['doors'][0]), H - 7 - beams.height
    here = np.array(beams)[..., 3] > 0
    b[max(0, by):max(0, by) + beams.height, max(0, bx):max(0, bx) + beams.width] = here
    shade = np.zeros_like(b)
    for i in range(1, 7):
        shade |= np.roll(b, i, 0)
    tint(a, shade & ~b, 0.70)
    q.im = Image.fromarray(a, 'RGBA').copy()
    q.im.alpha_composite(beams, (max(0, bx), max(0, by)))
    for s in (-1, 1):
        f = Pad(28, 24)
        _face(f, 14, 1, 'wolf')
        q.im.alpha_composite(C.ink(f.im), (cx + s * 36 - 12, 1))
    out = q.im
    out.roofs = np.zeros((H, W), bool)
    out.roofs[26:] = im.roofs & ~b[26:]
    return {**h, 'im': named('house', out)}


# ---- the border

def border_post(seed=0, rails=True, high=42):
    """One post of the border fence, as its builders left it: split, pointed, new wood. `rails`: two run from it to the next one behind it."""
    p = Pad(20, high + 40)
    foot, r = high + 36, np.random.default_rng(seed)
    if rails:
        for x, up, k in ((8, 15, 0), (6, 31, 1)):                                    # they run away from us, 30 px to the next post
            for y in range(foot - up - 32, foot - up):
                for i in range(5):
                    p.dot(x + i, y, OAK[(3, 5, 4, 4, 2)[i] - (1 if (y * 3 + i) % 11 == 0 else 0)])
    for i in range(11):
        u = (i + 0.5) / 11 * 2 - 1
        top = foot - high + int(abs(u) * 7) + int(r.integers(0, 2))
        k = 3 if u < -0.6 else 5 if u < -0.1 else 4 if u < 0.35 else 3 if u < 0.7 else 2
        for y in range(top, foot):
            p.dot(4 + i, y, OAK[min(5, k + (y < top + 3)) - (1 if (y * 3 + i * 5 + seed) % 17 == 0 else 0)])
    for y in (foot - 32, foot - 16):                                                 # lashed on
        p.box(4, y, 15, y + 3, '#d8c090')
        p.box(4, y + 2, 15, y + 3, '#8a6c44')
    return C.ink(p.im)


def border_rail(seed=0, n=2):
    """And a piece of it that runs from west to east: n posts, 32 px apart."""
    p = Pad(32 * n + 12, 48)
    for up in (15, 31):
        for x in range(2, 32 * n + 10):
            for i, k in enumerate((5, 4, 4, 3, 2)):
                p.dot(x, 46 - up + i, OAK[k - (1 if (x * 5 + i * 3) % 23 < 2 else 0)])
    for j in range(n):
        q = Pad(p.w, 48)
        for i in range(10):
            u = (i + 0.5) / 10 * 2 - 1
            for y in range(4 + int(abs(u) * 7) + (j + seed) % 2, 46):
                q.dot(17 + 32 * j + i, y, OAK[(3 if u < -0.6 else 5 if u < -0.1 else 4 if u < 0.35 else 3 if u < 0.7 else 2) - (1 if (y * 3 + i * 5 + j) % 17 == 0 else 0)])
        for y in (14, 30):
            q.box(17 + 32 * j, y, 27 + 32 * j, y + 3, '#d8c090')
            q.box(17 + 32 * j, y + 2, 27 + 32 * j, y + 3, '#8a6c44')
        p.im.alpha_composite(C.ink_all(q.im))
    return C.ink(p.im)


def old_hole(seed=0):
    """Where a post of the old border stood: the ground round it has sunk, grass leans into it."""
    p = Pad(24, 15)
    p.disc(11.5, 7.5, 10.5, 6, '#6c4028')
    p.disc(11.5, 7, 9.5, 5, '#a8743e')
    p.disc(11.5, 8, 6.4, 3.4, '#4a2a26')
    p.disc(11.5, 8.6, 5.4, 2.4, '#2a1820')
    r = np.random.default_rng(seed)
    for i in range(7):
        x = int(r.integers(1, 21))
        for j in range(int(r.integers(2, 5))):
            p.dot(x + j // 2, 13 - j, TURF[2 if j == 0 else 4])
    return p.im


def heaped_posts(seed=0):
    """Posts that were pulled up and thrown on a heap."""
    p = Pad(74, 40)
    r = np.random.default_rng(seed + 70)
    for x0, y0, x1, y1 in ((8, 30, 60, 34), (14, 24, 68, 27), (4, 22, 52, 14), (22, 16, 66, 20), (30, 32, 50, 6)):
        n = int(math.hypot(x1 - x0, y1 - y0))
        wide = abs(x1 - x0) > abs(y1 - y0)
        for i in range(n + 1):
            x, y = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n
            thin = min(1, (n - i) / 6)
            for k in range(8):
                v = (k + 0.5) / 8 * 2 - 1
                if abs(v) < thin + 0.1:
                    c = 5 if k == 1 or i > n - 5 else 4 if k < 4 else 3 if k < 6 else 1
                    p.dot(x + (0 if wide else k - 4), y + (k - 4 if wide else 0), OAK[c - (1 if r.random() < 0.08 and c > 1 else 0)])
        p.disc(x0, y0, 2.6 if wide else 4, 4 if wide else 2.6, OAK[2])
        p.disc(x0, y0, 1.8 if wide else 3, 3 if wide else 1.8, OAK[5])
    return C.ink(p.im)


# ---- the Hearth, and the Shrine of Dawn

def drum(wide, high, deep, kind='cobble', light=(1.16, 1.0), seed=0):
    """A round block of the hills' stone, seen from a little above: its top an ellipse `deep` high, its side `high` down (as pieces.drum, which has the town's stone)."""
    u = (np.arange(wide) + 0.5) / wide * 2 - 1
    bow = np.sqrt(1 - u * u) * deep / 2
    y, x = np.mgrid[0:deep + high, 0:wide]
    lid = abs(y + 0.5 - deep / 2) < bow
    side = ~lid & (y + 0.5 >= deep / 2) & (y + 0.5 < deep / 2 + bow + high)
    t = MASONRY(kind)
    a = np.zeros((deep + high, wide, 4), np.uint8)
    col = (np.arcsin(u) * wide * 0.72 + 200 + seed * 17).astype(int) % t.shape[1]
    row = np.clip(np.floor(y + 0.5 - deep / 2 - bow), 0, None).astype(int) % t.shape[0]
    shade = np.array([1.10, 1.05, 0.98, 0.90, 0.80, 0.70])[(abs(u) * 5.99).astype(int)]
    a[side, :3] = np.clip(t[row, col[x]] * shade[x][..., None], 0, 255)[side]
    top = t[(y * 2) % t.shape[0], (x + seed * 9) % t.shape[1]] * light[0]
    a[lid, :3] = np.clip(top, 0, 255)[lid]
    rim = (side & (np.floor(y + 0.5 - deep / 2 - bow) < 2)) | (lid & ~(abs(y + 0.5 - deep / 2) < bow - 2))
    a[rim, :3] = np.clip(a[rim, :3] * 1.1 + 22, 0, 255)
    a[lid | side, 3] = 255
    return Image.fromarray(a, 'RGBA')


@functools.lru_cache(None)
def MASONRY(kind):
    """Laid stones in the colours of the hills."""
    if kind == 'cobble':
        t = Q.stuff('cobble')
        old = np.array([rgb(q) for q in ('#4a3a42', '#7a6262', '#8a7068', '#9a8074', '#b89e8c')], float)
        new = np.array([rgb(q) for q in (ROCK[1], ROCK[3], '#938760', ROCK[4], ROCK[5])], float)
        k = np.argmin(((t[:, :, None] - old) ** 2).sum(-1), -1)
        return new[k]
    return Q._blocks([ROCK[1], ROCK[3], '#938760', ROCK[4], ROCK[5]], None, 540, 160, 11, 15, 30, 12)


def standing_stone(w, h, seed, kind=None):
    """A stone that was set up and dressed; `kind`: whose head is cut into it."""
    im = F.menhir(seed, w, h, ROCK)
    if kind:
        p = Pad(im.width, im.height)
        p.im.alpha_composite(im)
        _face(p, im.width // 2, 7, kind)
        a, b = np.array(p.im), np.array(im)
        m = (a != b).any(-1)
        l = a[m][:, :3].astype(float) @ (0.3, 0.55, 0.15)
        R = np.array([rgb(c) for c in ROCK])
        a[m, :3] = R[np.clip((l / 36).astype(int), 0, 6)]
        im = Image.fromarray(a, 'RGBA').copy()
    return im


def dais():
    """The two round steps that the Hearth stands on, for the ground: one walks up them."""
    W, H = 300, 156
    im, cx, mid = Image.new('RGBA', (W, H)), W // 2, 64
    for wide, high, deep, up, seed in ((292, 9, 116, 0, 0), (236, 9, 92, 9, 4)):
        d = drum(wide, high, deep, 'blocks', seed=seed)
        im.alpha_composite(d, (cx - wide // 2, mid - deep // 2 - up + 9))
    return im


def hearth():
    """The Hearth Beacon's bowl: a fireplace for all the tribes at once. Its wood is laid, and it is cold."""
    W, H = 150, 118
    y, cx = 64, W // 2
    im = Image.new('RGBA', (W, H))
    im.alpha_composite(drum(128, 30, 46, 'cobble', seed=2), (cx - 64, y - 23))
    a = np.array(im)
    Y, X = np.mgrid[0:H, 0:W] + 0.5
    inside = np.hypot((X - cx) / 55, (Y - y) / 17.5)
    a[inside < 1, :3] = rgb('#3b3336')
    a[(inside < 1) & (Y < y - 6), :3] = rgb('#2a2228')
    ash = noise((H, W), 5, 9)
    a[(inside < 0.92) & (Y > y - 4) & (ash > 0.45), :3] = rgb('#5e5656')
    a[(inside < 0.86) & (Y > y - 2) & (ash > 0.62), :3] = rgb('#8a8280')
    bowl, im = a, Image.fromarray(a.copy(), 'RGBA').copy()
    p = Pad(W, H)                                                                     # the wood in it, leaned together
    for i, (dx, lean, high) in enumerate(((-30, 20, 34), (30, -20, 35), (-16, 12, 44), (17, -11, 46), (0, 2, 50), (-40, 30, 26), (40, -29, 27))):
        n = high + 8
        for j in range(n + 1):
            t = j / n
            x, yy = cx + dx + lean * t, y + 8 - high * t
            for k in range(8):
                p.dot(x + k - 4, yy, OAK[(2, 3, 4, 4, 3, 3, 2, 1)[k] if (j * 3 + k * 7 + i) % 19 else 1])
        p.disc(cx + dx + lean, y + 8 - high, 4, 2, OAK[5])
        p.disc(cx + dx + lean, y + 8 - high, 2, 1, OAK[3])
    im.alpha_composite(C.ink_all(p.im))
    a = np.array(im)                                                                   # the near rim of the bowl lies before it
    m = (bowl[..., 3] > 0) & (inside >= 1) & (Y > y)
    a[m] = bowl[m]
    return edge(a)[0]


def candle(h=7):
    p = Pad(7, h + 7)
    p.box(1, 5, 6, h + 7, LINE)
    p.box(2, 6, 5, h + 6, '#f4ead0')
    p.box(4, 6, 5, h + 6, '#c8b890')
    for x, y, c in ((3, 1, '#ffb040'), (3, 2, '#ffe08a'), (3, 3, '#fff6cf'), (2, 3, '#ffb040'), (4, 3, '#ffb040'), (3, 4, '#ffd268')):
        p.dot(x, y, c)
    return p.im


def _slab(a, X, Y, x0, y0, x1, y1, lit=True):
    """A dressed block of the hills' stone, or a pillar of them."""
    t = MASONRY('blocks')
    m = (X > x0) & (X < x1) & (Y > y0) & (Y < y1)
    a[m, :3] = t[(Y[m] - y0).astype(int) % t.shape[0], (X[m] + x0 * 3).astype(int) % t.shape[1]]
    a[m, 3] = 255
    u = (X - (x0 + x1) / 2) / ((x1 - x0) / 2)
    if x1 - x0 < 40:
        tint(a, m & (abs(u) > 0.6), 0.84)
        tint(a, m & (abs(u) > 0.84), 0.84)
    if lit:
        a[m & (Y < y0 + 3)] = (*rgb(ROCK[6]), 255)


def shrine_steps(wide=172):
    """What the shrine stands on, for the ground: a floor of pale stones, and two steps that lead up to it."""
    a, Y, X, lay = canvas(wide, 66)
    _slab(a, X, Y, 8, 1, wide - 8, 42)
    a[(a[..., 3] > 0), :3] = np.clip(a[(a[..., 3] > 0), :3] * 1.06 + 6, 0, 255)
    _slab(a, X, Y, 4, 41, wide - 4, 53)
    _slab(a, X, Y, 0, 52, wide, 65)
    return Image.fromarray(a, 'RGBA')


def shrine():
    """The Shrine of Dawn: two pillars and a beam of stone, and in the beam the sun. One walks through under it."""
    W, H = 200, 152
    foot, cx = H - 4, W // 2
    a, Y, X, lay = canvas(W, H)
    for s in (-1, 1):
        x = cx + s * 54
        _slab(a, X, Y, x - 15, foot - 11, x + 15, foot)
        _slab(a, X, Y, x - 11, foot - 86, x + 11, foot - 10, False)
        _slab(a, X, Y, x - 15, foot - 94, x + 15, foot - 85)
    _slab(a, X, Y, cx - 82, foot - 109, cx + 82, foot - 93)                            # the beam, its ends turned up
    for s in (-1, 1):
        for i in range(14):
            m = (X > cx + s * 82 - 1 + (s * i - 1 if s > 0 else -i)) & (X < cx + s * 82 + (s * i + 1 if s > 0 else 1 - i)) & (Y > foot - 110 - i * 0.7) & (Y < foot - 94 - i * 0.9)
            lay(m, ROCK[4 if s < 0 else 3])
            lay(m & (Y < foot - 107 - i * 0.7), ROCK[6])
    for s in (-1, 1):
        tint(a, (abs(X - cx - s * 54) < 15) & (Y > foot - 93) & (Y < foot - 84), 0.70)
    d, ang = np.hypot(X - cx, Y - foot + 105), np.arctan2(Y - foot + 105, X - cx)      # the sun: a disc of gold, rays cut round it
    lay(d < 24, ROCK[2])
    lay(d < 22.4, ROCK[5])
    lay((d < 20.6) & (np.abs((ang / math.pi * 8) % 1 - 0.5) < 0.27), '#b8862c')
    lay(d < 13, '#8a5c20')
    lay(d < 12, '#e0a83a')
    lay((d < 12) & (np.hypot(X - cx + 2, Y - foot + 108) < 8.6), '#f6cc62')
    lay(np.hypot(X - cx + 3, Y - foot + 109) < 3.8, '#fff0b0')
    deepen(a, 9, ROCK[6], ROCK[4])                                                    # the beam is as thick as a man is broad: one looks down on it
    n = noise((H + 8, W + 8), 9, 31)[:H, :W]                                            # moss on the beam and on the feet
    solid = a[..., 3] > 0
    tops = solid & ~np.vstack([np.zeros((1, W), bool), solid[:-1]])
    for y, x in zip(*np.nonzero(tops & (n > 0.5) & (d > 25))):
        for j in range(-1, int((n[y, x] - 0.5) * 22)):
            a[y + j, x] = (*rgb(TURF[5 if j < 1 else 4 if j < 2 else 2]), 255)
    return edge(a)[0]


SUN = lambda a: (a[..., 0] > 220) & (a[..., 1] > 160) & (a[..., 2] < 180) & (a[..., 0].astype(int) - a[..., 2] > 60)             # its gold, and candle flames: what glows there at night


def pool_rim(rx, ry, wide=13, seed=0):
    """The kerb round the mirror pool: pale stones in a ring, for the ground. What is inside is left open."""
    w, h = 2 * (rx + wide) + 4, 2 * (ry + wide) + 6
    a, Y, X, lay = canvas(w, h)
    cx, cy = w / 2, h / 2 - 1
    i, o = np.hypot((X - cx) / rx, (Y - cy) / ry), np.hypot((X - cx) / (rx + wide), (Y - cy) / (ry + wide * 0.78))
    ring, ang = (i >= 1) & (o < 1), np.arctan2((Y - cy) * rx / ry, X - cx)
    n = round((rx + ry) * math.pi / 19)
    q = np.floor((ang / math.pi + 1) / 2 * n).astype(int)
    rng = np.random.default_rng(seed)
    tone = rng.integers(3, 6, n + 1)[q]
    R = np.array([rgb(c) for c in ROCK], np.uint8)
    a[ring, :3], a[ring, 3] = R[tone[ring]], 255
    lay(ring & (np.abs(((ang / math.pi + 1) / 2 * n) % 1 - 0.5) > 0.44), ROCK[2])
    lay(ring & (o > 0.965), ROCK[2])
    lay(ring & (o > 0.90) & (o < 0.965) & (Y < cy), ROCK[6])
    lay(ring & (i < 1.05), ROCK[1])
    lay(ring & (i > 1.05) & (i < 1.10) & (Y > cy), ROCK[6])
    return Image.fromarray(a, 'RGBA')


# ---- Bramble

def bramble(n=6):
    """A mossy hill among the others: ferns on it, two little flowers, a mushroom. Once in a while it blinks, very slowly."""
    got = []
    for f in range(n):
        W, H = 168, 152
        a, Y, X, lay = canvas(W, H)
        cx, foot, up = 92, H - 8, (0, 0, 1, 1, 1, 0)[f % 6]
        h = 78 + up
        m, l, u = dome(X, Y, cx, foot - 9, 132, h - 9, 2.5, 0.62, 0.38, 1.0)
        run = back(np.clip((X - cx) / 66, -1, 1), 132, 0.38, 1.0)                              # (the rim of his shell runs up the picture with its foot)
        for x, w in ((34, 30), (136, 26)):                                              # his feet, drawn in
            d = np.hypot((X - x) / (w / 2), (Y - foot + 8) / 10)
            lay((d < 1) & (Y < foot), SKIN[1])
            lay((np.hypot((X - x + 1) / (w / 2), (Y - foot + 10) / 9) < 0.86) & (Y < foot), SKIN[2])
            for i in (-8, -2, 4):
                lay((abs(X - x - i) < 1.6) & (Y > foot - 4) & (Y < foot), '#d8ccaa')
        d = np.hypot((X - 156) / 10, (Y - foot + 26) / 4.4)                                  # a tail
        lay(d < 1, SKIN[1])
        lay(np.hypot((X - 155) / 9, (Y - foot + 27) / 3.4) < 0.9, SKIN[2])
        lay((abs(X - cx) < 62) & (Y > foot - 12 - run) & (Y < foot - 1 - run), SKIN[0])        # his belly rests on the ground
        lay((abs(X - cx) < 62) & (Y > foot - 12 - run) & (Y < foot - 5 - run), '#2c3626')
        _plates(a, m, l, X, Y, cx, foot - 9, 132, h - 9, 12)
        low = m & (Y > foot - 30)                                                         # the rim of his shell
        rim = (abs(X - cx) < 65) & (Y > foot - 17 - run) & (Y < foot - 7 - run)
        lay(rim, SHELL[3])
        lay(rim & (Y < foot - 15 - run), SHELL[5])
        lay(rim & (np.floor(X).astype(int) % 15 == 0), SHELL[1])
        lay(rim & (Y > foot - 10 - run), SHELL[2])
        over = m & (noise((H + 8, W + 8), 15, 77)[:H, :W] * 0.8 + l * 0.75 > 0.70) & (Y < foot - 20 - run)   # the moss: what one takes for a hill
        turf(a, ndimage.binary_closing(ndimage.binary_opening(over, iterations=2), iterations=2), l, 5, 0.75)
        im = Image.fromarray(a, 'RGBA').copy()
        y0 = int(np.nonzero(m.any(1))[0][0]) + 6
        for fern, x, y in ((F.fern(1, F.LEAF), 64, 30), (F.fern(2), 118, 34), (F.tuft(3), 84, 10), (F.tuft(1), 104, 12), (F.fern(3, F.LEAF), 92, 42)):
            im.alpha_composite(fern, (int(x - fern.width / 2), int(y0 + y - fern.height + 6)))
        p = Pad(W, H)
        for x, y, c in ((74, 8, ('#f4efe0', '#f0c050')), (111, 15, ('#d8604e', '#ffd268'))):                       # two little flowers,
            p.line(x, y0 + y - 1, x, y0 + y + 6, F.LEAF[3])
            p.disc(x, y0 + y - 3, 2.6, 2.6, c[0])
            p.box(x, int(y0 + y - 4), x + 1, int(y0 + y - 2), c[1])
        p.box(94, int(y0 - 3), 99, int(y0 + 5), '#e8dcc0')                                    # a mushroom
        p.box(97, int(y0 - 3), 99, int(y0 + 5), '#b8a888')
        p.disc(96, y0 - 4, 7, 4.4, '#a8403a')
        p.disc(95, y0 - 5.4, 5.4, 2.8, '#cc5c4a')
        for x, y in ((92, -6), (97, -7), (100, -4)):
            p.box(x, int(y0 + y), x + 2, int(y0 + y) + 1, '#fff0dc')
        im.alpha_composite(C.ink_all(p.im))
        p = Pad(W, H)                                                                       # his head lies on the ground before him
        q = lambda x, y, rx, ry, c, keep=lambda x, y: True: p.disc(x, y, rx, ry, c, keep)
        q(40, foot - 15, 17, 9, SKIN[1])                                                      # the neck
        q(40, foot - 17, 15, 7, SKIN[2])
        q(23, foot - 16, 19, 14, SKIN[1])
        q(22, foot - 17.5, 17.6, 12.4, SKIN[2])
        q(20, foot - 22, 12, 7, SKIN[3])
        for x, y in ((12, -25), (18, -28), (27, -26), (24, -23), (33, -20)):                      # pale scales
            p.box(x, foot + y, x + 3, foot + y + 2, SKIN[4])
        p.line(6, foot - 8, 20, foot - 6, SKIN[0])                                              # a quiet mouth
        p.dot(21, foot - 7, SKIN[0])
        p.dot(5, foot - 9, SKIN[0])
        p.dot(6, foot - 14, SKIN[0])
        for x, y in ((31, -10), (34, -13), (37, -9)):                                             # wrinkles
            p.line(x, foot + y, x + 1, foot + y + 4, SKIN[1])
        ex, ey = 19, foot - 17
        open_ = (0, 0, 0, 1, 2, 1)[f % 6]
        q(ex, ey, 5.4, 4.6, '#e8f0e4' if open_ else SKIN[1])                                       # his eye: a heavy lid, and it goes up
        if open_:
            q(ex - 1, ey + 0.4, 2.2, 2.6, '#2b2230')
            p.dot(ex - 2, ey - 1, '#ffffff')
            lid = {1: 1, 2: -2}[open_]
            q(ex, ey, 5.8, 5, SKIN[1], lambda x, y: y < ey + lid)
            p.line(ex - 5, ey + lid, ex + 5, ey + lid, SKIN[0])
        else:
            q(ex, ey - 0.6, 4.6, 3.6, SKIN[2])
            p.line(ex - 4, ey + 2, ex + 4, ey + 2, SKIN[0])
        for t in range(40):                                                                         # tiny round glasses
            c, s = math.cos(t / 40 * math.tau), math.sin(t / 40 * math.tau)
            p.dot(ex + c * 7, ey + s * 6.6, '#ffd268' if s < 0.3 else '#d8963a')
        p.line(ex + 7, ey - 1, ex + 16, ey - 3, '#d8963a')
        p.line(ex - 7, ey - 1, ex - 10, ey, '#ffd268')
        im.alpha_composite(C.ink_all(p.im))
        got.append(edge(np.array(im))[0] if False else Image.fromarray(_lined(np.array(im)), 'RGBA').copy())
    return got


def _lined(a):
    """A dark line round it, its size as it was."""
    on = a[..., 3] > 0
    for s in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        m = np.roll(on, s, (0, 1)) & ~on
        a[m, :3] = np.clip(np.roll(a[..., :3], s, (0, 1))[m] * 0.25 + np.array([26, 10, 24]), 0, 255)
        a[m, 3] = 255
    return a


# ---- what stands in the camps

def kiln(seed=0):
    """A charcoal burner's kiln: a dome of clay, a mouth full of embers. The Night keeps it burning."""
    a, Y, X, lay = canvas(84, 92)
    cx, foot = 42, 84
    m, l, u = dome(X, Y, cx, foot, 70, 52, 2.4, 0.7, 0.42, 0.66)
    R = np.array([rgb(c) for c in ('#3a2226', '#5e3830', '#84523c', '#a8704a', '#c69060', '#dcb07c')], np.uint8)
    k = np.clip(np.round(l * 4.2 + (noise((100, 92), 6, seed)[:92, :84] - 0.5) * 2), 1, 5).astype(int)
    a[m, :3], a[m, 3] = R[k[m]], 255
    rng = np.random.default_rng(seed + 8)
    for i in range(5):                                                               # cracks, and the heat in them
        x, y = cx + rng.uniform(-26, 26), foot - rng.uniform(14, 44)
        for j in range(int(rng.integers(6, 13))):
            if 0 <= int(y) < 92 and m[int(y), int(x)]:
                a[int(y), int(x)] = (*rgb('#e8702a' if j % 4 else '#ffb040'), 255)
            x, y = x + rng.choice([-1, 0, 1]), y + 1
    hole = np.hypot((X - cx) / 15, (Y - foot + 2) / 25)
    lay((hole < 1.26) & (Y < foot), ROCK[2])
    lay((hole < 1.26) & (hole > 1.14) & (Y < foot - 9), ROCK[4])
    lay((hole < 1) & (Y < foot), '#3a1420')
    lay((np.hypot((X - cx) / 12, (Y - foot + 1) / 18) < 1) & (Y < foot), '#a8341c')
    lay((np.hypot((X - cx) / 10, (Y - foot + 1) / 12) < 1) & (Y < foot), '#f07a2c')
    lay((np.hypot((X - cx) / 7, (Y - foot + 1) / 7) < 1) & (Y < foot), '#ffc860')
    top = np.hypot((X - cx) / 10, (Y - foot + 61) / 4.7)                              # the hole at its top: one looks into it
    lay(top < 1.3, '#dcb07c')
    lay(top < 1, '#3a2226')
    lay((top < 1) & (Y > foot - 61), '#a8341c')
    return edge(a)[0]


EMBERS = lambda a: (a[..., 0] > 225) & (a[..., 1] > 100) & (a[..., 2] < 110)


def straw_king():
    """The biggest scarecrow there is: a cross of beams, straw in a farmer's coat, a turnip lantern for a head and a crown of ears of corn. The others bow to him."""
    p = Pad(132, 150)
    r = np.random.default_rng(4)
    for y in range(40, 148):
        for i, k in enumerate((3, 5, 4, 4, 3, 2, 1)):
            p.dot(63 + i, y, OAK[k - (1 if (y * 3 + i * 5) % 19 == 0 and k > 1 else 0)])
    for x in range(8, 124):
        for i, k in enumerate((5, 4, 3, 2, 1)):
            p.dot(x, 58 + i + round(4 * ((x - 66) / 58) ** 2), OAK[k])
    straws = Pad(132, 150)
    for s in (-1, 1):                                                                # straw hands, and what falls out of the sleeves
        for i in range(60):
            x, y = 66 + s * r.uniform(46, 60), 62 + r.uniform(-4, 10)
            straws.line(x, y, x + s * r.uniform(-2, 6), y + r.uniform(4, 15), HAY[int(r.integers(1, 6))])
    for i in range(140):                                                             # and under the coat
        x = 66 + r.uniform(-24, 24)
        straws.line(x, 112, x + r.uniform(-4, 4), 112 + r.uniform(8, 20), HAY[int(r.integers(1, 6))])
    p.im.alpha_composite(C.ink_all(straws.im, '#43281f'))
    coat = Pad(132, 150)
    B = ['#3a2230', '#5e3438', '#824c44', '#a46a54', '#c08a6a']
    for y in range(54, 116):
        half = 15 + (y - 54) * 0.20 + (2 if y > 104 else 0)
        for x in range(int(66 - half), int(66 + half) + 1):
            u = (x - 66) / half
            fold = math.sin(x * 0.55 + y * 0.03)
            if y > 110 and (x * 7) % 5 < y - 110:
                continue
            coat.dot(x, y, B[max(0, min(4, (3 if u < -0.3 else 2) + (fold > 0.6) - (fold < -0.5) - (u > 0.7)))])
    for s in (-1, 1):                                                                # sleeves along the beam, they hang open
        for d in range(12, 50):
            x, y = 66 + s * d, 54 + 4 * (d / 58) ** 2
            for j in range(int(13 + d * 0.16 + (d * 3 % 5) * (d > 46))):
                coat.dot(x, y + j, B[max(0, (3 if j < 3 else 2 if j < 10 else 1) + (math.sin(d * 0.5) > 0.5) - (s > 0))])
    for x, y, c in ((58, 78, '#c8a24a'), (71, 92, '#6f8a4a'), (52, 98, '#6f8a4a'), (95, 60, '#c8a24a')):                  # patches
        coat.box(x, y, x + 9, y + 8, c)
        for i in range(0, 9, 2):
            coat.dot(x + i, y, '#f0e0b0')
            coat.dot(x + i, y + 7, '#f0e0b0')
    for x in range(51, 82):                                                          # a rope for a belt
        coat.dot(x, 88 + (x % 3 == 0), '#d8c090')
        coat.dot(x, 89 + (x % 3 == 0), '#8a6c44')
    p.im.alpha_composite(C.ink_all(coat.im))
    head = Pad(132, 150)
    for x0 in range(52, 81, 4):                                                      # the crown
        high = 15 + (x0 * 7 % 9)
        for j in range(high):
            head.dot(x0 + (x0 - 66) * 0.018 * j, 24 - j, HAY[3 if j < high - 8 else 5])
            if j > high - 8:
                head.dot(x0 + (x0 - 66) * 0.018 * j + 1, 24 - j, HAY[4])
                head.dot(x0 + (x0 - 66) * 0.018 * j - 1, 24 - j, HAY[2])
    head.disc(66, 38, 18, 16, '#6e3450')                                             # a turnip, hollowed out
    head.disc(64, 37, 16, 14, '#a8607c')
    head.disc(61, 33, 10, 8, '#cc8ca0')
    head.disc(66, 47, 11, 6, '#e8d8d4')
    head.box(50, 24, 83, 28, '#d8c090')
    head.box(50, 27, 83, 28, '#8a6c44')
    for s in (-1, 1):                                                                # its eyes and its teeth burn violet: the Night sits in it
        for i in range(8):
            for j in range(i // 2 + 1):
                head.dot(66 + s * (4 + i), 38 - i // 3 + j - 1, '#a070f0' if j and i < 6 else '#d8b4ff')
    for i, x in enumerate(range(56, 77, 3)):
        head.box(x, 45 + (i % 2), x + 2, 48 + (i % 2), '#b88cff')
    p.im.alpha_composite(C.ink_all(head.im))
    return trim(C.ink(p.im))


def trilithon(seed=0, w=92, h=78):
    """Two stones and a third that somebody laid over them."""
    a, b = F.menhir(seed * 2 + 11, 26, h - 14, ROCK), F.menhir(seed * 2 + 12, 24, h - 16, ROCK)
    im = Image.new('RGBA', (w, h))
    im.alpha_composite(a, (4, h - a.height))
    im.alpha_composite(b, (w - 30, h - 1 - b.height))
    top = F.boulder(seed + 140, w - 2, 23, ROCK, grass=False)
    q = np.array(im)
    shade = np.zeros((h, w), bool)
    shade[top.height - 2:top.height + 5] = True
    tint(q, shade, 0.6)
    im = Image.fromarray(q, 'RGBA').copy()
    im.alpha_composite(top, (1, 0))
    big = Image.new('RGBA', (w, h + 8))
    big.alpha_composite(im, (0, 8))
    b = np.array(big)
    lid = np.array(top)[..., 3] > 0
    here = np.zeros((h + 8, w), bool)
    here[8:8 + top.height, 1:1 + top.width] = lid
    up = np.zeros_like(here)
    for i in range(1, 8):
        up[:-i] |= here[i:]
    up &= b[..., 3] == 0
    b[up] = (*rgb(ROCK[5]), 255)
    b[up & (noise((h + 20, w + 20), 5, seed)[:h + 8, :w] > 0.62)] = (*rgb(ROCK[4]), 255)
    return Image.fromarray(_lined(b), 'RGBA').copy()


def stone_shell(seed=0, w=66):
    """Where one of the tortoise elders lies: a shell of stone, a sign cut into its biggest plate."""
    h = round(w * 0.62)
    hh = h + int(SLANT * w * 0.40 * 1.9)
    a, Y, X, lay = canvas(w + 8, hh + 12)
    cx, foot = w / 2 + 4, hh + 6
    m, l, u = dome(X, Y, cx, foot, w, h - 4, 2.5, 0.64, 0.40, 1.0)
    h = foot - np.nonzero(m.any(1))[0][0]
    at = [(cx, foot - h * 0.66), *[(cx + w * 0.30 * s, foot - h * 0.50) for s in (-1, 1)], *[(cx + w * q, foot - h * 0.16) for q in (-0.42, -0.15, 0.15, 0.42)]]
    d = np.stack([np.hypot(X - x, (Y - y) * 1.1) for x, y in at], -1)
    who, d = d.argmin(-1), np.sort(d, -1)
    gap = d[..., 1] - d[..., 0]
    R = np.array([rgb(c) for c in ROCK], np.uint8)
    k = np.clip(np.round(l * 4.4 + 0.3 + np.random.default_rng(seed).normal(0, 0.3, 7)[who] - 0.8 * ((gap > 4) & (gap < 6))), 1, 6).astype(int)
    k = np.where(gap < 1.8, 1, k)
    a[m, :3], a[m, 3] = R[k[m]], 255
    lay(m & (np.hypot(X - cx, (Y - foot + h * 0.66) * 1.1) < 5) & (np.hypot(X - cx, (Y - foot + h * 0.66) * 1.1) > 3.2), ROCK[1])
    for i in range(6):
        t = i / 6 * math.tau
        lay((abs(X - cx - math.cos(t) * 7) < 0.8) & (abs(Y - foot + h * 0.66 - math.sin(t) * 6.4) < 0.8), ROCK[1])
    moss = m & (noise((hh + 30, w + 30), 7, seed + 50)[:hh + 12, :w + 8] > 0.66) & (gap < 7)
    turf(a, moss, l, seed, 0.8)
    return edge(a)[0]


def giant(seed=0):
    """An oak as old as the hills that a storm laid down. It is hollow: one could stand up in it, and somebody does."""
    W, H = 250, 104
    p = Pad(W, H)
    r = np.random.default_rng(12)
    streak = r.integers(0, 9, 900)
    y0, R = 62, 33
    torn = [int(12 * abs(math.sin(j * 0.9)) + 9 * abs(math.sin(j * 0.37 + 1))) for j in range(90)]
    for x in range(48, 246):                                                         # the trunk, its bark in long furrows, its other end splintered
        t = (x - 48) / 188
        rad = R * (1 - 0.34 * t) + 2 * math.sin(x * 0.07)
        for j in range(int(-rad), int(rad) + 1):
            v = j / rad
            if x > 244 - torn[j + 40] - abs(v) * 9:
                continue
            if x > 236 - torn[j + 40] - abs(v) * 9:
                p.dot(x, y0 + j + 3 * t, OAK[5 if j % 3 else 3])
                continue
            k = 4 if -0.72 < v < -0.34 else 3 if v < 0.16 else 2 if v < 0.66 else 1
            if streak[((j + 40) * 17 + int(x + 3 * math.sin(j)) // 11 * 7) % 900] < 2 or (j + int(2 * math.sin(x * 0.11 + j))) % 7 == 0:
                k = max(0, k - 1)
            p.dot(x, y0 + j + 3 * t, OAK[k])
    for bx, lean, long, wide in ((196, 0.5, 46, 10), (222, 0.9, 34, 8), (150, -0.35, 24, 9)):                             # what is left of its boughs
        for i in range(long):
            for k in range(wide):
                q = max(3, wide - i * 0.10)
                if k < q:
                    p.dot(bx + lean * i + k - q / 2, y0 - 22 - i * 0.62, OAK[4 if k < 2 else 3 if k < q * 0.55 else 2 if k < q * 0.85 else 1])
    p.disc(50, y0, 23, R + 4, OAK[1])                                                 # its hollow end: the rim of wood, then the dark
    p.disc(49, y0, 21, R + 2, OAK[4])
    p.disc(49, y0, 19, R, OAK[5])
    p.disc(50, y0 + 1, 16, R - 4, OAK[2])
    p.disc(51, y0 + 1, 15, R - 6, '#2a1a24')
    p.disc(53, y0 + 3, 12, R - 10, '#170f1c')
    for i in range(18):
        a = i / 18 * math.tau
        p.dot(49 + math.cos(a) * 18, y0 + math.sin(a) * (R - 1.5), OAK[3])
    im = C.ink(p.im)
    a = np.array(im)
    h, w = a.shape[:2]
    m = np.zeros((h, w), bool)
    n = noise((h + 8, w + 8), 13, 6)[:h, :w]
    for x in range(44, w - 8):                                                         # moss along its back
        col = np.nonzero(a[:, x, 3])[0]
        col = col[col > 12]
        if len(col):
            m[col[0]:col[0] + int(4 + 20 * max(0, n[30, x] - 0.25)), x] = True
    m &= a[..., 3] > 0
    turf(a, m, np.full((h, w), 0.7), 7, 0.7)
    im = Image.fromarray(a, 'RGBA').copy()
    for f, x, y in ((F.fern(1, F.LEAF), 120, 34), (F.fern(2, F.LEAF), 176, 36), (trim(P.HOME(69, 595, 93, 620)), 96, 30)):
        im.alpha_composite(f, (x, y - f.height + 6))
    return trim(im)


def pyre(seed=0):
    """A signal fire that was never lit, or that went out: trunks leaned against each other, as high as two men."""
    p = Pad(112, 104)
    for i, (x0, x1, top, k0) in enumerate(((20, 50, 16, 1), (92, 60, 14, 1), (34, 53, 8, 0), (78, 57, 6, 0), (56, 56, 2, 0), (8, 46, 30, 0), (104, 64, 32, 0))):
        n = 96 - top
        for j in range(n + 1):
            t = j / n
            x, y = x0 + (x1 - x0) * t, 98 - (98 - top) * t - (4 if k0 else 0)
            for k in range(10):
                c = (2, 3, 4, 5, 4, 4, 3, 3, 2, 1)[k] - k0 - (1 if (j * 3 + k * 7 + i * 5) % 23 == 0 else 0)
                p.dot(x + k - 5, y, OAK[max(1, c)])
        p.disc(x1, top, 5, 2.4, OAK[5])
        p.disc(x1, top, 2.6, 1.2, OAK[3])
    for y in (58, 62):
        for x in range(28, 86):
            p.dot(x, y + 3 * math.sin((x - 28) / 58 * math.pi), '#d8c090')
            p.dot(x, y + 1 + 3 * math.sin((x - 28) / 58 * math.pi), '#8a6c44')
    return C.ink(p.im)


def peat(seed=0):
    """Cut peat, stacked to dry: dark bricks in rows, one over the other."""
    p = Pad(64, 44)
    M = ['#241a22', '#3a2a2a', '#523a30', '#6c4e3a', '#88684a']
    for j, n in enumerate((6, 5, 4, 3)):
        for i in range(n):
            x, y = 3 + j * 5 + i * 10, 34 - j * 8
            p.box(x, y - 5, x + 9, y, M[4 if j == 3 else 3])
            p.box(x, y - 5, x + 9, y - 4, M[4])
            p.box(x, y, x + 9, y + 8, M[2])
            p.box(x, y, x + 1, y + 8, M[3])
            p.box(x + 8, y, x + 9, y + 8, M[0])
            p.box(x, y + 7, x + 9, y + 8, M[0])
            for k in range(3):
                p.dot(x + 2 + (i * 5 + k * 3 + j) % 6, y + 2 + (k * 2 + i) % 5, M[1])
    return C.ink(p.im)


def berry_bush(seed=0, ramp=None, big=1.0, n=22, cols=('#c23a4e', '#ff9a92', '#7c2038')):
    """Mossberries; and with other `cols` the gorse that flowers on these hills."""
    a = np.array(F.bush(seed, ramp or F.LEAF, big))
    h, w = a.shape[:2]
    rng = np.random.default_rng(seed + 31)
    ok = ndimage.binary_erosion(a[..., 3] > 0, iterations=3)
    ys, xs = np.nonzero(ok)
    got = []
    for i in rng.permutation(len(ys)):
        y, x = int(ys[i]), int(xs[i])
        if len(got) >= n or y > h * 0.9:
            continue
        if all(abs(x - u) > 3 or abs(y - v) > 3 for u, v in got):
            got.append((x, y))
            a[y:y + 2, x:x + 2, :3] = rgb(cols[0])
            a[y, x, :3] = rgb(cols[1])
            a[y + 1, x + 1, :3] = rgb(cols[2])
    return Image.fromarray(a, 'RGBA').copy()


GORSE = ('#e0a834', '#ffe48a', '#a8702a')


def carrot(i=0):
    """Out of the ground, with its green on."""
    rows = [['.......oo..', 'g.g.oCCCcoo', '.gGgCLLCCco', 'g.g.oCCccoo', '.......oo..'], ['..oo.......', 'oocCCCo.g.g', 'ocCCLLCgGg.', 'oocccCo.g.g', '..oo.......'],
            ['g.g.g', '.gGg.', 'oCCCo', 'oCLCo', 'oCCco', '.oCo.', '.oco.', '..o..']][i % 3]
    return grid(rows, {'g': F.LEAF[5], 'G': F.LEAF[3], 'o': CARROT[0], 'C': CARROT[2], 'c': CARROT[1], 'L': CARROT[3]})


def carrot_top(seed=0):
    """How it stands in its row: feathery green, and a bit of orange at its foot."""
    im = F.tuft(seed + 50, F.LEAF, 7, 10)
    p = Pad(im.width, im.height + 2)
    p.im.alpha_composite(im)
    p.box(im.width // 2 - 2, im.height - 2, im.width // 2 + 2, im.height + 1, CARROT[2])
    p.box(im.width // 2 - 2, im.height - 2, im.width // 2 + 1, im.height - 1, CARROT[3])
    return p.im


def carrot_crate(seed=0):
    p = Pad(36, 30)
    for i, (x, y) in enumerate(((7, 9), (14, 7), (21, 8), (28, 9), (10, 12), (18, 12), (25, 12))):
        p.disc(x, y, 4, 3.6, CARROT[1])
        p.disc(x - 0.6, y - 0.6, 3, 2.6, CARROT[2])
        p.dot(x - 1, y - 2, CARROT[3])
        for k in (-2, 0, 2):
            p.line(x, y - 3, x + k, y - 7, F.LEAF[4 if k else 5])
    p.box(2, 14, 34, 28, WOOD[2])
    for y in (14, 19, 24):
        p.box(2, y, 34, y + 1, WOOD[4])
        p.box(2, y + 3, 34, y + 4, WOOD[1])
    for x in (2, 31):
        p.box(x, 13, x + 3, 28, WOOD[3])
    return C.ink(p.im)


def clod(i=0):
    """Earth that somebody threw up."""
    p = Pad(20, 12)
    M = ['#4e2e2a', '#6b4232', '#83543c', '#a8704c']
    for x, y, r in (((6, 7, 4.4), (13, 7, 3.6), (10, 4, 3)) if i % 2 else ((7, 6, 4), (14, 8, 3))):
        p.disc(x, y, r, r * 0.8, M[1])
        p.disc(x - 0.6, y - 0.8, r * 0.74, r * 0.52, M[2])
        p.dot(x - 1, y - 2, M[3])
    return p.im


def dry_wall(seed=0, n=3):
    """A piece of a sheepfold: field stones laid without mortar, and some have come down."""
    w = n * 26
    p = Pad(w + 8, 42)
    r = np.random.default_rng(seed + 90)
    for j, y in enumerate((34, 26, 18, 11)):
        x = 2 + (j % 2) * 6
        while x < w - 4 - (j == 3) * 8:
            q = int(r.integers(11, 18))
            if j == 3 and r.random() < 0.34:
                x += q
                continue
            k = int(r.integers(3, 5))
            p.disc(x + q / 2, y, q / 2, 5, ROCK[1])
            p.disc(x + q / 2, y - 0.4, q / 2 - 1, 4, ROCK[k])
            p.disc(x + q / 2 - 1, y - 1.6, q / 2 - 3, 2, ROCK[k + 1])
            x += q - 1
    im = C.ink(p.im)
    a = np.array(im)
    for x in range(im.width):
        col = np.nonzero(a[:, x, 3])[0]
        if len(col) and (x // 9 * 7 + seed) % 5 < 2:
            for q in range(1 + (x * 5) % 3):
                a[col[0] + q, x] = (*rgb(TURF[5 if q == 0 else 3]), 255)
        if len(col):
            for q in range(1 + (x * 3) % 4):
                a[col[-1] - q, x] = (*rgb(TURF[4 if q else 2]), 255)
    return Image.fromarray(a, 'RGBA').copy()


def skeps(seed=0):
    """Three beehives of straw on a board, under a little roof."""
    p = Pad(88, 62)
    for x in (6, 76):
        p.box(x, 14, x + 5, 60, WOOD[2])
        p.box(x, 14, x + 2, 60, WOOD[3])
    p.box(3, 44, 85, 50, WOOD[3])
    p.box(3, 44, 85, 46, WOOD[4])
    p.box(3, 49, 85, 50, WOOD[1])
    for i, cx in enumerate((20, 44, 68)):
        for y in range(20, 45):
            half = 10.5 * math.sqrt(max(0, 1 - ((45 - y) / 25) ** 2)) + 0.5
            for x in range(int(cx - half), int(cx + half)):
                u = (x - cx) / half
                p.dot(x, y, HAY[0 if y % 5 == 0 else 5 if u < -0.35 and y < 34 else 4 if u < 0.1 else 3 if u < 0.6 else 2])
        p.disc(cx, 40, 3, 2.6, '#33222e')
    for y in range(13):                                                                # the roof
        for x in range(0, 88):
            p.dot(x, 4 + y, WOOD[4 if y < 2 else 3 if y % 5 < 3 else 2])
    p.box(0, 16, 88, 18, WOOD[1])
    im = C.ink(p.im)
    q = Pad(im.width, im.height)
    q.im.alpha_composite(im)
    for x, y, n in ((33, 46, 9), (57, 46, 12), (71, 46, 6)):                            # honey runs over the board
        for j in range(n):
            q.box(x, y + j, x + 3 - (j > n - 3), y + j + 1, HONEY[3 if j < n - 2 else 2])
        q.dot(x, y, HONEY[5])
    return q.im


def honey_pot(seed=0):
    """A big pot of clay, full to the brim, and a little over it."""
    from maps.slant import Pad as Slanted
    p, clay = Slanted(26, 28), ['#5a3428', '#8a5638', '#b47a4c', '#d49c68', '#ecc08c']
    p.round(12, 9, 9, 13, lambda t, u: clay[max(0, min(4, (3 if u < -0.35 else 2 if u < 0.35 else 1) - (t > 0.88) + (0.2 < t < 0.28)))], 7)
    p.lid(12, 9, 9.4, clay[3])
    p.lid(12, 9.2, 7.8, clay[0])
    p.lid(12, 9.6, 7.2, HONEY[2])
    p.lid(10.6, 9.2, 4, HONEY[4])
    for x, n in ((5, 9), (8, 5), (17, 10)):
        for j in range(n):
            p.dot(x, 12 + j, HONEY[3])
            p.dot(x + 1, 12 + j, HONEY[2])
        p.dot(x, 12 + n, HONEY[1])
    return p.ink()


def feast(seed=0):
    """A table for twenty, laid for the spring feast: pies, loaves, a round cheese, a bowl of berries. They eat it up themselves now."""
    p = Pad(150, 58)
    for x in (10, 70, 132):
        p.box(x, 34, x + 7, 56, WOOD[2])
        p.box(x, 34, x + 2, 56, WOOD[3])
        p.box(x + 6, 34, x + 7, 56, WOOD[1])
    for y in range(10, 33):                                                             # its top, seen from above
        for x in range(2, 148):
            seam = (y - 10) % 8 == 7
            p.dot(x, y, WOOD[2 if seam else 4 if (x * 5 + y * 11) % 29 else 3])
    p.box(2, 33, 148, 38, WOOD[2])
    p.box(2, 37, 148, 38, WOOD[1])
    for x in range(44, 108):                                                            # a runner, hearth-orange, that hangs over its edge
        for y in range(10, 43 - (x % 4 == 0)):
            p.dot(x, y, HEARTH[2 if y < 33 else 1] if (x - 44) % 9 or y > 33 else HEARTH[3])
    im = C.ink(p.im)
    q = Pad(im.width, im.height + 6)
    q.im.alpha_composite(im, (0, 6))
    def dish(x, y, rx, ry, *tones):
        for i, c in enumerate(tones):
            q.disc(x, y - i * 0.9, rx - i * 1.7, ry - i * 1.1, c)
    for x in (20, 128):                                                                 # pies, a slice gone
        dish(x, 24, 11, 6, LINE, '#a8643a', '#d8964c', '#f0bc6c')
        for k in range(-7, 8, 4):
            q.line(x + k, 19, x + k + 2, 24, '#a8643a')
    dish(76, 22, 12, 7, LINE, '#c89a34', '#f0cc5c', '#fbe69a')                              # the cheese
    for a, b in ((72, 20), (80, 22), (77, 18)):
        q.box(a, b, a + 2, b + 1, '#c89a34')
    for x, y in ((46, 21), (52, 26), (104, 25)):                                         # loaves
        dish(x, y, 8, 4.6, LINE, '#9c5c30', '#cc8848', '#eab874')
    dish(104, 16, 8, 4, LINE, '#e8dcc0', '#8a2440')
    for a, b in ((100, 13), (104, 12), (107, 14), (102, 15)):
        q.disc(a, b, 1.6, 1.6, '#c23a4e')
        q.dot(a, b - 1, '#ff9a92')
    for x, y in ((36, 15), (62, 28), (92, 29), (116, 15)):                                 # mugs
        q.box(x - 1, y - 1, x + 6, y + 7, LINE)
        q.box(x, y, x + 5, y + 6, WOOD[3])
        q.box(x, y, x + 2, y + 6, WOOD[4])
        q.box(x, y, x + 5, y + 2, '#fff6e0')
    return trim(q.im)


def fish_rack(seed=0):
    """Fish from the weir, hung up in the smoke."""
    p = Pad(76, 54)
    for x in (6, 64):
        for s in (-1, 1):
            p.line(x + 3, 6, x + 3 + s * 6, 52, OAK[3 if s < 0 else 2], 3)
    for x in range(2, 74):
        for i, k in enumerate((5, 4, 3, 2)):
            p.dot(x, 8 + i, OAK[k])
    for i, x in enumerate(range(15, 62, 8)):
        c = (('#4a6a80', '#7fa0b0', '#c8dce0'), ('#8a5a3a', '#c08a58', '#ecc890'))[(i + seed) % 2]
        p.line(x, 11, x, 15, '#d8c090')
        for j in range(20 + (i * 3) % 4):
            half = (1, 2, 3, 3.6, 4, 4, 4, 3.6, 3.2, 2.8, 2.4, 2, 1.6, 1.2, 1, 1.6, 2.6, 3.4, 4, 4, 3, 2, 1, 1)[j]
            for k in range(int(-half), int(half) + 1):
                p.dot(x + k, 15 + j, c[2 if k < -1 else 1 if k < 2 else 0])
        p.dot(x - 1, 18, LINE)
    return C.ink(p.im)


def felt(seed=0):
    """A frame with new felt stretched on it, to dry."""
    p = Pad(60, 58)
    cols = [HEARTH, ['#1e3a44', '#2c5660', '#3f7a80', '#5f9e9c', '#92c6ba'], FELT, ['#4a3a1a', '#7a5e24', '#b8902e', '#dcb448', '#f4dc8c']][seed % 4]
    for x in (4, 50):
        for y in range(4, 57):
            for i, k in enumerate((3, 5, 4, 3, 1)):
                p.dot(x + i, y, OAK[k])
    for y in (6, 42):
        for x in range(1, 58):
            for i, k in enumerate((5, 4, 3, 1)):
                p.dot(x, y + i, OAK[k])
    for x in range(12, 48):
        for y in range(12, 40):
            wave = math.sin(x * 0.45 + y * 0.08)
            edge_ = y in (12, 39) or x in (12, 47)
            mark = abs((x - 29.5) / 9) + abs((y - 25.5) / 8)
            p.dot(x, y, cols[1] if edge_ else cols[4] if 0.72 < mark < 1.02 else cols[3] if wave > 0.35 else cols[2])
    for x in range(13, 48, 7):                                                           # laced to the frame
        p.line(x, 10, x + 2, 13, '#e8dcc0')
        p.line(x, 42, x + 2, 39, '#e8dcc0')
    return C.ink(p.im)


def vat(i=0):
    """A tub of dye."""
    im = Pad(36, 27)
    im.im.alpha_composite(goods.tub(i))
    dark, mid, light = ((HEARTH[1], HEARTH[2], HEARTH[4]), ('#1e3a44', '#3f7a80', '#92c6ba'), ('#7a5e24', '#d0a03a', '#f4dc8c'))[i % 3]
    im.disc(17, 8, 13.6, 4.8, dark)
    im.disc(17, 8.6, 12.4, 4, mid)
    im.line(10, 8, 17, 8, light)
    im.line(20, 10, 24, 10, light)
    return im.im


def cellar(seed=0):
    """A root cellar under the old oak: a low mound, a round door that stands open, and it is dark in there. A violet rag hangs at it."""
    a, Y, X, lay = canvas(104, 96)
    cx, foot = 52, 88
    m, l, u = dome(X, Y, cx, foot, 92, 46, 2.3, 0.72)
    turf(a, m, l, seed + 40, 0.6)
    d = np.hypot(X - cx, Y - foot + 15)
    ring = (d < 21) & (Y < foot)
    q = np.floor((np.arctan2(Y - foot + 15, X - cx) / math.pi + 1) * 8).astype(int)
    for k in range(3):
        lay(ring & (q * 5 % 3 == k), STONEWORK[2 + k])
    lay(ring & (np.abs(((np.arctan2(Y - foot + 15, X - cx) / math.pi + 1) * 8) % 1 - 0.5) > 0.42), STONEWORK[1])
    lay((d < 16) & (Y < foot), '#170f1c')
    lay((d < 16) & (Y > foot - 7) & (Y < foot) & (abs(X - cx) < 4 + Y - foot + 8), '#3a2526')
    for i in range(9):                                                                     # its door, pushed aside
        x = cx + 15 + i
        h = int(17 * math.sqrt(max(0, 1 - ((i - 2) / 8) ** 2)))
        lay((abs(X - x - 0.5) < 0.6) & (abs(Y - foot + 16) < h) & (Y < foot + 1), OAK[2 if i % 4 == 0 else 4 if i < 4 else 3])
    p = Pad(104, 96)
    p.im.alpha_composite(edge(a, None, 0)[0] if False else Image.fromarray(_lined(a), 'RGBA'))
    rag = Pad(12, 20)
    C.rag(rag, 2, 1, 8, 14, seed)
    p.im.alpha_composite(C.ink(rag.im), (cx - 20, foot - 34))
    return trim(p.im)


DIRT = ['#3a2428', '#5e3c2c', '#86583a', '#aa764a', '#ca965e', '#e6be86']                   # freshly dug: redder than the trodden ways
ROOT = ['#3a2428', '#7a5a44', '#a88660', '#d2b084']


def burrow(seed=0, ours=False):
    """Where hares, foxes and wolves of the Night come out: a hole dug into a bank of turf. What makes one see it: how black and how big it is, the roots that hang over it, the turf that
    overhangs them, and before it all the earth that was thrown out (spill, which lies on the ground)."""
    a, Y, X, lay = canvas(108, 60)
    rng = np.random.default_rng(seed + 3)
    cx, foot, side = 54, 54, 1 - seed % 2 * 2
    m2, l2, _ = bun(X, Y, cx + side * (24 + seed % 3 * 2), foot, 46, 23 + seed % 3 * 3, 2.0, 0.7)         # a bank is no bun: it runs out to one side
    turf(a, m2, l2 * 0.94, seed + 75, 0.62)
    m, l, u = bun(X, Y, cx - side * 4, foot, 68 + seed % 3 * 4, 36 + seed % 2 * 3, 2.3, 0.66)
    turf(a, m, l, seed + 70, 0.62)
    hx, hy = cx - side * 3, foot - 10
    d = np.hypot((X - hx) / 15.5, (Y - hy) / 14.5) * (1 + (noise((70, 120), 8, seed + 9)[:60, :108] - 0.5) * 0.34)
    bare = m & (d < 1.52) & ~((Y < hy) & (d > 1.34))                                          # the bare earth round it, more of it low down
    k = np.clip((3.2 - 1.9 * (d - 1) - (Y < hy) * 1.0 + (X - hx) / 40 * 0).round().astype(int), 1, 4)
    for i in range(1, 5):
        lay(bare & (k == i), DIRT[i])
    lay(bare & (d < 1.16) & (Y < hy + 4), DIRT[1])                                             # in the shade of what hangs over
    for _ in range(9):                                                                         # stones in it
        t = rng.uniform(0, math.tau)
        x, y = hx + math.cos(t) * 20, hy + math.sin(t) * 18
        if 0 < y < foot - 2 and bare[int(y), int(x)]:
            lay((abs(X - int(x) - 1) < 1.6) & (abs(Y - int(y) - 1) < 1.1), ROCK[4])
            lay((abs(X - int(x) - 1) < 1.6) & (abs(Y - int(y) - 1.5) < 0.6), ROCK[2])
    hole = (d < 1) & (Y < foot)
    lay(hole, '#140c18')
    deep = (Y - (foot - 9)) / 9                                                                # a little light falls in on its floor
    lay(hole & (deep > 0.15) & (d < 0.96), '#24151e')
    lay(hole & (deep > 0.5) & (d < 0.93), '#3a2428')
    lay(hole & (deep > 0.82) & (d < 0.9), DIRT[1])
    p = Pad(108, 60)
    p.im.alpha_composite(Image.fromarray(a, 'RGBA'))
    for dx, n in ((-6 * side, 7), (1 * side, 11), (4 * side, 5)):                                # thin roots hang from the lip,
        for i in range(n + 5):
            p.dot(hx + dx + math.sin(i * 0.34 + dx) * 1.3, hy - 16 + i, ROOT[2 if i < n else 1])
    grown = []                                                                                 # and a thick one grows along the rim, out of the bank and into it again
    for i in range(60):
        t = math.pi * (1.06 - 0.01225 * i) if side > 0 else math.pi * (-0.06 + 0.01225 * i)
        grown.append((hx + 17.5 * math.cos(t) * (1 + 0.05 * math.sin(i * 0.25)), hy + 2 - 17.5 * math.sin(t), 2.7 - i * 0.024))
    for k, (more, c) in enumerate(((1.0, ROOT[0]), (0, ROOT[1]), (-0.6, ROOT[2]), (-1.5, ROOT[3]))):
        for x, y, r in grown:
            if r + more > 0.4:
                p.disc(x - 0.5 * (k > 1), y - 0.5 * (k > 1), r + more, r + more, c)
    b = np.array(p.im)
    lip = m & (d > 1.16) & (d < 1.5) & (Y < hy - 6)                                            # and the turf hangs over its upper edge
    turf(b, lip & (rng.random(lip.shape) < 2), np.full(l.shape, 0.66), seed + 90, 0.9)
    b = _lined(b)
    b[(Y > foot - 0.5) & (abs(X - hx) < 17)] = 0                                                 # no line before the hole: its floor runs out into the earth that lies there (spill)
    p.im = Image.fromarray(b, 'RGBA')
    for x in range(2, 106, 5):                                                                 # the meadow's grass stands before its foot
        x += int(rng.integers(0, 4))
        if abs(x - hx) > 20 and x < 108 and (m | m2)[foot - 4, min(107, x)]:
            for dx, n in BLADES[int(rng.integers(4))]:
                for j in range(n):
                    p.dot(x + dx, foot + 2 - j, TURF[2 if j < 2 else 4])
    if not ours:                                                                               # violet, as at all their doors (a hedgehog hangs up nothing)
        rag = Pad(10, 16)
        C.rag(rag, 1, 1, 7, 11, seed)
        p.im.alpha_composite(C.ink(rag.im), (int(hx + side * 15) - 4, hy - 9))
    x0, _, x1, y1 = p.im.getbbox()                                                               # (the hole in its middle)
    half = int(max(hx - x0, x1 - hx)) + 1
    return p.im.crop((hx - half, 0, hx + half, y1)).crop((0, 8, half * 2, y1))


def spill(seed=0):
    """The earth that was thrown out of a burrow: a tongue that runs out from the hole and widens, clods on it, and the scratches of paws. For the ground; its middle top is the hole's sill."""
    a, Y, X, lay = canvas(84, 34)
    rng = np.random.default_rng(seed + 11)
    n = noise((60, 100), 7, seed + 21)[:34, :84]
    heaps = [(42, 4, 17, 8), (42 - 4 * (seed % 2 * 2 - 1), 12, 24, 10), (30 + seed % 3 * 2, 17, 16, 8), (55 - seed % 2 * 4, 18, 17, 8), (43 + seed % 3 * 3, 22, 17, 8)]          # shovelled out heap upon heap
    m = np.zeros(Y.shape, bool)
    for x, y, rx, ry in heaps:
        d = np.hypot((X - x) / rx, (Y - y) / ry) + (n - 0.5) * 0.3
        on = d < 1
        m |= on
        lay(on, DIRT[3])
        lay(on & (d + (Y - y) / ry * 0.5 < 0.62), DIRT[4])                                     # each lighter on its back
        lay(on & (d > 0.86) & (Y > y), DIRT[2])
    lay(m & (Y < 5), DIRT[2])
    t = np.clip(Y / 30, 0, 1)
    for s in (-1, 1):                                                                          # dragged out with both paws
        for i in (*range(5), *range(8, 12)):
            x, y = 42 + s * (5 + i * 0.5), 5 + i * 1.2
            lay(m & (abs(X - x) < 1.1) & (abs(Y - y) < 0.9), DIRT[2])
    for _ in range(26):
        x, y = int(rng.integers(6, 76)), int(rng.integers(8, 31))
        if m[y, x]:
            w = int(rng.integers(2, 5))
            lay((X > x) & (X < x + w) & (Y > y) & (Y < y + 2), DIRT[5])
            lay((X > x) & (X < x + w) & (Y > y + 2) & (Y < y + 3), DIRT[1])
    return Image.fromarray(a)


def kite(n=8, cols=HEARTH):
    """A fox-kit's kite on its string: it pulls at the peg, dips, and swings round again. Its tail comes after."""
    got = []
    for f in range(n):
        p = Pad(86, 128)
        t = f / n * math.tau
        kx, ky = 56 + 8 * math.sin(t), 24 + 5 * math.sin(2 * t + 0.6)
        x0, y0 = 10, 122
        for i in range(90):                                                                  # the string, hanging a little
            u = i / 89
            p.dot(x0 + (kx - x0) * u, y0 + (ky + 8 - y0) * u + 9 * math.sin(u * math.pi), '#e8dcc0')
        lean = 0.35 + 0.16 * math.cos(t)
        c, s = math.cos(lean), math.sin(lean)
        for y in range(-22, 23):
            for x in range(-22, 23):
                a, b = x * c + y * s, -x * s + y * c                                          # along and across it
                if abs(a) / 12 + (abs(b + 3) / 15 if b < -3 else abs(b + 3) / 20) < 1:
                    k = 3 if a < 0 else 2
                    if abs(a) < 0.8 or abs(b + 3) < 0.8:
                        k = 0
                    elif (b < -3) == (a < 0):
                        k += 1
                    p.dot(kx + x, ky + y, cols[k])
        px, py = kx - 17 * s * -1 * 0 + 17 * -s, ky + 17 * c
        for i in range(26):                                                                   # the tail, with its bows
            x, y = px - i * 0.55 + 5 * math.sin(t - i * 0.34), py + i * 1.15
            p.dot(x, y, '#e8dcc0')
            if i % 7 == 5:
                p.box(int(x) - 2, int(y) - 1, int(x) + 3, int(y) + 2, cols[3 if i % 2 else 2])
        p.box(8, 118, 12, 126, OAK[3])
        p.box(8, 118, 10, 126, OAK[5])
        got.append(C.ink_all(p.im))
    return got


def banner(n=8):
    """The tribes' banner on its pole: hearth-orange felt with a paw on it."""
    got = []
    for f in range(n):
        p = Pad(40, 74)
        for y in range(3, 73):
            for i, c in enumerate((OAK[5], OAK[4], OAK[2])):
                p.dot(5 + i, y, c)
        p.box(2, 7, 36, 9, OAK[5])
        p.box(2, 9, 36, 10, OAK[2])
        p.disc(6.5, 3, 2.6, 2.6, '#f6ecd0')
        for j in range(45):
            t = j / 42
            sway = round(math.sin(f / n * math.tau - t * 3.8) * 2.8 * t)                     # a row goes as one, or it tears
            for i in range(23):
                x0, end = 11 + i, 38 - abs(i - 11) * 0.9 + 6
                if j >= int(end):
                    continue
                fold = math.sin(i * 0.7 + f / n * math.tau - t * 3)
                k = 3 if fold > 0.5 else 2 if fold > -0.6 else 1
                u, v = (i - 11), (j - 18)
                paw = math.hypot(u / 5, (v - 3) / 4) < 1 or any(math.hypot((u - a) / 1.9, (v - b) / 2.3) < 1 for a, b in ((-6, -3), (-2.4, -6), (2.4, -6), (6, -3)))
                p.dot(x0 + sway, 10 + j, FELT[4 if k > 1 else 3] if paw else HEARTH[4 if j < 2 or j > end - 3 else k])
        got.append(C.ink_all(p.im))
    return got


HIDE = ['#a8623a', '#e8a860', '#f8cf8c', '#ffe8b8']


def lamp(seed=0):
    """The tribes' lamp: a branch that grew crooked, and a lantern of hide on it. Its light falls right under the lantern (16 px beside the foot, 30 over the ground)."""
    p = Pad(36, 62)
    x, y, a = 8.0, 59.0, -math.pi / 2
    for i in range(66):
        for w, c in enumerate((OAK[5], OAK[4], OAK[3], OAK[2])[:4 if i < 30 else 3]):
            p.dot(x + w, y, c)
            p.dot(x + w, y + 1, c)
        a += (0.012 * math.sin(i * 0.3 + seed) if i < 38 else 0.075)
        x, y = x + math.cos(a), y + math.sin(a)
    p.line(9, 30, 5, 25, OAK[3], 2)                                                         # a twig it kept
    p.dot(4, 23, TURF[4])
    p.dot(5, 22, TURF[5])
    im = C.ink(p.im)
    q = Pad(im.width, im.height)
    q.im.alpha_composite(im)
    X = im.width - 11
    Y = next(j for j in range(im.height) if im.getpixel((X + 4, j))[3]) + 5
    q.box(X + 4, Y - 1, X + 5, Y + 3, LINE)
    for j, n in enumerate((2, 3, 4, 4, 4, 4, 4, 3, 2)):                                      # the hide, sewn over a ring above and one below
        for i in range(-n, n + 1):
            q.dot(X + 4 + i, Y + 3 + j, LINE if abs(i) == n or j in (0, 8) else HIDE[3 if i == -1 and 2 < j < 7 else 2 if i < 1 else 1])
    return q.im


GLOWS = lambda a: np.any([(a[..., 0] == r) & (a[..., 1] == g) & (a[..., 2] == b) for r, g, b in map(rgb, HIDE[1:])], 0)


def circle(gold=False):
    """A ring that somebody drew in the dirt with a claw, as big as two hands."""
    a, Y, X, lay = canvas(25, 14)
    d = np.hypot((X - 12.5) / 10.6, (Y - 6.5) / 5)
    ring = (d < 1.08) & (d > 0.84)
    lay(np.roll(ring, 1, 0), '#f4dca8')
    lay(ring, '#f0b838' if gold else '#a8743e')
    if gold:
        lay(ring & (Y < 6), '#ffdf7c')
    return Image.fromarray(a)


SHEETS = {'bramble': (bramble, 420), 'kite': (kite, 130), 'kite-blue': (lambda: kite(8, ['#1e3a44', '#2c5660', '#3f7a80', '#5f9e9c', '#92c6ba']), 130), 'banner-paw': (banner, 130)}      # what moves (maps/life.py)


makers(globals(), totem='idol', drum='stones', standing_stone='menhir', border_post='fence', border_rail='fence', heaped_posts='log', yurt='house', cliff_door='house', straw_king='idol', trilithon='menhir', stone_shell='shell',
       giant='trunk', pyre='woodpile', peat='woodpile', berry_bush='bush', carrot_top=None, carrot_crate='crates', dry_wall='wall', skeps='hive', honey_pot='pot', feast='table', fish_rack='rack', felt='washing', vat='tub',
       cellar='den', lamp='lamp')
