"""The class weapons beyond their sheets (hero_assets.py writes those): where each shot leaves the
weapon, rank power over every attack, and the weapon and rank-power previews. Also the preview
helpers that fly a shot out of the frames (with_shot) and the rank overlays (power_overlays), which
the props builder uses too."""
import json
import math

from PIL import Image

from hero.outfits import RANKS
from hero.figure import HERO_ACTIONS as ACTIONS, DIRS, DIRS8, W, H, frames, image
from hero import figure, armory, power
from hero.aura import FRAMES
from effects import projectiles
from builders.common import COLS, out, on_aura, stances, label_sheet, gif, clip_over


def spawn_points(w):
    """{action: {direction: {frame, x, y, dx, dy, shot}}}: where weapon w's shot leaves, read off
    the effects as the frames are drawn (armory.SPAWN), in sheet-cell pixels."""
    got = {}
    for act, n, _ in ACTIONS:
        for d in DIRS8:
            for i, p in enumerate(figure.poses(act, w)):
                armory.SPAWN.clear()
                figure.render_layers('male/none', 'Wick', d, p)
                if not armory.SPAWN:
                    continue
                s = dict(armory.SPAWN)
                x, y, dx = s['x'], s['y'] - p.hop, s['dx']
                if d in ('left', 'up', 'down-left', 'up-left'):     # those views are mirrored after drawing
                    x, dx = 2 * figure.AX - 1 - x, -dx
                got.setdefault(act, {})[d] = dict(frame=i, x=x, y=y, dx=dx + 0, dy=s['dy'], shot=s['shot'])
    return got


def projectile_spawns():
    """sprites/hero/projectile-spawns.json, for every weapon that shoots."""
    doc = {'about': 'Where each ranged weapon\'s shot leaves the hero: the attack frame (0-based) '
                    'it spawns on, its head (x, y) in the 64 x 56 cell, and the way it flies (dx, dy). '
                    'Place the projectile with its centre `lead` px behind the head (projectiles.json).',
           'weapons': {}}
    for w in armory.WEAPONS.values():
        sp = spawn_points(w)
        if sp:
            doc['weapons'][w.name] = sp
    with open(out('sprites', 'hero', 'projectile-spawns.json'), 'w') as f:
        json.dump(doc, f, indent=1)
    return doc


def with_shot(ims, sp, ms, rank='Wick'):
    """The frames of one action with its shot flying out from the spawn (previews only: in the game
    the projectile is its own sprite), with the rank's trail. sp: spawn_points()[action][direction]."""
    if not sp:
        return ims
    pr = projectiles.BY_NAME[sp['shot']]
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
            clip_over(im, shot, round(cx - shot.size[0] / 2), round(cy - shot.size[1] / 2))
        out_ims.append(im)
    return out_ims


class _NoEffects:
    """Draw the hero with no weapon effects (no arcs, cracks, sparks or flashes)."""
    def __enter__(self):
        self.saved = armory.Weapon.effect, figure._swing_arc
        armory.Weapon.effect = lambda self, L, v, p: None
        figure._swing_arc = lambda c, v, p: None

    def __exit__(self, *a):
        armory.Weapon.effect, figure._swing_arc = self.saved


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
    seqs = {(a, d): effect_seq(w, a, d) for a in POWER_ACTIONS for d in DIRS8}
    return {rk: {k: power.melee_overlay(seq, rk, (slug,) + k, solid) for k, (seq, solid) in seqs.items()}
            for rk in power.POWER_RANKS}


def power_sheets():
    """sprites/hero/power/<weapon>/<rank>.png (the hero grid, attack and run-attack rows) and
    sprites/fx/rank/: every rank's projectile trail and hit, rank-power.json."""
    for name, weapons in stances():
        for w in weapons:
            slug = w.name if w else 'plain-sword'
            for rk, ov in power_overlays(w).items():
                img = Image.new('RGBA', (W * COLS, H * len(DIRS8) * len(ACTIONS)), (0, 0, 0, 0))
                r = 0
                for act, n, _ in ACTIONS:
                    for d in DIRS8:
                        for c, cells in enumerate(ov.get((act, d), [])):
                            img.alpha_composite(power.cells_image(cells, W, H), (c * W, r * H))
                        r += 1
                img.save(out('sprites', 'hero', 'power', slug, f'{rk.lower()}.png'))
    for rk in power.POWER_RANKS:
        power.trail_sheet(rk).save(out('sprites', 'fx', 'rank', f'{rk.lower()}-trail.png'))
        power.hit_sheet(rk).save(out('sprites', 'fx', 'rank', f'{rk.lower()}-hit.png'))
    with open(out('sprites', 'fx', 'rank-power.json'), 'w') as f:
        json.dump(power.catalogue(), f, indent=1)


RANK_SHOWCASE = [('Plain sword', None), ('Great axe', 'great-axe'), ('Twin knives', 'twin-knives'),
                 ('Longbow', 'longbow'), ('Orb staff', 'orb-staff'), ('Arbalest', 'arbalest')]


def rank_power_previews():
    """previews/fx/rank-power.gif: every rank (rows) attacking with a weapon of each stance (facing
    right, on the rank's aura) and a hit; previews/fx/rank-power.png: the key frames, still."""
    weps = [(t, armory.WEAPONS[s] if s else None) for t, s in RANK_SHOWCASE]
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
    imp = projectiles.IMPACTS['arrow-hit']
    for rk in RANKS:
        hits = []
        for i in range(8):
            im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            if i < imp.frames:
                clip_over(im, imp.frame(i), W // 2 - imp.size // 2, 30 - imp.size // 2)
            if rk in power.POWER_RANKS and i < power.HIT_FRAMES:
                clip_over(im, power.hit_frame(rk, i), W // 2 - power.SIZE // 2, 30 - power.SIZE // 2)
            hits.append(im)
        cells[('Hit', rk)] = hits
    cols = [t for t, _ in weps] + ['Hit']
    grid = [[(lambda i, k=(t, rk): cells[k][i % 8]) for t in cols] for rk in RANKS]
    gif(out('previews', 'fx', 'rank-power.gif'), grid, 8, ms=110)
    keyf = {'Plain sword': 4, 'Great axe': 4, 'Twin knives': 2, 'Longbow': 5, 'Orb staff': 5, 'Arbalest': 4, 'Hit': 2}
    rows = [(rk, [cells[(t, rk)][keyf[t]] for t in cols]) for rk in RANKS]
    label_sheet(out('previews', 'fx', 'rank-power.png'),
                 'RANK POWER  (attack facing right; last column: a hit)', rows, 3)


WEAPON_SHOTS = [('idle', 'down', 0), ('idle', 'right', 0), ('idle', 'up', 0), ('attack', 'down', 3),
                ('attack', 'down', 4), ('attack', 'right', 2), ('attack', 'right', 4), ('attack', 'up', 4),
                ('run_attack', 'right', 4)]


def weapon_previews():
    """previews/weapons/lineup.png: every weapon base in his hands (key frames), and one GIF per
    stance (previews/weapons/<stance>.gif: rows down, left, right, up; one column per action)."""
    rows = []
    for name, weapons in stances():
        for w in weapons:
            title = w.title if w else 'Plain sword'
            sp = spawn_points(w) if w else {}
            rows.append((title, [with_shot([image(c) for c in frames('male', 'Wick', a, d, w)],
                                           sp.get(a, {}).get(d), 110)[i] for a, d, i in WEAPON_SHOTS]))
    label_sheet(out('previews', 'weapons', 'lineup.png'), 'WEAPONS  (Wick, male)', rows, 3)
    for name, weapons in stances():
        if name == 'sword':
            continue
        w = weapons[1]
        sp = spawn_points(w)
        cache = {(a, d): with_shot([image(c) for c in frames('male', 'Wick', a, d, w)], sp.get(a, {}).get(d), 110)
                 for a, n, _ in ACTIONS for d in DIRS}
        grid = [[(lambda i, a=a, d=d, n=n: cache[(a, d)][i % n]) for a, n, _ in ACTIONS] for d in DIRS]
        gif(out('previews', 'weapons', f'{name}.gif'), grid, 40, ms=110)


def build():
    projectile_spawns()
    power_sheets()
    weapon_previews()
    rank_power_previews()
