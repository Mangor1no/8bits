"""The Cinder Golem's animations, as poses of its skeleton: one set of poses drives all eight views.

Timed at 12 drawings a second: a build-up is drawn on twos, a strike on ones, with a smear where the hammer or the hand goes too fast to be seen. It weighs as much as a house:
it sinks into every step and into every blow, its head comes late, its smoke later still. Everything it does is a smith's work: it strikes, it draws a blank out of its fire, it
blows the bellows. It is funny where that goes wrong: with its head driven into its own shoulders, or coughing its own smoke.

Plan before drawing: `python3 -m handdrawn.golem --plan` draws every action as its shapes and the paths they travel.
"""
import math

from .skeleton import STANCE, Pose, clamp, mix

FPS = 12
WALK_SPEED = 46.0                                   # px a second: how fast a planted foot goes back under it


def wave(i, n, late=0.0):
    return math.sin(math.tau * (i - late) / n)


def stand(f=0.0, wide=0.0, r=0.0):
    """Both its feet, further apart, or further on."""
    a, b = STANCE[1], STANCE[-1]
    return dict(rf=(a[0] - f, a[1] + wide + r, 0, 0, a[4]), lf=(b[0] + f, b[1] - wide + r, 0, 0, b[4]))


def plume(i, n, big=2, high=.95):
    """What comes out of its chimney: puffs that rise, grow, and lean away behind it."""
    out = []
    for k in range(3):
        u = (i / n + k / 3) % 1
        if u < high:
            out.append((u, clamp(int(u * (big + .99) / high), 0, big)))
    return out


def idle(i):
    """A breath, like a stove's: the belly swells and the fire brightens; its fingers never lie still."""
    s, t = wave(i, 8), wave(i, 8, 1.4)
    return dict(at=(0, 0, (0, 0, 1, 1, 1, 0, 0, 0)[i]), rests=True, lean=5 - 1.2 * s, breath=.4 + .5 * s, fire=.9 + .3 * s, heat=.94 + .1 * t, nod=6 + 2 * t, tilt=.6 * t, grip=(.45, .4, .34, .3, .34, .6, .7, .55)[i],
                rh=None, lh=None, eye='lit', plume=plume(i, 8, 2))


def walk(i):
    """It throws its weight from one foot to the other. Its arms swing against its legs, as pendulums do."""
    reach, u = WALK_SPEED * 8 / FPS * .6, i / 8
    out = {}
    for side in (1, -1):
        p = (u + (0 if side > 0 else .5)) % 1
        if p < .6:
            d, z, toe = reach * (.5 - p / .6), 0, 10 * max(0, .12 - p) / .12
        else:
            w = (p - .6) / .4
            d, z, toe = reach * (w * w * (3 - 2 * w) - .5), 6 * math.sin(math.pi * w), 14 * math.sin(math.pi * w) * (1 if w > .5 else -1)
        out[side] = d + 1, side * 11, z, toe, side * 10
    s, c = math.sin(math.tau * u), math.cos(math.tau * u)                                      # c: its right foot is ahead
    b = (0, -2, 0, 1)[i % 4]
    side = -math.sin(math.tau * (u + .2))
    return dict(at=(0, -2 * side, b), rf=out[1], lf=out[-1], lean=8, tilt=-3 * side, twist=-7 * c, look=5 * c, nod=6 + (0, 3, 1, 0)[i % 4], rh=(6 - 10 * c, 34 + s, 16 + abs(c) * 1.5), lh=(9 + 11 * c, -33, 20 + abs(c) * 2),
                grip=.6, breath=.3, plume=plume(i, 8, 1, .8), eye='lit')


# KLANG: its hammer goes up behind its head, hangs there, and comes down with all of it
HIGH = dict(elbows={1: (-.2, .9, .3)})
KLANG_UP = [
    dict(stand(0, 2), at=(-1, 1, -2), lean=10, twist=8, rh=(-2, 38, 26), lh=(22, -26, 30), grip=.3, eye='mad'),
    dict(stand(1, 3), at=(-3, 2, 0), lean=-2, twist=16, tilt=3, rh=(-14, 34, 64), lh=(26, -22, 38), grip=.2, eye='mad', fire=1.2, **HIGH),
    dict(stand(1, 3), at=(-5, 2, 1), lean=-12, twist=20, tilt=4, nod=0, rh=(-12, 24, 87), lh=(28, -20, 40), grip=.1, eye='mad', jaw=.5, fire=1.4, breath=.8, **HIGH),
    dict(stand(1, 3), at=(-6, 2, 1), lean=-14, twist=21, tilt=4, nod=-2, rh=(-15, 22, 88), lh=(28, -19, 42), grip=.1, eye='mad', jaw=.7, fire=1.5, breath=1, **HIGH)]
KLANG = [
    dict(stand(2, 3), at=(4, 0, 0), lean=12, twist=2, rh=(30, 18, 72), lh=(12, -32, 34), grip=.4, eye='mad', jaw=.8, swept=('hammer',), **HIGH),
    dict(stand(4, 4), at=(9, 0, -7), lean=36, twist=-8, nod=14, rh=(45, 9, 15), strikes=(0, -90), lh=(-4, -36, 38), grip=.7, eye='mad', jaw=.3, squash=1, swept=('hammer',)),
    dict(stand(4, 4), at=(9, 0, -6), lean=34, twist=-8, nod=12, rh=(45, 9, 16), strikes=(0, -90), lh=(-4, -37, 36), grip=.7, eye='mad'),
    dict(stand(3, 3), at=(7, 0, -4), lean=27, twist=-5, nod=8, rh=(43, 11, 22), strikes=(0, -78), lh=(0, -36, 28), grip=.6, eye='mad'),
    dict(stand(2, 2), at=(4, 0, -2), lean=16, twist=0, rh=(30, 24, 21), lh=(5, -35, 22), grip=.5),
    dict(stand(0, 0), at=(1, 0, 0), lean=8, twist=2, rh=(13, 32, 16), lh=(8, -33, 20))]

# at the anvil: one blow, and the hammer comes back up of itself
BAR = dict(lh=(24, -17, 28), palm=0, grip=1.0)
FORGE = [
    dict(stand(1, 2), **BAR, at=(0, 0, 0), lean=6, twist=8, rh=(14, 34, 50), eye='lit', nod=16),
    dict(stand(1, 2), **BAR, at=(-2, 0, 1), lean=-4, twist=16, tilt=2, rh=(-8, 28, 80), eye='lit', nod=14, fire=1.2, elbows=HIGH["elbows"]),
    dict(stand(1, 2), **BAR, at=(-3, 0, 1), lean=-9, twist=19, tilt=3, rh=(-12, 24, 87), eye='mad', nod=12, fire=1.3, elbows=HIGH["elbows"]),
    dict(stand(1, 2), **BAR, at=(2, 0, 0), lean=8, twist=4, rh=(26, 17, 72), eye='mad', nod=14, swept=('hammer',), elbows=HIGH["elbows"]),
    dict(stand(1, 2), **BAR, at=(4, 0, -4), lean=20, twist=-6, nod=20, rh=(36, 3, 34), strikes=(0, -90), eye='mad', swept=('hammer',)),
    dict(stand(1, 2), **BAR, at=(4, 0, -3), lean=18, twist=-4, nod=18, rh=(35, 4, 39), strikes=(0, -84), eye='lit'),
    dict(stand(1, 2), **BAR, at=(3, 0, -2), lean=16, twist=-4, nod=18, rh=(35, 4, 34), strikes=(0, -90), eye='lit'),
    dict(stand(1, 2), **BAR, at=(1, 0, -1), lean=11, twist=2, nod=18, rh=(26, 20, 42), strikes=(0, -60), eye='lit')]

# a sword: out of its own fire, half-made, and at him with it
DRAW = [
    dict(stand(0, 1), at=(1, 0, -1), lean=13, twist=10, nod=22, lh=(25, -10, 32), palm=0, elbows={-1: (.1, .9, .2)}, grip=.3, door=1, fire=1.5),
    dict(stand(0, 1), at=(0, 0, -1), lean=11, twist=8, nod=20, lh=(29, -12, 36), palm=0, elbows={-1: (.1, .9, .2)}, grip=1, door=1, fire=1.8, held=[('sword', 16, -12)], sparks=[(34, -4, 34, 0), (38, 2, 30, 0)]),
    dict(stand(1, 2), at=(-1, 0, 0), lean=2, twist=-8, nod=4, lh=(17, -36, 48), palm=0, grip=1, door=.5, fire=1.3, held=[('sword', -34, 62)], eye='mad')]
THROW = [
    dict(stand(-3, 2), at=(-4, 0, 0), lean=-8, twist=-24, tilt=-3, look=18, nod=2, lh=(-12, -37, 66), palm=0, elbows={-1: (-.4, .8, .1)}, grip=1, held=[('sword', -128, 40)], rh=(18, 32, 26), eye='mad', jaw=.4),
    dict(stand(2, 2), at=(5, 0, -1), lean=15, twist=22, look=-14, lh=(39, -20, 50), palm=0, grip=.2, rh=(-8, 34, 24), eye='mad', jaw=.8, swept=('hand',)),
    dict(stand(3, 2), at=(7, 0, -2), lean=23, twist=30, look=-20, lh=(35, 1, 32), palm=0, grip=.1, rh=(-14, 34, 26), eye='mad', jaw=.4),
    dict(stand(2, 1), at=(4, 0, -1), lean=14, twist=16, look=-10, lh=(26, -13, 26), palm=0, grip=.3, rh=(-4, 35, 19), eye='lit'),
    dict(stand(0, 0), at=(1, 0, 0), lean=7, twist=4, lh=(14, -29, 21), palm=0, rh=(4, 34, 16), eye='lit')]

# the anvil: down to it, up with it, and out of the picture
LIFT = [
    dict(stand(-4, 4), at=(-2, 0, -7), lean=40, nod=10, rh=(27, 18, 13), strikes=(0, 88), lh=(28, -16, 9), palm=0, grip=.5, held=[('anvil', 33, 0, 0, 0)], eye='lit'),
    dict(stand(-4, 4), at=(-3, 0, -8), lean=36, nod=6, rh=(26, 18, 15), strikes=(0, 88), lh=(27, -16, 11), palm=0, grip=.6, held=[('anvil', 32, 0, 2, 0)], eye='shut', jaw=.6, heat=1.3, fire=1.4),
    dict(stand(-2, 4), at=(-3, 0, -3), lean=10, nod=4, rh=(27, 18, 33), strikes=(0, 88), lh=(28, -17, 30), palm=0, grip=.5, held=[('anvil', 30, 0, 21, -4)], eye='shut', jaw=.9, heat=1.4, fire=1.6, breath=1, plume=[(.2, 1)]),
    dict(stand(-2, 4), at=(-2, 0, 0), lean=-9, nod=-8, rh=(6, 19, 72), strikes=(0, 88), lh=(7, -18, 82), palm=0, elbows={1: (-.3, .9, 0), -1: (-.3, .9, 0)}, grip=.2, held=[('anvil', 5, 0, 87, -8)], eye='mad', jaw=.5, heat=1.3, fire=1.4, plume=[(.55, 2), (.1, 1)]),
    dict(stand(-2, 4), at=(-3, 1, -1), lean=-10, tilt=2, nod=-8, rh=(5, 20, 71), strikes=(0, 88), lh=(6, -17, 81), palm=0, elbows={1: (-.3, .9, 0), -1: (-.3, .9, 0)}, grip=.2, held=[('anvil', 4, 1, 86, -9)], eye='mad', jaw=.5, heat=1.2, fire=1.3, plume=[(.9, 3), (.5, 2), (.06, 1)])]
UPWARD = {1: (-.4, .8, 0), -1: (-.4, .8, 0)}
HURL = [
    dict(stand(-2, 5), at=(-2, 0, -7), lean=2, nod=-4, rh=(10, 19, 62), strikes=(0, 88), lh=(11, -18, 72), palm=0, elbows=UPWARD, grip=.2, held=[('anvil', 9, 0, 77, -6)], eye='mad', jaw=.3, breath=1),
    dict(stand(-2, 4), at=(1, 0, 4), lean=-8, nod=-22, rh=(8, 18, 91), strikes=(0, 88), lh=(9, -18, 91), palm=60, elbows=UPWARD, grip=0, eye='mad', jaw=1, fire=1.6, swept=('hammer',)),
    dict(stand(-1, 3), at=(0, 0, 2), lean=-10, nod=-26, rh=(4, 26, 86), lh=(6, -25, 88), palm=70, elbows=UPWARD, grip=0, eye='wide', jaw=.6),
    dict(stand(0, 1), at=(0, 0, 0), lean=-3, nod=-20, rh=(8, 38, 48), lh=(12, -36, 52), palm=50, grip=.2, eye='wide', jaw=.2)]

# the bellows: in it goes, till its bands creak; and out, through the open door
OUT = {1: (-.7, .6, .1), -1: (-.7, .6, .1)}
BREATHE = [
    dict(stand(0, 2), at=(-1, 0, 0), lean=0, nod=-2, breath=.7, jaw=.6, fire=.8, rh=(0, 37, 20), lh=(2, -36, 26), grip=.3, elbows=OUT, eye='lit'),
    dict(stand(1, 4), at=(-3, 0, 1), lean=-6, nod=-8, breath=1.5, jaw=1, fire=.6, rh=(-6, 39, 26), lh=(-4, -38, 32), grip=.6, elbows=OUT, eye='shut'),
    dict(stand(1, 4), at=(-4, 0, 2), lean=-10, nod=-12, breath=2.2, jaw=1, fire=1.2, heat=1.2, rh=(-9, 39, 30), lh=(-7, -38, 36), grip=.9, elbows=OUT, eye='shut'),
    dict(stand(2, 5), at=(-5, 0, 1), lean=-11, nod=-6, breath=2.6, jaw=0, door=1, fire=2, heat=1.4, rh=(-10, 39, 30), lh=(-8, -38, 35), grip=1, elbows=OUT, eye='mad', sparks=[(26, -8, 40, 0), (28, 6, 46, 1), (24, 10, 34, 0)])]
BLOW = [
    dict(stand(3, 5), at=(4, 0, -2), lean=7, nod=12, breath=1.4, door=1, fire=2, heat=1.4, rh=(-12, 38, 28), lh=(-9, -37, 32), grip=1, elbows=OUT, eye='mad'),
    dict(stand(3, 5), at=(6, 0, -3), lean=13, nod=14, breath=.6, door=1, fire=2, heat=1.3, rh=(-14, 37, 28), lh=(-11, -36, 32), grip=1, elbows=OUT, eye='mad'),
    dict(stand(3, 5), at=(5, 0, -3), lean=12, nod=13, breath=.1, door=1, fire=1.8, heat=1.2, rh=(-13, 38, 27), lh=(-10, -37, 31), grip=1, elbows=OUT, eye='mad'),
    dict(stand(2, 3), at=(3, 0, -2), lean=11, nod=12, breath=-.7, door=.4, fire=.6, heat=.7, rh=(-2, 36, 20), lh=(2, -35, 24), grip=.5, eye='shut', smoke=[(26, 2, 32, 1), (30, -6, 40, 1)])]
CHOKE = [
    dict(stand(1, 5), at=(-6, 0, 1), lean=-14, nod=-14, breath=3, door=0, fire=2, heat=1.6, rh=(12, 38, 54), lh=(14, -37, 58), grip=0, eye='wide', jaw=0, sparks=[(24, 0, 34, 1), (26, 8, 30, 0), (22, -9, 40, 0)]),
    dict(stand(1, 5), at=(-7, 0, 0), lean=-10, nod=-4, breath=3.2, fire=1.2, heat=1.6, rh=(16, 30, 58), lh=(20, -14, 58), grip=.3, eye='wide', jaw=.2, smoke=[(8, 14, 78, 1), (12, -12, 80, 1)], plume=[(.2, 2)]),
    dict(stand(1, 5), at=(-3, 0, -3), lean=20, nod=22, breath=.4, fire=.5, heat=1.1, rh=(8, 36, 22), lh=(22, -8, 48), grip=.6, eye='shut', jaw=1, smoke=[(26, 2, 58, 2), (34, -5, 52, 2), (18, 14, 66, 1)], plume=[(.5, 3), (.1, 1)]),
    dict(stand(1, 5), at=(-4, 0, -1), lean=6, nod=0, breath=1.2, fire=.4, heat=.9, rh=(4, 37, 22), lh=(22, -10, 50), grip=.5, eye='wide', jaw=.3, smoke=[(36, 4, 62, 2), (42, -6, 56, 1)], plume=[(.85, 3), (.4, 2)]),
    dict(stand(1, 5), at=(-3, 0, -3), lean=22, nod=24, breath=-.4, fire=.3, heat=.8, rh=(8, 36, 20), lh=(24, -8, 46), grip=.6, eye='shut', jaw=1, smoke=[(30, 0, 56, 3), (38, 6, 50, 2)], plume=[(.7, 2), (.15, 1)]),
    dict(at=(-7, 0, -7), lean=16, nod=16, breath=-.6, fire=.2, heat=.7, rf=(9, 14, 0, 20, 16), lf=(10, -14, 0, 20, -16), rh=(0, 39, 17), lh=(-2, -37, 14), grip=.3, eye='dizzy', jaw=.6, smoke=[(38, 2, 66, 2), (44, 8, 60, 1)], plume=[(.4, 2)])]
SAT = dict(rf=(15, 14, 2, 62, 18), lf=(16, -14, 2, 62, -18))                                 # on its behind, its feet before it


def daze(i):
    """It sits there like a child in a sandpit, and its head goes round."""
    s, c = wave(i, 8), wave(i, 8, 2)
    return dict(SAT, at=(-6, 0, -13 + (0, 0, 1, 0, 0, 0, 1, 0)[i]), lean=9 + 4 * c, tilt=6 * s, look=18 * s, cock=12 * c, nod=12 + 6 * c, breath=.3 * c, fire=.35 + .15 * wave(i, 4), heat=.75, rh=(-14, 36, 15), lh=(-8, -36, 7), grip=.15 + .15 * (i % 4 == 1), palm=76, eye='dizzy',
                jaw=.35 + .25 * wave(i, 4), plume=plume(i, 8, 1, .7))


RISE = [
    dict(at=(-6, 0, -9), lean=24, nod=0, rf=(4, 14, 0, 30, 16), lf=(6, -14, 0, 30, -16), rh=(12, 34, 15), strikes=(0, -90), lh=(16, -30, 6), palm=80, grip=0, eye='shut', fire=.8, heat=.9),
    dict(stand(0, 3), at=(-3, 0, -5), lean=26, nod=4, rh=(20, 30, 16), strikes=(0, -90), lh=(20, -26, 18), grip=.2, eye='lit', fire=1.2, heat=1),
    dict(stand(0, 2), at=(-2, 0, 1), lean=-4, nod=-6, rh=(4, 37, 26), lh=(6, -36, 32), grip=1, eye='mad', fire=1.5, heat=1.2, breath=1.2, jaw=.7),
    dict(stand(), at=(0, 0, 0), lean=6, rh=(6, 34, 16), lh=(9, -33, 20), eye='mad', fire=1.1)]

# BONK: what it threw up comes down
BONK = [
    dict(stand(0, 5), at=(0, 0, -7), lean=8, nod=0, rise=-3, breath=-1, rh=(4, 39, 32), lh=(6, -38, 36), grip=0, eye='wide', jaw=.2, squash=1),
    dict(stand(0, 6), at=(0, 0, -10), lean=6, nod=0, rise=-11.5, breath=2.4, rh=(0, 40, 22), lh=(2, -39, 25), grip=0, eye='wide', squash=1, heat=1.5, sparks=[(8, 12, 72, 0), (10, -12, 74, 0), (2, 20, 70, 0)]),
    dict(stand(0, 5), at=(0, 0, -5), lean=4, nod=0, rise=-10.5, breath=-.4, rh=(2, 39, 26), lh=(4, -38, 30), grip=.1, eye='wide')]


def stub(i):
    """Its head is in its shoulders. It feels for it with its hand: it was just there."""
    s, c = wave(i, 6), wave(i, 6, 1.5)
    return dict(stand(0, 3), at=(0, 1.5 * s, -2 + (i % 2)), lean=5, tilt=3 * s, twist=5 * c, rise=-10.5 + .5 * (i % 2), rh=(5 + 2 * c, 37, 17), lh=((20, 16, 11, 9, 13, 19)[i], (-17, -13, -9, -5, -8, -14)[i], (72, 76, 78, 77, 78, 75)[i]), elbows={-1: (.1, .9, .1)}, grip=(.2, .5, .1, .5, .1, .4)[i], palm=70, eye='wide',
                fire=.8, heat=.9, plume=plume(i, 6, 1, .7))


POP = [
    dict(stand(0, 4), at=(0, 0, -5), lean=9, rise=-11.5, rh=(16, 32, 50), lh=(18, -26, 62), grip=.4, eye='shut', breath=1.6, fire=1.5),
    dict(stand(0, 3), at=(0, 0, 3), lean=-4, nod=-14, rise=5, rh=(-2, 39, 38), lh=(0, -38, 44), grip=0, eye='wide', jaw=1, breath=-.6, smoke=[(12, 10, 82, 1), (12, -10, 82, 1)], sparks=[(12, 14, 78, 0), (12, -14, 80, 0)]),
    dict(stand(0, 2), at=(0, 0, 0), lean=4, nod=6, look=26, rise=-1.5, rh=(4, 36, 20), lh=(8, -34, 24), grip=.3, eye='wide'),
    dict(stand(0, 1), at=(0, 0, 0), lean=5, nod=4, look=-24, rise=.5, rh=(6, 34, 16), lh=(9, -33, 20), eye='mad')]

# its own work comes home to it
REEL = [
    dict(stand(-3, 3), at=(-7, 0, 1), lean=-16, twist=-14, nod=-16, look=8, rh=(10, 38, 50), lh=(8, -38, 54), grip=0, eye='wide', jaw=.8, sparks=[(20, 6, 52, 1), (24, -8, 46, 0), (18, 14, 44, 0), (26, 2, 60, 0)]),
    dict(rf=(-10, 13, 0, 0, 16), lf=(0, -13, 4, 14, -14), at=(-9, 0, 1), lean=-12, twist=-8, nod=-8, look=4, rh=(2, 39, 42), lh=(0, -38, 44), grip=.2, eye='shut', jaw=.5, sparks=[(26, 9, 48, 0), (30, -12, 40, 0)]),
    dict(rf=(-9, 13, 0, 0, 16), lf=(-4, -13, 0, 0, -14), at=(-6, 0, -3), lean=10, twist=0, nod=16, rh=(6, 37, 24), lh=(10, -35, 26), grip=.6, eye='shut', jaw=.2),
    dict(stand(0, 1), at=(-2, 0, -1), lean=9, twist=2, nod=8, rh=(6, 35, 18), lh=(10, -33, 21), grip=.6, eye='mad')]

# the chain of the crucible
CHAIN = dict(held=[('chain',)], palm=0, elbows={-1: (-.1, .9, .1)})
HAUL = [
    dict(stand(0, 1), **CHAIN, at=(1, 0, 1), lean=-6, twist=14, nod=-24, lh=(19, -20, 84), grip=.5, eye='lit'),
    dict(stand(0, 2), **CHAIN, at=(1, 0, 2), lean=-7, twist=15, nod=-22, lh=(19, -20, 86), grip=1, eye='mad'),
    dict(stand(0, 4), **CHAIN, at=(-2, 0, -6), lean=14, twist=0, nod=4, lh=(21, -19, 54), grip=1, eye='mad', jaw=.6, heat=1.2, rh=(-6, 37, 22)),
    dict(stand(0, 4), **CHAIN, at=(-2, 0, -7), lean=17, twist=-2, nod=2, lh=(21, -19, 50), grip=1, eye='mad', jaw=.4, heat=1.2, rh=(-6, 37, 21))]


def shake(i):
    """No. Not good enough. It never is."""
    return dict(stand(0, 1), at=(0, 0, -1), lean=14, nod=20 + (i % 2) * 2, look=(0, 34, 6, -34, -6, 0)[i], cock=(0, 5, 0, -5, 0, 0)[i], twist=(0, 6, 1, -6, -1, 0)[i], breath=(.8, .2, -.4, -.6, -.4, 0)[i], fire=(.8, .7, .6, .6, .6, .7)[i], heat=.8, grip=.2, rh=(5, 35, 15.6), lh=(9, -33, 18), eye='shut', plume=plume(i, 6, 2))


BEAT = [                                            # it strikes itself, and its seams burst open
    dict(stand(1, 3), at=(-2, 0, 0), lean=-5, twist=14, nod=2, rh=(28, 38, 40), lh=(-4, -37, 34), grip=1, eye='mad', jaw=.4, fire=1.2),
    dict(stand(1, 3), at=(-1, 0, -2), lean=6, twist=-4, nod=14, rh=(33, 8, 46), strikes=(180, 0), elbows={1: (.5, .8, .1)}, lh=(-6, -37, 32), grip=1, eye='mad', jaw=1, fire=2, heat=1.5, swept=('hammer',), sparks=[(30, -10, 54, 1), (28, 22, 50, 1), (34, 4, 64, 0), (30, -16, 42, 0)]),
    dict(stand(1, 4), at=(-3, 0, 1), lean=-9, twist=16, nod=-6, rh=(30, 37, 48), lh=(-5, -37, 38), grip=1, eye='mad', jaw=.6, fire=1.7, heat=1.5),
    dict(stand(1, 4), at=(-1, 0, -3), lean=7, twist=-5, nod=14, rh=(33, 7, 46), strikes=(180, 0), elbows={1: (.5, .8, .1)}, lh=(-7, -37, 34), grip=1, eye='mad', jaw=1, fire=2, heat=1.8, swept=('hammer',), sparks=[(30, -12, 56, 1), (28, 24, 52, 1), (36, 4, 68, 1), (30, -18, 44, 0), (32, 14, 40, 0)]),
    dict(stand(2, 5), at=(-4, 0, 2), lean=-13, nod=-18, rh=(2, 40, 50), lh=(2, -39, 54), grip=1, eye='mad', jaw=1, fire=2, heat=1.9, breath=1.6, plume=[(.12, 2), (.65, 3)], sparks=[(24, -14, 62, 0), (22, 16, 60, 0), (28, 0, 74, 0)]),
    dict(stand(1, 3), at=(-1, 0, 0), lean=4, nod=2, rh=(5, 36, 24), lh=(8, -35, 28), grip=.8, eye='mad', jaw=.3, fire=1.6, heat=1.5, plume=[(.45, 3), (.95, 2)])]

# its end: on its knees, and its hammer comes to rest
KNEEL = dict(rf=(-15, 13, 0, -52, 8), lf=(-14, -13, 0, -52, -8))
DEATH = [
    dict(stand(-3, 3), at=(-7, 0, 1), lean=-17, twist=-10, nod=-18, rh=(8, 39, 48), lh=(8, -38, 52), grip=0, eye='wide', jaw=1, fire=1.8, heat=1.5, sparks=[(22, 6, 50, 1), (26, -8, 44, 1), (20, 16, 58, 0)]),
    dict(rf=(-8, 13, 0, 0, 16), lf=(-2, -13, 3, 10, -14), at=(-8, 0, 1), lean=-13, twist=-4, nod=-20, rh=(2, 40, 40), lh=(2, -38, 46), grip=.1, eye='wide', jaw=.8, fire=1.5, heat=1.3),
    dict(stand(0, 2), at=(-2, 0, -4), lean=14, nod=12, rh=(12, 36, 24), lh=(16, -32, 28), grip=.3, eye='shut', jaw=.5, fire=1.2, heat=1.1),
    dict(KNEEL, at=(2, 0, -8), lean=18, nod=14, rh=(20, 33, 20), lh=(20, -30, 22), grip=.2, eye='shut', jaw=.4, fire=1, heat=1, squash=1, smoke=[(12, 22, 6, 1), (12, -22, 6, 1), (-14, 24, 5, 1)]),
    dict(KNEEL, at=(1, 0, -7), lean=12, nod=10, rh=(20, 33, 17), strikes=(0, -90), lh=(20, -30, 14), palm=60, grip=.2, eye='shut', jaw=.2, fire=.9, heat=.95, smoke=[(16, 28, 9, 0), (16, -28, 9, 0)]),
    dict(KNEEL, at=(1, 0, -8), lean=20, nod=22, rh=(22, 32, 15), strikes=(0, -90), lh=(24, -29, 7), palm=80, grip=.1, eye='shut', fire=.8, heat=.9),
    dict(KNEEL, at=(1, 0, -8), lean=23, nod=28, rh=(22, 32, 15), strikes=(0, -90), lh=(25, -28, 6), palm=84, grip=.05, eye='shut', fire=.75, heat=.85),
    dict(KNEEL, at=(1, 0, -8), lean=22, nod=26, rh=(22, 32, 15), strikes=(0, -90), lh=(25, -28, 6), palm=84, grip=.05, eye='out', fire=.65, heat=.75),
    dict(KNEEL, at=(1, 0, -8), lean=22, nod=26, rh=(22, 32, 15), strikes=(0, -90), lh=(25, -28, 6), palm=84, grip=.05, eye='out', fire=.6, heat=.7)]


# the action: how it is made, its drawings, how long each is up (in twelfths of a second), whether it goes round, what it follows
ACTIONS = {'idle': (idle, 8, 2, True, None), 'walk': (walk, 8, 1, True, None), 'klang_windup': (KLANG_UP.__getitem__, 4, 2, False, 'idle'), 'klang': (KLANG.__getitem__, 6, 1, False, 'klang_windup'),
           'forge': (FORGE.__getitem__, 8, 1, True, None), 'draw': (DRAW.__getitem__, 3, 1, False, 'idle'), 'throw': (THROW.__getitem__, 5, 1, False, 'draw'), 'lift': (LIFT.__getitem__, 5, 2, False, 'idle'),
           'hurl': (HURL.__getitem__, 4, 1, False, 'lift'), 'breathe': (BREATHE.__getitem__, 4, 2, False, 'idle'), 'blow': (BLOW.__getitem__, 4, 1, False, 'breathe'), 'choke': (CHOKE.__getitem__, 6, 1, False, 'breathe'),
           'daze': (daze, 8, 2, True, None), 'rise': (RISE.__getitem__, 4, 1, False, 'daze'), 'bonk': (BONK.__getitem__, 3, 1, False, None), 'stub': (stub, 6, 2, True, None), 'pop': (POP.__getitem__, 4, 1, False, 'stub'),
           'reel': (REEL.__getitem__, 4, 1, False, None), 'haul': (HAUL.__getitem__, 4, 2, False, 'idle'), 'shake': (shake, 6, 2, False, None), 'beat': (BEAT.__getitem__, 6, 1, False, 'idle'), 'death': (DEATH.__getitem__, 9, 1, False, 'idle')}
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
