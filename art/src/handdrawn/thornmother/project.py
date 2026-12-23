"""Her drawings, taken apart into layers and bones and written as Pixelorama projects (lib/rig.py)."""
import math
import os

from PIL import Image

from builders.common import ROOT
from lib.pen import colour, faults
from lib.rig import Bone, Rig, bone_angle

from . import DRAW, VIEWS
from .drawing import CX, GY, H, W, ink, layers
from .palette import PAL
from .poses import ACTIONS, FPS, poses
from .skeleton import HEAD, NECK, SHOULDER, Pose

# the layers of each view, back to front (views.draw): a part that is before her in some poses and behind her in others has one
# for each; the rest of the canes and strands that lie together share theirs
FRONT = ['smear behind', 'whip behind', 'thorns', 'sparks', 'veil behind', 'far arm', 'gown', 'trunk', 'light', 'near arm', 'light held',
         'veil', 'glints', 'hood', 'face', 'smear', 'left arm', 'right arm', 'light over', 'whip', 'tears']
BACK = ['smear behind', 'whip behind', 'thorns', 'sparks', 'veil behind', 'left arm behind', 'right arm behind', 'gown', 'trunk',
        'hood', 'veil', 'glints', 'thorns over', 'sparks over', 'smear', 'left arm', 'right arm', 'whip', 'tears']
NAMES = {'cane': 'thorns', 'strand': 'veil'}
ASIDE = 5, 6                                        # the canvas's top left: where the handles of undrawn parts line up


def grouped(view, pose):
    """Her parts in this drawing, those of one layer laid together: {layer: its image}, back to front."""
    order, res, at = FRONT if view in ('down', 'down-side', 'side') else BACK, {}, 0
    for name, ink_, mask in layers(DRAW[view], pose):
        name = NAMES.get(name, name)
        at = next((i for i in range(at, len(order)) if part_of(order[i]) == name), None)
        assert at is not None, f'{view}: {name} lies where no layer is for it'
        im = colour(ink_, mask, PAL)
        if order[at] in res:
            res[order[at]].alpha_composite(im)
        else:
            res[order[at]] = im
    return res


def part_of(layer):
    """The part a layer holds."""
    for word in (' over', ' behind', ' held'):
        layer = layer.removesuffix(word)
    return {'far arm': 'left arm', 'near arm': 'right arm', 'glints': 'sparks'}.get(layer, layer)


def bone(view, layer, pose):
    """Where a layer's bone is in a pose, and the way it points: ((x, y), radians), on the canvas."""
    v, part = VIEWS[view], part_of(layer)
    if part.endswith(' arm'):
        side = 1 if part == 'right arm' else -1
        a, b = pose.body(0, side * SHOULDER[0], SHOULDER[1]), pose.hand(side)
    elif part in ('whip', 'smear', 'tears'):
        a = pose.hand(1) if part != 'tears' else pose.body(0, 0, NECK)
        b = pose.whip[-1] if part == 'whip' and pose.whip else (a[0], a[1], a[2] + 8)
    elif part == 'light':
        a = pose.light()
        b = a[0], a[1], a[2] + 6
    else:
        a, b = {'gown': ((0, 0, 0), (0, 0, 36)), 'trunk': (pose.body(0, 0, 40), pose.body(0, 0, NECK)),
                'face': (pose.head(), pose.body(10, 0, HEAD)), 'hood': (pose.body(0, 0, NECK), pose.body(0, 0, HEAD + 14))}.get(
            part, (pose.body(0, 0, HEAD + 8), pose.body(-8 if part == 'veil' else 0, 0, HEAD + (0 if part == 'veil' else 24))))
    a, b = v.at(*a), v.at(*b)
    if math.dist(a, b) < 1:
        b = a[0], a[1] + 1
    x, y = min(max(round(CX + a[0]), 0), W - 1), min(max(round(GY - a[1]), 0), H - 1)
    return (x, y), bone_angle(b[0] - a[0], a[1] - b[1])


def rig(view):
    rest, order = Pose(), FRONT if view in ('down', 'down-side', 'side') else BACK
    bones = [Bone('gown', None, *bone(view, 'gown', rest), 24)]
    bones += [Bone(layer, 'gown', *bone(view, layer, rest), 12) for layer in order if layer != 'gown']
    return Rig((W, H), bones, order)


def frame(r, view, pose):
    """One drawing, taken apart for the rig: {layer: (its image, where that lies at rest, its bone's move, its angle)}."""
    drawn, parts, idle = grouped(view, pose), {}, 0
    for layer in r.order:
        (x, y), angle = bone(view, layer, pose)
        dx, dy = x - r.bones[layer].pivot[0], y - r.bones[layer].pivot[1]
        im = drawn.get(layer)
        box = im.getbbox() if im else None
        if box:                                     # at rest it must still lie inside the canvas
            dx, dy = min(max(dx, box[2] - W), box[0]), min(max(dy, box[3] - H), box[1])
            parts[layer] = im.crop(box), (box[0] - dx, box[1] - dy), (dx, dy), angle
        else:                                       # not drawn here: its handle waits aside, off the handles that are
            x, y = r.bones[layer].pivot
            parts[layer] = Image.new('RGBA', (1, 1)), (0, 0), (ASIDE[0] - x, ASIDE[1] + 7 * idle - y), 0.0
            idle += 1
    return parts


def build(view, path):
    """Writes the view's project. -> its posed frames"""
    r, frames, tags, durations, flat = rig(view), [], [], [], []
    for action, (_, n, beats, _, _) in ACTIONS.items():
        tags.append((f'{action} {view}', len(frames), len(frames) + n - 1))
        frames += [frame(r, view, p) for p in poses(action)]
        flat += [ink(DRAW[view], p) for p in poses(action)]
        for i, (p, im) in enumerate(zip(poses(action), flat[-n:])):
            for fault in faults(im):
                if not (p.drops and 'loose' in fault):      # (her tears are)
                    print(f'  {action} {view} {i}: {fault}')
        durations += [float(beats)] * n
    posed = r.write(path, frames, tags, durations, float(FPS))
    for i, (a, b) in enumerate(zip(posed, flat)):
        assert a.tobytes() == b.tobytes(), f'{view}: frame {i} comes out of the rig changed'
    return posed


def job(view):
    return path_of(view), len(build(view, path_of(view)))


def path_of(view):
    return os.path.join(ROOT, 'handdrawn', 'thornmother.pxo' if view == 'side' else f'thornmother-{view}.pxo')
