"""What he holds must never seem to go through him. This asks every drawing in every view, and finds a better hold where one is needed. From art/src:

    python3 -m handdrawn.lio.order [kit ...]            lists the drawings where something is still wrong
    python3 -m handdrawn.lio.order [kit ...] --mend     finds the holds first and writes them down in holds.json, which poses.py lays over its own

A picture says in two ways that a sword goes through a head. Either it does: the blade comes nearer to the middle of his skull than his hair ends. Or it only looks so: the blade comes out from behind him and his hand isn't
seen, or it lies over his face. So: wherever much of the blade is seen his hand is seen too, the blade is in one piece, and nothing lies over his face.
A better hold is as near to the planned one as may be, and the drawings of an action are looked at together: one that is held a little further out takes its neighbours along, or the sword would jump."""
import copy
import json
import math
import random
import sys
from concurrent.futures import ProcessPoolExecutor

from . import drawing, gear, poses, sheets, views
from .skeleton import DEPTH, K, heading, staged

HAIR, REACH = 8.0, 8.5                              # how far from the middle of his skull his hair ends; how far his fist comes from his shoulder
LONGEST = {'sword': 'plain-sword', 'knight': 'longsword', 'heavy': 'great-axe', 'daggers': 'kris-pair', 'bow': 'longbow', 'staff': 'crook-staff', 'crossbow': 'arbalest'}
HEAD = {'head', 'hair', 'hood', 'scarf'}
ARM = {'right arm', 'right hand', 'right pad'}
sub = lambda a, b: tuple(p - q for p, q in zip(a, b))
on = lambda a, d, k: tuple(p + k * q for p, q in zip(a, d))
size = lambda a: math.sqrt(sum(v * v for v in a))
MANY = K * K                                        # numbers of pixels are for him at a pixel to a unit: at his size he has so many of them


def unarmed(pose, view):
    """He without what he holds."""
    out, mine = copy.copy(pose), pose.seen.get(view, {})
    out.gone = (*pose.gone, 'blade')
    if 'gone' in mine:
        out.seen = {**pose.seen, view: {**mine, 'gone': (*mine['gone'], 'blade')}}
    return out


def apart(p, a, b):
    """How far a point is from a stick."""
    d = sub(b, a)
    t = max(0, min(1, sum(x * y for x, y in zip(sub(p, a), d)) / (sum(x * x for x in d) or 1)))
    return math.dist(p, on(a, d, t))


def sticks(a, b, c, d, n=10):
    return min(apart(on(a, sub(b, a), i / n), c, d) for i in range(n + 1))


def pieces(px):
    px, out = set(px), []
    while px:
        got = [px.pop()]
        for x, y in got:
            for q in ((x + i, y + j) for i in (-1, 0, 1) for j in (-1, 0, 1)):
                if q in px:
                    px.remove(q)
                    got.append(q)
        out.append(got)
    return sorted(out, key=len, reverse=True)


# ---- one drawing, asked as it is drawn
def judge(view, pose):
    """What is wrong with it, in words."""
    pose = views.fitted(view, pose)
    q = staged(view, pose)
    if q.dropped or q.let_go or 'blade' in q.gone and q.holds not in gear.DAGGERS:
        return []
    keep = {}
    views.draw(view, pose, keep=keep)
    at = keep['at']
    e = drawing.Eye(drawing.canvas(), views.VIEWS[view])
    gear.lay(e, q)
    e.close()
    if q.holds in gear.BOWS:
        said = in_bow(q, e, at, view, pose)
    elif q.holds in gear.CROSSBOWS:
        said = in_crossbow(q, e, at, view, pose)
    else:
        said = in_hand(q, e, at) + (['his left: ' + s for s in in_hand(q, e, at, -1, 'left ')] if q.holds in gear.DAGGERS else [])
    through, v = {}, views.VIEWS[view]
    face = heading(q.shield[0] + q.turn, q.shield[1])
    ours = q.holds in gear.SHIELDS and -v.s * face[0] + v.c * face[1] + .5 * face[2] > .1      # it looks our way (from behind it, his arm is before it)
    part = lambda c: at.get(c, (0, 0, ''))[2]
    for (x, y), s in at.items() if ours else ():    # what of him shows in the middle of his shield
        if s[2] in ('left hand', 'left arm', 'cape', 'scarf', 'body', 'skirt') and all(any(part((x + dx * k, y + dy * k)) == 'shield' for k in range(1, 9)) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            through[s[2]] = through.get(s[2], 0) + 1
    said += [f'{n} px of his {name} through his shield' for name, n in through.items() if n > 2]
    x0, y0, x1, y1 = sheets.BOX                     # (its line lies one pixel further out)
    out = sum(not (x0 < drawing.CX + x < x1 - 1 and y0 < drawing.GY - 1 - y < y1 - 1) for x, y in at)
    if out:
        said.append(f'{out} px over the edge of its cell')
    return said


BOW = {'blade', 'grip', 'string', 'arrow', 'point'}


def in_bow(q, e, at, view, pose):
    """What is wrong with his bow. It may stand behind him, and then he hides some of it; but it goes through nothing of him, nothing of it lies over his face, his left fist is on its grip and his right one on the string."""
    bare = {}
    views.draw(view, unarmed(pose, view), keep=bare)
    him, v, said = bare['at'], e.v, []
    mine = {c for c, s in at.items() if s[2] in BOW}
    mid = e.px(q.head().o)
    face = [c for c in mine if him.get(c, (0, 0, ''))[2] == 'head' or c in him and him[c][2] == 'hair' and math.dist(c, mid) < 6.5 * K]
    if len(face) > 1:
        said.append(f'{len(face)} px of it over his head ({", ".join(sorted({at[c][2] for c in face}))})')
    skull, spine = q.head().o, (q.hips()(0, 0, 0), q.chest()(0, 0, 6))
    snap, pts, ends, middle, nock, aim, x = gear.curve(e, q, q.holds)
    behind = sum(at.get(c, (0, 0, ''))[2] in ('head', 'hair') for c, s in e.at.items() if s[2] in BOW)
    if behind > 3 * MANY and v.s < .3:
        said.append(f'{behind} px of it behind his head')
    near = min(math.dist(p, skull) for p in pts)
    if near < 5.4 and not q.lies and v.s < .3:
        said.append(f'a limb {near:.1f} from the middle of his skull')
    near = min(apart(p, *spine) for p in pts)
    if near < 2.4 and v.s < .3:
        said.append(f'a limb {near:.1f} from his spine')
    line = [(ends[0], middle), (middle, ends[1])] if middle else [ends]
    near = min(sticks(a, b, *spine, n=16) for a, b in line)
    if near < 1.8 and v.s < .3:
        said.append(f'the string {near:.1f} from his spine')
    near = min(apart(skull, a, b) for a, b in line)
    if near < 5.4 and not q.lies and v.s < .3:
        said.append(f'the string {near:.1f} from the middle of his skull')
    limbs = [c for c in mine if at[c][2] in ('blade', 'grip')]
    fist = sum(s[2] == 'left hand' for s in at.values())
    grip = e.px(q.palm(-1))
    hid = him.get((round(grip[0]), round(grip[1])))
    if len(limbs) > 5 * MANY and fist < 4 * MANY and v.s < .3:
        said.append(f'his left fist is not seen on it ({fist} px)')
    if q.pull is True and sum(s[2] == 'right hand' for s in at.values()) < 3 * MANY and v.s < .3 and v.c > -.3:          # (from his left his chest is before it)
        said.append('his right fist is not seen on the string')
    bits = pieces([c for c in limbs] + [c for c, s in at.items() if s[2] in ('left hand', 'string')])
    small = [len(b) for b in bits[1:] if sum(at[c][2] in ('blade', 'grip') for c in b) and len(b) < 6 * MANY]
    if small:
        said.append(f'crumbs of it: {small}')
    if 0 < len(limbs) < 12 * MANY:
        said.append(f'only {len(limbs)} px of its limbs are seen')
    return said


def in_crossbow(q, e, at, view, pose):
    """What is wrong with his crossbow: it goes through nothing of him (its butt may lean on him), nothing of it lies over his face, his right fist is seen behind its trigger, and enough of its bow is seen to know it for one."""
    bare = {}
    views.draw(view, unarmed(pose, view), keep=bare)
    him, v, said = bare['at'], e.v, []
    ours = BOW | {'guard'}
    mine, mid = {c for c, s in at.items() if s[2] in ours}, e.px(q.head().o)
    face = [c for c in mine if him.get(c, (0, 0, ''))[2] == 'head' or c in him and him[c][2] == 'hair' and math.dist(c, mid) < 6.5 * K]
    if len(face) > 1:
        said.append(f'{len(face)} px of it over his head ({", ".join(sorted({at[c][2] for c in face}))})')
    skull, spine = q.head().o, (q.hips()(0, 0, 0), q.chest()(0, 0, 6))
    if not q.lies:
        for name, lines in (('stock', [(on(q.palm(), q.blade(), -1.5), q.lines[0][1])]), ('bow', q.lines[1:-2]), ('string', q.lines[-2:])):
            near = min(apart(skull, a, b) for a, b in lines)
            if near < 5.4 and v.s < .3:
                said.append(f'its {name} {near:.1f} from the middle of his skull')
            near = min(sticks(a, b, *spine) for a, b in lines)
            if near < 2.2 and v.s < .3:
                said.append(f'its {name} {near:.1f} from his spine')
    limbs, all_ = [c for c in mine if at[c][2] == 'blade'], [c for c, s in e.at.items() if s[2] == 'blade']
    fist = sum(s[2] == 'right hand' for s in at.values())
    if len(mine) > 5 * MANY and fist < 3 * MANY and v.s < .3 and v.c > -.3:
        said.append(f'his fist is not seen on it ({fist} px)')
    if len(limbs) < .55 * len(all_):
        said.append(f'only {len(limbs)} of {len(all_)} px of its bow are seen')
    bits = pieces(mine | {c for c, s in at.items() if s[2] in ('left hand', 'right hand')})
    small = [len(b) for b in bits[1:] if any(at[c][2] in ours for c in b) and len(b) < 9 * MANY]
    if small:
        said.append(f'crumbs of it: {small}')
    return said


def in_hand(q, e, at, side=1, n=''):
    """What is wrong with what he holds in this hand. e: all that he holds, without him; at: what one sees."""
    if n + 'blade' in q.gone:
        return []
    hand, way, (butt, long, top, wide) = q.arm(side)[2], q.blade(side), gear.stick(q.holds)
    tip, skull = on(hand, way, long), q.head().o
    part = lambda c: at.get(c, (0, 0, ''))[2]
    blade = [c for c, s in e.at.items() if s[2] == n + 'blade']
    seen = [c for c in blade if part(c) == n + 'blade']
    head = sum(part(c) in HEAD for c in blade)
    fist = sum(s[2] in ((n or 'right ') + 'hand', n + 'grip', n + 'guard') for s in at.values())
    mid = e.px(skull)
    over = sum(math.dist(c, mid) < 6 * K for c in seen)
    bits = pieces(seen)
    said = []
    spine = q.hips()(0, 0, 0), q.chest()(0, 0, 6)
    near = math.dist(skull, on(hand, way, top)) - 3.4 if wide else apart(skull, on(hand, way, -butt), tip)
    if near < 7.4 and not q.lies and (seen or not wide):
        said.append(f'{near:.1f} from the middle of his skull')
    trunk = 99 if wide else sticks(on(hand, way, 2), tip, *spine)
    if trunk < 2.6 and not q.lies:
        said.append(f'{trunk:.1f} from his spine')
    if wide:                                        # a haft: all of it is one piece, with his hands on it, and its head is seen or it isn't
        whole = [c for c, s in e.at.items() if s[2] in ('blade', 'grip')]
        bits = pieces([c for c in whole if part(c) in ('blade', 'grip', 'right hand', 'left hand')])
        bits = bits[:1] + [b for b in bits[1:] if 1 < sum(part(c) in ('blade', 'grip') for c in b) < views.CRUMB and min(math.dist(c, d) for c in b for d in bits[0]) > 3]    # (his arm or his hair may lie across it)
        a, b, run = e.px(on(hand, way, -(q.butt if q.butt is not None else butt))), e.px(on(hand, way, top)), []
        n = max(2, round(math.dist(a, b)))
        for i in range(n + 1):                      # along it: does it go into him and come out again?
            c = round(a[0] + (b[0] - a[0]) * i / n), round(a[1] + (b[1] - a[1]) * i / n)
            at3 = on(hand, way, -butt + (top + butt) * i / n)
            hid = part(c) not in ('blade', 'grip', 'right hand', 'left hand', 'right arm', 'left arm', '')
            run.append((hid, math.dist(at3, skull) < 7 or apart(at3, *spine) < 2.4))
        shown = [i for i, r in enumerate(run) if not r[0]]
        inside = sum(r[0] and r[1] for r in run[shown[0]:shown[-1]]) if shown else 0
        if inside > 3:
            said.append(f'it goes into him and comes out again ({inside} px)')
        if 0 < len(seen) < .4 * len(blade):
            said.append(f'only {len(seen)} of {len(blade)} px of its head are seen')
    if 0 < len(seen) < 7 * MANY and fist < 4 * MANY:
        said.append(f'only a crumb of blade: {len(seen)} px')
    elif len(seen) > 3 * MANY and fist < 4 * MANY and head > max(3 * MANY, .2 * len(seen)):
        said.append(f'comes out from behind his head without a hand: {len(seen)} px of blade, {head} hidden')
    if len(bits) > 1 and len(bits[1]) > 1 and not any(part((x + dx, y + dy)) == 'shield' for x, y in bits[1] for dx in (-1, 0, 1) for dy in (-1, 0, 1)):          # (it may well go behind his shield)
        said.append(f'the blade in pieces of {[len(b) for b in bits]}')
    if over > 4:
        said.append(f'{over} px of blade over his head')
    return said


# ---- finding a better hold
class Scene:
    """He as this view shows him, without his sword and the arm that holds it: what a hold is asked against."""

    def __init__(self, view, pose):
        self.v = v = views.VIEWS[view]
        self.pose = q = staged(view, pose)
        e = drawing.Eye(drawing.canvas(), v)
        drawing.body(e, q)
        for side in (1, -1):
            drawing.leg(e, q, side)
        drawing.arm(e, q, -1)
        drawing.cape(e, q)
        drawing.head(e, q)
        drawing.scarf(e, q)
        if q.holds in gear.SHIELDS:
            gear.shield(e, q)
        self.at = {c: (a[0], a[2] in HEAD) for c, a in e.at.items() if a[2] not in ARM}
        self.hand, self.way = q.arm(1)[2], q.way
        self.dir = heading(q.way[0] + q.turn, q.way[1])
        self.shoulder, self.skull, self.spine = q.arm(1)[0], q.head().o, (q.hips()(0, 0, 0), q.chest()(0, 0, 6))
        self.butt, self.long, self.top, self.wide = gear.stick(q.holds)
        self.left = q.arm(-1)[0] if q.grip is not None else None
        self.e = e
        self.face = v.s < .3
        self.head_px = v.at(*(K * c for c in self.skull))

    def cost(self, hand, way):
        v, at, d = self.v, self.at, heading(way[0] + self.pose.turn, way[1])
        c = .4 * (math.dist(hand, self.hand) / 3.4) ** 2 + .45 * (math.degrees(math.acos(max(-1, min(1, sum(a * b for a, b in zip(d, self.dir)))))) / 36) ** 2
        r = math.dist(hand, self.shoulder)
        c += 4 * max(0, r - REACH) + 1.5 * max(0, 3.4 - r) + 2 * max(0, 5.4 - hand[2])
        if c > 9:
            return c
        tip = on(hand, d, self.long)
        c += 1.6 * max(0, HAIR + .4 - apart(self.skull, on(hand, d, -3), tip)) + 1.2 * max(0, 4.4 - sticks(on(hand, d, 2), tip, *self.spine)) + max(0, 5.2 - apart(hand, *self.spine))
        c += 2 * max(0, .8 - tip[2])
        if self.wide:
            c += self.head(on(hand, d, self.top)) + 1.2 * max(0, 3.6 - sticks(on(hand, d, -2), on(hand, d, -self.butt), *self.spine)) + max(0, .8 - on(hand, d, -self.butt)[2])
            if self.left:                           # and his left hand has to get there
                c += 1.3 * max(0, min(math.dist(self.left, on(hand, d, -k)) for k in (2.7, 3.7, 4.7, 5.7, 6.6)) - REACH)
        hid, last = [], -1
        ks = (-2.4, -.4, 1.8, *(3.4 + 1.3 * i for i in range(int((self.long - 3.4) / 1.3) + 1)))
        for i, k in enumerate(ks):
            p = on(hand, d, k)
            x, y = v.at(*(K * c for c in p))
            near = K * (-v.s * p[0] + v.c * p[1] + DEPTH * p[2]) + .4
            by = at.get((round(x), round(y)))
            hid.append(0 if not by or by[0] < near else 2 if by[1] else 1)
            if not hid[-1]:
                last = i
                if math.dist((x, y), self.head_px) < 7 * K:
                    c += .34 if self.face else .16
            if not (-31 < x < 30 and -8.5 < y < 44.5):
                c += 1.2
        blade = hid[3:]
        shown = blade.count(0)
        if shown < 3:
            return c + 1.4
        for i, h in enumerate(hid[:3]):
            c += (0, .28, 1.1)[h]
        for i, h in enumerate(blade):
            if h:
                c += (.1, .5)[h - 1] if i + 3 < last else (.03, .12)[h - 1]
        return c

    def head(self, m):
        """What a heavy head costs at m: it wants to be seen, all of it, and not before his face."""
        v, c = self.v, 0.0
        x, y = v.at(*(K * c for c in m))
        near = K * (-v.s * m[0] + v.c * m[1] + DEPTH * m[2])
        c += 1.4 * max(0, HAIR + 2.4 - math.dist(m, self.skull))
        r, hid, n = K * self.wide * .75, 0, 0
        for i in range(-2, 3):
            for j in range(-2, 3):
                if i * i + j * j < 6:
                    q = round(x + i * r / 2), round(y + j * r / 2)
                    by, n = self.at.get(q), n + 1
                    if by and by[0] > near + 1:
                        hid += 1
                    elif math.dist(q, self.head_px) < 7 * K:
                        c += .12 if self.face else .05
        if not (-31 + r < x < 30 - r and -8.5 + r < y < 44.5 - r):
            c += 1.6
        return c + (.02 * hid if hid < .3 * n else 1.6 * hid / n if hid < .9 * n else 1.2)

    def holds(self, seed, n=2400, keep=46):
        """Many holds, the best of them: [(cost, hand, way)]; the planned one is always among them."""
        R = random.Random(seed)
        first = (self.cost(self.hand, self.way), self.hand, self.way)
        got = [first]
        if first[0] < .3:
            return got
        for i in range(n):
            if i < n // 3 or R.random() < .2:
                (_, h, w), far, wide = first, 3.6, 46
            else:
                (_, h, w), far, wide = got[int(min(len(got), 30) * R.random() ** 2)], 1.0, 11
            h = tuple(a + R.gauss(0, far) for a in h)
            w = (w[0] + R.gauss(0, wide), max(-50, min(72, w[1] + R.gauss(0, wide * .7))))
            got.append((self.cost(h, w), h, w))
            if i % 60 == 0:
                got.sort(key=lambda g: g[0])
        out = [first]
        for g in sorted(got, key=lambda g: g[0]):
            if all(math.dist(g[1], o[1]) > .7 or abs(g[2][0] - o[2][0]) + abs(g[2][1] - o[2][1]) > 9 for o in out):
                out.append(g)
                if len(out) == keep:
                    break
        return out


def mend(job):
    """The holds of a whole action in a view: each drawing's own cost, and how unevenly the sword would leave the planned way from one drawing to the next."""
    kit, action, view = job
    ps = poses.actions(kit)[action]
    scenes = []
    for p in ps:
        p = copy.copy(p)
        p.holds = LONGEST[kit]
        scenes.append(Scene(view, p))
    if all(s.cost(s.hand, s.way) < .3 for s in scenes):
        return job, {}
    rows = []
    for i, s in enumerate(scenes):
        if s.pose.sure:
            rows.append([(0, (0, 0, 0), (0, 0, 0), s.hand, s.way)])
            continue
        rows.append([(c, sub(h, s.hand), sub(heading(*w), heading(*s.way)), h, w) for c, h, w in s.holds(f'{action}{i}{view}')])
    step = lambda a, b: .22 * (math.dist(a[1], b[1]) / 2.6) ** 2 + .5 * math.dist(a[2], b[2]) ** 2
    best = [(g[0], [k]) for k, g in enumerate(rows[0])]
    for i in range(1, len(rows)):
        now = []
        for k, g in enumerate(rows[i]):
            c, path = min(((c + step(rows[i - 1][path[-1]], g), path) for c, path in best), key=lambda t: t[0])
            now.append((c + g[0], path + [k]))
        best = now
    path = min(best, key=lambda t: t[0])[1]
    out = {}
    for i, k in enumerate(path):
        c, dh, dw, h, w = rows[i][k]
        if size(dh) > .35 or size(dw) > .07:
            t = -math.radians(scenes[i].pose.turn)
            h = (h[0] * math.cos(t) - h[1] * math.sin(t), h[0] * math.sin(t) + h[1] * math.cos(t), h[2])
            out[str(i)] = [round(a, 1) for a in h] + [round((w[0] + 180) % 360 - 180), round(w[1])]
    return job, out


def ask(job):
    kit, action, i, view, holds = job
    p = copy.copy(poses.actions(kit)[action][i])
    p.holds = holds
    return job, judge(view, p)


FIXED = {'death'}                                   # set by hand: he lies on the ground


def main(kits, mending, only=None):
    """Each round has workers of its own, so that they read the holds that the one before it has found."""
    def each(do, jobs):
        with ProcessPoolExecutor(8) as ex:
            yield from ex.map(do, jobs, chunksize=max(1, len(jobs) // 400))
    if mending:
        table = json.loads(poses.HOLDS_FILE.read_text()) if poses.HOLDS_FILE.exists() else {}
        for kit in kits:
            mine = table.setdefault(kit, {})
            for group in ([a for a in poses.actions(kit) if not poses.after(a)], [a for a in poses.actions(kit) if poses.after(a)]):       # the ones on the run take their holds from the ones that stand
                group = [a for a in group if a not in FIXED and (not only or a in only)]
                for a in group:
                    mine.pop(a, None)
                poses.HOLDS_FILE.write_text(json.dumps(table) + '\n')
                for (_, a, v), got in each(mend, [(kit, a, v) for a in group for v in views.VIEWS]):
                    if got:
                        mine.setdefault(a, {})[v] = got
                poses.HOLDS_FILE.write_text(json.dumps(table) + '\n')
            print(kit, sum(len(h) for vs in mine.values() for h in vs.values()), 'drawings held otherwise in their view')
        rows = [f'"{k}": {{\n' + ',\n'.join(f' "{a}": {{' + ',\n  '.join(f'"{v}": {json.dumps(h)}' for v, h in vs.items()) + '}' for a, vs in acts.items()) + '}' for k, acts in table.items()]
        poses.HOLDS_FILE.write_text('{' + ',\n'.join(rows) + '}\n')
    for kit in kits:
        n = m = 0
        for (_, a, i, v, w), said in each(ask, [(kit, a, i, v, w) for w in sheets.WEAPONS[kit] for a, ps in poses.actions(kit).items() for i in range(len(ps)) for v in views.VIEWS]):
            m += 1
            if said:
                n += 1
                print(f'{w} {a} {i}: {v}: ' + '; '.join(said))
        print(kit, n, 'of', m)


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('-')]
    main([a for a in args if a in LONGEST] or list(LONGEST), '--mend' in sys.argv, [a for a in args if a not in LONGEST])
