"""Parts of the blocks of flats: walls of pale plates with windows, balconies and open corners, ledges, steep brown roofs with round windows, a small dome.
A house is its outline, side by side; each side is a row of pieces, each piece a few columns of windows. x right, y back, z up; walk with the street to the right."""
import numpy as np
from math import sin, cos, pi, tau, hypot, atan2
import mason as m, painted as P, hotel as H, blockhouse as b, carve as c, metalroof as R

# --- heights --------------------------------------------------------------------------------------------------------------------------------------------------------------
S, B1, F1 = 3.55, 9.0, 4.85                     # a storey, the ledge over the two tall lower storeys, the floor of the second of them
def fl(k): return 0. if k == 0 else F1 if k == 1 else B1 + S*(k - 2)

# --- colours, light sent back, linear (README.md) ----------------------------------------------------------------------------------------------------------------------------
PLATE, STONE, FOOTWALL = np.array([.565, .492, .345]), np.array([.490, .400, .255]), np.array([.390, .325, .245])
BASE = np.array([.545, .440, .275])          # the coursed stone of the two lower storeys
ROOF, WOOD, IRON, TAR = np.array([.168, .100, .058]), np.array([.085, .036, .026]), np.array([.020, .019, .018]), np.array([.10, .098, .095])
WALL, ANY = 'HeroPlaster', list(range(28))


def bars(C, size, tone=STONE, mat='HeroStone'):
    """Many plain boxes with sharp edges, 12 triangles each. C: middles, size: one or many."""
    C = np.atleast_2d(np.array(C, float)); n = len(C); h = np.broadcast_to(np.array(size, float), (n, 3))/2; V, N, F, UV = [], [], [], []; o = 0; shift = b.dice.random((n, 2))*3
    for ax in range(3):
        i, j = [q for q in range(3) if q != ax]
        for s in (-1, 1):
            q = np.zeros((4, 3)); q[:, ax] = s; q[:, i] = (-1, 1, 1, -1); q[:, j] = (-1, -1, 1, 1); v = C[:, None] + h[:, None]*q[None]; nn = np.zeros(3); nn[ax] = s
            V.append(v.reshape(-1, 3)); N.append(np.tile(nn, (4*n, 1))); F.append(m.quads(n) + o); o += 4*n; UV.append(((v[..., [i, j]] + shift[:, None])/m.TILE).reshape(-1, 2))
    m.put(mat, np.concatenate(V), np.concatenate(N), np.concatenate(F), np.concatenate(UV), tone)


def bar(u0, u1, d0, d1, z0, z1, tone=STONE, mat='HeroStone'): bars([((u0 + u1)/2, (d0 + d1)/2, (z0 + z1)/2)], (abs(u1 - u0), abs(d1 - d0), abs(z1 - z0)), tone, mat)


def shade(t, w=.05): return np.asarray(t)*b.dice.uniform(1 - w, 1 + w)


def field(L, z0, z1, cells, tone=PLATE, drips=(), course=1.15, length=(1.3, 2.3)):
    """The wall of one piece between two heights, in the axes of the wall. A window that crosses the line is cut out of both parts and laid once."""
    low = lambda x: min(k[1] for k in x.hole); use = [x for x in cells if low(x) < z1 - 1e-6 and max(k[1] for k in x.hole) > z0 + 1e-6]
    m.wall(0, L, z0, z1, 0., [x.hole for x in use], list(drips), mat=WALL, bevel=.005, course=course, length=length, tint=np.asarray(tone)/b.STONE)
    for x in use:
        if low(x) >= z0 - 1e-6: x.lay()


# --- windows ---------------------------------------------------------------------------------------------------------------------------------------------------------------------
def arch(u, w, z0, z1, n=9):
    """A window with a round head."""
    r = w/2; return [(u - r, z0), (u + r, z0)] + [(u + r*cos(a), z1 - r + r*sin(a)) for a in np.linspace(0, pi, n)]


def pane(p, cols=(.5,), bar_=(.74,), deep=.20, tone=PLATE, kind=ANY):
    """Hole with its cut edge and a red-brown frame."""
    m.around(m.grow(p, -.003), [(0, -deep - .10), (0, .003), (.03, .003), (.034, -.03)], 0., mat=WALL, skip_foot=False, tone=np.asarray(tone)*.93, stone=9.); m.flat([tuple(x) for x in m.grow(p, .03)], -deep - .095, 'HeroStone', b.DARK)
    m.window(p, -deep, cols, bar_, .085, .065, WOOD*H.dice.uniform(.8, 1.3), kind, .06)


def sill(u, w, z, out=.13): bar(u - w/2, u + w/2, -.02, out, z - .10, z, shade(STONE)); bar(u - w/2 + .06, u + w/2 - .06, -.02, out*.55, z - .19, z - .10, shade(STONE))


def ring(u, w, zs, wide=.16, out=.07, tone=None, n=10):
    """A stone edge round the head of a round window, down to its foot."""
    w, zs, wide = w + .04, (zs[0], zs[1] + .02), wide - .02          # a little wider than the hole, so that no two faces lie in one plane
    p = arch(u, w, *zs, n)[2:]; line = [(u + w/2, zs[0])] + p + [(u - w/2, zs[0])]; t = shade(STONE) if tone is None else tone
    q = [np.array(line)]; e = np.array(line); g = np.array([(x + (wide if x > u + 1e-6 else -wide if x < u - 1e-6 else 0)*(1. if z < zs[1] - w/2 + 1e-6 else abs(x - u)/(w/2)), z + (wide*(z - (zs[1] - w/2))/(w/2) if z > zs[1] - w/2 else 0)) for x, z in line]); k = len(e) - 1
    V = np.concatenate([e, g]); f = [[i, i + k + 1, i + k + 2] for i in range(k)] + [[i, i + k + 2, i + 1] for i in range(k)]
    m.put('HeroStone', [(x, out, z) for x, z in V], [(0, 1., 0)]*len(V), f, V/m.TILE, t)
    for a, s in ((g, 1.), (e, -1.)):
        d = np.diff(a, axis=0); nn = s*np.stack([d[:, 1], -d[:, 0]], 1)/np.linalg.norm(d, axis=1)[:, None]
        W = np.stack([np.stack([a[:-1, 0], np.full(k, out), a[:-1, 1]], 1), np.stack([a[1:, 0], np.full(k, out), a[1:, 1]], 1), np.stack([a[1:, 0], np.full(k, -.02), a[1:, 1]], 1), np.stack([a[:-1, 0], np.full(k, -.02), a[:-1, 1]], 1)], 1)
        m.put('HeroStone', W.reshape(-1, 3), np.repeat(np.stack([nn[:, 0], np.zeros(k), nn[:, 1]], 1), 4, 0), m.quads(k), W[..., [1, 2]].reshape(-1, 2)/m.TILE, t*.96)


def hood(u, w, z, kind):
    """Over a window: a flat ledge, a pointed or a curved one, with a small keystone."""
    t = shade(STONE); a = w/2 + .22; bar(u - a, u + a, -.02, .20, z + .19, z + .30, t); bars([(u - a + .12, .05, z + .06), (u + a - .12, .05, z + .06)], (.13, .14, .28), t*.96)
    if kind == 'flat': bar(u - .11, u + .11, -.02, .13, z, z + .22, t); return
    top = [(u + x, z + .30 + h) for x, h in (((-a, 0.), (a, 0.), (0., .34)) if kind == 'point' else [(-a, 0.), (a, 0.)] + [(a*cos(q), .30*sin(q)) for q in np.linspace(.35, pi - .35, 6)])]
    m.solid(top, -.02, .12, tone=t); bar(u - .14, u + .14, -.02, .10, z + .02, z + .20, t)


def garland(u, w, z):
    """A small plate with a bow of leaves, under a window."""
    t = shade(STONE); bar(u - w/2, u + w/2, -.02, .035, z - .55, z - .20, t*.98); q = np.linspace(-.36, .36, 6)*w; m.tube([(u + x, .05, z - .27 - .17*(1 - (2*x/w/.72)**2)) for x in q], .035, 5, 'HeroStone', t*1.04); bars([(u, .055, z - .30)], (.12, .05, .10), t*1.04)


def tub(u, w, z, out=.80, deep=.34):
    """A balcony like a stone chest on two brackets. deep: how far it hangs below its floor."""
    t = shade(STONE, .06); g = lambda x0, x1, d1, z0, z1, k=1.: bar(u + x0, u + x1, -.02, d1, z0, z1, t*k); h = w/2; y = z - deep; g(-h, h, out, y, z + .62); g(-h - .06, h + .06, out + .06, z + .62, z + .72, 1.04); g(-h - .05, h + .05, out + .05, y - .10, y, .97)
    bar(u - h + .14, u + h - .14, out - .01, out + .025, z - deep*.6 + .08, z + .50, t*.95); m.tube([(u + x*w, out + .045, z + .34 - .16*(1 - (x/.26)**2)) for x in np.linspace(-.26, .26, 6)], .028, 5, 'HeroStone', t*1.05)
    for s in (-1, 1): x = u + s*(h - .22); H.side_view([(-.02, y - .30), (.10, y - .29), (out*.45, y - .22), (out*.92, y - .16), (out*.92, y - .10), (-.02, y - .10)], x - .10, x + .10, t*.92)


def iron(line, z, high=.98):
    """A wrought rail along points (u, d): rods, a row of rings, scrolls."""
    line = [tuple(map(float, q)) for q in line]
    for h, r in ((high, .026), (high - .16, .012), (.09, .014)): m.tube([(x, d, z + h) for x, d in line], r, 5, 'HeroPaint', IRON)
    for (x0, d0), (x1, d1) in zip(line, line[1:]):
        L = hypot(x1 - x0, d1 - d0); n = max(2, round(L/.15)); q = (np.arange(n) + .5)/n; C = np.stack([x0 + (x1 - x0)*q, d0 + (d1 - d0)*q, np.full(n, z + .45)], 1); bars(C, (.016, .016, .74), IRON, 'HeroPaint'); k = max(1, round(L/.62)); e = np.array([(x1 - x0)/L, (d1 - d0)/L])
        for i in range(k):
            s = (i + .5)/k; x, d = x0 + (x1 - x0)*s, d0 + (d1 - d0)*s
            for v, r in ((.60, .13), (.28, .13)): m.tube([(x + e[0]*r*cos(a), d + e[1]*r*cos(a), z + v + r*sin(a)) for a in np.linspace(0, tau, 9)], .013, 4, 'HeroPaint', IRON)


def balusters(line, z, high=.92):
    """A stone rail with small turned posts along points (u, d)."""
    t = shade(STONE)
    for i, ((x0, d0), (x1, d1)) in enumerate(zip(line, line[1:])):
        L = hypot(x1 - x0, d1 - d0); n = max(2, round(L/.27)); q = (np.arange(n) + .5)/n; m.turned(x0 + (x1 - x0)*q, d0 + (d1 - d0)*q, [(.055, z + .10), (.075, z + .24), (.040, z + .52), (.060, z + high - .14)], 6, False, 'HeroStone', t)
        e = np.array([(x1 - x0)/L, (d1 - d0)/L]); g = np.array([-e[1], e[0]])
        for lo, hi, w in ((.012*(i % 2), .10 + .012*(i % 2), .10), (high - .14 + .012*(i % 2), high + .012*(i % 2), .12)):
            V = [(x0 + s*e[0]*L + k*g[0]*w, d0 + s*e[1]*L + k*g[1]*w, z + h) for h in (lo, hi) for s, k in ((0, -1), (1, -1), (1, 1), (0, 1))]; mid = np.mean(V, 0)
            for f in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)): Q = np.array([V[i] for i in f]); nn = np.cross(Q[1] - Q[0], Q[2] - Q[0]); nn = nn/np.linalg.norm(nn); nn = nn if nn@(Q.mean(0) - mid) > 0 else -nn; m.put('HeroStone', Q, [nn]*4, m.quads(1), np.array([(0, 0), (L, 0), (L, .15), (0, .15)])/m.TILE, t)


def recess(u, w, z0, z1, deep=1.55, tone=PLATE, door=None):
    """The open room behind an opening: floor, sides, ceiling, back wall with a tall glass door."""
    a, e, t = u - w/2, u + w/2, np.asarray(tone)*shade([1., 1., 1.], .04); q = lambda V, n, k: m.put(WALL, V, [n]*4, m.quads(1), np.array([(0, 0), (deep, 0), (deep, z1 - z0), (0, z1 - z0)])/m.TILE, t*k)
    q([(a, 0, z0), (a, -deep, z0), (a, -deep, z1), (a, 0, z1)], (1., 0, 0), .92); q([(e, 0, z0), (e, -deep, z0), (e, -deep, z1), (e, 0, z1)], (-1., 0, 0), .92); q([(a, 0, z1), (e, 0, z1), (e, -deep, z1), (a, -deep, z1)], (0, 0, -1.), .90); q([(a, 0, z0), (e, 0, z0), (e, -deep, z0), (a, -deep, z0)], (0, 0, 1.), .62); q([(a, -deep, z0), (e, -deep, z0), (e, -deep, z1), (a, -deep, z1)], (0, 1., 0), .95)
    dw = min(w - .5, b.dice.choice([1.0, 1.7])) if door is None else door; x = u + b.dice.uniform(-.5, .5)*(w - .4 - dw); m.window(H.rect(x, dw, z0 + .03, min(z1 - .25, z0 + 2.45)), -deep + .105, (.5,) if dw > 1.2 else (), (.80,), .07, .05, WOOD*H.dice.uniform(.8, 1.3), ANY, .08)


def loggia(u, w, k, rail=True, top=None):
    z0, z1 = fl(k) + .07, fl(k + 1) - .50 if top is None else top; p = H.rect(u, w, z0, z1)
    def lay():
        recess(u, w, z0, z1, tone=PLATE*.68 if k > 1 else FOOTWALL*.8)
        if rail and k: (iron if (k == 1 or k > 4) else balusters)([(u - w/2, -.12), (u + w/2, -.12)], z0)
    return H.Cell(p, lay)


# --- columns of windows, storey by storey --------------------------------------------------------------------------------------------------------------------------------------------
def column(kind, u, k, top, foot='plain'):
    """The openings of one column on storey k. kinds: w window, W wide window, n narrow window, b window with a balcony, l open loggia (L wide, k narrow, d with a street door under it). top: the last full storey."""
    if kind in 'lLdk': return [loggia(u, {'L': 3.0, 'k': 2.0}.get(kind, 2.35), k)] if k else [door(u)] if kind == 'd' else [shop(u, 1.9)]
    w = {'w': 1.28, 'W': 1.65, 'n': .74, 'b': 1.30}[kind]
    if k == 0: return [shop(u, w + .18)]
    if k == 1:
        round_ = foot == 'round'; z = (F1 + .40, F1 + 3.10); p = arch(u, w + .10, *z) if round_ else H.rect(u, w + .10, *z)
        def lay(): pane(p, bar_=(.30, .68), tone=FOOTWALL); (ring(u, w + .10, z, .24, .10) if round_ else edge(u, w + .10, *z)); sill(u, w + .62, z[0]); garland(u, w + .1, z[0])
        return [H.Cell(p, lay)]
    z = (fl(k) + .84, fl(k) + 2.68); head = k == top and kind in 'wW' and top > 6; p = arch(u, w, *z) if head else H.rect(u, w, *z)
    def lay():
        pane(p, cols=(.5,) if w > 1 else ())
        if kind == 'b': tub(u, w + .92, fl(k) + .10, deep=.34 if k > 2 else .02); bar(u - w/2 - .16, u + w/2 + .16, -.02, .07, z[1], z[1] + .14); return
        sill(u, w + (.52 if w > 1 else .3), z[0])
        if w < 1: bar(u - w/2 - .08, u + w/2 + .08, -.02, .06, z[1] + .02, z[1] + .14); return
        if head: ring(u, w, z, .17, .08); garland(u, w + .2, z[0] - .08)
        else: bars([(u - w/2 - .09, .015, sum(z)/2), (u + w/2 + .09, .015, sum(z)/2)], (.13, .07, z[1] - z[0] - .004), shade(STONE))
        if head: pass
        elif k >= 5: hood(u, w, z[1], ('point', 'curve')[(k + (kind == 'W')) % 2])
        else: hood(u, w, z[1], 'flat')
    return [H.Cell(p, lay)]


def edge(u, w, z0, z1, wide=.20, out=.09):
    """A flat stone frame."""
    t = shade(STONE); bars([(u - w/2 - wide/2, out/2 - .01, (z0 + z1)/2), (u + w/2 + wide/2, out/2 - .01, (z0 + z1)/2)], (wide, out + .02, z1 - z0), t); bar(u - w/2 - wide - .06, u + w/2 + wide + .06, -.02, out + .05, z1, z1 + .22, t); bar(u - .12, u + .12, -.02, out + .09, z1 - .02, z1 + .30, t*1.03)


def shop(u, w, z=(.75, 3.45)):
    p = H.rect(u, w, *z)
    def lay(): pane(p, bar_=(.78,), tone=FOOTWALL, cols=(.5,) if w < 2 else (.33, .67)); edge(u, w, *z); sill(u, w + .55, z[0]); garland(u, w*.8, F1 - .28)
    return H.Cell(p, lay)


def door(u, w=1.5, z1=3.3):
    p = H.rect(u, w, .03, z1)
    def lay():
        pane(p, cols=(.5,), bar_=(.72,), tone=FOOTWALL, kind=list(range(28, 32)), deep=.30); edge(u, w, .03, z1, .24, .12); bar(u - w/2 - .5, u + w/2 + .5, -.31, 1.0, -3., .03, STONE*.8); bar(u - w/2 - .5, u + w/2 + .5, .9, 1.45, -3., -.13, STONE*.76)
        for s in (-1, 1): iron([(u + s*(w/2 + .42), .15), (u + s*(w/2 + .42), .98)], .03, .9)
    return H.Cell(p, lay)


def great(u, w=2.9):
    """One round-headed window of the second storey over a shop front, both in a stone frame."""
    z = (F1 + .30, F1 + 3.25); p, q = arch(u, w, *z, 13), H.rect(u, w, .30, 3.75)
    def a(): pane(p, (.25, .5, .75), (.30, .62), .30, FOOTWALL); ring(u, w, z, .34, .13, n=14); sill(u, w + .9, z[0]); bar(u - .20, u + .20, -.02, .24, z[1] - .10, z[1] + .52, STONE)
    def e(): pane(q, (.33, .67), (.74,), .30, FOOTWALL); edge(u, w, .30, 3.75, .26, .10); garland(u, w*.8, F1 + .18)
    return [H.Cell(p, a), H.Cell(q, e)]


def gate(u, w=5.4, top=14.7):
    """The great round-headed glass of the entrance hall, four storeys high."""
    p = arch(u, w, .10, top, 17); n = 6
    def lay(): pane(p, tuple((i + 1)/n for i in range(n - 1)), tuple(.24 + i*.0845 for i in range(9)), .45, STONE, [0, 1, 2, 3, 5, 8, 9]); ring(u, w, (.10, top), .42, .16, n=18); bar(u - .30, u + .30, -.02, .34, top - .15, top + .75, STONE); bar(u - w/2 - .6, u + w/2 + .6, -.5, 1.3, -3., .10, STONE*.8); bar(u - w/2 - .6, u + w/2 + .6, 1.2, 1.7, -3., -.06, STONE*.76)
    return H.Cell(p, lay)


def slim(u, w=2.0, top=8.1):
    p = arch(u, w, .30, top, 11)
    def lay(): pane(p, (.33, .67), (.12, .24, .36, .48, .60, .72, .84), .30, STONE); ring(u, w, (.30, top), .30, .12, n=12); bars([(u - w/2 - .20, .06, 3.3), (u + w/2 + .20, .06, 3.3)], (.34, .16, 6.0), STONE*.95); bar(u - .16, u + .16, -.02, .22, top - .08, top + .42, STONE); iron([(u - w/2, .06), (u + w/2, .06)], .30, .9)
    return H.Cell(p, lay)


# --- one side of a house ------------------------------------------------------------------------------------------------------------------------------------------------------------------
class Piece:
    """width; cols: [(kind, u from the middle)] or a function of the storey; out: how far it stands out; top: its last full storey; foot: 'round' heads, 'great' (one great window) or 'plain'; quoin: cut blocks at its edges up to the second ledge;
    post: flat pilasters above; attic: windows of the raised wall over the ledge; bay: a five-sided bay from the third storey on."""
    def __init__(s, w, cols=(), out=0., top=9, foot='plain', quoin=False, post=False, attic=0, bay=False, extra=(), low=None, lid=False): s.__dict__.update(w=w, cols=cols, out=out, top=top, foot=foot, quoin=quoin, post=post, attic=attic, bay=bay, extra=extra, low=low, lid=lid)


def pin(p, t, n, u, o): return (float(p[0] + t[0]*u + n[0]*o), float(p[1] + t[1]*u + n[1]*o))


def lay_out(faces):
    """Puts the pieces on their sides. Returns the outline above and below the first ledge, and the list of (piece, a, b, side)."""
    up, low, L = [], [], []
    def add(P_, q):
        if not P_ or hypot(P_[-1][0] - q[0], P_[-1][1] - q[1]) > 1e-4: P_.append(q)
    for i, (p, q, pieces) in enumerate(faces):
        if isinstance(pieces, dict): [add(up, v) for v in pieces['arc']]; [add(low, v) for v in pieces['foot']]; L.append((None, tuple(pieces['arc'][0]), tuple(pieces['arc'][-1]), i)); continue
        p, q = np.array(p, float), np.array(q, float); l = np.linalg.norm(q - p); t = (q - p)/l; n = np.array([t[1], -t[0]]); k = l/sum(x.w for x in pieces); u = 0.
        for x in pieces:
            w = x.w*k; a, e = pin(p, t, n, u, x.out), pin(p, t, n, u + w, x.out); L.append((x, a, e, i)); add(low, a); add(low, e); add(up, a)
            if x.bay: s, o = 1.15, 1.15; [add(up, pin(p, t, n, u + g, x.out + h)) for g, h in ((.25, 0.), (.25 + s, o), (w - .25 - s, o), (w - .25, 0.))]
            add(up, e); u += w
    for P_ in (up, low):
        if hypot(P_[0][0] - P_[-1][0], P_[0][1] - P_[-1][1]) < 1e-4: P_.pop()
    return up, low, L


DRY = lambda L, top: [(0, L, B1 - .45, .22, 1.3), (0, L, fl(5) - .4, .20, 1.3), (0, L, fl(top + 1) - .75, .24, 1.6)]


def build(faces, belts=(5,), stone_foot=()):
    """All walls. stone_foot: sides whose two lower storeys are of pale stone, not of darker plaster."""
    up, low, L = lay_out(faces); n = len(L)
    for i, (x, a, e, side) in enumerate(L):
        if x is None: continue
        l = b.wide(a, e); top = fl(x.top + 1) - .02; cells = [cell for k in range(0, x.top + 1) for cell in columns(x, k, l)] + list(x.extra); foot = BASE if side in stone_foot else FOOTWALL; plate = PLATE*getattr(x, 'hue', 1.)
        with P.side(a, e):
            field(l, -3., .55, cells, STONE*.86, DRY(l, x.top), .62, (.9, 1.5)); field(l, .55, B1 - .30, cells, foot, DRY(l, x.top), .58 if side in stone_foot else 1.1, (.8, 1.5) if side in stone_foot else (1.4, 2.4))
            if not x.bay: field(l, B1 - .30, top, cells, plate, DRY(l, x.top))
            for u, v in ((.002, .09), (l - .002, l - .09)):          # a slanted strip behind each corner: one could look in through the groove between two plates
                nn = np.array([-.04 if u < 1 else .04, .088, 0.]); m.put(WALL, [(u, -.058, -3.), (v, -.018, -3.), (v, -.018, top - .03), (u, -.058, top - .03)], [nn/np.linalg.norm(nn)]*4, m.quads(1), np.array([(0, 0), (.1, 0), (.1, top), (0, top)])/m.TILE, foot*.5)
            if x.quoin:
                for s in (.32, l - .32): z = np.arange(.62, fl(5) - .55, .47); z = z[(z < B1 - .75) | (z > B1 + .1)]; bars(np.stack([np.full(len(z), s) + (np.arange(len(z)) % 2)*(.06 if s < 1 else -.06), np.full(len(z), .03), z + .21], 1), (.62, .10, .41), STONE*1.02)
            if x.post:
                for s in (.27, l - .27): post(s, B1 + .12 if not x.quoin else fl(5) + .10, top - .7); (post(s, .60, B1 - .55, .10) if not x.quoin else None)
        if x.bay: bay_walls(x, a, e, l, top)
        after = L[(i + 1) % n]                               # the short wall where one piece stands out from the next
        if after[0] is not None and hypot(e[0] - after[1][0], e[1] - after[1][1]) > .01: step(e, after[1], min(x, after[0], key=lambda q: q.out), max(x, after[0], key=lambda q: q.out), foot)
        elif after[0] is not None and after[3] == side:
            with P.side(a, e): bar(l - .08, l + .08, -.08, -.045, -3., fl(min(x.top, after[0].top) + 1) - .05, foot*.5, WALL)          # one could look in through the groove between two plates
        with P.side(a, e):
            if x.attic: attic(x, l, fl(x.top + 1), deep=x.lid or 3.6)
    plinth(low, L); belt(up, L)
    for k in belts: ledge(up, fl(k), .62)
    return up, low, L


def columns(x, k, l):
    if x.bay and k >= 2: return []
    if k < 2 and x.low is not None: return x.low(k)
    cols = x.cols(k) if callable(x.cols) else x.cols
    if x.foot == 'great' and k < 2: return great(l/2) if k == 0 else []
    return [cell for kind, u in cols for cell in column(kind, l/2 + u, k, x.top, x.foot)]


def post(u, z0, z1, out=.09, w=.46):
    t = shade(STONE); bar(u - w/2, u + w/2, -.05, out, z0 + .02, z1 - .02, PLATE*1.02, WALL); bar(u - w/2 - .05, u + w/2 + .05, -.02, out + .05, z0, z0 + .32, t); bar(u - w/2 - .05, u + w/2 + .05, -.02, out + .06, z1 - .42, z1 - .30, t); bar(u - w/2 - .03, u + w/2 + .03, -.02, out + .03, z1 - .30, z1, t)


def step(p, q, near, far, foot):
    l = b.wide(p, q)
    with P.side(p, q): field(l, -3., .55, (), STONE*.86, (), .62); field(l, .55, B1 - .30, (), foot, ()); field(l, B1 - .30, fl(max(near.top, far.top) + 1) - .02, (), PLATE, ())


def bay_walls(x, a, e, l, top):
    """The five-sided bay: two wide windows in front, a narrow one in each slant; a coffered foot under it."""
    a, e = np.array(a), np.array(e); t = (e - a)/l; n = np.array([t[1], -t[0]]); Q = [pin(a, t, n, u, o) for u, o in ((0., 0.), (.25, 0.), (1.40, 1.15), (l - 1.40, 1.15), (l - .25, 0.), (l, 0.))]
    for i, (p, q) in enumerate(zip(Q, Q[1:])):
        w = b.wide(p, q); cells = [cell for k in range(2, x.top + 1) for kind, u in ({1: [('n', 0.)], 3: [('n', 0.)], 2: x.cols}.get(i, [])) for cell in column(kind, w/2 + u, k, 0)]
        with P.side(p, q): field(w, B1 - (.30 if i in (0, 4) else .70), top, cells, PLATE, DRY(w, x.top)); [post(s, B1 + .12, top - .7, .06, .24) for s in ((.13, w - .13) if i == 2 else ())]
    P.deck(Q[1:5], B1 - .70, STONE*.8, 'HeroStone', up=False)
    with P.side(tuple(a), tuple(e)):
        for u in (1.5, l - 1.5): H.side_view([(-.02, B1 - 1.9), (.16, B1 - 1.85), (.30, B1 - 1.45), (.75, B1 - .99), (1.0, B1 - .92), (1.0, B1 - .69), (-.02, B1 - .69)], u - .17, u + .17, STONE*.95)


# --- ledges ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def cuts(L, level):
    """Where a great window breaks the ledge: spots on the outline."""
    G = []
    for x, a, e, _ in L:
        for g in (x.extra if x else ()):
            z = [q[1] for q in g.hole]
            if min(z) < level < max(z): u = [q[0] for q in g.hole]; a_, e_ = np.array(a), np.array(e); t = (e_ - a_)/b.wide(a, e); G.append((tuple(a_ + t*(min(u) - .30)), tuple(a_ + t*(max(u) + .30))))
    return G


def runs(line, gaps):
    """The closed outline as open runs between the gaps."""
    if not gaps: return None
    P_, n = [np.array(p, float) for p in line], len(line); marks = []
    for j, (p, q) in enumerate(gaps):
        for s, w in ((0, np.array(p)), (1, np.array(q))):
            for i in range(n):
                a, e = P_[i], P_[(i + 1) % n]; l = np.linalg.norm(e - a); u = (w - a)@(e - a)/l
                if -1e-6 <= u <= l + 1e-6 and np.linalg.norm(a + (e - a)/l*u - w) < 1e-3: marks.append((i + u/l, s, tuple(w))); break
    marks.sort(); out = []; k = len(marks); first = next(i for i, q in enumerate(marks) if q[1] == 1)
    for j in range(k//2):
        A_, B_ = marks[(first + 2*j) % k], marks[(first + 2*j + 1) % k]; i0, i1 = A_[0], B_[0] + (n if B_[0] <= A_[0] else 0); out.append([A_[2]] + [tuple(P_[i % n]) for i in range(int(np.floor(i0)) + 1, int(np.ceil(i1)))] + [B_[2]])
    return out


def draw(line, prof, tone, gaps=(), **k):
    r = runs(line, list(gaps))
    if r is None: b.along(line, prof, True, tone=tone, **k)
    else: [b.along(q, prof, tone=tone, **k) for q in r]


def plinth(low, L):
    gaps = []
    for x, a, e, _ in L:
        if x is None: continue
        for g in list(x.extra) + [cell for cell in (x.low(0) if x.low else [])]:
            if min(q[1] for q in g.hole) < .5: u = [q[0] for q in g.hole]; a_, e_ = np.array(a), np.array(e); t = (e_ - a_)/b.wide(a, e); gaps.append((tuple(a_ + t*(min(u) - .28)), tuple(a_ + t*(max(u) + .28))))
        if x.foot == 'great': a_, e_ = np.array(a), np.array(e); l = b.wide(a, e); t = (e_ - a_)/l; gaps.append((tuple(a_ + t*(l/2 - 1.73)), tuple(a_ + t*(l/2 + 1.73))))
    draw(low, [(-.02, -3.), (.10, -3.), (.10, .46), (.05, .55), (-.02, .56)], STONE*.82, gaps, wet=.35, stone=1.5)


def belt(up, L): draw(up, [(-.02, B1 - .62), (.06, B1 - .62), (.06, B1 - .40), (.12, B1 - .34), (.12, B1 - .22), (.30, B1 - .10), (.30, B1 + .02), (.24, B1 + .06), (-.02, B1 + .10)], STONE, cuts(L, B1 - .2), wet=.30, stone=1.6)
def ledge(line, z, high, gaps=(), closed=True):
    prof = [(-.02, z - high*.62), (.05, z - high*.62), (.05, z - high*.36), (.10, z - high*.30), (.21, z - high*.10), (.21, z + .02), (-.02, z + .09)]
    draw(line, prof, STONE, gaps, wet=.28, stone=2.0) if closed else b.along(line, prof, tone=STONE, wet=.28, stone=2.)


def crown(line, z, closed=False, deep=.32):
    """The main ledge under the roof, with small blocks."""
    b.along(line, [(-.02, z - .74), (.05, z - .74), (.05, z - .50), (.11, z - .46), (.11, z - .26), (.36, z - .20), (.36, z - .06), (.44, z + .04), (.44, z + .12), (-deep, z + .16), (-deep, z - .20)], closed, tone=STONE*1.04, wet=.24, stone=2.0)
    q = [*line, line[0]] if closed else line; [P.dentils([p, e], .10, .28, z - .39, z - .25, .14, .34, tone=STONE*1.02, edge=-.24 if b.wide(p, e) > 1.4 else 0.) for p, e in zip(q, q[1:])]


ATTIC = 4.6


def attic(x, l, z, high=ATTIC, deep=3.6):
    """The wall goes on over the ledge: a block with round-headed windows before the roof."""
    n = x.attic; pitch = min(2.7, (l - 1.2)/n); wd = 1.42 if n == 2 else 1.25; cells = []
    for i in range(n): u = l/2 + (i - (n - 1)/2)*pitch; q = (z + .80, z + 3.15 + (.35 if n == 3 and i == 1 else 0.)); p = arch(u, wd, *q); cells.append(H.Cell(p, lambda p=p, u=u, q=q: (pane(p, deep=.16), ring(u, wd, q, .20, .09), sill(u, wd + .5, q[0]))))
    field(l, z + .10, z + high, cells, PLATE, [(0, l, z + high - .3, .2, 1.)]); m.solid([(0., z - .01), (l, z - .01), (l, z + high - .01), (0., z + high - .01)], -deep, -.30, WALL, PLATE*.98)
    for u, s in ((0., -1.), (l, 1.)): m.put(WALL, [(u, 0., z + .1), (u, -.30, z + .1), (u, -.30, z + high), (u, 0., z + high)], [(s, 0, 0)]*4, m.quads(1), np.array([(0, 0), (.3, 0), (.3, 4), (0, 4)])/m.TILE, PLATE)
    t = STONE*1.04; bar(-.12, l + .12, -deep - .12, .12, z + high - .34, z + high - .16, t); bar(-.30, l + .30, -deep - .3, .30, z + high - .16, z + high + .10, t); post(.25, z + .2, z + high - .34, .06, .36); post(l - .25, z + .2, z + high - .34, .06, .36)


# --- roofs --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def offs(poly, d):
    """An outline moved inwards, side by side, each side by its own amount."""
    Q = [np.array(p, float) for p in poly]; n = len(Q); out = []; d = np.broadcast_to(d, (n,))
    for i in range(n):
        a, p, e = Q[i - 1], Q[i], Q[(i + 1) % n]; t0, t1 = (p - a)/np.linalg.norm(p - a), (e - p)/np.linalg.norm(e - p); n0, n1 = np.array([-t0[1], t0[0]]), np.array([-t1[1], t1[0]]); D0, D1 = d[i - 1], d[i]; cr = t0[0]*t1[1] - t0[1]*t1[0]
        if abs(cr) < 1e-6: out.append(tuple(p + n1*D1)); continue
        out.append(tuple(np.linalg.solve(np.array([n0, n1]), np.array([n0@p + D0, n1@p + D1]))))
    return out


def steep(poly, z, free=(), rise=3.5, foot=.45, head=1.55):
    """A steep brown roof round an outline and a flat lid on it. free: sides that lean against a higher wall."""
    n = len(poly); a = offs(poly, [0. if i in free else foot for i in range(n)]); e = offs(poly, [0. if i in free else head for i in range(n)]); z0, z1 = z + .10, z + rise
    for i in range(n):
        if i in free: continue
        j = (i + 1) % n; p, t = np.array(poly[i], float), np.array(poly[j], float) - poly[i]; t = t/np.linalg.norm(t); low = min(np.array(q)@t for q in (a[i], a[j], e[i], e[j]))
        near = np.array([q@t for q in CHEEKS if abs((q - p)@(t[1], -t[0])) < 2.] or [-1e3]); starts = np.linspace(.06, .60, 28); first = max(starts, key=lambda f: round(abs((near - low - f + .31) % .62 - .31).min(), 4))          # no seam along the side of a roof window
        R.slope([(*a[i], z0), (*a[j], z0), (*e[j], z1), (*e[i], z1)], ROOF, .62, float(first))
    P.deck(e, z1 + .02, TAR, 'HeroRoof', step=2.4); edges = [i for i in range(n) if i not in free]; prof = [(-.05, z1 - .16), (.10, z1 - .14), (.20, z1 + .02), (.20, z1 + .16), (-.45, z1 + .18), (-.45, z1 - .04)]
    if not free: b.along(e, prof, True, tone=STONE, wet=.2, stone=2.2); return
    k = next(i for i in edges if (i - 1) % n in free); run = [e[k]]; i = k
    while i in edges: run.append(e[(i + 1) % n]); i = (i + 1) % n
    b.along(run, prof, tone=STONE, wet=.2, stone=2.2)


CHEEKS = []          # where the sides of the roof windows stand; the roof is laid after them


def dormer(u, z, out=0., w=1.08):
    """A round-headed window in a stone frame that stands on the ledge before the steep roof."""
    q = (z + .62, z + 2.22); d = -out - .42; t = shade(STONE, .04)*1.04; W = w + .50; shape = arch(u, W, z + .12, q[1] + .27, 9); p = arch(u, w - .12, *q)
    c.plate(shape, [p], d - .22, d, .015, tone=t, back=True); m.solid(arch(u, W - .06, z + .15, q[1] + .24, 9), d - 1.9, d - .20, tone=t*.95)
    m.window(p, d - .10, (.5,), (.62,), .05, .045, WOOD*H.dice.uniform(.8, 1.3), ANY, .05); bar(u - .10, u + .10, d - .02, d + .07, q[1] + .02, q[1] + .30, t); bar(u - W/2 - .06, u + W/2 + .06, d - .02, d + .08, z + .42, z + .54, t)


def cupola(x, y, z, r=2.65, drum=3.5, dome=2.95, foot=1.3):
    """Eight-sided little tower with open arches and a round brown roof with a spike."""
    A_ = [tau*(i + .5)/8 for i in range(8)]; pt = lambda q, a: (x + q*cos(a), y + q*sin(a)); O = [pt(r, a) for a in A_]; w = b.wide(O[0], O[1])
    b.along(offs(O, -.22), [(-.6, z - foot - .3), (0., z - foot - .3), (0., z - .10), (.10, z - .02), (.10, z + .20), (0., z + .28), (-.06, z + .34), (-.6, z + .36)], True, tone=STONE*1.03, stone=2.)
    for p, q in zip(O, O[1:] + O[:1]):
        with P.side(p, q):
            shape = H.rect(w/2, w + .01, z + .2, z + drum); g = arch(w/2, w*.50, z + .55, z + drum - .62, 9); c.plate(shape, [g], -.34, 0., .012, WALL, PLATE*1.02, back=True); ring(w/2, w*.50 + .07, (z + .55, z + drum - .62), .12, .06, n=9); post(.10, z + .28, z + drum - .1, .07, .24); bar(w/2 - w*.32, w/2 + w*.32, -.02, .08, z + .43, z + .535)
    P.deck(offs(O, .1), z + .37, STONE*.6, 'HeroStone'); P.deck(offs(O, .2), z + drum - .12, PLATE*.7, WALL, up=False)
    b.along(O, [(-.4, z + drum - .16), (.05, z + drum - .14), (.12, z + drum - .02), (.30, z + drum + .06), (.30, z + drum + .20), (-.5, z + drum + .26)], True, tone=STONE*1.04, stone=2.)
    h = z + drum + .20; m.turned(x, -y, [(r*1.03*cos(a), h + dome*sin(a)) for a in np.linspace(0, pi/2 - .10, 9)] + [(.34, h + dome + .03), (.34, h + dome + .16), (.12, h + dome + .28), (.17, h + dome + .55), (.06, h + dome + .75), (.012, h + dome + 1.9)], 24, False, 'HeroRoof', ROOF*.86)
    for a in A_: m.tube([(x + r*1.045*cos(q)*cos(a), -(y + r*1.045*cos(q)*sin(a)), h + dome*1.008*sin(q)) for q in np.linspace(.02, pi/2 - .12, 9)], .045, 5, 'HeroRoof', ROOF*.8)


# --- an open round corner --------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def quarter(p, q, corner, n=12):
    """A quarter of an ellipse from p to q that bulges to `corner`."""
    p, q, k = [np.array(v, float) for v in (p, q, corner)]; o = p + q - k; return [tuple(o + (p - o)*cos(a) + (q - o)*sin(a)) for a in np.linspace(0, pi/2, n + 1)]


def round_corner(p, q, corner, top, gaps=4):
    """Storeys of open rooms behind columns, below them a wall with shop windows. Returns its line."""
    A_ = quarter(p, q, corner, 16); k = np.r_[0, np.cumsum([b.wide(a, e) for a, e in zip(A_, A_[1:])])]; at = lambda s: tuple(np.array([np.interp(s, k, [v[i] for v in A_]) for i in (0, 1)])); V = [at(k[-1]*i/gaps) for i in range(gaps + 1)]; mid = np.array(p) + np.array(q) - np.array(corner)
    inn = lambda pts, d: [tuple(np.array(v) + (mid - np.array(v))/np.linalg.norm(mid - np.array(v))*d) for v in pts]; back = inn(V, 2.1); W = lambda v: (v[0], -v[1])
    for i, (a, e) in enumerate(zip(V, V[1:])):                                              # street level: straight walls between the columns' feet
        l = b.wide(a, e)
        with P.side(a, e): cell = [shop(l/2, min(2.1, l - 1.0), (.6, 3.55))]; field(l, -3., .55, cell, STONE*.86, (), .62); field(l, .55, F1 + .02, cell, BASE, (), .58, (.8, 1.5)); [bars([(s, .05, (F1 + .5)/2)], (.44, .16, F1 - .6), STONE) for s in ((.0, l) if i == 0 else (l,))]
    for kf in range(1, top + 1):
        z0, z1 = fl(kf), fl(kf + 1); P.deck(A_ + back[::-1], z0 + .05, STONE*.62, 'HeroStone'); P.deck(A_ + back[::-1], z1 - .46, PLATE*.88, WALL, up=False)
        for i, (a, e) in enumerate(zip(back, back[1:])):
            l = b.wide(a, e)
            with P.side(a, e): w = min(1.15, l - .6); cell = [H.Cell(H.rect(l/2, w, z0 + .10, z0 + 2.55), lambda w=w, l=l, z0=z0: pane(H.rect(l/2, w, z0 + .10, z0 + 2.55), (.5,), (.80,), .16))]; field(l, z0 - .1, z1 - .40, cell, PLATE*.97, (), 1.15)
        for a, e in ((A_[0], back[0]), (back[-1], A_[-1])):              # the cheeks
            l = b.wide(a, e)
            with P.side(a, e): field(l, z0 - .1, z1 - .40, (), PLATE*.95, (), 1.15)
        low = .68 if kf == 1 else .80 if kf == top else .47; high = -.02 if kf == top else .13; b.along(A_, [(-.42, z1 - .44), (-.42, z1 - low), (.0, z1 - low), (.0, z1 + high), (-.42, z1 + high)], tone=PLATE, mat=WALL, stone=3.)
        line = inn(A_, .20); (iron if kf > 4 else balusters)([W(v) for v in line], z0 + .05)
        for v in inn(V[1:-1], .22): r, f, g = (.17 if kf > 4 else .20), z0 + .05, z1 - low; t = shade(STONE)*1.02; bars([(v[0], -v[1], f + .06), (v[0], -v[1], g - .035)], (2*r + .14, 2*r + .14, .12), t); m.turned(v[0], -v[1], [(r + .05, f + .11), (r + .05, f + .17), (r, f + .22), (r*.86, g - .34), (r*.86 + .035, g - .33), (r*.86 + .035, g - .29), (r*.86, g - .28), (r*.88, g - .20), (r + .05, g - .09)], 14, False, 'HeroStone', t)
    b.along(A_, [(-.42, F1 - .40), (.0, F1 - .40), (.05, F1 - .2), (.05, F1 + .06), (-.42, F1 + .06)], tone=STONE, stone=2.)
    return A_


def core(poly, z, z0=-2.9, inn=2.25): b.back(poly, z0, z, inn=inn)
