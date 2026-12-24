"""Her head, placed pixel by pixel in five views (the three from the left are mirrored): hair parted in the middle, a pearl on her brow, a fin for an ear with
an emerald under it, a long still face. Eyes, brows and mouth are drawn again for each look. A row is 23 pixels wide, her middle is the twelfth."""
from handdrawn.sentinel.drawing import spot
from lib.pen import Part

from .skeleton import clamp, near

LEFT, UP = 11, 11                                   # the pixels left of her head's middle, and the rows above it
SHADED = str.maketrans('65432xw', '54332wv')       # the side away from the light


def _both(half):
    """Rows drawn as their left half and the middle column; the light comes from the left."""
    return [r + r[-2::-1].translate(SHADED) for r in half]


HEADS = {
    0: _both(['.......22233', '.....2233444', '....22344555', '...223455566', '...234556655', '..223455554j', '..2345554ghi', '..234554ghhi', '..23454ghhhi', '..2344ghhhhi', '..234ghhhhhi',
              '..234ghhhhhi', '..234ghhhhhi', '..234ghhhhhi', '..223ghhhhhi', '..223ghhhhgi', '..222ghhhhhg', '...22.ghhhhh', '...12.ghhhhh', '...12..ghhhh', '...1....gggf']),
    1: ['......2223333222.......', '....22334455443322.....', '...2234555665544332....', '..223455666655544332...', '..2345555655554444332..', '.22344455554j544443322.', '.2344445554ghih4444332.',
        '.234444554ghhiih444332.', '.23444454ghhhiihh34432.', '.2344444ghhhhhihhh3432.', '.234443ghhhhhhihhhh332.', '.234443ghhhhhhihhhhg32.', '.234443ghhhhhhihhhhg32.', '.234433ghhhhhhihhhhg32.',
        '.234333.ghhhhhihhhhg2..', '.23433..ghhhhhhighhg2..', '.23323..ghhhhhhhghhg...', '..2332..ghhhhhhhhhg....', '..222....ghhhhhhhg.....', '...2......ghhhhhg......', '...........fgggf.......'],
    2: ['.....2223333222........', '...22334455443322......', '..2234555665544332.....', '.223455666655544332....', '.2345555655554444332...', '223444555545544443j2...', '23444455554444443gh....',
        '23444445555444443ghi...', '234444445554444gghhi...', '23444444455444ghhhhi...', '2344444444544ghhhhhi...', '23444443444444hhhhhh...', '23444434444443hhhhhh...', '23444433444433ghhhhhh..',
        '2344443344433.ghhhhhih.', '2344333344333.ghhhhhgh.', '234433.33433..fghhhhhg.', '23443..23332..fghhhhh..', '.2332...2322...fghhhg..', '.232.....22.....fghhg..', '..2..............fff...'],
    3: ['.......2223333222......', '.....22334455443322....', '....2234555665544332...', '...223455666655544332..', '..22345555655554444332.', '..23444555545544444332.', '.2234444555444444443322',
        '.2344444554444444433332', '.2344444454444444333332', '.2344444444444443333322', '.2344434444444433333322', '.2344434444344433333hh2', '.2344334443344333333hhg', '.2334334443344332233hg.',
        '.2334334433343332.23g..', '.233433443334332..2....', '..23323443233432.......', '..23323443233321.......', '...232233222332........', '...22.2332.2322........', '......222...22.........'],
    4: _both(['.......22233', '.....2233444', '....22344555', '...223455566', '..2234555565', '..2344455555', '.22344445554', '.23444444544', '.23444443444', '.23444443444', '.23443443443', '.22443443443',
              '..2343443443', '..2343343443', '..2343343343', '..2333343343', '...233333343', '...223323343', '....22323332', '.....2.22323', '........2.22']),
}
# the fins that are her ears, an emerald hanging from each: (the column of the first pixel, the row above her middle, rows); from the front the left one is given
EARS = {0: [(-12, 2, ['x..x.', 'wx.xw', '.wvwv', '..uvv', '...uv', '...G.', '...G.'])], 1: [(-8, 2, ['x..x..', 'wx.xw.', '.wxvwv', '..wvuv', '...uvu', '....u.', '....G.', '....G.'])],
        2: [(-5, 3, ['x...x..', 'xw.xwx.', '.wxwvwv', '..wvuvw', '...vuvv', '....uv.', '.....G.', '.....G.'])], 3: [(2, 2, ['x..x..', 'wx.xw.', '.wxvwv', '..wvuv', '...uvu', '....u.', '....G.', '....G.'])],
        4: [(-12, 2, ['x..x.', 'wx.xw', '.wvwv', '..uvv', '...uv', '...G.', '...G.'])]}
# her eyes and brows, by the way she is seen: (the first row, the column of the first pixel, rows; '.': what is there stays). From the front the left one is given
EYES = {
    'half': {0: (9, 6, ['..22', '22..', 'kkkk', 'keEe', '.ff.']), 1: (9, 8, ['..22...2.', '22.....22', 'kkkk..kkk', 'keEe..kEe', '.ff....f.']), 2: (9, 16, ['.22', '2..', 'kkk', 'keE', '.f.'])},
    'open': {0: (8, 6, ['..22', '22..', 'kkkk', 'keFE', 'keEe', '.ff.']), 1: (8, 8, ['..22...2.', '22.....22', 'kkkk..kkk', 'keFE..kFE', 'keEe..keE', '.ff....f.']), 2: (8, 16, ['.22', '2..', 'kkk', 'kFE', 'keE', '.f.'])},
    'glare': {0: (9, 6, ['22..', '..22', 'kkkk', '.eFE', '..f.']), 1: (9, 8, ['22.....2.', '..22..22.', 'kkkk..kkk', '.eFE..EF.', '..f....f.']), 2: (9, 16, ['2..', '.22', 'kkk', '.EF', '..f'])},
    'shut': {0: (8, 6, ['..22', '22..', '....', '....', 'k..k', '.kk.']), 1: (8, 8, ['..22...2.', '22.....22', '.........', '.........', 'k..k..k.k', '.kk....k.']), 2: (8, 16, ['.22', '2..', '...', '...', 'k.k', '.k.'])},
    'daze': {0: (8, 6, ['..22', '22..', '....', 'kkkk', '.fEe', '..f.']), 1: (8, 8, ['..22...2.', '22.....22', '.........', 'kkkk..kkk', '.fEe...fE', '..f.....f']), 2: (8, 16, ['.22', '2..', '...', 'kkk', '.fE', '..f'])},
    'wide': {0: (7, 6, ['..22', '22..', '....', 'kkkk', 'kFFk', 'kFEk', '.ff.']), 1: (7, 8, ['..22...2.', '22.....22', '.........', 'kkkk..kkk', 'kFFk..kFk', 'kFEk..kEk', '.ff....f.']), 2: (7, 16, ['.22', '2..', '...', 'kkk', 'kFF', 'kFE', '.f.'])},
}
MOUTHS = {
    'hum': {0: (17, 10, ['lkl', '.g.']), 1: (17, 13, ['lkl', '.g.']), 2: (17, 18, ['kl.', 'g..'])},
    'sing': {0: (16, 9, ['.lll.', 'lkkkl', 'lkVkl', '.lll.']), 1: (16, 12, ['.lll.', 'lkkkl', 'lkVkl', '.lll.']), 2: (16, 17, ['.ll', 'lkk', 'lkV', '.ll'])},
    'loud': {0: (15, 9, ['.lll.', 'lkkkl', 'lkTkl', 'lkVkl', '.lll.']), 1: (15, 12, ['.lll.', 'lkkkl', 'lkTkl', 'lkVkl', '.lll.']), 2: (15, 17, ['.ll', 'lkk', 'lkT', 'lkV', '.ll'])},
    'gasp': {0: (16, 10, ['.l.', 'lkl', '.l.']), 1: (16, 13, ['.l.', 'lkl', '.l.']), 2: (16, 18, ['.l', 'lk', '.l'])},
    'grit': {0: (17, 9, ['kkkkk', '.l.l.']), 1: (17, 12, ['kkkkk', '.l.l.']), 2: (17, 17, ['kkk', '.l.'])},
    'smile': {0: (16, 9, ['k...k', '.lkl.']), 1: (16, 12, ['k...k', '.lkl.']), 2: (16, 17, ['..k', 'kl.'])},
}
SKIN = set('fghij')


def _faced(k, pose):
    """The rows of her face with this look: only what is face."""
    rows = [[c if c in SKIN else '.' for c in r] for r in HEADS[k]]
    rows[5] = ['.'] * 23                                                        # (the pearl belongs to her hair)
    for table, which in ((EYES, pose.eye), (MOUTHS, pose.mouth)):
        y, x, put = table[which][k]
        for sides in ((0, 1) if k == 0 and table is EYES else (0,)):
            for j, row in enumerate(put):
                for i, c in enumerate(row):
                    at = x + i if not sides else 22 - x - i
                    if c != '.' and 0 <= at < 23:
                        rows[y + j][at] = c
    return [''.join(r) for r in rows]


def _hooded(k):
    """And the rows of her hair, closed where the face lies over it."""
    out = []
    for j, r in enumerate(HEADS[k]):
        inside = [i for i, c in enumerate(r) if c in SKIN and not (c == 'j' and j == 5)]
        out.append(''.join(('3' if j < 11 else '1') if i in inside and j < 17 else '.' if i in inside else c for i, c in enumerate(r)))
    return out


def _stamp(p, rows, x, z, lean, flip):
    """The rows, her head tilted by a pixel or two: the upper ones go that way, the lower ones the other."""
    for j, row in enumerate(rows):
        dx = near(lean * (UP - 1 - j) / 10)
        row = row[::-1] if flip else row
        p.stamp([row], x - LEFT + dx, z + UP - j)
    return p


def head(cv, v, pose, turn):
    """-> [her hair on her head, her ears, her face]: turn: which eighth of a turn from us she looks (pip.drawing.faces)."""
    h = pose.head()
    x, z = v.at(*h.o)
    sx, sz = spot(v, pose.at)
    x, z = near(x + sx), near(z + sz)
    k, flip = abs(turn), turn < 0
    lean = clamp(pose.cock / 9, -2, 2) * (1 if abs(turn) < 2 else -1 if abs(turn) == 4 else 0) * -1
    cap = _stamp(Part(cv, 'head', edge='O'), _hooded(k), x, z, lean, flip)
    ears = Part(cv, 'ears', edge='O')
    for a, b, rows in EARS[k]:
        for mirrored in ((False, True) if k in (0, 4) else (flip,)):
            wide = len(rows[0])
            put = [r[::-1] for r in rows] if mirrored else rows
            ears.stamp(put, x + (-a - wide + 1 if mirrored else a) + near(lean * b / 10), z + b)
    if k > 2:
        if k == 3:
            cheek = [''.join(c if c in SKIN else '.' for c in r) for r in HEADS[3]]
            _stamp(cap, cheek, x, z, lean, flip)
        return [cap, ears]
    up = clamp(near(-pose.nod / 9), -2, 2)
    face = Part(cv, 'face', crease=False)
    if up > 0:                                                                  # her chin is up: what lies under it shows
        under = _faced(k, pose)
        _stamp(face, [''.join('g' if c in SKIN and j > 16 else '.' for c in r) for j, r in enumerate(under)], x, z, lean, flip)
    _stamp(face, _faced(k, pose), x, z + up, lean, flip)
    return [cap, ears, face]
