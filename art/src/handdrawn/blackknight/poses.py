"""The Black Knight's animations, as poses of his skeleton: one set of poses drives all eight views.

Timed at 12 drawings a second: a build-up is drawn on twos, a strike on ones, with an arc of black fire where his sword goes too fast to be seen. He fights as he
taught: the left foot is forward in all he does, a blow winds up the other way first, goes past where it is going, and comes back to the same stance. He is heavy
and in no hurry. The lantern stays in his left hand, and hangs, and swings after him; his cloak follows late.

Plan before drawing: `python3 -m handdrawn.blackknight --plan` draws every action as its shapes and the paths they travel.
"""
import math

from .skeleton import Pose

FPS = 12
WALK_SPEED = 60.0                                   # px a second: how fast a planted foot goes back under him


def idle(i):
    """One slow breath; the storm is in his cloak."""
    s = math.sin(math.tau * i / 8)
    return dict(rests=True, lift=(0, 0, 1, 1, 1, 1, 0, 0)[i], rise=(0, 0, -1, 0, 0, 0, 1, 0)[i], hang=(0, 0, 0, -1, 0, 0, 0, 1)[i], swing=(90, 5 * s), flow=i / 8, flame=(1, .94, 1, 1.05, .96, 1.04, .98, 1.04)[i])


def _step(side, u):
    """A foot, u of the way round from where it comes down: on the ground it goes back under him, then it swings through, not high: he is in iron."""
    duty, whole = .62, WALK_SPEED * 8 / FPS
    if u < duty:
        k = u / duty
        return whole * duty * (.5 - k) + 1, side * 5.6, 0, 12 * (1 - 5 * k) if k < .2 else -22 * max(0, (k - .7) / .3), 10 if side > 0 else -4
    w = (u - duty) / (1 - duty)
    f = -whole * duty / 2 + whole * duty * (w * w * (3 - 2 * w)) + 1
    return f, side * 5.8, 5 * math.sin(math.pi * w) ** .8, -34 * (1 - w) ** 1.5 + 14 * w, 10 if side > 0 else -4


def walk(i):
    s, h = math.sin(math.tau * (i + .5) / 8), i % 4
    return dict(at=(1, 0, (-2, -1, 1, 0)[h]), lean=6, rise=(0, 1, 0, -1)[h], twist=7 * s, look=-7 * s, rf=_step(1, i / 8), lf=_step(-1, (i + 4) / 8 % 1), rh=(10 - 3 * s, 20, 31 + (-1, 0, 1, 0)[h]), blade=(56, -30 + 2 * s),
                lh=(13 + 3 * s, -17, 46 + (-1, 0, 1, 0)[h]), swing=(0 if s < 0 else 180, 9 * abs(s)), flow=i / 8, wind=.26, flame=1 + .05 * s,
                seen={'side': dict(lh=(19 + 2 * s, -13, 46)), 'side-left': dict(rh=(19 - 2 * s, 15, 33), blade=(16, -34))})


# the salute, as one begins a lesson: the sword upright before his visor, and down
def salute(i):
    up = dict(rh=(13, 6, 45), blade=(0, 88), nod=3, seen={'side': dict(rh=(16, 6, 45)), 'side-left': dict(rh=(16, 6, 45))})
    return (dict(rh=(15, 15, 40), blade=(20, 30), lean=5, flow=.1), dict(up, lean=0, lift=1, flow=.25), dict(up, lean=0, nod=16, lift=1, flow=.45),
            dict(rh=(12, 24, 38), blade=(76, -4), lean=5, twist=8, look=-8, sweep=[((15, 9, 47), (10, 70)), ((16, 18, 44), (50, 34))], flow=.6), dict(rests=True, at=(0, 0, -1), lean=5, flow=.8))[i]


# he draws the circle: the sword's point on the snow, and all of him goes round
def trace(i):
    return dict(at=(2, 0, -5), lean=13, twist=6, look=-6, nod=16, rh=(17, 19, 27), blade=(34, -29), lh=(4, -21, 45), swing=(-120, 24 + 6 * i), flow=.3 + .3 * i, wind=.34,
                seen={'side': dict(rh=(18, 17, 28)), 'down': dict(rh=(14, 21, 28), blade=(52, -28)), 'up': dict(rh=(14, 21, 28), blade=(52, -28))})


# the first cut of the chain: from his right to his left, level
SWING = {'side': dict(blade=(134, 50))}
CUT_UP = [
    dict(at=(0, 1, -2), lean=3, twist=14, look=-12, rh=(4, 24, 42), blade=(96, 18), lh=(15, -13, 44), swing=(180, 8), flow=.1),
    dict(at=(-3, 2, -4), lean=-1, twist=32, look=-30, rh=(-6, 25, 48), blade=(134, 24), lh=(18, -10, 45), swing=(180, 14), flow=.22, seen=SWING),
    dict(at=(-4, 2, -5), lean=-3, twist=40, look=-38, rh=(-9, 24, 49), blade=(148, 26), lh=(19, -9, 45), swing=(180, 6), flow=.34, seen={'side': dict(blade=(150, 48))})]
CUT = [
    dict(at=(4, 0, -5), lean=9, twist=4, rh=(12, 24, 42), blade=(64, 6), lh=(6, -20, 43), swing=(150, 40), dip=12, sweep=[((-6, 26, 47), (132, 18)), ((4, 27, 44), (98, 10))], flow=.44),
    dict(at=(5, -1, -6), lean=15, twist=-22, look=14, nod=9, rh=(20, 9, 38), blade=(2, -2), lh=(-6, -20, 42), swing=(170, 50), dip=12, sweep=[((10, 24, 42), (74, 6)), ((20, 18, 40), (40, 1))], flow=.52),
    dict(at=(5, -2, -6), lean=15, twist=-38, look=28, nod=9, rh=(15, -5, 38), blade=(-58, -2), lh=(-11, -17, 43), swing=(180, 40), dip=12, sweep=[((23, 11, 38), (8, -2)), ((22, 2, 38), (-26, -3))], flow=.6),
    dict(at=(6, -2, -5), lean=11, twist=-46, look=36, rh=(11, -10, 41), blade=(-96, 6), lh=(-12, -14, 45), swing=(180, 18), dip=8, sweep=[((17, -6, 39), (-62, -1))], flow=.7, seen={'side': dict(blade=(-62, 14), dip=0, sweep=())}),
    dict(at=(4, -1, -4), lean=8, twist=-40, look=30, rh=(10, -8, 43), blade=(-104, 14), lh=(-4, -17, 45), swing=(0, 12), flow=.82, seen={'side': dict(blade=(-60, 22))})]

# and back again, from his left to his right
BACK_UP = [
    dict(at=(0, -1, -4), lean=4, twist=-44, look=36, rh=(8, -9, 46), blade=(-112, 24), lh=(-2, -20, 44), swing=(0, 8), flow=.9, seen={'side': dict(blade=(-70, 34))}),
    dict(at=(-1, -1, -5), lean=2, twist=-48, look=40, rh=(6, -10, 48), blade=(-122, 28), lh=(-4, -20, 44), flow=0, seen={'side': dict(blade=(-76, 40))})]
BACK = [
    dict(at=(4, 0, -5), lean=10, twist=-26, look=20, rh=(18, -2, 42), blade=(-50, 8), lh=(4, -20, 44), swing=(0, 24), dip=12, sweep=[((9, -10, 47), (-108, 20)), ((14, -7, 44), (-80, 12))], flow=.08),
    dict(at=(5, 1, -6), lean=14, twist=2, nod=9, rh=(21, 12, 39), blade=(14, 0), lh=(12, -18, 43), swing=(0, 40), dip=12, sweep=[((19, -1, 41), (-46, 6)), ((23, 6, 40), (-16, 2))], flow=.16),
    dict(at=(5, 2, -6), lean=13, twist=24, look=-18, nod=9, rh=(11, 25, 39), blade=(76, 0), lh=(18, -11, 44), swing=(10, 36), dip=12, sweep=[((24, 14, 39), (20, 0)), ((21, 21, 39), (48, 0))], flow=.24),
    dict(at=(5, 2, -5), lean=8, twist=34, look=-28, rh=(3, 27, 42), blade=(112, 8), lh=(20, -9, 45), swing=(20, 16), dip=8, sweep=[((13, 26, 40), (80, 2))], flow=.34),
    dict(at=(2, 1, -3), lean=5, twist=20, look=-16, rh=(6, 25, 40), blade=(92, -6), lh=(16, -13, 46), swing=(180, 8), flow=.46)]

# the last of the chain: from over his head, straight down
OVER = {'down': dict(rh=(3, 13, 69), blade=(150, 58)), 'up': dict(rh=(3, 13, 69), blade=(150, 58))}
FALL_UP = [
    dict(at=(0, 0, -3), lean=0, twist=12, look=-10, rh=(8, 20, 58), blade=(120, 60), lh=(14, -16, 42), swing=(180, 8), flow=.56),
    dict(at=(-2, 0, 0), lean=-8, twist=12, look=-8, nod=-2, lift=1, rh=(-2, 13, 72), blade=(172, 42), lh=(16, -14, 42), swing=(180, 10), flow=.66, seen=OVER),
    dict(at=(-3, 0, 1), lean=-11, twist=14, look=-10, nod=-3, lift=1, rh=(-4, 13, 73), blade=(176, 28), lh=(17, -13, 42), flow=.76, seen=OVER)]
DOWNED = {'down': dict(rh=(19, 9, 36), blade=(6, -36)), 'up': dict(rh=(20, 12, 36), blade=(12, -8))}
FALL = [
    dict(at=(4, 0, -1), lean=6, twist=2, rh=(16, 9, 66), blade=(0, 62), lh=(6, -20, 46), swing=(180, 30), sweep=[((-2, 13, 73), (178, 40)), ((8, 11, 72), (180, 84))], flow=.84),
    dict(at=(9, 0, -7), lean=22, twist=-10, look=8, nod=11, rh=(26, 6, 38), blade=(0, -12), lh=(-4, -22, 42), swing=(180, 56), sweep=[((16, 9, 66), (0, 62)), ((24, 7, 54), (0, 24))], flow=.92, seen={k: dict(v, sweep=[((14, 11, 66), (6, 66)), ((20, 10, 52), (6, 20))]) for k, v in DOWNED.items()}),
    dict(at=(10, 0, -9), lean=27, twist=-12, look=10, nod=13, rh=(25, 6, 28), blade=(0, -25), lh=(-6, -21, 41), swing=(180, 30), flow=0, bits=[(70, 8, 5, 2), (74, 3, 9, 1), (66, 14, 7, 1), (72, -4, 4, 2)], seen=DOWNED),
    dict(at=(9, 0, -8), lean=24, twist=-10, look=8, nod=12, rh=(24, 6, 29), blade=(0, -26), lh=(-4, -20, 42), swing=(180, 10), flow=.1, bits=[(74, 12, 8, 1), (79, 2, 12, 0), (68, 19, 5, 1)], seen=DOWNED),
    dict(at=(4, 0, -4), lean=12, twist=0, rh=(18, 14, 32), blade=(20, -26), lh=(6, -18, 45), flow=.24)]

# the lunge: he draws the sword back past his hip, and all of him goes after its point
AIM_ = {'down': dict(rh=(-2, 21, 43), blade=(0, -16)), 'up': dict(rh=(-4, 23, 40), blade=(4, 12))}
LUNGE_UP = [
    dict(at=(-1, 0, -3), lean=2, twist=20, look=-18, rh=(4, 22, 40), blade=(6, 14), lh=(18, -11, 45), swing=(180, 8), flow=.1),
    dict(at=(-5, 0, -6), lean=-3, twist=36, look=-34, rh=(-9, 19, 41), blade=(0, 2), lh=(21, -8, 46), swing=(180, 12), rf=(-10, 8, 0, 0, 44), flow=.24, seen=AIM_),
    dict(at=(-6, 0, -7), lean=-5, twist=40, look=-38, rh=(-12, 18, 41), blade=(-1, 1), lh=(22, -7, 46), rf=(-11, 8, 0, 0, 46), eye='wide', flow=.38, seen=AIM_)]
OUT = {'down': dict(rh=(16, 9, 41), blade=(-3, -17)), 'up': dict(twist=-8, look=6, rh=(16, 17, 44), blade=(-3, 13))}
LUNGE = [
    dict(at=(-3, 0, -5), lean=16, twist=4, nod=8, rh=(5, 16, 41), blade=(0, -2), thrust=.5, lh=(0, -20, 44), swing=(180, 40), lf=(4, -6, 3, 16, -4), rf=(-18, 8, 0, -10, 40), wind=.5, flow=.46, seen={'down': dict(rh=(5, 16, 43), blade=(-2, -16)), 'up': dict(blade=(0, 12))}),
    dict(at=(5, 0, -10), lean=27, twist=-24, look=22, nod=9, rh=(26, 7, 38), blade=(0, -5), thrust=1, lh=(-10, -22, 42), swing=(180, 66), lf=(17, -6, 0, 0, -4), rf=(-21, 8, 0, -26, 38), wind=.7, flow=.54, seen=OUT),
    dict(at=(6, 0, -11), lean=29, twist=-28, look=26, nod=9, rh=(29, 6, 37), blade=(0, -6), thrust=.9, lh=(-12, -21, 42), swing=(180, 48), lf=(18, -6, 0, 0, -4), rf=(-21, 8, 0, -30, 38), wind=.6, flow=.62, seen=OUT),
    dict(at=(3, 0, -9), lean=21, twist=-14, look=12, nod=8, rh=(21, 10, 37), blade=(2, -8), lh=(-6, -20, 44), swing=(180, 16), lf=(14, -6, 0, 0, -4), rf=(-18, 8, 0, -16, 38), wind=.36, flow=.72),
    dict(at=(-3, 0, -4), lean=10, twist=-2, rh=(11, 16, 36), blade=(26, -20), lh=(2, -18, 46), lf=(4, -6.4, 0, 0, -6), flow=.84)]

# the lantern: he lifts it over his helm, and its flame draws the light in, and with one swing of it the light is gone
DARK_UP = [
    dict(at=(0, 0, -4), lean=9, twist=-8, look=6, rests=False, lh=(9, -19, 38), swing=(180, 10), flame=.9, flow=.1),
    dict(at=(0, 0, 0), lean=-1, twist=6, look=-4, nod=0, lh=(9, -16, 66), swing=(0, 14), flame=1.1, flow=.24),
    dict(at=(0, 0, 1), lean=-5, twist=8, look=-6, nod=-4, lift=1, lh=(8, -13, 74), swing=(0, 6), flame=1.24, flow=.4),
    dict(at=(0, 0, 1), lean=-6, twist=8, look=-6, nod=-5, lift=1, lh=(8, -13, 75), flame=1.3, flow=.56)]
DARK = [
    dict(at=(2, 0, -2), lean=6, twist=-6, nod=6, lh=(20, -12, 60), swing=(10, 74), flame=1.1, flow=.64),
    dict(at=(4, 0, -5), lean=14, twist=16, look=-8, nod=9, lh=(23, 1, 44), swing=(70, 82), flame=.7, flow=.72, wind=.4),
    dict(at=(4, 0, -5), lean=13, twist=22, look=-14, nod=9, lh=(18, 5, 42), swing=(100, 52), flame=.34, flow=.8, wind=.44),
    dict(at=(1, 0, -2), lean=6, twist=6, lh=(14, -12, 45), swing=(90, 16), flame=.4, flow=.92)]

# the Dawnbreaker Cut. Step in, turn the wrist, cut upward like the sun rising
LOW = {'side': dict(blade=(176, -24)), 'down': dict(rh=(-2, 26, 31), blade=(124, -24)), 'up': dict(rh=(-2, 26, 31), blade=(124, -24))}
DAWN_UP = [
    dict(at=(-1, 0, -3), lean=8, twist=16, look=-14, rh=(4, 25, 32), blade=(100, -22), lh=(16, -14, 45), flow=.1),
    dict(at=(-4, 1, -8), lean=16, twist=34, look=-32, nod=10, rh=(-8, 23, 29), blade=(158, -26), lh=(21, -9, 42), rf=(-13, 9, 0, 0, 46), swing=(180, 12), flow=.24, seen=LOW),
    dict(at=(-6, 2, -11), lean=20, twist=42, look=-40, nod=10, rh=(-12, 21, 27), blade=(170, -26), lh=(22, -8, 40), rf=(-16, 9, 0, 0, 48), swing=(180, 6), eye='wide', flow=.38, seen=LOW),
    dict(at=(-6, 2, -12), lean=21, twist=44, look=-42, nod=10, rh=(-13, 21, 26), blade=(172, -26), lh=(22, -8, 39), rf=(-16, 9, 0, 0, 48), eye='wide', flow=.52, seen=LOW)]
DAWN = [
    dict(at=(4, 1, -9), lean=20, twist=10, nod=9, rh=(10, 22, 22), blade=(80, -26), lh=(8, -20, 41), swing=(180, 40), lf=(14, -6, 2, 14, -4), rf=(-10, 8, 0, -14, 42), sweep=[((-12, 21, 27), (168, -26)), ((0, 24, 23), (124, -28))], wind=.4, flow=.58),
    dict(at=(8, 0, -4), lean=8, twist=-14, look=10, nod=2, rh=(25, 10, 41), blade=(0, 22), lh=(-3, -22, 42), swing=(180, 60), lf=(17, -6, 0, 0, -4), rf=(-8, 8, 0, -20, 40), sweep=[((13, 21, 23), (66, -26)), ((25, 15, 30), (24, -6))], wind=.4, flow=.64, seen={'down': dict(rh=(22, 12, 43), blade=(14, 30)), 'up': dict(rh=(22, 13, 43), blade=(10, 30))}),
    dict(at=(10, 0, 2), lean=-8, twist=-16, look=10, nod=-8, lift=1, rh=(17, 5, 68), blade=(0, 84), lh=(-4, -23, 45), swing=(180, 36), lf=(17, -6, 0, 0, -4), rf=(-7, 8, 1, -36, 40), sweep=[((27, 10, 42), (0, 22)), ((25, 7, 60), (0, 54))], eye='wide', flow=.7),
    dict(at=(10, 0, 3), lean=-11, twist=-14, look=8, nod=-10, lift=1, rh=(9, 5, 71), blade=(170, 74), lh=(-3, -23, 46), swing=(180, 12), lf=(17, -6, 0, 0, -4), rf=(-7, 8, 1, -36, 40), sweep=[((17, 5, 68), (0, 84))], eye='wide', flow=.78),
    dict(at=(10, 0, 2), lean=-10, twist=-12, look=6, nod=-9, lift=1, rh=(9, 5, 71), blade=(172, 72), lh=(-2, -23, 46), lf=(17, -6, 0, 0, -4), rf=(-7, 8, 1, -32, 40), flow=.88),
    dict(at=(8, 0, -2), lean=2, twist=4, nod=2, rh=(14, 16, 56), blade=(60, 50), lh=(6, -20, 46), lf=(14, -6, 0, 0, -4), flow=0),
    dict(at=(4, 0, -3), lean=6, rh=(14, 21, 36), blade=(56, -16), lh=(12, -18, 46), lf=(9, -6.4, 0, 0, -6), flow=.14)]

# turned: the sword is flung out of the blow, and he goes a step back
def reel(i):
    return (dict(at=(-4, 0, -2), lean=-9, twist=22, look=-16, nod=-8, eye='wide', rh=(4, 26, 55), blade=(84, 44), lh=(14, -20, 40), swing=(0, 44), wind=0, flow=.1, sweep=[((22, 12, 42), (20, 4)), ((14, 22, 50), (56, 26))]),
            dict(at=(-8, 0, -3), lean=-14, twist=30, look=-22, nod=-10, eye='wide', rh=(-5, 26, 57), blade=(112, 40), lh=(12, -22, 42), swing=(0, 30), rf=(-17, 9, 0, 0, 42), lf=(2, -6.4, 2, 16, -6), wind=0, flow=.22),
            dict(at=(-9, 0, -6), lean=-4, twist=22, look=-16, nod=4, rh=(-2, 26, 46), blade=(100, 16), lh=(10, -20, 42), swing=(180, 12), rf=(-17, 9, 0, 0, 42), lf=(-1, -6.4, 0, 0, -6), flow=.38),
            dict(at=(-5, 0, -5), lean=10, twist=8, look=-6, nod=12, rh=(9, 22, 36), blade=(50, -26), lh=(12, -18, 43), rf=(-12, 8, 0, 0, 40), lf=(2, -6.4, 0, 0, -6), flow=.54))[i]


# "Good." He stands open, his hand on the sword as on a stick
def open_(i):
    b = (0, 1, 1, 0)[i]
    lean = {'side': dict(lh=(19, -13, 41 - b)), 'side-left': dict(rh=(22, 14, 50 - b), blade=(8, -76))}
    return dict(at=(1, 0, -2), lean=12, nod=(18, 24, 20, 16)[i], lift=-b, eye='dim', rh=(18, 16, 50 - b), blade=(12, -76), lh=(12, -18, 41 - b), swing=(90, 4 * (i - 1.5)), flow=i / 4, flame=(.8, .74, .7, .78)[i], seen=lean)


# with the flat of the blade: left foot forward
def tap(i):
    low = {'side': dict(blade=(-4, -30)), 'side-left': dict(blade=(4, -30))}
    return (dict(at=(2, 0, -3), lean=10, nod=14, rh=(17, 17, 33), blade=(24, -28), flow=.1), dict(at=(7, 0, -7), lean=19, nod=18, rh=(27, 12, 29), blade=(10, -29), lh=(8, -19, 42), flow=.24, seen=low),
            dict(at=(9, 0, -8), lean=21, nod=19, twist=-8, look=6, rh=(30, 7, 28), blade=(-8, -28), lh=(5, -20, 42), swing=(180, 10), flow=.38, seen=low),
            dict(at=(9, 0, -8), lean=21, nod=17, twist=-10, look=8, rh=(31, 5, 28), blade=(-14, -28), lh=(4, -20, 42), flow=.52, seen=low), dict(at=(3, 0, -3), lean=9, nod=10, rh=(18, 17, 33), blade=(34, -30), flow=.7))[i]


# the last blow, which does not fall: over his head; and there is a shield
SHIELDED = {'down': dict(rh=(20, 8, 47), blade=(4, -14)), 'up': dict(rh=(20, 12, 47), blade=(8, 8))}
def fell(i):
    return (dict(FALL_UP[1], flow=.1), dict(FALL_UP[2], flow=.3), dict(at=(8, 0, -4), lean=16, twist=-6, look=4, nod=9, rh=(26, 7, 45), blade=(0, -9), lh=(-2, -22, 42), swing=(180, 50), sweep=[((14, 9, 66), (0, 64)), ((23, 8, 56), (0, 26))], flow=.5,
                 seen={k: dict(v, sweep=[((14, 11, 66), (6, 66)), ((20, 10, 56), (6, 26))]) for k, v in SHIELDED.items()}),
            dict(at=(7, 0, -4), lean=14, twist=-6, look=4, nod=9, rh=(25, 7, 47), blade=(0, -7), lh=(0, -21, 43), swing=(180, 14), flow=.7, seen=SHIELDED), dict(at=(7, 0, -4), lean=15, twist=-6, look=4, nod=10, rh=(25, 7, 46), blade=(0, -8), lh=(0, -21, 43), flow=.86, seen=SHIELDED))[i]


# and he looks at the five of them
def looks(i):
    return dict(idle(i * 2), look=(-26, -8, 14, 30)[i], twist=(-6, 0, 4, 8)[i], nod=(8, 9, 9, 8)[i], rests=False)


# the action: how it is made, its drawings, how long each is up (in twelfths of a second), whether it goes round, what it follows
ACTIONS = {'idle': (idle, 8, 2, True, None), 'walk': (walk, 8, 1, True, None), 'salute': (salute, 5, 2, False, 'idle'), 'trace': (trace, 2, 2, True, None),
           'cut_windup': (CUT_UP.__getitem__, 3, 2, False, 'idle'), 'cut': (CUT.__getitem__, 5, 1, False, 'cut_windup'),
           'back_windup': (BACK_UP.__getitem__, 2, 2, False, 'cut'), 'back': (BACK.__getitem__, 5, 1, False, 'back_windup'),
           'fall_windup': (FALL_UP.__getitem__, 3, 2, False, 'back'), 'fall': (FALL.__getitem__, 5, 1, False, 'fall_windup'),
           'lunge_windup': (LUNGE_UP.__getitem__, 3, 2, False, 'idle'), 'lunge': (LUNGE.__getitem__, 5, 1, False, 'lunge_windup'),
           'dark_windup': (DARK_UP.__getitem__, 4, 2, False, 'idle'), 'dark': (DARK.__getitem__, 4, 1, False, 'dark_windup'),
           'dawn_windup': (DAWN_UP.__getitem__, 4, 2, False, 'idle'), 'dawn': (DAWN.__getitem__, 7, 1, False, 'dawn_windup'),
           'reel': (reel, 4, 1, False, 'cut'), 'open': (open_, 4, 3, True, None), 'tap': (tap, 5, 2, False, 'idle'), 'fell': (fell, 5, 1, False, 'idle'), 'looks': (looks, 4, 4, False, 'idle')}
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
