"""The people of Wickhaven who have no part in the story: they fill its streets. Each is put together from the drawn parts of npc.py: a head of their own (two
new ones here, a short-haired and a long-haired one), somebody's cut of clothes, and colours that nobody else has."""
import copy

from cast import npc
from cast.companions import _edit, _sym
from hero import figure

FACE = [
    "........oooo",
    "......ooHHHh",
    ".....oHHhHHh",
    "....ohHhhhHh",
    "....ohhhhhhh",
    "...ohhHhhhhh",
    "...ohhhhhhss",
    "...ohhhsssss",
    "...ohhsbbsss",
    "...ohsssssss",
    "...ohslllsss",
    "..okhsWEdsss",
    "..okhssxssss",
    "...ohsssssmm",
    "....okssssxm",
    ".....okkkkkk",
    "......oooooo",
]
SHORT = (_sym(FACE), npc.side_head([(14, 11, "m")]), npc.back_head())
LONG = (_sym(FACE, [(2, y, "oHhh"[:4] if y % 2 else "ohHh") for y in range(12, 17)] + [(18, y, "hhHo" if y % 2 else "hHho") for y in range(12, 17)] + [(2, 17, ".ooo"), (18, 17, "ooo.")]),
        npc.side_head([(0, y, "HhHhj" if y % 2 else "hHhhj") for y in range(12, 17)] + [(14, 11, "m")]),
        npc.back_head([(2, y, "HhHhhhhHhhHj" if y % 2 else "hhHhhHhhhHhj") for y in range(12, 17)]))
BUN = (_edit(["." * 24] * 2 + SHORT[0], [(9, 0, ".oooo."), (8, 1, "ohHHho"), (8, 2, "ohhHho")])[:],
       SHORT[1], npc.back_head([(6, 4, "oooo"), (5, 5, "ohHho"), (5, 6, "ohhho"), (6, 7, "ooo")]))

# the town guard's hat of steel, with a broad brim (one knows them by it from afar): 1 to 3 from its light to its shade
HAT = (['........oooooooo........', '......oo11222222oo......', '.....o112222222223o.....', '....o11222222222223o....', '....o11222222222233o....', '..oo1122222222222233oo..', '.o11122222222222222333o.', '.o33333333333333333333o.'],
       ['.....12223........', '...112222233......', '..11222222233.....', '.1122222222333....', '.1122222222333....', '112222222222333...', '1222222222222333..', '3333333333333333..'],
       ['.....122223.......', '...1122222233.....', '..112222222233....', '.11222222222333...', '.11222222222333...', '1122222222222333..', '12222222222223333.', '33333333333333333.'])
STEEL = (('1', '#C8D0DA'), ('2', '#9AA4B0'), ('3', '#6E7686'))


def helm(head):
    return tuple(hat + rows[len(hat):] for hat, rows in zip(HAT, head))


HAIR = {'black': ('#5a4a5e', '#3e3244', '#2a2030'), 'brown': ('#9a6238', '#744526', '#4c2c1a'), 'red': ('#d0683a', '#a34a28', '#6e2e1a'), 'blond': ('#f0cf7a', '#d2a24c', '#9a7030'),
        'sand': ('#caa06a', '#a37c4a', '#6e5230'), 'grey': ('#c4cad4', '#9aa2b0', '#6e7686'), 'white': ('#f0f0f4', '#ccd0dc', '#98a0b4')}
SKINS = {'fair': ('#F0C8A4', '#D69E7C', '#F0A08C'), 'pale': ('#F8DCC0', '#DDB294', '#F4AC9C'), 'tan': ('#D89E70', '#B47850', '#D8805C'), 'dark': ('#9A6444', '#74462E', '#A85C40')}


def _dark(c, k):
    r, g, b = (int(c[i:i + 2], 16) for i in (1, 3, 5))
    return '#%02x%02x%02x' % (int(r * k), int(g * k), min(255, int(b * (k + 0.06))))


def person(name, cut, head, hair, skin, cloth, second='#efe2c4', legs='#5a4a44', height=0, hold=None, old=False, skirt=False, also=()):
    """`cut`: whose clothes; `cloth`: their colour; `second`: apron, shirt or collar."""
    s, k, x = SKINS[skin]
    H, h, j = HAIR[hair]
    ch = copy.copy(cut)
    ch.name, ch.height = name, height
    ch._offhand, ch.weapon = None, hold or npc.empty_hand
    pal = dict(cut.pal)
    for q in 'HhjbsxkEemnlWdR':
        pal[q] = {'H': H, 'h': h, 'j': j, 'b': j, 's': s, 'k': k, 'x': x if not old else k, 'E': '#4a6a5a', 'e': '#4a6a5a', 'm': '#a85048', 'n': k, 'l': '#2B2230', 'W': '#FFFFFF', 'd': '#2B2230', 'R': H}[q]
    pal.update({'T': cloth, 't': _dark(cloth, 0.78), 'u': _dark(cloth, 0.58), 'O': cloth, 'G': cloth, 'q': _dark(cloth, 0.66), 'K': second, 'A': second, 'a': _dark(second, 0.82), 'S': second, 'Z': _dark(second, 0.82), 'p': _dark(cloth, 0.86)})
    pal.update(dict(also))
    ch.pal = pal
    sleeve = second if cut is npc.JUNE else cloth
    ch.slots = {**cut.slots, 'A': sleeve, 'a': _dark(sleeve, 0.78), 'g': s, 'P': legs, 'p': _dark(legs, 0.76)}
    ch.fore = None
    ch.head_front, ch.head_side, ch.head_back = head
    ch.extras = npc.skirt((cloth, _dark(cloth, 0.78), _dark(cloth, 0.58))) if skirt else None
    if skirt:
        ch.slots.update(P=_dark(cloth, 0.78), p=_dark(cloth, 0.58))
    if len(head[0]) > 17:                                                       # (a bun stands over the head)
        ch.head_front = head[0][2:]
    t = copy.copy(ch)
    t.head_front = _edit(ch.head_front, [(10, 14, "oooo")])
    t.head_side = figure._edit_rows(ch.head_side, [(14, 12, "l")])
    ch.talking = t
    return ch


E, M, J, O, T, R, B = npc.ELISE, npc.MARLO, npc.JUNE, npc.HOLLIS, npc.TOM, npc.RUSK, npc.HOB
PEOPLE = [
    person('Nell', E, BUN, 'brown', 'fair', '#5f86b8', '#f2ead8', skirt=True),                       # washes for the whole street
    person('Dora', E, LONG, 'red', 'pale', '#7a9a4a', '#f4b0b8', skirt=True),                        # flowers
    person('Bess', E, LONG, 'blond', 'fair', '#a8404a', '#f0e2c0', skirt=True),                      # keeps the Lantern Inn
    person('Lina', E, LONG, 'black', 'tan', '#c98a3a', '#f0dcb4', skirt=True),
    person('Greta', E, BUN, 'white', 'pale', '#6a5486', '#c8b4d8', skirt=True, height=-1, old=True),
    person('Ada', E, SHORT, 'grey', 'dark', '#46587a', '#e8ecf4', skirt=True),                       # looks after the chapel
    person('Wat', J, SHORT, 'sand', 'tan', '#8a5a34', '#d8c49a', '#8a5a34', 2),                      # the carpenter
    person('Corin', J, SHORT, 'white', 'fair', '#c4b490', '#f4efe2', '#c4b490', 1, old=True),        # the miller
    person('Fenn', M, SHORT, 'black', 'tan', '#3f7a80', '#e8dcc0', '#4a4a58', 2),                    # fishes
    person('Jory', M, SHORT, 'red', 'pale', '#5a8a4a', '#efe2c4', '#6a5440', 1),
    person('Odo', M, SHORT, 'brown', 'dark', '#b0603a', '#f0dcb4', '#4e4450', 3),
    person('Perrin', M, SHORT, 'blond', 'fair', '#4a62a8', '#f2c84e', '#3e4668', 2),                 # brings the letters
    person('Abel', M, SHORT, 'grey', 'fair', '#7a6a5a', '#d8c8a8', '#4e463e', 0, old=True),
    *[person(name, R, helm(head), hair, skin, '#4a6288', '#e8dcc0', '#3a4052', height, hold=npc.spear, also=STEEL)                # the town guard: at the west gate and the bridge,
      for name, head, hair, skin, height in (('Ansel', SHORT, 'brown', 'fair', 2), ('Britt', SHORT, 'blond', 'tan', 1),
                                             ('Garrick', SHORT, 'grey', 'tan', 2), ('Hild', LONG, 'blond', 'fair', 0), ('Edda', LONG, 'red', 'pale', 0),      # before the great gate, and at the hall's door,
                                             ('Bram', SHORT, 'black', 'dark', 3), ('Sunna', LONG, 'black', 'tan', 0), ('Wystan', SHORT, 'sand', 'fair', 1))],  # on his round, on the cliff, over the river
    person('Yarrow', E, BUN, 'black', 'dark', '#2f7a58', '#e6ecd0', skirt=True),                     # potions, and what bubbles before her door
    person('Hanne', E, SHORT, 'sand', 'fair', '#c4633a', '#f6ecd0', skirt=True),                     # fruit, on the market
    person('Tobin', M, SHORT, 'grey', 'tan', '#8a6a3c', '#d8b878', '#4e4440', 2),                    # the tinker
    person('Linnet', E, LONG, 'brown', 'tan', '#c2454a', '#f8ecd2', skirt=True, height=-1),          # toys
    person('Tilda', E, BUN, 'grey', 'pale', '#3f5f96', '#f0e2c0', skirt=True, height=-1, old=True),  # books
    person('Tansy', E, LONG, 'red', 'fair', '#d8a03a', '#f6ecd0', skirt=True, height=-4),            # the children
    person('Robin', J, SHORT, 'brown', 'tan', '#5a8a5a', '#f0e2c0', '#5a8a5a', -4),
    person('Milo', J, SHORT, 'black', 'dark', '#b8503e', '#f0e2c0', '#b8503e', -5),
    person('Poppy', E, LONG, 'blond', 'pale', '#c86a8a', '#fbeef0', skirt=True, height=-5),
]
