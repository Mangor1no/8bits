"""The silent ghosts: citizens of Concord, of all its six peoples, as they were on the night the city went out. They are still shouting what they shouted then, and nobody has heard a word of it. Their sashes have kept
the colours of their peoples' Beacons."""
from .drawing import SMOKE, TAU, Frame, across, arm, ball, eyes, fallen, hose, loft, math, ring, skull, tones, torso, worn
from .poses import _with, chain, hurt, standing
from .skeleton import Build

THINGS = ('sash',)                                  # (what doesn't burn)
LOOKS = 'man', 'dwarf', 'orc', 'mer', 'beast', 'elf'    # the six peoples: a sheet for each (sheets.py)
LOOK = 'man'
PAL = {ch: tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for ch, c in zip('STUVFGHIklmnp', (
    '#4A4B88', '#767DBC', '#A9B3E4', '#E3E9FF',                                                # a ghost: pale and cold
    '#5E2F52', '#AC5880', '#EC92AA', '#FFD6DC',                                                # the conch's colour
    '#1C2B4E', '#2B558C', '#4C93CC', '#93D5F3', '#E8FBFF'))}                                   # the frost's
SASH = {'man': 'CDE', 'dwarf': 'stu', 'orc': 'mnp', 'mer': 'GHI', 'beast': '234', 'elf': 'PQR'}
PALE = tones('STUV', -.4, .0, .62)
BUILD = Build(hip=7.6, thigh=2.0, shin=2.0, neck=4.9, skull=3.8, shoulder=(-.1, 2.8, 3.8), upper=3.0, lower=3.0, hands=((3.2, 4.2, .4), (3.4, -4.2, .0)))
ROBE = [ring(t, a, b, c, n=18) for t, a, b, c in ((-1.4, 2.7, 2.6, 2.9), (.6, 2.5, 2.4, 2.8), (2.8, 2.6, 2.5, 3.3), (4.2, 2.2, 2.2, 2.9), (5.2, 1.4, 1.4, 1.8))]

SPEED = 44
STAND = standing(BUILD, lean=7.0, nod=-6.0, wind=(-.4, .1, .1))
PASS = dict(tell=430, wind='pass_windup', play='pass', loop=1, does='runs', shape='lane', len=106, w=17, run=330, dmg=20, push=5, trail='mob-chill', ms=400)
FIGHT = dict(name='Silent ghost', role='Goes through him', hp=1300, game_hp=42, speed=SPEED, r=5, top=27, rest=[700, 1300], moves=[
    dict(id='hush', name='Hush', far=104, near=0, every=[4600, 6600], beats=[
        dict(tell=640, wind='hush_windup', play='hush', loop=1, does='rolls', shape='ring', r=100, first=34, w=16, n=2, gap=430, roll=640, dmg=26, push=12, fx='mob-hush', shake=1, ms=1120)],
        says=['it puts its hands to its ears and curls up; a big red ring round it', 'it shouts, and two rings of silence roll out, one after the other: 26 each', 'a Step through each of them; or right up to it: at its feet one hears nothing either']),
    dict(id='pass', name='Through Him', far=66, near=0, every=[0, 0], beats=[PASS, dict(PASS, tell=300)],
         says=['it draws back, and its arms reach for him; a broad red lane', 'it goes right through Lio: 20; turns round, and comes back the same way', 'sideways, and once more; any blow stops it'])],
    card=dict(where='Concord, on the night it went out', group=4, look='The citizens of Concord, of all six peoples. They are still shouting what they shouted that night, and nobody has heard a word of it. Their sashes have kept the colours of their Beacons.'))


def idle_():
    """It hangs there, looks for somebody to one side and to the other, and shouts."""
    out = []
    for i in range(6):
        a = TAU * i / 6
        out.append(_with(STAND, at=(0, .3 * math.cos(a), .7 * math.sin(a)), look=(0, 14, 22, 0, -16, -22)[i], cock=(0, 3, 5, 0, -3, -5)[i], hang=.5 * math.cos(a), flow=i / 6, mouth=(1, 1, 2, 1, 1, 2)[i]))
    return chain(out, loop=True)


def drift():
    out = []
    for i in range(6):
        a = TAU * i / 6
        out.append(_with(STAND, at=(.8, .6 * math.sin(a), .5 * math.cos(2 * a)), lean=22, nod=8, twist=5 * math.sin(a), look=-5 * math.sin(a), flow=i / 6, wind=(-2.0, .3 * math.sin(a), .35), mouth=(1, 2)[i // 3],
                         rh=(5.2, 3.4 + .4 * math.sin(a), 11.6), lh=(5.6, -3.2 + .4 * math.sin(a), 10.8)))
    return chain(out, loop=True)


def through():
    """It gathers itself (2), and goes (2, as long as it can make itself, both arms ahead)."""
    s = STAND
    go = lambda i: _with(s, at=(2.0, 0, .6 + .3 * i), lean=54, nod=-12, rh=(12.8, 2.2 - .4 * i, 11.4), lh=(12.6, -2.4 + .4 * i, 10.4), wind=(-4.2, .5 * (-1) ** i, 1.0), eyes='wide', mouth=3, flow=.3 + .5 * i, seen={})
    return [
        _with(s, at=(-1.4, 0, .4), lean=-8, nod=6, rh=(.8, 4.8, 12.4), lh=(1.0, -4.8, 11.8), wind=(-.2, 0, -.2), mouth=1, eyes='low', flow=.1, seen={}),
        _with(s, at=(-2.8, 0, .9), lean=-18, nod=2, rh=(-1.0, 5.2, 13.6), lh=(-.8, -5.2, 13.0), wind=(.6, 0, -.2), mouth=2, eyes='wide', flow=.3, seen={}),
        go(0), go(1),
    ]


def hush():
    """Its hands go to its ears, and it curls up (3); then everything of it flies open (2, and they tremble)."""
    s = STAND
    shut = lambda k, **kw: _with(s, at=(-.4, .25 * (-1) ** int(k * 3), -1.6 * k), lean=9 + 15 * k, nod=6 + 18 * k, rh=(1.6 + .6 * k, 4.2, 15.2 - 2.4 * k), lh=(1.6 + .6 * k, -4.2, 15.2 - 2.4 * k), wind=(-.2, 0, -.4 * k), eyes='shut', mouth=0, seen={}, **kw)
    out = lambda i: _with(s, at=(-.6, 0, 1.6 + .4 * i), lean=-14, nod=-20, cock=3 * (-1) ** i, rh=(-1.8, 6.4, 12.6 + .5 * i), lh=(-1.6, -6.4, 12.6 - .5 * i), wind=(.2, 0, -.5), eyes='wide', mouth=4, flow=.7 + .5 * i, seen={})
    return [shut(.4, flow=.1), shut(.8, flow=.3), shut(1.0, flow=.5), out(0), out(1)]


def death():
    """It breathes out at last; and the sash comes down."""
    s = STAND
    away = lambda k, **kw: _with(s, at=(-1.4 - k, 0, .6 + 1.4 * k), lean=-10, nod=-16, rh=(.4, 5.0, 11.0 + k), lh=(.6, -5.0, 10.6 + k), wind=(.3, 0, .8), eyes='shut', mouth=0, seen={}, **kw)
    return [
        _with(s, at=(-1.8, 0, .3), lean=-20, nod=-24, cock=10, rh=(1.0, 5.6, 12.6), lh=(1.2, -5.4, 12.0), wind=(.8, 0, .3), eyes='hurt', mouth=3, seen={}),
        away(.2, melt=.14, loose={'sash': (.4, .6, .6, 9.4, 0, 0, 24)}),
        away(.6, melt=.32, loose={'sash': (.8, -1.0, .8, 7.2, 20, 14, -20)}),
        away(1.0, melt=.54, loose={'sash': (1.0, .8, 1, 4.6, -10, -10, 22)}),
        away(1.5, melt=.8, loose={'sash': (1.0, -.4, 1, 2.2, 10, 40, -10)}),
        away(2.0, melt=1.1, loose={'sash': (1.0, 0, 1, .7, 0, 78, 0)}),
        away(2.0, melt=1.1, loose={'sash': (1.0, 0, 1, .5, 0, 84, 0)}),
    ]


def actions():
    one, two = through(), hush()
    return {
        'idle': (idle_(), 167), 'walk': (drift(), 83),
        'pass_windup': (chain(one[:2], STAND), 150), 'pass': (chain(one[2:], one[1]), 83),
        'hush_windup': (chain(two[:3], STAND), 167), 'hush': (chain(two[3:], two[2]), 83),
        'hurt': (hurt(STAND, far=1.8, rf=None, lf=None, mouth=2), 83), 'death': (chain(death(), STAND), 83)}


# ---- who it was
MOUTHS = {0: ('vv',), 1: ('vv',), 2: ('vv', 'vv'), 3: ('.v.', 'vvv', 'vvv'), 4: ('.v.', 'vvv', 'vvv', '.v.')}
LOOKING = {'open': ('Tv', 'vv'), 'low': ('vv',), 'shut': ('SS',), 'wide': ('vv', 'Vv', 'vv'), 'hurt': ('v.', '.v')}
CAP = [ring(t, a, b, c, n=20, at=(o, 0)) for t, a, b, c, o in ((-.6, 3.2, 4.3, 4.3, -.5), (1.2, 3.6, 4.4, 4.4, -.2), (2.8, 3.2, 3.9, 3.7, -.2), (4.2, 1.6, 2.2, 1.9, -.3))]
BERET = [ring(t, a, a, a * 1.06, n=20, at=(-.2, .5 * k)) for t, a, k in ((.0, 4.1, 0), (.5, 5.0, .4), (1.7, 5.1, 1.0), (2.7, 3.3, 1.6), (3.0, .6, 1.8))]
BEARD = [ring(t, a, .2, c, n=16, at=(o, 0)) for t, a, c, o in ((-9.0, .5, .9, 2.4), (-7.0, 1.2, 2.2, 2.2), (-4.8, 1.8, 3.4, 1.6), (-2.4, 2.2, 4.1, 1.4), (-.4, 1.4, 4.3, 1.5))]
HAIR = tones('KLMN', -.3, .1, .55)


def strands(e, pose, roots, thick, paint, part='hair', lag=1.0):
    """Hair, ears, what else is long and soft on a head: from place to place in the head's own measures; its loose end comes after it."""
    f, snap = worn(e, None)
    late = pose.lag(1.3, lambda p: p.head().o, 2.4)
    w = pose.wind
    for points in roots:
        n = len(points) - 1
        q = [tuple(p + lag * (i / n) ** 1.5 * (d + .9 * a) for p, d, a in zip(f(*pt), late, w)) for i, pt in enumerate(points)]
        e.lay(part, hose(e, q, thick, across(e, (0, 0, 1)), snap, n=8), paint)


def who(e, pose):
    f, snap = worn(e, None)
    lay = lambda part, rings, paint, at=(0, 0, 0), **kw: e.lay(part, loft(e, Frame(f(*at), f.f, f.r, f.u), rings, snap, **kw), paint)
    both = lambda *pts: [[(a, s * b, c) for a, b, c in pts] for s in (1, -1)]
    parted = lambda paint, wide, brow: lambda s: None if abs(s.a) < wide and s.t < brow else paint(s)
    if LOOK == 'man':                               # a citizen of Aurel, in his good beret
        lay('hair', CAP, parted(HAIR, 72, 3.4))
        g = Frame(f(-1.3, 0, 3.4), f.f, f.r, f.u).turned(pitch=-17, roll=8)
        e.lay('hat', loft(e, g, BERET, snap), lambda s: 'J' if s.cap < 0 else HAIR(s, .1))
    elif LOOK == 'dwarf':                           # all beard
        lay('hair', CAP[:3] + [ring(3.6, 2.2, 2.9, 2.6, n=20, at=(-.4, 0))], parted(HAIR, 76, 3.3))
        lay('beard', BEARD, lambda s: 'O' if s.t < -7.2 else 'D' if s.t < -6.4 else HAIR(s, .12 + .25 * math.sin(2.6 * s.p[1])))
    elif LOOK == 'orc':                             # all his hair in one tail, and two short tusks
        lay('hair', CAP, parted(HAIR, 80, 3.4))
        strands(e, pose, [((-3.0, 0, 1.4), (-4.8, 0, 1.0), (-5.6, .3, -1.6), (-5.6, .5, -5.0))], [1.1, 1.5, 1.4, .4], lambda s: HAIR(s, .2))
        strands(e, pose, both((-.2, 3.4, -.2), (-.9, 5.0, .2), (-1.6, 6.0, .0)), [1.3, 1.1, .4], lambda s: PALE(s, -.45), part='ears', lag=.3)
        e.lay('head', ball(e, f(1.5, 0, -2.0), 2.9, snap, n=12), lambda s: PALE(s, -.5))
    elif LOOK == 'mer':                             # a fin from the brow to the nape, and fins for ears
        coral = lambda k: lambda s: 'I' if s.light > .7 - k else 'H' if s.light > .15 - k else 'G' if s.light > -.4 - k else 'F'
        lay('fin', [ring(t, a, b, .7, n=14, at=(-.9, 0)) for t, a, b in ((-1.0, .5, 4.6), (1.8, 3.0, 5.4), (4.0, 3.2, 5.4), (5.2, 1.8, 4.9), (6.4, .3, 3.8))], coral(0))
        strands(e, pose, both((-.2, 3.4, -.4), (-1.0, 5.2, -.2), (-2.2, 6.4, -1.2)), [1.5, 1.3, .4], coral(.1), part='ears', lag=.5)
    elif LOOK == 'beast':                           # ears that hang, and a muzzle
        fur = lambda k: lambda s: HAIR(s, k)
        lay('hair', CAP, parted(fur(.25), 66, 3.2))
        strands(e, pose, both((-.3, 3.2, 3.0), (-.1, 4.9, 2.2), (.1, 5.2, -.4), (.3, 5.0, -3.0)), [1.0, 1.6, 1.7, .9], fur(-.05), part='ears', lag=.7)
        e.lay('head', ball(e, f(3.2, 0, -1.5), 1.7, snap, n=10), lambda s: PALE(s, .3))
    else:                                           # long hair, long ears
        silver = lambda s: 'O' if s.light > .35 else 'N' if s.light > -.35 else 'M'
        lay('hair', CAP, parted(silver, 66, 3.5))
        strands(e, pose, [[(-2.4, k, 1.4), (-3.4, k * 1.1, -2.6), (-4.4, k * 1.2, -6.6), (-5.2, k * 1.1, -10.0)] for k in (-2.4, 0, 2.4)], [1.6, 1.7, 1.4, .4], silver)
        strands(e, pose, both((.4, 3.4, 1.6), (.9, 4.1, -1.4), (1.3, 4.1, -4.4), (1.3, 3.8, -7.4)), [.7, .95, .9, .3], silver, lag=.6)
        strands(e, pose, both((-.4, 3.5, -.4), (-1.4, 5.4, .5), (-2.6, 7.2, 1.0)), [.95, .7, .2], PALE, part='ears', lag=.2)


def sash(e, pose):
    """What is left of it: a broad band, thrown over the shoulder."""
    dark, mid, lit = SASH[LOOK]
    f, snap = fallen(e, pose, 'sash')
    q = [f(.4 * math.sin(k * 1.4), 1.25 * k, 1.5 * math.sin(k * 1.15 + .4)) for k in range(-4, 5)]
    e.lay('sash', hose(e, q, [.9, 1.2, 1.3, 1.3, 1.3, 1.3, 1.3, 1.2, .9], f.f, snap, n=8), lambda s: lit if s.light > .45 else mid if s.light > -.35 else dark)


def tail(e, pose):
    """It has no feet: what is left of it below the belt runs out in a curl, and every move goes through it from above."""
    h, g = pose.hips(), pose.ground()
    snap = e.hip_snap = e.spot(h.o)
    late, w, n = pose.lag(1.5, lambda p: p.hips().o, 3.4), pose.wind, 7
    q = []
    for i in range(n):
        u = i / (n - 1)
        m = g.way(-1.6 * u * u, 2.1 * u * math.sin(TAU * (pose.flow - .62 * u)), .5 - 7.4 * u + 1.2 * u ** 6)
        q.append(tuple(a + b + c * u + 2.4 * d * u * u for a, b, c, d in zip(h.o, m, late, w)))
    long = sum(math.dist(a, b) for a, b in zip(q, q[1:]))
    e.lay('skirt', hose(e, q, [2.6, 2.9, 2.75, 2.3, 1.7, 1.05, .3], across(e, (0, 0, 1)), snap, n=16), lambda s: SMOKE(s, .3) if s.t > .86 * long else 'S' if s.t > .68 * long and s.light < .55 else PALE(s, -.3 * s.t / long))


def draw(e, pose):
    dark, mid, lit = SASH[LOOK]

    def cloth(s):
        band = (s.a + 13 * s.t) % 360
        if 'sash' not in pose.loose and (abs(band - 40) < 24 or abs(band - 220) < 24):
            return dark if s.light < -.3 else lit if s.light > .8 else mid
        return PALE(s, -.04)
    torso(e, pose, ROBE, cloth)
    tail(e, pose)
    for side in (1, -1):
        arm(e, pose, side, lambda s: PALE(s, -.02), lambda s: PALE(s, .3), cuff=lambda s: PALE(s, -.3), thick=(1.35, 1.75), big=1.15)
    glow = .5 if LOOK != 'orc' else -.35            # (its face is lit from within, whichever side it turns to us)
    skull(e, pose, 3.9, lambda s: PALE(s, glow) if s.light > -.45 else 'U' if LOOK != 'orc' else 'T')
    who(e, pose)
    eyes(e, pose, spots={0: ((-3, 1), (1, 1)), 1: ((-2, 1), (1, 1)), 2: ((1, 1),)}, looks=LOOKING, on=('head',))
    rows, low = MOUTHS[int(pose.mouth)], -2 if LOOK != 'beast' else -3
    w = len(rows[0])
    eyes(e, pose, spots={0: ((-(w // 2), low),), 1: ((1 - w // 2, low),), 2: ((2 - (w > 2), low),)}, looks=dict.fromkeys(LOOKING, rows), on=('head', 'beard'))
    if LOOK == 'beast':
        eyes(e, pose, spots={0: ((-1, -1),), 1: ((2, -1),), 2: ((4, -1),)}, looks=dict.fromkeys(LOOKING, ('KK',)), on=('head',))
    if LOOK == 'orc':
        eyes(e, pose, spots={0: ((-3, -2), (2, -2)), 1: ((-2, -2), (2, -2)), 2: ((1, -2),)}, looks=dict.fromkeys(LOOKING, ('V', 'V')), on=('head',))
    if 'sash' in pose.loose:
        sash(e, pose)
