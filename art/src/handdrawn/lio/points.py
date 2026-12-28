"""Where the point of his weapon is, for the light that goes with it, in pixels from his feet (y down). From art/src: python3 -m handdrawn.lio.points
sprites/hero/points.json: while he holds a blow back, for the star that says it is full: {weapon: {direction: [x, y]}}
sprites/hero/projectile-spawns.json: where his arrow leaves the bow, the lightning the head of his staff, and the bolt his crossbow"""
import json
import math

from . import drawing, gear, poses, sheets, views
from .skeleton import lying_open, staged

NAMES = dict(zip(sheets.ROWS, ('down', 'left', 'right', 'up', 'down-left', 'down-right', 'up-left', 'up-right')))
SHOTS = {'bow': {'attack': ('arrow', 3), 'back': ('arrow', 3), 'third': ('starshot', 4), 'cast': ('comet-draw', 4)},          # what he looses in each action, and in which drawing it is off the string,
         'staff': {'attack': ('arcane-bolt', 3), 'back': ('arcane-spark', 3), 'third': ('rune-burst', 4), 'cast': ('lightning-lance', 4)},          # or flung out of his staff
         'crossbow': {'attack': ('bolt', 3), 'back': ('bolt', 3), 'third': ('scatter-charge', 4, 3), 'cast': ('firebrand-bolt', 4)}}          # or shot (3: from where it was before the kick threw his crossbow up)
RUNS = {'run_attack': 'attack', 'run_back': 'back', 'run_third': 'third', 'run_cast': 'cast'}
WAY = {'down': (0, 1), 'left': (-1, 0), 'right': (1, 0), 'up': (0, -1), 'down-left': (-1, 1), 'down-right': (1, 1), 'up-left': (-1, -1), 'up-right': (1, -1)}


def tip(view, pose):
    q = staged(view, pose)
    if q.holds in gear.BOWS:                        # the arrow's, on the string or as it leaves it
        e = drawing.Eye(drawing.canvas(), views.VIEWS[view])
        snap, _, _, _, nock, aim, _ = gear.curve(e, q, q.holds)
        x, y = e.px(tuple(p + (gear.ARROW + .4) * v for p, v in zip(nock, aim)))
        return [math.floor(x + snap[0]), -math.floor(y + snap[1])]
    if q.holds in gear.CROSSBOWS:                   # the bolt's, that lies on its stock
        e, hand, way = drawing.Eye(drawing.canvas(), views.VIEWS[view]), q.palm(), q.blade()
        snap, n = e.spot(hand), lying_open(q.yaw, way)[1]
        x, y = e.px(tuple(p + (gear.CROSSBOWS[q.holds][0] + 3.4) * w + 1.05 * u for p, w, u in zip(hand, way, n)))
        return [math.floor(x + snap[0]), -math.floor(y + snap[1])]
    hand, way = q.arm(1)[2], q.blade()
    far = gear.TOP - q.slide if q.holds in gear.STAVES else gear.SWORDS[q.holds][0] + 1 if q.holds in gear.SWORDS else gear.DAGGERS[q.holds][0] + 1.6 if q.holds in gear.DAGGERS else gear.HEAVY[q.holds][0] + .5       # (of an axe or a hammer: its head)
    x, y = views.VIEWS[view].at(*(h + far * w for h, w in zip(hand, way)))
    return [round(x), -round(y)]


def spawns(stance='bow'):
    """{weapon: {action: {direction: the drawing, its point in the 64 x 56 cell, the way it flies, what it is}}}"""
    acts, got, shots = poses.actions(stance), {}, SHOTS[stance]
    for w in sheets.WEAPONS[stance]:
        for act, like in [(a, a) for a in shots] + list(RUNS.items()):
            shot, n, *at = shots[like]
            pose = acts[act][at[0] if at else n - (stance == 'bow')]                 # (the bow as it was drawn: from there it goes)
            pose.holds = w
            for v in sheets.ROWS:
                x, y = tip(v, pose)
                (dx, dy), name = WAY[NAMES[v]], NAMES[v]
                got.setdefault(w, {}).setdefault(act, {})[name] = {'frame': n, 'x': x + 32, 'y': y + 46, 'dx': dx, 'dy': dy, 'shot': shot}
    return got


if __name__ == '__main__':
    got = {}
    for stance, weapons in sheets.WEAPONS.items():
        held = poses.actions(stance)['cast'][2]
        for w in weapons:
            held.holds = w
            got[w] = {NAMES[v]: tip(v, held) for v in sheets.ROWS}
    (sheets.ROOT / 'points.json').write_text(json.dumps(got, separators=(',', ':')) + '\n')
    path = sheets.ROOT / 'projectile-spawns.json'
    doc = json.loads(path.read_text())
    for stance in SHOTS:
        doc['weapons'].update(spawns(stance))
    path.write_text(json.dumps(doc, indent=1))
    print({w: got[w] for w in sheets.WEAPONS['staff']})
