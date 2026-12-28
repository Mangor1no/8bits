"""Where the point of his blade is while he holds a blow back, for the star that says it is full: sprites/hero/points.json, {weapon: {direction: [x, y]}}, in pixels from his feet (y down). From art/src: python3 -m handdrawn.lio.points"""
import json

from . import gear, poses, sheets, views
from .skeleton import staged

NAMES = dict(zip(sheets.ROWS, ('down', 'left', 'right', 'up', 'down-left', 'down-right', 'up-left', 'up-right')))


def tip(view, pose):
    q = staged(view, pose)
    hand, way = q.arm(1)[2], q.blade()
    x, y = views.VIEWS[view].at(*(h + (gear.SWORDS[q.holds][0] + 1) * w for h, w in zip(hand, way)))
    return [round(x), -round(y)]


if __name__ == '__main__':
    got = {}
    for stance, weapons in sheets.WEAPONS.items():
        held = poses.actions(stance)['cast'][2]
        for w in weapons:
            held.holds = w
            got[w] = {NAMES[v]: tip(v, held) for v in sheets.ROWS}
    (sheets.ROOT / 'points.json').write_text(json.dumps(got, separators=(',', ':')) + '\n')
    print(got)
