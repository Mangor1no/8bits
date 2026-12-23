"""Shadowed Pip's animations, as poses of his skeleton: one set of poses drives all eight views.

Timed at 12 drawings a second: a build-up is drawn on twos, a strike on ones, with a smear where a hand goes too fast to be seen. All
that the dark does are the games that a child plays: it claps hands, makes shadows with a candle, hides under the blanket, jumps up
and shouts. It winds up the other way first, goes past where it is going, and settles; the hem and the ears of the blanket come after
it by a drawing or two. The boy in it only holds on to his toy guard. Each strike lands on the drawing in its middle.

Plan before drawing: `python3 -m handdrawn.pip --plan` draws every action as its shapes and the paths they travel.
"""
import math

from .skeleton import Pose

FPS = 12
WALK_SPEED = 26.0                                   # px a second: how fast a planted foot goes back under him
TAU = math.tau


def both(f, r, z):
    return dict(rh=(f, r, z), lh=(f, -r, z))


def idle(i):
    """The breath quick in, held, slow out; the ears and the hem ride it late. It blinks, and he blinks, never together; his tears run."""
    return dict(rise=(0, 1, 1, 1, 1, 0, 0, 0)[i], flow=i / 8, eye='shut' if i == 6 else 'half', look_='shut' if i == 2 else 'scared', tears=(1, 1, 0, 2, 2, 3, 3, 0)[i],
                bow=(0, 0, 0, 0, 0, 0, 0, 0)[i])


def _foot(u):
    """How far ahead a foot is, u of the way through its step: half of it on the ground, which goes back under him."""
    reach = WALK_SPEED * .25 / 2
    return reach - 2 * reach * u * 2 if u < .5 else -reach + 2 * reach * (u - .5) * 2


def walk(i):
    """He patters in front, on bare feet, and the dark sways along behind him, its hem dragging."""
    s = math.sin(TAU * i / 12)
    u = i / 6 % 1
    return dict(rise=(0, 1, 0, 0, 1, 0)[i % 6], tilt=1.8 * s, lean=3.5, cock=-3 * s, step=(_foot(u), _foot((u + .5) % 1)), hop=(0, 1, 0)[i % 3], flow=i / 12, wave=.5, flare=.1, late=2.6,
                eye='half', tears=(1, 2, 3)[i % 3])


# pat-a-cake: its arms go out, wide, and it claps its hands together before it, on whoever is there
OPEN = [dict(both(14, 14, 20), rp='open', lp='open', lean=1, eye='half'),
        dict(both(9, 26, 28), rp='open', lp='open', lean=-2, eye='open'),
        dict(both(1, 31, 36), rp='open', lp='open', lean=-5, tall=1.02, eye='open', mouth='grin', tip=.2),
        dict(both(-3, 32, 39), rp='open', lp='open', lean=-7, tall=1.03, eye='open', mouth='grin', tip=.3)]
CLAP = [dict(both(11, 29, 31), rp='flat', lp='flat', lean=0, eye='angry', mouth='grin', smear=1, tip=.1),
        dict(both(23, 17, 23), rp='flat', lp='flat', lean=6, eye='angry', mouth='grin', smear=1, look_='shut'),
        dict(both(25, 7, 20), rp='flat', lp='flat', lean=10, eye='angry', mouth='roar', smear=1, look_='shut'),
        dict(both(26, 2.6, 19), rp='flat', lp='flat', lean=12, tall=.95, wide=1.03, eye='angry', mouth='roar', look_='shut', says='open', tip=-.4),
        dict(both(26, 3.4, 19), rp='flat', lp='flat', lean=10, tall=.97, eye='angry', mouth='grin', look_='shut', tip=-.2),
        dict(both(20, 11, 19), rp='open', lp='open', lean=4, eye='half')]


def pat_windup(i):
    return dict(OPEN[i], flow=i / 8)


def pat(i):
    return dict(CLAP[i], flow=.5 + i / 12, late=1.6)


# shadow puppets: one hand lifts a candle behind its head, the other makes a wolf in front of it
POINTS = {'down': 188, 'down-side': -10, 'side': 2, 'up-side': 12, 'up': 0, 'up-side-left': 168, 'side-left': 178, 'down-side-left': 190}      # where the wolf's nose is


def puppet(rh, lh, rp, candle, **kw):
    seen = {v: dict(rw=w) for v, w in POINTS.items()}
    for v in ('side', 'side-left'):
        if lh[2] > 50:
            seen[v].update(lh=(-19, -12, lh[2] - 3), rh=(rh[0] + 2, rh[1] - 5, rh[2] + 4))
    seen['down'].update(rh=(rh[0] - 4, rh[1] + 9, rh[2] + 2))
    return dict(rh=rh, lh=lh, rp=rp, lp='fist', candle=candle, seen=seen, **kw)


STRIKE_A_LIGHT = [puppet((13, 13, 22), (12, -14, 22), 'open', 1, eye='half', lean=2, look_='scared'),
                  puppet((15, 14, 25), (1, -22, 46), 'open', 1, eye='open', lean=-1),
                  puppet((20, 13, 36), (-10, -20, 58), 'wolf', 2, eye='open', mouth='grin', lean=-3, tall=1.02, look_='wide'),
                  puppet((21, 13, 39), (-12, -20, 60), 'howl', 3, eye='open', mouth='grin', lean=-4, tall=1.03, look_='wide')]
SNAP = [puppet((18, 14, 42), (-12, -20, 60), 'howl', 2, eye='open', mouth='grin', lean=-6, tall=1.03, look_='wide'),
        puppet((24, 11, 37), (-12, -20, 60), 'howl', 3, eye='angry', mouth='grin', lean=1, look_='wide'),
        puppet((26, 9, 33), (-12, -20, 59), 'wolf', 2, eye='angry', mouth='roar', lean=5, smear=1, look_='shut'),
        puppet((26, 9, 32), (-12, -20, 58), 'wolf', 3, eye='angry', mouth='roar', lean=7, tall=.98, look_='shut', says='open', tip=-.3),
        puppet((25, 10, 33), (-12, -20, 58), 'wolf', 2, eye='angry', mouth='grin', lean=5, look_='shut'),
        puppet((22, 12, 37), (-12, -20, 60), 'howl', 3, eye='open', mouth='grin', lean=0, look_='wide')]


def puppet_windup(i):
    return dict(STRIKE_A_LIGHT[i], flow=i / 8)


def puppet_(i):
    return dict(SNAP[i], flow=.5 + i / 12, late=1.6)


# from under the bed: it rears up, plunges both arms into the dark on the floor, up to the elbows, and they come out elsewhere
def reach_windup(i):
    return dict([dict(both(9, 18, 40), rp='claw', lp='claw', eye='open', lean=0),
                 dict(both(3, 20, 54), rp='claw', lp='claw', eye='open', mouth='grin', lean=-6, tall=1.05, tip=.4),
                 dict(both(16, 17, 14), rp='claw', lp='claw', eye='angry', mouth='grin', lean=8, tall=.95, smear=1, look_='shut'),
                 dict(both(15, 17, 1), rp='none', lp='none', eye='angry', mouth='grin', lean=13, tall=.87, wide=1.04, nod=8, look_='shut', tip=-.4)][i], flow=i / 8)


def reach(i):
    """It feels about down there."""
    a, b = ((1, 0), (0, -1), (-1, 0), (0, 1))[i], (0, 1, 0, 1)[i]
    return dict(rh=(15 + a[0], 17 + a[1], 1), lh=(15 - a[1], -17 + a[0], 1), rp='none', lp='none', eye=('angry', 'open', 'open', 'angry')[i], mouth='grin', lean=11 + b, tall=.88, wide=1.03, nod=8,
                tilt=(1.5, 0, -1.5, 0)[i], look_='shut', flow=i / 4)


# hide-and-seek: he pulls it over his head, and it is only a heap on the floor, that trembles
def hide(i):
    return dict([dict(tall=1.03, lean=-2, eye='open', look_='wide', tip=.3),
                 dict(tall=.88, wide=1.04, lean=6, nod=14, eye='shut', look_='shut', open=.9, tip=.8, gone=('left hand', 'right hand')),
                 dict(lump=.55, wide=1.05, lean=6, eye=None, open=.4, tip=.9, look_='shut', gone=('left hand', 'right hand', 'head', 'hair', 'tunic', 'toy', 'left arm', 'right arm', 'peg')),
                 dict(lump=1, tall=.78, wide=1.14, tip=.6),
                 dict(lump=1, tall=1.12, wide=.96, tip=-.2),
                 dict(lump=1, tall=1, tip=0),
                 dict(lump=1, tall=.96, wide=1.02, tip=0),
                 dict(lump=1, tall=1.03, wide=.99, tip=.06)][i], flow=i / 8 if i < 5 else (i - 5) / 24)


# BOO!: out of the heap and up, as big as it can be
def boo(i):
    up = {'side': dict(rh=(16, 17, 57), lh=(-9, -20, 58)), 'side-left': dict(rh=(-9, 20, 58), lh=(16, -17, 57))}
    return dict([dict(lump=1, tall=.62, wide=1.2, tip=-.4),
                 dict(both(4, 13, 63), rp='claw', lp='claw', tall=1.2, wide=.8, flare=.9, at=(0, 0, 9), eye='wide', look_='shut', tip=-.6),
                 dict(both(8, 25, 60), rp='claw', lp='claw', tall=1.12, wide=.94, flare=1, at=(0, 0, 8), eye='wide', mouth='roar', look_='shut', says='open', tip=.4, seen=up),
                 dict(both(9, 26, 58), rp='claw', lp='claw', tall=1.07, wide=.98, flare=.7, at=(0, 0, 3), eye='wide', mouth='roar', look_='shut', says='open', tip=.7, seen=up),
                 dict(both(11, 25, 48), rp='claw', lp='claw', tall=.93, wide=1.08, flare=.2, lean=3, eye='wide', mouth='roar', look_='shut', says='open', tip=-.3),
                 dict(both(13, 18, 28), rp='open', lp='open', tall=.99, lean=2, eye='open', mouth='grin', look_='scared')][i], flow=i / 6, late=1.4)


# the toy guard: he holds her up before the light with both hands, as high as he can, and she strikes when he does
def guard(toy, rh, lh, candle, **kw):
    seen = {v: dict(lh=(-19, -12, lh[2] - 3)) for v in ('side', 'side-left')} if lh[2] > 50 else {}
    return dict(toy=toy, rh=rh, lh=lh, rp='claw', lp='fist', candle=candle, seen=seen, **kw)


RAISE = [guard((8.4, 0, 1), (12, 15, 26), (9, -16, 30), 1, eye='half', look_='shut', lean=3, bow=10, nod=6),
         guard((9, 0, 9), (10, 22, 36), (0, -22, 47), 1, eye='open', look_='cross', lean=0),
         guard((5, 0, 25), (4, 27, 46), (-11, -20, 59), 2, eye='angry', mouth='grin', look_='cross', says='open', lean=-3, tall=1.04),
         guard((3.6, 0, 28), (2, 28, 49), (-12, -20, 60), 3, eye='angry', mouth='grin', look_='cross', says='open', lean=-5, tall=1.06, hop=1, tip=.3)]
SHE_STRIKES = [guard((2, 0, 29), (0, 28, 51), (-12, -20, 60), 2, eye='angry', mouth='grin', look_='cross', says='open', lean=-6, tall=1.06, hop=2, tip=.4),
               guard((8, 0, 26), (10, 27, 46), (-12, -20, 60), 3, eye='angry', mouth='roar', look_='cross', says='open', lean=0, hop=1),
               guard((13, 0, 15), (19, 20, 34), (-12, -20, 59), 2, eye='angry', mouth='roar', look_='shut', says='open', lean=6, smear=1),
               guard((13, 0, 8), (22, 15, 27), (-12, -20, 58), 3, eye='angry', mouth='roar', look_='shut', says='open', lean=9, tall=.96, tip=-.4),
               guard((13, 0, 9), (21, 16, 28), (-12, -20, 58), 2, eye='angry', mouth='grin', look_='shut', lean=7, tall=.98),
               guard((9, 0, 19), (12, 23, 39), (-12, -20, 60), 3, eye='angry', mouth='grin', look_='cross', lean=0)]


def toy_windup(i):
    return dict(RAISE[i], flow=i / 8)


def toy(i):
    return dict(SHE_STRIKES[i], flow=.5 + i / 12, late=1.6)


# a deep breath, and all the candles are out
def blow_windup(i):
    return dict([dict(lean=-2, wide=1.02, eye='half'), dict(lean=-6, tall=1.03, wide=1.06, eye='open', mouth='oh', tip=.3, look_='wide'),
                 dict(lean=-10, tall=1.06, wide=1.12, eye='shut', mouth='oh', tip=.6, look_='wide', nod=-6),
                 dict(lean=-11, tall=1.07, wide=1.14, eye='shut', mouth='oh', tip=.7, look_='wide', nod=-7)][i], flow=i / 8)


def blow(i):
    return dict([dict(lean=0, tall=1.02, wide=1.04, tip=.2), dict(lean=9, tall=.98, wide=.96, flare=.35, wave=.6, tip=-.8, nod=4), dict(lean=14, tall=.96, wide=.93, flare=.5, wave=1, tip=-1, nod=6),
                 dict(lean=15, tall=.96, wide=.92, flare=.5, wave=1, tip=-1, nod=6), dict(lean=11, tall=.97, wide=.95, flare=.3, wave=.8, tip=-.6, nod=4), dict(lean=4, wide=.98, tip=0)][i],
                eye='shut', mouth='oh' if i < 5 else None, look_='shut', flow=.5 + i / 6, late=1.6)


# found! The blanket is off its eyes: it reels, its hands hang, and he holds his guard out between them
def daze(i):
    a = TAU * i / 6
    s, c = math.sin(a), math.cos(a)
    return dict(rh=(9 + 2 * c, 19 + 2 * s, 11), lh=(9 - 2 * c, -19 + 2 * s, 11), rp='open', lp='open', rw=-95, lw=-85, tilt=5 * s, lean=2 + 3 * c, cock=9 * s, nod=6, eye='dizzy', mouth='zig',
                look_='wide', says='small', flow=i / 6, tip=-.7 + .3 * s, tall=.97)


# its end: the light is in under the blanket. It rears up, flings its arms out, and there is nobody in it: it comes down in a heap
def death(i):
    none = ('left hand', 'right hand', 'head', 'hair', 'tunic', 'toy', 'left arm', 'right arm', 'peg')
    return dict([dict(both(4, 27, 46), rp='open', lp='open', lean=-12, eye='wide', mouth='roar', look_='shut', tip=-.5),
                 dict(both(-3, 27, 53), rp='open', lp='open', lean=-15, tall=1.08, eye='wide', mouth='roar', look_='shut', tip=.5, light=.3, at=(-2, 0, 3)),
                 dict(both(0, 22, 62), rp='open', lp='open', lean=-8, tall=1.2, wide=.86, flare=.7, eye='wide', mouth='roar', look_='wide', tip=.9, light=.7, at=(-2, 0, 6)),
                 dict(both(8, 20, 34), rp='open', lp='open', tall=.94, wide=1.02, flare=.6, eye='shut', look_='wide', tip=1, light=1, at=(-1, 0, 2)),
                 dict(lump=.6, wide=1.1, eye=None, open=.4, tip=1, gone=none),
                 dict(lump=1, tall=.66, wide=1.18, tip=.5), dict(lump=1, tall=1.08, wide=.98, tip=-.3), dict(lump=1, tall=.97, wide=1.02, tip=0)][i], flow=i / 8, late=1.4)


# the action: how it is made, its drawings, how long each is up (in twelfths of a second), whether it goes round, what it follows
ACTIONS = {'idle': (idle, 8, 2, True, None), 'walk': (walk, 12, 1, True, None), 'pat_windup': (pat_windup, 4, 2, False, 'idle'), 'pat': (pat, 6, 1, False, 'pat_windup'),
           'puppet_windup': (puppet_windup, 4, 2, False, 'idle'), 'puppet': (puppet_, 6, 1, False, 'puppet_windup'), 'reach_windup': (reach_windup, 4, 2, False, 'idle'),
           'reach': (reach, 4, 2, True, None), 'hide': (hide, 8, 1, False, 'idle'), 'boo': (boo, 6, 1, False, None), 'toy_windup': (toy_windup, 4, 2, False, 'idle'), 'toy': (toy, 6, 1, False, 'toy_windup'),
           'blow_windup': (blow_windup, 4, 2, False, 'idle'), 'blow': (blow, 6, 1, False, 'blow_windup'), 'daze': (daze, 6, 2, True, None), 'death': (death, 8, 1, False, 'idle')}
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
