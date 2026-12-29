"""What the riding needs, checked. bends(): the pieces of tunnels.py can be bent and agree with track.json. station(): `tracks`, `waiting` and `benches` in a station.json fit the pieces that stand there. Both give back a list of (where, what is wrong)."""
import json, math, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(os.path.join(HERE, 'track.json'))) if os.path.exists(os.path.join(HERE, 'track.json')) else None
RAIL = -D['rail_top_under_platform'] if D else -1.1


def cut(P, x): return np.unique(np.round(P[np.abs(P[:, 0] - x) < 2e-4][:, 1:], 3), axis=0)
def apart(a, b): return max(max(np.hypot(*(b - c).T).min() for c in a), max(np.hypot(*(a - c).T).min() for c in b)) if len(a) and len(b) else 9.


def bends(M):
    out = []; L, step = D['bend']['length'], D['bend']['cut_every']
    for k in [k for k in M if k.endswith('Bend')]:
        P, N, F = M[k][:3]; t = P[F]; wide = (t[:, :, 0].max(1) - t[:, :, 0].min(1)).max()
        if wide > step + 1e-3: out.append((k, f'a face is {wide:.2f} m long, it cannot follow a curve'))
        d = apart(cut(P, 0.), cut(P, L))
        if d > 1e-3: out.append((k, f'its two ends differ by {d*1000:.0f} mm'))
        if abs(P[:, 0].min()) > 1e-3 or abs(P[:, 0].max() - L) > 1e-3: out.append((k, 'is not 10 m long'))
    for q in D['kinds']:          # the outline in track.json against the corners of the piece: nearly all wall corners lie between inner and outer
        P = M[q['piece']][0]; c = P[np.abs((P[:, 0]*2 + .5) % 1. - .5) < 1e-3][:, 1:] - [0, RAIL]
        for name in ('inner', 'outer'):
            O = np.array(q[name]); A, B = O, np.roll(O, -1, 0); e = B - A; w = ((c[:, None] - A)*e).sum(2)/np.maximum((e*e).sum(1), 1e-9); d = np.hypot(*np.moveaxis(c[:, None] - A - np.clip(w, 0, 1)[..., None]*e, 2, 0)).min(1); inside = sum(((A[i][1] > c[:, 1]) != (B[i][1] > c[:, 1])) & (c[:, 0] < (B[i][0] - A[i][0])*(c[:, 1] - A[i][1])/np.where(B[i][1] == A[i][1], 1e9, B[i][1] - A[i][1]) + A[i][0]) for i in range(len(A))) % 2 == 1
            if name == 'inner' and (d < .012).sum() < 6: out.append((q['piece'], 'no corners on the inner outline of track.json'))
            if name == 'outer' and (~inside & (d > .012)).any(): out.append((q['piece'], 'sticks out of the outer outline of track.json'))
        f = np.array(D['train']['free']['half_outline']); y, z = np.abs(c[:, 0]), c[:, 1]; bad = (z > .75) & (z < f[-1, 1] - .01) & (y < np.interp(z, f[1:, 1], f[1:, 0]) - .005)
        if bad.any(): out.append((q['piece'], f'{bad.sum()} corners in the way of the train'))
    for a, b in ((D['track']['piece'], 'Track'), (D['track']['piece'], D['track']['short']), ('TunnelBend', 'Tunnel')):
        if a in M and b in M:
            d = max(np.hypot(*(cut(M[b][0], 0.) - c).T).min() for c in cut(M[a][0], 0.) if c[1] > -1.94)
            if d > .004: out.append((a, f'its cut does not fit {b}: {d*1000:.0f} mm'))
    return out


def turned(P, e): a = math.radians(e.get('turn', 0)); c, s = math.cos(a), math.sin(a); return np.asarray(P, float)@np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]) + [e['x'], e['y'], e['z']]


def station(M, st, mats):
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    out = []; say = lambda k, t: out.append((k, t)); kinds = {q['name']: q for q in D['kinds']}
    for k in ('tracks', 'waiting', 'benches', 'map'):
        if k not in st: say('station.json', f'no `{k}`')
    if out: return out
    for t in st['tracks']:
        n = t['name']; y = t['y']
        for e in t['ends']:
            if abs(e['z'] - RAIL) > 1e-3 or abs(e['y'] - y) > 1e-3: say(n, 'an end is not at the height of the rail or beside the track')
            d = e['direction'][0]; near = [p for p in st['pieces'] if p['name'].startswith('Track') and p['name'] in M and abs(p['y'] - y) < .01 and (np.abs(turned(cut_ends(M[p['name']][0]), p)[:, 0] - e['x']) < .003).any()]
            if e['kind'] != 'none' and not near: say(n, f"no rails end at x = {e['x']}")
            if e['kind'] in kinds:
                q = kinds[e['kind']]; tube = [p for p in st['pieces'] if p['name'] in ('Tunnel', q['piece']) and p['name'].startswith(q['piece'][:-4]) and abs(p['y'] - y) < .01 and abs(max(d*v for v in turned([[0, 0, 0], [10., 0, 0]], p)[:, 0]) - d*e['x']) < .003]
                if not tube: say(n, f"no {e['kind']} tunnel ends at x = {e['x']}")
                if not any(p['name'] == q['stopper'] and abs(p['x'] - e['x']) < .003 and abs(p['y'] - y) < .01 for p in st['pieces']): say(n, f"no stopper at x = {e['x']}")
        for s in t['stops']:
            half = D['train']['length']; mid = s['head'][0] - s['travel']*half/2; doors = 2*D['train']['pitch'] + 6.975 + .7
            if abs(s['head'][1] - y) > 1e-3: say(n, 'the head stops beside the track')
            lo, hi = t['platform']['from'], t['platform']['to']
            if mid - doors < lo - .01 or mid + doors > hi + .01: say(n, f'a door opens beyond the platform: train from {mid - half/2:.1f} to {mid + half/2:.1f}')
            side = 1 if (t['platform']['edge'] - y)*s['travel'] > 0 else -1
            if s['doors'] != ('left' if side > 0 else 'right'): say(n, 'the doors open on the wrong side')
            if t['platform'].get('edge') is None or abs(abs(t['platform']['edge'] - y) - D['platform_edge_from_middle']) > .002: say(n, 'the edge does not lie 1.45 m from the track')
    # spots: floor under the feet, room round the body, away from the edge
    V, F, k = [], [], 0; glass = [i for i, m in enumerate(mats) if m == 'Glass']
    for e in st['pieces']:
        if e['name'] in M: P, _, f, m = M[e['name']]; V.append(turned(P, e)); F.append(f + k); k += len(P)
    tree = BVHTree.FromPolygons(np.concatenate(V).tolist(), np.concatenate(F).tolist()); edges = [(t['platform']['edge'], t['y']) for t in st['tracks']]; lo, hi = min(t['platform']['from'] for t in st['tracks']), max(t['platform']['to'] for t in st['tracks'])
    if not 20 <= len(st['waiting']) <= 40: say('waiting', f"{len(st['waiting'])} spots, 20 to 40 are asked for")
    for what, L in (('waiting', st['waiting']), ('benches', st['benches'])):
        for w in L:
            x, y = w['at'][:2]; z0 = w['at'][2]; q = np.round(w['at'], 2).tolist()
            for e, t in edges:
                gap = (e - y)*(1 if t > e else -1)
                if abs(y - t) < 1.5 or 0 <= gap < .699 or (gap < 0 and abs(y - t) < 1.9): say(what, f'{q} is {gap:.2f} m from the edge')
            if not lo <= x <= hi: say(what, f'{q} lies beyond the platform')
            if w.get('folded'): continue
            h = [tree.ray_cast(Vector((x + a, y + b, z0 + .9)), Vector((0, 0, -1)))[0] for a, b in (((0, 0),) if what == 'waiting' else ((0, 0), (.05, 0), (0, .04), (0, -.04), (0, .08), (0, -.08)))]          # a seat may be of slats
            if all(q_ is None or abs(q_.z - z0) > (.03 if what == 'waiting' else .12) for q_ in h): say(what, f'{q}: no floor under it' if what == 'waiting' else f'{q}: no seat under it'); continue
            if what == 'waiting':
                for a in np.linspace(0, 2*math.pi, 12, endpoint=False):
                    for z in (.45, 1.0, 1.5):
                        if tree.ray_cast(Vector((x, y, z0 + z)), Vector((math.cos(a), math.sin(a), 0)), .24)[0] is not None: say(what, f'{q} stands in something'); break
                    else: continue
                    break
    S = [w['at'][:2] for w in st['waiting']]; close = min((math.dist(a, b) for i, a in enumerate(S) for b in S[:i]), default=9)
    if close < .55: say('waiting', f'two spots only {close:.2f} m apart')
    return out


def cut_ends(P): return np.array([[P[:, 0].min(), 0, 0], [P[:, 0].max(), 0, 0]])
