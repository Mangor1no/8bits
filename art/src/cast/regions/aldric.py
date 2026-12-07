"""Aldric, as a walking sprite: young (Arc 6 memories, about 30) and old (Mae's memories and
the freed soul at the end of Arc 9). Same skeleton as npc.py (64 x 56, anchor (32, 46); idle 10,
walk 8, talk 6 in 4 directions). Both read as the same man: big frame, strong jaw, a straight
nose, Lio's blue eyes. The statue is a set piece, not a sprite.
"""
from hero import figure
from hero.figure import _grid, GX, GY
from cast.companions import _sym
from cast import npc
from cast.npc import _char, _with_mouth, side_head, back_head, EYES
from cast.regions.mossback import walking_stick

EYE_BLUE = '#3E7AC8'


def _check(rows, w=12):
    for r in rows:
        assert len(r) == w, (len(r), r)
    return rows


# ---------------------------------------------------------------------------
# Props
# ---------------------------------------------------------------------------
def greatsword(ch, c, view, ox, oy, p):
    """Kara's huge greatsword on his back: a long steel blade, a brass guard, a wrapped grip."""
    S, s, G, L = '#C8D0DA', '#8C95A3', '#E8B04B', '#5A3A24'
    if view == 'up':
        # a straight 45-degree line across his back: the hilt over his right shoulder beside his
        # head, the tip at his left hip. It stops above the knee row, where taller characters are
        # stretched (a line crossing it would kink), even when he bobs.
        bx, by = ox + 16, oy + 16
        cells = {}
        for k in range(9):                       # the tip and its outline stay above the knee
            cells[(bx - k, by + k)] = S
            cells[(bx - k + 1, by + k)] = s
        c.part(cells)                            # the hilt is drawn over his hair: sword_hilt()
    elif view == 'side':
        # the same sword seen from the side: slung at a slant behind his back, the tip toward the
        # back of his legs (the hilt is drawn over his hair: sword_hilt())
        cells = {}
        for k in range(8):                       # the tip and its outline stay above the knee
            x, y = ox + 6 - (k + 1) // 2, oy + 17 + k
            cells[(x, y)] = S
            cells[(x + 1, y)] = s
        c.part(cells)
    else:
        c.part({(ox + 21, oy + 10): G, (ox + 21, oy + 11): L, (ox + 21, oy + 12): L, (ox + 21, oy + 13): L,
                (ox + 20, oy + 14): G, (ox + 21, oy + 14): G, (ox + 22, oy + 14): G})


def sword_hilt(ch, c, hand, d, n):
    """Flick on his shoulder (every view), and from behind and the side the greatsword's hilt sits over his hair at the right shoulder (the weapon is
    drawn after the head in the back view; the blade itself is the back item)."""
    view = getattr(ch, 'view', None)
    G, L = '#E8B04B', '#5A3A24'
    bob = ch.pose.bob or 0
    draw_flick(c, 'right' if view in ('left', 'right') else view, bob, ch.pose.wave or 0)
    if view == 'up':
        bx, by = GX + 16, GY + 16 + bob
        cells = {(bx + 1 + k, by - 1 + k): G for k in (-2, -1, 0, 1, 2)}    # the guard, across the blade
        cells.update({(bx + 2, by - 2): L, (bx + 3, by - 3): L, (bx + 4, by - 4): G})
        c.part(cells)
    elif view in ('left', 'right'):
        ox, oy = GX + (ch.pose.lean or 0), GY + bob
        cells = {(ox + 5, oy + 16): G, (ox + 6, oy + 16): G, (ox + 7, oy + 16): G}   # the guard
        cells.update({(ox + 6, oy + 15): L, (ox + 7, oy + 14): L, (ox + 7, oy + 13): G})
        c.part(cells)


def keeper_lantern(ch, c, view, ox, oy, p):
    """The iron lantern on his hip."""
    lamp = [".kk.", "kYYk", "yYYy", "kkkk"]
    lp = {'k': '#3A3440', 'Y': '#FFE08A', 'y': '#E8B04B'}
    if view == 'down':
        c.part(_grid(lamp, lp, ox + 17, oy + 23))
    elif view == 'side':
        c.part(_grid(lamp, lp, ox + 11, oy + 23))


def draw_flick(c, view, bob, i):
    """Flick riding on Aldric's shoulder: a little teardrop flame (the same shape and colours as
    Flick's own sprite, smaller), with eyes; it sways and flickers. Drawn after the head."""
    from cast import beasts
    from cast.beasts import FLICK as FC
    sway = [0, 1, 1, 0, -1, -1][i % 6]
    # on his right shoulder, the one without the sword hilt (the front canvas is mirrored)
    cx, cy, look = {'down': (GX + 21.5, GY + 15.5, 0), 'right': (GX + 9.5, GY + 15.5, 1),
                    'up': (GX + 3.5, GY + 14.5, None)}[view]
    cy += bob
    cells = beasts._flame(cx, cy, 3.2, 7, sway, i * 1.3)
    c.part(cells)
    if look is None:                             # from behind: no face
        return
    ey = int(cy) - 1
    xs = (int(cx) - 2, int(cx) + 1) if look == 0 else (int(cx), int(cx) + 2)
    face = {}
    for x in xs:
        face[(x, ey)] = FC['d']
        face[(x, ey + 1)] = FC['d']
    face[(xs[0], ey)] = FC['W']
    c.raw(face)


# ---------------------------------------------------------------------------
# Young Aldric
# ---------------------------------------------------------------------------
def _young():
    """Tall and broad: chestnut hair swept back and tied, a short beard, a big grin, Lio's blue
    eyes. The burgundy Keeper's coat with gold trim, a heavy belt, one dented pauldron, Kara's
    greatsword on his back, the lantern on his hip, Flick on his shoulder."""
    front = _sym(_check([
        "............",   # 0
        "........oooo",   # 1
        "......oohHhh",   # 2  chestnut hair, swept back
        ".....ohHhhHh",   # 3
        "....ohHhhhhH",   # 4
        "...ohHhhhhhh",   # 5
        "...ohhhhhjss",   # 6
        "...ohhjsssss",   # 7
        "..okhsbbbsss",   # 8  strong brows
        "..okhsssssss",   # 9
        "..okhslllsss",   # 10
        "..okhsWEdsss",   # 11 Lio's blue eyes
        "..okhsxssssn",   # 12 a straight nose
        "...oZsssmWWW",   # 13 a big grin
        "...oZZssssmm",   # 14
        "....oZZZZZZZ",   # 15 short beard
        ".....ooooooo",   # 16
    ]))
    pal = dict(EYES)
    pal.update({'s': '#E8B08A', 'k': '#C88A66', 'x': '#E8907A', 'n': '#C88A66', 'H': '#8A5E3A',
                'h': '#6E4C30', 'j': '#4A3020', 'b': '#4A3020', 'Z': '#6E4C30', 'z': '#4A3020',
                'E': EYE_BLUE, 'e': EYE_BLUE, 'm': '#6A2E2A', 'W': '#FFFFFF', 'w': '#FFFFFF',
                # the Keeper's coat
                'C': '#7A2222', 'c': '#5C1A1A', 'Y': '#E8B04B', 'S': '#E8DCC0', 'L': '#5A3A24',
                'B': '#C8A050', 'P': '#9AA4B0', 'p': '#6E7686'})
    side = side_head([(0, 10, "hj"), (0, 11, "hHj"), (0, 12, "Hhj"), (1, 13, "hj"), (13, 12, "W"),
                      (14, 12, "m"), (8, 13, "ZZZZZ"), (9, 14, "ZZZ")], extra=4)
    back = back_head([(6, 13, "hHhj"), (7, 14, "Hh"), (7, 15, "hj"), (7, 12, "LL")])
    slots = dict(A='#7A2222', a='#5C1A1A', g='#E8B08A', P='#3E3440', p='#2A2430', B='#5A3A24', N='#3A2618')
    torso_front = [
        "PpPCCSSCCcCC",     # a dented pauldron on one shoulder
        "PPpCYSSYCCcC",     # the coat open over a cream shirt, gold trim
        "CCCCYSSYCCCC",
        "CcCCYSSYCCcC",
        "CCCCYSSYCCCC",
        "CcCCYSSYCCcC",
        "LLLLLBBLLLLL",     # heavy belt
        "CCCCYCCYCCCC",
        "CcCCYCCYCCcC",
        ".CCY....YCC.",
    ]
    torso_side = [
        "..PpPPC.....",
        ".CPPpCCCS...",
        "CCCCCCCYSS..",
        "CcCCCCCYSS..",
        "CCCCCCCYSS..",
        "CcCCCCCYSS..",
        "LLLLLLLLLB..",
        "CCCCCCCCYC..",
        ".CcCCCCCYC..",
        "..CCCC......",
    ]
    torso_back = [
        "CCCCCCCcPpPP",
        "CcCCCCCCPPpC",
        "CCCCCCCCCCCC",
        "CCCcCCCCcCCC",
        "CCCCCYYCCCCC",
        "CcCCCCCCCCcC",
        "LLLLLLLLLLLL",
        "CCCCCYCCCCCC",
        "CcCCCYCCCCcC",
        ".CC......CC.",
    ]
    ch = _char('Young Aldric', pal, slots, (front, side, back), (torso_front, torso_side, torso_back),
               weapon=sword_hilt, back_item=greatsword, extras=keeper_lantern, height=3, boots=4,
               torso_dx=1)
    return _with_mouth(ch, [(9, 13, "mWWWWm"), (10, 14, "mmmm")], [(14, 12, "l")])


# ---------------------------------------------------------------------------
# Old Aldric
# ---------------------------------------------------------------------------
def _old():
    """An old man in a plain brown coat, a white beard, the warm face under the statue's
    idealised one; the same blue eyes. A walking stick."""
    front = _sym(_check([
        "............",   # 0
        "........oooo",   # 1
        "......oohHss",   # 2  thin white hair, combed back
        ".....ohHhsss",   # 3
        "....ohHhssss",   # 4
        "...ohHhsssss",   # 5
        "...ohHssxsss",   # 6  forehead line
        "...ohHssssss",   # 7
        "...ohHsbbbss",   # 8  white brows
        "..okhHssssss",   # 9
        "..okhHxlllss",   # 10 smile lines
        "..okhHsWEdss",   # 11 the same blue eyes
        "..okhHxssssn",   # 12
        "...oGGsGGGGG",   # 13 white moustache
        "...oGgGGmmmm",   # 14 a warm smile
        "....oGGgGGgG",   # 15
        ".....oGgGGGG",   # 16
        "......oGgGGg",   # 17
        "........oooo",   # 18
    ]))
    pal = dict(EYES)
    pal.update({'s': '#E0A882', 'k': '#C08664', 'x': '#C89070', 'n': '#C08664', 'H': '#F0F0EC',
                'h': '#C8C8C4', 'j': '#9A9A96', 'b': '#F4F4F0', 'G': '#F0F0EC', 'g': '#C8C8C4',
                'E': EYE_BLUE, 'e': EYE_BLUE, 'm': '#8A4A40',
                # plain brown coat
                'T': '#7A5A3E', 't': '#5E442E', 'u': '#42301E', 'B': '#C8B080', 'S': '#D8CCB4'})
    side = side_head([(9, 11, "GGGGGG"), (8, 12, "GGgGGGG"), (8, 13, "GgGGGG"), (9, 14, "GGgG"),
                      (10, 15, "Gg"), (14, 12, "m"), (10, 7, "bbb")], remap=(0, 5, npc.BALD), extra=4)
    back = back_head([(0, 12, "G"), (15, 12, "G")], remap=(0, 3, npc.BALD))
    slots = dict(A='#7A5A3E', a='#5E442E', g='#E0A882', P='#4A4038', p='#332C26', B='#4A3222', N='#2E1E14')
    torso_front = [
        ".tTTTTTTTTt.",
        "TTtTSSSStTTT",     # a plain coat over a cream shirt
        "TTTTtSStTTTT",
        "TTtTTBTTTtTT",
        "TTTTTTTTTTTT",
        "TTtTTBTTTtTT",
        "uuuuuuuuuuuu",
        "TTTTTBTTTTTT",
        "TTtTTTTTTtTT",
        ".TT......TT.",
    ]
    torso_side = [
        "..tTTTT.....",
        ".TTTTTTTS...",
        "TTTTTTTTSS..",
        "TTtTTTTTBT..",
        "TTTTTTTTTT..",
        "TTtTTTTTBT..",
        "uuuuuuuuuu..",
        "TTTTTTTTBT..",
        ".TtTTTTTTT..",
        "..TTTT......",
    ]
    torso_back = [
        ".tTTTTTTTTt.",
        "TTtTTTTTTtTT",
        "TTTTTTTTTTTT",
        "TTTtTTTTtTTT",
        "TTTTTttTTTTT",
        "TTtTTTTTTtTT",
        "uuuuuuuuuuuu",
        "TTTTTtTTTTTT",
        "TTtTTtTTTtTT",
        ".TT......TT.",
    ]
    ch = _char('Old Aldric', pal, slots, (front, side, back), (torso_front, torso_side, torso_back),
               weapon=walking_stick, height=1, boots=4, torso_dx=1)
    return _with_mouth(ch, [(10, 14, "mmmm"), (11, 15, "mm")], [(14, 13, "m")])


YOUNG = _young()
OLD = _old()
PEOPLE = [YOUNG, OLD]
RIDERS = []
