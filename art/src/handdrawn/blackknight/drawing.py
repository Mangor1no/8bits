"""How the Black Knight is drawn. All of him is solids laid out once (lib/plate.py) and seen from all eight sides; at each place one sees what is nearest there (Eye).
Black plate has no colour of its own: it is dark where it mirrors nothing, has a cold line of light along the edges that look up to the left, and on the side where he
holds the lantern the violet of its flame. His sword is the pen's (lib/pen.py), his eyes, the clasp and the cracks are placed by the pixel."""
import math

from handdrawn.sentinel.drawing import spot
from handdrawn.warden import drawing as ice
from handdrawn.warden.drawing import _line, hose, loft, rod
from lib.pen import Canvas, Part, compose, flat, ribbon
from lib.plate import LIGHT, Frame, along, dot, look, ring, step, turned, unit

from .palette import DARK, PAL
from .skeleton import BLADE, DEPTH, GUARD, POMMEL, clamp, heading, mix, near

W, H, CX, GY = 208, 188, 104, 144                   # the cell, his middle and the ground row under him
TAU = math.tau
SIDE = {1: 'right', -1: 'left'}


def canvas():
    return Canvas(W, H, CX, GY)


class Eye(ice.Eye):
    dark = DARK
    deep = dict(zip('gfedcbkjih4321', 'edcbaajihh3211'))

    def mark(self, part, q, ch, snap=(0, 0), slack=2.6):
        """One pixel on a part of him, if one sees that place."""
        x, z = self.v.at(*q)
        k = math.floor(x + snap[0]), math.floor(z + snap[1])
        it = self.at.get(k)
        if it and it[2] == part and it[0] <= self.depth(q) + slack:
            self.at[k] = it[0], ch, part, True


# ---- black plate
def turn_to(v, way):
    """A direction of his, as a view sees it: across, up, to us."""
    return way[0] * v.c + way[1] * v.s, way[2], -way[0] * v.s + way[1] * v.c


def ridged(v, f, s, k=.5):
    """The light on a plate with a ridge down its front: each half of it is flat and looks to its own side."""
    r = turn_to(v, tuple((1 if s.p[1] > 0 else -1) * k * q for q in f.r))
    return dot(unit(tuple(p + q for p, q in zip(s.n, r))), LIGHT)


def iron(e, f, seen, rim=None, dim=0, ridge=0.0, glow=1.0):
    """rim: whether a place is on the edge of its plate. dim: so many tones darker. ridge: how sharp the ridge down its front is. glow: how much of his lantern's
    light gets there."""
    out, flame = {}, e.flame
    for q, s in seen.items():
        light = ridged(e.v, f, s, ridge) if ridge and s.p[0] > 0 else s.light
        k = step(light, .1, .46, .74, .9) - dim
        if rim and rim(s):
            k = 4 if light > .5 else 3 if light > .1 else 2 if light > -.3 else 1
        ch = 'abcde'[clamp(k, 0, 4)]
        if flame and glow:
            at = f(*s.p)
            to = tuple(p - r for p, r in zip(flame, at))
            far = math.sqrt(dot(to, to)) or 1
            warm = dot(s.n, turn_to(e.v, tuple(r / far for r in to))) * glow * e.burns * clamp(1.5 - far / 22, 0, 1)
            if warm > .62:
                ch = 'r' if rim and rim(s) else 'q'
            elif warm > .28 and ch in 'abc':
                ch = 'q' if rim and rim(s) else 'p'
        out[q] = ch
    return out


def frost(s, dim=0):
    return 'hijk'[clamp(step(s.light, .06, .46, .8) - dim, 0, 3)]


def surface(rows, a, t):
    """A place on a plate turned from these rows (t, front, back, side), a degrees round it and t up it."""
    i = max(k for k in range(len(rows) - 1) if rows[k][0] <= t or k == 0)
    p, q = rows[i], rows[i + 1]
    u = clamp((t - p[0]) / (q[0] - p[0]), 0, 1)
    ahead, back, side = (x + (y - x) * u for x, y in zip(p[1:4], q[1:4]))
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return (ahead if c >= 0 else back) * c, side * s, t


def crack(e, part, f, rows, line, snap, ch='m'):
    """A crack that his light comes through: (degrees round the plate, up it), from place to place."""
    for (a0, t0), (a1, t1) in zip(line, line[1:]):
        n = 14
        for i in range(n + 1):
            u = i / n
            e.mark(part, f(*surface(rows, a0 + (a1 - a0) * u, t0 + (t1 - t0) * u)), ch, snap)


# ---- his body: a breastplate with a ridge, two lames under it, a belt; below that the skirts of his coat
CHEST = ((-1, 7.6, 7, 9), (2, 8, 7.2, 9.4), (5.4, 9.2, 8, 11), (5.6, 10.2, 8.4, 11.6), (11, 12, 9.8, 14), (17, 11.4, 9.8, 14.2), (21, 8.6, 8.4, 11), (23.6, 6.4, 6.6, 7.6))
COLLAR = ((20.6, 8.8, 8.8, 10.4), (23.4, 7.6, 8, 8.8), (26.4, 8.6, 9, 9.6))
BELT = ((-3.4, 8.8, 8.2, 10.2), (-3, 9.2, 8.6, 10.6), (.6, 9, 8.2, 10.4), (1, 8.4, 7.6, 9.8))


def plate(rows, n=24):
    return [ring(t, a, b, c, n=n) for t, a, b, c in rows]


def body(e, pose):
    c = pose.chest()
    snap = spot(e.v, c.o)
    seen = loft(e, c, plate(CHEST), snap, hard=False)
    px = iron(e, c, seen, lambda s: 5.4 < s.t < 6.7, ridge=.55)
    for q, s in seen.items():
        if s.t < 5.5 and (2.2 < s.t < 3 or s.t > 5) and not s.cap:
            px[q] = 'a'
    e.lay('chest', seen, px)
    seen = loft(e, c, plate(COLLAR), snap, hard=False, caps=False, inside=True)
    e.lay('chest', seen, iron(e, c, seen, lambda s: s.t > 25.2))
    seen = loft(e, pose.hips(), plate(BELT), spot(e.v, pose.hips().o), hard=False)

    def belt(s):
        if s.cap:
            return 'L'
        if s.p[0] > 0 and abs(s.p[1]) < 3.2:            # its buckle: a square of old gold
            return 'G' if abs(s.p[1]) < 1.4 and -2.2 < s.t < -.2 else 'JIH'[2 - step(s.light, .2, .55)] if s.t > -2.8 else 'H'
        return 'LMN'[step(s.light, .1, .62)]
    e.lay('chest', seen, belt)
    crack(e, 'chest', c, CHEST, ((34, 19), (22, 16.4), (30, 14), (12, 10.4), (16, 8)), snap)
    crack(e, 'chest', c, CHEST, ((12, 10.4), (-2, 9.4)), snap, 'l')


# ---- the skirts of his coat, cut as Aldric's was: open in front, and at the hem torn
ROUND, LONG = 30, 23.0                              # so many places round it; how long it is


def coat(e, pose):
    h = pose.hips()
    then, now = pose.past(1.4, lambda p: p.hips().o), pose.past(0, lambda p: p.hips().o)
    lag = tuple(clamp(a - b, -7, 7) for a, b in zip(then, now))
    steps = {s: pose.leg(s) for s in (1, -1)}
    rows = [(0, 8.6, 8, 9.8), (.24, 9.6, 9.4, 11.4), (.5, 11, 11.6, 13), (.76, 12.2, 13.8, 14.2), (1, 13.2, 15.6, 15)]
    beat = TAU * pose.flow

    def place(a, t, ahead, back, side):
        c, s = math.cos(a), math.sin(a)
        k = 1 + .11 * t * math.sin(5 * a + .5 + .5 * math.sin(beat)) + .05 * t * math.sin(beat + 2 * a)
        x, y = (ahead if c >= 0 else back) * c * k, side * s * k
        q = h(x, y, -1.4 - LONG * t)
        for sd, (_, knee, ankle, _) in steps.items():   # his thigh pushes it out before him
            if s * sd > -.2 and c > -.3:
                q = (q[0] + max(0, knee[0] - 9) * .55 * t * max(0, c + .3), *q[1:])
        return q[0] + lag[0] * t * .8, q[1] + lag[1] * t * .8, max(4, q[2])
    angles = [TAU * i / ROUND for i in range(ROUND)]
    rings = [[(math.cos(a), math.sin(a), t) for a in angles] for t, *_ in rows][::-1]
    placed = [[place(a, *r) for a in angles] for r in rows][::-1]

    def paint(s):
        a, t = s.a, s.t
        slit = 7 + 27 * t ** .8
        hem = 1 - .13 * abs((a / 23 + 20.3) % 1 * 2 - 1) - .06 * math.sin(a / 17 + 1)
        if abs(a) < slit or t > hem:
            return None
        k = step(s.light, -.2, .26, .66)
        if s.n[2] < 0:
            k = 0
        out = '1234'[k]
        if abs(a) < slit + 5 + 3 * t and t < .9:        # gold thread, along the opening
            return 'yyzz'[k]
        return out
    seen = look(e.v, Frame(), rings, DEPTH, spot(e.v, h.o), caps=False, placed=placed, inside=True)
    to_us = unit((-e.v.s, e.v.c, 0))
    e.lay('coat', seen, lambda s: paint(s) and ('556'[step(s.light, 0, .5)] if inner(e, s, to_us, h) else paint(s)))


def inner(e, s, to_us, h):
    """Whether one looks at the inner side of it: at a place on his far side."""
    out = h.way(s.p[0], s.p[1], 0)
    return dot(out, to_us) < -.12


# ---- his legs: thigh, knee, greave, and an iron shoe white with frost
def leg(e, pose, side):
    a, knee, ankle, foot = pose.leg(side)
    name = f'{SIDE[side]} leg'
    out = Frame().turned(yaw=foot[4]).f
    snap = spot(e.v, ankle)
    for q0, q1, rows, rim in ((a, knee, ((-.1, 5), (.5, 5.2), (1, 4.4)), None), (knee, ankle, ((-.02, 4), (.3, 4.9), (.8, 4), (1.12, 3.8)), None)):
        f = along(q0, q1, out)
        seen = rod(e, q0, q1, rows, snap, out, n=20, hard=False)
        px = iron(e, f, seen, rim, ridge=0)
        if q0 is knee:
            for q, s in seen.items():
                if s.t > 9.6 + 1.6 * math.sin(s.a / 24):
                    px[q] = frost(s)
        e.lay(name, seen, px)
    k = Frame(knee, *(lambda g: (g.f, g.r, g.u))(along(ankle, knee, out)))
    seen = loft(e, k.turned((1, 0, 0)), turned((-4.2, 1), (-3, 3.8), (0, 5), (3, 3.8), (4.4, .6)), snap, hard=False)
    e.lay(name, seen, iron(e, k, seen, lambda s: abs(s.t + 2.6) < .8))
    sole = Frame(foot[:3]).turned(yaw=foot[4], pitch=-foot[3])
    shoe = Frame(sole.o, sole.u, tuple(-q for q in sole.r), sole.f)                          # (its rings run along the foot)
    rings = [[(u * h, -r * w, f) for r, u in ((-1, 0), (1, 0), (1, .55), (.5, 1), (-.5, 1), (-1, .55))]
             for f, w, h in ((-5.4, 3, 5.2), (-4, 4.2, 6.8), (1.6, 4.6, 6.2), (6.4, 4.2, 4.6), (10, 2.4, 2.8), (12, .6, 1.4))]

    def iron_shoe(s):
        if s.n[1] < -.4:
            return 'a'
        if 1.8 < s.t < 2.7 or 5.6 < s.t < 6.4:
            return 'O'
        return frost(s) if s.n[1] > .3 or s.t > 6.4 else 'bcd'[step(s.light, .1, .5)]
    e.lay(name, loft(e, shoe, rings, snap), iron_shoe)


# ---- his arms: plate, a round elbow, a gauntlet; and up to the middle of his forearms, frost
def arm(e, pose, side):
    a, el, w = pose.arm(side)
    name = f'{SIDE[side]} arm'
    snap = spot(e.v, w)
    seen = rod(e, a, el, ((-.1, 4.4), (.5, 4.7), (1.02, 4)), snap, n=20, hard=False)
    e.lay(name, seen, iron(e, along(a, el), seen))
    f = along(el, w, (1, 0, .3))
    seen = rod(e, el, w, ((-.1, 3.6), (.12, 4.7), (.5, 4.4), (.56, 5.4), (.7, 5), (.94, 3.4)), snap, (1, 0, .3), n=20, hard=False)
    px = iron(e, f, seen)
    for q, s in seen.items():
        if s.t > 5.2 + 1.5 * math.sin(s.a / 21 + side):
            px[q] = frost(s)
    e.lay(name, seen, px)
    g = Frame(el, f.f, f.r, f.u)
    seen = loft(e, g, turned((-4.4, .8), (-3, 3.8), (0, 5), (3, 3.8), (4.4, .8)), snap, hard=False)
    e.lay(name, seen, iron(e, g, seen, lambda s: abs(s.t) < .7))
    fist(e, pose, side, el, w, snap)


def fist(e, pose, side, el, w, snap):
    """Closed round what it holds: its fingers go round that."""
    way = pose.way() if side > 0 else tuple(-q for q in hangs(pose))
    f = along(w, tuple(p + q for p, q in zip(w, way)), tuple(p - q for p, q in zip(w, el)))
    rings = [ring(t, r, r + .5, r, n=12) for t, r in ((-4.2, 2.8), (-3.4, 4.1), (3.4, 4.1), (4.2, 2.8))]
    e.lay(f'{SIDE[side]} hand', loft(e, f, rings, snap, hard=False), lambda s: 'O' if abs(abs(s.t) - 1.4) < .42 and not s.cap else frost(s))


# ---- his one pauldron, on the right, with the dent in it that it had on the road
SHELL = ((-6.8, 8.8, 8.8, 8.8), (-3.4, 9.2, 9.2, 9.2), (-3.2, 9.9, 9.9, 9.9), (.6, 9.9, 9.9, 9.9), (4.2, 8.4, 8.4, 8.4), (7, 5.6, 5.6, 5.6), (8.6, 1, 1, 1))
DENT = 58, 2.6                                      # degrees round it, up it


def pauldron(e, pose):
    a, el, _ = pose.arm(1)
    out = clamp(math.degrees(math.atan2(el[1] - a[1], max(1, a[2] - el[2]))), 0, 80)
    c = pose.chest()
    f = c.turned((-.6, 15.6, 18.8), roll=10 + .34 * out)
    snap = spot(e.v, c.o)
    seen = loft(e, f, plate(SHELL), snap, hard=False)
    px = iron(e, f, seen, lambda s: s.t < -5.6 or -3.3 < s.t < -2.1)
    c, z = math.cos(math.radians(DENT[0])), math.sin(math.radians(DENT[0]))
    low = turn_to(e.v, unit(f.way(c, z, .34)))          # the way the plate looks where the dent is
    for q, s in seen.items():
        if s.cap:
            px[q] = 'a'
        elif -4.2 < s.t < -3.3:
            px[q] = 'a'
        x, y = (((s.a - DENT[0] + 180) % 360) - 180) * .165, s.t - DENT[1]
        if math.hypot(x * .74, y * 1.1) < 3.1 and not s.cap:                                  # (hollow, so its light is the other way round)
            n = unit(tuple(a + 2.6 * (a - b) for a, b in zip(low, s.n)))
            px[q] = 'aabdf'[step(dot(n, LIGHT), 0, .36, .62, .84)]
    e.lay('pauldron', seen, px)


# ---- his cloak: from the collar over his left shoulder, and down his back to the ground
WIDE, FALL = 13.6, 56.0
ACROSS, DOWN = 22, 14


def cloth(pose, u, t, thick=0.0, wind=0.0):
    """Where a place on it is. u: across it, -1 (his left) to 1; t: down it, 0 to 1."""
    top = pose.chest()(-7.6 - 2 * (1 - u * u), WIDE * u - 1, 21.4 - 2.4 * u * u)
    then, now = pose.past(pose.late * t * 1.2), pose.past(0)
    lean = math.radians(90 * clamp(wind, 0, 1) * (.35 + .65 * t))
    beat = TAU * pose.flow
    fold = math.sin(TAU * (1.5 * u + .1 * math.sin(beat)) + .8)
    wave = math.sin(TAU * (t * (.8 + .6 * pose.wind)) - beat + u * .9)
    out = 5 * t + 1.9 * fold * (.35 + .65 * t) + (1.7 + 2.4 * lean) * wave * t
    back = Frame().turned(yaw=pose.turn + .5 * pose.twist).f
    long = FALL * t
    down, off = long * math.cos(lean) - out * math.sin(lean), long * math.sin(lean) + out * math.cos(lean)
    seat = pose.hips()(-11, 0, 0)                       # (bowed, his hips are further back than his shoulders)
    off = max(off, sum((a - b) * q for a, b, q in zip(top, seat, back)) * min(1, down / max(1, top[2] - seat[2]))) + thick
    side = u * (8.4 + 1.2 * math.sin(beat + 1)) * t
    lag = tuple((a - b) * min(1, 1.4 * t) for a, b in zip(then, now))
    x, y, z = top[0] - back[0] * off + lag[0], top[1] - back[1] * off + side + lag[1], top[2] - down + lag[2]
    return x, y, max(1.4 + .8 * t, z)


def torn(u, beat=0.0):
    """How far down it still goes there: long tongues, and between them it is gone."""
    k = abs(((u * 2.4 + 9.2) % 1) * 2 - 1)
    return 1 - .2 * k ** 1.4 - .07 * math.sin(6 * u + 1) - (.13 if .3 < u < .5 else 0)


def sun(x, z):
    """The Keepers' sun, sewn on his back in gold thread long ago: a disc and eight rays. Some of it is gone."""
    d, a = math.hypot(x, z), math.degrees(math.atan2(z, x))
    if d < 2.6:
        return True
    ray = (a + 22.5) % 45 - 22.5
    n = round(a / 45) % 8
    return 4 < d < (8.4 if n % 2 == 0 else 6.8) - (3 if n in (3, 7) else 0) and abs(ray) * d < 48


def cloak(e, pose):
    us, ts = [-1 + 2 * i / ACROSS for i in range(ACROSS + 1)], [j / DOWN for j in range(DOWN + 1)]
    rings = [[(0, u, t) for u in us] + [(1, u, t) for u in us[::-1]] for t in ts]
    wind = pose.wind * (1 - .5 * abs(e.v.near(*pose.hips().f[:2])))        # (streaming at us or away it is a bib, or a crown of flames)
    placed = [[cloth(pose, u, t, 0, wind) for u in us] + [cloth(pose, u, t, 1, wind) for u in us[::-1]] for t in ts]

    def paint(s):
        u, t = s.p[1], s.p[2]
        end = torn(u)
        if t > end:
            return None
        k = step(s.light, -.16, .22, .6)
        if s.p[0] < .5:                                 # its inner side is still what it was
            return '1556'[k] if t < end - .05 else '1122'[k]
        if t > end - .035:
            return '1223'[k]
        if sun(u * (WIDE + 8.4 * t), (.37 - t) * FALL):
            return 'yyzz'[k]
        return '1234'[k]
    e.lay('cloak', look(e.v, Frame(), rings[::-1], DEPTH, spot(e.v, pose.chest().o), caps=False, placed=placed[::-1]), paint)


MANTLE = ((1, 13.6, 9, 24), (7, 13.4, 9, 23.6), (13, 12.8, 8.6, 22), (18, 11.6, 8, 18.6), (22, 9.4, 7.6, 13), (25.6, 7.2, 7, 8.8))


def mantle(e, pose):
    """What lies over his left shoulder, held by the Keepers' clasp under his collar."""
    c = pose.chest()
    f = c.turned((0, -.6, 0))
    snap = spot(e.v, c.o)
    beat = TAU * pose.flow

    def paint(s):
        a, t, r = s.a, s.t, s.p[1]
        if s.p[0] > 0 and r > 5.4 - (25 - t) * .92 or s.p[0] <= 0 and r > -9 or s.cap:
            return None
        hem = 3.4 + 4.6 * abs(((a / 33 + 10.15) % 1) * 2 - 1) + 1.2 * math.sin(a / 19 + beat)
        if t < hem:
            return None
        k = step(s.light + .16 * math.sin(a / 8.4 + .06 * t), -.1, .28, .64)
        if t < hem + 1 or s.p[0] > 0 and r > 4 - (25 - t) * .92:
            return '1223'[k]
        return '1234'[k]
    seen = loft(e, f, plate(MANTLE, 36), snap, hard=False, caps=False)
    e.lay('mantle', seen, paint)
    a, el, _ = pose.arm(-1)                             # and it hangs over that arm to the elbow
    end = tuple(p + (q - p) * 1.24 for p, q in zip(a, el))

    def sleeve(s):
        if s.t > 13.4 - 3.4 * abs(((s.a / 40 + 10.4) % 1) * 2 - 1):
            return None
        return '1234'[step(s.light + .14 * math.sin(s.a / 11), -.1, .28, .64)]
    e.lay('mantle', rod(e, a, end, ((-.2, 5.6), (.1, 6.4), (.6, 6.7), (1, 7)), snap, n=24, hard=False), sleeve)
    at = c(9.4, 3, 21.8)                                # a small sun, of gold
    x, z = e.v.at(*at)
    if e.v.near(*c.f[:2]) > .2:
        for (i, j), ch in {(0, 1): 'J', (-1, 0): 'J', (0, 0): 'G', (1, 0): 'I', (0, -1): 'H', (-1, 1): 'I', (1, 1): 'I', (-1, -1): 'H', (1, -1): 'G'}.items():
            k = near(x + snap[0]) + i, near(z + snap[1]) + j
            if k in e.at and e.at[k][0] < e.depth(at) + 6:
                e.at[k] = e.depth(at), ch, e.at[k][2], True


# ---- his helm: closed, a T cut into it, and in there it is dark
HELM = ((-4.4, 5.6, 9.6, 6), (-2.6, 8.4, 10.6, 8), (.6, 9.2, 8.8, 7.9), (3, 9.5, 8.7, 8), (6, 9.5, 9, 8.5), (10, 9.3, 9.6, 8.8), (13.6, 8, 9, 8), (16.6, 5.4, 6.4, 5.8), (18.4, 1.4, 2, 1.6))
COMB = [(9.2, 9.6), (8.2, 13.4), (5, 17), (0, 18.9), (-5, 17.4), (-8.8, 13.2), (-9.6, 8)]


def slot(r, t):
    """How deep that place is inside the T: above 0 it is cut out. Its ends hang: he is tired."""
    r = abs(r)
    lies = 7.4 - .2 * r
    return max(min(1.75 - abs(t - lies), 6.9 - r), min(1.5 - r, lies + 1 - t))


def head(e, pose):
    f = pose.head()
    snap = spot(e.v, f.o)
    seen = loft(e, f, plate(HELM, 28), snap, hard=False)
    px = iron(e, f, seen, ridge=.5, glow=.8)
    for q, s in seen.items():
        k = 'abcde'.find(px[q])                         # (it is the blackest of him: only where it looks at the sky is there light on it)
        if k > 0 and s.light < .84:
            px[q] = 'abbcd'[k]
        if s.cap:
            continue
        if s.p[0] > 0:
            d = slot(s.p[1], s.t)
            if d > 0:
                px[q] = 'o'
            elif d > -1.15:
                px[q] = 'f' if s.t > 7.4 and s.light > .2 else 'e' if s.light > .2 else 'd'
        if 66 < abs(s.a) < 72 and s.t < 9.6 or 66 < abs(s.a) and 9 < s.t < 9.8 and s.p[0] > 0:            # where the visor is hinged on
            px[q] = 'o'
        elif 72 < abs(s.a) < 79 and s.t < 9 and px[q] != 'o':
            px[q] = 'd' if s.light > .1 else 'c'
        if -2.6 > s.t and px[q] != 'o':                 # its rim, and the tail of plates over his nape
            px[q] = 'd' if s.light > .2 else 'c' if s.light > -.2 else 'b'
        elif s.p[0] < 0 and (-.3 < s.t < .5 or 2.4 < s.t < 3.2):
            px[q] = 'a'
        elif s.p[0] < 0 and (-1.2 < s.t < -.3 or 1.5 < s.t < 2.4) and s.light > .1:
            px[q] = 'd'
    e.lay('head', seen, px)
    crack(e, 'head', f, HELM, ((-16, 16.4), (-26, 14), (-15, 12.2), (-27, 10)), snap)
    crack(e, 'head', f, HELM, ((-15, 12.2), (-4, 11.4)), snap, 'l')
    line = [f(a, 0, u) for a, u in COMB]
    seen = hose(e, line, (.5, 1.4, 1.9, 2.1, 1.9, 1.5, .5), f.r, snap)
    e.lay('head', seen, lambda s: 'abcdf'[step(s.light, -.1, .3, .56, .78)])
    return snap


EYES = {'lit': (['.EF', 'EE.'], ['EF', 'E.'], ['EF', 'E.']), 'dim': (['.DE', 'DD.'], ['DE', 'D.'], ['DE', 'D.']), 'wide': (['EFF', 'EFF', '.E.'], ['FF', 'EF'], ['FF', 'EF'])}
EYE = 8.6, 3.7, 6.7


def eyes(cv, v, pose, e, snap):
    p = Part(cv, 'eyes', edge=None, crease=False)
    if pose.eye == 'out':
        return p
    f = pose.head()
    nose = v.at(*f.way(1, 0, 0))[0]
    for side in (1, -1):
        facing = dot(f.way(.9, side * .44, 0), unit((-v.s, v.c, DEPTH)))
        q = f(EYE[0] - (1.2 if abs(nose) > .9 else 0), side * EYE[1], EYE[2])
        if facing < .05 or not e.sees(q, 4.5):
            continue
        rows = EYES[pose.eye][0 if facing > .8 else 1 if facing > .42 else 2]
        x, z = v.at(*q)
        way = nose if abs(nose) > .3 else -v.at(*f.way(0, side, 0))[0]
        if way < 0:
            rows = [r[::-1] for r in rows]
        p.stamp(rows, near(x + snap[0]) - len(rows[0]) // 2, near(z + snap[1]) + len(rows) // 2)
    return p


# ---- the black lantern: six panes under an iron roof, one corner of it dented, as the corner of Lio's is
EAVES, GLASS, FOOT = 10.6, (11.6, 22.6), 25.6       # from his fist down to there


def hangs(pose):
    """Which way it hangs from his fist."""
    az, off = pose.swing
    a, b = math.radians(az), math.radians(off)
    return math.cos(a) * math.sin(b), math.sin(a) * math.sin(b), -math.cos(b)


def flame_at(pose):
    w, down = pose.arm(-1)[2], hangs(pose)
    return tuple(p + 17.4 * q for p, q in zip(w, down))


def lantern(e, pose):
    w, down = pose.arm(-1)[2], hangs(pose)
    f = along(w, tuple(p + q for p, q in zip(w, down)), pose.hips().f)
    snap = spot(e.v, w)

    def six(t, r, dent=0.0):
        out = []
        for i in range(6):
            a = TAU * (i + .5) / 6
            k = r * (1 - .3 * dent) if i == 0 else r
            out.append((k * math.cos(a), k * math.sin(a), t + (1.8 * dent if i == 0 else 0)))
        return out
    x0, z0 = e.v.at(*flame_at(pose))
    x0, z0, beat = x0 + snap[0], z0 + snap[1] - 4.8, TAU * pose.flow
    tall = 11 * pose.flame

    def pane(q, s):
        edge = min((s.a - 30) % 60, 60 - (s.a - 30) % 60)
        if edge < 8.5 or s.cap:
            return 'c' if s.light > .35 else 'a'
        x, y = q[0] + .5 - x0, q[1] + .5 - z0
        k = y / tall if tall > .5 else 9
        if 0 <= k < 1:
            mid = 1.3 * k * math.sin(beat + 3 * k)
            d = abs(x - mid) - 4 * math.sin(math.pi * min(1, .2 + k) ** .8) ** .8 * (1 - .25 * k)
            if d < 0:
                heart = math.hypot((x - mid) * 1.1, y - tall * .26)
                return 't' if heart < 1.7 else 's' if heart < 2.9 or d < -1.6 else 'r'
        return 'q' if math.hypot(x, y - 3) < 6 * pose.flame else 'p'
    seen = look(e.v, f, [six(GLASS[0], 6.2), six(GLASS[1], 5.6)], DEPTH, snap, hard=True)
    e.lay('lantern', seen, {q: pane(q, s) for q, s in seen.items()})
    for rings in ([six(5, 1.8), six(7.6, 4.4), six(EAVES, 8.2, 1), six(EAVES + 1.3, 8, 1)], [six(GLASS[1] - .2, 7), six(GLASS[1] + 1.6, 7), six(FOOT, 4.8)]):
        seen = look(e.v, f, rings, DEPTH, snap, hard=True)
        e.lay('lantern', seen, lambda s: 'abcde'[clamp(step(s.light, -.1, .3, .56, .8), 0, 4)] if s.t < EAVES or s.t > 20 else 'd' if s.light > .2 else 'b')
    a, b = (e.v.at(*f(0, k * 4.6, 7.4)) for k in (1, -1))
    x, z = e.v.at(*w)
    p = Part(e.cv, 'lantern')                           # its bail, a bow of wire
    p.fill(ribbon([(q[0] + snap[0], q[1] + snap[1]) for q in (a, mix(a, (x, z), .55), (x, z), mix(b, (x, z), .55), b)], [1.5] * 5), 'c')
    d = e.depth(w)
    e.pen('lantern', p, lambda X, Y: d)


# ---- his sword, the black Dawnbreaker: a broad blade with a line of violet down the middle of it, half a sun for a guard, a grip for two hands
CLEAR = 6.6, 9.0                                    # so many pixels from his fist they are drawn at the least, the guard and the pommel


def sword(e, pose):
    cv, v = e.cv, e.v
    at, way = pose.arm(1)[2], pose.way()
    dx, dz = spot(v, at)
    long = GUARD + BLADE
    ends = [tuple(p + t * q for p, q in zip(at, way)) for t in (-POMMEL, long)]
    (ax, az), (bx, bz) = ((x + dx, z + dz) for x, z in (v.at(*at), v.at(*ends[1])))
    full = math.dist((ax, az), (bx, bz)) or 1
    x, z = (bx - ax) / full, (bz - az) / full
    flat_ = full / long
    left = (-z, x) if -z * -.56 + x * .62 > 0 else (z, -x)                                    # its side towards the light
    guard, pommel = (max(q * flat_, least * min(1, 2.2 * flat_)) for q, least in zip((GUARD, POMMEL), CLEAR))
    blade = full - guard

    def on(t, side=0.0):
        """t: px of the picture from the middle of his fist."""
        return ax + x * t + left[0] * side, az + z * t + left[1] * side
    d0, d1 = e.depth(at), e.depth(ends[1])

    def depth(X, Y):
        t = (X - ax) * x + (Y - az) * z                     # (beyond his fist it lies on what hangs there: his coat, his sleeve)
        return d0 + (d1 - d0) * clamp(t / full, -.4, 1) + (.4 if t > -5 * flat_ else 5)

    def b(k, side):
        return on(guard + blade * k, side)
    p = Part(cv, 'sword')
    p.fill([b(-.02, 3.3), b(.12, 3.1), b(.8, 2.7), b(.93, 1.7), b(1, 0), b(.93, -1.7), b(.8, -2.7), b(.12, -3.1), b(-.02, -3.3)], 'v')
    p.tone([b(-.02, 3.8), b(.8, 3.2), b(1.01, .4), b(1.01, .2), b(.8, 1.7), b(-.02, 2)], 'x')
    p.tone([b(-.02, 2.2), b(.8, 1.8), b(.97, .3), b(.8, .6), b(-.02, .6)], 'w')
    p.tone([b(-.02, -1), b(.8, -.8), b(1, -.1), b(.8, -4), b(-.02, -4)], 'u')
    if flat_ > .35:
        p.tone([b(.02, .6), b(.72, .5), b(.76, 0), b(.72, -.5), b(.02, -.6)], 'q')
    e.pen('sword', p, depth)
    p = Part(cv, 'sword')                               # the grip, wound with leather
    p.fill([on(-pommel, 1.6), on(guard, 1.6), on(guard, -1.6), on(-pommel, -1.6)], 'M')
    p.tone([on(-pommel, 2), on(guard, 2), on(guard, .5), on(-pommel, .5)], 'N')
    for i in range(-9, 6):
        c = i * 2.6
        p.tone([on(c - .5, 2.2), on(c + .5, 2.2), on(c + .5, -2.2), on(c - .5, -2.2)], 'L')
    e.pen('sword', p, depth)
    p = Part(cv, 'sword')                               # half a sun, and its two arms
    g = guard
    p.fill(ribbon([on(g + 3.6, 9.6), on(g + .8, 7), on(g - .2, 3), on(g - .4, 0), on(g - .2, -3), on(g + .8, -7), on(g + 3.6, -9.6)], [2.2, 3, 3, 3.2, 3, 3, 2.2]), 'H')
    if flat_ > .3:
        p.fill([on(g, 4.4), on(g + 2.4, 4), on(g + 4.4, 2.2), on(g + 5.2, 0), on(g + 4.4, -2.2), on(g + 2.4, -4), on(g, -4.4)], 'I')
        p.tone([on(g, 2), on(g + 1.6, 1.8), on(g + 2.6, 0), on(g + 1.6, -1.8), on(g, -2)], 'G')
    p.tone([on(g + 9, 12), on(g + 9, 5.4), on(g - 5, 5.4), on(g - 5, 12)], 'I')
    p.tone([on(g + 9, 1.6), on(g + 3.4, 1.4), on(g + 1.8, 4), on(g + 9, 5)], 'J')
    p.tone([on(g - 5, -5), on(g + 9, -5), on(g + 9, -12), on(g - 5, -12)], 'G')
    e.pen('sword', p, lambda X, Y: depth(X, Y) + .5)
    p = Part(cv, 'sword')
    p.stamp(['.II.', 'IJIH', 'IIHH', '.HG.'], near(on(-pommel)[0]) - 2, near(on(-pommel)[1]) + 2)
    e.pen('sword', p, lambda X, Y: depth(X, Y) + .6)
    if pose.thrust:
        e.pen('smear', streak(cv, v, pose, at), lambda X, Y: depth(X, Y) + 2)
    return at


# ---- what a blow leaves in the air: an arc of black fire
def streak(cv, v, pose, at):
    way = pose.way()
    p = Part(cv, 'smear', edge='W')
    ks = [i / 9 for i in range(10)]
    line = [v.at(*(a + (GUARD + BLADE + 4 - k * (30 + 44 * pose.thrust)) * q for a, q in zip(at, way))) for k in ks]
    p.fill(ribbon(line, [13 * k ** .6 * (1 - k) ** .5 + .2 for k in ks]), 'V')
    p.tone(ribbon(line, [8 * k ** .6 * (1 - k) ** .5 + .1 for k in ks]), 'B')
    return p.tidy() if p.mask.getbbox() else p


LICKS = (.96, 11), (.84, 15), (.71, 12), (.6, 14), (.48, 9), (.37, 10), (.27, 6)          # where on its way each stands, how long it is


def swoosh(cv, v, pose, at):
    """The way of a cut, one crescent of black fire: its outer edge is where the point went, it thins out to nothing where it came from, and it burns: tongues
    stand off that edge and stream back, against the way the sword went. Black in the middle, and the violet of it only where it ends in the air."""
    keys = [(q, heading(*way)) for q, way in pose.sweep] + [(at, pose.way())]
    far = GUARD + BLADE

    def place(u, out):
        """u: how far along its way, 0 to 1; out: px from his hand."""
        x = clamp(u, 0, 1) * (len(keys) - 1)
        i = min(len(keys) - 2, int(x))
        q, way = mix(keys[i][0], keys[i + 1][0], x - i), unit(mix(keys[i][1], keys[i + 1][1], x - i))
        return v.at(*(a + out * b for a, b in zip(q, way)))
    us = [m / 24 for m in range(25)]

    def crescent(top, low):
        return [place(u, far + top * u) for u in us] + [place(u, far - .3 - (low * u ** 1.25)) for u in us[::-1]]
    p = Part(cv, 'smear', edge='W')
    long = sum(math.dist(place(a, far), place(b, far)) for a, b in zip(us, us[1:]))
    if long < 6:
        return p
    p.fill(crescent(1.5, 27), 'V')
    for k, high in LICKS:                               # (each leans back along the arc by as much as it is high)
        back = high * 1.5 / long
        if k - back < .02:
            continue
        wide = 5.4 / long
        p.fill([place(k + wide * .5, far - 2), place(k - back * .45 + wide * .4, far + high * .3), place(k - back, far + high * .52), place(k - back * .5 - wide * .5, far + .6), place(k - wide * 1.5, far - 2)], 'V')
    p.tone(crescent(-1.4, 22), 'B')
    for k, high in LICKS[::2]:
        back, wide = high * 1.5 / long, 5.4 / long
        if k - back > .02:
            p.tone([place(k + wide * .2, far - 3), place(k - back * .4 + wide * .1, far + high * .16), place(k - back * .7, far + high * .28), place(k - wide, far - 3)], 'B')
    p.tone([place(u, far - .3 - 27 * u ** 1.25) for u in us[8:]] + [place(u, far - .3 - 21.6 * u ** 1.25) for u in us[:7:-1]], 'W')                # its inner edge is where it is hot
    return p.tidy() if p.mask.getbbox() else p


CRUMBS = [['j'], ['ji', 'ih'], ['.j.', 'jki', '.ih'], ['.jj.', 'jkki', 'jkih', '.ih.']]


def bits(cv, v, pose, e):
    """Snow in the air: what is behind him, and what is before him."""
    out = Part(cv, 'far bits', edge=None), Part(cv, 'bits', edge=None)
    for f, r, z, big in pose.bits:
        p = out[e.sees((f, r, z), 3)]
        x, y = v.at(f, r, z)
        rows = CRUMBS[clamp(big, 0, 3)]
        p.stamp(rows, near(x) - len(rows[0]) // 2, near(y) + len(rows) // 2)
    return out


def layers(draw, pose):
    return compose([p for p in draw(pose) if p], DARK, least=((4, 'edcba'), (4, '4321'), (4, '765'), (3, 'kjih'), (3, 'rqp')))


def ink(draw, pose, table=None):
    """table: other tones for all of him."""
    res = layers(draw, pose)
    if table:
        lut = [ord(table.get(chr(k), chr(k))) if k else 0 for k in range(256)]
        res = [(n, i.point(lut), m) for n, i, m in res]
    return flat(res, PAL)
