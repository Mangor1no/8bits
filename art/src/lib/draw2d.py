"""Big creatures drawn in 2D, the Forge Warden's way (cast/cleansed.py: _rock, _put, _grooves), for the bosses.

A drawing is a pile of pieces painted back to front: each piece is a flat 2D shape (a chipped superellipse,
a tapered limb) filled from a hand-picked five-tone ramp. Every piece is shaded like a drawn one, not a
render: a gradient across it from the upper-left light, a bevel that rolls its rim toward or away from the
light, a lit top edge, mottling tied to the piece (so it doesn't swim as it moves), in hard bands; then its
own texture (rock facets with chiselled creases, fur strands and tufts on its silhouette, scales, bark grooves,
cloth folds, smoke). Putting a piece down casts a drop shadow onto what it overlaps and rings it with an
outline: a deep coloured line against the air, a softer one where it lies over another piece.

    pic = Pic(W, H)
    pic.put(ell(60, 40, 14, 10, seed=3, tex='rock'), STONE)
    pic.put(cap((50, 50), (44, 70), 5, 4, seed=4, tex='fur', flow=(0, 1)), FUR)
    pic.emit({(60, 38): (255, 200, 90)})                       # glowing pixels (eyes, lava)
    image = pic.image(mirror=False)
"""
import math

from PIL import Image

TAU = math.pi * 2
BANDS = (0.75, 0.2, -0.45, -1.05)


def _h(x, y, s=0):
    """A stable pseudo-random number in [0, 1) (cast/beasts._hash)."""
    h = (int(x) * 374761393 + int(y) * 668265263 + int(s) * 2147483647) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return (h ^ (h >> 16)) / 2 ** 32


def rgb(c):
    if isinstance(c, str):
        return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
    return tuple(c)


def mix(a, b, f):
    return tuple(int(round(a[i] * (1 - f) + b[i] * f)) for i in range(3))


class Pal:
    """Five tones, light to dark, and the two line colours: `out` against the air (darker than anything in the
    ramp, but still the ramp's hue: coloured outlines), `inner` where the piece lies over another one."""

    def __init__(self, *tones, out=None, inner=None):
        self.t = [rgb(c) for c in tones]
        assert len(self.t) == 5, tones
        d = self.t[-1]
        self.out = rgb(out) if out else tuple(int(v * 0.45) for v in d)
        self.inner = rgb(inner) if inner else mix(d, self.out, 0.55)

    def col(self, k):
        if k == 'o':
            return self.out
        if k == 'i':
            return self.inner
        return self.t[max(0, min(4, k))]

    def lighter(self, f=0.25):
        return Pal(*[mix(c, (255, 255, 255), f) for c in self.t])

    def darker(self, f=0.25):
        return Pal(*[mix(c, (0, 0, 0), f) for c in self.t])


def band(val):
    for i, b in enumerate(BANDS):
        if val > b:
            return i
    return 4


# ---------------------------------------------------------------------------
# Pieces: {(x, y): band} maps
# ---------------------------------------------------------------------------
def _texture(cells, info, tex, seed, flow, extra):
    """Apply a piece's texture. info[(x, y)] = (lx, ly, nx, ny, d): local coordinates (tied to the piece), the
    screen normal, the rim distance (0 at the middle, 1 at the edge)."""
    fx, fy = flow
    fl = math.hypot(fx, fy) or 1
    fx, fy = fx / fl, fy / fl
    if tex == 'rock':
        xs = [i[0] for i in info.values()]
        ys = [i[1] for i in info.values()]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        n = extra.get('facets') or max(2, min(6, int((x1 - x0) * (y1 - y0)) // 90))
        pts = [(x0 + _h(k, 1, seed) * (x1 - x0), y0 + _h(k, 2, seed) * (y1 - y0), (_h(k, 3, seed) - 0.5) * 0.9) for k in range(n)]
        fac = {}
        for q, (lx, ly, nx, ny, d) in info.items():
            i = min(range(n), key=lambda j: (lx - pts[j][0]) ** 2 + ((ly - pts[j][1]) * 1.3) ** 2)
            fac[q] = i
            cells[q] = band(_val(nx, ny, d, lx, ly, seed) + pts[i][2])
        lit, dark = set(), set()
        for (x, y), k in fac.items():                       # creases: a lit lip above/left, a dark cut
            for q in ((x + 1, y), (x, y + 1)):
                if q in fac and fac[q] != k:
                    lit.add((x, y))
                    dark.add(q)
        for q in lit - dark:
            cells[q] = max(0, cells[q] - 1)
        for q in dark:
            cells[q] = min(4, cells[q] + 2)
        for q, (lx, ly, nx, ny, d) in info.items():         # pitting
            if cells[q] == 2 and _h(lx // 5, ly // 4, seed + 9) > 0.8 and (int(lx) + int(ly)) % 2 == 0:
                cells[q] = 3
    elif tex == 'fur':
        for q, (lx, ly, nx, ny, d) in info.items():
            s = lx * -fy + ly * fx                          # across the lie of the fur
            a = lx * fx + ly * fy                           # along it
            si = int(math.floor(s / 2.0))
            ph = _h(si, 0, seed) * 6
            if (a + ph) % 6 < 3 and _h(si, int((a + ph) // 6), seed + 1) > 0.35 and cells[q] < 4:
                if int(math.floor(s)) % 2 == 0:
                    cells[q] = min(4, cells[q] + 1)        # a strand's shadowed side
                elif cells[q] > 0 and _h(si, 7, seed) > 0.5:
                    cells[q] -= 1                           # and its lit side
        tufts = extra.get('tufts', 1.0)
        if tufts:
            add = {}
            for (x, y), (lx, ly, nx, ny, d) in info.items():
                if (x, y - 1) in cells and (x + 1, y) in cells and (x - 1, y) in cells:
                    continue
                if ny > 0.35 and not extra.get('tuft_all'):
                    continue
                if _h(int(lx // 3), int(ly // 3), seed + 4) > 0.42 * tufts:
                    continue
                if (int(lx) + int(ly)) % 3:
                    continue
                L = 2 + int(_h(x, y, seed + 5) * 2.5 * tufts)
                dx, dy = nx * 0.7 + fx * 0.7, ny * 0.7 + fy * 0.7
                dl = math.hypot(dx, dy) or 1
                for j in range(1, L + 1):
                    qq = (int(round(x + dx / dl * j)), int(round(y + dy / dl * j)))
                    if qq not in cells:
                        add[qq] = min(4, cells[(x, y)] + (1 if j == L else 0))
            cells.update(add)
    elif tex == 'scale':
        sw, sh = extra.get('scale', (4, 3))
        for q, (lx, ly, nx, ny, d) in info.items():
            row = int(math.floor(ly / sh))
            cx = (lx + (sw / 2 if row % 2 else 0)) % sw
            cy = ly - row * sh
            if cy >= sh - 1 and cells[q] < 4:
                cells[q] = min(4, cells[q] + 1)
            elif cx < 1 and cy < 1 and cells[q] > 0:
                cells[q] -= 1
    elif tex == 'bark':
        for q, (lx, ly, nx, ny, d) in info.items():
            s = lx * -fy + ly * fx
            a = lx * fx + ly * fy
            w = s + 1.3 * math.sin(a / 5.0 + seed) + 0.8 * math.sin(a / 2.3 + seed * 3)
            m = int(math.floor(w)) % 5
            if m == 0:
                cells[q] = min(4, cells[q] + 2)
            elif m == 4 and cells[q] > 0:
                cells[q] -= 1
            elif _h(int(s // 3), int(a // 3), seed + 2) > 0.9:
                cells[q] = min(4, cells[q] + 1)
    elif tex == 'cloth':
        for q, (lx, ly, nx, ny, d) in info.items():
            s = lx * -fy + ly * fx
            a = lx * fx + ly * fy
            w = s + 2.0 * math.sin(a / 7.0 + seed)
            m = int(math.floor(w)) % 7
            if m == 0:
                cells[q] = min(4, cells[q] + 1)
            elif m == 1 and cells[q] > 0:
                cells[q] -= 1
    elif tex == 'smoke':
        for q, (lx, ly, nx, ny, d) in info.items():          # curls: a shadowed crescent under a lit one
            gx, gy = int(math.floor(lx / 9)), int(math.floor(ly / 8))
            if _h(gx, gy, seed + 6) > 0.55 or d > 0.85:
                continue
            cx = gx * 9 + 2 + _h(gx, gy, seed + 7) * 5
            cy = gy * 8 + 2 + _h(gx, gy, seed + 8) * 4
            r = math.hypot(lx - cx, ly - cy)
            if 1.6 <= r < 2.8:
                if ly > cy and cells[q] < 4:
                    cells[q] += 1
                elif ly < cy - 1 and cells[q] > 0:
                    cells[q] -= 1
        add = {}                                              # wisps trailing off its lower edge
        for (x, y), (lx, ly, nx, ny, d) in info.items():
            if extra.get('wisp', 4) <= 0 or (x, y + 1) in cells or ny < 0.25:
                continue
            if _h(int(lx // 4), 0, seed + 9) > 0.55 or int(lx) % 4:
                continue
            L = 2 + int(_h(int(lx // 4), 1, seed + 9) * extra.get('wisp', 4))
            for j in range(1, L + 1):
                add[(x + (j // 3) * (1 if _h(x, 2, seed) > 0.5 else -1), y + j)] = min(4, cells[(x, y)] + 1)
        cells.update(add)
    return cells


def _val(nx, ny, d, lx, ly, seed, mott=0.3):
    v = -0.45 * nx - 0.8 * ny + mott * (_h(int(lx // 3), int(ly // 2), seed + 3) - 0.5)
    if d > 0.7:
        v += (-0.5 * nx - 0.8 * ny) * 0.9 * (d - 0.7) / 0.3      # the bevel rolls toward or away from the light
    return v


def _finish(cells, info, tex, seed, flow, extra, lit_top=True):
    if lit_top:
        for (x, y), k in list(cells.items()):
            if (x, y - 1) not in cells and info[(x, y)][3] < 0.3:
                cells[(x, y)] = max(0, k - 1)                     # the top edge catches the light
    shift = extra.get('shift', 0)
    if tex:
        _texture(cells, info, tex, seed, flow, extra)
    if shift:
        for q in cells:
            cells[q] = max(0, min(4, cells[q] + shift))
    return cells


def ell(cx, cy, rx, ry, seed=0, p=2.0, rot=0.0, taper=0.0, chip=0.0, tex=None, flow=(1, 0), mott=0.3, **extra):
    """A superellipse (p 2 round, 3+ boxy) centred at cx, cy, radii rx, ry, turned rot degrees; wider at the top
    when taper > 0; chipped at the rim; with a texture."""
    a = math.radians(rot)
    ca, sa = math.cos(a), math.sin(a)
    R = max(rx, ry) + 2
    cells, info = {}, {}
    for y in range(int(cy - R) - 1, int(cy + R) + 2):
        for x in range(int(cx - R) - 1, int(cx + R) + 2):
            dx, dy = x + 0.5 - cx, y + 0.5 - cy
            lx, ly = dx * ca + dy * sa, -dx * sa + dy * ca
            u, v = lx / rx, ly / ry
            u = u / max(0.2, 1 - taper * v * 0.5)
            d = (abs(u) ** p + abs(v) ** p) ** (1 / p)
            if d > 1 - chip * _h(int(lx + 99) // 2, int(ly + 99) // 2, seed + 5):
                continue
            nl = math.hypot(u, v) or 1
            un, vn = u / nl * min(1, d), v / nl * min(1, d)
            nx, ny = un * ca - vn * sa, un * sa + vn * ca
            info[(x, y)] = (lx, ly, nx, ny, d)
            cells[(x, y)] = band(_val(nx, ny, d, lx, ly, seed, mott))
    return _finish(cells, info, tex, seed, flow, extra)


def cap(p0, p1, r0, r1=None, seed=0, tex=None, flow=None, mott=0.3, **extra):
    """A tapered limb from p0 (radius r0) to p1 (radius r1), round at both ends."""
    r1 = r0 if r1 is None else r1
    (x0, y0), (x1, y1) = p0, p1
    L = math.hypot(x1 - x0, y1 - y0) or 1e-6
    ex, ey = (x1 - x0) / L, (y1 - y0) / L
    px_, py_ = -ey, ex
    if px_ * -0.45 + py_ * -0.8 < 0:                           # the across axis points away from the light
        px_, py_ = -px_, -py_
    R = max(r0, r1) + 2
    cells, info = {}, {}
    for y in range(int(min(y0, y1) - R) - 1, int(max(y0, y1) + R) + 2):
        for x in range(int(min(x0, x1) - R) - 1, int(max(x0, x1) + R) + 2):
            dx, dy = x + 0.5 - x0, y + 0.5 - y0
            t = (dx * ex + dy * ey) / L
            tc = max(0.0, min(1.0, t))
            r = r0 + (r1 - r0) * tc
            qx, qy = x0 + ex * L * tc, y0 + ey * L * tc
            ox, oy = x + 0.5 - qx, y + 0.5 - qy
            dist = math.hypot(ox, oy)
            if dist > r or r < 0.35:
                continue
            d = dist / max(r, 0.5)
            nx, ny = (ox / dist * d, oy / dist * d) if dist > 1e-6 else (0.0, 0.0)
            lx, ly = t * L, ox * px_ + oy * py_
            info[(x, y)] = (lx, ly, nx, ny, d)
            cells[(x, y)] = band(_val(nx, ny, d, lx, ly, seed, mott))
    return _finish(cells, info, tex, seed, flow or (ex, ey), extra)


def tube(path, r0, r1=None, seed=0, tex=None, mott=0.3, **extra):
    """One smooth piece along a polyline (a vine, a tail, a tentacle), radius r0 at the start to r1 at the end."""
    r1 = r0 if r1 is None else r1
    segs, cum = [], [0.0]
    for (x0, y0), (x1, y1) in zip(path, path[1:]):
        L = math.hypot(x1 - x0, y1 - y0) or 1e-6
        segs.append((x0, y0, (x1 - x0) / L, (y1 - y0) / L, L))
        cum.append(cum[-1] + L)
    total = cum[-1] or 1e-6
    R = max(r0, r1) + 2
    xs, ys = [p[0] for p in path], [p[1] for p in path]
    cells, info = {}, {}
    for y in range(int(min(ys) - R) - 1, int(max(ys) + R) + 2):
        for x in range(int(min(xs) - R) - 1, int(max(xs) + R) + 2):
            px, py = x + 0.5, y + 0.5
            best = None
            for j, (x0, y0, ex, ey, L) in enumerate(segs):
                tt = max(0.0, min(L, (px - x0) * ex + (py - y0) * ey))
                ox, oy = px - (x0 + ex * tt), py - (y0 + ey * tt)
                d2 = ox * ox + oy * oy
                if best is None or d2 < best[0]:
                    best = (d2, j, tt, ox, oy, ex, ey)
            d2, j, tt, ox, oy, ex, ey = best
            arc = cum[j] + tt
            r = r0 + (r1 - r0) * arc / total
            dist = math.sqrt(d2)
            if dist > r or r < 0.35:
                continue
            d = dist / max(r, 0.5)
            nx, ny = (ox / dist * d, oy / dist * d) if dist > 1e-6 else (0.0, 0.0)
            side = ox * -ey + oy * ex
            info[(x, y)] = (arc, side, nx, ny, d)
            cells[(x, y)] = band(_val(nx, ny, d, arc, side, seed, mott))
    return _finish(cells, info, tex, seed, extra.pop('flow', (1, 0)), extra)


def poly(pts, seed=0, tex=None, flow=(1, 0), mott=0.25, **extra):
    """A flat polygon (a blade, a plank, a wing membrane), lit as a gently domed plate."""
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    cx, cy = sum(xs) / len(xs), sum(ys) / len(ys)
    rx, ry = max(1, (max(xs) - min(xs)) / 2), max(1, (max(ys) - min(ys)) / 2)
    cells, info = {}, {}
    n = len(pts)
    for y in range(int(min(ys)), int(max(ys)) + 1):
        for x in range(int(min(xs)), int(max(xs)) + 1):
            px, py = x + 0.5, y + 0.5
            inside = False
            for i in range(n):
                (ax, ay), (bx, by) = pts[i], pts[(i + 1) % n]
                if (ay > py) != (by > py) and px < ax + (py - ay) * (bx - ax) / (by - ay):
                    inside = not inside
            if not inside:
                continue
            u, v = (px - cx) / rx, (py - cy) / ry
            d = min(1.0, max(abs(u), abs(v)))
            info[(x, y)] = (px - min(xs), py - min(ys), u * 0.6, v * 0.6, d * 0.6)
            cells[(x, y)] = band(_val(u * 0.6, v * 0.6, d * 0.6, px, py, seed, mott))
    return _finish(cells, info, tex, seed, flow, extra)


def line(p0, p1):
    x0, y0 = p0
    x1, y1 = p1
    n = int(max(abs(x1 - x0), abs(y1 - y0), 1))
    return [(int(round(x0 + (x1 - x0) * i / n)), int(round(y0 + (y1 - y0) * i / n))) for i in range(n + 1)]


def bez(p0, p1, p2, n=12):
    out = []
    for i in range(n + 1):
        t = i / n
        a, b, c = (1 - t) ** 2, 2 * (1 - t) * t, t * t
        out.append((a * p0[0] + b * p1[0] + c * p2[0], a * p0[1] + b * p1[1] + c * p2[1]))
    return out


def move(cells, dx, dy):
    return {(x + dx, y + dy): k for (x, y), k in cells.items()}


def union(*maps):
    out = {}
    for m in maps:
        out.update(m)
    return out


# ---------------------------------------------------------------------------
# The picture
# ---------------------------------------------------------------------------
class Pic:
    """px[(x, y)] = (pal, band | 'o' | 'i') or (None, rgb) for a glowing pixel."""

    def __init__(self, W, H):
        self.W, self.H = W, H
        self.px = {}
        self.halo_cols = []
        self.part = {}                                  # which put() each pixel came from (its depth order)
        self.n = 0

    def put(self, cells, pal, outline=True, drop=True, inner=True, behind=None):
        """Put a piece down: a drop shadow on what it overlaps, then its outline (deep against the air, soft over
        another piece), then the piece. `behind`: a set of cells the piece goes under."""
        if behind:
            cells = {q: k for q, k in cells.items() if q not in behind}
        if drop:
            shade = set()
            for (x, y) in cells:
                for q in ((x + 1, y + 2), (x, y + 2), (x + 2, y + 1), (x + 2, y + 2)):
                    if q not in cells and q in self.px and self.px[q][0] is not None and isinstance(self.px[q][1], int):
                        shade.add(q)
            for q in shade:
                p, k = self.px[q]
                self.px[q] = (p, min(4, k + 1))
        if outline:
            for (x, y) in cells:
                for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if q in cells or (behind and q in behind):
                        continue
                    under = self.px.get(q)
                    if under is not None and under[0] is not None and under[1] != 'o' and inner:
                        self.px[q] = (pal, 'i')
                    elif under is None or under[0] is not None:
                        self.px[q] = (pal, 'o')
        self.n += 1
        for q, k in cells.items():
            self.px[q] = (pal, k)
            self.part[q] = self.n
        return cells

    def emit(self, cells, halo=None):
        """Glowing pixels {(x, y): rgb}, with a soft halo of colour `halo` around them."""
        cells = {(int(round(q[0])), int(round(q[1]))): c for q, c in cells.items()}
        for q, c in cells.items():
            self.px[q] = (None, rgb(c))
            self.part[q] = 10 ** 6
        if halo:
            self.halo_cols.append((set(cells), rgb(halo)))

    def shift(self, qs, d):
        """Darken (d > 0) or lighten the drawn pixels at qs within their own ramps."""
        for q in qs:
            v = self.px.get(q)
            if v and v[0] is not None and isinstance(v[1], int):
                self.px[q] = (v[0], max(0, min(4, v[1] + d)))

    def paint(self, qs, pal, k):
        for q in qs:
            if q in self.px and self.px[q][0] is not None:
                self.px[q] = (pal, k)

    def has(self, q):
        v = self.px.get(q)
        return v is not None and not (v[0] is not None and v[1] == 'o')

    def image(self, mirror=False, ax=None, extra=None):
        im = Image.new('RGBA', (self.W, self.H))
        put = im.load()
        ax = self.W // 2 if ax is None else ax
        cols = {}
        for (x, y), (p, k) in self.px.items():
            cols[(x, y)] = k if p is None else p.col(k)
        glow = {}
        for cells, hc in self.halo_cols:
            live = {q for q in cells if self.px.get(q, (0,))[0] is None}
            if not live:
                continue
            xs = [q[0] for q in live]
            ys = [q[1] for q in live]
            for y in range(min(ys) - 4, max(ys) + 5):
                for x in range(min(xs) - 4, max(xs) + 5):
                    if (x, y) in live:
                        continue
                    d = min(math.hypot(x - a, y - b) for a, b in live)
                    a = 0.42 if d <= 1.6 else 0.2 if d <= 3.0 else 0
                    if a > glow.get((x, y), (0, None))[0]:
                        glow[(x, y)] = (a, hc)
        for (x, y), c in cols.items():
            X = 2 * ax - 1 - x if mirror else x
            if 0 <= X < self.W and 0 <= y < self.H:
                g = glow.get((x, y))
                if g and self.px[(x, y)][0] is not None:
                    c = mix(c, g[1], g[0] * 0.7)
                put[X, y] = c + (255,)
        for (x, y), (a, hc) in glow.items():
            if (x, y) in cols:
                continue
            X = 2 * ax - 1 - x if mirror else x
            if 0 <= X < self.W and 0 <= y < self.H:
                put[X, y] = hc + (int(a * 150),)
        if extra is not None:
            im.alpha_composite(extra)
        return im


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def S(t, k=1, ph=0.0):
    return math.sin(TAU * (t * k + ph))


# ---------------------------------------------------------------------------
# One silhouette, shaded as a whole (the CraftPix / LPC way: a creature is one shape with a lit upper-left
# rim and a shadowed lower-right, not a pile of separately outlined balls)
# ---------------------------------------------------------------------------
RAYS = [(math.cos(a), math.sin(a)) for a in (math.radians(d) for d in (-150, -120, -90, -60, -180))]


def _run(mask, x, y, dx, dy, cap_=24):
    for n in range(1, cap_):
        if (int(round(x + dx * n)), int(round(y + dy * n))) not in mask:
            return n
    return cap_


def form(mask, light=0.0, rim=True, cap_=24):
    """mask: a set of pixels. Returns {q: band 0..4}: each pixel lit by how near it lies to the upper-left
    edge against the lower-right one (sampled along a fan of rays), so any outline shades like a drawn form.
    light shifts the whole thing lighter (> 0) or darker."""
    out = {}
    for (x, y) in mask:
        up = sum(_run(mask, x, y, dx, dy, cap_) for dx, dy in RAYS) / len(RAYS)
        dn = sum(_run(mask, x, y, -dx, -dy, cap_) for dx, dy in RAYS) / len(RAYS)
        v = (dn - up) / (dn + up)                       # +1 at the lit rim, -1 at the shadowed one
        if rim and _run(mask, x, y, 0, -1, 3) == 1 and v > -0.3:
            v += 0.45                                   # the top edge catches the light
        v += light
        out[(x, y)] = 0 if v > 0.55 else 1 if v > 0.05 else 2 if v > -0.45 else 3 if v > -0.8 else 4
    return out


def mask_of(*maps):
    m = set()
    for c in maps:
        m |= set(c)
    return m


def jag(mask, side=(0, -1), every=3, depth=2, seed=0, only=None):
    """Fur: little points pushed out of the silhouette on the edge facing `side` (every few px, 1..depth tall)."""
    sx, sy = side
    add = set()
    edge = [q for q in mask if (q[0] + sx, q[1] + sy) not in mask and (only is None or only(q))]
    for (x, y) in edge:
        if _h(x // every, y // every, seed) > 0.45 and (x + y) % every == 0:
            L = 1 + int(_h(x, y, seed + 1) * depth)
            for n in range(1, L + 1):
                add.add((x + sx * n - (n if sy else 0) * 0, y + sy * n - (n if sx else 0) * 0))
                if n < L:
                    add.add((x + sx * n + (1 if sy else 0), y + sy * n + (1 if sx else 0)))
    return mask | add


def cel(mask, shade=None, light=0.0):
    """The cast's shading: a flat base tone, a shadow band along the lower-right edge (and a deeper line at the
    very edge), a highlight along the upper-left edge. {q: band}: 0 highlight, 1 light, 2 base, 3 shadow, 4 deep."""
    if not mask:
        return {}
    xs = [q[0] for q in mask]
    ys = [q[1] for q in mask]
    size = min(max(xs) - min(xs), max(ys) - min(ys)) + 1
    sh = shade if shade is not None else max(1, min(4, round(size * 0.16)))
    out = {}
    dr = [(0.6, 0.8), (0.0, 1.0), (1.0, 0.3), (0.8, 0.6)]
    ul = [(-0.6, -0.8), (0.0, -1.0), (-1.0, -0.3), (-0.8, -0.6)]
    for (x, y) in mask:
        d_dr = min(_run(mask, x, y, dx, dy, 8) for dx, dy in dr)
        d_ul = min(_run(mask, x, y, dx, dy, 8) for dx, dy in ul)
        b = 2
        if d_dr <= sh:
            b = 3
        if d_dr <= 1 and size > 8:
            b = 3
        if d_ul <= 1 and d_dr > 1:
            b = 1
        if d_ul <= 1 and _run(mask, x, y, 0, -1, 3) <= 1 and _run(mask, x, y, -1, 0, 3) <= 2 and d_dr > 2:
            b = 0
        out[(x, y)] = max(0, min(4, b - (1 if light > 0.25 else 0) + (1 if light < -0.25 else 0)))
    return out


def hpal(h, s=0.55, v=0.7, shift=0.05, out='#2B2230'):
    """A five-tone ramp from a hue (0..1): lights warmer and paler, shadows cooler and richer (hue-shifted, the way
    the cast's ramps are), with the cast's one dark plum outline."""
    import colorsys
    warm, cool = 0.13, 0.72

    def toward(a, b, f):
        d = ((b - a + 0.5) % 1.0) - 0.5
        return (a + d * f) % 1.0
    tones = []
    for f, vv, ss in ((1.0, 1.32, 0.55), (0.5, 1.16, 0.8), (0.0, 1.0, 1.0), (-0.5, 0.78, 1.08), (-1.0, 0.56, 1.1)):
        hh = toward(h, warm, shift * f / 0.1) if f > 0 else toward(h, cool, -shift * f / 0.1)
        r, g, b = colorsys.hsv_to_rgb(hh, min(1, s * ss), min(1, v * vv))
        tones.append('#%02X%02X%02X' % (int(r * 255), int(g * 255), int(b * 255)))
    return Pal(*tones, out=out)



def half(pic, out=(0x2B, 0x22, 0x30), mirror=False, ax=None):
    """The picture at half size the way a pixel artist would draw it small: each 2 x 2 block takes the front-most
    piece that covers most of it, every piece is outlined again at the new size (the dark line wherever it meets
    the air or a piece behind it), so small parts keep their lines instead of smearing. An Image."""
    W, H = pic.W // 2, pic.H // 2
    lab = {}
    for y in range(H):
        for x in range(W):
            blk = [(2 * x + a, 2 * y + b) for a in (0, 1) for b in (0, 1)]
            got = [q for q in blk if q in pic.px and not (pic.px[q][0] is not None and pic.px[q][1] in ('o', 'i'))]
            if len(got) < 2 and not any(q in pic.px and pic.px[q][0] is None for q in blk):
                continue
            glow = [q for q in blk if q in pic.px and pic.px[q][0] is None]
            if glow:
                lab[(x, y)] = (10 ** 6, pic.px[glow[0]])
                continue
            parts = {}
            for q in got:
                parts.setdefault(pic.part.get(q, 0), []).append(q)
            pid = max(parts, key=lambda k: (len(parts[k]), k))
            qs = parts[pid]
            pal = pic.px[qs[0]][0]
            band = sorted(pic.px[q][1] for q in qs)[len(qs) // 2]
            lab[(x, y)] = (pid, (pal, band))
    im = Image.new('RGBA', (W, H))
    put = im.load()
    for (x, y), (pid, (pal, band)) in lab.items():
        line = pid < 10 ** 6 and any((x + a, y + b) not in lab or lab[(x + a, y + b)][0] < pid - 0
                                     and lab[(x + a, y + b)][1][0] is not pal
                                     for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        c = out if line else (band if pal is None else pal.col(band))
        X = (2 * (ax // 2 if ax else W // 2) - 1 - x) if mirror else x
        if 0 <= X < W:
            put[X, y] = tuple(c) + (255,)
    return im
