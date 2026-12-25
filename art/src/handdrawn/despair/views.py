"""What lies over what in each of the eight views: the solids sort themselves out (drawing.Eye), the lines between them go round the near ones."""
from handdrawn.vanguard.views import whole

from .drawing import Eye, arms, body, canvas, embers, head, mae, pool, scarf, skirt, spot, vanish
from .skeleton import YAWS, View, staged

VIEWS = {name: View(yaw) for name, yaw in YAWS.items()}
PARTS = ['pool', 'skirt', 'body', 'mae legs', 'mae', 'mae left arm', 'mae right arm', 'bunches', 'mae head', 'candle', 'left arm', 'right arm', 'braid', 'scarf', 'scarf front', 'scarf end', 'head', 'left hand', 'right hand']


def draw(name, pose):
    cv, v, pose = canvas(), VIEWS[name], staged(name, pose)
    e = Eye(cv, v)
    back = pose.ground().way(*((-1, 0, -.12) if pose.light == 'behind' else (1, 0, -.12)))
    e.lamp = v.lamp(back)
    e.hip_snap = spot(v, pose.hips().o)
    pool(e, pose)
    skirt(e, pose)
    body(e, pose)
    arms(e, pose)
    head(e, pose)
    if not pose.alone:
        mae(e, pose)
    embers(e, pose)
    vanish(e, pose)                                 # (before the scarf: what goes leaves it whole)
    if pose.scarf:
        scarf(e, pose)
    whole(e, PARTS if pose.gone else ('skirt', 'scarf end', 'scarf front', 'braid', 'bunches'), 6)
    parts = [p for p in e.parts(PARTS).values() if p.mask.getbbox()]
    for p in parts:
        p.view = v
    return parts


DRAW = {name: (lambda pose, name=name: draw(name, pose)) for name in VIEWS}
