"""Shadows built from the Universal LPC Spritesheet Character Generator's layers (art/vendor/lpc, git-ignored; see
art/README.md): each kind is a list of LPC items (body, head, armour, weapon...) composed the way the generator does,
wrapped in shadow (every colour moved by its brightness onto the region's ramp, ember eyes), scaled to the game and
given eight directions.

LPC draws four directions (up, left, down, right). The diagonals are made here: the body of the front (or back)
view, narrowed a little and shifted toward the side, under the head of the side view (for the back diagonals, the
back of the head turned toward the side). The rest of the figure keeps LPC's own drawing frame for frame.

Each kind goes into sprites/enemies/shadows.json like the others: rows anim x 8 directions in DIR8 order,
'anims' {name: [first row, frames, ms]}, 'eyes' [anim][dir][frame] = the ember pupils. Every LPC file used is
listed with its authors and licences in sprites/enemies/lpc-credits.json (the game's credits read it).
"""
import json
import math
import os
import re

from PIL import Image

from .common import out
from . import shadow_common as cp

LPC = os.path.join(os.path.dirname(__file__), '..', '..', 'vendor', 'lpc')
SHEETS = os.path.join(LPC, 'spritesheets')
DEFS = os.path.join(LPC, 'sheet_definitions')
ROW = {'n': 0, 'w': 1, 's': 2, 'e': 3}
FRAMES = {'jump': 5, 'sit': 3, 'walk': 9, 'slash': 6, 'thrust': 8, 'spellcast': 7, 'shoot': 13, 'hurt': 6, 'idle': 2, 'backslash': 13,
          'halfslash': 7, 'run': 8, 'combat_idle': 2}
DIR8 = ['right', 'down-right', 'down', 'down-left', 'left', 'up-left', 'up', 'up-right']
CANVAS = 192                                         # every frame is composed on this, the 64 px figure in the middle
HEADS = ('head/', 'hat/', 'hair/', 'eyes/', 'beards/', 'facial/')
PREFER = ('iron', 'steel', 'black', 'gray', 'grey', 'brown', 'dark', 'default')


# ---- the generator's data
_defs = None
def _item(name):
    global _defs
    if _defs is None:
        _defs = {}
        for root, _, files in os.walk(DEFS):
            for f in files:
                if f.endswith('.json'):
                    _defs[f[:-5]] = os.path.join(root, f)
    with open(_defs[name]) as fh:
        return json.load(fh)


_custom = None
def _customs():
    """custom-animations.ts: {name: (frame size, [[(anim, dir, frame) per column] per row n, w, s, e])}."""
    global _custom
    if _custom is None:
        src = open(os.path.join(LPC, 'sources', 'custom-animations.ts')).read()
        _custom = {}
        for m in re.finditer(r'\n  (\w+): \{\s*frameSize: (\d+),(.*?)\n  \},', src, re.S):
            rows = re.findall(r'\[([^\[\]]*)\]', m.group(3))
            _custom[m.group(1)] = (int(m.group(2)), [[(a, d, int(i)) for a, d, i in re.findall(r'"(\w+)-(\w),(\d+)"', r)]
                                                     for r in rows])
    return _custom


def _png(path, colour=None):
    """A sheet: path.png, or the preferred colour (or the one asked for) in the folder path/."""
    if colour and os.path.isfile(os.path.join(path, colour + '.png')):
        return os.path.join(path, colour + '.png')
    if os.path.isfile(path + '.png'):
        return path + '.png'
    if os.path.isdir(path):
        fs = sorted(f for f in os.listdir(path) if f.endswith('.png'))
        for p in ((colour,) if colour else ()) + PREFER:
            if p + '.png' in fs:
                return os.path.join(path, p + '.png')
        if fs:
            return os.path.join(path, fs[0])
    return None


_ims = {}
def _open(p):
    if p not in _ims:
        _ims[p] = Image.open(p).convert('RGBA')
    return _ims[p]


class Layer:
    def __init__(self, path, z, custom=None, head=False, credit=None):
        self.path, self.z, self.custom, self.head, self.credit = path.rstrip('/'), z, custom, head, credit
        self.colour = None
        self.hold = False                            # a weapon held at rest too (its walk pose when it has no idle)


def _layers(items, body):
    """The LPC items as layers, each with its z, custom animation and whether it is part of the head."""
    res = []
    for it in items:
        if isinstance(it, tuple):                    # a raw path and z
            res.append(Layer(it[0], it[1], head=it[0].startswith(HEADS), credit=it[0]))
            continue
        d = _item(it)
        for k, v in d.items():
            if not k.startswith('layer_'):
                continue
            path = v.get(body) or v.get('male') or next((p for kk, p in v.items() if kk not in ('zPos', 'custom_animation')), None)
            if path:
                res.append(Layer(path, v.get('zPos', 0), v.get('custom_animation'), path.startswith(HEADS), it))
    return sorted(res, key=lambda l: l.z)


def _frame(layer, anim, d, i, col=None, custom=None):
    """One layer's frame (anim, direction, index) as a CANVAS image, or None where it has none."""
    if layer.custom:
        size, rows = _customs().get(layer.custom, (0, []))
        if not rows:
            return None
        if custom == layer.custom:
            j = col
        else:
            j = next((j for j, f in enumerate(rows[ROW[d]]) if f == (anim, d, i)), None)
            if j is None:
                return None
        p = _png(os.path.join(SHEETS, layer.path), layer.colour)
        if not p:
            return None
        im = _open(p)
        fr = im.crop((j * size, ROW[d] * size, (j + 1) * size, (ROW[d] + 1) * size))
    else:
        p = _png(os.path.join(SHEETS, layer.path, anim), layer.colour)
        if not p and (not layer.path.startswith(('weapon/', 'tools/', 'shield/')) or getattr(layer, 'hold', False) and anim == 'idle'):
            p, i = _png(os.path.join(SHEETS, layer.path, 'walk'), layer.colour), 0      # an item with no such animation: standing
        if not p:
            return None
        im = _open(p)
        size = 64
        if im.height < (ROW[d] + 1) * 64:
            d = 'n'                                  # one-row sheets (hurt) are the same every way
        if (i + 1) * 64 > im.width:
            i = im.width // 64 - 1
        fr = im.crop((i * 64, ROW[d] * 64, (i + 1) * 64, (ROW[d] + 1) * 64))
    res = Image.new('RGBA', (CANVAS, CANVAS))
    res.alpha_composite(fr, ((CANVAS - size) // 2, (CANVAS - size) // 2))
    return res


def _compose(layers, anim, d, i, col=None, custom=None, part=None, fx=None):
    res = Image.new('RGBA', (CANVAS, CANVAS))
    for l in layers:
        if part is not None and l.head != part:
            continue
        fr = _frame(l, anim, d, i, col, custom)
        if fr is not None and fx:                   # each layer's own colours (the bosses: armour, cloth, shadow)
            fr = fx(l, fr, d, i)
        if fr is not None:
            res.alpha_composite(fr)
    return res


def _squish(im, k, shift):
    """Narrowed about its middle by k and moved shift px: the front turned a little toward the side."""
    bb = im.getbbox()
    if not bb:
        return im
    cx, W = (bb[0] + bb[2]) / 2, im.width
    res = Image.new('RGBA', im.size)
    ip, op = im.load(), res.load()
    for X in range(W):
        x = round(cx + (X + 0.5 - cx - shift) / k - 0.5)
        if 0 <= x < W:
            for y in range(im.height):
                op[X, y] = ip[x, y]
    return res


# the eight directions from LPC's four: (the body's view, the head's view, back?, sign of the turn)
EIGHT = {'right': ('e', 'e', None), 'down-right': ('s', 'e', 1), 'down': ('s', 's', None), 'down-left': ('s', 'w', -1),
         'left': ('w', 'w', None), 'up-left': ('n', 'n', -1), 'up': ('n', 'n', None), 'up-right': ('n', 'n', 1)}


def _eight(layers, seq, fx=None):
    """seq(d) -> [(anim, d, i, col, custom)] per LPC direction; returns {DIR8 name: [frames]}."""
    res = {}
    for name, (bv, hv, sign) in EIGHT.items():
        frames = []
        for k, (anim, _, i, col, custom) in enumerate(seq(bv)):
            if sign is None:
                frames.append(_compose(layers, anim, bv, i, col, custom, fx=fx))
                continue
            body = _squish(_compose(layers, anim, bv, i, col, custom, part=False, fx=fx), 0.86, sign)
            if bv == 'n':                            # from behind: the back of the head, turned
                head = _squish(_compose(layers, anim, 'n', i, col, custom, part=True, fx=fx), 0.92, 2 * sign)
            else:
                h = seq(hv)[k]
                head = _compose(layers, h[0], hv, h[2], h[3], h[4], part=True, fx=fx)
            body.alpha_composite(head)
            frames.append(body)
        res[name] = frames
    return res


def _seq(anim, frames=None):
    """The frames of an animation, per direction: a plain LPC animation (a range of its frames), or a custom one."""
    if anim in _customs():
        size, rows = _customs()[anim]
        return lambda d: [(a, dd, i, j, anim) for j, (a, dd, i) in enumerate(rows[ROW[d]])]
    idx = frames if frames is not None else range(FRAMES[anim])
    return lambda d: [(anim, d, i, None, None) for i in idx]


# ---- the shadow
EYES = Layer('eyes/human/adult/default', 999, head=True)     # where the eyes are: LPC's eye layer, as a mask


def _ramp_of(frames_by_anim, shade):
    cols = {c[:3] for by in frames_by_anim.values() for fs in by.values() for f in fs for c in f.getdata() if c[3]}
    return cp.ramp_of(cols, shade)


def _shade(im, ramp_of):
    """Every colour by its brightness onto the ramp."""
    res = im.copy()
    px = res.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, al = px[x, y]
            if al:
                px[x, y] = (*ramp_of[(r, g, b)], 255 if al > 127 else 0)
    return res


def _pupils(mask, figure):
    """The eye layer's iris pixels (not its dark rim) where the figure is drawn and its face is not covered by a
    helmet's solid front: those become embers."""
    mp, fp = mask.load(), figure.load()
    res = []
    for y in range(mask.height):
        for x in range(mask.width):
            c = mp[x, y]
            if c[3] and cp.lum(c) > 80 and fp[x, y][3]:
                res.append((x, y))
    return res


from .shrink import shrink


def _hash(x, y):
    h = (x * 374761393 + y * 668265263) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return (h ^ (h >> 16)) / 2 ** 32


def _float(im, i, n, feet, k):
    """A ghost: lifted off the ground, bobbing, its lower body thinning away into wisps (no legs)."""
    lift = 4 + round(1.5 * math.sin(i / max(1, n) * 2 * math.pi))
    res = Image.new('RGBA', im.size)
    res.alpha_composite(im, (0, -lift))
    px = res.load()
    fade0, fade1 = feet - lift - round(20 * k), feet - lift
    for y in range(max(0, fade0), min(im.height, fade1 + 1)):
        q = (y - fade0) / max(1, fade1 - fade0)            # 0 at the waist .. 1 at the hem
        for x in range(im.width):
            if px[x, y][3] and _hash(x, y + i * 7) < q * 1.15:
                px[x, y] = (0, 0, 0, 0)
    return res


def render_kind(kind, spec):
    """Every animation in eight directions, shaded and scaled: ({anim: {dir: [frames]}}, eyes, feet, canvas size)."""
    layers = _layers(spec['items'], spec.get('body', 'male'))
    anims = {
        'idle': _seq('idle') if spec.get('idle', True) else _seq('walk', [0]),
        'walk': _seq('walk', range(1, 9)),
        'attack': _seq(spec['attack'], spec.get('attack_frames')),
        'death': _seq('hurt', range(4)),            # the stagger and slump; not the fall (head-on, it reads as a skull)
    }
    frames = {a: _eight(layers, s) for a, s in anims.items()}
    shade = spec.get('shade')
    masks = {a: _eight([EYES], s) for a, s in anims.items()} if shade and spec.get('eyes', True) else None
    ramp_of = _ramp_of(frames, shade) if shade else None
    k = spec.get('scale', 0.72)
    feet = None
    shaded, eyes = {}, {}
    for a, by in frames.items():
        shaded[a], eyes[a] = {}, {}
        for d, fs in by.items():
            shaded[a][d], eyes[a][d] = [], []
            for i, f in enumerate(fs):
                im = shrink(_shade(f, ramp_of) if ramp_of else f, k)
                if feet is None:
                    feet = im.getbbox()[3]
                pupils = sorted({(int(x * k), int(y * k)) for x, y in _pupils(masks[a][d][i], f)}) if masks and a != 'death' else []
                px = im.load()
                for x, y in pupils:
                    px[x, y] = (*cp.EMBER, 255)
                if spec.get('paint') and pupils:            # its own pieces drawn on (the mine shade's helmet lamp)
                    spec['paint'](im, a, d, i, pupils)
                if spec.get('float'):
                    im = _float(im, i, len(fs), feet, k)
                    pupils = [(x, y - 4 - round(1.5 * math.sin(i / max(1, len(fs)) * 2 * math.pi))) for x, y in pupils]
                shaded[a][d].append(im)
                eyes[a][d].append(pupils)
    # hurt from the idle frame (a flash and a shake), death goes to smoke after the fall
    shaded['hurt'] = {d: cp.hurt(fs[0]) for d, fs in shaded['idle'].items()}
    eyes['hurt'] = {d: [ps[0], [(x - 1, y) for x, y in ps[0]], [(x + 1, y) for x, y in ps[0]], ps[0]] for d, ps in eyes['idle'].items()}
    for d, fs in shaded['death'].items():
        smoke = cp.death(fs[-1], sum(map(ord, kind)))
        shaded['death'][d] = fs + smoke[2:]
        eyes['death'][d] = eyes['death'][d] + [[]] * 4
    S = shaded['idle']['down'][0].width
    return shaded, eyes, feet, S, sorted({l.credit for l in layers if l.credit})


def build_kind(kind, spec):
    from .creatures import pack
    shaded, eyes, feet, S, credits = render_kind(kind, spec)
    ms = {'idle': 400, 'walk': 100, 'attack': 80, 'hurt': 70, 'death': 110, **spec.get('ms', {})}
    return pack(kind, shaded, eyes, ms, (S, S, S // 2, feet)), credits


def build_orc(name, spec):
    """The arena's practice orcs (not shadows): LPC's own colours, in the old CraftPix orc layout the game reads
    (ORC in index.html): 64 x 64 cells, the feet on (32, 43), rows idle 4, walk 8, attack 8 (0-1 the wind-up held while
    the telegraph fills, 2-7 the swing), hurt 6, death 8, each in the eight directions."""
    shaded, _, feet, S, credits = render_kind(name, spec)
    cell, ax, ay = 64, 32, 43
    pick = {'idle': ('idle', [0, 0, 1, 1]), 'walk': ('walk', list(range(8))), 'attack': ('attack', [0, 1, 1, 2, 3, 4, 5, 5]),
            'hurt': ('hurt', [0, 1, 2, 3, 3, 3]), 'death': ('death', list(range(8)))}
    sheet = Image.new('RGBA', (8 * cell, cell * 8 * len(pick)))
    for r, (a, (src, idx)) in enumerate(pick.items()):
        for d_i, d in enumerate(DIR8):
            fs = shaded[src][d]
            for f_i, j in enumerate(idx):
                fr = fs[min(j, len(fs) - 1)]
                sheet.alpha_composite(fr.crop((S // 2 - ax, feet - 1 - ay, S // 2 - ax + cell, feet - 1 - ay + cell)), (f_i * cell, (r * 8 + d_i) * cell))
    sheet.save(out('sprites', 'enemies', f'{name}.png'))
    return credits


def _helmet_lamp(im, anim, d, i, pupils):
    """The mine shade's miner's lamp, still lit, on the front of its helmet above its eyes (as ghost miners are drawn)."""
    px = im.load()
    xs = [x for x, _ in pupils]
    y0 = min(y for _, y in pupils) - 5
    s = 1 if d in ('right', 'down-right', 'up-right') else -1 if d in ('left', 'down-left', 'up-left') else 0
    cx = round(sum(xs) / len(xs)) + s * 2
    glow = [(255, 246, 196), (255, 200, 96), (150, 104, 46)]
    for (dx, dy, c) in ((0, 0, 0), (1, 0, 1), (0, 1, 1), (1, 1, 1), (0, 2, 2), (1, 2, 2)):
        x, y = cx + dx - (1 if s < 0 else 0), y0 + dy
        if 0 <= x < im.width and 0 <= y < im.height and px[x, y][3]:
            px[x, y] = (*glow[c], 255)


# kind: body type, the region's ramp, the attack (an LPC animation, or a custom one such as the pickaxe's tool_axe),
# scale (0.72 makes an adult LPC figure Lio's height; the Brutes are bigger), and the LPC items, as the generator names them
# (sheet_definitions/**/<item>.json). The ex-CraftPix people (villains-and-bosses.md): orcs, swordsmen, vampires.
KINDS = {
 'hollow-knight': dict(body='male', shade=cp.INK, scale=0.8, attack='slash',
   items=['body', 'heads_human_male', 'legs_armour', 'feet_armour', 'torso_armour_plate', 'arms_armour', 'hat_helmet_greathelm',
          'weapon_sword_arming', 'shield_heater_revised_wood', 'shield_heater_revised_trim']),
 'long-night-shade': dict(body='male', shade=cp.SHADE, attack='slash',
   items=['body', 'heads_human_male', 'legs_pants', 'feet_boots_basic', 'torso_armour_leather', 'hat_helmet_nasal', 'cape_tattered', 'weapon_sword_longsword']),
 'ink-shade': dict(body='male', shade=cp.INKBLACK, attack='slash',
   items=['body', 'heads_human_male_gaunt', 'legs_pants', 'feet_shoes_basic', 'torso_clothes_longsleeve', 'hat_hood_cloth', 'cape_tattered', 'weapon_sword_saber']),
 'snow-shade': dict(body='muscular', shade=cp.FROST, scale=0.85, attack='slash',
   items=['body', 'heads_troll', 'legs_pants', 'feet_boots_fold', 'shoulders_mantal', 'hat_helmet_horned', 'weapon_blunt_club']),
 'mine-shade': dict(body='muscular', shade=cp.SHADE, scale=0.85, attack='tool_axe', paint=lambda *a: _helmet_lamp(*a),
   items=['body', 'heads_orc_male', 'legs_pants', 'feet_boots_basic', 'torso_aprons_overalls', 'hat_helmet_kettle', 'tool_pickaxe']),
 'slag-imp': dict(body='teen', shade=cp.SLAG, attack='slash',
   items=['body', 'heads_goblin', 'head_horns_curled', 'wings_bat', 'tail_lizard', 'legs_shorts', 'weapon_sword_dagger']),
 'net-wraith': dict(body='male', shade=cp.WATER, attack='thrust',
   items=['body', 'heads_human_male_elderly', 'legs_pantaloons', 'feet_sandals', 'torso_clothes_vest_open', 'hat_cap_leather', 'weapon_polearm_trident']),
 'silent-ghost': dict(body='female', shade=cp.PALE, attack='spellcast', float=True,
   items=['body', 'heads_human_female', 'hair_relm_xlong', 'torso_clothes_robe']),
 'page-wraith': dict(body='female', shade=cp.INK, attack='spellcast', float=True,
   items=['body', 'heads_human_male_gaunt', 'torso_clothes_robe', 'hat_hood_cloth', 'weapon_magic_simple']),
}
# the arena's practice orcs (build_orc): Orc1, and Orc3 the big one
ORCS = {
 'orc': dict(body='male', attack='slash', scale=0.72,
   items=['body', 'heads_orc_male', 'legs_pants', 'feet_boots_basic', 'torso_armour_leather', 'weapon_blunt_mace']),
 'orc-big': dict(body='muscular', attack='slash', scale=0.85,
   items=['body', 'heads_orc_male', 'legs_pants', 'feet_boots_fold', 'shoulders_pauldrons', 'arms_bracers', 'hat_helmet_barbarian_nasal', 'weapon_blunt_waraxe']),
}


def _credits(items_by_kind, layers_by_kind):
    """sprites/enemies/lpc-credits.json: per LPC item used, the generator's credits for the files we drew from
    (authors, licences, notes, where it was published), and which kinds use it."""
    res = {}
    for kind, items in items_by_kind.items():
        for it in items:
            if it not in res:
                paths = [l.path for l in layers_by_kind[kind] if l.credit == it]
                entries = [c for c in _item(it).get('credits', [])
                           if any(p.startswith(c['file'].rstrip('/')) or c['file'].startswith(p) for p in paths)]
                res[it] = {'used_by': [], 'credits': entries or _item(it).get('credits', [])}
            res[it]['used_by'].append(kind)
    return res


def build(only=None):
    if not os.path.isdir(SHEETS):
        print(f'lpc: skipped, the generator is not in {LPC} (see art/README.md)')
        return
    path = out('sprites', 'enemies', 'shadows.json')
    with open(path) as fh:
        catalogue = json.load(fh)
    for kind, spec in KINDS.items():
        if only and kind not in only:
            continue
        catalogue[kind], _ = build_kind(kind, spec)
        print('lpc', kind, catalogue[kind]['cell'])
    for name, spec in ORCS.items():
        if only and name not in only:
            continue
        build_orc(name, spec)
        print('lpc', name)
    with open(path, 'w') as fh:
        json.dump(catalogue, fh, indent=1)
    write_credits()


def write_credits():
    """lpc-credits.json and LPC-CREDITS.md for every LPC item in the game: the shadows, the orcs and the bosses
    (boss_people: every items=[...] list in it)."""
    items, layers = {}, {}
    for kind, spec in {**KINDS, **ORCS}.items():
        items[kind] = spec['items']
        layers[kind] = _layers(spec['items'], spec.get('body', 'male'))
    src = open(os.path.join(os.path.dirname(__file__), 'boss_people.py')).read()
    boss = sorted({it for m in re.finditer(r"items=\[([^\]]*)\]", src) for it in re.findall(r"'([a-z0-9_]+)'", m.group(1))})
    items['bosses'] = boss
    layers['bosses'] = [l for body in ('male', 'female', 'muscular', 'child') for l in _layers(boss, body)]
    cr = _credits(items, layers)
    with open(out('sprites', 'enemies', 'lpc-credits.json'), 'w') as fh:
        json.dump(cr, fh, indent=1, ensure_ascii=False)
    _credits_md(cr)


def _credits_md(cr):
    """art/LPC-CREDITS.md: the attribution the LPC licences ask for, readable (the game's credits must show it)."""
    lines = ['# LPC art credits', '',
             'Sprites in `sprites/enemies/` listed below are built from the',
             '[Universal LPC Spritesheet Character Generator](https://github.com/liberatedpixelcup/Universal-LPC-Spritesheet-Character-Generator)',
             "layers, recoloured, scaled and given diagonal directions (`src/builders/lpc_assets.py`, and the bosses in",
             "`src/builders/boss_people.py`). Generated by the build:",
             'do not edit by hand. Licences: CC0, CC-BY, CC-BY-SA, OGA-BY, GPL (as listed per item; where several are',
             'listed, any one of them may be chosen).', '']
    for it, v in sorted(cr.items()):
        lines.append(f"## {it} (used by {', '.join(v['used_by'])})")
        lines.append('')
        for c in v['credits']:
            lines.append(f"- `{c['file']}`: {', '.join(c.get('authors', []))}. Licences: {', '.join(c.get('licenses', []))}.")
            if c.get('notes'):
                lines.append(f"  {c['notes'].strip()}")
            for u in c.get('urls', []):
                lines.append(f'  <{u}>')
        lines.append('')
    with open(os.path.join(os.path.dirname(__file__), '..', '..', 'LPC-CREDITS.md'), 'w') as fh:
        fh.write('\n'.join(lines))
