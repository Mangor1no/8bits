"""How the Shade Sentinel is drawn: each plate of his armour laid out once (lib/plate.py) and seen from all eight sides, the shadow
that leaks out of him by the pen (lib/pen.py). Two materials on every plate: iron, and a bronze trim gone green."""
import math

from lib.pen import Canvas, Part, compose, curve, flat, grow, ribbon
from lib.plate import Frame, along, look, step, turned, unit

from .palette import DARK, PAL
from .skeleton import DEPTH, SHOULDER, clamp, heading, joint, mix, near

W, H, CX, GY = 144, 144, 72, 112                    # the cell, his middle and the ground row under him
TAU = 2 * math.pi


def canvas():
    return Canvas(W, H, CX, GY)


# ---- laying plates
def spot(v, q):
    """How far to push a plate so that it stands on whole pixels."""
    x, u = v.at(*q)
    return near(x) - x, near(u) - u


def lay(p, seen, paint, crease=True):
    """Puts a plate on a part, in the tones that `paint` gives each bit it sees (None: there is a hole); where it lies on what the
    part has already, a line runs round it."""
    cv, px = p.cv, {}
    for (x, y), s in seen.items():
        q = cv.cx + x, cv.gy - 1 - y
        if 0 <= q[0] < cv.w and 0 <= q[1] < cv.h:
            ch = paint(s)
            if ch:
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


def iron(s, dim=0):
    """How the light falls on iron: hard steps, a bright streak, and a little of it back from the far edge."""
    k = step(s.light, -.12, .3, .66, .86, .965)
    if k == 0 and s.n[0] > .86:
        k = 1
    return 'abcdef'[max(0, k - dim)]


def green(s, dim=0):
    return 'ghhij'[max(0, step(s.light, .08, .4, .8, .955) - dim)]


def rusty(x, t, *spots):
    """Whether a patch of rust sits there: (x, t, half its width, half its height)."""
    return any(((x - a) / w) ** 2 + ((t - b) / h) ** 2 < 1 + .3 * math.sin(3.1 * x + 1.7 * t) for a, b, w, h in spots)


def tones(ramp):
    return lambda s: ramp[min(len(ramp) - 1, step(s.light, *(-.25 + .3 * i for i in range(len(ramp) - 1))))]


# ---- the helm: a bucket with a flat lid, a cross of bronze, and a slit in it like a T
HELM = turned((-2.4, 6.4, 5.8, 6), (-1, 7.8, 6.8, 7.2), (4, 8.8, 7.8, 8.2), (12, 9, 8.2, 8.7), (15.6, 8.6, 8, 8.4))


def helm(cv, v, pose):
    f = pose.helm()
    p = Part(cv, 'helm')
    wide = 8.3

    def paint(s):
        x, t = math.radians(s.a) * wide, s.t                # px round it from its front, and up it from its chin
        if s.cap:                                           # its flat lid, sunk in a rim
            far = math.hypot(s.p[0], s.p[1])
            across = s.p[0] * v.c + s.p[1] * v.s
            return 'iih'[step(across, -3, 4)] if far > 6.9 else 'dcb'[step(across, -3.4, 2.6)]
        if t > 13.8:
            return green(s)
        slant = .15 * abs(x)                                # the slit rises to both sides: he glares
        if abs(x) < 10 and 6.8 + slant < t < 9.5 + slant:
            return '1'
        if abs(x) < 1.6 and 0 < t < 7.4:
            return '1'
        if abs(x) < 11 and 9.5 + slant <= t < 10.5 + slant or abs(x) < 2.7 and -.4 < t < 6.8:
            return green(s)
        if t < 0:
            return 'a' if t < -1.2 else iron(s, 1)
        if 5.4 < x < 6.4 and 1.6 < t < 6.8 + slant or -7.4 < x < -6.4 and 3.6 < t < 6.8 + slant:     # it weeps rust
            return 'p'
        return iron(s)
    lay(p, look(v, f, HELM, DEPTH, spot(v, f.o)), paint)
    return p.tidy(gap=0, passes=1)


EYES = {'rest': (['EF', 'DE'], ['F', 'E']), 'lit': (['FW', 'EF'], ['W', 'F']), 'out': ((), ())}


def eyes(cv, v, pose):
    """The embers in it."""
    p = Part(cv, 'eyes', edge=None, crease=False)
    f = pose.helm()
    dx, dz = spot(v, f.o)
    for a in (-29, 29):
        r = math.radians(a)
        q = f(8.6 * math.cos(r), 8.6 * math.sin(r), 8.7)
        n = f.way(math.cos(r), math.sin(r), 0)
        facing = v.near(*n[:2])
        if facing < .22 or pose.eye == 'out':
            continue
        rows = EYES[pose.eye][facing < .6]
        x, u = v.at(*q)
        p.stamp(rows, near(x + dx) - (1 if facing >= .6 else 0), near(u + dz))
    return p


# ---- the chest: a barrel of plate, a green rim at its neck and waist, and a crack down its front with Aldric's journal inside
CHEST = turned((-1, 7.6, 6.4, 9), (1, 8.6, 6.8, 9.8), (6, 11, 7.8, 11.6), (11, 12, 8.6, 12.8), (15.5, 10.6, 8.6, 12.6), (18.5, 8, 7.4, 9.6), (20.4, 6.4, 6.2, 7.2), n=28)
# the crack: at each height, how far round it (px from its middle, + his right) it lies, and half as wide as it is
CRACK = [(20.4, 5.4, 1.3), (17.4, 2.6, 1.7), (15.4, 4.4, 2.6), (13.8, 1.4, 5), (6.6, 1.4, 5.2), (5.2, -2.4, 2.4), (3.4, .8, 1.5), (.4, -2.6, .9)]


def crack_at(t):
    for (t1, x1, w1), (t0, x0, w0) in zip(CRACK, CRACK[1:]):
        if t0 <= t <= t1:
            k = (t - t0) / (t1 - t0)
            return x0 + (x1 - x0) * k, w0 + (w1 - w0) * k
    return 0, -9


def chest(cv, v, pose):
    f = pose.chest()
    p = Part(cv, 'chest')

    def paint(s):
        a, t = s.a, s.t
        if s.cap:
            return '1'                                      # he is hollow
        x = math.radians(a) * 11.4
        if abs(a) < 80:
            mid, half = crack_at(t)
            off = x - mid
            if abs(off) < half:
                if 6.4 <= t <= 13.6 and -3.1 < x - 1.4 < 3.4:           # the journal, its strap, the edge of its pages
                    b = x - 1.4
                    return 'P' if t < 7.4 or b < -2.1 else 'J' if b > 2.3 or t > 12.6 else 'y' if 9.2 < t < 10.3 else 'K' if b > 0 else 'L'
                return '1' if abs(off) < half - .8 else '2'
            if abs(off) < half + 1 and t < 19:
                return 'e' if off > 0 else 'b'                  # its bent lips
        if t < 1.4 or t > 18.6:
            return green(s)
        if rusty(x, t, (9, 3, 4, 2.4), (-15, 5, 5, 3), (24, 4, 6, 2.6), (-30, 3.4, 5, 2.4)):
            return 'pqr'[step(s.light, .3, .8)]
        return iron(s)
    lay(p, look(v, f, CHEST, DEPTH, spot(v, f.o)), paint)
    return p.tidy(gap=0, passes=1)


# ---- the skirt of plates below it, and the two that hang before his thighs
FAULDS = turned((3, 7.8, 6.8, 9.4), (0, 9, 7.8, 10.6), (-3, 10.2, 9, 12), (-6.6, 11.4, 10.2, 13.4), n=28)


def faulds(cv, v, pose):
    f = pose.hips()
    p = Part(cv, 'faulds')

    def paint(s):
        if s.cap:
            return '1'
        t = s.t
        if t < -4.9:
            return green(s)
        if 1.1 > t > .1 or -1.9 > t > -2.9:
            return 'a'
        return iron(s, 1 if t < -2.9 else 0)
    lay(p, look(v, f, FAULDS[::-1], DEPTH, spot(v, f.o)), paint)
    return p.tidy(gap=0, passes=1)


TASSET = [[(c * 1.3 + b, r * w, t) for c, r, b in ((1, -1, 0), (1, -.5, .5), (1, 0, .7), (1, .5, .5), (1, 1, 0), (-1, 1, 0), (-1, 0, .4), (-1, -1, 0))]
          for t, w in ((-11, .4), (-9.4, 2.6), (-7, 4), (-1, 4.4), (0, 4.2))]


def tasset(cv, v, pose, side):
    """It hangs from the skirt and swings with his thigh."""
    hip, knee, _, _ = pose.leg(side)
    swing = math.degrees(math.atan2(knee[0] - hip[0], hip[2] - knee[2]))
    f = pose.hips().turned((8.6, side * 6.4, -4), yaw=side * 16, pitch=-clamp(swing * .5, 4, 40))
    p = Part(cv, f'{"right" if side > 0 else "left"} tasset')

    def paint(s):
        if s.t < -8.4 or abs(s.p[1]) > (4.4 if s.t > -7 else 4) - 1.2:
            return green(s)
        return iron(s)
    lay(p, look(v, f, TASSET, DEPTH, spot(v, f.o)), paint)
    return p.tidy(gap=0, passes=1)


# ---- his legs: an iron tube for the thigh, a cap on the knee, a greave, a shoe of plates
THIGH = turned((0, 5.2), (8, 4.6), (11, 4))
SHIN = turned((0, 3.6), (1.6, 4), (6, 4.7), (9, 4.4), (10.4, 3.4))
KNEE = turned((-4.2, 1.4), (-3, 3.6), (0, 4.5), (3, 3.4), (4.2, .4))
SHOE = [[(f, r * w, u * h) for r, u in ((0, 0), (1, 0), (1, .5), (.6, 1), (0, 1.1), (-.6, 1), (-1, .5), (-1, 0))]
        for f, w, h in ((-5, 2.6, 3.8), (-4, 3.8, 5), (1, 4.2, 5.4), (5, 4.4, 4.2), (8.4, 3.6, 3.2), (10.4, 1.8, 2))]


def leg(cv, v, pose, side, dim=0):
    hip, knee, ankle, foot = pose.leg(side)
    p = Part(cv, f'{"right" if side > 0 else "left"} leg')
    out = Frame().turned(yaw=foot[4]).f
    shank = along(ankle, knee, out)
    parts = []
    sole = Frame((foot[0], foot[1], foot[2])).turned(yaw=foot[4], pitch=-foot[3])
    # the shoe's rings run along the foot: its own frame is laid on its side
    shoe = Frame(sole.o, sole.u, tuple(-q for q in sole.r), sole.f)
    parts.append((v.near(*foot[:2]) - .4, shoe, [[(u, -r, f) for f, r, u in q] for q in SHOE],
                  lambda s: 'a' if s.n[1] < -.5 else ('a' if s.t % 3.6 < 1 and s.t > .5 else green(s, 1) if s.t > 7.4 else iron(s, dim + 1))))
    parts.append((v.near(*mix(ankle, knee, .5)[:2]), shank, SHIN, lambda s: green(s, 1) if 7.6 < s.t < 9.4 else iron(s, dim)))
    parts.append((v.near(*mix(hip, knee, .5)[:2]) - 3, along(knee, hip, out), THIGH, lambda s: 'aab'[step(s.light, .1, .66)]))
    parts.append((v.near(*knee[:2]) + 3, Frame(knee, *(lambda q: (q.f, q.r, q.u))(shank)), KNEE,
                  lambda s: green(s) if s.t < -1.4 else iron(s, dim)))
    for _, f, rings, paint in sorted(parts, key=lambda q: q[0]):
        lay(p, look(v, f, rings, DEPTH, spot(v, f.o)), paint)
    return p.tidy(gap=6, passes=1)


# ---- his arms: shadow from the shoulder down to a cap on the elbow, a vambrace, a fist of iron
ELBOW = turned((-3.8, 1), (-2.6, 3.2), (0, 4), (2.6, 3.2), (3.8, .4))
VAMBRACE = turned((0, 3.8), (2, 4.2), (8, 3.3), (9.6, 3.1))
FIST = turned((-3.6, 2.4, 2.2, 2.6), (-2.6, 3.4, 3, 3.6), (1.4, 3.7, 3.2, 3.8), (3.2, 2.8, 2.6, 3), square=.5)


def sleeve(cv, v, pose, side):
    """The shadow that carries his arm: it comes out from under the plate on his shoulder, and is all there is down to the elbow."""
    a, e, _ = pose.arm(side)
    p = Part(cv, f'{"right" if side > 0 else "left"} sleeve')
    pts = [v.at(*q) for q in (a, mix(a, e, .5), e)]
    if pose.smoke <= .15:
        return p
    p.fill(ribbon(pts, [6.4, 5.6, 5]), '1')
    p.tone(ribbon([(x - 1, z + .6) for x, z in pts], [2.6, 2.2, 2]), '2')
    return p.tidy()


def arm(cv, v, pose, side, dim=0):
    a, e, w = pose.arm(side)
    p = Part(cv, f'{"right" if side > 0 else "left"} arm')
    fore = along(e, w, (1, 0, .2))
    parts = [(v.near(*mix(e, w, .4)[:2]), fore, VAMBRACE, lambda s: green(s) if s.t < 1.8 else iron(s, dim)),
             (v.near(*e[:2]) + 1.5, Frame(e, fore.f, fore.r, fore.u), ELBOW, lambda s: iron(s, dim)),
             (v.near(*w[:2]) + 2, Frame(mix(e, w, 1.1), fore.f, fore.r, fore.u), FIST, lambda s: 'a' if s.t < -2.8 else iron(s, dim))]
    for _, f, rings, paint in sorted(parts, key=lambda q: q[0]):
        lay(p, look(v, f, rings, DEPTH, spot(v, f.o)), paint)
    return p.tidy(gap=6, passes=1)


# ---- the plates on his shoulders: a dome over two lames
PAULDRON = turned((-6, 7.2), (-3.2, 7), (-3.1, 8.2), (-.2, 8), (-.1, 8.8), (2.4, 8.2), (4.8, 6.4), (6.4, 3.8), (7, .3), n=26)


def shoulder(cv, v, pose, side):
    a, e, _ = pose.arm(side)
    out = clamp(math.degrees(math.atan2((e[1] - a[1]) * side, max(1, a[2] - e[2]))), 0, 80)
    f = pose.chest().turned((SHOULDER[0], side * (SHOULDER[1] + 1), SHOULDER[2] + .6 + pose.shrug), roll=side * (12 + .3 * out))
    name = f'{"right" if side > 0 else "left"} shoulder'
    f, p = pose.off(name) or f, Part(cv, name)

    def paint(s):
        t = s.t
        if s.cap < 0:
            return None                                     # its open end: the arm comes out of it
        if -3.1 > t > -4 or -.1 > t > -1:
            return 'a'
        if t < -4.8 or -.1 <= t < 1.3:
            return green(s)
        return 'abcef'[step(s.light, -.05, .42, .8, .965)] if t > 1.3 else iron(s, 1)
    lay(p, look(v, f, PAULDRON, DEPTH, spot(v, f.o)), paint)
    return p.tidy(gap=0, passes=1)


# ---- the shield: a tall curved board of the Keepers, a sun on it that the years have worn
SW, SH = 10.6, 18.0                                 # half as wide and as high as it is


def shield_frame(pose):
    if 'shield' in pose.apart:
        return pose.off('shield')
    e, w = pose.arm(-1)[1:]
    az, back, spin = pose.shield
    n = heading(az, back)
    flat_ = Frame(mix(e, w, .62)).turned(yaw=az, pitch=-back)
    f = Frame(tuple(o + 3.4 * q for o, q in zip(flat_.o, n)), flat_.f, flat_.r, flat_.u)
    return f.turned(roll=spin)


def bowed(r):
    return -3.6 * (r / SW) ** 2


def board():
    """Rings from its lower edge to its upper one: its front, then its back."""
    rows = []
    for t, w in ((-SH, .2), (-SH + 1.6, .46), (-SH + 4, .8), (-SH + 7, .96), (0, 1), (SH - 5, 1), (SH - 1.6, .97), (SH, .9)):
        rs = [SW * w * (2 * i / 8 - 1) for i in range(9)]
        rows.append([(bowed(r) + 1, r, t + (1.4 * (1 - (r / SW) ** 2) if t == SH else 0)) for r in rs] + [(bowed(r) - 1, r, t) for r in rs[::-1]])
    return rows


BOARD = board()


def sun(r, t):
    """The Keepers' sun, r to the side and t up from its middle, worn away on one side."""
    d, a = math.hypot(r, t), math.degrees(math.atan2(t, r)) % 360
    if d < 3.7:
        return 'z' if r + t * -.8 > 1.4 else 'y'
    if 4.5 < d < (8.6 if a % 90 < 12 or a % 90 > 78 else 7) and min(a % 45, 45 - a % 45) < 13 - 1.3 * (d - 4.5):
        return 'x' if a < 60 or a > 330 else 'y'
    return None


def shield(cv, v, pose):
    f = shield_frame(pose)
    p = Part(cv, 'shield')

    def paint(s):
        r, t = s.p[1], s.p[2]
        front = s.p[0] > bowed(r)
        wide = SW * (1 if t > -SH + 6 else clamp((t + SH) / 6, .1, 1) ** .6)
        if front:
            if abs(r) > wide - 1.7 or t > SH - 1.6 or t < -SH + 2:
                return green(s)
            if abs(r) > wide - 2.7 or t > SH - 2.6:
                return 'k'
            return sun(r, t - 2) or 'klm'[step(s.light, .2, .72)]
        if abs(r) > wide - 1.4 or t > SH - 1.4 or t < -SH + 2:
            return 'b'
        if abs(t - 6) < 1.4 or abs(t + 6) < 1.4:
            return 'bc'[s.light > .4]
        return 'J' if (r + 20) % 5 < 1 else 'pK'[s.light > .3]
    lay(p, look(v, f, BOARD, DEPTH, spot(v, f.o)), paint)
    return p.tidy(gap=0, passes=1)


# ---- his sword: as long as he can hold, and notched. His fist closes round the grip a little below the cross guard: leather shows
# on both sides of it, the guard is clear of his fingers, and a round pommel ends it. (From the middle of his fist, along the sword:)
POMMEL, GUARD, BLADE = 11.5, 8.5, 38.5
CLEAR = 8.5, 9.5                                    # so many pixels off they are drawn at the least, the guard and the pommel
NOTCH = (12, -1), (21, 1), (30, -1)                 # bitten out of the blade: how far along, on which side


def grip(pose):
    """Where his sword is held, and the way it points."""
    if 'sword' in pose.apart:
        at, way = pose.apart['sword']
        return at, heading(*way)
    return mix(*pose.arm(1)[1:], 1.1), heading(*pose.blade)


def swoosh(cv, v, pose):
    """The blade's way through the air, one clean crescent: its outer edge is where the tip went, and it thins out to nothing
    where it came from."""
    keys = [(at, heading(*way)) for at, way in pose.sweep] + [grip(pose)]
    n, tips, inner = 10, [], []
    steps = [(i, j / n) for i in range(len(keys) - 1) for j in range(n)] + [(len(keys) - 2, 1.0)]
    for m, (i, k) in enumerate(steps):
        u = m / (len(steps) - 1)
        at, way = mix(keys[i][0], keys[i + 1][0], k), unit(mix(keys[i][1], keys[i + 1][1], k))
        far, close = GUARD + BLADE, GUARD + BLADE * (1 - .94 * u ** 2.4)
        tips.append(v.at(*(p + far * q for p, q in zip(at, way))))
        inner.append(v.at(*(p + close * q for p, q in zip(at, way))))
    p = Part(cv, 'smear', edge='s')
    p.fill(tips + inner[::-1], 't')
    m = len(tips) // 4
    p.tone(tips[m:] + [mix(a, b, .62) for a, b in zip(tips, inner)][:m - 1:-1], 'u')
    p.tone(tips[2 * m:] + [mix(a, b, .28) for a, b in zip(tips, inner)][:2 * m - 1:-1], 'v')
    p.tone(tips[:m + 1] + inner[m::-1], '5')                # (where it thins out, it is his shadow)
    return p.tidy()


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
    blade = Part(cv, 'blade', edge='s' if pose.sweep else 'o')
    line = [q(0, 3.4), q(BLADE - 8, 2.9), q(BLADE, 0), q(BLADE - 8, -2.9), q(0, -3.4)]
    blade.fill(line, 't')
    blade.tone([q(0, 3.6), q(BLADE - 8, 3.2), q(BLADE, .4), q(BLADE - 6, .8), q(0, .9)], 'u')
    blade.tone([q(3, 3.6), q(BLADE - 12, 3.4), q(BLADE - 12, 2.2), q(3, 2.2)], 'v')
    blade.tone([q(0, .6), q(BLADE * .62, .4), q(BLADE * .62, -.6), q(0, -.9)], 's')
    for t, s in NOTCH:
        m = Part(cv, '').fill([q(t - 1.6, s * 4), q(t, s * 1.4), q(t + 1.6, s * 4)], 't').mask
        blade.mask.paste(0, (0, 0), m)
    hilt = Part(cv, 'hilt')
    hilt.fill(ribbon([on(-pommel), on(guard)], [2.4, 2.4]), 'q')
    for at, t, side in each(hilt):                          # leather, wound round it
        hilt.ink.putpixel(at, ord('p' if math.floor(t) % 3 == 0 else 'r' if side > .4 else 'q'))
        hilt.kept.putpixel(at, 255)
    hilt.stamp(['.ih.', 'ijhg', 'hhhg', '.gg.'], near(on(-pommel)[0]) - 2, near(on(-pommel)[1]) + 2)
    cross = Part(cv, 'guard')
    cross.fill(ribbon([on(guard, w) for w in (7.4, 5.4, 0, -5.4, -7.4)], [3.4, 2.6, 2.8, 2.6, 3.4]), 'h')
    ahead = x * -.56 + z * .62 > 0                          # (the light falls on the edge that looks up)
    for at, t, side in each(cross):
        up = (t - guard) * (1 if ahead else -1)
        cross.ink.putpixel(at, ord('j' if up > .6 and side > 2 else 'i' if up > .6 or side > 6 else 'g' if up < -.7 else 'h'))
        cross.kept.putpixel(at, 255)
    return [blade, hilt, cross]                             # (his fingers close over the grip: views.draw)


# ---- the shadow in him: it stands in the gap at his neck and leaks out of his joints, slow as smoke in a cold room: a wave runs
# up each trail, and a puff comes loose from the end of it. Each: where it comes out (in his chest's frame), its way (so much
# forward and to his right for one up), how long, how wide, how far it swings, its place in the sway
LEAKS = [((-6, 0, 19), (-.18, .05), 28, 11, .8, 0.0), ((-5, 7, 18), (-.3, .36), 18, 8, .6, 2.3), ((-5, -7, 18), (-.22, -.6), 24, 8.6, .7, 4.4),
         ((-7, 13, 10), (-.4, .3), 12, 7, .4, 1.2), ((-7, -13, 10), (-.4, -.3), 13, 7, .4, 3.4)]


def lit(pts, by):
    """A line pushed to its side towards the light."""
    out = []
    for i, (x, z) in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
        d = math.dist(a, b) or 1
        nx, nz = (a[1] - b[1]) / d, (b[0] - a[0]) / d
        far = by * clamp(1.5 * (nx * -.8 + nz * .6), -1, 1)
        out.append((x + nx * far, z + nz * far))
    return out


def trail(v, pose, leak):
    """A trail of smoke: a function from how far along it (0 to 1, and on) to where that is and how wide."""
    at, way, long, wide, swing, beat = leak
    x, z = v.at(*pose.chest()(*at))
    now = pose.chest()(1.6, 0, 21)
    dx, dz = v.at(*way, 1)
    a = math.atan2(dz, dx)
    long, wide = long * (1 + .4 * pose.burst) * pose.smoke ** .5, wide * (1 + .35 * pose.burst)

    def go(t):
        gone = v.at(*(p - q for p, q in zip(pose.past(pose.late * min(1.3, t)), now)))
        wave = swing * (.6 + 4.2 * t) * math.sin(TAU * (1.05 * t - pose.flow) + beat)
        k = max(0, 1 - t) ** .5 * (1 + .2 * math.sin(TAU * (1.6 * t - pose.flow) + beat + 1.3))
        return (x + math.cos(a) * long * t - math.sin(a) * wave + gone[0], z + math.sin(a) * long * t + math.cos(a) * wave + gone[1]), max(.4, wide * k)
    return go


def disc(x, z, r):
    return [(x + r * math.cos(TAU * i / 14), z + r * math.sin(TAU * i / 14)) for i in range(14)]


def wisp(cv, name, v, pose, leak):
    """One trail, all in one piece: it swells as it leaves him, billows run up its two sides by turns, two places in a sway, and
    it thins out to a tongue; a puff comes loose from the end of it. One soft light lies along its lit side."""
    p = Part(cv, name, edge='O')
    wide, beat, n = leak[3] * (1 + .35 * pose.burst) * pose.smoke, leak[5], 16
    if wide < 2.4:
        return p
    go = trail(v, pose, leak)
    pts = [go(i / n)[0] for i in range(n + 1)]
    w = [wide * (1 + .2 * math.sin(TAU * (2.2 * i / n - 2 * pose.flow) + beat)) * min(1, .55 + 3 * i / n) * (1 - i / n) ** .7 for i in range(n + 1)]
    p.fill(ribbon(pts, w), '2')
    for k in range(6):
        u = ((k + 2 * pose.flow) % 6) / 6
        (x, z), i = go(u)[0], min(n - 1, int(u * n))
        long = math.dist(pts[i], pts[i + 1]) or 1
        side = (.36 if k % 2 else -.36) * w[i]
        x, z = x + (pts[i][1] - pts[i + 1][1]) / long * side, z + (pts[i + 1][0] - pts[i][0]) / long * side
        r = wide * .34 * min(1, .5 + 3 * u) * (1 - u) ** .6
        if r > 1.2:
            p.fill(disc(x, z, r), '2')
    p.tone(ribbon(lit(pts, .17 * wide), [q * .5 for q in w]), '3')
    p.tone(ribbon(lit(pts[1:9], .26 * wide), [q * .22 for q in w[1:9]]), '4')
    u = (2 * pose.flow + beat / TAU) % 1
    r = wide * .18 * (1 - u) ** .4
    if u > .12 and r > 1.9:
        p.fill(disc(*go(1.14 + .22 * u)[0], r), '3')
    return p.tidy()


def neck(cv, v, pose):
    """The dark in his collar, under the helm that nothing carries."""
    p = Part(cv, 'neck', edge='O')
    f = pose.chest()
    if 'helm' not in pose.apart and pose.smoke > .1:
        lay(p, look(v, f, turned((18, 6.4), (24 + pose.rise, 6)), DEPTH, spot(v, f.o)), lambda s: '12'[s.light > .45])
    return p


def layers(draw, pose):
    return compose([p for p in draw(pose) if p], DARK, least=((4, 'fedcbajihg'),))


def ink(draw, pose):
    return flat(layers(draw, pose), PAL)
