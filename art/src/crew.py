"""The companions' field and battle sprites, on the hero's skeleton.

Every companion uses the same 4-direction sheet, frame size (64 x 56), ground anchor (32, 46)
and actions as the hero (rpg.py): idle, run, attack, run attack, hurt, death. A companion is a
`Char`: head grids for the three views, outfit colours, torso grids and an off-hand item. The
side and back views are rpg.py's, fed with the companion's parts; the front view is drawn here.
The main weapon is in the right hand (viewer's left facing down), the off-hand item in the left.
"""
import math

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
                 torso_back, collar=3, offhand=None, blade=0, boots=3, weapon=None, back_item=None,
                 height=0, front_outline=False, magic=None, extras=None, fore=None,
                 reach=None, spell=None):
        self.name = name
        self.pal = pal                      # head letters (hero3 letters) and the front torso slots
        self.slots = slots                  # outfit slots for the side and back views
        self.head_front, self.head_side, self.head_back = head_front, head_side, head_back
        self.torso_front, self.torso_side, self.torso_back = torso_front, torso_side, torso_back
        self.collar = collar                # torso grids start this many rows above row 18
        self._offhand = offhand
        self.blade = blade                  # sword length change (Wren's short sword: -1)
        self.boots = boots                  # boot width in the front view
        self.weapon = weapon                # None: the sword; else f(char, canvas, hand, d, n)
        self.back_item = back_item          # f(char, canvas, view, ox, oy, pose): shell, tank...
        self.height = height                # taller (+) or shorter (-) than the hero, in px
        self.front_outline = front_outline  # front head drawn interior-only, outline added
        self.magic = magic                  # casters: (core, bright, mid, dark) burst colours
        self.extras = extras                # f(char, canvas, view, ox, oy, pose): worn details
        self.fore = fore                    # forearm colour (bracers, soot, bare skin), or None
        self.reach = reach                  # casters: weapon length past the hand (where magic starts)
        self.spell = spell                  # casters: f(canvas, view, pose, char) spell effect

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
            self._wpn(m, hand, d, n)
        # back item peeking out behind, then torso and head
        if self.back_item:
            self.back_item(self, c, 'down', GX, GY + bob, p)
        pal = dict(self.pal)
        c.part(_grid(self.torso_front, pal, GX + 7, GY + 18 - self.collar + bob))
        if self.extras:
            self.extras(self, m, 'down', GX, GY + bob, p)
        head = self.head_front
        if self.front_outline:
            if p.eyes in ('blink', 'squeeze'):
                head = [r.replace('E', 'l').replace('e', 'l') for r in head]
            c.part(_grid(head, pal, GX, GY + bob))
        elif p.eyes in ('blink', 'squeeze'):
            head = [list(r) for r in head]
            for y in (10, 11, 12):
                for x in range(len(head[y])):
                    if head[y][x] in 'lwdWEe':
                        head[y][x] = 's'
            for x in (8, 9, 10, 13, 14, 15):
                head[12][x] = 'l'
            head = [''.join(r) for r in head]
        if not self.front_outline:
            c.raw(_grid(head, pal, GX, GY + bob))
        # off arm with its item (laid out on the viewer's left, mirrored to the viewer's right)
        osh = (GX + 6, GY + 19 + bob)
        if p.off:
            ohand = (osh[0] + (-3 if p.off[0] < 0 else 1),
                     osh[1] + (1 if p.off[0] < 0 else 5) + min(0, p.off[1]))
        else:
            ohand = (osh[0] - 1 + (1 if sw > 0 else 0), osh[1] + 4 - sw)
        m.part(self._arm(osh, ohand, -1))
        if self._offhand:
            self._offhand(self, m, 'down', ohand, p)
        m.part(self._arm(sh, hand, 1))
        if p.sword not in ('raised', 'r_raised'):
            self._wpn(m, hand, d, n)
        return c

    def _arm(self, sh, hand, side):
        cells = _arm3(sh, hand, self.slots['A'], self.slots['g'], side)
        if self.fore:
            mid = (sh[1] + hand[1]) / 2
            for q, col in list(cells.items()):
                if mid <= q[1] < hand[1] and col != self.slots['g']:
                    cells[q] = self.fore
        return cells

    def _wpn(self, c, hand, d, n):
        if self.weapon:
            self.weapon(self, c, hand, d, n)
        else:
            _sword(c, hand, d, n, guard_w=2)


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
        "LGLGLLGLGL",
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


# ---------------------------------------------------------------------------
# Weapons (right hand). Each is drawn along the arm's pose like the sword.
# ---------------------------------------------------------------------------
def _unit(d):
    m = max(abs(d[0]), abs(d[1]))
    return d[0] / m, d[1] / m


def _pole(hand, d, back, fwd, light, dark):
    ux, uy = _unit(d)
    p0 = (round(hand[0] - ux * back), round(hand[1] - uy * back))
    p1 = (round(hand[0] + ux * fwd), round(hand[1] + uy * fwd))
    return _limb(p0, p1, light, dark), p1, (ux, uy)


def _head_block(tip, u, along, across, col, edge=None):
    """A block at the tip of a pole: `along` px down the pole, `across` px each side."""
    ux, uy = u
    px, py = -uy, ux
    cells = {}
    for a2 in range(0, 2 * along - 1):          # half steps: a solid block at any angle
        a = a2 / 2
        for k2 in range(-2 * across, 2 * across + 1):
            k = k2 / 2
            q = (round(tip[0] - ux * a + px * k), round(tip[1] - uy * a + py * k))
            cells[q] = edge if (edge and a == 0) else col
    return cells


STAFF_REACH = 7
REST = ('ready', 'carry', 'down', 'run', None)


def staff(ch, c, hand, d, n):
    """Bramble's twisted root staff with a mossy knot and a green bud, gripped at the middle.
    At rest it stands upright beside him, bud up, foot near the ground."""
    fwd = STAFF_REACH
    if getattr(ch, 'pose', None) is not None and ch.pose.sword in REST:
        d, fwd = (0, -1), STAFF_REACH + 4         # taller than he is
    cells, tip, u = _pole(hand, d, 7, fwd, '#8A6440', '#5A3A24')
    cells.update(_head_block(tip, u, 2, 1, '#557043'))
    cells[tip] = '#C8F07A'
    c.part(cells)


def coral_wand(ch, c, hand, d, n):
    """Coralie's coral wand: a short pink branch with a sea-glass bead."""
    cells, tip, u = _pole(hand, d, 1, 5, '#F2A098', '#B85A5A')
    cells.update(_head_block(tip, u, 2, 1, '#BFE3E0', '#FFFFFF'))
    c.part(cells)


def frost_axe(ch, c, hand, d, n):
    """Thorga's short bearded axe."""
    cells, tip, u = _pole(hand, d, 1, n - 1, '#6E4A2C', '#4A3222')
    ux, uy = u
    px, py = -uy, ux
    for a2 in range(0, 6):
        for k2 in range(2, 8):
            a, k = a2 / 2, k2 / 2
            cells[(round(tip[0] - ux * a + px * k), round(tip[1] - uy * a + py * k))] = (
                '#F4F7FA' if k2 >= 7 else '#9AB8CC')
    c.part(cells)


def forge_hammer(ch, c, hand, d, n):
    """Kara's forge hammer: short handle, heavy steel head."""
    cells, tip, u = _pole(hand, d, 1, n - 2, '#8E5E3C', '#5A3A24')
    cells.update(_head_block(tip, u, 3, 2, '#6E7686', '#B4BCC8'))
    c.part(cells)


def quill(ch, c, hand, d, n):
    """Ithiel's quill, held like a pen: a white feather sweeping back past his hand, a short
    gold nib in front that glows when he writes. At rest the feather stands up by his side."""
    if getattr(ch, 'pose', None) is not None and ch.pose.sword in REST:
        d = (0, 1)
    ux, uy = _unit(d)
    px, py = -uy, ux
    cells = {}
    for a2 in range(0, 11):                      # the vane: wide in the middle, a point at the end
        a = a2 / 2
        w = 0 if a < 1 else 1 if a < 4 else 0.5
        for k2 in range(-int(2 * w), int(2 * w) + 1):
            k = k2 / 2
            q = (round(hand[0] - ux * a + px * k), round(hand[1] - uy * a + py * k))
            cells[q] = '#C9D3DC' if k2 < 0 else '#F4F7FA'
    for a in range(0, 6):                        # the shaft down the middle
        cells[(round(hand[0] - ux * a), round(hand[1] - uy * a))] = '#9AA4B0' if a else '#E6EEF6'
    for a in (1, 2, 3):                          # the nib
        cells[(round(hand[0] + ux * a), round(hand[1] + uy * a))] = '#B8742A' if a < 3 else '#FFD66B'
    c.part(cells)


# ---------------------------------------------------------------------------
# Spells. Phases (rpg.spell_phase): -2, -1 gather at the tip while the weapon is raised;
# 0 release, 1 the spell flies, 2 it hits, 3 it fades. The target is a few px past the tip.
# ---------------------------------------------------------------------------
FLY = {'right': 10, 'down': 6, 'up': 13}


def _spell_frame(v, p, ch):
    ph = rpg.spell_phase(p)
    if ph is None:
        return None
    (tx, ty), (ux, uy) = rpg.cast_point(ch, v, p)
    return ph, (tx, ty), (ux, uy), (-uy, ux)


def _at(o, u, a, w=(0, 0), k=0):
    return (round(o[0] + u[0] * a + w[0] * k), round(o[1] + u[1] * a + w[1] * k))


def _disc(cells, cx, cy, r, col):
    for dx in range(-r, r + 1):
        for dy in range(-r, r + 1):
            if dx * dx + dy * dy <= r * r + r // 2:
                cells[(cx + dx, cy + dy)] = col


def _orb(cells, o, r, rim, body, hi, shine):
    """A round blob with a dark rim, a body and a highlight up and to the left."""
    _disc(cells, o[0], o[1], r, rim)
    _disc(cells, o[0], o[1], r - 1, body)
    if r >= 2:
        _disc(cells, o[0] - 1, o[1] - 1, max(0, r - 2), hi)
    cells[(o[0] - (r > 1), o[1] - (r > 1))] = shine


WATER = ('#FFFFFF', '#BFE3E0', '#7FC8E8', '#3FA7A0', '#22607A')


def water_bolt(c, v, p, ch):
    """Coralie: sea water swirls round the bead, then a water orb flies out with a tail of
    bubbles and bursts into a splash crown that rains back down."""
    f = _spell_frame(v, p, ch)
    if not f:
        return
    ph, tip, u, w = f
    W0, W1, W2, W3, W4 = WATER
    t = (round(tip[0]), round(tip[1]))
    cells = {}
    if ph < 0:                                   # droplets circling the bead, the orb forming
        n, r = (4, 4) if ph == -2 else (6, 5)
        for k in range(n):
            a = 2 * math.pi * k / n + (p.wave or 0) * 0.9
            q = (round(t[0] + r * math.cos(a)), round(t[1] + r * 0.8 * math.sin(a)))
            cells[q] = W3
            cells[(q[0], q[1] - 1)] = W1
        _orb(cells, t, 1 if ph == -2 else 2, W4, W2, W1, W0)
    elif ph in (0, 1):                           # the orb leaves the bead / flies with its tail
        d = 4 if ph == 0 else FLY[v]
        for k, (a, r) in enumerate(((d - 4, 2), (d - 7, 1))):
            if a > 0:
                o = _at(tip, u, a, w, (-1) ** k)
                _orb(cells, o, r, W3, W2, W1, W1)
        for a in range(1, d - 7):
            cells.setdefault(_at(tip, u, a, w, (-1) ** a), W1)
        _orb(cells, _at(tip, u, d), 3, W4, W3, W2, W0)
        if ph == 0:                              # spray off the bead
            for k in (2, 3):
                for sgn in (1, -1):
                    cells[_at(tip, u, -1, w, sgn * k)] = W1 if k == 2 else W2
    else:
        o = _at(tip, u, FLY[v])
        if ph == 2:                              # splash crown on a flat ring
            for k in range(-7, 8):
                cells[(o[0] + k, o[1] + 2 + (abs(k) < 5))] = W4 if abs(k) > 4 else W3
                if abs(k) < 6:
                    cells[(o[0] + k, o[1] + 2)] = W2
            _orb(cells, o, 2, W3, W2, W1, W0)
            for ang in (-160, -125, -90, -55, -20):
                a = math.radians(ang)
                for r, col in ((3, W3), (4, W2), (6, W1)):
                    q = (round(o[0] + r * math.cos(a)), round(o[1] + r * math.sin(a)))
                    cells[q] = col
                tipq = (round(o[0] + 7 * math.cos(a)), round(o[1] + 7 * math.sin(a)))
                cells[tipq] = W0
        else:                                    # drops fall back, a fading ring, bubbles rise
            for k in range(-7, 8, 2):
                cells[(o[0] + k, o[1] + 3)] = W3
            for q in ((-6, -1), (6, 0), (-4, 1), (4, -2), (-2, -4), (2, 2)):
                cells[(o[0] + q[0], o[1] + q[1])] = W2
                cells[(o[0] + q[0], o[1] + q[1] - 1)] = W1
            for q in ((-1, -7), (2, -9)):
                _orb(cells, (o[0] + q[0], o[1] + q[1]), 1, W3, W1, W0, W0)
    c.raw(cells)


LIGHT = ('#FFFFFF', '#FFF2C0', '#FFD66B', '#E8B04B', '#C9D3DC', '#8EA4C8')
RUNE = ["...x...", "..x.x..", ".x.x.x.", "x.xxx.x", ".x.x.x.", "..x.x..", "...x..."]


def light_rune(c, v, p, ch):
    """Ithiel: he writes a rune of light in the air with the quill, then it fires as a beam that
    bursts into a star and scatters silver shards."""
    f = _spell_frame(v, p, ch)
    if not f:
        return
    ph, tip, u, w = f
    L0, L1, L2, L3, L4, L5 = LIGHT
    cells = {}
    rc = _at(tip, u, 4)                          # the rune hangs just past the nib
    if ph <= 0:
        rows = RUNE[:4] if ph == -2 else RUNE     # half written, then whole
        pts = [(rc[0] + i - 3, rc[1] + j - 3) for j, row in enumerate(rows) for i, x in enumerate(row) if x == 'x']
        for q in pts:                            # a soft gold glow round the strokes
            for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                cells.setdefault((q[0] + d[0], q[1] + d[1]), L3 if ph < 0 else L2)
        for q in pts:
            cells[q] = L0 if ph == 0 else L1
        if ph == -2:                             # the nib still writing
            q = pts[-1]
            cells[(q[0] + 1, q[1] + 1)] = L0
    if ph in (0, 1):                             # the beam: white core, gold sides
        d = 5 if ph == 0 else FLY[v]
        for a2 in range(0, 2 * d + 1):
            a = a2 / 2
            cells[_at(tip, u, a)] = L0
            for k in (1, -1):
                q = _at(tip, u, a, w, k)
                if cells.get(q) not in (L0,):
                    cells[q] = L1
        o = _at(tip, u, d)
        _disc(cells, o[0], o[1], 2, L1)
        for k in range(1, 5):
            for q in ((k, 0), (-k, 0), (0, k), (0, -k)):
                cells[(o[0] + q[0], o[1] + q[1])] = L0 if k <= 2 else L2
    elif ph == 2:                                # star burst with a silver ring
        o = _at(tip, u, FLY[v])
        for k in range(0, 18):
            a = 2 * math.pi * k / 18
            cells[(round(o[0] + 6 * math.cos(a)), round(o[1] + 5 * math.sin(a)))] = L4 if k % 2 else L5
        _disc(cells, o[0], o[1], 2, L1)
        for k in range(8):
            a = math.pi * k / 4
            ln = 6 if k % 2 == 0 else 4
            for r in range(0, ln + 1):
                cells[(round(o[0] + r * math.cos(a)), round(o[1] + r * math.sin(a)))] = (
                    L0 if r <= 2 else L1 if r <= 4 else L2)
    elif ph == 3:                                # shards drift out and fade
        o = _at(tip, u, FLY[v])
        for k in range(6):
            a = 2 * math.pi * k / 6 + 0.5
            q = (round(o[0] + 7 * math.cos(a)), round(o[1] + 6 * math.sin(a)))
            for d, col in (((0, 0), L4), ((0, -1), L0), ((1, 0), L5)):
                cells[(q[0] + d[0], q[1] + d[1])] = col
        cells[(o[0] + 2, o[1] + 1)] = L2
        rpg._sparkle(c, o[0] - 1, o[1] - 2)
    c.raw(cells)

def big_shield(ch, c, view, hand, p):
    """Thorga's round frost-iron shield with the cairn rune."""
    hx, hy = hand
    if view == 'up':
        c.part(_grid([".W", "WW", "WW", "WW", "WW", "WW", ".W"], {'W': '#2F4566'}, hx + 2, hy - 3))
        return
    if view == 'side':
        rows = [".rr.", "rssr", "rSsr", "rsSr", "rssr", "rSsr", ".rr."]
    else:
        rows = ["..rrrrr..", ".rsssssr.", "rsSssSssr", "rssRRRssr", "rsSRwRSsr", "rssRRRssr",
                "rsSssSssr", ".rsssssr.", "..rrrrr.."]
    pal = {'r': '#4B6A94', 's': '#7FC8E8', 'S': '#B8E4F4', 'R': '#3A6EA8', 'w': '#E6F0FF'}
    w, h = len(rows[0]), len(rows)
    c.part(_grid(rows, pal, hx - w // 2 + 1, hy - h // 2 + 1))


# ---------------------------------------------------------------------------
# Back items: drawn behind the body facing down and in the side view, over it facing up
# ---------------------------------------------------------------------------
SHELL = {'S': '#6A5838', 's': '#4A3C26', 'm': '#557043', 'M': '#86A06A', 'f': '#F2C450', 'u': '#C23A34',
         'w': '#F4EEE0'}


def mossy_shell(ch, c, view, ox, oy, p):
    """Bramble's huge dome shell, a small garden on top."""
    if view == 'side':
        rows = ["..mMf...", ".mMmMmu.", "mSSmSSm.", "SSsSSsS.", "SsSSsSS.", "SSsSSsS.", "SsSSsSS.",
                "SSsSSsS.", ".SsSSs..", "..SSS..."]
        c.part(_grid(rows, SHELL, ox - 1, oy + 13))
    elif view == 'up':
        rows = ["...mMfMm....", "..mMmMmMuM..", ".mSSmSSmSSm.", "SSsSSsSSsSSS", "SsSSsSSsSSsS",
                "SSsSSsSSsSSS", "SsSSsSSsSSsS", "SSsSSsSSsSSS", ".SsSSsSSsSS.", "..SSsSSsSS..",
                "....SSSS...."]
        c.part(_grid(rows, SHELL, ox + 6, oy + 13))
    else:
        rows = ["..mfM........Mum..", ".mMmmm......mmMmm.", "mSSsSS......SSsSSm", "SSsSS........SSsSS",
                "SsSS..........SSsS", "SSsS..........SsSS", "SsSS..........SSsS", "SSsS..........SsSS",
                ".SS............SS."]
        c.part(_grid(rows, SHELL, ox + 3, oy + 11))


TANK = {'g': '#BFE3E0', 'G': '#E6F6F4', 'w': '#7FC8E8', 'b': '#B8742A', 'B': '#E8B04B'}


def mist_tank(ch, c, view, ox, oy, p):
    """Coralie's glass-and-brass mist tank, worn like a backpack."""
    if view == 'side':
        c.part(_grid(["bBb", "gGg", "gwg", "gww", "www", "bBb"], TANK, ox + 4, oy + 17))
    elif view == 'up':
        c.part(_grid(["BbbbbB", "gGggGg", "gGgggg", "wwwwww", "wwwwww", "BbbbbB"], TANK, ox + 9, oy + 17))
    else:
        c.part(_grid(["bBbbbbBb"], TANK, ox + 8, oy + 15))


# ---------------------------------------------------------------------------
# Building a companion from the hero's head shapes, recoloured and edited
# ---------------------------------------------------------------------------
def _heads(front_edits, side_extra, back_extra, side_edits=(), back_edits=()):
    hero_front, _, _ = _ranked_parts('male', 'Wick')
    front = _edit(list(hero_front[:15]) + ["." * 24] * 4, front_edits)
    side = rpg._edit_rows(rpg._female_head(rpg.HEAD_SIDE, side_extra), list(side_edits))
    back = rpg._edit_rows(rpg._female_head(rpg.HEAD_BACK, back_extra), list(back_edits))
    return front, side, back


def _make(name, head_pal, slots, heads, torsos, **kw):
    pal = dict(H3BASE)
    pal.update(head_pal)
    for k in ('T', 't', 'u', 'D', 'C', 'L'):
        pal[k] = slots.get(k, slots['T'])
    pal['G'] = slots['l']
    for k, v in slots.items():
        pal.setdefault(k, v)
    return Char(name, pal, slots, *heads, *torsos, **kw)


def _torsos(front_mid='D', side_front='D'):
    """Front / side / back torso grids (collar rows 15-17, body 18-24)."""
    m, f = front_mid, side_front
    front = ["..tTTTTt..", ".tTTTTTTt.", "TTt" + m * 4 + "tTT", "TTt" + m * 4 + "tTT", "TTt" + m * 4 + "tTT",
             "TTt" + m * 4 + "tTT", "LGLLLLLLGL", "TTt" + m * 4 + "tTT", "uuu" + m * 4 + "uuu", ".uu....uu."]
    side = ["..tTTTT...", ".tTTTTTT..", ".TTtTTtT" + f * 2, "TTtTTtTT" + f * 2, "TTtTTtTT" + f * 2,
            "TTtTTtTT" + f * 2, "LLlLLLLlLL", "TTtTTtTT" + f * 2, ".uuuuuuu" + f * 2, "..uuuu...."]
    back = ["..tTTTTt..", ".tTTTTTTt.", "TtTTtTTtTT", "TTtTTtTTtT", "TtTTtTTtTT", "TTtTTtTTtT",
            "LLlLLLLlLL", "TTtTTtTTtT", "uuuuuuuuuu", ".uu....uu."]
    return front, side, back


# ---------------------------------------------------------------------------
# Worn details (drawn over the torso). Coordinates are in the un-mirrored layout: facing down
# x < 12 is the companion's LEFT side; facing up x > 12 is the LEFT side; side view = right side.
# ---------------------------------------------------------------------------
def _put(c, rows, pal, x, y):
    c.part(_grid(rows, pal, x, y))


CLAY = {'c': '#B8742A', 'C': '#D9A15A', 'k': '#7A4A1E'}


def bramble_extras(ch, c, view, ox, oy, p):
    """The clay teapot hanging from his sash (left hip)."""
    tea = [".k.", "CcCc", "cccc", ".cc."]
    if view == 'down':
        _put(c, tea, CLAY, ox + 4, oy + 22)
    elif view == 'up':
        _put(c, tea, CLAY, ox + 16, oy + 22)


SATCHEL = {'s': '#6E4C30', 'S': '#8E6440', 'k': '#4A3222', 'q': '#E6F0FF', 'b': '#C9D3DC'}


ROBE = {'T': '#5E6673', 't': '#474E59', 'u': '#3B4049', 'e': '#DDE5EE'}


def _robe_panel(x0, x1, y0, rows, shift, split=None):
    """The robe below the hips: flares a pixel at the hem and sways with the stride; `split` is
    the x of the front slit, a dark fold line."""
    cells = {}
    for k in range(rows):
        dx = round(shift * k / rows)
        last = k == rows - 1
        a, b = x0 - last + dx, x1 + last + dx
        for x in range(a, b + 1):
            cells[(x, y0 + k)] = ('e' if last and (x - a) % 3 == 1 else 'u' if last else
                                  't' if x in (a, b) or (split is not None and x - dx in (split, split + 1)) else 'T')
    return {q: ROBE[v] for q, v in cells.items()}


def ithiel_extras(ch, c, view, ox, oy, p):
    """The long robe (split at the front so he can stride; silver leaf embroidery on the hem) and
    the leather ink satchel with scrolls and a quill on his left hip."""
    bag = ["q.q", "SSSS", "SssS", "SssS", "kkkk"]
    (l0, _), (l1, _) = p.legs
    if view == 'down':
        # drawn on the mirrored canvas: the leg at x 9 (legs[0]) lands on the right panel
        c.part(_robe_panel(ox + 7, ox + 16, oy + 26, 3, -(l0 + l1) / 2, split=ox + 11))
        _put(c, bag, SATCHEL, ox + 4, oy + 21)
    elif view == 'up':
        c.part(_robe_panel(ox + 7, ox + 16, oy + 26, 3, 0))
        _put(c, bag, SATCHEL, ox + 16, oy + 21)
    else:
        c.part(_robe_panel(ox + 7, ox + 16, oy + 26, 3, (l0 + l1) / 2))


TANK_HOSE = {'b': '#B8742A', 'm': '#E6F6F4', 'M': '#FFFFFF'}


def coralie_extras(ch, c, view, ox, oy, p):
    """Sea-glass necklace; the brass hose from her tank over the shoulder, puffing mist."""
    puff = (p.wave or 0) % 3 == 0
    if view == 'down':
        c.part({(ox + 9, oy + 16): '#BFE3E0', (ox + 11, oy + 17): '#3FA7A0', (ox + 12, oy + 17): '#BFE3E0',
                (ox + 14, oy + 16): '#BFE3E0'}, outline=False)
    elif view == 'side':
        hose = {(ox + 8 + k, oy + 15 - (k > 2)): '#B8742A' for k in range(5)}
        c.part(hose)
        if puff:
            c.raw({(ox + 13, oy + 12): '#E6F6F4', (ox + 14, oy + 11): '#FFFFFF', (ox + 12, oy + 11): '#E6F6F4'})
    elif view == 'up' and puff:
        c.raw({(ox + 13, oy + 13): '#E6F6F4', (ox + 14, oy + 12): '#FFFFFF'})


def thorga_extras(ch, c, view, ox, oy, p):
    """Snowflake-carved bracers on both forearms (over the sleeves)."""
    pass


def kara_extras(ch, c, view, ox, oy, p):
    """Thick gloves tucked into her belt (left hip)."""
    glove = ["gG", "gg", "g."]
    pal = {'g': '#8E5E3C', 'G': '#B07A50'}
    if view == 'down':
        _put(c, glove, pal, ox + 7, oy + 22)
    elif view == 'up':
        _put(c, glove, pal, ox + 15, oy + 22)


# custom heads (interior only; the outline is added)
BRAMBLE_HEADS = (['........................', '........................', '..........ssss..........', '........ssssssss........', '.......sssssssssk.......', '......ssfsssssfssk......', '......sssssssssskk......', '......gggssssgggkk......', '......gEgfssfgEgkk......', '......gggssssgggkk......', '......sfsssssssfkk......', '......sffffffffffk......', '.......sskkkkkkkk.......', '........kkkfkkkk........', '.........kfkkfk.........'],
                 ['................', '................', '.....ssss.......', '...ssssssss.....', '..sssfsssssss...', '..sssssssssssk..', '..ssfssssggggk..', '..ssssssgEEgsss.', '..sfsssssgggssss', '..ssssssssffffff', '...kssssssskkkk.', '....kkkkkkkk....', '.....kfkkfk.....', '......kkkk......'],
                 ['................', '................', '......ssss......', '....ssssssss....', '...sssssssssk...', '..sssssssssskk..', '..ssssssssssskk.', '..sssfssssfsskk.', '..ssssssssssskk.', '..ssssssssssskk.', '...sssssssssskk.', '....kkkkkkkkkk..', '.....kfkkfkkk...', '......kkkkkk....'])


def _bramble():
    pal = {'H': '#8E9A72', 'h': '#7A8662', 'j': '#5A6448', 'b': '#4A5440', 's': '#8E9A72', 'k': '#6E7A5A',
           'x': '#7A8662', 'f': '#4A5440', 'E': '#2B2230', 'e': '#2B2230', 'd': '#2B2230',
           'w': '#E8DCC0', 'W': '#E8DCC0', 'l': '#4A5440', 'g': '#D9A15A', 'f': '#5A6448'}
    # bald dome, heavy lids, tiny round spectacles (gold rims)
    heads = _heads([(8, 10, "gggsgggg"), (8, 11, "gEgssgEg")], [], [],
                   side_edits=[(10, 9, "ggg"), (10, 10, "gEg")])
    slots = dict(T='#7A8662', t='#5A6448', u='#4A5440', D='#E07A3A', L='#E07A3A', l='#E8DCC0',
                 A='#7A8662', a='#5A6448', g='#8E9A72', P='#6E7A5A', p='#4A5440', B='#5A6448', N='#3E4A3A')
    torsos = (["..tTTTTt..", ".tTTTTTTt.", "TDDtTTTtTT", "TTlDDTTtTT", "TTtTlDDtTT", "TTtTTTlDDT",
               "DDlDDDDlDD", "TTtTTTTtlT", "uuuuuuuulu", ".uu....uu."],
              ["..tTTTT...", ".tTTTTTT..", ".TTtTTtTDD", "TTtTTtTDlT", "TTtTTtDDTT", "TTtTTlDTTT",
               "DDlDDDDlDD", "TTtTTtTTlT", ".uuuuuuuuu", "..uuuu...."],
              _torsos()[2])
    return _make('Bramble', pal, slots, BRAMBLE_HEADS, torsos, extras=bramble_extras, reach=STAFF_REACH, weapon=staff, back_item=mossy_shell,
                 magic=('#FFFFFF', '#C8F07A', '#86A06A', '#557043'),
                 height=2, boots=4, front_outline=True)


def _coralie():
    pal = {'H': '#F6B0A8', 'h': '#E8807A', 'j': '#B85A5A', 's': '#8EC8C0', 'k': '#6EA8A0', 'x': '#E8A08C',
           'E': '#3FA7A0', 'e': '#1E6A66', 'b': '#B85A5A', 'F': '#3FA7A0', 'c': '#E8807A', 'P': '#F4EEE0'}
    # coral curls, fin ears, a coral circlet
    heads = _heads([(2, 9, "oFo"), (2, 10, "oFFo"), (19, 10, "oFFo"), (20, 9, "oFo"),
                    (9, 2, "cPc")],
                   [(0, 12, "hHj"), (0, 13, "hj")], [(2, 12, "hjhhjhhjhhjh"), (3, 13, "hjjhjjhjjh")],
                   side_edits=[(6, 8, "F")])
    slots = dict(T='#3B6B5A', t='#2A4E42', u='#1E3A30', D='#C8D8C8', L='#F4EEE0', l='#BFE3E0',
                 A='#8EC8C0', a='#6EA8A0', g='#8EC8C0', P='#8EC8C0', p='#6EA8A0', B='#8EC8C0', N='#5E9890')
    f, sd, b = _torsos()
    net = ["..DTDTDT..", ".DTDTDTDT.", "DTDtTTtDTD"]
    pearls = "LlLlLlLlLl"                                        # pearl belt
    torsos = tuple(net + t[3:6] + [pearls] + t[7:] for t in (f, sd, b))
    return _make('Coralie', pal, slots, heads, torsos, extras=coralie_extras, fore='#8EC8C0', reach=6, spell=water_bolt, weapon=coral_wand, back_item=mist_tank,
                 magic=('#FFFFFF', '#BFE3E0', '#7FC8E8', '#3FA7A0'))


def _thorga():
    pal = {'H': '#3A3A44', 'h': '#1E1E24', 'j': '#141418', 'b': '#141418', 's': '#7E8E72', 'k': '#5F6E57',
           'x': '#5F6E57', 'E': '#E8C860', 'e': '#B8942A', 'P': '#3A6EA8', 'w': '#F4EEE0'}
    # blue war paint across the eyes, two small lower tusks, a braid with bone rings
    heads = _heads([(7, 10, "PPPP"), (13, 10, "PPPP"), (10, 13, "w"), (13, 13, "w"), (12, 12, "f"),
                    (12, 13, "f")],
                   [(0, 12, "hj"), (0, 13, "hj"), (0, 14, "wj"), (0, 15, "hj"), (0, 16, "hj"), (0, 17, "w")],
                   [(7, 12, "hj"), (7, 13, "hj"), (7, 14, "ww"), (7, 15, "hj"), (7, 16, "hj"), (7, 17, "w")],
                   side_edits=[(11, 9, "PPP"), (13, 12, "w")])
    slots = dict(T='#5A3E2A', t='#4A3222', u='#3A2618', D='#E6E8EC', L='#3A2618', l='#B8BEC8',
                 A='#5A3E2A', a='#4A3222', g='#7E8E72', P='#3A2A1E', p='#2A1E14', B='#E6E8EC', N='#B8BEC8')
    torsos = _torsos()
    fur = ["FFFFFFFFFF", "FFfFFFfFFF"]
    torsos = tuple([fur + t[2:8] + ["FfFFfFFfFF", t[9]] for t in torsos])     # fur-trimmed hem
    slots.update(F='#E6E8EC', f='#B8BEC8')
    pal['f'] = '#B8C4A8'                                           # scar through the lip
    return _make('Thorga', pal, slots, heads, torsos, weapon=frost_axe, offhand=big_shield, boots=4,
                 fore='#C8D4E0',
                 height=1)


def _kara():
    pal = {'H': '#E0704A', 'h': '#B8442A', 'j': '#7A2A1A', 'b': '#7A2A1A', 's': '#E0A080', 'k': '#C07858',
           'x': '#D08068', 'E': '#3A8A4A', 'e': '#1E5A2A', 'G': '#D9A15A', 'g': '#BFE3E0', 'R': '#D9A15A'}
    # brass goggles on the forehead, a braided red beard with brass rings
    heads = _heads([(7, 3, "HjHjHjHjHjH"), (5, 4, "jH"), (17, 4, "Hj"),
                    (6, 6, "GgGGGGgGG"), (6, 13, "hhhhhhhhhhhh"), (7, 14, "hjhhRhhjhh"),
                    (8, 15, "ohhjhhjhho"), (9, 16, "ohRhhjo"), (10, 17, "ohhjo"), (11, 18, "oo")],
                   [], [], back_edits=[(3, 3, "HjHjHjHjHj")], side_edits=[(3, 3, "HjHjHjHjHj"),
                                                                           (9, 11, "hhhhhh"), (9, 12, "hhRhhk"), (10, 13, "hhhh"),
                                       (8, 6, "GGg")])
    slots = dict(T='#9C2A2A', t='#7A1E1E', u='#5A1414', D='#6E4C30', L='#4A3222', l='#D9A15A',
                 A='#9C2A2A', a='#7A1E1E', g='#2B2522', P='#4A3C34', p='#33291F', B='#6E7686', N='#4A505C')
    f, sd, b = _torsos()
    f = rpg._edit_rows(f, [(3, 4, "lDDl"), (3, 7, "DlDl")])        # riveted apron pockets
    sd = rpg._edit_rows(sd, [(8, 4, "Dl"), (8, 7, "lD")])
    return _make('Kara', pal, slots, heads, (f, sd, b), weapon=forge_hammer, height=-2, boots=4,
                 extras=kara_extras, fore='#2B2522')


def _ithiel():
    """Elf archivist, hood down (from Arc 7): long straight silver hair parted in the middle and
    falling past the shoulders, long pointed ears, a calm face with pale blue-grey eyes. Long grey
    robe over a moss-green tunic, the hood bunched round his neck, a silver leaf brooch."""
    half = [
        "........oooo",   # 0
        "......ooSSSS",   # 1
        ".....oSSSSQQ",   # 2
        "....oSSQQQQq",   # 3  centre parting
        "....oSQQQQQq",   # 4
        "...oSQQQQQqs",   # 5
        "...oSQQQQqss",   # 6
        "o..oSQQQqsss",   # 7  ear tip
        "oo.oSQQqsbbs",   # 8  brows
        "okooSQqsssss",   # 9
        "okkoSQqsllls",   # 10 lashes
        ".okoSQqsWEds",   # 11 eyes (two rows: catch-light, then the pale iris)
        "..ooSQQsEEds",   # 12
        "...oSQqsxsss",   # 13 blush; a thin braid down the inside of each lock
        "...oSQQoksss",   # 14 jaw
        "...oSQqqoooo",   # 15 chin
        "...oSQQo....",   # 16 hair over the shoulders
        "...oSQqo....",   # 17
        "....ooo.....",   # 18
    ]
    front = [r + r[::-1] for r in half]
    pal = {'S': '#EEF2F8', 'Q': '#C9D3DC', 'q': '#8C95A3', 's': '#ECE4DE', 'k': '#CDBFB8',
           'x': '#E8BCB4', 'b': '#9AA4B0', 'l': '#2B2230', 'W': '#FFFFFF', 'E': '#7E98B8', 'd': '#2E3A4C',
           'e': '#4E6680', 'w': '#FFFFFF', 'H': '#EEF2F8', 'h': '#C9D3DC', 'j': '#8C95A3'}
    # side and back: the hero's head in silver, long straight hair, the ear's point showing
    side = rpg._female_head(rpg.HEAD_SIDE, [(0, 12, "hhj"), (0, 13, "hhj"), (0, 14, "hhj"), (0, 15, "hhj"),
                                            (0, 16, "hj"), (0, 17, "hj")])
    side = rpg._edit_rows(side, [(3, 3, "o"), (3, 4, "oso"), (3, 5, "osso"), (4, 6, "osso"), (5, 7, "osks"),
                                 (6, 8, "okss"), (7, 9, "oks"), (7, 10, "ok")])
    back = [r + ".." for r in [               # straight silver hair to the shoulder blades
        "......HHHH......",
        "....hHHHHHHh....",
        "..hhHHHhhHHHhh..",
        ".hhHHhhhhhhHHhh.",
        ".hhHhhhhhhhhHhh.",
        "shhHhhjhhjhhHhhs",   # the ear tips poke through
        "shhHhhjhhjhhhHhs",
        "khhhhjhhhhjhhhhk",
        "khhhhjhhhhjhhhhk",
        ".hhhhjhhhhjhhhh.",
        ".hhhjhhhhhhjhhh.",
        ".hhhjhhhhhhjhhh.",
        ".hhhjhhhhhhjhhh.",
        "..hhjhhhhhhjhh..",
        "..hhjhhhhhhjhh..",
        "..hhhjhhhhjhhh..",
        "...hhjhhhhjhh...",
        "...hjhh..hhjh...",
        "....j......j....",
    ]]
    slots = dict(T='#5E6673', t='#474E59', u='#3B4049', D='#3E5A34', C='#DDE5EE', L='#344A2B',
                 l='#C9D3DC', A='#5E6673', a='#3B4049', g='#ECE4DE', P='#3B4049', p='#2E3238',
                 B='#6E4C30', N='#4A3222')
    torso_front = [
        ".tTTTTTTt.",     # the hood, bunched round the neck
        "tTTtDDtTTt",
        "TTTtDCtTTT",     # silver leaf brooch
        "TTtTDDTtTT",
        "TTtTDDTtTT",
        "TTtTDDTtTT",
        "LLLLlLLLLL",     # moss sash, silver clasp
        "TTtTTTTtTT",
        "TTtTTTTtTT",
        "TTtTTTTtTT",
    ]
    torso_side = [
        "..tTTTTt..",
        ".tTTTTTTt.",
        ".TTtTTTtDD",
        "TTtTTTTtDC",
        "TTtTTTTtDD",
        "TTtTTTTtDD",
        "LLLLLLLLLL",
        "TTtTTTTtTT",
        "TTtTTTTtTT",
        "TTtTTTTtTT",
    ]
    torso_back = [
        "tTTTTTTTTt",     # the hood lying on his back
        "TtTTTTTTtT",
        "TTtTTTTtTT",
        "TTTtTTtTTT",
        "TTTTttTTTT",
        "TTtTTTTtTT",
        "LLLLLLLLLL",
        "TTtTTTTtTT",
        "TTtTTTTtTT",
        "TTtTTTTtTT",
    ]
    return _make('Ithiel', pal, slots, (front, side, back), (torso_front, torso_side, torso_back),
                 extras=ithiel_extras, reach=3, spell=light_rune, weapon=quill, height=3,
                 magic=('#FFFFFF', '#FFF2C0', '#E6F0FF', '#C9D3DC'))

WREN = _wren()
BRAMBLE, CORALIE, THORGA, KARA, ITHIEL = _bramble(), _coralie(), _thorga(), _kara(), _ithiel()
COMPANIONS = [WREN, BRAMBLE, CORALIE, THORGA, KARA, ITHIEL]


def frames(ch, action, direction):
    return rpg.frames(ch, ch.name, action, direction)
