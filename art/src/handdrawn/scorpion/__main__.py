"""The Sandshade Scorpion (Chapter 13's boss) as Pixelorama projects, one per view, rigged for Skeletor.

The design, from docs/characters/villains-and-bosses.md and docs/script/arc-5-two-pairs-of-hands.md: "a giant scorpion of black glass and sand", under the red desert's sun.
"Big bug. Bad bug." It is built as real ones are: all six pairs of limbs on the front part, under one shield; a broad back of plates, each over the next; and a tail as long
as all the rest, carried over its back. Three blocks of colour: black glass, violet where the sky stands in it and wine-red below, where the desert does; packed sand in every
joint and at its flanks; and the heat. Its tail is five glasses and a bulb, and glowing sand runs through them to the sting: one sees how much there is left. Where the hot
sting meets sand, that turns to glass. It carries its tail over its right side, so no view is the mirror of another.

How it is drawn (handdrawn/scorpion/): all of it is laid out once, as solids (lib/plate.py), and inked at the sprite's own size from all eight sides; at each place one sees
what is nearest there. Glass is a few big facets of one tone each, a hard edge of light, and a bar of sky up to the left in every view; a tone's place is decided on the solid,
so it can't swim. Its eyes, its jaws and the grains are placed by the pixel, the light that the hot sting leaves is the pen's (lib/pen.py). Nothing is ever turned or stretched
as an image.

    python3 -m handdrawn.scorpion          writes art/handdrawn/sandshade-scorpion.pxo (the side view, facing right) and sandshade-scorpion-<view>.pxo, the views from the
                                           left too. The projects are the masters from then on: fix and redraw in Pixelorama. It refuses to overwrite them unless given --force.
    python3 -m handdrawn.scorpion --plan   draws the plan of its animations: previews/handdrawn/sandshade-scorpion-plan.png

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
        where = out('previews', 'handdrawn', 'sandshade-scorpion-plan.png')
        sheet(where)
        print('wrote', where)
        raise SystemExit
    there = [p for p in map(path_of, DRAW) if os.path.exists(p)]
    if there and '--force' not in sys.argv:
        raise SystemExit(f'{there[0]} exists: it is the master now (edit it in Pixelorama); pass --force to redo them all')
    with ProcessPoolExecutor(len(DRAW)) as at_once:
        for path, n, k in at_once.map(job, DRAW):
            print('wrote', path, n, 'frames', k, 'layers')
