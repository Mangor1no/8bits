"""The animations of the Gloom Colossus, as poses of its skeleton: one set of poses drives all eight views.

Timed at 12 drawings a second: a build-up is drawn on twos, a blow on ones. Nothing about it is quick but the last bit of each blow: a foot hangs in the air, and then it is down. It never makes a sound.

Plan before drawing: `python3 -m handdrawn.colossus --plan` draws every action as its shapes and the paths they travel.
"""
import math

from .skeleton import STANCE, Pose

FPS = 12
# how far it has come in each drawing of a stride, and where its two feet are then (f, z): the one that swings, the one that stands. The game moves it by the same numbers (`go` in bosses.json)
GO = {'start': (0, 3, 9, 17, 24, 32, 36, 38), 'cross': (0, 5, 12, 20, 28, 34, 40, 44, 47, 48), 'stop': (2, 6, 9, 10)}
FIRST = ((-9, 3), (-7, 13), (4, 27), (18, 37), (29, 35), (26, 0), (22, 0), (20, 0))
NEXT = ((-28, 4), (-27, 14), (-14, 26), (4, 35), (20, 38), (30, 34), (28, 0), (24, 0), (21, 0), (20, 0))
WIDE = {1: 12.0, -1: -11.0}


def w(f, r, z):
    """A wrist, in the frame it stands in."""
    return f, r, z, 1


def idle(i):
    """All of it sways a little, for it stands on so many; and one after another they look out."""
    s = math.sin(math.tau * i / 8)
    return dict(tip=1.1 * s, tilt=1.6 * math.sin(math.tau * (i - 1.5) / 8), lift=(0, .6, 1, 1, .6, 0, -.4, -.4)[i], rise=(0, 0, .8, 1, 1, .4, 0, 0)[i], hang=(0, 0, .5, 1, 1, .6, 0, -.4)[i], look=1.5 * math.sin(math.tau * (i - 2) / 8), flow=i / 8,
                awake=(.38, .38, .46, .5, .46, .38, .3, .3)[i])


def _stride(side, i, feet, go, k0, body, lean, swing):
    """One long step. side: the foot that swings (1 its right); k0: where the other one stood as it began."""
    f, z = feet[i]
    hf, hz = body[i]
    s = swing[i]
    return dict(rf=(f if side > 0 else k0 - go[i], WIDE[1], z if side > 0 else 0), lf=(f if side < 0 else k0 - go[i], WIDE[-1], z if side < 0 else 0), at=(hf, -side * (4 if z else 1), hz), lean=lean[i], twist=side * 12 * s, look=-side * 5 * s, tilt=-side * (3 if z else 0),
                rh=(27 - side * 22 * s, 28, -23 + 3 * abs(s)), lh=(30 + side * 22 * s, -27, -22 + 3 * abs(s)))


START = lambda i: dict(_stride(1, i, FIRST, GO['start'], 10, ((-2, -1), (-4, 1), (-6, 2), (-5, 3), (-1, 4), (6, -6), (6, -10), (2, -4)), (28, 24, 19, 18, 22, 40, 43, 35), (0, .1, .3, .5, .7, 1, 1, .9)), flow=i / 8)
CROSS_B = ((2, -4), (0, 0), (-2, 2), (-4, 3), (-4, 3), (0, 4), (6, -6), (6, -10), (4, -6), (2, -4)), (35, 30, 23, 19, 18, 22, 40, 43, 38, 35), (-.9, -.7, -.3, 0, .3, .7, 1, 1, .95, .9)
CROSS_L = lambda i: dict(_stride(-1, i, NEXT, GO['cross'], 20, *CROSS_B), flow=i / 10)
CROSS_R = lambda i: dict(_stride(1, i, NEXT, GO['cross'], 20, *CROSS_B), flow=i / 10)


def stop(i):
    """The last foot comes after."""
    go = GO['stop'][i]
    return dict(rf=((-26, -17, -11, -9)[i], 12, (3, 6, 3, 0)[i]), lf=(20 - go, -11, 0), at=((1, 0, 0, 0)[i], 0, (-3, -1, 0, 0)[i]), lean=(34, 32, 30, 30)[i], twist=(-9, -5, -2, 0)[i], look=(4, 2, 1, 0)[i], rh=(27 + (17, 9, 3, 0)[i], 28, -24), lh=(30 - (17, 9, 2, 0)[i], -27, -22), flow=.2 * i)


# The Hand: it draws back, and flings its arm out; and out there the arm goes on, for one after another climbs along it (that is the game's: drawing by drawing they are too many ways)
REACH_UP = [dict(at=(-2, 0, -2), lean=24, twist=14, rh=w(-2, 34, 66), flow=.1), dict(at=(-6, 1, -4), lean=12, twist=30, look=-6, rh=w(-22, 40, 88), spread=1.3, flow=.24, awake=.6), dict(at=(-8, 1, -5), lean=8, twist=37, look=-9, rh=w(-28, 40, 102), spread=1.6, flow=.38, awake=.7),
            dict(at=(-8, 1, -5), lean=7, twist=38, look=-9, rh=w(-29, 40, 105), spread=1.6, flow=.5, awake=.7)]
OUT = dict(at=(6, -1, -7), lean=38, twist=-20, look=4, lh=(18, -32, -20), gone=('right hand',))
REACH = [dict(at=(2, 0, -2), lean=26, twist=4, rh=w(30, 46, 102), spread=1.4, flow=.6, awake=.7), dict(OUT, rh=w(82, 8, 83), flow=.7, awake=.8), dict(OUT, rh=w(82, 8, 80), lift=.6, flow=.85, awake=.8), dict(OUT, rh=w(82, 8, 79), at=(6, -1, -8), flow=0, awake=.8)]
BACK = [dict(at=(4, 0, -4), lean=36, twist=-10, rh=w(60, 18, 66), gone=('right hand',), flow=.15), dict(at=(2, 0, -2), lean=33, twist=-3, rh=w(36, 25, 54), gone=('right hand',), flow=.3), dict(at=(0, 0, 0), lean=30, twist=0, rh=w(28, 28, 50), spread=.7, flow=.45)]

# A Handful: as Millet's Sower does it: from its own hip, out in a wide swing
SOW_UP = [dict(at=(0, 0, -2), lean=34, twist=-10, rh=w(26, 6, 62), flow=.1), dict(at=(-2, -2, -5), lean=36, twist=-28, look=8, rh=w(14, -14, 62), spread=.6, lh=(16, -34, -18), flow=.24), dict(at=(-3, -2, -6), lean=36, twist=-33, look=10, rh=w(11, -18, 64), spread=.5, lh=(14, -34, -18), flow=.38)]
SOW = [dict(at=(2, 0, -3), lean=28, twist=-12, rh=w(42, -6, 76), spread=.8, lh=(8, -36, -16), rf=(-9, 12, 0), lf=(14, -11, 0), flow=.5), dict(at=(4, 1, -2), lean=22, twist=10, look=-4, rh=w(58, 26, 92), spread=1.7, lh=(2, -38, -12), lf=(14, -11, 0), flow=.6, awake=.7),
       dict(at=(4, 2, -2), lean=20, twist=30, look=-10, rh=w(36, 55, 101), spread=1.7, lh=(0, -38, -12), lf=(14, -11, 0), flow=.7, awake=.7), dict(at=(2, 2, -2), lean=22, twist=38, look=-12, rh=w(6, 61, 100), spread=1.4, lh=(4, -37, -14), lf=(12, -11, 0), flow=.8),
       dict(at=(0, 1, -1), lean=26, twist=22, look=-6, rh=w(4, 56, 76), lh=(16, -32, -18), flow=.95)]
SOW_BACK = [dict(at=(4, 1, -3), lean=24, twist=22, look=-6, rh=w(30, 56, 96), spread=.6, lh=(4, -37, -14), lf=(14, -11, 0), flow=.05), dict(at=(5, 0, -3), lean=26, twist=2, rh=w(58, 26, 88), spread=1.7, lh=(8, -36, -16), lf=(14, -11, 0), flow=.15, awake=.7),
            dict(at=(4, -1, -4), lean=30, twist=-22, look=8, rh=w(46, -8, 82), spread=1.8, lh=(12, -34, -18), lf=(14, -11, 0), flow=.25, awake=.7), dict(at=(2, -1, -4), lean=33, twist=-26, look=8, rh=w(22, -16, 72), lh=(18, -32, -20), flow=.4), dict(at=(0, 0, -1), lean=31, twist=-8, rh=w(26, 14, 56), flow=.55)]

# Like a Tower: it puts its feet together and stands up to its full height, stiff as a mast. It leans back first
MAST = dict(rf=(0, 8, 0), lf=(0, -8, 0), rh=(1, 25, -27), lh=(1, -25, -27), crane=2, spread=.6)
TOWER_UP = [dict(at=(-1, 0, -9), lean=38, rf=(-5, 10, 3), lf=(4, -9, 0), flow=.1), dict(MAST, at=(0, 0, -6), lean=22, crane=7, rh=(12, 26, -26), lh=(12, -26, -26), flow=.22), dict(MAST, lean=2, lift=4, rise=1, flow=.34, awake=.8), dict(MAST, lean=0, lift=2, tip=-4, flow=.46, awake=.8),
            dict(MAST, lean=-1, lift=2, tip=-7, flow=.58, awake=.8)]
TOWER = [dict(MAST, lean=0, tip=4, lift=1, flow=.7, awake=.9), dict(MAST, lean=1, tip=13, loose=1, crane=3, flow=.8, awake=.9), dict(MAST, lean=3, tip=25, loose=3, crane=4, rh=(4, 28, -24), lh=(4, -28, -24), flow=.9, awake=.9)]

# and when nobody holds its feet any more: it rows with its arms, as everybody does, and goes over backwards
TOPPLE = [dict(tip=-3, lean=20, at=(-2, 0, -2), rh=(30, 52, 12), lh=(34, -50, 8), spread=1.5, flow=.1, awake=.9), dict(tip=-8, lean=10, crane=6, rh=(-10, 57, 26), lh=(30, -53, 20), spread=1.5, loose=1, flow=.2, awake=1), dict(tip=-7, lean=14, crane=8, rh=(28, 54, 22), lh=(-9, -57, 28), spread=1.5, loose=1, flow=.3, awake=1),
          dict(tip=-15, lean=6, crane=5, rh=(38, 50, 22), lh=(34, -52, 26), rf=(-9, 12, 0), lf=(10, -11, 7), spread=1.5, loose=2.5, flow=.4, awake=1), dict(tip=-26, lean=2, crane=4, rh=(44, 46, 26), lh=(42, -48, 28), rf=(-9, 12, 0), lf=(12, -11, 12), spread=1.5, loose=4, flow=.5, awake=1)]


def totter(i):
    """There is hardly anybody left under one of its feet."""
    s, c = math.sin(math.tau * i / 6), math.cos(math.tau * i / 6)
    return dict(tip=2.4 * s, tilt=7 * c, at=(0, 2.5 * c, -1), lean=24 + 3 * s, look=-5 * c, rh=(14, 48 + 4 * c, 14 + 9 * c), lh=(16, -48 + 4 * c, 14 - 9 * c), spread=1.4, loose=.8, flow=i / 6, awake=.8)


def build(i):
    """They raise it from below, as the old towers of Catalonia are raised: the black sun first, then the shoulders, and the legs last. And then it bends down again, and looks for him."""
    sunk = (110, 102, 90, 74, 56, 37, 19, 5, 0, 0)[i]
    lean = (16, 14, 12, 10, 8, 6, 4, 4, 16, 28)[i]
    return dict(sunk=sunk, lean=lean, crane=2 + 8 * lean / 30, lift=(0, 0, 0, 0, 0, 0, 0, 2, 3, 1)[i], rise=(0, 0, 0, 0, 0, 0, 0, 1, 1, 0)[i], rf=(-3 - 6 * i / 9, 9 + 3 * i / 9, 0), lf=(3 + 7 * i / 9, -9 - 2 * i / 9, 0), rh=(2 + 25 * max(0, i - 7) / 2, 27, -26), lh=(2 + 29 * max(0, i - 7) / 2, -27, -25), flow=i / 10, awake=.7)


# Not a Sound: both arms out, and together
CLAP_UP = [dict(at=(-1, 0, -2), lean=22, rh=w(20, 44, 74), lh=w(22, -43, 74), flow=.1), dict(at=(-4, 0, -4), lean=10, crane=8, rh=w(4, 59, 94), lh=w(5, -58, 94), spread=1.4, flow=.24, awake=.7), dict(at=(-5, 0, -5), lean=6, crane=8, rh=w(-2, 61, 101), lh=w(-1, -60, 101), spread=1.4, flow=.38, awake=.8)]
BOTH = ('right hand', 'left hand')
CLAP = [dict(at=(-2, 0, -4), lean=16, rh=w(8, 72, 84), lh=w(9, -71, 84), gone=BOTH, flow=.5, awake=.8), dict(at=(-2, 0, -5), lean=17, rh=w(8, 72, 82), lh=w(9, -71, 83), gone=BOTH, flow=.65, awake=.8), dict(at=(6, 0, -8), lean=40, rh=w(62, 14, 70), lh=w(62, -14, 70), gone=BOTH, flow=.8, awake=1),
        dict(at=(6, 0, -7), lean=39, rh=w(62, 14, 71), lh=w(62, -14, 71), gone=BOTH, flow=.95, awake=1)]


def full(i):
    """Somebody is in it who doesn't want to be. It holds its chest with both arms."""
    k = (0, 1, .3, -1, .2, .6)[i]
    return dict(at=(0, 1.5 * k, -3 - abs(k)), lean=20 + 3 * k, tilt=5 * k, twist=6 * k, look=-3 * k, crane=9, rh=w(27, -3 + 2 * k, 92 + k), lh=w(29, 4 + 2 * k, 84 - k), spread=1.2, loose=(0, 2.4, .8, 2.4, .5, 1.6)[i], flow=i / 6, awake=1)


def death(i):
    """It stands up once more and looks at the sky. A bead of light on its ring; and then they let go, from the top down, one after another, and each of them is a light."""
    u = i / 15
    light = (-1, -1, -1, 136, 122, 104, 84, 64, 44, 26, 12, 4, 0, 0, 0, 0)[i]
    ash = (-1,) * 6 + (128, 112, 94, 76, 58, 42, 28, 16, 8, 3)
    return dict(lean=(28, 20, 12, 8, 6, 5, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4)[i], crane=(9, 7, 5, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4)[i], lift=(0, 1, 2, 2, 2, 2, 2, 1, 1, 0, 0, 0, 0, 0, 0, 0)[i], rh=(18 - 14 * min(1, u * 4), 30, -24), lh=(20 - 15 * min(1, u * 4), -30, -24), spread=1.2, flow=(i / 6) % 1,
                awake=.4 + .6 * min(1, u * 3), bead=(1, 1.2, 1.7, 2.4, 3, 3, 3, 0, 0, 0, 0, 0, 0, 0, 0, 0)[i], glow=(1, 1.1, 1.3, 1.6, 1.9, 2.1, 2.2, 0, 0, 0, 0, 0, 0, 0, 0, 0)[i], light=light, ash=ash[i], loose=(0, 0, 0, 0, 0, 0, 1, 2, 3, 3, 4, 4, 4, 5, 5, 5)[i], gone=('sun',) if i > 6 else ())


# name: (its poses, how many, how many twelfths of a second each is up, does it go round, what it is). In pairs of the same length: two of them fill a sheet
ACTIONS = {
    'idle': (idle, 8, 2, True, 'it stands, and sways'),
    'start': (START, 8, 1, False, 'the first stride, with its right foot'),
    'cross_l': (CROSS_L, 10, 1, False, 'and the left one comes over'),
    'cross_r': (CROSS_R, 10, 1, False, 'and the right one'),
    'sow': (SOW, 5, 1, False, 'and over the field with them'),
    'sow_back': (SOW_BACK, 5, 1, False, 'and back'),
    'tower_windup': (TOWER_UP, 5, 2, False, 'it stands up to its full height'),
    'topple': (TOPPLE, 5, 1, False, 'and over it goes'),
    'stop': (stop, 4, 1, False, 'it stands again'),
    'reach_windup': (REACH_UP, 4, 2, False, 'the hand: back'),
    'reach': (REACH, 4, 1, False, 'and out'),
    'clap': (CLAP, 4, 1, False, 'and together'),
    'back': (BACK, 3, 1, False, 'it takes its arm back'),
    'sow_windup': (SOW_UP, 3, 2, False, 'a handful of its own'),
    'tower': (TOWER, 3, 1, False, 'and falls'),
    'clap_windup': (CLAP_UP, 3, 2, False, 'both arms'),
    'totter': (totter, 6, 1, True, 'one foot has nobody under it'),
    'full': (full, 6, 1, True, 'somebody is in it'),
    'build': (build, 10, 1, False, 'they raise it from below'),
    'death': (death, 16, 1, False, 'they let go, and each is a light'),
}
_made = {}


def poses(action):
    """All the poses of an action, in order; each knows the ones that led to it."""
    if action not in _made:
        of, n, _, loop, _ = ACTIONS[action]
        rows = [Pose(**(of(i) if callable(of) else of[i])) for i in range(n)]
        for i, p in enumerate(rows):
            p.before = [rows[(i - k) % n] if loop else rows[max(0, i - k)] for k in range(1, 5)]
        _made[action] = rows
    return _made[action]


def rig():
    """For bosses.json: where its right foot, its left one, its right wrist, its left one and the black sun are in every drawing (f, r, z of each, in its own frame, in whole pixels), and how far each stride takes it."""
    out = {}
    for a in ACTIONS:
        row = []
        for p in poses(a):
            root = p.root()
            feet = [root(*(q or STANCE[side])) for side, q in ((1, p.rf), (-1, p.lf))]
            row += [round(c) for q in (*feet, p.arm(1)[2], p.arm(-1)[2], p.sun()) for c in q]
        out[a] = ' '.join(map(str, row))
    return {'rig': out, 'go': {k: list(v) for k, v in GO.items()}}
