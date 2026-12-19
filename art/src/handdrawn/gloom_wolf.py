"""The gloom wolf, hand-drawn: a violet shadow wolf with a dark saddle, a pale smoke mask, ruff and belly, ember
eyes and a tail that breaks into smoke. The bar is CraftPix's hunt-animals fox: a coloured outline (plum on
the coat, slate on the smoke), tones broken into small clusters, strong colour blocks.

Every pixel below was placed by hand, as strokes (x, y, 'pixels'), a space leaving what is under it. This
file is the first pass (the pencil); it writes the Pixelorama project art/handdrawn/gloom-wolf.pxo, which is
the master from then on: open it in Pixelorama, fix and repose there; `python3 build.py handdrawn` exports
what Pixelorama saved. Re-running this file overwrites the .pxo, so it refuses unless given --force.

Side view, facing right (the left view is its mirror). Each frame is drawn whole: its own leg drawings (with
a wrist or a hock), the body as drawn, stretched (the rump 2 px back) or arched (the rump in, the back up), a
tail for its moment in the stride and a head for its expression. In the project each part is a layer in its
own group (a Skeletor bone) holding that frame's drawing, and the bones carry the bob, the lunge and the recoil.
"""
from PIL import Image

from lib.rig import Bone, Rig

CELL = 56                                   # square, like every foe cell; feet on row 47
X0, Y0 = 10, 20                             # where the drawing's (0, 0) sits in the cell (it reaches x = -6)
PALETTE = {
    'o': (52, 22, 50), 'O': (40, 40, 74),   # outlines: plum on the coat, slate on the smoke
    '1': (40, 24, 66), '2': (58, 36, 94), '3': (80, 50, 124), '4': (104, 68, 156), '5': (132, 92, 186),
    '6': (164, 124, 212), '7': (202, 164, 232),     # coat: blue-violet in shade to pink in the light
    's': (50, 34, 84), 'S': (70, 48, 112),  # the dark saddle along the back, and its lit edge
    'a': (86, 88, 132), 'b': (126, 130, 172), 'c': (170, 174, 210), 'd': (214, 218, 240), 'f': (248, 248, 255),
    'k': (30, 26, 46), 'K': (52, 46, 76),   # socks and paws
    'E': (255, 134, 48), 'Y': (255, 230, 150),      # ember eye, its glint
    'n': (22, 14, 28), 'w': (236, 230, 220), 'm': (122, 30, 56), 'i': (150, 74, 120),  # nose, fangs, mouth, ears
}

HEAD = [
    (26, 0, 'o   o'),
    (25, 1, 'o7o o7o'),
    (25, 2, 'o6ioo6i6o'),
    (24, 3, 'o6iio66ii6o'),
    (24, 4, 'oS6776666So'),
    (23, 5, 'oSs6777766o'),
    (23, 6, 'oSs566oo5566oo'),
    (23, 7, 'os4566oYEo56666o'),
    (23, 8, 'o4455oEEo5cccccnn'),
    (23, 9, 'o34455oocdddddcno'),
    (23, 10, 'o3345cccccbooooo'),
    (23, 11, 'obc3cdcbbamwmwo'),
    (23, 12, 'Obcdcbaaooooo'),
]
EARS_BACK = [(24, 1, 'oo   oo'), (24, 2, 'o76oo766o'), (24, 3, 'o6iio66ii6o')]
JAWS_OPEN = [(23, 10, 'o3345ccbowmmmwo'), (23, 11, 'obc3cdcbommmmmo'), (23, 12, 'Obcdcbaaowmwmo'), (30, 13, 'oooooo')]


def _head_rows(keep, extra):
    return [r for r in HEAD if keep(r[1])] + extra


HEADS = {
    'key': HEAD,
    'twitch': _head_rows(lambda y: y > 2, [(26, 0, 'o'), (25, 1, 'o7o  oo'), (25, 2, 'o6ioo76o')]),  # ear flick
    'run': _head_rows(lambda y: y > 3, EARS_BACK),                      # ears laid back with the speed
    'bite': _head_rows(lambda y: 3 < y < 10, EARS_BACK + JAWS_OPEN),
    'hurt': _head_rows(lambda y: y in (4, 5, 6, 9), EARS_BACK + JAWS_OPEN + [   # eye squeezed shut
        (23, 7, 'os456655oo56666o'), (23, 8, 'o4455oo55cccccnn')]),
}
BODY = [
    (21, 7, 'oo'),
    (20, 8, 'oSs'),
    (19, 9, 'oSss'),
    (18, 10, 'oSss5'),
    (16, 11, 'ooSss54'),
    (8, 12, 'ooooooooSss5443'),
    (6, 13, 'oSSssssssss665abcdcbcaO'),
    (5, 14, 'o6Sssss5ss5676654bcdfdcbcO'),
    (5, 15, 'o5665444434456654ab3bcdcdcbcO'),
    (5, 16, 'o45544343343454a3abcbcdcbO'),
    (5, 17, 'o44433332333344332ababcbcaO'),
    (5, 18, 'o3343232aba2233221OabObaO'),
    (6, 19, 'o3222bcbbcbaab211oOaO Oo'),
    (7, 20, 'o22aaobbaboooo112oO O'),
]
TAIL = [                                    # hanging low, bushy, the end smoke
    (3, 12, 'oo'), (2, 13, 'oSs'), (1, 14, 'oSss5'), (0, 15, 'oS5s55'), (-1, 16, 'o554444'), (-1, 17, 'o54443o'),
    (-2, 18, 'o4443o'), (-2, 19, 'o433o'), (-3, 20, 'obb3o'), (-3, 21, 'ocdbo'), (-3, 22, 'odfco'),
    (-2, 23, 'ofdo'), (-2, 24, 'oco'), (1, 24, 'd'), (-1, 25, 'o'), (-3, 25, 'c'),
]
TAIL_RUN = [                                # streaming back
    (-1, 12, 'oooo'), (-5, 13, 'ooooSSss5'), (-8, 14, 'oobc55554445'), (-9, 15, 'ocdcb4444443'),
    (-9, 16, 'odfdcb3333oo'), (-8, 17, 'ooddcooooo'), (-7, 18, 'oco'), (-10, 18, 'c'), (-4, 18, 'd'),
]
TAIL_UP = [                                 # the plume whipped up
    (-6, 11, 'ooo'), (-8, 12, 'oobcoooooo'), (-9, 13, 'ocdcb5SSss5'), (-9, 14, 'odfdc5554445'),
    (-8, 15, 'ooddc4444443'), (-6, 16, 'oocc3333oo'), (-3, 17, 'oooo'), (-10, 12, 'c'),
]
TAIL_DOWN = [                               # swung down
    (-1, 12, 'oooo'), (-3, 13, 'ooSSss5'), (-5, 14, 'oo555544'), (-7, 15, 'oo4444443'), (-8, 16, 'obc443333o'),
    (-9, 17, 'ocdcb33oo'), (-9, 18, 'odfdcoo'), (-8, 19, 'oddo'), (-7, 20, 'oo'), (-10, 20, 'c'),
]
TAILS = {                                   # drawing, and how far its root sits into the rump
    'key': (TAIL, 0), 'sway': ([(x + (1 if y >= 18 else 0), y, s) for x, y, s in TAIL], 0),
    'run': (TAIL_RUN, 3), 'up': (TAIL_UP, 3), 'down': (TAIL_DOWN, 3),
}
# legs, from the leg's top-left on the belly row (y 21); each bends at the wrist or the hock
FORE = {
    'stand': [(0, 0, 'o443o'), (0, 1, 'o433o'), (0, 2, 'o333o'), (0, 3, 'oKKKo'), (0, 4, 'oKKKKo'), (0, 5, 'okwkwo'), (1, 6, 'oooo')],
    'reach': [(0, 0, 'o443o'), (1, 1, 'o443o'), (2, 2, 'o433o'), (2, 3, 'oKKKo'), (2, 4, 'oKKKKo'), (2, 5, 'okwkwo'), (3, 6, 'oooo')],
    'reach_high': [(0, 0, 'o443o'), (1, 1, 'o4433o'), (3, 2, 'oo333o'), (4, 3, 'oKKKKo'), (5, 4, 'okwkwo'), (6, 5, 'oooo')],
    'push': [(0, 0, 'o443o'), (0, 1, 'o433o'), (-1, 2, 'o333o'), (-2, 3, 'oKKKo'), (-3, 4, 'oKKKo'), (-4, 5, 'okKKo'), (-3, 6, 'ooo')],
    'tuck': [(0, 0, 'o443o'), (0, 1, 'o4433o'), (0, 2, 'o3333Ko'), (1, 3, 'ooKKKKo'), (3, 4, 'oooo')],
}
HIND = {
    'stand': [(0, 0, 'o433o'), (0, 1, 'o433o'), (1, 2, 'o33o'), (1, 3, 'oKKo'), (1, 4, 'oKKKo'), (1, 5, 'okwkwo'), (2, 6, 'oooo')],
    'extend': [(0, 0, 'o433o'), (-1, 1, 'o433o'), (-3, 2, 'o433o'), (-4, 3, 'oKKo'), (-4, 4, 'oKKKo'), (-5, 5, 'okKKo'), (-4, 6, 'ooo')],
    'extend_high': [(0, 0, 'o433o'), (-2, 1, 'o4433o'), (-4, 2, 'oo333o'), (-5, 3, 'oKKKo'), (-7, 4, 'okKKKo'), (-6, 5, 'oooo')],
    'under': [(0, 0, 'o4433o'), (1, 1, 'o433o'), (1, 2, 'o33o'), (2, 3, 'oKKo'), (3, 4, 'oKKKo'), (3, 5, 'okwkwo'), (4, 6, 'oooo')],
    'tuck': [(0, 0, 'o433o'), (0, 1, 'o4333o'), (1, 2, 'o333KKo'), (2, 3, 'ooKKKKo'), (4, 4, 'oooo')],
}
FAR = {'4': '2', '3': '1', 'K': 'k', 'w': 'K'}       # far legs one step deeper
LEG_X = {'hind_far': 12, 'fore_far': 21, 'hind_near': 7, 'fore_near': 24}


def paint(strokes):
    im = Image.new('RGBA', (CELL, CELL))
    px = im.load()
    for x0, y, s in strokes:
        for i, ch in enumerate(s):
            x, yy = X0 + x0 + i, Y0 + y
            if ch != ' ' and 0 <= x < CELL and 0 <= yy < CELL:
                px[x, yy] = PALETTE[ch] + (255,)
    return im


def _leg(name, pose):
    strokes = (HIND if name.startswith('hind') else FORE)[pose]
    strokes = [(strokes[0][0], -1, strokes[0][2])] + strokes      # a hidden top row: stays in the body as it lifts
    if name.endswith('far'):
        strokes = [(x, y, ''.join(FAR.get(c, c) for c in s)) for x, y, s in strokes]
    return paint([(LEG_X[name] + x, 21 + y, s) for x, y, s in strokes])


def _stretch(im, split, k):
    """The part left of `split` moved k px left (k < 0: right), the gap filled by repeating the split column."""
    out = Image.new('RGBA', im.size)
    out.paste(im.crop((split, 0, CELL, CELL)), (split, 0))
    out.paste(im.crop((0, 0, split, CELL)), (-k, 0))
    col = im.crop((split, 0, split + 1, CELL))
    for i in range(max(k, 0)):
        out.paste(col, (split - k + i, 0))
    return out


def _arch(im, x0, x1, top, bottom):
    """Rows top..bottom between x0 and x1 lifted a pixel, the bottom row repeated under them."""
    out = im.copy()
    band = im.crop((x0, top, x1, bottom))
    out.paste(Image.new('RGBA', (x1 - x0, bottom - top + 1)), (x0, top - 1))
    out.paste(band, (x0, top - 1))
    out.paste(im.crop((x0, bottom - 1, x1, bottom)), (x0, bottom - 1))
    return out


def _body(kind):
    im = paint(BODY)
    if kind == 'stretch':                   # a longer back: the rump 2 px back, the gap filled from the waist
        im = _stretch(im, X0 + 14, 2)
    elif kind == 'arch':                    # collected: the rump 2 px in, the back lifted a pixel
        im = _arch(_stretch(im, X0 + 16, -2), X0 + 9, X0 + 21, Y0 + 12, Y0 + 21)
    return im


RIG = Rig((CELL, CELL), [                   # pivots: mid-torso, the neck, the tail root, hips, shoulders
    Bone('body', None, (X0 + 17, Y0 + 16), 0.0, 12),
    Bone('head', 'body', (X0 + 25, Y0 + 11), -1.2, 10),
    Bone('tail', 'body', (X0 + 5, Y0 + 14), 2.4, 10),
    Bone('hind_far', 'body', (X0 + 14, Y0 + 21), 1.5708, 6),
    Bone('fore_far', 'body', (X0 + 23, Y0 + 21), 1.5708, 6),
    Bone('hind_near', 'body', (X0 + 9, Y0 + 21), 1.5708, 6),
    Bone('fore_near', 'body', (X0 + 26, Y0 + 21), 1.5708, 6),
], ['hind_far', 'fore_far', 'tail', 'body', 'hind_near', 'fore_near', 'head'])


def frame(fn='stand', ff='stand', hn='stand', hf='stand', body='key', dy=0, hx=0, hy=0, head='key', tail='key',
          air=0, bx=0):
    """One frame. fn ff hn hf: the poses of the fore near / far and hind near / far legs. body: key, stretch,
    arch. dy: the body's bob (planted paws stay on the ground); hx, hy: the head's offset from the body; air:
    legs lifted (in the suspension); bx: the whole wolf moved (lunge, knockback). Returns the rig's parts:
    {bone: (that frame's drawing, rest place, offset)}."""
    rear = {'key': 0, 'stretch': -2, 'arch': 2}[body]
    t, root = TAILS[tail]
    return {
        'hind_far': (_leg('hind_far', hf), (0, 0), (bx + rear, -air)),
        'fore_far': (_leg('fore_far', ff), (0, 0), (bx, -air)),
        'tail': (paint(t), (0, 0), (bx + rear + root, dy)),
        'body': (_body(body), (0, 0), (bx, dy)),
        'hind_near': (_leg('hind_near', hn), (0, 0), (bx + rear, -air)),
        'fore_near': (_leg('fore_near', fn), (0, 0), (bx, -air)),
        'head': (paint(HEADS[head]), (0, 0), (bx + hx, dy + hy)),
    }


# (name, ms per frame, frames). Slynyrd's rules: extremes held, a 1 px bob, the head a frame behind the body,
# anticipation held before the strike, follow-through held after it.
ANIMS = [
    ('idle', 180, [                         # the chest sinks a pixel, the head follows late, tail sway, ear flick
        frame(hy=1), frame(tail='sway'), frame(tail='sway', dy=1, hy=-1, head='twitch'), frame(dy=1),
    ]),
    ('run', 80, [                           # a gallop: extended, front lands, front pushes, collected, hind pushes, reach
        frame('reach_high', 'reach_high', 'extend_high', 'extend_high', 'stretch', dy=-1, hx=1, hy=1, head='run', tail='run', air=1),
        frame('stand', 'reach', 'tuck', 'tuck', 'key', dy=1, hx=1, hy=1, head='run', tail='up'),
        frame('push', 'stand', 'under', 'tuck', 'arch', dy=1, hy=1, head='run', tail='up'),
        frame('tuck', 'push', 'under', 'under', 'arch', dy=0, hy=1, head='run', tail='run'),
        frame('tuck', 'tuck', 'extend', 'under', 'key', dy=-1, hx=1, head='run', tail='down'),
        frame('reach', 'tuck', 'extend', 'extend', 'stretch', dy=-1, hx=1, head='run', tail='run'),
    ]),
    ('attack', 75, [                        # crouch (held), lunge, bite, snap (held), recover
        frame('reach', 'reach', 'under', 'under', 'arch', dy=1, hx=-2, hy=2, head='run', tail='down', bx=-1),
        frame('reach', 'reach', 'under', 'under', 'arch', dy=2, hx=-3, hy=2, head='run', tail='down', bx=-2),
        frame('reach_high', 'reach_high', 'extend', 'extend', 'stretch', dy=-1, hx=3, head='bite', tail='run', air=1, bx=1),
        frame('reach', 'reach', 'extend', 'extend', 'stretch', hx=3, head='bite', tail='run', bx=2),
        frame('reach', 'stand', 'extend', 'extend', 'stretch', hx=3, hy=1, tail='run', bx=2),
        frame('reach', 'stand', 'extend', 'extend', 'stretch', hx=3, hy=1, tail='up', bx=2),
        frame(hx=1, tail='up', bx=1),
        frame(tail='sway'),
    ]),
    ('hurt', 70, [                          # jolted back, the head thrown up, eye shut, braced
        frame('reach', 'reach', 'stand', 'stand', hx=-1, hy=-1, head='hurt', tail='down', bx=-2),
        frame('reach', 'reach', 'stand', 'stand', hx=-1, head='hurt', tail='down', bx=-2),
        frame(tail='sway', bx=-1),
        frame(),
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
