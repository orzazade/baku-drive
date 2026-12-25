"""Houses clad with square panels in a regular grid, with glass between: hotels and offices of the years 2000 to 2020. Built on mason.py, painted.py and blockhouse.py.

`panels` lays a wall of equal panels with dark open joints round its windows. The joints go into a material of their own, `HeroJoint`; build.py takes it out before the shade is worked out and
adds it to the stone afterwards (`joints_out`, `joints_in`), else the corners of the panels would turn dark. `bay` is one field of glass between two points with its frames, one room behind it.
`arc` gives points on a flat curve, `rail` a railing along a line. Lines on the ground are walked so that the outside lies to the right.
An example is `qafqaz-hotel/`."""
import numpy as np
from math import hypot
from contextlib import contextmanager
import mason as m, painted as P, blockhouse as b

dice = np.random.default_rng(2008)      # own dice


@contextmanager
def grid(wide):
    """Panels in straight rows and columns instead of a bond."""
    old = m.lay
    def lay(u0, u1, z0, z1, course=1., length=None):
        U, Z = np.linspace(u0, u1, max(1, round((u1 - u0)/wide)) + 1), np.linspace(z0, z1, max(1, round((z1 - z0)/course)) + 1); u, z = [a.ravel() for a in np.meshgrid(np.arange(len(U) - 1), np.arange(len(Z) - 1))]
        return np.stack([U[u], U[u + 1], Z[z], Z[z + 1]], 1)
    m.lay = lay
    try: yield
    finally: m.lay = old


def panels(p, q, z0, z1, cells=(), holes=(), wide=1.2, course=1.13, joint=.022, dark=.16, **k):
    """A wall of equal panels from p to q. cells: windows from blockhouse.win, holes: other openings."""
    with grid(wide): b.facade(p, q, z0, z1, cells, holes, course=course, bevel=k.pop('bevel', .010), **k)
    L, n, c = b.wide(p, q), max(1, round((z1 - z0)/course)), max(1, round(b.wide(p, q)/wide)); O = [np.array(h) for h in [x.hole for x in cells] + list(holes)]; O = [(h[:, 0].min() - .13, h[:, 0].max() + .13, h[:, 1].min() - .13, h[:, 1].max() + .13) for h in O]; t = m.TRIM*dark
    with P.side(p, q):
        B, S = [], []
        for z in np.linspace(z0, z1, n + 1)[1:-1]:
            u = .004
            for a, e in sorted((a, e) for a, e, lo, hi in O if lo < z < hi) + [(L - .004, 0)]:
                if a - u > .05: B.append(((u + a)/2, -.0215, z)); S.append((a - u, .048, joint))
                u = max(u, e)
        for u in np.linspace(0, L, c + 1)[1:-1]:
            z = z0
            for a, e in sorted((lo, hi) for a, e, lo, hi in O if a < u < e) + [(z1, 0)]:
                if a - z > .05: B.append((u, -.0205, (z + a)/2)); S.append((joint, .048, a - z))
                z = max(z, e)
        if B: m.boxes(B, S, mat='HeroJoint', tone=t, bevel=0.)


def joints_out(S): return S.pop('HeroJoint', None)


def joints_in(S, j, mat='HeroStone'):
    if j is None: return
    s = S[mat]; n = len(s['V']); s['F'] = np.concatenate([s['F'], j['F'] + n])
    for c in ('V', 'N', 'UV', 'C', 'J', 'W'): s[c] = np.concatenate([s[c], j[c]])


def arc(a, e, out, n):
    """n + 1 points on a flat curve from a to e that swells by `out` to the right."""
    a, e = np.array(a, float), np.array(e, float); d = e - a; L = np.hypot(*d); d /= L; r = ((L/2)**2 + out**2)/(2*out); th = np.arcsin(L/2/r); t = np.linspace(-th, th, n + 1); nn = np.array([d[1], -d[0]])
    return [tuple((a + e)/2 + d*r*np.sin(x) + nn*(r*np.cos(x) - (r - out))) for x in t]


def bay(p, q, z0, z1, kind, cols=(.27, .5, .73), rows=(.34, .82), frame=(.05, .045, .04), bar=.05, out=.05, tone=.85, room=None, open_=0., inset=0.):
    """A field of glass from p to q, z0 to z1, divided at cols and rows (parts of its width and height). kind: which pieces of the picture; one piece lies behind the whole field, or (room = (k, u0, u1)) a part of it."""
    L = b.wide(p, q); f = np.asarray(frame, float); U = [0., *[c*L for c in cols], L]; Z = [z0, *[z0 + r*(z1 - z0) for r in rows], z1]
    k, a0, a1 = room if room else (kind[int(dice.integers(0, len(kind)))], 0., 1.); cx, cy = k % 8, k//8; flip = room is None and dice.random() < .5; g = tone*dice.uniform(.93, 1.05); hang = (int(dice.integers(0, len(U) - 1)), len(Z) - 3) if len(Z) > 3 and dice.random() < open_ else None
    with P.side(p, q):
        for i in range(len(U) - 1):
            for j in range(len(Z) - 1):
                V = [(U[i], -inset, Z[j]), (U[i + 1], -inset, Z[j]), (U[i + 1], -inset, Z[j + 1]), (U[i], -inset, Z[j + 1])]; t = dice.normal(0, .0045, 2); s = np.array([(v[0]/L, (v[2] - z0)/(z1 - z0)) for v in V]); s[:, 0] = a0 + (a1 - a0)*s[:, 0]
                if flip: s[:, 0] = 1 - s[:, 0]
                s = .015 + .97*s; m.put('HeroPane', V, np.tile([-t[0], 1, -t[1]], (4, 1)), m.quads(1), np.stack([(cx + s[:, 0])/8, (cy + s[:, 1])/4], 1), (g*dice.uniform(.97, 1.03),)*3)
        B = [((u, out/2 - .02 - inset, (z0 + z1)/2), (bar, out + .04, z1 - z0 - .004)) for u in [bar/2 + .001] + U[1:-1] + [L - bar/2 - .001]] + [((L/2, out/2 - .024 - inset, z), (L - .004, out + .032, bar)) for z in [z0 + bar/2] + Z[1:-1] + [z1 - bar/2]]
        m.boxes([x[0] for x in B], [x[1] for x in B], mat='HeroWood', tone=f, bevel=.005)
        if hang: i, j = hang; b.tilted(U[i] + .03, U[i + 1] - .03, Z[j] + .03, Z[j + 1] - .03, .02 - inset, f, [k])


def rail(line, z, high=1.05, bars=(1., .52), tone=(.045, .042, .04), posts=1.85, r=.024):
    """A thin railing along points (x, y)."""
    q = [(p[0], -p[1]) for p in line]; run = np.r_[0, np.cumsum([hypot(e[0] - a[0], e[1] - a[1]) for a, e in zip(q, q[1:])])]; A = np.array(q, float)
    for k in bars: m.tube([(x, y, z + high*k) for x, y in q], r, 4, 'HeroPaint', tone)
    n = max(1, round(run[-1]/posts)); s = np.linspace(.04, run[-1] - .04, n + 1); m.boxes(np.stack([np.interp(s, run, A[:, 0]), np.interp(s, run, A[:, 1]), np.full(n + 1, z + high/2 - .02)], 1), (.045, .045, high + .04), mat='HeroPaint', tone=tone, bevel=.0)
