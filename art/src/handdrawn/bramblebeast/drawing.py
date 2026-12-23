"""How the Bramblebeast is drawn: his bulk as solids laid out once (lib/plate.py) and seen from all eight sides, so his coat has one
pattern and one light; what grows on him or is wound round him by the pen (lib/pen.py), hung on places of that bulk."""
import math

from handdrawn.sentinel.drawing import spot
from lib.pen import Canvas, Part, compose, curve, flat, ribbon
from lib.plate import Frame, along, dot, look, step, turned, unit

from .palette import DARK, FAR, PAL
from .skeleton import DEPTH, clamp, mix, near, then

W, H, CX, GY = 152, 144, 76, 110                    # the cell, his middle and the ground row under him
TAU = 2 * math.pi


def canvas():
    return Canvas(W, H, CX, GY)


# ---- laying solids
def lay(p, *pieces):
    """Puts solids on a part: (what each pixel sees of it, its painter). Where two run into one another the nearer one is seen, without a line."""
    top = {}
    for seen, paint in pieces:
        for q, s in seen.items():
            if q not in top or s.near > top[q][0].near:
                top[q] = s, paint
    cv = p.cv
    for (x, y), (s, paint) in top.items():
        q = cv.cx + x, cv.gy - 1 - y
        if 0 <= q[0] < cv.w and 0 <= q[1] < cv.h and (ch := paint(s)):
            p.ink.putpixel(q, ord(ch))
            p.mask.putpixel(q, 255)
    return p


def tuft(v):
    return 4 * abs(v % 1 - .5) - 1


def hide(s, back, across, dim=0, tones='abcdef'):
    """How the light falls on his coat: a few flat tones, their edges in tufts that lie the way his bristles do."""
    fur = .11 * tuft(back / 6.4 + .16 * math.sin(.5 * across)) + .045 * tuft(across / 5.3 + back / 15)
    return tones[max(0, step(s.light + fur, -.2, .16, .52, .84, 1.04) - dim)]


def between(rows, t):
    """The row at t of a table [(t, ...)], along a smooth line through its rows."""
    t = clamp(t, rows[0][0], rows[-1][0])
    i = max(k for k in range(len(rows) - 1) if rows[k][0] <= t)
    a, b = rows[i], rows[i + 1]
    k = (t - a[0]) / (b[0] - a[0])

    def slope(j, q):
        lo, hi = rows[max(0, j - 1)], rows[min(len(rows) - 1, j + 1)]
        return (hi[q] - lo[q]) / (hi[0] - lo[0]) * (b[0] - a[0])
    return tuple((2 * k ** 3 - 3 * k * k + 1) * a[q] + (k ** 3 - 2 * k * k + k) * slope(i, q) + (3 * k * k - 2 * k ** 3) * b[q] + (k ** 3 - k * k) * slope(i + 1, q)
                 for q in range(1, len(a)))


# ---- his body: (how far behind his middle, the height of his back, of his belly, half his width)
ROWS = [(-27, 31, 24, 3), (-25, 35, 17.6, 7.6), (-21, 39.4, 12.6, 11), (-16, 42.8, 9.6, 13.4), (-10, 44.4, 8.2, 14.8), (-4, 43.6, 8, 15), (4, 40.4, 8.6, 14),
        (13, 37.2, 9.8, 13.6), (22, 35.6, 10.4, 13.6), (29, 34, 11.6, 12.4), (34, 31.4, 13.8, 10), (37.4, 28.2, 17.4, 6.4), (38.8, 25.4, 21.4, 2.4)]
ROUND = 36
TS = [-27, -26, -25, -23] + [-21 + 2.2 * i for i in range(26)] + [36, 37.4, 38.8]


def rib(t):
    """(the middle height, half the height, half the width) of his body there."""
    top, low, wide = between(ROWS, t)
    return (top + low) / 2, (top - low) / 2, wide


BODY = [[(rib(t)[1] * math.cos(TAU * i / ROUND), rib(t)[2] * math.sin(TAU * i / ROUND), t) for i in range(ROUND)] for t in TS]


def on_body(pose, t, a, lift=0.0):
    """A place on his body: t behind his middle, a degrees round it from his spine to his right, so far off it."""
    mid, h, w = rib(t)
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return pose.back(-t, (w + lift) * s, mid + (h + lift) * c)


SHOULDER = (-6, 1), (-5, 4), (-2, 6.8), (3, 8.4), (9, 8.4), (15, 6.8), (21, 4.6)
HAM = (-6, 1), (-5, 5), (-2, 8.2), (3, 10), (9, 9.8), (15, 7.4), (20, 5)


def mass(v, top, joint, rows, snap):
    """The muscle over a shoulder or a hip, down to the elbow or knee."""
    long = math.dist(top, joint)
    k = long / rows[-2][0]
    return look(v, along(top, joint), turned(*((t * k if t > 0 else t, r) for t, r in rows), n=20), DEPTH, snap)


def body(cv, v, pose):
    p = Part(cv, 'body')
    snap = spot(v, pose.back(-4, 0, 27))

    def coat(s):
        x = math.radians(s.a) * 14
        if abs(x) < 3.6 + .9 * tuft(s.t / 5) and s.t < 20:          # the black stripe down his back
            return 'stu'[step(s.light, .5, .86)]
        return hide(s, s.t, x, 1 if abs(s.a) > 122 else 0)
    parts = [(look(v, Frame(), BODY, DEPTH, snap, caps=False, placed=[[pose.back(-t, r, rib(t)[0] + u) for u, r, t in ring] for ring in BODY]), coat)]
    for name in ('rf', 'lf', 'rh', 'lh'):
        side, fore = 1 if name[0] == 'r' else -1, name[1] == 'f'
        scap = pose.scap[0 if side > 0 else 1]
        top = pose.back(7 + scap, side * 7.2, 33) if fore else pose.back(-25, side * 5.6, 29.6)
        _, joint, low = pose.leg(name)[:3]
        joint = mix(joint, low, .3) if not fore else mix(top, joint, .72) if pose.lies(name) else joint       # (lying, his arm is folded under it)
        parts.append((mass(v, top, joint, SHOULDER if fore else HAM, snap),
                      lambda s, side=side: hide(s, s.t + 3 * side, math.radians(s.a) * 8)))
    return lay(p, *parts).tidy()


# ---- his legs, below the elbow and the knee: thin, dark, on small cloven hooves
def leg(cv, v, pose, name, far):
    _, mid, low, toe, tip = pose.leg(name)
    p = Part(cv, {'rf': 'right foreleg', 'lf': 'left foreleg', 'rh': 'right hind leg', 'lh': 'left hind leg'}[name])
    snap = spot(v, toe)

    def tube(a, b, *rows):
        return look(v, along(a, b), turned(*((t * math.dist(a, b), r) for t, r in rows), n=14), DEPTH, snap)

    def shin(s):
        return 'sabc'[step(s.light, .02, .5, .9)]

    def sock(s):
        return ('stu' if s.t > 1 + .8 * tuft(s.a / 60) else 'sab')[step(s.light, .34, .8)]
    hoof = unit(tuple(q - p for p, q in zip(toe, tip)))
    heel = tuple(q - 2.2 * h for q, h in zip(toe, hoof))
    front = tuple(q + 4.2 * h for q, h in zip(toe, hoof))
    lay(p, (tube(mid, low, (0, 5.6), (.5, 4.4), (1, 3.4)), shin), (tube(low, toe, (0, 3.4), (.6, 2.8), (1, 3)), sock),
        (tube(heel, front, (0, 1.6), (.2, 3.1), (.7, 3.1), (1, 1.6)), lambda s: 'suk'[step(s.light, .06, .66)]))
    p.tidy()
    return p.remap(FAR) if far else p


# ---- his head: (how far behind the neck's joint, so in front of it below 0; up, down, half its width), the jaw apart
HEAD = [(-33, 4.4, 3.4, 4.9), (-31.6, 5.2, 4, 5.5), (-30, 4.6, 3.7, 4.8), (-24, 5, 3.8, 5.2), (-18, 6.4, 4.2, 6.8), (-12, 8.8, 5.2, 8.8), (-6, 10.4, 6.6, 10.2),
        (0, 10.6, 8, 10.2), (5, 9, 8, 8.8)]
JAW = [(-23, .8, 2, 2.4), (-21.4, 1.2, 3.2, 3.8), (-14, 1.4, 4.8, 5.4), (-6, 1.8, 6.4, 7.4), (1, 2, 5.8, 7)]
EYE = -14.2, 52


def lathe(rows, n=24):
    ts = sorted({r[0] for r in rows} | {rows[0][0] + i * (rows[-1][0] - rows[0][0]) / 16 for i in range(17)})
    out = []
    for t in ts:
        up, down, wide = between(rows, t)
        out.append([((up if math.cos(TAU * i / n) >= 0 else down) * math.cos(TAU * i / n), wide * math.sin(TAU * i / n), t) for i in range(n)])
    return out


HEAD_RINGS, JAW_RINGS = lathe(HEAD), lathe(JAW)


def behind(f):
    """The frame whose axis runs from the snout back: forward it is up."""
    return Frame(f.o, f.u, f.r, tuple(-q for q in f.f))


def jaw_frame(pose):
    return pose.skull().turned((5, 0, -4.6), pitch=pose.jaw)


def on_head(pose, t, a, lift=0.0):
    up, down, wide = between(HEAD, t)
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return pose.skull()(-t, (wide + lift) * s, ((up if c >= 0 else down) + lift) * c)


def head(cv, v, pose):
    f = pose.skull()
    snap = spot(v, f.o)
    p = Part(cv, 'head')

    def face(s):
        x, t, a = math.radians(s.a) * 9, s.t, abs(s.a)
        if s.cap > 0:                                       # his nape
            return 'bcd'[step(s.light, .2, .8)]
        if s.cap:                                           # the disc of his snout
            r, u = s.p[1], s.p[0]
            if abs(abs(r) - 2.1) < 1 and -1.4 < u < 1.6:
                return 'm'
            return 'ghi'[step(s.light - .1 * abs(r) + .12 * u, -.3, .35)]
        if t < -30.2:
            return 'ghi'[step(s.light, -.1, .7)]
        if a > 118 and t < -4:
            return 'm' if pose.jaw > 5 else 'a'             # the roof of his mouth
        if pose.eye == 'shut' and abs(t - EYE[0]) < 5 and 26 < a < 74:
            return 'cd'[step(s.light, .3)]                  # a lid
        if (t - EYE[0]) ** 2 / 14 + (a - EYE[1] - 2) ** 2 / 200 < 1:
            return 's'                                      # the socket, and the brow that bears down on it
        if -19 < t < -8.6 and 0 < EYE[1] - 9 - 1.5 * (t + 19) / 10.4 * 8 + 12 - a < 11:
            return 'a' if a > 22 else 'b'
        if a < 13 + 2 * tuft(t / 4.4) and t > -13:
            return 'stu'[step(s.light, .5, .86)]
        if t < -22 and a < 60 and abs((t + 27.4) % 3.2) < .9:
            return 'b'                                      # his snout in wrinkles
        return hide(s, t, x, tones='bcdeff' if t < -17.4 - 1.6 * tuft(x / 5) else 'abcdef')       # a muzzle of paler smoke
    lay(p, (look(v, behind(f), HEAD_RINGS, DEPTH, snap), face))
    return p.tidy(gap=0)


def jaw(cv, v, pose):
    p = Part(cv, 'jaw')

    def chin(s):
        if abs(s.a) < 62:
            return 'a' if pose.jaw <= 5 else 'n' if abs(s.a) < 34 and s.t > -19 else 'm'
        return hide(s, s.t, math.radians(s.a) * 7)
    lay(p, (look(v, behind(jaw_frame(pose)), JAW_RINGS, DEPTH, spot(v, pose.skull().o)), chin))
    return p.tidy(gap=0)


TUSK = [(17, 3.6, -1.4), (20.4, 6.6, -1), (23, 9.4, 1.4), (23.6, 11, 5.6), (22, 11.2, 9.8), (18.6, 10, 13.6)]


def tusk(cv, v, pose, side):
    p = Part(cv, f'{"right" if side > 0 else "left"} tusk')
    f = jaw_frame(pose)
    dx, dz = spot(v, pose.skull().o)
    pts = [(x + dx, z + dz, False) for x, z in (v.at(*f(a, side * r, u)) for a, r, u in TUSK)]
    line = curve(pts, closed=False, n=5)
    n = len(line) - 1
    wide = [(3.4 + 4.4 * i / n if i < n * .25 else 4.5 * (1 - ((i / n - .25) / .75) ** 1.7)) + .4 for i in range(n + 1)]
    p.fill(ribbon(line, wide), 'y')
    p.tone(ribbon(line[: n // 4 + 1], [6] * (n // 4 + 1)), 'x')
    p.tone(ribbon(line[n // 4:], [w * .45 for w in wide[n // 4:]], 1, .24 * 4.6), 'z')
    return p.tidy(gap=0, passes=1)


def swoosh(cv, v, pose):
    """The way his tusks have just come, too fast to be seen: a crescent, its inner edge along their path, broad where they are now."""
    p = Part(cv, 'swoosh', edge=None, crease=False)
    for side in (1, -1):
        if abs(v.c) > .9 and side * v.c < 0:                # from the side the far one lies right behind the near one
            continue
        path, middle = [], []
        for i in range(15):
            q = then(pose, 1.35 * (1 - i / 14))
            path.append(v.at(*jaw_frame(q)(TUSK[-2][0] + 1, side * TUSK[-2][1], TUSK[-2][2] + 1)))
            middle.append(v.at(*q.skull()(-6, 0, 0)))
        far = []
        for i, ((x, z), (cx, cz)) in enumerate(zip(path, middle)):
            d, k = math.dist((x, z), (cx, cz)) or 1, i / 14
            out = 8.5 * k ** .8 * (1 if k < .86 else ((1 - k) / .14) ** .5)
            far.append((x + (x - cx) / d * out, z + (z - cz) / d * out))
        p.fill(path + far[::-1], 'y')
        p.tone([mix(b, c, .3) for b, c in zip(path[4:], far[4:])] + far[4:][::-1], 'z')
    return p.tidy(gap=0, passes=1)


EYES = {'rest': (['EF', 'DE'], ['F', 'E']), 'lit': (['EFW', 'DEF'], ['W', 'F']), 'shut': (['s..s', '.ss.'], ['s', 's']), 'dazed': (['F.F', '.E.', 'F.F'], ['F', 'E'])}


def eyes(cv, v, pose):
    p = Part(cv, 'eyes', edge=None, crease=False)
    dx, dz = spot(v, pose.skull().o)
    for side in (1, -1):
        q, out = on_head(pose, EYE[0], side * EYE[1]), on_head(pose, EYE[0], side * EYE[1], 1)
        facing = dot(tuple(b - a for a, b in zip(q, out)), (-v.s, v.c, DEPTH * .6))
        if facing < .18:
            continue
        rows = EYES[pose.eye][facing < .45]
        x, z = v.at(*q)
        p.stamp(rows, near(x + dx) - len(rows[0]) // 2, near(z + dz) + 1)
    return p


def ear(cv, v, pose, side):
    p = Part(cv, f'{"right" if side > 0 else "left"} ear')
    f = pose.skull()
    dx, dz = spot(v, f.o)
    lay_ = math.radians(clamp(pose.ears - (20 if abs(v.c) > .9 and side * v.c < 0 else 0), -28, 85))   # (from the side the far one shows ahead of the near one)
    a, b = on_head(pose, -5.4, side * 34), on_head(pose, 1.4, side * 50)
    way = f.way(-math.sin(lay_), side * .5, math.cos(lay_))
    mid, tip = mix(a, b, .5), None
    tip = tuple(m + 10.6 * w for m, w in zip(mid, way))
    belly = tuple(m + 4.6 * w for m, w in zip(mid, way))
    pts = [v.at(*q) for q in (a, belly, tip, b)]
    (ax, az), (mx, mz), (tx, tz), (bx, bz) = [(x + dx, z + dz) for x, z in pts]
    if math.hypot(ax - bx, az - bz) < 5:                    # edge-on it is still an ear
        k = 5 / max(.1, math.hypot(ax - bx, az - bz))
        cx, cz = (ax + bx) / 2, (az + bz) / 2
        ax, bx = cx + (ax - cx) * k, cx + (bx - cx) * k
    wide = max(3.4, math.hypot(ax - bx, az - bz) * .62)
    s = 1 if ax > bx else -1
    shape = curve([(ax, az, True), (mx + s * wide, mz, False), (tx, tz, True), (mx - s * wide, mz, False), (bx, bz, True)])
    p.fill(shape, 'b')
    p.tone([(x - 1.2, z + 1) for x, z in shape], 'c')
    if dot(f.way(.8, side * .6, 0), (-v.s, v.c, 0)) > .25:   # we look into it
        p.tone([((x - mx) * .56 + mx, (z - mz) * .66 + mz - .8) for x, z in shape], 'g')
    return p.tidy(gap=0, passes=1)


# ---- what stands on him: bristles from his brow to the middle of his back
MANE = [('h', -9, 4), ('h', -4.6, 5.4), ('h', -.4, 6.4), ('h', 3.4, 7), ('b', -15.6, 7.6), ('b', -11.6, 8), ('b', -7.4, 8), ('b', -3, 7.4), ('b', 1.6, 6.8), ('b', 6.4, 6), ('b', 11, 5.2)]


def mane(cv, v, pose):
    p = Part(cv, 'mane', crease=False)
    up = .5 + .5 * clamp(pose.bristle, -.6, 1)
    for k, (where, t, long) in enumerate(MANE):
        on = on_head if where == 'h' else on_body
        root, top = on(pose, t, 0, -1.6), on(pose, t, 0, 1)
        back = tuple(b - a for a, b in zip(on(pose, t, 0), on(pose, t + 1, 0)))
        n = unit(tuple(b - a for a, b in zip(root, top)))
        long *= .8 + .5 * up + .12 * math.sin(TAU * pose.flow - k)
        tip = tuple(q + long * (.55 + .5 * up) * a + long * (.95 - .6 * up) * b for q, a, b in zip(root, n, back))
        a, b, c = v.at(*on(pose, t - 2.8, 0, -1.6)), v.at(*on(pose, t + 2.8, 0, -1.6)), v.at(*tip)
        if abs(a[0] - b[0]) < 4:                            # from the front and the back it stands one behind the other
            a, b = (a[0] - 2.2, a[1]), (b[0] + 2.2, b[1])
        p.fill([a, c, b], 's')
        p.tone([mix(a, c, .3), c, mix(a, b, .4)], 't')
    return p.tidy(gap=0, passes=1)


# ---- the brambles wound round him: the way each takes over his body: (behind his middle, degrees round it), and how wide it is
WOUND = [([(-22, 172), (-20, 120), (-15, 66), (-9, 18), (-3, -34), (3, -86), (9, -136), (15, -186), (20, -236), (25, -286), (28, -326), (29, -352)], 3.8),
         ([(-15, -196), (-13, -148), (-9, -96), (-3, -46), (4, 6), (11, 58), (17, 108), (22, 156), (26, 206), (29, 250)], 3.4),
         ([(-23, -160), (-22.6, -112), (-20.4, -62), (-18, -14), (-19, 34), (-22, 82), (-23.4, 128)], 3.4)]


def eye_of(v):
    return unit((-v.s, v.c, DEPTH))


def wound(cv, v, pose):
    """The brambles that lie on his coat, where we see them, each with a line of its own."""
    parts, e = [], eye_of(v)
    for way, wide in WOUND:
        line = curve([(*q, False) for q in way], closed=False, n=6)
        run, runs = [], []
        for k, (t, a) in enumerate(line):
            q, out = on_body(pose, t, a, 1.2), on_body(pose, t, a, 2.2)
            if dot(tuple(j - i for i, j in zip(q, out)), e) > -.12:
                run.append((k, v.at(*q)))
            elif run:
                runs.append(run)
                run = []
        for run in runs + [run]:
            if len(run) < 4:
                continue
            p = Part(cv, 'brambles', edge='O')
            for (k, a), (_, b) in zip(run[1:], run[2:]):
                if k % 4 == 2 and math.dist(a, b) > .8:
                    thorn(p, a, b, 1 if k % 8 == 2 else -1, wide / 2 + 3.6)
            pts = [q for _, q in run]
            parts.append(strand(p, pts, [wide] * len(pts)).tidy(gap=0, passes=1))
    return parts


def thorn(p, a, b, side, out):
    """A thorn on a cane between the points a and b, on one side of it: a hook, its tip bent back towards the root. out: how far its tip is from the cane's middle."""
    d = math.dist(a, b) or 1
    ux, uz = (b[0] - a[0]) / d, (b[1] - a[1]) / d
    nx, nz = -uz * side, ux * side
    x, z = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    tip = x + nx * out - ux * out * .34, z + nz * out - uz * out * .34
    p.fill([(x - ux * 1.7, z - uz * 1.7), tip, (x + ux * 1.9, z + uz * 1.9)], '3')
    p.tone([mix((x, z), tip, .45), tip, mix((x + ux * 1.9, z + uz * 1.9), tip, .4)], '6')


def strand(p, pts, w, burns=False):
    """A cane: dark, with a cold light along its upper edge; one that ends free burns at its tip."""
    flip = 1 if pts[-1][0] < pts[0][0] else -1
    p.fill(ribbon(pts, w), '2')
    p.tone(ribbon(pts, [q * .5 for q in w], 1, -.16 * w[0] * flip), '3')
    p.tone(ribbon(pts, [q * .26 for q in w], 1, -.24 * w[0] * flip), '4')
    n = len(pts)
    if burns and math.dist(pts[n * 7 // 9], pts[-1]) > 4:   # (not where it points at us)
        p.tone(ribbon(pts[n * 5 // 9:], [q + 1.2 for q in w[n * 5 // 9:]]), '4')
        p.tone(ribbon(pts[n * 7 // 9:], [q + 1.2 for q in w[n * 7 // 9:]]), '5')
    return p


# the ones that stand up on his back. Some arch over and root again: from here to there (as above), so high, so wide, and their beat
HOOPS = [((-21, -16), (-3, 26), 15, 3.8, .3), ((-11, 26), (9, -24), 17, 4, 1.9), ((1, -26), (20, 18), 13, 3.6, 3.6)]
# others hang over with their tips free: where they grow, which way they lean (degrees from ahead to his right), how far from upright
# they set off and how far they bend over on their way, how long and wide they are, and their beat
CREST = [(-15, 14, 60, 16, 142, 30, 3.8, 2.1), (-13, -14, -76, 20, 136, 31, 3.8, .4), (-5, 6, 158, 10, 132, 32, 4.2, 1.2), (3, -12, -108, 20, 118, 29, 4, 3.3),
         (6, 16, 124, 24, 128, 30, 3.8, 4.6), (11, -6, -168, 22, 100, 17, 3.4, 5.6)]
STEPS = 14


def lag(pose, k):
    """How far what stands on his back is left behind, so far up it."""
    now, then = pose.past(0), pose.past(2.2 * k)
    return tuple(clamp(q - p, -9, 9) * k for p, q in zip(now, then))


def hoop(v, pose, cane):
    """A bramble that is rooted at both ends: its points as they are seen, how wide it is at each, and how near to us it is."""
    a, b, high, wide, beat = cane
    p, q = on_body(pose, *a, -2), on_body(pose, *b, -2)
    high *= 1 + .5 * clamp(pose.bristle, -1, 1.2) + .05 * math.sin(TAU * pose.flow - beat)
    pts, depth = [], 0
    for i in range(STEPS + 1):
        k = i / STEPS
        up = pose.way((0, 0, high * (4 * k * (1 - k)) ** .7))
        x = tuple(m + u + w for m, u, w in zip(mix(p, q, k), up, lag(pose, math.sin(math.pi * k))))
        pts.append(v.at(*x))
        depth += v.near(x[0], x[1])
    return pts, [wide * (1 - .3 * (i / STEPS)) for i in range(STEPS + 1)], depth / (STEPS + 1)


def arch(v, pose, cane):
    """A free one."""
    t, a, az, lean, bend, long, wide, beat = cane
    off = (az - math.degrees(math.atan2(v.c, -v.s)) + 90) % 180 - 90
    if abs(off) < 40:                                       # it points at us or away, a post: this view shows it leaning to a side
        az += math.copysign(40, off) - off
    stand = clamp(pose.bristle, -.8, 1.2)
    root = on_body(pose, t, a, -2)
    lean, bend = lean * (1 - .5 * stand) + 2.5 * math.sin(TAU * pose.flow - beat), bend * (1 - .55 * stand) + 7 * math.sin(TAU * pose.flow - beat - 1)
    long *= 1 + .1 * max(0, stand)
    out = math.cos(math.radians(az)), math.sin(math.radians(az))
    pts, depth, (f, r, z) = [], 0, (0.0, 0.0, 0.0)
    for i in range(STEPS + 1):
        k = i / STEPS
        q = tuple(b + c + d for b, c, d in zip(root, pose.way((f, r, z)), lag(pose, k)))
        pts.append(v.at(q[0], q[1], max(1.5, q[2])))
        depth += v.near(q[0], q[1])
        w = math.radians(lean + bend * k * (.6 + .4 * k))
        f, r, z = f + out[0] * math.sin(w) * long / STEPS, r + out[1] * math.sin(w) * long / STEPS, z + math.cos(w) * long / STEPS
    return pts, [wide * (1 - (i / STEPS) ** 1.7 * .8) for i in range(STEPS + 1)], depth / (STEPS + 1)


def crest(cv, v, pose, near_us):
    """The half of them that stands on our side of his back, or on the other one, the furthest first."""
    mid, parts = v.near(*pose.back(-2, 0, 37)[:2]), []
    lines = [(*arch(v, pose, c), (3, 6, 9), True) for c in CREST] + [(*hoop(v, pose, c), (2, 5, 8, 11), False) for c in HOOPS]
    for pts, w, _, spikes, burns in sorted((q for q in lines if (q[2] > mid) == near_us), key=lambda q: q[2]):
        p = Part(cv, 'thicket' if near_us else 'thicket behind', edge='O')
        for n, k in enumerate(spikes):
            if math.dist(pts[k], pts[k + 1]) > .9:
                thorn(p, pts[k], pts[k + 1], 1 if n % 2 else -1, w[k] / 2 + 3.4)
        strand(p, pts, w, burns).tidy(gap=0, passes=1)
        parts.append(p if near_us else p.remap({'6': '5', '5': '4', '4': '3'}))
    return parts


# ---- and the one thing on him that no shadow could make
CURL = [(0, 0), (-3.4, .6), (-6.4, 3.2), (-6, 7), (-2.6, 8.4), (.4, 6), (-.6, 2.8), (-4.4, 1.4), (-8.8, 2.4), (-10.6, 5)]


def tail(cv, v, pose):
    p = Part(cv, 'tail', edge='p')
    root = on_body(pose, 37, 14)
    now, then = pose.past(0), pose.past(1)
    dx, dz = v.at(*then)[0] - v.at(*now)[0], v.at(*then)[1] - v.at(*now)[1]
    x, z = v.at(*root)
    if v.s < -.2:                                           # from ahead it stands clear of his rump and of the brambles
        k = 1 if abs(pose.roll) < 30 else .3
        x, z = x - math.copysign(2.5 * k, v.c), z + 3 * k - .3 * max(0, pose.tail)
    side = 1 if -v.c <= .3 else -1                          # it curls away behind him
    pull = 1 + .5 * pose.curl
    pts = []
    for i, (a, b) in enumerate(CURL):
        k = i / (len(CURL) - 1)
        pts.append((x + side * a * pull + clamp(dx, -4, 4) * k, z + b * (1 - .3 * pose.curl) + pose.tail * k + clamp(dz, -3, 3) * k, False))
    line = curve(pts, closed=False, n=5)
    w = [3.4 - 1.5 * (i / (len(line) - 1)) for i in range(len(line))]
    p.fill(ribbon(line, w), 'q')
    p.tone(ribbon(line, [q * .55 for q in w], 1, .5), 'r')
    return p.tidy(gap=0, passes=1)


def layers(draw, pose):
    return compose([p for p in draw(pose) if p], DARK, least=((6, 'fedcbauts654321'),))


def ink(draw, pose):
    return flat(layers(draw, pose), PAL)
