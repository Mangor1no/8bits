"""His drawings, taken apart into layers and bones and written as Pixelorama projects (lib/rig.py), as the Sentinel's are."""
import os

from builders.common import ROOT
from handdrawn.sentinel import project
from handdrawn.thornmother.project import build

from .drawing import CX, GY, H, W, canvas, jaw_frame, layers, on_body, on_head
from .palette import PAL
from .poses import ACTIONS, poses
from .skeleton import Pose, staged
from .views import DRAW, VIEWS

# small parts share the layer of the one they belong to
WITH = {'eyes': 'head', 'right ear': 'head', 'left ear': 'head', 'right tusk': 'jaw', 'left tusk': 'jaw', 'swoosh': 'jaw', 'brambles': 'body', 'mane': 'body'}


class Figure(project.Figure):
    """Him as he is drawn in one view."""
    size, pal, loose = (W, H), PAL, ('eyes', 'head', 'jaw', 'swoosh', 'thicket', 'thicket behind', 'body', 'tail')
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
        """Where a part's bone begins and where it points, in his own frame."""
        pose = staged(self.name, pose)
        if part.endswith('leg'):
            pts = pose.leg(('r' if part.startswith('right') else 'l') + ('f' if 'fore' in part else 'h'))
            return pts[1], pts[3]
        head = pose.skull()
        return {'body': (pose.back(-22, 0, 33), pose.back(8, 0, 33)), 'head': (head.o, head(24, 0, 0)), 'jaw': (jaw_frame(pose).o, jaw_frame(pose)(20, 0, -3)),
                'thicket': (on_body(pose, 0, 0), on_body(pose, 0, 0, 24)), 'thicket behind': (on_body(pose, -8, 0), on_body(pose, -8, 0, 24)),
                'tail': (on_body(pose, 37, 14), on_body(pose, 38, 14, 10))}[part]


def job(view):
    fig = Figure(view)
    return path_of(view), len(build(fig, path_of(view))), len(fig.order)


def path_of(view):
    return os.path.join(ROOT, 'handdrawn', 'bramblebeast.pxo' if view == 'side' else f'bramblebeast-{view}.pxo')
