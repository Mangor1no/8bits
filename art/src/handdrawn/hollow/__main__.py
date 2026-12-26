"""The Hollow Vanguard (Chapter 25's boss) as Pixelorama projects, one per view, rigged for Skeletor.

The design, from docs/characters/villains-and-bosses.md, supporting-cast.md and docs/script/arc-6-no-one-offered.md and arc-9-once-and-for-all.md: six shadows that block the road to the black throne, the echoes of the six
who sat at the table seventy years ago and were asked for their light, and each stood up and turned his back: the lord of the dwarves, the warchief of the orcs, the queen of the merfolk, the chief of the beastkin, the king
of Aurel, and young Ithiel, who opened his mouth and closed it again. Heads of state, so each has a staff of office with his people's Beacon on it, and none of the six is lit.

They are one skeleton in six sizes, and one set of poses. An echo is the one he was, in the colours of the night: once somebody has answered him, the same drawing stands there in his own (palette.PALS).

    python3 -m handdrawn.hollow          writes art/handdrawn/hollow-vanguard.pxo (the side view, facing right) and hollow-vanguard-<view>.pxo, the views from the left too. The projects are the masters from then on: fix
                                         and redraw in Pixelorama. It refuses to overwrite them unless given --force.
    python3 -m handdrawn.hollow --plan   draws the plan of their animations: previews/handdrawn/hollow-vanguard-plan.png

In a project each group of drawings is a bone (a group layer) with its drawing for each frame inside. Draw mode shows them at their rest place; the Pose Layer shows them posed. The timeline runs at 12 frames a second. The
king's actions have plain names, the others' begin with who it is (dwarf_walk).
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
        where = out('previews', 'handdrawn', 'hollow-vanguard-plan.png')
        sheet(where)
        print('wrote', where)
        raise SystemExit
    there = [p for p in map(path_of, DRAW) if os.path.exists(p)]
    if there and '--force' not in sys.argv:
        raise SystemExit(f'{there[0]} exists: it is the master now (edit it in Pixelorama); pass --force to redo them all')
    with ProcessPoolExecutor(len(DRAW)) as at_once:
        for path, n, k in at_once.map(job, DRAW):
            print('wrote', path, n, 'frames', k, 'layers')
