"""The Gloomhound from behind, running away from us. Drawn in the rest pose, across from its middle line and up."""
import math

from PIL import ImageChops

from lib.pen import Part, both, curve, minus, points, shorter

from .drawing import (FAR, HOWLS, Limb, burning, canvas, collar_part, folded, glow, higher, howl_pose, landmarks, limb,
                      mane_part, rooted, seat, shape, staged, tail_part)
from .fire import BEHIND, UNEVEN, blown, licks, on_neck, ring
from .skeleton import Bones, View, clamp, leg_rest, steady

VIEW = View(90)
MARKS = {'hp': ('hips', -20, 31, 0), 'rp': ('hips', -25, 27, 0), 'ht': ('hips', -14, 36, 0), 'ch': ('chest', 9, 40, 0),
         'cs': ('chest', 8, 30, 0), 'sk': ('head', 22, 43, 0), 'ck': ('head', 24, 30, 0), 'eb': ('head', 21, 43, 0)}
CAPE = (3, 4, 2)                                    # the last licks of the crest (fire.BEHIND), the farthest first
SWING = (-58, 13), (0, 70)                          # its tail, as he stands and as he walks (fire.tail_line)
CALM = {84: .58, 112: .75}                          # at rest its sides stay close to it: stretched out they are arms
HOWL_MARKS = {'sk': ('head', 22, 43, 0), 'br': ('head', 31, 38, 0), 'ck': ('head', 26, 29, 0), 'mz': ('head', 38, 34, 0),
              'nz': ('head', 46, 34, 0), 'eb': ('head', 21, 43, 0), 'nk': ('neck', 17, 40, 0),
              'en': ('ear', 19, 60, 5), 'ef': ('ear2', 19, 60, -5)}

# a hind leg from behind: the lower leg, which slides up behind the haunch as the paw swings away from us; and the haunch
SHANK = Limb('hind', '''toe: -4.4,-6.9! 4,-6.9! 5.4,-5.2 5.2,-2.6 3.8,.4 3.4,3.6 hp+toe: 4.4,8 hp: 5.4,16 -5.4,16 hp+toe: -4.4,8
 toe: -3.4,3.6 -3.8,.4 -5.2,-2.6 -5.4,-5.2''', [
    ('4', 'hp: -5,16 1,16 hp+toe: .4,8 toe: -.4,4.6 -2.6,4.4 hp+toe: -4,8'), ('2', 'hp: 7,16 3,15 hp+toe: 2.4,8 toe: 2,3 7,3'),
    ('2', 'toe: -7,3 -3,3.6 0,2.6 3,3.6 7,3 8,-1 8,-8 -8,-8 -8,-1'), ('3', 'toe: -4.2,-1.8 -2,-.8 2,-.8 4,-1.8 3.6,-3.4 -3.6,-3.4'),
    ('1', 'toe: -8,-5 8,-5 8,-9 -8,-9')], [], '')
SOLE = [('1', 'toe: -4,-.6 4,-.6 5,-3 4,-7 -4,-7 -5,-3'), ('i', 'toe: -2.4,-1.6 2.2,-1.6 2.6,-3.6 -2.8,-3.6')]    # a paw flung back
HAUNCH = Limb('hind', '''hp: -6.8,31 0,33 5.4,31.4 7.6,26 hp+kn: 7.8,20 6.2,14.6 2.6,12 -2.4,12 -6,14.8 -7.6,20 hp: -7.6,26''', [
    ('4', 'hp: -8,33 1,34 6,31 6.4,26 hp+kn: ~3,-1,-2 -1,19 ~2,-1,-2 -7,19'),
    ('5', 'hp: -6,31.6 .4,32.6 4,30 4.4,26.6 ~2,-1,-2 0,23.6 ~2,-1,-2 -6,25'),
    ('6', 'hp: -4.6,30 -1.4,31 1,29.4 .4,26.6! -1.4,28 -3.4,25.8!'),
    ('2', 'hp: 8.6,23 hp+kn: 6.4,19 4,15.4 0,13.4 -5,13.6 -3,10 6,10 9,16')], [], '')
HAUNCH_SOFT = 'hp: -14,38! 14,38! 13,29 7,27 0,24 -7,27 -13,29'
SEAT = Limb('hind', '''hp: -6,8 -1,12 5,11 9,5 10,-2 8.4,-8 toe: 6,-2.6! 5.4,-5.4! -4.6,-5.4! -5.2,-2 hp: -6.4,-6 -7,1''', [
    ('4', 'hp: -5,9 -1,12 5,11 8.4,5 8.6,0 ~3,-1.6,-2 1,-1 ~2,-1.4,-2 -6,2'),
    ('5', 'hp: -4,9.6 0,11.4 4.6,10 7,5.4 ~2,-1,-2.2 0,4 ~2,-1,-2 -5,5.6'), ('6', 'hp: -1.6,10.4 2,10.6 4.6,8 3,6! 1,8 -.6,6!'),
    ('2', 'hp: -8,-5 -3,-4.4 3,-5.4 9,-5 toe: 8,-1 8,-7 -7,-7 -7,0'), ('3', 'toe: -3.6,-1 3,-.6 4.6,-2 4,-3.4 -3.6,-3.4'),
    ('1', 'toe: -7,-4.2 8,-4.2 8,-7 -7,-7')], [], '')
SEAT_SOFT = 'hp: -12,20! 12,20! 10,9 4,8 -2,9 -12,8!'
FORE = Limb('fore', 'ch: -4.4,24 4.4,24 fa: 4.4,14 pa: 4.2,9.8 toe: 5.4,7.8 5,4.4! -5,4.4! -5.4,7.8 pa: -4.2,9.8 fa: -4.4,14',
            [('2', 'pa: -7,11 7,11 toe: 8,6 8,3 -8,3 -8,6')], [], '')


def head(cv, b, pose, lift):
    if pose.head > HOWLS:
        return howling(cv, pose)
    back = max(pose.fold, -4) / 60                                      # (flicked forward they would only look longer)
    b['er'] = folded(b['eb'], back, 8.4, -11)                           # laid back, its ears point out to the sides, and their
    b['ei'] = folded(b['eb'], max(0, back), 5, -1.6)                    # inner roots come down off the crown
    b = higher(b, 4 + lift, ('sk', 'ck', 'eb', 'er', 'ei'))             # (the head was drawn 4 px too low)
    b = steady(pose, b, ('sk', 0, 54))

    def sym(t):
        return shape(t, b, 'sk', sym=True)
    p = Part(cv, 'head')
    p.fill(sym('sk: 0,61.6 3.4,61 7.6,58.2 11.4,54.6 ck: 15,51.4 19,45.4! ' + ('13,43 8,40' if pose.lies else '15.6,45.4 16.6,38.6! 12.4,40.6 9,42.6')
               + ' 0,40'), '3')                             # (its cheeks end in fur, not in a cut; as it lies, the mane is there)
    p.tone(sym('sk: 0,61.2 4,60.6 7.6,57.8 8.6,53 ~2,-.6,-2.6 4,49.6 ~1,-.6,-2.4 0,49'), '4')
    p.tone(shape('sk: -4.4,60.4 -1,61.4 2.6,60.4 2,58 .6,56 -.6,52.6! -1.8,56 -3,57.6', b, 'sk'), '5')       # down to a point, or it is a square
    for side in (False, True):
        def ear(t):
            return shape(t, b, 'eb', flip=side)
        if side:
            p.tone(ear('ck: 11,52.6 15,51.4 19,45.4! 15,48 12,48.6'), '4')                              # the ruff of its cheeks
        p.tone(ear('ck: 15.6,46.6 21,46.6 20,37 12.4,37 13.6,42.6'), 'a')
        p.fill(ear('ei: 3.4,58.4 er: 9.2,69.6! eb: 11.8,55.4 9,53 5,54.6'), '3')
        p.tone(ear('ei: 3.4,58.4 er: 9.2,69.6! ei: 6.6,57'), '4' if side else '2')
        p.tone(ear('er: 9.2,69.6! eb: 11.8,55.4 10,55'), '2' if side else '4')
        p.tone(ear('eb: 4.6,56.4 7.8,57.4 10.6,55 9,52.6 5.6,53.6'), '2')
    return p.tidy()


def howling(cv, pose):
    """Thrown back: the top of the head to us, the muzzle to the sky."""
    b = landmarks(pose, VIEW, HOWL_MARKS, howl_pose())

    def s(t):
        return shape(t, b, 'sk')

    def sym(t):
        return shape(t, b, 'sk', sym=True)
    p = Part(cv, 'head')
    p.fill(sym('''nz: 0,80.4 3,79.6 4.4,76.4 mz: 5,71.6 br: 6.6,67.4 9,64.6 ck: 11.6,61.4 14,57.6! 10.6,56.6 9,52
      nk: 8.4,45 0,42'''), '3')
    p.tone(sym('sk: 0,63 br: 2.4,66 4,65 5.6,67 8.4,64 ck: 10.6,60 sk: 8,53 5,50.6 0,50'), '4')
    p.tone(s('br: -6.6,64.4 -3.4,64.8 -1.6,62 sk: .6,61.6 3,64 br: 4.6,64 sk: 4,58 ~2,-1,-2 -3,54 ~2,-1,-2 -7.4,59'), '5')
    p.tone(sym('nz: 0,80.4 3,79.6 4.6,76.4 mz: 5.2,71.6 br: 5.8,67.4 4,65.2 2.4,66.4 0,62.6'), 'b')         # the smoke, to its brow
    p.tone(sym('nz: 0,79 2.2,78 mz: 2.8,71.6 br: 2.2,67.4 0,64.4'), 'c')
    p.tone(s('nz: -1.6,77.4 .8,77.4 mz: .9,71.6 br: -.2,68! mz: -1.8,71.4'), 'd')
    for side in (False, True):
        p.tidy()
        p.line([b['br'](x * (-1 if side else 1), z) for x, z in ((4.8, 65), (6.6, 64.6), (8.2, 63))], 'o')
    x, z = b['nz'](0, 81.4)
    p.stamp(['.kkkk.', 'kKKkkk', 'kkkkkk'], round(x) - 3 + .01, round(z))
    return p


def body(cv, b, lies):
    def sym(t):
        return shape(t, b, 'ch', sym=True)
    p = Part(cv, 'body')
    if lies:                                                            # its ribs spread on the ground, its elbows out: with a
        p.fill(sym('hp: 0,20 13,22 18,27 ht: 19.4,31 cs: 19.6,35.6 19,40 ch: 16.4,45 11,48.4 0,49'), '3')      # waist, it sits
    p.fill(sym('rp: 0,13 6,14 hp: 11.6,19 13.6,25 12.4,30.6 ht: 10.4,35 cs: 11.4,40 13,45 ch: 10,50 0,52'), '3')
    p.tone(sym('ht: 0,33 4,33.6 8,35 cs: 9.4,40 11,45 ch: 9,50 0,52'), '4')
    p.tone(sym('ht: 0,29 6,30 6.4,33 4.4,37 cs: ~2,-.4,2 3,44 0,45'), '5')                          # the light on its spine
    p.tone(shape('ht: -3.6,31 1.6,31 2,36 cs: 1,41 -1,38! -2,41 ht: -3.4,36', b, 'ch'), '6')
    p.tone(sym('rp: 0,12 7,13 hp: 9,20 rp: 4,22 0,23'), '2')
    if lies:                                                            # lit on the left; its right side and its flanks in shade
        p.tone(shape('cs: -14,37.6 -16.6,40.4 ch: -14.6,45 -11,46 cs: -11,41 ~1,1,-2 -12,38', b, 'ch'), '4')
        p.tone(shape('hp: 9,21 18,21 ht: 22,29.6 cs: 22,34 22,40 ch: 17,46 13.6,45 cs: 15.4,40.6 15.6,35 ht: 14,30', b, 'ch'), '2')
        p.tone(shape('hp: -15,21 -7,21 ht: -9,25.6 -14.6,27.4 -20,25', b, 'ch'), '2')
    return p.tidy()


def rump(cv, b):
    """The spine, down to the tail: it joins the haunches."""
    p = Part(cv, 'rump', crease=False)
    p.fill(shape('-2.6,37 2.6,37 3.8,34 3.6,29 2.4,25 -2.4,25 -3.6,29 -3.8,34', b, 'rp'), '4')
    p.tone(shape('-1.6,37 1.4,37 2.4,34 1.4,30 -.4,26.4! -2.2,30 -2.8,34', b, 'rp'), '5')
    return p


def hind(cv, name, view, pose, key, r, body):
    """A standing or running hind leg: it never folds on itself, the lower leg goes up behind the haunch."""
    j0, j, b = [view.at(x, z, r) for x, z in leg_rest('hind')], view.leg(pose, key, r), Bones(body)
    for t, i in (('kn', 1), ('toe', 3)):
        b[t] = (lambda dx, dz: lambda x, z: (x + dx, z + dz))(j[i][0] - j0[i][0], j[i][1] - j0[i][1])
    b = steady(pose, b)
    flip = r < 0

    def s(text):
        pts = [((-x if flip else x) + r, z, c, t) for x, z, c, t in points(text)]
        return curve([(*b[t](x, z), c) for x, z, c, t in pts])
    p = Part(cv, name, soft=cv.mask(shape(HAUNCH_SOFT, b, 'hp')))
    p.fill(s(SHANK.outline), '3')
    for ch, t in SHANK.tones + (SOLE if getattr(pose, key)[2] > 50 else []):
        p.tone(s(t), ch)
    p.fill(s(HAUNCH.outline), '3')
    for ch, t in HAUNCH.tones:
        p.tone(s(t), ch)
    return p.tidy()


def below(lick, top):
    """A lick that would reach over `top` is shorter."""
    pts, width, a = lick
    root, tip = (VIEW.at(*pts[i])[1] for i in (0, -1))
    return (shorter(pts, clamp((top - root) / (tip - root), .4, 1)), width, a) if tip > max(top, root) else lick


def whole(cv, collar, flames):
    """A tongue of fire that would cut the collar in two starts right below it: two red patches would be a pair of eyes."""
    seen = collar.blunt().mask
    for q in flames:
        seen = minus(seen, q.mask)
    x0, _, x1, _ = seen.getbbox() or (cv.cx, 0, cv.cx, 0)
    x0, x1 = min(x0, cv.cx - 8), max(x1, cv.cx + 8)                     # however deep it lies: its middle shows, or it blinks
    band = collar.mask.load()
    for x in range(x0, x1):
        column = [y for y in range(cv.h) if band[x, y]]
        if not column:
            continue
        for q in flames:                                                # nothing of it on the leather or over it
            q.mask.paste(0, (x, 0, x + 1, column[-1] + 1))
        for q in reversed(flames):                                      # nor a scrap of coat between the two: its shade
            px = q.mask.load()
            y = next((y for y in range(column[-1] + 1, column[-1] + 12) if px[x, y]), None)
            if y:
                y0, edge = column[-1] + 1, x in (x0, x1 - 1)
                q.mask.paste(255, (x, y0, x + 1, y))
                q.ink.paste(ord('w'), (x, y0, x + 1, y))
                q.ink.paste(ord('v'), (x, y0, x + 1, y0 + (1 if edge else 2)))
                break


PLUNGE, LYING = 4, 6                                # felled, only the top of its head shows past its shoulders
HEM = (-6.5, 6, -1.6, 13), (6, 5, 2.4, 13), (-.6, 9, 1, 12)         # how far to the right, how far down, its lean, its width


def hem(pose):
    """The root of the mane as it stands: short points hang from the lower end of its glowing heart, over the shoulders, or
    its edge is a straight cut."""
    ends = [[on_neck(pose, *ring(x, a)) for a in (80, -80)] for x in (1, 21)]
    (x, z, r), (_, z1, r1) = min(ends, key=lambda e: VIEW.at(*e[0])[1])
    z, r = (z + z1) / 2 + 6, (r + r1) / 2
    return [([(x, z - (6 + down) * k / 6, r + off + lean * (k / 6) ** 2) for k in range(7)], width, 90)
            for off, down, lean, width in HEM]



def howling_ears(cv, pose):
    """Its ears, fallen back over the mane, their backs to us: behind the fire it had none, and howled like a bottle."""
    b = landmarks(pose, VIEW, HOWL_MARKS, howl_pose())
    ears = []
    for side, tip in ((True, 'ef'), (False, 'en')):
        def ear(t):
            return shape(t.replace('tip', tip), b, 'eb', flip=side)
        p = Part(cv, 'left ear' if side else 'right ear', soft=cv.mask(ear('5,60 9.6,60 9.4,56 5.4,55.4')))
        p.fill(ear('5.2,56.4 10,57 eb+tip: 15,49 tip: 17.6,37.6! eb+tip: 10.4,44 eb: 5.4,50.6'), '3')
        p.tone(ear('10,57 eb+tip: 15,49 tip: 17.6,37.6! eb+tip: 13,47.4 eb: 8.4,54.8'), '4')
        p.tone(ear('5.4,50.6 eb+tip: 10.4,44 tip: 17.6,37.6! eb+tip: 11.4,46 eb: 6,53'), '2')
        ears.append(p)
    return ears


def draw(pose):
    pose.solve()
    pose = staged(pose, bow=26, ears=50 if pose.lies else 26, tail=48 if pose.head > HOWLS or pose.rises else 14, curl=26,
                  wag=74 if pose.struck and pose.felled else 34,        # (the crash flings its tail out where it shows)
                  steep=180 if pose.sits else 0, fling=1,               # (lifted, it would melt into the mane's fire)
                  low=('rh', 'lh') if pose.speed or pose.bites else ())
    cv, v = canvas(), VIEW
    b = landmarks(pose, v, MARKS)
    howls, raised = pose.head > HOWLS, clamp(pose.bristle, 0, 1)
    torn = clamp((pose.wind - .8) / .2, 0, 1)                           # at full speed the wind tears the fire into tongues

    def leg(key, r):
        name = f'{"right" if r > 0 else "left"} {"hind" if key[1] == "h" else "fore"}'
        if key[1] == 'f':
            if howls or pose.sits:                                      # its forelegs are behind it then: a pixel of them at
                return None                                             # its waist is a black wedge
            j0 = [v.at(x, z, r) for x, z in leg_rest('fore')]
            return limb(cv, name, FORE, j0, v.leg(pose, key, r), {'ch': b['cs']}, (j0[3][0], 0), FAR, flip=r < 0)
        if pose.sits:
            return seat(cv, name, SEAT, v, pose, key, r, None, SEAT_SOFT, r < 0)
        return hind(cv, name, v, pose, key, r, {'hp': b['hp']})

    low_head = v.of(pose, 'neck', 8, 45)[1] - v.of(pose, 'head', 22, 43)[1] + (1 if pose.sits else 10)
    lift = 0 if howls else clamp(low_head, 0, 17)                       # behind the shoulders, the head is cheated up
    if pose.felled:
        lift = LYING if pose.lies else PLUNGE

    def burn(x, a):                     # a crown of flame round the head, as from the front, low over the collar; its speed
        rage = 0 if howls else raised   # lays it flat, and in a rage it stands up before the head (which a howl throws back)
        if abs(a) < 20:
            return (.42 if x > 9 else .6) * (.75 if howls else 1 + .9 * rage), 1, .55 * (1 - .8 * pose.wind) + .4 * rage
        if x < 9 or abs(a) > 100:                                       # (thrown up, its low licks would be second tails)
            calm = 1 if raised > .3 or pose.flare > 1.2 and not pose.wind else CALM.get(abs(a), 1) * (.75 if howls else 1)
            return calm * UNEVEN.get(a, 1) * (.35 if pose.struck else 1), 1 - .3 * raised, .6 * raised
        low = (1.3 if pose.lies else max(1, .95 / pose.flare)) * (UNEVEN[a] if raised else (1 + UNEVEN[a]) / 2)
        side, wind = abs(a), pose.wind                                  # (upright beside the collar they were a pair of bars)
        low *= 1 - (min(1, 1.6 * wind ** 4) * (1 - torn) + .2 * torn if side == 40 else .2 * wind)
        out = .4 + {78: .4, 84: -.2}.get(side, .1) * torn               # torn, each streams out and down on its own: blown
        return ((.8 if side < 50 else .8 + .5 * raised) * low * (1 + .2 * raised), 1 - .5 * raised + out * wind,    # to one
                .87 * (1 - wind) - (.3 if side == 78 else .2) * torn)                                       # line, it is a cap

    def fall(x, a):                     # behind the shoulders it falls over the spine, towards us, to a ragged point
        if howls:
            return .62, .3, -1.1
        return (.98 - .16 * torn if not a else .5 if a > 0 else .68, .8,
                -1.1 * (1 - pose.wind) - (.11 if a else .31) * torn)    # (the longest in the middle, short of the tail)
    cape = [blown(pose, licks(pose, fall, BEHIND)[k], -1.5, .4) for k in CAPE]
    x, z = v.at(*cape[-1][0][0])
    drop = [v.at(*q[0][0])[1] - v.at(*q[0][-1])[1] for q in cape]
    falls = howls or min(drop) > 4 and drop[-1] > 13                    # or it only points at us: then all of it stands up
    ls = [blown(pose, q) for q in licks(pose, burn, BEHIND)]
    if falls and not howls:                                             # it swings on past a head that stops, but not over it
        ls = [below(q, b['sk'](0, 61 if abs(q[2]) > 20 else 51)[1] + 4 + lift) for q in ls]
    if not falls:
        ls += hem(pose)
    low = [q for q in ls if abs(q[2]) > 100 and howls]                  # under the neck, only a howl spreads them past the rest
    top = [q for k, q in enumerate(ls) if abs(q[2]) <= 100 and not (falls and k in CAPE)]

    def oval(w, h, dz):
        return [(x + w * math.cos(k * math.pi / 8), z + dz + h * math.sin(k * math.pi / 8)) for k in range(16)]

    def heart(step, _):                 # the fall grows out of the crown's heart: one fire, no seam across it
        return oval(10, 4.5, .5) if step == 2 else oval(13, 6, -1)
    fire = mane_part(cv, 'cape', v, cape, heart, lambda a: a <= 0, oval(21, 13, 8)) if falls else None
    span = 48 if pose.sits else 50                                      # the rest of the collar is behind the mane
    trunk, back = body(cv, steady(pose, b), pose.lies), rump(cv, steady(pose, b))
    mane = mane_part(cv, 'mane', v, top, glow(pose, v, 1, 15 if howls else 21, 80), lambda a: a in (0, 40, -78))
    if howls:                                                           # (its licks lean away from its left flank)
        rooted(fire, shape('cs: -9,40 -12.2,40.6 -12.4,38 ht: -11.8,35 -9.4,29! -7,33 cs: -7,38', b, 'cs'))
        nape = shape('nk: -8,54 8,54 7,38 -7,38', landmarks(pose, v, HOWL_MARKS, howl_pose()), 'nk')
        rooted(mane, nape, trunk)                                       # (a scrap of coat under the skull was a blue bib)
    flames = [mane, fire] if fire else [mane]
    for du in (0, -3, -6) if pose.lies else (0,):                       # (as he lies, its tuft stays clear of the mane)
        tail = tail_part(cv, v, pose, *((-2.6, 10) if pose.sits else (-1.5 / (1 - .5 * pose.wind), 45)), True, 6.5, 0, du, back,
                         arcs=SWING)
        if not any(both(ImageChops.offset(tail.mask, 0, -2), q.mask).getbbox() for q in flames):
            break
    for q in flames:                                                    # it melts into the coat, not into the other fire
        tail.soft = minus(tail.soft, q.mask)
    collar = collar_part(cv, v, pose, -span, span, 0, 1.6 if howls else lift - 4.2 - 2.4 * pose.wind, 1.3, 4, (.12, .4), 0)
    if howls or raised > .8 or pose.felled and not pose.lies:           # (the head thrown back lies on it; the fire of its
        collar = None                                                   # rage stands before it, or falls over it as he drops)
    else:
        whole(cv, collar, flames)
    parts = [leg('rf', 7), leg('lf', -7), mane_part(cv, 'mane below', v, low) if low else None, head(cv, b, pose, lift),
             trunk, collar, leg('rh', 7.6), leg('lh', -7.6), back, mane, fire,
             *(howling_ears(cv, pose) if howls else ()), tail]
    return burning(parts, pose)
