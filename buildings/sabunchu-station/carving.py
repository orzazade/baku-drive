"""The carved work of the Sabunchu station, drawn as heights on a small grid (kit/sculpt.py) and laid as often as it is needed."""
import numpy as np
from math import pi, tau, sin, cos
import mason as m, carve as c, mosque as q, baroque as b
import sculpt
from stones import SAND, WHITE, PALE, FRAME, dice, edging, roll, sticks, mass



class Relief(sculpt.Relief):
    """Leaves are told by how far they lean from upright: 0 up, positive to the right, pi down."""
    def leaf(self, u, v, long, wide, turn, high, base=0., curl=0., vein=.35): return super().leaf(u, v, long, wide, pi/2 - turn, high, base, -curl, vein)


_kept = {}
def once(key, make):
    if key not in _kept: _kept[key] = make()
    return _kept[key]


def lay(R, d, du=0., dv=0., tone=None, place=None, dark=.62): R.lay(d, (PALE if tone is None else tone)*dice.uniform(.95, 1.05), du=du, dv=dv, place=place, dark=dark, light=.05, seed=int(dice.integers(1 << 30)))
def ground(u0, u1, z0, z1, d, tone=None): m.flat(m.rect((u0 + u1)/2, u1 - u0, z0, z1), d, tone=(PALE if tone is None else tone)*.74)


def curve(p, n=8):
    """A soft line through points."""
    p = np.asarray(p, float); k = np.concatenate([2*p[:1] - p[1:2], p, 2*p[-1:] - p[-2:-1]]); t = np.linspace(0, 1, n, endpoint=False)[:, None]; out = []
    for a, b_, c_, e in zip(k, k[1:], k[2:], k[3:]): out.append(.5*(2*b_ + (c_ - a)*t + (2*a - 5*b_ + 4*c_ - e)*t**2 + (3*b_ - a - 3*c_ + e)*t**3))
    return np.concatenate(out + [p[-1:]])


def interlace(w=.74, h=.66, step=.019):
    """One length of the band round the square of the big gate: lobed rings, tied to each other, a leaf fan in each."""
    def make():
        R = Relief(-w/2, w/2, 0, h, step); a = np.linspace(0, tau, 73); r = 1 + .13*np.abs(np.cos(3*a)) - .12*(np.abs(np.cos(3*a)) < .2); R.limb(np.stack([.36*w*r*np.sin(a), h/2 + .37*h*r*np.cos(a)], 1), .024, .050, closed=False)
        for e in (-1, 1):
            for y in (0, h): s = 1 if y == 0 else -1; R.limb(curve([(e*.47*w, y), (e*.34*w, y + s*.07*h), (e*.12*w, y + s*.05*h), (0, y + s*.12*h)]), .022, .044); R.leaf(e*.47*w, y + s*.30*h, .20*h, .07, 0 if s < 0 else pi, .036)
            R.leaf(e*.03, h*.40, .21, .095, e*.80, .050, vein=.4); R.leaf(e*.02, h*.38, .15, .075, e*1.75, .042); R.blob(e*.45*w, h/2, .040, .07, .040)
        R.leaf(0, h*.34, .28, .11, 0., .055, vein=.45); R.blob(0, h*.27, .042, .040, .050); return R
    return once(('interlace', w, h, step), make)
def fan(w=.535, h=.72, step=.019):
    """One length of the top band: a palm fan in a pointed ring, small shells between."""
    def make():
        R = Relief(-w/2, w/2, 0, h, step); a = np.linspace(-1, 1, 25); R.limb(np.stack([.44*w*np.sign(a)*np.abs(a)**.7, h*(.93 - .66*np.abs(a)**2.)], 1), .022, .048); R.limb(curve([(-.44*w, .27*h), (-.20*w, .16*h), (0, .24*h), (.20*w, .16*h), (.44*w, .27*h)]), .020, .042)
        for k in range(-2, 3): R.leaf(.025*k, .30*h, (.44 - .05*abs(k))*h, .085, .48*k, .052, vein=.5)
        for e in (-1, 1): R.leaf(e*.48*w, .62*h, .30*h, .085, 0., .040); R.leaf(e*.48*w, .60*h, .16*h, .07, -e*.8, .034); R.leaf(e*.30*w, .02, .16*h, .08, 0., .036)
        R.leaf(0, .0, .20*h, .10, 0., .040); return R
    return once(('fan', w, h, step), make)


def vine(w=.46, h=.92, step=.017):
    """One length of the band on the gate to the street: a stem that swings from side to side and curls round a flower in every bay."""
    def make():
        R = Relief(-w/2, w/2, 0, h, step); t = np.linspace(0, 1, 49); R.limb(np.stack([-.36*w*np.cos(tau*t), t*h], 1), .021, .046)
        for y, e in ((0., 1), (.5, -1), (1., 1)):
            x0 = e*.11*w; a = np.linspace(0, tau, 25); R.limb(np.stack([x0 + .25*w*np.sin(a), y*h + .25*w*np.cos(a)], 1), .018, .042, closed=False)
            for k in range(5): R.leaf(x0, y*h, .19*w, .055, tau*k/5, .044, vein=.3)
            R.blob(x0, y*h, .025, .025, .050)
            for s in (-1, 1): R.leaf(e*.40*w, y*h + s*.12*h, .17*h, .07, (0 if s > 0 else pi) - s*e*.35, .040); R.leaf(-e*.30*w, y*h + s*.20*h, .11*h, .055, (0 if s > 0 else pi) + s*e*.9, .036)
        return R
    return once(('vine', w, h, step), make)


def hearts(w=.44, h=.36, step=.012):
    """One heart of the narrow frieze under windows."""
    def make():
        R = Relief(-w/2, w/2, 0, h, step)
        for e in (-1, 1): R.limb(curve([(0, .10*h), (e*.30*w, .38*h), (e*.38*w, .70*h), (e*.20*w, .88*h), (e*.04*w, .68*h)]), .014, .026); R.spiral(e*.17*w, .66*h, .05, 1.3, .016, .024, way=-e); R.leaf(e*.46*w, .10*h, .5*h, .05, 0., .022)
        R.leaf(0, .24*h, .40*h, .07, 0., .028); return R
    return once(('hearts', w, h, step), make)


def scallops(w=.36, h=.42, step=.013):
    """Small hanging arches under the windows of the wings: one arch."""
    def make():
        R = Relief(-w/2, w/2, 0, h, step); a = np.linspace(0, pi, 19); R.limb(np.stack([.44*w*np.cos(a), .42*h + .40*h*np.sin(a)], 1), .024, .050); R.limb(np.stack([.27*w*np.cos(a), .42*h + .24*h*np.sin(a)], 1), .017, .030)
        for e in (-1, 1): R.limb([(e*.44*w, .44*h), (e*.44*w, .12*h)], .022, .050); R.blob(e*.44*w, .10*h, .040, .035, .056)
        return R
    return once(('scallops', w, h, step), make)


def arabesque(w, h, kind=0, step=.016):
    """The square panels between the windows of the tower: a pointed oval in the middle, tendrils in the corners."""
    def make():
        R = Relief(-w/2, w/2, -h/2, h/2, step); a = np.linspace(0, tau, 49); s = .30 if kind == 0 else .36
        R.limb(np.stack([s*w*np.sin(a)*(1 - .25*np.cos(a)**2), .40*h*np.cos(a)], 1), .026, .045, closed=False)
        for e in (-1, 1):
            for y in (-1, 1):
                R.spiral(e*.36*w, y*.31*h, min(w, h)*.12, 1.5, .028, .040, way=e*y, start=pi/2*y); R.limb(curve([(e*.36*w, y*.18*h), (e*.44*w, 0)]), .022, .034); R.leaf(e*.20*w, y*.30*h, .17*h, .07, e*(.7 if y > 0 else 2.4), .036)
            R.leaf(e*.05*w, -.12*h, .30*h, .10*w, e*.45, .040, vein=.45); R.leaf(e*.02*w, -.16*h, .20*h, .08*w, e*1.4, .034)
        R.leaf(0, -.20*h, .46*h, .13*w, 0., .046, vein=.5); R.blob(0, -.24*h, .05, .04, .045); return R
    return once(('arabesque', w, h, kind, step), make)


def palmette(w=.92, h=1.02, step=.018):
    """The frieze beside the clocks: a fan of leaves over two rosettes under a pointed arch."""
    def make():
        R = Relief(-w/2, w/2, 0, h, step); a = np.linspace(-1, 1, 25); R.limb(np.stack([.47*w*np.sign(a)*np.abs(a)**.8, h*(.95 - .80*np.abs(a)**2.2)], 1), .026, .050)
        for k in range(-3, 4): R.leaf(.04*k, .40*h, (.40 - .03*abs(k))*h, .075, .40*k, .050, vein=.5)
        for e in (-1, 1): R.ring(e*.20*w, .24*h, .085, .022, .045); R.blob(e*.20*w, .24*h, .045, .045, .050); R.limb(curve([(e*.02, .10*h), (e*.24*w, .04*h), (e*.44*w, .18*h)]), .020, .036); R.blob(e*.42*w, .88*h, .05, .05, .045); R.leaf(e*.28*w, .74*h, .16*h, .05, -e*.6, .032)
        return R
    return once(('palmette', w, h, step), make)


def drop(h=1.55, w=.34, step=.016):
    """The hanging chain of leaves on the corners of the tower, under a block with a mask."""
    def make():
        R = Relief(-w/2, w/2, 0, h, step); k = 4
        for i in range(k):
            y = h*(1 - (i + .92)/k)
            for e in (-1, 1): R.leaf(e*.02, y + .02, h/k*.95, .10, e*.55, .070, vein=.5); R.blob(e*.055, y + h/k*.42, .050, .050, .075)
            R.leaf(0, y, h/k*.80, .085, 0., .085, vein=.4)
        return R
    return once(('drop', h, w, step), make)


def mask(w=.40, h=.56, step=.016):
    def make():
        R = Relief(-w/2, w/2, 0, h, step)
        for e in (-1, 1): R.spiral(e*.21*w, .74*h, .065, 1.4, .022, .040, way=e); R.leaf(e*.02, .06*h, .60*h, .085, e*.35, .042)
        R.leaf(0, .05*h, .66*h, .09, 0., .050); R.blob(0, .78*h, .045, .05, .045); return R
    return once(('mask', w, h, step), make)


def festoon(w=1.62, h=.62, n=3, step=.0195):
    """Panels of the big stairs: a cord of curls, a small shield under every third of it, short folds of cloth below."""
    def make():
        R = Relief(-w/2, w/2, 0, h, step); p = w/n
        for i in range(n):
            u = -w/2 + (i + .5)*p
            for k in range(-4, 5): R.limb([(u + k*p/9, .36*h - .03*h*(k % 2)), (u + k*p/9, .10*h)], .013, .022)
            R.limb(curve([(u, .20*h), (u + .080, .36*h), (u + .095, .58*h), (u + .05, .70*h), (u, .64*h), (u - .05, .70*h), (u - .095, .58*h), (u - .080, .36*h), (u, .20*h)]), .017, .062); R.leaf(u, .28*h, .30*h, .10, 0., .050, vein=.5); R.leaf(u, .74*h, .22*h, .11, 0., .062)
            for e in (-1, 1):
                R.limb(curve([(u + e*.09, .70*h), (u + e*.26*p, .60*h), (u + e*.40*p, .66*h), (u + e*.5*p, .74*h)]), .028, .058); R.spiral(u + e*.20*p, .83*h, .070, 1.4, .026, .058, way=-e); R.spiral(u + e*.41*p, .86*h, .050, 1.2, .022, .050, way=e); R.leaf(u + e*.30*p, .62*h, .26*h, .085, pi - e*.3, .050); R.leaf(u + e*.47*p, .66*h, .22*h, .07, pi, .046)
        R.limb([(-w/2 + .02, .965*h), (w/2 - .02, .965*h)], .018, .040); return R
    return once(('festoon', w, h, n, step), make)
def crest(w=1.0, h=.86, step=.019):
    """A shield in curls, on the posts of the big stairs."""
    def make():
        R = Relief(-w/2, w/2, 0, h, step); S = [(0, .10*h), (.17*w, .20*h), (.22*w, .42*h), (.19*w, .66*h), (.10*w, .70*h), (0, .66*h), (-.10*w, .70*h), (-.19*w, .66*h), (-.22*w, .42*h), (-.17*w, .20*h), (0, .10*h)]; R.blob(0, .42*h, .17*w, .27*h, .045); R.limb(curve(S), .024, .070)
        for e in (-1, 1):
            for y, q_, r in ((.78, -1, .105), (.20, 1, .115)): R.spiral(e*.36*w, y*h, r, 1.6, .028, .062, way=e*q_, start=pi/2)
            R.limb(curve([(e*.43*w, .66*h), (e*.32*w, .50*h), (e*.43*w, .34*h)]), .026, .056); R.limb(curve([(e*.27*w, .84*h), (e*.16*w, .90*h), (e*.05*w, .84*h)]), .024, .055); R.leaf(e*.25*w, .12*h, .20*h, .08, -e*1.2, .050); R.leaf(e*.46*w, .44*h, .20*h, .07, 0, .040)
        R.leaf(0, .74*h, .24*h, .13, 0., .070, vein=.4); R.blob(0, .82*h, .05, .05, .075); return R
    return once(('crest', w, h, step), make)
def heart(w=.98, h=.62, step=.018):
    """The little shield under the gable of the tower windows."""
    def make():
        R = Relief(-w/2, w/2, 0, h, step); R.blob(0, .40*h, .13*w, .27*h, .070); a = np.linspace(-.92*pi, .92*pi, 25); R.limb(np.stack([.17*w*np.sin(a), .42*h - .33*h*np.cos(a)], 1), .020, .065)
        for e in (-1, 1): R.spiral(e*.30*w, .26*h, .105, 1.5, .026, .055, way=e); R.spiral(e*.21*w, .60*h, .060, 1.2, .020, .048, way=-e); R.leaf(e*.42*w, .06*h, .24*h, .08, e*.3, .040); R.leaf(e*.02, .74*h, .16*h, .06, e*.9, .050)
        return R
    return once(('heart', w, h, step), make)


def rosette(r=.62, step=.020):
    def make():
        R = Relief(-r - .02, r + .02, -r - .02, r + .02, step); R.ring(0, 0, r*.93, r*.055, .060); R.ring(0, 0, r*.56, r*.03, .030)
        for i in range(9): w = tau*i/9; R.leaf(.05*r*sin(w), .05*r*cos(w), .50*r, .24*r, w, .115, vein=-.25)
        for i in range(9): w = tau*(i + .5)/9; R.spiral(.735*r*sin(w), .735*r*cos(w), .085, 1.2, .022, .044, way=1 if i % 2 else -1, start=-w)
        R.blob(0, 0, .10*r, .10*r, .13); return R
    return once(('rosette', r, step), make)


DIGIT = {'1': [[(.20, .78), (.42, 1), (.42, 0)]], '9': [[(.66, .62), (.40, .46), (.14, .66), (.22, .94), (.46, 1.), (.68, .82), (.66, .40), (.40, .02)]], '2': [[(.12, .76), (.28, .98), (.56, .96), (.64, .70), (.12, .02), (.70, .02)]], '6': [[(.60, .98), (.26, .70), (.12, .32), (.30, .02), (.58, .06), (.66, .32), (.46, .52), (.16, .38)]]}
def year(w=.84, h=.46, step=.014):
    """The plate with the year: curls at both ends."""
    def make():
        R = Relief(-w, w, -h/2, h/2, step)
        for e in (-1, 1):
            for y in (-1, 1): R.spiral(e*w*.78, y*h*.23, .070, 1.4, .017, .030, way=e*y); R.leaf(e*w*.94, y*h*.10, .13, .05, 0 if y > 0 else pi, .026)
            R.leaf(e*w*.66, 0, .13, .05, -e*pi/2, .028)
        return R
    return once(('year', w, h, step), make)
def digits(text='1926', h=.27, step=.0125):
    """The year itself, in dark metal."""
    def make():
        R = Relief(-.42, .42, -.18, .18, step)
        for i, k in enumerate(text):
            for l in DIGIT[k]: R.limb(np.array([((i - len(text)/2 + .10)*h*.80 + x*h*.80, (y - .5)*h) for x, y in l]), .021, .040, flat=.5)
        return R
    return once(('digits', text, h, step), make)

def spandrel(w, h, step=.018):
    """A pointed panel full of scrolls: beside the corbels of the street gate."""
    def make():
        R = Relief(-w/2, w/2, 0, h, step); R.limb([(-.42*w, .05*h), (.42*w, .05*h), (.42*w, .52*h), (.24*w, .66*h), (.20*w, .76*h), (0, .96*h), (-.20*w, .76*h), (-.24*w, .66*h), (-.42*w, .52*h), (-.42*w, .05*h)], .018, .040)
        for e in (-1, 1): R.spiral(e*.17*w, .34*h, .15*w, 1.7, .028, .050, way=e); R.spiral(e*.17*w, .16*h, .09*w, 1.3, .022, .042, way=-e); R.leaf(e*.10*w, .50*h, .22*h, .08, -e*.35, .042); R.leaf(e*.34*w, .30*h, .18*h, .06, e*.2, .034)
        R.leaf(0, .20*h, .50*h, .10, 0., .050, vein=.5); return R
    return once(('spandrel', w, h, step), make)


def lunette(w=1.05, h=1.75, step=.018):
    """Round the slit of the small domed towers: a shell on top, scrolls down both sides."""
    def make():
        R = Relief(-w/2, w/2, 0, h, step); y = h - .30
        for k in range(-3, 4): R.leaf(0, y, .22, .075, .46*k, .050, vein=.4)
        for e in (-1, 1):
            R.spiral(e*.30*w, y - .04, .13, 1.5, .026, .045, way=e); R.limb(curve([(e*.38*w, y - .15), (e*.46*w, y - .45), (e*.40*w, .34), (e*.44*w, .06)]), .024, .040)
            for i in range(4): R.leaf(e*.39*w, .10 + .26*i, .20, .075, e*(.5 if i % 2 else -.5), .036)
        R.blob(0, y, .05, .05, .06); return R
    return once(('lunette', w, h, step), make)


def drops_frieze(u0, u1, z0, z1, d, unit=.46):
    """The frieze of small niches under the parapet of the arcades: rows of pointed hoods, one hanging over the next."""
    n = max(1, round((u1 - u0)/unit)); p = (u1 - u0)/n; h = z1 - z0; m.box(u0, u1, d - .16, d, z0, z1, tone=PALE*.60, bevel=.006)
    def make():
        R = Relief(-p/2, p/2, 0, h, .0175)
        for x in (-p/2, p/2):
            e = 1 if x < 0 else -1; R.limb([(x + e*.012, .30*h), (x + e*.012, .60*h), (x + e*.10*p, .70*h), (x + e*.12*p, .82*h), (x + e*.30*p, .84*h), (0, .97*h)], .024, .070); R.leaf(x, .34*h, .30*h, .11, pi, .064); R.blob(x, .36*h, .055, .045, .080); R.leaf(x + e*.02, .60*h, .22*h, .06, e*.7, .055)
            R.limb([(x + e*.17*p, .10*h), (x + e*.17*p, .42*h), (x + e*.28*p, .52*h), (0, .66*h)], .020, .052); R.leaf(x + e*.17*p, .10*h, .16*h, .06, 0., .055)
        R.leaf(0, .66*h, .20*h, .10, 0., .050, vein=.4); R.leaf(0, .06*h, .30*h, .07, 0., .030); R.limb([(-p/2, .035*h), (p/2, .035*h)], .018, .045); return R
    R = once(('niche rows', round(p, 3), round(h, 3)), make)
    for i in range(n): lay(R, d, u0 + (i + .5)*p, z0)


def cartouche(u, d, z, scale=1., k=0): b.put(once(('shield', k), lambda: b.cartouche(k, 1500)), u, d, z, scale, tone=PALE*1.02, dirt=.35)
def lion(u, d, z, scale=1.6): b.put(once('lion', lambda: b.lion(True, 1100)), u, d, z, scale, tone=PALE*.86, dirt=.45)


def capital(u, d, z0, w=.98, neck=.34, tall=1.24, r=.40):
    """The heads of the big columns: a fluted neck that opens to a square block with a curl at each corner."""
    zb = z0 + neck + .06; zc = z0 + tall - .20
    m.turned(u, d, [(r*.85, z0 - .06), (r*1.14, z0 - .04), (r*1.14, z0 + .02), (r*.85, z0 + .04)], 24, False, tone=PALE)
    fl = q.fluted(1., 18, .10, per=6)
    with _at(u, d): q.loft([fl*r*1.0, fl*r*1.0, fl*r*1.09, fl*r*1.24], [z0 + .03, z0 + neck*.45, z0 + neck*.80, zb], col=PALE, top=True, foot=True)
    s = w/2 - .05; m.box(u - s, u + s, d - s, d + s, zb - .02, zc, tone=PALE*.92, bevel=.03); m.box(u - w/2, u + w/2, d - w/2, d + w/2, zc, z0 + tall, tone=PALE*1.05, bevel=.02)
    hh = zc - zb
    def make():
        R = Relief(-s, s, 0, hh, .015)
        for e in (-1, 1):
            R.spiral(e*s*.70, .36*hh, .125, 1.7, .030, .064, way=e, start=pi/2); R.limb(curve([(e*s*.94, .74*hh), (e*s*.60, .84*hh), (e*s*.28, .70*hh), (e*s*.24, .34*hh)]), .022, .046); R.leaf(e*s*.10, .10*hh, .22*hh, .07, e*1.0, .040)
        for k in range(-2, 3): R.limb([(k*s*.095, .44*hh), (k*s*.095, .70*hh)], .015, .030)
        for k in range(-5, 6): R.blob(k*s*.18, .93*hh, .030, .026, .034)
        R.leaf(0, .04*hh, .36*hh, .10, 0., .050); return R
    R = once(('capital', round(s, 3), round(hh, 3)), make)
    for t in range(4):
        with _turn(u, d, t): lay(R, s, 0, zb, tone=PALE)


def _at(u, d): return m.at(u, -d, 0)
def _turn(u, d, t): return m.at(u, -d, t)


def foot(u, d, z0, r=.40, tall=.66):
    """The feet of the big columns: leaves that roll over a ring, a short fluted piece above."""
    fl = q.fluted(1., 14, .09, per=6)
    with _at(u, d): q.loft([fl*r*1.02, fl*r*1.02], [z0 + tall*.42, z0 + tall*.96], col=PALE, top=True, foot=True)
    m.turned(u, d, [(r*.85, z0 + tall*.92), (r*1.10, z0 + tall*.95), (r*1.10, z0 + tall), (r*.85, z0 + tall + .02)], 24, False, tone=PALE); m.turned(u, d, [(r*1.22, z0), (r*1.30, z0 + tall*.10), (r*1.20, z0 + tall*.26), (r*1.06, z0 + tall*.44), (r*.8, z0 + tall*.45)], 24, False, tone=PALE*.95)
    for k in range(4):
        a = pi/4 + k*pi/2; m.turned(u + cos(a)*r*1.28, d + sin(a)*r*1.28, [(.02, z0 + .005), (.10, z0 + .02), (.12, z0 + .09), (.08, z0 + .17), (.02, z0 + .20)], 10, False, tone=PALE)


def clock(u, d, z, r=.58):
    """A white face, twelve marks, two black hands."""
    m.solid(m.disc(u, z, r, 40), d - .10, d, 'HeroWood', (.80, .80, .78)); black = (.012, .012, .014); n = []
    for i in range(12):
        a = tau*i/12; s = np.array([sin(a), cos(a)]); t = np.array([s[1], -s[0]])
        for k in ((-.5, .5) if i % 3 else (-1, 0, 1)): n.append([np.array([u, z]) + s*r*.68 + t*r*.055*k, np.array([u, z]) + s*r*.90 + t*r*.055*k])
    sticks(n, .020, d - .01, d + .006, black)
    for a, l, w in ((tau*(9.3/12), .50, .055), (tau*.30, .80, .040)): s = np.array([sin(a), cos(a)]); sticks([[np.array([u, z]) - s*r*.16, np.array([u, z]) + s*r*l]], w, d - .01, d + .016 + w*.2, black)
    m.around(m.disc(u, z, r, 40), [(0, -.02), (0, .05), (.05, .07), (.09, .05), (.10, -.02)], d, skip_foot=False, tone=SAND*1.05)
