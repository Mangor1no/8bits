"""The Gloomhound three-quarters from behind, facing right and up. Drawn in the rest pose, across and up; each leg is drawn
from the ball of its foot."""
from lib.pen import Part

from .drawing import (BELL, FAR, HOWLS, SHADE, Limb, bell_at, bell_part, burning, canvas, collar_line, collar_part, fang,
                      folded, glow, higher, howl_pose, landmarks, limb, mane_part, seat, shape, staged, strap_part,
                      streak_part, tail_part)
from .fire import HOT, licks, rears, swept
from .poses import poses
from .skeleton import View, clamp, leg_rest, segment, steady

VIEW = View(45)
MARKS = {'hp': ('hips', -20, 31, 3), 'ht': ('hips', -14, 36, 0), 'ch': ('chest', 10, 28, 5), 'cb': ('chest', 4, 17, 5),
         'ct': ('chest', 6, 41, 0), 'nk': ('neck', 17, 34, 6), 'nb': ('neck', 21, 24, 0), 'sk': ('head', 21, 43, 0),
         'br': ('head', 31, 38, 5), 'ck': ('head', 24, 28, 7), 'mz': ('head', 38, 31, 3), 'nz': ('head', 46, 34, 0),
         'bn': ('head', 20, 43, 5), 'bq': ('head', 20, 43, -5), 'jw': ('jaw', 40, 26, 2)}
HOWL_MARKS = {'sk': ('head', 20, 43, 0), 'br': ('head', 31, 38, 3), 'ck': ('head', 26, 28, 6), 'mz': ('head', 38, 34, 2),
              'nz': ('head', 46, 34, 0), 'lp': ('head', 44, 29, 2), 'eb': ('head', 20, 43, 5), 'eq': ('head', 20, 43, -5),
              'en': ('ear', 19, 60, 5), 'ef': ('ear2', 19, 60, -5), 'jw': ('jaw', 41, 25.4, 0), 'jm': ('jaw', 33, 26, 3), 'nk': ('neck', 19, 34, 3)}
SWING = (-38, 15), (-18, 34)                        # its tail, as he stands and as he walks (fire.tail_line)
BOWED = -36                                         # past this pitch the head is drawn tucked under, its nose to its paws
BOWED_MARKS = {'sk': ('head', 22, 43, 0), 'br': ('head', 31, 38, 3), 'mz': ('head', 38, 31, 3), 'nz': ('head', 46, 34, 0),
               'nk': ('neck', 17, 34, 6)}

FORE = Limb('fore', '''ch: -6.6,26 ar: -7,18 fa+ar: -6.6,12! fa: -5,8 pa: -4.4,5 pw: -5.4,2 -5.4,-1.4 -4.4,-3! 5,-1.8! 7.4,.4 6.6,3 4,4.4
 pa: 3.8,6 fa: 4.4,10 fa+ar: 6,15 ar: 7.4,21 ch: 7,28 0,31''', [
    ('4', 'ch: -4,26 ar: -3.4,19 ~2,.6,-2.2 fa+ar: 1,13.4 fa: 1.4,9 3.6,10 fa+ar: 5,15 ar: 6.6,21 ch: 6.4,28 0,30'),
    ('5', 'ch: 0,27 ar: .6,21.4 ~2,.6,-2 5,20.6 ch: 5,27 2,29'),
    ('2', 'fa: -8,6.4 pa: 0,7.4 6,7.4 pw: 9,3 9,-6 -8,-6'),
    ('3', 'pw: -1,4 3.4,4 6,2 5.4,.4 0,.6'), ('1', 'pw: -8,-1 0,-1 9,0 9,-6 -8,-6')], [], 'pw: 3.4,-.8 5.6,-.2')
PROP = Limb('fore', '''ch: -6.6,26 ar: -6.4,18 fa+ar: -6,12.6! fa: -4.4,8 pa: -4.4,5 pw: -5.4,2 -5.4,-1.4 -4.4,-3! 5,-1.8! 7.4,.4 6.6,3 4,4.4
 pa: 3.2,6 fa: 2.4,10 fa+ar: 3.4,14 ar: 6.8,18.4 ch: 9.4,24 8.4,29 0,31''', [
    ('4', 'ch: -4,26 ar: -3.4,19 ~2,.6,-2.2 fa+ar: -.6,13.4 fa: 0,9 1.6,10 fa+ar: 2,14.6 ar: 5,19.4 ch: 7.6,25 7,29 0,30'),
    ('5', 'ch: 0,28 .6,23.4 ~2,.6,-2 5,23 6,27 3,29'),
    ('2', 'fa: -8,6.4 pa: 0,7.4 6,7.4 pw: 9,3 9,-6 -8,-6'),
    ('3', 'pw: -1,4 3.4,4 6,2 5.4,.4 0,.6'), ('1', 'pw: -8,-1 0,-1 9,0 9,-6 -8,-6')], [], 'pw: 3.4,-.8 5.6,-.2')     # straight, as it sits
FORE_SOFT = 'ch: -14,36! 14,36! 11,24 ar: 8,22 0,20 -6,20 ch: -14,24!'
HIND = Limb('hind', '''hp: -10,24 -6.4,30.6 .6,33 7,29.6 th: 10.2,22 9.4,14.6 sh: 6.4,10.6 mt+sh: 2.4,7.6 mt: 2.2,3 pw: 5.4,2.2 8.2,.6
 7.8,-2.4! 5.8,-3.4! -3.6,-4.4! -5,-2 mt: -5.6,3 sh+mt: -7,8.6! sh: -5,12 th: -7.4,17''', [
    ('4', 'hp: -8.4,24.6 -5.4,30 .6,32.4 6.4,29.4 th: 9.4,22 8,15 sh: ~2,-1.6,-1.4 1,12 th: ~2,-1.6,-2 -4,17.6 hp: ~1,-1.4,-1.6 -8,21.6'),
    ('5', 'hp: -5.4,27.6 -3.4,30.4 .6,31.6 5.6,28.6 th: 7.6,22.4 ~2,-1.4,-2 hp+th: 1.4,20.6 hp: ~2,-1.4,-2 -4.6,24.4'),
    ('6', 'hp: -2.4,29.4 .6,30.4 4,28 4,25.6! 2,27 .6,24.6! -1.4,27'),
    ('4', 'sh+mt: -4.4,9 0,9 mt: 0,4.4 -4,4.4'),
    ('2', 'mt: -8,3.4 0,4.2 4,3.4 pw: 10,2 10,-7 -8,-7'),
    ('3', 'pw: 0,1.8 4,2 6.8,.4 6,-1 0,-.8'), ('1', 'pw: -8,-2.6 0,-2.4 10,-1.4 10,-7 -8,-7')], [], 'pw: 4,-2 6.4,-1.6')
HIND_SOFT = 'hp: -14,40! 14,40! 13,28 th: 10,22 hp: 3,24 -4,24 -14,24!'
SEAT = Limb('hind', '''hp: -8.6,0 -7,8 -1,12.4 6,11.4 11,7 12.4,1 10.4,-4.4 toe: 5.6,4 8.4,2.2 9.6,-.4 9.2,-2.8! 8,-3.8! -6.4,-4.4!
 -8,-1.6 hp: -6.6,-6''', [
    ('4', 'hp: -8,1 -6.4,7.4 -1,11.6 6,10.8 10.4,6.6 11.4,1.6 ~3,-2,-1.6 3,-2 ~2,-2,-1.4 -6,-3'),
    ('5', 'hp: -4.4,8 0,11 5.4,10 9,6 ~3,-1.6,-2 1,3 ~2,-1.8,-1 -5,4'), ('6', 'hp: -1,9.6 3,9.8 6,7 4.6,5! 2.6,7 1,4.6! -.6,7'),
    ('2', 'toe: -9,1 -2,2.6 3,2.4 6,4.6 12,3 11,-6 -9,-6'), ('3', 'toe: -3,1.4 3,1.6 7,1.4 8,-.4 3,-1.2 -3,-1.4'),
    ('1', 'toe: -9,-2.2 0,-2.6 11,-1.6 11,-6 -9,-6')], [], 'toe: 6,-2.4 8,-2')
SEAT_SOFT = 'hp: -14,20! 14,20! 12,9 6,7 -1,8 -8,5 -14,6!'


LOW, UP = 6, 4                                      # how far down its head goes to lie on its paws, and on its way up from them


def head(cv, b, pose):
    if pose.head > HOWLS:
        return howling(cv, pose)
    if pose.head < BOWED:
        return bowed(cv, pose)
    k = max(pose.fold, -4) / 60                                         # (flicked forward they would only look longer)
    b['en'], b['ef'] = folded(b['bn'], k, -12, -11), folded(b['bq'], k, -9, -12.5)
    rising = pose.sits and not pose.lies and pose.head < 0
    if pose.lies or rising:                                             # (it was drawn high, to show over the mane)
        b = higher(b, -LOW if pose.lies else -UP, ('sk', 'br', 'ck', 'mz', 'nz', 'bn', 'bq', 'en', 'ef', 'jw'))
    b = steady(pose, b, ('br', 30, 50))

    def s(t, closed=True):
        return shape(t, b, 'br', closed)
    p = Part(cv, 'head')
    p.fill(s('bq: 10.1,55.5 ef: 12.8,70! bq: 19.7,58.8'), '3')                                                # the far ear
    p.tone(s('bq: 14.1,57.7 ef: 12.8,70! bq: 19.7,58.8'), '4')
    if pose.jaw > 4:
        p.fill(s('br: 30.2,45.4 mz+nz: 42.1,45.4 jw: 41,42.7 br+jw: 34.7,42'), 'm')
    p.fill(s(('br: 29.1,47 br+mz: 34.3,45.6 mz: 40.8,44.6 ' if pose.jaw <= 4 else 'br: 29.1,45.4 br+jw: 34.3,43.6 jw: 40.8,43.6 ')
             + 'jw: 42.1,42.2 40.1,40.7 br+jw: 34.7,40.2 br: 30.2,39.8'), 'a')                       # (shut, it closes up to the lip)
    p.tone(s('br+jw: 34.7,43.6 jw: 40.8,43.8 42.3,42.2 40.3,41.8 br+jw: 34.7,41.8'), 'b')
    p.fill(s('''sk: 10.1,51 12.3,57.3 16.8,59.9 22.4,59.5 br: 28,57 32.9,53.7 br+nz: 38.1,52.3 nz: 42.6,51 46.1,48.7 45.5,45.4 mz+nz: 42.1,43.8
      br+mz: 35.8,43.6 br: 32,42.5 ''' + ('ck: 31,40 27,38.6 21,38 12,38 10.1,42' if pose.lies else          # (its cheek on its paw, or
                     'ck: 32.6,34.4! 28.6,37 22,36 12,36 10.1,42' if rising else                           # half behind its chest)
                     'ck: 33.4,37.3! 29.6,38.4 28.4,33! 25,35.6 23.6,29.6! 19.6,33 12,36 10.1,42')), '3')
    p.tone(s('br: 32.5,51 br+br+nz: 35.8,52.5 nz: 43.7,52.5 48.2,48.7 47,43.1 br+mz: 35.8,42 31.4,40.9 ck: '
             + ('33.4,33.6 28,36' if rising else '34.3,36.4 28,36.9') + ' 26.4,40.9 ~2,.8,-2 28.4,46.5'), 'b')
    p.tone(s('br+br+nz: 34.3,52.8 nz: 43.7,51.9 43.7,49.9 br+br+nz: 34.7,49.9'), 'c')
    p.tone(s('br+br+mz: 32.5,45.4 mz: 40.3,45.4 nz: 44.8,45.4 45.9,43.6 mz: 40.3,43.5 br+br+mz: 32.5,43.4'), 'a')
    if pose.jaw > 8:                                                    # its mouth opens right under the lip
        p.tone(s('nz: 44.6,45.2 mz: 40.3,44.6 br+mz: 35.8,44.8 br+jw: 35.4,42.8 jw: 40.8,43.4 42,43.2'), 'm')
    if pose.jaw >= 14:
        p.tone(s('br+jw: 36.6,43.8 jw: 39.6,44.4 40.4,43.4 br+jw: 36.6,42.8'), 't')
    p.tone(s('sk: 12.3,57.3 16.8,59.9 22.4,59.5 br: 28,57 31.4,54.3 26.9,52.5 sk: ~2,-1,-2 17.9,53.2 ~1,-1,-2 12.3,53.2'), '4')
    p.tone(s('sk: 15.7,58.8 22.4,58.6 br+sk: 25.8,56.1 20.2,55.5'), '5')
    p.tone(s('br: 26,57.4! 29,56.6 33.4,53.4 32.6,51.6! 29,52.4 26,53.6!'), '4')                       # its brow
    p.tone(s('br: 28,57 30,56.4 33.6,53.6! 31,53.4 28.4,54.4'), '5')
    p.tone(s('sk: 16,54 br+sk: 24,54 br+ck: 27,49.6 ~2,-1,-2.2 ck: 21.6,43 sk: 16,46'), '4')                # its cheek, lit and in shade
    p.tone(s('ck: 16,38 24,36.6 26,34 28.6,35.4 29,31 22,27 14,30'), '2')
    p.fill(s('bn: 18.6,56.1 en: 24.2,68.2! bn: 29.1,55 24.6,51.7'), '3')                              # the near ear
    p.tone(s('en: 24.2,68.2! bn: 29.1,55 25.1,54.3'), '4')
    p.tone(s('bn: 18.6,56.1 en: 24.2,68.2! bn: 22.4,55'), '2')
    if k < .2 and pose.wind < .5:                                       # (laid back, it shows none of its inside)
        p.tone(s('en: 25.6,61.6! bn: 28.4,55.5 26.2,55.5'), 'i')
    p.tidy()
    p.line(s('nz: 44.8,45.4 mz: 40.3,44.7 br+mz: 35.8,44.9 br+br+mz: 32.9,46.5', closed=False), '1' if pose.eye == 'asleep' else 'm')
    x, z = b['nz'](42.6, 51.7)
    p.stamp(['.kkk', 'kkKk', 'kkkk', '.kk.'], round(x), round(z))
    if pose.eye != 'asleep':
        fang(p, b['mz'](40.3, 44.9), 3)
    if pose.jaw >= 14:
        fang(p, b['jw'](41.4, 43.2), -2)
    if pose.eye == 'rest':
        p.stamp(['kkk..', 'eEYk.', '.kYEe', '..kk.'], *(round(v) for v in b['br'](30.2, 51.4)), clip=True)
    else:
        p.stamp(['.4444..', 'k4554..', '.kkkkk.'], *(round(v) for v in b['br'](25.6, 52)), clip=True)     # a lit lid over the lashes
    return p


def lashes(p, at, x, z):
    """A shut eye, its outer corner at (x, z): the line of its lashes under a lit lid, or the head goes blank."""
    p.line([at(x + i, z + k) for i, k in ((0, 0), (1.8, -1.6), (4, -1.6), (5.6, -.6))], 'k')
    p.line([at(x + i, z + k) for i, k in ((1.2, .8), (3, 0), (5, .4))], '4')


def howling(cv, pose):
    """Thrown back: the skull and the ears to us, the open muzzle to the sky."""
    b = landmarks(pose, VIEW, HOWL_MARKS, howl_pose())

    def s(t):
        return shape(t, b, 'sk')
    p = Part(cv, 'head')
    p.fill(s('mz: 13,68 lp: 16.6,72.4 jw: 22,69 jm: 18,60 ck: 14,60'), 'm')
    p.fill(s('ck: 14.6,61 jm: 17,62.4 jw: 21,70 23.6,69 23.4,65.6 jm: 21,60 18.6,56 ck: 14,55'), 'a')
    p.tone(s('jm: 18.6,62.6 jw: 21.6,69.4 23.4,68.6 jm: 20.6,61'), 'b')
    p.fill(s('''nk: -2,45 sk: -2.4,51 -1.4,57 br: 1.4,62 3.8,66.6 mz: 6.4,71.6 nz: 8.4,76.6 11,79 14.4,78.6 16,76 lp: 17,72.6 16,69
      ck+mz: 15.4,64 ck: 15.6,60 19,56! 15.6,55.6 17,51.6! 14.6,51.4 nk: 15.6,46 17.6,40.6 12,36 3,40'''), '3')
    p.tone(s('''mz+br: 5,68 mz: 6.4,71.6 nz: 8.4,76.6 11,79 14.4,78.6 16,76 lp: 18,72.6 16.4,69 ck+mz: 15.4,63 ck: 13,58.6
      br+ck: 11.6,63 ~2,-1.4,-.6 br+mz: 7,66'''), 'b')
    p.tone(s('mz: 6.4,71.6 nz: 8.4,76.6 11,78.4 12,75 mz: 10.4,69.6 br+mz: 7.6,67.4'), 'c')
    p.tone(s('nz: 8.6,75.6 10.4,77 mz: 9.4,71.6 7.6,71'), 'd')
    p.tone(s('sk: -2,51 -1.4,57 br: 1.4,62 4,66 7,64 sk: 8,58 6,55 ~2,-1,-2 1,50'), '4')
    p.tone(s('sk: 0,56 br: 2.4,61.6 5,63 sk: 5,58.4 3,55!'), '5')
    p.tidy()
    p.line([b['br'](x, z) for x, z in ((8.4, 60.4), (10.2, 61.4), (11.6, 63.4))], 'o')
    p.fill([b['lp'](14.8, 72), b['lp'](16.6, 71), b['lp'](17.4, 67.4)], 'W')
    x, z = b['nz'](10.6, 81)
    p.stamp(['.kkkk.', 'kKKkkk', 'kkkkkk', '..kkk.'], round(x), round(z))
    return p


def howling_ears(cv, pose):
    """Its ears, fallen back over the mane, their backs to us: under the fire it howled without any, like a seal. Both run down
    the neck, side by side (out from it, the far one was a beak). Each turns with its tip, as a leg does with its paw: with its
    root standing still the far one was a goat's horn as the head flew up."""
    b = landmarks(pose, VIEW, HOWL_MARKS, howl_pose())
    for tag, root, tip in ('eq', (-.5, 56.3), ('ef', -8.6, 49)), ('eb', (8, 53), ('en', -2.6, 42)):
        b[tag + tip[0]] = segment(root, tip[1:], b[tag](*root), b[tip[0]](*tip[1:]))
    b = steady(pose, b)

    def s(t):
        return shape(t, b, None)
    far = Part(cv, 'far ear', soft=cv.mask(s('eqef: -.4,61 4,59 4,51 -1.4,52')))
    far.fill(s('eqef: 0,60.6 -4.4,57.4 -8.6,49! -3.4,50.4 2,51.8'), '2')
    far.tone(s('eqef: 0,60.6 -4.4,57.4 -8.6,49! -3.6,54 0,57'), '3')
    near = Part(cv, 'near ear', soft=cv.mask(s('eben: 6,58 12,56 11,50 8,50')))
    near.fill(s('eben: 6.6,56.6 1.4,52.4 -2.6,42! 3.8,45 9,49.6'), '3')
    near.tone(s('eben: 6.6,56.6 1.4,52.4 -2.6,42! 2.6,49 7.6,53.6'), '4')
    near.tone(s('eben: 9,49.6 3.8,45 -2.6,42! 3.2,46.8 7.4,51'), '2')
    return [far, near]


def bowed(cv, pose):
    """Tucked under: its nape and the backs of its ears to us, its nose to its paws, the eye shut."""
    b = landmarks(pose, VIEW, BOWED_MARKS, poses('howl_windup')[3].solve())

    def s(t, closed=True):
        return shape(t, b, 'sk', closed)
    p = Part(cv, 'head')
    p.fill(s('6.4,40 7,53.6! 14.6,42'), '3')                                                            # the far ear
    p.tone(s('9.6,42 7,53.6! 14.6,42'), '4')
    p.fill(s('''nk: 5,26 5.6,37 sk: 9.6,41.4 14.6,42.8 19.4,41.6 br: 23,38.6 24.6,34.6 br+mz: 23.6,30.4 mz: 24.8,26 mz+nz: 27,21.4 nz: 29,17.6
      29,14.4 26.8,12.4 mz+nz: 22.4,12.4 mz: 18.6,14.4 14.4,11.4! 11,15 nk: 10,20 6,22'''), '3')
    p.tone(s('''br+mz: 24,30.6 mz: 25,26 mz+nz: 27.2,21.4 nz: 29.4,17.4 29.2,14 26.8,12 mz+nz: 22.2,12 mz: 18.6,14 14.4,10.6! 10.6,14.6
      9,20 ~3,-1.2,-2.6 14.4,27 19,29'''), 'b')
    p.tone(s('br+mz: 23.8,30.6 mz: 25,26 mz+nz: 27.2,21.4 nz: 29,18 26,17.6 mz+nz: 24.2,21 mz: 22,26'), 'c')
    p.tone(s('mz: 23.8,28 25,25 mz+nz: 26.8,21.4 25.4,21.4 mz: 23.8,24.8'), 'd')
    p.tone(s('mz: 11.6,18 10.6,13.6 14.4,9.6 mz+nz: 22.2,11.6 nz: 26.8,11.8 25,13.6 mz+nz: 22,14.4 mz: 19,17 16.4,20.4'), 'a')
    p.tone(s('sk: 9,42 14.6,43.4 19.4,42 br: 23,39 24.8,34.8 22.6,35 20.4,37.4 sk: 16,38.4 ~2,-1,-2 10,37'), '4')
    p.tone(s('sk: 15.4,42.8 19.4,41.4 br: 22.6,38.6 23.6,36.4 21.4,37.8 sk: 17.6,39.6'), '5')
    p.tone(s('br: 16.6,34 20.4,34.6 24.6,33.4 23.8,30.8 20,29 16.6,30.6'), '2')                          # the mask round its eye
    p.fill(s('11.6,40 15.4,54.4! 20.8,42.6 17.4,38.4'), '3')                                                # the near ear
    p.tone(s('15.4,54.4! 20.8,42.6 16.6,41'), '4')
    p.tone(s('11.6,40 15.4,54.4! 14.8,40.8'), '2')
    p.tidy()
    p.line(s('nz: 28,14.6 25,14.4 mz+nz: 22.8,16 mz: 21,19 20.4,22.6', closed=False), 'm')
    x, z = b['nz'](26.4, 18.6)
    p.stamp(['.kkk', 'kkKk', 'kkkk', '.kk.'], round(x), round(z))
    for tag, x, z, long in ('nz', 25.2, 14.8, 3), ('mz+nz', 22.2, 16.8, 2.4):
        p.fill([b[tag](x + .8, z + .2), b[tag](x - .6, z + 1.2), b[tag](x - .6 * long, z - .7 * long)], 'W')
    lashes(p, b['br'], 17.6, 32.6)
    return p


def body(cv, b):
    p = Part(cv, 'body')

    def s(t):
        return shape(t, b, 'ch')
    p.fill(s('''hp: -18,22 -19,28.6 ht: -14,33.4 ht+ct: -6,35 ct: 0,39 7,45 14,45 ch: 19,38 20,28 cb: 17,19 11,14.6 5,14 ~2,-1,-2.2
      cb+hp: 0,16 hp: -6,14 -12,15'''), '3')
    p.tone(s('''hp: -21,28 ht: -14,33.4 ht+ct: -6,35 ct: 0,39 7,45 12,42 ct+ch: ~2,-1.6,-2 2,32 ht+ct: ~2,-2,-1.6 ht: -9,27
      hp: -18,25'''), '4')
    p.tone(s('ht: -14,33 ht+ct: -6,35 ct: 0,39 5,43 5,38 ~1,-1,-2 ht+ct: -3,32 ht: -10,30'), '5')
    p.tone(s('cb+hp: -4,19 cb: 5,18.6 14,19 20,24 20,10 0,10'), '2')
    return p.tidy()


def draw(pose):
    pose.solve()
    bows, sits = pose.head < BOWED, pose.sits and not pose.lies and pose.head < 0
    pose = staged(pose, bow=90 if bows else 26, gape=36,                # (the ears less laid back on a bowed head, or the far
                  ears=10 if pose.lies else 22 + .6 * min(0, max(pose.head, -26)),      # one hangs over its brow like a visor;
                  duck=20 if bows else 14 if sits else 0)               # the ground's depth lifts its head up the picture, and
                                                                        # bowed on so upright a neck it was a donkey's)
    if not pose.wind and not pose.sits and pose.lh[1] == pose.rh[1] == 0 and 8 < pose.lh[0] - pose.rh[0] < 14:
        pose.lh = (pose.lh[0] + 8, *pose.lh[1:])                        # standing, the far hind paw steps out from behind the
        pose.solved = False                                             # near one, where only its toes would show
        pose.solve()
    cv, v = canvas(), VIEW
    b = landmarks(pose, v, MARKS)

    def leg(key, r, shade=None):
        d, on, soft = (HIND, {'hp': b['hp']}, HIND_SOFT) if key[1] == 'h' else (FORE, {'ch': b['ch']}, FORE_SOFT)
        name = f'{"near" if r > 0 else "far"} {d.kind}'
        if pose.sits and key[1] == 'h':
            return seat(cv, name, SEAT, v, pose, key, r, shade, SEAT_SOFT)
        j0 = [v.at(x, z, r) for x, z in leg_rest(d.kind)]
        if pose.sits and pose.head > HOWLS:
            d = PROP
        return limb(cv, name, d, j0, v.leg(pose, key, r), on, j0[3], shade, None if shade == FAR else soft)

    def trim(x, a):                                                     # the crest licks up along the back, or it is one lump
        if pose.lies and x > 6:                                         # of it; the near licks hang short over the shoulder
            return .45, .4, 0                                           # (lying, the fire goes down round its ears)
        if a > 30:                                                      # (as he crouches his hackles stand up along the spine, but
            hangs = max(0, pose.bristle) * clamp(-(pose.chest[2] + pose.neck) / 12, 0, 1)      # down here they hang, or the mane
            return (.7, .1, -.85 * hangs) if a > 80 else (.8, .1, -.4 * hangs)                 # ends in a ruler's line)
        reared = clamp((pose.chest[2] + pose.neck) / 60, 0, 1) if x < 0 else 0         # (the last lick would hang off his back)
        last = clamp((-3 - x) / 8, 0, 1)                                # and calm, over the shoulder like a boxing glove
        calm = last * (1 - clamp(pose.bristle, 0, 1)) * (1 - pose.wind)
        up = (.12 + .016 * x + .36 * last) * (1 - pose.wind) + max(0, -.8 * pose.bristle) + .45 * reared + .15 * bows
        up += (.25 * pose.wind + .3 * rears(pose)) * (x + 3) / 12       # speed and a howl fan them out, the front ones on
        return (.85 if x > 9 else 1.1 - .4 * calm) * (1 + .08 * pose.wind * (x > -6)), 1, up            # top, or it is a leaf
    top = sorted(swept(licks(pose, trim), pose, x=-.5), key=lambda l: l[0][0][2] - l[0][0][0] * .3)
    parts = [leg('lf', -6.5, FAR), head(cv, b, pose), streak_part(cv, v, pose, 7.8, 5.3),
             body(cv, steady(pose, b)), leg('lh', -6.5, SHADE), leg('rf', 6.5), leg('rh', 6.5),
             collar_part(cv, v, pose, 30 if pose.head > HOWLS else -24 + 36 * min(1, 1.6 * pose.wind), 176, .4, .6, 1.36, 3.6),
             mane_part(cv, 'mane', v, top, glow(pose, v, -2, 10 if pose.lies else 15, 90), HOT),
             *(howling_ears(cv, pose) if pose.head > HOWLS else ()),
             strap_part(cv, v, pose, collar_line(v, pose, 150, 150, -2.6, 2.2, 1.36, n=1)[0], 226),
             bell_part(cv, *bell_at(v, pose, 2.4, -.4), BELL),
             tail_part(cv, v, pose, -1.0, 0, True, 7, arcs=SWING)]
    return burning(parts, pose, 12)
