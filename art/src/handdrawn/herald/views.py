"""What lies over what in each of his eight views: the solids sort themselves out (drawing.Eye), the lines between them go round the near ones."""
from .drawing import Eye, arm, canvas, halfway, head, horn, robe, swoosh, tabard
from .skeleton import YAWS, View, staged

VIEWS = {name: View(yaw) for name, yaw in YAWS.items()}
PARTS = ['robe', 'tabard', 'collar', 'left arm', 'right arm', 'left sleeve', 'right sleeve', 'head', 'mask', 'cap', 'feathers', 'horn', 'throat', 'cock', 'beak', 'comb', 'left hand', 'right hand']


def draw(name, pose):
    cv, v, pose = canvas(), VIEWS[name], staged(name, pose)
    e = Eye(cv, v)
    robe(e, pose)
    if 'tabard' not in pose.gone:
        tabard(e, pose)
    if 'head' not in pose.gone:
        head(e, pose)
    for side in (1, -1):
        if f'{side} arm' not in pose.gone:
            arm(e, pose, side)
    if 'horn' not in pose.gone:
        horn(e, pose)
    e.close()
    far = 'left' if v.c > .3 else 'right' if v.c < -.3 else None
    order = [n for n in PARTS if n not in pose.gone]
    parts = [p for p in e.parts(order, {f'{far} {n}' for n in ('sleeve', 'arm', 'hand')}).values() if p.mask.getbbox()]
    if pose.sweep:                                  # over him where it goes by on our side of him
        parts.insert(len(parts) if v.near(*halfway(pose)[:2]) > 0 else 0, swoosh(cv, v, pose))
    for p in parts:
        p.view = v
    return parts


DRAW = {name: (lambda pose, name=name: draw(name, pose)) for name in VIEWS}
