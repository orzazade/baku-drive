"""What stands at the foot: the low building that curls round the left side with its white frame, the bridge to the tower, three canopies on leaning legs, the doors, the brown cubes, the paving."""
import numpy as np
import mason, shape, tower
import curtain as cw, lattice as lt
from lattice import Face
from curtain import plate, shop, flat_wall, strip, unit

WHITE, GREY, STONE, LEG = (.86, .87, .87), (.40, .42, .44), (.44, .42, .39), (.58, .58, .57)
pt = lambda q, z: np.array([q[0], q[1], z], float)
P0, P1, P2, P3 = shape.BOX; E = unit(P1 - P0); N = np.array([-E[1], E[0]]); LONG = float(np.linalg.norm(P1 - P0))          # along the front of the frame, and into it
spot = lambda s, d, z: pt(P0 + E*s + N*d, z)
top = lambda s: shape.BOX_TOP[0] + (shape.BOX_TOP[1] - shape.BOX_TOP[0])*s/LONG
foot = lambda s: shape.BOX_FOOT[0] + (shape.BOX_FOOT[1] - shape.BOX_FOOT[0])*s/LONG


def quad(a, b, c, d, out, mat, tone, size=2.4):
    """Four corners that need not lie in one plane: two triangles."""
    for t in ((a, b, c), (a, c, d)): g = np.cross(t[1] - t[0], t[2] - t[0]); plate(t, g if g@np.asarray(out, float) > 0 else -g, mat, tone, size=size)


def round_bar(a, b, r, tone=LEG, mat='White', n=12, r2=None):
    a, b = np.asarray(a, float), np.asarray(b, float); d = unit(b - a); u = unit(np.cross(d, [0, 1., .1])); v = np.cross(d, u); w = 2*np.pi*(np.arange(n) + .5)/n; k = np.cos(w)[:, None]*u + np.sin(w)[:, None]*v; q = np.stack([a + k*r, a + np.roll(k, -1, 0)*r, b + np.roll(k, -1, 0)*(r2 or r), b + k*(r2 or r)], 1)
    cw.lay(mat, q.reshape(-1, 3), np.stack([k, np.roll(k, -1, 0), np.roll(k, -1, 0), k], 1).reshape(-1, 3), mason.quads(n), np.zeros((4*n, 2)), tone)


def frame():
    """The white frame: a body that hangs over the glass storey, open to the front, with a glass wall deep inside and two leaning columns."""
    S0, S1 = 2.3, LONG - 1.6; deep = 4.6; out = pt(-N, 0); f = lambda s, z, d=0.: spot(s, d, z); hi = lambda s: top(s) - 2.0; lo = lambda s: foot(s) + 2.1
    O = [f(0, foot(0)), f(LONG, foot(LONG)), f(LONG, top(LONG)), f(0, top(0))]; H = [f(S0, lo(S0)), f(S1, lo(S1)), f(S1, hi(S1)), f(S0, hi(S0))]
    for i in range(4): j = (i + 1) % 4; plate([O[i], O[j], H[j], H[i]], out, 'Tile', WHITE)
    I = [h + pt(N, 0)*(deep + .5) for h in H]
    for i, g in enumerate(((0, 0, 1.), pt(-E, 0), (0, 0, -1.), pt(E, 0))): j = (i + 1) % 4; plate([H[i], H[j], I[j], I[i]], g, 'Tile', np.array(WHITE)*(.86 if i else .7))
    A = np.arange(0, 16)*1.9 + .3; w = Face(lambda s, z: np.stack([P0[0] + E[0]*s + N[0]*(deep - .05), P0[1] + E[1]*s + N[1]*(deep - .05), np.broadcast_to(z, np.shape(s))], -1), out, lambda s, z: np.minimum(np.minimum(s - S0 + .1, S1 + .1 - s), np.minimum(hi(s) + .1 - z, z - lo(s) + .1))); z = np.arange(12., 30., 3.4)
    lt.panes(w, A, z[:-1], z[1:], kind='bare', tone=(.95,)*3, tilt=.002); lt.uprights(w, A, z[:-1], z[1:], tone=(.05, .055, .06)); lt.ledges(w, A, z, tone=(.05, .055, .06))
    plate([f(S0 - .2, 13., deep + .25), f(S1 + .2, 13., deep + .25), f(S1 + .2, top(S1) - 1.6, deep + .25), f(S0 - .2, top(S0) - 1.6, deep + .25)], out, 'Dark', (.012, .014, .016))
    for s in (4.2, 15.2): round_bar(f(s - .9, lo(s) - .4, 2.6), f(s + .5, hi(s) + .4, 2.6), .36, WHITE)
    c = [P0, P1, P2, P3]; T, F = shape.BOX_TOP, shape.BOX_FOOT
    for i in (1, 2, 3): j = (i + 1) % 4; a, b = c[i], c[j]; quad(pt(a, F[i]), pt(b, F[j]), pt(b, T[j]), pt(a, T[i]), np.cross(pt(b - a, 0), [0, 0, 1.]), 'Tile', np.array(WHITE)*(.80 if i == 3 else .95))
    quad(*[pt(q, z) for q, z in zip(c, T)], (0, 0, 1.), 'Tile', WHITE); quad(*[pt(q, z) for q, z in zip(c, F)], (0, 0, -1.), 'Tile', np.array(WHITE)*.78)
    # the glass storey below: it leans out, its foot is further in
    t = [f(3.5, 12.9, 1.2), f(LONG - .9, 12.9, 1.2), pt(P2 + [.05, -.05], 12.9), pt(P3 + E*3. + N*1., 12.9)]; b = [f(8.5, -3., 6.2), f(LONG - 3.4, -3., 6.2), pt(P2 + [.05, -.05], -3.), pt(P3 + E*7. + N*.5, -3.)]
    for i in (0, 1, 3): j = (i + 1) % 4; shop(flat_wall((b[i], b[j], t[j], t[i]), np.cross(b[j] - b[i], [0, 0, 1.])), -3., 12.9, (1.7, 3.2), .66, nudge=.006*(i % 2))
    for i in range(4): cw.post(b[i], t[i], b[i - 1], b[(i + 1) % 4], .10)
    cw.post(pt(shape.INNER[0], -3.), pt(shape.INNER[0], 17.2), pt(P3, 0), pt(shape.INNER[1], 0), .12); cw.post(pt(shape.INNER[0], 16.9), pt(shape.INNER[0], 20.06), pt(P3, 0), pt(shape.INNER[1], 0), .42, 'Tile', WHITE)
    for a, b_, e in ((b[0] + pt(-E*.5, 0), t[0] + pt(-E*.6, 0), E), (b[1] + pt(E*.6, 0), t[1] + pt(E*.5, 0), E)): strip([a, b_], [pt(e, 0)]*2, [out]*2, ((-.35, .35), (-.8, .75)), mat='Tile', tone=np.array(WHITE)*.72)


def lines(poly): return list(zip(poly[:-1], poly[1:]))


def roof(q): return np.interp(np.asarray(q, float)[..., 1], shape.SLOPE[0], shape.SLOPE[1])


def wing():
    """The long low body behind the frame, 20 m high in front and sinking towards its tail. Its inner side is glass under a white band; the outer side is plates with rows of windows
    (seen in no photograph since it was finished; made like the rest)."""
    inner, outer = [np.array(q, float) for q in shape.INNER], [np.array(q, float) for q in shape.OUTER]; ring = np.array(inner + outer); up = np.array([0, 0, 1.]); W = np.array(WHITE); face, core = cw.inset(ring, -.16), cw.inset(ring, .5); m0 = len(inner)
    for k, (a, b) in enumerate(lines(inner)):
        n = unit(np.cross(pt(b - a, 0), up)); za, zb = roof(a), roof(b); g = min(za, zb) - 2.8; shop(flat_wall((pt(a, -3.), pt(b, -3.), pt(b, g), pt(a, g)), n), -3., g, (1.85, 3.4), .84, nudge=.005*(k % 2)); f0, f1, c0, c1 = face[k], face[k + 1], core[k], core[k + 1]; low = min(g, min(roof(inner[max(k - 1, 0)]), za) - 2.8, min(zb, roof(inner[min(k + 2, m0 - 1)])) - 2.8) - .1
        plate([pt(f0, low), pt(f1, low), pt(f1, zb), pt(f0, za)], n, 'Tile', W); plate([pt(f0, low), pt(f1, low), pt(c1, low), pt(c0, low)], -up, 'Tile', W*.7); quad(pt(f0, za), pt(f1, zb), pt(c1, zb), pt(c0, za), up, 'Tile', W); quad(pt(c0, za), pt(c1, zb), pt(c1, zb - 1.2), pt(c0, za - 1.2), -n, 'Tile', W*.8)
        if k: cw.post(pt(a, -3.), pt(a, g + .1), pt(inner[k - 1], 0), pt(b, 0), .10)
    high = [float(roof(q)) for q in outer]; high[-1], high[-2] = shape.BOX_TOP[3], .55*shape.BOX_TOP[3] + .45*high[-2]
    wrap = [(inner[-1], outer[0])] + lines(outer); a, b = outer[-1], inner[0]; plate([pt(a, -3.), pt(b, -3.), pt(b, 20.), pt(a, 20.)], np.cross(pt(b - a, 0), up), 'Tile', W*.8)
    for k, (a, b) in enumerate(wrap):
        z0, z1 = (float(roof(a)), high[0]) if k == 0 else (high[k - 1], high[k]); L = float(np.linalg.norm(b - a)); m = min(z0, z1); H = [[(.8, z), (L - .8, z), (L - .8, z + 2.3), (.8, z + 2.3)] for z in (4.6, 9.4, 14.2) if z + 3.2 < m] if L > 6 else []; n = unit(np.cross(pt(b - a, 0), up)); u0, u1 = pt(a, z0), pt(b, z1)
        cw.clad(pt(a, 0.), pt(b, 0.), pt(b, m), pt(a, m), H, 'Tile', W*.96, deep=.45, glass=(1.8, 2.3), dark=.7); plate([pt(a, -3.), pt(b, -3.), pt(b, 0.), pt(a, 0.)], n, 'Pave', STONE)
        if abs(z1 - z0) > .02: plate([pt(a, m), pt(b, m), u1 if z1 > z0 else u0], n, 'Tile', W*.96)
        c0, c1 = core[m0 - 1 + k], core[(m0 + k) % len(ring)]; quad(u0, u1, pt(c1, z1), pt(c0, z0), up, 'Tile', W); quad(pt(c0, z0), pt(c1, z1), pt(c1, float(roof(b)) - 1.2), pt(c0, float(roof(a)) - 1.2), -n, 'Tile', W*.8); plate([pt(a, .1) - n*.9, pt(b, .1) - n*.9, pt(b, min(m, float(roof(b))) - 1.4) - n*.9, pt(a, min(m, float(roof(a))) - 1.4) - n*.9], n, 'Dark', (.012, .014, .016))
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector
    for a, z, b, c in ((inner[-1], roof(inner[-1]) + .05, inner[-2], outer[0]), (outer[-1], shape.BOX_TOP[3] + .06, outer[-2], inner[0])): cw.post(pt(a, -3.), pt(a, float(z)), pt(b, 0), pt(c, 0), .42, 'Tile', W)
    cw.strip([pt(P3, 19.), pt(P3, shape.BOX_TOP[3] + .08)], [pt(E, 0)]*2, [pt(N, 0)]*2, ((-.15, 1.), (-1., .60)), mat='Tile', tone=W)
    p = cw.inset(ring, .45); T = [tuple(f) for f in tessellate_polygon([[Vector((*q, 0)) for q in p]])]
    for t in T: q = [pt(p[i], float(roof(p[i])) - .9) for i in t]; g = np.cross(q[1] - q[0], q[2] - q[0]); plate(q, g if g[2] > 0 else -g, 'Roof', (.40, .40, .39))
    r = np.random.default_rng(5)
    for x, y, w, l, h in ((-46., -26., 9., 7., 2.2), (-53., -14., 5., 9., 1.8), (-50., 12., 8., 6., 2.6), (-40., 29., 6., 6., 2.2)): a = r.uniform(-.3, .3); c, s_ = np.cos(a), np.sin(a); z = float(roof((x, y + l/2))); cw.block([(x + u*w/2*c - v*l/2*s_, y + u*w/2*s_ + v*l/2*c) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))], z - 2.2, z - .9 + h, 0., mat='Tile', tone=GREY, rim=.15, sink=.2)
    # the canopy and the turning door in the front of the glass
    a, b = inner[0], inner[1]; d = unit(b - a); n = np.array([d[1], -d[0]]); q = lambda s, o: a + d*s + n*o; cw.slab([q(-3., .05), q(-3., 3.6), q(21.2, 3.6), q(21.2, .05)], 5.75, 6.75, 'White', WHITE)
    cw.slab([q(3.2, .02), q(3.2, 2.3), q(8.6, 2.3), q(8.6, .02)], 3.5, 3.95, 'White', WHITE)
    for s in (3.3, 8.5): cw.block([q(s - .12, .0), q(s - .12, 2.2), q(s + .12, 2.2), q(s + .12, .0)], -3., 3.52, 0., mat='Metal', tone=GREY, rim=.02, sink=.01)
    round_bar(pt(q(5.9, .9), -.5), pt(q(5.9, .9), 3.5), 1.35, (.10, .13, .14), 'Glass', 20)


def bridge():
    """The dark glass passage between the low building and the tower."""
    p = [(-29.6, -13.4), (-14.2, -13.4), (-14.2, -.5), (-34., -.5)]; cw.block(p, -3., 12.2, 0., glassy=(0, 2), mat='Tile', tone=WHITE, rim=.4, sink=.6, dark=.58, rooftone=(.25, .25, .25))
    cw.slab([(-30.2, -13.95), (-13.9, -13.95), (-13.9, -13.45), (-30.2, -13.45)], 11.7, 12.35, 'Tile', WHITE); cw.slab([(-30.2, -14.6), (-15.2, -14.6), (-15.2, -13.45), (-30.2, -13.45)], 5.2, 5.75, 'White', GREY)


def canopy(x, y, h):
    """A flat tray whose underside runs together to a point, on four leaning legs."""
    (x0, x1), (y0, y1) = x, y; c = 1.6; o = [(x0, y0 + c), (x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c)]; o = np.array(o); m = np.array([(x0 + x1)/2, (y0 + y1)/2]); i = m + (o - m)*[.40, .42]; n = len(o); cw.top(o, h, 'White', np.array(WHITE)*.95)
    for k in range(n):
        j = (k + 1) % n; a, b = o[k], o[j]; plate([pt(a, h - .62), pt(b, h - .62), pt(b, h), pt(a, h)], np.cross(pt(b - a, 0), [0, 0, 1.]), 'White', WHITE); quad(pt(a, h - .62), pt(b, h - .62), pt(i[j], h - 2.0), pt(i[k], h - 2.0), pt(a + b - 2*m, -40.), 'White', np.array(WHITE)*.72)
    cw.top(i, h - 2.0, 'White', np.array(WHITE)*.6, up=False); w, d = (x1 - x0)*.33, (y1 - y0)*.30
    for u in (-1, 1):
        for v in (-1, 1): round_bar((m[0] + u*w, m[1] + v*d, -3.), (m[0] + u*1.1, m[1] + v*.9, h - 1.3), .40, LEG)


def doors():
    """Two glass porches under the canopies."""
    for x0, x1, y0, y1 in ((-1.2, 5.8, -20.6, -15.2), (11.6, 17.4, -18.2, -13.6)): cw.block([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], -3., 3.9, 0., glassy=(0, 1, 3), mat='White', tone=WHITE, rim=.2, sink=.15, dark=.5, rooftone=(.45, .45, .45)); cw.slab([(x0 - .3, y0 - .3), (x1 + .3, y0 - .3), (x1 + .3, y1), (x0 - .3, y1)], 3.55, 4.05, 'White', WHITE)


def cubes():
    """Six dark cubes behind brown slats, on pale plinths, in a row on the right."""
    c = np.array(shape.CUBES); t = unit(c[-1] - c[0]); n = np.array([t[1], -t[0]]); a, b = 4.1, 3.2
    for m in c:
        q = lambda s, o: m + t*s + n*o; o = [q(-a, -b), q(-a, b), q(a, b), q(a, -b)]; o = o if mason.area(o) > 0 else o[::-1]; cw.slab([m + (np.array(p) - m)*1.03 for p in o], -3., .75, 'Pave', (.60, .59, .56)); box = [q(-a + .2, -b + .2), q(-a + .2, b - .2), q(a - .2, b - .2), q(a - .2, -b + .2)][::-1]; box = box if mason.area(box) > 0 else box[::-1]; cw.slab(box, .75, 5.5, 'Dark', (.02, .017, .015)); cw.slab(o, 5.5, 5.78, 'White', WHITE)
        for i in range(4):
            u, v = np.array(o[i]), np.array(o[(i + 1) % 4]); L = np.linalg.norm(v - u); d = (v - u)/L; g = np.array([d[1], -d[0]]); k = round(L/.36)
            for s in (np.arange(k) + .5)*L/k: p = u + d*s - g*.12; strip([pt(p, .75), pt(p, 5.5)], [pt(d, 0)]*2, [pt(g, 0)]*2, ((-.09, .09), (-.05, .10)), mat='Wood', tone=np.array([.095, .058, .040])*mason.rng.uniform(.85, 1.15), caps=False)


def paving():
    p = np.array([(-22., -37.), (33., -37.), (37., -13.), (31., -2.), (-14., -2.), (-22., -15.)]); cw.slab(p, -3., .10, 'Pave', STONE)


def build(): frame(); wing(); bridge(); doors(); cubes(); paving(); [canopy(*c) for c in shape.CANOPIES]


def hull():
    r = [np.array(q, float) for q in shape.INNER + shape.OUTER]; lay = lambda p, z: np.column_stack([np.array(p), np.broadcast_to(z, len(p))]); tower.solid([lay(r, -3.), lay(r, roof(r))]); c = [P0, P1, P2, P3]; tower.solid([lay(c, shape.BOX_FOOT), lay(c, shape.BOX_TOP)])
    b = [spot(8.5, 6.2, 0)[:2], spot(LONG - 3.4, 6.2, 0)[:2], P2, P3 + E*7.]; t = [spot(3.5, 1.2, 0)[:2], spot(LONG - .9, 1.2, 0)[:2], P2, P3 + E*3.]; tower.solid([lay(b, -3.), lay(t, 12.9)]); mason.hull_prism([(-29.6, -13.4), (-14.2, -13.4), (-14.2, -.5), (-34., -.5)], -3., 12.2)
    for (x0, x1), (y0, y1), h in shape.CANOPIES:
        mason.hull_box(x0, x1, y0, y1, h - 1.3, h); mx, my, w, d = (x0 + x1)/2, (y0 + y1)/2, (x1 - x0)*.33, (y1 - y0)*.30
        for u in (-1, 1):
            for v in (-1, 1): k = lambda x, y, z: np.array([(x - .4, y - .4, z), (x + .4, y - .4, z), (x + .4, y + .4, z), (x - .4, y + .4, z)]); tower.solid([k(mx + u*w, my + v*d, -3.), k(mx + u*1.1, my + v*.9, h - 1.2)])
    for x0, x1, y0, y1 in ((-1.2, 5.8, -20.6, -15.2), (11.6, 17.4, -18.2, -13.6)): mason.hull_box(x0, x1, y0, y1, -3., 4.)
    c = np.array(shape.CUBES); t = unit(c[-1] - c[0]); n = np.array([t[1], -t[0]])
    for m in c: mason.hull_prism([m - t*4.1 - n*3.2, m + t*4.1 - n*3.2, m + t*4.1 + n*3.2, m - t*4.1 + n*3.2], -3., 5.78)
