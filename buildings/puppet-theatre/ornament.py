"""The plaster ornament of the Puppet Theatre, modelled as clay (kit/figure.py, kit/baroque.py). Each function gives one closed skin, made once and set many times with baroque.put.
x to the right, y out of the wall, z up."""
import numpy as np
from math import sin, cos, pi, tau
from functools import lru_cache
import baroque as b
from figure import egg, limb, bend, block, turn
from baroque import clay, many, way, coil, leafy


def coin(c, r, h):
    """A flat round disc that looks out of the wall: middle, radius, half thickness."""
    x0, y0, z0 = c; return (lambda X, Y, Z: np.maximum(np.hypot(X - x0, Z - z0) - r, np.abs(Y - y0) - h)), np.array([x0 - r, y0 - h, z0 - r]), np.array([x0 + r, y0 + h, z0 + r])

def husk(k, x, y, z, r, n=5):
    """One bell of leaves in a string: broad at the foot, five tips that turn out."""
    k.add(egg((x, y + r*.28, z + r*.60), (r*.52, r*.42, r*.90)), .006)
    for i in range(n): w = pi*(i + .5)/n; c, s = cos(w), sin(w); many(k, way([(x + r*.40*c, y + r*.42*s, z + r*1.35), (x + r*.82*c, y + r*.78*s, z + r*.55), (x + r*.84*c, y + r*.80*s, z - r*.28)], [r*.26, r*.36, r*.10]), .004)
    return k

@lru_cache(None)
def link(r=.075, most=170):
    """One bell for the long strings beside the windows; they stand r*1.75 apart. z = 0 its lower edge."""
    k = clay((-r*1.35, -.03, -r*.45), (r*1.35, r*1.5, r*1.7), .0105); husk(k, 0, 0, 0, r); return k.skin(int(most))

@lru_cache(None)
def drop(most=1100):
    """What hangs on the posts of the balustrade: three strings of husks, the middle one longer. .40 wide, .62 high, z = 0 its top."""
    k = clay((-.25, -.04, -.68), (.25, .16, .04), .0115)
    for x, n, r in ((-.135, 4, .050), (0, 6, .056), (.135, 4, .050)):
        for i in range(n): husk(k, x, .0, -.05 - r*1.70*(i + .6), r*(1.05 - .07*i), 4)
        k.add(egg((x, .035, -.03), (r*.9, r*.8, r*.7)), .01)
    return k.skin(int(most))

@lru_cache(None)
def twins(most=700):
    """Two short strings of husks under the brackets of the frieze. .27 wide, .44 high, z = 0 its top."""
    k = clay((-.17, -.04, -.50), (.17, .13, .03), .0105)
    for x in (-.095, .095):
        for i in range(6): husk(k, x, .0, -.055 - .070*(i + .3), .046*(1 + .10*sin(i*1.9)), 4)
    return k.skin(int(most))

@lru_cache(None)
def ionic(most=4600):
    """The head of a pilaster: a hollow slab, two rolls, a mask of leaves and a flower between them, a string of husks below each roll. .94 wide; z = 0 the foot of the slab's rolls, .47 the top."""
    k = clay((-.52, -.05, -.26), (.52, .30, .49), .0110); k.add(block((0, .05, .33), (.38, .08, .08), None, .01), .01)
    for z, r, y in ((.448, .021, .02), (.418, .021, .012), (.392, .015, .0)): many(k, way([(-.455, .15 + y, z), (-.25, .100 + y, z - .006), (0, .085 + y, z - .008), (.25, .100 + y, z - .006), (.455, .15 + y, z)], r), .006)
    many(k, way([(-.27, .115, .215), (0, .10, .205), (.27, .115, .215)], .017), .004)
    for x in np.linspace(-.17, .17, 5): k.add(egg((x, .115, .245), (.026, .026, .036)), .003)
    for e in (-1, 1):
        k.add(coin((e*.350, .05, .245), .122, .085), .008); many(k, coil((e*.350, .245), .116, pi/2, 2.1, .125, .0205, e, .12, 30), .002); k.add(egg((e*.350, .150, .245), (.028, .028, .028)), .003)
        many(k, way([(e*.350, .135, .372), (e*.20, .125, .345), (e*.07, .12, .325)], [.024, .021, .016]), .006)
        for i in range(4): husk(k, e*.215, .02, .085 - .083*i, .062*(1 - .12*i), 4)
        k.add(egg((e*.215, .05, .19), (.030, .035, .06)), .008); leafy(k, (e*.03, .27), (e*.18, .345), .042, .085, .045, 2, .011, .004)
    for i in range(5): w = tau*i/5 + pi/2; k.add(egg((.040*cos(w), .125, .440 + .040*sin(w)), (.026, .020, .026)), .003)
    k.add(egg((0, .145, .440), (.019, .018, .019)), .002); k.add(egg((0, .11, .315), (.052, .042, .050)), .008); return k.skin(int(most))

@lru_cache(None)
def skull(most=1500):
    """The skull of an ox with ribbons from its horns: .44 wide, .50 high; z = 0 the brow."""
    k = clay((-.25, -.05, -.46), (.25, .20, .14), .0105); k.add(egg((0, .045, -.05), (.105, .085, .085)), .02); many(k, way([(0, .07, -.03), (0, .115, -.16), (0, .085, -.30), (0, .055, -.40)], [.085, .062, .050, .040]), .02)
    many(k, way([(0, .115, -.06), (0, .150, -.18), (0, .125, -.29)], [.030, .026, .016]), .008)
    for e in (-1, 1):
        many(k, way([(e*.07, .07, .015), (e*.155, .085, .020), (e*.195, .075, .070), (e*.175, .06, .115)], [.040, .036, .024, .010]), .010); k.cut(egg((e*.080, .125, -.115), (.030, .045, .036)), .008); k.add(egg((e*.095, .06, -.115), (.036, .035, .055)), .014)
        many(k, way([(e*.035, .09, -.24), (e*.045, .085, -.34), (e*.030, .06, -.425)], [.026, .024, .015]), .008); k.cut(egg((e*.016, .115, -.335), (.010, .035, .065)), .004)
        many(k, way([(e*.13, .06, .0), (e*.19, .055, -.04), (e*.155, .055, -.10), (e*.20, .05, -.16), (e*.175, .03, -.21)], [.012, .020, .017, .020, .008]), .006)
    many(k, way([(-.10, .115, .012), (0, .135, .020), (.10, .115, .012)], .010), .003); return k.skin(int(most))

@lru_cache(None)
def festoon(w=.92, h=.36, most=2200):
    """A string of bay leaves between the two skulls, with a bow in the middle. z = 0 at its ends."""
    k = clay((-w/2 - .06, -.05, -h - .20), (w/2 + .06, .15, .05), .0110); n = 13
    P = lambda t: np.array([w/2*sin(t*pi/2)*1.0, -h*cos(t*pi/2)**1.25])
    for e in (-1, 1):
        for i in range(n):
            t = e*(i + .6)/n; p, q = P(t), P(t - e*.10); v = (p - q)/np.linalg.norm(p - q); u = np.array([-v[1], v[0]]); r = .036*(1.15 - .45*abs(t))
            for s in (-1, 0, 1): a = p + u*s*r*1.0; c = p + v*r*2.1 + u*s*r*1.6; many(k, way([(a[0], .035, a[1]), ((a[0] + c[0])/2, .060 + .012*(s == 0), (a[1] + c[1])/2), (c[0], .035, c[1])], [r*.55, r*.62, r*.22]), .004)
        many(k, way([(e*.02, .05, -h), (e*.085, .06, -h + .075), (e*.13, .055, -h + .10), (e*.10, .05, -h + .02), (e*.02, .055, -h)], [.012, .020, .017, .016, .012]), .005)
        many(k, way([(e*.02, .05, -h - .02), (e*.07, .055, -h - .08), (e*.15, .05, -h - .07), (e*.17, .035, -h - .14)], [.016, .021, .018, .008]), .005)
    many(k, way([(0, .05, -h), (-.045, .055, -h - .08), (0, .06, -h - .125), (.045, .055, -h - .08), (0, .05, -h)], [.014, .018, .018, .018, .014]), .005); k.add(egg((0, .065, -h), (.034, .034, .030)), .006); return k.skin(int(most))

@lru_cache(None)
def sprig(most=1000):
    """The oak leaves that come out of the lion's mouth on one side, over the oval. x = 0 the mouth; .42 wide."""
    k = clay((-.04, -.05, -.36), (.44, .16, .10), .0105)
    for a, L, x0, z0 in ((-8, .26, .02, .01), (-22, .30, .04, -.01), (-38, .30, .12, -.05), (-56, .26, .20, -.10), (-74, .20, .28, -.13)): g = np.radians(a); f = np.array([x0, z0]); leafy(k, f, f + L*.72*np.array([cos(g), sin(g)]), .050, .015, .045, 3, .012, .004)
    return k.skin(int(most))

@lru_cache(None)
def shield(most=5300):
    """The cartouche over the two narrow windows: an oval in rolled leather, a string of husks round it, oak leaves and a lion's mask above, a garland below. 1.10 wide, 1.62 high; z = 0 the middle of the oval. The oval itself stays open: .42 by .50."""
    k = clay((-.58, -.05, -.74), (.58, .30, .84), .0123); O = lambda a, c, w: (a*cos(w), c*sin(w))
    many(k, way([(x, .06, z - .02) for x, z in (O(.245, .300, w) for w in np.linspace(0, tau, 25))], .040), .01); many(k, way([(x, .085, z - .02) for x, z in (O(.235, .285, w) for w in np.linspace(0, tau, 25))], .016), .003)
    many(k, way([(x, .035, z - .03) for x, z in (O(.33, .42, w) for w in np.linspace(0, tau, 25))], .050), .015)
    for e in (-1, 1):
        for i in range(9): w = pi/2 - e*(.55 + i*.21); x, z = O(.37, .46, w); husk(k, x, .035, z - .05, .036, 4)
        many(k, coil((e*.11, .315), .070, 0 if e > 0 else pi, 1.4, .115, .022, -e), .006); many(k, coil((e*.13, -.40), .085, 0 if e > 0 else pi, 1.4, .10, .023, e), .006); many(k, way([(e*.04, .08, -.50), (e*.17, .09, -.46), (e*.29, .07, -.33), (e*.32, .05, -.18)], [.026, .030, .026, .014]), .008)
        for a, L, x0, z0 in ((78, .30, .22, .40), (52, .34, .26, .38), (26, .30, .28, .34), (0, .24, .32, .30), (-28, .22, .36, .26)): g = np.radians(a); f = np.array([e*x0, z0]); leafy(k, f, f + L*np.array([e*cos(g), sin(g)]), .062, .015, .05, 3, .013, .005)
        [husk(k, e*.505, .01, -.20 - .085*i, .060*(1 - .05*i), 4) for i in range(6)]
        for i in range(12):
            t = (i + .3)/12; x, z = .47*(1 - t), -.20 - .42*sin(t*pi/2); g = .046 + .022*sin(t*pi*.55)
            for j in range(4): w = 1.7*i + tau*j/4; k.add(egg((e*(x + g*.55*cos(w)), .055 + .022*((i + j) % 2), z + g*.75*sin(w)), (g*.52,)*3), .005)
    for z in (-.40, -.50): k.add(egg((0, .10, z), (.035, .03, .035)), .006)
    V, F, N = k.skin(int(most*.76)); W, G, M = b.lion(True, int(most*.24)); return np.concatenate([V, W*[.78, .85, .78] + [0, .06, .62]]), np.concatenate([F, G + len(V)]), np.concatenate([N, M])

@lru_cache(None)
def wreath(most=11000):
    """The great frame over the door: four rolls round the oval, a shell and grapes above, two hanging strings and a garland below. 1.80 wide, 2.42 high; z = 0 the middle of the oval (1.02 by 1.30, open)."""
    k = clay((-.94, -.05, -1.34), (.94, .24, 1.20), .0150); O = lambda a, c, w: (a*cos(w), c*sin(w)); g = np.random.default_rng(5)
    many(k, way([(x, .035, z) for x, z in (O(.590, .735, w) for w in np.linspace(0, tau, 41))], .062), .01); many(k, way([(x, .080, z) for x, z in (O(.555, .695, w) for w in np.linspace(0, tau, 41))], .020), .004)
    for e in (-1, 1):
        many(k, coil((e*.17, .86), .105, 0 if e > 0 else pi, 1.5, .11, .030, -e), .008); many(k, way([(e*.27, .07, .80), (e*.36, .07, .74), (e*.44, .055, .66)], [.040, .036, .018]), .010)
        for z, s, h in ((.42, 1, 1), (.10, -1, -1)): many(k, coil((e*.755, z), .125, 0 if e > 0 else pi, 1.6, .10, .034, h*e), .008)
        many(k, way([(e*.64, .07, .50), (e*.70, .08, .26), (e*.65, .07, .02)], [.034, .050, .034]), .012)
        for i in range(9):                                                                              # the upright strings with a ribbon round them
            husk(k, e*.80, .02, -.36 - .095*i, .070, 5)
        for i in range(3): many(k, way([(e*.72, .05, -.50 - .26*i), (e*.80, .095, -.54 - .26*i), (e*.88, .05, -.62 - .26*i)], .018), .004)
        k.add(egg((e*.80, .06, -.17), (.095, .07, .085)), .02)
        for j in range(16): w, r = g.uniform(0, tau), g.uniform(.03, .11); k.add(egg((e*.80 + r*cos(w), .085 + .02*g.random(), -.18 + r*.9*sin(w)), (.030,)*3), .004)
        for a, x0, z0, L in ((160, .76, -.08, .22), (120, .84, -.05, .20), (200, .74, -.24, .20)): q = np.radians(a if e < 0 else 180 - a); leafy(k, (e*x0, z0), (e*x0 + L*cos(q), z0 + L*sin(q)), .055, .02, .045, 3, .013, .005)
        for i in range(14):                                                                             # garland below, bound in the middle
            t = (i + .5)/14; w = -pi*.90 + t*pi*.40; x, z = .80*cos(w)*1.0, .10 + 1.10*sin(w); r = .050 + .030*sin(t*pi*.6)
            for j in range(4): q = 1.9*i + tau*j/4; k.add(egg((-e*(x + r*.6*cos(q)), .060 + .03*((i + j) % 2), z + r*.8*sin(q)), (r*.55, r*.5, r*.62)), .005)
        many(k, coil((e*.22, -.90), .100, 0 if e > 0 else pi, 1.4, .10, .030, e), .008); many(k, way([(e*.10, .08, -.97), (e*.30, .10, -.96), (e*.46, .09, -.82), (e*.60, .07, -.66)], [.036, .046, .044, .022]), .012); leafy(k, (e*.40, -.86), (e*.62, -.72), .07, .05, .05, 3, .015, .005)
        for x, z, n in ((.36, .92, 14), (.58, .72, 14), (.74, .60, 10)):                                # vine: leaves and grapes
            for j in range(n): v = j/n; k.add(egg((e*(x + .055*(1 - v)*cos(2.4*j)), .055 + .025*sin(2.4*j)**2, z - .16*v), (.025,)*3), .003)
            leafy(k, (e*(x - .02), z + .02), (e*(x + .02), z + .17), .065, .02, .045, 3, .012, .005); leafy(k, (e*(x + .05), z + .03), (e*(x + .17), z + .05), .055, .02, .045, 3, .012, .005)
        many(k, way([(e*.10, .05, 1.02), (e*.36, .06, .98), (e*.60, .055, .80), (e*.78, .05, .62)], [.016, .018, .016, .012]), .005)
    for i in range(5): w = np.radians(90 + (i - 2)*32); many(k, way([(0, .10, .88), (.13*cos(w), .125, .88 + .15*sin(w)), (.17*cos(w), .10, .88 + .19*sin(w))], [.024, .038, .024]), .006)
    k.add(egg((0, .07, .90), (.13, .06, .13)), .02); many(k, way([(0, .10, .74), (0, .115, .82)], .045), .012); k.add(egg((0, .08, -.92), (.09, .06, .085)), .015); return k.skin(int(most))

@lru_cache(None)
def mask(most=3600):
    """The laughing satyr over the arch of the door, palm leaves on both sides. 1.16 wide, .62 high, z = 0 its middle."""
    k = clay((-.62, -.05, -.22), (.62, .16, .26), .0110)
    for e in (-1, 1):
        for a, L, t in ((30, .50, .03), (16, .52, .035), (2, .48, .03), (-14, .40, .025), (-32, .30, .02), (46, .36, .02)): g = np.radians(a); many(k, way([(e*.10, .03, -.02), (e*(.10 + L*.5*cos(g)), .075, L*.55*sin(g) + .02), (e*(.10 + L*cos(g)), .035, L*sin(g) - .06*cos(g))], [t*.8, t*1.15, t*.35]), .006)
        many(k, coil((e*.17, .14), .065, 0 if e > 0 else pi, 1.4, .09, .022, e), .006)
    V, F, N = k.skin(int(most*.45)); W, G, M = b.satyr(int(most*.55)); return np.concatenate([V, W*.92 + [0, .03, -.02]]), np.concatenate([F, G + len(V)]), np.concatenate([N, M])

@lru_cache(None)
def cushion(w=.60, most=760):
    """What lies on each post of the balustrade: a wreath of leaves and a soft square cushion. z = 0 its foot."""
    h = w/2; k = clay((-h - .11, -h - .11, -.03), (h + .11, h + .11, .40), .0170); k.add(block((0, 0, .05), (h, h, .055), None, .02), .01); k.add(egg((0, 0, .11), (h*1.03, h*1.03, .235)), .03); k.add(block((0, 0, .13), (h*.72, h*.72, .09), None, .06), .06); n = 9
    for s in range(4):
        c, q = [(1, 0), (0, 1), (-1, 0), (0, -1)][s]
        for i in range(n): t = (i + .5)/n*2 - 1; x, y = t*(h + .02), h + .035; k.add(egg((x*c - y*q, x*q + y*c, .075 + .012*(-1)**i), (.050, .040, .044) if c else (.040, .050, .044)), .008)
    return k.skin(int(most))
