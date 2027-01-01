"""Toadlings: toadstools that went for a walk. Two short feet, a sleepy face under a hat that is too big, and the whole hat is full of spores."""
from .drawing import EYE, GAY, MS, PALE, TAU, Build, Frame, _with, ball, chain, face, facing, loft, math, ramp, ring, star, turned
from handdrawn.shades.skeleton import Pose

LOOKS = 'red', 'honey', 'sky'                       # their hats
LOOK = 'red'
PAL = {**EYE, 'o': (74, 32, 44), **ramp('qrstu', '#8E2436', '#BE3A3C', '#E0553F', '#F47F55', '#FFB888'), **ramp('klmnp', '#A47C6C', '#CFAE90', '#EED8B4', '#FFF2D6', '#FFFFFF'), **ramp('abcdef', '#8A6250', '#B08868', '#CFAE8A', '#E8CFA8', '#F8E8CC', '#FFFFFF'), **ramp('BCDE', '#B36A1F', '#E9A02C', '#FFD04A', '#FFF0A0')}
PALS = {'honey': {'o': (78, 44, 24), **ramp('qrstu', '#8A5620', '#B97A28', '#DDA038', '#F4C65C', '#FFE79C')},
        'sky': {'o': (28, 52, 84), **ramp('qrstu', '#27608C', '#3A86B4', '#58AED2', '#8CD2E8', '#CDF2FA')}}
BUILD = Build(hip=1.6)
STALK = turned((0, 4.8), (1.2, 5.4), (3.6, 5.3), (7.6, 4.6), (11.6, 4.0), n=20)
HAT = turned((-1.2, 3.6), (-1.5, 7.6), (-.5, 9.2), (1.2, 9.4), (3.4, 8.5), (5.4, 6.6), (6.9, 4.0), (7.6, .8), n=28)
DOTS = [(a, t, r) for a, t, r in ((14, 1.9, 1.9), (76, 2.3, 1.7), (138, 1.9, 1.9), (200, 2.4, 1.8), (262, 1.9, 1.8), (318, 2.4, 1.6), (48, 5.2, 1.5), (168, 5.3, 1.6), (286, 5.3, 1.5))]
SPEED = 34
STAND = Pose(rf=(.6, 2.6, 0, 0, 12), lf=(.6, -2.6, 0, 0, -12))
STAND.build = BUILD
PUFF = dict(tell=640, wind='attack_windup', play='attack', does='strike', shape='disc', at=0, r=36, dmg=11, push=10, fx='mob-spores', shake=1, ms=700, stays=dict(r=30, ms=1500, dmg=4, fx='mob-spores-lie'))
FIGHT = dict(name='Toadling', role='Meadow', hp=420, game_hp=14, speed=SPEED, r=7, top=20, rest=[1300, 2200], ends='mob-off', rises='mob-dig', moves=[
    dict(id='puff', name='Puff', far=34, near=0, every=[0, 0], beats=[PUFF],
         says=['it pulls its hat down over its face and shakes; a red circle round it', 'up flies the hat, and a cloud of spores with it: 11', 'the cloud hangs there for a moment: step out, strike as it pulls the hat down'])],
    card=dict(where='Wickhaven: the Mushroom Ring, and under every tree', group=3, look='A toadstool that got tired of standing. Short legs, a sleepy face, and a hat that is too big for it. Red ones, honey ones and blue ones, and nobody has ever found out who decides that.'))


def _p(**kw):
    return _with(STAND, **kw)


def idle_():
    """It nods off, and wakes up with a start."""
    return chain([_p(press=(0, -.03, -.06, -.07, -.04, .04)[i], hat=(0, -.3, -.7, -.9, -.6, .7)[i], eyes=('open', 'open', 'shut', 'shut', 'shut', 'open')[i], tilt=(0, 1, 2, 3, 2, 0)[i]) for i in range(6)], loop=True)


def waddle():
    """From one foot to the other, and the hat is always a little late."""
    out = []
    for i in range(6):
        s, up = math.cos(TAU * i / 6), (0, .9, .5)[i % 3]

        def foot(side):
            k = (i - (0 if side > 0 else 3)) % 6
            f, z = ((1.8, 0), (.4, 0), (-1.0, .1), (-1.6, 1.3), (.2, 1.9), (1.8, .8))[k]
            return f + .4, side * 2.6, z, (10, 0, -14, -30, 0, 16)[k], side * 12
        out.append(_p(rf=foot(1), lf=foot(-1), at=(0, .7 * s, up), tilt=8 * s, lean=4, hat=(.1, .5, -.3)[i % 3], sway=-6 * math.cos(TAU * (i - 1) / 6)))
    return chain(out, loop=True)


def puff():
    """Its hat comes down (3, it shakes), and flies up (1), high (1); it settles, and looks whether that helped (4)."""
    return [
        _p(press=-.14, hat=-2.2, eyes='shut', tilt=-5), _p(press=-.22, hat=-3.4, eyes='none', tilt=6, sway=-5), _p(press=-.22, hat=-3.4, eyes='none', tilt=-6, sway=5),
        _p(press=.2, hat=2.0, eyes='hurt', mouth='open', at=(0, 0, .8)), _p(press=.26, hat=4.6, eyes='hurt', mouth='shout', at=(0, 0, 1.6), rf=(.6, 2.8, 1.2, 0, 20), lf=(.6, -2.8, 1.2, 0, -20)), _p(press=.08, hat=3.0, eyes='hurt', mouth='open', at=(0, 0, .3)),
        _p(press=-.16, hat=-1.4, eyes='shut'), _p(press=-.05, hat=.5, eyes='open', tilt=3), _p(eyes='open', tilt=-1)]


def hurt_():
    return chain([_p(press=-.16, at=(-1.8, 0, 0), lean=-16, hat=1.6, sway=14, eyes='hurt', mouth='open'), _p(press=.06, at=(-1.2, 0, 0), lean=-9, hat=.9, sway=8, eyes='hurt'), _p(at=(-.4, 0, 0), lean=-3, hat=-.5, eyes='shut')], STAND)


def death():
    """It sits down, sees stars, draws its feet in, and is a toadstool again that has never been anything else."""
    sit = dict(rf=(3.6, 3.0, .3, 50, 20), lf=(3.6, -3.0, .3, 50, -20))
    return [_p(press=-.1, at=(-2.4, 0, .6), lean=-24, hat=2.4, sway=18, eyes='hurt', mouth='open', rf=(1.4, 2.6, 1.4, 30, 12), lf=(1.0, -2.6, .8, 20, -12)), _p(press=-.2, at=(-2.8, 0, -1.4), lean=-14, hat=3.0, sway=10, eyes='dizzy', mouth='open', stars=1, **sit),
            _p(press=-.24, at=(-2.8, 0, -1.6), lean=-8, hat=-.4, eyes='dizzy', stars=2, **sit), _p(press=-.24, at=(-2.8, 0, -1.6), lean=-4, hat=-.8, sway=-6, eyes='dizzy', stars=3, **sit),
            _p(press=-.3, at=(-2.8, 0, -1.6), hat=-1.6, eyes='shut', gone=('feet',)), _p(press=-.42, at=(-2.8, 0, -1.6), hat=-1.8, eyes='none', gone=('feet',)), _p(press=-.36, at=(-2.8, 0, -1.6), hat=-1.2, eyes='none', gone=('feet',))]


def actions():
    one = puff()
    return {'idle': (idle_(), 250), 'walk': (waddle(), MS), 'attack_windup': (chain(one[:3], STAND), 125), 'attack': (chain(one[3:], one[2]), MS), 'hurt': (hurt_(), MS), 'death': (chain(death(), STAND), 125)}


def draw(e, pose):
    k = 1 + pose.press
    h = pose.hips()
    f = h.turned(pitch=pose.lean, roll=pose.tilt)
    snap = e.spot(f.o)
    if 'feet' not in pose.gone:
        for side, name in ((1, 'right leg'), (-1, 'left leg')):
            x, r, z, up, out = pose.rf if side > 0 else pose.lf
            g = Frame((pose.at[0] * .6 + x, pose.at[1] * .4 + r, z)).turned(yaw=out, pitch=-up)
            e.lay(name, loft(e, Frame(g.o, g.u, tuple(-q for q in g.r), g.f), [ring(t, a, .1, b, n=12) for t, a, b in ((-1.7, .8, .9), (-1.1, 2.0, 1.7), (.8, 2.1, 2.0), (2.0, 1.5, 1.5), (2.6, .5, .5))], e.spot(g.o)), lambda s: PALE(s, -.3))
    e.lay('body', loft(e, f, [[(a, b, t * k) for a, b, t in r] for r in STALK], snap), lambda s: 'k' if s.t < .8 and s.light < 0 else PALE(s, -.05 - (.5 if s.t > 8.0 * k else 0)))
    q = facing(e, f)
    if pose.hat > -3:
        face(e, pose, q(5.0, 0, 4.2 * k), 'body')
    g = f.turned((0, 0, 10.9 * k + pose.hat), pitch=.4 * pose.lean, roll=pose.sway)
    hs = e.spot(g.o)

    def hat(s):
        if s.cap < 0 or s.t < -.7 and s.n[1] < .1:
            return 'k' if int(s.a / 15) % 2 else 'l'                                # (the gills)
        for a, t, r in DOTS:
            a = math.radians(a + 20)
            far = math.dist(s.p, (math.cos(a) * (9.3 - .16 * t * t), math.sin(a) * (9.3 - .16 * t * t), t))
            if far < r:
                return 'p' if s.light > .3 else 'n' if s.light > -.2 else 'm'
        return GAY(s, .02)
    e.lay('hat', loft(e, g, HAT, hs), hat)
    for i in range(3 if pose.stars else 0):
        a = TAU * (i / 3 + pose.stars * .13)
        star(e, (g.o[0] + 7 * math.cos(a), g.o[1] + 7 * math.sin(a), g.o[2] + 9.5), i + int(pose.stars))
