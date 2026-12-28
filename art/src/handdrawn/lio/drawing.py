"""How Lio is drawn: solids laid out once (lib/plate.py), at the size he has in the game, and seen from all eight sides; at each place one sees what is nearest there (Eye). His face is placed pixel by pixel
(heads.py), and so is what is brightest on him. The lines round and between his parts are pen.compose's."""
import copy
import math

from PIL import Image, ImageChops

from handdrawn.doubt.drawing import Eye as Base
from handdrawn.doubt.drawing import _level, ball, hose, loft, rod, tones
from lib.pen import Canvas, compose, flat, pinholes
from lib.plate import Frame, dot, ring, step, turned, unit

from . import heads
from .outfits import SKIRTS
from .palette import DARK, FAR, PAL
from .skeleton import DEPTH, K, clamp, mix, near

W, H, CX, GY = 128, 112, 64, 78                     # what he is drawn on: more than his cell on the sheets, so that no blade is cut off
TAU = math.tau
SIDE = {1: 'right', -1: 'left'}


def canvas():
    return Canvas(W, H, CX, GY)


class Eye(Base):
    dark, deep, k = DARK, FAR, K
    wears, hair, face, bow = 'wick', 'short', 'male', False


TUNIC = tones('abcde', -.3, .06, .5, .87)
SKIN = tones('jklm', -.1, .22, .82)
WOOL = tones('tuvwx', -.45, -.04, .42, .84)
NAVY = tones('GHIJK', -.3, .1, .52, .86)
MOSS = tones('7890', -.42, .2, .76)
LEATHER = tones('CDEF', -.1, .4, .8)
BOOT = tones('yzAB', -.5, .1, .66)                             # (legs this short are all edge: any darker they are one blot with their line)
GOLD = tones('fgh', .1, .72)
FUR = tones('ÀÁÂÃ', -.2, .16, .74)
IRON = tones('ÈÉÊË', -.02, .38, .8)
SASH = tones('ÌÍÎ', .1, .7)

# ---- his body: a tunic with a belt, and its skirt
CHEST = [ring(t, a, b, c, n=20) for t, a, b, c in ((-1.8, 3.2, 3.0, 3.7), (.8, 3.2, 3.0, 3.6), (3.2, 3.5, 3.3, 4.0), (5.4, 3.3, 3.2, 4.0), (6.9, 2.4, 2.4, 3.0), (7.8, 1.5, 1.5, 1.9))]
SKIRT = {k: [ring(t, a, b, c, n=26) for t, a, b, c in rows] for k, rows in SKIRTS.items()}
SIX = 'ÒÓÔÕÖØ'


def jag(a, wide):
    """0 to 1 and back again, once in so many degrees: a ragged edge."""
    return abs(((a / wide) % 1) * 2 - 1)


def chest(e):
    """What is on his chest at each rank."""
    def belt(s):
        return 'Ï' if abs(s.a) < 17 else SASH(s)

    def paint(s):
        a, t = abs(s.a), s.t
        if -.7 < t < .75 and e.wears != 'spark':
            return belt(s)
        if e.wears == 'coat' and a < 9 + t:
            return SIX[int(t * 1.1 + 6) % 6] if a < 6 + t else 'b'
        if e.wears == 'torch' and t > .75:                                                     # a leather breastplate, with rivets; Ù is a seam of it
            if a < 5 or 74 < a < 84 or abs(t - 3.0) < .4 and a < 74:
                return 'Ù'
            return 'h' if 24 < a < 42 and (abs(t - 1.8) < .4 or abs(t - 4.4) < .4) else LEATHER(s, .1)
        if (e.wears == 'wick' or e.bow) and abs(s.p[1] + (t - 4.6) * (-.8 if e.bow else .8)) < .62 and t > .7:         # the strap of his satchel, from his left shoulder to his right hip; that of a quiver goes the other way
            return 'D' if s.light < .62 else 'E'
        return TUNIC(s, .2 if e.wears == 'blaze' and (jag(s.a, 44) > .5) == (jag(t, 3.2) > .5) else 0.0)          # (quilted)
    return paint


def hem(e):
    """And below his belt."""
    def paint(s):
        a, t = abs(s.a), s.t
        fold = .2 * math.sin(math.radians(s.a) * 6)
        if e.wears == 'spark':                      # a woven poncho: a point before him and one behind, and a band of cream in zigzags
            edge = -3.2 + 2.0 * min(1, abs(math.sin(math.radians(s.a))) ** 1.5)
            if t < edge:
                return None
            up = t - edge
            if abs(up - 1.5 - 1.0 * jag(s.a, 36)) < .5:
                return FUR(s, .1)
            return 'a' if up < .5 else TUNIC(s, .5 * fold)
        if e.wears == 'flame' and t < -1.1 + .5 * jag(s.a, 40):
            return FUR(s, .1)
        if e.wears == 'blaze':
            return FUR(s, .3 * jag(s.a, 24)) if t < -2.7 + .8 * jag(s.a, 24) else TUNIC(s, fold + (.2 if (jag(s.a, 44) > .5) == (jag(t, 3.2) > .5) else 0))
        if e.wears == 'coat':
            open_ = 7 - 5.0 * t                     # it falls open in front
            if a < open_:
                return None
            if dot(s.n, (0, 0, 1)) < -.2:
                return 'b'
            if t < -4.1 or a < open_ + 9:
                return SIX[int(s.a / 24 + 25) % 6] if t < -4.1 else 'g'
            return TUNIC(s, fold)
        return 'a' if t < -1.9 else TUNIC(s, fold)
    return paint


def body(e, pose):
    c, h = pose.chest(), pose.hips()
    snap = e.hip_snap = e.spot(h.o)
    e.chest_snap = e.spot(c.o)
    e.lay('body', loft(e, c, CHEST, e.chest_snap, caps=False), chest(e))
    g = Frame(h.o, *_level(h, .5)) if not pose.lies else h
    lag = pose.lag(1.4, lambda p: p.hips().o, 2.4)
    legs = [pose.leg(s)[1] for s in (1, -1)]
    rings = SKIRT.get(e.wears, SKIRT['wick'])
    long = -rings[0][0][2]

    def swung(p):
        q = g(*p)
        k = clamp(-p[2] / long, 0, 1)
        out = [q[i] + lag[i] * k * (.6 + .16 * long) for i in range(3)]
        if long > 4:
            out[0] -= .5 * pose.flap * k * max(0, -p[0] / 5)
        for knee in legs:                           # a knee that comes up lifts it
            d = knee[0] - h.o[0]
            if d > 1.6 and p[0] > 0:
                out[0] += .3 * (d - 1.6) * k
                out[2] += .3 * (d - 1.6) * k
        return tuple(out)
    e.lay('skirt', loft(e, g, rings, snap, placed=[[swung(p) for p in r] for r in rings], caps=False, inside=True), hem(e))
    if pose.kit == 'bow':
        quiver(e, pose)
    elif e.wears != 'coat':
        pouch(e, pose, h, snap)
    light(e, pose, h, snap)


def pouch(e, pose, h, snap):
    """His satchel, at his right hip and a little behind it."""
    lag = pose.lag(1.8, lambda p: p.hips().o, 1.6)
    if 'satchel' not in pose.gone:
        q = h(-2.6, 3.5, -.6)
        f = Frame(tuple(a + b for a, b in zip(q, lag)), *_level(h, .4))
        e.lay('satchel', loft(e, f.turned(yaw=130), [ring(t, a, a, b, n=12, square=.7) for t, a, b in ((-1.9, 1.2, 1.7), (-1.6, 1.5, 2.0), (1.4, 1.5, 2.0), (1.8, 1.1, 1.7))], snap),
              lambda s: 'C' if .1 < s.t < .7 else LEATHER(s, .1))


def quiver(e, pose):
    """An archer has no satchel: he has his quiver on his back, and the feathers over his right shoulder, where his hand is after each shot."""
    if 'satchel' in pose.gone:
        return
    c = pose.chest()
    lag = pose.lag(1.2, lambda p: p.chest()(-6, 0, 3), 1.2)
    foot, mouth = (tuple(p + k * q for p, q in zip(c(*at), lag)) for at, k in (((-6.6, .2, -2.4), 1), ((-6.4, 4.2, 7.4), .4)))
    way = unit(tuple(p - q for p, q in zip(mouth, foot)))
    long, snap = math.dist(foot, mouth), e.spot(mouth)
    for r, f, up, ch in ((-1.0, -.3, 3.6, 'ô'), (1.1, .5, 3.2, 'ô'), (.1, -.5, 4.6, 'õ')):
        a = tuple(p + r * u + f * v - .4 * w for p, u, v, w in zip(mouth, c.r, c.f, way))
        e.lay('satchel', rod(e, a, tuple(p + up * v for p, v in zip(a, way)), ((0, .5), (.3, .55), (.36, 1.0), (1, .95)), snap, n=8), lambda s, ch=ch: ('ó' if ch == 'ô' else 'ô') if s.light < 0 else ch)
    e.lay('satchel', rod(e, foot, mouth, ((-.04, 1.0), (.03, 1.6), (.8, 1.95), (.82, 2.3), (1, 2.3)), snap, n=12), lambda s: 'C' if s.cap > 0 else ('g' if s.light > .3 else 'f') if s.t > .82 * long or 2.4 < s.t < 3.4 else LEATHER(s, .1))


def light(e, pose, h, snap):
    """At his left hip: the lantern that has chosen him."""
    lag = pose.lag(1.8, lambda p: p.hips().o, 1.6)
    if 'lantern' not in pose.gone:
        a = h(-2.6 if pose.kit == 'bow' else 1.6, -4.5 if e.wears not in ('spark', 'coat') else -5.4, .4)                     # (an archer has it further back, out of the way of his bow)
        s = math.radians(clamp(6 * lag[1] + pose.swing, -40, 40))
        if pose.lies > 40:                          # it lies beside him
            a = h(-2.0, -6.4, .4)
            return lantern(e, (a[0], a[1], 1.8), h.way(-.4, -.5, -.8))
        lantern(e, tuple(p + .7 * q for p, q in zip(a, lag)), (.5 * lag[0], math.sin(s), -math.cos(s)))


def lantern(e, a, down):
    down = unit(down)
    f = Frame(a, *_level(Frame(), 1)) if abs(down[2]) > .999 else Frame(a, unit((-down[2], 0, down[0])), (0, 1, 0), tuple(-q for q in down))
    snap = e.spot(a)
    e.lay('lantern', loft(e, f, turned((-5.0, 1.5), (-4.4, 1.75), (-3.9, 1.5), n=10), snap), lambda s: '1' if s.light < .2 else '2')
    e.lay('lantern', loft(e, f, turned((-3.9, 1.3), (-2.6, 1.55), (-1.4, 1.2), n=10), snap), lambda s: 'N' if s.light > .1 and abs(s.t + 2.7) < .9 else 'M')
    e.lay('lantern', loft(e, f, turned((-1.4, 1.75), (-1.0, 1.7), (-.2, .7), (.6, .5), n=10), snap), lambda s: '3' if s.light > .55 else '2' if s.light > 0 else '1')


# ---- his legs: trousers that end at the shin, striped socks, and boots a size too big
def leg(e, pose, side):
    hip, knee, ankle, foot = pose.leg(side)
    name, snap, w = f'{SIDE[side]} leg', e.hip_snap, e.wears
    e.lay(name, rod(e, hip, knee, ((-.1, 1.95), (.6, 1.85), (1.08, 1.7)), snap, n=12), lambda s: MOSS(s, -.05))
    d = max(.1, math.dist(knee, ankle))
    end = .36 if w in ('wick', 'spark') else .55 if w == 'flame' else 2

    def shin(s):
        t = s.t / d
        if t < end:
            return MOSS(s, -.05)
        if w == 'flame':                            # bare to his sandals
            return SKIN(s)
        return ('6' if s.light > -.1 else 'k') if int((t - .36) * 6.2) % 2 else ('5' if s.light > .1 else 'u')
    e.lay(name, rod(e, knee, ankle, ((-.08, 1.75), (min(.9, end) - .03, 1.7), (min(.95, end + .02), 1.4), (1, 1.4)), snap, n=12), shin)
    x, r, z, up, out = foot
    g = Frame((x, r, z)).turned(yaw=out + pose.turn, pitch=-up)
    snap = e.spot((x, r, z))
    shoe = Frame(g.o, g.u, tuple(-q for q in g.r), g.f)                                        # along the foot, so that it can be round at the toe
    rows = [ring(t, a, .1, c, n=14, square=.25) for t, a, c in ((-2.1, .9, .8), (-1.7, 2.1, 1.45), (-.2, 2.4, 1.6), (1.2, 2.0, 1.75), (2.6, 1.8, 1.75), (3.3, 1.0, 1.1))]

    def boot(s):
        if s.p[0] < .55:
            return 'y'
        if w == 'flame':
            return BOOT(s) if abs(s.t - 1.5) < .55 or s.t < -1.2 else SKIN(s)
        return IRON(s) if w == 'torch' and s.t > 1.5 else BOOT(s, .06)
    e.lay(name, loft(e, shoe, rows, snap), boot)
    if w == 'flame':
        return
    if w in ('spark', 'blaze'):                     # fur at the top of them
        top = 4.4 if w == 'blaze' else 3.7
        e.lay(name, rod(e, g(-.5, 0, 1.4), g(-.5, 0, top), ((0, 1.8), (.45, 2.0), (.5, 2.5), (1, 2.3)), snap, n=14), lambda s: BOOT(s) if s.t < (top - 1.4) * .47 else FUR(s, .25 * jag(s.a, 50)))
    else:
        e.lay(name, rod(e, g(-.5, 0, 1.4), g(-.5, 0, 3.3 if w == 'wick' else 4.4), ((0, 1.7), (1, 1.85 if w == 'wick' else 2.05)), snap, n=12),
              lambda s: 'y' if s.cap else 'B' if s.t > (1.2 if w == 'wick' else 2.2) and s.light > .1 else BOOT(s))


# ---- his arms: a sleeve to the wrist, a cuff, a hand
def arm(e, pose, side):
    a, el, w = pose.arm(side)
    name, snap, fit = f'{SIDE[side]} arm', e.chest_snap, e.wears
    sleeve = LEATHER if fit == 'spark' else TUNIC
    bare = fit == 'flame'
    d = math.dist(a, el)
    e.lay(name, rod(e, a, el, ((-.1, 1.5), (.2, 1.7), (.92, 1.65), (.95, 1.3), (1.05, 1.3)) if bare else ((-.1, 1.5), (.2, 1.7), (1.05, 1.5)), snap, n=12),
          lambda s: SKIN(s) if bare and s.t > .95 * d else FUR(s) if bare and s.t > .66 * d else sleeve(s, .04))
    d2 = math.dist(el, w)

    def fore(s):
        t = s.t / d2
        if bare:
            return SKIN(s)
        if fit in ('torch', 'blaze') and t > .3:    # gauntlets, or bracers
            return ('ÀÁ'[s.light > .3] if fit == 'blaze' else 'g') if .3 < t < .44 else LEATHER(s, .08)
        if t > .6:
            return SIX[int(s.a / 40 + 9) % 6] if fit == 'coat' else FUR(s) if fit == 'spark' else 'f' if s.light < .3 else 'g'
        return sleeve(s, .04)
    e.lay(name, rod(e, el, w, ((-.08, 1.3), (.9, 1.25)) if bare else ((-.08, 1.5), (.28, 1.5), (.32, 1.75), (.86, 1.6), (.9, 1.2)) if fit in ('torch', 'blaze') else ((-.08, 1.5), (.55, 1.5), (.6, 1.75), (.86, 1.75), (.9, 1.2)), snap, n=12), fore)
    way = unit(tuple(q - p for p, q in zip(el, w)))
    e.lay(f'{SIDE[side]} hand', ball(e, tuple(p + .9 * q for p, q in zip(w, way)), 1.62, snap, n=12), LEATHER if fit == 'torch' else SKIN)


# ---- the capelet: short, with a gold hem, open in front; and its hood, that lies on his back
CAPE = [ring(t, a, b, c, n=32) for t, a, b, c in ((.7, 5.2, 6.1, 7.4), (1.9, 5.0, 5.8, 7.2), (3.7, 4.7, 5.3, 6.8), (5.5, 4.2, 4.7, 6.0), (6.9, 3.2, 3.6, 4.4), (7.9, 2.4, 2.6, 2.8))]


def cape(e, pose):
    c, snap = pose.chest(), e.chest_snap
    lag = pose.lag(1.6, lambda p: p.chest()(-3, 0, 3), 3.0)
    lift = {}
    for side in (1, -1):                            # an arm that comes up takes its side of the cloth with it
        sh, el, w = pose.arm(side)
        rest = c(-.7, side * 5.8, 2.2)
        d = [q - p for p, q in zip(rest, el)]
        lift[side] = tuple(.62 * v for v in d)
    back = c.way(-1, 0, 0)

    def cloth(p, t):
        q, a = c(*p), math.atan2(p[1], p[0])
        k = clamp((6.9 - t) / 6.2, 0, 1) ** 1.2
        side = 1 if p[1] > 0 else -1
        w = k * max(0, math.sin(abs(a))) ** 1.6
        v = lift[side]
        b = k * max(0, -math.cos(a)) * pose.flap * (.4 if e.bow else 1)                        # (his quiver holds it down)
        ripple = .35 * k * math.sin(3 * a + TAU * pose.flow)
        return tuple(q[i] + w * v[i] + .8 * k * lag[i] + b * (back[i] + (.55 if i == 2 else 0)) + ripple * (back[i] if i < 2 else 0) for i in range(3))

    def paint(s):
        a, t = abs(s.a), s.t
        if a < 30 - 3.2 * t or e.bow and -84 < s.a < 106:                                  # it is open in front, and an archer throws it on his back: nothing in the way of his string
            return None
        if dot(s.n, (0, 0, 1)) < 0:
            return 'L'
        if t < 1.8:
            return FUR(s, .3 * jag(s.a, 26)) if e.wears == 'blaze' else SIX[int(s.a / 24 + 24) % 6] if e.wears == 'coat' and s.light > .1 else GOLD(s, .1)
        return NAVY(s, .2 * math.sin(math.radians(s.a) * 7 + .3 * t))
    placed = [[cloth(p, p[2]) for p in r] for r in CAPE]
    seen = loft(e, c, CAPE, snap, placed=placed, caps=False)
    e.lay('cape', seen, paint)
    f = c.turned((-3.9, 0, 6.0), pitch=-14)
    f = Frame(tuple(p + .4 * q for p, q in zip(f.o, lag)), f.f, f.r, f.u)
    e.lay('hood', loft(e, f, [ring(t, a, b, w, n=20) for t, a, b, w in ((-2.1, 1.0, 1.0, 1.7), (-1.0, 1.7, 2.2, 3.4), (.5, 1.8, 2.5, 4.0), (1.6, 1.3, 1.8, 3.2), (2.0, .5, .8, 1.8))], snap),
          lambda s: 'L' if s.t > 1.5 and s.p[0] > -.4 else NAVY(s, .08))
    over(e, pose, c, lift, lag, snap)


MANTLE = [ring(t, a, b, w, n=30) for t, a, b, w in ((3.4, 5.4, 6.0, 7.5), (4.4, 5.7, 6.4, 7.9), (5.8, 5.3, 5.8, 7.1), (7.0, 4.3, 4.8, 5.4), (7.7, 3.4, 3.8, 4.2))]


def over(e, pose, c, lift, lag, snap):
    """What some ranks wear over it all: a wolf's fur on both shoulders, or iron on each."""
    if e.wears == 'blaze':
        def cloth(p):
            q, k = c(*p), clamp((7.4 - p[2]) / 4, 0, 1)
            v = lift[1 if p[1] > 0 else -1]
            w = .5 * k * max(0, abs(p[1]) / 7.6) ** 1.6
            return tuple(q[i] + w * v[i] + .5 * k * lag[i] for i in range(3))

        def fur(s):
            tip = jag(s.a, 27)
            if s.t < 3.5 + 1.5 * tip or abs(s.a) < 13 and s.t < 6.4:                           # its edge hangs in tufts
                return None
            return FUR(s, .5 * jag(s.a + 6 * s.t, 27) - .3)
        e.lay('mantle', loft(e, c, MANTLE, snap, placed=[[cloth(p) for p in r] for r in MANTLE], caps=False), fur)
    if e.wears == 'torch':
        for side in (1, -1):
            sh, el, _ = pose.arm(side)
            out = unit(tuple(.55 * p + q for p, q in zip(unit(tuple(b - a for a, b in zip(sh, el))), c.way(0, side * 1.0, .5))))
            q = tuple(p + 2.5 * o for p, o in zip(sh, out))
            f = Frame(q, *_level(c, 1)) if abs(out[2]) > .97 else Frame(q, unit((-out[2] * out[0], -out[2] * out[1], out[0] ** 2 + out[1] ** 2)), unit((out[1], -out[0], 0)), out)
            e.lay(f'{SIDE[side]} pad', loft(e, f, turned((-1.8, 3.1), (-1.1, 3.4), (.2, 3.1), (1.2, 2.2), (1.9, .7), n=16), snap), lambda s: 'g' if s.t < -.7 and s.light > .1 else 'f' if s.t < -.7 else IRON(s, .1))


# ---- the scarf: twice round his neck, and one end that is too long
WRAP = turned((-2.1, 3.7), (-1.6, 4.7), (-.5, 5.0), (.2, 4.5), (.7, 4.9), (1.6, 4.5), (2.1, 3.0), n=26)


def scarf(e, pose):
    c = pose.chest()
    f = c.turned((.5, 0, 7.4), pose.look * .4, -4)
    snap = e.scarf_snap = e.spot(f.o)
    e.lay('scarf', loft(e, f, WRAP, snap), lambda s: 'u' if -.1 < s.t < .45 and s.light < .8 else WOOL(s, .14 * math.sin(math.radians(s.a) * 9 + s.t)))
    e.lay('scarf', ball(e, f(1.4, -4.4, -.5), 1.7, snap), WOOL)                                # its knot, on his left
    if 'scarf end' in pose.gone:                    # it is behind his head, all but a crumb (tucked.json)
        return
    pts = past_his_head(e, pose, rope(pose))
    n = len(pts) - 1
    aside = []
    for i, q in enumerate(pts):
        a = .9 * math.sin(TAU * (.9 * i / n - pose.flow)) - .5
        aside.append(tuple(math.cos(a) * p + math.sin(a) * q for p, q in zip(c.f, c.r)))

    def cloth(s):
        if s.t > .8:                                # its end: a pale stripe, and a fringe
            return None if s.t > .95 and int(s.p[1] * 2 + 9) % 2 else 'w' if .84 < s.t < .9 else 'v'
        return WOOL(s, .08)
    e.lay('scarf end', hose(e, pts, [(.7, 1.45 + .35 * i / n) for i in range(n + 1)], aside, snap, n=10), cloth)


SEG = 1.9


def rope(pose):
    """Where the long end is: from the knot over his left shoulder, and down his back over the hood, or wherever the wind takes it."""
    c, g = pose.chest(), Frame().turned(yaw=pose.turn)
    pts = [c(1.6, -4.0, 7.1), c(-1.6, -4.3, 7.3), c(-4.6, -3.2, 6.9)]
    w = pose.wind
    blows = min(1.0, math.sqrt(dot(w, w)))
    root = lambda p: p.chest()(-4.6, -3.2, 6.9)
    here = root(pose)
    n = 6
    flat_ = [pts[-1]]
    for i in range(1, n + 1):
        t = i / n
        wave = math.sin(TAU * (pose.flow - .85 * t))
        way = [(1 - blows) * d + v for d, v in zip((-.62 + .5 * t, -.06 - .12 * wave * t, -1), w)]
        if blows > .2:
            way[1] += .5 * wave * (.25 + t) * blows
            way[2] += .55 * wave * (.25 + t) * blows
        way = unit(tuple(way))
        way = tuple(g.f[j] * way[0] + g.r[j] * way[1] + (way[2] if j == 2 else 0) for j in range(3))
        flat_.append(tuple(a + SEG * (1 + .25 * blows) * b for a, b in zip(flat_[-1], way)))
    for i, q in enumerate(flat_[1:], 1):            # it comes after him
        t = i / n
        d = [a - b for a, b in zip(pose.past(2.6 * t, root), here)]
        far = math.sqrt(dot(d, d))
        k = min(1, (7 * t + .5) / far) if far else 0
        pts.append((q[0] + d[0] * k, q[1] + d[1] * k, max(.8, q[2] + d[2] * k * .7)))
    return pts


def past_his_head(e, pose, pts):
    """Where the end of it flies up between us and his head, it goes round it: over his hair it would be a red patch there, and no scarf."""
    o, v = pose.head().o, e.v
    (x0, y0), d, big = e.px(o), e.far(o), heads.ROUND + 1.6
    y0 += heads.MIDDLE - heads.HIGH - 1
    over = [(*e.px(q), e.far(q) > d) for q in pts]
    if pose.lies or not any(near and math.hypot(x - x0, y - y0) < big for x, y, near in over[3:]):
        return pts
    side = 1 if over[2][0] + sum(x - x0 for x, _, _ in over[3:]) / 9 > x0 else -1
    out = []
    for i, (q, (x, y, near)) in enumerate(zip(pts, over)):
        edge = math.sqrt(max(0, big * big - (y - y0) ** 2)) if i > 2 and near else 0
        by = max(0, edge - side * (x - x0)) * side / e.k if edge else 0
        out.append((q[0] + by * v.c, q[1] + by * v.s, q[2]))
    return out


# ---- his head. It turns by eighths, so in each view it is always the same drawing
def head_frame(e, pose):
    """His head as this view shows it, and which eighth of a turn from us it looks: 0 at us, 1 to 3 to our right, 4 away, -1 to -3 to our left; how far it is bowed, in steps."""
    f = pose.head()
    a = math.degrees(math.atan2(f.f[1], f.f[0])) - e.v.yaw
    if abs(f.f[2]) > .94:                           # (he lies on his face)
        a = math.degrees(math.atan2(f.u[1], f.u[0])) - e.v.yaw
    k = near((a - 90) / 45)
    nod = round(clamp(math.degrees(math.asin(clamp(-f.f[2], -1, 1))) / 12, -7, 7))
    turn = (4 - k) % 8 - 4
    roll = near(math.degrees(math.asin(clamp(f.r[2], -1, 1))) / -9) * 9
    return Frame(f.o).turned(yaw=e.v.yaw + 90 + 45 * k, pitch=12 * nod, roll=clamp(roll, -90, 90)), turn if turn > -4 else 4, nod


def tumbled(e, pose):
    """The same in a somersault backwards: from his side one sees his head go over by quarter turns; from everywhere else it is the right way up or upside down, and then one sees the other side of it."""
    q = copy.copy(pose)
    q.lies = 0.0
    _, turn, _ = head_frame(e, q)
    if abs(turn) == 2:
        k = round(-pose.lies / 90) % 4
        spin = k if turn > 0 else -k % 4
    else:
        spin = 2 if 90 <= -pose.lies % 360 < 285 else 0
        if spin:
            turn = int(math.copysign(4 - abs(turn), turn))
    return Frame(pose.head().o), turn, 0, spin


def head(e, pose):
    f, turn, nod, spin = tumbled(e, pose) if pose.lies < 0 else (*head_frame(e, pose), 0)
    e.head_snap = e.spot(f.o)
    heads.put(e, pose, f, turn, nod, e.head_snap, spin)


LEAST = (3, 'edcba'), (3, 'srqpn'), (3, 'KJIHG'), (3, 'xwvut'), (2, 'mlkj'), (3, 'BAzy'), (3, 'FEDC'), (3, '0987'), (2, 'ÃÂÁÀ'), (2, 'ËÊÉÈ')


def layers(draw, pose, dark=DARK):
    got = compose([p for p in draw(pose) if p], dark, seal=4, shade='o', least=LEAST, open=('string',) if pose.kit == 'crossbow' else ())
    solid = Image.new('L', got[0][1].size)
    for _, _, mk in got:
        solid = ImageChops.lighter(solid, mk)
    for patch in pinholes(solid, 3):
        for x, y in patch:
            ink, mk = next((ink, mk) for _, ink, mk in got[::-1] if any(mk.getpixel((x + i, y + j)) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))))
            ink.putpixel((x, y), ord('o'))
            mk.putpixel((x, y), 255)
    return got


def ink(draw, pose, pal=PAL):
    return flat(layers(draw, pose), pal)
