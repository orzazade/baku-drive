"""Shopping centre with three round towers on Khatai avenue (Luxen Plaza): podium of black polished stone with white lines and red plates, white blocks and round towers of white panels with square dark windows and strips of dark glass.
x to the right of the front (south-west along the avenue), y to the back, z up from the pavement; zero is the middle of the first tower."""
import numpy as np
from math import pi, sin, cos, tau
import mason, bodies as b, stately as t
from faced import Side, lin

FOOT, POD, FL = -3.6, 15.0, 3.3
SHELF, MIDTOP, TOP = 19.0, 30.0, 52.0                     # underside of the round part, roof of the square blocks, roof of the towers
R = 13.9
TOWERS = [((0., 0.), (-21.3, 22.7, -10.9, 13.0)), ((52.5, 8.5), (38.8, 66.2, -12.1, 28.6)), ((-9., 37.), (-29.7, 11.3, 23.3, 51.0))]          # middle of the round part, its square block
LOW = [(-34.9, 14.6, 22.94, 54.4), (25.2, 38.79, -2., 47.), (38.78, 66.4, 28.61, 47.2)]          # low halls behind, 6 m
BLACK, LINE, PLATE, PALE, WHITE = np.array([.022, .023, .026]), np.array([.42, .42, .41]), np.array([.115, .034, .028]), np.array([.30, .30, .285]), np.array([.56, .56, .55])
SMOKE, BAND, IRON = np.array([.030, .036, .042]), np.array([.030, .030, .032]), np.array([.02, .02, .022])
t.FRAME = np.array([.10, .10, .105])


def box4(q): x0, x1, y0, y1 = q; p = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; return [Side(p[i], p[(i + 1) % 4]) for i in range(4)]


def panes(s, u0, u1, z0, z1, n, m, o=-.05, c=SMOKE):
    e, h = np.linspace(u0, u1, n + 1), np.linspace(z0, z1, m + 1); i, j = [k.ravel() for k in np.meshgrid(np.arange(n), np.arange(m))]; s.box(u0, u1, o - .15, o - .05, z0, z1, 'HeroPaint', IRON); s.box(e[i] + .025, e[i + 1] - .025, o - .06, o + t.dice.normal(0, .0015, len(i)), h[j] + .025, h[j + 1] - .025, 'HeroGlass', c*(1 + t.dice.normal(0, .12, len(i)))[:, None])


def diamond(p, u, z, w=1.15):
    p.box(u - w/2, u + w/2, 0., .13, z - .7, z + .7, 'HeroStone', PLATE*(1 + t.dice.normal(0, .04))); p.plate([(u - .32, z), (u, z - .42), (u + .32, z), (u, z + .42)], .12, .17, 'HeroPaint', LINE*1.25)


def black(s, u0, u1, kinds, tone=BLACK, plates=True):
    """A front of polished stone in bays: 'w' three rows of long dark windows, 'p' plain with white lines, 'd' a doorway below, 'b' two long pale bands."""
    p = s.part(u0, u1); L = u1 - u0; n = len(kinds); e = np.linspace(0, L, n + 1); pw = .95; H = []
    for k, a, c in zip(kinds, e, e[1:]):
        m, w = (a + c)/2, c - a - pw - .5
        if k == 'w': H += [(m, w, z, z + 1.9, None) for z in (2.2, 6.4, 10.6)]
        if k == 'd': H += [(m, w, .15, 4.2, None)]
    t.wall(p, 0, L, FOOT, POD - .9, H, o0=-.5, mat='HeroStone', tone=tone); p.box(0, L, -.5, .10, POD - .9, POD, 'HeroStone', tone*1.25)
    for m, w, f, g, _ in H: panes(p, m - w/2, m + w/2, f, g, 4 if f > 1 else 5, 1 if f > 1 else 2, -.26)
    for k, a, c in zip(kinds, e, e[1:]):
        i, j = a + pw/2 + .04, c - pw/2 - .04; m, w = (a + c)/2, (c - a - pw - .5)/2
        for z in np.arange(1.35, POD - 1.2, 1.05):
            z = float(z)
            if k == 'd' and z < 4.5: continue
            if k == 'w' and any(f - .1 < z < g + .1 for f, g in ((2.2, 4.1), (6.4, 8.3), (10.6, 12.5))): continue
            p.box(i, j, 0., .022, z, z + .06, 'HeroPaint', LINE)
        if k == 'b': p.box(i, j - .5, .0, .05, [3.6, 8.0], [4.7, 9.1], 'HeroGlass', np.array([.20, .21, .21]))
    for u in e:
        a, c = max(0., u - pw/2), min(L, u + pw/2); p.box(a + .001, c - .001, 0., .10, FOOT, POD - .92, 'HeroStone', tone*1.15)
        if not plates: continue
        x = min(max(u, .62), L - .62); [p.box((a + c)/2 + d - .02, (a + c)/2 + d + .02, .10, .115, 2.6, POD - 3.2, 'HeroPaint', LINE) for d in (-.12, .12)]; diamond(p, x, 1.6); diamond(p, x, POD - 2.3)


def panelled(s, u0, u1, z0, z1, holes=(), o0=-.4):
    """White panels, 1.1 m high and about as wide; windows between them."""
    p = s.part(u0, u1); t.wall(p, 0, u1 - u0, z0, z1, holes, o0=o0, mat='HeroStep', tone=WHITE)
    for h in holes:
        m, w, f, g, _ = h
        if w < 2.: p.pane(m - w/2, m + w/2, f, g, -.14, int(t.dice.integers(0, 24)), .20); p.box([m - w/2, m + w/2 - .05], [m - w/2 + .05, m + w/2], -.18, -.09, f, g, 'HeroPaint', t.FRAME); p.box(m - w/2, m + w/2, -.18, -.095, [f, g - .05, f + (g - f)*.62], [f + .05, g, f + (g - f)*.62 + .05], 'HeroPaint', t.FRAME)
    return p


def block(q, shy=()):
    """The square white part over the podium: windows, open loggias, a corner of glass, a dark edge. shy: sides that are plain."""
    rows = [POD + .75 + FL*i for i in range(4)]
    for i, s in enumerate(box4(q)):
        L = s.L; a, c = (0., L) if i % 2 == 0 else (.4, L - .4); g = 3.6 if i == 0 else 0.
        if g: panes(s, .5, g, POD, MIDTOP - 1., 2, 9, -.05); s.box(0, .5, -.4, 0., POD, MIDTOP - 1., 'HeroPaint', BAND); s.box(.5, g, -.4, -.21, POD, MIDTOP - 1., 'HeroPaint', IRON); a = g
        U = c - a; n = max(2, round(U/3.6)); e = (np.arange(n) + .5)*U/n; log = {n//2} if i % 2 and i not in shy else set(); H = []
        for k, u in enumerate(e):
            for j, z in enumerate(rows): H.append((u, 3.0, z, z + 2.45, None) if k in log and j < 3 else (u, 1.35, z, z + 1.5, None))
        p = panelled(s, a, c, POD, MIDTOP - 1., H)
        for u, w, f, h, _ in H:
            if w < 2.: continue
            p.box(u - w/2 - .1, u + w/2 + .1, -1.5, -1.4, f - .1, h + .1, 'HeroStep', WHITE*.8); [p.box(x, x + .1, -1.45, -.402, f - .1, h + .1, 'HeroStep', WHITE*.8) for x in (u - w/2 - .1, u + w/2)]; [p.box(u - w/2 - .1, u + w/2 + .1, -1.45, -.402, z, z + .1, 'HeroStep', WHITE*.8) for z in (f - .1, h)]
            for d in (-.75, .75): p.pane(u + d - .5, u + d + .5, f + .1, h - .3, -1.39, int(t.dice.integers(0, 24)), .2)
            p.box(u - w/2, u + w/2, -.12, -.06, [f + .45, f + .72, f + 1.0], [f + .49, f + .76, f + 1.05], 'HeroPaint', LINE)
    x0, x1, y0, y1 = q; d = .18; b.box(x0 - d, x1 + d, y0 - d, y1 + d, MIDTOP - 1., MIDTOP, 'HeroPaint', BAND, skip=()); b.box(x0 + .42, x1 - .42, y0 + .42, y1 - .42, POD - .1, POD + .3, 'HeroPaint', BAND)


def tower(c, turn):
    """The round part: 48 flat strips; five of white panels and three of dark glass take turns, a strip of glass looks to the avenue."""
    n = 48; A = turn + np.arange(n + 1)*tau/n; P = [(c[0] + R*cos(a), c[1] + R*sin(a)) for a in A]; rows = [SHELF + .9 + FL*i for i in range(9)]; end = TOP - .8
    ring = lambda r: [(c[0] + r*cos(a), c[1] + r*sin(a)) for a in A[:-1]]
    b.prism(ring(R - .42), SHELF, end, 'HeroPaint', IRON); b.prism(ring(R + .06), SHELF - .45, SHELF, 'HeroPaint', BAND, below=True); b.prism(ring(R - 1.2), SHELF - 1.0, SHELF - .44, 'HeroPaint', BAND*1.3, below=True); b.prism(ring(R - 3.), SHELF - 1.4, SHELF - .99, 'HeroPaint', BAND*1.6, below=True)
    for i in range(n):
        s = Side(P[i], P[i + 1]); L = s.L; k = i % 8
        if k < 3: panes(s, .012, L - .012, SHELF, end, 1, 24, -.10); continue
        H = [(L/2, 1.25, z, z + 1.5, None) for z in rows] if k in (4, 6) else []
        p = panelled(s, 0, L, SHELF, end, H, o0=-.38)
        if k in (4, 6): p.disc(L/2, end - .62, .42, 0., .06, 'HeroPaint', LINE*.8, 20); p.disc(L/2, end - .62, .33, .055, .075, 'HeroGlass', SMOKE, 20)
    b.prism(ring(R + .22), end, TOP, 'HeroStep', WHITE, below=True); b.prism(ring(R - .1), TOP - .01, TOP + .25, 'HeroPaint', BAND)
    m = 32; r = R - 2.6; Q = [(c[0] + r*cos(a), c[1] + r*sin(a)) for a in np.arange(m + 1)*tau/m]          # the dark crown
    for i in range(m): s = Side(Q[i], Q[i + 1]); panes(s, .01, s.L - .01, TOP + .25, TOP + 3.6, 1, 2, -.03)
    C = lambda r: [(c[0] + r*cos(a), c[1] + r*sin(a)) for a in np.arange(m)*tau/m]; b.prism(C(r - .18), TOP + .2, TOP + 3.5, 'HeroPaint', IRON); b.prism(C(r + .25), TOP + 3.6, TOP + 4.0, 'HeroStep', WHITE, below=True); b.box(c[0] - 3., c[0] + 2.4, c[1] - 2., c[1] + 3., TOP + 3.98, TOP + 5.6, 'HeroPaint', BAND*3)


def bow():
    """The curved front of glass between the first two towers, a stone slab at each end, its white roof edge."""
    x0, x1, y = 22.72, 38.78, -10.9; w = (x1 - x0)/2 - 1.6; m = (x0 + x1)/2; rise = 3.0; r = (w*w + rise*rise)/2/rise; g = np.arcsin(w/r); A = np.linspace(-g, g, 13); P = [(m + r*sin(a), y - (r*cos(a) - (r - rise))) for a in A]; top = 12.8
    for a, c in ((x0, x0 + 1.6), (x1 - 1.6, x1)): b.box(a, c, y - .3, -2.02, FOOT, top + .9, 'HeroStone', BLACK*1.1)
    for i in range(12): s = Side(P[i], P[i + 1]); panes(s, .01, s.L - .01, .3, top, 1, 12, -.03); s.box(0, s.L, -.3, .04, FOOT, .3, 'HeroStone', BLACK)
    G = [(x, z - .0) for x, z in P]; b.prism(G + [(x1 - 1.7, -2.05), (x0 + 1.7, -2.05)], top, top + .55, 'HeroStep', WHITE, below=True); b.prism([(m + (x - m)*.97, z + .22) for x, z in G] + [(x1 - 1.8, -2.1), (x0 + 1.8, -2.1)], FOOT, top, 'HeroPaint', IRON)
    s = Side((m - 3.2, y - rise - .25), (m + 3.2, y - rise - .25)); s.box(0, s.L, -2., .9, 4.2, 4.5, 'HeroPaint', BAND*2); s.box([1.4, 3.3], [3.1, 5.], -.4, .25, .2, 3.9, 'HeroGlass', SMOKE*1.5); s.box([1.3, 3.1, 5.0], [1.4, 3.3, 5.1], -.4, .3, FOOT, 4.2, 'HeroPaint', LINE*.6); s.box(1.3, 5.1, -.4, .28, 3.9, 4.2, 'HeroPaint', LINE*.6)


def low():
    for k, q in enumerate(LOW):
        x0, x1, y0, y1 = q; b.box(x0 + .3, x1 - .3, y0 + .3, y1 - .3, FOOT, 5.7, 'HeroPaint', IRON)
        for i, s in enumerate(box4(q)):
            L = s.L; a, c = (0., L) if i % 2 == 0 else (.3, L - .3); n = max(1, round((c - a)/6.)); e = np.linspace(a, c, n + 1); H = [((u + v)/2, v - u - 1.6, 1.0, 3.6, None) for u, v in zip(e, e[1:])]; t.wall(s, a, c, FOOT, 5.2, H, o0=-.3, mat='HeroStone', tone=BLACK*1.6)
            for m, w, f, g, _ in H: panes(s, m - w/2, m + w/2, f, g, 3, 1, -.15)
        b.box(x0 - .1, x1 + .1, y0 - .1, y1 + .1, 5.2 + .004*k, 6.0 + .004*k, 'HeroStep', WHITE*.9)
    b.box([28., 45., -31., -20.], [33., 52., -27., -14.], [30., 34., 26., 52.], [36., 40., 34., 54.], 6.0, [7.6, 7.2, 7.4, 7.5], 'HeroPaint', LINE*.8)


def lay():
    t.dice = np.random.default_rng(14)
    for k, (c, q) in enumerate(TOWERS):
        S = box4(q); g = .5
        F = [('w', 'w', 'd', 'p', 'p', 'w', 'w', 'p'), ('p', 'p', 'w', 'w', 'p'), ('w', 'd', 'p', 'w', 'w', 'p', 'w')][k]; pale = k == 1
        if pale: black(S[0], 0, 5.4, 'p', plates=False); black(S[0], 5.4, S[0].L, ('p',)*4, PALE, False); black(S[1], g, S[1].L - g, ('p', 'd', 'p', 'w', 'w', 'p', 'p'), PALE, False)
        else: black(S[0], 0, S[0].L, F); black(S[1], g, S[1].L - g, ('p', 'w', 'w', 'p'))
        black(S[2], 0, S[2].L, F[::-1], plates=False); black(S[3], g, S[3].L - g, ('p', 'b', 'b', 'p') if k == 0 else ('p', 'w', 'w', 'p')); x0, x1, y0, y1 = q; b.box(x0 + .52, x1 - .52, y0 + .52, y1 - .52, FOOT, POD - .04, 'HeroPaint', IRON)
        e = .75; block((x0 + e, x1 - e, y0 + e, y1 - e)); tower(c, -pi/2 - 1.5*tau/48)
    s = box4(TOWERS[1][1])[0]; s.box(19.6, 26., .12, .55, 4.4, 9.6, 'HeroPaint', BAND); e = np.linspace(19.8, 25.8, 7); h = np.linspace(4.6, 9.4, 6); C = np.array([[.02, .06, .30], [.02, .18, .42], [.35, .04, .05], [.40, .40, .42]])          # the light screen: plain squares of colour
    for i in range(6):
        for j in range(5): s.box(e[i] + .01, e[i + 1] - .01, .54, .57, h[j] + .01, h[j + 1] - .01, 'HeroGlow', C[int(t.dice.integers(0, 4))])
    bow(); low()


def hull():
    mason.hull.clear(); mason.hull_box(22.7, 38.8, -11.2, -2., FOOT, 13.6); mason.hull_prism([(25., -11.), (28.5, -13.8), (33., -13.8), (36.6, -11.)], FOOT, 13.3)
    for q in LOW: mason.hull_box(*q, FOOT, 6.)
    for c, q in TOWERS: mason.hull_box(*q, FOOT, POD); x0, x1, y0, y1 = q; mason.hull_box(x0 + .7, x1 - .7, y0 + .7, y1 - .7, POD, MIDTOP); mason.hull_prism([(c[0] + R*cos(a), c[1] + R*sin(a)) for a in np.arange(14)*tau/14], SHELF - .4, TOP + 3.)
