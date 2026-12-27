"""How Shadow Lio is drawn: Lio, grown up, if he had said yes. All of him is solids laid out once (lib/plate.py) and seen from all eight sides; at each place one sees what is nearest there (Eye). He is made out of the Book:
its ink is his coat, and what one sees of the coat's inner side are its pages, with writing on them; the silver corners of its cover sit on the corners of his coat. His sword is a pen: a blade with the slit and the
breather hole of a nib. Ink runs off him, and it runs upwards. His face is Lio's, placed by the pixel, and round his neck there is nothing."""
import copy
import math

from handdrawn.blackknight import drawing as knight
from handdrawn.blackknight.drawing import flame_at, hangs  # noqa: F401 (for the views)
from handdrawn.doubt.drawing import Eye as Base
from handdrawn.doubt.drawing import head_frame, tones
from handdrawn.herald.drawing import ball, hose, inner, level, loft, rod  # noqa: F401
from handdrawn.sentinel.drawing import spot
from lib.pen import Canvas, Part, compose, flat, grow, ribbon
from lib.plate import LIGHT, Frame, along, dot, look, ring, step, turned, unit

from .palette import DARK, FAR, PAL
from .skeleton import BLADE, DEPTH, GUARD, HIP, POMMEL, clamp, heading, mix, near

W, H, CX, GY = 200, 176, 100, 134                   # the cell, his middle and the ground row under him
TAU = math.tau
SIDE = {1: 'right', -1: 'left'}


def canvas():
    return Canvas(W, H, CX, GY)


class Eye(Base):
    dark, deep = DARK, FAR
    flame, burns = None, 1.0                        # where the flame of his lantern is (across, up, near), and how high it burns
    WARM = {**dict.fromkeys('12ab', 'p'), **dict.fromkeys('345cd', 'q')}
    under = False                                   # he is still coming up: what is below the ground isn't there

    def lay(self, part, seen, paint):
        """And on his black there is the violet of his own lantern, where it looks that way."""
        px = {q: ch for q, s in seen.items() if (ch := paint.get(q) if isinstance(paint, dict) else paint(s))}
        if self.flame and self.burns > .2 and part not in ('lantern', 'sword'):
            x0, y0, d0 = self.flame
            for q, ch in px.items():
                if ch in self.WARM:
                    s = seen[q]
                    to = x0 - q[0] - .5, y0 - q[1] - .5, d0 - s.near
                    far = math.sqrt(dot(to, to)) or 1
                    warm = dot(s.n, to) / far * self.burns * clamp(1.6 - far / 17, 0, 1)
                    if warm > .86:
                        px[q] = self.WARM[ch] if ch in 'cd345' else 'q'
                    elif warm > .34 and ch in '12ab3':
                        px[q] = 'p'
        super().lay(part, seen, px)

    def pen(self, part, drawn, depth, kept=True):
        if self.under:
            for Y in range(H):
                for X in range(W):
                    if drawn.mask.getpixel((X, Y)):
                        q = X - CX + .5, GY - 1 - Y + .5
                        if q[1] + DEPTH * depth(*q) < 0:
                            drawn.mask.putpixel((X, Y), 0)
        super().pen(part, drawn, depth, kept)


COAT = tones('12345', -.02, .4, .78, .95)
PLATE = tones('abcdef', .06, .36, .62, .82, .94)
SILVER = tones('uvxy', -.05, .36, .8)
SKIN = tones('jklmn', -.3, .02, .36, .9)
PAGE = tones('WXYZ', -.3, .06, .5)
BOOT = tones('abcd', .1, .5, .84)


def turn_to(v, way):
    """A direction of his, as a view sees it: across, up, to us."""
    return way[0] * v.c + way[1] * v.s, way[2], -way[0] * v.s + way[1] * v.c


def ridged(v, f, s, k=.5):
    """The light on a plate with a ridge down its front: each half of it is flat and looks to its own side."""
    r = turn_to(v, tuple((1 if s.p[1] > 0 else -1) * k * q for q in f.r))
    return dot(unit(tuple(p + q for p, q in zip(s.n, r))), LIGHT)


def rows_of(rows, n=26):
    return [ring(t, a, b, c, n=n) for t, a, b, c in rows]


def written(along_, line, light):
    """The lining is made of pages: lines of writing across it, words of all lengths, and every third line ends early."""
    k = math.floor(line)
    if line - k > .42 or k % 7 == 5:
        return PAGES[light]
    x = along_ + 5 * math.sin(3.7 * k)
    word = math.sin(1.9 * x + k) + .8 * math.sin(.83 * x + 2.3 * k)
    return PAGES[light] if word < -.55 or (k % 3 == 1 and math.sin(.21 * x + 1.7 * k) > .5) else WRITES[light]


PAGES, WRITES = 'WXYZ', 'oWwX'


def shell(e, part, f, rings, snap, outer, lining, placed=None):
    """Cloth with two sides. One sees the inner one through what is open: it is the same shell, wound the other way round."""
    e.lay(part, look(e.v, f, [r[::-1] for r in rings], DEPTH, snap, caps=False, placed=placed and [r[::-1] for r in placed]), lining)
    e.lay(part, look(e.v, f, rings, DEPTH, snap, caps=False, placed=placed), outer)


# ---- his body: a breastplate, and what one sees of it between the edges of his coat
TRUNK = (-3, 5.4, 5.0, 6.4), (2, 5.7, 5.2, 6.5), (7, 6.7, 5.6, 7.6), (12, 6.9, 5.8, 8.4), (15.6, 5.9, 5.4, 7.9), (17.6, 4.0, 4.2, 5.2), (19, 2.6, 2.8, 3.0)
JACKET = (-1.4, 6.9, 6.4, 8.1), (3, 7.0, 6.5, 8.2), (8, 7.9, 6.9, 9.0), (12.6, 8.1, 7.0, 10.2), (15.8, 7.0, 6.5, 10.0), (18, 4.9, 5.4, 6.6), (19.4, 3.9, 4.6, 4.8)
# it stands up round his neck and falls over his shoulders: (how far over it, how high, to the front, the back and each side)
COLLAR = (0, 16.6, 4.0, 5.0, 5.4), (.22, 20.6, 4.9, 6.4, 6.6), (.4, 20.8, 5.8, 7.2, 7.8), (.7, 18.2, 7.8, 8.6, 11.0), (1, 14.6, 9.0, 9.2, 12.6)


def open_at(t):
    """How far his coat is open before him, so far up his chest: a long V, down to the clasp at his belt."""
    return 11 + 30 * clamp((t - 1) / 15, 0, 1) ** .8


def body(e, pose):
    c, h = pose.chest(), pose.hips()
    snap, e.hip_snap = e.spot(c.o), e.spot(h.o)
    e.chest_snap = snap

    def plate(s):
        if abs(s.p[1]) < .55 and s.p[0] > 0 and s.t > 3:
            return 'd' if s.light > .2 else 'c'      # the ridge
        if 5.6 < s.t < 6.5:
            return 'a'
        light = ridged(e.v, c, s) if s.p[0] > 0 else s.light
        return 'abcde'[step(light, .08, .42, .72, .92)]
    e.lay('chest', loft(e, c, rows_of(TRUNK), snap, caps=False), plate)
    e.lay('chest', rod(e, c(.2, 0, 16.6), pose.head()(-1.4, 0, 1.6), ((0, 2.9), (1, 2.7)), snap), lambda s: SKIN(s, -.34))                       # and round his neck there is nothing

    def jacket(s):
        a, t = abs(s.a), s.t
        gap = open_at(t) * (1 - pose.shut)
        if a < gap:
            return None
        if t > 4.6 and a < gap + 5 + 21 * math.sin(math.pi * clamp((t - 4.6) / 17, 0, 1)) ** .8:                                               # the lapels are turned back, and there one sees what it is lined with
            return written(1.4 * s.p[1], t / 2.6, step(s.light + .06, -.3, .06, .42)) if a > gap + 5 else 'WXYZ'[step(s.light + .06, -.3, .06, .42)]
        if t < .6:
            return 'a'
        if s.p[0] < 0 and sun(s.p[1], t - 7.6):
            return 'uvxy'[step(s.light, -.1, .3, .74)]
        return COAT(s, .10 * math.sin(math.radians(s.a) * 5 + .3 * t))
    e.lay('coat', loft(e, c, rows_of(JACKET, 34), snap, caps=False), jacket)
    f = c.turned((0, 0, 0))

    def falls(s):
        a, t = abs(s.a), s.t
        low = 1 - .34 * clamp((74 - a) / 34, 0, 1) - .22 * clamp((a - 128) / 40, 0, 1) + .10 * math.exp(-((a - 76) / 13) ** 2)                      # its two points
        if a < 27 + 13 * t or t > min(1, low):
            return None
        if t > low - .13:
            return 'x' if s.light > .1 else 'v'
        return 'a' if t < .3 else written(s.a * .2, 5 * t + .8, step(s.light + .04, -.24, .12, .5))
    wheel = [TAU * i / 40 for i in range(40)]
    shell(e, 'coat', f, [[(math.cos(q), math.sin(q), r[0]) for q in wheel] for r in COLLAR], snap, falls, falls,
          [[f((r[2] if math.cos(q) >= 0 else r[3]) * math.cos(q), r[4] * math.sin(q), r[1]) for q in wheel] for r in COLLAR])
    rows = [ring(t, a, b, w, n=26) for t, a, b, w in ((-2.8, 7.6, 7.0, 8.8), (-2.4, 7.9, 7.3, 9.1), (.6, 7.7, 7.1, 8.9), (1, 7.2, 6.6, 8.4))]

    def belt(s):                                    # its clasp is the Book's: a strap of silver that goes over from one cover to the other
        x = s.p[1]
        if s.p[0] > 0 and abs(x) < 3.6:
            return 'o' if abs(x) < .6 and -1.8 < s.t < .2 else SILVER(s, .1 if abs(x) > 2.4 or s.t > 0 else -.16)
        return 'abc'[step(s.light, .2, .7)] if not s.cap else 'a'
    e.lay('coat', loft(e, level(h, .7), rows, e.hip_snap), belt)


def sun(x, z):
    """On his back, in silver thread, the sun of the Keepers, and it has gone out: only its ring is left, and its rays."""
    d, a = math.hypot(x, z), math.degrees(math.atan2(z, x))
    ray = (a + 22.5) % 45 - 22.5
    n = round(a / 45) % 8
    return 2.7 < d < 3.9 or 4.7 < d < (7.6 if n % 2 == 0 else 6.2) and abs(ray) * d < 42


# ---- the skirts of his coat. They are open in front and slit behind, down to his boots, and lined with pages
ROUND, LONG = 40, 26.4
SKIRT = (0, 7.7, 7.2, 8.9), (.22, 8.8, 9.0, 10.8), (.5, 9.8, 11.8, 13.4), (.76, 10.6, 14.4, 15.8), (1, 11.0, 16.6, 17.8)


def hem(a):
    """How far down it goes there: it ends in points, as a blot does that has run."""
    k = abs(((a / 26 + 20.3) % 1) * 2 - 1)
    return 1 - .13 * k ** 1.3 - .035 * math.sin(a / 14 + 1)


def hung(pose, h, c, s, t, r):
    """Where a place of it is that hangs so far down: it comes after him, and it sways."""
    _, ahead, back, side = r
    a = math.atan2(s, c)
    beat = TAU * pose.flow
    k = 1 + .10 * t * math.sin(5 * a + .5 + .5 * math.sin(beat)) + .05 * t * math.sin(beat + 2 * a)
    x, y = (ahead if c >= 0 else back) * c * k, side * s * k
    wide = 1 + .62 * pose.bell * t + .5 * pose.soar * math.sin(math.pi * min(1, .15 + .8 * t))
    q = h(x * wide - 17 * pose.flare * t ** 1.4 * (1 if c < .3 else .5), y * wide * (1 + .16 * pose.flare * t), -1.2 - LONG * t * (1 - 1.62 * pose.soar) + (9 * pose.flare * (.6 - .4 * c) + 12 * pose.bell) * t * t)
    lag = pose.lag(pose.late, lambda p: p.hips().o, 12)
    lag = lag[0], lag[1], clamp(lag[2], -2, 7)
    return tuple(p + d * t ** 1.3 for p, d in zip(q, lag))


def skirt(e, pose):
    h = level(pose.hips(), .5)
    legs = {s: pose.leg(s) for s in (1, -1)}
    here = pose.hips()

    def place(a, r):
        c, s = math.cos(a), math.sin(a)
        t = r[0]
        q = hung(pose, h, c, s, t, r)
        for sd, (_, knee, ankle, _) in legs.items():    # his leg pushes it out before him, or behind him
            if s * sd > -.25:
                d = tuple(p - o for p, o in zip(knee, here.o))
                f = d[0] * here.f[0] + d[1] * here.f[1]
                out = max(0, f - 8) * .6 * max(0, c + .25) - max(0, -f - 6) * .8 * max(0, -c + .1)
                q = tuple(p + out * min(1, 1.5 * t) * w for p, w in zip(q, here.f))
        lies = .8 * max(0, 2.2 - q[2])                  # what is too long for how low he is lies round him on the ground
        q = tuple(p + lies * (c * w + s * u) for p, w, u in zip(q, here.f, here.r))[:2] + (q[2],)
        return q[0], q[1], max(2.2 + .8 * math.sin(4 * a), q[2])
    angles = [TAU * i / ROUND for i in range(ROUND)]
    rings = [[(math.cos(a), math.sin(a), r[0]) for a in angles] for r in SKIRT][::-1]
    placed = [[place(a, r) for a in angles] for r in SKIRT][::-1]

    def paint(s, lined=False):
        a, t = s.a, s.t
        slit = (12 + 58 * t ** .7) * (1 - .8 * pose.shut)
        behind = 180 - abs(a)
        cut = (t - .30) * 19
        end = hem(a)
        if abs(a) < slit or t > end or behind < cut:
            return None
        edge = min(abs(a) - slit, behind - cut if t > .3 else 99)
        if lined:
            return 'v' if edge < 2.4 else written(a * .22 * (1 + t), t * LONG / 2.7, step(s.light, -.2, .16, .56))
        if t > end - .17 and abs(a) - slit < 12 and (t - end + .17) * 78 > abs(a) - slit:                                                       # the silver corners of the Book
            return 'uvxy'[step(s.light + .1, -.1, .28, .7)]
        turned_ = abs(a) - slit, 11 + 7 * t             # the edges in front are turned back all the way down
        if turned_[0] < turned_[1] and t > .05:
            return 'v' if turned_[0] > turned_[1] - 3.4 else written(1.2 * a, t * LONG / 2.7, step(s.light + .06, -.3, .06, .42))
        if edge < 2.2 + 1.6 * t and t > .04:
            return 'uvx'[step(s.light, .0, .5)]
        fold = .34 * math.sin(math.radians(a) * 7 + 1.1 * math.sin(TAU * pose.flow)) * clamp(2 * t, 0, 1)
        return COAT(s, fold - .06)
    shell(e, 'coat', Frame(), rings, e.hip_snap, paint, lambda s: paint(s, True), placed)


# ---- his legs: tall boots, with a silver cap on the toe
def leg(e, pose, side):
    hip, knee, ankle, foot = pose.leg(side)
    name = f'{SIDE[side]} leg'
    out = Frame().turned(yaw=foot[4] + pose.turn).f
    snap = e.spot(ankle)
    e.lay(name, rod(e, hip, knee, ((-.1, 4.2), (.5, 4.1), (1.04, 3.3)), snap, out, n=16), lambda s: BOOT(s, -.12))

    def shaft(s, d=math.dist(knee, ankle)):
        t = s.t / d
        return SILVER(s, -.2) if .10 < t < .18 else 'a' if .18 <= t < .24 else BOOT(s, .06)
    e.lay(name, rod(e, knee, ankle, ((-.06, 3.4), (.1, 3.9), (.34, 3.8), (.8, 2.9), (1.1, 3.0)), snap, out, n=16), shaft)
    sole = Frame(foot[:3]).turned(yaw=foot[4] + pose.turn, pitch=-foot[3])
    shoe = Frame(sole.o, sole.u, tuple(-q for q in sole.r), sole.f)                          # (its rings run along the foot)
    rings = [[(u * h, -r * w, f) for r, u in ((-1, 0), (1, 0), (1, .55), (.5, 1), (-.5, 1), (-1, .55))]
             for f, w, h in ((-4.6, 2.2, 4.6), (-3.4, 3.2, 6.0), (1.4, 3.4, 5.4), (5.6, 3.1, 3.6), (8.8, 1.9, 2.4), (10.6, .5, 1.2))]

    def leather(s):
        if s.n[1] < -.4:
            return 'a'
        if s.t > 6.0:
            return SILVER(s, -.06)
        return BOOT(s, .1)
    e.lay(name, loft(e, shoe, rings, snap, hard=True), leather)


# ---- his arms: sleeves with broad cuffs, and bare hands
def arm(e, pose, side):
    a, el, w = pose.arm(side)
    name, snap = f'{SIDE[side]} arm', e.spot(w)
    e.lay(name, rod(e, a, el, ((-.2, 2.8), (0, 4.4), (.5, 4.0), (1.04, 3.5)), snap, n=18), lambda s: COAT(s, .05))
    e.lay(name, ball(e, el, 3.6, snap), lambda s: COAT(s, .05))
    d = math.dist(el, w)

    def sleeve(s):
        t = s.t / d
        if s.cap > 0:
            return 'W'
        if t > .44:                                 # its cuff, turned back
            return SILVER(s, -.1) if t > .62 else COAT(s, -.05)
        return COAT(s, .05)
    e.lay(name, rod(e, el, w, ((-.05, 3.4), (.42, 3.4), (.44, 4.2), (.70, 4.7)), snap, (1, 0, .3), n=18), sleeve)
    hand(e, pose, side, el, w, snap)


PALM = '....klllk...', '...lmnnnml..', 'lm.mnnnnnnm.', 'mnmnnnnnnnml', '.lnnnnnnnnnm', '..nmjnmjnmjm', '..nmjnmjnmjm', '..mljmljmljl', '...j..j..j..'


def hand(e, pose, side, el, w, snap):
    """Closed round what it holds; or open, and held out to you."""
    name = f'{SIDE[side]} hand'
    if side > 0 and pose.palm:
        way = unit(pose.chest().way(*pose.palm))
        if turn_to(e.v, way)[2] > .8:               # he holds it out to us: the palm, and four fingers that point this way
            x, z = e.v.at(*w)
            for j, row in enumerate(PALM):
                for i, ch in enumerate(row):
                    if ch != '.':
                        e.at[near(x + snap[0]) - 6 + i, near(z + snap[1]) + 4 - j] = e.depth(w) + 9, ch, name, True
            return
        e.lay(name, rod(e, el, w, ((.76, 2.4), (1, 2.2)), snap, n=10), SKIN)
        palm = tuple(p + 2.2 * q for p, q in zip(w, way))
        up = (0, 0, 1)
        out = unit(tuple(p - dot(pose.chest().r, way) * q for p, q in zip(pose.chest().r, way)))
        e.lay(name, ball(e, palm, 2.9, snap), lambda s: SKIN(s, .12))
        for k, long in ((-1.1, 5.4), (-.4, 7.4), (.35, 7.6), (1.05, 6.4)):
            v = unit(tuple(p + .30 * k * q for p, q in zip(way, out)))
            e.lay(name, rod(e, tuple(p + 1.2 * q + .9 * k * o for p, q, o in zip(palm, v, out)), tuple(p + long * q + .9 * k * o + .4 * u for p, q, o, u in zip(palm, v, out, up)), ((0, 1.2), (.8, 1.0), (1, .5)), snap, n=6), lambda s: SKIN(s, .16))
        return
    way = pose.way() if side > 0 and 'sword' not in pose.gone else tuple(-q for q in hangs(pose)) if side < 0 and 'lantern' not in pose.gone else tuple(q - p for p, q in zip(el, w))
    f = along(w, tuple(p + q for p, q in zip(w, way)), tuple(p - q for p, q in zip(w, el)))
    rings = [ring(t, r, r + .4, r, n=12) for t, r in ((-3.8, 2.2), (-3.0, 3.5), (3.0, 3.5), (3.8, 2.2))]
    seen = loft(e, f, rings, snap)
    for s in seen.values():                         # (his fingers go round it: they lie over it)
        s.near += 6.5
    e.lay(name, seen, lambda s: 'k' if abs(s.t) < .5 and not s.cap and s.light > -.1 else SKIN(s, .1))
    e.lay(name, rod(e, el, w, ((.66, 2.5), (.96, 2.4)), snap, n=10), SKIN)


# ---- the one pauldron of a Keeper, on his right shoulder
SHELL = (-5.6, 5.9), (-3.6, 6.4), (-3.4, 6.9), (-1.2, 7.1), (-1.0, 7.4), (1.4, 6.9), (3.6, 5.4), (5.0, 3.0), (5.6, .8)


def pauldron(e, pose):
    a, el, _ = pose.arm(1)
    out = clamp(math.degrees(math.atan2(el[1] - a[1], max(1, a[2] - el[2]))), 0, 80)
    c = pose.chest()
    f = c.turned((-.4, 11.4, 16.0), roll=12 + .34 * out)
    seen = loft(e, f, turned(*SHELL, n=26), e.chest_snap)

    def paint(s):
        if s.cap:
            return 'a'
        if s.t < -4.7:
            return SILVER(s, -.1)
        if -3.9 < s.t < -3.2 or -1.5 < s.t < -.8:
            return 'a'
        if -.8 <= s.t < .1:
            return SILVER(s, -.2)
        return 'abcde'[step(s.light, .1, .44, .74, .95)]
    e.lay('pauldron', seen, paint)


# ---- his head. It turns by eighths, so in each view it is always the same drawing
SKULL = turned((-1.8, 4.8, 2.6, 2.8), (-.6, 6.2, 3.4, 4.7), (1.4, 6.9, 4.4, 6.1), (4, 7.2, 6.2, 7.0), (7.4, 7.4, 7.2, 7.4), (11.6, 7.3, 7.6, 7.6), (14.6, 6.7, 7.2, 7.0), (16.6, 4.9, 5.4, 5.3), (17.6, 1.5, 1.9, 1.7), n=30)
HAIR = turned((1.2, 5.0, 6.2, 6.8), (3.4, 6.8, 7.4, 7.8), (5.8, 8.0, 8.6, 8.8), (9.4, 8.9, 9.9, 9.6), (13.6, 9.1, 10.2, 9.8), (16.4, 8.4, 9.4, 9.0), (18, 7, 8.1, 7.7), (19.4, 4.6, 5.8, 5.4), (20.0, 1.6, 2.4, 2), n=40)
# (forward, to his right, up): where a tuft of his hair stands, and where its tip is, how wide. It is Lio's, it won't lie down, and it is longer now
TUFTS = [((-1.6, -.4, 17.6), (-3.6, 6.4, 24.6), 7.0), ((1.2, -3.4, 16.6), (-2.6, -9.6, 18.4), 5.6), ((-5.0, 2.6, 15.8), (-11.4, 7.4, 19.0), 6.4), ((-7.4, -2.2, 12.2), (-14.0, -4.4, 14.4), 5.8), ((-7.4, 3.8, 7.2), (-12.6, 6.6, 6.4), 5.0),
         ((-7.2, -3.4, 5.6), (-11.6, -5.4, 4.0), 4.8)]


def strand(a, t):
    """How much a strand of his hair stands out there."""
    return .2 * math.sin(math.radians(a) * 7 + .35 * t) + .12 * math.sin(math.radians(a) * 13 - .5 * t)


def hairline(a):
    """How low his hair comes, so far round from his brow: it falls into his eyes on one side."""
    jag = 2.4 * abs(((a / 21 + .36) % 1) * 2 - 1)
    b = abs(a)
    if b < 66:
        return 10.2 + .9 * jag - (1.0 if 4 < a < 26 else 0)
    return 5.4 + jag * .5 if b < 84 else 7.6 if b < 106 else 2.0 + jag


def head(e, pose):
    f, turn, nod = head_frame(e, pose)
    snap = e.head_snap = e.spot(f.o)
    e.lay('head', loft(e, f, SKULL, snap), lambda s: 'kllm'[step(s.light, -.24, .1, .82)])
    if abs(turn) in (1, 2, 3):                      # an ear
        ear = f.turned((-1.4, (1 if turn > 0 else -1) * 7.5, 6.2))
        e.lay('head', loft(e, ear, turned((-2.4, .6), (-1.2, 1.6), (1.2, 2), (2.4, .8)), snap), lambda s: 'k' if s.light < .3 else 'l')

    def paint(s):
        if s.t < hairline(s.a):
            return None
        return '6789'[step(s.light + strand(s.a, s.t), .16, .56, .97)]
    e.lay('hair', loft(e, f, HAIR, snap), paint)
    late = pose.lag(1.0, lambda p: p.head().o, 5)
    for i, (a, b, w) in enumerate(TUFTS):
        sway = .9 * math.sin(TAU * pose.flow + i)
        a, b = f(*a), f(b[0], b[1] + sway * (i < 3), b[2])
        b = tuple(p + .7 * q for p, q in zip(b, late))
        ahead = turn_to(e.v, unit(tuple(q - p for p, q in zip(a, b))))[2]
        if ahead > .7:                              # one that points at us is no tuft: its tip was a dark hole in the back of his head
            continue
        e.lay('hair', rod(e, a, b, ((0, w / 2), (.4, w / 2.4), (.75, w / 4.6), (1, .3)), snap, n=8), lambda s: '78'[s.light > .5] if ahead > .3 else '678'[step(s.light + .1 * math.sin(2 * s.t), -.04, .6)])
    face(e, pose, f, turn, nod, snap)


# ---- his face, pixel by pixel: a string for each row down, as seen from the front (0), and from his right quarter (1) and side (2), turned to our right: (the rows, the column of the first pixel from his middle, the row of the
# first above his chin)
BROWS = {'rest': {0: (['.77....77.', '7..7..7..7'], -5, 10), 1: (['.77...77', '7..7.7..'], -2, 10), 2: (['77', '..7'], 4, 10)},
         'up': {0: (['.777..777.', '7........7'], -5, 11), 1: (['.777..77', '7.......'], -2, 11), 2: (['77'], 4, 11)},
         'down': {0: (['77......77', '..77..77..'], -5, 10), 1: (['77.....7', '..77.77.'], -2, 10), 2: (['7..', '.77'], 4, 10)}}
EYES = {'rest': {0: (['DDD....DDD', 'FED....DEF', 'lFl....lFl'], -5, 8), 1: (['DDD...DD', 'FED...DE', 'lFl...lF'], -2, 8), 2: (['DD', 'DE', 'lF'], 5, 8)},
        'wide': {0: (['DDD....DDD', 'FFE....EFF', 'FEE....EEF', '.FF....FF.'], -5, 9), 1: (['DDD...DD', 'FFE...EF', 'FEE...EE', '.FF...FF'], -2, 9), 2: (['DD', 'EF', 'EE', 'FF'], 5, 9)},
        'shut': {0: (['lll....lll', 'DkD....DkD', '.D......D.'], -5, 8), 1: (['lll...ll', 'DkD...kD', '.D.....D'], -2, 8), 2: (['ll', 'kD', '.D'], 5, 8)},
        'tight': {0: (['D........D', '.DD....DD.', 'D........D'], -5, 8), 1: (['D.......', '.DD...DD', 'D.......'], -2, 8), 2: (['.D', 'D.', '.D'], 5, 8)},
        'down': {0: (['lll....lll', 'DDD....DDD', 'FEF....FEF'], -5, 8), 1: (['lll...ll', 'DDD...DD', 'FEF...EF'], -2, 8), 2: (['ll', 'DD', 'EF'], 5, 8)}}
MOUTHS = {'calm': {0: (['.....M', 'MMMMM.'], -3, 3), 1: (['....M', 'MMMM.'], -1, 3), 2: (['.M', 'M.'], 5, 3)},
          'smile': {0: (['M....M', '.MMMM.'], -3, 3), 1: (['M...M', '.MMM.'], -1, 3), 2: (['.M', 'M.'], 5, 3)},
          'open': {0: (['.MMMM.', '.MDDM.', '..MM..'], -3, 3), 1: (['.MMM.', '.MDM.', '..M..'], -1, 3), 2: (['MM', 'DM', 'M.'], 5, 3)},
          'grim': {0: (['.MMMM.', 'M....M'], -3, 3), 1: (['.MMM.', 'M...M'], -1, 3), 2: (['MM', '..'], 5, 3)}}
WITH = {'rest': 'rest', 'wide': 'up', 'shut': 'rest', 'tight': 'down', 'down': 'up'}


def face(e, pose, f, turn, nod, snap):
    k = abs(turn)
    if k > 2:
        return
    x, z = e.v.at(*f(0, 0, 0))
    x, z = near(x + snap[0]), near(z + snap[1]) - {0: 2, 1: 2, 2: 0}[k] - nod

    def put(rows, left, up, on=('head',)):
        if turn < 0:
            wide = max(map(len, rows))
            rows, left = [r.ljust(wide, '.')[::-1] for r in rows], -left - wide
        e.stamp((x + left, z + up), rows, 'head', on=on)
    put(*{0: (['l', 'k'], 0, 5), 1: (['m', 'k'], 4, 5), 2: (['m', 'k'], 7, 6)}[k])
    put(*MOUTHS[pose.mouth][k])
    put(*EYES[pose.eye][k])
    put(*BROWS[WITH[pose.eye]][k])


# ---- his sword: a pen. A nib as long as an arm: narrow at its neck, broad at its shoulders, slit from its point up to the hole in it that lets the air in
CLEAR = 5.6, 7.4                                    # so many pixels from his fist they are drawn at the least, the ferrule and the end of the grip


def sword(e, pose):
    cv, v = e.cv, e.v
    at, way = pose.arm(1)[2], pose.way()
    dx, dz = e.spot(at)
    long = GUARD + BLADE
    ends = [tuple(p + t * q for p, q in zip(at, way)) for t in (-POMMEL, long)]
    (ax, az), (bx, bz) = ((x + dx, z + dz) for x, z in (v.at(*at), v.at(*ends[1])))
    full = math.dist((ax, az), (bx, bz)) or 1
    x, z = (bx - ax) / full, (bz - az) / full
    flat_ = full / long
    left = (-z, x) if -z * -.56 + x * .62 > 0 else (z, -x)                                    # its side towards the light
    guard, pommel = (max(q * flat_, least * min(1, 2.2 * flat_)) for q, least in zip((GUARD, POMMEL), CLEAR))
    blade = full - guard

    def on(t, side=0.0):
        """t: px of the picture from the middle of his fist."""
        return ax + x * t + left[0] * side, az + z * t + left[1] * side
    d0, d1 = e.depth(at), e.depth(ends[1])

    def depth(X, Y):
        t = (X - ax) * x + (Y - az) * z                 # (beyond his fist it lies on what hangs there: his coat, his sleeve)
        return d0 + (d1 - d0) * clamp(t / full, -.4, 1) + (.4 if t > -5 * flat_ else 5)

    def b(k, side):
        return on(guard + blade * k, side)
    p = Part(cv, 'sword')
    half = ((-.02, 1.7), (.09, 1.9), (.18, 3.4), (.27, 4.5), (.38, 4.5), (.56, 3.4), (.76, 1.9), (.9, 1.0))
    p.fill([b(k, w) for k, w in half] + [b(1, 0)] + [b(k, -w) for k, w in half[::-1]], 'c')
    p.tone([b(k, w + .8) for k, w in half] + [b(1.02, .4), b(1.0, 0)] + [b(k, .26 * w) for k, w in half[::-1]], 'e')                       # the half of it that looks up
    p.tone([b(k, w + .8) for k, w in half] + [b(1.02, .5), b(.97, .2)] + [b(k, w - 1.25) for k, w in half[::-1]], 'y')                     # and its edge
    p.tone([b(k, -.3 * w) for k, w in half] + [b(k, -w - 1) for k, w in half[::-1]], 'b')
    p.tone([b(k, -w + 1.0) for k, w in half[2:]] + [b(k, -w - 1) for k, w in half[2:][::-1]], 'v')
    if flat_ > .3:
        p.fill(ribbon([b(.38, 0), b(.97, 0)], [1.0, .9]), 'o')
        hole = b(.33, 0)
        p.stamp(['oo', 'oo'], near(hole[0]) - 1, near(hole[1]) + 1)
    e.pen('sword', p, depth)
    p = Part(cv, 'sword')                               # the holder: black, and it swells towards its end
    p.fill([on(-pommel, 1.7), on(-pommel * .4, 1.9), on(guard, 1.4), on(guard, -1.4), on(-pommel * .4, -1.9), on(-pommel, -1.7)], 'b')
    p.tone([on(-pommel, 2.4), on(guard, 2.2), on(guard, .4), on(-pommel, .5)], 'd')
    e.pen('sword', p, depth)
    p = Part(cv, 'sword')                               # the ferrule, and two small arms that curl back from it
    g = guard
    p.fill(ribbon([on(g + 2.6, 6.6), on(g + .4, 5.4), on(g - .6, 2.6), on(g - .8, 0), on(g - .6, -2.6), on(g + .4, -5.4), on(g + 2.6, -6.6)], [1.6, 2.2, 2.4, 2.8, 2.4, 2.2, 1.6]), 'v')
    p.tone([on(g + 9, 9), on(g + 9, 1), on(g - 6, 1), on(g - 6, 9)], 'x')
    p.tone([on(g + 9, 9), on(g + 1.4, 9), on(g + .4, 3), on(g + 9, 2)], 'y')
    p.tone([on(g - 6, -4), on(g + 9, -4), on(g + 9, -9), on(g - 6, -9)], 'u')
    e.pen('sword', p, lambda X, Y: depth(X, Y) + .5)
    p = Part(cv, 'sword')
    p.stamp(['yx', 'xv'], near(on(-pommel)[0]) - 1, near(on(-pommel)[1]) + 1)
    e.pen('sword', p, lambda X, Y: depth(X, Y) + .6)
    return at


# ---- ink runs off him, and it runs upwards
# (where it comes off him, when, how big, and how far aside it drifts)
WELLS = [(lambda p: p.head()(-4.0, 6.6, 24), .0, 2, 3), (lambda p: p.head()(-3.0, -8.4, 18.4), .5, 1, -3), (lambda p: p.chest()(-3.0, -11.6, 17.6), .28, 2, -5), (lambda p: p.chest()(-1, 13.4, 22.0), .78, 1, 4),
         (lambda p: p.arm(-1)[1], .62, 2, -5), (lambda p: p.hips()(-13, 9.4, -20), .4, 2, 6), (lambda p: p.hips()(-12, -11.4, -17), .9, 1, -6)]
# it falls as every drop does, its round end first: only that its way is up
DROPS = {2: [['.N.', '.N.', 'NNN'], ['.NN.', 'NPNN', 'NNNN', '.NN.', '.N..'], ['.NN.', 'NPNN', 'NNNN', '.NN.', '.N..', '.N..'], ['.N.', 'NPN', 'NNN', '.N.'], ['NP', 'NN']],
         1: [['.N.', 'NNN'], ['.N.', 'NPN', 'NNN', '.N.'], ['.N.', 'NPN', 'NNN', '.N.', '.N.'], ['NP', 'NN', 'N.'], ['NP', 'NN']]}


def drops(cv, v, pose, e):
    p = Part(cv, 'drops', edge=None, crease=False)
    if pose.drip <= 0:
        return p
    for of, phase, big, aside in WELLS:
        u = (pose.flow + phase) % 1
        q = of(pose)
        if u > .86 or q[2] < 3 or not e.sees(q, 9):
            continue
        rows = DROPS[big][min(4, int(u * 5.8))]
        x, z = v.at(*q)
        rise = pose.drip * 32 * max(0, u - .12) ** 1.3
        p.stamp(rows, near(x + aside * u * (1 if v.at(0, 1, 0)[0] > -.1 else -1)) - 1, near(z + rise) + len(rows))
    return p


# ---- what a blow leaves in the air: a stroke of a broad brush, wet where it ends and dry where it began
def stroke(cv, v, pose, at):
    keys = [(q, heading(*way)) for q, way in pose.sweep] + [(at, pose.way())]
    far = GUARD + BLADE

    def place(u, out):
        x = clamp(u, 0, 1) * (len(keys) - 1)
        i = min(len(keys) - 2, int(x))
        q, way = mix(keys[i][0], keys[i + 1][0], x - i), unit(mix(keys[i][1], keys[i + 1][1], x - i))
        return v.at(*(a + out * b for a, b in zip(q, way)))
    us = [m / 28 for m in range(29)]
    p = Part(cv, 'smear', edge='N')
    if sum(math.dist(place(a, far), place(b, far)) for a, b in zip(us, us[1:])) < 6:
        return p
    deep = 27.0

    def low(u):
        return far - .4 - deep * u ** 1.15
    p.fill([place(u, far + 1.6 * u) for u in us] + [place(u, low(u)) for u in us[::-1]], 'B')
    for k, (since, w, ch) in enumerate(((.06, .10, 'V'), (.18, .30, 'V'), (.30, .54, 'V'), (.42, .78, 'V'))):                                 # the hairs of the brush
        vs = [u for u in us if u >= since]
        p.tone([place(u, far - deep * u ** 1.15 * w) for u in vs] + [place(u, far - deep * u ** 1.15 * (w + .075)) for u in vs[::-1]], ch)
    vs = [u for u in us if u >= .3]
    p.tone([place(u, far + 2) for u in vs] + [place(u, far - 1.9 * u) for u in vs[::-1]], 'S')
    vs = [u for u in us if u >= .62]
    p.tone([place(u, far + 2) for u in vs] + [place(u, far - 1.1 * u) for u in vs[::-1]], 'T')
    return p.tidy() if p.mask.getbbox() else p


def comet(cv, v, pose):
    """The way of the lantern as it flies round him: its flame, torn out long behind it."""
    p = Part(cv, 'comet', edge='p', crease=False)
    q, o = flame_at(pose), pose.hips().o
    d = q[0] - o[0], q[1] - o[1]
    r, a, n = math.hypot(*d), math.atan2(d[1], d[0]), 20

    def at(k, out, up=0.0):
        b = a + math.radians(pose.trail) * k
        return v.at(o[0] + (r + out) * math.cos(b), o[1] + (r + out) * math.sin(b), q[2] + up - 5 * k)
    ks = [i / n for i in range(n + 1)]
    for ch, wide, high, end in (('q', 5.0, 6.0, 1.0), ('r', 3.4, 4.2, .8), ('s', 2.0, 2.6, .58), ('t', 1.0, 1.3, .34)):
        ks_ = [k * end for k in ks]
        lick = [1 + .22 * math.sin(26 * k + 3) * (k > .1) for k in ks]
        shape = [at(k, wide * (1 - j) ** .8, high * (1 - j) ** .8 * m) for k, j, m in zip(ks_, ks, lick)] + [at(k, -wide * (1 - j) ** .8, -high * .8 * (1 - j) ** .8) for k, j in zip(ks_[::-1], ks[::-1])]
        (p.fill if ch == 'q' else p.tone)(shape, ch)
    return p


LEAST = (4, 'edcba'), (4, '54321'), (4, 'ZYXW'), (3, 'yxvu'), (4, '9876'), (3, 'rqp')


GLOSS = {ch: 'P' if sum(rgb) > 520 else 'B' if sum(rgb) > 300 else 'N' for ch, rgb in PAL.items()}
MATTE = {ch: 'c' if sum(rgb) > 560 else 'b' if sum(rgb) > 330 else 'a' if sum(rgb) > 120 else 'N' for ch, rgb in PAL.items()}


def layers(draw, pose):
    out = compose([p for p in draw(pose) if p], DARK, least=LEAST)
    if pose.wet:
        out = inked(out, pose.wet, GLOSS, up=True)
        if pose.at[2] < -20:                        # the coat that isn't out yet is the pool he comes out of
            _, ink, mk = out[0]
            for y in range(GY - 22, GY + 22):
                xs = [x for x in range(W) if any(m.getpixel((x, y)) for _, _, m in out)]
                for x in range(xs[0], xs[-1] + 1) if xs else ():
                    if not any(m.getpixel((x, y)) for _, _, m in out):
                        ink.putpixel((x, y), ord('N'))
                        mk.putpixel((x, y), 255)
    return [crumbled(out, draw(pose)[0].view, pose)] if pose.dust else out


def inked(out, much, by, up):
    """So much of him is nothing but ink yet (from the top down), or again (from the ground up). The border runs."""
    boxes = [b for _, _, mk in out if (b := mk.getbbox())]
    top, low = min(b[1] for b in boxes), max(b[3] for b in boxes)
    for _, ink, mk in out:
        tone, there = ink.load(), mk.load()
        for x in range(W):
            run = 2.4 * math.sin(.9 * x) + 1.7 * math.sin(2.3 * x + 1)
            edge = top + (low - top) * (much if up else 1 - much) * 1.08 - (3 if up else 3) + run * (0 < much < 1)
            for y in range(top, low):
                if there[x, y] and (y < edge if up else y > edge):
                    tone[x, y] = ord(by[chr(tone[x, y])])
    return out


# ---- the six cracks: where a friend's blow has gone through him, seen from before and from behind
SIX = [(lambda p: p.chest()(6.4, 3.8, 11.0), lambda p: p.chest()(-6.9, 4.6, 12.4)), (lambda p: p.chest()(6.4, -4.0, 7.6), lambda p: p.chest()(-6.8, -4.6, 8.0)),
       (lambda p: _cloth(p, 1.15, .52), lambda p: _cloth(p, 2.55, .56)), (lambda p: _cloth(p, -1.2, .44), lambda p: _cloth(p, -2.5, .48)),
       (lambda p: mix(*p.arm(-1)[:2], .5), lambda p: mix(*p.arm(-1)[:2], .5)), (lambda p: p.chest()(5.4, 1.0, 3.0), lambda p: p.chest()(-6.6, 1.2, 3.4))]
LIGHTS, DYING = 'GHIJKL', '!#$%&*'
# what each looks like: a forked line of light, one pixel wide, round the place itself
LINES = [['..#...', '..#.#.', '.###..', '..##..', '.#..#.', '#...#.'], ['....#.', '#..#..', '.###..', '..##..', '..#.#.', '.#...#'], ['.#....', '.##...', '..##.#', '.#.##.', '#...#.', '....#.'],
         ['...#..', '#..#..', '.###..', '..#.##', '..#...', '.#....'], ['..#..', '..#..', '.###.', '.#.#.', '#..#.', '...#.'], ['..#...', '#.##..', '.##.#.', '..##..', '..#.#.', '.#....']]
CRACKS = [[(i - 2, j - 3) for j, row in enumerate(rows) for i, c in enumerate(row) if c == '#'] for rows in LINES]


def _cloth(p, a, t):
    """A place on the skirts of his coat."""
    i = next(i for i, r in enumerate(SKIRT) if r[0] >= t)
    r = mix(SKIRT[i - 1], SKIRT[i], (t - SKIRT[i - 1][0]) / (SKIRT[i][0] - SKIRT[i - 1][0]))
    return hung(p, level(p.hips(), .5), math.cos(a), math.sin(a), t, r)


def seen_at(v, q):
    x, z = v.at(*q)
    return near(CX + x), near(GY - 1 - z)


# ---- and he crumbles, as ink does that has dried: he falls apart into plates, and between them is the light of those who struck him
PLATE_ = 6.6


def _hash(*n):
    return (math.sin(sum(k * w for k, w in zip(n, (127.1, 311.7, 74.7)))) * 43758.5453) % 1


def crumbled(out, v, pose):
    p = Part(canvas(), 'flakes', edge=None, crease=False)
    d = pose.dust
    if d > .08:
        out = inked(out, min(1, (d - .08) / .16), MATTE, up=False)
    pic = {}
    for _, ink, mk in out:
        tone, there = ink.load(), mk.load()
        for y in range(H):
            for x in range(W):
                if there[x, y]:
                    pic[x, y] = chr(tone[x, y])
    points = [seen_at(v, (front if v.near(*[a - b for a, b in zip(front(pose), pose.chest().o)][:2]) > 0 else back)(pose)) for front, back in SIX]

    def plate(x, y):
        """Which plate that is, and how near its rim."""
        gx, gy = int(x // PLATE_), int(y // PLATE_)
        ds = sorted((math.hypot(x - (i + .15 + .7 * _hash(i, j)) * PLATE_, 1.15 * (y - (j + .15 + .7 * _hash(j, i, 3)) * PLATE_)), i, j) for i in range(gx - 1, gx + 2) for j in range(gy - 1, gy + 2))
        return ds[0][1:], ds[1][0] - ds[0][0]
    floor = GY - 1
    mid = sum(x for x, _ in pic) / len(pic)
    plates = {}
    for (x, y), ch in pic.items():
        key, rim = plate(x, y)
        plates.setdefault(key, []).append((x, y, ch, rim))
    for key, px in sorted(plates.items(), key=lambda o: -o[0][1]):
        cx, cy = sum(q[0] for q in px) / len(px), sum(q[1] for q in px) / len(px)
        nearest = min(range(6), key=lambda i: math.dist((cx, cy), points[i]))
        far = math.dist((cx, cy), points[nearest])
        light, dim = LIGHTS[nearest], DYING[nearest]
        starts = .38 + .22 * _hash(*key, 5) + .12 * (1 - clamp((floor - cy) / 70, 0, 1))
        n = (d - starts) / .085                     # so many drawings it has been falling
        if n > 0:
            if n > 5 or len(px) < 4:
                continue
            dy = near(min(4.6 * n * n + n, floor - cy))
            dx = near((cx - mid) * .05 * n)
            if dy >= floor - cy - 1.5:
                continue
            for x, y, ch, rim in px:
                if rim > 1.0 + .5 * n and 0 <= x + dx < W and y + dy <= floor + 2:
                    _set(p, x + dx, y + dy, ch if rim > 1.9 or n > 2.2 or _hash(x, y) > .55 else light if n < 1.1 else dim)
        else:
            grown = clamp((d * 190 - far) / 8, 0, 1)    # the cracks run out from where he was struck
            for x, y, ch, rim in px:
                wide = grown * (.9 if d < .3 else 1.15)
                _set(p, x, y, light if rim < wide * (.8 if d < .3 else .72) else dim if rim < wide * 1.35 else ch)
    fallen = clamp((d - .42) / .5, 0, 1)                # and what has come down lies there in flakes
    for i in range(int(46 * fallen)):
        r = 25 * _hash(i, 1) ** .7 * (1 if _hash(i, 2) > .5 else -1)
        x, y = near(mid + r), near(floor + 1 - 5 * _hash(i, 3) + 3 - 4 * (1 - abs(r) / 25) * fallen)
        for k, ch in enumerate(('ab', 'cb', 'ba', 'acb', 'bcba', 'cbba')[int(6 * _hash(i, 4))]):
            _set(p, x + k, y, ch)
            if i % 3:
                _set(p, x + k, y + 1, 'o' if k else 'a')
    p.view = v
    (name, ink, mk), = compose([p], DARK, seal=0)
    return name, ink, mk


def _set(p, x, y, ch):
    if 0 <= x < W and 0 <= y < H:
        p.ink.putpixel((x, y), ord(ch))
        p.mask.putpixel((x, y), 255)
        p.kept.putpixel((x, y), 255)


def ink(draw, pose):
    return flat(layers(draw, pose), PAL)
