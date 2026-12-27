"""Office tower on Mammad Araz street: a bowed curtain of sea green glass between two grey stone uprights, a low round glass bay on the left, a wide stone crown that sticks out over the glass, an eight-sided green glass roof point on top.
x along the street as seen from it (to the east), y to the back (north), z up from the pavement."""
import numpy as np
from math import pi, cos, sin, tau
import mason, bodies as b, stately as t
from faced import Side, lin

W, D, FOOT = 10.45, 9.51, -3.4
BAND, G0, ROW, ROWS = 3.9, 6.0, 1.65, 20; G1 = G0 + ROW*ROWS                           # stone band over the entrance, first row of glass, two rows to a floor
C1, C2, C3, TOP, POINT = G1 + .95, G1 + 2.0, G1 + 4.3, G1 + 7.0, 54.6                  # the crown: two ledges, a band of glass, the parapet; the roof point
XL, XR, BOW, OUT = -8.2, 5.9, 1.9, 1.0                                                 # the glass runs from XL to XR, bows out by BOW; the crown sticks out by OUT
RB, YB, BAY, BAYTOP = 4.3, -4.8, G0 + 3*ROW + .1, G0 + 3*ROW + 2.0                     # the round bay
GREY, SEA, FRAME = lin('8f8a88')*.80, lin('3f9f94')*.62, np.array([.030, .060, .056])
RIGHT = ((4.3, 5.2, 'flat'), (6.7, 7.8, 'deep'), (8.8, 9.9, 'deep'), (10.9, 11.5, 'flat'), (12.1, 12.7, 'flat'))       # strips of glass on the side, metres from the front corner


def bow(n, o=0.):
    """The curved front: n + 1 points from left to right, o further out."""
    c = (XL + XR)/2; h = (XR - XL)/2; r = (h*h + BOW*BOW)/(2*BOW); a = np.arcsin(h/r); q = np.linspace(-a, a, n + 1); return np.stack([c + (r + o)*np.sin(q), -D + (r - BOW) - (r + o)*np.cos(q)], 1)


def round_bay(n, o=0.):
    q = np.linspace(pi, 1.5*pi, n + 1); return np.stack([-W + (RB + o)*np.cos(q), YB + (RB + o)*np.sin(q)], 1)


def ribbon(P, o0, o1, z0, z1, mat, tone, step=.0, close=False):
    """A band along a line, outside is to the right of the way."""
    P = np.asarray(P, float); P = np.vstack([P, P[:1]]) if close else P; d = np.diff(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.stack([d[:, 1], -d[:, 0]], 1); m = np.vstack([n[:1] + (n[-1:] if close else 0), n[:-1] + n[1:], n[-1:] + (n[:1] if close else 0)]); m /= (m*np.vstack([n[:1], n])).sum(1)[:, None]
    for i in range(len(P) - 1): e = step*(i % 2); b.prism([P[i] + m[i]*o0, P[i] + m[i]*(o1 - e), P[i + 1] + m[i + 1]*(o1 - e), P[i + 1] + m[i + 1]*o0], z0, z1 - e, mat, tone, below=True)


def panes(P, z0, row, rows, split=1, dark=True, back=.5):
    """Flat panes of green glass along a line, a light and a darker row in turns, thin bars."""
    Z = z0 + row*np.arange(rows + 1)
    for i in range(len(P) - 1):
        s = Side(P[i], P[i + 1]); L = s.L
        for g in (0, 1):
            k = np.arange(g, rows, 2)
            if len(k): s.box(0., L, -.10, 0., Z[k], Z[k + 1], 'Glazing', SEA*((.52 if g == 0 and dark else 1.)*(1 + t.dice.uniform(-.14, .14, len(k))))[:, None], skip=(4,))
        x = np.arange(split)*L/split; s.box(x - .022, x + .022, -.06, .040, Z[0], Z[-1], 'HeroMetal', FRAME); s.box(.004, L - .004, -.055, .030, Z - .022, Z + .022, 'HeroMetal', FRAME); s.box(0., L, -back, -.101, Z[0] - .02, Z[-1], 'HeroPaint', (.012, .026, .024), skip=(4,))


def slabs(s, u0, u1, z0, z1, wide=1.1, high=ROW, thick=.45):
    """Smooth grey stone in large plates with thin joints."""
    if u1 - u0 < .1: return
    s.box(u0, u1, -thick, -.022, z0, z1, 'HeroStone', GREY*.60); n = max(1, round((u1 - u0)/wide)); m = max(1, round((z1 - z0)/high)); U = np.linspace(u0, u1, n + 1); Z = np.linspace(z0, z1, m + 1); a, k = [v.ravel() for v in np.meshgrid(np.arange(n), np.arange(m))]
    e0 = np.where(a == 0, 0., .008); e1 = np.where(a == n - 1, 0., .008); s.box(U[a] + e0, U[a + 1] - e1, -.022, 0., Z[k] + .008, Z[k + 1] - .008, 'HeroStone', GREY*(1 + t.dice.normal(0, .035, len(a)))[:, None], skip=(4,))


def side(s, strips, z0=FOOT, first=.0, last=.0):
    """A side of stone with upright strips of glass."""
    u = first
    for a, c, k in strips:
        slabs(s, u, a, z0, G1, high=ROW); d = .95 if k == 'deep' else .16; zf = G0 - 2*ROW + .6; q = Side(s.at(a, -d), s.at(c, -d)); panes([s.at(a, -d), s.at(c, -d)], zf, ROW, ROWS + 1, back=.3); s.box(a, c, -d - .3, -.004, z0, zf - .02, 'HeroStone', GREY*.93); s.box(a, c, -d - .3, -.02, zf + ROW*(ROWS + 1), G1 + .1, 'HeroStone', GREY*.6)
        if d > .5: s.box([a - .3, c], [a, c + .3], -d - .3, -.452, z0, G1, 'HeroStone', GREY*.85)
        u = c
    slabs(s, u, s.L - last, z0, G1, high=ROW)


def front():
    P = bow(16); panes(P, G0, ROW, ROWS); f = Side((-W, -D), (W, -D)); slabs(f, 0., XL + W, FOOT, G1); slabs(f, XR + W, 2*W, FOOT, G1, wide=1.15)
    b.box([XL - .30, XR + .02], [XL - .02, XR + .30], -D - .10, -D + .02, G0, G1 - .02, 'HeroStone', GREY*.9)                                                       # the reveal beside the glass
    # the round bay with its own stone band
    Q = round_bay(9); panes(Q, G0, ROW, 3, dark=False); ribbon(Q, -.4, .10, BAY - .1, BAYTOP, 'HeroStone', GREY*1.02, .005); s = Side((-W - RB, .9), (-W - RB, YB)); slabs(s, 0., s.L, FOOT, BAYTOP - .03); s = Side((-W, .9), (-W - RB, .9)); slabs(s, .0, s.L - .46, FOOT, BAYTOP - .04)
    b.prism([tuple(p) for p in round_bay(9, -.38)] + [(-W + .01, YB), (-W + .01, .5), (-W - RB + .44, .5)], BAYTOP - .5, BAYTOP - .3, 'HeroRoof', (.22, .22, .22))
    # the stone band over the entrance, from the bay to the right upright
    L = np.vstack([round_bay(9), [(XL, -D - .02)], bow(16)[1:-1], [(XR, -D - .02), (W - .012, -D - .02)]]); L = np.vstack([L[:9], [(-W + .5, -D - .15)], L[10:]]); ribbon(L, -1.2, .55, BAND, G0 - .03, 'HeroStone', GREY*1.04, .006); ribbon(L, .0, .59, G0 - .032, G0 + .05, 'HeroMetal', GREY*.7, .006); ribbon(L, .0, .575, BAND - .06, BAND + .02, 'HeroMetal', GREY*.55, .006)


def foot():
    """The dark hall under the band: glass set back, round pillars, two steps."""
    y = -D - .1 + 1.2; X = np.linspace(-W + .3, 5.6, 11)
    b.box(-W + .3, W - .3, y + .3, y + .5, FOOT, G0, 'HeroPaint', (.03, .035, .035)); b.box(X[0], X[-1], y, y + .06, .16, BAND, 'Glass', (.020, .034, .034)); b.box(X - .04, X + .04, y - .08, y + .1, .152, BAND, 'HeroMetal', FRAME*.9); b.box(X[0], X[-1], y - .07, y + .09, [.16, 2.6], [.26, 2.7], 'HeroMetal', FRAME*.9)
    x0, x1 = X[4] + .2, X[6] - .2; b.box([X[5] - .16, X[5] + .11], [X[5] - .11, X[5] + .16], y - .16, y - .12, 1.0, 1.5, 'HeroMetal', (.5, .5, .5))
    b.box(-W + .02, W - .3, -D - BOW + .3, y + .3, FOOT, .15, 'HeroStep', GREY*.62); b.box(-W + .6, 5.7, -D - BOW - .1, -D - BOW + .31, FOOT, .02, 'HeroStep', GREY*.58)
    q = np.linspace(0, tau, 21)[:-1]
    for x, yy in ((-W + .75, -D + .25), (-5.0, -D - .9), (3.2, -D - .9)): b.prism([(x + .42*cos(a), yy + .42*sin(a)) for a in q], .14, BAND + .01, 'HeroStone', GREY*1.02)
    Q = round_bay(9, -.35); ribbon(Q, -.06, .0, .16, BAND, 'Glass', (.020, .034, .034)); ribbon(Q, -.12, .30, FOOT, .155, 'HeroStone', GREY*.7, .005); ribbon(Q, -.5, -.3, FOOT, BAND + .1, 'HeroPaint', (.03, .035, .035))
    for i in range(1, 9): s = Side(Q[i - 1], Q[i]); s.box(s.L - .035, s.L + .035, -.06, .07, .16, BAND, 'HeroMetal', FRAME*.9)
    b.prism([tuple(p) for p in round_bay(9, -.4)] + [(-W + .4, YB)], BAND - .02, BAND + .12, 'HeroPaint', (.30, .30, .30), below=True); b.box(-W + .3, W - .4, -D - .35, y + .3, BAND + .02, BAND + .12, 'HeroPaint', (.30, .30, .30))


def crown():
    """The wide stone crown: it follows the bow and runs round all four sides."""
    def line(o): return np.vstack([[(-W - o, -D - o)], [(XL, -D - o)], bow(16, o)[1:-1], [(XR, -D - o)], [(W + o, -D - o)]])
    for o0, o1, z0, z1, m, c in ((-.5, .45, G1, C1, 'HeroStone', GREY*.97), (-.5, .80, C1, C2, 'HeroStone', GREY*1.03), (-.5, .90, C2 - .20, C2 + .02, 'HeroMetal', GREY*.7), (-.5, OUT, C3, TOP, 'HeroStone', GREY*1.05), (-.55, OUT + .08, TOP - .0, TOP + .12, 'HeroMetal', GREY*.75)):
        ribbon(np.vstack([line(0.), [(W, D), (-W, D)]]), o0, o1, z0, z1, m, c, .006, True)
    P = bow(16, .62); panes(P, C2 + .02, C3 - C2 - .02, 1, dark=False); f = Side((-W - .8, -D - .8), (W + .8, -D - .8)); o = .8
    slabs(f, 0., XL + W + o - .02, C2, C3, thick=.9); slabs(f, XR + W + o + .02, f.L, C2, C3, thick=.9); g = [((W + o, -D - o), (W + o, D + o)), ((W + o, D + o), (-W - o, D + o)), ((-W - o, D + o), (-W - o, -D - o))]
    for i, (p, q) in enumerate(g): s = Side(p, q); slabs(s, .46 if i else .91, s.L - (.0 if i < 2 else .91), C2 + .003*i, C3 + .003*i, wide=1.3)
    b.prism([tuple(p) for p in bow(16, .3)] + [(W - .1, -D + .1), (W - .1, D - .1), (-W + .1, D - .1), (-W + .1, -D + .1)], C3 + .9, C3 + 1.1, 'HeroRoof', (.24, .24, .24))


def point():
    """The eight-sided roof of green glass, the lift house and the masts."""
    cx, cy, r, z = -.6, -2.2, 6.6, TOP + 1.6; q = np.arange(9)*tau/8 + pi/8; V = np.stack([cx + r*np.cos(q), cy + r*np.sin(q)], 1); V[-1] = V[0]; b.prism([tuple(p) for p in V[:-1]], C3 + 1.0, TOP - .1, 'HeroStone', GREY*.8); tip = .32; n = 5; H = POINT - .7
    for i in range(8):
        s = Side(V[i], V[i + 1]); s.box(.0, s.L, -.3, -.02, TOP - .1, z, 'Glazing', SEA*.55, skip=(4,)); x = np.linspace(.0, s.L, 5)[:-1]; s.box(x - .03, x + .03, -.05, .02, TOP - .1, z, 'HeroMetal', FRAME); s.box(-.05, s.L + .05, -.3, .10, z - .06, z + .05, 'HeroMetal', FRAME*1.3)
        lo = [np.array([*V[i + j], z]) for j in (0, 1)]; hi = [np.array([cx + tip*cos(q[i + j]), cy + tip*sin(q[i + j]), H]) for j in (0, 1)]; f = lambda j, k: lo[j] + (hi[j] - lo[j])*k/n
        N = np.cross(lo[1] - lo[0], hi[0] - lo[0]); N /= np.linalg.norm(N)
        for k in range(n): b.quads([[f(0, k), f(1, k), f(1, k + 1), f(0, k + 1)]], [N], 'Glazing', SEA*(.85 + .3*t.dice.random()))
        b.bars([lo[0]], [hi[0]], .16, .16, 'HeroMetal', SEA*.55); b.bars([f(0, k) for k in range(1, n)], [f(1, k) for k in range(1, n)], .05, .05, 'HeroMetal', FRAME)
        m = [(lo[0] + (lo[1] - lo[0])*v, hi[0] + (hi[1] - hi[0])*v) for v in (.34, .66)]; b.bars([a for a, c in m], [c for a, c in m], .05, .05, 'HeroMetal', FRAME)
    a = np.linspace(0, tau, 13)[:-1]; b.prism([(cx + .5*cos(v), cy + .5*sin(v)) for v in a], H - .15, POINT, 'HeroMetal', SEA*.5); b.box([cx - .5, cx + .2, cx - .05], [cx - .44, cx + .25, cx + .0], [cy, cy - .2, cy + .2], [cy + .06, cy - .15, cy + .25], POINT - .3, [POINT + 2.0, POINT + 1.1, POINT + 1.5], 'HeroMetal', (.35, .35, .35))
    b.box([4.2], [8.6], [3.0], [7.8], C3 + 1.0, TOP + 2.9, 'HeroStone', GREY*.88); b.box([4.0], [8.8], [2.8], [8.0], TOP + 2.9, TOP + 3.1, 'HeroMetal', GREY*.6); b.box([-8., -5.4], [-6., -3.4], 5., 7., C3 + 1.0, TOP + .5, 'HeroMetal', (.40, .41, .42))


def lay():
    t.dice = np.random.default_rng(61); t.STONE = GREY; front(); foot()
    side(Side((W, -D), (W, D)), RIGHT, first=.46); L = 2*D; side(Side((-W, D), (-W, -D)), [(L - c, L - a, k) for a, c, k in RIGHT[::-1]], last=.46)
    side(Side((W, D), (-W, D)), [(v, v + 1.5, 'flat') for v in (3.0, 7.0, 12.4, 16.4)], first=.46, last=.46); crown(); point()


def hull():
    mason.hull.clear(); mason.hull_prism([tuple(p) for p in bow(8, .1)] + [(W, -D), (W, D), (-W, D), (-W, -D)], BAND, G1); mason.hull_prism([(-W, -D + 1.1), (W, -D + 1.1), (W, D), (-W, D)], FOOT, BAND); mason.hull_box(XR, W, -D, -D + 1.1, FOOT, BAND)
    mason.hull_prism([tuple(p) for p in bow(8, OUT)] + [(W + OUT, -D - OUT), (W + OUT, D + OUT), (-W - OUT, D + OUT), (-W - OUT, -D - OUT)], G1, TOP); mason.hull_prism([tuple(p) for p in round_bay(6)] + [(-W, .9), (-W - RB, .9)], FOOT, BAYTOP); mason.hull_prism([(-.6 + 5*cos(a), -2.2 + 5*sin(a)) for a in np.arange(8)*tau/8], TOP, TOP + 4.)
