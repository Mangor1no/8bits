"""Dew slimes: the dew that lies on the meadows in the morning. Some of it got up, with what grew there on its head. They are round, they wobble, and they jump on whoever treads on the grass."""
from .drawing import COAT, EYE, LEAF, MS, TAU, Build, Frame, _with, chain, clamp, face, facing, hose, loft, math, near, ramp, squashed, star, turned
from handdrawn.shades.skeleton import Pose

LOOKS = 'blue', 'rose', 'lemon'                     # three kinds of morning: a sheet for each (shades/sheets.py)
LOOK = 'blue'
PAL = {**EYE, 'o': (24, 52, 92), **ramp('abcdef', '#2A6AA6', '#3C8CCB', '#57AFE4', '#85CFF4', '#B7E8FC', '#F2FDFF'), **ramp('1234', '#22492F', '#39763C', '#62A548', '#A9D566'), **ramp('klmnp', '#8C7FA6', '#C9BCD2', '#F1E9EE', '#FFFFFF', '#FFFFFF'), **ramp('BCDE', '#B36A1F', '#E9A02C', '#FFD04A', '#FFF0A0')}
PALS = {'rose': {'o': (104, 34, 78), **ramp('abcdef', '#B94A86', '#DB6CA0', '#F18FB8', '#FBB6D0', '#FFD9E6', '#FFF7FA')},
        'lemon': {'o': (110, 66, 20), **ramp('abcdef', '#C58A1E', '#E3AD2C', '#F6CB48', '#FDE37A', '#FFF3B4', '#FFFEEE')}}
BUILD = Build(hip=0)
BODY = turned((0, 7.0), (.7, 8.0), (2.4, 8.5), (4.8, 8.1), (7.0, 6.9), (8.9, 4.9), (10.1, 2.6), (10.5, .6), n=24)
SPEED = 46
STAND = Pose()
STAND.build = BUILD
SPLASH = dict(tell=420, wind='attack_windup', play='attack', does='leap', shape='disc', at='lio', r=19, air=400, up=26, dmg=10, push=8, fx='mob-dew', shake=1, ms=660)
FIGHT = dict(name='Dew slime', role='Meadow', hp=300, game_hp=10, speed=SPEED, r=6, top=14, rest=[1100, 2000], ends='mob-off', rises='mob-dew', moves=[
    dict(id='splash', name='Splash', far=84, near=0, every=[0, 0], beats=[SPLASH],
         says=['it makes itself flat and wobbles; a red circle under Lio', 'it jumps on him and splashes: 10', 'one step aside, then hit it while it is still flat'])],
    card=dict(where='Wickhaven: the meadows round the town', group=4, look='The dew of the morning. Some of it got up again, with what was growing there on its head: a sprig, a daisy. In blue, in rose and in lemon. It only wants its meadow for itself.'))


def _p(**kw):
    return _with(STAND, **kw)


def idle_():
    """It breathes with all of itself: broad, and tall again; its sprig comes after it."""
    return chain([_p(press=(0, -.06, -.1, -.05, .03, .05)[i], flow=i / 6, eyes='shut' if i == 2 else 'open') for i in range(6)], loop=True)


def hop():
    """Down (2), off and up (2), and down again on the grass (2)."""
    return chain([_p(press=p, at=(a, 0, z), lean=l, flow=i / 6, eyes=w) for i, (p, a, z, l, w) in enumerate((
        (-.2, -.6, 0, 4, 'open'), (-.3, -1.0, 0, 8, 'open'), (.22, .8, 2.6, 10, 'up'), (.12, .9, 5.0, 2, 'up'), (.1, .5, 3.2, -6, 'open'), (-.24, 0, 0, -4, 'shut')))], loop=True)


def splash():
    """Flat (3, it wobbles), up (2), over (1), down and flat as a pancake (3), and itself again (1)."""
    return [
        _p(press=-.22, at=(-.8, 0, 0), eyes='cross', flow=.1), _p(press=-.38, at=(-1.4, .5, 0), tilt=5, eyes='cross', flow=.3), _p(press=-.36, at=(-1.4, -.5, 0), tilt=-5, eyes='cross', flow=.5),
        _p(press=.42, at=(1.8, 0, 1.0), lean=16, eyes='cross', mouth='open', flow=.6), _p(press=.2, at=(1.2, 0, 1.4), lean=6, eyes='cross', mouth='shout', flow=.7), _p(press=.16, at=(.8, 0, .8), lean=-8, eyes='cross', mouth='shout', flow=.8),
        _p(press=-.5, at=(.6, 0, 0), eyes='shut', mouth='open', flow=.9), _p(press=-.3, at=(.4, 0, 0), eyes='shut', flow=.1), _p(press=.14, at=(.2, 0, 0), eyes='open', flow=.3), _p(press=-.08, eyes='open', flow=.5)]


def hurt_():
    return chain([_p(press=-.26, at=(-2.2, 0, 0), lean=-16, eyes='hurt', mouth='open', flow=.2), _p(press=.14, at=(-1.4, 0, 0), lean=-8, eyes='hurt', flow=.5), _p(press=-.08, at=(-.5, 0, 0), eyes='shut', flow=.8)], STAND)


def death():
    """It goes flat, sees stars, and sinks into the grass: till tomorrow. What it had on its head stays up the longest."""
    return [_p(press=-.3, at=(-2.0, 0, 0), lean=-20, eyes='hurt', mouth='open', flow=.1), _p(press=.3, at=(-2.8, 0, 1.6), lean=-12, eyes='dizzy', mouth='open', flow=.3), _p(press=-.45, at=(-3.0, 0, 0), eyes='dizzy', stars=1, flow=.5),
            _p(press=-.56, at=(-3.0, 0, 0), eyes='dizzy', stars=2, flow=.7), _p(press=-.68, at=(-3.0, 0, 0), eyes='none', stars=3, flow=.9), _p(press=-.78, at=(-3.0, 0, 0), eyes='none', stars=4, flow=.1), _p(press=-.84, at=(-3.0, 0, 0), eyes='none', stars=5, flow=.3)]


def actions():
    one = splash()
    return {'idle': (idle_(), 150), 'walk': (hop(), MS), 'attack_windup': (chain(one[:3], STAND), 125), 'attack': (chain(one[3:], one[2]), MS), 'hurt': (hurt_(), MS), 'death': (chain(death(), STAND), MS + 17)}


def draw(e, pose):
    k = 1 + pose.press
    f = pose.hips().turned(pitch=pose.lean, roll=pose.tilt)
    snap = e.spot(f.o)
    wob = .5 * math.sin(TAU * pose.flow)
    wide = min(1.45, 1 / k ** .6) * (1 - .22 * max(0, pose.stars - 2))
    rings = squashed(BODY, k, wide)
    top = rings[-1][0][2]

    def jelly(s):
        if s.cap < 0:
            return 'a'
        x = s.light
        x = x if x > -.02 else -.02 - .95 * (x + .02)                               # the light goes through it, and comes out on the far side
        return 'abcdef'[sum(x + .012 * s.t > q for q in (-.2, .16, .5, .8, .97))]
    e.lay('body', loft(e, f, rings, snap), jelly)
    q = facing(e, f)
    lag = pose.lag(1.5, lambda p: p.hips().o, 2.4)
    at = lambda a, b, c: tuple(p + (.45 * d) for p, d in zip(q(a, b, c), lag))
    if k < .5:
        e.facing = 4                                                                # (so flat it has no face any more)
    face(e, pose, q(6.9 * wide, 0, 4.9 * k), 'body')
    if k > .55:                                                                     # where the light falls on it
        x, z = (near(c) for c in e.px(q(0, 0, top)))
        e.stamp((x - 5, z - 2), ('.ff', 'ff.', 'f..'), 'body', ('body',))
    stem = [q(0, 0, top - .5), at(.2, wob, top + 1.4), at(.3, 1.6 * wob, top + 3.0)]
    e.lay('sprig', hose(e, stem, [.5, .45, .4], q.r, snap, n=6), lambda s: '2')
    for side in (1, -1):
        tip = [at(0, .4 * side, top + .7), at(.5, side * 2.4, top + 2.5 + .5 * wob * side), at(.8, side * 4.6, top + 2.2 + wob * side)]
        e.lay('leaf', hose(e, tip, [(.4, .4), (.5, 1.5), (.2, .3)], q.f, snap, n=8), lambda s: LEAF(s, .1))
    x, z = (near(c) for c in e.px(stem[-1]))
    d = e.far(stem[-1]) + 9
    for j, row in enumerate(('.p.', 'pDp', '.p.')):
        for i, ch in enumerate(row):
            if ch != '.':
                e.at[x - 1 + i, z + 2 - j] = d, ch, 'flower', True
    for i in range(3 if pose.stars else 0):
        a = TAU * (i / 3 + pose.stars * .13)
        star(e, (f.o[0] + 7 * math.cos(a), f.o[1] + 7 * math.sin(a), top + 5.5), i + int(pose.stars))
