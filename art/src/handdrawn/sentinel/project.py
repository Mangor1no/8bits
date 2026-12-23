"""His drawings, taken apart into layers and bones and written as Pixelorama projects (lib/rig.py), as the Thornmother's are."""
import os

from PIL import ImageChops

from builders.common import ROOT
from handdrawn.thornmother import project
from lib.pen import colour, flat

from .drawing import H, LEAKS, W, canvas, grip, layers, shield_frame
from .palette import PAL
from .poses import ACTIONS, poses
from .skeleton import SHOULDER, Pose, staged
from .views import DRAW, VIEWS


def touch(a, b):
    """Whether two parts lie on one another anywhere."""
    p, q = a.getbbox(), b.getbbox()
    box = max(p[0], q[0]), max(p[1], q[1]), min(p[2], q[2]), min(p[3], q[3])
    return box[0] < box[2] and box[1] < box[3] and ImageChops.multiply(a.crop(box), b.crop(box)).getbbox() is not None


# small parts share the layer of the one they belong to
WITH = {'eyes': 'helm', 'neck': 'chest', 'right sleeve': 'right shoulder', 'left sleeve': 'left shoulder', 'hilt': 'right arm', 'smear': 'blade', 'guard': 'blade',
        'right tasset': 'tassets', 'left tasset': 'tassets', **{f'smoke {k + 1}': 'smoke' for k in range(len(LEAKS))}}


def fit(drawing, order):
    """The layer (its place in the order) for each part of a drawing, back to front: the lowest of its own that lies over all that
    it covers, or None if there is none. A drawing: [(the layer's name, the parts before it that it covers), ...]"""
    at = []
    for name, under in drawing:
        low = max((at[k] for k in under), default=0)
        if None in at or (k := next((k for k in range(low, len(order)) if order[k] == name), None)) is None:
            return None
        at.append(k)
    return at


def stacked(drawings):
    """An order of layers, back to front, in which every one of these drawings can be laid, with as few of them as may be."""
    order = []
    for d in drawings:
        at = []
        for name, under in d:
            low = max((at[k] for k in under), default=0 if order and at else len(order))
            k = next((k for k in range(low, len(order)) if order[k] == name), None)
            if k is None:
                k = min(low + 1, len(order))
                order.insert(k, name)
                at = [q + (q >= k) for q in at]
            at.append(k)
    again = True
    while again:                                    # leave out what every drawing can do without
        used = [0] * len(order)
        for d in drawings:
            for k in set(fit(d, order)):
                used[k] += 1
        again = False
        for k in sorted(range(len(order)), key=used.__getitem__):
            if all(fit(d, order[:k] + order[k + 1:]) for d in drawings):
                order.pop(k)
                again = True
                break
    return order


class Figure(project.Figure):
    """Him as he is drawn in one view. What lies over what changes as he turns and strikes: a part that has to lie lower or higher
    in some drawing than its own layer allows gets another one, 'blade (2)'. Only parts that really cover each other count."""
    size, pal, loose = (W, H), PAL, tuple(f'smoke {k + 1}' for k in range(len(LEAKS))) + ('eyes', 'helm', 'blade', 'hilt', 'guard', 'shield')
    actions = {a: (n, beats) for a, (_, n, beats, _, _) in ACTIONS.items()}
    root, rest = 'faulds', Pose

    def __init__(self, view):
        self.name, self.view = view, VIEWS[view]
        self.sort({id(p): layers(DRAW[view], p) for a in ACTIONS for p in poses(a)}, WITH)

    def sort(self, made, shared):
        """Finds the layers that all his drawings can be laid in."""
        self._made = made
        plans = {k: [(shared.get(name, name), [i for i in range(n) if touch(d[i][2], mask)]) for n, (name, _, mask) in enumerate(d)] for k, d in self._made.items()}
        names = stacked(list(plans.values()))
        self.order = [name if names[:k].count(name) == 0 else f'{name} ({names[:k].count(name) + 1})' for k, name in enumerate(names)]
        self.parts = dict(zip(self.order, names))
        self._at = {k: fit(plan, names) for k, plan in plans.items()}

    def part_of(self, layer):
        return self.parts[layer]

    def drawn(self, pose):
        return self._made[id(pose)]

    def flat(self, pose):
        return flat(self.drawn(pose), self.pal)

    def grouped(self, pose):
        res = {}
        for (_, ink_, mask), k in zip(self.drawn(pose), self._at[id(pose)]):
            im = colour(ink_, mask, self.pal)
            if self.order[k] in res:
                res[self.order[k]].alpha_composite(im)
            else:
                res[self.order[k]] = im
        return res

    def poses(self, action):
        return poses(action)

    def canvas(self):
        return canvas()

    def ends(self, part, pose):
        """Where a part's bone begins and where it points, in his own frame."""
        pose = staged(self.name, pose)
        side = -1 if part.startswith('left') else 1
        hips, chest, helm = pose.hips(), pose.chest(), pose.helm()
        if part.endswith('leg'):
            hip, _, ankle, _ = pose.leg(side)
            return hip, ankle
        if part == 'tassets':
            return hips(8.6, 0, -4), hips(9, 0, -14)
        if part.endswith('arm'):
            return pose.arm(side)[1:]
        if part.endswith('shoulder'):
            f, r, z = SHOULDER
            return chest(f, side * r, z), chest(f, side * (r + 2), z + 9)
        if part == 'smoke':
            return chest(-5, 0, 19), chest(-7, 0, 31)
        if part == 'blade':
            at, way = grip(pose)
            return at, tuple(p + 30 * q for p, q in zip(at, way))
        if part == 'shield':
            f = shield_frame(pose)
            return f.o, f(0, 0, 12)
        return {'faulds': (hips.o, hips(0, 0, 8)), 'chest': (chest.o, chest(0, 0, 18))}.get(
            part, (helm.o, helm(0, 0, 14)))


def job(view):
    fig = Figure(view)
    return path_of(view), len(project.build(fig, path_of(view))), len(fig.order)


def path_of(view):
    return os.path.join(ROOT, 'handdrawn', 'sentinel.pxo' if view == 'side' else f'sentinel-{view}.pxo')
