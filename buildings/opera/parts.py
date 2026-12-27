"""Parts of the opera house that come more than once: mouldings on any line, pillars, windows with rings, doors, lanterns, spikes."""
import numpy as np
from math import sin, cos, pi, tau, sqrt, hypot, atan2
import mason as m, brick, stucco, finestone as fs, ornament as o
from mason import at, around, boxes, box, turned, solid, flat, rib, tube, rect, arch, disc, grow, rng
from sculpt import Relief

GREY, DARK, PALE = np.array([.225, .202, .156]), np.array([.120, .114, .102]), np.array([.350, .296, .212])
OCHRE, BAND, TORUS, CREAM, ATTIC = np.array([.43, .345, .200]), np.array([.335, .255, .150]), np.array([.45, .36, .23]), np.array([.65, .555, .39]), np.array([.335, .262, .165])
GRANITE, STEPS, MARBLE = np.array([.070, .080, .072]), np.array([.40, .30, .235]), np.array([.62, .59, .55])
WOOD, OLDWOOD, DOOR = np.array([.150, .080, .044]), np.array([.130, .074, .042]), np.array([.150, .058, .022])
COPPER, IRON, LAMP = np.array([.060, .052, .046]), np.array([.022, .021, .021]), np.array([.40, .335, .235])
METAL = dict(mat='HeroPaint')
tint = lambda tone: np.asarray(tone)/m.TRIM


def mould(path, prof, tone, **k): m.moulding(path, prof, tint=tint(tone), **{'stone': 1.6, 'even': .035, **k})


def trace(pts, prof, d, tone, mat='HeroStone', caps=True, piece=1.1):
    """A moulding along a line on the wall. pts: (u, z), the outer side to the left of the way (over an arch from left to right). prof: (outwards, d)."""
    P = np.array(pts, float); t = np.diff(P, axis=0); ln = np.linalg.norm(t, axis=1); t /= ln[:, None]; n = np.stack([-t[:, 1], t[:, 0]], 1); M = np.concatenate([n[:1], n[:-1] + n[1:], n[-1:]]); f = np.concatenate([[1.], np.maximum((n[:-1]*n[1:]).sum(1) + 1, .5), [1.]]); M = M/f[:, None]; run = np.concatenate([[0], np.cumsum(ln)]); VV, NN, CC, UU = [], [], [], []
    shade = 1 + rng.normal(0, .035, int(run[-1]/piece) + 2); soft = [np.array(a) if a@b > .8 else None for a, b in zip(n[:-1], n[1:])]
    for i in range(len(t)):
        na = (n[i - 1] + n[i])/np.linalg.norm(n[i - 1] + n[i]) if i and soft[i - 1] is not None else n[i]; nb = (n[i] + n[i + 1])/np.linalg.norm(n[i] + n[i + 1]) if i < len(t) - 1 and soft[i] is not None else n[i]; c = np.asarray(tone)*shade[int(run[i]/piece)]
        for (a, da), (b, db) in zip(prof[:-1], prof[1:]):
            l = hypot(b - a, db - da)
            if l < 1e-6: continue
            wo, wd = -(db - da)/l, (b - a)/l; q = [P[i] + M[i]*a, P[i + 1] + M[i + 1]*a, P[i + 1] + M[i + 1]*b, P[i] + M[i]*b]; VV += [(q[0][0], d + da, q[0][1]), (q[1][0], d + da, q[1][1]), (q[2][0], d + db, q[2][1]), (q[3][0], d + db, q[3][1])]
            NN += [(x[0]*wo, wd, x[1]*wo) for x in (na, nb, nb, na)]; CC += [c*(.72 if wo > .8 and n[i][1] > .5 else 1.)]*4; UU += [(run[i], a + da), (run[i + 1], a + da), (run[i + 1], b + db), (run[i], b + db)]
    m.put(mat, VV, NN, m.quads(len(VV)//4), np.array(UU)/m.TILE, CC)
    if caps:
        from mathutils.geometry import tessellate_polygon
        from mathutils import Vector
        F = [tuple(x) for x in tessellate_polygon([[Vector((a, b, 0)) for a, b in prof]])]
        for i, s in ((0, -1), (-1, 1)): m.put(mat, [(P[i][0] + M[i][0]*a, d + b, P[i][1] + M[i][1]*a) for a, b in prof], [(s*t[i][0], 0, s*t[i][1])]*len(prof), F, np.array(prof)/m.TILE, tone)


def arc(c, r, x0, x1, n=40):
    """Points on a circle round c = (u, z) from x0 over the top to x1."""
    a, b = np.arccos((x0 - c[0])/r), np.arccos((x1 - c[0])/r); w = np.linspace(a, b, n + 1); return np.stack([c[0] + r*np.cos(w), c[1] + r*np.sin(w)], 1)


def basket(uc, half, z0, spring, rise, n=32, p=2.25):
    """An opening with a full-shouldered arch, against the clock from the left foot."""
    w = np.linspace(0, pi, n + 1); c, s = np.cos(w), np.sin(w); return [(uc - half, z0), (uc + half, z0)] + list(zip(uc + half*np.sign(c)*np.abs(c)**(2/p), spring + rise*s**(2/p)))


def eggs(hole, off, d, tone, step=.02):
    """Eggs in their cups along the edge of an opening, up one side, over the arch and down the other."""
    P = np.array(hole[1:] + hole[:1], float)[::-1]; P = np.roll(P, 0, 0); q = np.linalg.norm(np.diff(P, axis=0), axis=1) > 1e-6; P = np.concatenate([P[:1], P[1:][q]]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); L = s[-1]; k = round(L/.205); p = L/k
    t = np.gradient(P, s, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; N = np.stack([-t[:, 1], t[:, 0]], 1); R = Relief(0, L, -.125, .125, step)
    for i in range(k): c = (i + .5)*p; R.blob(c, .01, .068, .088, .085, .02); R.ring(c, .0, .085, .017, .045, .015, .2, 14, 1.18, -2.6, 2.6); R.blob(c + p/2, .0, .018, .10, .05, .02)
    def place(u, v): f = lambda A: np.interp(u, s, A); w = v + off; return f(P[:, 0]) + f(N[:, 0])*w, f(P[:, 1]) + f(N[:, 1])*w
    R.lay(d, tone, place=place, dark=.9, light=.25)


def frustum(a, z0, b, z1, tone, mat='HeroStone', top=True):
    """From the rectangle a = (u0, u1, d0, d1) at z0 to b at z1."""
    c = lambda r, z: [(r[0], r[2], z), (r[1], r[2], z), (r[1], r[3], z), (r[0], r[3], z)]; A, B = c(a, z0), c(b, z1); V, N = [], []
    for i in range(4): j = (i + 1) % 4; q = np.array([A[i], A[j], B[j], B[i]]); g = np.cross(q[1] - q[0], q[2] - q[0]); g /= np.linalg.norm(g); V += list(q); N += [g]*4
    if top: V += B; N += [(0, 0, 1.)]*4
    V = np.array(V); m.put(mat, V, N, m.quads(len(V)//4), np.stack([V[:, 0] + V[:, 1], V[:, 2]], 1)/m.TILE, tone)


def crown(u0, u1, d0, d1, z, iron=True):
    """The head of a pier with its corners cut, and the spike on it."""
    w = .20; frustum((u0, u1, d0, d1), z, (u0 + w*.35, u1 - w*.35, d0, d1 - .02), z + .22, OCHRE*.92, top=False); frustum((u0 + w*.35, u1 - w*.35, d0, d1 - .02), z + .22, (u0 + w*1.7, u1 - w*1.7, d0 + .1, d1 - .12), z + .52, OCHRE*.85)
    if iron: spike((u0 + u1)/2, d1 - .48, z + .50)

def spike(u, d, z):
    k = dict(tone=IRON*1.35, **METAL); turned(u, d, [(.36, z - .05), (.37, z + .02), (.34, z + .05), (.33, z + .22), (.36, z + .25), (.36, z + .29), (.10, z + .33)], 20, False, **k)
    for i in range(8): w = i*tau/8; [box(u + .345*cos(w) - .012, u + .345*cos(w) + .012, d + .345*sin(w) - .012, d + .345*sin(w) + .012, z + .08, z + .19, bevel=0, tone=IRON*1.6, **METAL)]
    turned(u, d, [(.105, z + .30), (.090, z + 1.02), (.15, z + 1.04), (.165, z + 1.07), (.165, z + 1.16), (.12, z + 1.20), (.070, z + 1.24), (.050, z + 2.72), (.085, z + 2.76), (.085, z + 2.80), (.0, z + 3.28)], 12, False, **k)


def flutes(u, z0, z1, d, n=5, w=.40, tone=OCHRE):
    us = u + (np.arange(n) - (n - 1)/2)*w/(n - 1); boxes(np.stack([us, np.full(n, d + .010), np.full(n, (z0 + z1)/2)], 1), (.045, .05, z1 - z0), tone=tone, bevel=.012)


# --- brick piers ----------------------------------------------------------------------------------------------------------------------------------------
def pier(u0, u1, z0, z1, d, left, right, seed, holes=(), **k):
    """Brick front with its two short sides. left, right: how far each side reaches back."""
    brick.wall(u0, u1, z0, z1, d, holes, seed, **k)
    if left:
        with at(u0, 0, 3): brick.wall(d - left, d, z0, z1, 0., (), seed + 500, shift=.13, core=(.0, .03))
    if right:
        with at(u1, 0, 1): brick.wall(-d, -d + right, z0, z1, 0., (), seed + 900, shift=.13, core=(.03, .0))


def base(u0, u1, d, back, stripes, seed, left=True, right=True, granite=True, dark=1., deep=-3.):
    """Everything under the brick, from the ground up: granite blocks, a swelling foot, a band, brick panels between flat posts, a band and a ledge.
    stripes: middles of the brick panels. d: face of the brick above. The sides reach back to `back`."""
    p = [(u0, back), (u0, d), (u1, d), (u1, back)]; p = p[(0 if left else 1):(4 if right else 3)]; k = dict(caps=False, mitre=-1)
    if granite: stones(u0, u1, d + .12, back, deep, 1.46, seed, left, right, corners=True)
    mould(p, [(-.05, 1.44), (.135, 1.46), (.150, 1.50), (.150, 1.60), (.10, 1.63), (.125, 1.68), (.115, 1.75), (.06, 1.80), (.055, 1.90), (0., 1.95)], TORUS, **k); mould(p, [(-.05, 2.27), (.055, 2.28), (.075, 2.31), (.075, 2.35), (0., 2.39)], BAND*1.1*dark, **k); mould(p, [(-.05, 3.37), (.055, 3.38), (.075, 3.41), (.075, 3.46), (0., 3.49)], BAND*1.1*dark, **k); mould(p, [(-.05, 3.86), (.05, 3.88), (.085, 3.93), (.085, 3.98), (-.05, 4.02), (-.30, 4.03)], BAND*1.15*dark, **k)
    w = .20; H = [rect(c, 2*w, 2.36, 3.40) for c in stripes]; f = d + .03; o0, o1 = (0. if left else 1.), (0. if right else 1.)          # a side without a return runs on, to meet the wall round the corner
    for z0, z1, h, t in ((1.93, 2.30, (), BAND), (2.30, 3.44, H, (GREY + BAND)/2), (3.44, 3.90, (), BAND)):
        e = f if h else d + .045; stucco.wall(u0 - (e - d)*o0, u1 + (e - d)*o1, z0, z1, e, h, t*dark, .22)
        for u, q, on in ((u0, 3, left), (u1, 1, right)):
            if on:
                with at(u, 0, q): e = f if h else d + .045; stucco.wall(*((back, e) if q == 3 else (-e, -back)), z0, z1, 0., (), t*dark, .22)
    for c in stripes: around(H[0] if len(stripes) == 1 else rect(c, 2*w, 2.36, 3.40), [(0, -.055), (0, 0)], f, skip_foot=False, tone=GREY*dark); brick.wall(c - w - .01, c + w + .01, 2.34, 3.42, f - .055, (), seed + 300 + round(c*7), core=(0, 0))


def granite_look(n, u, z, r): return GRANITE*(1 + r.normal(0, .11, n))[:, None]*np.where(r.random(n) < .12, 1.25, 1.)[:, None], np.clip(r.normal(0, .002, n), -.004, .005)

def stones(u0, u1, d, back, z0, z1, seed, left=True, right=True, holes=(), corners=False):
    """Granite blocks in rows of about a third of a metre; under the ground only large ones."""
    zs = np.concatenate([[z0, -1.5], np.linspace(-.02, z1, 5)]) if z0 < -2 else np.linspace(z0, z1, max(2, round((z1 - z0)/.37)) + 1); k = dict(zs=zs, look=granite_look, mat='HeroGranite', bevel=.005, sink=.005, length=(.5, .8)); e = .12
    fs.wall(u0 - e*(left or corners), u1 + e*(right or corners), z0, z1, d, holes, seed=seed, **k)
    for u, q, on in ((u0 - e, 3, left), (u1 + e, 1, right)):
        if on:
            with at(u, 0, q): fs.wall(*((back, d) if q == 3 else (-d, -back)), z0, z1, 0., seed=seed + 7, **k)


# --- windows --------------------------------------------------------------------------------------------------------------------------------------------
def ring(u, z, r, d, w=.035, tone=OLDWOOD, n=20): rib(disc(u, z, r, n), w, d - .055, .060, 'HeroWood', tone, True)

def sash(u0, u1, z0, z1, d, cols=3, bars=(.74,), tone=OLDWOOD, transom=None, frame=.075):
    """An old window of many tall panes. transom: height of the thick cross beam with its small teeth."""
    parts = [(z0, z1, bars)] if transom is None else [(z0, transom - .12, ()), (transom + .12, z1, ())]
    for i, (a, b, br) in enumerate(parts): m.window(rect((u0 + u1)/2, u1 - u0, a, b), d, cols=[(k + 1)/cols for k in range(cols - 1)], bars=br, frame=frame, sash=.05, wood=tone, kind=(0, 1, 2, 3, 4, 5, 8, 9, 10, 11, 12, 13, 16, 17, 18, 20, 22, 25))
    if transom is not None:
        box(u0, u1, d - .08, d + .035, transom - .13, transom + .13, mat='HeroWood', tone=tone, bevel=.01); box(u0, u1, d, d + .085, transom + .07, transom + .12, mat='HeroWood', tone=tone*.9, bevel=.01); n = max(3, round((u1 - u0)/.32)); us = u0 + (np.arange(n) + .5)*(u1 - u0)/n
        boxes(np.stack([us, np.full(n, d + .055), np.full(n, transom + .035)], 1), (.07, .05, .075), 'HeroWood', tone*.95, .005)

def under_arch(c, r, a, b, z0, n=14): return [(a, z0), (b, z0)] + [tuple(p) for p in arc(c, r, a, b, n)[::-1]] if a < b else None


def shaft(u, d, z0, z1, r, tone=GREY):
    """The stout columns in the great side window: leaves at the foot, a ring with slits, a smooth swelling shaft, a neck with a plait, a flower and a plaited block."""
    h = z1 - z0; turned(u, d, [(r*1.62, z0), (r*1.62, z0 + .05), (r*1.45, z0 + .17), (r*1.12, z0 + .22), (r*1.30, z0 + .25), (r*1.30, z0 + .30), (r*1.05, z0 + .33), (r*1.05, z0 + .55), (r*1.22, z0 + .57), (r*1.22, z0 + .61), (r, z0 + .64), (r*1.0, z0 + h*.45), (r*.88, z1 - .86), (r*1.02, z1 - .84), (r*1.02, z1 - .80), (r*.85, z1 - .78), (r*.85, z1 - .60), (r*1.05, z1 - .57), (r*1.10, z1 - .30), (r*1.35, z1 - .22)], 20, False, tone=tone)
    for k in range(8): w = k*tau/8; turned(u + r*1.36*cos(w), d + r*1.36*sin(w), [(.0, z0 + .05), (.050, z0 + .09), (.040, z0 + .17), (.0, z0 + .23)], 6, False, tone=tone*1.05); box(u + r*1.03*cos(w) - .012, u + r*1.03*cos(w) + .012, d + r*1.03*sin(w) - .012, d + r*1.03*sin(w) + .012, z0 + .37, z0 + .50, tone=tone*.35, bevel=0)
    for s in (-1, 1): tube([(u + r*.9*cos(w + s*.35*k), d + r*.9*sin(w + s*.35*k), z1 - .77 + .034*k) for w in (.4,) for k in range(6)], .013, 5, 'HeroStone', tone*1.1); tube([(u + r*.9*cos(w + s*.35*k), d + r*.9*sin(w + s*.35*k), z1 - .77 + .034*k) for w in (2.2,) for k in range(6)], .013, 5, 'HeroStone', tone*1.1)
    q = r*1.52; box(u - q, u + q, d - q, d + q, z1 - .27, z1, tone=tone, bevel=.01); frustum((u - r*1.1, u + r*1.1, d - r*1.1, d + r*1.1), z1 - .60, (u - q*.94, u + q*.94, d - q*.94, d + q*.94), z1 - .27, tone*.8, top=False)
    turned(u, d, [(r*.8, z1 - .68), (r*1.42, z1 - .66), (r*1.52, z1 - .625), (r*1.42, z1 - .59), (r*.8, z1 - .57)], 20, False, tone=tone)
    with at(u, -d):
        for k in (0, 1, 3):
            with at(0, 0, k): plait().lay(q, tone*1.05, place=lambda a, b: (a*q/.21, z1 - .135 + b*1.1), dark=.9); flower().lay(r*1.38, tone*1.05, place=lambda a, b: (a*q/.185, z1 - .46 + b*1.35), dark=.9)

@o.once
def plait():
    R = Relief(-.21, .21, -.11, .11, .014); [R.limb([(-.17 + .085*k, s*.075*(-1)**k) for k in range(5)], .017, .025, .006) for s in (-1, 1)]; [R.limb([(-.19, v), (.19, v)], .013, .025) for v in (-.095, .095)]; return R
@o.once
def flower():
    R = Relief(-.24, .24, -.20, .20, .016)
    for s in (-1, 1): R.spiral(s*.135, .06, .070, 1.3, .022, .06, .03, pi/2, s); R.leaf(s*.03, -.10, .22, .035, pi/2 + s*.35, .06, .03)
    R.leaf(0, -.12, .27, .04, pi/2, .08, .04); return R
@o.once
def beads(n, pitch):
    R = Relief(-.01, n*pitch + .01, -.15, .15, .024)
    for k in range(n): c = (k + .5)*pitch; R.ring(c, 0, .115, .022, .03, .02, .2); R.blob(c, 0, .078, .078, .07, .02); R.blob(c + pitch/2, .075, .025, .04, .04, .01); R.blob(c + pitch/2, -.075, .025, .04, .04, .01)
    return R


# --- doors ----------------------------------------------------------------------------------------------------------------------------------------------
def door(u0, u1, z0, z1, d, lights, leaves=2, tone=DOOR):
    """Carved wooden door: round windows in the head, a row of small teeth, then leaves with an oval, a tall panel with a round top and a low one."""
    w = u1 - u0; zh = z1 - .95; r = min(.27, .40*w/lights); us = [u0 + (k + .5)*w/lights for k in range(lights)]; H = [disc(u, z1 - .48, r, 24) for u in us]; k = dict(mat='HeroWood', tone=tone); m.wall(u0, u1, z0, z1, d, H, mat='HeroWood', bevel=None, course=9., length=(9., 10.), joint=False, tint=np.asarray(tone)/m.TRIM)
    for h, u in zip(H, us): around(h, [(0, -.06), (0, 0), (0, .035), (.045, .05), (.07, .0)], d, 'HeroWood', skip_foot=False, tone=tone*1.1); m.window(h, d - .03, cols=(), bars=(), frame=.012, wood=tone, kind=(0, 1, 2, 9, 10, 17, 18), foot=True)
    for z, a, b in ((zh, .06, .07), (zh - .27, .05, .06), (z0 + .10, .10, .05)): box(u0, u1, d, d + b, z - a, z + a*.5, bevel=.012, **k)
    n = round(w/.10); boxes(np.stack([u0 + (np.arange(n) + .5)*w/n, np.full(n, d + .02), np.full(n, zh - .165)], 1), (.045, .05, .16), 'HeroWood', tone*.95, .006); lw = w/leaves
    for i in range(leaves):
        a = u0 + i*lw; c = a + lw/2; q = min(.30, lw*.33); t = tone*rng.uniform(.9, 1.1); prof = [(0, 0), (.0, .022), (.02, .034), (.045, .030), (.05, 0)]; top = zh - .38
        around([(c + q*.72*cos(v), top - .30 + .27*sin(v)) for v in np.linspace(0, tau, 24, endpoint=False)], prof, d, 'HeroWood', skip_foot=False, tone=t); m.flat([(c + q*.30*cos(v), top - .30 + .14*sin(v)) for v in np.linspace(0, tau, 14, endpoint=False)], d + .012, 'HeroWood', t*1.1)
        lo = z0 + .95; around(arch(c, q*.80, lo, top - .72 - q*.8, 12), prof, d, 'HeroWood', skip_foot=False, tone=t); around(arch(c, q*.42, lo + .14, top - .86 - q*.8, 10), [(0, 0), (0, .016), (.03, .0)], d, 'HeroWood', skip_foot=False, tone=t*1.1); around(rect(c, q*1.7, z0 + .24, z0 + .78), prof, d, 'HeroWood', skip_foot=False, tone=t); solid([(c - q*.45, z0 + .51), (c, z0 + .34), (c + q*.45, z0 + .51), (c, z0 + .68)], d, d + .03, 'HeroWood', t*1.05)
        if i: box(a - .035, a + .035, d, d + .045, z0, zh - .27, bevel=.012, **k); tube([(a - .10, d + .02, z0 + 1.05), (a - .10, d + .09, z0 + 1.08), (a - .10, d + .09, z0 + 1.32), (a - .10, d + .02, z0 + 1.35)], .012, 6, tone=np.array([.45, .30, .10]))


# --- iron and stone lamps -------------------------------------------------------------------------------------------------------------------------------
def lantern(u, d, z, s=1.):
    """Six-sided, wider above; milky glass, a dark hat with a small knob. z: its foot."""
    k = dict(tone=IRON*2.2, **METAL); q = lambda rs: [(r*s, z + h*s) for r, h in rs]; turned(u, d, q([(.0, -.02), (.055, .0), (.10, .03), (.10, .05)]), 6, **k); turned(u, d, q([(.095, .05), (.165, .36)]), 6, tone=(.50, .53, .50), mat='HeroGlow')
    for i in range(6): w = pi/6 + i*tau/6; tube([(u + r*s*cos(w), d + r*s*sin(w), z + h*s) for r, h in ((.100, .05), (.172, .36))], .009*s, 4, tone=IRON*2)
    turned(u, d, q([(.150, .355), (.205, .36), (.195, .39), (.125, .47), (.10, .48), (.085, .53), (.03, .56), (.022, .585), (.038, .61), (.022, .635), (.0, .70)]), 6, **k)

def grooved(u, d, rings, n=16, deep=.10, tone=LAMP, mat='HeroStone'):
    """A turned thing with upright grooves. rings: (radius, z, how deep the grooves are, 0 to 1)."""
    k = 4*n; w = tau*np.arange(k + 1)/k; g = np.abs(np.sin(w*n/2))**.7; R = np.array(rings, float); V = np.stack([np.stack([u + r*(1 - deep*f*(1 - g))*np.cos(w), d + r*(1 - deep*f*(1 - g))*np.sin(w), np.full(k + 1, z)], 1) for r, z, f in R]); F = m.grid_faces(k + 1, len(R)); P = V.reshape(-1, 3); N = np.zeros_like(P); q = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
    for j in range(3): np.add.at(N, F[:, j], q)
    N[::k + 1] = N[k::k + 1] = N[::k + 1] + N[k::k + 1]; out = P - [u, d, 0]; out[:, 2] = 0; s = np.sign((N*out).sum(1).sum()); C = np.asarray(tone)*(.62 + .38*np.where(R[:, 2:] > 0, g[None], 1.)).reshape(-1, 1); m.put(mat, P, N*s, F, np.stack([np.tile(w*.3, len(R)), P[:, 2]], 1)/m.TILE, C)

def candelabrum(u, d, z, turn=0.):
    """The great lamps on the ends of the ramps: painted cast iron, a fluted bell, a fluted club, four arms and five lanterns, 4.15 m."""
    t = LAMP; turned(u, d, [(.46, z), (.47, z + .05), (.42, z + .09), (.28, z + .10)], 24, False, tone=t); grooved(u, d, [(.42, z + .08, 1), (.36, z + .14, 1), (.27, z + .30, 1), (.20, z + .52, 1), (.19, z + .68, 1), (.21, z + .76, 0)], 16, .16)
    turned(u, d, [(.21, z + .75), (.13, z + .79), (.13, z + .82), (.20, z + .87), (.215, z + .95), (.15, z + 1.01), (.10, z + 1.04), (.11, z + 1.08), (.22, z + 1.13), (.255, z + 1.22), (.255, z + 1.27)], 20, False, tone=t); grooved(u, d, [(.262, z + 1.26, 0), (.25, z + 1.36, 1), (.20, z + 1.62, 1), (.15, z + 1.95, 1), (.135, z + 2.28, 1), (.15, z + 2.33, 0)], 14, .16)
    turned(u, d, [(.15, z + 2.32), (.07, z + 2.36), (.08, z + 2.40), (.13, z + 2.45), (.08, z + 2.51), (.075, z + 2.55), (.115, z + 2.60), (.07, z + 2.66), (.065, z + 2.72), (.14, z + 2.79), (.14, z + 2.86), (.06, z + 2.93), (.10, z + 3.00), (.055, z + 3.06), (.05, z + 3.12), (.095, z + 3.19), (.05, z + 3.26), (.05, z + 3.32), (.08, z + 3.38), (.05, z + 3.46)], 14, False, tone=t); lantern(u, d, z + 3.45, 1.05)
    for i in range(4):
        w = turn + pi/4 + i*pi/2; c, s = cos(w), sin(w); tube([(u + r*c, d + r*s, z + h) for r, h in ((.08, 2.80), (.20, 2.70), (.32, 2.68), (.44, 2.74), (.50, 2.84), (.50, 2.93))], [.038, .034, .032, .032, .034, .036], 8, 'HeroStone', t); x, y = u + .50*c, d + .50*s
        turned(x, y, [(.0, z + 2.60), (.03, z + 2.63), (.035, z + 2.68), (.02, z + 2.72), (.05, z + 2.78), (.05, z + 2.83), (.03, z + 2.87), (.085, z + 2.92), (.085, z + 2.95)], 10, False, tone=t); lantern(x, y, z + 2.95, .92)

def rail_lamp(u, d, z):
    """The lamps on the corner posts of the balcony, 2.2 m."""
    t = LAMP; grooved(u, d, [(.26, z, 0), (.24, z + .06, 1), (.16, z + .20, 1), (.12, z + .32, 1), (.13, z + .36, 0)], 12, .16); turned(u, d, [(.13, z + .35), (.08, z + .39), (.11, z + .44), (.07, z + .49)], 14, False, tone=t); grooved(u, d, [(.07, z + .48, 0), (.115, z + .56, 1), (.10, z + .85, 1), (.065, z + 1.12, 1), (.08, z + 1.16, 0)], 12, .14)
    turned(u, d, [(.08, z + 1.15), (.045, z + 1.19), (.085, z + 1.25), (.04, z + 1.31), (.05, z + 1.36), (.10, z + 1.40), (.045, z + 1.45), (.04, z + 1.52)], 12, False, tone=t); lantern(u, d, z + 1.50, .95)


BALUSTER = [(.075, 0), (.105, .02), (.105, .055), (.065, .08), (.075, .11), (.125, .19), (.135, .25), (.12, .30), (.075, .37), (.050, .46), (.046, .52), (.070, .55), (.070, .575), (.050, .59), (.085, .62), (.085, .65)]
def balusters(us, d, z, h=.65, tone=PALE): t = tone; [turned([u], [e], [(r*1.0, z + q*h/.65) for r, q in BALUSTER], 14, False, tone=np.asarray(t)*rng.uniform(.86, 1.14)*(1, 1, .97)) for u, e in zip(*np.broadcast_arrays(us, d))]
