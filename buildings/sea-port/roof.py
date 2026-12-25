"""The heavy curved roof edge all round, the band over the six pillars, the lower edge round the court, the flat roof and what stands on it."""
import numpy as np
import cladding as cl
from curtain import lay, unit
from mason import quads
import shape as S
from skin import Face, poly, plates, slab, marks, run, post, PANEL, GRANITE, BAR, BROWN, BLACK, dice
from house import drum

EDGE = [(0., S.TOP), (.27, 16.36), (.54, 15.52), (.81, 14.68)]          # straight part: metres inwards, height
BEND = [(.81, 14.68), (.93, 14.27), (1.10, 13.84), (1.34, 13.46), (1.66, 13.18), (2.05, 13.03), (2.4, S.SOFFIT)]
STRIPE = .37


def ring(corners, straight, bend, stripes=(), step=1.22, ends=None, hollow=False):
    """The profile led round a line of corners (against the clock seen from above, open or closed), with mitred corners. stripes: x of the dark bands on the first side. hollow: the line goes round a court, so that the edge gets longer the further in."""
    C = np.array(corners, float); n = len(C); closed = ends is None; Q, L, T = [], [], []
    for i in range(n if closed else n - 1):
        a, b = C[i], C[(i + 1) % n]; t = (b - a)/np.linalg.norm(b - a); inward = np.array([-t[1], t[0]]); l = np.linalg.norm(b - a); U = list(marks(0, l, step)); dark = []
        if i == 0 and len(stripes):
            dark = [(x - STRIPE - a[0], x + STRIPE - a[0]) for x in stripes]; U = sorted([u for u in U if all(u < p - .3 or u > q + .3 for p, q in dark)] + [k for d in dark for k in d])
        lo = 1. if closed or i > 0 else 0.; hi = 1. if closed or i < n - 2 else 0.
        def at(u, d, z): u = (-d*lo if u < 1e-6 else l + d*hi if u > l - 1e-6 else u) if hollow else np.clip(u, d*lo, l - d*hi); return np.array([*(a + t*u + inward*d), z])          # a mitre: the line gets shorter the further in
        for u, v in zip(U[:-1], U[1:]):
            s = any(p - 1e-6 <= u and v <= q + 1e-6 for p, q in dark); tone = BROWN if s else PANEL
            for (d0, z0), (d1, z1) in zip(straight[:-1], straight[1:]):
                q = [at(u, d1, z1), at(v, d1, z1), at(v, d0, z0), at(u, d0, z0)]
                if np.linalg.norm(q[0] - q[1]) > .03: Q.append(q); L.append([*(-inward), -.3]); T.append(s)
            P, N, B = [], [], np.array(bend); g = np.gradient(B, axis=0)
            for k, (d, z) in enumerate(bend):
                gap = .011; p, q = at(u, d, z), at(v, d, z); w = min(gap, np.linalg.norm(q - p)*.3); tt = np.array([*t, 0]); m = unit(np.array([*(inward*g[k, 1]), -g[k, 0]])); P += [p + tt*w, q - tt*w]; N += [m, m]
            P, N = np.array(P), np.array(N); f = [x for k in range(len(bend) - 1) for x in ((2*k, 2*k + 2, 2*k + 3), (2*k, 2*k + 3, 2*k + 1))]; ok = [x for x in f if np.linalg.norm(np.cross(P[x[1]] - P[x[0]], P[x[2]] - P[x[0]])) > 1e-5]; c = np.cross(P[ok[0][1]] - P[ok[0][0]], P[ok[0][2]] - P[ok[0][0]]); ok = ok if c@N[ok[0][0]] > 0 else [x[::-1] for x in ok]
            uv = np.column_stack([np.where(np.arange(len(P)) % 2, v, u), np.repeat(np.linspace(0, 2.4, len(bend)), 2)])/2.4; lay('Frame' if s else 'Panel', P, N, ok, uv, tone*(1 if s else dice.uniform(.97, 1.)))
            (da, za), (db, zb) = straight[-2:]; top = (da + (db - da)*.7, za + (zb - za)*.7); K = np.array([x for d, z in (top, *bend[1:-1], (bend[-1][0] + .05, bend[-1][1])) for x in (at(u, d, z), at(v, d, z))]); K = K - N*.008; lay('Dark', K, N, ok, np.zeros((len(K), 2)), (.05, .048, .044))
    keep = [k for k in range(len(Q)) if not T[k]]; plates([Q[k] for k in keep], PANEL, [L[k] for k in keep], 'Panel', gap=.022, thick=.05); keep = [k for k in range(len(Q)) if T[k]]
    if keep: plates([Q[k] for k in keep], BROWN, [L[k] for k in keep], 'Frame', gap=.01, thick=.05)


def soffit(q, z, tone=.92): q = np.array(q, float); T = cl.ears(q); [poly(np.column_stack([q[list(t)], np.full(3, z)]), 'Panel', PANEL*tone, q[list(t)]/2.4, (0, 0, -1)) for t in T]


def roof():
    X, Y = S.X, S.Y; ring([(-X, -Y), (X, -Y), (X, Y), (-X, Y)], EDGE, BEND, S.PILLARS); d = BEND[-1][0]; x, y = X - d, Y - d
    # under side: over the pillars in front, over the columns behind, narrow at the ends
    soffit([(-x, -y), (x, -y), (x, S.BAND), (-x, S.BAND)], S.SOFFIT); soffit([(-x, S.WB - .4), (x, S.WB - .4), (x, y), (-x, y)], S.SOFFIT)
    for s in (-1, 1): soffit([(s*x, S.BAND), (s*x, S.WB - .4), (s*(S.WX - .4), S.WB - .4), (s*(S.WX - .4), S.BAND)], S.SOFFIT)
    # the inside of the roof edge and its flat top
    t = .98; o = [(-X, -Y), (X, -Y), (X, Y), (-X, Y)]; i = [(-X + t, -Y + t), (X - t, -Y + t), (X - t, Y - t), (-X + t, Y - t)]
    for k in range(4): j = (k + 1) % 4; poly([(*o[k], S.TOP + .004), (*o[j], S.TOP + .004), (*i[j], S.TOP + .004), (*i[k], S.TOP + .004)], 'Dark', BLACK, look=(0, 0, -1)); poly([(*o[k], S.TOP + .01), (*o[j], S.TOP + .01), (*i[j], S.TOP + .01), (*i[k], S.TOP + .01)], 'Frame', (.26, .255, .24), look=(0, 0, 1)); a, b = np.array(o[k]), np.array(o[j]); m = np.array([-(b - a)[1], (b - a)[0], 0]); poly([(*i[k], S.ROOF - .1), (*i[j], S.ROOF - .1), (*i[j], S.TOP + .01), (*i[k], S.TOP + .01)], 'Panel', PANEL*.8, np.array([(0, 0), (20, 0), (20, 1.1), (0, 1.1)]), m); q = [(*o[k], S.TOP - .012), (*o[j], S.TOP - .012), (*o[j], S.TOP + .01), (*o[k], S.TOP + .01)]; poly(q, 'Frame', (.26, .255, .24), look=-m)
    # back of the band that bridges the court
    w = S.COURT; poly([(-w - .5, S.BAND, S.SOFFIT), (w + .5, S.BAND, S.SOFFIT), (w + .5, S.BAND, S.ROOF - .2), (-w - .5, S.BAND, S.ROOF - .2)], 'Panel', PANEL*.92, np.array([(0, 0), (22, 0), (22, .8), (0, .8)]), (0, 1, 0)); slab([(-w - .5, S.BAND), (w + .5, S.BAND), (w + .5, S.BAND - .3), (-w - .5, S.BAND - .3)], S.ROOF - .2, S.ROOF + .4, PANEL*.92, 'Panel')
    # the lower edge round the court: along both wings and in front of the hall
    a, h = S.INNER, S.INNER_Y; z = S.INNER_TOP; k = (S.INNER_TOP - S.INNER_LOW)/(S.TOP - S.SOFFIT); low = [(d*.62, S.INNER_LOW + (q - S.SOFFIT)*k) for d, q in EDGE], [(d*.62, S.INNER_LOW + (q - S.SOFFIT)*k) for d, q in BEND]
    ring([(-a, S.BAND), (-a, h), (a, h), (a, S.BAND)], *low, ends=True, hollow=True); e = low[1][-1][0]
    soffit([(-w - .1, h + e), (w + .1, h + e), (w + .1, S.HALL + .1), (-w - .1, S.HALL + .1)], S.INNER_LOW)
    for s in (-1, 1): soffit([(s*(a + e), S.BAND), (s*(a + e), h + e), (s*(w + .1), h + e), (s*(w + .1), S.BAND)], S.INNER_LOW)
    I = [(-a, S.BAND), (-a, h), (a, h), (a, S.BAND)]; O = [(-a - .4, S.BAND), (-a - .4, h + .4), (a + .4, h + .4), (a + .4, S.BAND)]
    for i, m in enumerate(((1, 0), (0, -1), (-1, 0))): j = i + 1; poly([(*I[i], z + .004), (*I[j], z + .004), (*O[j], z + .004), (*O[i], z + .004)], 'Dark', BLACK, look=(0, 0, -1)); poly([(*I[i], z + .01), (*I[j], z + .01), (*O[j], z + .01), (*O[i], z + .01)], 'Frame', (.26, .255, .24), look=(0, 0, 1)); poly([(*O[i], S.ROOF - .1), (*O[j], S.ROOF - .1), (*O[j], z + .01), (*O[i], z + .01)], 'Panel', PANEL*.8, look=(-m[0], -m[1], 0)); poly([(*I[i], z - .012), (*I[j], z - .012), (*I[j], z + .01), (*I[i], z + .01)], 'Frame', (.26, .255, .24), look=(*m, 0))
    for s in (-1, 1):
        cl.beam((s*(a + .17), h + .17, z - .05), (s*(a + .72), h + .72, S.INNER_LOW + .9), .24, .24, BLACK, 'Dark')
        P = [(d, q) for d, q in low[0] + low[1][1:]] + [(w + .1 - a, S.INNER_LOW), (w + .1 - a, z)]; q = np.array([(s*(a + d), S.BAND + .003, h_) for d, h_ in P]); T = cl.ears([(d, h_) for d, h_ in P]); [poly(q[list(t)], 'Panel', PANEL*.85, q[list(t)][:, [0, 2]]/2.4, (0, -1, 0)) for t in T]          # its end below the band
    # the flat roof with the court cut out of it, the strip over the band
    x, y = X - .9, Y - .9; f = [(-x, S.BAND - .05), (-a - .35, S.BAND - .05), (-a - .35, h + .35), (a + .35, h + .35), (a + .35, S.BAND - .05), (x, S.BAND - .05), (x, y), (-x, y)]
    for L in (f, [(-x, -y), (x, -y), (x, S.BAND - .05), (-x, S.BAND - .05)]):
        q = np.array(L); [poly(np.column_stack([q[list(t)], np.full(3, S.ROOF)]), 'Pave', (.38, .38, .37), q[list(t)]/4.8, (0, 0, 1)) for t in cl.ears(L)]
    for s in (-1, 1): poly([(s*(w + .05), S.BAND, 11.9), (s*(w + .05), S.HALL, 11.9), (s*(w + .05), S.HALL, S.ROOF - .03), (s*(w + .05), S.BAND, S.ROOF - .03)], 'Dark', BLACK, look=(-s, 0, 0))


def things():
    """A small house for the lift, machines, a dish, masts, the letters."""
    z = S.ROOF; cl.box(27.6, 33., 6.6, 11., z - .1, z + 3.5, (.62, .60, .55), 'Panel', .03); cl.box(27.3, 33.3, 6.3, 11.3, z + 3.45, z + 3.65, (.2, .2, .2), 'Frame', .02); r = np.random.default_rng(5)
    for x, y in ((-30., 2.), (-22., 9.), (-10., 6.), (3., 12.), (14., 5.), (20., 13.), (-34., -8.), (35., -9.)):
        l, w, h = r.uniform(2.2, 4.), r.uniform(1.4, 2.), r.uniform(1.1, 1.6); g = r.uniform(.45, .55); cl.box(x - l/2, x + l/2, y - w/2, y + w/2, z + .25, z + .25 + h, (g, g, g), 'Frame', .03); [cl.box(x + k*l*.4 - .08, x + k*l*.4 + .08, y - w/2 + .03, y + w/2 - .03, z - .05, z + .26, (.15, .15, .15), 'Frame', .0) for k in (-1, 1)]; drum((x, y), .45, z + .24 + h, z + .45 + h, np.array([.2, .2, .2]), 'Frame', 16); cap((x, y), .45, z + .45 + h)
    for x, y, h in ((-15.5, 14., 6.), (24., 3., 5.)): cl.beam((x, y, z - .1), (x, y, z + h), .09, .09, (.5, .5, .5), 'Frame', up=(0, 1, 0)); [cl.beam((x - .5, y, z + h*k), (x + .5, y, z + h*k), .04, .04, (.5, .5, .5), 'Frame') for k in (.75, .88)]
    letters('DƏNİZ VAĞZALI', 0., -20.0, S.TOP + .75, 23.6, 1.75); letters('BAKI', -1., 20.3, S.TOP + .45, 8.6, 1.75, back=True)


def cap(c, r, z, n=16): a = np.linspace(0, 2*np.pi, n, endpoint=False); lay('Dark', np.column_stack([c[0] + np.cos(a)*r, c[1] + np.sin(a)*r, np.full(n, z)]), np.tile([0, 0, 1.], (n, 1)), [[0, i, i + 1] for i in range(1, n - 1)], np.zeros((n, 2)), (.03, .03, .03))


def letters(text, x, y, z, wide, high, back=False):
    """The name of the house in standing letters on thin legs; the shapes come from the font built into Blender."""
    import bpy
    s = -1. if back else 1.; c = bpy.data.curves.new('sign', 'FONT'); c.body = text; c.extrude = .11; c.offset = 0.; c.resolution_u = 3; c.align_x = 'CENTER'; o = bpy.data.objects.new('sign', c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); m = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    V = np.array([v.co[:] for v in m.vertices]); m.calc_loop_triangles(); F = np.array([t.vertices[:] for t in m.loop_triangles]); lo, hi = V.min(0), V.max(0); cap_ = .73; k = np.array([wide/(hi[0] - lo[0]), high/cap_/1.32, 1.]); P = (V - [(lo[0] + hi[0])/2, 0, 0])*k; W = np.column_stack([x + s*P[:, 0], y - s*P[:, 2], z + P[:, 1]])
    t = W[F]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); l = np.linalg.norm(n, axis=1); ok = l > 1e-7; t, n = t[ok], n[ok]/l[ok][:, None]; face = np.abs(n[:, 1]) > .9; lay('Panel', t.reshape(-1, 3), np.repeat(n, 3, 0), np.arange(len(t)*3).reshape(-1, 3), t.reshape(-1, 3)[:, [0, 2]]/2.4, np.where(np.repeat(face, 3)[:, None], [.80, .82, .84], [.45, .46, .47]))
    for u in np.linspace(-wide/2 + .5, wide/2 - .5, int(wide//.95)): cl.beam((x + u, y, S.ROOF), (x + u, y, z + .25), .05, .05, (.25, .25, .25), 'Frame', up=(0, 1, 0)); cl.beam((x + u, y + s*.9, S.ROOF), (x + u, y + s*.05, z + .2), .04, .04, (.25, .25, .25), 'Frame', up=(1, 0, 0))
    for h in (.12,): cl.beam((x - wide/2 + .06, y, z + h - .1), (x + wide/2 - .06, y, z + h - .1), .056, .06, (.25, .25, .25), 'Frame')
    o.to_mesh_clear(); bpy.data.objects.remove(o); bpy.data.curves.remove(c)


def pillars():
    for x in S.PILLARS:
        a, b, c, d = x - S.PW/2, x + S.PW/2, S.PF, S.PB; L = [(a, c), (b, c), (b, d), (a, d)]; Z = [S.FLOOR + .32, *np.arange(4.1, 12.6, 1.55), S.SOFFIT + .05]
        for i in range(4): f = Face(L[i], L[(i + 1) % 4]); U = marks(0, f.long, 1.28); h = .003*(i % 2)*np.r_[0, np.ones(len(Z) - 2), 0]; plates([[f.p(u, p), f.p(v, p), f.p(v, q), f.p(u, q)] for u, v in zip(U[:-1], U[1:]) for p, q in zip((Z + h)[:-1], (Z + h)[1:])], PANEL, [f.out]*((len(U) - 1)*(len(Z) - 1)), 'Panel', gap=.012, thick=.035)
        slab([(a - .04, c - .04), (b + .04, c - .04), (b + .04, d + .04), (a - .04, d + .04)], S.FLOOR - .1, S.FLOOR + .34, GRANITE, 'Granite')


def build(): roof(); pillars(); things()
