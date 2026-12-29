"""The snuffer: a lamplighter whom nobody relieved. He used to light the lamps of Wickhaven; now he goes round and puts out whatever burns, and wears the candles on his hat. The brass at the end of his pole is still polished:
he was always proud of it."""
from .drawing import LINEN, PLUM, SMOKE, arm, eyes, hat, jag, leg, loft, math, ring, rod, skirt, skull, snuffer, torso, turned, wisps, worn
from .poses import _with, chain, hurt, idle, standing, walk
from .skeleton import EYES, Build, Frame

BUILD = Build(hip=5.6, thigh=2.9, shin=2.7, neck=5.2, skull=3.6, shoulder=(-.1, 3.1, 4.3), upper=3.3, lower=3.2, hands=((2.4, 5.0, 1.6), (1.4, -4.4, .2)))
COAT = [ring(t, a, b, c, n=18) for t, a, b, c in ((-1.4, 2.6, 2.6, 3.0), (1.0, 2.5, 2.6, 2.9), (3.2, 2.7, 2.8, 3.5), (4.8, 2.1, 2.2, 2.9), (5.6, 1.6, 1.6, 2.0))]
TAILS = [ring(t, a, b, c, n=26) for t, a, b, c in ((-4.9, 3.9, 4.5, 4.4), (-2.6, 3.2, 3.6, 3.7), (.2, 2.7, 2.7, 3.1))]
CAPELET = [ring(t, a, b, c, n=24) for t, a, b, c in ((1.4, 4.2, 4.2, 5.0), (3.2, 3.6, 3.7, 4.5), (5.0, 2.3, 2.4, 2.9))]
COLLAR = [ring(t, a, a, a, n=20) for t, a in ((4.6, 2.5), (6.9, 3.3))]
BRIM = [ring(t, a, b, c, n=24) for t, a, b, c in ((-.3, 5.4, 6.4, 6.4), (.2, 5.5, 6.5, 6.5), (.8, 3.8, 3.8, 3.8))]
CROWN = turned((.3, 3.7), (1.6, 3.5), (2.5, 2.4), (2.8, 1.0), n=18)
STUBS = (3.0, 3.4, 2.6), (.4, -4.7, 3.4), (-3.6, 2.2, 3.0), (-.2, 0, 5.6)        # the candles: ahead, to its right, how high they stand

HELD = dict(long=16, back=7.0, head=6.4, tall=6.2)
SPEED = 26
ASIDE = {'down-side': dict(rh=(-.6, 6.6, 8.2), way=(120, 78)), 'up-side-left': dict(rh=(-1.4, 6.6, 8.2), way=(120, 80)), 'side-left': dict(rh=(4.4, 4.6, 8.2), way=(40, 80))}         # (there his pole would stand before his face, or behind him)
STAND = standing(BUILD, way=(60, 80), lean=5.0, nod=0.0, seen=ASIDE)
SURE = {v: {'sure': 1} for v in EYES}
WHIRL = dict(play='whirl', does='strike', shape='disc', at=0, dmg=26, push=18, shake=2, fx='mob-lightsout')
FIGHT = dict(name='Snuffer', role='Brute', hp=2300, game_hp=74, speed=SPEED, r=7, top=28, rest=[900, 1500], moves=[
    dict(id='lightsout', name='Lights Out', far=48, near=0, every=[4800, 7000], beats=[
        dict(WHIRL, tell=560, wind='whirl_windup', r=36, ms=420),
        dict(WHIRL, tell=260, r=48, fx='mob-lightsout-far', ms=560, steady=1)],
        says=['he takes his pole by its end; a red circle all round him', 'he swings it round himself twice, and the second time it goes farther: 26 each', 'out, and wait for the second one before you go in again']),
    dict(id='snuff', name='Snuff', far=50, near=0, every=[0, 0], beats=[dict(tell=560, wind='attack_windup', play='attack', does='strike', shape='disc', at=32, r=26, go=14, dmg=36, push=8, fx='mob-clong', shake=3, ms=560)],
         says=['his pole goes up behind him; a red circle before him', 'the brass bell comes down over whoever stands there: 36, and it rings', 'he is slow: past him, and two blows break the next one'])],
    card=dict(where='Whispering Woods, the lamp road to Wickhaven', group=2, look='A lamplighter whom nobody relieved. He used to light the lamps; now he goes round and puts out whatever burns, and wears the candles on his hat. Only the brass bell at the end of his pole still shines.'))


def snuff():
    """The pole goes up and back over his head, both hands on it (3), and comes down (1), the bell on the floor (2), and up again (2)."""
    s = STAND
    on = lambda k: dict(rf=(-1.8 + 6.2 * k, 2.3, 1.4 * math.sin(math.pi * k), 0, 14), lf=(1.4 - 3.0 * k, -2.3, 0, -30 * k, -12))
    return [
        _with(s, at=(-.4, 0, -.4), twist=12, look=-8, rh=(1.6, 4.4, 14.2), lh=(.6, 1.4, 11.6), way=(20, 84), eyes='open', seen={}, **on(0)),
        _with(s, at=(-1.5, .2, -.8), twist=20, look=-16, lean=-8, nod=-4, rh=(-.8, 3.8, 17.4), lh=(.4, 1.6, 14.0), way=(168, 66), eyes='wide', wind=(.3, 0, -.1), seen={}, **on(0)),
        _with(s, at=(-1.8, .2, -1.0), twist=22, look=-18, lean=-10, nod=-6, rh=(-1.4, 3.6, 17.6), lh=(0, 1.5, 14.4), way=(172, 56), eyes='wide', wind=(.2, 0, -.1), seen={}, **on(0)),
        _with(s, at=(2.6, 0, -.6), twist=-6, look=4, lean=20, nod=4, rh=(6.2, 1.8, 15.2), lh=(3.2, -.8, 13.2), way=(0, 34), eyes='wide', wind=(-.8, 0, .4), seen={}, **on(1)),
        _with(s, at=(3.8, 0, -1.8), twist=-14, look=8, lean=30, nod=8, rh=(7.6, 1.0, 9.0), lh=(3.8, -1.2, 9.4), way=(-2, -6), eyes='wide', wind=(-.4, 0, .6), seen={}, **on(1)),
        _with(s, at=(3.6, 0, -1.9), twist=-14, look=8, lean=30, nod=8, rh=(7.4, 1.0, 8.6), lh=(3.6, -1.2, 9.2), way=(-2, -5), wind=(.1, 0, -.3), seen={}, **on(1)),
        _with(s, at=(2.6, 0, -1.0), twist=-4, look=2, lean=19, rh=(6.0, 2.4, 9.4), lh=(2.6, -1.8, 9.0), way=(4, 14), seen={}, **on(.9)),
        _with(s, at=(1.0, 0, -.3), twist=0, lean=9, rh=(3.8, 4.4, 8.8), lh=(2.0, -3.4, 7.8), way=(12, 56), seen={}, **on(.45)),
    ]


def round_():
    """Low, the pole far out behind him (2); then once round with all of him (5). The second time it follows from the first."""
    out = lambda turn, **kw: _with(STAND, **{**dict(turn=turn, at=(0, 0, -1.4), lean=8, nod=2, rh=(5.6, 1.6, 8.8), lh=(4.0, -1.4, 8.6), way=(0, 3), mouth=(1, 0, 0), rf=(-1.6, 2.8, 0, 0, 26), lf=(1.8, -2.8, 0, 0, -20), eyes='wide', seen=SURE), **kw})
    return [
        out(70, at=(0, 0, -.8), twist=10, look=-30, way=(0, 10), eyes='open'),
        out(104, twist=16, look=-60, way=(0, 6), wind=(.2, .2, 0)),
        out(10, tilt=4, wind=(.1, .9, .4)),
        out(-62, tilt=-4, wind=(.1, 1.0, .6)),
        out(-134, tilt=4, wind=(.1, 1.0, .6)),
        out(-206, tilt=-4, wind=(.1, .9, .5)),
        out(-258, tilt=2, wind=(0, .3, .1)),
    ]


def death():
    """All his candles go out at once; pole and hat are what is left."""
    s = STAND
    top = BUILD.hip + 1 + BUILD.neck + BUILD.skull + 2.4
    away = dict(at=(-4.6, 0, .2), lean=-30, nod=-30, cock=12, twist=18, rf=(-.4, 2.6, 2.0, 34, 24), lf=(-3.2, -2.6, .6, 20, -20), rh=(-1.6, 6.4, 11.6), lh=(-1.2, -6.2, 10.8), eyes='shut', wind=(.7, 0, .5), seen={})
    return [
        _with(s, at=(-2.4, 0, .2), lean=-20, nod=-24, cock=10, twist=14, rf=(.8, 2.4, .4, 24, 20), lf=(-1.8, -2.4, 0, 0, -14), rh=(1.8, 6.4, 11.0), lh=(1.4, -6.2, 10.0), way=(40, 74), eyes='hurt', wind=(.8, 0, .3), seen={}),
        _with(s, **away, melt=.14, loose={'held': (-1, 9.6, 1, 10.4, 66, 0)}),
        _with(s, **away, melt=.32, loose={'held': (-1, 10.6, 1.5, 9.0, 40, 0), 'hat': (-6.4, 0, 0, top + 1.2, 0, -14, 10)}),
        _with(s, **away, melt=.52, loose={'held': (-1, 11.6, 2, 5.6, 16, 0), 'hat': (-5.6, 0, 0, 11.0, 0, -22, 16)}),
        _with(s, **away, melt=.76, loose={'held': (-1, 12.6, 2, 1.0, 5, 1), 'hat': (-4.8, 0, 0, 3.0, 0, -8, 20)}),
        _with(s, **away, melt=1.1, loose={'held': (-1, 12.6, 2, 2.0, 8, 1), 'hat': (-4.2, .4, 0, 4.4, 0, 4, -8)}),
        _with(s, **away, melt=1.1, loose={'held': (-1, 12.6, 2, 1.0, 5, 1), 'hat': (-4.0, .8, 0, 1.0, 0, 0, 0)}),
    ]


def actions():
    one, two = snuff(), round_()
    return {
        'idle': (idle(STAND), 167), 'walk': (walk(STAND, SPEED, lean=10, arms=.35, bob=(0, -1.2, .8)), 83),
        'attack_windup': (chain(one[:3], STAND), 125), 'attack': (chain(one[3:], one[2]), 83),
        'whirl_windup': (chain(two[:2], STAND), 167), 'whirl': (chain(two[2:], two[1]), 83),
        'hurt': (hurt(STAND, far=1.6), 83), 'death': (chain(death(), STAND), 83)}


def draw(e, pose):
    torso(e, pose, COAT, lambda s: 'w' if -.7 < s.t < .3 else SMOKE(s, .02))
    skirt(e, pose, TAILS, lambda s: None if s.t < -4.9 + 2.0 * jag(s.a + 14, 36) or abs(s.a) < 7 and s.t < -.6 else SMOKE(s, .22 * math.sin(math.radians(s.a) * 5)), wave=.5)
    for side in (1, -1):
        leg(e, pose, side, lambda s: SMOKE(s, -.3), lambda s: PLUM(s, -.1), thick=(1.4, 1.3), shoe=(2.6, 1.4, 1.6), shaft=1.8)
        arm(e, pose, side, lambda s: SMOKE(s, .04), lambda s: SMOKE(s, -.25), cuff=lambda s: PLUM(s, .1), thick=(1.45, 1.5), big=1.4)
    c = pose.chest()
    e.lay('capelet', loft(e, c, CAPELET, e.chest_snap, caps=False, inside=True), lambda s: None if s.t < 1.4 + 1.1 * jag(s.a, 30) else wax(s) or PLUM(s, .1))
    e.lay('collar', loft(e, c, COLLAR, e.chest_snap, caps=False, inside=True), lambda s: None if abs(s.a) < 42 else PLUM(s, -.12))
    skull(e, pose, 3.6, lambda s: 'v')
    f, snap = worn(e, pose, (-.5, 0, 2.7))
    f = f if 'hat' in pose.loose else f.turned(pitch=-6)
    e.lay('hat', loft(e, f, BRIM, snap), lambda s: 'v' if s.cap < 0 else 'a' if s.t < -.05 else SMOKE(s, -.32))
    e.lay('hat', loft(e, f, CROWN, snap), lambda s: 'B' if s.t < .9 else SMOKE(s, -.2))
    for x, y, high in STUBS:                        # the candles that he has put out
        z = 2.6 if not y and x < 1 else .3
        e.lay('hat', rod(e, f(x, y, z), f(x, y, high), ((0, 1.0), (1, .9)), snap, n=8), lambda s, x=x: 'I' if s.light > .0 else 'H')
        e.lay('hat', rod(e, f(x, y, high), f(x, y, high + .8), ((0, .42), (1, .42)), snap, n=6), lambda s: 'a')
    eyes(e, pose, spots={0: ((-3, 0), (1, 0)), 1: ((-1, 0), (2, 0)), 2: ((2, 0),)})
    if 'pole' not in pose.gone:
        snuffer(e, pose)


def wax(s):
    """What ran down on his shoulders in all those years."""
    k = (s.a + 200) % 47
    return 'H' if k < 9 and s.t > 2.4 + (s.a % 3) * .3 else 'G' if k < 9 and s.t > 1.9 else None
