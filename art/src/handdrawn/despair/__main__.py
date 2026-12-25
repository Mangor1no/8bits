"""The Shadows of Despair (Chapter 18's boss) as Pixelorama projects, one per view, rigged for Skeletor.

The design, from docs/characters/villains-and-bosses.md and docs/script/arc-6-no-one-offered.md: "Shadows shaped like everyone he loves, Elise, little Mae, the townsfolk, all turning their backs on
him." A shadow always falls away from the light, and he is the one who carries it: so wherever he comes with it, he sees nothing but backs. Elise is as long as shadows are in the evening, with a
braid down her back and an apron that is tied behind; at her right hand goes little Mae, who is five, with two bunches and a candle for the window. They are night all over. Elise's scarf alone has
kept its colour. Little Mae looks back now and then, over her shoulder, until her mother gently turns her round again.

How they are drawn (handdrawn/despair/): both are laid out once, as solids (lib/plate.py), and inked at the sprite's own size from all eight sides; at each place one sees what is nearest there. The
light is part of the design: the lantern's is warm and low and comes from behind them, in every view, for they turn away from it; so their backs are lit, and their faces lie in their own
shadow. The two lines of a shut eye, two coals when they open, the strands of the braid's end and the bow of the apron are placed by the pixel. Nothing is ever turned or stretched as an image.

    python3 -m handdrawn.despair          writes art/handdrawn/despair.pxo (the side view, facing right) and despair-<view>.pxo, the views from the left too. The projects are the
                                          masters from then on: fix and redraw in Pixelorama. It refuses to overwrite them unless given --force.
    python3 -m handdrawn.despair --plan   draws the plan of its animations: previews/handdrawn/despair-plan.png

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
        where = out('previews', 'handdrawn', 'despair-plan.png')
        sheet(where)
        print('wrote', where)
        raise SystemExit
    there = [p for p in map(path_of, DRAW) if os.path.exists(p)]
    if there and '--force' not in sys.argv:
        raise SystemExit(f'{there[0]} exists: it is the master now (edit it in Pixelorama); pass --force to redo them all')
    with ProcessPoolExecutor(len(DRAW)) as at_once:
        for path, n, k in at_once.map(job, DRAW):
            print('wrote', path, n, 'frames', k, 'layers')
