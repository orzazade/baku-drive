"""The Nizami Museum in Baku, laid out from five photographs of the front and the two sides (README.md, "How the sizes were found").
x to the right along the front, y to the back, z up from the paving at the front; metres; zero in the middle of the plan, like the first model."""
import numpy as np
from math import sin, cos, pi, tau, hypot
import mason as m, carve, plaster, figure, statues, square
from mason import at, rect, point, arch, moulding, boxes, box, turned, window, tube, lin
from plaster import sheet, quad, pier, flare, balustrade, tiled, ribbon
from atlas import uv, PLACES, rosette

WALL, CREAM, WHITE, STATUE, FOOT = [np.array(c) for c in ((.482, .396, .246), (.755, .710, .610), (.775, .750, .680), (.80, .785, .74), (.40, .372, .31))]
BROWN, GREEN, IRON, ZINC, DARK = lin('5a2c1c')*1.0, lin('1f6a48'), lin('24272a'), lin('d8d6cd'), np.array((.05, .05, .05))
m.TRIM = CREAM; m.TONES = np.array([WHITE*f for f in (1., .985, 1.01, .995, .97)]); m.MORTAR = CREAM*.6
HX, YF, YB = 23.335, -23.05, 22.79                    # outer lines at the foot: the faces of the lower pilasters
YM, HY = (YF + YB)/2, (YB - YF)/2
P, W = 3.90, .66                                       # loggia: one bay, one pilaster
LEDGE, NECK, CAP, CORNICE, FLOOR2, ROOF = 4.05, 11.45, 12.22, 13.75, 13.75, 13.60
GW, UW, UP = -.20, -.36, -.10                          # how far back: lower wall, upper wall, upper pilasters
OUT = .24                                              # the loggia stands before the wings
WING = [11.70, 15.42, 19.14, 22.72]                    # pilasters of a wing
SIDE = (lambda b: np.r_[0, np.cumsum(b)] - sum(b)/2)([3.93]*3 + [4.12]*2 + [4.56] + [4.12]*2 + [3.93]*3); SIDE = SIDE*(2*(HY - .615)/(SIDE[-1] - SIDE[0]))
T = lambda n, flip=False: lambda a, b: uv(n, a, b, flip)


def patina(n=1): return 1 + plaster.dice.normal(0, .012, n)[:, None]
def persian(uc, w, z0, top, n=8, turn=58., rise=.80): return point(uc, w, z0, top, n, turn, rise)
def over(p):
    """The arch line without its foot, from the right jamb over the tip to the left jamb."""
    return p[1:] + [p[0]]


# --- small parts ----------------------------------------------------------------------------------------------------------------------------------------------------------
def niches(k, deep=.030):
    """Upright pointed hollows side by side, as on the capitals."""
    def cut(a, t, side):
        q = k if side == 1 else 2; x = np.abs((a*q) % 1 - .5)*2; y = np.clip((t - .10)/.72, 0, 1); w = np.clip(1.15*(1 - np.clip((y - .55)/.45, 0, 1)**1.3), 0, 1)*.74; e = np.clip((w - x)/.22, 0, 1); return deep*e*((t > .08) & (t < .86))*np.clip((t - .08)/.06, 0, 1)
    return cut

def scallops(k, deep=.022):
    def cut(a, t, side): q = k if side == 1 else 2; x = np.abs((a*q) % 1 - .5)*2; return deep*np.clip((t - (.35 + .55*(1 - x)**.7))/.10, 0, 1)*(t < .97)
    return cut

def pilaster(u, w, d0, d1, z0=LEDGE, neck=NECK, cap=CAP, tone=CREAM, base=True, fine=True, both=(True, True), capd=None):
    """An upper pilaster: block, leafy foot, shaft, capital with a row of hollows under a carved slab."""
    h = w/2; dn = capd if capd is not None else d0; t = tone*patina()[0]
    if base: pier(u - h - .09, u + h + .09, d0, d1 + .07, z0 - .06, z0 + .60, t*.97, top=False); flare(u - h, u + h, d0, d1, [(.11, z0 + .60), (.125, z0 + .64), (.11, z0 + .68), (.085, z0 + .70), (.075, z0 + .78), (.02, z0 + .97), (0, z0 + 1.02)], t, scallops(5) if fine else None, (int(30*fine) or 6, 5 if fine == 1 else 3)); foot = z0 + 1.02
    else: foot = z0
    quad([(u - h - .11, d0, z0 + .60), (u + h + .11, d0, z0 + .60), (u + h + .11, d1 + .11, z0 + .60), (u - h - .11, d1 + .11, z0 + .60)], (0, 0, -1), t*.9) if base else None
    pier(u - h, u + h, d0, d1, foot, neck, t, worn=.010, step=.75)
    flare(u - h, u + h, dn, d1, [(0, neck), (.030, neck + .015), (.035, neck + .05), (.005, neck + .07), (.005, neck + .12), (.03, neck + .30), (.075, neck + .46), (.10, neck + .53), (.10, neck + .55)], t, niches(5) if fine else None, (int(40*fine) or 8, 7 if fine == 1 else 4))
    z = neck + .55; a, b, c = w/2 + .115, d1 + .115, cap - z; carve_ = (lambda A, t_, s: .012*(np.sin(A*(26 if s == 1 else 9)*pi)**2 > .45)*(np.abs(t_ - .52) < .30)*(np.sin(A*(26 if s == 1 else 9)*pi + t_*6) > -.2)) if fine else None
    flare(u - w/2, u + w/2, dn, d1, [(.115, z), (.115, z + c*.70), (.135, z + c*.76), (.135, z + c)], t, carve_, (int(56*fine) or 4, 4 if fine == 1 else 2), dark=14.); quad([(u - a - .02, dn, cap), (u + a + .02, dn, cap), (u + a + .02, b + .02, cap), (u - a - .02, b + .02, cap)], (0, 0, 1), t*.72); quad([(u - a, dn, z), (u + a, dn, z), (u + a, b, z), (u - a, b, z)], (0, 0, -1), t*.85)

def pinnacle(u, d, z, s=1.):
    t = WHITE*patina()[0]; q = lambda *r: [(a*s, z + b*s) for a, b in r]
    box(u - .17*s, u + .17*s, d - .17*s, d + .17*s, z - .02, z + .05*s, tone=t); turned(u, d, q((.10, .05), (.115, .08), (.085, .13), (.085, .20), (.12, .24)), 16, False, tone=t)
    carve.bumpy(u, d, z + .24*s, z + .56*s, lambda w, k: s*(.12 + .105*np.sin(pi*np.clip(k*1.02, 0, 1))**.7 - .016*np.clip(np.cos(w*8 + (k > .52)*pi)*1.6 - .2, 0, 1)*(np.abs(k - .52) > .05)*(k > .06)*(k < .94)), 48, 12, tone=t)
    turned(u, d, q((.12, .56), (.135, .585), (.135, .61), (.105, .63), (.120, .68)), 16, False, tone=t); turned(u, d, q((.120, .68), (.052, 1.24)), 8, tone=t); turned(u, d, q((.052, 1.24), (.066, 1.255), (.066, 1.275), (.036, 1.29)), 10, False, tone=t); carve.balls([(u, d, z + 1.335*s)], .062*s, 10, tone=t)

def ball(u, d, z): t = WHITE*patina()[0]; turned(u, d, [(.085, z), (.085, z + .03), (.045, z + .06), (.045, z + .09)], 10, False, tone=t); carve.balls([(u, d, z + .185)], .115, 14, tone=t); turned(u, d, [(.03, z + .29), (.0, z + .34)], 8, tone=t)

def spots(u, d, z):
    """Two small floodlights on a bracket."""
    for e in (-1, 1): c = np.array([u + e*.13, d, z + .13]); a = np.array([e*.05, .02, .10]); tube([c, c + a*.4, c + a, c + a*1.5], [.03, .055, .075, .085], 10, tone=ZINC*.75); tube([c + a*1.45, c + a*1.52], .076, 10, tone=DARK)
    box(u - .16, u + .16, d - .03, d + .03, z, z + .04, mat='HeroPaint', tone=ZINC*.6, bevel=.005); box(u - .02, u + .02, d - .02, d + .02, z + .03, z + .14, mat='HeroPaint', tone=ZINC*.6, bevel=.004)

def pipe(u, d_low, d_up, turn=.12):
    """A rain pipe: from the gutter down the wall, a step at the ledge, to the ground."""
    P_ = [(u, .30, 13.02), (u, .26, 12.86), (u + turn, d_up + .10, 12.55), (u + turn, d_up + .09, LEDGE + .25), (u + turn, .40, LEDGE - .02), (u + turn, .40, LEDGE - .42), (u + turn*2, d_low + .09, LEDGE - .75), (u + turn*2, d_low + .09, .15)]; q = [np.array(P_[0])]
    for a, b, c in zip(P_[:-2], P_[1:-1], P_[2:]): a, b, c = map(np.array, (a, b, c)); v, w = (a - b)/np.linalg.norm(a - b), (c - b)/np.linalg.norm(c - b); q += [b + v*.07, b + v*.05, b + (v + w)*.012, b + w*.05, b + w*.07]
    tube(q + [np.array(P_[-1])], .055, 8, tone=CREAM*.95)
    for z in (6.2, 8.4, 10.6): box(u + turn - .07, u + turn + .07, d_up, d_up + .15, z, z + .035, mat='HeroPaint', tone=ZINC*.7, bevel=.004)

def drops(u0, u1, d, z0, z1, pitch=.50):
    """The row of stalactites under the ledge."""
    n = max(1, round((u1 - u0)/pitch)); us = u0 + (np.arange(n) + .5)*(u1 - u0)/n; h = z1 - z0; turned(us, np.full(n, d), [(.0, z0), (.045, z0 + h*.10), (.075, z0 + h*.34), (.145, z0 + h*.42), (.155, z0 + h*.62), (.215, z0 + h*.74), (.225, z0 + h)], 8, tone=WHITE*.98)
    for i in range(n - 1): c = (us[i] + us[i + 1])/2; turned(c, d, [(.0, z0 + h*.52), (.04, z0 + h*.60), (.09, z0 + h*.82), (.09, z0 + h)], 6, tone=WHITE*.97)


# --- windows ----------------------------------------------------------------------------------------------------------------------------------------------------------------------
SHOPS = iter(range(10**6))
def shop(uc, w, z0, z1, d):
    """A shop window: a brown frame, one pane, a poet's picture behind it (painted)."""
    p = rect(uc, w, z0, z1); f = .055; q = rect(uc, w - 2*f, z0 + f, z1 - f); m.around(q, [(0, -.06), (0, 0), (f*1.02, 0)], d, 'HeroWood', skip_foot=False, tone=BROWN); k = next(SHOPS)*7 % 18; a = np.array(q); e = .004; mir = False
    s = (a - a.min(0))/np.ptp(a, axis=0)*(1 - 2*e) + e; tu, tz = plaster.dice.normal(0, .003, 2); V = np.stack([a[:, 0], d - .045 + (a[:, 0] - uc)*tu + (a[:, 1] - 1.2)*tz, a[:, 1]], 1); m.put('HeroShop', V, np.tile([-tu, 1, -tz], (4, 1)), m.quads(1), np.stack([(k % 6 + s[:, 0])*341/2048, 1 - (k//6 + 1 - s[:, 1])*682/2048], 1), (.92,)*3); return p

def corbels(uc, w, z, d, t=WHITE):
    """The notched stones in the upper corners of an opening."""
    for e in (-1, 1): h = uc + e*w/2; carve.plate(carve.closed([(h, z), (h - e*.13, z), (h - e*.13, z - .05), (h - e*.085, z - .07), (h - e*.085, z - .14), (h - e*.045, z - .17), (h - e*.03, z - .24), (h, z - .26)]), [], d - .10, d + .002, .006, tone=t, back=True)

def bay_low(u0, u1, kind, k=0):
    """One bay of the ground floor between two pilasters, seen from outside; the wall goes on 3 m under the ground."""
    c = (u0 + u1)/2; top = 3.32; H = []; wide = min(2.17, u1 - u0 - .55)
    if kind in ('shop', 'plain', 'door'):
        A = persian(c, wide, 0., 3.26); w = 1.28 if kind == 'plain' else wide - .47; z0, z1 = (.10, 2.40) if kind == 'shop' else (.26, 2.16) if kind == 'plain' else (.02, 2.36); o = rect(c, w, z0, z1); H = [A]; D = GW + .035
        sheet(A, [o], D, WHITE, .6, drips=[(c - wide/2, c + wide/2, 3.3, .10, .4)]); carve.edge(over(A), [(-.10, 0), (-.085, .035), (-.055, .05), (-.02, .05), (.0, .03), (.012, .0), (.012, -.06)], D, tone=WHITE, shut=False)
        carve.edge(o, [(0, -.32), (0, 0)], D, tone=WHITE*.94); corbels(c, w, z1, D)
        if kind == 'shop': shop(c, w, z0, z1, D - .22)
        elif kind == 'plain': window(rect(c, w, z0, z1), D - .22, cols=(.5,), bars=(.74,), wood=BROWN, kind=range(5, 32, 8))
        else: door(c, w, z0, z1, D - .20, BROWN)
    elif kind == 'name':
        w = 1.62; z0, z1 = .10, 2.40; o = rect(c, w, z0, z1); D = GW + .03; g = 2.86; r = .925; h = .33; R = (r*r + h*h)/(2*h); a = np.arcsin(r/R); seg = [(c + R*sin(x), g + h - R + R*cos(x)) for x in np.linspace(a, -a, 17)]
        o2 = rect(c, w + .10, z0, z1); H = [o]; m.around(o, [(0, -.32), (0, .03), (.11, .03), (.12, 0)], GW, tone=WHITE, skip_foot=False); corbels(c, w, z1, GW + .02); shop(c, w, z0, z1, GW - .20)
        sheet([(c - r, g)] + [(c + r, g)] + seg[1:-1], [], D + .01, WHITE, .5); carve.edge(seg, [(-.06, 0), (-.05, .04), (0, .04), (0, -.06)], D + .01, tone=WHITE, shut=False)
        pier(c - 1.0, c + 1.0, GW, GW + .10, 2.43, 2.93, WHITE, top=True, foot=True, worn=.008); a0 = [(c - .86, GW + .104, 2.47), (c + .86, GW + .104, 2.47), (c + .86, GW + .104, 2.89), (c - .86, GW + .104, 2.89)]; quad(a0, (0, 1, 0), (1, 1, 1), 'HeroTile', 9, uv=T(f'name{k}')); carve.edge(rect(c, 1.72, 2.47, 2.89), [(-.002, .0), (0, .022), (.02, .03), (.05, .03), (.055, 0)], GW + .10, tone=WHITE)
    elif kind == 'gate': gate(c, wide)
    if kind != 'gate': sheet([(u0, -3), (u1, -3), (u1, top), (u0, top)], H, GW, WALL*patina()[0], .5, drips=[(u0, u1, top, .16, .5)])
    # the white band with its stalactites
    quad([(u0, GW + .05, top), (u1, GW + .05, top), (u1, GW + .05, 3.74), (u0, GW + .05, 3.74)], (0, 1, 0), WHITE); quad([(u0, GW, top), (u1, GW, top), (u1, GW + .05, top), (u0, GW + .05, top)], (0, 0, -1), WHITE*.8); drops(u0 + .04, u1 - .04, GW + .05, 3.42, 3.735)

def door(c, w, z0, z1, d, tone):
    m.around(rect(c, w - .16, z0 + .02, z1 - .08), [(0, -.07), (0, 0), (.085, 0)], d, 'HeroWood', skip_foot=False, tone=tone); quad([(c - w/2 + .08, d - .05, z0 + .02), (c + w/2 - .08, d - .05, z0 + .02), (c + w/2 - .08, d - .05, z1 - .08), (c - w/2 + .08, d - .05, z1 - .08)], (0, 1, 0), tone*.9, 'HeroWood')
    for e in (-1, 1):
        x = c + e*(w - .16)/4
        for a, b in ((.20, .95), (1.05, z1 - .30)): m.around(rect(x, (w - .16)/2 - .26, z0 + a, b), [(0, -.018), (0, .012), (.03, .02), (.05, 0)], d - .05, 'HeroWood', skip_foot=False, tone=tone*1.1)
        carve.balls([(c + e*.06, d + .03, z0 + 1.02)], .028, 8, 'HeroPaint', tone=lin('8a6a33'))

def gate(c, w):
    """West door: a deep pointed arch with an iron gate painted green."""
    A = persian(c, 2.75, 0., 3.30, rise=.86); D = GW + .05; I = persian(c, 2.28, .0, 3.02, rise=.86); u0, u1 = c - 1.80, c + 1.80
    sheet([(u0, -3), (u1, -3), (u1, 3.32), (u0, 3.32)], [A], GW, WALL, .5); sheet(A, [I], D, WHITE, .5); carve.edge(over(A), [(-.08, 0), (-.06, .05), (0, .05), (0, -.06)], D, tone=WHITE, shut=False); carve.edge(I, [(0, -1.52), (0, 0)], D, tone=WHITE*.95)
    d = D - 1.2; bk = d - .30; sheet(I, [], bk, DARK*.6, .8); quad([(c - 1.14, bk, .001), (c + 1.14, bk, .001), (c + 1.14, D, .001), (c - 1.14, D, .001)], (0, 0, 1), FOOT*.8, 'HeroStep')
    q = m.grow(I, -.05); lo, hi = q.min(0), q.max(0); carve.edge(q, [(-.03, 0), (-.03, .05), (.045, .05), (.045, 0)], d, 'HeroPaint', tone=GREEN)
    def reach(ax, v): s = [a[1 - ax] + (v - a[ax])/(b[ax] - a[ax])*(b[1 - ax] - a[1 - ax]) for a, b in zip(q, np.roll(q, -1, 0)) if (a[ax] - v)*(b[ax] - v) <= 0 and a[ax] != b[ax]]; return min(s), max(s)
    for x in np.linspace(lo[0], hi[0], 13)[1:-1]: a, b = reach(0, x); box(x - .011, x + .011, d + .005, d + .035, a, b, mat='HeroPaint', tone=GREEN, bevel=0)
    for x in (c - .52, c + .52, c): a, b = reach(0, x); box(x - .03, x + .03, d - .005, d + .055, a, b, mat='HeroPaint', tone=GREEN, bevel=.006)
    for z in (.12, .62, 1.12, 1.62, 2.12, 2.55): a, b = reach(1, z); box(a, b, d + .002, d + .045, z - .016, z + .016, mat='HeroPaint', tone=GREEN, bevel=0)
    box(c - 1.06, c + 1.06, d + .008, d + .030, .10, .62, mat='HeroPaint', tone=GREEN*.9, bevel=0)
    for z in (.87, 1.37, 1.87, 2.33):
        for x in np.linspace(c - .85, c + .85, 6): carve.edge(carve.arc((x, z), .13, 0, 360, 14)[:-1], [(-.009, 0), (-.009, .012), (.009, .012), (.009, 0)], d + .036, 'HeroPaint', tone=GREEN)
    for e in (-1, 1): V = [(c + e*1.137, D - .30 - .42*x, 1.35 + .95*y) for x, y in ((0, 0), (1, 0), (1, 1), (0, 1))]; quad(V, (-e, 0, 0), (1, 1, 1), 'HeroTile', 9, uv=T('rosette'))

LACE = {}
def lace(c, z0, spring, r, d, fine):
    """The pierced frame round a window of the first floor: rings, small leaves, and a crest with a point."""
    inn, out = r + .10, r + .335; t = CREAM*1.02; ring_ = lambda q, z: np.where(z > spring, np.hypot(q, z - spring), np.abs(q)); tip = spring + out + .50
    def crest(q, z): y = np.clip((z - (spring + out - .10))/(tip - spring - out + .10), 0, 1); return np.abs(q) < .40*(1 - y)**.75*(1 + .16*np.cos(y*9)) + .012
    key = (round(r, 3), round(spring - z0, 3), fine)
    if key not in LACE:
        g = np.random.default_rng(5); L = []; n = int((spring - z0)/.115)
        for i in range(n): z = (i + .5)*(spring - z0)/n; L += [(e*(r + .165 + .11*(i % 2)), z, e) for e in (-1, 1)]
        for i in range(11): w = pi*(i + .5)/11; q = r + .165 + .11*(i % 2); L.append((q*cos(w), spring - z0 + q*sin(w), 1 if i < 5 else -1))
        L += [(0, spring - z0 + out + .10, 0), (-.13, spring - z0 + out + .03, 1), (.13, spring - z0 + out + .03, -1), (0, spring - z0 + out + .28, 0)]; LACE[key] = L
    L = LACE[key]
    def H(P):
        q, z = P[..., 0] - c, P[..., 1]; R = ring_(q, z); body = ((R > inn) & (R < out) & (z > z0)) | crest(q, z) & (R > inn); h = np.zeros(q.shape); X = np.stack([q, z - z0], -1)
        for i, (x, y, e) in enumerate(L):
            k = np.hypot(X[..., 0] - x, X[..., 1] - y); near = k < .10
            if near.any(): h = np.where(near, np.maximum(h, np.clip(1 - np.abs(k - .052)/.020, 0, 1)**.6), h); h = np.where(near, np.maximum(h, .9*np.clip(1 - k/.026, 0, 1)**.5), h)
        w = np.sin((X[..., 1] + (R - r)*1.6)*tau/.23)*np.sin((X[..., 1] - (R - r)*1.6)*tau/.23); h = np.maximum(h, .62*np.clip(1 - np.abs(w)*5.5, 0, 1)**.5); rim = np.minimum(np.abs(R - inn - .015), np.abs(R - out + .015)); h = np.where((rim < .018) & ~(crest(q, z) & (R > out - .035)), 1., h); y = z - (spring + out - .10); e = crest(q, z) & (R > out - .035)
        inner = crest(q*1.13, z + .028); h = np.where(e & ~inner, 1., h); return np.where(body & (h > .06), h, 0)
    carve.relief(c - out - .02, c + out + .02, z0, tip + .02, H, d, .042, .0165 if fine else .026, tone=t, dark=.42, sink=.006)

def lace_tiles(c, z0, spring, r, d):
    """The same frame in blue and white tiles, on the west side."""
    a, b = r + .10, r + .32; h = .44; n = 2
    for e in (-1, 1): tiled(*sorted((c + e*a, c + e*b)), z0, spring, d, T('lace'), (.22, h), start=(min(c + e*a, c + e*b), z0))
    w = np.linspace(0, pi, 25); V, N, U = [], [], []
    for i in range(24): V += [(c + q*cos(x), d, spring + q*sin(x)) for q, x in ((a, w[i]), (b, w[i]), (b, w[i + 1]), (a, w[i + 1]))]; k = i//8; U.append(uv('lace', np.array([0, 1, 1, 0.]), np.array([i - 8*k, i - 8*k, i + 1 - 8*k, i + 1 - 8*k])/8))
    m.put('HeroTile', V, np.tile([0, 1., 0], (len(V), 1)), m.quads(24), np.concatenate(U), (1, 1, 1))
    z = spring + b; p = carve.closed([(-.27, -.02), (.27, -.02), (.22, .10), (.16, .13), (.11, .24), (.05, .29), (0, .40), (-.05, .29), (-.11, .24), (-.16, .13), (-.22, .10)]); q = p + [c, z]; carve.tiles([q], d + .004, lambda V: uv('crest', (V[:, 0] - c)/.60 + .5, (V[:, 1] - z + .02)/.44)); carve.edge(q, [(0, 0), (.012, .012), (.022, 0)], d + .004, tone=WHITE)
    carve.edge(carve.join([(c + b, z0)], carve.arc((c, spring), b, 0, 180, 24), [(c - b, z0)]), [(0, -.01), (0, .012), (.018, .012), (.020, -.02)], d, tone=WHITE, shut=False)

def bay_up(u0, u1, fine=True, tiles=False, star=False, d=UW, w2=1.20):
    """One bay of the upper floors: arched window with its frame, band of tiles, square window."""
    c = (u0 + u1)/2; r = .475; z0, spring = 4.86, 6.50; A = arch(c, r + .10, z0 - .10, spring, 18); I = arch(c, r, z0, spring, 18); z2 = (9.90, 12.10); Q = rect(c, w2 + .22, z2[0], z2[1] + .08)
    sheet([(u0, LEDGE - .05), (u1, LEDGE - .05), (u1, CAP - .04), (u0, CAP - .04)], [A, Q], d, WALL*patina()[0], .5, drips=[(u0, u1, 9.62, .10, .7), (c - .8, c + .8, LEDGE + .60, .22, .5)], salt=int(c*10) % 50)
    carve.edge(over(A), [(-.10, -.26), (-.10, .0), (-.07, .035), (-.02, .035), (.0, .004), (.012, -.004), (.012, -.03)], d, tone=CREAM, shut=False); quad([(c - r - .10, d - .26, z0 + .018), (c + r + .10, d - .26, z0 + .018), (c + r + .10, d + .07, z0 - .03), (c - r - .10, d + .07, z0 - .03)], (0, .1, 1), CREAM*.8); pier(c - r - .14, c + r + .14, d, d + .07, z0 - .10, z0 - .03, CREAM, foot=True, worn=.006)
    window(I, d - .15, cols=(.5,), bars=(.66,), frame=.065, sash=.045, wood=BROWN, deep=.06); (lace_tiles(c, z0 - .02, spring, r, d + .012) if tiles else lace(c, z0 - .02, spring, r, d, fine))
    if star: V = [(c + x, d + .010, 8.32 + y) for x, y in ((-.25, -.366), (.25, -.366), (.25, .366), (-.25, .366))]; medal(c, 8.32, d)
    moulding([(u0, d), (u1, d)], [(0, LEDGE + .54), (.05, LEDGE + .56), (.05, LEDGE + .61), (.09, LEDGE + .64), (.09, LEDGE + .69), (0, LEDGE + .72)], caps=False, tint=1.)            # low band
    # square window with its jambs, sill and tiles
    for e in (-1, 1): pier(*sorted((c + e*w2/2, c + e*(w2/2 + .12))), d - .22, d + .045, z2[0] - .02, z2[1] + .083, CREAM, top=True, worn=.008)
    window(rect(c, w2, *z2), d - .13, cols=(.5,), bars=(.70,), frame=.07, sash=.06, wood=BROWN, deep=.06, foot=True); pier(c - w2/2 - .01, c + w2/2 + .01, d - .22, d + .042, z2[1], z2[1] + .083, CREAM, top=True, foot=True, worn=.006); sheet(rect(c, w2, z2[1], z2[1] + .08), [], d - .10, WALL*.8)
    moulding([(u0, d), (u1, d)], [(0, 9.63), (.035, 9.64), (.045, 9.72), (.09, 9.77), (.10, 9.86), (.04, 9.90), (-.24, 9.905)], caps=False); tiled(u0, u1, 9.20, 9.63, d + .008, T('palms'), (.60, .43), start=(c - .3, 9.20)); quad([(u0, d, 9.20), (u1, d, 9.20), (u1, d + .008, 9.20), (u0, d + .008, 9.20)], (0, 0, -1), CREAM*.6)

def medal(c, z, d):
    q = np.array(rosette()) - [.25, .3665]; carve.tiles([q + [c, z]], d + .012, lambda V: uv('rosette', (V[:, 0] - c)/.50 + .5, (V[:, 1] - z)/.733 + .5)); carve.edge(q + [c, z], [(-.004, .012), (.0, .028), (.016, .028), (.02, -.01)], d, tone=WHITE)


# --- the loggia -----------------------------------------------------------------------------------------------------------------------------------------------------------------------
DT = OUT + UP - .27                                    # the plane of the tiles over the arches
DEEP, BACK = .95, -3.05                                # thickness of that wall; the back wall of the gallery
Z = dict(floor=4.72, impost=9.06, spring=9.53, top=11.47, band=11.97, ceiling=11.62)
def loggia_bay(c, i):
    h = (P - W)/2; A = persian(0, 2.32, Z['spring'], 11.04); arc = np.array(over(A)); right = arc[arc[:, 0] >= -1e-9]; left = arc[arc[:, 0] <= 1e-9]; s, t = Z['spring'], Z['top']
    with at(c, 0):
        a, b = PLACES['spandrel'][1]
        for flip, q in ((True, [*right, (0, t), (h, t), (h, s)]), (False, [*left, (-h, s), (-h, t), (0, t)])): carve.tiles([carve.closed(q)], DT, lambda V, f=flip: uv('spandrel', (np.abs(V[:, 0])*-1 + h)/a if f else (V[:, 0] + h)/a, (V[:, 1] - s)/b, f) if 0 else uv('spandrel', (h - np.abs(V[:, 0]))/a, (V[:, 1] - s)/b))
        for e in (-1, 1): quad([(e*h, DT, t), (0, DT, t), (0, DT, Z['band']), (e*h, DT, Z['band'])], (0, 1, 0), (1, 1, 1), 'HeroTile', 9, uv=T('frieze'))
        carve.edge(arc, [(0, -.14), (0, .055), (.02, .085), (.055, .085), (.07, .06), (.235, .06), (.25, .04), (.25, -.02)], DT, tone=WHITE, shut=False)
        for e in (-1, 1): quad([(e*1.16, DT - .02, s), (e*1.41, DT - .02, s), (e*1.41, DT + .085, s), (e*1.16, DT + .085, s)], (0, 0, -1), WHITE*.9)
        ribbon(arc, DT - .14, DT - DEEP + .08, T('soffit'), .90, first=.37, out=-1); carve.edge(arc, [(0, 0), (.0, .08)], DT - DEEP, tone=WHITE*.95, shut=False)
        for e in (-1, 1):
            x0, x1 = 1.12, h; z0, z1 = Z['impost'], s                                                    # the tiled block on the pair of columns
            quad([(e*x0, DT + .035, z0), (e*x1, DT + .035, z0), (e*x1, DT + .035, z1), (e*x0, DT + .035, z1)], (0, 1, 0), (1, 1, 1), 'HeroTile', 9, uv=T('impost'))
            for y0, y1 in ((DT + .035, DT - .455), (DT - .455, DT - DEEP)): quad([(e*x0, y0, z0), (e*x0, y1, z0), (e*x0, y1, z1), (e*x0, y0, z1)], (-e, 0, 0), (1, 1, 1), 'HeroTile', 9, uv=T('impost'))
            quad([(e*x0, DT - DEEP, z0), (e*x1, DT - DEEP, z0), (e*x1, DT + .035, z0), (e*x0, DT + .035, z0)], (0, 0, -1), WHITE*.85); quad([(e*x0, DT - DEEP, z1), (e*x1, DT - DEEP, z1), (e*x1, DT + .035, z1), (e*x0, DT + .035, z1)], (0, 0, 1), WHITE*.8)
            for y in (DT - .20, DT - .70): post(e*(h - .235), y, Z['floor'], Z['impost'])
        # breastwork, pedestal, poet
        for a0, a1 in ((-h, -.36), (.36, h)): quad([(a0, DT + .02, LEDGE - .02), (a1, DT + .02, LEDGE - .02), (a1, DT + .02, 4.64), (a0, DT + .02, 4.64)], (0, 1, 0), WALL)
        moulding([(-h, DT + .02), (h, DT + .02)], [(0, 4.60), (.05, 4.62), (.05, 4.66), (.09, 4.69), (.09, 4.74), (-.45, 4.75)], caps=False); quad([(-h, DT - .43, 4.60), (h, DT - .43, 4.60), (h, DT - .43, 4.75), (-h, DT - .43, 4.75)], (0, -1, 0), CREAM*.8)
        ped = DT + .02; box(-.375, .375, ped - .42, ped + .33, LEDGE - .03, 4.88, tone=WHITE); box(-.425, .425, ped - .47, ped + .38, 4.88, 4.905, tone=WHITE); box(-.45, .45, ped - .50, ped + .405, 4.905, 4.955, tone=WHITE); box(-.34, .34, ped - .38, ped + .295, 4.955, 5.09, tone=WHITE)
        figure.lay(statues.ALL[i](), 0, ped - .05, 5.088, 2.52/1.80, STATUE)
        # ceiling: a field with a border of tiles
        z = Z['ceiling']; quad([(-P/2, BACK, z), (P/2, BACK, z), (P/2, DT - DEEP, z), (-P/2, DT - DEEP, z)], (0, 0, -1), WHITE*.9); y0, y1 = BACK + .35, DT - DEEP - .30
        for (xa, ya), (xb, yb) in (((-1.35, y0), (1.35, y0)), ((-1.35, y1), (1.35, y1)), ((-1.35, y0), (-1.35, y1)), ((1.35, y0), (1.35, y1))): strip((xa, ya), (xb, yb), z - .012, .20)
        carve_beam = box(P/2 - .22, P/2 + .22, BACK, DT - DEEP - .001, z - .38, z + .02, tone=WHITE*.95, bevel=.02) if i < 5 else None

def strip(a, b, z, w):
    """A flat border of tiles on the ceiling, from a to b (u, d)."""
    a, b = np.array(a), np.array(b); l = np.linalg.norm(b - a); t = (b - a)/l; n = np.array([-t[1], t[0]]); k = max(1, round(l/.45)); V, U = [], []; a, b, l = a + t*w/2, b - t*w/2, l - w
    for i in range(k): p, q = a + t*l*i/k, a + t*l*(i + 1)/k; V += [(*(p - n*w/2), z), (*(q - n*w/2), z), (*(q + n*w/2), z), (*(p + n*w/2), z)]; f = i % 2; U.append(uv('border', np.array([f/2, f/2 + .5, f/2 + .5, f/2]), np.array([0, 0, 1, 1.])))
    m.put('HeroTile', V, np.tile([0, 0, -1.], (len(V), 1)), m.quads(k), np.concatenate(U), (1, 1, 1))

def post(u, d, z0, z1, r=.125):
    """An eight-sided column with a leafy foot and a folded capital."""
    t = CREAM*1.02; k = 1/cos(pi/8); box(u - .19, u + .19, d - .19, d + .19, z0 - .02, z0 + .07, tone=t); turned(u, d, [(.21, z0 + .07), (.215, z0 + .12), (.17, z0 + .20), (.14, z0 + .33), (.14, z0 + .36), (r*k, z0 + .38)], 8, tone=t); turned(u, d, [(r*k, z0 + .38), (r*k*.96, z1 - .52)], 8, tone=t); turned(u, d, [(r*k*.96, z1 - .52), (r*k*1.15, z1 - .50), (r*k*1.15, z1 - .46), (r*k, z1 - .44), (r*k, z1 - .40)], 8, tone=t)
    lo = [np.array([r*k*cos(pi/8 + i*pi/4), r*k*sin(pi/8 + i*pi/4), z1 - .40]) for i in range(8)]; mid = [np.array([.185*cos(i*pi/4), .185*sin(i*pi/4), z1 - .24]) for i in range(8)]; h = .205; hi = [np.array([h*max(-1, min(1, 1.5*cos(pi/8 + i*pi/4))), h*max(-1, min(1, 1.5*sin(pi/8 + i*pi/4))), z1 - .11]) for i in range(8)]; V, N = [], []
    def tri(*p): g = np.cross(p[1] - p[0], p[2] - p[0]); c = sum(p)/3; g = g if g@np.array([c[0], c[1], -.02]) > 0 else -g; V.extend(q + [u, d, 0] for q in p); N.extend([g/np.linalg.norm(g)]*3)
    for i in range(8): j = (i + 1) % 8; tri(lo[i - 1], lo[i], mid[i]); tri(lo[i], mid[i], mid[j]); tri(mid[i], mid[j], hi[i]); tri(hi[i - 1], hi[i], mid[i])
    m.put('HeroStone', V, N, np.arange(len(V)).reshape(-1, 3), np.array(V)[:, [0, 2]]/m.TILE, t); box(u - h, u + h, d - h, d + h, z1 - .11, z1 + .002, tone=t); turned(u, d, [(0, z1 - .40), (r, z1 - .40)], 8, tone=t) if 0 else None

def loggia():
    half = 3*P
    for i in range(6): loggia_bay((i - 2.5)*P, i)
    for k in range(-3, 4):
        u = k*P; e = abs(k) == 3; pilaster(u, W, DT - .002, OUT + UP, fine=True); s = np.sign(k)
        for f in ((-1, 1) if not e else (-s,)): quad([(u + f*W/2, DT, LEDGE), (u + f*W/2, DT - DEEP, LEDGE), (u + f*W/2, DT - DEEP, Z['band']), (u + f*W/2, DT, Z['band'])], (f, 0, 0), CREAM)       # the pier behind the pilaster
        a, b = (u - W/2, u + W/2); quad([(a, DT - DEEP, LEDGE), (b, DT - DEEP, LEDGE), (b, DT - DEEP, Z['ceiling']), (a, DT - DEEP, Z['ceiling'])], (0, -1, 0), CREAM)
    x = half - W/2; tiled(-x, x, Z['floor'], 10.02, BACK, T('stars'), (.80, 1.384), start=(0, Z['floor'])); quad([(-x, BACK, 10.02), (x, BACK, 10.02), (x, BACK, Z['ceiling']), (-x, BACK, Z['ceiling'])], (0, 1, 0), WHITE*.92); moulding([(-x, BACK), (x, BACK)], [(0, 10.00), (.06, 10.03), (.08, 10.12), (.0, 10.16)], caps=False, tint=1.)
    for e in (-1, 1):
        with at(e*x, 0, 1 if e < 0 else 3): u0, u1 = sorted((-e*-BACK*-1, -e*(DT - DEEP)*1)) if 0 else sorted(((BACK)*(1 if e < 0 else -1)*-1, (DT - DEEP)*(1 if e < 0 else -1)*-1)); tiled(u0, u1, Z['floor'], 10.02, 0, T('stars'), (.80, 1.384), start=(u0, Z['floor'])); quad([(u0, 0, 10.02), (u1, 0, 10.02), (u1, 0, Z['ceiling']), (u0, 0, Z['ceiling'])], (0, 1, 0), WHITE*.92)
    quad([(-x, BACK, Z['floor']), (x, BACK, Z['floor']), (x, DT, Z['floor']), (-x, DT, Z['floor'])], (0, 0, 1), FOOT, 'HeroStep', 1.2)
    for k in range(-3, 4): spots(k*P, OUT + .12, LEDGE + .02)
    # the underside of the beam over the tiles
    quad([(-x, DT - .001, Z['band']), (x, DT - .001, Z['band']), (x, OUT + UP - .10, Z['band'] + .10), (-x, OUT + UP - .10, Z['band'] + .10)], (0, .3, -1), CREAM*.85)
    beam(-half - W/2 - .02, half + W/2 + .02, OUT + UP - .10, Z['band'] + .10, 12.83); [quad([(e*11.80, OUT + UP - .101, 12.70), (e*12.045, OUT + UP - .101, 12.70), (e*12.045, OUT + UP - .101, 13.07), (e*11.80, OUT + UP - .101, 13.07)], (0, 1, 0), WALL) for e in (-1, 1)]      # and the corners, where the cornice turns

def beam(u0, u1, d, z0=CAP - .04, z1=12.735): quad([(u0, d, z0), (u1, d, z0), (u1, d, z1), (u0, d, z1)], (0, 1, 0), WALL, step=.5)


# --- the upper loggia --------------------------------------------------------------------------------------------------------------------------------------------------------------------
TOP2, NEAR2 = 17.18, .0                                # upper edge of its tiles
def upper_bay(c):
    h = (P - W)/2; D = OUT + UP - .20; q = 2*h/3; s, top = 16.36, 16.86; w = q - .27; arcs = [persian(k*q, w, s, top, 6) for k in (-1, 0, 1)]
    with at(c, 0):
        line = [(-h, s)] + [p for A in arcs for p in [A[0]] + A[2:][::-1][:-1] + [A[1]]] + [(h, s)]; a, b = .62, .458 + .36
        for j, A in enumerate(arcs):                                                    # tiles over each arch, the pattern turned over in the middle
            k = (j - 1)*q; arc = np.array(over(A)); R = arc[arc[:, 0] >= k - 1e-9]; L = arc[arc[:, 0] <= k + 1e-9]
            for f, poly in ((True, [*R, (k, TOP2), (k + q/2, TOP2), (k + q/2, s)]), (False, [*L, (k - q/2, s), (k - q/2, TOP2), (k, TOP2)])): carve.tiles([carve.closed(poly)], D, lambda V, k=k: uv('upper', 1 - (q/2 - np.abs(V[:, 0] - k))/.62 if 0 else (q/2 - np.abs(V[:, 0] - k))/.62, (V[:, 1] - s)/(TOP2 - s)))
            carve.edge(arc, [(0, -.06), (0, .035), (.015, .05), (.10, .05), (.11, .03), (.11, -.01)], D, tone=WHITE, shut=False); ribbon(arc, D - .06, D - .42, T('soffit'), .45, out=-1); carve.edge(arc, [(0, 0), (0, .06)], D - .48, tone=WHITE*.95, shut=False)
        us = np.array([-1.5, -.5, .5, 1.5])*q; us[[0, -1]] = [-h + .06, h - .06]
        for u in us:
            t = CREAM*1.02; r = .088; inner = abs(u) < h - .1; box(u - .135, u + .135 if u < h - .1 else h, D - .47, D + .055, s - .11, s, tone=t) if inner else box(*sorted((np.sign(u)*(h - .225), np.sign(u)*(h + .02))), D - .47, D + .055, s - .11, s, tone=t)
            for d in (D - .10, D - .36): turned(u, d, [(.125, 14.60), (.125, 14.70), (.10, 14.76), (r*1.08, 14.80), (r*1.02, s - .36), (r*1.25, s - .345), (r*1.25, s - .315), (r*1.02, s - .30), (r*1.12, s - .24), (.150, s - .115), (.150, s - .10)], 8, tone=t)
        for j in (-1, 0, 1):
            for e in (-1, 1): x0, x1 = sorted((j*q + e*w/2, j*q + e*q/2)); quad([(x0, D - .48, s), (x1, D - .48, s), (x1, D + .05, s), (x0, D + .05, s)], (0, 0, -1), WHITE*.9)
        balustrade(-h, h, D - .22, D + .06, FLOOR2 - .02, 14.63, [j*q + (k - 1.5)*.205 for j in (-1, 0, 1) for k in range(4)], .105, (13.80, 14.34), WHITE)
        with at(0, -(D - .48), 2): sheet(carve.closed(line + [(h, 17.05), (-h, 17.05)]), [], 0, WHITE*.9, 1.)
        # the wall behind, with three pointed windows
        G = -2.05; H = [persian(k*q, .80, 13.80, 16.10, 6) for k in (-1, 0, 1)]; sheet([(-P/2, FLOOR2), (P/2, FLOOR2), (P/2, 17.0), (-P/2, 17.0)], H, G, WHITE*.93, .8)
        for A in H: m.around(A, [(0, -.16), (0, 0), (0, .03), (.05, .03), (.06, 0)], G, tone=WHITE, skip_foot=False); window(A, G - .08, cols=(.5,), bars=(.66,), frame=.07, sash=.05, wood=lin('8a4a22'), kind=[0, 1, 2, 3, 4, 8, 9, 10, 11])

def upper():
    """The second loggia on the roof: seven piers, six times three arches, a cornice, a cut parapet with spires."""
    X = 3*P + W/2 + .02; D = OUT + UP - .20; F = OUT + UP - .03; L = 10.6; yb = -(L)       # the block goes 10.6 m back
    for i in range(6): upper_bay((i - 2.5)*P)
    for k in range(-3, 4):
        u = k*P; h = W/2 if abs(k) < 3 else W/2 + .02; o = rect(u, 2*h, 14.63, TOP2); g = .155
        side = [(g, 14.90), (g, 16.42), (g*.80, 16.50), (g*.80, 16.66), (g*1.02, 16.80), (g*.80, 16.90), (g*.42, 16.965), (0, 17.02)]; hole = carve.closed([(u + a, b) for a, b in side] + [(u - a, b) for a, b in side[::-1][1:]]); carve.plate(o, [hole], F - .035, F, .008, tone=WHITE); sheet(hole, [], F - .03, WALL, .5)
        ends = (True, True); pier(u - h, u + h, D - .48, F - .034, 14.63, TOP2 if abs(k) < 3 else 17.43, WHITE, sides=ends, worn=0); box(u - h - .06, u + h + .06, D - .30, F + .07, FLOOR2 - .02, 14.57, tone=WHITE); box(u - h - .10, u + h + .10, D - .32, F + .12, 14.56, 14.64, tone=WHITE)
        quad([(u - h, D - .48, 13.75), (u + h, D - .48, 13.75), (u + h, D - .48, TOP2), (u - h, D - .48, TOP2)], (0, -1, 0), WHITE*.9); spots(u, F + .20, 14.64) if abs(k) != 3 else None
        for f in (-1, 1): quad([(u + f*h, D - .48, 13.75), (u + f*h, D - .29, 13.75), (u + f*h, D - .29, 14.63), (u + f*h, D - .48, 14.63)], (f, 0, 0), WHITE)
    quad([(-X, -2.05, 17.0), (X, -2.05, 17.0), (X, D - .48, 17.0), (-X, D - .48, 17.0)], (0, 0, -1), WHITE*.9); quad([(-X, D - .47, 16.99), (X, D - .47, 16.99), (X, D - .47, TOP2), (-X, D - .47, TOP2)], (0, -1, 0), WHITE*.9)
    for e in (-1, 1): quad([(e*3*P, -2.05, FLOOR2), (e*3*P, D - .48, FLOOR2), (e*3*P, D - .48, 17.0), (e*3*P, -2.05, 17.0)], (-e, 0, 0), WHITE*.92)
    quad([(-X, -2.05, FLOOR2 + .005), (X, -2.05, FLOOR2 + .005), (X, D + .06, FLOOR2 + .005), (-X, D + .06, FLOOR2 + .005)], (0, 0, 1), FOOT, 'HeroStep', 1.5)
    # side walls with three blind arches, back wall
    n = 10.6 + F
    for q, e in ((1, 1), (3, -1)):
        with at(e*X, 0, q):
            to = lambda d: -d*e; a, b = sorted((to(D - .479), to(yb))); H = []; tone = WALL
            for k in range(4): c = to(F - .034) + e*(1.75 + 2.35*k); A = persian(c, 1.55, 14.55, 16.80, 7); H.append(A); sheet(A, [], -.10, tone*.97, .6); carve.edge(over(A), [(0, -.10), (0, .03), (.02, .05), (.13, .05), (.145, .0), (.145, -.02)], 0, tone=WHITE, shut=False); quad([(c - .775, -.10, 14.55), (c + .775, -.10, 14.55), (c + .775, 0, 14.55), (c - .775, 0, 14.55)], (0, 0, 1), WHITE*.8)
            sheet([(a, ROOF - .1), (b, ROOF - .1), (b, 17.40), (a, 17.40)], H, 0, tone, .7, drips=[(a, b, 17.4, .14, .8)]); zq = to(F - .034) + e*.36; pier(*sorted((to(F - .034), zq)), -.01, .05, ROOF, 17.43, WHITE, top=True)
    with at(0, -yb, 2):
        us = [(k - 2.5)*P for k in range(6)]; H = [rect(u, 1.2, 14.5, 16.5) for u in us]; sheet([(-X, ROOF - .1), (X, ROOF - .1), (X, 17.40), (-X, 17.40)], H, 0, WALL, .8)
        for A in H: m.around(A, [(0, -.16), (0, .02), (.10, .02), (.11, 0)], 0, tone=CREAM, skip_foot=False); window(A, -.08, cols=(.5,), bars=(.7,), wood=BROWN)
    with at(0, 0):
        path = [(-X, F), (X, F), (X, yb), (-X, yb)]; f = F - OUT
        moulding(path, [(-.24, TOP2), (-.02, TOP2), (-.02, 17.44), (0, 17.45), (.05, 17.47), (.05, 17.52), (.09, 17.55), (.16, 17.60), (.21, 17.70), (.27, 17.78), (.27, 17.84), (.30, 17.87), (.30, 17.93), (-.35, 17.97)], True, wet=.30, tint=1.); m.under([], 0, 0, 0)
        parapet(path, 17.95, 18.90, [[(k - 3)*P for k in range(7)], [F - .36 - k*3.3 for k in range(4)], [(3 - k)*P for k in range(7)], None], X, F, yb)
    slab_(-X, X, yb, F, 17.96)

def slab_(u0, u1, d0, d1, z, mat='HeroRoof', tone=(.55, .55, .54)): quad([(u0, d0, z), (u1, d0, z), (u1, d1, z), (u0, d1, z)], (0, 0, 1), tone, mat, 2.)

def parapet(path, z0, z1, _, X, F, yb):
    """Round the roof of the second loggia: groups of four slots, a spire over each pier, a ball between the groups."""
    t = .24; q = P/3
    def run(us, half, spires, balls=True):
        for a, b in zip(us[:-1], us[1:]):
            k = max(1, round((b - a - .7)/1.1)); w = (b - a - .74)/k; balustrade(a + .36, b - .36, -t, 0, z0 - .02, z1, [a + .37 + (j + .5)*w + (i - 1.5)*.205 for j in range(k) for i in range(4)], .105, (z0 + .06, z0 + .60), WHITE)
            if balls: [ball(a + .37 + j*w, -t/2, z1) for j in range(1, k)]
        for i, u in enumerate(us): box(u - .37, u + .37, -t - .07, .07, z0 - .03, z1 - .06, tone=WHITE); box(u - .42, u + .42, -t - .12, .12, z1 - .06, z1 + .03, tone=WHITE); (pinnacle(u, -t/2, z1 + .03) if spires(i) else ball(u, -t/2, z1 + .03))
    with at(0, -(F - .02), 0): run([k*P for k in range(-3, 4)], X, lambda i: True)
    with at(0, -(yb + .02), 2): run([k*P for k in range(-3, 4)], X, lambda i: False, False)
    ys = np.linspace(-F + .02 + .55, -yb - .55, 4)
    for qn, e in ((1, 1), (3, -1)):
        with at(e*(X - .02), 0, qn):
            u = ys*e; u = np.sort(u)
            for a, b in zip(u[:-1], u[1:]):
                k = max(1, round((b - a - .7)/1.1)); w = (b - a - .74)/k; balustrade(a + .36, b - .36, -t, 0, z0 - .02, z1, [a + .37 + (j + .5)*w + (i - 1.5)*.205 for j in range(k) for i in range(4)], .105, (z0 + .06, z0 + .60), WHITE); [ball(a + .37 + j*w, -t/2, z1) for j in range(1, k)]
            for x in u[1:-1]: box(x - .37, x + .37, -t - .07, .07, z0 - .03, z1 - .06, tone=WHITE); box(x - .42, x + .42, -t - .12, .12, z1 - .06, z1 + .03, tone=WHITE); pinnacle(x, -t/2, z1 + .03)
            for x in (u[0], u[-1]): box(x - .365, x + .365, -t - .065, .065, z0 - .03, z1 - .005, tone=WHITE)


# --- the four sides ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def low_pilaster(u, w, d0=GW, d1=0., both=True):
    t = WHITE*patina()[0]; pier(u - w/2, u + w/2, d0, d1, .46, 3.76, t, worn=.014, step=.55); pier(u - w/2 - .025, u + w/2 + .025, d0, d1 + .025, -3., .46, FOOT*patina()[0], top=True, worn=.014, step=.6)

def rail(us, d, spire, thick=.24, z0=CORNICE, z1=14.72, ends=True):
    """The balustrade on the main cornice between pedestals at us."""
    for a, b in zip(us[:-1], us[1:]):
        n = max(3, int((b - a - .92)/.205)); balustrade(a + .42, b - .42, d - thick, d, z0 - .02, z1, [(a + b)/2 + (i - (n - 1)/2)*.205 for i in range(n)], .115, (z0 + .07, z0 + .66), WHITE)
    for i, u in enumerate(us):
        if not ends and i in (0, len(us) - 1): box(u - .43, u + .43, d - thick - .055, d + .055, z0 - .03, z1 - .031, tone=WHITE); box(u - .48, u + .48, d - thick - .105, d + .105, z1 - .031, z1 + .069, tone=WHITE); continue
        box(u - .43, u + .43, d - thick - .06, d + .06, z0 - .03, z1 - .03, tone=WHITE); box(u - .48, u + .48, d - thick - .11, d + .11, z1 - .03, z1 + .07, tone=WHITE); (pinnacle(u, d - thick/2, z1 + .07) if spire(i) else ball(u, d - thick/2, z1 + .07))

def front():
    with at(0, YF):
        for e in (-1, 1):
            us = [e*x for x in WING]; wl = .92
            for i, u in enumerate(us): low_pilaster(u, wl) if i < 3 else low_pilaster(e*(HX - .30 - wl/2 + .10), wl - .2)
            for i in range(3): a, b = sorted((us[i], us[i + 1])); r = (HX - .30 - wl + .20) if i == 2 else None; lo, hi = a + wl/2, b - wl/2; lo, hi = (lo, r) if (i == 2 and e > 0) else (-r, hi) if i == 2 else (lo, hi); bay_low(lo, hi, 'shop')
            for i in (1, 2): pilaster(us[i], W, UW, UP)
            pilaster(e*22.86, .60, -.60, UP); inner = 3*P + W/2 + .02
            pilaster(e*(inner + .17), .30, UW, UP, base=True, cap=CAP - .006)                                                   # the half pilaster beside the loggia
            for i in range(3): a, b = [(inner + .32, us[1]*e - W/2), (us[1]*e + W/2, us[2]*e - W/2), (us[2]*e + W/2, 22.56)][i]; bay_up(*sorted((e*a, e*b)))
            beam(*sorted((e*(inner - .02), e*(HX + UW + .10))), UW + .10); quad([(e*(inner - .02), UW - .26, CAP - .04), (e*(HX + UW - .20), UW - .26, CAP - .04), (e*(HX + UW + .10), UW + .10, CAP - .04), (e*(inner - .02), UW + .10, CAP - .04)], (0, 0, -1), WALL*.8)
            sheet(rect(e*(inner + .15), .34, LEDGE - .05, CAP), [], UW, WALL)
            x = inner - .025; quad([(e*x, UW, LEDGE - .05), (e*x, OUT + UP - .10, LEDGE - .05), (e*x, OUT + UP - .10, 13.10), (e*x, UW, 13.10)], (e, 0, 0), CREAM)
        for k in range(-2, 3): low_pilaster(k*P, .92)
        for i in range(6): bay_low((i - 3)*P + .46, (i - 2)*P - .46, 'name', i)
        loggia(); upper()
        for e in (-1, 1): us = sorted(e*x for x in (12.50, 15.42, 19.14, HX - .55)); rail(us, -.12, lambda i, e=e: (i == 3) if e > 0 else (i == 0))
        pipe(WING[2] - .50, GW, UW); pipe(-WING[2] + .50, GW, UW, -.12)

def flank(q, west):
    """The two long sides: eleven bays, a door in the middle, five bays between wide pilasters."""
    n = len(SIDE); wide = {3, 5, 6, 8}; wl, wu = .92, W
    with at(0, 0):
        with at(HX if not west else -HX, YM, q):
            s = SIDE if not west else -SIDE[::-1]; end = HY - .30
            for i, u in enumerate(s):
                edge_ = i in (0, n - 1); w = wl + (.28 if i in wide else 0)
                if edge_: low_pilaster(np.sign(u)*(end - .36), .72)
                else: low_pilaster(u, w, GW, .02 if i in wide else 0.)
                pilaster(np.sign(u)*(HY - .775) if edge_ else u, (.60 if edge_ else wu + (.24 if i in wide else 0)), UW, UP + (.05 if i in wide else 0), fine=.5 if not edge_ else True, cap=CAP - .006*edge_)
            for i in range(n - 1):
                hw = lambda j, a, b: (b if j in (0, n - 1) else a + (.14 if j in wide else 0)); lo = (-end + .72) if i == 0 else s[i] + hw(i, wl/2, 0); hi = (end - .72) if i == n - 2 else s[i + 1] - hw(i + 1, wl/2, 0); mid = i == 5
                front_i = i if not west else n - 2 - i
                if mid: gate_bay(lo, hi, west)
                else: bay_low(lo, hi, 'shop' if west or front_i < 4 else 'door' if front_i == 4 else 'plain')
                lo = (-HY + .775 + .30) if i == 0 else s[i] + wu/2 + (.12 if i in wide else 0); hi = (HY - .775 - .30) if i == n - 2 else s[i + 1] - wu/2 - (.12 if i + 1 in wide else 0); bay_up(lo, hi, fine=False, tiles=west, star=3 <= i <= 7)
            e = HY + UW + .10; beam(-e, e, UW + .10); quad([(-e + .3, UW - .26, CAP - .04), (e - .3, UW - .26, CAP - .04), (e, UW + .10, CAP - .04), (-e, UW + .10, CAP - .04)], (0, 0, -1), WALL*.8)
            us = list(s); us[0], us[-1] = -(HY - .55), HY - .55; rail(us, -.12, lambda i: i in (3, 4, 5, 6, 7, 8), ends=False)
            for i in (3, 5, 8): pipe(s[i] + (.62 if i != 5 else -.62), GW, UW, .12 if i != 5 else -.12)

def gate_bay(lo, hi, west):
    c = (lo + hi)/2
    if west: 
        gate(c, 0); [quad([(a, GW, -3), (b, GW, -3), (b, GW, 3.32), (a, GW, 3.32)], (0, 1, 0), WALL) for a, b in ((lo, c - 1.80), (c + 1.80, hi)) if b - a > .01]
        quad([(lo, GW + .05, 3.32), (hi, GW + .05, 3.32), (hi, GW + .05, 3.74), (lo, GW + .05, 3.74)], (0, 1, 0), WHITE); quad([(lo, GW, 3.32), (hi, GW, 3.32), (hi, GW + .05, 3.32), (lo, GW + .05, 3.32)], (0, 0, -1), WHITE*.8); drops(lo + .04, hi - .04, GW + .05, 3.42, 3.735); return
    # the main door to the east: a frame of pale marble higher than the ledge, blue tiles, a deep niche
    w, top, D = 4.30, 4.86, .30; o = rect(c, w, -3., top); I = rect(c, 3.02, 0., 4.42); b = [(0, 0), (.02, -.03), (.10, -.03), (.12, -.07), (.20, -.07)]; t = WHITE*1.0
    sheet(o, [I], D, t, .5); carve.edge(I, [(0, -.09), (0, 0)], D, tone=t); pier(c - w/2, c + w/2, GW - .3, D - .001, -3., top, t, top=True, worn=0) if 0 else None
    for e in (-1, 1): quad([(c + e*w/2, UW - .02, -3), (c + e*w/2, D, -3), (c + e*w/2, D, top), (c + e*w/2, UW - .02, top)], (e, 0, 0), t)
    moulding([(c - w/2, UW), (c - w/2, D), (c + w/2, D), (c + w/2, UW)], [(0, top - .30), (.03, top - .28), (.03, top - .20), (.07, top - .14), (.11, top - .10), (.11, top - .01), (-.5, top + .03)], caps=False); quad([(c - w/2, UW, top), (c + w/2, UW, top), (c + w/2, D, top), (c - w/2, D, top)], (0, 0, 1), t*.8)
    for a, b_ in ((lo, c - w/2), (c + w/2, hi)):
        if b_ - a > .01: quad([(a, GW, -3), (b_, GW, -3), (b_, GW, 3.74), (a, GW, 3.74)], (0, 1, 0), WHITE)
    A = persian(c, 2.36, 0., 4.00, 10, rise=.86); d = D - .09; arc = np.array(over(A)); h = 1.51; z0, z1 = 0., 4.42; zs = min(p[1] for p in A[2:-1])
    for e in (-1, 1):
        q = [p for p in map(tuple, arc) if (p[0] - c)*e >= -1e-9 and p[1] > 1.40]; q = q if e > 0 else q[::-1]; low = (c + e*1.18, 1.40); poly = carve.closed(carve.join([low] + q + [(c, z1), (c + e*h, z1), (c + e*h, 1.40)])); carve.tiles([poly], d, lambda V: uv('sky', (h - np.abs(V[:, 0] - c))/1.55, (V[:, 1] - z1)/3.1 + 1)); quad([(c + e*1.18, d, 0), (c + e*h, d, 0), (c + e*h, d, 1.40), (c + e*1.18, d, 1.40)], (0, 1, 0), t)
    carve.edge(over(A), [(0, -.12), (0, .03), (.02, .055), (.05, .055), (.06, .04), (.20, .04), (.21, -.01)], d, tone=t, shut=False); ribbon(arc, d - .12, d - .52, lambda a, b: uv('border', b, a), .90, out=-1); bk = d - .52
    zt = 2.62; Q = [p for p in map(tuple, arc) if p[1] > zt]; r = [(c + 1.18, zt)] + Q + [(c - 1.18, zt)]; r = carve.join(r); L = carve.closed([p for p in r if p[0] <= c + 1e-9] + [(c, zt)]); R = carve.closed([p for p in r if p[0] >= c - 1e-9] + [(c, zt)])
    for poly in (L, R): carve.tiles([poly], bk, lambda V: uv('tympanum', 1 - np.abs(V[:, 0] - c)/1.20, (V[:, 1] - zt)/1.42))
    tiled(c - 1.18, c + 1.18, zt - .20, zt, bk + .004, T('border'), (.90, .20), start=(c - .45, zt - .20)); deep = bk - 1.30
    m.around(rect(c, 2.36, 0, zt - .20), [(0, -1.30), (0, 0)], bk, tone=t*.8); door(c, 2.36, 0., zt - .20, deep + .02, BROWN*.9); quad([(c - 1.18, deep, .001), (c + 1.18, deep, .001), (c + 1.18, D, .001), (c - 1.18, D, .001)], (0, 0, 1), FOOT, 'HeroStep')
    quad([(c - 1.51, d, .0), (c - 1.18, d, .0), (c - 1.18, D, .0), (c - 1.51, D, 0)], (0, 0, 1), FOOT, 'HeroStep'); quad([(c + 1.18, d, .0), (c + 1.51, d, .0), (c + 1.51, D, .0), (c + 1.18, D, 0)], (0, 0, 1), FOOT, 'HeroStep')
    box(c - 2.72, c - 2.27, .062, .10, 1.28, 2.0, mat='HeroPaint', tone=lin('4a2422'), bevel=.008); box(c + 2.27, c + 2.62, .062, .10, 1.45, 2.0, mat='HeroPaint', tone=lin('2c2a2a'), bevel=.008)

def back():
    """The rear: no photograph of it was found; it follows the wings of the front."""
    with at(0, YB, 2):
        us = np.r_[-np.array(WING[1:][::-1]), np.arange(-3, 4)*P, WING[1:]]; wl = .92; n = len(us)
        for i, u in enumerate(us): low_pilaster(u if 0 < i < n - 1 else np.sign(u)*(HX - .30 - .36), wl if 0 < i < n - 1 else .72); pilaster(u if 0 < i < n - 1 else np.sign(u)*22.86, W if 0 < i < n - 1 else .60, UW if 0 < i < n - 1 else -.60, UP, fine=.5)
        for i in range(n - 1): lo = us[i] + wl/2 if i else -(HX - .30 - .72); hi = us[i + 1] - wl/2 if i < n - 2 else HX - .30 - .72; bay_low(lo, hi, 'plain' if i != 5 else 'door'); bay_up(us[i] + W/2 if i else -22.56, us[i + 1] - W/2 if i < n - 2 else 22.56, fine=False)
        e = HX + UW + .10; beam(-e, e, UW + .10); quad([(-e + .3, UW - .26, CAP - .04), (e - .3, UW - .26, CAP - .04), (e, UW + .10, CAP - .04), (-e, UW + .10, CAP - .04)], (0, 0, -1), WALL*.8); u = list(us); u[0], u[-1] = -(HX - .55), HX - .55; rail(u, -.12, lambda i: i in (0, n - 1))

def corners():
    """Between the pilasters of two sides stands a slim square edge, set back."""
    for x, y, a, b in ((HX, YF, 1, -1), (-HX, YF, -1, -1), (HX, YB, 1, 1), (-HX, YB, -1, 1)):
        for z0, z1, o, t in ((-3., 3.76, .11, WHITE), (LEDGE - .06, CAP - .02, -UW - .10, CREAM)):
            X, Y = x - a*o, y - b*o; far = .75; s = 4
            for q, p0, p1, n in ((0, (X, Y), (X, Y - b*far), (a, 0)), (1, (X, Y), (X - a*far, Y), (0, b))): V = [(p0[0], -p0[1], z0), (p1[0], -p1[1], z0), (p1[0], -p1[1], z1), (p0[0], -p0[1], z1)]; quad(V, (n[0], -n[1], 0), t, step=.9)

def ledges():
    x, f, bk = HX, -YF, -YB; i = 3*P + W/2 + .02; g = 2.10; low = [(x, -YM - g), (x, bk), (-x, bk), (-x, f), (x, f), (x, -YM + g)]
    moulding(low, [(GW - .02, 3.72), (.085, 3.72), (.09, 3.76), (.12, 3.78), (.20, 3.84), (.26, 3.86), (.26, 3.96), (.31, 3.98), (.31, 4.05), (UW - .3, 4.13)], False, wet=.32, tint=1.03, caps=False)
    a, o = UW + .10, .0; up = [(-x, f), (-i, f), (-i, f + OUT), (i, f + OUT), (i, f), (x, f), (x, bk), (-x, bk)]
    prof = [(a - .02, 12.72), (a + .03, 12.74), (a + .03, 12.80), (a + .09, 12.84), (a + .10, 12.90), (a + .18, 12.97), (a + .20, 13.04), (a + .34, 13.12), (a + .36, 13.20), (a + .40, 13.22), (a + .44, 13.34), (a + .52, 13.50), (a + .60, 13.58), (a + .60, 13.70), (-.7, 13.76), (-.7, 13.52)]; moulding(up, prof, True, wet=.50, tint=np.array([.90, .875, .82]))

COURT = (-11.2, 3.7, -5.1, 6.6)
def roof():
    x0, x1, y0, y1 = COURT; X = HX - .35; f, b = YF + .35, YB - .35
    for a, c, e, g in ((-X, X, f, y0), (-X, X, y1, b), (-X, x0, y0, y1), (x1, X, y0, y1)): slab_(a, c, -g, -e, ROOF)
    for q, (cx, cy, h) in enumerate((((x0 + x1)/2, y1, (x1 - x0)/2), (x0, (y0 + y1)/2, (y1 - y0)/2), ((x0 + x1)/2, y0, (x1 - x0)/2), (x1, (y0 + y1)/2, (y1 - y0)/2))):
        with at(cx, cy, q):
            n = 4 if q % 2 == 0 else 3; us = [(-1 + (2*i + 1)/n)*h for i in range(n)]; H = [rect(u, 1.3, a, a + 2.0) for u in us for a in (1.0, 5.2, 9.6)]; sheet([(-h, 0), (h, 0), (h, 13.9), (-h, 13.9)], H, 0, WALL*.95, 1.)
            for A in H: m.around(A, [(0, -.16), (0, 0)], 0, tone=CREAM, skip_foot=False); window(A, -.08, cols=(.5,), bars=(.7,), wood=BROWN)
            quad([(-h, 0, 13.9), (h, 0, 13.9), (h, -.25, 13.9), (-h, -.25, 13.9)], (0, 0, 1), CREAM*.8); quad([(-h - .25, -.25, ROOF - .1), (h + .25, -.25, ROOF - .1), (h + .25, -.25, 13.9), (-h - .25, -.25, 13.9)], (0, -1, 0), CREAM*.9); [quad([(e*h, 0, 13.9), (e*(h + .25), 0, 13.9), (e*(h + .25), -.25, 13.9), (e*h, -.25, 13.9)], (0, 0, 1), CREAM*.8) for e in (-1,)]
    quad([(x0, -y1, .0), (x1, -y1, .0), (x1, -y0, .0), (x0, -y0, 0)], (0, 0, 1), FOOT, 'HeroStep', 2.)
    for x, y, w, l, h in ((12.5, 10.5, 1.6, 2.2, 1.1), (-15., 14., 1.2, 1.2, .9), (14.5, -4., 1.0, 1.6, .8)):
        with at(x, y): box(-w/2, w/2, -l/2, l/2, ROOF - .02, ROOF + h, mat='HeroPaint', tone=ZINC*.45)


def build(parts=None):
    todo = dict(front=front, east=lambda: flank(1, False), west=lambda: flank(3, True), back=back, corners=corners, ledges=ledges, roof=roof, square=square.build)
    for k in parts or todo: todo[k]()


def hull():
    hb = m.hull_box; hb(-HX, HX, YF, YB, -3., LEDGE); hb(-HX + .1, HX - .1, YF + .1, YB - .1, LEDGE, 14.8); hb(-HX - .455, HX + .455, YF - .58, YB + .34, 12.9, 13.75); hb(-12.05, 12.05, YF, YF + 10.6, 14.8, 18.9); hb(HX - .3, HX + .30, YM - 2.15, YM + 2.15, -3., 4.86); square.hull()
