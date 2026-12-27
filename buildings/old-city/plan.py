"""Which house of ../lane-houses stands where: writes plan.json. Needs numpy and the free map as osm.json (list of {id, t: tags, p: points in game metres, c: middle}; not in the repo).
<python with numpy> plan.py /path/osm.json [out=plan.json]
1. Every outline inside the walls gets the houses that fill it best, front on its edge to the lane (`map`). 2. Over ground the map leaves blank, houses stand in rows along the lanes the map does show (`guess`).
3. Yard walls close the gaps a walker would look through. Fits are counted on a raster of 0.25 m."""
import json, os, sys, time
import numpy as np
from multiprocessing import Pool
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here); from land import degrees
A = sys.argv[1:]; OSM = json.load(open(A[0])); CAT = json.load(open(os.path.join(os.path.dirname(here), 'lane-houses', 'family.json')))
S = .25; X0, Y0, X1, Y1 = -910, -740, -370, -110; nx, ny = int((X1 - X0)/S), int((Y1 - Y0)/S); ROWS = [k for k in CAT if k.startswith('LaneRow')]; FREES = [k for k in CAT if k.startswith('LaneFree')]; ALL = ROWS + FREES
# the ground inside the walls, against the clock from the Double gates
OLD = [(-531, -160), (-545, -160), (-578, -153), (-640, -178), (-690, -203), (-720, -225), (-790, -290), (-850, -332), (-870, -390), (-878, -430), (-872, -470), (-864, -520), (-858, -575), (-845, -610), (-815, -650), (-775, -668), (-735, -682), (-712, -676), (-690, -660), (-680, -648), (-640, -610), (-600, -585), (-572, -590), (-560, -572), (-545, -545), (-510, -500), (-512, -455), (-478, -450), (-470, -385), (-462, -375), (-440, -385), (-425, -340), (-440, -280), (-430, -262), (-455, -170), (-470, -135), (-500, -140)]
# metres from the middle of a lane to the house walls (SURVEY.md)
HALF = {'Boyuk Gala Street': 4., 'Kichik Gala Street': 4.6, 'Asaf Zeynalli Street': 5.2, 'Həqiqət Rzayeva': 4., 'Mirza Alakbar Sabir Street': 3.6, 'Gulle Street': 4., 'Qəsr döngə 1': 4., 'Qəsr küçəsi': 3.2, 'İlyas Əfəndiyev küçəsi': 2.7, 'Mirzə Mənsur küçəsi': 2.3, 'Vəli Məmmədov küçəsi': 2.5}
MAIN = ('Boyuk Gala Street', 'Kichik Gala Street', 'Asaf Zeynalli Street', 'Həqiqət Rzayeva', 'Mirza Alakbar Sabir Street', 'Gulle Street', 'Qəsr küçəsi', 'Qəsr döngə 1')
# open ground, and what has a model of its own: outlines or (x, y, radius)
OPEN = [[(-850, -380), (-752, -380), (-730, -430), (-735, -470), (-800, -475), (-835, -450), (-850, -420)], [(-545, -125), (-450, -125), (-450, -330), (-500, -330), (-505, -240), (-520, -165), (-545, -165)],
        [(-512, -440), (-500, -420), (-545, -440), (-515, -480), (-480, -470), (-440, -470), (-420, -380), (-470, -380), (-510, -400)], (-584, -509, 16), (-665, -512, 14), (-662.6, -593.9, 9), (-704, -565, 9), (-467, -360, 20), (-478, -393, 14),
        [(-870, -330), (-835, -320), (-835, -480), (-880, -480)]]
OWN = 'w299418016 w299450010 w822846455 w299418022 w299418021 w447360329 w505549056 w1416581100 w624702751 w1416581099 w335253152 w1416581102 w1416581098 w1416581095 w152191374 w299418024 w299450764 w299450765 w1311487140 w1311487144 w1311487146 r3980140 w1411050897 w1325630834 w299418023 w809349515 w809349516 w809349518 w694786373'.split()
# photographs with a known place: the house that follows them wins there. (x, y of the camera): name
SEEN = {(-844, -603): 'LaneRow15', (-837, -620): 'LaneFree10', (-698, -464): 'LaneRow03', (-603, -462): 'LaneRow12', (-606, -455): 'LaneRow14', (-621, -598): 'LaneRow10', (-573, -534): 'LaneFree11', (-553, -521): 'LaneFree04', (-717, -314): 'LaneFree03', (-698, -317): 'LaneRow09', (-691, -288): 'LaneFree03', (-574, -273): 'LaneRow08',
        (-572, -246): 'LaneRow08', (-581, -219): 'LaneRow11', (-574, -218): 'LaneRow05', (-630, -181): 'LaneRow02', (-651, -182): 'LaneFree08', (-714, -223): 'LaneRow07', (-672, -515): 'LaneFree01', (-634, -494): 'LaneFree09', (-605, -583): 'LaneFree12', (-592, -601): 'LaneRow12', (-610, -526): 'LaneRow14', (-595, -315): 'LaneFree14', (-737, -241): 'LaneRow06'}
SHOPS = {'LaneRow07', 'LaneRow16', 'LaneFree06', 'LaneFree07', 'LaneFree13', 'LaneFree08'}; RICH = {'LaneRow10', 'LaneRow12', 'LaneRow14', 'LaneRow16', 'LaneFree05', 'LaneFree11', 'LaneFree12', 'LaneFree13', 'LaneFree15'}
RARE = {'LaneFree20': .88, 'LaneFree18': .92, 'LaneFree10': .60, 'LaneFree04': .80, 'LaneFree02': .85, 'LaneFree01': .92, 'LaneRow03': .85, 'LaneRow15': .85}
def cell(x, y): return ((np.asarray(x) - X0)/S).astype(int), ((np.asarray(y) - Y0)/S).astype(int)
def inside(P, x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); c = np.zeros(np.broadcast(x, y).shape, bool)
    for (a, b), (d, e) in zip(P, np.roll(P, -1, 0)):
        if b != e: c ^= ((b > y) != (e > y)) & (x < (d - a)*(y - b)/(e - b) + a)
    return c
B = [o for o in OSM if 'building' in o['t'] and len(o['p']) > 3 and X0 < o['c'][0] < X1 and Y0 < o['c'][1] < Y1]
def raster():
    G = np.zeros((ny, nx), 'i2')
    for k, o in enumerate(B):
        P = np.array(o['p'], float); P = P[:-1] if np.allclose(P[0], P[-1]) else P; i0, j0 = np.maximum(cell(*P.min(0)), 1) - 1; i1, j1 = np.array(cell(*P.max(0))) + 2; J, I = np.mgrid[j0:min(j1, ny), i0:min(i1, nx)]; q = inside(P, I*S + X0 + S/2, J*S + Y0 + S/2); G[J[q], I[q]] = k + 1
    return G
R = []
for o in OSM:
    t = o['t']
    if t.get('highway') in ('footway', 'service', 'residential', 'steps', 'pedestrian', 'path', 'living_street') and len(o['p']) > 1:
        P = np.array(o['p'], float); n = t.get('name:en') if t.get('name:en') in HALF else t.get('name', '-')
        if inside(OLD, P[:, 0], P[:, 1]).any(): R.append((P, HALF.get(n, 2.9 if t['highway'] in ('service', 'residential', 'pedestrian') else 1.7), n))
def lanes():
    """Metres to the edge of the nearest lane (below 0 inside it) and which lane it is."""
    D = np.full((ny, nx), 99., 'f4'); W = np.full((ny, nx), -1, 'i2')
    for q, (P, h, n) in enumerate(R):
        for a, b in zip(P[:-1], P[1:]):
            i0, j0 = np.maximum(cell(*(np.minimum(a, b) - 9)), 0); i1, j1 = np.minimum(cell(*(np.maximum(a, b) + 9)), (nx, ny))
            if i1 <= i0 or j1 <= j0: continue
            x = (np.arange(i0, i1) + .5)*S + X0; y = ((np.arange(j0, j1) + .5)*S + Y0)[:, None]; d = b - a; t = np.clip(((x - a[0])*d[0] + (y - a[1])*d[1])/max(d@d, 1e-9), 0, 1); e = np.hypot(a[0] + d[0]*t - x, a[1] + d[1]*t - y) - h; s = np.s_[j0:j1, i0:i1]; k = e < D[s]; D[s][k] = e[k]; W[s][k] = q
    return D, W
def flood(free, seed):
    F = seed & free
    while True:
        n = F.sum()
        for _ in range(40):
            F = F.copy(); F[1:] |= F[:-1]; F[:-1] |= F[1:]; F[:, 1:] |= F[:, :-1]; F[:, :-1] |= F[:, 1:]; F &= free
        if F.sum() == n: return F
area = lambda P: np.sum(P[:, 0]*np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1)*P[:, 1])/2
def outline(o):
    P = np.array(o['p'], float); P = P[:-1] if np.allclose(P[0], P[-1]) else P; P = P if area(P) > 0 else P[::-1]; k = []
    for i in range(len(P)):
        u, v = P[i] - P[i - 1], P[(i + 1) % len(P)] - P[i]
        if abs(u[0]*v[1] - u[1]*v[0])/max(np.hypot(*u)*np.hypot(*v), 1e-9) > .09 or u@v < 0: k.append(i)
    return P[k] if len(k) > 2 else P
def liking(p, n, lane, storeys, seed):
    """How well each house suits a place: photographs first, then storeys on the map, then what kind of lane it is."""
    r = np.random.default_rng(seed); f = {k: r.uniform(.80, 1.) for k in ALL}; main = lane in MAIN
    for k in ALL:
        if k in RICH and not main: f[k] *= .72
        if k in SHOPS: f[k] *= 1.05 if main else .74
        if CAT[k][2] == 3: f[k] *= .86
        f[k] *= RARE.get(k, 1.)
        if storeys and CAT[k][2] != storeys: f[k] *= .72
    for (x, y), k in SEEN.items():
        v = np.array([x, y]) - p; l = np.hypot(*v)
        if l < 17 and v@n > -.2*l: f[k] *= 1.55
    return f
def fit(i):
    o = B[i]; P = outline(o); A_ = area(P); out = []
    if o['id'] in OWN or A_ < 22: return i, out
    i0, j0 = cell(*(P.min(0) - 3)); i1, j1 = cell(*(P.max(0) + 3)); s = np.s_[j0:j1, i0:i1]; V = np.where(G[s] == i + 1, 1., np.where(G[s] > 0, -.8, np.where(F[s], -7., -.5))); T = np.zeros(V.shape, bool); FF = F[s]; ed = []
    for a, b in zip(P, np.roll(P, -1, 0)):
        l = np.hypot(*(b - a))
        if l < 2.5: continue
        u = (b - a)/l; n = np.array([u[1], -u[0]]); q = a + (b - a)*np.linspace(.08, .92, 11)[:, None] + n*.7; ii, jj = cell(q[:, 0], q[:, 1]); ed.append((a, b, l, u, n, F[jj, ii].mean(), float(np.median(D[jj, ii])), R[W[jj, ii][5]][2] if W[jj, ii][5] >= 0 else '-'))
    e2 = [e for e in ed if e[5] > .35]; ed = e2 or ([max(ed, key=lambda e: e[2])] if A_ > 30 and ed else [])
    if not ed: return i, out
    lv = o['t'].get('building:levels'); lv = min(3, max(1, int(lv))) if lv and lv.isdigit() else 0; cov = [np.zeros(int(e[2]/S) + 1, bool) for e in ed]; used = set(); pre = []
    for a, b, l, u, n, v, near, lane in ed:
        M = int((l + 12)/S); U = (np.arange(M) + .5)*S - 6; Q = (np.arange(int(13.6/S)) + .5)*S; x = a[0] + u[0]*U[None] - n[0]*Q[:, None]; y = a[1] + u[1]*U[None] - n[1]*Q[:, None]; ii, jj = cell(x, y); ii -= i0; jj -= j0; ok = (ii >= 0) & (jj >= 0) & (ii < V.shape[1]) & (jj < V.shape[0]); ic, jc = ii.clip(0, V.shape[1] - 1), jj.clip(0, V.shape[0] - 1); pre.append((M, U, ok, ic, jc, np.where(ok, V[jc, ic], -1.), np.r_[np.zeros((1, M)), (ok & FF[jc, ic]).cumsum(0)]))
    for step in range(16):
        best = (0,)
        for k, (a, b, l, u, n, v, near, lane) in enumerate(ed):
            M, U, ok, ic, jc, val, see = pre[k]; val = np.where(ok & T[jc, ic], np.minimum(val, -.35), val)*S*S; C = np.zeros((len(val) + 1, M + 1)); C[1:, 1:] = val.cumsum(0).cumsum(1); on = (U >= 0) & (U <= l); new = np.zeros(M); new[on] = np.where(cov[k][np.minimum((U[on]/S).astype(int), len(cov[k]) - 1)], -.4, 1.)*(2.6 if near < 5 else 1.2)*min(1, v*1.2)*S; c = np.r_[0, new.cumsum()]; L_ = liking((a + b)/2, n, lane, lv, i*37 + k)
            for name in ALL:
                w0, d0, _, free, *_r = CAT[name]
                for sx in (.92, .96, 1., 1.04, 1.08):
                    w = round(w0*sx/S)
                    if w >= M: continue
                    f = c[w:] - c[:-w]
                    for sy in (.92, 1., 1.08):
                        d = round(d0*sy/S)
                        for s_ in (0, 1):
                            t = min(s_ + d, len(C) - 1); g = C[t, w:] - C[t, :-w] - C[s_, w:] + C[s_, :-w] + f - s_*S*.8*w*S
                            if not free:            # a bare side wall must not stand on a lane
                                J = np.arange(M - w + 1); ex = see[min(t, len(see) - 1)][np.clip(J - 2, 0, M - 1)] + see[min(t, len(see) - 1)][np.clip(J + w + 1, 0, M - 1)]; g = g - ex*S*1.1
                            g = np.where(g > 0, g*L_[name]*(.7 if name in used else 1.), g); j = int(g.argmax())
                            if g[j] > best[0]: best = (g[j], k, j, w, d, s_, name)
        if best[0] < (18. if out else 6.): break
        g, k, j, w, d, s_, name = best; a, b, l, u, n, v, near, lane = ed[k]; p = a + u*(j*S - 6) - n*s_*S; used.add(name); out.append(dict(plot=o['id'], p=p, u=u, n=n, w=w*S, d=d*S, kind='map', name=name, lane=lane))
        x = (np.arange(i0, i1) + .5)*S + X0; y = ((np.arange(j0, j1) + .5)*S + Y0)[:, None]; uu = (x - p[0])*u[0] + (y - p[1])*u[1]; dd = -(x - p[0])*n[0] - (y - p[1])*n[1]; T |= (uu >= 0) & (uu <= w*S) & (dd >= 0) & (dd <= d*S)
        for q, e in enumerate(ed): z = e[0] + e[3]*(np.arange(len(cov[q]))*S)[:, None] - p; uu, dd = z@u, -(z@n); cov[q] |= (uu >= -.3) & (uu <= w*S + .3) & (dd >= -.6) & (dd <= d*S + .6)
    return i, out
def box(h, g=0.):
    p, u, n, w, d = h['p'], h['u'], h['n'], h['w'], h['d']; c = np.array([p, p + u*w, p - n*d, p + u*w - n*d]); i0, j0 = cell(*(c.min(0) - .5)); i1, j1 = cell(*(c.max(0) + .75)); x = (np.arange(i0, i1) + .5)*S + X0 - p[0]; y = ((np.arange(j0, j1) + .5)*S + Y0)[:, None] - p[1]; uu = x*u[0] + y*u[1]; dd = -x*n[0] - y*n[1]; return np.s_[j0:j1, i0:i1], (uu >= -g) & (uu <= w + g) & (dd >= -g) & (dd <= d + g)
def sample(h, M_, step=.4):
    U = np.arange(.2, h['w'], step); Q = np.arange(.2, h['d'], step); p, u, n = h['p'], h['u'], h['n']; i, j = cell(p[0] + u[0]*U[None] - n[0]*Q[:, None], p[1] + u[1]*U[None] - n[1]*Q[:, None]); i, j = i.clip(0, nx - 1), j.clip(0, ny - 1); return [m[j, i].mean() for m in M_]
def rows(H, T, bar, old):
    """Houses side by side along both sides of each lane where nothing stands yet."""
    rng = np.random.default_rng(7); lane = D < -.35
    for P, hw, name in sorted(R, key=lambda r: -r[1]):
        L_ = np.r_[0, np.hypot(*np.diff(P, axis=0).T).cumsum()]; tot = L_[-1]; at = lambda s: np.array([np.interp(s, L_, P[:, 0]), np.interp(s, L_, P[:, 1])]); recent = []
        if tot < 5: continue
        for side in (1, -1):
            def off(s): a, b = at(max(s - 1.2, 0)), at(min(s + 1.2, tot)); v = (b - a)/max(np.hypot(*(b - a)), 1e-9); return at(s) + side*np.array([v[1], -v[0]])*(hw + .15)
            s = 0.
            while s < tot - 5.:
                q = (off(s) + off(min(s + 5, tot)))/2; i, j = cell(*q)
                if not (0 <= i < nx and 0 <= j < ny) or not old[j, i] or bar[j, i] or T[j, i]: s += 1.; continue
                best = None; a0, b0 = off(s), off(min(s + 9, tot)); n0 = at(s) - a0; f = liking((a0 + b0)/2, n0/np.hypot(*n0), name, 0, int(s*10) + 1000*len(H)); names = sorted((k for k in ALL if CAT[k][0] < 17), key=lambda k: -f[k]*(.55 if k in recent[-4:] else 1.)*(.8 if CAT[k][3] else 1.)*(1 + .012*min(CAT[k][0], 13)))[:9]
                for k in names:
                    for sx in (1., .93, 1.07):
                        w = CAT[k][0]*sx; e = s + w
                        if e > tot: continue
                        a, b = off(s), off(e); l = np.hypot(*(b - a))
                        if abs(l/CAT[k][0] - 1) > .08: continue
                        u = (b - a)/l
                        if side < 0: a, b, u = b, a, -u
                        n = np.array([u[1], -u[0]])
                        if n@(at((s + e)/2) - (a + b)/2) < 0: a, b, u, n = b, a, -u, -n
                        for push in (0., .4, .9):
                            h = dict(plot=None, p=a - n*push, u=u, n=n, w=float(l), d=CAT[k][1]*.92, kind='guess', name=k, lane=name); v = sample(h, (lane, T, bar, old))
                            if v[0] < .004: break
                        if v[0] < .01 and v[1] < .10 and v[2] < .02 and v[3] > .9:
                            g = f[k]*(.55 if k in recent[-4:] else 1.) - push*.3 - v[1]*2
                            if best is None or g > best[0]: best = (g, h, e)
                if best: h = best[1]; H.append(h); recent.append(h['name']); m = box(h); T[m[0]] |= m[1]; s = best[2]
                else: s += .8
def seen(H, T):
    """Where a walker gets (passages of a metre), and how much of the front, right, back and left of each house he sees."""
    free = ~T; E = free.copy()
    for k in range(2): E[1:-1, 1:-1] = E[1:-1, 1:-1] & E[2:, 1:-1] & E[:-2, 1:-1] & E[1:-1, 2:] & E[1:-1, :-2]
    Z = flood(E, (D < 0) & E)
    for k in range(3): Z = Z.copy(); Z[1:] |= Z[:-1]; Z[:-1] |= Z[1:]; Z[:, 1:] |= Z[:, :-1]; Z[:, :-1] |= Z[:, 1:]
    Z &= free
    for h in H:
        p, u, n, w, d = h['p'], h['u'], h['n'], h['w'], h['d']; h['see'] = []
        for a, v, l, o in ((p, u, w, n), (p + u*w, -n, d, u), (p + u*w - n*d, -u, w, -n), (p - n*d, n, d, -u)): q = a + v*(np.linspace(.04, .96, max(int(l/.5), 4))*l)[:, None] + o*.45; i, j = cell(q[:, 0], q[:, 1]); h['see'].append(float(Z[j.clip(0, ny - 1), i.clip(0, nx - 1)].mean()))
    return Z
def gaps(H, T, Z):
    """Yard walls between two fronts of one side of a lane that leave 0.4 to 9 m open."""
    out = []; ends = [(h, h['p'], h['p'] + h['u']*h['w']) for h in H]
    for h, a, b in ends:
        best = None
        for g, c, e in ends:
            if g is h: continue
            v = c - b; l = np.hypot(*v)
            if .4 < l < 9. and v@h['u'] > .75*l and g['u']@h['u'] > .6 and (best is None or l < best[0]): best = (l, c, g)
        if not best: continue
        l, c, g = best; u = (c - b)/l; n = np.array([u[1], -u[0]]); q = b + u*(np.linspace(.15, .85, 9)*l)[:, None]; i, j = cell(q[:, 0] + n[0]*.6, q[:, 1] + n[1]*.6); k, m = cell(q[:, 0] - n[0]*.8, q[:, 1] - n[1]*.8)
        if Z[j, i].mean() < .6 or (D[m, k] < -.2).any() or T[m, k].mean() > .5: continue
        name = 'LaneWall03' if l < 3.0 else 'LaneWall05' if l < 5.2 else 'LaneWall08'; w0 = CAT[name][0]; s = 1.08 if l > w0 else 1.; w = w0*s
        if l > w + .3: continue
        p = b + u*(l - w)/2 - n*.30; out.append(dict(plot=None, p=p, u=u, n=n, w=w, d=.5, kind='wall', name=name, lane=h['lane'], see=[1., 0, 0, 0]))
    return out
# the order of the work (SURVEY.md): lines a house is counted to
STREET = {1: [[(-584, -536), (-498, -456)], [(-545, -452), (-605, -512)]], 2: [[(-628, -488), (-584, -536), (-560, -562), (-620, -592)]], 3: [[(-628, -488), (-560, -420)], [(-609, -432), (-624, -419), (-616, -393)]], 4: [[(-527, -160), (-509, -236), (-512, -312), (-546, -375), (-542, -408)]], 5: [[(-572, -163), (-578, -208), (-566, -272), (-573, -324)], [(-600, -268), (-598, -340)]],
          6: [[(-600, -165), (-690, -200), (-758, -254), (-853, -331)], [(-620, -215), (-690, -235)]], 7: [[(-487, -257), (-448, -348), (-500, -350)]], 8: [[(-665, -512), (-654, -472), (-690, -447), (-765, -473), (-821, -510)], [(-626, -370), (-660, -438)]], 9: [[(-718, -258), (-726, -338), (-697, -394), (-733, -448)], [(-726, -338), (-804, -369)], [(-660, -300), (-690, -320)]], 10: [[(-837, -544), (-835, -589), (-808, -650), (-735, -676)], [(-751, -553), (-767, -587), (-692, -658)], [(-850, -450), (-840, -500)], [(-690, -595), (-640, -590)]]}
def street(c):
    def far(L_): return min(np.hypot(*(np.array(a) + (np.array(b) - a)*np.clip((c - a)@(np.array(b) - a)/max((np.array(b) - a)@(np.array(b) - a), 1e-9), 0, 1) - c)) for a, b in zip(L_[:-1], L_[1:]))
    return min(STREET, key=lambda k: min(far(q) for q in STREET[k]))
def arches(T, most=4):
    """A few rooms over a lane, where houses stand on both sides (a guess: photographs show such rooms, not where they all are)."""
    out = []
    for P, hw, name in R:
        if hw > 1.8: continue
        for a, b in zip(P[:-1], P[1:]):
            l = np.hypot(*(b - a))
            if l < 14 or len(out) >= most: continue
            u = (b - a)/l; q = np.array([-u[1], u[0]]); c = (a + b)/2; ok = True
            for s_ in (-1, 1):
                for t in np.linspace(-2.6, 2.6, 7):
                    i, j = cell(*(c + u*t + q*s_*2.3)); ok &= bool(0 <= i < nx and 0 <= j < ny and T[j, i])
            if ok and all(np.hypot(*(c - h['p'])) > 70 for h in out): w = 4.2; out.append(dict(plot=None, p=c - u*2.3 - np.array([u[1], -u[0]])*0 + q*w/2, u=-q, n=-u, w=w, d=4.6, kind='wall', name='LaneArch', lane=name, see=[1., 0, 1., 0]))
    return out
TONES = [(1, 1, 1), (.93, .91, .90), (1.05, 1.02, .97), (.88, .87, .88), (1.03, .97, .90), (.96, .97, .99), (.90, .85, .80), (1.08, 1.06, 1.03)]
if __name__ == '__main__' or True: G = raster(); D, W = lanes(); F = flood(G == 0, (D < 0) & (G == 0))
if __name__ == '__main__':
    t0 = time.time(); ins = [i for i, o in enumerate(B) if inside(OLD, [o['c'][0]], [o['c'][1]])[0]]
    with Pool(8) as p: Q = dict(p.imap_unordered(fit, ins, chunksize=2))
    H = [h for i in ins for h in Q[i]]; print(len(ins), 'outlines', len(H), 'houses', round(time.time() - t0), 's', flush=True); T = G > 0; J, I = np.mgrid[0:ny, 0:nx]; XX, YY = (I + .5)*S + X0, (J + .5)*S + Y0; bar = np.zeros((ny, nx), bool); old = inside(OLD, XX, YY)
    for P in OPEN: bar |= (np.hypot(XX - P[0], YY - P[1]) < P[2]) if len(P) == 3 and np.ndim(P[0]) == 0 else inside(P, XX, YY)
    for h in H: m = box(h); T[m[0]] |= m[1]
    n = len(H); rows(H, T, bar, old); print(len(H) - n, 'more along the lanes', round(time.time() - t0), 's', flush=True); Z = seen(H, T)
    H = [h for h in H if max(h['see']) > .12 or h['kind'] == 'map' and h['w']*h['d'] > 60]            # nobody ever sees the others
    H = [h for h in H if not (h['kind'] == 'guess' and h['w'] < 7 and min(h['see']) > .5)]; swap = 0; rng0 = np.random.default_rng(5)       # no lonely huts on open ground
    for h in H:          # a bare side on a lane: the nearest house with four fronts
        w0, d0, st, free, *_r = CAT[h['name']]
        if free or max(h['see'][1:]) < .3: continue
        c = [(abs(np.log(CAT[k][1]/h['d'])) + (.25 if CAT[k][2] != st else 0) + (.3 if k in RICH | SHOPS and h['lane'] not in MAIN else 0) + (1 - RARE.get(k, 1.))*.8 + rng0.uniform(0, .2), k) for k in FREES if .92 <= h['w']/CAT[k][0] <= 1.08 and CAT[k][1]*.92 <= h['d'] + (.4 if h['see'][2] > .3 else 2.5)]
        if c: k = min(c)[1]; h['name'] = k; h['d'] = float(np.clip(h['d'], CAT[k][1]*.92, CAT[k][1]*1.08)); swap += 1
    mid = np.array([h['p'] + h['u']*h['w']/2 for h in H]); twin = 0
    for a, h in enumerate(H):          # no house beside its twin
        near = {H[b]['name'] for b in np.where(np.hypot(*(mid - mid[a]).T) < 19)[0] if b != a}
        if h['name'] not in near: continue
        w0, d0, st, free, *_r = CAT[h['name']]; c = [(abs(np.log(CAT[k][1]/h['d'])) + (.3 if CAT[k][2] != st else 0) + (.35 if k in RICH | SHOPS and h['lane'] not in MAIN else 0) + (1 - RARE.get(k, 1.)) + rng0.uniform(0, .15), k) for k in ALL if k not in near and (CAT[k][3] or not free) and .92 <= h['w']/CAT[k][0] <= 1.08 and CAT[k][1]*.92 <= h['d'] + (.4 if h['see'][2] > .3 else 2.5)]
        if c: h['name'] = min(c)[1]; k = h['name']; h['d'] = float(np.clip(h['d'], CAT[k][1]*.92, CAT[k][1]*1.08))
        else: twin += 1
    print(twin, 'houses still stand near their twin')
    walls_ = gaps(H, T, Z); walls_ += arches(T); H += walls_; rng = np.random.default_rng(3); out = []
    for h in H:
        c = h['p'] + h['u']*h['w']/2; la, lo = degrees(*c); w0, d0, *_r = CAT[h['name']]; out.append(dict(street=street(c), plot=h['plot'], house=h['name'], lat=la, lon=lo, turn=round(float(-np.degrees(np.arctan2(h['u'][1], h['u'][0]))) % 360, 1), stretch=[round(float(np.clip(h['w']/w0, .92, 1.08)), 3), round(float(np.clip(h['d']/d0, .92, 1.08)), 3) if h['kind'] != 'wall' else 1.], tone=list(TONES[int(rng.integers(0, 8))]), from_=h['kind'], lane=h['lane'], front=round(h['see'][0], 2)))
    from collections import Counter; out.sort(key=lambda o: o['street']); print('streets', Counter(o['street'] for o in out)); print(len(out), 'pieces:', Counter(h['kind'] for h in H), swap, 'swapped,', sum(not CAT[h['name']][3] and max(h['see'][1], h['see'][3]) > .3 for h in H), 'bare sides on a lane', round(time.time() - t0), 's'); print(Counter(h['name'] for h in H).most_common())
    import pickle; pickle.dump(H, open('/tmp/oldcity/fit3.pkl', 'wb')) if os.path.isdir('/tmp/oldcity') else None
    f = [a[4:] for a in A if a.startswith('out=')]; json.dump(dict(about='README.md beside this file says what the fields mean', folder='lane-houses', kit='LaneKit', models=sorted({o['house'] for o in out} | {'LaneArch'}), inside=[degrees(*q) for q in OLD], houses=[{('from' if k == 'from_' else k): v for k, v in o.items()} for o in out], empty=[B[i]['id'] for i in ins if B[i]['id'] not in OWN and not any(h['plot'] == B[i]['id'] for h in H)]), open(f[0] if f else os.path.join(here, 'plan.json'), 'w'), ensure_ascii=False)
