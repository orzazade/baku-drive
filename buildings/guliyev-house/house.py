"""The house of Ağabala Quliyev in Baku (Murtuza Muxtarov 24, 1899, now the Union of Architects), measured in photographs (README.md, "How the sizes were found").
Four fronts stand round a slightly crooked plan. Each has its own axes: u to the right as one looks at it, d out of the wall, z up from the pavement at the street
corner; metres. A plan is a list of steps (from u, to u, how far out); walls, ledges and carving all follow it."""
import numpy as np
from math import sin, cos, pi, tau, radians, hypot, atan2
import mason as m, gothic as g, carve as c, finestone as fs, moorish
from mason import window, boxes, box, rect, lin, trim, around, moulding, tube, flat
from gothic import cheek, turned, sheet, level

T = np.array([lin(h) for h in ('c3b198', 'bba98f', 'b3a188', 'cbbaa2', 'ab9980')])*(1.055, 1., .865)*1.36; m.TONES[:] = list(T*.6 + T.mean(0)*.4); m.TRIM = lin('c2b198')*(1.055, 1., .865)*1.36; m.MORTAR = T.mean(0)*.55
dice = np.random.default_rng(1899)
WHITE, DOOR, IRON, BRASS, PLANK, TILE = lin('e2ded4'), lin('38231a'), lin('2c2f30'), lin('b08d45'), lin('a4683c'), lin('3f5a4c')
CALM = tuple(range(16, 24))              # which windows of textures/pane: dark rooms, white curtains, cream blinds
CURTAIN, BLIND = tuple(range(8, 16)), tuple(range(8))
DEEP = -3.5
PLINTH, BELT, LEDGE, CAP, FRIEZE, CROWN = .89, 4.66, 5.60, 6.30, 9.97, 11.68        # heights of the ledges
TTOP = 12.30                                                                   # cornice of the corner towers
COURSE = .257

# --- the plan -------------------------------------------------------------------------------------------------------------------------------------------
class Front:
    def __init__(s, x, y, a): s.x, s.y, s.a = x, y, a
    def at(s): return m.at(s.x, s.y, s.a/(pi/2))
    def w(s, u, d): return (s.x + u*cos(s.a) + d*sin(s.a), -(s.y + u*sin(s.a) - d*cos(s.a)))          # a place on it in the axes of the whole house (x, -y)
def between(p, q): f = Front(p[0], -p[1], atan2(-(q[1] - p[1]), q[0] - p[0])); f.long = hypot(q[0] - p[0], q[1] - p[1]); return f
def meet(F, a, G, b):
    """Where the plane a out of F cuts the plane b out of G: its u on F and on G."""
    p, q = np.array(F.w(0, a)), np.array(G.w(0, b)); r, s = np.array(F.w(1, a)) - p, np.array(G.w(1, b)) - q; t = np.linalg.solve(np.stack([r, -s], 1), q - p); return float(t[0]), float(t[1])

LONG, WIDE = 22.1, 12.3
K = (-7.68, -11.55); AL = radians(84.85)
N = (K[0] + LONG*cos(AL), K[1] + LONG*sin(AL))
west = Front(*K, AL - pi); south = Front(*K, radians(-1.8))
e1 = (K[0] + WIDE*cos(radians(-1.8)), K[1] + WIDE*sin(radians(-1.8)))
north = Front(*N, radians(2.7) - pi); NL = 12.4; e2 = (N[0] + NL*cos(radians(2.7)), N[1] + NL*sin(radians(2.7)))
east = Front(*e1, atan2(e2[1] - e1[1], e2[0] - e1[0])); EL = hypot(e2[0] - e1[0], e2[1] - e1[1])
RING = [north, west, south, east]
BAY, MID = 3.45, 1.775                 # width of a tower, middle of its window
OR, OW = -11.05, 1.66                    # the oriel over the door: middle and half width
SLAB = 8.20                              # here the smooth wall with the second door begins
DOOR2 = 10.45
MAIN = -.15
LOW = {west: [(-LONG, BAY - LONG, 0.), (BAY - LONG, -BAY, MAIN), (-BAY, 0, 0.)], south: [(0, BAY, 0.), (BAY, SLAB, MAIN), (SLAB, WIDE, .10)], north: [(-NL, -BAY, MAIN), (-BAY, 0, 0.)], east: [(0, EL, MAIN)]}
P, Q, R0, NOTCH = .15, -.25, .84, -.05      # tower above: the piers, the wall between them, the notch at the corner
OUT = .75                                # how far the oriel stands out
bay = lambda s: [(0, .10, NOTCH), (.10, R0, P), (R0, 2.77, Q), (2.77, BAY, P)] if s > 0 else [(-BAY, -2.77, P), (-2.77, -R0, Q), (-R0, -.10, P), (-.10, 0, NOTCH)]
shift = lambda S, o: [(a + o, b + o, d) for a, b, d in S]
def up(cols=False, oriel=True):
    W = [(OR - OW, OR + OW, OUT)] if oriel else []
    if cols: W += [(u - .33, u + .33, MAIN + .17) for u in COLS]
    W = sorted(W); S = [(BAY - LONG, BAY - LONG, MAIN)]; e = BAY - LONG
    for a, b, d in W: S += [(e, a, MAIN), (a, b, d)]; e = b
    S = S[1:] + [(e, -BAY, MAIN)]; j = [(BAY, SLAB, MAIN), (SLAB, WIDE, 0.)]
    return {west: shift(bay(1), -LONG) + S + bay(-1), south: bay(1) + j, north: [(-NL, -BAY, MAIN)] + bay(-1), east: [(0, EL, MAIN)]}
COLS = (-6.58, -15.52)
UP = up(); TOPS = up(cols=True)

def steps(plan, F, e=0.):
    """The walls of one front, e further out than the plan: (from u, to u, d). At the corners they run to where the next front begins."""
    S = [list(q) for q in plan[F]]; i = RING.index(F); A, B = RING[i - 1], RING[(i + 1) % 4]
    for j in range(len(S) - 1):
        k = S[j][2] - S[j + 1][2]; o = e if k > 0 else -e; S[j][1] += o; S[j + 1][0] += o
    S[0][0] = meet(A, plan[A][-1][2] + e, F, S[0][2] + e)[1]; S[-1][1] = meet(F, S[-1][2] + e, B, plan[B][0][2] + e)[0]
    return [(a, b, d + e) for a, b, d in S]
def line(plan, F, e=0., part=None):
    out = []
    for a, b, d in steps(plan, F, e):
        if part and (b <= part[0] + 1e-6 or a >= part[1] - 1e-6): continue
        if part: a, b = max(a, part[0]), min(b, part[1])
        out += [F.w(a, d), F.w(b, d)]
    return out
def loop(plan, e=0.): return clean([p for F in RING for p in line(plan, F, e)])
def clean(p):
    q = [p[0]]
    for x in p[1:]:
        if hypot(x[0] - q[-1][0], x[1] - q[-1][1]) > 1e-4: q.append(x)
    return q[:-1] if hypot(q[0][0] - q[-1][0], q[0][1] - q[-1][1]) < 1e-4 else q
MIDDLE = {west: (BAY - LONG, -BAY), south: (BAY, WIDE + 1), north: (-NL - 1, -BAY)}         # the fronts between the towers
def spans(plan, e=0.): return [line(plan, west, e, MIDDLE[west]), line(plan, south, e, MIDDLE[south]) + line(plan, east, e) + line(plan, north, e, MIDDLE[north])]
def around_(path, prof, closed=False, **k): 
    with m.at(0, 0): moulding(clean(path), prof, closed=closed, **k)
def sides(path, closed=False, least=.12):
    p = clean(path); q = p + p[:1] if closed else p
    for a, b in zip(q[:-1], q[1:]):
        f = between(a, b)
        if f.long > least: yield f
def tower(e=0.):
    """The two towers as closed lines, e further out than the piers."""
    a, b = meet(west, P + e, south, P + e); c0 = (np.array(west.w(-BAY - e, 0)), np.array(west.w(-BAY - e, -1))); r = np.array(south.w(BAY + e, 0)), np.array(south.w(BAY + e, -1))
    cut = lambda A, B: tuple(A[0] + (A[1] - A[0])*np.linalg.solve(np.stack([A[1] - A[0], B[0] - B[1]], 1), B[0] - A[0])[0])
    one = [west.w(-BAY - e, P + e), west.w(a, P + e), south.w(BAY + e, P + e), cut(c0, r)]
    a, b = meet(north, P + e, west, P + e); c0 = (np.array(north.w(-BAY - e, 0)), np.array(north.w(-BAY - e, -1))); r = np.array(west.w(BAY - LONG + e, 0)), np.array(west.w(BAY - LONG + e, -1))
    return one, [north.w(-BAY - e, P + e), north.w(a, P + e), west.w(BAY - LONG + e, P + e), cut(c0, r)]

# --- stone ----------------------------------------------------------------------------------------------------------------------------------------------
def rustic(u0, u1, z0, z1, d, holes=(), drips=(), start=.95):
    """Even courses with a flat groove between them, as this house has on almost every wall."""
    if u1 - u0 < .02: return
    k = dict(joint=False, bevel=None, length=(.45, 1.05)); m.wall(u0, u1, z0 - .06, z1 + .08, d - .024, holes, course=1.2, tint=.40, **k); n0 = int(np.floor((z0 - start)/COURSE)); z = start + n0*COURSE
    while z < z1 - .03:
        a, b = max(z, z0), min(z + COURSE - .019, z1)
        if z1 - z - COURSE < .03: b = z1
        if b - a > .03: m.wall(u0, u1, a, b, d, [h for h in holes if min(q[1] for q in h) < b and max(q[1] for q in h) > a], drips, course=.5, **k)
        z += COURSE
def smooth(u0, u1, z0, z1, d, holes=(), drips=(), **k):
    if u1 - u0 > .02: m.wall(u0, u1, z0, z1, d, holes, drips, bevel=None, joint=False, **{**dict(course=.42, length=(.6, 1.3)), **k})
def walls(plan, z0, z1, lay, holes, e=0., part=None, drips=(), only=None):
    """All the walls of a storey, with the narrow sides where the plan steps."""
    for F in RING:
        S = steps(plan, F, e); H = holes.get(F, [])
        with F.at():
            for i, (a, b, d) in enumerate(S):
                if only and not only(F, a, b): continue
                h = [q for q in H if a - .3 < sum(x for x, _ in q)/len(q) < b + .3]; lay(a, b, z0, z1, d, h, drips=[(a, b, z, s, r) for z, s, r in drips])
        for (_, a, k), (_, _, d) in zip(S[:-1], S[1:]):
            f = between(F.w(a, k), F.w(a, d)); i = [q[0] for q in S].index(a); n = i if d > k else i - 1
            if only and not only(F, *S[n][:2]): continue
            u0, u1 = (-.03, f.long) if d > k else (0, f.long + .03); e0 = 0 if d > k else f.long
            with f.at():
                box(*((-.16, -.031) if d > k else (e0 + .031, e0 + .16)), -.15, .05, z0 - .04, z1 - .03, bevel=0.)      # behind the grooves in the inner corner
                lay(u0, u1, z0, z1, 0., [slit(f.long/2 + .02)] if abs(d - k) > .8 and z0 > LEDGE else [], drips=[(u0, u1, z, s, r) for z, s, r in drips])

def scroll(L, d, z0, z1, high=.024, pitch=.30, step=.0165, tone=None):
    """A running wave with small curls, laid on a ledge from 0 to L."""
    n = max(1, round(L/pitch)); p = L/n; h = z1 - z0; zc = (z0 + z1)/2
    def H(X):
        t = (X[..., 0]/p) % 1; z = (X[..., 1] - zc)/(h/2); e = 2*p/h; a = 1 - (np.abs(z - .70*np.sin(tau*t))/.24)**2; q = 0
        for u0, s in ((.25, -1), (.75, 1)):                # in every bend a leaf that curls back
            x = ((t - u0 + .5) % 1 - .5)*e; r = np.hypot(x, z - s*.20); w = np.hypot(x - .24*s, z - s*.36); q = np.maximum(q, np.clip((.62 - r)/.16, 0, 1)*np.clip((w - .22)/.14, 0, 1))
        return np.where(np.abs(z) < .94, np.clip(np.maximum(a, q), 0, 1)**.6, 0)
    c.relief(0, L, z0, z1, H, d, high, step, tone=tone, dark=.65)
def lobes(L, d, z, r, pitch, tone=None): n = max(1, round(L/pitch)); c.balls([((i + .5)*L/n, d, z) for i in range(n)], r, 6, tone=tone, squash=1.25)
def comb(L, d0, d1, z0, z1, pitch=.183, w=.62):
    """A row of small round arches hanging under a ledge."""
    n = max(1, round(L/pitch)); p = L/n; r = p*w/2; pts = [(0, z1), (0, z0)]
    for i in range(n): u = (i + .5)*p; pts += [(u - r, z0)] + [(u + r*cos(a), z1 - .055 - r + r*sin(a)) for a in np.linspace(pi, 0, 6)] + [(u + r, z0)]
    pts += [(L, z0), (L, z1)]; c.plate(pts, [], d0, d1, bevel=0.)
def flower(u, z, d, r=.075, tone=None): c.balls([(u + r*.62*cos(tau*i/6), d + .012, z + r*.62*sin(tau*i/6)) for i in range(6)] + [(u, d + .03, z)], [r*.42]*6 + [r*.40], 6, tone=tone)
def carved(u0, u1, z0, z1, d, seed=0, high=.035, step=.014, size=None, cut=None, tone=None, mirror=True): c.relief(u0, u1, z0, z1, g.vine(u0, u1, z0, z1, seed, mirror=mirror, size=size), d, high, step, dark=.68, cut=cut, tone=tone)
def field(u, z0, z1, w, d, seed=0):
    """A sunk panel with a carved ornament and a thin edge."""
    c.edge([(u - w/2, z0), (u + w/2, z0), (u + w/2, z1), (u - w/2, z1)], [(-.03, -.02), (-.02, .018), (.02, .018), (.03, -.02)], d); carved(u - w/2 + .03, u + w/2 - .03, z0 + .03, z1 - .03, d, seed, step=.013)
def ring(uc, zc, r, prof, d, a0=0., a1=180., n=26, tone=None): g.edge(c.arc((uc, zc), r, a0, a1, n), prof, d, tone=trim(1)[0] if tone is None else tone, shut=False)
def square(poly, d): return moorish.pane([poly], d, kind=CALM)

def post(u, d, z0, z1, r, cap=.32, base=.17, wide=1.72, foot=True, tone=None):
    """A thin column as at every window of this house: a ring, a fluted neck and a square head with two curls and a flower."""
    t = trim(1)[0] if tone is None else tone; h = r*wide; a = z1 - cap; b = z1 - cap*.40
    if foot: turned(u, d, [(r*1.62, z0), (r*1.62, z0 + base*.45), (r*1.40, z0 + base*.55), (r*1.50, z0 + base*.72), (r*1.35, z0 + base*.86), (r, z0 + base)], 12, False, tone=t)
    turned(u, d, [(r, z0 + base*.95 if foot else z0), (r*.95, a), (r*1.22, a + .008), (r*1.22, a + .030), (r*.9, a + .036)], 14, False, tone=t)
    c.bumpy(u, d, a + .03, b + .01, lambda w, q: r*(.98 + .42*q**2.5)*(1 - .20*np.abs(np.cos(w*4.5))**6), 36, 5, tone=t, top=True, foot=True)
    box(u - h*.86, u + h*.86, d - h*.86, d + h*.86, b, z1 - cap*.13, tone=t, bevel=.012); box(u - h, u + h, d - h, d + h, z1 - cap*.15, z1, tone=t, bevel=.008)
    k = b + cap*.10; q = h*.30; c.balls([(u + x*h*.80, d + h*.82, k) for x in (-1, 1)] + [(u - s_*h*.82, d - h*.1, k) for s_ in (-1, 1)], q, 7, tone=t); flower(u, k + cap*.05, d + h*.84, h*.34, t)

# --- windows below ------------------------------------------------------------------------------------------------------------------------------------------
def keyhole(u, a, z0, zc, r):
    """The light over a window: straight jambs that draw in to a neck and open to a circle."""
    b = 218.; q = c.arc((u, zc), r, 180 - b, b, 22); nz = q[0][1]
    return [(u - a, z0), (u + a, z0), (u + a, z0 + .07)] + [tuple(p) for p in q] + [(u - a, z0 + .07)]
def lobed(u, zc, r, a0, n, deep):
    """An arch with round lobes that hang inwards, from the right foot over the top to the left."""
    out = []; A = np.radians(np.linspace(a0, 180 - a0, n*6 + 1))
    for i, t in enumerate(A): x = (i % 6)/3 - 1; k = r - deep*max(0, 1 - x*x)**.5; out.append((u + k*cos(t), zc + k*sin(t)))
    return out
def low(u, d, pair=True, seed=0):
    """A window of the ground floor with its columns, its lobed arches and the carved field below. Returns the hole in the wall."""
    C = (-.445, .445) if pair else (0.,); a = .2875 if pair else .475; cols = (-.862, 0., .862) if pair else (-.68, .68); B, top = (.943, 4.36) if pair else (.80, 4.60); zc, rk, rl, ro = (3.93, .205, .325, .425) if pair else (3.98, .35, .50, .64); sill = 1.95
    h = rect(u, 2*B, .93, top); around(h, [(0, -.42), (0, 0)], d, skip_foot=False, stone=9, clean=.9); back = d - .24
    keys = [keyhole(u + x, a, 3.57, zc, rk) for x in C]; whole = [rect(u + x, 2*a, sill - .02, 3.57) for x in C]; both = [[q for q in w[:2]] + [(k[1][0], 3.58)] + k[2:] + [(k[0][0], 3.58)] for w, k in zip(whole, keys)]
    c.plate(rect(u, 2*B, sill - .03, top), both, back - .16, back, rim=False, tone=trim(1)[0]*.95)
    for i, (x, k) in enumerate(zip(C, keys)):
        e = back - .11; window(rect(u + x, 2*a, sill, 3.50), e, cols=(.5,) if not pair else (), bars=(), frame=.085, sash=.10, wood=WHITE*dice.uniform(.88, 1.03), kind=BLIND); box(u + x - a - .01, u + x + a + .01, e - .05, e + .045, 3.49, 3.575, mat='HeroWood', tone=WHITE*.95, bevel=0.)
        c.edge(k, [(-.055, -.05), (-.055, .0), (.012, .0)], e, 'HeroWood', WHITE); square([tuple(p) for p in c.inset(k, -.05)], e - .03)
    # under the sill
    sheet(rect(u, 2*B, .93, 1.82), [], d - .10); box(u - B, u + B, d - .42, d - .06, 1.79, 1.90, bevel=.012); box(u - B + .003, u + B - .003, d - .42, d + .002, 1.87, 1.948, bevel=.012)
    for x in cols: w = .12 if x else .13; x = max(-B + w, min(B - w, x)); box(u + x - w, u + x + w, d - .42, d - .035, .92, 1.80, bevel=.008); box(u + x - w - .025, u + x + w + .025, d - .3, d + .035, 1.875, 1.955, bevel=.012); box(u + x - w - .008, u + x + w + .008, d - .3, d - .005, 1.80, 1.88, bevel=.012); box(u + x - w - .015, u + x + w + .015, d - .3, d - .01, .90, 1.03, bevel=.008)
    for i, x in enumerate(C): w = .17 if pair else .30; field(u + x, 1.27, 1.61, 2*w, d - .10, seed + i); flower(u + x, 1.44, d - .09, .055)
    # columns
    for x in cols:
        post(u + x, d - .115, sill, 3.66, .066, cap=.34); box(u + x - .125, u + x + .125, d - .235, d + .015, 3.655, 3.74, bevel=.01)
    # the lobed arches
    foot = 3.73; a0 = -30. if pair else -26.; line_ = [(u + B, foot)] if B > cols[-1] else []; arcs = []
    for x in C[::-1]: q = lobed(u + x, zc, rl, a0, 11, .055 if pair else .07); arcs.append(q); line_ += [(q[0][0], foot)] + q + [(q[-1][0], foot)]
    outline = line_ + [(u - B, foot), (u - B, top), (u + B, top)]; f = d - .035; t = trim(1)[0]; c.plate(outline, [], back, f, bevel=.008, tone=t)
    for i, x in enumerate(C): ring(u + x, zc, ro, [(0, -.004), (0, .022), (.012, .034 + .002*i), (.045, .034 + .002*i), (.055, .022), (.055, -.004)], f, a0 + 8, 172 - a0, 30, tone=t)
    def H(P):
        out = np.zeros(P.shape[:-1])
        for x in C:                                          # small curls between the lobes and the ring
            r = np.hypot(P[..., 0] - u - x, P[..., 1] - zc); w = np.degrees(np.arctan2(P[..., 1] - zc, P[..., 0] - u - x)); w = np.where(w < -90, w + 360, w); s = (180 - 2*a0)/11; q = ((w - a0)/s) % 1 - .5; mid = (rl + ro)/2 + .01; e = np.hypot(q*s*pi/180*mid, r - mid); k = 1 - ((e - .032)/.018)**2; out = np.maximum(out, np.where((w > a0) & (w < 180 - a0) & (r < ro - .008) & (r > rl), k, 0))
        far = np.min([np.hypot(P[..., 0] - u - x, P[..., 1] - zc) for x in C], 0); return np.maximum(np.clip(out, 0, 1), np.where(far > ro + .06, V(P), 0))
    V = g.vine(u - B, u + B, zc - .1, top, seed + 40, size=.13); c.relief(u - B + .01, u + B - .01, foot + .02, top - .01, H, f, .030, .0135, tone=t, dark=.70)
    return h

def cellar(u, d, w=.88):
    h = rect(u, w, .04, .56); around(h, [(0, -.32), (0, 0)], d, skip_foot=False, stone=9, clean=.7); flat(rect(u, w + .06, .01, .59), d - .30, 'HeroPaint', IRON*.35)
    for i in range(8): x = u - w/2 + (i + .5)*w/8; tube([(x, d - .14, .03), (x, d - .14, .57)], .009, 5, tone=IRON)
    [tube([(u - w/2, d - .14, q), (u + w/2, d - .14, q)], .010, 5, tone=IRON) for q in (.16, .44)]; return h

# --- windows above -------------------------------------------------------------------------------------------------------------------------------------------
def tall(u, d, w=.92, seed=0, sill=CAP, under_=True):
    """A round-headed window of the upper floor between two thin columns."""
    r = w/2; sp = 8.15 if w < 1 else 8.20; B = r + .20; top = 9.10; h = rect(u, 2*B, sill - .02, top); around(h, [(0, -.34), (0, 0)], d, skip_foot=False, stone=9, clean=.92); back = d - .17
    o = m.arch(u, r, sill, sp, 18); c.plate(rect(u, 2*B, sill - .02, top), [o], back - .15, back, rim=False); white = WHITE*dice.uniform(.9, 1.04); window(rect(u, w, sill, sp - .06), back - .09, cols=(.5,), bars=(), frame=.075, sash=.10, wood=white, kind=CURTAIN); window(m.arch(u, r, sp - .06, sp, 18), back - .09, cols=(), bars=(), frame=.055, wood=white, kind=CURTAIN)
    for x in (-1, 1): post(u + x*(r + .10), d - .085, sill, sp + .04, .062, cap=.30, base=.15, wide=1.60)
    a = rect(u, 2*B, sp + .03, top); q = [(u + B, sp + .035)] + [(u + r + .025, sp + .035)] + [tuple(p) for p in c.arc((u, sp + .035), r + .025, 0, 180, 22)][1:] + [(u - B, sp + .035), (u - B, top), (u + B, top)]; f = d - .03; t = trim(1)[0]
    c.plate(q, [], back, f, bevel=.01, tone=t)
    for i, (o0, hi) in enumerate(((.035, .020), (.075, .030), (.115, .038))): ring(u, sp + .04, r + o0, [(-.002, -.004), (.004, hi*.7), (.018, hi), (.032, hi*.7), (.037, -.004)], f, 0, 180, 24, tone=t)
    R = r + .165; carved(u - B + .01, u + B - .01, sp + .06, top - .01, f, seed + 80, .030, .0135, size=.16, tone=t, cut=lambda X: np.hypot(X[..., 0] - u, X[..., 1] - sp - .04) > R)
    x = B + .05; g.edge([(u + x, sp - .12), (u + x, top + .05), (u - x, top + .05), (u - x, sp - .12)], [(-.058, -.02), (-.058, .022), (-.03, .034), (-.012, .034), (-.006, .020), (.022, .020), (.03, .044), (.055, .044), (.06, -.02)], d, tone=t*.98)
    return h
def slit(u):
    """The narrow window in the sides of the oriel."""
    h = m.arch(u, .24, 6.46, 8.12, 14); around(h, [(0, -.20), (0, .035), (.03, .05), (.09, .05), (.11, .03), (.11, 0)], 0., skip_foot=False, stone=9); window(h, -.13, cols=(), bars=(.76,), frame=.045, sash=.04, wood=WHITE, kind=CURTAIN); box(u - .38, u + .38, -.05, .075, 6.38, 6.455); return h
def breast(u, d, w=.92, seed=0, d_=None):
    """The field under an upper window between two small piers."""
    for x in (-1, 1): box(u + x*(w/2 + .10) - .10, u + x*(w/2 + .10) + .10, d - .1, d + .052, LEDGE - .02, CAP - .10, bevel=.008)
    field(u, LEDGE + .09, LEDGE + .47, w*.86, d, seed + 20)

# --- what the fronts carry -----------------------------------------------------------------------------------------------------------------------------------
LOWS = {west: [(-MID, 0), (-5.15, 1), (-8.0, 1), (-14.1, 1), (-16.95, 1), (MID - LONG, 0)], south: [(MID, 0), (4.50, 1), (7.20, 1)], north: [(-MID, 0), (-5.1, 1), (-7.6, 1), (-10.1, 1)], east: []}
TALL = {west: [-5.15, -8.0, -14.1, -16.95], south: [4.50, 7.20, DOOR2], north: [-5.1, -7.6, -10.1], east: []}
TOWERS = {west: [-MID, MID - LONG], south: [MID], north: [-MID]}
def depth(plan, F, u): return next(d for a, b, d in plan[F] if a <= u <= b)
YARD = [2.2 + i*3.1 for i in range(7)]

def lower():
    H, D = {}, {}
    for F in RING:
        with F.at():
            H[F] = [low(u, depth(LOW, F, u), bool(k), seed=int(dice.integers(99))) for u, k in LOWS[F]]; D[F] = [cellar(u, depth(LOW, F, u) + .08) for u, k in LOWS[F]]
    with east.at():
        for u in YARD: H[east].append(plain(u, 1.9, 3.9, MAIN))
    H[west].append(rect(OR, 1.46, -.05, 4.06)); D[west].append(rect(OR, 1.46, -.05, 1.5)); H[south].append(rect(DOOR2, 2.44, -.62, 4.33)); D[south].append(rect(DOOR2, 2.44, -.62, 1.5))
    slab = lambda F, a, b: (F is south and a > SLAB - .5) or F is east
    dr = [(BELT, .16, 1.), (1.9, .10, .9)]
    walls(LOW, PLINTH - .02, BELT, rustic, H, drips=dr, only=lambda F, a, b: not slab(F, a, b)); walls(LOW, PLINTH - .02, BELT, smooth, H, drips=dr, only=slab)
    walls(LOW, DEEP, PLINTH, smooth, D, e=.08, drips=[(PLINTH, .12, .9)])
    walls(LOW, BELT, 5.17, smooth, {}, drips=[(5.15, .34, .5)])
    p = loop(LOW); parts = gaps(p, [(west, OR, .745), (south, DOOR2, 1.235)])
    for q in parts: around_(q, [(.06, .812), (.084, .82), (.084, .885), (.05, .925), (.0, .955)], stone=1.4)
    with m.at(0, 0): level(p, 5.166, up=True)
    around_(p, [(0, BELT - .01), (.035, BELT), (.045, BELT + .07), (.02, BELT + .10), (0, BELT + .11)], True, stone=1.6)
    for F in RING:                                      # the long flat panels and the flowers over the windows
        with F.at():
            for u, k in LOWS[F]:
                d = depth(LOW, F, u); w = 1.0 if k else .72; c.edge(rect(u, 2*w, 4.90, 5.10), [(-.03, -.004), (-.028, .016), (0, .020), (.012, -.004)], d)
                if k: [flower(u + x, 4.51, d + .004) for x in (-.445, .445)]
def gaps(p, holes):
    """Cuts the closed line at the doors: open lines from one door to the next."""
    pts = p + p[:1]; out, now = [], []
    for a, b in zip(pts[:-1], pts[1:]):
        now.append(a); f = between(a, b)
        for F, u, w in holes:
            q0, q1 = np.array(F.w(u - w, 0)), np.array(F.w(u + w, 0)); t = np.array([b[0] - a[0], b[1] - a[1]])/max(f.long, 1e-9); s0, s1 = [float((q - a)@t) for q in (q0, q1)]; off = abs(float((q0 - a)@np.array([-t[1], t[0]])))
            if 0 < s0 < f.long and 0 < s1 < f.long and off < .3 and s1 > s0: now.append(tuple(np.array(a) + t*s0)); out.append(now); now = [tuple(np.array(a) + t*s1)]
    out[0] = now + out[0]; return out

def plain(u, z0, z1, d, w=1.0):
    h = rect(u, w, z0, z1); around(h, [(0, -.24), (0, 0)], d, skip_foot=False, stone=9, clean=.9); window(h, d - .18, wood=WHITE*.9); box(u - w/2 - .08, u + w/2 + .08, d - .05, d + .07, z0 - .12, z0 - .01); return h

def ledge():
    """The rich ledge between the storeys, and the smooth band over it with the fields under the windows."""
    p = loop(UP)
    with m.at(0, 0): level(p, 5.168, up=False)
    around_(p, [(0, 5.16), (.025, 5.17), (.035, 5.22), (.11, 5.33), (.15, 5.38), (.17, 5.385), (.17, 5.41), (.20, 5.415), (.20, 5.555), (.0, LEDGE + .01)], True, stone=1.5)
    for f in sides(loop(UP, .20), True):
        with f.at(): scroll(f.long, .0, 5.425, 5.545)
    for f in sides(loop(UP, .085), True):
        with f.at(): lobes(f.long, 0., 5.275, .036, .085)
    walls(UP, 5.17, CAP, smooth, {}, drips=[(CAP, .14, .5)])
    around_(p, [(0, 6.14), (.02, 6.15), (.045, 6.20), (.075, 6.23), (.075, 6.29), (0, CAP + .025)], True, stone=1.5)
    for F in RING[:3]:
        with F.at():
            for u in TALL[F] + TOWERS[F]: breast(u, depth(UP, F, u), .92 if u in TALL[F] else 1.05, int(dice.integers(99)))
    with west.at():
        for x in (-.37, .37): field(OR + x, LEDGE + .09, LEDGE + .47, .56, OUT, 31)
        box(OR - .10, OR + .10, .6, OUT + .05, LEDGE - .02, CAP - .1); [box(OR + s*.85 - .10, OR + s*.85 + .10, .6, OUT + .05, LEDGE - .02, CAP - .1) for s in (-1, 1)]

def upper():
    H = {F: [] for F in RING}
    for F in RING[:3]:
        with F.at():
            H[F] = [tall(u, depth(UP, F, u), seed=int(dice.integers(99))) for u in TALL[F]] + [tall(u, Q, 1.05, seed=int(dice.integers(99))) for u in TOWERS[F]] + [rect(u, 1.80, 9.36, 10.95) for u in TOWERS[F]]
    with east.at():
        for u in YARD: H[east].append(plain(u, 6.9, 9.0, MAIN))
    with west.at(): H[west].append(oriel())
    dr = [(FRIEZE, .20, 1.1), (CAP + .5, .08, .6)]
    walls(UP, CAP - .01, CROWN - .03, tower_or(rustic), H, drips=dr, only=lambda F, a, b: F is not east); walls(UP, CAP - .01, CROWN - .3, smooth, H, drips=dr, only=lambda F, a, b: F is east)
    frieze()
def tower_or(lay):
    """The rows stop at the frieze; over it the wall is smooth."""
    def f(a, b, z0, z1, d, h, drips=()): lay(a, b, z0, FRIEZE, d, h, drips); smooth(a, b, FRIEZE, z1, d, [q for q in h if max(z for _, z in q) > FRIEZE], [(a, b, z1, .26, .9)])
    return f

def bracket(u, d, z=11.22, w=.17):
    """A small hanging bracket in three steps that ends in a point."""
    t = trim(1)[0]; w *= dice.uniform(.97, 1.03); z += dice.uniform(-.004, .004); d += dice.uniform(-.004, .004); box(u - w/2, u + w/2, d - .05, d + .25, z - .12, z, tone=t, bevel=.01); box(u - w*.44, u + w*.44, d - .05, d + .23, z - .28, z - .115, tone=t, bevel=.02); box(u - w*.36, u + w*.36, d - .05, d + .16, z - .43, z - .275, tone=t, bevel=.02)
    c.balls([(u + x*w, d + .235, z - .29) for x in (-.30, .30)] + [(u, d + .165, z - .44)], w*.17, 6, tone=t); turned(u, d + .03, [(.004, z - .64), (w*.16, z - .60), (w*.34, z - .50), (w*.36, z - .42)], 8, False, tone=t)

def frieze():
    """Everything over the upper windows between the towers: arches in a row, brackets and the cornice."""
    for p in spans(UP): around_(p, [(0, 9.93), (.03, 9.94), (.045, 9.98), (.02, 10.02), (0, 10.03)], stone=1.6)
    for f in [f for q in spans(UP) for f in sides(q, least=.5)]:
        if abs(f.long - 2*OW) < .05 and abs(f.a - west.a) < .05: continue
        with f.at(): comb(f.long, .0, .045, 10.06, 10.36)
    for p in spans(TOPS): around_(p, [(0, 10.45), (.03, 10.46), (.07, 10.53), (.09, 10.55), (.09, 10.60), (0, 10.63)], stone=1.6); around_(p, [(0, 11.18), (.05, 11.20), (.05, 11.25), (.27, 11.26), (.29, 11.32), (.29, 11.38), (.36, 11.46), (.41, 11.52), (.41, 11.62), (-.25, CROWN + .02)], stone=1.6, tint=.86)
    for f in [f for q in spans(TOPS) for f in sides(q, least=.5)]:
        with f.at():
            L = f.long; n = max(2, round((L - .25)/.62) + 1); U = np.linspace(.125, L - .125, n)
            for u in U: bracket(u, 0.)
            for a, b in zip(U[:-1], U[1:]): w = b - a - .27; boxes([((a + b)/2, .01, 10.90)], (w, .07, .20), tone=trim(1), bevel=.015)
    with west.at():
        for u in COLS:
            d = MAIN; box(u - .33, u + .33, d - .05, d + .165, 10.47, CROWN - .1); box(u - .60, u + .60, d - .50, d - .07, CROWN - .2, CROWN + .012, bevel=0.); turned(u, d + .10, [(.02, 7.42), (.05, 7.45), (.06, 7.50), (.045, 7.54), (.13, 7.66), (.19, 7.74), (.19, 7.80), (.14, 7.82), (.18, 7.88), (.155, 7.94), (.152, 9.74)], 20, False)
            c.balls([(u + .12*cos(tau*i/10), d + .10 + .12*sin(tau*i/10), 7.68) for i in range(10)], .035, 6); c.capital(u, d + .10, 9.72, 10.40, .185, square=.29, nt=60, nz=16); box(u - .29, u + .29, d - .03, d + .39, 10.39, 10.50)

# --- the towers -------------------------------------------------------------------------------------------------------------------------------------------------
def half(z): return float(np.interp(z, (9.22, 9.50, 9.85, 10.20, 10.42, 10.62, 10.80, 10.93, 11.01, 11.05), (.90, .80, .67, .56, .52, .455, .35, .23, .11, .0)))
def niche(u, seed=0):
    """The stalactites and the shell over a tower window, set in a carved field."""
    f = .125; z0, top, wid = 9.20, 11.62, (2.77 - R0)/2; Z = [9.34, 9.52, 9.70, 9.88, 10.06, 10.24, 10.42]; n_ = len(Z) - 1; deep = f - Q + .06; t = trim(1)[0]
    hole = [(u - half(z), z) for z in np.linspace(11.04, z0, 26)] + [(u + half(z), z) for z in np.linspace(z0, 11.04, 26)] + [(u, 11.05)]
    out = [(u - wid, z0), (u - half(z0), z0)] + [(u - half(z), z) for z in np.linspace(z0, 11.04, 26)][1:] + [(u, 11.05)] + [(u + half(z), z) for z in np.linspace(11.04, z0, 26)] + [(u + wid, z0), (u + wid, top), (u - wid, top)]
    c.plate(out, [], f - .10, f, bevel=.012, tone=t); L = [(half(z) + .04, deep*(1 - .80*((z - Z[0])/1.8)), 7. - .75*i) for i, z in enumerate(Z)]; k = 14
    for z in np.arange(z0 + .03, 10.95, .05): [box(*sorted((u + s*(half(z) + .046), u + s*(half(z) + .13))), f - .17, f - .055, z, z + .053, bevel=0.) for s in (-1, 1)]     # behind the rim of the opening
    ln = lambda a, n: fs.niche_line(a[0], a[1], a[2], n, f - .05) + [u, 0]; fs.stalactite([(ln(L[i], k - i), ln(L[i + 1], k - i), Z[i], Z[i + 1]) for i in range(n_)], tone=t, seed=seed, hollow=1.05, foot=.30, tip=2.0, fine=(5, 6))
    for i in range(n_):                                          # drops that hang from every tier before the cells, longer in the lower rows
        q = np.array(ln(L[i], k - i))[1:-1]; e = .165 - .010*i
        for j, (x, y) in enumerate(q):
            if j % 2 == i % 2 and abs(x - u) < half(Z[i]) - .05: r = .046 - .0025*i; o = .93; turned(u + (x - u)*o, y + .030, [(.004, Z[i] - e), (r*.45, Z[i] - e*.72), (r*.55, Z[i] - e*.25), (r, Z[i] + .01), (r*1.1, Z[i] + .075), (r*.6, Z[i] + .10)], 6, True, tone=t)
    fs.vault(lambda z: half(min(z, 11.048)) + .012, L[-1][1], Z[-1] - .02, 11.054, f - .05, u, (L[-1][2], 2.1), 15, .05, tone=t, n=12)
    q = ln(L[-1], k - n_ + 1); n = len(q); m.put('HeroStone', np.concatenate([np.concatenate([(q - [u, f])*s + [u, f], np.full((n, 1), Z[-1] - .004)], 1) for s in (.985, 1.25)]), [(0, 0, 1.)]*(2*n), m.grid_faces(n, 2), np.concatenate([q, q]), t*.5)
    # the cupboard behind it (the wall has a hole there), and the small ledge on hanging points that it stands on
    for a in ((u - 1.0, u + 1.0, Q - .40, Q - .36, 9.24, 11.06), (u - 1.0, u - .88, Q - .37, Q - .028, 9.24, 11.06), (u + .88, u + 1.0, Q - .37, Q - .028, 9.24, 11.06), (u - .9, u + .9, Q - .37, Q - .029, 9.26, 9.38), (u - .9, u + .9, Q - .37, Q - .029, 10.93, 11.05)): box(*a, bevel=0.)
    W = wid - .004; A = [(-W, f - .10), (-W, (f + Q)/2 - .05), (-W, Q)] + [(-W + 2*W*i/12, Q) for i in range(1, 12)] + [(W, Q), (W, (f + Q)/2 - .05), (W, f - .10)]; B = [(x*(W - .065)/W, y + (.065 if y == Q else 0)) for x, y in A]
    fs.stalactite([(np.array(A) + [u, 0], np.array(B) + [u, 0], 9.19, 9.305)], tone=t, seed=seed + 1, hollow=.35, foot=.35, tip=2.2, fine=(4, 4))
    box(u - W, u + W, Q - .05, Q + .082, 9.30, 9.348, tone=t, bevel=.01); [box(*sorted((u + s*W, u + s*(W - .078))), Q + .07, f - .09, 9.301, 9.347, tone=t, bevel=.01) for s in (-1, 1)]
    for s in (-1, 1): a, b = sorted((u + s*half(z0), u + s*wid)); box(a, b, Q - .02, f - .02, z0 - .02, z0 + .02, bevel=0.) if b - a > .02 else None
    r = [(u + half(z) + .0, z) for z in np.linspace(9.98, 11.04, 18)] + [(u, 11.052)] + [(u - half(z), z) for z in np.linspace(11.04, 9.98, 18)]; g.edge(r, [(.0, -.01), (.0, .02), (.018, .034), (.04, .02), (.045, -.01)], f, tone=t, shut=False)
    x = wid - .20; carved(u - x, u + x, 9.75, top - .24, f, seed, .032, .0145, size=.17, tone=t, cut=lambda X: np.abs(X[..., 0] - u) > np.interp(X[..., 1], np.linspace(9.2, 11.12, 40), [half(q) + .055 for q in np.linspace(9.2, 11.05, 40)], right=-1))
    for s in (-1, 1): a, b = sorted((u + s*(x + .025), u + s*(wid - .015))); carved(a, b, 9.62, top - .23, f, seed + 3, .032, .0135, size=.13, tone=t, mirror=False)
    carved(u - wid + .02, u + wid - .02, top - .20, top - .02, f, seed + 5, .032, .0135, size=.13, tone=t); g.edge([(u + x + .01, 9.55), (u + x + .01, top - .215), (u - x - .01, top - .215), (u - x - .01, 9.55)], [(-.012, -.01), (-.008, .02), (.008, .02), (.012, -.01)], f, tone=t, shut=False)
    # the pier heads under the field grow out in steps
    for s in (-1, 1): [box(*sorted((u + s*(wid - .02 - i*.022), u + s*(wid + .018 + .003*i))), Q, P + .004 + .012*i, 8.98 + .075*i, 9.06 + .075*i, bevel=.008, tone=t) for i in range(3)]

def towers():
    for F in RING[:3]:
        with F.at():
            for u in TOWERS[F]:
                niche(u, int(dice.integers(99)))
                s = -1 if F is south or u < -9 else 1            # on which side the street corner lies
                g.shaft(u + s*(MID - .155), P + .012, 8.78, 11.02, .055, cap=.16, base=.14, n=12, wide=1.4)
    for k, q in enumerate(tower()):                    # frieze of small stalactites, cornice, wall and teeth all round
        for f in sides(q, True):
            with f.at():
                n = max(3, round(f.long/.30)); w = f.long/n; t = trim(n)
                boxes([((i + .5)*w, .035, 11.79) for i in range(n)], (w*.80, .11, .17), tone=t, bevel=.03); boxes([((i + .5)*w, .07, 11.94) for i in range(n)], (w*.985, .18, .15), tone=t, bevel=.02); c.balls([(i*w, .05, 11.70) for i in range(1, n)], .032, 6)
                smooth(0, f.long, 11.63, TTOP - .1, -.012, drips=[(0, f.long, 12.05, .3, .5)]) if min(abs(sin((f.a - F.a)/2)) for F in RING[:3]) < .02 else smooth(0, f.long, 10.9, TTOP - .1, -.012, drips=[(0, f.long, 12.05, .3, .5)])
        with m.at(0, 0): level(q, 11.63, up=False)
        around_(q, [(0, 11.98), (.08, 11.99), (.10, 12.04), (.13, 12.06), (.20, 12.13), (.23, 12.15), (.23, 12.27), (-.12, TTOP + .01)], True, stone=1.3)
        for f in sides(q, True):
            with f.at():
                n = round(f.long/.43); w = f.long/n
                for i in range(n): x = (i + .5)*w; h = .34*dice.uniform(.86, 1.04); m.solid([(x - w*.30, TTOP - .02), (x + w*.30, TTOP - .02), (x + w*.44, TTOP + h), (x - w*.44, TTOP + h)], -.10, .18, tone=trim(1)[0], bevel=.01)
        X = [(a, b) for a, b in tower(-.03)[k]]; roof(X, TTOP - .02, .30)

def corbels():
    """Pairs of stepped brackets under the piers of the towers."""
    for F in RING[:3]:
        with F.at():
            for u in TOWERS[F]:
                for x in (-1.545, -1.165, 1.165, 1.545):
                    t = trim(1)[0]; a = [(-.05, 4.18), (.05, 4.18), (.06, 4.28), (.03, 4.31), (.09, 4.42), (.13, 4.52), (.13, 4.62), (.09, 4.66), (.16, 4.74), (.22, 4.86), (.22, 5.02), (.27, 5.04), (.27, 5.17), (-.05, 5.17)]; side(u + x, .21, a, 0., t)
def side(u, w, prof, d, tone, mat='HeroStone'):
    """A body with the outline prof (d, z) seen from the side, w wide."""
    V, F = c.fill([c.closed(prof)]); p = c.closed(prof)
    for s in (-1, 1): m.put(mat, np.stack([np.full(len(V), u + s*w/2), d + V[:, 0], V[:, 1]], 1), np.tile([s, 0., 0], (len(V), 1)), F, V/m.TILE, tone)
    q = np.roll(p, -1, 0); t = q - p; ln = np.linalg.norm(t, axis=1); n = np.stack([t[:, 1], -t[:, 0]], 1)/ln[:, None]
    for a, b, k in zip(p, q, n): m.put(mat, [(u - w/2, d + a[0], a[1]), (u + w/2, d + a[0], a[1]), (u + w/2, d + b[0], b[1]), (u - w/2, d + b[0], b[1])], [(0, k[0], k[1])]*4, [(0, 1, 2), (0, 2, 3)], np.array([(0, 0), (w, 0), (w, 1), (0, 1)])/m.TILE, tone)

# --- the oriel and the first door -------------------------------------------------------------------------------------------------------------------------------
def oriel():
    """The window of the oriel; its sides, its floor and what carries it are in `entry`."""
    u, d, a, z0, z1 = OR, OUT, .735, CAP + .12, 9.12; B = a + .19; top = 9.70; h = rect(u, 2*B, z0 - .02, top); around(h, [(0, -.30), (0, 0)], d, skip_foot=False, stone=9); back = d - .15; k = .14
    o = [(u - a, z0), (u + a, z0), (u + a, z1 - k), (u + a - k*.3, z1 - k*.3), (u + a - k, z1), (u - a + k, z1), (u - a + k*.3, z1 - k*.3), (u - a, z1 - k)]; c.plate(rect(u, 2*B, z0 - .02, top), [o], back - .13, back, rim=False)
    window(o, back - .07, cols=(.27, .5, .73) if False else (.5,), bars=(.66,), frame=.07, sash=.075, wood=WHITE, kind=CURTAIN); box(u - .075, u + .075, back - .10, back + .01, z0, z1 - .04, mat='HeroWood', tone=WHITE, bevel=.01); c.balls([(u, back + .01, 9.0), (u, back + .01, 8.02)], .055, 8, 'HeroWood', WHITE)
    for s in (-1, 1): post(u + s*(a + .10), d - .075, z0, 8.42, .066, cap=.32, base=.15, wide=1.60)
    t = trim(1)[0]; q = [(u + B, 8.41), (u + a + .02, 8.41), (u + a + .02, z1 - .10), (u + a - .10, z1 + .03), (u - a + .10, z1 + .03), (u - a - .02, z1 - .10), (u - a - .02, 8.41), (u - B, 8.41), (u - B, top), (u + B, top)]; f = d - .02; c.plate(q, [], back, f, tone=t)
    for o_, r in ((.05, .020), (.105, .016)): e = a + o_; c.rope([(u + e, f + .005, 8.44), (u + e, f + .005, z1 + o_ - .13), (u + e - .13, f + .005, z1 + o_), (u - e + .13, f + .005, z1 + o_), (u - e, f + .005, z1 + o_ - .13), (u - e, f + .005, 8.44)], r, tone=t, caps=True)
    carved(u - B + .02, u + B - .02, z1 + .23, top - .06, f, 5, .03, .014, size=.12, tone=t)
    x = B + .06; g.edge([(u + x, 8.24), (u + x, top + .06), (u - x, top + .06), (u - x, 8.24)], [(-.065, -.02), (-.065, .025), (-.02, .036), (-.01, .02), (.03, .02), (.04, .046), (.07, .046), (.075, -.02)], d, tone=t); return h
def entry():
    """What carries the oriel, and the door under it."""
    with west.at():
        u, w = OR, MAIN; t = trim(1)[0]; z = 5.02
        level([(u - OW + .01, w - .05), (u + OW - .01, w - .05), (u + OW - .01, OUT - .01), (u - OW + .01, OUT - .01)], z + .10, 'HeroWood', PLANK*.45, up=False)
        for s in (-1, 1): box(*sorted((u + s*(OW - .62), u + s*(OW + .02))), w - .03, OUT + .02, z - .01, z + .115)
        box(u - OW + .1, u + OW - .1, OUT - .26, OUT + .012, z, z + .11)
        for i in range(4): box(u - .98 + .50*i, u - .98 + .50*i + .44, w, OUT - .32, z + .05, z + .11, mat='HeroWood', tone=PLANK*dice.uniform(.4, .55), bevel=.01)
        for s in (-1, 1):
            for x in (1.10, 1.56):
                a = u + s*x; arc_ = [(.12 + .70*(1 - cos(q)), 4.17 + .62*sin(q)) for q in np.linspace(0, pi/2, 8)]; side(a, .25, [(-.05, 4.15), (.12, 4.15)] + arc_ + [(.86, 4.84), (.86, z + .02), (-.05, z + .02)], w, t)
                for q in (-.075, 0, .075): tube([(a + q, w + p + .004, e) for p, e in arc_], .022, 6, 'HeroStone', t)
                flower(a - .06, 4.92, w + .865, .05, t); flower(a + .06, 4.92, w + .865, .05, t)
                box(a - .15, a + .15, w - .04, w + .22, 4.05, 4.17, tone=t); turned(a, w + .09, [(.02, 3.02), (.05, 3.05), (.05, 3.10), (.13, 3.17), (.15, 3.24), (.11, 3.28), (.15, 3.34), (.105, 3.40), (.10, 3.72)], 18, False, tone=t); c.capital(a, w + .09, 3.74, 4.06, .10, square=.155, nt=48, nz=12, tone=t) if False else c.capital(a, w + .09, 3.74, 4.06, .10, square=.155, nt=48, nz=12)
                strip_ = rect(a, .20, .97, 2.95); m.solid(strip_, w - .03, w + .055, tone=t, bevel=.01)
                for q in (-.05, 0, .05): boxes([(a + q, w + .055, 1.95)], (.022, .03, 1.7), tone=t*.93, bevel=.01)
                [flower(a, e, w + .06, .06, t) for e in (1.12, 1.95, 2.78)]
        # the opening with its stepped lobes
        for s in (-1, 1): cheek(u + s*.73, w, w + .08, -.5, .806, -s); box(*sorted((u + s*.727, u + s*.80)), w - .03, w + .094, .80, .965, tone=t, bevel=.006)      # the block the ledge of the foot ends at
        h = rect(u, 1.46, -.05, 4.06); around(h, [(0, -.62), (0, 0)], w, skip_foot=False, stone=9); L = [(.73, 3.34), (.71, 3.43), (.655, 3.475), (.59, 3.475), (.555, 3.52), (.52, 3.60), (.63, 3.76), (.43, 3.76), (.40, 3.80), (.36, 3.86), (.47, 4.03), (.47, 4.06)]
        for s in (-1, 1): c.plate([(u + s*a, b) for a, b in L] + [(u + s*.73, 4.06)], [], w - .20, w + .0, bevel=.008, tone=t, back=True)
        leaves(u, 1.46, 2.94, w - .42, True); moorish.pane([rect(u, 1.46, 2.90, 4.10)], w - .50, kind=CALM, dirt=.10); iron(u, 2.96, 1.40, 1.05, w - .44)
        box(u - .73, u + .73, w - .62, w + .10, DEEP + 3., .03, mat='HeroStep', tone=lin('c9c5bb')); box(u - .73, u + .73, w - .40, w - .10, -.5, .02, bevel=0.)
        for s in (-1, 1):
            a = u + s*1.33; b = a + 0; box(b - .035, b + .035, w, w + .05, 2.42, 2.80, mat='HeroPaint', tone=IRON); tube([(b, w + .03, 2.55), (b, w + .20, 2.50), (b, w + .22, 2.62)], .014, 6, tone=IRON); turned(b, w + .22, [(.03, 2.62), (.075, 2.86), (.085, 2.88), (.03, 2.97), (.01, 3.02)], 6, True, 'HeroPaint', tone=IRON*1.6)
            a = u + s*1.895; m.solid(rect(a, .30, 1.60, 2.06), w - .01, w + .03, 'HeroPaint', BRASS*dice.uniform(.9, 1.1), bevel=.006)

def signs():
    """The marble plate and the blue sign of the street at the corner, both without words."""
    with west.at():
        u = -.46; m.solid(rect(u, .56, 2.98, 3.32), -.01, .028, 'HeroPaint', lin('d9dadb'), bevel=.006)
        m.solid([(u - .29, 2.58), (u + .29, 2.58), (u + .29, 2.80), (u + .13, 2.81), (u + .07, 2.86), (u - .07, 2.86), (u - .13, 2.81), (u - .29, 2.80)], -.01, .022, 'HeroPaint', lin('1f3f7a'), bevel=.005); boxes([(u, .023, 2.72), (u, .023, 2.645)], ((.44, .004, .035)), 'HeroPaint', lin('d9dadb'), bevel=0.)

def leaves(u, w, h, d, rich):
    """Two dark carved door leaves."""
    box(u - w/2, u + w/2, d - .10, d - .05, 0. if rich else -.45, h, mat='HeroWood', tone=DOOR*.6, bevel=0.); z0 = .03 if rich else -.42
    k = dict(mat='HeroWood', bevel=.012); H = h - z0
    for s in (-1, 1):
        a, b = sorted((u + s*.02, u + s*(w/2 - .03))); t = DOOR*dice.uniform(.92, 1.1); q = (a + b)/2; hw = (b - a)/2; box(a, b, d - .06, d, z0, h - .12, tone=t, **k)
        for x in (a + .06, b - .06): box(x - .045, x + .045, d - .01, d + .05, z0 + .10, h - .14, tone=t*1.05, **k); [box(x - .06, x + .06, d - .01, d + .07, z0 + H*f - .05, z0 + H*f + .05, tone=t*1.1, **k) for f in (.06, .29, .36, .80, .92)]
        for f, g_ in ((.08, .27), (.38, .76), (.83, .90)):
            e = rect(q, 2*hw - .26, z0 + H*f, z0 + H*g_); around(e, [(-.05, .0), (-.03, .03), (0, .03), (.02, 0)], d, 'HeroWood', skip_foot=False, tone=t*1.15)
        c.relief(q - hw + .15, q + hw - .15, z0 + H*.10, z0 + H*.25, g.vine(q - hw + .15, q + hw - .15, z0 + H*.10, z0 + H*.25, 3), d, .03, .016, 'HeroWood', t*1.1)
        if rich: c.relief(q - hw + .15, q + hw - .15, z0 + H*.40, z0 + H*.74, g.vine(q - hw + .15, q + hw - .15, z0 + H*.40, z0 + H*.74, 7), d, .03, .016, 'HeroWood', t*1.1)
        box(a, b, d - .02, d + .08, z0 + H*.31, z0 + H*.335, tone=t*1.1, **k)
    box(u - .035, u + .035, d - .02, d + .09, z0, h - .10, tone=DOOR, **k); box(u - w/2, u + w/2, d - .06, d + .09, h - .13, h, tone=DOOR*1.05, **k); c.balls([(u + .10, d + .06, z0 + H*.40)], .025, 8, 'HeroPaint', BRASS)
def iron(u, z, w, h, d):
    """Scrolls of iron in the light over a door."""
    k = dict(mat='HeroPaint', tone=IRON*2.2)
    for s in (-1, 1):
        for x, q, r, a in ((.24, .28, .17, 200), (.50, .14, .13, 20), (.17, .62, .13, 160), (.42, .46, .13, 330), (.12, .84, .09, 120), (.31, .72, .07, 10), (.10, .10, .09, 90), (.60, .36, .07, 280)):
            if abs(x)*w/1.4 + r*.6 < w/2: p = c.curl((u + s*x*w/1.4, z + q*h/1.05), r*w/1.4, a if s > 0 else 180 - a, 1.25, 18, s); tube([(e, d, f) for e, f in p], .012, 5, **k)
    tube([(u, d, z), (u, d, z + h*.92)], .02, 6, **k)

# --- the second door ----------------------------------------------------------------------------------------------------------------------------------------------
def portal():
    """The horseshoe door on the south side, all of it carved, and the balcony beside it."""
    with south.at():
        u, d = DOOR2, .10; B, z0, top = 1.22, .29, 4.33; h = rect(u, 2*B, -.62, top); around(h, [(0, -.42), (0, 0)], d, skip_foot=False, stone=9, clean=.9); t = trim(1)[0]; f = d - .10; zc, ri = 3.06, .40
        for s in (-1, 1):                              # feet, frame, columns
            cheek(u + s*B, d - .03, d + .08, z0 - .02, .806, -s); box(*sorted((u + s*(B - .003), u + s*(B + .07))), d - .03, d + .094, .80, .965, tone=t, bevel=.006)
            a, b = sorted((u + s*.665, u + s*B)); box(a, b, d - .42, d + .085, DEEP, z0, tone=T[0]*(1.0, .93, .80), bevel=.012); e = u + s*(B - .035); c.rope([(e, d - .015, z0), (e, d - .015, top - .035)], .036, tone=t, caps=True)
            a, b = sorted((u + s*.67, u + s*.80)); box(a, b, d - .42, d - .20, z0, 2.32, tone=t); [box(u + s*.735 - .035, u + s*.735 + .035, d - .22, d - .18, .45 + .12*i, .53 + .12*i, tone=t*.95, bevel=.012) for i in range(15)]
            box(*sorted((u + s*.79, u + s*1.02)), d - .42, d - .24, z0, 2.42, tone=t*.9); box(*sorted((u + s*.985, u + s*(B - .004))), d - .42, d - .12, z0 - .01, top - .004, tone=t*.9); post(u + s*.875, d - .13, z0, 2.40, .074, cap=.36, base=.24, wide=1.55, tone=t); a, b = sorted((u + s*.68, u + s*.985)); box(a, b, d - .38, d - .02, 2.39, 2.46, tone=t); m.solid([(u + s*x, z) for x, z in ((.985, 2.45), (.80, 2.45), (.74, 2.52), (.66, 2.56), (.62, 2.66), (.56, 2.72), (.985, 2.72))], d - .38, d - .04, tone=t); carved(*sorted((u + s*.76, u + s*.97)), 2.48, 2.70, d - .04, 9, .025, .0135, tone=t); box(*sorted((u + s*.54, u + s*.985)), d - .38, d - .015, 2.715, 2.78, tone=t)
        c.rope([(u - B + .035, d - .015, top - .035), (u + B - .035, d - .015, top - .035)], .036, tone=t, caps=True)
        links(u, B - .075, B - .235, z0, top - .075, top - .235, d - .075, t)
        box(u - B + .008, u + B - .008, d - .41, d - .118, top - .236, top - .009, tone=t*.9); inner = B - .235; q = c.arc((u, zc), ri + .02, -42, 222, 34); outline = [(u + inner, 2.77), (q[0][0], 2.77)] + [tuple(p) for p in q] + [(q[-1][0], 2.77), (u - inner, 2.77), (u - inner, top - .235), (u + inner, top - .235)]; c.plate(outline, [], d - .38, f - .03, tone=t)
        wide = .93; A = dict(a0=-18., a1=198., n=44, tone=t); f -= .03
        ring(u, zc, .70, [(0, -.004), (0, .05), (.02, .065), (.20, .065), (.215, .05), (.215, -.004)], f, **A); ring(u, zc, .60, [(0, -.004), (.0, .035), (.03, .05), (.06, .035), (.07, .02), (.09, .02), (.10, -.004)], f, **A)
        for i in range(31): w = radians(-14 + 208*i/30); r = .80; x, z = u + r*cos(w), zc + r*sin(w); p = np.array([[-.075, -.017], [.055, -.017], [.075, 0], [.055, .017], [-.075, .017]]); R = np.array([[cos(w), sin(w)], [-sin(w), cos(w)]]); m.solid([tuple(v) for v in p@R + [x, z]], f + .055, f + .092, tone=t, bevel=.006)
        for i in range(17): w = radians(-28 + 236*i/16); r = .50; x, z = u + r*cos(w), zc + r*sin(w); c.balls([(x, f, z)], .040, 8, tone=t); c.balls([(u + (r + q_)*cos(w + e), f, zc + (r + q_)*sin(w + e)) for q_, e in ((.055, .07), (.055, -.07), (-.045, 0))], .022, 6, tone=t)
        ring(u, zc, ri + .02, [(0, -.004), (0, .02), (.03, .02), (.035, -.004)], f, -38, 218, 34, tone=t)
        carved(u - inner + .01, u + inner - .01, zc - .1, top - .25, f, 77, .045, .0145, size=.24, tone=t, cut=lambda X: np.hypot(X[..., 0] - u, X[..., 1] - zc) > .94); [flower(u + s*(inner - .19), top - .43, f + .03, .10, t) for s in (-1, 1)]
        box(u - .67, u + .67, d - .42, d - .10, 2.30, 2.785, tone=t, bevel=0.); carved(u - .55, u + .55, 2.44, 2.71, d - .10, 12, .035, .0135, tone=t); flower(u, 2.575, d - .08, .13, t); boxes([(u - .60 + .12*i, d - .10, 2.35) for i in range(11)], (.08, .03, .05), tone=t*.95, bevel=.01)
        leaves(u, 1.34, 2.30, d - .32, False); glass = keep([tuple(p) for p in c.arc((u, zc), ri + .06, -42, 222, 30)]); moorish.pane([glass], d - .34, kind=CALM, dirt=.16); iron(u, 2.80, .78, .62, d - .30); box(u - .665, u + .665, d - .44, d + .06, DEEP, -.42, mat='HeroStep', tone=lin('b9b3a6'))
        around(rect(u, 2*B, z0, top), [(0, 0), (0, .0), (.012, .012), (.03, 0)], d, tone=t); balcony()
def keep(p): return p
def links(u, x1, x0, z0, z1, z2, d, t):
    """A band of carved links: up one side, across and down the other."""
    for s in (-1, 1): sheet([(u + s*x0, z0), (u + s*(x1 + .04), z0), (u + s*(x1 + .04), z1 + .04), (u + s*x0, z1 + .04)], [], d, tone=t*.85)
    sheet([(u - x0, z2), (u + x0, z2), (u + x0, z1 + .04), (u - x0, z1 + .04)], [], d, tone=t*.85); mid = (x0 + x1)/2; w = (x1 - x0)/2 - .012
    def H(P):
        a = np.where(P[..., 1] < z2, P[..., 1], P[..., 0] - u + 50); b = np.where(P[..., 1] < z2, np.abs(P[..., 0] - u) - mid, P[..., 1] - (z1 + z2)/2); k = (a/.13) % 1; e = np.abs(b) - w*np.clip(1.5 - 3*np.abs(k - .5), .28, .85); return np.clip(1 - (np.abs(e)/.016)**2, 0, 1)
    for s in (-1, 1): c.relief(*sorted((u + s*x0, u + s*x1)), z0 + .02, z2, H, d, .025, .0125, tone=t, dark=.65)
    c.relief(u - x1, u + x1, z2, z1, H, d, .025, .0125, tone=t, dark=.65)

def balcony():
    a, b, o, z = 5.62, 8.45, MAIN + 1.18, 5.62; wood = PLANK
    for i in range(9): w = (o - MAIN)/9; box(a, b, MAIN + i*w + .002, MAIN + (i + 1)*w - .002, z, z + .035, mat='HeroWood', tone=wood*dice.uniform(.85, 1.12), bevel=0.)
    box(a + .005, b - .005, MAIN - .05, o - .005, z + .03, z + .17, mat='HeroWood', tone=wood*.7, bevel=0.); box(a - .02, b + .02, o - .004, o + .03, z - .02, z + .20, mat='HeroWood', tone=wood*.95, bevel=.006)
    for x in (a, b): box(x - .02, x + .02, MAIN - .05, o, z - .02, z + .20, mat='HeroWood', tone=wood*.95, bevel=.006)
    z += .20; h = .95; k = dict(mat='HeroPaint', tone=IRON)
    def panel(P, L):
        n = max(2, round(L/.38)); w = L/n
        for q in (.06, .16, h - .12, h): tube([P(0, q), P(L, q)], .014 if q < h else .022, 6, **k)
        for i in range(n + 1): tube([P(i*w, 0), P(i*w, h)], .011, 5, **k)
        for i in range(n):
            for s in (-1, 1):
                for zc, r, e in ((.35, .125, 1), (.64, .115, -1)): p = c.curl(((i + .5)*w + s*.095, zc), r, 90 if s > 0 else 90, 1.3, 16, s*e); tube([P(x, y) for x, y in p], .009, 5, **k)
    panel(lambda x, y: (a + x, o - .02, z + y), b - a)
    for x0 in (a, b): panel(lambda x, y: (x0, MAIN + x, z + y), o - .02 - MAIN)

# --- roofs and the plain side ---------------------------------------------------------------------------------------------------------------------------------------
def roof(X, z, thick):
    """A closed flat slab with felt on it; X in the axes of the whole house (x, -y)."""
    with m.at(0, 0):
        level(X, z, 'HeroRoof', lin('6f706c'), tile=1.5); level(X, z - thick, 'HeroRoof', lin('4a4a48'), up=False); p = c.closed(X)
        for a, b in zip(p, np.roll(p, -1, 0)):
            t = b - a; n = np.array([-t[1], t[0]])/np.linalg.norm(t); n = n if n@(a - p.mean(0)) > 0 else -n; m.put('HeroRoof', [(*a, z - thick), (*b, z - thick), (*b, z), (*a, z)], [(*n, 0)]*4, [(0, 1, 2), (0, 2, 3)], [(0, 0), (1, 0), (1, .2), (0, .2)], lin('5a5a57'))
def tiled(p, h, tone):
    """A low roof with four slopes over the corners p, its ridge h higher."""
    p = [np.array(q, float) for q in p]; e = .5*min(np.linalg.norm((p[1] - p[0])[:2]), np.linalg.norm((p[2] - p[1])[:2])); a, b = (p[0] + p[3])/2, (p[1] + p[2])/2; t = (b - a)/np.linalg.norm(b - a); r0, r1 = a + t*e + [0, 0, h], b - t*e + [0, 0, h]; mid = sum(p)/4 - [0, 0, 1.]
    for q in ((p[0], p[1], r1, r0), (p[1], p[2], r1), (p[2], p[3], r0, r1), (p[3], p[0], r0)):
        V = np.array(q); n = np.cross(V[1] - V[0], V[2] - V[0]); n /= np.linalg.norm(n); n = n if n@(V.mean(0) - mid) > 0 else -n; m.put('HeroRoof', V, np.tile(n, (len(V), 1)), [[0, i, i + 1] for i in range(1, len(V) - 1)], V[:, :2]/1.5, tone)
        L = np.linalg.norm(V[1] - V[0]); k = int(L/.21); s = (V[1] - V[0])/L; up_ = (r0 if len(q) == 3 and 0 else V[-1]) - V[0]; up_ = up_ - s*(up_@s); H = np.linalg.norm(up_)
        for i in range(k):
            x = (i + .5)*L/k; f = min(1, x/max(e, .1), (L - x)/max(e, .1)); g0 = V[0] + s*x + n*.012; tube([tuple(g0*[1, 1, 1] - up_*.02), tuple(g0 + up_*f*.99)], .042, 6, 'HeroPaint', tone*dice.uniform(.8, 1.15))
    with m.at(0, 0): V = np.array(p)[::-1]; m.put('HeroRoof', V, [(0, 0, -1.)]*4, [(0, 1, 2), (0, 2, 3)], V[:, :2]/1.5, tone*.5)
def roofs():
    X = loop(up(oriel=False), -.10); roof(X, CROWN - .02, .25); roof(loop({**TOPS, west: [(-LONG, BAY - LONG, MAIN)] + [q for q in TOPS[west] if q[0] > .5 - LONG + 2.8 and q[1] < -2.9] + [(-BAY, 0, MAIN)], south: [(0, SLAB, MAIN), (SLAB, WIDE, 0.)], north: [(-NL, 0, MAIN)]}, .08), CROWN - .035, .15)
    with west.at(): p = [west.w(a, d) for a, d in ((OR - OW - .44, OUT + .44), (OR + OW + .44, OUT + .44), (OR + OW + .44, -1.9), (OR - OW - .44, -1.9))]
    with m.at(0, 0): tiled([(*q, CROWN + .035) for q in p], .62, TILE)
    with m.at(0, 0):
        for u, d, a in ((-9.4, -1.4, .30), (-16.9, -1.7, .34), (-6.1, -6.4, .4), (-14.5, -7.1, .4)): x, y = west.w(u, d); box(x - a, x + a, y - .3, y + .3, CROWN - .1, CROWN + .75, tone=lin('a98d6c')); box(x - a - .05, x + a + .05, y - .35, y + .35, CROWN + .74, CROWN + .82, tone=lin('8d8778'))

def hull():
    def prism(P_, z0, z1): m.hull_prism([(x, -y) for x, y in P_], z0, z1)
    c_ = lambda F, a, b, d0, d1: [F.w(a, d1), F.w(b, d1), F.w(b, d0), F.w(a, d0)]
    prism([west.w(meet(north, .0, west, .0)[1], 0), west.w(0, 0), south.w(WIDE, 0), north.w(-NL, 0)], DEEP, 5.4); prism([west.w(meet(north, MAIN, west, MAIN)[1], .0), west.w(0, .0), south.w(WIDE, .0), north.w(-NL, 0)], 5.3, CROWN)
    for q in tower(.0): prism(q, 5.2, TTOP + .3)
    prism(c_(west, OR - OW, OR + OW, -1., OUT), 5.02, CROWN + .3); prism(c_(south, 5.60, 8.47, -.8, MAIN + 1.21), 5.6, 6.75)
PARTS = dict(low=lower, ledge=ledge, high=upper, towers=towers, corbels=corbels, entry=entry, signs=signs, portal=portal, roofs=roofs)
