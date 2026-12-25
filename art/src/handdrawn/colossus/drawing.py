"""How the Gloom Colossus is drawn: a dark core of solids, and on it the small ones (small.py), standing on one another's shoulders round every limb, level over level, as the towers of Catalonia are built. Each has its own
place on the body and turns with it. Most have their backs to us and hold on; here and there one looks out."""
import math

from handdrawn.scorpion import drawing as glass
from handdrawn.sentinel.drawing import spot
from lib.pen import Canvas, compose, flat
from lib.plate import Frame, LIGHT, along, dot, look, step, turned, unit

from .palette import HOODS, PAL
from .skeleton import DEPTH, SUN, clamp, mix, near
from .small import HEADS, TRUNKS, WAYS

W, H, CX, GY = 192, 192, 96, 176                    # the cell, its middle and the ground row under it
TAU = math.tau
LEVEL = 8.0                                         # how high one stands over the other
DARK = {}
for hood in HOODS:
    DARK.update(zip(hood[1:], hood[:-1]))
    DARK[hood[0]] = 'o'
DARK.update({'v': 'u', 'u': 'a', 'x': 'w', 'w': 'c', 't': 'o', 'A': 'A', 'B': 'A', 'C': 'a', 'D': 'C', 'E': 'D', 'F': 'E', 'G': 'E', 'H': 'G', 'I': 'D'})


def canvas():
    return Canvas(W, H, CX, GY)


def mess(*n):
    """A number from 0 to 1 that belongs to these."""
    q = 0
    for v in n:
        q = (q * 73 + int(v) * 179 + 41) % 10007
    return (q * q % 9973) / 9973


class Eye(glass.Eye):
    dark = DARK
    deep = {}

    def __init__(self, cv, v, pose):
        super().__init__(cv, v)
        self.crowd, self.pose = [], pose

    def small(self, part, q, n, seed, out=False, trunk='stand', lit=0.0, both=False):
        """One of the thousand at q, its back to the outside (n: which way that is), or looking out. both: one sees it from either side (a finger)."""
        v, pose = self.v, self.pose
        a, u = n[0] * v.c + n[1] * v.s, -n[0] * v.s + n[1] * v.c                               # across, to us
        if u < 0 and both:
            a, u = -a, -u
        if u < -.45 or q[2] < (0 if pose.sunk else -1):
            return
        if pose.loose:                              # it has lost hold, and slips outwards and down
            k = pose.loose * (.35 + mess(seed, 11)) * (mess(seed, 12) < .3 + pose.loose / 14)
            q = q[0] + k * n[0], q[1] + k * n[1], max(0, q[2] - .7 * k)
        light = dot((a, n[2], u), LIGHT) + lit
        fa, fu = (a, u) if out else (-a, -u)
        way = WAYS[round(math.degrees(math.atan2(fu, fa)) / 45) % 8]
        x, z = v.at(*q)
        self.crowd.append((self.depth(q), near(x), near(z), part, way, trunk, seed, light, q[2] + 12 * (mess(seed, 13) - .5)))

    def close_up(self):
        """Lays them down, the farthest first. A line of theirs is only drawn over what is there already: the outer line is the whole giant's."""
        at, pose = self.at, self.pose
        for d, x, z, part, way, trunk, seed, light, high in sorted(self.crowd):
            if 0 <= pose.ash < high:                # it has gone up
                continue
            hood = HOODS[(0, 0, 1, 2)[int(mess(seed, 7) * 4)]]
            level = step(light, -.12, .22, .52)
            bright = 0 <= pose.light < high
            wide = mess(seed, 3) < pose.awake
            for j, row in enumerate(HEADS[way] + TRUNKS[trunk]):
                for i, ch in enumerate(row):
                    if ch == '.':
                        continue
                    q = x - 4 + i, z + 9 - j
                    old = at.get(q)
                    if old and old[0] > d + 3:
                        continue
                    if ch == '#':
                        if old:
                            at[q] = d, 'K' if bright else 'o' if level < 1 else hood[0], part, False
                        continue
                    if bright:                      # it has turned to light, hood and all
                        ch = 'LMNO'[clamp(int(ch) - 1, 0, 3)] if ch in '1234' else 'O' if ch in 'tx' else 'K'
                    elif ch in '1234':
                        ch = hood[clamp(int(ch) - 2 + level, 0, 5)]
                    elif ch == 'v':
                        ch = 'v' if wide else 'u'
                    elif ch == 'x':
                        ch = 'x' if level > 1 else 'w'
                    at[q] = d, ch, part, False


def loft(e, f, rings, snap=None, caps=True, hard=False, placed=None):
    return look(e.v, f, rings, DEPTH, spot(e.v, f.o) if snap is None else snap, hard=hard, caps=caps, placed=placed)


def core(e, part, pts, radii):
    """What is dark between them."""
    if e.pose.ash >= 0 or e.pose.loose > 4:
        return
    for (a, ra), (b, rb) in zip(zip(pts, radii), zip(pts[1:], radii[1:])):
        d = math.dist(a, b)
        e.lay(part, loft(e, along(a, b), turned((-ra * .5, ra * .8), (0, ra), (d, rb), (d + rb * .5, rb * .8), n=12), (0, 0)), lambda s: 'a' if s.light > .4 else 'o')


def limb(e, part, pts, radii, seed, trunk='stand', first=0.0, lit=None):
    """They stand round the line through pts, level over level from its lower end up. radii: how thick it is at each point."""
    core(e, part, pts, [r - 2.6 for r in radii])
    lens = [math.dist(a, b) for a, b in zip(pts, pts[1:])]
    whole, t, k = sum(lens), first, 0
    while t < whole:
        i, s = 0, t
        while i < len(lens) - 1 and s > lens[i]:
            s -= lens[i]
            i += 1
        u = min(1, s / lens[i])
        p = mix(pts[i], pts[i + 1], u)
        r = radii[i] + (radii[i + 1] - radii[i]) * u
        f = along(pts[i], pts[i + 1])
        m = max(3, round(TAU * r / 8.4))
        for j in range(m):
            a = TAU * (j + .5 * (k % 2)) / m
            n = f.way(math.cos(a), math.sin(a), 0)
            q = tuple(c + (r - 1.4) * w for c, w in zip(p, n))
            who = seed * 100 + k * 10 + j
            e.small(part, q, n, who, out=mess(who, 1) > .74, trunk=trunk, lit=lit(q) if lit else 0)
        t += LEVEL
        k += 1


# ---- what it is made of
TORSO = [(-6, 8.5, 11.5), (2, 8.0, 10.5), (10, 7.6, 9.0), (18, 8.6, 11.5), (26, 10.5, 16.5), (34, 10.0, 19.0), (41, 6.5, 12.0)]         # (how high over its hips, how deep, how broad)


def torso(e, pose, lit):
    hips, chest = pose.hips(), pose.chest()

    def place(z):
        """The middle of it at that height: the lower part goes with its hips, the upper with its chest."""
        k = clamp((z + 2) / 14, 0, 1)
        return lambda f, r: mix(hips(f, r, z), chest(f, r, z - 4), k)
    rings, placed = [], []
    for z, a, b in TORSO:
        at = place(z)
        rings.append([(math.cos(TAU * i / 16), math.sin(TAU * i / 16), z) for i in range(16)])
        placed.append([at((a - 2.6) * math.cos(TAU * i / 16), (b - 2.6) * math.sin(TAU * i / 16)) for i in range(16)])
    if pose.ash < 0 and pose.loose < 4:
        e.lay('body', loft(e, hips, rings, (0, 0), placed=placed), lambda s: 'a' if s.light > .4 else 'o')
    k, z = 0, TORSO[0][0]
    while z <= TORSO[-1][0]:
        a, b = next(((p[1] + (q[1] - p[1]) * u, p[2] + (q[2] - p[2]) * u) for p, q in zip(TORSO, TORSO[1:]) if p[0] <= z <= q[0] for u in [(z - p[0]) / (q[0] - p[0])]))
        at, m = place(z), max(6, round(TAU * math.sqrt((a * a + b * b) / 2) / 8.4))
        for j in range(m):
            an = TAU * (j + .5 * (k % 2)) / m
            n = unit((b * math.cos(an), a * math.sin(an), .25 if z > 30 else 0))
            q = at((a - 1.4) * math.cos(an), (b - 1.4) * math.sin(an))
            who = 9000 + k * 20 + j
            e.small('body', q, chest.way(*n), who, out=mess(who, 1) > .74, lit=lit(q))
        z += LEVEL
        k += 1
    s, u = pose.sun(), pose.root().u                # those who carry the sun
    limb(e, 'body', [chest(2, 0, 30), tuple(p - (SUN + 7) * w for p, w in zip(s, u))], [6.6, 5.4], 99, trunk='up', lit=lit)


def hand(e, pose, side, lit):
    """Three are the palm, four the fingers, one the thumb. It hangs half turned, so that one sees all of it from every side."""
    _, el, w = pose.arm(side)
    way = unit(tuple(b - a for a, b in zip(el, w)))
    part, hips, k = f"{'right' if side > 0 else 'left'} arm", pose.hips(), pose.spread
    row, face = hips.way(.42, -side * .91, 0), hips.way(.91, side * .42, 0)                    # along the knuckles, from the little finger to the thumb; the back of the hand
    for j in range(3):
        q = tuple(w[c] + way[c] * 6 + row[c] * (j - 1) * 5.6 + face[c] * 1.5 for c in range(3))
        e.small(part, q, face, 7000 + side * 50 + j, trunk='up', lit=lit(q), both=True)
    for j in range(4):
        q = tuple(w[c] + way[c] * (13, 15.4, 15, 13)[j] + row[c] * (j - 1.6) * 6.4 * k for c in range(3))
        e.small(part, q, face, 7010 + side * 50 + j, trunk='up', lit=lit(q), both=True)
    q = tuple(w[c] + way[c] * 8 + row[c] * 13 * k for c in range(3))
    e.small(part, q, face, 7020 + side * 50, trunk='up', lit=lit(q), both=True)


STREAMS = [(176, 11.0, 40), (4, 9.0, 34), (150, 6.0, 22), (28, 6.5, 24), (204, 7.5, 24), (-22, 6.0, 22), (60, 3.6, 16), (84, 4.6, 13), (106, 4.0, 14), (128, 3.4, 16), (232, 3.6, 16), (256, 4.4, 13), (280, 3.8, 14), (310, 3.8, 18)]


def sun(e, pose):
    """The black sun: as black as nothing else on it, with a thin ring of light, and what streams from it (longest at its sides, as at a true eclipse). Where it looks, one bead of light stands on the ring."""
    v, q = e.v, pose.sun()
    x0, z0 = (near(c) for c in v.at(*q))
    d0 = e.depth(q) + 4
    if q[2] < 4 or 0 <= pose.ash < q[2]:
        return
    gaze = math.degrees(math.atan2(v.s * .9 - .45, v.c))                                       # it looks ahead, and down
    flow = TAU * pose.flow

    def reach(a):
        """How far its light streams, that way."""
        far = 2.2
        for i, (at, long, wide) in enumerate(STREAMS):
            off = abs((a - at - 3 * math.sin(flow + 1.3 * i) + 180) % 360 - 180) / (wide / 2)
            if off < 1:
                far = max(far, (long + .9 * math.sin(flow + 2.1 * i)) * (1 - off) ** 1.15 + 1.6)
        return far * pose.glow
    n = int(SUN) + 14
    for x in range(-n, n + 1):
        for y in range(-n, n + 1):
            d, a = math.hypot(x, y), math.degrees(math.atan2(y, x))
            p, far = (x0 + x, z0 + y), reach(a)
            off = abs((a - gaze + 180) % 360 - 180)
            thick = 1.05 + (.95 if off < 50 else .5 if off < 100 else 0)
            if d <= SUN - .5 + thick:
                old = e.at.get(p)
                if not old or old[0] < d0:
                    e.at[p] = d0, 'A' if d <= SUN - .5 else 'H' if off < 84 else 'G', 'sun', True
            elif d <= SUN + far:
                u = (d - SUN) / far
                ch = 'FEDC'[0 if d < SUN + 1.9 else 1 if u < .42 else 2 if u < .74 else 3]
                old = e.at.get(p)
                if not old or old[0] < d0 - 4:
                    e.at[p] = d0 - 2, ch, 'sun', True
    for x in range(x0 - n, x0 + n + 1):             # (no speck of the sky shut in between two streams)
        for y in range(z0 - n, z0 + n + 1):
            if (x, y) not in e.at and all((x + i, y + j) in e.at for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                e.at[x, y] = d0 - 2, 'C', 'sun', True
    if pose.bead > .3:
        bx, by = near(x0 + (SUN + .2) * math.cos(math.radians(gaze))), near(z0 + (SUN + .2) * math.sin(math.radians(gaze)))
        for i in range(-9, 10):
            for j in range(-9, 10):
                far = abs(i) + abs(j)
                if far < 1 + 2 * pose.bead or (not i or not j) and far < 2 + 2 * pose.bead:
                    ch = 'H'
                elif (not i or not j) and far < 1 + 5 * pose.bead:
                    ch = 'G'
                else:
                    continue
                if e.at.get((bx + i, by + j), (-99,))[0] < d0 + 1:
                    e.at[bx + i, by + j] = d0 + 1, ch, 'sun', True


def giant(e, pose):
    s = pose.sun()

    def lit(q):
        """How much of the ring's light falls there: up there it is bright, and its feet stand in the dark."""
        return clamp(.56 - math.dist(q, s) / 98 * (.4 + .6 / max(.3, pose.glow)), -.34, .56)
    for side in (1, -1):
        name = 'right' if side > 0 else 'left'
        hip, knee, ankle = pose.leg(side)
        limb(e, f'{name} leg', [ankle, knee, hip], [5.6, 6.0, 7.6], 10 + side, lit=lit)
        foot = (*ankle[:2], ankle[2] - 4)
        for j in range(8):
            a = TAU * (j + .5) / 8
            n = math.cos(a), math.sin(a), 0
            e.small(f'{name} leg', (foot[0] + 9 * n[0], foot[1] + 9 * n[1], foot[2]), n, 500 + side * 20 + j, lit=lit(foot) + .1)
        a, el, w = pose.arm(side)
        limb(e, f'{name} arm', [w, el, a], [4.4, 4.8, 6.0], 30 + side, trunk='up', lit=lit)
        if f'{name} hand' not in pose.gone:
            hand(e, pose, side, lit)
    torso(e, pose, lit)
    e.close_up()
    if 'sun' not in pose.gone:
        sun(e, pose)
