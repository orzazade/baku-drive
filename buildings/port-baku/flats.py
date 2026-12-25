"""The three houses of flats on the mall. Each climbs away from the avenue in six steps of two floors with a terrace on each; the two floors behind a terrace are all glass, the rest wears light
travertine with balconies of three kinds. The last step carries a tower: six more floors of stone, two of glass, a glass house on the roof under a folded roof like a gull's wings."""
import numpy as np
import shape as S
from base import *
from shape import ab, DECK, FLOOR, STEP, BACK

SLABT, PALE, PANEL, DECKING = (.545, .465, .375), (.62, .565, .48), (.605, .53, .435), (.215, .145, .095)
DEEP = 1.9                                   # how far the rooms lie behind the outer face where there are balconies


def z_(k): return DECK + FLOOR*k
def steps(w): return [w['b'] + STEP*k for k in range(7)]          # where each block begins; the last is the tower


def clad(w, u0, u1, z0, z1, d0=-DEEP - .1, d1=0., tone=BEIGE, gap=.0, even=.025):
    """Stone in lying courses that run on from piece to piece."""
    u0, u1, z0, z1 = [x.ravel() for x in np.broadcast_arrays(*[np.atleast_1d(np.asarray(x, float)) for x in (u0, u1, z0, z1)])]; boxes(w, u0, u1, z0, z1, d0, d1, 'Clad', tone, even, 2.4, gap, own=False, back=True)


def windows(w, u0, u1, k0, k1, cols, wide=.95, sill=.55, head=2.75, tone=BEIGE, shift=0.):
    """A stone wall over the floors k0 to k1 with columns of upright windows; `shift`: every second floor stands a little to the side."""
    marks = [u0] + [x for c in cols for x in (c - wide/2 - shift, c + wide/2 + shift)] + [u1]; Z = np.unique(np.append(np.arange(k0, k1, 4), k1))
    for a, b in zip(marks[::2], marks[1::2]): clad(w, a, b, z_(Z[:-1]), z_(Z[1:]), tone=tone)
    r = cw.rng
    for c in cols:
        a, b = c - wide/2 - shift, c + wide/2 + shift; k = np.arange(k0, k1); off = np.where(k % 2, shift, -shift); z = z_(k); x0, x1 = c + off - wide/2, c + off + wide/2; clad(w, a, b, np.append(z, z_(k1 - 1) + head), np.append(z + sill, z_(k1)), tone=tone) if shift else (clad(w, a, b, np.append(z_(k0), z + head), np.append(z + sill, z_(k1)), tone=tone))
        if shift: clad(w, a, b, z[:-1] + head, z[1:] + .001, tone=tone); clad(w, a, x0, z + sill, z + head, tone=tone); clad(w, x1, b, z + sill, z + head, tone=tone)
        boxes(w, x0, x1, z + sill - .001, z + sill + .06, -.30, .03, 'Plate', PALE); f = flat(w, .26)
        for i in range(len(k)): lt.panes(f, np.array([x0[i], x1[i]]), z[i] + sill, z[i] + head, tone=(.74, .80, .82), tilt=.002)
        sticks(w, np.append(x0 + .03, x1 - .03), .06, np.append(z, z) + sill, np.append(z, z) + head, -.34, -.22, 'Frame', LINE); bars(w, x0, x1, z + head - .06, z + head + .01, -.335, -.225, 'Frame', LINE); half = r.random(len(k)) < .5; bars(w, x0[half], x1[half], z[half] + sill + 1.1, z[half] + sill + 1.15, -.335, -.225, 'Frame', LINE)


def rooms(w, u0, u1, k0, k1, back=DEEP, wide=1.25, tone=(.70, .76, .77), piers=(), trim=(0, 0)):
    """The glass doors behind balconies: a row for each floor, now and then a stone pier."""
    u0, u1 = u0 + trim[0]*(DEEP - .06), u1 - trim[1]*(DEEP - .06); A = w.cut(u0, u1, wide); f = flat(w, back - .06); z = z_(np.arange(k0, k1)); lt.panes(f, A, z, z + 2.73, tone=tone, tilt=.0018, even=.09); a, h = [x.ravel() for x in np.meshgrid(A[1:-1], z)]; sticks(w, a, .07, h - .03, h + 2.76, -back - .02, -back + .12, 'Frame', LINE); clad(w, u0, u1, z + 2.70, z + FLOOR + .06, -back - .05, -back + .16, tone=np.array(BEIGE)*.95)
    for c in piers: clad(w, c - .45, c + .45, z + .02, z + 2.72, -back - .05, -back + .14)


def stuff(w, u0, u1, z, d0, d1):
    """What people leave on a balcony: a box of plants, a table, a cooler on the wall."""
    r = cw.rng
    for h in z:
        x = r.random(); u = r.uniform(u0 + .5, u1 - 1.4)
        if x < .16: boxes(w, u, u + .9, h, h + .38, d0, d0 + .32, 'Plate', (.34, .24, .19)); P = w.at(np.array([u + .25, u + .65]), h + .32, (d0 + d0 + .32)/2); [lump(*p, .24, .55, np.array((.06, .10, .04))*r.uniform(.8, 1.4), 6, 4) for p in P]
        elif x < .26: boxes(w, u, u + .8, h + .68, h + .74, d0, d0 + .7, 'Plate', (.55, .52, .47)); boxes(w, u + .36, u + .44, h, h + .68, d0 + .31, d0 + .39, 'Frame', (.2, .2, .2))
        elif x < .33: boxes(w, u, u + .85, h + 1.9, h + 2.5, -DEEP + .16, -DEEP + .46, 'Plate', (.66, .66, .64), back=True)


def solid(w, u0, u1, k0, k1, piers=(), out=.55):
    """Balconies with a high closed parapet of stone."""
    rooms(w, u0, u1, k0, k1, piers=piers); z = z_(np.arange(k0, k1)); clad(w, u0, u1, z - .34, z + .03, -DEEP - .05, out - .16, tone=SLABT); clad(w, u0, u1, z - .36, z + 1.02, out - .16, out, tone=SLABT); [clad(w, x, y, z + .02, z + 1.00, -DEEP + .2, out - .16, tone=SLABT) for x, y in ((u0 + .006, u0 + .16), (u1 - .16, u1 - .006))]; clad(w, u0 - .001, u1 + .001, z + 1.02, z + 1.08, out - .20, out + .03, tone=PALE); stuff(w, u0, u1, z + .02, -.6, .3)


def open_(w, u0, u1, k0, k1, piers=(), out=.35, trim=(0, 0), dz=0.):
    """Balconies with glass before them and a light stone edge."""
    rooms(w, u0, u1, k0, k1, piers=piers, trim=trim); z = z_(np.arange(k0, k1)) + dz; clad(w, u0, u1, z - .40, z + .04, -DEEP - .05, out, tone=PALE); rail(w, u0 + .02, u1 - .02, z + .04, out - .07); stuff(w, u0, u1, z + .04, -.9, 0.)


def glassy(w, u0, u1, k0, k1, back=.12, wide=1.35, tone=(.80, .90, .93)):
    """Two or more floors that are all glass, with a grid of fine lines."""
    for k in range(k0, k1): z = z_(k); glass(w, u0, u1, [z + .0, z + .55, z + 2.55, z + FLOOR], back, wide, ['strip', 'room', 'strip'], tone, (.13, .145, .16), .055, .05, .05, sheet=.16, rail=[z + (.012 if k == k0 else 0.), z + .55, z + 2.55])
    boxes(w, u0, u1, z_(k1) - .13, z_(k1) + .05, -1.2, back*0 + .02, 'Plate', GREY); boxes(w, u0, u1, z_(k0) - .12, z_(k0) + .035, -1.2, .012, 'Plate', GREY)


def upright(w, u, z0, z1, wide=.46, d0=-.5, d1=.62): boxes(w, u - wide/2, u + wide/2, z0, z1, d0, d1, 'Plate', GREY)


def pergola(w, u0, u1, z, out=1.5, back=-.3):
    """Grey beams on top of the glass floors: two long ones, short ones across with gaps between."""
    boxes(w, u0, u1, z, z + .42, out - .38, out, 'Plate', GREY); boxes(w, u0, u1, z, z + .42, back - .2, back + .1, 'Plate', GREY); x = np.arange(u0 + .2, u1 - .1, .95); boxes(w, x, x + .18, z + .04, z + .36, back + .1, out - .38, 'Plate', GREY)


def side(w, pos, t0, floors, tower, west):
    """A long side. pos(t): where on the line a spot lies t metres behind the front of the house. The floors that end at a step go on behind it as stone and balconies."""
    def seg(f, a, b, *k, **g): p, q = sorted((pos(a), pos(b))); f(w, p, q, *k, **g)
    # bays: from, to, what; the same order in every second step
    L = t0[-1]; bays = [(0., 5.4, 'front')]
    for i in range(3): s = 36.*i + 5.4; bays += [(s, s + 6.4, 'win2'), (s + 6.4, s + 19.2, 'solid'), (s + 19.2, s + 26.4, 'open'), (s + 26.4, s + 30.6, 'win1'), (s + 30.6, s + 36., 'open')]
    s = 113.4; bays = [b for b in bays if b[1] < s + .1]; m = L - 19.; n = max(1, round((m - s)/24.))          # the tower: walls with four rows of windows, at the north end balconies on both sides of a grey upright
    for i in range(n): a, e = s + (m - s)*i/n, s + (m - s)*(i + 1)/n; bays += [(a, e - 7. if i < n - 1 else e, 'win4')] + ([(e - 7., e, 'open')] if i < n - 1 else [])
    bays += [(m, L - 11.6, 'solid'), (L - 11.6, L - .013, 'solid')]; upright(w, pos(L - 11.6), DECK, z_(floors[6]) + .3, .46, -.5, .80)
    for a, b, kind in bays:
        i = int(np.searchsorted(t0[:7], a + .01, side='right') - 1); j = int(np.searchsorted(t0[:7], b - .01, side='right') - 1); cuts = [a] + [t0[x] for x in range(i + 1, j + 1)] + [b]
        for c, d, q in zip(cuts[:-1], cuts[1:], range(i, j + 1)):
            if d - c < .3: continue
            hi = floors[q] - 2 if 0 < q < 6 else floors[q] if q == 6 else floors[0] - 2; p, e = pos(c), pos(d); lo, up = min(p, e), max(p, e); wide = up - lo
            if q > 0 and abs(c - t0[q]) < .01: clad(w, *sorted((pos(c + .02), pos(c + .24))), DECK, z_(hi) + .01, -DEEP - .08, -.015)
            if kind in ('win1', 'win2', 'win4', 'corner') or wide < 2.2:
                m = {'win1': 1, 'win2': 1, 'win4': 4, 'corner': 2}.get(kind, 0); m = min(m, int(wide/1.7)); x = lo + wide*(np.arange(m) + .5)/m if m else np.zeros(0)
                if kind == 'win2' and m: x = np.array([lo + wide*.5])
                windows(w, lo, up, 0, hi, list(x), .85 if kind == 'win4' else 1.05, .45, 2.75, shift=.0 if kind != 'win4' else .32)
            elif kind == 'solid': solid(w, lo, up, 0, hi, piers=[lo + wide*f for f in ((.33, .70) if wide > 9 else (.5,) if wide > 5 else ())])
            else: open_(w, lo, up, 0, hi, piers=[lo + wide*.5] if wide > 6 else [], trim=(kind == 'front' and not west, kind == 'front' and west))
    # the two floors of glass over each terrace, by turns under grey beams or under a stone cap, and the grey uprights
    for q in range(1, 6):
        lo, up = sorted((pos(t0[q]), pos(t0[q + 1]))); k = floors[q]; glassy(w, lo, up, k - 2, k); z = z_(k)
        if q % 2: pergola(w, lo, up, z - .108, 1.15, -.35); e = pos(t0[q + 1] - .4); upright(w, e, DECK, z + .345, .46, -.5, 1.17)
        else: clad(w, lo, up, z - .16, z + .62, -.9, .22, tone=PALE); e = pos(t0[q + 1] - .4); upright(w, e, DECK, z + .1, .4, -.5, .72)
    lo, up = sorted((pos(0.), pos(t0[1]))); k = floors[0]; c, d = sorted((pos(5.4), pos(t0[1]))); open_(w, c, d, k - 2, k); lo, up = sorted((pos(0.), pos(5.4))); open_(w, lo, up, k - 2, k, trim=(not west, west)); upright(w, pos(5.4), DECK, z_(k - 2) + .1, .42, -.5, .80); x, y = sorted((pos(-.6), pos(5.4))); boxes(w, x, y, z_(k - 2) - .45, z_(k - 2) + .112, .36, .79, 'Plate', GREY); clad(w, lo, up, z_(k) - .3, z_(k) + .75, -.35, .25, tone=PALE)


def south(w, a0, a1, floors, tower=False):
    """The narrow front of the lowest block, or of the tower: balconies that go round the corner, a flat stone panel with windows between them."""
    L = a1 - a0; k0, k1 = floors; p0, p1 = (.30*L, .63*L) if not tower else (.24*L, .62*L); top = k1 - (0 if tower else 2); windows(w, p0, p1, k0, top, [p0 + (p1 - p0)*.22, p0 + (p1 - p0)*.66], 1.15, .75, 2.3, tone=PANEL)
    for a, b in ((0., p0), (p1, L)): open_(w, a, b, k0, top, piers=[(a + b)/2], trim=(a == 0., b == L), dz=.007)
    if not tower: open_(w, 0., L, top, k1, piers=[L*.33, L*.66], trim=(1, 1), dz=.007); clad(w, -.25, L + .25, z_(k1) - .292, z_(k1) + .758, -.35, .25, tone=PALE); z = z_(top); boxes(w, L*.0, L + .62, z - .45, z + .10, .34, .785, 'Plate', GREY)


def terrace(a0, a1, b0, b1, z, kind):
    """A roof between two steps: brown boards, a light edge, some have a garden."""
    P = lambda x0, x1, y0, y1: np.array([ab(x0, y0), ab(x1, y0), ab(x1, y1), ab(x0, y1)]); r = cw.rng; body(P(a0 + .245, a1 - .245, b0 + .245, b1 + .2), z - .318, z + .10, 'Roof', np.array(DECKING)*r.uniform(.85, 1.2) if kind != 'lawn' else (.07, .10, .035), floor=True)
    w = Way([ab(a0 + .1, b1), ab(a0 + .1, b0 + .1), ab(a1 - .1, b0 + .1), ab(a1 - .1, b1)]); rail(w, .0, w.long, z + .72, -.2, .55, 1.8, down=.68)
    if kind == 'lawn': body(P(a0 + 7, a1 - 6, b0 + 4., b0 + 11), z, z + .16, 'Roof', (.36, .27, .19)); [tree(*ab(x, y), z + .1, r.uniform(2.6, 3.8), 1.1, pot=True) for x, y in ((a0 + 3, b0 + 2.6), (a1 - 3, b0 + 2.6), (a0 + 3, b1 - 4), (a1 - 3.4, b1 - 4.4))]
    n = {'lawn': 5, 'boards': 2, 'plain': 0}[kind]
    for _ in range(n):                         # sofas, tables, sun shades
        x, y = r.uniform(a0 + 3, a1 - 5), r.uniform(b0 + 2.5, b1 - 4.5); q = P(x, x + r.uniform(1.6, 2.6), y, y + .9); body(q, z + .05, z + .55, 'Plate', (.70, .68, .64)); body(P(x + .1, x + 1.4, y + 1.6, y + 2.4), z + .05, z + .42, 'Plate', (.30, .22, .16))
        if r.random() < .5: m = ab(x + .7, y + 2.); tube([(*m, z + .05), (*m, z + 2.5)], .035, 'Frame', (.5, .5, .5), 6); tube([(*m, z + 2.2), (*m, z + 2.65)], [1.55, .06], 'Plate', (.78, .75, .68), 10)


def crown(a0, a1, b0, b1, k):
    """The top of a tower: two floors of glass with a terrace round them, a glass house, the folded roof."""
    z0 = z_(k); P = lambda x0, x1, y0, y1: np.array([ab(x0, y0), ab(x1, y0), ab(x1, y1), ab(x0, y1)]); ring = lambda d: Way(np.vstack([ab((a0 + a1)/2, b0 + d)[None], P(a0 + d, a1 - d, b0 + d, b1 - d)[[1, 2, 3, 0]], ab((a0 + a1)/2, b0 + d)[None]]))
    body(P(a0 - .06, a1 + .06, b0 - .06, b1 + .06), z0 - .35, z0 + .35, 'Clad', PALE, floor=True); body(P(a0 + 1.5, a1 - 1.5, b0 + 1.5, b1 - 1.5), z0 + .3, z0 + 8., 'Dark', (.02,)*3); w = ring(1.25); W = w.long
    glass(w, 0, W, [z0 + .35, z0 + 1.0, z0 + 3.3, z0 + 3.9], 0., 1.45, ['strip', 'room', 'strip'], (.72, .82, .86), (.13, .145, .16), .06, .05, .05); glass(w, 0, W, [z0 + 4.3, z0 + 5.0, z0 + 7.3, z0 + 7.9], 0., 1.45, ['strip', 'room', 'strip'], (.72, .82, .86), (.13, .145, .16), .06, .05, .05); o = ring(-.1); band(o, 0, o.long, z0 + 3.85, z0 + 4.32, -1.6, .10, 'Plate', GREY, 6., .02, .0)
    body(P(a0 - .9, a1 + .9, b0 - .9, b1 + .9), z0 + 7.9, z0 + 8.35, 'Plate', (.40, .41, .42), 'Roof', DECKING, True); o = ring(-.9); rail(o, 0, o.long, z0 + 8.35, -.12); x = np.concatenate([np.arange(.6, o.long, 3.2)]); boxes(o, x, x + .22, z0 + 4.3, z0 + 7.95, -.42, -.1, 'Plate', GREY, back=True)
    c0, c1, d0, d1 = a0 + 3., a1 - 3., b0 + 4., b1 - 2.5; zt = z0 + 8.35; mid = (c0 + c1)/2; fold = lambda a: zt + 3.7 + 2.7*(np.abs(np.asarray(a) - mid)/((c1 - c0)/2 + 2.6))**1.25; body(P(c0 + .3, c1 - .3, d0 + .3, d1 - .3), zt - .1, zt + 3.6, 'Dark', (.02,)*3)
    for p, q in (((c0, d0), (c1, d0)), ((c1, d0), (c1, d1)), ((c1, d1), (c0, d1)), ((c0, d1), (c0, d0))):
        v = Way([ab(*p), ab(*q)]); n = max(2, round(v.long/1.6)); A = np.linspace(0, v.long, n + 1); aa = p[0] + (q[0] - p[0])*A/v.long; h = fold(aa) - .12; m = np.minimum(h[:-1], h[1:]); f = flat(v, 0.); lt.panes(f, A, zt + .05, zt + 3.5, tone=(.70, .80, .84), tilt=.0014); boxes(v, np.maximum(A - .05, .02), np.minimum(A + .05, v.long - .02), zt, np.maximum(h, zt + 3.4), -.10, .07, 'Frame', (.15, .16, .17)); boxes(v, 0, v.long, zt + 3.42, zt + 3.56, -.1, .06, 'Frame', (.15, .16, .17))
        Q = np.stack([np.concatenate([v.at(A, zt + 3.5, -.02)]), v.at(A, 0*A + h + .1, -.02)]); lt.sheet(Q - np.append(v.seg[0], 0)*.013, np.append(v.seg[0], 0), 'Frame', (.10, .115, .125))
    e0, e1, g0, g1 = c0 - 2.6, c1 + 2.6, d0 - 3.4, d1 + 2.4; X = np.concatenate([np.linspace(e0, mid, 9), np.linspace(mid, e1, 9)[1:]]); up = np.column_stack([ab(X, g0), fold(X) + .22]), np.column_stack([ab(X, g1), fold(X) + .22]); dn = [np.column_stack([ab(X, g), fold(X) - .06 - .12*np.sin(np.pi*(X - e0)/(e1 - e0))]) for g in (g0, g1)]
    lt.sheet(np.stack(up), UP, 'Plate', (.66, .67, .68)); lt.sheet(np.stack(dn), -UP, 'Plate', (.115, .105, .10)); n = np.append(S.N, 0); lt.sheet(np.stack([dn[0], up[0]]), -n, 'Plate', (.42, .43, .44)); lt.sheet(np.stack([dn[1], up[1]]), n, 'Plate', (.42, .43, .44)); u = np.append(S.U, 0); [lt.sheet(np.array([[dn[0][i], dn[1][i]], [up[0][i], up[1][i]]]), s*u, 'Plate', (.42, .43, .44)) for i, s in ((0, -1), (-1, 1))]
    h = float(fold(mid)); m = (g0 + g1)/2; body(P(mid - 3.4, mid + 3.4, m - 3., m + 5.), h + .1, h + 1.55, 'Plate', (.52, .53, .54), 'Roof', (.10, .10, .105)); [body(P(mid - 2.4 + 1.7*i, mid - 1.2 + 1.7*i, m - 1.8, m - .4), h + 1.5, h + 2.2, 'Frame', (.32, .33, .33)) for i in range(3)]


def house(w):
    a0, a1 = w['a']; b = steps(w); n = [w['first'] + 2*k for k in range(6)] + [w['first'] + 18]; P = lambda x0, x1, y0, y1: np.array([ab(x0, y0), ab(x1, y0), ab(x1, y1), ab(x0, y1)]); D = DEEP + .05
    for k in range(7):                          # the dark core with the stone behind the balconies
        z0 = DECK - .3 if k == 0 else z_(n[k - 1]) - .4; body(P(a0 + D, a1 - D, b[k] + (D if k in (0,) else .32), BACK - D), z0, z_(n[k]) - .02, 'Dark', (.022, .022, .022))
    b7 = b[6]; body(P(a0 + D + .01, a1 - D - .01, b7 + D, BACK - D - .01), z_(n[5] + 2), z_(n[6]), 'Dark', (.022,)*3)
    E, W = Way([ab(a1, b[0]), ab(a1, BACK)]), Way([ab(a0, BACK), ab(a0, b[0])]); T = E.long; t0 = [x - b[0] for x in b] + [T]; side(E, lambda t: t, t0, n, None, False); side(W, lambda t: T - t, t0, n, None, True)
    s = Way([ab(a0, b[0]), ab(a1, b[0])]); south(s, a0, a1, (0, n[0])); kinds = {'east': ['lawn', 'lawn', 'boards', 'plain', 'plain', 'plain'], 'middle': ['plain']*4 + ['boards', 'plain'], 'west': ['plain', 'lawn', 'plain', 'plain', 'boards', 'plain']}[w['name']]
    for k in range(6):                          # terraces, and the two glass floors that look on them
        z = z_(n[k]); terrace(a0, a1, b[k], b[k + 1], z, kinds[k]); f = Way([ab(a0 + .17, b[k + 1]), ab(a1 - .17, b[k + 1])]); e = f.long; glass(f, 0, e, [z, z + .5, z + 2.6, z + FLOOR, z + FLOOR + .5, z + FLOOR + 2.6, z + 2*FLOOR - .15], 0., 1.75, ['bare', 'room', 'strip', 'strip', 'room', 'strip'], (.72, .84, .88), (.13, .145, .16), .07, .06, .05); boxes(f, 0, e, z + 2*FLOOR - .19, z + 2*FLOOR + .03, -1.2, .09, 'Plate', GREY)
        if k < 5:
            g = Way([ab(a0 - .2, b[k + 1]), ab(a1 + .2, b[k + 1])]); zz = z_(n[k + 1])
            if (k + 1) % 2: pergola(g, 0, g.long, zz - .10, 1.3, -.3)
            else: clad(g, 0, g.long, zz - .152, zz + .628, -.35, .35, tone=PALE)
    t = Way([ab(a0, b7), ab(a1, b7)]); south(t, a0, a1, (n[5] + 2, n[6]), True); body(P(a0 - .012, a1 + .012, b7 - .3, b7 + D + .3), z_(n[5] + 2) - .42, z_(n[5] + 2) - .02, 'Clad', PALE, None, None, True)
    q = Way([ab(a1, BACK), ab(a0, BACK)]); l = q.long; c = [l*f for f in ((.10, .20, .33, .43, .57, .67, .80, .90))]; windows(q, 0, l, 0, n[6], c, .85, .75, 2.35, tone=np.array(BEIGE)*.97); crown(a0, a1, b7, BACK, n[6])


def low_houses():
    """The low house that closes the garden between two wings in the north."""
    for (a, b) in ((-57.8, -34.4), (-116.5, -89.5)):
        q = np.array([ab(a + .02, 133.), ab(b - .02, 133.), ab(b - .02, BACK - .6), ab(a + .02, BACK - .6)]); body(q, DECK - .3, DECK + 4.6, 'Plate', (.62, .60, .56), 'Roof', (.36, .35, .33)); w = Way([q[0], q[1]]); L = w.long; c = np.linspace(2.4, L - 2.4, 5); boxes(w, c - 1.25, c + 1.25, DECK, DECK + 3.1, -.1, .06, 'Frame', LINE); f = flat(w, -.08); [lt.panes(f, np.array([x - 1.2, x, x + 1.2]), DECK + .12, DECK + 3., tone=(.6, .68, .7)) for x in c]; boxes(w, 0, L, DECK + 3.6, DECK + 3.95, -.1, 1.8, 'Plate', WHITE)


def build():
    for w in S.WINGS: house(w)
    low_houses()


def hull():
    out = []
    for w in S.WINGS:
        a0, a1 = w['a']; b = steps(w); n = [w['first'] + 2*k for k in range(6)] + [w['first'] + 18]
        for k in range(7): out.append((np.array([ab(a0, b[k]), ab(a1, b[k]), ab(a1, BACK), ab(a0, BACK)]), DECK - .5 if k == 0 else z_(n[k - 1]) - .5, z_(n[k]) if k < 6 else z_(n[k]) + 8.3))
        out.append((np.array([ab(a0 + 3, b[6] + 4), ab(a1 - 3, b[6] + 4), ab(a1 - 3, BACK - 2.5), ab(a0 + 3, BACK - 2.5)]), z_(n[6]) + 8., z_(n[6]) + 14.))
    return out
