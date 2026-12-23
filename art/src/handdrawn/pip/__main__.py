"""Shadowed Pip (Chapter 6's boss) as Pixelorama projects, one per view, rigged for Skeletor.

The design, from docs/characters/villains-and-bosses.md and docs/script/arc-2-which-one-is-you.md: Wren's little brother, eight
years old, in the shadow of the village well, "a small boy wrapped in darkness", holding a wooden toy guard that is painted to
look like her. What wraps him is what every child has under the bed: the dark has put on his own blanket (night violet, satin
edge, stars and a moon stitched on it, held with a clothes-peg, two corners that stand up like ears), and it has the face that a
child draws on a monster, two round eyes and a zigzag. It plays his games, and it cheats. He stands before it, barefoot, scared, its
hands on his shoulders, and hides behind his toy guard.

How he is drawn (handdrawn/pip/): the blanket is laid out once, as a solid (lib/plate.py), and inked at the sprite's own size from
all eight sides, so the light always comes from the upper left; the faces, the toy and the hands are placed pixel by pixel. One
skeleton poses the two of them for every view. Nothing is ever turned or stretched as an image.

    python3 -m handdrawn.pip          writes art/handdrawn/pip.pxo (the side view, facing right) and pip-<view>.pxo, the views from
                                      the left too. The projects are the masters from then on: fix and redraw in Pixelorama. It
                                      refuses to overwrite them unless given --force.
    python3 -m handdrawn.pip --plan   draws the plan of his animations: previews/handdrawn/pip-plan.png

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
        where = out('previews', 'handdrawn', 'pip-plan.png')
        sheet(where)
        print('wrote', where)
        raise SystemExit
    there = [p for p in map(path_of, DRAW) if os.path.exists(p)]
    if there and '--force' not in sys.argv:
        raise SystemExit(f'{there[0]} exists: it is the master now (edit it in Pixelorama); pass --force to redo them all')
    with ProcessPoolExecutor(len(DRAW)) as at_once:
        for path, n, k in at_once.map(job, DRAW):
            print('wrote', path, n, 'frames', k, 'layers')
