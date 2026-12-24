"""The Black Knight (Chapter 12's boss) as Pixelorama projects, one per view, rigged for Skeletor.

The design, from docs/characters/villains-and-bosses.md (2) and docs/script/arc-4-seventy-stones.md: Aldric's soul, bound to the Dark. "He's huge up close." Black plate,
cut as Aldric's old Keeper armour was: one pauldron, the right, with the dent it had on the road; a coat open in front, gold thread along the opening; a cloak in tatters,
burgundy still on its inner side, and on its back what is left of the Keepers' sun. A few hairline cracks with grey-violet light in them. A closed helm with a T cut in
it, and nothing in there but two dying embers, whose outer ends hang: he is tired. Frost on his gauntlets and his shoes, on all he touches. In his left hand the black
lantern, of the same six panes as the family's and dented at the same corner; in his right the black Dawnbreaker. In whatever he does his left foot is forward.

How he is drawn (handdrawn/blackknight/): all of him is laid out once, as solids (lib/plate.py), and inked at the sprite's own size from all eight sides. Black plate has no
colour of its own, so it is lit twice: the cold night from the upper left, and the violet of his lantern on the side where he holds it. The sword and the fire that a
stroke leaves are the pen's (lib/pen.py); his eyes, the clasp and the cracks are placed pixel by pixel. One skeleton poses him for every view. Nothing is ever turned or
stretched as an image.

    python3 -m handdrawn.blackknight          writes art/handdrawn/black-knight.pxo (the side view, facing right) and black-knight-<view>.pxo, the views from the left too.
                                              The projects are the masters from then on: fix and redraw in Pixelorama. It refuses to overwrite them unless given --force.
    python3 -m handdrawn.blackknight --plan   draws the plan of his animations: previews/handdrawn/black-knight-plan.png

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
        where = out('previews', 'handdrawn', 'black-knight-plan.png')
        sheet(where)
        print('wrote', where)
        raise SystemExit
    there = [p for p in map(path_of, DRAW) if os.path.exists(p)]
    if there and '--force' not in sys.argv:
        raise SystemExit(f'{there[0]} exists: it is the master now (edit it in Pixelorama); pass --force to redo them all')
    with ProcessPoolExecutor(len(DRAW)) as at_once:
        for path, n, k in at_once.map(job, DRAW):
            print('wrote', path, n, 'frames', k, 'layers')
