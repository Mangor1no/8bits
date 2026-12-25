"""Their animations, as poses of the skeleton: one set of poses drives all eight views.

Timed at 12 drawings a second: a build-up is drawn on twos, what follows on ones. Elise is calm. She doesn't hurry, she doesn't look round, she doesn't do anything to him: she goes, and that is
all. What moves about her is Mae, who is five: she trips along, and every now and then she looks back over her shoulder, until her mother gently turns her head round again. The braid and the
ends of the scarf come late, and go too far.

Plan before drawing: `python3 -m handdrawn.despair --plan` draws every action as its shapes and the paths they travel.
"""
import math

from .skeleton import Pose

FPS = 12


def wave(i, n, late=0.0):
    return math.sin(math.tau * (i - late) / n)


def low(f, z, r=24):
    """From the side the far one of two open arms would hang before her face: it is held lower there."""
    return {'side': dict(lh=(f, -r, z)), 'side-left': dict(rh=(f, r, z))}


LOOKS = [0, 0, -30, -96, -112, -112, -70, -14, 0, 0]                                          # Mae looks back, past her mother


def idle(i):
    n = 10
    s = wave(i, n)
    look = LOOKS[i]
    tug = (0, 0, 0, 0, 0, 1, 1, .4, 0, 0)[i]          # and her hand is given a little pull
    return dict(swell=.5 + .5 * wave(i, n, 1), at=(0, 0, .5 * wave(i, n, 1)), lean=2 + .8 * wave(i, n, 2), nod=6 + 1.4 * wave(i, n, 3) + 3 * tug, look=10 * tug, tilt=1.4 * tug, flow=i / n, stream=(-.05 * s, .1 * s, 0),
                kid_look=look, kid_nod=2 - 4 * (abs(look) > 60), kid_yaw=look * .12, kid=(.6 * tug, -.8 * tug, 0), kid_eye='lit' if abs(look) > 90 else 'shut')


def walk(i):
    """She glides; Mae has to trip along."""
    n = 8
    s = wave(i + .5, n)
    return dict(at=(1.2, .7 * s, .7 * abs(s)), lean=6, nod=8, sway=(-3.2, .8 * wave(i + .5, n, 1)), tilt=1.6 * s, flow=i / n, stream=(-.62, .16 * wave(i + .5, n, 1.4), .24), kid_step=(i + .5) / (n / 2) % 1 or .01, kid=(2.2, 0, 0), kid_lean=7,
                kid_look=4 * s, lh=(-1.4 + 2.2 * s, -9.4, -12))


# she turns up her face, and calls them
CALL_UP = [dict(lean=5, nod=16, at=(0, 0, -1.4), lh=(4, -7, -9), flow=.1), dict(lean=8, nod=20, at=(0, 0, -2), lh=(6, -5, -5), flow=.2, stream=(.1, 0, 0)), dict(lean=8, nod=20, at=(0, 0, -2.2), lh=(6, -5, -4), flow=.3, kid_look=24)]


def call(i):
    n = 6
    s = wave(i, n)
    over = (4, 1, 0, 0, 0, 0)[i]
    held = lambda f, r, z, way: dict(lh=(f + .5 * s, -r, z + .8 * s + over), ways=(None, way))                                                          # clear of her face and her breast, whichever way she stands
    return dict(lean=-6 - over, nod=-16 - over, at=(-.8, 0, 1.2 + .3 * over), lh=(5.6 + .5 * s, -15.6, 13 + .8 * s + over), hands=('shut', 'open'), ways=(None, (.2, -.3, 1)), fingers=.5, elbows=(None, (-.3, -1, -.5)), flow=i / n,
                seen={'side': held(15.4, 7, 7, (.5, 0, 1)), 'side-left': held(15.4, 7, 9, (.5, 0, 1)), 'down-side-left': dict(held(3, 24, 12, (0, -.5, 1)), elbows=(None, (-.1, -.7, -1))), 'up-side': held(4, 19, 10, (0, -.6, 1))}, stream=(-.35, .1 * s, .16), swell=1,
                kid_nod=-14, kid_look=18, kid_eye='shut')


# her arms go open
EMBRACE_UP = [
    dict(alone=False, rh=(3, 9, -10), lh=(3, -9, -10), kid=(-3, .5, 0), kid_nod=-6, nod=2, lean=2, flow=.1, eye='shut', kid_hands=(None, (1.4, -6, 13))),
    dict(rh=(4, 17, 2), lh=(4, -17, 2), hands=('open', 'open'), ways=((.5, .8, .1), (.5, -.8, .1)), kid=(-9, -5, 0), kid_nod=-8, nod=-4, lean=-6, at=(-1.6, 0, 1.2), flow=.2, eye='lit', fingers=.4, kid_hands=(None, (4.6, -4, 13))),
    dict(rh=(5, 24, 9), lh=(5, -24, 9), hands=('open', 'open'), ways=((.35, .9, .5), (.35, -.9, .5)), kid=(-10, -7, 0), kid_nod=-10, nod=-8, lean=-10, at=(-2.6, 0, 2.6), flow=.3, eye='wide', fingers=1, kid_hands=(None, (5, -3.6, 13)), seen=low(12, 0)),
    dict(rh=(5, 25, 11), lh=(5, -25, 11), hands=('open', 'open'), ways=((.3, .9, .6), (.3, -.9, .6)), kid=(-10, -7, 0), kid_nod=-10, nod=-9, lean=-11, at=(-3, 0, 3), flow=.4, eye='wide', fingers=1, kid_hands=(None, (5, -3.6, 13)), seen=low(12, 2))]
BACK = dict(kid=(-10, -7, 0), kid_hands=(None, (5, -3.6, 13)))
EMBRACE = [
    dict(BACK, rh=(15, 17, 7), lh=(15, -17, 7), hands=('open', 'open'), ways=((1, .3, .1), (1, -.3, .1)), nod=6, lean=16, at=(4, 0, -.6), flow=.5, eye='wide', fingers=1, stream=(-.6, 0, .4)),
    dict(BACK, rh=(17, -3, 4), lh=(16.4, 4, 7), hands=('open', 'open'), ways=((.35, -1, -.1), (.35, 1, .1)), nod=20, lean=26, at=(7, 0, -3), flow=.6, eye='lit', fingers=.4, stream=(-.9, 0, .5)),
    dict(BACK, rh=(9, -7.4, 5), lh=(10, 7.4, 8), hands=('open', 'open'), ways=((-.3, -1, .1), (-.2, 1, .1)), elbows=((.6, 1, -.4), (.6, -1, -.4)), nod=26, lean=20, at=(5, 0, -3.6), flow=.7, eye='shut', stream=(-.3, 0, .1)),
    dict(BACK, rh=(7, -6.4, 4.4), lh=(8, 6.4, 7.4), hands=('open', 'open'), ways=((-.5, -1, .1), (-.4, 1, .1)), elbows=((.6, 1, -.4), (.6, -1, -.4)), nod=24, lean=15, at=(3.4, 0, -2.4), flow=.8, eye='shut')]


def empty(i):
    """There is nobody in her arms."""
    n = 6
    s = wave(i, n)
    return dict(BACK, rh=(8.4, 5.4 + .5 * s, -1), lh=(8.6, -5 - .5 * s, -1.4), hands=('open', 'open'), ways=((1, -.2, .45), (1, .2, .45)), elbows=((-.2, 1, -.7), (-.2, -1, -.7)), nod=30 + 2 * s, lean=11 + s, at=(2, 0, -2 + .5 * s), flow=i / n, eye='sad', swell=.4 + .5 * s, kid_look=-20 + 6 * s)


# into the floor, and out of it: the scarf is the last thing of her
FADE = [dict(at=(0, 0, 2.4), nod=-4, lean=-3, sink=0, flow=.1, stream=(0, 0, .2)), dict(sink=13, nod=6, flow=.2, stream=(0, 0, .5), spread=1.15), dict(sink=32, nod=10, flow=.3, stream=(0, 0, .9), spread=1.3), dict(sink=52, nod=10, flow=.4, stream=(0, 0, .9), spread=1.2, scarf=False),
        dict(sink=80, flow=.5, spread=.8, scarf=False)]
RISE = [dict(sink=80, flow=.5, spread=.7, scarf=False), dict(sink=50, flow=.6, spread=1.15, nod=22, stream=(0, 0, .3)), dict(sink=22, flow=.7, spread=1.3, nod=16, stream=(0, 0, .1)), dict(sink=-3.6, flow=.8, spread=1.15, nod=-3, lean=-3, at=(0, 0, 0)), dict(sink=.8, flow=.9, nod=9, lean=4)]


def dash(i):
    """Along the scarf, and at him: she flies, and Mae flies at her hand."""
    n = 4
    s = wave(i, n)
    return dict(turn=0, at=(6, 0, -7 + s), lean=52, nod=-2, lh=(17, -6, 7 + s), hands=('shut', 'open'), ways=(None, (1, -.1, .1)), fingers=.7, elbows=(None, (-.2, -1, -.3)), rh=(-6, 13, -9 + s), eye='wide', sway=(-19, 2 * s), stream=(-1.6, .2 * s, .8), flow=i / n,
                kid=(-14, 1, 3.4 + s), kid_lean=34, kid_nod=-6, kid_eye='lit', kid_step=0.0, kid_hands=(None, (4.4, -5.4, 25)), spread=.9, seen={'down': dict(stream=(-.7, -1.1 + .2 * s, 1.9)), 'down-side': dict(stream=(-1.5, -.8 + .2 * s, 1.5)), 'down-side-left': dict(stream=(-1.5, -.8 + .2 * s, 1.5))})


# the light goes through her
BURNT = [dict(lean=-22, nod=-22, at=(-3.4, 0, 1), rh=(6, 15, 12), lh=(6, -15, 12), hands=('open', 'open'), ways=((.6, .7, .6), (.6, -.7, .6)), fingers=1, eye='wide', burn=1.0, flow=.1, stream=(.8, .1, .3), kid=(-3, 2, 0), kid_lean=-16, kid_eye='wide', kid_hands=((4, 6, 24), (4, -6, 24))),
         dict(lean=-27, nod=-26, at=(-5, 0, .4), rh=(5, 17, 15), lh=(5, -17, 15), hands=('open', 'open'), ways=((.4, .7, .8), (.4, -.7, .8)), fingers=1, eye='wide', burn=1.0, flow=.3, stream=(1.0, .1, .4), kid=(-6, 1, 0), kid_lean=-20, kid_eye='wide', kid_hands=((4, 6, 25), (4, -6, 25))),
         dict(lean=-6, nod=8, at=(-3, 0, -4), rh=(8, 5, 11), lh=(8, -5, 11), hands=('open', 'open'), ways=((-.1, -.3, 1), (-.1, .3, 1)), eye='shut', burn=.7, flow=.5, stream=(.2, 0, .1), kid=(-8, -4, 0), kid_lean=4, kid_eye='shut', kid_hands=((4, 1.6, 26), (4, -1.6, 26))),
         dict(lean=16, nod=22, at=(-1, 0, -8.6), rh=(8.4, 3.4, 12), lh=(8.4, -3.4, 12), hands=('open', 'open'), ways=((-.1, -.4, 1), (-.1, .4, 1)), eye='shut', burn=.5, flow=.7, kid=(-9, -6, 0), kid_lean=8, kid_eye='shut', kid_hands=((4.4, 1.6, 26), (4.4, -1.6, 26)))]


def dazed(i):
    """Her hands before her eyes."""
    n = 6
    s = wave(i, n)
    return dict(lean=14 + 2 * s, nod=20 + 2 * wave(i, n, 1), at=(-1, 0, -7 + .8 * s), rh=(8.4, 3.4, 12), lh=(8.4, -3.4, 12 + .4 * s), hands=('open', 'open'), ways=((-.1, -.4, 1), (-.1, .4, 1)), eye='shut', burn=.34 + .14 * wave(i, n, 2), flow=i / n, tilt=1.6 * wave(i, n, 1.5),
                kid=(-9, -6, 0), kid_lean=8 + s, kid_eye='shut', kid_hands=((4.4, 1.6, 26), (4.4, -1.6, 26)))


# it is over. She looks round, once
DEATH = [dict(flow=0), dict(flow=.1, nod=9, swell=.6), dict(flow=.2, nod=12, swell=1, at=(0, 0, .6)), dict(flow=.3, twist=-16, look=-34, nod=8, kid_look=-40, eye='shut'), dict(flow=.4, twist=-30, look=-68, nod=6, kid_look=-104, eye='sad', kid_eye='lit'),
         dict(flow=.5, twist=-32, look=-74, nod=8, kid_look=-108, eye='sad', kid_eye='lit'), dict(flow=.6, twist=-32, look=-74, nod=11, kid_look=-108, eye='sad', kid_eye='lit', kid_hands=((2, 9, 29), None)), dict(flow=.7, twist=-32, look=-74, nod=11, kid_look=-108, eye='sad', kid_eye='lit', kid_hands=((2, 12, 28), None)),
         dict(flow=.8, twist=-12, look=-24, nod=12, kid_look=-40), dict(flow=.9, nod=14, gone=.12), dict(flow=0, nod=14, gone=.34), dict(flow=.1, nod=14, gone=.56), dict(flow=.2, nod=14, gone=.78), dict(flow=.3, nod=14, gone=1.0), dict(flow=.45, nod=14, at=(0, 0, -5), gone=1.0, stream=(-.3, .3, .3))]


# the action: how it is made, its drawings, how long each is up (in twelfths of a second), whether it goes round, what it follows
ACTIONS = {'idle': (idle, 10, 2, True, None), 'walk': (walk, 8, 1, True, None), 'call_windup': (CALL_UP.__getitem__, 3, 2, False, 'idle'), 'call': (call, 6, 1, True, None), 'embrace_windup': (EMBRACE_UP.__getitem__, 4, 2, False, 'idle'),
           'embrace': (EMBRACE.__getitem__, 4, 1, False, 'embrace_windup'), 'empty': (empty, 6, 2, True, None), 'fade': (FADE.__getitem__, 5, 1, False, 'idle'), 'rise': (RISE.__getitem__, 5, 1, False, None), 'dash': (dash, 4, 1, True, None),
           'burnt': (BURNT.__getitem__, 4, 1, False, 'idle'), 'dazed': (dazed, 6, 2, True, None), 'death': (DEATH.__getitem__, 15, 1, False, 'idle')}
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
