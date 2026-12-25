"""The Gloom Colossus (Chapter 23's boss) as Pixelorama projects, one per view, rigged for Skeletor.

The design, from docs/characters/villains-and-bosses.md (2) and docs/script/arc-8-unite-the-lights.md: "a silent shadow giant as tall as the Keeper's Tower", at noon, with the sun out. It is nobody. It is a thousand small
ones in hoods who are so afraid of the dark that they have climbed on one another's shoulders, as the people of Catalonia do when they build their towers: a broad foot, and those at the bottom carry all of it. Where others
have a head it has the black sun, with its thin ring of light, and it looks at one with the one bead on it. It has the shape that a man's shadow has in the evening, stood up: half of it is legs. And it never makes a sound.

"Just stand next to each other. For one night," says Lio to six armies. These stand on each other. That is the whole fight.

    python3 -m handdrawn.colossus          writes art/handdrawn/colossus.pxo (the side view, facing right) and colossus-<view>.pxo, the views from the left too. The projects are the masters from then on: fix and redraw in
                                           Pixelorama. It refuses to overwrite them unless given --force.
    python3 -m handdrawn.colossus --plan   draws the plan of its animations: previews/handdrawn/colossus-plan.png

In a project each group of its drawings is a bone (a group layer) with its drawing for each frame inside. Draw mode shows them at their rest place; the Pose Layer shows them posed. The timeline runs at 12 frames a second.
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
        where = out('previews', 'handdrawn', 'colossus-plan.png')
        sheet(where)
        print('wrote', where)
        raise SystemExit
    there = [p for p in map(path_of, DRAW) if os.path.exists(p)]
    if there and '--force' not in sys.argv:
        raise SystemExit(f'{there[0]} exists: it is the master now (edit it in Pixelorama); pass --force to redo them all')
    with ProcessPoolExecutor(len(DRAW)) as at_once:
        for path, n, k in at_once.map(job, DRAW):
            print('wrote', path, n, 'frames', k, 'layers')
