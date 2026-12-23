"""How the Thornmother is drawn: what all the views share. The canes of her thorns are curves in space, so they hold together from
every side; the gown of roots stands still and is the same from everywhere; head and mantle are drawn by hand for each view."""
import math

from lib.pen import AROUND, Canvas, Part, compose, curve, flat, patches, points, ribbon, shorter

from .palette import DARK, FAR, PAL
from .skeleton import DEPTH, HEAD, clamp, mix, near

K = 2 / 3                                           # pixels to a unit: her skeleton, poses and shapes are measured in units
W, H, CX, GY = 134, 134, 67, 106                    # the cell in pixels, her middle and the ground row under her
TAU = 2 * math.pi


class Paper(Canvas):
    """Takes her measures to pixels. Every line on it is still one pixel wide: she is drawn smaller, never shrunk."""

    def xy(self, x, z):
        return self.cx + x * K, self.gy - z * K


def canvas():
    return Paper(W, H, CX, GY)


def stamp(p, rows, x, z, left=None, up=None):
    """Pixels placed by hand, their middle at (x, z), or the one so far from their left side and their top."""
    left, up = len(rows[0]) // 2 if left is None else left, len(rows) // 2 if up is None else up
    return p.stamp(rows, (near(x * K) - left) / K, (near(z * K) + up) / K)


def inked(mask):
    """Its pixels."""
    x0, y0, x1, y1 = mask.getbbox() or (0, 0, 0, 0)
    px = mask.load()
    return [(x, y) for y in range(y0, y1) for x in range(x0, x1) if px[x, y]]


def whole(p):
    """In one piece: a tip thinner than a pixel leaves crumbs behind."""
    for crumb in patches(inked(p.mask), AROUND)[1:]:
        for q in crumb:
            p.mask.putpixel(q, 0)
    return p


def outline(text, sym=False, move=None, flip=False):
    """The line through the points of a drawing. sym: drawn as its right half, and mirrored; move: {tag: what carries it}."""
    pts = points(text)
    if sym:
        pts = pts + [(-x, z, c, t) for x, z, c, t in reversed(pts) if abs(x) > .01]
    if flip:
        pts = [(-x, z, c, t) for x, z, c, t in pts]
    if move:
        pts = [(*move[t](x, z), c, t) for x, z, c, t in pts]
    return curve(pts)


# ---- the gown: roots spread over the ground, drawn as its right half
GOWN = '''0,43 6,42.6 8.4,38 9,33 11,26 15,18.6 21,12.4 28,9 36,8.4! 30,5.4 34,2.6 44,1.4! 36,-1.4 27,-1.6 29,-5 37,-10! 27,-8.6 20,-6.4
 18.6,-10 21,-16! 13.4,-12.4 9,-9 5,-11.4 3,-16.6 0,-18'''
# the trunk of her, from the waist to the neck: half as wide as it is seen from the front, and from the side
TRUNK = [(34, 8.6, 7.6), (38, 7.7, 7.1), (45, 8, 7.4), (52, 10, 8.6), (58, 11.6, 8.4), (62.6, 10.4, 6.4), (66, 5, 4.6), (71, 4, 4.4)]
# her bark: strands that run from her breast through her waist to the tips of her roots, so that trunk and gown are one, lit from
# the left. Each: its tone; where it lies on her trunk and how wide it is, in shares of half her width (None: it starts below);
# then its way down the gown: (x, z, how wide)
BARK = [
    # the three great ones: on her lit side, before her, and in her shade
    ('c', (-.66, .74), '-9.4,26,9 -14,17,11 -20,9,14 -27,3,13 -34,-1,9'), ('c', (0, .5), '0,26,5 0,14,8 0,2,13 0,-8,12 0,-16,5'),
    # the shade where they part, down to the gaps between the roots
    ('b', (-.31, .17), '-3.6,28,1.7 -5.4,18,2 -9,8,2.6 -14,0,3.4 -20,-6.6,3.6'), ('a', (.31, .19), '3.6,28,1.8 5.4,18,2.2 9,8,3 14,0,4 20,-6.6,4'),
    ('a', None, '-9.6,25,1 -13.6,17,2 -20,10,2.6 -30,5.2,2.8'), ('a', None, '-7.4,21,1 -11.6,11.6,2 -18,3.6,2.8 -27,-1.8,3.4'),
    ('a', None, '9.6,25,1.4 13.6,17,2.4 20,10,3 30,5.2,3'), ('a', None, '7.4,21,1.2 11.6,11.6,2.2 18,3.6,3 27,-1.8,3.4'),
    ('b', None, '-2,14,1 -4,4,2 -6.6,-4,2.6 -9,-9.4,3'), ('a', None, '2.4,14,1.2 4.4,4,2.2 6.8,-4,2.8 9,-9.4,3'),
    ('a', (.9, .3), '9,26,1.6 13.6,20.6,1.6 20,14.4,1.4'),
    # the light along each, on its upper left
    ('d', (-.72, .4), '-8,29,3 -10.6,23,2.8 -15.6,15.6,2.6 -22,11.2,2 -33,8.6,1'), ('d', (-.13, .24), '-1.2,26,2 -1.2,14,2.4 -1.6,2,2.6 -1.6,-8,2.4 -.8,-15,1.4'),
    ('d', None, '-9.6,19,1.4 -14.4,11,2.4 -21,5.6,2.6 -31,2.8,2 -40,1.6,1'), ('d', None, '-9.4,8,1.2 -14.6,1.4,2 -22,-3.6,2.2 -34,-9,1'),
    ('d', None, '-5.4,2,1.2 -9.4,-4,2 -14.6,-9.6,2 -19.6,-14.6,1'),
    ('c', (.47, .2), '5.4,27,1.8 8,17,2.2 12.4,9,2.4 18.6,4.8,2.2 28,2.4,2 40,1.6,1'), ('c', None, '9,24,1.2 13,18.6,1.8 19,12.8,2 26,9.8,1.6 33,8.6,1'),
    ('c', None, '9.6,5.4,1.2 14.6,.6,2 22,-3.8,2.2 34,-9,1'), ('c', None, '4.6,1,1.2 8,-4.4,2 13,-9.4,2 18.6,-14.4,1'),
    ('e', None, '-12,20.6,1 -15.4,16.6,1.7 -20,12.8,1'), ('e', None, '-15,10.6,1 -19.6,7,1.6 -25,5,1')]


def bark(p, v, pose):
    """The strands, on a part of her: the ones that cross from the trunk to the gown are the same line on both."""
    trunk_ = [(v.at(*pose.body(0, 0, z)), math.hypot(front * v.s, side * v.c)) for z, front, side in TRUNK[::-1]]
    mid = [q for q, _ in trunk_]
    for ch, on, way in BARK:
        pts, w = [], []
        for i, (x, z) in enumerate(mid if on else ()):
            a, b = mid[max(0, i - 1)], mid[min(len(mid) - 1, i + 1)]
            d, half = math.dist(a, b) or 1, trunk_[i][1]
            pts.append((x + (a[1] - b[1]) / d * on[0] * half, z - (a[0] - b[0]) / d * on[0] * half))
            w.append(on[1] * half)
        for q in way.split():
            x, z, wide = map(float, q.split(','))
            pts.append((x, z))
            w.append(wide)
        p.tone(ribbon(pts, w), ch)


def gown(cv, v, pose):
    p = Part(cv, 'gown')
    p.fill(outline(GOWN, True), 'b')
    bark(p, v, pose)
    return p.tidy()


def trunk(cv, v, pose):
    p = Part(cv, 'trunk', soft=cv.mask([(-12, 30), (12, 30), (12, 41), (-12, 41)]))
    p.fill(ribbon([v.at(*pose.body(0, 0, z)) for z, _, _ in TRUNK], [2 * math.hypot(front * v.s, side * v.c) for _, front, side in TRUNK]), 'b')
    bark(p, v, pose)
    if v.near(1, 0) > -.5:
        shine(p, v, pose)
    return p.tidy()


# ---- the thorns. A cane: the way it grows from her in degrees to her right (0 ahead, 180 behind), how far out and how high
# its root is, how steeply it sets off, how far it bends over on its way, its length, its width, its place in the sway
CANES = [(46, 6, 83, 56, -196, 48, 5.8, 2.4), (-50, 6, 83, 50, -190, 54, 5.8, 5.0), (90, 8, 80, 46, -170, 80, 6.6, 3.1),
         (-88, 8, 80, 52, -176, 76, 6.6, 5.2), (130, 6, 83, 66, -196, 68, 7, 4.0), (-126, 6, 83, 60, -190, 74, 7, 1.2),
         (172, 5, 83, 60, -184, 78, 7, 0.0), (-164, 6, 81, 44, -166, 70, 6.4, 2.1)]
# the veil: they turn down at once and hang round her back, open in front. (The last number: how far round her it drifts, so that
# they cross each other)
VEIL = [(64, 10, 87, 20, -112, 50, 5.6, .6, 6), (-64, 10, 87, 20, -112, 57, 5.6, 2.9, -8), (90, 11, 88, 18, -110, 73, 6.4, 1.5, -14),
        (-90, 11, 88, 18, -110, 62, 6.4, 3.9, 12), (114, 11, 88, 18, -108, 55, 6.4, 4.6, 16), (-120, 11, 88, 18, -108, 76, 6.4, .2, 14),
        (142, 11, 88, 18, -108, 78, 6.4, 5.5, 18), (-146, 11, 88, 18, -108, 58, 6.4, 2.2, -18), (174, 11, 88, 18, -108, 66, 6.6, 3.3, -16)]
THORNS = (.22, .4, .55, .69, .82)
STEPS = 14
FLOOR = 2                                           # what hangs that low lies on the ground


def cane_line(v, pose, cane, veil=False):
    """A cane's points as they are seen, how wide it is at each, and how near to us it lies."""
    az, out, high, up, bend, long, wide, beat, *drift = cane
    drift = drift[0] if drift else 0
    side = 1 if az > 0 else -1
    sway = math.sin(TAU * pose.flow - beat)
    if veil:
        up += 30 * pose.bristle + 2 * sway
        bend = bend * (1 - .34 * pose.bristle) + 5 * math.sin(TAU * pose.flow - beat - 1.1)
    else:
        up += (62 - up) * .3 * pose.bristle - 30 * pose.wilt + 3.5 * sway
        bend = bend * (1 - .44 * pose.bristle + .06 * pose.wilt) + 9 * math.sin(TAU * pose.flow - beat - 1.1)
    long *= 1 - .08 * min(1, pose.bristle)
    level = min(high, HEAD + 4)
    end_on = not veil and abs(math.cos(math.radians(az)) * v.c + math.sin(math.radians(az)) * v.s) < .3
    a, k, rho, z = math.radians(up), math.radians(bend) / STEPS, out, high
    pts, w, depth = [], [], 0
    for i in range(STEPS + 1):
        t = i / STEPS
        by = pose.past(pose.late * t)                    # it follows the way her body went, its tip last
        f0, r0, z0 = by.body(0, 0, level)
        turn = math.radians(az + by.twist * .8 + drift * t * t)
        f, r = f0 + rho * math.cos(turn), r0 + rho * math.sin(turn)
        over = z0 + z - level
        pts.append(v.at(f, r, max(FLOOR, over)))
        depth += v.near(f, r)
        w.append(wide * (.86 + .14 * min(1, t * 5) if t < .2 else (1 - (t - .2) / .8) ** .8 * .94 + .06))
        if over + math.sin(a) * long / STEPS < FLOOR:           # it lies down on the ground, away from her
            rho, z = rho + .7 * long / STEPS, FLOOR + level - z0
        else:
            rho, z = rho + math.cos(a) * long / STEPS, z + math.sin(a) * long / STEPS
        a += k * (max(0, 2.6 - 4.2 * t) if veil else .5 + t)
    if end_on:                                      # it points at us or away: seen so it only stands up, and ends where it turns down
        top = max(4, max(range(STEPS + 1), key=lambda i: pts[i][1]))
        pts = shorter(pts, top / STEPS)
        w = [wide * (.94 - .16 * i / STEPS) * (1 - i / STEPS) ** .7 for i in range(STEPS + 1)]
    return pts, w, depth / (STEPS + 1), side, az


def thorn(p, a, b, side, size):
    """A thorn on a cane between the points a and b, on one side of it, its tip a little back towards the root."""
    d = math.dist(a, b) or 1
    ux, uz = (b[0] - a[0]) / d, (b[1] - a[1]) / d
    nx, nz = -uz * side, ux * side
    x, z = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    foot = size * .46
    p.fill([(x - ux * foot, z - uz * foot), (x + nx * size + ux * size * .3, z + nz * size + uz * size * .3), (x + ux * foot, z + uz * foot)], '3')
    p.tone([(x - ux * foot * .2 + nx * size * .45, z - uz * foot * .2 + nz * size * .45),
            (x + nx * size + ux * size * .3, z + nz * size + uz * size * .3), (x + ux * foot + nx * size * .3, z + uz * foot + nz * size * .3)], '5')


def cane(cv, name, line, far=False, spikes=THORNS, size=4.6):
    pts, w = line[:2]
    p = Part(cv, name, edge='O')
    long = math.dist(pts[0], pts[-1])
    for i, t in enumerate(spikes if long > 16 else spikes[1:4:2]):
        k = int(t * STEPS)
        thorn(p, pts[k], pts[k + 1], 1 if i % 2 else -1, w[k] / 2 + size)
    p.fill(ribbon(pts, w), '2')
    p.tone(ribbon(pts, [q * .5 for q in w], 1, .16 * w[3] * (1 if pts[-1][0] < pts[0][0] else -1) * -1), '3')
    p.tone(ribbon(shorter(pts, .8), [q * .24 for q in w], 1, .24 * w[3] * (1 if pts[-1][0] < pts[0][0] else -1) * -1), '4')
    whole(p.tidy())
    return p.remap(FAR) if far else p


def veil(cv, v, pose, near_us, bare=()):
    """The half of the veil that hangs on our side of her, or on the other one: the dark it is full of, more strands in its depth,
    and those in front. bare: the ones left out in this view, or they would hang over her face."""
    lines = [q for q in (cane_line(v, pose, c, True) for c in sorted(VEIL, key=lambda c: c[0] % 360) if c[0] not in bare)
             if (q[2] > 0) == near_us]
    round_her = list(lines)
    if not lines:
        return []
    lines.sort(key=lambda q: q[2])
    dark = Part(cv, 'veil', edge='O')
    beside = [(a, b) for a, b in zip(round_her, round_her[1:]) if (b[4] - a[4]) % 360 < 60]     # (she is open in front)
    for a, b in beside:                                                 # from strand to strand, as far down as each hangs
        dark.fill(a[0][:STEPS - 2] + b[0][:STEPS - 2][::-1], '1')
    for k, (a, b) in enumerate(beside):
        deep = [mix(p, q, .5 + (.2 - .025 * i) * (-1) ** k) for i, (p, q) in enumerate(zip(a[0], b[0]))][:STEPS - 1]
        dark.tone(ribbon(deep, [4.4 * (1 - .06 * i) for i in range(len(deep))]), '2')
        dark.tone(ribbon(deep[2:-2], [1.3] * (len(deep) - 4), 1, .9), '3')
    return [dark] + [cane(cv, 'strand', q, spikes=(.5, .74), size=3.6) for q in lines]


# ---- arms: branches that pale towards the hands, and hands of four long thorny fingers. The bark of her sleeves runs out over her
# forearms in points: (its tone, how far towards the light, how far down the forearm, how wide)
SLEEVE = [('c', 0, .42, 3.4), ('b', -1.7, 1.1, 2.4), ('d', 1.5, .9, 2.4)]
LIGHT = (-.8, .6)                                   # it falls from the upper left, on every part of her


def lit(pts, by):
    """A line pushed to its side towards the light, whichever way it runs (by less than 0: into its shade)."""
    out = []
    for i, (x, z) in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
        d = math.dist(a, b) or 1
        nx, nz = (a[1] - b[1]) / d, (b[0] - a[0]) / d
        far = by * clamp(1.5 * (nx * LIGHT[0] + nz * LIGHT[1]), -1, 1)
        out.append((x + nx * far, z + nz * far))
    return out


def arm(cv, v, pose, side, far=False, claws=1.0):
    s, e, w = (v.at(*q) for q in pose.arm(side))
    name = f'{"right" if side > 0 else "left"} arm'
    p = Part(cv, name)
    pts = [s, mix(s, e, .5), e, mix(e, w, .5), w]
    p.fill(ribbon(pts, [7, 6.2, 5.6, 4.8, 4.4]), 'c')
    p.tone(ribbon(pts[2:], [5.6, 4.8, 4.4]), 'g')
    p.tone(ribbon(lit(pts[:3], -2.2), [2.6, 2.4, 2.2]), 'b')
    p.tone(ribbon(lit(pts, 1.4), [3, 2.6, 2.4, 2, 2]), 'd')
    p.tone(ribbon(lit(pts[2:], .9), [2.6, 2.2, 2.2]), 'h')
    for ch, off, far_, wide in SLEEVE:
        p.tone(ribbon(lit([mix(e, w, far_ * i / 4 - .1) for i in range(5)], off), [wide * (1 - .2 * i) for i in range(5)]), ch)
    hand(p, v, pose, side, e, w, claws)
    p.tidy()
    return p.remap(FAR) if far else p


FIST = ['.iih.', 'iihhg', 'hghgg', '.hgf.']


def hand(p, v, pose, side, e, w, claws):
    if side > 0 and pose.whip:                          # it is shut round the whip
        return stamp(p, FIST, *w)
    k = 0 if side > 0 else 1
    way = math.degrees(math.atan2(w[1] - e[1], w[0] - e[0]))
    way += 60 * pose.reach[k] * (1 if w[0] >= e[0] else -1)                 # up, whichever way it points
    spread = 16 + 26 * pose.splay[k]
    ends = []
    for i, (off, long) in enumerate(((-1.5, 8), (-.5, 11), (.5, 11.4), (1.5, 9))):
        a, long = math.radians(way + off * spread), long * claws
        b = math.radians(way + off * spread * .4)
        m = w[0] + math.cos(a) * long * .5, w[1] + math.sin(a) * long * .5
        t = m[0] + math.cos(b) * long * .5, m[1] + math.sin(b) * long * .5
        ends.append((m, t))
        p.fill(ribbon([w, m, t], [3.2, 2.8, 1.2]), 'h')
    p.fill(ribbon([mix(e, w, .92), (w[0] + 2.4 * math.cos(math.radians(way)), w[1] + 2.4 * math.sin(math.radians(way)))], [5, 5.6]), 'h')
    for m, t in ends[1:3]:
        p.tone(ribbon([w, m, t], [1.6, 1.2, .8]), 'i')


# ---- light

def heart(cv, v, pose):
    """The last of the oak's light."""
    x, z = v.at(*pose.light())
    p = Part(cv, 'light', edge=None, crease=False)
    n = clamp(round(2 + 1.7 * pose.heart), 3, 4)
    return stamp(p, {3: ['.s.', 'stt', 'tut', '.t.'], 4: ['.tt.', 'tuut', 'tuwt', '.tt.']}[n], x, z)


GLOW = (9.4, {'a': 'b', 'b': 'q', 'c': 'q', 'd': 'r', 'e': 'r'}), (6.4, {'b': 'q', 'q': 'r', 'r': 's'}), (3.6, {'q': 'r', 'r': 's'})


def shine(p, v, pose):
    """The light on what is round it: it warms the bark, ring by ring, and the strands show through it."""
    f, r, z = pose.light()
    x, z = v.at(f - 2, r, z)
    for r, warm in GLOW:
        r *= min(pose.heart, 1.1)                       # (wider than she is, it would be cut off at her sides)
        near_it = p.cv.mask([(x + r * math.cos(TAU * i / 24), z + r * math.sin(TAU * i / 24)) for i in range(24)])
        p.ink.paste(p.ink.point([ord(warm.get(chr(c), chr(c))) if c else 0 for c in range(256)]), (0, 0), near_it)
    return p


DROP = {1: ['t', 'u'], 2: ['.t', 'tu', 'tt'], 3: ['.t.', '.t.', 'tut', 'tuw', '.tt']}


def tears(cv, v, pose):
    """Her tears: amber, as an oak's are."""
    p = Part(cv, 'tears', edge=None, crease=False)
    for at, big in pose.drops:
        x, z = v.at(*at)
        stamp(p, DROP[big], x, z)
    return p


# ---- the lash
def through(pts, n):
    """n + 1 points along the smooth line through these."""
    line = curve([(*q, False) for q in pts], closed=False)
    run = [0]
    for a, b in zip(line, line[1:]):
        run.append(run[-1] + math.dist(a, b))
    out, k = [], 0
    for i in range(n + 1):
        s = run[-1] * i / n
        while k < len(line) - 2 and run[k + 1] < s:
            k += 1
        out.append(mix(tuple(line[k]), tuple(line[k + 1]), clamp((s - run[k]) / ((run[k + 1] - run[k]) or 1), 0, 1)))
    return out


GROUND = .5                                         # the whip lands on the game's ground, which is seen from higher up than she is


def flung(v, path):
    """A path that begins at her hand and ends on that ground."""
    return [v.at(*q, DEPTH + (GROUND - DEPTH) * i / (len(path) - 1)) for i, q in enumerate(path)]


LASH = 24                                           # its line in so many steps


def whip(cv, v, pose, split=False):
    """The whip that grew out of her palm: thin, and paler than her hair, or it is lost in it; its tip burns, so that the eye can
    follow it. split: what of it lies beyond her, and what on our side."""
    at = [pose.hand(1), *pose.whip]
    flat_ = flung(v, at)
    pts = through(flat_, LASH)
    w = [5.4 - 2.8 * i / LASH for i in range(LASH + 1)]
    cut = 0
    if split:                                           # up to its first point that is nearer than she is
        first = next((i for i, (f, r, _) in enumerate(at) if v.near(f, r) >= 0), len(at) - 1)
        run = [math.dist(a, b) for a, b in zip(flat_, flat_[1:])]
        cut = round(LASH * sum(run[:first]) / sum(run))
    return [whipped(cv, pts[a:b + 1], w[a:b + 1], a, b == LASH) if b - a > 1 else None for a, b in ((0, cut), (cut, LASH))]


def whipped(cv, pts, w, a, tip):
    p = Part(cv, 'whip')
    for i in range(3, LASH - 2, 3):
        if a <= i < a + len(pts) - 1:
            q = pts[i - a], pts[i - a + 1]
            thorn(p, *q, 1 if i % 2 else -1, w[i - a] / 2 + 3)
    p.fill(ribbon(pts, w), '4')
    p.mask.paste(255, (0, 0), whole(Part(cv, '').fill(ribbon(pts, [max(2.6, q) for q in w]), '4')).mask)
    p.ink.paste(p.ink.point([ord('4') if not c else c for c in range(256)]), (0, 0))
    p.tone(ribbon(lit(pts, -1.3), [q * .5 for q in w]), '3')
    p.tone(ribbon(lit(pts, .9), [q * .46 for q in w]), '5')
    p.tone(ribbon(lit(shorter(pts, .7), 1.1), [q * .26 for q in w]), '6')
    whole(p.tidy())
    return stamp(p, SPARK[4], *pts[-1]) if tip else p


def fist(cv, v, pose):
    """Her hand once more, over the whip that hangs down before her arm."""
    return stamp(Part(cv, 'fist'), FIST, *v.at(*pose.hand(1)))


def inward(pts):
    """The side of a bow on which its middle lies: 1 left of its way, -1 right."""
    (a, b), (c, d_), (e, f) = pts[0], pts[len(pts) // 2], pts[-1]
    return 1 if (c - a) * (f - b) - (d_ - b) * (e - a) > 0 else -1


def swoosh(p, pts, wide):
    """What the tip of the whip leaves in the air: a bow that swells and closes on the tip, bright along the way it went."""
    n, side = len(pts) - 1, inward(pts)
    for ch, k, a in (('3', 1, 4), ('4', .66, 5), ('5', .36, 7), ('6', .18, 9)):
        run, line, w = pts[a:], [], []
        for i, (x, z) in enumerate(run):
            u, t = run[max(0, i - 1)], run[min(len(run) - 1, i + 1)]
            w.append(k * wide * math.sin(math.pi * ((a + i) / n * .93) ** 1.8) * min(1, i / 4 + .2))
            far = side * w[-1] / 2 / (math.dist(u, t) or 1)             # its outer edge is the tip's way
            line.append((x - (t[1] - u[1]) * far, z + (t[0] - u[0]) * far))
        one = whole(Part(p.cv, '').fill(ribbon(line, [max(.8, q) for q in w]), ch))
        p.mask.paste(255, (0, 0), one.mask)
        p.ink.paste(ord(ch), (0, 0), one.mask)


def smears(cv, v, pose, near_us):
    """What goes too fast to be seen, on our side of her or on the other: its path, wide where it is now and thin where it came
    from."""
    p = Part(cv, 'smear', edge=None, crease=False)
    for path, wide, *tones in pose.sweeps:
        if (sum(v.near(f, r) for f, r, _ in path) > 0) != near_us:
            continue
        if not tones:
            swoosh(p, through([v.at(*q, GROUND) for q in path], 20), wide)
            continue
        pts = through([v.at(*q) for q in path], 12)
        for i, ch in enumerate(tones[0]):
            q = shorter(pts[::-1], 1 - .24 * i)
            one = Part(cv, 'smear')
            one.fill(ribbon(q, [max(.8, wide * (1 - .32 * i) * (1 - k / 12) ** .8) for k in range(len(q))]), ch)
            p.mask.paste(255, (0, 0), whole(one).mask)
            p.ink.paste(ord(ch), (0, 0), one.mask)
    return p


CRACKS = {1: ['.....t.....', '.....u.....', '..s..u..s..', '...t.w.t...', '....twt....', 'tuuwwwwwuut', '....twt....', '...t.w.t...', '..s..u..s..',
              '.....u.....', '.....t.....'],
          2: ['.....t......', '.........ss.', '.s..........', '..s......tt.', '......u..t..', '.......t....', 'tt..........', '.........s.s']}


def crack(cv, v, pose):
    """The whip's tip as it cracks, and the splinters that fly from there."""
    which, at = pose.crack
    return stamp(Part(cv, 'crack', edge=None, crease=False), CRACKS[which], *v.at(*at, GROUND))


# where the sparks sit in the tangle: (the cane, or the strand from 100 on, how far along it), and its place in the glow's beat
SPARKS = [(2, .5, 0.0), (3, .6, 2.2), (4, .44, 4.4), (5, .56, 1.1), (6, .5, 3.6), (0, .5, 5.4), (102, .62, .7), (105, .55, 2.9), (106, .4, 5.0),
          (108, .7, 1.9), (107, .56, 4.0), (103, .74, 3.2)]
SPARK = [['s'], ['t'], ['.s.', 'sts', '.s.'], ['.s.', 'sts', '.s.'], ['.t.', 'tut', '.t.']]


def sparks(cv, v, pose, lines):
    """The amber among her thorns: what is left of the oak. lines: those that it may sit on, by their number."""
    p = Part(cv, 'sparks', edge=None, crease=False)
    for k, t, beat in SPARKS:
        if k in lines:
            x, z = lines[k][0][round(t * STEPS)]
            rows = SPARK[clamp(round(4 * pose.glow + 1.3 * math.sin(TAU * pose.flow - beat) + .4), 0, 4)]
            stamp(p, rows, x, z)
    return p


def layers(draw, pose):
    return compose([p for p in draw(pose) if p], DARK, least=((5, '6hgi5e4d3c2b1a'),))


def ink(draw, pose):
    return flat(layers(draw, pose), PAL)

