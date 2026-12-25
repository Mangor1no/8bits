"""What lies over what in each of his eight views. His solids sort themselves out (drawing.Eye); what the pen adds goes behind him or before him."""
from .drawing import Eye, arm, body, broom, cake, canvas, haze, head, leg, scarf, smoke, swoosh
from .skeleton import VIEWS as YAWS
from .skeleton import View, staged

VIEWS = {name: View(yaw) for name, yaw in YAWS.items()}
FRONT = ['scarf end', 'left leg', 'right leg', 'skirt', 'body', 'bow', 'apron', 'left arm', 'right arm', 'head', 'scarf', 'broom', 'twigs', 'tin', 'cake', 'candle', 'flame', 'left hand', 'right hand']
BACK = ['tin', 'cake', 'candle', 'flame', 'left hand', 'broom', 'twigs', 'right hand', 'left leg', 'right leg', 'apron', 'left arm', 'right arm', 'skirt', 'body', 'bow', 'scarf', 'head', 'scarf end']


def draw(name, pose, cv=None):
    cv, v, pose = cv or canvas(), VIEWS[name], staged(name, pose)
    e = Eye(cv, v)
    e.k = pose.k
    body(e, pose)
    for side in (1, -1):
        leg(e, pose, side)
        arm(e, pose, side)
    head(e, pose)
    scarf(e, pose)
    if pose.broom:
        broom(e, pose)
    if pose.cake:
        cake(e, pose)
    e.close()
    order = [n for n in (BACK if v.s > .3 else FRONT) if n not in pose.gone]
    far = 'left' if v.c > .3 else 'right' if v.c < -.3 else None
    on = e.parts(order, {f'{far} {n}' for n in ('leg', 'arm', 'hand')})
    on['flame'].edge = None
    air = swoosh(cv, v, pose, e) if (pose.sweep or pose.thrust) and pose.broom else None
    parts = [smoke(cv, v, pose, e), *(on[n] for n in order)]
    parts.insert(next((i for i, p in enumerate(parts) if p.name == ('flame' if v.s > .3 else 'head')), 0) + (v.s > .3), haze(cv, v, pose, e))
    if air:                                         # it lies over him where his broom is on our side of him
        parts.insert(len(parts) if v.near(*pose.stick()[1][:2]) > -2 else 0, air)
    parts = [p for p in parts if p.mask.getbbox() and p.name not in pose.gone]
    for p in parts:
        p.view = v
    return parts


DRAW = {name: (lambda pose, name=name: draw(name, pose)) for name in VIEWS}
