"""The companions' field and battle sprites, on the hero's skeleton.

Every companion uses the same 4-direction sheet, frame size (64 x 56), ground anchor (32, 46)
and actions as the hero (rpg.py): idle, run, attack, run attack, hurt, death. A companion is a
`Char`: head grids for the three views, outfit colours, torso grids and an off-hand item. The
side and back views are rpg.py's, fed with the companion's parts; the front view is drawn here.
The main weapon is in the right hand (viewer's left facing down), the off-hand item in the left.
"""
from hero3 import _ranked_parts, BASE as H3BASE
import rpg
from rpg import (Canvas, GX, GY, SWORD_POSES, _Mirror, FRONT_AXIS, _arm3, _grid, _limb, _darken,
                 _sword, _swing_sign, _tilted, _blade_tilt)


def _recolor_rows(rows, swap):
    return [''.join(swap.get(ch, ch) for ch in r) for r in rows]


def _edit(rows, edits):
    """edits: [(x, y, 'text')]; '.' in the text clears a cell, ' ' keeps it."""
    g = [list(r) for r in rows]
    for x0, y0, txt in edits:
        while len(g) <= y0:
            g.append(['.'] * len(g[0]))
        for i, ch in enumerate(txt):
            if ch != ' ':
                g[y0][x0 + i] = ch
    return [''.join(r) for r in g]


class Char:
    """A companion: everything the views need."""
    def __init__(self, name, pal, slots, head_front, head_side, head_back, torso_front, torso_side,
                 torso_back, collar=3, offhand=None, blade=0, boots=3):
        self.name = name
        self.pal = pal                      # head letters (hero3 letters) and the front torso slots
        self.slots = slots                  # outfit slots for the side and back views
        self.head_front, self.head_side, self.head_back = head_front, head_side, head_back
        self.torso_front, self.torso_side, self.torso_back = torso_front, torso_side, torso_back
        self.collar = collar                # torso grids start this many rows above row 18
        self._offhand = offhand
        self.blade = blade                  # sword length change (Wren's short sword: -1)
        self.boots = boots                  # boot width in the front view

    def offhand(self, c, view, hand, p):
        if self._offhand:
            self._offhand(self, c, view, hand, p)

    # ------------------------------------------------------------------ front view (facing down)
    def front(self, look, rank, p):
        s = self.slots
        c = Canvas()
        bob = p.bob
        m = _Mirror(c, FRONT_AXIS)
        # legs: hips at x 9 and 13; the leg in front comes toward the camera, the one behind lifts
        for side, (dx, lift) in ((-1, p.legs[0]), (1, p.legs[1])):
            spread = 1 if abs(dx) >= 3 else 0
            dy = -lift + (1 if dx >= 2 else -1 if dx <= -2 else 0)
            hx = GX + (9 if side < 0 else 13) + side * spread
            hip, ank = (hx, GY + 25), (hx, GY + 28 + dy)
            cells = _limb(hip, ank, s['P'], s['p'])
            bx = ank[0] - (1 if side < 0 else 0) - (self.boots - 3) // 2
            for i in range(self.boots):
                cells[(bx + i, ank[1] + 1)] = s['B']
                cells[(bx + i, ank[1] + 2)] = s['N']
            c.part(cells)
        # the sword arm (laid out on the viewer's right, then mirrored into the right hand)
        sh = (GX + 17, GY + 19 + bob)
        sw = _swing_sign(p)
        (hdx, hdy), d, n = SWORD_POSES['down'][p.sword or 'down']
        n += self.blade
        if p.sword in ('ready', 'carry', 'down', 'run', None):
            hdy += sw
            d = _tilted(d, -_blade_tilt(p))
        hand = (sh[0] + hdx, sh[1] + hdy)
        if p.sword in ('raised', 'r_raised'):
            _sword(m, hand, d, n, guard_w=2)
        # torso and head
        pal = dict(self.pal)
        c.part(_grid(self.torso_front, pal, GX + 7, GY + 18 - self.collar + bob))
        head = self.head_front
        if p.eyes in ('blink', 'squeeze'):
            head = [list(r) for r in head]
            for y in (10, 11, 12):
                for x in range(len(head[y])):
                    if head[y][x] in 'lwdWEe':
                        head[y][x] = 's'
            for x in (8, 9, 10, 13, 14, 15):
                head[12][x] = 'l'
            head = [''.join(r) for r in head]
        c.raw(_grid(head, pal, GX, GY + bob))
        # off arm with its item (laid out on the viewer's left, mirrored to the viewer's right)
        osh = (GX + 6, GY + 19 + bob)
        if p.off:
            ohand = (osh[0] + (-3 if p.off[0] < 0 else 1),
                     osh[1] + (1 if p.off[0] < 0 else 5) + min(0, p.off[1]))
        else:
            ohand = (osh[0] - 1 + (1 if sw > 0 else 0), osh[1] + 4 - sw)
        m.part(_arm3(osh, ohand, s['A'], s['g'], -1))
        if self._offhand:
            self._offhand(self, m, 'down', ohand, p)
        m.part(_arm3(sh, hand, s['A'], s['g'], 1))
        if p.sword not in ('raised', 'r_raised'):
            _sword(m, hand, d, n, guard_w=2)
        return c


# ---------------------------------------------------------------------------
# Off-hand items
# ---------------------------------------------------------------------------
def buckler(ch, c, view, hand, p):
    """Round wooden buckler with an iron rim, strapped to the off arm."""
    wood, wood_d, rim, boss = '#9A6A40', '#6E4A2C', '#A9B4C2', '#E8B04B'
    hx, hy = hand
    if view == 'up':            # facing away: the buckler faces forward; its back edge peeks out
        c.part(_grid([".W", "WW", "WW", "WW", ".W"], {'W': wood_d}, hx + 2, hy - 2))
        return
    if view == 'side':          # seen edge-on-ish: an oval at the far arm
        rows = [".rr.", "rwWr", "rwbr", "rWWr", ".rr."]
    else:                       # seen face-on
        rows = [".rrrr.", "rwwWWr", "rwbbWr", "rwbbWr", "rWWWWr", ".rrrr."]
    pal = {'r': rim, 'w': wood, 'W': wood_d, 'b': boss}
    w, h = len(rows[0]), len(rows)
    c.part(_grid(rows, pal, hx - w // 2 + 1, hy - h // 2 + 1))


# ---------------------------------------------------------------------------
# Wren: human, 16. Blue-grey quilted gambeson, faded tabard with the gold crest, belt of pouches,
# her father's boots (too big), dark uneven self-cut hair with a cowlick. Short sword + buckler.
# ---------------------------------------------------------------------------
def _wren():
    # her own face: long dark hair parted to one side and falling past the shoulders, slanted
    # frowning brows, narrow eyes under heavy lids, freckles, a scab on the chin
    # her own face: high ponytail tied at the crown and swinging behind her right shoulder,
    # side-swept bangs, slanted frowning brows, narrow eyes under heavy lids, freckles, chin scab
    head = [
        "..........ooooo.........",
        "........oohHHHhoo.......",
        ".......ohHHhhhHHhoooo...",
        ".....oohHhhhhhhHhhobbo..",
        "....ohHhhhhhhhhhHhhjohjo",
        "....ohhHhhhhhhhhhHhjohjo",
        "....ohhhhHHhhhhhhhhjohjo",
        "....ohhhhhhhhhjjssjjohjo",
        "....ohjbbsssssssbbjhohjo",
        "....ohjssbbsssbbssjhohjo",
        "....ohjslllssslllsjhohjo",
        "....ohjsWEdsssdEWsjhohjo",
        "...okhjkfsfsksfsfkjhkojo",
        "...okhjssssskksssssjhko.",
        ".....ohokssssssskohoo...",
        "......oo.ooooooooo.o....",
    ]
    assert all(len(r) == 24 for r in head)
    pal = dict(H3BASE)
    pal.update({'H': '#5A4232', 'h': '#3B2A20', 'j': '#24180F', 'b': '#24180F',
                's': '#D69A6E', 'k': '#B27A52', 'x': '#C88066', 'f': '#8E4A3A',
                'E': '#8A6A48', 'e': '#4A3424', 'd': '#1E1A22', 'W': '#F4E6DA', 'l': '#2B2230'})
    slots = dict(T='#4B6A94', t='#2F4566', u='#24364F', D='#C2C8D1', d='#9AA2AE', C='#E8B04B',
                 L='#5A3A24', l='#8E5E3C', A='#4B6A94', a='#2F4566', g='#D69A6E',
                 P='#5E5248', p='#43392F', B='#5A3C26', N='#3A2616')
    for k, v in slots.items():
        pal.setdefault(k, v)
    pal.update({'T': slots['T'], 't': slots['t'], 'u': slots['u'], 'D': slots['D'], 'C': slots['C'],
                'L': slots['L']})
    pal['G'] = slots['l']
    # front torso (interior; the outline is added): collar rows 15-17, then the body 18-24
    torso_front = [
        "..tTTTTt..",
        ".tTTTTTTt.",
        "TTtDDDDtTT",
        "TTtDDCDtTT",
        "TTtDCCDtTT",
        "TTtDDDDtTT",
        "LGLLLLLLGL",
        "TTtDDDDtTT",
        "uuuDDDDuuu",
        ".uu....uu.",
    ]
    torso_side = [
        "..tTTTT...",
        ".tTTTTTT..",
        ".TTtTTtTDD",
        "TTtTTtTTDD",
        "TTtTTtTTDC",
        "TTtTTtTTDD",
        "LLlLLLLlLL",
        "TTtTTtTTDD",
        ".uuuuuuuDD",
        "..uuuu....",
    ]
    torso_back = [
        "..tTTTTt..",
        ".tTTTTTTt.",
        "TtTTtTTtTT",
        "TTtTTtTTtT",
        "TtTTtTTtTT",
        "TTtTTtTTtT",
        "LLlLLLLlLL",
        "TTtTTtTTtT",
        "uuuuuuuuuu",
        ".uu....uu.",
    ]
    # ponytail: tied high at the back of the head, hanging to the shoulder blades
    head_side = rpg._female_head(rpg.HEAD_SIDE, [(0, 3, "bh"), (0, 4, "hh"), (0, 12, "hj"), (0, 13, "hj"),
                                                  (0, 14, "hj"), (0, 15, "jj"), (1, 16, "j")])
    head_side = rpg._edit_rows(head_side, [(9, 10, "ss"), (11, 9, "lll"), (11, 10, "sWE"),
                                           (11, 11, "sss"), (10, 8, "bbb")])
    head_back = rpg._female_head(rpg.HEAD_BACK, [(7, 4, "bb"), (7, 5, "hj"), (7, 12, "hjh"),
                                                  (7, 13, "hjj"), (7, 14, "hj"), (7, 15, "hj"),
                                                  (8, 16, "j")])
    return Char('Wren', pal, slots, head, head_side, head_back, torso_front, torso_side, torso_back,
                collar=3, offhand=buckler, blade=-1, boots=4)


WREN = _wren()
COMPANIONS = [WREN]


def frames(ch, action, direction):
    return rpg.frames(ch, ch.name, action, direction)
