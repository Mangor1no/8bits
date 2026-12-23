"""The Shade Sentinel (Chapter 3's boss) as Pixelorama projects, one per view, rigged for Skeletor.

The design, from docs/characters/villains-and-bosses.md: a suit of hollow armour full of shadow that guards the ruined tower. Iron
with bronze trims gone green, rust where it weeps; a bucket of a helm with two embers in its slit; a crack down his breastplate and
in it a leather journal, Aldric's; the Keepers' sun, faded, on a shield as tall as Lio, and a notched greatsword. Nothing but
shadow holds him together: beaten, it goes out of him, and an empty suit sits there.

How he is drawn (handdrawn/sentinel/): each plate is laid out once, as a solid (lib/plate.py), and inked at the sprite's own size
from all eight sides, so his sword stays in his right hand and the light always comes from the upper left; his shadow is drawn by
the pen (lib/pen.py). One skeleton poses him for every view. Nothing is ever turned or stretched as an image.

    python3 -m handdrawn.sentinel              writes art/handdrawn/sentinel.pxo (the side view, facing right) and sentinel-<view>.pxo,
                                               the views from the left too. The projects are the masters from then on: fix and
                                               redraw in Pixelorama. It refuses to overwrite them unless given --force.
    python3 -m handdrawn.sentinel --plan       draws the plan of his animations: previews/handdrawn/sentinel-plan.png

In a project each group of his drawings is a bone (a group layer) with its drawing for each frame inside. Draw mode shows them at
their rest place; the Pose Layer shows them posed. The timeline runs at 12 frames a second.
"""
import os
import sys
from concurrent.futures import ProcessPoolExecutor

from builders.common import out

from . import DRAW
from .plan import sheet
from .project import job, path_of

if __name__ == '__main__':
    if '--plan' in sys.argv:
        where = out('previews', 'handdrawn', 'sentinel-plan.png')
        sheet(where)
        print('wrote', where)
        raise SystemExit
    there = [p for p in map(path_of, DRAW) if os.path.exists(p)]
    if there and '--force' not in sys.argv:
        raise SystemExit(f'{there[0]} exists: it is the master now (edit it in Pixelorama); pass --force to redo them all')
    with ProcessPoolExecutor(len(DRAW)) as at_once:
        for path, n, k in at_once.map(job, DRAW):
            print('wrote', path, n, 'frames', k, 'layers')
