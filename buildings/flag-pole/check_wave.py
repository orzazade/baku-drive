"""Do the pictures in wave/ move the flags like the simulated cloth? Reads them as wave.hlsl does (sheet.py, the same arithmetic), over the mesh of the finished model.
nice blender -b -t 4 --factory-startup --python-exit-code 1 -P check_wave.py -- great=<FlagPole.glb> small=<FlagSmall.glb> [old] [greatfull=<file.loop.npz>] [smallfull=<file.loop.npz>]
One of the two is enough. `full`: all points of the simulated loop, as bake.py leaves them; without it every fourth, which is in the repo. `old` puts the sine waves of before in the place of the pictures: that has to fail. Ends with 0 only when everything holds.

Threads: the edges along and up the cloth. The slanting edges of the triangles are no threads: woven cloth gives way askew, there it may be longer. They are shown, not judged."""
import sys, os, re, json, struct
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import sheet
LIMIT = {'great': dict(off=.05, pin=.01), 'small': dict(off=.01, pin=.01)}; STRETCH, ANGLE, MB = 1.04, 12., 6.


def mesh(path, name):
    """Corners, first and second place, normals and triangles of the mesh `name`, in metres with z up, and whether its material is seen from both sides."""
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; d = json.loads(b[20:20 + n]); blob = b[28 + n:]; m = next(x for x in d['meshes'] if x['name'] == name)['primitives']; assert len(m) == 1; m = m[0]
    def get(i): a = d['accessors'][i]; w = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3}[a['type']]; q = np.frombuffer(blob, {5126: '<f4', 5125: '<u4'}[a['componentType']], a['count']*w, d['bufferViews'][a['bufferView']].get('byteOffset', 0)); return q.reshape(-1, w).astype(float)
    a = m['attributes']; up = lambda q: np.stack([q[:, 0], -q[:, 2], q[:, 1]], 1); return up(get(a['POSITION'])), get(a['TEXCOORD_0']), get(a['TEXCOORD_1']), up(get(a['NORMAL'])), get(m['indices']).astype(int).reshape(-1, 3), d['materials'][m['material']].get('doubleSided', False)


def sine(P, T):
    """The moving of before: the material of the great flag until December 2026. P in metres as in the model; the game counts y the other way and in centimetres."""
    x = -P[:, 0]; z = P[:, 2]; d = np.clip((x - 6.)/60., 0, 1); a = x*.17 - T*1.9 + z*.035; w = 2.6*np.sin(a) + .9*np.sin(a*2.3 + 1.3) + .35*np.sin(a*5.1 + z*.12); return np.stack([0*x, -w*np.sqrt(d), .8*np.sin(a*.5)*d], 1)


def corners(P, F):
    f = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = np.zeros_like(P); [np.add.at(N, F[:, i], f) for i in range(3)]; return N/np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)


def numbers(kind):
    """The layout written in wave.hlsl, once for each of its two bodies."""
    s = open(os.path.join(here, 'wave.hlsl')).read(); out = []
    for body in s.split('// ====')[1:]:
        if '#if FLAG_SMALL' not in body: continue
        a, b = body.split('#if FLAG_SMALL')[1].split('#endif')[0].split('#else'); t = a if kind == 'small' else b; v = [float(x) for x in re.findall(r'(\d+\.\d*)f', t)]; out.append(v)
    return out


def main(kind, path, old, full=None):
    k = sheet.KIND[kind]; lim = LIMIT[kind]; bad = 0
    def say(ok, what):
        nonlocal bad
        bad += not ok; print(('ok   ' if ok else 'BAD  ') + what)
    print(f'--- {kind}: {os.path.basename(path)}' + (', with the sine waves of before' if old else '')); P, U0, U1, N0, F, two = mesh(path, 'Flag' if kind == 'great' else os.path.basename(path)[:-4]); files = [os.path.join(sheet.FOLDER, f'{kind}_{x}') for x in ('offset.exr', 'normal.png')]; A, B = [sheet.load(f) for f in files]
    size = (k['cols']*(k['nu'] + 2), sheet.rows(k)*(k['nv'] + 2)); say(all(x.shape[:2] == size[::-1] for x in (A, B)), f'both sheets {size[0]} x {size[1]} dots'); mb = sum(os.path.getsize(f) for f in files)/1e6; say(mb < MB, f'{mb:.2f} MB together (at most {MB:.0f})')
    want = [k['nu'], k['nv'], k['cols'], sheet.rows(k), k['frames'], k['loop']]; got = numbers(kind); say(len(got) == 2 and all(g == want for g in got), f'wave.hlsl counts with the same layout {want}'); say(two, 'the cloth is seen from both sides')
    n = k['frames']; step = k['loop']/n; move = lambda t: sine(P, t) if old else sheet.offset(A, U1, t, 0., k); turn = lambda t: N0 if old else sheet.normal(B, U1, t, 0., k)
    i, j = np.round(U1[:, 0]*(k['nu'] - 1)).astype(int), np.round((1 - U1[:, 1])*(k['nv'] - 1)).astype(int); at = np.full((k['nv'], k['nu']), -1); at[j, i] = np.arange(len(P)); assert (at >= 0).all(), 'the mesh has other points than the pictures'
    true, some, which = (np.load(full)['D'], at, 'all points') if full else (np.load(os.path.join(sheet.FOLDER, f'{kind}_true.npz'))['mm']/1000., at[::4, ::4], 'every fourth point along and up'); along, up, askew = [np.stack([a.ravel(), b.ravel()], 1) for a, b in ((at[:, :-1], at[:, 1:]), (at[:-1], at[1:]), (at[:-1, :-1], at[1:, 1:]))]; length = lambda q, e: np.linalg.norm(q[e[:, 1]] - q[e[:, 0]], axis=1); rest = [length(P, e) for e in (along, up, askew)]; pin = at[:, 0]
    times = np.arange(2*n)*step/2; far = [[], []]; thread, slant, held, ang, long_, raw = 0, 0, 0, [[], []], [], []; D = []
    for q, t in enumerate(times):                                                 # each frame and the middle between two
        t = t + (0 if q % 2 else 1e-7); o = move(t); X = P + o; D.append(o); far[q % 2].append(np.linalg.norm(o[some] - true[q], axis=2).max()); thread = max([thread] + [(length(X, e)/r).max() for e, r in zip((along, up), rest)]); slant = max(slant, (length(X, askew)/rest[2]).max()); held = max(held, np.linalg.norm(o[pin], axis=1).max())
        m = turn(t); raw.append(np.abs(np.linalg.norm(m, axis=1) - 1).max()); c = np.degrees(np.arccos(np.clip((m*corners(X, F)).sum(1), -1, 1))); ang[q % 2].append((c.max(), np.percentile(c, 99.9), (c > ANGLE).sum()))
    say(max(far[0]) < lim['off'], f'farthest from the simulation {max(far[0])*100:.2f} cm at the frames, {which} (under {lim["off"]*100:.0f})'); say(max(far[1]) < lim['off'], f'farthest from the simulation {max(far[1])*100:.2f} cm half way between two frames (under {lim["off"]*100:.0f})')
    say(thread < STRETCH, f'longest thread {thread:.4f} of its still length (under {STRETCH}); askew up to {slant:.2f}, not judged'); say(held < lim['pin'], f'pole side moves {held*100:.2f} cm (under {lim["pin"]*100:.0f})')
    g = [np.linalg.norm(D[(q + 2) % (2*n)] - D[q], axis=1) for q in range(0, 2*n, 2)] if not old else [np.linalg.norm(move((q + 1)*step if q < n - 1 else 0.) - move(q*step), axis=1) for q in range(n)]; most, mean = np.array([x.max() for x in g]), np.array([x.mean() for x in g])
    say(most[-1] <= most[:-1].max() and mean[-1] <= mean[:-1].max(), f'from the last frame to the first: farthest point {most[-1]:.3f} m, all points {mean[-1]:.3f} m; between others up to {most[:-1].max():.3f} and {mean[:-1].max():.3f} m')
    say(max(raw) < 1e-3, f'normals of length 1 within {max(raw):.1e}')
    for q, name in enumerate(('at the frames', 'half way between two frames')): a = np.array(ang[q]); say(a[:, 0].max() < ANGLE, f'normals fit the moved cloth within {a[:, 0].max():.1f} degrees {name} (under {ANGLE:.0f}; 999 of 1000 within {a[:, 1].max():.1f}; {int(a[:, 2].sum())} of {len(P)*n:,} over)')
    if not old: said = really(kind, A, B, k); say(said is None or said[0] < .002 and said[1] < .5, 'wave.hlsl itself: ' + ('not run, no g++ here' if said is None else f'run as it stands, its offset within {said[0]*1000:.2f} mm and its normal within {said[1]:.2f} degrees of what is judged here'))
    return bad


def really(kind, A, B, k):
    """Runs the text of wave.hlsl (kit/hlsl.py) at 4,000 places and moments and compares it with sheet.py."""
    import shutil, hlsl
    if not shutil.which('g++'): return None
    r = np.random.default_rng(7); q = r.random((4000, 4)); q[:, 2] *= 3*k['loop']; q[:8, :2] = [(0, 0), (1, 1), (0, 1), (1, 0)]*2; q = q.astype(np.float32); parts = open(os.path.join(here, 'wave.hlsl')).read().split('// ====')[1:]; take = lambda word: '\n'.join(next(p for p in parts if p.startswith(' ' + word)).split('\n')[1:]); say = '#define FLAG_SMALL ' + str(int(kind == 'small')); sign = np.array([1, -1, 1])
    inputs = [('UV1', 2), ('T', 1), ('Phase', 1)]; o = hlsl.run(take('OFFSET'), inputs, q, {'Offset': A}, say)*sign/100; n = hlsl.run(take('NORMAL'), inputs, q, {'Normals': B}, say)*sign; q = q.astype(float); O = np.array([sheet.offset(A, x[:2], x[2], x[3], k) for x in q]); N = np.array([sheet.normal(B, x[:2], x[2], x[3], k) for x in q])
    return np.linalg.norm(o - O, axis=1).max(), np.degrees(np.arccos(np.clip((n*N).sum(1), -1, 1))).max()


if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; o = dict(x.split('=', 1) for x in a if '=' in x); bad = [main(k, o[k], 'old' in a, o.get(k + 'full')) for k in ('great', 'small') if k in o]; assert bad, 'great=<file> or small=<file>'; print('all good' if not sum(bad) else f'{sum(bad)} BAD'); sys.stdout.flush(); os._exit(1 if sum(bad) else 0)
