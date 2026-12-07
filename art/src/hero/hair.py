"""The hero's head under the hair, and the hair styles that go on top of it.

The hair is a layer of its own so the player can change it (and later the clothes) without
redrawing the hero: every view has a bald head, and every style has a layer for each view that
is painted over it. Any style goes on either face; the colour is a palette swap.

  front : rows in outfits.py's 24 x 32 box, outline included. A style's `front` rows (0-17: head and
          scarf) are painted over the head; its `under` rows (18-22) only fill empty pixels, so
          long hair stays behind the shoulders and arms.
  side  : interior only (figure.py adds the outline), facing right, drawn at the bald head's origin.
  back  : interior only, drawn at the bald head's origin, then mirrored with the rest of the
          view.

The newer styles are drawn as the hair's inside only (see _style): the front gets its outline
added round the hair except against the face, a front may rise above the head's box (spikes,
a tied tail), and a side or back layer may start up and left of the head's origin.

Letters: H h j hair (light, mid, dark), r the red hair tie, b brows (they take the hair
colour). Everything else is the face: s k skin, W shine, l lashes, w d E e eyes, x blush,
f freckles, % mouth, o outline.

A look is 'male' or 'female' (the face) with that face's usual hair, or 'face/style' or
'face/style/colour', e.g. 'female/short', 'male/long/black', 'male/none' (bald).
"""

# ---------------------------------------------------------------------------
# Bald heads
# ---------------------------------------------------------------------------
BALD_FRONT = {
    'male': [
        '........................',
        '.........oooooo.........',
        '.......oossssssoo.......',
        '......osWWssssssso......',
        '.....osWsssssssssko.....',
        '....osssssssssssssko....',
        '....osssssssssssssko....',
        '....osssssssssssssko....',
        '....osssbbbssbbbssko....',
        '....osssssssssssssko....',
        '...okssslllsslllsssko...',
        '...osksswddssddwsskso...',
        '...okssxWEesseEWxssko...',
        '....okssfss%%ssfssko....',
        '.....ooksssssssskoo.....',
    ],
    'female': [
        '........................',
        '.........oooooo.........',
        '.......oossssssoo.......',
        '......osWWssssssso......',
        '.....osWsssssssssko.....',
        '....osssssssssssssko....',
        '....osssssssssssssko....',
        '....osssssssssssssko....',
        '....ossssbbbssbbbsko....',
        '....osssssssssssssko....',
        '...okssslllsslllsssko...',
        '...osksswddssddwsskso...',
        '...oksssWEesseEWsssko...',
        '....oksxsfs%%sxsssko....',
        '.....ookkssssssskoo.....',
    ],
}
BALD_SIDE = [
    '.................',
    '.....sssssss.....',
    '...ssWWsssssss...',
    '..ssWssssssssss..',
    '.sssssssssssssss.',
    '.sssssssssssssss.',
    '.sssssssssssssss.',
    '.ssssssssssbbbss.',
    '.kssssssssssssss.',
    '.kssssskssslllss.',
    '.kkssskksssWddss.',
    '..kssskksssWEesss',
    '..kksskksssxxssk.',
    '...kkkkksssss%ss.',
    '.....kkkssssssk..',
]
BALD_BACK = [
    '................',
    '.....ssssss.....',
    '...sWWsssssss...',
    '..sWssssssssss..',
    '.ssssssssssssss.',
    '.sssssssssssssk.',
    '.sssssssssssssk.',
    '.sssssssssssssk.',
    '.sssssssssssssk.',
    'kssssssssssssskk',
    'ksssssssssssskkk',
    '..kssssssssskk..',
    '...ksssssskkk...',
    '.....kksskk.....',
]

# ---------------------------------------------------------------------------
# Hair styles: one layer per view ('.' shows the head under it)
# ---------------------------------------------------------------------------
HAIR = {
    # short and tousled with a cowlick, ears showing, sideburns
    'short': dict(
        front=[
            '.........oo..ooo........',
            '........oHH..HHHo.......',
            '........hHHhhHHHhjo.....',
            '.....ohHhhhHhhhhhjo.....',
            '....ohHhhhhhhhHhhhjo....',
            '.....hhHhhhhhHhhhhj.....',
            '.....hhhjhhhhhjhhhj.....',
            '.....hhj.jhj.jhj.jh.....',
            '.....hj..........jh.....',
            '.....hj..........jh.....',
            '.....j............j.....',
            '........................',
            '........................',
            '........................',
            '........................',
            '........................',
            '........................',
            '........................',
        ],
        side=[
            '......HH.HHH.....',
            '....hHHhhHHHh....',
            '..hHHhhhHhhhhh...',
            '.hHhhhhhhhHhhhj..',
            '.hhHhhhhhhhhHhhj.',
            'hhhhhjhhhhhhhjhj.',
            'hhhhjhhhhjhj.jhj.',
            'hhhjjhhhhj.....j.',
            'hhjjhhhhj........',
            'hhjjhhh.j........',
            '.hjjhh..j........',
            '.hhjjh...........',
            '.hhjjh...........',
            '..hjjj...........',
            '....j............',
        ],
        back=[
            '......HH.HHH....',
            '....hHHhhHHHhh..',
            '..hhHHhhhHHhhhh.',
            '.hhHHhhhhhHHhhhh',
            '.hhHhhhjhhhHhhhj',
            'hhhhhhjhhhhhhhjj',
            'hhhhhjhhhjhhhhjj',
            'hHhhjhhhhjhhhhjj',
            'hhhjhhhhjhhhhjjj',
            '.hhjhhhjhhhhjjj.',
            '.hhjjhhjjhhjjjj.',
            '.hjjjhjjjjhjjjj.',
            '..jjjjjjjjjjjj..',
            '....j......j....',
        ],
    ),
    # long, side-swept bangs, a tuft tied with a red band; falls behind the shoulders
    'long': dict(
        front=[
            '.........oooooo...ooo...',
            '........ohhHHhho.ohHjo..',
            '........hHHhhhhrrhhjo...',
            '.......hHHhhhHhhrrhjo...',
            '......hHhhhHhhhhhj.hjo..',
            '.....hhhhHhhhhjhhhj.hjo.',
            '.....hhhhhhhhj..hhj.ohjo',
            '.....hhhhhhj.....hj.oo..',
            '...ohhhhhj........jhho..',
            '...ohhhj..........jhho..',
            '..ohhhhj.........jhhho..',
            '.ohhhhhj........jhhhhho.',
            '.ohhhhj..........jhhhho.',
            '.ohhhhj.........jhhhho..',
            '..ohhhjo..........jhhho.',
            '.ohhh...................',
            '.ohHh...................',
            '.ohHh...................',
        ],
        under=[
            '.ohhh...................',
            '.ohhjo.............ohho.',
            '.ohjo..............ohjho',
            '.oho...............ohjo.',
            '.oo.................oo..',
        ],
        side=[
            '......HH.HHH.......',
            '....hHHhhHHHh......',
            '..rrHhhhHhhhhh.....',
            '.hHhhhhhhhHhhhj....',
            '.hhHhhhhhhhhHhhj...',
            'hhhhhjhhhhhhhjhj...',
            'hhhhjhhhhjhj.jhj...',
            'hhhjjhhhhj.....j...',
            'hhjjhhhhj..........',
            'hhjjhhh.j..........',
            '.hjjhh..j..........',
            '.hhjjh.............',
            '.hhjjh.............',
            'hhjjjj.............',
            'hhjjj..............',
            'hhj................',
            'hjj................',
            '.jj................',
        ],
        back=[
            '......HH.HHH....',
            '....hHHhhHHHhh..',
            '..hhHHhhhHHhhhh.',
            '.hhHHhhhhhHHhhhh',
            '.hhHhhhjhhhHhhhj',
            'hhhhhhjhhhhhhhjj',
            'hhhhhjhhhjhhhhjj',
            'hHhhjhhhhjhhhhjj',
            'hhhjhhhhjhhhhjjj',
            '.hhjhhhjhhhhjjj.',
            '.hhjjhhjjhhjjjj.',
            '.hjjjhjjjjhjjjj.',
            '.hhjjjjjjjjjjhh.',
            '.hjjjjhjjhjjjjh.',
            '..hjjjjjjjjjjh..',
            '...hjjhjjhjjh...',
            '....jjjjjjjj....',
            '......rr........',
        ],
    ),
}
STYLES = ['short', 'long']
DEFAULT = {'male': 'short', 'female': 'long'}
DEFAULT_FACE = {v: k for k, v in DEFAULT.items()}

# H h j hair, b brows
COLOURS = {
    'chestnut': dict(H='#B8804E', h='#8C5634', j='#5E3624', b='#6E4028'),
    'black':    dict(H='#6A6080', h='#463F5A', j='#322C42', b='#3A3348'),
    'blonde':   dict(H='#F6D67E', h='#DAAA4C', j='#A87A30', b='#A87A30'),
    'ginger':   dict(H='#E8824E', h='#BA5430', j='#843822', b='#8E4028'),
    'silver':   dict(H='#F4F2F8', h='#C8C6D8', j='#9290AA', b='#9290AA'),
}


def look_parts(look):
    """'female/short/black' -> ('female', 'short', 'black'). Style 'none' is bald (None)."""
    face, style, colour = (look.split('/') + ['', ''])[:3]
    style = style or DEFAULT[face]
    return face, None if style == 'none' else style, colour or 'chestnut'


def over(rows, layer, y0=0):
    """Paint a layer's pixels over rows (starting at row y0); '.' keeps what is there."""
    out = list(rows)
    for j, lr in enumerate(layer):
        r = list(out[y0 + j])
        for x, ch in enumerate(lr):
            if ch != '.':
                r[x] = ch
        out[y0 + j] = ''.join(r)
    return out


def under(rows, layer, y0):
    """Like over, but only into empty pixels: the layer stays behind what is drawn."""
    out = list(rows)
    for j, lr in enumerate(layer):
        r = list(out[y0 + j])
        for x, ch in enumerate(lr):
            if ch != '.' and r[x] == '.':
                r[x] = ch
        out[y0 + j] = ''.join(r)
    return out



# ---------------------------------------------------------------------------
# Styles drawn as the hair's inside only
# ---------------------------------------------------------------------------
_FACE = {(x, y) for y, r in enumerate(BALD_FRONT['male']) for x, ch in enumerate(r) if ch not in '.o'}


def _style(front, side, back, under_rows=None):
    """front: (top row, 24-wide rows); side, back: (x, y of the first row's first pixel against
    the bald head's origin, rows). Returns the layers in the form the drawing code uses: the
    front outlined and split at row 0 ('above' is drawn over the head's box), side and back with
    their offsets ('side_at', 'back_at')."""
    top, rows = front
    cells = {(x, top + j): ch for j, r in enumerate(rows) for x, ch in enumerate(r) if ch != '.'}
    out = dict(cells)
    for (x, y) in cells:
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if q not in cells and q not in _FACE and 0 <= q[0] < 24:
                out[q] = 'o'
    lift = max(0, -min(y for _, y in out))
    assert max(y for _, y in out) <= 17
    full = [''.join(out.get((x, y), '.') for x in range(24)) for y in range(-lift, 18)]
    st = dict(front=full[lift:], above=full[:lift])
    for view, (at_x, at_y, vrows) in (('side', side), ('back', back)):
        st[view], st[view + '_at'] = list(vrows), (at_x, at_y)
    if under_rows:
        st['under'] = under_rows
    return st



# The hair's inside only: front (top row, 24-wide rows), side and back (x, y against the
# bald head's origin, rows)
HAIR.update({
    # spikes swept up and back, jagged bangs
    'spiky': _style(
        front=(-3, [
            '...........Hj...........',
            '.....Hj...hHhj...Hj.....',
            '.....hHj..HHhhj.hhj.....',
            '....hHHhhHhhhhhhhhhj....',
            '...hHHhhhHhhhhhhhhhhj...',
            '...hhHhhhhhhhhHhhhhhj...',
            '.HhhhHhhhhhhhhhhhhhhhjj.',
            '..hhHhhhhhhhhhhhhhhhjj..',
            '...hhhhhhhhhhhhhhhhhj...',
            '...hhhjhhhhhhjhhhhhhj...',
            '...hhj.jh.hj..jh.jhhj...',
            '....hj..j..j...j..jh....',
            '....hj............jh....',
            '.....j............j.....',
        ]),
        side=(-3, -3, [
            '.....H....H.........',
            '....hHj..hHj..H.....',
            '.HhhHhj.hHhhjhHj....',
            '..hhhHhhhhHhhhHhj...',
            '..hhhhHhhhhhhhhhhj..',
            '..hhhhhhhhhhhhhhhhj.',
            'Hhhhhhhhhhhhhhhhhhjj',
            '..hhhhhhhhhhhhhhhhj.',
            '..hhhhhhhhhhhhhhhjj.',
            '..hhhhhhhhhj....hj..',
            'hhjhhhhhhhhj.....j..',
            '..hhhhhhhhhj........',
            '...hhhhhhh.j........',
            '...hhhhhh..j........',
            '....hhhhj...........',
            '..jjhhhj............',
            '.....jjj............',
        ]),
        back=(-2, -3, [
            '......H....Hj......',
            '.....hHj..hHhj.Hj..',
            '....hHhj.hHhhhhhj..',
            '...hHhhhHhhhhhhhj..',
            '..hhHhhhhhhhHhhhhj.',
            'HhhhHhhhhhhhhHhhhjj',
            '.hhhHhhhhhhhhhhhhj.',
            '..hhHhhhhhhhhHhhhj.',
            '..hhhhhhhhhhhhhhhj.',
            'Hhhhhhhhjhhhhhhhhjj',
            '..hhhhhhhjhhhhhhjj.',
            '...hhhhhhjhhhhhhj..',
            '...hhhhhjhhhhhjjj..',
            '...hhhhjhhhhhjjjj..',
            '....hhhjhhhhjjjj...',
            '.....hjhhjhhjhj....',
            '......j..j..j......',
        ]),
    ),
    # pulled back into a high tail tied with a red band, a side-swept fringe
    'ponytail': _style(
        front=(-2, [
            '...............Hh.......',
            '..............hHhj......',
            '.........hHHhhhrrj......',
            '.......hHHhhhhhhhhhhj...',
            '.....hHHhhhhhhhhhhhhhj..',
            '.....hHhhhhhhhhhhhj.Hhh.',
            '.....hhhhhhhhhhhhhj.hHh.',
            '.....hhhhhhhhhhhhhj..Hh.',
            '.....hhhhhhhhhhjhhj..Hh.',
            '.....hhhhhj......hj..Hh.',
            '.....hj...........j..Hh.',
            '.....j...............hh.',
            '.....................hh.',
            '.....................hh.',
            '.....................hj.',
            '.....................j..',
        ]),
        side=(-3, 0, [
            '..hHh...hHHhhh.....',
            '.hhhrrhHHhhhhhh....',
            'hhh.rrhHhhhhhhhhh..',
            'hhj..hhhhhhhhhhhhh.',
            'hhj.hhhhhhhhhhhhhhj',
            'hhj.hhhhhhhhhhhhhjj',
            'hhj.hhhhhhhh....hj.',
            'hhj.hhhhhhhj.......',
            'hhj.hhhhhhhj.......',
            'hhj.hhhhj..........',
            'hj..hhhj...........',
            '.hj..hj............',
            '.j.................',
        ]),
        back=(1, 0, [
            '....hHHhhh....',
            '..hHHrrrrhhh..',
            '.hHhhhHhjhhhj.',
            'hHhhjhHhjjhhhj',
            'hhhhjhHhjjhhhj',
            'hhhhjhHhhjhhhj',
            'hhhhjhHhhjhhjj',
            'hhhhjhHhhjhhjj',
            'hhhhjhHhhjhjjj',
            'hhhhjhHhhjhjjj',
            'hhhhjhHhhjjjjj',
            '.jhhjhHhhjjjj.',
            '...jjhHhjjj...',
            '.....hHhj.....',
            '.....hhj......',
            '.....hj.......',
            '......j.......',
        ]),
    ),
    # a rounded chin-length bob with blunt bangs, covering the ears
    'bob': _style(
        front=(1, [
            '.........hHHhhh.........',
            '.......hHHhhhhhhh.......',
            '.....hhHHHhhhhhhhhh.....',
            '....hHHhhhHHHHhhhhhj....',
            '...hHhhhhhhhhhHHhhhhj...',
            '...hhhhhhhhhhhhhhhhhj...',
            '...hhjhjhjhjhjhjhjhhj...',
            '...hhhj..........jhhj...',
            '...hhhj..........jhhj...',
            '...hhj............jhj...',
            '...hhj............jhj...',
            '...hhj............jhj...',
            '....hj............jh....',
        ]),
        side=(-1, 0, [
            '......hHHhhh.....',
            '....hHHhhhhhhh...',
            '..hhHHHHhhhhhhhj.',
            '.hHhhhhHHHHhhhhhj',
            'hhHhhhhhhhHHHhhhj',
            'hhhhhhhhhhhhhhhhj',
            'hhhhhhhhhhhjhjhj.',
            'hhhhhhhhhj.......',
            'hhhhhhhhhj.......',
            'hhhhhhhhhj.......',
            'hhhhhhhhhj.......',
            'hhhhhhhhhj.......',
            '.hhhhhhhhj.......',
            '...jjjjjj........',
        ]),
        back=(-1, 0, [
            '......hHHhhh......',
            '....hHHhhhhhhh....',
            '...hhHHHHhhhhhj...',
            '..hHhhhhHHHHhhhj..',
            '.hHhhhhhhhhHHHhhj.',
            'hhhhhhhhhhhhhhhhhj',
            'hhhhhhhhhhhhhhhhhj',
            'hhhhhhhhhhhhhhhhjj',
            'hhhhhhhhhhhhhhhhjj',
            'hhjhhhjhhhjhhhjhjj',
            'hhjhhhjhhhjhhhjhjj',
            'hjjhhjjhhjjhhjjjjj',
            '.jjjjjjjjjjjjjjjj.',
        ]),
    ),
    # cropped close to the head
    'buzz': _style(
        front=(1, [
            '.........hHHhhh.........',
            '.......hHHhhhhhhh.......',
            '......hHHhhhhhhhhj......',
            '.....hHhhhhhhhhhhhj.....',
            '.....hhhhhhhhhhhhhj.....',
            '.....hjhjhjhjhjhjhj.....',
            '.....hj..........hj.....',
            '.....j............j.....',
        ]),
        side=(1, 1, [
            '....hHHhhhh...',
            '..hHHHhhhhhhh.',
            '.hHHhhhhhhhhhj',
            'hHhhhhhhhhhhhj',
            'hhhhhhhhhhhhj.',
            'hhhhhhhhjhjhj.',
            'hhhhhhhj......',
            'hhhhhhhj......',
            'hhhhj.........',
            'hhhj..........',
            '.jj...........',
            '..j...........',
        ]),
        back=(1, 1, [
            '....hHHhhh....',
            '..hHHHhhhhhh..',
            '.hHHhhhhhhhhh.',
            'hHhhhhhhhhhhhh',
            'hhhhhhhhhhhhhj',
            'hhhhhhhhhhhhhj',
            'hhhhhhhhhhhhhj',
            'hhhhhhhhhhhhjj',
            'hhhhhhhhhhhhjj',
            'hhhhhhhhhhhjjj',
            '.jhjhjhjhjhjj.',
            '...j.j.j.j....',
        ]),
    ),
})
STYLES += ['spiky', 'ponytail', 'bob', 'buzz']
