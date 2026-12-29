"""The outer walls: stone with pockets of light, the glass box, glass walls, the grey boxes of the cinema, the back."""
import numpy as np
import cladding as cl
from curtain import lay
import shape as S
from skin import Face, stone, glass, marks, run, post, poly, plates, slab, reveal, STONE, WARM, BAR, WHITE, BLACK, dice

PALE = lambda i, j: int(dice.integers(0, 8)); LOW = -3.2; GREY = np.array([1., 1., 1.])
GROOVE = [1.1, 3.35, 5.6, 7.85, 10.1, 13.4, 15.6, 17.8, 20.0]


def front():
    f = Face((S.STONE_L, S.FRONT), (S.BOX[1], S.FRONT)); X = f.x          # the long stone wall under terrace and glass box
    shops = [(X(a), X(b), S.STREET + .1, 9.6) for a, b in ((-72.4, -62.3), (-61.2, -53.9), (-53.1, -46.0), (-45., -38.4))]; windows = [(X(a), X(b), -.9, 4.1) for a, b in ((-20.4, -5.7), (-4.1, 7.8), (8.7, 16.5), (17.6, 24.2))]
    P = []
    for r, (z, off) in enumerate(((2.45, 0.), (5.65, 1.9), (8.85, 5.6), (12.05, 3.1), (15.25, 7.2), (18.45, 1.2))):
        for k in range(15):
            x = 43. - 8.7*k - off; u = X(x)
            if not .6 < u < f.long - 2.2 or (z > 11 and x > S.STONE_M - 3.): continue
            if any(q[0] - .6 < v < q[1] + .6 and q[2] - .3 < h < q[3] + .3 for q in shops + windows for v in (u, u + 1.7) for h in (z, z + 1., z + 2.05)): continue
            P.append((u, z))
    low = [p for p in P if p[1] < 9.5]; high = [p for p in P if p[1] > 9.5]; m = X(S.STONE_M)
    way = [(*sorted((X(-2.), X(26.))), LOW - .1, -1.1)]          # the passage of the metro runs through here below the ground
    stone(f, LOW, S.TERRACE, low, shops + windows + way, side=1); g = Face((S.STONE_L, S.FRONT), (S.STONE_M, S.FRONT)); stone(g, S.TERRACE, S.BLOCK_TOP, high, side=1)
    for a, b, c, d in shops:
        glass(f, marks(a, b, 1.7), [c, 1.4, 3.4], lambda i, j: int(dice.integers(8, 16)), -.52); glass(f, marks(a, b, 2.4), [3.6, 6.6, d], lambda i, j: int(dice.integers(28, 32)), -.30); run(f, a, b, 3.5, .5, -.6, -.1, BAR*1.6)
    for a, b, c, d in windows: glass(f, marks(a, b, 1.9), [c, 2.6, d], lambda i, j: int(dice.integers(8, 16)) if (a > 30 and a < 90) else int(dice.integers(28, 32)), -.40)
    run(f, 0, f.long, .0, .5, .0, .03, STONE*.5, 'Dark')
    # the block's end beside the terrace, its top
    e = Face((S.STONE_M, S.FRONT), (S.STONE_M, -52.)); stone(e, S.TERRACE - .2, (S.BLOCK_TOP, S.BLOCK_TOP), tone=STONE*.96); slab([(S.STONE_L + .06, S.FRONT + .02), (S.STONE_M - .02, S.FRONT + .02), (S.STONE_M - .02, -52.), (S.STONE_L + .06, -52.)], 18.5, S.BLOCK_TOP - .02, STONE*.9, 'Stone')
    coping(f, .012, m, S.BLOCK_TOP)


def coping(f, a, b, z, z1=None): z1 = z if z1 is None else z1; cl.beam(f.p(a, z + .03, -.22), f.p(b, z1 + .03, -.22), .56, .12, BAR*2.2, 'Frame')


def glassbox():
    a, b = S.BOX; f = Face((a, S.FRONT + .02), (b, S.FRONT + .02)); Z = [S.TERRACE, 15.5, 19., S.TOP]; glass(f, marks(0, f.long, 2.1), Z, PALE, .06, shade=(.93, .98, 1.)); r = Face((b, S.FRONT), (b, S.GLASS_Y)); glass(r, marks(0, r.long, 2.05), Z, PALE, .05)
    s = Face((b, S.FRONT), (b, S.GLASS_Y)); stone(s, LOW, S.TERRACE); l = Face((a, -53.4), (a, S.FRONT)); glass(l, marks(0, l.long, 2.4), Z, lambda i, j: 20 + int(dice.integers(0, 4)), .05)
    slab([(a - .02, S.FRONT + .1), (b + .02, S.FRONT + .1), (b + .02, -50.), (a - .02, -50.)], 18.5, S.TOP + .02, BAR*3, 'Frame')
    ring((33.9, S.FRONT - .55, 18.4))


def ring(c):
    """The sign: two rings in one another, set out of the middle. The name below it is left out and the colours are not those of the mall."""
    c = np.array(c); col = [np.array(k) for k in ((.10, .13, .17), (.16, .30, .34), (.42, .45, .46), (.12, .20, .24))]
    for r0, r1, o, n in ((2.0, 2.75, (0, 0), 28), (1.0, 1.45, (.25, -.15), 18), (.12, .62, (.45, -.3), 12)):
        A = np.linspace(0, 2*np.pi, n + 1); m = c + [o[0], 0, o[1]]
        for i in range(n):
            P = lambda r, a, y: m + np.array([np.cos(a)*r, y, np.sin(a)*r]); a, b = A[i], A[i + 1]; t = col[int(dice.integers(0, 4))]
            poly([P(r0, a, -.18), P(r1, a, -.18), P(r1, b, -.18), P(r0, b, -.18)], 'Frame', t, look=(0, -1, 0)); poly([P(r0, a, .18), P(r1, a, .18), P(r1, b, .18), P(r0, b, .18)], 'Frame', t, look=(0, 1, 0))
            for r, s in ((r0, -1), (r1, 1)): h = (a + b)/2; poly([P(r, a, -.18), P(r, b, -.18), P(r, b, .18), P(r, a, .18)], 'Frame', (.42, .43, .44), look=(np.cos(h)*s, 0, np.sin(h)*s))
        for a in (.6, 2.4, 4.4): q = m + np.array([np.cos(a)*(r0 + r1)/2, .15, np.sin(a)*(r0 + r1)/2]); cl.beam(q, q + [0, .42, 0], .1, .1, (.3, .3, .3), 'Frame')


def tall():
    """The high glass wall behind the free columns, with shops and a cafe at its foot."""
    f = Face((S.BOX[1], S.GLASS_Y), (S.KX - 1.9, S.GLASS_Y)); U = marks(0, f.long, 2.1); dark = {(13, 3), (14, 3)}
    glass(f, U, [LOW, .15, 3.1, 5.9, 9.1, 12.4, 15.7, 19.5, 23.2], lambda i, j: int(dice.integers(16, 20)) if j == 0 else int(dice.integers(8, 16)) if j < 2 else (int(dice.integers(8, 16)) if dice.random() < .5 else PALE(i, j)) if j == 2 else int(dice.integers(16, 20)) if (i in (13, 14) and j == 5) else PALE(i, j), 0., shade=(.90, .97, 1.)); slab([(S.BOX[1], S.GLASS_Y + .105), (S.KX - 1.9, S.GLASS_Y + .105), (S.KX - 1.9, -50.04), (S.BOX[1], -50.04)], 18.5, 23.18, BAR*3, 'Frame')
    for u in (3.2, 16.5): cl.box(f.p(u, 0)[0], f.p(u + 3, 0)[0], S.GLASS_Y - 1.3, S.GLASS_Y - .05, 3.05, 3.2, BAR*1.4, 'Frame')


def terrace():
    """What one sees behind the terrace: a stone piece and a window wall."""
    y = -53.4; a, m, b = S.STONE_M, -10., S.BOX[0]; f = Face((a, y), (m, y)); stone(f, S.TERRACE - .1, S.TOP - .6, holes=[(2.2, 9.6, S.TERRACE + .1, 15.6)], tone=WARM*.95); coping(f, 0, f.long, S.TOP - .6); glass(f, marks(2.2, 9.6, 1.85), [S.TERRACE + .1, 15.6], lambda i, j: 20 + int(dice.integers(0, 4)), -.3)
    g = Face((m, y), (b, y)); glass(g, marks(0, g.long, 2.1), [S.TERRACE - .05, 15.4, 18.7, S.TOP - .6], lambda i, j: 20 + int(dice.integers(0, 4)) if j < 2 else PALE(i, j), .0); slab([(a, y + .105), (b, y + .105), (b, -48.), (a, -48.)], 18.5, S.TOP - .62, BAR*3, 'Frame')
    slab([(a + .02, S.FRONT + .1), (b - .02, S.FRONT + .1), (b - .02, y), (a + .02, y)], S.TERRACE - .5, S.TERRACE - .02, (.8, .74, .68), 'Pave'); h = Face((a, S.FRONT + .22), (b, S.FRONT + .22)); rail(h, 0, h.long, S.TERRACE)
    for x in (-17., -11.5, -3.6, 4., 11., 18.):
        yy = -58.8 + dice.uniform(-1.3, 1.); cl.box(x - .45, x + .45, yy - .45, yy + .45, S.TERRACE - .02, S.TERRACE + .75, (.10, .09, .085), 'Frame'); shrub((x, yy, S.TERRACE + 1.95), .95)


def rail(f, a, b, z, high=1.15, step=1.6):
    """A balustrade of glass between slim posts."""
    U = marks(a, b, step)
    for u, v in zip(U[:-1], U[1:]):
        for s, d in ((1, .012), (-1, -.012)): poly([f.p(u + .06, z + .08, d), f.p(v - .06, z + .08, d), f.p(v - .06, z + high - .06, d), f.p(u + .06, z + high - .06, d)], 'Glass', (.50, .62, .60), np.array([(.02, .03), (.10, .03), (.10, .22), (.02, .22)]), f.out*s)
        run(f, u + .045, v - .045, z + .08, .03, -.018, .018, (.3, .36, .35)); run(f, u + .045, v - .045, z + high - .06, .03, -.018, .018, (.3, .36, .35))
        for w in (u + .06, v - .06): post(f, w, z + .08, z + high - .06, .02, -.022, .022, (.3, .36, .35))
    for u in U: post(f, u, z - .1, z + high, .05, -.03, .03, (.34, .35, .35))
    run(f, a, b, z + high, .05, -.035, .035, (.42, .43, .43)); poly([f.p(a, z - .02, .0), f.p(b, z - .02, .0), f.p(b, z + .02, 0), f.p(a, z + .02, 0)], 'Dark', BLACK, look=f.out)


def shrub(c, r, mat='Leaf'):
    """A small round bush: a ball with soft dents."""
    c = np.array(c, float); n, m = 18, 11; A, B = np.meshgrid(np.linspace(0, 2*np.pi, n + 1), np.linspace(-.5*np.pi, .5*np.pi, m)); h = dice.uniform(0, 6.3, 4); D = np.stack([np.cos(A)*np.cos(B), np.sin(A)*np.cos(B), np.sin(B)], -1)
    R = r*(1 + .07*np.sin(3*A + h[0])*np.cos(B) + .06*np.sin(5*A + h[1])*np.cos(B)*np.sin(4*B + h[2]) + .04*np.sin(7*B + h[3])*np.cos(B)); P = c + D*R[..., None]*[1, 1, .9]; f = [k for j in range(m - 1) for i in range(n) for o in [j*(n + 1) + i] for k in ((o, o + 1, o + n + 2), (o, o + n + 2, o + n + 1))]
    f = [k for k in f if len({tuple(np.round(P.reshape(-1, 3)[i], 4)) for i in k}) == 3]; lay(mat, P.reshape(-1, 3), D.reshape(-1, 3), f, np.stack([A*r/1.2, B*r/1.2], -1).reshape(-1, 2), np.repeat(dice.uniform(.75, 1.1, (m*(n + 1), 1)), 3, 1))
    if c[2] > 1: cl.beam(c - [0, 0, r*.8 + .55], c - [0, 0, r*.5], .10, .10, (.12, .085, .06), 'Frame', up=(0, 1, 0))


def sides():
    """The long side walls: glass on the right, stone with pockets on the left; behind them the grey boxes that hang over the street floor."""
    f = Face((S.RIGHT, S.IY), (S.RIGHT, S.BACK)); Y = f.y; a = Y(-38.7); b = Y(7.); c = Y(54.5)
    stone(Face((S.RIGHT, S.IY), (S.RIGHT, -38.7)), LOW, KTOP(), tone=WARM, groove=GROOVE); U = marks(a, b, 1.92); glass(f, U, [LOW, .2, 3.0, 6.3, 9.55, 12.8, 16.1, 19.3, 22.4], lambda i, j: int(dice.integers(16, 20)) if j == 0 else PALE(i, j), .0, top=(float(S.parapet(-38.7)), float(S.parapet(7.))), bar=.045, color=BAR*2.6)
    glass(f, marks(b + .05, c, 1.92), [LOW, .2, 3., 6., 9.1], lambda i, j: int(dice.integers(16, 20)) if j == 0 else PALE(i, j) if i < 14 or j > 2 else int(dice.integers(16, 20)), .0, bar=.045, color=BAR*2.6); w = Face((S.RIGHT - 1.4, 54.5), (S.RIGHT - 1.4, S.BACK)); glass(w, marks(0, w.long, 2.), [LOW, .2, 3.2, 9.1], lambda i, j: int(dice.integers(16, 20)), 0.); poly([(S.RIGHT, 54.5, LOW), (S.RIGHT - 1.5, 54.5, LOW), (S.RIGHT - 1.5, 54.5, 9.1), (S.RIGHT, 54.5, 9.1)], 'Dark', BLACK, look=(0, 1, 0)); slab([(S.RIGHT - 1.35, S.BACK - .5), (S.RIGHT - .01, S.BACK - .5), (S.RIGHT - .01, S.BACK - .03), (S.RIGHT - 1.35, S.BACK - .03)], LOW, 9.1, STONE*.9, 'Stone')
    ribs([(60., 7.), (S.RIGHT + .30, 7.), (S.RIGHT + .30, S.BACK + .06), (60., S.BACK + .06)], 8.8, 23.2); oriel(Face((S.RIGHT + .30, 43.5), (S.RIGHT + .30, S.BACK - .6)))
    f = Face((S.LEFT, 23.7), (S.LEFT, S.JY)); e = f.y(-8.); P = [(f.y(y), z) for z, off, n in ((1.75, 0., 5), (4.85, 1.5, 5), (7.95, 5.2, 5), (11.05, -.8, 4), (14.1, .9, 4), (17.1, -2.8, 4)) for y in (-31.1 + 7.65*np.arange(-1, n) - off + (0 if z > 1.8 else 0)) if -40.3 < y < -11. and not (y < -33.4 and z < 11)]
    top = (float(S.parapet(-8.)) + .0, 21.3); stone(Face((S.LEFT, -8.), (S.LEFT, S.JY + 1.5)), LOW, top, [(u - e, z) for u, z in P if .4 < u - e < 31.], [(26.4, 33.0, -.2, 10.35)], side=-1)
    glass(Face((S.LEFT, -8.), (S.LEFT, S.JY + 1.5)), marks(26.4, 33.0, 1.32), [-.2, 3.4, 6.9, 10.35], lambda i, j: 20 + int(dice.integers(0, 4)), -.35, shade=(.72, .86, 1.)); g = Face((S.LEFT, 23.7), (S.LEFT, -8.)); stone(g, LOW, 8.4, [(4., 1.75), (11.6, 4.85), (15.4, 1.75), (23., 4.85)], side=-1)
    ribs([(-66., -8.), (-66., 31.27), (-95.9, 23.68), (-95.9, -8.)], 8.2, 23.2); stone(Face((S.LEFT, S.JY + 1.5), (S.LEFT, S.JY)), LOW, S.NTOP - .2, tone=WARM, groove=GROOVE)
    k = Face((S.RIGHT, -38.7), (S.RIGHT, 7.)); coping(k, 0, k.long, float(S.parapet(-38.7)), float(S.parapet(7.))); k = Face((S.LEFT, -8.), (S.LEFT, S.JY + 1.5)); cl.beam(k.p(0, top[0] + .03, -.31), k.p(k.long, top[1] + .03, -.31), .74, .12, BAR*2.2, 'Frame')


def KTOP(): return S.KTOP


def ribs(line, z0, z1):
    """A box clad with upright ribbed sheets; its underside hangs free over the street floor."""
    n = len(line); s = 1 if sum(line[i - 1][0]*line[i][1] - line[i][0]*line[i - 1][1] for i in range(n)) > 0 else -1; L = line if s > 0 else line[::-1]
    for i in range(n):
        f = Face(L[i], L[(i + 1) % n]); U = marks(0, f.long, 6.)
        for a, b in zip(U[:-1], U[1:]):
            for c, d in ((z0, (z0 + z1)/2), ((z0 + z1)/2, z1)): q = np.array([(a, c), (b, c), (b, d), (a, d)]); poly([f.p(*p) for p in q], 'Rib', GREY, q/[2.4, 2.4], f.out)
        for z, h in ((z0 + .1, .3), (z1 - .05, .22)): run(f, -.05, f.long + .05, z, h + .006*(i % 2), -.06, .06, (.24, .26, .275))
    c = np.mean(L, 0); I = [tuple(np.array(p) + (c - p)/np.hypot(*(c - p))*.06) for p in L]; slab(I, z0 - .02, z0 + .06, (.13, .14, .15), 'Frame'); slab(I, z1 - .5, z1 - .1, (.42, .42, .41), 'Pave')


def oriel(f):
    """The long window that stands out of the grey box. The posters in it are left out."""
    a, b, c, d = 0., f.long, 11.2, 17.4; out = .95; g = Face(f.p(a, 0, out)[:2], f.p(b, 0, out)[:2]); glass(g, marks(.35, b - .35, 3.3), [c + .35, d - .35], lambda i, j: int(dice.integers(16, 20)), -.12); T = np.array([.33, .35, .37])
    for z0, z1 in ((c, c + .35), (d - .35, d)): cl.boxes([f.p(b/2, (z0 + z1)/2, out/2 - .05)], [(out + .1, b, z1 - z0)], T, 'Frame', .01)
    for u in (.175, b - .175): cl.boxes([f.p(u, (c + d)/2, out/2 - .05)], [(out + .1, .35, d - c - .7)], T, 'Frame', .01)


def back():
    """No photograph shows the back: rendered street floor with gates, ribbed sheets above."""
    P = [(S.RIGHT, S.BACK)] + S.OUTLINE[1:]
    for k, (a, b) in enumerate(zip(P[:-1], P[1:])):
        f = Face(a, b); L = f.long; gates = [(u, u + 4.4, -.9, 3.6) for u in np.arange(8., L - 8., 14.)]; stone(f, LOW, 8.8, holes=gates, tone=np.array([.92, .98, 1.02]))
        for q in gates:
            for j, z in enumerate(np.arange(q[2], q[3] - .01, .5)): poly([f.p(q[0], z, -.42), f.p(q[1], z, -.42), f.p(q[1], z + .5, -.40), f.p(q[0], z + .5, -.40)], 'Frame', (.25, .26, .265), look=f.out)
            poly([f.p(q[0], q[2], -.5), f.p(q[1], q[2], -.5), f.p(q[1], q[3], -.5), f.p(q[0], q[3], -.5)], 'Dark', BLACK, look=f.out)
        run(f, 0, L, 8.85, .3, -.3, .10, (.24, .26, .275)); top = 19.9
        if k == 0: q = (f.x(60.3), L)
        else: q = (0., L if k < 2 else f.x(-66.3))
        for u, v in zip(marks(*q, 6.)[:-1], marks(*q, 6.)[1:]): w = np.array([(u, 8.8), (v, 8.8), (v, top), (u, top)]); poly([f.p(*p) for p in w], 'Rib', GREY, w/2.4, f.out)
        coping(f, *q, top)


def build(): front(); glassbox(); tall(); terrace(); sides(); back()
