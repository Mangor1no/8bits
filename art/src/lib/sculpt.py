"""Creatures modelled in 3D from simple shapes, drawn as pixel art from any direction.

A model is a list of shapes in the creature's own space: x to its right, y ahead (it faces +y), z up, the ground at
z = 0, in pixels. `ell` is an ellipsoid (a sphere when its three radii match), `limb` a chain of spheres from one point
to another whose radius goes from r0 to r1 (legs, necks, tails), `disc` a flat ellipse (wings, fins, leaves). Each
shape has a ramp (dark to light) and a part name.

render(model, facing) turns the model to face `facing` (degrees on screen, 0 = right, 90 = down toward the viewer),
looks at it from the game's three-quarter view (ELEV degrees above the ground), and for every pixel finds the nearest
surface. It is shaded by the light from the upper left in the ramp's flat bands, then outlined: the silhouette with
each part's darkest colour, and a line wherever one part passes in front of another. Shapes marked `glow` are drawn in
their own colour, unlit (eyes, flames). Every pixel is either fully there or not: pixel art, no blur.
"""
import math

import numpy as np
from PIL import Image

ELEV = 50                                            # the camera's angle above the ground
# How square the round shapes are: an `ell` is the superellipsoid |x|^p + |y|^p + |z|^p <= 1. p = 2 is a true
# ellipsoid (smooth, blobby); p ~ 3 is a rounded box, so bodies, heads and limbs get flatter faces, squarer
# silhouettes and harder shade steps, like the hand-drawn and LPC characters beside them.
SQUARE = 3.0
_se, _ce = math.sin(math.radians(ELEV)), math.cos(math.radians(ELEV))
LIGHT = np.array([-0.55, 0.35, 0.76])                # from the upper left, a little toward the viewer
LIGHT = LIGHT / np.linalg.norm(LIGHT)


def hexrgb(c):
    c = c.lstrip('#')
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def ramp(*cols):
    return [hexrgb(c) if isinstance(c, str) else tuple(c) for c in cols]


class Shape:
    __slots__ = ('c', 'm', 'ramp', 'part', 'glow', 'bias', 'pat', 'r', 'kind')

    def __init__(self, c, axes, ramp, part, glow=False, bias=0.0, pat=None, kind='ell'):
        self.c = np.array(c, float)
        self.m = np.array(axes, float)               # 3 x 3: the columns are the semi-axes
        self.ramp, self.part, self.glow, self.bias, self.pat, self.kind = ramp, part, glow, bias, pat, kind
        cols = np.linalg.norm(self.m, axis=0)
        self.r = float(max(cols) if kind == 'ell' else np.sqrt((cols ** 2).sum()))


def _rot(yaw=0.0, pitch=0.0, roll=0.0):
    """Turn about z (yaw, to the left), then tip the nose up (pitch) and roll; degrees."""
    a, b, g = (math.radians(v) for v in (yaw, pitch, roll))
    rz = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
    rx = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]])
    ry = np.array([[math.cos(g), 0, math.sin(g)], [0, 1, 0], [-math.sin(g), 0, math.cos(g)]])
    return rz @ rx @ ry


def ell(c, r, ramp, part='body', yaw=0, pitch=0, roll=0, glow=False, bias=0.0, pat=None):
    """An ellipsoid at c with radii r = (across, along, up), turned by yaw/pitch/roll."""
    if not isinstance(r, (tuple, list)):
        r = (r, r, r)
    return Shape(c, _rot(yaw, pitch, roll) @ np.diag(r), ramp, part, glow, bias, pat)


def box(c, r, ramp, part='block', yaw=0, pitch=0, roll=0, glow=False, bias=0.0, pat=None):
    """A box at c with half-sizes r = (across, along, up): stones, planks, anvils, books."""
    if not isinstance(r, (tuple, list)):
        r = (r, r, r)
    return Shape(c, _rot(yaw, pitch, roll) @ np.diag(r), ramp, part, glow, bias, pat, 'box')


def cyl(c, r, ramp, part='post', yaw=0, pitch=0, roll=0, glow=False, bias=0.0, pat=None):
    """A cylinder at c, radii r = (across, along, half-height), its axis up before it is turned: posts, wheels, pillars."""
    return Shape(c, _rot(yaw, pitch, roll) @ np.diag(r), ramp, part, glow, bias, pat, 'cyl')


def disc(c, r, ramp, part='wing', yaw=0, pitch=0, roll=0, thick=0.5, glow=False, bias=0.0, pat=None):
    """A flat ellipse (radii across, along), lying flat before it is turned."""
    return ell(c, (r[0], r[1], thick), ramp, part, yaw, pitch, roll, glow, bias, pat)


def limb(a, b, r0, r1, ramp, part='leg', step=0.6, glow=False, bias=0.0):
    """Spheres from a to b, radius r0 to r1."""
    a, b = np.array(a, float), np.array(b, float)
    n = max(1, int(np.linalg.norm(b - a) / step))
    return [Shape(a + (b - a) * k / n, np.eye(3) * (r0 + (r1 - r0) * k / n), ramp, part, glow, bias) for k in range(n + 1)]


def flat(model):
    res = []
    for s in model:
        if isinstance(s, (list, tuple)):
            res.extend(flat(s))
        elif s is not None:
            res.append(s)
    return res


def _slab(p, d, k):
    """Where the ray p + t d crosses |x_k| <= 1: (t low, t high)."""
    with np.errstate(divide='ignore', invalid='ignore'):
        if abs(d[k]) < 1e-12:
            inside = np.abs(p[..., k]) <= 1
            return np.where(inside, -np.inf, np.inf), np.where(inside, np.inf, -np.inf)
        a, b = (-1 - p[..., k]) / d[k], (1 - p[..., k]) / d[k]
        return np.minimum(a, b), np.maximum(a, b)


def _hit_flat(kind, p, d):
    """Box or cylinder in its unit space: (t of the side nearest the camera, hit, the unit-space normal there)."""
    if kind == 'box':
        lo, hi = zip(*(_slab(p, d, k) for k in range(3)))
        tn, tf = np.maximum.reduce(lo), np.minimum.reduce(hi)
        hit = tn <= tf
        t = np.where(hit, tf, 0)
        axis = np.argmin(np.stack(hi, -1), -1)       # the face it leaves through, toward the camera
        nu = np.zeros(p.shape)
        for k in range(3):
            nu[..., k] = np.where(axis == k, np.sign(d[k]) if d[k] else 1.0, 0)
        return t, hit, nu
    A = d[0] ** 2 + d[1] ** 2                         # cylinder: round in x, y; flat ends at z = -1, 1
    zl, zh = _slab(p, d, 2)
    if A < 1e-12:
        inside = (p[..., 0] ** 2 + p[..., 1] ** 2) <= 1
        sl, sh = np.where(inside, -np.inf, np.inf), np.where(inside, np.inf, -np.inf)
    else:
        B = 2 * (p[..., 0] * d[0] + p[..., 1] * d[1])
        C = p[..., 0] ** 2 + p[..., 1] ** 2 - 1
        disc_ = B * B - 4 * A * C
        ok = disc_ >= 0
        r = np.sqrt(np.where(ok, disc_, 0))
        sl, sh = np.where(ok, (-B - r) / (2 * A), np.inf), np.where(ok, (-B + r) / (2 * A), -np.inf)
    tn, tf = np.maximum(sl, zl), np.minimum(sh, zh)
    hit = tn <= tf
    t = np.where(hit, tf, 0)
    side = sh <= zh
    q = p + t[..., None] * d
    nu = np.zeros(p.shape)
    nu[..., 0] = np.where(side, q[..., 0], 0)
    nu[..., 1] = np.where(side, q[..., 1], 0)
    nu[..., 2] = np.where(side, 0, np.sign(d[2]) if d[2] else 1.0)
    return t, hit, nu


def _hit_super(p, d, P, steps=24, refine=10):
    """The ray p + t d against |x|^P + |y|^P + |z|^P <= 1 in unit space: march from the near side of its
    bounding box (larger t is nearer) to the first point inside, then bisect. (t, hit)."""
    lo, hi = zip(*(_slab(p, d, k) for k in range(3)))
    tn, tf = np.maximum.reduce(lo), np.minimum.reduce(hi)
    box = tn <= tf
    tn = np.where(box, tn, 0.0)
    tf = np.where(box, tf, 0.0)
    f = lambda t: (np.abs(p + t[..., None] * d) ** P).sum(-1) - 1
    t_out = tf.copy()
    t_in = np.full(tf.shape, np.nan)
    for k in range(1, steps + 1):
        t = tf - (tf - tn) * k / steps
        inside = (f(t) <= 0) & np.isnan(t_in) & box
        t_in = np.where(inside, t, t_in)
        t_out = np.where(np.isnan(t_in), t, t_out)
    hit = ~np.isnan(t_in)
    a = np.where(hit, t_out, 0.0)                    # outside
    b = np.where(hit, t_in, 0.0)                     # inside
    for _ in range(refine):
        m = (a + b) / 2
        ins = f(m) <= 0
        b = np.where(ins, m, b)
        a = np.where(ins, a, m)
    return b, hit


def _hueshift(rp):
    """A ramp with its darks pulled toward cool violet and its lights toward warm gold, a little more saturated in the
    middle, plus one extra highlight colour past its lightest: the hand-painted look (no grey ramps)."""
    import colorsys
    n = len(rp)
    res = []
    for i, c in enumerate(rp):
        f = i / max(1, n - 1)
        h, sat, v = colorsys.rgb_to_hsv(*(x / 255 for x in c))
        target, amt = (0.72, (0.5 - f) * 0.16) if f < 0.5 else (0.13, (f - 0.5) * 0.14)
        dh = ((target - h + 0.5) % 1.0) - 0.5
        h = (h + dh * amt * (1.0 if sat > 0.08 else 0.3)) % 1.0
        sat = min(1.0, sat * (1.12 if 0.2 < f < 0.8 else 1.0) + (0.04 if f < 0.4 else 0))
        res.append(tuple(int(round(x * 255)) for x in colorsys.hsv_to_rgb(h, sat, min(1.0, v * (1 + 0.06 * f)))))
    h, sat, v = colorsys.rgb_to_hsv(*(x / 255 for x in res[-1]))
    dh = ((0.13 - h + 0.5) % 1.0) - 0.5
    hi = colorsys.hsv_to_rgb((h + dh * 0.12) % 1.0, sat * 0.72, min(1.0, v * 1.22 + 0.08))
    res.append(tuple(int(round(x * 255)) for x in hi))
    return res


def _hash3(c, k):
    h = (c[..., 0] * 374761393 + c[..., 1] * 668265263 + c[..., 2] * 2147483647 + k * 1274126177) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((h ^ (h >> 16)) & 0xFFFF) / 65536.0


def _voronoi(loc, size, seed):
    """3D cells on a surface: for each point its cell id, the distance to the nearest seed and the gap to the second
    (a small gap is a crease between two cells) and where it sits from its seed."""
    S = np.asarray(size, float)
    base = np.floor(loc / S).astype(np.int64)
    d1 = np.full(loc.shape[:-1], 1e9)
    d2 = np.full(loc.shape[:-1], 1e9)
    cid = np.zeros(loc.shape[:-1], np.int64)
    rel = np.zeros(loc.shape)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                c = base + np.array([dx, dy, dz])
                j = np.stack([_hash3(c, seed + i) for i in range(3)], -1)
                pt = (c + 0.15 + 0.7 * j) * S
                dv = (loc - pt) / S * S.mean()
                d = np.sqrt((dv ** 2).sum(-1))
                closer = d < d1
                d2 = np.where(closer, d1, np.minimum(d2, d))
                d1 = np.where(closer, d, d1)
                k = (c[..., 0] * 73856093) ^ (c[..., 1] * 19349663) ^ (c[..., 2] * 83492791)
                cid = np.where(closer, k, cid)
                rel = np.where(closer[..., None], dv, rel)
    return cid, d1, d2 - d1, rel


def _drawn(F, shapes, owner, own, solid, loc, lit, band, n, glow):
    """Shade every piece the way a pixel artist draws one (the Forge Warden's _rock): each piece (a part, as one
    connected patch on screen) gets a flat gradient across itself from the upper-left light, a bevel that rolls
    its rim toward or away from the light, a lit top edge and a little mottling tied to its surface, in hard bands.
    Not the 3D curvature: that is what made the bosses read as renders."""
    from scipy import ndimage as ndi
    merge = F.get('merge', {})
    names = {}
    pidk = np.array([names.setdefault(merge.get(s.part, s.part), len(names)) for s in shapes] or [0])
    key = np.where(solid & ~glow[own], pidk[own], -1)
    out = band.copy()
    top = np.maximum(1, n - 1)
    for pk in np.unique(key):
        if pk < 0:
            continue
        lab, nl = ndi.label(key == pk)
        for i, sl in enumerate(ndi.find_objects(lab)):
            if sl is None:
                continue
            m = lab[sl] == i + 1
            ys, xs = np.nonzero(m)
            if len(ys) < 5:
                continue
            Y, X = ys + sl[0].start, xs + sl[1].start
            cy, cx = ys.mean(), xs.mean()
            ry, rx = max(1.5, (ys.max() - ys.min() + 1) / 2), max(1.5, (xs.max() - xs.min() + 1) / 2)
            u, v = (xs - cx) / rx, (ys - cy) / ry
            e = ndi.distance_transform_cdt(np.pad(m, 1), metric='taxicab')[1:-1, 1:-1][ys, xs]
            L = loc[Y, X]
            mott = _hash3(np.floor(L / np.array([3.0, 3.0, 2.0])).astype(np.int64), 71 + int(pk))
            val = -0.45 * u - 0.8 * v + 0.3 * (mott - 0.5) + 0.45 * float(lit[Y, X].mean())
            bev = np.clip((3 - e) / 2.0, 0, 1)                   # the rim, 1-2 px in
            val = val + (-0.5 * u - 0.8 * v) * 0.9 * bev
            k = np.where(val > 0.75, 0, np.where(val > 0.2, 1, np.where(val > -0.45, 2, np.where(val > -1.05, 3, 4))))
            above = np.zeros(len(ys), bool)
            ok = ys > 0
            above[ok] = ~m[ys[ok] - 1, xs[ok]]
            above |= ys == 0
            k = np.where(above & (v < 0.3), np.maximum(0, k - 1), k)    # the top edge catches the light
            t = top[Y, X]
            out[Y, X] = np.clip(t - k * np.maximum(1, (t - 1) // 4 + (t > 5)), 1, t)
    return out


def _materials(F, shapes, own, solid, loc, norm, lit, band, n, glow):
    """Hand-drawn surfaces fixed to the model (F['mats']: ramp id or part name -> material):
      rock    carved facets, each a tone of its own, with chiselled creases and a lit chip on their upper edges
      scale   small overlapping plates, dark along their lower edges, a highlight on their upper edges
      fur     clumped strands (light and dark streaks) and a ragged edge
      bark    deep vertical grooves
      smoke   curling lighter and darker swirls and a ragged edge
      cloth   soft folds
      leaf    leaf clusters with a ragged edge
    Returns the new bands and the pixels to knock out of the silhouette (ragged edges)."""
    mats = F.get('mats', {})
    kind = np.array([mats.get(id(s.ramp), mats.get(s.part, '')) if not s.glow else '' for s in shapes] or [''], object)
    M = kind[own]
    cut = np.zeros(band.shape, bool)
    edge = solid & ~(np.roll(solid, 1, 0) & np.roll(solid, -1, 0) & np.roll(solid, 1, 1) & np.roll(solid, -1, 1))
    top = np.maximum(1, n - 1)
    for mat in set(kind) - {''}:
        m = solid & (M == mat)
        if not m.any():
            continue
        ys, xs = np.nonzero(m)
        L = loc[ys, xs]
        o = own[ys, xs]
        b = band[ys, xs].copy()
        if mat == 'leaf':                            # leaf clusters: round clumps, dark under, a lit leaf on top
            cid, d1, gap, rel = _voronoi(L, (3.6, 3.6, 2.8), 61)
            tone = _hash3(np.stack([cid, o, cid >> 3], -1), 9)
            b += np.where(tone < 0.25, -1, np.where(tone > 0.85, 1, 0))
            b = np.where((gap < 0.8) & (rel[:, 2] < -0.1), np.maximum(1, b - 2), b)
            b = np.where((gap < 1.0) & (rel[:, 2] > 0.7) & (lit[ys, xs] > 0.0), np.minimum(top[ys, xs], b + 1), b)
            ee = edge[ys, xs] & (norm[ys, xs, 2] > -0.3) & (_hash3(np.floor(L / 2.4).astype(np.int64), 67) < 0.4)
            cut[ys[ee], xs[ee]] = True
        elif mat in ('rock', 'scale'):
            big = mat == 'rock'
            cid, d1, gap, rel = _voronoi(L, (5.5, 5.5, 4.5) if big else (4.2, 4.2, 3.2), 17 if big else 29)
            tone = _hash3(np.stack([cid, o, cid >> 7], -1), 5)
            if big:
                b += np.where(tone < 0.28, -1, np.where(tone > 0.8, 1, 0))
                crease = gap < 0.85
                b = np.where(crease, np.maximum(1, b - 2), b)
                chip = (gap >= 0.85) & (gap < 1.7) & (rel[:, 2] > 0.6) & (lit[ys, xs] > 0.05)
                b = np.where(chip, np.minimum(top[ys, xs], b + 1), b)
            else:
                low = (gap < 0.75) & (rel[:, 2] < -0.3)
                b = np.where(low, np.maximum(1, b - 1), b)
                hi = (gap < 0.75) & (rel[:, 2] > 0.6) & (lit[ys, xs] > 0.2)
                b = np.where(hi, np.minimum(top[ys, xs], b + 1), b)
        elif mat in ('fur', 'smoke'):
            if mat == 'fur':                         # tufts: long cells, dark along their lower tips, lit on top
                cid, d1, gap, rel = _voronoi(L, (2.8, 2.8, 4.6), 41)
                tone = _hash3(np.stack([cid, o, cid >> 5], -1), 7)
                b += np.where(tone < 0.2, -1, 0)
                tip = (gap < 0.8) & (rel[:, 2] < -0.2)
                b = np.where(tip, np.maximum(1, b - 2), b)
                hi = (gap < 0.9) & (rel[:, 2] > 0.8) & (lit[ys, xs] > 0.15)
                b = np.where(hi, np.minimum(top[ys, xs], b + 1), b)
            else:
                w = np.sin(L[:, 2] * 0.42 + L[:, 0] * 0.3 + np.sin(L[:, 1] * 0.35 + L[:, 2] * 0.2) * 2.2)
                b += np.where(w > 0.7, 1, np.where(w < -0.62, -1, 0))
            # a ragged silhouette: notches cut into the edge where it faces up or out
            ee = edge[ys, xs] & (norm[ys, xs, 2] > -0.3)
            c2 = np.floor(L / (2.2 if mat == 'fur' else 3.0)).astype(np.int64)
            notch = ee & (_hash3(c2, 53) < 0.42)
            cut[ys[notch], xs[notch]] = True
        elif mat == 'bark':
            g = np.abs(((L[:, 0] + L[:, 1]) / 2.6 + np.sin(L[:, 2] * 0.3) * 0.6) % 1.0 - 0.5)
            b = np.where(g < 0.12, np.maximum(1, b - 2), np.where(g > 0.42, b + 1, b))
        elif mat == 'cloth':
            f = np.sin((L[:, 0] + L[:, 1]) * 0.55 + L[:, 2] * 0.12)
            b += np.where(f > 0.7, 1, np.where(f < -0.75, -1, 0))
        band[ys, xs] = np.clip(b, 1, top[ys, xs])
    return band, cut


NO_TEX = {'eye', 'shine', 'mouth', 'nose', 'tusk', 'claw', 'gem'}


def render(model, facing, size, origin, scale=1.0, outline=True, inner=True, light=None, finish=None):
    """The model facing `facing` degrees, on a size (w, h) image with the model's ground origin at `origin`.

    finish (the shadows and bosses: True or a dict) adds the hand-finished touches: hue-shifted ramps, a texture fixed to
    each surface (so it moves with it, never swims), a bright rim where the light catches an edge and reflected light
    on the shadow side, a lighter outline on the lit side (selective outline) and the eyes' glow spilling onto the
    face. finish={'tex': 0.12, 'grain': 1.2, 'tex_parts': {part: amount}} tunes the texture."""
    W, H = size
    ox, oy = origin
    shapes = flat(model)
    f = math.radians(facing)
    F = np.array([math.cos(f), math.sin(f)])         # ahead, on the ground (screen x right, y toward the viewer)
    R = np.array([-F[1], F[0]])                      # its right
    to_world = np.array([[R[0], F[0], 0], [R[1], F[1], 0], [0, 0, 1]]) * scale
    D = np.array([0, _ce, _se])                      # toward the camera
    SY = np.array([0, _se, -_ce])                    # screen down
    depth = np.full((H, W), -1e9)
    norm = np.zeros((H, W, 3))
    owner = np.full((H, W), -1, int)
    loc = np.zeros((H, W, 3))                        # where on its shape each pixel is (the texture sticks to it)
    Lt = LIGHT if light is None else light
    for k, s in enumerate(shapes):
        c = to_world @ s.c
        M = to_world @ s.m                           # world semi-axes
        cx, cy = ox + c[0], oy + c @ SY
        r = s.r * scale
        x0, x1 = max(0, int(cx - r - 1)), min(W, int(cx + r + 2))
        y0, y1 = max(0, int(cy - r - 1)), min(H, int(cy + r + 2))
        if x0 >= x1 or y0 >= y1:
            continue
        Mi = np.linalg.inv(M)
        ys, xs = np.mgrid[y0:y1, x0:x1]
        # the ray through each pixel's centre: P = (px - ox, ...) + t D, in the ellipsoid's unit space
        px = xs + 0.5 - ox
        py = ys + 0.5 - oy
        P0 = np.stack([px, py * _se, -py * _ce], -1) - c
        p = P0 @ Mi.T
        d = Mi @ D
        small = s.part == 'eye' or s.glow or s.r < 2.5   # eyes, flames and specks stay round, and sit
        P = 2.0 if small else SQUARE                     # a touch forward so a squarer head can't swallow them
        lift = 2.0 if small and SQUARE != 2.0 else 0.0
        if s.kind == 'ell' and P == 2.0:
            A = d @ d
            B = 2 * (p @ d)
            C = (p * p).sum(-1) - 1
            disc_ = B * B - 4 * A * C
            hit = disc_ >= 0
            if not hit.any():
                continue
            t = (-B + np.sqrt(np.where(hit, disc_, 0))) / (2 * A)       # the near side (larger t is nearer)
        elif s.kind == 'ell':
            t, hit = _hit_super(p, d, P)
            if not hit.any():
                continue
        else:
            t, hit, nu = _hit_flat(s.kind, p, d)
            if not hit.any():
                continue
        better = hit & (t + s.bias + lift > depth[y0:y1, x0:x1])
        if not better.any():
            continue
        q = p + t[..., None] * d                     # the unit-shape point
        hp = q * (np.linalg.norm(s.m, axis=0) * scale)
        if s.kind != 'ell':
            q = nu
        elif P != 2.0:                               # the superellipsoid's gradient
            q = np.sign(q) * np.abs(q) ** (P - 1)
        n = q @ Mi                                   # the gradient: the surface normal in world space
        n = n / np.linalg.norm(n, axis=-1, keepdims=True)
        sub = (slice(y0, y1), slice(x0, x1))
        depth[sub] = np.where(better, t + s.bias + lift, depth[sub])
        norm[sub] = np.where(better[..., None], n, norm[sub])
        owner[sub] = np.where(better, k, owner[sub])
        loc[sub] = np.where(better[..., None], hp, loc[sub])
    # shade (per pixel, by its shape's ramp; vectorised over shapes' ramp tables)
    img = np.zeros((H, W, 4), np.uint8)
    solid = owner >= 0
    K = len(shapes)
    L = max(len(s.ramp) if isinstance(s.ramp, list) else 1 for s in shapes) if K else 1
    table = np.zeros((max(K, 1), L, 3), np.uint8)
    nlen = np.ones(max(K, 1), int)
    glow = np.zeros(max(K, 1), bool)
    if finish:
        table = np.zeros((max(K, 1), L + 1, 3), np.uint8)
    hil = np.zeros(max(K, 1), bool)                  # has an extra highlight colour at index n
    for k, s in enumerate(shapes):
        rp = s.ramp if isinstance(s.ramp, list) else [s.ramp]
        if finish and not s.glow and len(rp) >= 3:
            rp = _hueshift(rp)
            table[k, :len(rp)] = rp
            table[k, len(rp):] = rp[-1]
            nlen[k] = len(rp) - 1
            hil[k] = True
        else:
            table[k, :len(rp)] = rp
            table[k, len(rp):] = rp[-1]
            nlen[k] = len(rp)
        glow[k] = s.glow
    own = np.where(solid, owner, 0)
    lit = np.clip(norm @ (LIGHT if light is None else light), -1, 1)
    n = nlen[own]
    v = 0.48 + 0.62 * lit - np.where(norm[..., 2] < -0.35, 0.18, 0)
    F = finish if isinstance(finish, dict) else {}
    if finish:                                       # the texture: noise fixed to the surface breaks up the band edges
        mats = F.get('mats', {})
        amp = np.array([0.0 if (s.glow or s.part in NO_TEX or id(s.ramp) in mats or s.part in mats) else F.get('tex_parts', {}).get(s.part, F.get('tex', 0.12))
                        for s in shapes] or [0.0])
        g = F.get('grain', 1.2)
        cell = np.floor(loc / np.array([g, g, g * 0.6])).astype(np.int64)
        if not F.get('drawn'):
            v = v + amp[own] * (_hash3(cell, own) - 0.5) * 2
    band = (v * (n - 1) + 0.5).astype(int)
    pats = [k for k, s in enumerate(shapes) if s.pat]
    if pats:
        for y, x in zip(*np.nonzero(np.isin(owner, pats))):
            band[y, x] += shapes[owner[y, x]].pat(x, y)
    band = np.clip(band, 1, np.maximum(1, n - 1))   # the darkest is kept for the outline
    if finish and F.get('drawn'):
        band = _drawn(F, shapes, owner, own, solid, loc, lit, band, n, glow)
    if finish:                                       # clean clusters: a lone pixel of a band in its shape takes its neighbours'
        for _ in range(2):
            nb = []
            for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                same = np.roll(owner, (dy, dx), (0, 1)) == owner
                nb.append(np.where(same, np.roll(band, (dy, dx), (0, 1)), -99))
            nb = np.stack(nb)
            alone = solid & ~glow[own] & (nb != band[None]).all(0) & ((nb != -99).sum(0) >= 3)
            fill = np.where(nb == -99, 0, nb).max(0)
            vals = np.sort(np.where(nb == -99, 99, nb), 0)
            fill = np.where(vals[1] == vals[2], vals[1], np.where(vals[0] == vals[1], vals[0], fill))
            band = np.where(alone & (fill != 99), fill, band)
    if finish and F.get('mats'):
        band, cut = _materials(F, shapes, own, solid, loc, norm, lit, band, n, glow)
        solid = solid & ~cut
    band = np.where(glow[own], n - 1, band)
    if finish:
        edge0 = solid & ~(np.roll(solid, 1, 0) & np.roll(solid, -1, 0) & np.roll(solid, 1, 1) & np.roll(solid, -1, 1))
        body = solid & ~edge0
        near = body & (np.roll(edge0, 1, 0) | np.roll(edge0, -1, 0) | np.roll(edge0, 1, 1) | np.roll(edge0, -1, 1))
        ok = ~glow[own]
        # reflected light: a band lighter just inside the edge on the shadow side, so the form turns away
        refl = near & ok & (lit < -0.05) & (norm[..., 2] > -0.6)
        band = np.where(refl, np.minimum(band + 1, np.maximum(1, n - 2)), band)
        # the rim the light catches: the extra highlight colour on the lit upper edge
        rim = near & ok & hil[own] & (lit > 0.62) & (norm[..., 2] > 0.05)
        band = np.where(rim, n, band)
        top = body & ok & hil[own] & (lit > 0.9)     # and a glint on the most lit spot of each round form
        band = np.where(top, n, band)
    img[..., :3] = table[own, band]
    img[..., 3] = np.where(solid, 255, 0)
    if inner:                                        # a line where one part passes in front of another
        parts = {}
        merge = (finish if isinstance(finish, dict) else {}).get('merge', {})     # parts drawn as one (no line between)
        pid = np.array([parts.setdefault(merge.get(s.part, s.part), len(parts)) for s in shapes] or [0])[own]
        line = np.zeros((H, W), bool)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            o2 = np.roll(owner, (-dy, -dx), (0, 1))
            p2 = np.roll(pid, (-dy, -dx), (0, 1))
            d2 = np.roll(depth, (-dy, -dx), (0, 1))
            valid = np.ones((H, W), bool)
            if dy == 1: valid[-1, :] = False
            if dy == -1: valid[0, :] = False
            if dx == 1: valid[:, -1] = False
            if dx == -1: valid[:, 0] = False
            gapz = 0.25 if finish else 1.5           # finished: every piece outlined where it overlaps another
            line |= valid & (o2 >= 0) & (p2 != pid) & (d2 > depth + gapz)
        line &= solid & ~glow[own]
        ib = np.where(n > 4, np.maximum(0, band - 2), 0)
        if finish:
            ib = np.where(n > 4, np.maximum(0, np.minimum(band - 2, 1)), 0)
            # a contact shadow: the pixels just past the line, on the piece behind, a band darker
            near = np.zeros((H, W), bool)
            for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                near |= np.roll(line, (dy, dx), (0, 1)) & (np.roll(pid, (dy, dx), (0, 1)) == pid)
            near &= solid & ~line & ~glow[own]
            if isinstance(finish, dict) and finish.get('drawn'):
                near = np.zeros((H, W), bool)
                for dy, dx in ((2, 1), (1, 2), (2, 2), (1, 1)):
                    near |= (np.roll(depth, (dy, dx), (0, 1)) > depth + 0.25) & (np.roll(pid, (dy, dx), (0, 1)) != pid) \
                        & np.roll(solid, (dy, dx), (0, 1))
                near &= solid & ~line & ~glow[own]
            img[..., :3] = np.where(near[..., None], table[own, np.maximum(1, band - 1)], img[..., :3])
        img[..., :3] = np.where(line[..., None], table[own, ib], img[..., :3])
    if outline:                                      # the silhouette, in each part's darkest colour
        edge = solid & ~(np.roll(solid, 1, 0) & np.roll(solid, -1, 0) & np.roll(solid, 1, 1) & np.roll(solid, -1, 1))
        edge[0, :] |= solid[0, :]; edge[-1, :] |= solid[-1, :]; edge[:, 0] |= solid[:, 0]; edge[:, -1] |= solid[:, -1]
        edge &= ~glow[own]
        oc = table[own, 0]
        if finish:                                   # selective outline: lighter where the light falls on the edge
            oc = np.where(((lit > 0.35) & (norm[..., 2] > 0))[..., None], table[own, 1], oc)
        img[..., :3] = np.where(edge[..., None], oc, img[..., :3])
    if finish and F.get('spill', True):              # the eyes' glow spills onto the pixels round them
        eyes = solid & glow[own]
        ring = np.zeros((H, W), bool)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                ring |= np.roll(np.roll(eyes, dy, 0), dx, 1)
        ring &= solid & ~glow[own]
        if ring.any():
            ys, xs = np.nonzero(ring)
            src = np.zeros((H, W, 3))
            cnt = np.zeros((H, W))
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    e = np.roll(np.roll(eyes, dy, 0), dx, 1)
                    c = np.roll(np.roll(img[..., :3].astype(float), dy, 0), dx, 1)
                    src += np.where(e[..., None], c, 0)
                    cnt += e
            col = src[ys, xs] / np.maximum(1, cnt[ys, xs])[:, None]
            img[ys, xs, :3] = (img[ys, xs, :3] * 0.62 + col * 0.38).astype(np.uint8)
    img[~solid] = 0
    res = Image.fromarray(img, 'RGBA')
    eye = np.array([s.part == 'eye' for s in shapes] or [False])
    res.info['eyes'] = [(int(x), int(y)) for y, x in zip(*np.nonzero(solid & eye[own]))]
    return res


def outline_out(im, col):
    """A 1 px outline outside the figure (for small shapes whose inner outline would eat them)."""
    a = np.array(im)
    solid = a[..., 3] > 0
    grow = solid | np.roll(solid, 1, 0) | np.roll(solid, -1, 0) | np.roll(solid, 1, 1) | np.roll(solid, -1, 1)
    out = a.copy()
    out[grow & ~solid] = (*col, 255)
    return Image.fromarray(out, 'RGBA')


def turn(model, yaw=0.0, pitch=0.0, roll=0.0, about=(0, 0, 0), move=(0, 0, 0)):
    """The whole model turned about a point and moved (a fall, a rear, a lean)."""
    R = _rot(yaw, pitch, roll)
    a, mv = np.array(about, float), np.array(move, float)
    res = []
    for s in flat(model):
        n = Shape(R @ (s.c - a) + a + mv, R @ s.m, s.ramp, s.part, s.glow, s.bias, s.pat)
        res.append(n)
    return res
