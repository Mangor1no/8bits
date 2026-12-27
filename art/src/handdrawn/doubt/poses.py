"""The animations of Lio's Doubt, as poses of his skeleton: one set of poses drives all eight views, and his two big sizes (each of them drawn at its own size, never scaled).

Timed at 12 drawings a second: a build-up is drawn on twos, a strike on ones. He is a boy who is far too big for himself: his boots flop, his scarf comes after him over the floor, and whatever he does he
looks after the cake. He is afraid while he strikes: he shuts his eyes and leans away from his own broom.

Plan before drawing: `python3 -m handdrawn.doubt --plan` draws every action as its shapes and the paths they travel.
"""
import math

from .skeleton import SIZES, Pose

FPS = 12
STEPS = 8                                           # drawings in his walk
WALK_SPEED = {'big': 64.0, 'mid': 58.0, 'small': 24.0}                                        # px a second: how fast a planted foot goes back under him
RUN_SPEED = {'big': 104.0, 'mid': 88.0}


def idle(i):
    """He breathes in short, holds it, and lets it go. His knees shake. Now and then he shuts his eyes and hopes."""
    s = math.sin(math.tau * i / 8)
    return dict(rests=True, at=(0, (0, 0, .7, -.7, .7, 0, 0, 0)[i], (0, 0, 0, 0, 0, 0, -.8, 0)[i]), lift=(0, 1, 1.4, 1.4, 1, 0, 0, -.6)[i], rise=(0, 0, .6, 0, 0, 0, -.8, 0)[i], hang=(0, .4, 1, 1, .6, 0, 0, -.4)[i], tin=(2.5 * s, 3 * math.sin(math.tau * (i - 1) / 8)), flow=i / 8,
                face='shut' if i == 6 else 'scared')


def _step(side, u, speed, k, n, duty=.62, wide=5.8, lift=6.5):
    """A foot, u of the way round from where it comes down: on the ground it goes back under him, then it comes forward, the toes last; the boot is too big for it."""
    whole = speed * n / FPS / k
    if u < duty:
        t = u / duty
        return whole * duty * (.5 - t) + 1, side * wide, 0, 16 * (1 - 6 * t) if t < .17 else -34 * max(0, (t - .72) / .28), side * 9
    w = (u - duty) / (1 - duty)
    return -whole * duty / 2 + whole * duty * (w * w * (3 - 2 * w)) + 1, side * (wide + .4), lift * math.sin(math.pi * w) ** .8, -40 * (1 - w) ** 1.6 + 18 * w, side * 9


def walk(i, size='big'):
    """The broom comes after him, and the scarf; the cake he carries before him like a full glass."""
    s, h = math.sin(math.tau * (i + .5) / STEPS), i % 4
    late = math.sin(math.tau * (i - .8) / STEPS)
    v, k = WALK_SPEED[size], SIZES[size]['k']
    return dict(at=(1, 1.3 * s, (-3.4, -4.4, -2.2, -1.2)[h]), lean=(11, 13, 11, 9)[h], twist=6 * s, look=-6 * s, tilt=2.4 * s, rise=(0, -.8, 0, .8)[h], rf=_step(1, i / STEPS, v, k, STEPS), lf=_step(-1, (i + STEPS // 2) / STEPS % 1, v, k, STEPS),
                rh=(-5 - 3 * s, 17, 27 + (0, -1, 0, 1)[h]), broom=(163, -50), hold=.46, lh=(15 + s, -9, 26.4 + (0, -.8, 0, .6)[h]), tin=(4 * late, 5 * late), flow=i / STEPS, wind=(-.16, 0, 0), face='scared',
                seen={'side-left': dict(rh=(-9 - 3 * s, 17, 28)), 'side': dict(lh=(18 + s, -8, 26))})


# "Okay. Okay okay okay." He pokes at him with the broom, as one does at a spider: away with it, and he doesn't look
FAR_ARM = (2, -17, 34)                              # where he keeps the cake out of it
JAB_UP = [dict(at=(-1, 0, -3), lean=0, twist=12, rh=(-3, 17, 30), broom=(12, -26), hold=.42, lh=(9, -14, 31), flow=.1), dict(at=(-4, 1, -5), lean=-8, twist=26, look=-14, nod=12, rh=(-11, 16, 32), broom=(5, -10), hold=.46, lh=FAR_ARM, tin=(-4, -8), flow=.24, face='hurt'),
          dict(at=(-5, 1, -6), lean=-11, twist=31, look=-18, nod=14, rh=(-14, 15, 33), broom=(4, -8), hold=.46, lh=FAR_ARM, tin=(-6, -10), flow=.38, face='hurt')]
JAB = [dict(at=(4, 0, -5), lean=12, twist=2, nod=14, rh=(12, 11, 32), broom=(1, -7), hold=.56, thrust=1.0, rf=(10, 6.6, 3, 14, 12), lf=(-4, -5.6, 0, -16, -12), lh=(-2, -17, 38), tin=(-14, -14), wind=(-.5, 0, .2), flow=.48, face='hurt'),
       dict(at=(8, -1, -8), lean=22, twist=-18, look=10, nod=14, rh=(25, 5, 32), broom=(-1, -8), hold=.62, thrust=.6, rf=(15, 6.6, 0, 0, 12), lf=(-6, -5.6, 0, -30, -12), lh=(-3, -17, 41), tin=(-18, -10), wind=(-.5, 0, .2), flow=.56, face='hurt'),
       dict(at=(7, -1, -7), lean=19, twist=-14, look=8, nod=10, rh=(22, 6, 31), broom=(-1, -10), hold=.62, rf=(15, 6.6, 0, 0, 12), lf=(-6, -5.6, 0, -24, -12), lh=(0, -17, 37), tin=(8, 6), flow=.68, face='try'),
       dict(at=(2, 0, -4), lean=6, twist=8, rh=(6, 14, 30), broom=(8, -24), hold=.5, rf=(6, 6.6, 0, 0, 12), lf=(-2, -5.6, 0, 0, -12), lh=(6, -15, 32), flow=.84, face='scared')]

# And then it isn't okay at all: he goes up with it, as high as he can, and comes down on the stones, boots, broom and all
LOWER = lambda z: {'side-left': dict(lh=(17, -15, z - 7)), 'down-side-left': dict(lh=(11, -20, z - 6)), 'side': dict(broom=(158, 40))}                       # (or one would see a cake instead of a face, or an arm)
BEHIND = {'up-side-left': dict(lh=(13, -20, 33)), 'down': dict(sweep=()), 'up': dict(sweep=())}
BEAT_UP = [dict(at=(-1, 0, -7), lean=17, twist=8, nod=12, rh=(3, 19, 27), broom=(74, -34), hold=.42, lh=(9, -16, 27), tin=(6, 0), flow=.1, face='try'), dict(at=(-2, 1, -2), lean=-5, twist=20, nod=-2, rh=(-3, 17, 48), broom=(126, 44), hold=.48, lh=(6, -18, 40), tin=(0, -8), wind=(0, 0, -.2), flow=.24, face='cry', seen=LOWER(38)),
           dict(at=(-3, 1, .6), lean=-12, twist=25, nod=-10, rh=(-6, 14, 52), broom=(150, 60), hold=.5, rf=(-3, 6, 0, -24, 18), lf=(2, -5.6, 0, -20, -12), lh=(4, -19, 46), tin=(0, -12), wind=(0, 0, -.3), flow=.38, face='cry', seen=LOWER(40))]
BEAT = [dict(at=(1, 0, 10), lean=-3, twist=12, nod=-6, rh=(6, 13, 61), broom=(96, 76), hold=.5, rf=(4, 7, 11, -26, 16), lf=(-5, -6, 13, -44, -12), lh=(2, -20, 58), tin=(-6, -10), wind=(-.1, 0, -.9), flow=.46, face='cry', seen={**LOWER(49), 'side': dict(broom=(132, 72))}),
        dict(at=(5, 0, -11), lean=30, twist=-3, nod=6, rh=(25, 8, 19), broom=(3, -34), hold=.6, sweep=[((11, 12, 52), (40, 58)), ((20, 10, 40), (14, 22)), ((25, 8, 28), (6, -8))], rf=(10, 9, 0, 0, 24), lf=(0, -9, 0, 0, -22), lh=(-5, -20, 40), tin=(-20, -8), wind=(-.2, 0, .9), flow=.54, face='hurt', seen=BEHIND),
        dict(at=(5, 0, -13), lean=33, twist=-3, nod=8, rh=(25, 8, 16), broom=(3, -30), hold=.6, rf=(10, 9, 0, 0, 24), lf=(0, -9, 0, 0, -22), lh=(-3, -20, 34), tin=(8, 4), wind=(-.1, 0, .5), puff=.5, flow=.62, face='hurt', seen=BEHIND), dict(at=(4, 0, -9), lean=24, twist=0, nod=10, rh=(21, 10, 21), broom=(4, -32), hold=.58, rf=(9, 8.6, 0, 0, 24), lf=(0, -8.6, 0, 0, -20), lh=(2, -18, 32), puff=.8, flow=.72, face='try', seen=BEHIND),
        dict(at=(1, 0, -4), lean=12, twist=6, nod=12, rh=(6, 15, 29), broom=(20, -48), hold=.48, rf=(5, 7.4, 0, 0, 20), lf=(1, -7, 0, 0, -14), lh=(9, -14, 28), puff=.6, flow=.86, face='scared')]

# Second Thoughts: over one shoulder with it, "...or...", over the other, and across the floor from there
HIGH_CAKE = (3, -19, 42)
RIGHT_UP = [dict(at=(0, 1, -2), lean=2, twist=16, rh=(-1, 18, 37), broom=(118, 6), hold=.46, lh=(10, -14, 29), flow=.1), dict(at=(-2, 3, -5), lean=-3, twist=34, look=-26, rh=(-9, 17, 45), broom=(140, 34), hold=.5, lh=(9, -15, 31), tin=(0, -6), flow=.24, face='try'),
            dict(at=(-2, 3, -6), lean=-4, twist=39, look=-31, rh=(-11, 16, 47), broom=(147, 42), hold=.5, lh=(9, -15, 32), tin=(0, -8), flow=.38, face='try')]
LEFT_UP = [dict(at=(0, -1, -2), lean=3, twist=-12, rh=(12, 7, 36), broom=(-34, 4), hold=.46, lh=(8, -17, 33), flow=.1), dict(at=(-2, -3, -5), lean=0, twist=-32, look=24, rh=(9, -7, 45), broom=(-118, 34), hold=.5, lh=HIGH_CAKE, tin=(0, 8), flow=.24, face='try'),
           dict(at=(-2, -3, -6), lean=-1, twist=-37, look=29, rh=(8, -9, 46), broom=(-126, 42), hold=.5, lh=HIGH_CAKE, tin=(0, 10), flow=.38, face='try')]
TO_LEFT = [dict(at=(0, 2, -2), lean=0, twist=22, look=-4, rh=(2, 15, 47), broom=(104, 58), hold=.5, lh=(10, -15, 31), flow=.46, face='unsure'), dict(at=(0, 0, 0), lean=1, twist=4, look=-4, rh=(11, 16, 38), broom=(66, 80), hold=.5, lh=(10, -16, 33), flow=.54, face='unsure'),
           dict(LEFT_UP[2], flow=.62)]
TO_RIGHT = [dict(at=(0, -2, -2), lean=1, twist=-20, look=6, rh=(16, 2, 33), broom=(-82, 36), hold=.5, lh=HIGH_CAKE, flow=.46, face='unsure'), dict(at=(0, 0, 0), lean=1, twist=2, look=-2, rh=(11, 16, 38), broom=(66, 80), hold=.5, lh=(10, -16, 33), flow=.54, face='unsure'),
            dict(RIGHT_UP[2], flow=.62)]
LOW = dict(rf=(8, 9, 0, 0, 24), lf=(3, -9, 0, 0, -18), hold=.62)
FROM_LEFT = [dict(LOW, at=(3, -2, -7), lean=19, twist=-20, look=12, rh=(17, -5, 28), broom=(-62, -20), lh=(-1, -20, 40), tin=(0, 14), sweep=[((8, -9, 42), (-124, 24)), ((13, -8, 34), (-94, -4))], wind=(-.3, .3, .1), flow=.7, face='hurt'),
             dict(LOW, at=(4, 0, -9), lean=25, twist=8, look=-6, nod=10, rh=(22, 7, 24), broom=(-4, -27), lh=(-3, -19, 37), tin=(-6, 16), sweep=[((17, -5, 28), (-62, -20)), ((21, 1, 25), (-34, -26))], wind=(-.3, -.4, .1), flow=.76, face='hurt'),
             dict(LOW, at=(4, 2, -9), lean=22, twist=30, look=-22, nod=10, rh=(15, 18, 25), broom=(66, -24), lh=(6, -17, 34), tin=(-4, -8), sweep=[((22, 7, 24), (-4, -27)), ((20, 13, 24), (32, -27))], wind=(0, -.6, .1), flow=.84, face='hurt'),
             dict(LOW, at=(1, 4, -7), lean=13, twist=43, look=-32, nod=4, rh=(-1, 22, 31), broom=(120, -8), lh=(11, -14, 31), tin=(0, -12), sweep=[((9, 21, 27), (92, -18))], wind=(.1, -.4, .1), flow=.92, face='shut'),
             dict(at=(0, 1, -3), lean=6, twist=16, look=-8, rh=(1, 18, 31), broom=(98, -50), hold=.42, lh=(12, -12, 28), tin=(0, 4), flow=.02, face='scared')]
FROM_RIGHT = [dict(LOW, at=(3, 2, -7), lean=17, twist=16, look=-8, rh=(12, 18, 30), broom=(62, -18), lh=(5, -18, 38), tin=(0, -12), sweep=[((-6, 17, 43), (138, 24)), ((3, 20, 36), (98, -2))], wind=(-.3, -.3, .1), flow=.7, face='hurt'),
              dict(LOW, at=(4, 0, -9), lean=25, twist=-10, look=6, nod=10, rh=(22, 8, 24), broom=(0, -27), lh=(-2, -20, 40), tin=(-6, -12), sweep=[((12, 18, 30), (62, -18)), ((19, 14, 26), (30, -26))], wind=(-.3, .4, .1), flow=.76, face='hurt'),
              dict(LOW, at=(4, -2, -9), lean=22, twist=-30, look=20, nod=10, rh=(18, -5, 25), broom=(-66, -23), lh=(-6, -19, 41), tin=(-6, 12), sweep=[((22, 8, 24), (0, -27)), ((21, 1, 24), (-34, -27))], wind=(0, .6, .1), flow=.84, face='hurt'),
              dict(LOW, at=(1, -3, -7), lean=13, twist=-41, look=30, nod=4, rh=(10, -10, 30), broom=(-112, -8), lh=(-8, -17, 42), tin=(0, 16), sweep=[((15, -8, 27), (-88, -17))], wind=(.1, .4, .1), flow=.92, face='shut'),
              dict(at=(0, -1, -3), lean=6, twist=-10, look=6, rh=(9, 12, 32), broom=(20, -52), hold=.42, lh=(5, -17, 35), tin=(0, -6), flow=.02, face='scared')]

# Burnt Cake: he can't get rid of it fast enough. And then he looks: there is another one in the tin
CAKE_UP = [dict(at=(0, 0, -3), lean=10, twist=-6, lh=(10, -14, 21), rh=(2, 18, 32), tin=(6, 0), flow=.1), dict(at=(-2, -1, -8), lean=17, twist=-18, look=12, nod=8, lh=(1, -18, 15), rh=(6, 18, 32), broom=(70, -74), tin=(-10, 4), flow=.24, face='try'),
           dict(at=(-2, -1, -9), lean=18, twist=-22, look=16, nod=8, lh=(-3, -18, 14), rh=(7, 18, 32), broom=(66, -74), tin=(-14, 5), flow=.38, glow=1.2, face='try')]
CAKE = [dict(at=(2, 0, -2), lean=4, twist=8, lh=(20, -11, 34), rh=(0, 19, 33), broom=(98, -66), tin=(-24, 0), wind=(-.2, 0, -.4), flow=.48, face='hurt'), dict(at=(3, 0, 1.6), lean=-5, twist=17, look=-6, nod=-14, lh=(16, -19, 51), rh=(-3, 20, 34), broom=(110, -60), tin=(-38, 0), cake='tin', rf=(-3, 6, 0, -18, 16), lf=(4, -5.6, 0, -18, -8), wind=(0, 0, -.5), flow=.56, face='wide'),
        dict(at=(2, 0, 0), lean=-3, twist=12, look=-4, nod=-14, lh=(17, -17, 44), rh=(0, 19, 33), broom=(104, -66), tin=(-16, 0), cake='tin', flow=.68, face='wide'), dict(at=(0, 0, -2), lean=9, nod=16, lh=(15, -10, 32), cake='tin', tin=(6, 0), flow=.82, face='unsure'),
        dict(at=(-1, 0, -2), lean=3, nod=12, lh=(14, -10, 30), tin=(-6, 0), puff=.8, glow=1.3, flow=.94, face='wide')]

# Don't Go: he lets everything fall and runs after him
OPEN = dict(broom=None, cake=False)
GO_UP = [dict(OPEN, at=(0, 0, -3), lean=3, rh=(9, 18, 36), lh=(10, -18, 36), palms=((.8, .3, .3), (.8, -.3, .3)), flow=.1, face='wide'), dict(OPEN, at=(-3, 0, -6), lean=-9, nod=-4, rh=(3, 23, 45), lh=(5, -23, 45), palms=((.3, .5, .8), (.3, -.5, .8)), flow=.24, face='call'),
         dict(OPEN, at=(-4, 0, -8), lean=-12, nod=-6, rh=(1, 24, 47), lh=(3, -24, 47), palms=((.2, .5, .9), (.2, -.5, .9)), flow=.38, face='call')]


def go(i, size='big'):
    """Arms out, and boots that won't come along: six drawings, two long steps."""
    s, h, v, k = math.sin(math.tau * (i + .5) / 6), i % 3, RUN_SPEED[size], SIZES[size]['k']
    run = lambda side, u: _step(side, u, v, k, 6, duty=.40, wide=5.2, lift=12)
    return dict(OPEN, at=(5, 1.2 * s, (-6, -3, 1)[h]), lean=(25, 23, 20)[h], twist=8 * s, look=-8 * s, nod=-6, rise=(-1, 0, 1)[h], rf=run(1, i / 6), lf=run(-1, (i + 3) / 6 % 1), rh=(24 + 2 * s, 13, 37 + (-1, 1, 0)[h]), lh=(24 - 2 * s, -13, 37 + (1, 0, -1)[h]),
                palms=((.9, -.1, .35), (.9, .1, .35)), wind=(-1.1, .1 * s, .16), flow=i / 6, face='call')


# he stops, for there is somebody who hasn't run away; and he doesn't know what to do then
STOP = [dict(OPEN, at=(-5, 0, -9), lean=-16, nod=4, rf=(11, 7, 0, 30, 14), lf=(16, -6, 0, 26, -10), rh=(6, 22, 47), lh=(8, -22, 48), palms=((.2, .5, .9), (.2, -.5, .9)), wind=(.5, 0, .3), flow=.1, face='wide'),
        dict(OPEN, at=(-3, 0, -7), lean=-7, nod=10, rf=(8, 7, 0, 10, 14), lf=(13, -6, 0, 8, -10), rh=(9, 21, 43), lh=(11, -21, 43), palms=((.4, .3, .8), (.4, -.3, .8)), wind=(.2, 0, 0), flow=.22, face='wide'),
        dict(OPEN, at=(0, 0, -3), lean=11, nod=20, rh=(13, 15, 38), lh=(14, -15, 38), palms=((.7, -.2, .6), (.7, .2, .6)), flow=.36, face='unsure')]


def hold(i):
    b = (0, 1, 1, 0)[i]
    return dict(OPEN, at=(0, (0, .8, -.8, .4)[i], -3), lean=15 + b, nod=24, lift=b, rh=(14, 12, 37 + b), lh=(15, -12, 37 + (0, 0, 1, 1)[i]), palms=((.8, -.3, .4 + .2 * b), (.8, .3, .5)), flow=.4 + i / 4, face='unsure' if i != 2 else 'shut', tears=.5)


# whom he doesn't get he throws himself after, and comes down flat, over his own scarf
DOWN = dict(OPEN, lies=88, lean=0, rope='floor')
TRIP = [dict(OPEN, at=(5, 0, -5), lean=36, nod=-4, rope='under', rf=(-12, 6, 0, -44, 8), lf=(2, -6, 0, 0, -8), rh=(30, 11, 40), lh=(30, -11, 42), palms=((1, 0, .2), (1, 0, .2)), flow=.1, face='wide'),
        dict(OPEN, at=(5, 0, -1), lies=52, lean=12, nod=-6, rf=(-18, 6, 8, -70, 8), lf=(-14, -6, 11, -60, -8), rh=(36, 12, 30), lh=(37, -12, 32), palms=((1, 0, .2), (1, 0, .2)), wind=(-.9, 0, .5), flow=.2, face='wide'),
        dict(DOWN, at=(2, 0, -14), lies=92, nod=4, rf=(-22, 6, 7, -100, 8), lf=(-20, -6, 11, -96, -8), rh=(43, 13, 4), lh=(44, -13, 4), palms=((1, .2, 0), (1, -.2, 0)), wind=(-.7, 0, .8), flow=.3, face='hurt'),
        dict(DOWN, at=(3, 0, -12), lies=84, nod=-8, rf=(-19, 7, 3, -96, 12), lf=(-17, -7, 4, -92, -12), rh=(42, 14, 3), lh=(43, -14, 3), palms=((1, .3, 0), (1, -.3, 0)), wind=(-.2, 0, .3), flow=.42, face='shut'),
        dict(DOWN, at=(3, 0, -14.4), rf=(-19, 7, 1, -92, 16), lf=(-18, -7, 1, -90, -16), rh=(39, 15, 3), lh=(41, -14, 3), palms=((1, .3, 0), (1, -.3, 0)), flow=.56, face='shut')]


def lie(i):
    return dict(DOWN, at=(3, 0, (-14.4, -13.4)[i]), rise=(0, -.6)[i], rf=(-19, 7, 1, -92, 16), lf=(-18, -7, 1, -90, -16), rh=(39, 15, 3), lh=(41, -14, 3), palms=((1, .3, 0), (1, -.3, 0)), flow=.6 + .5 * i, face='cry', tears=(.5, 1)[i])


RISE = [dict(OPEN, at=(1, 0, -13), lies=66, lean=0, nod=6, rf=(-15, 7, 1, -80, 12), lf=(-12, -7, 1, -76, -12), rh=(26, 13, 4), lh=(27, -13, 4), flow=.1, face='shut'), dict(OPEN, at=(-3, 0, -12), lean=52, nod=14, rf=(-9, 7, 0, -40, 14), lf=(4, -7, 0, 0, -12), rh=(17, 13, 8), lh=(13, -11, 18), flow=.25, face='low'),
        dict(OPEN, at=(-1, 0, -6), lean=28, nod=18, rh=(9, 15, 22), lh=(12, -12, 24), flow=.45, face='low'), dict(at=(0, 0, -2), lean=9, nod=10, puff=1, flow=.7, face='scared')]

# Don't Look: he makes himself as small as he can, which isn't very
SMALL = dict(OPEN, rf=(1, 7, 0, 0, 20), lf=(4, -7, 0, 0, -16))
OVER = dict(veil=True, palms=((.1, -.22, 1), (.1, .22, 1)))                                    # his hands before his eyes
HIDE = [dict(SMALL, at=(-1, 0, -4), lean=12, nod=14, rh=(13, 13, 40), lh=(14, -13, 40), palms=((.2, -.3, 1), (.2, .3, 1)), flow=.1, face='wide'), dict({**SMALL, **OVER}, at=(-2, 0, -9), lean=18, nod=16, flow=.25, face='shut'),
        dict({**SMALL, **OVER}, at=(-3, 0, -12), lean=24, nod=20, flow=.4, face='shut')]


def hide(i):
    return dict({**SMALL, **OVER}, at=(-3, (.8, -.8)[i], (-12, -12.8)[i]), lean=(24, 25)[i], nod=20, flow=.5 + i / 2, face='shut')


PEEK = [dict(SMALL, at=(-2, 0, -8), lean=20, nod=14, rh=(16, 10, 36), lh=(17, -10, 36), palms=((.3, -.2, .9), (.3, .2, .9)), flow=.2, face='wide'), dict(at=(0, 0, -3), lean=8, nod=8, puff=1, flow=.4, face='scared')]

# They'll Leave: he sees them go, and holds out his hand, and doesn't call
LEAVE_UP = [dict(broom=None, at=(0, 0, -1), lean=2, twist=6, rh=(8, 16, 34), palms=((.8, 0, .2), None), flow=.1, face='wide'), dict(broom=None, at=(1, 0, -2), lean=5, twist=-4, rh=(18, 12, 42), palms=((.9, 0, .4), None), flow=.25, face='unsure'),
            dict(broom=None, at=(2, 0, -2), lean=8, twist=-10, look=6, rh=(24, 9, 44), palms=((1, 0, .2), None), flow=.4, face='low')]


def leave(i):
    b = (0, 1, 1, 0)[i]
    return dict(broom=None, at=(2, 0, -2), lean=8 - b, twist=-10, look=6, lift=.8 * b, rh=(24 - b, 9, 44 + b), palms=((1, 0, (.1, .25, .1, -.15)[i]), None), hang=-1 + .5 * b, lh=(12, -11, 24 + .6 * b), tin=(8, 4), flow=.5 + i / 4, face='low' if i != 3 else 'shut', tears=(.2, .5, .8, 1)[i])


# somebody has stayed: that he hadn't thought of
REEL = [dict(at=(-6, 0, -3), lean=-12, nod=-10, rh=(-5, 21, 36), broom=(112, -66), hold=.42, lh=(6, -18, 34), tin=(-12, -10), rf=(-10, 7, 0, 0, 24), lf=(3, -6, 2, 18, -10), wind=(.4, 0, .2), flow=.1, face='wide'),
        dict(at=(-8, 0, -6), lean=-4, nod=0, rh=(-8, 20, 32), broom=(112, -70), hold=.38, lh=(4, -17, 30), tin=(8, 8), rf=(-13, 7, 0, 0, 24), lf=(0, -6, 0, 0, -10), flow=.25, face='wide')]


def reel(i):
    if i < 2:
        return REEL[i]
    b = (0, 1, 1, 0)[i - 2]
    return dict(at=(-3, (0, 1, 0, -1)[i - 2], -5), lean=14 - b, nod=2, lift=b, tilt=(0, 2, 0, -2)[i - 2], rh=(-3, 17, 26 + b), broom=(104, -70), hold=.30, lh=(9, -14, 23 + b), tin=(10, (4, 0, -4, 0)[i - 2]), rf=(-7, 7, 0, 0, 24), lf=(3, -6, 0, 0, -10), flow=.4 + (i - 2) / 4, face='unsure', tears=(.2, .5, .8, 1)[i - 2])


# ---- another size: it goes too far and comes back
def between(a, b, t):
    """(k, hk, fat) between two of his sizes."""
    return {n: SIZES[a][n] + (SIZES[b][n] - SIZES[a][n]) * t for n in ('k', 'hk', 'fat')}


GOES = (0, -.12, .42, .86, 1.16, 1.0)


def shrink(i, a='big', b='mid'):
    """He draws in his head, and his clothes with it."""
    c = (.4, 1, 1, .7, .3, 0)[i]
    hold = dict(rh=(4, 18, 31 - 3 * c), broom=(94, -72), hold=.34) if b == 'mid' else dict(broom=None, rh=(14, 5, 25 + 3 * c), both=True)
    return dict(hold, at=(0, 0, -5 * c), lean=6 + 8 * c, nod=8 + 8 * c, lh=(13, -9 if b == 'mid' else -5, 26 + 2 * c), lift=-c, puff=(.3, 1, 1.6, 1.2, .5, 0)[i], flow=i / 6, face=('wide', 'shut', 'shut', 'shut', 'wide', 'scared')[i], **between(a, b, GOES[i]))


def grow(i):
    """Everyone has gone: it swells up in him."""
    c = (0, .8, .3, -.4, -.8, 0)[i]
    return dict(at=(0, 0, -4 * max(0, c)), lean=6 + 12 * c, nod=8 + 10 * c, rh=(4, 17 - 2 * c, 32 - 3 * c), lh=(12, -11, 26 - 2 * c), lift=-c, puff=(0, .6, 1.4, 1.4, .8, .2)[i], flow=i / 6, face=('low', 'shut', 'shut', 'cry', 'cry', 'scared')[i], **between('mid', 'big', GOES[i]))


def swell(i):
    c = (.9, 0, -.7, 0)[i]
    return dict(at=(0, 0, -4 * max(0, c)), lean=6 + 12 * c, nod=8 + 10 * c, rh=(4, 17 - 2 * c, 32 - 3 * c), lh=(12, -11, 26 - 2 * c), lift=-c, puff=(.6, 1.6, 1.2, .3)[i], flow=i / 4, face=('shut', 'cry', 'cry', 'scared')[i], k=(.97, 1.05, 1.08, 1.0)[i])


# ---- as small as he is: both hands at his cake
BOTH = dict(broom=None, both=True, size='small')


def small_idle(i):
    b = (0, 1, 1, 1, 0, 0, 0, 0)[i]
    return dict(BOTH, at=(0, (0, 1.2, -1.2, 0, 0, 1.2, 0, 0)[i], 0), lean=7, nod=8, lift=1.4 * b, lh=(14, -5, 23 + 2 * b), rh=(13, 6, 23 + 2 * b), flow=i / 8, face='shut' if i == 6 else 'scared')


def small_walk(i):
    s, h, v, k = math.sin(math.tau * (i + .5) / 6), i % 3, WALK_SPEED['small'], SIZES['small']['k']
    return dict(BOTH, at=(1, 1.4 * s, (-4, -3, -1.2)[h]), lean=10, nod=8, twist=5 * s, look=-5 * s, rf=_step(1, i / 6, v, k, 6, lift=8), lf=_step(-1, (i + 3) / 6 % 1, v, k, 6, lift=8), lh=(14, -5, 24 + (-1, 0, 1)[h]), rh=(13, 6, 24 + (-1, 0, 1)[h]), wind=(-.16, 0, 0), flow=i / 6)


def offer(i):
    """He holds it out to him: it is all that he has."""
    b = (0, 1, 1, 0)[i]
    return dict(BOTH, at=(0, (0, 1.2, 0, -1.2)[i], -1), lean=9, nod=2, lift=b, lh=(22, -5, 27 + 2 * b), rh=(21, 6, 27 + 2 * b), flow=i / 4, face='low' if i != 3 else 'shut', tears=(.3, .6, .9, 1)[i])


def seq(*parts):
    """Several strips behind one another in one action: he winds up, and does it."""
    rows = [q for p in parts for q in p]
    return rows.__getitem__, len(rows)


# the action: how it is made, its drawings, how long each is up (in twelfths of a second), whether it goes round, what it follows
FIGHTS = {'idle': (idle, 8, 2, True, None), 'walk': (walk, STEPS, 1, True, None), 'okay': (*seq(JAB_UP, JAB), 1, False, 'idle'), 'beat': (*seq(BEAT_UP, BEAT), 1, False, 'idle'), 'second': (*seq(RIGHT_UP, TO_LEFT, FROM_LEFT), 1, False, 'idle'), 'other': (*seq(LEFT_UP, TO_RIGHT, FROM_RIGHT), 1, False, 'idle'),
          'toss': (*seq(CAKE_UP, CAKE), 1, False, 'idle'), 'go': (*seq(GO_UP, [('go', i) for i in range(6)], STOP, [('hold', i) for i in range(4)]), 1, False, 'idle'), 'trip': (*seq(TRIP, [('lie', i) for i in range(2)], RISE), 1, False, None),
          'hide': (*seq(HIDE, [('hide', i) for i in range(2)], PEEK), 1, False, 'idle'), 'leave': (*seq(LEAVE_UP, [('leave', i) for i in range(4)]), 2, False, 'idle'), 'reel': (reel, 6, 2, False, 'idle')}
LOOPS = {'go': go, 'hold': hold, 'lie': lie, 'hide': hide, 'leave': leave}


def sized(make, size):
    def of(i):
        kw = make(i, size) if make is walk else make(i)
        if isinstance(kw, tuple):                   # a drawing of one of his loops
            kw = go(kw[1], size) if kw[0] == 'go' else LOOPS[kw[0]](kw[1])
        return dict(kw, size=size)
    return of


ACTIONS = {**{a: (sized(m, 'big'), n, b, loop, after) for a, (m, n, b, loop, after) in FIGHTS.items()}, 'grow': (grow, 6, 1, False, None), 'swell': (swell, 4, 1, False, 'idle'),
           **{f'mid_{a}': (sized(m, 'mid'), n, b, loop, after and f'mid_{after}') for a, (m, n, b, loop, after) in FIGHTS.items()}, 'mid_shrink': (shrink, 6, 1, False, None),
           'small_shrink': (lambda i: shrink(i, 'mid', 'small'), 6, 1, False, None), 'small_idle': (small_idle, 8, 2, True, None), 'small_walk': (small_walk, 6, 1, True, None), 'small_offer': (offer, 4, 2, True, None)}
# as they lie in the sheets: those of one length side by side, so that little is empty there
LIE = ['go', 'mid_go', 'second', 'other', 'trip', 'mid_second', 'mid_other', 'mid_trip', 'idle', 'walk', 'toss', 'mid_idle', 'mid_walk', 'mid_toss', 'small_idle', 'beat', 'mid_beat', 'okay', 'mid_okay', 'hide', 'mid_hide', 'leave', 'mid_leave', 'reel', 'mid_reel', 'grow', 'mid_shrink', 'small_shrink',
       'small_walk', 'swell', 'small_offer']
ACTIONS = {a: ACTIONS[a] for a in sorted(ACTIONS, key=LIE.index)}
_made = {}


def poses(action):
    """The action's poses, each knowing the ones before it."""
    if action not in _made:
        make, n, _, loop, after = ACTIONS[action]
        ps = [Pose(**make(i)) for i in range(n)]
        lead = [] if loop or not after else poses(after)
        for i, p in enumerate(ps):
            p.before = tuple(ps[(i - 1 - k) % n] for k in range(n)) if loop else tuple(ps[:i][::-1]) + (tuple(lead[::-1]) or (ps[0],))
        _made[action] = ps
    return _made[action]
