"""The Ice Warden (Chapter 11's boss) as Pixelorama projects, one per view, rigged for Skeletor.

The design, from docs/script/arc-4-seventy-stones.md and docs/characters/villains-and-bosses.md: "An orc in black ice, at attention, facing the road." Seventy winters ago
a runner of the Frostpeak went to Concord for help, ran the whole way, twice, and came back with one word. He has stood before the gate ever since, waiting. So he is a
runner who was frozen as he stopped: the wind of his last run still stands in his cloak, stiff as a board, in its hem and in the ice that has grown on his shoulders and
his head, all of it blown the same way. The rest of him is black ice, a few big facets, dark where one looks into it; rime for a cap, brows and a beard of icicles,
tusks of clear ice. Two things on him are warm: the embers of his eyes, and the brass message tube in his left hand, which he has never let go of.

How he is drawn (handdrawn/warden/): his body, his cloak and his head are laid out once, as solids (lib/plate.py), and inked at the sprite's own size from all eight
sides, so the light always comes from the upper left; his spear, the icicles and the lights in the air are the pen's (lib/pen.py), his eyes are placed pixel by pixel. One
skeleton poses him for every view. Nothing is ever turned or stretched as an image.

    python3 -m handdrawn.warden          writes art/handdrawn/ice-warden.pxo (the side view, facing right) and ice-warden-<view>.pxo, the views from the left too. The
                                         projects are the masters from then on: fix and redraw in Pixelorama. It refuses to overwrite them unless given --force.
    python3 -m handdrawn.warden --plan   draws the plan of his animations: previews/handdrawn/ice-warden-plan.png

In a project each group of his drawings is a bone (a group layer) with its drawing for each frame inside. Draw mode shows them at their rest place; the Pose Layer shows
them posed. The timeline runs at 12 frames a second.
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
        where = out('previews', 'handdrawn', 'ice-warden-plan.png')
        sheet(where)
        print('wrote', where)
        raise SystemExit
    there = [p for p in map(path_of, DRAW) if os.path.exists(p)]
    if there and '--force' not in sys.argv:
        raise SystemExit(f'{there[0]} exists: it is the master now (edit it in Pixelorama); pass --force to redo them all')
    with ProcessPoolExecutor(len(DRAW)) as at_once:
        for path, n, k in at_once.map(job, DRAW):
            print('wrote', path, n, 'frames', k, 'layers')
