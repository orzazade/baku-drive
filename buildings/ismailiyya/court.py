"""What stands at the foot of the palace: clipped hedges in stone kerbs along the street, and in the court to the right the round steps with the bronze of a seated scholar
(photographs of 2015, 2016, 2018 and 2024). The figure is our own plain one, nobody's portrait."""
import numpy as np
from math import tau
import mason as m, clipped as g, baroque as b
from mason import box, at
from painted import turned
from figure import egg, block

GREY, RED, BRONZE = np.array([.40, .385, .36]), np.array([.105, .038, .030]), np.array([.045, .048, .040])
BEDS, Y0, Y1 = ((-19.6, -5.2), (7.4, 20.4)), -34.3, -32.2          # the two beds between kerb and pavement
SX, SY, SR = 30.2, -22.2, 5.6                                       # middle and size of the round steps


def scholar():
    """A man on a chair, one leg before the other, hands in the lap; y runs to where he looks, z = 0 the plinth. 2.15 m high."""
    k = b.clay((-.75, -.80, -.05), (.75, 1.15, 2.30), .030); w = b.way
    b.many(k, [egg((0, .02, 1.98), (.135, .165, .20)), egg((0, .13, 1.92), (.05, .07, .06)), *w([(0, 0, 1.62), (0, .0, 1.82)], .085), egg((0, -.04, 1.36), (.33, .20, .34)), egg((0, .03, 1.02), (.29, .24, .26)), egg((0, -.03, 1.58), (.36, .13, .11))], .05)
    for s in (-1, 1):
        b.many(k, w([(s*.35, -.03, 1.55), (s*.44, .06, 1.20), (s*.36, .36, 1.02), (s*.06, .48, .99)], [.105, .095, .08, .06]), .04)
        f = .12*(s > 0); b.many(k, w([(s*.16, .05, .90), (s*.19, .62 + f, .92), (s*.17, .66 + f*1.3, .48), (s*.17, .62 + f*1.5, .08)], [.16, .13, .10, .08]), .04); k.add(block((s*.18, .74 + f*1.5, .055), (.065, .19, .055), None, .03), .03)
    b.many(k, [block((0, -.02, .74), (.36, .34, .045), None, .02), block((0, -.36, 1.12), (.33, .035, .40), None, .02), *[block((s*.32, y, .36), (.035, .035, .40), None, .01) for s in (-1, 1) for y in (-.33, .27)]], .015)
    return k.skin(5200)


def beds():
    for x0, x1 in BEDS:
        for a, e, c, f in ((x0, x1, Y0, Y0 + .14), (x0, x1, Y1 - .14, Y1), (x0, x0 + .14, Y0 + .141, Y1 - .141), (x1 - .14, x1, Y0 + .141, Y1 - .141)): box(a, e, -f, -c, -3., .13, mat='HeroStep', tone=GREY, bevel=.01)
        box(x0 + .13, x1 - .13, -Y1 + .13, -Y0 - .13, -.5, .06, mat='HeroPaint', tone=(.045, .032, .022), bevel=.0)
        for y, h in ((Y0 + .55, .82), (Y1 - .55, .95)): g.hedge([(x0 + .30, y, .06), (x1 - .30, y, .06)], .82, h, each=150, size=.085)


def monument():
    with at(SX, SY):
        for i, (r, z) in enumerate(((SR, .15), (SR - .36, .30), (SR - .72, .45))): turned(0, 0, [(r, -3. if i == 0 else z - .17), (r, z - .02), (r - .02, z), (r - .40 if i < 2 else .0, z)], 72, False, 'HeroStep', GREY*(1, .97, 1.03)[i])
        for h, z0, z1 in ((1.42, .44, .62), (1.30, .62, .74), (1.12, .74, 2.02), (1.24, 2.02, 2.16), (.98, 2.16, 2.26)): box(-h*.80, h*.80, -h, h, z0, z1, mat='HeroPaint', tone=RED if z0 < 2.1 else BRONZE*1.3, bevel=.012)
        b.put(scholar(), 0, -.05, 2.25, tone=BRONZE*2.0, mat='HeroBronze', dirt=.45)


def build(): beds(); monument()


def hull():
    for x0, x1 in BEDS: m.hull_box(x0, x1, Y0, Y1, -3., .95)
    c = lambda r: [(SX + r*np.cos(t), SY + r*np.sin(t)) for t in np.arange(16)*tau/16]
    m.hull_prism(c(SR), -3., .45); m.hull_box(SX - 1.1, SX + 1.1, SY - 1.4, SY + 1.4, .3, 4.3)
