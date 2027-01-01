"""The gloom wolf: one of the pack. Violet, a ruff the grey of old smoke, and its tail has begun to come apart: what trails behind it is only smoke. It bites and is gone before one has turned round."""
from . import wolf
from .drawing import COAT, PALE, TAU, ball, math, near, ramp, sprout, tail
from .poses import MS, _with, breath, chain, ends, gallop, hurt, standing, trot
from .wolf import BUILD

PAL = {**ramp('abcdef', '#1C1433', '#302154', '#4C347C', '#6E4FA6', '#9473CA', '#C2A6EA'), **ramp('klmnp', '#3A3452', '#5F5978', '#8D86A4', '#BDB6CE', '#F1ECF8'), **ramp('qrstu', '#7A2346', '#B83A5A', '#E0667A', '#F49AA0', '#FFD2CC'),
       **ramp('wxyz', '#150F24', '#251A3C', '#3B2C58', '#5A4878'), **ramp('1234', '#1F3A30', '#2F6A3E', '#58A04A', '#A8D468'), **ramp('BCDE', '#2A3C86', '#466CC4', '#78A0EC', '#C4DCFF')}
SPEED = 44
THINGS = ('sprout',)
STAND = standing(BUILD, nod=14, feet=((.9, 0, 0, 0), (-1.1, 0, 0, 0), (-1.0, 0, 0, 0), (1.3, 0, 0, 0)))


def brush(e, pose):
    """Its tail: as it goes on it gets paler, and the end of it is smoke: puffs that come loose, one after the other."""
    pts = tail(e, pose, (-7.6, 0, 1.6), -30, 10.5, (1.2, 2.0, 2.5, 2.3, 1.4), lambda s: PALE(s, -.05) if s.t > .62 + .08 * math.sin(.06 * s.a) else COAT(s, -.08), curl=8, sway=8)
    a, b = pts[-2], pts[-1]
    w = tuple(q - p for p, q in zip(a, b))
    for i in range(3):
        k = (pose.flow + i / 3) % 1
        q = tuple(p + (.5 + 2.6 * k) * v + d for p, v, d in zip(b, w, (0, .8 * math.sin(TAU * k + 2 * i), 2.4 * k)))
        r = (1.7, 1.25, .8)[i] * (1.15 - .75 * k)
        if r > .5:
            e.lay('smoke', ball(e, q, r, e.body_snap, n=10), lambda s: 'nml'[(s.light < .5) + (s.light < -.1)])


def draw(e, pose):
    if pose.melt > 1:
        if pose.grown:
            sprout(e, pose, GROWS[int(pose.grown) - 1])
        return
    wolf.front(e, pose)
    wolf.face(e, pose)
    wolf.ruff(e, pose, lambda s: PALE(s, .0), rise=pose.bristle)
    brush(e, pose)


GROWS = (('.....', '.....', '..3..', '..2..'),
         ('.....', '..33.', '.3.2.', '...2.', '..2..'),
         ('..33.', '.C3.2', 'CDC.2', 'B.B2.', '.3.2.', '..32.', '..2..'))


def actions():
    bite = wolf.bites(STAND)
    return {
        'idle': (wolf.watches(STAND), 167), 'walk': (trot(_with(STAND, feet=None), SPEED, high=2.6, bob=.9), MS), 'run_windup': (chain(wolf.snarls(STAND), STAND, loop=True), 100), 'run': (wolf.runs_(STAND), 70),
        'bite_windup': (chain(bite[:2], STAND), 140), 'bite': (chain(bite[2:], bite[1]), MS), 'hurt': (hurt(STAND), MS), 'death': (ends(STAND, GROWS), 110)}


RUN = dict(tell=460, wind='run_windup', play='run', loop=1, does='runs', shape='lane', len=140, w=18, run=430, dmg=20, push=10, trail='mob-smokerun', ms=470)
FIGHT = dict(name='Gloom wolf', role='Rusher', hp=650, game_hp=21, speed=SPEED, r=7, top=20, rest=[800, 1400], shade=[13, 6], glow=.4, moves=[
    dict(id='run', name='Through Him', far=160, near=46, every=[3400, 5200], beats=[RUN, dict(RUN, tell=300)],
         says=['its hackles go up and it bares its teeth; a red lane through Lio', 'it runs right through him: 20, leaves its smoke lying there, turns round and comes back', 'out of the lane, both times; then it stands with its flank to him']),
    dict(id='bite', name='Bite', far=34, near=0, every=[0, 0], beats=[dict(tell=340, wind='bite_windup', play='bite', does='strike', shape='disc', at=18, r=18, go=10, dmg=22, push=8, fx='mob-bite', shake=1, ms=460)],
         says=['its head goes back over its shoulders, jaws open', 'they snap shut on the red spot: 22', 'any blow stops it'])],
    card=dict(where='Whispering Woods; Mossback Hills, where the sheep were', group=3, look='A wolf that ran with the Night for one winter, and has been coming apart at the back ever since: where its tail should end there is only smoke. The eyes are two embers. They never hunt alone.'))
