"""The snow shade: one who sat down to rest on the pass and was snowed in. Now the snow goes about with him in it: a crust of it on his shoulders, ice in his beard, fists as big as his head. Round his chest hangs a line of the little
flags that travellers tie up there, and they are the only thing on him that is still warm to look at."""
from .drawing import FROST, SMOKE, TAU, arm, ball, eyes, hose, jag, leg, loft, math, noise, ring, skirt, skull, torso, turned
from .poses import _with, chain, hurt, idle, standing, walk
from .skeleton import Build

BUILD = Build(hip=5.6, thigh=2.8, shin=2.6, ankle=1.0, wide=2.3, neck=4.7, skull=3.6, shoulder=(-.2, 4.7, 3.7), upper=4.4, lower=4.2, feet=((-1.2, 2.8, 0, 0, 24), (1.3, -2.8, 0, 0, -20)), hands=((2.6, 7.4, -2.8), (2.8, -7.2, -2.6)))
BODY = [ring(t, a, b, c, n=22) for t, a, b, c in ((-2.4, 3.6, 3.4, 4.0), (-.4, 4.3, 4.0, 4.8), (1.8, 4.5, 4.2, 5.2), (3.8, 3.9, 3.8, 4.9), (5.4, 2.4, 2.5, 3.2))]
RAGS = [ring(t, a, b, c, n=26) for t, a, b, c in ((-3.0, 4.2, 4.4, 4.6), (-1.4, 3.8, 3.9, 4.3), (.2, 3.5, 3.5, 4.0))]
CAP = [ring(t, a, b, c, n=22, at=(o, 0)) for t, a, b, c, o in ((-3.0, 3.2, 3.9, 4.0, -.3), (-1.2, 3.6, 4.2, 4.3, -.3), (.8, 3.8, 4.3, 4.4, -.2), (2.8, 3.2, 3.6, 3.8, -.3), (4.2, 1.9, 2.2, 2.3, -.4), (4.8, .6, .8, .8, -.4))]
FLAGS = 'tD4TI'                                     # red, yellow, green, blue, white, as they hang there

SPEED = 24
STAND = standing(BUILD, lean=9.0, nod=4.0)
FISTS = dict(tell=540, wind='attack_windup', play='attack', does='strike', shape='disc', at=26, r=30, go=12, dmg=36, push=16, fx='mob-fists', shake=3, ms=560)
FIGHT = dict(name='Snow shade', role='Brute', hp=2800, game_hp=88, speed=SPEED, r=8, top=27, rest=[900, 1600], moves=[
    dict(id='snowball', name='Snowball', far=190, near=50, every=[3600, 5400], beats=[
        dict(tell=720, wind='scoop', play='hurl', does='throws', what='mob-snowball', shape='disc', at='lio', r=30, air=560, up=50, high=30, shade=5, dmg=30, push=14, fx='mob-snowburst', shake=2, again=[dict(on=54, air=360, up=26, r=24, dmg=22, fx='mob-snowpuff')], ms=460)],
        says=['he scoops up snow with both hands, till the ball is bigger than his head; a red circle under Lio', 'it comes down on him: 30, bounces on over him, and bursts: 22', "don't run away from it: it bounces on the way it flies. To the side"]),
    dict(id='fists', name='Both Fists', far=46, near=0, every=[0, 0], beats=[FISTS], says=['both fists go up over his head; a red circle before him', 'they come down together, and the ice breaks out of the ground: 36', 'he is slow: behind him, or two quick blows'])],
    card=dict(where='Frostpeak, the Frozen Pass', group=2, look='One who sat down to rest on the pass and was snowed in. The snow goes about with him in it now: a crust of it on his shoulders, ice in his beard, fists as big as his head. The little flags of the pass still hang round his chest.'))


def fists():
    """Both of them up and back (3), down (1), in the ground (2), and out of it (2)."""
    s = STAND
    on = lambda k: dict(rf=(-1.4 + 4.6 * k, 3.0, 1.0 * math.sin(math.pi * k), 0, 22), lf=(1.4 - 2.4 * k, -3.0, 0, -24 * k, -20))
    return [
        _with(s, at=(-.5, 0, -.2), lean=0, nod=0, rh=(1.6, 6.6, 15.4), lh=(1.6, -6.6, 15.4), seen={}, **on(0)),
        _with(s, at=(-1.4, 0, .2), lean=-14, nod=-10, rh=(-1.0, 8.0, 17.6), lh=(-1.0, -8.0, 17.6), eyes='wide', wind=(.3, 0, -.1), seen={}, **on(0)),
        _with(s, at=(-1.7, 0, .3), lean=-17, nod=-12, rh=(-1.8, 7.8, 17.8), lh=(-1.8, -7.8, 17.8), eyes='wide', wind=(.2, 0, -.1), seen={}, **on(0)),
        _with(s, at=(2.4, 0, -.6), lean=22, nod=6, rh=(7.6, 5.0, 12.8), lh=(7.6, -5.0, 12.8), eyes='wide', wind=(-.9, 0, .5), seen={}, **on(1)),
        _with(s, at=(3.4, 0, -1.8), lean=40, nod=14, rh=(8.6, 3.5, 2.4), lh=(8.6, -3.5, 2.4), eyes='wide', wind=(-.3, 0, .7), seen={}, **on(1)),
        _with(s, at=(3.4, 0, -1.9), lean=40, nod=14, rh=(8.6, 3.5, 2.2), lh=(8.6, -3.5, 2.2), wind=(.1, 0, -.2), seen={}, **on(1)),
        _with(s, at=(2.4, 0, -1.0), lean=26, nod=8, rh=(6.2, 4.2, 4.0), lh=(6.2, -4.2, 4.0), seen={}, **on(.9)),
        _with(s, at=(1.0, 0, -.3), lean=14, rh=(4.0, 5.6, 4.6), lh=(4.2, -5.6, 4.6), seen={}, **on(.45)),
    ]


def hurl():
    """Down into the snow (1), rolling it (1), up with it (1), over his head and back (2); and off it goes (1), after it (1), and up again (2)."""
    s = STAND
    on = dict(rf=(-1.8, 3.0, 0, 0, 24), lf=(2.0, -3.0, 0, 0, -18))
    went = dict(rf=(3.4, 3.0, 0, 0, 20), lf=(-1.6, -3.0, 0, -28, -18))
    over = lambda f, z, k: dict(rh=(f, 5.2, z), lh=(f, -5.2, z), ball=(f, z + .55 * k + 1.0, k))
    low = lambda f, z, k: dict(rh=(f - 1.0, 2.0 + .7 * k, z), lh=(f - 1.0, -2.0 - .7 * k, z), ball=(f + 1.0, z - .2, k))
    return [
        _with(s, at=(.6, 0, -1.6), lean=44, nod=20, eyes='open', seen={}, **on, **low(6.0, 2.4, 1.6)),
        _with(s, at=(.4, .5, -1.8), lean=42, nod=18, tilt=5, eyes='open', seen={}, **on, **low(6.4, 3.0, 2.7)),
        _with(s, at=(0, -.4, -1.4), lean=28, nod=8, eyes='open', seen={}, **on, **low(5.8, 6.0, 3.8)),
        _with(s, at=(-1.0, 0, -.4), lean=-8, nod=-8, eyes='wide', wind=(.2, 0, .1), seen={}, **on, **over(-.8, 19.8, 5.6)),
        _with(s, at=(-1.5, 0, -.8), lean=-15, nod=-12, eyes='wide', wind=(.2, 0, -.1), seen={}, **on, **over(-2.4, 19.6, 5.9)),
        _with(s, at=(3.0, 0, -.6), lean=28, nod=6, rh=(8.4, 3.0, 12.4), lh=(8.4, -3.0, 12.4), eyes='wide', wind=(-1.0, 0, .4), seen={}, **went),
        _with(s, at=(3.6, 0, -1.4), lean=36, nod=10, rh=(7.8, 3.6, 6.6), lh=(7.8, -3.6, 6.6), eyes='wide', wind=(-.3, 0, .5), seen={}, **went),
        _with(s, at=(3.0, 0, -1.1), lean=28, nod=8, rh=(6.4, 4.4, 5.0), lh=(6.4, -4.4, 5.0), seen={}, **went),
        _with(s, at=(1.4, 0, -.4), lean=16, rh=(4.2, 5.8, 4.8), lh=(4.4, -5.8, 4.8), seen={}, rf=(1.2, 2.9, 0, 0, 22), lf=(-.4, -2.9, 0, 0, -18)),
    ]


def death():
    """The crust breaks, the smoke goes out of it, and what is left is a heap of snow with the little flags on it."""
    s = STAND
    away = dict(at=(-2.6, 0, -1.4), lean=-20, nod=-24, cock=10, twist=10, rf=(-.6, 3.0, 0, 10, 26), lf=(-1.4, -3.0, 0, 0, -22), rh=(-.4, 7.0, 7.4), lh=(-.2, -7.0, 7.0), eyes='shut', wind=(.5, 0, .4), seen={})
    return [
        _with(s, at=(-1.8, 0, .2), lean=-18, nod=-22, cock=10, twist=12, rf=(.6, 2.8, .3, 20, 20), lf=(-1.6, -2.8, 0, 0, -16), rh=(1.4, 7.4, 10.4), lh=(1.4, -7.2, 9.6), eyes='hurt', wind=(.7, 0, .3), seen={}),
        _with(s, **away, melt=.16, heap=(.0, 4.4)),
        _with(s, **away, melt=.36, heap=(1.2, 5.0)),
        _with(s, **away, melt=.58, heap=(3.2, 5.6)),
        _with(s, **away, melt=.82, heap=(4.6, 6.2)),
        _with(s, **away, melt=1.1, heap=(4.0, 6.8)),
        _with(s, **away, melt=1.1, heap=(3.6, 7.0)),
    ]


THINGS = 'heap', 'flags'


def actions():
    one, two = fists(), hurl()
    return {
        'idle': (idle(STAND), 167), 'walk': (walk(STAND, SPEED, lean=12, arms=1.2, bob=(0, -1.0, .7), wide=2.8), 83),
        'attack_windup': (chain(one[:3], STAND), 125), 'attack': (chain(one[3:], one[2]), 83),
        'scoop': (chain(two[:5], STAND), 125), 'hurl': (chain(two[5:], two[4]), 83),
        'hurt': (hurt(STAND, far=1.2), 83), 'death': (chain(death(), STAND), 83)}


def crust(s, low, more=0.0):
    """Snow, down to a ragged edge; below it he is smoke."""
    edge = low + 1.5 * noise(s.a / 9 + 40, 7) + 2.6 * max(0.0, math.cos(math.radians(s.a)))
    return SMOKE(s, more - .1) if s.t < edge else 'T' if s.t < edge + .7 else FROST(s, more)


def line(s):
    """The rope with the flags, from his right shoulder down to his left hip and round behind."""
    a = math.radians(s.a)
    at = 1.6 + 1.7 * math.sin(a)                    # how high the rope hangs there
    d = at - s.t
    if -.45 < d <= .45:
        return 'x'
    k = (s.a + 180) / 27
    n = int(k)
    if .45 < d < 2.9 and .16 < k - n < .86 and not (d > 2.1 and abs(k - n - .5) < .2):
        return FLAGS[n % 5]
    return None


def draw(e, pose):
    if pose.heap:
        z, wide = pose.heap
        if z > 0:
            g = pose.ground().turned((-2.0, 0, 0))
            e.lay('heap', loft(e, g, [ring(t * z, wide * r * .86, wide * r * .86, wide * r, n=24) for t, r in ((0, 1), (.35, .92), (.7, .66), (.95, .3), (1, .1))], (0, 0)), lambda s: FROST(s, .12 * math.sin(s.a / 17)))
            x, y = (round(p + d) for p, d in zip(e.px(g(0, 0, z * .5)), (0, 0)))
            for dx, dz, rows in ((-5, 2, ('xx.......', '..xxx....', '.....xxxx')), (-5, 1, ('tt', 'tt', 't.')), (-1, 0, ('DD', 'DD', '.D')), (3, -1, ('33', '33', '3.'))):
                e.stamp((x + dx, y + dz), rows, 'heap', ('heap',))
        if pose.melt > 1:
            return
    torso(e, pose, BODY, lambda s: line(s) or crust(s, 2.9))
    skirt(e, pose, RAGS, lambda s: None if s.t < -3.0 + 1.9 * jag(s.a + 14, 34) else SMOKE(s, -.05), wave=.3)
    for side in (1, -1):
        leg(e, pose, side, lambda s: SMOKE(s, -.25), lambda s: FROST(s, -.1), thick=(1.9, 1.8), shoe=(3.0, 1.9, 2.0), shaft=1.6)
        name = {1: 'right', -1: 'left'}[side]
        arm(e, pose, side, lambda s: SMOKE(s, .05), lambda s: FROST(s, .06 * math.sin(s.a / 11)), cuff=lambda s: SMOKE(s, .15), thick=(2.0, 1.8), big=2.9)
        e.lay(f'{name} pad', ball(e, tuple(p + d for p, d in zip(pose.shoulder(side), (0, 0, .5))), 2.7, e.chest_snap, n=14), lambda s: FROST(s, .05) if s.p[2] > -.7 + 1.2 * noise(s.a / 9, 3) else SMOKE(s, .1))
    skull(e, pose, 3.7, lambda s: 'v')
    f, snap = e.head, e.head_snap
    e.lay('beard', loft(e, f, [ring(t, a, a * .5, b, n=22, at=(1.3, 0)) for t, a, b in ((-6.4, 3.9, 2.5), (-4.0, 3.9, 3.5), (-1.6, 3.0, 3.9))], snap, caps=False), lambda s: None if abs(s.a) > 80 or s.t < -6.4 + 4.0 * jag(s.a + 11, 22) else 'V' if s.light > .1 else 'U' if s.t > -4.4 else 'T')
    e.lay('cap', loft(e, f, CAP, snap), lambda s: None if abs(s.a) < 58 and s.t < 1.3 + .9 * jag(s.a + 8, 20) else SMOKE(s, -.1) if s.t < -.6 + 1.9 * jag(s.a, 24) else FROST(s, .06))
    eyes(e, pose, spots={0: ((-3, 0), (1, 0)), 1: ((-1, 0), (2, 0)), 2: ((2, 0),)}, on=('head', 'beard'))
    if pose.ball:
        f, z, big = pose.ball
        q = pose.ground()(f, 0, z)
        e.lay('ball', ball(e, q, big, e.spot(q), n=18), lambda s: 'S' if s.light < -.32 else 'T' if s.light < .06 else FROST(s, .3 * (noise(s.a / 14, s.t * 2) - .5) - .16))
        for (x, y), it in list(e.at.items()):            # (a line where it lies on him, or it is one with his cap)
            if it[2] in ('cap', 'head', 'beard', 'right pad', 'left pad') and any(e.at.get((x + i, y + j), it)[2] == 'ball' for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                e.at[x, y] = it[0], 'o', it[2], True
