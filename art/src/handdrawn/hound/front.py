"""The Gloomhound facing us. Drawn in the rest pose, across from its middle line and up from the ground."""
import math

from lib.pen import Part, minus

from .drawing import (BELL_NEAR, FAR, HOWLS, Limb, bell_at, bell_part, burning, canvas, collar_line, collar_part, folded, glow, higher, howl_pose,
                      landmarks, limb, mane_part, seat, shape, staged, strap_part, tail_part, under_collar)
from .fire import FACING, UNEVEN, blown, licks, tail_line
from .skeleton import HEAD, View, clamp, leg_rest

VIEW = View(-90)
MARKS = {'hp': ('hips', -16, 30, 0), 'ch': ('chest', 14, 27, 0), 'cb': ('chest', 14, 17, 0), 'bk': ('chest', 4, 38, 0),
         'nk': ('neck', 17, 34, 0), 'tufts': ('tufts', 22, 12, 0), 'sk': ('head', 23, 42, 0), 'br': ('head', 31, 38, 0),
         'ck': ('head', 25, 29, 0), 'mz': ('head', 39, 31, 0), 'nz': ('head', 46, 34, 0), 'eb': ('head', 21, 43, 0),
         'jw': ('jaw', 41, 25.4, 0), 'jm': ('jaw', 33, 27, 0)}
HOWL_MARKS = {'sk': ('head', 22, 43, 0), 'br': ('head', 31, 38, 0), 'ck': ('head', 26, 29, 0), 'mz': ('head', 38, 31, 0),
              'nz': ('head', 46, 34, 0), 'eb': ('head', 21, 43, 0), 'jw': ('jaw', 41, 25.4, 0), 'jm': ('jaw', 33, 26, 0),
              'nk': ('neck', 19, 32, 0)}

# the legs are seen end-on: drawn from the middle of the paw
FORE = Limb('fore', '''ch: -5.4,30 ar: -6.6,23 ar+fa: -5.2,16 fa: -4.4,10 pa: -4.4,4.6 toe: -5.8,1.4 -6,-3 -4.6,-5.6! 4.6,-5.6! 6,-3 5.8,1.4
 pa: 4.4,4.6 fa: 4.4,10 ar+fa: 5.4,16 ar: 6.8,23 ch: 6,30 0,33''', [
    ('4', 'ch: -5,30 ar: -6,23 ar+fa: -4.6,16 fa: -4,10.4 -1,9 ar+fa: ~3,-.4,-2.4 2.4,17 ar: ~2,1,-2 4.6,24 ch: 3.4,30 0,33'),
    ('5', 'ch: -4,29.4 ar: -4.8,23 ar+fa: -3.4,17 ar: ~2,0,-2.4 1.4,22 ch: 1,28.6 -1.6,31'),
    ('6', 'ch: -3,28.6 ar: -3.4,24.4 -1.6,23! -1.2,25.4 ch: -.6,28'),
    ('2', 'fa: -7,7.4 pa: -2.6,8.4 2.6,7 7,8 toe: 8,2 8,-7 -8,-7'),
    ('3', 'toe: -4.6,1.4 -2.4,2.6 2.4,2.6 4.6,1.4 5,-1 3,-1.6 -3,-1.6 -5,-1'),
    ('1', 'toe: -8,-4.6 8,-4.6 8,-8 -8,-8')],
    [('o', 'toe: -3,-2.4 -3,-5.5'), ('o', 'toe: .1,-1.8 .1,-5.5'), ('o', 'toe: 3.2,-2.4 3.2,-5.5')],
    'toe: -4.4,-4.6 -1.4,-4.6 1.6,-4.6 4.6,-4.6')
HIND = Limb('hind', '''hp: -5,27 th: -5.6,23 sh: -4.6,18.6 mt: -3.8,14 toe: -5.4,10.6 -5.6,6.8 -4.4,4.6! 4.4,4.6! 5.6,6.8 5.4,10.6
 mt: 3.8,14 sh: 4.4,18.6 th: 4.6,23 hp: 3,27''', [
    ('4', 'hp: -5,33 th: -6,27 sh: -4,21 ~3,-.6,-2 3,22 hp: 4,31'), ('2', 'mt: -7,15.4 7,15.4 toe: 8,10 8,3 -8,3'),
    ('3', 'toe: -4.4,10.8 -2,12 2,12 4.4,10.8 4.6,8.8 -4.6,8.8'), ('1', 'toe: -8,6.6 8,6.6 8,2 -8,2')],
    [('1', 'toe: -2.9,8.4 -2.9,4.6'), ('1', 'toe: .1,8.8 .1,4.6'), ('1', 'toe: 3.1,8.4 3.1,4.6')],
    'toe: -4.2,5.6 -1.4,5.6 1.6,5.6 4.4,5.6')
SEAT = Limb('hind', '''hp: -6,6 -1,9.6 4.4,8.4 8.4,3.6 9.4,-3 7.6,-9 toe: 5.6,2 5.8,-1 4.6,-3.4! -4.6,-3.4! -5.6,-1 -5,2 hp: -7,-8''', [
    ('4', 'hp: -5,6 -1,9 4,8 7.6,3.6 8,0 ~3,-1.6,-1.6 1,-2 ~2,-1.4,-2 -5,2'),
    ('5', 'hp: -1,8 3.4,7.4 6.4,3.6 ~2,-1.4,-1.6 1,2.4 ~1,-1,-2 -1.4,5'), ('2', 'hp: -9,-6 10,-5 9,-11 toe: 8,3 8,-5 -8,-5'),
    ('3', 'toe: -4.4,.8 -2,1.8 2,1.8 4.4,.8 4.6,-1.2 -4.6,-1.2'), ('1', 'toe: -8,-1.8 8,-1.8 8,-5 -8,-5')], [],
    'toe: -3,-2.6 0,-2.6 3,-2.6')                                       # its haunches, to both sides of it as it lies
# sitting up, the thighs bulge out past the forelegs, a hind paw beside each forepaw: the light falls on each of them by itself
SIT = Limb('hind', '''hp: -6,3 0,4.6 5,3.6 8.8,-.6 10.8,-5.6 10.8,-9.4 9,-12.8 toe: 4.8,2.8 6.4,.8 6.2,-1.8 4.8,-3.6! -4.6,-3.6! -5.6,-1
 hp: -7,-10''', [
    ('2', 'hp: -9,7 13,7 14,-24 -9,-24'),
    ('2', 'toe: -5,2.6 6.6,2.6 6.6,-2 -5,-2'), ('3', 'toe: -1.6,1.8 1.4,2.4 4,1.8 5,.4 4.6,-.6 -1.6,-.6'),
    ('1', 'toe: -8,-2 8,-2 8,-5 -8,-5')],
    [('o', 'toe: .4,-.6 .4,-3.5'), ('o', 'toe: 3.4,-.6 3.4,-3.5')], 'toe: 1.8,-2.6 4.8,-2.4')
SIT_LIT = [('1', 'hp: 1,-4 4.4,-7 7.6,-10.4 10,-13 11,-20 -3,-20'),
           ('3', 'hp: 3,4 -4.6,3.8 -8.6,-.6 -10.6,-5.6 -10.4,-9.4 ~2,1.2,-1.6 -6.4,-6.4 ~1,1,-1.6 -3,-3'),
           ('4', 'hp: -2,3.6 -6,2.4 -8.4,-1.4 -9.4,-5 -9.2,-7 ~2,1.4,-1.2 -5.6,-2.4 ~1,1,-1.4 -3,1')], [
          ('1', 'hp: 13,-1 10.4,-3.6 8.6,-7.4 5.4,-10 1,-11 -3,-20 13,-20'),
          ('3', 'hp: 1,5 5,3.4 7.6,.2 8,-2.4 ~2,-.8,-1.6 4,-5.4 ~1,-1,-1.6 1,-3')]


def body(cv, b, lies):
    def s(t):
        return shape(t, b, 'ch', sym=True)
    p = Part(cv, 'body')
    if lies:                                                            # its back, away from us to the rump
        p.fill(s('hp: 0,43 5,42.4 9,38 9,30 bk: 9,30 0,30'), '2')
        p.tone(s('hp: 0,43 4,42 5.6,38 bk: 4,32 0,30'), '3')
    p.fill(s('bk: 0,41 7,39 ch+bk: 12,33 ch: 14,26 12.6,18 cb: 8,12 3,8.6 0,8.4'), '3')
    p.tone(s('cb: 0,18 6,17 12,20 12,8 0,8'), '2')
    p.tone(s('cb: 0,13 5,13 8,14 8,8 0,8'), '1')
    return p.tidy()


def belly(cv, b):
    """From its chest down to its hips: only as it rears up at us does it show, or its hind legs would stand there alone."""
    def s(t):
        return shape(t, b, 'cb', sym=True)
    p = Part(cv, 'belly', soft=cv.mask(s('hp: 0,27 14,27 14,10 0,10')))
    p.fill(s('cb: 0,16 8,16 hp: 8.6,25 7,20.6 3.4,19 0,20.4'), '2')
    p.tone(s('cb: 0,16 4.6,16 hp: 4,24 2,19 0,19'), '1')
    return p


def ruff(cv, b):
    p = Part(cv, 'ruff')
    p.fill(shape('nk: 0,24 8,22 ch: 11.4,18 tufts: 13.4,12! 9.4,13 9,7! 5.6,9 3.8,3.4! 0,6', b, 'ch', sym=True), 'b')
    p.tone(shape('nk: -8,22 -3,20 ch: -3.4,9 -5.4,10 -8.4,8.6! -8.6,13.6 -12.6,13! -10.6,18', b, 'ch'), 'c')
    p.tone(shape('cb: 0,9 3.4,7.4 5,10 7,8.6 9,4 3,1 0,1', b, 'cb', sym=True), 'a')
    return p.tidy()


def bib(cv, pose):
    """The white chest as a lowered head leaves it: two tufts to a side of the bell, the throat above them in shade."""
    b = under_collar(VIEW, pose, 0, -9.6)
    p = Part(cv, 'ruff')
    p.fill(shape('co: 0,19 7,18 10,12 12.6,6.4 tip: 12,1.6! co: 9.6,1.4 tip: 8,-4.6! co: 5.4,-2.4 tip: 3.4,-7! co: 0,-5', b, 'co',
                 sym=True), 'b')
    p.tone(shape('co: -13,7 tip: -12.4,2 co: -9.6,2.4 tip: -8.2,-2.6 co: -6,-1 -4.4,1 -4,9', b, 'co'), 'c')
    for t in ('co: 0,0 4.6,-1 tip: 4.4,-7.4 0,-7.4', 'co: 0,3 6,4.4 11,10 11,19 0,20'):
        p.tone(shape(t, b, 'co', sym=True), 'a')
    return p.tidy()


def _dropped(f, by):
    return lambda x, z: (f(x, z)[0], f(x, z)[1] - by)


def _nearer(bones, k, tags):
    """The head comes at us: drawn bigger by k about its middle."""
    cx, cz = bones['br'](0, 28)
    for t in tags:
        bones[t] = (lambda f: lambda x, z: (cx + (f(x, z)[0] - cx) * k, cz + (f(x, z)[1] - cz) * k))(bones[t])


def head(cv, b, pose):
    if pose.head > HOWLS:
        return howling(cv, pose)
    tags = ('sk', 'br', 'ck', 'mz', 'nz', 'eb', 'er', 'ei', 'jw', 'jm')
    back = max(pose.fold, -3) / 60                                      # laid back, its ears point out to the sides, and their
    b['er'] = folded(b['eb'], back, 8.4, -12.4)                         # inner roots come down off the crown (tipped forward they
    b['ei'] = folded(b['eb'], max(0, back), 5.6, -1.6)                  # would only grow, a hare's)
    settles = .4 * min(0, b['mz'](0, 9.6)[1] + 3.5) if pose.lies else 0             # lying, its chin sinks in between its paws
    b = higher(b, 3 + settles, tags)                                    # (the head was drawn 3 px too low)
    gape = 11 * math.sin(math.radians(min(78, pose.jaw * 1.5)))         # seen end-on, a jaw opens straight down
    b['jw'], b['jm'] = _dropped(b['mz'], gape), _dropped(b['mz'], gape * .45)
    _nearer(b, 1 + clamp(pose.head_at[0] - HEAD[0], 0, 20) * .009, tags)

    def s(t, closed=True):
        return shape(t, b, 'br', closed)

    def sym(t):
        return shape(t, b, 'br', sym=True)
    p = Part(cv, 'head')
    for side in (False, True):
        def ear(t):
            return shape(t, b, 'eb', flip=side)
        p.fill(ear('ei: 2.4,36 er: 10.4,52.4! eb: 13,33 10,30'), '3')
        p.tone(ear('ei: 2.4,36 er: 10.4,52.4! ei: 6.4,37'), '4' if side else '2')
        p.tone(ear('ei: 5.6,36.6 er: 10,48! eb: 11,34'), 'i')
        p.tone(ear('ei: 6.6,36 er: 9.8,43.4! eb: 10,34'), 'j')
    # the lower jaw and the inside of the mouth; shut or snarling, the chin is tucked up between the flews
    shut, asleep = pose.jaw < 14, pose.eye == 'asleep'                 # (at the gallop's widest it still snarls)
    if not shut:                                                        # its throat, in the shade beside the jaw: a raised
        p.fill(sym('mz: 0,20 9,20 ck: 13.4,18 12.6,14.2 mz: 9.4,12.6 6.4,11.4 0,11.4'), '2')       # head shows it to the collar
    if pose.head > 12:
        b['co'] = under_collar(VIEW, pose, 0, -7.6)['co']
        p.fill(sym('ck: 0,20 13.6,19 13,15.6 co: 11,9.6 6,4 0,3'), '2')
    p.fill(sym('mz: 0,19 4.6,17 jm: 4.6,13.4 jw: 3.8,11 2.4,9.8 0,9.6' if shut else
               'mz: 0,19 7,18 jm: 7.4,15.6 jw: 5.4,12.6 3.4,10.8 0,10.4'), 'a')
    p.tone(sym('jw: 0,11.6 2.4,11.6 2.2,10.2 0,9.9' if shut else 'jw: 0,12.4 3.4,12.6 3,11.2 0,10.8'), 'b')
    # the skull, the cheeks, the muzzle
    p.fill(sym(('sk: 0,40.6 4,39.8 7.6,37.6 9.8,34.4 br+sk: 11,31' if back > .4 else 'sk: 0,39.4 5,39.2 9.6,36.4 br+sk: 11.6,32')
               + ' ck: 14.4,28.6 18.8,22! 15,22.6 16.6,16.8! 12.8,18.4 ' + (
        '12.8,13.8! mz: 8.4,16.6 7.6,14.4 6.2,12.6 4.6,12.8 2.6,14.6 0,15.4' if shut else
        '12.8,13.8! mz: 8,18.2 6.6,16.2 4.4,14.8 0,14.4')), '3')
    p.tone(sym('sk: 0,39.4 5,39 8,37 br+sk: 7,34.6 4,33.6 2.6,31.6 0,31'), '4')
    p.tone(s('sk: -6.4,38 -1,39 3,38 br+sk: 0,35.4 -3,36 -5.6,35.4'), '5')
    p.tone(sym('br: 0,33 1.6,31.4 5,33 10.8,36.4 11.8,31 7,28 2.4,28 0,30'), '2')                     # the brow
    p.tone(sym('br: 0,31.4 1.8,30.6 br+mz: 2.6,27.6 4,25.8 ck: 7.4,25.4 ~2,.6,-2 12.4,25.6 21,25.6 '
               + ('17,16 mz: 0,15' if pose.head > 16 else '17,12 mz: 0,12')), 'b')
    p.tone(sym('br: 0,30.4 1.2,29.4 br+mz: 1.8,26.6 mz: 3.6,24 nz+mz: 4.6,21.6 nz: 2.6,20 0,20'), 'c')
    p.tone(s('br+mz: -1.4,27.4 .6,27.4 nz: 1.6,23.4 -2,23.4'), 'd')
    if pose.head > -12:
        p.tone(sym('mz: 0,16.4 2.4,15.8 4.2,14.4 5.8,14 7,15 ck: 8.8,17.6 11,19.8 16,19.4 15,12 mz: 7,10 0,12' if shut else
                   'mz: 0,15.6 4,16 7,17.6 ck: 8.6,19.4 11,20.6 16,19.4 15,12 mz: 9,10 0,10'), 'a')
    if pose.jaw > 8:                                                    # its mouth opens right under the lip, its fangs in the dark
        p.tone(sym('mz: 0,16.4 2.2,15.2 3.6,14 jw: 3,14.6 1.6,15.2 0,15.4' if shut else
                   'mz: 0,16.4 2.6,15.4 5.4,16.2 6.8,17.8 jm: 6.2,14.8 jw: 4.4,13.2 0,12.6'), 'm')
    if not shut:
        p.tone(sym('jm: 0,14.4 jm+jw: 2.6,14.8 jw: 2.6,13.4 0,12.8'), 't')
        p.tone(sym('jm: 0,14.8 1.2,14.6 jw: 1,13.6 0,13.2'), 'M')
    p.tidy()
    x, z = b['nz'](0, 22.4)
    p.stamp(['.kkkkk.', 'kkKKkkk', 'kkkkkkk', '.kkkkk.', '..kkk..'], round(x) - 3.5 + .01, round(z))
    lips = '1' if asleep else 'm'
    p.line(s('nz: 0,18 mz: 0,16.6', closed=False), lips)
    for k in (1, -1):
        p.line(shape('mz: 0,16.4 2.2,15.2 4.2,13.4 6,12.8 7.6,14' if shut else 'mz: 0,16.4 2.6,15.4 5.4,16.2 7.4,18.4', b, 'mz', False,
                     flip=k < 0), lips)
    lip = 14.4 if shut else 15.8
    for k in () if asleep else (1, -1):                                 # the fangs
        p.fill([b['mz'](k * 3.6 - 1, lip), b['mz'](k * 3.6 + 1, lip), b['mz'](k * 3.6, lip - 3.6)], 'W')
        if not shut:
            p.fill([b['jw'](k * 3.6 - .9, 12.6), b['jw'](k * 3.6 + .9, 12.6), b['jw'](k * 3.6, 15.6)], 'W')
    # the eyes: embers under a heavy brow
    x, z = b['br'](0, 31)
    eye = ['kk.....', 'keYk...', 'keWYkk.', '.kEEYek', '..kkEek']
    if pose.eye != 'rest':
        eye = ['.......', '.44....', 'k4444..', '.kkk44.', '....kkk']
    p.stamp(eye, round(x) - 10, round(z), clip=True)
    p.stamp([r[::-1] for r in eye], round(x) + 3, round(z), clip=True)
    return p


def howling(cv, pose):
    """Thrown back: the open mouth to the sky, the throat to us, the ears fallen behind."""
    b = landmarks(pose, VIEW, HOWL_MARKS, howl_pose())

    def s(t, closed=True):
        return shape(t, b, 'sk', closed)

    def sym(t):
        return shape(t, b, 'sk', sym=True)
    p = Part(cv, 'head')
    for side in (False, True):
        def ear(t):
            return shape(t, b, 'eb', flip=side)
        p.fill(ear('5.4,56 17,50.6! 8,48'), '2')
        p.tone(ear('8,54 12,53 16,51! 12,49.8 8.6,49.4'), 'i')
    p.fill(sym('eb: 0,57.4 4,57.2 7.4,55 9,50 0,48'), '3')              # the skull, till the muzzle covers it
    p.tone(s('eb: -5.4,55 -3,57 0,57.6 3.4,56.4 4,54.4 1.6,53 -2.4,52.4'), '4')
    p.fill(sym('nk: 0,30 6,31 10,36.6 9.6,43 ck: 8.4,48 0,50'), '3')
    p.fill(sym('nk: 0,29 5,31.4 7.4,38 6.4,44 ck: 5.4,48 0,50'), 'b')
    p.tone(s('nk: -5.6,38 -4.6,44 0,46 1,40 -1.6,36! -3,40 -4.4,34!'), 'c')
    p.tone(sym('jm: 0,46 5,46.6 7.4,47 nk: 7.6,43 3,42.6 0,43.4'), 'a')
    p.fill(sym('''nz: 0,67.4 3,66.8 4.4,64 nz+mz: 5.4,60.4 br: 6.6,57.6 br+ck: 9.6,55.4 ck: 11,52.4 14,48.8! 10.8,48.8 11.6,44.8!
      8.4,46 jm: 5,44.6 0,44'''), '3')
    for side in (False, True):
        p.tone(shape('br: 5.6,60 8.4,56.6 10.4,53 8.6,52.4 6,55', b, 'sk', flip=side), '4')
    p.tone(sym('nz: 0,67.4 3,66.8 4.6,64 nz+mz: 5.4,60 br+ck: 6.6,55 ck: 8.6,52.4 9,49 10,45.4 jm: 6,44 0,43.6'), 'b')
    p.tone(s('nz: -4.6,64 nz+mz: -5.2,60 br+ck: -6.2,55 ck: -7,51 -5,51 mz: -4.4,57 nz+mz: -3.6,62'), 'c')
    p.tone(sym('jm: 0,46.6 4.4,47.6 ck: 8,49 8,45 jm: 5,43.6 0,43'), 'a')
    p.fill(sym('nz+mz: 0,62.6 2.6,62 mz: 4,58 mz+jw: 4.2,53.6 jw: 3.2,49.4 0,48.2'), 'm')
    p.tone(sym('mz+jw: 0,55 2.2,54 jw: 2.4,50.4 0,49.2'), 't')
    p.tone(sym('mz+jw: 0,56.6 1.6,55.8 2.6,53 1.2,54.6 0,55'), 'M')
    p.tidy()
    for k in (1, -1):
        p.fill([b['nz+mz'](k * 1.6, 62), b['nz+mz'](k * 3.4, 61), b['mz'](k * 2.9, 57.4)], 'W')
        p.fill([b['jw'](k * 1.7, 48.8), b['jw'](k * 3.3, 49.6), b['jw'](k * 2.7, 52.6)], 'W')
        p.line([b['br'](k * x, z) for x, z in ((5.8, 58.4), (7.4, 57.4), (8.8, 55.4))], 'o')
    x, z = b['nz'](0, 69)
    p.stamp(['..kkk..', '.kKKkk.', 'kkkkkkk', '.kk.kk.'], round(x) - 3.5 + .01, round(z))
    return p


SWING = (-66, 14), (0, 84)                          # its tail, as he stands and as he walks (fire.tail_line)
STRAP_AT = 134                                      # how far round its collar the loose end hangs


def tail_aside(pose, cheek):
    """Its body would hide the tail: how far aside and down it is drawn, to come out past its flank. When he moves, it is no
    higher than the corner of his cheek: with his rump in the air it was a wing at his ear."""
    if pose.swing[0] == 2:                                          # (it swings across behind him, and out on his other side)
        return -11 * pose.swing[1] * abs(pose.swing[1]), -22
    down = -6 if pose.sits else -22
    return 11, down if pose.swing[0] else min(down, cheek - VIEW.at(*tail_line(pose)[0])[1])


def draw(pose):
    pose.solve()
    planned, pose = pose, staged(pose, bow=18, ears=66, tail=30 if pose.head > HOWLS or pose.rises else 10, wag=42, curl=66,
                                 low=('rf', 'lf') if pose.bites else ())        # (at a gallop its hind paws show under them)
    cv, v = canvas(), VIEW
    b = landmarks(pose, v, MARKS)
    lifted = clamp(pose.head / 60, 0, 1) if pose.head > HOWLS else 0.0          # the chin off the collar

    def leg(key, r):
        if pose.sits and not pose.lies and key[1] == 'h':
            d = SIT._replace(tones=SIT.tones[:1] + SIT_LIT[r < 0] + SIT.tones[1:])
            return seat(cv, 'right hind' if r > 0 else 'left hind', d, v, pose, key, r, None, None, r > 0, (math.copysign(6.6, -r), 0))
        if pose.lies and key[1] == 'h':
            return seat(cv, 'right hind' if r > 0 else 'left hind', SEAT, v, pose, key, r, FAR, None, r > 0)
        d, on, far = (HIND, {'hp': b['hp']}, True) if key[1] == 'h' else (FORE, {'ch': b['ch']}, False)
        j0 = [v.at(x, z, r) for x, z in leg_rest(d.kind)]
        side = 'right' if r > 0 else 'left'
        if not far:                                                             # a pounce spreads its paws, and lying down,
            r += math.copysign(2.6 if pose.lies else clamp((getattr(planned, key)[1] - 6) * .3, 0, 5), r)      # with its head on them
        return limb(cv, f'{side} {d.kind}', d, j0, v.leg(pose, key, r), on, (j0[3][0], 0), FAR if far else None, flip=r > 0)

    raised = clamp(pose.bristle, 0, 1)

    def burn(x, a):
        # calm, its ears stand out of the fire; in a rage the fire stands up round them. A raised head, and a howl, hide the crest
        low = .5 if lifted else .8 if pose.head > 16 else 1 - .24 * (1 - raised) * (1 - pose.wind)
        k = UNEVEN[a] * (low if not a else 1) * (.8 + .45 * raised)
        if pose.lies:                                                           # dying down, it gutters low behind the head: as
            return k * (1 if abs(a) < 60 else .6), 1 if abs(a) < 60 else .5, .5         # wide as the head it is the brim of a hat
        if lifted:                                                              # spread as wide as that it would be wings
            return k * (1.1 - .003 * abs(a)), 1 - (.8 - .0036 * abs(a)) * lifted, .66 * lifted
        up = max(0, -1.4 * pose.bristle)
        down = clamp(-pose.chest[2] / 10, 0, 1) * (1 - raised)                  # leaning down to us, or in full flight, the
        flat = max(down, clamp((pose.wind - .75) / .25, 0, 1))                  # crest alone would stand on its head like a
        rears = clamp(pose.chest[2] / 14, 0, 1) * pose.wind                     # party hat: it is low, among the others.
        if not a:                                                               # As it springs up at us the skull would hide the
            return (k * (1 + .1 * pose.wind - .4 * flat + .5 * rears), 1,       # fire that streams away behind it, but for a
                    .35 * pose.wind * (1 - down) + up + .25 * rears)            # smooth rim: it stands up, a ragged crown
        # its speed lays the crest out of sight behind the skull, and leaves the two by the ears: a pair of horns
        return k * (1 - .3 * pose.wind * (abs(a) < 60) * (1 - down) + .3 * rears), 1, up + .25 * rears
    mane = [blown(pose, q, 1.2, .5) for q in sorted(licks(pose, burn, FACING), key=lambda l: l[0][0][0])]   # the shoulders' first
    hang = 24 if pose.swing[0] == 2 else -6 if pose.sits else -6 + 44 * raised  # in a rage it is held out flat, and lower,
    cheek = b['ck'](16.6, 16.8)[1] - (0 if pose.lies else (6 + 36 * pose.wind) * raised)        # clear of the mane's fire
    tail = tail_part(cv, v, pose, -1.9 / (1 - .5 * pose.wind), hang, False, 0, *tail_aside(pose, cheek), arcs=SWING, late=.8)
    hind = 9.4 if pose.sits else 7.4                                            # (standing, a pixel of them beside the forelegs
    parts = [tail, leg('rh', hind), leg('lh', -hind),                         # was two outlines side by side: a black bar)
             None if pose.sits else belly(cv, b), body(cv, b, pose.lies),
             leg('rf', 7.6), leg('lf', -7.6), mane_part(cv, 'mane', v, mane, glow(pose, v), (0, 50, -50)),
             ruff(cv, b) if lifted else bib(cv, pose)]
    laid = 0, -7.6 + 5 * lifted, 1.42 - .3 * lifted
    side = 76 if lifted else 116                                                # its ends go up under the ruff of the cheeks
    collar = collar_part(cv, v, pose, side, 360 - side, *laid)
    hidden = pose.felled and not pose.lies                                      # as it crashes its head is down over the collar
    strap = None if hidden else strap_part(cv, v, pose, collar_line(v, pose, STRAP_AT, STRAP_AT, *laid, n=1)[0], 222)
    x, z = bell_at(v, pose, 0, -8.6 + 5 * lifted)
    bell = bell_part(cv, x, z, BELL_NEAR)
    face = head(cv, b, pose)                                                    # the jaw hangs over the bell; a howl bares it
    if not lifted:                                                              # (below the chin its rim alone is a gold bar:
        for low in (0, 1, 2):                                                   # it hangs a little lower there, and under the
            bell = bell_part(cv, x, z - low, BELL_NEAR)                         # open jaws not at all)
            box = minus(bell.mask, face.mask).getbbox() or (0, 0, 0, 0)
            if box[3] - box[1] > 5:
                break
        if box[3] - box[1] < 5:
            bell = None
    parts += [face, strap, collar, bell] if lifted else [strap, collar, bell, face]
    return burning(parts, pose)
