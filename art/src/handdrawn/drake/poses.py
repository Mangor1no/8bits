"""The Magma Drake's animations, as poses of its skeleton: one set of poses drives all eight views.

Timed at 12 drawings a second: a build-up is drawn on twos, a strike on ones. In its coat it is far too heavy for everything it wants to do: it sinks into each step, its wings
whirr and nothing comes of it, it hangs in the air for as long as it takes to notice, and once on its back it can't get up. Out of its coat it is quick, its trunk bends from side
to side as a lizard's does, and it flies; now everything pushes it about: a wall, a stone, its own breath.

Plan before drawing: `python3 -m handdrawn.drake --plan` draws every action as its shapes and the paths they travel.
"""
import math

from .drawing import BARREL, MOUNTAIN
from .skeleton import FEET, TAIL, Pose, mix

FPS = 12
WALK_SPEED, TROT_SPEED = 32.0, 64.0                 # px a second: how fast a planted foot goes back under it, in its coat and out of it


def wave(i, n, late=0.0):
    return math.sin(math.tau * (i - late) / n)


def heavy(**kw):
    return {**dict(coat=1, flap=36, sweep=30, tilt=56), **kw}


def light(**kw):
    return {**dict(coat=0), **kw}


def gait(u, reach, lift, duty, wide=1.0):
    """A foreleg goes with the hind leg across from it. On the ground a foot goes back under it, then it swings through, high and out."""
    out = {}
    for (pair, side), (f, r, _, _) in FEET.items():
        p = (u + (0 if pair * side > 0 else .5) + (.06 if pair < 0 else 0)) % 1
        if p < duty:
            d, z, o, toe = reach * (.5 - p / duty), 0, 0, 0
        else:
            w = (p - duty) / (1 - duty)
            d, z, o, toe = reach * (w * w * (3 - 2 * w) - .5), lift * math.sin(math.pi * w), 2.4 * math.sin(math.pi * w), 26 * math.sin(math.pi * w) * (1 if w > .5 else -1)
        out[pair, side] = f + d, r * wide + side * o, z, toe
    return out


def feet(fore=(20, 21), hind=(-15, 23), z=(0, 0, 0, 0), toes=(0, 0), skew=0.0):
    """All four of them: how far on and how far out; z: right and left fore, right and left hind."""
    return {(1, 1): (fore[0] + skew, fore[1], z[0], toes[0]), (1, -1): (fore[0] - skew, -fore[1], z[1], toes[0]), (-1, 1): (hind[0] - skew, hind[1], z[2], toes[1]), (-1, -1): (hind[0] + skew, -hind[1], z[3], toes[1])}


def swayed(line, by, up=0.0):
    """That tail, its end so far to its right and so high up; the root hardly moves."""
    n = len(line)
    return [(f, r + by * ((i + 1) / n) ** 1.6, max(1, z + up * ((i + 1) / n) ** 1.6)) for i, (f, r, z) in enumerate(line)]


def breath(i, n, at=(27, 0, 34), big=1):
    """What comes out of its nose, up and away behind it."""
    out = []
    for k in range(2):
        u = (i / n + k * .5) % 1
        if .1 < u < .72:
            out.append((at[0] + 8 - 22 * u, at[1] + (5 if k else -5), at[2] + 24 * u, min(big, int(u * 3))))
    return out


# ---- in its coat
def idle(i):
    """It breathes like something that carries a mountain. Now and then its wings give a whirr, as if it had thought of something."""
    s, t = wave(i, 8), wave(i, 8, 1.4)
    w = (0, 0, 0, 0, 1, 2, 1, 0)[i]
    return heavy(at=(0, 0, (0, 0, 1, 1, 1, 0, 0, 0)[i]), swell=.5 + .5 * s, heat=.95 + .15 * t, neck=(0, 0, (0, 1, 1, 1, 0, 0, -1, -1)[i]), nod=3 + 2 * t, flap=30 + 4 * t, whirr=w, jaw=3 if i in (2, 3, 4) else 0,
                 tail=swayed(TAIL, 2 * wave(i, 8, 2), 1.5 + 1.5 * wave(i, 8, 2.6)), smoke=breath(i, 8, (56, 0, 37)))


def walk(i):
    """One foot after the other, and all of it sinks into each."""
    u = i / 8
    s = math.sin(math.tau * (u + .08))
    return heavy(feet=gait(u, WALK_SPEED * 8 / FPS * .64, 6, .64), at=(0, 2 * s, (0, -1, 0, 1)[i % 4]), bend=8 * math.cos(math.tau * u), roll=3 * s, look=-6 * math.cos(math.tau * u), nod=4 + (0, 4, 2, 0)[i % 4], swell=.4,
                 flap=30 + 8 * (-1) ** i, tail=swayed(TAIL, 7 * math.sin(math.tau * (u + .3)), 1.5), jaw=2)


# FLAP, FLAP, WHUMP: it thinks it can fly
FLAP = [
    heavy(at=(-2, 0, -5), pitch=-3, feet=feet((21, 23), (-13, 25)), nod=-14, neck=(-3, 0, 2), flap=74, sweep=6, eye='lit', swell=.8),
    heavy(at=(-3, 0, -7), pitch=-5, feet=feet((21, 24), (-13, 26)), nod=-20, neck=(-4, 0, 3), whirr=1, eye='mad', swell=1.2, heat=1.15, tail=swayed(TAIL, 0, 4)),
    heavy(at=(-3, 0, -8), pitch=-6, feet=feet((21, 24), (-13, 26)), nod=-24, neck=(-4, 0, 4), whirr=2, eye='mad', swell=1.4, heat=1.2, tail=swayed(TAIL, 0, 6), jaw=6)]
HOP = [heavy(at=(2, 0, 8), pitch=-15, feet=feet((24, 20), (-24, 22), (13, 13, 0, 0), (-20, 24)), nod=-20, neck=(2, 0, 3), whirr=1, eye='mad', swell=1, heat=1.2, tail=[(-29, 0, 12), (-38, 2, 7), (-47, 8, 5), (-50, 18, 5), (-45, 27, 5)], jaw=8)]
DROOP = ((-17, 0, -3), (-26, 1, -8), (-34, 3, -13), (-41, 5, -14), (-48, 6, -11))


def hang(i):
    """There it is, in the air. All four feet run; the wings do what they can."""
    u = i / 4
    c, s = math.cos(math.tau * u), math.sin(math.tau * u)
    f = {(1, 1): (21 + 7 * c, 17, -13 + 3 * s, -18), (1, -1): (21 - 7 * c, -17, -13 - 3 * s, -18), (-1, 1): (-15 - 7 * c, 19, -14 - 3 * s, -18), (-1, -1): (-15 + 7 * c, -19, -14 + 3 * s, -18)}
    return heavy(fly=1, at=(0, 0, 4 + s), pitch=-8 + 2 * s, feet=f, tail=[(a, b + 6 * c * ((k + 1) / 5) ** 1.6, z) for k, (a, b, z) in enumerate(DROOP)],
                 whirr=1 + i % 2, eye='wide', nod=-4, jaw=(6, 10, 6, 10)[i], heat=1.2, swell=.6)


PLUNGE = [heavy(fly=1, at=(1, 0, 6), pitch=8, feet={(1, 1): (30, 20, 5, 30), (1, -1): (30, -20, 5, 30), (-1, 1): (-24, 24, 7, 30), (-1, -1): (-24, -24, 7, 30)}, tail=[(-17, 0, 4), (-26, 1, 12), (-33, 2, 21), (-37, 4, 31), (-38, 5, 41)],
                flap=80, sweep=0, eye='wide', nod=14, jaw=22, heat=1.3, neck=(2, 0, 4))]
SPLAT = feet((31, 29), (-22, 32), toes=(10, 10))
WHUMP = [
    heavy(at=(2, 0, -8), pitch=4, feet=SPLAT, nod=16, neck=(5, 0, -11), eye='shut', flap=-12, sweep=4, tail=[(-29, 0, 8), (-40, 2, 6), (-49, 9, 6), (-51, 20, 6), (-46, 29, 6)], heat=1.5, jaw=8),
    heavy(at=(1, 0, -5), pitch=1, feet=feet((28, 27), (-19, 29)), nod=8, neck=(3, 0, -6), eye='dizzy', flap=60, sweep=10, tail=swayed(TAIL, 0, 9), heat=1.3, jaw=4),
    heavy(at=(0, 0, -3), feet=feet((23, 23), (-16, 25)), nod=6, neck=(1, 0, -3), eye='lit', flap=16, tail=swayed(TAIL, 3, 2), heat=1.1)]


def flat(i):
    """What came down on its back was too much: on its belly, all fours from it, and its wings twitch."""
    s = wave(i, 6)
    return heavy(at=(3, 0, -8 + (i in (1, 2, 3))), pitch=2, feet=feet((32, 30), (-24, 32), toes=(14, 16), skew=2), nod=6 + s, cock=5 * wave(i, 6, 1), neck=(8, 0, -13.5), eye='dizzy', flap=(-16, -10, 24, -8, -16, -18)[i], sweep=2,
                 tail=swayed([(-29, 0, 8), (-40, -2, 6), (-49, -9, 6), (-51, -20, 6), (-46, -29, 6)], -2 * s), heat=.7 + .12 * s, swell=.3 + .5 * s, jaw=9)


RISE = [
    heavy(at=(2, 0, -6), pitch=-4, feet=feet((28, 26), (-21, 28)), nod=2, neck=(3, 0, -6), eye='shut', flap=10, heat=.9, tail=swayed(TAIL, -9, 0)),
    heavy(at=(0, 0, -2), pitch=-5, feet=feet((23, 23), (-17, 25)), look=26, cock=14, nod=-2, neck=(0, 2, 1), eye='shut', flap=56, whirr=1, heat=1, tail=swayed(TAIL, -4, 2)),
    heavy(at=(0, 0, 0), feet=feet((20, 22), (-15, 24)), look=-20, cock=-10, nod=0, neck=(0, -2, 1), eye='mad', flap=40, whirr=2, heat=1.1, tail=swayed(TAIL, 3, 2))]

# LAVA: it breathes in; and once it blows, all that weight goes round with its head
INHALE = [
    heavy(at=(-1, 0, 0), swell=1.2, nod=-8, neck=(-3, 0, 2), jaw=16, eye='lit', heat=1.1, fire=.2, feet=feet((21, 22), (-15, 24))),
    heavy(at=(-3, 0, 1), swell=2, nod=-20, neck=(-7, 0, 5), jaw=26, eye='mad', heat=1.25, fire=.6, flap=60, feet=feet((21, 23), (-15, 25)), tail=swayed(TAIL, 0, 5)),
    heavy(at=(-4, 0, 1), swell=2.6, nod=-24, neck=(-9, 0, 6), jaw=4, eye='mad', heat=1.4, fire=1, flap=70, feet=feet((21, 23), (-15, 25)), tail=swayed(TAIL, 0, 7), sparks=[(38, 7, 40, 0), (40, -6, 44, 0)])]


def blow(i):
    s = (-1) ** i
    return heavy(at=(-3 + (i % 2), 0, -2), swell=1.4 - .3 * i, nod=6 + s, neck=(4 + (i % 2), 0, -4), jaw=38, eye='mad', heat=1.4, fire=1.15 + .1 * s, flap=62 + 12 * s, sweep=4, feet=feet((25, 25), (-17, 27)), tail=swayed(TAIL, 3 * s, 8))


def lowest(kw):
    """How far under it the ground is: the lowest place of its barrel and of the mountain on it."""
    p = Pose(**kw)
    b, zs = p.back(), []
    up, down, wide = BARREL[p.coat]
    zs += [b(0, wide * math.sin(a), (up if math.cos(a) > 0 else down) * math.cos(a))[2] for a in [math.tau * k / 16 for k in range(16)]]
    if p.coat:
        for f, r, top, thick, on, out in MOUNTAIN:
            g = b.turned((f, r, 3), pitch=on, roll=out)
            zs += [g(thick * .8 * math.cos(a), thick * .8 * math.sin(a), top - 4)[2] for a in [math.tau * k / 6 for k in range(6)]]
    return min(zs)


def lies(**kw):
    """Whatever way it lies, it lies on the ground."""
    f, r, z = kw.get('at', (0, 0, 0))
    kw['at'] = f, r, z - lowest(kw)
    return kw


def legs(i, n, wide=17, up=-24, much=8):
    """All four in the air, and they run (in its body's frame: up is down)."""
    out = {}
    for (pair, side), (f, *_) in FEET.items():
        u = math.tau * (i / n + (0 if pair * side > 0 else .5))
        out[pair, side] = f * .9 + much * math.cos(u), side * wide, up + 4 * math.sin(u), -24
    return out


OVER = [(-17, 0, 3), (-26, 1, 9), (-32, 3, 19), (-34, 6, 30), (-33, 9, 41)]
TOPPLE = [
    lies(**heavy(at=(-2, 0, 0), roll=34, pitch=-3, feet={(1, 1): (20, 22, 0, 0), (-1, 1): (-15, 24, 0, 0), (1, -1): (22, -16, 17, -10), (-1, -1): (-14, -17, 19, -10)}, look=-20, nod=-10, jaw=22, eye='wide', whirr=1, heat=1.3, fire=.5, tail=swayed(TAIL, -14, 12))),
    lies(**heavy(fly=1, roll=98, pitch=-4, feet=legs(0, 4, 21, -15), look=-14, jaw=18, eye='wide', whirr=2, heat=1.2, tail=[(-17, -2, 2), (-27, -6, 5), (-34, -13, 9), (-38, -22, 12), (-39, -32, 13)])),
    lies(**heavy(fly=1, roll=196, feet=legs(1, 4, 20, -22, 4), look=10, jaw=24, eye='shut', flap=10, heat=1.4, tail=[(-17, 0, 1), (-28, 0, 1), (-38, 0, 3), (-47, 1, 8), (-54, 2, 15)]))]


def back(i):
    """On its mountain, like a turtle on its shell: it rocks, and runs, and gets nowhere."""
    return lies(**heavy(fly=1, roll=180 + 9 * wave(i, 4), feet=legs(i, 4), look=9 * wave(i, 4, 1), nod=8 + 4 * wave(i, 4, 1.5), jaw=(6, 14, 8, 16)[i], eye='wide', flap=(20, -10, 20, -10)[i], heat=1.05 + .2 * wave(i, 4), swell=.6 + .4 * wave(i, 4),
                        tail=[(f, r + 5 * wave(i, 4, 1) * (k / 4) ** 1.5, z) for k, (f, r, z) in enumerate(OVER)]))


ROLL = [
    lies(**heavy(fly=1, roll=214, feet=legs(0, 4, 20, -20, 3), look=-14, jaw=6, eye='shut', heat=1, flap=0, tail=[(f, r - 6 * (k / 4) ** 1.4, z) for k, (f, r, z) in enumerate(OVER)])),
    lies(**heavy(fly=1, roll=108, feet=legs(2, 4, 21, -14, 6), look=16, eye='shut', whirr=1, heat=1.1, tail=[(-17, 2, 2), (-27, 6, 5), (-34, 13, 9), (-38, 22, 12), (-39, 32, 13)])),
    heavy(at=(0, 0, -4), roll=-9, feet=feet((24, 25), (-17, 27)), look=-10, cock=-10, nod=8, neck=(1, 0, -5), eye='dizzy', flap=64, heat=1.1, tail=swayed(TAIL, 8, 3))]

# THE CLUB: it turns its back on him, looks over its shoulder, and lets it fall
MAST = [(-27, 0, 26), (-31, -1, 38), (-31, -2, 50), (-27, -2, 61), (-19, -1, 69)]
WIND = [
    heavy(at=(2, 0, -2), pitch=5, bend=-6, look=-58, nod=0, neck=(-4, -8, 3), feet=feet((22, 23), (-14, 25)), eye='lit', tail=[(-29, 0, 20), (-37, 1, 27), (-44, 4, 34), (-49, 8, 42), (-50, 12, 51)]),
    heavy(at=(4, 0, -2), pitch=8, bend=-9, look=-74, nod=2, neck=(-6, -11, 4), feet=feet((23, 24), (-14, 26)), eye='mad', swell=.8, heat=1.15, tail=MAST),
    heavy(at=(5, 0, -3), pitch=9, bend=-10, look=-78, nod=2, neck=(-6, -12, 5), feet=feet((23, 24), (-14, 26)), eye='mad', swell=1.1, heat=1.25, tail=[(-26, 0, 27), (-28, -1, 39), (-26, -2, 51), (-19, -2, 61), (-10, -1, 67)], flap=66)]
SLAM = [(-29, 0, 21), (-40, 0, 19), (-50, 0, 14), (-59, 0, 9), (-66, 0, 6)]
CLUB = [
    heavy(at=(1, 0, 0), pitch=1, bend=-4, look=-58, neck=(-4, -8, 3), feet=feet((22, 23), (-14, 25)), eye='mad', heat=1.3, tail=[(-29, 0, 24), (-39, 0, 33), (-49, 0, 39), (-58, 0, 40), (-66, 0, 36)], swept=('tail',)),
    heavy(at=(-5, 0, -5), pitch=-8, look=-40, nod=-6, neck=(-2, -5, 5), feet=feet((18, 24), (-15, 27), (3, 3, 0, 0)), eye='shut', heat=1.5, tail=SLAM, swept=('tail',), flap=78),
    heavy(at=(-3, 0, -3), pitch=-3, look=-40, neck=(-2, -5, 3), feet=feet((20, 23), (-15, 26)), eye='mad', heat=1.2, tail=[(f, r, z + 2 * (k in (1, 2))) for k, (f, r, z) in enumerate(SLAM)], flap=20)]


def stuck(i):
    """And there it sits, in the rock. All four feet push."""
    s = wave(i, 4)
    f = {k: (v[0] + (5 * wave(i, 4, 1) if k[0] * k[1] > 0 else -5 * wave(i, 4, 1)), v[1], max(0, 3 * (s if k[0] * k[1] > 0 else -s)), v[3]) for k, v in feet((22, 24), (-18, 27)).items()}
    return heavy(at=(4 + 1.6 * s, 0, -4 + (i % 2)), pitch=5, roll=3 * s, feet=f, look=(-46, -30, 10, -10)[i], nod=(4, 10, 16, 12)[i], neck=(3, 0, -4), eye=('wide', 'shut', 'shut', 'shut')[i], jaw=(4, 0, 0, 4)[i], heat=1.1,
                 tail=[(-26, 0, 17), (-37, .8 * s, 16), (-48, 1.2 * s, 13), (-58, .6 * s, 8), (-66, 0, 2)], whirr=(1, 2, 1, 2)[i])


FREE = [
    heavy(at=(10, 0, -5), pitch=13, feet=feet((30, 25), (-9, 26), (0, 0, 6, 9)), nod=20, neck=(5, 0, -10), eye='wide', heat=1.2, flap=-10, tail=[(-28, 2, 30), (-33, 4, 42), (-34, 8, 54), (-29, 12, 63), (-21, 14, 66)], jaw=10),
    heavy(at=(5, 0, -3), pitch=4, feet=feet((25, 23), (-13, 25)), nod=8, neck=(2, 0, -4), eye='shut', flap=50, tail=[(-29, 2, 17), (-39, 5, 18), (-47, 12, 18), (-49, 22, 18), (-43, 30, 16)])]

# OUT OF ITS SKIN: all goes dark; then it cracks from inside; and then it is out
SHED = [
    heavy(at=(0, 0, -1), heat=0, eye='out', nod=8, neck=(0, 0, -3), flap=20),
    heavy(at=(0, 0, -1), heat=.35, crack=.25, eye='out', nod=8, neck=(0, 0, -3), flap=20),
    heavy(at=(0, 0, 0), heat=1.2, crack=.6, eye='out', nod=0, neck=(0, 0, 0), flap=34, swell=1),
    heavy(at=(0, 0, 2), heat=1.5, crack=1.1, eye='wide', nod=-14, neck=(0, 0, 4), flap=74, whirr=1, swell=2.4, feet=feet((22, 24), (-16, 26)), tail=swayed(TAIL, 0, 5)),
    light(at=(0, 0, 9), pitch=-16, nod=-24, jaw=34, eye='shut', whirr=1, heat=1.5, fire=.7, feet=feet((24, 24), (-15, 25), (18, 18, 0, 0), (-14, 0)), tail=[(-29, 0, 14), (-39, -3, 13), (-47, -10, 16), (-49, -20, 22), (-44, -28, 30)]),
    light(at=(0, 0, 2), pitch=-4, nod=-10, look=24, cock=8, jaw=6, eye='glad', whirr=2, heat=1.3, tail=swayed(TAIL, 6, 9))]


# ---- out of its coat
def idle2(i):
    """Quick breaths; it looks this way and that, and its wings can't keep still: they work now."""
    s, t = wave(i, 6), wave(i, 6, 1)
    return light(at=(0, 0, (0, 1, 1, 1, 0, 0)[i]), swell=.5 + .6 * s, heat=1 + .15 * t, bend=2 * t, look=8 * t, cock=4 * t, nod=2 * s, flap=(44, 58, 66, 50, 30, 34)[i], tail=swayed(TAIL, 8 * wave(i, 6, 1.6), 3 + 3 * t), smoke=breath(i, 6, (60, 0, 36), 0))


def walk2(i):
    """A trot: its trunk bends from side to side, and its tail runs after it."""
    u = i / 8
    c = math.cos(math.tau * u)
    return light(feet=gait(u, TROT_SPEED * 8 / FPS * .52 / .8, 7, .52), at=(0, 1.5 * math.sin(math.tau * u), (0, 1, 2, 1)[i % 4]), bend=15 * c, look=-13 * c, roll=2.4 * math.sin(math.tau * u), nod=2, flap=44 + 16 * (-1) ** i,
                 tail=[(-29, 0, 14), (-39, -9 * math.sin(math.tau * (u + .05)), 10), (-49, -11 * math.sin(math.tau * (u - .1)), 8), (-58, -11 * math.sin(math.tau * (u - .24)), 8), (-66, -13 * math.sin(math.tau * (u - .38)), 9)])


TUCK = {(1, 1): (15, 15, -11, -40), (1, -1): (15, -15, -11, -40), (-1, 1): (-19, 17, -12, -50), (-1, -1): (-19, -17, -12, -50)}
BEHIND = [(-17, 0, 0), (-27, 0, -2), (-37, 0, -3), (-47, 0, -2), (-57, 0, 1)]
UP = [
    light(at=(-3, 0, -5), pitch=-6, feet=feet((20, 23), (-12, 24)), nod=-14, flap=78, sweep=10, eye='mad', tail=swayed(TAIL, 0, 7), swell=1.2),
    light(at=(-4, 0, -6), pitch=-10, feet=feet((20, 23), (-12, 24)), nod=-18, whirr=1, eye='mad', tail=swayed(TAIL, 0, 11), swell=1.4),
    light(fly=1, at=(1, 0, 5), pitch=-24, feet={**TUCK, (-1, 1): (-27, 17, -13, -50), (-1, -1): (-27, -17, -13, -50)}, nod=-6, whirr=2, eye='glad', tail=[(-17, 0, -2), (-26, 1, -6), (-34, 3, -9), (-43, 4, -9), (-51, 4, -6)], jaw=8)]


def hover(i):
    """It flies! Its feet hang, its tail steers."""
    s, c = wave(i, 4), wave(i, 4, 1)
    return light(fly=1, at=(0, 0, 3 + 1.4 * s), pitch=-10 + 2 * s, roll=3 * c, feet={k: (f, r, z + 1.6 * (s if k[1] > 0 else -s), a) for k, (f, r, z, a) in TUCK.items()}, nod=2, look=6 * c, whirr=1 + i % 2, eye='mad', jaw=(4, 8, 4, 0)[i],
                 tail=[(-17, 0, -2), (-27, 4 * c, -5), (-37, 8 * c, -7), (-46, 5 * c - 6 * s, -6), (-54, -10 * s, -3)])


SWOOP = [
    light(fly=1, at=(3, 0, 0), pitch=9, feet={(1, 1): (32, 14, -7, 20), (1, -1): (32, -14, -7, 20), (-1, 1): (-30, 11, -4, -60), (-1, -1): (-30, -11, -4, -60)}, nod=-2, neck=(4, 0, -4), jaw=30, eye='mad', flap=46, sweep=60, tilt=30, tail=BEHIND, heat=1.3),
    light(fly=1, at=(4, 0, -1), pitch=7, feet={(1, 1): (34, 15, -8, 26), (1, -1): (34, -15, -8, 26), (-1, 1): (-31, 11, -3, -60), (-1, -1): (-31, -11, -3, -60)}, nod=0, neck=(5, 0, -5), jaw=36, eye='mad', flap=28, sweep=66, tilt=24, tail=[(f, 3 * wave(k, 4), z + 1) for k, (f, r, z) in enumerate(BEHIND)], heat=1.4)]
SKID = [
    light(at=(-4, 0, -2), pitch=-17, feet=feet((30, 23), (-6, 25), toes=(36, 20)), nod=2, neck=(-3, 0, 4), whirr=1, eye='shut', tail=[(-28, 0, 11), (-37, 0, 17), (-44, 0, 27), (-48, 0, 38), (-48, 0, 49)], heat=1.2),
    light(at=(2, 0, -4), pitch=6, feet=feet((26, 24), (-11, 25), toes=(12, 0)), nod=8, neck=(1, 0, -3), flap=70, eye='lit', tail=[(-28, 0, 20), (-37, 2, 27), (-44, 5, 31), (-51, 8, 30), (-56, 10, 26)]),
    light(at=(0, 0, 0), feet=feet((21, 22), (-14, 24)), nod=0, look=-14, flap=34, eye='lit', tail=swayed(TAIL, -5, 4))]

# PFFFFT: it fills itself up, and lets go; and it weighs next to nothing
PUFF = [
    light(at=(-1, 0, 1), swell=1.8, nod=-10, neck=(-3, 0, 2), jaw=22, eye='lit', fire=.3, heat=1.2, flap=56),
    light(at=(-2, 0, 3), swell=3.4, nod=-16, neck=(-6, 0, 4), jaw=14, eye='mad', fire=.7, heat=1.35, flap=66, feet=feet((21, 24), (-15, 26))),
    light(at=(-2, 0, 4), swell=5, nod=-18, neck=(-7, 0, 4), jaw=2, eye='wide', fire=1, heat=1.5, flap=74, whirr=1, feet=feet((21, 25), (-15, 27)), tail=swayed(TAIL, 0, 10))]


def jet(i):
    """Backwards! All that hangs on it flies after it."""
    s, c = wave(i, 4), wave(i, 4, 1)
    f = {(1, 1): (30, 17, -3 + 3 * s, 40), (1, -1): (30, -17, -3 - 3 * s, 40), (-1, 1): (-2, 23, -6 - 3 * c, 40), (-1, -1): (-2, -23, -6 + 3 * c, 40)}
    return light(fly=1, at=(-2, 0, 3 + s), pitch=6 + 2 * c, roll=7 * s, feet=f, neck=(5, 2 * c, 0), nod=-4, jaw=38, eye='wide', fire=1.2, heat=1.5, swell=3 - .8 * i, flap=42 + 18 * s, sweep=36, tilt=70,
                 tail=[(-16, 0, 3), (-23, 2 * c, 9), (-25, 5 * c, 18), (-19, 8 * c, 26), (-10, 9 * c, 30)])


STUNNED = [(-17, 0, -1), (-27, 3, -3), (-36, 9, -4), (-43, 17, -4), (-47, 26, -4)]
BONK = [
    light(fly=1, at=(4, 0, 6), pitch=-20, roll=12, feet={(1, 1): (27, 22, 5, 30), (1, -1): (29, -20, 1, 30), (-1, 1): (-6, 25, 0, 30), (-1, -1): (-4, -24, -5, 30)}, neck=(-9, 0, -2), nod=10, eye='shut', jaw=26, flap=80, sweep=-20,
          tail=[(-17, 0, 4), (-25, 3, 11), (-29, 8, 20), (-27, 14, 29), (-21, 18, 36)], sparks=[(26, 10, 40, 2), (30, -12, 34, 1), (20, -2, 48, 1)]),
    lies(**light(fly=1, at=(0, 0, 7), roll=104, pitch=-6, feet=legs(1, 4, 20, -10, 6), look=-20, eye='dizzy', jaw=14, whirr=1, tail=STUNNED)),
    lies(**light(fly=1, at=(0, 0, 1), roll=192, feet=legs(2, 4, 20, -14, 3), look=14, nod=-4, neck=(3, 0, -14), eye='dizzy', jaw=20, flap=-12, tail=[(f, r, z + 7) for f, r, z in STUNNED]))]


def dazed(i):
    """On its back. It has no idea what happened."""
    return lies(**light(fly=1, roll=180 + 5 * wave(i, 4), feet=legs(i, 4, 19, -16, 4), look=10 * wave(i, 4, 1), nod=-4, neck=(3, 0, -15), jaw=(8, 12, 8, 6)[i], eye='dizzy', flap=(-4, -14, 6, -14)[i], heat=.8, swell=.4 + .5 * wave(i, 4),
                        tail=[(f, r + 4 * wave(i, 4, 1) * (k / 4), z + 11) for k, (f, r, z) in enumerate(STUNNED)]))


FLIP = [
    lies(**light(fly=1, roll=106, feet=legs(3, 4, 21, -12, 6), look=18, eye='shut', whirr=1, tail=STUNNED)),
    light(at=(0, 0, -3), roll=-8, feet=feet((23, 24), (-16, 26)), look=-20, cock=-12, nod=6, eye='mad', flap=60, whirr=2, tail=swayed(TAIL, 6, 6))]

# the end: its fire goes out, and it lies down round itself like any lizard in the evening
CURL = [(-26, 8, 6), (-30, 20, 5), (-25, 31, 4), (-13, 37, 4), (0, 37, 4)]
DEATH = [
    light(at=(-5, 0, 4), pitch=-18, nod=-30, jaw=34, eye='shut', whirr=1, heat=1.6, feet=feet((24, 23), (-15, 25), (16, 14, 0, 0), (-10, 0)), tail=[(-29, 0, 12), (-39, -4, 12), (-47, -12, 15), (-49, -22, 21), (-43, -29, 28)], sparks=[(20, 12, 44, 2), (24, -10, 38, 1)]),
    light(fly=1, at=(-6, 0, 11), pitch=-26, nod=-20, jaw=24, eye='wide', whirr=2, heat=1.5, feet=TUCK, tail=[(-17, 0, -2), (-26, 0, -6), (-34, 0, -10), (-42, 0, -10), (-50, 0, -6)]),
    light(fly=1, at=(-6, 0, 12), pitch=-16, nod=-4, jaw=12, eye='wide', whirr=1, heat=1.2, feet={k: (f, r, z - 1, a) for k, (f, r, z, a) in TUCK.items()}, tail=[(-17, 0, -3), (-25, 1, -9), (-32, 2, -16), (-40, 3, -18), (-48, 3, -15)]),
    light(at=(-2, 0, -4), pitch=5, nod=14, jaw=6, eye='shut', heat=1, flap=70, feet=feet((27, 26), (-18, 28)), neck=(3, 0, -9), tail=[(-28, 0, 8), (-38, 2, 7), (-47, 8, 7), (-50, 18, 7), (-45, 27, 7)]),
    light(at=(-1, 0, -4.4), pitch=1, nod=2, jaw=0, eye='dizzy', heat=.8, flap=24, feet=feet((26, 25), (-17, 27)), neck=(1, 0, -5), tail=swayed(TAIL, 2, 0)),
    light(at=(0, 0, -4.8), pitch=1, bend=12, look=22, nod=4, eye='lit', heat=.6, flap=4, feet=feet((25, 23), (-17, 25)), neck=(2, 3, -9), tail=[(-28, 4, 9), (-35, 13, 6), (-35, 25, 5), (-26, 33, 5), (-14, 36, 5)]),
    light(at=(0, 0, -5), pitch=1, bend=22, look=36, nod=6, eye='shut', heat=.4, flap=-8, sweep=50, feet=feet((24, 20), (-17, 23)), neck=(1, 6, -13), tail=CURL),
    light(at=(0, 0, -5), pitch=1, bend=26, look=44, nod=6, eye='shut', heat=.2, flap=-14, sweep=56, feet=feet((23, 19), (-17, 22)), neck=(0, 8, -14), tail=CURL),
    light(at=(0, 0, -5), pitch=1, bend=26, look=44, nod=6, eye='shut', heat=.05, flap=-16, sweep=58, feet=feet((23, 19), (-17, 22)), neck=(0, 8, -14.4), tail=CURL)]

# action: (its poses, how many, drawings a twelfth of a second each (2: on twos), does it loop, what came before it)
ACTIONS = {'idle': (idle, 8, 2, True, None), 'walk': (walk, 8, 1, True, None), 'flap_windup': (FLAP.__getitem__, 3, 2, False, 'idle'), 'hop': (HOP.__getitem__, 1, 1, False, 'flap_windup'), 'hang': (hang, 4, 1, True, None),
           'plunge': (PLUNGE.__getitem__, 1, 1, False, 'hang'), 'whump': (WHUMP.__getitem__, 3, 1, False, 'plunge'), 'flat': (flat, 6, 2, True, None), 'rise': (RISE.__getitem__, 3, 2, False, 'flat'),
           'breath_windup': (INHALE.__getitem__, 3, 2, False, 'idle'), 'breath': (blow, 4, 1, True, None), 'topple': (TOPPLE.__getitem__, 3, 1, False, 'breath'), 'back': (back, 4, 1, True, None), 'roll': (ROLL.__getitem__, 3, 1, False, 'back'),
           'tail_windup': (WIND.__getitem__, 3, 2, False, 'idle'), 'tail': (CLUB.__getitem__, 3, 1, False, 'tail_windup'), 'stuck': (stuck, 4, 1, True, None), 'free': (FREE.__getitem__, 2, 1, False, 'stuck'), 'shed': (SHED.__getitem__, 6, 2, False, 'idle'),
           'idle2': (idle2, 6, 2, True, None), 'walk2': (walk2, 8, 1, True, None), 'takeoff': (UP.__getitem__, 3, 1, False, 'idle2'), 'hover': (hover, 4, 1, True, None), 'swoop': (SWOOP.__getitem__, 2, 1, True, None),
           'skid': (SKID.__getitem__, 3, 1, False, 'swoop'), 'puff': (PUFF.__getitem__, 3, 2, False, 'idle2'), 'jet': (jet, 4, 1, True, None), 'bonk': (BONK.__getitem__, 3, 1, False, None), 'dazed': (dazed, 4, 2, True, None),
           'flip': (FLIP.__getitem__, 2, 1, False, 'dazed'), 'death': (DEATH.__getitem__, 9, 1, False, 'idle2')}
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
