"""How the six are drawn. Solids laid out once (lib/plate.py) and seen from all eight sides; at each place one sees what is nearest there (Eye). They have one skeleton, and one way of being drawn: a robe that hangs from
the waist and comes after them, what they have over it, two arms, a head, and a staff with their people's Beacon on it. What each of them wears is written down in the tables below; and their faces are placed by the
pixel."""
import math

from handdrawn.doubt.drawing import Eye as Base
from handdrawn.doubt.drawing import head_frame, tones
from handdrawn.herald.drawing import ball, between, heaped, hose, inner, level, loft, rod
from lib.pen import Canvas, Part, compose, flat
from lib.plate import Frame, along, dot, ring, turned, unit

from .palette import DARK, DAY, FAR, PALS
from .skeleton import DEPTH, clamp, mix, near  # noqa: F401 (DEPTH: for those who look at it)

W, H, CX, GY = 148, 144, 74, 126                    # the cell, his middle and the ground row under him
TAU = math.tau
SIDE = {1: 'right', -1: 'left'}


def canvas():
    return Canvas(W, H, CX, GY)


class Eye(Base):
    dark, deep = DARK, FAR

    def trim(self, part, least=3):
        """The far edge of a mantle, one or two pixels of it beside him with nothing behind, is a chain of rings once it has its line round it: it goes."""
        for _ in range(2):
            mine = {q for q, v in self.at.items() if v[2] == part}
            for x, y in sorted(mine):
                if (x - 1, y) in mine:
                    continue
                n = 1
                while (x + n, y) in mine:
                    n += 1
                a, b = self.at.get((x - 1, y)), self.at.get((x + n, y))
                if n < least and not (a and b) and not any(o and o[2] in ('staff', 'beacon', 'feather', 'right hand', 'left hand') for o in (a, b)):
                    for i in range(n):
                        del self.at[x + i, y]
            mine = {q for q, v in self.at.items() if v[2] == part}
            for x, y in sorted(mine):               # and what is left of it alone above or below
                if (x, y - 1) not in self.at and (x, y + 1) not in self.at:
                    del self.at[x, y]


ROBE = tones('abcde', -.04, .38, .76, .95)
OVER = tones('fghij', -.06, .36, .74, .94)
SKIN = tones('klmn', -.12, .24, .74)
HAIR = tones('pqrst', -.2, .12, .5, .86)
METAL = tones('uvwx', -.08, .36, .8)
WOOD = tones('yzA', -.1, .5)
LAMP = tones('BCDEF', -.16, .2, .58, .88)
FUR = tones('GHI', -.18, .22)
HORN = tones('LMN', -.1, .5)
BOOT = tones('OPQ', -.05, .6)


# ---- what they wear. Of a robe, from his waist (0) to its hem (1): so far to the front, the back and each side; of his trunk, from his waist (0) to his shoulders (1)
ROBES = {
    'king': [(-.03, 5.8, 5.8, 7.0), (.22, 6.6, 7.2, 8.0), (.6, 7.8, 9.0, 9.4), (1, 9.6, 12.0, 11.6)],
    'dwarf': [(-.06, 11.4, 9.8, 13.4), (.45, 11.8, 10.6, 14.2), (1, 12.0, 11.4, 14.8)],
    'orc': [(-.05, 8.6, 8.2, 10.6), (.5, 9.4, 9.2, 11.8), (1, 10.2, 10.4, 12.8)],
    'queen': [(-.03, 4.9, 4.9, 6.0), (.2, 5.9, 6.2, 7.4), (.5, 5.6, 6.0, 7.0), (.76, 6.6, 7.4, 8.4), (1, 11.0, 13.4, 14.4)],
    'chief': [(-.05, 7.2, 7.0, 8.8), (.5, 8.0, 8.2, 9.8), (1, 9.2, 9.8, 11.2)],
    'elf': [(-.03, 5.2, 5.2, 6.4), (.4, 6.2, 6.6, 7.8), (1, 8.4, 9.8, 10.2)],
}
TRUNKS = {
    'king': [(-.08, 5.8, 6.0, 7.0), (.35, 6.2, 6.0, 7.6), (.72, 6.4, 5.8, 8.4), (.92, 5.2, 5.2, 7.9), (1.05, 3.2, 3.6, 4.8), (1.22, 2.5, 2.5, 2.7)],
    'dwarf': [(-.08, 11.4, 9.6, 13.2), (.3, 11.8, 9.8, 13.8), (.7, 10.2, 9.2, 13.8), (.95, 7.4, 7.6, 11.6), (1.1, 4.6, 4.8, 7.0)],
    'orc': [(-.08, 8.4, 7.8, 10.2), (.4, 9.4, 8.6, 12.0), (.75, 10.0, 9.2, 14.2), (.95, 7.6, 8.4, 12.6), (1.08, 4.6, 5.6, 7.4)],
    'queen': [(-.08, 4.9, 4.9, 5.8), (.22, 4.6, 4.6, 5.6), (.58, 5.7, 5.2, 6.9), (.9, 4.6, 4.8, 7.2), (1.04, 2.8, 3.0, 3.8), (1.24, 2.2, 2.2, 2.4)],
    'chief': [(-.08, 7.2, 6.8, 8.6), (.4, 8.0, 7.2, 9.8), (.75, 8.2, 7.6, 11.0), (.95, 6.2, 6.8, 9.8), (1.08, 4.0, 4.6, 6.0)],
    'elf': [(-.08, 5.2, 5.2, 6.2), (.35, 5.6, 5.4, 6.8), (.72, 6.0, 5.4, 7.8), (.92, 4.8, 4.8, 7.4), (1.05, 3.0, 3.2, 4.4), (1.22, 2.2, 2.2, 2.4)],
}
# over it, from his shoulders (0) to where it ends (1): (so long; how far it is open before him, at its top and at its end, in degrees to either side; and its rings)
MANTLES = {
    'king': (60, 34, 62, [(-.05, 4.4, 4.8, 6.2), (.04, 6.6, 6.8, 9.6), (.18, 7.8, 8.2, 11.2), (.5, 8.4, 11.0, 12.0), (1, 9.8, 17.0, 14.6)]),
    'dwarf': (24, 52, 88, [(-.1, 5.6, 6.4, 8.6), (.08, 8.8, 9.4, 15.0), (.4, 10.8, 11.6, 16.6), (1, 12.0, 13.4, 17.0)]),
    'orc': (17, 0, 16, [(-.16, 5.0, 6.6, 8.6), (.12, 9.4, 10.6, 16.0), (.55, 12.0, 12.4, 18.6), (1, 12.6, 13.2, 19.0)]),
    'queen': (54, 84, 104, [(-.02, 4.2, 4.6, 6.6), (.05, 5.6, 6.0, 8.6), (.4, 6.4, 9.0, 10.0), (1, 9.0, 17.0, 16.0)]),
    'chief': (42, 30, 58, [(-.08, 5.4, 6.0, 8.0), (.08, 8.0, 8.2, 12.6), (.4, 9.2, 10.2, 13.6), (1, 10.4, 14.0, 15.0)]),
}


def trails(pose, f, x, y, t, long):
    """Where a place of his robe is, or of what he has over it, that hangs so far under his waist: it comes after him, and it sways. (Both by one rule, or the robe swings out through the mantle.)"""
    k = clamp(-t / long, 0.0, 1.4)
    lag = pose.lag(pose.late, lambda p: p.hips().o, 12)
    lag = lag[0], lag[1], clamp(lag[2], -1.5, 6)    # (it flies up when he comes down, but no robe gets longer when he gets up)
    sway = math.sin(TAU * (pose.flow - .7 * k))
    q = f(x - 11 * pose.flare * k ** 1.5, y, t + 4 * pose.flare * k * k)
    g = pose.ground()
    return tuple(a + b * k ** 1.3 + (g.r[i] * 1.5 * sway + g.f[i] * 1.0 * math.sin(TAU * (pose.flow + .2 - .7 * k))) * k ** 1.5 for i, (a, b) in enumerate(zip(q, lag)))


def lies(pose, q):
    """Cloth lies on the road in folds; but not over a shaft."""
    return q if pose.deep else heaped(pose, q, .5)


def legs_of(pose):
    """How far his feet are apart pushes his robe out: ahead, and to each side."""
    g = pose.ground()
    out = []
    for side in (1, -1):
        x, y, z, _ = pose.foot(side)
        d = x - pose.at[0], y - pose.at[1]
        out.append((d[0] * g.f[0] + d[1] * g.f[1], d[0] * g.r[0] + d[1] * g.r[1], z))
    return out


def feet(e, pose):
    """Boots, and what one sees of his legs under a robe that ends high."""
    b = pose.b
    h = pose.hips()
    for side in (1, -1):
        name = f'{SIDE[side]} leg'
        x, y, z, up = pose.foot(side)
        f = Frame((x, y, z)).turned(yaw=pose.turn, pitch=-up)
        snap = e.spot((x, y, z))
        big = {'dwarf': 1.25, 'orc': 1.3, 'chief': 1.1}.get(b.name, .92)
        if b.hem > 5 or pose.flare > .3 or z > 2:   # (or else the hem hides it)
            hip = h(-.6, side * b.wide * .46, -1)
            ankle = f(-.4, 0, 3.6)
            wide = {'dwarf': 4.6, 'orc': 4.4, 'chief': 3.2}.get(b.name, 2.7)
            e.lay(name, rod(e, hip, ankle, ((0, wide), (.6, wide * .92), (1, wide * .74)), snap), lambda s: BOOT(s, -.1) if b.name != 'chief' else SKIN(s, -.1))
        rows = [ring(t * big, a * big, bk * big, w * big, n=16) for t, a, bk, w in ((0, 5.8, 2.6, 2.5), (1.6, 5.4, 2.8, 2.6), (3.4, 3.2, 2.7, 2.3), (6.0, 2.3, 2.5, 2.2))]
        e.lay(name, loft(e, f, rows, snap), lambda s: BOOT(s, .05))


# ---- his robe
def folds(who, a, flow):
    n = {'king': 6, 'queen': 5, 'elf': 6, 'dwarf': 4, 'orc': 5, 'chief': 5}[who]
    return math.sin(math.radians(a) * n + .8 * math.sin(TAU * flow))


def ragged(who, a):
    """How far up its hem comes there, as a part of its length."""
    a = math.radians(a)
    if who == 'orc':                                # hides, one beside the other
        return .10 * abs(math.sin(3.5 * a + .4)) + .05 * math.sin(8 * a)
    if who == 'chief':
        return .05 * abs(math.sin(4 * a))
    if who == 'queen':                              # it ends in a fluke: two broad lobes, and a notch before and behind
        return .13 * max(0, math.cos(2 * a)) ** 3
    return 0


def robe(e, pose):
    b, h, c = pose.b, pose.hips(), pose.chest()
    e.hip_snap, e.chest_snap = e.spot(h.o), e.spot(c.o)
    who, g = b.name, level(h, .3)
    long = b.waist - b.hem + max(0, pose.at[2] * 0)
    ft = legs_of(pose)
    ahead, behind = max(0, max(q[0] for q in ft) - 3), max(0, 3 - min(q[0] for q in ft) - 5)
    apart = max(0, (max(q[1] for q in ft) - min(q[1] for q in ft)) / 2 - b.stand)
    rows = ROBES[who]
    rings, placed = [], []
    for j in range(9):
        k = -.05 + 1.05 * j / 8
        r = ring(-k * long, between(rows, k, 1) + ahead * max(0, k) ** 1.6, between(rows, k, 2) + behind * max(0, k) ** 1.6, between(rows, k, 3) + apart * max(0, k), n=30)
        rings.append(r)
        placed.append([lies(pose, trails(pose, g, *p, long)) for p in r])
    rings, placed = rings[::-1], placed[::-1]

    def paint(s):
        k = -s.t / long
        if k > 1 - ragged(who, s.a):
            return None
        fold = .36 * folds(who, s.a, pose.flow) * clamp(k * 1.7, 0, 1)
        if who == 'king' and k > .9:
            return FUR(s, .1) if (s.a + 180) % 30 > 5 or k > .96 else 'o'
        if who == 'king' and abs(s.a) < 13 and s.p[0] > 0:
            return METAL(s, -.1 + fold)             # a panel of gold down his front
        if who == 'dwarf' and k > .84:
            return METAL(s, -.1) if k < .92 else ROBE(s, -.3)
        if who == 'orc':
            seam = abs(((s.a / 51.4 + .25) % 1) - .5)
            return 'a' if seam > .47 else ROBE(s, fold - .05)
        if who == 'queen' and k > .74:
            rib = abs(((s.a / 15) % 1) - .5) > .4
            return OVER(s, fold - (.5 if rib else 0) + .2 * (k - .74))                          # her fluke, and the ribs in it
        if who == 'queen' and k < .74 and (s.t * .5 + s.a / 9) % 2 < .5 and (s.t * .5 - s.a / 9) % 2 < .9:
            return ROBE(s, fold + .5)               # scales
        if who == 'chief' and k > .86:
            return METAL(s, -.2) if (s.a / 12) % 1 < .55 else ROBE(s, fold - .2)
        if who == 'elf' and k > .92:
            return METAL(s, -.1)
        return ROBE(s, fold - .08)
    if pose.lap:
        lap(e, pose, who)
    else:
        e.lay('robe', loft(e, g, rings, e.hip_snap, placed=placed, caps=False, inside=True), paint)
    tall = b.tall
    trunk = [ring(t * tall, a, bk, w, n=24) for t, a, bk, w in TRUNKS[who]]

    def chest(s):
        t = s.t / tall
        if who == 'dwarf':                          # an apron of plates
            return METAL(s, -.35 if (s.t % 4.6) < .9 else -.05) if abs(s.a) < 74 else ROBE(s, -.1)
        if who == 'orc':
            return SKIN(s, .1) if t > .1 and abs(s.a) < 60 else ROBE(s, -.1)
        if who == 'queen':
            return SKIN(s, -.3) if t > 1.02 else ROBE(s, .06 + (.5 if (s.t * .5 + s.a / 9) % 2 < .5 and (s.t * .5 - s.a / 9) % 2 < .9 else 0))
        if who == 'chief':
            return SKIN(s, .15) if abs(s.a) < 34 and t > .35 else ROBE(s, -.05)
        if who == 'elf':
            return OVER(s, .05) if abs(s.a) < 38 else ROBE(s, -.05)
        if who == 'king' and abs(s.a) < 22:
            return METAL(s, .05)
        return ROBE(s, -.1)
    e.lay('robe', loft(e, c, trunk, e.chest_snap, caps=False), chest)
    belt(e, pose, who, c, tall)
    if who == 'queen':                              # pearls
        e.lay('robe', loft(e, c.turned((.1, 0, 1.0 * tall), pitch=6), turned((-.8, 3.8, 3.8, 4.7), (.8, 3.5, 3.6, 4.3), n=24), e.chest_snap, caps=False), lambda s: FUR(s, .5))


def lap(e, pose, who):
    """His robe as he sits: over his thighs, over his knees, and down."""
    b, h, g = pose.b, pose.hips(), pose.ground()
    wide = between(ROBES[who], .1, 3)
    knee, high = 11.5 if who == 'dwarf' else 13.5, b.waist
    low = 7.0 if who in ('dwarf', 'orc', 'chief') else 1.2
    pts = [h(-4, 0, -1), g(4, 0, high + .6), g(knee - 1.5, 0, high + .2), g(knee + 1.4, 0, high - 5), g(knee + 1.6, 0, (high + low) / 2), g(knee + 1.9, 0, low)]
    thick = [(4.4, wide), (4.2, wide + .4), (3.8, wide + .8), (3.6, wide + .8), (3.4, wide + 1.2), (3.6, wide + 1.8)]

    def paint(s):
        fold = .3 * math.sin(s.p[1] * 7) * (s.t > .45)
        crease = -.5 if abs(s.p[1]) < .13 and .2 < s.t < .72 else 0                          # (between his knees)
        if who == 'king' and s.t > .92:
            return FUR(s, .1)
        if who == 'king' and .16 < abs(s.p[1]) < .42:
            return METAL(s, -.1 + fold)
        if who == 'dwarf' and s.t > .84:
            return METAL(s, -.1)
        if who == 'queen' and s.t > .74:
            return OVER(s, fold + .1)
        if who == 'queen' and (s.t * 26 + s.p[1] * 5) % 2 < .6:
            return ROBE(s, .4)
        if who == 'elf' and s.t > .93:
            return METAL(s, -.1)
        if who == 'chief' and s.t > .86:
            return METAL(s, -.2)
        return ROBE(s, fold + crease)
    e.lay('robe', hose(e, pts, thick, g.r, e.hip_snap, n=22, inside=True), paint)


# six of them, all alike, as in the hall of the Council: a block, a tall back that ends in a gable, two arms
CHAIR = dict(half=11.5, arm=2.8, seat=15.0, back=52.0, gable=61.0)
STONE = tones('56789', -.2, .2, .55, .86)


def chair(e):
    f, c = Frame(), CHAIR
    half, out = c['half'], c['half'] + c['arm']
    snap = e.spot((0, 0, 0))
    box = lambda lo, hi, a, b, y0, y1: loft(e, f, [ring(t, (b - a) / 2, (b - a) / 2, (y1 - y0) / 2, n=24, square=1.0, at=((a + b) / 2, (y0 + y1) / 2)) for t in (lo, (lo + hi) / 2, hi)], snap, hard=True)
    joint_ = lambda s, n: STONE(s, -.35 if s.t % n < .9 else .04 * math.sin(s.p[1] * 3 + s.t))
    e.lay('chair', box(0, c['seat'], -13, 9.5, -half, half), lambda s: STONE(s, .2) if s.cap else '6' if abs(s.t - 11) < .6 else joint_(s, 99))
    e.lay('back', box(0, c['back'], -16.5, -12, -out, out), lambda s: joint_(s, 13))
    n = 5
    e.lay('back', loft(e, f, [ring(c['back'] + (c['gable'] - c['back']) * j / n, 2.25, 2.25, max(.8, out * (1 - j / n) ** .9), n=24, square=1.0, at=(-14.25, 0)) for j in range(n + 1)], snap, hard=True), lambda s: STONE(s, .25))
    for side in (1, -1):
        a, b = sorted((side * half, side * out))
        e.lay('chair' if side * e.v.c < 0 else 'chair arm', box(0, 23.5, -13, 8, a, b), lambda s: STONE(s, .25) if s.cap else joint_(s, 99))


def belt(e, pose, who, c, tall):
    rows = TRUNKS[who]
    at = {'king': None, 'dwarf': (.0, .2), 'orc': (.0, .16), 'queen': (.12, .26), 'chief': (.0, .24), 'elf': (.02, .16)}[who]
    if not at:
        return
    lo, hi = at
    big = [ring(t * tall, between(rows, t, 1) + .7, between(rows, t, 2) + .7, between(rows, t, 3) + .7, n=24) for t in (lo, (lo + hi) / 2, hi)]
    paint = {'dwarf': lambda s: METAL(s, .2) if abs(s.a) < 17 else BOOT(s, -.1), 'orc': lambda s: HORN(s, .1) if abs(s.a) < 15 else BOOT(s, -.2), 'queen': lambda s: FUR(s, .3) if (s.a / 20) % 1 < .6 else 'f',
             'chief': lambda s: METAL(s, .1), 'elf': lambda s: OVER(s, -.1)}[who]
    e.lay('robe', loft(e, c, big, e.chest_snap, caps=False), paint)
    if who == 'chief':                              # the ends of his sash
        a = c(between(rows, .1, 1) - .5, 3.4, .1 * tall)
        d = trails(pose, level(pose.hips(), .3), 8.6, 4.6, -13, 30)
        e.lay('robe', hose(e, [a, mix(a, d, .5), d], [(.8, 1.7), (.8, 2.1), (.6, 1.8)], c.r, e.hip_snap, n=8), lambda s: METAL(s, .1))


# ---- what he has over it
def edge_of(who, k, open_, a):
    """How near a place of his mantle is to its edge, in pixels or so."""
    return (abs(a) - open_) * .19


def mantle(e, pose):
    who = pose.b.name
    if who not in MANTLES or 'mantle' in pose.gone:
        return
    long, o0, o1, rows = MANTLES[who]
    b, h, c = pose.b, pose.hips(), pose.chest()
    tall, g = b.tall, level(h, .3)
    waist = 1.0 * tall + 1.5                        # so far under his shoulders it leaves his back
    n, m = 32, 11
    rings, placed = [], []
    reach = min(long, b.waist + tall - 1)
    for j in range(m):
        k = rows[0][0] + (1 - rows[0][0]) * j / (m - 1)
        r = ring(-k * long, between(rows, k, 1), between(rows, k, 2), between(rows, k, 3), n=n)
        rings.append(r)
        out = []
        for x, y, t in r:
            top = c(x, y, tall + t)
            if -t <= 6:
                q = top
            else:
                w = clamp((-t - 6) / (waist - 6), 0, 1)
                q = mix(top, trails(pose, g, x, y, tall + t, b.waist), w)
            out.append(lies(pose, q))
        placed.append(out)
    rings, placed = rings[::-1], placed[::-1]
    del reach

    def paint(s):
        k = -s.t / long
        open_ = o0 + (o1 - o0) * clamp(k, 0, 1)
        if abs(s.a) < open_ and k > -.02 or pose.lap and -s.t > tall + 3:
            return None
        if k > 1 - tail_of(who, s.a):
            return None
        d = (abs(s.a) - open_) * .2
        x, y, z = c.way(s.p[0], s.p[1], 0)
        inner = (x * e.v.c + y * e.v.s) * s.n[0] + z * s.n[1] + (y * e.v.c - x * e.v.s) * s.n[2] < 0
        fold = .3 * math.sin(math.radians(s.a) * 7 + .7 * math.sin(TAU * pose.flow)) * clamp(k * 1.6, 0, 1)
        if who == 'king':
            fur = k < .15 or (open_ > 5 and d < 2.6) or k > .93
            if fur:
                return 'o' if (s.a % 26 < 4.4 and (s.t % 6.4) < 2.2) else FUR(s, .22)
            return 'f' if inner else OVER(s, fold)
        if who == 'orc':                            # a whole white bear
            tuft = math.sin(math.radians(s.a) * 11 + s.t * .5) * .34
            return OVER(s, tuft - (.25 if k > .8 else 0))
        if who == 'dwarf':
            if k > .8 or k < .06:
                return FUR(s, .3 * math.sin(math.radians(s.a) * 13))
            return 'f' if inner else OVER(s, fold)
        if who == 'queen':                          # a fin: ribs, and skin between them
            rib = abs(((s.a / 22.5) % 1) - .5) > .41
            return 'j' if rib and k > .06 else 'f' if inner else OVER(s, fold - .15 + .3 * k)
        if inner:
            return 'f'
        if d < 1.7 or k > .94:
            return METAL(s, -.1) if (s.t % 5) < 2.6 or k > .94 else 'f'
        return OVER(s, fold)
    e.lay('mantle', loft(e, c, rings, e.chest_snap, placed=placed, caps=False, inside=True), paint)


def tail_of(who, a):
    """How ragged it ends there, as a part of its length."""
    q = math.radians(a)
    if who == 'orc':
        return .26 * abs(math.sin(5.5 * q)) + .1 * abs(math.sin(13 * q))
    if who == 'queen':
        return .13 * (1 - abs(math.cos(8 * q)))
    if who == 'dwarf':
        return .06 * abs(math.sin(9 * q))
    return 0


# ---- his arms
ARMS = {'king': (3.0, 3.3, 4.6), 'dwarf': (4.4, 3.8, 3.6), 'orc': (4.6, 4.0, 3.5), 'queen': (2.2, 2.0, 1.8), 'chief': (3.4, 3.0, 2.7), 'elf': (2.7, 3.2, 4.4)}


def arm(e, pose, side):
    who = pose.b.name
    a, el, w = pose.arm(side)
    name, snap = f'{SIDE[side]} arm', e.chest_snap
    up, mid, end = ARMS[who]
    sleeve = {'king': ROBE, 'dwarf': ROBE, 'orc': SKIN, 'queen': SKIN, 'chief': SKIN, 'elf': ROBE}[who]
    e.lay(name, ball(e, a, up * 1.12, snap), lambda s: sleeve(s, .06))
    e.lay(name, rod(e, a, el, ((-.04, up), (.5, (up + mid) / 2), (1.02, mid)), snap), lambda s: sleeve(s, .04))
    if who in ('king', 'elf'):                      # it widens out, and one sees his wrist in it
        fur = who == 'king'
        e.lay(name, loft(e, along(el, w), [ring(t * math.dist(el, w), r, r * 1.25, r, n=16) for t, r in ((-.08, mid), (.4, mid * 1.05), (.86, end), (.98, end * 1.02))], snap, caps=False, inside=True),
              lambda s: ('a' if s.light < -.55 and s.t > 5 else FUR(s, .15) if fur and s.t > .76 * math.dist(el, w) else METAL(s) if not fur and s.t > .86 * math.dist(el, w) else ROBE(s, .02)))
        e.lay(name, rod(e, mix(el, w, .5), w, ((0, 1.9), (1, 1.7)), snap), lambda s: SKIN(s, -.1))
    else:
        e.lay(name, rod(e, el, w, ((-.04, mid), (.4, mid * .98), (1, end * .8)), snap), lambda s: sleeve(s, .06))
        lo, hi = {'dwarf': (.34, .94), 'orc': (.42, .92), 'queen': (.62, .84), 'chief': (.5, .9)}[who]
        d = math.dist(el, w)
        cuff = {'dwarf': METAL, 'orc': BOOT, 'queen': FUR, 'chief': METAL}[who]
        e.lay(name, loft(e, along(el, w), [ring(t * d, r, r, r, n=14) for t, r in ((lo, mid * 1.12), ((lo + hi) / 2, mid * 1.16), (hi, end * 1.0))], snap, caps=False), lambda s: cuff(s, .05))
    if who == 'queen':                              # a fin along her forearm
        c = pose.chest()
        out = c.way(-.5, side * .8, .1)
        q = mix(el, w, .12), mix(el, w, .55)
        tip = tuple(p + 5.4 * o for p, o in zip(mix(el, w, -.1), out))
        e.lay(name, hose(e, [q[1], mix(q[0], tip, .45), tip], [(.5, .8), (.5, 2.2), (.4, .5)], along(el, w).u, snap, n=8), lambda s: OVER(s, .2))
    hand(e, pose, side, el, w, snap)


def hand(e, pose, side, el, w, snap):
    who = pose.b.name
    big = {'king': 1.0, 'dwarf': 1.25, 'orc': 1.32, 'queen': .86, 'chief': 1.1, 'elf': .92}[who] * (pose.broad if side < 0 else 1)
    name = f'{SIDE[side]} hand'
    held = 'staff' not in pose.gone and (side > 0 or pose.both is not None)
    skin = SKIN
    if held:                                        # the fingers go round it, one over the other
        t = pose.rod()
        k = dot(tuple(p - q for p, q in zip(w, t.o)), t.u)
        m = t(0, 0, k)                              # (the middle of the staff there)
        lo, hi = (tuple(p + q * d * 2.7 * big for p, q in zip(m, t.u)) for d in (-1, 1))
        e.lay(name, rod(e, lo, hi, ((0, 1.5 * big), (.14, 2.6 * big), (.86, 2.7 * big), (1, 1.5 * big)), snap), lambda s: 'k' if (s.t + .2) % (2.0 * big) < .5 and s.light < .85 else skin(s, .15))
        return
    way = unit(tuple(q - p for p, q in zip(el, w)))
    if not pose.palm:
        e.lay(name, ball(e, tuple(p + 1.2 * q for p, q in zip(w, way)), 2.6 * big, snap), lambda s: skin(s, .12))
        return
    c = pose.chest()
    way = unit(c.way(*pose.palm))
    palm = tuple(p + 1.6 * q for p, q in zip(w, way))
    e.lay(name, ball(e, palm, 2.7 * big, snap), lambda s: skin(s, .12))
    out = c.way(0, side, .2)
    d = dot(out, way)
    out = unit(tuple(p - d * q for p, q in zip(out, way)))
    for k, long in ((-1.15, 3.8), (-.45, 5.8), (.35, 6.0), (1.0, 4.8)):
        v = unit(tuple(p + .5 * k * q for p, q in zip(way, out)))
        e.lay(name, rod(e, tuple(p + 1.2 * big * q for p, q in zip(palm, v)), tuple(p + long * big * q for p, q in zip(palm, v)), ((0, 1.2 * big), (.8, 1.0 * big), (1, .5)), snap, n=6), lambda s: skin(s, .2))


# ---- his staff, and his people's Beacon on it
def staff(e, pose):
    if 'staff' in pose.gone:
        return
    who, t, long = pose.b.name, pose.rod(), pose.b.long
    snap = e.staff_snap = e.spot(t(0, 0, .5 * long))
    neck = long - {'king': 12, 'dwarf': 10, 'orc': 13, 'queen': 11, 'chief': 11, 'elf': 10}[who]
    thick = {'dwarf': 1.7, 'orc': 1.6, 'king': 1.35, 'queen': 1.2, 'chief': 1.35, 'elf': 1.2}[who]

    def pole(s):
        if s.t < 3.2:
            return METAL(s)
        if who == 'orc' and (s.t % 11) < 1.6 or who == 'chief' and 10 < neck - s.t < 16 and (s.t % 2) < 1:
            return METAL(s, .1) if who == 'chief' else HORN(s)
        if who in ('king', 'queen', 'elf') and any(abs(s.t - q * long) < .9 for q in (.32, .66)):
            return METAL(s, .1)
        return WOOD(s, .25 * math.sin(s.t * .7) if who in ('orc', 'chief') else 0)
    e.lay('staff', loft(e, t, turned((0, .8), (1.2, thick), (neck * .5, thick), (neck, thick), n=10), snap), pole)
    BEACONS[who](e, pose, t, neck, snap, pose.glow)


def flame(e, q, big, snap, glow):
    """What burns in it, or doesn't: a small cold light that nobody has lit."""
    e.lay('fire', ball(e, q, big * (.82 + .3 * glow), snap), lambda s: '1234'[clamp(int(1.2 + 2.2 * s.light + 1.2 * glow), 0, 3)])


def lantern(e, pose, t, z, snap, glow):
    """Aurel: the Great Lantern. A roof, a floor, four bars."""
    e.lay('beacon', loft(e, t, turned((z - 1, 1.4), (z, 3.0), (z + 1.4, 4.6), (z + 2.4, 4.4), n=16), snap), lambda s: METAL(s))
    flame(e, t(0, 0, z + 6.6), 3.2, snap, glow)
    for a in (45, 135, 225, 315):
        x, y = 3.7 * math.cos(math.radians(a)), 3.7 * math.sin(math.radians(a))
        e.lay('beacon', rod(e, t(x, y, z + 2), t(x, y, z + 11), ((0, .72), (1, .72)), snap, n=6), lambda s: METAL(s, .1))
    e.lay('beacon', loft(e, t, turned((z + 10.6, 4.7), (z + 11.8, 5.0), (z + 14.6, 2.6), (z + 16.4, 1.2), (z + 17.2, 1.7), (z + 18.6, .4), n=16), snap), lambda s: METAL(s, .05 * (s.t > z + 12)))


def ember(e, pose, t, z, snap, glow):
    """The dwarves: a basket of iron, full of coals."""
    e.lay('beacon', loft(e, t, turned((z - 1.6, 1.9), (z, 3.4), (z + 1.6, 4.4), n=14), snap), lambda s: LAMP(s))
    flame(e, t(0, 0, z + 6.4), 4.0, snap, glow)
    e.lay('beacon', loft(e, t, turned((z + 1.4, 4.4), (z + 5, 5.4), (z + 8.6, 5.9), n=18), snap, caps=False), lambda s: LAMP(s, .1) if (s.a + 180) % 45 < 15 or s.t < z + 2.6 or 4.4 < s.t - z < 5.6 else None)
    e.lay('beacon', loft(e, t, turned((z + 8.0, 5.7), (z + 9.6, 6.3), (z + 10.4, 5.6), n=18), snap, caps=False, inside=True), lambda s: LAMP(s, .15))


def frost(e, pose, t, z, snap, glow):
    """The orcs: a splinter of a glacier, tied to it."""
    e.lay('beacon', loft(e, t, turned((z - 2.4, 1.9), (z + 1.6, 2.7), n=10), snap), lambda s: BOOT(s) if s.t % 2 < 1.2 else HORN(s))
    for (x, y), high, big, lean in (((0, 0), 18.5, 3.5, (0, 0)), ((.6, 2.8), 11.5, 2.4, (.5, 4.2)), ((-.6, -2.8), 13.0, 2.5, (-.4, -4.4)), ((-2.4, .4), 9.5, 2.0, (-3.2, .6))):
        a, b = t(x, y, z), t(x + lean[0], y + lean[1], z + high)
        e.lay('beacon', loft(e, along(a, b, t.f), [ring(q * math.dist(a, b), r * big, r * big, r * big, n=5) for q, r in ((0, .7), (.16, 1.0), (.68, .92), (1, .06))], snap, hard=True),
              lambda s: 'F' if glow > .5 and s.light > .2 else LAMP(s, .12 + .35 * glow))


def tide(e, pose, t, z, snap, glow):
    """The merfolk: a trident, and an open shell with a light in it."""
    r = unit(tuple(.45 * p + .9 * q * (1 if dot(t.r, (e.v.c, e.v.s, 0)) >= 0 else -1) for p, q in zip(t.r, (e.v.c, e.v.s, 0))))                                      # (it never shows us its edge)
    d = dot(r, t.u)
    r = unit(tuple(p - d * q for p, q in zip(r, t.u)))
    n = r[1] * t.u[2] - r[2] * t.u[1], r[2] * t.u[0] - r[0] * t.u[2], r[0] * t.u[1] - r[1] * t.u[0]
    k = 1 if dot(n, t.f) >= 0 else -1
    t = Frame(t.o, tuple(k * p for p in n), tuple(k * p for p in r), t.u)
    for y in (-5.4, 5.4):
        e.lay('staff', hose(e, [t(0, .3 * y, z - 3), t(0, .95 * y, z - 1.4), t(0, 1.12 * y, z + 3), t(0, y, z + 15)], [1.0, 1.2, 1.1, .4], t.f, snap, n=8), lambda s: METAL(s, .1))
    e.lay('staff', rod(e, t(0, 0, z - 1), t(0, 0, z + 18), ((0, 1.2), (.8, 1.0), (1, .3)), snap, n=8), lambda s: METAL(s, .1))
    fan = []
    for q, r in ((-3.4, 1.4), (-1.6, 3.4), (1.2, 5.0), (4.2, 5.4), (6.8, 3.8), (7.8, 1.2)):
        fan.append(ring(z + q, .6 + .2 * r, .5, r, n=20))
    e.lay('beacon', loft(e, t, fan, snap), lambda s: LAMP(s, -.35 if abs(((math.degrees(math.atan2(s.p[1], s.t - z + 4.4)) / 17) % 1) - .5) > .38 else .05))
    flame(e, t(1.9, 0, z + 1.6), 2.5, snap, glow)


def hearth(e, pose, t, z, snap, glow):
    """The beastkin: a pot of clay with eyes in it, and feathers."""
    flame(e, t(0, 0, z + 9.4), 3.6, snap, glow)
    e.lay('beacon', loft(e, t, turned((z - 1.8, 1.8), (z, 3.6), (z + 3.4, 5.4), (z + 6.6, 4.9), (z + 8.6, 3.8), (z + 9.8, 4.7), n=18), snap, caps=False),
          lambda s: '3' if glow > .4 and (s.a + 202) % 60 < 20 and 2.4 < s.t - z < 5.4 else 'B' if (s.a + 202) % 60 < 20 and 2.4 < s.t - z < 5.4 else LAMP(s, .02))
    late = pose.lag(1.6, lambda p: p.rod()(0, 0, z), 6)
    for i, (y, long) in enumerate(((3.0, 13), (-3.0, 11), (.4, 15))):
        a = t(.4 * (i - 1), y * .6, z - 3)
        sway = 1.4 * math.sin(TAU * (pose.flow + .2 * i))
        b = a[0] + late[0], a[1] + late[1] + .7 * y + sway, a[2] - long + .4 * abs(sway)
        e.lay('feather', hose(e, [a, mix(a, b, .35), mix(a, b, .8), b], [(.5, .5), (.6, 1.8), (.5, 1.6), (.3, .3)], (e.v.c, e.v.s, 0), snap, n=8), lambda s, i=i: FUR(s, .2) if s.t < .75 else 'v' if i % 2 else 'o')


def star(e, pose, t, z, snap, glow):
    """The elves: a star."""
    m = t(0, 0, z + 8)
    e.lay('staff', loft(e, t, turned((z - 1.4, 1.3), (z, 2.2), (z + 1.4, 1.2), n=10), snap), lambda s: METAL(s, .1))
    across = (e.v.c, e.v.s, 0)
    for k in range(8):                              # it always looks at us: a star does
        a = TAU * k / 8
        long = 10.4 if k % 4 == 0 else 7.6 if k % 2 == 0 else 4.6
        d = tuple(math.sin(a) * across[i] + math.cos(a) * (0, 0, 1)[i] for i in range(3))
        e.lay('beacon', rod(e, m, tuple(p + long * q for p, q in zip(m, d)), ((0, 1.9 if k % 2 == 0 else 1.3), (.35, 1.5 if k % 2 == 0 else 1.0), (1, .2)), snap, n=6), lambda s: LAMP(s, .3 + .4 * glow))
    flame(e, tuple(p + 1.6 * q for p, q in zip(m, (-e.v.s, e.v.c, 0))), 2.0, snap, glow)


BEACONS = {'king': lantern, 'dwarf': ember, 'orc': frost, 'queen': tide, 'chief': hearth, 'elf': star}


# ---- his head
SKULLS = {
    'king': [(-9.4, 2.4, 1.6, 2.2), (-8.2, 4.8, 3.4, 4.0), (-4.4, 6.4, 5.8, 5.8), (0, 6.8, 7.2, 6.8), (4.0, 6.8, 7.4, 6.8), (7.0, 5.2, 6.0, 5.4), (8.6, 2.0, 2.6, 2.2)],
    'dwarf': [(-7.8, 3.2, 3.0, 4.0), (-5.4, 6.4, 5.6, 7.2), (-1.0, 7.6, 7.6, 8.6), (3.4, 7.6, 7.8, 8.4), (6.6, 5.6, 6.0, 6.4), (8.2, 2.4, 2.6, 2.6)],
    'orc': [(-8.0, 5.4, 2.0, 4.4), (-6.0, 7.6, 4.2, 7.0), (-2.4, 7.4, 6.6, 7.8), (2.4, 6.8, 7.6, 7.4), (6.0, 5.4, 6.4, 6.0), (8.0, 2.2, 2.8, 2.4)],
    'queen': [(-8.8, 1.6, 1.4, 1.6), (-7.2, 4.2, 3.4, 3.6), (-3.2, 6.0, 5.8, 5.8), (1.4, 6.6, 7.0, 6.6), (5.2, 5.8, 6.4, 6.0), (8.0, 2.0, 2.6, 2.4)],
    'chief': [(-7.2, 3.2, 3.6, 4.0), (-4.4, 6.0, 6.0, 6.4), (0, 6.8, 7.2, 7.4), (4.0, 6.0, 6.8, 6.8), (7.2, 2.6, 3.8, 3.6)],
    'elf': [(-9.0, 1.8, 1.4, 1.8), (-7.6, 4.2, 3.4, 3.6), (-3.6, 6.0, 5.8, 5.6), (1.0, 6.6, 7.0, 6.5), (5.0, 5.8, 6.4, 6.0), (8.0, 2.0, 2.6, 2.4)],
}


def cap_of(e, f, snap, rows, low, more=0.0):
    """Hair over his skull: as low as `low` says, so far round from his brow."""
    e.lay('hair', loft(e, f, [ring(t * 1.07 + .5 * (t > 6), a * 1.1 + .4, b * 1.1 + .5, w * 1.1 + .5, n=26) for t, a, b, w in rows], snap), lambda s: None if s.t < low(s.a) else HAIR(s, more + .26 * math.sin(math.radians(s.a) * 9 + .3 * s.t)))


def tresses(e, pose, f, snap, ends, wide, more=0.0, late=2.0, ripple=0.0):
    """Hair that hangs: strands from his skull (forward, to his right, up) to where they end, down along him; they come after his head."""
    drag, g = pose.lag(late, lambda p: p.head().o, 8), level(f, .25)                                                                                        # (it hangs, however he holds his head)
    for i, (a, b, w) in enumerate(ends):
        n, pts = 5, []
        for j in range(n + 1):
            t = j / n
            q = tuple(p + d for p, d in zip(f(*a), g.way((b[0] - a[0]) * t ** .8, (b[1] - a[1]) * t ** .7, (b[2] - a[2]) * t)))
            s = math.sin(TAU * (pose.flow + .13 * i - .5 * t)) * t
            pts.append(tuple(x + y * t ** 1.4 + (ripple * math.sin(TAU * (1.2 * t + .3 * i)) + .8 * s) * r for x, y, r in zip(q, drag, f.r)))
        e.lay('hair', hose(e, pts, [(w * .7 * (1 - .62 * (j / n) ** 2.4), w * (1 - .7 * (j / n) ** 2.4)) for j in range(n + 1)], f.r, snap, n=10), lambda s, i=i: HAIR(s, more + (.16 if i % 2 else -.06)))
    del wide


def points(e, g, snap, n, first, r, low, high, wide, end, paint):
    """What stands up all round a crown, each a piece of its own: so many of them, on a ring of this size (front, back, side), from so low to so high, so wide at its foot and at its end."""
    for i in range(n):
        a = math.radians(first + 360 * i / n)
        c, s_ = math.cos(a), math.sin(a)
        x, y = (r[0] if c > 0 else r[1]) * c, r[2] * s_
        out, side = g.way(c, s_, 0), g.way(-s_, c, 0)
        far = e.v.near(*out[:2]) < 0
        k = 1.12
        e.lay('crown', hose(e, [g(x, y, low), g(1.06 * x, 1.06 * y, (low + high) / 2), g(k * x, k * y, high)], [(.8, wide), (.8, wide + .52 * (end - wide)), (.6, end)], side, snap, n=8), lambda s, far=far: paint(s, far))


def crown_king(e, pose, f, snap):
    g = f.turned((-.4, 0, 4.4), pitch=-5)
    e.lay('crown', loft(e, g, turned((0, 7.9, 8.4, 7.8), (1.4, 8.4, 8.9, 8.3), (3.6, 8.3, 8.8, 8.2), n=30), snap, caps=False, inside=True), lambda s: 'u' if inner(e, g, s) else 'i' if (s.a + 10) % 60 < 14 and 1.0 < s.t < 2.8 else METAL(s, .22))
    points(e, g, snap, 7, 0, (8.2, 8.7, 8.1), 2.6, 12.0, 3.2, .4, lambda s, far: 'u' if far else METAL(s, .24))
    e.lay('crown', loft(e, g, turned((1.4, 7.6, 8.0, 7.6), (3.2, 6.6, 7.0, 6.6), (4.2, 2.0, 2.4, 2.0), n=20), snap), lambda s: 'f' if s.light < .7 else 'g')


def helm_dwarf(e, pose, f, snap):
    g = f.turned((-.3, 0, 4.4), pitch=-4)
    e.lay('crown', loft(e, g, turned((-.6, 8.9, 9.2, 9.8), (.8, 9.3, 9.7, 10.3), (2.2, 9.1, 9.5, 10.0), n=30), snap, caps=False, inside=True), lambda s: 'u' if inner(e, g, s) else 'B' if (s.a + 7) % 40 < 12 and .1 < s.t < 1.5 else METAL(s, .2))
    e.lay('crown', loft(e, g, turned((1.8, 8.0, 8.4, 8.9), (3.8, 6.8, 7.2, 7.6), (5.2, 4.0, 4.4, 4.6), n=26), snap), lambda s: LAMP(s, -.3))
    e.lay('crown', loft(e, g, turned((2.0, 9.0, 9.4, 9.9), (4.6, 9.2, 9.6, 10.1), n=30), snap, caps=False, inside=True), lambda s: 'B' if inner(e, g, s) else LAMP(s, .3))
    points(e, g, snap, 6, 0, (9.2, 9.6, 10.1), 3.8, 9.4, 3.1, 3.1, lambda s, far: 'B' if far else METAL(s, .2) if s.t > .8 else LAMP(s, .3))                                       # (battlements: his crown is his mountain's wall)


def helm_orc(e, pose, f, snap):
    g = f.turned((-.6, 0, 3.0), pitch=-7)
    e.lay('crown', loft(e, g, turned((-.4, 8.0, 8.8, 8.8), (1.0, 8.4, 9.0, 9.1), (4.4, 7.2, 8.0, 7.8), (7.0, 4.0, 4.8, 4.4), (7.8, 1.4, 1.6, 1.6), n=26), snap), lambda s: BOOT(s, .1) if s.t < 1.1 else METAL(s, .3 if abs(s.a) < 10 else 0))
    for side in (1, -1):                            # a bull's, out and up
        pts = [g(-1.0, side * 6.8, 2.6), g(-2.4, side * 12.4, 1.8), g(-.6, side * 16.8, 3.6), g(4.8, side * 17.6, 8.4), g(9.4, side * 15.8, 15.0)]
        e.lay('horns', hose(e, pts, [3.0, 2.9, 2.5, 1.7, .3], (.5, 0, -.8), snap, n=12), lambda s: 'L' if (s.t * 13) % 1 < .24 and s.t < .7 else HORN(s, .15) if s.t < .72 else HORN(s, .5))


def tiara_queen(e, pose, f, snap):
    g = f.turned((.4, 0, 3.4), pitch=-6)
    e.lay('crown', loft(e, g, turned((0, 7.4, 7.6, 7.4), (1.8, 7.6, 7.8, 7.6), n=26), snap, caps=False, inside=True), lambda s: METAL(s, .1))
    for a, high, w in ((0, 15.0, 1), (52, 11.5, 1), (-50, 12.5, -1), (103, 9.5, -1), (-101, 8.5, 1), (155, 11.0, 1), (-154, 10.0, -1)):          # coral, that grows as it likes, all the way round
        c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
        there = lambda out, up, side: g(out * c - side * s_, out * s_ + side * c, up)
        p, q, r = there(7.0, 1.0, 0), there(8.0, .55 * high, .5 * w), there(9.6, high, -.6 * w)
        dim = -.5 if e.v.near(*g.way(c, s_, 0)[:2]) < -.2 else .22                          # (those behind stand in the shade)
        e.lay('crown', hose(e, [p, q, r], [1.45, 1.1, .7], g.r, snap, n=8), lambda s, dim=dim: METAL(s, dim))
        t = there(9.4, .5 * high + 4.4, 3.6 * w)
        e.lay('crown', rod(e, q, t, ((0, .95), (1, .6)), snap, n=6), lambda s, dim=dim: METAL(s, dim + .1))


def circlet(e, pose, f, snap):
    g = f.turned((0, 0, 3.0), pitch=-7)
    e.lay('crown', loft(e, g, turned((0, 7.3, 7.9, 7.4), (1.1, 7.4, 8.0, 7.5), n=26), snap, caps=False), lambda s: 'x' if abs(s.a) < 12 else METAL(s, .15))


def head(e, pose):
    who = pose.b.name
    f, turn, nod = head_frame(e, pose)
    snap = e.head_snap = e.spot(f.o)
    rows = SKULLS[who]
    skull = loft(e, f, [ring(t, a, b, w, n=26) for t, a, b, w in rows], snap)
    e.lay('head', skull, lambda s: SKIN(s, .1 if who != 'chief' else .12 * math.sin(math.radians(s.a) * 11 + .8 * s.t)))
    HEADS[who](e, pose, f, snap)
    if 'crown' not in pose.gone:
        {'king': crown_king, 'dwarf': helm_dwarf, 'orc': helm_orc, 'queen': tiara_queen, 'elf': circlet}.get(who, lambda *a: None)(e, pose, f, snap)
    face(e, pose, f, turn, nod, snap)


def ear(e, f, snap, a, b, wide, part, paint):
    """A pointed one, flat."""
    e.lay(part, hose(e, [f(*a), f(*mix(a, b, .45)), f(*b)], [(wide * .55, wide), (wide * .4, wide * .8), (.3, .3)], f.u if abs(b[1] - a[1]) > abs(b[2] - a[2]) else f.f, snap, n=8), paint)


def head_king(e, pose, f, snap):
    cap_of(e, f, snap, SKULLS['king'][2:], lambda a: 5.4 if abs(a) < 52 else -2.6 if abs(a) < 84 else 1.2 if abs(a) < 108 else -5.6)
    e.lay('head', rod(e, f(5.8, 0, 2.6), f(10.3, 0, -2.7), ((0, .7), (.78, 1.6), (1, .7)), snap, n=8), lambda s: SKIN(s, .3))                                                # sharp
    for side in (1, -1):
        e.lay('head', ball(e, f(-.6, side * 6.7, -.6), 1.7, snap, n=8), lambda s: SKIN(s, .05))


def head_dwarf(e, pose, f, snap):
    drag = pose.lag(1.4, lambda p: p.head().o, 4)
    c = pose.chest()

    def down(y, z, x=0.0):
        """A place of his beard: at the top it is his chin's, and further down it lies on his belly."""
        k = clamp((-6 - z) / 16, 0, 1)
        p = f(6.4 + x, y, z)
        t = pose.b.tall + pose.b.skull + z
        q = c(max(between(TRUNKS['dwarf'], t / pose.b.tall, 1) + 2.4, 8.4) + x, y, t)
        return tuple(a * (1 - k) + b * k + d * k * k for a, b, d in zip(p, q, drag))
    e.lay('beard', hose(e, [down(0, -2.4, -3), down(0, -6.6, -.6), down(0, -11, .2), down(0, -15, .4)], [(4.6, 8.4), (5.2, 8.6), (4.2, 7.6), (2.6, 5.6)], f.r, snap, n=16),
          lambda s: HAIR(s, .08 + .34 * math.sin(s.p[1] * 9 + s.t * 5)))
    for y, long, w in ((0, 30, 2.7), (5.6, 23, 2.2), (-5.6, 23, 2.2)):
        pts = [down(y * (1 + .04 * q), -11 - q, .8) for q in (0, long * .22, long * .45, long * .7, long)]
        pts = [tuple(a + (.9 * math.sin(TAU * (pose.flow + .1 * y)) * (i / 4) ** 2) * r for a, r in zip(q, f.r)) for i, q in enumerate(pts)]
        e.lay('beard', hose(e, pts, [(w, w), (w, w * 1.05), (w, w), (w * .9, w * .95), (w * .5, w * .6)], f.r, snap, n=10),
              lambda s: METAL(s, .25) if .5 < s.t < .62 else 'q' if (s.t * 9 + (.5 if s.p[1] > 0 else 0)) % 1 < .22 else HAIR(s, .1))
    for side in (1, -1):                            # his moustache
        e.lay('beard', hose(e, [f(8.0, side * .5, -2.6), f(8.2, side * 3.8, -3.0), f(6.6, side * 7.4, -5.6), f(5.6, side * 9.2, -9.6)], [(1.6, 1.7), (1.8, 2.0), (1.4, 1.6), (.4, .5)], f.u, snap, n=8), lambda s: HAIR(s, .24))
    e.lay('nose', ball(e, f(8.7, 0, -1.0), 2.5, snap), lambda s: SKIN(s, .24))
    cap_of(e, f, snap, SKULLS['dwarf'][1:], lambda a: 9 if abs(a) < 70 else -6 if abs(a) < 100 else -7.4 + 1.6 * math.sin(math.radians(a) * 9))


def head_orc(e, pose, f, snap):
    cap_of(e, f, snap, SKULLS['orc'][1:], lambda a: 9 if abs(a) < 62 else -1.0 if abs(a) < 96 else -7)
    c = pose.chest()
    drag = pose.lag(1.8, lambda p: p.head().o, 6)
    for side in (1, -1):                            # two braids, over his furs
        a, d = f(-.4, side * 7.6, -2), c(9.6, side * 8.6, pose.b.tall - 13)
        m = c(8.4, side * 9.6, pose.b.tall - .4)
        pts = [a, mix(a, m, .55), m, mix(m, d, .55), d]
        pts = [tuple(p + q * (i / 4) ** 1.6 for p, q in zip(o, drag)) for i, o in enumerate(pts)]
        e.lay('beard', hose(e, pts, [1.9, 2.0, 2.0, 1.8, .9], f.r, snap, n=10), lambda s: METAL(s, .3) if .82 < s.t < .92 else 'q' if (s.t * 10 + (.5 if s.p[1] > 0 else 0)) % 1 < .24 else HAIR(s, .16))
    e.lay('nose', ball(e, f(7.0, 0, -.6), 1.9, snap, n=10), lambda s: SKIN(s, .1))
    for side in (1, -1):
        e.lay('horns', hose(e, [f(7.0, side * 3.2, -6.0), f(8.6, side * 3.7, -4.2), f(8.6, side * 3.9, -1.6)], [1.3, 1.1, .3], f.r, snap, n=8), lambda s: HORN(s, .4))
        ear(e, f, snap, (-.6, side * 7.2, -.4), (-2.4, side * 12.0, 2.0), 2.0, 'head', lambda s: SKIN(s, .1))


def head_queen(e, pose, f, snap):
    cap_of(e, f, snap, SKULLS['queen'][1:], lambda a: 4.6 if abs(a) < 40 else 2.0 if abs(a) < 66 else -8)
    e.lay('head', rod(e, f(5.6, 0, .4), f(7.9, 0, -2.5), ((0, .5), (.8, 1.0), (1, .5)), snap, n=6), lambda s: SKIN(s, .3))
    back = [((-5.6, y * .7, 2.0), (-9.0 - 1.4 * (i % 2), y * 1.7, -31 + 3.4 * abs(y) ** .8 - 3 * (i % 2)), 3.3) for i, y in enumerate((-5.4, -2.8, 0, 2.8, 5.4))]
    side = [((-1.2, s * 6.6, 1.0), (1.2, s * 8.8, -20), 2.4) for s in (1, -1)]
    tresses(e, pose, f, snap, back + side, 6, ripple=1.1)
    for s_ in (1, -1):                              # fins, where we have ears
        for z, long in ((2.6, 7.4), (.2, 8.0), (-2.2, 6.0)):
            a, b = f(-.2, s_ * 6.2, -.2 + .4 * z), f(-2.8, s_ * (6.2 + long * .82), -.2 + 1.3 * z)
            e.lay('fins', hose(e, [a, mix(a, b, .5), b], [(.6, 1.1), (.5, 1.7), (.3, .4)], f.u, snap, n=8), lambda s: OVER(s, .3 if s.t > .3 else 0))


def head_chief(e, pose, f, snap):
    g = pose.gape
    e.lay('muzzle', hose(e, [f(3.6, 0, -1.8), f(8.0, 0, -2.4), f(12.4, 0, -3.0), f(14.2, 0, -3.0)], [(4.3, 4.8), (3.3, 3.5), (2.5, 2.7), (1.3, 1.6)], f.r, snap, n=14), lambda s: SKIN(s, .42 if s.t < .9 else .2))
    e.lay('muzzle', ball(e, f(14.4, 0, -1.5), 1.45, snap, n=8), lambda s: 'o' if s.light < .8 else 'p')
    e.lay('jaw', hose(e, [f(3.0, 0, -4.8), f(3.0 + 4.4 * math.cos(g), 0, -5.2 - 4.4 * math.sin(g)), f(3.0 + 8.6 * math.cos(g), 0, -5.2 - 8.6 * math.sin(g))], [(2.3, 3.8), (1.6, 2.7), (.9, 1.5)], f.r, snap, n=10), lambda s: SKIN(s, .1))
    for side in (1, -1):
        a, b = (-1.6, side * 4.6, 4.4), (-3.0 - 2 * pose.flat, side * (6.6 + 1.6 * pose.flat), 16.0 - 7 * pose.flat)
        e.lay('ears', hose(e, [f(*a), f(*mix(a, b, .42)), f(*b)], [(3.0, 3.4), (2.6, 2.8), (.4, .4)], f.r, snap, n=10), lambda s: 'l' if s.p[0] > .2 and s.t < .75 and abs(s.p[1]) < .62 else HAIR(s, .1))
    cap_of(e, f, snap, SKULLS['chief'][1:], lambda a: 3.6 - 2 * abs(math.sin(math.radians(a) * 4)) if abs(a) < 60 else -3.4 if abs(a) < 90 else -8)
    c = pose.chest()                                # his ruff
    for i in range(12):
        a = math.radians(-165 + 30 * i)
        x, y = 6.6 * math.cos(a), 8.6 * math.sin(a)
        p, q = c(.7 * x + 1.6, .7 * y, pose.b.tall + 5.4), c(1.42 * x + 1.4, 1.42 * y, pose.b.tall - 2.6 - 2.4 * (i % 2))
        e.lay('ruff', hose(e, [p, mix(p, q, .5), q], [(2.4, 3.2), (2.3, 3.2), (.4, .5)], c.way(-math.sin(a), math.cos(a), 0), snap, n=10), lambda s, i=i: HAIR(s, .1 + (.22 if i % 2 else 0)))


def tail(e, pose):
    """The chief has one, and it says more than he does."""
    if pose.b.name != 'chief' or pose.lap:
        return
    h, snap = pose.hips(), e.hip_snap
    late = pose.lag(2.4, lambda p: p.hips().o, 9)
    s = 3.2 * math.sin(TAU * (pose.flow + .1))
    pts = [h(-6, 0, -3), h(-14, .3 * s, -8), h(-20, .8 * s, -16), h(-21.5, 1.3 * s, -24), h(-19, 1.5 * s, -30)]
    pts = [tuple(p + q * (i / 4) ** 1.5 for p, q in zip(o, late)) for i, o in enumerate(pts)]
    e.lay('tail', hose(e, pts, [2.2, 4.0, 4.6, 3.6, .5], h.r, snap, n=12), lambda s: HAIR(s, .1 + .24 * math.sin(s.p[1] * 7 + s.t * 16)) if s.t < .84 else FUR(s, .2))


def head_elf(e, pose, f, snap):
    cap_of(e, f, snap, SKULLS['elf'][1:], lambda a: 5.2 - .06 * abs(a) if abs(a) < 46 else 1.0 if abs(a) < 72 else -8, .1)
    back = [((-5.4, y * .8, 2.0), (-7.4 - 1.0 * (i % 2), y * 1.25, -17 - 2.0 * (i % 2)), 2.9) for i, y in enumerate((-4.8, -2.4, 0, 2.4, 4.8))]
    side = [((.6, s * 6.2, 2.0), (3.0, s * 6.6, -14), 1.7) for s in (1, -1)]
    tresses(e, pose, f, snap, back + side, 6, .12)
    e.lay('head', rod(e, f(5.8, 0, .6), f(7.9, 0, -2.7), ((0, .5), (.8, 1.1), (1, .6)), snap, n=6), lambda s: SKIN(s, .3))
    for side in (1, -1):
        ear(e, f, snap, (-.4, side * 6.0, -1.0), (-9.4, side * 9.0, 4.4) if abs(dot(f.f, (e.v.c, e.v.s, 0))) > .8 else (-4.6, side * 12.6, 3.6), 1.7, 'ears', lambda s: SKIN(s, .16))


HEADS = {'king': head_king, 'dwarf': head_dwarf, 'orc': head_orc, 'queen': head_queen, 'chief': head_chief, 'elf': head_elf}

# ---- his face, pixel by pixel. xs: where each of his eyes begins, from the middle of his head, as he looks at us (0), a quarter to our right (1) and to our right (2); up: the row of its lid; the left one of the two is
# given, the other is its mirror. A dot: nothing
FACE = {
    'king': dict(xs={0: (-5, 2), 1: (-1, 5), 2: (4,)}, up=2), 'dwarf': dict(xs={0: (-6, 3), 1: (-1, 6), 2: (5,)}, up=1), 'orc': dict(xs={0: (-5, 2), 1: (-1, 5), 2: (4,)}, up=1),
    'queen': dict(xs={0: (-5, 2), 1: (-1, 5), 2: (4,)}, up=1), 'chief': dict(xs={0: (-6, 3), 1: (-2, 5), 2: (3,)}, up=2), 'elf': dict(xs={0: (-5, 2), 1: (-1, 5), 2: (4,)}, up=1)}
LIDS = {
    'king': {'open': ['pp.', '.pp', 'WJJ', '.k.'], 'shut': ['pp.', '.pp', 'ooo'], 'tight': ['pp.', 'o.p', '.oo', 'o..'], 'wide': ['ppp', 'ooo', 'WJK', 'WWJ'], 'down': ['ppp', '...', 'ooo', '.JJ']},
    'dwarf': {'open': ['rr.', 'qrr', 'WJJ', '.k.'], 'shut': ['rr.', 'qrr', 'ooo'], 'tight': ['rr.', 'orr', '.oo', 'o..'], 'wide': ['rrr', 'ooo', 'WJK', 'WWJ'], 'down': ['rrr', 'qrr', 'ooo', '.JJ']},
    'orc': {'open': ['oo.', 'koo', 'WJJ', '.k.'], 'shut': ['oo.', 'koo', 'ooo'], 'tight': ['oo.', 'o.o', '.oo', 'o..'], 'wide': ['ooo', 'WJK', 'WWJ'], 'down': ['ooo', 'kkk', 'ooo', '.JJ']},
    'queen': {'open': ['pp.', 'ooo', 'WJK', '.J.'], 'shut': ['pp.', '...', 'ooo', '.o.'], 'tight': ['pp.', 'o..', '.oo', 'o..'], 'wide': ['pp.', 'ooo', 'WJK', 'WJJ'], 'down': ['pp.', 'ooo', 'ooo', '.JJ']},
    'chief': {'open': ['oo.', 'ooo', 'WJJ', '.oo'], 'shut': ['...', 'o..', '.oo'], 'tight': ['o..', '.oo', 'oo.'], 'wide': ['oo.', 'WJK', 'WWJ', '.oo'], 'down': ['oo.', 'ooo', '.JJ']},
    'elf': {'open': ['q..', '.qq', 'ooo', 'WJJ', '.J.'], 'shut': ['q..', '.qq', '...', 'ooo'], 'tight': ['qq.', '...', 'o..', '.oo', 'o..'], 'wide': ['qq.', '...', 'ooo', 'WJK', 'WJJ'], 'down': ['.qq', 'q..', 'ooo', '.JJ']},
}
# his mouth: for each of the three ways he looks, its rows, the column of its first pixel and the row of the first
MOUTHS = {
    'shut': {0: (['oooo'], -2, -6), 1: (['ooo'], 2, -6), 2: (['oo'], 5, -6)}, 'small': {0: (['oo'], -1, -6), 1: (['oo'], 3, -6), 2: (['o'], 6, -6)},
    'open': {0: (['.oo.', 'ollo', '.oo.'], -2, -5), 1: (['.oo', 'oll', '.oo'], 2, -5), 2: (['oo', 'lo', 'oo'], 5, -5)},
    'no': {0: (['.oooo.', 'o0000o', 'o0000o', 'o0000o', '.oooo.'], -3, -4), 1: (['.oooo', 'o0000', 'o0000', '.oooo'], 1, -4), 2: (['.oo', 'o00', 'o00', '.oo'], 5, -4)},
}
LOW = {'dwarf': -1, 'orc': 0, 'queen': 1, 'elf': 1, 'king': 1}


def face(e, pose, f, turn, nod, snap):
    k, who = abs(turn), pose.b.name
    if k > 2 or 'face' in pose.gone:
        return
    x, z = e.px(f.o)
    x, z = near(x + snap[0]), near(z + snap[1]) - (2, 2, 1)[k] - nod
    on = 'head', 'hair', 'muzzle', 'nose', 'beard'

    def put(rows, left, up, where=on):
        if turn < 0:
            wide = max(map(len, rows))
            rows, left = [r.ljust(wide, '.')[::-1] for r in rows], -left - wide
        e.stamp((x + left, z + up), rows, 'head', where)
    F, lid = FACE[who], LIDS[who][pose.eye]
    for i, left in enumerate(F['xs'][k]):
        rows = lid if i == 0 and k < 2 else [r[::-1] for r in lid]
        if k == 1 and i == 1:                       # the far one is narrower
            rows = [r[:2] for r in rows]
        if k == 2:
            rows = [r[::-1][-3:] if len(r) > 2 else r for r in lid]
        put(rows, left, F['up'] + len(lid) - 2, on if who != 'chief' else ('head', 'hair', 'ruff'))
    if who == 'chief':
        return                                      # (his is a muzzle's)
    m = pose.mouth
    if who == 'queen' and m in ('shut', 'small'):   # her lips have the colour of her coral
        put(*{0: (['.vv.', 'wwww'][m == 'small':], -2, -4), 1: (['.vv', 'www'][m == 'small':], 2, -4), 2: (['v', 'w'][m == 'small':], 6, -4)}[k])
        return
    if who == 'dwarf' and m in ('shut', 'small'):
        return                                      # (nobody has ever seen it)
    rows, left, up = MOUTHS[m][k]
    put(rows, left, up + LOW[who])


LEAST = (4, 'edcba'), (4, 'jihgf'), (3, 'nmlk'), (3, 'tsrqp'), (3, 'xwvu'), (3, 'Azy'), (3, 'FEDCB'), (3, 'IHG'), (3, 'NML'), (3, 'QPO')
SHIFT = [v + DAY if 33 <= v < 128 else v for v in range(256)]


def layers(draw, pose, dark=DARK):
    ls = compose([p for p in draw(pose) if p], dark, least=LEAST, shade='a')
    return [(n, i.point(SHIFT), m) for n, i, m in ls] if pose.lit else ls             # (he is himself again: the same drawing, in his own colours)


def ink(draw, pose):
    return flat(layers(draw, pose), PALS[pose.b.name])


def came(cv, v, pose):
    """The way of his Beacon through the air as he strikes: one crescent, broad at the Beacon, and it thins out where it came from."""
    keys = [*pose.sweep, dict(rh=pose.rh, staff=pose.staff)]
    import copy
    tips, inner, n = [], [], 8
    steps = [(i, j / n) for i in range(len(keys) - 1) for j in range(n)] + [(len(keys) - 2, 1.0)]
    for m, (i, k) in enumerate(steps):
        u, then = m / (len(steps) - 1), copy.copy(pose)
        a, b = keys[i], keys[i + 1]
        then.rh, then.staff = mix(a['rh'], b['rh'], k), tuple(p + (q - p) * k for p, q in zip(a['staff'], b['staff']))
        t = then.rod()
        long = pose.b.long
        tips.append(v.at(*t(0, 0, long + 3)))
        inner.append(v.at(*t(0, 0, long + 2 - 26 * u ** 1.5)))
    p = Part(cv, 'smear', edge='1')
    p.fill(tips + inner[::-1], '2')
    m = len(tips)
    for since, deep, ch in ((.25, .75, '3'), (.5, .4, '4')):
        a = int(m * since)
        p.tone(tips[a:] + [mix(x, y, deep) for x, y in zip(tips, inner)][:a - 1 if a else None:-1], ch)
    return p.tidy()
