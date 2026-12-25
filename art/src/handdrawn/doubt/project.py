"""His drawings, taken apart into layers and bones and written as Pixelorama projects (lib/rig.py), as the Sentinel's are."""
import os

from builders.common import ROOT
from handdrawn.sentinel import project
from handdrawn.thornmother.project import build

from .drawing import H, W, canvas, layers
from .palette import PAL
from .poses import ACTIONS, poses
from .skeleton import Pose, heading, staged
from .views import DRAW, VIEWS

# small parts share the layer of the one they belong to
WITH = {'candle': 'cake', 'flame': 'cake', 'tin': 'cake', 'twigs': 'broom', 'smear': 'broom', 'haze': 'smoke', 'bow': 'body', 'apron': 'skirt', 'left hand': 'left arm', 'right hand': 'right arm'}


class Figure(project.Figure):
    """Him as he is drawn in one view, in all three of his sizes."""
    size, pal = (W, H), PAL
    loose = ('smoke', 'haze', 'smear', 'flame', 'candle', 'cake', 'tin', 'scarf end', 'broom', 'twigs', 'head', 'bow', 'left hand', 'right hand', 'left arm', 'right arm', 'left leg', 'right leg', 'skirt', 'apron', 'body')
    actions = {a: (n, beats) for a, (_, n, beats, _, _) in ACTIONS.items()}
    root, rest = 'skirt', Pose

    def __init__(self, view):
        self.name, self.view = view, VIEWS[view]
        self.sort({id(p): layers(DRAW[view], p) for a in ACTIONS for p in poses(a)}, WITH)

    def poses(self, action):
        return poses(action)

    def canvas(self):
        return canvas()

    def ends(self, part, pose):
        """Where a part's bone begins and where it points, in pixels of his own frame: his size is in it."""
        pose = staged(self.name, pose)
        side = -1 if part.startswith('left') else 1
        hips, chest, head = pose.hips(), pose.chest(), pose.head()
        if part.endswith('leg'):
            hip, _, ankle, _ = pose.leg(side)
            res = hip, ankle
        elif part.endswith('arm'):
            a, _, w = pose.arm(side)
            res = a, w
        elif part == 'broom':
            at = pose.arm(1)[2]
            res = at, tuple(p + 24 * q for p, q in zip(at, heading(*(pose.broom or (100, -80)))))
        elif part == 'cake':
            f = pose.tray()
            res = f.o, f(0, 0, 12)
        else:
            res = {'skirt': (hips.o, hips(0, 0, -10)), 'body': (chest.o, chest(0, 0, 17)), 'head': (head.o, head(0, 0, 12)), 'scarf': (chest(0, 0, 18), chest(-9, -6, 16)), 'scarf end': (chest(-9, -6, 15), chest(-14, -7, -8)),
                   'smoke': (head(0, 0, 11), head(0, 0, 22))}[part]
        return tuple(tuple(pose.k * c for c in q) for q in res)


def job(view):
    fig = Figure(view)
    return path_of(view), len(build(fig, path_of(view))), len(fig.order)


def path_of(view):
    return os.path.join(ROOT, 'handdrawn', 'lios-doubt.pxo' if view == 'side' else f'lios-doubt-{view}.pxo')
