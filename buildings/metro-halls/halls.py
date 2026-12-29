"""The halls of the metro that stand in the street: the sand-coloured wedge of 28 May, the pavilion of Xetai with its brass lattices, the low front of Nizami, and a small porch for the second way out of 28 May, whose doors are in the ground floor of a house.
Every model: x along its front, to the right as one looks at it, y to the back, z up; zero is the middle of its front, on the ground before its main door. Outlines are those of OpenStreetMap, heights are read from photos, see README.md.
GATES: where the doors are (x, y, z, turn of the wall: 0 front, 90 right side). The game puts its ways in there."""
import numpy as np
from math import pi, cos, sin
import mason, bodies as b, stately as t
from fonttext import write
from faced import Side, lin

dice = np.random.default_rng(28)
SAND, SEAM, SOFFIT = lin('cdaa7c')*.86, (.035, .028, .02), lin('cbb08a')*.80
WHITE, DARK, STEEL, BLACK = np.array([.70, .70, .68]), (.045, .04, .036), (.55, .56, .57), (.02, .02, .022)
GREEN, WARM = (.022, .045, .040), (.085, .060, .030)
TRAV, BRASS, PALE, GRANITE = lin('d8c9ae')*.88, lin('8a6a38')*.62, lin('d2cdc2')*.86, lin('5f5a55')*.7
LIGHT = (1., .95, .86)
GATES = {'MayMetro': [(-22.9, 0., -.42, 0), (17., 0., 0., 0)], 'XetaiMetro': [(.54, 0., 0., 0), (15.26, 21.09, -.64, 90)], 'NizamiMetro': [(8.13, 0., 0., 0)], 'MayPorch': [(0., -.35, 0., 0)]}


# ---- small parts
def face(P, mat, tone):
    """Flat faces of four corners (n, 4, 3), against the clock as one sees them."""
    P = np.asarray(P, float).reshape(-1, 4, 3); n = np.cross(P[:, 2] - P[:, 0], P[:, 3] - P[:, 1]); n /= np.linalg.norm(n, axis=1)[:, None]; tone = np.asarray(tone, float); b.quads(P, n, mat, tone)


def on(q, u, v):
    """The point at (u, v), 0 to 1, of the four corners q: lower left, lower right, upper right, upper left."""
    q = np.asarray(q, float); u, v = np.asarray(u, float)[..., None], np.asarray(v, float)[..., None]; return q[0]*(1 - u)*(1 - v) + q[1]*u*(1 - v) + q[2]*u*v + q[3]*(1 - u)*v


def clad(q, rows, long, mat, tone, gap=.05, seam=.012, deep=.05, even=.018):
    """Panels in rows on a leaning side, dark seams between them. The rows fan out with the side."""
    q = np.asarray(q, float); wide = np.linalg.norm(q[1] - q[0]); n = max(1, round(wide/long)); high = max(np.linalg.norm(q[3] - q[0]), np.linalg.norm(q[2] - q[1])); m = np.cross(q[2] - q[0], q[3] - q[1]); m /= np.linalg.norm(m)
    for j in range(rows):
        i = np.arange(n); a, c = i/n + seam/wide, (i + 1)/n - seam/wide; lo, hi = np.full(n, j/rows + gap/2/high), np.full(n, (j + 1)/rows - gap/2/high)
        A = np.stack([on(q, i/n, np.full(n, j/rows)), on(q, (i + 1)/n, np.full(n, j/rows)), on(q, (i + 1)/n, np.full(n, (j + 1)/rows)), on(q, i/n, np.full(n, (j + 1)/rows))], 1); face(A - m*deep, 'HeroPaint', SEAM)          # panel by panel, for the side is not flat
        P = np.stack([on(q, a, lo), on(q, c, lo), on(q, c, hi), on(q, a, hi)], 1); face(P, mat, np.asarray(tone)*(1 + dice.normal(0, even, n))[:, None])


def doors(s, m, z, wide, high, tone, n=4, back=-.45, out=0., picture=(0., .5), head=None):
    """n doors of glass in a frame with a lit hall behind them, a pull on every leaf; over them a pane up to `head`."""
    top = head or high; a, c = m - wide/2, m + wide/2; f = .09
    u, w = picture; s.sheet(a, c, z, top, back, 'Hall', (1., 1., 1.), [(u, 0.), (w, 0.), (w, 1.), (u, 1.)])
    x = np.linspace(a, c, n + 1); s.box(x - f/2, x + f/2, out - .12, out, z, top, 'HeroPaint', tone); s.box(a, c, out - .119, out - .001, [z + high - f, top - f], [z + high, top], 'HeroPaint', tone); s.box(x[:-1] + f/2, x[1:] - f/2, out - .09, out - .03, z + .01, z + .16, 'HeroPaint', tone)
    p = np.where(np.arange(n) % 2 == 0, x[1:] - .17, x[:-1] + .13); s.box(p, p + .04, out - .02, out + .05, z + .85, z + 1.45, 'HeroMetal', STEEL)
    s.box([a - .02, c - .02], [a + .02, c + .02], back, out - .12, z, top, 'HeroPaint', DARK)


def lattice(s, u0, u1, z0, z1, o, nu, nz, tone):
    """Brass lattice: squares, each with a star of two crosses and a diamond."""
    U, Z = np.linspace(u0, u1, nu + 1), np.linspace(z0, z1, nz + 1); w, h = (u1 - u0)/nu, (z1 - z0)/nz; T = np.asarray(tone)
    s.box(U - .045, U + .045, o - .10, o + .02, z0, z1, 'HeroMetal', T); s.box(u0, u1, o - .095, o + .015, Z - .045, Z + .045, 'HeroMetal', T)
    P, Q = [], []; line = lambda a, c, d: (P.append((*s.at(a[0], o - d), a[1])), Q.append((*s.at(c[0], o - d), c[1])))
    for i in range(nu):
        for j in range(nz):
            x, z = (U[i] + U[i + 1])/2, (Z[j] + Z[j + 1])/2; r = .30
            line((U[i], Z[j]), (U[i + 1], Z[j + 1]), .035); line((U[i], Z[j + 1]), (U[i + 1], Z[j]), .042); D = [(x - w/2, z), (x, z - h/2), (x + w/2, z), (x, z + h/2)]; R = [(x - r, z - r), (x + r, z - r), (x + r, z + r), (x - r, z + r)]
            for k in range(4): line(D[k], D[(k + 1) % 4], .028); line(R[k], R[(k + 1) % 4], .020)
    b.bars(np.array(P), np.array(Q), .045, .045, 'HeroMetal', T*.92)


def slats(P, Q, wide, high, tones):
    """Slats of wood from P to Q (n, 3)."""
    k = dice.integers(0, len(tones), len(P)); T = np.array(tones)[k]*(1 + dice.normal(0, .06, len(P)))[:, None]
    for j in range(len(tones)): i = k == j; i.any() and b.bars(np.asarray(P)[i], np.asarray(Q)[i], wide, high, 'HeroPaint', T[i].mean(0))


def lamp(P, r=.16):
    """Round lamps in a ceiling, looking down."""
    a = np.arange(12)*2*pi/12
    for x, y, z in P: b.prism(np.stack([x + r*np.cos(a), y + r*np.sin(a)], 1), z - .03, z + .02, 'Lamp', LIGHT, below=True)


# ---- 28 May: way 299627012, opened again in 2008 with this hall
MW, MB = 29.85, 36.7
LOW = np.array([(-MW - 2., -3.4, 4.9), (MW + 1., -2.4, 4.9), (MW + 1.6, MB + 4.6, 4.9), (-MW - 2., MB + 1.4, 4.9)]); HIGH = np.array([(-MW - 10.5, -8., 15.2), (MW + 2.6, -3.8, 8.8), (MW + 3., MB + 6., 8.2), (-MW - 5.5, MB + 3., 10.4)])
def may():
    for i in range(4): k = (i + 1) % 4; clad([LOW[i], LOW[k], HIGH[k], HIGH[i]], 6, 5.2, 'HeroPaint', SAND, gap=.13)          # the leaning band: five dark lines that fan out to the high tip
    k = np.linspace(0., 1., 19); v = k[:-1], k[1:]; o = np.zeros(18); face(np.stack([on(HIGH, o, v[0]), on(HIGH, o + 1, v[0]), on(HIGH, o + 1, v[1]), on(HIGH, o, v[1])], 1) + (0, 0, -.05), 'HeroRoof', SAND*.85); k = k[1:-1]; b.bars(on(HIGH, np.full(17, .01), k), on(HIGH, np.full(17, .99), k), .07, .10, 'HeroRoof', SAND*.8)
    for i in range(4): b.bars(HIGH[i:i + 1] + (0, 0, .075), HIGH[(i + 1) % 4][None] + (0, 0, .09), .37, .24, 'HeroPaint', PALE)
    face([LOW[::-1] + (0, 0, .06)], 'HeroPaint', SEAM); nu, nv = 24, 15; u, v = np.meshgrid(np.arange(nu)/nu, np.arange(nv)/nv, indexing='ij'); u, v = u.ravel(), v.ravel(); e, g = .0006, .0009
    face(np.stack([on(LOW, u + e, v + g), on(LOW, u + e, v + 1/nv - g), on(LOW, u + 1/nu - e, v + 1/nv - g), on(LOW, u + 1/nu - e, v + g)], 1), 'HeroPaint', SOFFIT)
    lamp([on(LOW, (i + .5)/nu, .055) for i in range(1, nu, 2)] + [on(LOW, .02, (j + .5)/nv) for j in range(2, nv, 3)])
    # The pillar under the tip, wide above and narrow at its foot.
    P = [(-MW - .4, -1.3), (-MW + 3.4, -1.2), (-MW + 3.4, .3), (-MW - .4, .4)]; Q = [(-MW - 2., -3.4), (-MW + 5.2, -3.27), (-MW + 5.2, .3), (-MW - 2., .4)]; F, C = np.array([(*p, -1.3) for p in P]), np.array([(*q, 4.92) for q in Q])
    for i in range(4): k = (i + 1) % 4; clad([F[i], F[k], C[k], C[i]], 4, 3.1, 'HeroPaint', SAND*1.02, gap=.05)
    # Glass all round, far under the roof, with white doors.
    ring = [(-MW, .30), (MW, .30), (MW, MB), (-MW, MB)]; gates = GATES['MayMetro']
    for i in range(4):
        s = Side(ring[i], ring[(i + 1) % 4]); L = s.L; at = [(x + MW, z) for x, _, z, _ in gates] if i == 0 else []; half = lambda m: 2.3 if m < MW else 2.7; cut = [(m - half(m) - .05, m + half(m) + .05) for m, _ in at]; edge = sorted([0.] + [e for c in cut for e in c] + [L])
        if i == 2: clad([(*s.at(0, 0), -1.3), (*s.at(L, 0), -1.3), (*s.at(L, 0), 4.95), (*s.at(0, 0), 4.95)], 4, 3., 'HeroPaint', SAND*.9); continue
        for a, c in zip(edge[::2], edge[1::2]):
            n = max(1, round((c - a)/2.4)); x = np.linspace(a, c, n + 1); s.box(a, c, -.12, -.10, .10, 4.2, 'Glass', GREEN); s.box(a, c, -.20, .10, -1.3, .12, 'HeroStep', GRANITE); s.box(x - .035, x + .035, -.10, .0, .12, 4.2, 'HeroMetal', DARK); s.box(a, c, -.10, -.01, [2.62, 4.13], [2.69, 4.2], 'HeroMetal', DARK)
            for k in range(n): s.box(x[k] + .05, x[k + 1] - .05, -.101, -.095, .12, 4.2, 'Glass', np.array(GREEN)*(1 + dice.normal(0, .12)))
        s.box(0, L, -.14, .02, 4.2, 4.95, 'HeroPaint', DARK)
        for m, z in at: h = half(m); doors(s, m, z, 2*h, 2.6, WHITE, head=4.2, picture=(0., .5) if m > MW else (.5, 1.)); s.box([m - h - .16, m + h], [m - h, m + h + .16], -.45, .05, z - 1., 4.2, 'HeroPaint', WHITE); s.box(m - h - .16, m + h + .16, -.45, .9, z - .6, z + .012, 'HeroStep', GRANITE); write('28 MAY', (*s.at(m + (.4 if m < MW else 0.), .02), 4.33), (*s.d, 0.), .46, LIGHT, 'Lamp', .04, most=4.)


# ---- Xetai: way 331258188, the pavilion of the new station house
XW, XB = 15.26, 31.03
under = lambda x, y: 9.55 - .062*np.asarray(y, float) + .045*np.asarray(x, float)          # the whole roof is one leaning plate
WOOD = [lin(c)*.8 for c in ('5a3420', '6e4229', '7d4e30', '4c2b1b')]
def slabs(s, L, holes, top, ends=0.):
    """Slabs of travertine with fine joints, up into the leaning roof. holes: (u0, u1, z0, z1)."""
    edge = sorted({0., L, *[e for h in holes for e in h[:2]]}); U = np.concatenate([np.linspace(a, c, max(1, round((c - a)/1.25)) + 1)[:-1] for a, c in zip(edge[:-1], edge[1:])] + [[L]]); Z = np.arange(-2, 21)*.6
    for a, c in zip(U[:-1], U[1:]):
        m = (a + c)/2; end = top(m) + .5; lo, hi = [], []
        for z in Z:
            if z > end: break
            if any(h[0] - .01 < m < h[1] + .01 and h[2] - .01 <= z + .3 <= h[3] + .01 for h in holes): continue
            lo.append(z + .003); hi.append(min(z + .6, end) - .003)
        a, c = max(a, ends), min(c, L - ends)          # at the corners two sides run on, the other two stop behind them
        s.box(a + .003, c - .003, -.30, 0., lo, hi, 'Marble', TRAV*(1 + dice.normal(0, .025)))
        s.box(a, c, -.29, -.012, lo, [z + .6 for z in lo], 'HeroPaint', TRAV*.45)


def xetai():
    ring = [(-XW, 0.), (XW, 0.), (XW, XB), (-XW, XB)]; w = 3.125
    for i in range(4):
        s = Side(ring[i], ring[(i + 1) % 4]); L = s.L; g = GATES['XetaiMetro'][i] if i < 2 else None; mid = (g[0] + XW if i == 0 else g[1]) if g else None; z0 = g[2] if g else 0.; top = lambda u: float(under(*s.at(u, 0.)))
        C = ([mid - 7.9, mid, mid + 7.9] if i == 0 else [mid - 15.8, mid - 7.9, mid]) if g else []; H = [(c - w, c + w, .6 if c != mid else -1.2, 7.2) for c in C]; slabs(s, L, H, top, .30*(i % 2))
        for c, h in zip(C, H):
            low = .6 if c != mid else z0 + 3.2; s.box(h[0], h[1], -.52, -.50, z0 if c == mid else .6, 7.2, 'Glass', WARM); lattice(s, h[0], h[1], low, 7.2, -.06, 5, max(3, round((7.2 - low)/1.25)), BRASS); s.box([h[0] - .001, h[1] - .06], [h[0] + .06, h[1] + .001], -.5, .03, max(low - 3.2, -1.2) if c == mid else low, 7.2, 'HeroMetal', BRASS); s.box(h[0], h[1], -.5, .03, [7.14, low - .06], [7.2, low + .02], 'HeroMetal', BRASS)
            if c != mid: continue
            doors(s, c, z0, 5., 2.55, DARK, back=-.49, out=.02, picture=(0., .5) if i else (.5, 1.), head=2.9 + z0); s.box([h[0], c + 2.5], [c - 2.5, h[1]], -.3, 0., -1.2, low, 'Marble', TRAV*.96); s.box(h[0], h[1], -.5, .16, z0 + 2.9, low, 'HeroPaint', DARK); write('XƏTAİ', (*s.at(c, .16), z0 + 3.05), (*s.d, 0.), .24, (1., .12, .08), 'Lamp', .02, most=4.); s.box(c - 2.6, c + 2.6, -.49, .7, z0 - .5, z0 + .012, 'HeroStep', GRANITE)
        if g: write('XƏTAİ STANSİYASI', (*s.at(L - 1.9 if i else L - 2., .0), 3.4), (*s.d, 0.), .26, BRASS, 'HeroMetal', .03, most=3.2)
    x0, x1, y0, y1 = -XW - 1., XW + 3.8, -4.8, XB + 1.; at = lambda x, y, h=0.: np.stack(np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float), under(x, y) + h), -1); T = 1.65
    q = at(np.array([x0, x1, x1, x0]), np.array([y0, y0, y1, y1])); face([(q + (0, 0, .10))[::-1]], 'HeroPaint', SEAM); face([q + (0, 0, T)], 'HeroRoof', PALE*.9)
    n = int((x1 - x0)/.215); x = x0 + .1 + np.arange(n)*.215; slats(at(x, y0 + .05, .045), at(x, .25, .045), .165, .09, WOOD); n = int((y1 - .3)/.215); y = .42 + np.arange(n)*.215; slats(at(XW - .25, y, .045), at(x1 - .05, y, .045), .165, .09, WOOD)
    for k in range(4):          # upright slats round the edge
        a, c = q[k], q[(k + 1) % 4]; n = int(np.linalg.norm(c - a)/.215); f = ((np.arange(n) + .5)/n)[:, None]; p = a*(1 - f) + c*f; slats(p, p + (0, 0, T), .165, .10, WOOD); d = (c - a)/np.linalg.norm(c - a); o = np.array([d[1], -d[0], 0.]); m = (0, 0, T/2 + .01); b.bars((a - o*.05 + m)[None], (c - o*.05 + m)[None], .05, T - .02, 'HeroPaint', SEAM); b.bars((a + (0, 0, T))[None], (c + (0, 0, T))[None], .3, .1, 'HeroMetal', DARK); b.bars(a[None] - (0, 0, .02), (a + (0, 0, T))[None], .24, .24, 'HeroPaint', WOOD[0])
    r = np.random.default_rng(5)
    for k in range(20): x = r.uniform(x0 + 1, x1 - 1.); y = r.uniform(y0 + .4, -2.6); b.bars(at([x], [y], -.012), at([x], [y + r.uniform(1.2, 2.2)], -.012), .05, .03, 'Lamp', LIGHT)
    for k in range(14): y = r.uniform(1., y1 - 1.); x = r.uniform(XW + .3, XW + 1.4); b.bars(at([x], [y], -.012), at([x + r.uniform(1.2, 2.)], [y], -.012), .05, .03, 'Lamp', LIGHT)


# ---- Nizami: the front part of way 379529492
NW, NB = 11.01, 14.
def nizami():
    s = Side((-NW, 0.), (NW, 0.)); L = s.L; C = np.array([-8.1, -2.7, 2.7, 8.13]) + NW; w = 1.85; edge = [0.] + [e for c in C for e in (c - w, c + w)] + [L]
    for a, c in zip(edge[::2], edge[1::2]):
        if c - a > 1.4 and a > 0 and c < L: lattice(s, a + .06, c - .06, .5, 5.6, .06, max(2, round((c - a)/.62)), 8, PALE*.95); s.box(a, c, -.4, -.12, -.8, 5.9, 'HeroStone', PALE*.55); s.box(a, c, -.4, .10, -.8, .5, 'HeroStep', GRANITE)
        else: s.box(a, c, -.4, .05, -.8, 5.9, 'HeroStone', PALE)
    for i, c in enumerate(C): doors(s, c, 0., 2*w, 2.5, WHITE, n=4, back=-.38, picture=((0., .5), (.5, 1.))[i % 2], head=5.6); s.box(c - w, c + w, -.12, -.02, [3.9], [3.97], 'HeroPaint', WHITE); s.box(c - w, c + w, -.4, .05, 5.6, 5.9, 'HeroStone', PALE)
    b.box([-NW, NW - .3], [-NW + .3, NW], .4, NB - .3, -.8, 5.9, 'HeroStone', PALE*.95); b.box(-NW, NW, NB - .3, NB, -.8, 5.9, 'HeroStone', PALE*.95)
    # The flat roof, far out over the pavement: a white ribbed band with the name, two dark square columns.
    x0, x1, y0, y1 = -NW - .3, NW + .3, -5.2, NB; b.box(x0 + .1, x1 - .1, y0 + .1, y1 - .02, 5.9, 7.35, 'HeroPaint', WHITE*.7); b.box(x0, x1, y0, y1, 7.35, 7.5, 'HeroPaint', WHITE*.9); b.box(x0 + .02, x1 - .02, y0 + .02, y1 - .01, 5.82, 5.98, 'HeroPaint', WHITE*.9); b.box(x0 + .4, x1 - .4, y0 + .4, y1 - .3, 7.45, 7.52, 'HeroRoof', PALE*.6)
    n = int((x1 - x0)/.17); x = x0 + .13 + np.arange(n)*.17; b.box(x, x + .11, y0 + .04, y0 + .12, 5.98, 7.35, 'HeroMetal', WHITE); m = int((NB - y0)/.17) - 1; y = y0 + .15 + np.arange(m)*.17; b.box(x0 + .04, x0 + .12, y, y + .11, 5.98, 7.35, 'HeroMetal', WHITE); b.box(x1 - .12, x1 - .04, y, y + .11, 5.98, 7.35, 'HeroMetal', WHITE)
    f = Side((x0, y0 + .04), (x1, y0 + .04)); write('BAKI METROPOLİTENİ', (*f.at(f.L*.27, 0.), 6.42), (*f.d, 0.), .56, BLACK, 'HeroPaint', .06, most=9.4); write('NİZAMİ STANSİYASI', (*f.at(f.L*.74, 0.), 6.42), (*f.d, 0.), .56, BLACK, 'HeroPaint', .06, most=9.4)
    b.box([-5.75, 5.05], [-5.05, 5.75], -4.6, -3.9, 0., 5.83, 'HeroStep', GRANITE); b.box(x0 + .1, x1 - .1, y0 + .1, .05, -.8, .012, 'HeroStep', GRANITE*1.7); lamp([(x, y, 5.82) for x in np.linspace(-9., 9., 7) for y in (-4., -1.7)], .13)
    b.box(-6.5, .5, 7., 12., 7.5, 9.6, 'HeroStone', PALE*.9); lattice(Side((-6.3, 6.99), (.3, 6.99)), 0., 6.6, 7.7, 9.4, .06, 10, 3, PALE)


# ---- the second way out of 28 May, in the ground floor of way 384858670
def porch():
    s = Side((-3.4, 0.), (3.4, 0.)); m = 3.4; o = 1.5
    s.box([0., 6.15], [.65, 6.8], 0., o, -.9, 4.3, 'Marble', TRAV); s.box(.6, 6.2, .01, o - .006, 3.3, 4.29, 'Marble', TRAV*.98); s.box(-.12, 6.92, -.0, o + .15, 4.3, 4.46, 'HeroPaint', DARK); s.box([-.02, 6.12], [.68, 6.82], .017, o + .02, -.88, .35, 'HeroStep', GRANITE)
    doors(s, m, 0., 5.5, 2.5, WHITE, back=.02, out=.35, head=3.3); s.box(.6, 6.2, .013, o - .01, -.89, .012, 'HeroStep', GRANITE*1.6); write('28 MAY', (*s.at(m, o), 3.62), (*s.d, 0.), .46, LIGHT, 'Lamp', .04, most=5.); lamp([(x, -1., 3.3) for x in (-1.8, 0., 1.8)], .12)


MODELS = {'MayMetro': may, 'XetaiMetro': xetai, 'NizamiMetro': nizami, 'MayPorch': porch}


def hull(name):
    """What cars and people bump into."""
    if name == 'MayMetro':
        mason.hull_box(-MW, MW, .32, MB, -1.3, 4.9); mason.hull_prism([(-MW - .4, -1.3), (-MW + 3.4, -1.2), (-MW + 3.4, .3), (-MW - .4, .4)], -1.3, 2.4); mason.hull_prism([(-MW - 2., -3.4), (-MW + 5.2, -3.27), (-MW + 5.2, .3), (-MW - 2., .4)], 2.4, 4.9); mason.hull_prism([tuple(p[:2]) for p in LOW*.8 + HIGH*.2], 4.9, 7.6); mason.hull_prism([tuple(p[:2]) for p in HIGH], 7.6, HIGH[:, 2])
    elif name == 'XetaiMetro': mason.hull_box(-XW, XW, 0., XB, -1.2, 9.); mason.hull_box(-XW - 1., XW + 3.8, -4.8, XB + 1., 9., 11.2)
    elif name == 'NizamiMetro': mason.hull_box(-NW, NW, 0., NB, -.8, 5.9); mason.hull_box(-NW - .3, NW + .3, -5.2, NB, 5.85, 7.5); mason.hull_box(-5.75, -5.05, -4.6, -3.9, 0., 5.9); mason.hull_box(5.05, 5.75, -4.6, -3.9, 0., 5.9); mason.hull_box(-6.5, .5, 7., 12., 7.5, 9.6)
    else: mason.hull_box(-3.4, -2.75, -1.5, 0., -.9, 4.4); mason.hull_box(2.75, 3.4, -1.5, 0., -.9, 4.4); mason.hull_box(-2.75, 2.75, -.36, 0., -.9, 4.4); mason.hull_box(-2.75, 2.75, -1.5, -.36, 3.3, 4.4)
