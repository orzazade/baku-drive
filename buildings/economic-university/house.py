"""The main house of the State University of Economics, once the Real School, laid along its outline (shape.py). Local axes as in kit/mason.py: u to the right, d out of the wall, z up."""
import numpy as np
from math import sin, cos, pi, tau, hypot, tan
import mason as m, carve, baroque as b, gothic, palazzo as p, painted
from mason import at, rect, arch, moulding, box, boxes, turned, window, tube
from plaster import sheet, quad, pier
import shape as S

T = p.tone
def pale(): return T(p.PALE)
PTS, SEGS = S.plan(); PATH = [(x, -y) for x, y in PTS]
HEAVY = dict(c=.036, deep=.052, high=.685, length=1.25, even=.05); LONG = dict(c=.040, deep=.055, high=.695, length=3.2, even=.05); SMOOTH = dict(c=.005, deep=.007, high=.45, length=1.05, even=.035); PLAIN = dict(c=.004, deep=.005, high=.50, length=1.2, even=.05)
WARM = np.array(S.STONE)*(1.02, .92, .76)          # the newer, yellower stone on the roof edge
STREET = ('wing', 'strip', 'mid', 'pav', 'corner', 'side')


def on(s): return at(*s.a, s.w/(pi/2))
def span(s, d=0.):
    """From, to of a face d out of the wall. At an inner corner it runs on into the next wall, so that no joint shows a gap."""
    a, q = s.grow(d); return (a - .046 if s.t0 < -.1 else a), (q + .046 if s.t1 < -.1 else q)
def posts():
    """A plain post behind the joint at every corner of the house, so that no look slips through."""
    n = len(PTS)
    for i in range(n):
        a, b_, c = np.array(PTS[i - 1]), np.array(PTS[i]), np.array(PTS[(i + 1) % n]); t = (b_ - a)/np.linalg.norm(b_ - a) - (c - b_)/np.linalg.norm(c - b_); k = np.linalg.norm(t)
        if k < .3: continue
        turn = np.cross((b_ - a)/np.linalg.norm(b_ - a), (c - b_)/np.linalg.norm(c - b_)); q = b_ - t/k*(.115 if turn > 0 else -.115)
        with at(0, 0): turned(q[0], -q[1], [(.0, S.FOOT + .1), (.06, S.FOOT + .1), (.06, 16.6), (.0, 16.6)], 6, True, tone=p.DARKER)
def quoins():
    """Shuts the deep joints where a rough front meets a plain court wall, and the small steps in the line of the walls."""
    for i, s in enumerate(SEGS):
        with on(s):
            if s.kind == 'step': box(-.01, s.L + .01, -.30, -.014, S.FOOT + .1, 16.5, tone=p.DARKER, bevel=0.)
            if s.kind == 'side' and SEGS[i - 1].kind == 'court': box(-.012, .34, -.2, .012, 1.8, 16.5, tone=T(), bevel=0.)
            if s.kind == 'side' and SEGS[(i + 1) % len(SEGS)].kind == 'court': box(s.L - .34, s.L + .012, -.2, .012, 1.8, 16.5, tone=T(), bevel=0.)
def close(s):
    """Shuts the deep joint over the rough courses, where the smooth stone above begins."""
    a, q = span(s); up = .009 if s.kind == 'ret' else 0.; v = .014*(SEGS.index(s) % 2); [box(a + .006, q - .006, -.30, -.012, z - .012 + up - v, z + .03 + v, tone=p.DARKER, bevel=0.) for z in (S.G1, S.S1) if q - a > .1]
def lay(s, z0, z1, holes=(), d=0., style=SMOOTH, **k):
    a, q = span(s, d)
    if q - a > .03: p.rustic(a, q, z0, z1, d, [(c - h, c + h, z0 - 1, z1 + 1) for c, h in holes], ends=s.ends, **{**style, **k})


# --- small parts ----------------------------------------------------------------------------------------------------------------------------------------------
def console(u, d, z0, z1, w=.24, out=.22):
    """A block that hangs under a ledge: a leaf below, a roll above."""
    t = pale(); h = z1 - z0; k = z0 + h*.45; box(u - w*.40, u + w*.40, d - .03, d + out*.45, z0, k + .01, tone=t, bevel=.012); box(u - w*.5, u + w*.5, d - .03, d + out*.85, k, z1 - .05, tone=t, bevel=.02); box(u - w*.58, u + w*.58, d - .03, d + out, z1 - .055, z1, tone=t, bevel=.008)
    b.put(b.acanthus(most=240), u, d + out*.80 + .013, k + .01, (w*.80/.34, .5, h*.45/.50), tone=t, dirt=.3)

def cooler(u, d, z):
    """An air conditioner on two arms."""
    p.cooler(u, d + .06, z); [box(u + e*.24 - .012, u + e*.24 + .012, d - .02, d + .36, z - .035, z - .005, mat='HeroPaint', tone=(.35, .35, .34), bevel=0.) for e in (-1, 1)]

def frame(c, z0, z1, d=0., w=S.WIDE, low=.24, top=.20, side=.15, out=.035, split=.68):
    """A window in a flat stone surround that closes the hole in the wall."""
    o = rect(c, w, z0, z1); carve.plate([(c - w/2 - side, z0 - low), (c + w/2 + side, z0 - low), (c + w/2 + side, z1 + top), (c - w/2 - side, z1 + top)], [o], d - .30, d + out, tone=pale(), bevel=.010); p.glass(c, w, z0, z1, d - .17, split)
    m.around(o, [(.05, .001), (.06, .022), (.10, .022), (.11, .001)], d + out, tone=pale(), skip_foot=False)

def panel(c, w, z0, z1, d=0.): carve.edge(rect(c, w, z0, z1), [(-.045, -.01), (-.040, .028), (.0, .028), (.012, -.01)], d, tone=pale())

def low(s): return (-.60, .72) if s.b[0] < S.CX - S.HALF - .3 and s.kind in ('side', 'corner', 'step') else (-.30, .78) if s.b[0] < S.CX - S.HALF - .3 else (.47, 1.0)          # the street falls to the left, there the cellar windows are taller
def cellar(c, d, z0=.47, z1=1.0, w=.95):
    o = rect(c, w, z0, z1); carve.edge(o, [(-.006, -.26), (-.006, .003), (.014, .004)], d, tone=p.DARKER); m.flat(rect(c, w + .04, z0 - .02, z1 + .02), d - .24, 'HeroPaint', p.IRON*.4)
    if z1 - z0 > .8: z = (z0 + z1)/2; [tube([(c + e*(w/2 - .05)*sin(t*pi), d - .10, z0 + t*(z1 - z0)) for t in np.linspace(0, 1, 11)], .009, 4, tone=p.IRON) for e in (-1, 1)]; m.flat(rect(c, w*.42, z0 + .1, z1 - .1), d - .225, 'HeroPane', (.55,)*3, uv=[(.80, .30), (.82, .30), (.82, .42), (.80, .42)])
    for i in range(7): x = c - w/2 + (i + .5)*w/7; tube([(x, d - .10, z0 - .01), (x, d - .10, z1 + .01)], .008, 4, tone=p.IRON)
    for z in (z0 + .16, z1 - .16): tube([(c - w/2, d - .10, z), (c + w/2, d - .10, z)], .008, 4, tone=p.IRON)

def slim(u, w=.50, d=0., z0=S.T0, z1=S.T1, sunk=True):
    """The flat pillar between two windows of the top floor."""
    t = pale(); pier(u - w/2, u + w/2, d - .01, d + .10, z0, z1, t, worn=.008); box(u - w/2 - .03, u + w/2 + .03, d - .01, d + .14, z0 - .01, z0 + .16, tone=t, bevel=.012)
    for a, q, o in ((z1 - .62, z1 - .54, .03), (z1 - .16, z1 + .01, .05)): box(u - w/2 - o, u + w/2 + o, d - .01, d + .10 + o, a, q, tone=t, bevel=.012)
    if sunk: panel(u, w - .20, z0 + .36, z1 - .80, d + .10)

def flutes(u, w=.42):
    """Three upright bars in the frieze."""
    for k in (-1, 0, 1): box(u + k*w*.36 - w*.11, u + k*w*.36 + w*.11, -.02, .035, S.FRZ + .10, S.FRZ + .62, tone=pale(), bevel=.015)

def pipe(u, d=0., top=16.45):
    t = np.array((.60, .52, .39)); L = [(top, .66), (top - .3, .58), (15.75, .13), (12.55, .13), (12.25, .34), (11.40, .36), (10.75, .13), (7.75, .13), (7.40, .27), (6.60, .27), (5.95, .12), (2.90, .12), (2.55, .24), (1.75, .24), (1.35, .18), (-1.5, .18)]
    for (za, da), (zb, db) in zip(L[:-1], L[1:]): a, q = np.array((u, d + da, za)), np.array((u, d + db, zb)); e = (q - a)/np.linalg.norm(q - a)*.025; tube([a - e, q + e], .055, 8, tone=t)
    turned(u, d + .66, [(.06, top - .06), (.10, top + .02), (.15, top + .16), (.15, top + .22), (.06, top + .23)], 10, False, mat='HeroPaint', tone=t)


def lamp(u, d, z, long=0.):
    """A black flood light on a ledge, as they stand on all of them."""
    k = (.030, .030, .032); w = long/2 or .10
    if long: box(u - w, u + w, d - .02, d + .12, z - .03, z + .05, mat='HeroPaint', tone=k, bevel=0.)
    else: box(u - .02, u + .02, d - .05, d + .12, z - .02, z + .06, mat='HeroPaint', tone=k, bevel=0.); box(u - w, u + w, d + .08, d + .20, z + .02, z + .23, mat='HeroPaint', tone=k, bevel=.012)

SILL = -.45
def side_door(c):
    """The door to the lane: a plain surround and a stone roof on two scrolls."""
    w, h, D, q = .80, 3.70, 1.12, S.G1 + .02; carve.plate([(c - D, SILL), (c - w, SILL), (c - w, h), (c + w, h), (c + w, SILL), (c + D, SILL), (c + D, q), (c - D, q)], [], -.50, .055, tone=T(), bevel=.01); box(c - D, c + D, -.5, .10, -.64, SILL + .01, mat='HeroStep', tone=T(p.STONE*.7), bevel=.02); carve.edge([(c + w, SILL + .01), (c + w, h), (c - w, h), (c - w, SILL + .01)], [(.0, .05), (.02, .09), (.12, .11), (.14, .08), (.24, .09), (.26, .05)], 0., tone=pale(), shut=False, ends=True)
    t = np.array(S.DOOR)*1.1; box(c - w, c + w, -.42, -.35, SILL, h + .01, mat='HeroWood', tone=t*.6, bevel=0.); m.flat(rect(c, 2*w - .16, 2.72, h - .08), -.33, 'HeroPane', (.8,)*3, uv=[(.80, .30), (.86, .30), (.86, .36), (.80, .36)]); [box(c - w, c + w, -.36, -.28, a, a + .09, mat='HeroWood', tone=t, bevel=.01) for a in (2.62, h - .09)]
    for e in (-1, 1):
        a, b_ = sorted((c + e*.01, c + e*(w - .01))); u = (a + b_)/2; box(a, b_, -.36, -.30, SILL + .02, 2.63, mat='HeroWood', tone=t*p.dice.uniform(.92, 1.08), bevel=.01); [carve.edge(rect(u, .50, *z), [(-.05, -.005), (-.04, .03), (.0, .035), (.02, -.005)], -.30, 'HeroWood', tone=t*1.15) for z in ((-.25, .45), (.62, 1.55), (1.72, 2.45))]
        b.put(b.bracket(.30, .98, .70, head=False), c + e*1.02, .0, 4.42, (1., 1., 1.), tone=pale(), dirt=.2)
    box(c - 1.42, c + 1.42, -.03, .86, 5.44, 5.58, tone=pale(), bevel=.03); box(c - 1.54, c + 1.54, -.03, .98, 5.57, 5.76, tone=pale(), bevel=.05); box(c - 1.46, c + 1.46, -.03, .90, 5.75, 5.84, mat='HeroZinc', tone=S.SLATE*2., bevel=.02)

def clock(u, z):
    """The round street clock on a scrolled arm at the corner."""
    k = (.030, .030, .032); q = dict(mat='HeroPaint', tone=k); tube([(u, -.02, z + .75), (u, 1.05, z + .75)], .022, 6, **q); tube([(u, .0, z + .40), (u, .35, z + .52), (u, .62, z + .74)], .014, 6, **q); tube([(u, .68, z + .75), (u, .68, z + .36)], .016, 6, **q); box(u - .05, u + .05, -.01, .03, z + .28, z + .9, bevel=.01, **q)
    n = 20; C = [(.68 + .40*cos(a), z + .40*sin(a)) for a in np.linspace(0, 2*pi, n, endpoint=False)]; side(C, u - .11, u + .11, 'HeroPaint', k); side([(.68 + .33*cos(a), z + .33*sin(a)) for a in np.linspace(0, 2*pi, n, endpoint=False)], u - .125, u + .125, 'HeroPaint', (.60, .60, .57))
    for a, l in ((2.2, .20), (.9, .28)): tube([(u + .13, .68, z), (u + .13, .68 + l*cos(a), z + l*sin(a))], .013, 4, **q); tube([(u - .13, .68, z), (u - .13, .68 + l*cos(a), z + l*sin(a))], .013, 4, **q)

def side(C, u0, u1, mat, tone):
    """A disc that stands across the wall: C in (d, z), from u0 to u1."""
    C = np.array(C); n = len(C); c = C.mean(0)
    for i in range(n):
        a, q = C[i], C[(i + 1) % n]; e = (a + q)/2 - c; e = e/np.linalg.norm(e); quad([(u0, *a), (u1, *a), (u1, *q), (u0, *q)], (0., *e), tone, mat, 1.)
        for u, k in ((u0, -1.), (u1, 1.)): quad([(u, *c), (u, *a), (u, *((a + q)/2)), (u, *q)], (k, 0., 0.), tone, mat, 1.)


# --- one wall ----------------------------------------------------------------------------------------------------------------------------------------------------
def storeys(s, X=(), plain=False, top=S.T1, door=None):
    """All the stone of a wall from the ground to the ledge under the frieze, open at the windows X."""
    f = S.WIDE/2 + .135; H = [(x, f) for x in X]; a, q = (PLAIN, PLAIN) if plain else (HEAVY, LONG); lo, hi = low(s); up = .007 if s.kind in ('corner', 'side', 'ret') else 0.; D = [(door, 1.114)] if door is not None else []; N = [h for h in H if h[0] != door]
    for z0, z1, k in ((S.FOOT, lo, ()), (lo, hi, [(x, .475) for x, _ in N if not plain] + D), (hi, S.BASE + .02, D)): lay(s, z0, z1, k, .057 if s.kind == 'step' else .05, SMOOTH, high=.55, length=1.5)
    lay(s, S.BASE + .10, S.SILL1 + .02, D, 0., SMOOTH); lay(s, S.G0 - .02, S.G1, N + D, 0., a); lay(s, S.G1 + up, S.BELT1 + .03, (), 0., SMOOTH); lay(s, S.BELT1 + .30, S.SILL2 + .02, (), 0., SMOOTH)
    lay(s, S.S0 - .02, S.S1, H, 0., q); lay(s, S.S1 + up, S.BELT2 + .03, (), 0., SMOOTH); lay(s, S.BELT2 + .22, S.SILL3 + .02, (), 0., SMOOTH); lay(s, S.T0 - .02, S.T1 + (.03 if s.kind != 'ret' else -.30), H if top == S.T1 else (), 0., SMOOTH)
    if s.kind != 'ret': lay(s, S.FRZ - .03, 16.60, (), 0., SMOOTH)
    if not plain: close(s)

def openings(X, plain=False, s=None, door=None, arched=None):
    for x in X:
        if x != door: frame(x, *S.W1)
        frame(x, *S.W2, top=.15); frame(x, *S.W3, top=.17, low=.26, out=.02 if not plain else .035)
        if plain: continue
        if x != door: cellar(x, .05, *low(s))
        if x == arched: A = [(x + .86*cos(a), .62 + .30*sin(a)) for a in np.linspace(0, pi, 17)]; carve.edge([(x + .86, -.9)] + A + [(x - .86, -.9)], [(-.0, .04), (.02, .12), (.10, .14), (.16, .10), (.17, .04)], 0., tone=pale(), shut=False, ends=True)
        panel(x, 1.14, 6.68, 7.20); panel(x, 1.14, 11.40, 11.98); lamp(x, .22, S.BELT1 + .42, .5); console(x, 0., 10.48, S.BELT2 + .02); box(x - .74, x + .74, -.02, .075, 10.60, 10.70, tone=pale(), bevel=.012)

def long_wall(s, first=False):
    X, B, gap = S.bays('wing' if s.kind == 'wing' else 'side', s.L, first); A = [x for g in X for x in g]; one = [g[0] for g in X if len(g) == 1]; one = one[0] if one else None; storeys(s, A, door=one); openings(A, s=s, door=one, arched=X[-1][0] if one else None)
    if one: side_door(one)
    for g in X:
        for a, q in zip(g[:-1], g[1:]):
            slim((a + q)/2, .50 if q - a < 2.6 else .72); flutes((a + q)/2); lamp((a + q)/2, .05, S.SILL3 + .16); lamp((a + q)/2, .05, S.SILL2 + .16)
            if p.dice.random() < .20: cooler((a + q)/2, .11, 13.6 + p.dice.uniform(-.1, .2))
            if p.dice.random() < .20: cooler((a + q)/2, 0., 8.6 + p.dice.uniform(-.1, .5))
            if p.dice.random() < .14: cooler((a + q)/2, 0., 3.7 + p.dice.uniform(-.1, .5))
        for x, e in ((g[0], -1), (g[-1], 1)):
            u = x + e*.98
            if .3 < u < s.L - .3: slim(u, .40); flutes(u)
    for u in B:
        if gap > 4.2: slim(u, .9, sunk=True); flutes(u)
        else: panel(u, .8, 12.75, 14.75)
        pipe(u + (gap/2 - 1.35))
    return A

def pavilion(s, left):
    """The end of a wing: rough courses below, coupled pilasters and a carved field above, a round gable on the roof."""
    storeys(s, top=0); c = s.L/2 + (-.38 if left else .38)
    for e in (-1, 1):
        for q in (2.62, 3.58): p.pilaster(c + e*q, .70, -.01, .15, S.T0, S.T1 + .02, .64)
        panel(c + e*3.1, 1.3, 11.42, 11.94); panel(c + e*3.1, 1.3, 6.70, 7.16)
    o = rect(c, 3.75, 12.72, 14.92); carve.edge(o, [(-.13, -.01), (-.12, .06), (-.06, .07), (-.03, .03), (.0, .03), (.01, -.01)], 0., tone=pale()); carve.relief(c - 1.80, c + 1.80, 12.80, 14.84, rich(c, 13.82, 1.80, 1.02), 0., .17, step=.024, tone=pale())
    carve.relief(c - 1.75, c + 1.75, 11.46, 11.90, gothic.vine(c - 1.75, c + 1.75, 11.46, 11.90, 11 + left), 0., .05, step=.022, tone=pale()); carve.relief(c - 1.75, c + 1.75, 15.66, 16.12, gothic.vine(c - 1.75, c + 1.75, 15.66, 16.12, 17 + left), 0., .045, step=.024, tone=pale())
    # attic
    d = .30; t = pale; z0, z1 = S.CORN - .02, 18.30; a, q = .15, s.L - .15; box(a, q, d - .50, d, z0, z1 - .12, tone=T(), bevel=.015); box(a - .06, q + .06, d - .56, d + .07, z1 - .13, z1, tone=t(), bevel=.03)
    for x in (a + .47, c - 2.75, c + 2.75, q - .47): box(x - .5, x + .5, d - .56, d + .06, z0, z1 - .10, tone=T(), bevel=.015); box(x - .57, x + .57, d - .62, d + .13, z1 - .14, z1 + .05, tone=t(), bevel=.03)
    u = .72 if left else s.L - .72; box(u - .50, u + .50, d - .56, d + .02, z1 - .02, 19.62, tone=T(), bevel=.015); box(u - .57, u + .57, d - .63, d + .09, 19.60, 19.76, tone=t(), bevel=.03); panel(u, .62, 18.62, 19.32, d + .02)
    for a_, q_ in ((a + 1.15, c - 3.35), (c - 2.15, c + 2.15), (c + 3.35, q - 1.15)): panel((a_ + q_)/2, q_ - a_, 17.45, 17.92, d) if q_ - a_ > .5 else None
    r = 2.0; h = 2.05; A = [(c + r*cos(w), z1 + h*sin(w)) for w in np.linspace(0, pi, 29)]; carve.plate(A, [], d - .50, d - .04, tone=T(WARM)); sheet(A, [], d - .50, WARM, .9, back=True)
    carve.edge(A[::-1], [(-.30, -.44), (-.30, .05), (-.22, .08), (-.10, .08), (-.04, .14), (.06, .14), (.07, -.44), (-.30, -.44)], d - .04, tone=T(WARM), shut=False, ends=True); carve.relief(c - 1.05, c + 1.05, z1 + .10, z1 + 1.42, shield(c, z1 + .74, .62), d - .04, .10, step=.024, tone=T(WARM))

def shield(c, z, k=1.):
    """Heights of a carved field: an oval shield, leaves and fruit to both sides."""
    def H(P):
        e = np.hypot((P[..., 0] - c)/(.40*k), (P[..., 1] - z)/(.58*k)); h = np.where(e < 1, .55 + .25*np.sqrt(np.clip(1 - e*e, 0, 1)), 0); h = np.maximum(h, np.clip(1 - np.abs(e - 1.12)/.16, 0, 1))
        for s in (-1, 1):
            h = np.maximum(h, carve.fruit(P, np.array([(c + s*.55*k, z + .75*k), (c + s*1.0*k, z + .35*k), (c + s*1.55*k, z + .62*k)]), .20*k, 5 + s)); h = np.maximum(h, .9*carve.stroke(P, np.array(carve.curl((c + s*1.02*k, z - .30*k), .42*k, 90, 1.5, 24, s)), np.linspace(.11*k, .05*k, 25)[:len(carve.curl((0, 0), 1, 0, 1.5, 24, 1))], .9))
            for a, l in ((20, .85), (-20, .80), (-55, .70), (60, .55)): w = np.radians(a); f = np.array((c + s*.50*k, z + .5*k*sin(w))); h = np.maximum(h, carve.leaf(P, f, f + np.array((s*cos(w), sin(w)))*l*k, .26*k, .85, 3))
        return h
    return H

def rich(c, z, w, h):
    """The carved field of the end pavilions: a vase in the middle, big rolled leaves that fill it to the edge."""
    def H(P):
        Q = np.stack([np.abs(P[..., 0] - c), P[..., 1] - z], -1); g = np.zeros(Q.shape[:-1])
        for (x, y), r, a, k, sg in (((.92, .42), .40, 200, 1.6, 1), ((.88, -.50), .40, 120, 1.6, -1), ((1.48, -.05), .28, 90, 1.5, 1), ((1.50, .70), .22, 240, 1.4, -1), ((1.52, -.72), .20, 60, 1.4, 1), ((.42, .74), .20, 270, 1.4, -1)):
            C = np.array(carve.curl((x, y), r, a, k, 26, sg)); g = np.maximum(g, .95*carve.stroke(Q, C, np.linspace(.105, .05, len(C))*(r/.36)**.5, .9)); e = np.hypot(Q[..., 0] - x, Q[..., 1] - y)/(r*.30); g = np.maximum(g, np.where(e < 1, .75 + .25*np.sqrt(np.clip(1 - e*e, 0, 1)), 0))
            for i in range(5): t = np.radians(a + 72*i); f = np.array((x + r*1.0*cos(t), y + r*1.0*sin(t))); g = np.maximum(g, .85*carve.leaf(Q, f, f + np.array((cos(t + .7*sg), sin(t + .7*sg)))*r*.95, r*.40, .85, 3))
        for y, r0, r1, k in ((-.82, .30, .10, .7), (-.35, .30, .34, .9), (.10, .16, .10, .8), (.42, .22, .20, 1.)): e = np.hypot(Q[..., 0]/r0, (Q[..., 1] - y)/r1); g = np.maximum(g, np.where(e < 1, k*(.5 + .5*np.sqrt(np.clip(1 - e*e, 0, 1))), 0))
        return np.maximum(g, .8*carve.stroke(Q, np.array([(.0, -.98), (.0, .95)]), .06, .7))
    return H

def strip(s, right):
    """The narrow piece between the middle and a wing."""
    storeys(s, top=0); c = s.L*(.42 if right else .58)
    for e in (-1, 1): p.pilaster(c + e*.42, .62, -.01, .13, S.T0, S.T1 + .02, .56)
    panel(c, 1.5, 11.42, 11.94); panel(c, 1.5, 6.70, 7.16); panel(c, 1.5, 15.66, 16.16)


# --- the middle -----------------------------------------------------------------------------------------------------------------------------------------------------
def middle(s):
    c = s.L/2; G = [c + e*x for x in S.GWIN for e in (-1, 1)]; A = [c + k*S.PITCH for k in range(-2, 3)]; f = S.WIDE/2 + .135; DW = 1.62; R = S.ARC
    door = [(c, DW)]; g = 1.36          # half the width of a double window with its frame
    for z0, z1, k in ((S.FOOT, .47, ()), (.47, 1.0, [(x, .475) for x in G]), (1.0, S.BASE + .02, ())): lay(s, z0, z1, [*k, *door] if z0 > 0 else (), .05, SMOOTH, high=.55, length=1.5)
    lay(s, .0, .47, door, .052, SMOOTH, high=.55, length=1.5)
    lay(s, S.BASE + .10, S.SILL1 + .02, door, 0., SMOOTH); lay(s, S.G0 - .02, S.G1, [(x, f) for x in G] + door, 0., HEAVY); lay(s, S.G1, S.BELT1 + .03, door, 0., SMOOTH); lay(s, S.BELT1 + .30, S.SILL2 + .02, (), 0., SMOOTH)
    lay(s, S.S0 - .02, S.S1, [(x, g) for x in A], 0., LONG); lay(s, S.S1, S.BELT2 + .03, (), 0., SMOOTH); lay(s, S.BELT2 + .22, S.SILL3 + .02, (), 0., SMOOTH)
    close(s)
    for x in G: frame(x, *S.W1); cellar(x, .05); panel(x, 1.3, 1.92, 2.42)
    for x in A:
        z0, z1 = S.W2; o = [rect(x + e*.755, .86, z0, z1) for e in (-1, 1)]; carve.plate(rect(x, 2*g + .02, z0 - .21, z1 + .17), o, -.30, .035, tone=pale(), bevel=.01)
        for e in (-1, 1): p.glass(x + e*.755, .86, z0, z1, -.17); panel(x + e*.755, .84, 6.72, 7.14)
        t = pale(); pier(x - .19, x + .19, .02, .11, z0 - .16, z1 - .26, t, worn=.01); [box(x + k*.095 - .022, x + k*.095 + .022, .10, .122, z0 + .25, z1 - .36, tone=t*.95, bevel=.008) for k in (-1, 0, 1)]; box(x - .23, x + .23, .02, .15, z0 - .17, z0 + .10, tone=t, bevel=.015); b.put(b.flat_capital(.44, .42, .10), x, .04, z1 - .30, (.95, 1.05, 1.), tone=t, dirt=.15); box(x - .24, x + .24, .02, .17, z1 + .10, z1 + .20, tone=t, bevel=.01)
        box(x - g - .06, x + g + .06, -.02, .09, z1 + .19, z1 + .30, tone=pale(), bevel=.012); panel(x, 2.5, 11.42, 11.94)
    for k in range(-2, 2): u = c + (k + .5)*S.PITCH; box(u - .52, u + .52, -.03, .05, 11.24, 12.12, tone=T(), bevel=.015)
    # the hall behind five arches
    top = S.MCAP; a, q = s.grow(0.); sheet([(a, S.T0 - .02), (q, S.T0 - .02), (q, S.MARCH + .05), (a, S.MARCH + .05)], [arch(x, R, 12.60, S.ARCZ, 24) for x in A], 0., T(), .6, drips=[(a, q, S.MARCH, .16, 1.0), (a, q, S.ARCZ - .3, .08, .8)])
    for x in A: arched(x, R)
    for k in range(-2, 2): p.pilaster(c + (k + .5)*S.PITCH, .92, -.01, .15, S.T0, S.MARCH + .01, .86)
    for e in (-1, 1): u = c + e*(S.HALF - .62); p.pilaster(u, 1.30, -.01, .13, S.T0, S.MARCH + .01, .86)
    entrance(c, DW)
    for u, d, z in ((c - 6.2, 0., 9.0), (c - 6.2, 0., 8.35), (c + 2.1, 0., 8.9), (c + 1.95, 0., 8.2), (c + 6.3, 0., 8.1), (c - 6.0, 0., 3.6), (c + 6.2, 0., 3.9), (c + 9.7, 0., 3.85), (c - 6.35, .13, 15.0), (c + 2.2, .13, 15.05)): cooler(u, d, z)

def arched(c, r):
    z0, sp = 12.60, S.ARCZ; o = arch(c, r, z0, sp, 24); carve.edge(o, [(0, -.32), (0, .001)], 0., tone=p.DARKER); d = -.18; w = np.asarray(p.BROWN)
    window(rect(c, 2*r + .02, z0, sp), d, cols=(.25, .5, .75), bars=(.27, .63), frame=.06, sash=.05, wood=w, kind=p.PANES); window([(c - r - .01, sp), (c + r + .01, sp)] + [(c + (r + .01)*cos(a), sp + (r + .01)*sin(a)) for a in np.linspace(0, pi, 25)[1:-1]], d, cols=(), bars=(), frame=.06, wood=w, kind=p.PANES)
    q = [(c + r*.52*cos(a), sp + r*.52*sin(a)) for a in np.linspace(0, pi, 17)]; carve.edge(q, [(-.026, -.05), (-.026, .002), (.026, .002), (.026, -.05)], d, 'HeroWood', w, shut=False)
    for a in (38, 90, 142): e = np.array((cos(np.radians(a)), sin(np.radians(a)))); m.rib([tuple(np.array((c, sp)) + e*r*k) for k in (.56, .93)], .05, d - .05, .05, 'HeroWood', w)
    A = [(c + r*cos(a), sp + r*sin(a)) for a in np.linspace(0, pi, 29)]; carve.edge(A, [(0, .0), (0, .05), (.11, .06), (.12, .09), (.24, .10), (.25, .13), (.34, .14), (.36, -.01)], 0., tone=pale(), shut=False, ends=True); console(c, .05, sp + r - .06, sp + r + .62, .34, .30)
    for e in (-1, 1):
        a, q = sorted((c + e*(r + .005), c + e*(r + .36))); pier(a, q, -.01, .05, S.T0, sp - .28, pale(), worn=.01); box(a - .02, q + .02, -.01, .12, sp - .30, sp - .16, tone=pale(), bevel=.02); box(a - .04, q + .04, -.01, .17, sp - .16, sp + .005, tone=pale(), bevel=.03); box(a - .02, q + .02, -.01, .09, S.T0 - .01, S.T0 + .16, tone=pale(), bevel=.012)

def entrance(c, DW):
    """The door with its carved surround, two consoles and a stone balcony."""
    w, h = 1.20, 4.93; U = [(c - DW, .0), (c - w, .0), (c - w, h), (c + w, h), (c + w, .0), (c + DW, .0), (c + DW, S.BELT1 + .02), (c - DW, S.BELT1 + .02)]; carve.plate(U, [], -.55, .06, tone=T(), bevel=.01)
    O = [(c + w, .02), (c + w, h), (c - w, h), (c - w, .02)]; carve.edge(O, [(.0, .055), (.02, .10), (.14, .12), (.16, .09), (.30, .10), (.32, .055)], 0., tone=pale(), shut=False, ends=True)
    box(c - DW, c + DW, -.55, .10, S.FOOT, .0, mat='HeroStep', tone=T(p.STONE*.7), bevel=.02); box(c - DW + .05, c + DW - .05, -.5, .42, S.FOOT, -.13, mat='HeroStep', tone=T(p.STONE*.65), bevel=.02)
    box(c - 1.25, c + 1.25, .05, .10, 5.36, 5.92, tone=pale(), bevel=.02); panel(c, 1.5, 5.44, 5.84, .10); [carve.edge(m.disc(c + e*1.0, 5.64, .15, 16), [(-.04, -.01), (-.03, .03), (.0, .03), (.01, -.01)], .10, tone=pale()) for e in (-1, 1)]
    for e in (-1, 1):
        u = c + e*1.84; box(u - .24, u + .24, -.02, .11, 1.62, 4.72, tone=pale(), bevel=.015); carve.relief(u - .18, u + .18, 1.75, 4.55, candle(u), .11, .06, step=.020, tone=pale()); box(u - .27, u + .27, -.02, .17, 4.70, 4.86, tone=pale(), bevel=.02); b.put(b.bracket(.34, 1.10, .62, head=False), u, 0., 4.86, (1.12, 1.05, 1.08), tone=pale(), dirt=.2) if BR else None
        box(u - .30, u + .30, .0, .13, .02, 1.60, tone=T(), bevel=.02)
    # balcony
    x, o = 2.42, 1.02; box(c - x + .42, c + x - .42, -.03, o - .34, 5.94, 6.05, tone=pale(), bevel=.02); box(c - x + .18, c + x - .18, -.03, o - .16, 6.04, 6.20, tone=pale(), bevel=.05); box(c - x, c + x, -.03, o, 6.19, 6.44, tone=pale(), bevel=.05); box(c - x + .06, c + x - .06, -.03, o - .06, 6.43, 6.58, tone=pale(), bevel=.02)
    z0, z1 = 6.57, 7.44
    for e in (-1, 1): u = c + e*(x - .30); box(u - .22, u + .22, o - .50, o - .08, z0, z1 - .05, tone=T(), bevel=.015); box(u - .26, u + .26, o - .54, o - .04, z1 - .10, z1 + .02, tone=pale(), bevel=.02)
    a, q = c - x + .5, c + x - .5; box(a, q, o - .38, o - .14, z0, z0 + .12, tone=pale(), bevel=.01); box(a, q, o - .42, o - .12, z1 - .14, z1, tone=pale(), bevel=.02); n = 12; p.balusters(a + (np.arange(n) + .5)*(q - a)/n, o - .26, z0 + .11, z1 - .13, .10)
    for e in (-1, 1):
        u = c + e*(x - .28)
        for k in range(2): p.balusters([u], .14 + .22*k, z0, z1 - .12, .085)
        box(u - .12, u + .12, -.02, o - .5, z1 - .13, z1 - .01, tone=pale(), bevel=.015)
    clock(c - S.HALF + .62, 3.75)
    leaves(c, w, h)
BR = True

def candle(u):
    def H(P):
        h = np.zeros(P.shape[:-1])
        for i, z in enumerate(np.arange(1.95, 4.4, .46)):
            for e in (-1, 1): h = np.maximum(h, carve.leaf(P, np.array((u, z - .10)), np.array((u + e*.14, z + .16)), .09, .9, 2))
            q = np.hypot(P[..., 0] - u, P[..., 1] - z - .22); h = np.maximum(h, np.clip(1.3 - q/.05, 0, 1))
        return np.maximum(h, carve.stroke(P, np.array([(u, 1.8), (u, 4.5)]), .03, .7))
    return H

def leaves(c, w, h):
    """The door of 2014: glass with bars on top, a carved field, two leaves, narrow lights and small panes on both sides."""
    t = np.array(S.DOOR); d = -.34; W = dict(mat='HeroWood'); v = .92; light = (.62, .60, .52); box(c - w, c + w, d - .12, d - .05, -.02, h + .01, tone=t*.5, bevel=0., **W)
    def glass(u, k, z0, z1, n, r):
        m.flat(rect(u, k, z0, z1), d + .004, 'HeroPane', (.7,)*3, uv=[(.80, .30), (.80 + k*.05, .30), (.80 + k*.05, .30 + (z1 - z0)*.05), (.80, .30 + (z1 - z0)*.05)]); [box(u - k/2 + k*i/n - .008, u - k/2 + k*i/n + .008, d, d + .022, z0, z1, tone=light, bevel=0., **W) for i in range(n + 1)]; [box(u - k/2, u + k/2, d, d + .018, z0 + (z1 - z0)*i/r - .008, z0 + (z1 - z0)*i/r + .008, tone=light, bevel=0., **W) for i in range(r + 1)]
    for e in (-1, 1):
        a, q = sorted((c + e*v, c + e*w)); u = (a + q)/2; box(a, q, d - .06, d, -.02, h + .01, tone=t, bevel=.006, **W); glass(u, .11, 3.08, 4.80, 2, 6); [glass(u, .13, z, z + .17, 2, 2) for z in (2.62, 1.98, 1.34, .70, .16)]
        a, q = sorted((c + e*.012, c + e*(v - .02))); u = (a + q)/2; box(a, q, d - .06, d, .02, 2.78, tone=t*p.dice.uniform(.92, 1.08), bevel=.01, **W); glass(c + e*.60, .11, .55, 2.55, 2, 9); [box(c + e*.30 - .19, c + e*.30 + .19, d - .01, d + .022, z0, z1, tone=t*1.12, bevel=.02, **W) for z0, z1 in ((.20, .95), (1.10, 2.60))]
        tube([(c + e*.09, d, 1.15), (c + e*.09, d + .07, 1.17), (c + e*.09, d + .07, 1.62), (c + e*.09, d, 1.64)], .016, 6, tone=(.45, .33, .12))
    box(c - v, c + v, d - .06, d + .05, 2.79, 2.95, tone=t, bevel=.015, **W); box(c - v, c + v, d - .06, d, 2.94, 4.24, tone=t*.95, bevel=.01, **W); box(c - v, c + v, d - .06, d + .05, 4.22, 4.34, tone=t, bevel=.015, **W); box(c - v, c + v, d - .06, d, 4.33, h, tone=t, bevel=.005, **W); glass(c, 1.62, 4.40, 4.84, 3, 6)
    def tree(P):
        Q = np.stack([np.abs(P[..., 0] - c), P[..., 1] - 3.6], -1); g = carve.stroke(Q, np.array([(.06, -.55), (.03, .0), (.02, .5)]), .05, .8)
        for y, l, a in ((.05, .62, 55), (.18, .55, 25), (.30, .55, 0), (.38, .42, -35)): f = np.array((.03, y)); r = np.radians(a); k = f + np.array((cos(r)*l, sin(r)*l*.55)); g = np.maximum(g, .8*carve.stroke(Q, np.array([f, (f + k)/2 + (0, .10), k, k + (.06, -.20)]), .035, .8)); g = np.maximum(g, .7*carve.leaf(Q, k, k + (.10, -.26), .10, .8, 2))
        return np.maximum(g, .7*carve.stroke(Q, np.array([(.0, -.50), (.30, -.42), (.62, -.50), (.70, -.20)]), .03, .8))
    carve.relief(c - .80, c + .80, 3.02, 4.16, tree, d, .045, step=.022, mat='HeroWood', tone=t*1.15)

def head():
    """The top of the middle part, which looks over the roofs: walls on three sides, frieze, cornice, balustrade with a carved piece in the middle."""
    a, q = S.CX - S.HALF, S.CX + S.HALF; R = [(a, S.FRONT), (q, S.FRONT), (q, S.BACK), (a, S.BACK)]; P = [(x, -y) for x, y in R]
    for i, turn in enumerate((0, 1, 2, 3)):
        A, B = R[i], R[(i + 1) % 4]; L = hypot(B[0] - A[0], B[1] - A[1])
        with at(*A, turn):
            if i == 2: continue
            if i: p.rustic(0, L, S.T1 - .3, S.MARCH + .04, 0., ends=(2, 2), **SMOOTH)
            p.rustic(0, L, S.MFRZ - .04, 19.02, 0., ends=(2, 2), **SMOOTH)
            n = round(L/.72); boxes([((k + .5)*L/n, .33, 19.17) for k in range(n)], (.20, .70, .17), tone=np.tile(p.PALE, (n, 1)), bevel=0.); n = round(L/.17); boxes([((k + .5)*L/n, .09, 18.985) for k in range(n)], (.095, .15, .10), tone=np.tile(p.PALE, (n, 1)), bevel=0.)
            c = L/2
            if i == 0:
                for k in range(-2, 3): carve.edge(rect(c + k*S.PITCH, 2.95 if abs(k) < 2 else 2.75, 18.26, 18.80), [(-.10, -.01), (-.09, .045), (-.02, .05), (.0, .02), (.012, -.01)], 0., tone=pale())
                for k in range(-2, 2): box(c + (k + .5)*S.PITCH - .46, c + (k + .5)*S.PITCH + .46, -.03, .06, S.MFRZ, 18.92, tone=T(), bevel=.015)
            d = .20; z0, z1 = S.MCORN - .01, S.MRAIL - (.006 if i else 0); X = [c + k*S.PITCH for k in (-1.5, 1.5)] if i == 0 else []; E = [(.55, .62), *[(x, .40) for x in X], (L - .55, .62)]
            if i == 0: E = [E[0], E[1], (c, 2.65), E[2], E[3]]
            if i == 2: continue
            for x, w in E: box(x - w, x + w, d - .46, d + .05, z0, z1 - .12, tone=T(), bevel=.015); box(x - w - .07, x + w + .07, d - .53, d + .12, z1 - .13, z1 + .03, tone=pale(), bevel=.03)
            for (x, w), (y, v) in zip(E[:-1], E[1:]):
                l, r = x + w, y - v; box(l, r, d - .36, d - .04, z0, z0 + .16, tone=pale(), bevel=.012); box(l, r, d - .40, d, z1 - .20, z1 - .03, tone=pale(), bevel=.03); n = max(2, round((r - l)/.27)); p.balusters(l + (np.arange(n) + .5)*(r - l)/n, d - .20, z0 + .15, z1 - .19, .085)
            if i == 0:
                carve.relief(c - 2.3, c + 2.3, z0 + .30, z1 - .25, gothic.vine(c - 2.3, c + 2.3, z0 + .30, z1 - .25, 5), d + .05, .07, step=.024, tone=T(WARM)); t = T(WARM); box(c - 2.35, c + 2.35, d - .45, d + .0, z1, z1 + .32, tone=t, bevel=.02); box(c - 2.42, c + 2.42, d - .5, d + .06, z1 + .31, z1 + .42, tone=t, bevel=.03)
                O = [(c - 1.0, z1 + .40), (c + 1.0, z1 + .40), (c + .80, z1 + .62), (c + .58, z1 + .72), (c + .50, z1 + .95)] + [(c + .52*cos(w), z1 + 1.05 + .52*sin(w)) for w in np.linspace(-.1, pi + .1, 17)] + [(c - .50, z1 + .95), (c - .58, z1 + .72), (c - .80, z1 + .62)]; carve.plate(O, [], d - .40, d + .02, tone=t, bevel=.02); sheet(O, [], d - .40, t, .9, back=True); carve.edge(m.disc(c, z1 + 1.05, .34, 22), [(-.06, -.01), (-.05, .05), (.02, .05), (.04, -.01)], d + .02, tone=t); carve.balls([(c, d + .02, z1 + 1.05)], .20, 10, tone=t, squash=.5)
    with at(0, 0):
        moulding(P, [(-.1, S.MARCH - .02), (.05, S.MARCH), (.05, S.MARCH + .10), (.10, S.MARCH + .12), (.13, S.MARCH + .20), (.13, S.MARCH + .25), (0., S.MFRZ + .01), (-.1, S.MFRZ + .01)], True, stone=2.2)
        moulding(P, [(-.2, 18.86), (.03, 18.87), (.03, 18.94), (.05, 19.03), (.18, 19.06), (.20, 19.26), (.72, 19.27), (.74, 19.40), (.80, 19.42), (.92, 19.54), (.95, 19.57), (.95, S.MCORN - .02), (.2, S.MCORN), (-.9, S.MCORN + .01)], True, stone=2.2, wet=.4)
    painted.deck([(a + .5, S.FRONT + .5), (q - .5, S.FRONT + .5), (q - .5, S.BACK - .5), (a + .5, S.BACK - .5)], S.MCORN + .005, S.SLATE*2.2, 'HeroZinc')
    for e in (-1, 1): dome(S.CX + e*6.25, -35.5)

def dome(x, y):
    """A stone drum with eight arches, a ribbed zinc dome with round windows, a lantern and a needle."""
    ap = 2.95; k = 1/cos(pi/8); zb, zc, z1, z2 = S.MCORN - .2, 23.05, 26.15, 28.05; lead = S.ZINC; face = 2*ap*tan(pi/8)
    with at(x, y):
        turned(0, 0, [((ap - .30)*k, zb), ((ap - .30)*k, 23.2)], 8, True, tone=T(p.STONE*.45)); prof = [(ap + .10, zb), (ap + .10, 20.3), (ap + .02, 20.38), (ap, 20.4)]; turned(0, 0, [(r*k, z) for r, z in prof], 8, True, tone=T()); turned(0, 0, [(r*k, z) for r, z in ((ap - .05, 22.72), (ap + .08, 22.75), (ap + .10, 22.85), (ap + .28, 22.95), (ap + .32, 23.10), (ap - .2, 23.16))], 8, True, tone=pale())
        for i in range(8):
            with at(ap*sin(i*pi/4), -ap*cos(i*pi/4), i/2):
                o = arch(0, .72, 20.62, 21.75, 14); sheet([(-face/2, 20.38), (face/2, 20.38), (face/2, 22.76), (-face/2, 22.76)], [o], 0., T(), .6); carve.edge(o, [(0, -.32), (0, .0)], 0., tone=p.DARKER); window(o, -.12, cols=(.5,), bars=(.60,), frame=.06, wood=p.BROWN, kind=p.PANES); A = [(.72*cos(w), 21.75 + .72*sin(w)) for w in np.linspace(0, pi, 15)]; carve.edge([(.72, 20.62)] + A + [(-.72, 20.62)], [(0, .0), (0, .05), (.14, .06), (.16, -.01)], 0., tone=pale(), shut=False, ends=True); box(-.10, .10, -.01, .13, 22.38, 22.74, tone=pale(), bevel=.02)
        r = lambda v: 1.36 + (ap - .08 - 1.36)*np.cos(np.clip(v, 0, 1)*pi/2)**.72; V = np.linspace(0, 1, 12); prof = [(float(r(v))/ap, 23.14 + (z1 - .12 - 23.14)*float(np.sin(v*pi/2)**.92)) for v in V]
        turned(0, 0, [(a*ap - .06, z - .05) for a, z in prof], 24, False, mat='HeroZinc', tone=lead*.7)
    painted.roof(x, y, ap, ap, list(np.arange(0, 361, 22.5)), prof, (.40, .27), lead, ribs=.045, rib_tone=lead*1.12, mat='HeroZinc', under=False)
    with at(x, y):
        for i in range(8):
            v = .36; ra = float(r(v)); z = 23.14 + (z1 - .12 - 23.14)*float(np.sin(v*pi/2)**.92)
            with at(ra*sin((i + .5)*pi/4)*1.0, -ra*cos((i + .5)*pi/4), (i + .5)/2): D = m.disc(0, z, .40, 20); carve.plate(m.disc(0, z, .52, 20), [D], -.9, .06, bevel=.008, mat='HeroZinc', tone=lead*1.05); carve.edge(D, [(.0, .05), (.02, .11), (.095, .11), (.112, .05)], 0., 'HeroZinc', lead*1.15); window(m.disc(0, z, .405, 20), .10, cols=(), bars=(), frame=.04, wood=p.BROWN, kind=p.PANES)
        Q = dict(mat='HeroZinc'); turned(0, 0, [(1.30, z1 - .30), (1.50, z1 - .16), (1.52, z1 - .04), (1.20, z1 + .02), (.92, z1 + .10), (.92, z1 + .34), (.80, z1 + .38), (.0, z1 + .385)], 24, False, tone=lead*1.05, **Q)
        turned(0, 0, [(.34, z1 + .3), (.34, z2)], 12, False, tone=lead*.45, **Q); a = tau*np.arange(8)/8; turned(.60*np.cos(a), .60*np.sin(a), [(.11, z1 + .36), (.11, z1 + .46), (.075, z1 + .50), (.070, z2 - .22), (.11, z2 - .14), (.11, z2)], 8, False, tone=lead*1.1, **Q)
        turned(0, 0, [(.0, z2 - .021), (.74, z2 - .02), (.86, z2 + .06), (.88, z2 + .16), (.72, z2 + .20), (.70, z2 + .32), (.62, z2 + .46), (.42, z2 + .66), (.26, z2 + .80), (.24, z2 + .95), (.17, z2 + 1.05), (.045, 34.1), (.008, 34.2)], 16, False, tone=lead, **Q)


# --- lines, roofs --------------------------------------------------------------------------------------------------------------------------------------------------------
def gap(R, w):
    """Cuts the run at the door to the lane: two runs."""
    s = next(s for s in SEGS if s.kind == 'side' and s.b[0] < -50); X = S.bays('side', s.L, True)[0]; c = next(g[0] for g in X if len(g) == 1); a, q = np.array(s.a), np.array(s.b); t = (q - a)/np.linalg.norm(q - a); e, g = [a + t*(c + k*w) for k in (-1, 1)]; j = next(k for k in range(len(R)) if abs(R[k][0] - a[0]) + abs(R[k][1] + a[1]) < 1e-6); return R[:j + 1] + [(e[0], -e[1])], [(g[0], -g[1])] + R[j + 1:]

def runs():
    """The outline for mouldings: closed; open at the door; the part without the middle."""
    i = next(k for k, s in enumerate(SEGS) if s.kind == 'mid'); f = PATH[i][1]; whole = PATH; door = lambda w: gap([(S.CX + w, f)] + PATH[i + 1:] + PATH[:i + 1] + [(S.CX - w, f)], 1.13); r = PATH[i + 2:] + PATH[:i]; return whole, door, [(PATH[i + 2][0] - .3, PATH[i + 2][1] + .0)] + r + [(PATH[i - 1][0] + .3, PATH[i - 1][1])], i

def ledges():
    whole, door, _, i = runs(); wings = PATH[i + 2:] + PATH[:i]                 # begins and ends inside the walls of the middle part
    a = np.array(PATH[i + 2]); c = np.array(PATH[i + 3]); t = (c - a)/np.linalg.norm(c - a); wings[0] = tuple(a - t*.35); a = np.array(PATH[i - 1]); c = np.array(PATH[i - 2]); t = (c - a)/np.linalg.norm(c - a); wings[-1] = tuple(a - t*.35)
    with at(0, 0):
        for r in door(2.0): moulding(r, [(-.1, S.BASE - .02), (.09, S.BASE - .01), (.13, S.BASE + .05), (.13, S.BASE + .12), (.06, S.BASE + .18), (.05, S.BASE + .26), (0., S.BASE + .30), (-.1, S.BASE + .31)], stone=2.0, wet=.3)
        for r in door(1.98): moulding(r, [(-.1, S.SILL1 - .03), (.02, S.SILL1 - .02), (.08, S.SILL1 + .04), (.10, S.SILL1 + .06), (.10, S.SILL1 + .13), (-.1, S.SILL1 + .16)], stone=2.0, wet=.3)
        z = S.BELT1; moulding(whole, [(-.1, z - .05), (.05, z + .01), (.06, z + .08), (.16, z + .14), (.17, z + .22), (.22, z + .27), (.22, z + .33), (.04, z + .42), (-.1, z + .44)], True, stone=2.0, wet=.4)
        for z in (S.SILL2, S.SILL3): moulding(whole, [(-.1, z - .05), (.03, z + .01), (.09, z + .06), (.11, z + .08), (.11, z + .15), (-.1, z + .18)], True, stone=2.0, wet=.3)
        z = S.BELT2; moulding(whole, [(-.1, z - .05), (.05, z + .01), (.06, z + .07), (.18, z + .13), (.20, z + .19), (.27, z + .23), (.28, z + .30), (.03, z + .36), (-.1, z + .38)], True, stone=2.0, wet=.4)
        z = S.ARCH; moulding(wings, [(-.1, z), (.04, z + .01), (.04, z + .10), (.07, z + .11), (.07, z + .20), (.14, z + .26), (.14, z + .30), (0., S.FRZ + .02), (-.1, S.FRZ + .03)], stone=2.0, wet=.3)
        moulding(wings, [(-.1, 16.30), (.03, 16.31), (.05, 16.40), (.12, 16.46), (.14, 16.66), (.58, 16.67), (.60, 16.80), (.66, 16.83), (.76, 16.95), (.80, 16.98), (.80, S.CORN - .03), (.1, S.CORN), (-.12, S.CORN + .004)], stone=2.0, wet=.4)
    for s in SEGS:
        if s.kind in ('mid', 'ret', 'step') or s.L < 1.: continue
        with on(s):
            a, q = s.grow(.33); a, q = (a + .12 if s.t0 > 0 else a + .50), (q - .12 if s.t1 > 0 else q - .50); n = max(1, round((q - a)/(.92 if s.kind != 'court' else 1.4)))
            if q - a > .4: boxes([(a + (k + .5)*(q - a)/n, .34, 16.565) for k in range(n)], (.30, .46, .20), tone=np.tile(p.PALE, (n, 1))*(1 + p.dice.normal(0, .03, n))[:, None], bevel=0.)

def rail(s, posts, up=0.):
    """Posts and balusters on the roof edge."""
    d = .28; z0, z1 = S.CORN - .02, S.RAIL + up
    for x, w in posts: box(x - w, x + w, d - .46, d + .04, z0, z1 - .12, tone=T(), bevel=.015); box(x - w - .06, x + w + .06, d - .52, d + .10, z1 - .13, z1 + .02, tone=pale(), bevel=.03)
    for (x, w), (y, v) in zip(posts[:-1], posts[1:]):
        l, r = x + w, y - v
        if r - l < .3: continue
        box(l, r, d - .36, d - .06, z0, z0 + .15, tone=pale(), bevel=.012); box(l, r, d - .40, d - .02, z1 - .20, z1 - .04, tone=pale(), bevel=.03); n = max(2, round((r - l)/.27)); p.balusters(l + (np.arange(n) + .5)*(r - l)/n, d - .21, z0 + .14, z1 - .19, .08)

def dormer(u):
    """A round-headed window in the roof behind the balustrade, with a small carved top."""
    d = -.80; r = .60; sp = 18.35; o = arch(u, r, 17.45, sp, 16); W = [(u - r - .20, S.CORN - .1), (u + r + .20, S.CORN - .1)] + [(u + (r + .20)*cos(a), sp + (r + .20)*sin(a)) for a in np.linspace(0, pi, 19)]; t = T(WARM); carve.plate(W, [o], d - .30, d, tone=t, bevel=.01)
    Q = np.array(W); n = len(Q)
    for i in range(1, n):                                                                   # the round roof behind it
        a, q = Q[i], Q[(i + 1) % n]; e = q - a; nn = np.array([e[1], 0, -e[0]]); quad([(a[0], d - 2.4, a[1]), (q[0], d - 2.4, q[1]), (q[0], d - .30, q[1]), (a[0], d - .30, a[1])], nn/np.linalg.norm(nn), S.SLATE, 'HeroZinc', 2.)
    window(o, d - .14, cols=(.5,), bars=(.62,), frame=.06, wood=p.BROWN, kind=p.PANES); A = [(u + r*cos(a), sp + r*sin(a)) for a in np.linspace(0, pi, 19)]; carve.edge(A, [(0, .0), (0, .05), (.07, .06), (.09, .10), (.175, .11), (.192, .04), (.192, -.01)], d, tone=t, shut=False, ends=True)
    for e in (-1, 1): box(*sorted((u + e*(r + .005), u + e*(r + .26))), d - .02, d + .12, sp - .16, sp + .01, tone=t, bevel=.02)
    box(u - .13, u + .13, d - .02, d + .18, sp + r - .04, sp + r + .30, tone=t, bevel=.02); box(u - .18, u + .18, d - .10, d + .20, sp + r + .29, sp + r + .37, tone=t, bevel=.015); carve.balls([(u, d + .06, sp + r + .50), (u - .13, d + .08, sp + r + .43), (u + .13, d + .08, sp + r + .43)], [.14, .09, .09], 7, tone=t)

def tops(A):
    """Balustrades and dormers. A: the windows of each long wall."""
    for i, s in enumerate(SEGS):
        with on(s):
            if s.kind in ('wing', 'side') and i in A:
                street = s.kind == 'wing' or s.a[0] > 40; X = A[i]
                if not street: continue
                E = [(.35, .34)] + [((a + q)/2, .24 if q - a < 2.9 else .50) for a, q in zip(X[:-1], X[1:])] + [(s.L - .35, .34)]; rail(s, E, .014*(i % 2)); [dormer(x) for x in X if s.t1 < 1.6 or s.kind == 'wing' or x < s.L - 2.4]
            elif s.kind == 'strip': d = .28; box(-.2, s.L + .2, d - .46, d, S.CORN - .02, S.RAIL - .10, tone=T(), bevel=.015); box(-.24, s.L + .24, d - .52, d + .07, S.RAIL - .11, S.RAIL + .04, tone=pale(), bevel=.03); panel(s.L/2, 1.7, 17.42, 17.90, d)

def roofs():
    """Steep slate-grey sides behind the balustrades and a low metal roof on top."""
    a, q = S.CX - S.HALF, S.CX + S.HALF; f = lambda A, B, x: (x, A[1] + (B[1] - A[1])*(x - A[0])/(B[0] - A[0])); Q = [S.NE0, S.NE1, f(S.NE1, S.L1, a), (a, S.BACK), (q, S.BACK), f(S.R0, S.SW0, q), S.SW0, S.SW1, S.SW2] + S.COURT; n = len(Q); k = ['m' if i == 3 else 's' if i < 8 else 'c' for i in range(n)]; lo = S.offset(Q, [{'s': 1.35, 'm': 0., 'c': .30}[x] for x in k]); hi = S.offset(Q, [{'s': 2.35, 'm': 0., 'c': .55}[x] for x in k]); z0, z1 = S.CORN + .0, S.ROOF
    # the walk behind the parapet
    inner = [tuple(q) for q in lo]; painted.deck([tuple(q) for q in PTS], S.CORN + .012, S.SLATE*2., 'HeroZinc', holes=[[tuple(q) for q in S.offset(Q, [{'s': 1.47, 'm': .10, 'c': .42}[x] for x in k])]])
    for i in range(n):
        a, q, c, e = lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i]; L = np.linalg.norm(q - a)
        if L < .2: continue
        t = (q - a)/L; out = np.array([t[1], -t[0]]); N = np.array([out[0], -out[1], .33]); V = [(a[0], -a[1], z0 - .05), (q[0], -q[1], z0 - .05), (c[0], -c[1], z1), (e[0], -e[1], z1)]
        with at(0, 0):
            quad(V, N/np.linalg.norm(N), S.SLATE, 'HeroZinc', 2.); A, B, C, E = [np.array(v) for v in V]; r = max(2, int(L/.62)); up = N/np.linalg.norm(N)*.012
            for j in range(1, r): f = j/r; tube([A + (B - A)*f + up, E + (C - E)*f + up], .014, 4, mat='HeroZinc', tone=S.SLATE*1.1)
            tube([E - (0, 0, .02), C - (0, 0, .02)], .07, 6, mat='HeroZinc', tone=S.SLATE*1.3)
    top = [tuple(q) for q in hi]; painted.deck(top, z1 + .015, S.SLATE*2.3, 'HeroZinc', step=1.4)
    for x, y, w, h in ((-51., -19., .5, 1.6), (-49., 6., .5, 1.5), (-44., 30., .5, 1.6), (-24., 27., .45, 1.3), (-31., -28., .5, 1.6), (-3., -9., .5, 1.4), (1., 1., .45, 1.3), (27., -23., .5, 1.6), (44., -12., .5, 1.6), (30., 14., .5, 1.5)):
        with at(x, y): box(-w, w, -.38, .38, z1 - .1, z1 + h, mat='HeroStep', tone=T(p.STONE*.65), bevel=.02); box(-w - .08, w + .08, -.46, .46, z1 + h - .01, z1 + h + .12, mat='HeroStep', tone=T(p.STONE*.6), bevel=.02)

def court(s):
    X = []
    if s.L > 3.4: n = max(1, int((s.L - 1.6)/2.75)); X = list(s.L/2 + (np.arange(n) - (n - 1)/2)*2.75)
    storeys(s, X, plain=True); openings(X, plain=True)

def letters(s):
    import letters as W
    c = s.L/2; k = dict(mat='HeroStone', tone=p.STONE*1.35, out=.07); W.writing('AZƏRBAYCAN DÖVLƏT', c - 9.1, c - 2.85, 5.64, .30, .0, **k); W.writing('İQTİSAD UNİVERSİTETİ', c + 2.85, c + 9.1, 5.64, .30, .0, **k)


def build(parts=None):
    A = {}
    def walls(kinds):
        for i, s in enumerate(SEGS):
            if s.kind not in kinds: continue
            with on(s):
                if s.kind in ('wing', 'side'): A[i] = long_wall(s, s.b[0] < -50)
                elif s.kind == 'pav': pavilion(s, s.a[0] < 0)
                elif s.kind == 'strip': strip(s, s.a[0] > 0)
                elif s.kind == 'mid': middle(s); letters(s)
                elif s.kind == 'court': court(s)
                else: storeys(s, top=0 if s.kind == 'ret' else S.T1)
    todo = dict(mid=lambda: walls(('mid', 'ret')), wings=lambda: walls(('wing', 'strip', 'pav')), sides=lambda: walls(('side', 'corner', 'step')), court=lambda: walls(('court',)), lines=lambda: (posts(), quoins(), ledges()), head=head, tops=lambda: tops(A), roofs=roofs)
    for k, g in todo.items():
        if not parts or k in parts: g()


def hull():
    pL = lambda t: tuple(np.array(S.L1) + (np.array(S.NE1) - S.L1)*t); H = m.hull_prism; g = lambda q, o: carve.inset(carve.closed(q), o); top = S.CORN - .4; f = S.FRONT
    parts = [[S.NE1, pL(.64), (-38.93, 12.68), (-34., 36.6), S.NE0], [(-34., 36.6), (-37., 24.), (-17.01, 20.76), (-15.03, 32.88)], [pL(.64), S.L1, (-12.49, -23.), (-43.9, -16.39)], [(-7.22, -16.), (9.3, -16.), (6.63, 7.02), (-7.0, 5.79)], [S.R0, S.SW0, S.SW1, (14.41, -22.01)], [S.SW1, S.SW2, (17.53, 17.33), (25.18, 1.17), (36.09, -12.27)]]
    for q in parts: H(q, S.FOOT, top); H(g(q, .8), top - .1, S.CORN + .5); H(g(q, -1.8), S.CORN + .4, S.ROOF)
    a, q = S.CX - S.HALF, S.CX + S.HALF; m.hull_box(a, q, f, -14.6, S.FOOT, 18.9); m.hull_box(a - .95, q + .95, f - .95, S.BACK + .95, 18.8, S.MRAIL); m.hull_box(S.CX - 2.42, S.CX + 2.42, f - 1.08, f + .2, 6.05, 7.4)
    for e in (-1, 1): x = S.CX + e*6.25; m.hull_box(x - 3., x + 3., -38.5, -32.5, 20., 25.); m.hull_box(x - .5, x + .5, -36., -35., 24.9, 34.)
