"""What lies over what in each of their eight views: the solids sort themselves out (drawing.Eye), the lines between them go round the near ones."""
from .drawing import Eye, arm, came, canvas, feet, head, mantle, robe, staff, tail
from .skeleton import YAWS, View, staged

VIEWS = {name: View(yaw) for name, yaw in YAWS.items()}
PARTS = ['tail', 'left leg', 'right leg', 'robe', 'mantle', 'ruff', 'left arm', 'right arm', 'head', 'ears', 'hair', 'beard', 'jaw', 'muzzle', 'nose', 'fins', 'horns', 'crown', 'feather', 'staff', 'beacon', 'fire', 'left hand', 'right hand']


def draw(name, pose):
    cv, v, pose = canvas(), VIEWS[name], staged(name, pose)
    e = Eye(cv, v)
    robe(e, pose)
    feet(e, pose)
    tail(e, pose)
    mantle(e, pose)
    head(e, pose)
    for side in (1, -1):
        arm(e, pose, side)
    staff(e, pose)
    e.trim('mantle')
    e.close()
    far = 'left' if v.c > .3 else 'right' if v.c < -.3 else None
    parts = [p for p in e.parts(PARTS, {f'{far} {n}' for n in ('leg', 'arm', 'hand')}).values() if p.mask.getbbox()]
    if pose.sweep:                                  # over him where it goes by on our side of him
        t = pose.rod()
        parts.insert(len(parts) if v.near(*t(0, 0, pose.b.long)[:2]) > -4 else 0, came(cv, v, pose))
    for p in parts:
        p.view = v
    return parts


DRAW = {name: (lambda pose, name=name: draw(name, pose)) for name in VIEWS}
