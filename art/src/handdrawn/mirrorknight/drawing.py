"""How the Mirror Knight is drawn: each plate of his armour laid out once (lib/plate.py) and seen from all eight sides, his cape a
sheet of shadow that hangs from his shoulders, and Lio's face placed pixel by pixel. Two materials on every plate: steel polished
until it is a mirror, and a rim of gold."""
import math

from handdrawn.sentinel.drawing import spot
from lib.pen import Canvas, Part, compose, flat, lick, ribbon
from lib.plate import LIGHT, Frame, along, dot, look, step, turned, unit

from .palette import DARK, PAL
from .skeleton import DEPTH, SHIELD, SHOULDER, SWORD, clamp, heading, mix, near

W, H, CX, GY = 152, 144, 76, 112                    # the cell, his middle and the ground row under him
TAU = 2 * math.pi
SIDE = {1: 'right', -1: 'left'}


def canvas():
    return Canvas(W, H, CX, GY)


def lay(p, seen, paint, crease=True):
    """Puts a plate on a part, in the tones that `paint` gives each bit it sees (None: there is a hole); where it lies on what the
    part has already, a line runs round it."""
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


BANDS = 'abcdcf', (.12, .42, .72, .9, .965)


def mirror(s, dim=0):
    """What a polished plate shows: the dark ground, the night sky, and one hard glint in it. The edge away from the light has a
    little of it back."""
    v = s.light
    if v < -.02:
        k = 2 if s.n[0] > .74 or s.n[1] < -.62 else 0
    else:
        k = 'abcdef'.index(BANDS[0][step(v, *BANDS[1])])
    return 'abcdef'[max(0, k - dim)]


def streak(s, low, high):
    """A long plate: the sky stands in it as one hard line."""
    k = (s.n[0] * LIGHT[0] + s.n[2] * LIGHT[2]) / (math.hypot(LIGHT[0], LIGHT[2]) * (math.hypot(s.n[0], s.n[2]) or 1))
    if low < s.t < high and k > .95:
        return 'e' if s.t > low + 1.4 else 'd'
    return mirror(s)


def gold(s, dim=0):
    return 'ghiij'[max(0, step(s.light, .06, .36, .7, .93) - dim)]


# ---- his chest: a ridge down the middle of it, the family's sun on the ridge, a gold rim at the neck and the waist
CHEST = turned((-1, 6.2, 5.4, 7.4), (1.6, 6.4, 5.6, 7.6), (6, 8.8, 6.6, 9.2), (11, 10.2, 7.4, 10.6), (15, 9, 7.4, 10.8), (17.6, 6.6, 6.2, 8), (19.2, 5, 5, 5.8), n=28)
COLLAR = turned((17.6, 5.6, 5.6, 6), (21.4, 4.8, 5, 5.2))


def ridged(v, f, s, k=.42):
    """The light on a plate with a ridge down its front: each half of it is flat and looks to its own side."""
    way = 1 if s.p[1] > 0 else -1
    r = tuple(way * k * q for q in f.r)
    n = unit((s.n[0] + r[0] * v.c + r[1] * v.s, s.n[1] + r[2], s.n[2] - r[0] * v.s + r[1] * v.c))
    return dot(n, LIGHT)


def sun(x, t):
    """The sun of the Keepers, x to the side and t up from its middle."""
    d, a = math.hypot(x, t), math.degrees(math.atan2(t, x)) % 45
    if d < 2.4:
        return 'j' if t - x > -.4 else 'i'
    if d < 3.2:
        return 'a'
    return 'i' if d < 5.4 and min(a, 45 - a) < 12 else None


def chest(cv, v, pose):
    f = pose.chest()
    p = Part(cv, 'chest')

    def paint(s):
        if s.cap:
            return 'a'
        a, t = s.a, s.t
        x = math.radians(a) * 9.6
        if t < 1.2 or 16.6 < t < 18:
            return gold(s)
        if abs(a) < 74:
            s.light = ridged(v, f, s)
            if (mark := sun(x, t - 10.6)):
                return mark
        if abs(abs(a) - 96) < 5 and t < 16:
            return 'a'                                      # where its two halves are buckled
        return mirror(s)
    lay(p, look(v, f, COLLAR, DEPTH, spot(v, f.o)), lambda s: 'a' if s.cap else gold(s) if s.t > 20.2 else mirror(s, 1))
    lay(p, look(v, f, CHEST, DEPTH, spot(v, f.o)), paint)
    return p.tidy(gap=0, passes=1)


# ---- the skirt of plates below it, and the two that hang before his thighs
FAULDS = turned((2.4, 6.4, 5.8, 7.8), (0, 7.2, 6.4, 8.8), (-2.6, 8.4, 7.4, 10), (-5.4, 9.4, 8.4, 11), n=28)
TASSET = [[(c * 1.2 + b, r * w, t) for c, r, b in ((1, -1, 0), (1, -.5, .5), (1, 0, .8), (1, .5, .5), (1, 1, 0), (-1, 1, 0), (-1, 0, .4), (-1, -1, 0))]
          for t, w in ((-10.4, .3), (-8.6, 2.6), (-5.4, 3.7), (-1, 3.9), (0, 3.7))]


def faulds(cv, v, pose):
    f = pose.hips()
    p = Part(cv, 'faulds')

    def paint(s):
        if s.cap:
            return 'a'
        if s.t < -4.2 or .9 > s.t > .1:
            return gold(s, 0 if s.t < -4.2 else 1)
        return 'a' if -2 > s.t > -2.9 else mirror(s, 1 if s.t < -2.9 else 0)
    lay(p, look(v, f, FAULDS[::-1], DEPTH, spot(v, f.o)), paint)
    return p.tidy(gap=0, passes=1)


def tasset(cv, v, pose, side):
    """It hangs from the skirt and swings with his thigh."""
    hip, knee, _, _ = pose.leg(side)
    swing = math.degrees(math.atan2(knee[0] - hip[0], hip[2] - knee[2]))
    f = pose.hips().turned((7.4, side * 5.4, -3.6), yaw=side * 18, pitch=-clamp(swing * .6, 3, 46))
    p = Part(cv, f'{SIDE[side]} tasset')

    def paint(s):
        if s.t < -7.6 or abs(s.p[1]) > (3.8 if s.t > -5.6 else 3.4) - 1.1:
            return gold(s)
        return mirror(s)
    lay(p, look(v, f, TASSET, DEPTH, spot(v, f.o)), paint)
    return p.tidy(gap=0, passes=1)


# ---- his legs: a plate round the thigh, a cap with a gold rim on the knee, a greave, a long shoe of plates
THIGH = turned((0, 4.3), (7, 4.4), (12, 3.8))
SHIN = turned((0, 2.9), (1.6, 3.2), (6.4, 4.1), (9.6, 3.8), (11.4, 3))
KNEE = turned((-3.8, 1.2), (-2.6, 3.2), (0, 4), (2.6, 3), (3.8, .4))
SHOE = [[(f, r * w, u * h) for r, u in ((0, 0), (1, 0), (1, .5), (.6, 1), (0, 1.1), (-.6, 1), (-1, .5), (-1, 0))]
        for f, w, h in ((-4.4, 2.2, 3.4), (-3.4, 3.1, 4.6), (1, 3.5, 4.8), (5, 3.5, 3.6), (8.4, 2.6, 2.6), (10.8, .9, 1.4))]


def leg(cv, v, pose, side):
    hip, knee, ankle, foot = pose.leg(side)
    p = Part(cv, f'{SIDE[side]} leg')
    out = Frame().turned(yaw=foot[4]).f
    shank = along(ankle, knee, out)
    sole = Frame(foot[:3]).turned(yaw=foot[4], pitch=-foot[3])
    shoe = Frame(sole.o, sole.u, tuple(-q for q in sole.r), sole.f)     # (its rings run along the foot)
    parts = [(v.near(*foot[:2]) - .4, shoe, [[(u, -r, f) for f, r, u in q] for q in SHOE],
              lambda s: 'a' if s.n[1] < -.5 or s.t % 3.4 < 1 and s.t > .5 else mirror(s, 1)),
             (v.near(*mix(ankle, knee, .5)[:2]), shank, SHIN, lambda s: gold(s) if s.t > 9.6 else 'a' if s.t < 1 else streak(s, 1.6, 8.4)),
             (v.near(*mix(hip, knee, .5)[:2]) - 3, along(knee, hip, out), THIGH, lambda s: mirror(s, 1)),
             (v.near(*knee[:2]) + 3, Frame(knee, shank.f, shank.r, shank.u), KNEE, lambda s: gold(s) if s.t < -1.2 else mirror(s))]
    for _, f, rings, paint in sorted(parts, key=lambda q: q[0]):
        lay(p, look(v, f, rings, DEPTH, spot(v, f.o)), paint)
    return p.tidy(gap=6, passes=1)


# ---- his arms: a dark sleeve from the shoulder to a cap on the elbow, a vambrace with a gold cuff, a gauntlet
ELBOW = turned((-3.2, 1), (-2.2, 2.8), (0, 3.4), (2.2, 2.8), (3.2, .4))
VAMBRACE = turned((0, 3.1), (2, 3.5), (7, 2.8), (9.2, 2.7))
FIST = turned((-3.2, 2.2, 2, 2.4), (-2.2, 3, 2.7, 3.2), (1.2, 3.2, 2.8, 3.4), (2.8, 2.4, 2.2, 2.6), square=.5)


def sleeve(cv, v, pose, side):
    a, e, _ = pose.arm(side)
    p = Part(cv, f'{SIDE[side]} sleeve')
    f = along(e, a)
    lay(p, look(v, f, turned((0, 3.1), (math.dist(a, e), 3.7)), DEPTH, spot(v, f.o)), lambda s: 'aab'[step(s.light, .3, .8)])
    return p.tidy()


def arm(cv, v, pose, side):
    a, e, w = pose.arm(side)
    p = Part(cv, f'{SIDE[side]} arm')
    fore = along(e, w, (1, 0, .2))
    parts = [(v.near(*mix(e, w, .4)[:2]), fore, VAMBRACE, lambda s: gold(s) if s.t > 7.4 else mirror(s)),
             (v.near(*e[:2]) + 1.5, Frame(e, fore.f, fore.r, fore.u), ELBOW, mirror),
             (v.near(*w[:2]) + 2, Frame(mix(e, w, 1.12), fore.f, fore.r, fore.u), FIST, lambda s: 'a' if s.t < -2.4 else mirror(s))]
    for _, f, rings, paint in sorted(parts, key=lambda q: q[0]):
        lay(p, look(v, f, rings, DEPTH, spot(v, f.o)), paint)
    return p.tidy(gap=6, passes=1)


# ---- the plates on his shoulders: a dome over one lame, gold round the edge
PAULDRON = turned((-5, 5.8), (-2.6, 5.8), (-2.5, 6.8), (0, 7.1), (2.6, 6.6), (4.8, 4.8), (6, 2.6), (6.5, .3), n=26)


def shoulder(cv, v, pose, side):
    a, e, _ = pose.arm(side)
    out = clamp(math.degrees(math.atan2((e[1] - a[1]) * side, max(1, a[2] - e[2]))), 0, 80)
    f = pose.chest().turned((SHOULDER[0], side * (SHOULDER[1] + .6), SHOULDER[2] + .8), roll=side * (12 + .3 * out))
    p = Part(cv, f'{SIDE[side]} shoulder')

    def paint(s):
        if s.cap < 0:
            return None                                     # its open end: the arm comes out of it
        if s.t < -2.5:
            return 'a' if s.t > -3.4 else mirror(s, 1)
        return gold(s) if s.t < -.9 else mirror(s)
    lay(p, look(v, f, PAULDRON, DEPTH, spot(v, f.o)), paint)
    return p.tidy(gap=0, passes=1)


# ---- his shield: round, bowed, a mirror in a gold rim. What stands in it: the sky, a horizon, the dark ground
ROUND = 11.6


def shield_frame(pose):
    if 'shield' in pose.apart:
        at, yaw, pitch, roll = pose.apart['shield']
        return Frame(at).turned(yaw=yaw, pitch=pitch, roll=roll)
    e, w = pose.arm(SHIELD)[1:]
    az, back, spin = pose.shield
    n = heading(az, back)
    f = Frame(mix(e, w, .7)).turned(yaw=az, pitch=-back)
    return Frame(tuple(o + 3 * q for o, q in zip(f.o, n)), f.f, f.r, f.u).turned(roll=spin)


DISC = [[(u, r * math.cos(TAU * i / 32), r * math.sin(TAU * i / 32)) for i in range(32)] for u, r in ((-1.6, ROUND - .6), (-.9, ROUND), (.1, ROUND), (.9, ROUND - 2.2), (1.9, 6), (2.3, .3))]


def shield(cv, v, pose):
    f = shield_frame(pose)
    p = Part(cv, 'shield')
    face = v.near(*f.f[:2]) + DEPTH * f.f[2]
    # its rings run along the way it looks
    g = Frame(f.o, f.u, tuple(-q for q in f.r), f.f)
    rings = [[(z, -y, u) for u, y, z in q] for q in DISC]

    def paint(s):
        up, r = s.p[0], -s.p[1]
        d = math.hypot(up, r)
        if s.cap < 0:                                       # its back: two straps on dark leather
            return gold(s, 1) if d > ROUND - 2 else 'M' if abs(r - 2.6) < 1.1 or abs(r + 3.4) < 1.1 else 'L' if d < ROUND - 3 else 'a'
        if d > ROUND - 2.3:
            return gold(s)
        if d > ROUND - 3.3:
            return 'a'
        x = (r * f.r[0] + up * f.u[0]) * v.c + (r * f.r[1] + up * f.u[1]) * v.s     # across the picture, as we see it
        z = r * f.r[2] + up * f.u[2]
        slant = x + z * .8 + 3.2 - pose.glint
        if pose.flash > .3 and d < 14 * pose.flash:
            return 'f' if d < 9 * pose.flash else 'X'
        if abs(slant) < 1.4 or abs(slant - 3.6) < .7:
            return 'f'
        horizon = -1.4 + 1.1 * math.sin(.55 * x + .6)
        if z > horizon + 5:
            return 'c'
        if z > horizon + 1.6:
            return 'd'
        if z > horizon:
            return 'e'
        return 'a' if z > horizon - 2.4 else 'b'
    lay(p, look(v, g, rings, DEPTH, spot(v, f.o), hard=False), paint)
    del face
    return p.tidy(gap=0, passes=1)


# ---- his sword. His fist closes round the grip a little below the cross guard: leather shows on both sides of it, the guard is
# clear of his fingers, and a round pommel ends it. (From the middle of his fist, along the sword:)
POMMEL, GUARD, BLADE = 9.6, 7.0, 31.0
CLEAR = 7.0, 8.4                                    # so many pixels off they are drawn at the least, the guard and the pommel


def grip(pose):
    """Where his sword is held, and the way it points."""
    if 'sword' in pose.apart:
        at, way = pose.apart['sword']
        return at, heading(*way)
    return mix(*pose.arm(SWORD)[1:], 1.12), heading(*pose.blade)


def sword(cv, v, pose):
    """-> [the blade, the grip with its pommel, the cross guard]"""
    f, way = grip(pose)
    dx, dz = spot(v, f)
    (ax, az), (bx, bz) = v.at(*f), v.at(*(p + (GUARD + BLADE) * q for p, q in zip(f, way)))
    ax, az, bx, bz = ax + dx, az + dz, bx + dx, bz + dz
    full = math.dist((ax, az), (bx, bz)) or 1
    x, z = (bx - ax) / full, (bz - az) / full               # along it, as it is seen
    left = (-z, x) if -z * -.56 + x * .62 > 0 else (z, -x)  # its side towards the light
    flat_ = full / (GUARD + BLADE)                          # how much of its length this view shows (pointing at us: none)
    guard, pommel = (max(k * flat_, least * min(1, 2 * flat_)) for k, least in zip((GUARD, POMMEL), CLEAR))
    k = (full - guard) / BLADE

    def on(t, side=0.0):
        return ax + x * t + left[0] * side, az + z * t + left[1] * side

    def q(t, side):
        return on(guard + t * k, side)

    def each(p):
        """Every pixel of a part: where it is, how far along the sword and how far to the light."""
        box = p.mask.getbbox() or (0, 0, 0, 0)
        for Y in range(box[1], box[3]):
            for X in range(box[0], box[2]):
                if p.mask.getpixel((X, Y)):
                    u, w = X + .5 - cv.cx - ax, cv.gy - Y - .5 - az
                    yield (X, Y), u * x + w * z, u * left[0] + w * left[1]
    blade = Part(cv, 'blade', edge='b' if pose.sweep else 'o')
    line = [q(0, 2.5), q(BLADE - 7, 2.2), q(BLADE, 0), q(BLADE - 7, -2.2), q(0, -2.5)]
    blade.fill(line, 'd')
    blade.tone([q(0, 2.7), q(BLADE - 7, 2.4), q(BLADE, .3), q(0, .3)], 'f')
    blade.tone([q(0, .5), q(BLADE * .7, .4), q(BLADE * .7, -.6), q(0, -.6)], 'b')
    hilt = Part(cv, 'hilt')
    hilt.fill(ribbon([on(-pommel), on(guard)], [2.3, 2.3]), 'L')
    for at, t, side in each(hilt):                          # leather, wound round it
        hilt.ink.putpixel(at, ord('g' if math.floor(t) % 3 == 0 else 'M' if side > -.2 else 'L'))
        hilt.kept.putpixel(at, 255)
    hilt.stamp(['.ii.', 'ijih', 'iihh', '.hg.'], near(on(-pommel)[0]) - 2, near(on(-pommel)[1]) + 2)
    cross = Part(cv, 'guard')
    cross.fill(ribbon([on(guard + 1.2, 6.6), on(guard, 4.6), on(guard, 0), on(guard, -4.6), on(guard + 1.2, -6.6)], [3.2, 2.5, 2.8, 2.5, 3.2]), 'i')
    ahead = x * -.56 + z * .62 > 0                          # (the light falls on the edge that looks up)
    for at, t, side in each(cross):
        up = (t - guard) * (1 if ahead else -1)
        cross.ink.putpixel(at, ord('j' if up > .6 and side > 1.6 else 'i' if up > .4 or side > 5.4 else 'g' if up < -.9 else 'h'))
        cross.kept.putpixel(at, 255)
    return [blade, hilt, cross]                             # (his fingers close over the grip: views.draw)


def swoosh(cv, v, pose):
    """The blade's way through the air, one clean crescent of light: its outer edge is where the tip went, and it thins out to
    nothing where it came from."""
    keys = [(at, heading(*way)) for at, way in pose.sweep] + [grip(pose)]
    n, tips, inner = 10, [], []
    steps = [(i, j / n) for i in range(len(keys) - 1) for j in range(n)] + [(len(keys) - 2, 1.0)]
    for m, (i, k) in enumerate(steps):
        u = m / (len(steps) - 1)
        at, way = mix(keys[i][0], keys[i + 1][0], k), unit(mix(keys[i][1], keys[i + 1][1], k))
        far, close = GUARD + BLADE, GUARD + BLADE * (1 - .94 * u ** 2.2)
        tips.append(v.at(*(p + far * q for p, q in zip(at, way))))
        inner.append(v.at(*(p + close * q for p, q in zip(at, way))))
    p = Part(cv, 'smear', edge='h')
    p.fill(tips + inner[::-1], 'Y')
    m = len(tips) // 5
    p.tone(tips[m:] + [mix(a, b, .6) for a, b in zip(tips, inner)][:m - 1:-1], 'X')
    p.tone(tips[2 * m:] + [mix(a, b, .3) for a, b in zip(tips, inner)][:2 * m - 1:-1], 'f')
    p.tone(tips[:m + 1] + inner[m::-1], 'i')                # (where it thins out it is gold)
    return p.tidy() if p.mask.getbbox() else p


# ---- his cape: a sheet of shadow that hangs from both shoulders. (u: across it, -1 to 1; t: down it, 0 to 1)
WIDE, LONG = 10.0, 37.0
ACROSS, DOWN = 16, 12
FOLDS = 2.6                                         # so many folds from one side to the other


def cape_at(pose, u, t, thick=0.0, wind=0.0):
    """Where a place on his cape is: it falls from his shoulders over his back, widens, waves, streams out as he runs, and its hem
    follows late."""
    top = pose.chest()(-5.4 - 1.6 * (1 - u * u), WIDE * u, 16.6 - 1.6 * u * u)
    then = pose.past(pose.late * t * 1.2)
    now = pose.past(0)
    wind = math.radians(90 * clamp(wind, 0, 1) * (.35 + .65 * t))
    long = LONG * t
    fold = math.sin(TAU * (FOLDS * u / 2 + .12 * math.sin(TAU * pose.flow)) + .8)
    wave = math.sin(TAU * (t * (.8 + .8 * pose.wind) - pose.flow) + u * .9)
    out = 4.4 * t + 1.6 * fold * (.35 + .65 * t) + (1.5 + 2.4 * wind) * wave * t
    back = Frame().turned(yaw=pose.turn + .5 * pose.twist).f
    down, off = long * math.cos(wind) - out * math.sin(wind), long * math.sin(wind) + out * math.cos(wind)
    seat = pose.hips()(-9, 0, 0)                        # (bowed, his hips are further back than his shoulders)
    off = max(off, sum((a - b) * q for a, b, q in zip(top, seat, back)) * min(1, down / max(1, top[2] - seat[2]))) + thick
    side = u * (10.4 + 1.4 * math.sin(TAU * pose.flow + 1)) * t
    lag = tuple((a - b) * min(1, 1.4 * t) for a, b in zip(then, now))
    x, y, z = top[0] - back[0] * off + lag[0], top[1] - back[1] * off + side + lag[1], top[2] - down + lag[2]
    return x, y, max(1.2 + .8 * t, z)


def cape(cv, v, pose):
    p = Part(cv, 'cape', edge='O')
    us = [-1 + 2 * i / ACROSS for i in range(ACROSS + 1)]
    rows = [j / DOWN for j in range(DOWN + 1)]
    rings = [[(0, u, t) for u in us] + [(1, u, t) for u in us[::-1]] for t in rows]
    wind = pose.wind * (1 - .5 * abs(v.near(*pose.hips().f[:2])))        # (streaming at us or away it is a bib, or a crown of flames)
    placed = [[cape_at(pose, u, t, 0, wind) for u in us] + [cape_at(pose, u, t, .7, wind) for u in us[::-1]] for t in rows]
    f = Frame()

    def paint(s):
        u, t = s.p[1], s.p[2]
        beat = TAU * pose.flow
        tongue = abs(((u * 2.7 + 9.5 + .1 * math.sin(9 * t + beat)) % 1) * 2 - 1)            # its hem runs out in tongues of fire
        hem = 1 - .2 * tongue - .07 * math.sin(5 * u + 1 + beat)
        if t > hem:
            return None
        burn = hem - t - .05 * tongue
        if burn < .055:
            return '5'
        if burn < .13:
            return '4'
        k = step(s.light, -.1, .3, .7)
        return '1233'[k] if s.p[0] > .5 else '1122'[k]
    lay(p, look(v, f, rings[::-1], DEPTH, (0, 0), caps=False, placed=placed[::-1]), paint)
    return whole(p.tidy(gap=4, passes=1))


def whole(p):
    """Drops what hangs loose from a part: the tip of a tongue whose root is thinner than a pixel."""
    left = {(x, y) for y in range(H) for x in range(W) if p.mask.getpixel((x, y))}
    pieces = []
    while left:
        todo, piece = [left.pop()], set()
        while todo:
            x, y = todo.pop()
            piece.add((x, y))
            for q in ((x + i, y + j) for i in (-1, 0, 1) for j in (-1, 0, 1)):
                if q in left:
                    left.remove(q)
                    todo.append(q)
        pieces.append(piece)
    for piece in sorted(pieces, key=len)[:-1]:
        for q in piece:
            p.mask.putpixel(q, 0)
    return p


# ---- his head: Lio's. It turns by eighths, so in each view it is always the same drawing.
SKULL = turned((-1.8, 5, 2.8, 3), (-.6, 6.4, 3.6, 5), (1.4, 7, 4.6, 6.4), (4, 7.3, 6.4, 7.2), (7.4, 7.5, 7.4, 7.5), (11.6, 7.4, 7.8, 7.7), (14.6, 6.8, 7.4, 7.1), (16.6, 5, 5.6, 5.4), (17.6, 1.6, 2, 1.8))
HAIR = turned((1.4, 6.4, 6.4, 7.4), (5, 8, 8.6, 8.7), (9.4, 8.9, 9.8, 9.5), (13.6, 9.1, 10, 9.6), (16.4, 8.4, 9.2, 8.8), (18, 7, 7.9, 7.5), (19.2, 4.6, 5.6, 5.2), (19.7, 1.6, 2.4, 2), n=36)
# (forward, to his right, up): where a tuft of his hair stands, and where its tip is, how wide
TUFTS = [((-1.4, .6, 17.2), (-6.6, 6.4, 21.4), 5.6), ((1.4, -2.4, 17), (-2.8, -8, 19.6), 5), ((-5.6, 1, 15.6), (-11.6, 2, 19.2), 5.6), ((-7.6, -.6, 11.6), (-13, .4, 12.6), 5.4),
         ((-7.4, -3.4, 7), (-11.6, -5, 5.4), 4.8)]
LOCKS = (31, 47), (92, 104), (143, 156), (-62, -46), (-118, -103), (-168, -154)       # where his hair falls over the circlet


def head_frame(v, pose):
    """His head's frame as this view shows it, and which eighth of a turn from us it looks: 0 at us, 1 to 3 to our right, 4 away, -1
    to -3 to our left; and how far it is bowed, in pixels."""
    f = pose.head()
    a = math.degrees(math.atan2(f.f[1], f.f[0])) - v.yaw
    k = near((a - 90) / 45)                             # (90: straight at us)
    nod = round(clamp(math.degrees(math.asin(clamp(-f.f[2], -1, 1))) / 12, -2, 2))
    turn = (4 - k) % 8 - 4
    return Frame(f.o).turned(yaw=v.yaw + 90 + 45 * k, pitch=12 * nod), turn if turn > -4 else 4, nod


def skin(s):
    return 'qrs'[step(s.light, .02, .3)]


def strand(a, t):
    """How much a strand of his hair stands out there."""
    return .16 * math.sin(math.radians(a) * 7 + .35 * t) + .1 * math.sin(math.radians(a) * 13 - .5 * t)


def hairline(a):
    """How low his hair comes, so far round from his brow."""
    jag = 1.8 * abs(((a / 21 + .36) % 1) * 2 - 1)
    a = abs(a)
    return 10.2 + jag if a < 66 else 7.2 if a < 82 else 9 if a < 108 else 2.2 + jag * .8


def head(cv, v, pose):
    f, turn, nod = head_frame(v, pose)
    p = Part(cv, 'head')
    at = spot(v, f.o)
    lay(p, look(v, f, SKULL, DEPTH, at), skin)
    if abs(turn) in (1, 2, 3):                              # an ear
        e = f.turned((-1.4, (1 if turn > 0 else -1) * 7.6, 6.2))
        lay(p, look(v, e, turned((-2.4, .6), (-1.2, 1.6), (1.2, 2), (2.4, .8)), DEPTH, at), lambda s: 'qr'[s.light > .1])
    p.tidy(gap=0, passes=1)
    face(p, v, f, at, turn, nod, pose)
    return p


# his face, pixel by pixel, a string for each row down, as seen from the front (0), and from his right quarter (1) and side (2),
# turned to our right: (the rows, the column of the first pixel from his middle, the row of the first above his chin)
BROWS = {'rest': {0: (['kk......kk', '..k....k..'], -5, 10), 1: (['k......k', '.k....k.'], -1, 10), 2: (['.k', 'k.'], 4, 10)},
         'wide': {0: (['.kk....kk.'], -5, 11), 1: (['.kk...kk'], -2, 11), 2: (['kk'], 4, 11)},
         'shut': {0: (['..k....k..', 'kk......kk'], -5, 10), 1: (['.k....k.', 'k......k'], -1, 10), 2: (['.k', 'k.'], 4, 10)}}
EYES = {'rest': {0: (['uuu....uuu', 'wvu....uvw', 'wvv....vvw'], -5, 8), 1: (['uuu...uu', 'wuv...uv', 'wvv...vv'], -2, 8), 2: (['uu', 'uv', 'vv'], 4, 8)},
        'wide': {0: (['uuu....uuu', 'wvw....wvw', 'www....www'], -5, 8), 1: (['uuu...uu', 'wvw...vw', 'www...ww'], -2, 8), 2: (['uu', 'wv', 'ww'], 4, 8)},
        'shut': {0: (['rrr....rrr', 'qqq....qqq', 'uuu....uuu'], -5, 8), 1: (['rrr...rr', 'qqq...qq', 'uuu...uu'], -2, 8), 2: (['rr', 'qq', 'uu'], 4, 8)}}
MARKS = {0: (['t.t......t.t', '.t........t.'], -6, 5), 1: (['t.t......t', '.t........'], -4, 5), 2: (['t.t', '.t.'], 1, 5)}
MOUTHS = {'smile': {0: (['......k', 'kxxxxk.', '..qq...'], -3, 3), 1: (['.....k', 'kxxxk.', '..qq..'], -1, 3), 2: (['k...', '.kxx'], 3, 3)},
          'grin': {0: (['k.....k', 'kkkkkk.', '.ffff..', '..xx...'], -3, 4), 1: (['.....k', 'kkkkk.', '.fff..', '..xx..'], -1, 4), 2: (['k...', '.kkk', '..ff', '..xx'], 3, 4)},
          'open': {0: (['.kkkk.', '.kxxk.', '..kk..'], -3, 3), 1: (['.kkk.', '.kxk.', '..k..'], -1, 3), 2: (['.kk', '.kx', '..k'], 4, 3)},
          'flat': {0: (['.xxxx.', 'k....k'], -3, 3), 1: (['.xxx.', 'k...k'], -1, 3), 2: (['.xx', 'k..'], 4, 3)}}


def face(p, v, f, at, turn, nod, pose):
    """Lio's features. The nose is a shade, and a pixel of its own from the side."""
    k = abs(turn)
    if k > 2:
        return
    x, z = v.at(*f(0, 0, 0))
    x, z = near(x + at[0]), near(z + at[1]) - {0: 2, 1: 2, 2: 0}[k] - nod

    def put(rows, left, up):
        if turn < 0:
            wide = max(map(len, rows))
            rows, left = [r.ljust(wide, '.')[::-1] for r in rows], -left - wide
        p.stamp(rows, x + left, z + up)
    for q in (BROWS[pose.eye], EYES[pose.eye], MARKS, MOUTHS[pose.mouth]):
        put(*q[k])
    put(*{0: (['r', 'q'], 0, 5), 1: (['s', 'q'], 4, 5), 2: (['s', 'q'], 7, 6)}[k])


def hair(cv, v, pose):
    f, turn, nod = head_frame(v, pose)
    p = Part(cv, 'hair')
    at = spot(v, f.o)
    for a, b, w in TUFTS:
        (x0, z0), (x1, z1) = v.at(*f(*a)), v.at(*f(*b))
        long = math.dist((x0, z0), (x1, z1))
        if long > 2:
            p.fill(lick(x0 + at[0], z0 + at[1], math.degrees(math.atan2(z1 - z0, x1 - x0)), long, w, .2), 'm')

    def paint(s):
        a, t = s.a, s.t
        if t < hairline(a):
            return None
        x = math.radians(a) * 9
        if math.hypot(x, t - 14) < 2.1:                     # the family's sun on his brow, on a circlet of gold
            return 'j' if t - x > 14.2 else 'i'
        under = any(p < a + 2 * (t - 13) < q for p, q in LOCKS)
        if 13 < t < 14.6 and not under:
            return gold(s)
        return 'klmn'[max(0, step(s.light + strand(a, t), .02, .42, .86) - (12 < t <= 13 and not under))]
    lay(p, look(v, f, HAIR, DEPTH, at), paint, crease=False)
    return p.tidy(gap=0, passes=1)


# ---- light: the streak that his lunge leaves, the flash of the struck mirror, his body as it turns to light, and the cracks in it
def streak_of(cv, v, pose):
    """One long line of light along the blade's way, from its point back past him."""
    at, way = grip(pose)
    p = Part(cv, 'smear', edge='h')
    ks = [i / 9 for i in range(10)]
    line = [v.at(*(a + (GUARD + BLADE + 3 - k * (30 + 52 * pose.thrust)) * q for a, q in zip(at, way))) for k in ks]
    p.fill(ribbon(line, [10 * k ** .6 * (1 - k) ** .5 + .2 for k in ks]), 'Y')
    p.tone(ribbon(line, [6.6 * k ** .6 * (1 - k) ** .5 + .1 for k in ks]), 'X')
    p.tone(ribbon(line, [3.4 * k ** .6 * (1 - k) ** .5 for k in ks]), 'f')
    return p.tidy()


def flash(cv, v, pose):
    """The mirror rings: a star stands on it."""
    f = shield_frame(pose)
    x, z = v.at(*f(3, 0, 0))
    p, r = Part(cv, 'flash', edge='h'), 9 + 14 * pose.flash
    p.fill([q for i in range(8) for a, k in ((45 * i, 1 if i % 2 == 0 else .55), (45 * i + 22.5, .2))
            for q in [(x + r * k * math.cos(math.radians(a)), z + r * k * math.sin(math.radians(a)))]], 'Y')
    for size, ch in ((.74, 'X'), (.46, 'f')):
        p.tone([q for i in range(8) for a, k in ((45 * i, 1 if i % 2 == 0 else .55), (45 * i + 22.5, .22))
                for q in [(x + r * size * k * math.cos(math.radians(a)), z + r * size * k * math.sin(math.radians(a)))]], ch)
    return p


LIT = dict(zip('oOab12kgpuLl' + 'c3hYmqxMt' + 'd4iXnr' + 'efj5svw', 'iiYYYYYYYiYY' + 'XXXYXXYXX' + 'XXfXff' + 'fffffff'))
TALL = 74
# (across his chest to his right, up it): where the cracks run, from the blow outwards, and how badly he has to be cracked for each
CRACKS = [(1, ((1, 10), (4, 13), (3, 16), (7, 20), (6, 24))), (1, ((1, 10), (-3, 8), (-4, 4), (-8, 1))), (1, ((1, 10), (4, 7), (3, 3), (6, -1))),
          (2, ((3, 16), (-1, 19), (-2, 24), (-5, 29))), (2, ((-4, 4), (-2, -1), (-5, -6), (-3, -12))), (2, ((4, 7), (9, 8), (11, 4), (14, 3))),
          (3, ((-2, 24), (2, 28), (1, 33), (4, 38))), (3, ((3, 3), (1, -4), (4, -9), (3, -16), (6, -22))), (3, ((-8, 1), (-12, 3), (-13, 8))), (3, ((-5, -6), (-9, -9), (-8, -16)))]
GLASS = [(1, 1), (6, 5), (5, 10)], [(1, 1), (-4, 4), (-9, 2)], [(1, 1), (-2, -5), (-1, -10)], [(1, 1), (6, -3), (10, -4)]


def _line(a, b):
    """The pixels from one to the other."""
    n = max(abs(b[0] - a[0]), abs(b[1] - a[1]), 1)
    return [(near(a[0] + (b[0] - a[0]) * i / n), near(a[1] + (b[1] - a[1]) * i / n)) for i in range(n + 1)]


def _write(res, x, y, ch, only=None):
    """Puts a pixel on whatever lies on top there."""
    if not (0 <= x < W and 0 <= y < H):
        return
    for name, ink_, mask in reversed(res):
        if mask.getpixel((x, y)):
            if only is None or name == only:
                ink_.putpixel((x, y), ord(ch))
            return


def layers(draw, pose):
    parts = [p for p in draw(pose) if p]
    res = compose(parts, DARK, least=((3, 'fedcbaghij'),))
    v = parts[0].view
    if pose.crack:
        c, away = pose.chest(), v.near(*pose.chest().f[:2]) < -.2
        for bad, line in CRACKS:
            if bad <= pose.crack:
                pts = [v.at(*c(-7 if away else 7 - .05 * r * r, r, t)) for r, t in line]
                pts = [(near(CX + x), near(GY - 1 - z)) for x, z in pts]
                for a, b in zip(pts, pts[1:]):
                    for x, y in _line(a, b):
                        _write(res, x, y, 'X' if bad == 1 else 'Y')
                for x, y in pts[:1] if bad == 1 else ():
                    for i, j in ((0, 0), (1, 0), (0, 1), (-1, 0), (0, -1)):
                        _write(res, x + i, y + j, 'f')
        f = shield_frame(pose)
        if v.near(*f.f[:2]) > .1:
            for line in GLASS:
                pts = [v.at(*f(1.5, r, t)) for r, t in line]
                pts = [(near(CX + x), near(GY - 1 - z)) for x, z in pts]
                for a, b in zip(pts, pts[1:]):
                    for x, y in _line(a, b):
                        _write(res, x, y, 'o', 'shield')
    if pose.light:
        for _, ink_, mask in res:
            for y in range(H):
                for x in range(W):
                    if mask.getpixel((x, y)) and GY - 1 - y < pose.light * TALL + 2.6 * math.sin(.8 * x) + 1.6 * math.sin(1.9 * x + 1) and (c := chr(ink_.getpixel((x, y)))) in LIT:
                        ink_.putpixel((x, y), ord(LIT[c]))
    return res


def ink(draw, pose):
    return flat(layers(draw, pose), PAL)
