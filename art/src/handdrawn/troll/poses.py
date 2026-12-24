"""The Avalanche Troll's animations, as poses of his skeleton. 12 drawings a second: what waits or gathers is on twos, what strikes on ones.

He is a mountain: slow to start, not to be stopped. Every blow gathers the other way first, goes past where it was going and comes back; his nightcap comes after all
of it by itself (Pose.past).
"""
import math

from .skeleton import Pose, clamp, mix, smooth

FPS = 12
TAU = math.tau
KNUCKLES = 9.6                                      # how high his wrists are when his fists stand on the ground
STRIDE = 30.0                                       # px he comes forward in one round of his walk


def lerp(a, b, k):
    return tuple(p + (q - p) * k for p, q in zip(a, b))


# ---- he waits. The breath is quick in, held, slow out
BREATH = 0, .55, 1, 1, .75, .45, .2, .05


def idle(i):
    b, s = BREATH[i], math.sin(TAU * i / 8)
    return dict(breath=b, at=(0, .9 * s, 1.5 * b), lean=35 - 2.4 * b, tilt=1.2 * s, nod=7 - 3 * b, cock=-1.8 * math.sin(TAU * (i - 1) / 8), flow=i / 8, flop=1.6 * s)


# ---- on his knuckles: right foot, right fist, left foot, left fist. What stands on the ground goes back just as fast as he comes forward
def tread(k, far, lift):
    k %= 1
    if k < 2 / 3:
        return far * (.5 - k * 1.5), 0
    u = (k - 2 / 3) * 3
    return far * (smooth(u) - .5), lift * math.sin(math.pi * u) ** .8


def walk(i):
    t, far = i / 12, STRIDE * 2 / 3
    rf, rz = tread(t, far, 5)
    lf, lz = tread(t + .5, far, 5)
    rh, ra = tread(t + .75, far, 8)
    lh, la = tread(t + .25, far, 8)
    s, c = math.sin(TAU * (t + .06)), math.cos(TAU * 2 * (t + .02))
    return dict(rf=(-7 + rf, 13, rz, -14 * (rz > 1), 16), lf=(-7 + lf, -13, lz, -14 * (lz > 1), -16), rh=(14 + rh, 27.5, KNUCKLES + ra), lh=(14 + lh, -27.5, KNUCKLES + la),
                at=(0, 1.8 * s, 1.2 * c), tilt=4 * s, twist=5 * math.sin(TAU * (t - .1)), lean=37 - 1.5 * c, nod=8 + 2 * c, cock=-3 * s, look=-2.5 * math.sin(TAU * (t - .1)), flow=t, flop=3 * s)


# ---- the shovel: his right arm goes back, and round before him, along the ground, and takes along what lies there
BACK = dict(at=(-5, 2, 0), lean=26, twist=42, tilt=9, nod=1, look=-20, rh=(-20, 41, 27), lh=(21, -25, KNUCKLES), rp='scoop', rf=(-12, 15, 0, 0, 24))
REST = dict(at=(0, 0, 0), lean=35, twist=0, tilt=0, nod=7, look=0, rh=(15, 27.5, KNUCKLES), lh=(15, -27.5, KNUCKLES), rf=(-7, 13, 0, 0, 18), lf=(-7, -13, 0, 0, -18))
OVER = dict(at=(5, -4, -2), lean=46, twist=-40, tilt=-7, nod=12, look=18, rh=(17, -21, 19), lh=(2, -36, KNUCKLES + 1), rp='scoop', rf=(-10, 14, 0, 0, 10), lf=(-3, -15, 0, 0, -22))


def between(a, b, k, **more):
    """A pose on the way from a to b."""
    out = {}
    for n in {*a, *b}:
        p, q = a.get(n, REST.get(n)), b.get(n, REST.get(n))
        if isinstance(p, (tuple, list)) and isinstance(q, (tuple, list)):
            out[n] = lerp(p, q, k)
        elif isinstance(p, (int, float)) and isinstance(q, (int, float)):
            out[n] = p + (q - p) * k
        else:
            out[n] = (q if k > .5 else p) or p or q
    out.update(more)
    return {n: v for n, v in out.items() if v is not None}


def arc(a0, a1, reach, z0, z1, n=6, mid=(6, 0)):
    """A path round before him, from a0 degrees to his right to a1, so far out."""
    return [(mid[0] + reach * math.cos(math.radians(mix(a0, a1, i / n))), mid[1] + reach * math.sin(math.radians(mix(a0, a1, i / n))), mix(z0, z1, i / n)) for i in range(n + 1)]


def shovel_windup(i):
    k = (.5, .9, 1.08, 1.0)[i]
    return between(REST, BACK, k, eye='glare' if i < 2 else 'lit', jaw=(0, 6, 14, 14)[i], flow=.08 * i, rp='scoop' if i else 'fist')


def shovel(i):
    return [between(BACK, OVER, .34, rh=(20, 44, 9), lean=40, eye='lit', jaw=16, flow=.4, smears=[(arc(108, 62, 44, 14, 5), 15)]),
            between(BACK, OVER, .66, rh=(38, 16, 8), lean=49, at=(7, 0, -3), eye='lit', jaw=20, flow=.5, smears=[(arc(86, 14, 46, 7, 5), 19)], bits=((52, 4, 12, 2), (47, -12, 20, 1), (57, 14, 18, 1), (44, 24, 9, 1))),
            between(BACK, OVER, 1.0, rh=(29, -19, 11), eye='lit', jaw=16, flow=.6, smears=[(arc(44, -32, 45, 5, 9), 15)], bits=((60, -14, 16, 2), (55, -30, 24, 1), (64, 2, 9, 1), (42, -36, 14, 1), (54, 12, 26, 0))),
            between(BACK, OVER, 1.1, eye='glare', jaw=8, flow=.7, bits=((66, -30, 9, 1), (58, -44, 17, 1), (70, -8, 5, 1), (50, -50, 7, 0))),
            between(BACK, OVER, 1.0, eye='glare', jaw=3, flow=.8),
            between(OVER, REST, .3, eye='glare', flow=.9)][i]


def backhand(i):
    """And back again, with the same arm."""
    wide = dict(at=(1, 3, 0), lean=36, twist=30, tilt=6, nod=5, look=-12, rh=(6, 50, 22), lh=(18, -26, KNUCKLES), rp='scoop')
    return [between(REST, OVER, 1.14, eye='lit', jaw=12, flow=.0),
            between(OVER, wide, .28, rh=(30, -10, 9), lean=48, eye='lit', jaw=18, flow=.15, smears=[(arc(-52, -8, 44, 14, 6), 14)]),
            between(OVER, wide, .58, rh=(35, 26, 8), lean=46, eye='lit', jaw=20, flow=.3, smears=[(arc(-30, 42, 46, 7, 5), 19)], bits=((55, 10, 12, 2), (50, 28, 20, 1), (44, 40, 10, 1), (58, -6, 16, 1))),
            between(OVER, wide, 1.0, eye='lit', jaw=12, flow=.45, smears=[(arc(22, 88, 46, 6, 20), 15)], bits=((58, 30, 14, 2), (46, 50, 20, 1), (64, 14, 8, 1), (34, 58, 12, 1))),
            between(OVER, wide, 1.1, eye='glare', jaw=4, flow=.6, bits=((62, 44, 7, 1), (44, 62, 10, 0))),
            between(wide, REST, .5, eye='glare', flow=.75)][i]


# ---- both fists, from as high as he can reach
HIGH = dict(at=(-3, 0, 3.4), lean=2, twist=0, nod=-16, rh=(6, 21, 85), lh=(6, -21, 85), rf=(-9, 15, 0, 0, 22), lf=(-9, -15, 0, 0, -22), elbow=(-.3, 1, 0))
DOWN = dict(at=(7, 0, -3), lean=49, nod=18, rh=(37, 17, KNUCKLES), lh=(37, -17, KNUCKLES), squat=.7)


def pound_windup(i):
    k = (.4, .85, 1.06, 1.0)[i]
    return between(REST, HIGH, k, jaw=(4, 18, 32, 30)[i], eye='glare' if i < 2 else 'lit', crown=(0, -.2, .1, .2)[i], flow=.08 * i)


def pound(i):
    ring = tuple((37 + 24 * math.cos(a), 24 * math.sin(a), 9 + 7 * (k % 3), 1 + (k % 3 == 0)) for k, a in enumerate(math.radians(18 + 36 * j) for j in range(10)))
    ring2 = tuple((37 + 36 * math.cos(a), 34 * math.sin(a), 3 + 11 * (k % 2), k % 2) for k, a in enumerate(math.radians(36 * j) for j in range(10)))
    return [between(HIGH, DOWN, .45, rh=(33, 19, 66), lh=(33, -19, 66), lean=24, eye='lit', jaw=34, nod=0, flow=.3),
            between(HIGH, DOWN, 1.04, eye='shut', jaw=20, flow=.4, crown=.3, bits=ring),
            between(HIGH, DOWN, 1.0, eye='shut', jaw=12, flow=.5, crown=1, squat=1, bits=ring2),
            between(HIGH, DOWN, .95, eye='glare', jaw=6, flow=.6, crown=.6, squat=.6),
            between(DOWN, REST, .22, eye='glare', jaw=3, flow=.7, crown=.1),
            between(DOWN, REST, .55, eye='glare', flow=.8)][i]


# ---- he rolls himself up
def curl(i):
    """The rest of it is no longer him, but a ball (things.py)."""
    tuck = dict(at=(-3, 0, -2), lean=68, nod=44, reach=-5, rh=(22, 13, 13), lh=(22, -13, 13), rf=(1, 11, 0, 0, 6), lf=(1, -11, 0, 0, -6), squat=.9, elbow=(-.5, .9, .1))
    return [between(REST, dict(at=(-4, 0, 3), lean=16, nod=-10, rh=(10, 38, 30), lh=(10, -38, 30), late=.8), 1.0, eye='lit', jaw=16, flow=.1, crown=.2),
            between(REST, dict(at=(-2, 0, 0), lean=46, nod=22, rh=(22, 24, 20), lh=(22, -24, 20), squat=.4), 1.0, eye='shut', flow=.2, crown=.4),
            between(REST, tuck, 1.0, eye='shut', flow=.3, crown=.2)][i]


# ---- he tells the whole mountain
def roar(i):
    wide = dict(at=(-2, 0, 3), lean=14, nod=-15, late=.5, rh=(9, 58, 50), lh=(9, -58, 50), rp='open', lp='open', rf=(-9, 15, 0, 0, 24), lf=(-9, -15, 0, 0, -24), elbow=(-.5, .4, -1))
    low = dict(at=(1, 0, -4), lean=50, nod=28, rh=(17, 24, KNUCKLES), lh=(17, -24, KNUCKLES), squat=.6)
    s = (0, 0, 1, -1, 1, 0)[i]
    return [between(REST, low, .7, eye='shut', flow=0),
            between(REST, low, 1.05, eye='shut', flow=.1, breath=1),
            between(REST, wide, 1.08, eye='lit', jaw=48, breath=1.2, flow=.2, crown=.35, cock=3),
            between(REST, wide, 1.0, eye='lit', jaw=44, breath=.8, flow=.35, crown=.55, cock=-3, tilt=2 * s),
            between(REST, wide, 1.03, eye='lit', jaw=48, breath=.5, flow=.5, crown=.45, cock=3, tilt=2 * s),
            between(REST, wide, .45, eye='glare', jaw=14, flow=.65, crown=.2)][i]


# ---- up he goes
def leap(i):
    low = dict(at=(0, 0, -6), lean=52, nod=2, rh=(-4, 34, 13), lh=(-4, -34, 13), squat=1)
    up = dict(at=(3, 0, 9), lean=16, nod=-18, rh=(16, 24, 79), lh=(16, -24, 79), rf=(-13, 11, 8, -52, 8), lf=(-15, -11, 5, -60, -8), rp='open', lp='open', elbow=(-.3, 1, 0))
    return [between(REST, low, .75, eye='glare', flow=.0), between(REST, low, 1.05, eye='lit', flow=.1, crown=-.2),
            between(low, up, .62, eye='lit', jaw=20, flow=.2, crown=-.3, squat=0), between(low, up, 1.0, eye='lit', jaw=36, flow=.3, crown=-.3, squat=0)][i]


# ---- forty winks: he sits there, his head sinks, he starts, and it sinks again
SITS = dict(at=(-3, 0, -8.4), lean=27, nod=26, rh=(13, 27, KNUCKLES), lh=(13, -27, KNUCKLES), rf=(9, 15, 1, 58, 20), lf=(9, -15, 1, 58, -20), squat=.7)


def nap(i):
    nod, b = (17, 21, 26, 30, 33, 35, 14, 15)[i], (0, .5, 1, 1, .7, .3, .1, 0)[i]
    return dict(SITS, nod=nod, lean=26 + .28 * (nod - 20), breath=1.3 * b, eye='shut' if i < 6 else 'sleepy', jaw=(3, 5, 8, 9, 7, 5, 2, 2)[i], cock=(0, 1, 2, 4, 5, 6, -2, 0)[i], flow=i / 8, flop=(0, 1, 2, 3, 4, 4, -5, -2)[i], crown=.45 if i == 6 else 0)


def daze(i):
    """It all goes round."""
    c, s = math.cos(TAU * i / 8), math.sin(TAU * i / 8)
    return dict(SITS, nod=13 + 9 * c, cock=11 * s, look=9 * s, lean=24 + 2.5 * c, tilt=4 * s, eye='dizzy', jaw=9 + 3 * c, flow=i / 8, flop=10 * math.sin(TAU * (i - 1.5) / 8), crown=.25, snow=.86)


def wake(i):
    return [dict(SITS, nod=-14, lean=16, eye='wide', jaw=12, crown=1.0, rh=(17, 32, 24), lh=(17, -32, 24), rp='open', lp='open', flow=.1),
            dict(SITS, nod=-8, lean=20, eye='wide', jaw=6, crown=.7, rh=(14, 32, 16), lh=(14, -32, 16), flow=.2),
            between(SITS, REST, .5, eye='glare', nod=16, lean=48, crown=.2, flow=.3),
            between(SITS, REST, 1.06, eye='glare', flow=.4)][i]


# ---- the end: he reels, sits down, the mountain shakes, and the snow comes off him
def death(i):
    reel = dict(at=(-6, 0, 3), lean=-4, nod=-26, late=.6, rh=(2, 54, 62), lh=(4, -57, 50), rp='open', lp='open', rf=(-6, 16, 0, 0, 24), lf=(-14, -14, 0, 0, -18), elbow=(-.6, .5, -.6))
    fall = ((24, 26, 20, 2), (-20, 30, 26, 2), (30, -22, 28, 1), (-24, -26, 18, 2), (10, 38, 10, 2), (6, -40, 12, 1), (-34, 4, 14, 1))
    lies = ((30, 32, 3, 2), (-24, 34, 3, 2), (34, -26, 4, 1), (-28, -30, 3, 2), (14, 44, 3, 1), (10, -45, 3, 1))
    return [between(REST, reel, .6, eye='shut', jaw=26, flow=.1, crown=.4, cock=-8),
            between(REST, reel, 1.05, eye='wide', jaw=40, flow=.2, crown=.8, cock=-12),
            between(REST, reel, .95, eye='wide', jaw=30, flow=.35, crown=.5, cock=-8, tilt=5),
            between(reel, SITS, .6, eye='shut', jaw=18, flow=.5, crown=1, snow=.85),
            dict(SITS, lean=38, nod=34, squat=1, eye='shut', jaw=10, crown=1, flow=.6, snow=.6, bits=fall),
            dict(SITS, lean=22, nod=16, squat=.5, eye='shut', jaw=6, crown=.5, flow=.7, snow=.45, bits=lies),
            dict(SITS, lean=28, nod=27, eye='shut', jaw=3, flow=.85, snow=.36),
            dict(SITS, lean=29, nod=30, eye='shut', jaw=2, flow=1, snow=.34)][i]


# drawings, on how many beats, whether it goes round, and what it comes out of
ACTIONS = {'idle': (idle, 8, 2, True, None), 'walk': (walk, 12, 1, True, None), 'shovel_windup': (shovel_windup, 4, 2, False, ('idle', 0)), 'shovel': (shovel, 6, 1, False, ('shovel_windup', 3)),
           'backhand': (backhand, 6, 1, False, ('shovel', 4)), 'pound_windup': (pound_windup, 4, 2, False, ('idle', 0)), 'pound': (pound, 6, 1, False, ('pound_windup', 3)),
           'curl': (curl, 3, 1, False, ('idle', 0)), 'roar': (roar, 6, 2, False, ('idle', 0)), 'leap': (leap, 4, 1, False, ('idle', 0)), 'nap': (nap, 8, 2, True, None), 'daze': (daze, 8, 2, True, None),
           'wake': (wake, 4, 1, False, ('nap', 5)), 'death': (death, 8, 1, False, ('idle', 0))}
_all = {}


def poses(action):
    if action not in _all:
        of, n, _, loop, start = ACTIONS[action]
        ps = [Pose(**of(i)) for i in range(n)]
        for i, p in enumerate(ps):
            if loop:
                p.before = tuple(ps[(i - k) % n] for k in range(1, 5))
            else:
                came = [ps[i - k] for k in range(1, i + 1)]
                if start:
                    q = poses(start[0])[start[1]]
                    came += [q, *q.before]
                p.before = tuple((came + [came[-1] if came else p] * 4)[:4])
        _all[action] = ps
    return _all[action]
