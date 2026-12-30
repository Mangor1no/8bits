"""The page wraiths: readers who stayed in the archive of Sylvanreach after the lamps had been put out, because they only wanted to finish the chapter. They have read so long in the Book that they are nearly pages themselves; their
spectacles are still polished."""
from .drawing import BRASS, LINEN, TAU, WINE, WOOD, Frame, across, arm, ball, eyes, grip_of, hose, loft, math, near, ring, skirt, skull, tones, torso, unit, worn
from .poses import _with, chain, hurt, standing
from .skeleton import Build

GOWN = tones('JKLMN', -.3, .12, .55, .86)
BUILD = Build(hip=5.6, thigh=2.6, shin=2.5, neck=4.6, skull=3.7, shoulder=(-.1, 2.9, 3.7), upper=3.2, lower=3.1, hands=((2.4, 5.2, 1.4), (4.6, -2.2, .6)))
ROBE = [ring(t, a, b, c, n=18) for t, a, b, c in ((-1.4, 2.6, 2.6, 2.8), (.8, 2.5, 2.5, 2.8), (2.8, 2.7, 2.8, 3.4), (3.9, 2.3, 2.3, 3.0), (4.9, 1.5, 1.5, 1.9))]
PAGES = [ring(t, a, b, c, n=30) for t, a, b, c in ((-6.3, 4.4, 4.9, 4.7), (-4.4, 3.8, 4.2, 4.1), (-2.2, 3.1, 3.4, 3.4), (.2, 2.6, 2.7, 2.9))]
BONNET = [ring(t, a, a, a, n=18) for t, a in ((-.4, 3.7), (.7, 3.7), (1.6, 3.2))]
THINGS = 'hat', 'held', 'left held'

SPEED = 42
STAND = standing(BUILD, way=(24, 66), off=(0, 20), lean=5.0, nod=3.0)
OUT = dict(tell=640, wind='struck_windup', play='struck', does='strike', shape='cross', at='lio', len=76, w=17, turn=45, dmg=30, push=8, fx='mob-struck', shake=2, ms=300)
FIGHT = dict(name='Page wraith', role='Throws pages', hp=1250, game_hp=42, speed=SPEED, r=6, top=27, keep=[66, 104], rest=[800, 1400], moves=[
    dict(id='struck', name='Struck Out', far=400, near=0, every=[4400, 6400], beats=[OUT, dict(OUT, tell=430, at='lead', turn=0, fx='mob-struck-plus', ms=520)],
         says=['it holds its hand high over the book; a big red cross lies over Lio', 'it strikes him out, and the ink bursts up along both lines: 30; and once more, straight, where he is running to', 'into one of the corners of the cross; and turn about for the second']),
    dict(id='leaves', name='Loose Leaves', far=130, near=0, every=[0, 0], beats=[
        dict(tell=440, wind='leaves_windup', play='leaves', does='shoots', shape='lanes', n=5, spread=22, len=120, w=16, what='mob-page', v=250, high=12, back=230, dmg=15, push=4, fx='mob-snip', ms=1220)],
        says=['its hand with the pages goes back over its shoulder; a fan of red', 'five pages, as sharp as knives: 15; they stop in the air, and come back into its hand: 15', 'go through between two of them, and be with it before they are back'])],
    card=dict(where='The archive of Sylvanreach', group=2, look='A reader who stayed after the lamps had been put out, only to finish the chapter. By now it is nearly pages itself: they hang from its gown, and it holds a hand of them like cards. The spectacles are still polished.'))


def idle_():
    """It reads, and turns over a page with every second breath."""
    out = []
    for i in range(6):
        a = TAU * i / 6
        out.append(_with(STAND, at=(0, 0, .4 * math.sin(a)), lift=.5 * math.sin(a), nod=(14, 14, 14, 6, 4, 10)[i], look=(-10, -6, -2, 8, 12, -4)[i], hang=-.3 * math.cos(a), flow=i / 6, leaf=(0, 0, 0, 0, 1, 2)[i]))
    return chain(out, loop=True)


def glide():
    out = []
    for i in range(6):
        a = TAU * i / 6
        out.append(_with(STAND, at=(.6, .5 * math.sin(a), .4 * math.cos(2 * a)), lean=15, nod=7, twist=5 * math.sin(a), look=-5 * math.sin(a), flow=i / 6, wind=(-1.2, .2 * math.sin(a), .25)))
    return chain(out, loop=True)


def leaves():
    """The hand of pages goes over to its left (2), round with all of it (1), and lets go (1); then it stands there with its arm out and waits for them (2)."""
    s = STAND
    on = dict(gone=('held',), seen={})
    return [
        _with(s, at=(-.6, -.2, 0), twist=-26, look=20, lean=5, nod=6, rh=(3.4, -1.6, 11.6), way=(-80, 40), lh=(2.2, -5.0, 7.6), flow=.1, seen={}),
        _with(s, at=(-1.4, -.4, .3), twist=-44, look=36, lean=1, nod=4, rh=(1.6, -4.0, 12.8), way=(-120, 44), lh=(.4, -5.6, 7.8), eyes='wide', wind=(.4, 0, -.2), flow=.3, seen={}),
        _with(s, at=(1.8, .2, -.4), twist=16, look=-10, lean=16, nod=8, rh=(7.2, 1.6, 11.4), way=(0, 8), lh=(-.6, -5.6, 8.4), eyes='wide', wind=(-1.4, 0, .5), flow=.5, seen={}),
        _with(s, at=(2.0, .3, -.4), twist=36, look=-28, lean=14, nod=8, rh=(4.6, 6.4, 10.6), lh=(.2, -5.4, 8.2), eyes='wide', wind=(-.5, 0, .3), flow=.7, **on),
        _with(s, at=(1.4, .2, -.2), twist=28, look=-22, lean=11, nod=6, rh=(4.0, 6.2, 10.0), lh=(.8, -5.2, 8.0), wind=(-.1, 0, .1), flow=.9, **on),
        _with(s, at=(1.0, .2, 0), twist=24, look=-18, lean=10, nod=6, rh=(3.8, 6.2, 9.8), lh=(1.0, -5.0, 8.0), flow=.1, **on),
    ]


def struck():
    """Its hand goes up over the book (2), and comes down through the air like a pen through a word (1), past it (2)."""
    s = STAND
    on = dict(gone=('held',), seen={})
    return [
        _with(s, at=(-.3, .1, .4), twist=10, look=-6, lean=0, nod=8, rh=(2.4, 5.0, 15.0), lh=(4.6, -2.6, 9.6), flow=.2, wind=(0, 0, .4), glow=1, **on),
        _with(s, at=(-.8, .2, 1.0), twist=18, look=-14, lean=-6, nod=2, rh=(1.0, 5.6, 17.4), lh=(4.8, -2.8, 11.0), eyes='wide', flow=.4, wind=(.2, 0, .7), glow=1, **on),
        _with(s, at=(1.4, -.2, -.9), twist=-18, look=12, lean=20, nod=14, rh=(6.4, -1.0, 8.0), lh=(2.4, -5.2, 8.6), eyes='wide', flow=.6, wind=(-.8, 0, 1.0), glow=1, **on),
        _with(s, at=(1.6, -.3, -1.0), twist=-30, look=22, lean=20, nod=14, rh=(3.6, -4.0, 5.6), lh=(1.8, -5.4, 8.4), flow=.8, wind=(-.2, 0, .5), glow=1, **on),
        _with(s, at=(.8, -.1, -.4), twist=-12, look=8, lean=12, nod=10, rh=(3.2, 1.0, 6.4), lh=(3.0, -4.2, 8.2), flow=.0, **on),
    ]


def death():
    """The pages go first, one gust and they are away; and the book falls shut on the floor, with the cap on it."""
    s = STAND
    top = BUILD.hip + 1 + BUILD.neck + BUILD.skull * 2 - 1.4
    away = dict(at=(-2.4, 0, .4), lean=-20, nod=-18, cock=12, twist=8, rh=(.4, 5.8, 10.6), lh=(.6, -5.4, 10.0), eyes='shut', wind=(1.0, 0, 1.0), gone=('held',), seen={})
    return [
        _with(s, at=(-1.8, 0, .2), lean=-22, nod=-22, cock=10, rh=(1.4, 5.8, 11.4), lh=(1.6, -5.4, 10.4), eyes='hurt', wind=(1.0, 0, .5), seen={}),
        _with(s, **away, melt=.16, loose={'left held': (2.4, -2.0, 1, 10.6, 20, 0), 'hat': (-1.8, 0, 0, top + 2.4, 0, -16, 14)}),
        _with(s, **away, melt=.36, loose={'left held': (2.6, -1.2, 1.4, 6.4, -30, 0), 'hat': (-.6, 3.4, 0, top + .2, 0, 8, -26)}),
        _with(s, **away, melt=.6, loose={'left held': (2.6, -.6, 1.6, 1.6, 10, 1), 'hat': (-.4, 6.6, 0, 9.4, 0, 10, -40)}),
        _with(s, **away, melt=.84, loose={'left held': (2.6, -.4, 1.6, 1.0, 6, 1), 'hat': (-.4, 8.6, 0, 3.2, 0, 4, -24)}),
        _with(s, **away, melt=1.1, loose={'left held': (2.6, -.4, 1.6, .8, 6, 1), 'hat': (-.4, 9.0, 0, 2.4, 0, 0, 10)}),
        _with(s, **away, melt=1.1, loose={'left held': (2.6, -.4, 1.6, .8, 6, 1), 'hat': (-.4, 9.0, 0, 1.4, 0, 0, 0)}),
    ]


def actions():
    one, two = leaves(), struck()
    return {
        'idle': (idle_(), 208), 'walk': (glide(), 83),
        'leaves_windup': (chain(one[:2], STAND), 167), 'leaves': (chain(one[2:], one[1]), 83),
        'struck_windup': (chain(two[:2], STAND), 208), 'struck': (chain(two[2:], two[1]), 83),
        'hurt': (hurt(STAND, far=1.8, rf=None, lf=None), 83), 'death': (chain(death(), STAND), 83)}


def written(s, across_, down):
    """A line of writing: dashes in rows."""
    return down % 2 < .85 and (across_ * 1.7 + (down // 2) * 1.3) % 3.4 < 2.5


def book(e, pose):
    """Open on its left hand, and turned to its face: whoever stands before it sees the red boards. A ribbon hangs from it."""
    snap, at, way, g = grip_of(e, pose, -1)
    if 'left held' in pose.loose:
        flat = pose.loose['left held'][5]
        f = Frame(at(0)).turned(yaw=math.degrees(math.atan2(way[1], way[0])), pitch=0 if flat else 30)
        lift = .3
    else:
        q = pose.palm(-1)
        f = Frame((q[0], q[1], q[2] + 1.8)).turned(yaw=pose.turn + .4 * pose.twist, pitch=-52)
        lift = 1.0
    long, half = 2.6, 3.5
    ink = 'V' if pose.glow else 'I'

    def paint(s):
        x, y, z = abs(s.p[0]), s.p[1], s.p[2]
        if y < .2 + lift * x / half:                # the boards
            return 'r' if x < .6 else 'D' if x > half - 1 and abs(z) > long - 1 else 's' if s.light < .35 else 't'
        if x < .5 or x > half - .3 or abs(z) > long - .3:
            return 'G'
        return ('R' if pose.glow else 'K') if x < half - .7 and written(s, x, z + 9) else ink
    for k in (1, -1):                               # (each half: the spine, its outer edge, and as thick as its pages)
        rows = [[(0, .0, t), (k * half, lift, t), (k * half, lift + 1.0, t), (0, .8, t)] for t in (-long, long)]
        e.lay('left held', loft(e, Frame(f.o, f.r, f.u, f.f), rows if k > 0 else [r[::-1] for r in rows], snap, hard=True), paint)
    if 'left held' in pose.loose and flat:          # its spectacles stay behind on the open page
        x, z = e.px(f(0, 0, lift + .8))
        e.stamp((near(x) - 4, near(z) + 2), ('DD...DD.', 'DVDEDVD.', '.DD.DD..'), 'left held', ('left held',))
    w = pose.wind
    e.lay('left held', hose(e, [f(-long, .2, .4), f(-long - .8, .4, -.8), tuple(p + 1.2 * a for p, a in zip(f(-long - .8, .7, -2.6), w))], [.55, .6, .5], across(e, (0, 0, 1)), snap, n=6), lambda s: 't' if s.light > -.2 else 's')


def cards(e, pose):
    """A hand of pages, spread."""
    snap, at, way, g = grip_of(e, pose, 1)
    for i, a in enumerate((-38, 0, 38)):
        c, k = math.cos(math.radians(a)), math.sin(math.radians(a))
        d, h = tuple(c * p + k * q for p, q in zip(way, g)), tuple(-k * p + c * q for p, q in zip(way, g))
        n = unit((d[1] * h[2] - d[2] * h[1], d[2] * h[0] - d[0] * h[2], d[0] * h[1] - d[1] * h[0]))
        r = unit((d[1] * n[2] - d[2] * n[1], d[2] * n[0] - d[0] * n[2], d[0] * n[1] - d[1] * n[0]))
        o = tuple(p + .5 * i * q for p, q in zip(at(.6), n))
        rows = [[(.2, -1.15, t), (.2, 1.15, t), (-.2, 1.15, t), (-.2, -1.15, t)] for t in (0, 5.4)]
        e.lay(('held', 'page', 'held')[i], loft(e, Frame(o, n, r, d), rows, snap, hard=True), lambda s, i=i: 'G' if 1.6 < s.t < 2.6 or 3.4 < s.t < 4.2 else 'I')


def glasses(k, top, low):
    """The spectacles: round, and too big for its face. The near eye, the bridge, the far eye; from the side the wire that goes back to its ear."""
    a, b = top, low
    return {0: ('DE..DE', a + 'DD' + a, b + '..' + b[::-1], 'DD..DD'), 1: ('DE.E', a + 'D' + a[1], b + '.' + b[1], 'DD.D'), 2: ('..DE', 'CC' + a, '..' + b, '..DD')}[k]


SEEN = {'open': ('VV', 'ih'), 'low': ('LL', 'hh'), 'shut': ('LL', 'KK'), 'wide': ('VV', 'ji'), 'hurt': ('hL', 'Lh')}


def draw(e, pose):
    def robe(s):
        if abs(s.a) < 34 and s.t > 2.4:             # the two white bands at its throat
            return 'K' if abs(s.a) < 7 else 'I'
        return 'w' if -.5 < s.t < .5 else GOWN(s, .28)
    torso(e, pose, ROBE, robe)

    def hem(s):                                     # gown above, pages below: each of them ends where it likes
        k = int((s.a % 360) // 24)
        if s.t < -6.1 + (0, .9, .2, 1.3, .5)[k % 5]:
            return None
        if s.t > -1.2 - (.0, .8, .4)[k % 3]:
            return GOWN(s, .22)
        if (s.a % 24) < 3.4:
            return 'K' if s.light < .2 else 'L'
        return 'G' if written(s, (s.a % 24) / 6, -s.t) and 4 < s.a % 24 < 20 else LINEN(s, .42 if k % 2 else .16)
    skirt(e, pose, PAGES, hem, wave=.45)
    for side in (1, -1):
        arm(e, pose, side, lambda s: GOWN(s, .3), lambda s: GOWN(s, .8), cuff=lambda s: 'H' if s.light > -.1 else 'G', thick=(1.35, 1.6), big=1.3)
    skull(e, pose, 3.9, lambda s: 'v' if abs(s.a) < 86 else GOWN(s, -.1))
    f, snap = worn(e, pose, (-.7, 0, 3.0))
    lay = lambda rings, paint, **kw: e.lay('hat', loft(e, f, rings, snap, **kw), paint)
    lay(BONNET, lambda s: 'v' if s.cap < 0 else GOWN(s, -.15))
    board = lambda t: [(6.3, 0, t), (0, 6.3, t), (-6.3, 0, t), (0, -6.3, t)]
    lay([board(1.4), board(2.0)], lambda s: 'M' if s.cap > 0 else 'J', hard=True)
    late = pose.lag(1.4, lambda p: p.head().o, 2.6) if 'hat' not in pose.loose else (0, 0, 0)
    w = pose.wind
    hang = lambda p, k: tuple(a + k * (b + .8 * c) for a, b, c in zip(p, late, w))
    e.lay('hat', hose(e, [f(-.4, 0, 2.3), f(-1.6, 3.9, 2.4), hang(f(-1.8, 5.0, .6), .5), hang(f(-1.8, 5.1, -2.2), 1.0)], [.5, .5, .55, .95], across(e, (0, 0, 1)), snap, n=8), lambda s: 'E' if s.light > .3 else 'D')
    k = min(2, abs(e.facing))
    eyes(e, pose, spots={0: ((-3, 0),), 1: ((-1, 0),), 2: ((-1, 0),)}, looks={n: glasses(k, *v) for n, v in SEEN.items()}, on=('head',))
    if 'left held' not in pose.gone:
        book(e, pose)
    if 'held' not in pose.gone and 'held' not in pose.loose:
        cards(e, pose)
