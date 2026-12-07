"""What the Arts put on the field: the Rally Banner, the Ballista Turret, the Clockwork Hound and
the Forge Golem.

Each is a creature sheet like the townsfolk's (`cast/beasts.py`): one block of rows per action,
one row per direction (down, left, right, up; left is right mirrored), its own frame size, its
feet on its anchor. The banner only stands facing the camera, so it has one row per action.
"""
import math

from hero.figure import Canvas, OUT
from hero.armory import GOLD, EMBER
from cast.beasts import Beast, blob, attach, _hash
from effects.arts import LIGHT

WOOD = ('#C08A5A', '#9A6A42', '#6E4A2E', '#4A3020')
IRON = ('#8A8A9A', '#6A6A78', '#4A4A56', '#33333C')
BRASS = ('#FFE9A0', '#E8B848', '#B8862C', '#7A5420')
STEEL = ('#F4F7FA', '#C9D3DC', '#A9B4C2', '#6E7686')
NAVY = ('#6A7ABE', '#4A5A9E', '#34407A', '#242C58')
LAVA = ('#FFE08A', '#FFB040', '#FF7A2A', '#C84A1A')
ROCK = ('#6A6A78', '#4A4A56', '#33333C', '#202026')


def shifted(cells, dx, dy):
    return {(x + dx, y + dy): c for (x, y), c in cells.items()}


def dissolve(cells, t, seed=0):
    """Keep a pixel while its hash is above t (0 keeps all, 1 none)."""
    return {q: c for q, c in cells.items() if _hash(q[0], q[1], seed) >= t}


def seg(cells, p0, p1, col, w=1):
    n = max(abs(p1[0] - p0[0]), abs(p1[1] - p0[1]), 1)
    for k in range(int(n * 2) + 1):
        t = k / (n * 2)
        x, y = p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t
        for d in range(w):
            cells[(math.floor(x + 0.5) + d, math.floor(y + 0.5))] = col
    return cells


def gear(cells, cx, cy, r, turn, col, hub):
    """A little gear: a disc, teeth that turn, a hub."""
    for y in range(int(cy - r - 2), int(cy + r + 3)):
        for x in range(int(cx - r - 2), int(cx + r + 3)):
            d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
            a = math.atan2(y + 0.5 - cy, x + 0.5 - cx) + turn
            if d <= r or (d <= r + 1.2 and math.cos(a * 4) > 0.3):
                cells[(x, y)] = hub if d <= r * 0.45 else col
    return cells


def ground_glow(glow, cx, cy, rx, col, alpha, gap=0, phase=0.0, squash=0.45):
    n = max(12, int(7 * rx))
    for k in range(n):
        if gap and (k // gap) % 2:
            continue
        a = 2 * math.pi * k / n + phase
        glow[(math.floor(cx + rx * math.cos(a) + 0.5), math.floor(cy + rx * squash * math.sin(a) + 0.5))] = (col, alpha)


def sparkle_glow(glow, x, y, col=LIGHT[0], tip=LIGHT[2], a=255, size=1):
    glow[(x, y)] = (col, a)
    for d in range(1, size + 1):
        for q in ((x + d, y), (x - d, y), (x, y + d), (x, y - d)):
            glow[q] = (tip, a)


# ---------------------------------------------------------------------------
# Rally Banner (Knight III): planted for 8 s, its aura ring round it
# ---------------------------------------------------------------------------
BW, BH, BAX, BAY = 48, 80, 24, 72


def _banner_cells(i, sway):
    """The pole, its lantern finial and the cloth (navy, gold trim, a gold lantern on it)."""
    pole, cloth = {}, {}
    for y in range(BAY - 52, BAY + 1):
        pole[(BAX - 1, y)] = WOOD[1]
        pole[(BAX, y)] = WOOD[2]
    for x in range(BAX - 11, BAX + 11):                 # the crossbar
        pole[(x, BAY - 47)] = WOOD[1]
        pole[(x, BAY - 46)] = WOOD[3]
    for (x, y), col in (((BAX - 1, BAY - 55), GOLD[1]), ((BAX, BAY - 55), GOLD[2]), ((BAX - 2, BAY - 54), GOLD[1]),
                        ((BAX + 1, BAY - 54), GOLD[2]), ((BAX - 1, BAY - 54), LIGHT[1]), ((BAX, BAY - 54), LIGHT[2]),
                        ((BAX - 1, BAY - 53), GOLD[2]), ((BAX, BAY - 53), GOLD[2])):
        pole[(x, y)] = col
    top, bottom = BAY - 45, BAY - 20
    for y in range(top, bottom + 1):
        t = (y - top) / (bottom - top)
        dx = round(math.sin(t * 3.0 + sway) * 2.2 * t)
        for x in range(BAX - 10, BAX + 10):
            # the swallow-tail: a V cut out of the bottom
            if y > bottom - 6 and abs(x - BAX + 0.5) < (y - (bottom - 6)) * 1.1:
                continue
            edge = x in (BAX - 10, BAX + 9) or y == top
            slope = math.cos(t * 3.0 + sway + (x - BAX) * 0.25)
            col = GOLD[1] if edge else NAVY[0] if slope > 0.6 else NAVY[1] if slope > -0.2 else NAVY[2]
            cloth[(x + dx, y)] = col
    # the lantern on the cloth
    lx, ly = BAX - 1, BAY - 37
    emblem = ["..GG..", ".GLLG.", "GLWWLG", "GLWWLG", ".GLLG.", "..GG.."]
    pal = {'G': GOLD[2], 'L': GOLD[1], 'W': LIGHT[1]}
    for j, row in enumerate(emblem):
        t = (ly + j - top) / (bottom - top)
        dx = round(math.sin(t * 3.0 + sway) * 2.2 * t)
        for k, ch in enumerate(row):
            if ch != '.':
                cloth[(lx - 2 + k + dx, ly + j)] = pal[ch]
    return pole, cloth


def _banner(view, action, i):
    c = Canvas()
    glow = {}
    shadow = (BAX, BAY, 6, 2)
    if action == 'plant':
        drop = (-34, -12, 0, 0, 0, 0)[i]
        sway = (0.0, 0.4, 1.6, 2.4, 3.0, 3.6)[i]
        pole, cloth = _banner_cells(i, sway)
        c.part(shifted(pole, 0, drop))
        c.part(shifted(cloth, 0, drop))
        if i <= 1:                                      # streaks above it as it falls
            for x in (BAX - 6, BAX + 6):
                for y in range(BAY - 75 + drop, BAY - 60 + drop):
                    if 0 <= y:
                        glow[(x, y)] = (LIGHT[1], 120)
        if i >= 2:                                      # the thunk: a flash and the aura opening
            r = (6, 12, 17, 20)[i - 2]
            ground_glow(glow, BAX, BAY, r, LIGHT[2] if i < 4 else GOLD[1], 230)
            if i == 2:
                for k in range(6):
                    a = math.pi * (1 + k / 5)
                    glow[(round(BAX + 7 * math.cos(a)), round(BAY - 1 + 3 * math.sin(a)))] = ('#C8BCA8', 220)
    elif action == 'wave':
        pole, cloth = _banner_cells(i, 3.6 + i * math.pi / 3)
        c.part(pole)
        c.part(cloth)
        ground_glow(glow, BAX, BAY, 20, GOLD[1], 220, gap=3, phase=i * math.pi / 9)
        ground_glow(glow, BAX, BAY, 14, LIGHT[1], 110, gap=2, phase=-i * math.pi / 9)
        for k in range(4):                              # motes rising off the ring
            a = 2 * math.pi * k / 4 + 0.6
            h = ((i + k * 3) % 6) * 4
            sparkle_glow(glow, round(BAX + 18 * math.cos(a)), round(BAY + 8 * math.sin(a) - h), a=255 - h * 8,
                         size=0 if (i + k) % 3 else 1)
    else:                                               # fade
        t = i / 5
        pole, cloth = _banner_cells(i, 3.6 + i * 0.8)
        c.part(pole)
        c.part(cloth)
        c.px = dissolve(c.px, t * 0.9, 1)
        ground_glow(glow, BAX, BAY, 20 + i, GOLD[1], 200 - i * 35, gap=2)
        for k in range(6):
            sparkle_glow(glow, BAX - 9 + (k * 7) % 19, BAY - 20 - (k * 11) % 30 - i * 3, a=230 - i * 30, size=0)
        if i == 5:
            c.px = {}
    return c.px, glow, shadow if action != 'fade' or i < 4 else None


RALLY_BANNER = Beast('Rally Banner', _banner, [('plant', 6), ('wave', 6), ('fade', 6)], dirs=('down',),
                     size=(BW, BH), anchor=(BAX, BAY))


# ---------------------------------------------------------------------------
# Ballista Turret (Artificer II): fires piercing bolts for 12 s
# ---------------------------------------------------------------------------
TW, TH, TAX, TAY = 48, 48, 24, 42


def _turret_parts(view, loaded=1.0, released=False):
    """legs, body, bow (arms, string, bolt) for one view."""
    legs, body, bow, bolt = {}, {}, {}, {}
    hub = (TAX - 0.5, TAY - 11)
    for foot in ((TAX - 10, TAY), (TAX + 9, TAY), (TAX - 0.5, TAY - 3)):
        seg(legs, hub, foot, WOOD[1])
        seg(legs, (hub[0] + 1, hub[1]), (foot[0] + 1, foot[1]), WOOD[2])
    body.update(blob(TAX, TAY - 14, 6.5, 4.5, IRON))
    for x in range(TAX - 6, TAX + 6):
        if (x, TAY - 14) in body:
            body[(x, TAY - 14)] = BRASS[1]
    body.update(gear({}, TAX + 4, TAY - 13, 1.6, 0, BRASS[2], BRASS[0]))
    if view == 'right':
        body.update(blob(TAX + 2, TAY - 18, 8, 2.2, WOOD))             # the stock
        fx = TAX + 9
        bend = 0 if released else 2
        seg(bow, (fx, TAY - 27), (fx + 1, TAY - 18), STEEL[2])
        seg(bow, (fx + 1, TAY - 18), (fx, TAY - 9), STEEL[3])
        bow[(fx - 1, TAY - 27)] = STEEL[1]
        bow[(fx - 1, TAY - 9)] = STEEL[3]
        nock = fx - (1 if released else 9 - bend)
        seg(bow, (fx - 1, TAY - 27), (nock, TAY - 18), '#E6E0D0')
        seg(bow, (fx - 1, TAY - 9), (nock, TAY - 18), '#E6E0D0')
        if loaded > 0:
            tip = nock + 14 * loaded
            seg(bolt, (nock, TAY - 18), (tip - 2, TAY - 18), WOOD[1])
            bolt.update({(round(tip) - 2, TAY - 19): STEEL[1], (round(tip) - 2, TAY - 17): STEEL[2],
                         (round(tip) - 1, TAY - 18): STEEL[0], (round(tip), TAY - 18): STEEL[0]})
    else:
        y = TAY - 18 if view == 'down' else TAY - 19
        body.update(blob(TAX, y + 1, 2.4, 3.5, WOOD))
        for side in (-1, 1):
            seg(bow, (TAX + side * 2, y), (TAX + side * 10, y - 2), STEEL[2])
            seg(bow, (TAX + side * 10, y - 2), (TAX + side * 13, y - 5), STEEL[3])
        pull = 0 if released else (-4 if view == 'down' else 4)
        for side in (-1, 1):
            seg(bow, (TAX + side * 13, y - 5), (TAX, y + pull), '#E6E0D0')
        if loaded > 0:
            if view == 'down':                         # pointing at us: a short shaft, the tip lowest
                seg(bolt, (TAX, y - 4), (TAX, y + 2), WOOD[1])
                bolt.update({(TAX, y + 3): STEEL[0], (TAX - 1, y + 2): STEEL[2], (TAX + 1, y + 2): STEEL[2]})
            else:                                       # pointing away: up the screen
                seg(bolt, (TAX, y + 3), (TAX, y - 7), WOOD[1])
                bolt.update({(TAX, y - 8): STEEL[0], (TAX - 1, y - 7): STEEL[2], (TAX + 1, y - 7): STEEL[2]})
    return legs, body, bow, bolt


def _turret(view, action, i):
    c = Canvas()
    glow = {}
    shadow = (TAX, TAY, 11, 3)
    loaded, released, shake, show = 1.0, False, 0, ('legs', 'body', 'bow', 'bolt')
    lift = {'legs': 0, 'body': 0, 'bow': 0}
    if action == 'build':
        show = (('legs',), ('legs',), ('legs', 'body'), ('legs', 'body', 'bow'), ('legs', 'body', 'bow', 'bolt'),
                ('legs', 'body', 'bow', 'bolt'))[i]
        lift = {'legs': (-8, 0, 0, 0, 0, 0)[i], 'body': (0, 0, -5, 0, 0, 0)[i], 'bow': (0, 0, 0, -4, 0, 0)[i]}
        loaded = (0, 0, 0, 0, 0.6, 1)[i]
        if i in (1, 2, 3, 4):                           # sparks where the parts go together
            for k in range(3):
                sparkle_glow(glow, TAX - 8 + ((k * 9 + i * 5) % 17), TAY - 10 - ((k * 5 + i * 3) % 12),
                             LIGHT[0], BRASS[1], 240)
        if i == 1:
            ground_glow(glow, TAX, TAY, 11, '#C8BCA8', 200, gap=2)
    elif action == 'idle':
        loaded = 1.0
    elif action == 'fire':
        released = i in (0, 1)
        loaded = (0, 0, 0.5, 1)[i]
        shake = (0, -1, 0, 0)[i]
        if i == 0:
            fx = {'right': (TAX + 20, TAY - 18), 'down': (TAX, TAY - 10), 'up': (TAX, TAY - 30)}[view]
            for k in range(6):
                a = 2 * math.pi * k / 6
                glow[(round(fx[0] + 3 * math.cos(a)), round(fx[1] + 2 * math.sin(a)))] = (EMBER[1], 230)
            glow[fx] = (LIGHT[0], 255)
    else:                                               # break
        loaded = 0
        shake = (1, 0, 0, 0, 0, 0)[i]
        show = (('legs', 'body', 'bow'), ('legs', 'body'), ('legs', 'body'), ('legs', 'body'), ('legs',), ())[i]
        lift = {'legs': (0, 0, 2, 3, 4, 4)[i], 'body': (0, 2, 5, 9, 9, 9)[i], 'bow': 0}
        for k in range(3 if i < 5 else 2):              # smoke
            r = 2 + i * 0.7
            cx, cy = TAX - 6 + k * 6, TAY - 14 - i * 3 - k
            for y in range(int(cy - r), int(cy + r) + 1):
                for x in range(int(cx - r), int(cx + r) + 1):
                    if math.hypot(x - cx, y - cy) <= r:
                        glow[(x, y)] = ('#9A92A8', max(40, 170 - i * 25))
        if 1 <= i <= 3:                                 # gears flying off
            for k, (dx, dy) in enumerate(((-9, -16), (10, -14), (3, -22))):
                gx, gy = TAX + dx * (0.5 + i * 0.4), TAY + dy + i * i * 1.5
                for q, col in gear({}, gx, gy, 1.2, i, BRASS[1], BRASS[3]).items():
                    c.px[q] = col
    legs, body, bow, bolt = _turret_parts(view, loaded, released)
    dx = shake if view != 'right' else shake
    if 'legs' in show:
        if action == 'break' and i >= 2:                # splayed, fallen over
            legs = {(x + (x - TAX) // 3, y + lift['legs']): col for (x, y), col in legs.items() if y + lift['legs'] <= TAY}
            c.part(legs)
        else:
            c.part(shifted(legs, dx, lift['legs']))
    if view == 'up':
        order = ('bolt', 'body', 'bow')
    else:
        order = ('body', 'bolt', 'bow') if view == 'down' else ('body', 'bow', 'bolt')
    parts = {'body': body, 'bow': bow, 'bolt': bolt}
    for k in order:
        if k in show and parts[k]:
            dy = lift['body'] if k in ('body', 'bolt') else lift['bow'] + lift['body']
            c.part(shifted(parts[k], dx, dy))
    if action == 'idle' or (action == 'build' and i == 5):          # its ember eye blinking
        glow[(TAX - 3, TAY - 15)] = (EMBER[1], 255 if i % 2 == 0 else 150)
    return c.px, glow, shadow if not (action == 'break' and i == 5) else None


BALLISTA_TURRET = Beast('Ballista Turret', _turret, [('build', 6), ('idle', 4), ('fire', 4), ('break', 6)],
                        size=(TW, TH), anchor=(TAX, TAY))
# where its bolt leaves, per direction (x, y in the cell): the game flies a ballista-bolt from here
TURRET_SPAWN = {'down': (TAX, TAY - 10), 'left': (2 * TAX - 1 - (TAX + 19), TAY - 18),
                'right': (TAX + 19, TAY - 18), 'up': (TAX, TAY - 29)}


# ---------------------------------------------------------------------------
# Clockwork Hound (Artificer III): a brass hound for 15 s; its bites Burn
# ---------------------------------------------------------------------------
HW, HH, HAX, HAY = 48, 40, 24, 35


def _leg(cells, x, top, lift, dx, col):
    seg(cells, (x, top), (x + dx * 0.5, top + 3 - lift * 0.5), col)
    seg(cells, (x + dx * 0.5, top + 3 - lift * 0.5), (x + dx, HAY - lift), col)
    cells[(round(x + dx), round(HAY - lift))] = IRON[3]


def _hound(view, action, i):
    c = Canvas()
    glow = {}
    shadow = (HAX, HAY, 10, 2)
    bob, lunge, jaw, sit, lit, turn = 0, 0, 0, 0, True, i * 0.8
    stride = [0] * 4
    if action == 'run':
        ph = 2 * math.pi * i / 6
        stride = [2.5 * math.sin(ph), 2.5 * math.sin(ph + math.pi), 2.5 * math.sin(ph + 0.6),
                  2.5 * math.sin(ph + math.pi + 0.6)]
        bob = round(abs(math.sin(ph)) * -1.2)
        turn = i * 1.4
    elif action == 'idle':
        bob = (0, 0, 1, 0)[i]
    elif action == 'bite':
        lunge, jaw, bob = (0, 2, 3, 1, 0)[i], (0, 2, 0, 0, 0)[i], (1, 0, 0, 0, 0)[i]
        if i == 2:
            for k in range(5):                          # Burn: embers off the snap
                a = 2 * math.pi * k / 5
                q = {'right': (HAX + 15, HAY - 11), 'down': (HAX, HAY - 2), 'up': (HAX, HAY - 21)}[view]
                glow[(round(q[0] + 3 * math.cos(a)), round(q[1] + 2 * math.sin(a)))] = (EMBER[1], 240)
                glow[q] = (EMBER[0], 255)
    elif action == 'wind':
        lit = i >= 3
        sit = (3, 3, 2, 1, 0, 0)[i]
        turn = i * 2.2
    elif action == 'wind-down':
        lit = i < 2
        sit = (0, 1, 2, 3, 3, 3)[i]
        turn = (6, 6.4, 6.6, 6.6, 6.6, 6.6)[i]
    y0 = HAY + bob + sit
    legs, body, head = {}, {}, {}
    if view == 'right':
        fx = lunge
        for k, (x, dx) in enumerate(((HAX + 5, 1), (HAX + 2, 1), (HAX - 6, -1), (HAX - 9, -1))):
            col = IRON[2] if k % 2 else IRON[1]
            st = stride[k] if action == 'run' else 0
            if sit and k >= 2:
                _leg(legs, x, y0 - 6, 0, -2, col)
            else:
                _leg(legs, x + fx * (k < 2), y0 - 6 + sit, max(0, -st), st + dx * 0.5, col)
        body.update(blob(HAX - 2 + fx * 0.5, y0 - 9, 8.5, 3.8, BRASS))
        body.update(gear({}, HAX - 3 + fx * 0.5, y0 - 9, 1.8, turn, BRASS[2], BRASS[0]))
        seg(body, (HAX - 10, y0 - 10), (HAX - 14, y0 - 14 + (i % 2)), IRON[1])      # the tail
        hx = HAX + 7 + fx
        head.update(blob(hx, y0 - 13, 4, 3.2, BRASS))
        for x in range(hx + 2, hx + 6):                                            # the snout
            head[(x, y0 - 13)] = BRASS[1]
            head[(x, y0 - 12)] = BRASS[2]
        head[(hx + 6, y0 - 13)] = IRON[3]                                         # the nose
        for x in range(hx + 1, hx + 6):                                            # the jaw
            head[(x, y0 - 11 + jaw)] = IRON[1]
        if jaw:
            for x in range(hx + 3, hx + 6):
                head[(x, y0 - 11)] = '#5A2A20'
        for k in range(3):                                                         # the ear: an iron fin
            head[(hx - 2 + k, y0 - 17 + k)] = IRON[1] if k else IRON[2]
            head[(hx - 2 + k, y0 - 18 + k)] = IRON[0]
        eyes = [(hx + 1, y0 - 14)]
        key = (HAX - 3, y0 - 13)
        c.part(legs)
        c.part(body)
        attach(c, head)
    else:
        front = view == 'down'
        ly = y0 - 5
        for k, (x, d) in enumerate(((HAX - 4, -1), (HAX + 3, 1), (HAX - 6, -1), (HAX + 5, 1))):
            st = stride[k] if action == 'run' else 0
            top = ly - (2 if k >= 2 else 0)
            lift = max(0, st) * 0.8
            if (sit or front) and k >= 2:      # facing us the back legs are hidden behind him
                continue
            seg(legs, (x, top), (x, HAY - lift - (0 if k < 2 else 1)), IRON[1] if k < 2 else IRON[2])
        body.update(blob(HAX - 0.5, y0 - (12 if front else 10), 5.5, 4.5, BRASS))
        if front:
            body.update(gear({}, HAX + 4, y0 - 12, 1.4, turn, BRASS[2], BRASS[0]))
            hy = y0 - 9 + lunge
            head.update(blob(HAX - 0.5, hy, 4.5, 3.6, BRASS))
            for x in range(HAX - 2, HAX + 2):                                      # the snout and nose
                head[(x, hy + 2)] = BRASS[2]
                head[(x, hy + 3 + jaw)] = IRON[1]
            head[(HAX - 1, hy + 1)] = IRON[3]
            head[(HAX, hy + 1)] = IRON[3]
            if jaw:
                for x in range(HAX - 2, HAX + 2):
                    head[(x, hy + 3)] = '#5A2A20'
            for side in (-1, 1):                                                   # the ears: iron fins
                for k in range(3):
                    head[(HAX - 1 + side * (3 + k) + (side > 0), hy - 3 - k)] = IRON[1] if k < 2 else IRON[0]
            eyes = [(HAX - 3, hy - 1), (HAX + 2, hy - 1)]
            key = (HAX - 1, y0 - 16)
            c.part(legs)
            c.part(body)
            c.part(head)                # outlined all round, so the face stands off the body
        else:
            hy = y0 - 15 - lunge
            head.update(blob(HAX - 0.5, hy, 4.0, 3.0, BRASS))
            for side in (-1, 1):
                for k in range(3):
                    head[(HAX - 1 + side * (3 + k) + (side > 0), hy - 2 - k)] = IRON[1] if k < 2 else IRON[0]
            c.part(head)
            c.part(legs)
            c.part(body)
            seg(c.px, (HAX - 1, y0 - 7), (HAX - 1 + (1 if i % 2 else -1), y0 - 3), IRON[1])   # the tail
            eyes = []
            key = (HAX - 1, y0 - 13)
    # the wind-up key on its back: a stem and a bow that turns
    kx, ky = key
    w = abs(math.cos(turn)) * 1.6 + 0.4
    kc = {(kx, ky): IRON[2], (kx, ky - 1): IRON[2]}
    for x in range(round(kx - w), round(kx + w) + 1):
        kc[(x, ky - 2)] = BRASS[1] if abs(x - kx) < w - 0.5 else BRASS[2]
    attach(c, kc)
    for q in eyes:
        c.px[q] = EMBER[0] if lit else IRON[3]
        c.px[(q[0] + 1, q[1])] = EMBER[1] if lit else IRON[3]
    if action == 'wind':
        if i <= 1:
            px_ = dissolve(c.px, (0.75, 0.4)[i], 5)
            c.px = px_
            for k in range(4):
                sparkle_glow(glow, HAX - 9 + (k * 7) % 19, HAY - 6 - (k * 5) % 14, LIGHT[0], BRASS[1], 240)
        if i == 4:
            for k in range(4):
                glow[(kx - 1 + k % 2, ky - 5 - k)] = ('#E6E6EE', 180 - k * 30)
    if action == 'wind-down' and i >= 3:
        c.px = dissolve(c.px, (0.2, 0.55, 0.9)[i - 3], 7)
        for k in range(5):
            sparkle_glow(glow, HAX - 10 + (k * 9) % 21, HAY - 4 - (k * 7) % 16 - (i - 3) * 2, LIGHT[0], BRASS[1],
                         230 - (i - 3) * 50, 0)
    if action == 'run' and i % 3 == 0:                  # steam from the vent
        sx, sy = (HAX - 7, y0 - 16) if view == 'right' else (HAX, y0 - 20)
        for k in range(3):
            glow[(sx - k, sy - k)] = ('#E6E6EE', 170 - k * 40)
    return c.px, glow, shadow if not (action == 'wind-down' and i == 5) else None


CLOCKWORK_HOUND = Beast('Clockwork Hound', _hound,
                        [('wind', 6), ('idle', 4), ('run', 6), ('bite', 5), ('wind-down', 6)],
                        size=(HW, HH), anchor=(HAX, HAY))


# ---------------------------------------------------------------------------
# Forge Golem (Artificer Affinity, Dwarves): a small Forge Warden for 15 s
# ---------------------------------------------------------------------------
GW, GH, GAX, GAY = 64, 64, 32, 56


def _seam(cells, pts, hot):
    lit = {}
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for k in range(n + 1):
            q = (round(x0 + (x1 - x0) * k / n), round(y0 + (y1 - y0) * k / n))
            if q in cells:
                lit[q] = LAVA[0] if hot and k % 2 == 0 else LAVA[1] if k % 3 else LAVA[2]
    cells.update(lit)


def _golem_parts(view, i, arms_up=0, slam=False, bob=0, step=0):
    """Its parts, back to front: [(name, cells)]."""
    y = GAY + bob
    hot = i % 4 in (1, 2)
    parts = []
    if view == 'right':
        legs = [blob(GAX - 3 + step, GAY - 4 - max(0, step), 4, 4.5, ROCK, seed=1),
                blob(GAX + 3 - step, GAY - 4 - max(0, -step), 4, 4.5, ROCK, seed=2)]
        torso = blob(GAX, y - 17, 9, 9.5, ROCK, seed=3)
        _seam(torso, [(GAX - 5, y - 24), (GAX - 1, y - 18), (GAX - 3, y - 11)], hot)
        _seam(torso, [(GAX - 1, y - 18), (GAX + 4, y - 15)], hot)
        head = blob(GAX + 5, y - 28, 4.5, 4, ROCK, seed=4)
        if slam:
            arm = blob(GAX + 8, y - 12, 3.5, 5, ROCK, seed=5)
            fist = blob(GAX + 13, GAY - 3, 4.5, 3.5, ROCK, seed=6)
        else:
            ay = y - 14 - arms_up * 9
            arm = blob(GAX + 2, ay, 3.5, 7, ROCK, seed=5)
            fist = blob(GAX + 3 + arms_up, ay + 8 - arms_up * 12, 4.5, 3.5, ROCK, seed=6)
        parts = [('legs', legs[0]), ('legs2', legs[1]), ('torso', torso), ('head', head), ('arm', arm), ('fist', fist)]
        eyes = [(GAX + 7, y - 29)]
    else:
        front = view == 'down'
        legs = [blob(GAX - 6, GAY - 4 - max(0, step), 4.5, 4.5, ROCK, seed=1),
                blob(GAX + 5, GAY - 4 - max(0, -step), 4.5, 4.5, ROCK, seed=2)]
        torso = blob(GAX - 0.5, y - 17, 11, 9.5, ROCK, seed=3)
        _seam(torso, [(GAX - 6, y - 23), (GAX - 1, y - 17), (GAX + 5, y - 22)], hot)
        _seam(torso, [(GAX - 1, y - 17), (GAX - 2, y - 10)], hot)
        head = blob(GAX - 0.5, y - 28 + (0 if front else 2), 5, 4, ROCK, seed=4)
        arms, fists = [], []
        for side in (-1, 1):
            ax = GAX - 0.5 + side * 13
            if slam:
                arms.append(blob(ax - side * 3, y - 12, 4, 4.5, ROCK, seed=5 + side))
                fists.append(blob(GAX - 0.5 + side * 6, GAY + (2 if front else -12), 5, 3.5, ROCK, seed=7 + side))
            else:
                ay = y - 17 - arms_up * 10
                arms.append(blob(ax, ay, 4, 7, ROCK, seed=5 + side))
                fists.append(blob(ax + (0 if arms_up < 1 else -side * 4), ay + 8 - arms_up * 13, 5, 3.5, ROCK,
                                  seed=7 + side))
        if front:
            parts = [('legs', legs[0]), ('legs2', legs[1]), ('torso', torso), ('head', head)]
            if slam:
                parts += [('arm', arms[0]), ('arm2', arms[1]), ('fist', fists[0]), ('fist2', fists[1])]
            else:
                parts = [('arm', arms[0]), ('arm2', arms[1])] + parts + [('fist', fists[0]), ('fist2', fists[1])]
            eyes = [(GAX - 3, y - 29), (GAX + 2, y - 29)]
        else:
            parts = [('head', head)]
            if slam:
                parts += [('fist', fists[0]), ('fist2', fists[1])]
            parts += [('legs', legs[0]), ('legs2', legs[1]), ('arm', arms[0]), ('arm2', arms[1]), ('torso', torso)]
            if not slam:
                parts += [('fist', fists[0]), ('fist2', fists[1])]
            vent = {}
            for x in range(GAX - 3, GAX + 3):          # the forge vent on its back
                for yy in range(y - 21, y - 17):
                    vent[(x, yy)] = LAVA[1] if (x + yy) % 2 else LAVA[2]
            parts.append(('vent', vent))
            eyes = []
    return parts, eyes


def _golem(view, action, i):
    c = Canvas()
    glow = {}
    shadow = (GAX, GAY, 15, 3)
    arms_up, slam, bob, step, sink, broken = 0, False, 0, 0, 0, 0
    if action == 'idle':
        bob = (0, 0, 1, 1)[i]
    elif action == 'walk':
        step = round(2 * math.sin(2 * math.pi * i / 6))
        bob = -abs(step) // 2
    elif action == 'smash':
        arms_up, slam = (0.5, 1, 0, 0, 0, 0.2)[i], i in (2, 3, 4)
        bob = (0, -1, 2, 2, 1, 0)[i]
    elif action == 'rise':
        sink = (40, 30, 19, 9, 2, 0)[i]
    elif action == 'crumble':
        broken = i
    parts, eyes = _golem_parts(view, i, arms_up, slam, bob, step)
    for name, cells in parts:
        if broken:
            # parts drop to the ground, the higher ones further; then they crack apart
            ys = [q[1] for q in cells] or [GAY]
            fall = min(GAY - max(ys), broken * 4)
            spread = {'arm': -1, 'fist': -1, 'arm2': 1, 'fist2': 1, 'head': 1}.get(name, 0) * broken
            cells = shifted(cells, spread * 2 if view != 'right' else spread, fall)
            if broken >= 3:
                cells = dissolve(cells, (broken - 2) * 0.24, 11)
        if sink:
            cells = {q: v for q, v in shifted(cells, 0, sink).items() if q[1] <= GAY}
        if not cells:
            continue
        if name == 'vent':
            c.raw(cells)
        elif name.startswith('fist') or name.startswith('arm') or name == 'head':
            attach(c, cells)
        else:
            c.part(cells)
    lit = action != 'crumble' or i < 2
    for q in eyes:
        q = (q[0], q[1] + sink + (broken * 4 if broken else 0))
        if q[1] <= GAY and q in c.px:
            c.px[q] = LAVA[0] if lit else ROCK[3]
            if lit:
                glow[(q[0] + 1, q[1])] = (LAVA[1], 140)
    if action == 'rise':                                # the molten pool it climbs out of
        r = (12, 15, 15, 13, 10, 0)[i]
        if r:
            for y in range(GAY - 4, GAY + 5):
                for x in range(GAX - r - 1, GAX + r + 2):
                    d = ((x - GAX) / r) ** 2 + ((y - GAY) / (r * 0.35)) ** 2
                    if d <= 1 and (x, y) not in c.px:
                        glow[(x, y)] = (LAVA[1] if d < 0.4 else LAVA[2] if d < 0.8 else LAVA[3], 230)
        if i == 5:
            for k in range(4):
                sparkle_glow(glow, GAX - 12 + k * 8, GAY - 30 - (k % 2) * 6, LAVA[0], LAVA[1], 230, 0)
    if action == 'smash' and i in (2, 3, 4):            # the blow: an ember burst and cracks in front
        o = {'down': (GAX, GAY + 3), 'right': (GAX + 14, GAY - 1), 'up': (GAX, GAY - 12)}[view]
        t = i - 2
        for k in range(10):
            a = 2 * math.pi * k / 10
            r = 4 + t * 5
            glow[(round(o[0] + r * math.cos(a)), round(o[1] + r * 0.45 * math.sin(a)))] = \
                (LAVA[0] if t == 0 else LAVA[1] if t == 1 else LAVA[2], 255 - t * 60)
        for k in range(5):
            a = math.pi * (0.1 + 0.2 * k) + (math.pi if view == 'up' else 0)
            for j in range(1, 3 + t * 2):
                glow[(round(o[0] + j * 2 * math.cos(a)), round(o[1] + j * math.sin(a)))] = (LAVA[2], 230)
        if t < 2:
            for k in range(6):
                sparkle_glow(glow, round(o[0] - 8 + k * 3), round(o[1] - 4 - t * 4 - (k % 3) * 3), LAVA[0], LAVA[1],
                             240, 0)
    if action == 'crumble' and 1 <= i <= 5:             # embers and smoke rising off the rubble
        for k in range(5):
            glow[(GAX - 10 + k * 5, GAY - 4 - i * 3 - (k % 2) * 4)] = (LAVA[1], 230 - i * 35)
            r = 1.5 + i * 0.6
            cx, cy = GAX - 8 + k * 4, GAY - 10 - i * 4
            if k % 2 == 0:
                for y in range(int(cy - r), int(cy + r) + 1):
                    for x in range(int(cx - r), int(cx + r) + 1):
                        if math.hypot(x - cx, y - cy) <= r and (x, y) not in c.px:
                            glow[(x, y)] = ('#8A8494', 160 - i * 25)
    if action == 'walk' and step and i % 3 == 1:
        glow[(GAX - 8 * (1 if step > 0 else -1), GAY)] = ('#C8BCA8', 200)
    return c.px, glow, shadow if action != 'rise' or i >= 3 else None


FORGE_GOLEM = Beast('Forge Golem', _golem, [('rise', 6), ('idle', 4), ('walk', 6), ('smash', 6), ('crumble', 6)],
                    size=(GW, GH), anchor=(GAX, GAY))

SUMMONS = [RALLY_BANNER, BALLISTA_TURRET, CLOCKWORK_HOUND, FORGE_GOLEM]
