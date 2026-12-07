"""The hero's head under the hair, and the hair styles that go on top of it.

The hair is a layer of its own so the player can change it (and later the clothes) without
redrawing the hero: every view has a bald head, and every style has a layer for each view that
is painted over it. Any style goes on either face; the colour is a palette swap.

  front : rows in hero3's 24 x 32 box, outline included. A style's `front` rows (0-17: head and
          scarf) are painted over the head; its `under` rows (18-22) only fill empty pixels, so
          long hair stays behind the shoulders and arms.
  side  : interior only (rpg adds the outline), facing right, drawn at the bald head's origin.
  back  : interior only, drawn at the bald head's origin, then mirrored with the rest of the
          view.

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
    '.ssssssssssssss..',
    '.sssssssssssssss.',
    '.sssssssssssssss.',
    '.sssssssssssssss.',
    '.ssssssssssbbbss.',
    '.kssssssssssssss.',
    '.kssssskssslllss.',
    '.kkssskksssddwsss',
    '..kssskkssseEWsk.',
    '..kksskksssxxsss.',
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
            '.hHhhhhhhhhHhhj..',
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
            '.hHhhhhhhhhHhhj....',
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

