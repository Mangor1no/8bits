"""The Lost Caravan's animations, as poses of its skeleton: one set of poses drives all eight views.

Timed at 12 drawings a second: a build-up is drawn on twos, a strike on ones, with a smear where a hand goes too fast to be seen. Nothing
pulls it, so its hands do: they reach out, take hold of the ground, and haul the wagon after them. The bed comes first, then the canvas, which
fills, streams and swings past it; the lanterns and the bells come last. It winds up the other way, goes past where it is going, and settles.

Plan before drawing: `python3 -m handdrawn.caravan --plan` draws every action as its shapes and the paths they travel.
"""
import math

from .skeleton import Pose

FPS = 12
TAU = math.tau
STEP = 3.14                                         # px its wheels go over the ground from one drawing to the next:
WALK_SPEED = STEP * FPS                             # 37.7 px a second, and a planted hand goes back under it just as fast
RUN_SPEED = 170.0
ARMS = ('right arm', 'left arm', 'right hand', 'left hand')
RH, LH = (54, 15, 4.6), (47, -17, 4.6)              # where they lie at rest


def ease(k):
    return k * k * (3 - 2 * k)


def both(f, r, z):
    return dict(rh=(f, r, z), lh=(f, -r, z))


def idle(i):
    """The wind goes in and out of it like a breath: quick in, held, slow out. It drums with its fingers; who is inside looks out."""
    drum = (0, 0, 0, 2.6, 0, 2.2, 0, 0)[i]
    return dict(rise=(0, 1, 1, 1, 1, 0, 0, 0)[i], swell=(.05, .5, .9, 1, .85, .55, .25, .05)[i], flow=i / 8, swing=1.1 * math.sin(TAU * i / 8 - 1.2), rh=(RH[0], RH[1], RH[2] + drum), lh=LH,
                glow=(1, 1, 1, 1, 1, 1, .5, 1)[i], peep=(0, 0, 1, 0, 0, 2, 0, 0)[i], peek=(0, 0, 0, 1, 1, 2, 2, 0)[i], ring_=(0, 0, 0, 1, 0, 0, 0, 0)[i])


def _haul(u, side):
    """Where a hand is, u of the way through its reach: it holds the ground for seven drawings of twelve, then it reaches out again."""
    if u < 7 / 12:
        return (59 - STEP * 12 * u, side * 15, 4.6), 'flat'
    w = (u - 7 / 12) * 12 / 5
    return (59 - STEP * 7 + STEP * 7 * ease(w), side * (15 + 6 * math.sin(math.pi * w)), 4.6 + 15 * math.sin(math.pi * w) ** .8), 'open' if w < .85 else 'flat'


def walk(i):
    """It hauls itself along, hand over hand, and the wagon lurches after each of them."""
    (rh, rp), (lh, lp) = _haul(i / 12 % 1, 1), _haul((i / 12 + .5) % 1, -1)
    a = TAU * i / 6
    return dict(rh=rh, rp=rp, lh=lh, lp=lp, spin=i, up=1.7 * math.cos(a - .5), rise=(1, 1, 0, 0, 0, 1)[i % 6], sway=2.4 * math.sin(TAU * i / 12 + .6), lean=1.2 + 1.6 * math.sin(a - 1.2), swell=.35 + .3 * math.sin(a - 2),
                flow=i / 6 % 1, wave=.35, swing=1.8 * math.sin(a - 2.2), late=2, ring_=(0, 1, 2)[i // 2 % 3])


# it takes hold of the ground far ahead, and draws itself back like a bow
def dig(i):
    return [dict(both(60, 15, 16), rp='open', lp='open', lean=-1, swell=.5, up=1.5),
            dict(both(66, 14, 4.6), up=-2, lean=1, swell=-.1, glow=2, brow=.7),
            dict(both(71, 14, 4.6), at=(-5, 0, 0), up=-3.5, lean=-3, swell=-.4, glow=2, brow=.9, swing=2, spin=-1),
            dict(both(73, 14, 4.6), at=(-7, 0, 0), up=-4.5, lean=-4, swell=-.5, glow=2, brow=1, swing=2.6, spin=-1.5, sway=1)][i]


# and off it goes: both hands strike the ground, throw it behind them, and it flies on its hind wheels until they strike again
RUN = [dict(both(68, 15, 4.6), up=1, lean=4, wave=.7), dict(both(50, 16, 4.6), up=-2.5, lean=6, wave=.9), dict(both(30, 18, 5), up=3, lean=8, wave=1.1, at=(0, 0, 1)),
       dict(both(24, 22, 18), rp='open', lp='open', up=8, lean=9, wave=1.2, at=(0, 0, 3)), dict(both(46, 21, 30), rp='open', lp='open', up=9, lean=7, wave=1, at=(0, 0, 3)),
       dict(both(66, 16, 20), rp='claw', lp='claw', up=5, lean=5, wave=.8, at=(0, 0, 1))]


def run(i):
    return dict(RUN[i], spin=i * 1.6, blur=1, flow=i / 6, glow=2, brow=.8, gape=.35, swing=(-2, -3, -4, -4.4, -3, -2)[i], swell=-.2, late=1.4, ring_=i % 3, smear=1)


# it digs its hands in: its nose goes down, and all that is cloth goes on
def skid(i):
    return [dict(both(66, 18, 4.6), up=-6, lean=-5, swing=4, glow=2, wave=.6, gape=.2), dict(both(58, 19, 4.6), up=-8.5, lean=-9, swing=6, glow=2, wave=.8, swell=.6),
            dict(both(55, 18, 4.6), up=-3, lean=-4, swing=1, swell=.9), dict(both(53, 17, 4.6), up=1.2, lean=1.5, swing=-1.6, swell=.6)][i]


# it draws its arms in, they push out its cloth from inside, and out they come (the game draws them: they are as long as they have to be)
def reach_windup(i):
    return [dict(both(46, 15, 13), rp='open', lp='open', up=1, swell=.3), dict(both(38, 11, 25), rp='claw', lp='claw', up=2.4, swell=.6, bulge=.3, brow=.6, glow=2),
            dict(gone=ARMS, up=3.4, swell=.6, bulge=.8, brow=.9, glow=2, gape=.1, flow=.2, sway=1.4), dict(gone=ARMS, up=4, swell=.7, bulge=1, brow=1, glow=2, gape=.15, flow=.45, sway=-1.4)][i]


def reach(i):
    return dict([dict(up=-4, lean=-4, swing=4), dict(up=-3, lean=-3, swing=2), dict(up=-2.4, lean=-2, sway=1), dict(up=-2.6, lean=-2.2, sway=-1), dict(up=2, lean=2, gape=.4, swing=-2), dict(up=.6, gape=.1, swing=-1)][i],
                gone=ARMS, glow=2, brow=.8, flow=i / 6, wave=.4, late=1.4, **({'gape': 1} if i < 4 else {}))


# it rummages in its load, heaves a piece of it up over its head, and throws
def throw_windup(i):
    return [dict(both(38, 9, 29), rp='open', lp='open', up=-1, swell=.4), dict(gone=ARMS, up=-2, swell=.7, bulge=.9, flow=.3, sway=-2.4, gape=.3, brow=.5),
            dict(both(41, 10.4, 42), rp='claw', lp='claw', cargo=(44, 0, 41), up=5, lean=2, gape=.5, glow=2),
            dict(both(29, 10.4, 63), rp='claw', lp='claw', cargo=(29, 0, 63), up=11, lean=4, gape=.8, glow=2, brow=.7, swing=-3)][i]


def throw(i):
    return dict([dict(both(50, 10, 58), rp='claw', lp='claw', cargo=(53, 0, 58), up=3, lean=0, gape=1, smear=2), dict(both(65, 11, 30), rp='open', lp='open', up=-6, lean=-6, gape=1, swing=5, smear=2),
                 dict(both(60, 14, 10), rp='open', lp='open', up=-7.5, lean=-8, gape=.6, swing=6), dict(both(58, 16, 4.6), up=-4, lean=-4, gape=.3, swing=2),
                 dict(both(56, 16, 4.6), up=0, lean=0, swing=-1.4), dict(rh=RH, lh=LH, up=.6, lean=.6, swing=-.6)][i], glow=2, brow=.8, flow=.5 + i / 12, wave=.5, late=1.4)


# it crouches, rears up on its hind wheels, throws its arms wide, and every bell on it rings
def call_windup(i):
    return dict([dict(rh=(50, 17, 4.6), lh=(48, -18, 4.6), up=-2, swell=0), dict(rh=(47, 18, 4.6), lh=(46, -18, 4.6), up=-4.5, lean=-1.5, swell=-.3, brow=.7),
                 dict(rh=(45, 19, 4.6), lh=(45, -19, 4.6), up=-6, lean=-2.4, swell=-.5, brow=1, glow=.5), dict(rh=(45, 19, 4.6), lh=(45, -19, 4.6), up=-6.6, lean=-2.6, swell=-.6, brow=1, glow=.5, sway=1)][i])


def call(i):
    return dict([dict(both(48, 22, 40), up=13, lean=4, swell=.4, smear=1), dict(both(34, 27, 66), up=27, lean=5, swell=1, wave=1), dict(both(32, 29, 69), up=29, lean=3, swell=1, wave=1.2, sway=1.4),
                 dict(both(33, 28, 67), up=26, lean=3, swell=.9, wave=1.2, sway=-1.4), dict(both(32, 29, 68), up=27, lean=3, swell=1, wave=1.2, sway=1.4), dict(both(62, 17, 4.6), rp='flat', lp='flat', up=-5, lean=-6, swell=.3, swing=5)][i],
                **({'rp': 'open', 'lp': 'open'} if i < 5 else {}), glow=2, gape=1 if i < 5 else .3, brow=.3, flow=i / 6, ring_=i % 3, late=1.2)


# one of its front wheels is off: it lies on its axle, props itself up with one hand, and feels about for the wheel with the other
def daze(i):
    a = TAU * i / 8
    return dict(off=('right front wheel',), roll=6.5 + .5 * math.sin(a), up=-7 + .4 * math.cos(a), rh=(42, 21, 4.6), lh=(52 + 7 * math.cos(a), -15 + 6 * math.sin(a), 4.6 if i % 4 else 7), lp='flat' if i % 4 else 'open',
                glow=(1, .5, 1, 1, .5, 1, .5, 1)[i], swing=3 * math.sin(a), swell=.2 + .3 * math.sin(a), flow=i / 8, brow=0, gape=.3, peek=(0, 1, 2, 1, 0, 1, 2, 1)[i], peep=(0, 1, 0, 2, 0, 1, 0, 2)[i])


# its end: it goes up, its arms to the sky, and hangs there; then it comes down, its wheels fly off it, and the breath goes out of its cloth
def death(i):
    wheels = tuple(f'{s} {e} wheel' for s in ('right', 'left') for e in ('front', 'back'))
    return dict([dict(both(46, 25, 44), rp='open', lp='open', up=9, lean=-4, glow=2, gape=1, brow=0, swell=1, swing=-4), dict(both(32, 28, 66), rp='open', lp='open', up=21, glow=2, gape=1, brow=0, swell=1.1, wave=.6, swing=2),
                 dict(both(27, 27, 70), rp='open', lp='open', up=24, glow=1, gape=1, brow=0, swell=1.1, lean=3, at=(0, 0, 2), swing=3), dict(both(52, 26, 38), rp='open', lp='open', up=5, lean=9, wave=1.2, glow=1, gape=.8, brow=0, at=(1, 0, 4), smear=2),
                 dict(rh=(58, 25, 2), lh=(56, -26, 2), rp='limp', lp='limp', up=-2, at=(1, 0, -10), off=wheels, fallen=.5, flat=.15, swell=1.4, glow=1, gape=.5, brow=0, swing=5),
                 dict(rh=(58, 25, 3), lh=(56, -26, 3), rp='limp', lp='limp', up=1.5, at=(1, 0, -8), off=wheels, fallen=.85, flat=.5, swell=.4, glow=.5, brow=.4, swing=-2),
                 dict(rh=(59, 25, 2), lh=(57, -26, 2), rp='limp', lp='limp', at=(1, 0, -10), off=wheels, fallen=1, flat=.78, glow=.5, brow=.6), dict(rh=(59, 25, 2), lh=(57, -26, 2), rp='limp', lp='limp', at=(1, 0, -10), off=wheels, fallen=1, flat=.9, glow=0, brow=.6)][i],
                flow=i / 8, late=1.4)


# the action: how it is made, its drawings, how long each is up (in twelfths of a second), whether it goes round, what it follows
ACTIONS = {'idle': (idle, 8, 2, True, None), 'walk': (walk, 12, 1, True, None), 'dig': (dig, 4, 2, False, 'idle'), 'run': (run, 6, 1, True, None), 'skid': (skid, 4, 1, False, 'run'),
           'reach_windup': (reach_windup, 4, 2, False, 'idle'), 'reach': (reach, 6, 1, False, 'reach_windup'), 'throw_windup': (throw_windup, 4, 2, False, 'idle'), 'throw': (throw, 6, 1, False, 'throw_windup'),
           'call_windup': (call_windup, 4, 2, False, 'idle'), 'call': (call, 6, 1, False, 'call_windup'), 'daze': (daze, 8, 2, True, None), 'death': (death, 8, 1, False, 'idle')}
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
