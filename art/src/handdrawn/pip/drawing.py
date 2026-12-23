"""How Shadowed Pip is drawn. The blanket is one cloth, laid out once (its folds, its satin edge, the stars stitched on it) and seen from
all eight sides, so the light always falls from the upper left. It stands open like an eight: above, the dark looks out of it, below,
the boy. The faces, the toy and the hands are placed by hand, pixel by pixel."""
import math

from handdrawn.mirrorknight.drawing import lay as _lay
from handdrawn.sentinel.drawing import spot
from lib.pen import Canvas, Part, compose, curve, flat, lick, ribbon
from lib.plate import Frame, cross, look, step, turned, unit

from .palette import DARK, PAL
from .skeleton import DEPTH, NECK, TALL, clamp, mix, near

W, H, CX, GY = 144, 128, 72, 108                    # the cell, his middle and the ground row under him
TAU = 2 * math.pi
SIDE = {1: 'right', -1: 'left'}


def canvas():
    return Canvas(W, H, CX, GY)


def along(points, t):
    """The value at t on a line through (t, value) points."""
    for (a, p), (b, q) in zip(points, points[1:]):
        if t <= b:
            return p + (q - p) * clamp((t - a) / ((b - a) or 1), 0, 1)
    return points[-1][1]


# ---- the blanket. Its rows: (how high on the cloth, how far to the front, to the back, to each side)
N = 72
ROWS = [(0, 13.6, 17.6, 20.6), (3, 13.3, 16.8, 20), (8, 12.9, 15.4, 19), (14, 12.7, 14.2, 18.2), (20, 12.6, 13.4, 17.6), (26, 12.2, 13, 16.8), (31, 11.2, 12.4, 15.2),
        (35, 10, 11.4, 12.8), (39, 9.6, 10.8, 11.8), (43, 10.6, 11.2, 12.8), (48, 11.4, 11.8, 13.7), (53, 11.2, 11.6, 13.5), (57, 9.8, 10.6, 11.9), (60, 7.2, 8.4, 9), (62, 4, 5.4, 5.4), (62.8, .1, .1, .1)]
# how far round from its front it stands open, in degrees, by height: the boy below, the dark's face above, pinned together between them
SLIT = [(0, 24), (5, 34), (11, 46), (18, 53), (25, 50), (30, 32), (33.4, 7), (36.6, 5), (39, 20), (42, 44), (47, 58), (53, 58), (56.6, 48), (58.4, 32), (59, -4), (70, -40)]
EDGE = [(0, 9.5), (30, 10.5), (36, 12), (48, 11), (58, 13), (59, 30), (60.4, 28), (60.8, -9)]                       # the satin edge along it, in degrees, too
HEM = 3.4                                           # and along the hem, in px
STARS = [(98, 20), (-108, 12), (134, 10), (-134, 24), (164, 13), (-166, 10), (148, 27), (72, 9), (-66, 29), (62, 40), (-112, 45), (106, 51), (-150, 53)]      # (round it, up it)
MOON = 180, 34                                      # and a moon, on its back


def fold(a, t, flow):
    """How far the cloth stands out there, in its folds: deep at the hem, none in the hood; and it sways."""
    deep = along([(0, 1.9), (10, 1.5), (24, .8), (36, .5), (42, .25), (62, 0)], t)
    a = math.radians(a) + .05 * math.sin(TAU * flow + .09 * t) * (1 - t / TALL)
    return deep * (.62 * math.cos(9 * a + .8 * math.sin(3 * a)) + .38 * math.cos(14 * a + 1.3))


def cloth_at(pose, a, t):
    """Where a place on the blanket is: so far round it (degrees, 0 its front, + its right), so far up it."""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    front, back, side = (along([(r[0], r[k]) for r in ROWS], t) for k in (1, 2, 3))
    low = max(0, 1 - t / 22)
    out = fold(a, t, pose.flow) * (1 if abs(a) > 40 or t > NECK else abs(a) / 40)
    out += pose.flare * (7 + 2.4 * math.cos(5 * math.radians(a) + TAU * pose.flow)) * low ** 1.4 + pose.wave * 2.2 * math.sin(TAU * pose.flow + 3 * math.radians(a) - .16 * t) * max(0, 1 - t / 40)
    k = pose.wide
    f, r = ((front if c > 0 else back) * k + out) * c, (side * k + out) * s
    f, r, z = pose.on(f, r, t)
    z = max(.1 if t else 0, z) + pose.flare * 5 * low ** 2 * (.7 + .3 * math.cos(9 * math.radians(a)))
    if pose.lump:
        f, r, z = mix((f, r, z), heap(pose, a, t, c, s), pose.lump)
    return f, r, z


def heap(pose, a, t, c, s):
    """Where that place is when the blanket lies in a heap: over his back, his head at its front end."""
    up = math.radians(90 * t / TALL)
    out = max(0, math.cos(up)) ** .72
    b = 1 + .05 * fold(a, 0, pose.flow) * out
    f, r = (17 if c > 0 else 18.5) * c * out * b * pose.wide, 20 * s * out * b * pose.wide
    high = 17.5 * pose.tall * (1 + .1 * math.cos(math.radians(2 * a)) * out)
    q = pose.frame(0)(f + 1.6 * math.sin(up), r, 0)
    return q[0], q[1], max(0, pose.at[2]) + high * max(0, math.sin(up)) ** .85


def blanket(v, pose):
    """What each pixel sees of it."""
    turn = [360 * i / N for i in range(N)]
    rings = [[(math.cos(math.radians(a)), math.sin(math.radians(a)), r[0]) for a in turn] for r in ROWS]
    placed = [[cloth_at(pose, a if a <= 180 else a - 360, r[0]) for a in turn] for r in ROWS]
    base = Frame(pose.at)
    return look(v, base, rings, DEPTH, spot(v, base.o), caps=False, placed=placed)


def open_at(s, pose):
    """How far inside its opening that bit of it lies, in degrees (less than 0: it is cloth)."""
    wide = along(SLIT, s.t)
    if s.t < NECK - 4:
        wide *= pose.open
    return wide * max(0, 1 - 1.6 * pose.lump) - abs(s.a) - 40 * (pose.lump > .6)


def weave(s, pose, more=0.0):
    """The cloth's tone, or its satin edge's."""
    into = open_at(s, pose)
    if into > 0:
        if pose.light and into > 34 * (1 - pose.light) + 3 * math.sin(s.t * 1.7 + s.a * .2):
            return 'X' if into > 34 * (1 - pose.light) + 16 else 'Y'
        return '2' if into < 9 or s.t > 55 else '1'
    if into > -along(EDGE, s.t) or s.t < HEM:
        return 'fgh'[step(s.light, .16, .72)]
    return 'abcde'[step(s.light + more, .02, .34, .64, .9)]


STAR = {'big': ['.h.', 'hhh', '.h.'], 'thin': ['h', 'h', 'h'], 'dot': ['h']}


def cloth(cv, v, pose, seen):
    p = Part(cv, 'blanket')
    _lay(p, seen, lambda s: weave(s, pose))
    p.tidy(gap=0, passes=1)
    sx, sz = spot(v, pose.at)
    for a, t in STARS:
        q = cloth_at(pose, a, t)
        x, z = v.at(*q)
        x, z = near(x + sx), near(z + sz)
        s = seen.get((x, z))
        if s and abs((s.a - a + 180) % 360 - 180) < 12 and abs(s.t - t) < 4 and open_at(s, pose) < -14:
            wide = seen.get((x - 1, z)) and seen.get((x + 1, z)) and s.n[2] > .45
            p.stamp(STAR['big' if wide else 'thin'], x - (1 if wide else 0), z + 2, clip=True)
    a, t = MOON
    x, z = v.at(*cloth_at(pose, a, t))
    x, z = near(x + sx), near(z + sz)
    s = seen.get((x, z))
    if s and abs(abs(s.a) - 180) < 14:
        rows = CRESCENT['big' if abs(v.c) < .3 else 'thin']
        p.stamp(rows, x - len(rows[0]) // 2, z + 3, clip=True)
    return p


CRESCENT = {'big': ['..hhh..', '.hhg...', 'hhg....', 'hhg....', 'hhhg..h', '.hhhhh.', '..ggg..'], 'thin': ['.hh.', 'hg..', 'hg..', 'hg..', 'hhgh', '.gh.']}


PEG = {0: ['Q.Q', 'QPQ', 'PPP', 'QPQ', 'Q.Q'], 1: ['Q.Q', 'QPQ', 'PPP', 'QPQ', 'Q.Q'], 2: ['Q.Q', 'QPQ', 'PPP', 'QPQ', 'Q.Q']}


def peg(cv, v, pose):
    """A clothes-peg holds it together under its chin."""
    p = Part(cv, 'peg')
    k = abs(faces(v, pose.frame(35)))
    if k <= 2:
        x, z = v.at(*cloth_at(pose, 0, 35))
        sx, sz = spot(v, pose.at)
        p.stamp(PEG[k], near(x + sx) - 1, near(z + sz) + 3)
    return p




def ear_of(pose, side):
    """Two corners of the blanket stand up on its head, and flop: the points of one's middle, its end following late."""
    pts, L = [], 15.0
    hood, k = pose.hood(), pose.lump
    a, b = pose.middle(56), pose.middle(NECK)
    f, r, z = a[0] - b[0] - 1, side * 6.8 * pose.wide, a[2] - b[2] + .6
    if k:
        a = math.radians(side * 96)
        hood = Frame(mix(hood(f, r, z), heap(pose, side * 96, 50, math.cos(a), math.sin(a)), k), hood.f, hood.r, hood.u)
        f = r = z = 0
    az = math.radians(side * (100 + 6 * math.sin(TAU * pose.flow + side)))
    now = pose.frame(TALL).o
    for i in range(8):
        u = i / 7
        then = pose.past(pose.late * 1.5 * u).frame(TALL).o
        lag = tuple((p - q) * min(1, 1.2 * u) for p, q in zip(then, now))
        x, y, h = hood(f, r, z)
        pts.append((x + lag[0], y + lag[1], h + lag[2]))
        up = math.radians(76 + 30 * pose.tip - 34 * k - (104 - 70 * pose.tip) * u ** 1.5 + 7 * math.sin(TAU * pose.flow - 1.6 * u + side))
        f, r, z = f + math.cos(az) * math.cos(up) * L / 7, r + math.sin(az) * math.cos(up) * L / 7, z + math.sin(up) * L / 7
    return pts


def tube(pts, widths, n=16):
    """A round thing along a line of points."""
    rings, placed = [], []
    for i, q in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
        way = unit(tuple(y - x for x, y in zip(a, b)))
        out = unit(cross(way, (0, 0, 1) if abs(way[2]) < .9 else (1, 0, 0)))
        up = cross(out, way)
        ring = [(math.cos(TAU * k / n), math.sin(TAU * k / n)) for k in range(n)]
        rings.append([(c, s, i / (len(pts) - 1)) for c, s in ring])
        placed.append([tuple(q[j] + widths[i] * (c * out[j] + s * up[j]) for j in range(3)) for c, s in ring])
    return rings, placed


def ear(cv, v, pose, side):
    p = Part(cv, f'{SIDE[side]} ear')
    pts = ear_of(pose, side)
    rings, placed = tube(pts, [5.6, 5, 4.4, 3.8, 3.1, 2.4, 1.7, .9])
    seen = look(v, Frame(pts[0]), rings, DEPTH, spot(v, pose.at), placed=placed)
    _lay(p, seen, lambda s: 'fgh'[step(s.light, .16, .72)] if s.t > .7 else 'abcde'[step(s.light, .02, .34, .64, .9)])
    return p.tidy(gap=0, passes=1)


# ---- the dark's face, as a child draws a monster: two round eyes and a zigzag. Seen from the front (0), from its right quarter (1)
# and its side (2), turned to our right: (the rows, the column of the first pixel from its middle, the row of the first above it)
EYES = {'half': {0: (['uuuu...uuuu', 'vvvvu.uvvvv', 'vwwwv.vwwwv', '.vwv...vwv.'], -5, 2), 1: (['uuuu..uuu', 'vvvvu.vvv', 'vwwwv.vwv', '.vwv...v.'], -5, 2), 2: (['uuu', 'vvv', 'wwv', 'wv.'], -2, 2)},
        'open': {0: (['.vv.....vv.', 'vwwv...vwwv', 'vwwv...vwwv', '.vv.....vv.'], -5, 2), 1: (['.vv....v.', 'vwwv..vwv', 'vwwv..vwv', '.vv....v.'], -5, 2), 2: (['.vv', 'vww', 'vww', '.vv'], -2, 2)},
        'angry': {0: (['v.........v', 'vvv.....vvv', 'vwwv...vwwv', '.vv.....vv.'], -5, 2), 1: (['v........', 'vvv....vv', 'vwwv..vwv', '.vv....v.'], -5, 2), 2: (['..v', '.vv', 'vww', '.vv'], -2, 2)},
        'wide': {0: (['.vvv...vvv.', 'vwwwv.vwwwv', 'vwOwv.vwOwv', 'vwwwv.vwwwv', '.vvv...vvv.'], -5, 3), 1: (['.vvv..vv.', 'vwwwvvwwv', 'vwOwvvOwv', 'vwwwvvwwv', '.vvv..vv.'], -5, 3), 2: (['.vv', 'vww', 'vOw', 'vww', '.vv'], -2, 3)},
        'dizzy': {0: (['w..w...w..w', '.vv.....vv.', '.vv.....vv.', 'w..w...w..w'], -5, 2), 1: (['w..w..w.w', '.vv....v.', '.vv....v.', 'w..w..w.w'], -5, 2), 2: (['w.w', '.v.', '.v.', 'w.w'], -2, 2)},
        'shut': {0: (['.vv.....vv.', 'v..v...v..v'], -5, 1), 1: (['.vv....v.', 'v..v..v.v'], -5, 1), 2: (['.vv', 'v..'], -2, 1)}}
MOUTHS = {'grin': {0: (['v...v...v...v', '.v.v.v.v.v.v.', '..v...v...v..'], -6, -3), 1: (['v...v...v.', '.v.v.v.v.v', '..v...v...'], -5, -3), 2: (['..v', '.v.', 'v.v'], -2, -3)},
          'roar': {0: (['vvvvvvvvvvv', 'vOwOwOwOwOv', 'vwwwwwwwwwv', '.vOwOwOwOv.', '..vvvvvvv..'], -5, -3), 1: (['vvvvvvvvv', 'vOwOwOwOv', 'vwwwwwwwv', '.vOwOwOv.', '..vvvvv..'], -5, -3),
                   2: (['vvvv', 'wOwO', 'wwww', '.wOw', '..vv'], -3, -3)},
          'zig': {0: (['.v...v...', 'v.v.v.v.v', '...v...v.'], -4, -3), 1: (['.v...v.', 'v.v.v.v', '...v...'], -4, -3), 2: (['.v.', 'v.v'], -2, -3)},
          'oh': {0: (['.vvv.', 'vwwwv', 'vwwwv', '.vvv.'], -2, -3), 1: (['.vv.', 'vwwv', 'vwwv', '.vv.'], -1, -3), 2: (['vv', 'ww', 'ww', 'vv'], -1, -3)}}


def faces(v, f):
    """Which eighth of a turn from us a head looks: 0 at us, 1 to 3 to our right, 4 away, -1 to -3 to our left."""
    a = math.degrees(math.atan2(f.f[1], f.f[0])) - v.yaw
    k = (4 - near((a - 90) / 45)) % 8 - 4
    return k if k > -4 else 4


def _put(p, rows, left, up, x, z, turn):
    if turn < 0:
        wide = max(map(len, rows))
        rows, left = [r.ljust(wide, '.')[::-1] for r in rows], -left - wide + 1
    p.stamp(rows, x + left, z + up)


def glare(cv, v, pose):
    """Two embers in the hood, and a mouth when it has something to say."""
    p = Part(cv, 'glare', edge=None, crease=False)
    f = pose.hood()
    turn = faces(v, f)
    if abs(turn) > 2 or not pose.eye:
        return p
    a, b = pose.middle(49), pose.middle(NECK)
    x, z = v.at(*f(9.6 + a[0] - b[0], 0, a[2] - b[2] + 1.4))
    sx, sz = spot(v, pose.at)
    x, z = near(x + sx), near(z + sz)
    x += {0: 0, 1: -1, 2: 0}[abs(turn)] * (1 if turn > 0 else -1)
    _put(p, *EYES[pose.eye][abs(turn)], x, z + (2 if pose.mouth else 0), turn)
    if pose.mouth:
        _put(p, *MOUTHS[pose.mouth][abs(turn)], x, z + 2, turn)
    return p


# ---- its arms: the blanket hangs over them; its hands are the dark itself
def sleeve(cv, v, pose, side):
    s, e, w = pose.arm(side)
    pts = [mix(s, e, i / 4) for i in range(4)] + [mix(e, w, i / 5) for i in range(6)]
    rings, placed = [], []
    n, m = 20, len(pts) - 1
    for i, q in enumerate(pts):
        u = i / m
        a, b = pts[max(0, i - 1)], pts[min(m, i + 1)]
        way = unit(tuple(y - x for x, y in zip(a, b)))
        down = tuple(-(k == 2) + way[2] * way[k] for k in range(3))
        down = unit(down) if sum(d * d for d in down) > .02 else (-1.0, 0.0, 0.0)
        across = cross(way, down)
        long = 3.4 + 5.2 * math.sin(math.pi * min(1, u * .62 + .08)) * (1 - .5 * abs(way[2]))         # how far it hangs under the arm
        ring = [(math.cos(TAU * k / n), math.sin(TAU * k / n)) for k in range(n)]
        rings.append([(c, sn, u) for c, sn in ring])
        placed.append([tuple(q[j] - down[j] * 2.6 * c + (down[j] * long * -c if c < 0 else 0) + across[j] * (3.6 - .5 * u) * sn for j in range(3)) for c, sn in ring])
    seen = look(v, Frame(s), rings, DEPTH, spot(v, pose.at), placed=placed)
    p = Part(cv, f'{SIDE[side]} sleeve')

    def paint(q):
        if q.cap:
            return '2'
        if q.t > .87 or abs(q.a) > 152 and q.t > .3:
            return 'fgh'[step(q.light, .16, .72)]
        return 'abcde'[step(q.light, .02, .34, .64, .9)]
    _lay(p, seen, paint)
    return p.tidy(gap=0, passes=1), seen


# how a hand is held: (each finger's way from the hand's, in degrees, its length, how far it curls), and the thumb's
HANDS = {'rest': [(-24, 6, -30), (-6, 7, -30), (12, 6.6, -30), (30, 5, -30)],
         'open': [(-58, 6.4, 20), (-22, 8.6, 6), (4, 9, -4), (30, 8, -12), (72, 5.6, -24)],
         'claw': [(-52, 6, 60), (-18, 8.4, 60), (8, 8.6, 50), (34, 7.4, 40), (78, 5.4, -50)],
         'flat': [(-12, 7.4, 0), (-3, 8.6, 0), (6, 8.4, 0), (15, 7, 0), (74, 5, -20)],
         'fist': [(-20, 2.6, 0), (0, 3, 0), (20, 2.6, 0)],
         'wolf': [(5, 10.5, 0), (-6, 10, 4), (-14, 9, 10), (104, 6, -14), (72, 5.6, -10)],                 # two fingers its snout, one its jaw, two its ears
         'howl': [(24, 10.5, 0), (14, 10, -4), (-30, 8.6, 14), (112, 6, -14), (80, 5.6, -10)]}


# its hands lie on his shoulders, out of the dark on both sides: as we see them from the front (0), from a quarter (his near side, his far
# side) and from the side. The fingers point to our right here
FINGERS = {0: ['..44......', '.444555...', '4444OO455.', '444555OO.5', '4444OO555.', '344455OO.5', '.344OO55..', '..3445OO5.', '...33.....'],
           -1: ['444...', '4455..', '44OO5.', '4555O5', '44OO5.', '3455O5', '34OO5.', '.345..']}
FINGERS[1] = FINGERS[2] = FINGERS[0]


def fingers(cv, v, pose, side):
    p = Part(cv, f'{SIDE[side]} hand', edge='O')
    f = pose.boy()
    k = faces(v, f)
    if abs(k) > 2 or abs(k) == 2 and side * k < 0:
        return p
    snap = spot(v, f.o)
    x, z = v.at(*(f(2.4, side * 8.2, 11.4) if k == 0 else f(-1, side * 6.8, 11.4) if abs(k) == 2 else f(-4.4, side * 6.6, 12.4)))       # from a quarter: behind his shoulders, off the toy
    x, z = near(x + snap[0]), near(z + snap[1])
    ours = -side if k == 0 else (1 if k > 0 else -1)        # which way they point: to his middle
    rows = FINGERS[0 if k == 0 else 2 if abs(k) == 2 else 1 if side * k > 0 else -1]
    if k == 0:
        ours = side
    rows = rows if ours > 0 else [r.ljust(max(map(len, rows)), '.')[::-1] for r in rows]
    p.stamp(rows, x - len(rows[0]) // 2, z + 3)
    return p


def hand(cv, v, pose, side):
    """Long fingers of dark, the light along one side of each."""
    p = Part(cv, f'{SIDE[side]} hand', edge='O')
    _, e, w = pose.arm(side)
    how, way = (pose.rp, pose.rw) if side > 0 else (pose.lp, pose.lw)
    (ax, az), (x, z) = v.at(*e), v.at(*w)
    sx, sz = spot(v, pose.at)
    x, z = near(x + sx) + .5, near(z + sz) + .5
    if how == 'none':                                       # it is in the floor: only the hole that it went into is seen
        p.fill(curve([(x + 6.6 * math.cos(math.radians(k)), z + 2.4 * math.sin(math.radians(k)), False) for k in range(0, 360, 30)]), '1')
        p.tone(curve([(x + 4.6 * math.cos(math.radians(k)), z - .3 + 1.2 * math.sin(math.radians(k)), False) for k in range(0, 360, 30)]), 'O')
        return p
    if way is None:
        way = math.degrees(math.atan2(z - az - sz, x - ax - sx))
        if how == 'rest':
            way = -100 if v.c * side > -.1 or abs(v.c) < .3 else -80
    flip = 1 if (v.c * side <= .3) else -1                  # the thumb is on the inner side
    if how in ('wolf', 'howl'):
        flip = 1 if math.cos(math.radians(way)) > 0 else -1
    p.fill(curve([(x + 3.9 * math.cos(math.radians(k)), z + 3.6 * math.sin(math.radians(k)), False) for k in range(0, 360, 45)]), '3')
    for off, long, curl in HANDS[how]:
        a = way + flip * off
        fx, fz = x + 2.2 * math.cos(math.radians(a)), z + 2.2 * math.sin(math.radians(a))
        p.fill(lick(fx, fz, a, long, 3.1, flip * curl, belly=.5), '3')
        p.tone(lick(fx - .5, fz + .7, a, long * .92, 1.3, flip * curl, belly=.5), '5')
    p.tone(curve([(x - 1 + 2.2 * math.cos(math.radians(k)), z + 1 + 2 * math.sin(math.radians(k)), False) for k in range(0, 360, 60)]), '4')
    return p.tidy(gap=2, passes=1)


CANDLE = {1: ['..Y..', '.YXY.', '.vYv.', '..k..', '.WWG.', '.WWG.', '.WGG.'], 2: ['..Y..', '..XY.', '.YXY.', '.YXY.', '.vYv.', '..k..', '.WWG.', '.WWG.', '.WGG.'],
          3: ['..Y..', '.YX..', '.YXY.', 'YXXXY', 'YXXXY', '.vYv.', '..k..', '.WWG.', '.WWG.', '.WGG.']}


def candle(cv, v, pose):
    """The one it has stolen, in its left hand."""
    p = Part(cv, 'candle')
    x, z = v.at(*pose.arm(-1)[2])
    sx, sz = spot(v, pose.at)
    rows = CANDLE[pose.candle]
    p.stamp(rows, near(x + sx) - 2, near(z + sz) + len(rows) + 1)
    return p


def smear(cv, v, pose, side):
    """Where a hand has just come from."""
    p = Part(cv, f'{SIDE[side]} smear', edge=None, crease=False)
    if not pose.before:
        return p
    sx, sz = spot(v, pose.at)
    was, now = pose.before[0].arm(side)[2], pose.arm(side)[2]
    a = pose.at
    far = math.dist(was, now)
    out = [mix(was, now, 1 - (1 - k) * min(1, 24 / max(1, far))) for k in (0, .35, .7, 1)]          # its last 24 px
    bulge = [tuple(q[j] + (q[j] - a[j]) * b * (j < 2) for j in range(3)) for q, b in zip(out, (0, .16, .16, 0))]
    pts = [(x + sx, z + sz) for x, z in (v.at(*q) for q in bulge)]
    if math.dist(pts[0], pts[-1]) < 6:
        return p
    p.fill(ribbon(pts, [1, 4, 7.4, 8]), '3')
    p.tone(ribbon(pts, [.6, 2.4, 4.4, 5]), '4')
    p.tone(ribbon(pts, [.4, 1, 1.8, 2]), '5')
    return p


# ---- the boy
SKULL = turned((-1.4, 4.4, 2.6, 3), (0, 5.8, 3.6, 5), (2, 6.5, 4.8, 6.4), (5, 6.8, 6.2, 7), (8.4, 6.8, 6.9, 7.1), (11.6, 6.2, 6.6, 6.6), (13.4, 4, 4.6, 4.4), (14, 1, 1, 1))
HAIR = turned((1.8, 5.6, 6.2, 6.8), (4.6, 7.4, 8, 8.2), (8.4, 8, 8.9, 8.8), (12, 7.8, 8.8, 8.6), (14.2, 6.4, 7.4, 7.2), (15.6, 4, 4.8, 4.6), (16.2, 1, 1.4, 1.2), n=36)
TUNIC = turned((3.4, 4.6, 4.6, 5.6), (6, 4.2, 4.2, 5.2), (10, 3.8, 3.8, 4.8), (13.4, 3, 3, 3.6))
# his face, pixel by pixel, a string for each row down, as seen from the front (0), his right quarter (1) and side (2): (the rows, the
# column of the first pixel from his middle, the row of the first above his chin)
BROWS = {'scared': {0: (['...k..k...', '.kk....kk.'], -5, 10), 1: (['...k.k.', '.kk...k'], -2, 10), 2: (['..k', 'kk.'], 3, 10)},
         'shut': {0: (['...k..k...', '.kk....kk.'], -5, 9), 1: (['...k.k.', '.kk...k'], -2, 9), 2: (['..k', 'kk.'], 3, 9)},
         'cross': {0: (['.kk....kk.', '...k..k...'], -5, 9), 1: (['.kk...k', '...k.k.'], -2, 9), 2: (['kk.', '..k'], 3, 9)},
         'wide': {0: (['...k..k...', '.kk....kk.'], -5, 11), 1: (['...k.k.', '.kk...k'], -2, 11), 2: (['..k', 'kk.'], 3, 11)}}
# (turned away from us, both his pupils look where he does: the white lies behind them, and there is skin past the far eye)
LOOKS = {'scared': {0: (['.kk....kk.', 'WWi....iWW', 'WWk....kWW', 'T........T'], -5, 7), 1: (['.kk..kk', 'WWi..Wi', 'WWk..Wk', 'T......'], -2, 7), 2: (['kk', 'Wi', 'Wk', 'T.'], 3, 7)},
         'cross': {0: (['kkk....kkk', 'WWi....iWW', 'WWk....kWW'], -5, 7), 1: (['kkk..kk', 'WWi..Wi', 'WWk..Wk'], -2, 7), 2: (['kk', 'Wi', 'Wk'], 3, 7)},
         'wide': {0: (['kkk....kkk', 'WWW....WWW', 'WiW....WiW', 'WWW....WWW'], -5, 8), 1: (['kkk..kk', 'WWW..WW', 'WWi..Wi', 'WWW..WW'], -2, 8), 2: (['kk', 'WW', 'Wi', 'WW'], 3, 8)},
         'shut': {0: (['.kk....kk.', 'k..k..k..k', 'T........T'], -5, 6), 1: (['.kk...kk', 'k..k.k..', 'T.......'], -2, 6), 2: (['.kk.', 'k..k', 'T...'], 2, 6)}}
SAYS = {'small': {0: (['.xx.', 'x..x'], -2, 3), 1: (['.xx.', 'x..x'], 0, 3), 2: (['.xx', 'x..'], 4, 3)},
        'open': {0: (['.kk.', 'kxxk', '.kk.'], -2, 3), 1: (['.kk.', 'kxxk', '.kk.'], 0, 3), 2: (['.xx', 'xkk', '.xx'], 4, 4)},
        'wail': {0: (['.kkkk.', 'kWWWWk', 'kxxxxk', '.kxxk.'], -3, 4), 1: (['.kkkk', 'kWWWk', 'kxxxk', '.kkk.'], -1, 4), 2: (['.xx', 'xWW', 'xkk', '.xx'], 4, 4)}}


def tipped(v, h, rows, left, up, turn):
    """How far a feature goes along as he nods, seen from the side: his hair turns with his head, and hung over his eye."""
    if abs(turn) != 2:
        return 0, 0
    a, b = left + max(map(len, rows)) / 2, up - len(rows) / 2
    (x0, z0), (x1, z1) = v.at(*h(0, 0, 0)), v.at(*h(a, 0, b))
    return near(x1 - x0 - (a if turn > 0 else -a)), near(z1 - z0 - b)


def skin(s, turn=0):
    return 'qrs'[step(s.light + (.34 if turn > 0 and abs(s.a) < 100 else 0), -.02, .3)]          # a face turned from the light isn't in the dark


def beside(a):
    """The same, seen from the side: it is cut clear of his eye, a short lock lies before his ear, and the ear is free."""
    jag = 1.7 * abs(((a / 19 + .3) % 1) * 2 - 1)
    a = abs(a)
    return 11.5 + jag * .6 if a < 80 else 7.4 if a < 98 else 8.6 if a < 126 else 1.9 + jag * .6


EAR = ['.qq.', 'qrrq', 'qrq.', '.q..'], -4, 7                # from the side


def hairline(a):
    """How low his hair comes, so far round from his brow: she cuts it, and not evenly."""
    jag = 1.7 * abs(((a / 19 + .3) % 1) * 2 - 1)
    a = abs(a)
    return 10.4 + jag * .8 if a < 68 else 5.4 if a < 88 else 6.6 if a < 104 else 1.9 + jag * .6


# the toy, painted like his sister: her long tail of hair, her blue gambeson, the tabard and its crest, boots too big for her, a wooden sword
TOY = {0: (['..JKKJ...', '.JKKJJJJ.', '.JJJJJJJJ', '.IrrrI.JI', '.rirqr.JI', '.rrrrq..I', '..FGF....', 'KFGGGFF..', 'KFGHGFF..', 'Kr.G.r...', 'K.F.F....', '..I.I....', '.JI.JI...'], -4, 13),
       1: (['..JKKJ..', '.JKKJJJJ', 'JJJJJJJr', 'JI.JJrir', 'JI.rrrrr', 'I..qrrrr', '...FFGG.', '..FFGGGK', '..FFGGHK', '..ErFGrK', '...F..FK', '...I..I.', '...JI.JI'], -5, 13),
       2: (['..JKKJ.', '.JKKJJ.', 'JJJJJJr', 'JI.JJri', 'JI.Jrrr', 'I...qrr', '...FFG.', '..FFFGK', '..EFFrK', '...FFGK', '...F.FK', '...I.I.', '...JIJI'], -4, 13)}


TOES = {0: ['.rs..sr.', 'srss.srs', 'sqsqsqsq'], 1: ['.rs.sr.', 'srs.srs', 'qsqsqsq'], 2: ['.rss', 'srss', 'sqsq']}


def toes(cv, v, pose, turn):
    """All that is seen of him under the blanket."""
    p = Part(cv, 'legs')
    q = pose.frame(0)(17.6 * pose.wide, 0, 0)
    x, z = v.at(*q)
    x, z = near(x), near(z)
    _put(p, TOES[abs(turn)], {0: -4, 1: -4, 2: -1}[abs(turn)], 3, x, z, turn)
    return 200, p


def boy(cv, v, pose):
    """-> [(how near it is, the part)]"""
    f, out = pose.boy(), []
    snap = spot(v, f.o)
    turn = faces(v, pose.head())
    ahead = v.near(*f.f[:2])

    def key(q):
        return v.near(q[0], q[1]) + DEPTH * q[2]
    if abs(turn) > 2:
        return []
    if pose.lump > .6:
        return [toes(cv, v, pose, turn)] if pose.look_ != 'none' else []
    legs = Part(cv, 'legs')
    for side in (1, -1):
        go = pose.step[0 if side > 0 else 1]
        a, b = f(0, side * 2.6, 5.4), f(go, side * 2.8, .9 + max(0, abs(go) - 2) * .3)
        (x0, z0), (x1, z1) = v.at(*a), v.at(*b)
        x1, z1 = near(x1 + snap[0]), near(z1 + snap[1])
        legs.fill(ribbon([(x0 + snap[0], z0 + snap[1]), (x1 + .2, z1 + .4)], [3.4, 3]), 'q')
        across = f.f[0] * v.c + f.f[1] * v.s
        if abs(across) < .4:
            legs.stamp(['.r.', 'srs'] if side * v.s < 0 else ['.r.', 'srs'], x1 - 1, z1 + 1)
        else:
            legs.stamp(['.rr', 'srss'] if across > 0 else ['.rr.', 'ssrs'], x1 - (1 if across > 0 else 2), z1 + 1)
    out.append((key(f(1, 0, 2)) + 3, legs))
    body = Part(cv, 'tunic')

    def dress(s):
        if abs(s.a + 38) < 24 and 5 < s.t < 8.4:
            return 'D'
        return 'ABC'[step(s.light, .1, .66)]
    _lay(body, look(v, f, TUNIC, DEPTH, snap), dress)
    out.append((key(f(0, 0, 8)) + 4, body.tidy(gap=0, passes=1)))
    h = pose.head()
    hs = spot(v, h.o)
    face_ = Part(cv, 'head')
    _lay(face_, look(v, h, SKULL, DEPTH, hs), lambda s: skin(s, turn))
    face_.tidy(gap=0, passes=1)
    x, z = v.at(*h(0, 0, 0))
    x, z = near(x + hs[0]) - (turn < 0), near(z + hs[1]) - {0: 2, 1: 2, 2: 0}[abs(turn)]       # (mirrored, a pixel's left edge is its right one)
    for q in (BROWS[pose.look_], LOOKS[pose.look_], SAYS[pose.says]):
        dx, dz = tipped(v, h, *q[abs(turn)], turn)
        _put(face_, *q[abs(turn)], x + dx, z + dz, turn)
    if abs(turn) == 2:
        _put(face_, *EAR, x, z, turn)
    for k in range(pose.tears):                                 # they run down from the outer corners
        for left in {0: (-5, 4), 1: (-2,), 2: (3,), -1: (2,), -2: (-3,)}[turn]:
            face_.dot(x + left, z + 4 - k, 'T' if k % 3 == 0 else 't')
    top = key(h(0, 0, 7)) + 5
    out.append((top, face_))
    hair = Part(cv, 'hair')
    for a, b, w in (((-2, 1.4, 14.6), (-5.4, 4, 18.4), 4), ((1, -2, 14.8), (-.6, -5.6, 17.6), 3.8), ((-6, -2, 9), (-10.4, -3.4, 8.4), 4)):
        (x0, z0), (x1, z1) = v.at(*h(*a)), v.at(*h(*b))
        if math.dist((x0, z0), (x1, z1)) > 2:
            hair.fill(lick(x0 + hs[0], z0 + hs[1], math.degrees(math.atan2(z1 - z0, x1 - x0)), math.dist((x0, z0), (x1, z1)), w, .2), 'l')

    def mop(s):
        if s.t < (beside(s.a) if abs(turn) == 2 else hairline(s.a)):
            return None
        return 'klmn'[step(s.light + .16 * math.sin(math.radians(s.a) * 8 + .4 * s.t), .04, .5, .88)]
    _lay(hair, look(v, h, HAIR, DEPTH, hs), mop, crease=False)
    out.append((top + .1, hair.tidy(gap=0, passes=1)))
    toy = Part(cv, 'toy')
    k = clamp(faces(v, f), -2, 2)
    if pose.toy is None:                                    # from a quarter he holds her a little lower, clear of his chin and of all the hands
        q = f(9.4, (1.4 if k > 0 else -1.4), .8) if abs(k) == 1 else f(6.4, 0, 2.4)
    else:
        q = f(*pose.toy[:3])
    x, z = v.at(*q)
    x, z = near(x + snap[0]), near(z + snap[1])
    _put(toy, *TOY[abs(k)], x, z, k)
    out.append((top + 1 if pose.toy is None else key(q) + 12, toy))
    for side in (1, -1):
        arm = Part(cv, f'{SIDE[side]} arm')
        s, w = f(0, side * 4.6, 11.4), (f(7.4, side * 3.4, 5.6) if pose.toy is None else f(pose.toy[0] + 1, side * 3.4, pose.toy[2] + 3))
        e, up = mix(s, w, .5), clamp((w[2] - 14) / 8, 0, 1)             # held up high, they go past his face
        wide = 1.8 + 5.4 * up
        e = e[0] + f.r[0] * side * wide - f.f[0] * (1 - up), e[1] + f.r[1] * side * wide - f.f[1] * (1 - up), e[2] - 1.6
        pts = [(a + snap[0], b + snap[1]) for a, b in (v.at(*q) for q in (s, e, w))]
        arm.fill(ribbon(pts, [3.4, 3.4, 3]), 'B')
        arm.tone(ribbon([(a - .5, b + .8) for a, b in pts], [1.4, 1.4, 1.2]), 'C')
        if pose.toy is None and abs(k) == 1:                # his sleeves go behind her, his fingers come round her
            fist = Part(cv, f'{SIDE[side]} fist', edge=None, crease=False)
            near_ = side * k > 0
            fist.stamp(['ss', 'rq'] if near_ else ['s', 'q'], x + (-3 if near_ else 3) * (1 if k > 0 else -1) - (1 if near_ == (k < 0) else 0), z + 5)
            out.append((top + .6 + .1 * side, arm))
            if arm.name not in pose.gone:
                out.append((top + 1.3, fist))
            continue
        arm.stamp(['ss', 'rq'], near(pts[-1][0]) - 1, near(pts[-1][1]) + 1)
        out.append((top + 1.2 + .1 * side - 3 * up, arm))
    return out


def hidden(cv, p, seen, pose, key):
    """What the blanket hangs over isn't seen. (Where the cloth cuts it off no line runs.)"""
    soft = Part(cv, '').mask
    for (x, y), s in seen.items():
        if s.near > key and open_at(s, pose) <= 0:
            q = cv.cx + x, cv.gy - 1 - y
            if 0 <= q[0] < cv.w and 0 <= q[1] < cv.h:
                p.mask.putpixel(q, 0)
                soft.putpixel(q, 255)
    p.soft = soft
    return p


def layers(draw, pose):
    parts = [p for p in draw(pose) if p]
    return compose(parts, DARK, least=((3, 'edcba'),))


def ink(draw, pose):
    return flat(layers(draw, pose), PAL)
