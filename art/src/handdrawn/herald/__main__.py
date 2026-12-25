"""The Night Herald (Chapter 24's boss) as Pixelorama projects, one per view, rigged for Skeletor.

The design, from docs/characters/villains-and-bosses.md (2) and docs/script/arc-8-unite-the-lights.md: a tall figure of shadow with a horn, floating above the black army, who says that it always falls. A herald is
nobody: he wears the arms of the one he speaks for, he has that one's words, and it is treason to strike him. So he is a robe that hangs in the air, with a herald's tabard over it, stiff as a playing card, and
on it the black sun; and over that an ivory mask whose eyes are shut and whose mouth never is. His horn is a carnyx, the war horn that was taller than whoever blew it and ended in the head of a beast. His ends in a
cock's: a cock that crows in the night means that somebody dies. The feathers of its tail are on his cap.

At the end his horn bursts, he opens his eyes for the first time, and there was nobody in the robe.

    python3 -m handdrawn.herald          writes art/handdrawn/herald.pxo (the side view, facing right) and herald-<view>.pxo, the views from the left too. The projects are the masters from then on: fix and redraw
                                         in Pixelorama. It refuses to overwrite them unless given --force.
    python3 -m handdrawn.herald --plan   draws the plan of his animations: previews/handdrawn/herald-plan.png

In a project each group of his drawings is a bone (a group layer) with its drawing for each frame inside. Draw mode shows them at their rest place; the Pose Layer shows them posed. The timeline runs at 12
frames a second.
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
        where = out('previews', 'handdrawn', 'herald-plan.png')
        sheet(where)
        print('wrote', where)
        raise SystemExit
    there = [p for p in map(path_of, DRAW) if os.path.exists(p)]
    if there and '--force' not in sys.argv:
        raise SystemExit(f'{there[0]} exists: it is the master now (edit it in Pixelorama); pass --force to redo them all')
    with ProcessPoolExecutor(len(DRAW)) as at_once:
        for path, n, k in at_once.map(job, DRAW):
            print('wrote', path, n, 'frames', k, 'layers')
