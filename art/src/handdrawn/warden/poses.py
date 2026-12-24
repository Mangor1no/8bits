"""The Ice Warden's animations, as poses of his skeleton: one set of poses drives all eight views.

Timed at 12 drawings a second: a build-up is drawn on twos, a strike on ones, with a streak or a crescent of cold light where his spear goes too fast to be seen.
He has stood for seventy winters, so between his blows nothing on him moves but the light in his ice. His feet are frozen to the ground through the first half of the
fight: all that he does there he does from the knees up, and it winds up the other way first, swings past where it is going, and settles. Then he breaks free and runs.

Plan before drawing: `python3 -m handdrawn.warden --plan` draws every action as its shapes and the paths they travel.
"""
import math

from .skeleton import Pose

FPS = 12
RUN_SPEED = 190.0                                   # px a second: how fast a planted foot goes back under him


def idle(i):
    """Dead still. The light wanders over the ice, and he takes one breath."""
    return dict(glint=(0, 1, 2, 3, 2, 1)[i], lift=(0, 0, 1, 1, 0, 0)[i], rise=(0, 0, -1, 0, 1, 0)[i])


def wake(i):
    """He stands there as he has for seventy winters, his head bowed under the rime; two embers; and he looks up."""
    return (dict(eye='out', nod=20, lean=5), dict(eye='dim', nod=20, lean=5), dict(eye='lit', nod=16, lean=4, bits=[(10, 6, 50, 0), (8, -9, 46, 1)]),
            dict(eye='wide', nod=-6, lean=-1, lift=1, glint=3, bits=[(16, 9, 34, 1), (14, -13, 28, 1), (6, 20, 40, 0), (4, -20, 38, 0)]))[i]


# the thrust: the spear comes down level, he draws it back past his hip like a bow, and drives it home; his feet stay where they are
AIM = [
    dict(at=(1, 0, -1), lean=5, rh=(17, 17, 40), spear=(6, 58), grip=41, seen={'down': dict(spear=(12, 66)), 'up': dict(spear=(8, 40))}),
    dict(at=(-2, 0, -2), lean=0, twist=18, look=-16, rh=(5, 20, 36), spear=(4, 20), grip=38, seen={'down': dict(rh=(12, 21, 38), spear=(50, 34)), 'up': dict(spear=(14, 18))}),
    dict(at=(-4, 0, -4), lean=-4, twist=32, look=-30, nod=2, rh=(-6, 20, 35), spear=(0, 2), grip=36, seen={'down': dict(rh=(0, 20, 40), spear=(4, -14)), 'up': dict(rh=(-4, 23, 35), spear=(6, 12))}),
    dict(at=(-5, 0, -5), lean=-6, twist=38, look=-36, nod=2, rh=(-10, 19, 35), spear=(-1, 1), grip=36, glint=3, seen={'down': dict(rh=(-4, 20, 40), spear=(0, -16)), 'up': dict(rh=(-8, 23, 34), spear=(3, 10))})]
DRIVE = [
    dict(at=(-2, 0, -4), lean=4, twist=26, look=-24, rh=(-3, 19, 35), spear=(0, 0), grip=36, seen={'down': dict(rh=(2, 20, 40), spear=(0, -16)), 'up': dict(rh=(0, 23, 36), spear=(2, 10))}),
    dict(at=(4, 0, -4), lean=16, twist=2, nod=6, rh=(12, 15, 35), spear=(0, -4), grip=35, thrust=.5, seen={'down': dict(rh=(12, 15, 39), spear=(-2, -16)), 'up': dict(rh=(12, 22, 39), spear=(0, 12))}),
    dict(at=(8, 0, -6), lean=26, twist=-24, look=22, nod=8, rh=(25, 8, 35), spear=(0, -7), grip=34, thrust=1, seen={'down': dict(rh=(22, 9, 38), spear=(-3, -17)), 'up': dict(twist=-8, look=6, rh=(20, 20, 41), spear=(-3, 14))}),
    dict(at=(9, 0, -6), lean=28, twist=-28, look=26, nod=8, rh=(27, 7, 34), spear=(0, -8), grip=34, thrust=.9, seen={'down': dict(rh=(23, 8, 37), spear=(-3, -18)), 'up': dict(twist=-10, look=8, rh=(21, 20, 41), spear=(-4, 14))}),
    dict(at=(6, 0, -4), lean=18, twist=-14, look=12, nod=6, rh=(20, 10, 35), spear=(0, -2), grip=36, seen={'down': dict(rh=(18, 12, 38), spear=(0, -12)), 'up': dict(twist=-4, look=2, rh=(18, 20, 40), spear=(0, 16))}),
    dict(at=(2, 0, -2), lean=8, twist=0, nod=4, rh=(16, 15, 38), spear=(4, 34), grip=40, seen={'down': dict(rh=(16, 17, 40), spear=(16, 60)), 'up': dict(rh=(16, 18, 40), spear=(4, 36))})]


def thrust_windup(i):
    return AIM[i]


def thrust(i):
    return DRIVE[i]


# the wide cut: he shows the spear behind his right shoulder, and it goes round before him, level, in one crescent; the tube is thrown back, to balance it
WIDE = [
    dict(at=(1, 0, -1), lean=5, twist=-6, look=4, rh=(15, 18, 41), spear=(34, 46), grip=40),
    dict(at=(-1, 1, -2), lean=2, twist=20, look=-18, rh=(5, 25, 41), spear=(82, 26), grip=36, lh=(13, -11, 36), seen={'side': dict(spear=(114, 48))}),
    dict(at=(-3, 2, -4), lean=-2, twist=36, look=-34, rh=(-6, 26, 43), spear=(118, 16), grip=34, lh=(15, -9, 37), seen={'side': dict(spear=(146, 30))}),
    dict(at=(-4, 2, -5), lean=-3, twist=44, look=-42, rh=(-10, 25, 43), spear=(130, 12), grip=34, lh=(16, -8, 37), glint=3, seen={'side': dict(spear=(154, 24))})]
ROUND = [
    dict(at=(-1, 1, -4), lean=4, twist=28, look=-26, rh=(-3, 27, 41), spear=(116, 8), grip=34, lh=(12, -13, 36), seen={'side': dict(spear=(140, 16))}),
    dict(at=(3, 0, -4), lean=10, twist=2, rh=(12, 23, 39), spear=(62, 3), grip=34, lh=(2, -21, 37), dip=12, sweep=[((-4, 27, 41), (122, 9)), ((5, 26, 40), (92, 6))]),
    dict(at=(6, -1, -5), lean=16, twist=-22, look=14, nod=6, rh=(22, 9, 37), spear=(4, -2), grip=34, lh=(-8, -20, 38), dip=12, sweep=[((10, 24, 39), (72, 4)), ((19, 17, 38), (38, 1))]),
    dict(at=(6, -2, -5), lean=16, twist=-38, look=28, nod=6, rh=(18, -5, 36), spear=(-54, -3), grip=34, lh=(-13, -14, 39), dip=12, sweep=[((22, 11, 37), (10, -1)), ((21, 2, 36), (-24, -2))]),
    dict(at=(5, -2, -4), lean=12, twist=-46, look=36, nod=4, rh=(12, -10, 37), spear=(-88, 0), grip=34, lh=(-14, -10, 39), dip=8, seen={'side': dict(spear=(-58, 10), dip=0)}),
    dict(at=(2, -1, -2), lean=6, twist=-20, look=16, rh=(15, 6, 40), spear=(-50, 34), grip=39, lh=(4, -16, 37))]


def sweep_windup(i):
    return WIDE[i]


def sweep(i):
    return ROUND[i]


# the call: he lifts his spear straight up, as high as he can, and brings its butt down on the road
CRUMBS = [(24, 14, 3, 1), (19, 24, 4, 0), (26, 20, 6, 0), (13, 14, 5, 1)]
LIFT = [
    dict(at=(0, 0, -2), lean=6, nod=9, up=0, grip=41),
    dict(at=(0, 0, 0), lean=-1, nod=0, up=9),
    dict(at=(0, 0, 1), lean=-5, nod=-10, up=16, jaw=1),
    dict(at=(0, 0, 1), lean=-6, nod=-13, up=18, jaw=2, glint=3)]
STRIKE = [
    dict(at=(0, 0, -2), lean=2, nod=2, up=7, jaw=2),
    dict(at=(1, 0, -6), lean=10, nod=14, grip=39, bits=CRUMBS),
    dict(at=(1, 0, -7), lean=11, nod=12, grip=38, bits=[(f + (f - 20) * .8, r + (r - 17) * .8, z + 6, b) for f, r, z, b in CRUMBS]),
    dict(at=(0, 0, -2), lean=-3, nod=-12, grip=42, jaw=3, bits=[(f + (f - 20) * 1.5, r + (r - 17) * 1.5, max(1, z - 1), 0) for f, r, z, b in CRUMBS]),
    dict(at=(0, 0, -1), lean=-4, nod=-14, jaw=3, glint=2),
    dict(at=(0, 0, 0), lean=0, nod=-4, jaw=1, glint=1)]


def stamp_windup(i):
    return LIFT[i]


def stamp(i):
    return STRIKE[i]


# HALT: he bars the way, the spear across before him
ACROSS = {'side': dict(rh=(19, 9, 43), spear=(-24, 38), grip=44), 'side-left': dict(rh=(20, 10, 41), spear=(-36, 34), grip=44), 'up-side': dict(rh=(20, 14, 42), spear=(-14, 36), grip=44)}


def halt(i):
    return (dict(at=(-1, 0, -1), lean=-2, twist=14, look=-12, rh=(12, 21, 46), spear=(30, 66), grip=46),
            dict(at=(4, 0, -4), lean=11, twist=-6, look=6, nod=0, rh=(23, 7, 40), spear=(-88, -3), grip=48, jaw=3, seen=ACROSS),
            dict(at=(2, 0, -3), lean=6, twist=-2, look=2, nod=-4, rh=(21, 8, 40), spear=(-90, 0), grip=48, jaw=3, seen=ACROSS),
            dict(at=(2, 0, -3), lean=6, twist=-2, look=2, nod=-2, rh=(21, 8, 40), spear=(-90, 0), grip=48, jaw=1, glint=2, seen=ACROSS))[i]


# nobody came. His spear sinks against his shoulder, and he looks at the tube
def daze(i):
    side = dict(rh=(2, 21, 39), spear=(180, 85))
    sinks = dict(rh=(15, 18, 38), spear=(-150, 80), grip=40, seen={'side': dict(side, tube=(24, 24)), 'side-left': dict(side, tube=(24, 24))})
    looks = dict(lh=(19, -2, 33), tube=(92, 10))
    b = (0, 0, 0, 0, 1, 1, 0, 0)[i]
    return (dict(at=(0, 0, -1), lean=5, nod=10, eye='dim'),
            dict(at=(-1, 0, -2), lean=9, nod=18, eye='dim', rh=(18, 18, 40), spear=(-150, 84), grip=41, lh=(17, -4, 34), tube=(82, 30), seen={k: dict(rh=(12, 20, 40), spear=(180, 87), tube=(40, 36)) for k in ('side', 'side-left')}),
            dict(at=(-1, 0, -4), lean=13, nod=24, eye='dim', **sinks, **looks),
            dict(at=(-1, 0, -4), lean=13, nod=26, eye='dim', **sinks, **looks), dict(at=(-1, 0, -4), lean=14, nod=26, lift=-b, eye='dim', **sinks, **looks),
            dict(at=(-1, 0, -4), lean=14, nod=26, lift=-b, eye='dim', glint=1, **sinks, **looks), dict(at=(-1, 0, -4), lean=13, nod=26, eye='dim', glint=1, **sinks, **looks),
            dict(at=(0, 0, -1), lean=3, nod=-4, eye='lit', rh=(19, 17, 41), grip=42, lh=(15, -5, 35), tube=(76, 40)))[i]


# the ice about his legs bursts, and he crouches as one does before a race
def ring_of(k, z, n=9, big=(2, 1, 3, 1, 2)):
    return [(k * math.cos(math.tau * (i + .3) / n), k * math.sin(math.tau * (i + .3) / n), z + 5 * math.sin(2.4 * i), big[i % len(big)]) for i in range(n)]


FLUNG = {'side': dict(rh=(-6, 26, 50), spear=(152, 52))}
FREE = [
    dict(at=(0, 0, -9), lean=22, nod=14, rh=(18, 16, 34), grip=35, spear=(-170, 86)),
    dict(at=(-1, 0, -12), lean=30, nod=20, rh=(17, 16, 30), grip=31, spear=(-170, 84), bits=ring_of(17, 6, 7, (1, 2, 1))),
    dict(at=(0, 0, 3), lean=-12, nod=-18, jaw=3, eye='wide', rh=(6, 27, 50), spear=(62, 48), grip=42, lh=(5, -25, 47), tube=(-70, 60), rf=(3, 10, 4, -12, 22), lf=(1, -10, 5, -10, -22), seen=FLUNG, bits=ring_of(27, 16, 9, (3, 2, 3, 1, 3))),
    dict(at=(0, 0, 2), lean=-10, nod=-16, jaw=3, eye='wide', rh=(5, 27, 49), spear=(68, 46), grip=42, lh=(4, -25, 46), tube=(-70, 60), rf=(3, 10, 2, -8, 22), lf=(1, -10, 2, -8, -22), seen=FLUNG, bits=ring_of(41, 13, 9, (2, 3, 1, 3, 2))),
    dict(at=(1, 0, -7), lean=16, nod=6, rh=(8, 21, 36), spear=(10, 12), grip=44, rf=(-9, 7, 0, 0, 14), lf=(9, -7, 0, 0, -6), bits=ring_of(52, 3, 7, (1, 2, 1))),
    dict(at=(1, 0, -12), lean=34, nod=8, rh=(4, 19, 27), spear=(2, 0), grip=46, rf=(-16, 7, 1, -40, 6), lf=(12, -7, 0, 0, -4))]


def free(i):
    return FREE[i]


def _stride(side, u):
    """A foot, u of the way round from where it comes down: two drawings on the ground, which goes back under him, then it kicks up behind and swings through."""
    duty, whole = 1 / 4, RUN_SPEED * 8 / FPS
    if u < duty:
        return 1 + whole * (duty / 2 - u), side * 4.4, 0, 14 - 50 * u / duty, side * 4
    w = (u - duty) / (1 - duty)
    keys = [(0, -15, 3, -52), (.2, -23, 13, -84), (.45, -8, 14, -58), (.68, 14, 12, -16), (.88, 21, 6, 14), (1, 17, 1, 16)]
    i = max(k for k in range(5) if keys[k][0] <= w)
    a, b = keys[i], keys[i + 1]
    k = (w - a[0]) / (b[0] - a[0])
    f, z, toes = (p + (q - p) * k for p, q in zip(a[1:], b[1:]))
    return f, side * 4.8, z, toes, side * 4


def run(i):
    """He ran the whole way. Long and low, the spear level at his side, the tube held against his chest."""
    h, s = i % 4, math.sin(math.tau * (i + .5) / 8)
    z = (-4, -3, 3, 2)[h]
    return dict(at=(3, 0, z), lean=(30, 28, 25, 27)[h], rise=(1, 0, -1, 0)[h], nod=2, twist=11 * s, look=-11 * s, rh=(5 - 6 * s, 21, 39 + z), spear=(1, (0, -2, 3, 2)[h]), grip=46,
                lh=(17 + 2 * s, -5, 41 + z), tube=(64, 40), rf=_stride(1, i / 8), lf=_stride(-1, (i + 4) / 8 % 1), glint=i % 4)


def skid(i):
    """His heels dig in, all of him leans back, and he swings upright."""
    dust = [(18, 8, 2, 1), (22, -6, 3, 0), (24, 2, 5, 1)]
    return (dict(at=(-6, 0, -7), lean=-6, nod=8, rh=(4, 22, 42), spear=(24, 34), grip=44, rf=(13, 7, 1, 22, 8), lf=(3, -7, 0, 6, -8), bits=dust),
            dict(at=(-7, 0, -9), lean=-13, nod=10, rh=(7, 24, 46), spear=(30, 50), grip=44, rf=(15, 7, 1, 26, 8), lf=(6, -7, 0, 8, -8), bits=[(f + 7, r * 1.5, z + 3, 0) for f, r, z, b in dust]),
            dict(at=(-2, 0, -5), lean=8, nod=4, rh=(17, 19, 44), spear=(0, 78), grip=44, rf=(9, 7, 0, 0, 12), lf=(3, -7, 0, 0, -12)),
            dict(at=(0, 0, -2), lean=6, nod=6, rf=(3, 7, 0, 0, 16)))[i]


# his end: the blow goes through the ice. He looks at the crack, goes down on his knees, and holds himself up on his spear
STRUCK = {'side': dict(rh=(-4, 27, 47), spear=(148, 54))}
LEANS = {k: dict(rh=(6, 21, 35), spear=(180, 86)) for k in ('side', 'side-left')}
KNEEL = dict(seen=LEANS, rf=(-16, 7.4, 1, -52, 10), lf=(-15, -7.4, 1, -52, -10))
FALL = [
    dict(at=(-4, 0, 0), lean=-14, twist=-10, nod=-16, jaw=3, eye='wide', rh=(8, 27, 47), spear=(60, 62), grip=43, lh=(6, -22, 42), tube=(-40, 60), crack=1, seen=STRUCK, bits=[(16, 4, 44, 2), (15, -8, 38, 1), (18, 0, 50, 0)]),
    dict(at=(-5, 0, -1), lean=-17, twist=-6, nod=-20, jaw=3, eye='wide', rh=(5, 27, 50), spear=(70, 56), grip=43, lh=(4, -23, 45), tube=(-40, 60), crack=2, seen=STRUCK, bits=[(24, 9, 40, 2), (23, -13, 32, 1), (27, 0, 50, 1), (14, 20, 30, 0)]),
    dict(at=(-3, 0, -4), lean=4, nod=12, eye='wide', rh=(17, 19, 40), spear=(-160, 82), grip=42, crack=2, bits=[(29, 12, 14, 1), (27, -15, 10, 0)]),
    dict(at=(0, 0, -9), lean=18, nod=22, eye='dim', rh=(20, 15, 38), spear=(-160, 84), grip=39, crack=2, seen={k: dict(rh=(10, 20, 38), spear=(180, 86)) for k in ('side', 'side-left')}, rf=(-7, 7, 0, 0, 14), lf=(5, -7, 0, 0, -10)),
    dict(KNEEL, at=(-2, 0, -19), lean=28, nod=30, eye='dim', rh=(20, 13, 34), spear=(-160, 86), grip=35, crack=3, bits=[(12, 14, 3, 1), (10, -14, 3, 1), (16, 0, 4, 0)]),
    dict(KNEEL, at=(-2, 0, -17), lean=20, nod=22, eye='dim', rh=(20, 13, 36), spear=(-160, 86), grip=37, crack=3),
    dict(KNEEL, at=(-2, 0, -18), lean=23, nod=28, eye='shut', rh=(20, 13, 35), spear=(-160, 86), grip=36, lh=(15, -4, 27), tube=(76, 16), crack=3),
    dict(KNEEL, at=(-2, 0, -18), lean=23, nod=30, eye='shut', rh=(20, 13, 35), spear=(-160, 86), grip=36, lh=(15, -4, 27), tube=(76, 16), crack=3)]


def death(i):
    return FALL[i]


# the action: how it is made, its drawings, how long each is up (in twelfths of a second), whether it goes round, what it follows
ACTIONS = {'idle': (idle, 6, 3, True, None), 'wake': (wake, 4, 2, False, None),
           'thrust_windup': (thrust_windup, 4, 2, False, 'idle'), 'thrust': (thrust, 6, 1, False, 'thrust_windup'),
           'sweep_windup': (sweep_windup, 4, 2, False, 'idle'), 'sweep': (sweep, 6, 1, False, 'sweep_windup'),
           'stamp_windup': (stamp_windup, 4, 2, False, 'idle'), 'stamp': (stamp, 6, 1, False, 'stamp_windup'),
           'halt': (halt, 4, 2, False, 'idle'), 'daze': (daze, 8, 2, False, 'stamp'), 'free': (free, 6, 1, False, 'idle'),
           'run': (run, 8, 1, True, None), 'skid': (skid, 4, 1, False, 'run'), 'death': (death, 8, 1, False, 'idle')}
_made = {}


def poses(action):
    """The action's poses, each knowing the ones before it."""
    if action not in _made:
        make, n, _, loop, after = ACTIONS[action]
        ps = [Pose(**make(i)) for i in range(n)]
        lead = [] if loop or not after else poses(after)
        for i, p in enumerate(ps):
            p.before = [ps[(i - k) % n] for k in range(1, 5)] if loop else ([ps[i - k] for k in range(1, i + 1)] + lead[::-1])[:4]
        _made[action] = ps
    return _made[action]
