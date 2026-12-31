"""The shadow crow with its wings folded: 'sit' (it looks about) and 'nap' (its head sunk, its beak on its breast), drawn pixel by pixel and added to its sheet below what it flies with.
Crows used to sleep in the air. Now they sit on nests, branches, sacks and bales (art/src/maps/camps.py says where), and fly down from there.

    python3 -m builders.crow_sits"""
import json

from PIL import Image

from .common import out

COLS = {'o': '#16131c', 'd': '#231f2a', 'b': '#2b2230', 'l': '#41394c', 'h': '#584658', 'e': '#ffecaa', 'k': '#8a7466'}
DIRS = ['right', 'down-right', 'down', 'down-left', 'left', 'up-left', 'up', 'up-right']
SIDE = '''
...........oooo...
..........ohllbo..
..........olbebokk
..........obbbbkko
.........olbbbbo..
.......oolbbbbbo..
.....oohllbbbbo...
....ohldllbbbbo...
...oldddddlbbbo...
..oldddddddbbo....
.oddddddoobbo.....
oddddooooooo......
oooo....k.k.......
........k.k.......'''
LOOKS = '''
...........oooo...
..........ohllbo..
.........oebbeb o.
.........obkkbbo..
.........olkbbbo..
.......oolbbbbbo..
.....oohllbbbbo...
....ohldllbbbbo...
...oldddddlbbbo...
..oldddddddbbo....
.oddddddoobbo.....
oddddooooooo......
oooo....k.k.......
........k.k.......'''.replace(' ', 'b')
FRONT = '''
...oooooo...
..ohllbbbo..
..oebbbbeo..
..obbkkbbo..
..oolkkboo..
.ohlbbbbbdo.
.olbbbbbbdo.
.odlbbbbddo.
.oddlbbdddo.
.odobbbbodo.
..ooobbooo..
....oooo....
....k..k....
....k..k....'''
ASIDE = '''
...oooooo...
..ohllbbbo..
..olbbbebokk
..obbbbbbkko
..oolbbboo..
.ohlbbbbbdo.
.olbbbbbbdo.
.odlbbbbddo.
.oddlbbdddo.
.odobbbbodo.
..ooobbooo..
....oooo....
....k..k....
....k..k....'''
BACK = '''
...oooooo...
..ohllbbbo..
..ohlbbbbo..
..olbbbbbo..
..oobbbboo..
.ohlbbbbldo.
.ollddddldo.
.oldddddddo.
.oldddddddo.
.odddddddoo.
..oddddddo..
...oddddo...
...oddddo...
....oooo....'''
NAP = '''
...........oooo...
.........oohllbo..
.......oohllbbbbo.
.....oohllbbkkbbo.
....ohldllbbbbkkko
...oldddddlbbbbkko
..oldddddddbbbbko.
.odddddddddbbbbo..
.oddddddddobbbo...
oddddddooooooo....
oddoooo.k.k.......
ooo...............'''
NAP_FRONT = '''
....oooo....
..oohllboo..
.ohlbbbbbdo.
.olkkbbkkdo.
.olbbkkbbdo.
.olbbkkbbdo.
.odlbbbbddo.
.oddlbbdddo.
.odddbbdddo.
..oooooooo..
....k..k....'''
NAP_BACK = '''
....oooo....
..oohllboo..
.ohllbbbbdo.
.ollbbbbbdo.
.oldddddldo.
.oldddddddo.
.oldddddddo.
.odddddddoo.
..oddddddo..
...oddddo...
....oooo....'''


def rows(s):
    return s.strip('\n').split('\n')


def breath(r, at):
    """Its chest full: one row more there."""
    return r[:at] + [r[at]] + r[at:]


SITS = {'side': [rows(SIDE), rows(SIDE), breath(rows(SIDE), 6), breath(rows(SIDE), 6), rows(LOOKS), rows(LOOKS)],
        'front': [rows(FRONT), rows(FRONT), breath(rows(FRONT), 6), breath(rows(FRONT), 6), rows(ASIDE), rows(ASIDE)],
        'back': [rows(BACK), rows(BACK), breath(rows(BACK), 7), breath(rows(BACK), 7), rows(BACK), rows(BACK)]}
NAPS = {'side': [rows(NAP), rows(NAP), breath(rows(NAP), 7), breath(rows(NAP), 7)],
        'front': [rows(NAP_FRONT), rows(NAP_FRONT), breath(rows(NAP_FRONT), 6), breath(rows(NAP_FRONT), 6)],
        'back': [rows(NAP_BACK), rows(NAP_BACK), breath(rows(NAP_BACK), 5), breath(rows(NAP_BACK), 5)]}
VIEW = {'right': ('side', 0), 'down-right': ('side', 0), 'up-right': ('side', 0), 'left': ('side', 1), 'down-left': ('side', 1), 'up-left': ('side', 1), 'down': ('front', 0), 'up': ('back', 0)}


def add():
    path = out('sprites', 'enemies', 'shadows.json')
    with open(path) as fh:
        catalogue = json.load(fh)
    q = catalogue['shadow-crow']
    cell, (ax, ay), first = q['cell'], q['anchor'], 32
    old = Image.open(out('sprites', q['sheet'])).convert('RGBA')
    sheet = Image.new('RGBA', (old.width, cell * (first + 16)))
    sheet.paste(old.crop((0, 0, old.width, cell * first)))
    for a, (name, drawn, ms) in enumerate((('sit', SITS, 260), ('nap', NAPS, 420))):
        q['anims'][name] = [first + a * 8, len(drawn['side']), ms]
        eyes = []
        for d, way in enumerate(DIRS):
            view, turned = VIEW[way]
            eyes.append([])
            for f, r in enumerate(drawn[view]):
                w, seen = len(r[0]), []
                assert all(len(v) == w for v in r), (name, view, [len(v) for v in r])
                for y, row in enumerate(r):
                    for x, c in enumerate(row[::-1] if turned else row):
                        if c != '.':
                            u, v = ax - w // 2 + x, ay - len(r) + y
                            sheet.putpixel((f * cell + u, (first + a * 8 + d) * cell + v), (*bytes.fromhex(COLS[c][1:]), 255))
                            if c == 'e':
                                seen.append([u, v])
                eyes[-1].append(seen)
        q['eyes'][name] = eyes
    sheet.save(out('sprites', q['sheet']))
    with open(path, 'w') as fh:
        json.dump(catalogue, fh, indent=1)
    print('the crow sits and naps:', sheet.size)


if __name__ == '__main__':
    add()
