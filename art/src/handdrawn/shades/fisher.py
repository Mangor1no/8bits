"""The net wraith: one of the fishers whom the grey water of Saltmere kept. The water still runs out of his coat, weeds have grown on him, and he goes on fishing. His sou'wester is as yellow as on the day he put out."""
from .drawing import BRASS, LEAF, LINEN, PLUM, SMOKE, TAU, W, arm, cape, eyes, gaff, hat, hose, jag, leg, loft, math, ring, skirt, skull, torso, turned, worn
from .poses import _with, chain, hurt, idle, standing, walk
from .skeleton import Build

BUILD = Build(hip=5.6, thigh=2.8, shin=2.7, neck=5.2, skull=3.7, shoulder=(-.1, 3.1, 4.4), upper=3.3, lower=3.2, hands=((2.2, 4.8, 1.4), (1.4, -4.5, 1.0)))
COAT = [ring(t, a, b, c, n=18) for t, a, b, c in ((-1.4, 2.6, 2.6, 3.0), (1.0, 2.6, 2.6, 3.0), (3.2, 2.8, 2.8, 3.6), (4.8, 2.2, 2.2, 3.0), (5.8, 1.7, 1.7, 2.1))]
TAILS = [ring(t, a, b, c, n=26) for t, a, b, c in ((-3.8, 3.8, 4.2, 4.3), (-2.0, 3.2, 3.4, 3.7), (.2, 2.7, 2.7, 3.1))]
BRIM = [ring(t, a, b, c, n=26) for t, a, b, c in ((-.8, 5.0, 7.4, 5.6), (-.3, 5.1, 7.4, 5.7), (.7, 4.2, 4.9, 4.4))]                  # (short before, long behind: so the rain runs off)
DOME = turned((.3, 4.1), (1.8, 4.0), (3.4, 3.1), (4.4, 1.2), n=20)
NET = (0, 2.6, 1.1, .5), (2.6, 3.3, 1.3, 1.1), (5.2, 3.7, 1.4, 1.5), (7.8, 3.3, 1.2, 1.7)

HELD = dict(long=15.5, back=6.0, head=6.8, tall=5.6)
SPEED = 34
HOLDS = {'cast': -1}                                  # (the rope of his net goes from his left hand)
ASIDE = {'down-side': dict(rh=(.2, 6.4, 8.0), way=(110, 74)), 'up-side-left': dict(rh=(-1.4, 6.4, 8.0), way=(120, 74)), 'side-left': dict(rh=(4.2, 4.4, 8.0), way=(30, 74))}
STAND = standing(BUILD, way=(50, 74), lean=8.0, nod=2.0, cock=3.0, seen=ASIDE)
GAFF = dict(tell=430, wind='attack_windup', play='attack', does='strike', shape='lane', len=54, w=17, go=16, dmg=28, push=10, fx='mob-gaff', shake=1, ms=400)
FIGHT = dict(name='Net wraith', role='Fisher', hp=1500, game_hp=50, speed=SPEED, r=6, top=27, rest=[800, 1400], moves=[
    dict(id='net', name='Fishing Net', far=150, near=44, every=[4200, 6200], beats=[
        dict(tell=560, wind='swing', winds=1, play='cast', does='throws', what='mob-netfly', shape='disc', at='lio', r=34, air=460, up=40, dmg=14, fx='mob-net', slow=1500, haul=[[510, .5], [770, 1]], high=20, shade=11, ms=1080),
        dict(GAFF, tell=330)],
        says=['his net goes round over his head; a red circle under Lio', 'it falls on him: 14, he can hardly walk, and he is hauled in, right onto the gaff: 28', 'a Step takes you out of the net; or be somewhere else when it lands']),
    dict(id='gaff', name='Gaff', far=46, near=0, every=[0, 0], beats=[GAFF], says=['the gaff goes back; a broad red strip', 'a thrust with the hook: 28', 'past the point, and he is open'])],
    card=dict(where="Saltmere, the grey water", group=3, look="One of the fishers whom the grey water kept. It still runs out of his coat, weeds have grown on him, and he goes on fishing. His sou'wester is as yellow as on the day he put out."))


def thrust():
    """The gaff far back at his hip (3), and all of him goes after it (2); he pulls it back (2)."""
    s = STAND
    on = lambda k: dict(rf=(-1.4 + 6.4 * k, 2.2, 1.2 * math.sin(math.pi * k), 0, 12), lf=(1.4 - 4.2 * k, -2.2, 0, -34 * k, -14))
    return [
        _with(s, at=(-.6, .1, -.4), twist=22, look=-16, lean=8, rh=(-.8, 5.2, 9.0), lh=(4.4, 1.0, 9.6), way=(-10, 4), seen={}, **on(0)),
        _with(s, at=(-1.8, .2, -1.2), twist=40, look=-32, lean=8, rh=(-4.4, 4.8, 9.6), lh=(3.4, 1.0, 9.8), way=(-12, 3), eyes='wide', wind=(.3, 0, -.1), seen={}, **on(0)),
        _with(s, at=(-2.1, .2, -1.5), twist=44, look=-36, lean=9, rh=(-5.0, 4.6, 9.6), lh=(3.0, 1.0, 9.8), way=(-12, 3), eyes='wide', wind=(.2, 0, -.1), seen={}, **on(0)),
        _with(s, at=(4.6, 0, -1.4), twist=-30, look=22, lean=24, rh=(9.8, 1.2, 9.6), lh=(.6, -4.8, 9.6), way=(0, 0), eyes='wide', wind=(-1.0, 0, .4), flap=1.2, seen={}, **on(1)),
        _with(s, at=(5.0, 0, -1.7), twist=-34, look=26, lean=26, rh=(10.2, 1.0, 9.2), lh=(.2, -5.0, 9.6), way=(0, -1), eyes='wide', wind=(-.4, 0, .5), flap=.7, seen={}, **on(1)),
        _with(s, at=(3.6, 0, -1.0), twist=-14, look=10, lean=18, rh=(6.8, 2.6, 9.0), lh=(1.6, -4.6, 8.8), way=(6, 6), wind=(.2, 0, -.2), seen={}, **on(.8)),
        _with(s, at=(1.4, 0, -.4), twist=0, look=2, lean=12, rh=(3.4, 4.2, 8.4), lh=(2.0, -4.4, 8.0), way=(20, 40), seen={}, **on(.4)),
    ]


def swing():
    """The net goes round over his head on its rope, wider and wider; the gaff waits in his other hand."""
    out = []
    for i in range(4):
        a = TAU * i / 4
        out.append(_with(STAND, at=(-.6 + .3 * math.cos(a), .3 * math.sin(a), -.4), lean=-2, nod=-2, tilt=4 * math.sin(a), twist=-14, look=10, lh=(1.0 + 1.2 * math.cos(a), -3.4 + 1.2 * math.sin(a), 18.2), rh=(1.6, 5.2, 7.4), way=(70, 66),
                         round=a, gone=('net',), flow=i / 4, eyes='open' if i % 2 else 'wide', wind=(0, 0, .1), rf=(-1.6, 2.4, 0, 0, 18), lf=(1.8, -2.4, 0, 0, -12)))
    return chain(out, loop=True)


def cast():
    """It flies out of his hand (2); he waits with the rope in it (3), leans back, and hauls, hand over hand (6)."""
    s = STAND
    base = dict(gone=('net',), seen={}, way=(80, 60))
    on = dict(rf=(-2.4, 2.4, 0, 0, 20), lf=(3.0, -2.4, 0, 0, -10))
    wait = lambda i: _with(s, **base, **on, at=(1.4, 0, -.8), twist=26, look=-18, lean=16, lh=(6.0, -2.4, 10.2 + .3 * i), rh=(-.6, 5.6, 7.4), flow=.3 * i, rope=1)
    pull = lambda k, **kw: _with(s, **{**base, **dict(rf=(3.2, 2.4, 0, 16, 16), lf=(-2.0, -2.4, 0, 0, -20), at=(-1.6 - 1.8 * k, 0, -2.0), lean=-6 - 14 * k, nod=-4, twist=-10 - 16 * k, look=12, lh=(4.6 - 5.4 * k, -3.4, 9.6 + 1.0 * k), rh=(4.8 - 2.6 * k, 3.4, 9.0), way=(70, 64), rope=1, eyes='wide'), **kw})
    return [
        _with(s, **base, **on, at=(2.8, 0, -1.0), twist=34, look=-24, lean=24, lh=(8.0, -1.0, 13.4), rh=(-1.4, 5.8, 7.6), eyes='wide', wind=(-.9, 0, .3), flap=1),
        _with(s, **base, **on, at=(3.0, 0, -1.4), twist=36, look=-26, lean=26, lh=(8.2, -1.4, 10.6), rh=(-1.6, 5.8, 7.6), wind=(-.3, 0, .4), flap=.6, rope=1),
        wait(0), wait(1), wait(0),
        pull(0), pull(1, wind=(.7, 0, 0)), pull(.9), pull(.1, at=(-1.0, 0, -1.6)), pull(1.1, wind=(.6, 0, 0)), pull(.9),
        _with(s, **base, at=(-.6, 0, -.6), lean=2, lh=(1.6, -4.0, 8.8)),
        _with(s, **base, at=(-.2, 0, -.2), lean=6),
    ]


def death():
    """The water runs out of him, and with it all the rest. The hat floats down; the gaff falls."""
    s = STAND
    top = BUILD.hip + 1 + BUILD.neck + BUILD.skull + 2.2
    away = dict(at=(-4.8, 0, .2), lean=-32, nod=-32, cock=12, twist=18, rf=(-.4, 2.6, 2.0, 34, 24), lf=(-3.4, -2.6, .6, 20, -20), rh=(-1.8, 6.4, 11.6), lh=(-1.4, -6.2, 11.0), eyes='shut', wind=(.7, 0, .5), seen={})
    return [
        _with(s, at=(-2.4, 0, .2), lean=-20, nod=-24, cock=10, twist=14, rf=(.8, 2.4, .4, 24, 20), lf=(-1.8, -2.4, 0, 0, -14), rh=(1.8, 6.4, 11.0), lh=(1.4, -6.2, 10.0), way=(50, 66), eyes='hurt', wind=(.8, 0, .3), seen={}),
        _with(s, **away, melt=.14, loose={'held': (-1, 9.6, 1, 11.0, 58, 0)}),
        _with(s, **away, melt=.32, loose={'held': (-1, 11.0, 1.5, 9.6, 26, 0), 'hat': (-6.4, 0, 0, top + 1.0, 0, -16, 12)}),
        _with(s, **away, melt=.52, loose={'held': (-1, 11.8, 2, 5.4, -10, 0), 'hat': (-5.8, 1.4, 0, 12.4, 0, 6, -14)}),
        _with(s, **away, melt=.76, loose={'held': (-1, 12.4, 2, 1.0, 5, 1), 'hat': (-5.0, -.6, 0, 6.6, 0, -10, 14)}),
        _with(s, **away, melt=1.1, loose={'held': (-1, 12.4, 2, 2.0, 8, 1), 'hat': (-4.4, .4, 0, 1.4, 0, 4, -6)}),
        _with(s, **away, melt=1.1, loose={'held': (-1, 12.4, 2, 1.0, 5, 1), 'hat': (-4.2, .4, 0, 1.0, 0, 0, 0)}),
    ]


def actions():
    one = thrust()
    return {
        'idle': (idle(STAND), 167), 'walk': (walk(STAND, SPEED, lean=13, arms=.4, bob=(0, -1.2, .8)), 83),
        'attack_windup': (chain(one[:3], STAND), 125), 'attack': (chain(one[3:], one[2]), 83),
        'swing': (swing(), 83), 'cast': (chain(cast(), swing()[3]), 83),
        'hurt': (hurt(STAND, far=1.8), 83), 'death': (chain(death(), STAND), 83)}


def mesh(u, t, dark='F', light='H'):
    """Netting: cords that cross, and what is behind them."""
    return light if (u + t) % 3 < 1 or (u - t) % 3 < 1 else dark


def draw(e, pose):
    torso(e, pose, COAT, lambda s: 'w' if -.7 < s.t < .3 else SMOKE(s, .02))
    skirt(e, pose, TAILS, lambda s: None if s.t < -3.8 + 1.8 * jag(s.a + 14, 30) else SMOKE(s, .1 + .26 * math.sin(math.radians(s.a) * 5)), wave=.6)
    for side in (1, -1):
        leg(e, pose, side, lambda s: PLUM(s, -.3), lambda s: PLUM(s, -.05), thick=(1.5, 1.45), shoe=(2.7, 1.5, 1.7), shaft=2.8)
        arm(e, pose, side, lambda s: SMOKE(s, .04), lambda s: SMOKE(s, .35), cuff=lambda s: SMOKE(s, .3), thick=(1.45, 1.6), big=1.4)
    if 'net' not in pose.gone:
        cape(e, pose, NET, lambda s: '7' if s.t < -7.0 and (s.p[1] + 9) % 2.6 < 1.3 else mesh(s.p[1], s.t), part='net', at=(-1.9, -.9, 4.7), wave=.4)
    skull(e, pose, 3.7, lambda s: 'v')
    f, snap = e.head, e.head_snap
    e.lay('beard', loft(e, f, [ring(t, a, a * .5, b, n=20, at=(.5, 0)) for t, a, b in ((-6.4, 2.6, 2.4), (-4.0, 3.4, 3.5), (-1.6, 3.5, 3.8))], snap, caps=False, inside=False),
          lambda s: None if abs(s.a) > 78 or s.t < -6.4 + 3.6 * jag(s.a + 12 + 10 * math.sin(TAU * pose.flow), 26) else LEAF(s, -.1))
    f, snap = worn(e, pose, (-.5, 0, 2.7))
    f = f if 'hat' in pose.loose else f.turned(pitch=-11)
    e.lay('hat', loft(e, f, BRIM, snap), lambda s: 'v' if s.cap < 0 else 'B' if s.t < -.5 else BRASS(s, -.05))
    e.lay('hat', loft(e, f, DOME, snap), lambda s: 'C' if s.t < 1.5 and s.light > -.2 else 'B' if s.t < 1.5 else 'C' if (s.a + 390) % 60 < 9 and s.light > .1 else BRASS(s, .1))
    eyes(e, pose, spots={0: ((-3, 0), (1, 0)), 1: ((-1, 0), (2, 0)), 2: ((2, 0),)}, on=('head', 'beard'), drop=1)
    if 'gaff' not in pose.gone:
        gaff(e, pose)
    if pose.round or pose.rope:                     # what goes from his hand to the net
        _, el, w = pose.arm(-1)
        q = pose.palm(-1)
        s0 = e.spot(q)
        if pose.round:                              # over his head, on its rope
            a = pose.round + .6
            o = tuple(p + d for p, d in zip(q, (5.6 * math.cos(a), 5.6 * math.sin(a), 3.2)))
            e.lay('cast', hose(e, [q, tuple((p + d) / 2 + (.5 if i == 2 else 0) for i, (p, d) in enumerate(zip(q, o))), o], [.45] * 3, (0, 0, 1), s0, n=6), lambda s: 'H')
            back = lambda b, d, z: tuple(p + d * k for p, k in zip(o, (math.cos(a - b), math.sin(a - b), z)))        # (it comes after the rope, and opens)
            e.lay('cast', hose(e, [o, back(.5, 2.6, .05), back(.9, 5.2, .0), back(1.3, 7.4, -.1)], [(1.0, 1.0), (1.6, 2.8), (1.9, 4.0), (1.4, 3.6)], (0, 0, 1), s0, n=14), lambda s: mesh(s.a / 26, s.t * 7, 'F', 'I'))
