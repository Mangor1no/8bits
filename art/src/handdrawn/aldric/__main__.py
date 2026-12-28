"""The Hollow Keeper of the last chapter as Pixelorama projects, one per view, rigged for Skeletor.

The design, from docs/characters/villains-and-bosses.md (2) and docs/script/arc-9-once-and-for-all.md: Aldric, without a helm, on the black throne. The Night that he carried on his back in Chapter 21 is
off it: it stands behind his head now, a black sun with a white-hot rim, for in this place it is noon and the sun is gone. His hair and his beard are white as frost, and frost is on all that his hands and
his feet have touched. In the last third his armour breaks open: there is an old man in a burgundy coat, the Keeper's coat, with a gold thread in it, and the light in him is violet now, gold now.

How he is drawn (handdrawn/aldric/): with the solids of the Black Knight (handdrawn/blackknight/) and the face of Chapter 21 (handdrawn/hollowkeeper/), for he is the same man; and anew his hair, a lock at
a time, his beard, the black sun, the cloak that drags on the ground, and what a stroke of his leaves in the air: a crescent of an eclipse. In the last third there is a wind, and it blows to the left of the
picture whichever way he stands.

    python3 -m handdrawn.aldric          writes art/handdrawn/hollow-keeper.pxo (the side view, facing right) and hollow-keeper-<view>.pxo, and hollow-keeper-marks.json: where in every drawing his left fist is, the
                                         flame of his lantern, and his right fist. The projects are the masters from then on: fix and redraw in Pixelorama. It refuses to overwrite them unless given --force.
    python3 -m handdrawn.aldric --plan   draws the plan of his animations: previews/handdrawn/hollow-keeper-plan.png

In a project each group of his drawings is a bone (a group layer) with its drawing for each frame inside. Draw mode shows them at their rest place; the Pose Layer shows them posed. The timeline runs at 12
frames a second.
"""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

from builders.common import out

from . import DRAW
from .plan import sheet
from .poses import ACTIONS
from .project import EIGHT, MARKS, job, path_of

if __name__ == '__main__':
    if '--plan' in sys.argv:
        where = out('previews', 'handdrawn', 'hollow-keeper-plan.png')
        sheet(where)
        print('wrote', where)
        raise SystemExit
    there = [p for p in map(path_of, DRAW) if os.path.exists(p)]
    if there and '--force' not in sys.argv:
        raise SystemExit(f'{there[0]} exists: it is the master now (edit it in Pixelorama); pass --force to redo them all')
    marks = {}
    with ProcessPoolExecutor(len(DRAW)) as at_once:
        for path, n, k, view, his in at_once.map(job, DRAW):
            print('wrote', path, n, 'frames', k, 'layers')
            marks[view] = his
    with open(MARKS, 'w') as fh:
        json.dump({a: [marks[v][a] for v in EIGHT] for a in ACTIONS}, fh, indent=0)
    print('wrote', MARKS)
