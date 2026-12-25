"""Round the house: the terrace on its dark stone wall, stairs with pale slabs between them, rails, the lower front step, the beige walls on the pavement, letters, and the hull for cars."""
import numpy as np
import shape as sh, ring, way, mason
import curtain as cw
from curtain import lay, unit
from mason import quads
from shape import FOOT, S
from skin import FRAME, PIPE, GROUND

SLATE, FLOORING, STEP = np.array([.085, .11, .145]), np.array([.30, .30, .295]), np.array([.13, .15, .18]); PALE, BEIGE = np.array([.68, .68, .66]), np.array([.45, .385, .305]); GREENISH = np.array([.055, .165, .150])          # the glass of the rails
DEEP = GROUND                                       # three metres under the street


def corner(d):
    s = np.linspace(sh.LONG - 6, sh.LONG + 18, 481); a = np.radians(sh.TURN); q = FOOT.at(S(s), 0., d); v = -(q[:, 0] - sh.MIDDLE[0])*np.sin(a) + (q[:, 1] - sh.MIDDLE[1])*np.cos(a); return float(np.interp(sh.BACK + sh.lean(0.) + d, v, s))
OUT = float(sh.edge(190.))


def terrace():
    c = corner(OUT); s = np.unique(np.round(np.concatenate([np.arange(-186, 187, 2.), [-49.7, -49.6, -13.4, -13.3, 8.9, 9.]]), 3)); e = sh.edge(s); s, e = np.concatenate([[-c], s, [c]]), np.concatenate([[OUT], e, [OUT]]); ci = corner(-.9); si = np.where(np.abs(s) == c, np.sign(s)*ci, s)
    I, E = FOOT.at(S(si), 0., -.9), FOOT.at(S(s), 0., e); low = [0, 0, DEEP]; P = np.stack([I, E, E + low, I + low], 1); ring.loft(P, 'HeroPave', FLOORING, True, 3., skip=(1, 2, 3)); ring.loft(P, 'HeroPave', SLATE, True, 3., skip=(0,))
    # a proud stone edge, open where stairs lead down
    for a, b in open_edges(): q = np.linspace(a, b, max(1, int((b - a)/2.)) + 1); d = sh.edge((q[:-1] + q[1:])/2); way.boxes(FOOT, S(q[:-1]), S(q[1:]), -.38, .06, d - .42, d + .07, 'HeroPave', SLATE*1.35, .03, 3.); front = a > -13.4 and b < 9; rail_steel(q, d - .15) if front else rail_glass(q, d - .15, .06, 1.12)
    p = [FOOT.at(S(s_*(corner(OUT - .15))), 0., OUT - .15) for s_ in (1, -1)]; n = 30; q = np.linspace(0, 1, n + 1); L = np.linalg.norm(p[1] - p[0]); line = way.Way(np.array([p[0][:2], p[1][:2]])); z = sh.FLOOR; way.boxes(line, q[:-1]*L + .02, q[1:]*L - .02, z - .05, z + 1.05, -.015, .015, 'HeroSteel', GREENISH); way.boxes(line, 0, L, z + 1.05, z + 1.12, -.03, .03, 'HeroSteel', PIPE)


def open_edges():
    """Pieces of the edge of the terrace between the stairs, on both sides as far as the back corner."""
    c = corner(OUT) - .4; x = -c; out = []
    for a, b in sorted(list(sh.STAIRS) + [(p - .01, q + .01) for p, q in sh.SLABS]) + [(c, c)]:
        if a - x > .5: out.append((x + .06, a - .06))
        x = max(x, b)
    r = []
    for a, b in out:                                # cut where the edge jumps
        k = [a] + [t for t in (-13.35, 8.95) if a < t < b] + [b]; r += [(u + (.1 if u in (-13.35, 8.95) else 0), v - (.1 if v in (-13.35, 8.95) else 0)) for u, v in zip(k[:-1], k[1:])]
    return r


def rail_glass(q, d, z0, z1):
    """Panes of glass with a steel rail on top; q: marks along the wall."""
    d = np.broadcast_to(d, (len(q) - 1,)); a, b = q[:-1], q[1:]; m = np.maximum(1, np.round((b - a)/1.5)).astype(int); u0 = np.concatenate([np.linspace(x, y, n + 1)[:-1] for x, y, n in zip(a, b, m)]); u1 = np.concatenate([np.linspace(x, y, n + 1)[1:] for x, y, n in zip(a, b, m)]); D = np.repeat(d, m)
    way.boxes(FOOT, S(u0 + .015), S(u1 - .015), z0 - .1, z1 - .07, D - .015, D + .015, 'HeroSteel', GREENISH, .05); way.boxes(FOOT, S(a), S(b), z1 - .07, z1, d - .03, d + .03, 'HeroSteel', PIPE)


def rail_steel(q, d):
    s = np.arange(q[0] + .1, q[-1], 1.5); d = float(d[0]); ring.tubes(FOOT.at(S(s), 0., d), FOOT.at(S(s), 1.05, d), .024, 'HeroSteel', PIPE, 5)
    for z, r in ((1.05, .028), (.7, .012), (.38, .012)): k = np.linspace(q[0], q[-1], 24); ring.pipe(FOOT.at(S(k), z, d), r, [0, 0, 1.], 'HeroSteel', PIPE, 5)


def stairs():
    R = -sh.FLOOR/sh.STEPS
    for a, b in sh.STAIRS:
        e = float(sh.edge((a + b)/2)); p = [(e - .25, R)] + [q for i in range(sh.STEPS - 1) for q in ((e + (i + 1)*sh.TREAD, R*(i + 1)), (e + (i + 1)*sh.TREAD, R*(i + 2)))][:-1] + [(e + (sh.STEPS - 1)*sh.TREAD, DEEP), (e - .25, DEEP)]
        s = np.linspace(a, b, max(2, int((b - a)/2.) + 1)); P = np.stack([np.stack([FOOT.at(S(x), z, d) for d, z in p]) for x in s]); n = len(p); ring.loft(P, 'HeroPave', np.array([STEP*(1.35 if i % 2 == 0 else .8) for i in range(n)]), size=3., skip=(n - 2, n - 1))
        end = e + sh.STEPS*sh.TREAD; mid = [(a + b)/2] if b - a > 9.5 else []
        for x in [a - .16, b + .16]: cheek(x - .16, x + .16, e, end, .30, SLATE*1.2, 'HeroPave')
        for x in [a - .16, b + .16] + mid: handrail(x, e, end, .30 if x not in mid else 0.)
    for a, b in sh.SLABS: e = float(sh.edge((a + b)/2)); cheek(a - .38, b + .38, e, e + sh.STEPS*sh.TREAD - .4, .34, PALE, 'HeroStone')


def cheek(a, b, e, end, high, tone, mat):
    """A sloping slab beside or between stairs, with a short upright front."""
    k = np.linspace(a, b, max(2, int((b - a)/1.6) + 1)); q = [(e - .45, high - .02), (e + .05, high - .02), (end, -sh.FLOOR + high + .10), (end, DEEP), (e - .45, DEEP)]; P = np.stack([np.stack([FOOT.at(S(x), z, d) for d, z in q]) for x in k]); ring.loft(P, mat, tone, size=3. if mat == 'HeroPave' else 9., skip=(3,))


def handrail(s, e, end, up):
    f = np.linspace(0, 1, 6); d, z = e + (end - .25 - e)*f, up - (sh.FLOOR - .1)*f; low, top = FOOT.at(S(s), z - .2, d), FOOT.at(S(s), z + .92, d); ring.tubes(low, top, .024, 'HeroSteel', PIPE, 5); P = np.vstack([FOOT.at(S(s), up + .92, e - .35)[None], top, FOOT.at(S(s), z[-1] + .92, end + .1)[None]])
    side = FOOT.at(S(s + .5), 0, 0) - FOOT.at(S(s), 0, 0); ring.pipe(P, .028, side, 'HeroSteel', PIPE, 6); ring.pipe(P - [0, 0, .42], .016, side, 'HeroSteel', PIPE, 4)


def plinth():
    a, b, out, z = sh.PLINTH; s = np.linspace(a, b, 14); prof = [(11., z), (out, z), (out, z - .42), (out - .12, z - .42), (out - .12, DEEP), (11., DEEP)]; P = np.stack([np.stack([FOOT.at(S(x), h, d) for d, h in prof]) for x in s]); ring.loft(P, 'HeroPave', np.array([FLOORING, SLATE*1.5, SLATE, SLATE, SLATE, SLATE]), size=3.); q = np.linspace(a + .15, b - .15, 15); rail_glass(q, out - .2, z, z + 1.6)
    rail_glass(np.linspace(a + .5, b - .5, 15), out - 2.6, z, z + 1.78)                      # a second line of panes beside the ramp
    for x in (a + .2, b - .2):                      # the glass turns back towards the terrace
        d = np.linspace(12.15, out - .23, 5); F = np.array([FOOT.at(S(x), 0., t) for t in d]); line = way.Way(F[[0, -1], :2]); L = line.long; h = np.linspace(0, L, 5); way.boxes(line, h[:-1] + .015, h[1:] - .015, sh.FLOOR + z - .1, sh.FLOOR + z + 1.53, -.015, .015, 'HeroSteel', GREENISH); way.boxes(line, 0, L, sh.FLOOR + z + 1.53, sh.FLOOR + z + 1.6, -.03, .03, 'HeroSteel', PIPE)
    c, h = sh.BLOCK; p = sh.place(c); inner = p + unit(p.mean(0) - p)*.62; z1 = h + sh.FLOOR
    for i in range(4): j = (i + 1) % 4; ring.loft(np.stack([np.array([[*p[k], -3.], [*p[k], z1], [*inner[k], z1], [*inner[k], -3.]]) for k in (i, j)]), 'HeroStone', BEIGE, size=9., skip=(3,), caps=False)
    q = np.column_stack([inner, np.full(4, z1 - .45)]); lay('HeroPave', q, np.tile([0, 0, 1.], (4, 1)), np.array([[0, 1, 2], [0, 2, 3]]), q[:, :2]/3., STEP*.8); lay('HeroPave', q - [0, 0, 1.5], np.tile([0, 0, -1.], (4, 1)), np.array([[0, 1, 2], [0, 2, 3]]), q[:, :2]/3., STEP*.8)


def write(text, o, right, up, high, mat, tone, deep=.04):
    """Standing letters from Blender's own typeface, their middle at o. right, up: directions in the face."""
    import bpy
    c = bpy.data.curves.new('t', 'FONT'); c.body = text; c.align_x = 'CENTER'; c.size = high/.70; c.extrude = deep/2; c.resolution_u = 3; b = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(b); me = b.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); me.calc_loop_triangles()
    V = np.array([v.co for v in me.vertices]); F = np.array([t.vertices for t in me.loop_triangles]); r, u = unit(np.asarray(right, float)), np.asarray(up, float); u = unit(u - (u@r)*r); W = np.asarray(o) + V[:, :1]*r + V[:, 1:2]*u + V[:, 2:]*np.cross(r, u); q = W[F]; g = unit(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]))
    lay(mat, q.reshape(-1, 3), np.repeat(g, 3, 0), np.arange(len(F)*3).reshape(-1, 3), np.zeros((len(F)*3, 2)), tone); bpy.data.objects.remove(b); bpy.data.curves.remove(c)


def letters():
    out, z = sh.PLINTH[2:]; word = 'National Gymnastics Arena'; s = -5.2
    for w in word.split():                          # word by word, so that they follow the bend
        n = len(w)*.30; m = s + n/2; d = .4; a, b = FOOT.at(S(m - d), 0, 0), FOOT.at(S(m + d), 0, 0); write(w, FOOT.at(S(m), z + .78, out - .172), b - a, [0, 0, 1.], .46, 'HeroFrame', FRAME, .02); s += n + .30
    a, b = sh.SLABS[0]; m = (a + b)/2; e = float(sh.edge(m)); end = e + sh.STEPS*sh.TREAD - .4; f = lambda t: FOOT.at(S(m), .32 + (-sh.FLOOR + .12)*t, e + .05 + (end - e - .05)*t); write('NGA', f(.62) + [0, 0, .03], FOOT.at(S(m + .5), 0, 0) - FOOT.at(S(m - .5), 0, 0), f(.2) - f(.6), 1.05, 'HeroFrame', FRAME*2, .05)


def hull():
    n = 40; T = lambda z, d: [tuple(p) for p in sh.outline(z, d, n)[:, :2]]; f = sh.FLOOR
    def slab(P, z0, z1): mason.hull_prism(P, z0, z1)
    convex = lambda s0, s1, d0, d1, z0, z1: [slab([tuple(FOOT.at(S(x), 0, d)[:2]) for x, d in ((a, d0), (a, d1), (b, d1), (b, d0))], z0, z1) for a, b in zip(np.linspace(s0, s1, max(1, int((s1 - s0)/7)) + 1)[:-1], np.linspace(s0, s1, max(1, int((s1 - s0)/7)) + 1)[1:])]
    v = np.array([-83.4, -79.5, -72, -60, -40, -10, 14, 35, 56, 77.2])                                                  # the house in slices across its axis, each convex, leaning like the walls
    for z0, z1, h in ((-3., f + 5.2, 0.), (f + 5.2, f + 10., 5.), (f + 10., None, 10.)):
        k = [sh.s_of(x) for x in v]
        for i, (a, b) in enumerate(zip(k[:-1], k[1:])):
            s = np.unique(np.round(np.concatenate([[a, b], np.arange(a, b, 9.)]), 3)); P = np.concatenate([sh.SIDES.at(S(s), h, 0.), sh.SIDES.at(S(-s[::-1]), h, 0.)])[:, :2]; keep = [j for j in range(len(P)) if np.hypot(*(P[j] - P[j - 1])) > .05]; P = P[keep]; t = lambda s_: float(sh.top(s_)) + f
            if z1 is None and v[i + 1] > 14.1:
                a_ = np.radians(sh.TURN); w = -(P[:, 0] - sh.MIDDLE[0])*np.sin(a_) + (P[:, 1] - sh.MIDDLE[1])*np.cos(a_); top = f + sh.TOP + (sh.TOP_BACK - sh.TOP)*np.clip((w - sh.SPLIT)/(sh.BACK - sh.SPLIT), 0, None)
            else: top = z1 or f + sh.TOP
            slab([tuple(p) for p in P], z0, top)
    e = [sh.s_of(x) for x in (-79, -68, -45, -10, 20, 40)]; P = np.concatenate([sh.SIDES.at(S(np.array(e)), 18., -3.6), sh.SIDES.at(S(-np.array(e[::-1])), 18., -3.6)])[:, :2]; slab([tuple(p) for p in P], f + 13.5, f + 19.)
    convex(-49.6, -13.4, -.5, 10., -3., f); convex(-13.4, 9, -.5, 12., -3., f); convex(9, 60, -.5, 6.5, -3., f); c = corner(0.)
    k = np.concatenate([np.linspace(60, 186, 15)]); d = sh.edge(k)
    for i in range(14): slab([tuple(FOOT.at(S(x), 0, y)[:2]) for x, y in ((k[i], -.5), (k[i], d[i]), (k[i + 1], d[i + 1]), (k[i + 1], -.5))], -3., f)
    k = np.linspace(-186, -49.6, 18)
    for a, b in zip(k[:-1], k[1:]): slab([tuple(FOOT.at(S(x), 0, y)[:2]) for x, y in ((a, -.5), (a, 8.), (b, 8.), (b, -.5))], -3., f)
    for g in (1, -1): slab([tuple(FOOT.at(S(g*x), 0, y)[:2]) for x, y in ((186, -.5), (186, 8.), (corner(8.), 8.), (corner(-.5), -.5))], -3., f)
    slab([tuple(FOOT.at(S(g*corner(y)), 0, y)[:2]) for g, y in ((1, -.5), (1, 8.), (-1, 8.), (-1, -.5))], -3., f)
    convex(sh.PLINTH[0], sh.PLINTH[1], 11.5, sh.PLINTH[2], -3., f + sh.PLINTH[3]); slab([tuple(p) for p in sh.place(sh.BLOCK[0])], -3., f + sh.BLOCK[1])
    for a, b in list(sh.STAIRS) + list(sh.SLABS):
        x = np.linspace(a - .3, b + .3, max(1, int((b - a)/6)) + 1); y = float(sh.edge((a + b)/2))
        for p, q in zip(x[:-1], x[1:]): slab([tuple(FOOT.at(S(s), 0, t)[:2]) for s, t in ((p, y - .3), (p, y + 6.), (q, y + 6.), (q, y - .3))], -3., [f, .12, .12, f])
    for a, b in open_edges(): convex(a, b, float(sh.edge((a + b)/2)) - .55, float(sh.edge((a + b)/2)) + .05, f - .5, f + 1.1)
    for a, b in ((sh.PLINTH[0], sh.PLINTH[1]),): convex(a, b, sh.PLINTH[2] - .55, sh.PLINTH[2], f - 2.2, f - .3)


def build(): terrace(); stairs(); plinth(); letters()
