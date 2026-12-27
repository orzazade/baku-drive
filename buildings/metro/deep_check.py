"""What the checks of Sahil and İçərişəhər add to check.py: does the way in meet the map, does the light and the art hang where it belongs, are the pictures within reach sharp enough.
Each function gives back a list of (where, what is wrong). `Station` puts the pieces together once; it is made from what check.py hands to conf['more']."""
import os, json, math, struct
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)); KX, KY = 111320*math.cos(math.radians(40.40)), 111050.          # metres per degree, as in metro-list/make.py


def turned(P, e): a = math.radians(e.get('turn', 0)); c, s = math.cos(a), math.sin(a); return P@np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]) + [e['x'], e['y'], e['z']]


class Station:
    def __init__(s, M, st, mats, level):
        """level: only pieces near this height are put together."""
        V, F, s.mat, s.name, k = [], [], [], [], 0
        for e in st['pieces']:
            if e['name'] not in M or abs(e['z'] - level) > 4: continue
            P, _, f, m = M[e['name']]; V.append(turned(P, e)); F.append(f + k); k += len(P); s.mat += [mats[i] for i in m]; s.name += [e['name']]*len(f)
        s.tree = BVHTree.FromPolygons(np.concatenate(V).tolist(), np.concatenate(F).tolist())
    def look(s, eye, d, far=30.):
        """Material, piece and distance of what one sees from eye along d."""
        p, n, i, t = s.tree.ray_cast(Vector(eye), Vector(d).normalized(), far); return ('nothing', '', far) if p is None else (s.mat[i], s.name[i], t)


def runs(xs, on):
    """Where along xs `on` is true: [(from, to)]."""
    out = []; a = None
    for x, q in zip(xs, on):
        if q and a is None: a = x
        if not q and a is not None: out.append((a, x)); a = None
    return out + ([(a, xs[-1])] if a is not None else [])


def way_in(st, streets):
    """The way from the street: doors on their places of the map (streets: {door: number of the node}), depth, direction and number of escalators as metro-list has them."""
    L = next(s for s in json.load(open(os.path.join(HERE, '..', 'metro-list', 'stations.json')))['stations'] if s['name'] == st['name']); D = {d['name']: d for d in st['doors']}; m = st['map']; r = math.radians(m['turn']); u, v = np.array([math.sin(r), math.cos(r)]), np.array([-math.cos(r), math.sin(r)]); bad = []
    at = lambda x, y: np.array([m['lon']*KX, m['lat']*KY]) + u*x + v*y; ll = lambda q: np.array([q['lon']*KX, q['lat']*KY]); P = {p['id']: p for p in L['ways_in']['points']}; N = {e['osm_node']: e for e in L['entrances']}
    for k, n in streets.items():
        d = float(np.linalg.norm(at(D[k]['x'], D[k]['y']) - ll(N[n])))
        if d > .5: bad.append(('way in', f"door {k} lies {d:.1f} m from the entrance {n} on the map"))
        if abs(D[k]['z'] - st['rise']) > .02: bad.append(('way in', f'door {k} is not level with the street'))
    if abs(st['rise'] - L['depth']['value']) > 1.5: bad.append(('way in', f"the hall upstairs lies {st['rise']:.1f} m over the platform, metro-list says {L['depth']['value']}"))
    d = float(np.linalg.norm(at(st['length']/2, 0) - ll(L['platform_middle'])))
    if d > 1.: bad.append(('way in', f'the middle of the platform lies {d:.1f} m from where metro-list has it'))
    w = ll(P['foot-A']) - ll(P['down-A']); q = at(D['escalators foot']['x'], D['escalators foot']['y']) - at(D['escalators top']['x'], D['escalators top']['y']); c = float(w@q/np.linalg.norm(w)/np.linalg.norm(q))
    if c < math.cos(math.radians(2)): bad.append(('way in', f'the escalators go down {math.degrees(math.acos(max(-1, min(1, c)))):.0f} degrees away from the direction in metro-list'))
    n = next(l['count'] for l in L['ways_in']['links'] if l['kind'] == 'escalator')
    if len(st['escalators']) != n: bad.append(('way in', f"{len(st['escalators'])} escalators, metro-list has {n}"))
    return bad


def sharp(path, names, high=2.2, least=250, small=.02, blur=1.):
    """Pixels per metre on every face with a picture that one can walk up to: names: {piece: height of its foot}. blur: factor for spoil=."""
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; doc = json.loads(b[20:20 + n]); blob = b[28 + n:]; bad = []; low = (1e9, '')
    def get(i): a = doc['accessors'][i]; v = doc['bufferViews'][a['bufferView']]; w = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]; return np.frombuffer(blob, {5125: '<u4', 5123: '<u2', 5126: '<f4', 5121: 'u1'}[a['componentType']], a['count']*w, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, w).astype(float)
    def size(m):
        t = doc['materials'][m]['pbrMetallicRoughness'].get('baseColorTexture')
        if t is None: return None
        v = doc['bufferViews'][doc['images'][doc['textures'][t['index']]['source']]['bufferView']]; import check as kit; return kit.measure(blob[v['byteOffset']:][:v['byteLength']])[:2]
    sizes = [size(i) for i in range(len(doc['materials']))]
    for node in doc['nodes']:
        if node['name'] not in names: continue
        for p in doc['meshes'][node['mesh']]['primitives']:
            m = doc['materials'][p['material']]['name']; wh = sizes[p['material']]
            if wh is None or m in ('Paint', 'Concrete', 'Metal') or 'TEXCOORD_0' not in p['attributes']: continue          # those have hardly any drawing
            P, T, F = get(p['attributes']['POSITION'])[:, [0, 2, 1]], get(p['attributes']['TEXCOORD_0']), get(p['indices']).reshape(-1, 3).astype(int); q, t = P[F], T[F]*wh; A = np.linalg.norm(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]), axis=1); u, v = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]; U = np.abs(u[:, 0]*v[:, 1] - u[:, 1]*v[:, 0]); z = q[:, :, 2].min(1) + names[node['name']]; on = (A/2 > small) & (z < high) & (z > -.05) & (U > 1e-6)
            if not on.any(): continue
            d = np.sqrt(U[on]/A[on])*blur; low = min(low, (float(d.min()), f"{node['name']} {m}"))
            if d.min() < least: bad.append((node['name'], f'{m}: only {d.min():.0f} pixels to the metre within reach, {least} wanted'))
    print(f'least sharp within reach: {low[1]}, {low[0]:.0f} pixels to the metre'); return bad


def floors(M, st):
    """For sharp(): every kind of piece with the height of its foot over the floor it belongs to."""
    out = {}
    for e in st['pieces']: z = e['z'] - (st['rise'] if e['z'] > st['rise']/2 else 0.); out[e['name']] = min(z, out.get(e['name'], 99.))
    return {k: z for k, z in out.items() if abs(z) < 3}


# ---- mistakes for spoil=, planted in memory only
def swap_streets(M, T, st, mats): a, b = [d for d in st['doors'] if d['name'].startswith('street')]; a['name'], b['name'] = b['name'], a['name']
def turn_round(M, T, st, mats): st['map']['turn'] = (st['map']['turn'] + 180) % 360
def paint(piece, mat, to='Paint', where=None):
    """All faces of `mat` of one piece (those where `where(corners)` is true) get another material."""
    def f(M, T, st, mats): q = M[piece]; on = np.array([mats[i] == mat for i in q[3]]); on = on & where(q[0][q[2]]) if where else on; q[3] = np.where(on, mats.index(to), q[3])
    return f
