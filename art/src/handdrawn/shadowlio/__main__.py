"""Shadow Lio (Chapter 26's boss) as Pixelorama projects, one per view, rigged for Skeletor.

The design, from docs/characters/villains-and-bosses.md and docs/script/arc-9-once-and-for-all.md: ink pours off the pages of the Book and takes shape: Lio, older, in black Keeper armour, a black lantern in his hand. Lio if he
had said yes. "No more waiting for anyone. No more asking." He has no scarf, for a scarf is something somebody has knitted for you. He is ink and not smoke, and it runs off him upwards.

How he is drawn (handdrawn/shadowlio/): solids turned to each of the eight views, his face and his open hand placed pixel by pixel. All of him is made of the Book: the ink is his coat, and where the coat turns its inner side out,
at the collar, the lapels and all the way down its front edges, one sees that it is lined with pages, with writing on them; the silver corners of the Book's cover sit on the corners of the coat, and its clasp is his belt. His
sword is a pen: a nib as long as an arm, with the slit and the breather hole. On his back is the Keepers' sun, and it has gone out. He has Lio's hair, which won't lie down, and Lio's face, ten years older; he had the same
teacher, too, so his left foot is forward.

    python3 -m handdrawn.shadowlio          writes art/handdrawn/shadow-lio.pxo (the side view, facing right) and shadow-lio-<view>.pxo, and shadow-lio-marks.json: where on him, in every drawing, the six cracks can be, his flame
                                            and the point of his sword. The projects are the masters from then on: fix and redraw in Pixelorama. It refuses to overwrite them unless given --force.
    python3 -m handdrawn.shadowlio --plan   draws the plan of his animations: previews/handdrawn/shadow-lio-plan.png

In a project each group of his drawings is a bone (a group layer) with its drawing for each frame inside. Draw mode shows them at their rest place; the Pose Layer shows them posed. The timeline runs at 12 frames a second.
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
        where = out('previews', 'handdrawn', 'shadow-lio-plan.png')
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
