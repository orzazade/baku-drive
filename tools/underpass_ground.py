#!/usr/bin/env python3
"""What the city is like round the underpasses, for baku-buildings/underpass/lay.py: the ground, its height at the stairs, streets and houses in the way.
   The city has to be made with UNDER=1: then the map maker also writes under.json, where a stair has room.
   python3 tools/underpass_ground.py <target/city> <baku-buildings/metro-list> <underpass/street.json>
   All in metres from the first point of a net, x east, y north; z in metres over the lowest stair of the net."""
import json, math, struct, sys
city, lists, to = sys.argv[1:4]
b = open(f'{city}/ground.bin', 'rb').read(); x0, y0, s, n = struct.unpack_from('<4f', b); n = int(n); G = struct.unpack_from(f'<{(len(b) - 16)//4}f', b, 16)
def z(x, y):
    u, v = (x - x0)/s, (y - y0)/s; i, j = int(u), int(v); u -= i; v -= j
    if not (0 <= i < n - 1 and 0 <= (j + 1)*n + i + 1 < len(G) and j >= 0): return None
    return (G[j*n + i]*(1 - u) + G[j*n + i + 1]*u)*(1 - v) + (G[j*n + n + i]*(1 - u) + G[j*n + n + i + 1]*u)*v
load = lambda f: json.load(open(f'{lists}/{f}.json'))
nets = [(u['id'], u) for u in load('underpasses')['underpasses']] + [(t['name'], t['ways_in']) for t in load('stations')['stations']]
# As wide as each street lies there, point by point: the width in roads.json is the one of the map, and a stair laid by it stood on asphalt.
known, laid = json.load(open(f'{city}/roads.json')), json.load(open(f'{city}/city.json'))['streets']; assert len(known) == len(laid), 'roads.json and city.json are not of one map'
roads = [{'line': s['line'], 'half': s['half']} for r, s in zip(known, laid) if r.get('level', 0) == 0]
houses = [h['rings'][0] for h in json.load(open(f'{city}/houses.json')) if h['rings']]
box = lambda q: (min(p[0] for p in q), min(p[1] for p in q), max(p[0] for p in q), max(p[1] for p in q))
near = lambda a, c, r: a[0] - r < c[2] and c[0] < a[2] + r and a[1] - r < c[3] and c[1] < a[3] + r
road_box, house_box = [box(r['line']) for r in roads], [box(h) for h in houses]
# Where a stair may come up, as the map maker says itself (UNDER=1): it also knows car parks, corners and the famous buildings. Rows of 0 and 1 as hex.
free = {}
for f in json.load(open(f'{city}/under.json')):
    if any('1' in r for r in f['rows']): free.setdefault(f['id'], []).append(f)          # nothing free at all: it lies beside the map, which knows nothing there
out = {}
for name, net in nets:
    P = net['points']
    if not P: continue
    m = lambda p: ((p['lon'] - 49.8425)*84931.25, (p['lat'] - 40.37)*111041.76); o = m(P[0]); street = {}
    for p in P:
        if p['depth'] != 0: continue
        x, y = m(p); h = [z(x, y), z(x + 6, y), z(x - 6, y), z(x, y + 6), z(x, y - 6)]
        if None in h: continue
        street[p['id']] = [h[0], (h[1] - h[2])/12, (h[3] - h[4])/12]
    if not street: continue
    low = min(v[0] for v in street.values()); all_ = box([m(p) for p in P]); cut = []
    for r, c in zip(roads, road_box):
        if not near(all_, c, 25): continue
        # Only the piece of the street that runs past.
        for a, d, wide in zip(r['line'], r['line'][1:], map(max, r['half'], r['half'][1:])):
            if near(all_, box([a, d]), 25): cut.append([round(a[0] - o[0], 1), round(a[1] - o[1], 1), round(d[0] - o[0], 1), round(d[1] - o[1], 1), round(2*wide, 1)])
    # The ground itself, 25 m round it: between the stairs it may lie lower than at any of them, and a ceiling came out of the street there.
    i, j = int((all_[0] - 25 - x0)/s), int((all_[1] - 25 - y0)/s); w, e = int((all_[2] + 25 - x0)/s) + 2 - i, int((all_[3] + 25 - y0)/s) + 2 - j
    ground = [round(x0 + i*s - o[0], 2), round(y0 + j*s - o[1], 2), s, w, [round(G[(j + b)*n + i + a] - low, 2) for b in range(e) for a in range(w)]] if i >= 0 and j >= 0 and i + w <= n and (j + e)*n <= len(G) else None
    room = [[round(f['x'] - o[0], 2), round(f['y'] - o[1], 2), f['step'], len(f['rows'][0]), [f'{int(r, 2):x}' for r in f['rows']]] for f in free.get(name, [])]
    out[name] = {'ground': ground, 'free': room, 'street': {k: [round(v[0] - low, 2), round(v[1], 3), round(v[2], 3)] for k, v in street.items()}, 'roads': cut, 'houses': [[[round(p[0] - o[0], 1), round(p[1] - o[1], 1)] for p in q] for q, c in zip(houses, house_box) if near(all_, c, 10)]}
json.dump(out, open(to, 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(out), 'nets,', sum(len(v['street']) for v in out.values()), 'stairs,', sum(len(v['roads']) for v in out.values()), 'pieces of street,', sum(len(v['houses']) for v in out.values()), 'houses')
