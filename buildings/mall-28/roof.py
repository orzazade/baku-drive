"""The roof: the metal roof over the terrace, the great vault with its glass middle, the cinema hall, and the machines on the flat roof."""
import numpy as np
import shape as S
import curtain as cw
from curtain import unit
from shape import UP, Side, block, box, quad, poly, wall
from walls import tone, tube
from flat import grid

FASCIA, SHEET, HALL, FLAT, PALEBOX, DUCT, DARK = (.205, .255, .315), (.46, .475, .505), (.50, .515, .535), (.27, .262, .25), (.50, .49, .465), (.52, .53, .54), (.02, .022, .025)
X0, X1, HALF, MID = -20., 44.3, 31., 15.   # the vault: from x to x, half its width, half the width of the glass


def curve(y): return S.VAULT0 + (S.VAULT1 - S.VAULT0)*(1 - (np.asarray(y, float)/HALF)**2)


def flat():
    b = .4; p = [(-23.95, S.SOUTH + b), (44.25, S.SOUTH + b), (44.25, S.NORTH - b), (-24.25, S.NORTH - b), (-36.6, 35.2), (-36.4, 22.9), (-56.3, -45.4), (-55.4, -47.3)]; cw.top(p, S.ROOF, 'Roof', FLAT, size=4.8)
    for y0, y1 in ((-35.7, -15.9), (15.8, 35.6)): cw.top([(44.25, y0), (S.EAST - b, y0), (S.EAST - b, y1), (44.25, y1)], S.ROOF, 'Roof', FLAT, size=4.8)


def front():
    """The deep metal edge over the terrace and its flat roof."""
    x0, x1, y0, y1 = X1, S.EAST + 1.75, -18.75, 18.65; z0, z1 = S.FASCIA0, S.FASCIA1; P = lambda x, y, z: np.array([x, y, z]); lo, hi = z0 + .0, z1
    a = [P(x0, y0, lo), P(x1 - .25, y0, lo), P(x1 - .25, y1, lo), P(x0, y1, lo)]; b = [P(x0, y0 - .25, hi), P(x1, y0 - .25, hi), P(x1, y1 + .25, hi), P(x0, y1 + .25, hi)]
    for i, f in ((0, (0, -1, 0)), (1, (1, 0, 0)), (2, (0, 1, 0))):
        n = max(1, round(np.linalg.norm(a[i + 1] - a[i])/3.)); t = np.linspace(0, 1, n + 1)
        for u, v in zip(t[:-1], t[1:]): A = lambda q, w: (a[i] + (a[i + 1] - a[i])*q)*(1 - w) + (b[i] + (b[i + 1] - b[i])*q)*w; g = .006/np.linalg.norm(a[i + 1] - a[i]); quad([A(u + g, 0), A(v - g, 0), A(v - g, 1), A(u + g, 1)], f, 'Metal2', tone(FASCIA, .025)); 
        quad([a[i] - np.array(f)*.02, a[i + 1] - np.array(f)*.02, b[i + 1] - np.array(f)*.02, b[i] - np.array(f)*.02], f, 'Dark', DARK)
    quad(a, -UP, 'Metal2', np.array(FASCIA)*.8); quad([p - UP*.18 for p in (P(x0, y0, hi), P(x1 - .3, y0, hi), P(x1 - .3, y1, hi), P(x0, y1, hi))], UP, 'Metal', SHEET, uv=np.array([(x0, y0), (x1 - .3, y0), (x1 - .3, y1), (x0, y1)])/2.4)
    for i in range(3):                      # the upstand round it
        d = unit(b[i + 1] - b[i]); f = np.array([(0, 1, 0), (-1, 0, 0), (0, -1, 0)][i], float); g = d*.42*(i == 1); u, v = b[i] + g, b[i + 1] - g   # the front strip ends where those of the sides begin
        quad([u, v, v + f*.42, u + f*.42], UP, 'Metal2', np.array(FASCIA)*1.25); quad([u + f*.42, v + f*.42, v + f*.42 - UP*.2, u + f*.42 - UP*.2], f, 'Metal2', FASCIA)


def vault():
    X = np.linspace(X0, X1, 2); face = UP
    for y0, y1, n in ((-HALF, -MID, 9), (MID, HALF, 9)):
        y = np.linspace(y0, y1, n); V = np.stack([np.broadcast_to(X[None], (n, 2)), np.broadcast_to(y[:, None], (n, 2)), np.broadcast_to(curve(y)[:, None], (n, 2))], 2); grid('Metal', V, V[..., :2]/2.4, SHEET, UP)
    # glass in the middle: long panes between flat bars
    xs = np.linspace(X0, X1, 29); ys = np.linspace(-MID, MID, 25); r = cw.rng; e = np.array([1., 0, 0])
    for j in range(24):
        y0, y1 = ys[j], ys[j + 1]; z0, z1 = float(curve(y0)), float(curve(y1)); n = unit(np.array([0, z0 - z1, y1 - y0]))
        for i in range(28): q = np.array([[xs[i], y0, z0], [xs[i + 1], y0, z0], [xs[i + 1], y1, z1], [xs[i], y1, z1]]); quad(q + UP*r.normal(0, .004, (4, 1)), n, 'Metal2', np.array([.215, .245, .285])*(1 + .10*((i//2 + j//2) % 2) + r.normal(0, .06)))
    for y in ys[1:-1]: z = float(curve(y)); cw.strip([[X0, y, z], [X1, y, z]], [[0, 1, 0]]*2, [UP]*2, ((-.035, .035), (-.02, .06)), tone=(.40, .41, .43), caps=False)
    for x in xs[1:-1]: p = np.stack([ys*0 + x, ys, curve(ys)], 1); cw.strip(p, np.tile(e, (25, 1)), np.tile(UP, (25, 1)), ((-.03, .03), (-.02, .05)), tone=(.40, .41, .43), caps=False)
    for y in (-MID, MID): z = float(curve(y)); cw.strip([[X0, y, z], [X1 + .05, y, z]], [[0, 1, 0]]*2, [UP]*2, ((-.28, .28), (-.1, .32)), mat='Metal2', tone=np.array(FASCIA)*1.5)
    # eaves: walls under them, round gutters, the front end
    for s in (-1, 1):
        y = s*(HALF - .35); xe, b = X1 + .06, s*HALF; quad([(X0, y, S.ROOF), (xe, y, S.ROOF), (xe, y, S.VAULT0 + .05), (X0, y, S.VAULT0 + .05)], (0, s, 0), 'Metal', np.array(SHEET)*.8, uv=np.array([(S.ROOF, X0), (S.ROOF, X1), (S.VAULT0, X1), (S.VAULT0, X0)])[:, ::-1]/2.4); quad([(xe - .03, y, S.ROOF), (xe - .03, b, S.ROOF), (xe - .03, b, S.VAULT0), (xe - .03, y, S.VAULT0)], (-1, 0, 0), 'Metal2', FASCIA); quad([(xe - .03, b, S.ROOF), (xe, b, S.ROOF), (xe, b, S.VAULT0), (xe - .03, b, S.VAULT0)], (0, s, 0), 'Metal2', FASCIA); k = np.linspace(0, 2*np.pi, 13)[:-1]; o = np.stack([k*0, np.cos(k), np.sin(k)], 1); a, b = np.array([X0, s*(HALF + .02), S.VAULT0 - .12]), np.array([X1 + .1, s*(HALF + .02), S.VAULT0 - .12]); tube(a, b, o, .30, np.array(FASCIA)*1.5, 'Metal2'); cw.lay('Metal2', b + o*.30, np.tile(e, (12, 1)), [[0, i, i + 1] for i in range(1, 11)], np.zeros((12, 2)), FASCIA)
    y = np.linspace(-HALF, HALF, 41); z = curve(y); x = X1 + .06; V = np.stack([np.stack([y*0 + x, y, y*0 + S.ROOF], 1), np.stack([y*0 + x, y, z], 1)]); grid('Metal2', V, np.stack([np.stack([y, y*0], 1), np.stack([y, z - S.ROOF], 1)])/3., np.array(FASCIA)*1.1, (1, 0, 0)); p = np.stack([y*0 + x, y, z], 1); t = unit(np.gradient(p, axis=0)); cw.strip(p, np.tile(e, (41, 1)), np.cross(e, t)*np.sign(np.cross(e, t)[:, 2:]), ((-.30, .22), (-.10, .24)), mat='Metal2', tone=np.array(FASCIA)*1.15)


def hall():
    """The cinema hall: a tall pale box over the back of the house."""
    z0, z1 = S.ROOF, S.BOX; F = [(-20.02, -35.3), (-20.02, 34.6), (-36.6, 34.6), (-38.6, 22.), (-54.6, -33.), (-54.6, -35.3)]; F = [(-20.02, 34.6), (-35.9, 34.6), (-36.1, 21.5), (-52.7, -35.2), (-23.0, -35.2), (-23.0, -43.), (-20.02, -43.)]
    U = [unit(np.subtract(q, p)) for p, q in zip(F, F[1:] + F[:1])]; K = [np.tan(np.arctan2(u[0]*v[1] - u[1]*v[0], u@v)/2)*.02 for u, v in zip(U[-1:] + U[:-1], U)]
    for i, (p, q) in enumerate(zip(F, F[1:] + F[:1])):
        k0, k1 = K[i], K[(i + 1) % len(F)]; up = (0, 1, 0, 1, 0, 1, 2)[i]*.005; s = Side(p, q); n = max(1, round(s.L/2.4)); A = np.linspace(0, s.L, n + 1); poly(s, [(k0 - .005, z0), (s.L - k1 + .005, z0), (s.L - k1 + .005, z1 - .02), (k0 - .005, z1 - .02)], -.02, 'Dark', (.10, .105, .11))
        for a, b in zip(A[:-1], A[1:]):
            for c, d in ((z0, z0 + 5.6), (z0 + 5.6, z1)): poly(s, [(a + .008, c + .008), (b - .008, c + .008), (b - .008, d), (a + .008, d)], 0., 'Metal2', tone(HALL, .012))
        cw.strip([s(-.05, z1, 0), s(s.L + .05, z1, 0)], [s.n]*2, [UP]*2, ((-.35, .07), (-.12 - up, .10 + up)), mat='Metal2', tone=np.array(HALL)*.9)
    cw.top(np.array(F), z1 - .05, 'Roof', np.array(FLAT)*1.15, size=4.8)


def cooler(x, y, z, turn=0):
    """A condenser with its fan."""
    r = cw.rng; w, d, h = (1.25, .85, 1.35) if turn == 0 else (.85, 1.25, 1.35); t = tone(PALEBOX, .04); box(x - w/2, x + w/2, y - d/2, y + d/2, z + .12, z + h, 'White', t); fan(x, y, z + h + .004, .36)
    for f in ((0, -1, 0), (0, 1, 0)): q = [(x - w*.42, y + f[1]*(d/2 + .006), z + .3), (x + w*.42, y + f[1]*(d/2 + .006), z + .3), (x + w*.42, y + f[1]*(d/2 + .006), z + h - .15), (x - w*.42, y + f[1]*(d/2 + .006), z + h - .15)]; quad(q, f, 'Dark', (.10, .10, .10))


def fan(x, y, z, r):
    k = np.linspace(0, 2*np.pi, 15)[:-1]; o = np.stack([np.cos(k), np.sin(k), k*0], 1); c = np.array([x, y, z]); cw.lay('Dark', c + o*r, np.tile(UP, (14, 1)), [[0, i, i + 1] for i in range(1, 13)], np.zeros((14, 2)), (.055, .055, .057)); tube(c - UP*.02, c + UP*.07, o, r, (.45, .45, .44)); tube(c + UP*.07, c - UP*.02, -o, -r*.96, (.2, .2, .2)); R = np.vstack([o, o[:1]]); grid('Frame', np.stack([c + UP*.07 + R*r, c + UP*.07 + R*r*.96]), np.zeros((2, 15, 2)), (.5, .5, .49), UP); tube(c, c + UP*.03, o, r*.25, (.4, .4, .4)); cw.lay('Frame', c + UP*.03 + o*r*.25, np.tile(UP, (14, 1)), [[0, i, i + 1] for i in range(1, 13)], np.zeros((14, 2)), (.4, .4, .4))


def handler(x, y, z, L=6.8, w=2.3, h=2.35, along='x'):
    """An air handler as long as a container, with doors and a round hood at its end."""
    r = cw.rng; t = tone((.54, .52, .485), .04); a, b = (L, w) if along == 'x' else (w, L); box(x - a/2, x + a/2, y - b/2, y + b/2, z + .25, z + h, 'White', t); box(x - a/2 - .05, x + a/2 + .05, y - b/2 - .05, y + b/2 + .05, z, z + .25, 'Frame', (.24, .25, .26))
    n = 5; S1 = Side((x - a/2, y - b/2), (x + a/2, y - b/2)) if along == 'x' else Side((x + a/2, y - b/2), (x + a/2, y + b/2)); S2 = Side((x + a/2, y + b/2), (x - a/2, y + b/2)) if along == 'x' else Side((x - a/2, y + b/2), (x - a/2, y - b/2))
    for s in (S1, S2):
        for i in range(n):
            c = (i + .5)*s.L/n; block(s, c - s.L/n*.40, c + s.L/n*.40, z + .45, z + h - .2, 0., .035, 'White', tone(t, .02), skip='')
            if r.random() < .35: poly(s, [(c - s.L/n*.3, z + .7), (c + s.L/n*.3, z + .7), (c + s.L/n*.3, z + h - .5), (c - s.L/n*.3, z + h - .5)], .045, 'Dark', (.12, .12, .12))
    # the hood: a quarter pipe
    m = 9; k = np.linspace(0, np.pi, m); e = np.array([1., 0, 0]) if along == 'x' else np.array([0, 1., 0]); q = np.array([-e[1], e[0], 0]); c = np.array([x, y, z + h]) + e*(L/2 - 1.2); g = lambda R, v: np.stack([c + q*v + e*(-R*np.cos(u)) + UP*R*np.sin(u) for u in k]); A, B = g(.95, -w/2 + .1), g(.95, w/2 - .1); grid('Metal2', np.stack([A, B], 1), np.zeros((m, 2, 2)), DUCT, np.stack([(A - c)*(1 - np.abs(q)), (B - c)*(1 - np.abs(q))], 1) + UP*.01)
    for V, f in ((A, -q), (B, q)): cw.lay('Metal2', V, np.tile(f, (m, 1)), [[0, i, i + 1] if np.cross(V[i] - V[0], V[i + 1] - V[0])@f > 0 else [0, i + 1, i] for i in range(1, m - 1)], np.zeros((m, 2)), np.array(DUCT)*.8)


def duct(P, w=.9, h=.75):
    """A square duct along points, with flanges."""
    P = [np.array(p, float) for p in P]
    for i, (a, b) in enumerate(zip(P[:-1], P[1:])):
        t = unit(b - a); e = np.array([-t[1], t[0], 0.]) if abs(t[2]) < .9 else np.array([0, 1., 0]); n = unit(np.cross(t, e)); n = n if n[2] >= 0 else -n; a2, b2 = a + t*w/2*(1 if i else -1), b + t*w/2; cw.strip([a2, b2], [e]*2, [n]*2, ((-w/2, w/2), (-h/2, h/2)), mat='Metal2', tone=tone(DUCT, .03)); L = np.linalg.norm(b2 - a2)
        for u in np.arange(.6, L - .3, 1.25): c = a2 + t*u; cw.strip([c - t*.025, c + t*.025], [e]*2, [n]*2, ((-w/2 - .035, w/2 + .035), (-h/2 - .035, h/2 + .035)), mat='Metal2', tone=np.array(DUCT)*.8)


def plant():
    r = cw.rng; z = S.ROOF
    for s in (-1, 1):                       # condensers in rows behind the slate storey on the square
        for i, x in enumerate((46.3, 47.7, 49.6, 51.0)):
            for j in range(8):
                y = s*(20.6 + 1.42*j + (.5 if j > 3 else 0))
                if r.random() < .93: cooler(x, y, z + .15)
        for x in (45.7, 48.65, 52.0): box(x - .06, x + .06, *(sorted((s*20., s*32.6))), z, z + .16, 'Frame', (.3, .3, .3))
        duct([(45.2, s*33.4, z + .7), (50.5, s*33.4, z + .7), (50.5, s*34.6, z + .7)])
    # air handlers along both long sides
    for x, y in ((37.8, -34.4), (37.8, -38.2), (37.6, -42.), (26., -35.2), (26., -39.4), (12., -36.), (-3., -36.), (-3., -40.4), (30., 35.4), (30., 39.6), (16., 36.), (2., 35.6), (2., 39.8), (-12., 36.)): handler(x, y, z)
    for x0, y, n in ((36., -45.4, 5), (18., -44.6, 7), (4., -44.8, 4), (-16., -45., 6), (22., 44., 7), (6., 44.2, 5), (-20., 43.8, 6)):
        for i in range(n): cooler(x0 + 1.45*i, y, z + .15)
    duct([(20., -33.4, z + 1.1), (20., -41.5, z + 1.1), (8., -41.5, z + 1.1)]); duct([(9., 33.6, z + 1.1), (9., 41.5, z + 1.1), (-6., 41.5, z + 1.1)]); duct([(33., 33.3, z + .9), (37.5, 33.3, z + .9), (37.5, 41., z + .9)]); duct([(-9.5, -33.2, z + 1.2), (-9.5, -42., z + 1.2), (-15., -42., z + 1.2)])
    # ducts climbing over the front of the hall
    x = X0 + .85
    for s, ys in ((-1, (-40.5, -30, -24.5, -15.5)), (1, (32.5, 27., 21.5, 13.5))): z1 = [26.6, 26.6, 28.3, 28.3]; duct([(x, y, float(max(q, curve(np.clip(y, -31, 31)) + 1.2))) for y, q in zip(ys, z1)], .8, .7)
    for y in (-10.5, -7.5, 6.5, 9.5): handler(x + .7, y*1.0, float(curve(y)) + .15, L=2.6, w=1.3, h=1.5, along='y')
    # hall roof: a few low units, out of sight from the square, and masts
    for y in (-26., -12., 4., 20.): handler(-33. - max(0, -y)*.25, y, S.BOX - .05, L=4.2, w=2., h=1.1)
    for x, y, h in ((-21.5, 10.6, 4.4), (-21.5, 7.2, 2.6), (-22., -13.5, 5.6), (-24., -33., 3.0)): cw.strip([(x, y, S.BOX - .05), (x, y, S.BOX + h)], [[1, 0, 0]]*2, [[0, 1, 0]]*2, ((-.05, .05), (-.05, .05)), tone=(.45, .46, .47))
    # the stair house on the flat roof
    box(-17., -12., -47., -43.2 - .0, z, z + 2.9, 'White', (.62, .61, .585)); s = Side((-12., -47.), (-12., -43.2)); block(s, 1.2, 2.3, z, z + 2.1, 0., .05, 'Frame', (.25, .27, .29), skip='b')


def build(): flat(); front(); vault(); hall(); plant()
