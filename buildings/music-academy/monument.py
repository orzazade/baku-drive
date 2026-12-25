"""The bronze monument of the composer Uzeyir Hajibeyov before the stairs: seated on a plain chair, papers on his lap, his chin on his fist, on a block of
polished red-brown granite with a bowed front. Sculpted by eye after three photographs. Local axes: u right, d towards the viewer, z up."""
import numpy as np
from math import sin, cos, pi
import mason as m, painted as P, carve as c, figure
import clothes as k, letters
from figure import limb, bend, block, egg, cloth, head, hand, turn
from mason import at, box, boxes
from shape import MONUMENT

GRANITE, SLAB, BRONZE, LETTER = np.array([.150, .078, .062]), np.array([.045, .035, .033]), np.array([.085, .070, .058]), np.array([.40, .27, .11])
FOOT, TOP, SCALE = .34, 2.95, 2.06
LIFT = .42                                           # the kit's clothes are cut for a standing person: here the ground lies so much higher


def shoe(b, x, y, z, out, pitch=0.): t = np.array([sin(out), cos(out), 0]); b.add(limb(np.array([x, y - .05, z + .055]) - t*.02, np.array([x, y, z + .040 - pitch]) + t*.190, .052, .042), .03); b.add(block((x + t[0]*.07, y + t[1]*.07, z + .010), (.050, .155, .014), turn(out, -pitch), .008), .01)
def figure_():
    b = k.clay((-.62, -.42, LIFT - .02), (.62, 1.06, 1.72), .0112); h = k.clay((-.50, -.20, .90), (.52, .72, 1.75), .0068)
    shoe(b, -.13, .60, LIFT, -.12); shoe(b, .20, .36, LIFT, .25)
    for i, (hip, knee, foot) in enumerate((((-.10, .02, .955), (-.135, .48, .990), (-.13, .60, LIFT + .14)), ((.11, .02, .945), (.175, .50, .930), (.20, .35, LIFT + .14)))):
        b.add(limb(hip, knee, .112, .086, .024, 2.6, seed=i + 2), .05); b.add(limb(knee, foot, .086, .078, .028, 3.4, seed=i + 6), .04); f = np.array(foot); b.add(limb(f, f - [0, .0, .035], .083, .088, .010, 1.5, seed=i + 9), .02); q = np.array(knee); b.add(bend([q + [0, .075, .03], (q + f)/2 + [0, .080, 0], f + [0, .080, 0]], .014)[0], .04); b.add(limb(q + [0, .07, 0], f + [0, .082, 0], .013), .05)
    b.add(cloth([(z, x, y - .010, a, c_) for z, x, y, a, c_ in k.CHEST], ((6, .006, .003, .6),), seed=3), .012); k.coat(b, .88, wide=.99, folds=.010, seed=21)
    for e in (-1, 1):                                 # lapels, collar, flaps
        b.add(block((e*.060, .136, 1.330), (.044, .009, .120), turn(e*.40, .12, e*.30), .005), .006); b.add(block((e*.072, .098, 1.462), (.040, .010, .030), turn(e*.60, .40, e*.50), .005), .008); b.add(limb((e*.004, .160, 1.215), (0, .155, .98), .007), .006)
    b.add(limb((0, .118, 1.435), (0, .146, 1.25), .017, .024), .005); [b.add(egg((.02, .166, z), .012), .004) for z in (1.16, 1.05)]
    b.add(k.drape([(.60, -.235, .16, .060, .185), (.80, -.225, .14, .060, .190), (1.02, -.195, .06, .055, .150)], ((7, .020, .008, .8),), seed=5), .03); b.add(k.drape([(.66, .255, .12, .050, .160), (.98, .215, .06, .055, .150)], ((6, .016, .006, .8),), seed=9), .03)          # the coat hangs over both edges of the seat
    b.add(k.drape([(.86, .0, .30, .150, .120), (1.0, .0, .22, .160, .120)], ((5, .010, .006, .5),), seed=4), .05)
    A = ((-.215, -.02, 1.39), (-.345, .05, 1.135), (-.165, .270, 1.115)); B = ((.215, -.02, 1.39), (.350, .190, 1.140), (.160, .240, 1.375))
    k.sleeve(b, A, seed=11, creases=.024); k.sleeve(b, B, seed=18, creases=.024); hand(h, A[2], (.75, .55, -.15), (.1, -.2, -1), .186, .55, .10, -1); hand(h, B[2], (-.70, -.10, .62), (-.35, -.5, -.6), .186, 1.15, .03, 1)
    q = turn(-.22, -.12, .05); h.add(block((-.06, .385, 1.052), (.185, .135, .008), q, .004), .004); h.add(block((-.075, .390, 1.068), (.170, .130, .006), turn(-.12, -.10, .09), .004), .003); h.add(block((-.05, .385, 1.080), (.165, .125, .005), turn(-.30, -.13, .02), .003), .003); h.add(block((.235, .42, 1.035), (.055, .105, .015), turn(.2, -.05, .05), .005), .004)
    f = k.clay((-.24, -.26, 1.34), (.24, .34, 2.04), .0056); head((0, .055, 1.495), .288, f, look=(.12, -.30, .02), hair=k.wavy(.96, .345, .13), brow=1.15)
    return [b.skin(20000), h.skin(9000), f.skin(9500)]


def chair():
    """Square posts, boards, a bent back rail."""
    s = SCALE; B = lambda u0, u1, d0, d1, z0, z1: box(u0*s, u1*s, d0*s, d1*s, TOP + (z0 - LIFT)*s, TOP + (z1 - LIFT)*s, mat='HeroBronze', tone=BRONZE*.9, bevel=.018)
    for e in (-1, 1):
        for d, z in ((-.27, 1.31), (.30, 1.05)): B(e*.315 - .034, e*.315 + .034, d - .034, d + .034, LIFT - .003, z)
        B(e*.315 - .042, e*.315 + .042, -.31, .36, 1.045, 1.090); B(e*.315 - .022, e*.315 + .022, -.24, .27, .74, .84); B(e*.315 - .020, e*.315 + .020, -.02, .04, .82, 1.05)
    B(-.30, .30, -.29, .31, .785, .835); B(-.29, .29, .285, .325, .72, .80); B(-.29, .29, -.295, -.250, .72, .80); [B(x - .03, x + .03, -.290, -.255, .82, 1.25) for x in (-.16, 0, .16)]
    m.tube([(x*s, (-.265 - .055*(1 - (x/.34)**2))*s, TOP + (1.27 - LIFT)*s) for x in np.linspace(-.345, .345, 9)], .050*s, 8, 'HeroBronze', BRONZE*.95)


tau_, FRONT, STEM, BOW, WIDE = 2*pi, -.74, .34, .35, 1.04
def plan(o=0.):
    """The block from above: straight sides, a narrow set-back, then a bow."""
    a = [(cos(t), sin(t)) for t in np.linspace(pi, tau_, 25)]; p = [(-.84, 1.0), (-.84, FRONT), (-.70, FRONT)] + [(.70*x, FRONT - STEM + BOW*y) for x, y in a] + [(.70, FRONT), (.84, FRONT), (.84, 1.0)]; return [tuple(q) for q in c.inset(c.closed(np.array(p)*WIDE), o)]
def monument():
    x, y = MONUMENT; T = GRANITE
    for r, z0, z1 in ((3.05, -3., .165), (2.55, .10, .335)):
        o = [(x + a*r*.94, y + b*r) for a, b in ((-1, .72), (-1, -.72), (-.72, -1), (.72, -1), (1, -.72), (1, .72), (.72, 1), (-.72, 1))]; P.skin(o, [(-.02, z0, T*.8), (-.02, z1 - .04, T*.8), (0, z1 - .036, T), (0, z1 - .010, T*1.1), (-.010, z1, T*1.1)], closed=True, mat='HeroStep', step=1.2); P.deck([tuple(q) for q in c.inset(c.closed(o), -.010)], z1, T*1.15, 'HeroStep')
    f = FOOT - .02; prof = [(.34, f), (.34, .60), (.325, .612), (.31, .615), (.30, .66), (.24, .80), (.17, .93), (.135, 1.03), (.125, 1.06), (.15, 1.08), (.175, 1.12), (.175, 1.16), (.15, 1.20), (.085, 1.215), (.085, 1.36), (.07, 1.375), (0, 1.385), (0, 2.58), (-.03, 2.62), (-.055, 2.63), (-.055, 2.765), (-.065, 2.775)]
    p = [(x + a, y + b) for a, b in plan()]; P.skin(p, [(o, z, T) for o, z in prof], closed=True, mat='HeroStep', step=.8, smooth=.90); P.deck([(x + a, y + b) for a, b in plan(-.065)], 2.775, T, 'HeroStep')
    q = [(x + a, y + b) for a, b in plan(-.095)]; P.skin(q, [(0, 2.77, SLAB), (0, TOP - .012, SLAB), (-.012, TOP, SLAB)], closed=True, mat='HeroBronze', step=.8, smooth=.90); P.deck([(x + a, y + b) for a, b in plan(-.107)], TOP, SLAB, 'HeroBronze')
    names()
    with at(x, y + .22, 0): chair(); figure.lay(figure_(), 0., 0., TOP - LIFT*SCALE - .004, SCALE, BRONZE, 'HeroBronze')
def names():
    """The three gilded lines on the bow, letter by letter round it (in today's spelling; the monument has the older Cyrillic one)."""
    x, y = MONUMENT
    for text, z, h, w in (('ÜZEYİR', 2.13, .070, .066), ('HACIBƏYOV', 1.97, .095, .078)):
        L = np.array([letters.GLYPH[q][0] for q in text]) + .16; k = w/L.mean(); U = (np.cumsum(L) - L/2 - L.sum()/2)*k
        for q, u, l in zip(text, U, L):
            t = np.arcsin(np.clip(u/.70/WIDE, -1, 1)); a, b = .70*WIDE*sin(t), BOW*WIDE*cos(t); v = (l - .16)*k/2
            with at(x + a, y + (FRONT - STEM)*WIDE - b, np.degrees(np.arctan2(a/.70**2, b/BOW**2))/90): letters.writing(q, -v, v, z, h, 0., .006, tone=LETTER, ends=True)
ALL = {'monument': monument}
