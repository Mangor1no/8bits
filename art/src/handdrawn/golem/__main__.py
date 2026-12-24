"""The Cinder Golem (Chapter 14's boss) as Pixelorama projects, one per view, rigged for Skeletor.

The design, from docs/characters/villains-and-bosses.md and docs/script/arc-5-two-pairs-of-hands.md: "a giant of black iron and lava hammers an empty anvil over and over.
Around it, unfinished swords pile up, all half-made and abandoned." It makes, and never finishes. It was built to: its belly is a furnace with a grate, a chimney stands behind
its shoulder, its right arm ends in the head of a sledgehammer and its left in a hand like a pair of tongs; its shoulders are steps, as dwarves build, and it wears a helmet
like theirs, with a beard of iron. On its back is its maker's mark. Three blocks of colour: black iron, violet where the night stands on it; the worn, bright steel of its
hammer; and the fire, in its belly, its eyes and every joint, that lights rust-red whatever iron looks towards it. It is not alike on both sides, so no view is the mirror
of another.

How it is drawn (handdrawn/golem/): all of it is laid out once, as solids (lib/plate.py), and inked at the sprite's own size from all eight sides; at each place one sees what
is nearest there. Iron is flat plates of one tone each with a lighter edge where one begins, bands and rivets; a tone's place is decided on the solid, so it can't swim. Its
eyes, the bars of its grate and its smoke are placed by the pixel, the streaks behind the hammer are the pen's (lib/pen.py). Nothing is ever turned or stretched as an image.

    python3 -m handdrawn.golem          writes art/handdrawn/cinder-golem.pxo (the side view, facing right) and cinder-golem-<view>.pxo, the views from the left too. The
                                        projects are the masters from then on: fix and redraw in Pixelorama. It refuses to overwrite them unless given --force.
    python3 -m handdrawn.golem --plan   draws the plan of its animations: previews/handdrawn/cinder-golem-plan.png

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
        where = out('previews', 'handdrawn', 'cinder-golem-plan.png')
        sheet(where)
        print('wrote', where)
        raise SystemExit
    there = [p for p in map(path_of, DRAW) if os.path.exists(p)]
    if there and '--force' not in sys.argv:
        raise SystemExit(f'{there[0]} exists: it is the master now (edit it in Pixelorama); pass --force to redo them all')
    with ProcessPoolExecutor(len(DRAW)) as at_once:
        for path, n, k in at_once.map(job, DRAW):
            print('wrote', path, n, 'frames', k, 'layers')
