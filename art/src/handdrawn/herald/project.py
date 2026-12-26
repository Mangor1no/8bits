"""His drawings, taken apart into layers and bones and written as Pixelorama projects (lib/rig.py), as the Sentinel's are."""
import os

from builders.common import ROOT
from handdrawn.sentinel import project
from handdrawn.thornmother.project import build

from .drawing import H, W, canvas, layers
from .palette import PAL
from .poses import ACTIONS, poses
from .skeleton import LONG, Pose, staged
from .views import DRAW, VIEWS

# small parts share the layer of the one they belong to
WITH = {'smear': 'horn', 'collar': 'tabard', 'mask': 'head', 'feathers': 'cap', 'throat': 'horn', 'cock': 'horn', 'beak': 'horn', 'comb': 'horn', 'left sleeve': 'left arm', 'right sleeve': 'right arm', 'left hand': 'left arm', 'right hand': 'right arm'}


class Figure(project.Figure):
    """Him as he is drawn in one view."""
    size, pal = (W, H), PAL
    loose = ('robe', 'tabard', 'head', 'mask', 'cap', 'feathers', 'left hand', 'right hand', 'left arm', 'right arm', 'left sleeve', 'right sleeve', 'horn')               # what may lie apart from the rest: a robe that runs out in tongues, a cap that flies
    actions = {a: (n, beats) for a, (_, n, beats, _, _) in ACTIONS.items()}
    root, rest = 'robe', Pose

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
        hips, chest, head = pose.hips(), pose.chest(), pose.head()
        if part.endswith('arm'):
            a, _, w = pose.arm(-1 if part.startswith('left') else 1)
            return a, w
        if part == 'horn':
            t = pose.tube()
            return t(0, 0, 0), t(0, 0, LONG)
        if part == 'cap':
            q = pose.cap[:3] if pose.cap else head(0, 0, 7)
            return q, (q[0], q[1], q[2] + 10)
        return {'robe': (hips.o, hips(0, 0, -30)), 'tabard': (chest.o, chest(0, 0, 17)), 'head': (head.o, head(0, 0, 9))}[part]


def job(view):
    fig = Figure(view)
    return path_of(view), len(build(fig, path_of(view))), len(fig.order)


def path_of(view):
    return os.path.join(ROOT, 'handdrawn', 'herald.pxo' if view == 'side' else f'herald-{view}.pxo')
