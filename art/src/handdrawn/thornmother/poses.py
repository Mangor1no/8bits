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


# the lash: one hand keeps hold of the light, the other goes back, and a cane grows out of its palm
DRAW_BACK = [
    dict(lean=(-2, -2), lift=1, twist=12, nod=-2, rh=(10, 27, 48), bristle=.3, eye='wide',
         whip=[(15, 33, 32), (12, 39, 16), (3, 45, 5), (-8, 50, 2)]),
    dict(lean=(-6, -1), lift=3, twist=28, nod=-6, rh=(-8, 31, 67), bristle=.6, eye='wide', reach=(.6, .35),
         whip=[(-8, 39, 52), (-15, 46, 31), (-26, 50, 12), (-38, 50, 3)]),
    dict(lean=(-9, 2), lift=5, twist=40, nod=-9, tip=6, rh=(-18, 26, 85), bristle=.85, eye='wide', reach=(.6, .35),
         whip=[(-27, 32, 86), (-39, 37, 68), (-48, 39, 43), (-48, 41, 20)]),
    dict(lean=(-11, 3), lift=6, twist=46, nod=-11, tip=8, rh=(-22, 24, 90), bristle=1, eye='wide', reach=(.6, .35),
         whip=[(-31, 29, 97), (-45, 33, 89), (-57, 36, 66), (-58, 39, 42)])]
CRACK = [
    dict(lean=(-1, 2), lift=6, twist=20, nod=-6, rh=(2, 21, 95), bristle=.9, gape=1, eye='wide', reach=(.8, .35),
         whip=[(-8, 25, 109), (-26, 29, 111), (-45, 31, 97), (-59, 33, 76)]),
    dict(lean=(15, -3), lift=1, twist=-14, nod=10, rh=(29, 9, 78), bristle=.6, gape=1, eye='wide', reach=(.4, .35),
         whip=[(26, 13, 100), (8, 18, 119), (-17, 22, 118), (-40, 25, 100)],
         sweeps=[([(-59, 33, 76), (-56, 31, 92), (-48, 28, 104), (-34, 25, 112)], 7, '34'), ([(2, 21, 95), (12, 17, 98), (22, 12, 92), (29, 9, 80)], 7, 'gh')]),
    dict(lean=(23, -5), lift=-3, twist=-25, nod=17, rh=(38, 8, 52), bristle=.3, gape=1, eye='wide', reach=(.1, .35),
         whip=[(48, 14, 68), (51, 19, 89), (39, 21, 106), (18, 22, 111)],
         sweeps=[([(-40, 25, 100), (-28, 24, 116), (-4, 23, 123), (16, 22, 117)], 9, '345')]),
    dict(lean=(28, -6), lift=-6, twist=-32, nod=22, rh=(40, 9, 38), bristle=.1, wilt=.2, gape=1, eye='wide', reach=(0, .35),
         whip=[(50, 17, 46), (62, 19, 40), (72, 12, 20), (76, 3, 2)],
         sweeps=[([(60, 22, 80), (69, 19, 62), (75, 13, 38), (77, 5, 10)], 10, '345')]),
    dict(lean=(20, -4), lift=-2, twist=-21, nod=12, rh=(34, 9, 45), bristle=.25, gape=.6, eye='wide', reach=(.2, .35),
         whip=[(45, 16, 52), (58, 18, 42), (65, 13, 23), (58, 6, 11)]),
    dict(lean=(8, -1), lift=0, twist=-7, nod=7, rh=(26, 4, 49), bristle=.1, reach=(.2, .35),
         whip=[(34, 12, 42), (41, 15, 27), (37, 14, 12), (28, 11, 5)])]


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
