"""Makes places.json: the places seen in photos (written down here by hand), and the wall lines and outdoor steps of OpenStreetMap near the big roads.
python3 -I road-walls/where.py <folder with osm_walls.json, osm_roads.json, osm_spots.json>     (three answers of the Overpass service, see README.md)

A line runs so that the road lies to its right: then the front of the pieces, which look to -y, looks at the road."""
import json, os, sys
from math import hypot
HERE = os.path.dirname(os.path.abspath(__file__)); src = sys.argv[1]; load = lambda n: json.load(open(os.path.join(src, n)))['elements']
WALLS, ROADS, SPOTS = load('osm_walls.json'), load('osm_roads.json'), load('osm_spots.json'); WAY = {e['id']: e for e in ROADS + SPOTS}
m = lambda p: ((p['lon'] - 49.87)*84700, (p['lat'] - 40.40)*111200); ll = lambda q: [round(40.40 + q[1]/111200, 5), round(49.87 + q[0]/84700, 5)]
OUT = []
CAR, COM = 'https://kartaview.org/details/{}/{}', 'https://commons.wikimedia.org/wiki/File:{}'
INSIDE = lambda p: 40.33 <= p[0] <= 40.47 and 49.77 <= p[1] <= 50.05


def beside(ways, a, b, off, right=True):
    """Part of a road from the spot nearest to a to the one nearest to b, moved sideways; the road is then to the right of the line."""
    P = []
    for w in ways:
        q = [m(p) for p in WAY[w]['geometry']]
        if P and hypot(P[-1][0] - q[0][0], P[-1][1] - q[0][1]) < 1: q = q[1:]
        P += q
    def at(p):
        best = None; s = 0; x, y = m(dict(lat=p[0], lon=p[1]))
        for (x0, y0), (x1, y1) in zip(P, P[1:]):
            l = hypot(x1 - x0, y1 - y0); t = min(max(((x - x0)*(x1 - x0) + (y - y0)*(y1 - y0))/l/l, 0), 1); d = hypot(x - x0 - t*(x1 - x0), y - y0 - t*(y1 - y0))
            if best is None or d < best[0]: best = d, s + t*l
            s += l
        return best[1]
    s0, s1 = sorted((at(a), at(b))); line, s = [], 0; k = off if not right else -off
    for (x0, y0), (x1, y1) in zip(P, P[1:]):
        l = hypot(x1 - x0, y1 - y0); u, v = (x1 - x0)/l, (y1 - y0)/l
        for t in (max(s0 - s, 0), min(s1 - s, l)):
            if s0 < s + l and s1 > s: q = (x0 + u*t - v*k, y0 + v*t + u*k); (not line or hypot(line[-1][0] - q[0], line[-1][1] - q[1]) > 1.5) and line.append(q)
        s += l
    return [ll(q) for q in (line[::-1] if right else line)]          # walls to the right of the road run against it


def photo(kind, line, side, height, page, **more): OUT.append(dict(kind=kind, line=line, side=side, height=height, sure='photo', **{'from': page}, **more))


photo('WallPillar', beside([1550075435, 1550075436], (40.44013, 49.9405), (40.43998, 49.9395), 7), 'north side of the slip road beside Heydər Əliyev prospekti (airport road) at the Sabunçu junction', 3.6, COM.format('Airport_Highway-_Sabuncu_-_panoramio.jpg'), note='the wall runs on to the east beyond the photo; lamps in the ground before every pillar')
sw, ne = COM.format('Aliyev_prospekti,_Baku_(P1090231).jpg'), COM.format('Aliyev_prospekti,_Baku_(P1090234).jpg'); ramp = 'height at the tunnel, it falls to 0.6 m at the far end; a pier (RetainRoughPost) every 14 m, a blind arch between two piers in the photo; where the tunnels table puts WingRough, that one goes first'
photo('RetainRough', beside([132836004], (40.40259, 49.88152), (40.4015, 49.87956), 7), 'north-west side of Heydər Əliyev prospekti, way down to the short tunnel from the centre', 4.5, sw, note=ramp); photo('RetainRough', beside([180984421], (40.40143, 49.87969), (40.4025, 49.88158), 7), 'south-east side of the same way down', 4.5, sw, note=ramp)
photo('RetainRough', beside([128727972], (40.40281, 49.88213), (40.4037, 49.88362), 7), 'south-east side of Heydər Əliyev prospekti, way down to the short tunnel from the airport side', 4.5, ne, note=ramp); photo('RetainRough', beside([870509909], (40.4037, 49.8834), (40.4029, 49.88206), 7), 'north-west side of the same way down', 4.5, ne, note=ramp)
hill = [1094965066, 926192533]; b = CAR.format(3092398, 168)
photo('RetainSplit', beside(hill, (40.35435, 49.8342), (40.35655, 49.8341), 17), 'west side of Dənizkənarı küçəsi, upper wall under the funicular hill', 6., b, note='3 m high at the south end, about 7 m in the middle, 2 m at the north end; conifers in front'); photo('RailWhite', beside(hill, (40.35435, 49.8342), (40.35655, 49.8341), 17.9), 'west side of Dənizkənarı küçəsi, on top of the upper wall', 1., b, on='RetainSplit')
photo('RetainSplit', beside(hill, (40.35435, 49.8342), (40.35665, 49.8341), 8), 'west side of Dənizkənarı küçəsi, low wall at the pavement', .9, b, note='let the piece sink into the ground, do not squeeze it')
for lo, hi, n in (((40.3496, 49.8364), (40.352, 49.8347), 120), ((40.3529, 49.8345), (40.357, 49.8343), 168)): photo('RailWhite', beside([249020875, 249020874], lo, hi, 11), 'east side of Dənizkənarı küçəsi, towards the boulevard', 1., CAR.format(3092398, n))
photo('ScreenMetal', beside([382660888], (40.33009, 49.82726), (40.33085, 49.8278), 7), 'west side of Dənizkənarı küçəsi (Salyan road)', 4., CAR.format(3092334, 406), note='runs on to the south to 40.3190, 49.8207; it falls in steps with the road')
photo('WallGrille', beside([382660888], (40.33118, 49.8281), (40.33155, 49.8284), 9), 'west side of Dənizkənarı küçəsi, in front of an office', 2.3, CAR.format(3092334, 412))
photo('ParapetLow', beside([399167862], (40.3598, 49.8272), (40.36175, 49.8268), 8), 'east side of Mehdi Hüseyn küçəsi', .8, CAR.format(3084870, 112), note='pale, goes down the slope in steps; an iron fence and trees behind')
photo('ParapetRough', beside([500527621], (40.36355, 49.83215), (40.3631, 49.8332), 7.5, False), 'north side of Niyazi küçəsi, garden of the philharmonic', 1., CAR.format(3092430, 45), note='goes up the street in steps of 20 to 30 cm, one every 5 to 8 m; two gaps for stairs')
photo('Balustrade', [[40.36555, 49.83851], [40.36635, 49.83927], [40.36639, 49.83924], [40.36656, 49.83954]], 'sea side of the lawn between Neftçilər prospekti and the square by the Seaside Boulevard', .97, COM.format('Baku_Bulvar9.JPG'), note='turned balusters, a post in every bend; trees and lawn behind it, spotlights in the paving before it at night')
photo('ParapetLow', [[40.35573, 49.83033], [40.35588, 49.83041], [40.35614, 49.83063], [40.35624, 49.83067]], 'sea side of the terrace of Highland Park, on top of the retaining wall', .6,
      'https://www.mapillary.com/app/?pKey=819484431989099', note='low broad wall of pale stone, one can look over it at the bay')
ab = COM.format('Akim_Abbasov_Street_in_Bakikhanov.jpg')
for r in (True, False): photo('WallBlock', beside([191709687], (40.4271, 49.9681), (40.4279, 49.9665), 5, r), f"{'one' if r else 'other'} side of Akim Abbasov küçəsi, Bakıxanov", 2.4, ab, note='steel doors and gates (GateYard) every 15 to 25 m')
EXTRA = os.path.join(src, 'extra.json')

# ---- walls of OpenStreetMap that run along a road
BIG = ('motorway', 'trunk', 'primary', 'secondary'); S = [(m(a), m(b), r['tags']) for r in ROADS if r['tags']['highway'] in BIG for a, b in zip(r['geometry'], r['geometry'][1:])]
def near(x, y):
    best = (1e9,)
    for (x0, y0), (x1, y1), t in S:
        if min(abs(x - x0), abs(y - y0)) > 700: continue
        l2 = (x1 - x0)**2 + (y1 - y0)**2 or 1; k = min(max(((x - x0)*(x1 - x0) + (y - y0)*(y1 - y0))/l2, 0), 1); px, py = x0 + k*(x1 - x0), y0 + k*(y1 - y0); d = hypot(x - px, y - py)
        if d < best[0]: best = d, px, py, (x1 - x0)/l2**.5, (y1 - y0)/l2**.5, t
    return best


PRESS = 'https://oc-media.org/in_pictures/strategic-object-bakus-years-of-transformation/'
for w in WALLS:
    kind = w['tags']['barrier']; Q = [m(p) for p in w['geometry']]
    if kind not in ('wall', 'retaining_wall'): continue
    if sum(a*d - c*b for (a, b), (c, d) in zip(Q, Q[1:])) and False: pass
    runs, now, side = [], [], 0
    for p, q in zip(Q, Q[1:]):
        l = hypot(q[0] - p[0], q[1] - p[1])
        if l < .3: continue
        n = near((p[0] + q[0])/2, (p[1] + q[1])/2); u, v = (q[0] - p[0])/l, (q[1] - p[1])/l; ok = n[0] < 40 and (abs(u*n[3] + v*n[4]) > .8 or l < 6); s = 1 if u*(n[2] - p[1]) - v*(n[1] - p[0]) < 0 else -1       # 1: the road is to the right
        if ok and (not now or s == side or l < 6): now = now or [p]; side = side if len(now) > 1 else s; now.append(q); tag = n[5]; d = n[0]
        else:
            if now: runs.append((now, side, tag, d))
            now, side = ([p, q], s) if ok else ([], 0); tag, d = n[5], n[0]
    if now: runs.append((now, side, tag, d))
    for r, s, tag, d in runs:
        L = sum(hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(r, r[1:])); line = [ll(q) for q in (r if s > 0 else r[::-1])]; line = [p for p in line if INSIDE(p)]
        if L < 45 or len(line) < 2: continue
        name = tag.get('name') or 'road without a name'; big = tag['highway'] in ('motorway', 'trunk'); piece = 'RetainConcrete' if kind == 'retaining_wall' else 'WallPillar' if tag['highway'] != 'secondary' else 'WallBlock'
        east = line[0][1] - near(*m(dict(lat=line[0][0], lon=line[0][1])))[1]/84700 - 49.87; mid = r[len(r)//2]; n = near(*mid); dx, dy = mid[0] - n[1], mid[1] - n[2]; where = ('east' if dx > 0 else 'west') if abs(dx) > abs(dy) else ('north' if dy > 0 else 'south')
        OUT.append(dict(kind=piece, line=line, side=f'{where} side of {name}, {round(n[0])} m from the middle of the carriageway', height=3. if kind == 'retaining_wall' else 3.6 if piece == 'WallPillar' else 2.4, sure='likely' if big and kind == 'wall' else 'guess', **{'from': f"https://www.openstreetmap.org/way/{w['id']}"}, note='the line is from the map' + (f', the kind from what the press says of all main roads ({PRESS})' if big and kind == 'wall' else ', the kind is not known')))

# ---- steps out of doors on the hills, without those of the underpasses, which the tunnels table has
T = os.path.join(HERE, '..', 'tunnels', 'places.json'); under = []
def dig(x):
    if isinstance(x, list) and len(x) == 2 and all(isinstance(v, float) for v in x) and 40 < x[0] < 41: under.append(m(dict(lat=x[0], lon=x[1])))
    elif isinstance(x, (list, dict)): [dig(v) for v in (x.values() if isinstance(x, dict) else x)]
if os.path.exists(T): dig(json.load(open(T)))
for e in ROADS:
    t = e['tags']
    if t['highway'] != 'steps' or t.get('tunnel') or t.get('indoor') == 'yes' or t.get('conveying') or t.get('layer', '0').startswith('-') or t.get('bridge') or t.get('location') == 'underground': continue
    q = [m(p) for p in e['geometry']]; L = sum(hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(q, q[1:])); line = [ll(p) for p in q]
    if L < 6 or len({tuple(p) for p in line}) < 2 or not all(map(INSIDE, line)) or any(hypot(x - a, y - b) < 25 for x, y in (q[0], q[-1]) for a, b in under): continue
    OUT.append(dict(kind='StairFlight', line=line, side=t.get('name') or 'steps on foot', height=round(min(max(float(t['step_count'])*.16 if t.get('step_count', '').isdigit() else L*.45, .5), 9), 1), sure='guess', **{'from': f"https://www.openstreetmap.org/way/{e['id']}"}, note='the line is from the map; take the real height and the way up from the ground, StairLanding every 10 to 12 steps', **({'width': float(t['width'])} if t.get('width', '').replace('.', '').isdigit() else {})))
with open(os.path.join(HERE, 'places.json'), 'w') as f: f.write('[\n' + ',\n'.join(json.dumps(e, ensure_ascii=False) for e in OUT) + '\n]\n')
from collections import Counter
km = lambda e: sum(hypot((b[1] - a[1])*84700, (b[0] - a[0])*111200) for a, b in zip(e['line'], e['line'][1:]))
for (k, s), n in sorted(Counter((e['kind'], e['sure']) for e in OUT).items()): print(f"{k:16s} {s:7s} {n:4d} places {sum(km(e) for e in OUT if (e['kind'], e['sure']) == (k, s))/1000:6.2f} km")
