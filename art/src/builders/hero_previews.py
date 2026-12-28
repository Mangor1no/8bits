"""The hero's previews (art/previews/hero, and every stance and weapon in weapons/), put together from the layers in sprites/hero as the game stacks them, so they show what is really there."""
import functools
import os

from PIL import Image

from builders.common import AURA_RANKS, DUSK, LOOKS, REF_BG, H, W, gif, label_sheet, out
from handdrawn.lio.poses import actions
from handdrawn.lio.sheets import ROWS, STYLES, WEAPONS, WHERE
from hero import armory
from hero.outfits import RANKS
from lib.px import sheet

DIRS = ['down', 'left', 'right', 'up', 'down-left', 'down-right', 'up-left', 'up-right']                     # the rows of every sheet
MS = {'idle': 140, 'run': 90, 'hold': 110, 'step': 60, 'hurt': 100, 'death': 140}                       # the rest: 80
HAIR = {'male': 'short', 'female': 'long'}
SHOWN = {'sword': 'plain-sword', 'knight': 'broadsword', 'heavy': 'great-axe', 'daggers': 'twin-knives', 'bow': 'longbow', 'staff': 'orb-staff', 'crossbow': 'windlass-crossbow'}               # what he holds in weapons/<stance>.gif
assert len(ROWS) == len(DIRS)


@functools.lru_cache(None)
def layer(*path):
    p = os.path.join(out('sprites', 'hero'), *path)
    return Image.open(p).convert('RGBA') if os.path.exists(p) else None


@functools.lru_cache(None)                           # (his poses are worked out for each question, and the Archer's take a second)
def where(stance, action):
    """The block of rows, the first column and the number of drawings of an action."""
    return (*WHERE[action], len(actions(stance)[action]))


def lio(stance, weapon, action, view, i, face='male', rank='Torch', style=None, aura=None):
    """One drawing, stacked: his aura's drawing, what he holds behind him, his body, his hair, what he holds before him."""
    rank, style = rank.lower(), style or HAIR[face]
    block, first, n = where(stance, action)
    x, y = (first + i % n) * W, (block * 8 + DIRS.index(view)) * H
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    if aura is not None and layer('aura', f'{rank}.png'):
        im.alpha_composite(layer('aura', f'{rank}.png').crop((aura * W, 0, (aura + 1) * W, H)))
    for part in (('weapons', f'{weapon}-back.png'), (stance, 'base', f'{face}-{rank}.png'), (stance, 'hair', f'{style}.png'), ('weapons', f'{weapon}-front.png')):
        im.alpha_composite(layer(*part).crop((x, y, x + W, y + H)))
    return im


def knight(*a, **k):
    return lio('knight', 'broadsword', *a, **k)


def big(im, n=4):
    return im.resize((W * n, H * n), Image.NEAREST)


def build():
    rows = [(face.title(), [(rk, big(knight('idle', 'down', 0, face, rk, aura=0 if rk in AURA_RANKS else None), 5)) for rk in RANKS]) for face in LOOKS]
    sheet('The hero by rank', rows, scale=5, floor=False, subtitle='The Knight with his broadsword, facing down; the ring of light from Blaze up.', **DUSK).save(out('previews', 'hero', 'ranks.png'))
    rows = [('Bald' if st == 'bald' else f'{st.title()} hair', [(d, big(knight('idle', d, 0, 'female' if st in ('long', 'bob', 'ponytail') else 'male', 'Wick', st))) for d in DIRS]) for st in STYLES]
    sheet('The hero: hair, from every side', rows, scale=4, floor=False, subtitle='The hair is a layer of its own: any style on either face.', **DUSK).save(out('previews', 'hero', 'hair.png'))
    acts = [a for a in WHERE if a != 'drive']        # (only the Artificer stands at the levers of a Titan)
    for rk in RANKS:
        label_sheet(out('previews', 'hero', 'actions', f'{rk.lower()}.png'), f'{rk.upper()}  (Knight)', [(a.replace('_', ' '), [knight(a, 'right', i, rank=rk) for i in range(where('knight', a)[2])]) for a in acts], 2)
    for a in acts:
        n = where('knight', a)[2]
        rows = [[lambda i, rk=rk, d=d: knight(a, d, i, rank=rk, aura=i % 3 if rk in AURA_RANKS else None) for rk in RANKS] for d in DIRS]
        gif(out('previews', 'hero', 'anim', f'{a}.gif'), rows, n * 3 if n % 3 and a in ('idle', 'run', 'hold') else n, ms=MS.get(a, 80))
    stances()
    lineup()


def stances(which=tuple(SHOWN)):
    """weapons/<stance>.gif: all that he does with what he holds, from every side."""
    for st in which:
        rows = [[lambda i, a=a, d=d: lio(st, SHOWN[st], a, d, i % where(st, a)[2], rank='Wick') for a in ('idle', 'run', 'step', 'attack', 'back', 'third', 'hold', 'cast', 'hurt', 'death')] for d in DIRS]
        gif(out('previews', 'weapons', f'{st}.gif'), rows, 40, ms=90, bg=REF_BG[:3])


def lineup():
    """weapons/lineup.png: every weapon in his hands, one row each."""
    shots = [('idle', 'down', 0), ('idle', 'right', 0), ('idle', 'up', 0), ('attack', 'down', 3), ('attack', 'down', 4), ('attack', 'right', 2), ('attack', 'right', 4), ('attack', 'up', 4), ('run_attack', 'right', 4)]
    rows = [(armory.WEAPONS[w].title if w in armory.WEAPONS else 'Plain sword', [lio(st, w, a, d, i, rank='Wick') for a, d, i in shots]) for st, ws in WEAPONS.items() for w in ws]
    label_sheet(out('previews', 'weapons', 'lineup.png'), 'WEAPONS  (Wick, male)', rows, 3)
