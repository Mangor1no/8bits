"""The Forge Titan, that Kara's spirit lets fall out of the sky for the Artificer: a small Forge Warden, built by the same dwarves. A stove of black iron on two short legs, a fire behind the grate of its belly, domes for
shoulders, a chimney on each side of its back, a hammer for a right hand and a fist like an anvil for a left one, both on pistons. It has no head: Lio stands where that would be, at two levers, in his own clothes and
with his own hair, so it comes in two halves, what is behind him and what is in front.

It writes sprites/summons/forge-titan.png, all its drawings trimmed and packed, and where each one is in fx/arts.json (`titan`). From art/src: python3 -m handdrawn.titan [picture.png [zoom [action ...]]]"""
import copy
import json
import math
import sys
from concurrent.futures import ProcessPoolExecutor

from PIL import Image

from handdrawn.doubt.drawing import ball, hose, loft, rod
from handdrawn.forge import DIRS, OUT, Thing, cog, composed, fire
from handdrawn.lio.artificer import LEVERS
from handdrawn.lio.drawing import Eye, layers
from handdrawn.lio.gear import brass, iron
from handdrawn.lio.palette import DARK, PAL
from handdrawn.lio.sheets import exact
from handdrawn.lio.skeleton import DEPTH, K, VIEWS, View, clamp, mix
from handdrawn.sentinel.skeleton import joint
from lib.pen import Canvas, flat
from lib.plate import Frame, along, ring, turned, unit
from lib.tables import compact

W, H, CX, GY = 208, 176, 104, 128                    # what it is drawn on
HIP, RIM = 15.0, 27.0                                # how high its hips are; in its trunk's frame, how high its rim is
FLOOR = RIM - 11.5 * K                               # and what Lio stands on: the rim is at his waist
SHOULDER, UPPER, LOWER = (-1.0, 21.0, 19.5), 13.5, 13.0
THIGH, SHIN = 7.2, 7.0


class Titan(Thing):
    """at: how far its hips are from where it stands (ahead, to its right, up); turn: its trunk turns to its right; tip: bows forward; roll: leans to its right. rf, lf: its feet (ahead, right, up, toes up). rh, lh: its wrists
    (ahead, right, up), and rw, lw: the way the hammer and the fist point; rx, lx: how far their pistons have shot out. glow: how hot its fire is; door: how far its grate is open. hot: how hot its iron has got (0 to 3).
    air: how high it is off the ground. drives: which of Lio's drawings stands in it (LEVERS says where his hands are, and the levers go through them; -1: he isn't in it). wheel: where the wheel on its back is. seen: {view: what is otherwise there}"""

    def __init__(self, at=(0, 0, 0), turn=0.0, tip=0.0, roll=0.0, rf=(1.5, 8.6, 0, 0), lf=(1.5, -8.6, 0, 0), rh=(8.0, 27.0, 12.0), lh=(8.0, -27.0, 12.0), rw=(.35, .1, -1), lw=(.35, -.1, -1), rx=0.0, lx=0.0, glow=.5, door=0.0, hot=0.0,
                 air=0.0, drives=0, wheel=0.0, seen=None):
        self.__dict__.update({k: v for k, v in locals().items() if k != 'self'})

    def trunk(self):
        f, r, z = self.at
        return Frame((f, r, HIP + z + self.air)).turned(yaw=self.turn, pitch=self.tip, roll=self.roll)

    def seat(self):
        """Where Lio stands in it."""
        return self.trunk()(-1.0, 0, FLOOR)


HEAT = ['¡¬¯¨', '°°±²', '°±²³', '±²³N']              # black iron, and what a fire that is too big makes of it


def eye(name):
    e = Eye(Canvas(W, H, CX, GY), View(VIEWS[name]))
    e.k = 1.0                                        # (its measures are pixels; Lio's are his own: K)
    return e


def shaded(ramp, *at):
    return lambda s, more=0.0: ramp[sum(s.light + more > t for t in at)]


def titan(name, p):
    e = eye(name)
    if p.seen and name in p.seen:
        p = copy.copy(p)
        p.__dict__.update(p.seen[name])
    ramp = HEAT[int(clamp(p.hot, 0, 3))]
    black = shaded(ramp, .16, .66, .97)
    gold = brass if p.hot < 1.5 else shaded('±²³', -.15, .45)
    lit = lambda s, more=0.0: '<>^'[sum(s.light + more > t for t in (-.1, .5))] if p.hot < 1.5 else gold(s)
    b = p.trunk()
    snap = e.spot(b.o)
    air = p.air

    # its legs: short, and feet like flat-irons
    for side, foot in (('right', p.rf), ('left', p.lf)):
        k = 1 if side == 'right' else -1
        f, r, z, up = foot
        g = Frame((f, r, z + air)).turned(pitch=-up)
        hip, ankle = b(0, k * 7.4, 1.5), g(-1.5, 0, 4.4)
        far = math.dist(hip, ankle)                   # (they are on pistons too: they get longer before a foot comes off)
        knee, ankle = joint(hip, ankle, THIGH, max(SHIN, far - THIGH + .4), unit(b.way(1, k * .35, .1)))
        shin = math.dist(knee, ankle)
        s0 = e.spot(knee)
        e.lay(f'{side} thigh', rod(e, hip, knee, ((0, 4.6), (1, 4.2)), s0, n=14), black)
        e.lay(f'{side} shin', rod(e, knee, ankle, ((0, 4.0), (.55, 4.8), (1, 5.0)), s0, n=16), lambda s: ramp[0] if s.cap else lit(s) if .76 * shin < s.t < .97 * shin else black(s))
        e.lay(f'{side} knee', ball(e, knee, 4.1, s0, n=14), lambda s: lit(s, .1))
        s1 = e.spot(g.o)
        shoe = Frame(g.o, g.u, tuple(-q for q in g.r), g.f)
        rows = [ring(t, a, .2, c, n=20, square=.55) for t, a, c in ((-6.0, 3.6, 4.0), (-5.0, 4.8, 5.4), (0, 5.2, 5.8), (5.0, 4.2, 6.0), (7.6, 3.0, 5.4), (8.6, 1.6, 4.2))]
        e.lay(f'{side} foot', loft(e, shoe, rows, s1), lambda s: lit(s, -.25) if s.t > 6.9 else black(s, .05))

    # its trunk: a stove
    e.lay('waist', loft(e, b, turned((-2.5, 9.5, 8.5, 10.5), (3.5, 10.5, 9.5, 12.5), n=28), snap), lambda s: black(s, -.25))
    wide = 1 + .25 * p.door

    def stove(s):
        a, t = s.a, s.t
        if t < 3.2:
            return lit(s, -.1) if t > 1.4 else black(s, -.1)                                       # a hoop round its foot
        if t > 22.6:
            return black(s, .1)
        up, tall = t - 5.0, 13.0 + 2.0 * p.door
        arch = lambda grown: up > -grown and abs(a) < (33 * wide + 3.4 * grown) * math.sqrt(max(0, 1 - (max(0, up - 5.5) / (tall - 5.5 + grown)) ** 2))         # the grate: an arch
        if arch(0):
            if p.door < .6 and any(abs(a - q) < 2.9 for q in (-22, -7.4, 7.4, 22)):
                return 'o'
            if p.door > .55:
                d = math.hypot(a / (33 * wide), (up - 6.5) / (tall * .56))
                return fire(1.26 - (1.06 + .1 * math.sin(a * .16 + p.wheel) + .08 * math.sin(up * 1.3 - p.wheel * 2)) * d ** 1.7)
            lick = 2.4 * math.sin(a * .21 + p.wheel) + 1.2 * math.sin(a * .47 + 2 * p.wheel)                                                                    # (tongues of it, higher and lower)
            return fire(p.glow + .3 - .062 * max(0, up - 1 - lick * (1 - p.door)) * (1 - .75 * p.door) - .003 * abs(a) * (1 - p.door))
        if arch(2.3):
            return lit(s, .1)
        if abs(t - 21.4) < .6 and (a + 180) % 24 < 5:                                             # its plates are riveted
            return ramp[3] if s.light > .1 else ramp[2]
        if abs(abs(a) - 72) < 2.4 or abs(abs(a) - 128) < 2.4:
            return ramp[0]
        return black(s)
    e.lay('stove', loft(e, b, turned((0, 11.0, 10.4, 13.0), (1.4, 13.2, 12.6, 15.6), (3.2, 13.6, 13.0, 16.2), (9, 15.6, 14.4, 18.8), (16, 16.0, 14.6, 19.6), (21, 14.8, 13.8, 18.4), (24.5, 13.4, 12.6, 16.6), n=44), snap), stove)

    # the hole in it, in which he stands: its floor is dark, its rim is brass
    e.lay('well', loft(e, b, turned((22.0, 11.0, 10.5, 13.5), (RIM, 11.4, 10.8, 14.0), n=36), snap, caps=False, inside=True), lambda s: 'o' if s.t < 25 else '¡')
    rim = [b((11.9 if math.cos(a) > 0 else 11.3) * math.cos(a), 14.6 * math.sin(a), RIM - .4) for a in (math.radians(15 * i) for i in range(25))]
    e.lay('rim', hose(e, rim, [(1.9, 1.9)] * 25, b.way(0, 0, 1), snap, n=10), lit)

    # its levers
    seat = p.seat()
    for k, hand in zip((1, -1), LEVERS.get(p.drives, (None, None))):
        foot = b(5.0, k * 5.8, 20)
        way = unit(tuple(s + K * h - o for s, h, o in zip(seat, hand, foot))) if hand else b.way(.5, k * .1, 1)
        top = tuple(o + 13.2 * v for o, v in zip(foot, way))
        e.lay('levers', rod(e, foot, top, ((0, .8), (1, .8)), snap, n=8), lambda s: '¯' if s.light > .2 else '¬')
        e.lay('knobs', ball(e, top, 1.75, snap, n=10), lambda s: '^' if s.light > .6 else '>' if s.light > .0 else '<')

    # its chimneys, and the wheel on its back
    for k, side in ((1, 'right'), (-1, 'left')):
        top = b(-14.2, k * 14.6, 37)
        e.lay(f'{side} chimney', rod(e, b(-11.4, k * 11.6, 14), top, ((0, 4.2), (.70, 3.7), (.72, 4.9), (.94, 5.1), (1, 4.5)), snap, n=18),
              lambda s: (('o', '°', '±', '²')[int(clamp(p.glow * 3.6 - math.hypot(s.p[0], s.p[1]) * .35 + .4, 0, 3.99))] if math.hypot(s.p[0], s.p[1]) < 3.6 else ramp[1]) if s.cap > 0 else lit(s) if 7.5 < s.t < 9.8 else black(s))
    back = Frame(b(-13.6, 0, 11.5), b.way(0, 0, 1), b.way(0, 1, 0), b.way(-1, 0, 0))
    cog(e, back, 5.4, 7.4, 8, p.wheel, 0, 2.2, snap, 'wheel', lambda s: (ramp[1] if math.hypot(s.p[0], s.p[1]) < 2.2 else '>' if math.hypot(s.p[0], s.p[1]) < 4.4 else '^') if s.cap > 0 else '<')

    # its arms
    for side, w, way, x in (('right', p.rh, p.rw, p.rx), ('left', p.lh, p.lw, p.lx)):
        k = 1 if side == 'right' else -1
        w = (w[0], w[1], w[2] + air)
        sh = b(SHOULDER[0], k * SHOULDER[1], SHOULDER[2])
        el, w = joint(sh, w, UPPER, LOWER, unit(b.way(-.75, k * .75, -.35)))
        s0 = e.spot(sh)
        dome = Frame(sh).turned(yaw=p.turn, pitch=p.tip, roll=p.roll + k * 24)

        def plates(s):
            if s.t < -2.6:
                return lit(s)
            return ramp[0] if abs(s.t - 1.5) < .55 or abs(s.t - 4.9) < .5 else black(s, .05)
        e.lay(f'{side} dome', loft(e, dome, turned((-4.4, 8.2, 8.2, 7.2), (-2.6, 9.4, 9.4, 8.4), (1.4, 9.4, 9.4, 8.4), (1.9, 8.8, 8.8, 7.8), (4.8, 7.2, 7.2, 6.4), (5.3, 6.4, 6.4, 5.6), (7.4, 3.6, 3.6, 3.0), (8.0, .4, .4, .4), n=28), s0), plates)
        e.lay(f'{side} upper', rod(e, sh, el, ((0, 3.6), (1, 3.6)), s0, n=14), lambda s: ramp[0] if int(s.t / 1.7) % 2 else black(s, .1))          # (a hose of iron rings)
        s1 = e.spot(el)
        fore = unit(tuple(q - o for o, q in zip(el, w)))
        end = tuple(q + x * v for q, v in zip(w, unit(way)))
        e.lay(f'{side} fore', rod(e, el, w, ((-.12, 3.4), (0, 4.8), (.6, 5.6), (.62, 6.4), (.86, 6.4), (.88, 5.6), (1, 5.4)), s1, n=20), lambda s: lit(s) if .62 * LOWER < s.t < .87 * LOWER else black(s))
        if x > .5:
            e.lay(f'{side} piston', rod(e, w, end, ((0, 3.0), (.5, 3.0), (.52, 2.2), (1, 2.2)), s1, n=12), lambda s: '¨' if s.light > .2 else '¯' if s.light > -.3 else '¬')
        s2 = e.spot(end)
        g = along(end, tuple(q + v for q, v in zip(end, unit(way))), b.way(1, 0, 0) if abs(way[2]) > .7 else (0, 0, 1))
        if side == 'right':                         # the hammer
            def head(s):
                q = math.hypot(s.p[0], s.p[1])
                if s.cap > 0:                       # its face: bright where it strikes
                    return ramp[1] if q > 7.4 else ramp[3] if q > 5.6 else ramp[2] if q > 2.2 else ramp[1]
                return lit(s) if 1.0 < s.t < 3.4 or 10.6 < s.t < 13.0 else black(s, .06)
            e.lay('hammer', loft(e, g, turned((-1.8, 4.2), (-.6, 4.6), (0, 8.4), (1.0, 9.2), (3.4, 9.2), (3.8, 8.2), (10.2, 8.2), (10.6, 9.2), (13.0, 9.2), (14.0, 8.2), n=30), s2), head)
        else:                                       # the fist: four fingers shut, and a thumb across them

            def fingers(s):
                a, t = s.p[1], s.t
                if t > 5.4 and (s.cap > 0 or abs(s.p[0]) > 4 or t > 9.6):
                    if any(abs(a - q) < .55 for q in (-3.3, 0, 3.3)):
                        return ramp[0]
                return ramp[0] if abs(t - 5.0) < .5 else black(s, .1 if t > 5 else 0)
            rows = [ring(t, a, a, c, n=28, square=.6) for t, a, c in ((-1.4, 3.6, 3.8), (0, 5.4, 5.8), (4.6, 5.8, 6.4), (5.4, 6.4, 7.0), (10.4, 6.4, 7.0), (12.4, 5.0, 5.8))]
            e.lay('fist', loft(e, g, rows, s2), fingers)
            e.lay('thumb', hose(e, [g(3.5, -k * 6.4, 2.2), g(6.6, -k * 5.0, 6.0), g(7.0, -k * .5, 7.6)], [(2.1, 2.1), (2.3, 2.3), (1.9, 1.9)], g.way(1, 0, 0), s2, n=10), lambda s: black(s, .12))
    return [q for q in composed(e) if q], e


# ---- its two halves
def halves(name, p):
    """(what is behind him, what is before him) as pictures, and where he stands in it."""
    seen = {}

    def draw(q):
        parts, seen['e'] = titan(name, q)
        return parts
    im = flat(layers(draw, p, DARK), PAL)
    e, v = seen['e'], View(VIEWS[name])
    if p.seen and name in p.seen:
        p = copy.copy(p)
        p.__dict__.update(p.seen[name])
    f, r, z = p.seat()
    b = p.trunk()
    to = -v.s, v.c, 0                                # the way to us, over the ground
    ways = [sum(a * q for a, q in zip(to, w)) for w in (b.f, b.r)]
    lean = {5: 5.0, 2: 2.0, 3: 2.0}.get(p.drives, 0.0)

    def before(q, near, part):
        """How far this place of it is before him, seen from there. What belongs to its trunk stands round him as he stands in it, however far it bows; its arms are where they are."""
        x, y = q[0] + .5, q[1] + .5
        up = (y + DEPTH * near) / (1 + DEPTH * DEPTH)
        far = (DEPTH * y - near) / (1 + DEPTH * DEPTH)
        ahead, aside = x * v.c + far * v.s, x * v.s - far * v.c
        if any(w in part for w in ('fore', 'hammer', 'fist', 'thumb', 'piston', 'upper')):
            return (ahead - f - lean) * to[0] + (aside - r) * to[1]
        d = ahead - b.o[0], aside - b.o[1], up - b.o[2]
        return (sum(i * j for i, j in zip(d, b.f)) + 1.5) * ways[0] + sum(i * j for i, j in zip(d, b.r)) * ways[1]
    near = {q: before(q, s[0], s[2]) for q, s in e.at.items()}
    back, front = im.copy(), im.copy()
    bp, fp, px = back.load(), front.load(), im.load()
    for y in range(H):
        for x in range(W):
            if not px[x, y][3]:
                continue
            q = (x - CX, GY - 1 - y)
            d = near.get(q)
            if d is None:                           # (a line round it goes with what it is the line of)
                d = max((near[o] for o in ((q[0] + i, q[1] + j) for i in (-1, 0, 1) for j in (-1, 0, 1)) if o in near), default=-1)
            (bp if d > 0 else fp)[x, y] = (0, 0, 0, 0)
    x, y = v.at(f, r, z)
    return back, front, (round(x), round(-y))


# ---- how it moves: it is heavy. Whatever it does begins with its weight going the other way, and ends with that weight catching up.
def swing(a, b, k):
    return tuple(mix(p, q, k) for p, q in zip(a, b))


def mirrored(p):
    """The same with its other hand (its hammer stays on its right arm, whatever it does)."""
    q = Titan(**{k: v for k, v in vars(p).items()})
    side = lambda t: (t[0], -t[1], *t[2:])
    q.at, q.turn, q.roll = side(p.at), -p.turn, -p.roll
    q.rf, q.lf, q.rh, q.lh, q.rw, q.lw = side(p.lf), side(p.rf), side(p.lh), side(p.rh), side(p.lw), side(p.rw)
    q.rx, q.lx = p.lx, p.rx
    q.drives = {2: 3, 3: 2}.get(p.drives, p.drives)
    q.seen = {{'side': 'side-left'}.get(view, view): {{'rh': 'lh', 'rw': 'lw'}.get(k, k): side(v) if k in ('rh', 'rw') else -v if k == 'turn' else v for k, v in what.items()} for view, what in p.seen.items()} if p.seen else None
    return q


REST = Titan()
STRIDE = 22.0                                        # how far a foot goes back while it stands


def idle():
    out = []
    for i in range(6):
        a = math.tau * i / 6
        z, late = .7 * math.sin(a), .7 * math.sin(a - 1.0)
        out.append(Titan(at=(0, 0, z), tip=1.2 * math.sin(a - .4), rh=(8 + .5 * late, 27.4 + .4 * late, 12.4 + late), lh=(8 + .5 * late, -27.4 - .4 * late, 12.4 + late), glow=.42 + .16 * (math.sin(a) + 1) / 2, wheel=7.5 * i, drives=int(i in (2, 3))))
    return out


def walk():
    """Eight drawings, two steps: the foot that stands goes back as fast as it goes forward."""
    def foot(u, k):
        u %= 1
        if u < .5:
            return STRIDE / 2 - STRIDE * 2 * u, k * 8.4, 0, 0
        q = (u - .5) * 2
        s = q * q * (3 - 2 * q)
        return STRIDE * (s - .5), k * 8.8, 5.2 * math.sin(math.pi * q), mix(-24, 16, q)
    out = []
    for i in range(8):
        u = i / 8
        r, l = foot(u, 1), foot(u + .5, -1)
        a = math.tau * u
        over = math.cos(a - .9)                      # whose foot stands: its weight is over that one
        drop = abs(math.cos(a - .35))                # it comes down hard on each
        arm = math.cos(a - .5)
        out.append(Titan(at=(1.0, 1.6 * over, 1.0 - 2.4 * drop ** 3), turn=9 * arm, tip=7 + 2 * drop, roll=4.2 * over, rf=r, lf=l, rh=(7 - 9 * arm, 26.5, 13 + 2.5 * abs(arm)), lh=(7 + 9 * arm, -26.5, 13 + 2.5 * abs(arm)),
                         rw=(.3 - .35 * arm, .05, -1), lw=(.3 + .35 * arm, -.05, -1), glow=.5 + .15 * drop, wheel=11.25 * i, drives=2 if arm > .5 else 3 if arm < -.5 else 0))
    return out


def punch():
    """Its hammer: back, back, and out it goes, on a piston. The piston clicks home again."""
    guard = dict(lh=(12, -20, 19), lw=(.6, .1, .8))
    aside = [None, None, (15, 28, 27), (30, 25, 29), (32, 24.5, 29), (28, 25, 28), (22, 25.5, 22), None]        # (from behind, its body would hide it)
    got = [
        Titan(at=(-2, 0, -1.2), turn=20, tip=1, rh=(-5, 27, 18), rw=(.95, 0, -.1), glow=.7, drives=3, rf=(-4, 9.4, 0, 0), lf=(4, -8, 0, 0), **guard),
        Titan(at=(-4.4, 0, -2.6), turn=33, tip=-3, rh=(-12, 24, 20), rw=(1, 0, -.02), glow=.95, drives=3, rf=(-6, 10, 0, 0), lf=(5, -8, 1.5, 14), **guard),
        Titan(at=(3, 0, -1.6), turn=-10, tip=8, rh=(17, 20, 20), rw=(1, -.04, -.08), rx=9, glow=1, drives=2, rf=(-7, 9, 0, 0), lf=(9, -8, 0, 0), lh=(2, -26, 17), lw=(.5, 0, .2)),
        Titan(at=(6, -1, -2.8), turn=-30, tip=12, rh=(33, 9, 17.5), rw=(1, -.05, -.12), rx=15, glow=1, drives=2, rf=(-8, 9, 0, -18), lf=(10, -8, 0, 0), lh=(-9, -27, 17), lw=(.2, 0, -.6)),
        Titan(at=(7, -1.4, -3.2), turn=-35, tip=15, rh=(35, 7.5, 16.5), rw=(1, -.06, -.13), rx=18, glow=.85, drives=2, rf=(-8, 9, 0, -26), lf=(10, -8, 0, 0), lh=(-12, -27, 19), lw=(.1, 0, -.5)),
        Titan(at=(5, -1, -2.0), turn=-27, tip=10, rh=(31, 11, 17.5), rw=(1, -.05, -.1), rx=10, glow=.7, drives=2, rf=(-6, 9, 0, -10), lf=(9, -8, 0, 0), lh=(-6, -27, 16), lw=(.2, 0, -.7)),
        Titan(at=(2, 0, -.6), turn=-14, tip=5, rh=(24, 17, 16), rw=(.9, 0, -.3), rx=4, glow=.6, drives=0, rf=(-2, 8.8, 0, 0), lf=(5, -8.2, 0, 0), lh=(3, -27, 14), lw=(.3, 0, -.9)),
        Titan(at=(.4, 0, .5), turn=-4, tip=1, rh=(13, 25, 13), rw=(.5, .05, -.9), glow=.5, drives=0, rf=(.5, 8.6, 0, 0), lf=(2.5, -8.6, 0, 0))]
    for p, rh in zip(got, aside):
        p.seen = {'up': dict(rh=rh, turn=p.turn * .6, rw=(1, .1, .06)), 'side': dict(turn=p.turn * .4)} if rh else None                    # (and from the side its chimney would come round before his face)
    return got


def slam():
    """Both: up over his head, off its feet, and down through the floor."""
    both = lambda f, r, z, way, **kw: dict(rh=(f, r, z), lh=(f, -r, z), rw=way, lw=(way[0], -way[1], way[2]), **kw)
    return [
        Titan(at=(-1, 0, -4.2), tip=15, glow=.7, drives=4, **both(-6, 26, 10, (-.6, .1, -.8))),
        Titan(at=(-1.5, 0, 1.0), tip=-8, glow=.9, drives=4, **both(19, 27, 32, (.55, .15, 1))),
        Titan(at=(-3, 0, 2.0), tip=-17, air=6, glow=1, drives=4, rf=(-3, 8, 0, -30), lf=(-3, -8, 0, -30), **both(-14, 27, 38, (-.62, .12, .8))),
        Titan(at=(3, 0, 0), tip=12, air=4, glow=1, drives=5, rf=(0, 9, 0, 10), lf=(0, -9, 0, 10), **both(27, 15, 29, (.9, -.05, -.25))),
        Titan(at=(5, 0, -5.6), tip=36, glow=1, door=.25, drives=5, rf=(-5, 11, 0, -12), lf=(-5, -11, 0, -12), **both(27, 10.5, 14.5, (.42, 0, -1))),
        Titan(at=(4.4, 0, -3.8), tip=30, glow=.9, door=.15, drives=5, rf=(-4, 11, 0, 0), lf=(-4, -11, 0, 0), **both(26, 11.5, 16, (.4, 0, -1))),
        Titan(at=(2, 0, -2.0), tip=16, glow=.7, drives=0, rf=(-1, 9.6, 0, 0), lf=(-1, -9.6, 0, 0), **both(19, 18, 14, (.35, .05, -1))),
        Titan(at=(.4, 0, .6), tip=2, glow=.55, drives=0, **both(11, 25, 13, (.35, .1, -1)))]


def breath():
    """0, 1: it draws breath, its grate opens. 2 to 5, over and over: all of its fire comes out. 6, 7: the grate falls shut."""
    out = [
        Titan(at=(-2.4, 0, -.6), tip=-9, glow=.35, door=.25, drives=7, rh=(-1, 29, 15), lh=(-1, -29, 15), rw=(-.2, .3, -1), lw=(-.2, -.3, -1), rf=(-1, 10, 0, 0), lf=(-1, -10, 0, 0)),
        Titan(at=(-4.0, 0, .8), tip=-15, glow=.7, door=.7, drives=7, rh=(-5, 30, 19), lh=(-5, -30, 19), rw=(-.4, .4, -.9), lw=(-.4, -.4, -.9), rf=(-2, 10.6, 0, 0), lf=(-2, -10.6, 0, 0))]
    for i in range(4):
        s = (1, -.6, .4, -1)[i]
        out.append(Titan(at=(3.4 + .5 * s, .4 * (-1) ** i, -3.0), tip=9 + 1.2 * s, glow=1, door=1, drives=7 if i % 2 else 5, rh=(12 + .6 * s, 28, 9), lh=(12 - .6 * s, -28, 9), rw=(.5, .15, -1), lw=(.5, -.15, -1), rf=(-5, 11, 0, 0), lf=(-5, -11, 0, 0), wheel=22.5 * i))
    return out + [
        Titan(at=(1, 0, -1.6), tip=5, glow=.6, door=.35, drives=0, rh=(10, 27.5, 11), lh=(10, -27.5, 11), rf=(-2, 9.6, 0, 0), lf=(-2, -9.6, 0, 0)),
        Titan(at=(-.4, 0, .4), tip=-2, glow=.3, drives=1)]


def hop():
    """0: it sinks; 1: fire from under its feet; 2: up there; 3: down; 4: it lands; 5: it stands up."""
    arms = lambda f, r, z, a, b: dict(rh=(f, r, z), lh=(f, -r, z), rw=(a, .15, b), lw=(a, -.15, b))
    return [
        Titan(at=(-1, 0, -6), tip=12, glow=.9, drives=4, **arms(-8, 27, 11, -.6, -.8)),
        Titan(at=(2, 0, 1.6), tip=17, air=9, glow=1, drives=6, rf=(-6, 7.6, 0, -38), lf=(-5, -7.6, 0, -38), **arms(-9, 25, 14, -.7, -.7)),
        Titan(at=(2, 0, 0), tip=13, air=17, glow=1, drives=6, rf=(-3, 8, 1, -26), lf=(1, -8, 2, -20), **arms(-7, 28, 17, -.6, -.7)),
        Titan(at=(0, 0, 0), tip=2, air=9, glow=.8, drives=6, rf=(5, 8.6, 0, 14), lf=(4, -8.6, 0, 14), **arms(4, 29, 27, .2, .4)),
        Titan(at=(1, 0, -7), tip=18, glow=.95, drives=5, rf=(2, 11, 0, 0), lf=(1, -11, 0, 0), **arms(15, 26, 14, .3, -1)),
        Titan(at=(.6, 0, -1.6), tip=6, glow=.6, drives=0, rf=(1.6, 9.4, 0, 0), lf=(1.4, -9.4, 0, 0), **arms(11, 27, 13, .35, -1))]


def drop():
    """It falls out of the sky (0, 1, with nobody in it), and goes down on one fist (2, 3). 4: it gets up; 5: its fire takes, and he shoots up out of the hole; 6: it stands."""
    return [
        Titan(at=(0, 0, 1), tip=-8, glow=.25, drives=-1, rf=(5, 9, 3, 20), lf=(-3, -9, 5, -20), rh=(2, 24, 40), lh=(4, -28, 31), rw=(0, -.2, 1), lw=(0, -.3, 1)),
        Titan(at=(0, 0, 1), tip=-5, roll=2, glow=.35, drives=-1, rf=(5, 9, 4, 16), lf=(-3, -9, 3, -14), rh=(-1, 23, 41), lh=(1, -28, 33), rw=(-.2, -.2, 1), lw=(-.1, -.3, 1)),
        Titan(at=(3, 0, -7.6), turn=-14, tip=30, glow=.3, drives=-1, rf=(-7, 11, 0, -10), lf=(7, -10.5, 0, 0), rh=(24, 13, 14.5), lh=(-8, -29, 20), rw=(.2, 0, -1), lw=(-.6, -.3, .1)),
        Titan(at=(3, 0, -8.2), turn=-16, tip=33, glow=.15, drives=-1, rf=(-7, 11, 0, -10), lf=(7, -10.5, 0, 0), rh=(24, 13, 14), lh=(-6, -30, 14), rw=(.2, 0, -1), lw=(-.4, -.3, -.6)),
        Titan(at=(1.6, 0, -4.4), turn=-8, tip=17, glow=.35, drives=8, rf=(-4, 10, 0, 0), lf=(5, -9.4, 0, 0), rh=(17, 20, 14), lh=(2, -28, 13)),
        Titan(at=(-1.6, 0, 1.6), tip=-11, glow=1, door=.35, drives=8, rf=(0, 9.4, 0, 0), lf=(0, -9.4, 0, 0), rh=(9, 30, 27), lh=(9, -30, 27), rw=(.2, .1, 1), lw=(.2, -.1, 1)),
        Titan(at=(0, 0, -.6), tip=3, glow=.7, drives=0, rh=(9, 27, 13), lh=(9, -27, 13))]


def spent():
    """Its fire goes out: a jolt, its knees give, its arms fall, and it sits there."""
    return [
        Titan(at=(-1.6, 0, 1.2), tip=-9, roll=2, glow=.9, door=.3, drives=6, rh=(3, 28, 18), lh=(3, -28, 18)),
        Titan(at=(0, .6, -3.4), tip=6, roll=-3, glow=.35, drives=9, rh=(10, 27, 12), lh=(10, -27, 11), rf=(2, 9.6, 0, 0), lf=(2, -9.6, 0, 0)),
        Titan(at=(1, 0, -7.4), tip=16, roll=2, glow=.2, drives=-1, rh=(15, 26, 14), lh=(15, -26, 14), rf=(3, 11, 0, 0), lf=(3, -11, 0, 0)),
        Titan(at=(1.4, 0, -8.6), tip=21, glow=.05, drives=-1, rh=(17, 25, 14), lh=(17, -25, 13.5), rf=(3, 11.4, 0, 0), lf=(3, -11.4, 0, 0))]


def bursts():
    """Too much fire: its iron goes red, and white, and it shakes."""
    return [Titan(at=(.6 * s, .9 * s, z), tip=t, roll=2.4 * s, glow=1, door=d, hot=h, drives=q, rh=(8, 29, 14 + 2 * k), lh=(8, -29, 16 - 2 * k), rf=(2, 9.6, 0, 0), lf=(2, -9.6, 0, 0), wheel=22 * k)
            for k, (s, z, t, d, h, q) in enumerate(((1, .6, -6, .4, 1, 6), (-1, 1.4, -9, .7, 1.6, 9), (1, 2.0, -11, .9, 2, -1), (-1, 3.0, -13, 1, 3, -1)))]


POSES = {'drop': (12, drop()), 'idle': (7, idle()), 'walk': (9, walk()), 'punch': (18, punch()), 'left': (18, [mirrored(p) for p in punch()]), 'slam': (16, slam()), 'breath': (12, breath()), 'hop': (16, hop()), 'spent': (12, spent()), 'bursts': (12, bursts())}


def ash(im, k, name):
    """Its husk, k of the way burnt away (0 to 1): from the top down, and where it burns it glows."""
    out, px = im.copy(), im.load()
    op, seed = out.load(), sum(map(ord, name))
    spot = lambda i, j: (math.sin(i * 127.1 + j * 311.7 + seed) * 43758.5453) % 1

    def cloud(x, y):
        i, j = math.floor(x), math.floor(y)
        u, v = (q * q * (3 - 2 * q) for q in (x - i, y - j))
        return mix(mix(spot(i, j), spot(i + 1, j), u), mix(spot(i, j + 1), spot(i + 1, j + 1), u), v)
    l, t, r, b = im.getbbox()
    glow = [PAL[c] for c in 'N³²±°']
    for y in range(t, b):
        for x in range(l, r):
            if px[x, y][3]:
                left = .62 * cloud(x / 5.5, y / 5.5) + .14 * cloud(x / 2.2, y / 2.2) + .5 * (y - t) / (b - t) - 1.34 * k + .02
                if left < 0:
                    op[x, y] = (0, 0, 0, 0)
                elif left < .2:
                    op[x, y] = (*glow[int(left / .04)][:3], 255)
    return out


def one(job):
    action, i, d = job
    b, f, seat = halves(DIRS[d], POSES[action][1][i])
    return b.tobytes(), f.tobytes(), seat, chimneys(DIRS[d], POSES[action][1][i])


def chimneys(name, p):
    """Where the mouths of its two chimneys are in the picture, from where it stands: they smoke."""
    if p.seen and name in p.seen:
        p = copy.copy(p)
        p.__dict__.update(p.seen[name])
    v = View(VIEWS[name])
    return [round(q) * s for k in (1, -1) for q, s in zip(v.at(*p.trunk()(-14.2, k * 14.6, 38)), (1, -1))]


def drawn(actions=None):
    todo = [(a, i, d) for a in actions or POSES for i in range(len(POSES[a][1])) for d in DIRS]
    with ProcessPoolExecutor() as ex:
        return {j: (Image.frombytes('RGBA', (W, H), b), Image.frombytes('RGBA', (W, H), f), *more) for j, (b, f, *more) in zip(todo, ex.map(one, todo, chunksize=2))}


SHEET, BURNS = 2048, 6                               # how wide its sheet is; in how many drawings its husk burns away


def packed(pictures):
    """All of them on one sheet, shelf by shelf, the high ones first. -> the sheet, {picture: where it is}"""
    order, at, x, y, high = sorted(range(len(pictures)), key=lambda k: (-pictures[k].height, -pictures[k].width)), {}, 0, 0, 0
    for k in order:
        w, h = pictures[k].size
        if x + w > SHEET:
            x, y, high = 0, y + high + 1, 0
        at[k] = x, y
        x, high = x + w + 1, max(high, h)
    sheet = Image.new('RGBA', (SHEET, y + high))
    for k, q in at.items():
        sheet.paste(pictures[k], q)
    return sheet, at


def write(got):
    """What `at` says of a drawing: of what is behind him and of what is before him where that is on the sheet (x, y, w, h) and where it goes (from where it stands), then where Lio stands in it, and its two chimneys."""
    last = len(POSES['spent'][1]) - 1
    for d in DIRS:                                   # its husk: nobody is in it any more
        husk = Image.alpha_composite(*got['spent', last, d][:2])
        for i in range(BURNS):
            got['burns', i, d] = Image.new('RGBA', (W, H)), ash(husk, (i + 1) / (BURNS + 1), d), *got['spent', last, d][2:]
    acts = {**{a: (fps, [p.drives for p in ps]) for a, (fps, ps) in POSES.items()}, 'burns': (12, [-1] * BURNS)}
    pictures, where = [], {}
    for key, (back, front, *_) in got.items():
        for half, im in enumerate((back, front)):
            box = im.getbbox()
            if box:
                where[key, half] = len(pictures), box[0] - CX, box[1] - GY
                pictures.append(im.crop(box))
    sheet, at = packed(pictures)

    def record(key):
        out = []
        for half in (0, 1):
            k, dx, dy = where.get((key, half), (None, 0, 0))
            out += [*at[k], *pictures[k].size, dx, dy] if k is not None else [0] * 6
        return out + [*got[key][2], *got[key][3]]
    exact(sheet).save(OUT / 'summons/forge-titan.png', optimize=True, transparency=0)
    book = OUT / 'fx/arts.json'
    data = json.loads(book.read_text())
    data['titan'] = {'title': 'Forge Titan', 'sheet': '../summons/forge-titan.png', 'actions': {a: {'fps': fps, 'drives': who, 'at': {d: [record((a, i, d)) for i in range(len(who))] for d in DIRS}} for a, (fps, who) in acts.items()}}
    book.write_text(compact(data))
    print('forge-titan', sheet.size, len(pictures), 'pictures')


if __name__ == '__main__':
    if len(sys.argv) > 1:
        want = {a.partition(':')[0]: [int(i) for i in a.partition(':')[2].split(',')] if ':' in a else None for a in sys.argv[3:] or POSES}          # (picture.png 3 idle:0 punch:1,3)
        for a, only in want.items():
            if only:
                POSES[a] = POSES[a][0], [POSES[a][1][i] for i in only]
        got, zoom = drawn(list(want)), int(sys.argv[2]) if len(sys.argv) > 2 else 3
        per = [(a, i) for a in want for i in range(len(POSES[a][1]))]
        l, t, r, b = 36, 20, 172, 152
        sheet = Image.new('RGBA', ((r - l) * len(DIRS), (b - t) * len(per)), (86, 118, 74, 255))
        for row, (a, i) in enumerate(per):
            for c, d in enumerate(DIRS):
                for half in got[a, i, d][:2]:
                    sheet.alpha_composite(half.crop((l, t, r, b)), (c * (r - l), row * (b - t)))
        sheet.convert('RGB').resize((sheet.width * zoom, sheet.height * zoom), Image.NEAREST).save(sys.argv[1])
        print(sys.argv[1], sheet.size, zoom)
    else:
        write(drawn())
