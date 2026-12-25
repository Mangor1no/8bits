"""What lies over what in each of its eight views. The small ones sort themselves out (drawing.Eye)."""
from lib.pen import compose

from .drawing import DARK, Eye, canvas, giant
from .skeleton import VIEWS as YAWS
from .skeleton import View, staged

VIEWS = {name: View(yaw) for name, yaw in YAWS.items()}
ORDER = ['left leg', 'right leg', 'left arm', 'body', 'right arm', 'sun']


def draw(name, pose, cv=None):
    cv, v, pose = cv or canvas(), VIEWS[name], staged(name, pose)
    e = Eye(cv, v, pose)
    if pose.sunk:                                   # what is dark between them ends before they do
        e.sunk = 7
    giant(e, pose)
    on = e.parts(ORDER)
    parts = [on[n] for n in ORDER if on[n].mask.getbbox() and n not in pose.gone]
    for p in parts:
        p.view = v
        if p.name == 'sun':
            p.edge = None
    return parts


def layers(pose, name):
    return compose(draw(name, pose), DARK, shade='a')


DRAW = {name: (lambda pose, name=name: draw(name, pose)) for name in VIEWS}
