"""The carvings of the opera house, each once, as height fields (kit/sculpt.py). Sizes in metres, zero in the middle unless said otherwise. Read off the photographs."""
import numpy as np
from math import cos, sin, pi, tau, radians as rad
from sculpt import Relief

STEP = .02
_made = {}
def once(f):
    def g(*a):
        if (f.__name__, *a) not in _made: _made[(f.__name__, *a)] = f(*a)
        return _made[(f.__name__, *a)]
    return g


@once
def pendant():
    """The winged old man with the fan beard, below him the shield with the letters T and F, a lion's mask and its ring. Zero in the middle of the man's face; -3.25 to .72."""
    R = Relief(-.86, .86, -3.30, .80, STEP)
    for k in range(6): a = rad(38 - 15*k); L = .66 - .035*k; R.limb([(.24, .06 - .035*k), (.24 + L*.5*cos(a), .06 - .035*k + L*.55*sin(a)), (.24 + L*cos(a*.8), .06 - .035*k + L*sin(a*.8))], [.05, .058, .045], .055 + .010*(k % 2), .03, .75)          # wing
    R.limb([(.26, .18), (.46, .40), (.80, .43)], [.05, .06, .035], .10, .05, .3)
    for u, v, L, t, c in ((.36, -.30, .30, -.2, .7), (.40, -.42, .30, -.9, .5), (.33, -.55, .32, -1.2, -.6), (.44, -.24, .24, .5, -.8), (.42, -.70, .30, -1.5, .5), (.30, -.80, .24, -1.0, .8), (.52, -.50, .20, -.3, .6)): R.leaf(u, v, L, .065, t, .075, .03, c)
    for k in range(5): R.leaf(.44, -.42, .20, .035, rad(-100 + 50*k), .07, .06)
    for k in range(13): R.blob(.375 + .035*sin(k*2.1), -.98 - k*.108, .055, .065, .07, .015, .4*(-1)**k)                                 # hanging garland beside the shield
    R.limb([(.28, -1.02), (.28, -1.95), (.20, -2.14)], .022, .05, .05, .6); R.limb([(.0, -1.00), (.20, -1.02), (.28, -1.10)], .02, .05, .05, .6)
    for k in range(6): a = rad(62 - 21*k); R.blob(.33*cos(a)*.9, .26 + .30*sin(a), .095, .09, .15, .05); R.cut([(.18*cos(a), .22 + .18*sin(a)), (.40*cos(a), .28 + .40*sin(a))], .018, .05)          # hair
    R.limb([(.14, .46), (.20, .58), (.17, .70)], [.05, .035, .012], .10, .07)
    R.limb([(.03, -.17), (.14, -.24), (.27, -.18), (.34, -.06)], [.05, .055, .04, .02], .13, .13)
    for k in range(6): R.limb([(.03 + .02*k, -.24 - .02*k), (.10 + .055*k, -.34 - .05*k)], .02, .05, .10)
    R.both(); R.plate([(-.30, -2.12), (.30, -2.12), (.30, -.95), (-.30, -.95)], .05, .012)
    for k in range(5):
        a = -pi/2 + rad(8)*(k - 2); R.limb([(.045*(k - 2), -.28), (.045*(k - 2) + .84*cos(a), -.24 + .84*sin(a))], [.03, .078], .05, .09 + .018*(2 - abs(k - 2)), .8)          # beard, like the blades of a fan
    R.face(0, .04, .36, .34, .03, fierce=.7)
    t = .035; R.limb([(-.15, -1.40), (.15, -1.40)], t, .05, .05, .9); R.limb([(-.15, -1.40), (-.15, -1.47)], t*.7, .05, .05, .9); R.limb([(.15, -1.40), (.15, -1.47)], t*.7, .05, .05, .9); R.limb([(0, -1.38), (0, -1.93)], t, .055, .05, .9); R.ring(0, -1.66, .125, t, .045, .05, .9, squash=1.3)
    R.face(0, -2.42, .27, .30, .02, fierce=1.); L = [(.13, -2.16), (.28, -2.06), (.30, -2.24)]
    for s in (-1, 1): R.limb([(s*a, b) for a, b in L], [.05, .06, .03], .13, .05); R.leaf(s*.10, -2.12, .24, .05, pi/2 - s*.5, .06, .06); R.limb([(s*.25, -2.36), (s*.18, -2.66)], .032, .08, .06, .3)
    R.ring(0, -2.86, .25, .060, .13, .02, .25, a0=rad(160), a1=rad(380)); [R.blob(.25*cos(rad(a)), -2.86 + .25*sin(rad(a)), .075, .07, .15, .03) for a in (250, 270, 290)]
    return R


@once
def wave(n):
    """The running scroll with a shell in each turn, n turns long. 0 to n*.62 in u, middle at v = 0."""
    p, r = .62, .25; R = Relief(-.02, n*p + .02, -.335, .335, .0155); w = .021
    for k in range(n):
        c = (k + .5)*p; s = 1 if k % 2 else -1; g = 0 if s > 0 else 180
        for q, (f, a, b) in enumerate(((1., 170, 440), (.76, 150, 410), (.52, 130, 380))): R.ring(c, 0, r*f, w, .05 - .004*q, .010, .2, a0=rad(a + g), a1=rad(b + g))
        for q in range(5): a = rad(35 + 34*q)*s + (pi if s < 0 else 0); R.limb([(c - .05*cos(a*0)*0, -.055*s), (c + .125*cos(a), -.055*s + .135*sin(a))], [.012, .026], .05, .010)
        if k < n - 1:
            t = np.linspace(-1, 1, 11)
            for o in (-.036, .036): R.limb([(c + p/2 + x*p*.40, -s*(.25*sin(x*pi/2)) + o) for x in t], w, .055, .012, .2)
            for q in (-1, 1): R.limb([(c + p/2 + .02*q, .13*q*s*-1), (c + p/2 + .12*q*-1, .25*q*s*-1)], [.034, .010], .05, .006)
    for v in (-.30, .30): R.limb([(0, v), (n*p, v)], .02, .025, .0, .8)
    return R


@once
def shells(n, pitch):
    """The frieze over the great window: scallop shells in rings, tied by straps with holes, leaves above and below. u along the arch, n shells round u = 0."""
    L = n*pitch/2; R = Relief(-L - .12, L + .12, -.62, .64, .018)
    for k in range(n):
        c = (k - (n - 1)/2)*pitch; R.ring(c, 0, .395, .034, .07, .03, .3, a0=rad(-245), a1=rad(65))
        for f, w in ((.475, .020), (.545, .018)): R.ring(c, 0, f, w, .045, .012, .3, a0=rad(-160), a1=rad(-20))          # lines that go round under the shell
        for q in range(9): a = pi/2 + rad(15.5)*(q - 4); l = .56 - .017*(q - 4)**2; R.limb([(c + .05*cos(a), -.24 + .05*sin(a)), (c + l*cos(a), -.24 + l*sin(a))], [.012, .049], .10, .04)
        R.limb([(c - .15, -.245), (c, -.285), (c + .15, -.245)], .036, .10, .07)
        for s in (-1, 1):
            R.spiral(c + s*.18, -.215, .06, 1., .022, .08, .06, rad(-90), s)
            if (k < n - 1 or s < 0) and (k > 0 or s > 0): x = c + s*pitch/2; R.plate([(x - .24, -.06), (x + .24, -.06), (x + .24, .06), (x - .24, .06)], .07, .045); [R.dent(x + e, 0, .024, .024, .10) for e in (-.14, 0, .14)]
    for k in range(n + 1):                                                                                      # between the shells: a palm leaf above the strap, one hanging under it
        x = (k - n/2)*pitch
        for q in range(7):
            a = rad(17)*(q - 3); b = abs(q - 3)
            R.limb([(x + .035*(q - 3), .10), (x + .26*sin(a*1.1) + .01*(q - 3), .10 + .27*cos(a)), (x + .50*sin(a*1.25), .11 + (.47 - .012*b*b)*cos(a))], [.020, .030, .010], .06, .012, .25)
            if b < 3: R.limb([(x + .02*(q - 3), -.10), (x + .05*(q - 3), -.32), (x + .145*(q - 3), -.575 + .01*b)], [.018, .028, .012], .06, .012, .25)
    for v in (-.60, .62): R.limb([(-L - .1, v), (L + .1, v)], .024, .04, .0, .8)
    return R


def _half_wreath(R, c, s, r=.42):
    """A turn of leaves round a lattice, from the frieze of the towers. s: which way it opens."""
    R.ring(c, 0, r, .036, .06, .02, .3, a0=rad(60) if s > 0 else rad(-200), a1=rad(380) if s > 0 else rad(120)); R.ring(c, 0, r*.80, .026, .05, .02, .3, a0=rad(70) if s > 0 else rad(-200), a1=rad(380) if s > 0 else rad(110))
    R.ring(c, 0, r*1.13, .020, .045, .02, .3, a0=rad(200) if s > 0 else rad(-190), a1=rad(370) if s > 0 else rad(-20)); R.spiral(c + s*.08, -.17, .12, 1.5, .026, .07, .02, rad(90), s); R.ring(c, 0, r*.60, .022, .05, .02, .3, a0=rad(190), a1=rad(350))
    for k in range(6): a = rad(20 + 28*k); R.leaf(c + r*.95*cos(a), r*.95*sin(a), .13, .035, a + .4, .06, .02)
    for k in range(7): a = rad(110 + 40*k) if s > 0 else rad(70 - 40*k); R.blob(c + r*.90*cos(a), r*.90*sin(a), .042, .042, .06, .03)
    q = [(c - .13, -.02), (c + .09, -.10), (c + .15, .10), (c - .07, .18)]; q = q if s > 0 else [(2*c - a, b) for a, b in q]; R.limb(q, .028, .06, .015, .8, True); R.limb([(q[0][0]*.5 + q[1][0]*.5, q[0][1]*.5 + q[1][1]*.5), (q[2][0]*.5 + q[3][0]*.5, q[2][1]*.5 + q[3][1]*.5)], .02, .05, .015, .8)
    for k in range(5): R.leaf(c - s*.10, -.22, .15, .042, rad(20 + 35*k), .07, .02)
    for k in range(4): R.limb([(c + s*(.05 + .05*k), -.40), (c + s*(.20 + .06*k), -.32 + .02*k), (c + s*(.30 + .035*k), -.12)], .018, .04, .012, .4)
    for k in range(3): R.leaf(c + s*(.30 - .06*k), .34 - .03*k, .22, .05, rad(180 - 25*k) if s > 0 else rad(25*k), .08, .02, .5*s)


@once
def panel():
    """Large panel over the towers' brick: two wreaths and a hanging bunch between them. 1.72 x .98."""
    R = Relief(-.88, .88, -.50, .50, STEP); _half_wreath(R, .41, 1); _half_wreath(R, -.41, -1)
    for s in (-1, 1):
        for k in range(3): R.leaf(s*.02, .42 - .08*k, .34, .065, rad(-20 - 28*k) if s > 0 else rad(200 + 28*k), .10, .04, -.5*s)
        R.limb([(s*.05, .10), (s*.07, -.16), (s*.12, -.44)], [.05, .045, .03], .07, .02, .3)
    R.blob(0, .10, .11, .09, .16, .04); R.blob(0, .34, .08, .10, .16, .04); R.leaf(0, .02, .44, .07, -pi/2, .08, .03); R.fan(0, -.05, .34, 5, rad(130), -pi/2, .10, .03, .05); R.fan(0, .20, .26, 5, rad(150), pi/2, .10, .05, .05); return R


@once
def corner(s):
    """Small panel at a corner of the tower: one wreath, the leaves hanging at the corner (s: +1 right, -1 left)."""
    R = Relief(-.50, .50, -.50, .50, STEP); _half_wreath(R, -s*.05, -s, .40)
    for k in range(5): R.leaf(s*(.30 - .02*k), .40 - .09*k, .34, .06, rad(-90 + s*(30 - 14*k)), .11, .05, .3*s)
    R.blob(s*.33, .14, .11, .08, .15, .05); R.blob(s*.33, .38, .07, .08, .16, .05); return R


@once
def cartouche():
    """The shield on the towers with its horns of plenty, ribbons and flowers, S-scrolls at both sides. 3.5 x 1.75, middle of the field at zero."""
    R = Relief(-1.75, 1.75, -.92, 1.06, STEP); R.spiral(1.24, -.14, .34, 2.6, .036, .07, .03, rad(80), 1, .14); R.spiral(.93, .27, .26, 2.2, .034, .07, .03, rad(-100), 1, .16)
    R.limb([(1.30, .20), (1.18, .20), (1.10, .10), (1.03, .02), (.90, .01)], .036, .07, .03, .2); R.limb([(1.02, .22), (1.17, .34)], .02, .04, .03); R.limb([(1.20, -.50), (1.02, -.44), (.88, -.20), (.86, -.02)], .030, .06, .02, .3)
    for k in range(4): R.limb([(1.06 + .12*k, -.50 + .02*abs(k - 1.5)), (1.05 + .13*k, -.72)], [.032, .046], .07, .02, .5)
    R.limb([(1.00, -.77), (1.52, -.77)], .038, .07, .02, .7)
    L = [(.62, -.78), (.62, -.34), (.72, -.22), (.84, -.22), (.90, -.10)]; R.limb(L, .022, .035, .0, .8); R.limb([(1.62, -.82), (1.62, -.04), (1.18, .42), (.86, .42), (.80, .50), (.66, .50)], .026, .04, .0, .8)
    P = [(.44, .92), (.50, .55), (.40, .20), (.46, -.10), (.38, -.36)]; R.limb(P, [.13, .115, .10, .085, .07], .13, .02)                                                        # horn with its ribbon
    for a, b in zip(P[:-1], P[1:]):
        for f in (.15, .4, .65, .9): x, y = a[0] + (b[0] - a[0])*f, a[1] + (b[1] - a[1])*f; R.cut([(x - .13, y - .05), (x + .13, y + .06)], .020, .05)
    R.spiral(.46, .82, .16, 1.5, .045, .16, .05, rad(-60), 1); R.spiral(.40, .08, .10, 1.2, .03, .15, .04, rad(200), -1); R.spiral(.44, -.40, .12, 1.4, .035, .12, .03, rad(60), 1)
    R.limb([(.52, -.44), (.46, -.62), (.30, -.76), (.12, -.80)], [.05, .06, .055, .05], .07, .02, .4); R.spiral(.14, -.50, .115, 1.5, .034, .12, .05, rad(-80), 1); R.limb([(.28, .52), (.16, .46), (.02, .42)], .06, .10, .10)
    R.both(); R.plate([(-.34, .66), (.34, .66), (.31, -.12), (.20, -.44), (-.20, -.44), (-.31, -.12)], .13, .02, .08); R.cut([(-.24, .52), (-.21, -.10), (-.12, -.34), (.12, -.34), (.21, -.10), (.24, .52)], .022, .06); R.limb([(0, .98), (-.16, .90), (.16, .90)], .07, .14, .06); R.plate([(-.20, .80), (.20, .80), (.26, .70), (-.26, .70)], .14, .02); R.blob(0, .86, .12, .08, .16, .03)
    R.fan(0, -.60, .28, 5, rad(110), -pi/2, .11, .04, .055)
    for u, v, r in ((0, .40, .13), (-.24, .50, .095), (.24, .50, .095)): [R.leaf(u, v, r, r*.34, k*tau/6 + .3, .05, .12) for k in range(6)]; R.blob(u, v, r*.36, r*.36, .12, .09)
    return R


@once
def rosettes(n, pitch):
    """The edge of the towers' cornice: stars in rings, tied by leaves. 0 to n*pitch, middle at v = 0."""
    R = Relief(-.02, n*pitch + .02, -.225, .225, .018)
    for k in range(n):
        c = (k + .5)*pitch; R.ring(c, 0, .165, .026, .055, .03, .3)
        for q in range(5): R.leaf(c, 0, .145, .034, pi/2 + q*tau/5, .05, .015)
        R.blob(c, 0, .034, .034, .07, .02)
        for x in ((c + pitch/2,) if k < n - 1 else ()):
            R.plate([(x - .05, -.05), (x + .05, -.05), (x + .05, .05), (x - .05, .05)], .06, .02, .012)
            for s in (-1, 1): R.fan(x, s*.05, .16, 3, rad(84), s*pi/2, .055, .02, .034)
    return R


@once
def lattice(n, pitch=.17, h=.21):
    """A plaited band. 0 to n*pitch, middle at v = 0."""
    R = Relief(-.01, n*pitch + .01, -h/2 - .03, h/2 + .03, .0165); z = lambda s: [(k*pitch/2, s*(1 if k % 2 else -1)*h*.44) for k in range(2*n + 1)]; R.limb(z(1), .020, .030, .006, .3); R.limb(z(-1), .020, .030, .006, .3)
    for v in (-h/2 - .012, h/2 + .012): R.limb([(0, v), (n*pitch, v)], .014, .03, .0, .8)
    return R


@once
def gate():
    """The plaited frame round the slits in the towers, with a head at the end of each leg. Middle of the frame on top at zero; 1.8 wide, down to -2.25."""
    R = Relief(-.92, .92, -2.30, .06, STEP); a, b = .90, .42; R.plate([(-a, 0), (-a, -1.38), (-b, -1.38), (-b, 0)], .03, .02); R.plate([(b, 0), (b, -1.38), (a, -1.38), (a, 0)], .03, .02); R.plate([(-a, -.50), (a, -.50), (a, 0), (-a, 0)], .03, .02)
    m_ = (a + b)/2; w = .17
    for s in (-1, 1): R.limb([(m_ + s*w*(-1)**k, -.42 - .16*k) for k in range(6)], .020, .035, .045, .3); R.limb([(k*.17, -.25 + s*.165*(-1)**k) for k in range(6)], .020, .035, .045, .3)
    R.limb([(b + .035, -1.38), (b + .035, -.47), (0, -.47)], .025, .05, .03, .8); R.limb([(a - .035, -1.38), (a - .035, -.035), (0, -.035)], .025, .05, .03, .8); R.blob(m_, -1.12, .085, .085, .08, .05); R.blob(m_, -.92, .055, .055, .08, .05); R.spiral(.0, -.25, .09, 1.2, .025, .05, .05); R.both()
    for s in (-1, 1):
        R.face(s*m_, -1.86, .27, .34, .02, fierce=.9)
        for k in range(5): R.leaf(s*m_ + .07*(k - 2), -1.66, .26 - .03*abs(k - 2), .055, pi/2 + rad(24)*(2 - k), .12, .06)
        for k in range(3): R.leaf(s*m_ + .08*(k - 1), -2.02, .20, .05, -pi/2 + rad(22)*(k - 1), .10, .05)
        R.dent(s*m_, -1.985, .07, .05, .10)
    return R


@once
def corbel():
    """The mask under the slit. 1.2 wide, top at zero, 1.15 high."""
    R = Relief(-.66, .66, -1.20, .04, STEP); R.plate([(-.62, 0), (-.62, -.17), (.62, -.17), (.62, 0)], .13, .05)
    for s in (-1, 1): R.limb([(-.56 + .112*k, -.085 + s*.055*(-1)**k) for k in range(11)], .018, .035, .17)
    R.plate([(-.55, -.17), (.55, -.17), (.30, -.92), (-.30, -.92)], .05, .02); R.limb([(-.56, -.23), (.56, -.23)], .035, .13, .05)
    for s in (-1, 1):
        R.spiral(s*.36, -.66, .125, 1.6, .034, .10, .05, rad(90), s)
        for k in range(4): R.leaf(s*(.18 + .08*k), -.30, .20, .046, -pi/2 + s*rad(16*k - 10), .11, .05, .5*s)
        R.leaf(s*.14, -.86, .22, .05, rad(-90 + s*70), .09, .04)
    R.face(0, -.56, .24, .30, .06, fierce=.8); R.blob(0, -.98, .10, .055, .16, .05); R.blob(0, -1.09, .06, .05, .12, .04); return R


@once
def keystone():
    """A woman's head with braids under a bracket of leaves, on the posts of the great window. .84 wide; zero in her face, -.98 to 1.15."""
    R = Relief(-.46, .46, -1.0, 1.20, STEP)
    for k in range(6): R.leaf(0 + .05*(k % 3 + 1), .74 + .10*(k//3), .34, .055, rad(20 + 30*(k % 3)), .07, .03, .5)
    R.limb([(.04, 1.12), (.40, 1.12)], .05, .13, .05, .5); R.limb([(.0, .62), (.36, .62)], .03, .06, .02, .6)
    for k in range(5): R.leaf(.20, .50, .115, .030, k*tau/5, .05, .05)
    for k in range(5): a = rad(80 - 32*k); R.leaf(.10*cos(a), .10 + .10*sin(a), .33, .065, a, .11, .04, .5)
    for k in range(9): R.blob(.13 - .012*(k % 2), -.26 - .078*k, .050, .046, .08, .02, .5)
    R.both(); R.face(0, 0, .235, .32, .05); R.blob(0, .20, .21, .10, .20, .06); R.limb([(-.16, .13), (0, .17), (.16, .13)], .024, .05, .19); R.blob(0, -.31, .05, .05, .12, .04); R.blob(0, -.42, .04, .05, .11, .04); return R


@once
def tablet():
    """The tangled carving over the side doors: two dragon scrolls and a garland. 1.5 x .92."""
    R = Relief(-.76, .76, -.47, .47, STEP); R.spiral(.48, -.10, .22, 1.8, .034, .06, .02, rad(100), -1); R.spiral(.30, .24, .15, 1.5, .03, .06, .02, rad(-60), 1)
    R.limb([(.05, .34), (.30, .40), (.55, .36), (.70, .22), (.72, 0)], [.03, .045, .045, .04, .02], .06, .02, .2); R.limb([(.72, -.02), (.70, -.26), (.52, -.40), (.28, -.42)], .034, .055, .02, .2); R.limb([(.08, -.08), (.22, -.20), (.24, -.36)], [.05, .045, .03], .08, .02)
    for k in range(5): R.leaf(.55 - .09*k, .33 - .02*k, .18, .036, rad(-100 + 12*k), .06, .02)
    for k in range(4): R.leaf(.20 + .10*k, -.30, .16, .034, rad(-60 - 20*k), .06, .02)
    R.both(); R.ring(0, .22, .30, .036, .08, .05, a0=rad(200), a1=rad(340)); R.blob(0, .20, .12, .15, .13, .03); R.face(0, .20, .14, .16, .05); R.fan(0, -.12, .30, 5, rad(70), -pi/2, .08, .03, .045); return R


@once
def capital():
    """One side of a pillar's capital: acanthus below, a flower between two corner scrolls. .86 wide, foot at zero, .80 high."""
    R = Relief(-.43, .43, -.02, .80, STEP)
    for k in range(6): R.leaf(-.36 + .144*k, .02, .27, .070, pi/2, .07, .015); R.blob(-.36 + .144*k, .25, .05, .04, .10, .03)
    for s in (-1, 1): R.leaf(s*.10, .30, .42, .085, pi/2 - s*.75, .10, .02, .3*s); R.spiral(s*.31, .60, .11, 1.4, .032, .10, .04, rad(-90), s); R.leaf(s*.24, .28, .30, .07, pi/2, .08, .03)
    R.blob(0, .52, .095, .13, .16, .03); R.fan(0, .30, .24, 3, rad(50), pi/2, .09, .03, .05); R.dent(0, .56, .03, .08, .06); return R


@once
def console():
    """What one sees of a bracket from the front: a snail scroll with a string of beads. .40 x .52."""
    R = Relief(-.21, .21, -.28, .26, STEP); R.limb([(-.13, .20), (-.15, -.02), (0, -.18), (.15, -.02), (.13, .20)], .045, .07, .02); [R.blob(0, .16 - .062*k, .038 - .002*k, .036, .10, .03) for k in range(7)]; return R
