"""A pen tool for pixel art. Curves are placed by hand, point by point, and inked at the sprite's own pixel size: every shape
is filled as hard pixels (never blurred, never turned as an image), so a limb can take any angle and still come out clean.

Coordinates: x to the right, z UP from the ground line, in pixels; a Canvas knows where its origin sits.
Points are written "x,z x,z! ...":
  '!'          makes a corner (a fur tip, an ear); the other points are joined by a smooth curve;
  '~n,dx,dz'   between two points puts n tufts of fur along that edge, their tips off it by (dx, dz);
  'tag:'       names the bone that carries the points after it ('thigh+shank:' shares them between two).

A drawing is a list of Parts, back to front. Each has an ink (a palette character per pixel); compose() gives the parts
their lines: a dark one round the whole, and a softer one, the lower part's own colour a step darker, where one lies on
another.
"""
import math

from PIL import Image, ImageChops, ImageDraw

SS = 8                                              # each pixel is sampled 8 x 8 times, then it is in or out


def points(text):
    """'thigh: 1,2 3,4! shank: 5,6' -> [(x, z, corner, tag)]"""
    out, tag, fur = [], None, None
    for t in text.split():
        if t.endswith(':'):
            tag = t[:-1]
            continue
        if t[0] == '~':
            n, dx, dz = t[1:].split(',')
            fur = (int(n), float(dx), float(dz))
            continue
        corner = t.endswith('!')
        x, z = (float(v) for v in t.rstrip('!').split(','))
        if fur:
            n, dx, dz = fur
            ax, az = out[-1][:2]
            for i in range(n):
                k = (1.0, 0.62, 0.86, 0.7, 0.95, 0.6)[(i + int(abs(ax))) % 6]           # tufts of uneven length
                m, e = (i + 0.55) / n, (i + 1.0) / n
                out.append((ax + (x - ax) * m + dx * k, az + (z - az) * m + dz * k, True, tag))
                if i < n - 1:
                    out.append((ax + (x - ax) * e, az + (z - az) * e, True, tag))
            fur = None
        out.append((x, z, corner, tag))
    return out


def _segment(p0, p1, p2, p3, n):
    """The points of a centripetal Catmull-Rom curve from p1 to p2 (p2 left out): it passes through the points placed and
    never loops or overshoots between them."""
    def d(a, b):
        return max(1e-4, ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.25)
    t0 = 0.0
    t1 = t0 + d(p0, p1)
    t2 = t1 + d(p1, p2)
    t3 = t2 + d(p2, p3)
    out = []
    for i in range(n):
        t = t1 + (t2 - t1) * i / n
        q = []
        for k in (0, 1):
            a1 = (t1 - t) / (t1 - t0) * p0[k] + (t - t0) / (t1 - t0) * p1[k]
            a2 = (t2 - t) / (t2 - t1) * p1[k] + (t - t1) / (t2 - t1) * p2[k]
            a3 = (t3 - t) / (t3 - t2) * p2[k] + (t - t2) / (t3 - t2) * p3[k]
            b1 = (t2 - t) / (t2 - t0) * a1 + (t - t0) / (t2 - t0) * a2
            b2 = (t3 - t) / (t3 - t1) * a2 + (t - t1) / (t3 - t1) * a3
            q.append((t2 - t) / (t2 - t1) * b1 + (t - t1) / (t2 - t1) * b2)
        out.append(tuple(q))
    return out


def curve(pts, closed=True, n=7):
    """The smooth line through the points; corners keep their point."""
    m = len(pts)
    xy = [(p[0], p[1]) for p in pts]
    corner = [bool(p[2]) if len(p) > 2 else False for p in pts]
    if m < 3:
        return xy
    out = []
    for i in range(m if closed else m - 1):
        a, b = i, (i + 1) % m
        p1, p2 = xy[a], xy[b]
        if corner[a] or (not closed and a == 0):
            p0 = (2 * p1[0] - p2[0], 2 * p1[1] - p2[1])
        else:
            p0 = xy[a - 1]
        if corner[b] or (not closed and b == m - 1):
            p3 = (2 * p2[0] - p1[0], 2 * p2[1] - p1[1])
        else:
            p3 = xy[(b + 1) % m]
        out += _segment(p0, p1, p2, p3, n)
    if not closed:
        out.append(xy[-1])
    return out


def ribbon(pts, widths, k=1.0, off=0.0):
    """The outline of a line of points with a width at each (times k), pushed sideways by off: a brush stroke."""
    left, right = [], []
    for i, (x, z) in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
        d = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        nx, nz = -(b[1] - a[1]) / d, (b[0] - a[0]) / d
        h = widths[i] / 2 * k
        left.append((x + nx * (h + off), z + nz * (h + off), False))
        right.append((x - nx * (h - off), z - nz * (h - off), False))
    return curve(left + right[::-1], True, 3)


def taper(n, width, belly=0.25):
    """The widths of a lick of flame, n + 1 of them: full a little way up, thinning to a point."""
    out = []
    for i in range(n + 1):
        t = i / n
        k = 0.74 + 0.26 * math.sin(math.pi / 2 * min(1, t / belly)) if t < belly else (1 - (t - belly) / (1 - belly)) ** 0.8
        out.append(width * k)
    return out


def shorter(pts, k):
    """The first part (0-1) of a line of points."""
    n = len(pts) - 1
    out = []
    for i in range(n + 1):
        u = i * k
        j = min(n - 1, int(u))
        out.append(tuple(a + (b - a) * (u - j) for a, b in zip(pts[j], pts[j + 1])))
    return out


def lick(x, z, angle, length, width, curl=0.0, n=9, belly=0.28):
    """One lick of flame: from (x, z) along `angle` (degrees, 0 right, 90 up), bending by `curl` degrees on its way, widest
    at `belly`, thinning to a point. -> its outline."""
    a, k = math.radians(angle), math.radians(curl) / n
    left, right = [], []
    for i in range(n + 1):
        t = i / n
        w = 0.72 + 0.28 * math.sin(math.pi / 2 * t / belly) if t < belly else (1 - (t - belly) / (1 - belly)) ** 0.85
        nx, nz, h = -math.sin(a), math.cos(a), width / 2 * w
        left.append((x + nx * h, z + nz * h))
        right.append((x - nx * h, z - nz * h))
        x += math.cos(a) * length / n
        z += math.sin(a) * length / n
        a += k * (0.5 + t)
    return left + right[::-1]


def hull(pts):
    """The convex outline round a cloud of points."""
    pts = sorted(set(pts))

    def half(ps):
        h = []
        for q in ps:
            while len(h) > 1 and ((h[-1][0] - h[-2][0]) * (q[1] - h[-2][1])
                                  - (h[-1][1] - h[-2][1]) * (q[0] - h[-2][0])) <= 0:
                h.pop()
            h.append(q)
        return h
    a, b = half(pts), half(pts[::-1])
    return a[:-1] + b[:-1]


def grow(m):
    """The mask and its four neighbours."""
    out = m.copy()
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        s = Image.new('L', m.size)
        s.paste(m, (dx, dy))
        out = ImageChops.lighter(out, s)
    return out


def both(a, b):
    return ImageChops.darker(a, b)


def minus(a, b):
    return ImageChops.darker(a, ImageChops.invert(b))


class Canvas:
    """w x h pixels, the origin (0, 0) at column cx on the ground row gy."""

    def __init__(self, w, h, cx, gy):
        self.w, self.h, self.cx, self.gy = w, h, cx, gy

    def xy(self, x, z):
        return self.cx + x, self.gy - z

    def mask(self, line):
        """The pixels inside a closed line."""
        pts = [self.xy(x, z) for x, z in line]
        x0 = max(0, int(min(p[0] for p in pts)) - 1)
        y0 = max(0, int(min(p[1] for p in pts)) - 1)
        x1 = min(self.w, int(max(p[0] for p in pts)) + 2)
        y1 = min(self.h, int(max(p[1] for p in pts)) + 2)
        full = Image.new('L', (self.w, self.h))
        if x1 <= x0 or y1 <= y0:
            return full
        big = Image.new('L', ((x1 - x0) * SS, (y1 - y0) * SS))
        ImageDraw.Draw(big).polygon([((x - x0) * SS, (y - y0) * SS) for x, y in pts], fill=255)
        full.paste(big.reduce(SS).point(lambda v: 255 if v >= 128 else 0), (x0, y0))
        return full

    def stroke(self, line):
        """A line one pixel wide along the points, without doubled corners."""
        full = Image.new('L', (self.w, self.h))
        px = full.load()
        cells = []
        pts = [self.xy(x, z) for x, z in line]
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            n = max(1, int(max(abs(xb - xa), abs(yb - ya)) * 3))
            for i in range(n + 1):
                c = (int(xa + (xb - xa) * i / n), int(ya + (yb - ya) * i / n))
                if not cells or cells[-1] != c:
                    cells.append(c)
        i = 1
        while i < len(cells) - 1:                   # an L-shaped step is a pixel too many: drop its elbow
            a, b, c = cells[i - 1], cells[i], cells[i + 1]
            if abs(a[0] - c[0]) == 1 and abs(a[1] - c[1]) == 1 and (a[0] == b[0] or a[1] == b[1]):
                cells.pop(i)
            else:
                i += 1
        for x, y in cells:
            if 0 <= x < self.w and 0 <= y < self.h:
                px[x, y] = 255
        return full


class Part:
    """One layer of the drawing: a mask and its ink (one palette character per pixel). edge: the tone of its line against
    the ground (None: no line, for a smear). soft: a mask where it melts into what is under it: no line there. crease:
    whether it has a line at all where it lies on another part. gap: the tone of a speck of ground that it closes in (else
    the shade of compose())."""

    def __init__(self, cv, name, edge='o', soft=None, crease=True, gap=None):
        self.cv, self.name, self.edge, self.soft, self.crease, self.gap = cv, name, edge, soft, crease, gap
        self.mask = Image.new('L', (cv.w, cv.h))
        self.ink = Image.new('L', (cv.w, cv.h))
        self.kept = Image.new('L', (cv.w, cv.h))    # what was put down pixel by pixel (settle)

    def fill(self, line, ch):
        """Adds a shape to the part."""
        m = self.cv.mask(line)
        self.mask = ImageChops.lighter(self.mask, m)
        self.ink.paste(ord(ch), (0, 0), m)
        return self

    def tone(self, line, ch):
        """A cluster of another tone, kept inside the part."""
        self.ink.paste(ord(ch), (0, 0), both(self.cv.mask(line), self.mask))
        return self

    def line(self, line, ch):
        """A line one pixel wide, kept inside the part."""
        m = both(self.cv.stroke(line), self.mask)
        self.ink.paste(ord(ch), (0, 0), m)
        self.kept = ImageChops.lighter(self.kept, m)
        return self

    def has(self, x, z):
        """Whether the pixel at (x, z) is the part's."""
        q = tuple(int(v) for v in self.cv.xy(x, z))
        return bool(0 <= q[0] < self.cv.w and 0 <= q[1] < self.cv.h and self.mask.getpixel(q))

    def dot(self, x, z, ch):
        """One pixel, if the part has it there."""
        if self.has(x, z):
            q = tuple(int(v) for v in self.cv.xy(x, z))
            self.ink.putpixel(q, ord(ch))
            self.kept.putpixel(q, 255)
        return self

    def stamp(self, rows, x, z, clip=False):
        """A few pixels placed by hand (a character each, '.' empty), the top left one at (x, z)."""
        X, Y = self.cv.xy(x, z)
        X, Y = round(X), round(Y)
        px, mk, kept = self.ink.load(), self.mask.load(), self.kept.load()
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch != '.' and 0 <= X + i < self.cv.w and 0 <= Y + j < self.cv.h:
                    if clip and not mk[X + i, Y + j]:
                        continue
                    px[X + i, Y + j] = ord(ch)
                    mk[X + i, Y + j] = kept[X + i, Y + j] = 255
        return self

    def mend(self, pocket=0):
        """A limb that folds over itself, or two licks of a flame, leave slits a pixel or two wide, and lines run down both
        their sides: they close, in the tones beside them. pocket: so do the notches that its own line would shut in, with up
        to so many pixels inside (a dark knot in a flame)."""
        wide = grow(self.mask)
        gaps = minus(ImageChops.invert(grow(ImageChops.invert(wide))), self.mask)
        x0, y0, x1, y1 = gaps.getbbox() or (0, 0, 0, 0)
        slit = {(x, y) for y in range(y0, y1) for x in range(x0, x1) if gaps.getpixel((x, y))}
        for hole in pinholes(wide, pocket) if pocket else ():
            slit |= {q for x, y in hole for q in ((x, y), *((x + i, y + j) for i, j in SIDES)) if not self.mask.getpixel(q)}
        while slit:
            near = {q: [self.ink.getpixel(n) for n in ((q[0] + i, q[1] + j) for i, j in SIDES) if self.mask.getpixel(n)] for q in slit}
            for (x, y), tones in near.items():
                if tones:
                    self.ink.putpixel((x, y), max(sorted(set(tones)), key=tones.count))
                    self.mask.putpixel((x, y), 255)
                    slit.remove((x, y))
        return self

    def blunt(self):
        """No nubs: a pixel that hangs on by one side alone goes (under a paw it is a speck on the ground)."""
        x0, y0, x1, y1 = self.mask.getbbox() or (0, 0, 0, 0)
        mk = self.mask.load()
        for x, y in [(x, y) for y in range(max(1, y0), min(self.cv.h - 1, y1)) for x in range(max(1, x0), min(self.cv.w - 1, x1))
                     if mk[x, y] and sum(1 for i, j in SIDES if mk[x + i, y + j]) < 2]:
            mk[x, y] = 0
        return self

    def tidy(self, gap=14, passes=2):
        """No gaps of up to `gap` pixels where a shape folds over itself: they take the tone around them (or lines would run
        round each, a dark knot). No jags: a pixel alone on a flat edge goes, a notch of one in it fills, and one that hangs on
        by a corner goes too (on a tuft of fur it was a hook). No orphan pixels: one whose tone none of its four neighbours
        share takes the tone most of the eight have."""
        w, h, mk = self.cv.w, self.cv.h, self.mask.load()
        for hole in pinholes(self.mask, gap):
            rim = [self.ink.getpixel(q) for q in ((x + i, y + j) for x, y in hole for i, j in SIDES) if mk[q]]
            for q in hole:
                mk[q] = 255
                self.ink.putpixel(q, max(sorted(set(rim)), key=rim.count))
        box = self.mask.getbbox()
        for x, y, i, j in jags(mk, box, w, h):
            if mk[x, y]:
                mk[x, y] = 0
            else:
                mk[x, y] = 255
                self.ink.putpixel((x, y), self.ink.getpixel((x - i, y - j)))
        for x, y in [(x, y) for y in range(max(1, box[1]), min(h - 1, box[3])) for x in range(max(1, box[0]), min(w - 1, box[2]))
                     if mk[x, y] and not any(mk[x + i, y + j] for i, j in SIDES)] if box else ():
            mk[x, y] = 0
        for _ in range(passes if box else 0):
            old, new = self.ink.copy().load(), self.ink.load()
            for y in range(max(1, box[1]), min(h - 1, box[3])):
                for x in range(max(1, box[0]), min(w - 1, box[2])):
                    if not mk[x, y]:
                        continue
                    if any(mk[x + i, y + j] and old[x + i, y + j] == old[x, y] for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                        continue
                    near = [old[x + i, y + j] for i in (-1, 0, 1) for j in (-1, 0, 1) if (i or j) and mk[x + i, y + j]]
                    if near:
                        new[x, y] = max(sorted(set(near)), key=near.count)
        return self

    def remap(self, table):
        """Other tones for the whole part: {tone: tone} (a far leg, in the shade)."""
        self.ink = self.ink.point([ord(table.get(chr(v), chr(v))) if v else 0 for v in range(256)])
        return self


SIDES = (1, 0), (-1, 0), (0, 1), (0, -1)
AROUND = SIDES + ((1, 1), (1, -1), (-1, 1), (-1, -1))


def jags(px, box, w, h, flat=(-3, -2, -1, 1, 2, 3)):
    """The single pixels that break a flat edge of a mask, standing on it or missing from it. -> [(x, y, the way out)]"""
    x0, y0, x1, y1 = box or (0, 0, 0, 0)
    return [(x, y, i, j) for y in range(max(4, y0), min(h - 4, y1)) for x in range(max(4, x0), min(w - 4, x1)) for i, j in SIDES
            if px[x - i, y - j] and not px[x + i, y + j]
            and all(px[x - i + k * j, y - j + k * i] and not px[x + i + k * j, y + j + k * i] for k in flat)
            and all(bool(px[x + k * j, y + k * i]) != bool(px[x, y]) for k in flat)]


def patches(cells, steps=SIDES):
    """The cells {(x, y)} that touch each other, gathered: [[(x, y)]], the biggest patch first."""
    out, cells = [], set(cells)
    while cells:
        todo = [cells.pop()]
        patch = list(todo)
        while todo:
            x, y = todo.pop()
            for i, j in steps:
                q = x + i, y + j
                if q in cells:
                    cells.remove(q)
                    todo.append(q)
                    patch.append(q)
        out.append(patch)
    return sorted(out, key=len, reverse=True)


def pinholes(solid, most):
    """The see-through specks of up to `most` pixels, shut in on every side, that parts leave between them: they twinkle
    against the ground as the creature moves. -> [[(x, y)]]"""
    w, h = solid.size
    px = solid.load()
    x0, y0, x1, y1 = solid.getbbox() or (0, 0, 0, 0)
    return [p for p in patches((x, y) for y in range(max(0, y0 - 1), min(h, y1 + 1)) for x in range(max(0, x0 - 1), min(w, x1 + 1))
                               if not px[x, y]) if len(p) <= most]


def faults(im):
    """What a finished drawing must not have: ink on the edge of its canvas, bits loose from the rest, see-through specks."""
    solid, (w, h) = im.getchannel('A'), im.size
    px, (x0, y0, x1, y1) = solid.load(), solid.getbbox()
    out = ['it touches the edge of the canvas'] if x0 < 1 or y0 < 1 or x1 > w - 1 or y1 > h - 1 else []
    ink = [(x, y) for y in range(y0, y1) for x in range(x0, x1) if px[x, y]]
    out += [f'{len(p)} px loose at {min(p)}' for p in patches(ink, SIDES + ((1, 1), (1, -1), (-1, 1), (-1, -1)))[1:]]
    return out + [f'a hole of {len(p)} px at {min(p)}' for p in pinholes(solid, 12)]


def compose(parts, darker, seal=12, shade='1', least=(), open=()):
    """The parts, back to front -> [(name, ink, mask)], each with its own share of the lines. darker: {tone: the tone a
    step darker}, for the lines where parts meet. Specks of up to `seal` pixels left see-through between parts are closed,
    in the line's tone or, from three pixels up, in the `shade`, or in the `gap` tone of the parts most of it lies between.
    least: [(the smallest cluster there may be, of these tones)] (settle). open: beside parts of these names a speck of four
    pixels or more stays see-through (between a bow and its string)."""
    cv = parts[0].cv
    under = Image.new('L', (cv.w, cv.h))            # the ink so far
    filled = Image.new('L', (cv.w, cv.h))
    table = [ord(darker.get(chr(v), chr(v))) if v else 0 for v in range(256)]
    layers = []
    for p in parts:
        ink, mk = p.ink.copy(), p.mask.copy()
        if p.crease:
            ring = both(minus(grow(p.mask), p.mask), filled)
            if p.soft is not None:
                ring = minus(ring, p.soft)
            ink.paste(under.point(table), (0, 0), ring)
            mk = ImageChops.lighter(mk, ring)
        layers.append([p, ink, mk])
        under.paste(ink, (0, 0), mk)
        filled = ImageChops.lighter(filled, p.mask)
    left = minus(grow(filled), filled)
    for lay in reversed(layers):                    # the outer line belongs to the topmost part it touches
        if getattr(lay[0], 'thin', False):          # (a string has none, and leaves theirs to the others)
            continue
        mine = both(minus(grow(lay[0].mask), lay[0].mask), left)
        if lay[0].edge:
            lay[1].paste(ord(lay[0].edge), (0, 0), mine)
            lay[2] = ImageChops.lighter(lay[2], mine)
        left = minus(left, mine)
    solid = Image.new('L', (cv.w, cv.h))
    for _, _, mk in layers:
        solid = ImageChops.lighter(solid, mk)
    for patch in pinholes(solid, seal):
        rim = {(x + i, y + j) for x, y in patch for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))} - set(patch)
        if len(patch) > 3 and any(mk.getpixel(q) for p, _, mk in layers if p.name in open for q in rim):
            continue
        beside = [next((p for p, _, mk in reversed(layers) if p.edge and mk.getpixel(q)), None) for q in rim]
        own = [p.gap for p in beside if p and p.gap]
        own = own[0] if 2 * len(own) >= len(beside) else None
        for p, ink, mk in reversed(layers):         # on the topmost part beside it
            if p.edge and (p.gap or not own) and any(mk.getpixel(q) for q in rim):
                for q in patch:
                    ink.putpixel(q, ord(p.edge if len(patch) < 3 else own or shade))
                    mk.putpixel(q, 255)
                break
    for most, tones in least:
        settle(layers, most, tones)
    return [(p.name, ink, mk) for p, ink, mk in layers]


def settle(layers, least, tones):
    """No specks: of a cluster of fewer than `least` pixels, or of one that other parts hide but for so many, nothing reads but
    noise. It takes the tone around it. tones: the ones that do, the brightest first (an eye or a tooth is small, and meant).
    Lines stay, and so does what was put down pixel by pixel."""
    top = {}
    for part, ink, mk in layers:
        x0, y0, x1, y1 = mk.getbbox() or (0, 0, 0, 0)
        tone, seen, own, kept = ink.load(), mk.load(), part.mask.load(), part.kept.load()
        for q in ((x, y) for y in range(y0, y1) for x in range(x0, x1) if seen[x, y]):
            top[q] = chr(tone[q]), ink, bool(own[q]) and not kept[q], bool(kept[q])
    by, order = {}, {}
    for q, it in top.items():
        by.setdefault(it[0], set()).add(q)
        order[q] = len(order)
    for ch in tones:
        for patch in patches(sorted(by.get(ch, ()), key=order.get), AROUND):     # always in the same order: of two specks side by side the first one takes the other's tone
            if len(patch) >= least or not all(top[q][2] for q in patch):
                continue
            rim = [(top[x, y][1] is top[n][1] and top[n][2], *top[n][::3]) for x, y in patch for n in ((x + i, y + j) for i, j in SIDES)
                   if n in top and n not in patch]
            near = [c for own, c, _ in rim if own and c in tones]
            if not near and len(patch) < 3:         # (with only lines around it, a bigger bit is a tuft or a tip: painted like
                near = [c for _, c, mark in rim if c in 'oO' or c in tones and not mark]    # them, it was a black blot; and a
                                                    # claw is no tone to take: between two of them they ran into one dash)
            if near:
                best = max(sorted(set(near)), key=near.count)
                by[ch].difference_update(patch)
                by.setdefault(best, set()).update(patch)
                for q in patch:
                    top[q][1].putpixel(q, ord(best))
                    top[q] = best, *top[q][1:]


def colour(ink, mk, pal):
    """A layer's ink as an image, in the palette's colours."""
    lut = [pal.get(chr(v), (255, 0, 255)) for v in range(256)]
    rgb = [ink.point([c[k] for c in lut]) for k in range(3)]
    return Image.composite(Image.merge('RGBA', rgb + [Image.new('L', ink.size, 255)]), Image.new('RGBA', ink.size), mk)


def flat(layers, pal):
    """The whole drawing as one image."""
    top, solid = (Image.new('L', layers[0][1].size) for _ in range(2))
    for _, ink, mk in layers:
        top.paste(ink, (0, 0), mk)
        solid = ImageChops.lighter(solid, mk)
    return colour(top, solid, pal)
