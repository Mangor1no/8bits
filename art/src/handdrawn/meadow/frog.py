"""Frogs from the mere. One jump is never enough for them."""
from .drawing import COAT, EYE, MS, PALE, TAU, Build, Frame, _with, ball, chain, dazed, facing, hose, loft, lying, math, near, paw, ramp, ring, rod
from handdrawn.shades.skeleton import Pose

LOOKS = 'green', 'amber', 'blue'
LOOK = 'green'
PAL = {**EYE, 'o': (22, 52, 40), **ramp('abcdef', '#1F6A3C', '#2F8C42', '#4FB148', '#82CF56', '#B9E874', '#EAFBB4'), **ramp('klmnp', '#8FAE62', '#C2D584', '#EAF0AE', '#FAFBD8', '#FFFFFF'), **ramp('BCDE', '#B36A1F', '#E9A02C', '#FFD04A', '#FFF0A0')}
PALS = {'amber': {'o': (86, 42, 20), **ramp('abcdef', '#A1501C', '#C87026', '#E79436', '#F8B856', '#FFDA8C', '#FFF3CC'), **ramp('klmnp', '#B99660', '#DCC088', '#F6E4B4', '#FFF6DC', '#FFFFFF')},
        'blue': {'o': (20, 44, 84), **ramp('abcdef', '#1F5C96', '#2C7CBC', '#469FDA', '#76C3EE', '#B2E2FA', '#E9F8FF'), **ramp('klmnp', '#8FA2B8', '#C0CEDC', '#E8EEF2', '#FBFCFC', '#FFFFFF')}}
BUILD = Build(hip=4.4)
TRUNK = [ring(t, a, b, c, n=24) for t, a, b, c in ((-7.0, .8, 1.2, 1.4), (-5.4, 2.6, 3.0, 4.4), (-2.4, 4.4, 4.0, 6.6), (1.2, 4.9, 4.0, 7.4), (4.2, 4.0, 3.6, 6.8), (6.2, 2.4, 2.6, 4.8), (7.0, .8, 1.0, 1.6))]
SPEED = 52
HAUNCH = (-3.2, 6.0, -1.0)
STAND = Pose(eyes='open', throat=0.0)
STAND.build = BUILD
LEAP = dict(tell=400, wind='attack_windup', play='attack', does='leap', shape='disc', at='lio', r=20, air=430, up=34, dmg=11, push=10, fx='mob-splash', shake=1, ms=560)
FIGHT = dict(name='Frog', role='Meadow', hp=360, game_hp=13, speed=SPEED, r=7, top=12, rest=[1300, 2300], ends='mob-off', rises='mob-dew', moves=[
    dict(id='hops', name='One More', far=104, near=0, every=[0, 0], beats=[LEAP, dict(LEAP, tell=300)],
         says=['it makes itself small, and its throat goes up; a red circle under Lio', 'it lands on him with all that it has: 11, and does it again at once', 'after the second jump it sits there and blinks'])],
    card=dict(where='Wickhaven: the Heron Pond, the shore of the mere', group=3, look='Green ones, amber ones and blue ones, as broad as they are long. At night one hears them as far as the market place. The heron has moved away.'))


def _p(**kw):
    return _with(STAND, **kw)


def idle_():
    """Its throat goes; now and then it blinks."""
    return chain([_p(throat=(0, .5, 1.0, .9, .4, .1)[i], press=(0, .02, .05, .04, .01, 0)[i], eyes='shut' if i == 4 else 'open') for i in range(6)], loop=True)


def hop():
    """Down (1), off (1, its legs long), over (1), its hands first (1), and it gathers itself (2)."""
    return chain([_p(press=-.12, at=(-.6, 0, -.8)), _p(at=(1.0, 0, 2.2), lean=-20, legs=.9), _p(at=(1.4, 0, 5.2), lean=-4, legs=.7), _p(at=(.9, 0, 3.0), lean=14, legs=.3), _p(press=-.16, at=(.2, 0, -1.0), lean=6), _p(press=-.04, at=(0, 0, -.2))], loop=True)


def leap():
    """Small (3), long (1), high (2), and flat on him (2); it blinks (2)."""
    return [
        _p(press=-.12, at=(-.8, 0, -1.0), lean=-4, eyes='cross', throat=.6), _p(press=-.2, at=(-1.4, 0, -1.4), lean=-10, eyes='cross', throat=1.3), _p(press=-.22, at=(-1.5, 0, -1.5), lean=-12, eyes='cross', throat=1.1),
        _p(at=(2.4, 0, 2.6), lean=-38, legs=1.15, long=.14, eyes='cross'), _p(at=(1.6, 0, 3.0), lean=-8, legs=.95, eyes='cross', gape=1), _p(at=(1.2, 0, 2.4), lean=14, legs=.5, eyes='cross', gape=1),
        _p(press=-.34, at=(.8, 0, -1.8), lean=4, legs=.2, splay=1, eyes='shut'), _p(press=-.2, at=(.5, 0, -1.2), splay=.5, eyes='shut'), _p(press=.05, at=(.2, 0, 0), eyes='open', throat=.3), _p(eyes='shut')]


def hurt_():
    return chain([_p(press=-.14, at=(-2.2, 0, .6), lean=-16, legs=.3, eyes='hurt', gape=1), _p(at=(-1.5, 0, 0), lean=-8, eyes='hurt'), _p(at=(-.5, 0, 0), eyes='shut')], STAND)


def death():
    """Over on its back, all four of it in the air; stars; then it is off, head first, as into water."""
    return [_p(at=(-2.0, 0, 2.2), lean=-40, legs=.6, eyes='hurt', gape=1), _p(at=(-3.0, 0, .6), lean=-168, legs=.5, splay=1, eyes='dizzy', stars=1), _p(at=(-3.0, 0, -.8), lean=-180, legs=.7, splay=1, eyes='dizzy', stars=2), _p(at=(-3.0, 0, -.8), lean=-176, legs=.4, splay=1, eyes='dizzy', stars=3),
            _p(at=(-3.0, 0, 1.4), lean=-60, legs=.6, eyes='open'), _p(at=(-3.0, 0, -.6), press=-.1, eyes='open', throat=.6), _p(at=(-3.0, 0, -1.4), press=-.25, eyes='shut')]


def actions():
    one = leap()
    return {'idle': (idle_(), 167), 'walk': (hop(), MS), 'attack_windup': (chain(one[:3], STAND), 125), 'attack': (chain(one[3:], one[2]), MS), 'hurt': (hurt_(), MS), 'death': (chain(death(), STAND), 125)}


def draw(e, pose):
    k, x = 1 + pose.press, 1 + pose.long
    f = pose.hips().turned(pitch=pose.lean, roll=pose.tilt)
    snap = e.spot(f.o)
    air = pose.legs
    over = f.u[2] < 0
    for side in (1, -1):                                                            # the long ones behind: folded beside it, or stretched out behind it
        name = ('right', 'left')[side < 0]
        hip = f(-3.6, side * 4.2, -.6)
        if air < .25:
            knee, foot = f(-.2, side * (7.6 + pose.splay), 1.0 * k), (f(-3.4, side * (7.0 + 2.5 * pose.splay), 0)[0], f(-3.4, side * (7.0 + 2.5 * pose.splay), 0)[1], .6)
        else:
            knee, foot = f(-5.6 - 2.6 * air, side * (5.8 + pose.splay), -1.4), f(-7.2 - 7.4 * air, side * (4.2 + 2 * pose.splay), -2.6 - 1.5 * air)
        e.lay(f'{name} hind leg', rod(e, hip, knee, ((-.1, 2.9), (.6, 2.7), (1.05, 1.9)), snap, n=12), lambda s: COAT(s, -.02))
        e.lay(f'{name} hind leg', rod(e, knee, foot, ((0, 1.7), (1, 1.1)), snap, n=10), lambda s: COAT(s, -.1))
        toes = f.way(1, 0, 0) if air < .25 and not over else f.way(-1, 0, -.3)
        e.lay(f'{name} hind leg', hose(e, [foot, tuple(a + 1.8 * b for a, b in zip(foot, toes)), tuple(a + 3.6 * b for a, b in zip(foot, toes))], [(.8, 1.0), (.6, 1.9), (.4, 1.5)], f.r, snap, n=8), lambda s: COAT(s, -.05))
        arm = f(3.4, side * 4.6, -1.4)
        if air < .25 and not over:
            hand = (f(4.6, 0, 0)[0], f(0, side * (4.9 + 2.6 * pose.splay), 0)[1], .6)
        else:
            hand = f(6.2 - 3 * pose.splay, side * (5.0 + 3 * pose.splay), -4.0 + 2 * pose.splay)
        e.lay(f'{name} arm', rod(e, arm, hand, ((-.1, 1.5), (1, 1.1)), snap, n=10), lambda s: COAT(s, .0))
        e.lay(f'{name} arm', ball(e, (hand[0] + .5, hand[1], hand[2]), 1.5, snap, n=10), lambda s: COAT(s, .05))
    g = lying(f)

    def skin(s):
        if s.p[0] < -1.3 - .09 * s.t:
            return PALE(s, .16)
        if pose.gape and s.t > 3.4 * x and -1.6 < s.p[0] < .9:
            return 'y' if s.p[0] > .2 else 'x'
        if s.t > 3.0 * x and abs(s.p[0] + .8) < .55:                                # its mouth goes right round its face
            return 'o'
        if s.p[0] > 2.6 and abs(((s.t + 20) * .9 + s.p[1] * .5) % 4.6 - 2.3) < .8 and abs(s.p[1]) < 5:
            return COAT(s, -.5)                                                     # the pattern of its back
        return COAT(s, .05)
    e.lay('body', loft(e, g, [[(a * k, b * k, t * x) for a, b, t in r] for r in TRUNK], snap), skin)
    if pose.throat > .2:
        e.lay('body', ball(e, f(4.6, 0, -2.0), 2.6 + 1.3 * pose.throat, snap, n=14), lambda s: PALE(s, .2))
    q = facing(e, f)
    for side in (1, -1):                                                            # its eyes stand on top of its head
        o = f(3.0, side * 4.0, 4.6 * k)
        name = ('right', 'left')[side < 0] + ' eye'
        e.lay(name, ball(e, o, 2.5, snap, n=14), lambda s: COAT(s, .12))
        if abs(e.facing) > 2 and not over:
            continue
        x0, z0 = (near(c) for c in e.px(tuple(a + b for a, b in zip(o, f.way(1.3, side * .5, .2)))))
        rows = {'open': ('jv', 'vv', 'vv'), 'cross': ('v.', 'jv', 'vv'), 'shut': ('..', 'oo', '..'), 'hurt': ('v.', '.v', 'v.'), 'dizzy': ('v.v', '.v.', 'v.v')}[pose.eyes]
        flip = (pose.eyes in ('cross', 'hurt')) and ((side > 0) != (e.facing == 0 and False)) and e.facing == 0 and side < 0
        e.stamp((x0 - 1, z0 + 1), [r[::-1] for r in rows] if flip else rows, name, (name,))
    dazed(e, pose, (f.o[0] + (3 if not over else -3), f.o[1], abs(f.o[2]) + 9))
