"""The gloom wolf, hand-drawn: a violet shadow wolf with smoke hackles and ruff, ember eyes and a tail breaking
into smoke. Chibi like the cast (CraftPix's hunt-animals fox is the bar): a big head, a short barrel body, short
legs in dark socks, a coloured plum outline, a 6-tone hue-shifted body ramp.

Every pixel below was placed by hand. This file is the first pass (the pencil); it writes the Pixelorama project
art/handdrawn/gloom-wolf.pxo, which is the master from then on: open it in Pixelorama, fix and repose there,
and `python3 build.py handdrawn` exports what Pixelorama saved. Re-running this file overwrites the .pxo, so it
refuses to when the project exists, unless given --force.

Side view, facing right (the left view is its mirror). The rig: body (the torso) carries head, tail and four
legs. Legs have four hand-drawn poses each (plant, reach, push, lift); the head has rest, bite and hurt; the
tail rest, sway and run. The animations only swap drawings and move parts by whole pixels (rig.py).
"""
from lib.rig import Bone, Rig, grid

CELL = 52                                   # room for the lunge; the feet on row 43, the anchor (26, 43)
X0, Y0 = 4, 8                               # where the drawing's 44 x 36 box sits in the cell
PALETTE = {
    'o': (46, 22, 46),                      # outline, dark plum
    '1': (60, 40, 82), '2': (80, 54, 108), '3': (102, 72, 136), '4': (126, 94, 162),
    '5': (154, 122, 190), '6': (186, 156, 214),  # body, deep to lit (hue shifts blue in shade, pink in light)
    'a': (92, 88, 126), 'b': (136, 132, 170), 'c': (184, 182, 212), 'd': (232, 230, 244),  # smoke ruff and tail
    'e': (255, 140, 52), 'E': (255, 226, 140),  # ember eye and its hot glint
    'n': (24, 14, 30),                      # nose
    'w': (240, 234, 224),                   # fangs, claws
    'm': (128, 34, 60),                     # mouth
    'k': (40, 30, 60), 'K': (64, 54, 88),   # socks and paws
    'i': (138, 70, 112),                    # inside the ears
}

HEAD = [
    '   o         o        ',
    '  o6o       o6o       ',
    '  o56o     o565o      ',
    ' o5i5o    o5ii5o      ',
    ' o5ii5oooo5iii55o     ',
    ' o55ii56665iii555o    ',
    'o555556666655555o     ',
    'o5544555555554455o    ',
    'o54444444444ooo455oo  ',
    'o4444444444oEeo45555o ',
    'o4444444444oeeo4444nno',
    'oc44444444443oo33333no',
    'occ444444443333oooooo ',
    'odcc4c4443333mwmmwo   ',
    'obdcccc3c33333oooo    ',
    ' obdcbcccc333o        ',
    ' oabcbbcbcbo3o        ',
    '  oaoabaobo o         ',
    '   o oo o o           ',
]
HEAD_BITE = [                               # upper jaw lifted, lower dropped, fangs bared
    '   o         o        ',
    '  o6o       o6o       ',
    '  o56o     o565o      ',
    ' o5i5o    o5ii5o      ',
    ' o5ii5oooo5iii55o     ',
    ' o55ii56665iii555o    ',
    'o555556666655555o     ',
    'o5544555555554455o    ',
    'o54444444444ooo455ooo ',
    'o4444444444oEeo455555o',
    'o4444444444oeeo44444nno',
    'oc44444444443o3333oowo',
    'occ44444443mmmmmmo  o ',
    'odcc4c4443mmmmmmo     ',
    'obdcccc33mmmwmwo      ',
    ' obdcbccc3333oo       ',
    ' oabcbbcbcboo         ',
    '  oaoabaobo           ',
    '   o oo o o           ',
]
HEAD_HURT = [                               # eye squeezed shut, ears pinned back, mouth pulled open
    '                      ',
    '   oo                 ',
    '  o66o     ooo        ',
    ' o5i56o  oo566o       ',
    ' o5ii55oo55ii55o      ',
    ' o55ii56665iii55o     ',
    'o555556666655555o     ',
    'o5544555555554455o    ',
    'o54444444444oo4455oo  ',
    'o4444444444o44o45555o ',
    'o44444444444oo444444nno',
    'oc44444444443oo33333no',
    'occ444444443mmmmooooo ',
    'odcc4c4443333wmmwo    ',
    'obdcccc3c33333oooo    ',
    ' obdcbcccc333o        ',
    ' oabcbbcbcbo3o        ',
    '  oaoabaobo o         ',
    '   o oo o o           ',
]
TORSO = [
    '         o  o  o           ',      # smoke hackles along the withers
    '     ooooco oco cooooo     ',
    '   oo556cbo6cbocb6655oo    ',
    '  o5556666cb6666cb555555o  ',
    ' o554455555555554444455o   ',
    ' o54445544444444444434444o ',      # thigh and shoulder creases
    'o5445444344444444444434444o',
    'o4453433333333333333333344o',
    'o4533333333333333333333334o',
    'o333322233332222333322233o ',
    'o332222222222222222222222o ',
    ' o2222o222o22o2222o22222o  ',      # belly fur
    '  oooo ooo oo oooo ooooo   ',
]
TAIL = [                                    # held low and out, the end breaking into smoke
    '       oooo ',
    '     oo5665o',
    '    o554455o',
    '   o5444444o',
    '  o544443oo ',
    '  o44433o   ',
    ' o4433o     ',
    ' ob33o      ',
    'ocbbo       ',
    'ocdco       ',
    'odcdo       ',
    ' occ        ',
    '  oc   c    ',
    '   o  d     ',
]
TAIL_SWAY = [                               # the end swung a pixel forward
    '       oooo ',
    '     oo5665o',
    '    o554455o',
    '   o5444444o',
    '   o54443oo ',
    '  o4443o    ',
    '  o433o     ',
    '  ob3o      ',
    ' ocbbo      ',
    ' ocdco      ',
    ' odcdo   c  ',
    '  occ       ',
    '   oc       ',
    '    o       ',
]
TAIL_RUN = [                                # streaming out behind, a full plume, the end trailing smoke
    '          oooooo ',
    '      oooo556665o',
    '    oo55555444455o',
    '  oo44444444444oo ',
    ' ob344433333ooo   ',
    'ocdcb3333ooo      ',
    'odcdcbooo         ',
    ' ooccoc           ',
    '    c   d         ',
]
TAIL_PLACE = {'rest': (1, 17), 'sway': (1, 17), 'run': (-4, 16)}   # in the 44 x 36 box   # where each tail's root meets the rump

# legs: the top two rows hide inside the torso. `shift` keeps the shoulder or hip on its column in every pose.
FORE = {
    'plant': ([
        'o443o ',
        'o443o ',
        'o443o ',
        'o433o ',
        'o333o ',
        'oKKKo ',
        'oKKKKo',
        'okwkwo',
        ' oooo ',
    ], 0),
    'reach': ([
        'o443o    ',
        ' o443o   ',
        ' o443o   ',
        '  o433o  ',
        '  o333o  ',
        '   oKKKo ',
        '   oKKKKo',
        '   okwkwo',
        '    oooo ',
    ], 0),
    'push': ([
        '  o443o',
        '  o443o',
        '  o443o',
        ' o433o ',
        ' o333o ',
        'oKKKo  ',
        'oKKKKo ',
        'okwkwo ',
        ' oooo  ',
    ], -2),
    'lift': ([                              # the wrist folds, the paw tucks back under
        'o443o  ',
        'o443o  ',
        'o433o  ',
        'o3333o ',
        ' o33KKo',
        '  oKKKo',
        ' okkko ',
        '  ooo  ',
    ], 0),
}
HIND = {
    'plant': ([
        'o44443o',
        'o4443o ',
        ' o443o ',
        ' o433o ',
        ' o33o  ',
        ' oKKo  ',
        ' oKKKo ',
        ' okwkwo',
        '  oooo ',
    ], 0),
    'reach': ([
        'o44443o  ',
        ' o4443o  ',
        '  o443o  ',
        '  o433o  ',
        '   o33o  ',
        '   oKKo  ',
        '   oKKKo ',
        '   okwkwo',
        '    oooo ',
    ], 0),
    'push': ([
        '  o44443o',
        ' o4443o  ',
        ' o443o   ',
        'o433o    ',
        'o33o     ',
        'oKKo     ',
        'oKKKo    ',
        'okwkwo   ',
        ' oooo    ',
    ], -2),
    'lift': ([
        'o44443o ',
        'o4443o  ',
        'o4433o  ',
        ' o3333o ',
        '  ooKKKo',
        '   okkko',
        '    ooo ',
    ], 0),
}
FAR = {'4': '2', '3': '2', '5': '3', 'K': 'k'}     # the far legs, a step deeper in shade


def _far(rows):
    return [''.join(FAR.get(c, c) for c in r) for r in rows]


LEG_TOP = 27                                # the row the legs' tops sit on (paws on row 35 of the box)
LEG_X = {'hind_far': 13, 'fore_far': 24, 'hind_near': 7, 'fore_near': 28}
HEADS = {'rest': HEAD, 'bite': HEAD_BITE, 'hurt': HEAD_HURT}
TAILS = {'rest': TAIL, 'sway': TAIL_SWAY, 'run': TAIL_RUN}

def _at(x, y):
    return x + X0, y + Y0


RIG = Rig((CELL, CELL), [                   # pivots: the torso's middle, the neck, the tail root, hips, shoulders
    Bone('body', None, _at(19, 23), 0.0, 12),
    Bone('head', 'body', _at(26, 19), -1.2, 10),
    Bone('tail', 'body', _at(11, 19), 2.4, 10),
    Bone('hind_far', 'body', _at(14, 28), 1.5708, 6),
    Bone('fore_far', 'body', _at(25, 28), 1.5708, 6),
    Bone('hind_near', 'body', _at(8, 28), 1.5708, 6),
    Bone('fore_near', 'body', _at(29, 28), 1.5708, 6),
], ['hind_far', 'fore_far', 'tail', 'body', 'hind_near', 'fore_near', 'head'])


def pose(legs=('plant',) * 4, head='rest', tail='rest', body=(0, 0), head_at=(0, 0), tail_at=None, legs_at=None):
    """One frame: legs (hind_far, fore_far, hind_near, fore_near) poses; body, head_at, tail_at, legs_at are the
    parts' offsets (absolute, the body's included); the tail follows the body unless told otherwise, the legs
    stay planted unless legs_at moves them (a lunge)."""
    tail_at = body if tail_at is None else tail_at
    legs_at = legs_at or {}
    parts = {
        'body': (grid(TORSO, PALETTE), _at(6, 17), body),
        'head': (grid(HEADS[head], PALETTE), _at(21, 4), head_at),
        'tail': (grid(TAILS[tail], PALETTE), _at(*TAIL_PLACE[tail]), tail_at),
    }
    for leg, p in zip(('hind_far', 'fore_far', 'hind_near', 'fore_near'), legs):
        rows, shift = (HIND if leg.startswith('hind') else FORE)[p]
        parts[leg] = (grid(_far(rows) if leg.endswith('far') else rows, PALETTE),
                      _at(LEG_X[leg] + shift, LEG_TOP), legs_at.get(leg, (0, 0)))
    return parts


def _all(dx):
    return {k: (dx, 0) for k in LEG_X}


# ---- the animations: (name, ms per frame, frames). Slynyrd's rules: extremes held, a bob that drops 1px on
# contact and lifts on the pass, the head a frame behind the body, anticipation before a strike.
def _run():
    # a trot: the diagonal pairs (fore_near + hind_far, fore_far + hind_near) swing together, half a cycle apart
    a = ['reach', 'plant', 'push', 'push', 'lift', 'lift']
    b = ['push', 'lift', 'lift', 'reach', 'plant', 'push']
    bob = [0, 1, 0, 0, 1, 0]
    frames = []
    for f in range(6):
        y, lag = bob[f], bob[f - 1]
        frames.append(pose((a[f], b[f], b[f], a[f]), tail='run', body=(0, y), head_at=(1, lag),
                           tail_at=(0, bob[f - 2])))
    return frames


ANIMS = [
    ('idle', 180, [                         # breathing: the chest sinks a pixel, the head lags, the tail sways
        pose(head_at=(0, 1)),
        pose(tail='sway'),
        pose(tail='sway', body=(0, 1), head_at=(0, 0)),
        pose(body=(0, 1), head_at=(0, 1)),
    ]),
    ('run', 80, _run()),
    ('attack', 75, [                        # crouch (held two frames), lunge, bite, snap (held), recover
        pose(('reach', 'reach', 'reach', 'reach'), tail='sway', body=(-1, 1), head_at=(-2, 3)),
        pose(('reach', 'reach', 'reach', 'reach'), tail='sway', body=(-2, 1), head_at=(-3, 3)),
        pose(('push', 'reach', 'push', 'reach'), 'bite', 'run', body=(2, -1), head_at=(4, -1), legs_at=_all(2)),
        pose(('push', 'reach', 'push', 'reach'), 'bite', 'run', body=(3, 0), head_at=(5, 0), legs_at=_all(3)),
        pose(('push', 'reach', 'push', 'reach'), 'rest', 'run', body=(3, 0), head_at=(5, 1), legs_at=_all(3)),
        pose(('push', 'reach', 'push', 'reach'), 'rest', 'run', body=(3, 0), head_at=(5, 1), legs_at=_all(3)),
        pose(head_at=(2, 0), body=(2, 0), legs_at=_all(2)),
        pose(head_at=(1, 0), body=(1, 0), legs_at=_all(1)),
    ]),
    ('hurt', 70, [                          # jolted back, eye shut, legs braced
        pose(('plant', 'reach', 'plant', 'reach'), 'hurt', 'sway', body=(-2, 0), head_at=(-3, -1), legs_at=_all(-1)),
        pose(('plant', 'reach', 'plant', 'reach'), 'hurt', 'sway', body=(-2, 0), head_at=(-3, 0), legs_at=_all(-1)),
        pose(body=(-1, 0), head_at=(-1, 0), legs_at=_all(-1)),
        pose(),
    ]),
]


def build(path, force=False):
    import os
    if os.path.exists(path) and not force:
        raise SystemExit(f'{path} exists: it is the master now (edit it in Pixelorama); pass --force to redraw')
    frames, tags, durations = [], [], []
    base_ms = 10                            # the project runs at 100 fps so each frame's duration is exact
    for name, ms, fr in ANIMS:
        tags.append((name, len(frames), len(frames) + len(fr) - 1))
        frames += fr
        durations += [ms / base_ms] * len(fr)
    return RIG.write(path, frames, tags, durations, fps=1000 / base_ms)


if __name__ == '__main__':
    import sys
    from pathlib import Path
    out = Path(__file__).resolve().parents[2] / 'handdrawn' / 'gloom-wolf.pxo'
    build(str(out), '--force' in sys.argv)
    print('wrote', out)
