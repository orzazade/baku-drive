"""Our own pictures for the walls of Nizami station: eighteen scenes from the five poems and the poet at the end of the hall. Drawn here from lines and colours, none after the mosaics that hang there.
A Scene is a canvas in metres: x to the right, y up."""
import numpy as np
from math import cos, sin, tau, pi, hypot
from draw import Canvas, hexa

INK = '33252c'
mix = lambda a, b, t: hexa(a)*(1 - t) + hexa(b)*t
col = lambda c: hexa(c) if isinstance(c, str) else np.asarray(c)


def spline(P, n=6, close=True):
    """A soft line through points."""
    P = np.asarray(P, float); m = len(P); out = []
    for i in range(m if close else m - 1):
        a, b, c, d = (P[(i + k) % m] if close else P[min(max(i + k, 0), m - 1)] for k in (-1, 0, 1, 2))
        for t in np.arange(n)/n: out.append(.5*(2*b + (c - a)*t + (2*a - 5*b + 4*c - d)*t*t + (3*b - a - 3*c + d)*t**3))
    return np.array(out if close else out + [P[-1]])


class Scene:
    def __init__(s, w, h, scale, ground, seed): s.k = scale; s.w, s.h = w, h; s.c = Canvas(round(w*scale), round(h*scale), ground); s.r = np.random.default_rng(seed)
    def px(s, P): return (np.asarray(P, float) + [s.w/2, 0])*s.k
    def area(s, P, colour, ink=.014, soft=True, n=5, close=True):
        Q = s.px(spline(P, n) if soft else P); s.c.poly(Q, col(colour))
        if ink: s.c.line(np.concatenate([Q, Q[:1]]), ink*s.k, INK)
    def line(s, P, w, colour=INK, soft=True, n=5): s.c.line(s.px(spline(P, n, False) if soft else P), w*s.k, col(colour))
    def limb(s, P, w, colour, ink=.012):
        """A tapering stroke with an outline; w: one width per point."""
        q = spline(np.column_stack([P, w]), 5, False); P, w = q[:, :2], q[:, 2]; d = np.gradient(P, axis=0); d = d/np.maximum(np.linalg.norm(d, axis=1), 1e-9)[:, None]; m = np.stack([-d[:, 1], d[:, 0]], 1)
        for e, c in ((ink, INK), (0, colour)):
            W = (w/2 + e)[:, None]; s.c.poly(s.px(np.concatenate([P + m*W, (P - m*W)[::-1]])), col(c))
            for i in (0, -1): s.c.ball(*s.px(P[i]), W[i, 0]*s.k, col(c))
    def oval(s, x, y, a, b=None, colour='ffffff', ink=.012):
        X, Y = s.px((x, y)); b = b or a
        if ink: s.c.ball(X, Y, (a + ink)*s.k, INK, (b + ink)*s.k)
        s.c.ball(X, Y, a*s.k, col(colour), b*s.k)
    def nest(s, P, colours, to=None, ink=.010):
        """A flame or a wave of stripes, one inside the other."""
        P = spline(P, 6); to = np.asarray(to if to is not None else P.mean(0)); m = len(colours)
        for i, c in enumerate(colours): s.area(to + (P - to)*(1 - i/m)**.9, c, ink if i == 0 else 0, False)
    # ---- grounds
    def rays(s, x, y, colours, n=46):
        """Sun rays from a point over the whole picture."""
        X, Y = s.grid(); k = (np.arctan2(Y - y, X - x)/tau % 1*n).astype(int) % n; s.c.c[:] = np.array([col(c) for c in colours])[s.r.integers(len(colours), size=n)][k]
    def grid(s): return np.meshgrid((np.arange(s.c.w) + .5)/s.k - s.w/2, (np.arange(s.c.h) + .5)/s.k)
    def bands(s, y0, y1, colours, wave=.10, n=9, tilt=0.):
        """Lying stripes that swing, from y1 down to y0."""
        X, Y = s.grid(); f, g, a = s.r.uniform(1.6, 3.2), s.r.uniform(3, 6), s.r.uniform(0, tau)
        for i in range(n):
            top = y1 + (y0 - y1)*i/n + wave*np.sin(X*f + a + i*.25) + wave*.4*np.sin(X*g + i*.6) + tilt*X; s.c.c[Y < top] = col(colours[i % len(colours)])*s.r.uniform(.93, 1.05)
    def flames(s, x, y, size, side=1, colours=('8c4a66', 'c98aa2', 'a8607e', 'dcb0bd', '9a5474')):
        """The curling leaves of colour in the corners."""
        for i in range(5):
            a = pi/2 - side*(.15 + i*.34); L = size*(1 - .10*i)*s.r.uniform(.85, 1.1); d = np.array([cos(a), sin(a)]); m = np.array([-d[1], d[0]])*side; p = np.array([x + side*i*.10*size, y]); s.nest([p - m*.16*L, p + d*.4*L - m*.20*L, p + d*.85*L - m*.02*L, p + d*L + m*.14*L, p + d*.70*L + m*.17*L, p + d*.30*L + m*.16*L, p + m*.14*L], colours[i % 2:] + colours[:i % 2], p + d*.35*L)
    def hills(s, y, h, colours, n=4):
        for i in range(n): x = -s.w/2 + (i + s.r.uniform(.1, .9))*s.w/n; w = s.r.uniform(.45, .8); H = h*s.r.uniform(.6, 1.1); s.nest([(x - w, y - .1), (x - w*.5, y + H*.55), (x - w*.1, y + H), (x + w*.25, y + H*.8), (x + w*.6, y + H*.35), (x + w, y - .1)], [colours[(i + k) % len(colours)] for k in range(4)], (x, y - .05))
    def water(s, y0, y1, colours=('5fb3b0', '8fd0c8', '4a96a0', 'b7e2d8')):
        s.bands(y0, y1, colours, .025, 8)
    def sun(s, x, y, r): [s.oval(x, y, r*(1 - i*.2), None, c, .010 if i == 0 else 0) for i, c in enumerate(('d9942c', 'efc04e', 'f7dc86', 'fdf0bd'))]
    # ---- what stands in them
    def tree(s, x, y, h, crown=('5f7f45', '8aa65a', '47683b'), lean=.1):
        s.limb([(x, y), (x + lean*.4*h, y + .3*h), (x + lean*h, y + .62*h)], [.13*h, .08*h, .05*h], '6a4a35'); [s.limb([(x + lean*.5*h, y + .38*h), (x + q*h, y + r*h)], [.05*h, .02*h], '6a4a35') for q, r in ((-.2, .62), (.32, .66))]
        for i in range(11): a = s.r.uniform(0, tau); q = s.r.uniform(0, .26)*h; u, v = x + lean*h + q*cos(a)*1.3, y + .74*h + q*sin(a)*.7; s.nest([(u + .13*h*cos(t)*s.r.uniform(.7, 1.2), v + .10*h*sin(t)*s.r.uniform(.7, 1.2)) for t in np.arange(7)/7*tau], (crown[i % 3], crown[(i + 1) % 3], 'a9bf6e'))
    def cypress(s, x, y, h, c=('2f5a45', '4d7d58', '78a06a')): s.limb([(x, y), (x, y + .15*h)], [.05*h, .04*h], '6a4a35'); s.nest([(x - .09*h, y + .12*h), (x - .12*h, y + .35*h), (x - .05*h, y + .75*h), (x, y + h), (x + .05*h, y + .75*h), (x + .12*h, y + .35*h), (x + .09*h, y + .12*h)], c, (x, y + .35*h))
    def dome(s, x, y, w, h, wall='d9b77a', roof=('3f9aa0', '74c2bd', '2f7a86')):
        s.area([(x - w/2, y), (x + w/2, y), (x + w/2, y + h*.55), (x - w/2, y + h*.55)], wall, .012, False); s.nest([(x - w*.50, y + h*.55), (x - w*.54, y + h*.70), (x - w*.30, y + h*.90), (x, y + h*1.02), (x + w*.30, y + h*.90), (x + w*.54, y + h*.70), (x + w*.50, y + h*.55), (x, y + h*.54)], roof, (x, y + h*.60))
        s.line([(x, y + h), (x, y + h*1.12)], .016, soft=False); s.arch(x, y, w*.42, h*.44)
    def arch(s, x, y, w, h, inside='5a3a4a'): s.area([(x - w/2, y), (x - w/2, y + h*.55), (x - w*.36, y + h*.80), (x, y + h), (x + w*.36, y + h*.80), (x + w/2, y + h*.55), (x + w/2, y)], inside, .014, False)
    def man(s, x, y, h, f=1, pose='stand', robe='4f7f86', inner='d9c9a2', hat='turban', hatc='f0ead8', a=((.20, .60), (.30, .52)), b=((-.16, .60), (-.10, .46)), beard=None, skin='b98560', cloak=None, hair='2b2124'):
        """f: 1 looks right, -1 left. a, b: elbow and hand of the front and the back arm, in heights."""
        P = lambda q: (x + f*q[0]*h, y + q[1]*h); dark = col(robe)*.72; light = np.minimum(col(robe)*1.28, 1)
        up = 0. if pose in ('stand', 'ride') else -.36 if pose == 'sit' else -.22; sh = lambda q: P((q[0], q[1] + up))
        if cloak: s.area([sh((-.12, .82)), sh((.02, .84)), P((-.12, .35)), P((-.20, .02)), P((-.32, .04)), sh((-.22, .55))], cloak); [s.line([sh((-.10 - .03*i, .78)), P((-.17 - .045*i, .06))], .010, col(cloak)*.65) for i in range(3)]
        s.limb([sh((-.09, .77)), sh(b[0]), sh(b[1])], [.075*h, .07*h, .05*h], dark); s.oval(*sh((b[1][0] + .01, b[1][1] - .01)), .026*h, None, skin, .008)
        if pose == 'stand':
            s.area([P((-.12, .80)), P((.10, .81)), P((.10, .56)), P((.15, .28)), P((.17, .03)), P((0, .01)), P((-.17, .03)), P((-.14, .30)), P((-.10, .56))], robe); s.area([P((-.01, .56)), P((.055, .56)), P((.085, .03)), P((-.03, .02))], inner, .008); [s.area([P((q, .025)), P((q + .10, .02)), P((q + .11, -.01)), P((q, -.012))], '4a2f2a', .008) for q in (-.10, .05)]
            for i, q in enumerate((-.11, -.07, .11, .135)): s.line([P((q*.6, .54)), P((q*.95, .30)), P((q*1.15, .05))], .011, dark if i % 2 else light)
        elif pose == 'ride':
            s.area([P((-.11, .80)), P((.10, .81)), P((.11, .52)), P((-.10, .50))], robe); s.limb([P((.0, .53)), P((.15, .40)), P((.10, .18))], [.13*h, .10*h, .06*h], inner); s.limb([P((.10, .18)), P((.17, .15))], [.05*h, .04*h], '4a2f2a')
        elif pose == 'sit':
            s.area([sh((-.12, .80)), sh((.10, .81)), sh((.11, .56)), P((.34, .12)), P((.36, .02)), P((0, 0)), P((-.30, .02)), P((-.24, .14)), sh((-.11, .58))], robe); s.limb([P((-.16, .10)), P((.10, .15)), P((.30, .06))], [.10*h, .12*h, .07*h], inner); [s.line([sh((q*.4, .55)), P((q, .10))], .011, light if i % 2 else dark) for i, q in enumerate((-.22, -.13, .18, .27))]
        else:       # kneels
            s.area([sh((-.11, .80)), sh((.11, .80)), sh((.12, .56)), P((.20, .20)), P((.16, .02)), P((-.10, 0)), P((-.32, .02)), P((-.26, .16)), sh((-.10, .56))], robe); [s.line([sh((q*.4, .55)), P((q, .06))], .011, light if i % 2 else dark) for i, q in enumerate((-.20, -.08, .06))]
        s.line([sh((-.10, .565)), sh((.105, .565))], .026*h, 'c79a3e'); s.area([sh((-.03, .82)), sh((.06, .82)), sh((.045, .70))], inner, .008, False)
        s.limb([sh((.075, .77)), sh(a[0]), sh(a[1])], [.080*h, .072*h, .05*h], light); s.oval(*sh((a[1][0] + .012, a[1][1])), .027*h, None, skin, .008)
        s.limb([sh((.0, .80)), sh((.012, .86))], [.055*h, .05*h], skin, .008); s.head(*sh((.018, .905)), h, f, hat, hatc, beard, skin, hair)
    def head(s, x, y, h, f, hat, hatc, beard, skin, hair):
        q = h*.062
        if hat in ('hair', 'veil', 'crown', 'braid'): s.area([(x - f*q*1.05, y + q*.9), (x + f*q*.3, y + q*1.45), (x + f*q*.75, y + q*.7), (x - f*q*.1, y - q*.2), (x - f*q*(1.1 if hat != 'braid' else 1.5), y - q*(1.0 if hat != 'braid' else 3.6)), (x - f*q*1.45, y)], hair if hat != 'veil' else hatc, .008)
        s.oval(x, y, q*.80, q*1.12, skin, .009); s.area([(x + f*q*.68, y + q*.18), (x + f*q*1.08, y - q*.16), (x + f*q*.66, y - q*.26)], skin, 0, False); s.line([(x + f*q*.12, y + q*.30), (x + f*q*.62, y + q*.28)], .010, INK, False); s.oval(x + f*q*.42, y + q*.08, .009, None, INK, 0); s.line([(x + f*q*.28, y - q*.52), (x + f*q*.66, y - q*.50)], .008, '8a3d3a', False)
        if beard: s.area([(x - f*q*.55, y - q*.15), (x + f*q*.2, y - q*.42), (x + f*q*.74, y - q*.42), (x + f*q*.62, y - q*1.35), (x + f*q*.2, y - q*1.75), (x - f*q*.3, y - q*1.2)], beard, .008)
        if hat == 'turban': s.nest([(x - q*1.15, y + q*.45), (x - q*1.05, y + q*1.25), (x, y + q*1.75), (x + q*1.05, y + q*1.25), (x + q*1.10, y + q*.45), (x, y + q*.62)], (hatc, col(hatc)*.80, hatc), (x, y + q*1.05), .009)
        if hat == 'crown': s.area([(x - q*.85, y + q*.65), (x + q*.85, y + q*.65), (x + q*1.0, y + q*1.75), (x + q*.45, y + q*1.15), (x, y + q*1.95), (x - q*.45, y + q*1.15), (x - q*1.0, y + q*1.75)], 'e2b23c', .009, False)
        if hat == 'cap': s.area([(x - q*.95, y + q*.50), (x + q*.95, y + q*.50), (x + q*.35, y + q*1.9), (x - q*.35, y + q*1.9)], hatc, .009, False)
        if hat == 'helm': s.area([(x - q*.98, y + q*.35), (x + q*.98, y + q*.35), (x + q*.75, y + q*1.2), (x, y + q*2.1), (x - q*.75, y + q*1.2)], hatc, .009)
        if hat == 'veil': s.nest([(x - f*q*1.0, y + q*.6), (x, y + q*1.35), (x + f*q*.85, y + q*.70), (x, y + q*.72)], (hatc, col(hatc)*.85), (x, y + q), .008)
    BODY = [(-.50, .62), (-.38, .70), (-.15, .68), (.10, .67), (.26, .74), (.38, .92), (.48, 1.08), (.545, 1.19), (.58, 1.09), (.68, .99), (.80, .86), (.77, .795), (.66, .83), (.56, .86), (.53, .74), (.48, .58), (.34, .45), (.10, .42), (-.20, .43), (-.36, .47), (-.52, .46)]
    def horse(s, x, y, L, f=1, c='e8e2d6', mane='6b5a58', go=0., tack='a8402f'):
        P = lambda q: (x + f*q[0]*L, y + q[1]*L); d = col(c)*.78
        for (a, b, e), q in ((((-.40, .50), (-.46 - go*.10, .27), (-.40 - go*.26, .05)), d), (((.36, .50), (.44 + go*.12, .28 + go*.10), (.40 + go*.16, .05 + go*.20)), d), (((-.32, .50), (-.26 + go*.06, .27), (-.31 + go*.02, .04)), c), (((.30, .48), (.29 + go*.16, .27 + go*.12), (.30 + go*.30, .05 + go*.12)), c)): s.limb([P(a), P(b), P(e)], [.15*L, .070*L, .050*L], q); s.limb([P(e), P((e[0] + .045, e[1] - .035))], [.055*L, .062*L], '3b2c2c', .008)
        s.limb([P((-.50, .60)), P((-.64 - go*.1, .50 + go*.12)), P((-.66 - go*.2, .22 + go*.25))], [.07*L, .11*L, .03*L], mane); s.area([P(q) for q in s.BODY], c, .014); s.limb([P((.24, .76)), P((.36, .97)), P((.52, 1.14))], [.10*L, .09*L, .05*L], mane)
        for q in (((-.44, .58), (-.36, .50), (-.38, .44)), ((.30, .64), (.40, .55), (.38, .48)), ((-.10, .47), (.12, .46), (.25, .50))): s.line([P(k) for k in q], .012, d)
        s.oval(*P((.625, 1.00)), .010, None, INK, 0)
        if tack: s.line([P((.70, .97)), P((.66, .84))], .014, tack, False); s.line([P((.76, .88)), P((.60, .97)), P((.545, 1.08))], .012, tack, False); s.line([P((.74, .86)), P((.42, .74)), P((.20, .78))], .012, tack); s.nest([P((-.16, .70)), P((.16, .69)), P((.14, .50)), P((-.13, .50))], (tack, 'e0b54a', tack))
    def deer(s, x, y, L, f=1, c='c79a5e', horns=True):
        P = lambda q: (x + f*q[0]*L, y + q[1]*L)
        for a, b, e in (((-.34, .5), (-.40, .27), (-.36, .02)), ((-.27, .5), (-.24, .26), (-.27, .02)), ((.24, .5), (.27, .26), (.24, .02)), ((.30, .5), (.36, .27), (.33, .02))): s.limb([P(a), P(b), P(e)], [.09*L, .045*L, .032*L], col(c)*.85, .009)
        s.area([P(q) for q in ((-.42, .62), (-.2, .66), (.1, .64), (.26, .72), (.36, .98), (.44, 1.06), (.60, .96), (.58, .90), (.46, .88), (.42, .66), (.30, .46), (-.1, .46), (-.36, .46))], c, .011); s.oval(*P((.47, .99)), .008, None, INK, 0)
        if horns: [s.line([P((.42, 1.05)), P((.36 - q, 1.22)), P((.42 - q, 1.40))], .016) for q in (0, .08)]
    def calf(s, x, y, L, f=1, c='4a4450'):
        P = lambda q: (x + f*q[0]*L, y + q[1]*L)
        for a, b, e in (((-.36, .5), (-.42, .27), (-.38, .02)), ((-.26, .5), (-.24, .26), (-.27, .02)), ((.24, .5), (.27, .26), (.24, .02)), ((.34, .5), (.38, .27), (.35, .02))): s.limb([P(a), P(b), P(e)], [.15*L, .08*L, .06*L], col(c)*.85, .010)
        s.limb([P((-.46, .66)), P((-.58, .50)), P((-.56, .26))], [.04*L, .03*L, .06*L], c); s.area([P(q) for q in ((-.46, .66), (-.2, .70), (.12, .69), (.30, .78), (.44, .84), (.58, .78), (.76, .62), (.74, .53), (.60, .54), (.50, .58), (.42, .46), (.30, .40), (-.1, .38), (-.36, .42), (-.48, .50))], c, .012)
        s.limb([P((.44, .82)), P((.40, .95)), P((.50, 1.02))], [.05*L, .035*L, .02*L], 'e6dcc4'); s.limb([P((.40, .80)), P((.28, .82))], [.07*L, .03*L], c); s.oval(*P((.57, .70)), .010, None, 'f0e8d8', 0); s.line([P((.30, .74)), P((.36, .58)), P((.46, .52))], .022, 'c79a3e')
    def lion(s, x, y, L, f=1, c='cf9a4c'):
        P = lambda q: (x + f*q[0]*L, y + q[1]*L); s.limb([P((-.46, .36)), P((-.66, .30)), P((-.78, .46)), P((-.70, .58))], [.05*L, .045*L, .04*L, .06*L], c)
        s.area([P(q) for q in ((-.50, .30), (-.36, .46), (-.05, .48), (.22, .52), (.36, .40), (.62, .10), (.66, .03), (.40, .02), (.10, .10), (-.12, .04), (-.46, .02), (-.56, .14))], c, .013); s.nest([P((.40 + .25*cos(t)*(1 + .12*(i % 2)), .52 + .24*sin(t)*(1 + .12*(i % 2)))) for i, t in enumerate(np.arange(12)/12*tau)], ('7a4a2a', 'a86a34', '8a5630'), P((.45, .50)))
        s.oval(*P((.47, .52)), .125*L, .13*L, c, .010); s.oval(*P((.56, .46)), .065*L, .05*L, 'e8c993', .007); s.oval(*P((.60, .485)), .018*L, None, INK, 0); s.oval(*P((.49, .56)), .012, None, INK, 0); s.line([P((-.36, .10)), P((-.20, .24)), P((-.22, .40))], .011, col(c)*.7)
    def owl(s, x, y, h): s.nest([(x - .22*h, y + .05*h), (x - .28*h, y + .5*h), (x - .22*h, y + .95*h), (x, y + .88*h), (x + .22*h, y + .95*h), (x + .28*h, y + .5*h), (x + .22*h, y + .05*h)], ('8f7a66', 'c9b697', 'a8927a'), (x, y + .4*h), .009); [(s.oval(x + q*h, y + .70*h, .09*h, None, 'f4e6a6', .006), s.oval(x + q*h, y + .70*h, .035*h, None, INK, 0)) for q in (-.11, .11)]


ROSE, OCHRE, SEA, LILAC, SAND = ('b98a9c', 'd9b3bd', 'a87890', 'e6cdd0'), ('d8b866', 'ead79a', 'c79f4c', 'f0e4ba'), ('74b5b0', 'a4d3c8', '5a9aa0', 'c6e2d6'), ('9a8db4', 'bdb2cd', '80739c', 'd6cde0'), ('d9cba4', 'eae0c2', 'c4b083', 'f1ead2')


def grounds(s, sky, land, hill, y=1.0, sunat=None):
    s.rays(*(sunat or (0, 1.7)), sky); 
    if sunat: s.sun(*sunat, .20)
    s.hills(y, .55, hill); s.bands(-.1, y, land, .05, 11)


def corners(s, size=.62, c=None): s.flames(-1.20, .02, size, 1, *([c] if c else [])); s.flames(1.20, .02, size, -1, *([c] if c else []))


def s01(s): grounds(s, SAND, OCHRE, ROSE, .9); s.tree(-.05, .55, 1.75); s.man(-.55, .35, 1.25, 1, 'stand', 'a8506a', 'e9d7b8', 'braid', a=((.22, .66), (.36, .66))); s.man(.52, .35, 1.32, -1, 'stand', '4f7f9a', 'e4d6ac', 'hair', a=((.20, .64), (.34, .62)), cloak='6a5a8a'); s.deer(.98, .28, .42, -1); corners(s)
def s02(s): grounds(s, OCHRE, SAND, LILAC, .85, (.55, 1.75)); s.cypress(-.95, .7, 1.2); s.man(-.05, .42, 1.35, 1, 'sit', 'c9b48a', 'b06a4a', 'hair', a=((.18, .62), (.34, .50))); s.lion(-.62, .18, .72, 1); s.deer(.70, .30, .62, -1); s.deer(1.0, .16, .42, -1, 'b0834c', False); corners(s, .45)
def s03(s): s.rays(0, 1.2, LILAC); s.area([(-1.05, .3), (1.05, .3), (1.05, 2.2), (-1.05, 2.2)], 'd8bd86', .016, False); [s.arch(q, .5, .56, 1.45, c) for q, c in ((-.68, '3f7f86'), (0, '6a4a6a'), (.68, '3f7f86'))]; s.bands(-.1, .5, ROSE, .02, 6); s.man(-.55, .30, 1.15, 1, 'sit', 'b0506a', 'ecdcc0', 'veil', 'f0e6d6', a=((.18, .62), (.24, .56))); s.area([(-.40, .62), (-.12, .66), (-.10, .80), (-.38, .76)], 'f6efd8', .010, False); s.man(.55, .30, 1.2, -1, 'sit', '3f6f8a', 'e2cf9a', 'turban', 'e8e2cc', beard='e8e4da', a=((.20, .64), (.32, .66))); corners(s, .42)
def s04(s): s.rays(-.6, 2.1, SAND); s.hills(1.15, .8, LILAC, 3); s.nest([(.05, .1), (.12, 1.1), (.30, 1.9), (.75, 2.4), (1.4, 2.4), (1.4, .1)], ('8a7a9a', 'b3a5bf', '736488', 'cbbfd2', '94849f'), (1.1, .9)); s.bands(-.1, .62, OCHRE, .05, 7); s.nest([(.10, .9), (.02, .5), (-.4, .32), (-1.3, .22), (-1.3, .02), (-.2, .05), (.28, .35), (.30, .9)], SEA, (-.1, .28)); s.man(-.28, .38, 1.45, 1, 'stand', 'c08a4a', '8a5a3a', 'hair', beard='2b2124', a=((.16, .92), (.30, 1.06)), b=((-.02, .92), (.18, 1.0))); s.line([(-.12, 1.72), (.36, 2.02)], .035, '6a4a35', False); s.line([(.24, 2.16), (.36, 2.02), (.52, 1.94)], .045, '5a6670'); corners(s, .5)
def s05(s): grounds(s, SEA, SAND, ROSE, 1.0); s.tree(.80, .7, 1.45, ('6f8f4f', '9ab56a', '4f7343'), -.12); s.horse(-.42, .55, .95, -1, '3e3a44', '1f1c22', 0, 'c79a3e'); s.nest([(-1.1, .30), (-.4, .52), (.5, .50), (1.1, .32), (.7, .10), (-.5, .08)], SEA); s.man(.32, .42, 1.15, -1, 'kneel', 'e7dcc8', 'b0506a', 'braid', a=((.18, .58), (.26, .40)), b=((-.1, .6), (.05, .48))); corners(s, .42)
def s06(s): grounds(s, ROSE, OCHRE, SEA, .9, (-.7, 1.9)); s.horse(-.10, .35, 1.15, 1, 'e6ded0', '8a7a72', .7); s.man(-.12, .80, 1.12, 1, 'ride', 'a83c3a', '3f6f7a', 'crown', a=((.22, .72), (.42, .72)), b=((.0, .74), (.10, .74)), cloak='7a3a5a'); s.line([(.42, 1.95), (.56, 1.62), (.44, 1.26)], .024, '6a4a35'); s.line([(.42, 1.95), (.02, 1.61), (.44, 1.26)], .009, INK, False); s.deer(.98, .30, .46, 1); corners(s, .45)
def s07(s): s.rays(.3, 1.3, LILAC); s.bands(-.1, 2.6, ('b9a7c4', 'd8c3cf', '9a86ac', 'e8d6d4', 'c79fb0'), .22, 15, .25); s.nest([(-1.3, .1), (-1.0, .75), (-.4, .55), (.2, .80), (.9, .50), (1.3, .7), (1.3, .0)], OCHRE, (0, .1)); s.horse(-.08, .48, 1.45, 1, '35323c', '17151b', 1., 'c79a3e'); corners(s, .55)
def s08(s): grounds(s, OCHRE, ROSE, LILAC, .8, (.6, 1.85)); s.horse(-.35, .32, 1.1, 1, 'b56a3a', '4a2a20', .5); s.man(-.36, .76, 1.08, 1, 'ride', '3f7a6a', 'd9b45a', 'helm', 'b9c4c8', a=((.20, .84), (.34, .98)), b=((-.12, .64), (.1, .56)), beard='2b2124'); s.line([(-.30, 1.90), (.95, 1.72)], .022, '6a4a35', False); s.deer(.78, .42, .80, 1, '9f8f86', False); s.deer(.30, .16, .52, 1, 'c0ab92', False); corners(s, .42)
def s09(s):
    s.rays(0, .9, LILAC, 60); s.sun(0, 2.05, .16); c = (('2a2a2e', '4a4a52', '18181b'), ('d9a93a', 'f0d07a', 'b98a28'), ('3f8a55', '74b27e', '2f6b42'), ('b0383a', 'd8706a', '8a2a30'), ('3f8fb0', '7cc0d6', '2f6f8c'), ('b98550', 'd9b184', '966636'), ('eae6dc', 'ffffff', 'cfc9bc'))
    for i, x in enumerate((-.86, .86, -.50, .50, -.98, .98, 0)): y = (.95, .95, .72, .72, .42, .42, .40)[i]; k = (.42, .42, .5, .5, .46, .46, .66)[i]; s.dome(x, y, k, k*1.75, ('e0c48c', 'd6b27a')[i % 2], c[i])
    s.bands(-.1, .44, OCHRE, .03, 6); corners(s, .40)
def s10(s): grounds(s, SAND, ROSE, SEA, .8); [s.area([(-1.1 + .26*i, .12 + .17*i), (1.3, .12 + .17*i), (1.3, .30 + .17*i), (-1.1 + .26*i, .30 + .17*i)], c, .013, False) for i, c in enumerate(('c9b2bd', 'e2d2d0', 'b89aac', 'dcc6c8', 'c4a8b8'))]; s.man(-.12, .81, 1.12, 1, 'stand', 'd8d0e0', 'b0506a', 'braid', a=((.18, .92), (.22, 1.06)), b=((-.18, .92), (-.16, 1.06))); s.calf(-.06, 1.66, .84); corners(s, .5)
def s11(s): s.rays(.7, 1.9, OCHRE); s.sun(.72, 1.88, .22); s.bands(-.1, 1.05, SEA, .07, 13); s.nest([(-1.0, .85), (-.72, .52), (.55, .50), (1.0, .98), (.55, .80), (-.6, .78)], ('7a4a30', 'a8703f', '8f5a34'), (0, .62)); s.line([(-.05, .75), (-.05, 2.2)], .035, '6a4a35', False); s.nest([(0, 1.0), (.0, 2.05), (.55, 1.75), (.72, 1.35), (.50, 1.02)], ('f0e4ca', 'd9a9a0', 'f4ead6', 'c98a86'), (.1, 1.4)); s.man(-.42, .74, .82, 1, 'stand', '8a2f3a', 'd9b45a', 'crown', a=((.20, .70), (.36, .80)), cloak='3f5f8a'); s.man(-.78, .78, .62, 1, 'stand', '4f7f6a', 'e2d6b4', 'turban'); s.bands(-.1, .50, ('4a96a0', '8fd0c8', '5fb3b0', 'd2ece2'), .07, 8); corners(s, .36)
def s12(s): s.rays(0, 1.3, ROSE); s.area([(-.95, .3), (.95, .3), (.95, 1.65), (.5, 2.0), (0, 2.12), (-.5, 2.0), (-.95, 1.65)], '4a7f86', .016); s.nest([(-.8, .3), (.8, .3), (.8, 1.5), (0, 1.9), (-.8, 1.5)], ('d8bd86', '5f979a', 'e6d3a4', '4a7f86'), (0, .8)); s.bands(-.1, .45, OCHRE, .02, 6); s.man(-.46, .34, 1.42, 1, 'sit', 'a83c4a', 'd9b45a', 'crown', beard='3b2a22', a=((.20, .62), (.30, .58))); s.man(.50, .34, 1.36, -1, 'sit', '6a4f94', 'e4d2e0', 'crown', a=((.20, .64), (.34, .70)), hair='1f181c'); s.area([(.02, .88), (.17, .90), (.16, 1.12), (.02, 1.10)], 'f4ecd4', .010, False); corners(s, .42)
def s13(s): grounds(s, SEA, OCHRE, ROSE, .9); s.dome(.72, .85, .5, .8); s.horse(-.34, .36, 1.12, 1, '8fb0b4', '4a6a70', 0); s.man(-.36, .80, 1.12, 1, 'ride', '7a3a6a', 'e2c25a', 'helm', 'd9b45a', beard='2b2124', a=((.18, .64), (.30, .58)), cloak='a8403a'); s.man(.70, .30, .95, -1, 'stand', '4a6a5a', 'b9a98a', 'veil', '5f7f72', a=((.20, .70), (.36, .80)), b=((-.12, .6), (.06, .50))); corners(s, .42)
def s14(s): grounds(s, LILAC, SAND, OCHRE, .95); s.dome(-.62, .85, .62, 1.0, 'd9a98a', ('c98a5a', 'e2b48a', 'a86a3f')); [s.area([(.30 + .20*i + .1*(j % 2), .42 + .11*j), (.48 + .20*i + .1*(j % 2), .42 + .11*j), (.48 + .20*i + .1*(j % 2), .52 + .11*j), (.30 + .20*i + .1*(j % 2), .52 + .11*j)], ('b8693f', 'd08a5a', 'a5583a')[(i + j) % 3], .009, False) for j in range(5) for i in range(4 - j//2)]; s.man(-.28, .34, 1.32, 1, 'kneel', 'ded4be', '8a6a4a', 'turban', 'f2ecdc', beard='ece8dc', a=((.20, .58), (.36, .46)), b=((-.02, .58), (.22, .44))); s.man(.90, .34, 1.35, -1, 'stand', '3f6f8a', 'e4d6ac', 'cap', 'b0506a', a=((.18, .62), (.24, .74))); corners(s, .42)
def s15(s): s.rays(-.5, 1.9, SEA); s.oval(-.62, 1.95, .17, None, 'f2efdc'); s.hills(.95, .5, LILAC); s.bands(-.1, .85, ROSE, .05, 9); s.area([(-.2, .5), (1.05, .5), (1.05, 1.75), (.86, 1.55), (.70, 1.92), (.42, 1.66), (.20, 1.80), (.06, 1.40), (-.2, 1.30)], 'c9a878', .016, False); s.arch(.48, .5, .52, .92); [s.line([(-.15, .72 + .2*i), (1.0, .72 + .2*i)], .010, 'a5855a', False) for i in range(4)]; s.arch(.48, .5, .52, .92); s.owl(.70, 1.90, .30); s.owl(.20, 1.78, .27); s.horse(-.62, .32, .82, 1, 'ece4d4', '9a8a80', 0); s.man(-.63, .64, .86, 1, 'ride', '3f6f9a', 'd9b45a', 'crown', a=((.16, .70), (.28, .80)), beard='2b2124'); corners(s, .40)
def s16(s): s.rays(0, .95, ('2f4a6a', '3f6080', '274058', '547a94'), 50); s.hills(1.2, .7, ('4a5a80', '6a7a9a', '3a4a6e', '8a98b4')); s.nest([(-.85, .10), (-.7, .55), (0, .72), (.75, .52), (.95, .12), (0, .0)], ('bfe8de', '74c2bd', 'e4f6ea', '4a9aa4', 'd2efe4'), (0, .35)); [s.nest([(q, .36), (q + .11, .44), (q + .24, .37), (q + .31, .43), (q + .31, .30), (q + .24, .35), (q + .11, .29)], ('d9862c', 'f0c45a'), (q + .12, .36), .008) for q in (-.45, .12)]; s.man(-.52, .52, 1.35, 1, 'kneel', '3f8a5a', 'e2d6a0', 'turban', 'eef0e0', beard='f0ece0', a=((.22, .56), (.38, .40))); s.man(.72, .45, 1.35, -1, 'stand', '8a3a4a', 'd9b45a', 'helm', 'c9b04a', cloak='5a3a6a', a=((.18, .66), (.30, .72))); corners(s, .42, ('3a4a78', '6a7ab0', '4a5a90', '9aa8cc', '55659a'))
def s17(s): grounds(s, SAND, SEA, ROSE, .8, (0, 2.0)); s.dome(0, .75, .8, 1.05, 'e6d2a2'); [s.cypress(q, .55, h) for q, h in ((-.92, 1.5), (-.58, 1.15), (.58, 1.15), (.92, 1.5))]; s.nest([(-.30, .02), (-.16, .75), (.16, .75), (.30, .02)], SEA, (0, .3)); [s.nest([(x + r*cos(t), y + r*sin(t)) for t in np.arange(8)/8*tau], c, None, .008) for x, y, r, c in [(q*u, v, .085, (('b0383a', 'e08a7a', 'f4d0a0') if i % 2 else ('d9a93a', 'f4dc8a', 'b06a2a'))) for i, (u, v) in enumerate(((.45, .55), (.72, .42), (.98, .58), (.55, .25), (.85, .20))) for q in (-1, 1)]]; corners(s, .36, ('4f7f55', '86ae74', '3f6b4a', 'b4cc94', '5f8f5f'))
def s18(s): s.rays(0, 1.4, OCHRE); s.area([(-1.05, .4), (1.05, .4), (1.05, 2.0), (-1.05, 2.0)], 'e8dcc0', .016, False); s.nest([(-.98, .5), (-.10, .5), (-.10, 1.92), (-.98, 1.92)], ('4a7f86', '7ab0ac', '5a9094', 'b4d6cc'), (-.6, 1.1)); s.sun(-.36, 1.62, .13); s.nest([(.10, .5), (.98, .5), (.98, 1.92), (.10, 1.92)], ('5a4a7a', '8a7aa6', '6a5a8c', 'c2b6d2'), (.6, 1.1)); s.sun(.36, 1.62, .13); s.nest([(-.07, .4), (.07, .4), (.05, 1.2), (.08, 2.05), (-.08, 2.05), (-.05, 1.2)], ('a83c4a', 'd87a7a', '8a2a3a'), (0, 1.1)); s.bands(-.1, .5, ROSE, .02, 6); s.man(-.62, .28, 1.3, 1, 'stand', 'c98a3a', 'f0e2c0', 'cap', '3f5f6a', a=((.16, .74), (.28, .86))); s.man(.62, .28, 1.3, -1, 'stand', '3f7a86', 'e8dcc0', 'turban', a=((.16, .74), (.28, .86)), beard='4a3a34'); corners(s, .40)


SCENES = [('Leyli və Məcnun', s01), ('Məcnun səhrada', s02), ('Leyli məktəbdə', s03), ('Fərhad dağ çapır', s04), ('Şirin bulaq başında', s05), ('Xosrovun ovu', s06), ('Şəbdiz', s07), ('Bəhram ovda', s08), ('Yeddi günbəz', s09), ('Fitnə pilləkəndə', s10), ('İsgəndər dənizdə', s11), ('Nüşabənin sarayı', s12), ('Sultan və qarı', s13), ('Kərpic kəsən qoca', s14), ('Nuşirəvan və bayquşlar', s15), ('Dirilik suyu', s16), ('Bərdə bağı', s17), ('İki naqqaş', s18)]


def poet(s):
    """The tall picture at the end of the hall, 2.6 by 3.9 m: a poet with a book in front of rays. Nobody knows what Nizami looked like; the face stays general."""
    s.rays(.0, .35, ('f0e8c8', 'e4d8a8', 'f6f0da', 'd9cfa6', 'e8e4d2', 'd8dcc4'), 90); s.hills(.32, .28, ('8fa5b4', 'b6c4c8', '74899a', 'd2d8d2')); s.bands(-.1, .30, ('a5884f', 'c4a86a', '8a7044'), .04, 6); y, h = .16, 3.05
    s.area([(-.40, y + .05), (-.50, y + 1.0), (-.46, y + 1.9), (-.30, y + 2.45), (.0, y + 2.52), (.30, y + 2.44), (.48, y + 1.9), (.50, y + 1.0), (.42, y + .04), (0, y)], '7a6a8c', .02)
    s.area([(-.16, y + .02), (-.20, y + 1.2), (-.12, y + 2.42), (.12, y + 2.42), (.20, y + 1.2), (.17, y + .02)], '4f8f8c', .016); s.nest([(-.44, y + 1.72), (-.10, y + 1.52), (.40, y + 1.62), (.46, y + 1.30), (.30, y + .50), (.10, y + .62), (-.20, y + .95), (-.46, y + 1.25)], ('d8c48c', 'efe2b6', 'c4aa6a', 'e8d8a4', 'b89a5a'), (-.05, y + 1.35))
    for i in range(9): q = -.42 + i*.105; s.line([(q*.6, y + 2.38), (q*1.02, y + 1.5), (q*.98, y + .10)], .014, ('5f5072', '9a8cac')[i % 2] if abs(q) > .17 else ('3a7472', '7ab4ae')[i % 2])
    s.limb([(-.32, y + 2.28), (-.52, y + 1.72), (-.34, y + 1.30)], [.24, .24, .15], '8a7a9c'); s.oval(-.32, y + 1.22, .065, .08, 'b98560'); s.limb([(.32, y + 2.28), (.54, y + 1.80), (.16, y + 1.72)], [.24, .25, .15], '8a7a9c'); s.area([(-.10, y + 1.60), (.18, y + 1.64), (.16, y + 2.02), (-.12, y + 1.98)], '2f7f8a', .016, False); s.line([(-.08, y + 1.66), (.14, y + 1.69)], .014, 'd9b45a', False); s.oval(.10, y + 1.72, .07, .055, 'b98560')
    s.limb([(0, y + 2.40), (.01, y + 2.54)], [.17, .15], 'b98560'); s.head(.02, y + 2.68, 2.55, 1, 'turban', 'eae6d6', '4a3a34', 'b98560', '2b2124')
