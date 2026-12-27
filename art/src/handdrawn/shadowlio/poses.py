"""Shadow Lio's animations, as poses of his skeleton: one set of poses drives all eight views.

Timed at 12 drawings a second. He had the same teacher as Lio and the Black Knight, so his left foot is forward; but he waits for nobody any more, himself included: one blow runs into the next, as one word runs into the
next when one writes. A stroke begins the other way and swings past its end, his coat comes after him and shows its pages, and the lantern comes after that. He is never out of breath. Only when somebody strikes him from
behind he doesn't know what to do, for that has never happened to him.

Plan before drawing: `python3 -m handdrawn.shadowlio --plan` draws every action as its shapes and the paths they travel.
"""
import math

from .skeleton import Pose

FPS = 12
WALK_SPEED = 72.0                                   # px a second: how fast a planted foot goes back under him
TAU = math.tau


def idle(i):
    """One slow breath. What moves is the ink on him."""
    s = math.sin(TAU * i / 8)
    return dict(rests=True, lift=(0, 0, 1, 1, 1, 1, 0, 0)[i], rise=(0, 0, -1, 0, 0, 0, 1, 0)[i], hang=(0, 0, 0, -1, 0, 0, 0, 1)[i], swing=(90, 4 * s), flow=i / 8, flame=(1, .94, 1, 1.05, .96, 1.04, .98, 1.04)[i])


def _step(side, u):
    """A foot, u of the way round from where it comes down: on the ground it goes back under him, then it swings through."""
    duty, whole = .58, WALK_SPEED * 8 / FPS
    if u < duty:
        k = u / duty
        return whole * duty * (.5 - k) + 1, side * 4.4, 0, 14 * (1 - 5 * k) if k < .2 else -30 * max(0, (k - .7) / .3), 8 if side > 0 else -4
    w = (u - duty) / (1 - duty)
    f = -whole * duty / 2 + whole * duty * (w * w * (3 - 2 * w)) + 1
    return f, side * 4.6, 6 * math.sin(math.pi * w) ** .8, -44 * (1 - w) ** 1.5 + 16 * w, 8 if side > 0 else -4


def walk(i):
    s, h = math.sin(TAU * (i + .5) / 8), i % 4
    return dict(at=(1, 0, (-2, -1, 1, 0)[h]), lean=5, rise=(0, 1, 0, -1)[h], twist=8 * s, look=-8 * s, rf=_step(1, i / 8), lf=_step(-1, (i + 4) / 8 % 1), rh=(5 - 5 * s, 15.6, 31 + (-1, 0, 1, 0)[h]), blade=(62, -34 + 3 * s),
                lh=(9 + 5 * s, -15.6, 38 + (-1, 0, 1, 0)[h]), swing=(0 if s < 0 else 180, 11 * abs(s)), flow=i / 8, flare=.42, flame=1 + .05 * s,
                seen={'side': dict(lh=(15 + 4 * s, -12, 37)), 'side-left': dict(rh=(13 - 4 * s, 13, 31), blade=(20, -38)), 'down-side': dict(blade=(94, -34 + 3 * s)), 'up-side-left': dict(blade=(106, -34 + 3 * s))})


def dash(i):
    """Out of a stand, a long way at once: he leans into it, and his coat is all that one sees of him from behind."""
    return (dict(at=(-3, 0, -6), lean=12, nod=6, twist=16, look=-12, rh=(-6, 16, 33), blade=(150, -14), lh=(10, -14, 37), swing=(180, 10), rf=(-9, 5, 0, -10, 24), lf=(5, -4.4, 0, 0, -6), flow=.1, flare=.2),
            dict(at=(6, 0, -7), lean=30, nod=8, twist=22, look=-18, rh=(-10, 17, 38), blade=(166, -4), lh=(-8, -16, 34), swing=(180, 62), rf=(-17, 4.6, 3, -48, 12), lf=(17, -4.4, 1, 10, -4), flow=.4, flare=1.35, drip=0),
            dict(at=(2, 0, -5), lean=8, nod=6, twist=6, look=-4, rh=(4, 17, 32), blade=(96, -20), lh=(12, -15, 37), swing=(0, 26), rf=(-11, 5.4, 0, -12, 28), lf=(9, -4.4, 0, 6, -6), flow=.7, flare=.6))[i]


# ---- No More Waiting. The first stroke, from his right to his left
_HIGH = {'side': dict(blade=(134, 50))}
CUT_UP = [
    dict(at=(0, 1, -2), lean=2, twist=16, look=-14, rh=(2, 20, 41), blade=(98, 20), lh=(12, -12, 40), swing=(180, 8), flow=.1),
    dict(at=(-3, 2, -5), lean=-3, twist=36, look=-34, rh=(-8, 20, 47), blade=(136, 28), lh=(15, -8, 42), swing=(180, 14), rf=(-9, 6, 0, 0, 38), flow=.22, flare=.1, seen=_HIGH),
    dict(at=(-4, 2, -6), lean=-5, twist=44, look=-42, rh=(-11, 19, 48), blade=(150, 30), lh=(16, -7, 42), swing=(180, 6), rf=(-10, 6, 0, 0, 40), flow=.34, seen={'side': dict(blade=(152, 50))})]
CUT = [
    dict(at=(4, 0, -6), lean=10, twist=6, rh=(10, 21, 41), blade=(66, 6), lh=(4, -18, 38), swing=(150, 40), dip=12, lf=(11, -5, 1, 12, -6), sweep=[((-8, 22, 46), (134, 20)), ((2, 23, 43), (100, 10))], flow=.44, flare=.5),
    dict(at=(8, -1, -8), lean=18, twist=-24, look=16, nod=8, rh=(20, 7, 37), blade=(0, -2), lh=(-9, -17, 38), swing=(170, 56), dip=12, lf=(15, -5, 0, 0, -6), rf=(-9, 5.4, 0, -14, 30), sweep=[((9, 21, 41), (76, 6)), ((19, 15, 39), (40, 1))], flow=.52, flare=.9),
    dict(at=(8, -2, -8), lean=18, twist=-42, look=32, nod=8, rh=(14, -7, 37), blade=(-62, -2), lh=(-13, -13, 41), swing=(180, 44), dip=12, lf=(15, -5, 0, 0, -6), rf=(-9, 5.4, 0, -18, 30), sweep=[((22, 9, 37), (6, -2)), ((21, 0, 37), (-28, -3))], flow=.6, flare=.8),
    dict(at=(8, -2, -7), lean=13, twist=-52, look=42, rh=(9, -11, 41), blade=(-102, 8), lh=(-13, -10, 43), swing=(180, 20), dip=8, lf=(15, -5, 0, 0, -6), rf=(-9, 5.4, 0, -16, 30), sweep=[((16, -8, 38), (-66, -1))], flow=.7, flare=.4, seen={'side': dict(blade=(-62, 14), dip=0, sweep=())}),
    dict(at=(6, -1, -6), lean=8, twist=-48, look=38, rh=(7, -10, 44), blade=(-114, 20), lh=(-8, -13, 43), swing=(0, 12), lf=(13, -5, 0, 0, -6), flow=.82, flare=.15, seen={'side': dict(blade=(-64, 28))})]
# and at once the second one, back again
BACK_UP = [dict(at=(3, -1, -7), lean=4, twist=-54, look=44, rh=(4, -11, 47), blade=(-126, 28), lh=(-8, -15, 42), lf=(12, -5, 0, 0, -6), flow=.92, seen={'side': dict(blade=(-76, 40))})]
BACK = [
    dict(at=(8, 0, -8), lean=12, twist=-28, look=22, rh=(16, -4, 41), blade=(-52, 8), lh=(0, -18, 40), swing=(0, 28), dip=12, lf=(17, -5, 1, 10, -6), rf=(-6, 5.4, 0, -20, 30), sweep=[((6, -11, 46), (-114, 22)), ((12, -9, 43), (-84, 12))], flow=.02, flare=.6),
    dict(at=(12, 1, -9), lean=17, twist=4, nod=8, rh=(24, 10, 38), blade=(16, 0), lh=(9, -16, 39), swing=(0, 48), dip=12, lf=(21, -5, 0, 0, -6), rf=(-4, 5.4, 0, -26, 30), sweep=[((18, -3, 40), (-48, 6)), ((24, 4, 39), (-16, 2))], flow=.1, flare=.9),
    dict(at=(12, 2, -9), lean=16, twist=30, look=-24, nod=8, rh=(14, 22, 38), blade=(80, 0), lh=(18, -8, 41), swing=(10, 40), dip=12, lf=(21, -5, 0, 0, -6), rf=(-4, 5.4, 0, -26, 30), sweep=[((26, 12, 38), (22, 0)), ((23, 19, 38), (50, 0))], flow=.18, flare=.7),
    dict(at=(11, 2, -8), lean=10, twist=42, look=-36, rh=(4, 23, 42), blade=(118, 10), lh=(20, -6, 42), swing=(20, 18), dip=8, lf=(20, -5, 0, 0, -6), rf=(-3, 5.4, 0, -20, 30), sweep=[((15, 23, 39), (84, 2))], flow=.28, flare=.3),
    dict(at=(8, 1, -6), lean=5, twist=32, look=-28, rh=(3, 21, 41), blade=(112, 2), lh=(17, -9, 41), swing=(180, 8), lf=(16, -5, 0, 0, -6), flow=.4)]


# and the third is the lantern: he goes round once, and it flies out as far as it hangs
def swing(i):
    away = {'flare': 0, 'late': 0, 'drip': 0}
    return (dict(away, at=(4, 0, -9), turn=20, lean=12, nod=10, twist=30, look=-24, rh=(-4, 18, 34), blade=(130, -10), lh=(10, -9, 36), swing=(200, 16), rf=(-7, 6, 0, 0, 30), lf=(9, -5, 0, 0, -6), flow=.1, bell=.1, eye='down'),
            dict(away, at=(3, 0, -6), turn=-60, lean=6, nod=4, twist=-20, look=10, rh=(-8, 19, 37), blade=(140, -4), lh=(4, -21, 43), swing=(-90, 62), rf=(-6, 6, 2, -20, 20), lf=(6, -5, 0, 0, -6), flow=.2, bell=.7, trail=50),
            dict(away, at=(2, 0, -4), turn=-150, lean=2, nod=2, twist=-12, look=4, rh=(-6, 20, 40), blade=(120, 4), lh=(2, -22, 48), swing=(-90, 84), rf=(-5, 6, 4, -26, 20), lf=(4, -5, 0, 0, -6), flow=.3, bell=1.15, flame=1.3, trail=120),
            dict(away, at=(2, 0, -4), turn=-240, lean=2, nod=2, twist=-12, look=4, rh=(-6, 20, 40), blade=(120, 4), lh=(2, -22, 48), swing=(-90, 86), rf=(-5, 6, 2, -20, 20), lf=(4, -5, 0, 0, -6), flow=.4, bell=1.2, flame=1.3, trail=140),
            dict(away, at=(3, 0, -6), turn=-330, lean=8, nod=6, twist=-20, look=12, rh=(-2, 20, 37), blade=(104, -6), lh=(6, -20, 44), swing=(-90, 66), rf=(-8, 6, 0, 0, 28), lf=(8, -5, 0, 0, -6), flow=.5, bell=.8, flame=1.1, trail=110),
            dict(at=(2, 0, -5), lean=8, nod=5, twist=8, look=-6, rh=(5, 18, 34), blade=(74, -28), lh=(13, -14, 38), swing=(60, 30), flow=.6, bell=.25))[i]


# ---- Your Friends Will Fall: he lifts the lantern, and pours it out over one of them
POUR_UP = [
    dict(at=(0, 0, -3), lean=6, twist=-10, look=8, rh=(0, 17, 31), blade=(100, -30), lh=(6, -17, 36), swing=(180, 12), flow=.1),
    dict(at=(-2, 0, -2), lean=-4, twist=-26, look=24, nod=-2, rh=(6, 17, 32), blade=(70, -34), lh=(-3, -17, 60), swing=(180, 22), flame=1.2, flow=.25, lift=1, seen={'down-side': dict(twist=-10, look=8, lh=(6, -22, 58))}),
    dict(at=(-3, 0, -2), lean=-8, twist=-34, look=32, nod=-3, rh=(9, 16, 33), blade=(56, -36), lh=(-8, -13, 66), swing=(180, 34), flame=1.4, flow=.4, lift=1, rf=(-9, 6, 0, 0, 34), seen={'down-side': dict(twist=-14, look=12, lh=(4, -22, 63))})]
POUR = [
    dict(at=(4, 0, -5), lean=12, twist=2, look=0, nod=6, rh=(0, 18, 33), blade=(112, -26), lh=(17, -12, 58), swing=(0, 70), flame=1.4, lf=(11, -5, 1, 10, -6), flow=.5, flare=.5),
    dict(at=(7, 0, -8), lean=20, twist=22, look=-18, nod=8, rh=(-8, 18, 35), blade=(140, -18), lh=(27, -5, 42), swing=(0, 78), flame=1.5, lf=(15, -5, 0, 0, -6), rf=(-9, 5.6, 0, -16, 30), flow=.58, flare=.9),
    dict(at=(7, 0, -8), lean=19, twist=20, look=-16, nod=8, rh=(-8, 18, 35), blade=(140, -20), lh=(27, -5, 41), swing=(0, 56), flame=1.3, lf=(15, -5, 0, 0, -6), rf=(-9, 5.6, 0, -16, 30), flow=.7, flare=.5),
    dict(at=(4, 0, -5), lean=10, twist=8, look=-6, nod=6, rh=(0, 17, 33), blade=(96, -28), lh=(18, -11, 39), swing=(180, 22), lf=(11, -5, 0, 0, -6), flow=.84, flare=.1)]

# ---- I Can End This Now: the sword goes up, and there is more and more of it
_UP = {'down': dict(rh=(5, 11, 66), blade=(90, 80)), 'up': dict(rh=(5, 11, 66), blade=(90, 80))}
RAISE = [
    dict(at=(0, 0, -5), lean=9, nod=10, twist=10, look=-8, rh=(8, 19, 32), blade=(70, -22), lh=(9, -15, 34), swing=(180, 8), flow=.1, eye='down'),
    dict(at=(-1, 0, -2), lean=0, nod=0, twist=12, look=-10, rh=(8, 19, 52), blade=(100, 40), lh=(8, -17, 36), swing=(180, 12), flow=.25),
    dict(at=(-1, 0, 0), lean=-5, nod=-4, twist=10, look=-8, lift=1, rh=(4, 12, 68), blade=(140, 80), lh=(6, -18, 37), swing=(180, 6), flow=.4, bell=.15, seen=_UP),
    dict(at=(-1, 0, 1), lean=-7, nod=-5, twist=10, look=-8, lift=1, rh=(3, 11, 70), blade=(160, 84), lh=(5, -19, 37), flow=.55, bell=.3, drip=1.6, mouth='smile', seen=_UP)]


def hold(i):
    """There is a wind now, and it blows upwards."""
    s = math.sin(TAU * i / 4)
    return dict(at=(-1, 0, 1), lean=-7, nod=-5, twist=10, look=-8, lift=1, rh=(3, 11, 70 + (i == 1)), blade=(160, 84), lh=(5, -19, 37), swing=(180, 5 * s), flow=i / 4, bell=.42 + .1 * s, drip=2.2, mouth='smile', seen=_UP)


_DOWN = {'down': dict(rh=(20, 8, 33), blade=(6, -30)), 'up': dict(rh=(21, 11, 33), blade=(12, -8))}
FELL = [
    dict(at=(-3, 0, 1), lean=-13, nod=-6, twist=14, look=-12, lift=1, rh=(-5, 11, 70), blade=(176, 40), lh=(12, -16, 38), swing=(180, 12), flow=.1, bell=.3, seen=_UP),
    dict(at=(5, 0, -2), lean=10, nod=4, twist=0, rh=(17, 9, 62), blade=(0, 58), lh=(2, -18, 40), swing=(180, 40), sweep=[((-4, 11, 69), (178, 44)), ((8, 10, 70), (180, 86))], lf=(12, -5, 2, 16, -6), flow=.2, flare=.6),
    dict(at=(12, 0, -10), lean=30, nod=12, twist=-14, look=10, rh=(30, 5, 32), blade=(0, -12), lh=(-10, -18, 37), swing=(180, 72), sweep=[((18, 9, 61), (0, 58)), ((29, 6, 47), (0, 20))], lf=(21, -5, 0, 0, -6), rf=(-9, 5.4, 0, -34, 26), flow=.3, flare=1.3, seen={k: dict(v, sweep=[((15, 11, 62), (6, 64)), ((22, 10, 48), (6, 20))]) for k, v in _DOWN.items()}),
    dict(at=(13, 0, -12), lean=35, nod=14, twist=-16, look=12, rh=(29, 5, 24), blade=(0, -20), lh=(-11, -17, 37), swing=(180, 44), lf=(21, -5, 0, 0, -6), rf=(-9, 5.4, 0, -36, 26), flow=.4, flare=.9, seen=_DOWN),
    dict(at=(12, 0, -11), lean=32, nod=13, twist=-14, look=10, rh=(28, 5, 25), blade=(0, -21), lh=(-9, -17, 38), swing=(180, 14), lf=(21, -5, 0, 0, -6), rf=(-9, 5.4, 0, -34, 26), flow=.55, flare=.3, seen=_DOWN),
    dict(at=(5, 0, -5), lean=14, nod=8, twist=0, rh=(15, 14, 30), blade=(26, -28), lh=(3, -16, 38), lf=(12, -5, 0, 0, -6), flow=.7)]

# ---- I Am Enough: he draws it all in, and throws it from him; and his six shadows tear loose from his feet
_WIDE = dict(at=(1, 0, 0), lean=-9, nod=-9, lift=1, rh=(-1, 28, 46), blade=(94, 24), lh=(-1, -28, 46), mouth='open', eye='wide', rf=(-6, 8, 0, 0, 34), lf=(6, -8, 0, 0, -22))
SPLIT = [
    dict(at=(0, 0, -5), lean=17, nod=16, rh=(14, 4, 35), blade=(-34, -38), lh=(11, -8, 34), swing=(180, 12), eye='shut', mouth='grim', flow=.1, shut=.5, drip=0),
    dict(_WIDE, rh=(-3, 29, 50), blade=(98, 34), lh=(-3, -29, 50), swing=(-90, 78), bell=.95, flame=1.5, flow=.25, drip=2.2, sweep=[((13, 14, 38), (10, -10)), ((8, 24, 44), (58, 14))]),
    dict(_WIDE, swing=(-90, 44), bell=.6, flame=1.4, flow=.4, drip=2.4),
    dict(_WIDE, rh=(-1, 28, 45), lh=(-1, -28, 45), swing=(-90, 22), bell=.42, flame=1.3, flow=.55, drip=2.2)]
# and then he comes down on Lio himself, from above, with the pen ahead of him
_STUCK = dict(rf=(-8, 7, 0, -8, 34), lf=(13, -7, 0, 0, -14), eye='tight', drip=0)
DROP = [
    dict(at=(0, 0, 4), lean=6, nod=10, rh=(15, 9, 66), blade=(6, -80), lh=(-3, -23, 58), swing=(180, 118), rf=(-7, 6, 15, -34, 18), lf=(10, -5, 19, 6, -6), soar=.8, bell=.3, flow=.1, eye='wide', mouth='open', drip=0),
    dict(at=(1, 0, 2), lean=12, nod=14, rh=(17, 9, 60), blade=(6, -84), lh=(-6, -22, 62), swing=(180, 150), rf=(-12, 6, 10, -58, 18), lf=(3, -5, 13, -24, -6), soar=1.05, bell=.1, flow=.3, eye='wide', mouth='open', drip=0),
    dict(_STUCK, at=(3, 0, -17), lean=33, nod=15, rh=(21, 13, 38), blade=(10, -80), lh=(-4, -25, 45), swing=(180, 104), soar=.72, bell=.5, flow=.45, mouth='open'),
    dict(_STUCK, at=(3, 0, -16), lean=31, nod=18, rh=(21, 13, 39), blade=(10, -80), lh=(2, -22, 33), swing=(180, 34), soar=.24, bell=.5, flow=.6, mouth='grim'),
    dict(_STUCK, at=(3, 0, -14), lean=28, nod=18, rh=(21, 13, 40), blade=(11, -79), lh=(8, -18, 30), swing=(180, 8), flow=.75, mouth='open')]

# ---- somebody strikes him from behind: he is thrown forward, over his own feet
REEL = [
    dict(at=(6, 0, -3), lean=-15, nod=-18, twist=0, look=0, rh=(-6, 22, 50), blade=(130, 34), lh=(-3, -21, 48), swing=(180, 50), rf=(-6, 6, 3, -20, 30), lf=(4, -5, 4, 10, -6), eye='wide', mouth='open', flow=.1, flare=-.8, drip=0),
    dict(at=(12, 0, -6), lean=14, nod=-6, twist=10, look=-6, rh=(6, 24, 42), blade=(96, 20), lh=(14, -20, 42), swing=(180, 58), rf=(-4, 6, 2, -46, 26), lf=(17, -5, 1, 12, -6), eye='wide', mouth='open', flow=.22, flare=.7, drip=0),
    dict(at=(14, 0, -11), lean=32, nod=8, twist=14, look=-10, rh=(18, 20, 28), blade=(50, -24), lh=(24, -15, 34), swing=(0, 34), rf=(4, 6, 0, -20, 28), lf=(20, -5, 0, 0, -6), eye='tight', mouth='open', flow=.34, flare=.5, drip=0),
    dict(at=(12, 0, -10), lean=28, nod=18, twist=8, look=-6, rh=(20, 16, 34), blade=(30, -62), lh=(18, -15, 33), swing=(180, 12), rf=(2, 6, 0, -8, 28), lf=(17, -5, 0, 0, -6), eye='tight', mouth='grim', flow=.48, drip=0)]


def dazed(i):
    """He holds himself up on his sword and looks round for who that was."""
    b = (0, 1, 1, 0)[i]
    lean = {'side': dict(lh=(19, -11, 30 - b)), 'side-left': dict(rh=(23, 12, 43 - b), blade=(8, -78))}
    return dict(at=(5, 0, -6), lean=22, nod=(14, 18, 16, 12)[i], look=(0, 14, 22, 10)[i], twist=(0, 5, 8, 4)[i], lift=-b, eye=('tight', 'down', 'down', 'tight')[i], mouth='open', rh=(20, 14, 43 - b), blade=(12, -78), lh=(11, -16, 30 - b),
                swing=(90, 6 * (i - 1.5)), flow=i / 4, flame=(.7, .6, .55, .66)[i], lf=(12, -5, 0, 0, -6), seen=lean, drip=.6)


# ---- and at last he can't: down on his right knee
_K = dict(knee=True, rf=(-12.4, 5.4, .6, -76, 6), lf=(12, -5, 0, 0, -6))
KNEEL = [
    dict(at=(2, 0, -6), lean=16, nod=10, rh=(18, 15, 40), blade=(16, -74), lh=(8, -17, 30), eye='wide', mouth='open', flow=.1, drip=0),
    dict(_K, at=(1, 0, -14), lean=20, nod=6, rh=(20, 14, 41), blade=(10, -82), lh=(12, -16, 27), eye='tight', mouth='open', flow=.25, drip=0),
    dict(_K, at=(1, 0, -16), lean=26, nod=16, rh=(21, 13, 41), blade=(8, -82), lh=(14, -16, 26.4), eye='tight', mouth='grim', flow=.4, drip=0),
    dict(_K, at=(1, 0, -16), lean=22, nod=2, rh=(21, 13, 42), blade=(8, -82), lh=(14, -16, 26.4), eye='wide', mouth='calm', flow=.55, drip=0)]


# ---- he comes up out of the ink that has run off the pages: first there is only the shape of him
def form(i):
    z = (-64, -52, -38, -24, -12, -3, 1, 0)[i]
    wet = (1, 1, 1, 1, .8, .5, .2, 0)[i]
    return dict(at=(0, 0, z), lean=(20, 14, 8, 2, -3, -6, -2, 0)[i], nod=(30, 28, 24, 18, 12, 4, 0, 2)[i], rf=(-5.2, 5.6, z, 0, 32), lf=(5.6, -4.4, z, 0, -8), rh=(5, 15.4, 32 + z + (0, 0, 2, 4, 4, 2, 1, 0)[i]), blade=(58, -44 - 30 * wet),
                lh=(8.6, -15.6, 36 + z), eye='shut' if i < 5 else 'down' if i < 6 else 'rest', wet=wet, bell=(0, 0, .1, .2, .35, .3, .1, 0)[i], shut=.6 * wet, flow=i / 8, flame=(0, 0, 0, 0, .1, .5, 1.2, 1)[i], drip=(0, 0, 0, 1, 1.6, 1.4, 1, 1)[i])


# ---- and he cracks, as ink does that has dried, and crumbles
def crumble(i):
    return dict(KNEEL[3], nod=(2, 0, -2, -3, -3, -3, -3, -3, -3, -3)[i], lean=(22, 20, 18, 17, 17, 17, 17, 17, 17, 17)[i], eye='wide' if i < 2 else 'shut', mouth='calm', flame=(.6, .4, .2, .1, 0, 0, 0, 0, 0, 0)[i],
                dust=(0, .06, .14, .24, .36, .48, .6, .72, .85, .97)[i])


# the action: how it is made, its drawings, how long each is up (in twelfths of a second), whether it goes round, what it follows
ACTIONS = {'idle': (idle, 8, 2, True, None), 'walk': (walk, 8, 1, True, None), 'dash': (dash, 3, 1, False, 'idle'),
           'cut_windup': (CUT_UP.__getitem__, 3, 2, False, 'idle'), 'cut': (CUT.__getitem__, 5, 1, False, 'cut_windup'), 'back_windup': (BACK_UP.__getitem__, 1, 2, False, 'cut'), 'back': (BACK.__getitem__, 5, 1, False, 'back_windup'),
           'swing': (swing, 6, 1, False, None), 'pour_windup': (POUR_UP.__getitem__, 3, 2, False, 'idle'), 'pour': (POUR.__getitem__, 4, 1, False, 'pour_windup'),
           'raise': (RAISE.__getitem__, 4, 2, False, 'idle'), 'hold': (hold, 4, 1, True, None), 'fell': (FELL.__getitem__, 6, 1, False, 'raise'),
           'split': (SPLIT.__getitem__, 4, 2, False, 'idle'), 'drop': (DROP.__getitem__, 5, 1, False, None),
           'reel': (REEL.__getitem__, 4, 1, False, 'idle'), 'dazed': (dazed, 4, 2, True, None), 'kneel': (KNEEL.__getitem__, 4, 2, False, 'dazed'),
           'form': (form, 8, 2, False, None), 'crumble': (crumble, 10, 2, False, 'kneel')}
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
