"""What lies over what in each of his eight views. His solids sort themselves out (warden/drawing.Eye); what the pen adds goes with the part it grows on."""
from handdrawn.blackknight.views import tilted

from .drawing import Eye, arm, bare, bits, body, canvas, cloak, coat, dressed, features, flame_at, gilded, halo, lantern, leg, mantle, pauldron, swept, swoosh, sword
from .skeleton import VIEWS as YAWS
from .skeleton import View, staged

VIEWS = {name: View(yaw) for name, yaw in YAWS.items()}
FRONT = ['halo', 'cloak', 'left leg', 'right leg', 'coat', 'chest', 'right arm', 'left arm', 'pauldron', 'mantle', 'hair', 'head', 'eyes', 'lantern', 'left hand', 'sword', 'smear', 'right hand']
BACK = ['lantern', 'left hand', 'sword', 'smear', 'right hand', 'head', 'left arm', 'right arm', 'left leg', 'right leg', 'coat', 'chest', 'pauldron', 'mantle', 'cloak', 'hair', 'halo']


def draw(name, pose, cv=None):
    cv, v, pose = cv or canvas(), VIEWS[name], staged(name, pose)
    if pose.dip:
        pose = tilted(v, pose)
    e = Eye(cv, v)
    e.worn, e.locks = {}, {}
    e.flame, e.burns = (None, 0) if 'lantern' in pose.gone or pose.chain else (flame_at(pose), pose.flame)
    body(e, pose)
    coat(e, pose)
    for side in (1, -1):
        leg(e, pose, side)
        arm(e, pose, side)
    if not pose.old:
        pauldron(e, pose)
        mantle(e, pose)
    cloak(e, pose)
    swept(e, 'cloak')
    snap = bare(e, pose)
    dressed(e)
    halo(e, pose)
    if 'lantern' not in pose.gone:
        lantern(e, pose)
    at = sword(e, pose) if 'sword' not in pose.gone else None
    if pose.gold:
        gilded(e)
    order = [n for n in (BACK if v.s > .3 else FRONT) if n not in pose.gone]
    far = 'left' if v.c > .3 else 'right' if v.c < -.3 else None
    on = e.parts([n for n in order if n != 'eyes'], {f'{far} {n}' for n in ('leg', 'arm', 'hand')})
    on['halo'].edge = None
    on['halo'].crease = False
    on['eyes'] = features(cv, v, pose, e, snap)
    behind, before = bits(cv, v, pose, e)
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
