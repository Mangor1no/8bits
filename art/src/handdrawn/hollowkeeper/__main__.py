"""The Hollow Keeper (Chapter 21's boss) as Pixelorama projects, one per view, rigged for Skeletor.

The design, from docs/characters/villains-and-bosses.md (2) and docs/script/arc-7-you-didnt-ask.md: the Black Knight of Chapter 12, nine chapters later. "His armor is cracked; shadows leak out." He went
to the Hollow Gate alone, and what waited there he took on his own shoulders. So he carries it: a slab of the Night, broken out of the sky, in six pieces that only just hold together (it takes six). He
goes under it as a porter does, his back sloping, his hips low, his head pushed forward under its edge; his left hand is up at it and never lets go, so he fights with the right one alone, and his sword
he drags. The lantern hangs from his belt. His breastplate is broken open over his heart, and there is nobody in there, only the same Night, and the lower half of his cloak has turned into it. Under
the helm, when it goes in two: the face of the statue at home. Grey, tired, eyes like dying embers. Aldric.

How he is drawn (handdrawn/hollowkeeper/): with the Black Knight's solids where he is still the Black Knight (handdrawn/blackknight/), and anew where he isn't any more: the slab, six solids of their
own; the holes, whose edges show how thick the plate is; the cloak; the bare head, whose face is placed pixel by pixel in every view. One colour in him isn't one: `n` (12, 9, 28) is a window. Whoever
shows him puts the night sky behind it, and that sky stands still while he moves (game/shaders/window.gdshader, the page's kgShow in page/js/combat-gate.js).

    python3 -m handdrawn.hollowkeeper          writes art/handdrawn/keeper-21.pxo (the side view, facing right) and keeper-21-<view>.pxo, the views from the left too.
                                               The projects are the masters from then on: fix and redraw in Pixelorama. It refuses to overwrite them unless given --force.
    python3 -m handdrawn.hollowkeeper --plan   draws the plan of his animations: previews/handdrawn/keeper-21-plan.png

In a project each group of his drawings is a bone (a group layer) with its drawing for each frame inside. Draw mode shows them at their rest place; the Pose Layer shows them posed. The timeline runs at 12
frames a second.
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
        where = out('previews', 'handdrawn', 'keeper-21-plan.png')
        sheet(where)
        print('wrote', where)
        raise SystemExit
    there = [p for p in map(path_of, DRAW) if os.path.exists(p)]
    if there and '--force' not in sys.argv:
        raise SystemExit(f'{there[0]} exists: it is the master now (edit it in Pixelorama); pass --force to redo them all')
    with ProcessPoolExecutor(len(DRAW)) as at_once:
        for path, n, k in at_once.map(job, DRAW):
            print('wrote', path, n, 'frames', k, 'layers')
