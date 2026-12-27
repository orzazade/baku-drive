"""The low shops between the two towers and the beige office house behind them. In the west a round corner under a thick stone canopy with thin columns before high green glass; along the avenue a
row of shops in white frames; behind them roof terraces, two curved metal roofs and a hall with a green roof."""
import numpy as np
import shape as S
from base import *

FASCIA, GREENG, METAL_, LAWN = (.60, .52, .42), (.42, .62, .50), (.44, .52, .60), (.060, .115, .035)
TIP = Way([(29.7, 121.5), (28.6, 104.), (30.2, 88.), (31.6, 74.), (33.6, 63.), (38.8, 54.6), (46., 51.), (53., 52.), (59.5, 56.6), (66.5, 63.7)], smooth=True)
AVE = Way([(66.5, 63.7), (163.8, 128.8)]); END = Way([(163.8, 128.8), (163.3, 130.9), (158.3, 151.5), (144.1, 209.8)]); SIDE = Way([(12.8, 193.6), (16.7, 178.2), (31.0, 118.)])
TOPZ, LOWZ, ROWZ = 12.0, 9.0, 7.4


def tip():
    w = TIP; L = w.long; g0 = 47.
    n = 90; u = np.linspace(0, L, n); P = w.at(u, 0.); N = np.stack([np.interp(u, w.s, w.corner[:, k]) for k in (0, 1)], 1); N = np.column_stack([N, 0*u]); N = unit(N)
    lt.band(P, N, np.tile(UP, (n, 1)), [(-6.6, 9.7), (0., 9.7), (.02, 12.3), (-2.3, 12.34), (-2.4, 11.9), (-6.6, 11.9)], 1.55, .014, 'Plate', FASCIA, .035, size=3.); lt.band(P, N, np.tile(UP, (n, 1)), [(-6.5, 9.75), (-.04, 9.75), (-.03, 12.26), (-2.2, 12.28), (-2.3, 11.85), (-6.5, 11.85)], None, 0., 'Dark', (.05, .045, .04), caps=False)
    lamp(w, np.arange(4., L - 2., 2.9), 9.70, -2.9, .15); k = w.cut(0., L, 4.); body(np.vstack([w.at(k, 0., -.4)[:, :2], w.at(k[::-1], 0., -6.)[:, :2]]), S.FOOT, .05, 'Pave', (.44, .42, .39), size=3.2)
    glass(w, g0, 86., [.35, 3.7, 6.6, 9.75], 4.6, 2.75, ['room', 'bare', 'bare'], GREENG, (.075, .09, .085), .09, .10, .04, .0012, .25); boxes(w, g0, 86., S.FOOT, .36, -5.6, -4.46, 'Stone', (.16, .15, .14))
    for x in np.arange(g0 + .5, 88., 4.9): p = w.at(np.array([x]), 0., -1.7)[0]; column(p[0], p[1], S.FOOT, 9.75, .25, tone=(.70, .66, .59))
    from flats import clad
    clad(w, 86., L, [S.FOOT, 6.2], [6.2, 9.72], -5.6, -4.0, STONE); k = w.cut(0., g0, 6.8)          # to the side street: stone piers with shops between, over them light plates
    for a, b in zip(k[:-1], k[1:]):
        clad(w, a, a + 1.1, [S.FOOT, 5.], [5., 9.72], -5.6, -4.1, STONE); glass(w, a + 1.1, b, [.2, 3.6, 4.3], 4.8, 1.9, ['room', 'bare'], (1., .97, .90), BLACK, .07, .06, cell=lit(.8)); boxes(w, a + 1.1, b, S.FOOT, .2, -5.4, -4.6, 'Stone', (.10, .10, .10)); boxes(w, a + 1.1, b, 4.28, 9.72, -5.6, -4.3, 'Plate', (.50, .445, .37), .03); q = np.arange(a + 1.4, b - .3, .62); boxes(w, q, q + .16, 4.9, 9.2, -4.35, -4.05, 'Plate', (.36, .315, .26), back=True)
    t = np.linspace(8., L, 60); body(np.vstack([w.at(t, 0., -2.35)[:, :2], [(86., 90.), (66., 118.), (36., 118.)]]), 9.6, TOPZ - .02, 'Plate', FASCIA, 'Roof', LAWN)
    body(np.vstack([w.at(np.linspace(3., L - 1., 60), 0., -5.4)[:, :2], [(84., 88.), (66., 116.), (37., 117.)]]), S.FOOT, 9.68, 'Dark', (.02,)*3)
    q = np.array([(39.9, 89.5), (44.7, 90.6), (46.8, 80.4), (42., 79.4)]); body(q, TOPZ - .1, TOPZ + 1.5, 'Plate', WHITE, 'Plate', (.62, .62, .61)); m = q.mean(0); [tube([(*(m + (q[0] - q[3])*f), TOPZ + 1.45), (*(m + (q[0] - q[3])*f), TOPZ + 1.85)], .9, 'Frame', (.25, .26, .26), 16) for f in (-.3, 0., .3)]
    # the small glass roof over the way into tower 1
    a, b = 1.5, 15.; e = w.at(np.linspace(a, b, 8), 0.)[:, :2]; o = w.at(np.linspace(a, b, 8), 0., 5.2)[:, :2]; low = np.vstack([e, o[::-1]]); body(low[::-1], 6.05, 6.17, 'Glass', (.60, .74, .76), None, None, True); v = Way(np.vstack([e, o[::-1], e[:1]])[::-1])
    for x in np.linspace(a + .1, b - .1, 8): boxes(w, x - .05, x + .05, 5.78, 6.06, -.4, 5.25, 'Frame', (.45, .46, .47))
    boxes(w, a, b, 5.9, 6.24, 5.15, 5.32, 'Frame', (.45, .46, .47)); [column(*w.at(np.array([x]), 0., 4.8)[0][:2], S.FOOT, 5.9, .13, 'Frame', (.45, .46, .47), 12) for x in (a + .8, b - .8)]


def avenue():
    """The shops along the avenue: white frames round tall windows, a thin white canopy, over it a strip with low hedges, at the end a white gate."""
    w = AVE; L = w.long; r = np.random.default_rng(91); n = 11; X = np.linspace(.4, L - 1.2, n + 1)
    for i, (a, b) in enumerate(zip(X[:-1], X[1:])):
        deep = 1.5; clad_ = i % 4 == 2; boxes(w, a, a + .55, S.FOOT, 5.65, -2.4, -.9 if clad_ else -.55, 'Plate', WHITE); boxes(w, b - .55, b, S.FOOT, 5.65, -2.4, -.9 if clad_ else -.55, 'Plate', WHITE); boxes(w, a + .55, b - .55, 4.75, 5.65, -2.4, -.60 if clad_ else -.57, 'Plate', np.array(WHITE)*(.9 if clad_ else 1.))
        glass(w, a + .55, b - .55, [.2, 3.7, 4.75], 1.3, (b - a - 1.1)/4, ['room', 'bare'], (1., .98, .93), BLACK, .06, .05, .04, cell=lambda i_, j, c: np.where(j == 0, SHOP[(i_//2 + i) % 4], c*0 + HALL)); i % 4 != 2 and poster(w, a + 1.5 + .5*(i % 2), b - 2.6 + .6*(i % 3), 1.55 + .3*(i % 2), 4.35, -1.02, i + i//4, .16); boxes(w, a + .55, b - .55, S.FOOT, .2, -2.2, -1.12, 'Stone', (.12, .12, .12)); m = (a + b)/2; name(w, m, 4.98, ('KƏPƏNƏK', 'DURNA', 'SANDIQ', 'LALƏ', 'BADAM', 'MİRVARİ', 'TURAC', 'SUMAQ', 'İPƏK YOLU', 'SƏDƏF', 'NAR EVİ')[i], .40, -.86 if clad_ else -.52, (.12, .12, .125)); boxes(w, m + np.array([-.12, .06]), m + np.array([-.06, .12]), .9, 2.1, -1.24, -1.08, 'Frame', (.5, .5, .5))
    band(w, 0., L, 5.6, 6.1, -2.6, .95, 'Plate', (.68, .675, .66), 4.4, .02, .006); lamp(w, np.arange(1.5, L - 1, 2.2), 5.62, .3, .14); band(w, 0., L, 6.05, 7.55, -2.6, -.75, 'Plate', (.60, .595, .58), 4.4, .025, .008)
    k = np.array([0., L]); q = np.vstack([w.at(k, 0., -.8)[:, :2], w.at(k[::-1], 0., -15.5)[:, :2]]); body(q, 6., ROWZ, 'Plate', (.6, .59, .57), 'Roof', (.24, .245, .25)); k = k + [.03, -.03]; q = np.vstack([w.at(k, 0., -1.1)[:, :2], w.at(k[::-1], 0., -3.6)[:, :2]]); body(q, 7., 7.75, 'Plate', WHITE, 'Roof', (.05, .095, .035)); [lump(*p[:2], 7.6, .7, .8, np.array((.05, .09, .032))*r.uniform(.7, 1.4), 7, 4) for p in w.at(np.arange(1., L, 1.25), 0., -2.35)]
    a, b = L - 17., L - .1; boxes(w, [a, b - .8], [a + .8, b], S.FOOT, 8.6, -4., 1.6, 'Plate', WHITE, back=True); boxes(w, a - .012, b + .012, 7.9, 8.75, -4.01, 1.62, 'Plate', WHITE, back=True)          # the white gate


def back_houses():
    w = SIDE; L = w.long; from_ = np.vstack([SIDE.at(np.array([0., 15.9, L]), 0., 0.)[:, :2], [(46., 86.), (58.6, 77.4), (155.4, 142.2)], END.at(np.array([5., 23.3, END.long]), 0., 0.)[:, :2]]); r = np.random.default_rng(93); body(cw.inset(from_ if S.area(from_) > 0 else from_[::-1], .6), S.FOOT, LOWZ - .6, 'Plate', (.42, .40, .37), 'Roof', (.25, .25, .255))
    from flats import clad
    for v, a, b in ((SIDE, 0., L), (END, 2.2, END.long - .015)):
        X = np.linspace(a, b, max(2, round((b - a)/7.4)) + 1)
        for p, q in zip(X[:-1], X[1:]):
            clad(v, p, p + 1.6, S.FOOT, LOWZ, -1.6, 0., BEIGE); x = r.random(); clad(v, p + 1.6, q, 4.6, LOWZ, -1.6, 0., BEIGE)
            if x < .55: glass(v, p + 1.6, q, [.2, 3.6, 4.6], .5, 1.95, ['room', 'bare'], (.70, .70, .64), BLACK, .07, .06); boxes(v, p + 1.6, q, S.FOOT, .2, -1.3, -.3, 'Stone', (.10,)*3)
            else: clad(v, p + 1.6, q, S.FOOT, .07, -1.6, 0., BEIGE); z = np.arange(.05, 4.4, .3); boxes(v, p + 1.6, q, z, z + .29, -1., -.35, 'Frame', (.27, .28, .29))
        band(v, a, b, LOWZ, LOWZ + .35, -1.7, .12, 'Plate', FASCIA, 3.7, .02, .003, back=True)
    body(np.array([(14.4, 180.), (30.6, 184.), (42., 134.), (29.4, 130.)]), LOWZ - .7, LOWZ + .1, 'Plate', FASCIA, 'Roof', (.055, .10, .045))
    # two long curved metal roofs, one before the other
    curved(np.array([(90.8, 122.8), (106.9, 114.2), (130.7, 128.3), (129.2, 163.3), (101.9, 157.5)]), (.829, .559), 9.2, 13.6); curved(np.array([(113.4, 172.), (127.6, 163.6), (152.8, 165.6), (142.6, 207.6), (108.8, 199.5)]), (.968, .248), 9.6, 14.2)
    q = np.array([(131.6, 142.4), (157.6, 149.3), (153.6, 164.9), (129.6, 162.6)]); body(q, LOWZ - .8, 12.6, 'Plate', (.52, .47, .40), 'Roof', (.055, .105, .05)); v = Way([q[0], q[1]]); band(v, 0, v.long, 12.5, 13.1, -.6, .5, 'Plate', FASCIA, 4., .02, .006); glass(v, 2., v.long - 2., [LOWZ - .3, 10.8, 12.4], -.06, 2.2, ['room', 'bare'], (.60, .68, .70), LINE, .08, .08, .05)
    for _ in range(26):                        # machines on the terraces
        x, y = r.uniform(70, 150), r.uniform(90, 135); p = np.array([x, y]); d = (p - AVE.p[0])@np.array([-.557, .831]); u = (p - AVE.p[0])@np.array([.831, .557])
        if not (4.5 < d < 13.5 and 26 < u < 100): continue
        a, b, h = r.uniform(1.2, 2.8), r.uniform(.9, 1.6), r.uniform(.8, 1.7); e, f = np.array([.831, .557]), np.array([-.557, .831]); body(np.array([p, p + e*a, p + e*a + f*b, p + f*b]), ROWZ - .05, ROWZ + h, 'Frame', np.array((.42, .43, .43))*r.uniform(.6, 1.2))
    s = Way([(80., 92.6), (154., 142.2)]); rail(s, 0, s.long, LOWZ - .62, 0., 1.05, 2.4)


def curved(q, along, z0, z1):
    """A hall whose metal roof bends like a sail: high in the middle of its length, low at both ends."""
    q = q if S.area(q) > 0 else q[::-1]; t = np.array([-along[1], along[0]]); s = q@t; lo, hi = s.min(), s.max(); h = lambda p: z0 + (z1 - z0)*np.sin(np.clip(((np.asarray(p)@t) - lo)/(hi - lo)*.80 + .16, 0, 1)*np.pi)**.8
    edge_ = Way(np.vstack([q, q[:1]])); k = edge_.cut(0, edge_.long, 1.5); P = edge_.at(k, 0.)[:, :2]; H = h(P); lt.sheet(np.stack([np.column_stack([P, 0*H + LOWZ - 1.]), np.column_stack([P, H])]), np.column_stack([P - q.mean(0), 0*H])[None].repeat(2, 0), 'Plate', (.42, .44, .46), 3.)
    n = 48; Y = np.linspace(lo, hi, n + 1); e = np.array(along); R = []                    # strips across, from edge to edge
    for y in Y:
        x = []
        for a, b in zip(q, np.roll(q, -1, 0)):
            f, g = a@t - y, b@t - y
            if f*g <= 0 and abs(f - g) > 1e-9: m = a + (b - a)*(f/(f - g)); x.append(m@e)
        x = [min(x), max(x)] if x else [0., 0.]; R.append([e*v + t*y for v in (x[0] - .5, x[1] + .5)])
    R = np.array(R); Z = h(R[:, 0])[:, None]*np.ones((1, 2)) + .12; G = np.concatenate([R, Z[..., None]], 2); T = np.stack([G[:, 0] + (G[:, 1] - G[:, 0])*x for x in np.linspace(0, 1, 9)], 1); loft(T, 'Plate', METAL_, 3., out=UP); lt.sheet(np.stack([G[:, 0] - [0, 0, .28], G[:, 1] - [0, 0, .28]]), -UP, 'Plate', (.35, .37, .39))
    for a, b in ((0, 1), (1, 0)): P = G[:, a]; d = unit(G[:, a] - G[:, b]); cw.strip(P, d, np.tile(UP, (len(P), 1)), ((-.05, .10), (-.32, .06)), 'Plate', (.55, .58, .61))
    for i, s_ in ((0, -1), (-1, 1)): P = T[i]; cw.strip(P, np.tile(np.append(t*s_, 0), (len(P), 1)), np.tile(UP, (len(P), 1)), ((-.06, .11), (-.33, .07)), 'Plate', (.55, .58, .61))
    for x in np.linspace(0, 1, 9)[1:-1]: P = G[:, 0] + (G[:, 1] - G[:, 0])*x; cw.strip(P, unit(G[:, 1] - G[:, 0]), np.tile(UP, (len(P), 1)), ((-.03, .03), (-.02, .08)), 'Plate', (.50, .56, .62))


def office():
    """Ten floors in light plates with strips of blue glass."""
    q = np.array(S.OFFICE); q = q if S.area(q) > 0 else q[::-1]; i = int(np.argmin(np.hypot(*(q - [17., 178.]).T))); q = np.roll(q, -i, 0); H, Z0 = 57., 0.; tone, F = (.60, .50, .375), 4.15; body(cw.inset(q, .55), S.FOOT, H - 1.6, 'Dark', (.02,)*3, 'Roof', (.36, .35, .33)); sides = [Way([q[k], q[(k + 1) % 4]]) for k in range(4)]; r = np.random.default_rng(95); base = 14.2
    for k, w in enumerate(sides):
        L = w.long; long = L > 60; S_ = [(4.5, 15.), (L - 34., L - 19.5), (L - 13., L - 3.8)] if k == 0 else [(4., 13.6)] if not long else [(9., 12.2), (30., 39.), (46., 49.4), (56., 65.), (84., 93.), (L - 14., L - 5.)]; S_ = [(a, b) for a, b in S_ if b < L - 1]; z1 = 13 + 9*F; rim = .625 if k % 2 else -.004; marks = [rim] + [x for a in S_ for x in a] + [L - rim]; Z = np.array([S.FOOT, 1.2, 6.3, 11.4] + [16.5 + 5.1*i for i in range(7)] + [50.35, H])
        for a, b in zip(marks[::2], marks[1::2]): x = w.cut(a, b, 3.2); m, j = [v.ravel() for v in np.meshgrid(np.arange(len(x) - 1), np.arange(len(Z) - 1))]; boxes(w, x[m], x[m + 1], Z[j], Z[j + 1], -.62, 0., 'Plate', tone, .025, 3.2, .009, back=True); skin(w, a, b, S.FOOT, H - .1, -.10, 'Dark', (.10, .09, .075))
        for a, b in S_:
            z = base + F*np.arange(10); boxes(w, a, b, z[-1], z[-1] + .02 + 0*z[-1], -.6, 0., 'Plate', tone, back=True); x = w.cut(a, b, 3.2); boxes(w, x[:-1], x[1:], z[-1], H, -.62, 0., 'Plate', tone, .025, 3.2, .009, back=True); boxes(w, x[:-1], x[1:], S.FOOT, base, -.62, 0., 'Plate', tone, .025, 3.2, .009, back=True); f = flat(w, .22); A = w.cut(a, b, 1.6); lt.panes(f, A, np.stack([z[:-1], z[:-1] + 1.], 1).ravel(), np.stack([z[:-1] + 1., z[1:]], 1).ravel(), kind=['strip', 'room']*9, tone=(.74, .86, .92), even=.04); skin(w, a, b, base, z[-1], -.36)
            for h in z: boxes(w, a, b, h - .09, h + .09, -.4, -.06, 'Plate', (.55, .60, .63))
            sticks(w, A[1:-1], .05, base, z[-1], -.3, -.15, 'Frame', LINE)
        rim = .7 if k % 2 else -.1; boxes(w, rim, L - rim, H - .005, H + .3, -.7, .10, 'Plate', np.array(tone)*1.08); lo = [x for x in (22., L - 45.) if 0 < x < L - 5]
        for x in lo: y = np.arange(52.3, 54.4, .3); boxes(w, x, x + 2.6, y, y + .16, .0, .07, 'Frame', (.16, .15, .14))
    m = q.mean(0); d = unit(q[1] - q[0]); n = np.array([-d[1], d[0]])
    for _ in range(13): p = m + d*r.uniform(-56, 52) + n*r.uniform(-5, 3); a, b, h = r.uniform(2, 6.5), r.uniform(1.6, 3.), r.uniform(1.4, 3.4); body(np.array([p, p + d*a, p + d*a + n*b, p + n*b]), H - 1.7, H - 1.6 + h, 'Frame', np.array((.50, .50, .49))*r.uniform(.7, 1.15))


def build(): back_houses(); tip(); avenue(); office()


def hull():
    k = np.linspace(47., TIP.long, 7); t = TIP.at(k, 0., -4.5)[:, :2]; c = TIP.at(np.linspace(0, TIP.long, 9), 0.)[:, :2]; A = AVE.at(np.array([0., AVE.long]), 0., -.6)[:, :2]; B = AVE.at(np.array([0., AVE.long]), 0., -15.5)[:, :2]; out = [(np.vstack([TIP.at(np.array([0., 44.]), 0., -4.1)[:, :2], t, [B[0]], [(66., 118.)]]), S.FOOT, TOPZ), (np.vstack([c, [(50., 90.)]]), 9.7, 12.3), (np.vstack([A, B[::-1]]), S.FOOT, ROWZ)]
    out.append((np.array([(29.7, 121.5), (66., 118.), B[0], (B[0] + B[1])/2, (130., 200.), (16.7, 178.2)]), S.FOOT, LOWZ)); out.append((np.vstack([[(B[0] + B[1])/2], B[1:], END.p[1:], [(130., 200.)]]), S.FOOT, 12.6)); out.append((np.array(S.OFFICE), S.FOOT, 57.))
    for x in np.arange(47.5, 88., 4.9): p = TIP.at(np.array([x]), 0., -1.7)[0, :2]; out.append((p + np.array([(-.3, -.3), (.3, -.3), (.3, .3), (-.3, .3)]), S.FOOT, 9.8))
    return out
