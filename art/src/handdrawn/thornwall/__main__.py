"""The Thornwall Sentinel (Chapter 19's boss) as Pixelorama projects, one per view, rigged for Skeletor.

The design, from docs/characters/villains-and-bosses.md and docs/script/arc-7-you-didnt-ask.md: "A giant guardian of woven thorns, riddled with rot, tears itself out of the wall." It was the gate of
Sylvanreach, seventy years ago, before the hedge was let grow over it; and what tears itself out is that gate, all of it. Its legs are the gateposts, and the rot has climbed the left one to the knee. Its
body is plaited like a basket, with a niche in its breast that has the pointed arch of a gate, and in the niche somebody sleeps: a nightingale on her nest, the one light in all that wood. On its forearms
it carries the two wings of the gate, hurdles that the elves wove, now grey, each with one half of a silver leaf for a clasp. On its shoulders stand the two halves of the arch, broken off. Three blocks of
colour: living cane, plum that goes to cold silver; old grey willow; and the rot. It is blackthorn, and that flowers before it has a leaf: white, on the bare black wood. That is its end.

How it is drawn (handdrawn/thornwall/): all of it is laid out once, as solids (lib/plate.py), and inked at the sprite's own size from all eight sides; at each place one sees what is nearest there. The
weave is laid on the solid itself, so it can't swim: ropes of cane, a slant plait on its body, rods in and out between posts on its wings; each cane is round, and lit from the upper left like all the
rest. Its eyes, the bird, the silver leaf and the blossom are placed by the pixel. Nothing is ever turned or stretched as an image.

    python3 -m handdrawn.thornwall          writes art/handdrawn/thornwall.pxo (the side view, facing right) and thornwall-<view>.pxo, the views from the left too. The projects are
                                            the masters from then on: fix and redraw in Pixelorama. It refuses to overwrite them unless given --force.
    python3 -m handdrawn.thornwall --plan   draws the plan of its animations: previews/handdrawn/thornwall-plan.png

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
        where = out('previews', 'handdrawn', 'thornwall-plan.png')
        sheet(where)
        print('wrote', where)
        raise SystemExit
    there = [p for p in map(path_of, DRAW) if os.path.exists(p)]
    if there and '--force' not in sys.argv:
        raise SystemExit(f'{there[0]} exists: it is the master now (edit it in Pixelorama); pass --force to redo them all')
    with ProcessPoolExecutor(len(DRAW)) as at_once:
        for path, n, k in at_once.map(job, DRAW):
            print('wrote', path, n, 'frames', k, 'layers')
