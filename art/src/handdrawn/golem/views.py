"""What lies over what in each of its eight views: its solids sort themselves out (drawing.Eye), the lines between them go round the near ones."""
from .drawing import Eye, air, arm, body, canvas, eyes, head, held, leg, smear
from .skeleton import YAWS, View, staged

VIEWS = {name: View(yaw) for name, yaw in YAWS.items()}
PARTS = ['right leg', 'left leg', 'hips', 'chimney', 'belly', 'grate', 'yoke', 'right arm', 'left arm', 'head', 'right dome', 'left dome', 'held', 'left hand', 'hammer']


def draw(name, pose):
    cv, v, pose = canvas(), VIEWS[name], staged(name, pose)
    e = Eye(cv, v)
    body(e, pose)
    for side in (1, -1):
        leg(e, pose, side)
        arm(e, pose, side)
    held(e, pose)
    head(e, pose)
    eyes(e, pose)
    far = 'left' if v.c > .3 else 'right' if v.c < -.3 else None
    on = e.parts([n for n in PARTS if n not in pose.gone], {n for n in PARTS if far and n.startswith(far) or far == 'right' and n == 'hammer'})
    behind, before = air(cv, v, pose, e)
    swept = [smear(cv, v, pose, s) for s in pose.swept]
    parts = [p for p in (behind, *on.values(), *swept, before) if p.mask.getbbox()]
    for p in parts:
        p.view = v
    return parts


DRAW = {name: (lambda pose, name=name: draw(name, pose)) for name in VIEWS}
