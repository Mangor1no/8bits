"""What the Artificer builds, in the same solids and the same colours as he is (handdrawn/lio): the turret that he claps on the ground, the mine that he drops as he hops, the bomb that bounces, and the charge that sits on his
crossbow. All of them are clockwork: dark iron, brass cogs, and a fire inside that says how hot they are. Nothing is painted red: red is heat.

It writes sprites/summons/<name>.png and their entries in fx/arts.json. From art/src: python3 -m handdrawn.forge [picture.png [zoom [name]]]"""
import json
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image

from handdrawn.doubt.drawing import ball, hose, loft, rod
from handdrawn.lio.drawing import Eye, layers
from handdrawn.lio.gear import bolt, brass, iron, lying_open, thread
from handdrawn.lio.palette import DARK, PAL
from handdrawn.lio.skeleton import VIEWS, View, clamp, mix
from lib.pen import Canvas, flat
from lib.plate import Frame, dot, ring, turned, unit
from lib.tables import compact

W, H, CX, GY = 96, 96, 48, 72
SIZE = .9                                            # pixels to a unit: the turret comes up to his eyes (he has .82 of them himself, and at that its bow was a tangle)
OUT = Path(__file__).resolve().parents[2] / 'sprites'
DIRS = {'down': 'down', 'left': 'side-left', 'right': 'side', 'up': 'up', 'down-left': 'down-side-left', 'down-right': 'down-side', 'up-left': 'up-side-left', 'up-right': 'up-side'}
FIRE = '°±²³N'                                       # what glows: from a dull red to white


def fire(k):
    return FIRE[int(clamp(k, 0, .999) * len(FIRE))]


def cog(e, f, inner, outer, teeth, turn, low, high, snap, part, paint):
    """A flat wheel with square teeth, lying in the frame f."""
    n = teeth * 6
    edge = [((outer if i % 6 < 3 else inner), math.radians(turn + 360 * (i - 1) / n)) for i in range(n)]
    rows = [[(r * k * math.cos(a), r * k * math.sin(a), t) for r, a in edge] for t, k in ((low, .94), (low + .2, 1), (high - .2, 1), (high, .94))]
    e.lay(part, loft(e, f, rows, snap), paint)


def composed(e):
    """The parts, each put in where the fewest of its neighbours lie wrong: whose line runs over whose."""
    over, names = {}, []
    for (x, y), (d, _, part, _) in e.at.items():
        if part not in names:
            names.append(part)
        for q in ((x + 1, y), (x, y + 1), (x + 1, y + 1), (x + 1, y - 1)):
            o = e.at.get(q)
            if o and o[2] != part:
                k = (part, o[2]) if d > o[0] else (o[2], part)
                over[k] = over.get(k, 0) + 1
    out = []
    for n in sorted(names, key=lambda n: -sum(1 for s in e.at.values() if s[2] == n)):
        out.insert(min(range(len(out) + 1), key=lambda i: sum(over.get((m, n), 0) for m in out[:i]) + sum(over.get((n, m), 0) for m in out[i:])), n)
    on = e.parts(out)
    for n in out:
        if n == 'string':
            on[n].edge, on[n].crease, on[n].thin = None, False, True
        if n == 'spark':                            # what burns has no dark line round it
            on[n].edge, on[n].crease = None, False
        on[n].view = e.v
    return [on[n] for n in out if on[n].mask.getbbox()]


def round_off(e, part):
    """A ball has no nub of a pixel or two on its sides."""
    for k in (0, 1):
        for pick in (min, max):
            mine = [q for q, s in e.at.items() if s[2] == part]
            if mine:
                end = pick(q[k] for q in mine)
                bit = [q for q in mine if q[k] == end]
                if len(bit) < 4:
                    for q in bit:
                        del e.at[q]


def eye(name):
    e = Eye(Canvas(W, H, CX, GY), View(VIEWS[name]))
    e.k = SIZE
    return e


class Thing:
    kit = 'crossbow'                                # (for lio.drawing.layers: a string goes over whatever is under it)


# ---- the turret: three iron legs that stay where they stand, a furnace between them, a wheel, and on it a crossbow with a boiler for a back
class Turret(Thing):
    """fold: how far its legs are drawn in; wide: how far they stand; up: how much too high its head is; kick: how far that has been thrown back, tip: how far it bows; arms: how far its bow is folded back; pull: how far the
    string is drawn; glow: how hot it is; turn: where its wheel stands; air: how high all of it is off the ground; lid: how far the flap of its chimney is up"""

    def __init__(self, fold=0.0, wide=1.0, up=0.0, kick=0.0, tip=0.0, arms=0.0, pull=1.0, bolt=True, glow=.5, turn=0.0, air=0.0, lid=0.0, head=True):
        self.__dict__.update({k: v for k, v in locals().items() if k != 'self'})


def head_of(p, z):
    a = math.radians(p.tip)
    return Frame((-p.kick * math.cos(a), 0, z + 6.6 + p.kick * math.sin(a))).turned(pitch=p.tip)


def spots(name):
    """Where its bolt leaves it, and where its chimney ends: in the picture, from the ground under it."""
    v, f = View(VIEWS[name]), head_of(Turret(), 12.4)
    return [[round(x), round(-y)] for x, y in (v.at(*(SIZE * c for c in f(*q))) for q in ((13.0, 0, 1.7), (-7.6, 0, 9.8)))]


def turret(name, p):
    e = eye(name)
    yaw = e.v.yaw

    def at(phi, far, z):                            # a place on what doesn't turn with its head: phi is where one sees it (0 to the right, 90 to us)
        a = math.radians(phi + yaw)
        return far * math.cos(a), far * math.sin(a), z + p.air
    ground = e.spot((0, 0, p.air))
    low = mix(9.0, 6.0, p.fold) + min(0, p.up) * .5
    for i, phi in enumerate((36, 144, 268)):        # its legs
        hip, knee, foot = at(phi, 2.6, low), at(phi, mix(8.6 * p.wide, 4.6, p.fold), low + mix(1.8, 1.0, p.fold)), at(phi, mix(12.2 * p.wide, 5.2, p.fold), mix(.6, 1.4, p.fold))
        e.lay(f'leg {i}', rod(e, hip, knee, ((0, 1.3), (1, 1.45)), ground, n=10), iron)
        e.lay(f'leg {i}', rod(e, knee, foot, ((-.05, 1.5), (.74, 1.1), (.76, 1.75), (1, 2.0)), ground, n=10), lambda s: brass(s) if s.t > .74 * math.dist(knee, foot) else iron(s))
        e.lay(f'leg {i}', ball(e, knee, 1.85, ground, n=10), brass)
    a = math.radians(90 + yaw)
    seat = Frame((0, 0, p.air + low - 9), (math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0), (0, 0, 1))

    def furnace(s):
        if s.cap < 0 or s.t < 4.6:
            return iron(s)
        if abs(s.a) < 47 and 5.7 < s.t < 9.6:       # its grate, and the fire behind it
            if abs(s.a) > 39 or s.t < 6.2 or s.t > 9.1:
                return '<'
            return '¡' if abs(abs(s.a) - 14) < 4.5 else fire(p.glow - .08 - abs(s.t - 6.8) * .16)
        return iron(s)
    e.lay('furnace', loft(e, seat, turned((3.6, 2.6), (4.8, 4.5), (10.4, 4.8), (11.4, 4.0), n=24), ground), furnace)
    if not p.head:
        return composed(e)
    z = p.air + low + 3.4 + p.up
    wheel = Frame((0, 0, z))
    snap = e.spot((0, 0, z))

    def toothed(s):
        far = math.hypot(s.p[0], s.p[1])
        if s.cap > 0:
            return '¬' if far < 3.6 else '>' if far < 5.0 else '^'
        return '>' if far > 7.2 else '<'
    cog(e, wheel, 6.4, 8.8, 8, p.turn, 0, 2.2, snap, 'wheel', toothed)
    f = head_of(p, z)
    snap = e.spot(f.o)
    e.lay('post', rod(e, (0, 0, z + 1), f(0, 0, 0), ((0, 2.6), (1, 1.9)), snap, n=12), iron)
    # its stock
    e.lay('stock', rod(e, f(-5, 0, 0), f(9.4, 0, 0), ((0, 2.0), (.97, 1.75), (1, 1.5)), snap, n=12), lambda s: brass(s) if 11.4 < s.t < 12.8 else 'äåæ'[sum(s.light > t for t in (-.15, .45))])
    # its boiler, two bands round it, and a chimney
    e.lay('boiler', rod(e, f(-10.6, 0, 1.6), f(-3.6, 0, 1.6), ((0, 2.6), (.08, 3.5), (.92, 3.5), (1, 2.8)), snap, n=20),
          lambda s: (fire(p.glow + .1) if math.hypot(s.p[0], s.p[1]) < 1.5 else iron(s)) if s.cap < 0 else iron(s) if s.cap > 0 or abs(s.t - 1.5) < .55 or abs(s.t - 5.4) < .55 else brass(s))
    top = f(-7.6, 0, 9.4)
    e.lay('chimney', rod(e, f(-7.2, 0, 4.4), top, ((0, 1.35), (.66, 1.35), (.7, 2.0), (1, 2.2)), snap, n=12), lambda s: (fire(p.glow + .2) if math.hypot(s.p[0], s.p[1]) < 1.3 else iron(s)) if s.cap > 0 else iron(s))
    # its bow
    m, half, tight = 8, 12.5, 1 - .07 * max(0, p.pull)
    way = f.way(1, 0, 0)
    g, n = lying_open(yaw, way)
    off = lambda d, k, u=0.0: tuple(o + d * w + k * a + u * b for o, w, a, b in zip(f(0, 0, .9), way, g, n))
    back = 4.6 + 1.8 * p.pull
    pts = []
    for i in range(2 * m + 1):
        u = i / m - 1
        open_ = (7.8 - back * abs(u) ** 1.9, u * half * tight)
        shut = (7.8 - 12.0 * abs(u), math.copysign(min(abs(u) * 14, 3.0), u))
        pts.append(off(*(mix(q, r, p.arms) for q, r in zip(open_, shut))))
    e.lay('bow', hose(e, pts, [(r, r) for i in range(2 * m + 1) for r in [1.7 - .7 * abs(i / m - 1)]], n, snap, n=10), lambda s: brass(s) if s.t < .1 or s.t > .9 else iron(s))
    e.lay('clamp', rod(e, off(7.2, -1.6), off(7.2, 1.6), ((0, 2.0), (1, 2.0)), snap, n=10), brass)
    nut = -2.6
    if p.arms < .5:
        tips = [q[0] for q in ((7.8 - back, 0),)]
        middle = off(mix(tips[0], nut, clamp(p.pull, 0, 1)) + (1.6 * -p.pull if p.pull < 0 else 0), 0, .8)
        for q in (pts[0], pts[-1]):
            thread(e, q, middle, 'string', lambda t: 'ã', snap)
    if p.bolt:
        bolt(e, lambda d: f(d, 0, 2.6), nut + .4, 12.6, snap, .9 if p.glow > .85 else .3)
    return composed(e)


BUILD = [Turret(fold=1, arms=1, up=-3, air=7, pull=0, bolt=False, glow=.1), Turret(fold=.8, arms=1, up=-5.5, pull=0, bolt=False, glow=.15), Turret(wide=1.16, arms=1, up=-5, pull=0, bolt=False, glow=.3, turn=-24),
         Turret(wide=.9, arms=.9, up=3.2, tip=-9, pull=0, bolt=False, glow=.6, turn=0), Turret(arms=-.12, up=1, tip=4, pull=-.4, bolt=False, glow=.75, turn=12), Turret(up=-.8, pull=.5, kick=1, bolt=False, glow=.6, turn=24), Turret(glow=.6)]
IDLE = [Turret(glow=.42), Turret(glow=.55, turn=9), Turret(up=-1, glow=.7, turn=18), Turret(up=-1, glow=.55, turn=27)]
FIRE = '°±²³N'
SHOOT = [Turret(kick=3.4, pull=-.7, bolt=False, glow=1, tip=-3), Turret(kick=5.2, up=.6, pull=-.2, bolt=False, glow=.9, tip=-10, wide=1.05), Turret(kick=2.0, pull=0, bolt=False, glow=.7, tip=3, turn=12), Turret(kick=-.6, pull=.5, bolt=False, glow=.6, turn=24),
         Turret(up=-.6, pull=1.0, bolt=True, glow=.75, turn=36), Turret(glow=.5, turn=36)]
SHUT = [Turret(up=-1, kick=-1, pull=.3, bolt=False, glow=.95, tip=7), Turret(up=1.5, arms=.85, pull=0, bolt=False, glow=.6, tip=-6, turn=-20), Turret(fold=.3, wide=1.0, arms=1, up=-5, pull=0, bolt=False, glow=.3), Turret(fold=1, arms=1, up=-5.5, pull=0, bolt=False, glow=.12)]


# ---- what is round and thrown: it turns over in the air
def tumbled(p, z):
    return Frame((0, 0, z)).turned(pitch=p.roll, roll=p.lean)


class Mine(Thing):
    """open: how far its claws are out; roll: how far it has turned over; glow: how bright its eye is; turn: where its wheel stands; air: how high it is; pop: how far its lid has sprung up"""

    def __init__(self, open=1.0, roll=0.0, lean=0.0, glow=.3, turn=0.0, air=0.0, pop=0.0):
        self.__dict__.update({k: v for k, v in locals().items() if k != 'self'})


def mine(name, p):
    e = eye(name)
    f = tumbled(p, 3.6 + p.air + 1.2 * p.pop).turned(pitch=0 if p.roll else 24)
    snap = e.spot(f.o)
    for i in (28, 152, 270):                        # its claws
        a = math.radians(i + e.v.yaw)
        r = mix(5.0, 9.4, p.open)
        e.lay('claws', rod(e, f(4.4 * math.cos(a), 4.4 * math.sin(a), .4), f(r * math.cos(a), r * math.sin(a), mix(-1.8, -2.6, p.open)), ((0, 1.1), (1, 1.2)), snap, n=8), iron)
    cog(e, f, 5.9, 7.4, 9, p.turn, -1.7, .7, snap, 'wheel', lambda s: brass(s) if s.cap or s.light > -.2 else '<')
    e.lay('body', loft(e, f, turned((-2.4, 3.4), (-1.7, 5.0), (0, 5.4), n=22), snap), iron)
    g = Frame(f(0, 0, 1.5 * p.pop), f.f, f.r, f.u)
    if p.pop:
        e.lay('spring', rod(e, f(0, 0, 0), g(0, 0, .6), ((0, 2.6), (1, 2.6)), snap, n=12), lambda s: fire(.9))
    e.lay('lid', loft(e, g, turned((.4, 4.6), (1.2, 4.5), (2.3, 3.6), (2.9, 2.4), n=22), snap), lambda s: '¡¬¬¯'[sum(s.light > t for t in (-.2, .3, .8))] if s.t > .9 else '<')
    e.lay('spark', ball(e, g(0, 0, 2.3), 1.9, snap, n=12), lambda s: fire(p.glow + (.12 if s.light > .5 else 0)))
    return composed(e)


class Bomb(Thing):
    """big: how big it is; roll, lean: how it has turned over; heat: 0 to 1; flat: how far it is pressed flat by the ground (below 0: drawn long as it leaves it); fuse: how much of that is left"""

    def __init__(self, big=7.6, roll=0.0, lean=0.0, heat=0.0, flat=0.0, fuse=1.0, spark=0):
        self.__dict__.update({k: v for k, v in locals().items() if k != 'self'})


HOT = ['¡¡¬¯', '°±±²', '±²³N']                      # cold iron, red-hot, white-hot: hotter with every bounce


def bomb(name, p, only=None):
    e = eye(name)
    tall, broad = 1 - .3 * p.flat, 1 + .2 * p.flat
    c = (0, 0, p.big * tall)
    f = Frame(c).turned(pitch=p.roll, roll=p.lean)
    snap = e.spot(c)
    press = lambda q: (q[0] * broad, q[1] * broad, c[2] + (q[2] - c[2]) * tall)
    skin = HOT[int(clamp(p.heat, 0, .999) * 3)]
    small = p.big < 5

    def paint(s):
        k = sum(s.light > t for t in (-.25, .25, .8))
        if abs(s.p[2]) < (.15 if small else .14) * p.big:               # a band of brass round its middle, with rivets
            return '<' if not small and abs(s.p[2]) < .5 and int(s.a / 24 + 30) % 2 and s.light < .7 else brass(s)
        if not small and .16 * p.big < s.p[2] < .27 * p.big or not small and -.27 * p.big < s.p[2] < -.16 * p.big:
            return skin[max(0, k - 1)]
        return skin[k]
    rows = turned(*((p.big * math.sin(math.radians(a)), max(.3, p.big * math.cos(math.radians(a)) ** (1 - .3 * max(0, p.flat)))) for a in (-86, -74, -58, -40, -20, 0, 20, 40, 58, 74, 86)), n=36)
    e.lay('ball', loft(e, f, rows, snap, placed=[[press(f(*q)) for q in r] for r in rows]), paint)
    round_off(e, 'ball')
    r = p.big
    cap = lambda *q: press(f(*q))
    e.lay('cap', rod(e, cap(0, 0, .86 * r), cap(0, 0, 1.24 * r), ((0, .36 * r), (.7, .36 * r), (1, .26 * r)), snap, n=10), iron)
    end = .62 * r * p.fuse
    if p.fuse:                                      # its fuse, and what burns at the end of it
        q = [cap(0, 0, 1.2 * r), cap(.1 * r, 0, 1.24 * r + .5 * end), cap(.35 * r * p.fuse, 0, 1.24 * r + end)]
        e.lay('fuse', hose(e, q, [(.75, .75)] * 3, (0, 1, 0), snap, n=8), lambda s: 'E' if s.light > .1 else 'C')
        if only == 'spark':
            x, y = e.px(q[-1])
            return [round(x), round(-y), int(e.v.near(q[-1][0], q[-1][1]) > -.35 * r)]
        e.lay('spark', ball(e, q[-1], (1.5 if small else 1.9) + .35 * (p.spark % 2), snap, n=8), lambda s: 'N' if s.light > (.0 if p.spark % 2 else .35) else 'M')
    return composed(e)


SPIN = [dict(roll=45 * i, lean=14 * math.sin(math.radians(45 * i + 40))) for i in range(8)]
THINGS = {                                          # name: (title, cell, anchor, directions, what draws it, {action: (fps, poses)})
    'ballista-turret': ('Ballista Turret', (56, 56), (28, 44), list(DIRS), turret, {'build': (12, BUILD), 'idle': (6, IDLE), 'fire': (14, SHOOT), 'fold': (12, SHUT)}),
    'forge-mine': ('Clockwork mine', (32, 32), (16, 22), ['down'], mine, {
        'toss': (16, [Mine(open=0, turn=0, glow=.5, air=4, **q) for q in SPIN]), 'land': (14, [Mine(open=.2, glow=.2, air=0), Mine(open=1.25, glow=1, air=1.6), Mine(open=1, glow=.9)]),
        'idle': (10, [Mine(turn=5 * i, glow=(.95, 1, .7, .4, .25, .2, .2, .2)[i]) for i in range(8)]), 'blow': (16, [Mine(open=1.15, glow=1, pop=.7), Mine(open=1.3, glow=1, pop=2.0, air=1)])}),
    'forge-bomb': ('Bouncing Bomb', (36, 36), (18, 29), ['down'], bomb, {
        **{f'spin-{h}': (16, [Bomb(heat=h / 2.6, fuse=1 - .33 * h, spark=i, **q) for i, q in enumerate(SPIN)]) for h in range(3)},
        **{f'bounce-{h}': (16, [Bomb(heat=h / 2.6 + .1, fuse=1 - .33 * h, flat=1), Bomb(heat=h / 2.6 + .1, fuse=1 - .33 * h, flat=-.55, roll=20)]) for h in range(3)}}),
    'forge-charge': ('Scatter Charge', (24, 24), (12, 16), ['down'], bomb, {'spin-0': (16, [Bomb(big=3.6, spark=i, **q) for i, q in enumerate(SPIN)])}),
}


def one(job):
    thing, action, i, d = job
    _, (w, h), (ax, ay), _, draw, acts = THINGS[thing]
    got = layers(lambda p: draw(DIRS[d], p), acts[action][1][i], DARK)
    im = flat(got, PAL)
    out = im.crop((CX - ax, GY - ay, CX - ax + w, GY - ay + h))
    lost = sum(1 for a in im.getchannel('A').getdata() if a) - sum(1 for a in out.getchannel('A').getdata() if a)
    return out.size, out.tobytes(), lost


def jobs(names):
    return [(t, a, i, d) for t in names for a, (_, ps) in THINGS[t][5].items() for i in range(len(ps)) for d in THINGS[t][3]]


def drawn(names=tuple(THINGS)):
    todo = jobs(names)
    with ProcessPoolExecutor() as ex:
        got = {}
        for j, (size, data, lost) in zip(todo, ex.map(one, todo, chunksize=4)):
            got[j] = Image.frombytes('RGBA', size, data)
            if lost:
                print('cut off:', j, lost)
        return got


def picture(got, path, zoom, name):
    _, (w, h), _, dirs, _, acts = THINGS[name]
    per = [(a, i) for a, (_, ps) in acts.items() for i in range(len(ps))]
    if len(dirs) > 1:
        sheet = Image.new('RGBA', (w * len(per), h * len(dirs)), (86, 118, 74, 255))
        for c, (a, i) in enumerate(per):
            for r, d in enumerate(dirs):
                sheet.alpha_composite(got[name, a, i, d], (c * w, r * h))
    else:
        most = max(len(ps) for _, ps in acts.values())
        sheet = Image.new('RGBA', (w * most, h * len(acts)), (86, 118, 74, 255))
        for r, (a, (_, ps)) in enumerate(acts.items()):
            for i in range(len(ps)):
                sheet.alpha_composite(got[name, a, i, dirs[0]], (i * w, r * h))
    if len(sys.argv) > 4:
        l, t, r, b = map(int, sys.argv[4].split(','))
        sheet = sheet.crop((l * w, t * h, r * w, b * h))
    sheet = sheet.convert('RGB').resize((sheet.width * zoom, sheet.height * zoom), Image.NEAREST)
    sheet.save(path)
    print(path, sheet.size)


def write(got):
    book = OUT / 'fx/arts.json'
    data = json.loads(book.read_text())
    for name, (title, (w, h), anchor, dirs, draw, acts) in THINGS.items():
        cols, rows = max(len(ps) for _, ps in acts.values()), len(acts) * len(dirs)
        sheet, entry = Image.new('RGBA', (w * cols, h * rows)), []
        for a, (action, (fps, ps)) in enumerate(acts.items()):
            entry.append({'action': action, 'frames': len(ps), 'first_row': a * len(dirs), 'fps': fps})
            if draw is bomb:                        # where its fuse burns, and whether one sees that
                entry[-1]['spark'] = [bomb('down', p, 'spark') for p in ps]
            for r, d in enumerate(dirs):
                for i in range(len(ps)):
                    sheet.paste(got[name, action, i, d], (i * w, (a * len(dirs) + r) * h))
        sheet.save(OUT / f'summons/{name}.png', optimize=True)
        data['summons'][name] = {'title': title, 'sheet': f'../summons/{name}.png', 'frame': [w, h], 'anchor': list(anchor), 'directions': dirs, 'actions': entry}
        if draw is turret:
            data['summons'][name].update(zip(('muzzle', 'chimney'), ({d: spots(DIRS[d])[k] for d in dirs} for k in (0, 1))))
        print(name, sheet.size)
    book.write_text(compact(data))


if __name__ == '__main__':
    if len(sys.argv) > 1:
        which = sys.argv[3] if len(sys.argv) > 3 else 'ballista-turret'
        picture(drawn((which,)), sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 3, which)
    else:
        write(drawn())
