"""How the Lost Caravan is drawn. All that is hard on it, the wheels, the bed, the bows with their canvas, is a solid laid out once
(lib/plate.py) and inked at the sprite's own size from all eight sides, so a patch or a strap sits right in every view and the light always
falls from the upper left. What hangs, reaches or tears is the pen's (lib/pen.py), from places on those solids."""
import math

from PIL import Image

from handdrawn.pip.drawing import tube
from handdrawn.sentinel.drawing import spot
from lib.pen import Canvas, Part, both, compose, curve, flat, minus, ribbon
from lib.plate import LIGHT, Frame, cross, dot, look, step, turned, unit

from .palette import DARK, PAL
from .skeleton import BIG, BIG_TURN, BOWS, DEPTH, FRONT, HEM, REAR, SMALL, SMALL_TURN, TAU, TRACK, clamp, joint, mix, near

W, H, CX, GY = 172, 156, 86, 118
SIDES = {1: 'right', -1: 'left'}


def canvas():
    return Canvas(W, H, CX, GY)


def lay(p, seen, paint, crease=True):
    """Puts a solid on a part, in the tones that `paint` gives each bit it sees (None: there is a hole); where it lies on what the part has
    already, a line runs round it."""
    cv, px = p.cv, {}
    for (x, y), s in seen.items():
        q = cv.cx + x, cv.gy - 1 - y
        if 0 <= q[0] < cv.w and 0 <= q[1] < cv.h and (ch := paint(s)):
            px[q] = ch
    if crease and px:
        for x, y in {(x + i, y + j) for x, y in px for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))} - set(px):
            if 0 <= x < cv.w and 0 <= y < cv.h and p.mask.getpixel((x, y)):
                c = chr(p.ink.getpixel((x, y)))
                p.ink.putpixel((x, y), ord(DARK.get(c, c)))
    for q, ch in px.items():
        p.ink.putpixel(q, ord(ch))
        p.mask.putpixel(q, 255)
    return p


def shown(v, pose, q):
    """Where a point of it shows, with the whole of it on whole pixels."""
    x, z = v.at(*q)
    a, b = spot(v, pose.at)
    return x + a, z + b


def facing(v, frame, f=1, r=0):
    """How far a side of it looks at us, 1 to -1."""
    w = frame.way(f, r, 0)
    return v.near(w[0], w[1])


# ---- the wheels
def wheel(cv, v, pose, side, front):
    name = f'{SIDES[side]} {"front" if front else "back"} wheel'
    R, n, by = (SMALL, 6, SMALL_TURN) if front else (BIG, 8, BIG_TURN)
    c = pose.chassis().turned((FRONT if front else REAR, side * TRACK, R), yaw=pose.steer if front else 0)
    return disc(cv, v, pose, name, Frame(c.o, c.f, tuple(-q for q in c.u), c.r), R, n, pose.spin * by, pose.blur)


def disc(cv, v, pose, name, w, R, n, turn, blur=0):
    """A spoked wheel: felloes of wood in an iron tyre, n spokes, a hub. Behind them it is dark."""
    p = Part(cv, name)

    def paint(s):
        if not s.cap:
            return 'kl'[step(s.light, .25)]
        far = math.hypot(s.p[0], s.p[1])
        way = tuple(s.p[0] * a + s.p[1] * b for a, b in zip(w.f, w.r))
        lit = (LIGHT[0] * (way[0] * v.c + way[1] * v.s) + LIGHT[1] * way[2]) / (far or 1)
        if far > R - 1.3:
            return 'klm'[step(lit, .1, .74)]
        if far > R - 3:
            return 'hij'[step(lit, -.35, .35)]
        if far < 2.3:
            return 'l' if far < 1.1 else 'j'
        a = (s.a - turn) % (360 / n)
        a = min(a, 360 / n - a)
        if blur:
            return 'gh1'[int((s.a - turn * 2.3) % 72 // 24)] if far > 4 else 'h'
        if far * math.sin(math.radians(a)) < .85:
            return 'ij'[step(lit, 0)]
        return '1'
    lay(p, look(v, w, turned((-1.5, R), (1.5, R), n=40), DEPTH, spot(v, pose.at), hard=True), paint)
    return p


# ---- the bed: a boat's, higher at both its ends
STATIONS = -31, -28, -20, -10, 0, 9, 18, 25, 29
SIGN = {2: ['BCCCCCCCCCCCB', 'CCEECCEECCEEC', 'CECCEECCEECCC', 'BCCCCCCCCCCCB'], 1: ['BCCCCCCCB', 'CEECCEECC', 'CCCEECCEC', 'BCCCCCCCB']}


def bed_at(f, x, q):
    """A place on it: so far along, x from its middle to its side (1 its right), q from its floor to its rail."""
    k = (f / 30) ** 2
    return f * (.95 + .08 * q), x * (9.4 + 2.9 * q), 13 + 4.4 * k + (9.4 - 1.0 * k) * q


SECTION = (0, 1), (-1, 1), (-1, .5), (-1, 0), (0, 0), (1, 0), (1, .5), (1, 1)        # round it, from its top over its left


def bed(cv, v, pose):
    p, b = Part(cv, 'bed'), pose.bed()
    rings = [[(x, q, f) for x, q in SECTION] for f in STATIONS]
    placed = [[b(*bed_at(f, x, q)) for x, q in SECTION] for f in STATIONS]

    def paint(s):
        x, q, f = s.p
        if s.n[2] > .9 and q > .9:
            return '1'                                  # into it
        if q > .84:
            return 'hij'[step(s.light, 0, .5)]
        side = abs(x) > .97 and not s.cap
        if (side and min(abs(f - e) for e in (-25, -1, 23)) < 1) or (s.cap and abs(abs(x) - .7) < .1):
            return 'klm'[step(s.light, .1, .7)]
        return 'g' if (q * 3) % 1 < .2 else 'ghi'[step(s.light, -.1, .42)]
    lay(p, look(v, b, rings, DEPTH, spot(v, pose.at), hard=True, placed=placed), paint)
    for side in (1, -1):
        k = facing(v, b, 0, side)
        if k > .5:
            rows = SIGN[2 if k > .9 else 1]
            x, z = shown(v, pose, b(*bed_at(-12.6, side, .56)))
            p.stamp(rows, near(x) - len(rows[0]) // 2, near(z) + 2, clip=True)
    k = facing(v, b, -1)
    if k > .5:
        rows = SIGN[2 if k > .9 else 1]
        x, z = shown(v, pose, b(*bed_at(-31, 0, .5)))
        p.stamp(rows, near(x) - len(rows[0]) // 2, near(z) + 2, clip=True)
    return p


def under(cv, v, pose):
    """Its axles, and the pole between them."""
    p, c = Part(cv, 'axles'), pose.chassis()
    for f, z in ((REAR, BIG), (FRONT, SMALL)):
        rings, placed = tube([c(f, r, z) for r in (-13, 0, 13)], [1.7, 1.7, 1.7], 8)
        lay(p, look(v, c, rings, DEPTH, spot(v, pose.at), placed=placed), lambda s: 'gh'[step(s.light, .3)])
    rings, placed = tube([c(REAR, 0, BIG), c(FRONT, 0, SMALL + 2)], [1.4, 1.4], 8)
    lay(p, look(v, c, rings, DEPTH, spot(v, pose.at), placed=placed), lambda s: 'gh'[step(s.light, .3)])
    return p


# ---- the canvas over its bows. u: from its back (-1) to its mouth (1); a: round it, in degrees, 0 on top, + down its left side
N = 60
ROUND = [360 * i / N for i in range(N)]
ALONG = [-1 + i / 15 for i in range(31)]


def arch(u):
    """Its half width there, where its sides begin, and its top."""
    k = u * u
    return 13.4 + 1.2 * k, 33 + 1.6 * k, 49 + (8.4 if u > 0 else 5.6) * k


def cloth_at(pose, u, a, out=1.0):
    """Where a place on the canvas is, in the wagon's frame. out: 1 the cloth, less: nearer the middle of it."""
    a = a - 360 if a > 180 else a
    k = clamp(u, -1, 1)
    wide, low, top = arch(k)
    A, s, c = abs(a), math.sin(math.radians(a)), math.cos(math.radians(a))
    hem = HEM + 2.6 * k * k + 4.6 * clamp((-.72 - k) / .2, 0, 1)
    if A <= 90:
        x, z = abs(s) ** .84, low + (top - low) * abs(c) ** .9
    elif A <= 122:
        q = (A - 90) / 32
        x, z = 1 - .05 * q, low + (hem - low) * q
    else:
        x, z = .95 * (180 - A) / 58, hem
    bay = math.sin(math.pi * ((k + 1) / 2 * BOWS % 1)) ** 2
    loose = clamp((z - hem) / 9, 0, 1)
    fills = bay * loose * (-1.7 + 3.6 * pose.swell + 1.5 * pose.wave * math.sin(TAU * pose.flow - 5 * k + math.radians(a)))
    push = pose.bulge * loose * max(0, math.sin(5.3 * k + 2.2 * math.radians(a)) * math.cos(3.1 * math.radians(a) - 2 * k)) * 4
    r = -math.copysign(wide * x, a) * out - (fills + push) * s
    z = low + (z - low) * out + (fills + push) * max(0, c)
    high = clamp((z - HEM) / 34, 0, 1.3)
    f = k * (28.6 + 8.8 * high) - pose.lean * high ** 1.6 * (1 - .25 * k)
    if k > .3:                                          # its hood lifts, and hangs down between its eyes
        q = ((k - .3) / .7) ** 2
        f += pose.gape * 3.4 * high * q
        z += pose.gape * 4.2 * high * q
        z -= pose.brow * 6.4 * math.exp(-(a / 24) ** 2) * q * high
        r *= 1 + pose.gape * .1 * q
    if pose.flat:
        z = mix((z, 0, 0), (hem + (z - hem) * .16 + 1.2 * math.sin(9 * k + a * .05), 0, 0), pose.flat)[0]
        r *= 1 + .22 * pose.flat
    return f, r, z


# (the middle of it: along, round; half as long, half as high in degrees; its cloth)
PATCHES = [(.42, -64, .19, 21, 'blue'), (-.36, -30, .12, 12, 'plum'), (-.6, -80, .17, 19, 'blue'), (.06, 62, .18, 21, 'blue'), (-.56, 86, .14, 15, 'plum'), (.62, 74, .1, 14, 'plum'),
           (-.34, 8, .17, 17, 'blue'), (.62, -2, .1, 13, 'plum'), (-.74, 30, .13, 14, 'blue')]
STITCHES = [(e, k) for e in (-.92, .92) for k in (-.5, .5)] + [(k, e) for e in (-.9, .9) for k in (-.6, 0, .6)]
# where it is torn, somebody looks out: (along, round, half as long, half as high)
TEARS = [(-.06, -88, .12, 13), (.4, 100, .1, 11), (-.78, -44, .05, 13)]


def weave(s, pose):
    """The canvas's tone, or that of what is sewn on it."""
    u, a = s.p[2], math.degrees(math.atan2(s.p[1], s.p[0]))
    if u > .955:
        return 'cdef'[step(s.light + .3 * math.cos(math.radians(a * 13)), .05, .5, .86)]
    if u < -1:                                          # gathered up behind, by a cord
        far = math.hypot(s.p[0], s.p[1])
        return '1' if far < .15 else 'r' if far < .24 else 'abcde'[step(s.light + .34 * math.cos(math.radians(a * 11)), .0, .3, .6, .95)]
    for m, b, L, h, cloth in PATCHES:
        du, da = abs(u - m) / L, abs(a - b) / h
        if du < 1 and da < 1:
            if cloth == 'blue':
                return 'AABC'[step(s.light, -.1, .24, .8)] if du > .84 or da > .8 else 'ABCD'[step(s.light, -.1, .24, .8)]
            return 'PQ'[step(s.light, .35)]
    for m, b, L, h in TEARS:
        if ((u - m) / L) ** 2 + abs((a - b) / h) ** 1.4 < 1 + .3 * math.sin(a * .5 + u * 40):
            return '1' if pose.fog else 'PQ'[step(s.light, .35)]          # by day they are mended
    if abs(a) > 116:
        return 'r' if int(u * 40) % 4 else 'a'
    return 'abcdef'[step(s.light, -.16, .16, .44, .74, .955)]


def cloth(cv, v, pose):
    p, b = Part(cv, 'canvas'), pose.bed()
    along = [(u, 1.0) for u in ALONG]
    if True:                                            # its back is drawn together, a shallow dome with a hole in its middle
        along = [(-1.03, .1), (-1.06, .26), (-1.06, .5), (-1.045, .74), (-1.015, .92)] + along
    rings, placed = [], []
    for u, k in along:
        rings.append([(k * math.cos(math.radians(a)), k * math.sin(math.radians(a)), u) for a in ROUND])
        row = []
        for a in ROUND:
            f, r, z = cloth_at(pose, u, a, 1.0)
            if u < -1:
                m = 36 - 12 * pose.flat
                f, r, z = f + 34 * (1 + u) * 1.4, r * k, m + (z - m) * k
            row.append(b(f, r, z))
        placed.append(row)
    seen = look(v, b, rings, DEPTH, spot(v, pose.at), caps=False, placed=placed)
    lay(p, seen, lambda s: weave(s, pose))
    p.tidy(gap=0, passes=1)
    for m, mid, L, h, cloth in PATCHES if not pose.flat else ():        # its stitches: each is one pixel at its own place on the cloth
        for du, da in STITCHES if cloth == 'blue' else ():
            u, a = m + L * du, mid + h * da
            x, z = shown(v, pose, b(*cloth_at(pose, u, a)))
            s = seen.get((near(x), near(z)))
            if s and abs(s.p[2] - u) < .06 and abs((math.degrees(math.atan2(s.p[1], s.p[0])) - a + 180) % 360 - 180) < 9:
                p.dot(near(x) + .5, near(z) + .5, 'E')
    for i, (u, a, _, _) in enumerate(TEARS[:2]):
        x, z = shown(v, pose, b(*cloth_at(pose, u, a)))
        s = seen.get((near(x), near(z)))
        if s and s.near > v.near(*b(*cloth_at(pose, u, a))[:2]) - 2 and facing(v, b, 0, -math.copysign(1, a)) > .6 and pose.peep != i + 1:
            for dx in (-1, 1):
                p.dot(near(x) + dx + .5, near(z) + .5, 'E')
    return p


# ---- its face: the mouth of the hood is dark, and in the dark hang its two lanterns
def rim(pose, a, u=1.0, out=1.0):
    return pose.bed()(*cloth_at(pose, u, a, out))


def opens(v, pose):
    """How far its mouth is turned to us (0 or less: we see none of it)."""
    a, b, c = rim(pose, 0), rim(pose, 88), rim(pose, -88)
    n = cross(tuple(q - p for p, q in zip(a, b)), tuple(q - p for p, q in zip(a, c)))
    n = unit(n)
    if dot(n, pose.bed().f) < 0:
        n = tuple(-q for q in n)
    return v.near(n[0], n[1]) + DEPTH * n[2]


def mouth(cv, v, pose):
    p = Part(cv, 'mouth')
    line = [shown(v, pose, rim(pose, a)) for a in range(-124, 125, 8)]
    p.fill(line, '2')
    deep = [shown(v, pose, rim(pose, a, .5, .94)) for a in range(-124, 125, 8)]
    for u in (.72,):
        for x, z in curve([(*shown(v, pose, rim(pose, a, u, .96)), False) for a in range(-124, 125, 16)], False, 6):
            p.dot(x, z, '3')
    p.tone(deep, 'O')
    return p


def hem(cv, v, pose):
    """The edge of its hood, gathered on a cord."""
    p = Part(cv, 'rim')
    pts = [shown(v, pose, rim(pose, a)) for a in range(-120, 121, 6)]
    p.fill(ribbon(pts, [2.7] * len(pts)), 'd')
    for i, a in enumerate(range(-120, 121, 6)):
        lit = LIGHT[0] * (pts[i][0] - sum(q[0] for q in pts) / len(pts)) / 13 + .5 * math.cos(math.radians(a))
        x, z = pts[i]
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                p.dot(x + dx, z + dz, 'b' if i % 3 == 0 else 'cdef'[step(lit, 0, .45, .8)])
    return p


RAGS = [(-74, 4.4, 5), (-52, 6, 5), (-30, 4.6, 5), (-9, 6.4, 5.4), (13, 4.4, 4.6), (34, 6.4, 5), (57, 5, 5), (78, 4, 4)]


def rags(cv, v, pose):
    """Its edge is torn, and hangs into its mouth like teeth."""
    p = Part(cv, 'rags')
    m = shown(v, pose, rim(pose, 0, 1.0, .1))
    for i, (a, long, wide) in enumerate(RAGS):
        x, z = shown(v, pose, rim(pose, a))
        x1, z1 = shown(v, pose, rim(pose, a - 9))
        x2, z2 = shown(v, pose, rim(pose, a + 9))
        in_ = unit((m[0] - x, m[1] - z - 14, 0))
        long *= 1 + .5 * pose.gape
        sway = .9 * math.sin(TAU * pose.flow + i * 1.7) * (1 + pose.wave)
        tip = x + in_[0] * long * .7 + sway, z - long
        p.fill([(x1, z1 + .6), (x2, z2 + .6), tip], 'd')
        p.tone([(x, z + .6), (x2, z2 + .6), tip], 'c')
    return p


EYES = {.5: ['...l...', '..klk..', '.kkkkk.', '.kkkkk.', '.vvwvv.', '..vvv..', '..kkk..'],
        0: ['...l...', '..klk..', '.kkkkk.', '.k121k.', '.k1l1k.', '.k121k.', '..kkk..'],
        1: ['...l...', '..klk..', '.kkkkk.', '.vvwvv.', 'vwwxwwv', 'vwxxxwv', '.vwwwv.', '..kkk..'],
        2: ['...l...', '..klk..', '.vvvvv.', 'vwwwwwv', 'vwxxxwv', 'vxxxxxv', 'vwxxxwv', '.vwwwv.', '..kkk..']}


def eye_at(pose, side):
    """Where its lantern hangs: from the front bow, swinging."""
    b = pose.bed()
    by = pose.past(pose.late)
    lag = (by.up - pose.up) * .12 + pose.swing
    f, r, z = cloth_at(pose, .93, -side * 44)
    return b(f - 1 + lag, side * 7.2, z - 8.2 + .04 * lag * lag)


def lantern(cv, v, pose, side):
    p = Part(cv, f'{SIDES[side]} lantern', edge='o')
    x, z = shown(v, pose, eye_at(pose, side))
    rows = EYES[pose.glow]
    x, z = near(x), near(z)
    p.stamp(rows, x - len(rows[0]) // 2, z + len(rows) // 2)
    return p


# ---- its lower jaw: the board that the driver had his feet on, splintered
def board(cv, v, pose):
    p, b = Part(cv, 'board'), pose.bed()
    down = 2.2 * pose.gape
    rings, placed = [], []
    for f in (28.6, 32.6):
        ring_ = [(0, 1), (-1, 1), (-1, 0), (0, 0), (1, 0), (1, 1)]
        rings.append([(x, q, f) for x, q in ring_])
        placed.append([b(f, x * 11.4, 22.4 + 2.6 * q - down * (f - 28.6) / 4 - .5 * down) for x, q in ring_])
    lay(p, look(v, b, rings, DEPTH, spot(v, pose.at), hard=True, placed=placed), lambda s: 'hij'[step(s.light, .1, .5)])
    return p


# ---- what hangs on its sides
def barrel(cv, v, pose):
    """The merfolk's water, on its left side, in the company's blue."""
    p, b = Part(cv, 'barrel'), pose.bed()
    fr = b.turned((3, -16.4, 11.6))
    rows = turned((0, 4.4), (1.6, 5), (6, 5.7), (10.4, 5), (12, 4.4), n=24)
    lay(p, look(v, fr, rows, DEPTH, spot(v, pose.at)), lambda s: ('B' if math.hypot(s.p[0], s.p[1]) < 3.4 else 'h') if s.cap > 0 else
        'kl'[step(s.light, .4)] if 1.6 < s.t < 3 or 9 < s.t < 10.4 else 'ABC'[step(s.light + (.12 if int(s.a / 26) % 2 else 0), .1, .62)])
    return p


def coil(cv, v, pose):
    """A coil of rope, on its right side, and a bucket."""
    p, b = Part(cv, 'rope'), pose.bed()
    c = b(9, 13.6, 17.6)
    ring_ = [(c[0] + b.f[0] * 4.4 * math.cos(t) + b.u[0] * 4.8 * math.sin(t), c[1] + b.f[1] * 4.4 * math.cos(t) + b.u[1] * 4.8 * math.sin(t),
              c[2] + b.f[2] * 4.4 * math.cos(t) + b.u[2] * 4.8 * math.sin(t)) for t in [TAU * i / 14 for i in range(14)]]
    pts = [shown(v, pose, q) for q in ring_]
    line = pts + pts[:2]
    p.fill(ribbon(line, [2.6] * len(line)), 'r')
    for i, (x, z) in enumerate(curve([(*q, False) for q in pts], True, 4)):
        if i % 4 < 2:
            p.dot(x - .4, z + .4, 's')
    return p


def whole(parts, least=56):
    """What shows of an arm beyond the canvas is an arm or it isn't there: a scrap of it over the roof is a stray stick."""
    front, free = Image.new('L', (W, H)), {}
    for p in parts[::-1]:
        if p.name.endswith((' arm', ' hand')):
            free.setdefault(p.name.split()[0], []).append((p, set(_pixels(minus(p.mask, front)))))
        front.paste(255, (0, 0), p.mask)
    for limb in free.values():
        left = set().union(*(q for _, q in limb))
        while left:
            heap = [left.pop()]
            for x, y in heap:
                for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if q in left:
                        left.discard(q)
                        heap.append(q)
            if len(heap) < least:
                for p, own in limb:
                    for q in own.intersection(heap):
                        p.mask.putpixel(q, 0)
    return parts


def _pixels(m):
    box = m.getbbox()
    if not box:
        return []
    px = m.load()
    return [(x, y) for y in range(box[1], box[3]) for x in range(box[0], box[2]) if px[x, y]]


def layers(draw, pose):
    return compose([p for p in draw(pose) if p], DARK, least=((3, 'fedcba'),))


def ink(draw, pose):
    return flat(layers(draw, pose), PAL)


# ---- its tail lamp, and the ends of its axles
def lamp(cv, v, pose):
    p = Part(cv, 'tail lamp')
    x, z = shown(v, pose, pose.chassis()(REAR - 5, 0, 10.4))
    p.stamp(['.k.', '.k.', 'klk', 'vwv', 'vxv', 'kkk'] if pose.glow else ['.k.', '.k.', 'klk', 'k1k', 'k1k', 'kkk'], near(x) - 1 + near(.8 * math.sin(TAU * pose.flow)), near(z))
    return p


def hub(cv, v, pose, side, front):
    """The end of its axle, in an iron cap."""
    c, (f, z) = pose.chassis(), ((FRONT, SMALL) if front else (REAR, BIG))
    rings, placed = tube([c(f, side * (TRACK + 1), z), c(f, side * (TRACK + 3.4), z)], [2.2, 1.7], 10)
    return lay(Part(cv, f'{SIDES[side]} {"front" if front else "back"} hub'), look(v, c, rings, DEPTH, spot(v, pose.at), placed=placed), lambda s: 'klm'[step(s.light, 0, .6)])


# ---- the harness of a horse that is not there
def horse(pose):
    """The frame of its back: it strains ahead, rears, and lies on the ground when nothing is in it."""
    by = pose.past(.8)
    down = 12 * clamp(pose.fallen * 1.4, 0, 1)
    a = pose.ground().turned((17 + by.at[0] - pose.at[0], 0, 9 + max(0, by.at[2]) * .3), pitch=-pose.rear)
    return Frame(a(-17 + pose.pull, 0, -9 + pose.yoke - down), a.f, a.r, a.u)


COLLAR = 44, 22, 5.6, 8.4                             # its middle, half its width and its height


def on_collar(pose, h, f, r, z):
    """A place on the collar: f ahead of its middle, z over it. It lies down when the shafts are on the ground."""
    a = math.radians(17 + 68 * clamp((pose.fallen - .3) / .4, 0, 1))
    return h(COLLAR[0] + f * math.cos(a) + z * math.sin(a) * (1 if pose.fallen > .3 else -1), r, COLLAR[1] + z * math.cos(a) + (f * math.sin(a) if pose.fallen <= .3 else 0) - 7 * clamp((pose.fallen - .3) / .4, 0, 1))


def harness(cv, v, pose):
    """-> [(how near, its part)]: the shafts, a collar round a neck that isn't there, and the bells over it."""
    h, c, out = horse(pose), pose.chassis(), []

    def key(q):
        return v.near(q[0], q[1]) + DEPTH * q[2]
    for side in (1, -1):
        pts = [c(19, side * 4, 9.4), h(29, side * 6.6, 12.4), h(47, side * 6.8, 16.6)]
        rings, placed = tube(pts, [1.3, 1.3, 1.1], 8)
        out.append((key(pts[1]) + side * v.c, lay(Part(cv, f'{SIDES[side]} shaft'), look(v, c, rings, DEPTH, spot(v, pose.at), placed=placed), lambda s: 'hij'[step(s.light, -.1, .5)])))
    col = Part(cv, 'collar')
    xy = [shown(v, pose, on_collar(pose, h, 0, COLLAR[2] * math.sin(TAU * i / 24), COLLAR[3] * math.cos(TAU * i / 24))) for i in range(25)]
    col.fill(ribbon(xy, [3.2] * len(xy)), 't')
    col.tone(ribbon([(x - .7, z + .8) for x, z in xy], [1.6] * len(xy)), 'T')
    out.append((key(h(44, 0, 22)) + .1, col))
    bells = Part(cv, 'bells')
    arc = [shown(v, pose, on_collar(pose, h, .4, r, 8.2 + 4.6 * math.cos(r / 5.6 * 1.45))) for r in (-5.8, -4, -2, 0, 2, 4, 5.8)]
    bells.fill(ribbon(arc, [1.5] * 7), 'y')
    for i, r in enumerate((-4.8, 0, 4.8)):
        x, z = shown(v, pose, on_collar(pose, h, .4, r, 8.4 + 4.6 * math.cos(r / 5.6 * 1.45)))
        bells.stamp(['.Y.', 'YYy', 'yyy'], near(x) - 1 + ((pose.ring_ + i) % 3 - 1 if pose.ring_ else 0), near(z))
    out.append((key(h(41.8, 0, 32)) + .2, bells))
    return out


# ---- the hands: two great ones haul it along, smaller ones look out under its cloth
UPPER, LOWER = 23.0, 25.0                               # its arms: they stretch when they have to
SHOULDER = 24.0, 6.2, 29.0


def arm_of(pose, side):
    """Its shoulder in the dark of the hood, its elbow, its wrist."""
    b, g, stage = pose.bed(), pose.chassis(), pose.arms.get(side)
    f, out, z = stage['shoulder'] if stage else SHOULDER
    a = b(f, side * out, z)
    q = pose.rh if side > 0 else pose.lh
    w = g(*q) if q[2] > 6 or pose.up > 2 else pose.ground()(pose.at[0] * 0 + q[0], q[1], q[2])
    upper, lower = stage['long'] if stage else (UPPER, LOWER)
    k = max(1, math.dist(a, w) / ((upper + lower) * .97))
    f, out, up = stage['elbow'] if stage else (.1, 1.15, 1.25)
    if stage:                                           # (the higher the hand, the less its elbow stands up)
        up *= 1 - .8 * clamp((q[2] - 14) / 14, 0, 1)
        out += .5 * clamp((q[2] - 14) / 14, 0, 1)
    e, w = joint(a, w, upper * k, lower * k, unit(b.way(f, side * out, up if q[2] < 34 else .15)))
    return a, e, w


def sleeve(cv, v, pose, side, behind=(), dark=None):
    """One arm in the company's blue: baggy, patched at its elbow, frayed at its cuff. behind: what its root is hidden by, where it is still in
    under the hood. dark: the mouth of the hood, out of which it comes."""
    p = Part(cv, f'{SIDES[side]} arm')
    a, e, w = arm_of(pose, side)
    line = [a, mix(a, e, .5), mix(mix(mix(a, e, .8), mix(w, e, .8), .5), e, .5), mix(w, e, .55), w]
    pts = curve([(*q, False) for q in [shown(v, pose, q) for q in line]], False, 7)
    n = len(pts)
    wide = [8.2 - 2.9 * (i / n) ** .8 + .9 * math.sin(math.pi * 5 * i / n) * (i / n) for i in range(n)]         # it bags, and bunches towards the wrist
    p.fill(ribbon(pts, wide), 'C')
    leaves = 0                                          # how far it is still in the dark
    if dark:
        leaves = min(n * 3 // 10, next((i for i, (x, z) in enumerate(pts) if not dark.has(x, z)), n))
    round_(p, pts, wide, leaves)
    for t in (.3, .66, .8):                             # folds
        i = int(n * t)
        (x0, z0), (x1, z1) = pts[i - 1], pts[i + 1]
        d = math.hypot(x1 - x0, z1 - z0) or 1
        nx, nz = -(z1 - z0) / d, (x1 - x0) / d
        q = wide[i] * .42
        if i > leaves:
            p.line([(pts[i][0] - nx * q, pts[i][1] - nz * q), (pts[i][0] + nx * q * .1 + 1, pts[i][1] + nz * q * .1)], 'A')
    i = n * 50 // 100
    p.stamp(['EPPE', 'PQQP', 'PQPP', 'EPPE'], near(pts[i][0]) - 2, near(pts[i][1]) + 2, clip=True)
    (x0, z0), (x1, z1) = pts[-3], pts[-1]
    d = math.hypot(x1 - x0, z1 - z0) or 1
    ux, uz = (x1 - x0) / d, (z1 - z0) / d
    p.fill(ribbon([(x1 - 2.4 * ux, z1 - 2.4 * uz), (x1 + 1.4 * ux, z1 + 1.4 * uz)], [7.6, 8.6]), 'D')
    p.tone(ribbon([(x1 - 3 * ux, z1 - 3 * uz), (x1 - 1.9 * ux, z1 - 1.9 * uz)], [8, 8]), 'A')
    p.tone(ribbon([(x1 - 1.6 * ux + 1.6, z1 - 1.6 * uz - 2.4), (x1 + 1.2 * ux + 1.6, z1 + 1.2 * uz - 2.4)], [4, 4]), 'C')
    if behind:
        k = next((i for i, q in enumerate(curve([(q[0], q[2], False) for q in _own(pose, line)], False, 7)) if q[0] > 30.5 + .24 * max(0, q[1] - HEM)), n)
        root = Part(cv, 'root').fill(ribbon(pts[:max(3, k + 1)], [q + 2 for q in wide[:max(3, k + 1)]]), 'C').mask
        for m in behind:
            p.mask = minus(p.mask, both(root, m))
    return p


def round_(p, pts, wide, leaves=0):
    """A sleeve is round: every pixel of it is lit by the way it faces there, across the line it hangs on. leaves: up to that point it is still
    in the dark, and comes out of it little by little."""
    x0, y0, x1, y1 = p.mask.getbbox()
    mk = p.mask.load()
    for X in range(x0, x1):
        for Y in range(y0, y1):
            if not mk[X, Y]:
                continue
            x, z = X + .5 - p.cv.cx, p.cv.gy - Y - .5
            i = min(range(len(pts)), key=lambda j: (pts[j][0] - x) ** 2 + (pts[j][1] - z) ** 2)
            a, b = pts[max(0, i - 2)], pts[min(len(pts) - 1, i + 2)]
            d = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
            nx, nz = -(b[1] - a[1]) / d, (b[0] - a[0]) / d
            c = clamp(((x - pts[i][0]) * nx + (z - pts[i][1]) * nz) / (wide[i] / 2 + .3), -1, 1)
            lit = c * (nx * LIGHT[0] + nz * LIGHT[1]) + math.sqrt(1 - c * c) * LIGHT[2]
            if i < leaves:
                lit -= 1.5 * (1 - i / leaves) ** .8
            p.ink.putpixel((X, Y), ord('O1ABCD'[step(lit, -.95, -.6, .02, .36, .71)]))


def _own(pose, pts):
    """Places in the wagon's own frame."""
    b = pose.bed()
    return [tuple(dot(tuple(q[k] - b.o[k] for k in range(3)), w) for w in (b.f, b.r, b.u)) for q in pts]


# Its hands as they hold the ground, placed pixel by pixel: (we see its face, its side: None, or its back; it is the hand on our side): where its wrist
# is in the drawing, and the drawing, for the views that go to the right. From the front it is its right one, from behind its left.
PLANTED = {
    None: ((7, 1), ['......555........',
                    '.....56655.......',
                    '....5666555......',
                    '..5555655565.....',
                    '.556555655655....',
                    '555.5555554555.5.',
                    '54..554.554.55554',
                    '54..54..554..54.4',
                    '54..54...54..54..',
                    '4...55...54...4..',
                    '.....4...55......',
                    '..........4......']),
    (True, True): ((3, 1), ['..555.........',
                            '.56655........',
                            '.566555..55...',
                            '.55555655554..',
                            '554556556545..',
                            '54.555455455..',
                            '54.54..54.55..',
                            '54.54..55..54.',
                            '4..55...54..4.',
                            '....54..54....',
                            '....4....4....']),
    (True, False): ((4, 1), ['...555.........',
                             '..56655........',
                             '..566555.......',
                             '.555556556555..',
                             '5545565565555..',
                             '54..554554.555.',
                             '54..54.554..54.',
                             '....54..54...4.',
                             '....55..55.....',
                             '.....4...4.....']),
    (False, True): ((2, 1), ['.555...........',
                             '56655.5555.....',
                             '5665565554.....',
                             '5655555655555..',
                             '55555555655554.',
                             '.4555555555..4.',
                             '..45545554.....',
                             '...55...555....',
                             '...54....54....',
                             '...4......4....']),
}


def planted(p, x, z, wrist, rows, left):
    """Such a drawing on a part, its wrist at (x, z). left: it goes to the left, mirrored, and the light still comes from up there on the left."""
    if left:
        rows = [''.join(''.join(sorted(q, reverse=True)) if len(q) < 4 else q for q in _runs(r[::-1])) for r in rows]
        wrist = len(rows[0]) - 1 - wrist[0], wrist[1]
    return p.stamp(rows, near(x) - wrist[0], near(z) + wrist[1])


# and in the air, from its back: for each finger where it leaves the hand (across to the little finger's side, along), the way it goes, how long it is
LOOSE = {'open': [(-2.6, 1.4, -58, 6.6), (-2.7, 5, -20, 7.4), (-.9, 5.6, -5, 8.4), (1, 5.4, 9, 7.8), (2.8, 4.6, 27, 6.4)], 'claw': [(-2.6, 1.4, -44, 5.4), (-2.7, 5, -13, 5), (-.9, 5.6, -4, 5.8), (1, 5.4, 6, 5.4), (2.8, 4.6, 18, 4.4)],
         'fist': [(-2.4, 2, -30, 3.4), (-2.4, 5, -4, 2.4), (-.8, 5.4, 0, 2.6), (.9, 5.2, 0, 2.6), (2.5, 4.6, 4, 2.2)], 'limp': [(-2.6, 1.4, -34, 5), (-2.6, 5, -9, 5.6), (-.9, 5.6, -3, 6.4), (.9, 5.4, 3, 6), (2.6, 4.6, 11, 4.8)]}


def loose(p, x, z, way, side, how):
    """Such a hand on a part, its wrist at (x, z), pointing that way: its back is to us, so its fingers are always seen spread."""
    d = math.hypot(*way) or 1
    ux, uz = way[0] / d, way[1] / d
    ox, oz = uz * side, -ux * side                      # to its little finger

    def at(across, along):
        return x + across * ox + along * ux, z + across * oz + along * uz
    p.fill(curve([(*at(*q), False) for q in ((-1.9, -1.4), (-3.4, 2), (-3.6, 5), (-1, 6.8), (1.6, 6.6), (3.7, 4.6), (3.2, 1.6), (1.9, -1.4))]), '5')
    for a, b, turn, long in LOOSE[how]:
        t = math.radians(turn)
        q = [at(a, b), at(a + .5 * long * math.sin(t), b + .5 * long * math.cos(t)), at(a + long * math.sin(t * .8), b + long * math.cos(t * .8))]
        c = curve([(*k, False) for k in q], False, 4)
        p.fill(ribbon(c, [2.7 - 1.1 * i / len(c) for i in range(len(c))]), '5')
        p.tone(ribbon([(i + .9, j - .8) for i, j in c], [1.3] * len(c)), '4')
        p.dot(*q[0], '6')
    p.tone([(i + 2.2, j - 2.4) for i, j in (at(-3, 0), at(-3.4, 4), at(3, 4), at(3, 0))], '4')
    a = at(-.4, 2.4)
    p.tone([(a[0] - 2, a[1] + .4), (a[0] + .4, a[1] + 1.8), (a[0] + 1, a[1]), (a[0] - 1, a[1] - 1)], '6')
    return p.tidy(gap=1, passes=1)


def _runs(row):
    """A row of a drawing, cut between what is there and what isn't."""
    out = []
    for ch in row:
        if out and (out[-1][-1] == '.') == (ch == '.'):
            out[-1] += ch
        else:
            out.append(ch)
    return out


def fist(cv, v, pose, side):
    """The dark's hand at the end of it: long fingers, each a line of its own in space."""
    p = Part(cv, f'{SIDES[side]} hand')
    _, e, w = arm_of(pose, side)
    x, z = shown(v, pose, w)
    how, face = pose.rp if side > 0 else pose.lp, v.near(1, 0)
    if how == 'flat':
        ours = v.near(0, side) > 0
        if abs(face) > .9:
            return planted(p, x, z, *PLANTED[None], side * face < 0)
        from_ = (face > 0, ours) if abs(face) > .1 else (not ours, ours)       # (from the side its fingers lie as they do from a quarter)
        return planted(p, x, z, *PLANTED[from_], v.c < 0) if from_ in PLANTED else p
    u = shown(v, pose, e)
    d, goes = math.dist(u, (x, z)) or 1, v.at(*pose.ground().way(1, 0, 0))
    k = 0 if w[2] > e[2] or how == 'limp' else .5         # held low, it reaches ahead
    return loose(p, x, z, ((x - u[0]) / d + k * goes[0], (z - u[1]) / d + k * goes[1]), side, how)


UP_OVER = ['.5.5.5.', '5656565', '5454545', '4.4.4.4']


def peeks(cv, v, pose, f, side):
    """Fingers from inside, over the rail under the hem."""
    b = pose.bed()
    k = facing(v, b, 0, side)
    if k < .3:
        return None
    x, z = shown(v, pose, b(f, side * 13.2, 22.4))
    p = Part(cv, f'{SIDES[side]} fingers {f}')
    rows = ['BCCCCCB', 'BCCCCDB'] + UP_OVER if k > .9 else ['BCCCB', 'BCCDB', '5.5.5', '56565', '4.4.4']
    p.stamp(rows, near(x) - len(rows[0]) // 2, near(z) + 4 - (abs(int(f)) % 3 == pose.peek - 1) * 2, clip=False)
    return p


# ---- what it throws, and where its wheels go when it falls
def cargo(cv, v, pose):
    """A crate of its load, held up between its hands."""
    f, r, z = pose.cargo
    c = pose.chassis().turned((f, r, z), pitch=-pose.up * .6)
    return crate(cv, v, c, spot(v, pose.at))


def crate(cv, v, c, snap, name='cargo', big=7.2):
    p = Part(cv, name)
    k = big
    ring_ = [(k, -k), (k, k), (-k, k), (-k, -k)]
    rings = [[(f, r, z) for f, r in ring_] for z in (-k, k)]

    def paint(s):
        f, r, z = (q / k for q in s.p)
        if s.cap:
            a, b = f, r
        else:
            a, b = (r if abs(f) > .99 else f), z
        edge = max(abs(a), abs(b)) > .7
        if edge or abs(a - b) < .22:
            return 'hij'[step(s.light, -.05, .42)]
        return 'ghi'[step(s.light, -.05, .42)] if (b * 2.4) % 1 > .2 else 'g'
    return lay(p, look(v, c, rings, DEPTH, snap, hard=True), paint)


ROLLED = {('right', True): (30, 34, 24), ('left', True): (22, -36, -30), ('right', False): (-30, 35, 160), ('left', False): (-38, -34, 200)}


def fallen(cv, v, pose, side, front):
    """A wheel that has come off: it rolls away from it, and lies down."""
    k = pose.fallen
    R, n = (SMALL, 6) if front else (BIG, 8)
    f, r, turn = ROLLED[SIDES[side], front]
    a = mix((FRONT if front else REAR, side * TRACK, 0), (f, r, 0), min(1, k * 1.05))
    lies = math.radians(90 * min(1, max(0, k - .3) / .6))
    g = Frame((a[0], a[1], 0)).turned(yaw=turn * k)
    up = (0, 0, 1)
    out = tuple(q * side for q in g.r)
    axle = tuple(math.cos(lies) * o + math.sin(lies) * u for o, u in zip(out, up))
    down = tuple(-math.cos(lies) * u + math.sin(lies) * o for o, u in zip(out, up))
    w = Frame((a[0], a[1], R * math.cos(lies) + 1.6), g.f, tuple(q * side for q in down), tuple(q * side for q in axle))
    return disc(cv, v, pose, f'{SIDES[side]} {"front" if front else "back"} wheel off', w, R, n, 400 * k)
