"""The Gloomhound from the side, facing right. Drawn in the rest pose, in x forward and z up."""
from lib.pen import Part

from .drawing import (BELL, FAR, HOWLS, Limb, bell_part, burning, canvas, clear_of, curve, docked, fang, glow, limb, mane_part,
                      seat, shape, strap_part, streak_part, tail_part)
from .fire import HOT, licks, rears, swept
from .skeleton import DEPTH, WIDE, Bones, View, clamp, leg_rest, steady

VIEW = View(0)

HIND = Limb('hind', '''hips: -10,31 th: -7,22.4 sh: -10.6,15 sh+mt: -15.4,10 mt: -15.2,5.6 pw: -12,5 -8.8,2.6 -9.4,0! -19.6,0! mt+pw: -21,3
 mt: -22.6,8 sh+mt: -26,12! sh: -22.4,15 th+sh: -23,19.4 th: -26.6,24 hips: -27.6,29 -24.4,34 -18,36 -12,35.4''', [
    ('4', 'hips: -26,33 -20,36 -12,35.6 -8.6,30 th: -7,22.4 sh: -9.6,16.4 ~2,-2,-1 sh+th: -15,18.6 th: ~2,-2,-2 -21,25 hips: ~2,-2.4,-1.6 -26,29.6'),
    ('5', 'hips: -22,34.4 -17,35.6 -12.6,33.4 th+hips: -10,28.4 th: -10.4,24 ~2,-1.4,-2.4 hips+th: -15,26 hips: ~2,-2,-2 -21,31'),
    ('6', 'hips: -19,34.4 -16,34.8 -13.6,32.4 -14,30! -16.4,30.8 -17,29.4! -19,32.4'),
    ('4', 'sh+mt: -15.4,10 sh: -11.6,14.2 -14,13.6 -17,11.4 mt: -18,6.4 -16,5.8'),
    ('2', 'mt: -23,7.4 -15,7 pw: -11,5.4 -7.6,2.4 -8,-1.4 mt+pw: -23,-1.4'),
    ('3', 'pw: -15.6,5.4 -12,4.9 -9.8,3.2 -12.4,2.8 -16,3.6'),
    ('1', 'pw: -21,1.7 -9,1.5 -7.4,-1.4 -22,-1.4')], [], 'pw: -12.6,.6 -10.6,.6 -8.9,.7')
HIND_SOFT = 'hips: -36,44! -2,44! -4,30 th: -7,25 hips: -13,24 -19,25.6 -25,28 -36,28!'       # where the haunch melts into the back
SEAT = Limb('hind', '''hp: -11.6,1 -8.4,6 -2,8 4,7.4 9,4.6 12.4,-.6 13,-6 toe: 4.4,3.4 8,2 9.6,-.4 9.4,-3! -9,-3! -10.8,-1 hp: -11.4,-8
 -12.4,-4''', [
    ('4', 'hp: -10,2 -7.6,6.4 -2,8.6 4,7.6 9,4 11,-1 ~3,-2,-1.6 2,-4 ~2,-2,-1.4 -8,-3'),
    ('5', 'hp: -7,5.6 -2,7.8 4,6.6 8,2.4 ~3,-1.6,-2 0,-.4 ~2,-1.8,-1 -6,1.6'),
    ('6', 'hp: -4,6.6 0,7.4 3.6,5.4 2.6,3! .6,4.8 -1,2.4! -3,4.6'),
    ('2', 'hp: -13,-6 -8,-7.6 -2,-8.6 4,-8.4 10,-8.6 14,-8 toe: 11,4 12,-5 -13,-5'),
    ('3', 'toe: -5,1.4 0,2 5,1.8 8,-.2 3,-.8 -5,-.8'), ('1', 'toe: -13,-1.8 0,-2 12,-1.8 12,-5 -13,-5')], [],
    'toe: 5.4,-2.4 7.4,-2.4 9.1,-2.3')                                                       # folded under it as it lies
SEAT_SOFT = 'hp: -20,16! 14,16! 11,6 5,4 -1,5 -7,3 -20,4!'

FORE = Limb('fore', '''chest: 19.6,30 ar: 18,22.4 fa+ar: 16,15.4 fa: 14.6,9 pa: 14.6,6.8 pw: 17,6 19.8,3 19.6,0! 8.4,0! pa+pw: 7.6,3 pa: 7.6,7.6
 fa: 6,12 fa+ar: 1.4,16.4! ar: 0,22 chest: 1.6,30 6,37 14,37.6''', [
    ('4', 'chest: 19.6,30 ar: 18,22.4 fa+ar: 16,15.4 fa: 14.6,9 12.4,9 12,14 fa+ar: 10,17.6 ar: ~3,-2.4,-1.6 3,24 chest: ~2,-2,0 4,32 8,37.6 15,37.6'),
    ('5', 'chest: 17,33.4 ar: 16.4,26 fa+ar: 13.8,20 ar: ~2,-1.4,-2 9.6,23.4 ~2,-2,-1.6 chest: 6,29.4 8,34.6 12,36.6'),
    ('6', 'chest: 14,34.6 ar: 14,29.4 12,26.6! 11,29 9.4,28! chest: 9,31.4 11,34.6'),
    ('2', 'pa: 6,9 15.6,9.4 pw: 18.4,6.2 21,2.6 20.6,-1.4 pa+pw: 6,-1.4'),
    ('3', 'pw: 9.4,6.2 16.2,6.4 19,3.8 15.4,3.2 10,4.2'),
    ('1', 'pw: 6.6,1.8 20.4,1.6 21,-1.4 6,-1.4')], [], 'pw: 15.4,.6 17.4,.6 19.2,.7')
FORE_SOFT = 'chest: -8,46! 30,46! 27,28 ar: 21,25 15,25.6 8,27 2,25 chest: -2,28 -8,30!'


def body(cv, b, pose):
    p = Part(cv, 'body')

    def s(t):
        return shape(t, b, 'chest')
    p.fill(s('''hips: -27,31 -21,36 -13,36 hips+chest: -6,34.8 chest: 0,37 8,42 neck: 16,44 24,42 27,32 chest: 23,26 21,20 ~2,1,-3 13,15
      ~3,-1,-2.4 1,15.6 hips+chest: -6,19 ~2,-1,-2 hips: -12,21 -18,21 -25,23'''), '3')
    p.tone(s('''hips: -27,31 -21,36 -13,36 hips+chest: -6,34.8 chest: 0,37 8,42 12,42 9,34 ~3,-2.6,-2 hips+chest: -4,29
      ~2,-2.6,-1.4 hips: -10,30 -18,30 -24,30'''), '4')
    p.tone(s('hips: -13,36 hips+chest: -6,34.8 chest: 0,37 5,40 3,35 ~2,-2,-1.4 hips+chest: -5,31.4 ~1,-2,-1 hips: -11,33'), '5')
    p.tone(s('hips: -14,22 hips+chest: -6,18 chest: 2,14 12,12 18,16 16,19 ~3,-1.4,1.6 4,19.4 ~3,-1.4,1.6 hips+chest: -7,23.4'), '2')
    p.tone(s('chest: 2,13 13,12 17,16 11,16.6 5,16'), '1')
    if pose.lies:                                                       # the belly is on the ground
        p.fill(s('hips: -20,24 -14,15 hips+chest: -4,13.4 chest: 4,12.6 12,13 14,20 0,24'), '2')
        p.tone(s('hips: -16,17 hips+chest: -4,16 chest: 4,15 14,15 14,10 hips: -16,10'), '1')
    elif pose.sits:                                                     # the belly folds down between the legs
        p.fill(s('hips: -10,24 -4,12 hips+chest: 1,7 chest: 5,8 8,20'), '1')
    return p.tidy()


def ruff(cv, b, pose):
    """The pale smoke on its throat and chest: ruffled as it howls, else one bold tuft (three were a comb under the bell)."""
    def s(t):
        return shape(t, b, 'chest')
    p = Part(cv, 'ruff', soft=cv.mask(s('neck: 10,46! 34,46! 30,30 chest: 24,27 16,27 12,30')))
    tufts = '28,21! 25.6,21.6 25.4,16.4! 22.6,17.6 21,12.6! 18.6,16 15.4,14!' if pose.head > HOWLS else '27.6,20.4! 24.6,20 21.6,12! 18,16'
    p.fill(s(f'neck: 18,36 27,34 28,30 chest: 27.4,26 tufts: {tufts} chest: 14,20 14.4,28'), 'b')
    p.tone(s('neck: 22,34 27,33 28,30 chest: 27.4,26 tufts: 27.8,21.6! 25,23 24.6,18! 22,21 chest: 20,27'), 'c')
    p.tone(s('chest: 12,28 18,25 19,20! 17,20.6 16.6,15! 12,16'), 'a')
    return p.tidy()


def collar(cv, b, tucked, pinned):
    """Its near half, a hand's breadth behind the ears: laid back, they cover the top of it."""
    p = Part(cv, 'collar')

    def s(t):
        return shape(t, b, 'neck')
    top, end = ('15,45', '18,44.4') if pinned else ('16.6,48', '19.8,47')
    p.fill(s(f'{top} 13,42.6 12,35.6 ' + ('12.8,30 17.4,30 15.8,35.6' if tucked else
                                          '14,28.6 19.4,23.6 21.8,25.6 17.6,30 15.8,35.6') + f' 16.6,41.6 {end}'), 'R')
    p.tone(s('13,42.6 12,35.6 14,28.6 19.4,23.6 20.2,24.4 15.4,29.4 13.6,35.6 14.6,42'), 'r')
    p.tone(s('16.8,43 15.8,37 16.4,32 15,34 14.8,38 15.6,42.6'), 'q')
    return p


def head(cv, b, pose):
    p = Part(cv, 'head')

    def s(t):
        return shape(t, b, 'head')
    p.fill(s('ear2: 23,43 24,45 29.6,57.6! 32,46 30,43'), '2')
    p.tone(s('ear2: 26.4,47 29.4,55! 30.4,47'), '1')
    if pose.jaw > 0:
        p.fill(s('head: 28,33 44,32.4 jaw: 42.6,30.6 32,30 28,30'), 'm')
    p.fill(s('jaw: 32,33 42.4,31.8 41.8,29.6 37.4,28 31.4,28.2 27.6,30.6'), 'a')
    p.tone(s('jaw: 34,30.6 38,30.4 42,31.4 41.6,29.8 38,29 34,29.4'), 'b')
    if pose.jaw > 14:
        p.tone(s('jaw: 31,31.4 40,31.6 40.6,30.6 34,30.2'), 't')
    p.fill(s('''17,40 18.6,45.6 22,48.6 27,48.8 31,47 33.6,43.2 35,41 40,39.6 44.4,39 46.6,36.8 45.8,33.8 43.4,32.4 38,32 34,31.2 30,28.8
      26,25.6! 24.6,28.6 20,25.8! 19.6,30.4 15.4,29.4! 16.4,34'''), '3')
    p.fill(s('ear: 17.4,44 19,60! 28,47.8 23,43'), '3')
    p.tone(s('ear: 20,46.6 20.6,55.4! 25.2,47.6'), 'i')
    p.tone(s('ear: 21.8,46.6 22.2,51.6! 24.6,47.2'), 'j')
    p.tone(s('ear: 17.4,46 18.8,58.6 20.4,57 19.4,50 20,46'), '4')
    p.tone(s('18,44 22,48.6 27,48.8 31,47 33,43.8 28,43.6 24,45 ~2,-2,-2 18,41'), '4')
    p.tone(s('23,48.6 27,48.8 31,47 32.2,45.2 27,45.8'), '5')
    p.tone(s('''34.4,41.6 40,39.6 44.4,39 46.6,36.8 45.8,33.8 43.4,32.4 38,32 34,31.2 30,28.4 26,25 19.6,25 14.6,29 16.4,31.6
      ~3,-1.2,-3.6 24,35.4 ~1,-1,-2 30,37.4 32.6,39'''), 'b')                                                  # the smoke, back along its jaw
    p.tone(s('35,40.8 40,39.4 44,38.8 44,36.8 39,37.2 35.6,38.6 33,37 30,35.6 ~2,-2.4,-.6 29,32 33,33 36,35.6'), 'c')
    p.tone(s('36,40.4 41,39.2 41,38.2 37,39'), 'd')
    p.tidy()
    asleep = pose.eye == 'asleep'                                       # its lips shut over its teeth
    lips = ((45, 34), (41.4, 32.4), (38, 31.8), (34.6, 32.4), (32, 34)) if asleep else (
        (44, 33), (39, 32.6), (35, 31.8), (32, 32.8), (30.4, 34.6))
    p.line(curve([(*b['head'](x, z), False) for x, z in lips], False), '2' if asleep else 'm')
    p.fill(s('43.4,40.4 46.4,40 47.6,38 46.4,36 44,36.8'), 'k')
    p.stamp(['K'], *b['head'](45, 39.4))
    for x, z, long in () if asleep else ((41.7, 32.8, 3), (38.5, 32.4, 1), (35.1, 31.8, 2)):
        fang(p, b['head'](x, z), long)
    for x, z in ((41.4, 30.6), (37.4, 30.4)) if pose.jaw > 8 else ():
        fang(p, b['jaw'](x, z), -2)
    if pose.eye != 'rest':
        p.tone(s('27.6,41.4 29.4,43.4 32,43.6 33.6,42 30.5,40.4'), '4')         # a lit lid, or the head goes blank
        p.line([b['head'](x, z) for x, z in ((27.4, 41.2), (30.5, 40), (33.4, 41.4))], 'k')
    else:
        p.stamp(['.kkk...', 'keEYkk.', '.kEYWEk', '..kkEe.'], *b['head'](27, 44.4), clip=True)
    return p


def draw(pose):
    pose.solve()
    cv, v, b, f = canvas(), VIEW, Bones(), pose.f
    for t in ('hips', 'chest', 'neck', 'tufts'):
        b[t] = f[t]
    for t in ('head', 'jaw', 'ear', 'ear2'):
        b[t] = (lambda g: lambda x, z: g(x, z - 4))(f[t])                    # (the head was drawn 4 px too high)
    b, skull = steady(pose, b), steady(pose, b, ('head', 31, 42))

    def leg(kind, key, far):
        d, part, soft = (HIND, 'hips', HIND_SOFT) if kind == 'hind' else (FORE, 'chest', FORE_SOFT)
        r, name = -WIDE[kind] if far else WIDE[kind], f'{"far" if far else "near"} {kind}'
        if pose.lies and kind == 'hind':                                # (the near haunch hides the far one)
            return None if far else seat(cv, name, SEAT, v, pose, key, r, None, SEAT_SOFT)
        dz = -DEPTH * r - (5 if far else 0)
        on = {part: lambda x, z: (f[part](x, z)[0], f[part](x, z)[1] + dz)}
        return limb(cv, name, d, leg_rest(kind), v.leg(pose, key, r), on,
                    shade=FAR if far else None, soft=None if far else soft, floor=v.at(0, 0, r)[1])
    calm = 0 if pose.sits else (1 - pose.wind) * clamp(1 - 4 * abs(pose.bristle), 0, 1) * (1 - rears(pose))

    def trim(_, a):                                                     # calm, the lowest licks hang a little and come away along
        return (1 - .1 * calm, 1, -.18 * calm) if a > 80 else (1, 1, 0)         # the haunch, or the mane has the hem of a cape
    mane = sorted(swept(licks(pose, trim), pose, x=-.3, low=.2), key=lambda l: l[0][0][2])        # the far side first
    x, z = f['bell'](20.6, 24.4)
    tucked = pose.head < -30                                            # the bowed head hides the collar's lower end
    tail, trunk = tail_part(cv, v, pose), body(cv, b, pose)
    mane = clear_of(docked(tail_part(cv, v, pose), trunk), v, mane)     # (docked only to measure: this tail's root is behind its haunch)
    parts = [leg('hind', 'lh', True), leg('fore', 'lf', True), tail, trunk,
             leg('hind', 'rh', False), ruff(cv, b, pose), leg('fore', 'rf', False),
             mane_part(cv, 'mane', v, mane, glow(pose, v, -6, 16, 116), HOT), None if tucked else strap_part(cv, v, pose, f['neck'](15.4, 28), 232),
             collar(cv, b, tucked, pose.fold > 50 and not tucked)]
    bell, face = bell_part(cv, x, z + 1, BELL), [head(cv, skull, pose), streak_part(cv, v, pose)]
    return burning(parts + (face if pose.head < -36 else [bell] + face if tucked else face + [bell]), pose)     # chin on bell
