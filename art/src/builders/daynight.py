"""Day and night by palette rows (skill pixel-lighting): every colour gets its own colour for each time of day,
so nothing greys out and lit windows can glow. The shifts are in OKLab; night is the skill's tested formula
(L' = 0.13 + 0.47 L, a' = 0.5 a - 0.018, b' = 0.45 b - 0.08), the blue hour sits between dusk and night so
orange never muds into navy, and window glass is picked by hand: dark by day, lamplit from dusk to dawn.

  sprites/overworld/mae-house-ground-<time>.png, mae-house-props-<time>.png   the cottage at each time
  mae-house.json "times"                                                    the rows the game steps through
  sprites/overworld/wickhaven-night.json                                    Wickhaven at night (chapter 22):
                                                                            the cottage held at night, the
                                                                            Long Night's shadows about
The game recolours characters with the same shifts (game/shaders/flash.gdshader, uniform tod).
"""
import json
import os

import numpy as np
from PIL import Image

from builders.common import ROOT, out

TIMES = ['day', 'dusk', 'blue', 'night', 'dawn']
# (L0, Lk, a_add, a_k, b_add, b_k): L' = L0 + Lk L, a' = a_k a + a_add, b' = b_k b + b_add
SHIFT = {'day': (0, 1, 0, 1, 0, 1), 'dusk': (0.03, 0.82, 0.035, 0.9, 0.012, 0.8),
         'blue': (0.08, 0.62, -0.006, 0.7, -0.05, 0.6), 'night': (0.13, 0.47, -0.018, 0.5, -0.08, 0.45),
         'dawn': (0.03, 0.88, 0.012, 1.0, 0.012, 1.0)}
LIT = ['#c87a30', '#f0a848', '#ffcc60', '#ffe8a0']        # window glass from dusk to dawn
SPRITES = os.path.join(ROOT, 'sprites', 'overworld')


def _to_lab(rgb):
    c = rgb / 255.0
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    l = c @ np.array([[0.4122214708, 0.2119034982, 0.0883024619], [0.5363325363, 0.6806995451, 0.2817188376],
                      [0.0514459929, 0.1073969566, 0.6299787005]])
    l = np.cbrt(l)
    return l @ np.array([[0.2104542553, 1.9779984951, 0.0259040371], [0.7936177850, -2.4285922050, 0.7827717662],
                         [-0.0040720468, 0.4505937099, -0.8086757660]])


def _to_rgb(lab):
    l = lab @ np.array([[1, 1, 1], [0.3963377774, -0.1055613458, -0.0894841775], [0.2158037573, -0.0638541728, -1.2914855480]])
    l = l ** 3
    c = l @ np.array([[4.0767416621, -1.2684380046, -0.0041960863], [-3.3077115913, 2.6097574011, -0.7034186147],
                      [0.2309699292, -0.3413193965, 1.7076147010]])
    c = np.clip(c, 0, 1)
    c = np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)
    return np.clip(np.round(c * 255), 0, 255).astype(np.uint8)


def shift(rgb, time):
    L0, Lk, aa, ak, ba, bk = SHIFT[time]
    lab = _to_lab(rgb.astype(float))
    lab = np.stack([L0 + Lk * lab[..., 0], ak * lab[..., 1] + aa, bk * lab[..., 2] + ba], axis=-1)
    return _to_rgb(lab)


def recolour(im, time, glass=()):
    """Each distinct colour maps to one colour (a palette row): no new colours beyond one per old one."""
    arr = np.array(im.convert('RGBA'))
    flat = arr[..., :3].reshape(-1, 3)
    cols, inv = np.unique(flat, axis=0, return_inverse=True)
    new = shift(cols, time)
    if time != 'day' and len(glass):
        lit = np.array([[int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in LIT])
        lum = lambda c: 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]
        gl = sorted(glass, key=lum)
        for k, g in enumerate(gl):
            hit = np.all(cols == np.array(g), axis=1)
            new[hit] = lit[min(len(lit) - 1, k * len(lit) // len(gl))]
    out_arr = arr.copy()
    out_arr[..., :3] = new[inv.reshape(-1)].reshape(arr.shape[:2] + (3,))
    return Image.fromarray(out_arr, 'RGBA')


def _glass():
    """The window panes' colours, from the cottage pack's window layers (the bluish ones)."""
    from builders.overworld_assets import VENDOR
    from lib.tmx import Map
    m = Map(os.path.join(VENDOR, 'main-characters-home', 'Tiled_files', 'Exterior.tmx'))
    im = m.render(['windows1', 'windows2'])
    cols = {p[:3] for p in im.getdata() if p[3] and p[2] > p[0] + 20}
    return sorted(cols)


def build():
    path = os.path.join(SPRITES, 'mae-house.json')
    if not os.path.exists(path):
        print('daynight: skipped, build the overworld part first')
        return
    with open(path) as f:
        d = json.load(f)
    glass = _glass()
    ground = Image.open(os.path.join(ROOT, 'sprites', d['ground']))
    props = Image.open(os.path.join(ROOT, 'sprites', d['props_sheet']))
    times = {'rows': TIMES, 'ground': [], 'props': [], 'seconds': [60, 14, 10, 40, 14]}
    for t in TIMES:
        if t == 'day':
            times['ground'].append(d['ground'])
            times['props'].append(d['props_sheet'])
            continue
        recolour(ground, t, glass).save(out('sprites', 'overworld', f'mae-house-ground-{t}.png'))
        recolour(props, t, glass).save(out('sprites', 'overworld', f'mae-house-props-{t}.png'))
        times['ground'].append(f'overworld/mae-house-ground-{t}.png')
        times['props'].append(f'overworld/mae-house-props-{t}.png')
    d['times'] = times
    with open(path, 'w') as f:
        json.dump(d, f, indent=1)
    night = dict(d)
    night.pop('times')
    night.update({'id': 'wickhaven-night', 'name': 'Wickhaven at Night', 'fixed_time': 'night',
                  'ground': times['ground'][3], 'props_sheet': times['props'][3], 'exits': [], 'people': [],
                  'foes': [{'kind': 'long-night-shade', 'pos': [470, 330]}, {'kind': 'gloom-wolf', 'pos': [858, 212]},
                           {'kind': 'shadow-crow', 'pos': [330, 170]}, {'kind': 'ink-shade', 'pos': [240, 380]}]})
    with open(out('sprites', 'overworld', 'wickhaven-night.json'), 'w') as f:
        json.dump(night, f, indent=1)
    prev = [Image.open(os.path.join(ROOT, 'sprites', g)).crop((648, 128, 888, 352)) for g in times['ground']]
    sheet = Image.new('RGBA', (240 * 5 + 40, 224))
    for i, p in enumerate(prev):
        sheet.alpha_composite(p, (i * 250, 0))
    sheet.save(out('previews', 'overworld', 'mae-house-times.png'))
    print(f'daynight: the cottage at {len(TIMES)} times ({len(glass)} glass colours lit), Wickhaven at night')
