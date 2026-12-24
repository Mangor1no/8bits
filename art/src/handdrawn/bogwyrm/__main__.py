"""The Bog Wyrm (Chapter 9's boss) as Pixelorama projects, one per view, rigged for Skeletor.

The design, from docs/script/arc-3-through-a-window.md and docs/characters/villains-and-bosses.md: people drained the merfolk's marsh, and what
is left of it is cracked mud. "The marsh heaves. A huge serpent of mud and shadow rises." Under the mud is a Marshmother, a giant gentle
salamander, and she does what real salamanders do when their pond dries out (Siren lacertina, Siren intermedia): she digs herself in and wears
a skin of mud till the water comes back. So it has a salamander's head, broad and flat and blunt, with no teeth but the mud that hangs from its
lip; three drooping gills to a side, rosy only at their tips; reeds and cattails on its back, a lily on its head that has long been shut; and
two small blue hands, the only thing on it that is not mud. Its mud is the night's violet and shines while it is wet. In the air it dries, from
its head down, and is pale and cracked; and where it breaks, she is under it.

How it is drawn (handdrawn/bogwyrm/): its neck, its skull and its jaw are laid out once, as solids (lib/plate.py), and inked at the sprite's own size
from all eight sides, so its folds run round it unbroken and the light always comes from the upper left; what grows on it is the pen's; its eyes and its
hands are placed pixel by pixel. One skeleton poses it for every view. Nothing is ever turned or stretched as an image.

    python3 -m handdrawn.bogwyrm          writes art/handdrawn/bog-wyrm.pxo (the side view, facing right) and bog-wyrm-<view>.pxo, the views from
                                          the left too. The projects are the masters from then on: fix and redraw in Pixelorama. It
                                          refuses to overwrite them unless given --force.
    python3 -m handdrawn.bogwyrm --plan   draws the plan of its animations: previews/handdrawn/bog-wyrm-plan.png

In a project each group of its drawings is a bone (a group layer) with its drawing for each frame inside. Draw mode shows them at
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
        where = out('previews', 'handdrawn', 'bog-wyrm-plan.png')
        sheet(where)
        print('wrote', where)
        raise SystemExit
    there = [p for p in map(path_of, DRAW) if os.path.exists(p)]
    if there and '--force' not in sys.argv:
        raise SystemExit(f'{there[0]} exists: it is the master now (edit it in Pixelorama); pass --force to redo them all')
    with ProcessPoolExecutor(len(DRAW)) as at_once:
        for path, n, k in at_once.map(job, DRAW):
            print('wrote', path, n, 'frames', k, 'layers')
