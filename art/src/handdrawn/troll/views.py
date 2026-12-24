"""What lies over what in each of his eight views. His solids sort themselves out (drawing.Eye); what the pen adds goes with the part it grows on."""
from .drawing import Eye, arm, bits, bulk, canvas, cap, ear, eyes, fringe, hand, head, leg, smear, tusks
from .skeleton import YAWS, View, staged

VIEWS = {name: View(yaw) for name, yaw in YAWS.items()}
SOLID = 'right leg', 'left leg', 'bulk', 'right arm', 'left arm', 'right hand', 'left hand', 'head', 'cap'


def draw(name, pose, cv=None):
    cv, v, pose = cv or canvas(), VIEWS[name], staged(name, pose)
    e = Eye(cv, v)
    snap = bulk(e, v, pose)
    for side in (1, -1):
        leg(e, v, pose, side)
        arm(e, v, pose, side)
        hand(e, v, pose, side)
    brow = head(e, v, pose)
    cap(e, v, pose, brow)
    far = ()
    if abs(v.c) > .6:                               # his far limbs are a tone darker, or they run together with the near ones
        s = 'left' if v.c > 0 else 'right'
        far = f'{s} leg', f'{s} arm', f'{s} hand'
    on = e.parts(SOLID, far)
    hem = fringe(cv, v, pose, e, snap)
    back = v.s > .3                                 # we see him from behind
    order = [on['right leg'], on['left leg'], hem, on['bulk']]
    if back:
        order = [on['head'], ear(cv, v, pose, e, 1, brow), ear(cv, v, pose, e, -1, brow), on['right leg'], on['left leg'], on['right hand'], on['left hand'], on['right arm'], on['left arm'], hem, on['bulk'], on['cap']]
    else:
        a, b = (1, -1) if v.c < 0 else (-1, 1)      # the far arm first
        s = {1: 'right', -1: 'left'}
        order += [on[f'{s[a]} arm'], on[f'{s[a]} hand'], ear(cv, v, pose, e, a, brow), on['head'], ear(cv, v, pose, e, b, brow), on['cap'], tusks(cv, v, pose, e, brow), eyes(cv, v, pose, e, brow),
                  on[f'{s[b]} arm'], on[f'{s[b]} hand']]
    behind, before = bits(cv, v, pose, e)
    order = [behind, *order, before]
    order.insert(0 if back or len(pose.smears) > 1 else order.index(on['right arm']), smear(cv, v, pose))           # it is his right hand's
    parts = [p for p in order if p.mask.getbbox() and p.name not in pose.gone]
    for p in parts:
        p.view = v
    return parts


DRAW = {name: (lambda pose, name=name: draw(name, pose)) for name in VIEWS}
