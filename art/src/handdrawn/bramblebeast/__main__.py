"""The Bramblebeast (Chapter 4's boss) as Pixelorama projects, one per view, rigged for Skeletor.

The design, from docs/characters/villains-and-bosses.md: a huge boar wrapped in black brambles. A hump of shoulders over short legs, a
wedge of a head with bone tusks and two embers under a heavy brow, a coat of night violet, black on his legs and down his back, paler
on his muzzle; canes edged with violet light, wound round him and standing on his back, which lie flat before they burst open. The one
thing on him that no shadow could make is his curly pink tail: burn the brambles off and Truffle is left, a tiny, confused piglet with
the same tail.

How he is drawn (handdrawn/bramblebeast/): his body, head and legs are laid out once, as solids (lib/plate.py), and inked at the
sprite's own size from all eight sides, so his coat has one pattern and one light, always from the upper left; the canes, the tail and
the tusks are drawn by the pen (lib/pen.py) from places on that body. One skeleton poses him for every view. Nothing is ever turned or
stretched as an image.

    python3 -m handdrawn.bramblebeast              writes art/handdrawn/bramblebeast.pxo (the side view, facing right) and
                                                   bramblebeast-<view>.pxo, the views from the left too. The projects are the masters
                                                   from then on: fix and redraw in Pixelorama. It refuses to overwrite them unless
                                                   given --force.
    python3 -m handdrawn.bramblebeast --plan       draws the plan of his animations: previews/handdrawn/bramblebeast-plan.png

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
        where = out('previews', 'handdrawn', 'bramblebeast-plan.png')
        sheet(where)
        print('wrote', where)
        raise SystemExit
    there = [p for p in map(path_of, DRAW) if os.path.exists(p)]
    if there and '--force' not in sys.argv:
        raise SystemExit(f'{there[0]} exists: it is the master now (edit it in Pixelorama); pass --force to redo them all')
    with ProcessPoolExecutor(len(DRAW)) as at_once:
        for path, n, k in at_once.map(job, DRAW):
            print('wrote', path, n, 'frames', k, 'layers')
