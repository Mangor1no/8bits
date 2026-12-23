"""The Gloomhound's animations, as poses of its skeleton: one set of poses drives all five views.

Timed at 12 drawings a second. A build-up is drawn on twos (each drawing held for two), the action itself on ones, with a
smear where the hound moves too fast to be seen: few drawings, each one pushed. Every action winds up the other way first,
swings past where it is going, and settles. The mane, the tail, the ears and the bell are not posed here beyond their
mood: they follow the body by themselves, late (skeleton.Pose, fire).

Plan before drawing: `python3 -m handdrawn.gloomhound --plan` draws every action as its shapes and the paths they travel.
"""
import math

from .skeleton import MIDDLE, Pose, near

TAU = 2 * math.pi
FPS = 12
ONE = 1000 / FPS                                    # a drawing on ones: 83 ms
WALK_SPEED, RUN_SPEED = 34, 118                     # px/s in the game: a planted paw slides back exactly this fast
STAND = dict(rf=(9.5, 0, 0), lf=(17, 0, 0), rh=(-19, 0, 0), lh=(-8, 0, 0))


def _breath(i):
    """In fast, held, out slowly."""
    beats = (0, .38, .78, .97, 1, .93, .78, .59, .4, .23, .1, .02)
    i %= 12
    a = int(i)
    return beats[a] + (beats[(a + 1) % 12] - beats[a]) * (i - a)


def idle(i):
    """A hunched, angry breath a second, drawn on twos: the chest leads, the hips and the head ride it late, an ear flicks."""
    b, h, l, t = _breath(2 * i), _breath(2 * i - 1.7), _breath(2 * i - 3.2), TAU * i / 6
    return dict(STAND, chest=(-.4 * b, -1.6 + 3 * b, -1.4 + 3.4 * b), hips=(.3, -.4 + .9 * h, -.6 * h), neck=-3 + 4 * h,
                head=-3 + 5 * l, jaw=1.5 + 4.5 * (1 - l), ears=(4, 4, 4, 26, -8, 5)[i], scap=(.8 * b, .8 * b),
                flow=i / 6, flare=.97 + .1 * b, tail=(6 * math.sin(t + .4), 4 * math.sin(t - .6)), swing=(1, math.sin(t - .3)),
                sway=(.8 * math.sin(t + .6), 0))


def _foot(phase, middle, duty, lift, heel):
    """A walking paw's (x, height, heel lift): planted for `duty` of the stride (phase 0: it lands), the heel peeling off at
    the end, then flicked forward, past its mark and back."""
    phase %= 1.0
    run = WALK_SPEED / FPS * 12 * duty
    if phase < duty:
        u = phase / duty
        return middle + run / 2 - run * u, 0, heel * max(0, (u - .6) / .4) ** 1.3
    u = (phase - duty) / (1 - duty)
    e = u * u * (3 - 2 * u) * 1.10 - .10 * u ** 6
    up = lift * math.sin(math.pi * min(1, u * 1.05)) ** .8 if u < .95 else 0
    return middle - run / 2 + run * e, up, heel * (1 - u) * 1.35 - 14 * u * u


def walk(i):
    """It stalks, one long stride a second: low, the head steady and forward, the shoulder blades sliding by turns, the
    hips rolling. It begins where its paws are closest to the stand, a foreleg just lifted: the game goes into it from there."""
    p, t = (i + 7) % 12 / 12, TAU * (i + 7) / 12
    hind, fore = (-15.5, .62, 6, 52), (13, .62, 7.5, 66)
    return dict(rh=_foot(p, *hind), rf=_foot(p - .25, *fore), lh=_foot(p - .5, *hind), lf=_foot(p - .75, *fore),
                hips=(0, -1.6 + 1.2 * math.cos(2 * t + .6), 2.2 * math.sin(2 * t)),
                chest=(1.5, -3.6 + 1.4 * math.cos(2 * t - .5), -3 + 2 * math.sin(2 * t + 1)),
                neck=-12 - 5 * math.sin(2 * t - .8), head=-2 + 5 * math.sin(2 * t - 1.6), jaw=3, ears=20,
                scap=(3.4 * math.cos(t - TAU * .25), 3.4 * math.cos(t - TAU * .75)), flow=p, wind=.16,
                tail=(-2 + 5 * math.sin(2 * t - .6), -16),
                swing=(2, math.tanh(1.9 * math.sin(t + .2)) / math.tanh(1.9)),          # it hangs at each end, and crosses fast
                sway=(2.2 * math.sin(t + .5), 2.4 * math.sin(t + 1.9)))


def _sway(poses, amount=1.0):
    return [dict(p, sway=(s * amount, -s * amount * .7)) for p, s in zip(poses, (1, .4, -.6, -1, -.4, .6))]


# a gallop: the forepaws have caught it, it gathers short and thick, the hind legs drive, it flies long and thin (the smear)
RUN = _sway([
    dict(hips=(9, 3, 20), chest=(-3, -1, -13), neck=11, head=3, jaw=5, ears=26, rf=(-1, 6, 70), lf=(7, 7, 62), rh=(9, 6, -10),
         lh=(16, 8, -14), scap=(-4, -3), stretch=.94, wind=.5, tail=(14, 16)),
    dict(hips=(8, -3, 14), chest=(-1, 3, -2), neck=2, head=0, jaw=6, ears=22, rf=(16, 14, 68), lf=(24, 15, 62), rh=(-1, 0, 0),
         lh=(8, .6, -4), scap=(0, 2), stretch=.97, wind=.6, tail=(4, 16)),
    dict(hips=(2, -1, 0), chest=(2, 7, 12), neck=-7, head=-3, jaw=9, ears=26, rf=(28, 15, 36), lf=(34, 14, 18), rh=(-10.8, 0, 14),
         lh=(-1.8, 0, 0), scap=(3, 4), stretch=1.05, wind=.75, tail=(6, 16)),
    dict(hips=(-4, 6, -11), chest=(4, 8, 6), neck=-8, head=-4, jaw=13, ears=34, rf=(36, 9, 4), lf=(41, 8, -4), rh=(-37, 6, 84),
         lh=(-30, 5, 78), scap=(5, 5), stretch=1.12, headlong=1.05, wind=1, flare=1.08, tail=(20, 20)),
    dict(hips=(-2, 8, -7), chest=(3, -1, -8), neck=5, head=-2, jaw=9, ears=28, rf=(22, 0, 0), lf=(32, .6, -6), rh=(-35, 15, 100),
         lh=(-27, 14, 96), scap=(3, 4), wind=.8, tail=(30, 18)),
    dict(hips=(5, 6, 8), chest=(1, -4, -14), neck=12, head=3, jaw=6, ears=22, rf=(12.2, 0, 14), lf=(22.2, 0, 0), rh=(-13, 13, 62),
         lh=(-4, 12, 40), scap=(-1, 1), stretch=.95, wind=.6, tail=(24, 16))])


def run(i):
    i = (i + 5) % 6                                 # (it begins with its forepaws on the ground, as he stands or walks)
    return dict(flow=i / 6 + .5, end_on=1 / 6, wag=18, speed=RUN_SPEED / FPS, streak=(.5, .6, .8, 1, .8, .6)[i], **RUN[i])


# the bite's wind-up fills the warning (650 ms): it sinks, coils and creeps back, teeth bared, its fire standing up, its tail
# only after it. (In the first of these it also gathers itself before a gallop: hound.gd)
COIL = [
    dict(hips=(-2, 0, -3), chest=(-3, -4, -6), neck=-4, head=2, jaw=6, ears=30, rf=(13, 0, 0), lf=(22, 4, 10), rh=(-19, 0, 0),
         lh=(-9, 0, 0), scap=(1, 2), bristle=.35, tail=(5, 0)),
    dict(hips=(-5, -1, -11), chest=(-8, -9, -14), neck=0, head=9, jaw=17, ears=56, rf=(18, 0, -4), lf=(27, 0, -4), rh=(-18, 0, 8),
         lh=(-10, 0, 4), scap=(5, 6), bristle=.85, flare=1.12, tail=(38, 8), sway=(1.4, -1)),
    dict(hips=(-6.5, -1.5, -13), chest=(-10, -10, -15), neck=0, head=11, jaw=22, ears=60, rf=(18, 0, -4), lf=(27, 0, -4),
         rh=(-18, 0, 14), lh=(-10, 0, 10), scap=(5, 6), bristle=1, flare=1.2, tail=(46, 2), sway=(-1.4, 1)),
    dict(hips=(-8.5, -1, -16), chest=(-12, -10.6, -16), neck=1, head=15, jaw=12, ears=64, rf=(18, 0, -4), lf=(27, 0, -4),
         rh=(-18, 0, 22), lh=(-10, 0, 18), scap=(5, 6), bristle=1.1, flare=1.24, stretch=.96, tail=(56, -6))]


def attack_windup(i):
    return dict(flow=i / 4, wag=20, **COIL[i])


# the bite: the launch, THE SMEAR, the jaws, THE SNAP (the hit), the rebound with a shake of the head, back. (It springs into its
# lunge in the first of these, and brakes out of its gallop in the last two: hound.gd)
BITE = [
    dict(hips=(-4, -2, 0), chest=(-1, 4, 13), neck=-5, head=6, jaw=28, ears=40, rf=(13, 9, 48), lf=(19, 10, 36), rh=(-20, 0, 24),
         lh=(-12, 0, 18), scap=(3, 3), stretch=1.07, bristle=.6, wind=.35, flare=1.15, tail=(14, 22)),
    dict(hips=(1, 5, 17), chest=(9, 14, 14), neck=-7, head=3, jaw=42, ears=34, rf=(37, 20, 30), lf=(43, 23, 12), rh=(-27, 0, 72),
         lh=(-19, 1, 64), scap=(5, 5), stretch=1.2, headlong=1.1, wind=1, flare=1.25, tail=(10, 84),
         streak=.9),
    dict(hips=(8, 11, 2), chest=(13, 9, -1), neck=-8, head=-8, jaw=54, ears=30, rf=(41, 8, 6), lf=(45, 8, 0), rh=(-20, 12, 96),
         lh=(-12, 11, 90), scap=(5, 5), stretch=1.1, headlong=1.04, wind=.9, flare=1.1, tail=(16, 40)),
    dict(hips=(11, 8, -15), chest=(13, -7, -17), neck=5, head=-26, jaw=0, ears=36, rf=(33, 0, 0), lf=(40, 0, 0), rh=(-8, 11, 66),
         lh=(0, 10, 54), scap=(4, 5), stretch=.93, wind=.15, flare=1.15, tail=(48, 10), sway=(2, 0)),
    dict(hips=(9, 0, -5), chest=(9, -6, -11), neck=2, head=-12, jaw=7, ears=40, rf=(27, 0, 0), lf=(35, 0, 0), rh=(-9, 0, 0),
         lh=(-1, 0, 0), scap=(3, 4), stretch=.97, flare=1.05, tail=(22, 0), sway=(-2.4, .8)),
    dict(hips=(2, .8, 1), chest=(1, 1.4, 4), neck=-3, head=3, jaw=4, ears=10, rf=(12, 3, 22), lf=(19, 0, 0), rh=(-17, 2.4, 14),
         lh=(-8, 0, 0), scap=(0, 1), bristle=.29, tail=(-4, -10), sway=(.8, 0))]


def attack(i):
    return dict(flow=min(i, 4) / 6, wag=20, bites=True, **BITE[i])                  # (a sixth on, the last one's licks stand level: a cushion)


# the howl's wind-up: it sits back and draws its breath, the head tucked under, its fire sucked in and burning low
SIT = dict(rh=(-1, 0, -52), lh=(4, 0, -52), eye='shut')              # on its haunches, the hocks on the ground


def _sit(**kw):
    return {**STAND, **SIT, **kw}


INHALE = [
    dict(STAND, hips=(0, -3, 4), chest=(-2, -2, -1), neck=-14, head=-18, jaw=2, ears=26, rh=(-13, 0, -10), lh=(-3, 0, -10), flare=.9, bristle=-.2,
         tail=(-4, 10)),
    _sit(hips=(1, -10, 14), chest=(-5, -5, 6), neck=-34, head=-44, ears=46, flare=.74, dim=.5, bristle=-.35, tail=(-10, 26)),
    _sit(hips=(1, -11, 17), chest=(-6, -3, 10), neck=-42, head=-54, ears=52, flare=.62, dim=.5, bristle=-.4, tail=(-10, 30)),
    _sit(hips=(0, -11.5, 19), chest=(-7.5, -1.4, 13), neck=-47, head=-62, ears=58, flare=.54, dim=.5, bristle=-.45, stretch=.96, tail=(-10, 36))]


def howl_windup(i):
    return dict(flow=i / 4, wag=30, **INHALE[i])


# the howl: the chest leads, THE SMEAR, thrown past the sky, a settle, THE BURST (the hit), a quiver, the release while he still
# sits, up. Its tail is pressed flat as the head flies up, dips, whips up with the burst and sinks last (he sits: the first 28
# degrees of its lift only level it)
HOWL = [
    _sit(hips=(2, -12, 24), chest=(-5, 2, 24), neck=-30, head=-26, jaw=2, ears=40, flare=.8, bristle=-.5, tail=(-4, 20)),
    _sit(hips=(3, -12.5, 28), chest=(-2, 2.4, 30), neck=6, head=36, jaw=18, ears=30, rf=(9.5, 0, 14), lf=(17, 0, 10), flare=.95,
         stretch=1.08, headlong=1.2, tail=(6, -30)),
    _sit(hips=(3, -13, 31), chest=(-4, 4.6, 38), neck=30, head=88, jaw=44, ears=36, rf=(9.5, 0, 30), lf=(16, 0, 30), flare=.95,
         stretch=1.05, tail=(17, -16)),
    _sit(hips=(3, -13, 28), chest=(-3, 1.6, 30), neck=17, head=60, jaw=26, ears=44, flare=.95, bristle=.1, tail=(8, 8), wag=24),
    _sit(hips=(3, -13, 29), chest=(-3, 3.4, 34), neck=25, head=76, jaw=38, ears=50, rf=(9.5, 0, 12), lf=(16.5, 0, 12), flare=1.7,
         bristle=.6, tail=(88, -50), wag=46),
    _sit(hips=(3, -13, 28), chest=(-3, 2.2, 31), neck=21, head=68, jaw=31, ears=50, flare=1.44, bristle=.45, tail=(50, 14), wag=40),
    _sit(hips=(3, -12, 25), chest=(-2, 1.6, 25), neck=8, head=38, jaw=15, ears=30, flare=1.2, bristle=.2, tail=(44, -10), wag=38),
    dict(STAND, hips=(2, -5, 9), chest=(-2, -.6, 8), neck=-7, head=0, jaw=4, ears=10, rh=(-12, 0, -14), lh=(-3, 0, -14), flare=1.08,
         tail=(34, -10))]


def howl(i):
    return {'flow': i / 8, 'wag': 30, **HOWL[i]}


# beaten: the blow throws it up and back, it hangs there; THE SMEAR as it drops, the chest hits first and flattens, then the
# hips while the chest springs back; the head lifts once more and comes to rest on its paws, its fire guttering
FALL = [
    dict(hips=(-4, -3, 4), chest=(-5, 5, 17), neck=8, head=24, jaw=34, ears=46, rf=(16, 9, 30), lf=(20, 5, 14), rh=(-19, 0, 0),
         lh=(-9, 0, 0), stretch=1.05, flare=1.25, bristle=.5, tail=(-6, 20)),
    dict(hips=(-6, -5, 20), chest=(-9, 13, 36), neck=16, head=66, jaw=40, ears=50, rf=(17, 24, 66), lf=(23, 21, 44), rh=(-19, 0, 0),
         lh=(-9, 0, 0), stretch=1.08, headlong=1.06, flare=1.3, bristle=.3, tail=(6, 10)),
    dict(hips=(-5, -4, 17), chest=(-7, 12, 31), neck=12, head=52, jaw=28, ears=26, rf=(15, 19, 80), lf=(21, 16, 70), rh=(-19, 0, 0),
         lh=(-9, 0, 0), flare=1.1, tail=(10, 4)),
    dict(hips=(2, 2, -14), chest=(6, -5, -30), neck=30, head=12, jaw=26, ears=-12, rf=(18, 0, 88), lf=(26, 0, 80), rh=(-20, 0, 30),
         lh=(-10, 0, 22), stretch=1.1, headlong=1.06, bristle=.3, tail=(34, 14)),
    dict(hips=(4, -.6, -9), chest=(7, -13.4, -10), neck=-52, head=-8, jaw=2, ears=-10, rf=(36, 0, -50), lf=(42, 0, -50), rh=(-19, 0, 20),
         lh=(-9, 0, 12), stretch=1.06, headlong=1.05, flare=.85, dim=.4, tail=(58, 0)),
    dict(hips=(2, -14.6, 0), chest=(6, -9.6, 4), neck=-30, head=8, jaw=5, ears=26, rf=(36, 0, -50), lf=(42, 0, -50), rh=(-7, 0, -52),
         lh=(-1, 0, -52), stretch=1.05, flare=.7, dim=.4, tail=(-4, 24)),
    dict(hips=(1, -13.4, 2), chest=(5, -11, 1), neck=-36, head=2, jaw=2, ears=44, rf=(36, 0, -50), lf=(42, 0, -50), rh=(-7, 0, -52),
         lh=(-1, 0, -52), flare=.52, dim=.5, bristle=.4, tail=(-8, 20)),
    dict(hips=(1, -14, 1), chest=(5, -11.6, -2), neck=-52, head=-4, ears=58, rf=(36, 0, -50), lf=(42, 0, -50), rh=(-7, 0, -52),
         lh=(-1, 0, -52), flare=.4, dim=1, bristle=.8, tail=(-12, 30), eye='asleep')]


def death(i):
    return {'eye': 'shut', 'flow': i / 8, 'wag': 26, **FALL[i]}


# action: (its poses, how many drawings, how many twelfths of a second each, whether it loops, what comes before it)
ACTIONS = {'idle': (idle, 6, 2, True, None), 'walk': (walk, 12, 1, True, None), 'run': (run, 6, 1, True, None),
           'attack_windup': (attack_windup, 4, 2, False, 'idle'), 'attack': (attack, 6, 1, False, 'attack_windup'),
           'howl_windup': (howl_windup, 4, 2, False, 'idle'), 'howl': (howl, 8, 1, False, 'howl_windup'),
           'death': (death, 8, 1, False, 'idle')}
_made = {}


# the poses that he holds: from, to, and the turn that his head is drawn at there, one that leaves its nose round
HELD = {'idle': (0, 6, -2), 'walk': (0, 12, -2), 'run': (0, 6, -2), 'attack_windup': (1, 4, 11)}
LITTLE = 15                                         # degrees


def hold(held, look):
    """What turns only a little all through these poses does not turn at all, it moves, as a pixel artist nods a head: drawn anew
    at every degree of it, his brow and his lip swam over his face at each breath. It moves by whole pixels, rounded from the
    middle of its way: a part that hardly moved would twitch, if it stood on the edge between two of them."""
    drawn = [{} for _ in held]
    for part, (x, z) in MIDDLE.items():
        turns = [{'hips': p.hips[2], 'chest': p.chest[2], 'neck': p.neck_turn, 'head': p.head}[part] for p in map(Pose.solve, held)]
        if max(turns) - min(turns) > LITTLE:
            continue
        way = [[a - b for a, b in zip(p.f[part](x, z), (x, z))] for p in held]
        half = [(min(d) + max(d)) / 2 for d in zip(*way)]
        for q, at in zip(drawn, way):
            q[part] = look if part == 'head' else sum(turns) / len(turns), [near(m) + near(d - m) for d, m in zip(at, half)]
    for p, q in zip(held, drawn):
        p.drawn, p.solved = q, False


def poses(action):
    """The action's poses, each knowing the ones before it."""
    if action not in _made:
        make, n, _, loop, after = ACTIONS[action]
        ps = [Pose(**make(i)) for i in range(n)]
        if action in HELD:
            start, end, look = HELD[action]
            hold(ps[start:end], look)
        lead = [] if loop else poses(after)
        for i, p in enumerate(ps):
            p.before = [ps[(i - k) % n] for k in range(1, 5)] if loop else ([ps[i - k] for k in range(1, i + 1)] + lead[::-1])[:4]
        _made[action] = ps
    return _made[action]
