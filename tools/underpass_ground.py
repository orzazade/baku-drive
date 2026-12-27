#!/usr/bin/env python3
"""What the city is like round the underpasses, for baku-buildings/underpass/lay.py: heights at the stairs, streets and houses in the way.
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
roads = [r for r in json.load(open(f'{city}/roads.json')) if r.get('level', 0) == 0]; houses = [h['rings'][0] for h in json.load(open(f'{city}/houses.json')) if h['rings']]
box = lambda q: (min(p[0] for p in q), min(p[1] for p in q), max(p[0] for p in q), max(p[1] for p in q))
near = lambda a, c, r: a[0] - r < c[2] and c[0] < a[2] + r and a[1] - r < c[3] and c[1] < a[3] + r
road_box, house_box = [box(r['line']) for r in roads], [box(h) for h in houses]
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
        for a, d in zip(r['line'], r['line'][1:]):
            if near(all_, box([a, d]), 25): cut.append([round(a[0] - o[0], 1), round(a[1] - o[1], 1), round(d[0] - o[0], 1), round(d[1] - o[1], 1), round(r['width'], 1)])
    out[name] = {'street': {k: [round(v[0] - low, 2), round(v[1], 3), round(v[2], 3)] for k, v in street.items()}, 'roads': cut, 'houses': [[[round(p[0] - o[0], 1), round(p[1] - o[1], 1)] for p in q] for q, c in zip(houses, house_box) if near(all_, c, 10)]}
json.dump(out, open(to, 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(out), 'nets,', sum(len(v['street']) for v in out.values()), 'stairs,', sum(len(v['roads']) for v in out.values()), 'pieces of street,', sum(len(v['houses']) for v in out.values()), 'houses')
