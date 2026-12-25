"""What lies over what in each of the eight views: the solids sort themselves out (drawing.Eye), the lines between them go round the near ones."""
from .drawing import Eye, arms, body, canvas, cape, collar, drips, head, pool, raft, ribbon, robe, stuck
from .skeleton import YAWS, View, staged

VIEWS = {name: View(yaw) for name, yaw in YAWS.items()}
PARTS = ['pool', 'raft', 'robe', 'stuck', 'collar', 'tail', 'body', 'left arm', 'right arm', 'left sleeve', 'right sleeve', 'left cape', 'right cape', 'mantle', 'ribbon', 'head', 'left hand', 'right hand', 'drips']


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
    parts = [p for p in e.parts(PARTS).values() if p.mask.getbbox()]
    for p in parts:
        p.view = v
    return parts


DRAW = {name: (lambda pose, name=name: draw(name, pose)) for name in VIEWS}
