"""Makes IcherPyramid.glb and beside it IcherPyramidHit.glb, the plain hull cars bump into. The shapes come from metro-icherisheher/ (pull.py).
nice blender -b -t 5 --factory-startup --python-exit-code 1 -P build.py -- out=<folder>/IcherPyramid.glb [gpu=OPTIX] [quick]
gpu and quick are for trials: the shade in the corners from the graphics card, or none."""
import sys, os, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import shape as s, pull, mason, glb
t0 = time.time(); words, opt = glb.options(sys.argv); out = opt.get('out', os.path.join(here, 'IcherPyramid.glb')); os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
LOOK = {'Split': ('split', 1., 1.), 'Granite': ('granite', 1., 1.), 'Marble': ('marble', 1., 1.), 'Metal': ('metal', 1., 1.), 'Paint': (None, .5, 0.), 'Print': ('print', .45, 0.), 'Lamp': (None, .3, 0.), 'Glass': ('pane', 1., 1.)}


def panes(q):
    """Every pane gets its own corners, its piece of the picture of the hall and a tilt nobody measures but everybody sees: the sky breaks a little from pane to pane."""
    V, N = q['V'][q['F']], q['N'][q['F'][:, 0]]; mid = V.mean(1); UV = np.zeros((len(V), 3, 2)); M = N.copy(); kind = np.full(len(V), 'dark', object); r = np.random.default_rng(14)
    kind[N[:, 2] > .5] = 'front'; kind[(N[:, 0] > .9) & (abs(mid[:, 0] - s.DX) < 1.1) & (abs(mid[:, 1]) < s.NY)] = 'door'
    for k in ('left', 'right'): kind[(N@s.outward(k) > .99) & (abs((mid - s.PANES[k]['o'])@s.outward(k)) < .02)] = k
    tilt = {}
    for k in s.PANES:
        i = np.nonzero(kind == k)[0]
        if k == 'dark': a = np.array(s.PANES[k]['at'], float); UV[i] = (a[:2] + (a[2:] - a[:2])*np.stack([(V[i][..., 0] - s.DX)/8 % 1, np.clip(V[i][..., 2]/4, 0, 1)], -1))/s.ATLAS; continue
        UV[i] = s.place(k, V[i].reshape(-1, 3)).reshape(-1, 3, 2)
        if k == 'door': continue
        P = s.PANES[k]; h = lambda w: (mid[i] - P['o'])@w/(w@w)*np.linalg.norm(w); col = np.floor((mid[i][:, 1] + 50)/2.9) if k == 'front' else np.floor(h(P['u'])/2.35); row = np.floor(h(P['v'])/(np.linalg.norm(P['v'])/14 if k == 'front' else 99.))
        for j, c in zip(i, zip(col, row)):
            t = tilt.setdefault((k, *c), r.normal(0, .0035, 3)); M[j] = N[j] + t
    M /= np.linalg.norm(M, axis=1)[:, None]; n = len(V)*3; print('panes', {k: int((kind == k).sum()) for k in s.PANES}); return dict(V=V.reshape(-1, 3), N=np.repeat(M, 3, 0), UV=UV.reshape(-1, 2), C=np.ones((n, 3)), F=np.arange(n).reshape(-1, 3))


made = pull.parts(); mason.makers[:] = list(made); S = {}
for w, (k, P) in enumerate(made.items()):
    for m, q in P.items():
        q = panes(q) if m == 'Glass' else q; S.setdefault(m, []).append(dict(V=s.model(q['V']), N=s.turned(q['N']), UV=q['UV'], C=np.clip(q['C'], 0, 1), F=q['F'], W=np.full(len(q['F']), w)))
for m, L in S.items(): n = np.cumsum([0] + [len(q['V']) for q in L]); S[m] = {k: np.concatenate([q[k] + (n[i] if k == 'F' else 0) for i, q in enumerate(L)]) for k in ('V', 'N', 'UV', 'C', 'F', 'W')}
ao = glb.shade(S, opt.get('gpu'), 'quick' in words, reach=1.6)
for k, q in S.items():
    if k not in ('Glass', 'Lamp'): dirt = 1 - .06*glb.noise3(q['V'].astype(float), 4., 5); q['C'] = np.clip(q['C']*(.60 + .40*np.clip(ao[k], 0, 1)**.8*dirt)[:, None], 0, 1)
glb.count(S, 6); size = glb.write(out, 'IcherPyramid', {k: S[k] for k in sorted(S)}, LOOK, os.path.join(here, 'textures'), flat=('granite', 'marble', 'metal', 'print', 'pane'), glow={'Lamp': (1., .93, .80)})

# the hull: the wedge under the glass in three parts beside and behind the notch of the door, kerb, columns, the roof of the porch
def prism(P, z0, top): P = np.array([(*p, 0.) for p in P], float); Q = s.model(P); area = sum(Q[i][0]*Q[i - 1][1] - Q[i - 1][0]*Q[i][1] for i in range(len(Q))); o = range(len(Q)) if area < 0 else range(len(Q))[::-1]; mason.hull_prism([(float(Q[i][0]), float(Q[i][1])) for i in o], z0, [float(top(P[i][0])) for i in o])
left = lambda x: s.YC + (s.YA - s.YC)*(x - s.XC)/(s.XF - s.XC); right = lambda x: s.YC + (s.YB - s.YC)*(x - s.XC)/(s.XF - s.XC); xl, xr = [s.XC + (s.XF - s.XC)*(y - s.YC)/(e - s.YC) for y, e in ((-s.NY - .3, s.YA), (s.NY + .3, s.YB))]
prism([(s.XF, s.YA), (s.XF, -s.NY - .3), (xl, -s.NY - .3)], -3., s.roof); prism([(s.XF, s.NY + .3), (s.XF, s.YB), (xr, s.NY + .3)], -3., s.roof); prism([(s.DX, -s.NY - .3), (s.DX, s.NY + .3), (xr, s.NY + .3), (s.XC, s.YC), (xl, -s.NY - .3)], -3., s.roof)
for a, b in ((s.YA - 1.2, -s.NY), (s.NY, s.YB + 1.2)): prism([(s.XF - .12, a), (s.XE + .05, a), (s.XE + .05, b), (s.XF - .12, b)], -3., lambda x: .42)
for k in (-1, 1): prism([(s.DX, k*s.NY), (s.XE, k*s.NY), (s.XE, k*(s.NY + .55)), (s.DX, k*(s.NY + .55))], -3., lambda x: 1.)
for x, y in ((s.DX + 1.75, 3.75), (s.XF + 2.3, 4.15)): [prism([(x - .25, k*y - .25), (x + .25, k*y - .25), (x + .25, k*y + .25), (x - .25, k*y + .25)], -1.5, lambda x: 3.6) for k in (-1, 1)]
T = pull.top; prism([(T.PX0, -T.PY), (T.PX1, -T.PY), (T.PX1, T.PY), (T.PX0, T.PY)], float(T.pz(T.PX0)), lambda x: float(T.pz(x)) + .6); glb.write_hull(out, 'IcherPyramid')
V = np.concatenate([q['V'] for q in S.values()]); print('outer lines', V.min(0).round(2), V.max(0).round(2)); print(out, f'{size/1e6:.1f} MB', round(time.time() - t0, 1), 's')
