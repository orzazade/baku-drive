"""Are the pieces good enough for the game? Stops with 1 if anything is wrong.
nice blender -b --factory-startup --python-exit-code 1 -P tunnels/check.py -- <dir>/Tunnels.glb [only=WallPanelA] [spoil=hole|end|origin|heavy|flip]

Table    pieces.json and the file hold the same pieces, with the same sizes and numbers of triangles.
Limits   triangles and materials of each piece, picture size, triangles without a size.
Origin   lengths run from -L/2 to L/2, walls stand with their face at y = 0 and the road at z = 0, ceilings hang from z = 0.
Ends     both ends of a length, and of every length that may follow it, have the same corners, the same place in the picture, the same shade.
Edges    an edge with one face only, that somebody can see. Eyes stand where people and cars get to.
Backs    looks from the same eyes that end on the back of a face.
Twins    two faces in one plane on top of each other flicker.
Hit      the boxes for cars lie within the piece and leave the road free.
Places   places.json names pieces that exist, inside the map, and says where each fact comes from.
spoil= breaks one piece on purpose, to show that the check sees it."""
import json, os, struct, sys, time
import numpy as np
import importlib.util
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'kit')]; _s = importlib.util.spec_from_file_location('kit_check', os.path.join(HERE, '..', 'kit', 'check.py')); kit = importlib.util.module_from_spec(_s); _s.loader.exec_module(kit); measure = kit.measure
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def read(path):
    """name -> list of (material, corners, normals, picture places, colours, triangles)."""
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; doc = json.loads(b[20:20 + n]); blob = b[28 + n:]
    def get(i):
        a = doc['accessors'][i]; v = doc['bufferViews'][a['bufferView']]; w = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]; return np.frombuffer(blob, {5125: '<u4', 5126: '<f4', 5121: 'u1'}[a['componentType']], a['count']*w, v.get('byteOffset', 0)).reshape(-1, w)
    turn = lambda a: np.stack([a[:, 0], -a[:, 2], a[:, 1]], 1).astype(float); out = {}
    for m in doc['meshes']:
        out[m['name']] = [(doc['materials'][p['material']]['name'], turn(get(p['attributes']['POSITION'])), turn(get(p['attributes']['NORMAL'])), get(p['attributes']['TEXCOORD_0']).astype(float)*(1, -1) + (0, 1), get(p['attributes']['COLOR_0']).astype(float), get(p['indices']).reshape(-1, 3).astype(np.int64)) for p in m['primitives']]
    pics = [(i['name'], *measure(blob[doc['bufferViews'][i['bufferView']]['byteOffset']:][:doc['bufferViews'][i['bufferView']]['byteLength']])) for i in doc['images']]; return out, pics, doc, len(b)


def join(parts):
    P, F, N, k = [], [], [], 0
    for _, v, n, _, _, f in parts: P.append(v); F.append(f + k); k += len(v)
    P, F = np.concatenate(P), np.concatenate(F); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); l = np.linalg.norm(g, axis=1); return P, F, g/np.maximum(l, 1e-12)[:, None], l/2


def eyes(name, t):
    """Where people and cars get to, and the box they look into."""
    k, lo, hi = t['kind'], np.array(t['box'][0]), np.array(t['box'][1]); r = lambda *a: [tuple(map(float, x)) for x in np.array(np.meshgrid(*a)).reshape(len(a), -1).T]
    if k == 'wall': return r((-6, -1.5, 0, 2, 7), (-7, -3, -1.9), (.6, 1.3, 2.6, 4)), (lo*(1, 1, 0) + (0, 0, .02), hi)
    if k in ('ceiling', 'hang'): return r((-9, -3, 0, 2, 8), (-6, -2, 1, 5), (-4.6, -3.9, -2.4)) if k == 'hang' else r((-9, -3, 0, 2, 8), (-.4*t['wide'], -1.5, 2, .4*t['wide']), (-4.6, -3.9, -2.4)), (lo*(1, 1, 1), hi*(1, 1, 0) + (0, 0, .4 if k == 'ceiling' else 0))
    if k == 'sign': return r((-5, 0, 4), (-20, -7, 5, 15), (-4, -2)), (lo, hi)
    if k == 'middle': return r((-6, -1.5, 0, 2, 7), (-7, -3, 3, 7), (.6, 1.3, 2.6, 4)), (lo*(1, 1, 0) + (0, 0, .02), hi)
    if k == 'gate': return r((-6, 0, 5), (-30, -8, 5, 20), (1.2, 3, 8)), (lo*(1, 1, 0) + (0, 0, .02), hi)
    if k == 'wing': return r((-8, -1, 0, 3, 9), (-9, -3, -1), (.6, 1.5, 4, 9)) + r((-3, 2), (3, 6), (4.6, 7)), (lo*(1, 1, 0) + (0, 0, .02), hi)
    if k == 'rail': return r((-8, 0, 7), (-9, -3, 3, 8), (-5, -2, 1.6, 4)), (lo*(1, 1, 0) + (0, 0, .02), hi)
    if name == 'PortalGap': return r((-9, -2, 4), (-30, -5), (1.2, 3, 12)), (lo*(1, 1, 0) + (0, 0, .02), hi)
    if k == 'portal': w = hi[0]; return r((-.8*w, -.4*w, .1*w, .7*w), (-40, -12, -4), (1.2, 3, 12)) + r((-.45*w, .4*w), (.5,), (1.2, 3)) + r((-w, .3*w), (6, 20), (7.8, 11)), (lo*(1, 1, 0) + (0, 0, .02), hi)
    if k == 'stairs': return r((-10, -5, 0, 6, 11), (-9, -3, 3, 9), (1.6, 4, 12)) + r((-3, 0), (-.6, .5), (1.2, 1.7)) + [(3.4, 0, -2), (3.5, .4, -1.9), (5, 0, -2), (-2, 0, .3)], (lo*(1, 1, 0) + (0, 0, -3.55), hi)


def around(k, t):
    """What always lies beside a piece in the game, as plain sheets: they only hide, they are not judged."""
    lo, hi = t['box']; kind = t['kind']; Q = []; far = 60.
    flat = lambda x0, x1, y0, y1, z: Q.append([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]); along = lambda x0, x1, y, z0, z1: Q.append([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]); across = lambda x, y0, y1, z0, z1: Q.append([(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)])
    if k == 'RampFoot' or k[:4] in ('EndW', 'EndB', 'EndL') and kind == 'wall':
        along(-far, far, .001, -.3, 3.)
        if k != 'RampFoot': across((-1.001 if k.endswith('Right') else 1.001), -1.4, 0, -.3, hi[2])
    elif kind == 'wall': flat(-far, far, -12, .3, 5.2)
    elif kind == 'middle': flat(-far, far, -12, 12, 5.2)
    elif kind == 'ceiling': [along(-far, far, s*t['wide']/2, -5.2, .05) for s in (-1, 1)]
    elif kind in ('hang', 'sign'): flat(-far, far, -12, 12, 0.)
    elif kind == 'wing': flat(-far, far, .39, far, hi[2] - .1)
    elif kind == 'rail': flat(-far, far, -.6, .6, -.001)
    elif kind == 'stairs': a, b, c, d = -4.2, 4.4, -1.25, 1.25; flat(-far, a, -far, far, -.001); flat(b, far, -far, far, -.001); flat(a, b, -far, c, -.001); flat(a, b, d, far, -.001)
    elif kind == 'portal':
        w, g = t.get('wide', 0)/2, t.get('twin', 0)/2; e = hi[0] if k == 'PortalGap' else (w + .6 if not g else g + 2*w + .6); flat(-far, far, .44, far, 5.95)
        for s in (-1, 1):
            across(s*(e + .001), -40, 0., -3, 6.); along(s*e, s*far, .5, -3, 5.95)
            if k != 'PortalGap': [across(s*x, .99, 40, 0, 5.2) for x in ((w,) if not g else (g, g + 2*w))]
        if k != 'PortalGap': flat(-e, e, .99, 40, 5.2)
        else: [across(s*.501, .0, 1., -3, 7.) for s in (-1, 1)]
    return Q


PAINTS = [q for k, q in __import__('textures').SPOTS.items() if k in ('steel', 'dark', 'red', 'orange', 'white', 'zinc', 'bronze')]


def ends(parts, x):
    """What lies on the plane x: corners with their material, place in the picture and shade."""
    out = set()
    for m, v, n, uv, c, f in parts:
        used = np.unique(f); on = used[np.abs(v[used, 0] - x) < 1e-4]
        for i in on:
            if abs(n[i, 0]) > .5: continue          # looks along the road: not part of the run
            a = tuple(np.round(((uv[i] + 1e-4) % 1)*250).astype(int)); a = (0, 0) if m == 'Fittings' and any(q[0] <= uv[i][0]*1024 <= q[2] and q[1] <= uv[i][1]*1024 <= q[3] for q in PAINTS) or m[:4] in ('Glow', 'Glas') else a; out.add((m, *np.round(v[i, 1:]*1000).astype(int), *np.round(n[i, 1:]*20).astype(int), *a, *np.round(c[i]/3).astype(int)))
    return out


def near(a, b):
    """Corners of a without a partner in b; a step of one in rounding is no difference."""
    if not a: return []
    names = sorted({q[0] for q in a | b}); A, B = (np.array([[names.index(q[0])*999, *q[1:]] for q in s]) for s in (a, b)); wrap = lambda d: np.minimum(d, 250 - d); bad = []
    for q in A:
        if not len(B): bad.append(tuple(q)); continue
        d = np.abs(B - q); d[:, 5:7] = wrap(d[:, 5:7]); d[:, 5:7] = np.maximum(d[:, 5:7] - 1, 0)
        if d.max(1).min() > 1: bad.append((names[q[0]//999], *q[1:].tolist()))
    return bad


def main():
    a = sys.argv[sys.argv.index('--') + 1:]; opt = dict(x.split('=', 1) for x in a if '=' in x); path = [x for x in a if '=' not in x][0]; t0 = time.time(); failed, fine = [], 0
    def say(ok, what, where=()):
        nonlocal fine
        if ok: fine += 1; return
        failed.append(what); print('FAIL', what, flush=True); [print('       ', w) for w in list(where)[:int(opt.get('list', 6))]]
    M, pics, doc, size = read(path); T = json.load(open(opt.get('table', os.path.join(HERE, 'pieces.json')))); spoil = opt.get('spoil')
    if spoil:                                       # deliberate mistakes
        k = opt.get('only', 'WallPanelA'); m, v, n, uv, c, f = M[k][0]; v = v.copy(); print('on purpose:', spoil, 'in', k)
        if spoil == 'hole': big = np.argsort(-np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1)); f = np.delete(f, big[0], 0)
        if spoil == 'end': v[np.abs(v[:, 0] - T[k]['length']/2) < 1e-4, 2] += .02
        if spoil == 'origin': v[:, 1] += .1
        if spoil == 'heavy': f = np.concatenate([f]*8)
        if spoil == 'flip': f = f.copy(); f[len(f)//2] = f[len(f)//2][::-1]
        M[k][0] = (m, v, n, uv, c, f)
    say(set(M) == set(T), 'pieces.json and the file name different pieces', sorted(set(M) ^ set(T))); say(len(pics) and all(0 < max(w, h) <= 1024 for _, w, h in pics), 'a picture is larger than 1024', pics); say(size < 60e6, f'{size/1e6:.1f} MB'); say(not doc.get('extensionsRequired'), 'needs an extension')
    seen_edges = looks = spots = 0
    for k, t in T.items():
        if 'only' in opt and k != opt['only'] or k not in M: continue
        parts = M[k]; P, F, N, A = join(parts); L = t['length']; n = len(F); used = P[np.unique(F)]; lo, hi = used.min(0), used.max(0)
        say(n <= t['limit'], f'{k}: {n} triangles (at most {t["limit"]})'); say(n == t['triangles'], f'{k}: pieces.json says {t["triangles"]} triangles, the file has {n}'); say(len(parts) <= 3, f'{k}: {len(parts)} materials (at most 3)'); say(A.min() > 1e-7, f'{k}: {(A <= 1e-7).sum()} triangles without a size'); say(np.abs(np.array([lo, hi]) - np.array(t['box'])).max() < .002, f'{k}: size differs from pieces.json')
        worst = min(float((q[2][q[5]]*np.cross(q[1][q[5][:, 1]] - q[1][q[5][:, 0]], q[1][q[5][:, 2]] - q[1][q[5][:, 0]])[:, None]).sum(2).min()) for q in parts); say(worst > 0, f'{k}: a normal looks into the piece')
        # origin
        kind = t['kind']
        if L and kind != 'portal' and not t.get('alone'): say(abs(lo[0] + L/2) < .001 and abs(hi[0] - L/2) < .001, f'{k}: runs from {lo[0]:.3f} to {hi[0]:.3f}, not from {-L/2} to {L/2}')
        elif not L and kind != 'stairs': say(abs(lo[0] + hi[0]) < .02, f'{k}: the middle lies at x {(lo[0] + hi[0])/2:.3f}')
        if kind == 'wall' and k[:4] == 'Wall': face = used[(used[:, 2] > 1.5) & (used[:, 2] < 4) & (np.abs(np.abs(used[:, 0]) - L/2) < .01)]; say(len(face) == 0 or -.06 < face[:, 1].min() < .04 or 'Columns' in k, f'{k}: its face is not at y = 0'); say(-.31 < lo[2] < -.29 and 5.2 < hi[2] < 5.3, f'{k}: stands from z {lo[2]:.2f} to {hi[2]:.2f}')
        if kind == 'ceiling': say(abs(lo[2]) < .001 and hi[2] < .7, f'{k}: hangs {lo[2]:.3f} from the roof line'); say(abs(hi[1] - t['wide']/2 - .3) < .001, f'{k}: does not reach 0.3 m into the walls')
        if kind in ('hang', 'sign'): say(lo[2] > -.70, f'{k}: hangs down to {lo[2]:.2f}, less than 4.5 m stay free')
        if kind in ('stairs', 'portal', 'wing'): say(lo[2] <= -2.99, f'{k}: does not go 3 m into the ground')
        # ends
        if L and kind != 'portal' and not t.get('alone') and k[:3] != 'End':
            right, left = ends(parts, L/2), ends(parts, -L/2); nxt = t.get('follow'); other = ends(M[nxt], -L/2) if nxt else left; bad = near(right, other) + near(other, right); say(right and not bad, f'{k}: {len(bad)} corners at its end do not meet the next length', bad)
            before = t.get('like') or t.get('after')
            if before: q = ends(M[before], L/2); bad = near(left, q) + near(q, left); say(not bad, f'{k}: {len(bad)} corners at its start do not meet {before}', bad)
        # what the eyes see: the piece between two of its kind
        V, G, B = [P], [F], [N]
        if L and not t.get('alone') and k[:3] != 'End' and kind != 'portal':
            for s in (-1, 1): V.append(P + (s*L, 0, 0)); G.append(F + len(P)*len(G)); B.append(N)
        for q in around(k, t): m = sum(len(v) for v in V); V.append(np.array(q, float)); G.append(np.array([(0, 1, 2), (0, 2, 3)]) + m); B.append(np.zeros((2, 3)))
        Q, H, B = np.concatenate(V), np.concatenate(G), np.concatenate(B); tree = BVHTree.FromPolygons(Q.tolist(), H.tolist(), all_triangles=True); E, box = eyes(k, t); E = [Vector(e) for e in E]
        key = np.round(P*2000).astype(np.int64); _, w = np.unique(key, axis=0, return_inverse=True); w = w.ravel(); e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); own = np.tile(np.arange(n), 3); s = np.sort(w[e], 1); _, inv, c = np.unique(s[:, 0]*(w.max() + 1) + s[:, 1], return_inverse=True, return_counts=True); alone = c[inv.ravel()] == 1; bad = []
        for (i, j), o in zip(e[alone], own[alone]):
            a, b = P[i], P[j]
            if L and not t.get('alone') and abs(a[0] - b[0]) < 1e-4 and abs(abs(a[0]) - L/2) < 1e-4: continue       # an end, seen under 'ends'
            seen_edges += 1; m = (a + b)/2; third = P[[x for x in F[o] if x not in (i, j)][0]] if len(set(F[o])) == 3 else m; d = (b - a)/max(np.linalg.norm(b - a), 1e-9); away = m - third; away -= (away@d)*d; away /= max(np.linalg.norm(away), 1e-9); shut = 0
            for u in (.1, .5, .9):
                p = a + (b - a)*u; shut += any(x != o and (x >= len(H) - 2*len(around(k, t)) or not set(w[H[x] % len(P)]) >= {w[i], w[j]}) and abs(B[x]@N[o]) < 2 for _, _, x, _ in tree.find_nearest_range(Vector(p), .016))
            if shut == 3: continue                  # lies on another face
            p = Vector(m + away*.004 + N[o]*.001)
            for v in E:
                d = v - p; l = d.length
                if box[0][0] - .01 <= m[0] <= box[1][0] + .01 and m[2] >= box[0][2] - .01 and tree.ray_cast(p, d/l, l)[0] is None:
                    q, nn, x, far = tree.ray_cast(p, -d/l, 30.)          # behind the edge: the back of a face, or nothing at all
                    if x is None or nn.dot(-d) > 0: bad.append((np.round(a, 2).tolist(), np.round(b, 2).tolist(), 'from', tuple(round(z, 1) for z in v))); break
        say(not bad, f'{k}: {len(bad)} open edges in sight', bad)
        r = np.random.default_rng(3); bad = []; m = max(30, 2400//len(E)); lo_, hi_ = np.array(box[0]), np.array(box[1])
        for v in E:
            for q in lo_ + r.random((m, 3))*(hi_ - lo_):
                d = (Vector(q) - v).normalized(); p, nn, x, _ = tree.ray_cast(v, d)
                if x is None or x >= n: continue
                looks += 1
                if nn.dot(d) > .01 and not any(B[y]@np.array(d) < -.005 for _, _, y, _ in tree.find_nearest_range(p, .003)): bad.append((tuple(round(z, 2) for z in p), 'from', tuple(round(z, 1) for z in v)))
        say(not bad, f'{k}: {len(bad)} looks end on the back of a face', bad)
        pick = r.choice(n, 700, p=A/A.sum()); u = r.random((700, 2)); u = np.where(u.sum(1)[:, None] > 1, 1 - u, u); S = P[F[pick, 0]] + u[:, :1]*(P[F[pick, 1]] - P[F[pick, 0]]) + u[:, 1:]*(P[F[pick, 2]] - P[F[pick, 0]]); bad = []
        for i, q in zip(pick, S):
            spots += 1; o = Vector(q + N[i]*.002)
            for _, _, x, far in tree.find_nearest_range(Vector(q), .0015):
                if x < n and x != i and B[x]@N[i] > .999 and far < .0015 and all(np.dot(np.cross(P[F[x][(z + 1) % 3]] - P[F[x][z]], q - P[F[x][z]]), N[x]) > 1e-5 for z in range(3)) and any(tree.ray_cast(o, (v - o).normalized(), (v - o).length)[0] is None for v in E): bad.append(np.round(q, 2).tolist()); break
        say(not bad, f'{k}: {len(bad)} spots lie on two faces in one plane', bad)
        for h in t['hit'] or []:
            c, z = np.array(h['middle']), np.array(h['size'])/2; say((c - z >= lo - .55).all() and (c + z <= hi + .55).all() and z.min() > 0, f'{k}: a box to hit sticks out', [h])
            if kind == 'portal' and t.get('wide') and not t.get('twin'): say(abs(c[0]) - z[0] >= t['wide']/2 - .01 or c[2] - z[2] >= 5.19, f'{k}: a box to hit stands in the road', [h])
    f = os.path.join(HERE, 'places.json')
    if os.path.exists(f) and 'only' not in opt:
        R = json.load(open(f)); names = lambda e: [e[q] for q in ('portal', 'portal_end', 'wall', 'wall_left', 'ceiling', 'wing', 'middle', 'piece', 'lamp_piece') if e.get(q)]
        for e in R:
            who = f"{e.get('name', '?')} {e.get('at')}"; say(all(q in T for q in names(e)) and names(e), f'{who}: names a piece that does not exist', names(e)); say(e.get('sure') in ('photo', 'likely', 'guess'), f'{who}: how sure?'); say(bool(e.get('from')) and (e['sure'] != 'photo' or e['from'].startswith('http')), f'{who}: no source'); say(all(40.33 <= q[0] <= 40.47 and 49.75 <= q[1] <= 50.05 for q in (e['at'], *([e['to']] if 'to' in e else []))), f'{who}: outside the map')
        print(len(R), 'places,', sum(e['sure'] == 'photo' for e in R), 'from photos')
    print(f'{len(T)} pieces, {seen_edges:,} free edges, {looks:,} looks, {spots:,} spots, {fine:,} checks passed'); print(f"{'FAILED: ' + str(len(failed)) + ' checks' if failed else 'ALL GOOD'} in {time.time() - t0:.0f} s"); sys.stdout.flush()
    if failed: sys.exit(1)


if __name__ == '__main__': main()
