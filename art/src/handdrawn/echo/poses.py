"""The Echo's animations, as poses of its skeleton: one set of poses drives all eight views.

Timed at 12 drawings a second: a build-up is drawn on twos, a strike on ones. It doesn't need smears: what it was a moment ago still stands behind it, flat and pale, and a moment
before that, too; so every blow of its leaves its own path behind. All that it does is what people do who shout across a table: it pounds on it, sweeps everything off it, throws up
its arms; and when somebody answers, it holds its ears shut.

Plan before drawing: `python3 -m handdrawn.echo --plan` draws every action as its shapes and the paths they travel.
"""
import math

from .skeleton import TOP, Pose, clamp, mix

FPS = 12


def wave(i, n, late=0.0):
    return math.sin(math.tau * (i - late) / n)


FLAT = TOP + 3.4                                    # a hand that lies on the table,
KNUCKLES = TOP + 5.0                                # and a fist


def idle(i):
    """It breathes, slowly; and the fingers of its left hand drum on the table, for it isn't listening."""
    s = wave(i, 8)
    return dict(at=(0, 0, (0, 0, 1, 1, 1, 0, 0, 0)[i]), swell=.5 + .5 * s, nod=10 + 2 * wave(i, 8, 1.4), flow=i / 8, lh=(14, -17, FLAT), lg=(('tap0', 'tap1', 'tap2', 'flat', 'flat', 'flat', 'flat', 'flat')[i], (6, -6, 0)), eye='lit')


# its fist on the table
SHOUT_UP = [
    dict(at=(2, 0, -2), lean=28, twist=4, nod=16, rh=(12, 20, TOP + 9), eye='lit', flow=.1),
    dict(at=(-1, 0, 1), lean=14, twist=16, nod=6, rh=(6, 32, 52), rg=('fist', (10, 40, 0)), elbows={1: (-.6, .8, 0)}, eye='mad', flow=.2),
    dict(at=(-4, 0, 3), lean=2, twist=24, tilt=4, nod=-4, rh=(-4, 27, 84), rg=('fist', (0, 60, 0)), elbows={1: (-.5, .9, 0)}, eye='mad', flow=.3, swell=1),
    dict(at=(-5, 0, 4), lean=-2, twist=26, tilt=5, nod=-6, rh=(-7, 26, 87), rg=('fist', (0, 66, 0)), elbows={1: (-.5, .9, 0)}, eye='mad', flow=.4, swell=1.4)]
SHOUT = [
    dict(at=(3, 0, 1), lean=22, twist=8, nod=4, rh=(24, 14, 62), rg=('fist', (-6, 20, 0)), elbows={1: (-.2, 1, .2)}, eye='mad', flow=.5),
    dict(at=(9, 0, -6), lean=44, twist=-8, nod=14, rh=(21, 7, KNUCKLES), rg=('fist', (-10, -14, 0)), eye='mad', flow=.55, jolt=2),
    dict(at=(10, 0, -8), lean=48, twist=-9, nod=18, rh=(21, 7, KNUCKLES - .6), rg=('fist', (-10, -14, 0)), eye='mad', flow=.6, jolt=-1),
    dict(at=(8, 0, -4), lean=38, twist=-7, nod=2, neck=(4, 0, 0), rh=(21, 8, KNUCKLES), rg=('fist', (-10, -14, 0)), eye='wide', flow=.7, swell=-1),
    dict(at=(4, 0, -2), lean=30, twist=-3, nod=6, neck=(2, 0, 0), rh=(17, 13, KNUCKLES), eye='mad', flow=.8),
    dict(at=(1, 0, 0), lean=24, twist=0, nod=9, rh=(14, 16, KNUCKLES), eye='lit', flow=.9)]

# and off it with everything that is on it
SWEEP_UP = [
    dict(at=(0, 2, 0), lean=22, twist=12, nod=10, rh=(4, 34, 24), rg=('flat', (30, 0, 90)), eye='mad', flow=.1),
    dict(at=(-2, 4, 1), lean=18, twist=34, tilt=6, nod=8, look=-20, rh=(-16, 38, 28), rg=('flat', (70, 0, 90)), eye='mad', flow=.2),
    dict(at=(-3, 5, 1), lean=17, twist=40, tilt=8, nod=8, look=-26, rh=(-22, 36, 30), rg=('flat', (80, 0, 90)), eye='mad', flow=.3)]
SWEEP = [
    dict(at=(3, 3, -2), lean=30, twist=18, tilt=3, nod=12, look=-8, rh=(18, 37, 20), rg=('flat', (36, 0, 90)), eye='mad', flow=.4),
    dict(at=(7, 0, -5), lean=40, twist=-10, nod=14, look=8, rh=(41, 10, 19), rg=('flat', (4, 0, 90)), eye='mad', flow=.45),
    dict(at=(4, -4, -4), lean=34, twist=-40, tilt=-5, nod=12, look=24, rh=(30, -26, 20), rg=('flat', (-50, 0, 90)), eye='mad', flow=.5),
    dict(at=(0, -5, -1), lean=24, twist=-52, tilt=-6, nod=10, look=30, rh=(12, -38, 25), rg=('flat', (-90, 0, 90)), eye='mad', flow=.6),
    dict(at=(0, -1, 0), lean=22, twist=-16, nod=10, look=8, rh=(17, -6, 22), rg=('flat', (-30, 0, 60)), eye='lit', flow=.8)]

# its fist, thrown at him
REACH_UP = [
    dict(at=(-1, 1, 1), lean=14, twist=18, nod=8, rh=(-2, 38, 40), rg=('fist', (30, 30, 0)), eye='mad', flow=.1),
    dict(at=(-4, 2, 2), lean=4, twist=34, tilt=4, nod=2, look=-18, rh=(-20, 32, 72), rg=('fist', (20, 50, 0)), elbows={1: (-.4, .9, 0)}, eye='mad', flow=.2, swell=1),
    dict(at=(-5, 2, 3), lean=1, twist=38, tilt=5, nod=0, look=-22, rh=(-24, 30, 75), rg=('fist', (20, 55, 0)), elbows={1: (-.4, .9, 0)}, eye='mad', flow=.3, swell=1.3)]
REACH = [
    dict(at=(4, 1, 0), lean=24, twist=6, nod=6, rh=(26, 22, 64), rg=('fist', (0, 10, 0)), eye='mad', flow=.4),
    dict(at=(9, 0, -4), lean=42, twist=-18, nod=10, look=8, rh=(46, 8, 40), rg=('gone', None), eye='mad', flow=.5),
    dict(at=(8, 0, -4), lean=40, twist=-16, nod=10, look=8, rh=(45, 9, 36), rg=('gone', None), eye='mad', flow=.6),
    dict(at=(5, 0, -2), lean=32, twist=-8, nod=10, look=4, rh=(36, 14, 30), rg=('gone', None), eye='lit', flow=.8)]

# it throws up its arms, and the hall remembers
CALL_UP = [
    dict(at=(1, 0, -2), lean=30, nod=18, rh=(16, 24, 26), lh=(16, -24, 26), rg=('flat', (0, 0, 0)), lg=('flat', (0, 0, 0)), eye='shut', flow=.1),
    dict(at=(-1, 0, 2), lean=12, nod=4, rh=(10, 40, 48), lh=(10, -40, 48), rg=('open', (50, 30, 180)), lg=('open', (50, 30, 180)), eye='lit', flow=.2),
    dict(at=(-3, 0, 4), lean=2, nod=-12, rh=(0, 38, 78), lh=(0, -38, 78), rg=('open', (40, 60, 180)), lg=('open', (40, 60, 180)), eye='mad', flow=.3, swell=1)]


def call(i):
    s, c = wave(i, 6), wave(i, 6, 1.5)
    return dict(at=(-3, 0, 4 + (i % 3 == 1)), lean=1 + 2 * s, nod=-13 + 2 * c, rh=(0 + 2 * c, 39, 79 + 2 * s), lh=(0 - 2 * c, -39, 79 - 2 * s), rg=('open', (40, 62, 180)), lg=('open', (40, 62, 180)), eye='mad', flow=i / 6, swell=1 + .3 * s)


# somebody has answered
EARS = {1: (.2, 1, -.1), -1: (.2, 1, -.1)}
HEARD = [
    dict(at=(-5, 0, 3), lean=-6, nod=-14, rh=(4, 36, 60), lh=(4, -36, 60), rg=('open', (40, 40, 0)), lg=('open', (40, 40, 0)), eye='wide', flow=.1),
    dict(at=(-6, 0, 3), lean=-8, nod=-10, rh=(8, 30, 74), lh=(8, -30, 74), rg=('open', (10, 70, 0)), lg=('open', (10, 70, 0)), eye='wide', flow=.2)]


def ears(at, lean, nod, look=0.0, tilt=0.0, **kw):
    """Both its hands over its ears."""
    p = Pose(at=at, lean=lean, nod=nod, look=look, tilt=tilt)
    h = p.head()
    def hands(f, r, roll):
        return dict(rh=h(f, r, -1), lh=h(f, -r, -1), rg=('flat', (-16, 66, roll)), lg=('flat', (-16, 66, roll)))
    seen = {'down': hands(6, 11.5, -34), 'up': hands(-4, 11.5, -146)}                          # (end-on they would be two posts beside its head)
    return dict(hands(1.5, 12.5, -90), at=at, lean=lean, nod=nod, look=look, tilt=tilt, elbows=EARS, seen=seen, **kw)


HEARD += [ears((0, 0, -1), 20, 14, eye='shut', flow=.35), ears((4, 0, -6), 38, 26, eye='shut', flow=.5)]


def deaf(i):
    """It doesn't want to hear it."""
    s = wave(i, 6)
    return ears((4, 1.5 * s, -6 + (i % 2)), 38 + 2 * wave(i, 3), 26, look=16 * s, tilt=5 * s, eye='shut', flow=i / 6)


RECOVER = [
    dict(ears((2, 0, -2), 28, 16, eye='wide', flow=.2)),
    dict(at=(-1, 0, 2), lean=10, nod=2, rh=(12, 30, 46), lh=(12, -30, 46), rg=('open', (30, 20, 0)), lg=('open', (30, 20, 0)), eye='mad', flow=.5, swell=1),
    dict(at=(1, 0, -1), lean=26, nod=10, rh=(14, 17, KNUCKLES), lh=(14, -17, KNUCKLES), eye='mad', flow=.8)]

# a column on its head
STRUCK = [
    dict(at=(4, 0, -12), lean=40, nod=36, neck=(-2, 0, -6), rh=(18, 34, 30), lh=(18, -34, 30), rg=('open', (40, 10, 0)), lg=('open', (40, 10, 0)), eye='shut', flow=.1, jolt=2),
    dict(at=(10, 0, -18), lean=62, nod=30, neck=(0, 0, -6), rh=(26, 32, TOP + 4), lh=(26, -32, TOP + 4), rg=('open', (20, -8, 0)), lg=('open', (20, -8, 0)), eye='shut', flow=.2, jolt=-1),
    dict(at=(9, 0, -16), lean=58, nod=24, neck=(0, 0, -5), rh=(25, 32, TOP + 6), lh=(25, -32, TOP + 6), rg=('open', (20, -4, 0)), lg=('open', (20, -4, 0)), eye='dizzy', flow=.3)]


def dizzy(i):
    s, c = wave(i, 6), wave(i, 6, 1.5)
    return dict(at=(9, 0, -17 + (i % 3 == 1)), lean=59, nod=24 + 3 * c, look=14 * s, cock=12 * c, neck=(0, 0, -5), rh=(24, 32, 11 + s), lh=(24, -32, 11 - s), rg=('open', (24, -40, 0)), lg=('open', (24, -40, 0)), eye='dizzy', flow=i / 6)


# the last night: both its fists, and every light goes out
BOTH_UP = [
    dict(at=(2, 0, -3), lean=32, nod=18, rh=(14, 14, TOP + 9), lh=(14, -14, TOP + 9), eye='mad', flow=.1),
    dict(at=(-1, 0, 2), lean=12, nod=0, rh=(8, 26, 60), lh=(8, -26, 60), rg=('fist', (-10, 40, 0)), lg=('fist', (-10, 40, 0)), eye='mad', flow=.2),
    dict(at=(-4, 0, 6), lean=-2, nod=-10, rh=(-3, 12, 92), lh=(-3, -12, 92), rg=('fist', (0, 66, 0)), lg=('fist', (0, 66, 0)), elbows={1: (-.2, 1, 0), -1: (-.2, 1, 0)}, eye='mad', flow=.3, swell=1.2),
    dict(at=(-5, 0, 7), lean=-5, nod=-14, rh=(-6, 11, 93), lh=(-6, -11, 93), rg=('fist', (0, 70, 0)), lg=('fist', (0, 70, 0)), elbows={1: (-.2, 1, 0), -1: (-.2, 1, 0)}, eye='mad', flow=.4, swell=1.6)]
BOTH = [
    dict(at=(4, 0, 2), lean=24, nod=2, rh=(28, 11, 66), lh=(28, -11, 66), rg=('fist', (0, 16, 0)), lg=('fist', (0, 16, 0)), eye='mad', flow=.5),
    dict(at=(11, 0, -8), lean=50, nod=18, rh=(23, 8, KNUCKLES), lh=(23, -8, KNUCKLES), rg=('fist', (0, -14, 0)), lg=('fist', (0, -14, 0)), eye='mad', flow=.55, jolt=3),
    dict(at=(12, 0, -10), lean=54, nod=22, rh=(23, 8, KNUCKLES - .6), lh=(23, -8, KNUCKLES - .6), rg=('fist', (0, -14, 0)), lg=('fist', (0, -14, 0)), eye='mad', flow=.6, jolt=-1),
    dict(at=(8, 0, -3), lean=34, nod=-6, neck=(4, 0, 1), rh=(22, 10, KNUCKLES), lh=(22, -10, KNUCKLES), eye='wide', flow=.7, swell=-1.4),
    dict(at=(5, 0, -2), lean=30, nod=2, neck=(2, 0, 0), rh=(18, 13, KNUCKLES), lh=(18, -13, KNUCKLES), eye='mad', flow=.8),
    dict(at=(1, 0, 0), lean=24, nod=9, rh=(14, 16, KNUCKLES), lh=(14, -16, KNUCKLES), eye='lit', flow=.9)]

# and it has to have the last word
VOLLEY = [
    dict(at=(-3, 0, 3), lean=2, twist=-24, nod=-4, look=10, lh=(-4, -27, 82), lg=('fist', (0, 60, 0)), elbows={-1: (-.5, .9, 0)}, rh=(12, 20, KNUCKLES), eye='mad', flow=.2, swell=1),
    dict(at=(3, 0, 1), lean=22, twist=-8, nod=4, lh=(24, -14, 62), lg=('fist', (-6, 20, 0)), elbows={-1: (-.2, 1, .2)}, eye='mad', flow=.4),
    dict(at=(9, 0, -6), lean=44, twist=8, nod=14, lh=(21, -7, KNUCKLES), lg=('fist', (-10, -14, 0)), eye='mad', flow=.5, jolt=2),
    dict(at=(7, 0, -4), lean=36, twist=6, nod=4, neck=(3, 0, 0), lh=(20, -9, KNUCKLES), lg=('fist', (-10, -14, 0)), eye='wide', flow=.7)]

# out of the table: first its hands
ON = dict(rh=(19, 18, KNUCKLES - 1), lh=(19, -18, KNUCKLES - 1), rg=('flat', (4, -10, 0)), lg=('flat', (4, -10, 0)), elbows={1: (-.6, .7, .9), -1: (-.6, .7, .9)})
RISE = [
    dict(gone=('it',), out=.2, flow=0.0), dict(gone=('it',), out=.6, flow=.1),
    dict(ON, gone=('1 arm',), sink=66, lh=(10, -14, 34), lg=('claw', (0, 60, 0)), eye='shut', flow=.2), dict(ON, gone=('1 arm',), sink=62, eye='shut', flow=.3),
    dict(ON, sink=60, rh=(12, 16, 32), rg=('claw', (0, 50, 0)), eye='shut', flow=.4), dict(ON, sink=54, eye='shut', flow=.5, nod=20),
    dict(ON, sink=36, lean=34, nod=24, eye='shut', flow=.6), dict(ON, sink=14, lean=30, nod=20, eye='lit', flow=.7),
    dict(at=(-2, 0, 6), lean=6, nod=-6, rh=(15, 20, KNUCKLES + 3), lh=(15, -20, KNUCKLES + 3), eye='mad', flow=.8, swell=1.4),
    dict(at=(1, 0, -1), lean=27, nod=12, rh=(14, 17, KNUCKLES), lh=(14, -17, KNUCKLES), eye='mad', flow=.9)]


# its end: it falls silent, and listens
def listens(fade=0, eye='sad', flow=0.0, **kw):
    p = Pose(at=(3, 2, -3), lean=26, tilt=8, nod=10, look=14, cock=10)
    h = p.head()
    return dict(dict(at=(3, 2, -3), lean=26, tilt=8, nod=10, look=14, cock=10, rh=h(1, 14.5, 0), rg=('cup', (-10, 74, -70)), elbows={1: (.3, 1, -.2)}, lh=(15, -16, FLAT), lg=('flat', (6, -6, 0)), eye=eye, fade=fade, flow=flow), **kw)


DEATH = [
    dict(HEARD[0], at=(-7, 0, 3), lean=-12, nod=-18), dict(HEARD[1], at=(-8, 0, 3), lean=-14, nod=-16),
    dict(at=(4, 0, -5), lean=36, nod=24, rh=(20, 20, FLAT), lh=(20, -20, FLAT), rg=('flat', (4, -8, 0)), lg=('flat', (4, -8, 0)), eye='shut', flow=.4), dict(at=(4, 0, -6), lean=38, nod=26, rh=(20, 20, FLAT), lh=(20, -20, FLAT), rg=('flat', (4, -8, 0)), lg=('flat', (4, -8, 0)), eye='shut', flow=.5),
    listens(flow=.6), listens(flow=.7), listens(flow=.8), listens(flow=.9), listens(flow=0.0), listens(1, flow=.1), listens(1, 'shut', .2), listens(2, 'shut', .3), listens(2, 'shut', .4), listens(3, 'out', .5),
    dict(gone=('it',), out=.8, flow=.6), dict(gone=('it',), out=.4, flow=.7)]


# the action: how it is made, its drawings, how long each is up (in twelfths of a second), whether it goes round, what it follows
ACTIONS = {'idle': (idle, 8, 2, True, None), 'shout_windup': (SHOUT_UP.__getitem__, 4, 2, False, 'idle'), 'shout': (SHOUT.__getitem__, 6, 1, False, 'shout_windup'), 'sweep_windup': (SWEEP_UP.__getitem__, 3, 2, False, 'idle'),
           'sweep': (SWEEP.__getitem__, 5, 1, False, 'sweep_windup'), 'reach_windup': (REACH_UP.__getitem__, 3, 2, False, 'idle'), 'reach': (REACH.__getitem__, 4, 1, False, 'reach_windup'), 'call_windup': (CALL_UP.__getitem__, 3, 1, False, 'idle'),
           'call': (call, 6, 2, True, None), 'heard': (HEARD.__getitem__, 4, 1, False, 'idle'), 'deaf': (deaf, 6, 1, True, None), 'recover': (RECOVER.__getitem__, 3, 1, False, 'deaf'), 'struck': (STRUCK.__getitem__, 3, 1, False, 'idle'),
           'dizzy': (dizzy, 6, 2, True, None), 'both_windup': (BOTH_UP.__getitem__, 4, 2, False, 'idle'), 'both': (BOTH.__getitem__, 6, 1, False, 'both_windup'), 'volley': (VOLLEY.__getitem__, 4, 1, False, 'idle'),
           'rise': (RISE.__getitem__, 10, 1, False, None), 'death': (DEATH.__getitem__, 16, 1, False, 'idle')}
_made = {}


def poses(action):
    """The action's poses, each knowing the ones before it."""
    if action not in _made:
        make, n, _, loop, after = ACTIONS[action]
        ps = [Pose(**make(i)) for i in range(n)]
        lead = [] if loop or not after else poses(after)
        for i, p in enumerate(ps):
            p.before = [ps[(i - k) % n] for k in range(1, 5)] if loop else ([ps[i - k] for k in range(1, i + 1)] + lead[::-1])[:4] or [p]
        _made[action] = ps
    return _made[action]
