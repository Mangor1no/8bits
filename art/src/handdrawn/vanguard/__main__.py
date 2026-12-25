"""The Long Night's Vanguard (Chapter 17's boss) as Pixelorama projects, one per view, rigged for Skeletor.

The design, from docs/characters/villains-and-bosses.md and docs/script/arc-6-no-one-offered.md: "Shadows flood Concord's streets." Six peoples have just refused, one after another; Aldric goes
alone. What he meets is the very thing that he hasn't got: a crowd, shoulder to shoulder, each one's shield over the next. And over the crowd one, whom they carry: four of them stand up to
their knees in black water and hold up a great round shield of old bronze, and on it stands their captain. He has a helmet too large for him, a crest from ear to ear, a cloak that is as long
as he is, and a banner twice his height: a black one, with a sun on it that has broken in two. He is as tall as a tower as long as somebody stands under him. On his own feet he
comes up to Lio's chin. Round the four more of them are about to come up: helmets, and eyes like coals.

How it is drawn (handdrawn/vanguard/): all of it is laid out once, as solids (lib/plate.py), and inked at the sprite's own size from all eight sides; at each place one sees what is
nearest there. What is under the water isn't seen. The cloth of the banner is one sheet, and the sun on it goes with it; it flies to the side of his right hand, so that it never
hides his face. Eyes are placed by the pixel. Nothing is ever turned or stretched as an image.

    python3 -m handdrawn.vanguard          writes art/handdrawn/vanguard.pxo (the side view, facing right) and vanguard-<view>.pxo, the views from the left too. The projects are the
                                           masters from then on: fix and redraw in Pixelorama. It refuses to overwrite them unless given --force.
    python3 -m handdrawn.vanguard --plan   draws the plan of its animations: previews/handdrawn/vanguard-plan.png

In a project each group of its drawings is a bone (a group layer) with its drawing for each frame inside. Draw mode shows them at their rest place; the Pose Layer shows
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
        where = out('previews', 'handdrawn', 'vanguard-plan.png')
        sheet(where)
        print('wrote', where)
        raise SystemExit
    there = [p for p in map(path_of, DRAW) if os.path.exists(p)]
    if there and '--force' not in sys.argv:
        raise SystemExit(f'{there[0]} exists: it is the master now (edit it in Pixelorama); pass --force to redo them all')
    with ProcessPoolExecutor(len(DRAW)) as at_once:
        for path, n, k in at_once.map(job, DRAW):
            print('wrote', path, n, 'frames', k, 'layers')
