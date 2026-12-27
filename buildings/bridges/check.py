"""Reads Bridges.glb back from the disk and measures all that the map program and the game rely on. Ends with 0 only when all is right.

blender -b --factory-startup --python-exit-code 1 -P check.py -- <dir>/Bridges.glb [same=<second build>.glb]
"""
import sys, json, struct
from pathlib import Path
from collections import Counter, defaultdict
import numpy as np

root = Path(__file__).resolve().parent
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
opt = dict(a.split('=', 1) for a in argv if '=' in a); path = Path(next((a for a in argv if '=' not in a), 'Bridges.glb'))
G = -3.                                     # what stands on the ground goes on three metres below it
# name: most triangles, length that repeats (or 0), lowest and highest corner that are wanted (None = free), in metres
WANT = {
    'EdgeWing': (200, 5, (-2.5, -.62, None), (2.5, None, 0)), 'EdgePanel': (200, 5, (-2.5, -.64, None), (2.5, None, 0)),
    **{k: (500, 5, (-2.5, 0, 0), (2.5, None, None)) for k in ('ParapetLace', 'ParapetLily', 'ParapetLoops', 'ParapetStar', 'ParapetPipe')},
    **{k: (200, 0, (None, None, 0), (None, None, None)) for k in ('ParapetEnd', 'ParapetEndCream')}, 'ParapetRamp': (100, 0, (-1.5, 0, 0), (1.5, None, .8)),
    'GirderBeam': (60, 5, (-2.5, -1, None), (2.5, 1, None)), 'GirderCross': (30, 0, (None, -.99, None), (None, .99, None)), 'BoxMiddle': (40, 5, (-2.5, -1, -1.6), (2.5, 1, None)),
    'PillarRound8': (900, 0, (None, -4, G), (None, 4, 6)), 'PillarRound12': (900, 0, (None, -6, G), (None, 6, 6)), 'PillarRound16': (1200, 0, (None, -8, G), (None, 8, 6)),
    'PillarSquare': (300, 0, (None, None, G), (None, None, 6)), 'PillarWall': (500, 0, (None, None, G), (None, None, 6)), 'PillarSlant': (300, 0, (None, -4, G), (None, 4, 6)), 'PillarFlare8': (700, 0, (None, -4.03, G), (None, 4.03, 6)), 'PillarFlare12': (700, 0, (None, -6.03, G), (None, 6.03, 6)),
    'AbutmentStone': (200, 4, (-2, None, G), (2, None, 6.18)), 'AbutmentConcrete': (260, 4, (-2, None, G), (2, None, 6.18)), 'AbutmentPier': (300, 0, (None, None, G), (None, None, None)), 'SlopePaving': (120, 4, (-2, None, None), (2, 0, 6)),
    'ExpansionJoint': (40, 1, (-.5, -.25, None), (.5, .25, None)),
    'FootSpan': (900, 5, (-2.5, -1.75, None), (2.5, 1.75, None)), 'FootSupport': (500, 0, (None, None, G), (None, None, None)), 'FootLanding': (1600, 0, (0, None, G), (5, None, None)), 'FootStair': (2200, 0, (0, None, G), (None, None, None)), 'FootLift': (700, 0, (None, None, G), (None, None, None)),
    'PylonKoroglu': (3000, 0, (None, None, G), (None, None, 93)),
}
bad = []


def need(ok, *text):
    if not ok: bad.append(' '.join(map(str, text))); print('WRONG', bad[-1], flush=True)
    return ok


data = path.read_bytes(); magic, version, total, size, kind = struct.unpack('<4sIII4s', data[:20])
need((magic, version, total, kind) == (b'glTF', 2, len(data), b'JSON'), 'head of the file'); doc = json.loads(data[20:20 + size]); blob = data[28 + size:]
need('extensionsRequired' not in doc, 'needs an extension'); sheet = json.loads((path.with_name('pieces.json')).read_text()); need(sheet == json.loads((root/'pieces.json').read_text()), 'pieces.json beside the .glb is not the one in the repo')
names = [n['name'] for n in doc['nodes']]; need(set(names) == set(WANT) == set(sheet) and len(names) == len(set(names)), 'names of the pieces', set(names) ^ set(WANT), set(names) ^ set(sheet))
need(all(not {'translation', 'rotation', 'scale', 'matrix'} & set(n) for n in doc['nodes']), 'a piece is moved by its node')
for im in doc['images']:
    v = doc['bufferViews'][im['bufferView']]; d = blob[v['byteOffset']:v['byteOffset'] + v['byteLength']]; w = h = 0
    if im['mimeType'] == 'image/png': w, h = struct.unpack('>II', d[16:24])
    else:
        k = 2
        while k < len(d):
            if d[k + 1] in (0xC0, 0xC1, 0xC2): h, w = struct.unpack('>HH', d[k + 5:k + 9]); break
            k += 2 + struct.unpack('>H', d[k + 2:k + 4])[0]
    need(0 < w <= 1024 and 0 < h <= 1024, im['name'], w, h, 'more than 1024 pixels')
mats = [m['name'] for m in doc['materials']]


def read(i):
    a = doc['accessors'][i]; v = doc['bufferViews'][a['bufferView']]; t = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}[a['componentType']]; k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
    x = np.frombuffer(blob, t, a['count']*k, v['byteOffset']).reshape(-1, k).astype(float); return x/np.iinfo(t).max if a.get('normalized') else x


back = lambda a: np.stack([a[:, 0], -a[:, 2], a[:, 1]], 1)
FIELDS = {}
sys.path.insert(0, str(root)); sys.dont_write_bytecode = True; import textures as T
for node in doc['nodes']:
    name = node['name']
    if name not in WANT: continue
    most, L, low, high = WANT[name]; prims = doc['meshes'][node['mesh']]['primitives']; P, N, U, C, F, M = [], [], [], [], [], []; o = 0
    for p in prims:
        a = p['attributes']; v = back(read(a['POSITION'])); f = read(p['indices']).astype(int).reshape(-1, 3); P.append(v); N.append(back(read(a['NORMAL']))); U.append(read(a['TEXCOORD_0'])); C.append(read(a['COLOR_0'])[:, :3]); F.append(f + o); M += [mats[p['material']]]*len(v); o += len(v)
    P, N, U, C, F, M = *map(np.concatenate, (P, N, U, C, F)), np.array(M); n = len(F)
    need(len(prims) <= 3, name, len(prims), 'materials, at most 3'); need(n <= most, name, n, 'triangles, at most', most); need(n == sheet[name]['triangles'], name, n, 'triangles, the table says', sheet[name]['triangles'])
    lo, hi = P.min(0), P.max(0)
    for k in range(3):
        for x, y, side in ((lo[k], low[k], 'low'), (hi[k], high[k], 'high')): need(y is None or abs(x - y) < .0015, name, 'origin or size:', side, 'xyz'[k], round(x, 3), 'and not', y)
    need(np.allclose([lo, hi], [sheet[name]['low'], sheet[name]['high']], atol=.002), name, 'box differs from the table'); need(bool(L) == bool(sheet[name]['repeats']), name, 'repeats')
    _, w = np.unique(np.round(P, 4), axis=0, return_inverse=True); w = w.ravel(); W = np.zeros((w.max() + 1, 3)); W[w] = P; f = w[F]
    a, b, c = P[F[:, 0]], P[F[:, 1]], P[F[:, 2]]; cr = np.cross(b - a, c - a); area = np.linalg.norm(cr, axis=1)/2; need(area.min() > 1e-7, name, 'a triangle without a size', area.min()); fn = cr/2/area[:, None]
    need(((N[F]*fn[:, None]).sum(2) > .2).all(), name, 'shading looks away from the face'); need(np.abs(np.linalg.norm(N, axis=1) - 1).max() < .01, name, 'length of the normals')
    e = Counter((int(x), int(y)) for t in f for x, y in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))); left = Counter(); 
    for (x, y), k in e.items():
        d = k - e.get((y, x), 0)
        if d > 0: left[(x, y)] = d
    ends = {-1: [], 1: []}; torn = 0
    for (x, y), d in left.items():
        s = [k for k in (-1, 1) if L and abs(W[x][0] - k*L/2) < 1e-4 and abs(W[y][0] - k*L/2) < 1e-4]
        if s: ends[s[0]] += [tuple(sorted((tuple(np.round(W[x][1:], 3)), tuple(np.round(W[y][1:], 3)))))]*d
        else: torn += d; where = W[x]
    need(torn == 0, name, torn, 'open edges, one at', np.round(where, 2) if torn else '')
    if L:
        need(sorted(ends[-1]) == sorted(ends[1]) and ends[1], name, 'the two ends have different outlines', len(ends[-1]), len(ends[1]))
        glass = (M == 'BridgeIron') & (((1 - U[:, 1]) < .12) | ((U[:, 0] > .699) & (1 - U[:, 1] > .47) & (1 - U[:, 1] < .74)))         # plain paint and glass have no pattern that must run on
        s = [Counter((M[i], *np.round(P[i, 1:], 3), *np.round(N[i], 1) + 0., *np.round(C[i], 2) + 0., *(() if glass[i] else np.round(U[i]*50) % 50)) for i in np.flatnonzero(np.abs(P[:, 0] - k*L/2) < 1e-4) if abs(N[i, 0]) < .5) for k in (-1, 1)]
        need(set(s[0]) == set(s[1]), name, 'pattern, paint or shading jumps from one length to the next:', len(set(s[0]) ^ set(s[1])), 'corners', *list(set(s[0]) ^ set(s[1]))[:2])
    # bodies that hang together must be full, not turned inside out
    up = np.arange(len(W))
    def find(x):
        while up[x] != x: up[x] = up[up[x]]; x = up[x]
        return x
    for t in f:
        for y in t[1:]: up[find(t[0])] = find(y)
    body = np.array([find(t[0]) for t in f]); m = (a + b + c)/3; vol = ((m[:, 1] - W[f[:, 0]][:, 1]*0)*cr[:, 1]/2 + m[:, 2]*cr[:, 2]/2)/2 if L else (m*cr).sum(1)/6
    for g in np.unique(body): need(vol[body == g].sum() > 0, name, 'a body turned inside out near', np.round(m[body == g].mean(0), 2))
    # two faces in one plane that look the same way flicker
    twin, at = 0, []; D = np.abs(m@fn.T - (a*fn).sum(1)[None]); pi, pj = np.nonzero((D < .0008) & (fn@fn.T > .999) & ~np.eye(n, dtype=bool))
    for i, j in zip(pi, pj):
        if min(np.cross(y - x, m[i] - x)@fn[j] for x, y in ((a[j], b[j]), (b[j], c[j]), (c[j], a[j]))) > 1e-6: twin += 1; at.append(tuple(np.round(m[i], 2).tolist()))
    need(twin == 0, name, twin, 'faces lie in one plane with others, near', *at[:6])
    for k in sheet[name]['hit']: need(all(k['size'][i] > 0 for i in range(3)) and all(k['middle'][i] - k['size'][i]/2 > lo[i] - .2 and k['middle'][i] + k['size'][i]/2 < hi[i] + .3 for i in range(3)), name, 'hit box outside the piece', k)
    if 'stretch' in sheet[name]: z0, z1 = sheet[name]['stretch']; need(not ((P[:, 2] > z0 + 1e-3) & (P[:, 2] < z1 - 1e-3)).any() or name.startswith(('Abut', 'Foot')), name, 'corners inside the part that is stretched'); need(not name.startswith('Pillar') or z1 - z0 >= 3, name, 'cannot be made as low as 3 m')
print(len(names), 'pieces', sum(v['triangles'] for v in sheet.values()), 'triangles', len(mats), 'materials', len(doc['images']), 'pictures', round(len(data)/1e6, 2), 'MB')

places = root/'places.json'
if places.exists():
    R = json.loads(places.read_text()); need(isinstance(R, list) and R, 'places.json is no list'); seen = set()
    for i, p in enumerate(R):
        t = f"place {i} {p.get('name')}"; foot = p.get('kind') == 'foot'
        need({'at', 'to', 'name', 'year', 'every', 'colour', 'sure', 'from'} | ({'span', 'support', 'landing', 'stair'} if foot else {'parapet', 'edge', 'underside', 'pillar'}) <= set(p), t, 'fields missing')
        need(all(40.2 < p[k][0] < 40.6 and 49.6 < p[k][1] < 50.2 and all(abs(x*1e5 - round(x*1e5)) < 1e-4 for x in p[k]) for k in ('at', 'to')), t, 'place'); need(p['sure'] in ('photo', 'likely', 'guess'), t, 'sure'); need(p['sure'] != 'photo' or str(p['from']).startswith('http'), t, 'photo without a page')
        need(all(p[k] is None or p[k] in WANT for k in ('parapet', 'edge', 'underside', 'pillar', 'abutment', 'span', 'support', 'landing', 'stair', 'lift', 'special') if k in p), t, 'unknown piece'); k = (*p['at'], *p['to']); need(k not in seen, t, 'twice'); seen.add(k)
        need(isinstance(p['colour'], str) and len(p['colour']) == 7 and int(p['colour'][1:], 16) >= 0, t, 'colour')
    print(len(R), 'places', dict(Counter(p['sure'] for p in R)))
if 'same' in opt: need(Path(opt['same']).read_bytes() == data, 'the two builds differ') and print('two builds, the same file')
print('all right' if not bad else f'{len(bad)} things wrong'); sys.stdout.flush()
if __name__ == '__main__' and bad: sys.exit(1)
