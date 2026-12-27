"""What the pieces of the underpasses are made of: walls of stone slabs, floors, ceilings with white beams, steps, rails.

Under the ground only what one can see is built: walls, floor and ceiling are one sheet that looks inwards. What stands over the pavement is a closed body.
Every cut is a plain opening: walls at y = +-W/2, floor at 0, underside of ceiling or beam at H."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'street-life')]
import numpy as np
from math import sin, cos, tan, radians, pi, hypot
import shapes
from shapes import Piece as Plain, lin, ears
from lay import W, H, WIDE, DEEP, FLIGHT, REST, FRONT, LONG, SHORT

B = W/2
TOP, CAP, THICK = .82, .10, .36            # the parapet over the pavement: stone up to TOP, a coping CAP thick; the wall is THICK wide
ROW = .535                                 # height of a course of slabs
BAND = 2.28                                # stone up to here, white over it
JOINT = .004


def clip(O, a, b, c):
    """The part of a convex outline where a x + b y <= c."""
    out = []; O = [np.asarray(p, float) for p in O]
    for p, q in zip(O, O[1:] + O[:1]):
        u, v = c - a*p[0] - b*p[1], c - a*q[0] - b*q[1]
        if u >= -1e-9: out.append(p)
        if (u > 1e-9 and v < -1e-9) or (u < -1e-9 and v > 1e-9): out.append(p + (q - p)*u/(u - v))
    keep = [p for i, p in enumerate(out) if np.linalg.norm(p - out[i - 1]) > 1e-6]; return keep if len(keep) > 2 else []


class Style:
    """Colours and habits of one family of passages, read from photos (README)."""
    def __init__(s, name, wall, dark, share, base, floor, floor2, step, coping, ceiling, long=1., ribs=True, carpets=False, front=None, joint='6e6250', stone='Stone', ground='Terrazzo'):
        s.name, s.wall, s.dark, s.share, s.base, s.floor, s.floor2, s.step, s.coping, s.ceiling, s.long, s.ribs, s.carpets, s.front, s.joint, s.stone, s.ground = name, wall, dark, share, base, floor, floor2, step, coping, ceiling, long, ribs, carpets, front or wall, joint, stone, ground


STYLES = [Style('Sand', 'ddbf86', '9a958e', .15, 'b5ae93', 'e4deb4', '8f9296', '8f8a80', '2a2a2c', 'f4f2ea'),
          Style('Grey', 'c3c5c3', 'b3b6b5', .10, '2c2e32', 'b9b8b0', '98999a', '7e7f80', '1f2023', 'f3f3f0', long=1.2, joint='6b6d6c'),
          Style('Pale', 'ccb498', 'bda284', .2, '6d6258', 'b89a7e', 'd5d3cf', 'c3b8a4', '3a3833', 'ecedf0', long=.8, ribs=False, carpets=True, joint='8f7f6a', stone='Marble', ground='Marble')]


class Piece(Plain):
    def __init__(s, name, what, limit=60000, seed=1):
        super().__init__(name, what, seed=seed, limit=limit); s.hit, s.ramps, s.lights, s.hole = [], [], [], None

    def face(s, mat, P, look, tint='ffffff', uv=None, shade=None):
        """A flat face that looks the way of `look`, whatever the order of its corners."""
        P = np.asarray(P, float); n = np.asarray(look, float); g = sum(np.cross(P[i] - P[0], P[i + 1] - P[0]) for i in range(1, len(P) - 1)); g = g/np.linalg.norm(g); g = g if g@n > 0 else -g
        if uv is None: uv = shapes.flat(P, g, shapes.TILE.get(mat, 1.))
        s.oriented(mat, P, [g]*len(P), uv, [(0, i, i + 1) for i in range(1, len(P) - 1)], tint, shade)

    def lamp(s, at, size, warm=4000, lumen=2600, **more): s.lights.append(dict(at=[round(float(v), 3) for v in at], size=[round(float(v), 3) for v in size], warm=warm, lumen=lumen, **more))
    def solid(s, lo, hi): s.hit.append(dict(middle=[round((a + b)/2, 3) for a, b in zip(lo, hi)], size=[round(b - a, 3) for a, b in zip(lo, hi)]))

    # ---- a wall of slabs on the plane through `o`, running along unit vector t, looking to n
    def slabs(s, o, t, n, length, z0, z1, st, zero=None, tint=None, dark=None, share=None, long=None, slope=0., mat='Stone', phase=0., row=ROW):
        """Courses of flat slabs with fine joints. Rows are counted down from z1 (or from `zero`). slope: z falls by this per metre along t."""
        o, t, n = np.asarray(o, float), np.asarray(t, float), np.asarray(n, float); long = long or st.long; share = st.share if share is None else share; tint = lin(tint or st.wall); dark = lin(dark or st.dark); zero = z1 if zero is None else zero
        put = lambda u, z: o + t*u + np.array([0, 0, z - slope*u]); T = shapes.TILE[mat]
        def quad(u0, u1, a, b, c, shift): s.oriented(mat, [put(u0, a), put(u1, a), put(u1, b), put(u0, b)], [n]*4, np.array([(u0, a), (u1, a), (u1, b), (u0, b)])/T + shift, [(0, 1, 2), (0, 2, 3)], c)
        k = int(np.floor((zero - z1)/row + 1e-6)); top = z1; joint = lin(st.joint); prev = None
        while top > z0 + 1e-6:
            low = max(zero - (k + 1)*row, z0); low = z0 if low - z0 < .12 else low; a, b = low + (JOINT/2 if low > z0 else 0), top - (JOINT/2 if top < z1 else 0); shift = (phase + (k % 2)*.5) % 1*long
            if low > z0: quad(0, length, low - JOINT/2, low + JOINT/2, joint, (0, 0))
            u = -shift
            while u < length - 1e-6:
                p, q = max(u, 0.), min(u + long, length)
                if q - p > 1e-6:
                    p2, q2 = p + (JOINT/2 if p > 0 else 0), q - (JOINT/2 if q < length else 0); is_dark = s.r.random() < share and q - p > long*.9; c = (dark if is_dark else tint)*s.r.normal(1, .035); quad(p2, q2, a, b, np.clip(c*(1 + s.r.normal(0, .008, 3)), 0, 1), s.r.random(2))
                    if q < length: quad(q2, q2 + JOINT, a, b, joint, (0, 0))
                u += long
            top = low; k += 1

    def wall(s, side, x0, x1, st, z0=0., top=H, slope=0., base=.14, band=BAND, share=None):
        """One side wall of a passage: foot, slabs, a white strip up to the ceiling. side: +1 left, -1 right."""
        o, t, n = (x0, side*B, 0), (1, 0, 0), (0, -side, 0); q = lambda a, b: [(x0, side*B, z0 + a), (x1, side*B, z0 + a - slope*(x1 - x0)), (x1, side*B, z0 + b - slope*(x1 - x0)), (x0, side*B, z0 + b)]
        s.face('Granite', q(0, base), n, st.base); s.slabs((x0, side*B, z0), t, n, x1 - x0, base, band, st, slope=slope, share=share, mat=st.stone); s.face('White', q(band, top), n, st.ceiling)

    # ---- floors: polygons cut out of a net of tiles
    def tiles(s, O, st, z=0., size=(.5, .5), pick=None, mat=None, slope=0.):
        """O: convex plan against the clock. pick(i, j): colour of the tile or None for the usual one."""
        O = np.asarray(O, float); lo, hi = O.min(0), O.max(0); mat = mat or st.ground; T = shapes.TILE[mat]; own = mat == 'Terrazzo'; e_ = 0. if own else .002
        if not own: s.oriented('Granite', [(x, y, z - .0015 - slope*x) for x, y in O], [(0, 0, 1)]*len(O), O, ears(O), st.joint)          # the joints: one dark sheet a hair below the tiles
        for i in range(int(np.floor(lo[0]/size[0] + 1e-6)), int(np.ceil(hi[0]/size[0] - 1e-6))):
            for j in range(int(np.floor(lo[1]/size[1] + 1e-6)), int(np.ceil(hi[1]/size[1] - 1e-6))):
                P = [(i*size[0] + e_, j*size[1] + e_), ((i + 1)*size[0] - e_, j*size[1] + e_), ((i + 1)*size[0] - e_, (j + 1)*size[1] - e_), (i*size[0] + e_, (j + 1)*size[1] - e_)]
                for p, q in zip(O, np.roll(O, -1, 0)):
                    if not len(P): break
                    e = q - p; m = np.array([e[1], -e[0]])/np.linalg.norm(e); P = clip(P, m[0], m[1], m@p)
                if len(P) < 3: continue
                P = np.array(P); area = abs(sum(a[0]*b[1] - a[1]*b[0] for a, b in zip(P, np.roll(P, -1, 0))))/2
                if area < 1e-5: continue
                c = lin((pick(i, j) if pick else None) or st.floor)*s.r.normal(1, .03); uv = P/size/2 + (np.array([s.r.integers(2), s.r.integers(2)]) if own else s.r.random(2)) if own else P/T + s.r.random(2); s.oriented(mat, [(x, y, z - slope*x) for x, y in P], [(0, 0, 1)]*len(P), uv, ears(P), np.clip(c, 0, 1))

    # ---- ceilings
    def beams(s, x0, n, st, half=B, z=H, bay=1.):
        """White concrete beams across, one every metre, half ones at both ends; the hollows between them have slanting sides."""
        a, b, up, cove, c = .17, .27, .42, .34, lin(st.ceiling)
        for i in range(n):
            l, r = x0 + i*bay, x0 + (i + 1)*bay; y = half
            s.face('White', [(l, -y, z), (l + a, -y, z), (l + a, y, z), (l, y, z)], (0, 0, -1), c*.97); s.face('White', [(r - a, -y, z), (r, -y, z), (r, y, z), (r - a, y, z)], (0, 0, -1), c*.97)
            A = [(l + a, -y, z), (r - a, -y, z), (r - a, y, z), (l + a, y, z)]; T = [(l + b, -y + cove, z + up), (r - b, -y + cove, z + up), (r - b, y - cove, z + up), (l + b, y - cove, z + up)]; M = [(l + a + .015, -y + .05, z + .1), (r - a - .015, -y + .05, z + .1), (r - a - .015, y - .05, z + .1), (l + a + .015, y - .05, z + .1)]
            for k in range(4):
                j = (k + 1) % 4; look = (np.array([(l + r)/2, 0, z]) - (np.array(A[k]) + A[j])/2)*(1, 1, 0) + (0, 0, -.05); s.face('White', [A[k], A[j], M[j], M[k]], look, c*.95); s.face('White', [M[k], M[j], T[j], T[k]], look, c*.9)
            s.face('White', T, (0, 0, -1), c*.93)

    def flat_ceiling(s, O, st, z=H, tint=None, slope=0.): s.oriented('White', [(x, y, z - slope*x) for x, y in O], [(0, 0, -1)]*len(O), np.asarray(O, float)/shapes.TILE['White'], ears(O), tint or st.ceiling)

    def tube_lamp(s, x, y, z, long=1.25, across=True, warm=4200, lumen=4800):
        """A flat box of white metal with a lit underside, hanging by two short rods from z."""
        a, b = (.11, long/2) if across else (long/2, .11); s.box('Steel', (x - a, y - b, z - .07), (x + a, y + b, z - .012), 'e9e9e6', skip='z'); s.face('Lamp', [(x - a + .012, y - b + .012, z - .07), (x + a - .012, y - b + .012, z - .07), (x + a - .012, y + b - .012, z - .07), (x - a + .012, y + b - .012, z - .07)], (0, 0, -1))
        for g in ((x - a, y - b, x + a, y - b + .012), (x - a, y + b - .012, x + a, y + b), (x - a, y - b + .012, x - a + .012, y + b - .012), (x + a - .012, y - b + .012, x + a, y + b - .012)): s.face('Steel', [(g[0], g[1], z - .07), (g[2], g[1], z - .07), (g[2], g[3], z - .07), (g[0], g[3], z - .07)], (0, 0, -1), 'e9e9e6')
        s.lamp((x, y, z - .09), (2*a - .03, 2*b - .03), warm, lumen)
        if z > H + .3: s.lamp((x, y, z - .11), (2*a, 2*b), warm, lumen*.35, up=True)          # light that goes up between the beams

    # ---- things that run along x with the same upright cut everywhere
    def drawn(s, mat, C, path, tint, caps=(False, False), smooth=True):
        """An outline C of (y, z), against the clock seen from +x, moved along path [(x, z)]; it stays upright, so a cut always fits the next piece."""
        C = np.asarray(C, float); n = len(C); e = np.roll(C, -1, 0) - C; q = np.stack([e[:, 1], -e[:, 0]], 1); q = q/np.linalg.norm(q, axis=1)[:, None]; T = shapes.TILE.get(mat, 1.); run = np.r_[0, np.cumsum(np.linalg.norm(e, axis=1))]
        for (xa, za), (xb, zb) in zip(path[:-1], path[1:]):
            k = (zb - za)/(xb - xa) if abs(xb - xa) > 1e-9 else 0.
            for i in range(n):
                j = (i + 1) % n; na, nb = (q[i - 1] + q[i], q[i] + q[j]) if smooth else (q[i], q[i]); N = [(-k*m[1], m[0], m[1]) for m in (na, na, nb, nb)]
                s.oriented(mat, [(xa, C[i, 0], C[i, 1] + za), (xb, C[i, 0], C[i, 1] + zb), (xb, C[j, 0], C[j, 1] + zb), (xa, C[j, 0], C[j, 1] + za)], N, [(xa/T, run[i]/T), (xb/T, run[i]/T), (xb/T, run[i + 1]/T), (xa/T, run[i + 1]/T)], [(0, 1, 2), (0, 2, 3)], tint)
        for w, (x, z), g in ((0, path[0], -1), (1, path[-1], 1)):
            if caps[w]: s.oriented(mat, [(x, y, h + z) for y, h in C], [(g, 0, 0)]*n, C/T, ears(C), tint)

    def rail(s, path, st, caps=(False, False), brackets=()):
        """Handrails of steel on both walls. path: [(x, height)]."""
        for g in (1, -1):
            y = g*(B - .075); s.drawn('Steel', [(y + .023*cos(a), .025*sin(a)) for a in np.arange(10)/10*2*pi], path, 'd6d7d8', caps)
            for x, z in brackets: s.rod('Steel', [(x, y, z - .022), (x, y, z - .07), (x, g*(B - .002), z - .085)], .008, 6, 'c4c5c6', caps=(False, False)); s.lathe_wall((x, g*B, z - .085), g)

    def lathe_wall(s, at, g):
        with s.at(x=90*g, at=at): s.lathe('Steel', [(.032, 0), (.03, .006), (0, .007)], 10, 'c4c5c6')

    # ---- steps
    def steps(s, x0, z0, st, half=B, n=10, going=.3, rise=.15, slabs=4):
        """Worn steps of granite blocks: the middle of each tread is trodden down, the edges are round and chipped here and there."""
        cuts = np.linspace(-half, half, 17); wear = lambda y: .009*np.exp(-(y/(half*.55))**2)*(1 + .5*np.sin(y*5.1)) if abs(y) < half - 1e-6 else 0.
        for i in range(n):
            x, z = x0 + going*i, z0 - rise*i; ends = np.unique(np.r_[-half, half, np.round((np.arange(1, slabs) + s.r.uniform(-.25, .25))/slabs*2*half - half, 2)])
            col = [np.clip(lin(st.step)*s.r.normal(1, .06), 0, 1) for _ in range(len(ends) - 1)]
            for a, b in zip(cuts[:-1], cuts[1:]):
                c = col[min(np.searchsorted(ends, (a + b)/2) - 1, len(col) - 1)]; wa, wb = wear(a), wear(b); ua, ub = (wear(a) if i else 0, wear(b) if i else 0); e = .012; z1 = z - rise
                s.face('Granite', [(x, a, z - ua), (x, b, z - ub), (x, b, z1), (x, a, z1)] if i == 0 else [(x, a, z - e - ua), (x, b, z - e - ub), (x, b, z1 - wa*0), (x, a, z1)], (1, 0, 0), c*.82)
                xe = x + going; last = i == n - 1; P0 = [(x, a, z1), (x + .06, a, z1 - wa*.4), (xe - .02, a, z1 - (0 if last else wa)), (xe, a, z1 - (0 if last else e + wa))]; P1 = [(x, b, z1), (x + .06, b, z1 - wb*.4), (xe - .02, b, z1 - (0 if last else wb)), (xe, b, z1 - (0 if last else e + wb))]
                for k in range(3): s.face('Granite', [P0[k], P0[k + 1], P1[k + 1], P1[k]], (.4 if k == 2 else 0, 0, 1), c*(1.08 if k == 2 else 1.))
            for y in ends[1:-1]: s.face('Granite', [(x + .001, y - .003, z1 + .0012), (x + going - .03, y - .003, z1 + .0012 - wear(y)), (x + going - .03, y + .003, z1 + .0012 - wear(y)), (x + .001, y + .003, z1 + .0012)], (0, 0, 1), '35332f')

    def crazy(s, x0, x1, z, st, half=B):
        """A landing of broken slabs, laid like a puzzle."""
        s.face('Granite', [(x0, -half, z), (x1, -half, z), (x1, half, z), (x0, half, z)], (0, 0, 1), '4a4843'); r = s.r; nx, ny = max(2, int((x1 - x0 - .5)/.34)), int(2*half/.4); K = [(x0 + .25 + (x1 - x0 - .5)*(i + r.random())/nx, -half + 2*half*(j + r.random())/ny) for i in range(nx) for j in range(ny)]
        for a, b in ((x0, x0 + .25), (x1 - .25, x1)):
            for y in np.arange(-half, half - .01, half/3): s.face('Granite', [(a + .004*(a > x0), y + .003, z + .002), (b - .004*(b < x1), y + .003, z + .002), (b - .004*(b < x1), y + half/3 - .003, z + .002), (a + .004*(a > x0), y + half/3 - .003, z + .002)], (0, 0, 1), np.clip(lin(st.step)*r.normal(1.05, .05), 0, 1))
        for k, p in enumerate(K):
            O = [(x0 + .25, -half), (x1 - .25, -half), (x1 - .25, half), (x0 + .25, half)]
            for m, q in enumerate(K):
                if m == k or not len(O): continue
                d = np.subtract(q, p); l = np.linalg.norm(d); d = d/l; O = clip(O, d[0], d[1], d@np.asarray(p) + l/2 - .006)
            if len(O) > 2: s.face('Granite', [(x, y, z + .002) for x, y in O], (0, 0, 1), np.clip(lin(st.step)*r.normal(1.05, .16)*(1 + r.normal(0, .02, 3))*((1.12, .88, .82) if r.random() < .18 else (1, 1, 1)), 0, 1))

    # ---- the open cutting
    def trench(s, x0, x1, low, st, share=None):
        """Both walls of the open cutting from `low` up to the coping, the parapet over the pavement and its outer face."""
        for g in (1, -1):
            s.slabs((x0, g*B, 0), (1, 0, 0), (0, -g, 0), x1 - x0, low, TOP, st, share=share, tint=st.front); y = g*(B + THICK); s.slabs((x0, y, 0), (1, 0, 0), (0, g, 0), x1 - x0, -1.2, TOP, st, share=0, tint=st.front)
            a, b = sorted((g*(B - .03), g*(B + THICK + .03))); s.drawn('Granite', [(a, TOP), (b, TOP), (b, TOP + CAP - .012), (b - .012, TOP + CAP), (a + .012, TOP + CAP), (a, TOP + CAP - .012)], [(x0, 0), (x1, 0)], st.coping, smooth=False)
            s.solid((x0, min(g*B, y), low), (x1, max(g*B, y), TOP + CAP))
        s.hole = [round(v, 3) for v in (x0, x1, -B - .1, B + .1)]

    def step_light(s, x, z, g, lumen=130):
        """A small lamp in the wall just over a step."""
        y = g*B; s.box('Steel', (x - .05, min(y, y - g*.012), z - .03), (x + .05, max(y, y - g*.012), z + .03), 'b9babb', skip='Y' if g > 0 else 'y'); s.face('Lamp', [(x - .038, y - g*.0135, z - .019), (x + .038, y - g*.0135, z - .019), (x + .038, y - g*.0135, z + .019), (x - .038, y - g*.0135, z + .019)], (0, -g, 0)); s.lamp((x, y - g*.03, z), (.08, .04), 3600, lumen)
