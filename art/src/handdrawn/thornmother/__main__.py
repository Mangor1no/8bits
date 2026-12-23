"""The Thornmother (Chapter 2's boss) as Pixelorama projects, one per view, rigged for Skeletor.

The design, from docs/characters/villains-and-bosses.md: a towering tangle of black thorns with a sorrowful face, amber sparks
among them: a bowed mother in a hood of brambles, rooted to the ground, who holds the last of the oak's light in her hands and
rocks it. Under the shadow is Old Mother Oak.

How she is drawn (handdrawn/thornmother/): as the Gloomhound is, by the pen at the sprite's own size (lib/pen.py), her face pixel
by pixel; one skeleton poses her for all eight directions. Nothing is ever turned or stretched as an image.

    python3 -m handdrawn.thornmother           writes art/handdrawn/thornmother.pxo (the side view, facing right) and
                                               thornmother-<view>.pxo (down, down-side, up-side, up; the left ones are
                                               mirrored by the build). The projects are the masters from then on: fix and
                                               redraw in Pixelorama. It refuses to overwrite them unless given --force.
    python3 -m handdrawn.thornmother --plan    draws the plan of her animations: previews/handdrawn/thornmother-plan.png

In a project each group of her drawings is a bone (a group layer) with its drawing for each frame inside. Draw mode shows them at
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
        where = out('previews', 'handdrawn', 'thornmother-plan.png')
        sheet(where)
        print('wrote', where)
        raise SystemExit
    there = [p for p in map(path_of, DRAW) if os.path.exists(p)]
    if there and '--force' not in sys.argv:
        raise SystemExit(f'{there[0]} exists: it is the master now (edit it in Pixelorama); pass --force to redo them all')
    with ProcessPoolExecutor(len(DRAW)) as at_once:
        for path, n in at_once.map(job, DRAW):
            print('wrote', path, n, 'frames')
