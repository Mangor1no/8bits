"""Props: the training dummy's sheet, and the hero attacking it with every class weapon."""
from PIL import Image, ImageDraw

from lib.px import font
from hero.figure import W, H, frames, image
from hero import figure, armory, power
from hero.aura import aura, AURA_RANKS, FRAMES
from effects import projectiles
from props import dummy
from builders.common import out, label_sheet, clip_over
from builders.weapon_assets import spawn_points, power_overlays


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
                    ink[(cx + dx, cy + dy)] = figure.OUT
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
    w = armory.WEAPONS[slug] if slug else None
    hx = 56 if hit_frames else 30
    dx = hx + gap
    top = GROUND - figure.AY
    att = frames('male', rank, 'attack', 'right', w)
    idle = frames('male', rank, 'idle', 'right', w)
    ov = power_overlays(w).get(rank, {}).get(('attack', 'right')) if rank in power.POWER_RANKS else None
    hits = []                                   # (t, impact, (x, y), damage)
    shot = None
    if hit_frames:
        for k, t in enumerate(hit_frames):
            hits.append((t, projectiles.IMPACTS[imp_name], (dx - 4, top + 28 - k % 2 * 3), dmg[k] * mult))
    else:
        sp = spawn_points(w)['attack']['right']
        pr = projectiles.BY_NAME[sp['shot']]
        step = pr.speed * 16 * DUMMY_MS / 1000
        x0, y0 = hx - figure.AX + sp['x'], top + sp['y']
        k = 0
        while x0 + step * k < dx - 6:
            k += 1
        shot = (pr, sp['frame'], x0, y0, step, sp['frame'] + k)
        hits.append((sp['frame'] + k, projectiles.IMPACTS[pr.impact], (dx - 5, y0), dmg[0] * mult))
    shake = power.FEEL[rank][1]
    out_frames = []
    for t in range(DUMMY_T):
        im = _grass(*SCENE)
        lay = Image.new('RGBA', SCENE, (0, 0, 0, 0))
        last = [h for h in hits if h[0] <= t and t - h[0] < 6]
        d_im = dummy.frame('hit-right', t - last[-1][0]) if last else dummy.frame('idle', (t // 2) % 4)
        clip_over(lay, d_im, dx - figure.AX, top)
        if rank in AURA_RANKS:
            clip_over(lay, aura(rank, t % FRAMES).image(1), hx - figure.AX, top)
        h_im = image(att[t]) if t < len(att) else image(idle[(t - len(att)) % len(idle)])
        if ov and t < len(ov):
            h_im.alpha_composite(power.cells_image(ov[t], W, H))
        clip_over(lay, h_im, hx - figure.AX, top)
        if shot:
            pr, t0, x0, y0, step, th = shot
            if t0 <= t < th:
                k = t - t0
                s_im = power.shot_image(pr, 0, k, rank)
                cx = x0 + step * k - pr.lead
                clip_over(lay, s_im, round(cx - s_im.size[0] / 2), round(y0 - s_im.size[1] / 2))
        for (th, imp, (ix, iy), _) in hits:
            k = t - th
            if 0 <= k < imp.frames:
                clip_over(lay, imp.frame(k), ix - imp.size // 2, iy - imp.size // 2)
            if rank in power.POWER_RANKS and 0 <= k < power.HIT_FRAMES:
                clip_over(lay, power.hit_frame(rank, k), ix - power.SIZE // 2, iy - power.SIZE // 2)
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
    """sprites/props/training-dummy.png, and previews/props/dummy-attacks.gif: the hero attacking the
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
    shots[0].save(out('previews', 'props', 'dummy-attacks.gif'), save_all=True, append_images=shots[1:],
                  duration=DUMMY_MS, loop=0, disposal=2, optimize=False)
    # the dummy's own sheet, enlarged and labelled
    rows = [(act, [dummy.frame(act, i) for i in range(n)]) for act, n in dummy.ACTIONS]
    label_sheet(out('previews', 'props', 'training-dummy.png'), 'TRAINING DUMMY', rows, 3, bg=(98, 124, 84, 255))


def build():
    dummy_assets()
