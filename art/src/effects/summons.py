"""What the Arts put on the field: the Ballista Turret as it was (handdrawn/forge.py draws the one in use).

Each is a creature sheet like the townsfolk's (`cast/beasts.py`): one block of rows per action,
one row per direction (down, left, right, up; left is right mirrored), its own frame size, its
feet on its anchor.
"""
import math

from hero.figure import Canvas
from hero.armory import EMBER
from cast.beasts import Beast, blob
from effects.arts import LIGHT

WOOD = ('#C08A5A', '#9A6A42', '#6E4A2E', '#4A3020')
IRON = ('#8A8A9A', '#6A6A78', '#4A4A56', '#33333C')
BRASS = ('#FFE9A0', '#E8B848', '#B8862C', '#7A5420')
STEEL = ('#F4F7FA', '#C9D3DC', '#A9B4C2', '#6E7686')


def shifted(cells, dx, dy):
    return {(x + dx, y + dy): c for (x, y), c in cells.items()}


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


SUMMONS = [BALLISTA_TURRET]
