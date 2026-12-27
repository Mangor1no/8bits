"""Its animations, as poses of the skeleton: one set of poses drives all eight views.

Timed at 12 drawings a second: a build-up is drawn on twos, what follows on ones. It is ink: it never stands quite still, it runs down and wells up, and what it does goes through it like a wave. Its
pages come late, and stand on end when it is roused. It never touches its quill: it bids it, as a conductor does, up and then down. And it reads as children do, bent down, with its finger under the line.

Plan before drawing: `python3 -m handdrawn.codex --plan` draws every action as its shapes and the paths they travel.
"""
import math

from .skeleton import Pose

FPS = 12


def wave(i, n, late=0.0):
    return math.sin(math.tau * (i - late) / n)


def both(f, r, z):
    return dict(rh=(f, r, z), lh=(f, -r, z))


def idle(i):
    """It looks at him, and its eyes go along him, as along a line, and jump back."""
    n = 8
    s, l = wave(i, n), wave(i, n, 1)
    return dict(at=(0, .7 * l, .9 * s), breath=.5 + .5 * l, lean=14 + 1.8 * l, nod=13 - 2 * s, flow=i / n, scan=(-.9, -.5, 0, .5, .9, .9, .1, -.9)[i], rh=(13 + l, 27, 21 + 1.4 * wave(i, n, 2)), lh=(13 - l, -27, 21 + 1.4 * wave(i, n, 3)), sway=(0, .8 * wave(i, n, 2)))


def glide(i):
    """It runs along over the floor, its hem behind it."""
    n = 8
    s, l = wave(i, n), wave(i, n, 1.4)
    return dict(at=(4, .9 * s, 1.2 + 1.2 * wave(i, n / 2)), lean=25, nod=17, tilt=2.6 * s, twist=5 * s, flow=i / n, sway=(-7.5, 1.6 * wave(i, n, 2)), rh=(9 + 5 * s, 28, 24 + 1.6 * l), lh=(9 - 5 * s, -28, 24 - 1.6 * l), ruffle=.12, scan=.6 * s)


# it bids its quill: up, and down, and there
BID_UP = [dict(lean=20, twist=-6, at=(1, 0, -2), rh=(18, 24, 14), lh=(18, -24, 18), nod=15, flow=.1), dict(lean=8, twist=11, at=(-1, 1, 1), rh=(15, 33, 48), lh=(19, -25, 24), hands=('open', 'loose'), ways=((.1, .2, 1), None), nod=8, flow=.25, eye='mad'),
          dict(lean=-2, twist=20, at=(-3, 2, 3), rh=(3, 33, 80), lh=(20, -24, 29), hands=('point', 'loose'), ways=((-.2, .05, 1), None), elbows={1: (-.5, .9, -.3)}, nod=3, flow=.4, eye='mad', ruffle=.25),
          dict(lean=-5, twist=23, at=(-4, 2, 4), rh=(0, 32, 84), lh=(20, -23, 30), hands=('point', 'loose'), ways=((-.25, .05, 1), None), elbows={1: (-.5, .9, -.3)}, nod=1, flow=.55, eye='mad', ruffle=.4)]
BID = [dict(lean=9, twist=6, at=(0, 1, 2), rh=(24, 26, 76), lh=(12, -29, 28), hands=('point', 'loose'), ways=((.5, 0, .9), None), nod=6, swept=('right',), flow=.7, eye='mad', ruffle=.2),
       dict(lean=25, twist=-15, at=(5, 0, -2), rh=(42, 15, 47), lh=(-5, -34, 27), hands=('point', 'open'), ways=((1, -.05, -.05), None), nod=14, swept=('right',), flow=.85, eye='mad', ruffle=.05),
       dict(lean=29, twist=-19, at=(7, 0, -3.4), rh=(43, 12, 40), lh=(-8, -34, 25), hands=('point', 'open'), ways=((1, -.05, -.2), None), nod=17, flow=0, eye='mad'), dict(lean=21, twist=-13, at=(5, 0, -1.6), rh=(39, 15, 45), lh=(1, -33, 23), hands=('point', 'loose'), ways=((1, 0, 0), None), nod=12, flow=.15),
       dict(lean=19, twist=-11, at=(4, 0, -1), rh=(37, 16, 43), lh=(4, -32, 22), hands=('point', 'loose'), ways=((1, 0, -.05), None), nod=12, flow=.3)]


def write(i):
    """And it leads it along a line: slowly there, quickly back."""
    n = 6
    k = (-1, -.45, .1, .6, 1, 0)[i]
    back = i == 5
    return dict(at=(1, 2.4 * k, .5 + 1.5 * back), lean=12 - 5 * back, twist=13 * k, tilt=2 * k, look=9 * k, nod=9, rh=(33 - 3 * abs(k), 14 + 17 * k, 41 + 9 * back - 2 * abs(k)), lh=(24, -19 + 3 * k, 27 + 2 * wave(i, n)), hands=('point', 'open'), ways=((.9, .1 + .3 * k, -.15), (.6, .5, .5)), scan=k,
                swept=('right',) if back else (), flow=i / n, eye='look', sway=(0, 1.2 * wave(i, n, 1)))


# something has been written there! It must know what
READ_UP = [dict(lean=3, at=(-2, 0, 3.4), rh=(12, 31, 36), lh=(12, -31, 36), hands=('open', 'open'), spread=.8, nod=-6, flow=.1, eye='wide', ruffle=.8, breath=1), dict(lean=10, at=(0, 0, 1), rh=(15, 27, 32), lh=(15, -27, 32), hands=('open', 'open'), spread=.6, nod=14, cock=14, look=8, flow=.3, eye='wide', ruffle=.45),
           dict(lean=39, at=(3, 0, -4), rh=(30, 13, 17), lh=(4, -33, 32), hands=('point', 'open'), ways=((.6, 0, -.9), None), nod=36, flow=.5, eye='read', ruffle=.2, sway=(-2, 0))]


def read(i):
    """Bent right down, its finger under the line, along it goes, and its lips would move if it had any."""
    n = 6
    s, l = wave(i, n), wave(i, n, 1)
    return dict(lean=50 + 1.6 * s, at=(4, .5 * l, -7 + .8 * s), rh=(37, 5 + .8 * s, 7 + .8 * abs(l)), lh=(1, -34 + l, 34 + 1.6 * s), hands=('point', 'open'), ways=((.55, -.05, -1), (-.2, -1, .4)), elbows={-1: (-.8, .6, .3)}, nod=43 + 3 * s, cock=4 * l, scan=(-1, -.6, -.2, .2, .6, 1)[i], flow=i / n, eye='read',
                sway=(-8, 1.6 * l), ruffle=.22 + .12 * s)


# it has paid with its last page. Ink alone can't stand
MELT = [dict(lean=-9, at=(-2, 0, 4), **both(13, 34, 62), hands=('open', 'open'), ways=((.1, .2, 1), (.1, -.2, 1)), spread=.9, nod=-12, eye='wide', ruffle=1, flow=.1, breath=1), dict(lean=3, at=(0, 0, 0), sink=3, **both(20, 30, 44), hands=('open', 'open'), spread=.8, nod=16, eye='wide', gone=('pages',), flow=.25, thin=.25),
        dict(lean=17, sink=17, **both(24, 28, 22), hands=('loose', 'loose'), nod=32, eye='sad', gone=('pages',), flow=.45, thin=.5, pour=1.12), dict(lean=27, sink=36, **both(25, 31, 7), hands=('open', 'open'), nod=30, eye='shut', gone=('pages',), flow=.65, thin=.7, pour=1.3, flat=.35),
        dict(lean=20, sink=56, **both(20, 35, 1), hands=('flat', 'flat'), eye='shut', gone=('pages',), flow=.85, thin=.8, pour=1.62, flat=1, bed=(5, 0, 1.6))]


def pool(i):
    """There it lies, and doesn't know which way is up."""
    n = 6
    s, l = wave(i, n), wave(i, n, 1)
    return dict(sink=90, pour=1.42 + .04 * s, flat=1, bed=(3 + .6 * l, 1.2 * s, 2.8 + .7 * l), slope=-76 + 4 * s, look=9 * l, cock=4 * wave(i, n, 2), eye='dizzy', gone=('pages', 'arms'), flow=i / n, afloat=1)


# the pages come back: it draws itself up by them
RISE = [dict(sink=62, pour=1.36, flat=.92, bed=(4, 0, 5), eye='shut', gone=('pages',), **both(22, 27, 3), hands=('flat', 'flat'), flow=.1, thin=.4), dict(sink=40, pour=1.22, lean=30, flat=.3, bed=(10, 0, 22), **both(24, 27, 5), hands=('flat', 'flat'), nod=34, eye='shut', gone=('pages',), flow=.25, thin=.3),
        dict(sink=16, lean=16, **both(15, 31, 30), nod=22, eye='mad', ruffle=1, flow=.4, thin=.1, pour=1.08), dict(sink=-5, lean=-9, at=(-2, 0, 2), **both(6, 36, 70), hands=('open', 'open'), ways=((-.1, .35, 1), (-.1, -.35, 1)), spread=.9, nod=-5, eye='mad', ruffle=.9, flow=.6, breath=1),
        dict(lean=24, at=(1, 0, -2.4), **both(19, 31, 20), hands=('open', 'open'), nod=18, eye='mad', ruffle=.3, flow=.75), dict(lean=12, at=(0, 0, .8), **both(13, 28, 24), nod=11, flow=.9, ruffle=.08)]

# it takes hold of the page they stand on, to its left, and turns it
TURN_UP = [dict(lean=16, twist=-9, look=-26, at=(0, -1, 0), lh=(16, -34, 28), rh=(18, 18, 24), hands=('loose', 'open'), nod=12, flow=.1), dict(lean=18, twist=-25, tilt=-8, look=-16, at=(0, -4, -2), lh=(15, -45, 16), rh=(23, -7, 22), hands=('open', 'open'), nod=17, flow=.25, eye='mad'),
           dict(lean=25, twist=-31, tilt=-12, look=-10, at=(1, -5, -5), lh=(15, -46, 8), rh=(24, -19, 10), hands=('fist', 'fist'), nod=22, flow=.4, eye='mad', breath=-1), dict(lean=27, twist=-33, tilt=-13, look=-10, at=(1, -5.6, -6), lh=(15, -46, 6.6), rh=(24, -20, 8.6), hands=('fist', 'fist'), nod=24, flow=.55, eye='mad', breath=-1)]
TURN = [dict(lean=5, twist=-19, tilt=-4, at=(0, -3, 1), lh=(17, -37, 50), rh=(22, -13, 56), hands=('fist', 'fist'), nod=6, swept=('right', 'left'), flow=.7, eye='mad', ruffle=.2), dict(lean=-7, twist=0, at=(-2, 0, 4), lh=(8, -15, 86), rh=(8, 12, 88), hands=('open', 'open'), ways=((0, .3, 1), (0, .3, 1)), nod=0, swept=('right', 'left'), flow=.85, eye='mad', ruffle=.5),
        dict(lean=9, twist=20, tilt=7, at=(1, 3, 1), lh=(10, 21, 79), rh=(6, 41, 62), hands=('open', 'open'), ways=((.2, 1, .1), (.2, 1, .2)), nod=9, swept=('right', 'left'), flow=0, eye='mad', ruffle=.3), dict(lean=28, twist=30, tilt=13, at=(2, 5, -5.4), lh=(27, 18, 16), rh=(17, 46, 10), hands=('flat', 'flat'), ways=((.4, .6, -.5), (.2, .8, -.5)), nod=22, flow=.15, eye='mad', spread=.8),
        dict(lean=22, twist=21, tilt=8, at=(1, 3, -3), lh=(25, 8, 24), rh=(16, 42, 17), hands=('open', 'open'), nod=15, flow=.3), dict(lean=16, twist=9, tilt=3, at=(0, 1, -.6), lh=(18, -15, 23), rh=(14, 33, 20), nod=12, flow=.45)]

# a moth has come to his light. They eat books! It spreads its hands, and claps them shut over it
_WIDE = dict(hands=('open', 'open'), ways=((.35, .5, 1), (.35, -.5, 1)), spread=.9)
CLAP_UP = [dict(lean=17, at=(1, 0, 0), **both(20, 29, 33), hands=('open', 'open'), spread=.6, nod=19, cock=12, flow=.1, eye='wide', ruffle=.3), dict(_WIDE, lean=6, at=(-2, 0, 3), **both(22, 43, 50), nod=15, cock=5, flow=.25, eye='mad', ruffle=.6),
           dict(_WIDE, lean=-3, at=(-5, 0, 5), **both(17, 50, 62), nod=13, flow=.4, eye='mad', ruffle=.9, breath=1), dict(_WIDE, lean=-6, at=(-6, 0, 6), **both(14, 51, 67), nod=12, flow=.55, eye='mad', ruffle=1, breath=1.2)]
_SHUT = dict(hands=('open', 'open'), ways=((1, -.12, .1), (1, .12, .1)), spread=.15)
CLAP = [dict(lean=13, at=(1, 0, 2), **both(33, 34, 48), hands=('open', 'open'), ways=((.9, -.3, .5), (.9, .3, .5)), spread=.6, nod=17, swept=('right', 'left'), flow=.7, eye='mad', ruffle=.4),
        dict(_SHUT, lean=37, at=(6, 0, -5), **both(43, 3.6, 17), nod=29, sweep=((12, 48, 66), (38, 54, 26)), flow=.85, eye='shut', ruffle=0),
        dict(_SHUT, lean=41, at=(7, 0, -7), **both(43, 3.6, 12), nod=33, flow=0, eye='shut'),
        dict(lean=34, at=(5, 0, -4), **both(40, 8, 17), hands=('open', 'open'), ways=((1, .15, .3), (1, -.15, .3)), spread=.3, nod=38, flow=.15, eye='read', ruffle=.05),
        dict(lean=26, at=(3, 0, -2), **both(33, 15, 25), hands=('open', 'open'), ways=((.9, .5, .4), (.9, -.5, .4)), spread=.6, nod=33, cock=10, flow=.3, eye='wide', ruffle=.1),
        dict(lean=18, at=(1, 0, -.6), **both(20, 24, 22), hands=('loose', 'loose'), nod=18, cock=4, flow=.45)]

# it taps at the place with its finger, as one does in a book: there, and there, and there
JAB_UP = [dict(lean=17, twist=7, at=(-1, 0, 0), rh=(20, 27, 50), lh=(14, -28, 26), hands=('point', 'loose'), ways=((.5, 0, .4), None), nod=16, flow=.1, eye='mad'),
          dict(lean=3, twist=18, at=(-3, 1, 3), rh=(-4, 33, 84), lh=(18, -26, 28), hands=('point', 'loose'), ways=((.9, -.1, -.35), None), elbows={1: (-.6, .8, 0)}, nod=15, flow=.25, eye='mad', ruffle=.3)]
JAB = [dict(lean=33, twist=-10, at=(5, 0, -3), rh=(42, 12, 27), lh=(0, -33, 30), hands=('point', 'open'), ways=((.35, -.05, -1), None), nod=26, flow=.4, eye='mad', sweep=((6, 29, 80), (40, 25, 66)), smears=(1,)),
       dict(lean=38, twist=-14, at=(6, 0, -5), rh=(43, 10, 15), lh=(-4, -34, 30), hands=('point', 'open'), ways=((.25, -.05, -1), None), nod=31, flow=.55, eye='mad'),
       dict(lean=22, twist=3, at=(1, 0, 1), rh=(30, 20, 52), lh=(6, -32, 28), hands=('point', 'loose'), ways=((.6, -.05, -.8), None), nod=20, flow=.7, eye='mad', ruffle=.12)]
# and then the flat of its other hand comes down on the page
SLAP_UP = [dict(lean=22, twist=-8, at=(2, 0, -1), rh=(30, 20, 28), lh=(4, -36, 52), hands=('loose', 'open'), ways=(None, (-.1, -.25, 1)), spread=.7, nod=20, flow=.1, eye='mad', ruffle=.2),
           dict(lean=3, twist=-22, at=(-3, -1, 4), rh=(25, 23, 30), lh=(-3, -35, 81), hands=('loose', 'open'), ways=(None, (-.2, -.1, 1)), spread=1, elbows={-1: (-.5, .9, -.1)}, nod=12, flow=.25, eye='mad', ruffle=.6, breath=1),
           dict(lean=-2, twist=-26, at=(-5, -1, 5), rh=(25, 22, 32), lh=(-7, -34, 85), hands=('loose', 'open'), ways=(None, (-.3, -.1, 1)), spread=1, elbows={-1: (-.5, .9, -.1)}, nod=10, flow=.4, eye='mad', ruffle=.9, breath=1.2)]
# (end on it would be a spike: from in front one sees it lie there aslant)
_PALM = dict(down=dict(ways=(None, (.75, -.8, -.04)), lh=(40, -12, 5)))
SLAP = [dict(lean=30, twist=12, at=(4, 0, 0), rh=(6, 32, 28), lh=(41, -13, 36), hands=('loose', 'flat'), ways=(None, (1, .1, -.35)), spread=.9, nod=24, flow=.55, eye='mad', sweep=((-4, 34, 88), (34, 32, 76)), smears=(-1,)),
        dict(lean=45, twist=18, at=(8, 0, -8), rh=(-6, 33, 32), lh=(42, -7, 5), hands=('loose', 'flat'), ways=(None, (1, .12, -.05)), spread=1, nod=31, flow=.7, eye='shut', seen=_PALM),
        dict(lean=48, twist=20, at=(9, 0, -10), rh=(-7, 32, 36), lh=(43, -7, 3.6), hands=('open', 'flat'), ways=(None, (1, .12, -.03)), spread=1.1, nod=33, flow=.85, eye='mad', ruffle=.7, seen=_PALM),
        dict(lean=36, twist=13, at=(5, 0, -5), rh=(2, 32, 30), lh=(38, -11, 17), hands=('loose', 'open'), ways=(None, (.9, 0, -.6)), spread=.7, nod=25, flow=0, eye='mad', ruffle=.3),
        dict(lean=21, twist=4, at=(1, 0, -1), rh=(11, 28, 22), lh=(21, -23, 23), nod=16, flow=.15, ruffle=.08)]

# its last blow. It sinks into its ink, and holds up its head, so that the book at least stays dry
OFFER = dict(bed=(17, 0, 47), slope=-50)
HOLDS = dict(holds=True, hands=('open', 'open'), elbows={1: (-.3, 1, -.6), -1: (-.3, 1, -.6)}, spread=.6)
DEATH = [dict(lean=-13, twist=9, at=(-5, 0, 2), rh=(6, 37, 56), lh=(10, -35, 60), hands=('open', 'open'), spread=.9, nod=-16, eye='wide', ruffle=1, flow=.1, breath=1), dict(lean=-5, twist=4, at=(-4, 0, 0), rh=(12, 33, 42), lh=(14, -32, 44), hands=('open', 'open'), nod=-2, eye='shut', ruffle=.6, flow=.2),
         dict(lean=17, at=(-2, 0, -2), **both(17, 27, 22), nod=20, eye='shut', ruffle=.2, flow=.3), dict(lean=14, at=(-1, 0, -1), **both(24, 24, 45), hands=('open', 'open'), nod=15, eye='sad', flow=.4),
         dict(HOLDS, lean=15, sink=2, nod=15, eye='sad', flow=.5, thin=.1), dict(HOLDS, lean=17, sink=9, nod=4, eye='shut', flow=.6, thin=.2, flat=.3, bed=(24, 0, 61), slope=-20, ruffle=.3),
         dict(HOLDS, lean=18, sink=21, eye='shut', flow=.7, thin=.4, flat=1, bed=(23, 0, 58), slope=-34, ruffle=.7, pour=1.08), dict(HOLDS, lean=18, sink=36, eye='shut', flow=.8, thin=.6, flat=1, bed=(21, 0, 54), slope=-42, gone=('pages',), pour=1.2),
         dict(HOLDS, sink=56, eye='shut', flow=.9, thin=.7, flat=1, bed=(18, 0, 50), slope=-48, gone=('pages',), pour=1.28), dict(HOLDS, sink=90, eye='shut', flow=0, thin=.7, flat=1, bed=(17, 0, 44), slope=-50, gone=('pages',), pour=1.2),
         dict(HOLDS, sink=90, eye='look', flow=.12, thin=.7, flat=1, **OFFER, gone=('pages',), pour=1.1), dict(HOLDS, sink=90, eye='look', flow=.25, thin=.7, flat=1, **OFFER, gone=('pages',), pour=1.08),
         dict(HOLDS, sink=90, eye='sad', flow=.38, thin=.7, flat=1, **OFFER, gone=('pages',), pour=1.08), dict(HOLDS, sink=90, eye='blank', flow=.5, thin=.7, flat=1, **OFFER, gone=('pages',), pour=1.08)]


# the action: how it is made, its drawings, how long each is up (in twelfths of a second), whether it goes round, what it follows
ACTIONS = {'idle': (idle, 8, 2, True, None), 'glide': (glide, 8, 1, True, None), 'bid_windup': (BID_UP.__getitem__, 4, 2, False, 'idle'), 'bid': (BID.__getitem__, 5, 1, False, 'bid_windup'), 'write': (write, 6, 2, True, None),
           'read_windup': (READ_UP.__getitem__, 3, 2, False, 'idle'), 'read': (read, 6, 1, True, None), 'melt': (MELT.__getitem__, 5, 1, False, 'read'), 'pool': (pool, 6, 2, True, None), 'rise': (RISE.__getitem__, 6, 1, False, 'pool'),
           'turn_windup': (TURN_UP.__getitem__, 4, 2, False, 'idle'), 'turn': (TURN.__getitem__, 6, 1, False, 'turn_windup'), 'clap_windup': (CLAP_UP.__getitem__, 4, 2, False, 'idle'), 'clap': (CLAP.__getitem__, 6, 1, False, 'clap_windup'),
           'jab_windup': (JAB_UP.__getitem__, 2, 2, False, 'idle'), 'jab': (JAB.__getitem__, 3, 1, False, 'jab_windup'), 'slap_windup': (SLAP_UP.__getitem__, 3, 2, False, 'jab'), 'slap': (SLAP.__getitem__, 5, 1, False, 'slap_windup'), 'death': (DEATH.__getitem__, 14, 1, False, 'idle')}
_made = {}


def poses(action):
    """The action's poses, each knowing the ones before it."""
    if action not in _made:
        make, n, _, loop, after = ACTIONS[action]
        ps = [Pose(**make(i)) for i in range(n)]
        lead = [] if loop or not after else poses(after)
        for i, p in enumerate(ps):
            p.before = [ps[(i - k) % n] for k in range(1, 5)] if loop else ([ps[i - k] for k in range(1, i + 1)] + lead[::-1])[:4] or [p]
        _made[action] = ps
    return _made[action]
