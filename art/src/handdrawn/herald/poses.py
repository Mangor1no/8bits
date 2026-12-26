"""The animations of the Night Herald, as poses of his skeleton: one set of poses drives all eight views.

Timed at 12 drawings a second: a build-up is drawn on twos, a strike on ones. He weighs nothing, so nothing of him ever stamps: he hangs, he leans, and all that is loose on him comes after him. What has weight is his
horn. Whatever he does begins with a breath and ends in a sound, and the sound throws him back.

Plan before drawing: `python3 -m handdrawn.herald --plan` draws every action as its shapes and the paths they travel.
"""
import math

from .skeleton import Pose

FPS = 12
HORN = ('horn', 'cock', 'beak', 'throat', 'comb')


def idle(i):
    """He hangs there and breathes, and his robe is always a little behind him."""
    s = math.sin(math.tau * i / 8)
    return dict(at=(0, .8 * math.sin(math.tau * (i + 2) / 8), (0, 1, 2, 2, 1, 0, -1, -1)[i]), lift=(0, 1, 1, 1, 0, 0, 0, 0)[i], rise=(0, 0, 1, 1, 1, 0, 0, 0)[i], hang=(0, 0, 1, 1, 1, 0, 0, 0)[i], tilt=1.2 * s, flow=i / 8, puff=(.1, .4, .6, .6, .3, 0, 0, 0)[i],
                gape=.2 + .06 * s)


def glide(i):
    """Off he goes, and the cock flies ahead of him; nothing of him touches the ground."""
    s, c = math.sin(math.tau * i / 8), math.cos(math.tau * i / 8)
    return dict(at=(3, .8 * c, 2 + 1.4 * s), lean=24 + 1.5 * s, nod=5, look=2 * c, tilt=1.6 * c, rh=(19, 15, 50 + s), horn=(-4, 60 + 2 * s), hold=.3, lh=(-6, -17, 44 + c), palm=(-.7, -.4, -.4), flow=i / 8, flare=1.6 + .16 * s, ruffle=-.25, gape=.3, mouth='o', seen={'down-side': dict(rh=(11, 21, 50 + s), horn=(36, 62 + 2 * s))})


# he takes a breath
BREATH = [dict(at=(-1, 0, -2), lean=8, nod=4, rh=(12, 14, 56), horn=(0, 94), hold=.3, lh=(12, -10, 50), flow=.05, mouth='small'),
          dict(at=(-1, 0, -1), lean=3, nod=2, rh=(17, 6, 64), horn=(0, 99), hold=.27, lh=(16, -7, 60), flow=.15, puff=.3, mouth='small'),
          dict(at=(-1, 0, 1), lean=-4, nod=-6, lips=True, horn=(0, 93), hold=.23, both=.4, gape=.05, puff=.6, flow=.25, mouth='horn'),
          dict(at=(-2, 0, 3), lean=-9, nod=-11, lips=True, horn=(0, 98), hold=.23, both=.4, gape=0, puff=1.0, ruffle=.3, lift=1, flow=.35, mouth='horn'),
          dict(at=(-3, 0, 4), lean=-12, nod=-13, lips=True, horn=(0, 101), hold=.23, both=.4, gape=0, puff=1.4, ruffle=.5, lift=2, rise=1, flow=.45, mouth='horn', eye='tight'),
          dict(at=(-3, 0, 5), lean=-13, nod=-14, lips=True, horn=(0, 103), hold=.23, both=.4, gape=0, puff=1.6, ruffle=.6, lift=2, rise=1, flow=.55, mouth='horn', eye='tight')]


def _blow(crack=0.0):
    """One word: it goes through all of him. The first drawing is past its mark, the third and the fourth tremble, in the last he draws breath for the next."""
    b = dict(lips=True, hold=.23, both=.4, mouth='horn', crack=crack)
    return [dict(b, at=(4, 0, -1), lean=9, nod=5, horn=(0, 69), gape=1.3, glow=1.0, puff=.8, ruffle=1.1, flare=.6, flow=.1, eye='tight'),
            dict(b, at=(2, 0, 0), lean=3, nod=-3, horn=(0, 79), gape=1.1, glow=1.0, puff=.7, ruffle=.9, flare=.4, flow=.2, eye='tight'),
            dict(b, at=(1, .6, 1), lean=-1, nod=-6, horn=(0, 83), gape=.95, glow=.8, puff=.6, ruffle=.75, flare=.25, flow=.3, eye='tight'),
            dict(b, at=(1, -.6, 1), lean=-1, nod=-6, horn=(0, 85), gape=1.08, glow=1.0, puff=.55, ruffle=.65, flare=.2, flow=.4, eye='tight'),
            dict(b, at=(-2, 0, 3), lean=-9, nod=-11, horn=(0, 95), gape=.2, glow=.15, puff=1.2, ruffle=.4, flare=.05, flow=.5)]


WORD = _blow()

# struck in the middle of a word: the horn is knocked off his mouth
BROKEN = [dict(at=(-3, 0, 1), lean=-7, nod=-20, look=12, twist=12, rh=(17, 10, 68), horn=(30, 74), hold=.24, lh=(17, -10, 70), palm=(.6, -.5, .6), gape=.7, glow=.3, ruffle=1.3, flare=-.2, eye='tight', mouth='wide', flow=.1),
          dict(at=(-7, 1, 2), lean=-17, nod=-24, look=18, twist=20, tilt=7, rh=(11, 21, 74), horn=(64, 58), hold=.26, lh=(8, -22, 78), palm=(.2, -.7, .7), gape=.4, ruffle=1.2, flare=-.5, eye='tight', mouth='wide', flow=.2),
          dict(at=(-8, 1, 0), lean=-18, nod=-18, look=14, twist=20, tilt=9, rh=(8, 24, 66), horn=(76, 44), hold=.28, lh=(3, -24, 72), palm=(-.1, -.9, .3), gape=.3, ruffle=.8, flare=-.4, eye='tight', mouth='wide', flow=.3),
          dict(at=(-5, 0, -4), lean=4, nod=10, look=-6, twist=2, tilt=-6, rh=(11, 19, 54), horn=(44, 72), hold=.3, lh=(9, -18, 56), palm=(.4, -.4, -.7), gape=.15, ruffle=.2, flare=.2, eye='tight', mouth='small', flow=.45),
          dict(at=(-3, -1, -7), lean=15, nod=20, look=-10, twist=-8, tilt=-8, rh=(13, 15, 48), horn=(24, 86), hold=.32, lh=(14, -12, 50), gape=.1, ruffle=-.1, flare=.2, eye='tight', mouth='small', flow=.6),
          dict(at=(-2, 0, -5), lean=9, nod=12, look=-4, twist=-2, tilt=-3, rh=(12, 16, 52), horn=(18, 82), hold=.32, lh=(10, -10, 76), palm=(-.2, .3, .9), gape=.1, eye='tight', mouth='small', flow=.8)]


def reel(i):
    """His head rings. He holds it, and looks at his horn, and there is not a sound in it."""
    s, c = math.sin(math.tau * i / 8), math.cos(math.tau * i / 8)
    return dict(at=(-2 + c, 2.6 * s, -5 + 1.2 * c), lean=9 + 3 * c, tilt=6 * s, twist=5 * s, nod=12 + 4 * c, look=10 * c, cock=7 * s, rh=(12 + c, 16 + 2 * s, 52 + c), horn=(20 + 22 * s, 80 - 6 * c), hold=.32, lh=(8, -10 + 2 * s, 77 - 1.4 * abs(s)), palm=(-.2, .35, .9), gape=.1 + .1 * abs(c),
                ruffle=-.1, eye='tight', mouth=('small', 'o')[i in (2, 3, 6)], flow=i / 8)


# "The Keeper falls": he lowers the cock's head at him
LEVEL = [dict(at=(-2, 0, 1), lean=-7, nod=-8, lips=True, horn=(0, 100), hold=.26, both=.44, gape=0, puff=.7, ruffle=.2, mouth='horn', flow=.1),
         dict(at=(-4, 0, 4), lean=-13, nod=-14, lips=True, horn=(0, 110), hold=.26, both=.44, gape=0, puff=1.3, ruffle=.5, lift=2, mouth='horn', eye='tight', flow=.2),
         dict(at=(-1, 0, 2), lean=4, nod=2, lips=True, horn=(0, 66), hold=.26, both=.44, gape=.2, puff=1.5, ruffle=.9, lift=1, mouth='horn', eye='tight', flow=.35),
         dict(at=(1, 0, 0), lean=10, nod=9, lips=True, horn=(0, 46), hold=.26, both=.44, gape=.35, glow=.3, puff=1.6, ruffle=1.0, flare=.3, mouth='horn', eye='tight', flow=.5)]
_LOW = dict(lips=True, hold=.26, both=.44, mouth='horn', eye='tight')
BLAST = [dict(_LOW, at=(4, 0, -1), lean=17, nod=12, horn=(0, 38), gape=1.35, glow=1.0, puff=.8, ruffle=1.2, flare=.9, flow=.1), dict(_LOW, at=(-4, 0, 1), lean=3, nod=4, horn=(0, 50), gape=1.15, glow=1.0, puff=.6, ruffle=1.1, flare=1.1, flow=.25),
         dict(_LOW, at=(-3, .6, 1), lean=6, nod=6, horn=(0, 47), gape=.95, glow=.8, puff=.5, ruffle=.9, flare=.7, flow=.4), dict(_LOW, at=(-3, -.6, 1), lean=6, nod=6, horn=(0, 45), gape=1.08, glow=1.0, puff=.5, ruffle=.8, flare=.6, flow=.55)]


def spent(i):
    """Out of breath: he hangs on his horn as on a stick."""
    b = (0, 1, .6, -.4)[i]
    return dict(at=(2, 0, -8 + b), lean=23 - 3 * b, nod=19 - 4 * b, lift=b, rh=(17, 10, 47), horn=(0, 87), hold=.62, lh=(15, -8, 41 + b), seen={'side': dict(rh=(27, 9, 46))}, gape=.1, ruffle=-.15, puff=.5 * max(0, b), mouth='o', flow=i / 4)


def _side(lh, rh=(-7, 17, 58)):
    """From his right side: his horn behind him, and his other hand where one sees it."""
    return {'side': dict(lh=lh, rh=rh, horn=(0, 105))}


# "The gate falls": his hand goes up, and it comes down
HAND_UP = [dict(at=(0, 0, -2), lean=7, twist=-6, lh=(9, -16, 47), palm=(.8, -.2, -.4), nod=4, flow=.05, mouth='small'),
           dict(at=(-1, 0, 1), lean=-1, twist=-10, lh=(5, -20, 76), palm=(.1, -.2, 1), seen=_side((17, -16, 74), (-4, 17, 59)), nod=-6, flow=.15, mouth='o'),
           dict(at=(-3, 0, 4), lean=-9, twist=-13, lh=(-2, -17, 94), palm=(-.2, 0, 1), seen=_side((14, -12, 91)), nod=-13, ruffle=.4, puff=.7, lift=1, flow=.28, mouth='o'),
           dict(at=(-3, 0, 5), lean=-11, twist=-14, lh=(-4, -16, 95), palm=(-.3, 0, 1), seen=_side((13, -12, 92)), nod=-14, ruffle=.5, puff=.9, lift=2, flow=.4, mouth='wide')]
HAND_DOWN = [dict(at=(3, 0, 0), lean=9, twist=4, lh=(21, -12, 77), palm=(1, 0, .15), seen=_side((26, -10, 76), (-4, 17, 60)), nod=4, ruffle=.7, flare=.5, flow=.5, mouth='wide'),
             dict(at=(5, 0, -5), lean=21, twist=14, lh=(26, -7, 47), palm=(.8, .1, -.7), seen=_side((31, -7, 50), (0, 17, 53)), finger=True, nod=12, ruffle=.6, flare=.8, flow=.6, mouth='wide'),
             dict(at=(4, 0, -6), lean=23, twist=16, lh=(24, -6, 43), palm=(.7, .1, -.8), seen=_side((31, -6, 46), (0, 17, 51)), finger=True, nod=13, ruffle=.4, flare=.5, flow=.7, mouth='wide'),
             dict(at=(2, 0, -3), lean=13, twist=8, lh=(23, -9, 50), palm=(.9, 0, -.45), seen=_side((28, -9, 53), (0, 17, 56)), finger=True, nod=7, ruffle=.1, flare=.2, flow=.85, mouth='o')]

# "Night falls": he takes hold of the sky with both hands, and pulls
NIGHT_UP = [dict(at=(0, 0, -4), lean=12, nod=10, rh=(12, 14, 50), horn=(0, 88), hold=.4, lh=(12, -14, 50), palm=(.6, 0, -.6), flow=.05, mouth='small'),
            dict(at=(-1, 0, 2), lean=-2, nod=-9, rh=(9, 17, 76), horn=(0, 96), hold=.3, lh=(9, -18, 78), palm=(.2, -.2, 1), flow=.18, puff=.5, ruffle=.3, mouth='o'),
            dict(at=(-2, 0, 7), lean=-9, nod=-16, rh=(1, 14, 92), horn=(0, 104), hold=.24, lh=(1, -15, 95), palm=(-.1, 0, 1), flow=.3, puff=.9, ruffle=.7, lift=1, mouth='wide'),
            dict(at=(-3, 0, 9), lean=-11, nod=-17, rh=(0, 13, 93), horn=(0, 107), hold=.24, lh=(0, -14, 95), flow=.42, puff=1.0, ruffle=.8, lift=2, mouth='wide')]
NIGHT_DOWN = [dict(at=(2, 0, 3), lean=11, nod=4, rh=(20, 13, 80), horn=(0, 72), hold=.3, lh=(20, -13, 80), flow=.5, ruffle=1.0, flare=.4, mouth='wide'),
              dict(at=(4, 0, -7), lean=30, nod=17, rh=(27, 11, 50), horn=(0, 40), hold=.4, lh=(27, -11, 50), flow=.6, ruffle=.9, flare=.9, mouth='wide', eye='tight'),
              dict(at=(3, 0, -11), lean=38, nod=22, rh=(24, 12, 37), horn=(0, 46), hold=.46, lh=(23, -11, 36), flow=.7, ruffle=.5, flare=.6, mouth='wide', eye='tight'),
              dict(at=(2, 0, -9), lean=31, nod=17, rh=(22, 13, 42), horn=(0, 60), hold=.46, lh=(20, -12, 41), flow=.8, ruffle=.1, flare=.3, mouth='o'),
              dict(at=(1, 0, -4), lean=15, nod=8, rh=(14, 15, 53), horn=(0, 78), hold=.38, lh=(12, -14, 49), flow=.92, mouth='o')]

# "FALL BACK." He takes his horn by its thin end, with both hands, and swings it round him like a club, the cock's beak first. He weighs nothing, and it does: it takes him along
_CLUB = dict(hold=.25, two=.07, eye='tight')
BACK_UP = [dict(_CLUB, at=(0, 0, -2), lean=6, twist=8, nod=4, rh=(15, 13, 52), horn=(24, 80), peck=-20, flow=.05, mouth='small'),
           dict(_CLUB, at=(-2, 1, 1), lean=-2, twist=26, nod=-3, look=-18, rh=(7, 20, 59), horn=(98, 58), peck=-50, flow=.16, puff=.5, ruffle=.2, mouth='small'),
           dict(_CLUB, at=(-4, 2, 3), lean=-8, twist=42, nod=-6, look=-36, rh=(-3, 22, 63), horn=(140, 32), peck=-75, flow=.29, puff=.9, ruffle=.4, lift=1, mouth='o',
                seen={'down': dict(horn=(112, 46)), 'up': dict(horn=(106, 44)), 'up-side': dict(horn=(158, 38)), 'down-side-left': dict(horn=(120, 44))}),
           dict(_CLUB, at=(-5, 3, 4), lean=-11, twist=50, nod=-8, look=-44, rh=(-7, 21, 64), horn=(154, 20), peck=-85, flow=.42, puff=1.1, ruffle=.6, lift=2, mouth='wide',
                seen={'down': dict(horn=(118, 34)), 'up': dict(horn=(112, 32)), 'up-side': dict(horn=(170, 26)), 'down-side-left': dict(horn=(126, 32))})]
_SWUNG = dict(_CLUB, peck=-90, mouth='wide')
BACK = [dict(_SWUNG, at=(0, 2, -1), lean=6, twist=32, nod=5, look=-26, rh=(9, 22, 52), horn=(108, 2), sweep=[((-7, 21, 64), (154, 20))], flow=.5, flare=.3, ruffle=.8, puff=.6,
             seen={'down': dict(sweep=[((-7, 21, 64), (118, 34))], horn=(84, -4)), 'up': dict(rh=(9, 22, 58), horn=(86, 16), sweep=[((-7, 21, 64), (112, 36))]), 'up-side': dict(rh=(9, 22, 56), horn=(112, 16), sweep=[((-7, 21, 66), (170, 30))]),
                   'up-side-left': dict(rh=(9, 22, 58), horn=(100, 18), sweep=[((-7, 21, 66), (150, 34))]), 'down-side-left': dict(sweep=[((-7, 21, 64), (126, 32))], horn=(96, 0))}),
        dict(_SWUNG, at=(6, 0, -7), lean=23, twist=-6, nod=15, rh=(21, 7, 42), horn=(10, -20), sweep=[((9, 22, 52), (108, 2)), ((18, 17, 46), (60, -12))], flow=.6, flare=.9, ruffle=1.1,
             seen={'up': dict(horn=(22, -24), sweep=[((9, 22, 60), (100, 34)), ((18, 17, 50), (60, 0))]), 'up-side': dict(horn=(14, -26), sweep=[((9, 22, 60), (106, 32)), ((18, 17, 50), (60, 0))]), 'up-side-left': dict(horn=(20, -26), sweep=[((9, 22, 60), (106, 34)), ((18, 17, 50), (60, 2))])}),
        dict(_SWUNG, at=(5, -3, -7), lean=20, twist=-40, nod=12, look=24, rh=(15, -13, 42), horn=(-68, -12), sweep=[((21, 7, 42), (10, -20)), ((20, -4, 41), (-30, -18))], flow=.7, flare=.7, ruffle=.8,
             seen={'up': dict(horn=(-72, 8), sweep=[((21, 7, 42), (4, -30)), ((20, -4, 41), (-36, -14))]), 'up-side': dict(horn=(-76, 14), sweep=[((21, 7, 42), (4, -28)), ((20, -4, 41), (-36, -10))]), 'up-side-left': dict(horn=(-70, 4), sweep=[((21, 7, 42), (6, -30)), ((20, -4, 41), (-32, -16))]),
                   'side': dict(horn=(-14, 14), sweep=[((21, 7, 42), (28, -26)), ((20, -4, 41), (8, -8))])}),
        dict(_SWUNG, at=(0, -6, -2), lean=8, twist=-54, turn=-16, nod=4, look=34, rh=(2, -20, 50), horn=(-126, 14), sweep=[((15, -13, 42), (-68, -12))], flow=.8, flare=.3, ruffle=.4, mouth='o'),
        dict(_CLUB, at=(-2, -5, 0), lean=5, twist=-46, turn=-12, nod=3, look=30, rh=(6, -17, 53), horn=(-108, 42), peck=-60, flow=.9, flare=-.1, ruffle=.2, mouth='o'),
        dict(_CLUB, at=(-1, -2, -1), lean=5, twist=-16, turn=-4, nod=4, look=10, rh=(14, 3, 53), horn=(-34, 76), peck=-20, flow=.97, mouth='small')]

# "It always falls." The horn has cracks, and light in them
LAST = _blow(1.0)
SHATTER = [dict(LAST[0], glow=1.0, crack=2.0, gape=1.5, ruffle=1.5),
           dict(at=(-6, 0, 2), lean=-14, nod=-20, rh=(13, 21, 76), rpalm=(.4, .7, .6), lh=(13, -21, 76), palm=(.4, -.7, .6), gone=HORN, ruffle=1.4, flare=-.5, eye='tight', mouth='wide', flow=.2),
           dict(at=(-7, 0, 1), lean=-13, nod=-14, rh=(14, 21, 68), rpalm=(.8, .5, .4), lh=(14, -21, 68), palm=(.8, -.5, .4), gone=HORN, ruffle=1.0, flare=-.4, eye='half', mouth='o', flow=.35),
           dict(at=(-4, 0, -2), lean=2, nod=8, rh=(17, 12, 58), rpalm=(1, -.1, .3), lh=(17, -12, 58), palm=(1, .1, .3), gone=HORN, ruffle=.3, eye='half', mouth='small', flow=.5),
           dict(at=(-2, 0, -3), lean=6, nod=12, rh=(18, 9, 55), rpalm=(1, -.1, .35), lh=(18, -9, 55), palm=(1, .1, .35), gone=HORN, eye='open', mouth='small', flow=.65)]


def ask(i):
    """For the first time his eyes are open. He looks at who stands on the wall."""
    b = (0, 1, 1, 0)[i]
    return dict(at=(-1, 0, -2 + b), lean=4, nod=-3 - 2 * b, look=(-4, -1, 4, 1)[i], lift=b, rh=(16, 10, 53 + b), rpalm=(1, .1, .25), lh=(16, -10, 53 + b), palm=(1, -.1, .25), gone=HORN, eye='open', mouth='small', flow=i / 4)


DOWN = 0, 0, -1, -4, -14, -30, -42, -46, -46, -46, -46, -46, -46, -46
MASK = None, None, None, (3, 0, 74, 12, 2), (4, 0, 70, 16, 6), (6, 1, 58, 30, 14), (9, 2, 37, 40, 20), (12, 2, 14.6, 28, 8), (13, 2, 21, -6, -14), (14, 2, 19, -20, -8), (14, 2, 13.4, -26, 9), (14, 2, 13.4, -30, -4), (14, 2, 13.4, -30, 3), (14, 2, 13.4, -30, 2)
CAP = None, None, None, (1, 0, 76, 8, 0), (0, 0, 78, 2, -4), (-1, -1, 76, -6, -10), (-3, -3, 71, -10, -14), (-5, -5, 63, -8, -8), (-6, -5, 54, 0, 6), (-6, -3, 44, 6, 13), (-7, -1, 33, 4, 8), (-9, -2, 21, -4, -8), (-10, -4, 9, -8, -14), (-10, -4, 4, -4, -8)


def death(i):
    """There was nobody in it. It comes down as a robe does from a hook, the mask after it, and last of all the cap, on its feathers."""
    e = (0, 0, .1, .35, .7, .9, 1, 1, 1, 1, 1, 1, 1, 1)[i]
    return dict(at=(0, 0, DOWN[i]), lean=(4, 6, 9, 10, 8, 4, 0, 0, 0, 0, 0, 0, 0, 0)[i], nod=(4, 16, 22, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0)[i], rh=(14, 13, 49) if i == 0 else (8, 15, 42) if i == 1 else None, lh=(14, -13, 49) if i == 0 else (8, -15, 42) if i == 1 else None, empty=e,
                fallen=MASK[i], cap=CAP[i], gone=HORN, eye=('half', 'shut')[i > 0], mouth='small', ruffle=(0, -.1, -.2, 0, .3, .5, .6, .6, .5, .5, .5, .4, .2, -.1)[i], flow=i / 14, flare=0)


# the action: how it is made, its drawings, how long each is up (in twelfths of a second), whether it goes round, what it follows
ACTIONS = {'idle': (idle, 8, 2, True, None), 'glide': (glide, 8, 1, True, None), 'reel': (reel, 8, 2, True, None), 'death': (death, 14, 1, False, 'ask'), 'breath': (BREATH, 6, 1, False, 'idle'), 'broken': (BROKEN, 6, 1, False, 'word'),
           'word': (WORD, 5, 1, False, 'breath'), 'night_down': (NIGHT_DOWN, 5, 1, False, 'night_up'), 'last': (LAST, 5, 1, False, 'breath'), 'shatter': (SHATTER, 5, 1, False, 'last'), 'level': (LEVEL, 4, 2, False, 'idle'), 'blast': (BLAST, 4, 1, False, 'level'),
           'spent': (spent, 4, 2, True, None), 'hand_up': (HAND_UP, 4, 2, False, 'idle'), 'hand_down': (HAND_DOWN, 4, 1, False, 'hand_up'), 'night_up': (NIGHT_UP, 4, 2, False, 'idle'), 'ask': (ask, 4, 2, True, None), 'back_windup': (BACK_UP, 4, 2, False, 'idle'), 'back': (BACK, 6, 1, False, 'back_windup')}
_made = {}


def poses(action):
    """The action's poses, each knowing the ones before it."""
    if action not in _made:
        make, n, _, loop, after = ACTIONS[action]
        ps = [Pose(**(make(i) if callable(make) else make[i])) for i in range(n)]
        lead = [] if loop or not after else poses(after)
        for i, p in enumerate(ps):
            p.before = tuple(ps[(i - 1 - k) % n] for k in range(n)) if loop else tuple(ps[:i][::-1]) + (tuple(lead[::-1]) or (ps[0],))
        _made[action] = ps
    return _made[action]


def rig():
    """For bosses.json: where the cock's beak is in every drawing, and the middle of his head (f, r, z of each, in his own frame, in whole pixels): that is where the sound comes from, and where his words stand."""
    return {'rig': {a: ' '.join(str(round(c)) for p in poses(a) for q in (p.bell(), p.head().o) for c in q) for a in ACTIONS}}
