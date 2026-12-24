"""What lies over what in each of his eight views. His solids sort themselves out (warden/drawing.Eye); what the pen adds goes with the part it grows on."""
import copy

from .drawing import Eye, arm, bits, body, canvas, cloak, coat, eyes, flame_at, head, lantern, leg, mantle, pauldron, swoosh, sword
from .skeleton import VIEWS as YAWS
from .skeleton import View, heading, staged

VIEWS = {name: View(yaw) for name, yaw in YAWS.items()}
FRONT = ['cloak', 'left leg', 'right leg', 'coat', 'chest', 'right arm', 'left arm', 'pauldron', 'mantle', 'head', 'eyes', 'lantern', 'left hand', 'sword', 'smear', 'right hand']
BACK = ['lantern', 'left hand', 'sword', 'smear', 'right hand', 'head', 'left arm', 'right arm', 'left leg', 'right leg', 'coat', 'chest', 'pauldron', 'mantle', 'cloak']


def tilted(v, pose):
    """A level cut is a thin line where it passes us or goes away from us. So it leans towards each view: it dips on our side of him and rises on the far side."""
    def lean(way):
        f, r, _ = heading(way[0], 0)
        return way[0], way[1] - pose.dip * v.near(f, r)
    pose = copy.copy(pose)
    pose.blade, pose.sweep = lean(pose.blade), [(at, lean(way)) for at, way in pose.sweep]
    return pose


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
    mantle(e, pose)
    snap = head(e, pose)
    lantern(e, pose)
    at = sword(e, pose)
    order = [n for n in (BACK if v.s > .3 else FRONT) if n not in pose.gone]
    far = 'left' if v.c > .3 else 'right' if v.c < -.3 else None
    on = e.parts([n for n in order if n != 'eyes'], {f'{far} {n}' for n in ('leg', 'arm', 'hand')})
    on['eyes'] = eyes(cv, v, pose, e, snap)
    behind, before = bits(cv, v, pose, e)
    if 'smear' in on:
        on['smear'].edge = 'W'
    air = swoosh(cv, v, pose, at) if pose.sweep else None
    parts = [behind, *(on[n] for n in order if n in on), before]
    if air:                                         # it lies over him where his sword is on our side of him
        way = pose.way()
        parts.insert(len(parts) if v.near(at[0] + 30 * way[0], at[1] + 30 * way[1]) > -2 else 0, air)
    parts = [p for p in parts if p.mask.getbbox() and p.name not in pose.gone]
    for p in parts:
        p.view = v
    return parts


DRAW = {name: (lambda pose, name=name: draw(name, pose)) for name in VIEWS}
