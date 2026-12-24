"""The Avalanche Troll (Chapter 10's boss) as Pixelorama projects, one per view, rigged for Skeletor.

The design, from docs/script/arc-4-seventy-stones.md and docs/characters/villains-and-bosses.md: "A mountain of snow stands up. It has arms. It is angry."
Old Grumbles naps by the pass every winter, in his knitted nightcap, and the shadow has woken him too early. So he is a mountain: a hump with the snow
lying on it down to a jagged snow line, his dark violet pelt below it, brows of snow, cuffs of snow where he has stood in it, and slate-grey fists that
he walks on, as a gorilla does on its knuckles (Kittelsen's mountain troll is a mountain, too). Only two things on him are warm: the ember eyes, and
the red and cream nightcap, the one thing of Old Grumbles that the shadow has left him. It comes after everything he does, late.

How it is drawn (handdrawn/troll/): his bulk, his limbs, his head and his nightcap are laid out once, as solids (lib/plate.py), and inked at the sprite's
own size from all eight sides, so the snow line runs round him unbroken and the light always comes from the upper left; his ears, his tusks and the snow in
the air are the pen's; his eyes are placed pixel by pixel. One skeleton poses him for every view. Nothing is ever turned or stretched as an image.

    python3 -m handdrawn.troll          writes art/handdrawn/avalanche-troll.pxo (the side view, facing right) and avalanche-troll-<view>.pxo, the views from
                                        the left too. The projects are the masters from then on: fix and redraw in Pixelorama. It
                                        refuses to overwrite them unless given --force.
    python3 -m handdrawn.troll --plan   draws the plan of his animations: previews/handdrawn/avalanche-troll-plan.png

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
        where = out('previews', 'handdrawn', 'avalanche-troll-plan.png')
        sheet(where)
        print('wrote', where)
        raise SystemExit
    there = [p for p in map(path_of, DRAW) if os.path.exists(p)]
    if there and '--force' not in sys.argv:
        raise SystemExit(f'{there[0]} exists: it is the master now (edit it in Pixelorama); pass --force to redo them all')
    with ProcessPoolExecutor(len(DRAW)) as at_once:
        for path, n, k in at_once.map(job, DRAW):
            print('wrote', path, n, 'frames', k, 'layers')
