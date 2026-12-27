"""Makes textures/tile_*: the glazed tiles, drawn from code. Stone, steps and roof come from ../government-house/textures.
blender -b --factory-startup -P textures.py"""
import sys, os
import numpy as np
from math import pi, tau, sin, cos
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import pictures
from pictures import enc, band, orm
from carve import stroke, leaf, curl, gothic, arc
from sizes import *
N = 2048; dice = np.random.default_rng(1913)
def lin(h): a = np.array([int(h[i:i + 2], 16)/255 for i in (0, 2, 4)]); return np.where(a <= .04045, a/12.92, ((a + .055)/1.055)**2.4)
RED, BLUE, WHITE, GOLD, PALE, JOINT = map(lin, ('6e1419', '7fb9d6', 'dcdacf', 'b57a1e', 'c9cfcf', '3a2622'))


class Sheet:
    """A piece of the picture with its own metres: u to the right, z up."""
    def __init__(s, name, u0, u1, z0, z1, ground):
        x0, y0, x1, y1 = [round(v*N) for v in ATLAS[name]]; s.at = x0, y0, x1, y1; w, h = x1 - x0, y1 - y0; s.k = w/(u1 - u0); s.kz = h/(z1 - z0)
        U, Z = np.meshgrid(u0 + (np.arange(w) + .5)*(u1 - u0)/w, z0 + (np.arange(h) + .5)*(z1 - z0)/h); s.P = np.stack([U, Z], 2); s.U, s.Z = U, Z; s.C = np.empty((h, w, 3)); s.C[:] = ground; s.joint = np.zeros((h, w)); s.gold = np.zeros((h, w))
    def near(s, lo, hi):
        """The window of the picture between two corners in metres: rows and columns."""
        h, w = s.U.shape; i = lambda v, o, n, k: int(np.clip((v - o)*k, 0, n)); return slice(i(lo[1], s.Z[0, 0], h, s.kz), min(i(hi[1], s.Z[0, 0], h, s.kz) + 2, h)), slice(i(lo[0], s.U[0, 0], w, s.k), min(i(hi[0], s.U[0, 0], w, s.k) + 2, w))
    def cut(s, make, pts, wide, col, soft):
        """Paints a shape only in the window where it can be."""
        p = np.asarray(pts, float); q = s.near(p.min(0) - wide, p.max(0) + wide); P = s.P[q]
        if not P.size: return
        m_ = np.clip(make(P)/soft, 0, 1)[..., None]; s.C[q] = s.C[q]*(1 - m_) + np.asarray(col)*m_
        if col is GOLD: s.gold[q] = np.maximum(s.gold[q], m_[..., 0])
    def leaf(s, a, b, wide, col, lobes=2, curl=0.):
        l = np.hypot(*(np.asarray(b) - np.asarray(a))); s.cut(lambda P: leaf(P, a, b, wide, 1., lobes, curl), [a, b], wide + .4*l, col, .35)
    def paint(s, mask, col, soft=.35):
        m_ = np.clip(np.asarray(mask, float)/soft, 0, 1)[..., None]; s.C = s.C*(1 - m_) + np.asarray(col)*m_
        if col is GOLD: s.gold = np.maximum(s.gold, m_[..., 0])
    def line(s, p, w, col): s.cut(lambda P: stroke(P, p, w, 1., 1.), p, np.max(w) + .01, col, .5)
    def disc(s, c, r, col): s.cut(lambda P: np.hypot(P[..., 0] - c[0], P[..., 1] - c[1]) < r, [c], r + .01, col, 1.)
    def ring(s, c, r, w, col): s.cut(lambda P: np.abs(np.hypot(P[..., 0] - c[0], P[..., 1] - c[1]) - r) < w/2, [c], r + w, col, 1.)
    def cells(s, size, where=None, deep=.55, uneven=.10):
        """Broken into small tiles that do not fit quite tightly."""
        g = size; q = s.P/g; i = np.floor(q).astype(int); best = np.full(s.U.shape, 9.); two = best.copy(); own = np.zeros(s.U.shape); r = np.random.default_rng(7).random((64, 64, 3))
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                x, y = i[..., 0] + a, i[..., 1] + b; e = r[x % 64, y % 64]; d = np.hypot(x + .5 + (e[..., 0] - .5)*.75 - q[..., 0], y + .5 + (e[..., 1] - .5)*.75 - q[..., 1]); near = d < best; two = np.where(near, best, np.minimum(two, d)); own = np.where(near, e[..., 2], own); best = np.where(near, d, best)
        j = np.clip(1 - (two - best)*g*s.k/2.2, 0, 1); w = np.ones(s.U.shape, bool) if where is None else where; s.C = np.where(w[..., None], s.C*(1 + uneven*2*(own - .5))[..., None]*(1 - deep*j)[..., None], s.C); s.joint = np.where(w, np.maximum(s.joint, j), s.joint)
    def flower(s, c, r, col=GOLD, k=6, eye=WHITE):
        for i in range(k): a = tau*i/k + pi/2; s.line([(c[0] + r*.25*cos(a), c[1] + r*.25*sin(a)), (c[0] + r*.78*cos(a), c[1] + r*.78*sin(a))], [r*.16, r*.30], col)
        s.disc(c, r*.30, RED); s.disc(c, r*.17, eye)
    def scroll(s, c, r, a0, turns, hand, col=WHITE, leaves=4, w=.030, size=.8):
        q = curl(c, r, a0, turns, 40, hand); s.line(q, np.linspace(w*.7, w*.35, len(q)), GOLD); s.disc(q[-1], w*1.7, col)
        for i in range(leaves):
            j = int(2 + i*24/max(leaves, 1)); t = q[j + 1] - q[j]; t /= np.linalg.norm(t); n_ = (q[j] - np.asarray(c)); n_ /= np.linalg.norm(n_); s.leaf(q[j], q[j] + (t*.85 + n_*.75)*r*size*(1 - .05*i), r*.52, col, 2, .12*hand)
    def star(s, c, r, col, inner=.42, turn=pi/2):
        a = np.arctan2(s.Z - c[1], s.U - c[0]) - turn; d = np.hypot(s.U - c[0], s.Z - c[1]); w = np.abs((a + pi/5) % (tau/5) - pi/5); x, y = d*np.cos(w), d*np.sin(w); bx, by = r*inner*cos(pi/5), r*inner*sin(pi/5); s.paint((r - x)*by - (r - bx)*y > 0, col, 1.)


def medallion(s, c, r):
    """White and blue rings with a white star and gold lines round it; the golden star itself is stone work."""
    s.disc(c, r, WHITE); s.disc(c, r*.95, BLUE); s.ring(c, r*.93, r*.03, GOLD); s.disc(c, r*.66, WHITE); s.ring(c, r*.66, r*.035, GOLD)
    for i in range(5):
        a = pi/2 + pi/5 + tau*i/5
        for h in (-1, 1): q = curl((c[0] + r*.46*cos(a + h*.24), c[1] + r*.46*sin(a + h*.24)), r*.10, np.degrees(a) - 90*h, 1., 18, h); s.line(q, r*.022, GOLD)
    s.star(c, r*.60, GOLD, .45); s.star(c, r*.55, PALE, .45)


def field():
    """Half of the field over a tall window; the other half is its mirror. u from the left edge to the middle."""
    h = SPAN/2; s = Sheet('field', 0, h, -HIGH, 0, BLUE); A = gothic(h, ARCH['w'], -30, ARCH['spring'] - FIELD_TOP, ARCH['high'], 40); A = A[(A[:, 1] > ARCH['spring'] - FIELD_TOP - 1) & (A[:, 0] <= h + 1e-6)]; A = A[np.argsort(A[:, 1])]
    d = np.full(s.U.shape, 99.)
    for a, b in zip(A[:-1], A[1:]):
        v = b - a; t = np.clip(((s.P - a)@v)/max(v@v, 1e-12), 0, 1); d = np.minimum(d, np.hypot(*np.moveaxis(s.P - a - t[..., None]*v, -1, 0)))
    side, top = s.U, -s.Z; rim = np.minimum(np.minimum(side, top), d); wide = .36
    s.paint(rim < .055, WHITE, 1.); s.paint(np.abs(rim - .062) < .010, GOLD, 1.); inner = rim > wide; s.paint(np.abs(rim - wide) < .045, WHITE, 1.); s.paint(np.abs(rim - wide + .050) < .009, GOLD, 1.); s.paint(inner & (rim > wide + .045), RED, 1.); s.paint(np.abs(rim - wide - .055) < .010, GOLD, 1.)
    keep = s.C.copy(), s.gold.copy(); mid = .20
    # flowers and twigs that run round the blue border
    def chain(p, step=.50, first=.25):
        p = np.asarray(p, float); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = max(1, round((l[-1] - first)/step)); at = lambda x: np.array([np.interp(x, l, p[:, 0]), np.interp(x, l, p[:, 1])])
        for i in range(n):
            x = first + i*(l[-1] - first)/n; c = at(x); s.disc(c, .088, WHITE); s.ring(c, .088, .012, GOLD); s.flower(c, .070)
            for h_ in (-1, 1):
                a, b = at(x + h_*.10), at(x + h_*.25); s.line([a, b], [.011, .004], GOLD); t = (b - a)/max(np.linalg.norm(b - a), 1e-6); n_ = np.array([-t[1], t[0]])
                for e in (-1, 1): s.leaf(a, a + t*.14 + n_*e*.075, .05, WHITE if h_ > 0 else GOLD, 1)
    chain([(mid, -HIGH + .1), (mid, -.45)]); chain([(.45, -mid), (h + .24, -mid)], .45, .2); q = gothic(h, ARCH['w'] + 2*mid, -30, ARCH['spring'] - FIELD_TOP, ARCH['high'] + mid*1.25, 40); q = q[(q[:, 0] <= h + 1e-6) & (q[:, 1] > ARCH['spring'] - FIELD_TOP + 1.05)]; q = q[np.argsort(q[:, 1])]; chain(q, .47, .15)
    for a in (225, 270, 315, 180, 0): t = np.radians(a); s.leaf((mid + .02, -mid - .02), (mid + .02 + .19*cos(t), -mid - .02 + .19*sin(t)), .09, GOLD, 1)
    for a, l in ((90, .62), (72, .50), (108, .40)): t = np.radians(a); s.leaf((.13, -HIGH + .55), (.13 + l*cos(t), -HIGH + .55 + l*sin(t)), .11, GOLD, 3)
    s.C = np.where((rim > wide - .05)[..., None], keep[0], s.C); s.gold = np.where(rim > wide - .05, keep[1], s.gold); C0, g0 = s.C.copy(), s.gold.copy()
    # the red field: medallion, scrolls, flowers
    c = (.98, -.98); s.scroll((.82, -1.86), .34, 80, 1.2, -1, leaves=5); s.scroll((.62, -2.50), .20, 90, 1.1, 1, leaves=3); s.scroll((.50, -1.60), .13, 0, 1.1, -1, leaves=3); s.scroll((1.08, -1.72), .13, 200, 1.1, 1, leaves=3); s.scroll((1.90, -1.62), .11, 90, 1.1, 1, leaves=2); s.scroll((1.62, -1.32), .24, 170, 1.2, 1, leaves=4); s.scroll((1.72, -.72), .22, 200, 1.1, -1, leaves=4); s.scroll((2.12, -1.42), .17, 20, 1.1, 1, leaves=3)
    s.scroll((1.35, -1.72), .17, 120, 1., -1, leaves=2); s.leaf((.50, -.62), (.72, -.44), .16, WHITE, 2); s.leaf((h, -1.22), (h, -1.55), .30, WHITE, 2); s.leaf((h, -.92), (h, -.50), .30, WHITE, 2)
    for a in (-.7, .1, .9): s.leaf((1.66, -.98), (1.66 + .34*sin(a), -.98 + .40*cos(a)), .13, WHITE, 2)
    for p in ((.48, -1.45), (.47, -2.05), (1.40, -.50), (2.2, -.52)): s.disc(p, .03, GOLD)
    s.flower((2.09, -.98), .19); medallion(s, c, .50); s.C = np.where((rim < wide + .07)[..., None], C0, s.C); s.gold = np.where(rim < wide + .07, g0, s.gold)
    s.cells(.085, inner & (np.hypot(s.U - c[0], s.Z - c[1]) > .5), .55); s.cells(.12, ~inner, .28, .05); return s


def strip():
    """A long red strip with five blue lozenges and white scrolls."""
    w, h = STRIP; s = Sheet('strip', -w/2, w/2, 0, h, RED)
    for k in range(-2, 3):
        c = k*w/5.7; x = np.abs(s.U - c)/.40 + np.abs(s.Z - h/2)/(h*.44); s.paint(x < 1, GOLD, 1.); s.paint(x < .94, BLUE, 1.)
        for e in (-1, 1): s.scroll((c + e*.10, h*.56), .075, 90 + e*90, 1.1, -e, WHITE if k else GOLD, 2, .014, 1.0); s.scroll((c + e*.08, h*.33), .055, 270, 1., e, WHITE, 1, .010, 1.)
        if not k: s.flower((c, h/2), .12)
    for k in range(-3, 4):
        c = (k - .5)*w/5.7 if k > -3 else None
        if c is None: continue
        for e in (-1, 1):
            for f in (-1, 1): s.scroll((c + e*.15, h/2 + f*.15), .115, 90*f, 1.1, e*f, WHITE, 3, .018, 1.); 
        s.flower((c, h/2), .07)
    e = np.minimum(np.minimum(s.U + w/2, w/2 - s.U), np.minimum(s.Z, h - s.Z)); s.paint(e < .055, WHITE, 1.); s.paint(np.abs(e - .062) < .008, GOLD, 1.); s.cells(.075, e > .06, .5); s.cells(.11, e <= .06, .3, .05); return s


def red():
    """The plain red field behind the golden letters, a white line above and below."""
    s = Sheet('red', 0, 6.4, 0, .64, RED); e = np.minimum(s.Z, .64 - s.Z); s.paint(e < .045, PALE, 1.); s.paint(e < .018, BLUE, 1.); s.cells(.075, e > .045, .5, .14); s.cells(.10, e <= .045, .3, .05); return s


def end():
    s = Sheet('end', 0, 1.7, 0, .348, RED)
    for c, h in ((.25, 1), (.62, -1), (1.0, 1), (1.38, -1)): s.scroll((c, .17), .12, 180, 1.2, h, WHITE, 5, .018, 1.)
    s.cells(.075, None, .5); return s


def corner(name, down):
    """The three-sided pieces between the round windows. They fill a square; the stone cuts them. The point is below."""
    s = Sheet(name, -1, 1, 0, 2, RED)
    if down: s.scroll((-.36, 1.52), .26, 60, 1.2, 1, WHITE, 4, .035, .8); s.scroll((.36, 1.52), .26, 120, 1.2, -1, WHITE, 4, .035, .8); s.flower((-.36, 1.52), .17); s.flower((.36, 1.52), .17)
    else: s.scroll((-.32, 1.45), .20, 60, 1.2, 1, WHITE, 3, .035, .8); s.scroll((.32, 1.45), .20, 120, 1.2, -1, WHITE, 3, .035, .8)
    for z, l, w in ((.55, .50, .34), (.95, .42, .40)):
        for e in (-.75, 0, .75): s.leaf((0, z), (l*sin(e), z + l*cos(e)), w*.5, WHITE, 2)
    s.line([(0, .15), (0, 1.0)], [.02, .05], GOLD); s.cells(.14, None, .5); return s


def disc():
    r = DISC; s = Sheet('disc', -r, r, -r, r, RED*1.5); d = np.hypot(s.U, s.Z); s.cells(.075, d > r*.66, .5, .16); s.disc((0, 0), r*.66, WHITE); s.disc((0, 0), r*.63, BLUE)
    for i in range(5):
        a = pi/2 + pi/5 + tau*i/5
        for h in (-1, 1): s.scroll((r*.45*cos(a + h*.17), r*.45*sin(a + h*.17)), r*.085, np.degrees(a) + 180, 1.1, h, WHITE, 3, r*.022, 1.2)
        s.leaf((r*.34*cos(a), r*.34*sin(a)), (r*.60*cos(a), r*.60*sin(a)), r*.14, WHITE, 2)
    s.star((0, 0), r*.62, GOLD, .47); s.star((0, 0), r*.58, WHITE, .47); s.star((0, 0), r*.50, BLUE*.8, .47); s.cells(.09, d < r*.63, .25, .05); return s


col = np.ones((N, N, 3))*RED; J = np.zeros((N, N)); G = np.zeros((N, N))
for s in (field(), strip(), red(), end(), disc(), corner('top', True), corner('low', False)): x0, y0, x1, y1 = s.at; col[y0:y1, x0:x1] = s.C; J[y0:y1, x0:x1] = s.joint; G[y0:y1, x0:x1] = s.gold
soot = .5 + .5*np.tanh(band(N, 3, 40, 5)); fine = band(N, 200, 700, 6)
col = col*(1 - .16*soot[..., None] + .02*fine[..., None]); rough = np.clip(.42 + .16*soot + .5*J + .02*fine, 0, 1)
pictures.save(os.path.join(here, 'textures'), 'tile_color', enc(np.clip(col, 0, 1)), 88); pictures.save(os.path.join(here, 'textures'), 'tile_orm', orm(1 - .3*J, rough, G*.55*(1 - J)), 74)

# the windows: upper floors 0 to 15 dark rooms, now and then with curtains; 16 to 23 the half rounds; 24 to 31 the ground floor, frosted glass (even numbers) and dark rooms
import darkpanes
darkpanes.make(os.path.join(here, 'textures'), 1913, cloths=lambda k: 0 if k >= 16 else {1: 2, 4: 2, 6: 1, 9: 2, 12: 2, 14: 2}.get(k, 0), frost=range(24, 32, 2))
