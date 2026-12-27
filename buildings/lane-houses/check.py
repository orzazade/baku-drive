"""Is a house of the lanes good enough for the game? The checks are in ../kit/check.py; the numbers of each house are in sizes.json (written once with `measure`, so a later change that moves a wall is seen).
nice blender -b --factory-startup --python-exit-code 1 -P check.py -- <Name.glb> hit=<NameHit.glb>
A house carries no pictures (they are in LaneKit.glb); here it must name only materials LaneKit has, stay under 90,000 triangles and 8 MB."""
import sys, os, json
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(here), 'kit')]
import check
KIT = {'HeroStone', 'HeroPave', 'HeroRough', 'HeroWood', 'HeroPane', 'HeroCarpet', 'HeroIron', 'HeroDark', 'HeroPlain', 'HeroCoat', 'HeroLamp'}
a = sys.argv[sys.argv.index('--') + 1:]; glb = [x for x in a if x.endswith('.glb') and '=' not in x][0]; name = os.path.splitext(os.path.basename(glb))[0]; table = os.path.join(here, 'sizes.json'); S = json.load(open(table)) if os.path.exists(table) else {}
read = check.read
def read_bare(f):
    P, F, M, names, doc, pictures, size = read(f); return P, F, M, names, doc, pictures or [('those of LaneKit.glb', 2048, 2048)], size
check.read = read_bare; fine = check.places; check.places = (lambda P, n: [f'        {np.round(q, 2).tolist()}' for q in np.asarray(P)[:n]]) if 'fine' in a else fine; sys.argv = [x for x in sys.argv if x != 'fine']; P, F, M, names, doc, pictures, size = read(glb); lo, hi = P.min(0), P.max(0)
if name == 'LaneKit': ok = set(names) == KIT and len(pictures) > 0; print('ok  ' if ok else 'FAIL', len(names), 'materials,', len(pictures), 'pictures,', round(size/1e6, 1), 'MB'); print('ALL GOOD' if ok else 'FAILED'); sys.exit(not ok)
HEIGHTS = {'all heights': (-1e9, 1e9), 'upper half': (float((lo[2] + hi[2])/2) if name not in S else S[name]['half'], 1e9)}
if 'measure' in a:
    f = {}
    for k, (z0, z1) in HEIGHTS.items(): q = P[(P[:, 2] > z0) & (P[:, 2] < z1)]; f[k] = [round(float(v), 3) for v in (q[:, 0].min(), q[:, 0].max(), q[:, 1].min(), q[:, 1].max())]
    out = dict(half=round(HEIGHTS['upper half'][0], 2), lines=f); t = os.path.join(here, 'sizes.json'); import fcntl
    with open(t, 'a+') as h: fcntl.flock(h, fcntl.LOCK_EX); h.seek(0); S = json.loads(h.read() or '{}'); S[name] = out; h.seek(0); h.truncate(); json.dump(dict(sorted(S.items())), h, indent=0)
    HEIGHTS['upper half'] = (S[name]['half'], 1e9); sys.argv = [x for x in sys.argv if x != 'measure']
c = (lo + hi)/2; r = float(np.hypot(*(hi - lo)[:2])/2); EYES = [(c[0] + (r + d)*np.cos(t), c[1] + (r + d)*np.sin(t), z) for d, z, n in ((3., 1.7, 14), (12., 1.7, 9), (20., 24., 8)) for t in np.arange(n)*2*np.pi/n + d*.1]
n = 24; X, Y = np.meshgrid(np.linspace(lo[0] - 40, hi[0] + 40, n), np.linspace(lo[1] - 40, hi[1] + 40, n)); i = (np.arange(n - 1)[:, None]*n + np.arange(n - 1)).ravel(); LAND = np.stack([X.ravel(), Y.ravel(), X.ravel()*0], 1), np.concatenate([np.stack([i, i + 1, i + n + 1], 1), np.stack([i, i + n + 1, i + n], 1)])
def more(say, P, F, M, names, N): say(set(names) <= KIT, f'only materials of LaneKit {sorted(set(names) - KIT) or ""}'); say(len(F) <= 90000, f'{len(F):,} triangles (a house: at most 90,000)'); say(size <= 8e6, f'{size/1e6:.1f} MB (a house: at most 8)')
if __name__ == '__main__': check.main(S.get(name, {}).get('lines', {k: (0, 0, 0, 0) for k in HEIGHTS}), HEIGHTS, EYES, ((lo[0], lo[1], .2), tuple(hi)), solid=('HeroStone', 'HeroRough', 'HeroCoat'), hull_slack=1.7, ground=LAND, more=more)
