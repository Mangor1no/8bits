"""The Hollow Keeper's animations, as poses of his skeleton: one set of poses drives all eight views.

Timed at 12 drawings a second: a build-up is drawn on twos, a strike on ones. He is the same swordsman as in Chapter 12, and the left foot is still forward in all he does. But now he carries the Night, and
it is too much for him. So the load leads and he follows: it sinks before he heaves it, it swings on after his cut, and whatever he does, he comes back under it. His sword he drags.

Plan before drawing: `python3 -m handdrawn.hollowkeeper --plan` draws every action as its shapes and the paths they travel.
"""
import math

from .skeleton import DRAGS, Pose

FPS = 12
WALK_SPEED, STEPS = 60.0, 10                        # px a second: how fast a planted foot goes back under him; and the drawings of his walk
RUN_SPEED, PACES = 216.0, 6                         # and as it takes him with it


def idle(i):
    """A long breath under it: he comes up a little, and it presses him down again. It tips a little later than he does."""
    s, late = math.sin(math.tau * i / 8), math.sin(math.tau * (i - 1.2) / 8)
    return dict(rests=True, trail=True, lift=(0, 0, 1, 1, 1, 0, 0, -1)[i], rise=(0, 0, 0, -1, 0, 0, 1, 0)[i], hang=(0, 0, 0, -1, 0, 0, 0, 1)[i], load=(0, 0, (0, 0, 0, 0, 0, 1, 0, 0)[i], .8 * late, 1.6 * late, 0), swing=(90, 5 * s), flow=i / 8,
                flame=(1, .94, 1, 1.05, .96, 1.04, .98, 1.04)[i], face='shut' if i == 6 else 'tired')


def _step(side, u):
    """A foot, u of the way round from where it comes down: on the ground it goes back under him, then he drags it forward again, hardly off the ground."""
    duty, whole = .62, WALK_SPEED * STEPS / FPS
    if u < duty:
        k = u / duty
        return whole * duty * (.5 - k) + 2, side * 6.8, 0, 10 * (1 - 5 * k) if k < .2 else -26 * max(0, (k - .7) / .3), 14 if side > 0 else -6
    w = (u - duty) / (1 - duty)
    return -whole * duty / 2 + whole * duty * (w * w * (3 - 2 * w)) + 2, side * 7, 3.4 * math.sin(math.pi * w) ** .8, -30 * (1 - w) ** 1.5 + 10 * w, 14 if side > 0 else -6


def walk(i):
    s, h = math.sin(math.tau * (i + .5) / STEPS), i % 5
    late = math.sin(math.tau * (i - 1) / STEPS)
    return dict(trail=True, at=(2, 1.6 * s, (-6, -8, -6, -4, -4)[h]), lean=(30, 32, 30, 27, 28)[h], rise=(0, 0, 1, 0, -1)[h], twist=6 * s, look=-6 * s, tilt=2.4 * s, load=(0, 0, (0, -1, 0, 1, 1)[h], (1, 3, 1, -1, 0)[h], 3.6 * late, 0),
                rf=_step(1, i / STEPS), lf=_step(-1, (i + STEPS // 2) / STEPS % 1), rh=(-3 - 2 * s, 22, 27 + (0, -1, 0, 1, 1)[h]), blade=(DRAGS + 2 * s, -33), swing=(0 if s < 0 else 180, 16 * abs(s)), flow=i / STEPS, wind=.3, flame=1 + .05 * s)


# It takes him with it: the load goes ahead, and he runs so as not to fall under it. He can't stop, and the point of his sword tears the ground open behind him
def _pace(side, u):
    """A foot of his run: it comes down far ahead, it is thrown back under him, and the knee comes up high."""
    duty, whole = .4, RUN_SPEED * PACES / FPS
    if u < duty:
        k = u / duty
        return whole * duty * (.56 - k) + 4, side * 6.4, 0, 14 * (1 - 4 * k) if k < .25 else -34 * max(0, (k - .5) / .5), 10 if side > 0 else -6
    w = (u - duty) / (1 - duty)
    return whole * duty * (-.44 + w * w * (3 - 2 * w)) + 4, side * 6.6, 13 * math.sin(math.pi * w) ** .7, -52 * (1 - w) + 16 * w, 10 if side > 0 else -6


def run(i):
    s, h = math.sin(math.tau * (i + .5) / PACES), i % 3
    late = math.sin(math.tau * (i - 1) / PACES)
    return dict(trail=True, at=(7, 1.2 * s, (-9, -10, -5)[h]), lean=(46, 48, 43)[h], nod=4, rise=(0, -1, 1)[h], twist=9 * s, look=-9 * s, tilt=3 * s, load=(5, 0, (2, -1, 4)[h], (6, 10, 3)[h], 5 * late, 0), apart=(.1, .02, .16)[h],
                rf=_pace(1, i / PACES), lf=_pace(-1, (i + PACES // 2) / PACES % 1), rh=(-7 - 3 * s, 22, (25, 24, 27)[h]), blade=(DRAGS + 14 + 3 * s, -33), swing=(180, 46 + 10 * s), flow=i / PACES, wind=.85, flame=1 + .1 * s, face='strain')


# and there he has it under him again
BRAKE = [dict(trail=True, at=(-5, 0, -9), lean=13, nod=6, load=(6, 0, 3, 9, 2, 0), apart=.3, rf=(-6, 9.6, 0, 0, 40), lf=(19, -7.6, 0, 16, -6), rh=(-2, 24, 28), blade=(DRAGS + 6, -33), swing=(0, 52), flow=.1, wind=.5, face='strain'),
         dict(trail=True, at=(-2, 0, -12), lean=34, nod=11, load=(1, 0, -2, 5, -2, 0), apart=.08, rf=(-8, 9.6, 0, 0, 42), lf=(13, -8, 0, 0, -8), swing=(180, 26), flow=.3, wind=.2, face='shut')]


# he shifts the load: down under it, up with all he has, and it comes down on him again; what was loose flies off
SHRUG_UP = [dict(trail=True, at=(0, 0, -7), lean=27, nod=4, load=(0, 0, -1, 2, -2, 0), flow=.1), dict(trail=True, at=(-1, 0, -11), lean=32, nod=9, hang=-2, load=(0, 0, -1, 4, -5, 0), swing=(180, 6), flow=.25, face='strain'),
            dict(trail=True, at=(-1, 0, -13), lean=34, nod=12, hang=-2, load=(0, 0, -2, 5, -7, 0), swing=(180, 9), flow=.4, face='strain')]
SHRUG = [dict(trail=True, at=(1, 0, -1), lean=17, nod=0, lift=1, load=(0, 0, 3, -5, 4, 0), apart=.22, swing=(0, 26), rh=(-2, 25, 32), blade=(120, -22), flow=.5, face='strain'),
         dict(trail=True, at=(2, 0, 1), lean=12, nod=-6, lift=1, load=(1, 0, 6, -9, 8, 0), apart=.62, swing=(0, 38), rh=(-4, 27, 35), blade=(124, -14), flow=.6, face='strain'),
         dict(trail=True, at=(2, 0, -3), lean=18, nod=0, load=(1, 0, 6, -4, 5, 0), apart=.4, swing=(0, 20), rh=(-2, 26, 31), blade=(120, -24), flow=.7, face='strain'),
         dict(trail=True, at=(1, 0, -11), lean=33, nod=13, load=(0, 0, -2, 5, -3, 0), swing=(180, 24), flow=.8, face='shut'),
         dict(trail=True, at=(0, 0, -7), lean=27, nod=6, load=(0, 0, 0, 1, 1, 0), swing=(180, 8), flow=.92, face='tired')]

# the Flare Slash, that isn't gold any more: from far behind him, once round, one-handed
# he draws back: from some sides his sword would vanish behind him, or point at us and be a stump, so there he holds it further out
DRAWN = {'down': dict(blade=(104, 8)), 'up': dict(blade=(116, 2)), 'up-side': dict(blade=(98, 4)), 'down-side-left': dict(rh=(-1, 27, 40), blade=(92, 22))}
SWING = {**DRAWN, 'down': dict(rh=(-10, 25, 40), blade=(108, 24)), 'up': dict(blade=(112, 14)), 'up-side': dict(rh=(-9, 25, 39), blade=(88, 18)), 'down-side-left': dict(rh=(-3, 28, 45), blade=(96, 44))}
CUT_UP = [dict(at=(-1, 1, -5), lean=22, twist=12, look=-10, rh=(-4, 24, 33), blade=(134, -18), load=(0, 0, 0, 0, 2, 4), flow=.1, seen=DRAWN),
          dict(at=(-4, 2, -8), lean=19, twist=28, look=-26, nod=4, rh=(-13, 22, 36), blade=(158, 4), load=(0, 0, -1, 0, 4, 9), swing=(180, 10), flow=.24, seen=SWING, face='strain'),
          dict(at=(-5, 2, -9), lean=17, twist=34, look=-32, nod=4, rh=(-16, 20, 38), blade=(166, 12), load=(0, 0, -1, 0, 5, 11), flow=.38, seen=SWING, face='strain')]
CUT = [dict(at=(3, 0, -8), lean=26, twist=4, rh=(6, 26, 37), blade=(74, 2), load=(0, 0, 1, 2, -2, -9), swing=(150, 44), dip=12, sweep=[((-14, 23, 38), (150, 12)), ((-4, 27, 38), (112, 7))], wind=.4, flow=.46, face='strain'),
       dict(at=(6, -1, -10), lean=32, twist=-22, look=16, nod=8, rh=(20, 12, 33), blade=(4, -3), load=(0, 0, 1, 3, -5, -12), swing=(170, 56), dip=12, sweep=[((6, 26, 37), (80, 3)), ((16, 20, 35), (42, 0))], wind=.4, flow=.54, face='strain'),
       dict(at=(6, -2, -10), lean=31, twist=-34, look=26, nod=8, rh=(17, -2, 33), blade=(-52, -3), load=(0, 0, 0, 2, -6, -4), swing=(180, 44), dip=12, sweep=[((21, 13, 33), (10, -2)), ((22, 4, 33), (-24, -3))], wind=.36, flow=.62, face='strain'),
       dict(at=(6, -2, -9), lean=27, twist=-36, look=28, nod=6, rh=(14, -8, 36), blade=(-90, 4), load=(0, 0, 0, 1, -3, 8), swing=(180, 20), dip=8, sweep=[((18, -4, 34), (-58, -1))], flow=.72, seen={'side': dict(blade=(-24, -16), dip=0, rh=(20, 2, 31), sweep=[((24, 14, 34), (40, -6)), ((23, 8, 32), (6, -12))]), 'up-side': dict(blade=(-138, 6))}),
       dict(at=(2, 0, -6), lean=25, twist=-14, look=10, nod=4, rh=(17, 10, 31), blade=(20, -34), load=(0, 0, 0, 0, 1, 5), swing=(0, 14), flow=.86)]
# and back again, before one has thought that it is over: his arm lies across his breast, and it comes from the other side
BACK = [dict(at=(4, -2, -10), lean=28, twist=-40, look=30, nod=8, rh=(9, -12, 37), blade=(-126, 10), load=(0, 0, 0, 1, -5, 10), swing=(180, 30), flow=.1, wind=.2, face='strain', seen={'side': dict(rh=(14, -4, 37), blade=(-160, 14)), 'up-side': dict(blade=(-146, 8))}),
        dict(at=(7, 0, -11), lean=33, twist=-8, look=4, nod=8, rh=(22, 9, 34), blade=(-14, -3), load=(0, 0, 1, 3, 4, 8), swing=(180, 54), dip=12, sweep=[((13, -9, 36), (-96, 4)), ((19, 1, 35), (-54, 0))], wind=.4, flow=.22, face='strain'),
        dict(at=(6, 2, -10), lean=30, twist=18, look=-14, nod=8, rh=(13, 24, 35), blade=(66, -2), load=(0, 0, 0, 2, 5, -2), swing=(0, 46), dip=12, sweep=[((22, 9, 34), (-14, -3)), ((19, 18, 34), (28, -2))], wind=.36, flow=.32, face='strain'),
        dict(at=(3, 3, -8), lean=23, twist=33, look=-29, nod=5, rh=(-3, 25, 36), blade=(126, 6), load=(0, 0, 0, 0, 3, -8), swing=(0, 26), dip=8, sweep=[((13, 24, 35), (66, -2)), ((6, 26, 36), (98, 3))], flow=.42, face='strain')]
# and a third one, from over his head: all that weighs on him comes down with it
CHOP_UP = [dict(at=(0, 1, -5), lean=14, twist=16, look=-10, nod=2, lift=1, rh=(4, 23, 57), blade=(150, 52), load=(0, 0, 1, -4, 4, 2), swing=(180, 12), flow=.5, face='strain'),
           dict(at=(-2, 1, -1), lean=4, twist=18, look=-12, nod=-2, lift=1, rh=(5, 21, 66), blade=(28, 84), load=(-1, 0, 3, -8, 5, 3), apart=.14, swing=(180, 20), flow=.62, face='strain')]
# (straight from the front and from behind one would see the way of it from its edge, as a line: there it comes down a little aslant)
ASLANT = [{'down': dict(rh=(18, 22, 54), blade=(58, 34), sweep=[((6, 20, 66), (-110, 66)), ((13, 21, 63), (74, 82))]), 'up': dict(rh=(18, 24, 54), blade=(64, 30), sweep=[((6, 20, 66), (-100, 66)), ((13, 22, 62), (70, 78))])},
          {'down': dict(rh=(27, 16, 21), blade=(38, -31), sweep=[((18, 22, 54), (62, 34)), ((25, 19, 38), (48, 4))]), 'up': dict(rh=(24, 25, 22), blade=(62, -31), sweep=[((18, 24, 54), (78, 34)), ((22, 25, 38), (70, 4))]), 'up-side-left': dict(rh=(31, 6, 23), blade=(-34, -31), sweep=[((22, 14, 53), (-20, 30)), ((28, 10, 38), (-28, 4))])},
          {'down': dict(rh=(27, 16, 19), blade=(38, -29)), 'up': dict(rh=(24, 25, 20), blade=(62, -29)), 'up-side-left': dict(rh=(31, 6, 21), blade=(-34, -29))},
          {'down': dict(blade=(44, -30)), 'up': dict(rh=(14, 22, 28), blade=(84, -30)), 'up-side-left': dict(rh=(24, 8, 30), blade=(-30, -30))}]
CHOP = [dict(at=(4, 0, -6), lean=22, twist=4, nod=6, rh=(21, 18, 55), blade=(6, 30), load=(1, 0, 4, -2, 0, 0), swing=(180, 34), sweep=[((8, 21, 66), (150, 74)), ((15, 20, 63), (14, 72))], wind=.3, flow=.7, face='strain', seen=ASLANT[0]),
        dict(at=(8, -1, -14), lean=41, twist=-6, nod=16, rh=(24, 12, 21), blade=(4, -31), into=True, heap=(1.3, 1), load=(2, 0, 0, 9, -2, 0), apart=.3, swing=(180, 50), sweep=[((18, 17, 53), (6, 28)), ((23, 14, 38), (5, 2))], wind=.4, flow=.78, face='strain', seen=ASLANT[1]),
        dict(at=(8, -1, -15), lean=43, twist=-6, nod=18, rh=(24, 12, 19), blade=(4, -29), into=True, heap=(1.3, .5), load=(1, 0, -2, 8, -2, 0), apart=.1, swing=(180, 22), flow=.86, face='shut', seen=ASLANT[2]),
        dict(at=(3, 0, -9), lean=29, twist=-2, nod=9, rh=(17, 16, 28), blade=(24, -30), load=(0, 0, 0, 3, 0, 0), swing=(0, 14), flow=.94, face='tired', seen=ASLANT[3])]

# the Hollow Gate: the sword high in his fist, point down, and into the dark at his feet with all that weighs on him
STAB_UP = [dict(at=(0, 0, -5), lean=21, twist=8, look=-6, rh=(12, 21, 41), blade=(30, -60), flow=.1), dict(at=(-1, 0, -2), lean=13, twist=12, look=-8, nod=6, lift=1, rh=(16, 18, 60), blade=(8, -82), load=(0, 0, 0, -4, 3, 0), flow=.25, face='strain'),
           dict(at=(-1, 0, -1), lean=10, twist=13, look=-9, nod=8, lift=1, rh=(15, 17, 64), blade=(8, -84), load=(0, 0, 0, -6, 4, 0), flow=.4, face='strain')]
STAB = [dict(at=(2, 0, -6), lean=24, twist=2, nod=12, rh=(20, 15, 48), blade=(8, -85), thrust=.8, load=(0, 0, 3, 2, 0, 0), swing=(180, 26), flow=.48, face='strain'),
        dict(at=(5, 0, -11), lean=35, twist=-6, nod=16, rh=(22, 14, 33), blade=(8, -85), into=True, heap=(1.2, .8), load=(0, 0, 1, 7, -3, 0), swing=(180, 38), flow=.56, face='strain'),
        dict(at=(5, 0, -12), lean=36, twist=-6, nod=18, rh=(22, 14, 31), blade=(8, -85), into=True, heap=(1.2, .36), load=(0, 0, -1, 8, -2, 0), swing=(180, 12), flow=.66, face='shut'),
        dict(at=(5, 0, -11), lean=34, twist=-6, nod=15, rh=(22, 14, 32), blade=(8, -85), into=True, load=(0, 0, 0, 6, -1, 0), flow=.8, face='shut')]


# a piece of it given back to him: it throws him, and the load goes on without him
def reel(i):
    return (dict(trail=True, at=(-4, 0, -4), lean=8, nod=-10, eye='wide', load=(-2, 0, 2, -8, -6, 0), apart=.2, rh=(-2, 27, 34), blade=(124, -12), swing=(0, 44), wind=0, flow=.1, face='shut'),
            dict(trail=True, at=(-8, 0, -6), lean=4, nod=-12, eye='wide', load=(-3, 0, 3, -13, -9, 0), apart=.34, rh=(-8, 27, 35), blade=(130, -8), swing=(0, 30), rf=(-17, 10, 0, 0, 44), lf=(4, -8.6, 2, 16, -10), wind=0, flow=.22, face='shut'),
            dict(trail=True, at=(-8, 0, -11), lean=22, nod=8, load=(-1, 0, 0, -2, -4, 0), rh=(-9, 25, 29), blade=(124, -28), swing=(180, 12), rf=(-17, 10, 0, 0, 44), lf=(2, -8.6, 0, 0, -10), flow=.38, face='strain'),
            dict(trail=True, at=(-4, 0, -9), lean=30, nod=10, load=(0, 0, -1, 3, 1, 0), rf=(-13, 9.6, 0, 0, 44), lf=(5, -8.6, 0, 0, -10), flow=.54, face='shut'))[i]


# two of them, and his knee gives way: he hangs on his sword, as a porter on his stick
KNEE = dict(knee=True, rf=(-20, 9, 2, -62, 16), lf=(11, -9, 0, 0, -12), rh=(18, 17, 40.6), blade=(20, -84), into=True)


def kneel(i):
    if i < 2:
        return (dict(KNEE, at=(-3, 0, -12), lean=30, nod=16, load=(0, 0, 2, 4, 3, 0), rf=(-17, 9, 0, -36, 24), swing=(0, 24), flow=.1, eye='wide', face='strain'), dict(KNEE, at=(-3, 0, -20), lean=40, nod=30, load=(0, 0, -2, 8, -2, 0), apart=.12, swing=(180, 20), flow=.25, eye='dim', face='shut'))[i]
    b = (0, 1, 1, 0)[i - 2]
    return dict(KNEE, at=(-3, 0, -19), lean=(38, 36, 35, 37)[i - 2], nod=(26, 22, 20, 24)[i - 2], lift=b, load=(0, 0, 0, 5, (0, 1.5, 0, -1.5)[i - 2], 0), swing=(90, 4 * (i - 3.5)), flow=.4 + i / 8, eye='dim', face='shut' if i in (2, 5) else 'tired')


# one stroke of dawn: his helm goes in two, and there is a man under it
SPLIT = [dict(trail=True, at=(-4, 0, -5), lean=8, nod=-16, eye='wide', crack=.5, load=(-1, 0, 1, -8, 0, 0), rh=(-2, 27, 34), blade=(124, -12), wind=0, flow=.1), dict(trail=True, at=(-6, 0, -6), lean=5, nod=-20, eye='wide', crack=1, load=(-2, 0, 2, -11, 0, 0), rh=(-5, 27, 34), blade=(126, -12), wind=0, flow=.2),
         dict(trail=True, at=(-6, 0, -7), lean=10, nod=-14, bare=True, face='shut', halves=(2.4, 0, 6), load=(-1, 0, 1, -7, 0, 0), rh=(-4, 26, 32), blade=(124, -18), flow=.3), dict(trail=True, at=(-4, 0, -8), lean=20, nod=2, bare=True, face='shut', halves=(8, 6, 24), load=(0, 0, 0, -2, 0, 0), flow=.4),
         dict(trail=True, at=(-2, 0, -9), lean=28, nod=20, bare=True, face='shut', halves=(12, 27, 56), load=(0, 0, 0, 3, 0, 0), flow=.5), dict(trail=True, at=(-1, 0, -9), lean=30, nod=28, bare=True, face='shut', flow=.64),
         dict(trail=True, at=(0, 0, -6), lean=26, nod=12, bare=True, face='tired', flow=.8), dict(trail=True, at=(0, 0, -4), lean=22, nod=-2, bare=True, face='look', flow=.95)]

# Carry This: he lets go of his sword, and takes the whole Night in both hands, over his head; and he can't hold it
STICK = 18.0, 24.0
LIFT_UP = [dict(at=(1, 0, -7), lean=29, nod=10, rh=(18, 24, 41), blade=(20, -84), into=True, flow=.1, face='tired'), dict(at=(0, 0, -10), lean=30, nod=12, stuck=STICK, both=True, load=(0, 0, 0, 1, 0, 0), flow=.25, face='strain'),
           dict(at=(0, 0, -14), lean=31, nod=14, stuck=STICK, both=True, load=(0, 0, -1, 2, 0, 0), flow=.4, face='strain'), dict(at=(0, 0, -15), lean=31, nod=14, stuck=STICK, both=True, load=(0, 0, 0, 3, 0, 0), flow=.55, face='strain')]


def lift(i):
    if i < 2:
        return (dict(at=(0, 0, -8), lean=14, nod=2, stuck=STICK, both=True, load=(4, 0, 6, -4, 0, 0), flow=.64, face='strain'), dict(at=(0, 0, -1), lean=2, nod=-6, stuck=STICK, both=True, load=(7, 0, 13, -3, 0, 0), apart=.1, flow=.74, face='strain'))[i]
    return dict(at=(0, 0, 0), lean=0, nod=-8, lift=1, stuck=STICK, both=True, load=(8, 0, 14 + (i == 3), 0, (2, -2)[i - 2], 0), apart=(.16, .22)[i - 2], flow=.84 + .1 * (i - 2), face='strain')


FELL = [dict(at=(1, 0, -5), lean=12, nod=2, stuck=STICK, both=True, load=(5, 0, 9, 4, 0, 0), apart=.1, flow=0, face='strain'), dict(KNEE, rh=None, at=(-1, 0, -18), lean=38, nod=26, stuck=STICK, both=True, load=(0, 0, -2, 8, 0, 0), swing=(180, 40), flow=.1, face='shut'),
        dict(KNEE, rh=None, at=(-2, 0, -21), lean=43, nod=34, stuck=STICK, both=True, load=(0, 0, -2, 10, 3, 0), apart=.3, swing=(180, 24), flow=.2, face='shut'), dict(KNEE, rh=None, at=(-2, 0, -20), lean=41, nod=32, stuck=STICK, both=True, load=(0, 0, 0, 7, -2, 0), apart=.12, flow=.34, face='shut'),
        dict(KNEE, rh=None, at=(-3, 0, -19), lean=39, nod=28, stuck=STICK, both=True, load=(0, 0, 0, 5, 0, 0), flow=.48, face='shut')]

# "I couldn't." It breaks, and there is nothing on him any more
BURST = [dict(at=(0, 0, -10), lean=27, nod=4, stuck=STICK, both=True, load=(2, 0, 3, 0, 0, 0), apart=.5, flow=.1, face='strain'), dict(at=(0, 0, -5), lean=16, nod=-4, stuck=STICK, both=True, load=(3, 0, 9, -3, 0, 0), apart=1.3, flow=.2, face='look'),
         dict(at=(0, 0, -2), lean=9, nod=-8, stuck=STICK, load=None, rh=(5, 27, 47), lh=(5, -27, 47), hung=True, flow=.34, face='look'), dict(at=(0, 0, -1), lean=7, nod=8, stuck=STICK, load=None, rh=(8, 22, 27), lh=(8, -22, 27), flow=.5, face='tired')]

# the black lantern: he takes it from his belt, he lifts it, and with one swing of it the stars are out
LAMP_UP = [dict(at=(0, 0, -1), lean=9, nod=14, stuck=STICK, load=None, rh=(6, 22, 27), lh=(9, -20, 29), flow=.6, face='tired'), dict(at=(0, 0, 0), lean=4, nod=6, stuck=STICK, load=None, rh=(5, 22, 28), lh=(14, -18, 44), hung='left', swing=(0, 12), flow=.72, face='gentle'),
           dict(at=(0, 0, 1), lean=0, nod=0, twist=6, look=-4, stuck=STICK, load=None, rh=(3, 22, 29), lh=(10, -15, 64), hung='left', swing=(0, 8), flame=1.2, flow=.84, face='gentle'),
           dict(at=(0, 0, 1), lean=-3, nod=0, twist=8, look=-6, lift=1, stuck=STICK, load=None, rh=(2, 22, 30), lh=(8, -13, 74), hung='left', flame=1.3, flow=.96, face='shut')]
LAMP = [dict(at=(2, 0, -2), lean=6, twist=-6, nod=4, stuck=STICK, load=None, rh=(0, 23, 30), lh=(20, -12, 60), hung='left', swing=(10, 74), flame=1.1, flow=.02, wind=.3, face='shut'),
        dict(at=(4, 0, -5), lean=14, twist=16, look=-8, nod=6, stuck=STICK, load=None, rh=(-4, 23, 31), lh=(23, 1, 44), hung='left', swing=(70, 82), flame=.7, flow=.1, wind=.4, face='shut'),
        dict(at=(4, 0, -5), lean=13, twist=22, look=-14, nod=8, stuck=STICK, load=None, rh=(-5, 22, 31), lh=(18, 5, 42), hung='left', swing=(100, 52), flame=.34, flow=.2, wind=.44, face='shut'),
        dict(at=(1, 0, -2), lean=7, twist=6, nod=12, stuck=STICK, load=None, rh=(4, 22, 28), lh=(14, -12, 45), hung='left', swing=(90, 16), flame=.4, flow=.34, face='tired')]


def bare(make):
    return lambda i: dict(make(i), bare=True)


# the action: how it is made, its drawings, how long each is up (in twelfths of a second), whether it goes round, what it follows
FIGHTS = {'idle': (idle, 8, 2, True, None), 'walk': (walk, STEPS, 1, True, None), 'run': (run, PACES, 1, True, None), 'brake': (BRAKE.__getitem__, 2, 2, False, 'run'), 'shrug_windup': (SHRUG_UP.__getitem__, 3, 2, False, 'idle'), 'shrug': (SHRUG.__getitem__, 5, 1, False, 'shrug_windup'),
          'cut_windup': (CUT_UP.__getitem__, 3, 2, False, 'idle'), 'cut': (CUT.__getitem__, 5, 1, False, 'cut_windup'), 'back': (BACK.__getitem__, 4, 1, False, 'cut'), 'stab_windup': (STAB_UP.__getitem__, 3, 2, False, 'idle'), 'stab': (STAB.__getitem__, 4, 1, False, 'stab_windup'),
          'reel': (reel, 4, 1, False, 'idle'), 'kneel': (kneel, 6, 2, True, None)}
ACTIONS = {**FIGHTS, 'split': (SPLIT.__getitem__, 8, 1, False, 'idle'), **{f'bare_{a}': (bare(m), n, b, loop, after and f'bare_{after}') for a, (m, n, b, loop, after) in FIGHTS.items()},
           'chop_windup': (bare(CHOP_UP.__getitem__), 2, 2, False, 'bare_back'), 'chop': (bare(CHOP.__getitem__), 4, 1, False, 'chop_windup'),                                                       # (he has none of this before he shows his face)
           'lift_windup': (bare(LIFT_UP.__getitem__), 4, 2, False, 'bare_idle'), 'lift': (bare(lift), 4, 1, False, 'lift_windup'), 'fell': (bare(FELL.__getitem__), 5, 1, False, 'lift'),
          'burst': (bare(BURST.__getitem__), 4, 2, False, 'bare_idle'), 'lamp_windup': (bare(LAMP_UP.__getitem__), 4, 2, False, 'burst'), 'lamp': (bare(LAMP.__getitem__), 4, 1, False, 'lamp_windup')}
# as they lie in the sheets: those of one length side by side, so that nothing is empty there
LIE = ['idle', 'walk', 'bare_walk', 'split', 'bare_idle', 'kneel', 'bare_kneel', 'shrug', 'bare_shrug', 'cut', 'bare_cut', 'fell', 'stab', 'bare_stab', 'reel', 'bare_reel', 'lift_windup', 'lift', 'burst', 'lamp_windup', 'lamp',
       'shrug_windup', 'bare_shrug_windup', 'cut_windup', 'bare_cut_windup', 'stab_windup', 'bare_stab_windup', 'run', 'bare_run', 'back', 'bare_back', 'chop', 'chop_windup', 'brake', 'bare_brake']
ACTIONS = {a: ACTIONS[a] for a in sorted(ACTIONS, key=LIE.index)}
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
