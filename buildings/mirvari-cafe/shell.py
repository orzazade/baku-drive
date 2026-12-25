"""Builds the Mirvari cafe: the shell of eight petals, its feet, the raised floor with the wide steps, the wall of pebbles, the low storey under the floor, chimney, tables and lamps."""
import numpy as np
from math import pi, cos, sin, radians
import mason as m, bodies as b, ring
from curtain import lay, unit
import shape as S
b.SIZE.update(Pebble=1.2, Slate=2., Granite=1., Marble=3.2, Shell=1.6, Ceiling=1.2, Panel=3.)
PEARL, CREAM, PEBBLE, WHITE, INK, STEEL = (.86, .84, .79), (.80, .76, .66), np.array([.70, .67, .63]), np.array([.70, .69, .66]), np.array([.022, .023, .025]), np.array([.045, .046, .05])
GREY, BLACK, RED = np.array([.345, .345, .350]), np.array([.022, .022, .024]), np.array([.53, .39, .335])
r = lambda lo, hi, n=None: m.rng.uniform(lo, hi, n)
V = lambda *p: np.array(p, float)
at = lambda e, d, z: np.array([*S.ed(e, d), z])
TURN = radians(-22.5)                                                    # the way `along` points


def block(e0, e1, d0, d1, z0, z1, mat, tone, skip=()):
    """A box square to the side with the steps: along e0..e1, out d0..d1."""
    b.turned([[0., 0., 0.]], TURN, e0, e1, -np.asarray(d1, float), -np.asarray(d0, float), z0, z1, mat, tone, skip)


def skin():
    """The shell: white broken tiles above, small cream mosaic below, a rim of pebbles."""
    k, nu = 22, 64; q = np.linspace(-1, 1, 2*k + 1)[:-1]; s1 = np.sign(q)*(1 - (1 - np.abs(q))**1.35); A = np.concatenate([p + 22.5*s1 for p in S.PETALS]); s = np.tile(s1, 8); u = np.concatenate([[.012], np.linspace(.03, 1, nu)]); n = len(A)
    R = u[:, None]*S.rim(s)[None]; Z = S.height(R, s[None]); a = np.radians(A)[None]; G = np.stack([R*np.cos(a), R*np.sin(a), Z], -1)
    du = np.gradient(G, axis=0); dv = np.roll(G, -1, 1) - np.roll(G, 1, 1); N = unit(np.cross(du, dv)); N = np.where(N[..., 2:] < 0, -N, N); thick = (.05 + .035*u**2)[:, None, None]
    along = np.concatenate([np.zeros((1, n)), np.cumsum(np.linalg.norm(np.diff(G, axis=0), axis=-1), 0)]); step = np.linalg.norm(np.roll(G, -1, 1) - G, axis=-1); far = np.concatenate([np.zeros((nu + 1, 1)), np.cumsum(step, 1)], 1)
    # each petal has a picture of its own, measured from its middle line; drawn round all eight it would slant more and more
    col = (2*k*np.arange(8)[:, None] + np.arange(2*k + 1)).ravel(); mid = np.repeat(2*k*np.arange(8) + k, 2*k + 1); c = lambda X: X[:, col % n]; g = np.arange((nu + 1)*len(col)).reshape(nu + 1, 8, 2*k + 1); A0, A1, B0, B1 = (x.ravel() for x in (g[:-1, :, :-1], g[:-1, :, 1:], g[1:, :, :-1], g[1:, :, 1:])); F = np.concatenate([np.stack([A0, B0, B1], -1), np.stack([A0, B1, A1], -1)])
    for mat, sgn, tone, size in (('Shell', 1, PEARL, 1.6), ('Ceiling', -1, CREAM, 1.2)):
        P = c(G + N*thick*sgn); uv = np.stack([c(along), far[:, col] - far[:, mid]], -1)/size + np.repeat(np.arange(8), 2*k + 1)[None, :, None]*[.37, .61]; low = np.clip(1.6 - P[..., 2], 0, 1.6)/1.6
        groove = np.clip(1 - (1 - np.abs(s[col % n]))*6, 0, 1)[None]*np.linspace(0, 1, nu + 1)[:, None]          # rain runs down the valleys
        C = np.asarray(tone)*(1 - (.20 if sgn > 0 else .10)*groove - .08*low)[..., None]; T = F if sgn > 0 else F[:, ::-1]; lay(mat, P.reshape(-1, 3), c(N*sgn).reshape(-1, 3), T, uv.reshape(-1, 2), np.clip(C.reshape(-1, 3), 0, 1))
        cap = (G + N*thick*sgn)[0]; o = cap.mean(0); lay(mat, np.vstack([o, cap]), np.tile([0, 0, float(sgn)], (n + 1, 1)), np.array([[0, i + 1, (i + 1) % n + 1][::sgn] for i in range(n)]), np.vstack([o, cap])[:, :2]/size, np.asarray(tone))
    # the rim: a fat band of pebbles round the edge, a little proud of both faces
    e, o, t = G[-1], unit(np.stack([np.cos(a[0]), np.sin(a[0]), 0*a[0]], 1)), unit(np.roll(G[-1], -1, 0) - np.roll(G[-1], 1, 0)); up = N[-1]; out = unit(np.cross(t, up)); out = np.where((out*o).sum(1)[:, None] < 0, -out, out)
    prof = [(-.10, -.098), (-.02, -.106), (.035, -.088), (.058, -.045), (.064, 0.), (.058, .045), (.035, .088), (-.02, .106), (-.10, .098)]; jig = r(-.006, .006, (n, len(prof)))
    ring.loft(np.stack([e + out*(x + jig[:, i:i + 1]) + up*(y + jig[:, i:i + 1]*.5) for i, (x, y) in enumerate(prof)], 1), 'Pebble', PEBBLE*r(.93, 1.05, (n, len(prof), 1)), round_=True, size=1.2)


def feet():
    """Under each valley a foot clad with pebbles, narrow on the floor and wider where the two rims meet."""
    for a in S.FEET:
        c, s_ = cos(radians(a)), sin(radians(a)); P = lambda x, y, z: V(x*c - y*s_, x*s_ + y*c, z); st = []
        for z, w, x0, x1 in ((-.02, .44, 7.10, 7.84), (.12, .50, 7.10, 7.90), (.30, .66, 7.10, 7.99), (.44, .76, 7.14, 8.04), (.53, .76, 7.26, 8.02), (.58, .58, 7.40, 7.92)): st.append([P(x, y*w/2, z) for x, y in ((x0, -.8), (x1 - .10, -1), (x1 - .02, -.8), (x1, -.3), (x1, .3), (x1 - .02, .8), (x1 - .10, 1), (x0, .8))])
        ring.loft(np.array(st), 'Pebble', np.array([.98, .92, .85])*r(.94, 1.02), size=1.2)


def poly(L): return S.ed([p[0] for p in L], [p[1] for p in L])


def inset(L, k):
    """Corners of the floor moved in by k (all corners are 45 or 90 degrees, so the neighbours' lines are met exactly)."""
    P = np.array(L, float); t = np.roll(P, -1, 0) - P; t /= np.hypot(*t.T)[:, None]; ccw = (P[:, 0]*np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1)*P[:, 1]).sum() > 0; n = np.stack([-t[:, 1], t[:, 0]], 1)*(1 if ccw else -1); a = np.roll(n, 1, 0); return P + (a + n)*k/(1 + (a*n).sum(1))[:, None]


def deck():
    """The floor of white marble slabs, white panels round its edge, a storey below it: split stone towards the avenue, glass and white parapets towards the sea."""
    L = S.DECK; n = len(L); b.prism(poly(inset(L, .06)), -.40, -.014, 'Marble', (.50, .49, .46), below=True); b.prism(poly(inset(L, .16)), -S.FASCIA - .02, -.30, 'Panel', WHITE*.8, below=True); b.prism(poly(inset([(-3.66, 8.84), (3.33, 8.84), (3.33, 7.20), (8.84, 7.20), *L[6:]], 1.25)), S.Z0, -.45, 'Slate', (.45, .45, .45))
    edge = np.array(inset(L, .03)); inside = lambda e, d: all_in(edge, np.array([e, d]))
    for i in np.arange(-9., 9., .80):                                      # slabs of the floor, .80 x .80, cut at the edge
        for j in np.arange(-9., 9., .80):
            c = clip(np.array([(i + .002, j + .002), (i + .798, j + .002), (i + .798, j + .798), (i + .002, j + .798)]), inset(L, .015))
            for q in c:
                if len(q) > 2 and abs(area(q)) > .003: b.prism(poly(q), -.03, r(-.0012, .0012), 'Marble', np.array([.955, .935, .885])*r(.94, 1.04))
    for i in range(n):                                                     # edge panels with open joints
        p, q = np.array(L[i], float), np.array(L[(i + 1) % n], float); l = np.hypot(*(q - p)); t = (q - p)/l; o = np.array([-t[1], t[0]]); o = o if not all_in(np.array(L, float), (p + q)/2 + o*.05) else -o
        if abs(p[1] - 7.2) < .01 and abs(q[1] - 7.2) < .01: continue
        k = max(1, round(l/2.05)); u = np.linspace(0, l, k + 1); hollow = [abs(x[1] - 7.2) < .01 for x in (p, q)]
        for a, c in zip(u[:-1], u[1:]):
            c0, c1 = a + .005 + (.0 if a > 0 else 0), c - .005; w = [p + t*c0, p + t*c1, p + t*c1 - o*.05, p + t*c0 - o*.05]; w = w if a > 0 else [w[0], w[1], w[2], p + t*(c0 + (0 if hollow[0] else .02)) - o*.05]; w = w if c < l else [w[0], w[1], p + t*(c1 - (0 if hollow[1] else .02)) - o*.05, w[3]]
            b.prism(poly(w), -S.FASCIA, .006, 'Panel', WHITE*r(.96, 1.03), below=True)
        land = o[1] > .5 or (o[0] > .5 and p[0] > 8.8) or hollow[0] or hollow[1] or (o[0] < -.5 and o[1] > .1)
        (stone if land else storey)(p, t, o, l, i)
    # wide steps: grey, black, red granite
    e0, e1 = S.STAIR; bands = [(e0 + .012, e0 + .98, GREY), (e0 + .98, e0 + 1.22, BLACK), (e0 + 1.22, e1 - 1.22, RED), (e1 - 1.22, e1 - .98, BLACK), (e1 - .98, e1 - .012, GREY)]
    for k in range(S.STEPS + 1):
        z = -k*S.RISE + .002; d0 = S.EDGE + k*S.TREAD - (.35 if k == 0 else S.TREAD + .03); d1 = S.EDGE + k*S.TREAD
        for a, c, tone in bands: f = r(.93, 1.07); block(a + .001, c - .001, d0, d1 + .018, z - .034, z, 'Granite', tone*f); block(a + .001, c - .001, d1 - .06, d1, z - S.RISE - .01, z - .033, 'Granite', tone*f*.92)
    for k in range(S.STEPS + 1): block(e0 - .02, e1 + .02, S.EDGE - 2., S.EDGE + k*S.TREAD - .05, S.Z0, -k*S.RISE - .05, 'Granite', GREY*.7) if k == S.STEPS else block(e0 + .02 + .0007*k, e1 - .02 - .0007*k, S.EDGE + (k - 1)*S.TREAD - .10, S.EDGE + k*S.TREAD - .05, -S.RISE*S.STEPS - .3, -k*S.RISE - .05, 'Granite', GREY*.7)
    block(e0 + .03, e1 - .03, S.EDGE + S.STEPS*S.TREAD - .2, S.EDGE + S.STEPS*S.TREAD - .01, S.Z0, -S.STEPS*S.RISE - .05, 'Granite', GREY*.8)
    for a, c in ((e0 - .55, e0 - .06), (e1 + .06, e1 + .55)):               # low cheeks of split stone beside the lower steps
        block(a, c, S.APO - .1, S.EDGE + S.STEPS*S.TREAD + .05, S.Z0, -1.28, 'Slate', (.80, .79, .77)); block(a - .03, c + .03, S.APO - .06, S.EDGE + S.STEPS*S.TREAD + .08, -1.285, -1.20, 'Marble', (.66, .65, .61)); p = (a + c)/2
        for d in (9.2, 10.1): disc(at(p, d, -1.198), .085, .012, STEEL*2.2); disc(at(p, d, -1.19), .062, .007, (.55, .56, .55), 'Light')


def area(q): return .5*(q[:, 0]*np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1)*q[:, 1]).sum()


def all_in(P, x):
    """Is the point x inside the outline P?"""
    a, c = P, np.roll(P, -1, 0); cross = ((a[:, 1] > x[1]) != (c[:, 1] > x[1])) & (x[0] < (c[:, 0] - a[:, 0])*(x[1] - a[:, 1])/np.where(np.abs(c[:, 1] - a[:, 1]) < 1e-12, 1e-12, c[:, 1] - a[:, 1]) + a[:, 0]); return cross.sum() % 2 == 1


def clip(q, L):
    """What of the convex piece q lies on the floor: the floor is one convex outline less the notch of the steps."""
    H = [np.array(p) for i, p in enumerate(L) if i not in (2, 3)]; H = np.array([H[0]] + [h for h in H[3:]]); P = np.array(L); full = np.array([P[0], P[5], P[6], P[7], P[8], P[9], P[10]])
    def cut(q, p, o):
        """Keeps the side of the line through p to which o points."""
        out = []
        for a, c in zip(q, np.roll(q, -1, 0)):
            x, y = (a - p)@o, (c - p)@o
            if x >= 0: out.append(a)
            if x*y < -1e-14: out.append(a + (c - a)*x/(x - y))
        return np.array(out).reshape(-1, 2)
    s = 1 if area(full) > 0 else -1
    for a, c in zip(full, np.roll(full, -1, 0)):
        if len(q) < 3: return []
        t = c - a; q = cut(q, a, np.array([-t[1], t[0]])*s)
    if len(q) < 3: return []
    e0, e1, d = P[2][0], P[3][0], P[2][1]; back = cut(q, np.array([0, d]), np.array([0., -1])); front = cut(q, np.array([0, d]), np.array([0., 1])); out = [back]
    if len(front) > 2: out += [cut(front, np.array([e0, 0]), np.array([-1., 0])), cut(front, np.array([e1, 0]), np.array([1., 0]))]
    return out


def stone(p, t, o, l, i):
    """Split stone in thin rows, .10 m behind the panels."""
    q = [p - o*.10 - t*0, p + t*l - o*.10, p + t*l - o*.5, p - o*.5]; b.prism(poly(q), S.Z0, -S.FASCIA + .05, 'Slate', (.80, .79, .77), sides=None)
    k = int(l*2.2)
    for u, z, w in zip(r(.1, l - .5, k*9), r(-2.7, -S.FASCIA - .12, k*9), r(.16, .42, k*9)): x = p + t*u - o*.10; h = r(.045, .085); b.prism(poly([x, x + t*w, x + t*w + o*r(.010, .035), x + o*r(.010, .035)][::1]), z, z + h, 'Slate', np.array([.80, .79, .77])*r(.72, 1.12), below=True)


def storey(p, t, o, l, i):
    """The low storey towards the sea: windows far back under the edge, a white parapet with a stone lid before them, posts at the corners."""
    G = S.GROUND; X = lambda u, d, z: np.array([*S.ed(*(p + t*u + o*d)), z]); w = lambda u0, u1, d0, d1: poly([p + t*u0 + o*d0, p + t*u1 + o*d0, p + t*u1 + o*d1, p + t*u0 + o*d1])
    a = .30; b.prism(w(a, l - a, -.62, -.40), S.Z0, -1.78, 'Panel', WHITE*r(.86, .92)); b.prism(w(a - .04, l - a + .04, -.66, -.36), -1.785, -1.70, 'Marble', (.64, .63, .60), below=True); b.prism(w(-.02, .34, -.70, -.34), S.Z0, -S.FASCIA + .04, 'Panel', WHITE*.80)
    n = max(2, round((l - .9)/1.35)); u = np.linspace(.45, l - .45, n + 1); b.prism(w(.45, l - .45, -1.22, -1.12), S.Z0, -S.FASCIA + .02, 'Dark', INK)
    for j, (x, y) in enumerate(zip(u[:-1], u[1:])):
        Q = np.array([X(x + .04, -1.10, -2.45), X(y - .04, -1.10, -2.45), X(y - .04, -1.10, -.74), X(x + .04, -1.10, -.74)]); N = np.array([*S.ed(*o), 0.]); c, rr = (i*5 + j*3) % 8, (i + j) % 3; uv = np.array([(c + .02, rr + .02), (c + .98, rr + .02), (c + .98, rr + .98), (c + .02, rr + .98)])/[8, 4]; T = np.array([[0, 1, 2], [0, 2, 3]]); T = T if np.cross(Q[1] - Q[0], Q[2] - Q[0])@N > 0 else T[:, ::-1]; lay('Glass', Q, np.tile(N, (4, 1)), T, uv, (.50, .52, .53))
    for x in u: b.prism(w(x - .04, x + .04, -1.12, -1.04), -2.70, -S.FASCIA + .02, 'Dark', STEEL)
    for z in (-2.50, -.72): b.prism(w(.45, l - .45, -1.12, -1.05), z - .04, z + .04, 'Dark', STEEL, below=True)


def disc(p, rad, high, tone, mat='Dark', n=18):
    t = 2*pi*np.arange(n)/n; C = lambda k, z: np.column_stack([p[0] + k*np.cos(t), p[1] + k*np.sin(t), np.full(n, p[2] + z)]); ring.loft(np.stack([C(rad, -.03), C(rad, high*.7), C(rad*.93, high)]), mat, tone)


def bar(p, q, rad, tone=STEEL, mat='Dark', n=7): ring.tubes([p], [q], rad, mat, tone, n=n)


def inside():
    """The wall of pebbles at the way in (without the name), the dark hood over the stair down behind it, lamps on the edge, tables and chairs."""
    e0, e1, d0, d1, h = S.SIGN; x, z = np.linspace(0, 1, 37), np.linspace(0, 1, 33)
    soot = lambda x, z: 1 - .52*np.clip(1 - np.minimum(np.minimum(x, 1 - x)*4.2, (1 - z)*3.4), 0, 1)**1.3 - .10*z          # darker towards the top and both sides
    q = np.array([(u, d1) for u in x] + [(1., d0), (0., d0)]); shade = np.array([[soot(u, v) for u, _ in q] for v in z[1:] - .5/32])[..., None]; q = np.array([S.ed(e0 + (e1 - e0)*u, d) for u, d in q])
    ring.loft(np.stack([np.column_stack([q, np.full(len(q), -.01 + (h - .01)*v)]) for v in z]), 'Pebble', np.array([.98, .92, .84])*shade, size=1.2); block(e0 - .012, e1 + .012, d0 - .01, d1 + .012, h - .025, h, 'Marble', (.45, .44, .41))
    block(e1 - .003, e1 + .010, d0, d1 - .10, .0, h - .03, 'Marble', (.52, .51, .47)); g = np.random.default_rng(62)
    for k in range(46):                                                   # bigger pebbles set in the wall
        x, z, w = g.uniform(e0 + .1, e1 - .1), g.uniform(.1, h - .15), g.uniform(.018, .042); c = at(x, d1, z); t = 2*pi*np.arange(9)/9; ax, up = np.array([*S.E_, 0]), V(0, 0, 1); f = np.array([*S.D_, 0]); s = g.uniform(.65, 1.25)
        ring.loft(np.stack([c + f*y + ax*(w*q*np.cos(t))[:, None] + up*(w*q*s*np.sin(t))[:, None] for y, q in ((-.01, 1.), (.008, .95), (.018, .70), (.023, .30))]), 'Pebble', np.array([.8, .8, .8])*g.uniform(.35, 1.2))
    block(e0 + .05, e1 - .30, 3.95, d0 + .02, 1.90, 2.0, 'Panel', WHITE*.55); block(e0 + .10, e1 - .35, 4.0, d0 + .01, -.01, 1.91, 'Dark', INK)
    for d in np.linspace(4.0, 7.4, 5): block(e1 - .36, e1 - .31, d - .03, d + .03, .0, 1.9, 'Dark', STEEL*1.6)
    n = np.array([*S.E_, 0.])
    for j, (x, y) in enumerate(zip(np.linspace(4.0, 7.4, 5)[:-1], np.linspace(4.0, 7.4, 5)[1:])): Q = np.array([at(e1 - .345, y - .03, .06), at(e1 - .345, x + .03, .06), at(e1 - .345, x + .03, 1.86), at(e1 - .345, y - .03, 1.86)]); uv = np.array([(j + .02, 1.02), (j + .98, 1.02), (j + .98, 1.98), (j + .02, 1.98)])/[8, 4]; T = np.array([[0, 1, 2], [0, 2, 3]]); T = T if np.cross(Q[1] - Q[0], Q[2] - Q[0])@n > 0 else T[:, ::-1]; lay('Glass', Q, np.tile(n, (4, 1)), T, uv, (.30, .31, .32))
    # lamps: a spot on a post at the corner by the steps, long low lamps along the edge towards the avenue
    p = at(3.05, 8.52, 0.); b.turned([[*p[:2], 0.]], TURN, -.13, .13, -.10, .10, -.005, .045, 'Dark', STEEL); bar(p, p + V(0, 0, .60), .022); q = p + V(0, 0, .66); w = unit(np.array([*S.ed(-.55, -1.), .62])); bar(q - w*.13, q + w*.10, .075, n=12); bar(q + w*.10, q + w*.12, .088, n=12); bar(q + w*.118, q + w*.126, .070, (.45, .45, .43), 'Light', 12)
    for e in (-3.0, -1.6, -.2, 1.2): block(e, e + .92, 8.52, 8.64, .17, .27, 'Dark', STEEL*1.2); block(e + .04, e + .88, 8.54, 8.62, .268, .276, 'Light', (.45, .45, .43)); [bar(at(e + k, 8.58, -.01), at(e + k, 8.58, .18), .012) for k in (.10, .82)]; [block(e + k - .05, e + k + .05, 8.53, 8.63, -.004, .012, 'Dark', STEEL) for k in (.10, .82)]
    for a in S.FEET[1:]: p = V(6.35*cos(radians(a)), 6.35*sin(radians(a)), 0.); o = unit(V(-cos(radians(a)), -sin(radians(a)), 1.6)); bar(p, p + V(0, 0, .10), .05, n=8); bar(p + V(0, 0, .14) - o*.08, p + V(0, 0, .14) + o*.09, .075, n=12); bar(p + V(0, 0, .14) + o*.088, p + V(0, 0, .14) + o*.097, .062, (.45, .45, .43), 'Light', 12)
    for i, (x, y) in enumerate(((3.6, -1.6), (4.6, 1.2), (2.5, 3.6), (-.4, 4.9), (-3.3, 3.4), (-4.7, .4), (-2.0, .4), (.9, .5), (1.6, -3.9), (-3.9, -3.0))): table(V(x, y, 0.), .3 + i*.9, 3 + (i*7) % 2)


def table(p, turn, chairs):
    disc(p + V(0, 0, .03), .23, .02, STEEL, n=16); bar(p, p + V(0, 0, .72), .03, n=8); disc(p + V(0, 0, .725), .42, .03, (.55, .53, .49), 'Marble', 28)
    for k in range(chairs + 1):
        a = turn + 2*pi*k/(chairs + 1) + r(-.12, .12); c = p + V(cos(a), sin(a), 0)*r(.62, .78); F = lambda x, y, z: c + V(x*cos(a) - y*sin(a), x*sin(a) + y*cos(a), z)      # x: away from the table
        b.turned([[*c[:2], 0.]], a, -.22, .22, -.23, .23, .43, .49, 'Dark', INK*1.3); b.hexa([F(.20, -.22, .52), F(.25, -.22, .52), F(.25, .22, .52), F(.20, .22, .52), F(.30, -.20, .90), F(.35, -.20, .90), F(.35, .20, .90), F(.30, .20, .90)], 'Dark', INK*1.3)
        for y in (-.24, .24): bar(F(-.19, y, .0), F(-.17, y, .66), .012, n=5); bar(F(.25, y, .0), F(.23, y, .66), .012, n=5); b.bars([F(-.20, y, .67)], [F(.27, y, .67)], .045, .03, 'Dark', INK*1.4); bar(F(.22, y*.9, .45), F(.31, y*.9, .86), .012, n=5)


def stack():
    """The white chimney of the kitchen beside the floor, black at its mouth."""
    x, y, h, z = S.STACK; q = [(x - h, y - h), (x + h, y - h), (x + h, y + h), (x - h, y + h)]; b.prism(q, S.Z0, z - .85, 'Panel', WHITE*.92); k = h - .004; b.prism([(x + a*k, y + c*k) for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1))], z - .86, z, 'Panel', (.030, .028, .027)); k = h + .06; b.prism([(x + a*k, y + c*k) for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1))], z - .10, z - .02, 'Panel', (.05, .048, .045), below=True)


def build(): skin(); feet(); deck(); inside(); stack()


def hull():
    """Plain closed bodies for cars: outline, low, high. Under the petals one can drive, if one gets up there."""
    P = lambda L: [tuple(p) for p in poly(L)]; e0, e1 = S.STAIR; out = [(P([(-3.66, 8.84), (3.33, 8.84), (3.33, -8.84), (-3.66, -8.84)]), S.Z0, 0.), (P([(-8.84, 3.66), (-3.66, 8.84), (-3.66, -8.84), (-8.84, -3.66)]), S.Z0, 0.), (P([(3.3, 7.2), (8.84, 7.2), (8.84, -3.66), (3.66, -8.84), (3.3, -8.84)]), S.Z0, 0.), (P([(7.65, 8.84), (8.84, 8.84), (8.84, 7.1), (7.65, 7.1)]), S.Z0, 0.)]
    out += [(P([(e0, S.EDGE + S.TREAD*(k + 2) + .02), (e1, S.EDGE + S.TREAD*(k + 2) + .02), (e1, S.EDGE - .1), (e0, S.EDGE - .1)]), S.Z0, -S.RISE*(k + 1.5)) for k in range(0, 9, 2)] + [(P([(a, 10.45), (c, 10.45), (c, 8.7), (a, 8.7)]), S.Z0, -1.2) for a, c in ((e0 - .58, e0), (e1, e1 + .58))] + [(P([(-.27, 8.36), (1.74, 8.36), (1.74, 7.5), (-.27, 7.5)]), -.1, 2.02), (P([(-.2, 7.6), (1.45, 7.6), (1.45, 3.95), (-.2, 3.95)]), -.1, 2.)]
    x, y, h, z = S.STACK; h += .03; out.append(([(x - h, y - h), (x + h, y - h), (x + h, y + h), (x - h, y + h)], S.Z0, z))
    for a in S.FEET: c, s = cos(radians(a)), sin(radians(a)); out.append(([(p*c - q*s, p*s + q*c) for p, q in ((7.1, -.4), (8.1, -.4), (8.1, .4), (7.1, .4))], -.1, .9))
    for a in S.PETALS:                                                     # the petals themselves, high above, in slabs
        c, s = cos(radians(a)), sin(radians(a)); out.append(([(p*c - q*s, p*s + q*c) for p, q in ((S.TIP - .06, -.26), (S.TIP - .06, .26), (8.6, 2.0), (8.6, -2.0))], 3.9, S.PEAK)); 
    return out + [([(5.4*cos(t), 5.4*sin(t)) for t in np.radians(np.arange(0, 360, 30))], 2.9, 4.4)]
