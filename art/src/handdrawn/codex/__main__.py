"""The Codex Guardian (Chapter 20's boss) as Pixelorama projects, one per view, rigged for Skeletor.

The design, from docs/characters/villains-and-bosses.md and docs/script/arc-7-you-didnt-ask.md: "A giant made of ink and loose pages rises in front of an empty stone pedestal." For a thousand years the Book
that nobody wrote lay there. Seventy years ago it vanished; its ink stayed. It has poured itself out of the floor and has no legs, only a pool that it runs along in. It has dressed in the library's loose
pages: a ragged cloak of them, a ruff, and one stuck here and there where the ink ran down over it. Its head is an open book with silver on its corners, and nobody has ever written in it: its eyes are two
blots, wet enough to run. From the book hangs a ribbon, for somebody once meant to read on. Its right forefinger is a nib. Three things and no more: ink, that is nearly black and throws the light back in
hard little glints; pages, dull and pale; and one gold ribbon.

How it is drawn (handdrawn/codex/): all of it is laid out once, as solids (lib/plate.py), and inked at the sprite's own size from all eight sides; at each place one sees what is nearest there. Every page is
a sheet of its own, torn in its own way, and comes late. The eyes are placed by the pixel. Nothing is ever turned or stretched as an image.

    python3 -m handdrawn.codex          writes art/handdrawn/codex.pxo (the side view, facing right) and codex-<view>.pxo, the views from the left too. The projects are the masters from then on:
                                        fix and redraw in Pixelorama. It refuses to overwrite them unless given --force.
    python3 -m handdrawn.codex --plan   draws the plan of its animations: previews/handdrawn/codex-plan.png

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
        where = out('previews', 'handdrawn', 'codex-plan.png')
        sheet(where)
        print('wrote', where)
        raise SystemExit
    there = [p for p in map(path_of, DRAW) if os.path.exists(p)]
    if there and '--force' not in sys.argv:
        raise SystemExit(f'{there[0]} exists: it is the master now (edit it in Pixelorama); pass --force to redo them all')
    with ProcessPoolExecutor(len(DRAW)) as at_once:
        for path, n, k in at_once.map(job, DRAW):
            print('wrote', path, n, 'frames', k, 'layers')
