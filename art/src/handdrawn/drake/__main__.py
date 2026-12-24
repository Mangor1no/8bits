"""The Magma Drake (Chapter 15's boss) as Pixelorama projects, one per view, rigged for Skeletor.

The design, from docs/characters/villains-and-bosses.md and docs/script/arc-5-two-pairs-of-hands.md: "a dragon of molten rock and shadow coils around the Ember Beacon", with tiny
red wings, and in it is Ember, a small red lizard. So nothing of the rock is its own. A mountain of basalt columns lies on its back, a fist of them hangs at the end of its tail,
and a crust in plates covers it, lava glowing in every crack; what is its own shows at its face, its horns, its throat, and in the two wings, scarlet, that are far too small for
all this. At half its strength it bursts out of it: slimmer, a fifth smaller, wine-dark with a charred back, two rows of its own fire along it, and the end of its tail alight.
Its wings are the same as before; now they carry it. Four blocks of colour: plum basalt; its hide; the lava between the two; and the red of its wings, that nothing else here has.
The mountain is not alike on both sides, so no view is the mirror of another.

How it is drawn (handdrawn/drake/): all of it is laid out once, as solids (lib/plate.py), and inked at the sprite's own size from all eight sides; at each place one sees what
is nearest there. Basalt is flat plates of one tone each, the cracks of the crust are decided on the solid, so they can't swim. Its mouth is one opening: the roof under its skull,
the floor and the tongue in its jaw, and skin at both corners. Its eyes, teeth and claws are placed by the pixel, the streaks behind the club are the pen's (lib/pen.py). A wing that
would be seen edge-on turns its sail to us a little. Nothing is ever turned or stretched as an image.

    python3 -m handdrawn.drake          writes art/handdrawn/magma-drake.pxo (the side view, facing right) and magma-drake-<view>.pxo, the views from the left too. The projects
                                        are the masters from then on: fix and redraw in Pixelorama. It refuses to overwrite them unless given --force.
    python3 -m handdrawn.drake --plan   draws the plan of its animations: previews/handdrawn/magma-drake-plan.png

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
        where = out('previews', 'handdrawn', 'magma-drake-plan.png')
        sheet(where)
        print('wrote', where)
        raise SystemExit
    there = [p for p in map(path_of, DRAW) if os.path.exists(p)]
    if there and '--force' not in sys.argv:
        raise SystemExit(f'{there[0]} exists: it is the master now (edit it in Pixelorama); pass --force to redo them all')
    with ProcessPoolExecutor(len(DRAW)) as at_once:
        for path, n, k in at_once.map(job, DRAW):
            print('wrote', path, n, 'frames', k, 'layers')
