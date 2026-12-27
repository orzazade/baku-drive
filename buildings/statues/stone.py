"""Plinths: cut stone as closed solids with small broken edges. Game axes: x right, y back, z up; the front is -y."""
import numpy as np
from math import sin, cos, pi, tau, radians

FOOT = -1.5


def rng(seed): return np.random.default_rng(seed)
def ngon(n, r, turn=0., flat=True):
    """Corners against the clock. r: from the middle to the sides. flat: a side, not a corner, looks to the front."""
    a = [-pi/2 + (pi/n if flat else 0) + tau*i/n + radians(turn) for i in range(n)]; q = r/cos(pi/n); return np.array([(q*cos(x), q*sin(x)) for x in a])
def rect(w, d, x=0., y=0.): return [(x - w/2, y - d/2), (x + w/2, y - d/2), (x + w/2, y + d/2), (x - w/2, y + d/2)]
def circle(r, n=64): return [(r*cos(tau*i/n - pi/2), r*sin(tau*i/n - pi/2)) for i in range(n)]


def inset(P, d):
    P = np.asarray(P, float); n = len(P); a, b = np.roll(P, 1, 0), np.roll(P, -1, 0); u, v = P - a, b - P; u /= np.linalg.norm(u, axis=1)[:, None]; v /= np.linalg.norm(v, axis=1)[:, None]; nu, nv = np.stack([-u[:, 1], u[:, 0]], 1), np.stack([-v[:, 1], v[:, 0]], 1); k = 1 + (nu*nv).sum(1); return P + (nu + nv)/np.maximum(k, .2)[:, None]*d


def chop(P, d):
    """Every upright edge broken by d."""
    P = np.asarray(P, float); a, b = np.roll(P, 1, 0), np.roll(P, -1, 0); u, v = a - P, b - P; u /= np.linalg.norm(u, axis=1)[:, None]; v /= np.linalg.norm(v, axis=1)[:, None]; return np.stack([P + u*d, P + v*d], 1).reshape(-1, 2)


def rings(p, R, mat, tone):
    """A skin over rings of equally many corners, closed below and above."""
    n = len(R[0]); V = np.concatenate([np.asarray(r, float) for r in R] + [np.mean(R[0], 0)[None], np.mean(R[-1], 0)[None]]); F = []; m = len(R)
    for j in range(m - 1):
        for i in range(n): a, b, c, d = j*n + i, j*n + (i + 1) % n, (j + 1)*n + (i + 1) % n, (j + 1)*n + i; F += [(a, b, c), (a, c, d)]
    for i in range(n): F += [(m*n, (i + 1) % n, i), (m*n + 1, (m - 1)*n + i, (m - 1)*n + (i + 1) % n)]
    p.add(V, F, mat, tone)


def prism(p, P, z0, z1, mat='Granite', tone=(1, 1, 1), edge=.012, top=None, below=False, soft=True):
    """An upright block on the outline P. top: another outline of as many corners, for a block that tapers. edge: how much its edges are broken."""
    Q = np.asarray(P if top is None else top, float); e = min(edge, (z1 - z0)*.4); a, b = (chop(P, e), chop(Q, e)) if soft and len(P) < 20 else (np.asarray(P, float), Q); L = lambda A, z: np.column_stack([A, np.full(len(A), z)]); R = ([L(inset(a, e*.7), z0), L(a, z0 + e)] if below else [L(a, z0)]) + [L(a + (b - a)*((z1 - e - z0)/(z1 - z0)), z1 - e), L(inset(b, e*.7), z1 - e*.3), L(inset(b, e*1.3), z1)]; rings(p, R, mat, tone)


def box(p, w, d, z0, z1, mat='Granite', tone=(1, 1, 1), x=0., y=0., edge=.012, below=False): prism(p, rect(w, d, x, y), z0, z1, mat, tone, edge, below=below)


def courses(p, P, z0, z1, n, mat, tone, edge=.006, top=None, seed=0, vary=.05):
    """A shaft of n stones one on another with fine joints."""
    r = rng(seed); P = np.asarray(P, float); Q = P if top is None else np.asarray(top, float); h = (z1 - z0)/n
    for i in range(n): t = np.asarray(tone)*(1 + (r.random() - .5)*2*vary); prism(p, P + (Q - P)*i/n, z0 + h*i, z0 + h*(i + 1), mat, t, edge, P + (Q - P)*(i + 1)/n, below=i > 0)


def steps(p, outline, n, high, tread, mat, tone, z0=0., seed=0, edge=.015):
    """n steps round; outline(k): the outline k metres outside the top step. Returns the height of the top."""
    r = rng(seed)
    for i in range(n): prism(p, outline((n - 1 - i)*tread), FOOT + .02*i, z0 + high*(i + 1), mat, np.asarray(tone)*(1 + (r.random() - .5)*.08), edge)
    return z0 + high*n


def lathe(p, prof, mat, tone=(1, 1, 1), n=64, x=0., y=0.):
    """Turned round an upright line. prof: (radius, height) from below."""
    rings(p, [[(x + r*cos(tau*i/n), y + r*sin(tau*i/n), z) for i in range(n)] for r, z in prof], mat, tone)


def moulding(p, P, prof, mat, tone):
    """A profile run round an outline. prof: (how far outside the outline, height) from below."""
    rings(p, [np.column_stack([inset(P, -o), np.full(len(P), z)]) for o, z in prof], mat, tone)


def plate(p, H, w, h, at, turn, mat, tone, back=.04, lean=0.):
    """A relief from a field of heights (rows from below), w wide and h high, its middle at `at`, looking `turn` degrees round (0: the front). lean: tips back, radians."""
    H = np.asarray(H, float); r, c = H.shape; U, W = np.meshgrid(np.linspace(-w/2, w/2, c), np.linspace(-h/2, h/2, r)); a = radians(turn); A = np.stack([U.ravel(), W.ravel(), H.ravel()], 1); i = np.arange(r*c).reshape(r, c); B = A.copy(); B[:, 2] = -back; rim = np.concatenate([i[0, :-1], i[:-1, -1], i[-1, :0:-1], i[:0:-1, 0]]); n = r*c
    q = lambda I: np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4); Q = q(i); F = [Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]; m = len(rim); V = np.concatenate([A, B[rim], [[0, 0, -back]]]); nx = np.roll(np.arange(m), -1); F += [np.stack([rim[nx], rim, n + np.arange(m)], 1), np.stack([rim[nx], n + np.arange(m), n + nx], 1), np.stack([n + nx, n + np.arange(m), np.full(m, n + m)], 1)]
    V = to_wall(V, at, a, lean); p.add(V, np.concatenate(F), mat, tone)


def to_wall(V, at, a, lean=0.):
    """(right, up, out of the wall) -> the game's axes."""
    u, v, d = V.T; o = d*cos(lean) - 0*v - v*sin(lean); z = v*cos(lean) + d*sin(lean); return np.stack([u*cos(a) + o*sin(a), u*sin(a) - o*cos(a), z], 1) + np.asarray(at, float)


def words(p, text, high, at, turn=0., mat='Bronze', tone=(1, 1, 1), out=.02, lean=0., gap=1.1, wide=None, round_=0.):
    """Raised letters, the middle of the line at `at`. round_: they follow a drum of this radius."""
    import bpy
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = text; cu.size = high/.70; cu.space_character = gap; cu.align_x = 'CENTER'; cu.fill_mode = 'FRONT'; cu.resolution_u = 3; ob = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(ob); e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); me.calc_loop_triangles(); V = np.array([v.co[:] for v in me.vertices]); F = np.array([t.vertices[:] for t in me.loop_triangles]); e.to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.curves.remove(cu)
    # the flat letter, welded; its rim gives the walls, so that every letter is closed (the font's own thick letters are not: Ə, Ğ, А)
    X, j = np.unique(np.round(V[:, :2], 6), axis=0, return_inverse=True); F = j.ravel()[F]; F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]; A, B, C = X[F[:, 0]], X[F[:, 1]], X[F[:, 2]]; back = (B[:, 0] - A[:, 0])*(C[:, 1] - A[:, 1]) < (B[:, 1] - A[:, 1])*(C[:, 0] - A[:, 0]); F[back] = F[back][:, ::-1]
    n = len(X); E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); E = E[~np.isin(E[:, 0]*n + E[:, 1], E[:, 1]*n + E[:, 0])]; V = np.concatenate([np.column_stack([X, np.full(n, out)]), np.column_stack([X, np.full(n, -out)])]); F = np.concatenate([F, F[:, ::-1] + n, np.column_stack([E[:, 1], E[:, 0], E[:, 0] + n]), np.column_stack([E[:, 1], E[:, 0] + n, E[:, 1] + n])])
    if wide: V[:, 0] *= wide/(V[:, 0].max() - V[:, 0].min())
    V[:, 1] -= high/2; q = to_wall(V, (0, 0, 0), 0., lean)
    if round_: a = q[:, 0]/round_; r = round_ - q[:, 1]; q = np.column_stack([r*np.sin(a), round_ - r*np.cos(a), q[:, 2]])
    a = radians(turn); p.add(np.column_stack([q[:, 0]*cos(a) - q[:, 1]*sin(a), q[:, 0]*sin(a) + q[:, 1]*cos(a), q[:, 2]]) + np.asarray(at, float), F, mat, tone)


def lattice(p, w, h, at, turn, mat, tone, pitch=.17, wide=.026, out=.03, angles=(0, 60, 120)):
    """Bars in three directions, crossing: stars and hexagons. The middle of the field at `at`."""
    a = radians(turn)
    for k, an in enumerate(angles):
        d = np.array([cos(radians(an)), sin(radians(an))]); q = np.array([-d[1], d[0]]); m = int((w + h)/pitch) + 1
        for i in range(-m, m + 1):
            o = q*(i + .5)*pitch; lo, hi = -9., 9.
            for ax, lim in ((0, w/2), (1, h/2)):
                if abs(d[ax]) < 1e-9: lo, hi = (lo, hi) if abs(o[ax]) < lim else (1, 0); continue
                x, y = sorted(((-lim - o[ax])/d[ax], (lim - o[ax])/d[ax])); lo, hi = max(lo, x), min(hi, y)
            if hi - lo < wide*2: continue
            A, B = o + d*lo, o + d*hi; e = q*wide/2; z = out - .003*k; V = [(*(A - e), -.02), (*(B - e), -.02), (*(B + e), -.02), (*(A + e), -.02), (*(A - e*.6), z), (*(B - e*.6), z), (*(B + e*.6), z), (*(A + e*.6), z)]; p.add(to_wall(np.array(V), at, a), CUBE, mat, tone)


CUBE = np.array([(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)])


def scene(w, h, seed, step=.022, deep=.05, riders=1, people=3):
    """A field of heights with small riders, standing and sitting people, a tree and the ground under them."""
    r = rng(seed); nx, ny = int(w/step) + 1, int(h/step) + 1; X, Y = np.meshgrid(np.linspace(-w/2, w/2, nx), np.linspace(0, h, ny)); H = np.zeros_like(X)
    def bar(a, b, ra, rb=None, up=1.):
        nonlocal H
        rb = ra if rb is None else rb; a, b = np.array(a, float), np.array(b, float); v = b - a; t = np.clip(((X - a[0])*v[0] + (Y - a[1])*v[1])/max(v@v, 1e-9), 0, 1); d = np.hypot(X - a[0] - t*v[0], Y - a[1] - t*v[1])/(ra + (rb - ra)*t); H = np.maximum(H, up*deep*np.sqrt(np.clip(1 - d*d, 0, 1)))
    def man(x, y, s, e=1, legs=True):
        bar((x, y + .52*s), (x, y + .80*s), .10*s, .13*s); bar((x + .02*e*s, y + .97*s), (x + .02*e*s, y + 1.0*s), .075*s); bar((x + .02*e*s, y + 1.06*s), (x, y + 1.05*s), .08*s, .06*s, .8); bar((x + e*.1*s, y + .80*s), (x + e*.26*s, y + .62*s), .045*s); bar((x + e*.26*s, y + .62*s), (x + e*.36*s, y + (.62 + .3*r.random())*s), .04*s, .03*s); bar((x - e*.1*s, y + .80*s), (x - e*.18*s, y + .52*s), .045*s, .035*s)
        if legs: bar((x, y + .5*s), (x - .07*s, y + .02*s), .12*s, .09*s); bar((x, y + .5*s), (x + .08*s, y + .02*s), .12*s, .09*s)
    def horse(x, y, s, e):
        bar((x - e*.35*s, y + .72*s), (x + e*.32*s, y + .74*s), .17*s, .16*s); bar((x + e*.36*s, y + .8*s), (x + e*.58*s, y + 1.12*s), .13*s, .08*s); bar((x + e*.58*s, y + 1.14*s), (x + e*.76*s, y + .98*s), .07*s, .04*s); bar((x - e*.5*s, y + .8*s), (x - e*.66*s, y + .4*s), .06*s, .03*s, .7)
        for q, k in ((-.42, -.1), (-.34, .08), (.30, .16), (.38, -.04)): bar((x + e*q*s, y + .62*s), (x + e*(q + k)*s, y + .34*s), .07*s, .045*s, .9); bar((x + e*(q + k)*s, y + .34*s), (x + e*(q + k*.4)*s, y + .04*s), .04*s, .035*s, .9)
        man(x, y + .42*s, .82*s, e, False); bar((x, y + .82*s), (x + e*.1*s, y + .45*s), .08*s, .05*s, 1.15)
    spots = np.linspace(-w*.34, w*.34, max(riders*1.6 + people, 1).__int__()); r.shuffle(spots); k = 0
    for _ in range(riders): horse(spots[k]*.7, h*.10, h*.62, 1 if r.random() > .5 else -1); k += 1
    for _ in range(people): 
        if k < len(spots): man(spots[k], h*(.06 + .12*r.random()), h*(.62 + .08*r.random()), 1 if spots[k] < 0 else -1); k += 1
    x = w*.42*(1 if r.random() > .5 else -1); bar((x, 0), (x*.94, h*.6), .03, .02, .6)
    for _ in range(9): bar((x*.94 + (r.random() - .5)*.3, h*(.58 + .3*r.random())), (x*.94 + (r.random() - .5)*.3, h*(.6 + .3*r.random())), .07, .05, .5)
    H = np.maximum(H, .25*deep*np.clip(1 - (Y - h*.07 - .02*np.sin(X*7))/.03, 0, 1)); return H
