"""The stone woman on the block before the church, modelled as clay (kit/figure.py): a veil that runs over into a wide cloak, one hand at the breast, one before the
waist, a long robe that widens to the hem, with a rough band down the middle. Made 1.71 high, set up larger by church.py."""
import numpy as np
from figure import Clay, egg, limb, bend, block, cloth, hand

FINE = 1.                                       # smaller for a quick look
VEIL = [(.62, 0, -.07, .140, .095), (.80, .0, -.05, .180, .120), (.96, 0, -.03, .204, .140), (1.10, 0, -.02, .196, .140), (1.22, 0, -.012, .166, .128), (1.32, 0, -.008, .128, .114),
        (1.40, 0, -.006, .104, .106), (1.50, 0, -.002, .094, .106), (1.59, 0, .0, .086, .100), (1.65, 0, .004, .068, .082), (1.69, 0, .004, .042, .054), (1.71, 0, .004, .015, .02)]
OPEN = [.6, .80, .95, 1.05, 1.18, 1.30, 1.42, 1.52, 1.60, 1.645, 1.655]; FROM = [-5, 8, 20, 34, 52, 66, 64, 54, 58, 74, 90]; TO = [185, 172, 160, 146, 128, 114, 116, 126, 122, 106, 90]


def whole(most=90000):
    b = Clay((-.33, -.27, 0), (.33, .31, 1.75), .0060/FINE); arc = lambda pts, r, k=.01: [b.add(g, k) for g in bend(pts, r)]
    # the robe: narrow at the waist, wide at the hem, few broad folds
    b.add(cloth([(.0, .01, 0, .205, .165), (.12, .01, 0, .196, .158), (.50, .005, 0, .162, .136), (.80, 0, 0, .142, .122), (1.05, 0, 0, .148, .118), (1.24, 0, 0, .140, .106), (1.33, 0, -.01, .085, .075), (1.40, 0, -.01, .058, .058)], ((7, .010, .002, .3),), rim=.0, seed=4), .01)
    # flat planes of the skirt, as if hewn: two sharp folds on each side that open towards the hem
    for e in (-1, 1): b.add(limb((e*.050, .104, .90), (e*.092, .138, .02), .018, .050, .0), .012); b.add(limb((e*.115, .070, .56), (e*.162, .080, .02), .012, .050, .0), .008)
    # the band down the middle, sunk between two edges and rough
    b.cut(block((0, .175, .66), (.0165, .060, .70), None, .004), .004); r = np.random.default_rng(12)
    b.add(limb((0, .060, 1.30), (0, .080, .80), .030), .004); b.add(limb((0, .080, .80), (0, .118, .02), .030), .004)
    for z in np.arange(.02, 1.33, .012): b.add(egg((r.uniform(-.007, .007), np.interp(z, [0, .8, 1.30], [.143, .106, .086]) + .004*r.random(), z), (.012, .008, .008)), .006)
    # the veil and cloak in one: open before the face, the throat and the arms
    b.add(cloth(VEIL, ((9, .010, .001, .7),), rim=.005, shell=.034, gap=lambda z: (np.interp(z, OPEN, FROM), np.interp(z, OPEN, TO)), seed=9), .008)
    for e in (-1, 1): arc([(e*.030, .080, 1.660), (e*.068, .066, 1.590), (e*.070, .070, 1.480), (e*.066, .082, 1.38), (e*.080, .096, 1.24), (e*.115, .098, 1.12)], [.006, .007, .007, .009, .010, .008], .020)
    # the right arm (at the left for the viewer): elbow out, the hand rises to the breast; the left arm lies across the waist under a bundle of folds
    for a, c, w in (((-.140, -.01, 1.215), (-.178, .03, 1.03), (-.085, .138, 1.115)), ((.140, -.01, 1.215), (.180, .03, .985), (.065, .150, .945))): b.add(limb(a, c, .060, .062, .004, 3, seed=2), .04); b.add(limb(c, w, .062, .036, .005, 3, seed=5), .03)
    for e, z in ((-1, 1.02), (1, .97)): arc([(e*.186, .010, z + .10), (e*.194, .045, z), (e*.180, .050, z - .10), (e*.160, .030, z - .20)], [.036, .044, .040, .026], .05)
    for i in range(5): t = i/4; arc([(.150, .070, 1.130 - .040*t), (.196 - .012*t, .092, 1.060 - .045*t), (.165 - .02*t, .140, .995 - .040*t), (.090, .160, .962 - .022*t)], [.007, .011, .012, .006], .008)
    for i in range(3): t = i/2; arc([(-.150, .060, 1.150 - .05*t), (-.196, .075, 1.050 - .05*t), (-.150, .125, 1.030 + .01*t)], [.006, .009, .006], .010)
    hand(b, (-.082, .142, 1.120), (.92, .16, .26), (-.05, -1, .1), .150, .16, .0, 1, .010); hand(b, (.062, .156, .944), (-1, .06, .02), (0, -.35, 1.), .155, .14, .0, 1, .010)
    # throat and a quiet long face with lowered eyes, all in large planes; hair in a parting under the veil
    b.add(limb((0, .006, 1.47), (0, .016, 1.28), .036, .066), .02); b.add(egg((0, .022, 1.545), (.063, .070, .098)), .01); b.add(egg((0, .052, 1.480), (.030, .034, .026)), .03); b.add(limb((0, .086, 1.572), (0, .094, 1.530), .0050, .0070), .012)
    for e in (-1, 1):
        b.cut(egg((e*.027, .100, 1.560), (.019, .016, .012)), .012); b.add(egg((e*.026, .073, 1.556), (.015, .012, .010)), .006); b.add(limb((e*.008, .090, 1.580), (e*.046, .072, 1.578), .005), .008)
        b.add(limb((0, .052, 1.655), (e*.060, .030, 1.590), .022, .014), .010); b.add(egg((e*.034, .058, 1.515), (.022, .026, .024)), .02)
    b.add(limb((-.011, .088, 1.506), (.011, .088, 1.506), .0045), .006); b.add(limb((-.009, .087, 1.497), (.009, .087, 1.497), .0055), .006); b.add(egg((0, .02, 1.63), (.060, .062, .045)), .02)
    return [b.skin(most)]
