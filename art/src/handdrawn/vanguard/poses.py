"""The Vanguard's animations, as poses of its skeleton: one set of poses drives all eight views.

Timed at 12 drawings a second: a build-up is drawn on twos, a strike on ones. The four under the shield march in step, all of them at once, stiff as drill has made them; the one on top
does all the gestures, and each of them is a little too large for him. Whatever he does, the shield under him answers late, and his cloak and the cloth of the banner later still. And when the
four fall, he stands on nothing for one moment longer than one can.

Plan before drawing: `python3 -m handdrawn.vanguard --plan` draws every action as its shapes and the paths they travel.
"""
import math

from .skeleton import RIDE, Pose

FPS = 12
NOBODY = tuple(range(8))
CROWD = (4, 5, 6, 7)


def wave(i, n, late=0.0):
    return math.sin(math.tau * (i - late) / n)


def aside(yaw, up, views=('down-side',)):
    """The staff as these views show it: or there its cloth would hang before his face, or be nothing but an edge."""
    return {v: dict(pole=(yaw, up)) for v in views}


def idle(i):
    """He stands there and is looked at. Under him they shift from one foot to the other."""
    s = wave(i, 8)
    return dict(lift=.7 * wave(i, 8, 1), roll=1.6 * s, tip=.8 * wave(i, 8, 2), tilt=-1.2 * s, lean=-3 + 1.5 * wave(i, 8, 2), nod=-4 + 2 * wave(i, 8, 3), look=(0, 0, 0, 6, 10, 10, 6, 0)[i], flow=i / 8,
                at=(0, 0, (0, 0, .6, 1, 1, .6, 0, 0)[i]))


def march(i):
    """In step."""
    return dict(step=(i + .5) / 8, tip=1.5, lean=2, nod=-6, tilt=-3.4 * wave(i + .5, 8, 1), at=(0, 0, .6 * abs(wave(i + .5, 8))), pole=(2 * wave(i + .5, 8, 1.6), 84 + 3 * wave(i + .5, 4, 1)), flow=i / 8,
                lh=(3 + 2.4 * wave(i + .5, 8), -9.8, 5.5))


# the banner out, level: along here!
POINT_UP = [
    dict(lift=-1.5, lean=8, nod=4, at=(1, 0, -1.4), rh=(4, 10, 8), pole=(0, 80), grip=16, flow=.1),
    dict(lift=.6, tip=-3, lean=-10, twist=14, nod=-8, at=(-2, 0, .8), rh=(-5, 10, 17), pole=(6, 116), grip=14, eye='mad', flow=.2),
    dict(lift=1, tip=-4, lean=-14, twist=18, nod=-10, at=(-2.6, 0, 1.2), rh=(-7, 10, 18), pole=(8, 124), grip=14, eye='mad', flow=.3)]
POINT = [
    dict(lift=0, tip=3, lean=12, twist=-4, nod=-2, at=(1.4, 0, -.4), rh=(9, 8, 14), pole=(2, 46), grip=13, eye='mad', flow=.4, wind=(-.7, 0, .3)),
    dict(lift=-2, tip=8, lean=28, twist=-12, nod=2, at=(4, 0, -1.8), rh=(12, 6, 9), pole=(0, -6), grip=12, eye='mad', flow=.5, rf=(5, 4, 0), lf=(-4, -4, 0)),
    dict(lift=-1, tip=6, lean=23, twist=-10, nod=0, at=(3.4, 0, -1.2), rh=(12, 6, 11), pole=(0, 9), grip=12, eye='mad', flow=.6, rf=(5, 4, 0), lf=(-4, -4, 0), slack=.4, seen=aside(20, 9, ('down', 'up'))),
    dict(lift=0, tip=5, lean=20, twist=-8, nod=0, at=(3, 0, -1), rh=(12, 6, 11), pole=(0, 5), grip=12, eye='mad', flow=.7, rf=(5, 4, 0), lf=(-4, -4, 0), slack=.7, seen=aside(32, 5, ('down', 'up')))]


def points(i):
    """And he holds it there, while they wheel."""
    s = wave(i, 6)
    return dict(lift=.6 * wave(i, 6, 1), tip=5, roll=1.4 * s, lean=20, twist=-8, nod=0, at=(3, 0, -1), rh=(12, 6, 11 + .5 * s), pole=(0, 5 + 2 * wave(i, 6, 1)), grip=12, eye='mad', flow=i / 6, rf=(5, 4, 0), lf=(-4, -4, 0), slack=.75, seen=aside(34, 6, ('down', 'up')),
                step=(i + .5) / 6)


# follow me!
CHARGE_UP = [
    dict(lift=-3, tip=-3, lean=10, nod=6, at=(1, 0, -2), rh=(5, 10, 9), pole=(0, 78), flow=.1, eye='lit'),
    dict(lift=-5, tip=-8, lean=-12, nod=-8, at=(-3, 0, -.6), rh=(-3, 10, 20), pole=(0, 108), grip=10, flow=.2, eye='mad', rf=(4, 4, 0), lf=(-4, -4, 0)),
    dict(lift=-6, tip=-9, lean=-15, nod=-10, at=(-3.4, 0, -.4), rh=(-4, 10, 21), pole=(0, 112), grip=10, flow=.3, eye='mad', rf=(4, 4, 0), lf=(-4, -4, 0))]


def charge(i):
    s, two = wave(i + .5, 6), abs(wave(i + .5, 6))
    return dict(step=(i + .5) / 6, lift=-2 + 1.6 * two, tip=9 + 2 * wave(i + .5, 3), roll=2 * s, lean=26 + 3 * wave(i + .5, 3, .5), nod=-4, at=(2.4, 0, -1 + 1.4 * two), rh=(9, 9, 14 + two), pole=(18 + 3 * s, 74 + 3 * wave(i + .5, 3, .7)),
                grip=7, rf=(5.4, 4, 0), lf=(-5, -4, 0), lh=(-5, -10, 6), eye='mad', flow=i / 3, wind=(-1, .75, .16), out=1.0, men={k: dict(pitch=16 + 3 * s, arm='up') for k in range(4)}, duck=1.0, gone=CROWD)


# give me room!
SWEEP_UP = [
    dict(lift=-1, lean=8, nod=4, at=(0, 0, -1), spin=-14, rh=(6, 9, 8), pole=(10, 60), grip=14, flow=.1, eye='lit'),
    dict(lift=.6, tip=-2, roll=3, lean=4, tilt=4, nod=0, look=16, at=(-1, 1, 0), spin=-52, rh=(8, 9, 8), pole=(-24, 14), grip=10, flow=.2, eye='mad', slack=.5),
    dict(lift=.8, tip=-2, roll=4, lean=4, tilt=5, nod=0, look=22, at=(-1.2, 1.2, 0), spin=-64, rh=(8, 9, 8), pole=(-32, 8), grip=9, flow=.3, eye='mad', slack=.6)]


def sweep(i):
    turn = (0, 92, 188, 270, 322)[i]
    fast = i < 4
    return dict(lift=(-.6, -1.4, -1.6, -.8, 0)[i], tip=(3, 1, -3, -1, 0)[i], roll=(-2, 3, 1, -3, 1)[i], lean=(10, 12, 12, 9, 3)[i], tilt=(-6, -8, -8, -4, 0)[i], nod=0, look=(20, 18, 16, 6, 0)[i], at=(0, 0, -1), spin=turn, rh=(9, 9, 8),
                pole=(20, 1) if fast else (8, 34), grip=8 if fast else 12, flow=.4 + .1 * i, eye='mad', slack=(.62, .56, .56, .6, .5)[i], wind=(-.3, -1, .05) if fast else 1.0, lh=(2, -12, 9), rf=(3.4, 4.6, 0), lf=(-3, -4.6, 0))


# up with it: more of us!
RAISE_UP = [
    dict(lift=-1, lean=8, nod=6, at=(0, 0, -1.6), rh=(5, 10, 6), pole=(0, 86), grip=17, flow=.1, eye='lit'),
    dict(lift=-2.6, lean=14, nod=10, at=(0, 0, -2.8), rh=(6, 9, 3), pole=(0, 88), grip=17, flow=.2, eye='shut'),
    dict(lift=2, lean=-6, nod=-10, at=(0, 0, 1.6), rh=(2, 9, 19), pole=(0, 88), grip=13, flow=.3, eye='mad', lh=(4, -10, 16))]


def raises(i):
    """The beat: one, two, three."""
    s = wave(i, 6)
    return dict(lift=1.2 + 1.2 * s, roll=2 * wave(i, 6, 1), lean=-7 + 2 * s, nod=-12 + 3 * wave(i, 6, 1), at=(0, 0, 1 + 1.2 * s), rh=(2, 9, 19.4 + 2 * s), pole=(4 * wave(i, 6, 1), 88), grip=13 + 3 * wave(i, 6, .6), flow=i / 6, eye='mad',
                lh=(4, -10.6, 15 - 2.4 * s), step=(i + .5) / 6)


# nobody under him
def men(*ps, **kw):
    return {i: dict(pitch=p, arm='flail', eye='wide', **kw) for i, p in enumerate(ps)}


ROW = [dict(rh=(-2, 14, 14), lh=(6, -14, 16)), dict(rh=(5, 14, 17), lh=(-4, -14, 13))]
TOPPLE = [
    dict(ROW[0], men=men(-12, -10, -18, -16), lift=1.5, tip=-9, lean=16, nod=-6, at=(1, 0, 1), pole=(14, 74), eye='wide', flow=.1, duck=.5),
    dict(ROW[1], men=men(-34, -28, -48, -44, sunk=1), shield=((-3, 0, 36), 0, -19, -4), lean=26, tilt=8, nod=-10, at=(2, 1, 3), rf=(6, 4, 4), pole=(30, 60), eye='wide', flow=.2, duck=1),
    dict(ROW[0], men=men(-64, -58, -78, -74, sunk=5), shield=((-4, 0, 27), 0, -14, -6), lean=8, tilt=-8, nod=-6, at=(1, 0, 11), rf=(6, 5, 7), lf=(5, -5, 11), pole=(40, 44), eye='wide', flow=.3, gone=CROWD, seen=aside(84, 50)),
    dict(ROW[1], men=men(-84, -84, -88, -88, sunk=12), shield=((-3, 0, 13), 0, -7, 3), lean=-14, nod=6, at=(-1, 0, 16), rf=(8, 5, 15), lf=(8, -5, 17), pole=(36, 40), eye='wide', flow=.4, gone=CROWD, seen=aside(100, 48)),
    dict(shield=((0, 0, 1.6), 0, 0, 0), lean=22, nod=26, at=(-2, 0, -5.4), rf=(8, 5, 0), lf=(8, -5, 0), rh=(5, 12, 2), lh=(4, -12, 1), pole=(34, 54), grip=16, eye='shut', flow=.5, out=1.2, gone=NOBODY, long=26, seen=aside(104, 58)),
    dict(shield=((0, 0, 3), 0, 8, -8), lean=2, nod=-8, tilt=-6, at=(-2, 0, -2.4), rf=(9, 5, 3), lf=(9, -5, 4), rh=(4, 14, 9), lh=(3, -14, 8), pole=(28, 62), grip=16, eye='wide', flow=.6, out=1.1, gone=NOBODY, askew=20, long=26, seen=aside(104, 64)),
    dict(shield=((0, 0, 2.2), 0, -5, 6), lean=16, nod=14, tilt=5, at=(-2, 0, -5), rf=(9, 5, 0), lf=(8, -5, 0), rh=(5, 12, 4), lh=(5, -11, 1), pole=(24, 66), grip=17, eye='dizzy', flow=.7, out=.95, gone=NOBODY, askew=28, long=26, seen=aside(104, 68)),
    dict(shield=((0, 0, 1.8), 0, 3, -2), lean=14, nod=10, tilt=-3, at=(-2, 0, -4.8), rf=(9, 5, 0), lf=(8, -5, 0), rh=(5, 12, 4), lh=(5, -11, 1), pole=(26, 65), grip=17, eye='dizzy', flow=.8, out=.86, gone=NOBODY, askew=26, long=26, seen=aside(104, 67))]
SITS = dict(shield=((0, 0, 1.6), 0, 0, 0), at=(-2, 0, -4.8), rf=(9, 5, 0), lf=(8, -5, 0), rh=(5, 12, 4), lh=(5, -11, 1), grip=17, gone=NOBODY, long=26, out=.8)


def down(i):
    """He sits in his dish, and everything goes round."""
    s, c = wave(i, 6), wave(i, 6, 1.5)
    return dict(SITS, lean=14 + 2 * c, tilt=5 * s, nod=9 + 4 * c, look=16 * s, cock=9 * c, askew=26, pole=(26 + 3 * s, 64 + 2 * c), eye='dizzy', flow=i / 6, slack=.35, seen=aside(104 + 3 * s, 66 + 2 * c))


UP = [
    dict(lift=10 - RIDE, lean=20, nod=-4, at=(0, 0, -4.4), rf=(6, 5, 0), lf=(6, -5, 0), rh=(5, 13, 9), lh=(6, -13, 3), pole=(20, 70), grip=17, eye='wide', flow=.1, out=1.1, gone=CROWD, askew=18, roll=6),
    dict(lift=24 - RIDE, lean=24, nod=2, at=(0, 0, -4), rf=(4, 5, 0), lf=(3, -5, 0), rh=(6, 12, 8), lh=(8, -12, 3), pole=(12, 78), grip=16, eye='wide', flow=.2, gone=CROWD, roll=-6, tip=3),
    dict(lift=3, lean=16, nod=4, at=(0, 0, -2.6), rh=(5, 12, 8), lh=(6, -13, 7), pole=(4, 82), eye='lit', flow=.4, duck=.5, roll=4),
    dict(lift=4.4, lean=-6, nod=-12, at=(0, 0, 2), rh=(2, 10, 17), lh=(4, -11, 15), pole=(0, 88), grip=14, eye='mad', flow=.6, tip=-2),
    dict(lift=-1, lean=2, nod=-2, at=(0, 0, -.6), rh=(3, 12, 10), pole=(0, 86), eye='mad', flow=.8)]

# out of the flood: first the point of his banner
RISE = [
    dict(gone=('shield', 'captain', 'banner', *NOBODY), out=.35, flow=0.0),
    dict(lift=-104, gone=('shield', 'captain', *NOBODY), out=.75, flow=.1, wind=(-.2, -1, 0), slack=.9),
    dict(lift=-90, gone=('shield', 'captain', *NOBODY[:4]), out=.95, flow=.2, duck=.8, slack=.6),
    dict(lift=-72, gone=NOBODY[:4], out=1.05, flow=.3, duck=.4, eye='shut'),
    dict(lift=-50, gone=(), out=1.1, flow=.4, eye='shut', lean=6, nod=8),
    dict(lift=-25, out=1.1, flow=.5, eye='shut', lean=8, nod=12, at=(0, 0, -1.6)),
    dict(lift=-5, out=1.05, flow=.6, eye='lit', lean=10, nod=10, at=(0, 0, -2.4)),
    dict(lift=5, flow=.7, eye='mad', lean=-6, nod=-12, at=(0, 0, 2), rh=(2, 10, 18), lh=(4, -11, 15), pole=(0, 88), grip=14),
    dict(lift=-1.5, flow=.8, eye='mad', lean=4, nod=-2, at=(0, 0, -.8), rh=(4, 11, 8), pole=(0, 84)),
    dict(lift=.4, flow=.9, eye='lit', lean=-2, nod=-4)]

# its end: he is by himself
def alone(out, flow, eye='sad', back=24.0, **kw):
    """On his own feet, with nothing but the banner to hold on to. His dish has slid away behind him."""
    return dict(dict(gone=NOBODY, shield=((-back, 0, 1.6), 0, 0, 0), root=(-9.5, 0, 0), at=(0, 0, 0), lean=10, nod=6, rh=(9, 1.4, 19), lh=(9, -1, 13.6), free=True, staff=((0, 0, 0), (0, 90)), long=21, slack=.8, eye=eye, out=out, flow=flow), **kw)


DEATH = [
    TOPPLE[0], TOPPLE[1], TOPPLE[2], TOPPLE[3], TOPPLE[4], TOPPLE[5],
    dict(SITS, lean=8, nod=4, look=0, askew=12, pole=(22, 68), eye='wide', flow=.6, out=.8, slack=.4),
    dict(SITS, lean=6, nod=2, twist=20, look=44, askew=4, pole=(22, 70), eye='wide', flow=.7, out=.7, slack=.5),                                      # where are they?
    dict(SITS, lean=6, nod=2, twist=-20, look=-44, pole=(18, 72), eye='wide', flow=.8, out=.6, slack=.6),
    alone(.46, .9, 'wide', 13, at=(-3, 0, -3.4), lean=30, nod=2, rh=(9, 1.4, 16), lh=(9, -1, 9), slack=.6),
    alone(.34, 0.0, 'lit'), alone(.2, .1), alone(0, .2, lean=13, nod=14), alone(0, .3, 'shut', lean=16, nod=22, at=(-1, 0, -1.4)),
    alone(0, .4, 'out', heap=.5), alone(0, .5, 'out', heap=1.0)]


# the action: how it is made, its drawings, how long each is up (in twelfths of a second), whether it goes round, what it follows
ACTIONS = {'idle': (idle, 8, 2, True, None), 'walk': (march, 8, 1, True, None), 'point_windup': (POINT_UP.__getitem__, 3, 2, False, 'idle'), 'point': (POINT.__getitem__, 4, 1, False, 'point_windup'),
           'points': (points, 6, 1, True, None), 'charge_windup': (CHARGE_UP.__getitem__, 3, 2, False, 'idle'), 'charge': (charge, 6, 1, True, None), 'sweep_windup': (SWEEP_UP.__getitem__, 3, 2, False, 'idle'),
           'sweep': (sweep, 5, 1, False, 'sweep_windup'), 'raise_windup': (RAISE_UP.__getitem__, 3, 1, False, 'idle'), 'raise': (raises, 6, 1, True, None), 'topple': (TOPPLE.__getitem__, 8, 1, False, 'idle'),
           'dazed': (down, 6, 2, True, None), 'again': (UP.__getitem__, 5, 1, False, 'dazed'), 'rise': (RISE.__getitem__, 10, 1, False, None), 'death': (DEATH.__getitem__, 16, 1, False, 'idle')}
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
