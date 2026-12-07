"""Build every hero and aura asset, plus the preview sheets.

    python3 build.py            # from art/src

Game-ready sprite sheets (1x, transparent, 64 x 56 cells, ground anchor (32, 46)):
  art/sprites/hero/<look>-<rank>.png   4-direction sheet: for each action four rows
                                       (down, left, right, up), frames left to right; the hero
                                       with his plain sword and each face's own hair, all in one
  The layers the game puts together, per class stance (sword, knight, heavy, daggers, bow,
  staff, crossbow), every sheet laid out the same way:
  art/sprites/hero/<stance>/base/<face>-<rank>.png  the hero, no hair, no weapon
  art/sprites/hero/<stance>/hair/<style>-<rank>.png that hair style alone (either face)
  art/sprites/hero/weapons/<weapon>-back.png        the weapon behind him
  art/sprites/hero/weapons/<weapon>-front.png       the weapon in front of him, with its slashes
                                       Draw weapon back, base, hair, weapon front.
  art/sprites/aura/<rank>.png          3 frames in a row
  art/sprites/props/training-dummy.png the training dummy: idle 4, hit-right/left/up/down 6 (dummy.py)
  art/sprites/hero/projectile-spawns.json  per ranged weapon, action and direction: the frame
                                       the shot leaves on, where its head starts and its way
  art/sprites/fx/projectiles/<name>.png  a flying projectile: one row per direction (16, from
                                       east clockwise; one row if it flies one way), frames
                                       left to right, the projectile's position at the centre
  art/sprites/fx/impacts/<name>.png    its hit: frames left to right
  art/sprites/fx/projectiles.json      sizes, frame counts, fps, speeds, which impact
  art/sprites/hero/power/<weapon>-<rank>.png  rank power over the attacks (Spark up; the hero
                                       grid, attack and run-attack rows), drawn over weapon front
  art/sprites/fx/rank/<rank>-trail.png / -hit.png  rank power under the hero's projectiles and
                                       over his hits; art/sprites/fx/rank-power.json
Previews:
  art/concepts/hero-ranks.png          every rank facing down, on its aura
  art/concepts/hero-hair.png           every hair style on both faces, and the hair colours
  art/concepts/aura-rings.png          every aura frame, enlarged
  art/concepts/actions/<rank>.png      every action of one rank (male), 4 directions
  art/concepts/anim/<action>.gif       one action, every rank, all 4 directions
  art/concepts/weapons/lineup.png      every weapon base in his hands, key frames
  art/concepts/weapons/<stance>.gif    one stance, every action, 4 directions (shots flying)
  art/concepts/fx/projectiles.png      every projectile in 8 directions and its impact
  art/concepts/fx/projectiles.gif      every projectile flying and hitting
  art/concepts/fx/rank-power.gif/png   the same attacks at every rank
  art/concepts/dummy/attacks.gif       the hero attacking the training dummy, every class, Wick and Keeper
  art/concepts/dummy/training-dummy.png  the dummy's own sheet, enlarged
"""
import json
import math
import os

from PIL import Image, ImageDraw

from px import sheet, hx, font
from hero3 import RANKS
import hair
from rpg import ACTIONS, DIRS, W, H, frames, image, layer_frames, over
import kits
import fx
import power
import dummy
import rpg
from aura import aura, AURA_RANKS, FRAMES
import crew
import npc
import beasts
import mossback
import saltmere
import frostpeak
import embermines
import sylvanreach
import aldric
import giants

ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), '..'))
LOOKS = ['male', 'female']
DARK = dict(bg='#1C1722', cell_bg='#2C2436', ink=('#F3EDE0', '#B8B2A6', '#E8B04B', '#D8CBB0'))
DUSK = dict(bg='#2C2436', cell_bg='#4E465C', ink=('#F3EDE0', '#B8B2A6', '#E8B04B', '#D8CBB0'))
REF_BG = (190, 200, 192, 255)
COLS = max(n for _, n, _ in ACTIONS)


def out(*parts):
    p = os.path.join(ROOT, *parts)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    return p


def on_aura(rank, f, cells):
    im = aura(rank, f).image(1) if rank in AURA_RANKS else Image.new('RGBA', (W, H), (0, 0, 0, 0))
    im.alpha_composite(image(cells))
    return im


def _hero_frames(look, rank, kit=None, layer=None):
    """Every frame of the sheet: [(column, row, cells)]: the whole hero, or one layer of him
    ('back', 'body', 'front')."""
    got, r = [], 0
    for act, n, _ in ACTIONS:
        for d in DIRS:
            if layer is None:
                fr = frames(look, rank, act, d, kit)
            else:
                fr = [L[layer] for L in layer_frames(look, rank, act, d, kit)]
            got += [(c, r, cells) for c, cells in enumerate(fr)]
            r += 1
    return got


def _sheet_img(cells_list):
    img = Image.new('RGBA', (W * COLS, H * 4 * len(ACTIONS)), (0, 0, 0, 0))
    for c, r, cells in cells_list:
        img.alpha_composite(image(cells), (c * W, r * H))
    return img


def stances():
    """[(stance name, its weapons)]: the plain sword (rpg.py's own), then the class stances."""
    return [('sword', [None])] + [(st.name, [w for w in kits.WEAPONS.values() if w.stance is st])
                                  for st in kits.STANCES]


def hero_sheets():
    """Per stance: a base per face and rank (no hair, no weapon) and a hair sheet per style. A hair
    sheet holds every pixel where the hero with that hair differs from the bald one, so base + hair
    is exactly the hero with that hair, on either face. Per weapon: its back and front layers,
    the same for every face, rank and hair. The plain-sword hero is also written whole."""
    for name, weapons in stances():
        kit = weapons[0]
        for rank in RANKS:
            base = {face: _hero_frames(face + '/none', rank, kit, 'body') for face in LOOKS}
            for face in LOOKS:
                _sheet_img(base[face]).save(out('sprites', 'hero', name, 'base', f'{face}-{rank.lower()}.png'))
            for style in hair.STYLES:
                layer = None
                for face in LOOKS:
                    full = _hero_frames(f'{face}/{style}', rank, kit, 'body')
                    diff = [(c, r, {q: v for q, v in cells.items() if b.get(q) != v})
                            for (c, r, cells), (_, _, b) in zip(full, base[face])]
                    assert all(q in cells for (_, _, cells), (_, _, b) in zip(full, base[face]) for q in b)
                    assert layer is None or diff == layer, (name, rank, style, 'hair layer differs by face')
                    layer = diff
                    if name == 'sword' and style == hair.DEFAULT[face]:
                        _sheet_img(_hero_frames(face, rank)).save(out('sprites', 'hero', f'{face}-{rank.lower()}.png'))
                _sheet_img(layer).save(out('sprites', 'hero', name, 'hair', f'{style}-{rank.lower()}.png'))
        # every weapon of the stance holds the same body
        if len(weapons) > 1:
            assert _hero_frames('male/none', 'Wick', weapons[-1], 'body') == _hero_frames('male/none', 'Wick', kit, 'body')
        for w in weapons:
            slug = w.name if w else 'plain-sword'
            for side in ('back', 'front'):
                lay = _hero_frames('male/none', 'Wick', w, side)
                assert lay == _hero_frames('female/long', 'Keeper', w, side), (slug, side, 'weapon layer differs')
                _sheet_img(lay).save(out('sprites', 'hero', 'weapons', f'{slug}-{side}.png'))


def aura_sheets():
    for rank in AURA_RANKS:
        img = Image.new('RGBA', (W * FRAMES, H), (0, 0, 0, 0))
        for f in range(FRAMES):
            img.alpha_composite(aura(rank, f).image(1), (f * W, 0))
        img.save(out('sprites', 'aura', f'{rank.lower()}.png'))


def _label_sheet(path, title, rows, scale, bg=REF_BG):
    """rows: [(label, [PIL images])]. Reference-style sheet: black pill labels, flat background."""
    lab_w = 150
    cw, ch = W * scale, H * scale
    cols = max(len(r[1]) for r in rows)
    im = Image.new('RGBA', (lab_w + cols * cw + 16, 56 + len(rows) * ch), bg)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 8, 360, 44), radius=18, fill=(0, 0, 0, 255))
    d.text((18, 14), title, font=font(20, True), fill=(255, 255, 255, 255))
    for r, (label, ims) in enumerate(rows):
        y = 56 + r * ch
        d.text((10, y + ch // 2 - 8), label, font=font(13, True), fill=(30, 30, 36, 255))
        for c, fr in enumerate(ims):
            im.alpha_composite(fr.resize((cw, ch), Image.NEAREST), (lab_w + c * cw, y))
    im.convert('RGB').save(path)


def previews():
    rows = []
    for lk in LOOKS:
        rows.append((lk.title(), [(rk, on_aura(rk, 0, frames(lk, rk, 'idle', 'down')[0]).resize((W * 5, H * 5), Image.NEAREST))
                                  for rk in RANKS]))
    sheet('The hero by rank', rows, scale=5, floor=False,
          subtitle='Facing down, idle frame 1, standing on aura frame 1 (aura from Blaze up).',
          **DUSK).save(out('concepts', 'hero-ranks.png'))

    big = lambda look: (look, image(frames(look, 'Wick', 'idle', 'down')[0]).resize((W * 4, H * 4), Image.NEAREST))
    side = lambda look, d: (d, image(frames(look, 'Wick', 'idle', d)[0]).resize((W * 4, H * 4), Image.NEAREST))
    rows = [(f'{face.title()} face', [big(f'{face}/none')] + [big(f'{face}/{st}') for st in hair.STYLES])
            for face in LOOKS]
    rows += [(f'{st.title()} hair, every view',
              [side(f"{hair.DEFAULT_FACE.get(st, ['male', 'female'][i % 2])}/{st}", d) for d in DIRS])
             for i, st in enumerate(hair.STYLES)]
    rows += [('Colours', [(col, big(f'{face}/{st}/{col}')[1]) for face, st, col in
                          zip(['male', 'female'] * 3, ['spiky', 'long', 'ponytail', 'bob', 'short'], hair.COLOURS)])]
    sheet('The hero: face + hair', rows, scale=4, floor=False,
          subtitle='The hair is its own layer: any style on either face, any colour. "none" is the bald base.',
          **DUSK).save(out('concepts', 'hero-hair.png'))

    rows = [(rk, [(f'frame {f + 1}', aura(rk, f)) for f in range(FRAMES)]) for rk in AURA_RANKS]
    sheet('Aura rings: 3 frames per rank', rows, scale=5, floor=False,
          subtitle='64 x 56, anchor (32, 46) under the hero. Frame 1 > 2 > 3 > 1: the ripple grows outward.',
          **DARK).save(out('concepts', 'aura-rings.png'))

    for rk in RANKS:
        rows = []
        for act, n, _ in ACTIONS:
            for d in DIRS:
                rows.append((f'{act} - {d}', [image(c) for c in frames('male', rk, act, d)]))
        _label_sheet(out('concepts', 'actions', f'{rk.lower()}.png'), f'{rk.upper()}  (male)', rows, 2)


def _gif(path, grid, n, scale=2, ms=110, bg=REF_BG[:3], size=(W, H)):
    """grid: rows of callables f(i) -> PIL image."""
    pad = 2
    cw, ch = size[0] * scale, size[1] * scale
    rows, cols = len(grid), max(len(r) for r in grid)
    shots = []
    for i in range(n):
        im = Image.new('RGBA', (cols * (cw + pad) + pad, rows * (ch + pad) + pad), bg + (255,))
        for r, row in enumerate(grid):
            for c, fn in enumerate(row):
                im.alpha_composite(fn(i).resize((cw, ch), Image.NEAREST), (pad + c * (cw + pad), pad + r * (ch + pad)))
        shots.append(im.convert('RGB').convert('P', palette=Image.ADAPTIVE, colors=255))
    shots[0].save(path, save_all=True, append_images=shots[1:], duration=ms, loop=0, disposal=2,
                  optimize=False)


TIMING = {'idle': 140, 'run': 90, 'attack': 80, 'run_attack': 80,
          'hurt': 100, 'death': 140}


def gifs():
    for act, n, _ in ACTIONS:
        cache = {(rk, d): frames('male', rk, act, d) for rk in RANKS for d in DIRS}
        loop = n * 3 if n % 3 else n            # loop the 3-frame aura too
        grid = [[(lambda i, rk=rk, d=d: on_aura(rk, i % FRAMES, cache[(rk, d)][i % n])) for rk in RANKS]
                for d in DIRS]
        _gif(out('concepts', 'anim', f'{act}.gif'), grid, loop, ms=TIMING[act])


def spawn_points(w):
    """{action: {direction: {frame, x, y, dx, dy, shot}}}: where weapon w's shot leaves, read off
    the effects as the frames are drawn (kits.SPAWN), in sheet-cell pixels."""
    got = {}
    for act, n, _ in ACTIONS:
        for d in DIRS:
            for i, p in enumerate(rpg.poses(act, w)):
                kits.SPAWN.clear()
                rpg.render_layers('male/none', 'Wick', d, p)
                if not kits.SPAWN:
                    continue
                s = dict(kits.SPAWN)
                x, y, dx = s['x'], s['y'] - p.hop, s['dx']
                if d in ('left', 'up'):     # those views are mirrored after drawing
                    x, dx = 2 * rpg.AX - 1 - x, -dx
                got.setdefault(act, {})[d] = dict(frame=i, x=x, y=y, dx=dx + 0, dy=s['dy'], shot=s['shot'])
    return got


def projectile_spawns():
    """sprites/hero/projectile-spawns.json, for every weapon that shoots."""
    doc = {'about': 'Where each ranged weapon\'s shot leaves the hero: the attack frame (0-based) '
                    'it spawns on, its head (x, y) in the 64 x 56 cell, and the way it flies (dx, dy). '
                    'Place the projectile with its centre `lead` px behind the head (projectiles.json).',
           'weapons': {}}
    for w in kits.WEAPONS.values():
        sp = spawn_points(w)
        if sp:
            doc['weapons'][w.name] = sp
    with open(out('sprites', 'hero', 'projectile-spawns.json'), 'w') as f:
        json.dump(doc, f, indent=1)
    return doc


def _clip_over(base, im, x, y):
    """alpha_composite that lets im hang off any edge of base."""
    x0, y0 = max(0, -x), max(0, -y)
    x1, y1 = min(im.size[0], base.size[0] - x), min(im.size[1], base.size[1] - y)
    if x1 > x0 and y1 > y0:
        base.alpha_composite(im.crop((x0, y0, x1, y1)), (x + x0, y + y0))


def with_shot(ims, sp, ms, rank='Wick'):
    """The frames of one action with its shot flying out from the spawn (previews only: in the game
    the projectile is its own sprite), with the rank's trail. sp: spawn_points()[action][direction]."""
    if not sp:
        return ims
    pr = fx.BY_NAME[sp['shot']]
    step = pr.speed * 16 * ms / 1000
    deg = math.degrees(math.atan2(sp['dy'], sp['dx'])) % 360
    out_ims = []
    for i, im in enumerate(ims):
        k = i - sp['frame']
        if k >= 0:
            im = im.copy()
            hx_, hy_ = sp['x'] + sp['dx'] * step * k, sp['y'] + sp['dy'] * step * k
            cx, cy = hx_ - sp['dx'] * pr.lead, hy_ - sp['dy'] * pr.lead
            shot = power.shot_image(pr, deg, k, rank)
            _clip_over(im, shot, round(cx - shot.size[0] / 2), round(cy - shot.size[1] / 2))
        out_ims.append(im)
    return out_ims


class _NoEffects:
    """Draw the hero with no weapon effects (no arcs, cracks, sparks or flashes)."""
    def __enter__(self):
        self.saved = kits.Weapon.effect, rpg._swing_arc
        kits.Weapon.effect = lambda self, L, v, p: None
        rpg._swing_arc = lambda c, v, p: None

    def __exit__(self, *a):
        kits.Weapon.effect, rpg._swing_arc = self.saved


POWER_ACTIONS = ('attack', 'run_attack')


def effect_seq(w, act, d):
    """Weapon w's effect pixels on each frame of an action: the hero drawn with effects, less the
    same hero drawn without them."""
    full = frames('male/none', 'Wick', act, d, w)
    with _NoEffects():
        bare = frames('male/none', 'Wick', act, d, w)
    return ([{q: c for q, c in a.items() if b.get(q) != c} for a, b in zip(full, bare)],
            [{q for q, c in b.items() if c[3] == 255} for b in bare])


def power_overlays(w):
    """{rank: {(action, direction): [overlay cells per frame]}} for weapon w (None: plain sword)."""
    slug = w.name if w else 'plain-sword'
    seqs = {(a, d): effect_seq(w, a, d) for a in POWER_ACTIONS for d in DIRS}
    return {rk: {k: power.melee_overlay(seq, rk, (slug,) + k, solid) for k, (seq, solid) in seqs.items()}
            for rk in power.POWER_RANKS}


def power_sheets():
    """sprites/hero/power/<weapon>-<rank>.png (the hero grid, attack and run-attack rows) and
    sprites/fx/rank/: every rank's projectile trail and hit, rank-power.json."""
    for name, weapons in stances():
        for w in weapons:
            slug = w.name if w else 'plain-sword'
            for rk, ov in power_overlays(w).items():
                img = Image.new('RGBA', (W * COLS, H * 4 * len(ACTIONS)), (0, 0, 0, 0))
                r = 0
                for act, n, _ in ACTIONS:
                    for d in DIRS:
                        for c, cells in enumerate(ov.get((act, d), [])):
                            img.alpha_composite(power.cells_image(cells, W, H), (c * W, r * H))
                        r += 1
                img.save(out('sprites', 'hero', 'power', f'{slug}-{rk.lower()}.png'))
    for rk in power.POWER_RANKS:
        power.trail_sheet(rk).save(out('sprites', 'fx', 'rank', f'{rk.lower()}-trail.png'))
        power.hit_sheet(rk).save(out('sprites', 'fx', 'rank', f'{rk.lower()}-hit.png'))
    with open(out('sprites', 'fx', 'rank-power.json'), 'w') as f:
        json.dump(power.catalogue(), f, indent=1)


RANK_SHOWCASE = [('Plain sword', None), ('Great axe', 'great-axe'), ('Twin knives', 'twin-knives'),
                 ('Longbow', 'longbow'), ('Orb staff', 'orb-staff'), ('Arbalest', 'arbalest')]


def rank_power_previews():
    """concepts/fx/rank-power.gif: every rank (rows) attacking with a weapon of each stance (facing
    right, on the rank's aura) and a hit; concepts/fx/rank-power.png: the key frames, still."""
    weps = [(t, kits.WEAPONS[s] if s else None) for t, s in RANK_SHOWCASE]
    cells = {}
    for t, w in weps:
        ov = power_overlays(w)
        sp = spawn_points(w) if w else {}
        for rk in RANKS:
            ims = []
            for c, base in enumerate(frames('male', rk, 'attack', 'right', w)):
                im = on_aura(rk, c % FRAMES, base)
                if rk in ov:
                    im.alpha_composite(power.cells_image(ov[rk][('attack', 'right')][c], W, H))
                ims.append(im)
            cells[(t, rk)] = with_shot(ims, sp.get('attack', {}).get('right'), 110, rk)
    imp = fx.IMPACTS['arrow-hit']
    for rk in RANKS:
        hits = []
        for i in range(8):
            im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            if i < imp.frames:
                _clip_over(im, imp.frame(i), W // 2 - imp.size // 2, 30 - imp.size // 2)
            if rk in power.POWER_RANKS and i < power.HIT_FRAMES:
                _clip_over(im, power.hit_frame(rk, i), W // 2 - power.SIZE // 2, 30 - power.SIZE // 2)
            hits.append(im)
        cells[('Hit', rk)] = hits
    cols = [t for t, _ in weps] + ['Hit']
    grid = [[(lambda i, k=(t, rk): cells[k][i % 8]) for t in cols] for rk in RANKS]
    _gif(out('concepts', 'fx', 'rank-power.gif'), grid, 8, ms=110)
    keyf = {'Plain sword': 4, 'Great axe': 4, 'Twin knives': 2, 'Longbow': 5, 'Orb staff': 5, 'Arbalest': 4, 'Hit': 2}
    rows = [(rk, [cells[(t, rk)][keyf[t]] for t in cols]) for rk in RANKS]
    _label_sheet(out('concepts', 'fx', 'rank-power.png'),
                 'RANK POWER  (attack facing right; last column: a hit)', rows, 3)


WEAPON_SHOTS = [('idle', 'down', 0), ('idle', 'right', 0), ('idle', 'up', 0), ('attack', 'down', 3),
                ('attack', 'down', 4), ('attack', 'right', 2), ('attack', 'right', 4), ('attack', 'up', 4),
                ('run_attack', 'right', 4)]


def weapon_previews():
    """concepts/weapons/lineup.png: every weapon base in his hands (key frames), and one GIF per
    stance (concepts/weapons/<stance>.gif: rows down, left, right, up; one column per action)."""
    rows = []
    for name, weapons in stances():
        for w in weapons:
            title = w.title if w else 'Plain sword'
            sp = spawn_points(w) if w else {}
            rows.append((title, [with_shot([image(c) for c in frames('male', 'Wick', a, d, w)],
                                           sp.get(a, {}).get(d), 110)[i] for a, d, i in WEAPON_SHOTS]))
    _label_sheet(out('concepts', 'weapons', 'lineup.png'), 'WEAPONS  (Wick, male)', rows, 3)
    for name, weapons in stances():
        if name == 'sword':
            continue
        w = weapons[1]
        sp = spawn_points(w)
        cache = {(a, d): with_shot([image(c) for c in frames('male', 'Wick', a, d, w)], sp.get(a, {}).get(d), 110)
                 for a, n, _ in ACTIONS for d in DIRS}
        grid = [[(lambda i, a=a, d=d, n=n: cache[(a, d)][i % n]) for a, n, _ in ACTIONS] for d in DIRS]
        _gif(out('concepts', 'weapons', f'{name}.gif'), grid, 40, ms=110)


def fx_assets():
    """Projectiles and their impacts: game sheets, projectiles.json and the previews."""
    for p in fx.PROJECTILES:
        fx.projectile_sheet(p).save(out('sprites', 'fx', 'projectiles', f'{p.name}.png'))
    for imp in fx.IMPACTS.values():
        fx.impact_sheet(imp).save(out('sprites', 'fx', 'impacts', f'{imp.name}.png'))
    with open(out('sprites', 'fx', 'projectiles.json'), 'w') as f:
        json.dump(fx.catalogue(), f, indent=1)
    fx.preview_sheet(out('concepts', 'fx', 'projectiles.png'))
    fx.preview_gif(out('concepts', 'fx', 'projectiles.gif'))


DIGITS = {'0': '111101101101111', '1': '010110010010111', '2': '111001111100111', '3': '111001111001111',
          '4': '101101111001001', '5': '111100111001111', '6': '111100111101111', '7': '111001001010010',
          '8': '111101111101111', '9': '111101111001111', ',': '000000000010100'}


def _number(im, text, x, y, col, alpha=255):
    """A damage number in a 3 x 5 pixel font, outlined in ink, its middle at x."""
    cells = {}
    w = 4 * len(text) - 1
    for k, ch in enumerate(text):
        for j, bit in enumerate(DIGITS[ch]):
            if bit == '1':
                cells[(x - w // 2 + k * 4 + j % 3, y + j // 3)] = col
    ink = {}
    for (cx, cy) in cells:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if (cx + dx, cy + dy) not in cells:
                    ink[(cx + dx, cy + dy)] = rpg.OUT
    for cs in (ink, cells):
        for (cx, cy), c in cs.items():
            if 0 <= cx < im.size[0] and 0 <= cy < im.size[1]:
                rgb = tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
                base = im.getpixel((cx, cy))
                a = alpha / 255
                im.putpixel((cx, cy), tuple(int(base[i] * (1 - a) + rgb[i] * a) for i in range(3)) + (255,))


# (label, weapon slug, melee impact, hit frames (0-based) or None for a shot, gap to the dummy, damage)
DUMMY_ROWS = [
    ('No class: plain sword', None, 'slash-hit', (4,), 26, (14,)),
    ('Knight: broadsword', 'broadsword', 'slash-hit', (4,), 27, (22,)),
    ('Breaker: great axe', 'great-axe', 'smash-hit', (4,), 27, (38,)),
    ('Assassin: twin knives', 'twin-knives', 'slash-hit', (2, 3, 4, 6), 20, (7, 8, 7, 12)),
    ('Archer: longbow', 'longbow', None, None, 110, (24,)),
    ('Mage: orb staff', 'orb-staff', None, None, 104, (27,)),
    ('Artificer: arbalest', 'arbalest', None, None, 110, (31,)),
]
DUMMY_RANKS = [('Wick', 1, '#FFFFFF'), ('Keeper', 61, '#FFE068')]   # rank, damage multiplier, number colour
SCENE, GROUND, DUMMY_T, DUMMY_MS = (176, 72), 58, 20, 80


def _grass(w, h, seed=3):
    im = Image.new('RGBA', (w, h), (98, 124, 84, 255))
    for k in range(70):
        x, y = (k * 37 + seed * 11) % w, (k * 53 + seed * 7) % h
        im.putpixel((x, y), (84, 108, 72, 255))
        if k % 3 == 0 and x + 1 < w:
            im.putpixel((x + 1, y), (112, 140, 94, 255))
    return im


def dummy_scene(row, rank, mult, ncol):
    """The frames of one hero-vs-dummy scene: he attacks once (facing right) and goes back to idle;
    the hits land, the dummy rocks, the impacts and the rank's hit play and the numbers pop."""
    label, slug, imp_name, hit_frames, gap, dmg = row
    w = kits.WEAPONS[slug] if slug else None
    hx = 56 if hit_frames else 30
    dx = hx + gap
    top = GROUND - rpg.AY
    att = frames('male', rank, 'attack', 'right', w)
    idle = frames('male', rank, 'idle', 'right', w)
    ov = power_overlays(w).get(rank, {}).get(('attack', 'right')) if rank in power.POWER_RANKS else None
    hits = []                                   # (t, impact, (x, y), damage)
    shot = None
    if hit_frames:
        for k, t in enumerate(hit_frames):
            hits.append((t, fx.IMPACTS[imp_name], (dx - 4, top + 28 - k % 2 * 3), dmg[k] * mult))
    else:
        sp = spawn_points(w)['attack']['right']
        pr = fx.BY_NAME[sp['shot']]
        step = pr.speed * 16 * DUMMY_MS / 1000
        x0, y0 = hx - rpg.AX + sp['x'], top + sp['y']
        k = 0
        while x0 + step * k < dx - 6:
            k += 1
        shot = (pr, sp['frame'], x0, y0, step, sp['frame'] + k)
        hits.append((sp['frame'] + k, fx.IMPACTS[pr.impact], (dx - 5, y0), dmg[0] * mult))
    shake = power.FEEL[rank][1]
    out_frames = []
    for t in range(DUMMY_T):
        im = _grass(*SCENE)
        lay = Image.new('RGBA', SCENE, (0, 0, 0, 0))
        last = [h for h in hits if h[0] <= t and t - h[0] < 6]
        d_im = dummy.frame('hit-right', t - last[-1][0]) if last else dummy.frame('idle', (t // 2) % 4)
        _clip_over(lay, d_im, dx - rpg.AX, top)
        if rank in AURA_RANKS:
            _clip_over(lay, aura(rank, t % FRAMES).image(1), hx - rpg.AX, top)
        h_im = image(att[t]) if t < len(att) else image(idle[(t - len(att)) % len(idle)])
        if ov and t < len(ov):
            h_im.alpha_composite(power.cells_image(ov[t], W, H))
        _clip_over(lay, h_im, hx - rpg.AX, top)
        if shot:
            pr, t0, x0, y0, step, th = shot
            if t0 <= t < th:
                k = t - t0
                s_im = power.shot_image(pr, 0, k, rank)
                cx = x0 + step * k - pr.lead
                _clip_over(lay, s_im, round(cx - s_im.size[0] / 2), round(y0 - s_im.size[1] / 2))
        for (th, imp, (ix, iy), _) in hits:
            k = t - th
            if 0 <= k < imp.frames:
                _clip_over(lay, imp.frame(k), ix - imp.size // 2, iy - imp.size // 2)
            if rank in power.POWER_RANKS and 0 <= k < power.HIT_FRAMES:
                _clip_over(lay, power.hit_frame(rank, k), ix - power.SIZE // 2, iy - power.SIZE // 2)
        for n_, (th, imp, (ix, iy), val) in enumerate(hits):
            k = t - th
            if 0 <= k < 8:
                _number(lay, f'{val:,}', round(dx + 4 + (n_ - (len(hits) - 1) / 2) * 15), top + 6 - n_ % 2 * 4 - k - (1 if k == 0 else 0),
                        ncol, 255 if k < 6 else 140)
        ox = (shake if t % 2 else -shake) if any(t == h[0] for h in hits) else 0
        im.alpha_composite(lay, (max(0, ox), 0)) if ox >= 0 else im.alpha_composite(lay.crop((-ox, 0) + SCENE), (0, 0))
        out_frames.append(im)
    return out_frames


def dummy_assets():
    """sprites/props/training-dummy.png, and concepts/dummy/attacks.gif: the hero attacking the
    dummy with every class weapon (rows), at Wick and at Keeper (columns)."""
    dummy.sheet().save(out('sprites', 'props', 'training-dummy.png'))
    scenes = {(r[0], rk): dummy_scene(r, rk, m, c) for r in DUMMY_ROWS for rk, m, c in DUMMY_RANKS}
    sc, pad, lab, head = 2, 4, 178, 30
    cw, ch = SCENE[0] * sc, SCENE[1] * sc
    shots = []
    for t in range(DUMMY_T):
        im = Image.new('RGBA', (lab + len(DUMMY_RANKS) * (cw + pad) + pad, head + len(DUMMY_ROWS) * (ch + pad) + pad),
                       (34, 38, 34, 255))
        d = ImageDraw.Draw(im)
        for c, (rk, _, _) in enumerate(DUMMY_RANKS):
            d.text((lab + c * (cw + pad) + 8, 7), f'{rk.upper()} rank', font=font(15, True), fill=(240, 236, 220, 255))
        for r, row in enumerate(DUMMY_ROWS):
            y = head + r * (ch + pad)
            d.text((10, y + ch // 2 - 9), row[0], font=font(13, True), fill=(240, 236, 220, 255))
            for c, (rk, _, _) in enumerate(DUMMY_RANKS):
                im.alpha_composite(scenes[(row[0], rk)][t].resize((cw, ch), Image.NEAREST), (lab + c * (cw + pad), y))
        shots.append(im.convert('RGB').convert('P', palette=Image.ADAPTIVE, colors=255))
    shots[0].save(out('concepts', 'dummy', 'attacks.gif'), save_all=True, append_images=shots[1:],
                  duration=DUMMY_MS, loop=0, disposal=2, optimize=False)
    # the dummy's own sheet, enlarged and labelled
    rows = [(act, [dummy.frame(act, i) for i in range(n)]) for act, n in dummy.ACTIONS]
    _label_sheet(out('concepts', 'dummy', 'training-dummy.png'), 'TRAINING DUMMY', rows, 3, bg=(98, 124, 84, 255))


def crew_assets():
    """Companions: a sheet like the hero's (sprites/crew/<name>.png) and one GIF with every action
    (concepts/crew/<name>.gif: rows down, left, right, up; one column per action)."""
    for ch in crew.COMPANIONS:
        name = ch.name.lower()
        img = Image.new('RGBA', (W * COLS, H * 4 * len(ACTIONS)), (0, 0, 0, 0))
        cache = {}
        r = 0
        for act, n, _ in ACTIONS:
            for d in DIRS:
                cache[(act, d)] = crew.frames(ch, act, d)
                for c, cells in enumerate(cache[(act, d)]):
                    img.alpha_composite(image(cells), (c * W, r * H))
                r += 1
        img.save(out('sprites', 'crew', f'{name}.png'))
        grid = [[(lambda i, a=act, d=d, n=n: image(cache[(a, d)][i % n])) for act, n, _ in ACTIONS]
                for d in DIRS]
        _gif(out('concepts', 'crew', f'{name}.gif'), grid, 40, ms=110)


def npc_assets():
    """Townsfolk and creatures: sprites/npc/<name>.png, one block of 4 rows (down, left, right, up)
    per action (idle, walk, talk), and concepts/npc/<name>.gif (rows: directions, columns: actions).
    Old Mother Oak is one direction (idle, talk) on 96 x 80 frames."""
    people = [(ch.name, npc.NPC_ACTIONS, list(DIRS), (W, H), lambda a, d, ch=ch: npc.frames(ch, a, d), image)
              for ch in [p for ps, _ in REGIONS.values() for p in ps]]
    all_beasts = list(beasts.BEASTS) + [b for _, bs in REGIONS.values() for b in bs if b not in beasts.BEASTS]
    creatures = [(b.name, b.actions, b.dirs, b.size, lambda a, d, b=b: beasts.frames(b, a, d),
                  lambda cells, b=b: beasts.image(cells, b.size)) for b in all_beasts]
    for name, actions, dirs, (w, h), fr, img_of in people + creatures:
        acts = [(a[0], a[1]) for a in actions]
        cols = max(n for _, n in acts)
        img = Image.new('RGBA', (w * cols, h * len(dirs) * len(acts)), (0, 0, 0, 0))
        cache, r = {}, 0
        for act, n in acts:
            for d in dirs:
                cache[(act, d)] = [img_of(c) for c in fr(act, d)]
                for c, im in enumerate(cache[(act, d)]):
                    img.alpha_composite(im, (c * w, r * h))
                r += 1
        slug = name.lower().replace(' ', '-')
        img.save(out('sprites', 'npc', f'{slug}.png'))
        grid = [[(lambda i, a=act, d=d, n=n: cache[(a, d)][i % n]) for act, n in acts] for d in dirs]
        _gif(out('concepts', 'npc', f'{slug}.gif'), grid, 40, ms=120, size=(w, h))


REGIONS = {
    'wickhaven': (npc.PEOPLE, [beasts.FLICK_B, beasts.BISCUIT, beasts.SAL_B, beasts.OAK]),
    'mossback': (mossback.PEOPLE, [beasts.TRUFFLE]),
    'saltmere': (saltmere.PEOPLE, saltmere.RIDERS),
    'frostpeak': (frostpeak.PEOPLE, frostpeak.RIDERS),
    'embermines': (embermines.PEOPLE, embermines.RIDERS),
    'sylvanreach': (sylvanreach.PEOPLE, []),
    'aldric': (aldric.PEOPLE, []),
    'cleansed': ([], giants.CREATURES),
}


def npc_lineup():
    """concepts/npc/lineup-<region>.png: everyone in a region facing down, idle frame 1."""
    for region, (people, creatures) in REGIONS.items():
        ims = [image(npc.frames(ch, 'idle', 'down')[0]) for ch in people]
        ims += [beasts.image(beasts.frames(b, 'idle', 'down')[0], b.size) for b in creatures]
        ims = [im.crop((im.getbbox()[0] - 2, 0, im.getbbox()[2] + 2, im.getbbox()[3] + 1)) for im in ims]
        scale, pad = 4, 8
        wd = sum(i.size[0] for i in ims) * scale + pad * (len(ims) + 1)
        ht = max(i.size[1] for i in ims) * scale + 2 * pad
        sheet_im = Image.new('RGBA', (wd, ht), REF_BG)
        x = pad
        for im in ims:
            big = im.resize((im.size[0] * scale, im.size[1] * scale), Image.NEAREST)
            sheet_im.alpha_composite(big, (x, ht - pad - big.size[1]))
            x += big.size[0] + pad
        sheet_im.convert('RGB').save(out('concepts', 'npc', f'lineup-{region}.png'))


if __name__ == '__main__':
    npc_assets()
    npc_lineup()
    crew_assets()
    hero_sheets()
    aura_sheets()
    previews()
    gifs()
    weapon_previews()
    projectile_spawns()
    fx_assets()
    power_sheets()
    rank_power_previews()
    dummy_assets()
    print('done')
