"""What the Arts put on the field: the Ballista Turret and the Forge Golem.

Each is a creature sheet like the townsfolk's (`cast/beasts.py`): one block of rows per action,
one row per direction (down, left, right, up; left is right mirrored), its own frame size, its
feet on its anchor.
"""
import math

from hero.figure import Canvas, OUT
from hero.armory import EMBER
from cast.beasts import Beast, blob, attach, _hash
from effects.arts import LIGHT

WOOD = ('#C08A5A', '#9A6A42', '#6E4A2E', '#4A3020')
IRON = ('#8A8A9A', '#6A6A78', '#4A4A56', '#33333C')
BRASS = ('#FFE9A0', '#E8B848', '#B8862C', '#7A5420')
STEEL = ('#F4F7FA', '#C9D3DC', '#A9B4C2', '#6E7686')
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

SUMMONS = [BALLISTA_TURRET, FORGE_GOLEM]
