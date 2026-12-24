"""What lies over what in each of its eight views: its solids sort themselves out (drawing.Eye), the lines between them go round the near ones."""
from .drawing import LEGS, Eye, arm, body, canvas, eyes, face, grains, leg, smear, tail
from .skeleton import YAWS, View, staged

VIEWS = {name: View(yaw) for name, yaw in YAWS.items()}
PARTS = [*LEGS, 'right arm', 'left arm', 'back', 'jaws', 'shield', 'right claw', 'left claw', *(f'tail {i + 1}' for i in range(5)), 'sting']


def draw(name, pose):
    cv, v, pose = canvas(), VIEWS[name], staged(name, pose)
    e = Eye(cv, v)
    e.sunk = pose.sunk if pose.sunk else None
    body(e, pose)
    for side in (1, -1):
        for i in range(4):
            if LEGS[i + (0 if side > 0 else 4)] not in pose.gone:
                leg(e, pose, i, side)
        arm(e, pose, side)
    tail(e, pose)
    face(e, pose)
    eyes(e, pose)
    far = 'left' if v.c > .3 else 'right' if v.c < -.3 else None
    on = e.parts([n for n in PARTS if n not in pose.gone], {n for n in PARTS if far and n.startswith(far)})
    behind, before = grains(cv, v, pose, e)
    air = [smear(cv, v, pose.way(s), 7 if s == 'tail' else 6, 'hot' if s == 'tail' else 'glass') for s in pose.swept]
    parts = [p for p in (behind, *on.values(), *air, before) if p.mask.getbbox()]
    for p in parts:
        p.view = v
    return parts


DRAW = {name: (lambda pose, name=name: draw(name, pose)) for name in VIEWS}
