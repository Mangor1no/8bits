"""The Echo of the Last Night (Chapter 16's boss) as Pixelorama projects, one per view, rigged for Skeletor.

The design, from docs/characters/villains-and-bosses.md and docs/script/arc-6-no-one-offered.md: "In the great council hall, a huge shadow rises: the memory of the Long Night
itself", with six carved symbols glowing in it. On that night six peoples stood round one table, everybody shouting, nobody listening; and that is what it still does. A giant of
night, from the waist up, grows out of the round table and leans on it with both its fists, like one who shouts a meeting down. Three blocks of colour: the night it is made of,
with stars in it that stand still however it moves, for it is a hole one looks through; the silver of a chain of office with a medal for each of the six peoples; and the embers
of its eyes. It has no mouth. From its head rises what rises from a flame that has just gone out. Behind it stands what it was a moment ago, flat and paler, and a moment before
that: in its hall everything comes back. When somebody answers, it holds its ears shut.

How it is drawn (handdrawn/echo/): all of it is laid out once, as solids (lib/plate.py), and inked at the sprite's own size from all eight sides; at each place one sees what is
nearest there. The table stays as it is, whichever way the Echo turns. Its eyes, the six signs and its stars are placed by the pixel. Nothing is ever turned or stretched as an
image.

    python3 -m handdrawn.echo          writes art/handdrawn/echo.pxo (the side view, facing right) and echo-<view>.pxo, the views from the left too. The projects are the
                                       masters from then on: fix and redraw in Pixelorama. It refuses to overwrite them unless given --force.
    python3 -m handdrawn.echo --plan   draws the plan of its animations: previews/handdrawn/echo-plan.png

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
        where = out('previews', 'handdrawn', 'echo-plan.png')
        sheet(where)
        print('wrote', where)
        raise SystemExit
    there = [p for p in map(path_of, DRAW) if os.path.exists(p)]
    if there and '--force' not in sys.argv:
        raise SystemExit(f'{there[0]} exists: it is the master now (edit it in Pixelorama); pass --force to redo them all')
    with ProcessPoolExecutor(len(DRAW)) as at_once:
        for path, n, k in at_once.map(job, DRAW):
            print('wrote', path, n, 'frames', k, 'layers')
