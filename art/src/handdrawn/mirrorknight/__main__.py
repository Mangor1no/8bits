"""The Mirror Knight (Chapter 5's boss) as Pixelorama projects, one per view, rigged for Skeletor.

The design, from docs/characters/villains-and-bosses.md and docs/script/arc-2-which-one-is-you.md: Lio's own reflection, stepped
out of the shrine's mirror pool, but taller, in Aldric's armour, wearing the statue's confident smile. Steel polished until the
night stands in it, the Keepers' sun and gold trims, a circlet, a round mirror for a shield, and a cape of shadow whose hem burns
violet. He keeps the freckles: that is how you know whose face it is. As a reflection he is the other way round: his sword is in
his left hand. Beaten, he cracks like a pane and shatters into sparks.

How he is drawn (handdrawn/mirrorknight/): each plate is laid out once, as a solid (lib/plate.py), and inked at the sprite's own
size from all eight sides, so the light always comes from the upper left; his face is placed pixel by pixel, the light of his cuts
drawn by the pen (lib/pen.py). One skeleton poses him for every view. Nothing is ever turned or stretched as an image.

    python3 -m handdrawn.mirrorknight          writes art/handdrawn/mirror-knight.pxo (the side view, facing right) and
                                               mirror-knight-<view>.pxo, the views from the left too. The projects are the masters
                                               from then on: fix and redraw in Pixelorama. It refuses to overwrite them unless given
                                               --force.
    python3 -m handdrawn.mirrorknight --plan   draws the plan of his animations: previews/handdrawn/mirror-knight-plan.png

In a project each group of his drawings is a bone (a group layer) with its drawing for each frame inside. Draw mode shows them at
their rest place; the Pose Layer shows them posed. The timeline runs at 12 frames a second.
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
        where = out('previews', 'handdrawn', 'mirror-knight-plan.png')
        sheet(where)
        print('wrote', where)
        raise SystemExit
    there = [p for p in map(path_of, DRAW) if os.path.exists(p)]
    if there and '--force' not in sys.argv:
        raise SystemExit(f'{there[0]} exists: it is the master now (edit it in Pixelorama); pass --force to redo them all')
    with ProcessPoolExecutor(len(DRAW)) as at_once:
        for path, n, k in at_once.map(job, DRAW):
            print('wrote', path, n, 'frames', k, 'layers')
