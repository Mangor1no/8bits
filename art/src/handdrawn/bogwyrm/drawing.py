"""How the Bog Wyrm is drawn. Its neck, its head and its jaw are solids laid out once and seen from all eight sides, so its folds of mud run round it unbroken
and the light always falls from the upper left; its gills, the drips, the reeds and the lily that grow on it are the pen's; its eyes and its small blue
hands are placed pixel by pixel. Wet, the mud is dark and shines; dry, the same drawing is pale, and cracks run over it."""
import math

from handdrawn.bramblebeast.drawing import between, lathe
from handdrawn.sentinel.drawing import spot
from lib.pen import AROUND, Canvas, Part, compose, flat, patches, ribbon
from lib.plate import Frame, dot, look, step, unit

from .palette import DARK, DRIED, PAL
from .skeleton import DEPTH, clamp, mix, near

W, H, CX, GY = 160, 160, 80, 104                    # the cell, the middle of its hole
TAU = math.tau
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


def is_dry(pose, t):
    """Whether its coat is dry so far along its neck (1: at the head). It dries from the top down."""
    return pose.dry > 0 and t > 1.02 - pose.dry * 1.1


def dried(p, pose, t=1.0):
    return p.remap(DRIED) if is_dry(pose, t) else p


GLOW = {'1': 'A', '2': 'A', '3': 'G', '4': 'G', '5': 'V', '6': 'V', 'W': 'F', 'g': 'A', 'h': 'G', 'i': 'V', 'j': 'V'}          # the lantern of whom it has swallowed


# ---- mud: it hangs on it in folds, one over the next, each with a ragged lower edge that drips; under it lies a shade, along its top a shine
FOLD = 8.4                                          # px from one to the next


def hangs(a, row):
    """How far the edge of a fold hangs down there, 0 to 1: drips, long ones and short ones."""
    x = math.radians(a)
    return .5 + .27 * math.sin(3 * x + 2.4 * row) + .23 * math.sin(7 * x - 1.7 * row + .6)


def mud(s, long, a=None, tones='123456'):
    """The tone of wet mud. long: how far along it is, in px."""
    a = s.a if a is None else a
    u = long / FOLD
    row = math.floor(u)
    edge = .1 + .62 * hangs(a, row)                 # (from here up to the next fold's edge it is this one)
    k = u - row
    if k < edge:                                    # what hangs over from the fold above
        row, k = row - 1, k + 1
        under = edge - (k - 1)
    else:
        under = 9
    tone = step(s.light, -.3, .12, .5, .8)
    since = k - (.1 + .62 * hangs(a, row))          # how far it is from this fold's own lower edge
    if since * FOLD < 1.7:
        tone += 1 if s.light > .15 else 0           # its lip catches the light
    elif under * FOLD < 1.9:
        tone -= 1                                   # and throws a shade on the one below
    return tones[clamp(tone, 0, len(tones) - 1)]


def shine(s, long, a=None):
    """Where wet mud gleams: a short streak on each fold, where the light meets it."""
    a = s.a if a is None else a
    u = long / FOLD
    return .955 < s.light and (u - math.floor(u)) > .45


# ---- the same mud when it is dry: plates, with cracks between them. Where one has broken off, her own skin is under it
PLATE = 10.0                                        # px across


def plate(u, w, seed=0):
    """Which plate of dry mud lies there (u, w: px along it and round it), and how far it is to the crack at its edge."""
    i, j = math.floor(u / PLATE), math.floor(w / PLATE)
    best = []
    for a in (i - 1, i, i + 1):
        for b in (j - 1, j, j + 1):
            h = (a * 374761393 + b * 668265263 + seed * 69069) & 0xffffffff
            h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff
            x, y = (a + .5 + ((h >> 4 & 255) / 255 - .5) * .8) * PLATE, (b + .5 + ((h >> 12 & 255) / 255 - .5) * .8) * PLATE
            best.append((math.hypot(u - x, w - y), h >> 20 & 255))
    best.sort()
    return best[0][1], best[1][0] - best[0][0]


OFF = 0, 58, 118, 190                               # of 256 plates so many are gone, by how bare it is


def crust(pose, s, u, w, seed, ch):
    """That bit of its coat, once it is dry: ch is what it is while it's wet."""
    if not pose.crack and not pose.bare:
        return ch
    who, edge = plate(u, w, seed)
    if who < OFF[pose.bare]:
        if edge < 1.5 and s.light < .5:
            return 'p'                              # (the broken edge throws a shade)
        if (who * 7 + int(u * .7) * 5 + int(w * .7) * 3) % 23 == 0:
            return 't'                              # her freckles
        return 'pqrs'[clamp(step(s.light, -.2, .22, .72), 0, 3)]
    wide = (0, .9, 1.5, 2.1)[pose.crack]
    if edge < wide:
        return 'q' if pose.crack > 2 and edge < .9 else 'O' if edge < wide * .6 or pose.crack < 2 else 'a'
    return ch


# ---- its neck
BELLY = 47                                          # degrees to either side of its throat's middle


def neck(v, pose):
    """What is seen of its neck, and what it is painted with."""
    rings, placed = pose.tube()
    pts = pose.spine()

    def paint(s):
        t, a = s.t, s.a
        i = clamp(int(t * (len(pts) - 1)), 0, len(pts) - 2)
        q = mix(pts[i], pts[i + 1], t * (len(pts) - 1) - i)
        if q[2] + _lift(pts, i) * pose.girth(t) * math.cos(math.radians(a)) < -1.2:
            return None                             # (what is under the ground isn't seen)
        if pose.hollow and s.n[2] + DEPTH * s.n[1] < 0:
            return 'O' if s.light > .1 else 'k'     # (its old skin: there is nobody in it)
        long = t * pose.long + pose.slid
        if 180 - abs(a) < BELLY + 5 * math.sin(long * .8):
            ch = 'ghij'[clamp(step(s.light, -.24, .2, .62) - ((long / 5.6) % 1 < .2), 0, 3)]
        elif shine(s, long) and not pose.dry:
            ch = 'W' if s.light > .985 else '6'
        else:
            ch = mud(s, long)
        if pose.bulge and pose.shine:               # his light shines through where he is, more where the mud is stretched thin
            d = math.hypot((t - pose.bulge[0]) / pose.bulge[2], (a if abs(a) < 180 else 0) / 400)
            if d < pose.shine * (1 + .16 * math.sin(math.radians(3 * a) + long)):
                ch = GLOW.get(ch, ch) if d < .62 * pose.shine or (int(long) + int(a / 9)) % 2 else ch
        elif is_dry(pose, t):
            ch = crust(pose, s, long, math.radians(a) * pose.girth(t), 1, ch)
        return ch
    return look(v, Frame(pts[0]), rings, DEPTH, spot(v, pts[-1]), caps=False, inside=bool(pose.hollow), placed=placed), paint


def _lift(pts, i):
    """How much of its back's way there points up."""
    a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 2)]
    w = unit(tuple(y - x for x, y in zip(a, b)))
    return math.sqrt(max(0, 1 - w[2] ** 2)) * (1 if w[0] >= 0 else -1)


# ---- its head: a salamander's, broad and flat and blunt, under a hood of mud. (how far behind the neck's joint, so in front of it below 0; up, down, half as wide)
HEAD = [(-31.6, .8, .8, 6), (-31, 3.2, 2.2, 11), (-29, 4.6, 2.8, 14.4), (-25, 6, 3.2, 17.4), (-19, 9, 3.6, 19.8), (-13, 11.4, 4, 20.8), (-7, 11.8, 5.4, 20), (-1, 11.6, 8, 16.6),
        (5, 11, 9.8, 13), (9, 9.6, 9.8, 11), (11.6, 7, 8, 8.4), (13, 2.6, 3, 3.4)]
JAW = [(-29.6, .6, .8, 5), (-29, 1, 2.2, 10), (-27, 1.4, 3.4, 13.4), (-23, 1.6, 4.4, 16.2), (-15, 1.8, 5.6, 18.6), (-8, 2, 6.8, 18.4), (-1, 2.4, 7.4, 14)]
EYE = -16.4, 45                                     # where its eyes are on it: so far behind the joint, so many degrees from its middle
HEAD_RINGS, JAW_RINGS = lathe(HEAD, 32), lathe(JAW, 32)
HINGE = (-1, 0, -5.4)


def behind(f):
    """The frame whose axis runs from the snout back: forward it is up."""
    return Frame(f.o, f.u, f.r, tuple(-q for q in f.f))


def jaw_frame(pose):
    return pose.head().turned(HINGE, pitch=pose.jaw)


def on_head(pose, t, a, lift=0.0):
    """A place on its head: so far behind the joint, so many degrees from its top as one sees it from behind, so far off it."""
    up, down, wide = between(HEAD, t)
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    r = 1 / math.hypot(c / (up if c >= 0 else down), s / wide) + lift
    return pose.head()(-t, r * s, r * c)


def low(f, s):
    """Whether this bit of a piece is under the ground. (Its rings are given in the piece's own frame.)"""
    return f(*s.p)[2] < -1.2


def skull(v, pose):
    f = behind(pose.head())

    def face(s):
        if s.cap or low(f, s):
            return None
        t, a, x = s.t, abs(s.a), math.radians(s.a) * 13
        if a > 104 and t < 2:                       # the roof of its mouth: the further in, the less light
            return 'm' if t < -25 and pose.jaw > 10 else 'k'
        u, w = (t - EYE[0]) / 5.8, (a - EYE[1] - 1.5 * (t - EYE[0])) / 17
        if pose.eye in ('shut', 'none') and not pose.hollow:
            u = 9                                   # (a lid, and a line on it: eyes)
        if w > -.62 and u * u + w * w < 1:          # its eyes lie deep under the mud, and the brow cuts straight across them
            return 'k' if pose.hollow else '1'
        if -1.15 < w <= -.62 and u * u < .95:
            return '456'[step(s.light, .4, .8)]
        if a > 92 and t < -5:                       # its lip, paler
            return 'hij'[step(s.light, -.1, .4)]
        if a > 80 and t < -4:
            return '1'                              # the line of its mouth
        if (t + 28.6) ** 2 / 3 + (a - 33) ** 2 / 60 < 1:
            return '1'                              # its nostrils
        if shine(s, -t + 2.4 * math.cos(x * .3), x * 4) and not pose.dry:
            ch = 'W' if s.light > .985 else '6'
        else:
            ch = mud(s, -t * .9, s.a * 1.1)
        return crust(pose, s, -t + 100, x * 1.2, 2, ch)
    return look(v, f, HEAD_RINGS, DEPTH, spot(v, pose.head().o)), face


def jaw(v, pose):
    f = behind(jaw_frame(pose))

    def chin(s):
        if low(f, s):
            return None
        a = abs(s.a)
        if s.p[0] > 0 and abs(s.p[1]) < between(JAW, s.t)[2] - 2.2:    # the floor of its mouth: dark, and darker to the throat, with a low tongue on it
            x, t = s.p[1], s.t
            if pose.jaw < 9 or pose.hollow:
                return 'k'
            d = math.hypot(x / 9.2, (t + 18.4) / 7.6)
            if d < 1:
                return 'n' if d < .82 and x < -1 and t < -17 else 'M'
            return 'm' if t < -15 else 'k'
        if a < 100:
            return 'hij'[step(s.light, -.1, .4)]
        ch = 'ghij'[clamp(step(s.light, -.24, .2, .62) - (((-s.t) / 5.6) % 1 < .2), 0, 3)] if a > 136 else mud(s, -s.t * .9, s.a)
        return crust(pose, s, -s.t + 60, math.radians(s.a) * 15, 3, ch)
    return look(v, f, JAW_RINGS, DEPTH, spot(v, pose.head().o)), chin


CORNER = -3.0, -15.0                                # from the hinge as far as here, skin joins the two jaws


def cheek(v, pose, side):
    """The skin between its jaws, at one corner of its mouth: it is folded away while that is shut, and stretched as it opens."""
    up, low, n = pose.head(), jaw_frame(pose), 6
    rings, placed = [], []
    for j in range(7):
        k = j / 6
        ring, at = [], []
        for i in range(2 * n + 2):
            out = i <= n
            w = (i if out else 2 * n + 1 - i) / n                      # 0 at the upper lip, 1 at the lower one
            t = CORNER[0] + (CORNER[1] - CORNER[0]) * k * (1 - .5 * math.sin(math.pi * w))
            _, down, wide = between(HEAD, t)
            hi, _, broad = between(JAW, t)
            a, b = up(-t, side * (wide - 1.4), -down * .5), low(-t, side * (broad - 1), hi * .4)
            q = mix(a, b, w)
            q = tuple(c + d * ((1.0 if out else -.6) - 2.2 * math.sin(math.pi * w)) for c, d in zip(q, up.way(0, side, 0)))
            ring.append((1 if out else -1, w, k))
            at.append(q)
        rings.append(ring if side > 0 else ring[::-1])
        placed.append(at if side > 0 else at[::-1])

    def skin(s):
        if s.p[0] < 0:
            return 'm' if s.t > .55 else 'k'
        if s.t > .84:                               # its edge, stretched thin
            return 'h'
        return 'g' if (s.p[1] * 3.2 + .4 * s.t) % 1 > .3 else '2'
    return look(v, Frame(pose.head().o), rings, DEPTH, spot(v, pose.head().o), caps=False, inside=True, placed=placed), skin


JUMP = 4.6                                          # px of depth between two bits next to each other: a line runs there


def body(cv, v, pose):
    """Neck, head and jaw in one piece: at each place what is nearest, with a line only where one stands clear of the other. Its foot is a part
    of its own, because the lip of the hole lies between the two. -> foot, body"""
    at = {}
    pieces = [('neck', neck(v, pose)), ('skull', skull(v, pose)), ('jaw', jaw(v, pose))]
    if pose.jaw > 9:
        pieces += [('cheek', cheek(v, pose, side)) for side in (1, -1)]
    for own, (seen, paint) in pieces:
        for q, s in seen.items():
            if q in at and at[q][0] >= s.near:
                continue
            ch = paint(s)
            if ch:
                at[q] = s.near, DRIED.get(ch, ch) if is_dry(pose, s.t if own == 'neck' else 1) else ch, pose.in_hole(v, s.t if own == 'neck' else 1)
    foot = Part(cv, 'foot')
    p = Part(cv, 'body', soft=foot.mask)
    for (x, y), (d, ch, low_) in at.items():
        X, Y = cv.cx + x, cv.gy - 1 - y
        if 0 <= X < cv.w and 0 <= Y < cv.h:
            if any((x + i, y + j) in at and at[x + i, y + j][0] - d > JUMP for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                ch = DARK.get(DARK.get(ch, ch), ch)
            part = foot if low_ else p
            part.ink.putpixel((X, Y), ord(ch))
            part.mask.putpixel((X, Y), 255)
    return foot, p.tidy(gap=0, passes=1)


# its eyes, nose to the right: near us, half turned away, at the edge
EYES = {'glare': (['ED..', 'EFED', '.DEE'], ['ED.', 'EFE', '.DE'], ['E.', 'FE']), 'rest': (['....', 'DEED', '.DD.'], ['...', 'DED', '.D.'], ['..', 'ED']),
        'lit': (['EE..', 'FFFE', '.EFF'], ['EE.', 'FFF', '.EF'], ['F.', 'FF']), 'shut': (['56665', '1...1', '.111.'], ['566', '1.1', '.1.'], ['55', '11']),
        'wide': (['.EE.', 'EFFE', 'EWFE', '.EE.'], ['.E.', 'EFE', 'EWE', '.E.'], ['EE', 'FE', 'EE']), 'dazed': (['F..F', '.EE.', '.EE.', 'F..F'], ['F.F', '.E.', 'F.F'], ['F.', '.F'])}


# the line of its upper lip, from the middle of its snout to the corner: (to the side, behind the joint)
LIP = [(0, -31.4), (6, -31.2), (11, -30.4), (14.4, -28.4), (17.2, -24.6), (19.4, -19), (20.2, -13), (19.4, -8)]
FANGS = [(.0, 3, .3), (.17, 6.4, .0), (.34, 4, .6), (.52, 8, .25), (.7, 4.4, .8), (.86, 6, .5)]                     # (how far along it, how long, its beat)


def lip_at(pose, u):
    """A place on its upper lip: 0 the middle of its snout, 1 and -1 the corners to its right and left."""
    w = abs(u) * (len(LIP) - 1)
    i = min(len(LIP) - 2, int(w))
    x, t = mix(LIP[i], LIP[i + 1], w - i)
    return pose.head()(-t, x if u >= 0 else -x, -between(HEAD, t)[1] * .7)


def fangs(cv, v, pose):
    """It has no teeth. What hangs from its lip as it opens its mouth is mud."""
    p = Part(cv, 'fangs')
    if pose.jaw < 12:
        return p
    h = pose.head()
    dx, dz = spot(v, h.o)
    open_ = clamp((pose.jaw - 8) / 26, .3, 1)
    for u, ln, beat in FANGS:
        for side in (1, -1) if u else (1,):
            q = lip_at(pose, side * u)
            out = v.near(*(b - a for a, b in zip(h(16, 0, 0)[:2], q[:2])))
            if out < -3 or q[2] < 4:
                continue                            # (the far side of its lip is behind the snout)
            x, z = v.at(*q)
            x, z = x + dx, z + dz
            n = ln * open_ * (.8 + .3 * math.sin(TAU * (pose.flow + beat))) * (.6 if pose.dry else 1)
            p.fill(ribbon([(x, z + 1.4), (x, z - n * .45), (x + .2, z - n)], [3.4, 2.4, 1]), '3')
            p.tone(ribbon([(x - .7, z + .6), (x - .4, z - n * .6)], [1.1, .9]), '5')
    return dried(p, pose)


def eyes(cv, v, pose):
    p = Part(cv, 'eyes', edge=None, crease=False)
    dx, dz = spot(v, pose.head().o)
    if pose.hollow or pose.eye == 'none':
        return p
    h = pose.head()
    nose = v.at(*h.way(1, 0, 0))[0]
    for side in (1, -1):
        q, out = on_head(pose, EYE[0] - .8, side * (EYE[1] + 3)), on_head(pose, EYE[0] - .8, side * (EYE[1] + 3), 1)
        facing = dot(unit(tuple(b - a for a, b in zip(q, out))), unit((-v.s, v.c, DEPTH)))
        if q[2] < 0 or facing < .16:
            continue
        rows = EYES[pose.eye][0 if facing > .7 else 1 if facing > .4 else 2]
        x, z = v.at(*q)
        # (towards its nose: to our right, to our left; from straight ahead, towards the middle)
        way = nose if abs(nose) > .3 else -v.at(*h.way(0, side, 0))[0]
        if way < 0:
            rows = [r[::-1] for r in rows]
        p.stamp(rows, near(x + dx) - len(rows[0]) // 2, near(z + dz) + len(rows) // 2)
    return dried(p, pose) if pose.eye == 'shut' else p


def layers(draw, pose):
    return compose([p for p in draw(pose) if p], DARK, least=((4, '654321'), (4, 'jihg'), (4, 'fedcba')))


def ink(draw, pose):
    return flat(layers(draw, pose), PAL)
