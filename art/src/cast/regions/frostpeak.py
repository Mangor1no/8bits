"""Frostpeak: the orc clans. Elder Varka, the young runner (Arc 6 memory), an orc villager and
an orc child, on the same skeleton as npc.py (64 x 56, anchor (32, 46); idle 10, walk 8, talk 6
in 4 directions). The old runner watches from a sled: a beasts.Rider like Sal's barrel.

Shared wardrobe: fur, quilted leather, frost-iron, bone. Skins run grey-green.
"""
from hero import figure
from hero.figure import _grid, _limb, Canvas
from cast.companions import _sym, _edit
from cast import npc
from cast import beasts
from cast.npc import _char, _with_mouth, side_head, back_head, skirt, empty_hand, _out, _upright, pole, BALD, EYES
from cast.beasts import Beast, Rider, AX, AY

FROST = ['#E8FAFF', '#A8E0F4', '#7FC8E8', '#4B8AB8']          # ice and the blue flame
BONE = '#D8C8A0'


def _stripes(rows, y0=0, y1=99):
    """Many thin braids: hair pixels striped by column instead of a checker."""
    out = []
    for y, r in enumerate(rows):
        if y0 <= y < y1:
            r = ''.join(('H' if x % 2 == 0 else 'h') if ch in 'Hh' else ch for x, ch in enumerate(r))
        out.append(r)
    return out


def _check(rows, w=12):
    for r in rows:
        assert len(r) == w, (len(r), r)
    return rows


# ---------------------------------------------------------------------------
# Props
# ---------------------------------------------------------------------------
@pole(14)
def brazier_staff(ch, c, hand, d, n):
    """Varka's staff: pale driftwood, bone rings, an iron bowl with a little blue flame."""
    hand = (hand[0] + _out(ch), hand[1])
    cells = _upright(hand, 6, 14, '#C8B898', '#8A7A5E')
    hx, ty = hand[0], hand[1] - 14
    cells[(hx, ty + 4)] = BONE
    cells[(hx, ty + 6)] = BONE
    for dx in range(-2, 3):
        cells[(hx + dx, ty)] = '#5A6270'
    for dx in range(-1, 2):
        cells[(hx + dx, ty + 1)] = '#3A4048'
    c.part(cells)
    f = (ch.pose.wave or 0) % 3
    flame = [[".a.", "aba", "bcb"], ["a..", ".ab", "bcb"], ["..a", "ba.", "bcb"]][f]
    c.raw(_grid(flame, {'a': FROST[1], 'b': FROST[2], 'c': FROST[0]}, hx - 1, ty - 3))


@pole(14)
def frost_spear(ch, c, hand, d, n):
    """The young runner's spear: ash shaft, a frost-iron leaf blade, a white fur tuft."""
    hand = (hand[0] + _out(ch), hand[1])
    cells = _upright(hand, 6, 14, '#8E6440', '#5A3A24')
    hx, ty = hand[0], hand[1] - 14
    for k, w in enumerate((0, 1, 1, 1, 0)):
        for dx in range(-w, w + 1):
            cells[(hx + dx, ty - k - 1)] = '#DFF2FA' if dx <= 0 else '#7FA8C8'
    cells[(hx, ty - 6)] = '#DFF2FA'
    cells[(hx, ty)] = '#5A6270'
    c.part(cells)
    sway = (ch.pose.wave or 0) % 2
    c.part({(hx - 1, ty + 1): '#F4F6FA', (hx - 1, ty + 2): '#C8CED8', (hx - 1 - sway, ty + 3): '#F4F6FA'})


@pole(12)
def fishing_rod(ch, c, hand, d, n):
    """An ice-fishing rod, a line and a silver fish that swings."""
    hand = (hand[0] + _out(ch), hand[1])
    cells = _upright(hand, 4, 12, '#A07850', '#6E4C30')
    hx, ty = hand[0], hand[1] - 12
    cells[(hx + 1, ty - 1)] = '#6E4C30'
    cells[(hx + 2, ty - 1)] = '#6E4C30'
    c.part(cells)
    sw = (ch.pose.wave or 0) % 2
    line = {(hx + 3, ty - 1 + k): '#E6E8EC' for k in range(5)}
    c.raw(line)
    c.part(_grid([".f.", "FfF", "FWf", ".F.", "f.f"], {'F': '#B8C8D8', 'f': '#7A90A8', 'W': '#2B2230'},
                 hx + 2 + sw, ty + 4))


def snowball(ch, c, hand, d, n):
    """The orc child's snowball (never thrown)."""
    hx, hy = hand
    c.part({(hx, hy): '#FFFFFF', (hx + 1, hy): '#E6EEF4', (hx, hy + 1): '#E6EEF4', (hx + 1, hy + 1): '#B8C8D8'})


def message_tube(ch, c, view, ox, oy, p):
    """The runner's leather message tube, slung across the back, brass caps."""
    L, l, B = '#8A5A34', '#5E3C24', '#E8B04B'
    if view == 'side':
        cells = {}
        for k in range(10):
            x, y = ox + 3 + k // 3, oy + 13 + k
            cells[(x, y)] = L
            cells[(x + 1, y)] = l
        for x, y in ((ox + 3, oy + 12), (ox + 4, oy + 12), (ox + 6, oy + 23), (ox + 7, oy + 23)):
            cells[(x, y)] = B
        c.part(cells)
    elif view == 'up':
        cells = {}
        for k in range(11):
            x, y = ox + 16 - k, oy + 14 + k
            cells[(x, y)] = L
            cells[(x + 1, y)] = l
            cells[(x - 1, y)] = L
        for k in (0, 10):
            x, y = ox + 16 - k, oy + 14 + k
            for dx in (-1, 0, 1):
                cells[(x + dx, y)] = B
        c.part(cells)
    else:
        c.part({(ox + 17, oy + 13): B, (ox + 18, oy + 13): B, (ox + 17, oy + 14): L, (ox + 18, oy + 14): l,
                (ox + 16, oy + 15): L, (ox + 17, oy + 15): l})


def firewood(ch, c, view, ox, oy, p):
    """A bundle of firewood tied on the back."""
    P = {'W': '#A07850', 'w': '#6E4C30', 'E': '#D8B888', 'r': '#C8B080'}
    if view == 'side':
        c.part(_grid(["EwE..", "WWwW.", "rrrr.", "WwWW.", "wWWw."], P, ox + 3, oy + 16))
    elif view == 'up':
        c.part(_grid(["EwEEwEEw", "WWwWWwWW", "rrrrrrrr", "WwWWwWWw", "wWWwWWwW", "rrrrrrrr",
                      "WWwWWwWW"], P, ox + 8, oy + 15))
    else:
        c.part(_grid(["Ew..........wE"], P, ox + 5, oy + 16))


# ---------------------------------------------------------------------------
# Elder Varka
# ---------------------------------------------------------------------------
def _varka():
    """Old orc woman, stooped but broad, deep grey-green skin, long white hair in many thin braids
    with carved bone beads, small worn tusks, faded blue paint lines on her chin. Many-layered
    furs, a staff with a blue-flame brazier."""
    front = _sym(_stripes(_check([
        "........oooo",   # 0
        "......oohHhH",   # 1  white hair in many thin braids
        ".....ohHhHhH",   # 2
        "....ohHhHhHh",   # 3
        "...ohHhHhHhH",   # 4
        "...ohHhHhHss",   # 5  a high forehead
        "..ohHhHsssss",   # 6
        "..ohHhssxxss",   # 7  forehead lines
        "..ohHhsbbbss",   # 8  white brows
        "..ohHhssssss",   # 9
        "..ohHhsLLLss",   # 10 heavy lids
        "..ohHhsWEdss",   # 11 pale eyes
        "..ohHhxssnss",   # 12
        "..ohHhokswsm",   # 13 small worn tusks beside a small mouth
        "..oHhHokPkPk",   # 14 faded blue lines on the chin
        "..ohHhhooooo",   # 15
        "..oHrHho....",   # 16 braids with bone beads over the shoulders
        "..ohHhHo....",   # 17
        "..oHhrHo....",   # 18
        "...ohHro....",   # 19
        "....oHho....",   # 20
        ".....oo.....",   # 21
    ])))
    pal = dict(EYES)
    pal.update({'s': '#66735E', 'k': '#4E5A48', 'x': '#56624E', 'n': '#3E4838', 'H': '#E6E8EC',
                'h': '#B8BEC8', 'j': '#8E95A2', 'r': BONE, 'b': '#E6E8EC', 'L': '#4E5A48',
                'W': '#E8F0E0', 'E': '#7FA8C8', 'd': '#2B2230', 'e': '#7FA8C8', 'w': '#F0EAD8',
                'm': '#2E3428', 'P': '#7A9AC0',
                # many-layered furs
                'F': '#9A7048', 'f': '#7A5436', 'u': '#5A3C28', 'G': '#E6E8EC', 'g': '#B8BCC6',
                'B': '#4B6A94'})
    side = figure._female_head(figure.HEAD_SIDE, [(0, 12, "hHh"), (0, 13, "Hrh"), (0, 14, "hHj"), (0, 15, "Hhj"),
                                            (0, 16, "rHj"), (1, 17, "hj")])
    side = figure._edit_rows(side, [(9, 9, "LLL"), (11, 9, "LLL"), (13, 12, "w"), (10, 13, "PkP"),
                                 (5, 4, "h"), (7, 5, "H"), (3, 6, "H"), (6, 7, "H")])
    back = figure._female_head(figure.HEAD_BACK, [(1, 12, "hHhHhHhHhHhHhH"), (2, 13, "HhHrHhHhHrHh"),
                                            (2, 14, "hHhHhHhHhHhH"), (2, 15, "HrHhHhHhHhrH"),
                                            (3, 16, "hHhHhrhHhH"), (3, 17, "H.H.H.H.H."),
                                            (3, 18, "r...r...r.")])
    back = _stripes(back, 2, 99)
    slots = dict(A='#9A7048', a='#7A5436', g='#66735E', P='#5A3C28', p='#3E2A1C', B='#B8BCC6', N='#8E95A2')
    torso_front = [
        "GgGGgGGgGG",     # white fur collar
        "gGGgGGgGGg",
        "FFfGgGgfFF",
        "FfFFfFFfFf",     # layered furs, tufted
        "fFFfFFfFFf",
        "GgGgGgGgGg",     # a second layer, white-tipped
        "FFfFBBFfFF",     # a blue cord
        "FfFFfFFfFf",
        "fFFfFFfFFf",
        ".FF....FF.",
    ]
    torso_side = [
        "GgGGgGG...",
        "gGGgGGgGG.",
        "FFfGgGgfFF",
        "FfFFfFFfFF",
        "fFFfFFfFFf",
        "GgGgGgGgGg",
        "FFfFFFFBBF",
        "FfFFfFFfFF",
        ".fFFfFFfF.",
        "..FFFF....",
    ]
    torso_back = [
        "GgGGgGGgGG",
        "FFfFFfFFfF",
        "FfFFfFFfFF",
        "fFFfFFfFFf",
        "FFfFFfFFfF",
        "GgGgGgGgGg",
        "FFfFBBFfFF",
        "FfFFfFFfFf",
        "fFFfFFfFFf",
        ".FF....FF.",
    ]
    ch = _char('Elder Varka', pal, slots, (front, side, back), (torso_front, torso_side, torso_back),
               weapon=brazier_staff, height=-1, boots=3, torso_dx=1,
               extras=skirt(('#9A7048', '#7A5436', '#E6E8EC'), x0=6, x1=17))
    return _with_mouth(ch, [(10, 13, "mmmm"), (11, 14, "mm")], [(13, 12, "m")])


# ---------------------------------------------------------------------------
# The young runner (Arc 6, in memory)
# ---------------------------------------------------------------------------
def _young_runner():
    """Lean young orc in a runner's light leather and a fur-rimmed hood, the message tube on his
    back, a frost-iron spear."""
    front = _sym(_check([
        "............",   # 0
        "........oooo",   # 1  leather hood
        "......ooCCCC",   # 2
        ".....oCCcCCC",   # 3
        "....oCcCCCCC",   # 4
        "...oCcCCCCCC",   # 5
        "...oCcFFfFFf",   # 6  white fur rim
        "..oCcFfhhhhh",   # 7  black fringe
        "..oCcFhsssss",   # 8
        "..oCcFsbbbss",   # 9  level brows
        "..oCcFssssss",   # 10
        "..oCcFsWEdss",   # 11 pale gold eyes
        "..oCcFsssnss",   # 12
        "..oCcFokswmm",   # 13 tusks
        "..oCcFFokkkk",   # 14
        "...oCcFooooo",   # 15
        "...oCcFo....",   # 16 the hood falls onto his shoulders
        "....ooo.....",   # 17
    ]))
    pal = dict(EYES)
    pal.update({'s': '#7E9468', 'k': '#5E7250', 'x': '#6E8460', 'n': '#4E6040', 'C': '#8A5A34',
                'c': '#6A4228', 'F': '#F4F6FA', 'f': '#C8CED8', 'h': '#1E1E26', 'H': '#2E3040',
                'j': '#14141A', 'b': '#1E1E26', 'W': '#FFF4C8', 'E': '#E0B040', 'd': '#5A4018',
                'e': '#E0B040', 'w': '#F0EAD8', 'm': '#3A3028',
                # runner's light leather, a blue sash
                'T': '#A0704A', 't': '#7A5436', 'u': '#5A3C28', 'S': '#3A6EA8', 'K': '#C8CED8'})
    hood = {'H': 'C', 'h': 'C', 'j': 'c'}
    side = side_head([(12, 4, "FF"), (11, 5, "Ff"), (10, 6, "Ffh"), (9, 7, "Fh"), (8, 8, "F"), (8, 9, "F"),
                      (8, 10, "F"), (7, 11, "Fs"), (7, 12, "F"), (13, 12, "w"), (0, 13, "CCCc"),
                      (1, 14, "CCc"), (12, 6, "hh"), (11, 7, "hhh")], remap=(0, 14, hood))
    back = back_head([(2, 13, "cCCCCCCCCCCc"), (3, 14, "cCCCCCCCCc"), (5, 15, "cccccc")],
                     remap=(0, 14, hood))
    slots = dict(A='#A0704A', a='#7A5436', g='#7E9468', P='#5A3C28', p='#3E2A1C', B='#C8CED8', N='#8E95A2')
    torso_front = [
        ".TTTTTTTT.",
        "TTtTTTTtTT",
        "TSSTTTTTtT",     # the tube's strap across the chest
        "TTSSTTTTTT",
        "TtTSSTTTtT",
        "TTTTSSTTTT",
        "uuuuuKuuuu",     # belt, a frost-iron buckle
        "TTtTTTTtTT",
        "TTTTTTTTTT",
        ".TT....TT.",
    ]
    torso_side = [
        "..TTTTT...",
        ".TTTTTTTT.",
        "TTTSTTTTTT",
        "TTTTSTTTTT",
        "TtTTTSTTTT",
        "TTTTTTSTTT",
        "uuuuuuuuKu",
        "TTTTTTTTTT",
        ".TTTTTTTT.",
        "..TTTT....",
    ]
    torso_back = [
        ".TTTTTTTT.",
        "TTtTTTTtTT",
        "TTTTTTTTTT",
        "TtTTTTTTtT",
        "TTTTTTTTTT",
        "TTTTTTTTTT",
        "uuuuuuuuuu",
        "TTtTTTTtTT",
        "TTTTTTTTTT",
        ".TT....TT.",
    ]
    ch = _char('Young Runner', pal, slots, (front, side, back), (torso_front, torso_side, torso_back),
               weapon=frost_spear, back_item=message_tube, height=1, boots=4)
    return _with_mouth(ch, [(10, 13, "mmmm"), (10, 14, "mmmm")], [(14, 12, "l")])


# ---------------------------------------------------------------------------
# Orc villager
# ---------------------------------------------------------------------------
def _villager():
    """Broad orc ice-fisher: shaved sides and a black topknot tied with a bone ring, pointed ears,
    big tusks, a quilted leather coat with a grey fur mantle, firewood on his back."""
    front = _sym(_check([
        "..........oo",   # 0  topknot
        ".........ohH",   # 1
        ".........orr",   # 2  bone ring
        "......ooozhH",   # 3
        ".....ozzzzhH",   # 4  shaved sides
        "....ozzzzzhH",   # 5
        "...ozzzzzzhh",   # 6
        "...ozsssssss",   # 7
        "..okssssssss",   # 8
        "..oksbbbbsss",   # 9  heavy brows
        "..oksssbssss",   # 10
        "..okssWEdsss",   # 11
        "..okxsssswsn",   # 12 big tusks
        "..okksssswmm",   # 13
        "...okkssssss",   # 14
        "....okkkkkkk",   # 15
        ".....ooooooo",   # 16
    ]), [(0, 7, "o"), (0, 8, "ox"), (1, 9, "ox"), (1, 10, "o"),
         (23, 7, "o"), (22, 8, "xo"), (21, 9, "xo"), (22, 10, "o")])
    pal = dict(EYES)
    pal.update({'s': '#7A9070', 'k': '#5A6E52', 'x': '#4E6046', 'n': '#4E6046', 'z': '#5E6E58',
                'H': '#2E3040', 'h': '#1E1E26', 'j': '#14141A', 'r': BONE, 'b': '#1E1E26',
                'W': '#F0F0E0', 'E': '#8A5A2A', 'd': '#2B2230', 'e': '#8A5A2A', 'w': '#F0EAD8',
                'm': '#3A3028',
                # quilted leather coat, grey fur mantle, frost-iron buckle
                'T': '#6E5A44', 't': '#56462E', 'q': '#86705A', 'u': '#3A2E22', 'G': '#A8AEB8',
                'g': '#7E8592', 'I': '#C8E4F0', 'i': '#7FA8C8'})
    side = side_head([(5, 0, "hH"), (5, 1, "rr"), (13, 12, "w"), (13, 11, "w"), (6, 8, "xx"), (5, 9, "x"),
                      (6, 7, "o")], remap=(2, 14, {'H': 'z', 'h': 'z', 'j': 'x'}))
    back = back_head([(7, 0, "hH"), (7, 1, "rr"), (6, 2, "hHHh"), (6, 3, "hHHh"), (7, 4, "hh"),
                      (0, 8, "x"), (15, 8, "x")], remap=(1, 14, {'H': 'z', 'h': 'z', 'j': 'x'}))
    slots = dict(A='#6E5A44', a='#56462E', g='#7A9070', P='#4A3A2C', p='#33281E', B='#3A2E22', N='#22180F')
    torso_front = [
        "GgGGgGGgGG",     # grey fur mantle
        "gGGgGGgGGg",
        "TqTTqTTqTT",     # quilted leather
        "TTqTTqTTqT",
        "TqTTqTTqTT",
        "TTqTTqTTqT",
        "uuuuIiuuuu",
        "TqTTqTTqTT",
        "TTqTTqTTqT",
        ".TT....TT.",
    ]
    torso_side = [
        "GgGGgGG...",
        "gGGgGGgGG.",
        "TqTTqTTqTT",
        "TTqTTqTTqT",
        "TqTTqTTqTT",
        "TTqTTqTTqT",
        "uuuuuuuIiu",
        "TqTTqTTqTT",
        ".TqTTqTTq.",
        "..TTTT....",
    ]
    torso_back = [
        "GgGGgGGgGG",
        "gGGgGGgGGg",
        "GgGGgGGgGG",
        "TTqTTqTTqT",
        "TqTTqTTqTT",
        "TTqTTqTTqT",
        "uuuuuuuuuu",
        "TqTTqTTqTT",
        "TTqTTqTTqT",
        ".TT....TT.",
    ]
    ch = _char('Orc Villager', pal, slots, (front, side, back), (torso_front, torso_side, torso_back),
               weapon=fishing_rod, back_item=firewood, height=1, boots=4, torso_dx=1)
    return _with_mouth(ch, [(10, 13, "mmmm"), (10, 14, "mmmm")], [(14, 12, "l")])


# ---------------------------------------------------------------------------
# Orc child
# ---------------------------------------------------------------------------
def _child():
    """Round and shy: a white fur hood with little round ears, big eyes, rosy cheeks, red mittens,
    a snowball they never throw."""
    front = _sym(_check([
        "...ooo......",   # 0  round hood ears
        "..oFfFo.oooo",   # 1
        "..oFpFooFFFF",   # 2
        "...oFFFFFgFF",   # 3
        "...oFFgFFFFF",   # 4
        "..oFFFFFFFFF",   # 5
        "..oFFFgfffff",   # 6
        "..oFFfhhhhhh",   # 7  black fringe
        "..oFFfhhsshs",   # 8
        "..oFFfssssss",   # 9
        "..oFFfslllss",   # 10
        "..oFfsWWEdss",   # 11 big eyes
        "..oFfxsEEsss",   # 12 rosy cheeks
        "..oFfoxsswsm",   # 13 tiny tusks
        "...oFfokkkkk",   # 14
        "...oFFfooooo",   # 15
        "....oFFo....",   # 16
        ".....oo.....",   # 17
    ]))
    pal = dict(EYES)
    pal.update({'s': '#94AA78', 'k': '#728A5C', 'x': '#D88A7A', 'F': '#F4F6FA', 'f': '#C8CED8',
                'g': '#DDE2EA', 'p': '#E8B0B0', 'h': '#1E1E26', 'H': '#2E3040', 'j': '#14141A',
                'W': '#FFFFFF', 'E': '#5A3A2A', 'd': '#2B2230', 'e': '#5A3A2A', 'w': '#F0EAD8',
                'm': '#5A3A3A',
                # quilted tunic
                'T': '#C8783A', 't': '#A05A28', 'u': '#6E3E1C', 'q': '#E0985A'})
    fur = {'H': 'F', 'h': 'F', 'j': 'f'}
    side = side_head([(4, 0, "oo"), (3, 1, "oFpo"), (12, 4, "ff"), (11, 5, "ff"), (10, 6, "fhh"),
                      (9, 7, "fh"), (8, 8, "f"), (8, 9, "f"), (8, 10, "f"), (7, 11, "f"), (13, 11, "x"),
                      (13, 12, "w"), (0, 13, "FFFf"), (1, 14, "Ff")], remap=(0, 14, fur))
    back = back_head([(2, 0, "oo"), (12, 0, "oo"), (1, 1, "oFFo"), (11, 1, "oFFo"),
                      (2, 13, "fFFFFFFFFFFf"), (3, 14, "fFFFFFFFFf")], remap=(0, 14, fur))
    slots = dict(A='#C8783A', a='#A05A28', g='#C84A3A', P='#5A4A3E', p='#3E3228', B='#7A5436', N='#5A3C28')
    torso_front = [
        "FfFFfFFfFF",     # the hood's fur cape
        "TTqTTTTqTT",
        "TqTTTTTTqT",
        "TTTTqqTTTT",
        "TqTTTTTTqT",
        "TTTTqqTTTT",
        "uuuuuuuuuu",
        "TTqTTTTqTT",
        "TTTTTTTTTT",
        ".TT....TT.",
    ]
    torso_side = [
        "FfFFfF....",
        ".TTTTTTT..",
        "TTqTTTTTTT",
        "TTTTqTTTTT",
        "TqTTTTTqTT",
        "TTTTqTTTTT",
        "uuuuuuuuuu",
        "TTTTTTTTTT",
        ".TTTTTTTT.",
        "..TTTT....",
    ]
    torso_back = [
        "FfFFfFFfFF",
        "FFfFFFFfFF",
        "TTqTTTTqTT",
        "TqTTTTTTqT",
        "TTTTTTTTTT",
        "TqTTTTTTqT",
        "uuuuuuuuuu",
        "TTqTTTTqTT",
        "TTTTTTTTTT",
        ".TT....TT.",
    ]
    ch = _char('Orc Child', pal, slots, (front, side, back), (torso_front, torso_side, torso_back),
               weapon=snowball, height=-2, boots=3)
    return _with_mouth(ch, [(11, 13, "mm"), (11, 14, "mm")], [(14, 12, "l")])


# ---------------------------------------------------------------------------
# The old runner, in his sled
# ---------------------------------------------------------------------------
def _old_runner():
    """Thin, frost-pale grey skin, a long white beard with ice still in it, a heavy blanket round
    his shoulders, the old message tube on a cord round his neck (kept, empty)."""
    front = _sym(_check([
        "............",   # 0
        "........oooo",   # 1
        "......ooksss",   # 2  bald crown
        ".....oksssss",   # 3
        "....okssssxs",   # 4
        "....oHksssss",   # 5  thin white hair at the sides
        "...oHhssxxss",   # 6  forehead lines
        "...oHhssssss",   # 7
        "...oHhsbbbbs",   # 8  bushy white brows
        "...oHhssssss",   # 9
        "...oHhkLLLss",   # 10 tired lids
        "...oHhkWEdss",   # 11
        "...oHhksssns",   # 12 sunken cheeks
        "...oHGGgGGGG",   # 13 moustache
        "...oGgGGgGgm",   # 14
        "....oGgGGGgG",   # 15 a long white beard, ice still in it
        "....oGGgGGgG",   # 16
        ".....oGgGGGg",   # 17
        ".....oGGgGGG",   # 18
        "......oGgiGI",   # 19
        ".......oGgGG",   # 20
        "........oooo",   # 21
    ]))
    pal = dict(EYES)
    pal.update({'s': '#B4BCB0', 'k': '#929A8E', 'x': '#A0A89C', 'n': '#7E8678', 'H': '#E6E8EC',
                'h': '#B8BEC8', 'j': '#8E95A2', 'b': '#F4F6FA', 'L': '#8E9894', 'G': '#E6E8EC',
                'g': '#B8BEC8', 'i': '#BEE4F0', 'I': '#F0FCFF', 'W': '#E8F0E0', 'E': '#5A7A9A',
                'd': '#2B2230', 'e': '#5A7A9A', 'm': '#4A4A50',
                # heavy wool blanket (red, gold stripe), the message tube on a cord
                'R': '#8A3A34', 'r': '#6A2A28', 'Y': '#D8A040', 'c': '#5A3C28', 'T': '#8A5A34',
                'B': '#E8B04B'})
    side = side_head([(9, 12, "GgGGGGG"), (8, 13, "GGgGGGGG"), (8, 14, "GgGGgGG"), (9, 15, "GGGGgG"),
                      (9, 16, "gGGgG"), (10, 17, "GgiG"), (10, 18, "GgG"), (11, 19, "Gg"),
                      (11, 9, "LLL"), (10, 7, "bbbb")], remap=(0, 5, BALD), extra=8)
    back = back_head([(0, 14, "G"), (15, 14, "G")], remap=(0, 5, BALD))
    slots = dict(A='#8A3A34', a='#6A2A28', g='#AEB8B4', P='#5A4A3E', p='#3E3228', B='#5A3C28', N='#3A2618')
    torso_front = [
        "RrRRrRRrRR",     # the blanket round his shoulders
        "RRYRRRRYRR",
        "rRcRRRRcRr",     # the cord
        "RRRcRRcRRR",
        "RRRBTTBRRR",     # the message tube
        "RYRRRRRRYR",
        "RRRRRRRRRR",
        "rRRrRRrRRr",
        "RRRRRRRRRR",
        ".RR....RR.",
    ]
    torso_side = [
        "RrRRrRR...",
        "RRYRRRRRR.",
        "rRRRRRRcRR",
        "RRRRRRRcRR",
        "RRRRRRRBTR",
        "RYRRRRRRRR",
        "RRRRRRRRRR",
        "rRRrRRrRRr",
        ".RRRRRRRR.",
        "..RRRR....",
    ]
    torso_back = [
        "RrRRrRRrRR",
        "RRYRRRRYRR",
        "RRRRRRRRRR",
        "rRRRcRRRRr",
        "RRRRRRRRRR",
        "RYRRRRRRYR",
        "RRRRRRRRRR",
        "rRRrRRrRRr",
        "RRRRRRRRRR",
        ".RR....RR.",
    ]
    ch = _char('Old Runner', pal, slots, (front, side, back), (torso_front, torso_side, torso_back),
               weapon=empty_hand, boots=3)
    return _with_mouth(ch, [(10, 14, "mmmm"), (11, 15, "mm")], [(14, 13, "m")])


SLED = {'W': '#A88058', 'w': '#8A6440', 'D': '#5A3A24', 'I': '#B8C4D0', 'i': '#7E8A98',
        'R': '#8A3A34', 'r': '#6A2A28', 'Y': '#D8A040', 'F': '#E6E8EC', 'f': '#B8BCC6'}


def sled(view, action, i, top, bob):
    """A wooden sled with curled iron-shod runners, a slatted backrest, a fur over the side and
    the blanket over his knees."""
    back, front = Canvas(), Canvas()
    bot = AY - 1
    if view in ('down', 'up'):
        rest = {}
        for y in range(top - 6, top + 2):
            for x in range(AX - 9, AX + 9):
                rest[(x, y)] = SLED['D'] if y == top - 6 else (SLED['W'] if (x - AX) % 4 else SLED['w'])
        (back if view == 'down' else front).part(rest)
        body = {}
        for y in range(top + 1, bot - 1):
            k = y - top - 1
            for x in range(AX - 11, AX + 11):
                if k < 4:          # the blanket over his knees
                    body[(x, y)] = SLED['Y'] if k == 2 else (SLED['R'] if (x + k) % 5 else SLED['r'])
                else:
                    body[(x, y)] = SLED['w'] if k == 4 else SLED['W']
        front.part(body)
        for x in (AX - 11, AX + 10):           # the runners, curling up in front
            front.part({(x, y): SLED['I'] for y in range(bot - 3, bot + 1)} | {(x, bot - 4): SLED['i']})
        front.part({(x, bot): SLED['i'] for x in range(AX - 11, AX + 11)})
    else:
        # backrest behind him (left), body, runners curling up at the front (right)
        back.part({(x, y): (SLED['W'] if (y - top) % 3 else SLED['w'])
                   for x in range(AX - 12, AX - 9) for y in range(top - 6, bot - 2)})
        body = {}
        for y in range(top + 2, bot - 1):
            k = y - top - 2
            for x in range(AX - 12, AX + 10):
                body[(x, y)] = SLED['D'] if k == 0 else (SLED['W'] if k % 2 else SLED['w'])
        # the blanket over his knees, hanging over the side
        for y in range(top, top + 5):
            for x in range(AX - 4, AX + 8 - max(0, y - top - 2)):
                body[(x, y)] = SLED['Y'] if y == top + 2 else (SLED['R'] if (x + y) % 5 else SLED['r'])
        # a white fur thrown over the backrest
        for x in range(AX - 13, AX - 8):
            body[(x, top - 7)] = SLED['F']
            body[(x, top - 6)] = SLED['f'] if x % 2 else SLED['F']
        body[(AX - 13, top - 5)] = SLED['F']
        body[(AX - 13, top - 4)] = SLED['f']
        front.part(body)
        run = {(x, bot): SLED['I'] for x in range(AX - 14, AX + 12)}
        run |= {(x, bot - 1): SLED['i'] for x in range(AX - 12, AX + 10, 4)}
        run |= {(AX + 12, bot - 1): SLED['I'], (AX + 13, bot - 2): SLED['I'], (AX + 13, bot - 3): SLED['I'],
                (AX + 12, bot - 4): SLED['I']}
        front.part(run)
    return back.px, front.px


def _snow(view, action, i, top):
    """Snow kicked up behind the runners as the sled is pulled."""
    if action != 'walk':
        return {}
    k = i % 4
    return {(AX - 15 - k, AY - 1 - (k > 1)): '#FFFFFF', (AX - 13 - k // 2, AY - 2): '#E6EEF4'} if view == 'right' \
        else {(AX - 12 + 2 * k, AY + 1): '#FFFFFF', (AX + 10 - 2 * k, AY + 1): '#E6EEF4'}


def _sled_bounce(action, i):
    return 0                       # a sled glides


def _rider(name, char_fn, layers, extra=None, rx=14, bounce=None):
    b = Beast(name, None, [('idle', 10), ('walk', 8), ('talk', 6)])
    cache = {}

    def char():
        if 'c' not in cache:
            cache['c'] = char_fn()
        return cache['c']
    b.rider = Rider(char, layers, beasts.SAL_LIFT, beasts.SAL_CUT, rx=rx, extra=extra, bounce=bounce)
    return b


VARKA = _varka()
YOUNG_RUNNER = _young_runner()
VILLAGER = _villager()
CHILD = _child()
PEOPLE = [VARKA, YOUNG_RUNNER, VILLAGER, CHILD]
OLD_RUNNER = _rider('Old Runner', _old_runner, sled, extra=_snow, rx=15, bounce=_sled_bounce)
RIDERS = [OLD_RUNNER]
