"""The dune shades: guards of the caravans that never came out of the Cinder Desert. The sand has gone over them so often that they move as it does. The scarf is still the ochre of their guild, and the two knives are sharp."""
from .drawing import OCHRE, SMOKE, arm, bent, cape, eyes, grip_of, hose, jag, leg, loft, math, pad, ring, rod, skirt, skull, tones, torso, worn
from .poses import TAU, _with, chain, hurt, idle, standing, walk
from .skeleton import EYES, Build

BOOT = tones('wx', .1)
BUILD = Build(hip=6.0, thigh=2.9, shin=2.8, wide=1.6, neck=5.4, skull=3.7, shoulder=(-.1, 3.0, 4.2), upper=3.2, lower=3.1, feet=((-1.1, 2.1, 0, 0, 20), (1.3, -2.0, 0, 0, -12)), hands=((1.5, 4.8, .2), (1.7, -4.8, .0)))
ROBE = [ring(t, a, b, c, n=18) for t, a, b, c in ((-1.3, 2.4, 2.3, 2.6), (.6, 2.3, 2.2, 2.6), (2.8, 2.7, 2.5, 3.2), (4.4, 2.1, 2.1, 2.8), (5.2, 1.4, 1.4, 1.9))]
HEM = [ring(t, a, b, c, n=26) for t, a, b, c in ((-4.4, 3.3, 3.5, 3.7), (-2.2, 2.7, 2.8, 3.1), (.2, 2.4, 2.3, 2.7))]
WRAP = [ring(t, a, a, b, n=26) for t, a, b in ((-4.2, 2.6, 3.0), (-3.0, 3.6, 3.8), (-1.6, 4.1, 4.2), (.4, 4.1, 4.2), (.9, 4.9, 5.0), (2.1, 5.2, 5.3), (3.3, 4.5, 4.6), (4.3, 2.8, 2.9), (4.8, .6, .6))]
SHAWL = [ring(t, a, b, c, n=24) for t, a, b, c in ((-1.8, 3.4, 3.4, 4.2), (-.2, 3.1, 3.2, 3.8), (1.4, 2.0, 2.2, 2.4))]
HELD = dict(long=7.6, back=1.6, head=6.4, tall=5.8, sides=(1, -1))
SPEED = 50
STAND = standing(BUILD, way=(34, -30), off=(34, -20), lean=7.0, nod=4.0)
SURE = {v: {'sure': 1} for v in EYES}               # (its knives are where the turn has them)
DEVIL = dict(tell=480, wind='spin_windup', play='spin', loop=1, does='runs', shape='lane', len=156, w=22, run=360, dmg=24, push=14, trail='mob-devil', shake=1, ms=430)
FIGHT = dict(name='Dune shade', role='Whirls', hp=1350, game_hp=46, speed=SPEED, r=6, top=27, rest=[700, 1300], moves=[
    dict(id='devil', name='Dust Devil', far=170, near=40, every=[3800, 5600], beats=[DEVIL, dict(DEVIL, tell=330), dict(DEVIL, tell=330), dict(tell=1, play='dizzy', loop=1, does='rests', ms=900)],
         says=['it draws in its arms and turns on the spot; a broad red lane through Lio', 'it whirls along it in a pillar of sand, both knives out: 24; and again, and again, each time straight at him', 'out of the lane sideways, three times; then it is dizzy for a second: go']),
    dict(id='cross', name='Crossed Knives', far=36, near=0, every=[0, 0], beats=[dict(tell=380, wind='cross_windup', play='cross', does='strike', shape='fan', r=33, half=62, go=12, dmg=26, push=9, fx='mob-cross', ms=420)],
         says=['both its knives go back', 'they cross in front of it: 26', 'any blow stops it'])],
    card=dict(where='The Cinder Desert, along the old caravan road', group=3, look='A guard of one of the caravans that never came out again. The sand has gone over it so often that it moves as the sand does. Only the eyes show in the ochre scarf of its guild; and both knives are still sharp.'))


def cross_():
    """Both knives go back (2), and cross in front of it (1), all the way through (2), and home (1)."""
    s = STAND
    on = dict(rf=(3.2, 2.0, 0, 0, 12), lf=(-2.6, -2.0, 0, -28, -24), seen={})
    return [
        _with(s, at=(-.6, 0, -.2), lean=0, nod=6, rh=(-1.2, 6.2, 9.8), lh=(-1.2, -6.2, 9.8), way=(112, 16), off=(112, 16), flow=.1, wind=(.2, 0, 0), seen={}),
        _with(s, at=(-1.0, 0, -.4), lean=-6, nod=8, rh=(-2.4, 6.0, 10.6), lh=(-2.4, -6.0, 10.6), way=(130, 24), off=(130, 24), eyes='wide', flow=.3, wind=(.3, 0, 0), seen={}),
        _with(s, at=(2.2, 0, -.8), lean=26, nod=8, rh=(5.4, -.6, 8.6), lh=(5.2, .6, 6.8), way=(-26, 2), off=(-26, -6), eyes='wide', flow=.5, wind=(-.9, 0, .3), **on),
        _with(s, at=(2.6, 0, -1.0), lean=28, nod=10, rh=(3.6, -4.2, 7.4), lh=(3.4, 4.2, 6.2), way=(-70, -8), off=(-70, -14), eyes='wide', flow=.7, wind=(-.3, 0, .4), **on),
        _with(s, at=(2.3, 0, -.9), lean=24, nod=9, rh=(3.2, -4.4, 7.2), lh=(3.0, 4.4, 6.0), way=(-76, -10), off=(-76, -16), flow=.9, wind=(0, 0, .2), **on),
        _with(s, at=(.8, 0, -.3), lean=12, nod=6, flow=.1, seen={}),
    ]


def spin():
    """It winds itself up (2); then a quarter of a turn with every drawing (4)."""
    s = STAND
    on = lambda turn, **kw: _with(s, **{**dict(turn=turn, at=(.4, 0, .5), lean=5, nod=8, rh=(.6, 7.6, 9.4), lh=(.6, -7.6, 9.4), way=(78, 4), off=(78, 4), rf=(-.6, 1.0, 0, -40, 10), lf=(.8, -1.0, .8, -30, -10), eyes='wide', wind=(0, .9, .8), seen=SURE), **kw})
    return [
        _with(s, turn=20, at=(-.2, 0, -.9), lean=14, nod=10, twist=20, look=-30, rh=(2.4, 1.4, 8.4), lh=(2.2, -2.0, 7.4), way=(-40, 34), off=(-30, 30), flow=.2, seen={}),
        _with(s, turn=34, at=(-.4, 0, -1.5), lean=20, nod=12, twist=32, look=-44, rh=(2.4, .6, 8.0), lh=(2.0, -1.4, 7.0), way=(-52, 30), off=(-40, 26), eyes='wide', flow=.4, wind=(.2, .3, 0), seen={}),
        on(-30, flow=.0), on(-120, flow=.25, tilt=-3), on(-210, flow=.5), on(-300, flow=.75, tilt=3),
    ]


def dizzy():
    """Everything goes round for a while yet."""
    s = STAND
    out = []
    for i in range(6):
        x, y = math.cos(TAU * i / 6), math.sin(TAU * i / 6)
        out.append(_with(s, at=(.9 * y, 1.1 * x, -.6), lean=10 + 7 * y, tilt=9 * x, nod=14, cock=16 * x, look=10 * y, rh=(1.4 + y, 5.4 + x, 5.2), lh=(1.0 - y, -5.4 + x, 5.6), way=(50, -52), off=(50, -48), rf=(-1.2, 2.8, 0, 0, 30), lf=(1.4, -2.7, 0, 0, -26), eyes='low', flow=i / 6, wind=(.2 * y, .4 * x, 0), seen={}))
    return out


def death():
    """The sand that it was runs out from under the scarf."""
    s = STAND
    top = BUILD.hip + 1 + BUILD.neck + BUILD.skull + 1.0
    away = dict(at=(-2.6, 0, .4), lean=-24, nod=-20, cock=18, twist=12, rf=(.6, 2.4, .8, 26, 20), lf=(-1.6, -2.4, .2, 0, -20), rh=(-.4, 5.6, 9.6), lh=(-.2, -5.6, 9.2), eyes='shut', wind=(.7, 0, .6), seen={})
    held = lambda *a: {'held': a, 'left held': (a[0], -a[1] - 1, *a[2:4], 180 - a[4], a[5])}
    return [
        _with(s, at=(-1.8, 0, .2), lean=-22, nod=-20, cock=12, rf=(.8, 2.2, .8, 24, 20), lf=(-1.2, -2.2, 0, 0, -14), rh=(1.0, 5.4, 10.0), lh=(1.2, -5.2, 9.6), eyes='hurt', wind=(.9, 0, .4), seen={}),
        _with(s, **away, melt=.16, loose=held(-1, 8.0, 1, 13.6, 70, 0)),
        _with(s, **away, melt=.36, loose={**held(-1, 9.2, 1.5, 11.0, 0, 0), 'hat': (-3.6, 0, 0, top + 2.4, 0, -10, 10)}),
        _with(s, **away, melt=.6, loose={**held(-1, 10.0, 2, 5.4, -60, 0), 'hat': (-3.6, 0, 0, 8.6, 0, -20, 14)}),
        _with(s, **away, melt=.84, loose={**held(-1, 11.2, 2, 1.0, 10, 1), 'hat': (-3.4, 0, 0, 2.2, 0, -10, 10)}),
        _with(s, **away, melt=1.1, loose={**held(-1, 11.4, 2, 1.8, -4, 1), 'hat': (-3.2, .4, 0, .3, 0, 4, -6)}),
        _with(s, **away, melt=1.1, loose={**held(-1, 11.6, 2, .8, 4, 1), 'hat': (-3.2, .4, 0, -.2, 0, 0, 0)}),
    ]


def actions():
    one, two = cross_(), spin()
    return {
        'idle': (idle(STAND), 208), 'walk': (walk(STAND, SPEED, lean=13, arms=.9, high=2.4, wide=1.9), 83),
        'cross_windup': (chain(one[:2], STAND), 125), 'cross': (chain(one[2:], one[1]), 83),
        'spin_windup': (chain(two[:2], STAND), 167), 'spin': (chain(two[2:], loop=True), 83), 'dizzy': (chain(dizzy(), loop=True), 125),
        'hurt': (hurt(STAND), 83), 'death': (chain(death(), STAND), 83)}


def knife(e, pose, side):
    """As long as its forearm, and bent like a new moon."""
    part = 'held' if side > 0 else 'left held'
    snap, at, way, g = grip_of(e, pose, side)
    if part not in pose.loose:
        a, b = e.px(at(3.0)), e.px(tuple(p + 4 * q for p, q in zip(at(3.0), g)))
        if (b[0] - a[0]) * (a[0] - e.px(pose.chest().o)[0]) + .4 * (b[1] - a[1]) < 0:
            g = tuple(-q for q in g)
    e.lay(part, rod(e, at(-1.6), at(1.2), ((0, .85), (.3, .65), (1, .7)), snap, n=8), lambda s: 'D' if s.t < .7 else 'y' if s.light > .2 else 'w')
    e.lay(part, rod(e, tuple(p - 1.3 * q for p, q in zip(at(1.4), g)), tuple(p + 1.3 * q for p, q in zip(at(1.4), g)), ((0, .6), (1, .6)), snap, n=6), lambda s: 'D' if s.light > 0 else 'C')
    bent(e, at, g, [(1.6, 0), (3.2, -.45), (4.8, -.2), (6.2, .8), (7.2, 2.2), (7.6, 3.2)], [.8, .95, 1.0, .85, .55, .2], snap, lambda s: 'p' if s.light > .5 else 'n' if s.light > -.1 else 'm', part)


def draw(e, pose):
    torso(e, pose, ROBE, lambda s: '5' if s.t < -.1 else 'w' if abs((s.a + 8 * s.t) % 360 - 30) < 7 and s.t < 3.6 else SMOKE(s, .02))
    skirt(e, pose, HEM, lambda s: None if abs(s.a) < 8 and s.t < -.8 or s.t < -4.4 + 1.7 * jag(s.a + 14, 36) else '6' if s.t > -.8 and s.light > -.1 else '5' if s.t > -.8 else SMOKE(s, .16 * math.sin(math.radians(s.a) * 5)), wave=.55)
    for side in (1, -1):
        leg(e, pose, side, lambda s: SMOKE(s, -.15), BOOT, thick=(1.45, 1.3), shoe=(2.6, 1.3, 1.5), shaft=2.6)
        arm(e, pose, side, SMOKE, lambda s: SMOKE(s, .3), cuff=lambda s: OCHRE(s, -.2), thick=(1.35, 1.25), big=1.45)
        pad(e, pose, side, 1.75, lambda s: SMOKE(s, .1), out=-.2, up=.2)
    c = pose.chest()
    if 'hat' not in pose.loose:
        e.lay('shawl', loft(e, type(c)(c(0, 0, 4.4), c.f, c.r, c.u), SHAWL, e.chest_snap, caps=False), lambda s: None if s.t < -1.8 + 1.4 * jag(s.a, 40) else OCHRE(s, -.12 + .14 * math.sin(math.radians(s.a) * 4)))
        cape(e, pose, ((0, 1.0, .5, .4), (3.4, 1.5, .5, 1.4), (7.4, 1.2, .4, 2.6)), lambda s: '5' if s.t < -6.6 else OCHRE(s, .1 if s.p[1] > 0 else -.15), part='tail', at=(-2.4, .6, 7.6), most=4.6)
    skull(e, pose, 3.9, lambda s: 'v')
    f, snap = worn(e, pose)
    away = 'hat' in pose.loose                      # (what is left of it is the scarf, in a heap)
    if away:
        e.lay('hat', hose(e, [f(1.5, 2.5, 1.0), f(2.6, 5.4, .8), f(1.6, 8.0, .7), f(2.8, 10.2, .6)], [1.5, 1.4, 1.2, .8], (0, 0, 1), snap, n=8), lambda s: OCHRE(s, -.2))
    e.lay('hat', loft(e, f, WRAP, snap), lambda s: None if s.t < .4 and away or abs(s.a) < 80 and -2.2 < s.t < .9 else '5' if abs(s.t - 2.2 - .9 * math.sin(math.radians(s.a + 40))) < .28 else OCHRE(s, .1) if s.t > .9 else OCHRE(s, -.34 + .12 * math.sin(.05 * s.a)))
    eyes(e, pose, spots={0: ((-3, 0), (1, 0)), 1: ((-1, 0), (2, 0)), 2: ((2, 0),)}, looks={'open': ('ji', 'ih'), 'low': ('hh',), 'shut': ('gg',), 'wide': ('jj', 'ih'), 'hurt': ('i.', '.i')}, drop=2)
    for side in (1, -1):
        if ('held' if side > 0 else 'left held') not in pose.gone:
            knife(e, pose, side)
