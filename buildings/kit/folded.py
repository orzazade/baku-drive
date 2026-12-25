"""Metal fronts of the 1970s, dressed again: folded plates with diamonds, white bands between rows of windows, glass halls behind thin posts, letters on a roof edge.
Local axes are those of mason.py: u to the right seen from outside, d out of the wall, z up."""
import numpy as np
from math import hypot
import mason as m

rng = np.random.default_rng(1977)


def tri(mat, T, tone, way=(0, 1, 0)):
    """Loose triangles that look roughly `way`. T: (n, 3, 3)."""
    T = np.asarray(T, float).reshape(-1, 3, 3); g = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); g /= np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]; g = np.where((g@np.asarray(way, float) < 0)[:, None], -g, g)
    tone = np.broadcast_to(np.asarray(tone, float), (len(T), 3)); V = T.reshape(-1, 3); m.put(mat, V, np.repeat(g, 3, 0), np.arange(len(V)).reshape(-1, 3), (V[:, [0, 2]] + V[:, [1, 1]]*.3)/m.TILE, np.repeat(tone, 3, 0))


def fold(u0, u1, z0, z1, d, wide=.90, rows=2, out=.10, nib=.20, white=(.78, .79, .80), dark=(.20, .205, .215), mat='HeroPanel'):
    """Folded plates: upright seams every half `wide`, between them faces that swell towards the middle line of each pair of rows, where a dark diamond sits. Closed towards the
    frame: along the rim all stands at d."""
    n = max(1, round((u1 - u0)/wide)); w = (u1 - u0)/n; h = (z1 - z0)/rows; T, C, D = [], [], []; white, dark = np.array(white), np.array(dark); k = nib*h if nib < 1 else nib
    for r in range(rows):
        up = r % 2 == 1; a, b = z0 + r*h, z0 + (r + 1)*h                          # rows meet in pairs: the diamonds lie between row 0 and 1, 2 and 3; the short triangles at the other edges
        zm, zt = (a, b) if up else (b, a); s = 1. if up else -1.                       # zm: the line with the diamonds
        for i in range(n):
            x = u0 + i*w; P = lambda q, z, e: (x + q*w, d + e, z); shade = white*(1 + rng.normal(0, .018))
            L, R, A = (.25, zm), (.75, zm), (.5, zm + s*k); L2, R2 = (.25, zt), (.75, zt); B0, B1 = (0., zt - s*k), (1., zt - s*k)
            D.append([P(*L, 0), P(*R, 0), P(*A, out)]); T += [[P(*L2, 0), P(*R2, 0), P(*A, out)], [P(*L, 0), P(*A, out), P(*L2, 0)], [P(*R, 0), P(*A, out), P(*R2, 0)], [P(*L, 0), P(*L2, 0), P(*B0, out)], [P(*R, 0), P(*R2, 0), P(*B1, out)], [P(0, zm, 0), P(*L, 0), P(*B0, out)], [P(*R, 0), P(1, zm, 0), P(*B1, out)]]
            C += [shade, shade*.86, shade*.86, shade*.86, shade*.86, shade, shade]; D += [[P(0, zt, 0), P(*L2, 0), P(*B0, out)], [P(*R2, 0), P(1, zt, 0), P(*B1, out)]]
    tri(mat, T, np.array(C)); tri(mat, D, dark)
    S = u0 + (np.arange(2*n) + .5)*w/2; V = [(x + q, d + .0025, z) for x in S for q, z in ((-.007, z0), (.007, z0), (.007, z1), (-.007, z1))]; m.put(mat, V, [(0, 1, 0)]*len(V), m.quads(len(S)), [(0, 0)]*len(V), dark*.55)          # the open joints between the plates
    e = [z0 + r*h for r in range(1, rows)]                                                 # the seams, thin dark lines that lie on the plates' edges
    m.boxes([((u0 + u1)/2, d + .001, z) for z in e] or [(u0, d - .05, z0 + .1)], (u1 - u0 if e else .01, .012, .012), mat, tone=dark)


def fascia(u0, u1, z0, z1, d, wide=.90, rows=2, top=.34, foot=.24, ends=(0., 0.), white=(.78, .79, .80), rim=.07, back=.30, **k):
    """A roof edge: a smooth rim above and below, folded plates between, plain pieces `ends` wide at the corners."""
    a, b = u0 + ends[0], u1 - ends[1]; fold(a, b, z0 + foot, z1 - top, d, wide, rows, white=white, **k); w = np.array(white); e = d + rim + .14
    for q0, q1, dd in ((z1 - top, z1, e + .03), (z0, z0 + foot, e)): m.box(u0 - (.0), u1 + .0, d - back, dd, q0, q1, mat='HeroPanel', tone=w*.97, bevel=.012)
    for l, r in ((u0, a), (b, u1)):
        if r - l > .02: m.box(l, r, d - back, e, z0 + foot, z1 - top, mat='HeroPanel', tone=w*.96, bevel=0)


def panels(u0, u1, z0, z1, d, holes=(), size=(1.2, 1.3), tone=(.5, .5, .5), mat='HeroPanel', gap=.012, even=.03, zs=None, us=None, deep=.03, stagger=0.):
    """Flat plates with open joints and a dark sheet behind them. holes: rectangles (u0, u1, z0, z1)."""
    us = np.linspace(u0, u1, max(1, round((u1 - u0)/size[0])) + 1) if us is None else np.asarray(us); zs = np.linspace(z0, z1, max(1, round((z1 - z0)/size[1])) + 1) if zs is None else np.asarray(zs); H = [m.rect((a + b)/2, b - a, c, e) for a, b, c, e in holes]; P = []
    for j, (c, e) in enumerate(zip(zs, zs[1:])):
        q = us if not (stagger and j % 2) else np.unique(np.clip(np.concatenate([[u0], us + stagger*(us[1] - us[0]), [u1]]), u0, u1))
        for a, b in zip(q, q[1:]):
            if b - a < .05: continue
            l, r = a + gap/2*(a > u0 + 1e-6), b - gap/2*(b < u1 - 1e-6); lo, hi = c + gap/2*(c > z0 + 1e-6), e - gap/2*(e < z1 - 1e-6); p = [[(l, lo), (r, lo), (r, hi), (l, hi)]]
            for h in H:
                if h[0][0] < r and h[1][0] > l and h[0][1] < hi and h[2][1] > lo: p = m.outside(p, h)
            t = np.asarray(tone)*(1 + rng.normal(0, even))
            for x in p: m.flat(x, d, mat, t)
    b = [[(u0, z0), (u1, z0), (u1, z1), (u0, z1)]]
    for h in H: b = m.outside(b, h)
    for x in b: m.flat(x, d - deep, mat, np.asarray(tone)*.25)
    for a, b_, c, e in holes: m.around(m.rect((a + b_)/2, b_ - a, c, e), [(0, -.16), (0, 0.)], d, mat, skip_foot=False, tone=np.asarray(tone)*.9)


def window(u0, u1, z0, z1, d, n=1, bar=.05, tone=(.30, .29, .26), kind=None, rail=None, frame=.05):
    """A flat window: a frame, n panes side by side with posts between them, a rail."""
    tone = np.asarray(tone)*rng.uniform(.92, 1.08); g = d - .05; us = np.linspace(u0 + frame, u1 - frame, n + 1)
    m.boxes([((u0 + u1)/2, d - .03, z0 + frame/2), ((u0 + u1)/2, d - .03, z1 - frame/2)] + [(x, d - .03, (z0 + z1)/2) for x in (u0 + frame/2, u1 - frame/2)] + [(x, d - .035, (z0 + z1)/2) for x in us[1:-1]], [(u1 - u0, .07, frame)]*2 + [(frame, .066, z1 - z0 - 2*frame)]*2 + [(bar, .056, z1 - z0 - 2*frame)]*(n - 1), 'HeroMetal', tone, bevel=0)
    if rail: m.boxes([((u0 + u1)/2, d - .037, z) for z in rail], (u1 - u0 - 2*frame, .05, bar), 'HeroMetal', tone, bevel=0)
    k = m.rng.integers(0, 32) if kind is None else m.rng.choice(kind); cx, cy = k % m.CELLS[0], k//m.CELLS[0]; dirt = rng.uniform(.5, .85); w = u1 - u0
    for a, b in zip(us, us[1:]):
        tu, tz = rng.normal(0, .004, 2); c = (a + b)/2; V = [(x, g + (x - c)*tu + (z - (z0 + z1)/2)*tz, z) for x, z in ((a, z0 + frame), (b, z0 + frame), (b, z1 - frame), (a, z1 - frame))]; s = [np.clip((x - u0)/w, .01, .99) for x in (a, b, b, a)]; t = (.01, .01, .99, .99)
        m.put('HeroPane', V, [(-tu, 1, -tz)]*4, m.quads(1), [((cx + x)/m.CELLS[0], (cy + y)/m.CELLS[1]) for x, y in zip(s, t)], (dirt,)*3)


def glasswall(u0, u1, z0, z1, d, step=1.5, rows=(1.,), tone=(.22, .22, .23), kinds=(0, 1, 8, 9, 16, 17), post=.06, deep=.14):
    """Tall panes behind thin posts and rails. rows: where the rails lie, as parts of the height, the last 1."""
    n = max(1, round((u1 - u0)/step)); U = np.linspace(u0, u1, n + 1); Z = z0 + (z1 - z0)*np.concatenate([[0], rows]); g = d - .05; t = np.asarray(tone)
    m.boxes([(x, d - deep/2 + .04, (z0 + z1)/2) for x in U], (post, deep, z1 - z0), 'HeroMetal', t, bevel=0); m.boxes([((u0 + u1)/2, d - deep/2 + .035, z) for z in Z], (u1 - u0, deep - .012, post), 'HeroMetal', t*1.05, bevel=0); dirt = rng.uniform(.55, .85)
    for a, b in zip(U, U[1:]):
        for c, e in zip(Z, Z[1:]):
            k = rng.choice(kinds); cx, cy = k % m.CELLS[0], k//m.CELLS[0]; tu, tz = rng.normal(0, .0035, 2); q = (a + b)/2, (c + e)/2; f = rng.random() < .5
            V = [(x, g + (x - q[0])*tu + (z - q[1])*tz, z) for x, z in ((a, c), (b, c), (b, e), (a, e))]; s = (.01, .99, .99, .01) if f else (.99, .01, .01, .99); m.put('HeroPane', V, [(-tu, 1, -tz)]*4, m.quads(1), [((cx + x)/m.CELLS[0], (cy + y)/m.CELLS[1]) for x, y in zip(s, (.01, .01, .99, .99))], (dirt,)*3)


def letters(text, u, z, d, high, deep=.12, tone=(.8, .8, .8), mat='HeroPanel', long=None, middle=False):
    """Block letters that stand on an edge, from Blender's own typeface. u: where they begin (or their middle). long: how long the line shall be. Returns its length."""
    import bpy
    c = bpy.data.curves.new('t', 'FONT'); c.body = text; c.extrude = .5; c.offset = .018; c.resolution_u = 3; c.space_character = 1.09; o = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(o); dg = bpy.context.evaluated_depsgraph_get(); me = o.evaluated_get(dg).to_mesh(); me.calc_loop_triangles()
    V = np.array([v.co[:] for v in me.vertices]); F = np.array([t.vertices[:] for t in me.loop_triangles]); s = high/.70; wide = long/(np.ptp(V[:, 0])*s) if long else 1.; L = np.ptp(V[:, 0])*s*wide; P = np.stack([u - (L/2 if middle else 0) + (V[:, 0] - V[:, 0].min())*s*wide, d + V[:, 2]*deep, z + V[:, 1]*s], 1)
    T = P[F]; g = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); g0 = np.cross(V[F][:, 1] - V[F][:, 0], V[F][:, 2] - V[F][:, 0]); l = np.linalg.norm(g, axis=1); ok = l > 1e-9; T, g0 = T[ok], g0[ok]; nn = np.stack([g0[:, 0], g0[:, 2], g0[:, 1]], 1); nn /= np.maximum(np.linalg.norm(nn, axis=1), 1e-12)[:, None]
    m.put(mat, T.reshape(-1, 3), np.repeat(nn, 3, 0), np.arange(len(T)*3).reshape(-1, 3), np.zeros((len(T)*3, 2)), tone); bpy.data.objects.remove(o); return L
