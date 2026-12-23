"""The Gloomhound three-quarters to us, facing right and down. Drawn in the rest pose, across and up; each leg is drawn from
the ball of its foot, so the far one is the near one again."""
from lib.pen import Part

from .drawing import (BELL_NEAR, FAR, HOWLS, Limb, bell_at, bell_part, burning, canvas, clear_of, closed, collar_line,
                      collar_part, docked, fang, folded, glow, higher, howl_pose, landmarks, limb, mane_part, rooted, seat,
                      shape, staged, strap_part, streak_part, tail_part, under_collar)
from .fire import HOT, licks, swept
from .poses import poses
from .skeleton import View, clamp, leg_rest, steady

VIEW = View(-45)
MARKS = {'tufts': ('tufts', 22, 12, 0), 'hp': ('hips', -20, 31, 3), 'ht': ('hips', -14, 36, 0), 'ch': ('chest', 12, 28, 3),
         'cb': ('chest', 8, 16, 3), 'ct': ('chest', 6, 40, 0), 'nk': ('neck', 16, 34, 3), 'nb': ('neck', 21, 24, 0),
         'sk': ('head', 22, 43, 0), 'br': ('head', 31, 38, 3), 'bf': ('head', 31, 38, -5), 'ck': ('head', 24, 28, 7),
         'mz': ('head', 37, 31, 3), 'nz': ('head', 46, 34, 0), 'bn': ('head', 20, 43, 5), 'bq': ('head', 20, 43, -5),
         'jw': ('jaw', 41, 25.4, 0), 'jm': ('jaw', 32, 27, 4)}
HOWL_MARKS = {'sk': ('head', 20, 43, 0), 'br': ('head', 31, 38, 4), 'ck': ('head', 26, 28, 6), 'mz': ('head', 38, 32, 0),
              'nz': ('head', 46, 34, 0), 'lp': ('head', 44, 29, 0), 'eb': ('head', 20, 43, 5), 'eq': ('head', 20, 43, -5),
              'jw': ('jaw', 41, 25.4, 0), 'jm': ('jaw', 33, 26, 3), 'nk': ('neck', 20, 30, 2)}
BOWED = -36                                         # past this pitch the head is drawn hanging, its nose to its paws
BOWED_MARKS = {'sk': ('head', 22, 43, 0), 'br': ('head', 31, 38, 0), 'ck': ('head', 24, 28, 7), 'cf': ('head', 26, 30, -7),
               'mz': ('head', 38, 32, 0), 'nz': ('head', 46, 34, 0)}
COLLAR = 24, 232, .4, -1.6, 1.12                    # as a howl bares it (drawing.collar_line): round to the neck's far edge

FORE = Limb('fore', '''ch: -7,32 ar: -8.8,24.6 fa+ar: -7.6,17! fa: -5.2,11 pa: -4.4,6 pw: -5.6,2.6 -6,-1 -4.6,-3! 4.6,-5! 7.4,-3.2 7.2,-.2
 4.4,3 pa: 3.6,6 fa: 4,11 fa+ar: 5.6,17 ar: 7.6,24.6 ch: 7,32 0,35''', [
    ('4', 'ch: -6,32 ar: -6.6,25 fa+ar: ~2,1,-2.6 -2,15 fa: -1.6,10.6 1.4,10.6 fa+ar: 4,17 ar: 6.6,24.6 ch: 6,32 0,35'),
    ('5', 'ch: -4,31.4 ar: -4.4,26 ~2,.4,-2.6 1,21 ~1,0,-2.4 5,25 ch: 4,31 0,33.4'),
    ('6', 'ch: -2,31 ar: -2,27.4 -.4,25! .4,27.4 2,26! ch: 2.6,30 0,32'),
    ('2', 'fa: -8,8.4 pa: -2.6,9.2 2,8 6,9 pw: 9,3 9,-7 -8,-7'),
    ('3', 'pw: -4,2.4 -1,3.8 3.4,3 6,.4 5.6,-1.4 1,-.8 -4,.6'),
    ('1', 'pw: -8,-1.8 -1,-3.4 9,-4.4 9,-8 -8,-8')],
    [('o', 'pw: .2,-1 .8,-4'), ('o', 'pw: 3.2,-1.4 3.8,-4.6')], 'pw: -1.4,-3 2,-3.6 5,-3.6')
FORE_SOFT = 'ch: -14,40! 14,40! 12,28 ar: 8,26 0,25 -7,27 ch: -14,30!'
HIND = Limb('hind', '''hp: -8.6,27.4 -4.6,33 2.4,34 8,30 th: 10.4,23 10.4,16 sh: 7.6,10.6 sh+mt: 4,7.4 mt: 4,4 pw: 7.4,1.8 10.2,-1.2 9.8,-4!
 8.6,-5.4! -2,-3.6! -3.6,-1.4 mt: -4.6,4.4 sh+mt: -7.6,9! sh: -4.4,12.4 th: -6,18.4 hp: -9,23.4''', [
    ('4', '''hp: -7,28.6 -3.6,32.6 2.4,33.6 7.4,30 th: 9.6,23 9,16.6 sh: ~2,-1.4,-1.4 2,13 th: ~2,-1.4,-2.2 -3,19 hp: ~2,-1.8,-1.4
      -7.6,24'''),
    ('5', 'hp: -4,31 2,32.6 6,29 th: 7.4,23.6 ~2,-1.2,-2.4 hp+th: 1,21 hp: ~2,-1.4,-2 -5.4,27'),
    ('6', 'hp: -2,31 2,31.4 4.4,28.6 3,26! 1.4,28 0,25.6! -1.4,28.4'),
    ('4', 'sh+mt: 3.4,7 sh: 6.4,10.6 3,11 -.4,8.8 mt: -.4,4 3,4'),
    ('2', 'mt: -7,3.8 3,5 pw: 8,3 12,-1 11,-8 mt+pw: -7,-4'),
    ('3', 'pw: -1,2 3,3 6.6,1 8,-1.4 3,-1 -1,.4'),
    ('1', 'pw: -5,-2.6 3,-3.4 12,-3.4 11,-8 -5,-8')],
    [('o', 'pw: 4,-1.6 4.6,-4.4'), ('o', 'pw: 6.8,-1.6 7.2,-4.4')], 'pw: 2.6,-3.4 5.6,-3.6 8.2,-3.8')
HIND_SOFT = 'hp: -14,40! 14,40! 13,30 th: 11,24 hp: 4,26 -4,27 -14,26!'
SEAT = Limb('hind', '''hp: -12.6,-2 -9.6,8 -2,12 6,10.4 10.8,4.4 12,-2 11.4,-9 toe: 7.4,1.4 9.8,-1.6 9.6,-4.4! 8,-6.2! -2.6,-5! -5,-3.4
 hp: -7.6,-12.6 -11.8,-9''', [
    ('4', 'hp: -10,1 -8,8 -2,11.4 5.6,9.8 9.6,4.4 10,-.6 ~3,-2,-1.6 2,-3 ~2,-2,-1.4 -7,-3.6'),
    ('5', 'hp: -6,7.6 -1,10.6 4.6,9 8,4.4 ~3,-1.6,-2 0,1.6 ~2,-1.8,-1 -6,3.6'),
    ('6', 'hp: -3,8.6 1,9.6 4.6,7 3.4,4.6! 1.4,6.6 0,4! -2,6.4'),
    ('2', 'hp: -14,-6 -9,-7.4 -3,-8.6 toe: -1,3.6 3,3.4 8,1.6 13,-1 11,-9 -7,-8'), ('3', 'toe: -2.4,1.4 2.6,2 6.6,.4 8.4,-2.2 3,-2 -2,-.6'),
    ('1', 'toe: -7,-3.4 2,-4.2 12,-4.6 11,-9 -7,-9')],
    [('o', 'toe: 3.6,-2.6 4.2,-5.4'), ('o', 'toe: 6.4,-2.6 6.8,-5.4')], 'toe: 2.4,-4.6 5.2,-5 7.6,-4.8')
SEAT_SOFT = 'hp: -14,20! 14,20! 12,9 6,6 -1,8 -8,5 -14,6!'


def head(cv, b, pose):
    if pose.head > HOWLS:
        return howling(cv, pose)
    if pose.head < BOWED:
        return bowed(cv, pose)
    k = max(pose.fold, -4) / 60                                         # (flicked forward they would only look longer)
    b['en'], b['ef'] = folded(b['bn'], k, -9, -12), folded(b['bq'], k, -5, -7)
    b = higher(b, 2, ('sk', 'br', 'bf', 'ck', 'mz', 'nz', 'en', 'ef', 'bn', 'bq', 'jw', 'jm'))      # (drawn 2 px too low)
    b = steady(pose, b, ('br', 20, 30))
    tip = b['en'](9, 50.4)
    gapes, asleep = pose.jaw >= 14, pose.eye == 'asleep'

    def s(t, closed=True):
        return shape(t, b, 'br', closed)
    p = Part(cv, 'head')
    p.tip = tip
    p.fill(s('bq: 16.6,37 ef: 20.8,50.4! bf+bq: 25,34'), '3')                                       # the far ear
    p.tone(s('bq: 18.4,37 ef: 21,46.6! bf+bq: 23.6,35'), 'i')
    p.tone(s('ef: 20.8,50.4! bf+bq: 25,34 22.6,36'), '2')
    if pose.jaw > 3:
        p.fill(s('mz: 34,20 25,19.6 jm: 20.4,17.4 23,15.8 jw: 28,15.4 31.4,16.4'), 'm')
    if gapes:
        p.fill(s('mz+jm: 18.4,20 jm: 21,15 jw: 26.6,12.8 30.4,13.4 31.6,16 jm+jw: 26,18.6'), 'a')
        p.tone(s('jw: 24,15.4 27,14.6 31,14.6 31.6,16.4 27,17'), 'b')
    else:                                                               # shut or snarling, its chin is tucked up between the flews,
        tip = 'jw' if pose.jaw > 8 else 'nz+jw'                         # and shut it goes with the nose as the head bows
        p.fill(s(f'mz+jm: 18.4,20 jm: 21,16.2 jw+{tip}: 26.6,15.2 {tip}: 29.6,15.8 30.8,17.4 jm+jw: 26,18.6'), 'a')
    p.fill(s('''sk: 10,34.6 12,38 17,39.4 22,38 bf: 26,35 28.6,31.6 bf+nz: 29.6,28.4 nz: 33.4,25.6 35.6,22.8 35.4,19.6 mz+nz: 33,17.6
      mz: 28,16.8 23.4,17.6 20,17 ck: 16.8,17.6 13.4,15.8 10.4,16.6 8,14.8! 7.4,19 .4,18.4! 3.8,23.4 7.2,29'''), '3')
    p.fill(s('bn: 7.6,32 en: 9,50.4! bn: 17,37 14,33'), '3')                                        # the near ear
    p.tone(s('bn: 7.6,32 en: 9,50.4! bn: 9.8,35'), '4')
    p.tone(s('bn: 10,34.6 en: 9.8,46! bn: 14.6,36.4'), 'i')
    p.tone(s('bn: 11.4,35 en: 10.4,42! bn: 14,36'), 'j')
    p.tone(s('sk: 14,37.4 17,39.4 22,38 bf: 26,35 bf+br: 25,31.6 br: 22,32.6 17.6,34.6 sk: 13,34.4'), '4')
    p.tone(s('sk: 17,38.6 21.6,37.4 br+bf: 24.6,34.4 21,34.4 sk: 17,36'), '5')
    p.tone(s('br: 12,33.6 17,34.4 23,31 24.6,29 22,28 14,30'), '2')
    p.tone(s('bf: 25.6,31.4 29.4,33 29,29 26,28.4'), '2')
    p.tone(s('''br+bf: 24.4,32 26.4,30.6 bf+nz: 30.4,28 nz: 33.4,25.6 37,22.8 36,18 mz: 28,14 20,14 ck: 14.4,8 5,9 0,16 6.6,22.6
      ~2,.6,-1.8 br+ck: 15,24.6 mz+br: 20.4,25.4 22.6,28'''), 'b')
    p.tone(s('br+bf: 24.6,31.4 26.2,30 bf+nz: 29.6,28 nz: 33.4,25.8 33,23.4 mz+nz: 29,23.6 mz: 25.6,24.8 br+mz: 23.6,28'), 'c')
    p.tone(s('br+bf: 25,30.6 bf+nz: 28.6,28 nz: 32,26 mz+nz: 29,25.2 mz: 26,26.4'), 'd')
    p.tone(s('mz: 21,18.6 27.6,18 mz+nz: 33.6,18.8 36,17 mz: 28,14 18,14 ck: 14,8 11.4,13 14,17 17,18'), 'a')
    if gapes:                                                           # the mouth starts right under the lip
        p.fill(s('mz+nz: 33.4,18.6 mz: 27.6,18.6 23.4,20 21.4,21.6 jm: 21.4,18 jw: 24.4,15.2 28,14.6 31,15'), 'm')
        p.tone(s('jm: 22.4,18.6 jm+jw: 25,18 jw: 28.4,16.8 30.2,15.6 28,14.6 24.4,15.2 jm: 21.6,17'), 't')
        p.tone(s('jm: 22.6,19.6 jm+jw: 25,18.8 jw: 26.6,17.4 24,17.6'), 'M')
    elif pose.jaw > 8:                                                  # a snarl: the dark between its teeth
        p.tone(s('mz+nz: 33,18.6 mz: 28.4,19.4 25,18.6 22.4,18.8 jm: 23,18.6 jw: 27,18 30.6,17.6'), 'm')
    p.tidy()
    p.line(s('nz: 34,19.4 mz+nz: 32,18.6 mz: 27.6,18.4 23,19.8 20.8,22' if gapes else
             'nz: 34,20 mz+nz: 32,18.4 mz: 28.4,17.6 25,18 22.6,19.6' if asleep else
             'nz: 34,20 mz+nz: 32,18.4 30.4,18.6 mz: 29,19.8 26.8,19.8 25,18.6 22.4,18.6 20.4,16.4',            # (a snarl)
             closed=False), '1' if asleep else 'm')
    x, z = b['nz'](32, 24.6)
    p.stamp(['..kkk.', 'kkKkkk', 'kkkkkk', '.kkkkk', '..kk..'], round(x), round(z))
    for tag, x in () if asleep else (('mz+nz', 30.5), ('mz', 25.1)):
        fang(p, b[tag](x, 18.4), 3)
    if gapes:
        fang(p, b['jw'](29.6, 14.8), -3)
    near, far = ['.kkk...', 'keEYkk.', '.kEYWEk', '..kkEe.'], ['.kk', 'kYk', 'kEe']
    if pose.eye != 'rest':
        near, far = ['.......', '.444...', 'k4554..', '.kkkkk.'], ['...', '.4.', 'kkk']     # a lit lid over the lashes
    x, z = b['br'](16.4, 30.6)
    p.stamp(near, round(x), round(z), clip=True)
    if pose.eye == 'rest' or pose.head < 6:                             # (shut, with its head up, it is behind the bridge of the nose)
        x, z = b['bf'](26.4, 31.4)
        p.stamp(far, round(x), round(z), clip=True)
    return p


def bowed(cv, pose):
    """Hanging: its crown to us, the ears laid back on the mane, the white of its nose pointing down to its paws."""
    b = landmarks(pose, VIEW, BOWED_MARKS, poses('howl_windup')[3].solve())

    def s(t, closed=True):
        return shape(t, b, 'sk', closed)
    p = Part(cv, 'head')
    p.tip = b['sk'](1.4, 46.4)
    p.fill(s('13.4,37 19.7,45.6! 18.8,32.6'), '3')                                                        # the far ear
    p.tone(s('17,35.6 19.7,45.6! 18.8,32.6'), '2')
    p.tone(s('15.4,37 19,42.6! 17.6,34.6'), 'i')
    p.fill(s('''sk: 1,30 3.2,34.4 8,37 13.6,36.8 18,33.8 br: 20.4,29 cf: 20.8,25.6 21.4,21.4 19.8,18.4 mz: 18.6,16.4 18.4,11.6 nz: 18.2,7 16.6,3.4
      12.4,3 10.2,5.6 mz: 9,10 7.4,14.6 ck: 4.4,10.6! 2.4,16 -3,12.4! -2.8,18 -7.4,17! -3.4,23.6 sk: -.4,27'''), '3')
    p.tone(s('sk: 4,33.6 8,36.8 13.6,36.6 17,33.6 br: 16.6,30.6 13.6,28 12,26 9.6,28 sk: 6,30.4'), '4')
    p.tone(s('sk: 6.4,34.6 9,36.2 13,35.8 br: 14.4,32.6 12,29.4 8.6,31'), '5')
    p.tone(s('br: 1,27 7,27.4 12,24 16,27.4 20.6,28.4 20.4,23.4 14.6,21.4 9.4,21.4 3,22.6'), '2')         # the brow
    p.tone(s('''br: 11,24 14,24 mz: 15.6,20 17.4,18.6 18.6,17 20,14 nz: 20,6 17,2 11,2 8,6 mz: 6.4,14.6 ck: 3.6,8 -4,10
      -9,16 -4.6,20.8 ~2,.8,-2 2,20.4 mz: 8,19'''), 'b')
    p.tone(s('mz: 17,18.8 cf: 19,22.4 23,22 23,16 mz: 19.4,14'), 'a')                                   # the far cheek, in shade
    p.tone(s('br: 11.4,24.4 13.8,24.4 mz: 15.6,18 16.8,12 nz: 17,7 11.6,7 mz: 11,12 11,18'), 'c')
    p.tone(s('br: 12,24 13.2,24 mz: 14.4,17 15,11.6 12.8,11.6 12.2,17'), 'd')
    p.tone(s('ck: -3.4,13.6 1.6,15.4 5,13 mz: 7.4,15.4 9.4,11.4 nz: 10.6,6.4 7,4 mz: 6,11 ck: 3.6,8 -4,10'), 'a')
    p.fill(s('1.6,32.4 1.4,46.4! 9.4,37 6.6,32'), '3')                                                  # the near ear
    p.tone(s('1.6,32.4 1.4,46.4! 4.4,34.6'), '4')
    p.tone(s('4.2,34.4 2.6,42.6! 7.8,36.6'), 'i')
    p.tone(s('5,34.4 3.6,39! 7.2,35.8'), 'j')
    p.tidy()
    p.line(s('nz: 11.4,5.4 mz: 10,9.4 8.4,13.4 7.6,16.6', closed=False), 'm')                           # its near lip
    x, z = b['nz'](11, 8.6)
    p.stamp(['..kkk..', '.kKKkk.', 'kkkkkkk', '.kkkkk.', '..kkk..'], round(x), round(z))
    p.fill([b['mz'](x, z) for x, z in ((10.8, 10.4), (8.6, 10.8), (8.4, 6.6))], 'W')
    for pts in ((3.4, 22), (5, 20.8), (7.6, 20.8), (9.2, 21.8)), ((16, 22.2), (17.6, 21.6), (19.4, 22.6)):
        p.line([b['br'](x, z) for x, z in pts], 'k')                                                    # its eyes, shut
        p.line([b['br'](x, z + 1.3) for x, z in pts[1:-1]], '4')
    return p


def howling(cv, pose):
    """Thrown back: the open mouth to the sky, the throat and the underside of the jaw to us."""
    b = landmarks(pose, VIEW, HOWL_MARKS, howl_pose())

    def s(t, closed=True):
        return shape(t, b, 'sk', closed)
    p = Part(cv, 'head')
    p.fill(collar_line(VIEW, pose, *COLLAR), '2')                       # the neck fills its collar, or the mane shows in it
    p.fill(s('eq: 2,57 -7.6,53.6! -1,49'), '2')
    p.fill(s('nk: 1,37 4,32 12,31 16.4,35 15.6,40 jm: 15,45 ck: 6,48 sk: -1,46'), '3')
    p.fill(s('nk: 8,32 13,30.6 16.6,35 15.8,40 jm: 15.4,45 9,45 nk: 9,40! 6.6,38!'), 'b')
    p.tone(s('nk: 9.4,33 12.6,33 13,40 jm: 11,43 nk: 10.4,37!'), 'c')
    p.fill(s('mz: 12,58 lp: 16.6,62.4 jw: 22,54.6 jm: 17,46 ck: 10,48'), 'm')
    p.fill(s('ck: 10.4,51 jm: 15.4,49.6 jw: 21.4,54.4 23.6,52.6 22.4,49.4 jm: 18.4,45.6 14,43 ck: 9,44'), 'a')
    p.tone(s('jm: 13,49.4 jw: 21,53.6 23.4,52.6 22,51 jm: 16,47.6'), 'b')
    p.tone(s('jm: 13.6,51.4 15.6,50.4 jw: 20.6,54.4 19,56 jm: 15,53.4'), 't')
    p.fill(s('''sk: -2,46 -2.4,51 0,56.4 br: 3.6,60.4 br+mz: 6.4,63.4 nz: 8.6,67.6 11,70 14,69.6 15.4,67 lp: 17,63.4 16,61.4
      lp+mz: 13.4,57 ck: 11,51.4 11.6,46.6! 8.4,47.4 8,42.6! 4.6,45 2.6,41.6! 0,44'''), '3')
    p.tone(s('sk: -2.4,51 0,56.4 br: 3.6,60.4 5.4,60 sk: 4,55 1.4,52.6 ~2,-1.6,-1.6 -1,47'), '4')
    p.tone(s('sk: -.6,54 br: 3,59.4 4,57.4 sk: 2,54'), '5')
    p.tone(s('''br+mz: 5.6,62.6 nz: 8.6,67.6 11,70 14,69.6 15.4,67 lp: 18,63.4 16,61 lp+mz: 13.4,56.6 ck: 11.4,51 12.6,45.6 8,45.6
      ~2,-1.4,1.4 br+ck: 6,54 br+mz: 7.6,59'''), 'b')
    p.tone(s('br+mz: 5.6,62.6 nz: 8.6,67.6 10.6,69.4 11.4,66 mz: 9.6,61.6 8,60'), 'c')
    p.tone(s('nz: 8.2,66.4 10,68.4 mz: 9,63.4 br+mz: 7,63'), 'd')
    p.tidy()
    p.line([b['br'](x, z) for x, z in ((3.6, 55.4), (5.6, 56.4), (7.4, 58.4))], 'o')
    low = (('jw', (19.6, 53.4), (21.6, 54.4), (19.6, 57.6)),) if pose.jaw > 20 else ()          # (half open, the three are a white blot)
    for tag, a, c, tip in (('lp', (13.8, 62), (16, 61.6), (15.6, 57.6)), ('lp+mz', (12.6, 57.6), (14, 58.4), (14.4, 54.6)), *low):
        p.fill([b[tag](*a), b[tag](*c), b[tag](*tip)], 'W')
    x, z = b['nz'](10.4, 72)
    p.stamp(['.kkkk.', 'kkKKkk', 'kkkkkk', '..kkk.'], round(x), round(z))
    return p


def howling_ear(cv, pose):
    """Its near ear, fallen back over the collar."""
    b = landmarks(pose, VIEW, HOWL_MARKS, howl_pose())

    def s(t):
        return shape(t, b, 'eb')
    p = Part(cv, 'ear', soft=cv.mask(s('.6,58 6,54 5,47 1.6,48')))
    p.fill(s('2,54.6 -4,50 -9.4,42.6! -2,43.6 3.4,48.4'), '3')
    p.tone(s('2,54.6 -4,50 -9.4,42.6! -3.4,48'), '4')
    p.tone(s('.4,50.4 -6.4,44.4! 1.4,47'), 'i')
    p.tone(s('-.4,49 -4.6,45.4! .6,47.2'), 'j')
    return p


def body(cv, b):
    p = Part(cv, 'body')

    def s(t):
        return shape(t, b, 'ch')
    p.fill(s('''hp: -25,31 ht: -21,38 -13,41 ht+ct: -4,39.6 ct: 5,41 13,39 ch: 20,33 22,24 19,15 cb: 12,9.6 5,10.6 ~2,-1,-2.2 -3,14
      ~2,-1,-2 cb+hp: -9,18 hp: -16,19 -22,22'''), '3')
    p.tone(s('ht: -21,38 -13,41 ht+ct: -4,39.6 ct: 5,41 8,36 ~2,-2,-1.6 ht+ct: -5,33 ~2,-2,-1.4 ht: -16,34'), '4')
    p.tone(s('ht: -13,41 ht+ct: -4,39.6 ct: 5,41 3,38 ht+ct: -5,36 ht: -12,38'), '5')
    p.tone(s('hp: -14,22 cb+hp: -8,21 cb: 0,18 12,16 20,17 20,8 0,6 cb+hp: -12,14'), '2')
    return p.tidy()


def ruff(cv, pose, at):
    p = Part(cv, 'ruff')
    if pose.head > HOWLS:                                               # the chest thrown out: the whole bib shows
        b = landmarks(pose, VIEW, {'ch': ('chest', 14, 28, 2), 'nk': ('neck', 20, 30, 2)}, howl_pose())
        p.fill(shape('''nk: .4,37 6,33.6 12,32.6 18,35 ch: 20.4,30 19.4,22.4! 17.4,24.4 16,15.6! 13.4,19 11,12.4! 9,18
          5.8,14.6! 5,21 2.4,19.6! 1.6,28''', b, 'ch'), 'b')
        p.tone(shape('nk: 0,37 6,34 11,33 ch: 11.6,26 9.6,19 8.6,20 5.8,14! 4.6,20 2,19! .6,30', b, 'ch'), 'c')
        p.tone(shape('nk: 17,34 21,36 ch: 22,28 19.6,21! 17.2,24 16,14! 15,20 16,27', b, 'ch'), 'a')
        return p.tidy()
    b = steady(pose, under_collar(VIEW, pose, *at))                     # a lowered head leaves what hangs out below the collar

    def s(t):
        return shape(t, b, 'co')
    p.fill(s('''-6,8 -8.4,5.4 -8.8,.6 tip: -9.4,-5.4! co: -6.4,-4.4 tip: -4.4,-8.4! co: -1,-6.4 1,-6
      tip: 4.6,-7.4! co: 6.2,-2 5.2,5 4,8 0,9'''), 'b')
    p.tone(s('-13,8 tip: -13,.6 co: -9.8,1 tip: -9.4,-4 co: -7.6,-2.4 -5.4,-3 -3.6,-1 -5,6'), 'c')
    p.tone(s('-1.8,-1 tip: -2.4,-9 6,-9 co: 7,0'), 'a')
    p.tone(s('-1,1.4 -5,3.6 -8,7.6 -9,13 -9,20 2,17 6,10 5,2'), 'a')                                 # the throat, in shade
    if pose.head < BOWED or pose.felled:                                # and all of it under a hanging head, or one on the ground
        p.remap({'c': 'a', 'b': 'a'})
    return p.tidy()


def throat(cv, b, pose, at):
    """Between its jaw and the collar there is only shade: the tufts of its cheek and its chest would tangle there."""
    b = higher(b, 2, ('ck', 'mz', 'jm'))
    b['co'] = under_collar(VIEW, pose, *at)['co']
    b = steady(pose, b)
    return Part(cv, 'throat').fill(shape('ck: 3,22 mz: 24,20 jm: 22,15 co: 5,4 0,1 -5.4,1.6 -8,2.4 -11,4 -12,9', b, 'ck'), '2')


def crest(fire, face):
    """Behind its ears its crest shows as a flame or not at all: as it walks with its head low, the roots of it cleared the skull
    by a few pixels, crumbs that came and went."""
    px, hd, over = fire.mask.load(), face.mask.load(), {}
    for x in range(int(fire.cv.xy(*face.tip)[0]) + 1, fire.cv.w):         # (in the tip's own column the mane runs down beside it)
        for y in range(fire.cv.h):
            if hd[x, y]:
                break
            if px[x, y]:
                over.setdefault(x, []).append(y)
    if max((len(c) for c in over.values()), default=0) < 5:
        for x, y in ((x, y) for x, c in over.items() for y in c):
            px[x, y] = 0


def draw(pose):
    pose = staged(pose.solve(), bow=90 if pose.head < BOWED else 40, howl=56, tail=36 if pose.head > HOWLS else 90)
    cv, v = canvas(), VIEW
    b = landmarks(pose, v, MARKS)
    howls = pose.head > HOWLS

    def leg(key, r):
        d, on, soft = (HIND, {'hp': b['hp']}, HIND_SOFT) if key[1] == 'h' else (FORE, {'ch': b['ch']}, FORE_SOFT)
        if pose.felled and key == 'lh':                                 # its back slopes to the ground: the far haunch behind it
            on = {'hp': lambda x, z: (b['hp'](x, z)[0], b['hp'](x, z)[1] - 6)}
        name = f'{"near" if r > 0 else "far"} {d.kind}'
        if pose.lies and key == 'lh':
            return None                                                 # behind the near haunch
        if pose.sits and key[1] == 'h':
            return seat(cv, name, SEAT, v, pose, key, r, None if r > 0 else FAR, SEAT_SOFT if r > 0 else None, False,
                        (-7, -.6) if r > 0 else (0, 0))
        j0 = [v.at(x, z, r) for x, z in leg_rest(d.kind)]
        return limb(cv, name, d, j0, v.leg(pose, key, r), on, j0[3],
                    None if r > 0 else FAR, soft if r > 0 else None)

    raised = clamp(pose.bristle, 0, 1)
    dives = .5 * clamp((-8 - pose.chest[2]) / 10, 0, 1) * (1 - raised)

    def burn(x, a):
        """Seen from the front the back is short, and rises behind the head. So the calm fire on it is lower than the ears, and
        two of the crest's five licks are its flames, the others only their roots: five in so short a row are crumbs.
        Bristling, the far licks stay in, or they would stand out over its brow like horns; calm, they are half as long, or a
        lobe of them sticks out beside its ear. As it dives the crest rises, or it would lie along the tail."""
        calm = (1 - raised) * (1 - pose.wind) if a <= 0 else 0
        low = .5 if a else .72 if -1 < x < 5 else .85 if x < -6 else .35
        if low > .5 and pose.bristle < 0:                               # (a breath draws all of it in: these two stay flames)
            low = 1.15
        far = .5 + .5 * raised if a < 0 else 1
        return (1 - (1 - low) * calm) * far, 1 - .8 * raised if -60 < a < 0 else 1, dives - .12 * calm if not a else 0

    mane = sorted(swept(licks(pose, burn), pose, r=1), key=lambda l: l[0][0][2] + l[0][0][0] * .3)
    collar = COLLAR if howls else (98, 214, 3.4, -6.6, 1.22)
    if howls and pose.head < 60:                                        # (half raised, a red scrap of its end showed behind the ear)
        collar = (50, *COLLAR[1:])
    bell = (.6, -3) if howls else (4.6, -8)
    if pose.head < -22:                                                 # the chin is down on it
        collar, bell = (110, 214, 5, -7, 1.1), (6.4, -8.6)
    trunk = body(cv, steady(pose, b))
    tail = docked(tail_part(cv, v, pose), trunk)
    mane = clear_of(tail, v, mane)
    haunch = leg('rh', 6.5)
    parts = [tail, leg('lh', -6.5), leg('lf', -6.5), trunk, haunch]
    fore, bib, fire = leg('rf', 6.5), ruff(cv, pose, collar[2:4]), mane_part(cv, 'mane', v, mane, glow(pose, v, -5), HOT)
    if not pose.sits and not howls:
        rooted(fire, shape('ht: -18,42.4! -12,44.2 ht+ct: -5,43.4 ct: 4,43 14,40 14,33 4,34 ht+ct: -5,33 ht: -12,36', b, 'ct'))
        closed(fire, trunk, haunch)
    flung = pose.rf[1] >= 8                                             # a foreleg in the air comes to us before the chest: under its fur
    parts += [fore, fire, bib] if howls else [bib, fore, fire] if flung else [fore, bib, fire]  # it was a paw without a leg.
    # (a chest thrown out comes before the fire)
    strap = strap_part(cv, v, pose, collar_line(v, pose, 128, 128, *collar[2:], n=1)[0], 236)
    at = collar[2:4]
    collar, bell, face = (collar_part(cv, v, pose, *collar), bell_part(cv, *bell_at(v, pose, *bell), BELL_NEAR),
                          head(cv, b, pose))
    if not howls:
        crest(fire, face)
    parts += [face, strap, collar, howling_ear(cv, pose), bell] if howls else [strap, collar, face, bell] if pose.felled else [
        face] if pose.head < -36 else [throat(cv, b, pose, at), strap, collar, bell, face]       # the jaw hangs over the bell; a tucked one hides the lot,
    # or a red scrap of it shows on the cheek like a wound; a howl bares it, and as it falls the bell is on the ground by its chin
    parts.append(streak_part(cv, v, pose))
    return burning(parts, pose)
