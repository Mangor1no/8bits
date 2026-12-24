"""The Sandshade Scorpion's animations, as poses of its skeleton: one set of poses drives all eight views.

Timed at 12 drawings a second: a build-up is drawn on twos, a strike on ones, with a smear of light where the hot sting goes too fast to be seen. It is a big thing on
short quick legs: it walks as real ones do, four feet down and four in the air, crosswise; its back is heavy and its tail follows late. The tail strikes over its back,
straight at what is before it, past its mark, and back the way it came. It is funny where it can't help it: on glass, on its back, with its head through the floor.

Plan before drawing: `python3 -m handdrawn.scorpion --plan` draws every action as its shapes and the paths they travel.
"""
import math

from .drawing import LEGS
from .skeleton import ASIDE, HIGH, REST, TIPS, Pose, mix

FPS = 12
WALK_SPEED, RUN_SPEED = 52.0, 200.0                 # px a second: how fast a planted foot goes back under it
ALL = [(i, side) for i in range(4) for side in (1, -1)]


def wave(i, n, late=0.0):
    return math.sin(math.tau * (i - late) / n)


def feet(u, reach, lift, duty, shift=0.0, wide=1.0):
    """Left 1, right 2, left 3, right 4 go together, then the others; on the ground a foot goes back under it, then it swings through."""
    out = {}
    for i, side in ALL:
        p = (u + (0 if (i % 2 == 0) == (side < 0) else .5) + .05 * i) % 1
        f, r = TIPS[i]
        if p < duty:
            d, z = reach * (.5 - p / duty), 0
        else:
            w = (p - duty) / (1 - duty)
            d, z = reach * (w * w * (3 - 2 * w) - .5), lift * math.sin(math.pi * w)
        out[i, side] = f + d + shift, side * r * wide, z
    return out


def splayed(wide=1.12, ahead=0.0, z=()):
    return {(i, side): (TIPS[i][0] * wide + ahead, side * TIPS[i][1] * wide, z[(2 * i + (side < 0)) % len(z)] if z else 0) for i, side in ALL}


def bent(*angles, by=ASIDE):
    return dict(tail=angles, aside=by)


def trickle(i, n, *froms):
    """A few grains that run out of its joints: each falls, and begins again."""
    out = []
    for k, (f, r, z) in enumerate(froms):
        u = (i / n + k * .37) % 1
        if u < .7:
            out.append((f - 1.5 * u, r, max(0, z * (1 - 1.9 * u * u)), 1))
    return out


def idle(i):
    """A breath; the tail hangs over it, never quite still, and its pincers open and close."""
    s, t = wave(i, 8), wave(i, 8, 1.6)
    return dict(at=(0, 0, (0, 0, 1, 1, 1, 0, 0, 0)[i]), swell=.5 + .5 * s, tail=[a + d * t for a, d in zip(REST, (1, 1, 2, 2, 3, 5, 8))], aside=[a + 3.4 * wave(i, 8, 1 + .3 * k) for k, a in enumerate(ASIDE)],
                ro=.5 + .1 * s, lo=.5 - .1 * s, jaw=(.2, .2, .3, .5, .3, .2, .4, .3)[i], grains=trickle(i, 8, (-24, 4, 13), (4, 13, 12), (4, -13, 12)))


def walk(i):
    s, h = wave(i, 8), i % 4
    return dict(at=(0, .8 * s, (0, 1, 1, 0)[h]), roll=1.6 * s, turn=2.4 * wave(i, 8, 1), feet=feet(i / 8, WALK_SPEED * 8 / FPS * .56, 6, .56), tail=[a + d * wave(i, 4, 1.4) for a, d in zip(REST, (1, 1, 2, 2, 3, 4, 6))],
                aside=[a - (2 + k) * wave(i, 8, 1 + .35 * k) for k, a in enumerate(ASIDE)], rh=(34 + 2 * s, 19, 1 + .8 * s), lh=(34 - 2 * s, -19, 1 - .8 * s), ro=.5 - .08 * s, lo=.5 + .08 * s, jaw=.25, grains=trickle(i, 8, (-24, 4, 13), (4, -13, 12)))


# the sting: its tail draws back, all of it with it; and over it goes, at what is before it
WIDE = dict(rh=(32, 27, -2), lh=(32, -27, -2), rw=(4, -4), lw=(4, -4))
STING_UP = [
    dict(WIDE, at=(-2, 0, -1), pitch=3, eye='mad', ro=.7, lo=.7, **bent(28, 58, 88, 122, 150, 192, 258)),
    dict(WIDE, at=(-6, 0, -1), pitch=8, eye='mad', ro=.9, lo=.9, jaw=.5, **bent(18, 44, 72, 104, 132, 172, 236)),
    dict(WIDE, at=(-9, 0, -2), pitch=11, eye='mad', ro=1, lo=1, jaw=.7, long=1.03, **bent(8, 32, 58, 90, 116, 154, 216)),
    dict(WIDE, at=(-10, 0, -2), pitch=12, eye='mad', ro=1, lo=1, jaw=.8, long=1.04, **bent(4, 28, 54, 86, 112, 148, 210))]
IN = (6, 6, 4, 0, -6, -10, -10)                     # as it strikes the tail comes back over the middle
STING = [
    dict(WIDE, at=(4, 0, 0), pitch=4, eye='mad', ro=1, lo=1, jaw=.8, long=1.14, load=5, swept=('tail',), **bent(56, 94, 128, 156, 178, 206, 240, by=IN)),
    dict(WIDE, at=(13, 0, -2), pitch=16, eye='mad', ro=.9, lo=.9, jaw=1, long=1.33, load=4, swept=('tail',), **bent(68, 118, 158, 181, 201, 225, 266, by=IN)),
    dict(WIDE, at=(14, 0, -3), pitch=17, eye='mad', ro=.8, lo=.8, jaw=1, long=1.3, load=2, grains=[(52, 9, 8, 2), (56, -7, 11, 1), (40, 14, 5, 1), (44, -15, 7, 2), (60, 3, 5, 1)], **bent(70, 120, 160, 180, 200, 224, 268, by=IN)),
    dict(WIDE, at=(13, 0, -3), pitch=15, eye='mad', ro=.8, lo=.8, jaw=.8, long=1.28, load=1, heat=.7, grains=[(56, 13, 10, 1), (62, -10, 13, 1), (38, 19, 4, 1), (42, -20, 6, 1)], **bent(69, 119, 158, 179, 200, 226, 268, by=IN)),
    dict(at=(9, 0, -1), pitch=8, ro=.7, lo=.7, jaw=.4, load=2, heat=.6, long=1.1, **bent(62, 102, 136, 164, 186, 222, 262, by=IN)),
    dict(at=(4, 0, 0), pitch=3, ro=.6, lo=.6, load=3.5, heat=.8, **bent(48, 82, 116, 150, 178, 216, 272)),
    dict(at=(1, 0, 0), load=5, **bent(40, 72, 103, 137, 167, 211, 276))]

# snip, snap: the right one, then the left one, all its weight behind each; and in its second half both together
SNIP_UP = [
    dict(at=(-1, 0, 0), turn=6, eye='mad', rh=(27, 27, 8), rw=(-10, 20), ro=.85, lh=(34, -18, 0), **bent(40, 74, 106, 140, 170, 214, 280)),
    dict(at=(-4, 0, -1), turn=14, eye='mad', rh=(22, 28, 17), rw=(-16, 44), ro=1, lh=(35, -16, -1), jaw=.5, **bent(44, 80, 112, 146, 176, 218, 280)),
    dict(at=(-5, 0, -1), turn=17, eye='mad', rh=(20, 28, 19), rw=(-18, 52), ro=1, lh=(35, -15, -1), jaw=.6, **bent(45, 82, 114, 148, 178, 220, 280))]
SNIP = [
    dict(at=(5, 0, -1), turn=5, eye='mad', rh=(35, 23, 2), rw=(8, 0), ro=.9, lh=(30, -20, 1), swept=('right',), **bent(36, 66, 96, 130, 160, 206, 274)),
    dict(at=(10, 0, -2), turn=-13, eye='mad', rh=(40, 8, 0), rw=(34, -4), ro=0, lh=(24, -26, 3), lw=(-10, 0), swept=('right',), **bent(30, 58, 88, 122, 152, 200, 270)),
    dict(at=(10, 0, -2), turn=-17, eye='mad', rh=(38, 3, 0), rw=(42, -4), ro=.04, lh=(23, -28, 14), lw=(-14, 36), lo=.9, **bent(32, 60, 90, 126, 158, 206, 276)),
    dict(at=(8, 0, -1), turn=-18, eye='mad', rh=(33, 12, 1), rw=(22, 0), ro=.3, lh=(20, -28, 19), lw=(-18, 52), lo=1, jaw=.6, **bent(40, 74, 106, 142, 172, 218, 280)),
    dict(at=(11, 0, -1), turn=-5, eye='mad', lh=(35, -23, 2), lw=(8, 0), lo=.9, rh=(30, 20, 1), swept=('left',), **bent(36, 66, 96, 130, 160, 206, 274)),
    dict(at=(15, 0, -2), turn=13, eye='mad', lh=(40, -8, 0), lw=(34, -4), lo=0, rh=(24, 26, 3), rw=(-6, 0), swept=('left',), **bent(30, 58, 88, 122, 152, 200, 270)),
    dict(at=(14, 0, -2), turn=16, eye='mad', lh=(38, -4, 0), lw=(40, -4), lo=.04, rh=(26, 25, 2), **bent(32, 60, 90, 126, 158, 206, 276)),
    dict(at=(6, 0, -1), turn=5, lh=(36, -13, 1), lw=(20, -4), lo=.3, rh=(32, 21, 1), **bent(39, 71, 102, 136, 166, 210, 278))]
CLAP_UP = [
    dict(at=(2, 0, 0), pitch=-6, eye='mad', rh=(23, 28, 15), lh=(23, -28, 15), rw=(-14, 36), lw=(-14, 36), ro=1, lo=1, jaw=.7, **bent(44, 80, 112, 146, 176, 218, 280)),
    dict(at=(-3, 0, 1), pitch=-10, eye='mad', rh=(18, 28, 22), lh=(18, -28, 22), rw=(-18, 58), lw=(-18, 58), ro=1, lo=1, jaw=.9, **bent(47, 84, 116, 150, 180, 222, 282))]
CLAP = [
    dict(at=(10, 0, -1), pitch=2, eye='mad', rh=(36, 22, 1), lh=(36, -22, 1), rw=(10, 0), lw=(10, 0), ro=.8, lo=.8, jaw=1, swept=('right', 'left'),
         **bent(30, 58, 86, 118, 148, 196, 266)),
    dict(at=(16, 0, -3), pitch=5, eye='mad', rh=(38.6, 9.6, 0), lh=(38.6, -9.6, 0), rw=(14, -4), lw=(14, -4), ro=0, lo=0, jaw=1, grains=[(70, 14, 16, 1), (74, -12, 18, 1), (66, 18, 9, 2), (68, -18, 10, 2)], **bent(24, 50, 80, 114, 146, 196, 268)),
    dict(at=(15, 0, -3), pitch=4, eye='mad', rh=(39, 10.4, 0), lh=(39, -10.4, 0), rw=(12, -4), lw=(12, -4), ro=.06, lo=.06, jaw=.7, grains=[(74, 20, 14, 1), (76, -17, 16, 1), (66, 25, 5, 1), (68, -25, 6, 1)], **bent(34, 64, 96, 132, 164, 210, 276)),
    dict(at=(6, 0, -1), rh=(35, 16, 0), lh=(35, -16, 0), ro=.35, lo=.35, **bent(41, 74, 105, 139, 169, 212, 276))]

# into the sand: up on its hind legs, and head first down
UP = dict(rh=(27, 16, 14), lh=(27, -16, 14), rw=(4, 30), lw=(4, 30), ro=.9, lo=.9)
DIG = dict(rh=(31, 10, -4), lh=(31, -10, -4), rw=(10, -24), lw=(10, -24), ro=.2, lo=.2)


def under(z):
    """Its feet, as it is drawn down after its head."""
    return {(i, side): (TIPS[i][0] * .62 + 4, side * TIPS[i][1] * (.72 + z / 90), z) for i, side in ALL}


DIVE = [
    dict(UP, at=(-3, 0, 3), pitch=-20, eye='mad', jaw=.6, **bent(26, 50, 78, 110, 138, 180, 240)),
    dict(UP, at=(-5, 0, 5), pitch=-28, eye='mad', jaw=.9, **bent(30, 52, 78, 108, 134, 174, 232)),
    dict(DIG, at=(6, 0, -3), pitch=20, sunk=.01, grains=[(44, 16, 14, 2), (48, -12, 18, 2), (38, -22, 9, 1), (54, 4, 10, 1), (36, 24, 7, 2)], **bent(54, 82, 110, 138, 160, 194, 246, by=IN)),
    dict(DIG, at=(9, 0, -14), pitch=32, sunk=.01, feet=under(-3), grains=[(46, 24, 20, 2), (52, -18, 24, 1), (34, -30, 14, 2), (58, 6, 15, 1), (30, 32, 10, 1), (20, 30, 12, 2)], **bent(62, 84, 104, 126, 146, 180, 232, by=IN)),
    dict(DIG, at=(9, 0, -27), pitch=40, sunk=.01, feet=under(-12), grains=[(40, 30, 18, 1), (48, -26, 20, 2), (24, -34, 16, 1), (10, 32, 15, 2), (2, -30, 10, 1)], **bent(72, 86, 98, 114, 132, 164, 216, by=IN)),
    dict(DIG, at=(8, 0, -44), pitch=44, sunk=.01, feet=under(-26), grains=[(14, 30, 14, 1), (20, -30, 12, 1), (-6, 24, 16, 2), (-14, -20, 12, 1)], **bent(78, 88, 95, 106, 120, 148, 200, by=IN)),
    dict(DIG, at=(7, 0, -62), pitch=46, sunk=.01, feet=under(-42), grains=[(-4, 22, 9, 1), (-16, -14, 10, 1), (-26, 10, 12, 1)], **bent(84, 90, 94, 102, 112, 136, 186, by=IN)),
    dict(DIG, at=(6, 0, -80), pitch=46, sunk=.01, feet=under(-60), grains=[(-22, 12, 5, 1), (-10, -10, 4, 1)], **bent(88, 92, 94, 98, 106, 128, 176, by=IN))]

# and out of it again, under him
REACHED = dict(rh=(36, 14, 3), lh=(36, -14, 3), rw=(-8, 0), lw=(-8, 0), ro=1, lo=1)
HANG = {(i, side): (f, side * r, z) for i, (f, r, z) in enumerate(((22, 20, -12), (12, 24, -14), (0, 25, -15), (-12, 23, -15))) for side in (1, -1)}
TOWARDS = [{'down': dict(pitch=-98, at=(-8, 0, -12)), 'down-side': dict(pitch=-82), 'down-side-left': dict(pitch=-82)},                                   # coming at us it stands upright, or its claws point at us
           {'down': dict(pitch=-96, at=(-10, 0, 14)), 'down-side': dict(pitch=-76, at=(-4, 0, 13)), 'down-side-left': dict(pitch=-76, at=(-4, 0, 13))}]
RISE = [
    dict(REACHED, at=(-6, 0, -40), pitch=-66, sunk=.01, fly=1, feet=HANG, eye='mad', jaw=1, grains=[(8, 14, 16, 2), (-6, -16, 20, 2), (14, -8, 12, 1), (-12, 10, 14, 1)], **bent(20, 30, 40, 54, 70, 100, 150)),
    dict(REACHED, at=(-3, 0, -14), pitch=-60, sunk=.01, fly=1, feet=HANG, eye='mad', jaw=1, grains=[(20, 24, 30, 2), (-14, -26, 34, 2), (26, -16, 26, 1), (-22, 18, 28, 1), (6, 30, 18, 2)], seen=TOWARDS[0], **bent(0, 0, 0, 2, 4, 8, 14)),
    dict(REACHED, at=(1, 0, 13), pitch=-46, sunk=.01, fly=1, feet=HANG, eye='mad', jaw=1, grains=[(28, 32, 36, 1), (-20, -34, 40, 2), (34, -24, 30, 1), (-30, 26, 34, 1)], seen=TOWARDS[1], **bent(-6, -4, 0, 4, 10, 18, 30)),
    dict(REACHED, at=(4, 0, 15), pitch=-18, fly=1, feet=HANG, eye='mad', jaw=.8, grains=[(34, 38, 26, 1), (-26, -40, 28, 1)], **bent(0, 14, 36, 66, 98, 144, 206)),
    dict(at=(5, 0, -5), pitch=7, feet=splayed(1.1), eye='mad', rh=(33, 25, -3), lh=(33, -25, -3), ro=.9, lo=.9, jaw=.4, swell=-1, grains=[(40, 30, 4, 1), (-30, 28, 5, 1), (-34, -26, 4, 1), (42, -30, 5, 1)], **bent(58, 94, 126, 156, 182, 222, 282)),
    dict(at=(3, 0, -3), pitch=3, feet=splayed(1.06), ro=.7, lo=.7, **bent(48, 82, 114, 148, 176, 220, 288)),
    dict(at=(1, 0, 0), **bent(36, 67, 97, 131, 161, 206, 274))]


def run(i):
    """It scuttles: low, its pincers open before it, its tail laid back by the wind."""
    s = wave(i, 4)
    return dict(at=(0, 0, -2 + (i % 2)), pitch=2, turn=2 * s, feet=feet(i / 4, 22, 7, .45, -3, 1.02), eye='mad', rh=(35, 17, -1), lh=(35, -17, -1), rw=(-2, -4), lw=(-2, -4), ro=.8, lo=.8, jaw=.7,
                tail=[a + d * wave(i, 4, 1) for a, d in zip((30, 46, 62, 82, 104, 142, 200), (1, 1, 2, 3, 3, 4, 6))], aside=[a * .5 + 5 * wave(i, 4, .6 + .3 * k) for k, a in enumerate(ASIDE)], grains=trickle(i, 4, (-26, 10, 10), (-28, -12, 10)))


SKID = [
    dict(at=(6, 0, -3), pitch=11, feet=splayed(1.04, 9), eye='mad', rh=(32, 24, -3), lh=(32, -24, -3), ro=.8, lo=.8, grains=[(40, 26, 5, 2), (44, -22, 6, 1), (30, 34, 4, 1), (34, -32, 5, 2)], **bent(62, 94, 124, 152, 174, 208, 262, by=IN)),
    dict(at=(4, 0, -2), pitch=6, feet=splayed(1.03, 7), ro=.7, lo=.7, grains=[(50, 30, 8, 1), (52, -26, 9, 1)], **bent(56, 90, 121, 153, 180, 220, 284)),
    dict(at=(1, 0, 0), feet=splayed(1.0, 3), **bent(34, 65, 95, 129, 159, 204, 272))]


def slip(i):
    """On glass: every leg goes its own way, and it goes round on its belly."""
    z = ((7, 0, 3, 9, 0, 5, 8, 1), (0, 8, 7, 0, 6, 1, 0, 9), (4, 2, 0, 6, 9, 0, 5, 3), (1, 6, 8, 2, 0, 8, 2, 0))[i]
    return dict(at=(0, 0, -6), roll=(4, -3, -5, 3)[i], pitch=(-3, 2, 3, -2)[i], bare=1, feet=splayed((1.2, 1.12, 1.22, 1.14)[i], (3, -4, -2, 4)[i], z), eye='wide', jaw=1, rh=(24 + 3 * (i % 2), 31, 9 + 3 * (i % 2)), lh=(27 - 3 * (i % 2), -31, 12 - 3 * (i % 2)), rw=(-34, 14), lw=(-34, 14),
                ro=(1, .6, 1, .7)[i], lo=(.6, 1, .7, 1)[i], tail=(34, 60, 86, 112, 136, 172, 224), aside=[a + 26 * wave(i, 4, .3 * k) for k, a in enumerate(ASIDE)])


FLUNG = dict(rh=(22, 32, 6), lh=(22, -32, 6), rw=(-30, 10), lw=(-30, 10), ro=1, lo=.8, eye='wide', jaw=1, bare=1, fly=1)
KICK = lambda i, high=15, wide=17: {(k, side): (TIPS[k][0] * .72 + 3 * wave(i, 4, k + .5 * side), side * (wide + 3 * wave(i, 4, 1.7 * k + side)), -high + 4 * wave(i, 4, .9 * k + 1.3 * side)) for k, side in ALL}
TUMBLE = [
    dict(FLUNG, at=(2, 0, 7), roll=62, pitch=-8, feet=splayed(1.0, 0, (-HIGH,)), **bent(40, 66, 92, 118, 142, 178, 230)),
    dict(FLUNG, at=(2, 0, 12), roll=128, pitch=-4, feet=KICK(0, 12, 24), **bent(30, 44, 60, 78, 98, 130, 180)),
    dict(FLUNG, at=(0, 0, -4), roll=182, feet=KICK(1, 13, 26), swell=-1, grains=[(20, 34, 6, 1), (-10, -36, 7, 1), (30, -28, 5, 1)], **bent(24, 20, 10, 2, -4, -8, -16, by=(8, 18, 30, 44, 58, 74, 94)))]
LIMP = (20, 14, 4, 0, -4, -8, -20), (8, 20, 34, 50, 64, 82, 104)                        # its tail on the ground, curled round to its side


def daze(i):
    """On its back, all its legs in the air."""
    return dict(at=(0, 0, -3), roll=180 + 5 * wave(i, 8), fly=1, bare=1, feet=KICK(i / 2 if i < 4 else i, 16, 15), rh=(22, 33, 5), lh=(24, -32, 5), rw=(-24, 0), lw=(-30, 0), ro=.5 + .3 * wave(i, 4), lo=.5 - .3 * wave(i, 4, 1), jaw=.5 + .4 * wave(i, 4), eye='dizzy',
                tail=LIMP[0], aside=[a + 3 * wave(i, 8, .5 * k) for k, a in enumerate(LIMP[1])], swell=.5 * wave(i, 8), heat=.55 + .15 * wave(i, 4), load=5)


RIGHT = [
    dict(FLUNG, at=(0, 0, -1), roll=214, feet=KICK(2, 12, 26), **bent(24, 22, 16, 10, 8, 10, 20, by=(8, 20, 34, 50, 64, 78, 90))),
    dict(FLUNG, at=(0, 0, 11), roll=272, pitch=-6, feet=KICK(3, 12, 27), **bent(30, 42, 56, 74, 94, 128, 180)),
    dict(FLUNG, at=(0, 0, 12), roll=330, pitch=-6, feet=splayed(1.0, 0, (-HIGH + 2,)), **bent(36, 60, 86, 114, 140, 178, 232)),
    dict(at=(0, 0, -5), pitch=4, feet=splayed(1.12), swell=-1, eye='mad', ro=.9, lo=.9, grains=[(34, 30, 4, 1), (-28, 30, 5, 1), (-30, -28, 4, 1), (36, -30, 5, 1)], **bent(54, 90, 122, 154, 180, 222, 284))]


def stuck(i):
    """Its head through the glass, and nothing else of it."""
    s, c = wave(i, 4), wave(i, 4, 1)
    return dict(at=(-6, 0, -10), pitch=-34 + 2 * s, turn=5 * s, roll=4 * c, sunk=.01, gone=LEGS, eye='dizzy', jaw=.5 + .4 * c, rh=(31, 24 + 2 * c, 5 + 5 * s), lh=(31, -24 + 2 * c, 5 - 5 * s), rw=(-14, 18 + 8 * s), lw=(-14, 18 - 8 * s), ro=.6 + .4 * c, lo=.6 - .4 * c,
                tail=(60, 74, 84, 96, 112, 142, 192), aside=[a + (1 + 2 * k) * wave(i, 4, .3 * k) for k, a in enumerate(IN)], heat=.7)


# the burning glass: it stands on wide feet and holds its sting up to the sun, and what sand is in its tail burns away
PLANTED = dict(rh=(29, 27, -5), lh=(29, -27, -5), rw=(2, -16), lw=(2, -16), ro=.45, lo=.45)
LENS_UP = [
    dict(PLANTED, at=(0, 0, -3), eye='mad', feet=splayed(1.04), **bent(30, 58, 86, 118, 146, 190, 256)),
    dict(PLANTED, at=(-1, 0, -4), eye='mad', feet=splayed(1.07), pitch=2, **bent(26, 50, 74, 100, 124, 160, 220)),
    dict(PLANTED, at=(0, 0, 0), eye='mad', feet=splayed(1.08), pitch=-5, long=1.04, jaw=.5, **bent(62, 82, 90, 96, 100, 104, 116)),
    dict(PLANTED, at=(0, 0, 1), eye='mad', feet=splayed(1.08), pitch=-6, long=1.0, jaw=.6, **bent(66, 88, 96, 98, 96, 92, 86))]


def lens(i):
    s = wave(i, 5)
    return dict(PLANTED, at=(0, 0, (0, 1)[i % 2]), eye='mad', feet=splayed(1.08), pitch=-5, jaw=.5 + .2 * s, load=5 - 5 * (i + .5) / 10, heat=1 - .5 * i / 9, tail=[a + d * s for a, d in zip((65, 87, 94, 97, 95, 92, 88), (0, 0, 1, 1, 2, 3, 4))],
                aside=[a + (1 + k) * wave(i, 5, .3 * k) for k, a in enumerate((8, 6, 2, 0, -4, -4, 0))])


DOWN = (-30, -24, -4, 2, 0, 2, 12), (16, 34, 54, 76, 98, 116, 130)                      # its tail, let go of, lies behind it, curled round to its side


def spent(i):
    """Empty. Its tail falls, it lies there and pants, and slowly the sand comes back up into the glasses."""
    if i < 3:
        return (dict(at=(0, 0, -1), eye='wide', load=0, heat=0, feet=splayed(1.06), **bent(52, 58, 54, 46, 40, 44, 70)),
                dict(at=(1, 0, -4), load=0, heat=0, eye='shut', feet=splayed(1.1), jaw=.8, rh=(33, 23, -4), lh=(33, -23, -4), ro=.3, lo=.3, tail=(-8, -10, -8, -10, -14, -10, 14), aside=(12, 26, 40, 56, 72, 86, 98)),
                dict(at=(2, 0, -6), load=0, heat=0, eye='shut', feet=splayed(1.14), jaw=1, rh=(33, 24, -4), lh=(33, -24, -4), ro=.2, lo=.2, swell=-1, tail=(-34, -28, 0, 6, 2, 0, 10), aside=DOWN[1], grains=[(-56, 60, 6, 1), (-62, 40, 7, 1), (-30, 66, 5, 1)]))[i]
    if i < 8:
        k = i - 3
        return dict(at=(1, 0, -6 + (0, 1, 1, 0, 1)[k]), load=1.1 * k, heat=max(0, (k - 2) * .3), eye='shut', feet=splayed(1.12), jaw=(.9, .5, .4, .9, .5)[k], swell=(-.4, .8, 1, -.4, .8)[k], rh=(33, 24, -4), lh=(33, -24, -4), ro=.2, lo=.2,
                    tail=DOWN[0], aside=DOWN[1])
    return (dict(at=(0, 0, -3), load=5, heat=.7, feet=splayed(1.06), ro=.3, lo=.3, **bent(-4, 20, 44, 70, 96, 140, 206)), dict(at=(0, 0, 1), load=5, heat=1, ro=.6, lo=.6, eye='mad', jaw=.6, **bent(44, 80, 114, 150, 180, 224, 290)))[i - 8]


def funnel(i):
    """In the middle of the hourglass: up to its shoulders in the sand, pincers up for whatever comes sliding; and as the sand runs down, its glasses fill."""
    s, c = wave(i, 4), wave(i, 4, 1)
    return dict(at=(-2, 0, -10 + (0, 1, 0, 0)[i % 4]), pitch=-18, turn=5 * wave(i, 6), sunk=.01, gone=[n for n in LEGS if n[-1] in '34'], feet={(k, side): (TIPS[k][0] * 1.05, side * TIPS[k][1] * 1.05, 0) for k in (0, 1) for side in (1, -1)}, eye='mad', jaw=.6 + .3 * c,
                rh=(30, 23, 6 + 3 * s), lh=(30, -23, 6 - 3 * s), rw=(-6, 16 + 8 * s), lw=(-6, 16 - 8 * s), ro=(1, .9, 0, .5)[i % 4], lo=(0, .5, 1, .9)[i % 4], load=5 * (i + .5) / 12, heat=.4 + .6 * i / 11,
                tail=[a + d * wave(i, 6, 1) for a, d in zip((62, 84, 104, 128, 152, 194, 256), (1, 1, 2, 3, 3, 4, 6))], aside=[a + (1 + k) * wave(i, 6, .3 * k) for k, a in enumerate(ASIDE)])


# its end: thrown up, it hangs, and down; the heat goes out of its tail, glass by glass
DEATH = [
    dict(at=(-5, 0, 2), pitch=-10, eye='wide', jaw=1, rh=(28, 28, 10), lh=(28, -28, 10), rw=(-20, 24), lw=(-20, 24), ro=1, lo=1, **bent(12, 26, 46, 70, 96, 136, 196)),
    dict(at=(-8, 0, 5), pitch=-20, eye='wide', jaw=1, rh=(24, 28, 16), lh=(24, -28, 16), rw=(-26, 40), lw=(-26, 40), ro=1, lo=1, long=1.04, **bent(24, 34, 48, 68, 92, 130, 188)),
    dict(at=(-8, 0, 5), pitch=-21, eye='wide', jaw=1, load=4, rh=(24, 28, 17), lh=(24, -28, 17), rw=(-26, 44), lw=(-26, 44), ro=.8, lo=.8, **bent(44, 60, 74, 92, 112, 148, 206)),
    dict(at=(-6, 0, -3), pitch=2, eye='wide', jaw=1, load=3, heat=.8, feet=splayed(1.1), rh=(30, 28, 2), lh=(30, -28, 2), rw=(-10, 4), lw=(-10, 4), ro=.7, lo=.7, **bent(58, 72, 74, 70, 66, 78, 110, by=(14, 24, 34, 44, 50, 50, 44))),
    dict(at=(-6, 0, -8), pitch=3, eye='shut', jaw=1, load=2, heat=.6, feet=splayed(1.2), swell=-1.4, rh=(33, 26, -5), lh=(33, -26, -5), rw=(-4, 0), lw=(-4, 0), ro=.5, lo=.5, tail=(24, 8, -14, -22, -8, 0, 6), aside=(20, 40, 60, 80, 98, 112, 124),
         grains=[(34, 34, 5, 2), (-40, 36, 6, 2), (-30, -34, 5, 1), (40, -30, 6, 1), (-54, 16, 7, 1)]),
    dict(at=(-6, 0, -6), pitch=1, eye='shut', jaw=.7, load=1.4, heat=.4, feet=splayed(1.17), rh=(33, 26, -5), lh=(33, -26, -5), ro=.4, lo=.4, tail=(10, 0, -16, -14, -4, 4, 10), aside=(20, 40, 60, 80, 98, 112, 124)),
    dict(at=(-6, 0, -8), pitch=2, eye='shut', jaw=.6, load=.8, heat=.25, feet=splayed(1.2), swell=-.8, rh=(33, 26, -5), lh=(33, -26, -5), ro=.35, lo=.35, tail=(-8, -18, -14, -4, 0, 4, 10), aside=(20, 40, 60, 80, 98, 112, 124)),
    dict(at=(-6, 0, -8), pitch=2, eye='out', jaw=.5, load=.3, heat=.1, feet=splayed(1.2), swell=-1, rh=(33, 26, -5), lh=(33, -26, -5), ro=.3, lo=.3, tail=(-10, -20, -14, -4, 0, 4, 10), aside=(20, 40, 60, 80, 98, 112, 124)),
    dict(at=(-6, 0, -8), pitch=2, eye='out', jaw=.5, load=0, heat=0, feet=splayed(1.2), swell=-1, rh=(33, 26, -5), lh=(33, -26, -5), ro=.3, lo=.3, tail=(-10, -20, -14, -4, 0, 4, 10), aside=(20, 40, 60, 80, 98, 112, 124))]


# the action: how it is made, its drawings, how long each is up (in twelfths of a second), whether it goes round, what it follows
ACTIONS = {'idle': (idle, 8, 2, True, None), 'walk': (walk, 8, 1, True, None), 'sting_windup': (STING_UP.__getitem__, 4, 2, False, 'idle'), 'sting': (STING.__getitem__, 7, 1, False, 'sting_windup'),
           'snip_windup': (SNIP_UP.__getitem__, 3, 2, False, 'idle'), 'snip': (SNIP.__getitem__, 8, 1, False, 'snip_windup'), 'clap_windup': (CLAP_UP.__getitem__, 2, 2, False, 'snip'), 'clap': (CLAP.__getitem__, 4, 1, False, 'clap_windup'),
           'dive': (DIVE.__getitem__, 8, 1, False, 'idle'), 'rise': (RISE.__getitem__, 7, 1, False, None), 'run': (run, 4, 1, True, None), 'skid': (SKID.__getitem__, 3, 1, False, 'run'),
           'slip': (slip, 4, 1, True, None), 'tumble': (TUMBLE.__getitem__, 3, 1, False, 'slip'), 'daze': (daze, 8, 1, True, None), 'right': (RIGHT.__getitem__, 4, 1, False, 'daze'), 'stuck': (stuck, 4, 2, True, None),
           'lens_windup': (LENS_UP.__getitem__, 4, 2, False, 'idle'), 'lens': (lens, 10, 5, False, 'lens_windup'), 'spent': (spent, 10, 2, False, 'lens'), 'funnel': (funnel, 12, 5, False, None), 'death': (DEATH.__getitem__, 9, 1, False, 'idle')}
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
