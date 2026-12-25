"""One of the thousand: a small shadow in a hood, placed pixel by pixel. The giant is nothing but them, and whoever comes off it is the same one again, so there is one set of drawings for both.

A drawing is put together from a head for each of the eight ways it can face, and from a trunk and legs for what it does. Tones are written as numbers (1 dark to 4 light), and only when it is laid down does it get the
colours of its hood and of the light that falls on it. '#' is its line, 't' what is under the hood, 'v' an eye, 'x' a hand."""

WAYS = ['r', 'dr', 'd', 'dl', 'l', 'ul', 'u', 'ur']                                            # which way it faces in the picture, from the right, clockwise

HEADS = {
    'd': ['..####..', '.#4433#.', '#443332#', '#3tttt2#', '#3vttv2#', '#2vttv1#', '.##tt##.'],
    'dr': ['..####..', '.#4433#.', '#444333#', '#443ttt#', '#443vtv#', '#332vtv#', '.#22#t#.'],
    'dl': ['..####..', '.#4433#.', '#444332#', '#ttt332#', '#vtv332#', '#vtv221#', '.#t#21#.'],
    'r': ['..####..', '.#4433#.', '#444333#', '#4443tt#', '#4433tv#', '#3332tv#', '.#222##.'],
    'l': ['..####..', '.#4433#.', '#444332#', '#tt3332#', '#vt3322#', '#vt2221#', '.##211#.'],
    'u': ['..####..', '.#4433#.', '#444332#', '#443332#', '#433322#', '#332221#', '.#2211#.'],
    'ur': ['..####..', '.#4433#.', '#444333#', '#443333#', '#433332#', '#332222#', '.#2211#.'],
    'ul': ['..####..', '.#4433#.', '#443332#', '#443332#', '#433322#', '#322221#', '.#2211#.'],
}
TRUNKS = {                                          # what one sees of its cloak
    'stand': ['#322211#', '#322111#', '#221111#', '.#1111#.'],
    'up': ['x322211x', '#322111#', '.#2111#.', '.#1111#.'],
}

# ---- and as one of its own, down in the wheat. (across, up) from the middle of its feet
FEET = {                                            # how its two feet go, seen from the side and from the front: (across, up) of each, in the four drawings of its run
    'r': [((-3, 0), (3, 1)), ((-1, 0), (1, 1)), ((3, 0), (-3, 1)), ((1, 0), (-1, 1))],
    'd': [((-2, 0), (1, 2)), ((-2, 0), (1, 0)), ((-2, 2), (1, 0)), ((-2, 0), (1, 0))],
}
AHEAD = {'r': (1, 0), 'dr': (.7, -.7), 'd': (0, -1), 'dl': (-.7, -.7), 'l': (-1, 0), 'ul': (-.7, .7), 'u': (0, 1), 'ur': (.7, .7)}
CLOAK = ['#322211#', '#322111#', '#221111#', '.######.']
FLIES = ['#322211#', '#3221111#', '.#221111#', '..######.']                                     # running to the left: its hem streams to the right
BALL = [                                            # over and over it goes: where one sees into its hood
    ['..#####..', '.#44433#.', '#4443ttt#', '#443tvtv#', '#433tttt#', '#3332tt2#', '#3322221#', '.#22211#.', '..#####..'],
    ['..#####..', '.#44433#.', '#4444333#', '#4433332#', '#433tt32#', '#33tttt2#', '#22tvtv1#', '.#2ttt1#.', '..#####..'],
    ['..#####..', '.#44433#.', '#ttt4433#', '#vtvt332#', '#tttt332#', '#2tt3322#', '#2222221#', '.#22211#.', '..#####..'],
    ['..#####..', '.#4tttt#.', '#4vtvtt3#', '#44ttt33#', '#4433332#', '#4333322#', '#3322221#', '.#22211#.', '..#####..'],
]
ACTS = {'stand': 2, 'run': 4, 'daze': 2, 'ball': 4, 'push': 2, 'cower': 1, 'light': 3}


def rows(px, table, x, up):
    """Lays these rows down, the first at the top, its left edge at x, its last row at `up`."""
    for j, row in enumerate(table):
        for i, ch in enumerate(row):
            if ch != '.':
                px[x + i, up + len(table) - 1 - j] = ch


def one(way, act, i):
    """{(across, up): tone} of one of them doing that."""
    px, a = {}, AHEAD[way]
    side = 'l' if a[0] < -.1 else 'r' if a[0] > .1 else ''
    if act == 'ball':
        rows(px, BALL[i if side != 'l' else [2, 1, 0, 3][i]], -4, 0)
        return px
    if act == 'light':                              # it straightens up, its hood falls back, and it is a light
        if i == 0:
            rows(px, CLOAK, -4, 1)
            rows(px, HEADS[way], -4, 5)
        elif i == 1:
            rows(px, ['...11...', '..1221..', '..2332..', '.134431.', '.234432.', '12444421', '13444431', '12444421', '.234432.', '.123321.', '..1221..'], -4, 1)
        else:
            rows(px, ['...22...', '..2332..', '.233332.', '..3443..', '.344443.', '34444443', '.344443.', '..3443..', '...22...'], -4, 5)
        return px
    if act == 'daze':                               # it sits there and holds its head
        rows(px, ['.#322221#.', '#33222111#', '.########.'], -5, 0)
        k = i if side != 'l' else -i
        rows(px, HEADS[way], -4 + k, 3)
        for q, ch in list(px.items()):
            if ch == 'v':
                px[q] = 'u'
        return px
    lift, lean = 0, 0
    if act == 'run':
        for f, z in FEET['r' if side else 'd'][i]:
            f = f if side != 'l' else -f
            for d in (-1, 0, 1) if side else (0, 1):
                px[f + d, z] = '#'
            px[f, z + 1] = px[f + (0 if side else 1), z + 1] = '1'
        lift, lean = (0, 1, 0, 1)[i], {'r': 1, 'l': -1, '': 0}[side]
        if side:
            hem = FLIES if side == 'l' else [r.ljust(9, '.')[::-1] for r in FLIES]
            hem = [r.translate(str.maketrans('123', '321')) if side == 'r' else r for r in hem]
            rows(px, hem, -4 if side == 'l' else -5, 1 + lift)
        else:
            rows(px, CLOAK, -4, 1 + lift)
    else:
        px.update({(-2, 0): '#', (-1, 0): '#', (1, 0): '#', (2, 0): '#'})
        rows(px, CLOAK[i:] if act == 'stand' else CLOAK, -4, 1)
        lift = -i if act == 'stand' else 0
    if act == 'push':                               # both hands up against whatever it holds
        lean, lift = round(a[0] * 1.4), -i
        rows(px, CLOAK, -4, 1)
    rows(px, HEADS[way], -4 + lean, 5 + lift)
    if act in ('push', 'cower'):
        x, y = lean, 11 - i if act == 'push' else 9
        for s in (-1, 1):
            q = x + (4 if s > 0 else -5) + (0 if act == 'push' else -s)
            for k in range(4 if act == 'push' else 2):
                px[q, y - 1 - k] = '3' if k < 2 else '2'
                px[q + s, y - 1 - k] = '#'
            px[q, y] = px[q, y + 1] = 'x'
            px[q + s, y] = px[q, y + 2] = '#'
    return px


BRIGHT = dict(zip('1234', 'LMNO'), **{'#': 'K', 't': 'N', 'v': 'O', 'u': 'O', 'x': 'O'})


def inked(px, hood, level=2, lit=0):
    """The same in its colours. hood: the six letters of its cloak; level: how much light falls on it; lit: it has turned to light."""
    out = {}
    for q, ch in px.items():
        if lit:
            out[q] = BRIGHT[ch]
        elif ch in '1234':
            out[q] = hood[max(0, min(5, int(ch) - 2 + level))]
        else:
            out[q] = {'#': 'o'}.get(ch, ch)
    return out
