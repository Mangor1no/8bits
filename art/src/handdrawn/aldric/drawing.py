"""How the Hollow Keeper of the last chapter is drawn: as he was in Chapter 21 (handdrawn/hollowkeeper/drawing.py), all of him solids laid out once and seen from eight sides. New on him are his white
hair, open now, a lock at a time; the black sun that stands behind his head; a cloak that drags on the ground and burns at its hem; and what comes out as his armour breaks open: a man in an old
burgundy coat."""
import copy
import math

from handdrawn.blackknight import drawing as knight
from handdrawn.blackknight.drawing import BELT, CHEST, COLLAR, bits, crack, frost, hangs, iron, leg, mantle, plate, streak, surface, turn_to  # noqa: F401
from handdrawn.hollowkeeper import drawing as keeper
from handdrawn.hollowkeeper.drawing import BEARD, SKULL, Eye as _Eye, away, beard_to, hair_from, hollow, inside, sword  # noqa: F401
from handdrawn.mirrorknight.drawing import head_frame
from handdrawn.sentinel.drawing import spot
from handdrawn.warden.drawing import hose, loft, rod
from lib.pen import Canvas, Part, compose, flat, ribbon
from lib.plate import Frame, along, dot, look, ring, step, turned, unit

from .palette import DARK, GOLD, PAL
from .skeleton import DEPTH, clamp, heading, lag, mix, near  # noqa: F401

W, H, CX, GY = 240, 220, 120, 168                   # the cell, his middle and the ground row under him
REACH = 84                                          # so far to either side what he does may go
TAU = math.tau
SIDE = {1: 'right', -1: 'left'}


def canvas():
    return Canvas(W, H, CX, GY)


class Eye(_Eye):
    dark = DARK
    deep = {**_Eye.deep, '%': '0', '0': '9', '9': '8', '(': '7', ')': '(', 'n': 'n', 'K': 'C'}


# ---- his body. Where the plates are gone one sees the coat he had on when he left home
BROKEN = [(-150, 26), (-150, 9), (-118, 12), (-96, 5), (-70, 9), (-46, 1), (-20, 6.4), (-8, 2.6), (10, 8), (4, 12), (24, 13.6), (12, 17), (32, 20), (26, 26)]


def cloth_tone(light, seam=False):
    return 'yz'[light > .2] if seam else '567()'[step(light, -.1, .26, .66, .93)]


def body(e, pose):
    c = pose.chest()
    snap = spot(e.v, c.o)
    seen = loft(e, c, plate(CHEST), snap, hard=False)
    px = iron(e, c, seen, lambda s: 5.4 < s.t < 6.7, ridge=.55)
    bare = set()
    for q, s in seen.items():
        if s.t < 5.5 and (2.2 < s.t < 3 or s.t > 5) and not s.cap:
            px[q] = 'a'
        if pose.old and not s.cap and inside(BROKEN, s.a, s.t):
            bare.add(q)
            fold = .16 * math.sin(s.a / 9 + s.t * .5)
            px[q] = cloth_tone(s.light + fold, abs(s.a + 14 - .5 * s.t) < 5 or s.t > 22.6)
    for q in bare:                                      # the plate is as thick as a finger, and where it broke the light in him shows
        x, y = q
        for to, ch in (((x + 1, y), 'f'), ((x, y - 1), 'e'), ((x - 1, y), 'm'), ((x, y + 1), 'l')):
            if to in seen and to not in bare:
                px[to] = ch
    e.lay('chest', seen, px)
    lines = [(((-6, 13), (6, 14.6), (12, 11.8), (26, 13.4), (33, 10.4)), 'm'), (((12, 11.8), (9, 8), (16, 4)), 'l'), (((-6, 13), (-16, 15.4), (-14, 18.8), (-24, 21)), 'm'), (((-6, 13), (-12, 9.8), (-28, 10.6), (-34, 6.6)), 'm'),
             (((-12, 9.8), (-8, 6.2), (-13, 2)), 'l'), (((-28, 10.6), (-40, 13.6)), 'l'), (((150, 18), (164, 13), (152, 9), (166, 4)), 'l')]
    for line, ch in lines[:2] + lines[6:] if pose.old else lines:
        crack(e, 'chest', c, CHEST, line, snap, ch)
    seen = loft(e, c, plate(COLLAR), snap, hard=False, caps=False, inside=True)
    if pose.old:
        e.lay('chest', seen, lambda s: cloth_tone(s.light, s.t > 25.2))
    else:
        e.lay('chest', seen, iron(e, c, seen, lambda s: s.t > 25.2))
    h = pose.hips()
    seen = loft(e, h, plate(BELT), spot(e.v, h.o), hard=False)

    def belt(s):
        if s.cap:
            return 'L'
        if s.p[0] > 0 and abs(s.p[1]) < 3.2:
            return 'G' if abs(s.p[1]) < 1.4 and -2.2 < s.t < -.2 else 'JIH'[2 - step(s.light, .2, .55)] if s.t > -2.8 else 'H'
        return 'LMN'[step(s.light, .1, .62)]
    e.lay('chest', seen, belt)


# ---- his arms: frost up to the elbows now; and on the left one, once the plates are gone, an old sleeve
def arm(e, pose, side):
    a, el, w = pose.arm(side)
    name = f'{SIDE[side]} arm'
    snap = spot(e.v, w)
    f = along(a, el)
    soft = pose.old and side < 0
    seen = rod(e, a, el, ((-.1, 4.4), (.5, 4.7), (1.02, 4)), snap, n=20, hard=False)
    e.lay(name, seen, (lambda s: cloth_tone(s.light + .12 * math.sin(s.t * .5 + s.a / 20))) if soft or pose.old else iron(e, f, seen))
    f = along(el, w, (1, 0, .3))
    shape = ((-.1, 3.6), (.12, 4.4), (.5, 4), (.8, 3.8), (.94, 3.2)) if soft else ((-.1, 3.6), (.12, 4.7), (.5, 4.4), (.56, 5.4), (.7, 5), (.94, 3.4))
    seen = rod(e, el, w, shape, snap, (1, 0, .3), n=20, hard=False)
    if soft:
        e.lay(name, seen, lambda s: 'yz'[s.light > .2] if 8.4 < s.t < 9.6 else cloth_tone(s.light + .16 * math.sin(s.t + s.a / 24)))
    else:
        px = iron(e, f, seen)
        for q, s in seen.items():
            if s.t > 3 + 1.7 * math.sin(s.a / 21 + side):
                px[q] = frost(s)
        e.lay(name, seen, px)
        g = Frame(el, f.f, f.r, f.u)
        seen = loft(e, g, turned((-4.4, .8), (-3, 3.8), (0, 5), (3, 3.8), (4.4, .8)), snap, hard=False)
        e.lay(name, seen, iron(e, g, seen, lambda s: abs(s.t) < .7))
    fist(e, pose, side, el, w, snap)


def fist(e, pose, side, el, w, snap):
    """Closed round what it holds; an empty one goes on as his arm does."""
    if side > 0 and not pose.stuck and 'sword' not in pose.gone:
        way = pose.way()
    elif side < 0 and pose.chain:
        way = heading(*pose.chain)
    elif side < 0 and 'lantern' not in pose.gone and pose.hung == 'left':
        way = tuple(-q for q in hangs(pose))
    else:
        way = tuple(q - p for p, q in zip(el, w))
    f = along(w, tuple(p + q for p, q in zip(w, way)), tuple(p - q for p, q in zip(w, el)))
    big = 1.12 if side > 0 and 'sword' in pose.gone else 1                                    # (his fist alone is a lump of ice)
    rings = [ring(t * big, r * big, (r + .5) * big, r * big, n=12) for t, r in ((-4.2, 2.8), (-3.4, 4.1), (3.4, 4.1), (4.2, 2.8))]
    e.lay(f'{SIDE[side]} hand', loft(e, f, rings, snap, hard=False), lambda s: 'O' if abs(abs(s.t) - 1.4) < .42 and not s.cap else frost(s))


# ---- the pauldron with the dent in it that it had on the road: the Black Knight's, and a crack goes through it now
SHELL = [(t, r * .9, r * .9, r * .9) for t, r, _, _ in knight.SHELL]


def pauldron(e, pose):
    a, el, _ = pose.arm(1)
    out = clamp(math.degrees(math.atan2(el[1] - a[1], max(1, a[2] - el[2]))), 0, 80)
    c = pose.chest()
    f = c.turned((-.6, 14.8, 18.6), roll=10 + .34 * out)
    snap = spot(e.v, c.o)
    seen = loft(e, f, plate(SHELL), snap, hard=False)
    px = iron(e, f, seen, lambda s: s.t < -5.6 or -3.3 < s.t < -2.1)
    dent = knight.DENT
    x, z = math.cos(math.radians(dent[0])), math.sin(math.radians(dent[0]))
    low = turn_to(e.v, unit(f.way(x, z, .34)))
    for q, s in seen.items():
        if s.cap or -4.2 < s.t < -3.3:
            px[q] = 'a'
        x, y = (((s.a - dent[0] + 180) % 360) - 180) * .15, s.t - dent[1]
        if math.hypot(x * .74, y * 1.1) < 2.8 and not s.cap:
            n = unit(tuple(a + 2.6 * (a - b) for a, b in zip(low, s.n)))
            px[q] = 'aabdf'[step(dot(n, knight.LIGHT), 0, .36, .62, .84)]
    e.lay('pauldron', seen, px)
    crack(e, 'pauldron', f, SHELL, ((8, -1), (-6, 1.4), (4, 3.6), (-14, 6)), snap, 'l')
    crack(e, 'pauldron', f, SHELL, ((-6, 1.4), (-26, .4), (-34, 2.6)), snap, 'l')


# ---- the way of a cut: a crescent of an eclipse. Black, and only along the way that the point went a white-hot rim; what streams off it stands back, against the way the sword went
WISPS = (.97, 12), (.86, 9), (.75, 15), (.63, 8), (.52, 11), (.4, 7), (.3, 8)


def swoosh(cv, v, pose, at):
    keys = [(q, heading(*way)) for q, way in pose.sweep] + [(at, pose.way())]
    far = knight.GUARD + knight.BLADE

    def place(u, out):
        x = clamp(u, 0, 1) * (len(keys) - 1)
        i = min(len(keys) - 2, int(x))
        q, way = mix(keys[i][0], keys[i + 1][0], x - i), unit(mix(keys[i][1], keys[i + 1][1], x - i))
        return v.at(*(a + out * b for a, b in zip(q, way)))
    us = [m / 24 for m in range(25)]

    def crescent(top, low, since=0):
        way = [u for u in us if u >= since]
        return [place(u, far + top * min(1, (u - since) * 4)) for u in way] + [place(u, far - .3 - (low * (u - since) ** 1.25)) for u in way[::-1]]
    p = Part(cv, 'smear', edge=None)
    long = sum(math.dist(place(a, far), place(b, far)) for a, b in zip(us, us[1:]))
    if long < 6:
        return p
    for k, high in WISPS:
        back, wide = high * 1.7 / long, 4.2 / long
        if k - back > .02:
            p.fill([place(k + wide * .5, far - 1), place(k - back * .5 + wide * .2, far + high * .3), place(k - back, far + high * .5), place(k - back * .5 - wide * .4, far + .8), place(k - wide * 1.4, far - 1)], 'C')
    p.fill(crescent(2.6, 27), 'C')
    p.tone(crescent(1.6, 23.4, .04), 'K')
    p.tone(crescent(.4, 21, .08), 'n')
    rim = [place(u, far + 2.2 * min(1, u * 4)) for u in us[4:]] + [place(u, far + 2.2 - 2.8 * (u - .16)) for u in us[:3:-1]]
    p.tone(rim, 't')
    if sum(p.mask.point(lambda q: q and 1).getdata()) < 5.05 * long:                          # seen from its edge it is only a line, and would be a hair in the air
        return Part(cv, 'smear', edge=None)
    for x0, x1 in ((0, CX - REACH), (CX + REACH, W)):                                         # (so wide is a cell of the game's sheet)
        p.mask.paste(0, (x0, 0, x1, H))
    return p.tidy() if p.mask.getbbox() else p


# ---- his coat: the Black Knight's; once the armour is gone one sees its colour
def coat(e, pose):
    knight.coat(e, pose)
    if pose.old:
        for q, (d, ch, n, kept) in list(e.at.items()):
            if n == 'coat' and ch in '1234':
                e.at[q] = d, '5567'['1234'.index(ch)], n, kept


# ---- his cloak: it drags on the ground behind him, and its hem burns with the light of the black sun
ACROSS, DOWN = 30, 18
WIDE, FALL, SPREAD = 15.4, 60.0, 24.0


def torn(u, old=False, side=0.0):
    """How far down it still goes there: long tongues, and between them it is gone. In the end there are rags left of it. side: how far one looks at it from the side, 0 to 1: there the tongues that
    lie on the ground were a comb."""
    if old:
        k, j = abs(((u * 2 + 9.62) % 1) * 2 - 1), abs(((u * 6.3 + 9.1) % 1) * 2 - 1)
        return (.98, .8, .93, .7, .9)[clamp(int((u * 2 + 2.12)), 0, 4)] - (.5 - .24 * side) * k ** 1.6 - .1 * j
    k = abs(((u * 2.6 + 9.2) % 1) * 2 - 1)
    calm = 1 - .86 * side
    return 1 - .2 * calm * k ** 1.3 - .06 * math.sin(6 * u + 1) - calm * (.1 if .28 < u < .46 else .07 if -.62 < u < -.5 else 0) - .05 * side


def gust(e, pose):
    """In the last third there is a wind in the place, and it blows to the left of the picture, whichever way he stands; into his face it goes only a little."""
    v = e.v
    k = pose.loose * (1 if pose.hips().f[0] * v.c + pose.hips().f[1] * v.s > -.4 else .2) if pose.old else 0
    return -v.c * k, -v.s * k


def cloth(pose, u, t, thick=0.0, wind=0.0, blown=(0, 0)):
    """Where a place on it is. u: across it, -1 (his left) to 1; t: down it, 0 to 1."""
    long = FALL * (.74 if pose.old else 1) * t
    top = pose.chest()(-7.6 - 2 * (1 - u * u), WIDE * u - 1, 21.4 - 2.4 * u * u)
    then, now = pose.past(pose.late * t * 1.2), pose.past(0)
    lean = math.radians(90 * clamp(wind, 0, 1) * (.35 + .65 * t))
    beat = TAU * pose.flow
    fold = math.sin(TAU * (1.7 * u + .1 * math.sin(beat)) + .8)
    wave = math.sin(TAU * (t * (.8 + .6 * pose.wind)) - beat + u * .9)
    out = 5 * t + 2.3 * fold * (.35 + .65 * t) + (1.6 + 2.6 * lean) * wave * t
    back = Frame().turned(yaw=pose.turn + .5 * pose.twist).f
    down, off = long * math.cos(lean) - out * math.sin(lean), long * math.sin(lean) + out * math.cos(lean)
    seat = pose.hips()(-11, 0, 0)
    off = max(off, sum((a - b) * q for a, b, q in zip(top, seat, back)) * min(1, down / max(1, top[2] - seat[2]))) + thick
    side = u * (SPREAD * t ** 1.3 + 1.2 * math.sin(beat + 1) * t)
    late = tuple((a - b) * min(1, 1.4 * t) for a, b in zip(then, now))
    x, y, z = top[0] - back[0] * off + late[0] + blown[0] * 13 * t * t, top[1] - back[1] * off + side + late[1] + blown[1] * 13 * t * t, top[2] - down + late[2]
    hips, neck = pose.hips().o, pose.chest()(0, 0, 20)      # (however it follows him, it never goes through him)
    k = clamp((z - hips[2]) / max(1, neck[2] - hips[2]), 0, 1)
    gap = 10.6 - 2.4 * abs(u) + 3 * (1 - k) - sum((hips[i] + (neck[i] - hips[i]) * k - (x, y)[i]) * back[i] for i in (0, 1))
    if gap > 0:
        x, y = x - back[0] * gap, y - back[1] * gap
    low = 1.4 + .8 * t
    if z < low:                                         # what is too long lies on the ground behind him
        x, y, z = x - back[0] * (low - z) * .9, y - back[1] * (low - z) * .9, low
    return x, y, z


def sewn(x, z):
    """The Keepers' sun on his back. A black sun has gone before it: only its rim and its rays are gold still."""
    d, a = math.hypot(x, z), math.degrees(math.atan2(z, x))
    ray = (a + 22.5) % 45 - 22.5
    n = round(a / 45) % 8
    return 3 < d < 4.5 or 5.6 < d < (10.4 if n % 2 == 0 else 8.2) - (3 if n in (3, 7) else 0) and abs(ray) * d < 54


def cloak(e, pose):
    us, ts = [-1 + 2 * i / ACROSS for i in range(ACROSS + 1)], [j / DOWN for j in range(DOWN + 1)]
    rings = [[(0, u, t) for u in us] + [(1, u, t) for u in us[::-1]] for t in ts]
    wind = pose.wind * (1 - .5 * abs(e.v.near(*pose.hips().f[:2])))                           # (streaming at us or away it is a bib)
    blown = gust(e, pose)
    placed = [[cloth(pose, u, t, 0, wind, blown) for u in us] + [cloth(pose, u, t, 1, wind, blown) for u in us[::-1]] for t in ts]
    beat, side = TAU * pose.flow, min(1, 1.3 * e.v.c ** 2)

    def paint(s):
        u, t = s.p[1], s.p[2]
        end = torn(u, pose.old, side)
        if t > end:
            return None
        rim = end - t - .012 * math.sin(beat + 9 * u)
        if rim < .016:
            return 'r'
        if rim < .04:
            return 'q'
        if rim < .066:
            return 'p'
        k = step(s.light + .1 * math.sin(TAU * 1.7 * u + .8), 0, .4, .78)
        if s.p[0] < .5:                                 # its inner side is still what it was
            return '5667'[k] if t < end - .12 else '1556'[k]
        if not pose.old and sewn(u * (WIDE + SPREAD * t), (.36 - t) * FALL):
            return 'yyzz'[k]
        return '1234'[k]
    seen = look(e.v, Frame(), rings[::-1], DEPTH, spot(e.v, pose.chest().o), caps=False, placed=placed[::-1])
    e.lay('cloak', seen, paint)
    e.worn = {q: (s.near, ch) for q, s, ch in ((q, s, paint(s)) for q, s in seen.items()) if ch}


def swept(e, part, least=18):
    """A scrap of it that hangs on to nothing goes."""
    left = {q for q, it in e.at.items() if it[2] == part}
    while left:
        heap = [left.pop()]
        for x, y in heap:
            for q in ((x + i, y + j) for i in (-1, 0, 1) for j in (-1, 0, 1)):
                if q in left:
                    left.remove(q)
                    heap.append(q)
        if len(heap) < least and not any((x + i, y + j) in e.at and e.at[x + i, y + j][2] not in (part, 'halo') for x, y in heap for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            for q in heap:
                del e.at[q]


def dressed(e):
    """His hair lies on the cloak and never goes under it; and nothing of him comes through it, however deep he bows."""
    under = ('cloak', 'chest', 'mantle', 'coat') if e.v.s > .3 else ('cloak',)
    for q, (d, ch) in e.locks.items():
        it = e.at.get(q)
        if it and it[2] in under and it[0] - d < 14:
            e.at[q] = it[0] + .1, ch, 'hair', False
    if e.v.s < .3:
        return
    left = {q for q, it in e.at.items() if it[2] in ('chest', 'coat', 'mantle', 'left leg', 'right leg', 'left arm', 'right arm')}
    while left:
        heap = [left.pop()]
        part, round_ = e.at[heap[0]][2], set()
        for x, y in heap:
            for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if q in left and e.at[q][2] == part:
                    left.remove(q)
                    heap.append(q)
                elif q not in e.at or e.at[q][2] != part:
                    round_.add(e.at[q][2] if q in e.at else None)
        if len(heap) < 130 and round_ <= {'cloak', 'hair'} and sum(q in e.worn for q in heap) > .55 * len(heap):
            for x, y in heap:
                e.at[x, y] = (*next((e.worn[x + i, y + j] for i, j in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (2, 0), (-2, 0), (0, 2), (0, -2)) if (x + i, y + j) in e.worn), (e.at[x, y][0], '3')), 'cloak', False)


# ---- his head: Aldric's (hollowkeeper.drawing), but the hair is white, and open
def white(s):
    """It is parted in the middle and falls to both sides: strands, each with its own light and a dark line beside it."""
    x = (s.p[0] + 9) * .3 + (.5 if s.p[1] > 0 else 0) if s.t > 9 else math.atan2(s.p[1], s.p[0]) * 3.4
    lock = x % 1
    if lock < .2 and not (s.t > 16.6 and s.light > .7):
        return '9' if s.light > -.1 else '8'
    return '890%'[step(s.light + .16 * math.sin(2.4 * math.floor(x) + 1) - .16 * (lock > .74), -.3, .12, .6)]


# where a lock grows (degrees round from his brow, up), how long it is, how thick, how far it stands off, its beat
LOCKS = [(-80, 9, 17, 1.7, .4, .1), (80, 9, 17, 1.7, .4, .55), (-104, 11, 21, 2.2, 1, .3), (104, 11, 21, 2.2, 1, .8), (-130, 12, 24, 2.6, 1.6, .0), (130, 12, 24, 2.6, 1.6, .45), (-156, 13, 27, 2.8, 2.2, .65), (156, 13, 27, 2.8, 2.2, .2), (180, 13, 28, 2.8, 2.6, .9)]


def hair(e, pose, f, at):
    """It falls on his shoulders, a lock at a time; it comes after him late, and the wind goes into it."""
    beat, late, wild = TAU * pose.flow, lag(pose, 1.3, 9), pose.loose
    back, blown = pose.hips().f, tuple(q * 11 for q in gust(e, pose))
    for a, z, long, thick, off, own in LOCKS:
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        x0, y0 = (7.6 if c >= 0 else 8.2) * c, 7.6 * s
        n, pts = 5, []
        for i in range(n + 1):
            t = i / n
            sway = math.sin(beat + TAU * own - 2.2 * t) * (.5 + 1.5 * t) * (1 + wild)
            blow = (pose.wind * 15 + wild * 8) * t ** 1.4
            q = f(x0 * (1 + .1 * t), y0 * (1 + .1 * t), z)
            stand = off * math.sin(min(1, t * 1.3) * math.pi / 2)
            fall = long * t * (1 - .24 * wild * t)
            w = t ** 1.5 * (.7 + .3 * math.sin(beat + 9 * own))
            pts.append((q[0] + f.f[0] * c * stand + f.r[0] * s * stand - back[0] * blow + late[0] * t + f.r[0] * sway + blown[0] * w, q[1] + f.f[1] * c * stand + f.r[1] * s * stand - back[1] * blow + late[1] * t + f.r[1] * sway + blown[1] * w,
                        q[2] - fall + late[2] * t + wild * 7 * t * t * (.5 + .5 * math.sin(beat + TAU * own))))
        seen = hose(e, pts, [thick * k for k in (.8, 1, 1, .9, .68, .2)], f.r, at)
        e.lay('hair', seen, lambda s, own=own: strand(s, own))
        for q, s in seen.items():
            if q not in e.locks or e.locks[q][0] < s.near:
                e.locks[q] = s.near, strand(s, own)


def strand(s, own):
    if (s.a / 72 + own) % 1 < .2 and s.t < .9:
        return '8' if s.light < -.1 else '9'
    return '890%'[step(s.light + .18 * math.sin(own * 40), -.34, .06, .56)]


def whiskers(e, pose, f, at):
    """His beard goes down to his breast, in three points, and it comes after him, too."""
    beat, late, blown = TAU * pose.flow, lag(pose, 1.1, 6), tuple(q * 5 for q in gust(e, pose))
    for r, z, ahead, long, thick, own in ((-3.6, 1, 6.8, 9.5, 2.6, .2), (3.6, 1, 6.8, 9.5, 2.6, .7), (0, .4, 8.2, 14, 3.5, .45)):
        n, pts = 4, []
        for i in range(n + 1):
            t = i / n
            q = f(ahead, r * (1 - .3 * t), z)
            sway = math.sin(beat + TAU * own - 2 * t) * 1.1 * t * (1 + pose.loose)
            stand = 4.6 * t ** .8 + pose.loose * 1.5 * t
            blow = pose.wind * 9 * t * t
            pts.append((q[0] + f.f[0] * (stand - blow) + f.r[0] * sway + late[0] * t * .7 + blown[0] * t * t, q[1] + f.f[1] * (stand - blow) + f.r[1] * sway + late[1] * t * .7 + blown[1] * t * t, q[2] - long * t + late[2] * t * .5))
        e.lay('head', hose(e, pts, [thick * k for k in (.95, 1, .84, .56, .14)], f.r, at), lambda s, own=own: strand(s, own))


def bare(e, pose):
    f, way, nod = head_frame(e.v, pose)
    at = spot(e.v, f.o)
    e.lay('head', loft(e, f, SKULL, at, hard=False), lambda s: 'STUYZ'[1 + step(s.light, -.24, .1, .5)])
    if abs(way) in (1, 2, 3):
        ear = f.turned((-1.6, (1 if way > 0 else -1) * 7.7, 6.4))
        e.lay('head', loft(e, ear, turned((-2.6, .6), (-1.2, 1.7), (1.4, 2.2), (2.8, .8)), at, hard=False), lambda s: 'TU'[s.light > .1])
    e.lay('head', loft(e, f, keeper.HAIR, at, hard=False), lambda s: white(s) if s.t > hair_from(s.a) + .5 * math.sin(s.a * .5) else None)
    e.lay('head', loft(e, f, BEARD, at, hard=False), lambda s: '90%%'[step(s.light + .16 * math.sin(s.a * .17 + s.t * .3), -.3, .16, .6)] if s.t < beard_to(s.a) + .5 * math.sin(s.a * .33) else None)
    whiskers(e, pose, f, at)
    hair(e, pose, f, at)
    return at, f, way, nod


# his face, a string for each row down, as seen from the front (0), and from his right quarter (1) and side (2), turned to our right: (the rows, the column of the first pixel from his middle, the row of
# the first above his chin)
FACES = {
    'tired': {'brows': {0: (['..0%..%0..', '%00....00%', '0........0'], -5, 11), 1: (['.%0...0%', '00.....0'], -2, 11), 2: (['.0%', '00.'], 4, 11)},
              'eyes': {0: (['AAA....AAA', 'SDE....EDS', '!SS....SS!', '.!!....!!.'], -5, 8), 1: (['AAA..AAA', 'SDE...ED', '!SS...SS', '.!!...!.'], -2, 8), 2: (['.AA', '.DE', '.SS', '.!.'], 3, 8)},
              'mouth': {0: (['.%00%.', '%0990%', '.0AA0.'], -3, 3), 1: (['.%00%', '%0990', '.0AA.'], 0, 3), 2: (['.%0', '%09', '0AA'], 4, 3)}},
    'look': {'brows': {0: (['.%0....0%.', '%00....00%'], -5, 12), 1: (['.%0...0%', '%00...00'], -2, 12), 2: (['.0%', '000'], 4, 12)},
             'eyes': {0: (['AAA....AAA', 'SEF....FES', 'SDE....EDS', '!!!....!!!'], -5, 9), 1: (['AAA..AAA', 'SEF...FE', 'SDE...ED', '!!!...!!'], -2, 9), 2: (['.AA', '.EF', '.DE', '.!!'], 3, 9)},
             'mouth': {0: (['.%00%.', '%0oo0%', '.0AA0.'], -3, 2), 1: (['.%00%', '%0oo0', '.0A0.'], 0, 2), 2: (['.%0', '0oo', '.0A'], 4, 2)}},
    'shut': {'brows': {0: (['..0%..%0..', '%00....00%', '0........0'], -5, 11), 1: (['.%0...0%', '00.....0'], -2, 11), 2: (['.0%', '00.'], 4, 11)},
             'eyes': {0: (['UUU....UUU', 'TTT....TTT', 'AAA....AAA', '!!!....!!!'], -5, 8), 1: (['UUU...UU', 'TTT...TT', 'AAA...AA', '!!!...!!'], -2, 8), 2: (['.UU', '.TT', '.AA', '.!!'], 3, 8)},
             'mouth': {0: (['.%00%.', '%0990%', '.0AA0.'], -3, 3), 1: (['.%00%', '%0990', '.0AA.'], 0, 3), 2: (['.%0', '%09', '0AA'], 4, 3)}},
    'stern': {'brows': {0: (['0%......%0', '.000..000.', '...0..0...'], -5, 11), 1: (['0%.....%', '.000.000', '...0.0..'], -2, 11), 2: (['0%.', '.00', '..0'], 4, 11)},
              'eyes': {0: (['AAA....AAA', 'SEF....FES', '!SS....SS!'], -5, 8), 1: (['AAA..AAA', 'SEF...FE', '!SS...SS'], -2, 8), 2: (['.AA', '.EF', '.SS'], 3, 8)},
              'mouth': {0: (['.%00%.', '%0AA0%', '0AAAA0'], -3, 2), 1: (['.%00%', '%0AA0', '0AAA0'], 0, 2), 2: (['.%0', '0AA', '0A.'], 4, 2)}},
    'strain': {'brows': {0: (['0%......%0', '.000..000.', '...0..0...'], -5, 11), 1: (['0%.....%', '.000.000', '...0.0..'], -2, 11), 2: (['0%.', '.00', '..0'], 4, 11)},
               'eyes': {0: (['AAA....AAA', 'SEF....FES', '!!!....!!!'], -5, 8), 1: (['AAA..AAA', 'SEF...FE', '!!!...!!'], -2, 8), 2: (['.AA', '.EF', '.!!'], 3, 8)},
               'mouth': {0: (['%AAAA%', '0AYYA0', '0oooo0'], -3, 2), 1: (['%AAA%', '0AYYA', '0ooo0'], 0, 2), 2: (['%AA', '0AY', '0oo'], 4, 2)}},
    'gentle': {'brows': {0: (['..0%..%0..', '%00....00%'], -5, 11), 1: (['.%0...0%', '00.....0'], -2, 11), 2: (['.0%', '00.'], 4, 11)},
               'eyes': {0: (['AAA....AAA', 'SEF....FES', 'USS....SSU'], -5, 8), 1: (['AAA..AAA', 'SEF...FE', 'USS...SS'], -2, 8), 2: (['.AA', '.EF', '.SS'], 3, 8)},
               'mouth': {0: (['.%00%.', 'A0000A', '0AAAA0'], -3, 2), 1: (['.%00%', 'A000A', '0AAA0'], 0, 2), 2: (['.%0', 'A00', '0AA'], 4, 2)}}}
NOSE = {0: (['YZ', 'YZ', 'ZZT', 'TTS'], -1, 8), 1: (['.Z.', '.ZZ', 'TZZ', 'STT'], 2, 8), 2: (['Z..', 'ZZ.', 'ZZZ', 'TTT'], 6, 8)}
GAUNT = {0: (['T........T', 'TT......TT', '.S......S.'], -5, 5), 1: (['TT......', '.TS.....'], -3, 5), 2: (['.T', 'TS'], 2, 5)}


def features(cv, v, pose, e, seen):
    p = Part(cv, 'eyes', edge=None, crease=False)
    at, f, way, nod = seen
    k = abs(way)
    if k > 2 or not e.sees(f(7.4, 0, 7), 6):
        return p
    x, z = v.at(*f(0, 0, 0))
    x, z = near(x + at[0]), near(z + at[1]) - {0: 3, 1: 3, 2: 0}[k] - nod

    def put(rows, left, up):
        if way < 0:
            wide = max(map(len, rows))
            rows, left = [r.ljust(wide, '.')[::-1] for r in rows], -left - wide
        p.stamp(rows, x + left, z + up)
    look_ = FACES[pose.face]
    for q in (GAUNT, look_['brows'], look_['eyes'], NOSE, look_['mouth']):
        put(*q[k])
    return p


# ---- the black sun behind his head
SUN = 13.4
# what streams from it: which way (degrees, 0 to the right, 90 up), how long, how broad where it begins, how it bends. A corona is longest to its two sides
STREAMS = [(2, 13, 5, 7), (20, 7, 5, 8), (41, 9, 5, 9), (64, 5, 5, 6), (86, 10, 5, 3), (109, 5.6, 5, -6), (130, 9.4, 5, -8), (152, 6, 5, -8), (174, 13, 5, -7), (196, 7, 5, -6), (222, 5, 5, 0), (318, 5, 5, 0), (342, 7, 5, 5)]


def halo(e, pose):
    """A sun is round from wherever one looks at it: so it is the same in every view, and behind all else of him."""
    if pose.halo <= 0:
        return
    v, f = e.v, pose.halo_at()
    snap = spot(v, pose.chest().o)
    cx, cz = v.at(*f.o)
    cx, cz, beat = near(cx + snap[0]), near(cz + snap[1]), TAU * pose.flow

    def on(r, deg):
        return cx + r * math.cos(math.radians(deg)), cz + r * math.sin(math.radians(deg))

    def rays(high, broad):
        for i, (deg, long, wide, bend) in enumerate(STREAMS):
            if (i * 7) % 13 / 13 >= pose.halo:
                continue
            far = long * pose.flare * high * (1 + .2 * math.sin(beat + 2.3 * i))
            half = wide * broad / 2 / SUN * 57.3
            yield [on(SUN - 1, deg - half), on(SUN + far * .3, deg - half * .5 + bend * .1), on(SUN + far, deg + bend), on(SUN + far * .3, deg + half * .5 + bend * .1), on(SUN - 1, deg + half)]
    p, circle = Part(e.cv, 'halo', edge=None), [i * 9 for i in range(40)]
    if pose.halo < 1:                                   # it has a crack, and breaks: of its rim only so much is left
        circle = [a for a in circle if (a * 7 // 9) % 40 / 40 < pose.halo or a < 60]
    for line in rays(1, 1):
        p.fill(line, 'C')
    if pose.halo == 1:
        p.fill([on(SUN + 2, a) for a in circle], 'C')
    for line in rays(.6, .6):
        p.fill(line, 'K')
    p.fill([on(SUN + 1.1, a) for a in range(0, 360, 9)], 't')
    p.fill([on(SUN - .1, a) for a in range(0, 360, 9)], 'n')
    e.pen('halo', p, lambda X, Z: -999)


# ---- his lantern: the Black Knight's
def lantern(e, pose):
    if pose.chain:                                      # it has gone off on its chain: that is drawn where it is (things.py), and here only how the chain leaves his fist
        at, way = pose.arm(-1)[2], heading(*pose.chain)
        (ax, az), (bx, bz) = e.v.at(*at), e.v.at(*(a + 9 * q for a, q in zip(at, way)))
        p = Part(e.cv, 'lantern')
        p.fill(ribbon([(ax, az), (mix((ax, az), (bx, bz), .5)), (bx, bz)], [2.4, 2.2, 2]), 'c')
        d = e.depth(at)
        e.pen('lantern', p, lambda X, Y: d + 1)
        return
    keeper.lantern(e, pose)


def flame_at(pose):
    return keeper.flame_at(pose)


def gilded(e):
    """The same drawing, and the light in it is gold."""
    for q, (d, ch, n, kept) in list(e.at.items()):
        if ch in GOLD and n not in ('cloak', 'halo'):
            e.at[q] = d, GOLD[ch], n, kept


LEAST = ((4, 'edcba'), (4, '4321'), (4, '765('), (3, 'kjih'), (3, 'rqp'), (3, 'ZYUTS'), (3, '%098'), (3, 'CK'))


def layers(draw, pose):
    return compose([p for p in draw(pose) if p], DARK, least=LEAST)


def ink(draw, pose, table=None):
    """table: other tones for all of him."""
    res = layers(draw, pose)
    if table:
        lut = [ord(table.get(chr(k), chr(k))) if k else 0 for k in range(256)]
        res = [(n, i.point(lut), m) for n, i, m in res]
    return flat(res, PAL)
