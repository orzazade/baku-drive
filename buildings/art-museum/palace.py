"""The former palace of De Bur, later the first house of the museum. Local axes of kit/mason.py: u to the right, d out of the wall, z up; `front`, `flank` say where they stand."""
import numpy as np
from math import sin, cos, pi, hypot
import mason as m, carve, baroque as b, figure as f, palazzo as p, curtain as cw, bodies
from painted import scales
from mason import at, rect, arch, moulding, box, boxes, turned, window, tube, lin
from plaster import sheet, quad, pier
import shape as S

ZINC, GUTTER = np.array((.35, .38, .41)), np.array((.60, .57, .49)); RUST = np.array((.10, .045, .03)); ROOF = np.array((.35, .36, .37))
T = p.tone
def pale(): return T(p.PALE)
HEAVY = dict(c=.030, deep=.050, high=.42, length=1.55, even=.05); FINE = dict(c=.012, deep=.014, high=.345, length=.92, even=.05)          # the two ways the walls are cut
SIDES = lambda c, w, z0, z1: (c - w/2 - .004, c + w/2 + .004, z0 - .004, z1 + .004)          # a hole in the stones, a hair larger than the window in it


# --- carved bands ---------------------------------------------------------------------------------------------------------------------------------------------
def palmettes(P, u0, u1, z0, z1):
    """Heights of a row of leaves under pointed arches, as in the frieze."""
    h = z1 - z0; n = max(1, round((u1 - u0)/(h*.98))); H = np.zeros(P.shape[:-1]); w = min(h*.46, (u1 - u0)/n*.47)
    for i in range(n):
        x = u0 + (i + .5)*(u1 - u0)/n; q = np.abs(P[..., 0] - x); z = P[..., 1] - z0 - h*.30; R = (w*w + (h*.68)**2)/(2*w)
        e = np.where(z > 0, np.hypot(q + R - w, z) - R, np.hypot(q, z*1.3) - w); H = np.maximum(H, np.clip(1 - np.abs(e + h*.03)/(h*.05), 0, 1)*.85); inside = e < -h*.05
        for a, l in ((-66, .26), (-36, .36), (0, .50), (36, .36), (66, .26)):
            t = np.radians(a); c = np.array([x, z0 + h*.30]); tip = c + h*l*np.array([sin(t), cos(t)]); H = np.maximum(H, carve.stroke(P, np.array([c, (c + tip)/2, tip]), np.array([h*.03, h*.075, h*.02]), .95)*inside)
        for s in (-1, 1): r = np.hypot(P[..., 0] - x - s*w*.42, P[..., 1] - z0 - h*.20); H = np.maximum(H, np.clip(1 - np.abs(r - h*.10)/(h*.05), 0, 1)*.8)
    return H

def flower(P, c, r):
    d = P - np.asarray(c); q = np.hypot(d[..., 0], d[..., 1]); a = np.arctan2(d[..., 1], d[..., 0]); return np.maximum(np.clip((r*(.72 + .28*np.abs(np.cos(3*a))) - q)/(r*.3), 0, 1)*.8*(q > r*.20), np.clip(1.4 - q/(r*.2), 0, 1))

def panel(u0, u1, z0, z1, d, kind='palm'):
    """A framed field with a relief in it."""
    fr = rect((u0 + u1)/2, u1 - u0, z0, z1); carve.edge(fr, [(-.035, -.01), (-.030, .028), (.0, .028), (.006, -.01)], d, tone=pale()); g = lambda P: palmettes(P, u0 + .05, u1 - .05, z0 + .03, z1 - .03) if kind == 'palm' else scroll(P, u0 + .05, u1 - .05, z0 + .03, z1 - .03)
    carve.relief(u0 + .05, u1 - .05, z0 + .03, z1 - .03, g, d, .035, step=.022, tone=pale())

def scroll(P, u0, u1, z0, z1):
    """Curling stems left and right of a flower."""
    c, h, w = (u0 + u1)/2, z1 - z0, (u1 - u0)/2; H = flower(P, (c, z0 + h/2), h*.30)
    for e in (-1, 1):
        for i, k in enumerate((.40, .78)): H = np.maximum(H, carve.stroke(P, np.array(carve.curl((c + e*w*k, z0 + h*.5), h*.36, 0 if e > 0 else 180, 1.4, 18, e*(-1)**i)), np.linspace(h*.07, h*.035, 19)[:len(carve.curl((0, 0), 1, 0, 1.4, 18, 1))], .9))
    return H

def console(u, d, z0, z1, w=.20, out=.20):
    """A block with a leaf on its head and one hanging below."""
    t = pale(); h = z1 - z0; zm = z0 + h*.52; box(u - w*.42, u + w*.42, d - .03, d + out*.42, z0, zm + .01, tone=t, bevel=.012); box(u - w*.5, u + w*.5, d - .03, d + out*.80, zm, z1, tone=t, bevel=.015)
    b.put(b.acanthus(most=260), u, d + out*.38, z0 + .02, (w*.80/.34, .5, h*.46/.50), tone=t, dirt=.3); b.put(b.acanthus(most=260), u, d + out*.76, zm + .02, (w*.86/.34, .5, h*.40/.50), tone=t, dirt=.3)

def frieze(u0, u1, d, cons, rose=None):
    """The band below the cornice: consoles at the places in `cons`, fields with palmettes between them, a flower where `rose` says."""
    z0, z1 = S.FRIEZE + .06, 11.70; e = sorted(cons)
    for u in e: console(u, d, z0 - .04, z1 + .03)
    for q, r in zip([u0] + e, e + [u1]):
        q, r = q + (.16 if q != u0 else .05), r - (.16 if r != u1 else .05)
        if rose is not None and q < rose < r: carve.relief(rose - .22, rose + .22, z0 + .08, z1 - .06, lambda P: flower(P, (rose, (z0 + z1)/2), .22), d, .07, step=.02, tone=pale()); panel(q, rose - .32, z0 + .10, z1 - .08, d); panel(rose + .32, r, z0 + .10, z1 - .08, d)
        elif r - q > .45: panel(q, r, z0 + .10, z1 - .08, d)

def discs(u0, u1, d):
    """Discs and upright grooves in the band between the floors."""
    n = max(1, round((u1 - u0)/1.05)); c = u0 + (np.arange(n) + .5)*(u1 - u0)/n; z = (S.BAND + LOW + .16)/2 + .02
    for x in c[::2]: carve.edge(m.disc(x, z, .16, 20), [(-.05, -.02), (-.045, .02), (0, .03), (.006, -.02)], d + .014, tone=pale()); 
    for x in c[1::2]:
        for k in (-.13, 0., .13): box(x + k - .045, x + k + .045, d - .02, d + .035, z - .24, z + .24, tone=pale(), bevel=.02)
LOW = 5.98


# --- windows --------------------------------------------------------------------------------------------------------------------------------------------------
def low_window(c, d, w=1.16, z0=S.SILL, z1=S.GTOP):
    o = rect(c, w, z0, z1); p.reveal(o, d, .34); p.glass(c, w, z0, z1, d - .2, .70); m.around(o, [(0, 0), (0, .035), (.15, .045), (.16, 0)], d, tone=pale()); box(c - w/2 - .2, c + w/2 + .2, d - .06, d + .13, z0 - .13, z0 + .012, tone=pale())

def top_window(c, d, w=1.20, long=False, ledge=True):
    """A window of the main floor: a frame, a straight ledge on two carved consoles, a carved field under the sill."""
    z0, z1 = (LEDGE_ + .02 if long else S.SILL2), S.TOP2; o = rect(c, w, z0, z1); p.reveal(o, d, .34); p.glass(c, w, z0, z1, d - .2, .70); m.around(o, [(0, 0), (0, .05), (.10, .05), (.105, .075), (.19, .085), (.20, 0)], d, tone=pale())
    x = w/2 + .23
    for e in (-1, 1): pier(c + e*x - .105, c + e*x + .105, d - .01, d + .05, z0, 9.72, pale(), top=True); console(c + e*x, d + .045, 8.98, 9.70, .20, .24); [box(c + e*x - .05, c + e*x + .05, d + .045, d + .075, a, q, tone=pale(), bevel=.015) for a, q in ((z0 + .15, 8.2),)]
    sheet(rect(c, 2*x + .16, 9.60, 9.80), [], d + .05, pale(), 1.)
    moulding([(c - x - .11, d - .02), (c - x - .11, d + .06), (c + x + .11, d + .06), (c + x + .11, d - .02)], [(0., 9.70), (.05, 9.71), (.07, 9.78), (.16, 9.86), (.18, 9.90), (.24, 9.92), (.25, 10.02), (.28, 10.06), (.05, 10.13), (0., 10.14)], stone=1.4)
    p.dentils([(c - x - .1, d + .03), (c + x + .1, d + .03)], .06, 9.80, 9.86, .05, .11, .10)
    if long: rail_iron(c - w/2 - .1, c + w/2 + .1, d + .42, LEDGE_, 7.35, d); return
    box(c - w/2 - .30, c + w/2 + .30, d - .06, d + .14, z0 - .11, z0 + .012, tone=pale())
    if ledge:
        panel(c - w/2 - .06, c + w/2 + .06, 6.56, 6.93, d, 'scroll'); [console(c + e*(w/2 + .20), d, 6.50, 6.98, .16, .13) for e in (-1, 1)]
LEDGE_ = S.LEDGE + .02

def rail_iron(u0, u1, d, z0, z1, back):
    """A small iron balcony before a long window."""
    t = p.IRON; box(u0, u1, back - .02, d + .04, z0 - .10, z0 + .015, tone=pale())
    P = [(u0 + .03, back), (u0 + .03, d), (u1 - .03, d), (u1 - .03, back)]
    for z in (z0 + .10, z1 - .16, z1): [tube([(*q, z), (*r, z)], .014, 5, tone=t) for q, r in zip(P[:-1], P[1:])]
    for q, r in zip(P[:-1], P[1:]):
        n = max(1, int(hypot(r[0] - q[0], r[1] - q[1])/.12)); s = np.linspace(0, 1, n + 1)
        for k in s: x = np.array(q)*(1 - k) + np.array(r)*k; tube([(*x, z0 + .02), (*x, z1)], .008, 4, tone=t)

def arched(c, d, r=.56, foot=S.SILL2, spring=8.98, blind=False, g=.95, bare=False, bars=(.66,)):
    """An arched window between small round columns, a broad arch with a keystone over it, a ledge with blocks from wall to wall above."""
    o = arch(c, r, foot, spring); p.reveal(o, d, .30)
    if blind: carve.plate(o, [], d - .30, d - .26, tone=T(p.DARKER), rim=False)
    else: window(o, d - .18, cols=(.5,), bars=bars, frame=.06, wood=p.BROWN, kind=p.PANES)
    A = [(c + r*cos(a), spring + r*sin(a)) for a in np.linspace(0, pi, 25)]; carve.edge(A, [(0, .001), (0, .05), (.10, .06), (.11, .09), (.21, .10), (.22, .13), (.32, .14), (.34, .17), (.37, .17), (.38, -.01)], d, tone=pale(), shut=False, ends=True)
    z = spring + r; carve.plate([(c - .11, z - .05), (c + .11, z - .05), (c + .17, z + .47), (c - .17, z + .47)], [], d - .01, d + .24, tone=pale())
    for e in (-1, 1):
        x = [c + e*(r + .015), c + e*(g - .005)]; q = sorted(x); box(q[0], q[1], d - .01, d + .15, spring - .30, spring - .12, tone=pale(), bevel=.012); box(q[0] - .02*(e > 0), q[1] + .02*(e < 0), d - .01, d + .20, spring - .12, spring + .015, tone=pale(), bevel=.02)
        ionic(c + e*(r + .16), d + .10, foot, spring - .295, .082); box(*sorted((c + e*(r + .27), c + e*(g - .005))), d - .01, d + .06, foot, spring - .295, tone=pale(), bevel=.01)
        if not bare: carve.relief(c + e*.80 - .13, c + e*.80 + .13, 9.62, 9.88, lambda P: flower(P, (c + e*.80, 9.75), .125), d, .07, step=.018, tone=pale())
    if bare: return
    moulding([(c - g + .004, d - .02), (c + g - .004, d - .02)], [(0, 10.02), (.06, 10.03), (.07, 10.14), (.17, 10.15), (.19, 10.22), (.22, 10.27), (0, 10.31)], stone=2.); p.dentils([(c - g + .06, d - .02), (c + g - .06, d - .02)], .05, 10.06, 10.145, .13, .29, .10)

# --- long lines -----------------------------------------------------------------------------------------------------------------------------------------------
def outline(front, side, east=0., west=0., pav=None):
    """The line round the house, (x, d) with d = -y: `front` out at the pavilions and the middle of the front, `side` at the flanks of the pavilions."""
    X, F, B, V = S.X, -S.YF, -S.YB, S.PAV if pav is None else pav; o, s = front, side
    return [(-X - s, F + o), (-S.PI, F + o), (-S.PI, F), (-S.RI, F), (-S.RI, F + o), (S.RI, F + o), (S.RI, F), (S.PI, F), (S.PI, F + o), (X + s, F + o), (X + s, V), (X, V), (X, B), (-X, B), (-X, V), (-X - s, V)]

PL = [(-.12, S.PLINTH - .22), (.05, S.PLINTH - .21), (.05, S.PLINTH - .15), (.10, S.PLINTH - .10), (.10, S.PLINTH - .03), (.02, S.PLINTH), (-.12, S.PLINTH + .03)]
GB = [(-.1, S.BAND - .10), (.03, S.BAND - .09), (.03, S.BAND - .02), (.07, S.BAND), (.07, S.BAND + .06), (.01, S.BAND + .08), (.01, LOW + .12), (.06, LOW + .14), (.10, LOW + .20), (.10, LOW + .24), (.26, LOW + .26), (.28, LOW + .35), (.33, LOW + .41), (.05, S.LEDGE), (-.12, S.LEDGE + .012)]
AR = [(-.3, S.ARCHI + .03), (.03, S.ARCHI), (.03, S.ARCHI + .09), (.05, S.ARCHI + .095), (.05, S.ARCHI + .17), (.10, S.ARCHI + .20), (.10, S.ARCHI + .245), (.0, S.FRIEZE), (.0, 11.70), (.06, 11.72), (.09, 11.78), (.09, 11.82), (.05, 11.83), (.05, 11.93), (.55, 11.94), (.56, 11.99), (.58, 12.0), (.58, 12.07), (.66, 12.14), (.66, CORN_ := S.CORN), (.1, S.CORN + .04), (-1.0, S.CORN + .06)]

def lines():
    with at(0, 0):
        O = outline(S.PD, S.PD); F, w = -S.YF, .82          # the ledge of the plinth stops at the two doors
        moulding([(-S.W2 + w, F), *O[3:7], (S.W2 - w, F)], PL, stone=1.8); moulding([(S.W2 + w, F), *O[7:], *O[:3], (-S.W2 - w, F)], PL, stone=1.8)
        moulding(O, GB, True, stone=1.9, wet=.4); O = outline(S.ENT, .42); moulding(O, AR, True, stone=1.7, wet=.5)
        p.dentils(O + O[:1], .05, 11.74, 11.945, .25, .98, .42)
    for turn, (x, y), half in ((0, (-S.PI, S.YF), 1), (0, (-S.RI, S.YF), -1), (0, (S.RI, S.YF), 1), (0, (S.PI, S.YF), -1), (3, (-S.X, -S.PAV), -1), (1, (S.X, -S.PAV), 1)):          # the sides of the parts that stand out
        with at(x, y, turn):
            for a, q, k in ((S.FOOT, S.PLINTH - .2, .05), (S.PLINTH - .2, S.BAND, .06), (S.LEDGE - .05, S.ARCHI + .06, .014)):          # as far as the floor of the joints; the ends of the stones do the rest
                for z0, z1 in zip(np.arange(a, q, .66), np.r_[np.arange(a, q, .66)[1:], q]): quad([(0, y, z) for y, z in ((-.30, z0), (S.PD - k, z0), (S.PD - k, z1), (-.30, z1))], (half, 0, 0), T())

def parapets():
    """Balustrades over the pavilions, posts and iron crests between them, on the front and the two flanks near it."""
    z0, z1 = S.CORN + .02, S.PARA
    def rail(u0, u1, d, posts):
        moulding([(u0, d - .16), (u1, d - .16)], [(.16, z0 - .02), (.19, z0), (.19, z0 + .12), (.12, z0 + .16), (-.12, z0 + .16), (-.19, z0 + .12), (-.19, z0), (-.16, z0 - .02)], stone=1.5); moulding([(u0, d - .16), (u1, d - .16)], [(.10, z1 - .17), (.17, z1 - .14), (.20, z1 - .06), (.18, z1 - .01), (0., z1), (-.18, z1 - .01), (-.20, z1 - .06), (-.17, z1 - .14), (-.10, z1 - .17), (.10, z1 - .17)], stone=1.5)
        e = [u0] + [x for q in posts for x in (q[0], q[1])] + [u1]
        for a, q in posts: box(a, q, d - .38, d + .06, z0 - .03, z1 - .16, tone=T(), bevel=.015); box(a - .05, q + .05, d - .43, d + .11, z1 - .16, z1 + .03, tone=pale(), bevel=.02); box(a - .02, q + .02, d - .40, d + .08, z0 - .03, z0 + .18, tone=pale(), bevel=.02)
        for a, q in zip([y for _, y in posts][:-1], [x for x, _ in posts][1:]):
            n = max(1, round((q - a)/.215)); p.balusters(a + (np.arange(n) + .5)*(q - a)/n, d - .16, z0 + .155, z1 - .165, .078)
    def crest(u0, u1, d):
        n = max(1, round((u1 - u0)/.95)); t = p.IRON*1.3; w = (u1 - u0)/n; zz = z0 + .03
        for z in (zz + .10, zz + .42): tube([(u0, d, z), (u1, d, z)], .012, 5, tone=t)
        for i in range(n + 1): u = u0 + i*w; tube([(u, d, zz - .06), (u, d, zz + .82)], .013, 5, tone=t); tube([(u - .07, d, zz + .72), (u, d, zz + .66), (u + .07, d, zz + .72)], .008, 4, tone=t)
        for i in range(n):
            for e, a in ((1, u0 + i*w), (-1, u0 + (i + 1)*w)): tube([(a + e*w*x, d, zz + y) for x, y in [(.02 + .30*t, .74 - .30*sin(t*pi/2)) for t in np.linspace(0, 1, 5)] + [(.32 + .09*sin(q), .53 - .09*cos(q)) for q in np.linspace(0, 1.5*pi, 7)]], .009, 4, tone=t)
            u = u0 + (i + .5)*w; tube([(u, d, zz + .10), (u, d, zz + .52)], .009, 4, tone=t)
    F = S.ENT + .30
    with at(0, S.YF):
        for e in (-1, 1): q = sorted((e*S.PI + e*.02, e*(S.X + .32))); rail(q[0], q[1], F, [(q[0], q[0] + .95), (q[1] - .95, q[1])])
        for e in (-1, 1):
            for x in (5.25, 8.45): u = e*x; box(u - .30, u + .30, -.18, .42, z0 - .03, z1 - .10, tone=T(), bevel=.015); box(u - .37, u + .37, -.25, .49, z1 - .12, z1 + .03, tone=pale(), bevel=.02)
            for a, q in ((2.95, 4.94), (5.57, 8.14), (8.77, 10.9)): a, q = sorted((e*a, e*q)); crest(a, q, .22)
    for turn, x in ((3, -S.X), (1, S.X)):
        with at(x, 0, turn):
            e = 1 if turn == 3 else -1; G = .42 + .30
            for a, q in ((13.5, 17.1), (19.5, 23.62)): u = sorted((e*a, e*q)); rail(u[0], u[1], G, [(u[0], u[0] + .95), (u[1] - .95, u[1])])
            u = sorted((e*17.15, e*19.45)); crest(u[0], u[1], G - .16)


# --- the front ----------------------------------------------------------------------------------------------------------------------------------------------
def pavilion(c, half, corner=0, blind=False, far=None):
    """A part that stands out: two rough piers with a window between them below, two pairs of columns with an arched window between them above."""
    d = S.PD; g = .95; W = 1.16; e0, e1 = (2 if corner < 0 else 1), (2 if corner > 0 else 1); a0, a1 = (c - (far or half) if corner < 0 else c - half), (c + (far or half) if corner > 0 else c + half)
    p.rustic(a0, a1, S.FOOT, .02, d, ends=(e0, e1), **{**HEAVY, 'high': .8, 'length': 1.9}); p.rustic(a0, a1, .02, S.PLINTH - .2, d, ends=(e0, e1), **{**HEAVY, 'high': .72, 'length': 1.9})
    for s, a in ((-1, e0), (1, e1)):
        u = sorted((c + s*g, a0 if s < 0 else a1)); p.bands(u[0], u[1], np.linspace(S.PLINTH, S.BAND - .08, 10), d, ends=(a if s < 0 else 1, a if s > 0 else 1), c=.045, deep=.06)
        quad([(c + s*g, y, z) for y, z in ((d - .25, S.PLINTH), (d - .06, S.PLINTH), (d - .06, S.BAND), (d - .25, S.BAND))], (-s, 0, 0), p.STONE*.9)
    r = d - .24; sheet(rect(c, 2*g + .02, S.PLINTH - .05, S.BAND), [rect(c, W, S.SILL, S.GTOP)], r, T(), .7); low_window(c, r)
    n = 7; box(c - g + .01, c + g - .01, r - .02, d - .03, S.PLINTH - .02, S.PLINTH + .12, tone=pale()); box(c - g + .01, c + g - .01, r - .02, d - .01, S.SILL - .24, S.SILL - .10, tone=pale()); p.balusters(c - g + .02 + (np.arange(n) + .5)*(2*g - .04)/n, (r + d)/2, S.PLINTH + .11, S.SILL - .23, .075)
    quad([(c - g, r, S.BAND - .1), (c + g, r, S.BAND - .1), (c + g, d, S.BAND - .1), (c - g, d, S.BAND - .1)], (0, 0, -1), p.STONE*.75); discs(a0 + .05, a1 - .05, d)
    # above: pedestals, columns, the wall behind them
    z = S.LEDGE; u1, u2 = 1.33, 1.88
    p.rustic(a0, a1, z, S.ARCHI, d, [(c - g, c + g, z, S.ARCHI)], ends=(e0, e1), **{**FINE, 'length': .6}); sheet(rect(c, 2*g + .02, z, S.ARCHI), [arch(c, .56, S.SILL2, 8.98)], r, T(), .7); arched(c, r, blind=blind)
    [quad([(c + s*g, y, w) for y, w in ((r, z), (d - .014, z), (d - .014, S.ARCHI), (r, S.ARCHI))], (-s, 0, 0), p.STONE*.9) for s in (-1, 1)]
    for s in (-1, 1):
        a = sorted((c + s*(g + .02), c + s*(half - .012 if corner != s else (far or half) + .10))); box(a[0], a[1], d - .05, S.ENT - .02, z - .04, S.PED - .16, tone=T(), bevel=.012); box(a[0] - .05, a[1] + .05, d - .05, S.ENT + .04, S.PED - .16, S.PED - .05, tone=pale(), bevel=.02); box(a[0] - .02, a[1] + .02, d - .05, S.ENT + .01, S.PED - .05, S.PED + .01, tone=pale(), bevel=.02); box(a[0] - .03, a[1] + .03, d - .04, S.ENT + .02, z - .03, z + .14, tone=pale(), bevel=.02); box(a[0] + .14, a[1] - .14, S.ENT - .04, S.ENT + .005, z + .22, S.PED - .24, tone=T(), bevel=.02)
        for u in (u1, u2): p.column(c + s*u, d + .27, S.PED, S.ARCHI, .175, .43)
    q0, q1 = a0 - (.30 if corner < 0 else .06), a1 + (.30 if corner > 0 else .06); box(q0 + .05, q1 - .05, d - .03, S.ENT + .02, LOW + .13, LOW + .27, tone=pale(), bevel=.03); box(q0, q1, d - .03, S.ENT + .08, LOW + .26, z + .004, tone=pale(), bevel=.035)          # the ledge they stand on
    k = 7; box(c - g + .03, c + g - .03, r - .02, S.ENT - .16, z - .01, z + .10, tone=pale()); box(c - g + .03, c + g - .03, r - .02, S.ENT - .14, S.SILL2 - .16, S.SILL2 + .005, tone=pale()); p.balusters(c - g + .04 + (np.arange(k) + .5)*(2*g - .08)/k, d + .22, z + .09, S.SILL2 - .15, .07)
    m.under([(a0 + (.3 if corner < 0 else 0), a1 - (.3 if corner > 0 else 0))], d - .3, S.ENT, S.ARCHI - .006, tone=p.STONE*.7)
    frieze(a0 + .02, a1 - .02, S.ENT, [c - u2, c - u1, c + u1, c + u2], rose=c)

def porch(c):
    """A porch of coupled columns on high blocks, a balcony on it, steps before it."""
    z0, zc, ztop = 1.82, 5.62, 6.45; o = S.PORCH; g = 1.62
    for i, (dx, dd) in enumerate(((2.95, .95), (2.82, .64), (2.68, .33))): box(c - dx, c + dx, S.PD - .02 - .012*i, o + dd, -.6 if i == 0 else .1*i, .15*(i + 1), mat='HeroStep', tone=T(p.STONE*.80), bevel=.02)
    for i in (3, 4): x = g - .36; box(c - x - (.02 if i == 3 else 0), c + x + (.02 if i == 3 else 0), S.PD - .02 - .012*i, o + .10 - .33*(i - 3), .3, .15*(i + 1), mat='HeroStep', tone=T(p.STONE*.80), bevel=.02)
    for s in (-1, 1):
        a = sorted((c + s*(g - .34), c + s*(g + .74)))
        for q in ((a[0], a[1], o - .62, o + .06, a), ((sorted((c + s*(g + .12), c + s*(g + .74)))[0]), sorted((c + s*(g + .12), c + s*(g + .74)))[1], o - 1.42, o - .60, None)): box(q[0], q[1], q[2], q[3], .1, z0 - .14, tone=T(), bevel=.015); box(q[0] - .04, q[1] + .04, q[2] - (.04 if q[4] is None else 0), q[3] + (.04 if q[4] else 0), z0 - .14 + (.002 if q[4] else 0), z0 + (.002 if q[4] else 0), tone=pale(), bevel=.02)
        for j, (u, d) in enumerate(((g - .03, o - .28), (g + .43, o - .284), (g + .43, o - 1.08))): ionic(c + s*u, d, z0 + .003*(j == 1), zc - .003*(j == 1), .185)
        box(*sorted((c + s*(g + .16), c + s*(g + .70))), S.PD - .3, S.PD + .30, .1, z0, tone=T(), bevel=.015); ionic(c + s*(g + .43), S.PD + .06, z0, zc, .185)
    x = g + .70; P = [(c - x, S.PD - .3), (c - x, o), (c + x, o), (c + x, S.PD - .3)]
    moulding(P, [(-.5, zc), (0., zc + .001), (0., zc + .13), (.03, zc + .14), (.03, zc + .30), (.07, zc + .33), (.07, zc + .37), (.0, zc + .38), (.0, zc + .56), (.05, zc + .58), (.20, zc + .62), (.21, zc + .70), (.26, zc + .77), (.05, ztop), (-.5, ztop + .01)], stone=1.6, wet=.4)
    quad([(c - x + .3, S.PD - .25, zc + .10), (c + x - .3, S.PD - .25, zc + .10), (c + x - .3, o - .3, zc + .10), (c - x + .3, o - .3, zc + .10)], (0, 0, -1), p.STONE*.8); quad([(c - x + .3, S.PD - .25, ztop + .004), (c + x - .3, S.PD - .25, ztop + .004), (c + x - .3, o - .3, ztop + .004), (c - x + .3, o - .3, ztop + .004)], (0, 0, 1), p.STONE*.75)
    for a in (0, 1, 2):          # inner sides of the beams
        q, r = P[a], P[a + 1]; t = np.array(r) - q; t = t/np.linalg.norm(t); n = np.array([-t[1], t[0]]); u, v = np.array(q) - n*.5 + t*(.5 if a else 0), np.array(r) - n*.5 - t*(.5 if a < 2 else 0); quad([(*u, zc - .001), (*v, zc - .001), (*v, zc + .12), (*u, zc + .12)], (-n[0], -n[1], 0), p.STONE*.85)
    # balcony
    zt = 7.42; y = x + .02
    for q, r, n in (((c - y, S.PD), (c - y, o + .02), 9), ((c - y, o + .02), (c + y, o + .02), 14), ((c + y, o + .02), (c + y, S.PD), 9)):
        q, r = np.array(q), np.array(r); moulding([tuple(q), tuple(r)], [(-.13, ztop + .005), (.13, ztop + .005), (.13, ztop + .14), (-.13, ztop + .14), (-.13, ztop + .005)], stone=1.5, caps=False); moulding([tuple(q), tuple(r)], [(-.14, zt - .15), (.14, zt - .15), (.17, zt - .05), (.14, zt), (-.14, zt), (-.17, zt - .05), (-.14, zt - .15)], stone=1.5, caps=False)
        for k in range(n):
            w = q + (r - q)*((k + 1.4)/(n + 1.8)); p.balusters([w[0]], w[1], ztop + .13, zt - .14, .075)
    for u, d in ((c - y, o + .02), (c + y, o + .02), (c - y + .82, o + .02), (c + y - .82, o + .02), (c - y, S.PD + .14), (c + y, S.PD + .14)): box(u - .2, u + .2, d - .2, d + .2, ztop, zt - .09, tone=T(), bevel=.012); box(u - .24, u + .24, d - .24, d + .24, zt - .09, zt + .045, tone=pale(), bevel=.02)

def ionic(u, d, z0, z1, r):
    """A round shaft with two curls and a slab on top."""
    t = pale(); k = r/.185; box(u - r*1.4, u + r*1.4, d - r*1.4, d + r*1.4, z0 - .01, z0 + .12*k, tone=t, bevel=.01*k); n = 20 if k > .7 else 12; h = z1 - z0
    turned(u, d, [(r*1.35, z0 + .12*k), (r*1.40, z0 + .16*k), (r*1.32, z0 + .21*k), (r*1.10, z0 + .23*k), (r*1.22, z0 + .28*k), (r*1.02, z0 + .32*k), (r, z0 + h*.34), (r*.95, z0 + h*.66), (r*.88, z1 - .24*k), (r*1.0, z1 - .22*k), (r*1.0, z1 - .19*k), (r*.88, z1 - .18*k), (r*1.15, z1 - .08*k)], n, False, tone=t)
    box(u - r*1.3, u + r*1.3, d - r*1.3, d + r*1.3, z1 - .07*k, z1 + .012, tone=t, bevel=.015*k); box(u - r*1.25, u + r*1.25, d - r*1.05, d + r*1.05, z1 - .15*k, z1 - .065*k, tone=t, bevel=.015*k)
    for s in (-1, 1): L = [(u + s*(r*1.22 + r*.36*cos(a)*(1 - a/16)), z1 - .185*k + r*.36*sin(a)*(1 - a/16)) for a in np.linspace(pi/2, pi/2 + 4.2*pi, 26 if k > .7 else 14)]; tube([(x, d + r*1.05, z) for x, z in L], .015*k, 5 if k > .7 else 4, mat='HeroStone', tone=t); turned_x(u + s*r*1.22, d, z1 - .185*k, r*.44, r*1.03, t, 14 if k > .7 else 9)

def turned_x(u, d, z, r, half, t, n=14):
    """A short lying roll that runs from front to back."""
    a = np.arange(n)*2*pi/n; c = np.stack([np.cos(a)*r + u, np.full(n, d), np.sin(a)*r + z], 1); N = np.stack([np.cos(a), 0*a, np.sin(a)], 1); V = np.concatenate([c - (0, half, 0), c + (0, half, 0)]); i = np.arange(n); j = (i + 1) % n
    m.put('HeroStone', V, np.tile(N, (2, 1)), np.concatenate([np.stack([i, j, j + n], 1), np.stack([i, j + n, i + n], 1)]), np.zeros((2*n, 2)), t)
    for y, e in ((d - half, -1), (d + half, 1)): c2 = c.copy(); c2[:, 1] = y; m.put('HeroStone', c2, np.tile([0, e, 0.], (n, 1)), [[0, k, k + 1] for k in range(1, n - 1)], np.zeros((n, 2)), t)

def door(c, d, w=1.62, z0=.75, z1=4.76):
    o = rect(c, w, z0, z1); p.reveal(o, d, .42); wood = p.BROWN*.8; window(rect(c, w, 4.02, z1), d - .28, cols=(), bars=(), frame=.08, wood=wood); m.around(o, [(0, 0), (0, .04), (.16, .05), (.17, 0)], d, tone=pale())
    box(c - w/2, c + w/2, d - .42, d - .33, z0 - .02, 4.03, mat='HeroWood', tone=wood, bevel=0)
    for e in (-1, 1):
        u = c + e*w/4; box(u - w/4 + .03, u + w/4 - .02, d - .35, d - .30, z0 + .02, 4.0, mat='HeroWood', tone=wood, bevel=.01); window(arch(u, .20, 2.3, 3.35), d - .27, cols=(), bars=(), frame=.04, wood=wood*1.15, kind=[1, 2, 3])
        for a, q in ((.95, 1.35), (1.45, 2.1)): box(u - .24, u + .24, d - .31, d - .275, a, q, mat='HeroWood', tone=wood*1.15, bevel=.025)

def front():
    with at(0, S.YF):
        for e in (-1, 1): pavilion(e*S.WP, S.WP - S.PI, corner=e, far=S.X + S.PD - S.WP); between(e)
        pavilion(0., S.RI); gable()
        for e in (-1, 1): porch(e*S.W2); door(e*S.W2, 0.)

def between(e):
    """The wall between the middle and a corner pavilion: three windows above, a door between two windows below."""
    q = sorted((e*S.RI, e*S.PI)); xs = [e*x for x in (S.W1, S.W2, S.W3)]; w = 1.16
    p.rustic(q[0], q[1], S.FOOT, .02, 0., **{**HEAVY, 'high': .8, 'length': 1.9}); p.rustic(q[0], q[1], .02, S.PLINTH - .2, 0., [(e*S.W2 - .814, e*S.W2 + .814, .747, 9)], **{**HEAVY, 'high': .72, 'length': 1.9})
    low = [SIDES(x, w, S.SILL, S.GTOP) for x in (xs[0], xs[2])] + [(xs[1] - .814, xs[1] + .814, S.PLINTH - .3, S.GTOP + .004)]
    p.rustic(q[0], q[1], S.PLINTH, S.SILL - .004, 0., [(xs[1] - .814, xs[1] + .814, 0, 9)], c=.01, deep=.05, high=1., length=1.7); p.rustic(q[0], q[1], S.SILL - .004, S.BAND - .08, 0., low, **HEAVY); [low_window(x, 0.) for x in (xs[0], xs[2])]
    discs(q[0] + .1, q[1] - .1, 0.); p.rustic(q[0], q[1], S.LEDGE, S.ARCHI, 0., [SIDES(x, 1.2, S.SILL2 if x != xs[1] else S.LEDGE + .02, S.TOP2) for x in xs], **FINE)
    for x in xs: top_window(x, 0., long=False) if x != xs[1] else top_door(x)
    n = 6; frieze(q[0] + .06, q[1] - .06, 0., [e*x for x in np.linspace(S.RI + .28, S.PI - .28, n)])

def top_door(c):
    global rail_iron
    keep, rail_iron = rail_iron, lambda *a: None          # a door to the balcony of the porch, no iron rail of its own
    try: top_window(c, 0., long=True)
    finally: rail_iron = keep


# --- gable, figures, dome -----------------------------------------------------------------------------------------------------------------------------------
def gable():
    d = S.ENT; z = S.CORN + .02; h = S.RI + .60; x1, top = .58, 12.98; k = (top - z)/(h - x1)
    for s in (-1, 1):
        L = [(s*h, z), (s*x1, top)]; L = L if s < 0 else L[::-1]          # the two slopes, broken in the middle for the shield
        carve.edge([(u, w - .27) for u, w in L][::-1], [(0, -.55), (0, .12), (.07, .16), (.08, .52), (.16, .55), (.22, .64), (.24, .64), (.27, -.55), (0, -.55)], d, tone=pale(), shut=False, ends=True)
        for u in (.86, 1.72): w = z + (h - u)*k - .26; carve.plate([(s*u - .13, w - .17 - s*k*(-.13)*0), (s*u + .13, w - .17), (s*u + .13, w + .06), (s*u - .13, w + .06)], [], d, d + .47, tone=pale())
    P = [(-h + .1, z - .03), (h - .1, z - .03), (x1, top - .24), (-x1, top - .24)]; sheet([(a, w + (.03 if w > z + .1 else 0)) for a, w in P], [], d + .02, T(p.STONE*.92), .7); sheet(P, [], d - .5, T(), .9, back=True)
    box(-.62, .62, d - .49, d + .01, 12.6, top - .26, tone=T(), bevel=.01); shield(d + .12, z + .02); [woman(s, d + .10) for s in (-1, 1)]

def shield(d, z):
    """The coat of arms without arms: a smooth oval in a frame of bands and curls, a palm leaf on top, two curls and leaves below."""
    t = pale(); box(-.50, .50, d - .30, d + .06, z - .03, z + .16, tone=t, bevel=.02); box(-.34, .34, d - .30, d + .02, z + .1, z + 1.42, tone=t, bevel=.03)
    k = f.Clay((-.62, -.10, -.05), (.62, .40, 2.0), .017); E = lambda a, r=1.: (.30*r*sin(a), .16, .72 + .40*r*cos(a))
    k.add(f.egg((0, .10, .72), (.25, .17, .34)), .004)
    for q in f.bend([E(a, 1.12) for a in np.linspace(0, 2*pi, 21)], .055): k.add(q, .012)
    for q in f.bend([E(a, 1.36) for a in np.linspace(.35, 2*pi - .35, 19)], .036): k.add(q, .01)
    def curl(x, z, r, s, n=1.35, w=.045, a0=0.):
        for q in f.bend([(x + s*r*(1 - t*.72)*cos(a0 + t*n*2*pi), .17, z + r*(1 - t*.72)*sin(a0 + t*n*2*pi)) for t in np.linspace(0, 1, 13)], np.linspace(w, w*.7, 13)): k.add(q, .008)
    for s in (-1, 1): curl(s*.24, .15, .13, s, a0=1.9); curl(s*.25, 1.33, .12, s, a0=-1.6); curl(s*.33, .62, .07, s, w=.03); curl(s*.41, 1.10, .06, s, w=.03); [k.add(q, .02) for q in f.bend([(s*.18, .15, .30), (s*.40, .14, .22), (s*.40, .12, .08), (s*.58, .10, .05)], [.06, .07, .05, .03])]
    for a in (-52, -27, 0, 27, 52): c = np.radians(a); l = .50 - .0022*abs(a); [k.add(q, .012) for q in f.bend([(.03*sin(c), .12, 1.32), (l*.55*sin(c), .15, 1.32 + l*.55*cos(c)), (l*sin(c), .20, 1.32 + l*cos(c))], [.04, .055, .072])]
    for s in (-1, 0, 1): k.add(f.limb((s*.05, .18, 1.10), (s*.13, .17, 1.27), .05, .06), .012)
    f.lay([k.skin(9000)], 0., d, z, 1., t)

def woman(s, d):
    """A woman resting on the slope, half draped, one knee up, a hand on the shield. s: the side she sits on. Heights as measured in the photograph of 2016."""
    class Body(f.Clay):
        def add(s, q, c=.02): [super(Body, s).add(x, c) for x in (q if isinstance(q, list) else [q])]; return s
    O = 12.9; k = Body((.42, -.36, -.62), (2.50, .46, 1.02), .021); A = lambda x, y, z: (x, y, z - O)
    k.add(f.egg(A(.93, .0, 13.10), (.24, .19, .20))); k.add(f.limb(A(.92, .0, 13.15), A(.91, .01, 13.42), .185, .150), .05); k.add(f.limb(A(.91, .01, 13.42), A(.91, .0, 13.64), .150, .180), .05); k.add(f.limb(A(.72, -.01, 13.71), A(1.11, -.01, 13.70), .072, .072), .06)
    for x in (.82, 1.01): k.add(f.egg(A(x, .135, 13.56), (.085, .050, .078)), .035)
    k.add(f.limb(A(.92, .0, 13.72), A(.94, .02, 13.88), .060, .054), .03)
    k.add(f.bend([A(.69, .0, 13.70), A(.60, .02, 13.40), A(.66, .14, 13.14)], [.066, .054, .038]), .02); k.add(f.egg(A(.67, .17, 13.09), (.045, .05, .055)), .02)
    k.add(f.bend([A(1.14, .0, 13.69), A(1.25, .05, 13.39), A(1.33, .20, 13.15)], [.066, .054, .038]), .02); k.add(f.egg(A(1.36, .22, 13.10), (.055, .045, .045)), .02)
    k.add(f.bend([A(1.00, .10, 13.08), A(1.62, .22, 12.98), A(2.10, .16, 12.58)], [.155, .100, .055]), .05); k.add(f.limb(A(2.10, .16, 12.56), A(2.33, .20, 12.48), .052, .032), .02)
    k.add(f.bend([A(1.00, -.08, 13.10), A(1.78, .02, 13.22), A(1.90, .0, 12.70)], [.165, .115, .095], creases=.020, n=7., seed=2), .05); k.add(f.limb(A(1.30, .06, 13.06), A(1.80, .04, 12.90), .13, .12, creases=.020, n=8., seed=4), .05)
    for i, (h, r) in enumerate(((13.27, .050), (13.15, .055), (13.02, .058), (12.90, .055))): k.add(f.bend([A(.66 - .02*i, .10, h + .08), A(.80, .20 + .01*i, h - .10 + .01*i), A(1.02, .23 + .01*i, h - .15), A(1.24 + .05*i, .21, h - .03 - .03*i)], [r*.7, r, r, r*.8], creases=.012, n=6., seed=i), .025)
    k.add(f.limb(A(.75, -.05, 12.95), A(1.7, -.05, 12.62), .16, .12, creases=.018, n=6., seed=9), .05)          # the cloth she sits on
    parts = [k.skin(9000)]; h = f.Clay((-.20, -.22, -.16), (.20, .22, .24), .0115); h.add(f.egg((0, .0, .03), (.092, .108, .135))); h.add(f.egg((0, -.045, .07), (.118, .118, .112)), .02); h.add(f.egg((0, .108, .015), (.015, .024, .034)), .010); h.add(f.egg((0, .085, -.075), (.036, .032, .028)), .02); h.add(f.limb((-.05, .098, .052), (.05, .098, .052), .014, .014), .010); h.add(f.limb((-.026, .098, -.036), (.026, .098, -.036), .011, .011), .008); [h.cut(f.egg((x, .118, .030), (.021, .016, .011)), .008) for x in (-.036, .036)]
    for a in np.linspace(0, 2*pi, 12)[:-1]: h.add(f.egg((.105*cos(a), -.04 + .105*sin(a)*(1 if sin(a) < 0 else .95), .115 + .018*cos(3*a)), (.036, .036, .030)), .012)
    for e in (-1, 1): [h.add(q, .012) for q in f.bend([(e*.10, -.02, .07), (e*.12, -.05, -.04), (e*.10, -.02, -.13)], [.036, .036, .024])]
    V, F, N = h.skin(3600); q = .55; V, N = [np.stack([X[:, 0]*cos(q) + X[:, 1]*sin(q), -X[:, 0]*sin(q) + X[:, 1]*cos(q), X[:, 2]], 1) for X in (V*1.12, N)]; parts.append((V + np.array(A(.95, .03, 13.99)), F, N))
    for V, F, N in parts:
        V = np.asarray(V, float)*(s, 1, 1); N = np.asarray(N, float)*(s, 1, 1); f.lay([(V, F if s > 0 else F[:, ::-1], N)], 0., d, O, 1., pale())

def dome():
    h, y = S.DOME; z0, z1, z2 = 13.3, 14.66, 17.22; lead = ZINC*1.02
    with at(0, y):
        r = h + .32; box(-r + .02, r - .02, -r + .02, r - .02, 12.2, z0 - .06, mat='HeroZinc', tone=ZINC*.8, bevel=.02)
        moulding(square(h - .3), [(0, z0 - .08), (.62, z0 - .07), (.62, z0 + .10), (.58, z0 + .13), (.48, z0 + .22), (.41, z0 + .36), (.38, z0 + .52), (.37, z1 - .20), (.42, z1 - .16), (.44, z1 - .09), (.40, z1 - .04), (.28, z1), (0, z1 + .01)], True, stone=9., mat='HeroZinc', tint=lead/p.STONE, even=.01)
        t = lambda v: np.clip((v*(z2 - z1) - .42)/(z2 - z1 - .42), 0, 1); curve = lambda v: (1.12 + (h - 1.12)*np.cos(t(v)**1.05*pi/2)**.80, z1 + np.clip(v, 0, 1)*(z2 - z1) - .30*t(v)**4*0)
        s_ = lambda v: np.sin(np.clip(v, 0, 1)*pi/2)**.9; path = lambda v: curve(s_(v))
        for turn in range(4):
            with at(0, 0, turn):
                def P(u, v, e=1e-3):
                    q = lambda u, v: np.stack([(2*u - 1)*path(v)[0], path(v)[0], path(v)[1]], -1); X = q(u, v); a, c = q(u + e, v) - q(u - e, v), q(u, np.minimum(v + e, 1)) - q(u, np.maximum(v - e, 0)); N = np.cross(c, a); N = N/np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-12); return X, N*np.sign(N[..., 1:2] + 1e-9)
                scales(P, (.335, .25), ZINC*1.05, mat='HeroZinc', thick=.03, even=.06)
                v = np.linspace(0, 1, 19); r_, z_ = path(v)
                for i in range(18): X, n = P(np.array([0., 1., 1., 0.]), v[[i, i, i + 1, i + 1]]); quad([tuple(q) for q in X - np.array([0, .05, .03])], tuple(n.mean(0)), ZINC, 'HeroZinc', 2.)          # the skin under the scales
                tube([(x + .012, x + .012, z + .012) for x, z in zip(r_, z_)], .075, 7, mat='HeroZinc', tone=ZINC*1.1)
        prof = [(1.30, z2 - .14), (1.30, z2 - .02), (1.16, z2 + .06), (1.14, z2 + .22), (1.17, z2 + .25), (1.17, z2 + .32), (1.08, z2 + .40), (1.00, z2 + .56), (.88, z2 + .60), (.86, z2 + .78), (.93, z2 + .84), (.93, z2 + .92), (1.01, z2 + .97), (1.01, z2 + 1.04), (1.10, z2 + 1.10), (1.12, z2 + 1.18), (1.02, z2 + 1.23), (.24, z2 + 1.42), (.11, z2 + 1.95), (.08, z2 + 1.96)]
        moulding(square(.6), [(r - .6, z) for r, z in prof], True, stone=9., mat='HeroZinc', tint=lead/p.STONE, even=.01); box(-.5, .5, -.5, .5, z2 - .2, z2 + 1.3, mat='HeroZinc', tone=lead, bevel=0)
        turned(0, 0, [(.085, z2 + 1.93), (.075, 21.0), (.055, 23.7), (.05, 23.82), (.005, 23.83)], 10, False, mat='HeroPaint', tone=RUST)

def square(r): return [(-r, r), (r, r), (r, -r), (-r, -r)]


# --- flanks and back ----------------------------------------------------------------------------------------------------------------------------------------
def side_pavilion(e, blind):
    """The flank of a corner pavilion; e: 1 where u grows to the front (garden side), -1 on the other side."""
    d = S.PD; A = lambda a, q: sorted((e*a, e*q)); c = e*18.3; g = 1.42; out = -S.YF + S.PD; u0, u1 = A(S.PAV, out); E = (1, 2) if e > 0 else (2, 1); w = 1.16
    p.rustic(u0, u1, S.FOOT, .02, d, ends=E, **{**HEAVY, 'high': .8, 'length': 1.9}); p.rustic(u0, u1, .02, S.PLINTH - .2, d, ends=E, **{**HEAVY, 'high': .72, 'length': 1.9})
    for a, q in ((S.PAV, 18.3 - g), (18.3 + g, out)): x = A(a, q); outer = q == out; p.rustic(x[0], x[1], S.PLINTH, S.BAND - .08, d, ends=(2 if outer and e < 0 else 1, 2 if outer and e > 0 else 1), **{**HEAVY, 'length': 1.3, 'high': (S.BAND - .08 - S.PLINTH)/9, 'c': .045, 'deep': .06}); p.rustic(x[0], x[1], S.LEDGE, S.ARCHI, d, ends=(2 if outer and e < 0 else 1, 2 if outer and e > 0 else 1), **{**FINE, 'length': .6})
    r = d - .24
    for s in (-1, 1):
        for a, q, k in ((S.PLINTH, S.BAND, .06), (S.LEDGE, S.ARCHI, .014)): quad([(c + s*g, y, w) for y, w in ((r - .06, a), (d - k, a), (d - k, q), (r - .06, q))], (-s, 0, 0), p.STONE*.9)
    p.rustic(c - g, c + g, S.PLINTH, S.BAND - .08, r, [] if blind else [SIDES(c, w, S.SILL, S.GTOP)], **HEAVY); quad([(c - g, r - .08, S.BAND - .09), (c + g, r - .08, S.BAND - .09), (c + g, d, S.BAND - .09), (c - g, d, S.BAND - .09)], (0, 0, -1), p.STONE*.75)
    if not blind: low_window(c, r)
    box(c - g + .01, c + g - .01, r - .08, d - .03, S.PLINTH - .06, S.PLINTH + .02, tone=pale())
    sheet(rect(c, 2*g + .02, S.LEDGE, S.ARCHI), [arch(c, .56, S.SILL2, 8.98)], r, T(), .7); arched(c, r, blind=blind, g=g); discs(u0 + .1, u1 - .1, d)
    k = 9; box(c - g + .02, c + g - .02, r - .02, d + .02, S.LEDGE - .01, S.LEDGE + .10, tone=pale()); box(c - g + .02, c + g - .02, r - .02, d + .05, S.SILL2 - .16, S.SILL2 + .005, tone=pale()); p.balusters(c - g + .04 + (np.arange(k) + .5)*(2*g - .08)/k, d - .1, S.LEDGE + .09, S.SILL2 - .15, .07)
    for a in (14.15, 14.80, 15.95, 16.60, 20.35, 21.0, 22.15, 22.80): p.pilaster(e*a, .44, d - .01, d + .13, S.PED, S.ARCHI, .43)
    for a, q in ((13.80, 15.15), (15.6, 16.95), (20.0, 21.35), (21.8, 23.15)): x = A(a, q); box(x[0], x[1], d - .05, d + .19, S.LEDGE - .01, S.PED - .14, tone=T(), bevel=.012); box(x[0] - .04, x[1] + .04, d - .05, d + .24, S.PED - .14, S.PED + .01, tone=pale(), bevel=.02)
    m.under([A(S.PAV, -S.YF + S.ENT)], d - .3, .42, S.ARCHI - .006, tone=p.STONE*.7); frieze(u0 + .05, u1 - .05, .42, [e*a for a in (14.15, 14.80, 15.95, 16.60, 20.35, 21.0, 22.15, 22.80)], rose=c)

def plain(u0, u1, xs, long=(), skip=(), ends=(1, 1), low=True, d=0., fine=True):
    """A long wall with a window over each window."""
    w = 1.16; H = [SIDES(x, w, S.SILL, S.GTOP) for x in xs] if low else []
    p.rustic(u0, u1, S.FOOT, S.PLINTH - .2, d, ends=ends, **{**HEAVY, 'high': .72, 'length': 1.9}); p.rustic(u0, u1, S.PLINTH, S.BAND - .08, d, H, ends=ends, **(HEAVY if fine else {**HEAVY, 'c': .01, 'deep': .012})); [low_window(x, d) for x in xs if low]
    p.rustic(u0, u1, S.LEDGE, S.ARCHI, d, [SIDES(x, 1.2, S.LEDGE + .02 if x in long else S.SILL2, S.TOP2) for x in xs], ends=ends, **FINE); [top_window(x, d, long=x in long) for x in xs]

def flanks():
    with at(-S.X, 0, 3):
        side_pavilion(1, False); c, h, o = S.LOG
        plain(S.BREAK, S.PAV, S.EAST[:6] + [c - 2.6, c, c + 2.6], S.BALC); plain(-S.YB, S.BREAK, S.EAST[6:], ends=(2, 1), fine=False); loggia(c, h, o); pipe(S.BREAK, .16)
    with at(S.X, 0, 1):
        side_pavilion(-1, True); plain(-S.PAV, 14.5, [-11.6, -8.9, 10., 13.]); plain(14.5, S.YB, [16., 19., 21.8], ends=(1, 2), fine=False); pipe(-7.35, .14)
    with at(0, S.YB, 2): plain(-S.X, S.X, [-13.2, -10.2, -7.2, -4., 0., 4., 7.2, 10.2, 13.2], ends=(2, 2), fine=False)
    with at(0, S.YF): [pipe(e*(S.X - .16), S.PD + .16, top=True) for e in (-1, 1)]

def pipe(u, d, top=False):
    """A drainpipe with a bucket under the cornice."""
    t = np.array((.62, .57, .46))
    if top: turned(u, d + .75, [(.10, 11.95), (.12, 12.2), (.17, 12.42), (.18, 12.55), (.12, 12.56)], 12, False, mat='HeroPaint', tone=t); L = [(u, d + .75, 12.0), (u, d + .66, 11.6), (u, d + .42, 11.0), (u, d + .40, 7.3), (u, d + .30, 6.9), (u, d + .28, 6.5), (u, d + .10, 6.1), (u, d + .02, 5.8), (u, d + .02, -1.5)]
    else: turned(u, d, [(.07, 11.3), (.15, 11.6), (.16, 11.72), (.1, 11.73)], 12, False, mat='HeroPaint', tone=t); L = [(u, d, 11.35), (u, d, 6.8), (u, d + .28, 6.5), (u, d + .28, 6.3), (u, d + .02, 5.9), (u, d + .02, -1.5)]
    for a, q in zip(np.array(L[:-1]), np.array(L[1:])): e = (q - a)/np.linalg.norm(q - a)*.03; tube([a - e, q + e], .062, 9, tone=t)
    [turned(u, y, [(.078, z), (.078, z + .06)], 9, False, mat='HeroPaint', tone=t*.9) for z, y in ((10.2, d + (.40 if top else 0)), (8.2, d + (.40 if top else 0)), (4.2, d + .02), (2.2, d + .02))]

def loggia(c, h, o):
    """The winter garden towards the park: a room with arched windows on three sides, on four tall square pillars."""
    zf, z0, zt = 6.42, 7.20, S.ARCHI; pil = [c - h + .42, c - 1.31, c + 1.31, c + h - .42]
    for u in pil:
        for y in (o - .42,): box(u - .34, u + .34, y - .34, y + .34, S.FOOT, 1.9, tone=T(), bevel=.015); box(u - .40, u + .40, y - .40, y + .40, 1.9, 2.1, tone=pale(), bevel=.03); pier(u - .29, u + .29, y - .29, y + .29, 2.08, 6.0, T(), worn=.012); quad([(u - .29, y - .29, 2.08), (u + .29, y - .29, 2.08), (u + .29, y - .29, 6.0), (u - .29, y - .29, 6.0)], (0, -1, 0), p.STONE); box(u - .37, u + .37, y - .37, y + .37, 5.98, 6.16, tone=pale(), bevel=.03)
    for u in (c - h + .42, c + h - .42): p.pilaster(u, .58, 0., .30, 2.1, 6.16, .4); box(u - .4, u + .4, 0., .40, S.FOOT, 2.1, tone=T(), bevel=.02)
    P = [(c - h, 0.), (c - h, o), (c + h, o), (c + h, 0.)]; moulding(P, [(-.80, 6.14), (0., 6.15), (0., 6.55), (.05, 6.57), (.05, 6.80), (.12, 6.86), (.14, 6.95), (.05, 7.0), (.05, z0), (-.4, z0 + .004)], stone=2.2, wet=.4)
    quad([(c - h + .7, .0, 6.30), (c + h - .7, .0, 6.30), (c + h - .7, o - .7, 6.30), (c - h + .7, o - .7, 6.30)], (0, 0, -1), p.STONE*.85)
    for q, r, n in (((c - h + .78, 0.), (c - h + .78, o - .78), (1, 0, 0)), ((c + h - .78, 0.), (c + h - .78, o - .78), (-1, 0, 0)), ((c - h + .78, o - .78), (c + h - .78, o - .78), (0, -1, 0))): quad([(*q, 6.145), (*r, 6.145), (*r, 6.31), (*q, 6.31)], n, p.STONE*.8)
    def face(u0, u1, cs, r):
        spr = 9.62; sheet([(u0, z0), (u1, z0), (u1, zt + .02), (u0, zt + .02)], [arch(x, r, 7.55, spr) for x in cs], 0., T(), .7)
        for x in cs:
            A = arch(x, r, 7.55, spr); p.reveal(A, 0., .28); window(A, -.14, cols=(.27, .73), bars=(.27, .67), frame=.07, wood=p.BROWN*.8, kind=p.PANES); a = [(x + r*cos(t), spr + r*sin(t)) for t in np.linspace(0, pi, 25)]; carve.edge(a, [(0, .001), (0, .04), (.10, .05), (.11, .08), (.18, .09), (.19, -.01)], 0., tone=pale(), shut=False, ends=True); carve.plate([(x - .08, spr + r - .02), (x + .08, spr + r - .02), (x + .12, spr + r + .24), (x - .12, spr + r + .24)], [], -.01, .13, tone=pale()); box(x - r - .12, x + r + .12, -.02, .10, 7.44, 7.56, tone=pale())
        e = [u0] + [v for a, q in zip(cs[:-1], cs[1:]) for v in [(a + q)/2]] + [u1]
        for i, x in enumerate(e):          # carved strips between the arches
            v = x + (.24 if i == 0 else -.24 if i == len(e) - 1 else 0); carve.relief(v - .19, v + .19, 7.62, 10.62, lambda Q: candelabrum(Q, v), 0., .06, step=.022, tone=pale())
    with at(c, -o): face(-h, h, [-2.62, 0., 2.62], .88)
    for s, t in ((-1, 3), (1, 1)):
        with at(c + s*h, 0, t): u = (0., o) if s < 0 else (-o, 0.); face(*u, [(o*.5 - 1.02)*(1 if s < 0 else -1), (o*.5 + 1.02)*(1 if s < 0 else -1)], .74)
    moulding(P, [(-.3, zt - .01), (.05, zt), (.05, zt + .20), (.12, zt + .24), (.06, zt + .28), (.06, zt + .80), (.16, zt + .86), (.34, zt + .92), (.36, zt + 1.04), (.44, zt + 1.12), (.1, zt + 1.18), (-.5, zt + 1.19)], stone=2.2, wet=.4)
    # its bent metal roof
    n = 9; a = np.linspace(0, pi/2, n) ; L = [(o + .22 - 1.3*(1 - cos(t)), zt + 1.16 + .72*sin(t)) for t in a] + [(-3.4, zt + 1.99)]
    for (y0, a0), (y1, a1) in zip(L[:-1], L[1:]): ny = np.array([0, a1 - a0, y0 - y1]); ny = ny/np.linalg.norm(ny); quad([(c - h - .2, y0, a0), (c + h + .2, y0, a0), (c + h + .2, y1, a1), (c - h - .2, y1, a1)], tuple(ny), ZINC, 'HeroZinc', 2.)
    for s in (-1, 1): sheet_side(c + s*(h + .2), s, L, zt + 1.16)
    for u in np.linspace(c - h - .15, c + h + .15, 14): tube([(u, y + .01, z + .012) for y, z in L], .018, 4, mat='HeroZinc', tone=ZINC*1.1)

def sheet_side(u, s, L, z0):
    P = [(y, z) for y, z in L] + [(L[-1][0], z0)]; V = np.array([(u, y, z) for y, z in P]); m.put('HeroZinc', V, np.tile([s, 0, 0.], (len(V), 1)), [[len(V) - 1, i, i + 1] for i in range(len(V) - 2)], V[:, 1:]/2, ZINC*.95)

def candelabrum(P, u):
    H = np.zeros(P.shape[:-1])
    for i, z in enumerate(np.arange(7.72, 10.5, .56)):
        H = np.maximum(H, flower(P, (u, z + .30), .075))
        for e in (-1, 1): H = np.maximum(H, carve.stroke(P, np.array([(u, z), (u + e*.10, z + .10), (u + e*.13, z + .26), (u + e*.05, z + .36)]), np.array([.03, .045, .035, .02]), .95)); H = np.maximum(H, carve.stroke(P, np.array([(u, z + .36), (u + e*.09, z + .44), (u + e*.12, z + .52)]), np.array([.03, .04, .02]), .9))
    return np.maximum(H, carve.stroke(P, np.array([(u, 7.66), (u, 10.58)]), .02, .7))


# --- roof, court, glass hall --------------------------------------------------------------------------------------------------------------------------------
def roof():
    x0, x1, y0, y1 = S.COURT; z = S.CORN + .05; e = .1; A = [(-S.X + e, S.YF + e), (S.X - e, S.YF + e), (S.X - e, S.YB - e), (-S.X + e, S.YB - e)]; mid = [((q[0] + r[0])/2, (q[1] + r[1])/2) for q, r in zip(A, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)])]; C = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; top = 13.45
    with at(0, 0):
        for i in range(4):
            j = (i + 1) % 4
            for (a, za), (q, zq) in (((A, z), (mid, top)), ((mid, top), (C, 12.75))):
                V = np.array([(a[i][0], -a[i][1], za), (a[j][0], -a[j][1], za), (q[j][0], -q[j][1], zq), (q[i][0], -q[i][1], zq)], float); N = np.cross(V[1] - V[0], V[3] - V[0]); N = N/np.linalg.norm(N); N = N if N[2] > 0 else -N; n = max(2, int(np.linalg.norm(V[1] - V[0])/1.25)); X = lambda u, v: (V[0]*(1 - u) + V[1]*u)*(1 - v) + (V[3]*(1 - u) + V[2]*u)*v
                for k in range(n):
                    for l in range(5): quad([tuple(X(u, v)) for u, v in ((k/n, l/5), ((k + 1)/n, l/5), ((k + 1)/n, (l + 1)/5), (k/n, (l + 1)/5))], tuple(N), ROOF, 'HeroZinc', 2.)
                for k in range(1, 2*n): tube([X(k/2/n, 0) + N*.012, X(k/2/n, 1) + N*.012], .014, 4, mat='HeroZinc', tone=ROOF*1.05)
            # walls of the court
            q, r = C[i], C[j]; quad([(q[0], -q[1], S.FOOT), (r[0], -r[1], S.FOOT), (r[0], -r[1], 12.75), (q[0], -q[1], 12.75)], [(0, -1, 0), (-1, 0, 0), (0, 1, 0), (1, 0, 0)][i], p.STONE*.8)
        quad([(x0, -y0, .1), (x1, -y0, .1), (x1, -y1, .1), (x0, -y1, .1)], (0, 0, 1), p.STONE*.5)
        for x, y, w in ((-9.5, -12., .7), (-9.2, 3., .7), (9.6, -11., .7), (9.4, 15., .7), (-9.8, 17., .6)): box(x - w/2, x + w/2, -y - .45, -y + .45, 12.6, 14.35, mat='HeroStep', tone=np.array((.33, .16, .11))*p.dice.uniform(.8, 1.1), bevel=.02); box(x - w/2 - .07, x + w/2 + .07, -y - .52, -y + .52, 14.35, 14.47, mat='HeroStep', tone=np.array((.33, .16, .11)), bevel=.02)
    for x, turn, ys in ((-S.X, 3, (-13.6, -1.1, 8.3)), (S.X, 1, (-2., 9., 17.))):          # round hoods for air
        with at(x, 0, turn):
            for y in ys: u = y if turn == 1 else -y; turned_x(u, -2.1, 12.42, .56, .75, ROOF*.8, 18); turned_x(u, -1.33, 12.42, .47, .03, ROOF*.12, 18)
    walls = [((x0 + x1)/2, y0, 2), ((x0 + x1)/2, y1, 0), (x0, (y0 + y1)/2, 1), (x1, (y0 + y1)/2, 3)]
    for x, y, t in walls:
        with at(x, y, t):
            for u in (-3.2, 0., 3.2): [p.glass(u, 1.2, a, q, .10, .68) for a, q in ((S.SILL, S.GTOP), (S.SILL2, S.TOP2))]

def link():
    """The glass hall of about 2012 between the two houses, dark glass before thin frames, with a flat roof and steps up to its door."""
    x0, x1, y0, y1, z = S.LINK; base = 1.05; t = (.055, .06, .065); L = np.array([[x0, y0], [x1, y0]]); G = (.33, .37, .40)
    for (q, r), out in (((( x0 + .55, y0), (x1, y0)), (0, -1, 0)), (((x1, y1), (x0, y1)), (0, 1, 0))):
        w = cw.flat_wall([(*q, base), (*r, base), (*r, z - .25), (*q, z - .25)], np.array(out, float)); a, e = w.ends(base); n = round((e - a)/1.95); W = (e - a)/n*1.0000001; H = np.linspace(base, z - .25, 7)
        for lo, hi in zip(H[:-1], H[1:]): cw.panes(w, W, lo, hi, tone=G, tilt=.0025, kind='bare'); cw.ledges(w, W, hi, high=.03, out=.015, tone=t)
        cw.uprights(w, W, base, z - .25, face=.035, out=.018, tone=t)
    bodies.box(x0 + .3, x1 - .02, y0 + .10, y1 - .10, S.FOOT, z - .1, 'HeroPaint', (.03, .032, .035)); bodies.box(x0 - .02, x1, y0 - .06, y1 + .06, z - .25, z, 'HeroPaint', (.40, .42, .43)); bodies.box(x0 + .5, x1, y0 - .05, y0 + .2, S.FOOT, base, 'HeroStep', p.STONE*.6)
    bodies.box(x0 - .01, x0 + .56, y0 - .10, y0 + 1.4, S.FOOT, z + .35, 'HeroStone', p.STONE*.9); bodies.box(x1 - .30, x1 + .02, y0 - .10, y0 + .5, S.FOOT, z + .02, 'HeroStone', p.STONE*.9)
    with at(0, y0):          # doors
        c = (x0 + x1)/2 - 2.; box(c - 2.1, c + 2.1, -.1, .35, base + 2.55, base + 2.85, mat='HeroPaint', tone=(.42, .43, .43))
        for u in (c - 1.05, c + 1.05): window(rect(u, 1.95, base + .02, base + 2.55), .10, cols=(.5,), bars=(), frame=.06, wood=np.array(t)*1.5, kind=[20, 21]); 
        # a paved terrace before it, granite steps down to the street
        q0, q1 = x0 + .30, x1 - .05; box(q0, q1, -.05, 13.6, S.FOOT, base - .02, mat='HeroStep', tone=np.array((.30, .27, .27)), bevel=.02)
        for i in range(6): box(q0 + .004*(i + 1), q1 - .004*(i + 1), 13.55, 13.6 + .36*(i + 1), S.FOOT, base - .02 - .165*(i + 1), mat='HeroStep', tone=np.array((.27, .24, .24))*p.dice.uniform(.93, 1.07), bevel=.015)


def build(parts=None):
    todo = dict(lines=lines, front=front, flanks=flanks, parapets=parapets, dome=dome, roof=roof, link=link)
    for k, g in todo.items():
        if not parts or k in parts: g()


def hull():
    X, F, B = S.X, S.YF, S.YB; H = m.hull_box; o = S.PD
    H(-X - o, X + o, F - o, F + 10.3, S.FOOT, S.CORN - .9); H(-X, X, F + 10.2, B, S.FOOT, S.CORN - .92); H(-X - 1.08, X + 1.08, F - 1.44, F + 11., S.CORN - .9, S.CORN); H(-X - .66, X + .66, F + 10.9, B + .66, S.CORN - .9, S.CORN - .02); H(-2.3, 2.3, S.DOME[1] - 2.3, S.DOME[1] + 2.3, 12., 17.4)
    for e in (-1, 1):
        c = e*S.W2; y = F - S.PORCH; H(c - 2.95, c + 2.95, y - .95, F, -1., .15); H(c - 2.4, c + 2.4, y - .1, F, 5.6, 7.4)
        for s in (-1, 1): q = sorted((c + s*1.25, c + s*2.4)); H(q[0], q[1], y - .1, y + 1.45, -1., 5.62)
        H(c - 1.4, c + 1.4, y + .3, F, .1, .75)
    c, h, out = S.LOG; H(-X - out - .44, -X, -c - h - .44, -c + h + .44, 6.1, S.CORN + .8)
    for u in (c - h + .42, c - 1.31, c + 1.31, c + h - .42): H(-X - out, -X - out + .85, -u - .4, -u + .4, S.FOOT, 6.12)
    x0, x1, y0, y1, z = S.LINK; H(x0, x1, y0 - .1, y1 + .06, S.FOOT, z); H(x0 + .3, x1 - .05, y0 - 13.6, y0, S.FOOT, 1.03); H(x0 + .3, x1 - .05, y0 - 15.76, y0 - 13.6, S.FOOT, .5)
