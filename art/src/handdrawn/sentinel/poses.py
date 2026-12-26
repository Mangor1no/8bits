"""The Shade Sentinel's animations, as poses of his skeleton: one set of poses drives all eight views.

Timed at 12 drawings a second: a build-up is drawn on twos, a strike on ones, with the blade's crescent where it goes too fast to
be seen. He winds up the other way first, swings past where he is going, and settles. Nothing holds his plates but shadow, so
each part follows the one that carries it a drawing late, by whole pixels, and clanks. Each strike lands on the drawing in its
middle: the game hits there.

Plan before drawing: `python3 -m handdrawn.sentinel --plan` draws every action as its shapes and the paths they travel.
"""
import math

from .skeleton import STANCE, Pose

FPS = 12
WALK_SPEED = 28.0                                   # px a second: how fast a planted foot goes back under him
CARRIED = {'up': dict(out=4.0)}                     # from behind, his guard would run into the rim of his shoulder plate


def idle(i):
    """The shadow swells in him, quick in, held, slow out, and lifts one plate after the other."""
    return dict(lift=(0, 1, 1, 1, 1, 0, 0, 0)[i], rise=(0, -1, 0, 1, 1, 1, 0, 0)[i], shrug=(0, -1, 0, 1, 1, 2, 1, 0)[i],
                hang=(0, -1, 0, 0, 0, 1, 0, 0)[i], flow=i / 8, seen=CARRIED)


DUTY = 8 / 12                                       # how much of a step a foot is on the ground


def _step(side, u):
    """A foot, u of the way round from where it lands: it stands still on the ground, which goes back under him, then it is
    dragged off, swung through low and stamped down."""
    reach = WALK_SPEED * DUTY / 2
    out = STANCE[side][4]
    if u < DUTY:
        late = max(0, (u - DUTY + 2.2 / 12) / (2.2 / 12))
        return reach - WALK_SPEED * u, side * 8.2, 1.6 * late, 16 if u < .5 / 12 else -16 * late, out
    w = (u - DUTY) / (1 - DUTY)
    return -reach + 2 * reach * w ** .8, side * (8.2 + 1.2 * math.sin(math.pi * w)), 1.6 + 5.6 * math.sin(math.pi * min(1, w * 1.05) ** .9), -22 + 44 * w, out


def walk(i):
    """He lumbers: his whole weight comes down with each foot, and every plate comes down after it."""
    h = (i - 4) % 6                                 # drawings since a foot came down
    z = (0, -2, -2, -1, 0, 0)
    return dict(at=(0, (-2, -2, -1, -1, 0, 1, 2, 2, 1, 1, 0, -1)[i], z[h]), rise=z[h - 1] - z[h], shrug=(0, 2, 0, -1, -1, 1)[h],
                hang=(0, 1, 1, -1, -1, 0)[h], rf=_step(1, (i + 8) / 12 % 1), lf=_step(-1, (i + 2) / 12 % 1), flow=i / 12, late=2,
                seen=CARRIED)


# the cleave: he hauls the blade off his shoulder and far back over it, then it comes round and down before him in one crescent.
# seen: where a view would have the blade end-on, or behind him, as it lands: from the front it sweeps low before his feet, from
# behind it goes round above him, so its way is seen on both sides of him
HAUL = [
    dict(at=(1, 0, -2), lean=15, twist=-6, nod=10, rh=(13, 16, 30), blade=(128, 74)),
    dict(at=(-1, 1, -1), lean=6, twist=18, nod=4, look=-14, rh=(4, 25, 42), blade=(150, 62), lh=(13, -14, 32), shield=(-24, 4, 0)),
    dict(at=(-3, 2, -2), lean=-2, twist=36, nod=2, look=-32, rh=(-7, 23, 54), blade=(172, 32), lh=(16, -10, 34), shield=(-10, 6, 0), burst=.2, eye='lit',
         seen={'down': dict(blade=(145, 44)), 'up': dict(blade=(140, 40)), 'up-side': dict(blade=(186, 30))}),
    dict(at=(-4, 2, -3), lean=-6, twist=46, nod=1, look=-42, rh=(-12, 20, 56), blade=(186, 14), lh=(17, -9, 35), shield=(-4, 8, 0), burst=.4, eye='lit',
         seen={'down': dict(blade=(150, 28)), 'up': dict(blade=(146, 24)), 'up-side': dict(blade=(196, 12))})]
RF, LF = (-7.4, 9.4, 0, 0, 34), (7.4, -8, 0, 0, -8)             # his weight on the back foot
HEW = [
    dict(at=(1, 1, 0), lean=6, twist=26, nod=4, look=-22, rh=(-2, 23, 57), blade=(172, 30), lh=(12, -15, 34), shield=(-34, 4, 0), rf=(-2, 9, 5, 10, 20),
         seen={'down': dict(blade=(140, 40)), 'up': dict(blade=(136, 36))}),
    dict(at=(4, 0, 1), lean=16, twist=4, nod=10, rh=(11, 16, 54), blade=(68, 34), lh=(4, -22, 34), shield=(-62, 0, 0), rf=(7, 8.6, 5, 16, 10),
         sweep=[((-2, 23, 57), (176, 26)), ((5, 21, 55), (122, 31))]),
    dict(at=(6, 0, -2), lean=26, twist=-20, nod=14, rh=(15, 4, 42), blade=(14, 4), lh=(1, -24, 30), shield=(-80, 0, 0), rf=(12, 8.4, 0, 0, 8),
         sweep=[((8, 18, 55), (92, 37)), ((14, 10, 50), (48, 22))],
         seen={'down': dict(rh=(14, 12, 40), blade=(52, -10), sweep=[((8, 17, 55), (100, 40)), ((13, 15, 47), (76, 14))]),
               'down-side': dict(rh=(12, 14, 40), blade=(64, -8), sweep=[((4, 20, 58), (128, 42)), ((9, 18, 49), (94, 16))]),
               'up': dict(rh=(14, 12, 44), blade=(48, 4))}),
    dict(at=(7, -1, -6), lean=34, twist=-36, nod=18, rh=(11, -8, 27), blade=(-20, -23), lh=(-2, -24, 27), shield=(-92, 0, 0), rf=(13, 8.4, 0, 0, 8),
         sweep=[((14, 8, 47), (30, 14)), ((16, 0, 36), (6, -8))], burst=.3,
         seen={'down': dict(rh=(16, -7, 28), sweep=[((14, 12, 38), (62, -8)), ((17, 3, 32), (20, -22))]),
               'down-side': dict(rh=(17, -7, 28), sweep=[((12, 14, 38), (72, -8)), ((17, 3, 32), (24, -20))]),
               'up': dict(rh=(16, -6, 39), blade=(-44, 0), sweep=[((14, 12, 44), (58, 4)), ((18, 3, 44), (8, 8))]),
               'up-side': dict(rh=(17, 2, 30), blade=(12, -12), sweep=[((13, 11, 47), (54, 16)), ((16, 6, 37), (30, 0))])}),
    dict(at=(7, -1, -5), lean=32, twist=-44, nod=16, rh=(8, -9, 26), blade=(-62, -17), lh=(-4, -24, 28), shield=(-98, 0, 0), rf=(13, 8.4, 0, 0, 8),
         sweep=[((16, -8, 27), (-24, -23)), ((15, -12, 26), (-44, -22))],
         seen={'up': dict(rh=(12, -14, 34), blade=(-78, -6), sweep=[((16, -6, 38), (-40, 0)), ((15, -11, 36), (-60, -2))]),
               'up-side': dict(rh=(18, -4, 28), blade=(-16, -12), sweep=[((19, 2, 30), (14, -12)), ((19, -1, 29), (0, -13))])}),
    dict(at=(3, 0, -3), lean=18, twist=-12, nod=10, rh=(13, 13, 32), blade=(98, 62), lh=(3, -20, 29), shield=(-70, 2, 0), rf=(4, 8.8, 3, -10, 14))]


# the backhand: the blade has gone round to his left; he winds up a little further, and it comes back the same way, higher as it goes, and
# is up over his shoulder at the end of it, where the next cleave begins
AGAIN = [
    dict(at=(1, -2, -5), lean=22, twist=-54, nod=8, look=34, rh=(-1, -13, 33), blade=(-112, 6), lh=(-11, -21, 29), shield=(-112, 2, 0), rf=(7, 8.4, 0, 0, 8), burst=.3,
         seen={'down': dict(blade=(-100, 14)), 'up': dict(rh=(4, -17, 37), blade=(-104, 10)), 'up-side': dict(rh=(8, -12, 34), blade=(-78, 4))}),
    dict(at=(2, -1, -3), lean=18, twist=-26, nod=8, look=16, rh=(9, -9, 38), blade=(-52, 12), lh=(-7, -23, 31), shield=(-100, 2, 0), lf=(-6, -8.4, 5, 12, -10), rf=(5, 8.6, 0, 0, 8),
         sweep=[((-1, -14, 33), (-110, 4)), ((5, -13, 36), (-82, 8))],
         seen={'down': dict(rh=(10, -10, 36), blade=(-46, -2), sweep=[((2, -15, 35), (-96, 10)), ((8, -13, 36), (-70, 4))]),
               'up': dict(rh=(8, -12, 42), blade=(-56, 14), sweep=[((4, -17, 38), (-100, 10)), ((7, -15, 40), (-78, 12))])}),
    dict(at=(4, 0, -2), lean=20, twist=6, nod=10, rh=(14, 1, 38), blade=(0, 4), lh=(-4, -24, 32), shield=(-88, 0, 0), lf=(5, -8.4, 5, 16, -10), rf=(2, 8.8, 0, 0, 14),
         sweep=[((11, -8, 39), (-44, 10)), ((14, -4, 39), (-22, 7))],
         seen={'down': dict(rh=(12, -2, 33), blade=(-4, -22), sweep=[((11, -9, 37), (-42, -6)), ((12, -6, 35), (-24, -16))]),
               'down-side': dict(rh=(13, 0, 34), blade=(2, -20), sweep=[((11, -8, 38), (-44, -2)), ((13, -5, 36), (-22, -12))]),
               'up': dict(rh=(12, 2, 45), blade=(-2, 12), sweep=[((9, -9, 43), (-48, 14)), ((11, -4, 44), (-26, 13))])}),
    dict(at=(5, 1, -4), lean=24, twist=34, nod=12, look=-22, rh=(11, 13, 33), blade=(48, -6), lh=(-1, -23, 32), shield=(-72, 2, 0), lf=(9, -8.4, 0, 0, -8), rf=(-2, 9, 0, 0, 20),
         sweep=[((14, 5, 37), (12, 2)), ((13, 10, 35), (32, -3))], burst=.3,
         seen={'down': dict(rh=(12, 9, 29), blade=(44, -26), sweep=[((12, 0, 32), (6, -24)), ((13, 5, 30), (26, -26))]),
               'down-side': dict(rh=(12, 11, 30), blade=(54, -20), sweep=[((13, 3, 33), (16, -21)), ((13, 8, 31), (36, -21))]),
               'up': dict(rh=(10, 14, 45), blade=(46, 8), sweep=[((12, 5, 45), (8, 12)), ((12, 10, 45), (28, 10))]),
               'up-side': dict(rh=(10, 12, 33), sweep=[((13, 5, 37), (12, 2)), ((12, 9, 35), (32, -3))])}),
    dict(at=(3, 1, -3), lean=18, twist=48, nod=10, look=-36, rh=(1, 19, 38), blade=(104, 24), lh=(4, -20, 32), shield=(-54, 4, 0), lf=(9, -8.4, 0, 0, -8), rf=(-5, 9.4, 0, 0, 26),
         sweep=[((9, 15, 34), (62, -1)), ((5, 19, 36), (84, 10))],
         seen={'down': dict(rh=(4, 17, 34), blade=(98, 8), sweep=[((11, 11, 30), (58, -24)), ((8, 15, 32), (80, -10))]),
               'down-side': dict(rh=(2, 20, 36), blade=(108, 14), sweep=[((10, 14, 31), (66, -16)), ((6, 18, 33), (88, -2))]),
               'up': dict(rh=(1, 17, 39), blade=(100, 26), sweep=[((9, 14, 40), (62, 4)), ((5, 16, 39), (82, 16))])}),
    dict(at=(0, 2, -2), lean=8, twist=42, nod=4, look=-34, rh=(-10, 23, 51), blade=(160, 34), lh=(9, -14, 34), shield=(-26, 5, 0), lf=(8, -8.2, 0, 0, -8), rf=(-8, 9.4, 0, 0, 30), burst=.2)]
# the last of them: he hauls it up over his head and brings it straight down before him, and the ground splits (the game draws that)
RAISE = [
    dict(at=(3, -1, -4), lean=20, twist=-20, nod=12, look=10, rh=(13, -5, 36), blade=(-34, 34), lh=(-1, -23, 30), shield=(-92, 0, 0), rf=(10, 8.6, 0, 0, 8)),
    dict(at=(0, 0, 0), lean=2, twist=-4, nod=2, rh=(10, 6, 51), blade=(-8, 74), lh=(3, -24, 34), shield=(-84, -4, 0), rf=(5, 8.8, 0, 0, 14)),
    dict(at=(-3, 0, 2), lean=-10, twist=10, nod=-6, rh=(2, 14, 56), blade=(174, 56), lh=(8, -22, 40), shield=(-70, -6, 0), rf=(1, 9, 0, 0, 20), burst=.4, eye='lit',
         seen={'down': dict(blade=(96, 62)), 'up': dict(blade=(84, 58))}),
    dict(at=(-4, 0, 3), lean=-14, twist=14, nod=-8, rh=(-2, 15, 60), blade=(178, 38), lh=(10, -21, 42), shield=(-64, -8, 0), rf=(1, 9, 0, 0, 20), burst=.6, eye='lit',
         seen={'down': dict(blade=(104, 52)), 'up': dict(blade=(76, 50))})]
CHOP = [
    dict(at=(0, 0, 4), lean=-2, twist=8, nod=-2, rh=(5, 13, 54), blade=(170, 70), lh=(6, -23, 42), shield=(-74, -4, 0), rf=(5, 9, 7, 14, 14), burst=.5,
         seen={'down': dict(blade=(80, 76)), 'up': dict(blade=(80, 72))}),
    dict(at=(2, 0, 3), lean=16, twist=2, nod=6, rh=(14, 10, 53), blade=(2, 50), lh=(0, -24, 38), shield=(-86, 0, 0), rf=(10, 8.8, 4, 10, 10),
         sweep=[((5, 13, 52), (170, 67)), ((11, 11, 50), (10, 75))],
         seen={'down': dict(sweep=[((5, 13, 53), (70, 72)), ((11, 11, 51), (20, 72))]), 'up': dict(rh=(13, 15, 53), blade=(24, 52), sweep=[((5, 14, 52), (70, 67)), ((10, 15, 50), (40, 67))])}),
    dict(at=(2, 0, -3), lean=32, twist=-4, nod=14, rh=(16, 7, 40), blade=(0, 8), lh=(-8, -24, 33), shield=(-96, 0, 0), rf=(11, 8.6, 0, 0, 8),
         sweep=[((13, 9, 52), (2, 50)), ((16, 8, 47), (0, 28))],
         seen={'down': dict(rh=(16, 7, 44), blade=(4, -14), sweep=[((13, 9, 52), (4, 46)), ((16, 8, 49), (4, 14))]),
               'up': dict(rh=(14, 17, 46), blade=(24, 8), sweep=[((11, 14, 52), (26, 46)), ((13, 16, 50), (25, 26))])}),
    dict(at=(2, 0, -9), lean=44, twist=-6, nod=20, rh=(16, 6, 21), blade=(0, -20), lh=(-14, -24, 29), shield=(-104, 0, 6), rf=(11, 8.6, 0, 0, 8), burst=.6, shrug=3, rise=2,
         sweep=[((16, 7, 36), (0, 0)), ((17, 6, 28), (0, -12))],
         seen={'down': dict(rh=(16, 6, 34), blade=(6, -46), sweep=[((17, 7, 42), (4, -18)), ((17, 6, 38), (5, -34))]),
               'down-side': dict(rh=(16, 6, 26), blade=(4, -30), sweep=[((16, 7, 38), (2, -8)), ((17, 6, 32), (3, -20))]),
               'up': dict(rh=(11, 19, 34), blade=(26, -18), sweep=[((12, 18, 44), (25, 0)), ((12, 18, 39), (26, -10))]),
               'up-side': dict(rh=(15, 11, 25), blade=(10, -20), sweep=[((16, 11, 38), (8, 0)), ((16, 11, 31), (9, -12))])}),
    dict(at=(2, 0, -8), lean=41, twist=-6, nod=18, rh=(16, 6, 22), blade=(0, -22), lh=(-13, -24, 30), shield=(-102, 0, 4), rf=(11, 8.6, 0, 0, 8), burst=.5, shrug=-1, rise=-1,
         seen={'down': dict(rh=(16, 6, 34), blade=(6, -48)), 'down-side': dict(rh=(16, 6, 26), blade=(4, -31)), 'up': dict(rh=(11, 19, 34), blade=(26, -20)),
               'up-side': dict(rh=(15, 11, 25), blade=(10, -22))}),
    dict(at=(1, 0, -7), lean=36, twist=-4, nod=14, rh=(15, 6, 23), blade=(0, -23), lh=(-11, -24, 30), shield=(-98, 0, 2), rf=(11, 8.6, 0, 0, 8), burst=.4,
         seen={'down': dict(rh=(16, 6, 34), blade=(6, -48)), 'down-side': dict(rh=(16, 6, 26), blade=(4, -31)), 'up': dict(rh=(11, 19, 34), blade=(26, -20)),
               'up-side': dict(rh=(15, 11, 25), blade=(10, -22))})]


def back(i):
    return dict(AGAIN[i], flow=i / 12, eye='lit')


def chop_windup(i):
    return dict({'eye': 'lit', 'lf': LF}, **RAISE[i], flow=i / 8)


def chop(i):
    return dict(CHOP[i], flow=.5 + i / 12, eye='lit', lf=LF)


def cleave_windup(i):
    return dict(HAUL[i], flow=i / 8, rf=None if i == 0 else RF, lf=None if i == 0 else LF)


def cleave(i):
    return dict(HEW[i], flow=.5 + i / 12, eye='lit' if i < 4 else 'rest', lf=LF)


# the whirl: he coils up to his right, the blade low behind him; then he goes round and round, to his left (the game turns him, a
# view with each drawing), leaning away from its weight
COIL = [
    dict(at=(0, 0, -2), lean=14, twist=8, rh=(9, 20, 29), blade=(124, 40)),
    dict(at=(-1, 1, -4), lean=16, twist=24, look=-20, rh=(2, 26, 32), blade=(138, 14), lh=(13, -12, 30), shield=(-20, 4, 0),
         seen={'up-side': dict(blade=(112, 30))}),
    dict(at=(-2, 1, -6), lean=18, twist=40, look=-36, rh=(-5, 22, 32), blade=(152, -2), lh=(16, -7, 30), shield=(-4, 6, 0), burst=.3, eye='lit',
         seen={'down': dict(blade=(128, 8)), 'up-side': dict(blade=(178, 4)), 'down-side-left': dict(blade=(112, 12))}),
    dict(at=(-2, 1, -7), lean=20, twist=50, look=-46, rh=(-9, 23, 32), blade=(164, -8), lh=(17, -5, 30), shield=(6, 8, 0), burst=.5, eye='lit',
         seen={'down': dict(blade=(134, 4)), 'up-side': dict(blade=(188, 0)), 'down-side-left': dict(blade=(116, 10))})]
WIDE = dict(rf=(-3, 11, 0, 0, 30), lf=(6, -10.4, 0, 0, -20))


def whirl_windup(i):
    return dict(COIL[i], flow=i / 8, **({} if i == 0 else WIDE))


def whirl(i):
    at, way = (3, 20, 36), (116, -3)
    return dict(at=(0, -2, -4 + i), lean=4, tilt=-10, twist=14, look=-16, nod=8, rh=at, blade=way, lh=(8, -22, 36), shield=(-58, 0, -14), flow=i / 2,
                eye='lit', burst=.7, late=3, sweep=[((-14, 10, 38), (232, 0)), ((-10, 17, 37), (176, -1))],
                rf=((-3, 10, 0, 0, 30), (3, 10, 4, 0, 20))[i], lf=((5, -10, 4, 0, -20), (-2, -10, 0, 0, -10))[i])


# the shield rush: he sets the shield before him, sinks behind it and paws the ground; then he is off, all his weight behind it
BRACE = [
    dict(at=(0, 0, -1), lean=12, lh=(14, -11, 32), shield=(-20, 4, 0), rh=(5, 19, 29), blade=(142, 40)),
    dict(at=(-2, 0, -4), lean=22, twist=14, look=-10, lh=(17, -6, 29), shield=(-4, 6, 0), rh=(-3, 22, 28), blade=(156, 14)),
    dict(at=(-4, 0, -7), lean=28, twist=22, look=-18, lh=(16, -4, 26), shield=(0, 10, 0), rh=(-10, 21, 27), blade=(166, -2), burst=.3, eye='lit'),
    dict(at=(-6, 0, -8), lean=32, twist=26, look=-22, nod=10, lh=(14, -4, 25), shield=(0, 12, 0), rh=(-13, 20, 27), blade=(170, -8), burst=.6, eye='lit')]
GONE = dict(lean=30, twist=20, look=-16, nod=12, shield=(0, -8, 0), blade=(176, 4), eye='lit', burst=1, late=3.4)
CHARGE = [
    dict(at=(1, 0, -5), lh=(28, -5, 30), rh=(-8, 20, 32), rf=(-14, 8, 3, -34, 6), lf=(12, -8, 2, 10, 0)),
    dict(at=(3, 0, -3), lh=(32, -5, 31), rh=(-6, 20, 35), rf=(-4, 8, 8, -20, 6), lf=(4, -8, 0, 0, 0)),
    dict(at=(3, 0, -5), lh=(32, -5, 29), rh=(-6, 20, 33), rf=(14, 8, 3, 14, 6), lf=(-10, -8, 2, -30, 0)),
    dict(at=(3, 0, -3), lh=(32, -5, 31), rh=(-6, 20, 35), rf=(4, 8, 0, 0, 6), lf=(-2, -8, 8, -20, 0)),
    dict(at=(4, 0, -6), lh=(33, -5, 28), rh=(-3, 21, 31), rf=(-12, 8, 1, -24, 6), lf=(15, -8, 0, 0, 0)),
    dict(at=(2, 0, -5), lean=22, twist=10, look=-8, shield=(-10, 6, 0), blade=(158, 20), burst=.4, lh=(21, -8, 29), rh=(1, 21, 30), rf=(-9, 9, 0, 0, 20),
         lf=(11, -8.4, 0, 0, -8))]


def rush_windup(i):
    paw = ((None, None), (RF, LF), ((-11, 9, 2, -18, 24), LF), ((-14, 9, 0, 0, 24), LF))[i]
    return dict(BRACE[i], flow=i / 8, rf=paw[0], lf=paw[1])


def rush(i):
    return dict({**GONE, **CHARGE[i]}, flow=.5 + i / 6)


# the quake: he heaves the shield up over his head, and drives its foot into the ground
HEAVE = [
    dict(at=(1, 0, -4), lean=20, nod=12, lh=(14, -12, 25), shield=(-26, 0, 0)),
    dict(at=(0, 0, 0), lean=4, nod=0, lh=(14, -12, 45), shield=(-10, -8, 0), rh=(4, 22, 30), blade=(140, 30)),
    dict(at=(-2, 0, 2), lean=-8, nod=-10, lh=(8, -11, 60), shield=(-4, -26, 0), rh=(-1, 23, 34), blade=(144, 8), burst=.3, eye='lit'),
    dict(at=(-3, 0, 3), lean=-12, nod=-13, lh=(4, -11, 63), shield=(0, -36, 0), rh=(-3, 22, 36), blade=(146, 0), burst=.5, eye='lit')]
DRIVE = [
    dict(at=(0, 0, 5), lean=-4, nod=-6, lh=(10, -10, 64), shield=(0, -20, 0), rh=(-2, 22, 40), blade=(146, 4), rf=(-5, 9, 2, -20, 24), lf=(8, -8, 2, 6, -8)),
    dict(at=(5, 0, 2), lean=18, nod=8, lh=(21, -8, 50), shield=(0, 0, 0), rh=(-1, 23, 42), blade=(150, 16)),
    dict(at=(8, 0, -7), lean=34, nod=18, lh=(29, -6, 28), shield=(0, 8, 0), rh=(-2, 27, 36), blade=(152, 26)),
    dict(at=(8, 0, -11), lean=42, nod=22, lh=(31, -6, 18), shield=(0, 12, 0), rh=(2, 27, 26), blade=(150, 12), shrug=3, rise=2, burst=.8),
    dict(at=(8, 0, -9), lean=38, nod=20, lh=(31, -6, 19), shield=(0, 11, 0), rh=(4, 26, 25), blade=(146, 16), shrug=-1, rise=-1, burst=.5),
    dict(at=(4, 0, -4), lean=20, nod=12, lh=(17, -11, 28), shield=(-20, 6, 0), rh=(8, 20, 28), blade=(140, 42), burst=.2)]


def bash_windup(i):
    return dict(HEAVE[i], flow=i / 8, rf=None if i == 0 else RF, lf=None if i == 0 else LF)


def bash(i):
    return dict({'rf': (-7, 9.4, 0, 0, 30), 'lf': (13, -8.4, 0, 0, -8), **DRIVE[i]}, late=1.2, flow=.5 + i / 12, eye='lit' if i < 4 else 'rest')


def daze(i):
    """He ran into stone: he hangs on his sword, his helm lolls, the shadow pours out of every joint."""
    s = (0, 1, 0, -1)[i]
    return dict(at=(3, s, (-6, -7, -6, -5)[i]), lean=30, nod=26, cock=(8, 8, -8, -8)[i], look=(-6, 6, 6, -6)[i], rh=(20, 7, 36), blade=(8, -54), lh=(4, -19, 21),
                shield=(-64, 0, 16), rise=(0, 1, 0, 0)[i], shrug=(0, 0, 1, 0)[i], rf=(-6, 9.4, 0, 0, 30), lf=(4, -9.4, 0, 0, -20), flow=i / 4, burst=.9, eye='rest')


# his fall: the blow throws him back; the shadow breaks out of him, and for a moment his plates hang in the air, each apart from the
# next. Then nothing holds them. He comes down as he stood (the fifth drawing: the game shakes with it), an empty suit that sits
# there with its legs out, its helm rolls off to its feet, and its sword lies clear of both
SIT = dict(rf=(20, 10.4, 0, 62, 22), lf=(20, -10.4, 0, 62, -22), eye='out', smoke=0)
RUIN = [
    dict(at=(-3, 0, 1), lean=-10, twist=12, nod=-16, rh=(-1, 28, 40), blade=(112, 46), lh=(1, -28, 38), shield=(-76, 0, 12), burst=.9, shrug=2, eye='lit',
         rf=(-8, 10, 0, 0, 30), lf=(6, -9, 0, 12, -14)),
    dict(at=(-5, 0, 3), lean=-16, twist=8, nod=-24, rh=(-4, 27, 49), blade=(104, 44), lh=(-1, -29, 50), shield=(-86, -8, 22), burst=1.1, lift=1, rise=2, shrug=3,
         eye='lit', rf=(-8, 10, 1, -14, 30), lf=(5, -9, 2, 16, -14)),
    dict(at=(-5, 0, 4), lean=-12, twist=4, nod=-16, rh=(-3, 26, 49), blade=(98, 40), lh=(-1, -31, 48), shield=(-88, -4, 26), burst=1.2, smoke=.8, lift=3, rise=6,
         shrug=6, eye='out', rf=(-7, 10, 2, -20, 30), lf=(4, -9, 2, -10, -14)),
    dict(at=(-2, 0, -8), lean=2, nod=-2, lift=2, rise=11, shrug=7, burst=1.2, smoke=.46, eye='out', rh=(4, 24, 36), lh=(4, -24, 34),
         rf=(8, 10, 1, 20, 24), lf=(9, -10, 1, 20, -24), apart={'sword': ((0, 25, 38), (114, 26)), 'shield': ((6, -31, 33), -72, 6, 20)}),
    dict(SIT, at=(-2, 0, -18), lean=20, nod=14, lift=0, rise=7, shrug=5, rh=(12, 15, 18), lh=(12, -15, 17), smoke=.18,
         apart={'sword': ((-8, 18, 9), (110, 6)), 'shield': ((6, -29, 19), -74, -8, 8), 'helm': ((12, 2, 37), 6, 20, -14)}),
    dict(SIT, at=(-2, 0, -17), lean=9, lift=1, shrug=-1, rh=(12, 13, 14), lh=(12, -13, 13),
         apart={'sword': ((-10, 18, 3), (110, 2)), 'shield': ((6, -28, 16), -76, -20, 4), 'helm': ((23, 1, 22), 6, 34, -46)}),
    dict(SIT, at=(-2, 0, -18), lean=16, shrug=-2, rh=(13, 12, 9), lh=(13, -12, 9),
         apart={'sword': ((-10, 18, 2), (110, 0)), 'shield': ((6, -27, 14), -76, -30, 2), 'helm': ((30, 1, 8.6), 4, 8, -88)}),
    dict(SIT, at=(-2, 0, -18), lean=13, shrug=-1, rh=(13, 12, 9), lh=(13, -12, 9),
         apart={'sword': ((-10, 18, 2), (110, 0)), 'shield': ((6, -27, 14), -76, -28, 2), 'helm': ((31, 0, 8.4), 0, 4, -76)})]


def death(i):
    return dict(RUIN[i], flow=i / 8, late=1.4)


ACTIONS = {'idle': (idle, 8, 2, True, None), 'walk': (walk, 12, 1, True, None),
           'cleave_windup': (cleave_windup, 4, 2, False, 'idle'), 'cleave': (cleave, 6, 1, False, 'cleave_windup'),
           'back': (back, 6, 1, False, 'cleave'), 'chop_windup': (chop_windup, 4, 2, False, 'cleave'), 'chop': (chop, 6, 1, False, 'chop_windup'),
           'whirl_windup': (whirl_windup, 4, 2, False, 'idle'), 'whirl': (whirl, 2, 1, True, None),
           'rush_windup': (rush_windup, 4, 2, False, 'idle'), 'rush': (rush, 6, 1, False, 'rush_windup'),
           'bash_windup': (bash_windup, 4, 2, False, 'idle'), 'bash': (bash, 6, 1, False, 'bash_windup'),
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
