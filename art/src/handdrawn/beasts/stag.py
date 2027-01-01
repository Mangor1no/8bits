"""The rot stag: it stood still in the wood for so long that the wood began to grow on it. Moss down its back, a row of toadstools on its rump, and antlers like a dead tree."""
from .drawing import COAT, DARKS, LEAF, PALE, Build, Frame, dabs, ear, embers, fur, hose, limb, loft, mass, math, nape, ramp, ring, rod, skin, skull, sprout, tail, trunk
from .poses import MS, _with, breath, chain, ends, gallop, hurt, standing, trot

PAL = {**ramp('abcdef', '#211A2E', '#392C42', '#594456', '#7D6069', '#A4857F', '#CFB39C'), **ramp('klmnp', '#4E4250', '#7F6E74', '#B3A096', '#DCCDB6', '#F6ECD6'), **ramp('qrstu', '#5E1E34', '#96303C', '#CC5544', '#EC8E62', '#FFD8AC'),
       **ramp('wxyz', '#1B1426', '#2E2236', '#473648', '#66505C'), **ramp('1234', '#1E3430', '#33583A', '#5F8A40', '#A3C258'), **ramp('FGHI', '#40343E', '#6E5A56', '#A68C74', '#DCC8A2')}
BUILD = Build(high=11.2, half=7.4, fore=(4.8, 2.3, -2.0, 4.2, 4.6), hind=(-5.0, 2.4, -1.2, 4.6, 5.0), neck=(5.4, 2.0, 46, 5.8), stand=((5.0, 2.2), (-5.6, 2.3)), ankle=1.0)
TRUNK = ((-8.2, .8, .8, .8, .2), (-7.3, 3.2, 3.0, 3.0, .2), (-4.8, 4.0, 3.7, 3.8, .1), (-1.4, 3.8, 3.5, 3.6), (1.8, 4.1, 3.9, 3.9), (4.8, 4.5, 4.1, 3.9), (6.8, 3.2, 3.2, 3.0), (7.7, .8, .8, .8))
HEAD = ((-2.6, 1.6, 1.4, 1.7), (-1.8, 2.6, 2.2, 2.6), (0, 2.8, 2.4, 2.9), (1.8, 2.3, 2.1, 2.4), (3.6, 1.6, 1.8, 1.8), (5.6, 1.4, 1.6, 1.6), (6.8, 1.2, 1.3, 1.4), (7.2, .6, .7, .7))
SPEED = 38
THINGS = ('sprout',)
STAND = standing(BUILD, nod=20, feet=((1.0, 0, 0, 0), (-1.2, 0, 0, 0), (-1.1, 0, 0, 0), (1.3, 0, 0, 0)))


def hide(s):
    if s.p[0] > 1.9 + .9 * math.sin(1.3 * s.t) + .5 * math.sin(.09 * s.a):
        return LEAF(s, -.05 + 1.4 * fur(s))
    return PALE(s, -.1) if s.t < -6.6 and s.p[0] < 1.4 else COAT(s, fur(s) - (.3 if s.p[0] < -2.4 else .02))


BEAM = (-.2, 1.2, 2.0), (-2.8, 3.8, 3.4), (-5.0, 6.0, 6.6)                       # out, back and up to where it forks: a point ahead, one outward, one back, so that whoever looks sees a fork
TINES = ((-.9, 1.9, 2.5), (3.2, 2.6, 5.4)), ((-5.0, 6.0, 6.6), (-1.4, 4.4, 11.4)), ((-5.0, 6.0, 6.6), (-4.8, 9.8, 9.4)), ((-5.0, 6.0, 6.6), (-9.0, 6.4, 9.8))


def antlers(e, pose):
    """With no points to be seen from ahead and from behind they were the horns of a goat. From the side there is one: the other right behind it made a black comb of the two."""
    for side in (1, -1):
        if abs(e.facing) == 2 and side * e.facing < 0:
            continue
        at = lambda q: e.head(q[0], side * q[1], q[2])
        part = 'antlers' if side > 0 else 'other antlers'
        e.lay(part, hose(e, [at(q) for q in BEAM], [1.15, 1.0, .8], e.head.f, e.head_snap, n=8), lambda s: 'IHGF'[(s.light < .7) + (s.light < .1) + (s.light < -.4)])
        for a, b in TINES:
            e.lay(part, hose(e, [at(a), at(b)], [.75, .3], e.head.f, e.head_snap, n=8), lambda s: 'IHG'[(s.light < .5) + (s.light < -.1)])


STOOLS = (-4.6, 24, 3.0, 2.6), (1.0, -20, 2.0, 1.8), (-6.8, -40, 1.7, 1.5)


def toadstools(e, pose):
    for t, a, high, r in STOOLS:
        q, w = skin(pose, TRUNK, t, a, -.3)
        top = tuple(p + high * v for p, v in zip(q, w))
        e.lay('stool', rod(e, q, top, ((0, .75), (1, .65)), e.body_snap, n=6), lambda s: 'n' if s.light > 0 else 'm')
        cap = [ring(z * r, k * r, k * r, k * r, n=12) for z, k in ((-.12, .7), (0, 1), (.3, .92), (.62, .62), (.8, .2))]
        e.lay('stool', loft(e, Frame(top), cap, e.body_snap), lambda s, r=r: 'm' if s.cap < 0 or s.t < -.05 * r else 'tsrq'[(s.light < .8) + (s.light < .3) + (s.light < -.2)])


def draw(e, pose):
    if pose.melt > 1:
        if pose.grown:
            sprout(e, pose, GROWS[int(pose.grown) - 1])
        return
    trunk(e, pose, TRUNK, hide)
    tail(e, pose, (-8.0, 0, 2.4), -38, 3.6, (.9, 1.5, 1.2, .3), lambda s: PALE(s, .1), turns=3, curl=10)
    nape(e, pose, ((4.0, 3.2), (3.1, 2.4), (2.3, 2.0)), lambda s: LEAF(s, -.1 + fur(s)) if s.p[0] < -.55 - .5 * s.t else PALE(s, -.1) if s.p[0] > .5 else COAT(s, fur(s)), back=2.4)
    for side in (1, -1):
        mass(e, pose, (-4.8, side * 2.1, .2), (3.1, 2.0, 3.9), lambda s: COAT(s, .02 + .6 * fur(s)))
        mass(e, pose, (4.4, side * 2.2, .2), (2.5, 1.9, 4.0), lambda s: COAT(s, .02 + .6 * fur(s)))
    for n in range(4):
        limb(e, pose, n, (2.0, 1.25, .95) if n < 2 else (2.5, 1.3, .95), lambda s: COAT(s, -.06 + .5 * fur(s)), lambda s: 'x' if s.light > -.2 else 'w', shoe=(1.6, 1.15, 1.5), sock=(.25, lambda s: DARKS(s, .15)))
    skull(e, pose, HEAD, lambda s: 'x' if s.cap > 0 else PALE(s, -.05) if s.t > 4.6 or s.p[0] < -1.2 else COAT(s, .0))
    for side in (1, -1):
        ear(e, pose, side, (-1.3, 2.0, 1.4), (-.35, 1, .25), 4.4, 1.5, lambda s: 'k' if s.p[0] > .1 else COAT(s, -.1), back=(-.9, .5, -.1))
    antlers(e, pose)
    toadstools(e, pose)
    dabs(e, e.head(7.0, 0, .2), ('w',) if abs(e.facing) > 1 else ('ww',), 'head')
    embers(e, pose, at=(1.9, 2.5, .8), quarter=.2)


GROWS = (('.....', '.....', '..3..', '..2..'),
         ('..4..', '.43..', '..32.', '..2..', '..2..'),
         ('.44..', '4..3.', '.43.4', '..3.3', '3.232', '.32..', '..2..'))


def idle_():
    """It lifts its head, listens to one side, and its tail goes."""
    return breath(STAND, 6, .6, nod=[20, 18, 14, 14, 18, 21], look=[0, 0, 14, 16, 4, 0], flick=[0, 0, .3, 0, -.35, 0], tail=[(0, 0, 0), (26, 10, 0), (6, -14, 0), (30, 12, 0), (0, 0, 0), (0, 0, 0)])


DOWN = dict(neck=-60, nod=74, ears=.9, eyes='wide')


def lowers():
    """Its antlers come down until they point at him, and it tears at the ground with one hoof: again and again, till it goes."""
    s = _with(STAND, lean=7, at=(-1.6, 0, -.8), tail=(40, 0, 0), **DOWN)
    hoof = ((2.4, 0, 1.6, 16), (4.2, 0, 2.4, 26), (1.0, 0, 0, -6), (-2.4, 0, .2, -26))
    return [_with(s, at=(-1.6 - .5 * (i == 2), 0, -.8 - .3 * (i == 2)), nod=74 + 4 * (i == 2), feet=(h, (-1.2, 0, 0, 0), (-2.4, 0, 0, 0), (1.4, 0, 0, 0)), flow=i / 4, wind=(.2, 0, .1)) for i, h in enumerate(hoof)]


def charges():
    return gallop(_with(STAND, **{**DOWN, 'neck': -54, 'nod': 68}, feet=None), far=1.15, high=1.1, nod=0, ears=1, tail=(46, 0, 0))


def sweeps():
    """Antlers down and far round to its right (2); they go through to its left in one drawing (1, a smear), past it (1), and its head comes up again (2)."""
    s = STAND
    wide = ((1.8, .8, 0, 0), (-.8, -.8, 0, 0), (-1.6, .5, 0, 0), (1.4, -.5, 0, 0))
    low = dict(eyes='wide', ears=.9, feet=wide)
    return [
        _with(s, at=(-.8, .4, -.4), turn=10, lean=5, neck=-40, nod=50, look=34, cock=8, flow=.1, tail=(20, -20, 0), **low),
        _with(s, at=(-1.6, .8, -1.0), turn=20, lean=9, neck=-56, nod=66, look=52, cock=14, flow=.25, tail=(36, -36, 0), wind=(.3, 0, .1), **low),
        _with(s, at=(3.0, .2, -.6), turn=-6, lean=10, long=1.6, neck=-60, nod=76, look=-8, cock=0, flow=.4, tail=(10, 30, 0), wind=(-.8, 1.4, 0), **low),
        _with(s, at=(2.4, -.8, -.4), turn=-24, lean=6, neck=-52, nod=62, look=-58, cock=-16, flow=.5, tail=(6, 40, 0), wind=(0, .9, .2), **low),
        _with(s, at=(1.6, -.5, 0), turn=-16, lean=2, neck=-26, nod=40, look=-36, cock=-8, flow=.7, feet=wide, tail=(0, 16, 0)),
        _with(s, at=(.5, -.2, 0), turn=-5, neck=-8, nod=26, look=-10, flow=.9)]


def actions():
    cut = sweeps()
    return {
        'idle': (idle_(), 167), 'walk': (trot(_with(STAND, feet=None), SPEED, n=8, high=3.4, bob=.8, nod=3), MS), 'run_windup': (chain(lowers(), STAND, loop=True), 110), 'run': (charges(), MS),
        'sweep_windup': (chain(cut[:2], STAND), 190), 'sweep': (chain(cut[2:], cut[1]), MS), 'hurt': (hurt(STAND), MS), 'death': (ends(STAND, GROWS), 110)}


CHARGE = dict(tell=700, wind='run_windup', play='run', loop=1, does='runs', shape='lane', len=200, w=24, run=560, dmg=34, push=24, trail='mob-charge', shake=2, ms=640, steady=1)
FIGHT = dict(name='Rot stag', role='Antlers', hp=1700, game_hp=54, speed=SPEED, r=9, top=27, rest=[900, 1500], shade=[13, 7], glow=.4, moves=[
    dict(id='charge', name='Antler Charge', far=190, near=52, every=[3800, 5600], beats=[CHARGE],
         says=['its antlers go down until they point at him, and one hoof tears at the ground; a red lane, as broad as they are', 'it is at the other end of it before one can look: 34', 'sideways out of the lane, and after it: it has to turn round first']),
    dict(id='sweep', name='Antler Sweep', far=42, near=0, every=[0, 0], beats=[dict(tell=520, wind='sweep_windup', play='sweep', does='strike', shape='fan', r=44, half=86, go=12, dmg=28, push=18, fx='mob-antlers', shake=1, ms=560)],
         says=['its head goes down and far round to its right', 'the antlers rake all that is red before it: 28', 'step back, or stand at its flank: there it has no points'])],
    card=dict(where='Mossback Hills: the Stag Wood; the forest round the Thornwall', group=2, look='It lay down in the moss, and the moss did not mind. By now it has gone green along its back, toadstools have come up there, and lichen hangs in its antlers like lace. It still carries its head as a king does.'))
