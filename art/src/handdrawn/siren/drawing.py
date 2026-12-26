"""How the Siren is drawn. Her body, arms and tail are solids laid out once (their lacing, their scales) and seen from all eight sides, so the
light always falls from the upper left; her hair, her fins and the flag are the pen's; her face and her hands are placed pixel by pixel."""
import copy
import math

from handdrawn.mirrorknight.drawing import lay as _lay
from handdrawn.pip.drawing import along, faces, tube
from handdrawn.sentinel.drawing import spot
from lib.pen import AROUND, Canvas, Part, compose, curve, flat, lick, minus, patches, ribbon
from lib.plate import Frame, look, step, turned, unit

from .palette import DARK, PAL
from .skeleton import DEPTH, FLY, SEAT, clamp, mix, near, staff_of, staged

W, H, CX, GY = 160, 172, 80, 130                    # the cell, the rock's middle and the water's row
TAU = 2 * math.pi
SIDE = {1: 'right', -1: 'left'}


def canvas():
    return Canvas(W, H, CX, GY)


def inked(mask):
    x0, y0, x1, y1 = mask.getbbox() or (0, 0, 0, 0)
    px = mask.load()
    return [(x, y) for y in range(y0, y1) for x in range(x0, x1) if px[x, y]]


def whole(p):
    """In one piece: a tip thinner than a pixel leaves crumbs behind."""
    for crumb in patches(inked(p.mask), AROUND)[1:]:
        for q in crumb:
            p.mask.putpixel(q, 0)
    return p


# ---- the rock: black, wet, the same from everywhere, for it is she who turns. (She sits on its top; it is a picture of its own, things.py)
ROCK = """-11,20! -8.6,23! -3,22.4 2,24! 7,22.8 11.6,23! 14,19! 13.4,15.6! 17.4,14! 19,9.4! 18,7! 21.6,5! 23.4,-.6! 18,-3.6 11,-5.6! 4,-5.4 -2,-7!
 -9,-5.6 -15,-6! -20,-3 -23.6,-1! -22,4.4! -18.6,6! -19,11! -15.4,13! -14.6,17!"""
FACETS = [('S', '-11,20! -8.6,23! -3,22.4 2,24! 7,22.8 11.6,23! 14,19! 8,18 2,18.8! -5,17.8!'), ('P', '-9.4,20.6! -7.8,22.4! -2.6,21.6 2.2,23.2! 7,21.8 11,22! 11.6,20! 4,19.6 -3,19.2!'),
          ('Q', '-8.4,21! -7.4,22.4! -3.4,21.6! -5,20.4!'), ('Q', '1,23! 4,22.8! 5.4,21.4! 1.4,21.8!'),
          ('S', '-14.6,17! -11,19.6! -5.4,17.4! -7,11! -10,7.4! -9,2! -12,-1! -18.6,1! -18,6! -18.4,10.6! -15,13!'), ('P', '-13.8,16.6! -11,18.6! -7,17! -8.6,12! -12.6,11.6!'),
          ('Q', '-13.2,16.4! -11,18! -9.4,17! -11.4,14!'), ('P', '-18,10! -13,10.4! -11.4,6.6! -13,2.6! -17.4,4.6!'), ('Q', '-17.4,9.4! -14,9.8! -13.4,7.4! -16.8,6.6!'),
          ('P', '-21.6,3.4! -17,4.6! -13.4,1! -16,-2! -21.4,-.6!'), ('S', '-4,16.6! 2,17.8! 6.4,16.8! 7.6,10! 4.6,5! 6,-1! 0,-3! -6,-1! -8,4! -6,9!'),
          ('P', '-3,15.4! 2,16.4! 3.4,12! 0,8.6! -4.4,9.4!'), ('Q', '-2.4,14.8! .6,15.4! .4,12.6! -2.6,12!'), ('P', '-6,3.6! -1,6! 2,2! -1.6,-1.6! -6,0!'),
          ('S', '9,17! 13,17.4! 12.6,14! 16.6,12.4! 17.4,9! 13,6! 9.4,9.4!'), ('P', '9.8,16! 12.4,16.4! 12,13! 10,11.4!'), ('P', '12.6,11.6! 16,11.2! 16.4,9! 13.4,8!'),
          ('S', '9,4.6! 15,5.6! 20.4,3.6! 21,0! 14,-2.4! 8.6,-1!'), ('P', '10,3.6! 15,4.6! 18,2.6! 13,.6!')]
WEED = [('H', (-15, 12), (-16.4, 7), (-15.4, -1)), ('I', (-14.4, 11), (-15.4, 6), (-14.4, .6)), ('H', (15.4, 8), (17, 3), (16.4, -2)), ('I', (6, 5), (5.4, 1), (7, -3)), ('H', (-7, 6), (-8, 2), (-6.6, -3))]
WET = [(-8, 22.4), (-7, 22.4), (3, 23.2), (-13, 16.6), (-12, 17.4), (-17, 9.4), (-16, 9.6), (-2, 15), (-20.6, 3), (10.6, 16), (13.4, 11.4), (13, 4)]


def rock(cv):
    from lib.pen import points
    p = Part(cv, 'rock')
    p.fill(curve(points(ROCK)), 'R')
    for ch, line in FACETS:
        p.tone(curve(points(line)), ch)
    for ch, *way in WEED:
        p.tone(ribbon(way, [2.6, 2.2, 1.2]), ch)
    for x, z in WET:
        p.dot(x, z, 'D')
    return p.tidy(gap=0, passes=1)


# ---- her body: a bodice laced in front, a blouse open at the neck, pearls. Its rows: (how high above her hips, to the front, to the back, to each side)
ROWS = [(-2.6, 5.4, 6, 6.4), (-1, 6.4, 6.8, 7.6), (1.6, 6, 6.6, 7.5), (4.4, 4.8, 5, 6), (7.4, 4, 4, 4.9), (10, 5, 4.2, 5.6), (12.6, 5.8, 4.3, 6.3), (15, 5, 4.3, 6.7), (17.4, 3.7, 3.8, 5.9), (19, 2.6, 2.7, 3.2), (20.6, 2.2, 2.4, 2.4), (23, 2.2, 2.4, 2.3)]


def dress(s, pose):
    t, a, lit = s.t, abs(s.a), s.light
    if t < 4.2 - 3.4 * max(0, 1 - a / 34) - 2.4 * max(0, 1 - (180 - a) / 40):
        return scale(t / 3.1, s.a / 45, lit)
    if t > 18.8 or a < along([(13.4, 0), (15, 16), (17.4, 34), (18.8, 80)], t) and t > 13.4:
        if pose.voice > .3 and t > 17.6 and a < 70:                             # her throat, alight
            return 'U' if pose.voice > .75 and a < 30 else 'V' if a < 44 else 'T'
        return 'ghij'[step(lit, -.05, .34, .8)] if t < 20 else 'fghi'[step(lit, .1, .5, .9)]
    if t < 11.2:
        if a < 7 and t < 10.4 or a > 173 and t < 9:
            return 'b' if int(t * .8) % 2 else 'C'
        if t > 10:
            return 'C'
        return 'ABC'[step(lit, .16, .74)]
    return 'abc'[step(lit, .08, .56)]


def body(cv, v, pose):
    rings = turned(*ROWS, n=28)
    placed = [[pose.body(q[0], q[1], q[2]) for q in r] for r in rings]
    base = pose.hips()
    p = Part(cv, 'body')
    seen = look(v, base, rings, DEPTH, spot(v, pose.at), caps=False, placed=placed)
    _lay(p, seen, lambda s: dress(s, pose))
    p.tidy(gap=0, passes=1)
    sx, sz = spot(v, pose.at)
    for i in range(-4, 5):                                                      # her pearls hang in a bow
        a = math.radians(i * 23)
        t = 18 - 4.6 * max(0, math.cos(a)) ** 2
        q = pose.body(5 * math.cos(a), 5.8 * math.sin(a), t)
        if v.near(*q[:2]) - v.near(*pose.body(0, 0, t)[:2]) > .4:
            x, z = v.at(*q)
            p.dot(near(x + sx) + .5, near(z + sz) - .5, 'W' if i % 2 == 0 else 'Y')
    return p


# ---- her tail: scales, laid out along it once
GIRTH = [(0, 6.4), (.16, 6.8), (.32, 6.3), (.5, 5.2), (.68, 4), (.84, 3), (1, 2.2)]
LONG = 52.0


def scale(row, col, light, end=False):
    """A tone of a field of round scales, each over the next one: darker where one ends."""
    k, r = row % 1, int(math.floor(row))
    c = (col + .5 * (r % 2)) % 1
    edge = k < .46 - .52 * abs(2 * c - 1)
    tone = step(light, -.1, .3, .78) - edge
    return ('uvwx' if end else 'pqrst')[clamp(tone + (0 if end else 1), 0, 3 if end else 4)]


def scales(s):
    ragged = .80 + .04 * math.sin(math.radians(s.a) * 5)
    return scale(-s.t * LONG / 3.1, s.a / 45, s.light - (.1 if s.t < ragged else 0), s.t > ragged)


def tail(cv, v, pose):
    pts = pose.tail_at(18)
    rings, placed = tube(pts, [along(GIRTH, i / 18) for i in range(19)], n=20)
    p = Part(cv, 'tail')
    seen = look(v, Frame(pts[0]), rings, DEPTH, spot(v, pose.at), caps=False, placed=placed)
    _lay(p, seen, scales)
    return p.tidy(gap=0, passes=1)


# its fin, half of it: (how far along, how far out), a corner where it is torn
HALF = [(-1.4, 1.8, 0), (2.4, 4.2, 0), (7, 8.4, 0), (12, 13.4, 0), (18, 17, 1), (15.6, 12.4, 1), (17.4, 11, 1), (13.6, 8, 1), (14.4, 5.6, 1), (10, 3, 0), (8.4, 0, 1)]


def fin(cv, v, pose, name):
    """Seen broad from everywhere: it is what shows that she is one of the sea."""
    p = Part(cv, 'fin', edge='O')
    pts = pose.tail_at(18)
    sx, sz = spot(v, pose.at)
    x0, z0 = v.at(*pts[-1])
    a = math.radians(pose.fin.get(name, 150) if isinstance(pose.fin, dict) else pose.fin)
    lap = min(1.15, pose.sway) * math.sin(TAU * (pose.flow - .42))
    a += .16 * lap
    d, e = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
    wide = .74 * pose.spread * (1 + .1 * lap)

    def at(q, b):
        curl = .012 * lap * q * q
        b = b * wide
        return x0 + sx + d[0] * q + e[0] * (b + curl), z0 + sz + d[1] * q + e[1] * (b + curl)
    line = [(*at(q, b), c) for q, b, c in HALF] + [(*at(q, -b), c) for q, b, c in HALF[-2::-1]]
    p.fill(curve(line), 'v')
    for b, ch, w in ((13, 'w', 2.6), (-13, 'w', 2.6), (6, 'w', 1.6), (-6, 'w', 1.6)):
        p.tone(ribbon([at(2, b * .12), at(8, b * .56), at(15, b)], [.8, w, w * .8]), ch)
    for b in (9.6, -9.6, 3.4, -3.4):
        p.tone(ribbon([at(2, b * .1), at(8, b * .5), at(14, b)], [.6, 1, 1]), 'u')
    for b in (15, -15, 9, -9):
        p.tone(ribbon([at(12.4, b * .8), at(17, b * 1.04)], [1.3, 1.3]), 'x')
    p.tone(ribbon([at(-2, 0), at(4, 0)], [5, 2.4]), 'u')
    return whole(p.tidy())


# ---- her hair floats as if she were still under water: two streams, one over her right shoulder, one over her left, that part into locks only near
# their ends; as she sings all of it stands out round her. A lock: its root (which way round her head, 0 ahead, 90 her right; how high; how far out); the
# stream it is in, and how far beside its middle (degrees); how long and wide it is; the way it stands as she sings (round, up)
BACK = [(150, 6.4, 6.4, 0, 20, 44, 6.2, 172, 74), (120, 5.4, 6.6, 0, 10, 52, 6.6, 146, 50), (104, 3.6, 7, 0, -2, 50, 6.6, 126, 26), (96, 1.4, 7.4, 0, -18, 45, 6.2, 104, 4), (92, -1.4, 7.4, 0, -36, 38, 5.6, 92, -18),
        (180, 6.6, 6, 1, 22, 34, 6, 190, 80), (214, 5.4, 6.6, 1, 10, 42, 6.4, 214, 54), (246, 3.6, 7, 1, -6, 40, 6.2, 234, 30), (264, 1.4, 7.4, 1, -26, 35, 5.8, 256, 6), (268, -1.4, 7.4, 1, -44, 30, 5.2, 268, -16)]
STREAMS = [(6, 36, 0.0), (-6, 32, 2.4)]                                         # how high each flows, how much it winds, its beat
# the way they flow, round her: on every picture away from the flag, the same water going by
FLOWS = {'down': (112, 128), 'down-side': (126, 152), 'side': (172, -172), 'up-side': (-158, 168), 'up': (112, 136), 'up-side-left': (126, 150), 'side-left': (168, -168), 'down-side-left': (106, 122)}
FRONT = [(80, .4, 8.4, 0, 0, 28, 4.4, 74, -30), (-80, .4, 8.4, 1, 0, 26, 4.4, -74, -30)]                     # the two before her shoulders
STEPS = 18


def turnto(a, b, k):
    """The angle k of the way from a to b, the short way."""
    return a + ((b - a + 180) % 360 - 180) * k


def lock(v, pose, spec, name, front=False):
    """A lock's points as they are seen, how wide it is at each, and how near to us it lies."""
    az, high, out, which, off, long, wide, round_, stands = spec
    rise, winds, beat = STREAMS[which]
    to = FLOWS[name][which]
    h, now = pose.head(), pose.head().o
    turn = math.degrees(math.atan2(h.f[1], h.f[0])) if abs(pose.pitch) < 60 else pose.turn      # (a nod doesn't swing it all round)
    a = math.radians(az)
    f, r, z = h(math.cos(a) * out, math.sin(a) * out, high)
    pts, w, depth, go = [], [], 0, long / STEPS
    fl, fan = clamp(pose.float_, 0, 1), clamp(pose.fan, 0, 1.2)
    sx, sz = spot(v, pose.at)
    for i in range(STEPS + 1):
        t = i / STEPS
        then = pose.past(pose.late * 1.7 * t).head().o
        lag = [(p - q) * min(1, 1.3 * t) for p, q in zip(then, now)]
        far = math.hypot(*lag)
        if far > (most := 5 if front else 24):                                   # (they can't be drawn out for ever)
            lag = [q * most / far for q in lag]
        q = f + lag[0], r + lag[1], max(.6, z + lag[2])
        x, u = v.at(*q)
        pts.append((x + sx, u + sz))
        depth += v.near(q[0], q[1])
        w.append(max(.9, wide * (.8 + .2 * min(1, t * 5) if t < .2 else (1 - (t - .2) / .8) ** .8)))
        wave = math.sin(TAU * (pose.flow - .92 * t) - beat - .016 * off)
        if front:                                                               # they hang before her shoulders, in waves
            el = -84 + 9 * wave + fan * 46 * t
            side = az + 26 * math.cos(TAU * (pose.flow - 1.1 * t) - beat) * (.4 + .6 * t) * (1 - .5 * fan)
        else:
            el = rise + off * (.35 + .65 * t) + winds * pose.wave * wave * min(1, .25 + t * 1.4) * (1 - .3 * t)
            side = turnto(az, to + .3 * off * (1 if which else -1), min(1, .2 + 2.2 * t))
            b = math.radians(side + turn)                                       # (what flows away from us goes up on the picture as it is, so it rises less)
            el = 46 * math.tanh((el - 27 * (math.cos(b) * v.s - math.sin(b) * v.c)) / 46)
            loud = stands + 16 * wave * t
            el, side = mix(el, loud, min(1, fan)), turnto(side, round_ + 10 * wave * t, min(1, fan))
            hang = (-40 if i < 2 else -84) + 6 * wave * t
            el = mix(hang, el, fl)
            side = turnto(az, side, fl)
        el, side = math.radians(el), math.radians(side + turn)
        flat_ = math.cos(el) * (1 if fl > .3 or front else .5)
        f, r, z = f + math.cos(side) * flat_ * go, r + math.sin(side) * flat_ * go, z + math.sin(el) * go
    return pts, w, depth / (STEPS + 1), which


def lit(pts, by):
    """A line pushed to its side towards the light, whichever way it runs (by less than 0: into its shade)."""
    out = []
    for i, (x, z) in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
        d = math.dist(a, b) or 1
        nx, nz = (a[1] - b[1]) / d, (b[0] - a[0]) / d
        far = by * clamp(1.5 * (nx * -.6 + nz * .8), -1, 1)
        out.append((x + nx * far, z + nz * far))
    return out


def strand(p, pts, w, deep):
    """One lock on a part that holds many: a darker line round it, its body, its light. deep: how far back it lies, 0 or 1: a step darker."""
    a, b, c, d = 'O123' if deep else '1234'                                     # (its line, its shade, itself, its light)
    n = len(pts)
    p.fill(ribbon(pts, [q + 1.3 for q in w]), a)
    p.fill(ribbon(pts, w), c)
    p.tone(ribbon(lit(pts, -w[4] * .3), [q * .4 for q in w]), b)
    p.tone(ribbon(lit(pts[:n * 5 // 6], w[4] * .24), [q * .34 for q in w[:n * 5 // 6]]), d)
    p.tone(ribbon(pts[-6:], [.8, 1.2, 1.4, 1.4, 1.2, .8]), '4')
    if not deep:
        p.tone(ribbon(lit(pts[2:n // 2 + 1], w[4] * .28), [min(1.2, q * .2) for q in w[2:n // 2 + 1]]), '5')
        p.tone(ribbon(pts[-5:], [1, 1, 1, 1, .8]), '5')
    return p


def hair(cv, v, pose, name, behind):
    """The locks that lie on the far side of her, or on ours."""
    lines = [lock(v, pose, s, name) for s in BACK]
    middle = v.near(*pose.body(0, 0, 14)[:2])
    p = Part(cv, 'hair behind' if behind else 'hair', edge='O')
    mine = [q for q in lines if (q[2] <= middle) == behind]
    if not mine:
        return p
    for a, b in zip(lines, lines[1:]):                                          # the dark they are full of
        if a in mine and b in mine and a[3] == b[3]:
            n = STEPS * (11 if pose.float_ > .4 else 15) // 18
            p.fill([*a[0][:n], *b[0][:n][::-1]], '1')
    order = sorted(mine, key=lambda q: q[2])
    for k, q in enumerate(order):
        strand(p, q[0], q[1], k < len(order) // 3)
    return whole(p.tidy())


def fringe(cv, v, pose, side, name):
    p = Part(cv, f'{SIDE[side]} lock', edge='O')
    pts, w, n, _ = lock(v, pose, FRONT[0 if side > 0 else 1], name, True)
    p.fill(ribbon(pts, w), '3')
    p.tone(ribbon(lit(pts, -w[4] * .3), [q * .4 for q in w]), '2')
    p.tone(ribbon(lit(pts[:-3], w[4] * .2), [q * .3 for q in w[:-3]]), '4')
    p.tone(ribbon(lit(pts[2:10], w[4] * .24), [1] * 8), '5')
    return whole(p.tidy()), n


# ---- her arms: a full sleeve to the elbow, torn, then bare; hands with skin between the fingers
SLEEVE = [(0, 2.9), (.12, 3.7), (.3, 3.8), (.44, 3.4), (.5, 2.5), (.58, 1.9), (.8, 1.8), (1, 1.5)]


def arm(cv, v, pose, side, far=False):
    s, e, w = pose.arm(side)
    pts = [mix(s, e, i / 6) for i in range(6)] + [mix(e, w, i / 6) for i in range(7)]
    n = len(pts) - 1
    rings, placed = tube(pts, [along(SLEEVE, i / n) for i in range(n + 1)], n=18)
    p = Part(cv, f'{SIDE[side]} arm')
    seen = look(v, Frame(s), rings, DEPTH, spot(v, pose.at), placed=placed)

    def paint(q):
        torn = .5 + .035 * math.sin(math.radians(q.a) * 4)
        if q.t < torn:
            return 'A' if q.t > torn - .05 else 'abc'[step(q.light, .08, .56)]
        return 'fghi'[step(q.light, -.1, .26, .8)]
    _lay(p, seen, paint)
    p.tidy(gap=0, passes=1)
    return p


FIST = ['.hi.', 'hiji', 'ghih', '.gg.']
REST_ = ['.hii.', 'hijih', 'ghhg.']


def hand(cv, v, pose, side):
    p = Part(cv, f'{SIDE[side]} hand')
    how, way = (pose.rp, pose.rw) if side > 0 else (pose.lp, pose.lw)
    _, e, w = pose.arm(side)
    sx, sz = spot(v, pose.at)
    (ax, az), (x, z) = v.at(*e), v.at(*w)
    x, z = near(x + sx), near(z + sz)
    if how == 'fist':
        return p.stamp(FIST, x - 2, z + 2)
    if way is None:
        way = math.degrees(math.atan2(z - az - sz, x - ax - sx))
    a = math.radians(way)
    if how == 'rest':
        rows = REST_ if math.cos(a) >= 0 else [r[::-1] for r in REST_]
        return p.stamp(rows, x - 2, z + 1)
    # open: four fingers and the skin between them, spread like a fin
    wide, long = {'open': (25, 6.6), 'flat': (11, 6.2), 'claw': (30, 6)}[how]
    tips = []
    for i, (off, l) in enumerate(((-1.5, .82), (-.5, 1), (.5, 1), (1.5, .84))):
        b = a + math.radians(off * wide)
        tips.append((x + .5 + math.cos(b) * long * l, z - .5 + math.sin(b) * long * l))
    m = x + .5, z - .5
    web = [(m[0] - math.sin(a) * 1.6 - math.cos(a), m[1] + math.cos(a) * 1.6 - math.sin(a))]
    for i, t in enumerate(tips[::-1]):
        web.append(t)
        if i < 3:
            web.append(mix(m, mix(t, tips[::-1][i + 1], .5), .66))
    web.append((m[0] + math.sin(a) * 1.6 - math.cos(a), m[1] - math.cos(a) * 1.6 - math.sin(a)))
    p.fill([(q[0], q[1]) for q in web], 'w' if side else 'w')
    for t in tips:
        p.fill(ribbon([m, mix(m, t, .6), t], [1.7, 1.3, 1.1]), 'h')
    p.fill(curve([(m[0] + 1.9 * math.cos(math.radians(q)), m[1] + 1.9 * math.sin(math.radians(q)), False) for q in range(0, 360, 45)]), 'h')
    p.tone(ribbon([mix(m, tips[1], .05), mix(m, tips[1], .8)], [1.6, 1]), 'i')
    p.tone(ribbon([mix(m, tips[2], .05), mix(m, tips[2], .7)], [1.6, 1]), 'i')
    return whole(p)


# ---- the white flag: a staff of driftwood, and a torn piece of sailcloth on it
CLOTH = 20, 13                                      # how long it flies, how high it is
SLACK = 8                                           # and how wide it hangs when there is no wind


def flies(v, pose, name):
    """The top of the staff on the picture, the way the staff goes, and the way the cloth flies from it: across it, to the side that this view has it."""
    a, b, _ = staff_of(pose)
    sx, sz = spot(v, pose.at)
    (x0, z0), (x1, z1) = v.at(*a), v.at(*b)
    x0, x1, z0, z1 = x0 + sx, x1 + sx, z0 + sz, z1 + sz
    long = math.dist((x0, z0), (x1, z1)) or 1
    u = (x1 - x0) / long, (z1 - z0) / long
    if pose.streams:                                                            # it streams after the staff as she strikes with it
        d = v.at(*pose.hips().way(*unit(pose.streams)))
        n = math.hypot(*d) or 1
        k = max(.45, min(1, n)) / n
        return (x0, z0), (x1, z1), u, (d[0] * k, d[1] * k), 1 if d[0] > 0 else -1
    way = pose.fly or FLY[name]
    d = way * mix(1, abs(u[1]), .8), -way * u[0] * .8
    n = math.hypot(*d) or 1
    return (x0, z0), (x1, z1), u, (d[0] / n, d[1] / n), way


def flag(cv, v, pose, name):
    """-> [the cloth, the staff]"""
    (x0, z0), (x1, z1), (ux, uz), (dx_, dz_), way = flies(v, pose, name)
    n = CLOTH[0]
    top, low = [], []
    slack = clamp(pose.droop, 0, 1)
    for i in range(n + 1):
        t = i / n
        k = TAU * (pose.flow * 2 - .85 * t)
        roll = math.sin(k) * (1.1 + 1.5 * pose.wind) * min(1, t * 2.4)
        go = i * (.94 - .1 * abs(math.cos(k)))
        flown = dx_ * go - dz_ * roll, dz_ * go + dx_ * way * roll * way - 1.6 * t * t
        hangs = (way * SLACK * math.sin(t * math.pi * .62) * .8, -15 * t ** 1.25)
        dx, dz = mix(flown, hangs, slack)
        root = x1 - ux * 1.0, z1 - uz * 1.0
        foot = x1 - ux * (CLOTH[1] + 1), z1 - uz * (CLOTH[1] + 1)
        top.append((root[0] + dx, root[1] + dz))
        low.append((foot[0] + dx * mix(.96, .72, slack), foot[1] + dz * mix(1, .52, slack) + 4 * t * slack + .9 * t))
    cloth = Part(cv, 'cloth')
    end = [mix(top[-1], low[-1], k) for k in (.3, .52, .74)]
    back = [(-dx_ * k, -dz_ * k) for k in (mix(5, 1.4, slack), 1.6)]
    torn = [(end[0][0], end[0][1], True), (end[1][0] + back[0][0], end[1][1] + back[0][1], True), (end[2][0] + back[1][0], end[2][1] + back[1][1], True)]
    line = [(*q, i in (0, n)) for i, q in enumerate(top)] + torn + [(*q, i in (0, n)) for i, q in list(enumerate(low))[::-1]]
    cloth.fill(curve(line, n=3), 'X')
    for i in range(n):                                                          # its folds: light where it swells, grey where it falls away
        t = i / n
        k = math.cos(TAU * (pose.flow * 2 - .85 * t)) if slack < .5 else math.sin(t * 9 + 1)
        ch = 'W' if k < -.35 else 'X' if k < .5 else 'Y'
        cloth.tone([top[i], top[i + 1], low[i + 1], low[i]], ch)
    if slack < .5:
        cloth.tone(ribbon([(q[0] + ux, q[1] + uz) for q in low[2:]], [1.5] * (n - 1)), 'Y')
    whole(cloth)
    if len(inked(cloth.mask)) > 12:
        cloth.tidy(gap=4, passes=1)
    staff = Part(cv, 'staff')
    staff.mask = cv.stroke([(x0, z0), (x1, z1)])
    staff.ink.paste(ord('N'), (0, 0), staff.mask)
    staff.stamp(['N', 'N'], near(x1 - .5), near(z1) + 2)
    return [cloth, whole(staff)]


def drops(cv, v, pose):
    """What runs off her, and flies."""
    p = Part(cv, 'drops', edge=None, crease=False)
    sx, sz = spot(v, pose.at)
    for at, big in pose.drops:
        x, z = v.at(*at)
        p.stamp({1: ['6'], 2: ['6', '5'], 3: ['U.', '65', '55']}[big], near(x + sx), near(z + sz))
    return p


def smears(cv, v, pose, name):
    """What goes too fast to be seen: wide where it is now, thin where it came from."""
    p = Part(cv, 'smear', edge=None, crease=False)
    sx, sz = spot(v, pose.at)
    for path, wide, tones in pose.smears:
        if path == 'flag':                                                      # from where the cloth was to where it is, as this view shows them
            ends = []
            for q in (staged(name, pose.before[0]), pose):
                _, b, u, d, _ = flies(v, q, name)
                ends.append((b[0] - sx - u[0] * 6 + d[0] * 9, b[1] - sz - u[1] * 6 + d[1] * 9))
            (x0, z0), (x1, z1) = ends
            path = [(x0, z0), ((x0 + x1) / 2 + FLY[name] * 5, (z0 + z1) / 2 + 5), (x1, z1)]
        else:
            path = [v.at(*pose.hips()(*q)) for q in path]
        line = [(x + sx, z + sz) for x, z in curve([(*q, False) for q in path], closed=False, n=6)]
        n = len(line) - 1
        for i, ch in enumerate(tones):
            one = Part(cv, 'smear')
            one.fill(ribbon(line, [max(.7, wide * (1 - .3 * i) * (k / n) ** 1.1 * (1 if k < n - 1 else .72 if k < n else .3)) for k in range(n + 1)]), ch)
            p.mask.paste(255, (0, 0), whole(one).mask)
            p.ink.paste(ord(ch), (0, 0), one.mask)
    return p


def halfway(pose):
    """Where the end of the flag was in the middle of its way here."""
    return swept(pose, .55)[0]


def swept(pose, u):
    """The flag's staff on its way here, 0 as it set off, 1 here: its end, and the way it points, in her own frame."""
    keys = [*pose.sweep, (pose.lh, pose.points)]
    m = len(keys) - 1
    i = min(m - 1, int(u * m))
    k, then = u * m - i, copy.copy(pose)
    (h0, w0), (h1, w1) = keys[i], keys[i + 1]
    a0, a1 = math.atan2(w0[1], w0[0]), math.atan2(w1[1], w1[0])
    up0, up1 = (math.asin(unit(w)[2]) for w in (w0, w1))
    a, up = mix(a0, a1, k), mix(up0, up1, k)
    then.lh, then.points = mix(h0, h1, k), (math.cos(a) * math.cos(up), math.sin(a) * math.cos(up), math.sin(up))
    _, b, way = staff_of(then)
    return b, way


def crescent(cv, v, pose, near_):
    """The flag's way through the air: one white crescent, broad where it is now, and it thins out to where it came from. What of it is before her, and what is behind her."""
    p, n, runs = Part(cv, 'smear' if near_ else 'smear behind', edge=None, crease=False), 30, [[]]
    axis = v.near(*pose.body(0, 0, 9)[:2])
    path = [(m / n, *swept(pose, m / n)) for m in range(n + 1)]
    ours = [(v.near(*b[:2]) - axis > -2) == near_ for _, b, _ in path]
    for m, q in enumerate(path):
        if any(ours[max(0, m - 1):m + 2]):          # (the two meet without a gap)
            runs[-1].append(q)
        elif runs[-1]:
            runs.append([])
    for run in runs:
        if len(run) < 3:
            continue
        line = [(u, v.at(*(q + 2 * w for q, w in zip(b, way))), v.at(*(q - (1 + 18 * u ** 1.3) * w for q, w in zip(b, way)))) for u, b, way in run]
        p.fill([q for _, q, _ in line] + [q for _, _, q in line[::-1]], 'Z')
        for since, deep, ch in ((.12, .86, 'Y'), (.34, .62, 'X'), (.55, .36, 'W')):
            some = [q for q in line if q[0] >= since]
            if len(some) > 2:
                p.tone([a for _, a, _ in some] + [mix(a, b, deep) for _, a, b in some[::-1]], ch)
    return p


def layers(draw, pose):
    parts = [p for p in draw(pose) if p]
    return compose(parts, DARK, least=((3, '654321'), (3, 'tsrqp'), (3, 'xwvu'), (2, 'cba')))


def ink(draw, pose):
    return flat(layers(draw, pose), PAL)
