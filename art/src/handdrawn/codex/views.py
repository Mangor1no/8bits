"""What lies over what in each of the eight views: the solids sort themselves out (drawing.Eye), the lines between them go round the near ones."""
from .drawing import Eye, arms, body, came, canvas, cape, collar, drips, head, pool, raft, ribbon, robe, stuck, swoosh
from .skeleton import YAWS, View, staged

VIEWS = {name: View(yaw) for name, yaw in YAWS.items()}
PARTS = ['pool', 'raft', 'robe', 'stuck', 'collar', 'tail', 'body', 'left arm', 'right arm', 'left sleeve', 'right sleeve', 'left cape', 'right cape', 'mantle', 'ribbon', 'head', 'left smear', 'right smear', 'left hand', 'right hand', 'drips']


def draw(name, pose):
    cv, v, pose = canvas(), VIEWS[name], staged(name, pose)
    e = Eye(cv, v)
    pool(e, pose)
    robe(e, pose)
    body(e, pose)
    collar(e, pose)
    cape(e, pose)
    stuck(e, pose)
    head(e, pose)
    arms(e, pose)
    ribbon(e, pose)
    raft(e, pose)
    drips(e, pose)
    parts = [p for p in e.parts([p for p in PARTS if 'smear' not in p]).values() if p.mask.getbbox()]
    if pose.sweep:                                  # over its body on the side that is nearer to us, and behind it on the other
        for side in pose.smears:
            f, r, _ = came(pose, .7, side)
            hands = next(i for i, p in enumerate(parts) if p.name in ('left hand', 'right hand', 'drips'))
            parts.insert(hands if v.near(f, side * r) > 0 else 0, swoosh(cv, v, pose, side))
    for p in parts:
        p.view = v
    return parts


DRAW = {name: (lambda pose, name=name: draw(name, pose)) for name in VIEWS}
