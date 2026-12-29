"""The powder imps: the smallest of the shift carried the powder kegs down, because nobody else fitted through the low galleries. One of them was forgotten there, and then there were more. It only wants to get rid of the keg."""
from .drawing import IRON, SIDE, SMOKE, WOOD, Frame, arm, ball, eyes, jag, leg, loft, math, ring, rod, skirt, skull, spark, torso, turned, worn
from .poses import MS, TAU, _with, chain, hurt, standing
from .skeleton import Build

BUILD = Build(hip=3.7, thigh=1.8, shin=1.7, ankle=.7, wide=1.5, neck=1.9, skull=3.7, shoulder=(-.1, 2.3, 2.2), upper=2.9, lower=2.8, feet=((-.8, 1.9, 0, 0, 22), (.9, -1.9, 0, 0, -20)), hands=((3.4, 4.1, -.7), (3.4, -4.1, -.7)))
SHIRT = [ring(t, a, b, c, n=16) for t, a, b, c in ((-1.4, 2.1, 2.1, 2.3), (.4, 2.4, 2.4, 2.6), (1.9, 2.1, 2.2, 2.4), (3.0, 1.4, 1.5, 1.7))]
RAGS = [ring(t, a, b, c, n=22) for t, a, b, c in ((-1.9, 2.6, 2.9, 2.9), (-.7, 2.3, 2.5, 2.6), (.5, 2.1, 2.1, 2.3))]
STAVES = turned((-3.9, 2.4), (-2.6, 3.2), (0, 3.6), (2.6, 3.2), (3.9, 2.4), n=22)
SPEED = 46
RUNS = 112
STAND = standing(BUILD, lean=6.0, nod=2.0, keg=(3.4, 0, 5.4), seen={})
THINGS = 'hat', 'keg', 'fuse', 'spark'
FIGHT = dict(name='Powder imp', role='Runs at him', hp=420, game_hp=14, speed=SPEED, r=5, top=24, keep=[70, 108], rest=[500, 1100], moves=[
    dict(id='fuse', name='Short Fuse', far=400, near=0, every=[0, 0], beats=[
        dict(tell=560, wind='light', play='run', loop=1, does='hunts', speed=RUNS, until=20, turns=300, r=44, ms=2600, steady=1),
        dict(tell=440, wind='hug', winds=1, play='hug', does='bursts', shape='disc', at=0, r=44, dmg=46, push=24, fx='mob-boom', shake=5, foes=1100, steady=1, lock=440, ms=20)],
        says=['it holds the keg over its head, and the fuse is burning', 'it runs at Lio and blows itself up with the keg: 46 to him, and to every shadow that stands in the big circle', 'strike it down before it is there: then the keg lies where it fell, and goes up a moment later, best of all among the others'])],
    last=dict(ms=640, r=44, dmg=34, push=20, foes=1100, fx='mob-boom', shake=5),
    card=dict(where='The Ember Mines, the powder store', group=4, look='The smallest of the shift carried the powder down, because nobody else fitted through the low galleries. One of them was forgotten there, and then there were more. A leather cap, goggles, and a keg as big as the rest of it, which it only wants to be rid of.'))
OVER = (.4, 0, 16.0)                                # the keg over its head


def idle_():
    """The keg is heavy: it sinks, and is hitched up again."""
    low = (0, .3, .6, .9, -.5, -.2)
    return chain([_with(STAND, at=(0, 0, -.4 * low[i]), keg=(3.4, 0, 5.4 - .7 * low[i]), lean=6 - 2 * low[i], hang=-.6 * low[i], look=(0, 0, 0, 16, 0, -14)[i], cock=(0, 2, 4, 0, -4, -2)[i], flow=i / 6) for i in range(6)], loop=True)


def steps(speed, lean, up, keg, hands, **kw):
    """Six quick ones; what it carries bobs after it."""
    stride, out = speed * MS / 1000 * .62, []
    for i in range(6):
        s = math.cos(TAU * i / 6)
        z = (0, 1.0, .4)[i % 3] * up

        def step(side):
            k = (i - (0 if side > 0 else 3)) % 6
            if k < 3:
                return min(3.4, stride) * (1 - k), side * 1.6, 0, (14, 0, -34)[k], side * 14
            f, h, a = ((-1.0, 1.3, -56), (.1, 1.9, -14), (1.0, .8, 18))[k - 3]
            return min(3.4, stride) * f, side * 1.6, h * up, a, side * 14
        bob = (.5, 0, -.5)[i % 3]
        out.append(_with(STAND, rf=step(1), lf=step(-1), at=(.4, .3 * s, z), lean=lean, nod=2, twist=-6 * s, look=5 * s, cock=4 * s, flow=i / 6, wind=(-1.1 * up, .1 * s, .2), star=i,
                         keg=(keg[0] + .4, keg[1] + .4 * s, keg[2] + z + bob), rh=(hands[0], hands[1], hands[2] + z + bob), lh=(hands[0], -hands[1], hands[2] + z + bob), **kw))
    return chain(out, loop=True)


def light():
    """It puts the keg down between its feet, strikes a spark (1), and has it over its head (2)."""
    s = STAND
    return [
        _with(s, at=(-.4, 0, -1.2), lean=26, nod=20, keg=(4.2, 0, 3.2), rh=(3.0, 1.6, 6.6), lh=(3.8, -3.4, 4.4), lit=1, star=0, flow=.1),
        _with(s, at=(-.2, 0, -1.0), lean=10, nod=0, keg=(2.6, 0, 9.6), rh=(2.6, 3.4, 9.4), lh=(2.6, -3.4, 9.4), lit=1, star=1, eyes='wide', flow=.4, wind=(0, 0, -.6)),
        _with(s, at=(0, 0, .3), lean=-4, nod=-8, keg=OVER, rh=(.8, 3.0, 13.6), lh=(.8, -3.0, 13.6), lit=1, star=2, eyes='wide', flow=.7, wind=(0, 0, .5)),
    ]


def hug():
    """There. It doesn't know what to do with it now."""
    s = STAND
    at = lambda k, x, **kw: _with(s, at=(.4, x, -.9), lean=14, nod=-6 + 3 * k, cock=6 * x, keg=(3.6, x, 5.0), rh=(3.4, 3.0 + x, 5.4), lh=(3.4, -3.0 + x, 5.4), rf=(-.6, 2.3, 0, 0, 34), lf=(.7, -2.3, 0, 0, -34), lit=2, star=k, eyes=('wide', 'shut')[k % 2], flow=k / 4, **kw)
    return [at(0, .5), at(1, -.5), at(2, .5), at(3, -.5)]


def death():
    """It lets go of the keg, which rolls once and lies there; and its fuse is burning."""
    s = STAND
    top = BUILD.hip + 1 + BUILD.neck + BUILD.skull + 2.4
    away = dict(at=(-3.4, 0, 1.0), lean=-32, nod=-26, cock=16, rf=(.4, 2.2, 2.2, 36, 24), lf=(-1.8, -2.2, 1.4, 24, -24), rh=(-1.2, 4.6, 8.4), lh=(-1.0, -4.6, 8.2), eyes='shut', wind=(.8, 0, .6), lit=2)
    lies = [
        _with(s, at=(-1.8, 0, .8), lean=-24, nod=-22, cock=12, rf=(.8, 2.0, 1.0, 28, 20), lf=(-1.2, -2.0, .4, 10, -20), rh=(.6, 4.6, 8.4), lh=(.8, -4.6, 8.0), keg=(2.8, 0, 7.4), eyes='hurt', wind=(.9, 0, .4), lit=2),
        _with(s, **away, melt=.2, keg=(3.0, .6, 5.4), loose={'hat': (-4.2, 0, 0, top + 3.0, 0, -30, 24)}),
        _with(s, **away, melt=.44, keg=(3.2, 1.0, 3.4), loose={'hat': (-4.6, 0, 0, top + 1.2, 0, -120, 20)}),
        _with(s, **away, melt=.8, keg=(3.2, 1.2, 4.4), loose={'hat': (-4.8, 0, 0, 6.4, 0, -220, 10)}),
        _with(s, **away, melt=1.1, keg=(3.2, 1.4, 3.3), loose={'hat': (-5.0, 0, 0, .8, 0, -340, 8)}),
        _with(s, **away, melt=1.1, keg=(3.2, 1.4, 3.3), loose={'hat': (-5.0, .4, 0, 1.6, 0, -350, -8)}, flow=.3),
        _with(s, **away, melt=1.1, keg=(3.2, 1.4, 3.3), loose={'hat': (-5.0, .6, 0, .7, 0, -360, 0)}, flow=.6),
    ]
    return [_with(p, star=i) for i, p in enumerate(lies)]


def actions():
    return {
        'idle': (idle_(), 125), 'walk': (steps(SPEED, 14, .8, (3.6, 0, 4.5), (3.4, 4.1, 4.2)), 83),
        'light': (chain(light(), STAND), 167), 'run': (steps(RUNS, 22, 1.3, (1.6, 0, 15.4), (2.2, 3.0, 13.0), lit=1, eyes='wide'), 83), 'hug': (chain(hug(), STAND, loop=True), 83),
        'hurt': (hurt(STAND, far=1.6, rf=(1.2, 1.7, .4, 18, 20), lf=(-1.3, -1.7, 0, 0, -16), keg=(2.4, 0, 6.2)), 83), 'death': (chain(death(), STAND), 83)}


def keg(e, pose):
    """Staves and two hoops, on its side; out of its middle comes the fuse."""
    g = pose.ground()
    f, r, z = pose.keg
    o = g(f, r, z)
    k = Frame(o, (0.0, 0.0, 1.0), g.f, g.r)
    snap = e.spot(o)
    e.lay('keg', loft(e, k, STAVES, snap), lambda s: ('x' if s.p[0] ** 2 + s.p[1] ** 2 > 2.9 or abs(s.p[1]) < .45 else 'y') if s.cap else ('m' if s.light > .6 else 'l' if s.light > .1 else 'k') if 1.75 < abs(s.t) < 2.7 else 's' if abs(s.t) + abs(s.a - 72) / 22 < 1.15 else WOOD(s, .22))
    a, b = tuple(p + q for p, q in zip(o, g.way(0, -3.2, 1.6))), tuple(p + q for p, q in zip(o, g.way(.2, -5.4 + .5 * math.sin(TAU * pose.flow) * bool(pose.lit), 4.6)))
    short = .55 if pose.lit == 2 else 1.0
    b = tuple(p + (q - p) * short for p, q in zip(a, b))
    e.lay('fuse', rod(e, a, b, ((0, .72), (1, .66)), snap, n=6), lambda s: 'H' if s.light > 0 else 'G')
    if pose.lit:
        spark(e, b, pose.star)


def draw(e, pose):
    torso(e, pose, SHIRT, lambda s: SMOKE(s, .05))
    skirt(e, pose, RAGS, lambda s: None if s.t < -1.9 + 1.5 * jag(s.a + 15, 45) else 'a' if s.t > -.2 else SMOKE(s, .0), wave=.25)
    for side in (1, -1):
        leg(e, pose, side, lambda s: SMOKE(s, -.2), lambda s: SMOKE(s, .1), thick=(1.05, 1.0), shoe=(2.1, 1.2, 1.3), shaft=1.4)
        arm(e, pose, side, lambda s: SMOKE(s, .05), lambda s: SMOKE(s, .5), thick=(1.05, 1.0), big=1.4)
    skull(e, pose, 4.1, lambda s: SMOKE(s, -.05))
    g, snap = worn(e, pose, (-.3, 0, 0))
    away = 'hat' in pose.loose
    e.lay('hat', loft(e, g, turned((-2.6, 4.2), (-.6, 4.6), (1.2, 4.5), (2.9, 3.6), (4.1, 1.9), (4.5, .4), n=24), snap, caps=False, inside=True), lambda s: None if s.t < .9 and abs(s.a) < 62 or s.t < -1.4 and not 70 < abs(s.a) < 128 else 'e' if s.t < 1.5 and abs(s.a) < 74 or s.t < -.9 else ('x' if s.light > .3 else 'w') if 1.7 < s.t < 2.6 and abs(s.a) > 44 else 'b' if abs(s.p[1]) < .5 and s.t > 2.6 else SMOKE(s, .22))
    for side in (1, -1):                            # its goggles, pushed up
        e.lay('hat', ball(e, g(4.0, side * 1.75, 2.1), 1.45, snap, n=10), lambda s: 'V' if s.light > .7 else 'T' if s.p[0] > .35 else 'D' if s.light > 0 else 'C')
    keg(e, pose)
    if not away:
        eyes(e, pose, spots={0: ((-3, 0), (1, 0)), 1: ((-1, 0), (2, 0)), 2: ((2, 0),)}, drop=2)
