"""How the Vanguard is drawn. All of it is solids laid out once (lib/plate.py) and seen from all eight sides; at each place one sees what is nearest there (Eye). The crowd is one: the
same iron, the same wine-red shields, only their helmets differ; they come up out of black water, so nobody sees their feet. The great shield and the one who stands on it are of old
bronze. The cloth of the banner is one sheet that waves; the broken sun on it goes with the cloth. Eyes, nose guards and glints are placed by the pixel."""
import math

from handdrawn.echo.drawing import hose
from handdrawn.scorpion import drawing as glass
from handdrawn.sentinel.drawing import spot
from lib.pen import Canvas, Part, compose, flat
from lib.plate import Frame, along, cross, dot, look, ring, step, turned, unit

from .palette import DARK, PAL
from .skeleton import DEPTH, DISC, FLY, HOIST, PLACES, STAFF, clamp, near

W, H, CX, GY = 192, 176, 96, 140                    # the cell, its middle and the ground row under it
TAU = math.tau
SIDE = {1: 'right', -1: 'left'}


def canvas():
    return Canvas(W, H, CX, GY)


class Eye(glass.Eye):
    dark = DARK
    fans = 0                                        # how far his crest is turned, or from the side it is only a stick
    streams = 1                                     # the cloth of the banner: to our right (1) or our left (-1), away from his face
    deep = dict(zip('gfedcblkjirqpn98743', 'fedcbbkjihqpnm87632'))

    def dyed(self, x, y, k, hem):
        """The cloth of the banner at a place of it (from the middle of its sun), k: how much light falls there, 0 to 3."""
        em = sun(x, y)
        return 'yyzz'[min(3, k + (em > 1))] if em else ('hiij' if hem else '1234')[k]

    def lay(self, part, seen, paint):
        if part != 'flood':                         # only what is over the water
            seen = {q: s for q, s in seen.items() if (q[1] + .5 + DEPTH * s.near) / (1 + DEPTH * DEPTH) > .4}
        super().lay(part, seen, paint)


def loft(e, f, rings, snap=None, caps=True, hard=False, placed=None, inside=False):
    return look(e.v, f, rings, DEPTH, spot(e.v, f.o) if snap is None else snap, hard=hard, caps=caps, placed=placed, inside=inside)


def rod(e, a, b, rows, snap, front=(1, 0, 0), n=12, hard=False):
    d = math.dist(a, b)
    return loft(e, along(a, b, front), turned(*((t * d, r) for t, r in rows), n=n), snap, hard=hard)


def ball(e, q, big, snap, n=14):
    return loft(e, Frame(q), turned(*((big * math.sin(math.radians(a)), max(.3, big * math.cos(math.radians(a)))) for a in (-80, -50, -20, 20, 50, 80)), n=n), snap)


# ---- what they are made of
def iron(s, dim=0, at=(.04, .42, .74, .92)):
    return 'abcde'[clamp(step(s.light, *at) - dim, 0, 4)]


def wine(s, dim=0, at=(-.1, .34, .7, .93)):
    return 'hijkl'[clamp(step(s.light, *at) - dim, 0, 4)]


def bronze(s, dim=0, at=(-.05, .36, .68, .9)):
    return 'mnpqr'[clamp(step(s.light, *at) - dim, 0, 4)]


# ---- the flood
def flood(e, pose):
    """Black water, that comes with them; round everybody who stands in it there is a ring of foam."""
    if pose.out <= 0:
        return
    flow, big = TAU * pose.flow, pose.out

    def reach(a):
        return big * (32.6 + 1.5 * math.sin(3 * a + flow) + 1.1 * math.sin(5 * a - flow + 1) + .7 * math.sin(7 * a + 2 * flow))
    n = 64
    rings = [[(k * reach(TAU * i / n) * math.cos(TAU * i / n), k * reach(TAU * i / n) * math.sin(TAU * i / n), z) for i in range(n)] for k, z in ((1, 0), (.02, .1))]
    feet = [pose.man(i) for i in range(len(PLACES)) if i not in pose.gone]

    def paint(s):
        x, y = s.p[0], s.p[1]
        r, a = math.hypot(x, y), math.atan2(y, x)
        d = reach(a) - r
        if d < 1.7:
            return '8' if math.sin(4 * a - flow) > -.3 else '7'
        if d < 3.4:
            return '6'
        for m in feet:
            g, k = math.hypot(x - m.at[0], y - m.at[1]), math.sin(3 * math.atan2(y - m.at[1], x - m.at[0]) + flow + 2 * m.kind)
            if m.sunk < 32 and 6.4 < g < 8.2 and k > -.6:
                return '8' if k > .1 else '7'
            if m.sunk < 32 and 9.8 < g < 11 and k < 0:
                return '7'
        w = math.sin(x * .22 + y * .5 + 2 * math.sin(y * .16 + flow)) + .5 * math.sin(y * .9 - flow)
        return '7' if w > 1.36 else '6' if w > .8 else '5'
    e.lay('flood', loft(e, Frame(), rings, (0, 0), caps=False, hard=True), paint)


# ---- the crowd
SKIRT = ((-3, 6.6), (3, 6.2), (9.6, 5.2))
TRUNK = [ring(t, a, b, c, n=16) for t, a, b, c in ((8.4, 4.9, 4.7, 5.6), (12.4, 5.5, 5.1, 6.5), (17, 5.2, 4.9, 6.9), (20.6, 3.4, 3.4, 4.6))]
HELMS = [turned((-1.4, 5.3), (-.8, 5.7), (1.2, 5.5), (4, 4.2), (6.6, 2), (8.8, .4), n=16),                         # a cone, with a guard for the nose
         turned((-.9, 8), (-.2, 8.3), (.6, 5.6), (3, 5.1), (5.4, 3.2), (6.6, .6), n=20),                           # a kettle
         turned((-2.2, 5.7), (0, 5.9), (3, 5.2), (5.4, 3.4), (6.6, .6), n=16),                                     # a pot
         turned((-1.2, 5.4), (0, 5.8), (3, 5), (5.4, 3), (6.2, 1.2), (8.6, 1.5), (9.6, .4), n=16)]                 # and one with a knob
BUCKLER = turned((0, 8.4), (.9, 8.6), (1.7, 7.8), (2.5, 4.2), (2.8, 2.8), (4.2, 1.9), (4.8, .3), n=22)
SPEAR = 45.0


def man(e, m, ground=None, name='man', snap=None, gold=False):
    """One of them. name: his part (a man is one part; his shield and his spear are parts of their own, or their edges are lost in him)."""
    f = m.frame(ground)
    snap = spot(e.v, f.o) if snap is None else snap
    lies = abs(m.pitch) > 40 or abs(m.roll) > 40
    lay = e.lay
    wet = 0 if lies else 2.6
    lay(name, loft(e, f, turned(*SKIRT, n=16), snap), lambda s: '5' if s.cap or s.t < m.sunk + wet + 1.2 * math.sin(s.a / 19) else 'a' if (s.a + 360) % 30 < 9 else 'abbc'[step(s.light, .1, .5, .86)])
    lay(name, loft(e, f, TRUNK, snap), lambda s: 'a' if 8.4 < s.t < 9.8 else iron(s))
    for side in (1, -1):
        lay(name, loft(e, f.turned((0, side * 6.4, 17.6), roll=side * 24), turned((-3, 2.6), (-1.6, 3.6), (.8, 3.5), (2.6, 2.2), (3.4, .4), n=12), snap), lambda s: 'e' if s.t < -1.7 and s.light > .2 else iron(s))
    h = f.turned((.5, 0, 24.6), pitch=-.5 * m.pitch if not lies else -.12 * m.pitch, yaw=m.sway)
    lay(name, ball(e, h(0, 0, -.6), 4.7, snap), lambda s: 'a' if s.n[1] < .5 else 'b')

    def helm(s):
        if m.kind != 1 and abs(s.a) < 62 and s.t < -.2 and s.p[0] > 0:
            return None
        if s.cap == -1:
            return 'a'
        rim = s.t < (.1 if m.kind == 1 else -.6)
        return 'bcdef'[clamp(step(s.light, -.2, .2, .56, .84), 0, 4)] if rim else iron(s, 0, (-.06, .3, .66, .88))
    lay(name, loft(e, h, HELMS[m.kind], snap), helm)
    if m.kind in (0, 3):                            # the guard of his nose, and mail over his nape
        lay(name, rod(e, h(5.5, 0, .4), h(5.4, 0, -3.8), ((0, .8), (1, .8)), snap, n=6), lambda s: 'd' if s.light > .2 else 'c')
    if m.kind != 1:
        lay(name, loft(e, h, [ring(t, a, b, c, n=16) for t, a, b, c in ((-5.4, 1, 5.6, 5.2), (-1, 1, 5.4, 5.3))], snap, caps=False), lambda s: None if abs(s.a) < 66 else 'ab'[s.light > .3] if (round(s.t) + round(s.a / 24)) % 2 else 'b')
    eyes(e, m, h, name, snap)
    if m.shield is None:
        return
    shield = f.turned((5.6 * math.cos(math.radians(m.shield)) - 1, -(3.4 + 5.2 * math.sin(math.radians(m.shield))), 12.6))                               # on his left arm, over him and whoever is there
    face = f.way(math.cos(math.radians(m.shield)), -math.sin(math.radians(m.shield)), .14)
    b = along(shield.o, tuple(p + q for p, q in zip(shield.o, face)), f.u)
    lay(f'{name} shield', loft(e, b, BUCKLER, snap), buckler)
    limb(e, m, f, name, snap, lay)


def buckler(s):
    """Wine red, with an iron rim; and on it, too, half a sun: its rays."""
    if s.cap == -1:
        r = math.hypot(s.p[0], s.p[1])
        return 'n' if 6.4 < r < 7.4 else 't' if abs(s.p[0]) < 1 or r > 7.4 else 's'
    if s.t < 1.5:
        return 'bcde'[step(s.light, -.2, .2, .6)]
    if s.t > 2.6:
        return 'cdef'[step(s.light, 0, .4, .8)]
    ray = (s.a + 360) % 45
    lit = step(s.light, .06, .5, .86)
    return 'hiij'[lit] if 14 < ray < 31 and s.t < 2.45 else 'ijjk'[lit]


def limb(e, m, f, name, snap, lay):
    """His right arm, and what it holds."""
    a = f(-.2, 6.6, 18)
    if m.arm == 'none':
        return
    if m.arm == 'up':
        w = m.hold
        hint = f.way(-.2, 1, 0)
    elif m.arm == 'spear':
        w, hint = f(2.6, 9.4, 13.4 + m.reach), f.way(-.6, .8, -.6)
    elif m.arm == 'flail':
        w, hint = f(3 + m.reach, 10.4, 29), f.way(-.2, 1, 0)
    else:
        w, hint = f(3.4 + m.reach, 8.2, 18.4), f.way(-.9, .6, -.2)
    mid = tuple((p + q) / 2 for p, q in zip(a, w))
    far = math.dist(a, w)
    bend = math.sqrt(max(0, 9.2 ** 2 - (far / 2) ** 2)) * .8
    el = tuple(p + bend * q for p, q in zip(mid, unit(hint)))
    lay(name, rod(e, a, el, ((-.1, 2.3), (.5, 2.4), (1.05, 2)), snap), lambda s: iron(s, 1))
    lay(name, rod(e, el, w, ((-.1, 2), (.3, 2.4), (.9, 1.8)), snap), lambda s: iron(s))
    if m.arm not in ('up', 'flail'):
        way = f.way(.05, .02, 1) if m.arm == 'spear' else f.way(1, -.05, -.05)
        back = 14 if m.arm == 'spear' else 13
        foot = tuple(p - back * q for p, q in zip(w, way))
        tip = tuple(p + (SPEAR - back) * q for p, q in zip(w, way))
        spear(e, foot, tip, f'{name} spear', snap, lay)
    lay(f'{name} hand', ball(e, w, 2.3, snap), lambda s: iron(s, 0, (-.2, .2, .56, .84)))


def spear(e, foot, tip, part, snap, lay):
    n = math.dist(foot, tip)
    lay(part, rod(e, foot, tip, ((0, .9), ((n - 7) / n, .9)), snap, n=6), lambda s: 'u' if s.light > .3 else 't')
    way = unit(tuple(q - p for p, q in zip(foot, tip)))
    a = tuple(q - 7.4 * w for q, w in zip(tip, way))
    lay(part, rod(e, a, tip, ((0, .9), (.2, 1.9), (.45, 1.7), (1, .2)), snap, n=6), lambda s: 'g' if s.light > .5 else 'f' if s.light > 0 else 'd')


EYES = {'lit': ('EF', 'F'), 'wide': ('FF', 'F'), 'shut': ('DD', 'D')}


def eyes(e, m, h, name, snap):
    if m.eye == 'out':
        return
    for side in (1, -1):
        facing = dot(h.way(.94, side * .34, 0), unit((-e.v.s, e.v.c, DEPTH)))
        if facing < .12:
            continue
        q = h(4.6, side * 2.3, -2.2)
        if q[2] < 1:
            continue
        x, z = e.v.at(*q)
        x, z = x + snap[0], z + snap[1]
        rows = EYES.get(m.eye, EYES['lit'])[0 if facing > .62 else 1]
        out = 1 if e.v.at(*h.way(0, side, 0))[0] > 0 else -1
        for i, ch in enumerate(rows):
            k = near(x - .5) + (i if out < 0 else -i), near(z - .5)
            it = e.at.get(k)
            if it and it[2] == name and it[0] <= e.depth(q) + 3.4:
                e.at[k] = it[0], ch, name, True


# ---- the great shield
PLATE = ((-2.4, 11), (-1, 16.4), (0, DISC - .4), (1, DISC), (2.2, DISC - .2), (2.4, DISC - 2), (3.2, 7), (3.4, 5), (4.2, 3.6), (4.6, .4))


def great(e, pose):
    d = pose.disc()
    snap = e.disc_snap = spot(e.v, d.o)

    def paint(s):
        r, a = math.hypot(s.p[0], s.p[1]), math.degrees(math.atan2(s.p[1], s.p[0]))
        if s.t < -.6 and not s.cap or s.cap == -1:
            return 't' if r % 5 < 1 else 's'
        if s.t < 2.3:
            return bronze(s, 0, (-.3, .12, .5, .8))
        if s.t >= 3.3:
            return bronze(s)
        ray = (a + 360) % 30
        lit = 'npq'[step(s.light, .3, .62)]
        return 'n' if r > DISC - 3 else {'n': 'p', 'p': 'q', 'q': 'r'}[lit] if (ray < 2.4 + 60 / max(4, r) or ray > 27.6 - 60 / max(4, r)) and 7 < r < DISC - 3.4 else lit
    e.lay('shield', loft(e, d, turned(*PLATE, n=36), snap), paint)


# ---- the captain
CUIRASS = [ring(t, a, b, c, n=18) for t, a, b, c in ((-1.4, 4.8, 4.6, 5.2), (.4, 5, 4.7, 5.4), (4.4, 6, 5.2, 6.4), (8.4, 5.8, 5.2, 6.7), (10.6, 3.8, 3.8, 4.2))]
HELM = [ring(t, a, b, c, n=24) for t, a, b, c in ((-6.4, 4.4, 5.6, 5.4), (-4, 5.8, 6.2, 6.2), (-1.4, 6.6, 6.8, 6.8), (1.4, 7.2, 7.3, 7), (4.2, 6.5, 6.8, 6.2), (6.6, 4.2, 4.6, 4), (8, .8, .9, .8))]
BROW = [ring(t, a, b, c, n=24) for t, a, b, c in ((.4, 7.6, 7.2, 7.2), (1.2, 8.2, 7.7, 7.6), (2.2, 8, 7.7, 7.5), (3, 7, 7, 6.8))]


def captain(e, pose):
    h, c = pose.hips(), pose.chest()
    snap = e.cap_snap = spot(e.v, h.o)
    for side in (1, -1):
        a, k, w = pose.leg(side)
        name = 'legs'
        e.lay(name, rod(e, a, k, ((-.1, 2.5), (1.05, 2.2)), snap), lambda s: iron(s, 1))
        e.lay(name, rod(e, k, w, ((-.1, 2.3), (.6, 2.2), (1.2, 1.9)), snap), lambda s: bronze(s))
        toe = tuple(p + q for p, q in zip(w, h.way(2.2, side * .9, -.9)))
        e.lay(name, ball(e, toe, 2.2, snap), lambda s: bronze(s, 1))
    e.lay('body', loft(e, c, turned((-4.6, 6.2), (-1, 5.2), n=20), snap), lambda s: 'm' if s.cap else 'nntt'[step(s.light, 0, .4, .8)] if (s.a + 367) % 36 > 9 else 's')

    def chest(s):
        if s.t < .4:
            return 'ijk'[step(s.light, .1, .6)]      # a sash
        if s.p[0] > 0 and s.t > 3 and abs(abs(s.p[1]) - 1.5 - .3 * (s.t - 3)) < .55:
            return 'p' if s.light > .3 else 'n'      # two straps
        return iron(s, 0, (0, .36, .7, .92))
    e.lay('body', loft(e, c, CUIRASS, snap), chest)
    for side in (1, -1):
        g = c.turned((0, side * 6.7, 8.8), roll=side * 26)
        e.lay('body', loft(e, g, turned((-3.4, 3), (-2, 4), (.6, 3.9), (2.8, 2.4), (3.8, .4), n=14), snap), lambda s: 'r' if s.t < -2 and s.light > .3 else bronze(s))
    for side in (1, -1):
        a, el, w = pose.arm(side)
        name = f'{SIDE[side]} arm'
        e.lay(name, rod(e, a, el, ((-.1, 2.3), (1.05, 2.1)), snap), lambda s: iron(s, 0))
        e.lay(name, rod(e, el, w, ((-.1, 2.1), (.35, 2.6), (.9, 2)), snap), lambda s: bronze(s) if s.t > 1.6 else 'n')
        e.lay(f'{SIDE[side]} hand', ball(e, w, 2.6, snap), lambda s: iron(s, 0, (-.5, 0, .4, .8)))


def helm(e, pose):
    f = pose.head()
    if pose.heap:                                   # it comes down on the heap, and lies there on its side
        k, st, h = pose.heap, pose.stands(), pose.hips()
        f = Frame(st.o, h.f, h.r, h.u).turned((2 + 2.4 * k, 1.6 * k, 21.4 - 11.2 * k), 14 * k, 16 * k, 18 * k)
    snap = e.head_snap = spot(e.v, f.o)
    if pose.askew:
        f = f.turned((0, 0, 0), yaw=pose.askew)

    def paint(s):
        if s.cap:
            return 'a'
        a, t = abs(s.a), s.t
        if t < 1.4 and a < 68 + 3 * math.sin((t + 6) * .8):                                   # open in front: in there it is dark,
            return None
        if t < 1.4 and a < 81 + 3 * math.sin((t + 6) * .8):
            return 'r' if s.light > .1 else 'q'
        if t < -2.4 and a > 112:                    # and over his nape there are scales
            return 'np'[(round(t) + round(s.a / 18)) % 2]
        if t < 0 and 100 < a < 107:                   # (the cheek plates hang on a hinge)
            return 'n'
        return bronze(s, 0, (-.04, .3, .64, .86))
    e.lay('head', loft(e, f, [ring(t, a, b, c, n=18) for t, a, b, c in ((-6, 3.4, 4, 3.6), (-3.6, 5.2, 5, 5), (0, 5.8, 5.6, 5.8), (3, 5.4, 5, 5.4))], snap), lambda s: 'a' if s.light < .55 or s.t > -1.6 else 'b')
    e.lay('head', loft(e, f, HELM, snap), paint)
    e.lay('head', loft(e, f, BROW, snap, caps=False), lambda s: None if abs(s.a) > 74 or s.t < .4 + .03 * max(0, abs(s.a) - 8) else 'pqr'[step(s.light, -.1, .3)] if s.t < 2.2 else 'r' if s.light > .2 else 'p')
    glare(e, pose, f, snap)
    crest(e, pose, f, snap)


GLARE = {'lit': (('.F', 'FG', 'EF'), ('F', 'G', 'E')), 'mad': (('.G', 'GF', 'F.'), ('G', 'F')), 'wide': (('FG', 'GG', 'FG'), ('F', 'G', 'F')), 'shut': (('DD',), ('D',)), 'dizzy': (('F.F', '.F.', 'F.F'), ('F', 'D', 'F')), 'sad': (('F.', 'GF', 'FE'), ('F', 'E'))}          # from his temple to his nose


def glare(e, pose, f, snap):
    """His eyes: two embers in the dark of his helmet."""
    if pose.eye == 'out':
        return
    for side in (1, -1):
        facing = dot(f.way(.95, side * .3, 0), unit((-e.v.s, e.v.c, DEPTH)))
        if facing < .12:
            continue
        q = f(5.4 - 1.3 * e.v.aside(*f.f[:2]), side * 2.7, -1.7)
        x, z = e.v.at(*q)
        x, z = x + snap[0], z + snap[1]
        rows = GLARE[pose.eye][0 if facing > .5 else 1]
        if e.v.at(*f.way(0, side, 0))[0] > 0:       # (the first of each row is the one at his temple)
            rows = [r[::-1] for r in rows]
        wide = len(rows[0])
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                k = near(x - wide / 2) + i, near(z + len(rows) / 2) - 1 - j
                it = e.at.get(k)
                if ch != '.' and it and it[2] == 'head' and it[1] in 'ab':
                    e.at[k] = it[0], ch, 'head', True


def crest(e, pose, g, snap):
    """A brush of horsehair, across his helmet from ear to ear, so that he looks as tall as he would like to be; and a tail of it down his back."""
    f = g.turned((0, 0, 0), yaw=e.fans)
    n, rows = 15, []
    beat = TAU * pose.flow
    for i in range(n):
        a = math.radians(-78 + 156 * i / (n - 1))
        rows.append(a)
    rings, placed = [], []
    for j, (r0, thick) in enumerate(((6.6, 1.5), (9.4, 1.9), (12.2, 2), (13.6, 1.3))):
        line, back = [], []
        for a in rows:
            r = r0 + (.5 * math.sin(5 * a + beat) if j > 1 else 0) - (1.4 * abs(math.sin(a)) ** 3 if j > 1 else 0)
            bow = -1.2 * (j / 3) ** 2
            line.append(f(-.6 + thick + bow, r * math.sin(a), .6 + r * math.cos(a) * .94))
            back.append(f(-.6 - thick + bow, r * math.sin(a), .6 + r * math.cos(a) * .94))
        placed.append(line + back[::-1])
        rings.append([(1, math.degrees(a), j / 3) for a in rows] + [(-1, math.degrees(a), j / 3) for a in rows[::-1]])

    def hair(s):
        k = step(s.light, -.2, .3, .7, .92)
        if s.t < .16:
            return 'p' if s.light > .1 else 'n'
        if (s.p[1] + 400) % 17 < 5.4:
            k -= 1
        if s.t > .8:
            k += 1
        return 'hijkl'[clamp(k, 0, 4)]
    e.lay('crest', loft(e, f, rings, snap, placed=placed), hair)
    top = f(-3.4, 0, 9.4)
    then = pose.past(1.6, lambda p: p.head()(-3.4, 0, 9.4))
    lag = tuple(clamp(p - q, -5, 5) for p, q in zip(then, top))
    pts = []
    for i in range(7):
        k = i / 6
        q = f(-3.6 - 5.4 * math.sin(math.pi * .62 * k) - .6 * k, 1.1 * k * math.sin(beat + 2 * k), 9.6 - 13.4 * k ** 1.3)
        pts.append(tuple(a + b * k for a, b in zip(q, lag)))
    e.lay('crest', hose(e, pts, [2, 2.4, 2.5, 2.3, 1.9, 1.3, .5], f.r, snap, n=10), lambda s: 'hijkl'[clamp(step(s.light, -.2, .3, .7, .95) - (abs(s.a) % 60 < 14), 0, 4)])


# ---- his cloak: over the rim of the shield, or behind him on the floor
def cloak(e, pose):
    c, st, h = pose.chest(), pose.stands(), pose.hips()
    on = not pose.root
    beat = TAU * pose.flow
    top = c(-4.6, 0, 9.6)
    then = pose.past(1.5, lambda p: p.chest()(-4.6, 0, 9.6))
    lag = tuple(clamp(p - q, -6, 6) for p, q in zip(then, top))
    g = h
    base = st(0, 0, 0)
    rim = -DISC - 1.6
    f0 = dot(tuple(p - q for p, q in zip(top, base)), g.f)
    drop = top[2] - base[2]
    long = pose.long
    across, down = 14, 14

    def path(t):
        """(how far behind him, how high over what he stands on) at t of its length."""
        s = t * long
        if on:                                      # down to the rim, and over it
            run = f0 - rim
            slope = math.hypot(run, drop - 1.2)
            if s < slope:
                k = s / slope
                return f0 - run * k, drop - (drop - 1.2) * k - 2.6 * math.sin(math.pi * k) * (1 if k < .6 else .8)
            return rim - .6 - .12 * (s - slope), 1.2 - (s - slope)
        slope = drop + 1.2
        if s < slope:
            k = s / slope
            return f0 - 3.4 * k * k - .8 * k, drop - (drop - .8) * k
        return f0 - 4.2 - (s - slope), .8

    def place(u, t, thick):
        b, z = path(t)
        fold = math.sin(TAU * 1.5 * u + .8 + .5 * math.sin(beat))
        wide = 5.6 + 7.4 * t ** .7
        ripple = (.9 + (1.3 * t)) * fold * (.4 + t) + .9 * t * math.sin(beat - 5 * t + 2 * u)
        q = tuple(base[k] + g.f[k] * (b - (ripple if z < drop * .9 else 0) * .6 - thick) + g.r[k] * u * wide for k in range(3))
        return tuple(q[k] + lag[k] * min(1, 1.3 * t) for k in range(2)) + (max(.7 if not on else -99, q[2] + z + lag[2] * t * .5 + (.5 * ripple if not on and z < 2 else 0)),)
    us, ts = [-1 + 2 * i / across for i in range(across + 1)], [j / down for j in range(down + 1)]
    rings = [[(0, u, t) for u in us] + [(1, u, t) for u in us[::-1]] for t in ts]
    placed = [[place(u, t, 0) for u in us] + [place(u, t, .9) for u in us[::-1]] for t in ts]

    def paint(s):
        u, t = s.p[1], s.p[2]
        end = 1 - .1 * abs(((u * 2.6 + 9.3) % 1) * 2 - 1) - .05 * math.sin(7 * u + 1)
        if t > end:
            return None
        fold = math.sin(TAU * 1.5 * u + .8 + .5 * math.sin(beat))                             # (as in place)
        k = step(s.light * .7 + .34 * math.sin(TAU * 1.5 * u + 2.2 + .5 * math.sin(beat)) * (.3 + t), -.16, .16, .44, .84)
        if s.p[0] < .5:
            return 'hhi'[min(2, k)]
        if t < .1:
            return 'ijk'[min(2, k)]
        return 'hhij'[min(3, k)] if t > end - .05 else 'h' if fold < -.94 and t > .3 else 'hijkl'[k]
    e.lay('cloak', loft(e, Frame(), rings[::-1], e.cap_snap, caps=False, placed=placed[::-1]), paint)


# ---- the banner
def sun(x, y):
    """A sun, broken in two: its right half has slipped."""
    cut = .34 * y + .5 * math.sin(y * 1.7)
    if abs(x - cut) < .62:
        return None
    if x > cut:
        x, y = x - .5, y + 1.7
    d, a = math.hypot(x, y), math.degrees(math.atan2(y, x))
    if d < 4.5:
        return 2 if d < 3 and x < cut else 1
    ray = (a + 22.5 + 360) % 45 - 22.5
    n = round(a / 45) % 8
    return 1 if 5.6 < d < (10 if n % 2 == 0 else 8.4) and abs(ray) * d < 46 - 2.4 * (d - 5.6) else None


def banner(e, pose):
    foot, tip, way = pose.pole_ends()
    snap = spot(e.v, pose.arm(1)[2]) if not pose.staff else spot(e.v, foot)
    n = STAFF
    e.lay('staff', rod(e, foot, tuple(p + (n - 8) * q for p, q in zip(foot, way)), ((0, 1.15), (1, 1.15)), snap, n=8), lambda s: 'stu'[step(s.light, -.1, .5)])
    a = tuple(p + (n - 9) * q for p, q in zip(foot, way))
    e.lay('staff', rod(e, a, tip, ((0, 1.2), (.08, 2.2), (.16, 1.2), (.3, 2.6), (.5, 2.2), (1, .2)), snap, n=8), lambda s: bronze(s, 0, (-.2, .1, .5, .8)))
    cloth(e, pose, snap)


def cloth(e, pose, snap):
    v, flow = e.v, TAU * pose.flow
    foot, tip, way = pose.pole_ends()
    across, to_us = (v.c, v.s, 0), (-v.s, v.c, 0)
    if isinstance(pose.wind, tuple):
        blows, much = pose.ground().way(*unit(pose.wind)), 1.0
    else:
        blows, much = unit(tuple(e.streams * .95 * p + .3 * q for p, q in zip(across, to_us))), pose.wind
    d = dot(blows, way)
    flat_ = tuple(p - d * q for p, q in zip(blows, way))
    blows = unit(flat_) if dot(flat_, flat_) > .02 else across
    side = unit(cross(blows, way))
    us, vs = [i / 16 for i in range(17)], [i / 9 for i in range(10)]
    at = STAFF - 10.4

    def root(p, w):
        a, _, y = p.pole_ends()
        return tuple(q + (at - HOIST * w) * r for q, r in zip(a, y))

    def place(u, w, thick):
        q0 = root(pose, w)
        then = pose.past(2.4 * u, lambda p: root(p, w))
        lag = [p - q for p, q in zip(then, q0)]
        far = math.sqrt(dot(lag, lag))
        if far > 16 * u + .01:
            lag = [p * 16 * u / far for p in lag]
        s = u * FLY
        phi = math.radians(clamp(8 + 14 * u + 64 * pose.slack * min(1, 1.6 * u + .3), 0, 88))
        wave = math.sin(TAU * 1.15 * u - flow + .9 * w)
        amp = (3.4 * u ** .8 + .3) * much
        rise = 1.5 * u * math.sin(TAU * .9 * u - flow + 1.2)
        q = tuple(q0[k] + blows[k] * s * math.cos(phi) + side[k] * (amp * wave + thick) + lag[k] * min(1, 1.25 * u) for k in range(3))
        return q[0], q[1], max(.8, q[2] - s * math.sin(phi) + rise)
    rings = [[(0, w, u) for w in vs] + [(1, w, u) for w in vs[::-1]] for u in us]
    placed = [[place(u, w, 0) for w in vs] + [place(u, w, .8) for w in vs[::-1]] for u in us]

    def paint(s):
        w, u = s.p[1], s.p[2]
        end = 1 - .24 * max(0.0, 1 - abs(2 * w - 1)) ** 1.3 - .05 * abs(((w * 4.3 + 9.2) % 1) * 2 - 1)
        if u > end:
            return None
        k = step(s.light, -.24, .2, .64)
        return e.dyed((u - .44) * FLY, (.5 - w) * HOIST, k, u > end - .07)
    e.lay('cloth', loft(e, Frame(), rings[::-1], snap, caps=False, placed=placed[::-1]), paint)


def heap(e, pose):
    """What is left of him: he wasn't in there any more. His cloak has come down over his armour, and his helmet lies on it. k: 0 to 1, so far it has fallen in."""
    k, st, h = pose.heap, pose.stands(), pose.hips()
    snap = e.cap_snap = e.head_snap = spot(e.v, st.o)
    high, wide = 15 - 8.6 * k, 7 + 5.4 * k
    f = Frame(st.o, h.f, h.r, h.u)

    def out(a, t):
        return wide * (1 + .1 * math.sin(3 * a + 1) + .07 * math.sin(7 * a)) * (1.06 - .9 * t ** 2.2)
    n = 30
    rings = [[(high * t, out(math.tau * i / n, t) * math.cos(math.tau * i / n) - 1, out(math.tau * i / n, t) * math.sin(math.tau * i / n)) for i in range(n)] for t in (0, .16, .4, .66, .86, 1)]
    placed = [[f(b - 1.5, r, z) for z, b, r in row] for row in rings]

    def paint(s):
        a = math.radians(s.a)
        fold = math.sin(6 * a + 1.4 * math.sin(2 * a) + 3 * s.t / high)
        return 'hijkl'[clamp(step(s.light * .72 + .3 * fold, -.1, .2, .5, .86), 0, 4)]
    e.lay('cloak', loft(e, f, rings, snap, placed=placed), paint)
    for side in (1, -1):                            # a glove, and a shin
        e.lay('body', ball(e, f(4.6 + 5 * k, side * (6 + 4.4 * k), 1.8), 2.4, snap), lambda s: iron(s, 0, (-.4, .1, .5, .85)))
    e.lay('body', rod(e, f(7, -3, 1.8), f(13, -5.4, 1.8), ((0, 2.1), (1, 1.8)), snap), lambda s: bronze(s))


LEAST = (4, 'edcba'), (4, 'lkjih'), (4, 'rqpnm'), (4, '4321'), (4, '98765')                            # so many pixels a patch has at the least, of these


def layers(draw, pose):
    return compose([p for p in draw(pose) if p], DARK, least=LEAST)


def ink(draw, pose):
    return flat(layers(draw, pose), PAL)
