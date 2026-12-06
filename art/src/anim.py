"""The hero's battle animations, for every rank and both looks.

Every frame is 48 x 48. The hero's 24 x 32 body sits at (12, 7), so the
point between the soles is (24, 38): the same anchor as the aura frames.
Enemies stand to the right, so attacks swing to the right.

Actions (frames): idle 4, walk 6, attack 6, hurt 2, skill 6, victory 4, ko 4.
The weapon is the plain sword from the flour cupboard; class weapons swap in
on the same hand anchor.
"""
import math

from hero3 import BASE, _ranked_parts

W, H = 48, 48
OX, OY = 12, 7                            # where the 24 x 32 hero sits
OUT = BASE['o']

ACTIONS = [('idle', 4), ('walk', 6), ('attack', 6), ('hurt', 2),
           ('skill', 6), ('victory', 4), ('ko', 4)]

# Fixed places on the 24 x 32 skeleton.
LANTERN = ({(5, 24), (6, 24)} | {(x, y) for x in range(2, 7) for y in range(25, 29)}
           | {(3, 29), (4, 29), (5, 29)})
L_ARM = {(3, 22), (4, 22), (5, 22), (6, 22), (4, 23), (5, 23), (6, 23)}
R_ARM = {(17, 22), (18, 22), (19, 22), (20, 22), (17, 23), (18, 23), (19, 23)}
L_LEG = {(x, y) for x in range(6, 12) for y in range(26, 32)} - LANTERN
R_LEG = {(x, y) for x in range(12, 18) for y in range(26, 32)}
HEAD = {(x, y) for x in range(24) for y in range(0, 18)}
EYES = [(8, 10), (15, 10)]                # outer lash pixel of each eye

SWORD = {'edge': '#F2F6FA', 'blade': '#B8C2CE', 'guard': '#C8962A', 'grip': '#6E4028'}

# Lantern hanging straight from a raised hand; its top row is at the anchor.
LANTERN_HANG = ['.oLo.', 'oLLLo', 'oyYyo', 'oYzyo', 'ozzzo', '.oLo.']


class Body:
    """The hero as {(x, y): color} on the 24 x 32 skeleton grid."""

    def __init__(self, look, rank):
        rows, pal, _ = _ranked_parts(look, rank)
        self.pal = pal
        self.px = {(x, y): pal[ch] for y, row in enumerate(rows)
                   for x, ch in enumerate(row) if ch != '.'}
        self.rank = rank
        # colors sampled from the outfit, for redrawn arms
        g = lambda x, y: self.px.get((x, y), pal['s'])
        self.sleeve = (g(17, 21), g(19, 21))
        self.cuff = g(18, 22)
        self.hand = g(17, 23)

    def copy(self):
        b = object.__new__(Body)
        b.__dict__ = dict(self.__dict__)
        b.px = dict(self.px)
        return b

    # ---- basic edits -------------------------------------------------------
    def remove(self, pts):
        gone = {p for p in pts if p in self.px}
        for p in gone:
            del self.px[p]
        # close the hole: an emptied pixel next to a colored one becomes outline
        for (x, y) in gone:
            for n in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                c = self.px.get(n)
                if c is not None and c != OUT:
                    self.px[(x, y)] = OUT
                    break
        return self

    def take(self, pts):
        return {p: self.px[p] for p in pts if p in self.px}

    def shift(self, pts, dx, dy):
        part = self.take(pts)
        for p in part:
            del self.px[p]
        for (x, y), c in part.items():
            self.px[(x + dx, y + dy)] = c
        return self

    def move_all(self, dx, dy):
        self.px = {(x + dx, y + dy): c for (x, y), c in self.px.items()}
        return self

    def paint(self, pts_colors, outline=True):
        """Paint a shape on top, with a 1 px outline around it."""
        for p, c in pts_colors.items():
            self.px[p] = c
        if outline:
            shape = set(pts_colors)
            for (x, y) in shape:
                for n in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if n not in shape:
                        self.px[n] = OUT
            for p, c in pts_colors.items():
                self.px[p] = c
        return self

    def stamp(self, art, x0, y0, pal, outline=False):
        pts = {}
        for j, row in enumerate(art):
            for i, ch in enumerate(row):
                if ch != '.':
                    pts[(x0 + i, y0 + j)] = OUT if ch == 'o' else pal[ch]
        return self.paint(pts, outline)

    # ---- face --------------------------------------------------------------
    def eyes(self, kind):
        s = self.pal['s']
        for ex, sign in ((8, 1), (15, -1)):
            for dx in range(3):
                for y in (10, 11, 12):
                    self.px[(ex + sign * dx, y)] = s
            if kind == 'closed':          # a soft downward line
                for dx in range(3):
                    self.px[(ex + sign * dx, 12)] = OUT
            elif kind == 'squeeze':       # > <
                self.px[(ex, 10)] = OUT
                self.px[(ex + sign, 11)] = OUT
                self.px[(ex, 12)] = OUT
                self.px[(ex + sign * 2, 11)] = OUT
            elif kind == 'happy':         # ^ ^
                self.px[(ex, 12)] = OUT
                self.px[(ex + sign, 11)] = OUT
                self.px[(ex + sign * 2, 12)] = OUT
        return self

    # ---- limbs and props ---------------------------------------------------
    def arm(self, start, hand, side='R'):
        """A 2 px arm from the shoulder to a 2 x 2 hand, sleeve shaded."""
        (x0, y0), (x1, y1) = start, hand
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        pts = {}
        for i in range(n + 1):
            t = i / n
            x = round(x0 + (x1 - x0) * t)
            y = round(y0 + (y1 - y0) * t)
            near_hand = i >= n - 1
            pts[(x, y)] = self.cuff if near_hand else self.sleeve[0]
            if abs(x1 - x0) >= abs(y1 - y0):
                pts[(x, y + 1)] = self.cuff if near_hand else self.sleeve[1]
            else:
                pts[(x + (1 if side == 'R' else -1), y)] = (
                    self.cuff if near_hand else self.sleeve[1])
        hx_ = x1 + (1 if side == 'R' and abs(x1 - x0) >= abs(y1 - y0) else 0)
        for dx in (0, 1):
            for dy in (0, 1):
                pts[(hx_ + dx - (1 if side == 'L' else 0), y1 + dy - 1)] = self.hand
        return self.paint(pts)

    def sword(self, hand, ang, length=10):
        """The plain sword held at `hand`, pointing `ang` degrees (0 = right, -90 = up)."""
        t = math.radians(ang)
        ux, uy = math.cos(t), math.sin(t)
        pts = {}
        for i in range(-2, 0):            # grip behind the hand
            pts[(round(hand[0] + ux * i), round(hand[1] + uy * i))] = SWORD['grip']
        for i in range(1, length):
            x, y = round(hand[0] + ux * i), round(hand[1] + uy * i)
            pts[(x, y)] = SWORD['edge'] if i < length - 1 else SWORD['blade']
            # a second blade pixel on the shadow side
            px_, py_ = round(hand[0] + ux * i - uy), round(hand[1] + uy * i + ux)
            if i < length - 1:
                pts.setdefault((px_, py_), SWORD['blade'])
        gx, gy = round(hand[0] + ux), round(hand[1] + uy)
        for k in (-2, -1, 1, 2):          # cross-guard
            pts[(round(gx - uy * k), round(gy + ux * k))] = SWORD['guard']
        return self.paint(pts)

    def lantern_at(self, x, y):
        pal = {'L': self.pal['L'], 'y': self.pal['y'], 'Y': self.pal['Y'], 'z': self.pal['z']}
        return self.stamp(LANTERN_HANG, x - 2, y, pal)

    def flash(self, t=0.65):
        from px import mix
        self.px = {p: (c if c == OUT else mix(c, '#FFFFFF', t)) for p, c in self.px.items()}
        return self


def _arc(b, cx, cy, r, a0, a1, cols):
    """A slash arc: 2 px, bright outside."""
    for i in range(0, 61):
        a = math.radians(a0 + (a1 - a0) * i / 60)
        for k, c in enumerate(cols):
            rr = r - k
            b.px[(round(cx + math.cos(a) * rr), round(cy + math.sin(a) * rr))] = c


def _rays(b, cx, cy, r0, r1, cols, n=8, rot=0):
    for k in range(n):
        a = math.radians(rot + 360 * k / n)
        for r in range(r0, r1 + 1):
            b.px[(round(cx + math.cos(a) * r), round(cy + math.sin(a) * r))] = (
                cols[0] if r == r0 else cols[1])


# ---------------------------------------------------------------------------
# Actions. Each returns a list of Body frames.
# ---------------------------------------------------------------------------

def idle(b):
    head_down = lambda x: x.shift(HEAD, 0, 1)
    scarf_up = lambda x: x.shift({(xx, yy) for xx in range(19, 24) for yy in range(14, 22)
                                  if (xx, yy) in x.px and x.px[(xx, yy)] in
                                  (b.pal['R'], b.pal['r'], b.pal['q'])}, 0, -1)
    f0 = b.copy()
    f1 = head_down(b.copy())
    f2 = scarf_up(head_down(b.copy()))
    f3 = scarf_up(b.copy())
    return [f0, f1, f2, f3]


def walk(b):
    def step(lift_leg, lift, bob, sway):
        x = b.copy()
        if lift:
            x.shift(lift_leg, 0, -lift)
        x.shift(LANTERN, sway, 0)
        if bob:
            x.shift(set(x.px) - R_LEG - L_LEG, 0, bob)
        return x
    return [step(L_LEG, 0, 1, 0), step(L_LEG, 1, 0, 1), step(L_LEG, 2, -1, 1),
            step(R_LEG, 0, 1, 0), step(R_LEG, 1, 0, -1), step(R_LEG, 2, -1, -1)]


def attack(b):
    def pose(dx, hand, ang, arc=None, squash=False):
        x = b.copy().remove(R_ARM)
        if squash:
            x.shift(HEAD, 0, 1)
        x.sword(hand, ang)
        x.arm((18, 20), hand)
        if arc:
            _arc(x, 18, 19, *arc)
        return x.move_all(dx, 0)
    ready = pose(0, (21, 24), 55)
    return [ready,
            pose(-1, (21, 14), -110),
            pose(-2, (20, 13), -120, squash=True),
            pose(1, (26, 20), 0, arc=(13, -100, 15, ('#FFFFFF', '#FFE8A0'))),
            pose(1, (23, 25), 70, arc=(13, 10, 65, ('#FFE8A0', '#E8B04B'))),
            ready.copy()]


def hurt(b):
    f0 = b.copy().eyes('squeeze')
    f0.shift(HEAD, -1, 0)
    f0.paint({(19, 4): '#9ED6F0', (19, 5): '#6AB0DC', (18, 5): '#9ED6F0'})   # sweat drop
    f0.move_all(-2, 0)
    f1 = f0.copy().flash().move_all(1, 0)
    return [f0, f1]


def skill(b):
    light = (b.pal['Y'], b.pal['y'], b.pal['z'])

    def raise_(hand, burst=0):
        x = b.copy().remove(L_ARM | LANTERN)
        x.arm((5, 20), hand, side='L')
        lx, ly = hand[0] - 1, hand[1] + 1
        x.lantern_at(lx, ly)
        cx, cy = lx, ly + 3
        if burst == 1:
            _rays(x, cx, cy, 4, 5, (light[0], light[1]))
        elif burst == 2:
            _rays(x, cx, cy, 5, 7, (light[0], light[1]), rot=22.5)
            _arc(x, cx, cy, 8, 0, 360, (light[1],))
        return x
    lift = raise_((3, 17))
    up = raise_((1, 12))
    f3 = raise_((1, 12), 1).eyes('closed')
    f4 = raise_((1, 12), 2).eyes('closed')
    return [b.copy(), lift, up, f3, f4, lift.copy()]


def victory(b):
    def cheer(dy, arm_hand, eyes='happy'):
        x = b.copy().remove(R_ARM)
        x.arm((18, 20), arm_hand)
        x.eyes(eyes)
        return x.move_all(0, dy)
    crouch = b.copy().shift(HEAD, 0, 1)
    crouch.shift(set(crouch.px) - R_LEG - L_LEG, 0, 1)
    return [crouch, cheer(-3, (21, 12)), cheer(-2, (22, 11)), cheer(0, (21, 12))]


def _lying(b):
    """Rotate the hero onto their back, head to the left, on the ground line."""
    x = b.copy().eyes('closed')
    # rotate 90 deg counter-clockwise: (x, y) -> (y, 23 - x), then sit on row 31
    rot = {}
    for (xx, y), c in x.px.items():
        rot[(y - 4, (23 - xx) + 8)] = c
    x.px = rot
    return x


def ko(b):
    f0 = b.copy().eyes('squeeze').move_all(-1, 0)
    kneel = b.copy().eyes('closed')
    lan = kneel.take(LANTERN)
    kneel.remove(LANTERN | L_ARM)
    upper = {p: c for p, c in kneel.px.items() if p[1] <= 25}
    shoes = {p: c for p, c in kneel.px.items() if p[1] >= 29}
    kneel.px = dict(shoes)
    for (x, y), c in upper.items():
        kneel.px[(x, y + 4)] = c
    for (x, y), c in lan.items():         # the lantern drops beside them
        kneel.px[(x - 3, y + 2)] = c
    lying = _lying(b)
    dazed = lying.copy()
    for k, (x, y) in enumerate([(-1, 19), (3, 17), (7, 19)]):
        dazed.px[(x, y)] = '#FFF3C4' if k == 1 else '#C8BEDC'
    return [f0, kneel, lying, dazed]


BUILD = {'idle': idle, 'walk': walk, 'attack': attack, 'hurt': hurt,
         'skill': skill, 'victory': victory, 'ko': ko}


def frames(look, rank, action):
    """A list of 48 x 48 Sprites for one action."""
    from px import Sprite
    out = []
    for body in BUILD[action](Body(look, rank)):
        s = Sprite(W, H)
        for (x, y), c in body.px.items():
            s.px(x + OX, y + OY, c, pid=1)
        out.append(s)
    return out
