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
import os
import re

from PIL import Image

from .common import out
from . import craftpix_assets as cp
from . import mob_assets as mob

LPC = os.path.join(os.path.dirname(__file__), '..', '..', 'vendor', 'lpc')
SHEETS = os.path.join(LPC, 'spritesheets')
DEFS = os.path.join(LPC, 'sheet_definitions')
ROW = {'n': 0, 'w': 1, 's': 2, 'e': 3}
FRAMES = {'walk': 9, 'slash': 6, 'thrust': 8, 'spellcast': 7, 'shoot': 13, 'hurt': 6, 'idle': 2, 'backslash': 13,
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


def _png(path):
    """A sheet: path.png, or the preferred colour in the folder path/."""
    if os.path.isfile(path + '.png'):
        return path + '.png'
    if os.path.isdir(path):
        fs = sorted(f for f in os.listdir(path) if f.endswith('.png'))
        for p in PREFER:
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
        p = _png(os.path.join(SHEETS, layer.path))
        if not p:
            return None
        im = _open(p)
        fr = im.crop((j * size, ROW[d] * size, (j + 1) * size, (ROW[d] + 1) * size))
    else:
        p = _png(os.path.join(SHEETS, layer.path, anim))
        if not p and not layer.path.startswith(('weapon/', 'tools/', 'shield/')):
            p, i = _png(os.path.join(SHEETS, layer.path, 'walk')), 0      # an item with no such animation: standing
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


def _compose(layers, anim, d, i, col=None, custom=None, part=None):
    res = Image.new('RGBA', (CANVAS, CANVAS))
    for l in layers:
        if part is not None and l.head != part:
            continue
        fr = _frame(l, anim, d, i, col, custom)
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


def _eight(layers, seq):
    """seq(d) -> [(anim, d, i, col, custom)] per LPC direction; returns {DIR8 name: [frames]}."""
    res = {}
    for name, (bv, hv, sign) in EIGHT.items():
        frames = []
        for k, (anim, _, i, col, custom) in enumerate(seq(bv)):
            if sign is None:
                frames.append(_compose(layers, anim, bv, i, col, custom))
                continue
            body = _squish(_compose(layers, anim, bv, i, col, custom, part=False), 0.86, sign)
            if bv == 'n':                            # from behind: the back of the head, turned
                head = _squish(_compose(layers, anim, 'n', i, col, custom, part=True), 0.92, 2 * sign)
            else:
                h = seq(hv)[k]
                head = _compose(layers, h[0], hv, h[2], h[3], h[4], part=True)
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
    return cp._ramp(cols, shade)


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
            if c[3] and cp._lum(c) > 80 and fp[x, y][3]:
                res.append((x, y))
    return res


from .shrink import shrink


def build_kind(kind, spec):
    layers = _layers(spec['items'], spec.get('body', 'male'))
    anims = {
        'idle': _seq('idle') if spec.get('idle', True) else _seq('walk', [0]),
        'walk': _seq('walk', range(1, 9)),
        'attack': _seq(spec['attack'], spec.get('attack_frames')),
        'death': _seq('hurt', range(4)),            # the stagger and slump; not the fall (head-on, it reads as a skull)
    }
    frames = {a: _eight(layers, s) for a, s in anims.items()}
    masks = {a: _eight([EYES], s) for a, s in anims.items()} if spec.get('eyes', True) else None
    ramp_of = _ramp_of(frames, spec['shade'])
    k = spec.get('scale', 0.72)
    shaded, eyes = {}, {}
    for a, by in frames.items():
        shaded[a], eyes[a] = {}, {}
        for d, fs in by.items():
            shaded[a][d], eyes[a][d] = [], []
            for i, f in enumerate(fs):
                im = shrink(_shade(f, ramp_of), k)
                pupils = sorted({(int(x * k), int(y * k)) for x, y in _pupils(masks[a][d][i], f)}) if masks and a != 'death' else []
                px = im.load()
                for x, y in pupils:
                    px[x, y] = (*cp.EMBER, 255)
                shaded[a][d].append(im)
                eyes[a][d].append(pupils)
    # hurt from the idle frame (a flash and a shake), death goes to smoke after the fall
    shaded['hurt'] = {d: mob._hurt(fs[0]) for d, fs in shaded['idle'].items()}
    eyes['hurt'] = {d: [ps[0], [(x - 1, y) for x, y in ps[0]], [(x + 1, y) for x, y in ps[0]], ps[0]] for d, ps in eyes['idle'].items()}
    for d, fs in shaded['death'].items():
        smoke = mob._death(fs[-1], sum(map(ord, kind)))
        shaded['death'][d] = fs + smoke[2:]
        eyes['death'][d] = eyes['death'][d] + [[]] * 4
    # crop every frame to one cell round the figure, its feet on the anchor
    S = shaded['idle']['down'][0].width
    boxes = [f.getbbox() for by in shaded.values() for fs in by.values() for f in fs if f.getbbox()]
    x0, y0 = min(b[0] for b in boxes), min(b[1] for b in boxes)
    x1, y1 = max(b[2] for b in boxes), max(b[3] for b in boxes)
    cx = S // 2
    half = max(cx - x0, x1 - cx)
    cell = (max(2 * half, y1 - y0) + 3) // 4 * 4
    top = y1 - cell
    left = cx - cell // 2
    feet = shaded['idle']['down'][0].getbbox()[3]
    order = ['idle', 'walk', 'attack', 'hurt', 'death']
    ms = {'idle': 400, 'walk': 100, 'attack': 80, 'hurt': 70, 'death': 110, **spec.get('ms', {})}
    width = max(len(fs) for by in shaded.values() for fs in by.values())
    sheet = Image.new('RGBA', (width * cell, cell * 8 * len(order)))
    table, eyes_out = {}, {}
    for a_i, a in enumerate(order):
        n = len(shaded[a]['down'])
        table[a] = [a_i * 8, n, ms[a]]
        eyes_out[a] = []
        for d_i, d in enumerate(DIR8):
            for f_i, f in enumerate(shaded[a][d]):
                sheet.alpha_composite(f.crop((left, top, left + cell, top + cell)), (f_i * cell, (a_i * 8 + d_i) * cell))
            eyes_out[a].append([[[x - left, y - top] for x, y in p] for p in eyes[a][d]])
    sheet.save(out('sprites', 'enemies', f'{kind}.png'))
    credits = sorted({l.credit for l in layers if l.credit})
    return {'sheet': f'enemies/{kind}.png', 'cell': cell, 'anchor': [cell // 2, feet - 1 - top], 'dirs': DIR8,
            'anims': table, 'eyes': eyes_out}, credits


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
   items=['body', 'heads_orc_male', 'legs_pants', 'feet_boots_fold', 'shoulders_mantal', 'hat_helmet_barbarian', 'weapon_blunt_club']),
 'mine-shade': dict(body='muscular', shade=cp.SHADE, scale=0.85, attack='tool_axe',
   items=['body', 'heads_orc_male', 'legs_pants', 'feet_boots_basic', 'torso_aprons_overalls', 'hat_helmet_kettle', 'tool_pickaxe']),
 'slag-imp': dict(body='teen', shade=cp.SLAG, attack='slash',
   items=['body', 'heads_goblin', 'legs_shorts', 'torso_clothes_sleeveless', 'weapon_sword_dagger']),
 'net-wraith': dict(body='male', shade=cp.WATER, attack='thrust',
   items=['body', 'heads_human_male_elderly', 'legs_pantaloons', 'feet_sandals', 'torso_clothes_vest_open', 'hat_cap_leather', 'weapon_polearm_trident']),
 'silent-ghost': dict(body='female', shade=cp.PALE, attack='spellcast',
   items=['body', 'heads_human_female', 'hair_relm_xlong', 'torso_clothes_robe']),
 'page-wraith': dict(body='female', shade=cp.INK, attack='spellcast',
   items=['body', 'heads_human_male_gaunt', 'torso_clothes_robe', 'hat_hood_cloth', 'weapon_magic_simple']),
 'shadow-scarecrow': dict(body='male', shade=cp.SHADE, attack='spellcast',
   items=['body', 'heads_jack', 'legs_pantaloons', 'torso_clothes_longsleeve2', 'hat_tricorne', 'hat_tricorne_thatch']),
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
    items, layers = {}, {}
    for kind, spec in KINDS.items():
        if only and kind not in only:
            continue
        catalogue[kind], items[kind] = build_kind(kind, spec)
        layers[kind] = _layers(spec['items'], spec.get('body', 'male'))
        print('lpc', kind, catalogue[kind]['cell'])
    with open(path, 'w') as fh:
        json.dump(catalogue, fh, indent=1)
    if not only:
        cr = _credits(items, layers)
        with open(out('sprites', 'enemies', 'lpc-credits.json'), 'w') as fh:
            json.dump(cr, fh, indent=1, ensure_ascii=False)
        _credits_md(cr)


def _credits_md(cr):
    """art/LPC-CREDITS.md: the attribution the LPC licences ask for, readable (the game's credits must show it)."""
    lines = ['# LPC art credits', '',
             'Sprites in `sprites/enemies/` listed below are built from the',
             '[Universal LPC Spritesheet Character Generator](https://github.com/liberatedpixelcup/Universal-LPC-Spritesheet-Character-Generator)',
             "layers, recoloured, scaled and given diagonal directions (`src/builders/lpc_assets.py`). Generated by the build:",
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
