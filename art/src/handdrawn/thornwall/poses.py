"""Its animations, as poses of the skeleton: one set of poses drives all eight views.

Timed at 12 drawings a second: a build-up is drawn on twos, what follows on ones. It is a gate: slow, heavy, and it does everything with all its weight. It pulls. That is all it has done for seventy
years, so it leans back at whatever it holds, with its heels dug in; and when that gives way, it sits down hard. The halves of the arch and the torn canes on its back come late, and swing past.

Plan before drawing: `python3 -m handdrawn.thornwall --plan` draws every action as its shapes and the paths they travel.
"""
import math

from .skeleton import Pose

FPS = 12


def wave(i, n, late=0.0):
    return math.sin(math.tau * (i - late) / n)


def both(f, r, z):
    return dict(rh=(f, r, z), lh=(f, -r, z))


def facing(f, r, z):
    return dict(faces={1: (f, r, z), -1: (f, r, z)})


def idle(i):
    n = 8
    s, l = wave(i, n), wave(i, n, 1)
    return dict(at=(0, .5 * l, .7 * s), breath=.5 + .5 * l, lean=9 + 1.6 * l, nod=6 - 1.6 * s, flow=i / n, glow=1.05 + .2 * wave(i, n, 2), sway=(.6 * wave(i, n, 2), .8 * l))


STEP = 22.7                                         # how far it comes in one round of its steps, at 34 px a second


def tread(k, by):
    """A foot at k of its round (0 to 1): half of it planted, half of it in the air. -> how far ahead, how high"""
    if k < .5:
        return by * (.5 - 2 * k), 0.0
    k = (k - .5) * 2
    return by * (-.5 + k * k * (3 - 2 * k)), 5.6 * math.sin(math.pi * k)


def walk(i):
    """Straight on."""
    n = 8
    k = (i + .5) / n
    (a, za), (b, zb) = tread(k, STEP / 2), tread((k + .5) % 1, STEP / 2)
    s = math.cos(math.tau * (k - .25))              # 1 as its right foot is planted under it
    return dict(at=(1, 2.0 * s, -.8 + 1.2 * abs(s)), tilt=3 * s, lean=12, rf=(a - 1, 13.6, za, 12 * (za > 2), 14), lf=(b + 1, -13.6, zb, 12 * (zb > 2), -14), nod=8, cock=-3 * s, twist=5 * wave(i, n),
                rh=(10 - 5 * wave(i, n), 33, 20 + s), lh=(10 + 5 * wave(i, n), -33, 20 - s), flow=k, sway=(-1.5, 1.4 * wave(i, n, 1)), glow=1.1)


def side(i):
    """To its right, as a goalkeeper goes: the one foot out, the other after it."""
    n = 8
    k = (i + .5) / n
    (a, za), (b, zb) = tread(k, STEP / 2), tread((k + .5) % 1, STEP / 2)
    s = math.cos(math.tau * (k - .25))
    return dict(at=(0, 1.2, -1.2 + 1.4 * abs(s)), tilt=3.4 * s, lean=12, rf=(-1, 13.6 + a, za, 0, 18), lf=(2, -13.6 + b, zb, 0, -18), nod=8, cock=-3 * s, rh=(13, 35 + 2 * s, 21 + 1.4 * s), lh=(13, -33 + 2 * s, 21 - 1.4 * s), flow=k,
                sway=(0, -2.2 + wave(i, n, 1)), glow=1.1)


# it throws its canes: the arm goes back and up, and over
CAST_UP = [dict(lean=15, twist=9, at=(0, 1, -2), rh=(4, 35, 15), lh=(17, -28, 22), nod=10, flow=.1), dict(lean=5, twist=22, at=(-2, 2, -1), rh=(-13, 37, 27), lh=(19, -26, 26), hands=('open', 'loose'), spread=.7, nod=4, flow=.25, eye='mad'),
           dict(lean=-5, twist=30, at=(-4, 3, 0), rh=(-15, 37, 56), lh=(21, -23, 30), hands=('open', 'loose'), ways=((-.5, .1, 1), None), elbows={1: (-.6, .9, -.4)}, spread=1, nod=-2, flow=.4, eye='mad'),
           dict(lean=-8, twist=33, at=(-5, 3, .8), rh=(-16, 35, 62), lh=(21, -22, 31), hands=('open', 'loose'), ways=((-.6, .1, 1), None), elbows={1: (-.6, .9, -.4)}, spread=1.3, nod=-4, flow=.55, eye='mad', glow=1.4)]
CAST = [dict(lean=12, twist=8, at=(1, 1, 0), rh=(17, 27, 74), lh=(8, -33, 28), hands=('open', 'loose'), ways=((.4, 0, 1), None), spread=1.2, swept=('right',), nod=4, flow=.7, eye='mad', glow=1.5),
        dict(lean=24, twist=-18, at=(5, -1, -3), rh=(37, 17, 44), lh=(-4, -36, 26), hands=('open', 'loose'), ways=((1, -.1, .1), None), spread=1.3, swept=('right',), nod=10, flow=.85, eye='mad', glow=1.3),
        dict(lean=28, twist=-23, at=(6, -1, -4), rh=(38, 13, 33), lh=(-6, -37, 24), hands=('open', 'loose'), ways=((1, -.1, -.2), None), spread=1.1, nod=12, flow=0, eye='mad'),
        dict(lean=19, twist=-15, at=(4, 0, -2), rh=(34, 17, 40), lh=(4, -35, 22), hands=('open', 'loose'), ways=((1, 0, .1), None), spread=.9, nod=8, flow=.15),
        dict(lean=17, twist=-13, at=(3.4, 0, -1.6), rh=(33, 18, 39), lh=(6, -34, 21), hands=('open', 'loose'), ways=((1, 0, .1), None), spread=.9, nod=7, flow=.3)]

HEELS = dict(rf=(11, 14.4, 0, 20, 16), lf=(8, -14.4, 0, 20, -16))                              # its heels dug in


def heave(i):
    """It leans back with all its weight, and gives a little, and leans back again."""
    n = 6
    k = (0, .55, .95, 1, .7, .25)[i]
    return dict(HEELS, at=(-7 - 5 * k, .8 * (i % 2 * 2 - 1) * (k > .5), -5 - 1.6 * k), lean=-11 - 14 * k, nod=5 + 8 * k, rh=(21 - 9 * k, 6.4, 33 + 2 * k), lh=(25 - 9 * k, -4.4, 31 + 2 * k), hands=('fist', 'fist'), ways=((.2, -1, .1), (.2, 1, .1)),
                elbows={1: (-.5, 1, .1), -1: (-.5, 1, .1)}, faces={1: (.35, 1, .2), -1: (.35, 1, .2)}, eye='mad', breath=1 - .8 * k, flow=i / n, glow=1.2 + .3 * k, tilt=1.6 * (i % 2 * 2 - 1) * (k > .5))


# the wings of the gate go open, and shut
SHUT_UP = [dict(both(16, 27, 26), **facing(1, .3, .05), lean=14, at=(1, 0, -2), nod=9, flow=.1), dict(both(6, 45, 36), **facing(1, .25, .1), lean=2, at=(-1, 0, .6), nod=2, flow=.25, eye='mad', glow=1.3),
           dict(both(-6, 51, 42), **facing(1, .1, .1), lean=-6, at=(-3, 0, 2), nod=-2, flow=.4, eye='mad', glow=1.6, hands=('open', 'open')), dict(both(-9, 51, 44), **facing(1, .0, .1), lean=-9, at=(-4, 0, 2.6), nod=-3, flow=.55, eye='mad', glow=1.8, hands=('open', 'open'), spread=.8)]
CLOSED = dict(elbows={1: (.75, 1, -.25), -1: (.75, 1, -.25)}, faces={1: (1, .06, .06), -1: (1, .06, .06)}, hands=('fist', 'fist'))
SHUT = [dict(both(21, 38, 41), elbows={1: (.1, 1, 0), -1: (.1, 1, 0)}, faces={1: (1, .5, 0), -1: (1, .5, 0)}, lean=6, at=(1, 0, 1), nod=2, flow=.7, eye='mad', swept=('right', 'left'), glow=1.6),
        dict(CLOSED, **both(29, 6, 40), lean=18, at=(5, 0, -3.4), nod=10, flow=.85, eye='mad', swept=('right', 'left')),
        dict(CLOSED, **both(31, 4.8, 38), lean=22, at=(6.4, 0, -4.6), nod=14, flow=0, eye='mad'), dict(CLOSED, **both(26, 9.4, 42.6), lean=11, at=(2, 0, -.6), nod=5, flow=.15, eye='mad'),
        dict(CLOSED, **both(27, 7, 41.4), lean=13, at=(3, 0, -1.4), nod=6, flow=.3, eye='mad'), dict(CLOSED, **both(27, 7, 41), lean=13, at=(3, 0, -1.8), nod=7, flow=.45, eye='lit')]

# both its arms go up, and down into the ground
PLANT_UP = [dict(both(16, 28, 22), lean=16, at=(0, 0, -3), nod=10, flow=.1), dict(both(16, 31, 56), lean=-2, at=(-2, 0, 1), nod=0, hands=('open', 'open'), ways=((.1, .1, 1), (.1, -.1, 1)), elbows={1: (-.3, 1, -.4), -1: (-.3, 1, -.4)}, spread=.9, flow=.3, eye='mad', glow=1.3),
            dict(both(11, 28, 70), lean=-11, at=(-4, 0, 3), nod=-5, hands=('open', 'open'), ways=((-.2, .1, 1), (-.2, -.1, 1)), elbows={1: (-.3, 1, -.4), -1: (-.3, 1, -.4)}, spread=1.2, flow=.5, eye='mad', glow=1.6)]
PLANT = [dict(both(31, 24, 44), lean=20, at=(2, 0, 0), nod=6, hands=('open', 'open'), ways=((.8, 0, -.6), (.8, 0, -.6)), swept=('right', 'left'), flow=.7, eye='mad', glow=1.4),
         dict(both(30, 17, 6), lean=43, at=(3, 0, -7), nod=20, hands=('open', 'open'), ways=((.1, 0, -1), (.1, 0, -1)), swept=('right', 'left'), flow=.85, eye='mad', rf=(-4, 15, 0, 0, 20), lf=(-2, -15, 0, 0, -20)),
         dict(both(30, 16, 3), lean=49, at=(3.6, 0, -9.4), nod=24, hands=('open', 'open'), ways=((.1, 0, -1), (.1, 0, -1)), flow=0, eye='mad', rf=(-4, 15, 0, 0, 20), lf=(-2, -15, 0, 0, -20)),
         dict(both(30, 16, 5), lean=41, at=(2.6, 0, -6), nod=18, hands=('open', 'open'), ways=((.1, 0, -1), (.1, 0, -1)), flow=.15, eye='mad', rf=(-4, 15, 0, 0, 20), lf=(-2, -15, 0, 0, -20))]

# it knocks. For seventy years nobody has knocked on it; now it does it itself, with a whole wing of the gate for a knuckle: up over its head, a hop, and down flat on the ground, first the one and then the other
def shown(front, half, side_, twist=0):
    """Which way its door looks, for each view: one always sees it broad. (front: from before and from behind, half: from the four corners, side_: from its sides; twist: how far it is turned to us, seen from there)"""
    ways = {'down': front, 'up': front, 'side': side_, 'side-left': side_}
    res = {n: dict(faces={1: ways.get(n, half)}) for n in ('down', 'down-side', 'side', 'up-side', 'up', 'up-side-left', 'side-left', 'down-side-left')}
    res['side']['twist'] = twist
    return res


SLAM_UP = [dict(lean=17, twist=14, tilt=4, at=(-2, 1, -3.4), rh=(-4, 37, 28), lh=(19, -26, 24), nod=8, flow=.1, eye='mad', rf=(-6, 15, 0, 0, 22), lf=(7, -14, 0, 0, -12)),
           dict(lean=-6, twist=22, tilt=-6, at=(-4, 1, 1), rh=(-8, 33, 80), lh=(21, -24, 26), hands=('fist', 'loose'), ways=((-.3, .1, 1), None), elbows={1: (-.4, 1, -.2)}, seen=shown((1, .2, .2), (.7, .7, .2), (.2, 1, .1), 14), nod=-2, flow=.3, eye='mad', glow=1.3, rf=(-7, 15, 0, 0, 22),
                lf=(8, -14, 0, 6, -12)),
           dict(lean=-12, twist=26, tilt=-8, at=(-5, 1, 3), rh=(-7, 27, 90), lh=(24, -23, 28), hands=('fist', 'loose'), ways=((-.4, 0, 1), None), elbows={1: (-.4, 1, -.2)}, seen=shown((1, .1, .3), (.7, .7, .3), (.2, 1, .1), 16), nod=-6, flow=.5, eye='mad', glow=1.6, rf=(-7, 15, 0, 0, 22),
                lf=(9, -14, 3, 14, -12))]
SLAM = [dict(lean=10, twist=2, tilt=2, at=(5, 0, 7), rh=(28, 22, 76), lh=(-2, -36, 30), hands=('fist', 'loose'), elbows={1: (.0, 1, .3)}, seen=shown((.7, 0, .7), (.6, .5, .6), (.1, 1, .1), 10), swept=('right',), nod=4, flow=.7, eye='mad', glow=1.6, rf=(2, 15, 9, -20, 18), lf=(14, -14, 11, 18, -12)),
        dict(lean=36, twist=-22, tilt=9, at=(10, 0, -8), rh=(45, 11, 10), lh=(-6, -38, 24), hands=('fist', 'open'), elbows={1: (.1, .7, .7)}, seen=shown((.75, 0, .65), (.6, .7, .4), (.0, 1, .1), -2), swept=('right',), nod=8, flow=.85, eye='mad', glow=1.4, rf=(-9, 16, 0, -10, 20),
             lf=(20, -15, 0, 0, -14)),
        dict(lean=40, twist=-25, tilt=11, at=(11, 0, -9.6), rh=(46, 10, 8), lh=(-9, -38, 28), hands=('fist', 'open'), elbows={1: (.1, .7, .7)}, seen=shown((.75, 0, .65), (.6, .7, .4), (.0, 1, .1), -4), nod=10, flow=0, eye='mad', rf=(-9, 16, 0, -10, 20), lf=(20, -15, 0, 0, -14)),
        dict(lean=32, twist=-18, tilt=8, at=(9, 0, -7), rh=(43, 13, 12), lh=(-3, -37, 22), hands=('fist', 'loose'), elbows={1: (.1, .7, .7)}, seen=shown((.75, 0, .65), (.6, .7, .4), (.0, 1, .1), 0), nod=8, flow=.15, eye='mad', rf=(-9, 16, 0, -10, 20), lf=(20, -15, 0, 0, -14))]


def other(p):
    """The same with its other hand."""
    p, res = dict(p), {}
    turn = lambda q: q if q is None else (q[0], -q[1], *q[2:4], *(-v for v in q[4:]))
    for a, b in (('rh', 'lh'), ('lh', 'rh'), ('rf', 'lf'), ('lf', 'rf')):
        if a in p:
            res[b] = turn(p.pop(a))
    for n in ('twist', 'tilt', 'look', 'cock'):
        if n in p:
            res[n] = -p.pop(n)
    for n in ('elbows', 'faces'):
        if n in p:
            res[n] = {-side: q for side, q in p.pop(n).items()}
    if 'hands' in p:
        res['hands'] = p.pop('hands')[::-1]
    if 'ways' in p:
        res['ways'] = tuple(q and (q[0], -q[1], q[2]) for q in p.pop('ways')[::-1])
    if 'at' in p:
        f, r, z = p.pop('at')
        res['at'] = f, -r, z
    if 'swept' in p:
        res['swept'] = tuple({'right': 'left', 'left': 'right'}[n] for n in p.pop('swept'))
    if 'seen' in p:
        ends = lambda n: n[:-5] if n.endswith('-left') else n if n in ('up', 'down') else n + '-left'          # (from its other side)
        res['seen'] = {ends(n): {**({'twist': -v['twist']} if 'twist' in v else {}), 'faces': {-side: q for side, q in v['faces'].items()}} for n, v in p.pop('seen').items()}
    return {**p, **res}


def dig(i):
    """Up to its wrists in the ground: first the one shoulder, then the other."""
    n = 4
    s = wave(i, n)
    return dict(rh=(30, 16, 4 - 1.4 * s), lh=(30, -16, 4 + 1.4 * s), lean=42 + 1.5 * abs(s), tilt=5 * s, at=(2.6, 0, -6.6 - .6 * abs(s)), nod=18, hands=('open', 'open'), ways=((.1, 0, -1), (.1, 0, -1)), flow=i / n, eye='mad', glow=1.2 + .3 * s, rf=(-4, 15, 0, 0, 20),
                lf=(-2, -15, 0, 0, -20))


# a cane that was cut flies back at it
JOLT = [dict(HEELS, lean=-27, twist=20, tilt=-7, at=(-8, -2, -3), rh=(8, 34, 52), lh=(13, -27, 40), hands=('open', 'open'), nod=-12, eye='shut', flow=.2, breath=1), dict(HEELS, lean=-20, twist=12, tilt=-4, at=(-8, -1, -4), rh=(12, 31, 44), lh=(17, -20, 36), nod=-3, eye='shut', flow=.4),
        dict(HEELS, lean=-13, twist=3, at=(-8, 0, -4.6), rh=(18, 13, 36), lh=(22, -9, 33), hands=('fist', 'fist'), nod=5, eye='mad', flow=.6)]

# nothing holds it any more: it sits down, hard, and its weave comes loose
FALL = [dict(lean=-33, at=(-9, 0, -2), rf=(17, 14, 5, 30, 18), lf=(14, -14, 3, 30, -18), rh=(22, 22, 66), lh=(22, -22, 66), hands=('open', 'open'), ways=((.2, .1, 1), (.2, -.1, 1)), spread=1.3, nod=-8, eye='wide', flow=.1, swept=('right', 'left')),
        dict(lean=-46, at=(-17, 0, -9), rf=(20, 15, 14, 60, 20), lf=(17, -15, 12, 60, -20), rh=(9, 32, 64), lh=(9, -32, 64), hands=('open', 'open'), ways=((-.1, .3, 1), (-.1, -.3, 1)), spread=1.3, nod=-14, eye='wide', flow=.3, undone=.2),
        dict(lean=-36, at=(-19, 0, -17), rf=(7, 18, 2, 60, 26), lf=(5, -18, 2, 60, -26), rh=(-22, 39, 14), lh=(-22, -39, 14), hands=('flat', 'flat'), ways=((-.3, .5, -.5), (-.3, -.5, -.5)), spread=1.2, nod=18, eye='shut', flow=.5, undone=.75, breath=-1),
        dict(lean=-24, at=(-18, 0, -13), rf=(8, 17, 5, 50, 26), lf=(6, -17, 4, 50, -26), rh=(-14, 40, 26), lh=(-14, -40, 26), hands=('open', 'open'), spread=1, nod=4, eye='wide', flow=.7, undone=1, breath=1, glow=1.6),
        dict(lean=-29, at=(-18, 0, -16), rf=(8, 18, 2, 56, 28), lf=(6, -18, 2, 56, -28), rh=(8, 24, 26), lh=(8, -24, 26), hands=('open', 'open'), ways=((.4, -1, .2), (.4, 1, .2)), spread=.8, nod=14, eye='wide', flow=.85, undone=1, glow=1.6)]
SITS = dict(rf=(8, 18, 2, 56, 28), lf=(6, -18, 2, 56, -28), hands=('open', 'open'), ways=((.35, -1, .25), (.35, 1, .25)), elbows={1: (-.2, 1, -.6), -1: (-.2, 1, -.6)}, faces={1: (.2, 1, .1), -1: (.2, 1, .1)}, spread=.6)


def bare(i):
    """It sits there, dizzy, and holds the nest with both hands, so that nothing falls out."""
    n = 6
    s, l = wave(i, n), wave(i, n, 1)
    return dict(SITS, lean=-25 + 2 * s, at=(-18, 0, -15.6 + .5 * s), rh=(9.6, 12.4, 13.6 + .8 * l), lh=(9.6, -12.4, 13.6 + .8 * l), nod=20 + 3 * l, look=8 * wave(i, n, .5), cock=6 * wave(i, n, 2), eye='dizzy', undone=1, breath=.6 * l, glow=1.6 + .3 * s, flow=i / n,
                sway=(1.4 * l, 1.6 * wave(i, n, 2)))


# it weaves itself together, and gets up
MEND = [dict(SITS, lean=-14, at=(-17, 0, -15), rh=(10, 14, 16), lh=(10, -14, 16), nod=24, eye='shut', undone=.8, glow=1.3, flow=.1), dict(lean=8, at=(-15, 0, -14.6), rf=(2, 17, 0, 10, 26), lf=(0, -17, 0, 10, -26), rh=(4, 30, 6), lh=(4, -30, 6), hands=('flat', 'flat'), nod=16, eye='mad', undone=.5, flow=.3),
        dict(lean=34, at=(-8, 0, -8), rh=(14, 27, 6), lh=(14, -27, 6), hands=('flat', 'flat'), nod=14, eye='mad', undone=.25, flow=.5, rf=(-3, 15, 0, 0, 22), lf=(-1, -15, 0, 0, -22)), dict(lean=2, at=(-2, 0, 3), rh=(6, 36, 28), lh=(6, -36, 28), nod=-4, eye='mad', undone=.08, breath=1, flow=.7, glow=1.2),
        dict(lean=12, at=(0, 0, -1.4), rh=(13, 32, 19), lh=(13, -32, 19), nod=9, undone=0, flow=.85)]

# it is over: it looks at what it holds, and lets go
HOLDS = dict(rf=(3, 14, 0, 0, 22), lf=(1, -14, 0, 0, -22), hands=('open', 'open'), ways=((.35, -1, .25), (.35, 1, .25)), elbows={1: (-.1, 1, -.6), -1: (-.1, 1, -.6)}, faces={1: (.3, 1, .1), -1: (.3, 1, .1)}, spread=.6)
OPENS = dict(faces={1: (1, .2, .05), -1: (1, .2, .05)}, hands=('open', 'open'))
DEATH = [dict(lean=-24, twist=10, at=(-6, 0, -1), rh=(10, 36, 48), lh=(12, -34, 46), hands=('open', 'open'), nod=-12, eye='wide', flow=.1, breath=1), dict(lean=-16, twist=6, at=(-7, 0, -3), rh=(12, 33, 40), lh=(14, -31, 40), hands=('open', 'open'), nod=-4, eye='shut', flow=.2, undone=.3),
         dict(HOLDS, lean=6, at=(-4, 0, -5), rh=(24, 16, 30), lh=(24, -16, 30), nod=12, eye='mad', flow=.3, undone=.5), dict(HOLDS, lean=17, at=(-1, 0, -8.6), rh=(25, 9, 20), lh=(25, -9, 20), nod=26, eye='mad', flow=.4, undone=.6, glow=1.4),
         dict(HOLDS, lean=20, at=(-1, 0, -9.6), rh=(25, 8.4, 19), lh=(25, -8.4, 19), nod=34, eye='shut', flow=.5, undone=.6, glow=1.5), dict(HOLDS, lean=20, at=(-1, 0, -9.6), rh=(25, 8.4, 19), lh=(25, -8.4, 19), nod=36, eye='soft', flow=.6, undone=.6, glow=1.8, rot=.8),
         dict(HOLDS, lean=17, at=(-1, 0, -8), rh=(25, 11, 21), lh=(25, -11, 21), nod=32, eye='soft', flow=.7, undone=.5, glow=2, rot=.6, bloom=.15), dict(HOLDS, lean=11, at=(-1, 0, -4), rh=(24, 20, 27), lh=(24, -20, 27), nod=24, eye='soft', flow=.8, undone=.4, glow=2, rot=.4, bloom=.35, arch=.2),
         dict(OPENS, lean=4, at=(-1, 0, 0), **both(14, 38, 36), nod=12, eye='soft', flow=.9, undone=.25, glow=2, rot=.2, bloom=.6, arch=.45), dict(OPENS, lean=0, at=(-1, 0, 1.6), **both(2, 50, 41), nod=4, eye='soft', flow=0, undone=.1, glow=2, rot=.05, bloom=.8, arch=.7),
         dict(OPENS, lean=-3, at=(-1, 0, 2), **both(-4, 52, 42), nod=2, eye='soft', flow=.1, glow=2, rot=0, bloom=.95, arch=.9), dict(OPENS, lean=-1, at=(-1, 0, 1), **both(-2, 52, 41), nod=8, eye='shut', flow=.2, glow=2, rot=0, bloom=1, arch=1),
         dict(OPENS, lean=0, at=(-1, 0, .6), **both(-1, 52, 40), nod=12, eye='out', flow=.3, glow=2, rot=0, bloom=1, arch=1), dict(OPENS, lean=0, at=(-1, 0, .6), **both(-1, 52, 40), nod=13, eye='out', flow=.4, glow=2, rot=0, bloom=1, arch=1)]


# the action: how it is made, its drawings, how long each is up (in twelfths of a second), whether it goes round, what it follows
ACTIONS = {'idle': (idle, 8, 2, True, None), 'walk': (walk, 8, 1, True, None), 'side': (side, 8, 1, True, None), 'cast_windup': (CAST_UP.__getitem__, 4, 2, False, 'idle'), 'cast': (CAST.__getitem__, 5, 1, False, 'cast_windup'), 'heave': (heave, 6, 1, True, None),
           'shut_windup': (SHUT_UP.__getitem__, 4, 2, False, 'idle'), 'shut': (SHUT.__getitem__, 6, 1, False, 'shut_windup'), 'plant_windup': (PLANT_UP.__getitem__, 3, 2, False, 'idle'), 'plant': (PLANT.__getitem__, 4, 1, False, 'plant_windup'),
           'slam_windup': (SLAM_UP.__getitem__, 3, 2, False, 'idle'), 'slam': (SLAM.__getitem__, 4, 1, False, 'slam_windup'),
           'knock_windup': (lambda i: other(SLAM_UP[i]), 3, 2, False, 'idle'), 'knock': (lambda i: other(SLAM[i]), 4, 1, False, 'knock_windup'), 'dig': (dig, 4, 2, True, None),
           'jolt': (JOLT.__getitem__, 3, 1, False, 'heave'), 'fall': (FALL.__getitem__, 5, 1, False, 'heave'), 'bare': (bare, 6, 2, True, None), 'mend': (MEND.__getitem__, 5, 1, False, 'bare'), 'death': (DEATH.__getitem__, 14, 1, False, 'idle')}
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
