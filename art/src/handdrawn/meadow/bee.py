"""Bumblebees, as fat as a loaf. The orchard is theirs as long as it is in bloom, and who shakes a tree has them all about his ears."""
from .drawing import COAT, EYE, MS, PALE, TAU, Build, Frame, _with, ball, chain, dazed, face, facing, hose, loft, lying, math, ramp, ring, rod, tones
from handdrawn.shades.skeleton import Pose

LOOKS = 'gold', 'rust'
LOOK = 'gold'
PAL = {**EYE, 'o': (66, 38, 26), **ramp('abcdef', '#B06A18', '#D88E22', '#F5B22E', '#FFD04E', '#FFE78C', '#FFF7D0'), **ramp('klmnp', '#3A2430', '#54343A', '#734A44', '#95665A', '#FFF2D8'), **ramp('STUV', '#8FB0D0', '#B8D4EA', '#DCEEF8', '#FFFFFF'), **ramp('BCDE', '#B36A1F', '#E9A02C', '#FFD04A', '#FFF0A0')}
PALS = {'rust': {'o': (70, 30, 24), **ramp('abcdef', '#A84A1C', '#CF6A28', '#EE8C3C', '#FFAF60', '#FFD29A', '#FFF0D4')}}
BUILD = Build(hip=11.5)
LOAF = [ring(t, a, b, c, n=22) for t, a, b, c in ((-7.6, .5, .5, .5), (-6.2, 2.6, 2.6, 2.7), (-3.6, 4.9, 4.9, 5.3), (-.4, 5.9, 5.8, 6.4), (2.8, 5.6, 5.4, 6.2), (5.0, 4.0, 4.0, 4.6), (6.3, 1.6, 1.8, 2.0))]
GLASS = tones('STUV', -.4, .0, .5)
LOOK_AT = {0: (((-4, 1), (2, 1)), ((-5, -2), (4, -2)), (-1, -2)), 1: (((-5, 1), (0, 1)), ((-6, -2), (1, -2)), (-2, -2)), 2: (((-4, 1),), ((-5, -2),), (-2, -2))}
SPEED = 50
STAND = Pose(eyes='open')
STAND.build = BUILD
DART = dict(tell=430, wind='attack_windup', play='attack', loop=1, does='runs', shape='lane', len=128, w=16, run=330, dmg=9, push=5, trail='mob-buzz', ms=380)
FIGHT = dict(name='Bumblebee', role='Meadow', hp=240, game_hp=9, speed=SPEED, r=5, top=20, rest=[900, 1700], ends='mob-off', rises='mob-dig', moves=[
    dict(id='dart', name='Dart', far=112, near=0, every=[0, 0], beats=[DART],
         says=['it stops in the air, and its hum goes up; a red lane through Lio', 'down the lane it comes, sting first: 9', 'they come one after the other: stand aside, and swat them as they turn round'])],
    card=dict(where='Wickhaven: the Orchard', group=4, look='As fat as a loaf of bread, with a coat of fur and wings that are much too small. Gold ones and rusty ones. The orchard is theirs as long as it is in bloom.'))


def _p(**kw):
    return _with(STAND, **kw)


BOB = (0, .7, 1.1, .7, 0, -.5)


def idle_():
    """It hangs in the air and hums: its wings are never still."""
    return chain([_p(at=(0, .4 * math.sin(TAU * i / 6), BOB[i]), flap=(1, -.2)[i % 2], tilt=3 * math.sin(TAU * i / 6), lean=-4, eyes='shut' if i == 4 else 'open') for i in range(6)], loop=True)


def fly():
    return chain([_p(at=(.4, .7 * math.sin(TAU * i / 6), BOB[i]), flap=(1, -.2)[i % 2], tilt=6 * math.sin(TAU * i / 6), lean=10) for i in range(6)], loop=True)


def dart():
    """Back, and it stands on its tail (3); then it is a streak (3)."""
    return ([_p(at=(-1.4, 0, 1.0), lean=-24, flap=1, eyes='cross'), _p(at=(-2.2, .4, 1.6), lean=-34, flap=-.2, eyes='cross', mouth='small'), _p(at=(-2.2, -.4, 1.4), lean=-34, flap=1, eyes='cross', mouth='small')],
            [_p(at=(1.4, 0, -2.4 + (0, .5, -.3)[i]), lean=(20, 14, 18)[i], long=.32, flap=(-.6, .3, -.3)[i], eyes='cross', sting=1) for i in range(3)])


def hurt_():
    return chain([_p(at=(-2.4, 0, .8), lean=-24, tilt=14, flap=1, eyes='hurt'), _p(at=(-1.6, 0, -.6), lean=-12, tilt=-10, flap=-.4, eyes='hurt'), _p(at=(-.5, 0, 0), tilt=4, flap=1, eyes='shut')], STAND)


def death():
    """It loses its height in a spin, bounces on its back, sees stars, and lies there and hums to itself."""
    return [_p(at=(-2.0, 0, .6), lean=-30, tilt=30, flap=1, eyes='hurt'), _p(at=(-2.8, .6, -4.0), turn=90, tilt=70, flap=-.3, eyes='dizzy'), _p(at=(-3.0, 0, -7.4), tilt=168, flap=.5, eyes='dizzy'), _p(at=(-3.0, 0, -4.8), tilt=184, flap=-.3, eyes='dizzy', stars=1),
            _p(at=(-3.0, 0, -7.2), tilt=176, flap=.3, eyes='dizzy', stars=2), _p(at=(-3.0, 0, -7.4), tilt=184, flap=.1, eyes='dizzy', stars=3), _p(at=(-3.0, 0, -7.4), tilt=180, flap=0, eyes='shut', stars=4)]


def actions():
    one, two = dart()
    return {'idle': (idle_(), MS), 'walk': (fly(), MS), 'attack_windup': (chain(one, STAND), 125), 'attack': (chain(two, loop=True), 60), 'hurt': (hurt_(), MS), 'death': (chain(death(), STAND), 110)}


def draw(e, pose):
    f = pose.hips().turned(pitch=pose.lean, roll=pose.tilt)
    snap = e.spot(f.o)
    g, x = lying(f), 1 + pose.long                                                  # (in a dart it is drawn out long)
    y = 1 / math.sqrt(x)

    def fur(s):
        t = s.t / x + .35 * math.sin(math.radians(s.a) * 9)
        if -5.0 < t < -3.0 or -.9 < t < 1.1:
            return 'klmn'[(s.light > -.2) + (s.light > .25) + (s.light > .8)]
        if t < -5.0:
            return PALE(s, 1.4) if s.light > -.3 else 'n'
        return COAT(s, .06)
    e.lay('body', loft(e, g, [[(a * y, b * y, t * x) for a, b, t in r] for r in LOAF], snap), fur)
    e.lay('sting', rod(e, f(-7.0 * x, 0, 0), f(-9.4 * x - pose.sting, 0, -.4), ((0, .8), (1, .2)), snap, n=6), lambda s: 'k')
    for side in (1, -1):
        root = f(-.6, side * 2.2, 5.0 * y)
        up = pose.flap
        tip = f(-3.4, side * (7.2 - 2.0 * up), 7.4 + 4.6 * up)
        mid = tuple(.5 * (a + b) + .8 * c for a, b, c in zip(root, tip, f.u))
        e.lay(('right wing', 'left wing')[side < 0], hose(e, [root, tuple(.5 * (a + b) for a, b in zip(root, mid)), mid, tuple(.5 * (a + b) for a, b in zip(mid, tip)), tip], [(.3, .8), (.4, 2.3), (.45, 3.1), (.4, 2.7), (.2, .8)], f.f, snap, n=12), lambda s: GLASS(s, .2))
        a, b, c = f(4.4, side * 1.6, 4.0), f(5.6, side * 3.0, 7.6), f(7.6, side * 3.8, 8.6)
        if side > 0 or abs(f.f[1]) > .3 or abs(f.f[0]) < .9:                        # (from the side one of them is enough: two are a blot)
            e.lay('feeler', hose(e, [a, b, c], [.3, .3, .62], f.r, snap, n=6), lambda s: 'l' if s.t > .8 else 'k')
        for n, t in enumerate((-1.6, 1.0, 3.2)):                                    # its legs hang down
            q = f(t, side * 2.6, -4.9 * y)
            e.lay('legs', rod(e, q, (q[0] - .6, q[1] + .2 * side, q[2] - 1.8), ((0, .6), (1, .55)), snap, n=6), lambda s: 'k')
    q = facing(e, f)
    face(e, pose, q(5.5 * x, 0, .9), 'body', LOOK_AT, on=('body',))
    dazed(e, pose, (f.o[0], f.o[1], f.o[2] + 9))
