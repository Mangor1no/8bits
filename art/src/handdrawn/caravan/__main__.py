"""The Lost Caravan (Chapter 7's boss) as Pixelorama projects, one per view, rigged for Skeletor.

The design, from docs/characters/villains-and-bosses.md and docs/script/arc-3-through-a-window.md: "A ghostly wagon made of shadow rolls out of
the fog, pulled by nothing, hands reaching from inside. MINE... ALL OF IT... MINE..." So it has no horse, only the shafts, the collar and the
bells of one: it hauls itself along by its own two arms. They are long and thin, in the company's blue, patched at the elbows: the patched blue
jacket is the clue of who is in there, and the canvas is patched with the same cloth. In the dark under its hood hang two lanterns: its eyes.
Smaller hands hold on to the rail, and somebody looks out of each hole in the canvas.

How it is drawn (handdrawn/caravan/): bed, wheels and canvas are solids laid out once (lib/plate.py) and inked at the sprite's own size from all
eight sides, so a patch sits right in every view and the light always comes from the upper left; its arms, hands, eyes and rags are the pen's.
One skeleton poses it for every view. Nothing is ever turned or stretched as an image.

    python3 -m handdrawn.caravan          writes art/handdrawn/caravan.pxo (the side view, facing right) and caravan-<view>.pxo, the views
                                          from the left too. The projects are the masters from then on: fix and redraw in Pixelorama. It
                                          refuses to overwrite them unless given --force.
    python3 -m handdrawn.caravan --plan   draws the plan of its animations: previews/handdrawn/caravan-plan.png

In a project each group of its drawings is a bone (a group layer) with its drawing for each frame inside. Draw mode shows them at their rest
place; the Pose Layer shows them posed. The timeline runs at 12 frames a second.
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
        where = out('previews', 'handdrawn', 'caravan-plan.png')
        sheet(where)
        print('wrote', where)
        raise SystemExit
    there = [p for p in map(path_of, DRAW) if os.path.exists(p)]
    if there and '--force' not in sys.argv:
        raise SystemExit(f'{there[0]} exists: it is the master now (edit it in Pixelorama); pass --force to redo them all')
    with ProcessPoolExecutor(len(DRAW)) as at_once:
        for path, n, k in at_once.map(job, DRAW):
            print('wrote', path, n, 'frames', k, 'layers')
