"""What lies over what in each of its eight views: its solids sort themselves out (drawing.Eye), the lines between them go round the near ones."""
from handdrawn.vanguard.views import whole

from .drawing import Eye, arm, basket, blossom, canvas, head, horn, leg, shoulder, trails
from .skeleton import YAWS, View, staged

VIEWS = {name: View(yaw) for name, yaw in YAWS.items()}
PARTS = ['trails', 'right leg', 'left leg', 'nest', 'basket', 'belt', 'right arch', 'left arch', 'right arm', 'left arm', 'right shoulder', 'left shoulder', 'head', 'right hand', 'left hand', 'right wing', 'left wing']


def draw(name, pose):
    cv, v, pose = canvas(), VIEWS[name], staged(name, pose)
    e = Eye(cv, v)
    basket(e, pose)
    trails(e, pose)
    for side in (1, -1):
        leg(e, pose, side)
        shoulder(e, pose, side)
        horn(e, pose, side)
        arm(e, pose, side)
    head(e, pose)
    blossom(e, pose)
    far = 'left' if v.c > .3 else 'right' if v.c < -.3 else None
    whole(e, ('trails', 'right hand', 'left hand', 'belt', 'basket'), 6)
    parts = [p for p in e.parts([n for n in PARTS if n not in pose.gone], {n for n in PARTS if far and n.startswith(far)}).values() if p.mask.getbbox()]
    for p in parts:
        p.view = v
    return parts


DRAW = {name: (lambda pose, name=name: draw(name, pose)) for name in VIEWS}
