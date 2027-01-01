"""Hedgehogs: they live under the brambles at the edge of every field. They mean no harm, they only can't bear to be looked at: then they curl up, and roll."""
from .drawing import COAT, EYE, MS, PALE, TAU, Build, Frame, _with, ball, chain, dazed, face, facing, loft, lying, math, paw, ramp, ring, rod
from handdrawn.shades.skeleton import Pose

LOOKS = 'brown', 'dune'
LOOK = 'brown'
PAL = {**EYE, 'o': (52, 32, 40), **ramp('abcdef', '#4A3238', '#6A4842', '#8C6450', '#B48866', '#DDB88C', '#F8E4BE'), **ramp('klmnp', '#A87E62', '#D0A67E', '#EFCEA2', '#FDE8C8', '#FFF8EA'), **ramp('BCDE', '#B36A1F', '#E9A02C', '#FFD04A', '#FFF0A0')}
PALS = {'dune': {'o': (78, 50, 30), **ramp('abcdef', '#7A5638', '#A07446', '#C49658', '#E0BA78', '#F5DCA4', '#FFF6DA')}}
BUILD = Build(hip=4.6)
BACK = [ring(t, a, b, c, n=22) for t, a, b, c in ((-8.0, 1.2, 1.0, 1.2), (-6.6, 4.4, 2.8, 4.2), (-4.0, 6.4, 3.7, 6.0), (-.4, 7.0, 4.0, 6.6), (2.8, 6.2, 3.8, 6.0), (4.4, 5.0, 3.4, 5.0))]
SNOUT = [ring(t, a, b, c, n=18) for t, a, b, c in ((1.0, 5.2, 3.8, 5.6), (3.6, 5.2, 3.7, 5.6), (5.8, 4.3, 3.2, 4.7), (7.8, 2.7, 2.3, 2.7), (9.6, 1.6, 1.4, 1.5), (10.2, .5, .5, .5))]
ROWS = (-7.8, 1.6, 2), (-6.4, 4.8, 5), (-4.4, 6.6, 7), (-2.2, 7.1, 8), (-.2, 6.9, 8), (1.4, 6.2, 5)                           # its quills: how far along its back, how high it is there, how many of them side by side
LOOK_AT = {0: (((-4, 2), (2, 2)), ((-5, -1), (3, -1)), (-1, -2)), 1: (((-4, 2), (1, 2)), ((-6, -1), (1, -1)), (-1, -2)), 2: (((-1, 1),), ((-1, -2),), (0, -3))}
LOOKS_ = {'open': ('jv', 'vv', 'vv'), 'cross': ('v.', 'jv', 'vv'), 'shut': ('..', 'vv', '..'), 'hurt': ('v.', '.v', 'v.'), 'dizzy': ('v.v', '.v.', 'v.v')}
SPEED = 40
STAND = Pose(eyes='open')
STAND.build = BUILD
ROLL = dict(tell=560, wind='roll_windup', play='roll', loop=1, does='runs', shape='lane', len=150, w=17, run=560, dmg=11, push=10, trail='mob-dust', ms=520, steady=1)
FIGHT = dict(name='Hedgehog', role='Meadow', hp=380, game_hp=13, speed=SPEED, r=7, top=12, rest=[1300, 2300], ends='mob-off', rises='mob-dig', moves=[
    dict(id='roll', name='Roll', far=130, near=0, every=[0, 0], beats=[ROLL],
         says=['it curls up into a ball and trembles; a red lane through Lio', 'it rolls down the lane: 11, and comes to rest at its end', 'out of the lane, and go after it: it has to uncurl first'])],
    card=dict(where='Wickhaven: the orchard, the hedges between the fields', group=3, look='A snuffling ball of quills with a nose in front. It eats the beetles in the gardens, and everybody puts out milk for it. It only cannot bear to be looked at.'))


def _p(**kw):
    return _with(STAND, **kw)


def steps(i, far=1.8, high=1.4):
    """Four feet, crosswise. [(ahead, aside, up, toes up)]: front right, front left, hind right, hind left."""
    out = []
    for n, (f, r) in enumerate(((3.8, 3.2), (3.8, -3.2), (-3.4, 3.4), (-3.4, -3.4))):
        k = (i + (0, 3, 3, 0)[n]) % 6
        a, z = ((far, 0), (0, 0), (-far, 0), (-far * .8, high * .7), (.1, high), (far, high * .5))[k]
        out.append((f + a, r, z, (8, 0, -14, -24, 0, 10)[k]))
    return tuple(out)


FEET = tuple((f, r, 0, 0) for f, r in ((3.8, 3.2), (3.8, -3.2), (-3.4, 3.4), (-3.4, -3.4)))


def idle_():
    """It snuffles: its nose goes up and down and to the side."""
    return chain([_p(feet=FEET, lean=(0, -3, -6, -4, 2, 4)[i], turn=(0, 0, 5, 5, -4, -4)[i], press=(0, .02, .04, .03, 0, -.02)[i], eyes='shut' if i == 3 else 'open') for i in range(6)], loop=True)


def trot():
    return chain([_p(feet=steps(i), at=(0, 0, (0, .7, .4)[i % 3]), lean=(2, 0, -2)[i % 3], tilt=4 * math.cos(TAU * i / 6)) for i in range(6)], loop=True)


def curl():
    """Nose in, feet in (2), a ball (1), and it trembles (1)."""
    return [_p(feet=FEET, lean=18, press=.06, at=(-.8, 0, .2), eyes='cross'), _p(feet=FEET, lean=34, press=.1, at=(-1.2, 0, .4), eyes='shut', nose=.5), _p(ball=1, spin=0, at=(-1.4, .5, 0)), _p(ball=1, spin=-14, at=(-1.8, -.5, 0))]


def rolls():
    return chain([_p(ball=1, spin=60 * i + 30, at=(0, 0, (0, .8, 1.4, .8)[i % 4] * .5)) for i in range(6)], loop=True)


def hurt_():
    return chain([_p(feet=FEET, at=(-2.2, 0, .5), lean=-16, eyes='hurt'), _p(feet=FEET, at=(-1.5, 0, 0), lean=-8, eyes='hurt'), _p(feet=FEET, at=(-.5, 0, 0), lean=3, eyes='shut')], STAND)


def death():
    """Thrown on its back, its feet in the air; stars; and it curls up, and will not be spoken to any more."""
    air = tuple((f, r, 9.5, 180) for f, r in ((3.0, 2.8), (3.0, -2.8), (-2.6, 3.0), (-2.6, -3.0)))
    kick = tuple((f + (1, -1, -1, 1)[i], r, 9.5 + (1, 0, 0, 1)[i], 180) for i, (f, r, _, _) in enumerate(air))
    return [_p(feet=FEET, at=(-2.0, 0, 1.6), lean=-34, eyes='hurt'), _p(feet=air, at=(-3.0, 0, 1.2), back=1, eyes='dizzy', stars=1), _p(feet=kick, at=(-3.0, 0, -.2), back=1, eyes='dizzy', stars=2), _p(feet=air, at=(-3.0, 0, -.2), back=1, eyes='dizzy', stars=3),
            _p(ball=1, spin=0, at=(-3.0, 0, .8)), _p(ball=1, spin=-10, at=(-3.0, 0, -.2)), _p(ball=1, spin=-4, at=(-3.0, 0, -.4))]


def actions():
    return {'idle': (idle_(), 167), 'walk': (trot(), MS), 'roll_windup': (chain(curl(), STAND), 110), 'roll': (rolls(), MS - 20), 'hurt': (hurt_(), MS), 'death': (chain(death(), STAND), 125)}


def bristle(e, spots, snap, long=3.5):
    """Each of them drawn: dark where it grows, light at its tip, and a dark gap beside it."""
    for q, way in spots:
        tip = tuple(a + long * b for a, b in zip(q, way))
        e.lay('quills', rod(e, tuple(a - .8 * b for a, b in zip(q, way)), tip, ((0, 1.25), (.55, .95), (1, .25)), snap, n=6), lambda s: 'f' if s.t > long * .95 and s.light > .2 else COAT(s, .24) if s.t > long * .5 else COAT(s, -.3))


def along(f, k=1.0):
    """Where the quills of its back stand, and which way: up and away from its nose."""
    out = []
    for j, (t, high, n) in enumerate(ROWS):
        for i in range(n):
            a = math.radians((i - (n - 1) / 2) * 200 / max(n, 5) + (6 if j % 2 else -6))
            up, r = math.cos(a), math.sin(a)
            w = (-.85, .78 * r, .78 * up) if t < 1 else (-.4, .6 * r, .9 * up)
            d = math.sqrt(sum(c * c for c in w))
            out.append((f(t, high * .95 * r * k, high * up * k - .2), f.way(*(c / d for c in w))))
    return out


def draw(e, pose):
    k = 1 + pose.press
    if pose.ball:
        o = (pose.at[0], pose.at[1], 7.4 + pose.at[2])
        f = Frame(o).turned(yaw=pose.turn).turned(pitch=pose.spin)
        snap = e.spot(o)
        e.lay('body', ball(e, o, 6.6, snap, n=18), lambda s: 'a' if s.light < .1 else 'b')
        spots = []
        for i in range(74):                                                         # all round it, evenly (a sunflower's rule)
            z = 1 - 2 * (i + .5) / 74
            a, r = i * 2.39996, math.sqrt(1 - z * z)
            w = f.way(r * math.cos(a), z, r * math.sin(a))
            spots.append((tuple(c + 6.0 * d for c, d in zip(o, w)), w))
        bristle(e, spots, snap, 3.0)
        return
    f = pose.hips().turned((0, 0, 0), pitch=pose.lean, roll=pose.tilt)
    if pose.back:
        f = f.turned(roll=180)
    snap = e.spot(f.o)
    for n, (a, r, z, up) in enumerate(pose.feet or FEET):
        q = pose.ground()(a, r, 0)
        paw(e, ('front right leg', 'front left leg', 'hind right leg', 'hind left leg')[n], (pose.at[0] * .6 + q[0], pose.at[1] + q[1], z + (pose.at[2] if pose.back else 0)), lambda s: PALE(s, -.2), pose.turn, up if up < 90 else 0, 2.0, 1.6, 1.6)
    g = lying(f)
    e.lay('body', loft(e, g, [[(a * k, b * k, t) for a, b, t in r] for r in BACK], snap), lambda s: PALE(s, -.2) if s.p[0] < -2.0 else 'b' if s.light > .2 else 'a')
    bristle(e, along(f, k), snap)
    far = 1 - .5 * pose.nose
    e.lay('head', loft(e, g, [[(a - .7, b + .4, 1.0 + (t - 1.0) * far) for a, b, t in r] for r in SNOUT], snap), lambda s: PALE(s, .1 if s.p[0] > -1.6 else -.15))
    for side in (1, -1):
        e.lay('ear', ball(e, f(2.6, side * 4.5, 4.4), 1.5, snap, n=10, f=f), lambda s: 'l' if s.light > .1 else 'k')
    e.lay('nose', ball(e, f(1.0 + 9.3 * far, 0, -.6), 1.5, snap, n=10), lambda s: 'w' if s.light > .9 else 'v')
    q = facing(e, f)
    if not pose.back or abs(e.facing) < 3:
        face(e, pose, q(6.0, 0, 1.6), 'head', LOOK_AT, LOOKS_, 'xx', on=('head',))
    dazed(e, pose, (f.o[0] + 4, f.o[1], f.o[2] + 9))
