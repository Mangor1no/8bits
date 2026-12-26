"""What lies over what in each of his eight views: the solids sort themselves out (drawing.Eye), the lines between them go round the near ones."""
import copy

from handdrawn.blackknight.drawing import lantern

from .drawing import Eye, arm, body, canvas, comet, drops, flame_at, head, leg, pauldron, skirt, stroke, sword
from .skeleton import VIEWS as YAWS
from .skeleton import View, heading, staged

VIEWS = {name: View(yaw) for name, yaw in YAWS.items()}
PARTS = ['left leg', 'right leg', 'coat', 'chest', 'right arm', 'left arm', 'pauldron', 'head', 'hair', 'lantern', 'left hand', 'sword', 'smear', 'right hand']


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
    e.under = pose.at[2] < -20
    if 'lantern' not in pose.gone:
        q = flame_at(pose)
        (x, y), (dx, dy) = v.at(*q), e.spot(pose.arm(-1)[2])
        e.flame, e.burns = (x + dx, y + dy, e.depth(q)), pose.flame
    body(e, pose)
    skirt(e, pose)
    for side in (1, -1):
        leg(e, pose, side)
        arm(e, pose, side)
    pauldron(e, pose)
    head(e, pose)
    if 'lantern' not in pose.gone:
        lantern(e, pose)
    at = pose.arm(1)[2] if 'sword' in pose.gone else sword(e, pose)
    far = 'left' if v.c > .3 else 'right' if v.c < -.3 else None
    on = e.parts(PARTS, {f'{far} {n}' for n in ('leg', 'arm', 'hand')})
    parts = [on[n] for n in PARTS if n in on]
    air = stroke(cv, v, pose, at) if pose.sweep else None
    if air:                                         # it lies over him where his sword is on our side of him
        way = pose.way()
        parts.insert(len(parts) if v.near(at[0] + 30 * way[0], at[1] + 30 * way[1]) > -2 else 0, air)
    if pose.trail:
        q = flame_at(pose)
        parts.insert(len(parts) if v.near(*q[:2]) > -4 else 0, comet(cv, v, pose))
    parts.append(drops(cv, v, pose, e))
    parts = [p for p in parts if p.mask.getbbox() and p.name not in pose.gone]
    for p in parts:
        p.view = v
    return parts


DRAW = {name: (lambda pose, name=name: draw(name, pose)) for name in VIEWS}
