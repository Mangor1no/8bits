"""The frost wolf: heavier than the others, and it has lain out in the snow for so long that the ice grows out of its back. Where it breathes the ground goes white."""
from . import wolf
from .drawing import COAT, PALE, TAU, Frame, loft, math, near, ramp, ring, skin, sprout, tail
from .poses import MS, _with, breath, chain, ends, gallop, hurt, standing, trot
from .wolf import BUILD, TRUNK

PAL = {**ramp('abcdef', '#182442', '#2A426C', '#45699A', '#6F9AC4', '#A2C6E0', '#DAEEF8'), **ramp('klmnp', '#536A8C', '#86A2BE', '#B6CEE0', '#E2F0F8', '#FFFFFF'), **ramp('qrstu', '#7A2346', '#B83A5A', '#E0667A', '#F49AA0', '#FFD2CC'),
       **ramp('wxyz', '#121A32', '#1F2E50', '#33497A', '#55709E'), **ramp('1234', '#1F3A30', '#2F6A3E', '#58A04A', '#A8D468'), **ramp('BCDE', '#2C7FA6', '#58BEDA', '#A2ECF4', '#F2FFFF')}
SPEED = 42
THINGS = ('sprout',)
STAND = standing(BUILD, nod=14, feet=((.9, 0, 0, 0), (-1.1, 0, 0, 0), (-1.0, 0, 0, 0), (1.3, 0, 0, 0)))
ICE = (4.6, 14, 5.6, 1.7, 22), (2.0, -12, 8.2, 2.2, 8), (-1.2, 12, 7.4, 2.0, -8), (-3.8, -10, 5.4, 1.6, -20), (-6.2, 6, 3.8, 1.3, -32)


def crystals(e, pose):
    """Ice, all down its spine: each a spike with edges, light on the side that has the light, and a glint that wanders over them from neck to tail."""
    for i, (t, a, high, r, steep) in enumerate(ICE):
        q, w = skin(pose, TRUNK, t, a, -.9)
        f = pose.body()
        s, c = math.sin(math.radians(-steep)), math.cos(math.radians(steep))
        up = tuple(c * p + s * v for p, v in zip(w, f.f))
        d = math.hypot(*up)
        up = tuple(v / d for v in up)
        g = Frame(q, up, f.r, tuple(-v for v in (up[1] * f.r[2] - up[2] * f.r[1], up[2] * f.r[0] - up[0] * f.r[2], up[0] * f.r[1] - up[1] * f.r[0])))
        g = Frame(q, tuple(-v for v in g.u), f.r, up)
        h = high * (1 + .15 * pose.bristle)
        lit = int((pose.flow * 6 + .5) % 6) == i
        e.lay('ice' if i % 2 else 'more ice', loft(e, g, [ring(t_, k * r, k * r, k * r, n=5) for t_, k in ((0, .9), (.55 * h, 1), (.8 * h, .55), (h, .1))], e.body_snap, hard=True), lambda s, lit=lit, h=h: 'E' if lit and s.t > .3 * h and s.light > .0 else 'EDCB'[(s.light < .72) + (s.light < .2) + (s.light < -.35)])


def draw(e, pose):
    if pose.melt > 1:
        if pose.grown:
            sprout(e, pose, GROWS[int(pose.grown) - 1])
        return
    wolf.front(e, pose)
    wolf.face(e, pose)
    wolf.ruff(e, pose, lambda s: PALE(s, .15), long=1.1, rise=pose.bristle)
    tail(e, pose, (-7.6, 0, 1.6), -34, 10.0, (1.3, 2.3, 2.9, 2.5, .8), lambda s: PALE(s, .1) if s.t > .66 + .08 * math.sin(.06 * s.a) else COAT(s, -.05), curl=9, sway=7)
    crystals(e, pose)


GROWS = (('.....', '.....', '..3..', '..2..'),
         ('.....', '.2...', '.32..', '.n.2.', '...2.'),
         ('..2..', '.3.2.', 'nn.2.', 'pnn2.', '3.32.', '.3232', '..2..'))


def howls():
    """It breathes in with its nose to the ground, and every spike on its back stands up (2); its head flies up (1), and it howls (2, over and over); then it comes down again (1)."""
    s = STAND
    on = dict(eyes='shut', bristle=1, feet=wolf.WIDE)
    return [
        _with(s, at=(-.8, 0, -1.0), lean=10, neck=-36, nod=34, ears=.5, bristle=.5, eyes='low', feet=wolf.WIDE, flow=.1, tail=(-8, 0, 0)),
        _with(s, at=(-1.6, 0, -1.8), lean=14, neck=-52, nod=46, ears=.8, bristle=1, eyes='shut', feet=wolf.WIDE, flow=.25, tail=(-16, 0, 0), wind=(.2, 0, -.2)),
        _with(s, at=(-.6, 0, 1.0), lean=-14, neck=44, nod=-58, jaw=30, ears=1, flow=.4, tail=(-22, 0, 0), wind=(-.3, 0, -.9), **on),
        _with(s, at=(-1.0, 0, .2), lean=-17, neck=40, nod=-64, jaw=26, ears=1, flow=.5, tail=(-14, 8, 0), **on),
        _with(s, at=(-1.0, 0, .5), lean=-16, neck=42, nod=-62, jaw=32, ears=1, flow=.75, tail=(-14, -8, 0), **on),
        _with(s, at=(-.4, 0, -.3), lean=-2, neck=10, nod=-4, jaw=6, ears=.4, bristle=.4, eyes='low', feet=wolf.WIDE, flow=.95)]


def actions():
    bite, howl = wolf.bites(STAND), howls()
    return {
        'idle': (wolf.watches(STAND), 167), 'walk': (trot(_with(STAND, feet=None), SPEED, high=2.6, bob=.9), MS), 'run_windup': (chain(wolf.snarls(STAND), STAND, loop=True), 100), 'run': (wolf.runs_(STAND), 70),
        'bite_windup': (chain(bite[:2], STAND), 140), 'bite': (chain(bite[2:], bite[1]), MS), 'howl_windup': (chain(howl[:2], STAND), 240),
        'howl': (chain([howl[2], howl[3], howl[4], howl[3], howl[4], howl[5]], howl[1]), 110), 'hurt': (hurt(STAND), MS), 'death': (ends(STAND, GROWS), 110)}


RUN = dict(tell=480, wind='run_windup', play='run', loop=1, does='runs', shape='lane', len=140, w=19, run=430, dmg=24, push=12, trail='mob-snowrun', ms=520)
HOWL = dict(tell=560, wind='howl_windup', play='howl', does='rolls', shape='ring', r=96, first=36, w=14, n=2, gap=420, roll=620, dmg=28, push=10, fx='mob-howl', shake=1, ms=1080)
FIGHT = dict(name='Frost wolf', role='Rusher', hp=1100, game_hp=36, speed=SPEED, r=8, top=23, rest=[900, 1500], shade=[13, 7], glow=.4, moves=[
    dict(id='howl', name='Frost Howl', far=110, near=0, every=[5600, 8200], beats=[HOWL],
         says=['its nose goes down to the snow, and every spike on its back stands up; all round it is red, but for a small ring at its feet', 'it howls, and the cold rolls out over the ground, twice, with ice behind it: 28', 'run in to it, there it is safe, and it has its head in the air; or Step through each ring']),
    dict(id='run', name='Snow Run', far=160, near=50, every=[3600, 5400], beats=[RUN],
         says=['its hackles go up; a red lane through Lio', 'it is through, and it snows upwards behind it: 24']),
    dict(id='bite', name='Bite', far=36, near=0, every=[0, 0], beats=[dict(tell=360, wind='bite_windup', play='bite', does='strike', shape='disc', at=19, r=19, go=10, dmg=26, push=10, fx='mob-frostbite', shake=1, ms=480)],
         says=['its head goes back, jaws open', 'they snap shut on the red spot: 26', 'any blow stops it'])],
    card=dict(where='Frostpeak: the high passes', group=2, look='It waited for somebody on the pass, longer than a wolf should. Ice has grown along its back in spikes, its coat has gone the blue of the glacier, and when it howls it still leaves a gap, in case there is an answer.'))
