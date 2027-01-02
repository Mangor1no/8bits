"""The people of the Saltmere Coast who have no part in the story: those of the harbour, and those of the Coral Court. Each is put together as Wickhaven's are (wickfolk.py): a head, somebody's cut of clothes, and colours that nobody else has.
What one knows the harbour by are its hats: knitted caps, oilskin hats, headscarves, a captain's cap. The merfolk who can change to legs have fins for ears and hair in the colours of the sea; who is too old for that sits in a barrel
(regions/saltmere.py)."""
from cast import npc, wickfolk as V
from cast.companions import _edit
from cast.hillfolk import _bag, broom, lantern_pole, mallet, rod
from cast.wickfolk import HAT, STEEL, helm, person
from hero import figure

# hats: what they put over the rows of a head from the front (24 px), from the side and from behind (18); 1 to 5 from light to shade, Y a badge
KNIT = (['..........oooo..........', '.........o1122o.........', '......ooo122223ooo......', '.....o112222222233o.....', '....o11222222222233o....', '....o11222222222233o....', '...o4444444444444444o...', '...o4343434343434343o...'],
        ['.......12.........', '.....12223........', '...112222233......', '..11222222233.....', '.1122222222333....', '.1122222222333....', '.4444444444444....', '.4343434343434....'],
        ['........12........', '.....122223.......', '...1122222233.....', '..112222222233....', '.11222222222333...', '.11222222222333...', '.44444444444444...', '.43434343434343...'])
CLOTH = (HAT[0][:5] + ['...o1122222222222233o...', '...o1122333333332233o...', '...o112hhhhhhhhhh223o...'],
         HAT[1][:5] + ['.11222222222333...', '.112222222hhh.....', '.112222hhhhhh.....'],
         HAT[2][:5] + ['11222222222222333.', '12222222222222233.', '12222222222222333.'])
PEAK = (['........................', '......oooooooooooo......', '....oo112222222233oo....', '...o1122222222222233o...', '...o1222222YY2222223o...', '....o33333YYYY33333o....', '....o44444444444444o....', '...oo55555555555555oo...'],
        ['..................', '....1122223.......', '..112222222233....', '.11222222222223...', '.1222222222222Y...', '..3333333333YYY...', '..hhhhhhhhh4444444'],
        ['..................', '.....12222223.....', '...112222222233...', '..11222222222233..', '..12222222222223..', '...333333333333...'])
TIED = (HAT[0][:5] + ['...o3333333333333333o...'], HAT[1][:5] + ['233333333333333...'], HAT[2][:5] + ['.33333222233333...'])
for hat in (KNIT, CLOTH, PEAK, TIED):
    assert all(len(r) == n for rows, n in zip(hat, (24, 18, 18)) for r in rows), [[len(r) for r in rows] for rows in hat]


def dyed(c, band=None, badge='#E8B84A'):
    """What a hat is dyed: its light, itself, its shade; its brim."""
    return (('1', _mix(c, '#FFFFFF', 0.28)), ('2', c), ('3', _mix(c, '#1A1626', 0.36)), ('4', band or _mix(c, '#FFFFFF', 0.14)), ('5', '#14121C'), ('Y', badge))


def _mix(a, b, k):
    return '#%02X%02X%02X' % tuple(round(int(a[i:i + 2], 16) * (1 - k) + int(b[i:i + 2], 16) * k) for i in (1, 3, 5))


def under(head, hat):
    return tuple(rows_ + rows[len(rows_):] for rows_, rows in zip(hat, head))


def scarfed(head):
    """A cloth over the hair, tied under the chin."""
    f, s, b = under(head, CLOTH)
    f = _edit(f, [(3, y, 'o12') for y in range(8, 14)] + [(18, y, '23o') for y in range(8, 14)] + [(4, 14, 'o122'), (16, 14, '223o'), (9, 16, 'o1223o')])
    s = figure._edit_rows(s, [(0, y, '1222' if y < 12 else '.122') for y in range(8, 14)] + [(4, 13, '2'), (8, 14, '23')])
    b = figure._edit_rows(b, [(1 + (y > 11), y, '12222222222223'[: 14 - 2 * (y > 11)]) for y in range(8, 14)] + [(4, 14, '122222233'), (6, 15, '12233')])
    return f, s, b


def bearded(head):
    """A full beard, in the colour of his hair."""
    f, s, b = head
    f = _edit(f, [(3, 12, 'ohh'), (18, 12, 'hho'), (3, 13, 'ohHhhhhmmmmhhhhHho'), (4, 14, 'ohHhhhhhhhhhhHho'), (5, 15, 'ohhHhhhhhHhhho'), (6, 16, 'oohhhhhhhhoo')])
    s = figure._edit_rows(s, [(8, 11, 'hhh'), (7, 12, 'hhHhhhh'), (7, 13, 'hHhhhh'), (8, 14, 'hhhh')])
    return f, s, b


def finned(head):
    """Ears like fins, as the merfolk have."""
    f, s, b = head
    f = _edit(f, [(0, 8, 'oFo'), (0, 9, 'oFFo'), (0, 10, 'oFfo'), (0, 11, 'oFfo'), (1, 12, 'ofo'), (21, 8, 'oFo'), (20, 9, 'oFFo'), (20, 10, 'ofFo'), (20, 11, 'ofFo'), (20, 12, 'ofo')])
    s = figure._edit_rows(s, [(5, 8, 'FF'), (4, 9, 'FfF'), (4, 10, 'FfF'), (5, 11, 'Ff')])
    b = figure._edit_rows(b, [(0, 8, 'F'), (0, 9, 'Ff'), (0, 10, 'f'), (17, 8, 'F'), (16, 9, 'fF'), (17, 10, 'f')])
    return f, s, b


V.HAIR.update(coral=('#F59288', '#D2605E', '#9A3E48'), teal=('#7AD0BC', '#3E9C90', '#236460'), deep=('#7C9CD0', '#4C68A4', '#2E4474'), foam=('#F4F8F4', '#C4DCD8', '#8CB0B4'), kelp=('#9CC068', '#648C44', '#3E5C34'), ginger=('#E89050', '#BC6430', '#7E3E22'))
V.SKINS.update(red=('#E8A888', '#C07E62', '#E07C6C'), jade=('#A8DCC8', '#74B4A4', '#E8A8A0'), blue=('#A4CCE0', '#70A0C0', '#DCA4B4'), pearl=('#F2D4BE', '#D6A892', '#F0A0A0'), dusk=('#92C8BC', '#5E9690', '#D89A9C'))
FIN = {'aqua': (('F', '#6ED4C8'), ('f', '#2E9A94')), 'rose': (('F', '#F4A49C'), ('f', '#C85E6A')), 'sky': (('F', '#8CC8EC'), ('f', '#4A86BC')), 'gold': (('F', '#F2D078'), ('f', '#C08A38'))}


# ---- what they have in their hands
@npc.pole(14)
def boathook(ch, c, hand, d, n):
    """The harbour watch's: a pole with a hook and a point, for boats and for everybody else."""
    hand = (hand[0] + npc._out(ch), hand[1])
    c.part(npc._upright(hand, 6, 14, '#B08048', '#6A4428'))
    hx, ty = hand[0], hand[1] - 14
    c.part({(hx, ty - 1): '#9AA4B0', (hx, ty - 2): '#DDE3EA', (hx, ty - 3): '#DDE3EA', (hx, ty - 4): '#DDE3EA', (hx + 1, ty - 1): '#DDE3EA', (hx + 2, ty - 1): '#DDE3EA', (hx + 3, ty): '#9AA4B0', (hx + 3, ty + 1): '#9AA4B0', (hx + 2, ty + 2): '#6E7686'})


@npc.pole(14)
def trident(ch, c, hand, d, n):
    """The Court's guards carry what one catches nothing with any more."""
    hand = (hand[0] + npc._out(ch), hand[1])
    c.part(npc._upright(hand, 6, 14, '#F4B0A4', '#B85868'))
    hx, ty = hand[0], hand[1] - 14
    cells = {(hx + i, ty - 1): '#C08A38' for i in range(-3, 4)}
    for i in (-3, 0, 3):
        for k in range(2, 6 + (i == 0)):
            cells[(hx + i, ty - k)] = '#FFF2B8' if k > 4 else '#E8B84A'
    c.part(cells)


BASKET = _bag([".S.s.", "SsSsS", "gGgGg", "GgGgG", ".gGg."], {'S': '#C4DCE4', 's': '#6C9AB8', 'g': '#8A6238', 'G': '#C89A5C'})
NET = _bag(["C...C", "n.n.n", ".n.n.", "n.n.n", ".nnn."], {'C': '#D8683C', 'n': '#8C9880'})
PAIL = _bag([".kkk.", "k...k", "bBBBb", "bBBBb", ".bBb."], {'k': '#5C6484', 'b': '#5C6484', 'B': '#8490AC'})
ROPES = _bag([".RrR.", "Rr.rR", "r...r", "Rr.rR", ".RrR."], {'R': '#DCB67C', 'r': '#8A6238'})
PEARLS = _bag([".pPp.", "PpPpP", "SsSsS", "sSsSs", ".sSs."], {'p': '#C8CCD4', 'P': '#FFFFFF', 's': '#DCAE94', 'S': '#F0D2B4'})
WEEDS = _bag(["w.W.w", "WwWwW", "gGgGg", "GgGgG", ".gGg."], {'w': '#36563A', 'W': '#78A058', 'g': '#3E7A78', 'G': '#6AB4A8'})
SLATE_ = _bag(["ooooo", "oSsSo", "osWso", "oSsSo", "ooooo"], {'o': '#8A5A34', 'S': '#33415C', 's': '#4C5F82', 'W': '#FFFFFF'})


def man(name, head, hat, dye, hair, skin, cloth, second='#e8dcc0', legs='#3e4458', height=1, hold=None, arm=None, cut=V.M, **k):
    h = helm(head) if hat is HAT else under(head, hat) if hat else head
    ch = person(name, cut, h, hair, skin, cloth, second, legs, height, hold=hold, also=(*(dyed(dye) if isinstance(dye, str) else dye or ()), *k.pop('also', ())), **k)
    return _arm(ch, arm)


def _arm(ch, arm):
    if arm:
        ch._offhand = ch.talking._offhand = arm
    return ch


def woman(name, head, hair, skin, cloth, second='#f0e6cc', dye=None, height=0, hold=None, arm=None, **k):
    return _arm(person(name, V.E, head, hair, skin, cloth, second, skirt=True, height=height, hold=hold, also=dyed(dye) if dye else (), **k), arm)


def mer(name, head, hair, skin, fin, cloth, second='#f6f0e0', legs=None, height=0, hold=None, arm=None, skirt=False, **k):
    """One who can walk. They go barefoot, and their legs are as their arms are."""
    s, q, _ = V.SKINS[skin]
    ch = person(name, V.E if skirt else V.J, finned(head), hair, skin, cloth, second, legs or s, height, hold=hold, skirt=skirt, also=(('E', '#2EA6B0'), ('e', '#16646C'), *FIN[fin]), **k)
    for c in (ch, ch.talking):
        c.slots.update(B=s, N=q)
    return _arm(ch, arm)


S, L, B = V.SHORT, V.LONG, V.BUN
YELLOW, WATCH = '#E0A83C', '#2E5A74'
PEOPLE = [
    # the harbour
    man('Merrin', bearded(S), HAT, YELLOW, 'ginger', 'red', YELLOW, '#e8dcc0', '#4a5468', 2, arm=NET, cut=V.M),                  # fishes, when there is no fog
    man('Corky', bearded(S), KNIT, '#3f6f8a', 'grey', 'tan', '#8a6a4a', '#d8c8a8', '#3e4458', 0, old=True),                       # mends nets
    man('Halvar', bearded(S), PEAK, '#28406a', 'white', 'fair', '#28406a', '#e8dcc0', '#2c3448', 2, cut=V.M),                      # the captain who stays ashore
    man('Keld', bearded(S), KNIT, '#a4403a', 'sand', 'red', '#4a6a5a', '#e8dcc0', '#4a4450', 3, hold=lantern_pole),                # keeps the light
    man('Edric', S, TIED, '#a4403a', 'black', 'dark', '#6a5a50', '#c8b898', '#3a3440', 2, arm=BASKET),                            # smokes fish
    man('Pell', S, None, None, 'brown', 'fair', '#44709a', '#f0dcb4', '#4a4a58', 1, cut=V.J, arm=ROPES),                           # the chandler
    man('Tam', S, KNIT, '#cc9a3c', 'blond', 'red', '#5c87a0', '#efe2c4', '#3e4458', 2, arm=PAIL),                                  # a porter
    man('Garth', S, None, None, 'grey', 'tan', '#7a6a42', '#d8c49a', '#5a4a38', 1, cut=V.J, hold=mallet),                          # looks after the three mills
    man('Barnaby', bearded(S), HAT, '#5a7a5a', 'white', 'fair', '#5a7a5a', '#e8dcc0', '#4a4a58', -1, hold=rod, old=True),          # fishes from the pier, and has been at it since 'forty
    *[man(name, head, HAT, STEEL, hair, skin, WATCH, '#e8dcc0', '#2c3a4c', height, hold=boathook, cut=V.R)                        # the harbour watch
      for name, head, hair, skin, height in (('Osk', S, 'ginger', 'fair', 2), ('Runa', L, 'blond', 'pale', 0), ('Torvin', S, 'black', 'dark', 2), ('Ebba', L, 'brown', 'tan', 0))],
    woman('Tove', scarfed(S), 'brown', 'red', '#4a7a86', '#f2ead8', '#c2503e', arm=BASKET),                                       # sells it before it knows that it is dead
    woman('Signe', B, 'blond', 'fair', '#a4403a', '#f0e2c0', height=1),                                                          # keeps the Upturned Keel
    woman('Marlys', L, 'black', 'tan', '#5c6a9a', '#f6f0e0', arm=NET),                                                           # the sailmaker
    woman('Nan', B, 'grey', 'pale', '#4a8a7a', '#e6f0e4', height=-1, old=True),                                                  # the apothecary
    woman('Otta', scarfed(L), 'sand', 'tan', '#7a8a4a', '#f0e6cc', '#cc9a3c', hold=broom),                                        # the people's new fields
    woman('Silke', scarfed(S), 'red', 'fair', '#8a9ab8', '#f6f0e0', '#5c87a0', arm=PAIL),                                         # washes for three ships
    woman('Ylva', L, 'white', 'fair', '#5a4a6a', '#d8cce0', height=0),                                                           # the captain's wife: she watches the horizon for both of them
    man('Jem', S, KNIT, '#a4403a', 'sand', 'fair', '#5c87a0', '#f0e2c0', '#4a4a58', -4, cut=V.J),                                  # children
    woman('Dot', L, 'ginger', 'pale', '#d8a03a', '#f6ecd0', height=-5),
    man('Bo', S, TIED, '#44709a', 'black', 'dark', '#c8b48a', '#f0e2c0', '#4a4450', -4, cut=V.J),
    # the Court
    mer('Pearl', L, 'coral', 'jade', 'aqua', '#e8e0d4', '#f4b8ac', skirt=True, arm=PEARLS),                                       # what the clam is for
    mer('Kelda', B, 'kelp', 'dusk', 'gold', '#3e8a7a', '#d8ecd0', skirt=True, arm=WEEDS),                                         # weed, twelve sorts
    mer('Vitri', S, 'deep', 'blue', 'sky', '#d4964e', '#f6ecd0', height=1, arm=SLATE_),                                           # blows the lamps
    mer('Ondo', S, 'teal', 'jade', 'aqua', '#3f6f9a', '#f0d078', height=2, hold=trident),                                         # the guards at the arch, and before the palace
    mer('Tidor', S, 'foam', 'blue', 'sky', '#3f6f9a', '#f0d078', height=2, hold=trident),
    mer('Marea', L, 'teal', 'dusk', 'rose', '#3f6f9a', '#f0d078', height=1, hold=trident),
    mer('Lagu', bearded(S), 'kelp', 'jade', 'gold', '#8a6a5a', '#d8e0c0', height=1, hold=mallet),                                  # the gardener of the corals
    mer('Mirel', L, 'deep', 'pearl', 'rose', '#68b0c0', '#fbf6ea', skirt=True),                                                   # sings by the fountain
    mer('Undra', L, 'foam', 'jade', 'sky', '#5a7a9a', '#e4ecf0', skirt=True, height=-1, old=True),
    mer('Ebbe', S, 'coral', 'blue', 'rose', '#4f8f8c', '#f0e6d0', height=1, hold=rod),                                            # fishes in the lagoon, for company
    mer('Nacre', L, 'foam', 'pearl', 'aqua', '#f09a8a', '#ffffff', skirt=True, height=-5),                                        # children
    mer('Bubble', S, 'teal', 'jade', 'gold', '#eec078', '#fbf4e0', height=-5),
    mer('Finnick', S, 'coral', 'dusk', 'sky', '#5ab2a6', '#f6f0e0', height=-4),
]
