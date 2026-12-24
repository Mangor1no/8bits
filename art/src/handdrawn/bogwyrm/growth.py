"""What hangs from the Bog Wyrm and what grows on it: its gills under the mud, drips, reeds, the lily on its head; its small blue hands; and the hole it stands
in. All of it follows late."""
import math

from handdrawn.sentinel.drawing import spot
from lib.pen import Part, curve, ribbon
from lib.plate import dot, unit

from .drawing import JAW, SIDE, between, dried, jaw_frame, on_head, whole
from .skeleton import DEPTH, clamp, mix, near

TAU = math.tau


def flat_of(v, pose, pts):
    dx, dz = spot(v, pose.head().o)
    return [(x + dx, z + dz) for x, z in (v.at(*q) for q in pts)]


def dragged(root, was, most, t):
    """How far what grows at `root` hangs behind it, at its tip: towards where the root was, never further than `most`."""
    d = tuple(b - a for a, b in zip(root, was))
    n = math.sqrt(sum(q * q for q in d)) or 1
    k = min(n * .55, most) / n * t ** 1.5
    return tuple(q * k for q in d)


# ---- its gills: three stalks to a side, fringed, heavy with mud. (degrees from the top of its head, how far out, back and up they set off, how long)
GILLS = [(66, .9, -.62, .46, 17), (92, 1.0, -.5, .12, 18.5), (116, .9, -.42, -.34, 14.5)]


def gill_line(pose, side, i, n=9):
    """The middle line of one of them, with the lag of what is wet and heavy."""
    a, out, back, up, long = GILLS[i]
    up += .34 * pose.flare
    out = (out + .1 * pose.flare) * (1 - .55 * pose.sweep)
    back -= .75 * pose.sweep
    up -= (.1, .22, .3)[i] * pose.sweep
    pts = []
    beat = math.sin(TAU * (pose.flow - .16 * i)) * 1.1
    for k in range(n):
        t = k / (n - 1)
        q = pose.past(pose.late * t * (1 + .15 * i))
        root, was = on_head(pose, 1.6 + 1.2 * i, side * a, -2), on_head(q, 1.6 + 1.2 * i, side * a, -2)
        w, g = unit(q.head().way(back, side * out, up)), dragged(root, was, 9, t)
        d = long * t
        sag = (1 - .5 * max(0, pose.flare)) * 6.4 * t * t
        pts.append((root[0] + w[0] * d + g[0], root[1] + w[1] * d + g[1], max(1.0, root[2] + w[2] * d + g[2] - sag + beat * t * t)))
    return pts


def gill(cv, v, pose, side, i):
    p = Part(cv, f'{SIDE[side]} gill {i}')
    if on_head(pose, 1.6 + 1.2 * i, side * GILLS[i][0], -2)[2] < 2:
        return p                                    # (still under the mud)
    pts = flat_of(v, pose, gill_line(pose, side, i))
    line = curve([(x, z, False) for x, z in pts], False, 3)
    n = len(line)
    # its fringe: it hangs from the stalk, thick with mud, and is rosy only at the tips
    for k in range(3, n - 1, 4):
        x, z = line[k]
        t = k / (n - 1)
        a = pts[min(len(pts) - 1, int(t * (len(pts) - 1)) + 1)]
        w = unit((a[0] - x, a[1] - z, 0)) if (a[0] - x, a[1] - z) != (0, 0) else (0, 0, 0)
        ln = (3.4 + 2.4 * math.sin(math.pi * min(1, t + .15))) * (1 if (k // 4) % 2 else .72)
        tip = x + .5 * w[0] * ln, z - ln + .3 * w[1]
        p.fill(ribbon([(x, z), ((x + tip[0]) / 2 + .3 * w[0], (z + tip[1]) / 2), tip], [3, 2.4, 1.2]), 'v')
        p.tone(ribbon([mix((x, z), tip, .6), tip], [1.3, 1.1]), 'x' if v.near(*pose.head().way(0, side, 0)[:2]) > -.3 else 'w')
    wide = [5.2 - 3 * (k / (n - 1)) ** 1.2 for k in range(n)]
    p.fill(ribbon(line, wide), '3')
    p.tone(ribbon([(x - .5, z + .9) for x, z in line], [w * .46 for w in wide]), '4')
    p.tone(ribbon([(x + .5, z - 1.1) for x, z in line], [w * .36 for w in wide]), '2')
    return dried(whole(p.tidy(gap=0, passes=1)), pose)


# ---- drips from its chin: (how far behind the head's joint, degrees round the jaw, how long, its beat)
DRIPS = [(-26, 158, 5, .0), (-20, 214, 7, .37), (-10, 196, 6, .7), (-15, 146, 8, .55)]


def drips(cv, v, pose):
    p = Part(cv, 'drips')
    if pose.drip <= 0 or pose.dry >= .5 or pose.jaw > 12:
        return p
    dx, dz = spot(v, pose.head().o)
    f = jaw_frame(pose)
    for t, a, ln, beat in DRIPS:
        up, down, wide = between(JAW, t)
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        q = f(-t, wide * s, (up if c >= 0 else down) * c)
        x, z = v.at(*q)
        x, z = x + dx, z + dz
        n = ln * (.55 + .45 * ((pose.flow + beat) % 1)) * pose.drip
        if n < 2 or q[2] < n + 2:
            continue
        p.fill(ribbon([(x, z + 1), (x, z - n * .6), (x, z - n)], [2.6, 1.6, 2.2]), '3')
        p.tone(ribbon([(x - .4, z - n * .5), (x - .4, z - n)], [1, 1.1]), '5')
    return p


# ---- reeds on its back: (how far along its neck, degrees round it, how long, how it leans to its right, a cattail)
REEDS = [(.44, 20, 13, .55, 0), (.44, -4, 17, .05, 1), (.46, -22, 12, -.5, 0), (.48, 8, 11, .3, 0), (.8, -18, 11, -.45, 0), (.8, 4, 15, .12, 1), (.82, 20, 12, .5, 0), (.84, -6, 9, -.2, 0)]


def reed(cv, v, pose, j):
    t, a, ln, lean, cat = REEDS[j]
    p = Part(cv, f'reed {j}')
    if pose.on(t, a, -1.5)[2] < 2:
        return p
    pts = []
    for k in range(6):
        u = k / 5
        q = pose.past(1.5 * pose.late * u)
        root, was, off = pose.on(t, a, -1.5), q.on(t, a, -1.5), q.on(t, a, 8)
        n = unit(tuple(y - x for x, y in zip(was, off)))
        g, drag = q.ground(), dragged(root, was, 7, u)
        d = ln * u
        sway = math.sin(TAU * (pose.flow - .12 * j)) * 1.2 * u * u
        w = unit(tuple(n[i] * .62 + g.r[i] * (lean + .1 * sway) + (0, 0, 1)[i] * 1.05 for i in range(3)))
        pts.append((root[0] + w[0] * d + drag[0], root[1] + w[1] * d + drag[1], root[2] + w[2] * d + drag[2] - (2.6 if not cat else .8) * u * u * (ln / 11)))
    line = curve([(x, z, False) for x, z in flat_of(v, pose, pts)], False, 3)
    m = len(line)
    p.fill(ribbon(line, [2.8 - 1.7 * k / (m - 1) for k in range(m)]) if not cat else ribbon(line, [1.8] * m), 'I')
    p.tone(ribbon(line, [1.2] * m), 'J')
    if cat:
        top = line[-max(4, m // 3):]
        p.fill(ribbon(top, [3.4] * len(top)), 'C')
        p.tone(ribbon([(x - .6, z) for x, z in top], [1.3] * len(top)), 'B')
    return dried(whole(p), pose, t)


# ---- the lily on its head, long shut: its leaf lies on the mud, the bud hangs over the side
def lily_behind(v, pose):
    """Whether the side of its head that the lily is on is turned away from us."""
    n = pose.head().way(0, .5, .87)
    return v.near(n[0], n[1]) + DEPTH * n[2] < -.1


def lily(cv, v, pose):
    p = Part(cv, 'lily')
    h = pose.head()
    root = on_head(pose, -2, 30, .6)
    if root[2] < 2:
        return p
    x, z = flat_of(v, pose, [root])[0]
    lag = v.at(*dragged(root, on_head(pose.past(pose.late), -2, 30, .6), 5, 1))
    out = v.at(*h.way(-.35, 1, .1))
    s = 1 if out[0] >= 0 else -1
    k = .45 + .55 * abs(out[0])
    leaf = curve([(x - 6, z, False), (x - 3, z + 2.6, False), (x + 3, z + 2.4, False), (x + 6, z, False), (x + 2.6, z - 2.2, False), (x - 3, z - 2.2, False)], True, 4)
    p.fill(leaf, 'I')
    p.tone(ribbon([(x - 4.4, z + .8), (x + 1, z + 1.4)], [1.6, 1.4]), 'J')
    sway = math.sin(TAU * (pose.flow + .2)) * .7 + lag[0]
    top = x + s * 4.6 * k + .3 * lag[0], z + 5.4 + .3 * lag[1]
    tip = x + s * (9.6 * k + 1) + sway, z - 1.6 + lag[1]
    p.fill(ribbon(curve([(x + s, z + 1, False), (*top, False), (x + s * 8.6 * k, z + 3.6, False)], False, 4), [1.7] * 9), 'I')
    bx, bz = x + s * 8.6 * k, z + 4
    bud = [(bx - 2.6, bz, False), (bx, bz + 1.8, False), (bx + 2.6, bz, False), (bx + 2 + sway * .5, bz - 4, False), (tip[0], tip[1] - 2.6, True), (bx - 2 + sway * .5, bz - 4, False)]
    p.fill(curve(bud, True, 4), 'Q')
    p.tone(ribbon([(bx - 1, bz), (mix(bx, tip[0], .6) - .7, tip[1] + 2)], [1.5, 1]), 'R')
    p.tone(ribbon([(bx + 1.8, bz - 1), (mix(bx, tip[0], .8) + .9, tip[1])], [1.3, 1]), 'P')
    return dried(p, pose)


# ---- its hands: they are the one thing that is not mud. Four round toes, spread over the rim. Pointing at us, half to our right, right, half away, away;
# each with the pixel its wrist is on
HANDS = {0: (['...qrrrq...', '.qrrsssrrq.', 'rrrrrrrrrrr', 'rr.rr.rr.rr', 'rs.rs.rs.rs'], (5, 0)),
         1: (['..qrrrq....', '.qrsssrrrs.', '.rrssrrr...', '.rrrrrrrrrs', 'rrrrrrr....', 'rs.rr.rrr..', 's..rs...rs.'], (3, 1)),
         2: (['..qrrrrs..', 'qrrrrr....', 'rrssrrrrrs', 'rsssrr....', 'rrssrrrrrs', 'qrrrrr....', '..qrrrrs..'], (1, 3)),
         3: (['r..rr...rs.', 'rr.rr.rrr..', 'qrrrrrr....', '.rrrrrrrrrs', '.rrssrrr...', '.qrsssrrrs.', '..qrrrq....'], (3, 5)),
         4: (['rs.rs.rs.rs', 'rr.rr.rr.rr', 'rrrrrrrrrrr', '.qrrsssrrq.', '...qrrrq...'], (5, 4))}


def hand(cv, v, pose, side):
    p = Part(cv, f'{SIDE[side]} hand')
    s, e, w = pose.hand(side)
    a, b, c = (v.at(*q) for q in (s, e, w))
    arm = curve([(*a, False), (*b, False), (*c, False)], False, 5)
    p.fill(ribbon(arm, [6 - 1.4 * k / (len(arm) - 1) for k in range(len(arm))]), 'q')
    p.tone(ribbon([(x - .7, z + .8) for x, z in arm], [2] * len(arm)), 'r')
    # its sleeve of mud
    top = arm[:max(3, len(arm) * 5 // 9)]
    p.fill(ribbon(top, [7.4 - 1.6 * k / (len(top) - 1) for k in range(len(top))]), '3')
    p.tone(ribbon([(x - .8, z + 1.2) for x, z in top], [2.2] * len(top)), '4')
    way = v.at(*pose.ground().way(1, side * .3, 0))
    turn = near((math.degrees(math.atan2(way[1] / DEPTH, way[0])) + 90) / 45) % 8         # 0 at us, 2 to our right, 4 away, 6 to our left
    rows, (wx, wy) = HANDS[turn if turn < 5 else 8 - turn]
    if turn > 4:
        rows, wx = [r.ljust(max(map(len, rows)), '.')[::-1] for r in rows], max(map(len, rows)) - 1 - wx
    p.stamp(rows, near(c[0]) - wx, near(c[1]) + wy)
    return p


# ---- mud that flies off it, and the streak its head leaves in the air
def flying(cv, v, pose):
    p = Part(cv, 'drops', edge=None, crease=False)
    g = pose.ground()
    for f, r, z, big in pose.drops:
        x, u = v.at(*g(f, r, z))
        rows = {1: ['2'], 2: ['53', '32', '.1'], 3: ['.33.', '5432', '3321', '.11.'], 4: ['.333.', '56432', '54321', '33221', '.111.']}[big]
        p.stamp(rows, near(x) - len(rows[0]) // 2, near(u) + len(rows) // 2)
    return dried(p, pose)


def streak(cv, v, pose):
    p = Part(cv, 'streak', edge=None, crease=False)
    g = pose.ground()
    for pts, wide in pose.smears:
        if abs(v.at(*g(*pts[0]))[0] - v.at(*g(*pts[-1]))[0]) < 20:
            continue                                # (seen end-on it is no streak)
        line = curve([(*v.at(*g(*q)), False) for q in pts], False, 5)
        n = len(line) - 1
        p.fill(ribbon(line, [max(.6, wide * math.sin(math.pi * (k / n) ** 1.6)) for k in range(n + 1)]), '3')
        p.tone(ribbon([(x, z + 1) for x, z in line], [max(.5, .45 * wide * math.sin(math.pi * (k / n) ** 1.6)) for k in range(n + 1)]), '5')
    return p


# ---- the hole it stands in: a pool of mud, and a lip heaped up round it. It is the same from every side
POOL = 24.0, 12.4                                   # half as wide, half as deep


HEAPS = [(0, 7.4), (22, 6), (46, 5), (76, 5.8), (108, 4.4), (138, 5.6), (162, 6.6), (184, 7.2), (212, 6.2), (240, 5.4), (264, 6.8), (290, 7.8), (314, 5.6), (338, 6.2), (360, 7.4)]


def heap(a):
    """How broad the lip is there: it is heaped up unevenly."""
    d = math.degrees(a) % 360
    for (p, x), (q, y) in zip(HEAPS, HEAPS[1:]):
        if d <= q:
            t = (d - p) / (q - p)
            return x + (y - x) * t * t * (3 - 2 * t)
    return HEAPS[0][1]


def ring_at(a, wide, k=1.0):
    """wide: 0 at the pool's edge, 1 at the outer edge of its lip."""
    w = wide * heap(a) if wide > 0 else wide * 5
    return (POOL[0] + w) * k * math.cos(a), (POOL[1] + w * .74) * k * math.sin(a)


def ring_of(wide, k=1.0, n=48, up=0.0, aside=0.0):
    return [(x + aside, z + up) for x, z in (ring_at(TAU * i / n, wide, k) for i in range(n))]


def pool(cv, k=1.0, name='pool'):
    p = Part(cv, name)
    p.fill(ring_of(1, k), '3')
    p.tone(ring_of(.8, k, up=.8, aside=-.6), '4')
    p.tone(ring_of(.55, k, up=-.3, aside=.6), '3')
    p.tone(ring_of(.22, k), '2')
    p.tone(ring_of(0, k), '1')
    p.tone([(x * .94 + .4, z * .88 - 1) for x, z in ring_of(0, k)], 'o')
    for a0, a1, r, ch in ((196, 238, .84, '3'), (304, 344, .8, '2'), (244, 262, .82, '5')):
        arc = [(POOL[0] * r * k * math.cos(math.radians(a)), POOL[1] * r * k * math.sin(math.radians(a))) for a in range(a0, a1, 6)]
        p.tone(ribbon(arc, [1.2] * len(arc)), ch)
    for a in (112, 118, 124, 148, 154, 61):
        p.dot(*ring_at(math.radians(a), .72, k), '5')
    return p


def lip(cv, k=1.0, name='lip'):
    """The near half of the lip: it lies over the neck, and at both ends it runs on into the far half without a line."""
    ends = Part(cv, 'ends')
    for s in (1, -1):
        ends.fill([(s * (POOL[0] - 6) * k, 5), (s * (POOL[0] + 14) * k, 5), (s * (POOL[0] + 14) * k, -4.4), (s * (POOL[0] - 6) * k, -4.4)], '3')
    p = Part(cv, name, soft=ends.mask)
    n = 34
    arc = [mix(math.radians(180), math.radians(360), i / n) for i in range(n + 1)]
    top = [ring_at(a, 0, k) for a in arc]
    low = [ring_at(a, 1, k) for a in arc]
    high = [2.4 * math.sin(math.pi * i / n) ** .7 * (1 + .34 * math.sin(i * .9 + .4)) for i in range(n + 1)]
    p.fill([(x, z + h) for (x, z), h in zip(top, high)] + low[::-1], '3')
    p.tone(ribbon([(x, z + h - 1.2) for (x, z), h in zip(top, high)][1:-1], [2.2] * (n - 1)), '4')
    p.tone(ribbon([(x, z + 1.2) for x, z in low][4:-3], [2.6] * (n - 6)), '2')
    for i in (5, 6, 7, 13, 14, 21, 27):
        x, z = top[i]
        p.dot(x, z + high[i] - 1, '6' if i in (6, 14) else '5')
    return p
