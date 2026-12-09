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
_se, _ce = math.sin(math.radians(ELEV)), math.cos(math.radians(ELEV))
LIGHT = np.array([-0.55, 0.35, 0.76])                # from the upper left, a little toward the viewer
LIGHT = LIGHT / np.linalg.norm(LIGHT)


def hexrgb(c):
    c = c.lstrip('#')
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def ramp(*cols):
    return [hexrgb(c) if isinstance(c, str) else tuple(c) for c in cols]


class Shape:
    __slots__ = ('c', 'm', 'ramp', 'part', 'glow', 'bias', 'pat', 'r')

    def __init__(self, c, axes, ramp, part, glow=False, bias=0.0, pat=None):
        self.c = np.array(c, float)
        self.m = np.array(axes, float)               # 3 x 3: the columns are the semi-axes
        self.ramp, self.part, self.glow, self.bias, self.pat = ramp, part, glow, bias, pat
        self.r = float(max(np.linalg.norm(self.m, axis=0)))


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


def render(model, facing, size, origin, scale=1.0, outline=True, inner=True, light=None):
    """The model facing `facing` degrees, on a size (w, h) image with the model's ground origin at `origin`."""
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
        A = d @ d
        B = 2 * (p @ d)
        C = (p * p).sum(-1) - 1
        disc_ = B * B - 4 * A * C
        hit = disc_ >= 0
        if not hit.any():
            continue
        t = (-B + np.sqrt(np.where(hit, disc_, 0))) / (2 * A)       # the near side (larger t is nearer)
        better = hit & (t + s.bias > depth[y0:y1, x0:x1])
        if not better.any():
            continue
        q = p + t[..., None] * d                     # the unit-sphere point
        n = q @ Mi                                   # the gradient: the surface normal in world space
        n = n / np.linalg.norm(n, axis=-1, keepdims=True)
        sub = (slice(y0, y1), slice(x0, x1))
        depth[sub] = np.where(better, t + s.bias, depth[sub])
        norm[sub] = np.where(better[..., None], n, norm[sub])
        owner[sub] = np.where(better, k, owner[sub])
    # shade
    img = np.zeros((H, W, 4), np.uint8)
    lit = np.clip(norm @ Lt, -1, 1)
    band = np.zeros((H, W), int)
    for y, x in zip(*np.nonzero(owner >= 0)):
        s = shapes[owner[y, x]]
        if s.glow:
            col = s.ramp[-1] if isinstance(s.ramp, list) else s.ramp
        else:
            n = len(s.ramp)
            nz = norm[y, x, 2]
            v = 0.48 + 0.62 * lit[y, x] - (0.18 if nz < -0.35 else 0)     # 0..1, the underside darker
            i = int(v * (n - 1) + 0.5)
            if s.pat:
                i += s.pat(x, y)
            i = max(1, min(n - 1, i))                # the darkest is kept for the outline
            band[y, x] = i
            col = s.ramp[i]
        img[y, x] = (*col, 255)
    if inner:                                        # a line where one part passes in front of another
        for y, x in zip(*np.nonzero(owner >= 0)):
            s = shapes[owner[y, x]]
            if s.glow:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                X, Y = x + dx, y + dy
                if 0 <= X < W and 0 <= Y < H and owner[Y, X] >= 0:
                    o = shapes[owner[Y, X]]
                    if o.part != s.part and depth[Y, X] > depth[y, x] + 1.5:
                        img[y, x] = (*s.ramp[max(0, band[y, x] - 2) if len(s.ramp) > 4 else 0], 255)
                        break
    if outline:                                      # the silhouette, in each part's darkest colour
        solid = owner >= 0
        edge = solid & ~(np.roll(solid, 1, 0) & np.roll(solid, -1, 0) & np.roll(solid, 1, 1) & np.roll(solid, -1, 1))
        edge[0, :] |= solid[0, :]; edge[-1, :] |= solid[-1, :]; edge[:, 0] |= solid[:, 0]; edge[:, -1] |= solid[:, -1]
        for y, x in zip(*np.nonzero(edge)):
            s = shapes[owner[y, x]]
            if not s.glow:
                img[y, x] = (*s.ramp[0], 255)
    res = Image.fromarray(img, 'RGBA')
    res.info['eyes'] = [(int(x), int(y)) for y, x in zip(*np.nonzero(owner >= 0)) if shapes[owner[y, x]].part == 'eye']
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
