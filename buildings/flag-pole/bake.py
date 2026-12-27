"""Makes the two pictures of a waving flag, wave/<kind>_offset.exr and wave/<kind>_normal.png, from the simulated cloth of cloth.py.
nice blender -b -t 4 --factory-startup --python-exit-code 1 -P bake.py -- great|small <file.npz> [<file.npz> ...] [blend=3.5]
Several files: the one that closes best is taken. Beside the pictures it keeps wave/<kind>_true.npz, every fourth point of the closed loop, also between the frames, for check_wave.py,
and beside the simulation <file>.loop.npz with all of them."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import sheet


size = lambda a: np.sqrt(np.einsum('...i,...i', a, a))


LEAD = .3                           # how strongly the blend draws the cloth, a moment


def seams(X, n, b):
    """For each start: how far the cloth is from where it was one loop before, over the b frames where the two are blended (root mean square, metres)."""
    q = np.sqrt(((X[n:] - X[:-n])**2).sum(-1).mean((1, 2))); return np.convolve(q, np.ones(b)/b, 'valid')        # [i]: blended from X[i..i+b] and X[i+n..]


def hold(P, l, h, times=120, over=None):
    """Blending two shapes makes threads shorter. Gives each thread its length again (with `over`: only those longer than that share); the pole side stays."""
    P = P.copy()
    def pull(x, y, rest, pole=False):
        e = y - x; q = np.maximum(size(e)[..., None], 1e-9); m = e*(1 - rest/q if over is None else np.maximum(1 - rest*over/q, 0)); w = np.full(e.shape[:-1] + (1,), .5, e.dtype)
        if pole: w[..., 0, :] = 0
        x += m*w; y -= m*(1 - w)
    for _ in range(times):
        for s in (0, 1): x, y = P[..., s:-1:2, :], P[..., s + 1::2, :]; m = min(x.shape[-2], y.shape[-2]); x, y = x[..., :m, :], y[..., :m, :]; pull(x, y, l, s == 0)
        for s in (0, 1): x, y = P[..., s:-1:2, 1:, :], P[..., s + 1::2, 1:, :]; m = min(x.shape[-3], y.shape[-3]); x, y = x[..., :m, :, :], y[..., :m, :, :]; pull(x, y, h)
    return P


def fit(Y, m, l, h, near, rounds=40, most=1.03):
    """m frames for the loop Y (all simulated moments) whose smooth curve (sheet.offset) runs close to all of them, not only through those at the frames.
    The free corners flutter faster than any number of frames can follow; there the curve would cut across and stretch the threads. So in rounds: where at any moment a thread is longer
    than `most`, or a point farther than `near` metres from the simulation, the aim is moved the other way and the frames are fitted again."""
    n = len(Y); e = n//m; t = np.arange(e, dtype=np.float32)/e; W = [(-1, .5*t*(-1 + t*(2 - t))), (0, 1 + .5*t*t*(-5 + 3*t)), (1, .5*t*(1 + t*(4 - 3*t))), (2, .5*t*t*(t - 1))]
    curve = lambda E: sum(np.roll(E, -j, 0)[:, None]*w[None, :, None] for j, w in W).reshape(n, -1)
    back = lambda X: sum(np.roll(np.einsum('mep,e->mp', X.reshape(m, e, -1), w), j, 0) for j, w in W)
    def nearest(aim, E, turns):         # least squares by conjugate gradients, from the frames E on
        r = back(aim - curve(E)); p = r; q = np.einsum('ij,ij', r, r)
        for _ in range(turns):
            z = back(curve(p)); f = q/max(np.einsum('ij,ij', p, z), 1e-30); E = E + p*f; r = r - z*f; g = np.einsum('ij,ij', r, r); p = r + p*(g/max(q, 1e-30)); q = g
        return E
    Y = Y.astype(np.float32); half = Y.shape[2]//2; E = nearest(Y.reshape(n, -1), Y[::e].reshape(m, -1), 20).reshape(m, *Y.shape[1:]); Z = Y[:, :, half:]; aim = Z.reshape(n, -1).copy(); O = E[:, :, half:].reshape(m, -1)        # only the outer half needs the rounds
    for r in range(rounds):
        O = nearest(aim, O, 6) if r else O; X = curve(O).reshape(Z.shape); D = Z - X; far = size(D); long_ = np.maximum(size(np.diff(X, axis=2)).max((1, 2))/l, size(np.diff(X, axis=1)).max((1, 2))/h); bad = np.where(long_ > most)[0]; good = not len(bad) and far.max() < near
        if r % 10 == 0 or good or r == rounds - 1: print(f'round {r}: longest thread {long_.max():.4f} ({len(bad)} of {n} moments over {most}), farthest {far.max()*100:.2f} cm', flush=True)
        if good or r == rounds - 1: break
        d = np.where((far > near)[..., None], D*.7, 0)
        if len(bad): d[bad] += hold(X[bad], l, h, 6, most - .01) - X[bad]
        d[:, :, 0] = 0; aim += d.reshape(n, -1)
    E[:, :, half:] = O.reshape(m, *Z.shape[1:]); return E


def light(P, limit=9., rounds=40):
    """The normals for the frames P of the cloth. A corner that turns over between two frames gets no true normal half way there. So these too are fitted, in rounds, to the moved cloth
    at the frames and half way between them, until none is more than `limit` degrees off. The cloth itself stays."""
    half = lambda A: (9*(A + np.roll(A, -1, 0)) - np.roll(A, 1, 0) - np.roll(A, -2, 0))/16; back = lambda A: (9*(A + np.roll(A, 1, 0)) - np.roll(A, -1, 0) - np.roll(A, 2, 0))/16
    unit = lambda a: a/np.maximum(size(a)[..., None], 1e-9); off = lambda a, b: np.degrees(np.arccos(np.clip((unit(a)*b).sum(-1), -1, 1))); T0, T1 = sheet.surface(P), sheet.surface(half(P)); N = T0.copy()
    for r in range(rounds):
        H = half(N); a, b = off(N, T0), off(H, T1); worst = max(a.max(), b.max())
        if r == 0 or worst < limit or r == rounds - 1: print(f'light {r}: {int((a > limit).sum())} normals over {limit:.0f} degrees at the frames, {int((b > limit).sum())} half way, the worst {worst:.1f}', flush=True)
        if worst < limit: break
        N = N + .5*(np.where((a > limit*.9)[..., None], T0 - unit(N), 0) + back(np.where((b > limit*.9)[..., None], T1 - unit(H), 0)))
    return N/np.maximum(np.abs(N).max(-1, keepdims=True), 1.)


def close(kind, files, blend):
    k = sheet.KIND[kind]; best = None
    for f in files:
        z = np.load(f); X, n = z['X'], int(z['loop']); b = int(round(blend/float(z['second']))); q = seams(X, n, b); first = n//2; i = first + int(np.argmin(q[first:])); print(f'{os.path.basename(f)}: closes within {q[i]:.3f} m from second {i*float(z["second"]):.2f}; an unlucky start {q[first:].max():.3f} m')
        if best is None or q[i] < best[0]: best = q[i], f, X[i:i + n + b].astype(float), n, b
    q, f, X, n, b = best; w = np.linspace(0, 1, b + 2)[1:-1]; w = (w*w*w*(w*(w*6 - 15) + 10))[:, None, None, None]; Y = X[b:b + n].astype(np.float32); G = np.concatenate([Y[n - b - 1:n - b], (X[n:n + b]*(1 - w) + X[:b]*w).astype(np.float32), Y[:1]]); P = G[0]
    # half way between two shapes the threads are too short and folds have no sense. So the cloth is led along in time: it goes on as it was, is drawn to the blend, and keeps its threads
    for i in range(1, b + 1): P = hold(P + (G[i] - G[i - 1]) + LEAD*(G[i] - P - (G[i] - G[i - 1])), k['L']/(k['nu'] - 1), k['H']/(k['nv'] - 1), 60); Y[n - b + i - 1] = P
    jump = size(Y[0] - Y[-1]).max(); usual = size(np.diff(Y, axis=0)).max((1, 2)); print(f'the last step of the loop: {jump:.3f} m, others up to {usual.max():.3f}; in the blended part up to {usual[n - b - 1:].max():.3f}'); return Y, n, q, f


if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; o = dict(x.split('=', 1) for x in a if '=' in x); kind, *files = [x for x in a if '=' not in x]; k = sheet.KIND[kind]; S, R = sheet.still(kind); Y, n, seam, f = close(kind, files, float(o.get('blend', 3.5 if kind == 'great' else .6)))
    P = Y - np.array([0, 0, k['H']]); flat = (S - S[-1, 0])@R; D = P - flat; D[:, :, 0] = 0; every = n//k['frames']; assert every*k['frames'] == n; D = D@R.T; near = .042 if kind == 'great' else .008; E = fit(Y@R.T, k['frames'], k['L']/(k['nu'] - 1), k['H']/(k['nv'] - 1), near) - (Y@R.T - D)[0]; N = light(S + E.astype(np.float16)); os.makedirs(sheet.FOLDER, exist_ok=True)
    mb = [sheet.save(os.path.join(sheet.FOLDER, f'{kind}_offset.exr'), sheet.pack(E, k), True), sheet.save(os.path.join(sheet.FOLDER, f'{kind}_normal.png'), sheet.pack(N*.5 + .5, k), False)]
    np.savez(f[:-4] + '.loop.npz', D=D[::every//2].astype(np.float32))          # all points, too large for the repo: check_wave.py full=
    np.savez_compressed(os.path.join(sheet.FOLDER, f'{kind}_true.npz'), mm=np.round((D[::every//2, ::4, ::4])*1000).astype(np.int32)); print(f'{kind}: {f}, {k["frames"]} frames in {k["loop"]} s, {k["cols"]*(k["nu"] + 2)} x {sheet.rows(k)*(k["nv"] + 2)} dots, {mb[0]/1e6:.2f} + {mb[1]/1e6:.2f} MB, blended over {seam:.3f} m, farthest from the still flag {np.linalg.norm(E, axis=3).max():.1f} m')
