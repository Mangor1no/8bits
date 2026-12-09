"""Light Arts: their effect sheets, the summons, arts.json, and previews of every Art used on the
training dummy."""
import json
import os

from PIL import Image, ImageDraw

from lib.px import font
from hero.figure import W, H, AX, AY, frames, image
from hero import armory
from hero.aura import aura, AURA_RANKS, FRAMES
from effects import arts, moves, projectiles, summons
from effects.projectiles import vec
from cast import beasts
from props import dummy
from builders.common import out, clip_over
from builders.prop_assets import _grass, _number
from builders.weapon_assets import spawn_points

CAST_MS = 90
SUMMON_FPS = {'ballista-turret': 10, 'forge-golem': 8}


def slug(b):
    return b.name.lower().replace(' ', '-')


SUMMONS = {slug(b): b for b in summons.SUMMONS}


# ---------------------------------------------------------------------------
# Sheets and the catalogue
# ---------------------------------------------------------------------------
def summon_sheet(b):
    """One block of rows per action, one row per direction, frames left to right."""
    w, h = b.size
    cols = max(n for _, n in b.actions)
    im = Image.new('RGBA', (w * cols, h * len(b.dirs) * len(b.actions)), (0, 0, 0, 0))
    r = 0
    for act, n in b.actions:
        for d in b.dirs:
            for i, cells in enumerate(beasts.frames(b, act, d)):
                im.alpha_composite(beasts.image(cells, b.size), (i * w, r * h))
            r += 1
    return im


def catalogue():
    eff = {}
    for e in arts.EFFECTS:
        eff[e.name] = {
            'title': e.title, 'sheets': [f'arts/{n}.png' for n in arts.effect_files(e)],
            'frame': list(e.size), 'anchor': list(e.anchor), 'frames': e.frames, 'fps': e.fps,
            'rows': arts.DIRS if e.directional else 1, 'place': e.place,
            'plays': ('with the hero action, frame for frame' if e.place == 'hero' and e.directional and not e.starts
                      else f'from hero frame {e.starts}' if e.place == 'hero' else None),
            'starts': e.starts if e.place == 'hero' else None,
            'segments': e.segments, 'notes': e.notes or None}
    eff['fox-step'] = {
        'title': 'Fox Step streak', 'sheets': ['arts/fox-step.png'], 'frame': [96, 96], 'anchor': [48, 48],
        'frames': 4, 'fps': 12, 'rows': '16 directions from east, clockwise', 'place': 'under-hero',
        'plays': 'looping under him while he dashes', 'segments': None,
        'notes': 'centred on his anchor, drawn under him'}
    summ = {}
    row = 0
    for name, b in SUMMONS.items():
        rows, r = [], 0
        for act, n in b.actions:
            rows.append({'action': act, 'frames': n, 'first_row': r})
            r += len(b.dirs)
        summ[name] = {'title': b.name, 'sheet': f'../summons/{name}.png', 'frame': list(b.size),
                      'anchor': list(b.anchor), 'directions': b.dirs, 'fps': SUMMON_FPS[name], 'actions': rows}
    summ['ballista-turret']['bolt_spawn'] = {d: list(p) for d, p in summons.TURRET_SPAWN.items()}
    return {
        'paths': 'every sheet path is relative to this file (sprites/fx/)',
        'layers': 'an effect with -back and -front sheets wraps round the hero: back under him, front over him',
        'anchor': "the effect cell's anchor goes on the hero's anchor (his feet), or on the spot named by place",
        'hero': {'cast': f'every stance has a cast action (rows 25-28 of the hero sheets), 8 frames at '
                         f'{CAST_MS} ms, released on frame index 4',
                 'attack': 'the weapon\'s own attack, its hit on frame index 4'},
        'arts': {a.name: {'title': a.title, 'from': a.source, 'weapon': a.stance, 'hero_action': a.action,
                          'effects': a.effects, 'projectiles': a.projectiles, 'summon': a.summon,
                          'notes': a.notes or None} for a in arts.ARTS},
        'effects': eff,
        'summons': summ,
        'flow': moves.FLOW,
        'moves': moves.MOVES,
        'hit_tiers': moves.HIT_TIERS,
    }


def sheets():
    for e in arts.EFFECTS:
        b, f = e.sheets()
        if e.place == 'hero':
            b.save(out('sprites', 'fx', 'arts', f'{e.name}-back.png'))
            f.save(out('sprites', 'fx', 'arts', f'{e.name}-front.png'))
        else:
            b.alpha_composite(f)
            b.save(out('sprites', 'fx', 'arts', f'{e.name}.png'))
    arts.fox_step_sheet().save(out('sprites', 'fx', 'arts', 'fox-step.png'))
    for name, b in SUMMONS.items():
        summon_sheet(b).save(out('sprites', 'summons', f'{name}.png'))
    with open(out('sprites', 'fx', 'arts.json'), 'w') as fh:
        json.dump(catalogue(), fh, indent=1)


def page_data():
    """previews/page-data.js: the catalogues the preview page (index.html) reads, as one static
    script, so the page works opened straight from disk with no server."""
    def load(*parts):
        with open(out('sprites', *parts)) as fh:
            return json.load(fh)
    data = {'arts': load('fx', 'arts.json'), 'projectiles': load('fx', 'projectiles.json'),
            'spawns': load('hero', 'projectile-spawns.json')}
    if os.path.exists(out('sprites', 'fx', 'vfx.json')):
        data['vfx'] = load('fx', 'vfx.json')
    if os.path.exists(out('sprites', 'fx', 'craftpix.json')):          # CraftPix effects (build.py craftpix)
        data.setdefault('vfx', {'effects': {}})['effects'].update(load('fx', 'craftpix.json')['effects'])
    if os.path.exists(out('sprites', 'enemies', 'bosses.json')):        # the bosses (build.py bosses)
        data['bosses'] = load('enemies', 'bosses.json')
    with open(out('previews', 'page-data.js'), 'w') as fh:
        fh.write('// Written by art/src/build.py (arts): the catalogues index.html plays from.\n')
        fh.write('window.PAGE_DATA = ' + json.dumps(data, separators=(',', ':')) + ';\n')


# ---------------------------------------------------------------------------
# The showcase: every Art used on the dummy
# ---------------------------------------------------------------------------
SCENE, GROUND, T, MS = (232, 100), 82, 30, 80
RANK = 'Torch'
HX = 52
STANCE_WEAPON = {'knight': 'broadsword', 'heavy': 'great-axe', 'daggers': 'twin-knives', 'bow': 'longbow',
                 'staff': 'orb-staff', 'crossbow': 'arbalest', 'any': None}
CLASSES = [('knight', 'KNIGHT'), ('breaker', 'BREAKER'), ('assassin', 'ASSASSIN'), ('archer', 'ARCHER'),
           ('mage', 'MAGE'), ('artificer', 'ARTIFICER'), ('story', 'STORY ARTS')]
# per Art: gap to the dummy, damage per hit
SHOW = {
    'shield-charge': (64, 'light-hit', 6, 260), 'dawn-shield': (110, None, None, 230),
    'hallowed-ground': (30, None, None, 70), 'wickhaven-stand': (40, 'flare-hit', 21, 520),
    'cleave': (28, 'smash-hit', 4, 380), 'ground-slam': (36, 'smash-hit', 6, 340),
    'whirlwind': (30, None, None, 210), 'avalanche-rift': (70, 'smash-hit', 8, 610),
    'fox-step': (40, 'slash-hit', None, 260), 'rend-flurry': (20, None, None, 90),
    'blood-rush': (24, None, None, 160), 'pack-hunt': (90, 'fox-hit', None, 330),
    'piercing-shot': (120, None, None, 420), 'volley': (120, None, None, 190), 'venom-arrow': (120, None, None, 240),
    'starfall-volley': (110, None, None, 150), 'riptide-lance': (116, None, None, 360),
    'frost-comet': (110, None, None, 520), 'maelstrom': (100, None, None, 90),
    'great-wave': (110, 'riptide-hit', None, 480), 'bellows-bomb': (120, None, None, 400),
    'ballista-turret': (130, None, None, 260), 'clockwork-mines': (110, None, None, 220),
    'forge-golem': (110, None, None, 450), 'flare-slash': (28, 'flare-hit', 4, 350),
    'dawnbreaker-cut': (30, 'flare-hit', 4, 820), 'beacon': (40, None, None, None),
}
LOOPS = {'whirlwind': 2, 'blood-rush': 3, 'hallowed-ground': 3}    # how often a loop plays in the showcase
GROUP = {'knight':'knight', 'heavy': 'breaker', 'daggers': 'assassin', 'bow': 'archer', 'staff': 'mage',
         'crossbow': 'artificer', 'any': 'story'}


class Scene:
    def __init__(self):
        self.draws = {t: [] for t in range(T)}       # t -> [(z, image, x, y)]
        self.hits = []                               # (t, impact or None, (x, y), damage or None)
        self.dummy_x = {}                            # t -> the dummy's x, where it is moved

    def add(self, t, z, im, x, y):
        if 0 <= t < T:
            self.draws[t].append((z, im, round(x), round(y)))

    def hit(self, t, imp, pos, dmg):
        self.hits.append((t, imp, pos, dmg))


def _segments(e, loops=2):
    seg = e.segments or {}
    if not seg:
        return list(range(e.frames))
    seq = list(range(*seg['start'])) if 'start' in seg else []
    if 'loop' in seg:
        seq += list(range(*seg['loop'])) * loops
    if 'end' in seg:
        seq += list(range(*seg['end']))
    return seq


def _effect_at(sc, e, seq, t0, x, y, d=None):
    """Play effect e (frames seq) from t0 with its anchor on (x, y)."""
    for k, i in enumerate(seq):
        b, f = e.layers(d, i)
        sc.add(t0 + k, 1, b, x - e.anchor[0], y - e.anchor[1])
        sc.add(t0 + k, 3, f, x - e.anchor[0], y - e.anchor[1])


def _fly(sc, pr, t0, x, y, deg, target, pierce=None, until=None, arc=0.0):
    """A projectile from head position (x, y) along deg; it hits when its head reaches the target
    box. Returns the hit time (or None)."""
    u = vec(deg)
    step = pr.speed * 16 * MS / 1000
    hit_t = None
    pierce = pr.pierce if pierce is None else pierce
    dist = abs(target[0] - x) if arc else None
    for k in range(T):
        t = t0 + k
        hx_, hy_ = x + u[0] * step * k, y + u[1] * step * k
        if arc:
            f = min(1.0, step * k / max(1, dist))
            hy_ -= 4 * arc * 16 * f * (1 - f)
        if not (-40 < hx_ < SCENE[0] + 40 and -60 < hy_ < SCENE[1] + 40) or (until and t >= until):
            break
        # the hit: the head's path since the last frame passes through the target's body
        px_, py_ = (x + u[0] * step * (k - 1), y + u[1] * step * (k - 1)) if k else (hx_, hy_)
        if arc:
            py_ = hy_
        n = max(1, int(step))
        crossed = any(abs(px_ + (hx_ - px_) * j / n - target[0]) <= 6 and abs(py_ + (hy_ - py_) * j / n - target[1]) <= 14
                      for j in range(n + 1))
        if hit_t is None and crossed:
            hit_t = t
            if not pierce:
                break
        deg_ = pr.fixed_dir if pr.dirs == 1 else deg
        im = pr.frame(deg_ or 0, k % pr.frames)
        cx, cy = hx_ - (vec(deg_ or 0)[0] * pr.lead), hy_ - (vec(deg_ or 0)[1] * pr.lead)
        sc.add(t, 4, im, cx - im.size[0] / 2, cy - im.size[1] / 2)
    return hit_t


def _beast(sc, b, plan, y):
    """plan: [(t, action, frame, x)]."""
    cache = {}
    for t, act, i, x in plan:
        if act not in cache:
            cache[act] = [beasts.image(c, b.size) for c in beasts.frames(b, act, 'right')]
        sc.add(t, 2, cache[act][i % len(cache[act])], x - b.anchor[0], y - b.anchor[1])


def art_scene(a):
    gap, imp, hit_t, dmg = SHOW[a.name]
    sc = Scene()
    dx = HX + gap
    top = GROUND - AY
    w = armory.WEAPONS[STANCE_WEAPON[a.stance]] if STANCE_WEAPON[a.stance] else None
    act = frames('male', RANK, a.action, 'right', w)
    idle = frames('male', RANK, 'idle', 'right', w)
    seq = [(act, t) for t in range(len(act))]
    hero_x, hero_y = {}, {}
    if a.name == 'rend-flurry':
        seq = seq + seq
    if a.name == 'wickhaven-stand':                      # a leap over the cast, the pull as he lands
        seq = seq[:5] + [seq[4]] * 12 + seq[5:]
        hero_y.update({1: -6, 2: -13, 3: -9})
        for t in range(T):
            sc.dummy_x[t] = dx + 26 * (1 - min(1.0, max(0.0, (t - 4) / 3)))
    if a.name == 'whirlwind':                            # wind up, spin on the swing frame, finish
        turn = {d: frames('male', RANK, 'attack', d, w) for d in ('right', 'down', 'left', 'up')}
        spin = [turn[('right', 'down', 'left', 'up')[k % 4]] for k in range(12)]
        seq = seq[:4] + [(fr, 4) for fr in spin] + seq[5:]
        for k in range(3):
            sc.hit(6 + k * 4, projectiles.IMPACTS['smash-hit'], (dx - 4, top + 28), dmg)
    if a.name == 'blood-rush':                           # the cast, then three attacks at double speed
        atk = frames('male', RANK, 'attack', 'right', w)
        seq = seq + [(atk, k) for _ in range(3) for k in (0, 2, 4, 6)]
        for k in range(3):
            sc.hit(10 + k * 4, projectiles.IMPACTS['slash-hit'], (dx - 4, top + 28), dmg)
    hero = [(image(fr[i])) for fr, i in seq]
    hero += [image(idle[k % len(idle)]) for k in range(T - len(hero))]
    if a.name == 'shield-charge':                        # he rams the dummy
        for t in range(T):
            hero_x[t] = HX + min(1.0, max(0.0, (t - 1) / 5)) * (gap - 16)
        e = arts.BY_NAME['shield-charge']
        for t in range(e.frames):
            b, f = e.layers('right', t)
            sc.add(t, 1, b, hero_x[t] - e.anchor[0], GROUND - e.anchor[1])
            sc.add(t, 3, f, hero_x[t] - e.anchor[0], GROUND - e.anchor[1])
    if a.name == 'fox-step':                             # he dashes past the dummy
        for t in range(T):
            f = min(1.0, max(0.0, (t - 1) / 6))
            hero_x[t] = HX + f * (gap + 34)
            if 1 <= t <= 7:
                sc.add(t, 0, arts.fox_step_frame(0, t % 4), hero_x[t] - 48, GROUND - 48)
        sc.hit(4, projectiles.IMPACTS[imp], (dx - 2, top + 28), dmg)
    for t in range(T):
        x = hero_x.get(t, HX)
        if AURA_RANKS and RANK in AURA_RANKS:
            sc.add(t, 0, aura(RANK, t % FRAMES).image(1), x - AX, top)
        sc.add(t, 2, hero[t], x - AX, top + hero_y.get(t, 0))
    # effects on the hero
    for name in a.effects:
        if name not in arts.BY_NAME:
            continue
        e = arts.BY_NAME[name]
        if name == 'shield-charge':
            continue                                     # drawn with him as he slides (above)
        if e.place == 'hero' and e.directional:
            _effect_at(sc, e, list(range(e.frames)), e.starts, HX, GROUND, 'right')
        elif e.place == 'hero':
            _effect_at(sc, e, _segments(e, LOOPS.get(name, 2)), 4, HX, GROUND)
    if hit_t is not None:
        sc.hit(hit_t, projectiles.IMPACTS[imp] if imp else None, (dx - 4, top + 28), dmg)
    if a.name == 'hallowed-ground':                      # it burns the dummy every 0.5 s
        for t in range(9, T - 4, 6):
            sc.hit(t, projectiles.IMPACTS['light-hit'], (dx - 2, top + 26), dmg)
    if a.name == 'maelstrom':                            # the whirlpool on the dummy, grinding
        e = arts.BY_NAME['maelstrom']
        _effect_at(sc, e, _segments(e, 3), 4, dx, GROUND)
        for t in range(8, T - 2, 5):
            sc.hit(t, projectiles.IMPACTS['riptide-hit'], (dx, top + 32), dmg)
    if a.name == 'dawn-shield':                          # thrown from his shield arm, back to him
        pr = projectiles.BY_NAME['dawn-shield']
        y0 = top + 26
        th = _fly(sc, pr, 4, HX + 8, y0, 0, (dx, y0))
        if th is not None:
            sc.hit(th, projectiles.IMPACTS['light-hit'], (dx - 4, y0), dmg)
            _fly(sc, pr, th + 1, dx - 6, y0, 180, (HX + 2, y0))
    if a.name == 'rend-flurry':
        e = arts.BY_NAME['rend-flurry']
        for k in range(e.frames):
            b, f = e.layers(None, k)
            sc.add(4 + k, 3, f, dx - 24, top + 28 - 24)
        for k in range(6):
            sc.hit(4 + k * 2, None, (dx, top + 28), dmg)
    # shots
    sp = spawn_points(w)['attack']['right'] if w and w.stance in (armory.BOW, armory.XBOW, armory.STAFF) else None
    if a.name in ('piercing-shot', 'venom-arrow', 'bellows-bomb', 'volley', 'riptide-lance'):
        pr = projectiles.BY_NAME[a.projectiles[0]]
        x0, y0 = HX - AX + sp['x'], top + sp['y']         # from the weapon, like his shots
        angles = [-30, -15, 0, 15, 30] if a.name == 'volley' else [0]
        for deg in angles:
            th = _fly(sc, pr, sp['frame'], x0, y0, deg, (dx, y0), arc=pr.arc)
            if th is not None:
                sc.hit(th, projectiles.IMPACTS[pr.impact], (dx - 4, y0), dmg)
                if a.name == 'riptide-lance':            # it leaps on from the hit to the next enemy
                    _fly(sc, pr, th + 1, dx + 4, y0, -35, (SCENE[0] + 200, -200))
                if a.name == 'venom-arrow':              # the cloud opens under the target
                    cloud = arts.BY_NAME['venom-cloud']
                    _effect_at(sc, cloud, _segments(cloud, 2), th, dx, GROUND)
    if a.name == 'frost-comet':                          # out of the sky onto the dummy, then it shatters
        pr = projectiles.BY_NAME['frost-comet']
        u = vec(pr.fixed_dir)
        land = (dx, GROUND - 2)
        fall = 150
        th = _fly(sc, pr, 5, land[0] - u[0] * fall, land[1] - u[1] * fall, pr.fixed_dir, land)
        if th is not None:
            mark = arts.BY_NAME['comet-mark']
            steps = th - 5
            _effect_at(sc, mark, [min(7, k * 8 // max(1, steps)) for k in range(steps)], 5, dx, GROUND)
            sc.hit(th, projectiles.IMPACTS['comet-burst'], (dx, GROUND - 10), dmg)
    if a.name == 'pack-hunt':
        pr = projectiles.BY_NAME['spirit-fox']
        for k in range(3):
            th = _fly(sc, pr, 4 + k * 2, HX - 20, GROUND - 8 - (k - 1) * 3, 0, (dx, GROUND - 8 - (k - 1) * 3))
            if th is not None:
                sc.hit(th, projectiles.IMPACTS['fox-hit'], (dx, top + 30 - (k - 1) * 3), dmg)
    if a.name == 'starfall-volley':
        _effect_at(sc, arts.BY_NAME['starfall-zone'], list(range(6)) * 4, 4, dx, GROUND)
        pr = projectiles.BY_NAME['starfall-arrow']
        for k, ox in enumerate((-8, 6, -2, 9, -6)):
            tgt = (dx + ox, GROUND - 6 - (k % 2) * 4)
            th = _fly(sc, pr, 6 + k * 3, tgt[0], -10, 90, tgt, pierce=False)
            if th is not None:
                sc.hit(th, projectiles.IMPACTS['starfall-hit'], tgt, dmg)
    if a.name == 'great-wave':
        e = arts.BY_NAME['great-wave']
        for t0 in (4, 10):
            for k in range(T - t0):
                cx = HX + 28 + 12 * k                    # it rises just in front of him
                if cx > SCENE[0] + 90:
                    break
                b, f = e.layers('right', k if k < 6 else 6 + (k - 6) % 6)   # it rises, then rolls
                sc.add(t0 + k, 3, f, cx - e.anchor[0], GROUND - e.anchor[1])
                if abs(cx - dx) < 6:
                    sc.hit(t0 + k, projectiles.IMPACTS[imp], (dx, top + 30), dmg)
    if a.name == 'flare-slash':
        pass                                            # the melee shape (the bow and staff shapes are projectiles)
    # summons
    if a.summon == 'ballista-turret':
        b = SUMMONS['ballista-turret']
        tx = HX + 26
        plan = [(t, 'build', t - 4, tx) for t in range(4, 10)]
        fires = (12, 21)
        for t in range(10, T):
            f = [t - f0 for f0 in fires if 0 <= t - f0 < 4]
            plan.append((t, 'fire', f[0], tx) if f else (t, 'idle', t % 4, tx))
        _beast(sc, b, plan, GROUND)
        pr = projectiles.BY_NAME['ballista-bolt']
        sx, sy = summons.TURRET_SPAWN['right']
        for f0 in fires:
            th = _fly(sc, pr, f0, tx - summons.TAX + sx, GROUND - summons.TAY + sy, 0, (dx, GROUND - summons.TAY + sy))
            if th is not None:
                sc.hit(th, projectiles.IMPACTS[pr.impact], (dx, GROUND - summons.TAY + sy), dmg)
    if a.name == 'clockwork-mines':                      # tossed in a spread; the two by the dummy go off
        pr = projectiles.BY_NAME['clockwork-mine']
        e = arts.BY_NAME['mine-armed']
        for m, (ox, oy, boom) in enumerate(((-24, -4, None), (-2, 2, 4), (14, -5, 7), (-12, 7, None), (24, 5, None))):
            t0, n = 4 + m // 2, 6
            x0, y0, x1, y1 = HX + 6, GROUND - 32, dx + ox, GROUND + oy
            for k in range(n):
                f = (k + 1) / n
                im = pr.frame(0, k % pr.frames)
                x, y = x0 + (x1 - x0) * f, y0 + (y1 - 4 - y0) * f - 40 * f * (1 - f)
                sc.add(t0 + k, 4, im, x - im.size[0] / 2, y - im.size[1] / 2)
            land = t0 + n
            end = land + boom if boom else T
            seq = [k if k < 4 else 4 + (k - 4) % 4 for k in range(end - land)]
            _effect_at(sc, e, seq, land, x1, y1)
            if boom:
                sc.hit(end, projectiles.IMPACTS['mine-blast'], (x1, y1 - 6), dmg)
    if a.summon == 'forge-golem':
        b = SUMMONS['forge-golem']
        x = HX + 22
        plan = [(t, 'rise', t - 4, x) for t in range(4, 10)]
        stop = dx - 30
        for t in range(10, T):
            if x < stop and t < 17:
                x = min(stop, x + 5)
                plan.append((t, 'walk', t, x))
            else:
                plan.append((t, 'smash', t - 17, x) if 17 <= t < 23 else (t, 'idle', t, x))
        _beast(sc, b, plan, GROUND)
        sc.hit(19, projectiles.IMPACTS['smash-hit'], (dx - 4, top + 34), dmg)
    return sc, dx, top


def render_scene(a):
    sc, dx, top = art_scene(a)
    hits = sorted(sc.hits, key=lambda h: h[0])
    out_frames = []
    for t in range(T):
        im = _grass(*SCENE)
        lay = Image.new('RGBA', SCENE, (0, 0, 0, 0))
        last = [h for h in hits if h[0] <= t and t - h[0] < 6]
        d_im = dummy.frame('hit-right', t - last[-1][0]) if last else dummy.frame('idle', (t // 2) % 4)
        dxt = round(sc.dummy_x.get(t, dx))
        draws = sorted(sc.draws[t] + [(2.5 if a.name == 'fox-step' else 1.5, d_im, dxt - AX, top)], key=lambda d: d[0])
        for z, sim, x, y in draws:
            clip_over(lay, sim, x, y)
        for (th, imp, (ix, iy), _) in hits:
            k = t - th
            if imp is not None and 0 <= k < imp.frames:
                clip_over(lay, imp.frame(k), ix - imp.size // 2, iy - imp.size // 2)
        recent = [h for h in hits if h[3] is not None and 0 <= t - h[0] < 8]
        for n_, (th, _, _, val) in enumerate(recent):
            k = t - th
            _number(lay, f'{val:,}', round(dx + 4 + (n_ - (len(recent) - 1) / 2) * 15),
                    top + 4 - n_ % 2 * 4 - k, '#FFFFFF', 255 if k < 6 else 140)
        im.alpha_composite(lay)
        out_frames.append(im)
    return out_frames


def showcase():
    """previews/arts/<class>.gif: each class's Arts (and the Story Arts) used on the dummy."""
    sc_, pad, lab, head = 2, 4, 200, 30
    cw, ch = SCENE[0] * sc_, SCENE[1] * sc_
    for group, title in CLASSES:
        rows = [a for a in arts.ARTS if GROUP[a.stance] == group]
        scenes = {a.name: render_scene(a) for a in rows}
        shots = []
        for t in range(T):
            im = Image.new('RGBA', (lab + cw + pad * 2, head + len(rows) * (ch + pad) + pad), (34, 38, 34, 255))
            d = ImageDraw.Draw(im)
            d.text((10, 7), f'{title}  -  Light Arts at {RANK} rank', font=font(15, True), fill=(240, 236, 220, 255))
            for r, a in enumerate(rows):
                y = head + r * (ch + pad)
                d.text((10, y + ch // 2 - 18), a.title, font=font(14, True), fill=(240, 236, 220, 255))
                d.text((10, y + ch // 2 + 2), a.source, font=font(11), fill=(200, 196, 180, 255))
                im.alpha_composite(scenes[a.name][t].resize((cw, ch), Image.NEAREST), (lab, y))
            shots.append(im.convert('RGB').convert('P', palette=Image.ADAPTIVE, colors=255))
        shots[0].save(out('previews', 'arts', f'{group}.gif'), save_all=True, append_images=shots[1:],
                      duration=MS, loop=0, disposal=2, optimize=False)


# ---------------------------------------------------------------------------
# Reference sheets
# ---------------------------------------------------------------------------
def _strip(path, title, rows, scale, bg=(98, 124, 84, 255)):
    """rows: [(label, sub, [images])], any sizes: each row as tall as its tallest frame."""
    lab, pad = 210, 4
    width = lab + max(sum(im.size[0] * scale + pad for im in ims) for _, _, ims in rows) + pad
    height = 56 + sum(max(im.size[1] for im in ims) * scale + pad for _, _, ims in rows)
    sheet = Image.new('RGBA', (width, height), (226, 230, 222, 255))
    d = ImageDraw.Draw(sheet)
    d.rounded_rectangle((0, 8, d.textlength(title, font=font(18, True)) + 36, 46), radius=18, fill=(0, 0, 0, 255))
    d.text((18, 15), title, font=font(18, True), fill=(255, 255, 255, 255))
    y = 56
    for label, sub, ims in rows:
        h = max(im.size[1] for im in ims) * scale
        d.text((10, y + h // 2 - 16), label, font=font(14, True), fill=(30, 30, 36, 255))
        d.text((10, y + h // 2 + 2), sub, font=font(11), fill=(80, 80, 90, 255))
        x = lab
        for im in ims:
            cell = Image.new('RGBA', im.size, bg)
            cell.alpha_composite(im)
            sheet.alpha_composite(cell.resize((im.size[0] * scale, im.size[1] * scale), Image.NEAREST), (x, y))
            x += im.size[0] * scale + pad
        y += h + pad
    sheet.convert('RGB').save(path)


def _with_hero(e, d, i, hero, crop=None):
    b, f = e.layers(d, i)
    cell = Image.new('RGBA', e.size, (0, 0, 0, 0))
    cell.alpha_composite(b)
    if hero is not None:
        cell.alpha_composite(hero, (e.anchor[0] - AX, e.anchor[1] - AY))
    cell.alpha_composite(f)
    if crop:
        cw, ch = crop
        ax, ay = e.anchor
        cell = cell.crop((ax - cw // 2, ay - ch + 30, ax + cw // 2, ay + 30))
    return cell


def reference():
    """previews/arts/effects.png (every effect, over the hero where it wraps him) and
    previews/arts/summons.png."""
    rows = []
    owner = {n: a for a in arts.ARTS for n in a.effects}
    for e in arts.EFFECTS:
        a = owner.get(e.name)
        w = armory.WEAPONS[STANCE_WEAPON[a.stance]] if a and STANCE_WEAPON[a.stance] else None
        for d in (['down', 'right', 'up'] if e.directional else [None]):
            if e.place == 'hero':
                act = frames('male', RANK, a.action, d or 'down', w)
                ims = []
                for i in range(e.frames):
                    k = i if e.directional and not e.starts else min(len(act) - 1, i + e.starts)
                    ims.append(_with_hero(e, d, i, image(act[k]), (128, 112) if e.size == arts.SWING else None))
            elif e.place == 'moving':
                ims = [_with_hero(e, d, i, None) for i in range(e.frames)]
            else:
                ims = [_with_hero(e, d, i, None) for i in range(e.frames)]
            rows.append((e.title + (f' ({d})' if d else ''), a.source if a else '', ims))
        if e.name == 'great-wave':
            pass
    rows.append(('Fox Step streak', 'Assassin I (8 of 16 directions)',
                 [arts.fox_step_frame(deg, 0) for deg in range(0, 360, 45)]))
    _strip(out('previews', 'arts', 'effects.png'), 'LIGHT ARTS: every effect (left = right mirrored)', rows, 2)
    rows = []
    for name, b in SUMMONS.items():
        for act, n in b.actions:
            for d in b.dirs:
                if d == 'left':
                    continue
                rows.append((f'{b.name}: {act}', d, [beasts.image(c, b.size) for c in beasts.frames(b, act, d)]))
    _strip(out('previews', 'arts', 'summons.png'), 'LIGHT ARTS: what they summon', rows, 3)


def build():
    sheets()
    page_data()
    reference()
    showcase()
