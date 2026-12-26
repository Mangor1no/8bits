"""The animations of the six, as poses of their one skeleton: one set of poses drives them all, in all eight views, because a pose is given in lengths of the arm; what is only his comes on top.

Timed at 12 drawings a second: a build-up is drawn on twos, a strike on ones. They are heads of state, so they do things slowly and once; what they do fast is to say no. A blow begins the other way, goes past its mark and
comes back; robe, mantle, hair and beard come after.

Plan before drawing: `python3 -m handdrawn.hollow --plan` draws every action as its shapes and the paths they travel.
"""
import math

from .skeleton import BUILDS, Pose

FPS = 12
TAU = math.tau


def idle(i):
    """He stands there as one stands on a coin."""
    s = math.sin(TAU * i / 6)
    return dict(lift=(0, 1, 1, 1, 0, 0)[i], rise=(0, 0, 1, 1, 1, 0)[i], nod=(0, 0, -2, -2, -1, 0)[i], tilt=.6 * s, flow=i / 6)


def walk(i):
    """One step a third of a second; his staff comes down with every second one, and stays where it is while he goes by it."""
    p = i / 8
    s, c = math.sin(TAU * p), math.cos(TAU * p)

    def foot(q):                                    # half the time it stands, and the road carries it back; then it comes forward through the air
        q %= 1
        return (7.6 - 30.4 * q, 0, 0) if q < .5 else (-7.6 + 30.4 * (q - .5), 3.2 * math.sin(TAU * (q - .5)), 18 * math.sin(TAU * (q - .5)) - 6)
    (a, az, at), (b, bz, bt) = foot(p), foot(p + .5)
    k = foot(p + .5)[0] / 7.6                       # (the staff goes with his left foot)
    return dict(at=(1.5, 1.1 * s, -1 + 1.1 * abs(c)), lean=5, nod=2, tilt=-1.6 * s, twist=5 * c, look=-3 * c, rf=(a, 1, az, at), lf=(b, -1, bz, bt), rh=(.46 + .08 * k, .2, -.5 + .02 * abs(c)), staff=(0, 90 + 9 * k), clear=bz * 1.1, lh=(.2 - .3 * k, -.12, -.88),
                flow=p, flare=.5)


# "No.": the flat of his hand
NO_UP = [dict(lean=-2, twist=-6, nod=-2, lh=(.3, .0, -.32), palm=(.5, 0, .8), mouth='small', flow=.05),
         dict(at=(-1.5, 0, 0), lean=-7, twist=-16, look=14, nod=-6, lh=(.1, -.16, .02), palm=(-.1, 0, 1), mouth='small', flow=.2, broad=1.15, seen={'side': dict(lh=(.2, .3, .0)), 'up-side': dict(lh=(.1, -.3, .1))}),
         dict(at=(-2.5, 0, 0), lean=-10, twist=-22, look=20, nod=-8, lh=(-.02, -.24, .12), palm=(-.3, 0, 1), mouth='shut', eye='wide', flow=.35, lift=1, broad=1.2, seen={'side': dict(lh=(.12, .4, .1)), 'up-side': dict(lh=(-.02, -.36, .2))})]
_FLAT = dict(palm=(.12, -.1, 1), mouth='no', broad=1.4)
NO = [dict(_FLAT, at=(5, 0, -2), lean=17, twist=30, look=-26, nod=7, lh=(.97, .2, .02), eye='wide', flow=.45, flare=.9, seen={'down': dict(lh=(.86, -.24, .2)), 'down-side': dict(lh=(.94, .02, .1)), 'down-side-left': dict(lh=(.92, -.1, .1)), 'side': dict(lh=(.95, .5, .06)), 'up': dict(lh=(.9, -.42, .24)), 'up-side': dict(lh=(.92, -.2, .16)), 'up-side-left': dict(lh=(.95, -.1, .2))}),
      dict(_FLAT, at=(4, 0, -1), lean=13, twist=25, look=-22, nod=4, lh=(.94, .16, .05), eye='wide', flow=.55, flare=.5, seen={'down': dict(lh=(.84, -.24, .24)), 'down-side': dict(lh=(.92, .0, .13)), 'down-side-left': dict(lh=(.9, -.1, .13)), 'side': dict(lh=(.93, .46, .09)), 'up': dict(lh=(.88, -.42, .26)), 'up-side': dict(lh=(.9, -.2, .18)), 'up-side-left': dict(lh=(.93, -.1, .22))}),
      dict(_FLAT, at=(4, 0, -1), lean=12, twist=24, look=-21, nod=4, lh=(.93, .15, .04), flow=.65, flare=.2, seen={'down': dict(lh=(.83, -.24, .23)), 'down-side': dict(lh=(.91, .0, .12)), 'down-side-left': dict(lh=(.89, -.1, .12)), 'side': dict(lh=(.92, .45, .08)), 'up': dict(lh=(.87, -.42, .25)), 'up-side': dict(lh=(.89, -.2, .17)), 'up-side-left': dict(lh=(.92, -.1, .21))}),
      dict(at=(1.5, 0, 0), lean=4, twist=8, look=-7, nod=1, lh=(.56, -.02, -.4), palm=(.8, 0, .3), mouth='small', flow=.8)]

# his staff, right across the road before him
_GRIP = dict(down=False)
STAFF_UP = [dict(_GRIP, at=(0, 0, -1), lean=2, twist=10, rh=(.5, .2, -.2), staff=(30, 84), lh=(.36, .1, -.44), flow=.05, mouth='small', seen={'down-side': dict(rh=(.3, .5, -.2))}),
            dict(_GRIP, at=(-2, 0, 0), lean=-4, twist=30, nod=-3, look=-20, rh=(.12, .5, .12), staff=(78, 52), lh=(.5, .3, -.2), flow=.2, mouth='shut'),
            dict(_GRIP, at=(-3.5, 1, 1), lean=-8, twist=42, nod=-5, look=-34, rh=(-.14, .56, .24), staff=(116, 34), lh=(.52, .44, -.1), flow=.35, eye='wide', mouth='shut', lift=1)]
STAFF = [dict(_GRIP, at=(2, 0, -2), lean=8, twist=14, nod=4, look=-8, rh=(.42, .3, -.16), staff=(60, 10), sweep=[dict(rh=(-.14, .56, .24), staff=(116, 34))], lh=(.2, -.3, -.5), flow=.45, flare=.5, eye='tight', mouth='open'),
         dict(_GRIP, at=(6, -1, -5), lean=20, twist=-22, nod=9, look=14, rh=(.6, -.14, -.44), staff=(-16, -8), sweep=[dict(rh=(.42, .3, -.16), staff=(60, 10)), dict(rh=(.54, .1, -.34), staff=(24, -4))], lh=(-.2, -.4, -.6), flow=.55, flare=1.0, eye='tight', mouth='open', seen={'up': dict(rh=(.52, -.36, -.2), staff=(-46, 12)), 'up-side': dict(rh=(.6, -.2, -.3), staff=(-30, 4)), 'up-side-left': dict(rh=(.6, -.2, -.3), staff=(-24, 8))}),
         dict(_GRIP, at=(5, -2, -5), lean=18, twist=-44, nod=8, look=32, rh=(.4, -.52, -.42), staff=(-74, 2), sweep=[dict(rh=(.6, -.14, -.44), staff=(-16, -8)), dict(rh=(.56, -.34, -.46), staff=(-46, -6))], lh=(-.36, -.4, -.5), flow=.65, flare=.7, eye='tight', mouth='open'),
         dict(_GRIP, at=(3, -1, -3), lean=12, twist=-38, nod=5, look=28, rh=(.36, -.42, -.36), staff=(-62, 28), lh=(-.2, -.3, -.7), flow=.75, flare=.2, mouth='small'),
         dict(_GRIP, at=(1, 0, -1), lean=5, twist=-10, nod=2, look=8, rh=(.46, .06, -.4), staff=(-10, 76), flow=.9, mouth='small', seen={'down-side': dict(rh=(.34, .4, -.4), staff=(10, 80))})]


def dazed(i):
    """Somebody has told him yes. He holds on to his staff."""
    s, c = math.sin(TAU * i / 4), math.cos(TAU * i / 4)
    return dict(at=(2 + c, 2.2 * s, -5), lean=17 + 2 * c, tilt=7 * s, twist=4 * s, nod=13 + 3 * c, look=9 * c, cock=8 * s, rh=(.56, .18, -.52), staff=(8 * s, 86), lh=(.44, .1, .36), palm=(-.1, .5, .8), glow=(.2, .5, .1, .4)[i], eye='tight', mouth='small', flat=.7, flow=i / 4,
                seen={'side': dict(lh=(.44, .4, .36)), 'up': dict(lh=(.36, -.1, .4)), 'up-side': dict(lh=(.36, 0, .4))})


# he can't any more: down on one knee
_K = dict(rf=(-9, 5, 0, 38), lf=(8, -6, 0, 0))
KNEEL = [dict(at=(0, 0, -.12), lean=6, nod=18, rh=(.5, .14, -.3), lh=(.4, .1, -.5), eye='tight', mouth='open', flat=.6, flow=.1),
         dict(_K, at=(1, 0, -.3), lean=20, nod=12, rh=(.62, .06, -.1), lh=(.6, .3, -.3), eye='tight', mouth='small', flat=1, flow=.25),
         dict(_K, at=(1, 0, -.42), lean=27, nod=20, rh=(.66, .02, .02), lh=(.62, .4, -.22), eye='down', flat=1, flow=.4),
         dict(_K, at=(1, 0, -.39), lean=23, nod=16, rh=(.66, .02, 0), lh=(.62, .4, -.24), eye='down', flat=.8, flow=.55)]

# somebody has answered him, and his Beacon burns: he is who he was
RISE = [dict(_K, at=(1, 0, -.36), lean=16, nod=-6, rh=(.62, .04, 0), lh=(.5, .3, -.3), eye='wide', mouth='open', lit=True, glow=1, flow=.1),
        dict(at=(0, 0, -.1), lean=3, nod=-10, rh=(.56, .12, -.2), lh=(.36, -.1, -.5), palm=(.8, 0, .5), eye='open', mouth='small', lit=True, glow=1.2, flow=.3, flare=.3),
        dict(at=(0, 0, 0), lean=-2, nod=-13, rh=(.42, .24, .16), lh=(.3, -.3, -.6), palm=(.8, -.3, .4), down=False, eye='open', mouth='small', lit=True, glow=1.4, lift=1, flow=.5)]

# ---- what only one of them does
# Tunnels: he rams it into the road, and the road opens
DIG = [dict(_GRIP, at=(-1, 0, 1), lean=-5, nod=-6, rh=(.42, -.62, .3), both=-12, staff=(0, 88), flow=.1, mouth='small', lift=1, seen={'down': dict(rh=(.42, -.3, .3), both=None, lh=(.5, .3, .1))}),
       dict(_GRIP, at=(-1, 0, 3), lean=-8, nod=-8, rh=(.4, -.6, .5), both=-12, staff=(0, 90), flow=.25, eye='wide', lift=2, seen={'down': dict(rh=(.4, -.3, .5), both=None, lh=(.5, .3, .3))}),
       dict(at=(2, 0, -6), lean=24, nod=14, rh=(.62, -.62, -.34), both=12, staff=(0, 91), flow=.4, flare=.3, eye='tight', mouth='open'),
       dict(_GRIP, at=(1, 0, -30), lean=10, nod=6, rh=(.5, -.62, .1), both=-12, staff=(0, 90), flow=.5, flare=-.7, eye='tight', deep=1),
       dict(_GRIP, at=(0, 0, -57), lean=4, nod=2, rh=(.4, -.62, .3), both=-12, staff=(0, 90), flow=.6, flare=-.9, eye='tight', deep=1)]
OUT = [dict(_GRIP, at=(0, 0, -24), lean=-4, nod=-12, rh=(.2, -.14, .7), staff=(10, 86), lh=(.1, .1, .7), palm=(0, -.2, 1), flow=.1, flare=-.6, eye='wide', mouth='no', deep=1),
       dict(_GRIP, at=(2, 0, 13), lean=-9, nod=-14, rh=(.1, .24, .82), staff=(24, 74), lh=(.1, -.5, .6), palm=(0, -.6, 1), rf=(-5, 7, 11, 40), lf=(3, -7, 9, 24), flow=.2, flare=.5, eye='wide', mouth='no'),
       dict(_GRIP, at=(1, 0, 8), lean=4, nod=-2, rh=(.36, .3, .5), staff=(20, 60), lh=(.3, -.6, .2), palm=(.2, -.8, .5), rf=(-3, 8, 5, 20), lf=(4, -8, 5, 10), flow=.35, flare=.4, eye='tight', mouth='open'),
       dict(at=(1, 0, -6), lean=16, nod=8, rh=(.6, .1, -.3), lh=(.4, -.3, -.5), flow=.5, flare=-.2, eye='tight', mouth='open'),
       dict(at=(0, 0, -1), lean=5, nod=2, flow=.7, mouth='small')]

# Dwarves: his horns down, and off
_FACED = {'down': dict(nod=-6), 'down-side': dict(nod=12), 'down-side-left': dict(nod=12)}                       # (end-on they would be two stumps)
HORNS = [dict(at=(-1, 0, -2), lean=8, nod=6, rh=(.3, .3, -.4), staff=(20, 70), down=False, lh=(-.1, -.3, -.8), rf=(-6, 8, 0, 10), flow=.1),
         dict(at=(-4, 0, -5), lean=26, nod=22, rh=(-.1, .4, -.5), staff=(30, 34), down=False, lh=(-.3, -.3, -.7), rf=(-13, 8, 2, 40), lf=(5, -8, 0, 0), eye='tight', flow=.25, seen=_FACED),
         dict(at=(-6, 0, -6), lean=33, nod=30, rh=(-.2, .4, -.5), staff=(34, 26), down=False, lh=(-.4, -.3, -.6), rf=(-9, 8, 0, 20), lf=(5, -8, 0, 0), eye='tight', flow=.4, mouth='open', seen=_FACED)]


def charge(i):
    """Two leaps, head first."""
    p = i / 6
    s, c = math.sin(TAU * p), math.cos(TAU * p)

    def foot(q):
        q %= 1
        return (15 - 78 * q, 0, 0) if q < .36 else (-13 + 28 * (q - .36) / .64, 11 * math.sin(math.pi * (q - .36) / .64), 46 * math.sin(math.pi * (q - .36) / .64) - 8 * (q > .8))
    (a, az, at), (b, bz, bt) = foot(p), foot(p + .5)
    return dict(at=(4, .8 * s, -5 + 3 * abs(math.sin(TAU * p + .6))), lean=40, nod=30, twist=9 * c, look=-6 * c, rh=(-.1 + .24 * c, .34, -.5), staff=(32, 22 + 6 * s), down=False, lh=(.1 - .46 * c, -.26, -.6 + .16 * c), rf=(a, 7, az, at), lf=(b, -7, bz, bt), eye='tight', mouth='open', flow=p,
                flare=1.6, seen=_FACED)


# Marsh: she lifts the water, and lets it go
TIDE = [dict(_GRIP, at=(0, 0, -1), lean=5, nod=5, rh=(.5, .2, -.3), staff=(10, 82), lh=(.5, -.2, -.5), palm=(.8, 0, -.4), flow=.1),
        dict(_GRIP, at=(-1, 0, 1), lean=-4, nod=-7, rh=(.4, .34, .12), staff=(16, 80), lh=(.4, -.44, .24), palm=(.3, -.4, .8), flow=.25, mouth='small'),
        dict(_GRIP, at=(-2, 0, 2), lean=-8, nod=-11, rh=(.2, .44, .28), staff=(24, 74), lh=(.24, -.5, .64), palm=(0, -.4, 1), flow=.4, lift=1, eye='wide', glow=.5),
        dict(_GRIP, at=(4, 0, -2), lean=15, nod=6, rh=(.76, .3, .1), staff=(20, 30), lh=(.86, -.3, .08), palm=(1, -.1, -.1), flow=.55, flare=.8, eye='tight', mouth='no', glow=.9),
        dict(_GRIP, at=(3, 0, -2), lean=12, nod=4, rh=(.74, .3, -.1), staff=(18, 40), lh=(.84, -.3, -.12), palm=(.9, -.1, -.4), flow=.65, flare=.4, mouth='no', glow=.6),
        dict(at=(1, 0, 0), lean=4, nod=1, rh=(.52, .2, -.42), lh=(.44, -.3, -.5), palm=(.8, 0, -.3), flow=.85, mouth='small')]

# Treaty: a line, and he is the first to jump over it
LEAP = [dict(_GRIP, at=(-3, 0, -10), lean=26, nod=2, rh=(-.1, .4, -.4), staff=(40, 30), lh=(.3, -.3, -.5), palm=(.6, 0, -.6), rf=(-6, 7, 0, 14), lf=(4, -7, 0, 0), flat=.8, gape=.2, eye='tight', flow=.1),
        dict(_GRIP, at=(6, 0, 4), lean=30, nod=-14, rh=(.2, .44, .3), staff=(50, 40), lh=(.7, -.3, .4), palm=(.8, -.2, .6), rf=(-17, 6, 6, 62), lf=(-12, -6, 3, 50), flat=.5, gape=.6, eye='wide', flow=.25, flare=1.3),
        dict(_GRIP, at=(4, 0, 10), lean=22, nod=-8, rh=(.3, .5, .5), staff=(46, 48), lh=(.8, -.4, .5), palm=(.7, -.3, .6), rf=(-12, 7, 12, 40), lf=(4, -7, 15, 16), flat=.4, gape=.7, eye='wide', flow=.4, flare=1.0),
        dict(_GRIP, at=(5, 0, 5), lean=33, nod=2, rh=(.7, .3, .2), staff=(14, 26), lh=(.9, -.2, .0), palm=(1, 0, -.3), rf=(6, 7, 7, -10), lf=(12, -7, 5, -6), flat=.7, gape=.6, eye='tight', flow=.5, flare=.9),
        dict(_GRIP, at=(4, 0, -13), lean=42, nod=6, rh=(.7, .3, -.62), staff=(16, 12), lh=(.76, -.3, -.8), palm=(1, 0, -.4), rf=(-8, 8, 0, 20), lf=(8, -8, 0, 0), flat=1, gape=.3, eye='tight', flow=.6, flare=-.4)]
HOWL = [dict(at=(1, 0, -3), lean=14, nod=16, lh=(.3, -.2, -.6), flat=.6, eye='shut', flow=.1),
        dict(at=(-1, 0, 1), lean=-8, nod=-46, lh=(.1, -.4, -.5), palm=(.2, -.5, .4), flat=.45, gape=.5, eye='shut', flow=.3, lift=1),
        dict(at=(-1, 0, 2), lean=-10, nod=-57, lh=(.06, -.44, -.44), palm=(.2, -.5, .6), flat=.5, gape=.62, eye='shut', flow=.5, lift=2)]

# We need no one: he has it proclaimed
DECREE = [dict(at=(0, 0, 0), lean=-1, nod=-4, rh=(.4, .3, -.3), staff=(20, 84), down=False, lh=(.4, -.3, -.4), palm=(.8, -.3, 0), flow=.1),
          dict(at=(-1, 0, 1), lean=-6, nod=-12, rh=(.24, .52, .06), staff=(44, 72), down=False, lh=(.2, -.7, .1), palm=(.2, -.8, .5), flow=.3, mouth='open', lift=1),
          dict(at=(-1, 0, 2), lean=-9, nod=-16, rh=(.16, .6, .16), staff=(50, 68), down=False, lh=(.14, -.84, .3), palm=(.1, -.8, .7), flow=.5, mouth='no', eye='down', lift=2),
          dict(at=(3, 0, -1), lean=9, nod=-3, rh=(.7, .3, .1), staff=(14, 60), down=False, lh=(.8, -.3, -.1), palm=(1, -.1, -.1), flow=.7, flare=.6, mouth='no', eye='wide')]

# "...": the seventh word at that table
STILL = [dict(nod=2, look=4, flow=.0), dict(nod=-2, look=0, mouth='open', lift=1, lh=(.4, .1, -.4), palm=(.8, 0, .4), flow=.15), dict(nod=-3, look=0, mouth='open', lift=1, lh=(.5, .06, -.3), palm=(.8, 0, .5), flow=.3), dict(nod=3, look=2, mouth='small', lh=(.46, .04, -.42), flow=.45),
         dict(lean=3, nod=13, look=9, eye='down', flow=.6), dict(lean=4, nod=16, look=11, eye='down', flow=.8)]
STAMP = [dict(at=(-1, 0, 1), lean=-3, nod=-4, rh=(.42, .06, .1), staff=(0, 89), down=False, lh=(.44, .06, -.4), flow=.1, eye='down'), dict(at=(-1, 0, 2), lean=-5, nod=-6, rh=(.38, .04, .34), staff=(0, 90), down=False, lh=(.44, .06, -.4), flow=.25, eye='shut', lift=1),
         dict(at=(1, 0, -2), lean=9, nod=12, rh=(.5, .08, -.56), staff=(0, 91), lh=(.44, .06, -.46), flow=.4, flare=.4, eye='shut'), dict(at=(0, 0, 0), lean=5, nod=9, rh=(.48, .1, -.48), lh=(.44, .06, -.44), flow=.6, eye='down')]

FIVE = {'idle': (idle, 6, 2, True, None), 'walk': (walk, 8, 1, True, None), 'no_windup': (NO_UP, 3, 2, False, 'idle'), 'no': (NO, 4, 1, False, 'no_windup'), 'staff_windup': (STAFF_UP, 3, 2, False, 'idle'), 'staff': (STAFF, 5, 1, False, 'staff_windup'),
        'dazed': (dazed, 4, 2, True, None), 'kneel': (KNEEL, 4, 1, False, 'dazed'), 'rise': (RISE, 3, 2, False, 'kneel')}
OWN = {'dwarf': {**FIVE, 'dig': (DIG, 5, 1, False, 'idle'), 'out': (OUT, 5, 1, False, None)}, 'orc': {**FIVE, 'horns': (HORNS, 3, 2, False, 'idle'), 'charge': (charge, 6, 1, True, None)}, 'queen': {**FIVE, 'tide': (TIDE, 6, 1, False, 'idle')},
       'chief': {**FIVE, 'leap': (LEAP, 5, 1, False, 'idle'), 'howl': (HOWL, 3, 2, False, 'idle')}, 'king': {**FIVE, 'decree': (DECREE, 4, 2, False, 'idle')},
       'elf': {'idle': FIVE['idle'], 'walk': FIVE['walk'], 'still': (STILL, 6, 2, True, None), 'stamp': (STAMP, 4, 2, False, 'idle'), 'kneel': FIVE['kneel'], 'rise': FIVE['rise']}}
# the action: how it is made, its drawings, how long each is up (in twelfths of a second), whether it goes round, what it follows. Who does it stands before it; the king is the one whom the others are named after
ACTIONS = {(a if who == 'king' else f'{who}_{a}'): (who, *spec) for who in ('king', 'dwarf', 'orc', 'queen', 'chief', 'elf') for a, spec in OWN[who].items()}
DEEP = 'kneel', 'rise'
_made = {}


def who_of(action):
    """(who, what)"""
    who = ACTIONS[action][0]
    return who, action if who == 'king' else action[len(who) + 1:]


def fitted(who, what, i, kw):
    """The pose for his size: how far he goes down on his knee depends on how long his legs are."""
    b, kw = BUILDS[who], dict(kw)
    if what in DEEP and 'at' in kw:
        f, r, z = kw['at']
        kw['at'] = f, r, z * b.waist
    if what in DEEP and b.name == 'dwarf' and 'at' in kw:
        f, r, z = kw['at']
        kw['at'] = f, r, .62 * z
    for foot in ('rf', 'lf'):                       # how far apart: as he stands, and a stride as long as his legs
        if foot in kw:
            f, r, z, up = kw[foot]
            k = 1 if what == 'walk' else (b.waist / 38 + 1) / 2
            kw[foot] = f * k, math.copysign(b.stand * max(1, abs(r) / 6), r), z * k, up
    if who == 'chief':
        kw.setdefault('gape', {'open': .3, 'no': .62}.get(kw.get('mouth'), 0.0))
    return kw


def poses(action):
    """The action's poses, each knowing the ones before it."""
    if action not in _made:
        who, make, n, _, loop, after = ACTIONS[action]
        what = who_of(action)[1]
        ps = [Pose(BUILDS[who], **fitted(who, what, i, make(i) if callable(make) else make[i])) for i in range(n)]
        lead = [] if loop or not after or after not in OWN[who] else poses(after if who == 'king' else f'{who}_{after}')
        for i, p in enumerate(ps):
            p.before = tuple(ps[(i - 1 - k) % n] for k in range(n)) if loop else tuple(ps[:i][::-1]) + (tuple(lead[::-1]) or (ps[0],))
        _made[action] = ps
    return _made[action]


def rig():
    """For bosses.json: where the fire of his Beacon is in every drawing, and the middle of his head (f, r, z of each, in his own frame, in whole pixels): that is where a word comes from."""
    return {'rig': {a: ' '.join(str(round(c)) for p in poses(a) for q in (p.top(), p.head().o) for c in q) for a in ACTIONS}}
