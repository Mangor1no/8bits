"""The cleansed creatures, as village NPCs (they all come back to defend Wickhaven in Ch 24):
Old Grumbles the troll, the Marshmother, the Forge Warden and Ember. beasts.Beast sprites on
their own frame sizes, idle and talk. Ember, being small and always about, also walks and has a back view (left is right mirrored).
Old Grumbles, the Marshmother, the Forge Warden, the old runner, the small scorpion and the empty armour that is left of the Shade
Sentinel are drawn by hand, from the front alone (handdrawn/troll/freed.py, handdrawn/bogwyrm/freed.py, handdrawn/golem/freed.py,
handdrawn/warden/freed.py, handdrawn/scorpion/freed.py, handdrawn/sentinel/remains.py).
"""
from hero.figure import Canvas
from cast.beasts import Beast, hand_drawn, _halo

D = '#2B2230'                       # eye / mouth dark


# ---------------------------------------------------------------------------
# Ember: a small red magma lizard with stubby wings (Kara keeps it)
# ---------------------------------------------------------------------------
EW, EH, EAX, EAY = 32, 24, 16, 20
EMB = {'R': '#E8503A', 'r': '#B8302A', 'd': '#7A1E1E', 'h': '#FFB040', 'y': '#FFE08A', 'W': '#FFD0A0',
       'w': '#E89060', 'e': D, 'g': '#FFFFFF'}
EMBER_SIDE = [
    "........ww.....",
    ".......wWWw.RR.",
    "tt....RRRRRRRRR",
    ".tRRRRRhRhRRRge",
    "..rRRRRRRRRRRRR",
    "...rhhyhhyhRRd.",
    "....rRr..rRr...",
    "....d.d..d.d...",
]
EMBER_DOWN = [
    "....RRRRR....",
    "...RRRRRRR...",
    "...ReRRReR...",
    "...RRRddRR...",
    "ww..RRRRR..ww",
    "wWwrRhyhRrwWw",   # stubby wings out to the sides
    ".w.rRhhhRr.w.",
    "...rRRRRRr...",
    "..d.rRRRr.d..",
    ".....rtr.....",
]
EMBER_UP = [
    "....RRRRR....",
    "...RRRRRRR...",
    "...RRhRhRR...",
    "...rRRRRRr...",
    "wWwrRhRhRrwWw",
    ".w.rRRRRRr.w.",
    "..d.rRRRr.d..",
    ".....rRr.....",
    "......rt.....",
    ".......t.....",
]


def _ember(view, action, i):
    c = Canvas()
    flap = (i % 2) if action == 'walk' else (1 if action == 'idle' and i in (3, 4) else 0)
    hop = 1 if action == 'walk' and i % 4 in (1, 2) else 0
    puff = action == 'talk' and i in (1, 3, 4)
    pal = dict(EMB)
    pal['t'] = EMB['r']
    grid = {'down': EMBER_DOWN, 'up': EMBER_UP}.get(view, EMBER_SIDE)
    w, h = len(grid[0]), len(grid)
    x0 = EAX - w // 2
    y0 = EAY - h - hop
    body, wing = {}, {}
    for j, r in enumerate(grid):
        for k, ch in enumerate(r):
            if ch in 'wW':
                wing[(x0 + k, y0 + j - flap)] = pal[ch]
            elif ch != '.':
                body[(x0 + k, y0 + j)] = pal[ch]
    if action == 'walk' and view == 'right' and i % 2:            # the little legs step
        for (x, y) in [q for q in body if q[1] == y0 + h - 1]:
            body.pop((x, y))
        body.update({(x0 + k, y0 + h - 1): EMB['d'] for k in (4, 6, 10, 12)})
    c.part(wing)
    c.part(body)
    if puff:                                                     # a puff of smoke and a spark
        if view == 'right':
            c.raw({(x0 + w + 1, y0 + 2 - (i == 4)): '#C8C0C0', (x0 + w + 2, y0 + 1 - (i == 4)): '#E8E0E0',
                   (x0 + w, y0 + 3): EMB['y']})
        elif view == 'down':
            c.raw({(EAX - 1, y0 - 2 - (i == 4)): '#C8C0C0', (EAX, y0 - 3 - (i == 4)): '#E8E0E0'})
    lit = {k for k, v in c.px.items() if v in (EMB['h'], EMB['y'])}
    glow = _halo(set(c.px), EMB['h'], near=36, far=14, r1=1.6, r2=2.8) if lit else None
    return c.px, glow, (EAX, EAY, 6, 1.4)


GRUMBLES = Beast('Old Grumbles', hand_drawn('old-grumbles', (88, 104, 40, 5)), [('idle', 8), ('talk', 6), ('shake', 8), ('wag', 8)], dirs=('down',),
                 size=(176, 128), anchor=(88, 104), ms={'idle': 167, 'talk': 125, 'shake': 125, 'wag': 167})
MARSHMOTHER = Beast('The Marshmother', hand_drawn('marshmother', (66, 68, 36, 5)), [('idle', 8), ('talk', 6), ('shake', 8), ('wag', 8)], dirs=('down',),
                    size=(136, 88), anchor=(66, 68), ms={'idle': 167, 'talk': 125, 'shake': 125, 'wag': 125})
WARDEN = Beast('The Forge Warden', hand_drawn('forge-warden', (80, 116, 50, 6)), [('idle', 8), ('talk', 6), ('shake', 26), ('wag', 12)], dirs=('down',), size=(176, 136), anchor=(80, 116),
               ms={'idle': 167, 'talk': 125, 'shake': 110, 'wag': 100})
EMBER = Beast('Ember', _ember, [('idle', 8), ('walk', 8), ('talk', 6)], size=(EW, EH), anchor=(EAX, EAY))
ARMOUR = Beast('The Empty Armour', hand_drawn('empty-armour', (64, 52, 30, 4)), [('idle', 8)], dirs=('down',), size=(128, 72), anchor=(64, 52),
               ms={'idle': 167})
RUNNER = Beast('The Old Runner', hand_drawn('old-runner', (58, 86, 35, 5)), [('idle', 8), ('talk', 6), ('shake', 8)], dirs=('down',), size=(112, 104), anchor=(58, 86),
               ms={'idle': 167, 'talk': 125, 'shake': 125})
SCORPION = Beast('A Small Scorpion', hand_drawn('small-scorpion', (44, 48, 11, 2.6)), [('idle', 8), ('shake', 26), ('wag', 12)], dirs=('down',), size=(112, 64), anchor=(44, 48),
                 ms={'idle': 167, 'shake': 100, 'wag': 250})
CREATURES = [GRUMBLES, MARSHMOTHER, WARDEN, EMBER, ARMOUR, RUNNER, SCORPION]
PEOPLE = []
