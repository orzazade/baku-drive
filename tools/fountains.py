#!/usr/bin/env python3
"""Which fountain stands where: the ones that OpenStreetMap knows and nobody built after a photo get a piece of the set, by the table in baku-buildings/fountains/README.md.
   python3 tools/fountains.py <fountains out of OpenStreetMap.json> <art/spans> <target/city/houses.json> <mapdata/fountains.json>"""
import json, math, sys
osm, art, houses, to = sys.argv[1:5]
X, Y, LON, LAT = 84931.25, 111041.76, 49.8425, 40.37
metres = lambda lat, lon: ((lon - LON) * X, (lat - LAT) * Y)
elements = json.load(open(osm)); elements = elements['elements'] if isinstance(elements, dict) else elements
shapes = {p['name'] for p in json.load(open(f'{art}/Fountains.json'))}
known = [metres(p['lat'], p['lon']) for p in json.load(open(f'{art}/FountainsPlaces.json'))]
walls = [(q[i - 1], q[i]) for h in json.load(open(houses)) for q in h['rings'] for i in range(len(q))]
def to_wall(p, a, b):
    d = (b[0] - a[0], b[1] - a[1]); l = d[0] ** 2 + d[1] ** 2; t = 0 if l == 0 else min(1, max(0, ((p[0] - a[0]) * d[0] + (p[1] - a[1]) * d[1]) / l)); return math.dist(p, (a[0] + t * d[0], a[1] + t * d[1]))
out, count = [], {}
def put(piece, p, turn, size, n, why):
    """turn: degrees clockwise from north where its front (-y) looks."""
    assert piece in shapes, piece
    out.append({'piece': piece, 'lat': round(LAT + p[1] / Y, 7), 'lon': round(LON + p[0] / X, 7), 'looks': round(turn % 360, 1), 'size': [round(s, 3) for s in size], 'osm': n, 'why': why}); count[piece] = count.get(piece, 0) + 1
points, rings = [], []
for e in elements:
    g = e.get('geometry')
    if e['type'] == 'node': points.append((e['id'], metres(e['lat'], e['lon']), e.get('tags', {})))
    elif g and len(g) > 3: rings.append((e['id'], [metres(q['lat'], q['lon']) for q in g], e.get('tags', {})))
done = []
for n, q, tags in rings:
    q = q[:-1] if math.dist(q[0], q[-1]) < .05 else q; m = (sum(p[0] for p in q) / len(q), sum(p[1] for p in q) / len(q))
    if any(math.dist(m, k) < 15 for k in known): done.append(m); continue
    # The smallest box round it, along one of its sides.
    best = None
    for a, b in zip(q, q[1:] + q[:1]):
        l = math.dist(a, b)
        if l < .1: continue
        u = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); s = [p[0] * u[0] + p[1] * u[1] for p in q]; t = [-p[0] * u[1] + p[1] * u[0] for p in q]; box = (max(s) - min(s), max(t) - min(t))
        if best is None or box[0] * box[1] < best[0]: c = ((max(s) + min(s)) / 2, (max(t) + min(t)) / 2); best = (box[0] * box[1], box, u, (c[0] * u[0] - c[1] * u[1], c[0] * u[1] + c[1] * u[0]))
    _, box, u, c = best
    if box[1] > box[0]: box, u = (box[1], box[0]), (-u[1], u[0])
    L, S = box; area = abs(sum(a[0] * b[1] - a[1] * b[0] for a, b in zip(q, q[1:] + q[:1]))) / 2
    # x of the piece along the long side: its front, -y, looks to the right of that.
    looks = math.degrees(math.atan2(u[1], -u[0])); round_ = len(q) >= 8 and area > .70 * L * S and L < 1.25 * S; kind = ('Jet', 'Ring', 'Crown')[n % 3]
    if any(to_wall(c, a, b) < .5 for a, b in walls): continue
    done.append(m)
    # A crescent or a string of basins has nothing in the middle of its box.
    if L > 27 and S > 14 and area < .6 * L * S: continue
    if L < 2: put('DrinkingFountain', c, looks, (1, 1), n, 'small')
    elif L > 1.8 * S and S <= 14 and L < 160:
        end, mid, wide = ('LongEnd', 'LongMid', 4.4) if S < 6 else ('LongWideEnd', 'LongWideMid', 8.4); k = max(0, round((L - 4) / 4)); run = L / (4 * k + 4); at = lambda s: (c[0] + u[0] * s, c[1] + u[1] * s)
        for i in range(k): put(mid, at((i - (k - 1) / 2) * 4 * run), looks, (run, S / wide), n, f'{L:.0f} x {S:.0f}')
        put(end, at(2 * k * run), looks, (run, S / wide), n, 'end'); put(end, at(-2 * k * run), looks + 180, (run, S / wide), n, 'end')
    elif not round_ and S <= 14 and L < 1.8 * S and len(q) < 8:
        end, wide = ('LongEnd', 4.4) if S < 6 else ('LongWideEnd', 8.4)
        put(end, c, looks, (L / 4, S / wide), n, f'{L:.0f} x {S:.0f}'); put(end, c, looks + 180, (L / 4, S / wide), n, 'end')
    elif L < 19: r = 3 if L < 4 else 5 if L < 7 else 9 if L < 12 else 15; put(f'Round{r}{kind}', c, looks, (L / r, S / r), n, f'round, {L:.0f}')
    elif L < 27: put('SevenBeautiesFountain', c, looks, (L / 22.5, S / 22.5), n, f'round, {L:.0f}')
    else: put('Round15Crown', c, looks, (1, 1), n, f'in the middle of {L:.0f} x {S:.0f}')
free = [(n, p, t) for n, p, t in points if not any(math.dist(p, k) < 15 for k in known + done) and not any(math.dist(p, q) < 15 for _, r, _ in rings for q in r)]
for n, p, tags in free:
    wall = min(((to_wall(p, a, b), a, b) for a, b in walls), key=lambda w: w[0]); others = sum(1 for k, q, _ in free if k != n and math.dist(p, q) < 12)
    if wall[0] < 1.5:
        a, b = wall[1:]; l = math.dist(a, b); out_ = ((b[1] - a[1]) / l, -(b[0] - a[0]) / l); s = (p[0] - a[0]) * out_[0] + (p[1] - a[1]) * out_[1]; out_ = out_ if s >= 0 else (-out_[0], -out_[1]); put('WallFountain', (p[0] - out_[0] * (abs(s) - .42), p[1] - out_[1] * (abs(s) - .42)), math.degrees(math.atan2(*out_)), (1, 1), n, 'at a wall')
    elif tags.get('drinking_water') == 'yes' or tags.get('amenity') == 'drinking_water': put('DrinkingFountain', p, 180, (1, 1), n, 'to drink')
    elif others >= 2: put('DryJets', p, 0, (1, 1), n, 'one of several')
    else: put('Round3Jet' if n % 4 == 0 else 'Round5' + ('Jet', 'Ring', 'Crown')[n % 3], p, n % 360, (1, 1), n, 'a point')
# The basin of a big one: the map maker fills it with water where the map's older data does not have it yet.
for n, q, _ in rings:
    first = next((p for p in out if p['osm'] == n and p['why'].startswith('in the middle')), None)
    if first: first['outline'] = [[round(LAT + p[1] / Y, 7), round(LON + p[0] / X, 7)] for p in q]
json.dump(out, open(to, 'w'), indent=0); print(len(out), 'pieces;', len(rings), 'outlines,', len(points), 'points,', len(free), 'of them alone;', count)
