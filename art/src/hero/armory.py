"""The hero's class weapons: a stance (how he holds and swings it) per weapon type, and the 21
weapon bases drawn on it (items.md section 3), plus the plain sword he starts with.

A stance is the hero's body animation for one weapon type: the same 4-direction sheet, actions,
frame counts and anchor as figure.py. A weapon is drawn on its own layers over that body: `back`
(behind him) and `front` (in front of him, with its slashes, arrows and spells), so the game puts
any weapon of the type in his hands: weapon back, body, hair, weapon front.

Poses are figure.py's: the main (right) hand is placed from its shoulder by a pose name per view
(hand offset, weapon direction, length), and the off (left) hand holds the shield, the second
dagger or the bow, or grips a two-handed weapon further down the haft. Facing down the arms are
laid out with the weapon hand on the viewer's right and mirrored into his right hand; facing up the
whole frame is mirrored, as in figure.py.
"""
import math

from hero import figure
from hero.figure import (Canvas, Pose, GX, GY, AX, AY, OUT, SWORD_POSES, REST_POSES, FRONT_AXIS, _sword, _arc,
                 _sparkle, _grid, _limb, _darken, ATTACK_STEPS, RUN_ATTACK_STEPS, _idle, _run, _hurt, _death)


# ---------------------------------------------------------------------------
# Drawing along a weapon: a = steps along it from a point, k = steps across it
# ---------------------------------------------------------------------------
def unit(d):
    m = max(abs(d[0]), abs(d[1]))
    return d[0] / m, d[1] / m


def at(o, u, a, k=0.0):
    """The pixel `a` steps along u and `k` across it (to the side (-uy, ux)) from point o."""
    return (math.floor(o[0] + u[0] * a - u[1] * k + 0.5), math.floor(o[1] + u[1] * a + u[0] * k + 0.5))


def stamp(cells, o, u, pic, pal, a_top=0, k_left=0):
    """A small picture drawn onto the weapon as you would draw it with the weapon pointing
    straight up: rows go down the weapon (the top row is `a_top` steps along it from o), columns
    go across it (the left column is `k_left` steps to the side). Facing up, the right of the
    picture is the side (-uy, ux) of the weapon. Stamped in half steps so it stays solid when the
    weapon is tilted; it covers what is already there."""
    got = {}
    for r, row in enumerate(pic):
        for i, ch in enumerate(row):
            if ch == '.':
                continue
            for da in (-0.25, 0.25):
                for dk in (-0.25, 0.25):
                    q = at(o, u, a_top - r + da, k_left + i + dk)
                    got.setdefault(q, pal[ch])
    cells.update(got)
    return cells


def shaft(cells, o, u, a0, a1, light, dark):
    """A 1 px shaft from a0 to a1 steps along u, with a shaded edge where it is steep enough."""
    p0, p1 = at(o, u, a0), at(o, u, a1)
    cells.update(_limb(p0, p1, light, dark, w=1))
    return cells


WOOD = ('#B07A4A', '#8E5E3C', '#5A3A24')
STEEL = ('#F4F7FA', '#C9D3DC', '#A9B4C2', '#6E7686')
GOLD = ('#FFE9A0', '#E8B848', '#A87A24')
LEATHER = ('#7A5236', '#5A3A24')


# ---------------------------------------------------------------------------
# Stances
# ---------------------------------------------------------------------------
class Stance:
    """poses: {view: {pose: (hand offset, direction, length)}} on top of figure.SWORD_POSES.
    behind: {view: poses whose weapon is behind the body}. offs: {view: {off pose: hand offset
    from the off shoulder}}. grip: two-handed, the off hand this many steps along the weapon from
    the main hand (negative: down the haft). actions: {action: (frames, pose function)}."""

    def __init__(self, name, title, actions, poses=None, behind=None, offs=None, grip=None,
                 off_layers=None, rest=REST_POSES, hold_out=True, up_raise=(), up_hidden=(), tuck=True,
                 off_hidden=(), main_first=None, effect=None):
        self.name, self.title, self.actions = name, title, actions
        self.poses = poses or {}
        self._behind = behind or {}
        self.offs = offs or {}
        self.grip = grip
        self.off_layers = off_layers or {}
        self.rest, self.hold_out = rest, hold_out
        self.up_raise, self.up_hidden, self.tuck = up_raise, up_hidden, tuck
        self._off_hidden = off_hidden
        self._main_first = main_first or {}
        self._effect = effect
        self.odirs = {}

    def behind(self, view, p):
        return p.sword in self._behind.get(view, ())

    def off_dir(self, view, p):
        """The off-hand item's direction (the second dagger)."""
        return self.odirs.get(view, {}).get(p.oh or 'rest', (0, 1))

    def off_hand(self, view, p, sh, hand, d):
        if self.grip is not None and p.oh != 'free':
            g = self.grip.get(view, {}).get(p.sword, self.grip.get('*', -2)) if isinstance(self.grip, dict) else self.grip
            u = unit(d)
            return at(hand, u, g)
        o = self.offs.get(view, {}).get(p.oh or 'rest')
        if o is None:
            return None
        return (sh[0] + o[0], sh[1] + o[1])

    def off_layer(self, view, p):
        lay = self.off_layers.get(view, 'front')
        return lay(p) if callable(lay) else lay

    def off_hidden(self, view, p):
        return p.sword in self._off_hidden or p.oh in self._off_hidden

    def main_first(self, view, p):
        return p.sword in self._main_first.get(view, ())

    def effect(self, L, v, p, weapon):
        if self._effect:
            self._effect(L, v, p, weapon)


class Weapon:
    """One base: draw(c, view, hand, d, n, p) for the main hand, draw_off(c, view, hand, p) for the
    off hand. `reach`: how much longer than the stance's pose length its blade or haft is."""

    def __init__(self, name, title, stance, draw, draw_off=None, reach=0, extra=None, **kw):
        self.name, self.title, self.stance = name, title, stance
        self.draw, self.draw_off, self.reach, self.extra = draw, draw_off, reach, extra
        self.__dict__.update(kw)

    def effect(self, L, v, p):
        self.stance.effect(L, v, p, self)


def fx_canvas(L):
    c = Canvas()
    c.px = L['front']
    return c


# ---------------------------------------------------------------------------
# Slash arcs through the weapon tip (figure._swing_arc for any stance's poses)
# ---------------------------------------------------------------------------
ARC_KIND = {'start': 'thin', 'full': 'gold', 'more': 'thin', 'fade': 'dots', 'r_low': 'thin',
            'r_rise': 'gold', 'r_high': 'thin', 'r_fade': 'dots'}


def _pose_of(stance, v, name):
    return stance.poses.get(v, {}).get(name) or SWORD_POSES[v][name]


def tip_of(stance, v, name, p, extra=0, sh=None):
    (hdx, hdy), (sx, sy), n = _pose_of(stance, v, name)
    sh = sh or figure._shoulder(v, p)
    m = max(abs(sx), abs(sy))
    return sh, (sh[0] + hdx + sx / m * (n + 1 + extra), sh[1] + hdy + sy / m * (n + 1 + extra))


def blade_arc(fx, v, p, stance, extra=0, least=None, down=False):
    """A circle about the shoulder through the weapon tip, from the last frame's tip to this one."""
    if v == 'up':
        a0, a1 = figure.UP_ARCS[p.arc]
        figure._arc(fx, AX, GY + 11 + p.push + p.bob, 16, 11, a0, a1, ARC_KIND[p.arc])
        return
    sh, tip = tip_of(stance, v, p.sword, p, extra)
    _, ptip = tip_of(stance, v, p.prev or 'ready', p, extra)
    if v == 'down':
        sh, tip, ptip = [(FRONT_AXIS - x, y) for (x, y) in (sh, tip, ptip)]
    a1 = math.degrees(math.atan2(tip[1] - sh[1], tip[0] - sh[0]))
    a0 = math.degrees(math.atan2(ptip[1] - sh[1], ptip[0] - sh[0]))
    delta = (a1 - a0 + 180) % 360 - 180
    kind = ARC_KIND[p.arc]
    if down and delta < 0:
        delta += 360
    lo = least if least is not None else (110 if kind == 'gold' else 70)
    if abs(delta) < lo:
        delta = lo if delta >= 0 else -lo
    r = math.hypot(tip[0] - sh[0], tip[1] - sh[1]) + 1
    _arc(fx, sh[0], sh[1], r, r, a1 - delta, a1, kind)


# ===========================================================================
# Sword and shield (Knight). The sword stance's poses and swings, the shield held on the off arm:
# at his side at rest, raised in front of him while he chops.
# ===========================================================================
KNIGHT_OFFS = {
    'down': {'rest': (1, 4), 'guard': (2, 3), 'run': (1, 3)},
    'right': {'rest': (7, 3), 'guard': (8, 1), 'run': (7, 2)},
    'up': {'rest': (1, 4), 'guard': (1, 2), 'run': (1, 3)},
}


def _with(steps, **kw):
    return [dict(s, **kw) for s in steps]


def _knight_attack(i):
    st = ATTACK_STEPS[i]
    return Pose(dict(st, wave=i, prev=ATTACK_STEPS[i - 1]['sword'], oh='guard' if 0 < i < 7 else 'rest'))


def _knight_run_attack(i):
    return Pose(dict(figure._run(i), prev=RUN_ATTACK_STEPS[i - 1]['sword'], **RUN_ATTACK_STEPS[i],
                     oh='guard' if 0 < i < 7 else 'run'))


def _knight_effect(L, v, p, w):
    if p.arc:
        blade_arc(fx_canvas(L), v, p, w.stance, extra=w.reach)


KNIGHT = Stance(
    'knight', 'Sword and shield',
    actions={
        'idle': (10, lambda i: Pose(dict(_idle(i), oh='rest'))),
        'run': (8, lambda i: Pose(dict(_run(i), oh='run'))),
        'attack': (8, _knight_attack),
        'run_attack': (8, _knight_run_attack),
        'hurt': (5, lambda i: Pose(dict(_hurt(i), oh='guard'))),
        'death': (7, lambda i: Pose(dict(_death(i), oh='rest'))),
    },
    offs=KNIGHT_OFFS,
    behind={'down': ('raised', 'r_raised'), 'right': ('windup',), 'up': ('cut2', 'cut3', 'follow', 'r_rise',
                                                                        'r_high', 'r_follow')},
    off_layers={'down': 'front', 'right': 'back', 'up': lambda p: 'back' if p.oh == 'guard' else 'front'},
    up_raise=tuple(figure.HERO_BACK_RAISE), up_hidden=figure.BACK_HIDDEN + figure.HERO_BACK_TUCKED,
    off_hidden=('guard',),
    effect=_knight_effect)
# the back view raises the sword from the capelet's edge (figure.HERO_BACK_RAISE)
KNIGHT.poses['up'] = {k: v for k, v in figure.HERO_BACK_RAISE.items()}


def sword_blade(n_add=0, broad=False, guard_w=2, grip=1):
    """A knight's sword along the pose: figure._sword, longer or shorter, broad (2 px blade) or with
    a longer grip for two hands."""
    def draw(c, view, hand, d, n, p):
        n = max(3, n + n_add)
        if grip > 1:            # a longer grip: the hand sits further from the guard
            u = unit(d)
            hand = at(hand, u, -(grip - 1))
            n += grip - 1
        cells = _sword(Canvas(), hand, d, n, guard_w)
        if broad:
            u = unit(d)
            side = (1, 0) if abs(u[1]) >= abs(u[0]) else (0, 1)
            pts = [at(hand, u, i) for i in range(2, n + 1)]
            for (x, y) in pts[:-1]:
                q = (x - side[0], y - side[1])
                if q not in cells:
                    cells[q] = STEEL[1]
        c.part(cells)
    return draw


SHIELDS = {
    # face-on (facing down), side (edge-on, facing right), back (its rim beside him, facing up)
    'buckler': dict(
        front=[".rrrr.", "rwwWWr", "rwbbWr", "rwbbWr", "rWWWWr", ".rrrr."],
        side=[".rr.", "rwWr", "rwbr", "rWWr", ".rr."],
        back=[".W", "WW", "WW", "WW", ".W"],
        pal={'r': STEEL[2], 'w': '#9A6A40', 'W': '#6E4A2C', 'b': GOLD[1]}),
    'heater': dict(
        front=["rrrrrrr", "rwwcwwr", "rwwcwwr", "rcccccr", "rwwcwwr", ".rwcwr.", "..rcr..", "...r..."],
        side=["rr", "rw", "rc", "rw", "rw", "rw", "r.", ],
        back=["WW", "WW", "WW", "WW", "WW", "W.", ],
        pal={'r': STEEL[2], 'w': '#4B6A94', 'W': '#5A3A24', 'c': GOLD[1]}),
    'tower': dict(
        front=[".rrrrr.", "rwwwwwr", "rwWwWwr", "rwwwwwr", "rwwbwwr", "rwbbbwr", "rwwbwwr", "rwwwwwr",
               "rwWwWwr", "rwwwwwr", ".rrrrr."],
        side=["r.", "rw", "rw", "rw", "rw", "rb", "rw", "rw", "rw", "rw", "r."],
        back=[".W", "WW", "WW", "WW", "WW", "WW", "WW", "WW", "WW", ".W"],
        pal={'r': STEEL[3], 'w': '#8E5E3C', 'W': '#6E4A2C', 'b': STEEL[1]}),
}


def shield(kind):
    sp = SHIELDS[kind]

    def draw(c, view, hand, p):
        hx, hy = hand
        rows = sp['front' if view == 'down' else 'side' if view == 'side' else 'back']
        w, h = len(rows[0]), len(rows)
        if view == 'up':
            if p.oh == 'guard':     # raised in front of him: only its edge shows, beside him
                c.part(_grid(rows, sp['pal'], hx + 2, hy - h // 2))
            else:                   # on his arm at his side: its wooden back and the strap
                back = [r.replace('W', 'b') for r in rows]
                back[len(back) // 2] = back[len(back) // 2].replace('b', 'L')
                c.part(_grid(back, {'b': '#8E5E3C', 'L': LEATHER[1]}, hx + 1, hy - h // 2 + 1))
            return
        c.part(_grid(rows, sp['pal'], hx - w // 2 + 1, hy - h // 2 + 1))
    return draw


# ===========================================================================
# Two-handed axe and maul (Breaker): held across him in both hands, lifted behind his head,
# brought down on the ground in front of him; the ground cracks with frost.
# ===========================================================================
HEAVY_POSES = {
    'right': {
        'ready': ((1, 5), (1, -2), 10), 'run': ((1, 5), (1, -2), 10),
        'lift': ((-2, -3), (-1, -1), 12), 'high': ((0, -4), (1, -3), 12),
        'swing': ((3, -2), (2, -1), 11), 'slam': ((4, 3), (2, 1), 11), 'hold': ((4, 3), (2, 1), 11),
        'recover': ((2, 4), (2, -1), 10),
        'down': ((1, 5), (1, 1), 10),
    },
    'down': {
        'ready': ((-3, 5), (1, -1), 12), 'run': ((-3, 5), (1, -1), 12),
        'lift': ((0, -2), (1, -1), 12), 'high': ((-2, -4), (1, -2), 12),
        'swing': ((1, 1), (1, 0), 11), 'slam': ((-2, 4), (2, 1), 10), 'hold': ((-2, 4), (2, 1), 10),
        'recover': ((-3, 4), (1, -1), 12),
        'down': ((-1, 5), (1, 1), 9),
    },
    'up': {
        'ready': ((2, 5), (-2, -1), 10), 'run': ((2, 5), (-2, -1), 10),
        'lift': ((0, -2), (1, -2), 11), 'high': ((1, -1), (1, -2), 12),
        'swing': ((3, 0), (0, -1), 12), 'slam': ((3, 2), (0, -1), 10), 'hold': ((3, 2), (0, -1), 10),
        'recover': ((2, 5), (-2, -1), 10),
        'down': ((2, 5), (-1, 1), 9),
    },
}
HEAVY_STEPS = [
    dict(sword='ready'),
    dict(sword='lift', bob=0, lean=-1, legs=((-2, 0), (2, 0))),                    # lifted behind the head
    dict(sword='high', bob=0, hop=1, lean=-1, legs=((-2, 0), (1, 2))),              # up on his toes
    dict(sword='swing', arc='start', lean=1, legs=((-3, 0), (3, 0))),              # coming over
    dict(sword='slam', arc='full', fx='crack0', lean=2, bob=2, legs=((-4, 0), (4, 0))),    # on the ground
    dict(sword='hold', arc='fade', fx='crack1', lean=2, bob=2, legs=((-4, 0), (4, 0))),
    dict(sword='recover', fx='crack2', lean=1, bob=1, legs=((-2, 0), (3, 0))),
    dict(sword='ready', fx='crack3'),
]
HEAVY_RUN_STEPS = [
    dict(sword='run'),
    dict(sword='lift', legs=((-2, 0), (3, 0)), lean=0),
    dict(sword='high', legs=((-1, 0), (1, 3)), hop=3, lean=0),                       # leaps
    dict(sword='swing', arc='start', legs=((-2, 2), (2, 1)), hop=2, lean=2),
    dict(sword='slam', arc='full', fx='crack0', legs=((-4, 0), (4, 0)), bob=2, hop=0, lean=3),   # lands
    dict(sword='hold', arc='fade', fx='crack1', legs=((-4, 0), (4, 0)), bob=2, hop=0, lean=3),
    dict(sword='recover', fx='crack2', legs=((-2, 0), (3, 0)), bob=1, hop=0, lean=2),
    dict(sword='run', fx='crack3'),
]


def _heavy_attack(i):
    return Pose(dict(HEAVY_STEPS[i], wave=i, prev=HEAVY_STEPS[i - 1]['sword']))


def _heavy_run_attack(i):
    st = dict(HEAVY_RUN_STEPS[i])
    return Pose(dict(figure._run(i), prev=HEAVY_RUN_STEPS[i - 1]['sword'], swing=0, **st))


FROST = ('#FFFFFF', '#DFF4FF', '#9ED8F4', '#5AA8D8', '#2B2230')


# frost cracks: jagged lines over the ground from the hit, (dx, dy) per step; flattened because
# the ground is seen from above at a slant
CRACKS = [[(-1, 0), (-1, 0), (-1, 1), (-1, 0), (-1, 0), (-1, -1), (-1, 0), (-1, 0), (-1, 0)],
          [(1, 0), (1, 0), (1, -1), (1, 0), (1, 0), (1, 1), (1, 0), (1, 0), (1, 0)],
          [(-1, 1), (-1, 0), (-1, 1), (0, 1), (-1, 0)],
          [(1, 1), (1, 0), (0, 1), (1, 1), (1, 0)],
          [(-1, -1), (0, -1), (-1, 0), (-1, -1)],
          [(1, -1), (1, 0), (1, -1), (0, -1)]]


def crack(fx, x, y, stage, spread=1.0, skip=None):
    """The ground cracks with frost round (x, y): 0 the hit (a white burst, short cracks), 1 the
    cracks run out and ice shards spring up, 2 the cracks glaze over, 3 they fade."""
    reach = [0.45, 1.0, 1.0, 0.8][stage]
    cells = {}
    for k, path in enumerate(CRACKS):
        n = max(1, round(len(path) * reach * (spread if k < 2 else 1)))
        px, py = x, y
        for i in range(n):
            dx, dy = path[i % len(path)]
            px, py = px + dx, py + dy
            if stage == 3 and i % 2:
                continue
            cells[(px, py)] = FROST[4] if stage < 2 else FROST[3]
            if stage in (1, 2):                 # frost along the crack
                cells.setdefault((px, py - 1), FROST[2] if stage == 1 else FROST[1])
    if stage == 0:
        for q, col in (((0, -1), FROST[0]), ((-1, -1), FROST[1]), ((1, -1), FROST[1]), ((0, -2), FROST[1]),
                       ((-2, -1), FROST[2]), ((2, -1), FROST[2]), ((0, -3), FROST[2]), ((-3, 0), FROST[2]),
                       ((3, 0), FROST[2])):
            cells[(x + q[0], y + q[1])] = col
    if skip:
        cells = {q: v for q, v in cells.items() if not skip(q)}
    fx.raw(cells)
    if stage == 1:          # ice shards spring up along the cracks
        for sx in (-6, 5, -3):
            sx = round(sx * spread)
            shard = {(x + sx, y - 1): FROST[3], (x + sx + 1, y - 1): FROST[2], (x + sx, y - 2): FROST[2],
                     (x + sx + 1, y - 2): FROST[1], (x + sx, y - 3): FROST[0]}
            fx.part(shard)
        _sparkle(fx, x - round(8 * spread), y - 5)
        _sparkle(fx, x + round(7 * spread), y - 6)


def _heavy_effect(L, v, p, w):
    fx = fx_canvas(L)
    if p.arc and v != 'up':
        blade_arc(fx, v, p, w.stance, extra=w.reach, down=(v == 'right'))
    elif p.arc:
        # from behind, the weapon comes over his head and down in front of him: the arc rises
        # from his weapon side over his head and drops away in front, where the body hides it
        span = {'start': (200, 250), 'full': (200, 300), 'fade': (230, 300)}[p.arc]
        _arc(fx, AX + 1, GY + 12 + p.bob, 12, 14, span[0], span[1], ARC_KIND[p.arc])
    if p.fx and p.fx.startswith('crack'):
        st = int(p.fx[-1])
        if v == 'right':
            hx, _ = p._hand
            crack(fx, min(hx + 11, W_EDGE), AY - 1, st)
        elif v == 'down':
            hx, hy = p._hand
            crack(fx, max(hx - 11, 4), AY, st)
        else:
            # in front of him, beyond his body: under him, the cracks show either side of him
            back = Canvas()
            back.px = L['back']
            crack(back, AX + 1, AY - 7, st, spread=1.5)


W_EDGE = 60


def _heavy_stance():
    return Stance(
        'heavy', 'Two-handed axe or maul',
        actions={
            'idle': (10, lambda i: Pose(dict(_idle(i), sword='ready'))),
            'run': (8, lambda i: Pose(dict(_run(i), sword='run', swing=0))),
            'attack': (8, _heavy_attack),
            'run_attack': (8, _heavy_run_attack),
            'hurt': (5, lambda i: Pose(dict(_hurt(i), sword='ready'))),
            'death': (7, lambda i: Pose(dict(_death(i), sword='down' if i else 'ready'))),
        },
        poses=HEAVY_POSES,
        behind={'down': ('lift', 'high'), 'right': ('lift', 'high'), 'up': ('ready', 'run', 'swing', 'slam', 'hold',
                                                                           'recover', 'down')},
        grip={'*': -2},
        rest=(), hold_out=False,
        up_raise=('lift', 'high'), up_hidden=('ready', 'run', 'swing', 'slam', 'hold', 'recover', 'down'),
        off_hidden=('ready', 'run', 'swing', 'slam', 'hold', 'recover', 'down'),
        main_first={'down': ('ready', 'run', 'recover', 'down', 'slam', 'hold')},
        effect=_heavy_effect)


HEAVY = _heavy_stance()


def _haft(c, hand, d, n, butt=4, light=WOOD[1], dark=WOOD[2]):
    u = unit(d)
    cells = shaft({}, hand, u, -butt, n, light, dark)
    return cells, u


AXE_HEADS = {
    # the haft points up the picture, the edge faces right (the way the weapon cuts)
    'woodsman': (1, -1, ["...ee",
                         "Sssse",
                         "Sssse",
                         "SssSe",
                         "...ee"]),
    'bearded': (1, -1, ["..ee.",
                        "Ssses",
                        "Sssee",
                        "..Sse",
                        "...se",
                        "...ee"]),
    'great': (1, -4, ["ee..s..ee",
                      "eesSsSsee",
                      "essSsSsse",
                      "esssSsese",
                      "eesSsSsee",
                      "ee.....ee"]),
}
MAUL_HEADS = {
    'mallet': (1, -3, ["kWWWWWk",
                       "WwwwwwW",
                       "kWWWWWk"]),
    'warhammer': (1, -3, ["...Sssk",
                          "SsSgsse",
                          "...Sssk"]),
    'great': (2, -3, ["SsbsbsS",
                      "sebsbes",
                      "sebsbes",
                      "sebsbes",
                      "SsbsbsS"]),
}
HEAD_PAL = {'e': STEEL[0], 's': STEEL[2], 'S': STEEL[3], 'g': GOLD[1], 'b': GOLD[2], 'k': WOOD[2],
            'W': WOOD[1], 'w': WOOD[0]}


def axe(kind):
    """woodsman: a plain single bit; bearded: the edge hooks down toward the hands; great: a big
    double bit with a spike on top."""
    def draw(c, view, hand, d, n, p):
        n = n + {'woodsman': 0, 'bearded': 1, 'great': 2}[kind]
        cells, u = _haft(c, hand, d, n)
        a_top, k_left, pic = AXE_HEADS[kind]
        stamp(cells, at(hand, u, n), u, pic, HEAD_PAL, a_top - 1, k_left)
        c.part(cells)
    return draw


def maul(kind):
    """mallet: a wooden block; warhammer: a steel head with a spike behind; great: a huge banded block."""
    def draw(c, view, hand, d, n, p):
        n = n + {'mallet': 0, 'warhammer': 1, 'great': 1}[kind]
        cells, u = _haft(c, hand, d, n - 1)
        a_top, k_left, pic = MAUL_HEADS[kind]
        stamp(cells, at(hand, u, n), u, pic, HEAD_PAL, a_top - 1, k_left)
        c.part(cells)
    return draw


# ===========================================================================
# Small helpers for the effects: the off shoulder, coloured arcs, streaks
# ===========================================================================
def off_shoulder(v, p):
    if v == 'down':
        return (GX + 6, GY + 19 + p.bob)
    if v == 'right':
        return (GX + p.push + 10 + p.lean, GY + 19 + p.bob)
    return (GX + 17, GY + p.push + 19 + p.bob)


def screen(v, q):
    """Layout to screen for facing down (the arms are drawn mirrored into the right hand)."""
    return (FRONT_AXIS - q[0], q[1]) if v == 'down' else q


def color_arc(fx, cx, cy, r, a0, a1, cols, thick=2):
    """A thin arc from angle a0 to a1 that thickens toward its end: cols = (edge, body, tail)."""
    cells = {}
    steps = int(abs(a1 - a0) * r / 25) + 6
    for i in range(steps + 1):
        t = i / steps
        a = math.radians(a0 + (a1 - a0) * t)
        th = int(round(thick * t ** 1.3))
        for k in range(th + 1):
            q = (round(cx + math.cos(a) * (r - k)), round(cy + math.sin(a) * (r - k)))
            cells[q] = cols[0] if k == 0 else (cols[1] if t > 0.35 else cols[2])
    fx.raw(cells)


# Where a shot leaves the weapon on the frame just drawn: the effects set it, build.py reads it
# (projectile-spawns.json). (x, y) is where the projectile's head starts, in the view's own layout
# (before the left / up mirror), and (dx, dy) the way it flies.
SPAWN = {}


def spawn(shot, head, u):
    SPAWN.clear()
    SPAWN.update(shot=shot, x=round(head[0]), y=round(head[1]), dx=u[0], dy=u[1])


def _puff(fx, o, u, cols):
    """A little cloud of air where the string snaps forward: two curls either side of the line."""
    cells = {}
    for k in (-2, 2):
        q = at(o, u, -1, k)
        cells[(round(q[0]), round(q[1]))] = cols[1]
        q = at(o, u, -2, k * 1.5)
        cells[(round(q[0]), round(q[1]))] = cols[2]
    cells[(round(o[0]), round(o[1]))] = cols[0]
    fx.raw(cells)


def streak(fx, start, u, length, cols, gap=0):
    """A flying arrow or bolt: a bright head and a fading tail behind it."""
    cells = {}
    for i in range(length):
        if gap and i > length // 2 and i % 2:
            continue
        q = (round(start[0] + u[0] * i), round(start[1] + u[1] * i))
        cells[q] = cols[0] if i >= length - 2 else cols[1] if i > length // 3 else cols[2]
    fx.raw(cells)


# ===========================================================================
# Twin daggers (Assassin): a low stance, a dagger in each hand; quick alternating slashes, a
# thrust, both blades crossed and thrown apart in an orange X; the run attack dashes through.
# ===========================================================================
DAG_POSES = {
    'down': {
        'ready': ((0, 4), (1, -2), 4), 'run': ((0, 4), (1, 1), 4), 'cock': ((2, 0), (1, -1), 4),
        'slash': ((-5, 5), (-2, 1), 4), 'guard2': ((-1, 4), (1, -2), 4), 'stab': ((-3, 7), (0, 1), 3),
        'cross': ((-4, 2), (-1, -1), 4), 'open': ((2, 5), (1, 1), 4), 'lunge': ((-2, 6), (0, 1), 4),
        'tuck': ((1, 3), (1, 1), 4), 'down': ((0, 5), (0, 1), 4),
    },
    'right': {
        'ready': ((3, 3), (1, -1), 4), 'run': ((-1, 4), (-1, 1), 4), 'cock': ((-2, -2), (-1, -1), 4),
        'slash': ((5, 3), (1, 1), 4), 'guard2': ((2, 3), (1, -1), 4), 'stab': ((6, 1), (1, 0), 4),
        'cross': ((4, 0), (1, -1), 4), 'open': ((2, 5), (1, 1), 4), 'lunge': ((6, 2), (1, 0), 4),
        'tuck': ((-2, 3), (-1, 1), 4), 'down': ((1, 5), (1, 1), 4),
    },
    'up': {
        'ready': ((-1, 4), (0, -1), 3), 'run': ((-1, 4), (0, 1), 3), 'cock': ((-2, -1), (-1, -1), 4),
        'slash': ((4, 1), (1, -1), 4), 'guard2': ((2, 1), (0, -1), 4), 'stab': ((-2, -6), (0, -1), 4),
        'cross': ((4, 0), (1, -1), 4), 'open': ((-3, 4), (-1, 1), 4), 'lunge': ((3, 0), (0, -1), 4),
        'tuck': ((-1, 4), (0, 1), 3), 'down': ((-1, 5), (0, 1), 3),
    },
}
DAG_OFFS = {
    'down': {'rest': (0, 4), 'run': (0, 4), 'cock2': (-2, 0), 'slash': (5, 5), 'cross': (4, 2), 'open': (-2, 5),
             'lunge': (2, 6), 'tuck': (-1, 3)},
    'right': {'rest': (6, 2), 'run': (2, 4), 'cock2': (1, -2), 'slash': (8, 3), 'cross': (7, 1), 'open': (7, 4),
              'lunge': (8, 2), 'tuck': (0, 3)},
    'up': {'rest': (1, 4), 'run': (1, 4), 'cock2': (2, 0), 'slash': (-4, 1), 'cross': (-4, 0), 'open': (3, 4),
           'lunge': (-3, 0), 'tuck': (1, 4)},
}
DAG_ODIRS = {
    'down': {'rest': (-1, -2), 'run': (-1, 1), 'cock2': (-1, -1), 'slash': (2, 1), 'cross': (1, -1), 'open': (-1, 1),
             'lunge': (0, 1), 'tuck': (-1, 1)},
    'right': {'rest': (1, -1), 'run': (-1, 1), 'cock2': (-1, -1), 'slash': (1, 1), 'cross': (1, 1), 'open': (1, 1),
              'lunge': (1, 0), 'tuck': (-1, 1)},
    'up': {'rest': (0, -1), 'run': (0, 1), 'cock2': (1, -1), 'slash': (-1, -1), 'cross': (-1, -1), 'open': (1, 1),
           'lunge': (0, -1), 'tuck': (0, 1)},
}
LOW = dict(bob=1, legs=((-2, 0), (2, 0)))
DAG_STEPS = [
    dict(LOW, sword='ready', oh='rest'),
    dict(LOW, sword='cock', oh='rest', lean=-1),
    dict(LOW, sword='slash', oh='cock2', fx='slash_m', lean=1, legs=((-3, 0), (2, 0))),
    dict(LOW, sword='guard2', oh='slash', fx='slash_o', lean=1, legs=((-2, 0), (3, 0))),
    dict(LOW, sword='stab', oh='rest', fx='stab', lean=2, bob=2, legs=((-3, 0), (4, 0))),
    dict(LOW, sword='cross', oh='cross', lean=0),
    dict(LOW, sword='open', oh='open', fx='x0', lean=1, bob=2, legs=((-3, 0), (3, 0))),
    dict(LOW, sword='ready', oh='rest', fx='x1'),
]
DAG_RUN_STEPS = [
    dict(sword='run', oh='run'),
    dict(sword='tuck', oh='tuck', bob=2, lean=1),
    dict(sword='lunge', oh='lunge', fx='dash', hop=1, lean=3, legs=((-4, 0), (4, 1))),
    dict(sword='cross', oh='cross', fx='dash2', lean=3, legs=((-4, 1), (4, 0))),
    dict(sword='open', oh='open', fx='x0', lean=2, bob=2, legs=((-4, 0), (4, 0))),
    dict(sword='open', oh='open', fx='x1', lean=2, bob=1, legs=((-3, 0), (3, 0))),
    dict(sword='guard2', oh='rest', fx='x2', lean=1),
    dict(sword='run', oh='run'),
]
ORANGE = ('#FFF2D0', '#FF9A3A', '#D8502E')
BLEED = '#C22A34'


def _dag_tip(v, p, which):
    """Screen position of a dagger tip (which: 'm' main, 'o' off) and its shoulder."""
    st = DAGGERS
    if which == 'm':
        (hdx, hdy), d, n = st.poses[v][p.sword]
        sh = figure._shoulder(v, p)
        hand = (sh[0] + hdx, sh[1] + hdy)
    else:
        o = st.offs[v][p.oh]
        sh = off_shoulder(v, p)
        hand = (sh[0] + o[0], sh[1] + o[1])
        d, n = st.odirs[v][p.oh], 4
    u = unit(d)
    tip = (hand[0] + u[0] * (n + 2), hand[1] + u[1] * (n + 2))
    return screen(v, sh), screen(v, tip)


def x_mark(fx, cx, cy, stage):
    """Two crossed slashes: white and orange, then red, then fading drops."""
    cells = {}
    r = [5, 6, 6][stage]
    for i in range(-r, r + 1):
        for sgn in (1, -1):
            q = (cx + i, cy + sgn * round(i * 0.8))
            if stage == 2 and i % 2:
                continue
            col = ORANGE[0] if abs(i) < 2 and stage == 0 else ORANGE[1] if abs(i) < r - 1 else ORANGE[2]
            if stage == 2:
                col = ORANGE[2]
            cells[q] = col
            if stage == 0 and abs(i) < r - 1:
                cells.setdefault((q[0], q[1] + 1), ORANGE[2])
    if stage >= 1:
        for dx, dy in ((-3, 3), (2, 4), (4, 2), (-1, 5)):
            cells[(cx + dx, cy + dy + stage)] = BLEED
    fx.raw(cells)


def _dag_effect(L, v, p, w):
    fx = fx_canvas(L)
    f = p.fx or ''
    if f in ('slash_m', 'slash_o') and not (v == 'up'):
        which = f[-1]
        sh, tip = _dag_tip(v, p, which)
        prev = Pose(dict(p, sword=p.prev or 'ready', oh=p.prev_oh or 'rest'))
        _, ptip = _dag_tip(v, prev, which)
        a1 = math.degrees(math.atan2(tip[1] - sh[1], tip[0] - sh[0]))
        a0 = math.degrees(math.atan2(ptip[1] - sh[1], ptip[0] - sh[0]))
        delta = (a1 - a0 + 180) % 360 - 180
        delta = max(-75, min(75, delta)) or 60      # a quick, short crescent ending at the blade
        if abs(delta) < 50:
            delta = 50 if delta > 0 else -50
        r = math.hypot(tip[0] - sh[0], tip[1] - sh[1])
        color_arc(fx, sh[0], sh[1], r, a1 - delta, a1, ORANGE, thick=2)
    elif f in ('slash_m', 'slash_o'):
        # from behind: a quick orange slash beyond his head
        sgn = 1 if f == 'slash_m' else -1
        color_arc(fx, AX, GY + 8 + p.bob, 9, 215 if sgn > 0 else 325, 285 if sgn > 0 else 255, ORANGE)
    elif f == 'stab':
        _, tip = _dag_tip(v, p, 'm')
        tx, ty = round(tip[0]), round(tip[1])
        if v == 'up':       # the thrust out past his head: the spark on the dagger's point
            hand, u = p['_lay'][0], unit(p['_d'])
            tx, ty = round(hand[0] + u[0] * (p['_n'] + 2)), round(hand[1] + u[1] * (p['_n'] + 2))
        fx.raw({(tx, ty): ORANGE[0], (tx + 1, ty): ORANGE[1], (tx - 1, ty): ORANGE[1], (tx, ty + 1): ORANGE[1],
                (tx, ty - 1): ORANGE[1], (tx + 2, ty): ORANGE[2], (tx - 2, ty): ORANGE[2]})
    elif f.startswith('x'):
        st = int(f[1])
        if v == 'right':
            x_mark(fx, GX + p.push + 25, GY + 19, st)
        elif v == 'down':
            x_mark(fx, AX - 1, GY + 27, st)
        else:
            x_mark(fx, AX - 1, GY + 2, st)
    elif f in ('dash', 'dash2'):
        # speed lines trailing behind him
        n = 3 if f == 'dash' else 2
        cells = {}
        for k, y in enumerate((GY + 18, GY + 23, GY + 28)[:n + 1]):
            for i in range(6 - k):
                if v == 'right':
                    cells[(GX + 3 - i - k * 2, y + p.bob)] = '#FFFFFF' if i < 2 else '#B8D8F4'
                elif v == 'down':
                    cells[(GX + (1 if k % 2 else 22) + (k % 2) * 0, GY + 4 - i + k * 3)] = '#B8D8F4'
                else:
                    cells[(GX + (1 if k % 2 else 22), GY + 34 + i + k)] = '#B8D8F4'
        fx.raw(cells)


def _dag_attack(i):
    st = DAG_STEPS[i]
    pv = DAG_STEPS[i - 1]
    return Pose(dict(st, wave=i, prev=pv['sword'], prev_oh=pv['oh']))


def _dag_run_attack(i):
    st = DAG_RUN_STEPS[i]
    pv = DAG_RUN_STEPS[i - 1]
    return Pose(dict(figure._run(i), prev=pv['sword'], prev_oh=pv['oh'], swing=0, **st))


DAGGERS = Stance(
    'daggers', 'Twin daggers',
    actions={
        'idle': (10, lambda i: Pose(dict(_idle(i), sword='ready', oh='rest', bob=_idle(i).bob + 1,
                                         legs=((-2, 0), (2, 0))))),
        'run': (8, lambda i: Pose(dict(_run(i), sword='run', oh='run', lean=3))),
        'attack': (8, _dag_attack),
        'run_attack': (8, _dag_run_attack),
        'hurt': (5, lambda i: Pose(dict(_hurt(i), sword='ready', oh='rest'))),
        'death': (7, lambda i: Pose(dict(_death(i), sword='down' if i else 'ready', oh='rest'))),
    },
    poses=DAG_POSES, offs=DAG_OFFS, rest=('run',), hold_out=False,
    behind={'down': (), 'right': ('cock', 'run', 'tuck'), 'up': ('slash', 'guard2', 'cross', 'lunge')},
    off_layers={'down': 'front', 'right': 'back',
                'up': lambda p: 'back' if p.oh in ('slash', 'cross', 'lunge', 'cock2') else 'front'},
    up_raise=('cock', 'stab'), up_hidden=('slash', 'guard2', 'cross', 'lunge'),
    off_hidden=('slash', 'cross', 'lunge', 'cock2'),
    effect=_dag_effect)
DAGGERS.odirs = DAG_ODIRS


def dagger(kind):
    """knives: plain straight blades; fang: the blade curves at the tip like a fang; kris: a
    longer wavy blade with a gold guard."""
    def blade(c, hand, d, n):
        n = n + (1 if kind == 'kris' else 0)
        cells = _sword(Canvas(), hand, d, n, 1)
        u = unit(d)
        tip = at(hand, u, n + 1)
        if kind == 'fang':          # the tip hooks to one side
            cells.pop(tip, None)
            cells[at(hand, u, n + 0.5, 1)] = STEEL[2]
            cells[at(hand, u, n, 1)] = STEEL[0]
        elif kind == 'kris':        # bumps along one edge, a gold guard
            for i in (3, 5):
                cells[at(hand, u, i, 1)] = STEEL[1]
            cells[at(hand, u, 1)] = GOLD[1]
        c.part(cells)

    def main(c, view, hand, d, n, p):
        blade(c, hand, d, n)

    def off(c, view, hand, p):
        blade(c, hand, DAGGERS.off_dir(view if view != 'side' else 'right', p), 4)
    return main, off


# ===========================================================================
# Bow (Archer): held in the left hand, drawn with the right. Facing right the bow stands upright
# in front of him; facing down it is held level in front of his belt, the arrow pointing down at
# the camera; facing up it is in front of him, hidden by his body. A quiver on his back.
# ===========================================================================
BOW_POSES = {
    'down': {'ready': ((0, 4), (0, 1), 0), 'run': ((0, 4), (0, 1), 0), 'nock': ((-5, 2), (0, 1), 0),
             'draw': ((-5, -1), (0, 1), 0), 'loose': ((1, -1), (0, 1), 0), 'after': ((0, 3), (0, 1), 0),
             'down': ((0, 5), (0, 1), 0)},
    'right': {'ready': ((1, 4), (0, 1), 0), 'run': ((1, 4), (0, 1), 0), 'nock': ((5, -1), (1, 0), 0),
              'draw': ((0, -2), (1, 0), 0), 'loose': ((-3, -2), (1, 0), 0), 'after': ((1, 2), (1, 0), 0),
              'down': ((1, 5), (0, 1), 0)},
    'up': {'ready': ((-1, 4), (0, 1), 0), 'run': ((-1, 4), (0, 1), 0), 'nock': ((4, -1), (0, -1), 0),
           'draw': ((2, -2), (0, -1), 0), 'loose': ((-2, -1), (0, -1), 0), 'after': ((-1, 3), (0, -1), 0),
           'down': ((-1, 5), (0, 1), 0)},
}
BOW_OFFS = {
    'down': {'rest': (-1, 5), 'aim': (6, 4), 'low': (3, 6)},
    'right': {'rest': (5, 4), 'aim': (9, -1), 'low': (8, 2)},
    'up': {'rest': (1, 5), 'aim': (6, -8), 'low': (4, -2)},     # from behind: out past his head
}
AIM = {'down': (0, 1), 'right': (1, 0), 'up': (0, -1)}
DRAWN = ('nock', 'draw')
BOW_STEPS = [
    dict(sword='ready', oh='rest'),
    dict(sword='nock', oh='aim', legs=((-2, 0), (2, 0))),
    dict(sword='draw', oh='aim', legs=((-3, 0), (2, 0)), lean=-1),
    dict(sword='draw', oh='aim', legs=((-3, 0), (2, 0)), lean=-1, fx='glint'),
    dict(sword='loose', oh='aim', legs=((-3, 0), (2, 0)), fx='arrow0'),
    dict(sword='loose', oh='aim', legs=((-3, 0), (2, 0)), fx='arrow1'),
    dict(sword='after', oh='low', fx='arrow2'),
    dict(sword='ready', oh='rest'),
]
BOW_RUN_STEPS = [
    dict(sword='run', oh='rest'),
    dict(sword='nock', oh='aim'),
    dict(sword='draw', oh='aim', fx='glint'),
    dict(sword='loose', oh='aim', fx='arrow0'),
    dict(sword='loose', oh='aim', fx='arrow1'),
    dict(sword='after', oh='low', fx='arrow2'),
    dict(sword='run', oh='rest'),
    dict(sword='run', oh='rest'),
]
SILVER = ('#FFFFFF', '#E6F0FF', '#B8D8F4')


def _bow_effect(L, v, p, w):
    """The draw glints on the arrowhead; on the loose the arrow leaves the bow (the game flies it:
    projectiles.py's arrow) with a puff of air off the string. The frames after it are clear."""
    fx = fx_canvas(L)
    f = p.fx or ''
    if not f:
        return
    grip = p._off
    if grip is None:
        return
    a = AIM[v]
    if f == 'glint':
        tip = (grip[0] + a[0] * 3, grip[1] + a[1] * 3)
        _sparkle(fx, round(tip[0]), round(tip[1]))
    elif f == 'arrow0':
        head = (grip[0] + a[0] * 12, grip[1] + a[1] * 12)
        if v == 'up':       # leaving the bow, held out past his head
            head = (grip[0], grip[1] - 13)
        spawn('arrow', head, a)
        _puff(fx, (grip[0] + a[0] * 3, grip[1] + a[1] * 3), a, SILVER)


def _bow_attack(i):
    return Pose(dict(BOW_STEPS[i], wave=i))


def _bow_run_attack(i):
    return Pose(dict(figure._run(i), swing=0, **BOW_RUN_STEPS[i]))


def _bow_layer(p):
    return 'front'


BOW = Stance(
    'bow', 'Bow',
    actions={
        'idle': (10, lambda i: Pose(dict(_idle(i), sword='ready', oh='rest'))),
        'run': (8, lambda i: Pose(dict(_run(i), sword='run', oh='rest'))),
        'attack': (8, _bow_attack),
        'run_attack': (8, _bow_run_attack),
        'hurt': (5, lambda i: Pose(dict(_hurt(i), sword='ready', oh='rest'))),
        'death': (7, lambda i: Pose(dict(_death(i), sword='down', oh='rest'))),
    },
    poses=BOW_POSES, offs=BOW_OFFS, rest=('ready', 'run'), hold_out=False,
    behind={'down': (), 'right': (), 'up': ('nock', 'draw', 'loose', 'after', 'ready', 'run', 'down')},
    off_layers={'down': 'front', 'right': lambda p: 'front' if p.oh in ('aim', 'low') else 'back',
                'up': lambda p: 'back' if p.oh in ('aim', 'low') else 'front'},
    up_raise=(), up_hidden=('nock', 'draw', 'after'), off_hidden=('aim', 'low'),
    main_first={'down': ('nock', 'draw', 'loose', 'after')},
    effect=_bow_effect)


def bow(kind):
    """short: a small plain bow; recurve: tips curling forward; long: tall and straight."""
    half = {'short': 6, 'recurve': 7, 'long': 9}[kind]
    wood = ('#C08A50', '#8E5E3C') if kind != 'long' else ('#A87A4A', '#6E4A2C')

    def limb_pts(grip, aim, bend):
        px, py = -aim[1], aim[0]
        pts = []
        for t in range(-half, half + 1):
            f = (abs(t) / half) ** 2
            back = bend * f
            if kind == 'recurve' and abs(t) >= half - 1:
                back = bend * f - (abs(t) - half + 2) * 1.2
            pts.append((round(grip[0] + px * t - aim[0] * back), round(grip[1] + py * t - aim[1] * back)))
        return pts

    def off(c, view, hand, p):
        v = 'right' if view == 'side' else view
        drawn = p.oh in ('aim', 'low')
        grip = (hand[0], hand[1] + 1) if v != 'right' else (hand[0] + 1, hand[1])
        if drawn:
            aim = AIM[v]
            if p.oh == 'low':
                aim = {'down': (0, 1), 'right': (1, 1), 'up': (0, -1)}[v]
                aim = unit(aim)
        else:   # at rest the bow hangs upright at his side, the string toward his body (facing
            # right: upright in front of him, its back to the front)
            aim = {'down': (-1, 0), 'right': (1, 0), 'up': (1, 0)}[v]
        bend = 2
        pts = limb_pts(grip, aim, bend)
        cells = {}
        for i, q in enumerate(pts):
            cells[q] = wood[0]
        for i, q in enumerate(pts[1:-1]):         # the limbs 2 px thick, shaded on the outside
            o = (q[0] + (1 if aim[0] > 0 else -1), q[1]) if abs(aim[0]) >= abs(aim[1]) else \
                (q[0], q[1] + (1 if aim[1] > 0 else -1))
            cells.setdefault(o, wood[1])
        cells[grip] = LEATHER[1]
        cells[(grip[0] + round(aim[0]), grip[1] + round(aim[1]))] = LEATHER[0]
        # the string: tip to tip, or pulled back to the draw hand
        nock = None
        if drawn and p.sword in DRAWN and p._lay:
            nock = p._lay[0]
            nock = (nock[0], nock[1] + 1) if v != 'right' else (nock[0] + 1, nock[1])
        strn = {}
        if nock:
            for end in (pts[0], pts[-1]):
                for q in figure._line(end, nock)[1:-1]:
                    strn[q] = '#F6EEDA'
        else:
            for q in figure._line(pts[0], pts[-1])[1:-1]:
                if q not in cells:
                    strn[q] = '#F6EEDA'
        c.part(cells)
        c.raw({q: col for q, col in strn.items() if q not in cells})
    return off


def arrow_nocked(c, view, hand, d, n, p):
    """The arrow on the string while he nocks and draws: from his draw hand past the bow."""
    if p.sword not in DRAWN or not p._lay or p._lay[1] is None:
        return
    v = 'right' if view == 'side' else view
    a = AIM[v]
    nock, grip = p._lay
    if v == 'down':
        start = (nock[0], nock[1] + 1)
        head = (grip[0], grip[1] + 4)
    elif v == 'right':
        start = (nock[0] + 1, nock[1])
        head = (grip[0] + 4, grip[1])
    else:
        return
    cells = {q: '#C08A50' for q in figure._line(start, head)}
    cells[start] = '#F6EEDA'
    cells[head] = STEEL[0]
    cells[(head[0] - a[0], head[1] - a[1])] = STEEL[2]
    c.part(cells)


def quiver(kind):
    feather = {'short': '#F2EEE6', 'recurve': '#D4502E', 'long': '#5E8A50'}[kind]

    def extra(c, view, p):
        bob, lean, push = p.bob, p.lean, p.push
        q, f = '#7A5236', '#5A3A24'
        if view == 'down':       # behind him: the fletching over his right shoulder
            cells = {(GX + 1, GY + 13 + bob): feather, (GX + 2, GY + 12 + bob): feather, (GX + 0, GY + 14 + bob): f,
                     (GX + 1, GY + 14 + bob): q, (GX + 3, GY + 13 + bob): feather}
            figure._put(c, 'back', lambda t: t.part(cells))
        elif view == 'right':    # on his back, the opening behind his shoulder
            x0, y0 = GX + push + 4 + lean, GY + 16 + bob
            cells = {}
            for i in range(9):
                cells[(x0 + 1 + i // 3, y0 + i)] = q
                cells[(x0 + 2 + i // 3, y0 + i)] = f
            for dx, dy in ((0, -1), (1, -2), (2, -1), (-1, -2)):
                cells[(x0 + 1 + dx, y0 + dy)] = feather
            figure._put(c, 'back', lambda t: t.part(cells))
        else:                    # across his back, over the capelet, the opening at his right shoulder
            x0, y0 = GX + 4, GY + 15 + push + bob
            cells = {}
            for i in range(10):
                cells[(x0 + 1 + i // 2, y0 + 1 + i)] = q
                cells[(x0 + 2 + i // 2, y0 + 1 + i)] = f
            for dx, dy in ((0, 0), (1, -1), (2, 0), (0, -1)):
                cells[(x0 + 1 + dx, y0 + dy)] = feather
            figure._put(c, 'front', lambda t: t.part(cells))
    return extra


# ===========================================================================
# Staff (Mage): figure.py's casters. At rest it stands upright beside him; raised, then pointed at
# the target while frost and water burst at its head.
# ===========================================================================
STAFF_STEPS = [dict(st, sword=figure.CAST.get(st['sword'], st['sword'])) for st in ATTACK_STEPS]
STAFF_RUN_STEPS = [dict(st, sword=figure.CAST.get(st['sword'], st['sword'])) for st in RUN_ATTACK_STEPS]
MAGE_MAGIC = ('#FFFFFF', '#ECC8FF', '#C684FF', '#9A48EC')     # Arcane (projectiles.py: ARC)


class _Caster:
    magic, height, bare_cast = MAGE_MAGIC, 0, False

    def __init__(self, reach):
        self.reach = reach


def _staff_effect(L, v, p, w):
    """The orb gathers light as he raises the staff and throws it on the swing: a bright flash and a
    ring on the head where the arcane bolt leaves (the game flies it: projectiles.py's arcane-bolt), then a
    few sparks fading off the head."""
    phase = figure.spell_phase(p)
    if phase is None:
        return
    look = _Caster(w.reach)
    if v == 'up':
        # the head as this stance holds it (its own up poses)
        hand, (dx, dy) = p['_lay'][0], p['_d']
        m = max(abs(dx), abs(dy))
        r = w.reach + 2                     # the middle of the head piece, past the shaft's end
        look.at = (hand[0] + dx / m * r, hand[1] + dy / m * r)
    tip = getattr(look, 'at', None) or figure.cast_point(look, v, p)[0]
    core, bright, mid, dark = MAGE_MAGIC
    tx, ty = round(tip[0]), round(tip[1])
    fx = fx_canvas(L)
    cells = {}
    plus = ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))
    if phase == -2:                         # a spark wakes in the orb
        cells[(tx, ty)] = core
    elif phase == -1:
        cells.update({(tx + dx, ty + dy): bright for dx, dy in plus})
        cells[(tx, ty)] = core
    elif phase == 0:                        # gathering: motes drawn in to the orb
        for k, (dx, dy) in enumerate(((-4, -3), (4, -2), (-3, 4), (4, 3))):
            cells[(tx + dx, ty + dy)] = mid if k % 2 else bright
        cells.update({(tx + dx, ty + dy): bright for dx, dy in plus})
        cells[(tx, ty)] = core
    elif phase == 1:                        # the release
        a = AIM[v]
        spawn('arcane-bolt', (tip[0] + a[0] * 10, tip[1] + a[1] * 10), a)
        for i in range(16):
            t = 2 * math.pi * i / 16
            cells[(round(tx + 4 * math.cos(t)), round(ty + 3.2 * math.sin(t)))] = mid if i % 2 else bright
        for dx in range(-2, 3):
            for dy in range(-2, 3):
                if dx * dx + dy * dy <= 5:
                    cells[(tx + dx, ty + dy)] = bright if dx * dx + dy * dy > 1 else core
    elif phase == 2:                        # the ring thins and spreads
        for i in range(0, 20, 2):
            t = 2 * math.pi * i / 20
            cells[(round(tx + 6 * math.cos(t)), round(ty + 4.8 * math.sin(t)))] = mid
        cells.update({(tx + dx, ty + dy): bright for dx, dy in plus})
        cells[(tx, ty)] = core
    else:                                   # a few motes left over
        for dx, dy in ((-5, -2), (5, 1), (-1, 5), (2, -5)):
            cells[(tx + dx, ty + dy)] = dark
        cells[(tx, ty)] = bright
    fx.raw(cells)
    if phase in (1, 2):
        _sparkle(fx, tx + (6 if phase == 1 else -6), ty - 4)


STAFF = Stance(
    'staff', 'Staff',
    actions={
        'idle': (10, lambda i: Pose(dict(_idle(i), sword='ready'))),
        'run': (8, lambda i: Pose(dict(_run(i), sword='run'))),
        'attack': (8, lambda i: Pose(dict(STAFF_STEPS[i], wave=i))),
        'run_attack': (8, lambda i: Pose(dict(figure._run(i), **STAFF_RUN_STEPS[i]))),
        'hurt': (5, lambda i: Pose(dict(_hurt(i), sword='ready'))),
        'death': (7, lambda i: Pose(dict(_death(i), sword='down' if i else 'ready'))),
    },
    behind={'down': ('raised', 'r_raised'), 'right': ('windup',), 'up': ()},
    up_raise=tuple(figure.HERO_BACK_RAISE) + ('c_point', 'c_hold'), up_hidden=(),
    effect=_staff_effect)
STAFF.poses['up'] = {k: v for k, v in figure.HERO_BACK_RAISE.items() if k in ('windup', 'raised', 'r_back', 'r_raised')}
# facing up he casts with the staff held high in front of the camera, out past his head, the orb
# over it: the staff stays in view and the magic bursts at its head
STAFF.poses['up']['ready'] = ((-5, -3), (0, -1), 9)    # held up at his side, clear of the capelet
STAFF.poses['up'].update({'c_point': ((-2, -6), (0, -1), 9), 'c_hold': ((-2, -5), (0, -1), 9)})


def staff(kind):
    """walking: a wooden staff with a teal grip wrap, a gold-capped ruby knob and a red ribbon;
    crook: pale birch whose head curls over, leaves sprouting from it and a gold bell hanging
    from the curl; orb: a violet staff with gold bands, a glowing orb held in gold prongs."""
    reach = {'walking': 8, 'crook': 9, 'orb': 9}[kind]
    pal = {'g': GOLD[0], 'G': GOLD[1], 'b': GOLD[2], 'R': '#FF5A6A', 'r': '#C8283C', 'q': '#8E1A2C',
           't': '#5FD0C0', 'T': '#2E8C86', 'w': '#F0DCAC', 'W': '#C8A46C', 'L': '#7CD05A', 'l': '#3E9A3C',
           'o': '#7FC8E8', 'O': '#E8FAFF', 'v': '#B07CE8', 'V': '#6A3CA8'}
    shafts = {'walking': (WOOD[0], WOOD[2]), 'crook': (pal['w'], pal['W']), 'orb': (pal['v'], pal['V'])}
    bands = {'walking': {-1: 'T', 0: 't', 1: 'T', 2: 't'},           # the cloth grip
             'crook': {3: 'l', 6: 'L'},                                # a vine winding up it
             'orb': {-3: 'G', 2: 'G', 5: 'g'}}                         # gold bands
    heads = {
        'walking': ([".g.", "gRg", "RrR", "brb", ".b."], 3, -1),
        'crook': ([".ww.", "wL.w", "Ll.W", "r..g", "...b"], 3, 0),
        'orb': (["G.G.G", "GvOvG", ".oOo.", ".vov.", "..b.."], 4, -2),
    }

    def draw(c, view, hand, d, n, p):
        fwd, back = reach, 6
        if p.sword in STAFF.rest or p.sword in ('down', None):
            d, fwd, back = (0, -1), reach + 3, 7         # standing upright beside him
        u = unit(d)
        light, dark = shafts[kind]
        cells = shaft({}, hand, u, -back, fwd, light, dark)
        for a, ch in bands[kind].items():
            cells[at(hand, u, a)] = pal[ch]
        cells[at(hand, u, -back)] = GOLD[2]             # a gold ferrule at the foot
        tip = at(hand, u, fwd)
        pic, a_top, k_left = heads[kind]
        stamp(cells, tip, u, pic, pal, a_top, k_left)
        if kind == 'walking':                           # a red ribbon tied under the knob
            for a, k in ((-2, 1), (-3, 1), (-4, 2)):
                cells[at(tip, u, a, k)] = pal['R'] if a > -4 else pal['r']
        c.part(cells)
    return draw, reach


# ===========================================================================
# Crossbow (Artificer): held in both hands. Aimed from the shoulder, it kicks up when it fires;
# then he spans it again, his left hand pulling the string back. Ember sparks, bolts that streak.
# ===========================================================================
XBOW_POSES = {
    'right': {'ready': ((2, 4), (2, 1), 6), 'run': ((2, 4), (2, 1), 6), 'aim': ((3, -1), (1, 0), 7),
              'fire': ((2, -1), (3, -1), 7), 'reload': ((2, 4), (1, 2), 6), 'lower': ((2, 2), (2, 1), 6),
              'down': ((1, 5), (1, 1), 6)},
    'down': {'ready': ((-2, 5), (0, 1), 4), 'run': ((-2, 5), (0, 1), 4), 'aim': ((-5, 1), (0, 1), 3),
             'fire': ((-5, 0), (0, 1), 3), 'reload': ((-3, 5), (1, 2), 4), 'lower': ((-3, 4), (0, 1), 4),
             'down': ((-1, 5), (0, 1), 4)},
    'up': {'ready': ((-1, 4), (0, -1), 4), 'run': ((-1, 4), (0, -1), 4), 'aim': ((4, -2), (0, -1), 4),
           'fire': ((4, -3), (0, -1), 4), 'reload': ((-1, 4), (0, 1), 4), 'lower': ((3, 1), (0, -1), 4),
           # (aim / fire / lower facing up are set below, held out past his head)
           'down': ((-1, 5), (0, 1), 4)},
}
XBOW_OFFS = {'down': {'span': (2, 6)}, 'right': {'span': (4, 5)}, 'up': {'span': (1, 5)}}
LOADED = ('ready', 'run', 'aim', 'lower', 'down')
XBOW_STEPS = [
    dict(sword='ready'),
    dict(sword='aim', legs=((-2, 0), (2, 0))),
    dict(sword='aim', legs=((-2, 0), (2, 0)), fx='steady'),
    dict(sword='fire', legs=((-3, 0), (2, 0)), lean=-1, fx='bolt0'),
    dict(sword='fire', legs=((-3, 0), (2, 0)), lean=-1, fx='bolt1'),
    dict(sword='lower', fx='bolt2'),
    dict(sword='reload', oh='span', bob=1),
    dict(sword='ready'),
]
XBOW_RUN_STEPS = [
    dict(sword='run'),
    dict(sword='aim'),
    dict(sword='fire', fx='bolt0'),
    dict(sword='fire', fx='bolt1'),
    dict(sword='lower', fx='bolt2'),
    dict(sword='reload', oh='span'),
    dict(sword='reload', oh='span'),
    dict(sword='run'),
]
EMBER = ('#FFF6C8', '#FFB040', '#E0602A')


def _xbow_effect(L, v, p, w):
    """The bolt leaves the muzzle in a shower of sparks (the game flies it: projectiles.py's bolt)."""
    fx = fx_canvas(L)
    f = p.fx or ''
    if not f or p._hand is None:
        return
    hand, d = p._hand, p._d
    u = unit(d)
    if v == 'down':
        u = (-u[0], u[1])
    n = p._n + w.reach
    muzzle = (hand[0] + u[0] * (n + 1), hand[1] + u[1] * (n + 1))
    a = AIM[v]
    mx, my = round(muzzle[0]), round(muzzle[1])
    if f == 'steady':
        fx.raw({(mx, my): EMBER[0]})
    elif f == 'bolt0':      # the shot: sparks at the muzzle
        fx.raw({(mx, my): EMBER[0], (mx + 1, my): EMBER[1], (mx - 1, my): EMBER[1], (mx, my - 1): EMBER[1],
                (mx, my + 1): EMBER[1], (mx + 2, my - 1): EMBER[2], (mx - 2, my + 1): EMBER[2],
                (mx + 1, my + 2): EMBER[2]})
        spawn('bolt', (muzzle[0] + a[0] * 10, muzzle[1] + a[1] * 10), a)
    elif f == 'bolt1':      # smoke curling off the muzzle
        fx.raw({(mx + a[0] * 2, my - 1): '#B8A8A8', (mx + a[0] * 3 + 1, my - 2): '#8E8088'})


XBOW = Stance(
    'crossbow', 'Crossbow',
    actions={
        'idle': (10, lambda i: Pose(dict(_idle(i), sword='ready'))),
        'run': (8, lambda i: Pose(dict(_run(i), sword='run', swing=0))),
        'attack': (8, lambda i: Pose(dict(XBOW_STEPS[i], wave=i))),
        'run_attack': (8, lambda i: Pose(dict(figure._run(i), swing=0, **XBOW_RUN_STEPS[i]))),
        'hurt': (5, lambda i: Pose(dict(_hurt(i), sword='ready'))),
        'death': (7, lambda i: Pose(dict(_death(i), sword='down' if i else 'ready'))),
    },
    poses=XBOW_POSES, offs=XBOW_OFFS, grip={'*': 3}, rest=(), hold_out=False,
    behind={'down': (), 'right': (), 'up': ('aim', 'fire', 'lower')},
    up_raise=('aim', 'fire', 'lower'), up_hidden=(), off_hidden=('aim', 'fire', 'lower', 'ready', 'run'),
    effect=_xbow_effect)
# from behind the crossbow is raised at his right shoulder, out past his head, so it shows and
# the bolt leaves its muzzle (the arm comes out at the capelet's edge)
XBOW.poses['up'].update({'aim': ((-2, -5), (0, -1), 4), 'fire': ((-2, -6), (0, -1), 4),
                         'lower': ((-1, -1), (0, -1), 4)})
# while spanning it his left hand leaves the stock for the string
_xgrip = XBOW.off_hand
XBOW.off_hand = lambda view, p, sh, hand, d: (
    (sh[0] + XBOW_OFFS[view]['span'][0], sh[1] + XBOW_OFFS[view]['span'][1]) if p.oh == 'span'
    else _xgrip(view, p, sh, hand, d))


def crossbow(kind):
    """hand: small and light; windlass: a crank wheel at the back to span it; arbalest: heavy,
    a steel prod and a stirrup at the front."""
    n_add, span = {'hand': (-1, 3), 'windlass': (0, 4), 'arbalest': (1, 5)}[kind]
    stock = ('#A87A4A', '#6E4A2C') if kind != 'arbalest' else ('#7A5236', '#4A3222')
    prod = WOOD[1] if kind == 'hand' else STEEL[2] if kind == 'arbalest' else WOOD[2]

    def draw(c, view, hand, d, n, p):
        u = unit(d)
        n = max(3, n + n_add)
        cells = shaft({}, hand, u, -2, n, stock[0], stock[1])
        front = at(hand, u, n - 1)
        # the prod across the front, its tips bent back
        tips = []
        for k in range(-span, span + 1):
            back = 1 if abs(k) == span else 0
            q = at(front, u, -back, k)
            cells[q] = prod
            if abs(k) == span:
                tips.append(q)
        loaded = p.sword in LOADED
        nut = at(hand, u, 1) if loaded or p.sword == 'reload' else at(front, u, -1)
        strn = {}
        for t in tips:
            for q in figure._line(t, nut)[1:]:
                strn[q] = '#F6EEDA'
        if loaded:              # the bolt in the groove
            for i in range(1, n + 2):
                cells[at(hand, u, i)] = '#8E5E3C' if i < n + 1 else STEEL[0]
            cells[at(hand, u, n + 1)] = STEEL[0]
        if kind == 'windlass':
            cells.update({at(hand, u, -2, 1): GOLD[1], at(hand, u, -3, 1): GOLD[2], at(hand, u, -2, 2): GOLD[2]})
        if kind == 'arbalest':
            cells.update({at(front, u, 2, 0): STEEL[3], at(front, u, 2, 1): STEEL[3], at(front, u, 2, -1): STEEL[3]})
        c.part(cells)
        c.raw({q: v for q, v in strn.items() if q not in cells})
    return draw, n_add


# ===========================================================================
# The weapons
# ===========================================================================
WEAPONS = {}


def _add(w):
    WEAPONS[w.name] = w
    return w


ARMING = _add(Weapon('arming-sword', 'Arming Sword & Buckler', KNIGHT, sword_blade(-1), shield('buckler'), reach=-1))
BROAD = _add(Weapon('broadsword', 'Broadsword & Heater', KNIGHT, sword_blade(0, broad=True), shield('heater')))
LONG = _add(Weapon('longsword', 'Longsword & Tower Shield', KNIGHT, sword_blade(2, grip=2), shield('tower'),
                   reach=2))
WOODSMAN = _add(Weapon('woodsmans-axe', "Woodsman's Axe", HEAVY, axe('woodsman')))
BEARDED = _add(Weapon('bearded-axe', 'Bearded Axe', HEAVY, axe('bearded'), reach=1))
GREAT_AXE = _add(Weapon('great-axe', 'Great Axe', HEAVY, axe('great'), reach=2))
MALLET = _add(Weapon('mallet', 'Mallet', HEAVY, maul('mallet')))
WARHAMMER = _add(Weapon('warhammer', 'Warhammer', HEAVY, maul('warhammer'), reach=1))
GREAT_MAUL = _add(Weapon('great-maul', 'Great Maul', HEAVY, maul('great'), reach=1))

_knives, _knives_off = dagger('knives')
_fang, _fang_off = dagger('fang')
_kris, _kris_off = dagger('kris')
KNIVES = _add(Weapon('twin-knives', 'Twin Knives', DAGGERS, _knives, _knives_off))
FANGS = _add(Weapon('fang-daggers', 'Fang Daggers', DAGGERS, _fang, _fang_off))
KRIS = _add(Weapon('kris-pair', 'Kris Pair', DAGGERS, _kris, _kris_off, reach=1))
SHORTBOW = _add(Weapon('shortbow', 'Shortbow', BOW, arrow_nocked, bow('short'), extra=quiver('short')))
RECURVE = _add(Weapon('recurve-bow', 'Recurve Bow', BOW, arrow_nocked, bow('recurve'), extra=quiver('recurve')))
LONGBOW = _add(Weapon('longbow', 'Longbow', BOW, arrow_nocked, bow('long'), extra=quiver('long')))
_walk, _walk_r = staff('walking')
_crook, _crook_r = staff('crook')
_orb, _orb_r = staff('orb')
WALKING = _add(Weapon('walking-staff', 'Walking Staff', STAFF, _walk, reach=_walk_r))
CROOK = _add(Weapon('crook-staff', 'Crook Staff', STAFF, _crook, reach=_crook_r))
ORB = _add(Weapon('orb-staff', 'Orb Staff', STAFF, _orb, reach=_orb_r))
_hand_x, _hand_r = crossbow('hand')
_wind_x, _wind_r = crossbow('windlass')
_arb_x, _arb_r = crossbow('arbalest')
HAND_XBOW = _add(Weapon('hand-crossbow', 'Hand Crossbow', XBOW, _hand_x, reach=_hand_r))
WINDLASS = _add(Weapon('windlass-crossbow', 'Windlass Crossbow', XBOW, _wind_x, reach=_wind_r))
ARBALEST = _add(Weapon('arbalest', 'Arbalest', XBOW, _arb_x, reach=_arb_r))

STANCES = [KNIGHT, HEAVY, DAGGERS, BOW, STAFF, XBOW]


# ---------------------------------------------------------------------------
# The cast (figure.CAST_BODY): each stance's weapon on the casting body. The raised poses hold
# the weapon up as the light gathers above him; the bow and crossbow are held ready.
# ---------------------------------------------------------------------------
CAST_SEQ = {
    KNIGHT: [dict(sword=s, oh=o) for s, o in zip(figure.SWORD_CAST, ['rest', 'rest', 'guard', 'guard', 'guard',
                                                                      'guard', 'rest', 'rest'])],
    HEAVY: [dict(sword=s) for s in ['ready', 'lift', 'lift', 'high', 'high', 'high', 'lift', 'ready']],
    DAGGERS: [dict(LOW, sword=s, oh=o) for s, o in zip(['ready', 'cock', 'cock', 'cross', 'cross', 'cross', 'cock', 'ready'],
                                                       ['rest', 'rest', 'rest', 'cross', 'cross', 'cross', 'rest', 'rest'])],
    BOW: [dict(sword=s, oh=o) for s, o in zip(['ready', 'ready', 'nock', 'draw', 'draw', 'draw', 'ready', 'ready'],
                                              ['rest', 'rest', 'aim', 'aim', 'aim', 'aim', 'rest', 'rest'])],
    STAFF: [dict(sword=s) for s in figure.SWORD_CAST],
    XBOW: [dict(sword='ready') for _ in range(8)],
}


def _cast_action(seq):
    def pose(i):
        body = dict(figure.CAST_BODY[i])
        step = dict(seq[i])
        if 'bob' in step:           # a low stance crouches deeper
            body['bob'] = body.get('bob', 0) + step.pop('bob')
        if 'legs' in step:
            step.pop('legs')
        return Pose(dict(body, wave=i, prev=seq[i - 1]['sword'], **step))
    return (8, pose)


for _st, _seq in CAST_SEQ.items():
    _st.actions['cast'] = _cast_action(_seq)
