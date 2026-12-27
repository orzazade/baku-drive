"""Is PresidentOffice.glb good enough for the game? The checks are in kit/check.py, the numbers of this house here.
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <PresidentOffice.glb> [hit=<PresidentOfficeHit.glb>] [list=30] [measure=1] [own=1] [spoil=base|terraces|windows|poles|foot]
spoil breaks the house in memory before the house's own checks look at it: base takes the red band away, terraces lowers them, windows makes the panes as wide as in the first round, poles cuts
the flag poles to half, foot lets everything end two metres under the street. Then the check has to fail. own=1 runs
only those checks of the house's own, in seconds."""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit'), here]
import check, office as o
OPT = dict(x.split('=', 1) for x in sys.argv[sys.argv.index('--') + 1:] if '=' in x); up = o.LIFT; ROAD = o.STREET + up
# (low x, high x, low y, high y) in metres, measured on the finished model between two heights; y runs to the back. README.md says how they lie to the first model.
HEIGHTS = {'all heights': (-1e9, 1e9), 'storeys of the base': (up + o.A + 1., up + o.B0 - .5), 'band': (up + o.B0 + .1, up + o.B1 - .1), 'upper floors': (up + 16., up + 34.)}
LINES = {'all heights': (-46.86, 46.86, -44.46, 13.61), 'storeys of the base': (-45.5, 45.5, -28.66, 13.5), 'band': (-46.0, 46.0, -15.15, 13.5), 'upper floors': (-45.0, 45.0, -13.27, 13.45)}
EYES = check.ring(130, ROAD + 1.7) + check.ring(75, ROAD + 1.7, shift=.14) + check.ring(190, 90., 12, .2) + [(x, -48., ROAD + 1.7) for x in range(-40, 44, 8)] + [(x, -20., up + o.A + 1.7) for x in range(-40, 44, 8)] + [(x, 26., 1.7) for x in range(-40, 44, 8)] + [(s*52., y, ROAD + 1.7) for s in (-1, 1) for y in (-30, -15, 0)]


def more(say, P, F, M, names, N):
    P = P.copy(); F0, M0 = F, M; bad = OPT.get('spoil'); mat = lambda k: M == names.index(k); t = P[F]; mid = t.mean(1)
    if bad == 'base': keep = ~(mat('HeroStep') & (mid[:, 2] > up + o.B0) & (mid[:, 2] < up + o.B1 + .1) & (mid[:, 1] < o.FRONT)); F, M, N = F[keep], M[keep], N[keep]
    if bad == 'terraces': v = np.unique(F[(mid[:, 1] < o.YA - .4) & mat('HeroStep')]); P[v, 2] -= 1.
    if bad == 'windows': v = np.unique(F[mat('HeroPane') & (mid[:, 2] > up + 4.)]); c = np.round(P[v, 0]/3.07)*3.07; P[v, 0] = c + (P[v, 0] - c)*1.45
    if bad == 'poles': v = np.unique(F[mat('HeroPaint') & (mid[:, 1] < o.YB_)]); P[v, 2] = np.minimum(P[v, 2], up + o.C + 3.2)
    if bad == 'foot': P[:, 2] = np.maximum(P[:, 2], ROAD - 2.)
    mat = lambda k: M == names.index(k); t = P[F]; mid = t.mean(1); area = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)/2; X, Y, Z = mid.T
    # the base: a red band over the whole front, red storeys under it, nothing white lower than the band
    from mathutils.bvhtree import BVHTree
    tree = BVHTree.FromPolygons([tuple(p) for p in P.tolist()], F.tolist(), all_triangles=True); step, stone, paint = [names.index(k) for k in ('HeroStep', 'HeroStone', 'HeroPaint')]
    def look(zs):                       # what one meets when one looks straight at the front: material and place, one look every half metre
        out = [(M[h[2]], h[0].y) for z in zs for x in np.arange(-45.7, 45.8, .5) for h in (tree.ray_cast((float(x), -20., up + float(z)), (0, 1, 0)),) if h[0] is not None]; return np.array(out)
    s = look(np.arange(o.B0 + .15, o.B1, .5)); full = 183*len(np.arange(o.B0 + .15, o.B1, .5)); q = np.isin(s[:, 0], (step, paint)) & (abs(s[:, 1] - o.FRONT + o.OUT) < .3); say(q.sum() > .99*full, f'red band before the whole front: {q.sum()} of {full} looks meet it')
    s = look(np.arange(o.A + .5, o.B0, .7)); say((s[:, 0] == step).mean() > .6 and (s[:, 0] == stone).sum() == 0, f'storeys under it: {(s[:, 0] == step).mean()*100:.0f} % granite (at least 60), {(s[:, 0] == stone).sum()} looks meet white stone (none)')
    # windows of the white front, one group of panes for each
    q = mat('HeroPane') & (N[:, 1] < -.9) & (Y < o.FRONT + 1.9) & (Y > o.FRONT + 1.3) & (Z > up + 4.) & (Z < up + 35.2); a = t[q]; rows = o.ROWS + [o.TALL[1]] + o.LOW[:1]; n, big, deep, tall = 0, 0., 9., 0.
    for z in rows:
        h = o.TALL[1] - o.TALL[0] if z == o.TALL[1] else o.HIGH; r = a[(a[..., 2].mean(1) < up + z) & (a[..., 2].mean(1) > up + z - h)]; e = np.sort(np.stack([r[..., 0].min(1), r[..., 0].max(1)], 1), 0) if len(r) else np.zeros((0, 2)); group = []
        for x0, x1 in sorted(map(tuple, np.stack([r[..., 0].min(1), r[..., 0].max(1)], 1))) if len(r) else []:
            if group and x0 < group[-1][1] + .12: group[-1][1] = max(group[-1][1], x1)
            else: group.append([x0, x1])
        n += len(group); big = max([big] + [y - x for x, y in group]); deep = min(deep, r[..., 1].min() - (o.FRONT - o.RIB)) if len(r) else deep; tall = max(tall, np.ptp(r[..., 2])) if z in o.ROWS and len(r) else tall
    say(n == 26*8, f'{n} windows in eight rows of the white front (26 in each)'); say(1.3 < big <= 1.75 and tall <= 1.9, f'the widest is {big:.2f} m, the even rows are {tall:.2f} m high (at most 1.75 and 1.90; 1.90 wide and flat in the first round)'); say(deep >= 1.2, f'panes lie {deep:.2f} m behind the ribs (at least 1.20)')
    # terraces: how much floor lies at each height, right and left of the steps
    for k, z, y0, y1, least in (('upper', o.A, o.YA, o.FRONT, 900.), ('second', o.B, o.YB_, o.YA, 170.), ('third', o.C, o.YC, o.YB_, 80.), ('lowest', o.D, o.YD, o.YC, 25.)):
        q = mat('HeroStep') & (N[:, 2] > .99) & (abs(Z - up - z) < .02) & (Y > y0 - .3) & (Y < y1 + .3); s = [area[q & (X*k_ > 0)].sum() for k_ in (-1, 1)]; say(min(s) > least/2*.8, f'{k} terrace at {up + z:.2f} m: {s[0]:.0f} m2 left, {s[1]:.0f} m2 right')
    v = P[np.unique(F[mat('HeroStep')])]; rise = np.unique(np.round(v[(v[:, 0] > o.STAIR[0]) & (v[:, 0] < o.STAIR[1]) & (v[:, 1] < o.YA - .5) & (v[:, 1] > o.STAIR_END - .5) & (v[:, 2] > ROAD - .2)][:, 2], 2)); say(len(rise) > 34 and rise.max() - rise.min() > 5., f'steps from {rise.min():.2f} up to {rise.max():.2f} m')
    # flag poles: thin upright things on the third terrace
    v = P[np.unique(F[mat('HeroPaint') & (Y < o.YB_)])]; key = np.round(v[:, :2]).astype(int); high = [np.ptp(v[(key == k).all(1)][:, 2]) for k in np.unique(key, axis=0)]; say(sum(6. <= h <= 7.5 for h in high) == 3, f'{sum(6. <= h <= 7.5 for h in high)} flag poles of 6 to 7.5 m (three)')
    # the foot: three metres under the lowest corner of the street a look from every side still meets granite
    z = ROAD - 3.; miss = []
    for x in np.arange(-44., 44.1, 2.):
        for y, d in ((-90., 1), (60., -1)):
            if tree.ray_cast((float(x), y, z), (0, d, 0))[0] is None: miss.append((round(float(x)), y))
    for y in np.arange(-34., 6., 2.):
        for x, d in ((-90., 1), (90., -1)):
            if tree.ray_cast((x, float(y), z), (d, 0, 0))[0] is None: miss.append((x, round(float(y))))
    say(not miss and P[:, 2].min() < z - 1., f'granite all round at {z:.1f} m, three metres under the street; {len(miss)} looks pass under it; lowest point {P[:, 2].min():.2f} m')
    top = P[np.unique(F[mat('HeroStone')]), 2].max() - ROAD; say(60. < top < 62.8, f'{top:.1f} m from the street to the highest marble')


if __name__ == '__main__':
    if 'own' in OPT:
        P, F, M, names, *_ = check.read([a for a in sys.argv[sys.argv.index('--') + 1:] if '=' not in a][0]); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); bad = []
        def say(ok, what, where=()): print('ok  ' if ok else 'FAIL', what); bad.extend([] if ok else [what])
        more(say, P, F, M, names, g/np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]); print(f'FAILED: {len(bad)} checks' if bad else 'ALL GOOD (own checks only)', flush=True); sys.exit(1 if bad else 0)
    big = 900.; check.main(LINES, HEIGHTS, EYES, ((-46, -24, -1.5), (46, 13, 53.)), more=more, hull_slack=.60, ground=([(-big, -big, ROAD), (big, -big, ROAD), (big, big, ROAD), (-big, big, ROAD)], [(0, 1, 2), (0, 2, 3)]))
