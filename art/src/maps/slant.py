"""One slant for everything that stands on the maps. We look from the south and down on it, at 25 degrees ("Tilted them by 45 deg is too much, maybe 25 deg is ok"), so of whatever stands there one sees **its top, and its front below
it**:
- what lies flat shows `SLANT` of its depth: a round lid 20 wide is 9 high, a table top 40 wide and 30 deep is 14 high; what stands upright keeps its height;
- a side that faces east or west is not seen at all, the back never;
- the sun stands high in the north: tops are the lightest, fronts lie in the shade, and of two slopes the left one has more light than the right.
People are the one thing drawn upright, 33 to 35 px high. (The user, 2027-01-01: "the assets are still very flat and not a top-down view". Until then the ground was seen from above and nearly
all that stood on it from in front.)

This is the pen for it: a pad, and solids on it (a box, a drum, a log, a roof), each with its own light. Whatever is put on or before something throws its shade on it (`over`)."""
import math

import numpy as np
from PIL import Image

from maps.kit import rgb, trim

SLANT = 0.47                                                                     # tan 25 degrees
LINE = '#33222e'
WOOD = ['#3c2430', '#5c3628', '#7e4e2c', '#a26c36', '#c48c46', '#e2b268']                # darkest to lightest: planks, carts, tables
CRATE = ['#33202c', '#522e2c', '#724232', '#945e3a', '#b67e4c', '#d6a468']
GREY = ['#241f36', '#3a3a5a', '#545a7c', '#737e9c', '#98a4bc', '#c0ccd8']                # dressed stone
IRON = ['#241f36', '#3c3e5c', '#5c6484', '#8490ac', '#b0bccc', '#dce4ee']


def hash_(a, b, s=0):
    v = math.sin(a * 127.1 + b * 311.7 + s * 74.7) * 43758.5453
    return v - math.floor(v)


class Pad:
    def __init__(self, w, h):
        self.im = Image.new('RGBA', (w, h))
        self.w, self.h = w, h
        self.flat = None                                                                 # what of it lies flat and looks at the sky: snow lies there

    def dot(self, x, y, c):
        x, y = math.floor(x + 0.5), math.floor(y + 0.5)
        if 0 <= x < self.w and 0 <= y < self.h:
            self.im.putpixel((x, y), (*rgb(c), 255))

    def line(self, x0, y0, x1, y1, c, wide=1):
        n = int(max(abs(x1 - x0), abs(y1 - y0), 1))
        for i in range(n + 1):
            x, y = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n
            for k in range(wide):
                self.dot(x + (k if abs(y1 - y0) >= abs(x1 - x0) else 0), y + (0 if abs(y1 - y0) >= abs(x1 - x0) else k), c)

    def box(self, x0, y0, x1, y1, c):
        self.im.paste((*rgb(c), 255), tuple(math.floor(v + 0.5) for v in (x0, y0, x1, y1)))

    def disc(self, cx, cy, rx, ry, c, keep=lambda x, y: True):
        for y in range(int(cy - ry), int(cy + ry) + 2):
            for x in range(int(cx - rx), int(cx + rx) + 2):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1 and keep(x, y):
                    self.dot(x, y, c)

    # ---- solids
    def lid(self, cx, cy, rx, c, ry=None):
        """A round thing that lies flat: the top of a barrel, the mouth of a pot."""
        self.disc(cx, cy, rx, rx * SLANT if ry is None else ry, c)

    def round(self, cx, cy, rx, high, skin, foot=None, ry=None):
        """The side of something round whose top has its middle at (cx, cy): it goes `high` down. `foot`: how wide it is there, if not as above. `skin(t, u)`: its colour, t from
        its rim (0) to its foot (1), u from the left (-1) to the right (1)."""
        foot = rx if foot is None else foot
        for i in range(int(high) + 1):
            t = i / max(1, high)
            r = rx + (foot - rx) * t
            deep = (rx * SLANT if ry is None else ry) * r / rx
            for k in range(-math.floor(r), math.floor(r) + 1):
                u = k / r
                c = skin(t, u)
                if c:
                    for n in (0, 1):                                                     # (two rows: a steep curve leaves no holes)
                        self.dot(cx + k, cy + i + n * (i < high) + deep * math.sqrt(max(0, 1 - u * u)), c)

    def boards(self, x0, y0, x1, y1, ramp, k, step=5, seed=0, up=False):
        """Planks side by side; `up`: they run up the picture. `k`: their tone in the ramp. Each has light along one edge and the joint along the other, and its own grain."""
        for y in range(y0, y1):
            for x in range(x0, x1):
                v, u = (x - x0, y - y0) if up else (y - y0, x - x0)
                n, q = divmod(v, step)
                own = hash_(n, 3, seed)
                t = k + (own > 0.72) - (own < 0.2)
                if q == step - 1:
                    t = k - 2
                elif q == 0:
                    t += 1
                elif hash_(n * 5 + q, (u + int(own * 50)) // 6, seed) > 0.8:
                    t -= 1
                self.dot(x, y, ramp[max(0, min(len(ramp) - 1, t))])

    def over(self, im, x, y, shade=3, k=0.66):
        """Puts a picture on it, its corner at (x, y). What lies right under its lower edge is in its shade, so many px deep."""
        x, y = int(x), int(y)
        if shade:
            a, b = np.array(self.im), np.zeros((self.h, self.w), bool)
            q = np.array(im)[..., 3] > 0
            x0, y0, x1, y1 = max(0, x), max(0, y), min(self.w, x + im.width), min(self.h, y + im.height)
            if x0 < x1 and y0 < y1:
                b[y0:y1, x0:x1] = q[y0 - y:y1 - y, x0 - x:x1 - x]
            m = np.zeros_like(b)
            for i in range(1, shade + 1):
                m[i:] |= b[:-i]
            m &= ~b & (a[..., 3] > 0)
            a[m, :3] = (a[m, :3] * np.array([k, k * 0.97, min(1, k + 0.08)])).astype(np.uint8)
            self.im = Image.fromarray(a, 'RGBA').copy()
        self.im.alpha_composite(im.convert('RGBA'), (max(0, x), max(0, y)), (max(0, -x), max(0, -y)))
        flat = getattr(im, 'flat', None)
        if flat is not None or self.flat is not None:
            m = np.zeros((self.h, self.w), bool) if self.flat is None else self.flat.copy()
            x0, y0, x1, y1 = max(0, x), max(0, y), min(self.w, x + im.width), min(self.h, y + im.height)
            if x0 < x1 and y0 < y1:
                q = np.array(im.convert('RGBA'))[y0 - y:y1 - y, x0 - x:x1 - x, 3] > 0
                m[y0:y1, x0:x1] = np.where(q, flat[y0 - y:y1 - y, x0 - x:x1 - x] if flat is not None else False, m[y0:y1, x0:x1])
            self.flat = m
        return self

    def lies(self, of):
        """Those pixels of it lie flat. of(X, Y): which."""
        Y, X = np.mgrid[0:self.h, 0:self.w]
        self.flat = of(X, Y) if self.flat is None else self.flat | of(X, Y)

    def cut(self):
        """The picture, without the empty room round it."""
        self.im.flat = self.flat
        return trim(self.im)

    def dim(self, x0, y0, x1, y1, k):
        """A part of it lies in the shade (or, over 1, in the light)."""
        a = np.array(self.im).astype(float)
        a[y0:y1, x0:x1, :3] = np.clip(a[y0:y1, x0:x1, :3] * np.array([k, k * 0.98, min(1, k + 0.06) if k < 1 else k]), 0, 255)
        self.im = Image.fromarray(a.astype(np.uint8), 'RGBA').copy()

    def ink(self, c=LINE):
        return ink(self.im, c, self.flat)

    def seal(self, c=LINE):
        """The same line round all that is on the pad so far; nothing moves."""
        a = np.array(self.im)
        s = np.pad(a[..., 3] > 0, 1)
        near = s[:-2, 1:-1] | s[2:, 1:-1] | s[1:-1, :-2] | s[1:-1, 2:]
        a[near & (a[..., 3] == 0)] = (*rgb(c), 255)
        self.im = Image.fromarray(a, 'RGBA').copy()
        return self


def ink(im, c=LINE, flat=None):
    """A dark line all round it."""
    a = np.pad(np.array(im.convert('RGBA')), ((1, 1), (1, 1), (0, 0)))
    s = a[..., 3] > 0
    near = np.zeros_like(s)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        near |= np.roll(s, (dy, dx), (0, 1))
    a[near & ~s] = (*rgb(c), 255)
    out = Image.fromarray(a, 'RGBA').copy()
    if flat is not None:                                                                 # (the line round a lid belongs to it)
        q = np.pad(flat, 1)
        out.flat = (q | near & ~s & (np.roll(q, 1, 0) | np.roll(q, -1, 0) | np.roll(q, 1, 1) | np.roll(q, -1, 1))) & (a[..., 3] > 0)
    return trim(out)


# ---- what is made of these

def crate(wide=18, high=14, deep=9, seed=0, ramp=CRATE, full=None):
    """A crate: its lid of boards in a frame, its front with a brace across. `full`: open, and what is in it: three colours (dark, skin, light)."""
    p = Pad(wide, deep + high)
    if full:
        p.box(0, 0, wide, deep, ramp[4])
        p.box(0, 0, wide, 1, ramp[5])
        p.box(2, 2, wide - 2, deep - 1, ramp[0])
        for j in range(2):
            for i in range(-1, wide // 5 + 1):
                x, y = 4.5 + i * 5 + (j % 2) * 2.5, 2.6 + j * (deep - 6)
                if 2.5 < x < wide - 3:
                    p.disc(x, y, 2.9, 2.6, full[0])
                    p.disc(x - 0.3, y - 0.4, 2.1, 1.8, full[1])
                    p.dot(x - 1, y - 1.4, full[2])
        p.box(0, deep - 1, wide, deep, ramp[5])
    else:
        p.boards(2, 2, wide - 2, deep - 2, ramp, 4, 3, seed)
        for x0, y0, x1, y1 in ((0, 0, wide, 2), (0, deep - 2, wide, deep), (0, 0, 2, deep), (wide - 2, 0, wide, deep)):
            p.box(x0, y0, x1, y1, ramp[4])
        p.box(0, 0, wide, 1, ramp[5])
        p.box(0, 0, 1, deep, ramp[5])
        p.box(2, 2, wide - 2, 3, ramp[2])
        p.lies(lambda X, Y: Y < deep)
    p.boards(2, deep + 2, wide - 2, deep + high - 2, ramp, 2, 4, seed + 5)
    for i in range(wide - 4):                                                            # a brace across its front
        y = deep + high - 3 - round(i * (high - 5) / (wide - 5))
        p.dot(2 + i, y, ramp[4])
        if y < deep + high - 3:
            p.dot(2 + i, y + 1, ramp[1])
    for x0, y0, x1, y1 in ((0, deep, wide, deep + 2), (0, deep + high - 2, wide, deep + high), (0, deep, 2, deep + high), (wide - 2, deep, wide, deep + high)):
        p.box(x0, y0, x1, y1, ramp[3])
    p.box(0, deep, wide, deep + 1, ramp[4])
    p.box(wide - 1, deep, wide, deep + high, ramp[2])
    p.box(0, deep + high - 1, wide, deep + high, ramp[2])
    for x in (1, wide - 2):
        for y in (deep + 1, deep + high - 2):
            p.dot(x, y, ramp[1])
    return p.ink()


def barrel(rx=8.5, high=18, seed=0, full=None, ramp=WOOD):
    """Upright: its lid, or what is in it, staves that bulge, two hoops."""
    r = rx + 1
    p = Pad(int(r * 2) + 3, int(rx * SLANT * 2) + high + 4)
    cx, cy = p.w / 2 - 0.5, rx * SLANT + 1

    def staves(t, u):
        a = math.asin(max(-1, min(1, u))) / math.pi + 0.5
        k = 4 if 0.14 < a < 0.4 else 3 if a < 0.66 else 2 if a < 0.88 else 1
        if int(a * 9.99) != int((a + 0.045) * 9.99):
            k -= 1
        if 0.20 < t < 0.34 or 0.72 < t < 0.86:
            return IRON[4 if 0.18 < a < 0.34 else 3 if a < 0.55 else 2]
        if 0.34 <= t < 0.42 or 0.86 <= t < 0.94:
            k -= 1
        return ramp[max(0, k)]
    for half, (a, b) in enumerate(((rx, r), (r, rx))):                                   # it is widest in its middle
        p.round(cx, cy + half * high / 2, a, high / 2, (lambda t, u, half=half: staves(half / 2 + t / 2, u)), b, a * SLANT)
    p.lid(cx, cy, rx, ramp[5])
    p.lid(cx, cy + 0.6, rx - 1.2, ramp[1])
    if full:
        p.lid(cx, cy + 1, rx - 1.6, full[0])
        for i, (x, y) in enumerate(((-4, -0.9), (0, -2.1), (4, -0.8), (-2.2, 0.8), (2.4, 0.9))):
            p.disc(cx + x, cy + y, 2.8, 2.4, full[0])
            p.disc(cx + x - 0.3, cy + y - 0.4, 2.0, 1.7, full[1])
            p.dot(cx + x - 1, cy + y - 1.2, full[2])
    else:
        for y in range(-int(rx), int(rx) + 1):
            for x in range(-int(rx), int(rx) + 1):
                if (x / (rx - 1.8)) ** 2 + (y / (rx * SLANT - 1.3)) ** 2 < 1:
                    p.dot(cx + x, cy + 0.8 + y, ramp[2 if (x + 20 + seed) % 5 == 0 else 4 if y < 0 or x < -2 else 3])
        p.lies(lambda X, Y: ((X - cx) / (rx + 0.4)) ** 2 + ((Y - cy) / (rx * SLANT + 0.4)) ** 2 <= 1)
    return p.ink()


def log_end(p, x, y, r, seed=0):
    """A cut end that looks at us."""
    W = ['#4a2c26', '#8a5230', '#c08646', '#e4b46c', '#f4d494']
    p.disc(x, y, r + 0.9, r + 0.8, LINE)
    p.disc(x, y, r, r - 0.1, W[1])
    p.disc(x, y, r - 1, r - 1.1, W[3])
    p.disc(x - 0.4, y - 0.4, r - 2, r - 2.1, W[4])
    p.disc(x, y, r * 0.42, r * 0.4, W[3])
    p.dot(x, y, W[1])
    if seed % 3 == 0:
        p.line(x, y, x + r - 2, y - r * 0.4, W[2])


def pole(p, x, y0, y1, r, ramp, seed=0, light=0):
    """A trunk that lies there and runs away from us, up the picture: its middle at x, from y1 (near) to y0 (far)."""
    n = round(r * 2)
    for i in range(n):
        u = (i + 0.5) / n * 2 - 1
        k = (1 if u < -0.84 else 3 if u < -0.55 else 5 if u < -0.15 else 4 if u < 0.2 else 3 if u < 0.55 else 2 if u < 0.84 else 1) + light
        for y in range(round(y0 + (abs(u) ** 2) * r * 0.5), round(y1) + 1):
            q = k - (hash_(i, (y + seed * 9) // 5, seed) > 0.80) - (y < y0 + 2)
            p.dot(x - r + i, y, ramp[max(0, min(len(ramp) - 1, q))])
