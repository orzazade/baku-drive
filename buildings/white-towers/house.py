"""White towers of offices and flats on Babek avenue: white tiles, round and flat strips of blue glass that run up the whole height, at both ends six floors of blue ribbons with white bands between them, a glass foot of two storeys, a porch on paired round columns that curves out over the door.
x along the avenue as seen from it (to the west), y to the back (south), z up from the pavement."""
import numpy as np
from math import pi, cos, sin, tau
import mason, bodies as b, stately as t
from faced import Side, lin

FOOT, F0, FLOOR, FLOORS, PLAIN = -3.4, 8.0, 3.2, 13, 7                                   # first floor over the foot, floors, how many of them have windows below the ribbons
EAVE = F0 + FLOOR*FLOORS; TOP = EAVE + .8; LOWTOP = F0 + FLOOR*11 + .8                     # roof, its edge, edge of the lower back parts
W, F, B, IN, MID = 42.2, -23.5, 13.9, 17.0, -4.2                                          # half length, front, back, the recess at the back: half width and its wall
SPLIT = 10.6                                                                              # depth of the lower back parts
WHITE, BLUE, NAVY, FRAME, POST, GREY = lin('eceade')*.88, lin('3d6f95')*.50, lin('34495f')*.42, np.array([.045, .075, .10]), lin('f0eee6')*.90, lin('b4b1a6')*.8
Z = F0 + FLOOR*np.arange(FLOORS)


def ribbon(P, o0, o1, z0, z1, mat, tone, step=.0):
    """A band along a line, outside is to the right of the way."""
    P = np.asarray(P, float); d = np.diff(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.stack([d[:, 1], -d[:, 0]], 1); m = np.vstack([n[:1], n[:-1] + n[1:], n[-1:]]); m /= (m*np.vstack([n[:1], n])).sum(1)[:, None]
    for i in range(len(P) - 1): e = step*(i % 2); b.prism([P[i] + m[i]*o0, P[i] + m[i]*(o1 - e), P[i + 1] + m[i + 1]*(o1 - e), P[i + 1] + m[i + 1]*o0], z0, z1 - e, mat, tone, below=True)


def bow(s, u0, u1, out, n, o=0.):
    """A round strip in front of a wall: n + 1 points."""
    h = (u1 - u0)/2; r = (h*h + out*out)/(2*out); a = np.arcsin(h/r); q = np.linspace(-a, a, n + 1); return np.array([s.at((u0 + u1)/2 + r*np.sin(v), o + r*np.cos(v) - (r - out)) for v in q])


def panes(P, z, rows, tone=BLUE, split=1, lift=1.0, back=.35):
    """Blue glass along a line: z floor levels, rows of panes in a floor (heights as parts), thin bars."""
    e = np.r_[0., np.cumsum(rows)]; k = len(z)
    for i in range(len(P) - 1):
        s = Side(P[i], P[i + 1]); L = s.L
        for j in range(len(rows)): s.box(0., L, -.08, .0, z + e[j], z + e[j + 1], 'Glazing', tone*((.88 if j % 2 else 1.08)*(1 + t.dice.uniform(-.10, .10, k)))[:, None], skip=(4,)); s.box(.004, L - .004, -.05, .026, z + e[j] - .02, z + e[j] + .02, 'HeroMetal', FRAME, skip=(3, 4, 5))
        x = np.arange(split + (i == len(P) - 2))*L/split; s.box(x - .022, x + .022, -.05, .036, z[0], z[-1] + e[-1], 'HeroMetal', FRAME); s.box(.0, L, -back, -.081, z[0] - .02, z[-1] + e[-1], 'HeroPaint', (.018, .028, .040), skip=(4,))


def tiles(s, a, c, z0, z1, holes=(), wide=1.35, high=1.6, thick=.4):
    """White tiles with thin joints; holes: (middle, width, [feet], height)."""
    H = sorted(holes); e = np.r_[a, np.array([v for m, w, *_ in H for v in (m - w/2, m + w/2)]), c]; s.box(e[::2], e[1::2], -thick, -.02, z0, z1, 'HeroStone', WHITE*.62)
    def lay(u0, u1, v0, v1):
        if u1 - u0 < .05 or v1 - v0 < .05: return
        n, m = max(1, round((u1 - u0)/wide)), max(1, round((v1 - v0)/high)); U, V = np.linspace(u0, u1, n + 1), np.linspace(v0, v1, m + 1); i, k = [q.ravel() for q in np.meshgrid(np.arange(n), np.arange(m))]; g0, g1 = np.where(i == 0, 0., .009), np.where(i == n - 1, 0., .009); s.box(U[i] + g0, U[i + 1] - g1, -.02, .0, V[k] + .009, V[k + 1] - .009, 'HeroStone', WHITE*(1 + t.dice.normal(0, .018, len(i)))[:, None], skip=(4,))
    for u0, u1 in zip(e[::2], e[1::2]): lay(u0, u1, z0, z1)
    for m, w, f, h in H:
        f = np.asarray(f, float); lo, hi = np.r_[z0, f + h], np.r_[f, z1]; s.box(m - w/2, m + w/2, -thick, -.004, lo, hi, 'HeroStone', WHITE*.985)


def big(s, m, z, w=2.1):
    """A wide window with a dark rail in front of its foot, one in every floor of z."""
    f, h = z + .55, 2.35; s.box(m - w/2, m + w/2, -.24, -.18, f - .01, f + h + .01, 'Glazing', BLUE*(1 + t.dice.uniform(-.25, .2, len(z)))[:, None], skip=(4,)); s.box(m - w/2, m + w/2, -.395, -.241, f, f + h, 'HeroPaint', (.018, .028, .040), skip=(4,)); r = .055
    for x in (m - w/2 + r/2, m - .22, m + .22, m + w/2 - r/2): s.box(x - r/2, x + r/2, -.19, -.12, f, f + h, 'HeroMetal', FRAME, skip=(4,))
    s.box(m - w/2, m + w/2, -.19, -.126, np.r_[f, f + h - r], np.r_[f + r, f + h], 'HeroMetal', FRAME, skip=(3, 4, 5)); y = np.concatenate([f + v for v in (.22, .45, .68, .90)]); s.box(m - w/2, m + w/2, -.07, -.04, y, y + .035, 'HeroMetal', FRAME*.5, skip=(3, 4, 5)); return m, w, f, h


def small(s, m, z, w=1.05, h=1.3, f=.95):
    f = z + f; s.box(m - w/2, m + w/2, -.28, -.22, f - .01, f + h + .01, 'Glazing', NAVY*(1 + t.dice.uniform(-.25, .3, len(z)))[:, None], skip=(4,)); s.box(m - w/2, m + w/2, -.395, -.281, f, f + h, 'HeroPaint', (.02, .025, .03), skip=(4,)); s.box(m - .03, m + .03, -.23, -.17, f, f + h, 'HeroMetal', FRAME, skip=(4,)); s.box(m - w/2, m + w/2, -.23, -.175, np.r_[f, f + h - .05], np.r_[f + .05, f + h], 'HeroMetal', FRAME, skip=(3, 4, 5)); return m, w, f, h


ROW2, ROW3 = (2.15, 1.05), (1.05, 1.10, 1.05)


def end(s, flip):
    """The narrow side of a tower. flip: the front corner lies at u = 0 instead of the far end."""
    L = s.L; U = lambda a, c: (L - c, L - a) if flip else (a, c); X = lambda m: L - m if flip else m
    # the lower back part: two rows of windows
    lo = LOWTOP - .8; a, c = U(0., SPLIT); H = [big(s, X(m), Z[:11]) for m in (3.4, 7.3)]; tiles(s, a + (0. if flip else .402), c - (.402 if flip else 0.), F0 - .02, lo, H); k = Z[:11]; s.box(X(5.35) - 4.4, X(5.35) + 4.4, .0, .13, k + .30, k + .46, 'HeroStone', POST); s.box(a, c, -.4, .10, lo, LOWTOP, 'HeroStone', POST)
    # the flat blue strip, to the full height
    a, c = U(SPLIT, SPLIT + 4.9); panes([s.at(a, -.12), s.at(c, -.12)], Z, ROW3, split=4); s.box(a, c, -.4, .0, EAVE, TOP, 'HeroStone', POST*.99)
    # the main panel: windows and a round strip below, ribbons above
    m0, m1 = SPLIT + 4.9, L - 1.4; mid = (m0 + m1)/2; a, c = U(m0, m1); r = 2.85; k = Z[:PLAIN]; P = [mid - 8.1, mid - 4.7, mid + 4.7, mid + 8.1]
    for x0, x1, q in ((m0, mid - r, P[:2]), (mid + r, m1, P[2:])):
        v0, v1 = U(x0, x1); H = [big(s, X(m), k) for m in q]; tiles(s, v0, v1, F0 - .02, Z[PLAIN] - .02, H); s.box(v0 + .25, v1 - .25, .0, .13, k + .30, k + .46, 'HeroStone', POST)
    G = bow(s, *U(mid - r, mid + r), 1.0, 8); panes(G, k, ROW2); s.box(X(mid) - r, X(mid) + r, -.4, -.36, F0 - .02, EAVE, 'HeroPaint', (.02, .03, .04)); full = [s.at(a, 0.)] + list(G) + [s.at(c, 0.)]; k = Z[PLAIN:]
    for z in k: ribbon(full, -.36, .12, z - .02, z + 1.0, 'HeroStone', POST, .004)
    panes(np.array(full), k + 1.0, (1.45, .75), split=1); s.box(np.arange(1, 5)*(m1 - m0 - 2*r)/2/5 + a - .02, np.arange(1, 5)*(m1 - m0 - 2*r)/2/5 + a + .02, -.05, .036, k[0] + 1., EAVE, 'HeroMetal', FRAME); s.box(c - np.arange(1, 5)*(m1 - m0 - 2*r)/2/5 - .02, c - np.arange(1, 5)*(m1 - m0 - 2*r)/2/5 + .02, -.05, .036, k[0] + 1., EAVE, 'HeroMetal', FRAME)
    ribbon(full, -.36, .16, EAVE, TOP, 'HeroStone', POST*1.02, .004); b.prism([tuple(p) for p in G], F0 - .42, F0 + .026, 'HeroStone', POST, below=True); b.prism([tuple(p) for p in G], EAVE + .02, TOP - .02, 'HeroStone', POST, below=True)
    a, c = U(m1, L); tiles(s, a, c, F0 - .02, EAVE, wide=1.4); s.box(a, c, -.4, .10, EAVE, TOP - .004, 'HeroStone', POST)


def half(q):
    """One half of the long front, q = -1 left, 1 right."""
    s = Side((-W, F), (W, F)); X = lambda m: W + q*m; U = lambda a, c: tuple(sorted((X(a), X(c))))
    # the end tower: white with small windows, a wide bowed glass over a framed window
    a, c = U(38.4, W); tiles(s, a + (.402 if q < 0 else 0.), c - (.402 if q > 0 else 0.), F0 - .02, EAVE, [small(s, X(40.0), Z, w=.9)]); a, c = U(33.2, 38.4); tiles(s, a, c, F0 - .02, EAVE, [small(s, X(35.0), Z), small(s, X(37.), Z[1::2], w=.8, h=1.0)])
    a, c = U(23.4, 33.2); G = bow(s, a, c, .75, 8); panes(G, Z[1:], ROW2); s.box(a, c, -.4, -.36, F0, EAVE, 'HeroPaint', (.02, .03, .04))
    z0, z1 = F0 - .45, Z[1] + .02; s.box([a - .3, c - .55], [a + .55, c + .3], -.4, 1.30, z0, z1 + .30, 'HeroStone', POST); s.box(a + .55, c - .55, -.4, 1.297, [z0, z1 - .55], [z0 + .75, z1 + .30], 'HeroStone', POST); s.box(a - .45, c + .45, -.4, 1.48, z1 + .30, z1 + .52, 'HeroStone', POST*1.02); s.box(a + .55, c - .55, .62, .70, z0 + .75, z1 - .55, 'Glazing', NAVY*1.4, skip=(4,)); s.box(a + .55, c - .55, .0, .5, z0 + .75, z1 - .55, 'HeroPaint', (.02, .025, .03)); x = np.linspace(a + .55, c - .55, 8); s.box(x - .03, x + .03, .66, .76, z0 + .75, z1 - .55, 'HeroMetal', FRAME); s.box(a + .55, c - .55, .64, .95, z0 + 1.75, z0 + 1.93, 'HeroStone', POST*.9)
    a, c = U(21.4, 23.4); tiles(s, a, c, F0 - .02, EAVE, wide=1.0); s.box(a + .5, c - .5, .0, .35, F0 - .02, EAVE + .2, 'HeroStone', POST)
    # the round strip with its round foot
    a, c = U(16.8, 21.4); G = bow(s, a, c, 1.25, 8); panes(G, Z, ROW2); s.box(a, c, -.4, -.36, F0, EAVE, 'HeroPaint', (.02, .03, .04)); b.prism([tuple(p) for p in bow(s, a - .1, c + .1, 1.42, 8)], F0 - .7, F0 + .026, 'HeroStone', POST, below=True); b.prism([tuple(p) for p in bow(s, a - .1, c + .1, 1.40, 8)], EAVE - .02, TOP - .01, 'HeroStone', POST, below=True)
    # the step beside the middle: three rows of small windows
    o = 1.6; a, c = U(8.4, 16.8); g = Side(s.at(a, o), s.at(c, o)); x = [abs(X(m) - a) for m in (10., 12.6, 15.2)]; tiles(g, .402 if q < 0 else 0., g.L - (.402 if q > 0 else 0.), F0 + .5, EAVE, [small(g, m, Z[1:], f=.60 if i == 1 else .95) for i, m in enumerate(sorted(x))]); r = Side(s.at(c, o), s.at(c, -.38)) if q > 0 else Side(s.at(a, -.38), s.at(a, o)); tiles(r, .0, r.L, F0 + .5, EAVE, wide=1.0); p = [s.at(a, -.4), s.at(a, o), s.at(c, o), s.at(c, -.4)]; b.prism([tuple(v) for v in p], F0 + .32, F0 + .5, 'HeroStone', POST*.96, below=True)
    for a, c, o in (U(8.4, 16.8) + (1.6,), U(21.4, 23.4) + (0.,), U(33.2, 38.4) + (0.,), U(38.4, W) + (0.,)): s.box(a, c, -.4 + o*.7, o + .10, EAVE, TOP - .003*(o > 0), 'HeroStone', POST)
    a, c = U(23.4, 33.2); b.prism([tuple(p) for p in bow(s, a - .05, c + .05, .90, 8)], EAVE - .02, TOP - .012, 'HeroStone', POST, below=True)


def middle():
    """The block over the porch and the parts of the front it hides."""
    s = Side((-W, F), (W, F)); o = 3.2; a, c = W - 8.4, W + 8.4; g = Side(s.at(a, o), s.at(c, o)); tiles(g, .402, g.L - .402, F0 + .9, EAVE + 1.6, [small(g, m, Z[1:] + .2) for m in (1.9, 4.5, 8.4, 12.3, 14.9)])
    for r in (Side(s.at(a, 1.22), s.at(a, o)), Side(s.at(c, o), s.at(c, 1.22))): tiles(r, .0, r.L, F0 + .9, EAVE + 1.6, wide=1.0)
    b.prism([tuple(s.at(*p)) for p in ((a, -.4), (a, o), (c, o), (c, -.4))], F0 + .7, F0 + .9, 'HeroStone', POST*.96, below=True); g.box(-.1, g.L + .1, -3.6, .10, EAVE + 1.6, EAVE + 2.0, 'HeroStone', POST); s.box([a, c - .3], [a + .3, c], -3., 1.25, EAVE - .5, EAVE + 1.6, 'HeroStone', WHITE); s.box(a, c, -3.4, -3., EAVE - .5, EAVE + 1.6, 'HeroStone', WHITE)


def foot():
    """Two storeys of glass between white posts, set back under the towers; the porch on paired columns."""
    y = F + 1.3; s = Side((-W, y), (W, y)); L = s.L; x = np.linspace(0., L, 21); n = len(x) - 1; s.box(.45, L - .45, -.12, -.006, .25, F0 + .85, 'Glass', NAVY*.75, skip=(4,)); s.box(.45, L - .45, -1.3, -1.2, .0, F0 + .9, 'HeroPaint', (.02, .025, .03), skip=(4,)); s.box(np.maximum(x - .28, .004), np.minimum(x + .28, L - .004), -.6, .16, FOOT, F0 + .9, 'HeroStone', POST); s.box(.45, L - .45, -.5, .06, FOOT, .30, 'HeroStone', GREY*.7); s.box(.45, L - .45, -.3, .10, 4.05, 4.65, 'HeroStone', POST*.97)
    u = np.concatenate([np.linspace(a, c, 5)[1:-1] for a, c in zip(x, x[1:])]); s.box(u - .025, u + .025, -.05, .05, .3, F0 + .8, 'HeroMetal', FRAME); w = np.array([1.35, 2.7, 5.6, 6.7]); s.box(.45, L - .45, -.05, .04, w, w + .05, 'HeroMetal', FRAME)
    # sides and back of the foot
    for p, q, e in (((W, y), (W, B), 0), ((-W, B), (-W, y), 1)):
        g = Side(p, q); v = np.linspace(0., g.L, 9); g.box(v[:-1] + .3, v[1:] - .3, -.30, -.2, .3, 7.2, 'Glass', NAVY*.75, skip=(4,)); g.box(v[:-1] + .3, v[1:] - .3, -.6, -.5, .2, 7.3, 'HeroPaint', (.02, .025, .03), skip=(4,)); g.box(np.maximum(v - .3, .0), np.minimum(v + .3, g.L), -.6, .0, FOOT, F0 - .02, 'HeroStone', POST); g.box(.009, g.L - .009, -.6, -.009, [FOOT, 3.9, 7.2], [.32, 4.5, F0 - .024], 'HeroStone', POST*.98); r = np.concatenate([np.linspace(a, c, 4)[1:-1] for a, c in zip(v, v[1:])]); g.box(r - .03, r + .03, -.24, -.14, .3, 7.2, 'HeroMetal', FRAME); g.box(.3, g.L - .3, -.24, -.15, [1.4, 5.6], [1.46, 5.66], 'HeroMetal', FRAME)
    # the porch
    y0 = F - 3.3; X = (-15.2, -9.6, -4.6, 4.6, 9.6, 15.2); a = np.arange(16)*tau/16
    for m in X:
        for d in (-.55, .55): b.prism([(m + d + .36*cos(v), y0 + .75 + .36*sin(v)) for v in a], .12, 4.05, 'HeroStone', POST); b.prism([(m + d + .46*cos(v), y0 + .75 + .46*sin(v)) for v in a], .10, .42, 'HeroStone', POST*.97); b.prism([(m + d + .45*cos(v), y0 + .75 + .45*sin(v)) for v in a], 3.84, 4.06, 'HeroStone', POST, below=True)
        b.box(m - 1.1, m + 1.1, y0 + .1, y0 + 1.4, FOOT, .12, 'HeroStone', GREY)
    q = np.linspace(pi, tau, 13); P = np.array([(-16.4, y + .3), (-16.4, y0), (-5.2, y0)] + [(4.6*cos(v), y0 + .1 + 2.7*sin(v)) for v in q[1:-1]] + [(5.2, y0), (16.4, y0), (16.4, y + .3)])
    ribbon(P, -.9, .0, 4.04, 4.55, 'HeroStone', POST*.98, .003); ribbon(P, -.9, .14, 4.55, 5.05, 'HeroStone', POST, .003); ribbon(P, -.9, .30, 5.05, 5.22, 'HeroStone', POST*1.02, .003); ribbon(P, -.9, .42, 5.22, 5.42, 'HeroStone', POST*1.02, .003); b.prism([tuple(p) for p in P + np.array([0., .4])*(P[:, 1:] < y - 1.)], 4.35, 4.6, 'HeroStone', POST*.85, below=True)
    k = np.arange(3); b.box(-17. - .32*k, 17. + .32*k, y0 - .5 - .32*k, y + .1, FOOT, .10 - .10*k, 'HeroStep', np.outer(1 - .03*k, GREY*.95)); q = np.linspace(pi, tau, 13)
    for j in range(2): b.prism([((4.9 + .32*j)*cos(v), y0 - .3 + (2.9 + .32*j)*sin(v)) for v in q], FOOT, .096 - .10*j, 'HeroStep', GREY*(.94 - .03*j))
    # the doors in the middle
    b.box(-3.4, 3.4, y - .30, y - .02, .1, 3.3, 'HeroMetal', FRAME*.8); b.box([-3.2, -1.55, .1, 1.75], [-1.75, -.1, 1.55, 3.2], y - .33, y - .28, .3, 3.1, 'Glass', NAVY*.6); b.box([-.32, .22], [-.22, .32], y - .42, y - .36, 1.1, 1.6, 'HeroMetal', (.6, .6, .6))


def back():
    for q in (-1, 1):
        s = Side((q*W, B), (q*IN, B)) if q > 0 else Side((-IN, B), (-W, B)); L = s.L; k = Z[:11]; H = [big(s, m, k) for m in (3.2, 7.2, L - 7.2, L - 3.2)]; tiles(s, .402 if q > 0 else 0., L - (.402 if q < 0 else 0.), F0 - .02, LOWTOP - .8, H + [small(s, L/2, k)]); s.box(.0, L, -.4, .10, LOWTOP - .806, LOWTOP - .004, 'HeroStone', POST); s.box(.005, L - .005, -.4, -.005, FOOT, F0 - .026, 'HeroStone', POST*.9); s.box(1., L - 1., .0, .13, k + .30, k + .46, 'HeroStone', POST)
        s = Side((IN, B), (IN, MID)) if q > 0 else Side((-IN, MID), (-IN, B)); L = s.L; H = [small(s, m, k) for m in (3., 7., 11., 15.)]; tiles(s, .402 if q > 0 else 0., L - (.402 if q < 0 else 0.), FOOT, LOWTOP - .8, H, wide=1.8); s.box(.0, L, -.4, .10, LOWTOP - .8, LOWTOP - .008, 'HeroStone', POST)
        s = Side((W, B - SPLIT), (IN, B - SPLIT)) if q > 0 else Side((-IN, B - SPLIT), (-W, B - SPLIT)); s.box(.005, s.L - .005, -.4, -.004, LOWTOP - 1.2, TOP - .01, 'HeroStone', WHITE*.97)
        s = Side((IN, B - SPLIT), (IN, MID)) if q > 0 else Side((-IN, MID), (-IN, B - SPLIT)); s.box(.0, s.L, -.4, -.003, LOWTOP - .9, TOP - .016, 'HeroStone', WHITE*.96); b.prism([(q*(IN + .3), B - SPLIT - .3), (q*(IN + .3), B - .3), (q*(W - .3), B - .3), (q*(W - .3), B - SPLIT - .3)][::-q], LOWTOP - .55, LOWTOP - .35, 'HeroRoof', (.36, .36, .35))
    s = Side((IN, MID), (-IN, MID)); H = [small(s, m, Z) for m in np.arange(2.5, s.L - 1., 4.14)]; tiles(s, .0, s.L, FOOT, EAVE, H, wide=2.0); s.box(.0, s.L, -.4, .10, EAVE, TOP - .02, 'HeroStone', POST)
    b.box(-W + .3, W - .3, F + .3, MID - .3, EAVE + .1, EAVE + .3, 'HeroRoof', (.36, .36, .35)); b.box([-W + .3, IN + .3], [-IN - .3, W - .3], MID - .35, B - SPLIT - .3, EAVE + .1, EAVE + .297, 'HeroRoof', (.36, .36, .35)); b.box([-34., 26., -5.], [-26., 34., 5.], [-14., -14., -13.], [-7., -7., -7.], EAVE + .2, [TOP + 2.6, TOP + 2.6, TOP + 3.4], 'HeroStone', WHITE*.95); b.box([-34.2, 25.8, -5.2], [-25.8, 34.2, 5.2], [-14.2, -14.2, -13.2], [-6.8, -6.8, -6.8], [TOP + 2.6, TOP + 2.6, TOP + 3.4], [TOP + 2.8, TOP + 2.8, TOP + 3.6], 'HeroStone', POST)


def lay(): t.dice = np.random.default_rng(101); t.STONE = WHITE; end(Side((-W, B), (-W, F)), False); end(Side((W, F), (W, B)), True); half(-1); half(1); middle(); foot(); back()


def hull():
    mason.hull.clear(); mason.hull_box(-W, W, F, MID, F0 - .4, TOP); mason.hull_box(-W, W, F + 1.3, MID, FOOT, F0 - .4)
    for q in (-1, 1): a, c = sorted((q*IN, q*W)); mason.hull_box(a, c, MID, B - SPLIT, FOOT, TOP); mason.hull_box(a, c, B - SPLIT, B, FOOT, LOWTOP); mason.hull_box(*sorted((q*8.4, q*16.8)), F - 1.6, F, F0 + .3, TOP); [mason.hull_box(m - 1., m + 1., F - 3.1, F - 2., FOOT, 4.2) for m in (q*4.6, q*9.6, q*15.2)]; mason.hull_box(*sorted((q*(W - .1), q*(W + 1.))), B - SPLIT - 15., B - SPLIT - 9., F0, TOP); mason.hull_box(*sorted((q*23.1, q*33.5)), F - 1.4, F, F0 - .45, F0 + 3.8)
    mason.hull_box(-8.4, 8.4, F - 3.2, F, F0 + .7, EAVE + 2.); mason.hull_box(-16.6, 16.6, F - 3.6, F + 1.3, 4.1, 5.4); mason.hull_prism([(4.8*cos(v), F - 3.2 + 2.8*sin(v)) for v in np.linspace(pi, tau, 7)], 4.1, 5.4); mason.hull_box(-5., 5., -13., -7., TOP, TOP + 3.6)
