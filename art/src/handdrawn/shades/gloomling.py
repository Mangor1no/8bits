"""The gloomlings: scraps of the Night, no higher than Lio's belt. None of them was ever anybody; but each has found one thing that somebody lost, and puts it on: a saucepan, a paper hat, a teacup, a mitten. They come in heaps,
and jump."""
from .drawing import BRASS, IRON, LINEN, OCHRE, SMOKE, WINE, WOOD, arm, hat, hose, eyes, jag, leg, loft, math, ring, rod, skirt, skull, torso, turned, wisps, worn
from .poses import MS, TAU, _with, chain, hurt, standing
from .skeleton import Build

LOOKS = 'pan', 'paper', 'cup', 'mitten'             # what they wear: a sheet for each (sheets.py)
LOOK = 'pan'
BUILD = Build(hip=3.3, thigh=1.6, shin=1.55, ankle=.7, wide=1.4, neck=1.2, skull=3.8, shoulder=(-.1, 2.0, 1.5), upper=2.4, lower=2.3, feet=((-.7, 1.9, 0, 0, 24), (.8, -1.9, 0, 0, -20)), hands=((1.6, 4.9, -.9), (1.8, -4.8, -.6)))
BELLY = [ring(t, a, b, c, n=16) for t, a, b, c in ((-1.2, 2.0, 2.0, 2.2), (.4, 2.3, 2.3, 2.5), (1.8, 1.9, 2.0, 2.1), (2.8, 1.3, 1.4, 1.5))]
RAGS = [ring(t, a, b, c, n=22) for t, a, b, c in ((-1.7, 2.6, 3.0, 2.9), (-.6, 2.3, 2.5, 2.6), (.6, 2.0, 2.1, 2.3))]
SPEED = 58
STAND = standing(BUILD, lean=8.0, nod=2.0)
NIP = dict(tell=360, wind='nip_windup', play='nip', does='strike', shape='disc', at=11, r=16, go=8, dmg=8, push=6, fx='mob-nip', ms=330)
FIGHT = dict(name='Gloomling', role='Swarm', hp=420, game_hp=14, speed=SPEED, r=4, top=18, rest=[700, 1500], moves=[
    dict(id='pounce', name='Pounce', far=92, near=26, every=[2000, 3400], beats=[dict(tell=380, wind='attack_windup', play='attack', does='leap', shape='disc', at='lio', r=16, air=330, up=24, dmg=12, push=8, fx='mob-pounce', shake=1, ms=660)],
         says=['it crouches and wriggles; a small red circle under Lio (0.7 s till it lands)', 'it jumps on him: 12', 'they jump one after the other: keep moving, and strike them where they land']),
    dict(id='nip', name='Nip', far=22, near=0, every=[0, 0], beats=[NIP], says=['both its claws go up', 'a quick bite at whoever stands before it: 8', 'any blow stops it'])],
    card=dict(where='Everywhere where something has been left lying about', group=5, look='Scraps of the Night, no higher than his belt, and each of them wears the one thing that it found: a saucepan, a paper hat, a teacup, a mitten. One of them is nothing. They never come one at a time.'))


def idle_():
    """They can't stand still: up and down, and a look to either side."""
    return chain([_with(STAND, at=(0, 0, (0, -.6, 0, .4, 0, -.6)[i]), lift=(0, -.3, .3, .5, .2, -.3)[i], look=(0, 0, 24, 24, 0, -20)[i], cock=(0, 4, 8, 6, 0, -8)[i], flow=i / 6, hang=(0, .4, -.3, -.5, 0, .4)[i]) for i in range(6)], loop=True)


def scurry():
    stride, out = SPEED * MS / 1000 * 1.0, []
    for i in range(6):
        s = math.cos(TAU * i / 6)
        up = (0, .9, .3)[i % 3]

        def step(side):
            k = (i - (0 if side > 0 else 3)) % 6
            if k < 3:
                return stride * (1 - k) * .62, side * 1.5, 0, (14, 0, -30)[k], side * 16
            f, z, a = ((-.8, 1.1, -50), (.1, 1.6, -10), (.8, .7, 16))[k - 3]
            return stride * f * .7, side * 1.5, z, a, side * 16
        b = STAND.build_hands
        out.append(_with(STAND, rf=step(1), lf=step(-1), at=(.5, .3 * s, up), lean=18, nod=6, twist=-12 * s, look=9 * s, cock=5 * s, flow=i / 6, wind=(-1.0, .1 * s, .2),
                         rh=(b[0][0] - 1.4 * s - .6, b[0][1] + .4, b[0][2] + 1.4 + .8 * s), lh=(b[1][0] + 1.4 * s - .6, b[1][1] - .4, b[1][2] + 1.4 - .8 * s)))
    return chain(out, loop=True)


def pounce():
    """Down on its haunches (3, it wriggles), off (1, stretched), through the air (3, claws ahead), and flat on what was there (3)."""
    s = STAND
    crouch = lambda **kw: _with(s, lean=24, nod=-4, eyes='wide', seen={}, rf=(-1.2, 1.9, 0, 0, 34), lf=(-.6, -1.9, 0, 0, -34), **kw)
    fly = lambda **kw: _with(s, eyes='wide', seen={}, **kw)
    return [
        crouch(at=(-.8, 0, -.7), rh=(1.2, 3.0, .9), lh=(1.4, -3.0, .9), flow=.1),
        crouch(at=(-1.4, .5, -1.1), rh=(1.0, 3.2, .7), lh=(1.2, -2.8, .7), cock=7, wind=(.3, 0, .2), flow=.3),
        crouch(at=(-1.5, -.5, -1.1), rh=(1.0, 2.8, .7), lh=(1.2, -3.2, .7), cock=-7, wind=(.3, 0, .2), flow=.5),
        fly(at=(2.4, 0, 1.6), lean=52, nod=-8, rf=(-2.6, 1.4, 1.2, -60, 10), lf=(-3.2, -1.4, .8, -60, -10), rh=(6.2, 2.6, 6.2), lh=(6.2, -2.6, 6.2), wind=(-1.4, 0, -.7), flow=.7),
        fly(at=(1.4, 0, 2.0), lean=34, nod=-10, rf=(-1.4, 1.9, 2.6, -40, 20), lf=(-1.8, -1.9, 2.0, -40, -20), rh=(4.4, 3.8, 8.8), lh=(4.4, -3.8, 8.8), wind=(-.8, 0, -.4), flow=.9),
        fly(at=(1.2, 0, 1.4), lean=26, nod=4, rf=(.4, 2.2, 1.8, 10, 26), lf=(.2, -2.2, 1.6, 10, -26), rh=(4.8, 3.4, 7.2), lh=(4.8, -3.4, 7.2), wind=(-.4, 0, .5), flow=.1),
        fly(at=(1.0, 0, .3), lean=30, nod=12, rf=(1.4, 2.4, .2, 16, 30), lf=(1.2, -2.4, .2, 16, -30), rh=(5.0, 2.8, 3.4), lh=(5.0, -2.8, 3.4), wind=(-.2, 0, .8), flow=.3),
        fly(at=(1.2, 0, -1.5), lean=40, nod=10, rf=(-.4, 2.6, 0, 0, 40), lf=(-.2, -2.6, 0, 0, -40), rh=(4.8, 3.2, .8), lh=(4.8, -3.2, .8), wind=(0, 0, 1.2), flow=.5),
        _with(s, at=(.8, 0, -.9), lean=26, nod=8, rf=(-.4, 2.2, 0, 0, 34), lf=(-.1, -2.2, 0, 0, -34), rh=(3.4, 3.4, 1.4), lh=(3.4, -3.4, 1.4), wind=(0, 0, .3), seen={}, flow=.7),
        _with(s, at=(.3, 0, .5), lean=10, seen={}, flow=.9),
    ]


def nip():
    """Both claws up (2), and down (2)."""
    s = STAND
    on = lambda k: dict(rf=(-1.0 + 3.0 * k, 1.6, .8 * math.sin(math.pi * k), 0, 20), lf=(.7 - 1.6 * k, -1.6, 0, -24 * k, -20))
    return [
        _with(s, at=(-.7, 0, .1), lean=-10, nod=-8, rh=(.4, 5.7, 8.4), lh=(.4, -5.7, 8.4), eyes='wide', wind=(.3, 0, 0), seen={}, flow=.2, **on(0)),
        _with(s, at=(-1.1, 0, .4), lean=-16, nod=-12, rh=(-.2, 5.9, 9.4), lh=(-.2, -5.9, 9.4), eyes='wide', wind=(.2, 0, 0), seen={}, flow=.4, **on(0)),
        _with(s, at=(2.2, 0, -.6), lean=36, nod=10, rh=(5.6, 1.9, 4.2), lh=(5.6, -1.9, 4.2), eyes='wide', wind=(-.9, 0, .5), seen={}, flow=.6, **on(1)),
        _with(s, at=(2.4, 0, -1.0), lean=40, nod=14, rh=(4.9, 1.4, 2.4), lh=(4.9, -1.4, 2.4), eyes='wide', wind=(-.3, 0, .6), seen={}, flow=.8, **on(1)),
        _with(s, at=(1.2, 0, -.4), lean=20, nod=6, rh=(3.2, 2.8, 2.8), lh=(3.2, -2.8, 2.8), seen={}, flow=.0, **on(.5)),
    ]


def death():
    """A puff, and the thing that it wore turns over in the air and lies there again, where somebody may find it."""
    s = STAND
    top = BUILD.hip + 1 + BUILD.neck + BUILD.skull + 2.6
    away = dict(at=(-4.2, 0, 1.6), lean=-40, nod=-30, cock=16, rf=(.4, 2.2, 3.0, 40, 24), lf=(-1.6, -2.2, 2.0, 30, -24), rh=(-1.0, 4.4, 8.6), lh=(-.8, -4.4, 8.2), eyes='shut', wind=(.8, 0, .6), seen={})
    return [
        _with(s, at=(-2.0, 0, .8), lean=-26, nod=-22, cock=12, rf=(.8, 2.0, 1.2, 30, 20), lf=(-1.0, -2.0, .6, 10, -20), rh=(.6, 4.4, 8.4), lh=(.8, -4.4, 8.0), eyes='hurt', wind=(.9, 0, .4), seen={}),
        _with(s, **away, melt=.2, loose={'hat': (-4.6, 0, 0, top + 3.6, 20, -30, 30)}),
        _with(s, **away, melt=.44, loose={'hat': (-4.8, 0, 0, top + 2.6, 30, -150, 20)}),
        _with(s, **away, melt=.7, loose={'hat': (-4.8, 0, 0, 7.0, 34, -240, 10)}),
        _with(s, **away, melt=1.1, loose={'hat': (-4.6, 0, 0, .6, 34, -352, 8)}),
        _with(s, **away, melt=1.1, loose={'hat': (-4.2, .6, 0, 2.2, 34, -340, -12)}),
        _with(s, **away, melt=1.1, loose={'hat': (-4.0, .8, 0, .4, 34, -360, 0)}),
    ]


def actions():
    one, two = pounce(), nip()
    return {
        'idle': (idle_(), 125), 'walk': (scurry(), 83),
        'attack_windup': (chain(one[:3], STAND), 100), 'attack': (chain(one[3:], one[2]), 83),
        'nip_windup': (chain(two[:2], STAND), 125), 'nip': (chain(two[2:], two[1]), 83),
        'hurt': (hurt(STAND, far=1.6, rf=(1.2, 1.6, .6, 20, 20), lf=(-1.2, -1.6, 0, 0, -16)), 83), 'death': (chain(death(), STAND), 83)}


# ---- what they found
PAN = turned((-.7, 4.7), (.0, 4.8), (2.6, 4.8), (3.3, 4.3), (3.5, 1.6), n=22)
CUP = turned((-.6, 4.1), (.5, 4.2), (1.8, 3.6), (2.8, 2.3), (2.9, 1.7), (3.6, 1.8), n=20)
FOLD = [ring(t, a, a, c, n=20) for t, a, c in ((-.6, 3.7, 5.4), (1.0, 3.5, 5.0), (1.1, 2.9, 4.4))]
PEAK = [ring(t, a, a, c, n=20) for t, a, c in ((.8, 2.9, 4.4), (3.0, 1.5, 2.4), (5.0, .4, .5))]
CUFF = turned((-.6, 4.4), (1.2, 4.4), (1.3, 3.9), n=20)
WOOL = [ring(t, a, b, c, n=20, at=(o, 0)) for t, a, b, c, o in ((1.0, 3.9, 3.9, 4.0, 0), (2.4, 3.5, 3.8, 3.8, -.3), (4.0, 2.7, 3.0, 3.0, -1.2), (5.2, 1.3, 1.8, 1.6, -2.0))]


def lost(e, pose):
    f, snap = worn(e, pose, (-.7, 0, 2.7))
    lay = lambda rings, paint, **kw: e.lay('hat', loft(e, f, rings, snap, **kw), paint)
    stick = lambda a, b, rows, paint: e.lay('hat', rod(e, f(*a), f(*b), rows, snap, n=8), paint)
    if LOOK == 'pan':
        lay(PAN, lambda s: 'v' if s.cap < 0 else 'n' if s.t < .1 and s.light > .2 else IRON(s, -.05))
        stick((-2.6, 3.2, 1.2), (-6.6, 8.2, 2.4), ((0, .7), (.4, .6), (.5, .8), (1, .95)), lambda s: WOOD(s) if s.t > 2.6 else IRON(s))
    elif LOOK == 'cup':
        lay(CUP, lambda s: 'v' if s.cap < 0 else 'S' if 1.0 < s.t < 1.8 else 'D' if s.t < .0 else LINEN(s, .15))
        q = [f(*p) for p in ((0, -3.4, .4), (0, -5.4, .3), (0, -6.0, 1.4), (0, -4.8, 2.3), (0, -3.1, 2.1))]
        e.lay('hat', hose(e, q, [.62] * 5, f.f, snap, n=6), LINEN)
    elif LOOK == 'paper':
        lay(PEAK, lambda s: LINEN(s, .05 + (.25 if s.p[1] * s.p[0] > 0 else -.2)))
        lay(FOLD, lambda s: 'v' if s.cap < 0 else 'G' if s.t > 1.0 or abs(s.p[1]) < .4 and s.p[0] > 0 else LINEN(s, .3))
    else:
        lay(WOOL, lambda s: WINE(s, .1 + (.18 if (s.t * 1.2) % 2 < 1 else -.1)))
        stick((.2, 3.2, 2.2), (.4, 6.0, 4.4), ((0, 1.4), (.7, 1.4), (1, .9)), WINE)
        lay(CUFF, lambda s: 'v' if s.cap < 0 else 'G' if (s.a // 24) % 2 else LINEN(s, .3))


def draw(e, pose):
    torso(e, pose, BELLY, lambda s: SMOKE(s, .05))
    skirt(e, pose, RAGS, lambda s: None if s.t < -1.7 + 1.4 * jag(s.a + 15, 52) else SMOKE(s, .05), wave=.3)
    for side in (1, -1):
        leg(e, pose, side, lambda s: SMOKE(s, -.2), lambda s: SMOKE(s, .1), thick=(1.0, 1.0), shoe=(2.0, 1.15, 1.2), shaft=0)
        arm(e, pose, side, lambda s: SMOKE(s, .05), lambda s: SMOKE(s, .5), thick=(1.0, .95), big=1.35)
    skull(e, pose, 4.3, lambda s: SMOKE(s, .12))
    lost(e, pose)
    eyes(e, pose, spots={0: ((-3, 0), (1, 0)), 1: ((-1, 0), (2, 0)), 2: ((2, 0),)}, drop=1)
