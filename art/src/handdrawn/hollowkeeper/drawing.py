"""How the Hollow Keeper is drawn: as the Black Knight is (handdrawn/blackknight/drawing.py), all of him solids laid out once and seen from eight sides. What nine chapters have done to him is drawn here:
the Night on his shoulders, six shards of a slab, each a solid of its own; the holes in his plates, and nothing in him but the same Night; a cloak whose lower half has turned into it; and, once the
helm is off, Aldric's head. `n` is a window: the stars in it are put there by whoever shows him (palette.py)."""
import copy
import math

from handdrawn.blackknight import drawing as knight
from handdrawn.blackknight.drawing import (BELT, CHEST, COLLAR, DOWN, FALL, HELM, WIDE, bits, coat, crack, eyes, frost, hangs, iron, leg, pauldron, plate, streak, surface, swoosh)  # noqa: F401
from handdrawn.mirrorknight.drawing import head_frame
from handdrawn.sentinel.drawing import spot
from handdrawn.warden.drawing import hose, loft, rod
from lib.pen import Canvas, Part, compose, flat, ribbon
from lib.plate import Frame, along, dot, look, ring, step, turned, unit

from .palette import DARK, PAL
from .skeleton import DEPTH, clamp, heading, mix, near  # noqa: F401

W, H, CX, GY = 208, 196, 104, 150                   # the cell, his middle and the ground row under him
TAU = math.tau
SIDE = {1: 'right', -1: 'left'}


def canvas():
    return Canvas(W, H, CX, GY)


class Eye(knight.Eye):
    dark = DARK
    deep = {**knight.Eye.deep, 'n': 'n', 'R': 'Q', 'Q': 'P', 'Z': 'Y', 'Y': 'U', 'U': 'T', 'T': 'S', '%': '0', '0': '9', '9': '8'}


def inside(poly, x, y):
    """Whether that place lies in the polygon."""
    n, hit = len(poly), False
    for i in range(n):
        (x0, y0), (x1, y1) = poly[i - 1], poly[i]
        if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
            hit = not hit
    return hit


def away(poly, x, y):
    """How far it is from there to the polygon's nearest edge."""
    best = 99.0
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        dx, dy = x1 - x0, y1 - y0
        k = clamp(((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy), 0, 1)
        best = min(best, math.hypot(x - x0 - k * dx, y - y0 - k * dy))
    return best


def hollow(e, part, seen, holes):
    """Where a plate is broken one sees that there is nobody in it. The plate has a thickness, and its edge catches the light on the far side of the hole."""
    gone = {q for q, s in seen.items() if q in e.at and e.at[q][2] == part and abs(e.at[q][0] - s.near) < .01 and not s.cap and any(inside(h, s.a, s.t) for h in holes)}
    for q in gone:
        e.at[q] = e.at[q][0], 'n', part, True
    for q in gone:
        x, y = q
        for to, ch in (((x + 1, y), 'f'), ((x, y - 1), 'e'), ((x - 1, y), 'c'), ((x, y + 1), 'b')):
            it = e.at.get(to)
            if it and to not in gone and it[2] == part and it[1] != 'n':
                e.at[to] = it[0], ch, part, True


# ---- his body: the breastplate is broken open over the heart
HEART = [(-60, 17), (-48, 19.6), (-34, 18.2), (-26, 20.4), (-10, 17), (-17, 13.6), (-3, 10.6), (-14, 7.6), (-9, 4.4), (-24, 5.4), (-32, 2.2), (-44, 5.8), (-62, 4.6), (-54, 11)]


def body(e, pose):
    c = pose.chest()
    snap = spot(e.v, c.o)
    seen = loft(e, c, plate(CHEST), snap, hard=False)
    px = iron(e, c, seen, lambda s: 5.4 < s.t < 6.7, ridge=.55)
    for q, s in seen.items():
        if s.t < 5.5 and (2.2 < s.t < 3 or s.t > 5) and not s.cap:
            px[q] = 'a'
    e.lay('chest', seen, px)
    for line, ch in ((((-8, 11.4), (4, 12.6), (10, 10.2), (24, 11.8), (31, 9.4)), 'm'), (((10, 10.2), (8, 7), (15, 3.4)), 'l'), (((-26, 20.2), (-20, 22.4)), 'm'), (((-9, 4.4), (3, 2.4), (-1, -.6)), 'm'),
                     (((24, 11.8), (34, 15.4), (30, 18.6)), 'l'), (((150, 18), (164, 13), (152, 9), (166, 4)), 'l')):
        crack(e, 'chest', c, CHEST, line, snap, ch)
    hollow(e, 'chest', seen, [HEART])
    seen = loft(e, c, plate(COLLAR), snap, hard=False, caps=False, inside=True)
    e.lay('chest', seen, iron(e, c, seen, lambda s: s.t > 25.2))
    h = pose.hips()
    seen = loft(e, h, plate(BELT), spot(e.v, h.o), hard=False)

    def belt(s):
        if s.cap:
            return 'L'
        if s.p[0] > 0 and abs(s.p[1]) < 3.2:
            return 'G' if abs(s.p[1]) < 1.4 and -2.2 < s.t < -.2 else 'JIH'[2 - step(s.light, .2, .55)] if s.t > -2.8 else 'H'
        return 'LMN'[step(s.light, .1, .62)]
    e.lay('chest', seen, belt)


# ---- his arms
ELBOW = [(-80, 3), (-30, 1.6), (20, 3.4), (70, 2.4), (84, 6), (60, 8.8), (24, 7.4), (-10, 9.4), (-60, 8.2)]


def arm(e, pose, side):
    a, el, w = pose.arm(side)
    name = f'{SIDE[side]} arm'
    snap = spot(e.v, w)
    f = along(a, el)
    seen = rod(e, a, el, ((-.1, 4.4), (.5, 4.7), (1.02, 4)), snap, n=20, hard=False)
    e.lay(name, seen, iron(e, f, seen))
    if side < 0:
        hollow(e, name, seen, [ELBOW])
    f = along(el, w, (1, 0, .3))
    seen = rod(e, el, w, ((-.1, 3.6), (.12, 4.7), (.5, 4.4), (.56, 5.4), (.7, 5), (.94, 3.4)), snap, (1, 0, .3), n=20, hard=False)
    px = iron(e, f, seen)
    for q, s in seen.items():
        if s.t > 4.2 + 1.5 * math.sin(s.a / 21 + side):
            px[q] = frost(s)
    e.lay(name, seen, px)
    g = Frame(el, f.f, f.r, f.u)
    seen = loft(e, g, turned((-4.4, .8), (-3, 3.8), (0, 5), (3, 3.8), (4.4, .8)), snap, hard=False)
    e.lay(name, seen, iron(e, g, seen, lambda s: abs(s.t) < .7))
    fist(e, pose, side, el, w, snap)


def fist(e, pose, side, el, w, snap):
    """The right one is closed round his sword (or the lantern); the left one lies over the edge of what he carries, its fingers on top."""
    if side > 0 and pose.both or side < 0 and pose.load:
        way = pose.slab().f
    elif side > 0 and not pose.stuck:
        way = pose.way()
    elif side < 0 and pose.hung == 'left':
        way = tuple(-q for q in hangs(pose))
    else:
        way = tuple(q - p for p, q in zip(el, w))       # an empty hand
    f = along(w, tuple(p + q for p, q in zip(w, way)), tuple(p - q for p, q in zip(w, el)))
    rings = [ring(t, r, r + .5, r, n=12) for t, r in ((-4.2, 2.8), (-3.4, 4.1), (3.4, 4.1), (4.2, 2.8))]
    e.lay(f'{SIDE[side]} hand', loft(e, f, rings, snap, hard=False), lambda s: 'O' if abs(abs(s.t) - 1.4) < .42 and not s.cap else frost(s))


# ---- the Night: a crag of it, broken out of the sky. It has gone into six that still hold together, with a notch for his neck. (forward, to his right), px; and how thick each is
SHARDS = [([(9, -17), (0, -11), (-8, -7), (-15, -9), (-12, -29), (-3, -34), (7, -26)], 9),
          ([(8, 16), (7, 27), (-1, 32), (-10, 28), (-14, 10), (-8, 7), (0, 11)], 9),
          ([(-8, -7), (-8, 7), (-14, 10), (-20, 3), (-15, -9)], 6),
          ([(-12, -29), (-15, -9), (-20, 3), (-31, -7), (-40, -23), (-25, -27)], 12),
          ([(-14, 10), (-10, 28), (-19, 37), (-30, 27), (-32, 15), (-20, 3)], 11),
          ([(-20, 3), (-32, 15), (-46, 9), (-38, -4), (-31, -7)], 13)]
SETS = [(.4, 2, -3), (-.4, -2, 2), (.2, 0, 0), (-.8, 3, 1), (.7, -2, -2), (-.2, 2, 3)]                                                    # how each lies: so much higher, so far tipped (pitch, roll)
SPREAD = [(7, -9, 5), (6, 9, 6), (0, 0, 9), (-6, -10, 4), (-6, 10, 5), (-11, 1, 7)]                                                     # and where it goes to as they come apart


def middle(poly):
    return tuple(sum(p[k] for p in poly) / len(poly) for k in (0, 1))


def shard(e, f, poly, thick, snap, part='slab', outer=lambda x, y: True):
    """One piece of it: on top one looks into the Night, and below that is where it was broken off, in facets, narrower and narrower. f: its frame, the middle of its top. outer: whether that
    place on its edge is on the edge of the whole."""
    x0, y0 = middle(poly)

    def at(k, z, by=0, drop=0, to=(0, 0)):
        return [(x0 + to[0] + (x - x0) * (k + by * (i % 2)), y0 + to[1] + (y - y0) * (k + by * (i % 2)), z - drop * (i % 2)) for i, (x, y) in enumerate(poly)]
    lean = (poly[0][0] - x0) * .3, (poly[0][1] - y0) * .3                                                                                # (its point isn't under its middle)
    seen = look(e.v, f, [at(.06, -thick * 1.5, 0, 0, lean), at(.62, -thick * .62, .24, 1.6, tuple(q * .5 for q in lean)), at(1, -1.2, 0), at(1, 0)], DEPTH, snap, hard=True)

    def paint(s):
        return 'n' if s.cap > 0 else 'P' if s.cap < 0 else 'PPQR'[step(s.light, -.3, .06, .5)]
    e.lay(part, seen, paint)
    top = {q for q, s in seen.items() if s.cap > 0}
    for q in top:                                       # a line of light runs along its edge: a bright one round the whole, a dim one where two of them meet
        x, y = q
        if e.at[q][2] != part or e.at[q][1] != 'n':
            continue
        s = seen[q]
        if away(poly, *s.p[:2]) < 1.3 and not outer(*s.p[:2]):
            if (x, y - 1) not in top or (x + 1, y) not in top:
                e.at[q] = e.at[q][0], 'Q', part, True
        elif (x, y - 1) not in top:
            e.at[q] = e.at[q][0], 'm', part, True
        elif (x - 1, y) not in top or (x + 1, y) not in top:
            e.at[q] = e.at[q][0], 'l', part, True


def seam(i):
    """Whether a place on the edge of that shard is on the edge of the whole, too: no other one lies there."""
    others = [p for k, (p, _) in enumerate(SHARDS) if k != i]
    return lambda x, y: all(away(p, x, y) > 2.4 for p in others)


OUTER = [seam(i) for i in range(6)]


# what has crumbled off it hangs in the air round it: (forward, to his right, up), how big, its beat
CRUMBS = [(15, -23, 6, 2.5, .1), (-41, 22, 3, 2.9, .45), (5, 37, 5, 2.2, .8), (-47, -13, 6, 2.4, .25), (-20, -36, 8, 2, .6)]


def slab(e, pose):
    if not pose.load:
        return
    f = pose.slab()
    snap = spot(e.v, f.o)
    for a, b, c, r, beat in CRUMBS:
        k = 1 + .5 * pose.apart
        at = f(a * k, b * k, c * k + 1.6 * math.sin(TAU * (pose.flow + beat)) + 8 * pose.apart)
        poly = [(r * q * math.cos(TAU * i / 4 + beat * 7), r * q * math.sin(TAU * i / 4 + beat * 7)) for i, q in enumerate((1.2, .8, 1, .9))]
        seen = look(e.v, Frame(at, f.f, f.r, f.u), [[(0, 0, -r * 1.3)] * 4, [(x, y, 0) for x, y in poly]], DEPTH, spot(e.v, at), hard=True)
        e.lay('slab', seen, lambda s: 'l' if s.cap > 0 and s.p[0] < 0 else 'n' if s.cap > 0 else 'PQR'[step(s.light, -.1, .3)])
    for i, ((poly, thick), (up, pitch, roll), (df, dr, dz)) in enumerate(zip(SHARDS, SETS, SPREAD)):
        x0, y0 = middle(poly)
        k = pose.apart
        g = f.turned((x0 + df * k, y0 + dr * k, 6 + up + dz * k), pitch=pitch + df * k, roll=roll + dr * k)
        shard(e, Frame(g(-x0, -y0, 0), g.f, g.r, g.u), poly, thick, snap, outer=OUTER[i] if k < .2 else lambda x, y: True)


# ---- his cloak: the lower half of it is Night, and it still falls
ACROSS = 22


def torn(u):
    """How far down it still goes there: long tongues, and between them it is gone."""
    k = abs(((u * 2.4 + 9.2) % 1) * 2 - 1)
    return 1 - .26 * k ** 1.2 - .09 * math.sin(6 * u + 1) - (.16 if .3 < u < .5 else 0)


def eaten(u, beat):
    """And from where on it is Night."""
    return .44 + .2 * abs(((u * 1.9 + 7.4) % 1) * 2 - 1) + .02 * math.sin(beat + 4 * u)


def cloak(e, pose):
    us, ts = [-1 + 2 * i / ACROSS for i in range(ACROSS + 1)], [j / DOWN for j in range(DOWN + 1)]
    rings = [[(0, u, t) for u in us] + [(1, u, t) for u in us[::-1]] for t in ts]
    wind = pose.wind * (1 - .5 * abs(e.v.near(*pose.hips().f[:2])))
    placed = [[knight.cloth(pose, u, t, 0, wind) for u in us] + [knight.cloth(pose, u, t, 1, wind) for u in us[::-1]] for t in ts]
    beat = TAU * pose.flow

    def paint(s):
        u, t = s.p[1], s.p[2]
        end, night = torn(u), eaten(u, beat)
        if t > end:
            return None
        if t > night:
            return 'l' if t < night + .022 else 'n'
        k = step(s.light + .3 * math.sin(TAU * (1.5 * u + .06 * math.sin(beat)) + .8 + t), -.16, .22, .6)
        if s.p[0] < .5:                                 # its inner side is still what it was
            return '1556'[k]
        if knight.sun(u * (WIDE + 8.4 * t), (.44 - t) * FALL):       # the Keepers' sun, going down
            return 'yyzz'[k]
        return '1234'[k]
    e.lay('cloak', look(e.v, Frame(), rings[::-1], DEPTH, spot(e.v, pose.chest().o), caps=False, placed=placed[::-1]), paint)


# ---- the lantern, at his belt
def lantern(e, pose):
    here = copy.copy(pose)
    here.arm = lambda side: (None, None, pose.hook())
    knight.lantern(e, here)


def flame_at(pose):
    return tuple(p + 17.4 * q for p, q in zip(pose.hook(), hangs(pose)))


# ---- his helm: a piece of its crown is gone
CROWN = [(-52, 13), (-40, 17), (-14, 16.6), (-19, 13.6), (-10, 11.8), (-28, 10), (-40, 11.2)]


SPLITS = ((-3, 18.8), (2, 16.2), (-3, 13.6), (3, 11.2), (-2, 8.6), (3, 5.8), (-3, 3), (1, 0), (-2, -3))                              # the line along which it breaks: (degrees round, up)


def split_at(t):
    for (a, z), (b, y) in zip(SPLITS, SPLITS[1:]):
        if y <= t <= z:
            return (a + (b - a) * (z - t) / (z - y)) * .16
    return 0


def halves(e, pose):
    """The helm in two, on its way down."""
    wide, fallen, turn = pose.halves
    f, snap = pose.head(), spot(e.v, pose.head().o)
    for side in (1, -1):
        g = Frame(tuple(o + side * wide * r - (fallen if i == 2 else 0) + .3 * wide * q for i, (o, r, q) in enumerate(zip(f.o, f.r, f.f))), f.f, f.r, f.u).turned(roll=side * turn, yaw=side * turn * .5)
        seen = loft(e, g, plate(HELM, 28), snap, hard=False)
        px = iron(e, g, seen, dim=-1, ridge=.5, glow=.8)
        for q, s in seen.items():
            d = s.p[1] * side - split_at(s.t) * side
            if d < 0:
                px[q] = None
            elif s.p[0] > 0 and knight.slot(s.p[1], s.t) > 0:
                px[q] = 'o'
            elif d < 1.7:                               # where the stroke went through it still glows
                px[q] = 'W' if d < .8 and s.light > 0 else 'F' if d < 1 or s.light > .1 else 'E'
        e.lay('helm', seen, {q: c for q, c in px.items() if c})


def helm(e, pose):
    snap = knight.head(e, pose)
    f = pose.head()
    seen = loft(e, f, plate(HELM, 28), snap, hard=False)
    hollow(e, 'head', seen, [CROWN])
    for line, ch in ((((-10, 11.8), (6, 13.2), (2, 16), (16, 17.4)), 'm'), (((-28, 10), (-36, 6), (-27, 2.4), (-34, -1.4)), 'm'), (((6, 13.2), (22, 11.4), (30, 13.4)), 'l'), (((160, 15), (172, 11), (158, 8)), 'l')):
        crack(e, 'head', f, HELM, line, snap, ch)
    if pose.crack:                                      # and here a stroke of dawn has gone through it
        n = max(2, near(len(SPLITS) * pose.crack))
        crack(e, 'head', f, HELM, SPLITS[:n], snap, 'W')
        crack(e, 'head', f, HELM, [(a + 5, z) for a, z in SPLITS[:n]], snap, 'F')
    return snap


# ---- his sword: where it goes into the ground it ends, and there the earth has broken up round it
HEAP = [(-9.4, -2.4), (-10, .4), (-7, 2.2), (-5.4, 5), (-3, 3.4), (-.6, 5.6), (1.8, 4.4), (3.6, 6), (6, 2.8), (8.4, 2), (9.8, -.8), (6.6, -3.4), (1, -4.6), (-5, -4)]
CLODS = [(-13, 0, 2), (12.4, -2, 2), (14, 2.6, 1), (-11, -4.6, 1), (4, -7, 1)]                                     # what has rolled off it: across, down the picture, how big
FLIES = [(-9, 13, 2), (-4, 19, 1), (3, 17, 2), (8, 12, 1), (13, 8, 2), (-14, 7, 1), (6, 23, 1)]


def heap(e, pose, x, z, depth):
    k, high = pose.heap
    p = Part(e.cv, 'sword')
    p.fill([(x + a * k * 1.14, z + b * k * 1.1 - .3) for a, b in HEAP], '@')
    p.fill([(x + a * k * .96, z + b * k * .9) for a, b in HEAP], '$')
    p.tone([(x + a * k, z + b * k) for a, b in ((2.4, 9), (12, 5), (12, -6), (-2, -7), (2.6, -1.6), (4.4, 1.4))], '#')
    p.tone([(x + a * k, z + b * k) for a, b in ((-11, .6), (-6, 7), (-3.8, 5), (-6.4, 1.2))], '&')
    p.tone([(x + a * k, z + b * k) for a, b in ((-2.6, 3.6), (-.6, 7), (1.2, 6), (-.4, 2.6))], '&')
    for a, b, big in CLODS + ([(a, b * high, big) for a, b, big in FLIES] if high else []):
        p.stamp(['&$', '#@'] if big > 1 else ['$'], near(x + a * k), near(z + b * k))
    e.pen('sword', p, depth)


def sword(e, pose):
    at, way = pose.sword()
    if pose.stuck:
        here = copy.copy(pose)
        here.arm, here.way, here.thrust = (lambda side: (None, None, at)), (lambda: way), 0
        pose = here
    t = at[2] / -way[2] if way[2] < -.3 else 99
    if t > knight.GUARD + knight.BLADE - .5:
        return knight.sword(e, pose)
    dx, dz = spot(e.v, at)
    (ax, az), (bx, bz) = e.v.at(*at), e.v.at(*(a + t * w for a, w in zip(at, way)))
    long = math.hypot(bx - ax, bz - az) or 1
    ux, uz, bx, bz, pen = (bx - ax) / long, (bz - az) / long, bx + dx, bz + dz, e.pen

    def above(part, drawn, depth, kept=True):
        box = drawn.mask.getbbox()
        for Y in range(box[1], box[3]) if box else ():
            for X in range(box[0], box[2]):
                x, z = X - e.cv.cx + .5, e.cv.gy - 1 - Y + .5
                if (x - bx) * ux + (z - bz) * uz > 0:
                    drawn.mask.putpixel((X, Y), 0)
        pen(part, drawn, depth, kept)
    e.pen = above
    try:
        res = knight.sword(e, pose)
    finally:
        del e.pen
    d = e.depth(tuple(a + t * w for a, w in zip(at, way))) + 3
    heap(e, pose, bx, bz, lambda X, Y: d)
    return res


# ---- Aldric's head. It turns by eighths (mirrorknight.head_frame), so in each view it is always the same drawing: the face of the statue, and nothing warm left in it but the last of two embers
SKULL = turned((-2.6, 6, 2.4, 4.4), (-1, 7.1, 3.4, 5.9), (2, 7.5, 4.8, 6.9), (6, 7.6, 6.8, 7.3), (11, 7.5, 7.5, 7.4), (14.4, 6.6, 7, 6.6), (16.4, 4.8, 5.4, 5), (17.4, 1.6, 2, 1.8))
BEARD = turned((-7.6, 2.6, -.6, 1.2), (-6, 5.4, .6, 3.4), (-3.4, 7.6, 1.6, 5.6), (0, 8.4, 3.6, 7), (3, 8.3, 5.2, 7.7), (6.4, 7.9, 6.6, 7.8))
HAIR = turned((-.6, 4, 6.8, 6.6), (3, 7, 8.6, 8), (8, 7.9, 9.3, 8.4), (12.4, 7.9, 9.3, 8.5), (15.6, 6.8, 8.4, 7.5), (17.6, 4.6, 6, 5.2), (18.6, 1.6, 2.4, 2), n=36)


def beard_to(a):
    """How high his beard goes, so far round from his chin: a moustache in front, and at the side up into his hair."""
    a = abs(a)
    return 2.7 if a < 24 else 1.7 + (a - 24) * .02 if a < 50 else 2.2 + (a - 50) * .24 if a < 104 else -99


def hair_from(a):
    """How low his hair comes: it has gone back at his temples; his whiskers run down into his beard, it goes over his ears, and to the nape."""
    a = abs(a)
    return 14 if a < 9 else 14 + (a - 9) * .1 if a < 30 else 16 - (a - 30) * .34 if a < 58 else 6.4 if a < 80 else 9.4 if a < 102 else .6


def grey(s, k=0.0):
    """His hair is combed back, and tied: from his brow the strands go over his head, and from everywhere behind to that place at his nape. Each is a lock with its own light and a dark line beside it."""
    x = s.p[1] * .62 if s.t > 12.6 and s.p[0] > -4 else math.atan2(s.p[1], s.t - .6) * 3.2 if s.p[0] < 0 else 4 + s.t * .46 - s.p[0] * .1
    lock = x % 1
    if lock < .2:
        return '89'[s.light + k > .3]
    return '90%%'[step(s.light + .16 * math.sin(2.4 * math.floor(x) + 1) - .2 * (lock > .74) + k, .02, .5, .86)]


def bare(e, pose):
    f, way, nod = head_frame(e.v, pose)
    at = spot(e.v, f.o)
    e.lay('head', loft(e, f, SKULL, at, hard=False), lambda s: 'STUYZ'[1 + step(s.light, -.24, .1, .5)])
    if abs(way) in (1, 2, 3):                           # an ear
        ear = f.turned((-1.6, (1 if way > 0 else -1) * 7.7, 6.4))
        e.lay('head', loft(e, ear, turned((-2.6, .6), (-1.2, 1.7), (1.4, 2.2), (2.8, .8)), at, hard=False), lambda s: 'TU'[s.light > .1])
    e.lay('head', loft(e, f, HAIR, at, hard=False), lambda s: grey(s) if s.t > hair_from(s.a) + .5 * math.sin(s.a * .5) else None)
    e.lay('head', loft(e, f, BEARD, at, hard=False), lambda s: '890%'[step(s.light + .16 * math.sin(s.a * .17 + s.t * .3), -.1, .26, .66)] if s.t < beard_to(s.a) + .5 * math.sin(s.a * .33) else None)
    tail = [f(-7.6, 0, 6), f(-11.6, .4, 4.6), f(-14.4, .9, -1), f(-14.8, 1.2, -8)]                                                       # and tied there
    e.lay('head', hose(e, tail, (2.2, 2.4, 2.1, .7), f.r, at), lambda s: '890%'[step(s.light + .2 * math.sin(s.a * .1), 0, .4, .8)])
    e.lay('head', hose(e, [f(-8.8, .1, 6), f(-10.8, .3, 5)], (2.8, 2.8), f.r, at), lambda s: '56'[s.light > .2])
    return at, f, way, nod


# his face, a string for each row down, as seen from the front (0), and from his right quarter (1) and side (2), turned to our right: (the rows, the column of the first pixel from his middle, the row of
# the first above his chin)
FACES = {
    'tired': {'brows': {0: (['..98..89..', '988....889', '8........8'], -5, 11), 1: (['.98...89', '88.....8'], -2, 11), 2: (['.89', '88.'], 4, 11)},
              'eyes': {0: (['888....888', 'SDE....EDS', '!SS....SS!', '.!!....!!.'], -5, 8), 1: (['888..888', 'SDE...ED', '!SS...SS', '.!!...!.'], -2, 8), 2: (['.88', '.DE', '.SS', '.!.'], 3, 8)},
              'mouth': {0: (['..88..', '888888', '8....8'], -3, 2), 1: (['..88.', '88888', '8...8'], 0, 2), 2: (['.88', '888', '8..'], 4, 2)}},
    'look': {'brows': {0: (['.98....89.', '888....888'], -5, 12), 1: (['.98...89', '888...88'], -2, 12), 2: (['.89', '888'], 4, 12)},
             'eyes': {0: (['888....888', 'SEF....FES', 'SDE....EDS', '!!!....!!!'], -5, 9), 1: (['888..888', 'SEF...FE', 'SDE...ED', '!!!...!!'], -2, 9), 2: (['.88', '.EF', '.DE', '.!!'], 3, 9)},
             'mouth': {0: (['.8888.', '.8oo8.', '..88..'], -3, 2), 1: (['.888.', '.8o8.', '..8..'], 0, 2), 2: (['.88', '.8o', '..8'], 4, 2)}},
    'shut': {'brows': {0: (['..98..89..', '988....889', '8........8'], -5, 11), 1: (['.98...89', '88.....8'], -2, 11), 2: (['.89', '88.'], 4, 11)},
             'eyes': {0: (['UUU....UUU', 'TTT....TTT', '888....888', '!!!....!!!'], -5, 8), 1: (['UUU...UU', 'TTT...TT', '888...88', '!!!...!!'], -2, 8), 2: (['.UU', '.TT', '.88', '.!!'], 3, 8)},
             'mouth': {0: (['..88..', '888888', '8....8'], -3, 2), 1: (['..88.', '88888', '8...8'], 0, 2), 2: (['.88', '888', '8..'], 4, 2)}},
    'strain': {'brows': {0: (['88......88', '.888..888.', '...8..8...'], -5, 11), 1: (['88.....8', '.888.888', '...8.8..'], -2, 11), 2: (['88.', '.88', '..8'], 4, 11)},
               'eyes': {0: (['888....888', 'SEE....EES', '!!!....!!!'], -5, 8), 1: (['888..888', 'SEE...EE', '!!!...!!'], -2, 8), 2: (['.88', '.EE', '.!!'], 3, 8)},
               'mouth': {0: (['888888', '8ZYZY8', '888888'], -3, 2), 1: (['88888', '8ZYZ8', '88888'], 0, 2), 2: (['888', '8ZY', '888'], 4, 2)}},
    'gentle': {'brows': {0: (['..98..89..', '988....889'], -5, 11), 1: (['.98...89', '88.....8'], -2, 11), 2: (['.89', '88.'], 4, 11)},
               'eyes': {0: (['888....888', 'SEF....FES', 'USS....SSU'], -5, 8), 1: (['888..888', 'SEF...FE', 'USS...SS'], -2, 8), 2: (['.88', '.EF', '.SS'], 3, 8)},
               'mouth': {0: (['8....8', '888888', '..00..'], -3, 2), 1: (['8...8', '88888', '..00.'], 0, 2), 2: (['..8', '888', '.0.'], 4, 2)}}}
NOSE = {0: (['YZ', 'YZ', 'ZZT', 'TTS'], -1, 8), 1: (['.Z.', '.ZZ', 'TZZ', 'STT'], 2, 8), 2: (['Z..', 'ZZ.', 'ZZZ', 'TTT'], 6, 8)}
GAUNT = {0: (['T........T', 'TT......TT', '.S......S.'], -5, 5), 1: (['TT......', '.TS.....'], -3, 5), 2: (['.T', 'TS'], 2, 5)}


def features(cv, v, pose, e, seen):
    """Aldric's: the straight nose, the heavy brow, and what fifty years have done."""
    p = Part(cv, 'eyes', edge=None, crease=False)
    at, f, way, nod = seen
    k = abs(way)
    if k > 2 or not e.sees(f(7.4, 0, 7), 6):
        return p
    x, z = v.at(*f(0, 0, 0))
    x, z = near(x + at[0]), near(z + at[1]) - {0: 3, 1: 3, 2: 0}[k] - nod

    def put(rows, left, up):
        if way < 0:
            wide = max(map(len, rows))
            rows, left = [r.ljust(wide, '.')[::-1] for r in rows], -left - wide
        p.stamp(rows, x + left, z + up)
    look_ = FACES[pose.face]
    for q in (GAUNT, look_['brows'], look_['eyes'], NOSE, look_['mouth']):
        put(*q[k])
    return p


def layers(draw, pose):
    return compose([p for p in draw(pose) if p], DARK, least=((4, 'edcba'), (4, '4321'), (4, '765'), (3, 'kjih'), (3, 'rqp'), (4, 'n'), (3, 'PQR'), (3, 'ZYUTS'), (3, '%098')))


def ink(draw, pose, table=None):
    """table: other tones for all of him."""
    res = layers(draw, pose)
    if table:
        lut = [ord(table.get(chr(k), chr(k))) if k else 0 for k in range(256)]
        res = [(n, i.point(lut), m) for n, i, m in res]
    return flat(res, PAL)
