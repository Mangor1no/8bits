"""The Thornmother's animations, as poses of her skeleton: one set of poses drives all five views.

Timed at 12 drawings a second: a build-up is drawn on twos, the strike itself on ones, with a smear where it goes too fast to
be seen. She winds up the other way first, swings past where she is going, and settles; her thorns follow her by themselves,
late (skeleton.Pose.past). Each strike lands on the drawing in its middle: the game hits there.

Plan before drawing: `python3 -m handdrawn.thornmother --plan` draws every action as its shapes and the paths they travel.
"""
import math

from .skeleton import Pose

TAU = 2 * math.pi
FPS = 12


def both(f, r, z):
    """Both hands at the same place, each on its own side."""
    return dict(rh=(f, r, z), lh=(f, -r, z))


def idle(i):
    """She rocks the last light in her arms as she would a child, from side to side, a breath to each side."""
    t = TAU * i / 8
    return dict(lean=(1.2 - 1.2 * math.cos(2 * t), 2.4 * math.sin(t)), lift=1.1 * math.cos(2 * t - .5), tip=9 * math.sin(t - .7),
                nod=7 + 5 * math.sin(2 * t - .4), flow=i / 8, glow=.46 + .12 * math.sin(t), heart=.95 + .14 * math.sin(2 * t),
                eye='shut' if i in (6, 7) else 'rest')


# the lash: one hand keeps hold of the light, the other lets go, and a whip grows out of its palm. It trails behind that hand all
# the way (its tip comes last: low behind her, over her head, and down before her in one drawing), always about as long. On the
# hit it lies stretched out and cracks; then the tip springs back up. seen: where a view shows it a little aside, or it would be
# before her face, behind her back or off the cell, or a loop seen end-on
DRAW_BACK = [
    dict(lean=(3, -2), lift=-3, twist=10, nod=6, rh=(10, 27, 46), bristle=.15, eye='wide',
         whip=[(14, 33, 33), (15, 38, 19), (9, 43, 8), (0, 46, 7)]),
    dict(lean=(-5, -1), lift=1, twist=28, nod=-4, rh=(-8, 31, 66), bristle=.45, eye='wide',
         whip=[(-13, 38, 51), (-17, 44, 33), (-23, 50, 15), (-31, 54, 3), (-41, 53, 3)],
         seen={'up-side': dict(rh=(-6, 33, 66), whip=[(-8, 42, 51), (-7, 49, 33), (-4, 58, 15), (-5, 66, 3), (-12, 71, 3)])}),
    dict(lean=(-9, 2), lift=5, twist=40, nod=-9, tip=6, rh=(-17, 27, 88), bristle=.8, eye='wide',
         whip=[(-25, 34, 91), (-34, 45, 80), (-39, 55, 61), (-40, 61, 42), (-35, 62, 27)],
         seen={'up-side': dict(rh=(-14, 34, 88), whip=[(-14, 47, 91), (-14, 61, 80), (-12, 72, 61), (-9, 78, 42), (-4, 75, 27)])}),
    dict(lean=(-12, 3), lift=7, twist=47, nod=-12, tip=8, rh=(-22, 24, 94), bristle=1, eye='wide',
         whip=[(-30, 31, 102), (-39, 42, 99), (-45, 54, 86), (-48, 61, 68), (-55, 65, 56)],
         seen={'up-side': dict(rh=(-18, 36, 94), whip=[(-19, 48, 102), (-20, 62, 99), (-17, 75, 86), (-15, 83, 68), (-18, 90, 56)])})]
PALM = .35, 1.1                                     # the hand under the light, turned up to it: seen from the front only (from the side: a beard)
CRACK = [
    dict(lean=(-6, 2), lift=9, twist=26, nod=-8, rh=(-10, 25, 100), bristle=1, gape=.6, eye='wide',
         whip=[(-20, 31, 111), (-33, 41, 112), (-44, 51, 104), (-52, 59, 91), (-59, 63, 82)],
         seen={'up-side': dict(rh=(-9, 28, 100), whip=[(-14, 40, 111), (-16, 58, 112), (-18, 72, 104), (-19, 84, 91), (-22, 91, 82)])}),
    dict(lean=(4, -1), lift=9, twist=2, nod=0, rh=(5, 24, 103), bristle=.9, gape=1, eye='wide',
         whip=[(8, 28, 119), (0, 35, 132), (-14, 43, 135), (-28, 51, 127), (-38, 58, 113)],
         seen={'up-side': dict(whip=[(5, 26, 118), (2, 38, 131), (-2, 54, 138), (-5, 67, 134), (-8, 76, 125)])}),
    dict(lean=(7, -3), lift=6, twist=-8, nod=4, rh=(38, 20, 78), bristle=.6, gape=1, eye='wide',
         whip=[(50, 25, 89), (57, 30, 104), (51, 36, 120), (35, 42, 128), (17, 45, 122)],
         sweeps=[([(-38, 58, 113), (-30, 56, 127), (-10, 50, 133), (17, 45, 122)], 7)],
         seen={'down': dict(rh=(31, 33, 77), whip=[(39, 40, 89), (44, 48, 104), (42, 56, 118), (32, 64, 125), (17, 69, 118)], sweeps=()),
               'down-side': dict(rh=(28, 33, 79), whip=[(33, 41, 92), (35, 49, 107), (28, 58, 120), (14, 66, 124), (0, 70, 116)], sweeps=()),
               'up-side': dict(whip=[(46, 24, 94), (47, 33, 110), (46, 48, 120), (38, 68, 120), (30, 79, 112)], sweeps=()),
               'up': dict(whip=[(40, 27, 91), (43, 34, 106), (40, 42, 121), (32, 52, 127), (17, 61, 119)], sweeps=())}),
    dict(lean=(20, -5), lift=-2, twist=-12, nod=12, rh=(48, 10, 47), sink=8, bristle=.3, gape=1, eye='wide',
         whip=[(61, 11, 55), (74, 10, 48), (82, 7, 31), (86, 4, 14), (87, 3, 5)], crack=(1, (87, 3, 5)),
         sweeps=[([(17, 45, 121), (52, 32, 130), (82, 14, 100), (93, 7, 50), (87, 3, 5)], 10)],
         seen={'down': dict(rh=(44, 8, 47), reach=PALM, whip=[(50, 9, 55), (57, 5, 48), (61, -6, 31), (63, -15, 14), (64, -17, 5)],
                            crack=(1, (64, -17, 5)), sweeps=[([(17, 69, 118), (30, 66, 75), (50, 38, 36), (64, -17, 5)], 10)]),
               'down-side': dict(reach=PALM), 'up-side': dict(sweeps=[([(33, 42, 131), (82, 22, 92), (93, 17, 48), (87, 3, 5)], 10)]),
               'up': dict(rh=(39, 24, 47), whip=[(46, 36, 55), (52, 45, 48), (56, 49, 31), (58, 49, 14), (58, 49, 5)], crack=(1, (58, 49, 5)),
                          sweeps=[([(17, 61, 119), (36, 76, 86), (50, 74, 41), (58, 49, 5)], 10)])}),
    dict(lean=(25, -6), lift=-6, twist=-9, nod=17, rh=(50, 8, 35), sink=11, bristle=.1, wilt=.2, gape=1, eye='wide',
         whip=[(60, 11, 24), (70, 10, 13), (79, 7, 12), (84, 3, 23), (82, -1, 36)], crack=(2, (87, 3, 5)),
         seen={'down': dict(rh=(45, 3, 35), reach=PALM, whip=[(50, 0, 24), (55, -5, 13), (60, -11, 12), (62, -15, 23), (61, -12, 36)],
                            crack=(2, (64, -17, 5))),
               'down-side': dict(reach=PALM),
               'up': dict(rh=(40, 24, 35), whip=[(45, 35, 24), (50, 42, 13), (54, 46, 12), (57, 46, 23), (56, 41, 36)], crack=(2, (58, 49, 5)))}),
    dict(lean=(11, -2), lift=-1, twist=-4, nod=8, rh=(28, 6, 48), sink=3, late=.6, bristle=.1,
         whip=[(35, 9, 37), (42, 11, 24), (50, 10, 12), (59, 7, 6)],
         seen={'down': dict(whip=[(35, 6, 37), (41, 5, 24), (45, 1, 12), (50, -5, 6)]),
               'up': dict(whip=[(32, 13, 37), (36, 21, 24), (40, 26, 12), (44, 30, 6)])})]


def lash_windup(i):
    return dict(flow=i / 8, glow=.6, **DRAW_BACK[i])


def lash(i):
    return dict(flow=.5 + i / 12, glow=.6, **CRACK[i])


# the slam: she gathers, draws herself up to her full height, and comes down on her own roots with both hands
OPEN = dict(splay=(1, 1), eye='wide')
RISE = [
    dict(OPEN, lean=(6, 0), lift=-4, nod=14, bristle=.15, reach=(-.2, -.2), **both(17, 21, 40)),
    dict(OPEN, lean=(-3, 0), lift=3, nod=-2, bristle=.55, reach=(.4, .4), **both(11, 27, 74)),
    dict(OPEN, lean=(-9, 0), lift=8, nod=-10, bristle=.95, **both(1, 17, 101)),
    dict(OPEN, lean=(-11, 0), lift=9, nod=-13, bristle=1.1, **both(-4, 15, 103))]
FALL = [
    dict(OPEN, lean=(-4, 0), lift=10, nod=-9, bristle=1.1, gape=1, **both(8, 14, 106)),
    dict(OPEN, lean=(16, 0), lift=3, nod=8, bristle=.7, gape=1, reach=(0, 0),
         sweeps=[([(14, s * 14, 105), (24, s * 14, 101), (33, s * 14, 90), (38, s * 14, 74)], 9, 'gh') for s in (-1, 1)], **both(38, 14, 68)),
    dict(OPEN, lean=(27, 0), lift=-9, nod=18, bristle=.3, gape=1, reach=(-.2, -.2),
         sweeps=[([(39, s * 15, 62), (45, s * 15, 52), (47, s * 16, 40), (46, s * 16, 26)], 8, 'gh') for s in (-1, 1)], **both(45, 16, 22)),
    dict(OPEN, lean=(31, 0), lift=-16, nod=26, bristle=0, wilt=.5, gape=1, reach=(-.3, -.3), **both(46, 18, 8)),
    dict(OPEN, lean=(26, 0), lift=-10, nod=20, bristle=.1, wilt=.4, gape=.6, reach=(-.3, -.3), **both(46, 18, 8)),
    dict(lean=(11, 0), lift=-3, nod=12, bristle=.05, wilt=.1, reach=(-.1, -.1), **both(33, 15, 32))]


def slam_windup(i):
    return dict(flow=i / 8, glow=.65, **RISE[i])


def slam(i):
    return dict(flow=.5 + i / 12, glow=.65, **FALL[i])


# her weeping: she hides her face, her shoulders shake; then it breaks out of her, all round
HIDE = [
    dict(lean=(3, 0), lift=-1, nod=10, wilt=.3, eye='shut', reach=(.7, .7), **both(14, 7, 64)),
    dict(lean=(8, 1), lift=-4, nod=18, wilt=.7, eye='shut', reach=(.9, .9), **both(19, 4.4, 62)),
    dict(lean=(10, -1.6), lift=-6, nod=22, wilt=.9, eye='shut', reach=(.9, .9), **both(21, 4.4, 59)),
    dict(lean=(11, 1.6), lift=-7, nod=24, wilt=1, eye='shut', reach=(.9, .9), **both(22, 4.4, 58))]


def _ring(out, high, big):
    """Fourteen tears thrown all round her, some faster than others."""
    res = []
    for k in range(14):
        a = TAU * (k + .5 * (k % 2) + .2) / 14
        fast = (.86, 1.06, .94)[k % 3]
        res.append(((out * fast * math.cos(a), out * fast * math.sin(a), max(2, high * (1.1, .9)[k % 2])), max(1, big - k % 2)))
    return res


WAIL = [
    dict(lean=(13, 0), lift=-9, nod=27, wilt=1.1, eye='shut', reach=(.9, .9), **both(24, 4.4, 55)),
    dict(lean=(1, 0), lift=3, nod=2, wilt=.2, eye='shut', gape=1, reach=(.8, .8), **both(16, 17, 80)),
    dict(OPEN, lean=(-9, 0), lift=9, nod=-12, bristle=.8, gape=1, reach=(.5, .5), drops=_ring(24, 88, 2),
         sweeps=[([(16, s * 17, 82), (14, s * 26, 94), (4, s * 32, 98)], 8, 'ghi') for s in (-1, 1)], **both(-5, 34, 91)),
    dict(OPEN, lean=(-12, 0), lift=11, nod=-17, bristle=1.2, gape=1, reach=(.5, .5), drops=_ring(42, 92, 3), **both(-20, 36, 92)),
    dict(OPEN, lean=(-10, 0), lift=9, nod=-15, bristle=1.1, gape=1, reach=(.4, .4), drops=_ring(58, 78, 3), **both(-18, 37, 87)),
    dict(OPEN, lean=(-8, 1.6), lift=7, nod=-12, bristle=1, gape=1, reach=(.4, .4), drops=_ring(68, 50, 3), **both(-14, 38, 82)),
    dict(lean=(-5, -1), lift=5, nod=-4, bristle=.6, gape=1, eye='shut', reach=(.3, .3), drops=_ring(74, 16, 2), **both(2, 34, 70)),
    dict(lean=(1, 0), lift=1, nod=8, bristle=.2, eye='shut', reach=(.3, .3), **both(15, 18, 53))]


def weep_windup(i):
    return dict(flow=i / 8, glow=.35, heart=.8, **HIDE[i])


def weep(i):
    return dict(flow=.5 + i / 12, glow=(.35, .5, .8, 1, 1, .9, .7, .6)[i], heart=(.8, 1, 1.2, 1.3, 1.3, 1.2, 1.1, 1)[i], **WAIL[i])


# her fall: the blow throws her back, she stands there a moment, then all the strength goes out of her at once. On the ground (the
# fifth drawing: the game shakes with it) her thorns lie round her, and the light in her has not gone out
SINK = [
    dict(OPEN, lean=(-12, 0), lift=4, nod=-14, bristle=.9, gape=1, reach=(.5, .5), **both(-10, 31, 80)),
    dict(OPEN, lean=(-15, 0), lift=7, nod=-19, bristle=1.1, gape=1, reach=(.5, .5), **both(-16, 28, 93)),
    dict(OPEN, lean=(-5, 0), lift=2, nod=-4, bristle=.3, wilt=.6, gape=1, reach=(.3, .3), **both(14, 22, 72)),
    dict(lean=(17, 0), lift=-8, nod=14, wilt=1.3, eye='shut', reach=(0, 0), splay=(.6, .6), **both(35, 17, 38)),
    dict(lean=(30, 0), lift=-22, nod=26, wilt=2.2, eye='shut', reach=(-.3, -.3), splay=(.8, .8), **both(45, 20, 7)),
    dict(lean=(27, 0), lift=-17, nod=22, wilt=1.9, eye='shut', reach=(-.3, -.3), splay=(.8, .8), **both(45, 20, 7)),
    dict(lean=(30, 0), lift=-23, nod=26, wilt=2.2, eye='shut', reach=(-.3, -.3), splay=(.5, .5), **both(45, 21, 6)),
    dict(lean=(30.4, 0), lift=-24, nod=26, wilt=2.3, eye='shut', reach=(-.3, -.3), splay=(.4, .4), **both(45, 21, 6))]


def death(i):
    return dict(flow=i / 16, glow=(.8, .7, .5, .3, .4, .5, .6, .7)[i], heart=(1.2, 1, .8, .7, .8, 1, 1.15, 1.3)[i], **SINK[i])


# {action: (its pose for each drawing, how many, how many twelfths of a second each is held, does it go round, after what)}
ACTIONS = {'idle': (idle, 8, 2, True, None),
           'lash_windup': (lash_windup, 4, 2, False, 'idle'), 'lash': (lash, 6, 1, False, 'lash_windup'),
           'slam_windup': (slam_windup, 4, 2, False, 'idle'), 'slam': (slam, 6, 1, False, 'slam_windup'),
           'weep_windup': (weep_windup, 4, 2, False, 'idle'), 'weep': (weep, 8, 1, False, 'weep_windup'),
           'death': (death, 8, 1, False, 'idle')}
_made = {}


def poses(action):
    """The action's poses, each knowing the ones before it."""
    if action not in _made:
        make, n, _, loop, after = ACTIONS[action]
        ps = [Pose(**make(i)) for i in range(n)]
        lead = [] if loop else poses(after)
        for i, p in enumerate(ps):
            p.before = [ps[(i - k) % n] for k in range(1, 5)] if loop else ([ps[i - k] for k in range(1, i + 1)] + lead[::-1])[:4]
        _made[action] = ps
    return _made[action]
