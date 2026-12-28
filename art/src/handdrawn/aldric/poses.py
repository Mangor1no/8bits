"""Aldric's animations in the last chapter, as poses of his skeleton: one set of poses drives all eight views.

Timed at 12 drawings a second: a build-up is drawn on twos, a strike on ones. He is the swordsman of Chapter 12 again, for nothing lies on his back any more; the left foot is forward in all he does, and his
strokes are the ones he taught. What he does with the black lantern, with his bare fist, with his throne and with the sun is new. Every action that he has in both of his looks is planned once: `b_…` is the
same with his armour broken open, his hair in the wind, and the light in him now violet, now gold.

Plan before drawing: `python3 -m handdrawn.aldric --plan` draws every action as its shapes and the paths they travel.
"""
import math

from handdrawn.blackknight import poses as knight
from handdrawn.hollowkeeper import poses as keeper

from .skeleton import Pose

FPS = 12
WALK_SPEED, STEPS = 78.0, 8                         # px a second: how fast a planted foot goes back under him; and the drawings of his walk
RUN_SPEED, PACES = 204.0, 6


def idle(i):
    """One slow breath. His cloak and his hair have a wind of their own."""
    s = math.sin(math.tau * i / 8)
    return dict(rests=True, lift=(0, 0, 1, 1, 1, 1, 0, 0)[i], rise=(0, 0, -1, 0, 0, 0, 1, 0)[i], hang=(0, 0, 0, -1, 0, 0, 0, 1)[i], swing=(90, 5 * s), flow=i / 8, flame=(1, .94, 1, 1.05, .96, 1.04, .98, 1.04)[i], face='shut' if i == 7 else 'tired')


def _step(side, u):
    """A foot, u of the way round from where it comes down: on the ground it goes back under him, then it swings through."""
    duty, whole = .6, WALK_SPEED * STEPS / FPS
    if u < duty:
        k = u / duty
        return whole * duty * (.52 - k) + 2, side * 6, 0, 14 * (1 - 5 * k) if k < .2 else -26 * max(0, (k - .68) / .32), 12 if side > 0 else -5
    w = (u - duty) / (1 - duty)
    return whole * duty * (-.48 + w * w * (3 - 2 * w)) + 2, side * 6.2, 6 * math.sin(math.pi * w) ** .8, -38 * (1 - w) ** 1.5 + 14 * w, 12 if side > 0 else -5


def walk(i):
    """He strides: he has been a soldier all his life."""
    s, h = math.sin(math.tau * (i + .5) / STEPS), i % 4
    return dict(at=(2, 0, (-3, -1, 1, -1)[h]), lean=9, nod=2, rise=(0, 1, 0, -1)[h], twist=8 * s, look=-8 * s, rf=_step(1, i / STEPS), lf=_step(-1, (i + STEPS // 2) / STEPS % 1), rh=(6 - 4 * s, 22, 30 + (-1, 0, 1, 0)[h]), blade=(118, -32 + 3 * s),
                lh=(13 + 4 * s, -20, 38 + (-1, 0, 1, 0)[h]), swing=(0 if s < 0 else 180, 14 * abs(s)), flow=i / STEPS, wind=.34, flame=1 + .05 * s,
                seen={'side': dict(lh=(19 + 3 * s, -15, 41), blade=(146, -34)), 'side-left': dict(rh=(17 - 3 * s, 17, 32), blade=(12, -36)), 'down-side-left': dict(blade=(52, -36)), 'up-side-left': dict(blade=(68, -36)), 'up-side': dict(blade=(130, -34)), 'down': dict(blade=(100, -34)), 'up': dict(blade=(104, -34))})


def _pace(side, u):
    """A foot of his run: it comes down far ahead, it is thrown back under him, and the knee comes up high."""
    duty, whole = .4, RUN_SPEED * PACES / FPS
    if u < duty:
        k = u / duty
        return whole * duty * (.56 - k) + 4, side * 5.6, 0, 14 * (1 - 4 * k) if k < .25 else -34 * max(0, (k - .5) / .5), 8 if side > 0 else -5
    w = (u - duty) / (1 - duty)
    return whole * duty * (-.44 + w * w * (3 - 2 * w)) + 4, side * 5.8, 14 * math.sin(math.pi * w) ** .7, -52 * (1 - w) + 16 * w, 8 if side > 0 else -5


def run(i):
    """He comes: the sword trails behind him, low, and the lantern streams."""
    s, h = math.sin(math.tau * (i + .5) / PACES), i % 3
    return dict(at=(8, 0, (-6, -8, -2)[h]), lean=(27, 30, 25)[h], nod=6, rise=(0, -1, 1)[h], twist=12 * s + 8, look=-12 * s - 8, rf=_pace(1, i / PACES), lf=_pace(-1, (i + PACES // 2) / PACES % 1), rh=(-5 - 3 * s, 23, (31, 29, 34)[h]), blade=(150 + 4 * s, -14),
                lh=(9 + 4 * s, -21, (37, 35, 40)[h]), swing=(180, 50 + 9 * s), flow=i / PACES, wind=.8, flame=1 + .1 * s, face='stern',
                seen={'side': dict(lh=(18, -15, (40, 38, 43)[h]), blade=(168, -12)), 'side-left': dict(rh=(13, 18, 33), blade=(168, -10)), 'down': dict(blade=(126, -8)), 'up': dict(blade=(126, -12)), 'down-side-left': dict(blade=(110, -8)), 'up-side': dict(blade=(138, -10))})


def of(d, face='strain', **more):
    """One of the Black Knight's poses, without his helm: his face shows, so he bows it less."""
    d = {k: v for k, v in d.items() if k not in ('eye', 'bits')}
    d['nod'] = d.get('nod', 7) - 6
    return {**d, 'face': face, **more}


def freed(d, face='strain', **more):
    """One of those he had in Chapter 21, without the load that bowed him."""
    d = {k: v for k, v in d.items() if k not in ('eye', 'load', 'apart', 'trail')}
    f, r, z = d.get('at', (0, 0, 0))
    return {**d, 'at': (f, r, z + 2), 'lean': d.get('lean', 23) - 10, 'nod': d.get('nod', 1) - 2, 'lh': (13 if d.get('lean', 0) < 20 else -5, -21, 43 if d.get('lean', 0) < 20 else 41), 'swing': d.get('swing', (0, 0)), 'face': face, **more}


# GO HOME: the strokes he taught, one on the heels of the other; the last one is the Dawnbreaker Cut
CUT_UP = [of(knight.CUT_UP[1], 'stern'), of(knight.CUT_UP[2], 'stern')]
CUT = [of(d) for d in knight.CUT[:4]]
BACK_UP = [of(knight.BACK_UP[1], 'stern')]
BACK = [of(d) for d in knight.BACK[:4]]
FALL_UP = [of(knight.FALL_UP[1], 'stern'), of(knight.FALL_UP[2], 'strain')]
FALL = [freed(keeper.CHOP[0]), freed(keeper.CHOP[1]), freed(keeper.CHOP[2], 'shut'), freed(keeper.CHOP[3], 'stern', lh=(6, -19, 43))]
DAWN_UP = [of(knight.DAWN_UP[1], 'stern'), of(knight.DAWN_UP[2], 'stern'), of(knight.DAWN_UP[3], 'stern')]
# (straight from the front and from behind one would see its way from the edge, as a line: there it comes up aslant)
RISE = {'down': dict(rh=(23, 17, 43), blade=(52, 24), sweep=[((2, 26, 27), (118, -22)), ((16, 23, 32), (84, 0))]), 'up': dict(rh=(22, 18, 43), blade=(58, 26), sweep=[((2, 26, 27), (120, -20)), ((15, 24, 32), (88, 2))])}
OVER = {'down': dict(rh=(16, 6, 68), blade=(-60, 78), sweep=[((23, 17, 43), (52, 24)), ((23, 13, 58), (40, 58))]), 'up': dict(rh=(16, 6, 68), blade=(-50, 78), sweep=[((22, 18, 43), (58, 26)), ((22, 14, 58), (50, 58))])}
DAWN = [of(knight.DAWN[0]), of(knight.DAWN[1], seen=RISE), of(knight.DAWN[2], seen=OVER), of(knight.DAWN[3]), of(knight.DAWN[4]), of(knight.DAWN[6], 'tired')]

# STAY BEHIND ME: he throws the great sword, flat, from far behind him, with all of his body in it
THROW_UP = [dict(at=(-2, 1, -5), lean=8, twist=26, look=-24, rh=(-6, 26, 36), blade=(132, -4), lh=(18, -10, 42), swing=(180, 12), flow=.1, face='stern'),
            dict(at=(-6, 2, -9), lean=12, twist=44, look=-42, nod=2, rh=(-17, 20, 35), blade=(166, 2), lh=(22, -8, 43), rf=(-14, 9, 0, 0, 46), swing=(180, 18), flow=.24, face='stern', seen={'down': dict(blade=(140, 12)), 'up': dict(blade=(136, 12)), 'side': dict(blade=(164, 14))}),
            dict(at=(-7, 2, -10), lean=13, twist=48, look=-46, nod=2, rh=(-19, 18, 35), blade=(172, 3), lh=(23, -7, 43), rf=(-15, 9, 0, 0, 48), swing=(180, 8), flow=.38, face='strain', seen={'down': dict(blade=(146, 14)), 'up': dict(blade=(142, 14)), 'side': dict(blade=(168, 18))})]
OUT = dict(gone=('sword',), blade=(0, 0))
THROW = [dict(at=(4, 0, -8), lean=17, twist=4, nod=3, rh=(12, 25, 37), blade=(70, 0), lh=(6, -21, 42), swing=(170, 44), dip=10, sweep=[((-17, 20, 36), (166, 2)), ((-4, 27, 37), (112, 2))], flow=.46, face='strain', lf=(14, -7, 2, 12, -6)),
         dict(OUT, at=(9, -1, -10), lean=25, twist=-26, look=20, nod=5, rh=(28, 7, 39), lh=(-8, -22, 41), swing=(180, 58), wind=.4, flow=.54, face='strain', lf=(18, -7, 0, 0, -6), rf=(-12, 8, 0, -22, 40)),
         dict(OUT, at=(9, -2, -10), lean=24, twist=-34, look=28, nod=5, rh=(27, -2, 40), lh=(-12, -20, 41), swing=(180, 34), wind=.34, flow=.64, face='strain', lf=(18, -7, 0, 0, -6), rf=(-12, 8, 0, -26, 40)),
         dict(OUT, at=(5, 0, -6), lean=14, twist=-14, look=10, nod=3, rh=(18, 14, 34), lh=(2, -21, 42), swing=(0, 12), flow=.8, face='stern', lf=(13, -7, 0, 0, -6))]


def bare_walk(i):
    """The sword is gone, and he comes with nothing but his fist: it is a lump of ice."""
    d = walk(i)
    s = math.sin(math.tau * (i + .5) / STEPS)
    d['seen'] = {'side': dict(lh=(19 + 3 * s, -15, 41)), 'side-left': dict(rh=(16 - 6 * s, 18, 36))}
    return dict(d, **OUT, rh=(9 - 9 * s, 21.5, 33 + 2 * abs(s)), face='stern')


PUNCH_UP = [dict(OUT, at=(-3, 1, -3), lean=-3, twist=24, look=-22, rh=(-3, 23, 62), lh=(17, -13, 42), swing=(180, 12), flow=.1, face='stern'),
            dict(OUT, at=(-4, 1, 0), lean=-11, twist=30, look=-28, nod=-4, lift=1, rh=(-7, 18, 74), lh=(19, -11, 43), swing=(180, 8), flow=.26, face='strain', rf=(-11, 9, 0, 0, 46))]
PUNCH = [dict(OUT, at=(5, 0, -3), lean=14, twist=0, nod=4, rh=(20, 17, 58), lh=(4, -21, 44), swing=(180, 44), flow=.4, face='strain', lf=(15, -7, 2, 12, -6)),
         dict(OUT, at=(11, 0, -17), lean=50, twist=-12, look=8, nod=16, rh=(29, 9, 6), lh=(-8, -23, 34), swing=(180, 64), wind=.3, flow=.5, face='strain', lf=(17, -8, 0, 0, -8), rf=(-12, 9, 0, -28, 40)),
         dict(OUT, at=(11, 0, -18), lean=52, twist=-12, look=8, nod=18, rh=(29, 9, 5), lh=(-6, -23, 32), swing=(180, 30), wind=.2, flow=.62, face='shut', lf=(17, -8, 0, 0, -8), rf=(-12, 9, 0, -28, 40)),
         dict(OUT, at=(6, 0, -10), lean=30, twist=-4, nod=8, rh=(23, 14, 20), lh=(2, -22, 36), swing=(0, 14), flow=.8, face='stern', lf=(14, -7, 0, 0, -6))]

# and it comes back to him: he has it out of the air, over his head (and what follows is the blow from there)
CATCH = [dict(OUT, at=(-1, 0, 0), lean=-6, twist=10, look=-8, nod=-8, lift=1, rh=(4, 21, 74), lh=(15, -15, 42), flow=.1, face='look'),
         dict(at=(-2, 0, -1), lean=-9, twist=14, look=-10, nod=-4, lift=1, rh=(-1, 18, 73), blade=(150, 38), lh=(16, -14, 42), swing=(180, 12), sweep=[((2, 20, 74), (20, 20)), ((1, 19, 74), (86, 32))], flow=.2, face='strain', seen={'side': dict(blade=(150, 52), sweep=()), 'side-left': dict(blade=(160, 50), sweep=())})]


# ENOUGH LIGHT: the lantern on a long chain, whirled round him. Each of the eight is where his fist is as the lantern goes off that way (0: straight ahead of him, then to his right)
WHIRL_UP = [dict(at=(0, 0, -3), lean=8, twist=-10, look=8, lh=(8, -21, 30), swing=(180, 24), rh=(2, 24, 34), blade=(112, -30), flow=.1, face='stern'),
            dict(at=(0, 0, -5), lean=11, twist=12, look=-10, lh=(16, -14, 34), swing=(20, 46), rh=(-3, 25, 38), blade=(122, -24), flow=.24, flame=1.2, face='stern'),
            dict(at=(0, 0, 0), lean=-2, twist=-12, look=10, nod=-4, lift=1, lh=(0, -20, 68), chain=(-120, 6), rh=(-4, 25, 40), blade=(118, -16), flow=.38, face='strain')]


def whirl(i):
    a = math.radians(45 * i)
    c, s = math.cos(a), math.sin(a)
    return dict(at=(-1.6 * c, -1.6 * s, -2), lean=-2 - 4 * c, tilt=-4 * s, twist=-8 * s, look=6 * s, nod=-2, lift=1, lh=(4 + 6 * c, -16 + 5.5 * s, 73 - 1.5 * c), chain=(45 * i, 3), rh=(-4, 25, 38 + s), blade=(116, -20), flow=i / 8, wind=.3, face='strain',
                seen={'side-left': dict(rh=(-6, 24, 38), blade=(150, -16)), 'side': dict(blade=(150, -18))})


SLAM = [dict(at=(2, 0, 1), lean=-2, twist=-6, nod=-4, lift=1, lh=(6, -15, 75), chain=(0, 74), rh=(-4, 25, 36), blade=(126, -20), flow=.1, face='strain'),
        dict(at=(8, 0, -9), lean=30, twist=16, look=-10, nod=8, lh=(26, -5, 34), chain=(0, -24), rh=(-10, 24, 36), blade=(140, -10), flow=.2, wind=.4, face='strain', lf=(17, -7, 0, 0, -6), rf=(-12, 8, 0, -24, 40)),
        dict(at=(8, 0, -11), lean=33, twist=16, look=-10, nod=10, lh=(26, -6, 28), chain=(0, -26), rh=(-9, 24, 33), blade=(138, -16), flow=.32, wind=.2, face='shut', lf=(17, -7, 0, 0, -6), rf=(-12, 8, 0, -24, 40)),
        dict(at=(3, 0, -5), lean=12, twist=4, nod=4, lh=(15, -17, 35), swing=(180, 34), rh=(3, 23, 31), blade=(116, -34), flow=.5, face='stern', lf=(12, -7, 0, 0, -6))]

# IT'S LATE: he holds the lantern up over himself, and its light goes out into the dark, black
LIGHTS_UP = [dict(at=(0, 0, -4), lean=10, twist=-8, look=6, nod=8, lh=(9, -20, 34), swing=(180, 12), rh=(4, 23, 31), blade=(108, -36), flow=.1, flame=.8, face='shut'),
             dict(at=(0, 0, 0), lean=0, twist=4, nod=-4, lh=(10, -17, 60), swing=(0, 16), rh=(3, 23, 32), blade=(108, -36), flow=.24, flame=1.1, face='look'),
             dict(at=(0, 0, 1), lean=-5, twist=6, look=-4, nod=-10, lift=1, lh=(8, -13, 78), swing=(0, 6), rh=(2, 23, 33), blade=(108, -34), flow=.4, flame=1.3, face='look')]


def lights(i):
    s = math.sin(math.tau * i / 4)
    return dict(at=(0, 0, 1), lean=-6, twist=7, look=-5, nod=-10, lift=1, lh=(8, -13, 78 + (0, 1, 0, -1)[i]), swing=(90, 5 * s), rh=(2, 23, 33), blade=(108, -34), flow=i / 4, flame=(1.36, 1.2, 1.4, 1.24)[i], loose=.5, wind=.2, flare=1.3, face='shut')


HOME = [dict(at=(1, 0, -2), lean=6, twist=0, nod=2, lh=(16, -14, 60), swing=(180, 40), rh=(3, 23, 32), blade=(108, -36), flow=.1, flame=.9, face='stern'),
        dict(at=(1, 0, -6), lean=22, twist=8, look=-6, nod=12, lh=(15, -9, 41), swing=(180, 20), rh=(5, 23, 30), blade=(108, -38), flow=.2, flame=.5, flare=.5, face='strain'),
        dict(at=(0, 0, -7), lean=25, twist=8, look=-6, nod=14, lh=(14, -8, 39), swing=(0, 6), rh=(5, 23, 29), blade=(108, -38), flow=.34, flame=.3, flare=.4, face='shut')]

# his throne: the sword goes into the ground, both hands go behind him; and he tears it out of its steps, and throws it
FREE = dict(stuck=(6, 27), gone=(), hung=True)
TEAR = [dict(FREE, at=(-4, 0, -8), lean=16, nod=4, rh=(-14, 18, 30), lh=(-14, -18, 30), flow=.1, face='stern'), dict(FREE, at=(-3, 0, -12), lean=26, nod=10, rh=(-17, 17, 26), lh=(-17, -17, 26), flow=.26, face='strain'),
        dict(FREE, at=(-1, 0, -11), lean=22, nod=6, rh=(-13, 17, 34), lh=(-13, -17, 34), flow=.42, face='strain')]
HEAVE = [dict(FREE, at=(0, 0, -3), lean=0, nod=-4, rh=(-4, 19, 64), lh=(-4, -19, 64), flow=.1, face='strain'), dict(FREE, at=(-2, 0, 0), lean=-10, nod=-6, lift=1, rh=(-5, 18, 74), lh=(-5, -18, 74), flow=.24, face='strain'),
         dict(FREE, at=(-3, 0, 1), lean=-13, nod=-6, lift=1, rh=(-8, 18, 75), lh=(-8, -18, 75), flow=.4, face='strain')]
HURL = [dict(FREE, at=(4, 0, -4), lean=12, nod=2, rh=(19, 15, 66), lh=(19, -15, 66), wind=.3, flow=.1, face='strain', lf=(15, -7, 2, 10, -6)), dict(FREE, at=(9, 0, -10), lean=32, nod=10, rh=(28, 12, 38), lh=(28, -12, 38), wind=.4, flow=.2, face='strain', lf=(18, -7, 0, 0, -6), rf=(-12, 8, 0, -26, 40)),
        dict(FREE, at=(8, 0, -10), lean=33, nod=10, rh=(25, 13, 30), lh=(25, -13, 30), wind=.2, flow=.34, face='shut', lf=(18, -7, 0, 0, -6), rf=(-12, 8, 0, -26, 40)), dict(FREE, at=(3, 0, -4), lean=12, nod=4, rh=(13, 20, 32), lh=(13, -20, 32), flow=.6, face='stern')]


# a blow that he feels: it throws him back, and he catches himself
def reel(i):
    return (dict(at=(-4, 0, -2), lean=-10, twist=20, look=-14, nod=-14, rh=(2, 27, 50), blade=(94, 36), lh=(13, -21, 38), swing=(0, 44), wind=0, flow=.1, loose=.5, face='shut'),
            dict(at=(-9, 0, -4), lean=-15, twist=28, look=-20, nod=-14, rh=(-7, 27, 52), blade=(118, 30), lh=(11, -23, 40), swing=(0, 30), rf=(-18, 9, 0, 0, 42), lf=(2, -7, 2, 16, -8), wind=0, flow=.22, loose=.6, face='strain'),
            dict(at=(-9, 0, -8), lean=8, twist=18, look=-12, nod=8, rh=(-5, 26, 38), blade=(112, 0), lh=(9, -21, 40), swing=(180, 12), rf=(-18, 9, 0, 0, 42), lf=(0, -7, 0, 0, -8), flow=.38, face='shut'),
            dict(at=(-5, 0, -7), lean=17, twist=6, look=-4, nod=8, rh=(4, 24, 31), blade=(108, -30), lh=(9, -20, 37), rf=(-13, 9, 0, 0, 40), lf=(3, -7, 0, 0, -8), flow=.54, face='stern'))[i]


# his armour breaks: it bows him, and then it throws his arms wide
BREAK = [dict(at=(0, 0, -9), lean=30, nod=16, rh=(8, 20, 32), blade=(108, -34), lh=(12, -17, 36), flow=.1, face='strain', halo=.6, flare=1.5), dict(at=(0, 0, -13), lean=40, nod=22, rh=(12, 18, 28), blade=(108, -32), lh=(15, -14, 33), flow=.24, face='shut', halo=.35, flare=1.8),
         dict(at=(0, 0, 1), lean=-14, nod=-18, lift=1, rh=(-4, 32, 52), blade=(96, 24), lh=(-4, -32, 52), swing=(-90, 46), flow=.4, old=True, gold=True, loose=1, face='strain'),
         dict(at=(0, 0, 0), lean=-9, nod=-14, rh=(-3, 31, 46), blade=(98, 8), lh=(-3, -31, 47), swing=(-90, 20), flow=.54, old=True, gold=True, loose=.9, face='look')]

# NO MORE MORNINGS: low, the sword at his left hip, his hand on it; and then one doesn't see him any more. When one does, all is done, and he puts it away
NET_UP = [dict(at=(-1, 0, -8), lean=20, twist=-16, look=14, nod=4, rh=(15, -4, 31), blade=(-146, -16), lh=(8, -19, 32), hung=True, flow=.1, face='stern', seen={'side': dict(blade=(-168, -14))}),
          dict(at=(-3, 0, -13), lean=29, twist=-30, look=28, nod=6, rh=(13, -8, 25), blade=(-152, -8), lh=(7, -16, 27), hung=True, rf=(-17, 9, 0, -20, 40), lf=(13, -8, 0, 0, -10), flow=.26, face='stern', seen={'side': dict(blade=(-172, -6))}),
          dict(at=(-4, 0, -14), lean=31, twist=-34, look=32, nod=6, rh=(12, -9, 24), blade=(-154, -6), lh=(6, -16, 26), hung=True, rf=(-18, 9, 0, -22, 40), lf=(13, -8, 0, 0, -10), flow=.42, face='strain', seen={'side': dict(blade=(-174, -4))})]
NET = [dict(at=(8, 0, -10), lean=26, twist=10, nod=6, rh=(22, 20, 40), blade=(40, 10), lh=(-4, -21, 34), hung=True, wind=.8, dip=16, sweep=[((13, -9, 30), (-140, -6)), ((22, 4, 36), (-40, 4))], flow=.5, face='strain', lf=(18, -7, 0, 0, -6), rf=(-16, 8, 0, -28, 38)),
       dict(at=(9, 0, -9), lean=20, twist=34, look=-28, nod=4, rh=(3, 27, 46), blade=(112, 24), lh=(-6, -21, 34), hung=True, wind=.8, dip=16, sweep=[((22, 16, 38), (34, 6)), ((14, 26, 42), (78, 14))], flow=.6, face='strain', lf=(18, -7, 0, 0, -6), rf=(-16, 8, 0, -28, 38))]
SHEATH = [dict(at=(0, 0, -6), lean=8, nod=10, twist=-6, look=4, rh=(16, 6, 50), blade=(-90, 6), lh=(8, -17, 44), hung=True, flow=.1, face='shut'), dict(at=(0, 0, -8), lean=13, nod=14, twist=-14, look=10, rh=(17, 2, 42), blade=(-110, -10), lh=(6, -18, 37), hung=True, flow=.3, face='shut'),
          dict(at=(0, 0, -10), lean=18, nod=16, twist=-20, look=16, rh=(15, -3, 34), blade=(-132, -18), lh=(5, -18, 32), hung=True, flow=.5, face='shut'), dict(at=(0, 0, -11), lean=20, nod=18, twist=-24, look=20, rh=(13, -7, 30), blade=(-146, -20), lh=(5, -18, 30), hung=True, flow=.7, face='shut')]

# I'LL CARRY IT: his sword stands in the ground, and he reaches up to the sun with both hands, and pulls it down
CALL_UP = [dict(at=(1, 0, -6), lean=20, nod=8, rh=(17, 20, 44), blade=(20, -82), lh=(8, -20, 36), hung=True, flow=.1, face='stern'), dict(FREE, at=(0, 0, -5), lean=10, nod=0, rh=(10, 24, 42), lh=(10, -24, 42), flow=.24, face='look'),
           dict(FREE, at=(0, 0, 0), lean=-10, nod=-16, lift=1, rh=(4, 24, 74), lh=(4, -24, 74), flow=.4, loose=.6, face='look')]


def call(i):
    s = math.sin(math.tau * i / 4)
    return dict(FREE, at=(0, 0, 1), lean=-12, nod=-18, lift=1, rh=(3 + s, 25 + s, 76 + (0, 1, 0, -1)[i]), lh=(3 + s, -25 - s, 76 + (0, 1, 0, -1)[i]), flow=i / 4, loose=1, wind=.2, gold=False, face='strain')


BRING = [dict(FREE, at=(1, 0, 0), lean=-4, nod=-8, lift=1, rh=(10, 21, 78), lh=(10, -21, 78), flow=.1, loose=.9, face='strain'), dict(FREE, at=(6, 0, -9), lean=30, nod=10, rh=(27, 16, 40), lh=(27, -16, 40), wind=.4, flow=.2, loose=.8, face='strain', lf=(16, -7, 0, 0, -6), rf=(-12, 8, 0, -24, 40)),
         dict(FREE, at=(6, 0, -13), lean=40, nod=16, rh=(26, 17, 24), lh=(26, -17, 24), wind=.2, flow=.34, loose=.6, face='shut', lf=(16, -7, 0, 0, -6), rf=(-12, 8, 0, -24, 40)), dict(FREE, at=(2, 0, -6), lean=18, nod=8, rh=(14, 20, 30), lh=(14, -20, 30), flow=.6, face='tired')]

# he can't any more: down on his knee, both hands on the sword, as a porter on his stick (seen from the front alone: things.py, 'end')
KNEE = dict(knee=True, rf=(-19, 9, 2, -62, 16), lf=(11, -9, 0, 0, -12), rh=(17, 13, 42), blade=(14, -84), into=True, hung=True, lh=(17, 6, 46))


def kneel(i):
    if i < 2:
        return (dict(KNEE, at=(-3, 0, -12), lean=20, nod=10, rf=(-17, 9, 0, -36, 24), flow=.1, loose=.6, face='strain'), dict(KNEE, at=(-3, 0, -20), lean=32, nod=24, flow=.25, loose=.4, face='shut'))[i]
    b = (0, 1, 1, 0)[i - 2]
    return dict(KNEE, at=(-3, 0, -19), lean=(30, 28, 27, 29)[i - 2], nod=(22, 18, 17, 20)[i - 2], lift=b, flow=.4 + i / 8, face='shut' if i in (2, 5) else 'tired')


def seq(ps):
    return ps.__getitem__


# the action: how it is made, its drawings, how long each is up (in twelfths of a second), whether it goes round, what it follows
BOTH = {'idle': (idle, 8, 2, True, None), 'walk': (walk, STEPS, 1, True, None), 'run': (run, PACES, 1, True, None), 'cut_windup': (seq(CUT_UP), 2, 2, False, 'idle'), 'cut': (seq(CUT), 4, 1, False, 'cut_windup'), 'back_windup': (seq(BACK_UP), 1, 2, False, 'cut'),
        'back': (seq(BACK), 4, 1, False, 'back_windup'), 'fall_windup': (seq(FALL_UP), 2, 2, False, 'back'), 'fall': (seq(FALL), 4, 1, False, 'fall_windup'), 'dawn_windup': (seq(DAWN_UP), 3, 2, False, 'idle'), 'dawn': (seq(DAWN), 6, 1, False, 'dawn_windup'),
        'reel': (reel, 4, 1, False, 'idle')}
FULL = {'throw_windup': (seq(THROW_UP), 3, 2, False, 'idle'), 'throw': (seq(THROW), 4, 1, False, 'throw_windup'), 'e_walk': (bare_walk, STEPS, 1, True, None), 'punch_windup': (seq(PUNCH_UP), 2, 2, False, 'e_walk'), 'punch': (seq(PUNCH), 4, 1, False, 'punch_windup'),
        'catch': (seq(CATCH), 2, 2, False, 'e_walk'), 'whirl_windup': (seq(WHIRL_UP), 3, 2, False, 'idle'), 'whirl': (whirl, 8, 1, True, None), 'slam': (seq(SLAM), 4, 1, False, 'whirl'), 'lights_windup': (seq(LIGHTS_UP), 3, 2, False, 'idle'), 'lights': (lights, 4, 1, True, None),
        'home': (seq(HOME), 3, 2, False, 'lights'), 'tear': (seq(TEAR), 3, 2, False, 'idle'), 'heave': (seq(HEAVE), 3, 2, False, 'tear'), 'hurl': (seq(HURL), 4, 1, False, 'heave'), 'break': (seq(BREAK), 4, 2, False, 'idle')}
LAST = {'net_windup': (seq(NET_UP), 3, 2, False, 'b_idle'), 'net': (seq(NET), 2, 1, False, 'net_windup'), 'sheath': (seq(SHEATH), 4, 2, False, 'net'), 'call_windup': (seq(CALL_UP), 3, 2, False, 'b_idle'), 'call': (call, 4, 1, True, None), 'bring': (seq(BRING), 4, 1, False, 'call')}


def open_(make, n, beat):
    """The same with his armour broken open. The light in him is violet, and then for a moment it is gold."""
    def made(i):
        d = make(i)
        return dict(d, old=True, loose=max(.45, d.get('loose', 0)), wind=max(.2, d.get('wind', 0)), gold=(i + beat) % 5 in (2, 3))
    return made


ACTIONS = {**BOTH, **FULL, **{f'b_{a}': (open_(m, n, k), n, b, loop, after and f'b_{after}') for k, (a, (m, n, b, loop, after)) in enumerate(BOTH.items())}, **{a: (open_(m, n, k), n, b, loop, after) for k, (a, (m, n, b, loop, after)) in enumerate(LAST.items())}}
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
