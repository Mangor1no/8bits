"""Geese. Everybody in Wickhaven knows them, and everybody goes round by the other side. They were here first."""
from .drawing import COAT, EYE, GOLD, MS, PALE, TAU, Build, Frame, _with, chain, clamp, dazed, face, facing, hose, loft, lying, math, paw, ramp, ring, rod
from handdrawn.shades.skeleton import Pose

LOOKS = 'white', 'grey'
LOOK = 'white'
PAL = {**EYE, 'o': (58, 52, 78), **ramp('abcdef', '#7D7CA0', '#A3A6C4', '#CACDE0', '#E8EAF2', '#FBFBFD', '#FFFFFF'), **ramp('klmnp', '#8A8BAE', '#B3B6CF', '#D6D9E8', '#F2F3F8', '#FFFFFF'), **ramp('BCDE', '#A8481E', '#DB6E24', '#F79A34', '#FFC766')}
PALS = {'grey': {'o': (56, 44, 50), **ramp('abcdef', '#5E5258', '#7C6E6E', '#9C8E88', '#BDB0A4', '#DED4C6', '#F6F0E4'), **ramp('klmnp', '#5A4E56', '#766868', '#938480', '#B4A79C', '#D8CDBE')}}
BUILD = Build(hip=7.4)
EGG = [ring(t, a, b, c, n=22) for t, a, b, c in ((-9.4, 1.4, -.2, .8), (-7.4, 2.9, 1.2, 2.4), (-4.4, 4.2, 3.2, 4.2), (-.6, 4.7, 4.6, 5.1), (3.0, 4.4, 4.7, 4.8), (5.4, 3.2, 3.5, 3.4), (6.8, 1.0, 1.2, 1.2))]
SPEED = 46
STAND = Pose(eyes='open', neck=(4.8, 0, 11.6))
STAND.build = BUILD
LOOK_AT = {0: (((-3, 1), (2, 1)), ((-4, -1), (3, -1)), (0, -2)), 1: (((-2, 1), (2, 1)), ((-3, -1), (2, -1)), (0, -2)), 2: (((-1, 1),), ((-2, -1),), (0, -2))}
LOOKS_ = {'open': ('v', 'v'), 'cross': ('v', 'v'), 'shut': ('.', 'v'), 'hurt': ('vv', '.v'), 'dizzy': ('v.v', '.v.', 'v.v')}
CHARGE = dict(tell=620, wind='charge_windup', play='charge', loop=1, does='runs', shape='lane', len=170, w=18, run=820, dmg=12, push=14, trail='mob-feathers', ms=420, steady=1)
PECK = dict(tell=340, wind='attack_windup', play='attack', does='strike', shape='disc', at=17, r=17, go=8, dmg=8, push=6, fx='mob-peck', ms=340)
FIGHT = dict(name='Goose', role='Meadow', hp=460, game_hp=16, speed=SPEED, r=7, top=27, rest=[1000, 1900], ends='mob-off', rises='mob-off', lands=64, moves=[
    dict(id='charge', name='Mine, All of It', far=170, near=40, every=[3000, 5000], beats=[CHARGE],
         says=['it spreads its wings, as broad as it can, and honks; a red lane through Lio', 'it comes down the lane with its neck stretched out, hissing: 12', 'to the side of it: it needs a moment to turn round']),
    dict(id='peck', name='Peck', far=30, near=0, every=[0, 0], beats=[PECK], says=['its neck goes back', 'and comes forward: 8', 'any blow stops it; it will not forget it'])],
    card=dict(where='Wickhaven: the Goose Meadow', group=3, look='White ones and grey ones. They guard their meadow against wolves, shadows, children and the mayor, and they have not lost yet.'))


def _p(**kw):
    return _with(STAND, **kw)


def idle_():
    """It looks at one, with one eye, and then with the other."""
    return chain([_p(neck=(4.8 + (0, .2, .5, .4, .1, -.1)[i], (0, .3, 1.0, .9, -.6, -.9)[i], 11.6 + (0, .2, .4, .2, 0, -.2)[i]), at=(0, 0, (0, -.2, -.4, -.3, -.1, .1)[i]), eyes='shut' if i == 3 else 'open', tail=(0, 0, .6, -.6, .5, 0)[i]) for i in range(6)], loop=True)


def steps(i, far=2.6, high=1.8, wide=2.4):
    out = []
    for side in (1, -1):
        k = (i - (0 if side > 0 else 3)) % 6
        a, z = ((far, 0), (0, 0), (-far, .1), (-far * .8, high * .8), (.2, high), (far, high * .5))[k]
        out.append((a - .6, side * wide, z, (10, 0, -20, -34, 0, 14)[k]))
    return tuple(out)


FEET = ((.2, 2.4, 0, 0), (-.9, -2.4, 0, 0))


def waddle():
    """Its body rolls from one foot to the other; its head stays where it is, and then catches up."""
    return chain([_p(feet=steps(i), at=(0, .9 * math.cos(TAU * i / 6), (0, .7, .3)[i % 3]), tilt=7 * math.cos(TAU * i / 6), neck=(4.8 + (1.2, .3, -.8)[i % 3], -.5 * math.cos(TAU * i / 6), 11.4), tail=.7 * math.sin(TAU * i / 6)) for i in range(6)], loop=True)


def charge():
    """It makes itself tall and broad (3), and is off: its neck out, its wings beating (4)."""
    return ([_p(feet=FEET, at=(-.6, 0, .4), lean=-14, neck=(3.4, 0, 12.6), wings=.45, eyes='cross'), _p(feet=FEET, at=(-1.0, 0, .9), lean=-22, neck=(3.0, 0, 14.0), wings=1.0, flap=.5, eyes='cross', beak=1), _p(feet=FEET, at=(-1.0, 0, .7), lean=-20, neck=(3.4, 0, 13.6), wings=1.0, flap=.15, eyes='cross', beak=1)],
            [_p(feet=steps((i * 3) % 6 + (i % 2), 3.6, 2.4), at=(.6, 0, (0, 1.0, .2, 1.0)[i]), lean=12, neck=(12.0, (0, .5, 0, -.5)[i], 3.8), wings=.95, flap=(.55, .1, -.35, .15)[i], eyes='cross', beak=1) for i in range(4)])


def peck():
    return [_p(feet=FEET, at=(-.6, 0, 0), lean=-6, neck=(2.6, 0, 11.8), wings=.25, eyes='cross'), _p(feet=FEET, at=(-1.0, 0, .2), lean=-9, neck=(1.6, 0, 11.4), wings=.35, eyes='cross', beak=1),
            _p(feet=FEET, at=(1.6, 0, -.3), lean=14, neck=(12.6, 0, 1.6), wings=.5, flap=.3, eyes='cross', beak=1), _p(feet=FEET, at=(1.8, 0, -.4), lean=16, neck=(12.0, 0, .4), wings=.4, eyes='cross'), _p(feet=FEET, at=(.6, 0, 0), lean=4, neck=(7.0, 0, 9.4), wings=.15, eyes='open')]


def hurt_():
    return chain([_p(feet=FEET, at=(-2.0, 0, .5), lean=-14, neck=(2.0, 1.6, 11.6), wings=.7, flap=.4, eyes='hurt', beak=1), _p(feet=FEET, at=(-1.4, 0, 0), lean=-7, neck=(3.4, -.8, 11.4), wings=.4, eyes='hurt'), _p(feet=FEET, at=(-.4, 0, 0), neck=(5.0, 0, 11.2), wings=.1, eyes='shut')], STAND)


def death():
    """It sits down hard, its wings all over the place; stars; then it puts its head under its wing, and for today that is that."""
    sit = ((3.2, 2.9, .2, 40), (3.0, -2.9, .2, 40))
    return [_p(feet=((1.0, 2.4, 1.6, 20), (.2, -2.4, .9, 10)), at=(-2.0, 0, 1.6), lean=-22, neck=(1.4, 1.2, 12.0), wings=1.0, flap=.7, eyes='hurt', beak=1), _p(feet=sit, at=(-2.8, 0, -3.4), lean=-8, neck=(4.6, 1.8, 10.2), wings=.9, flap=-.3, eyes='dizzy', beak=1, stars=1),
            _p(feet=sit, at=(-2.8, 0, -3.6), lean=-4, neck=(5.0, -1.8, 9.6), wings=.5, flap=-.3, eyes='dizzy', stars=2), _p(feet=sit, at=(-2.8, 0, -3.6), lean=-2, neck=(5.0, 1.6, 9.0), wings=.25, flap=-.2, eyes='dizzy', stars=3),
            _p(feet=(), at=(-2.8, 0, -3.6), neck=(5.4, 1.6, 5.0), eyes='shut'), _p(feet=(), at=(-2.8, 0, -3.6), neck=(1.4, 2.6, 3.6), eyes='none', tuck=1), _p(feet=(), at=(-2.8, 0, -3.4), neck=(1.4, 2.6, 3.6), eyes='none', tuck=1)]


def actions():
    (one, two), p = charge(), peck()
    return {'idle': (idle_(), 250), 'walk': (waddle(), MS), 'charge_windup': (chain(one, STAND), 167), 'charge': (chain(two, loop=True), MS), 'attack_windup': (chain(p[:2], STAND), 125), 'attack': (chain(p[2:], p[1]), MS), 'hurt': (hurt_(), MS), 'death': (chain(death(), STAND), 125)}


def draw(e, pose):
    f = pose.hips().turned(pitch=pose.lean, roll=pose.tilt)
    snap = e.spot(f.o)
    feet = pose.feet if pose.feet != 0 else FEET
    for n, (a, r, z, up) in enumerate(feet or ()):
        name = ('right leg', 'left leg')[n]
        at = pose.at[0] * .6 + a, pose.at[1] * .3 + r, z
        e.lay(name, rod(e, f(-.4, (2.0, -2.0)[n], -3.4), (at[0] - .4, at[1], z + .8), ((0, .85), (1, .8)), snap, n=8), lambda s: GOLD(s, -.1))
        paw(e, name, at, lambda s: GOLD(s, -.05), (10, -10)[n], up, 2.5, 1.9, .9)
    g = lying(f)
    wag = pose.tail

    def coat(s):
        return COAT(s, .0 if s.p[0] > -2.6 else -.16)
    e.lay('body', loft(e, g, [[(a + (.16 * (t + 5) ** 2 * .3 if t < -5 else 0), b + (wag * (-t - 5) * .25 if t < -5 else 0), t) for a, b, t in r] for r in EGG], snap), coat)
    w = clamp(pose.wings, 0, 1)
    for side in (1, -1):
        name = ('right wing', 'left wing')[side < 0]
        if w < .2:                                                                  # folded: it lies along its back, three rows of feathers
            k = lying(f, (-1.6 - w, side * (4.1 + 2 * w), 1.2))
            e.lay(name, loft(e, k, [ring(t, a, b, c, n=14) for t, a, b, c in ((-7.6, .8, .4, .5), (-5.0, 2.1, 1.6, 1.0), (-.6, 3.0, 2.6, 1.3), (2.6, 2.4, 2.4, 1.2), (4.2, .8, .9, .5))], snap), lambda s: 'l' if (s.t + 9 + .5 * s.p[0]) % 3.0 < .8 and s.t < 1.6 else PALE(s, .02))
        else:                                                                       # spread: a hand of long feathers
            up = 9.0 * pose.flap
            a, b, c = f(1.2, side * 3.6, 2.6), f(.6, side * (3.6 + 6.4 * w), 4.6 + .5 * up), f(-2.4 - 2 * (1 - w), side * (3.8 + 13.0 * w), 4.0 + up)
            e.lay(name, hose(e, [a, tuple(.5 * (p + q) for p, q in zip(a, b)), b, tuple(.5 * (p + q) for p, q in zip(b, c)), c], [(.8, 2.4), (.9, 3.8), (.8, 4.6), (.7, 4.4), (.4, 1.6)], f.f, snap, n=12),
                  lambda s: None if s.p[1] < -.3 and s.t > .2 and (s.t * 9) % 1 > .62 + .4 * abs(s.p[1]) else 'l' if (s.t * 9) % 1 > .72 and s.p[1] < .2 else PALE(s, .06))
    n0 = f(4.4, 0, .8)
    head = f(*pose.neck)
    mid = tuple(.5 * (p + q) + d for p, q, d in zip(n0, head, f.way(1.9 * (pose.neck[2] > 5) - .2, 0, -.2)))
    tuck = pose.tuck
    e.lay('neck' if not tuck else 'body', hose(e, [n0, tuple(.5 * (p + q) for p, q in zip(n0, mid)), mid, tuple(.5 * (p + q) for p, q in zip(mid, head)), head], [3.2, 2.5, 2.0, 1.9, 2.0], f.r, snap, n=12), coat)
    if tuck:
        return
    hf = Frame(head, *(lambda b: (b.f, b.r, b.u))(pose.ground().turned(pitch=.5 * pose.lean + (14 if pose.neck[2] < 5 else 0))))
    hs = e.spot(head)
    e.lay('head', loft(e, lying(hf), [ring(t, a, b, c, n=14) for t, a, b, c in ((-2.9, .7, .7, .7), (-1.9, 2.5, 2.1, 2.2), (.3, 2.9, 2.3, 2.7), (2.0, 2.2, 1.9, 2.1), (2.9, .9, 1.0, 1.0))], hs), coat)
    drop = 1.1 if pose.beak else .35
    e.lay('beak', rod(e, hf(2.0, 0, .2), hf(6.3, 0, -.6), ((0, 1.45), (.6, 1.1), (1, .55)), hs, n=10), lambda s: GOLD(s, .08))
    if pose.beak:
        e.lay('beak', rod(e, hf(1.8, 0, -1.1), hf(5.2, 0, -2.2 - drop), ((0, 1.0), (1, .5)), hs, n=10), lambda s: 'C' if s.light > 0 else 'B')
    q = facing(e, hf)
    face(e, pose, q(1.9, 0, .6), 'head', LOOK_AT, LOOKS_, '', on=('head',))
    dazed(e, pose, (head[0], head[1], head[2] + 5), 6)
