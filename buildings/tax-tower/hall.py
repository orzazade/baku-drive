"""The hall that hangs beside the tower with the flag in its front window, the glass entrance hall under and behind it, the low wing at its back, and what stands on the forecourt."""
import numpy as np
import mason, shape
import curtain as cw, lattice
from curtain import unit
from mason import clip
from slats import beams, Line, bush
from tower import WHITE, COAT, BEIGE, STEEL, LINE, BLACK

RED, SAND = (.50, .255, .155), (.70, .59, .46)                  # the two colours of its slats
WIDE = 30.                                                     # width of the front, for measuring along the cut


def rounded(p, r, n=7):
    """The outline p (against the clock) with round corners: r, one for each corner."""
    p = np.asarray(p, float); L = []
    for i in range(len(p)):
        a, b, c = p[i - 1], p[i], p[(i + 1) % len(p)]; u, v = unit(a - b), unit(c - b); w = np.arccos(np.clip(u@v, -1, 1)); d = r[i]/np.tan(w/2); m = b + unit(u + v)*r[i]/np.sin(w/2); s, e = b + u*d - m, b + v*d - m; t = np.pi - w
        for q in np.linspace(0, 1, n): L.append(m + (np.sin((1 - q)*t)*s + np.sin(q*t)*e)/np.sin(t))
    return np.array(L)


CUT = rounded(shape.CUT*[WIDE, 1.], (2.4, 5., 1.9, 2.3, 2.3))


def spot(x, v, z):
    """A point of the hall: x metres across the front (0 to 30, less at the back), v from 0 at the front to 1 at the back."""
    x, v, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(v, float), np.asarray(z, float)); h = (x/WIDE)[..., None]; fl, fr, br, bl = shape.HALL; v = v[..., None]; q = (fl + (fr - fl)*h)*(1 - v) + (bl + (br - bl)*h)*v; return np.concatenate([q, z[..., None]], -1)


FRONT = unit(np.array([shape.HALL[1][1] - shape.HALL[0][1], -(shape.HALL[1][0] - shape.HALL[0][0]), 0.])); BACK = unit(np.array([-(shape.HALL[2][1] - shape.HALL[3][1]), shape.HALL[2][0] - shape.HALL[3][0], 0.]))


def body():
    L = Line(np.concatenate([CUT, CUT[:1]])); r = cw.rng; full = L.long; long = 31.5
    def at(v, t, o=0.):
        q, w = L.at(t % full), L.way(t % full); n = np.stack([w[..., 1], -w[..., 0]], -1); P = spot(q[..., 0], v, q[..., 1]); a = spot(q[..., 0], np.asarray(v) + .01, q[..., 1]) - spot(q[..., 0], np.asarray(v) - .01, q[..., 1]); e = unit(spot(q[..., 0] + w[..., 0], v, q[..., 1] + w[..., 1]) - P); m = unit(np.cross(e, a)); s = np.sign((m*(spot(q[..., 0] + n[..., 0], v, q[..., 1] + n[..., 1]) - P)).sum(-1, keepdims=True)); return P + o*m*s, m*s, e
    q = L.at(np.linspace(0, full, 800)); s = np.linspace(0, full, 800); under = s[(q[:, 1] < 9.3) & (q[:, 0] > 5.) & (q[:, 0] < 26.)]; roof = s[(q[:, 1] > 19.6) & (q[:, 0] > 3.6) & (q[:, 0] < 26.4)]
    # the closed skin behind the slats
    t = np.unique(np.concatenate([L.s, np.linspace(0, full, 50)])); V = np.linspace(.004, .996, 6); P = np.stack([at(np.full(len(t), v), t, -.42)[0] for v in V]); m = np.stack([at(np.full(len(t), v), t)[1] for v in V]); lattice.sheet(P, m, 'Slat', (.33, .26, .20))
    # slats, two colours by chance, between ribs that stand out here and there
    seams = np.linspace(0, 1, 17); T = np.arange(.15, full, .245); inroof, inunder = (T > roof[0]) & (T < roof[-1]), (T > under[0]) & (T < under[-1]); tone = np.where((np.arange(len(T)) % 2 == 1)[:, None], RED, SAND)
    for i, (a, b) in enumerate(zip(seams[:-1], seams[1:])):
        ok = ~((inroof & (1 < i < 14)) | (inunder & (i > 0))) & (r.random(len(T)) > .012); t = T[ok]; P, n, e = at(np.full(len(t), a), t); Q, n2, e2 = at(np.full(len(t), b), t); swap = r.random(len(t)) < .12; c = np.where(swap[:, None], np.array(SAND)*1.1, tone[ok])*(1 + .06*r.normal(size=(len(t), 1))); beams(P, Q, e, n, (-.055, .055), (-.12, 0.), 'Slat', c, e2, n2)
    for i, a in enumerate(seams[1:-1]):
        step = full/round(full/.7); s = np.arange(round(full/.7))*step; s = s[~(((s > roof[0]) & (s < roof[-1] - .7) & (0 < i < 14)) | ((s > under[0]) & (s < under[-1] - .7)))]; on = (np.floor(s/6.3 + i*.62) % 3 != 0) | (i % 3 == 0); s = s[on]; P, n, e = at(np.full(len(s), a), s); Q, n2, e2 = at(np.full(len(s), a), s + step); u = unit(np.cross(e, n)); u2 = unit(np.cross(e2, n2)); beams(P, Q, u, n, (-.055, .055), (-.10, .30), 'Slat', np.array(COAT)*.92, u2, n2)
    # white sheet on the roof, white plates with dark joints underneath
    a, b = L.at(roof[0]), L.at(roof[-1]); x = np.linspace(a[0], b[0], 3); lattice.sheet(np.stack([spot(x, v, 19.62) for v in np.linspace(seams[2] + .003, seams[14] - .003, 3)]), (0, 0, 1.), 'Slat', (.72, .72, .71))
    for v0, v1 in zip(seams[1:-1], seams[2:]):
        s = np.linspace(under[0], under[-1], 9); P, n, e = at(np.full(9, (v0 + v1)/2), s, -.08); u = unit(np.cross(e, n)); w = (v1 - v0)*31./2 - .10; beams(P[:-1], P[1:], u[:-1], n[:-1], (-w, w), (-.12, 0.), 'Slat', np.array(WHITE)*.93, u[1:], n[1:])
    ends(at, L)


def ends(at, L):
    s = np.linspace(0, L.long, 181); q = L.at(s); w = L.at((s + .12) % L.long) - L.at((s - .12) % L.long); w = unit(w); side = np.stack([-w[:, 1], w[:, 0]], 1)
    for v, out, sign in ((0., FRONT, 1), (1., BACK, -1)):
        P, n, e = at(np.full(len(s), v), s); P = P + out*.10; m = np.tile(out, (len(P), 1)); inn = unit(spot(q[:, 0] + side[:, 0], v, q[:, 1] + side[:, 1]) - spot(q[:, 0], v, q[:, 1]))
        lattice.band(P, inn, m, [(-.10, -1.1), (.50, -1.1), (.50, 0), (-.10, 0)], 2.2, .010, 'Slat', WHITE, .012); lattice.band(P, inn, m, [(.50, -1.2), (1.25, -1.2), (1.25, -.12), (.50, -.12)], 2.2, .010, 'Slat', np.array(WHITE)*.96, .012)
    # the window: outline 1.2 m smaller, as panes two metres wide; in front they carry the flag
    inner = Line(L.L).L[:-1]; way = unit(np.roll(inner, -1, 0) - np.roll(inner, 1, 0)); inner = inner + np.stack([-way[:, 1], way[:, 0]], 1)*1.1; x0, x1, z0, z1 = inner[:, 0].min(), inner[:, 0].max(), inner[:, 1].min(), inner[:, 1].max(); H = z1 - z0; mid = (x0 + x1)/2; r = cw.rng
    big = inner + np.stack([way[:, 1], -way[:, 0]], 1)*.25; cw.plate(spot(big[:, 0], .031, big[:, 1]), FRONT, 'Dark', BLACK); cw.plate(spot(big[:, 0], .969, big[:, 1]), BACK, 'Dark', BLACK)
    X = np.linspace(x0, x1, 15); Z = np.linspace(z0, z1, 5)
    for i in range(14):
        for j in range(4):
            q = [tuple(p) for p in inner]
            for a, b in (((X[i], 0), (X[i], 1)), ((X[i + 1], 1), (X[i + 1], 0)), ((0, Z[j]), (-1, Z[j])), ((0, Z[j + 1]), (1, Z[j + 1]))): q = clip(q, a, b, False) if len(q) > 2 else q
            if len(q) < 3: continue
            q = np.array(q); q = q[np.linalg.norm(q - np.roll(q, 1, 0), axis=1) > 1e-4]
            if len(q) < 3: continue
            p = spot(q[:, 0], .028, q[:, 1]); k = unit(FRONT + r.normal(size=3)*.0012); cw.plate(p, k, 'Flag', np.ones(3)*r.uniform(.93, 1.), uv=np.stack([.5 + (q[:, 0] - mid)/(2*H), (q[:, 1] - z0)/H], 1))
    inside = lambda a, z: np.min([-(-(q1[1] - q0[1])*(a - q0[0]) + (q1[0] - q0[0])*(z - q0[1]))*-1/np.hypot(*(q1 - q0)) for q0, q1 in zip(inner, np.roll(inner, -1, 0))], axis=0)
    f = lattice.Face(lambda a, z: spot(a, .024, z), FRONT, inside); lattice.uprights(f, X, Z[:-1], Z[1:], .008, .005, .03, tone=(.20, .16, .17)); lattice.ledges(f, X, Z, .008, .005, .03, tone=(.20, .16, .17))
    f = lattice.Face(lambda a, z: spot(a, .975, z), BACK, inside); Z = np.linspace(z0, z1, 4); lattice.panes(f, X, Z[:-1], Z[1:], tone=(.72, .95, 1.), even=.05); lattice.uprights(f, X, Z[:-1], Z[1:], .06, .06, .05, tone=LINE); lattice.ledges(f, X, Z, .07, .07, .05, tone=LINE)


def wall(p, q, z0, z1, wide=1.5, high=3.4, dark=.8, nudge=0.):
    """A glass wall from p to q; the outside lies on the right hand."""
    t = np.array([q[0] - p[0], q[1] - p[1], 0.]); cw.shop(cw.flat_wall([(*p, z0), (*q, z0), (*q, z1), (*p, z1)], np.cross(t, [0, 0, 1.])), z0, z1, (wide, high), dark, nudge=nudge); z0 < 1 and cw.plate([(*p, -3.), (*q, -3.), (*q, z0 + .02), (*p, z0 + .02)], np.cross(t, [0, 0, 1.]), 'Slat', (.33, .33, .33))


def entrance():
    """The glass hall on the ground: curved wall under the flag, a taller part with a glass roof between the flag hall and the podium, the white doorway."""
    P = [(-57., 13.), (-56.3, 2.6), (-51.6, -1.6), (-46.4, -5.4), (-40., -8.8), (-32.5, -11.8), (-19.5, -13.9)]
    for i, (p, q) in enumerate(zip(P[:-1], P[1:])): wall(p, q, -.35, 10.6 if i < 2 else 9.2, 1.4, 3.3, .85, .004*(i % 2))
    wall((-19.5, 13.), (-57., 13.), -.35, 8.6, 2., 3.2, .7, .004); cw.top([*P, (-19.5, 13.)], 8.6, 'Slat', (.45, .45, .44))
    # the taller part, with its sloping glass roof
    a, b, c, d = (-31.5, -13.2), (-17.4, -13.8), (-17.4, 9.), (-34.5, 9.); z = (16.2, 17.2, 17.2, 16.2); wall(a, b, 8.6, 16.2, 1.4, 3.8, .85); wall(c, d, 8.6, 16.2, 1.6, 3.8, .75, .013); wall(d, a, 8.6, 16.2, 1.6, 3.8, .7, .007)
    p = np.array([(*q, h) for q, h in zip((a, b, c, d), z)]); f = lattice.Face(lambda u, v: (p[0]*(1 - u)[..., None] + p[1]*u[..., None])*(1 - v)[..., None] + (p[3]*(1 - u)[..., None] + p[2]*u[..., None])*v[..., None] + [0, 0, .02], (0, 0, 1.), step=.02); U, V = np.linspace(0, 1, 9), np.linspace(0, 1, 13); lattice.panes(f, U, V[:-1], V[1:], tone=(.95, .98, 1.)); lattice.uprights(f, U, V[:-1], V[1:], .10, .08, .05, tone=(.42, .43, .44)); lattice.ledges(f, U, V, .10, .072, .06, tone=(.42, .43, .44), skip=lambda a, b: np.zeros(np.shape(a), bool), ends=True)
    for i, j in ((0, 1), (1, 2), (2, 3), (3, 0)): t = unit((p[j] - p[i])*[1, 1, 0]); o = np.cross(t, [0, 0, 1.]); u, w = p[i] - t*.1 + o*.063, p[j] + t*.1 + o*.063; beams([u], [w], o, (0, 0, 1.), (-.12, .06 + .01*(i % 2)), (-1.12, .10 + .01*(i % 2)), 'Slat', np.array(WHITE)*.8)
    for x, z0, z1 in ((-17.42, 8.3, 17.1), (-19.52, -3., 8.55)): cw.plate([(x, -13.8, z0), (x, 9. if z0 > 0 else 13., z0), (x, 9. if z0 > 0 else 13., z1), (x, -13.8, z1)], (1., 0, 0), 'Dark', BLACK)          # closed towards the podium
    # doorway: a white frame with a sliding door and a pane above it
    o, t = np.array([-51.7, -1.5]), unit(np.array([4.95, -4.0])); n = np.array([t[1], -t[0]]); box = lambda a, b, c, d: [o + t*a + n*c, o + t*b + n*c, o + t*b + n*d, o + t*a + n*d][::-1]
    for a, b, z0, z1 in ((-2.7, -2.1, -3., 4.4), (2.1, 2.7, -3., 4.4), (-2.7, 2.7, 4.4, 5.0)): cw.slab(box(a, b, -1.4, 1.9), z0, z1, 'Slat', np.array(WHITE)*(1. if z1 < 4.6 else .985))
    wall(o - t*2.15 + n*1.3, o + t*2.15 + n*1.3, .02, 4.45, 1.1, 2.4, 1.)


def legs():
    """A plinth of concrete with four thick steel columns in front, a leaning pier at the back, and the low wing."""
    a = np.linspace(0, 2*np.pi, 33)[:-1]; o = np.array([-46.2, -10.2]); t = unit(np.array([1., -.06])); n = np.array([-t[1], t[0]]); el = lambda k: o + np.outer(np.cos(a)*3.0*k, t) + np.outer(np.sin(a)*1.55*k, n); cw.slab(el(1.), -3., 2.35, 'Slat', (.50, .51, .50))
    for s, d, z in ((-1.4, (-3.4, -1.6), 9.4), (1.4, (3.4, -1.9), 8.2), (-.9, (-2.6, 4.), 9.6), (.9, (2.6, 4.), 8.6)): tilted((*(o + t*s - unit(np.array(d))*.0), 1.5), (*(o + t*s + d), z), .66)
    # pier: a slab that leans out to carry the left edge
    A, B = np.array([(-56.8, 5.6), (-51.5, 5.2), (-51.8, 12.), (-57.1, 12.4)]), np.array([(-59.2, 4.), (-51., 3.6), (-51.6, 13.4), (-60., 14.)])
    for i in range(4): j = (i + 1) % 4; p = [(*A[i], -3.), (*A[j], -3.), (*B[j], 11.2), (*B[i], 11.2)]; g = np.cross(np.subtract(p[1], p[0]), np.subtract(p[3], p[0])); cw.plate(p, g, 'Panel', (.50, .505, .50), size=4.8)
    cw.top(B, 11.2, 'Slat', (.45, .45, .44)); wing()


def tilted(p, q, r, n=20, mat='Steel', tone=(.60, .59, .57)):
    """A round steel column between two points."""
    p, q = np.array(p, float), np.array(q, float); w = unit(q - p); u = unit(np.cross(w, [0, 1., 0])); v = np.cross(w, u); a = np.linspace(0, 2*np.pi, n + 1); N = np.outer(np.cos(a), u) + np.outer(np.sin(a), v); V = np.concatenate([p + r*N, q + r*N]); i = np.arange(n); cw.lay(mat, V, np.tile(N, (2, 1)), np.concatenate([np.stack([i, i + 1, i + n + 2], 1), np.stack([i, i + n + 2, i + n + 1], 1)]), np.zeros((len(V), 2)), tone); [cw.lay(mat, c + r*N[:-1], np.tile(s*w, (n, 1)), [[0, j, j + 1] for j in range(1, n - 1)], np.zeros((n, 2)), tone) for c, s in ((p, -1), (q, 1))]


def wing():
    """The low white wing behind the hall: a leaning left side with slanting slots, a round upper edge, dark louvres in a white frame at the back end."""
    L = [(-67.8, -3.), (-66.6, 0.), (-63.6, 4.6), (-62.9, 5.4), (-61.9, 5.95), (-60.6, 6.2), (-50., 6.2)]; y0, y1 = 4.5, 26.; Y = np.linspace(y0, y1, 12); P = np.array(L)
    def at(t, y): s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); return np.stack([np.interp(t, s, P[:, 0]), y*np.ones_like(t), np.interp(t, s, P[:, 1])], -1), s
    s = at(np.zeros(1), 0.)[1]; out = lambda q: np.stack([-np.ones(len(q)), np.zeros(len(q)), np.ones(len(q))], 1); N = np.stack([at(s, y)[0] for y in (y0, y1)]); lattice.sheet(N, np.array([-.6, 0, .8]), 'Slat', np.array(WHITE)*.97)
    f = lattice.Face(lambda a, b: at(a, b)[0], np.array([-.6, 0, .8]), step=.05); joint = dict(out=.003, deep=.02, tone=(.22, .22, .22), skip=lambda a, b: np.zeros(np.shape(a), bool)); lattice.uprights(f, np.array([s[2] - 2.6, s[2], s[5], s[5] + 3.4, s[5] + 6.8]), Y[:-1], Y[1:], .018, **joint); lattice.ledges(f, s, Y[1:-1], .018, ends=True, **joint)
    for y in (7., 11., 15., 19.): c = [at(np.array([s[1] + a]), y + b)[0][0] + [-.02, 0, .02] for a, b in ((.9, 0.), (.9, 1.0), (4.3, 2.6), (4.3, 1.6))]; cw.plate(c, (-.87, 0, .48), 'Dark', (.02, .022, .025)); q = np.array(c); beams(q, np.roll(q, -1, 0), (-.87, 0, .48), unit(np.cross(np.roll(q, -1, 0) - q, (-.87, 0, .48))), (-.06, .07), (-.05, .05), 'Slat', np.array(WHITE)*.7)
    for y, sgn in ((y1, 1.), (y0, -1.)):        # the two ends
        q = np.concatenate([P, [(-50., -3.)]]); o = np.array([0, sgn, 0]); from_ = np.column_stack([q[:, 0], np.full(len(q), y - sgn*.5), q[:, 1]]); cw.plate(from_, o, 'Dark' if sgn > 0 else 'Panel', (.05, .052, .056) if sgn > 0 else np.array(WHITE)*.72, size=4.8)
        e = np.column_stack([P[:, 0], np.full(len(P), y), P[:, 1]]); w = unit(np.gradient(e, axis=0)); m = np.tile(o, (len(e), 1)); inn = np.cross(w, m); inn = np.where((inn*(np.array([-54., y, 0.]) - e)).sum(1)[:, None] < 0, -inn, inn); lattice.band(e, inn, m, [(-.02, -.62), (.85, -.62), (.85, .04), (-.02, .04)], 2.4, .012, 'Slat', WHITE, .01)
        if sgn > 0:
            for z in np.arange(.3, 5.3, .19): x = np.interp(z, P[:5, 1], P[:5, 0]) + .6; beams([(x, y - .32, z)], [(-50., y - .32, z)], (0, .5, .86), (0, .86, -.5), (-.055, .055), (-.02, .02), 'Slat', (.13, .135, .145))
    cw.slab([(-50.5, y1 - .62), (-49.97, y1 - .62), (-49.97, y1 + .03), (-50.5, y1 + .03)], -3., 6.19, 'Slat', np.array(WHITE)*.96)
    cw.plate([(-50., y0, -3.), (-50., y1, -3.), (-50., y1, 6.2), (-50., y0, 6.2)], (1., 0, 0), 'Panel', np.array(WHITE)*.7, size=4.8)


def yard():
    """What stands on the paving and belongs to the house: bowls with olive trees' stumps left to the map, benches, two low walls round the stairs down to the garage, the sign."""
    for x, y in ((-57.4, .3), (-50.6, -5.9), (-41.6, -13.6)):
        mason.turned(x, -y, [(.55, -.3), (.75, .02), (1.25, .55), (1.52, 1.15), (1.55, 1.25), (1.42, 1.25), (1.38, 1.08), (0., 1.06)], 24, mat='Slat', tone=(.52, .54, .50))
        tilted((x, y, .9), (x + .12, y + .08, 2.35), .055, 8, 'Slat', (.20, .15, .11)); c = cw.rng.uniform(-1, 1, (7, 3))
        for a, b, h in c: bush(x + .12 + a*.55, y + .08 + b*.55, 2.15 + h*.35, .42, .62, tone=(.115, .145, .085))      # a small olive tree
        for a, b, h in c[:4]: bush(x + a*.8, y + b*.8, .98, .32, .35, tone=(.06, .10, .035))
    for x0, x1, y in ((-36.5, -32.5, -15.6), (-31.3, -27.6, -16.6), (-19., -15., -20.4), (-12., -8., -20.4)):
        for dy in (-.24, 0, .24): beams([(x0, y + dy, .46)], [(x1, y + dy, .46)], (0, 1., 0), (0, 0, 1.), (-.10, .10), (-.05, .05), 'Slat', (.36, .21, .115))
        for x in (x0 + .5, x1 - .5): cw.slab([(x - .08, y - .3), (x + .08, y - .3), (x + .08, y + .3), (x - .08, y + .3)], -.3, .40, 'Slat', (.45, .45, .45))
    for x, y in ((-46., -29.6), (.6, -29.6)):    # stairs down to the garage: walls 1.1 m high, a dark grating over the shaft; where the steps begin the wall is open
        o = [(x - 4.6, y - 2.1), (x + 4.6, y - 2.1), (x + 4.6, y + 2.1), (x - 4.6, y + 2.1)]
        for a, b in (((x - 4.6, y - 2.1), (x + 4.6, y - 1.8)), ((x - 4.6, y + 1.8), (x + 4.6, y + 2.1)), ((x - 4.6, y - 1.8), (x - 4.3, y + 1.8)), ((x + 1.6, y - 1.8), (x + 1.9, y + 1.8))): cw.slab([a, (b[0], a[1]), b, (a[0], b[1])], -3., 1.1 if a[0] < x or b[0] > x + 4 else 1.05, 'Slat', np.array(WHITE)*(.97 if b[0] - a[0] > 1 else .95))
        cw.top([(x - 4.3, y - 1.8), (x + 1.6, y - 1.8), (x + 1.6, y + 1.8), (x - 4.3, y + 1.8)], .55, 'Dark', (.05, .05, .055)); beams([(q, y - 1.8, .60) for q in np.arange(x - 4.2, x + 1.6, .16)], [(q, y + 1.8, .60) for q in np.arange(x - 4.2, x + 1.6, .16)], (1., 0, 0), (0, 0, 1.), (-.03, .03), (-.05, .03), 'Slat', (.30, .30, .31))
    cw.slab([(-60.4, -.3), (-59.4, -1.2), (-59.2, -1.), (-60.2, -.1)], -.3, 2.3, 'Slat', np.array(WHITE)*1.02)


def build(): body(); entrance(); legs(); yard()


def hull():
    h = shape.HALL; mason.hull_prism(h, 9.0, 19.7); mason.hull_prism([h[0]*.35 + h[1]*.65, h[1], h[2], h[3]*.35 + h[2]*.65], 6.6, 9.0); mason.hull_prism([(-57., 13.), (-56.3, 2.6), (-46.4, -5.4), (-32.5, -11.8), (-19.5, -13.9), (-19.5, 13.)], -3., 9.); mason.hull_prism([(-31.5, -13.2), (-17.4, -13.8), (-17.4, 9.), (-34.5, 9.)], 9., 16.6)
    a = np.linspace(0, 2*np.pi, 10, endpoint=False); mason.hull_prism(np.stack([-46.2 + 3.*np.cos(a), -10.2 + 1.55*np.sin(a)], 1), -3., 5.); mason.hull_prism([(-59.6, 4.), (-51., 4.), (-51., 13.5), (-59.6, 13.5)], -3., 10.)
    mason.hull_prism([(-64.6, 4.5), (-50., 4.5), (-50., 26.), (-64.6, 26.)], -3., 6.1); mason.hull_prism([(-66.7, 4.5), (-64.6, 4.5), (-64.6, 26.), (-66.7, 26.)], -3., [0., 3.1, 3.1, 0.]); mason.hull_prism([(-55., -1.4), (-50.8, -4.8), (-48.6, -2.), (-52.8, 1.4)], -3., 5.)
    for x, y in ((-46., -29.6), (.6, -29.6)): mason.hull_prism([(x - 4.6, y - 2.1), (x + 1.9, y - 2.1), (x + 1.9, y + 2.1), (x - 4.6, y + 2.1)], -3., 1.1)
    for x, y in ((-57.4, .3), (-50.6, -5.9), (-41.6, -13.6)): mason.hull_prism([(x - 1.3, y - 1.3), (x + 1.3, y - 1.3), (x + 1.3, y + 1.3), (x - 1.3, y + 1.3)], -3., 1.2)
