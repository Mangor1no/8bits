"""Its drawings, taken apart into layers and bones and written as Pixelorama projects (lib/rig.py), as the Sentinel's are."""
import os

from builders.common import ROOT
from handdrawn.sentinel import project
from handdrawn.thornmother.project import build

from .drawing import H, W, canvas, layers
from .growth import GILLS, REEDS, gill_line
from .palette import PAL
from .poses import ACTIONS, poses
from .skeleton import Pose, staged
from .views import DRAW, VIEWS

# small parts share the layer of the one they belong to
WITH = {'eyes': 'body', 'fangs': 'body', 'foot': 'foot', 'streak': 'drops', **{f'reed {j}': 'reeds' for j in range(len(REEDS))},
        **{f'{s} gill {i}': f'{s} gills' for s in ('left', 'right') for i in range(len(GILLS))}}


class Figure(project.Figure):
    """It as it is drawn in one view."""
    size, pal, loose = (W, H), PAL, ('drops', 'streak', 'drips', 'fangs', 'right hand', 'left hand', 'lily', 'body', *(f'reed {j}' for j in range(len(REEDS))), *(f'{s} gill {i}' for s in ('left', 'right') for i in range(3)))
    actions = {a: (n, beats) for a, (_, n, beats, _, _) in ACTIONS.items()}
    root, rest = 'body', Pose

    def __init__(self, view):
        self.name, self.view = view, VIEWS[view]
        self.sort({id(p): layers(DRAW[view], p) for a in ACTIONS for p in poses(a)}, WITH)

    def poses(self, action):
        return poses(action)

    def canvas(self):
        return canvas()

    def ends(self, part, pose):
        """Where a part's bone begins and where it points, in its own frame."""
        pose = staged(self.name, pose)
        side = -1 if part.startswith('left') else 1
        pts, head = pose.spine(), pose.head()
        if part.endswith('gills'):
            line = gill_line(pose, side, 1)
            return line[0], line[-1]
        if part.endswith('hand'):
            return pose.hand(side)[1:]
        if part == 'reeds':
            return pose.on(.8, 0), pose.on(.8, 0, 14)
        if part == 'lily':
            return head(2, 0, 11), head(2, 0, 18)
        if part in ('pool', 'lip'):
            return (0, 0, 0), (0, 0, 8)
        return {'foot': (pts[4], pts[9]), 'body': (pts[9], pts[-1])}.get(part, (head.o, head(24, 0, 0)))


def job(view):
    fig = Figure(view)
    return path_of(view), len(build(fig, path_of(view))), len(fig.order)


def path_of(view):
    return os.path.join(ROOT, 'handdrawn', 'bog-wyrm.pxo' if view == 'side' else f'bog-wyrm-{view}.pxo')
