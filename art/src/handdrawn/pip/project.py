"""His drawings, taken apart into layers and bones and written as Pixelorama projects (lib/rig.py), as the Sentinel's are."""
import os

from builders.common import ROOT
from handdrawn.sentinel import project
from handdrawn.thornmother.project import build

from .drawing import H, W, canvas, ear_of, layers
from .palette import PAL
from .poses import ACTIONS, poses
from .skeleton import NECK, TALL, Pose, staged
from .views import DRAW, VIEWS

# small parts share the layer of the one they belong to
WITH = {'hair': 'head', 'left arm': 'tunic', 'right arm': 'tunic', 'legs': 'tunic', 'left fist': 'toy', 'right fist': 'toy', 'peg': 'blanket', 'candle': 'left hand', 'left smear': 'left hand', 'right smear': 'right hand'}


class Figure(project.Figure):
    """The two of them as they are drawn in one view."""
    size, pal, loose = (W, H), PAL, ('glare', 'left hand', 'right hand', 'toy', 'left ear', 'right ear')
    actions = {a: (n, beats) for a, (_, n, beats, _, _) in ACTIONS.items()}
    root, rest = 'blanket', Pose

    def __init__(self, view):
        self.name, self.view = view, VIEWS[view]
        self.sort({id(p): layers(DRAW[view], p) for a in ACTIONS for p in poses(a)}, WITH)

    def poses(self, action):
        return poses(action)

    def canvas(self):
        return canvas()

    def ends(self, part, pose):
        """Where a part's bone begins and where it points, in his own frame."""
        pose = staged(self.name, pose)
        side = -1 if part.startswith('left') else 1
        hood, boy, head = pose.hood(), pose.boy(), pose.head()
        if part.endswith('ear'):
            pts = ear_of(pose, side)
            return pts[0], pts[-1]
        if part.endswith('sleeve'):
            return pose.arm(side)[:2]
        if part.endswith('hand'):
            _, e, w = pose.arm(side)
            return w, tuple(b + (b - a) * .5 for a, b in zip(e, w))
        if part == 'toy':
            f, r, z = (pose.toy or (7, 0, 4))[:3]
            return boy(f, r, z), boy(f, r, z + 12)
        return {'blanket': (pose.frame(4).o, pose.frame(NECK).o), 'glare': (hood(10, 0, 8), hood(10, 0, TALL - NECK - 4)), 'tunic': (boy(0, 0, 3), boy(0, 0, 13))}.get(part, (head.o, head(0, 0, 14)))


def job(view):
    fig = Figure(view)
    return path_of(view), len(build(fig, path_of(view))), len(fig.order)


def path_of(view):
    return os.path.join(ROOT, 'handdrawn', 'pip.pxo' if view == 'side' else f'pip-{view}.pxo')
