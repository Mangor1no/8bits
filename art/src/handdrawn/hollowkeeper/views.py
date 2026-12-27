"""What lies over what in each of his eight views. His solids sort themselves out (warden/drawing.Eye); what the pen adds goes with the part it grows on."""
from handdrawn.blackknight.views import tilted

from .drawing import Eye, arm, bare, bits, body, canvas, cloak, coat, eyes, features, flame_at, halves, helm, lantern, leg, pauldron, slab, swoosh, sword
from .skeleton import VIEWS as YAWS
from .skeleton import View, staged

VIEWS = {name: View(yaw) for name, yaw in YAWS.items()}
FRONT = ['cloak', 'left leg', 'right leg', 'coat', 'slab', 'chest', 'right arm', 'left arm', 'pauldron', 'head', 'eyes', 'helm', 'lantern', 'left hand', 'sword', 'smear', 'right hand']
BACK = ['lantern', 'left hand', 'sword', 'smear', 'right hand', 'head', 'helm', 'left arm', 'right arm', 'left leg', 'right leg', 'coat', 'chest', 'pauldron', 'cloak', 'slab']


def draw(name, pose, cv=None):
    cv, v, pose = cv or canvas(), VIEWS[name], staged(name, pose)
    if pose.dip:
        pose = tilted(v, pose)
    e = Eye(cv, v)
    e.flame, e.burns = flame_at(pose), pose.flame
    body(e, pose)
    coat(e, pose)
    for side in (1, -1):
        leg(e, pose, side)
        arm(e, pose, side)
    pauldron(e, pose)
    cloak(e, pose)
    snap = bare(e, pose) if pose.bare else helm(e, pose)
    if pose.halves:
        halves(e, pose)
    slab(e, pose)
    if 'lantern' not in pose.gone:
        lantern(e, pose)
    at = sword(e, pose) if 'sword' not in pose.gone else None
    order = [n for n in (BACK if v.s > .3 else FRONT) if n not in pose.gone]
    far = 'left' if v.c > .3 else 'right' if v.c < -.3 else None
    on = e.parts([n for n in order if n != 'eyes'], {f'{far} {n}' for n in ('leg', 'arm', 'hand')})
    if 'slab' in on:
        on['slab'].edge = 'l'
    on['eyes'] = features(cv, v, pose, e, snap) if pose.bare else eyes(cv, v, pose, e, snap)
    behind, before = bits(cv, v, pose, e)
    if 'smear' in on:
        on['smear'].edge = 'W'
    air = swoosh(cv, v, pose, at) if pose.sweep and at else None
    parts = [behind, *(on[n] for n in order if n in on), before]
    if air:                                         # it lies over him where his sword is on our side of him, and his sword over it: one sees which of it is steel
        way = pose.way()
        if v.near(at[0] + 30 * way[0], at[1] + 30 * way[1]) > -2:
            held = [p for p in parts if p.name in ('sword', 'right hand')]
            parts = [p for p in parts if p not in held] + [air, *held]
        else:
            parts.insert(0, air)
    parts = [p for p in parts if p.mask.getbbox() and p.name not in pose.gone]
    for p in parts:
        p.view = v
    return parts


DRAW = {name: (lambda pose, name=name: draw(name, pose)) for name in VIEWS}
