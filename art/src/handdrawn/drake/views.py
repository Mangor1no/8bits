"""What lies over what in each of its eight views: its solids sort themselves out (drawing.Eye), the lines between them go round the near ones."""
from .drawing import HEAD, PAIR, SIDE, Eye, air, body, canvas, eyes, head, leg, smear, tail, wing
from .skeleton import YAWS, View, staged

VIEWS = {name: View(yaw) for name, yaw in YAWS.items()}
LEGS = [f'{SIDE[s]} {PAIR[p]}' for p in (-1, 1) for s in (1, -1)]
PARTS = [*LEGS, 'tail', 'club', 'body', 'mountain', 'neck', 'jaw', 'head', 'right wing', 'left wing']


def draw(name, pose):
    cv, v, pose = canvas(), VIEWS[name], staged(name, pose)
    e = Eye(cv, v)
    e.k, e.head, e.view = pose.px(), HEAD[pose.coat], name
    body(e, pose)
    tail(e, pose)
    for pair in (1, -1):
        for side in (1, -1):
            leg(e, pose, pair, side)
    head(e, pose)
    for side in (1, -1):
        wing(e, pose, side)
    eyes(e, pose)
    r = pose.body().r                               # (rolled over, its left side is the one that is near)
    to = v.c * r[1] - v.s * r[0]
    far = 'left' if to > .3 else 'right' if to < -.3 else None
    on = e.parts([n for n in PARTS if n not in pose.gone], {n for n in PARTS if far and n.startswith(far)})
    behind, before = air(cv, v, pose, e)
    parts = [p for p in (behind, smear(cv, v, pose, e), *on.values(), before) if p.mask.getbbox()]
    for p in parts:
        p.view = v
    return parts


DRAW = {name: (lambda pose, name=name: draw(name, pose)) for name in VIEWS}
