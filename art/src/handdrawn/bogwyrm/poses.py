"""The Bog Wyrm's animations, as poses of its skeleton. 12 drawings a second: what waits or gathers is on twos, what strikes on ones.

It has one rule, and its poses keep it: wet, it is quick and heavy; dry, it is stiff. Every blow gathers the other way first, goes past where it was
going, and what hangs from it (gills, reeds, lily, drips) comes late by itself (Pose.past).
"""
import math

from .skeleton import NECK, Pose, mix

FPS = 12
TAU = math.tau

# ---- its neck, from under the ground up to its nape, in the shapes it goes through
REAR = [(2, 0, -13), (-3, 0, 4), (-12, 0, 21), (-19, 0, 39), (-16, 0, 57)]              # drawn back, high
OVER = [(0, 0, -13), (0, 0, 6), (4, 0, 27), (17, 0, 42), (35, 0, 41)]                   # flung out ahead, stretched
JAWS = [(0, 0, -13), (1, 0, 6), (8, 0, 25), (22, 0, 35), (38, 0, 27)]                   # jaws first into the floor
STUCK = [(0, 0, -13), (2, 0, 5), (10, 0, 22), (24, 0, 29), (39, 0, 18)]                 # up to its eyes in it
TUG = [(0, 0, -13), (-2, 0, 6), (4, 0, 27), (19, 0, 37), (36, 0, 23)]                   # it pulls
TALL = [(0, 0, -13), (0, 0, 4), (-2, 0, 21), (-3, 0, 38), (-2, 0, 54)]                  # straight up, as it comes and goes
LOW = [(1, 0, -13), (-4, 0, 3), (-9, 0, 17), (-5, 0, 31), (6, 0, 40)]                   # hunched
LIMP = [(0, 0, -13), (-4, 0, 3), (-8, 0, 18), (-1, 0, 31), (12, 0, 36)]                 # its head hangs
LAID = [(0, 0, -13), (3, 0, 3), (11, 0, 13), (22, 0, 15), (33, 0, 10)]                  # over the rim, its chin on the floor


def bent(a, b, t):
    return [mix(p, q, t) for p, q in zip(a, b)]


def gobs(*rows):
    return tuple(rows)


# ---- it waits. The breath is quick in, held, slow out
BREATH = 0, .55, 1, 1, .75, .45, .2, .05


def idle(i):
    b, s = BREATH[i], math.sin(TAU * i / 8)
    return dict(neck=bent(NECK, LOW, -.05 * b), breath=b, lift=1.6 * b, sway=2.0 * s, pitch=5 - 2.4 * b, cock=2.2 * math.sin(TAU * (i - 1) / 8), flow=i / 8, flare=.22 * b)


def dry(i):
    """The same, its coat dried pale: nothing drips any more."""
    return dict(idle(i), dry=1, crack=1, drip=0, eye='rest' if i in (4, 5) else 'glare')


# ---- head first: it rears back, strikes the floor where he stands, and is stuck in it to its eyes
def snap_windup(i):
    k = (.45, .85, 1.08, 1.0)[i]
    return dict(neck=bent(NECK, REAR, k), pitch=mix(5, -26, k), jaw=(6, 20, 40, 44)[i], flare=k, flow=.1 * i, eye='glare' if i < 2 else 'lit', lift=(0, 2, 4, 3)[i])


def snap(i):
    return [dict(neck=OVER, pitch=24, jaw=36, flare=-.5, flow=.2, eye='lit', fat=.92, smears=[(((2, 0, 76), (28, 0, 77), (54, 0, 60)), 13)]),
            dict(neck=JAWS, pitch=62, jaw=26, flare=-.8, flow=.3, eye='lit', drops=gobs((66, 10, 14, 3), (70, -6, 20, 2), (52, 22, 18, 2), (48, -24, 12, 3))),
            dict(neck=STUCK, pitch=72, jaw=5, flare=1.1, flow=.45, eye='shut', fat=1.08, drops=gobs((72, 14, 22, 2), (74, -12, 26, 2), (54, 30, 28, 2), (50, -30, 20, 2))),
            dict(neck=bent(STUCK, TUG, .3), pitch=69, jaw=4, flare=.4, flow=.6, eye='wide'),
            dict(neck=bent(STUCK, TUG, 1.0), pitch=62, jaw=3, flare=.1, flow=.8, eye='shut', rh=(18, 15, 1.6), lh=(18, -15, 1.6)),
            dict(neck=bent(STUCK, TUG, .1), pitch=71, jaw=4, flare=.7, flow=.0, eye='wide', fat=1.04),
            dict(neck=bent(NECK, REAR, .95), pitch=-16, jaw=22, flare=.9, flow=.2, eye='shut', lift=5, drops=gobs((30, 12, 40, 3), (38, -10, 30, 2), (24, 20, 56, 2), (34, 4, 52, 2))),
            dict(neck=bent(NECK, LOW, .5), pitch=14, jaw=4, flare=-.3, flow=.4)][i]


# ---- like a wet dog: from its head down to the ground, and it is dry
def shake_windup(i):
    k = (.5, 1.0, .92)[i]
    return dict(neck=bent(NECK, LOW, k), pitch=mix(5, 18, k), jaw=3, eye='shut', flare=-.5 * k, flow=.12 * i, fat=1 + .05 * k, sway=(-2, -5, -6)[i], cock=(-6, -14, -16)[i])


def shake(i):
    s = (1, -.2, -1, .2, 1, -.2, -1, .15)[i]
    far = (1, 1, 1.1, 1.1, 1, .9, .7, .4)[i]
    fly = [(k * 13 % 37 + 4, s * (24 + 9 * k % 17), 34 + 11 * k % 38, 2 + k % 3) for k in range(1, 7)] if i < 7 else ()
    return dict(neck=bent(NECK, LOW, .45), sway=15 * s * far, cock=34 * s * far, look=-20 * s * far, pitch=12, jaw=2, eye='shut', flare=1.2, flow=i / 4, late=1.2,
                fat=1.04 if i % 2 else 1, drops=tuple(fly), dry=(0, .1, .3, .5, .7, .9, 1, 1)[i], crack=1 if i > 4 else 0, drip=0)


# ---- down into its hole, snout last, and up out of it, jaws first
def dive(i):
    return [dict(neck=bent(NECK, TALL, .6), lift=7, pitch=-22, jaw=5, flare=.5, flow=.1),
            dict(neck=TALL, sunk=16, pitch=-54, jaw=4, flare=1.1, flow=.3, eye='rest', rh=(16, 14, 1.6), lh=(16, -14, 1.6)),
            dict(neck=TALL, sunk=40, pitch=-76, jaw=3, flare=1.5, flow=.5, gone=('right hand', 'left hand'), drops=gobs((24, 12, 16, 2), (-20, -14, 18, 2))),
            dict(neck=TALL, sunk=64, pitch=-84, jaw=2, flare=1.7, flow=.7, gone=('right hand', 'left hand'), drops=gobs((26, 8, 22, 3), (-22, 10, 20, 2), (4, -24, 24, 2))),
            dict(neck=TALL, sunk=80, pitch=-88, jaw=2, flare=1.8, flow=.9, gone=('right hand', 'left hand'), drops=gobs((18, -8, 26, 2), (-14, 14, 22, 2)))][i]


def rise(i):
    no = ('right hand', 'left hand')
    return [dict(neck=TALL, sunk=74, pitch=-88, jaw=10, flare=1.8, gone=no, drops=gobs((16, 10, 20, 2), (-16, -8, 18, 2), (6, -18, 24, 2))),
            dict(neck=TALL, sunk=30, pitch=-80, jaw=40, flare=1.6, flow=.2, gone=no, eye='lit', fat=.94, drops=gobs((28, 12, 36, 3), (-24, 14, 30, 3), (20, -22, 44, 2), (-18, -16, 48, 2))),
            dict(neck=TALL, lift=11, pitch=-56, jaw=54, flare=1.5, flow=.4, gone=no, eye='lit', fat=.96, drops=gobs((34, 18, 52, 2), (-28, 18, 44, 2), (26, -28, 60, 2), (-26, -20, 62, 3), (8, 30, 40, 2))),
            dict(neck=bent(TALL, REAR, .4), lift=5, pitch=-30, jaw=46, flare=1.2, flow=.55, eye='lit', rh=(24, 15, 8), lh=(24, -15, 8), drops=gobs((40, 20, 34, 2), (-34, 20, 30, 2), (32, -32, 42, 2))),
            dict(neck=bent(NECK, LOW, 1.0), pitch=20, jaw=16, flare=-.4, flow=.7, fat=1.05),
            dict(neck=bent(NECK, LOW, .35), pitch=9, jaw=6, flare=.2, flow=.9)][i]


# ---- it has him: head thrown back, down he goes, and his lantern shines through its neck
def gulp(i):
    return [dict(neck=TALL, sunk=26, pitch=-74, jaw=34, flare=1.3, flow=.1, eye='lit', gone=('right hand', 'left hand')),
            dict(neck=TALL, lift=8, pitch=-60, jaw=9, flare=1.2, flow=.3, eye='lit', bulge=(1.0, 4.6, .13), shine=.7, drops=gobs((30, 12, 60, 2), (-24, -12, 52, 2))),
            dict(neck=bent(TALL, REAR, .5), lift=5, pitch=-44, jaw=2, flare=.5, flow=.5, eye='shut', bulge=(.84, 6.6, .14), shine=1.0),
            dict(neck=bent(NECK, REAR, .3), pitch=-20, jaw=2, flare=-.2, flow=.65, eye='shut', bulge=(.68, 7.2, .15), shine=1.0, fat=1.03),
            dict(neck=bent(NECK, LOW, .7), pitch=14, jaw=2, flare=-.3, flow=.8, eye='rest', bulge=(.5, 7.4, .15), shine=1.0),
            dict(neck=bent(NECK, LOW, .3), pitch=4, jaw=3, flare=.2, flow=.95, eye='rest', bulge=(.54, 6.8, .15), shine=1.0)][i]


def chew(i):
    """He kicks about in there: his light jumps, and its neck with it."""
    kick = (0, 1, .4, 0, 0, -1, -.4, 0)[i]
    up = (0, .02, .05, .02, 0, -.03, -.05, -.02)[i]
    return dict(neck=bent(NECK, LOW, .25 + .1 * abs(kick)), sway=6 * kick, cock=-7 * kick, look=8 * kick, pitch=4 - 5 * abs(kick), jaw=2 + 5 * abs(kick), flow=i / 8, flare=.3 * abs(kick),
                eye='wide' if abs(kick) > .5 else 'rest', bulge=(.54 + up, 6.6 + 1.6 * abs(kick), .15), shine=1.0 + .2 * abs(kick), breath=.4)


def spit(i):
    return [dict(neck=bent(NECK, LOW, 1.15), pitch=22, jaw=1, eye='shut', bulge=(.62, 7.6, .15), shine=1.0, flare=-.5, flow=.1, fat=1.05),
            dict(neck=bent(NECK, REAR, .95), pitch=-26, jaw=3, eye='wide', bulge=(.9, 7, .14), shine=.9, flare=.6, flow=.3, lift=3),
            dict(neck=bent(OVER, NECK, .3), pitch=12, jaw=58, eye='lit', flare=-.7, flow=.5, fat=.94, drops=gobs((66, 6, 44, 3), (74, -8, 50, 2), (60, 14, 36, 2), (70, 2, 34, 2))),
            dict(neck=bent(OVER, LOW, .5), pitch=22, jaw=40, eye='lit', flare=.7, flow=.7, drops=gobs((78, 12, 26, 2), (66, -16, 22, 2))),
            dict(neck=bent(NECK, REAR, .25), pitch=-4, jaw=14, flare=.5, flow=.85),
            dict(neck=bent(NECK, LOW, .2), pitch=6, jaw=5, flare=0, flow=1)][i]


# ---- its coat breaks: slabs of it fly, and there she is, blue
def burst(i):
    return [dict(neck=bent(NECK, TALL, .7), lift=9, pitch=-30, jaw=38, eye='wide', flare=1.2, flow=.1, dry=1, crack=3, bare=1, drip=0),
            dict(neck=bent(NECK, REAR, .9), lift=4, pitch=-34, jaw=30, eye='shut', flare=1.0, flow=.3, dry=1, crack=2, bare=2, drip=0, sway=5, cock=12,
                 drops=gobs((26, 22, 48, 4), (-20, 24, 40, 3), (30, -20, 58, 3), (-24, -18, 62, 4), (36, 6, 30, 3))),
            dict(neck=bent(LIMP, REAR, .35), pitch=6, jaw=18, eye='shut', flare=-.3, flow=.5, dry=1, crack=2, bare=2, drip=0, sway=9, cock=16,
                 drops=gobs((36, 28, 22, 3), (-30, 30, 14, 3), (40, -28, 26, 3), (-32, -26, 30, 3))),
            dict(neck=LIMP, pitch=30, jaw=10, eye='dazed', flare=-.6, flow=.7, dry=1, crack=2, bare=2, drip=0, sway=5, cock=8)][i]


def daze(i):
    s, c = math.sin(TAU * i / 8), math.cos(TAU * i / 8)
    return dict(neck=bent(LIMP, LOW, .12 + .12 * c), sway=8 * s, cock=12 * math.sin(TAU * (i - 1) / 8), look=-8 * s, pitch=26 + 4 * c, jaw=9 + 3 * c, eye='dazed', flare=-.6, flow=i / 8,
                dry=1, crack=2, bare=2, drip=0)


# ---- what is left standing when it goes out of a coat that nobody broke: hollow, and it falls on him
def husk(i):
    return dict(neck=NECK, pitch=4, jaw=20, dry=1, crack=2, hollow=1, drip=0, tip=(0, -5, 12, 38, 66)[i], flare=0, gone=('right hand', 'left hand', 'pool', 'lip'))


# ---- the end: light in every crack, once more up, and down over the rim
def death(i):
    d = dict(dry=1, drip=0)
    return [dict(d, neck=bent(NECK, REAR, .8), pitch=-24, jaw=26, eye='shut', flare=1, flow=.1, crack=2, bare=1, cock=-10),
            dict(d, neck=bent(TALL, REAR, .3), lift=10, pitch=-52, jaw=50, eye='wide', flare=1.4, flow=.25, crack=3, bare=1),
            dict(d, neck=bent(TALL, REAR, .4), lift=8, pitch=-46, jaw=44, eye='shut', flare=1.0, flow=.4, crack=3, bare=2, sway=3, drops=gobs((26, 18, 50, 3), (-22, 20, 44, 3))),
            dict(d, neck=OVER, pitch=30, jaw=24, eye='shut', flare=-.4, flow=.55, crack=2, bare=2, fat=.95, drops=gobs((40, 26, 40, 3), (-24, 28, 30, 3), (30, -26, 54, 3))),
            dict(d, neck=LAID, pitch=12, jaw=10, eye='shut', flare=1.2, flow=.7, crack=2, bare=2, fat=1.08, drops=gobs((58, 26, 16, 3), (52, -26, 20, 3), (70, 10, 12, 2))),
            dict(d, neck=bent(LAID, OVER, .16), pitch=4, jaw=14, eye='shut', flare=.4, flow=.85, crack=2, bare=2),
            dict(d, neck=LAID, pitch=6, jaw=4, eye='shut', flare=-.4, flow=1, crack=2, bare=3, fat=1.03),
            dict(d, neck=LAID, pitch=5, jaw=3, eye='shut', flare=-.7, flow=1.1, crack=1, bare=3)][i]


ACTIONS = {'idle': (idle, 8, 2, True, None), 'dry': (dry, 8, 2, True, None), 'snap_windup': (snap_windup, 4, 2, False, ('idle', 0)), 'snap': (snap, 8, 1, False, ('snap_windup', 3)),
           'shake_windup': (shake_windup, 3, 2, False, ('idle', 0)), 'shake': (shake, 8, 1, False, ('shake_windup', 2)), 'dive': (dive, 5, 1, False, ('idle', 0)),
           'rise': (rise, 6, 1, False, None), 'gulp': (gulp, 6, 1, False, None), 'chew': (chew, 8, 1, True, None), 'spit': (spit, 6, 1, False, ('chew', 0)),
           'burst': (burst, 4, 1, False, ('dry', 0)), 'daze': (daze, 8, 2, True, None), 'husk': (husk, 5, 1, False, None), 'death': (death, 8, 1, False, ('daze', 0))}
_all = {}


def poses(action):
    if action not in _all:
        of, n, _, loop, start = ACTIONS[action]
        ps = [Pose(**of(i)) for i in range(n)]
        for i, p in enumerate(ps):
            if loop:
                p.before = tuple(ps[(i - k) % n] for k in range(1, 5))
            else:
                came = [ps[i - k] for k in range(1, i + 1)]
                if start:
                    q = poses(start[0])[start[1]]
                    came += [q, *q.before]
                p.before = tuple((came + [came[-1] if came else p] * 4)[:4])
        _all[action] = ps
    return _all[action]
