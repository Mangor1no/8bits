"""The Siren of Grey Water (Chapter 8's boss) as Pixelorama projects, one per view, rigged for Skeletor.

The design, from docs/characters/villains-and-bosses.md and docs/script/arc-2-which-one-is-you.md: Teacher Maris of the merfolk swam out
into the fog, alone, with a white flag of peace, and the fog took her. Now "a shadow sings on a black rock, and boats drift toward the
reef". Her hair floats round her as if she were still under water, dark at its roots and sea green in the light; her scales are the
night's violet and run out into a pale green fin; her skin is pale, her eyes are embers, there are pearls in her hair and at her neck
and emeralds under the fins of her ears, and when she sings her throat lights up. The white flag is still in her left hand, the
only bright thing on her: now she conducts with it.

How she is drawn (handdrawn/siren/): her body, her arms and her tail are laid out once, as solids (lib/plate.py), and inked at the sprite's
own size from all eight sides, so the light always comes from the upper left; her hair, her fin and the flag are the pen's; her face and
her hands are placed pixel by pixel. One skeleton poses her for every view. Nothing is ever turned or stretched as an image. The rock
that she sits on is a picture of its own (things.py): it rises and sinks with the tide.

    python3 -m handdrawn.siren          writes art/handdrawn/siren.pxo (the side view, facing right) and siren-<view>.pxo, the views from
                                        the left too. The projects are the masters from then on: fix and redraw in Pixelorama. It
                                        refuses to overwrite them unless given --force.
    python3 -m handdrawn.siren --plan   draws the plan of her animations: previews/handdrawn/siren-plan.png

In a project each group of her drawings is a bone (a group layer) with its drawing for each frame inside. Draw mode shows them at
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
        where = out('previews', 'handdrawn', 'siren-plan.png')
        sheet(where)
        print('wrote', where)
        raise SystemExit
    there = [p for p in map(path_of, DRAW) if os.path.exists(p)]
    if there and '--force' not in sys.argv:
        raise SystemExit(f'{there[0]} exists: it is the master now (edit it in Pixelorama); pass --force to redo them all')
    with ProcessPoolExecutor(len(DRAW)) as at_once:
        for path, n, k in at_once.map(job, DRAW):
            print('wrote', path, n, 'frames', k, 'layers')
