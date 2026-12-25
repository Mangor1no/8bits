"""Lio's Doubt (Chapter 22's boss) as Pixelorama projects, one per view, rigged for Skeletor.

The design, from docs/characters/villains-and-bosses.md (2) and docs/script/arc-8-unite-the-lights.md: the boy that Lio was on the morning of his sixteenth birthday, before there was a night that didn't end,
standing in front of the statue of the hero he will never be. He has swept the bakery and he has baked his own cake, and it is on fire inside, and he is sure of one thing: "They'll leave. Everyone leaves." So
he is Lio, down to the hair that won't lie down at the back, the scarf that is too long and the boots that are too big; but he is made of night, and he is as tall as a door, for a doubt is as big as one
lets it get.

He has three sizes, and that is his fight: each friend who stays makes him smaller. All three are drawn from one skeleton, measured in units, each at its own size (skeleton.SIZES), none is scaled: a line is one
pixel wide in all of them, and his face is placed pixel by pixel for each size and for each view. Big, he is two and a half times as tall as Lio. Small, he is as tall as Lio, and one sees whom one has been
fighting.

    python3 -m handdrawn.doubt          writes art/handdrawn/lios-doubt.pxo (the side view, facing right) and lios-doubt-<view>.pxo, the views from the left too. The projects are the masters from then on: fix
                                        and redraw in Pixelorama. It refuses to overwrite them unless given --force.
    python3 -m handdrawn.doubt --plan   draws the plan of his animations: previews/handdrawn/lios-doubt-plan.png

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
        where = out('previews', 'handdrawn', 'lios-doubt-plan.png')
        sheet(where)
        print('wrote', where)
        raise SystemExit
    there = [p for p in map(path_of, DRAW) if os.path.exists(p)]
    if there and '--force' not in sys.argv:
        raise SystemExit(f'{there[0]} exists: it is the master now (edit it in Pixelorama); pass --force to redo them all')
    with ProcessPoolExecutor(len(DRAW)) as at_once:
        for path, n, k in at_once.map(job, DRAW):
            print('wrote', path, n, 'frames', k, 'layers')
