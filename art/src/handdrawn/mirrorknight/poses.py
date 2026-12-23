"""The Mirror Knight's animations, as poses of his skeleton: one set of poses drives all eight views.

Timed at 12 drawings a second: a build-up is drawn on twos, a strike on ones, with the blade's crescent where it goes too fast to
be seen. He fights as Lio does, only too well: every pose is one a statue would take. He winds up the other way first, swings past
where he is going, and settles; his cape comes after him by a drawing or two. Each strike lands on the drawing in its middle.

A pose is written as Lio would take it, the sword in his right hand, and `reflected` turns it over: this is his reflection.

Plan before drawing: `python3 -m handdrawn.mirrorknight --plan` draws every action as its shapes and the paths they travel.
"""
import math

from .skeleton import STANCE, Pose, reflected

FPS = 12
WALK_SPEED, RUN_SPEED = 36.0, 78.0                  # px a second: how fast a planted foot goes back under him
# at rest, two views would hide his sword hand, one behind the shield and one behind the cape
REST = {'side': dict(rh=(15, 13, 33), blade=(20, -28), aft=6, shield=(-60, 4, 0)), 'up-side': dict(blade=(105, -30), out=7, fore=-2),
        'up': dict(blade=(70, -30), out=4)}


def rest(z=0, f=0):
    """That staging, going up and down with him."""
    return {v: {k: (q[0] + f, q[1], q[2] + z) if k == 'rh' else q for k, q in kw.items()} for v, kw in REST.items()}


def idle(i):
    """He stands to be looked at: the breath quick in, held, slow out; his hands and his chin ride it a beat late, and the light
    wanders over the mirror."""
    lift, hang = (0, 1, 1, 1, 1, 0, 0, 0)[i], (0, 0, 0, 0, 0, 1, 0, 0)[i]
    return dict(lift=lift, rise=(0, -1, 0, 0, 0, 1, 0, 0)[i], hang=hang, glint=(0, 1, 2, 3, 2, 1, 0, -1)[i], flow=i / 8, seen=rest(lift + hang))


DUTY = 7 / 12                                       # how much of a stride a foot is on the ground


def _step(side, u):
    """A foot, u of the way round from where its heel comes down: it stands still on the ground, which goes back under him, rolls
    off over the toes, and swings through."""
    reach = WALK_SPEED * DUTY / 2
    out = STANCE[side][4] * .5
    if u < DUTY:
        late = max(0, (u - DUTY + 2.4 / 12) / (2.4 / 12))
        return reach - WALK_SPEED * u, side * 5.4, 2 * late, 18 if u < .5 / 12 else -24 * late, out
    w = (u - DUTY) / (1 - DUTY)
    return -reach + 2 * reach * w ** .85, side * (5.4 + .8 * math.sin(math.pi * w)), 2 + 4.6 * math.sin(math.pi * min(1, w * 1.05) ** .9), -30 + 50 * w, out


def walk(i):
    """A measured stride, chest out and chin up, as down an aisle."""
    h, s = (i - 4) % 6, math.sin(math.tau * (i + 1) / 12)
    z = (-2, -3, -2, -1, 0, -1)[h]
    f = 3.4 * s
    return dict(at=(0, (-1, -1, -1, 0, 0, 1, 1, 1, 1, 0, 0, -1)[i], z), rise=(0, 1, 0, 0, 0, 0)[h], lean=3, twist=5 * s, look=-5 * s, nod=-1,
                fore=-f, aft=-.6 * f, hang=(0, -1, 0, 0, 0, 0)[h], rf=_step(1, (i + 8) / 12 % 1), lf=_step(-1, (i + 2) / 12 % 1),
                flow=i / 12, wind=.16, glint=(0, 1, 2, 3, 4, 3, 2, 1, 0, -1, -2, -1)[i], seen=rest(z, -f))


def _stride(side, u):
    """The same, running: a third of the time on the ground."""
    duty = 1 / 3
    reach = RUN_SPEED * .5 * duty / 2
    if u < duty:
        return 3 + reach - RUN_SPEED * .5 * u, side * 4.6, 0, 6 - 26 * u / duty, 0
    w = (u - duty) / (1 - duty)
    f = -(3.6 + reach) - 7 * math.sin(math.pi * min(1, w * 1.9)) if w < .5 else 0
    return (f if w < .5 else -10 + 24 * (w - .5) * 2), side * 4.8, (3 + 13 * math.sin(math.pi * min(1, w * 1.2 + .05)) ** .8 if w < .82 else 5), -58 + 70 * w, 0


def run(i):
    """Quick and low, the shield ahead and the blade streaming behind him."""
    h = i % 3
    z = (-4, -2, 1)[h]
    s = math.sin(math.tau * i / 6)
    return dict(at=(2, 0, z), rise=(1, 0, -1)[h], lean=20, nod=4, twist=10 + 6 * s, look=-10 - 6 * s, rh=(-9 + 3 * s, 16, 32 + z), blade=(158, -14 + 4 * s), lh=(15 - 2 * s, -10, 38 + z),
                shield=(-30, 0, 0), rf=_stride(1, (i + 3) / 6 % 1), lf=_stride(-1, i / 6), flow=i / 6, wind=.72, late=1.4, glint=(0, 2, 4, 6, 3, 1)[i])


# the cut from his sword side: he shows the blade behind his shoulder, then it goes round before him, level, in one crescent
RF, LF = (-8, 8, 0, 0, 34), (7, -7, 0, 0, -8)       # his weight on the back foot
DRAW_BACK = [
    dict(at=(1, 0, -1), lean=8, twist=-6, nod=2, rh=(13, 13, 31), blade=(60, 20)),
    dict(at=(-1, 1, -2), lean=2, twist=20, look=-18, rh=(6, 23, 40), blade=(128, 44), lh=(13, -12, 36), shield=(-24, 4, 0), seen={'side': dict(rh=(12, 16, 38), blade=(40, 48))}),
    dict(at=(-3, 1, -4), lean=-3, twist=38, look=-36, nod=-2, rh=(-5, 24, 48), blade=(164, 26), lh=(16, -9, 38), shield=(-12, 4, 0), mouth='grin',
         seen={'down': dict(blade=(140, 36)), 'up': dict(blade=(136, 34)), 'up-side': dict(blade=(160, 36)), 'down-side': dict(rh=(-2, 26, 44), blade=(110, 36))}),
    dict(at=(-4, 1, -5), lean=-5, twist=48, look=-46, nod=-2, rh=(-10, 21, 49), blade=(178, 14), lh=(17, -8, 39), shield=(-6, 6, 0), mouth='grin',
         seen={'down': dict(blade=(146, 26)), 'up': dict(blade=(142, 22)), 'up-side': dict(blade=(170, 28)), 'down-side': dict(rh=(-6, 27, 42), blade=(104, 24))})]
CUT = [
    dict(at=(1, 1, -2), lean=6, twist=26, look=-24, rh=(0, 25, 47), blade=(150, 22), lh=(11, -15, 37), shield=(-34, 4, 0), rf=(-2, 8, 4, 10, 20), wind=.2,
         seen={'down': dict(blade=(130, 30)), 'up': dict(blade=(128, 28)), 'down-side': dict(rh=(-2, 27, 46), blade=(108, 26))}),
    dict(at=(4, 0, -1), lean=12, twist=0, nod=4, rh=(13, 18, 44), blade=(74, 14), lh=(3, -20, 36), shield=(-66, 0, 0), rf=(8, 7.4, 4, 16, 10), wind=.4,
         sweep=[((0, 25, 47), (156, 22)), ((7, 23, 46), (114, 18))]),
    dict(at=(6, -1, -3), lean=18, twist=-26, look=14, nod=6, rh=(17, 5, 40), blade=(12, 4), lh=(-1, -22, 34), shield=(-86, 0, 0), rf=(12, 7, 0, 0, 8), wind=.5,
         sweep=[((9, 21, 45), (96, 16)), ((15, 13, 43), (52, 10))]),
    dict(at=(7, -1, -5), lean=22, twist=-42, look=26, nod=8, rh=(14, -9, 35), blade=(-46, -6), lh=(-4, -23, 32), shield=(-100, 0, 0), rf=(13, 7, 0, 0, 8), wind=.4,
         sweep=[((17, 9, 41), (24, 6)), ((17, -1, 38), (-12, 0))]),
    dict(at=(7, -1, -5), lean=20, twist=-54, look=38, nod=6, rh=(8, -14, 34), blade=(-96, -4), lh=(-7, -22, 31), shield=(-112, 0, 0), rf=(13, 7, 0, 0, 8), wind=.2,
         sweep=[((15, -8, 36), (-40, -4)), ((12, -12, 35), (-70, -5))],
         seen={'side': dict(blade=(-70, -8)), 'up-side': dict(blade=(-74, 6))}),
    dict(at=(5, -1, -4), lean=14, twist=-46, look=34, nod=4, rh=(6, -13, 35), blade=(-104, 6), lh=(-6, -21, 31), shield=(-106, 2, 0), rf=(12, 7, 0, 0, 10), wind=.06,
         seen={'side': dict(blade=(-72, 6)), 'up-side': dict(blade=(-76, 14))})]


def slash_windup(i):
    return dict(DRAW_BACK[i], flow=i / 8, rf=None if i == 0 else RF, lf=None if i == 0 else LF)


def slash(i):
    return dict(CUT[i], flow=.5 + i / 12, lf=LF, mouth='grin' if i < 5 else 'smile')


# and back again, from where that one ended: the same cut, the other way round
RETURN = [
    dict(at=(4, -1, -5), lean=12, twist=-56, look=46, rh=(3, -14, 37), blade=(-122, 12), lh=(-6, -20, 31), shield=(-108, 2, 0), wind=.1,
         seen={'side': dict(blade=(-84, 14)), 'up-side': dict(blade=(-92, 18)), 'down': dict(blade=(-112, 24))}),
    dict(at=(6, 0, -4), lean=16, twist=-34, look=24, rh=(12, -9, 40), blade=(-70, 12), lh=(-8, -19, 32), shield=(-116, 0, 0), wind=.3,
         sweep=[((3, -14, 37), (-126, 12)), ((8, -13, 39), (-98, 13))]),
    dict(at=(8, 0, -4), lean=18, twist=-8, nod=4, rh=(18, 4, 42), blade=(-10, 6), lh=(-8, -19, 33), shield=(-118, 0, 0), wind=.5,
         sweep=[((13, -8, 40), (-76, 12)), ((17, -2, 41), (-42, 9))]),
    dict(at=(8, 1, -3), lean=14, twist=22, look=-18, nod=2, rh=(12, 21, 43), blade=(54, 8), lh=(-4, -20, 34), shield=(-104, 0, 0), wind=.5,
         sweep=[((19, 5, 42), (-6, 6)), ((17, 14, 43), (24, 7))]),
    dict(at=(7, 1, -2), lean=8, twist=40, look=-36, nod=0, rh=(2, 24, 45), blade=(104, 10), lh=(3, -18, 35), shield=(-84, 0, 0), wind=.3,
         sweep=[((13, 19, 43), (50, 8)), ((8, 22, 44), (78, 9))],
         seen={'side': dict(rh=(12, 18, 42), blade=(30, 24))}),
    dict(at=(4, 1, -2), lean=5, twist=26, look=-22, rh=(3, 24, 41), blade=(98, 18), lh=(7, -16, 35), shield=(-60, 2, 0), wind=.1, seen={'side': dict(rh=(10, 18, 38), blade=(24, 10))})]


def back(i):
    return dict(RETURN[i], flow=i / 12, rf=(13, 7, 0, 0, 8) if i < 5 else (9, 7.4, 2, 8, 14), lf=LF, mouth='grin' if i < 5 else 'smile')


# the step through the mirror: he raises the blade before his face, as the statue does, and turns to light from the feet up; then he
# comes down out of the light, blade first
SALUTE = [
    dict(at=(0, 0, -1), lean=6, nod=6, rh=(14, 8, 30), blade=(20, 20)),
    dict(at=(0, 0, 0), lean=0, nod=-2, rh=(14, 5, 41), blade=(0, 78), lh=(9, -14, 32), shield=(-50, 4, 0), light=.16),
    dict(at=(0, 0, 1), lean=-3, nod=-6, rh=(13, 4, 45), blade=(0, 86), lh=(6, -15, 32), shield=(-60, 6, 0), light=.42, wind=.1),
    dict(at=(0, 0, 3), lean=-5, nod=-9, rh=(12, 4, 48), blade=(0, 90), lh=(3, -16, 32), shield=(-70, 6, 0), light=.74, wind=.2, rf=(-4, 6, 1, -20, 20), lf=(4, -6, 1, -20, -10))]
FALL = [
    dict(at=(-2, 0, 7), lean=2, nod=8, rh=(4, 8, 56), blade=(178, 34), lh=(6, -17, 46), shield=(-56, -10, 0), rf=(-14, 6, 9, -50, 10), lf=(3, -6, 14, -30, 0), wind=.9, light=.5),
    dict(at=(1, 0, 6), lean=12, nod=14, rh=(13, 6, 54), blade=(0, 62), lh=(3, -19, 47), shield=(-70, -10, 0), rf=(-13, 6, 8, -50, 10), lf=(8, -6, 9, -16, 0), wind=1, light=.2, dip=0,
         sweep=[((4, 8, 57), (178, 50)), ((9, 7, 57), (0, 104))],
         seen={k: dict(blade=(40, 50), sweep=[((4, 8, 57), (130, 40)), ((9, 7, 57), (90, 56))]) for k in ('down', 'up')}),
    dict(at=(4, 0, 0), lean=30, nod=20, rh=(21, 4, 42), blade=(0, 2), lh=(0, -21, 40), shield=(-86, 0, 0), rf=(-10, 6.6, 2, -30, 14), lf=(12, -6.4, 2, 6, 0), wind=1, dip=0,
         sweep=[((14, 5, 53), (0, 58)), ((19, 5, 48), (0, 30))],
         seen={k: dict(blade=(16, -4), sweep=[((14, 6, 53), (40, 50)), ((19, 5, 48), (28, 24))]) for k in ('down', 'up')}),
    dict(at=(6, 0, -12), lean=40, nod=22, rh=(22, 4, 22), blade=(0, -30), lh=(-3, -23, 26), shield=(-96, 0, 0), rf=(-11, 7.4, 0, 0, 24), lf=(14, -7, 0, 0, -8), wind=.7, dip=0,
         sweep=[((22, 4, 38), (0, 0)), ((23, 4, 30), (0, -16))],
         seen={k: dict(sweep=[((22, 4, 38), (16, -2)), ((23, 4, 30), (8, -18))]) for k in ('down', 'up')}),
    dict(at=(6, 0, -10), lean=36, nod=18, rh=(22, 4, 23), blade=(0, -32), lh=(-2, -23, 28), shield=(-92, 0, 0), rf=(-11, 7.4, 0, 0, 24), lf=(14, -7, 0, 0, -8), wind=.3),
    dict(at=(3, 0, -5), lean=16, nod=8, rh=(16, 9, 30), blade=(30, -20), lh=(4, -20, 32), shield=(-70, 2, 0), rf=(-7, 7.4, 0, 0, 26), lf=(9, -7, 0, 0, -8), wind=.1)]


def blink_windup(i):
    return dict(SALUTE[i], flow=i / 8)


def blink(i):
    return dict(FALL[i], flow=.5 + i / 12, late=1.6, mouth='grin' if i < 4 else 'smile')


# the guard: all of him goes behind the mirror, the blade held back over its rim. (The first two drawings raise it, the others hold)
def guard(i):
    if i == 0:
        return dict(at=(1, 0, -1), lean=6, lh=(13, -10, 34), shield=(-26, 4, 0), rh=(4, 20, 31), blade=(80, -4), flow=0)
    b = (0, 0, 0, 1, 1, 0)[i]
    return dict(at=(-2, 0, -7 + b), lean=16, twist=16, look=-14, nod=0, lh=(19 if i == 1 else 18, -3, 36 + b), shield=(0, 2, 0), rh=(-6, 20, 29 + b), blade=(62, 4),
                rf=(-10, 8, 0, 0, 34), lf=(8, -7, 0, 0, -8), flow=(i - 2) / 4, glint=(0, -4, -2, 2, 6, 10)[i],
                seen={'side': dict(rh=(2, 18, 23 + b), blade=(8, -8)), 'up': dict(blade=(84, 10)), 'up-side': dict(blade=(100, 0))})


# the mirror rings: he holds it out before him, swings wide, and strikes it with the flat of his blade
OPEN = [
    dict(at=(0, 0, -1), lean=6, lh=(14, -10, 34), shield=(-20, 4, 0), rh=(12, 17, 30), blade=(50, 10)),
    dict(at=(-1, 0, -2), lean=0, twist=16, look=-14, lh=(17, -6, 40), shield=(-6, 0, 0), rh=(6, 25, 40), blade=(80, 34)),
    dict(at=(-2, 0, -2), lean=-6, twist=30, look=-28, nod=-4, lh=(17, -5, 45), shield=(0, -10, 0), rh=(-4, 27, 50), blade=(108, 44), glint=5, wind=.1, seen={'side': dict(blade=(158, 34))}),
    dict(at=(-3, 0, -2), lean=-9, twist=38, look=-36, nod=-6, lh=(17, -5, 47), shield=(4, -14, 0), rh=(-8, 26, 52), blade=(120, 44), glint=9, wind=.1, seen={'side': dict(blade=(168, 26))})]
RING = [
    dict(at=(0, 0, -2), lean=0, twist=18, look=-16, lh=(18, -4, 45), shield=(4, -8, 0), rh=(4, 26, 48), blade=(84, 30), glint=9, wind=.2, seen={'side': dict(blade=(60, 30))}),
    dict(at=(2, 0, -3), lean=6, twist=2, lh=(19, -4, 42), shield=(4, -2, 0), rh=(16, 18, 43), blade=(24, 14), wind=.3,
         sweep=[((-2, 27, 51), (106, 44)), ((9, 24, 47), (60, 26))]),
    dict(at=(3, 0, -4), lean=9, twist=-8, look=6, lh=(18, -4, 40), shield=(6, 0, 0), rh=(20, 11, 41), blade=(-34, 8), flash=.5, wind=.4,
         sweep=[((13, 21, 45), (40, 20)), ((18, 15, 43), (4, 12))]),
    dict(at=(1, 0, -5), lean=2, twist=6, look=-4, nod=-4, lh=(14, -14, 42), shield=(-20, -8, 0), rh=(13, 21, 42), blade=(52, 20), flash=1, wind=.8),
    dict(at=(-1, 0, -4), lean=-6, twist=12, look=-10, nod=-8, lh=(7, -20, 43), shield=(-44, -14, 0), rh=(4, 25, 41), blade=(86, 20), flash=.6, wind=.6, seen={'side': dict(blade=(40, 14))}),
    dict(at=(0, 0, -2), lean=0, twist=4, look=-2, nod=-2, lh=(9, -16, 37), shield=(-38, 0, 0), rh=(8, 20, 36), blade=(64, 0), wind=.2)]
BASE = dict(rf=(-7, 8, 0, 0, 30), lf=(8, -7, 0, 0, -8))


def reflect_windup(i):
    return dict(OPEN[i], flow=i / 8, **({} if i == 0 else BASE))


def reflect(i):
    return dict(RING[i], flow=.5 + i / 12, mouth='grin' if i in (2, 3, 4) else 'smile', **BASE)


# the lunge that ends the dance: drawn like a bow, the blade level by his cheek; then one long line from his back foot to its point.
# Where the sword is on his far side, he lowers the shield, and aims along the blade
LOW = dict(lh=(12, -12, 29), shield=(-30, 0, 0))
AIM = [
    dict(at=(1, 0, -3), lean=10, rh=(10, 16, 32), blade=(20, 4), lh=(13, -12, 34), shield=(-30, 2, 0)),
    dict(at=(-3, 0, -5), lean=6, twist=26, look=-24, rh=(-4, 22, 37), blade=(6, 2), lh=(17, -8, 38), shield=(-14, 0, 0), seen={'side': dict(LOW, rh=(8, 14, 34), blade=(10, 6))}),
    dict(at=(-6, 0, -8), lean=6, twist=42, look=-40, rh=(-15, 19, 38), blade=(2, 1), lh=(18, -6, 40), shield=(-8, 0, 0), mouth='grin', seen={'side': dict(LOW, rh=(4, 14, 38), blade=(4, 2)), 'down-side': dict(rh=(2, 17, 38), lh=(14, -15, 30), shield=(-32, 0, 0))}),
    dict(at=(-7, 0, -9), lean=6, twist=50, look=-48, rh=(-19, 17, 38), blade=(0, 1), lh=(19, -5, 40), shield=(-6, 0, 0), mouth='grin', seen={'side': dict(LOW, rh=(0, 14, 40)), 'down-side': dict(rh=(-2, 18, 38), lh=(14, -16, 30), shield=(-34, 0, 0))})]
BOW = dict(rf=(-13, 8, 0, 0, 40), lf=(9, -7, 0, 0, -4))
FLY = [
    dict(at=(-1, 0, -4), lean=22, twist=10, look=-8, nod=4, rh=(6, 16, 37), blade=(0, 1), lh=(3, -18, 38), shield=(-70, 0, 0), rf=(-19, 7, 1, -36, 20), lf=(11, -7, 3, 14, 0), wind=.6, seen={'side': dict(rh=(10, 14, 31))}),
    dict(at=(0, 0, -6), lean=36, twist=-22, look=20, nod=8, rh=(20, 6, 36), blade=(0, 0), lh=(-14, -20, 40), shield=(-130, 0, 0), rf=(-20, 7, 4, -54, 10), lf=(13, -6.6, 1, 4, 0), wind=1, thrust=.6, seen={'side': dict(rh=(20, 5, 30))}),
    dict(at=(1, 0, -8), lean=40, twist=-30, look=28, nod=8, rh=(21, 3, 35), blade=(0, 0), lh=(-18, -18, 41), shield=(-140, 0, 0), rf=(-20, 7, 3, -54, 10), lf=(15, -6.6, 0, 0, 0), wind=1, thrust=1, seen={'side': dict(rh=(21, 3, 30))}),
    dict(at=(1, 0, -8), lean=40, twist=-32, look=30, nod=8, rh=(21, 2, 35), blade=(-2, 0), lh=(-18, -18, 40), shield=(-140, 0, 0), rf=(-20, 7, 2, -50, 10), lf=(15, -6.6, 0, 0, 0), wind=1, thrust=1, seen={'side': dict(rh=(21, 2, 30))}),
    dict(at=(1, 0, -9), lean=30, twist=-26, look=22, nod=8, rh=(20, 0, 34), blade=(-14, -8), lh=(-15, -20, 37), shield=(-124, 0, 0), rf=(-18, 7, 0, -20, 20), lf=(15, -7, 0, 10, 0), wind=.5, seen={'side': dict(rh=(20, 0, 30))}),
    dict(at=(1, 0, -5), lean=14, twist=-8, look=6, nod=4, rh=(14, 10, 33), blade=(20, -14), lh=(-1, -19, 34), shield=(-80, 0, 0), rf=(-10, 7.4, 0, 0, 26), lf=(10, -7, 0, 0, -4), wind=.1)]


def lunge_windup(i):
    return dict(AIM[i], flow=i / 8, **({} if i == 0 else BOW))


def lunge(i):
    return dict(FLY[i], flow=i / 6, late=1.4, mouth='grin' if i < 5 else 'smile')


# his fall: the last blow goes through him like a stone through a pane. The smile goes first. He looks at the crack, goes down on
# one knee, and holds himself up on his sword
KNEEL = dict(rf=(-16, 7, 1, -46, 14), lf=(10, -7, 0, 0, -6))
BREAK = [
    dict(at=(-4, 0, 0), lean=-14, twist=-10, nod=-18, rh=(2, 24, 42), blade=(94, 34), lh=(0, -23, 42), shield=(-80, 0, 10), rf=(-10, 8, 0, 0, 30), lf=(5, -7, 0, 14, -10), eye='wide', mouth='open',
         crack=1, wind=.3),
    dict(at=(-6, 0, -1), lean=-18, twist=-6, nod=-20, rh=(-2, 24, 46), blade=(104, 40), lh=(-3, -23, 46), shield=(-88, -8, 16), rf=(-12, 8, 0, 0, 30), lf=(3, -7, 2, 22, -10), eye='wide', mouth='open',
         crack=1, wind=.4),
    dict(at=(-4, 0, -3), lean=2, twist=0, nod=10, rh=(6, 21, 34), blade=(80, -10), lh=(8, -14, 33), shield=(-60, 0, 10), rf=(-10, 8, 0, 0, 30), lf=(5, -7, 0, 0, -10), eye='wide', mouth='flat', crack=2),
    dict(at=(0, 0, -9), lean=20, nod=22, rh=(17, 13, 32), blade=(16, -64), lh=(9, -17, 24), shield=(-60, 0, 20), rf=(-14, 7.4, 1, -30, 20), lf=(8, -7, 0, 0, -8), eye='shut', mouth='flat', crack=2),
    dict(KNEEL, at=(1, 0, -17), lean=30, nod=30, rh=(22, 6, 32), blade=(6, -74), lh=(10, -18, 14), shield=(-62, 0, 24), eye='shut', mouth='flat', crack=2, wind=.3),
    dict(KNEEL, at=(1, 0, -15), lean=22, nod=20, rh=(22, 6, 34), blade=(6, -74), lh=(9, -18, 15), shield=(-62, 0, 24), eye='shut', mouth='flat', crack=3, wind=.1),
    dict(KNEEL, at=(1, 0, -16), lean=24, nod=12, rh=(22, 6, 33), blade=(6, -74), lh=(9, -18, 14), shield=(-62, 0, 24), eye='rest', mouth='flat', crack=3),
    dict(KNEEL, at=(1, 0, -16), lean=22, nod=2, rh=(22, 6, 33), blade=(6, -74), lh=(9, -18, 14), shield=(-62, 0, 24), eye='rest', mouth='flat', crack=3)]


def death(i):
    return dict(BREAK[i], flow=i / 8, late=1.4)


# the action: how it is made, its drawings, how long each is up (in twelfths of a second), whether it goes round, what it follows
ACTIONS = {'idle': (idle, 8, 2, True, None), 'walk': (walk, 12, 1, True, None), 'run': (run, 6, 1, True, None),
           'slash_windup': (slash_windup, 4, 2, False, 'idle'), 'slash': (slash, 6, 1, False, 'slash_windup'), 'back': (back, 6, 1, False, 'slash'),
           'blink_windup': (blink_windup, 4, 2, False, 'idle'), 'blink': (blink, 6, 1, False, None),
           'guard': (guard, 6, 2, False, 'idle'), 'reflect_windup': (reflect_windup, 4, 2, False, 'idle'), 'reflect': (reflect, 6, 1, False, 'reflect_windup'),
           'lunge_windup': (lunge_windup, 4, 2, False, 'idle'), 'lunge': (lunge, 6, 1, False, 'lunge_windup'), 'death': (death, 8, 1, False, 'idle')}
_made = {}


def poses(action):
    """The action's poses, each knowing the ones before it."""
    if action not in _made:
        make, n, _, loop, after = ACTIONS[action]
        ps = [Pose(**reflected(make(i))) for i in range(n)]
        lead = [] if loop or not after else poses(after)
        for i, p in enumerate(ps):
            p.before = [ps[(i - k) % n] for k in range(1, 5)] if loop else ([ps[i - k] for k in range(1, i + 1)] + lead[::-1])[:4]
        _made[action] = ps
    return _made[action]
