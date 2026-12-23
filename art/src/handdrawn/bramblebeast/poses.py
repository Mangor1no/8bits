"""The Bramblebeast's animations, as poses of his skeleton: one set of poses drives all eight views.

Timed at 12 drawings a second: a build-up is drawn on twos, a strike on ones, with a crescent where his tusks go too fast to be seen.
He winds up the other way first, swings past where he is going, and settles; the brambles on his back, his ears and his tail follow
him late. Each strike lands on the drawing in its middle: the game hits there.

Plan before drawing: `python3 -m handdrawn.bramblebeast --plan` draws every action as its shapes and the paths they travel.
"""
import math

from .skeleton import Pose

TAU = 2 * math.pi
FPS = 12
WALK_SPEED, RUN_SPEED = 36.0, 150.0                 # px a second: how fast a planted foot goes back under him
LEVEL = {'down': dict(head=-8.0)}                   # from the front his snout looks at us, or nobody would know a pig


def idle(i):
    """A heavy breath, quick in, held, slow out: the chest lifts, the head follows it; an ear flicks, the curl springs."""
    b, h = (0, 1, 1, 1, 1, 0, 0, 0)[i], (0, 0, 1, 1, 1, 1, 0, 0)[i]
    return dict(chest=(0, b, 0), hips=(0, b, 0), neck=(0, h - 2 * b + (i == 6) * -1), ears=(0, 0, 0, 26, -8, 6, 0, 0)[i], flow=i / 8,
                tail=(0, 1.4, 2, 1, 0, -1, -1.4, -.6)[i], curl=(0, .2, .1, -.1, -.2, 0, .1, .1)[i], seen=LEVEL)


def _foot(u, middle, lift, heel, duty=.62):
    """A walking foot, u of the way round from where it lands: (forward, height, how far the heel is lifted)."""
    u %= 1.0
    run = WALK_SPEED * duty
    if u < duty:
        k = u / duty
        return middle + run / 2 - run * k, 0, heel * max(0, (k - .62) / .38) ** 1.3
    k = (u - duty) / (1 - duty)
    e = k * k * (3 - 2 * k) * 1.08 - .08 * k ** 6
    return middle - run / 2 + run * e, lift * math.sin(math.pi * min(1, k * 1.05)) ** .8 if k < .95 else 0, heel * (1 - k) * 1.3 - 10 * k * k


def walk(i):
    """He plods: his whole weight comes down with each foot, his head nods it on, his shoulders roll. It begins with his feet nearest
    to where they stand: the game goes into it from there."""
    p, t = (i + 1) % 12 / 12, TAU * (i + 1) / 12
    hind, fore = (-23.5, 4, 40), (9.5, 4.6, 46)
    down = (0, -1, -2, -1, 0, 1)
    z = down[i % 6]
    return dict(rh=_foot(p, *hind), rf=_foot(p - .25, *fore), lh=_foot(p - .5, *hind), lf=_foot(p - .75, *fore), chest=(0, z, 0), hips=(0, down[(i + 5) % 6], 0),
                neck=(0, down[(i + 4) % 6] - z), scap=(2.6 * math.cos(t - TAU * .25), 2.6 * math.cos(t - TAU * .75)), ears=8, flow=p,
                sway=(1.6 * math.sin(t + .5), 1.6 * math.sin(t + 1.9)), tail=1.6 * math.sin(2 * t), curl=.12 * math.sin(2 * t + 1), seen=LEVEL)


# a gallop, stiff and heavy: he gathers, his hind legs drive, he flies, comes down on his forelegs and rocks over them
RUN = [
    dict(hips=(6, 2, 11), chest=(-3, -0.5, -8), head=-20, neck=(1, -2), rf=(0, 4.3, 60), lf=(7, 5, 50), rh=(1, 3.6, -8), lh=(8, 5, -12), stretch=.95, tail=4),
    dict(hips=(5, -1.6, 8), chest=(-1, 2, 0), head=-24, neck=(1, -3), rf=(13, 7.9, 56), lf=(20, 8.6, 48), rh=(-8, 0, 0), lh=(0, .6, -4), stretch=.98, tail=0),
    dict(hips=(1, -0.5, -1), chest=(2, 5, 8), head=-26, neck=(2, -4), rf=(23, 7.9, 30), lf=(29, 7.2, 14), rh=(-18, 0, 14), lh=(-9, 0, 0), stretch=1.04, tail=-3),
    dict(hips=(-3, 4, -6), chest=(4, 5, 3), head=-26, neck=(3, -4), rf=(29, 5, 4), lf=(34, 4.3, -4), rh=(-41, 4.3, 70), lh=(-35, 3.6, 64), stretch=1.09, tail=2, curl=.8),
    dict(hips=(-1, 6, -6), chest=(3, -1.1, -7), head=-22, neck=(2, -3), rf=(16, 0, 0), lf=(25, .6, -6), rh=(-38, 7.9, 84), lh=(-31, 7.2, 80), tail=6, curl=.5),
    dict(hips=(4, 5, 5), chest=(1, -2.1, -10), head=-18, neck=(1, -2), rf=(6, 0, 14), lf=(15, 0, 0), rh=(-18, 7.2, 52), lh=(-10, 6.5, 34), stretch=.97, tail=6)]


def stampede(i):
    i = (i + 4) % 6                                 # (it begins with his forefeet on the ground, as he stands or walks)
    return dict(flow=i / 6, ears=44, eye='lit', bristle=.15, seen={'down': dict(head=RUN[i]['head'] + 13)}, **RUN[i])


# the gore: he hauls his head down and back till his tusks are under Lio, runs in low, and throws it up as hard as he can
LOW = [
    dict(hips=(-1, 0, -1), chest=(-2, -1.1, -3), head=-28, neck=(1, -2), ears=20),
    dict(hips=(-3, 0, -3), chest=(-5, -2.1, -7), head=-37, neck=(2, -3), ears=44, bristle=.2, look=-6),
    dict(hips=(-5, 1, -5), chest=(-8, -3.2, -10), head=-41, neck=(2, -3), ears=56, bristle=.45, look=-12, eye='lit'),
    dict(hips=(-7, 1, -6), chest=(-10, -3.7, -11), head=-43, neck=(1, -3), ears=62, bristle=.6, look=-14, eye='lit', stretch=.97)]


def gore_windup(i):
    return dict(dict(rf=(6, 0, 0), lf=(13, 0, 0), rh=(-28, 0, 10 * (i > 1)), lh=(-19, 0, 8 * (i > 1))), flow=i / 4, tail=(0, 2, 4, 5)[i], seen={'down': dict(head=(-20, -27, -30, -32)[i])}, **LOW[i])


TOSS = [
    dict(hips=(-1, -1.6, 1), chest=(1, -3.7, -8), head=-42, neck=(3, -3), look=-8, rf=(13, 3.6, 30), lf=(19, 2.2, 16), rh=(-29, 0, 22), lh=(-21, 0, 16), ears=66, stretch=1.03),
    dict(hips=(5, -1.1, 2), chest=(8, -3.7, -6), head=-34, neck=(5, -3), look=-3, rf=(24, 0, 0), lf=(30, 2, -8), rh=(-29, 0, 56), lh=(-20, 0, 44), ears=70, stretch=1.07, curl=.7),
    dict(hips=(5, -2.6, 9), chest=(5, 1, 9), head=8, neck=(2, 0), rf=(22, 0, 0), lf=(28, 0, 0), rh=(-18, 0, 14), lh=(-9, 0, 0), ears=30, stretch=1.02, sweep=True, bristle=.5),
    dict(hips=(5, -3.7, 17), chest=(4, 8, 22), head=54, neck=(-1, 4), look=6, rf=(17, 5.8, 44), lf=(24, 7.9, 30), rh=(-17, 0, 0), lh=(-8, 0, 0), ears=-16, sweep=True, bristle=1, tail=-3),
    dict(hips=(5, -3.2, 14), chest=(4, 6, 17), head=44, neck=(-1, 3), look=5, rf=(16, 3.6, 30), lf=(22, 5.8, 18), rh=(-18, 0, 0), lh=(-9, 0, 0), ears=-6, bristle=.7, tail=4),
    dict(hips=(2, -0.5, 3), chest=(2, -1.1, 0), head=2, neck=(1, 0), rf=(11, 0, 0), lf=(18, 0, 0), rh=(-25, 0, 0), lh=(-16, 0, 0), ears=20, bristle=.3, tail=3)]


def gore(i):
    return dict(flow=i / 6, eye='lit', **TOSS[i])


# the stampede: twice he tears at the ground with a forefoot, lower each time, then he is off
PAW = [
    dict(hips=(-1, 0, 0), chest=(-2, 0, 1), head=-22, neck=(1, -1), rf=(17, 6.5, 10), ears=16),
    dict(hips=(-2, 0, -2), chest=(-3, -1.6, -5), head=-30, neck=(2, -3), rf=(-4, .6, 40), ears=34, bristle=.2),
    dict(hips=(-3, 1, -2), chest=(-5, -0.5, -2), head=-27, neck=(2, -2), rf=(16, 7.2, 8), ears=40, bristle=.35, eye='lit'),
    dict(hips=(-6, 1, -5), chest=(-8, -2.6, -9), head=-36, neck=(2, -3), rf=(-6, .6, 46), ears=58, bristle=.6, eye='lit', stretch=.97)]


def stampede_windup(i):
    return dict(flow=i / 4, tail=(1, 3, 4, 6)[i], seen={'down': dict(head=(-14, -20, -19, -25)[i])}, **PAW[i])


# the quills: he draws himself in till every thorn lies flat, shivering, then all of him flies open with a squeal
DRAWN = [
    dict(hips=(1, -1.1, 1), chest=(-1, -1.1, -2), head=-27, bristle=-.3),
    dict(hips=(3, -2.6, 3), chest=(-3, -2.6, -4), head=-36, neck=(-2, -1), bristle=-.6, eye='shut', stretch=.97),
    dict(hips=(3, -3.2, 3), chest=(-4, -3.2, -5), head=-39, neck=(-3, -1), bristle=-.75, eye='shut', stretch=.95, sway=(1, 1)),
    dict(hips=(4, -3.7, 4), chest=(-5, -3.7, -5), head=-40, neck=(-3, -1), bristle=-.8, eye='shut', stretch=.94, sway=(-1, -1))]


def quills_windup(i):
    return dict(flow=i / 4, ears=(20, 50, 58, 62)[i], tail=(0, -1, -2, -2)[i], curl=(0, -.2, -.3, -.3)[i], seen={'down': dict(head=(-19, -26, -28, -29)[i])}, **DRAWN[i])


OPEN = [
    dict(hips=(4, -4.7, 4), chest=(-5, -4.7, -5), head=-34, neck=(-3, -1), bristle=-.7, eye='shut', stretch=.93),
    dict(hips=(0, 1, 2), chest=(0, 4, 6), head=4, neck=(0, 1), jaw=20, bristle=.4, eye='lit', stretch=1.04, rf=(7, 0, 20), lf=(14, 0, 16)),
    dict(hips=(-1, 4, 4), chest=(-1, 9, 14), head=30, neck=(0, 2), jaw=34, bristle=1.1, eye='lit', rf=(7, 3.6, 40), lf=(14, 2.9, 34), tail=-2, curl=.8),
    dict(hips=(-1, 2, 3), chest=(-2, 6, 11), head=26, neck=(0, 2), jaw=36, bristle=1.2, eye='lit', rf=(6, 0, 12), lf=(13, 0, 10), sway=(1.6, -1), tail=5),
    dict(hips=(0, 1, 2), chest=(-1, 4, 8), head=21, neck=(0, 1), jaw=32, bristle=1, eye='lit', sway=(-1.6, 1), tail=2),
    dict(hips=(0, 0, 0), chest=(0, 1, 2), head=-4, jaw=10, bristle=.4, sway=(.6, 0))]


def quills(i):
    return dict(flow=i / 6, ears=(60, 20, -10, 0, 6, 10)[i], **OPEN[i])


# the wallow: he goes down on his knees and his belly, throws himself over onto his back, thrashes there, and rolls up again
TUCK = dict(rf=(9, 3, 40), lf=(15, 6, 30), rh=(-24, 2, 20), lh=(-15, 5, 10))
SINK = [
    dict(hips=(0, -0.5, -2), chest=(1, -3.2, -7), head=-22, rf=(8, 0, 30), lf=(15, 0, 24)),
    dict(hips=(0, -1.6, -9), chest=(3, -6.8, -8), head=-12, rf=(3, 0, 70), lf=(9, 0, 66), ears=20),
    dict(hips=(1, -6.8, 1), chest=(2, -7.4, -1), head=-10, rf=(16, 0, 70), lf=(22, 0, 66), rh=(-20, 0, 0), lh=(-12, 0, 0), ears=24),
    dict(hips=(1, -7.4, 1), chest=(2, -7.4, -1), head=-6, rf=(16, 0, 70), lf=(22, 0, 66), rh=(-20, 0, 0), lh=(-12, 0, 0), roll=-13, ears=34, bristle=.3, eye='lit')]


def wallow_windup(i):
    return dict(flow=i / 4, tail=(0, 1, 2, 3)[i], **SINK[i])


OVER = [
    dict(roll=52, at=(0, 2, -9), head=-4),
    dict(roll=122, at=(0, 5, -9), head=2, bristle=-.4),
    dict(roll=196, at=(0, 6, -5), head=6, jaw=16, bristle=-1),
    dict(roll=168, at=(0, 4, -6), head=8, jaw=26, bristle=-1),
    dict(roll=196, at=(0, 5, -6), head=4, jaw=22, bristle=-1),
    dict(roll=104, at=(0, 3, -10), head=0, bristle=-.5),
    dict(roll=22, at=(0, 0, 0), hips=(0, -3.2, 0), chest=(0, -4.2, -4), head=-18, rf=(12, 0, 0), lf=(18, 0, 0), rh=(-26, 0, 0), lh=(-18, 0, 0), bristle=.6),
    dict(roll=0, hips=(0, -1.6, 0), chest=(0, -2.1, -2), head=-22, bristle=.9)]


def wallow(i):
    kick = dict(rf=(17, 7, 30), lf=(6, 1, 40), rh=(-28, 6, 20), lh=(-13, 1, 10)) if i == 4 else TUCK if i < 6 else {}
    return {**kick, 'flow': i / 8, 'eye': 'lit' if i in (0, 6, 7) else 'shut', 'ears': 30, **OVER[i]}


def daze(i):
    """He ran into stone: he sits down on his rump, and his head goes round and round."""
    return dict(hips=(3, -6.8, 22), chest=(-3, (0, 1, 0, -1)[i], 13), head=(-2, -8, -14, -8)[i], look=(-14, 0, 14, 0)[i], cock=(10, 16, -10, -16)[i], neck=(1, 0), ears=(50, 58, 50, 58)[i],
                rf=(9, 0, 0), lf=(15, 0, 0), rh=(-5, 0, -40), lh=(1, 0, -40), spread=(2, 4), bristle=-.5, flow=i / 4, eye='dazed', curl=.5, jaw=8)


# his fall: the blow throws his head up, he staggers, his forelegs give, he comes down on his chin with his rump still in the air,
# that falls after him, and the brambles go limp on his back
FLAT = dict(rf=(22, 0, -40), lf=(27, 0, -40), rh=(-12, 0, -40), lh=(-7, 0, -40), spread=(6, 7))
FALL = [
    dict(hips=(-3, -0.5, 4), chest=(-5, 4, 12), head=30, jaw=30, ears=-10, bristle=1, eye='shut', rf=(8, 2.9, 30), lf=(14, 4.3, 20), tail=-3),
    dict(hips=(-5, -2.1, 14), chest=(-8, 9, 24), head=50, neck=(0, 3), jaw=36, ears=0, bristle=.9, eye='shut', rf=(9, 10.1, 60), lf=(16, 12.2, 46), tail=-2, curl=.7),
    dict(hips=(-4, -1.6, 9), chest=(-6, 7, 17), head=34, neck=(0, 2), jaw=26, ears=16, bristle=.5, eye='shut', rf=(8, 6.5, 66), lf=(14, 7.9, 56), sway=(3, 0), cock=-10, tail=2),
    dict(hips=(1, 4, -12), chest=(3, -3.7, -19), head=-14, neck=(1, 0), jaw=16, ears=-14, bristle=.7, eye='shut', rf=(9, 0, 70), lf=(15, 0, 64), stretch=1.05, cock=6, tail=5),
    dict(FLAT, hips=(3, 2, -13), chest=(5, -8.2, -8), head=-2, neck=(2, -6), jaw=3, ears=-10, bristle=-.2, eye='shut', rh=(-24, 0, 22), lh=(-16, 0, 14), stretch=1.05, tail=8),
    dict(FLAT, hips=(2, -7.9, 1), chest=(3, -6.8, 3), head=-1, neck=(2, -7), ears=20, bristle=.5, eye='shut', tail=-4, curl=.8),
    dict(FLAT, hips=(2, -7.4, 1), chest=(3, -7.9, 0), head=-4, neck=(2, -5), ears=44, bristle=-.7, eye='shut', tail=5, curl=.3),
    dict(FLAT, hips=(2, -7.9, 1), chest=(3, -7.9, 0), head=-4, neck=(2, -5), ears=50, bristle=-.9, eye='shut', tail=0)]


def death(i):
    return dict(flow=i / 8, **FALL[i])


# action: (its poses, how many drawings, how many twelfths of a second each, whether it loops, what comes before it)
ACTIONS = {'idle': (idle, 8, 2, True, None), 'walk': (walk, 12, 1, True, None), 'stampede': (stampede, 6, 1, True, None),
           'gore_windup': (gore_windup, 4, 2, False, 'idle'), 'gore': (gore, 6, 1, False, 'gore_windup'),
           'stampede_windup': (stampede_windup, 4, 2, False, 'idle'),
           'quills_windup': (quills_windup, 4, 2, False, 'idle'), 'quills': (quills, 6, 1, False, 'quills_windup'),
           'wallow_windup': (wallow_windup, 4, 2, False, 'idle'), 'wallow': (wallow, 8, 1, False, 'wallow_windup'),
           'daze': (daze, 4, 2, True, None), 'death': (death, 8, 1, False, 'idle')}
_made = {}


def poses(action):
    """The action's poses, each knowing the ones before it."""
    if action not in _made:
        make, n, _, loop, after = ACTIONS[action]
        ps = [Pose(**make(i)) for i in range(n)]
        lead = [] if loop else poses(after)
        for i, p in enumerate(ps):
            p.before = [ps[(i - k) % n] for k in range(1, 5)] if loop else ([ps[i - k] for k in range(1, i + 1)] + lead[::-1])[:4]
        _made[action] = ps
    return _made[action]
