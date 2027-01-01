"""The hand-drawn sprites: every Pixelorama project in art/handdrawn/ (*.pxo), read as Pixelorama saved it
(lib/rig.posed_frames: each frame's Pose Layer when Skeletor posed it, else its visible layers composited).

A project's animation tags are "<action> <view>", the views being down, up and side (facing right), and the two
diagonals facing right where they are drawn (down-side, up-side; without them the diagonals use the side view). The left
ones are mirrored, or drawn too (side-left, down-side-left, up-side-left), for one who isn't alike on both sides. A
creature whose layers change order from view to view has a project per view: <name>.pxo, <name>-<view>.pxo. A
boss (gloomhound) is handed to boss_assets.py, which packs it with the others (boss_frames). For a
project named after a shadow (a kind in sprites/enemies/shadows.json) this writes the game sheet
sprites/enemies/<kind>.png and the kind's entry: one block of 8 rows per action (idle, run, attack, hurt,
death) in the game's direction order, the diagonals using the side view, the left ones mirrored. The baked
deaths (dissolve, knockdown) are kept; `scripts/art reprocess` re-bakes them from the new sheet.
Previews go to previews/handdrawn/<name>.png and .gif.
"""
import glob
import json
import os

from PIL import Image, ImageDraw

from builders import windows
from builders.common import ROOT, out
from lib.px import font
from lib import rig

Z = 4
GROUND = (96, 118, 84, 255)
INK = (243, 237, 224, 255)
ORDER = ['idle', 'walk', 'run', 'attack_windup', 'attack', 'howl_windup', 'howl', 'lash_windup', 'lash', 'slam_windup', 'slam',
         'weep_windup', 'weep', 'cleave_windup', 'cleave', 'chop_windup', 'chop', 'whirl_windup', 'whirl', 'rush_windup', 'rush', 'bash_windup', 'bash', 'gore_windup', 'gore',
         'stampede_windup', 'stampede', 'quills_windup', 'quills', 'wallow_windup', 'wallow', 'slash_windup', 'slash', 'back', 'blink_windup', 'blink',
         'guard', 'reflect_windup', 'reflect', 'lunge_windup', 'lunge', 'pat_windup', 'pat', 'puppet_windup', 'puppet', 'reach_windup', 'reach',
         'hide', 'boo', 'toy_windup', 'toy', 'blow_windup', 'blow', 'dig', 'skid', 'throw_windup', 'throw', 'call_windup', 'call', 'sing_windup', 'sing', 'beat', 'slap_windup', 'slap',
         'shovel_windup', 'shovel', 'backhand', 'pound_windup', 'pound', 'curl', 'roar', 'nap', 'wake',
         'dry', 'snap_windup', 'snap', 'shake_windup', 'shake', 'rise', 'gulp', 'chew', 'spit', 'burst', 'husk',
         'salute', 'trace', 'cut_windup', 'cut', 'back_windup', 'fall_windup', 'fall', 'dark_windup', 'dark', 'dawn_windup', 'dawn', 'reel', 'open', 'tap', 'fell', 'looks',
         'sting_windup', 'sting', 'snip_windup', 'snip', 'clap_windup', 'clap', 'slip', 'tumble', 'right', 'stuck', 'lens_windup', 'lens', 'spent', 'funnel',
         'klang_windup', 'klang', 'forge', 'draw', 'lift', 'hurl', 'breathe', 'choke', 'bonk', 'stub', 'pop', 'haul',
         'point_windup', 'point', 'points', 'charge_windup', 'charge', 'raise_windup', 'raise', 'topple', 'dazed', 'again',
         'embrace_windup', 'embrace', 'empty', 'fade', 'dash', 'burnt',
         'side', 'cast_windup', 'cast', 'heave', 'shut_windup', 'shut', 'plant_windup', 'plant', 'jolt', 'bare', 'mend',
         'glide', 'bid_windup', 'bid', 'write', 'read_windup', 'read', 'melt', 'pool', 'turn_windup', 'turn', 'clap_windup', 'clap',
         'shrug_windup', 'shrug', 'stab_windup', 'stab', 'kneel', 'split', 'bare_idle', 'bare_walk', 'bare_shrug_windup', 'bare_shrug', 'bare_cut_windup', 'bare_cut', 'bare_stab_windup', 'bare_stab', 'bare_reel', 'bare_kneel', 'lift_windup',
         'okay', 'second', 'other', 'toss', 'go', 'trip', 'hide', 'leave', 'reel', 'mid_idle', 'mid_walk', 'mid_okay', 'mid_second', 'mid_other', 'mid_toss', 'mid_go', 'mid_trip', 'mid_hide', 'mid_leave', 'mid_reel', 'grow', 'swell',
         'start', 'cross_l', 'cross_r', 'stop', 'sow_windup', 'sow', 'sow_back', 'tower_windup', 'tower', 'totter', 'build', 'full', 'mid_shrink', 'small_shrink', 'small_idle', 'small_walk', 'small_offer', 'lamp_windup', 'lamp', 'dive', 'leap', 'thrust_windup', 'thrust', 'sweep_windup', 'sweep', 'stamp_windup', 'stamp', 'halt', 'free', 'breath', 'word', 'broken', 'level', 'blast', 'hand_up', 'hand_down', 'night_up', 'night_down', 'last', 'shatter', 'ask', 'daze', 'no_windup', 'no', 'staff_windup', 'staff', 'rise', 'decree', 'dwarf_idle', 'dwarf_dig', 'dwarf_out', 'orc_idle', 'orc_horns', 'orc_charge', 'queen_idle', 'queen_tide',
         'chief_idle', 'chief_leap', 'chief_howl', 'elf_idle', 'elf_still', 'elf_stamp', 'swing', 'pour_windup', 'pour', 'hold', 'offer', 'offered', 'refused', 'form', 'crumble', 'e_walk', 'punch_windup', 'punch', 'catch', 'lights_windup', 'lights', 'home', 'tear', 'break',
         'b_idle', 'b_walk', 'b_run', 'b_cut_windup', 'b_cut', 'b_back_windup', 'b_back', 'b_fall_windup', 'b_fall', 'b_dawn_windup', 'b_dawn', 'b_reel', 'net_windup', 'net', 'sheath', 'bring', 'hurt', 'death']
DIR8 = ['right', 'down-right', 'down', 'down-left', 'left', 'up-left', 'up', 'up-right']
VIEWS = ['down', 'down-side', 'side', 'up-side', 'up', 'up-side-left', 'side-left', 'down-side-left']
GROUND_ROW = {'thornmother': 107, 'sentinel': 112, 'mirror-knight': 112, 'pip': 108, 'caravan': 120, 'siren': 130, 'bog-wyrm': 104, 'avalanche-troll': 112, 'ice-warden': 126, 'black-knight': 144, 'sandshade-scorpion': 122, 'cinder-golem': 128, 'magma-drake': 140, 'echo': 136, 'vanguard': 140, 'despair': 94, 'thornwall': 120, 'codex': 124, 'keeper-21': 150, 'lios-doubt': 114, 'colossus': 176, 'herald': 156, 'hollow-vanguard': 126, 'shadow-lio': 134, 'hollow-keeper': 168}      # the row under the middle of one that stands on roots spread all round it, or wide, or sits on a rock, or in a hole
VIEW_OF = {'right': ('side', False), 'down-right': ('down-side', False), 'down': ('down', False),
           'down-left': ('down-side', True), 'left': ('side', True), 'up-left': ('up-side', True), 'up': ('up', False),
           'up-right': ('up-side', False)}


def view_of(d8, by):
    """(the view that shows direction d8, whether it is mirrored), out of the views drawn."""
    v, flip = VIEW_OF[d8]
    if flip and f'{v}-left' in by:
        return f'{v}-left', False
    return (v if v in by else 'side'), flip


def actions(*paths):
    """{action: {view: [(frame, ms)]}} from the projects' "<action> <view>" tags."""
    res = {}
    for path in paths:
        frames, tags = rig.posed_frames(path)
        for name, a, b in tags:
            act, _, view = name.partition(' ')
            res.setdefault(act, {})[view or 'side'] = frames[a:b + 1]
    return res


def projects():
    """{creature: [its projects]}: <name>.pxo with any <name>-<view>.pxo."""
    res = {}
    for path in sorted(glob.glob(os.path.join(ROOT, 'handdrawn', '*.pxo')), key=len):
        name = os.path.splitext(os.path.basename(path))[0]
        base = next((n for n in res if name in [f'{n}-{v}' for v in VIEWS]), name)
        res.setdefault(base, []).append(path)
    return res


def boss_frames(boss):
    """A hand-drawn boss for boss_assets.frames_of, or None: ({anim: {direction: [images]}}, (W, H, the feet's x, the
    ground's row + 1), [(anim, frames, ms)])."""
    paths = projects().get(boss)
    if not paths:
        return None
    acts = actions(*paths)
    fr = {}
    for a, by in acts.items():
        fr[a] = {}
        for d8 in DIR8:
            v, flip = view_of(d8, by)
            fr[a][d8] = [windows.cut(boss, f.transpose(Image.FLIP_LEFT_RIGHT) if flip else f) for f, _ in by[v]]
    w, h = fr['idle']['right'][0].size
    ground = GROUND_ROW.get(boss) or fr['idle']['right'][0].getbbox()[3]
    return fr, (w, h, w // 2, ground), [(a, len(by['side']), by['side'][0][1]) for a, by in acts.items()]


def _on(im, bg=GROUND):
    c = Image.new('RGBA', im.size, bg)
    c.alpha_composite(im)
    return c


def preview(name, acts):
    if name in windows.KINDS:                                      # with the sky in them
        acts = {a: {v: [(windows.shown(name, windows.cut(name, f)), ms) for f, ms in fs] for v, fs in by.items()} for a, by in acts.items()}
    order = [a for a in ORDER if a in acts]
    views = VIEWS
    w, h = next(iter(acts[order[0]].values()))[0][0].size
    cols = max(len(fs) for by in acts.values() for fs in by.values())
    pad, label, z = 4, 70, Z if w < 100 else 2                     # a boss at half the zoom: it has hundreds of drawings
    rows = [(a, v) for a in order for v in views if v in acts[a]]
    sheet = Image.new('RGBA', (label + cols * (w + pad) * z, len(rows) * (h + pad) * z), (28, 23, 34, 255))
    d = ImageDraw.Draw(sheet)
    for r, (a, v) in enumerate(rows):
        y = r * (h + pad) * z
        d.text((6, y + 6), f'{a}\n{v}', fill=INK, font=font(12))
        for i, (f, _) in enumerate(acts[a][v]):
            sheet.paste(_on(f).resize((w * z, h * z), Image.NEAREST), (label + i * (w + pad) * z, y))
    sheet.save(out('previews', 'handdrawn', f'{name}.png'))
    # the GIF: each action in turn, in every direction, at the biggest whole zoom that still fits a screen
    hero = Image.open(os.path.join(ROOT, 'sprites', 'hero', 'full', 'male-keeper.png')).convert('RGBA')
    hero = hero.crop((0, 0, 64, 56))
    hero = hero.crop(hero.getbbox())
    ground = max(f.getbbox()[3] for by in acts.values() for fs in by.values() for f, _ in fs if f.getbbox())
    drawn = {v for by in acts.values() for v in by}
    round_ = ('down', 'down-right', 'right', 'up-right', 'up', 'up-left', 'left', 'down-left')
    dirs = [d for d in round_ if VIEW_OF[d][0] in drawn]
    per, top = min(4, len(dirs)), min(f.getbbox()[1] for by in acts.values() for fs in by.values() for f, _ in fs) - 4
    top, line = max(0, top), min(h, ground + 6)                    # rows of four directions, the empty sky cut off
    rh = line - top
    wide = {}                                                      # each direction no wider than what is drawn in it
    for d8 in dirs:
        v, flip = view_of(d8, drawn)
        boxes = [f.getbbox() for by in acts.values() for f, _ in by.get(v, []) if f.getbbox()]
        a, b = min(q[0] for q in boxes), max(q[2] for q in boxes)
        wide[d8] = (w - b, w - a) if flip else (a, b)
    col_w = [max(wide[d][1] - wide[d][0] for d in dirs[k::per]) for k in range(per)]
    W, H = hero.width + sum(c + 4 for c in col_w) + 8, rh * -(-len(dirs) // per) + 10
    zoom = max(2, min(Z, 1500 // W))
    gif, times = [], []
    for act in order:
        if act.endswith('_windup'):
            continue                                              # played with its strike, as the game does
        for a in [a for a in (f'{act}_windup', act) if a in acts] * (1 if act == 'death' else 4 if act == 'run' else 2):
            for i in range(max(len(fs) for fs in acts[a].values())):
                c = Image.new('RGBA', (W, H), GROUND)
                c.alpha_composite(hero, (2, max(0, ground - top - hero.height)))
                for k, d8 in enumerate(dirs):
                    a0, a1 = wide[d8]
                    x = hero.width + 6 + sum(c + 4 for c in col_w[:k % per]) + (col_w[k % per] - a1 + a0) // 2
                    v, flip = view_of(d8, acts[a])
                    fs = acts[a].get(v)
                    if fs:
                        f = fs[min(i, len(fs) - 1)][0]
                        f = f.transpose(Image.FLIP_LEFT_RIGHT) if flip else f
                        c.alpha_composite(f.crop((a0, top, a1, line)), (x, (k // per) * rh))
                ImageDraw.Draw(c).text((2, H - 10), a.replace('_', ' '), fill=INK, font=font(8))
                gif.append(c.resize((W * zoom, H * zoom), Image.NEAREST).convert('P', palette=Image.ADAPTIVE))
                times.append(next(iter(acts[a].values()))[0][1])
    gif[0].save(out('previews', 'handdrawn', f'{name}.gif'), save_all=True, append_images=gif[1:],
                duration=times, loop=0, disposal=2)


def export_shadow(kind, acts):
    """The game sheet and shadows.json entry for a shadow kind."""
    order = [a for a in ORDER if a in acts]
    cell = next(iter(acts[order[0]].values()))[0][0].width
    width = max(len(fs) for by in acts.values() for fs in by.values())
    sheet = Image.new('RGBA', (width * cell, cell * 8 * len(order)))
    table = {}
    for a_i, a in enumerate(order):
        fs0 = acts[a].get('side') or next(iter(acts[a].values()))
        table[a] = [a_i * 8, len(fs0), fs0[0][1]]
        for d_i, d8 in enumerate(DIR8):
            v, flip = view_of(d8, acts[a])
            fs = acts[a].get(v) or fs0
            for f_i, (f, _) in enumerate(fs):
                sheet.alpha_composite(f.transpose(Image.FLIP_LEFT_RIGHT) if flip else f,
                                      (f_i * cell, (a_i * 8 + d_i) * cell))
    sheet.save(out('sprites', 'enemies', f'{kind}.png'))
    path = os.path.join(ROOT, 'sprites', 'enemies', 'shadows.json')
    data = json.load(open(path))
    old = data.get(kind, {})
    rest = (acts.get('idle') or acts[order[0]])        # the feet at rest, seen from the side (a lunge moves
    rest = rest.get('side') or next(iter(rest.values()))  # them; the back view's tail hangs below them)
    ground = max(f.getbbox()[3] for f, _ in rest if f.getbbox())
    entry = {'sheet': f'enemies/{kind}.png', 'cell': cell, 'anchor': [cell // 2, ground - 1], 'dirs': DIR8,
             'anims': table}
    for a, spec in old.get('anims', {}).items():        # the baked deaths live on their own sheets
        if len(spec) > 3:
            entry['anims'][a] = spec
    data[kind] = entry
    json.dump(data, open(path, 'w'), indent=1)


def build():
    kinds = json.load(open(os.path.join(ROOT, 'sprites', 'enemies', 'shadows.json')))
    for name, paths in projects().items():
        acts = actions(*paths)
        preview(name, acts)
        ours = name in kinds and 'fight' not in kinds[name]          # (whoever has his own way of fighting is drawn in handdrawn/shades, beasts or meadow)
        if ours:
            export_shadow(name, acts)
        print('  handdrawn', name, '(in the game)' if ours else '(preview only)')
