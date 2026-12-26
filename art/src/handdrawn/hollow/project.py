"""Their drawings, taken apart into layers and bones and written as Pixelorama projects (lib/rig.py), as the Sentinel's are: all six in one project a view, each in his own colours."""
import os

from builders.common import ROOT
from handdrawn.sentinel import project
from handdrawn.thornmother.project import build
from lib.pen import colour, flat

from .drawing import H, W, canvas, layers
from .palette import PALS
from .poses import ACTIONS, poses
from .skeleton import BUILDS, Pose, staged
from .views import DRAW, VIEWS

# small parts share the layer of the one they belong to
WITH = {'smear': 'staff', 'beacon': 'staff', 'fire': 'staff', 'feather': 'staff', 'ruff': 'mantle', 'tail': 'robe', 'left leg': 'robe', 'right leg': 'robe', 'ears': 'head', 'hair': 'head', 'beard': 'head', 'jaw': 'head', 'muzzle': 'head', 'nose': 'head', 'fins': 'head', 'horns': 'head',
        'crown': 'head', 'left hand': 'left arm', 'right hand': 'right arm'}


class Figure(project.Figure):
    """The six as they are drawn in one view."""
    size, pal = (W, H), PALS['king']
    loose = tuple(WITH) + ('robe', 'mantle', 'head', 'staff', 'left arm', 'right arm')                                                    # what may lie apart from the rest: a staff, a fluke, horns
    actions = {a: (n, beats) for a, (_, _, n, beats, _, _) in ACTIONS.items()}
    root = 'robe'

    def __init__(self, view):
        self.name, self.view = view, VIEWS[view]
        self.sort({id(p): layers(DRAW[view], p) for a in ACTIONS for p in poses(a)}, WITH)
        self._whose = {id(p): PALS[p.b.name] for a in ACTIONS for p in poses(a)}

    @staticmethod
    def rest():
        return Pose(BUILDS['king'])

    def poses(self, action):
        return poses(action)

    def canvas(self):
        return canvas()

    def flat(self, pose):
        return flat(self.drawn(pose), self._whose[id(pose)])

    def grouped(self, pose):
        res = {}
        for (_, ink_, mask), k in zip(self.drawn(pose), self._at[id(pose)]):
            im = colour(ink_, mask, self._whose[id(pose)])
            if self.order[k] in res:
                res[self.order[k]].alpha_composite(im)
            else:
                res[self.order[k]] = im
        return res

    def ends(self, part, pose):
        """Where a part's bone begins and where it points, in his own frame."""
        pose = staged(self.name, pose)
        hips, chest, head = pose.hips(), pose.chest(), pose.head()
        if part.endswith('arm'):
            a, _, w = pose.arm(-1 if part.startswith('left') else 1)
            return a, w
        if part == 'staff':
            t = pose.rod()
            return t(0, 0, 0), t(0, 0, pose.b.long)
        return {'robe': (hips.o, hips(0, 0, -20)), 'mantle': (chest.o, chest(0, 0, pose.b.tall)), 'head': (head.o, head(0, 0, 9))}[part]


def job(view):
    fig = Figure(view)
    return path_of(view), len(build(fig, path_of(view))), len(fig.order)


def path_of(view):
    return os.path.join(ROOT, 'handdrawn', 'hollow-vanguard.pxo' if view == 'side' else f'hollow-vanguard-{view}.pxo')
